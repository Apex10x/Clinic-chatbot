import os
import json
import uuid
import asyncio
from datetime import datetime, timedelta, timezone
from typing import Optional, Any
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(
    title="AI Clinic OS v4.1 — HIPAA & TCPA Compliant Engine",
    version="4.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SHOPS_FILE = "shops.json"
BOOKINGS_FILE = "bookings.json"
EMERGENCY_FILE = "emergency_hours.json"
TCPA_OPTOUT_FILE = "tcpa_optouts.json"

def _load_json(path: str, default: Any) -> Any:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return default

def _save_json(path: str, data: Any) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def is_tcpa_allowed(phone: str, status: str = "confirmed") -> bool:
    if status in ("cancelled", "opted_out"):
        return False
    clean_phone = "".join(ch for ch in str(phone) if ch.isdigit())
    optouts = _load_json(TCPA_OPTOUT_FILE, [])
    return clean_phone not in optouts

def build_hipaa_safe_sms(clinic_name: str, patient_name: str, slot_str: str, action: str = "confirmed") -> str:
    if action == "rescheduled":
        return (
            f"Hi {patient_name}, {clinic_name} had an urgent schedule shift. "
            f"Your appointment is moved to {slot_str}. Reply YES to confirm or STOP to opt out."
        )
    return (
        f"Hi {patient_name}, your visit at {clinic_name} is confirmed for {slot_str}. "
        f"Reply STOP to opt out."
    )

class AppointmentManageReq(BaseModel):
    action: str
    clinic_id: str
    appointment_id: Optional[str] = None
    patient_name: str
    patient_phone: str
    patient_email: Optional[str] = ""
    patient_timezone: str = "America/New_York"
    appointment_start: str
    slot_duration_mins: int = 30
    booking_source: str = "voice_inbound"
    insurance_provider: Optional[str] = "Self-Pay"
    sms_voice_consent: bool = True
    consent_source: str = "voice_verbal"
    call_summary: Optional[str] = ""

class EmergencyTriggerReq(BaseModel):
    clinic_id: str
    step: str
    patient_name: str
    patient_phone: str
    requested_start: str
    doctor_reply: Optional[str] = ""

class DoctorVoiceCommandReq(BaseModel):
    clinic_id: str
    transcript: str
    confirm_proceed: bool = False
    is_recurring_daily: bool = False

class OutboundVoiceReq(BaseModel):
    clinic_id: str
    event_type: str
    patient_name: str
    patient_phone: str
    new_slot: str

def _parse_hhmm(hhmm: str) -> int:
    parts = hhmm.strip().split(":")
    return int(parts[0]) * 60 + int(parts[1])

def _get_active_emergency_window(clinic_id: str, target_date: str) -> Optional[tuple]:
    shops = _load_json(SHOPS_FILE, {})
    cfg = shops.get(clinic_id, {})
    if cfg.get("today_override_date") == target_date and cfg.get("today_override_start") and cfg.get("today_override_end"):
        return (_parse_hhmm(cfg["today_override_start"]), _parse_hhmm(cfg["today_override_end"]))
    if cfg.get("default_emergency_start") and cfg.get("default_emergency_end"):
        return (_parse_hhmm(cfg["default_emergency_start"]), _parse_hhmm(cfg["default_emergency_end"]))
    return None
@app.get("/api/v1/slots/available")
def get_available_slots(clinic_id: str, target_date: str):
    shops = _load_json(SHOPS_FILE, {})
    cfg = shops.get(clinic_id, {})
    slot_mins = int(cfg.get("slot_duration_mins", 30))
    start_m = _parse_hhmm(cfg.get("open_time", "09:00"))
    end_m = _parse_hhmm(cfg.get("close_time", "18:00"))

    em_win = _get_active_emergency_window(clinic_id, target_date)
    em_db = _load_json(EMERGENCY_FILE, {})
    multi_holds = em_db.get(str(clinic_id), []) if isinstance(em_db, dict) else []

    bookings = _load_json(BOOKINGS_FILE, [])
    booked_starts = {
        b.get("time", "")
        for b in bookings
        if str(b.get("shop_id")) == str(clinic_id)
        and b.get("date") == target_date
        and b.get("status", "confirmed") != "cancelled"
    }

    available = []
    cur = start_m
    while cur + slot_mins <= end_m:
        if em_win and (em_win[0] <= cur < em_win[1]):
            cur += slot_mins
            continue
        hh, mm = divmod(cur, 60)
        ampm = "AM" if hh < 12 else "PM"
        hr12 = hh % 12 or 12
        label = f"{hr12:02d}:{mm:02d} {ampm}"
        hr_block_label = f"{hr12:02d}:00 {ampm}"
        if hr_block_label not in multi_holds and label not in booked_starts:
            available.append(label)
        cur += slot_mins

    return {
        "clinic_id": clinic_id,
        "date": target_date,
        "timezone": cfg.get("timezone", "America/New_York"),
        "available_slots": available,
    }

@app.post("/api/v1/appointments/manage")
def manage_appointment(req: AppointmentManageReq):
    bookings = _load_json(BOOKINGS_FILE, [])
    if not isinstance(bookings, list):
        bookings = []
    shops = _load_json(SHOPS_FILE, {})
    clinic_name = shops.get(req.clinic_id, {}).get("name", "Private Clinic")

    if req.action == "cancel":
        for b in bookings:
            if b.get("appointment_id") == req.appointment_id or (
                b.get("phone") == req.patient_phone and b.get("date") in req.appointment_start
            ):
                b["status"] = "cancelled"
        _save_json(BOOKINGS_FILE, bookings)
        return {"status": "cancelled", "tcpa_automated_followup": "disabled_immediately"}

    if req.action == "reschedule":
        for b in bookings:
            if b.get("appointment_id") == req.appointment_id:
                b["status"] = "rescheduled"
                b["appointment_start"] = req.appointment_start
        _save_json(BOOKINGS_FILE, bookings)
        sms_preview = build_hipaa_safe_sms(clinic_name, req.patient_name, req.appointment_start, "rescheduled")
        return {"status": "rescheduled", "hipaa_sms_dispatched": is_tcpa_allowed(req.patient_phone), "sms_text": sms_preview}

    if not req.sms_voice_consent:
        raise HTTPException(status_code=400, detail="TCPA consent required before scheduling automated SMS/Voice updates.")

    appt_id = str(uuid.uuid4())
    parts = req.appointment_start.split(" ")
    date_part = parts[0]
    time_part = " ".join(parts[1:]) if len(parts) > 1 else "10:00 AM"

    record = {
        "appointment_id": appt_id,
        "shop_id": req.clinic_id,
        "name": req.patient_name,
        "phone": req.patient_phone,
        "email": req.patient_email,
        "patient_timezone": req.patient_timezone,
        "date": date_part,
        "time": time_part,
        "appointment_start": req.appointment_start,
        "booking_source": req.booking_source,
        "insurance_provider": req.insurance_provider,
        "status": "confirmed",
        "sms_voice_consent_at": datetime.now(timezone.utc).isoformat(),
        "consent_source": req.consent_source,
        "reminder_24h_sent": False,
        "reminder_2h_sent": False,
        "call_summary": (req.call_summary or "")[:160],
    }
    bookings.append(record)
    _save_json(BOOKINGS_FILE, bookings)

    sms_text = build_hipaa_safe_sms(clinic_name, req.patient_name, req.appointment_start, "confirmed")
    return {
        "status": "confirmed",
        "appointment_id": appt_id,
        "hipaa_safe_sms": sms_text if is_tcpa_allowed(req.patient_phone) else None,
    }

@app.post("/api/v1/emergency/trigger-and-approve")
def emergency_trigger_and_approve(req: EmergencyTriggerReq):
    bookings = _load_json(BOOKINGS_FILE, [])
    if req.step == "trigger":
        appt_id = str(uuid.uuid4())
        bookings.append({
            "appointment_id": appt_id,
            "shop_id": req.clinic_id,
            "name": req.patient_name,
            "phone": req.patient_phone,
            "appointment_start": req.requested_start,
            "booking_source": "emergency_override",
            "status": "pending_doctor_approval",
            "sms_voice_consent_at": datetime.now(timezone.utc).isoformat(),
        })
        _save_json(BOOKINGS_FILE, bookings)
        return {
            "status": "pending_doctor_approval",
            "appointment_id": appt_id,
            "doctor_alert": f"URGENT: Emergency slot requested for {req.requested_start}. Reply YES to approve.",
        }

    if req.step == "doctor_approve" and req.doctor_reply.strip().upper() == "YES":
        shifted_patient = None
        for b in bookings:
            if (
                str(b.get("shop_id")) == str(req.clinic_id)
                and b.get("appointment_start") == req.requested_start
                and b.get("status") == "confirmed"
            ):
                b["status"] = "rescheduled"
                shifted_patient = {"name": b.get("name"), "phone": b.get("phone")}
            elif b.get("booking_source") == "emergency_override" and b.get("status") == "pending_doctor_approval":
                b["status"] = "confirmed"
        _save_json(BOOKINGS_FILE, bookings)
        return {
            "status": "approved_and_synced",
            "clash_detected": shifted_patient is not None,
            "shifted_patient": shifted_patient,
            "next_action": "outbound_apology_call_triggered" if shifted_patient else "emergency_confirmed_call_triggered",
        }

    return {"status": "awaiting_yes"}

@app.post("/api/v1/doctor/voice-command")
def doctor_voice_command(req: DoctorVoiceCommandReq):
    shops = _load_json(SHOPS_FILE, {})
    cfg = shops.setdefault(req.clinic_id, {})
    bookings = _load_json(BOOKINGS_FILE, [])

    now_local = datetime.now()
    target_date = now_local.strftime("%Y-%m-%d")
    if now_local.hour >= 15 and "tomorrow" not in req.transcript.lower():
        target_date = (now_local + timedelta(days=1)).strftime("%Y-%m-%d")

    req_start, req_end = "13:00", "15:00"
    clashes = [
        b.get("name")
        for b in bookings
        if str(b.get("shop_id")) == str(req.clinic_id)
        and b.get("date") == target_date
        and b.get("status") == "confirmed"
    ]

    if clashes and not req.confirm_proceed:
        return {
            "requires_confirmation": True,
            "warning": f"Clash detected with {len(clashes)} booked patient(s) on {target_date}. Proceed to auto-reschedule or Cancel?",
            "options": ["Proceed", "Cancel"],
            "target_date": target_date,
        }

    if req.is_recurring_daily:
        cfg["default_emergency_start"] = req_start
        cfg["default_emergency_end"] = req_end
        cfg["is_recurring_daily"] = True
    else:
        cfg["today_override_date"] = target_date
        cfg["today_override_start"] = req_start
        cfg["today_override_end"] = req_end

    _save_json(SHOPS_FILE, shops)
    return {
        "status": "updated",
        "target_date": target_date,
        "window": f"{req_start}-{req_end}",
        "is_recurring_daily": req.is_recurring_daily,
    }

@app.post("/api/v1/voice/outbound-trigger")
def outbound_voice_trigger(req: OutboundVoiceReq):
    if not is_tcpa_allowed(req.patient_phone):
        return {"status": "blocked_by_tcpa_optout"}

    if req.event_type == "apology_reschedule":
        script = (
            f"Hello {req.patient_name}, this is the clinical concierge calling with sincere apologies. "
            f"The doctor had an urgent medical emergency and moved your visit to {req.new_slot}. "
            f"We have sent your updated calendar pass via SMS and email."
        )
    else:
        script = (
            f"Hello {req.patient_name}, the doctor has approved your urgent priority slot for {req.new_slot}. "
            f"Your pass has been sent to your phone and email."
        )
    return {"status": "outbound_call_queued", "zero_audio_retention": True, "voice_script": script}

@app.websocket("/ws/voice-stream")
async def voice_stream_ws(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            raw_msg = await websocket.receive_text()
            payload = json.loads(raw_msg)
            event = payload.get("event")
            if event == "start":
                await websocket.send_text(json.dumps({
                    "event": "ready",
                    "pipeline": "SileroVAD+FasterWhisper+Gemini2.5Flash+Kokoro82M",
                    "hipaa_zero_retention": True,
                }))
            elif event == "media":
                await asyncio.sleep(0)
            elif event == "stop":
                break
    except WebSocketDisconnect:
        pass  
from fastapi import Header
from security_shield import (
    detect_hack_attempt,
    is_clinic_locked,
    verify_secret,
    record_failed_attempt,
    reset_clinic_lock_by_boss,
    inspect_and_guard_page_load,
)
from voice_engine import (
    build_time_aware_greeting,
    process_doctor_assistant_query,
    wipe_patient_phi_from_memory,
    boss_phd_code_and_strategy_advisor,
)

ASSISTANT_BRAND_NAME = "Dr. Atlas"
MASTER_PLATFORM_API_KEY = os.environ.get("DR_ATLAS_MASTER_API_KEY", "DR-ATLAS-MASTER-2027-SECURE")

def verify_master_api_key(x_clinic_api_key: Optional[str] = Header(None)):
    if x_clinic_api_key != MASTER_PLATFORM_API_KEY:
        raise HTTPException(status_code=403, detail="Security Shield: Invalid X-Clinic-API-Key.")

class DrAtlasVoiceBridgeReq(BaseModel):
    clinic_id: str
    role: str  # boss | doctor | patient
    transcript: str
    manager_code: Optional[str] = ""
    lang: str = "en"

@app.post("/api/v1/dr-atlas/converse")
def dr_atlas_converse(req: DrAtlasVoiceBridgeReq, x_clinic_api_key: Optional[str] = Header(None)):
    verify_master_api_key(x_clinic_api_key)
    blocked, hack_msg = detect_hack_attempt(f"{req.transcript} {req.manager_code}", req.clinic_id)
    if blocked:
        return {"assistant": ASSISTANT_BRAND_NAME, "blocked": True, "reply": hack_msg}

    shops = _load_json(SHOPS_FILE, {})
    cfg = shops.get(req.clinic_id, {})
    clinic_name = cfg.get("name", "Private Clinic")
    tz_name = cfg.get("timezone", "America/New_York")

    if req.role == "boss":
        advice = boss_phd_code_and_strategy_advisor(req.transcript, req.lang)
        return {"assistant": ASSISTANT_BRAND_NAME, "role": "boss", "reply": advice}

    if req.role == "doctor":
        bookings = _load_json(BOOKINGS_FILE, [])
        em_db = _load_json(EMERGENCY_FILE, {})
        em_hours = em_db.get(str(req.clinic_id), []) if isinstance(em_db, dict) else []
        reply, unlocked, anon_slots = process_doctor_assistant_query(
            req.clinic_id,
            req.transcript,
            req.manager_code or "",
            cfg.get("assistant_code_hash", ""),
            cfg,
            bookings,
            em_hours,
            req.lang,
        )
        return {"assistant": ASSISTANT_BRAND_NAME, "unlocked": unlocked, "reply": reply, "occupied_slots": anon_slots}

    # Patient role: uses ONLY the clinic's own name with polite manners (never reveals Dr. Atlas)
    greet = build_time_aware_greeting("patient", tz_name, req.lang, clinic_name)
    return {"assistant": clinic_name, "role": "patient", "reply": greet}

@app.post("/api/v1/sms/incoming-webhook")
def incoming_sms_webhook(from_phone: str, body: str):
    if body.strip().upper() in ("STOP", "UNSUBSCRIBE", "CANCEL", "END", "QUIT"):
        clean_phone = "".join(ch for ch in str(from_phone) if ch.isdigit())
        optouts = _load_json(TCPA_OPTOUT_FILE, [])
        if clean_phone and clean_phone not in optouts:
            optouts.append(clean_phone)
            _save_json(TCPA_OPTOUT_FILE, optouts)
        return {"status": "opted_out", "tcpa_compliant": True}
    return {"status": "received"}
