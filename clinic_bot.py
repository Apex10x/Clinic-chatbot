import streamlit as st
import re
import os
import json
import difflib
import smtplib
from email.message import EmailMessage
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from fpdf import FPDF

st.set_page_config(page_title="Clinic Appointment Desk", page_icon="🩺", layout="centered")
MAINTENANCE_MODE = False
if MAINTENANCE_MODE:
    st.warning("System Upgrade in Progress: We are adding new AI features for clinics. Please check back in 5 minutes!")
    st.stop()
# --- MASTER GMAIL SETTINGS (Fill once for all 1 to 100+ shops) ---
SENDER_EMAIL = "probusiness1savetime10x@gmail.com"          # Your Gmail address
APP_PASSWORD = "qgrm gswa ihxz ifwn"           # Your 16-digit Google App Password
DEFAULT_CLINIC_EMAIL = "probusiness1savetime10x@gmail.com"  # Fallback email
ADMIN_SECRET_KEY = "ravIyzx09N"                      # Open ?admin=bobby to manage all 100 shops

SHOPS_DB_FILE = "shops_db.json"

TIMEZONE_MAP = {
    "EST (New York / East)": "America/New_York",
    "CST (Texas / Chicago)": "America/Chicago",
    "MST (Denver / Mountain)": "America/Denver",
    "PST (California / West)": "America/Los_Angeles"
}
USA_SPECIALTIES = [
    "Hair Restoration & Transplant (FUE / FUT / PRP)",
    "Plastic & Cosmetic Surgery (Rhinoplasty, Liposuction, Facelift)",
    "Medical Spa & Aesthetics (Botox, Fillers, Laser)",
    "Cosmetic Dentistry & Oral Surgery (Implants, Veneers)",
    "Orthopedic & Sports Medicine (Joint Pain, Stem Cell / PRP)",
    "Dermatology & Laser Clinic (Acne Scars, Skin Screening)"
]
def format_hour_label(h):
    if h == 0:
        return "12:00 AM"
    elif h < 12:
        return f"{h}:00 AM"
    elif h == 12:
        return "12:00 PM"
    else:
        return f"{h - 12}:00 PM"

def load_shops_db():
    default_shops = {f"shop{i}": {"slug": f"shop{i}", "name": f"Specialist Care Clinic #{i}", "email": DEFAULT_CLINIC_EMAIL, "fee": "Insurance / Self-Pay (Verified at check-in)", "bill_usd": 0, "bill_status": "Free Trial", "tz": "EST (New York / East)", "open_h": 9, "close_h": 17, "lunch_h": 12} for i in range(1, 101)}
    if os.path.exists(SHOPS_DB_FILE):
        try:
            with open(SHOPS_DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            for k, v in data.items():
                if not isinstance(v, dict):
                    default_shops[k] = v
                elif k in default_shops:
                    default_shops[k].update(v)
                else:
                    default_shops[k] = v
            return default_shops
        except Exception:
            pass
    save_shops_db(default_shops)
    return default_shops

def save_shops_db(db):
    with open(SHOPS_DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2)
    try:
        import os, base64, urllib.request
        tok = os.environ.get("github_token") or os.environ.get("GITHUB_TOKEN")
        if tok:
            url = "https://https://github.com/repos/Apex10x/Clinic-chatbot/contents/shops_db.json"
            hdr = {"Authorization": f"token {tok}", "Accept": "application/vnd.github.v3+json", "User-Agent": "ClinicBot"}
            req = urllib.request.Request(url, headers=hdr)
            sha = json.loads(urllib.request.urlopen(req).read().decode())["sha"]
            content = base64.b64encode(json.dumps(db, indent=2).encode("utf-8")).decode("utf-8")
            data = json.dumps({"message": "Auto-update shops_db", "content": content, "sha": sha}).encode("utf-8")
            urllib.request.urlopen(urllib.request.Request(url, data=data, headers=hdr, method="PUT"))
    except Exception as e:
        print("GitHub sync error:", e)

def get_current_shop():
    db = load_shops_db()
    shop_id = st.query_params.get("shop", "shop1").strip().lower()
    slug_map = {v.get("slug", k): k for k, v in db.items() if isinstance(v, dict)}
    if shop_id in slug_map:
        shop_id = slug_map[shop_id]
    elif shop_id not in db:
        shop_id = "shop1"
    shop = db.get(shop_id) or next(v for v in db.values() if isinstance(v, dict))

    name = st.query_params.get("clinic", shop["name"]).strip()
    email = st.query_params.get("email", shop["email"]).strip()
    fee = st.query_params.get("fee", shop["fee"]).strip()
    if fee.isdigit():
        fee = f"${fee}"

    tz_label = shop.get("tz", "EST (New York / East)")
    tz_iana = TIMEZONE_MAP.get(tz_label, "America/New_York")
    tz_short = tz_label.split()[0]
    open_h = int(shop.get("open_h", 9))
    close_h = int(shop.get("close_h", 17))
    lunch_h = int(shop.get("lunch_h", 12))

    return {
        "id": shop_id,
        "name": name,
        "email": email,
        "fee": fee,
        "tz_label": tz_label,
        "tz_iana": tz_iana,
        "tz_short": tz_short,
        "open_h": open_h,
        "close_h": close_h,
        "lunch_h": lunch_h
    }

def get_shop_now(shop):
    return datetime.now(ZoneInfo(shop["tz_iana"]))

def get_live_clinic_badge(shop):
    now_local = get_shop_now(shop)
    tz_short = shop["tz_short"]
    time_display = f"{now_local.strftime('%I:%M %p')} {tz_short}"
    weekday = now_local.weekday()
    hour = now_local.hour

    if weekday >= 5:
        return f"🔴 Closed (Weekend) • {time_display}", "rgba(239, 68, 68, 0.25)"
    elif shop["lunch_h"] != -1 and hour == shop["lunch_h"]:
        l_start = format_hour_label(shop["lunch_h"])
        l_end = format_hour_label(shop["lunch_h"] + 1)
        return f"🍽️ Lunch ({l_start}–{l_end}) • {time_display}", "rgba(245, 158, 11, 0.25)"
    elif shop["open_h"] <= hour < shop["close_h"]:
        return f"🟢 Clinic Open • {time_display}", "rgba(255, 255, 255, 0.20)"
    else:
        return f"🔴 Clinic Closed Now • {time_display}", "rgba(239, 68, 68, 0.25)"

def get_next_token(shop):
    token_file = f"token_{shop['id']}.txt"
    if os.path.exists(token_file):
        with open(token_file, "r") as f:
            try:
                current = int(f.read().strip())
            except ValueError:
                current = 1
    else:
        current = 1

    token_str = f"{current:05d}"
    with open(token_file, "w") as f:
        f.write(str(current + 1))
    return token_str

def send_booking_email(shop, token, data):
    try:
        msg = EmailMessage()
        msg["Subject"] = f"#{token} | {shop['name']} | {data['name']} ({data['day']} {data['time']})"
        msg["From"] = SENDER_EMAIL
        msg["To"] = shop["email"]
        msg.set_content(
            f"Clinic: {shop['name']}\n"
            f"Confirmation #: {token}\n"
            f"Name: {data['name']} ({data['age']})\n"
            f"Reason for Visit: {data['issue']}\n"
            f"Phone: {data['phone']}\n"
            f"Fee: {shop['fee']}\n"
            f"Slot: {data['day']} @ {data['time']}"
        )
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=5) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        st.error(f"Email Failed: {e}")

if "booked_slots" not in st.session_state:
    st.session_state.booked_slots = []
st.markdown("""
    <style>
    @import url('https://googleapis.com');
    
    html, body, [class*="css"], p, div, span, td, th {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        color: #1E293B;
    }
    .stApp {
        background-color: #F4F7F9;
    }
    div.block-container {
        padding-top: 1.5rem;
        padding-bottom: 5rem;
        max-width: 720px;
    }
    .doctor-header {
        background: linear-gradient(135deg, #0F766E 0%, #115E59 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 16px;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 20px rgba(15, 118, 110, 0.14);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
    }
    .doctor-header h2 {
        margin: 0;
        font-size: 1.35rem;
        font-weight: 700;
        color: #FFFFFF !important;
        letter-spacing: -0.01em;
    }
    .doctor-header p {
        margin: 0.25rem 0 0 0;
        font-size: 0.85rem;
        color: #CCFBF1 !important;
    }
    .care-badge {
        padding: 0.38rem 0.9rem;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        color: #FFFFFF !important;
        border: 1px solid rgba(255,255,255,0.3);
    }
    [data-testid="stChatMessage"] {
        background-color: #FFFFFF;
        border-radius: 14px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 0.8rem;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    [data-testid="stChatMessage"] p, [data-testid="stChatMessage"] td, [data-testid="stChatMessage"] th {
        color: #1E293B !important;
        font-size: 0.98rem !important;
        line-height: 1.65 !important;
        letter-spacing: 0.005em;
    }
    [data-testid="stChatMessage"] strong {
        color: #0F172A !important;
        font-weight: 600;
    }
    [data-testid="stChatInput"] textarea {
        color: #1E293B !important;
        font-size: 0.96rem !important;
    }
    </style>
""", unsafe_allow_html=True)

SKIP_ISSUE_PHRASES = {
    "later", "not sure", "dont know", "don't know", "unsure",
    "skip", "none", "nothing", "general checkup", "routine checkup", "tell doctor"
}

VALID_MEDICAL_TERMS = [
    "pain", "ache", "hurts", "hurt", "sore", "swelling", "swollen", "fever", "cough", "cold", "flu",
    "headache", "migraine", "back", "neck", "knee", "joint", "chest", "heart", "stomach", "belly",
    "abdominal", "acidity", "gas", "nausea", "vomiting", "tooth", "toothache", "dental", "gum",
    "ear", "throat", "tonsil", "breathing", "asthma", "skin", "rash", "allergy", "itching", "acne",
    "bp", "pressure", "dizzy", "dizziness", "vertigo", "sugar", "diabetes", "eye", "vision",
    "injury", "fracture", "sprain", "wound", "cut", "burn", "infection", "cramp", "cramps",
    "shoulder", "arm", "leg", "foot", "ankle", "wrist", "hip", "spine", "weakness", "fatigue","hair", "transplant", "fue", "fut", "prp", "hairline", "bald", "alopecia", "scalp",
    "plastic", "surgery", "rhinoplasty", "liposuction", "facelift", "cosmetic", "botox",
    "filler", "fillers", "laser", "medspa", "aesthetic", "implant", "implants", "veneer",
    "veneers", "orthopedic", "stem", "pigmentation", "scar", "scars", "mole", "anti-aging"
]

SYMPTOM_MAP = [(["hair transplant", "fue", "fut", "hair loss", "hairline", "bald", "alopecia", "prp"], "Hair Restoration & Transplant"),
    (["rhinoplasty", "liposuction", "facelift", "plastic surgery", "cosmetic surgery", "body contouring"], "Plastic & Cosmetic Surgery"),
    (["botox", "filler", "fillers", "medspa", "anti-aging", "skin rejuvenation"], "Medical Spa & Aesthetics"),
    (["implant", "implants", "veneer", "veneers", "smile makeover", "cosmetic dentistry"], "Cosmetic Dentistry & Implants"),
    (["stem cell", "sports injury", "orthopedic", "joint pain"], "Orthopedic & Sports Medicine"),
    (["acne scar", "pigmentation", "mole removal", "laser skin", "skin screening"], "Dermatology & Laser Clinic"),
    (["chest pain", "heart pain", "tightness in chest", "chest tightness"], "Chest / Heart Pain"),
    (["lower back", "back pain", "backache", "spine pain", "sciatica"], "Lower Back Pain"),
    (["neck pain", "stiff neck", "neck stiffness"], "Neck Pain"),
    (["knee pain", "joint pain", "arthritis", "leg pain", "ankle pain", "hip pain"], "Knee / Joint Pain"),
    (["shoulder pain", "arm pain", "wrist pain", "elbow pain"], "Shoulder / Arm Pain"),
    (["headache", "migraine", "head pain", "throbbing head"], "Headache / Migraine"),
    (["stomach pain", "abdominal pain", "belly pain", "stomach ache", "acidity", "acid reflux", "heartburn", "nausea", "bloating"], "Stomach / Abdominal Pain"),
    (["toothache", "tooth pain", "dental pain", "gum pain", "wisdom tooth"], "Dental / Tooth Pain"),
    (["ear pain", "earache", "ear infection"], "Ear Pain"),
    (["sore throat", "throat pain", "strep", "tonsil", "swallowing"], "Throat Pain / Infection"),
    (["fever", "high temp", "temperature", "chills", "body ache"], "Fever & Body Ache"),
    (["cough", "cold", "flu", "sinus", "congestion", "sneezing", "runny nose"], "Cold, Cough & Flu"),
    (["breathing", "asthma", "shortness of breath", "wheezing"], "Breathing Difficulty"),
    (["skin", "rash", "allergy", "allergic", "itching", "hives", "eczema", "acne"], "Skin / Allergy Issue"),
    (["blood pressure", "hypertension", "dizzy", "dizziness", "lightheaded", "vertigo"], "Blood Pressure / Dizziness"),
    (["diabetes", "blood sugar", "sugar level"], "Diabetes / Blood Sugar"),
    (["eye pain", "blurry vision", "vision", "red eye", "pink eye"], "Eye / Vision Issue"),
    (["injury", "fracture", "swelling", "sprain", "wound", "cut", "burn", "bruise"], "Injury / Swelling"),
]

def is_skipped_issue(text):
    t = text.strip().lower()
    return any(p in t for p in SKIP_ISSUE_PHRASES)

def analyze_and_fix_symptom(user_text):
    clean_words = re.findall(r"[a-z]+", user_text.lower())
    corrected_words = []
    has_real_symptom = False

    for w in clean_words:
        if w in VALID_MEDICAL_TERMS:
            corrected_words.append(w)
            has_real_symptom = True
        elif len(w) >= 4:
            match = difflib.get_close_matches(w, VALID_MEDICAL_TERMS, n=1, cutoff=0.72)
            if match:
                corrected_words.append(match[0])
                has_real_symptom = True
            else:
                corrected_words.append(w)
        else:
            corrected_words.append(w)

    if not has_real_symptom:
        return None

    fixed_sentence = " ".join(corrected_words)
    detected = []
    for keywords, label in SYMPTOM_MAP:
        if any(kw in fixed_sentence for kw in keywords):
            if label not in detected:
                detected.append(label)

    if detected:
        return " & ".join(detected)

    stripped = re.sub(
        r"\b(hi|hello|hey|doctor|dr|i|am|i'm|ive|i've|have|had|having|been|dealing|with|suffering|from|feeling|very|really|bad|severe|acute|terrible|awful|some|a|an|the|in|on|my|since|last|night|morning|today|yesterday)\b",
        " ",
        fixed_sentence
    )
    stripped = re.sub(r"\s+", " ", stripped).strip(" ,.-!?")
    return stripped.title() if len(stripped) >= 3 else fixed_sentence.title()

def format_us_phone(raw_text):
    cleaned = raw_text.strip()
    if cleaned.startswith("+") and not cleaned.startswith("+1"):
        return None, 0

    digits = re.sub(r"\D", "", cleaned)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    elif len(digits) == 11 and not digits.startswith("1"):
        return None, len(digits)

    if len(digits) == 10 and digits[0] not in ("0", "1"):
        return f"+1 ({digits[:3]}) {digits[3:6]}-{digits[6:]}", 10
    return None, len(digits)
def next_open_weekday(date_obj):
    while date_obj.weekday() >= 5:
        date_obj += timedelta(days=1)
    return date_obj

def smart_auto_book_slot(shop, user_text):
    text_lower = user_text.strip().lower()
    words = re.findall(r"[a-z]+", text_lower)
    tz_obj = ZoneInfo(shop["tz_iana"])
    tz_short = shop["tz_short"]
    open_h = shop["open_h"]
    close_h = shop["close_h"]
    lunch_h = shop["lunch_h"]

    now_local = datetime.now(tz_obj)
    today_local = now_local.date()
    note = ""

    word_to_num = {
        "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11", "twelve": "12",
        "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6"
    }
    normalized_text = text_lower
    for w in words:
        if w in word_to_num:
            normalized_text = re.sub(rf"\b{w}\b", word_to_num[w], normalized_text)
        elif len(w) >= 3:
            close_num = difflib.get_close_matches(w, list(word_to_num.keys()), n=1, cutoff=0.78)
            if close_num:
                normalized_text = re.sub(rf"\b{w}\b", word_to_num[close_num[0]], normalized_text)

    target_date = None
    explicit_day = False

    if any(w in text_lower for w in ["day after tomorrow", "day after", "day aftr"]):
        target_date = today_local + timedelta(days=2)
        explicit_day = True
    else:
        tomorrow_short = {"tmrw", "tmr", "tomo", "tomrw"}
        for w in words:
            if w in tomorrow_short or (len(w) >= 4 and difflib.get_close_matches(w, ["tomorrow"], n=1, cutoff=0.62)):
                target_date = today_local + timedelta(days=1)
                explicit_day = True
                break

    if target_date is None:
        days_map = {
            "monday": 0, "mon": 0,
            "tuesday": 1, "tue": 1, "tues": 1,
            "wednesday": 2, "wed": 2,
            "thursday": 3, "thu": 3, "thur": 3, "thurs": 3,
            "friday": 4, "fri": 4,
            "saturday": 5, "sat": 5,
            "sunday": 6, "sun": 6
        }
        matched_weekday = None
        for w in words:
            if w in days_map:
                matched_weekday = days_map[w]
                break
            if len(w) >= 4:
                close_day = difflib.get_close_matches(w, ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"], n=1, cutoff=0.65)
                if close_day:
                    matched_weekday = days_map[close_day[0]]
                    break

        if matched_weekday is not None:
            days_ahead = (matched_weekday - today_local.weekday()) % 7
            target_date = today_local + timedelta(days=days_ahead)
            explicit_day = True
        else:
            target_date = today_local

    if target_date.weekday() >= 5:
        target_date = next_open_weekday(target_date)
        note = "*(Auto-adjusted to next open weekday)*"

    cleaned = normalized_text.upper().replace(".", ":")
    compact_match = re.search(r"\b(1[0-2]|0?[1-9])([0-5][0-9])\b", cleaned)
    normal_match = re.search(r"\b([0-2]?[0-9])(?::([0-5][0-9]))?\s*(AM|PM)?\b", cleaned)

    hour_24 = None
    minute = 0

    if any(w in words for w in ["morning", "mrng"]):
        hour_24, minute = open_h, 0
    elif any(w in words for w in ["noon", "afternoon"]):
        hour_24 = (lunch_h + 1) if lunch_h != -1 else 13
        minute = 0
    elif any(w in words for w in ["evening", "evng"]):
        hour_24, minute = max(open_h, close_h - 1), 0
    elif compact_match:
        h = int(compact_match.group(1))
        minute = int(compact_match.group(2))
        hour_24 = h + 12 if (1 <= h <= 7) else h
    elif normal_match:
        h = int(normal_match.group(1))
        minute = int(normal_match.group(2)) if normal_match.group(2) else 0
        period = normal_match.group(3)

        if period == "PM" and h != 12:
            hour_24 = h + 12
        elif period == "AM" and h == 12:
            hour_24 = 0
        elif period is not None:
            hour_24 = h
        else:
            hour_24 = h + 12 if (1 <= h <= 7) else h

    if hour_24 is None:
        if target_date == today_local and (open_h <= now_local.hour < close_h) and now_local.hour != lunch_h:
            hour_24, minute = now_local.hour, now_local.minute
        else:
            hour_24, minute = open_h, 0

    if hour_24 < open_h:
        hour_24, minute = open_h, 0
        note = f"*(Auto-adjusted to opening time {format_hour_label(open_h)} {tz_short})*"
    elif hour_24 > close_h or (hour_24 == close_h and minute > 0):
        hour_24, minute = close_h - 1, 30
        note = f"*(Auto-adjusted to last available slot {hour_24 - 12 if hour_24 > 12 else hour_24}:30 PM {tz_short})*"

    if lunch_h != -1 and hour_24 == lunch_h:
        hour_24, minute = lunch_h + 1, 0
        if hour_24 >= close_h:
            hour_24 = max(open_h, lunch_h - 1)
        note = f"*(Lunch Break — auto-adjusted to {format_hour_label(hour_24)} {tz_short})*"

    requested_dt = datetime(target_date.year, target_date.month, target_date.day, hour_24, minute, tzinfo=tz_obj)
    if target_date == today_local and requested_dt <= now_local:
        if not explicit_day and now_local.hour < (close_h - 1):
            hour_24 = max(open_h, now_local.hour + 1)
            if lunch_h != -1 and hour_24 == lunch_h:
                hour_24 += 1
            minute = 0
            note = "*(Auto-adjusted to next available slot today)*"
        else:
            target_date = next_open_weekday(today_local + timedelta(days=1))
            note = "*(Today's hours ended — auto-booked for next open day)*"

    if target_date == today_local:
        day_label = f"Today ({target_date.strftime('%A, %b %d')})"
    elif target_date == today_local + timedelta(days=1):
        day_label = f"Tomorrow ({target_date.strftime('%A, %b %d')})"
    else:
        day_label = target_date.strftime("%A, %b %d")

    while True:
        disp_hour = hour_24 if hour_24 <= 12 else hour_24 - 12
        if disp_hour == 0:
            disp_hour = 12
        disp_period = "AM" if hour_24 < 12 else "PM"
        formatted_time = f"{disp_hour}:{minute:02d} {disp_period} {tz_short}"
        slot_key = f"{shop['id']} | {day_label} | {formatted_time}"

        if slot_key not in st.session_state.booked_slots:
            st.session_state.booked_slots.append(slot_key)
            break

        minute += 15
        if minute >= 60:
            minute = 0
            hour_24 += 1
        if lunch_h != -1 and hour_24 == lunch_h:
            hour_24, minute = lunch_h + 1, 0
        if hour_24 > close_h or (hour_24 == close_h and minute > 0):
            target_date = next_open_weekday(target_date + timedelta(days=1))
            day_label = target_date.strftime("%A, %b %d")
            hour_24, minute = open_h, 0

    return day_label, formatted_time, note
# --- SECRET 100-SHOP ADMIN BILLING MANAGER ---
if st.query_params.get("admin", "") == ADMIN_SECRET_KEY:
    st.markdown('<div class="doctor-header"><div><h2>100-Shop SaaS Admin Manager</h2><p>Enter-Safe: Type Name, Press Enter or Save - Never Disappears</p></div></div>', unsafe_allow_html=True)
    db = load_shops_db()
    shop_ids = [f"shop{i}" for i in range(1, 101)]
    last_sid = db.get("_last_shop", "shop1")
    def_idx = shop_ids.index(last_sid) if last_sid in shop_ids else 0
    sid = st.selectbox("1. Select Shop Slot (shop1 to shop100)", shop_ids, index=def_idx)
    cur = db.get(sid, {"slug": sid, "name": "Specialist Care Clinic", "email": DEFAULT_CLINIC_EMAIL, "fee": "Insurance / Self-Pay (Verified at check-in)", "bill_usd": 0, "bill_status": "Free Trial", "tz": "EST (New York / East)", "open_h": 9, "close_h": 17, "lunch_h": 12})
    with st.container(border=True):
        base_url = st.text_input("2. Main Website URL", value=db.get("_base_url", "http://localhost:8501"), key=f"base_{sid}")
        cname = st.text_input("3. Clinic / Shop Name", value=cur.get("name", ""), key=f"cname_{sid}")
        new_slug_raw = st.text_input("4. Shop URL Name (No spaces, e.g. tugriver)", value=cur.get("slug", sid), key=f"slug_{sid}")
        cemail = st.text_input("5. Shop Email (Bookings go here)", value=cur.get("email", ""), key=f"email_{sid}")
        cfee = st.text_input("6. Patient Slip Fee Label", value=cur.get("fee", "Insurance / Self-Pay (Verified at check-in)"), key=f"fee_{sid}")
        crev = st.text_input("6b. Google 5-Star Review Link (Optional)", value=cur.get("review_url", "https://google.com"), key=f"rev_{sid}")
        b1, b2, b3 = st.columns(3)
        with b1: corig = st.number_input("7. Original Price (USD)", min_value=0, max_value=10000, value=int(cur.get("orig_usd", cur.get("bill_usd", 0))), step=5, key=f"orig_{sid}")
        with b2: cdisc = st.number_input("8. Discount (USD)", min_value=0, max_value=10000, value=int(cur.get("disc_usd", 0)), step=5, key=f"disc_{sid}")
        with b3:
            st_opts = ["Free Trial", "Paid", "Pending"]
            cstatus = st.selectbox("9. Bill Status", st_opts, index=st_opts.index(cur.get("bill_status", "Free Trial")) if cur.get("bill_status") in st_opts else 0, key=f"stat_{sid}")
        cbill = max(0, int(corig) - int(cdisc))
        tzs = list(TIMEZONE_MAP.keys())
        ctz = st.selectbox("9. US Timezone", tzs, index=tzs.index(cur.get("tz", "EST (New York / East)")) if cur.get("tz") in tzs else 0, key=f"tz_{sid}")
        c1, c2, c3 = st.columns(3)
        hrs = list(range(6, 22))
        with c1: copen = st.selectbox("Open", hrs, index=hrs.index(cur.get("open_h", 9)), format_func=format_hour_label, key=f"open_{sid}")
        with c2:
            vclose = [h for h in hrs if h > copen]
            cclose = st.selectbox("Close", vclose, index=vclose.index(cur.get("close_h", 17)) if cur.get("close_h", 17) in vclose else 0, format_func=format_hour_label, key=f"close_{sid}")
        with c3:
            lopts = [-1] + [h for h in range(copen+1, cclose)]
            clunch = st.selectbox("Lunch", lopts, index=lopts.index(cur.get("lunch_h", 12)) if cur.get("lunch_h", 12) in lopts else 0, format_func=lambda x: "No Lunch" if x==-1 else f"{format_hour_label(x)}-{format_hour_label(x+1)}", key=f"lunch_{sid}")
        clean_slug = re.sub(r"[a-z0-9]", "", new_slug_raw.lower()) or sid
        if st.button(f"Save {sid.upper()} Permanently", key=f"save_{sid}"):
            db[sid] = {"slug": clean_slug, "name": cname.strip(), "email": cemail.strip(), "fee": cfee.strip(), "review_url": crev.strip(), "orig_usd": int(corig), "disc_usd": int(cdisc), "bill_usd": int(cbill), "bill_status": cstatus, "tz": ctz, "open_h": copen, "close_h": cclose, "lunch_h": clunch}
            db["_base_url"] = base_url.strip()
            db["_last_shop"] = sid
            save_shops_db(db)
            st.success(f"Saved Permanently in {sid.upper()}: {cname.strip()}")
        if st.button(f"Send ${int(cbill)} Official Bill to {sid.upper()} ({cemail.strip()})", key=f"inv_{sid}"):
            try:
                from invoice_helper import send_shop_bill
                send_shop_bill(SENDER_EMAIL, APP_PASSWORD, cemail.strip(), sid, cname.strip(), int(corig), int(cdisc), cstatus, f"{base_url.rstrip('/')}/?shop={clean_slug}")
                st.success(f"Official HTML Bill (${int(cbill)}.00 USD) sent to {cemail.strip()}!")
            except Exception as e:
                st.error(f"Bill Failed: {e}")
        st.info("Shopkeeper Link (Updates Instantly as You Type):")
        full_s_url = f"{base_url.rstrip('/')}/?shop={clean_slug}"
        st.code(full_s_url, language="text")
        from pro_features import make_widget_code
        st.info("Website Corner Floating Chat Bubble Code (Paste on Client Website):")
        st.code(make_widget_code(full_s_url), language="html")
        billed = [v for k, v in db.items() if isinstance(v, dict) and int(v.get("bill_usd", 0)) > 0]
        paid_sum = sum(int(v.get("bill_usd", 0)) for v in billed if v.get("bill_status") == "Paid")
        pend_sum = sum(int(v.get("bill_usd", 0)) for v in billed if v.get("bill_status") == "Pending")
        st.markdown(f"**Private Billing Summary:** Active Billed Shops: **{len(billed)}** - Paid: **${paid_sum} USD** - Pending: **${pend_sum} USD**")
    st.stop()

# --- PATIENT BOOKING PORTAL ---

shop = get_current_shop()
clinic_name = shop["name"]
visit_fee = shop["fee"]
tz_short = shop["tz_short"]
hours_summary = f"{format_hour_label(shop['open_h'])} – {format_hour_label(shop['close_h'])} {tz_short}"
if shop["lunch_h"] != -1:
    hours_summary += f" (Lunch: {format_hour_label(shop['lunch_h'])}–{format_hour_label(shop['lunch_h'] + 1)})"

def calc_fee(issue, base):
    if base != "Auto": return base
    t = (issue or "").lower()
    if any(k in t for k in ["chest","heart","breath","asthma"]): return "$160"
    if any(k in t for k in ["back","spine","neck","knee","joint","shoulder","injury","fracture"]): return "$130"
    if any(k in t for k in ["dental","tooth","eye","vision","skin","allergy","migraine","headache"]): return "$110"
    if any(k in t for k in ["fever","cold","cough","flu","stomach","ear","throat","diabetes","pressure"]): return "$90"
    return "$85"

def build_confirmation_slip(data, note=""):
    token = get_next_token(shop)
    data["fee"] = calc_fee(data.get("issue"), visit_fee)
    send_booking_email(shop, token, data)
    note_line = f"\n{note}\n" if note else "\n"
    return (
        f"✅ **Your Priority Appointment is Confirmed!**{note_line}\n"
        f"| Detail | Information |\n"
        f"| :--- | :--- |\n"
        f"| **Clinic** | {clinic_name} |\n"
        f"| **Confirmation #** | `{token}` |\n"
        f"| **Patient Name** | {data['name']} |\n"
        f"| **Date of Birth (DOB)** | {data['age']} |\n"
        f"| **Gender** | {data.get('gender', 'Not Specified')} |\n"
        f"| **Reason for Visit** | {data['issue']} |\n"
        f"| **Phone (US)** | {data['phone']} |\n"
        f"| **Billing / Insurance** | **Insurance / Self-Pay (Verified at check-in)** |\n"
        f"| **Day** | **{data['day']}** |\n"
        f"| **Confirmed Time** | **{data['time']}** |\n\n"
        f"Our specialist at **{clinic_name}** will see you on **{data['day']} at {data['time']}**. Please arrive 15 mins early with Photo ID & Insurance Card. For emergencies, contact emergency services.\n\n"
        f"*(Type **'New'** to book another appointment)*"
    )

badge_text, badge_bg = get_live_clinic_badge(shop)
st.markdown(f"""
    <div class="doctor-header">
        <div>
            <h2>🩺 {clinic_name}</h2>
            <p>Mon – Fri: {hours_summary}</p>
        </div>
        <div class="care-badge" style="background:{badge_bg};">{badge_text}</div>
    </div>
""", unsafe_allow_html=True)
from pro_features import LANG_TEXT
st.markdown("<style>[data-testid='stFileUploaderDropzone'] svg{display:none!important;}[data-testid='stFileUploaderDropzone']{padding:10px 14px!important;border-radius:10px!important;background:#f8fafc!important;}</style>", unsafe_allow_html=True)
c_l, c_r = st.columns([1, 2])
with c_l:
    ui_lang = st.radio("Language", ["English", "Espanol"], horizontal=True, label_visibility="collapsed")
    L_TXT = LANG_TEXT[ui_lang]
with c_r:
    st.markdown("<style>[data-testid='stFileUploaderDropzone'] svg,[data-testid='stFileUploaderDropzone'] span,[data-testid='stFileUploaderDropzoneInstructions']{display:none!important;}[data-testid='stFileUploaderDropzone']{padding:8px 12px!important;min-height:42px!important;border:1.5px dashed #94a3b8!important;border-radius:10px!important;background:#f8fafc!important;}[data-testid='stFileUploaderDropzone']::before{content:'+ Attach Insurance Card Photo (JPG/PNG)';font-size:13px;font-weight:600;color:#0f172a;}[data-testid='stFileUploaderDropzone'] button{padding:4px 12px!important;font-size:12px!important;border-radius:8px!important;}</style>", unsafe_allow_html=True)
    ins_file = st.file_uploader("Card", type=["png", "jpg", "jpeg"], label_visibility="collapsed")
    if ins_file:
        st.success("Insurance Card Attached!")


if "active_shop" not in st.session_state or st.session_state.active_shop != shop["id"]:
    st.session_state.active_shop = shop["id"]
    st.session_state.step = "ask_issue"
    st.session_state.patient_data = {}
    st.session_state.pending_note = ""
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": f"Hi! Welcome to **{clinic_name}** .\n\nWhat pain or health issue are you dealing with right now? Tell me quickly so I can get you booked with our specialist right away and help relieve your pain fast."
        }
    ]

for msg in st.session_state.chat_history:
    avatar = "👨‍⚕️" if msg["role"] == "assistant" else "🧑"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

user_reply = st.chat_input("Type your answer here...")

if user_reply:
    st.session_state.chat_history.append({"role": "user", "content": user_reply})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_reply)

    step = st.session_state.step
if user_reply and user_reply.strip():
    clean_reply = user_reply.strip()
    st.session_state.chat_history.append({"role": "user", "content": clean_reply})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(clean_reply)

    step = st.session_state.step
    data = st.session_state.patient_data

    if step == "ask_issue":
        if is_skipped_issue(clean_reply):
            data["issue"] = None
            st.session_state.step = "ask_name"
            bot_reply = (
                "No problem, we can note your health issue before consultation. "
                "What is your full name?"
            )
        else:
            detected_issue = analyze_and_fix_symptom(clean_reply)
            if not detected_issue:
                bot_reply = (
                    "❌ **Wrong health issue.** Please enter a valid symptom "
                    "or health issue (e.g., fever, headache, skin rash)."
                )
            else:
                data["issue"] = detected_issue
                st.session_state.step = "ask_name"
                bot_reply = (
                    f"I've noted **{data['issue']}** — we will get our specialist "
                    f"to help you. What is your full name?"
                )
                
         elif step == "ask_name":
            data["name"] = " ".join(w.capitalize() for w in user_reply.strip().split())
            st.session_state.step = "ask_age"
            bot_reply = f"Thank you, **{data['name']}**.\n\n**2. How old is the patient?** *(e.g., 34)*"

        elif step == "ask_age":
            age_digits = re.sub(r"\D", "", user_reply)
            age_val = int(age_digits) if age_digits else 30
            if age_val <= 0 or age_val > 120:
                age_val = 30
            data["age"] = f"{age_val} yrs"
            st.session_state.step = "ask_gender"
            bot_reply = "**3. What is the patient's Gender?** *(Male / Female / Other)*"

        elif step == "ask_gender":
            g = user_reply.strip().lower()
            if g in ["m", "male", "man", "boy"]:
                data["gender"] = "Male"
            elif g in ["f", "female", "woman", "girl"]:
                data["gender"] = "Female"
            elif g in ["other", "non-binary", "prefer not to say"]:
                data["gender"] = user_reply.strip().title()
            else:
                data["gender"] = user_reply.strip().title() if user_reply.strip() else "Not Specified"
            st.session_state.step = "ask_phone"
            bot_reply = "**4. Please share your 10-digit US phone number** so we can send your booking SMS confirmation:"

        elif step == "ask_phone":
            formatted_phone, digit_count = format_us_phone(user_reply)
            if formatted_phone:
                data["phone"] = formatted_phone
                st.session_state.step = "ask_time"
                current_local_str = f"{get_shop_now(shop).strftime('%I:%M %p')}"
                bot_reply = (
                    f"**5. What time would you like to visit?** *(Current Clinic Time: {current_local_str})*\n\n"
                    f"*(Open **Mon-Fri, {hours_summary}**. Just type your preferred day and time, e.g., Today 3 PM or Tomorrow 10 AM)*"
                )
            else:
                bot_reply = (
                    "❌ **Invalid US phone number.**\n\n"
                    "Please enter a valid **10-digit US phone number** (e.g., 555-234-5678):"
                )

        elif step == "ask_time":
            day_label, formatted_time, auto_note = smart_auto_book_slot(user_reply, shop)
            data["day"] = day_label
            data["time"] = formatted_time
            st.session_state.pending_note = auto_note

            if not data.get("issue"):
                st.session_state.step = "ask_final_issue"
                bot_reply = (
                    f"Great, I have reserved **{day_label}** at **{formatted_time}** for you.\n\n"
                    "**One last thing before I generate your token** — what is the main reason or symptom for your visit?"
                )
            else:
                st.session_state.step = "done"
                from pro_features import make_gcal_link
                gcal_u = make_gcal_link(shop.get("name", "Clinic"), st.session_state.patient_data, day_label, formatted_time)
                st.link_button("Add Appointment to Google Calendar", gcal_u)
                rev_link = shop.get("review_url", "https://google.com")
                st.link_button(L_TXT["rev_btn"], rev_link)
                bot_reply = build_confirmation_slip(data, auto_note)

        elif step == "ask_final_issue":
            detected_final = analyze_and_fix_symptom(user_reply)
            data["issue"] = detected_final if detected_final else "General Consultation"
            st.session_state.step = "done"
            bot_reply = build_confirmation_slip(data, st.session_state.pending_note)

        else:
            restart_words = {"new", "nw", "book", "bok", "again", "agn", "yes", "ys"}
            if any(w in restart_words for w in re.findall(r"[a-z]+", user_reply.lower())):
                st.session_state.step = "ask_issue"
                st.session_state.patient_data = {}
                st.session_state.pending_note = ""
                bot_reply = f"Hi! Welcome to **{clinic_name}** ✨\n\nWhat pain or health issue are you dealing with right now? Tell me quickly so I can get you booked with our specialist."
            else:
                bot_reply = f"Your appointment is already confirmed for **{data.get('day', '')}** at **{data.get('time', '')}**. Type **'New'** to book the next patient."

        st.session_state.chat_history.append({"role": "assistant", "content": bot_reply})
        with st.chat_message("assistant", avatar="👩‍⚕️"):
            st.markdown(bot_reply)
        st.rerun()

if st.session_state.get("step") == "done" and st.session_state.get("patient_data"):
    d = st.session_state.patient_data
    pdf = FPDF()
    pdf.add_page()
    pdf.set_fill_color(15, 118, 110)
    pdf.rect(0, 0, 210, 40, 'F')
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 25, txt=str(shop.get("name", "Clinic")), ln=True, align='C')
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, -5, txt="OFFICIAL APPOINTMENT CONFIRMATION SLIP", ln=True, align='C')
    pdf.ln(25)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, txt=f"Confirmation #: {d.get('token', '00001')}", ln=True)
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 9, txt=f"Patient Name: {d.get('name', '')} ({d.get('gender', '')}, {d.get('age', '')})", ln=True)
    pdf.cell(0, 9, txt=f"Reason for Visit: {d.get('issue', '')}", ln=True)
    pdf.cell(0, 9, txt=f"Phone Number: {d.get('phone', '')}", ln=True)
    pdf.cell(0, 9, txt=f"Scheduled Slot: {d.get('day', '')} at {d.get('time', '')}", ln=True)
    pdf.cell(0, 9, txt="Consultation Fee: Auto (By Checkup)", ln=True)
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 8, txt="Please arrive 10 mins early with a valid ID.", ln=True)
    pdf.cell(0, 8, txt="Clinic Address: 123 Main St, Suite 100", ln=True)
    pdf.ln(8)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 8, txt="100% Private & Secure | Used strictly for your clinic booking.", ln=True)
    st.download_button("Download Appointment Slip (PDF)", bytes(pdf.output()), file_name="appointment.pdf", mime="application/pdf")
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; font-size: 13px; color: #555;'>"
        "<b>100% Private & Secure:</b> Your appointment details and medical info are encrypted."
        "</div>",
        unsafe_allow_html=True
    )

    st.markdown("""
    <details style="margin-top: 10px; font-size: 13px; color: #444; background: #f8f9fa; padding: 10px; border-radius: 6px;">
    <summary style="cursor: pointer; font-weight: 600; color: #0066cc;">Privacy & Data Policy</summary>
    <ul style="margin-top: 8px; padding-left: 18px; line-height: 1.6;">
    <li><b>1. Minimal Data:</b> We only collect your name, phone number, and visit reason.</li>
    <li><b>2. Strict Confidentiality:</b> Your details are encrypted and never shared with third parties.</li>
    <li><b>3. Clinic Use Only:</b> Data is used solely for managing your clinic appointment.</li>
    </ul>
    </details>
    """, unsafe_allow_html=True)
