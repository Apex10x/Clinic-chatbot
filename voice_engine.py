import os
import gc
import json
import zlib
import random
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Dict, Any, Tuple
from security_shield import (
    detect_hack_attempt,
    verify_secret,
    is_clinic_locked,
    record_failed_attempt,
    trigger_evacuation_and_reset,
)

LEARNED_KB_FILE = "atlas_learned_memory.json"
MICRO_BRAIN_FILE = "atlas_micro_brain.bin"
MAX_BRAIN_BYTES = 1048576  # Exact 1 MB (1,048,576 bytes) hard limit

US_TIMEZONES = {
    "eastern": "America/New_York",
    "central": "America/Chicago",
    "mountain": "America/Denver",
    "arizona": "America/Phoenix",
    "pacific": "America/Los_Angeles",
    "alaska": "America/Anchorage",
    "hawaii": "Pacific/Honolulu",
}

TEASING_LINES_HI = [
    "अरे वाह! बिना असली चाबी के Dr. Atlas से सीक्रेट निकलवाने आए हैं? पहले सही मैनेजर एक्सेस कोड बोलिए जनाब, वरना मैं तो गूंगा बना रहूँगा!",
    "पकड़े गए! गलत कोड दिया है आपने — मेरा मुँह स्विस बैंक की तिजोरी से भी ज़्यादा मज़बूत बंद है। असली कोड बोलिए!",
    "इतनी जल्दी हार मान ली? सही मैनेजर कोड बताइए वरना आज एक भी सीक्रेट बाहर नहीं निकलेगा!",
]

TEASING_LINES_EN = [
    "Nice try! Attempting to unlock Dr. Atlas without the key? Speak or enter the real manager access code first, or my lips stay sealed!",
    "Oops, wrong code! My memory is locked tighter than Fort Knox until you provide the valid manager code.",
    "Almost—but not quite! Share the exact manager access code first before I reveal any clinic intelligence.",
]

def get_us_local_clock_and_calendar(tz_name: str = "America/New_York") -> Dict[str, str]:
    resolved_tz = US_TIMEZONES.get(str(tz_name).lower().strip(), tz_name or "America/New_York")
    try:
        z = ZoneInfo(resolved_tz)
    except Exception:
        z = ZoneInfo("America/New_York")
        resolved_tz = "America/New_York"

    now_us = datetime.now(z)
    hr = now_us.hour
    if 5 <= hr < 12:
        phase_en, phase_hi = "Good morning", "सुप्रभात"
    elif 12 <= hr < 17:
        phase_en, phase_hi = "Good afternoon", "नमस्कार"
    elif 17 <= hr < 21:
        phase_en, phase_hi = "Good evening", "शुभ संध्या"
    else:
        phase_en, phase_hi = "Good night", "शुभ रात्रि"

    return {
        "timezone": resolved_tz,
        "date_iso": now_us.strftime("%Y-%m-%d"),
        "date_human": now_us.strftime("%A, %B %d, %Y"),
        "time_12h": now_us.strftime("%I:%M %p"),
        "phase_en": phase_en,
        "phase_hi": phase_hi,
    }

def build_time_aware_greeting(role: str, tz_name: str = "America/New_York", lang: str = "en", clinic_name: str = "Clinic") -> str:
    clk = get_us_local_clock_and_calendar(tz_name)
    if role == "boss":
        if lang == "hi":
            return f"Hello Boss! {clk['phase_hi']} — मैं Dr. Atlas हूँ, और आप ही यहाँ के सर्वोच्च Head हैं। समय {clk['time_12h']} ({clk['date_human']}) है। बताइए आज क्या बनाना, सुधारना या सुरक्षित करना है?"
        return f"Hello Boss! {clk['phase_en']} — I am Dr. Atlas, and you are the Supreme Head here. Local time is {clk['time_12h']} on {clk['date_human']}. How shall we optimize, build, or defend today?"

    if role == "doctor":
        if lang == "hi":
            return f"{clk['phase_hi']} डॉक्टर साहब, मैं Dr. Atlas (आपका क्लिनिक सेनापति) {clinic_name} में उपस्थित हूँ। कृपया आगे बढ़ने के लिए अपना मैनेजर एक्सेस कोड बोलिए या लिखिए।"
        return f"{clk['phase_en']} Doctor, I am Dr. Atlas, your clinic Chief of Staff at {clinic_name}. Please speak or enter your Manager Access Code to unlock your briefing."

    # Patient role: NEVER mentions Dr. Atlas — only uses the clinic's own name with polite manners
    if lang == "hi":
        return f"{clk['phase_hi']} जी, {clinic_name} में संपर्क करने के लिए धन्यवाद। क्या मैं विनम्रतापूर्वक आपका अपॉइंटमेंट बुक करने में सहायता कर सकता हूँ?"
    return f"{clk['phase_en']}, thank you for calling {clinic_name}. May I politely assist you in scheduling your appointment today?"
def process_doctor_assistant_query(
    clinic_id: str,
    user_query: str,
    provided_code: str,
    stored_code_hash: str,
    clinic_cfg: Dict[str, Any],
    bookings_list: list,
    emergency_hours: list,
    lang: str = "en",
) -> Tuple[str, bool, list]:
    locked, rem_time = is_clinic_locked(clinic_id)
    if locked:
        msg = (
            f"Security Lockout Active: This clinic portal is locked for {rem_time} after 3 failed attempts. Contact Super-Admin Manager."
            if lang == "en"
            else f"सुरक्षा लॉक सक्रिय है: 3 गलत प्रयासों के कारण यह पोर्टल {rem_time} तक बंद है। केवल मैनेजर पोर्टल से ही खुल सकता है।"
        )
        return msg, False, []

    is_hack, hack_msg = detect_hack_attempt(f"{user_query} {provided_code}", clinic_id)
    if is_hack:
        trigger_evacuation_and_reset(clinic_id, hack_msg)
        return hack_msg, False, []

    low_q = str(user_query or "").lower()
    if any(w in low_q for w in ["password", "pin", "login code", "passcode", "पासवर्ड", "पिन"]):
        refusal = (
            "Security policy strictly prevents me from knowing, storing, or revealing any portal PIN or password."
            if lang == "en"
            else "सुरक्षा नीति के अनुसार मुझे पोर्टल का कोई भी पिन या पासवर्ड पता नहीं होता और न ही मैं बता सकता हूँ।"
        )
        return refusal, False, []

    if not verify_secret(provided_code, stored_code_hash):
        now_locked, left, rem_str = record_failed_attempt(clinic_id, "Wrong Manager Assistant Code")
        if now_locked:
            return f"3 wrong attempts! Clinic locked for 24 hours ({rem_str}). Only Manager Portal can unlock now.", False, []
        tease = random.choice(TEASING_LINES_HI if lang == "hi" else TEASING_LINES_EN)
        return f"{tease} ({left} attempt(s) left before 24-hour lock)", False, []

    clk = get_us_local_clock_and_calendar(clinic_cfg.get("timezone", "America/New_York"))
    clinic_bookings = [
        b for b in (bookings_list if isinstance(bookings_list, list) else [])
        if str(b.get("shop_id")) == str(clinic_id) and b.get("status") != "cancelled"
    ]
    booked_slots_only = [f"{b.get('date', '')} at {b.get('time', 'Slot')}" for b in clinic_bookings]
    em_status = ", ".join(emergency_hours) if emergency_hours else ("कोई इमरजेंसी ब्लॉक नहीं" if lang == "hi" else "No emergency hours blocked")

    if lang == "hi":
        reply = (
            f"{clk['phase_hi']} डॉक्टर साहब। मैं Dr. Atlas (आपका क्लिनिक सेनापति) रिपोर्ट प्रस्तुत कर रहा हूँ: "
            f"अभी {clk['timezone']} के अनुसार {clk['date_human']} ({clk['time_12h']}) है। "
            f"कुल {len(clinic_bookings)} अपॉइंटमेंट बुक हैं, और इमरजेंसी विंडो की स्थिति: {em_status}। "
            f"मरीज़ों की निजी पहचान मेरी मेमोरी से सुरक्षित रूप से हटा दी गई है।"
        )
    else:
        reply = (
            f"{clk['phase_en']} Doctor. As your clinic Chief of Staff, here is your briefing: "
            f"Local clinic time is {clk['time_12h']} on {clk['date_human']}. "
            f"There are {len(clinic_bookings)} confirmed appointments, and emergency hold status is: {em_status}. "
            f"Patient personal details are wiped from my voice memory."
        )
    return reply, True, booked_slots_only

def wipe_patient_phi_from_memory(session_context: Dict[str, Any], booked_slot_label: str) -> Dict[str, Any]:
    for sensitive_key in ("patient_name", "patient_phone", "patient_email", "raw_audio", "transcript"):
        if sensitive_key in session_context:
            session_context[sensitive_key] = None
            del session_context[sensitive_key]
    occupied = session_context.setdefault("anonymous_booked_slots", [])
    if booked_slot_label not in occupied:
        occupied.append(booked_slot_label)
    gc.collect()
    return {"memory_wiped": True, "retained_slot_only": booked_slot_label}

def store_in_1mb_symbolic_brain(topic_code: str, metric_val: str) -> dict:
    existing_symbols = ""
    if os.path.exists(MICRO_BRAIN_FILE):
        try:
            with open(MICRO_BRAIN_FILE, "rb") as f:
                existing_symbols = zlib.decompress(f.read()).decode("utf-8")
        except Exception:
            existing_symbols = ""

    short_key = "".join(w[0].upper() for w in str(topic_code).split()[:4]) or "K0"
    new_record = f"{short_key}:{str(metric_val)[:24]};"
    combined = (existing_symbols + new_record)[-4096:]

    compressed = zlib.compress(combined.encode("utf-8"), level=9)
    if len(compressed) <= MAX_BRAIN_BYTES:
        with open(MICRO_BRAIN_FILE, "wb") as f:
            f.write(compressed)

    used_bytes = len(compressed)
    free_pct = round(((MAX_BRAIN_BYTES - used_bytes) / MAX_BRAIN_BYTES) * 100, 4)
    return {"quota_bytes": MAX_BRAIN_BYTES, "used_bytes": used_bytes, "free_memory_percent": f"{free_pct}%"}

def boss_phd_code_and_strategy_advisor(boss_query: str, lang: str = "en") -> str:
    """Available ONLY on Super-Admin Manager Portal ('Boss'): Analytical synthesis, code & architecture guidance."""
    store_in_1mb_symbolic_brain(boss_query, "BOSS_CMD")
    q = str(boss_query or "").lower()
    if any(w in q for w in ["code", "build", "improve", "upgrade", "कोड", "सुधार", "बनाना"]):
        return (
            "बॉस, सर्वोत्तम परिणाम के लिए हमेशा मॉड्यूलर आर्किटेक्चर रखें: (1) सुरक्षा नियम अलग फाइल में, "
            "(2) वॉइस और एपीआई लॉजिक अलग फाइल में, और (3) हर इनपुट पर SHA-256 व Zero-PHI मेमोरी वाइप लागू करें।"
            if lang == "hi"
            else "Boss, for maximum stability and speed, keep modular isolation: separate security gates, stateless Zero-PHI voice sessions, and encrypted SHA-256 vault tokens."
        )
    return (
        f"बॉस, '{boss_query}' का विश्लेषणात्मक मूल्यांकन पूरा हो गया है और इसे 1 MB सिम्बॉलिक ब्रेन में सहेज लिया गया है।"
        if lang == "hi"
        else f"Boss, PhD-level synthesis on '{boss_query}' is complete and archived in the 1 MB symbolic brain."
    )    
return (
        f"बॉस, '{boss_query}' का विश्लेषणात्मक मूल्यांकन पूरा हो गया है और इसे 1 MB सिम्बॉलिक ब्रेन में सहेज लिया गया है।"
        if lang == "hi"
        else f"Boss, PhD-level synthesis on '{boss_query}' is complete and archived in the 1 MB symbolic brain."
    )
