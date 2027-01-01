import gc
import random
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Dict, Any, Tuple
from security_shield import detect_hack_attempt, verify_secret, is_clinic_locked, record_failed_attempt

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
    "अरे वाह! बिना चाबी के तिजोरी खोलने आए हैं? पहले सही मैनेजर एक्सेस कोड दीजिए जनाब, वरना मैं तो गूंगा बना रहूँगा!",
    "पकड़े गए! गलत कोड डाला है आपने — मेरा मुँह स्विस बैंक की तिजोरी से भी ज़्यादा मज़बूत बंद है। असली कोड बोलिए!",
    "इतनी जल्दी हार मान ली? सही मैनेजर कोड बताइए वरना आज एक भी सीक्रेट बाहर नहीं निकलेगा!",
]

TEASING_LINES_EN = [
    "Nice try! Attempting to open the vault without the key? Give me the real manager access code first, or my lips stay sealed!",
    "Oops, wrong code! My memory is locked tighter than Fort Knox until you speak or enter the valid manager code.",
    "Almost—but not quite! Share the exact manager access code first before I reveal any clinic intelligence.",
]

def get_us_local_clock_and_calendar(tz_name: str = "America/New_York") -> Dict[str, str]:
    """Returns exact US city/state date, weekday, time, and day-phase (Morning/Afternoon/Evening/Night)."""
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
    """Builds respectful executive greeting based on exact US local time & role (boss | doctor | patient)."""
    clk = get_us_local_clock_and_calendar(tz_name)
    if role == "boss":
        if lang == "hi":
            return f"Hello Boss! {clk['phase_hi']} — आप ही यहाँ के हेड हैं। अभी समय {clk['time_12h']} ({clk['date_human']}) है। बताइए आज किस क्लिनिक का एक्सेस कोड या सेटिंग सेट करनी है?"
        return f"Hello Boss! {clk['phase_en']} — you are the Head here. Local time is {clk['time_12h']} on {clk['date_human']}. Which clinic or access code shall we manage today?"

    if role == "doctor":
        if lang == "hi":
            return f"{clk['phase_hi']} डॉक्टर जी, {clinic_name} में आपका स्वागत है। कृपया आगे बढ़ने के लिए अपना मैनेजर एक्सेस कोड बोलिए या लिखिए।"
        return f"{clk['phase_en']} Doctor, welcome to {clinic_name}. Please speak or enter your Manager Access Code to unlock your executive briefing."

    # Default: Patient (Always warm, respectful, never teases)
    if lang == "hi":
        return f"{clk['phase_hi']} जी, {clinic_name} में आपका हार्दिक स्वागत है। मैं आपकी अपॉइंटमेंट बुक करने में किस प्रकार सहायता कर सकता हूँ?"
    return f"{clk['phase_en']}, thank you for reaching {clinic_name}. It is a pleasure to assist you—how may I help schedule your visit today?"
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
    """Handles Doctor Assistant with strict code check, 24h lockout, zero password recall, and zero-PHI memory."""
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
        return hack_msg, False, []

    low_q = str(user_query or "").lower()
    if any(w in low_q for w in ["password", "pin", "login code", "passcode", "पासवर्ड", "पिन"]):
        refusal = (
            "Security policy strictly prevents me from knowing, storing, or revealing any portal PIN or password. Please use the manual Security section."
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

    # Code Verified: Provide respectful executive briefing & anonymous slot status (Zero-PHI in voice memory)
    clk = get_us_local_clock_and_calendar(clinic_cfg.get("timezone", "America/New_York"))
    clinic_bookings = [
        b for b in (bookings_list if isinstance(bookings_list, list) else [])
        if str(b.get("shop_id")) == str(clinic_id) and b.get("status") != "cancelled"
    ]
    booked_slots_only = [f"{b.get('date', '')} at {b.get('time', 'Slot')}" for b in clinic_bookings]
    em_status = ", ".join(emergency_hours) if emergency_hours else ("कोई इमरजेंसी ब्लॉक नहीं" if lang == "hi" else "No emergency hours blocked")

    if lang == "hi":
        reply = (
            f"{clk['phase_hi']} डॉक्टर जी। अभी {clk['timezone']} के अनुसार {clk['date_human']} ({clk['time_12h']}) है। "
            f"कुल {len(clinic_bookings)} अपॉइंटमेंट बुक हैं, और इमरजेंसी विंडो की स्थिति: {em_status}। "
            f"मरीज़ों की निजी पहचान मेरी मेमोरी से सुरक्षित रूप से हटा दी गई है; केवल बुक किए गए समय स्क्रीन पर उपलब्ध हैं।"
        )
    else:
        reply = (
            f"{clk['phase_en']} Doctor. Local clinic time is {clk['time_12h']} on {clk['date_human']}. "
            f"There are {len(clinic_bookings)} confirmed appointments, and emergency hold status is: {em_status}. "
            f"Patient personal details are wiped from my voice memory; anonymous booked slots are displayed below."
        )
    return reply, True, booked_slots_only

def wipe_patient_phi_from_memory(session_context: Dict[str, Any], booked_slot_label: str) -> Dict[str, Any]:
    """Saves only anonymous slot occupancy in assistant memory after booking + SMS/Email dispatch."""
    for sensitive_key in ("patient_name", "patient_phone", "patient_email", "raw_audio", "transcript"):
        if sensitive_key in session_context:
            session_context[sensitive_key] = None
            del session_context[sensitive_key]
    occupied = session_context.setdefault("anonymous_booked_slots", [])
    if booked_slot_label not in occupied:
        occupied.append(booked_slot_label)
    gc.collect()
    return {
        "memory_wiped": True,
        "retained_slot_only": booked_slot_label,
        "note": "Patient PII saved in encrypted clinic DB; wiped from AI assistant memory.",
    }  
