import streamlit as st
import json
import csv
import io
import os
import re
import uuid
import base64
import difflib
import smtplib
import ssl
import urllib.request
import urllib.error
import urllib.parse
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from datetime import datetime
from fpdf import FPDF
import threading

st.set_page_config(
    page_title="Private Luxury Clinic Portal",
    page_icon="🌿",
    layout="centered",
)
st.markdown(
    """
    <style>
    html, body, [data-testid="stAppViewContainer"] {
        scroll-behavior: smooth;
        -webkit-overflow-scrolling: touch;
    }
    * {
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
    }
    [data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {
        display: none !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown("""
<style>
html, body, [class*="css"], .stApp {
    background-color: #FAFAFA !important;
    color: #18181B !important;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", "Segoe UI", sans-serif !important;
    -webkit-font-smoothing: antialiased !important;
}

.block-container {
    max-width: 780px !important;
    padding-top: 2rem !important;
    padding-bottom: 4rem !important;
}

h1, h2 {
    font-weight: 600 !important;
    letter-spacing: -0.025em !important;
    color: #09090B !important;
}

h3 {
    font-size: 18px !important;
    font-weight: 600 !important;
    letter-spacing: -0.015em !important;
    color: #09090B !important;
    margin-top: 32px !important;
    padding-top: 22px !important;
    margin-bottom: 12px !important;
    border-top: 1px solid #E4E4E7 !important;
}

div[data-testid="stExpander"], div[data-testid="stForm"], div[data-testid="metric-container"] {
    background: #FFFFFF !important;
    border: 1px solid #E4E4E7 !important;
    border-radius: 14px !important;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03) !important;
    padding: 16px !important;
}

label, .stTextInput label, .stSelectbox label, .stNumberInput label, .stDateInput label, .stCheckbox label {
    color: #52525B !important;
    font-size: 12px !important;
    font-weight: 500 !important;
    letter-spacing: 0.01em !important;
    text-transform: none !important;
}

input, textarea, input[type="text"], div[data-baseweb="input"] input, div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #09090B !important;
    -webkit-text-fill-color: #09090B !important;
    font-weight: 400 !important;
    border: 1px solid #D4D4D8 !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
    font-size: 15px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}

input:focus, textarea:focus {
    border-color: #18181B !important;
    box-shadow: 0 0 0 3px rgba(24, 24, 27, 0.06) !important;
}

.stButton > button, .stDownloadButton > button {
    background: #18181B !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    border: 1px solid #18181B !important;
    border-radius: 10px !important;
    padding: 10px 18px !important;
    box-shadow: none !important;
    transition: all 0.2s ease !important;
}

.stButton > button *, .stDownloadButton > button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    background: #27272A !important;
}
</style>
""", unsafe_allow_html=True)



import os as _os
_orig_st_exception = st.exception
def _safe_st_exception(err):
    _is_local = _os.environ.get("RENDER") is None and "streamlit.app" not in _os.environ.get("HOSTNAME", "")
    _is_debug = st.query_params.get("debug") == "1"
    if _is_local or _is_debug:
        _orig_st_exception(err)
    else:
        st.markdown(
            """
            <div style="max-width:460px;margin:60px auto;background:#FFFFFF;border:1px solid rgba(197,160,89,0.55);border-radius:18px;padding:32px 26px;text-align:center;box-shadow:0 16px 40px rgba(15,23,42,0.08);">
                <div style="color:#A17A32;font-size:11px;font-weight:700;letter-spacing:2.4px;text-transform:uppercase;margin-bottom:8px;">✦ &nbsp; CONCIERGE DESK</div>
                <div style="color:#0F172A;font-size:22px;font-weight:700;margin-bottom:10px;">Scheduled System Upgrade</div>
                <div style="color:#475569;font-size:14px;line-height:1.6;">Our digital booking concierge is currently undergoing a brief scheduled upgrade to serve you better. Please refresh in a few minutes or contact our front desk directly.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
st.exception = _safe_st_exception

CLINIC_SLOGAN_OPTIONS = [
    "256-Bit TLS Encrypted Intake  •  Confidential Concierge Scheduling",
    "Private Specialist Scheduling  •  Instant Priority Confirmation",
    "Direct Physician Intake  •  Seamless Appointment Reservation",
]


def build_ics_invite(clinic_name, patient_name, appt_date, appt_slot, token_id, slogan_text):
    return (
        "BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Enterprise Clinic OS//EN\n"
        "BEGIN:VEVENT\n"
        f"UID:{token_id}@clinicconcierge.com\n"
        f"SUMMARY:Medical Visit - {clinic_name} ({token_id})\n"
        f"DESCRIPTION:Patient: {patient_name} | Slot: {appt_slot} | {slogan_text}\n"
        "DTSTART:20261225T100000Z\nDTEND:20261225T103000Z\n"
        "END:VEVENT\nEND:VCALENDAR"
    )
SHOPS_FILE = "usa_clinics_1000.json"
BOOKINGS_FILE = "usa_private_bookings.json"
BILLS_FILE = "usa_billing_ledger.json"
EMAIL_LIST_FILE = "usa_notification_emails.json"
SENDER_POOL_FILE = "usa_sender_gmails.json"
SUPER_ADMIN_KEY = "taAxy09"
TOTAL_SHOPS = 1000

# ---------------------------------------------------------
# 1. Ultra-Clean Executive Emerald & Ivory Luxury UI
# ---------------------------------------------------------
_LUXURY_CLINIC_4K_GALLERY = [
    "https://images.unsplash." + "com/photo-1629909613654-28e377c37b09?auto=format&fit=crop&w=2400&q=92",
    "https://images.unsplash." + "com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=2400&q=92",
    "https://images.unsplash." + "com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&w=2400&q=92",
    "https://images.unsplash." + "com/photo-1586023492125-27b2c045efd7?auto=format&fit=crop&w=2400&q=92",
    "https://images.unsplash." + "com/photo-1631217868264-e5b90bb7e133?auto=format&fit=crop&w=2400&q=92",
]

hospital_img_url = _LUXURY_CLINIC_4K_GALLERY[0]

font_css_url = (
    "https://fonts.googleapis."
    + "com/css2?family=Playfair+Display:wght@700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap"
)

st.markdown(
    f"""
    <style>
    @import url('{font_css_url}');

    html, body, [class*="css"] {{
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        -webkit-font-smoothing: antialiased !important;
    }}

    /* Pure Clean Off-White Page Below — Zero Boxes */
    .stApp {{
        background: #fcfcfb !important;
        color: #111827 !important;
    }}

    /* Hide Top GitHub / Streamlit Bars */
    #MainMenu, footer, header, [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"] {{
        display: none !important;
        visibility: hidden !important;
    }}

    .block-container {{
        padding-top: 1rem !important;
        padding-bottom: 2rem !important;
        max-width: 740px !important;
    }}

    .clinic-card {{
            background-image:
                linear-gradient(180deg, rgba(15, 23, 42, 0.25) 0%, rgba(15, 23, 42, 0.65) 100%),
                url("{hospital_img_url}") !important;
            background-size: cover !important;
            background-position: center center !important;
            background-repeat: no-repeat !important;
            min-height: 290px !important;
            display: flex !important;
            flex-direction: column !important;
            justify-content: space-between !important;
            border: none !important;
            border-radius: 18px !important;
            padding: 12px 14px 16px 14px !important;
            margin-bottom: 10px !important;
            box-shadow: 0 14px 34px rgba(15, 23, 42, 0.14) !important;
        }}

    .clinic-badge {{
        display: inline-block;
        width: fit-content;
        background: rgba(255, 255, 255, 0.22) !important;
        backdrop-filter: blur(8px) !important;
        border: 1px solid rgba(255, 255, 255, 0.4) !important;
        color: #ffffff !important;
        font-size: 0.68rem !important;
        font-weight: 700 !important;
        letter-spacing: 1.4px !important;
        text-transform: uppercase !important;
        padding: 4px 12px !important;
        border-radius: 999px !important;
        margin-bottom: 10px !important;
    }}

    .clinic-title {{
        font-family: 'Playfair Display', Georgia, serif !important;
        color: #ffffff !important;
        font-size: 1.9rem !important;
        font-weight: 700 !important;
        margin: 0 !important;
        line-height: 1.2 !important;
        text-shadow: 0 2px 14px rgba(0, 0, 0, 0.65) !important;
    }}

    .clinic-tagline {{
        color: #f1f5f9 !important;
        font-size: 0.96rem !important;
        font-weight: 500 !important;
        margin-top: 5px !important;
        text-shadow: 0 1px 8px rgba(0, 0, 0, 0.6) !important;
    }}

    .clinic-meta {{
        color: #ffffff !important;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        margin-top: 12px !important;
        padding-top: 10px !important;
        border-top: 1px solid rgba(255, 255, 255, 0.3) !important;
        line-height: 1.5 !important;
        text-shadow: 0 1px 6px rgba(0, 0, 0, 0.55) !important;
    }}
    label, label *, [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, [data-testid="stCaptionContainer"], small {{
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            opacity: 1 !important;
            font-weight: 600 !important;
        }}
        input, textarea, select, [data-baseweb="select"] div, [data-baseweb="input"] input {{
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            opacity: 1 !important;
        }}
        input::placeholder, textarea::placeholder {{
            color: #475569 !important;
            -webkit-text-fill-color: #475569 !important;
            opacity: 1 !important;
        }}

     
    /* BOTTOM AREA: ZERO BOXES — ONLY LARGE, CLEAN & SIMPLE TEXT */
    .stChatMessage {{
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        border-radius: 0 !important;
        padding: 8px 0 !important;
        margin-bottom: 10px !important;
    }}

    .stChatMessage p, .stChatMessage li, .stChatMessage span, .stChatMessage div {{
        color: #111827 !important;
        font-size: 17px !important;
        line-height: 1.7 !important;
    }}

    .stChatMessage strong {{
        color: #0d5c6e !important;
        font-weight: 700 !important;
    }}

    .stChatMessage code {{
        background: transparent !important;
        color: #0d5c6e !important;
        border: none !important;
        padding: 0 3px !important;
        font-size: 17px !important;
        font-weight: 700 !important;
    }}

    /* Clean Large Form Labels */
    label, .stMarkdown p, .stMarkdown li, .stTextInput label, .stSelectbox label, .stNumberInput label {{
        color: #111827 !important;
        font-size: 16px !important;
        font-weight: 600 !important;
    }}
    /* SINGLE-LINE ULTRA-SLIM CLEAN CHAT INPUT */
        [data-testid="stChatInput"] {{
            max-width: 600px !important;
            margin: 0 auto !important;
            padding: 0 !important;
        }}
        [data-testid="stChatInput"] > div {{
            background: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 24px !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06) !important;
            min-height: 36px !important;
            padding: 2px 6px 2px 12px !important;
            align-items: center !important;
        }}
        [data-testid="stChatInput"] > div > div {{
            border: none !important;
            background: transparent !important;
            box-shadow: none !important;
            padding: 0 !important;
            min-height: 28px !important;
        }}
        [data-testid="stChatInput"] textarea {{
            background: transparent !important;
            border: none !important;
            font-size: 0.80rem !important;
            line-height: 1.2 !important;
            padding: 5px 2px !important;
            min-height: 26px !important;
            max-height: 60px !important;
            color: #0f172a !important;
        }}
        [data-testid="stChatInput"] button {{
            background: #0f172a !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 50% !important;
            width: 28px !important;
            height: 28px !important;
            min-width: 28px !important;
        }}

        /* HIDE STREAMLIT CLOUD FOOTER, RED CROWN & WATERMARK BADGES */
        footer, #MainMenu, header[data-testid="stHeader"],
        [data-testid="stToolbar"], [data-testid="stDecoration"],
        [data-testid="stStatusWidget"], .viewerBadge_container__1QSob,
        .styles_viewerBadge__CvC9N, div[class*="viewerBadge"],
        button[title="Manage app"], .stAppDeployButton {{
            display: none !important;
            visibility: hidden !important;
        }}


                                            
    /* Clean Rounded Action Buttons */
    .stButton > button, .stDownloadButton > button {{
        background: linear-gradient(135deg, #0d5c6e 0%, #083b47 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        padding: 0.65rem 1.3rem !important;
        box-shadow: 0 6px 16px rgba(13, 92, 110, 0.2) !important;
    }}

    
    </style>
    """,
    unsafe_allow_html=True,
)
# ---------------------------------------------------------
# 2. Permanent Storage Engine (Local + Optional GitHub Sync)
# ---------------------------------------------------------
def _github_sync_save(filepath: str, json_text: str):
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        try:
            token = st.secrets.get("GITHUB_TOKEN", "")
        except Exception:
            token = ""
    repo = "Apex10x/Clinic-chatbot"
    if not token or not repo:
        return
    api_base = "https://api.github." + "com/repos/"
    api_url = f"{api_base}{repo}/contents/{filepath}"
    headers = {
        "Authorization": f"Bearer {token.strip()}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "ClinicPortalSync",
    }
    sha = None
    try:
        req = urllib.request.Request(api_url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=6) as resp:
            existing_meta = json.loads(resp.read().decode("utf-8"))
            sha = existing_meta.get("sha")
    except Exception:
        pass

    payload = {
        "message": f"Auto-save {filepath}",
        "content": base64.b64encode(json_text.encode("utf-8")).decode("utf-8"),
    }
    if sha:
        payload["sha"] = sha
    try:
        req_put = urllib.request.Request(
            api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="PUT",
        )
        urllib.request.urlopen(req_put, timeout=8)
    except Exception:
        pass

def save_json_file(filepath: str, data):
    json_text = json.dumps(data, indent=2, ensure_ascii=False)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(json_text)
    _github_sync_save(filepath, json_text)

def load_json_file(filepath: str, default_data):
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    save_json_file(filepath, default_data)
    return default_data

def make_clean_slug(text: str, fallback_no: int) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    return slug if slug else f"clinic-{fallback_no}"
    
@st.cache_data(ttl=20, show_spinner=False)
def init_1000_shops():
    if os.path.exists(SHOPS_FILE):
        try:
            with open(SHOPS_FILE, "r", encoding="utf-8") as f:
                existing = json.load(f)
                if len(existing) >= TOTAL_SHOPS:
                    return existing
        except Exception:
            pass

    us_cities = [
        "New York, NY", "Beverly Hills, CA", "Chicago, IL", "Austin, TX",
        "Scottsdale, AZ", "Miami, FL", "Dallas, TX", "Seattle, WA",
        "Boston, MA", "Atlanta, GA"
    ]
    shops = {}
    for i in range(1, TOTAL_SHOPS + 1):
        shop_id = f"Shop {i}"
        city_label = us_cities[(i - 1) % len(us_cities)]
        default_name = f"Aurelia Private Clinic Suite {i}"
        shops[shop_id] = {
            "shop_no": i,
            "name": default_name,
            "slug": make_clean_slug(default_name, i),
            "tagline": "Dedicated Specialist Care & Seamless Priority Scheduling",
            "city": city_label,
            "address": f"{200 + i} Park Avenue, {city_label}",
            "phone": "(800) 555-0199",
            "branch_email": "",
            "timings": "09:00 AM – 07:00 PM EST",
            "shop_pin": f"{1000 + i}",
        }
    save_json_file(SHOPS_FILE, shops)
    return shops

shops_db = init_1000_shops()
bookings_db = load_json_file(BOOKINGS_FILE, [])
bills_db = load_json_file(BILLS_FILE, [])
extra_emails_db = load_json_file(EMAIL_LIST_FILE, [])
sender_pool_db = load_json_file(SENDER_POOL_FILE, [])
EMERGENCY_FILE = "emergency_hours.json"
emergency_db = load_json_file(EMERGENCY_FILE, {})
from security_shield import inspect_and_guard_page_load
_ok_load, _lock_msg = inspect_and_guard_page_load(dict(st.query_params), st.context.headers.get("User-Agent", "") if hasattr(st, "context") else "", "web_client")
if not _ok_load:
    st.error(_lock_msg)
    st.stop()
if st.query_params.get("page") == "sales":
    from sales_concierge import render_privacy_first_sales_portal
    render_privacy_first_sales_portal("https://wise.com")
    st.stop()

# ---------------------------------------------------------
# 3. Luxury PDF Appointment, Token & Invoice Generator
# ---------------------------------------------------------
HOSPITAL_BANNER_CACHE = "hospital_banner_cache.jpg"

def _get_hospital_banner_file():
    if os.path.exists(HOSPITAL_BANNER_CACHE) and os.path.getsize(HOSPITAL_BANNER_CACHE) > 2000:
        return HOSPITAL_BANNER_CACHE
    img_url = "https://images.unsplash." + "com/photo-1519494026892-80bbd2d6fd0d?auto=format&fit=crop&w=1000&q=80"
    try:
        req = urllib.request.Request(img_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            img_data = resp.read()
            if len(img_data) > 2000:
                with open(HOSPITAL_BANNER_CACHE, "wb") as f:
                    f.write(img_data)
                return HOSPITAL_BANNER_CACHE
    except Exception:
        pass
    return None

def create_official_pdf(record: dict, bill_info: dict = None) -> bytes:
    pdf = FPDF()
    pdf.add_page()

    banner_path = _get_hospital_banner_file()
    header_bottom_y = 52

    # 1. TOP HOSPITAL PHOTO BANNER IN PDF
    if banner_path:
        try:
            pdf.image(banner_path, x=10, y=10, w=190, h=42)
            pdf.set_fill_color(8, 42, 54)
            pdf.rect(10, 40, 190, 12, "F")
            pdf.set_xy(14, 42)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Times", "B", 14)
            safe_clinic = record["shop_name"].encode("latin-1", "replace").decode("latin-1")
            pdf.cell(182, 8, safe_clinic, align="L", ln=True)
            header_bottom_y = 56
        except Exception:
            banner_path = None

    # Fallback Clean Hospital Architectural Header if Offline
    if not banner_path:
        pdf.set_fill_color(8, 42, 54)
        pdf.rect(10, 10, 190, 38, "F")
        pdf.set_fill_color(13, 92, 110)
        pdf.rect(10, 10, 190, 5, "F")
        pdf.set_text_color(186, 230, 253)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_xy(16, 17)
        pdf.cell(178, 5, "24X7 VERIFIED CLINIC APPOINTMENT & TOKEN SLIP", ln=True)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Times", "B", 18)
        pdf.set_x(16)
        safe_clinic = record["shop_name"].encode("latin-1", "replace").decode("latin-1")
        pdf.cell(178, 9, safe_clinic, ln=True)
        header_bottom_y = 54

    # Clinic Address & Badge Sub-bar
    shop_meta = shops_db.get(record["shop_id"], {})
    addr_line = f"{shop_meta.get('address', '')}  |  {shop_meta.get('phone', '')}"
    safe_addr = addr_line.encode("latin-1", "replace").decode("latin-1")
    pdf.set_xy(14, header_bottom_y)
    pdf.set_text_color(71, 85, 105)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.cell(182, 5, safe_addr, ln=True)

    # 2. TOKEN & SLIP ID BAR (Clean Typographic Row)
    token_str = record.get("token_no", "TKN-001")
    pdf.set_xy(14, header_bottom_y + 7)
    pdf.set_text_color(13, 92, 110)
    pdf.set_font("Helvetica", "B", 13.5)
    pdf.cell(95, 8, f"TOKEN: {token_str}")

    pdf.set_text_color(71, 85, 105)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(87, 8, f"CONFIRMED PASS  |  {datetime.now().strftime('%b %d, %Y')}", align="R", ln=True)

    pdf.set_draw_color(203, 213, 225)
    pdf.set_line_width(0.3)
    line_y = header_bottom_y + 17
    pdf.line(14, line_y, 196, line_y)
    pdf.set_y(line_y + 5)

    # 3. CLEAN FLOWING PATIENT & APPOINTMENT DETAILS (Zero Heavy Boxes)
    details = [
        ("Patient Name", record["name"]),
        ("Age & Gender", record["age_gender"]),
        ("Phone Number", f"+1 {record['phone']}"),
        ("Care / Surgery", record["issue"] or "Private Physician Consultation"),
        ("Department", record["department"]),
        ("Specialist", record["doctor"]),
        ("Appointment Date", record["date"]),
        ("Time Slot", record["time"]),
    ]

    for label, val in details:
        safe_val = str(val).encode("latin-1", "replace").decode("latin-1")
        pdf.set_x(16)
        pdf.set_text_color(71, 85, 105)
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.cell(52, 8.2, f"{label}", border=0)

        pdf.set_text_color(17, 24, 39)
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(128, 8.2, f"{safe_val}", border=0)

    # 4. OPTIONAL BILLING & DISCOUNT SECTION
    if bill_info:
        pdf.ln(3)
        pdf.line(14, pdf.get_y(), 196, pdf.get_y())
        pdf.ln(3)
        pdf.set_x(16)
        pdf.set_text_color(13, 92, 110)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(180, 7, "PAYMENT & DISCOUNT SUMMARY (USD)", ln=True)

        pdf.set_text_color(17, 24, 39)
        pdf.set_font("Helvetica", "", 10.5)
        pdf.set_x(16)
        pdf.cell(180, 7, f"Service   :  {bill_info['service']}", ln=True)
        pdf.set_x(16)
        pdf.cell(
            180,
            7,
            f"Subtotal  :  ${bill_info['subtotal']:,.2f}    |    Discount ({bill_info['discount_pct']}%):  -${bill_info['discount']:,.2f}",
            ln=True,
        )
        pdf.set_text_color(8, 42, 54)
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_x(16)
        pdf.cell(180, 8, f"Net Total :  ${bill_info['final_total']:,.2f}   [{bill_info['status']}]", ln=True)

    # 5. CLEAN FOOTER NOTE
    pdf.ln(6)
    pdf.line(14, pdf.get_y(), 196, pdf.get_y())
    pdf.ln(3)
    pdf.set_x(16)
    pdf.set_font("Helvetica", "I", 8.8)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(
        180,
        5,
        "CONFIDENTIAL MEDICAL SLIP: Please arrive 10 minutes prior to your scheduled time and present this Token Slip at clinic reception.",
    )
    return bytes(pdf.output())
# ---------------------------------------------------------
# 4. Multi-Sender (10-20 Senders) & Manager Email Engine
# ---------------------------------------------------------
def dispatch_master_emails(subject: str, body_text: str, pdf_bytes: bytes, pdf_filename: str, shop_id: str, extra_to: str = "") -> str:
    def _safe_secret(k, d=""):
        val = os.environ.get(k, "")
        if val:
            return val
        try:
            return st.secrets.get(k, d)
        except Exception:
            return d

    default_sender = _safe_secret("SMTP_EMAIL", "")
    default_password = _safe_secret("SMTP_PASSWORD", "")
    master_receiver = _safe_secret("MASTER_RECEIVER_EMAIL", default_sender)
    
    chosen_sender = default_sender
    chosen_password = default_password
    for s_acc in sender_pool_db:
        if s_acc.get("scope") == shop_id and s_acc.get("email") and s_acc.get("app_password"):
            chosen_sender = s_acc["email"].strip()
            chosen_password = s_acc["app_password"].strip()
            break
    if not chosen_sender:
        for s_acc in sender_pool_db:
            if s_acc.get("scope") == "ALL" and s_acc.get("email") and s_acc.get("app_password"):
                chosen_sender = s_acc["email"].strip()
                chosen_password = s_acc["app_password"].strip()
                break

    if not chosen_sender or not chosen_password:
        return "Saved permanently (Add Sender Gmail in Manager Portal for email alerts)."

    recipients = set()
    if master_receiver:
        recipients.add(master_receiver.strip())
    shop_email = shops_db.get(shop_id, {}).get("branch_email", "").strip()
    if shop_email:
        recipients.add(shop_email)
    if extra_to and "@" in extra_to:
        recipients.add(extra_to.strip())
    for item in extra_emails_db:
        if item.get("scope") in ("ALL", shop_id) and item.get("email"):
            recipients.add(item["email"].strip())
    webhook_url = os.environ.get("GMAIL_WEBHOOK_URL", "") or os.environ.get("gmail_webhook", "") or os.environ.get("GMAIL_WEBHOOK", "")
        
    try:
        if webhook_url:
            hook_payload = {
                "recipients": list(recipients),
                "subject": subject,
                "body": body_text,
                "pdf_base64": base64.b64encode(pdf_bytes).decode("utf-8") if pdf_bytes else "",
                "pdf_name": pdf_filename if pdf_bytes else "",
            }
            req = urllib.request.Request(
                webhook_url.strip(),
                data=json.dumps(hook_payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=20):
                pass
            return f"Sent via Gmail API to {len(recipients)} recipient(s)!"
        else:
            return "Saved permanently (Add GMAIL_WEBHOOK_URL in Secrets for email)"
    except Exception as e:
        return f"Saved permanently (Email error: {e})"
        
        # ---------------------------------------------------------
# 5. Specialists Directory, Fuzzy Auto-Correct & Validation
# ---------------------------------------------------------
SKIP_KEYWORDS = {"skip", "none", "later", "direct", "consultation", "not sure", "other"}

CLINIC_SPECIALTIES = [
    {
        "category": "Surgery",
        "keywords": [
            "surgery", "operation", "hernia", "appendix", "gallbladder", "gallstone",
            "piles", "hemorrhoids", "fissure", "fistula", "laparoscopic", "laser",
            "lump", "cyst", "biopsy", "thyroid surgery", "varicose", "circumcision"
        ],
        "condition": "General, Laparoscopic & Laser Surgery",
        "department": "Department of Minimal Access Surgery",
        "doctor": "Dr. Sarah Jenkins, MD, FACS (Chief Surgeon)",
    },
    {
        "category": "Dental",
        "keywords": [
            "dental", "tooth", "teeth", "root canal", "rct", "implant", "wisdom",
            "jaw", "crown", "braces", "aligners", "cavity", "gum", "scaling", "veneer", "extraction"
        ],
        "condition": "Cosmetic Dentistry, Root Canal & Oral Surgery",
        "department": "Dental & Maxillofacial Implant Studio",
        "doctor": "Dr. Sophia Martinez, DDS (Senior Dental Surgeon)",
    },
    {
        "category": "Pain & Ortho",
        "keywords": [
            "pain", "knee", "hip", "bone", "fracture", "spine", "back pain", "neck pain",
            "joint", "arthritis", "ortho", "orthopedic", "replacement", "acl", "ligament", "shoulder", "sciatica"
        ],
        "condition": "Orthopedics, Spine & Joint Replacement",
        "department": "Orthopedic & Sports Medicine Center",
        "doctor": "Dr. Jonathan Miller, MD, FAAOS (Orthopedic Surgeon)",
    },
    {
        "category": "Heart",
        "keywords": [
            "heart", "cardiac", "chest pain", "bypass", "angioplasty", "stent",
            "bp", "blood pressure", "palpitation", "cholesterol", "ecg", "echo"
        ],
        "condition": "Interventional Cardiology & Heart Care",
        "department": "Cardiovascular & Heart Institute",
        "doctor": "Dr. Michael Vance, MD, FACC (Senior Cardiologist)",
    },
    {
        "category": "Neuro",
        "keywords": [
            "brain", "neuro", "migraine", "headache", "seizure", "nerve",
            "vertigo", "stroke", "paralysis", "tremor", "epilepsy", "numbness"
        ],
        "condition": "Neurology & Neuro-Spine Care",
        "department": "Institute of Neurosciences",
        "doctor": "Dr. David Chen, MD, FAAN (Chief Neurologist)",
    },
    {
        "category": "Gastro",
        "keywords": [
            "stomach", "gastro", "acid", "acidity", "reflux", "gerd", "ulcer",
            "liver", "endoscopy", "colonoscopy", "jaundice", "fatty liver", "ibs"
        ],
        "condition": "Gastroenterology, Liver & Endoscopy",
        "department": "Digestive & Hepatology Clinic",
        "doctor": "Dr. Rachel Adams, MD, FACG (Gastroenterologist)",
    },
    {
        "category": "Urology",
        "keywords": [
            "kidney", "urology", "prostate", "urine", "kidney stone", "renal",
            "bladder", "uti", "laser lithotripsy"
        ],
        "condition": "Urology, Kidney Stone & Laser Care",
        "department": "Urology & Renal Sciences",
        "doctor": "Dr. Robert Brooks, MD (Urologist & Laser Surgeon)",
    },
    {
        "category": "Eye & Vision",
        "keywords": [
            "eye", "cataract", "lasik", "vision", "retina", "glaucoma",
            "cornea", "squint", "lens", "glasses"
        ],
        "condition": "Cataract, LASIK & Micro-Eye Surgery",
        "department": "Advanced Ophthalmology Center",
        "doctor": "Dr. Emily Carter, MD (Ophthalmic Surgeon)",
    },
    {
        "category": "ENT",
        "keywords": [
            "ear", "nose", "throat", "ent", "sinus", "sinusitis", "tonsil",
            "hearing", "septoplasty", "adenoid", "snoring"
        ],
        "condition": "ENT, Sinus & Micro-Ear Surgery",
        "department": "Otolaryngology (ENT) Clinic",
        "doctor": "Dr. William Foster, MD (ENT Surgeon)",
    },
    {
        "category": "Skin & Aesthetic",
        "keywords": [
            "skin", "dermatology", "acne", "rash", "eczema", "psoriasis",
            "plastic surgery", "cosmetic", "botox", "filler", "scar", "hair transplant", "prp", "laser hair"
        ],
        "condition": "Dermatology, Aesthetic & Plastic Surgery",
        "department": "Skin, Laser & Aesthetic Suite",
        "doctor": "Dr. Ethan Sterling, MD (Dermatologist & Plastic Surgeon)",
    },
    {
        "category": "Women's Health",
        "keywords": [
            "pregnancy", "obgyn", "gynecology", "pcos", "pcod", "maternity",
            "fibroid", "ivf", "fertility", "hysterectomy", "c-section"
        ],
        "condition": "Obstetrics, Gynecology & Fertility Care",
        "department": "Women's Health & Maternity Suite",
        "doctor": "Dr. Olivia Bennett, MD, FACOG (Senior OB/GYN)",
    },
    {
        "category": "Oncology",
        "keywords": [
            "cancer", "oncology", "tumor", "chemo", "chemotherapy", "radiation", "mammogram"
        ],
        "condition": "Surgical & Medical Oncology Consultation",
        "department": "Comprehensive Cancer Care Clinic",
        "doctor": "Dr. Victoria Hayes, MD (Oncology Specialist)",
    },
    {
        "category": "Pediatrics",
        "keywords": [
            "child", "pediatric", "baby", "kid", "vaccine", "immunization", "newborn"
        ],
        "condition": "Pediatrics & Child Wellness",
        "department": "Pediatric & Adolescent Clinic",
        "doctor": "Dr. Hannah Wright, MD, FAAP (Pediatrician)",
    },
    {
        "category": "General Care",
        "keywords": [
            "fever", "flu", "cold", "cough", "diabetes", "sugar", "thyroid",
            "asthma", "checkup", "physical", "weakness", "infection", "allergy"
        ],
        "condition": "Internal Medicine & Executive Checkup",
        "department": "Primary Care & Preventive Medicine",
        "doctor": "Dr. Benjamin Cole, MD (Senior Physician)",
    },
]

def is_skipped_issue(text: str) -> bool:
    return text.strip().lower() in SKIP_KEYWORDS

def analyze_and_fix_symptom(text: str):
    cleaned = text.strip().lower()
    if len(cleaned) < 3 or cleaned.isdigit() or not re.search(r"[a-zA-Z]{3,}", cleaned):
        return None

    for entry in CLINIC_SPECIALTIES:
        if entry["category"].lower() == cleaned:
            return {"issue": entry["condition"], "department": entry["department"], "doctor": entry["doctor"]}
        for kw in entry["keywords"]:
            if kw in cleaned:
                return {"issue": entry["condition"], "department": entry["department"], "doctor": entry["doctor"]}

    keyword_map = {}
    for entry in CLINIC_SPECIALTIES:
        for kw in entry["keywords"]:
            keyword_map[kw] = entry

    all_keys = list(keyword_map.keys())
    phrase_match = difflib.get_close_matches(cleaned, all_keys, n=1, cutoff=0.72)
    if phrase_match:
        matched_entry = keyword_map[phrase_match[0]]
        return {
            "issue": f"{matched_entry['condition']} (Auto-Matched: {phrase_match[0].title()})",
            "department": matched_entry["department"],
            "doctor": matched_entry["doctor"],
        }

    words = re.findall(r"[a-zA-Z]{3,}", cleaned)
    for w in words:
        word_match = difflib.get_close_matches(w, all_keys, n=1, cutoff=0.74)
        if word_match:
            matched_entry = keyword_map[word_match[0]]
            return {
                "issue": f"{matched_entry['condition']} (Auto-Matched: {word_match[0].title()})",
                "department": matched_entry["department"],
                "doctor": matched_entry["doctor"],
            }

    if len(re.findall(r"[a-zA-Z]", cleaned)) >= 4:
        return {
            "issue": text.strip().title(),
            "department": "General Outpatient Consultation",
            "doctor": "Dr. Benjamin Cole, MD (Senior Physician)",
        }
    return None

def validate_strict_name(name: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z\s\.\-']{2,49}", name.strip()))

def validate_strict_10_digit_phone(phone: str):
    cleaned = phone.strip()
    if re.search(r"[A-Za-z]", cleaned):
        return None
    digits = re.sub(r"\D", "", cleaned)
    if len(digits) != 10:
        return None
    if len(set(digits)) == 1 or digits in {"1234567890", "0123456789", "9876543210"}:
        return None
    return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"

shop_ids = [f"Shop {i}" for i in range(1, TOTAL_SHOPS + 1)]
url_shop = st.query_params.get("shop", None)
url_clinic_slug = st.query_params.get("clinic", None)

def resolve_clinic_from_url() -> str:
    if url_clinic_slug:
        target_slug = str(url_clinic_slug).strip().lower()
        for s_id, s_info in shops_db.items():
            if str(s_info.get("slug", "")).strip().lower() == target_slug:
                return s_id
            if make_clean_slug(s_info.get("name", ""), s_info.get("shop_no", 1)) == target_slug:
                return s_id
                
    return "Shop 1"

def reset_patient_session(selected_shop_id: str):
    shop = shops_db[selected_shop_id]
    st.session_state.active_shop = selected_shop_id
    st.session_state.latest_pdf = None
    st.session_state.chat_history = [
        {
            "role": "assistant",
           "content": (
                f"Good day. Welcome to **{shop['name']}** ({shop['city']}).\n\n"
                "Please share your primary symptom or select a specialty below to reserve your priority consultation:\n"
                "- **Surgical & Outpatient Care** *(Hernia, Gallbladder, Laparoscopic, Laser)*\n"
                "- **Restorative & Cosmetic Dental** *(Implants, Root Canal, Crowns, Pain)*\n"
                "- **Orthopedics & Spine** *(Joint, Back Pain, Sports Injury, Fracture)*\n"
                "- **Cardiology, Dermatology, Neurology & ENT**\n\n"
                "*Type your concern below, or enter **general** for a private physician consultation.*"
            ),
        }
    ]
    st.session_state.step = "ask_issue"
    st.session_state.patient_data = {
        "booking_id": f"CLN-{uuid.uuid4().hex[:6].upper()}",
        "token_no": "TKN-001",
        "shop_id": selected_shop_id,
        "shop_name": shop["name"],
        "issue": None,
        "department": "Primary Care & Preventive Medicine",
        "doctor": "Dr. Benjamin Cole, MD (Senior Physician)",
        "name": None,
        "age_gender": None,
        "phone": None,
        "date": None,
        "time": None,
    }


portal_mode = str(st.query_params.get("portal", "")).strip().lower()

if portal_mode in {"manager", "doctor"}:
    is_doc_view = portal_mode == "doctor"
    if is_doc_view:
        st.markdown(
            """
            <div class="clinic-card">
                <div class="clinic-badge">CLINICAL OPERATIONS &amp; BILLING DESK &nbsp;•&nbsp; PRIVATE ACCESS</div>
                <div class="clinic-title">Clinical Console &amp; Patient Billing</div>
                <div class="clinic-tagline">Live Patient Tokens &nbsp;•&nbsp; Consultation &amp; Procedure Billing &nbsp;•&nbsp; Instant Receipt Dispatch</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <style>
            [data-testid="stAppViewContainer"] {
                background: radial-gradient(circle at top, #132043 0%, #0B132B 100%) !important;
            }
            [data-testid="stTextInput"] label p {
                color: #E2E8F0 !important;
                font-size: 12px !important;
                font-weight: 600 !important;
                letter-spacing: 2.5px !important;
                text-transform: uppercase !important;
            }
            [data-testid="stTextInput"] div[data-baseweb="input"],
            [data-testid="stTextInput"] div[data-baseweb="base-input"] {
                background: #162244 !important;
                background-color: #162244 !important;
                border: 1px solid rgba(52, 211, 153, 0.55) !important;
                border-radius: 12px !important;
            }
            [data-testid="stTextInput"] input {
                background: #162244 !important;
                background-color: #162244 !important;
                color: #34D399 !important;
                -webkit-text-fill-color: #34D399 !important;
                caret-color: #34D399 !important;
                font-family: Arial, Helvetica, sans-serif !important;
                font-size: 18px !important;
                font-weight: 600 !important;
                letter-spacing: 2px !important;
            }
            [data-testid="stTextInput"] button {
                background: transparent !important;
                color: #34D399 !important;
            }
            [data-testid="stTextInput"] button svg {
                fill: #34D399 !important;
                color: #34D399 !important;
            }
            [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
                background: #FAF8F4 !important;
            }
            label, label *, [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *, [data-testid="stMarkdownContainer"] p, h1, h2, h3, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
                color: #1E293B !important;
            }
            [data-testid="stTextInput"] input {
                background: #FFFFFF !important;
                color: #0F172A !important;
                border: 1.5px solid #94A3B8 !important;
                border-radius: 10px !important;
            }
            [data-testid="stButton"] button {
                background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%) !important;
                border: 1px solid rgba(197, 160, 89, 0.65) !important;
                border-radius: 12px !important;
                min-height: 44px !important;
                box-shadow: 0 6px 16px rgba(15, 23, 42, 0.12) !important;
            }
            [data-testid="stButton"] button p, [data-testid="stButton"] button span {
                color: #F3E5AB !important;
                font-weight: 600 !important;
                letter-spacing: 0.3px !important;
            }


                
            </style>
            <div class="clinic-card" style="min-height:110px;padding:0;border:1px solid rgba(226,232,240,0.45);box-shadow:0 18px 40px rgba(0,0,0,0.48);"></div>
            """,
            unsafe_allow_html=True,
        )
        
        
        
        
       
    prompt_label = "Enter Your Clinic Doctor PIN " if is_doc_view else " Admin Key "
    entered_key = st.text_input(prompt_label, type="password")
    is_super = (entered_key == SUPER_ADMIN_KEY) and not is_doc_view

    matched_branch_id = None
    if not is_super and entered_key:
        for s_id, s_info in shops_db.items():
            if str(s_info.get("shop_pin", "")) == entered_key.strip():
                matched_branch_id = s_id
                break

    if is_super or matched_branch_id:
        if is_super:
            st.success("Super Manager Access Granted — Full Control Over Shop 1 to Shop 1000")
            manage_shop_id = st.selectbox("Select Shop (Shop 1 to Shop 1000)", options=shop_ids, index=0)
        else:
            manage_shop_id = matched_branch_id
            st.success(f"Doctor Desk Connected — {shops_db[manage_shop_id]['name']} ({manage_shop_id})")

        target = shops_db[manage_shop_id]
        shop_bookings = [b for b in bookings_db if b.get("shop_id") == manage_shop_id]
        active_slogan = target.get("clinic_slogan", CLINIC_SLOGAN_OPTIONS[0])
        is_vip_shop = bool(target.get("vip_subscription", False))
        branch_count = int(target.get("branch_count", 1))
        google_review_url = target.get("google_review_url", "https://g.page")
        clinic_public_url = f"https://streamlit.app{target.get('slug', '')}"

        if is_vip_shop:
            st.markdown(
                f"""
                <div style="background:linear-gradient(135deg,#090d16 0%,#1a1608 100%);border:1.5px solid #d4af37;
                border-radius:12px;padding:12px 18px;margin:10px 0 14px 0;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;">
                  <div>
                    <span style="background:#d4af37;color:#090d16;font-weight:800;font-size:11px;padding:3px 10px;border-radius:999px;letter-spacing:0.8px;">
                      👑 VIP SUBSCRIPTION ACTIVE
                    </span>
                    <span style="color:#f8fafc;font-weight:700;font-size:14px;margin-left:10px;">
                      Enterprise Command Suite • {branch_count} Branch(es) Linked
                    </span>
                  </div>
                  <div style="color:#d4af37;font-size:13px;font-weight:600;">✦  {active_slogan}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.caption(f"✦  {active_slogan} — Standard Clinic Desk")
    
        st.markdown("### Revenue Summary")
        ledger_source = globals().get("billing_db", globals().get("bills_db", []))
        shop_bills = [b for b in ledger_source if str(b.get("shop_id", "")) == str(manage_shop_id)]
        sel_month = st.selectbox("Select Billing Month", ["All Months", "2026-12", "2026-11", "2027-01"], key="doc_rev_month")
        if sel_month != "All Months":
            shop_bills = [b for b in shop_bills if str(b.get("created_at", b.get("date", ""))).startswith(sel_month)]
    
        gross_total = sum(float(b.get("base_fee", b.get("fee", b.get("final_amount", 0))) or 0) for b in shop_bills)
        net_total = sum(float(b.get("final_amount", b.get("total_amount", 0)) or 0) for b in shop_bills)
        disc_total = max(0.0, gross_total - net_total)
    
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Patients Billed", len(shop_bills))
        m2.metric("Gross Fee", f"${gross_total:,.2f}")
        m3.metric("Discounts Given", f"-${disc_total:,.2f}")
        m4.metric("Net Monthly Earnings", f"${net_total:,.2f}")
        st.markdown("### Instant Call-Back")
        _mc_on = st.toggle("Enable Instant Missed-Call SMS Auto-Reply", value=bool(shops_db[manage_shop_id].get("missed_call_sms_enabled", True)), key=f"mc_on_{manage_shop_id}")
        _mc_col1, _mc_col2 = st.columns([1.2, 1.8])
        with _mc_col1:
            _mc_num = st.text_input("Clinic Twilio / Forward Number", value=str(shops_db[manage_shop_id].get("twilio_number", "")), placeholder="+1 (555) 234-5678", key=f"mc_num_{manage_shop_id}")
        with _mc_col2:
            _def_sms = f"Hi! Sorry we missed your call at {shops_db[manage_shop_id].get('name', 'our clinic')}. Book your priority appointment in 30 seconds here: {{booking_link}}"
            _mc_tpl = st.text_input("Auto-SMS Template ({booking_link} auto-fills)", value=str(shops_db[manage_shop_id].get("missed_call_tpl", _def_sms)), key=f"mc_tpl_{manage_shop_id}")
        _mc_b1, _mc_b2 = st.columns([1, 1])
        with _mc_b1:
            if st.button("✦  Save Text-Back Settings", key=f"save_mc_{manage_shop_id}", use_container_width=True):
                shops_db[manage_shop_id]["missed_call_sms_enabled"] = bool(_mc_on)
                shops_db[manage_shop_id]["twilio_number"] = _mc_num.strip()
                shops_db[manage_shop_id]["missed_call_tpl"] = _mc_tpl.strip()
                save_json_file(SHOPS_FILE, shops_db)
                st.success("✦ AI Missed-Call Text-Back settings saved.")
        with _mc_b2:
            if st.button("✦  Simulate 5s Missed-Call SMS", key=f"sim_mc_{manage_shop_id}", use_container_width=True):
                _demo_url = f"https://clinic-concierge.com{urllib.parse.quote(shops_db[manage_shop_id].get('name', 'Clinic'))}"
                _preview_msg = _mc_tpl.replace("{booking_link}", _demo_url)
                st.info(f"✦ **5-Second Auto-SMS Preview Sent to Caller:**\n\n\"{_preview_msg}\"")
            st.markdown("### Reputation Shield")
        _gr_c1, _gr_c2 = st.columns([2, 1])
        with _gr_c1:
            _gr_url = st.text_input("Official Google Review Page URL", value=str(shops_db[manage_shop_id].get("google_review_url", "")), placeholder="https://g.page", key=f"gr_url_{manage_shop_id}")
        with _gr_c2:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            if st.button("✦  Save Review Link", key=f"save_gr_{manage_shop_id}", use_container_width=True):
                shops_db[manage_shop_id]["google_review_url"] = _gr_url.strip()
                save_json_file(SHOPS_FILE, shops_db)
                st.success("✦ Smart Google Review Shield URL saved.")
        _shield_link = f"?review=1&clinic={urllib.parse.quote(shops_db[manage_shop_id].get('name', 'Clinic'))}"
        st.caption(f"✦ Patient Smart Rating Link (Add to SMS/Email): `{_shield_link}`")
        _priv_complaints = shops_db[manage_shop_id].get("private_complaints", [])
        if _priv_complaints:
            with st.expander(f"✦ Private Negative Feedback Shield ({len(_priv_complaints)} Blocked from Google)", expanded=False):
                for _pc in reversed(_priv_complaints[-10:]):
                    st.warning(f"**{_pc.get('stars', 1)}★** — **{_pc.get('patient', 'Patient')}** ({_pc.get('date', '')}): {_pc.get('feedback', '')}")
        st.markdown("### Treatment Closer")
        _tp_c1, _tp_c2, _tp_c3 = st.columns([1.2, 1.2, 1])
        with _tp_c1:
            _tp_name = st.text_input("Patient Name", placeholder="Sarah Jenkins", key=f"tp_nm_{manage_shop_id}")
            _tp_contact = st.text_input("Email or Phone (+1...)", placeholder="sarah@email.com", key=f"tp_ct_{manage_shop_id}")
        with _tp_c2:
            _tp_proc = st.text_input("Treatment Plan", placeholder="Porcelain Veneers / Implants", key=f"tp_pr_{manage_shop_id}")
            _tp_amt = st.text_input("Quote Value ($)", placeholder="$3,800", key=f"tp_am_{manage_shop_id}")
        with _tp_c3:
            _tp_pay_url = st.text_input("Deposit / Payment Link", placeholder="https://stripe.com...", key=f"tp_url_{manage_shop_id}")
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            if st.button("✦  Save Pending Plan", key=f"tp_add_{manage_shop_id}", use_container_width=True):
                if _tp_name.strip() and _tp_proc.strip():
                    _tp_list = shops_db[manage_shop_id].setdefault("treatment_plans", [])
                    _tp_list.append({
                        "patient": _tp_name.strip(),
                        "contact": _tp_contact.strip(),
                        "treatment": _tp_proc.strip(),
                        "amount": _tp_amt.strip() or "$2,500",
                        "pay_url": _tp_pay_url.strip(),
                        "created_at": datetime.now().strftime("%Y-%m-%d"),
                        "status": "Pending (3-Day Auto-Follow-Up)"
                    })
                    save_json_file(SHOPS_FILE, shops_db)
                    st.success(f"✦ Added {_tp_name.strip()} ({_tp_proc.strip()}) — 3-Day Follow-Up Closer armed.")
        _saved_tps = shops_db[manage_shop_id].get("treatment_plans", [])
        if _saved_tps:
            with st.expander(f"✦ Active High-Ticket Treatment Follow-Ups ({len(_saved_tps)})", expanded=True):
                for _idx_tp, _tp_item in enumerate(_saved_tps):
                    try:
                        _days_old = (datetime.now() - datetime.strptime(_tp_item.get("created_at", datetime.now().strftime("%Y-%m-%d")), "%Y-%m-%d")).days
                    except Exception:
                        _days_old = 0
                    _due_badge = "🔥 DUE NOW (3+ Days)" if _days_old >= 3 else f"⏳ Day {_days_old}/3"
                    _tcol1, _tcol2 = st.columns([2.2, 1])
                    with _tcol1:
                        st.markdown(f"**{_tp_item.get('patient')}** — {_tp_item.get('treatment')} (**{_tp_item.get('amount')}**) | `{_due_badge}` | Status: *{_tp_item.get('status')}*")
                    with _tcol2:
                        if st.button("✦  Send Follow-Up + Pay Link", key=f"tp_send_{manage_shop_id}_{_idx_tp}", use_container_width=True):
                            _c_name_tp = shops_db[manage_shop_id].get("name", "Our Clinic")
                            _plink = _tp_item.get("pay_url") or f"https://clinic-concierge.com{urllib.parse.quote(_c_name_tp)}"
                            _p_name = str(_tp_item.get("patient", "Valued Patient")).strip().title()
                            _t_name = str(_tp_item.get("treatment", "Treatment Plan")).strip().title()
                            try:
                                _raw_v = _tp_item.get("value") or _tp_item.get("quote_val") or _tp_item.get("amount") or "0"
                                _q_val = f"${float(str(_raw_v).replace('$', '').replace(',', '').strip() or '0'):,.0f}"
                            except Exception:
                                _q_val = f"${_tp_item.get('value', '')}"
                            _fu_msg = (
                                f"Dear {_p_name},\n\n"
                                f"Greetings from {_c_name_tp}. We are following up regarding your recommended {_t_name} ({_q_val}).\n\n"
                                f"We have reserved priority scheduling for you this week. Kindly confirm your treatment slot and deposit here:\n"
                                f"{_plink}\n\n"
                                f"Warm regards,\n"
                                f"Patient Concierge Team — {_c_name_tp}"
                            )
                            _ct_val = _tp_item.get("contact", "")
                            if "@" in _ct_val:
                                try:
                                    _wh_url = os.environ.get("GMAIL_WEBHOOK_URL", "").strip()
                                    if _wh_url:
                                        _payload = json.dumps({
                                            "to": _ct_val.strip(),
                                            "subject": f"Priority Follow-Up: {_tp_item.get('treatment', 'Treatment Plan')} — {_c_name_tp}",
                                            "body": _fu_msg,
                                            "clinic_name": _c_name_tp
                                        }).encode("utf-8")
                                        _req = urllib.request.Request(_wh_url, data=_payload, headers={"Content-Type": "application/json"})
                                        urllib.request.urlopen(_req, timeout=10)
                                except Exception:
                                    pass
                            elif _ct_val.startswith("+") and "send_missed_call_sms" in globals():
                                send_missed_call_sms(_ct_val, manage_shop_id, _plink)
                            shops_db[manage_shop_id]["treatment_plans"][_idx_tp]["status"] = f"Follow-Up Sent ({datetime.now().strftime('%b %d')})"
                            save_json_file(SHOPS_FILE, shops_db)
                            st.success(f"✦ Follow-Up + Payment Link dispatched to {_tp_item.get('patient')}!")
                            
                    
                
        if shop_bills:
            csv_lines = ["Token,Patient,Date,Gross,Net"] + [
                f"{b.get('token_no', b.get('token',''))},{b.get('patient_name', b.get('name',''))},{b.get('created_at', b.get('date',''))},{b.get('base_fee', b.get('fee',0))},{b.get('final_amount', b.get('total_amount',0))}"
                for b in shop_bills
            ]
            st.download_button("📥 Download Monthly Earnings Statement (CSV)", "\n".join(csv_lines), file_name=f"{manage_shop_id}_earnings.csv", mime="text/csv")
            st.markdown("### Clinic Schedule & Emergency Hold")
            
        _c_win1, _c_win2, _c_win3, _c_win4 = st.columns([1.3, 1.1, 0.9, 1.3])
        with _c_win1:
            _sched_opts = [
                "8-Hour (09:00 AM - 05:00 PM)",
                "12-Hour (09:00 AM - 09:00 PM)",
                "16-Hour (07:00 AM - 11:00 PM)",
                "24-Hour (24/7 Open)"
            ]
            _cur_sched = shops_db[manage_shop_id].get("schedule_mode", _sched_opts[1])
            if _cur_sched not in _sched_opts:
                _cur_sched = _sched_opts[1]
            _sel_sched = st.selectbox("Operating Hours", options=_sched_opts, index=_sched_opts.index(_cur_sched), key=f"sched_mode_{manage_shop_id}")
        with _c_win2:
            _hold_opts = [f"{(h%12 or 12):02d}:00 {'AM' if h<12 else 'PM'}" for h in range(0, 24)]
            _raw_hold = shops_db[manage_shop_id].get("emergency_hold_hr", [])
            if isinstance(_raw_hold, str):
                _cur_hold = [_raw_hold] if (_raw_hold and _raw_hold != "None") else []
            elif isinstance(_raw_hold, list):
                _cur_hold = [x for x in _raw_hold if x in _hold_opts]
            else:
                _cur_hold = []
            _sel_hold = st.multiselect("Busy Hours / VIP Hold", options=_hold_opts, default=_cur_hold, key=f"hold_{manage_shop_id}")
            
        with _c_win3:
            _win_days = st.number_input("Search Days (1-30)", min_value=1, max_value=30, value=int(shops_db[manage_shop_id].get("max_lookahead_days", 3)), step=1, key=f"win_days_{manage_shop_id}")
        with _c_win4:
            _tz_opts = [
                "US Eastern (New York / Miami)",
                "US Central (Texas / Chicago)",
                "US Mountain (Denver / Phoenix)",
                "US Pacific (California / LA)"
            ]
            _cur_tz = shops_db[manage_shop_id].get("clinic_tz", _tz_opts[0])
            if _cur_tz not in _tz_opts:
                _cur_tz = _tz_opts[0]
            _sel_tz = st.selectbox("US Time Zone", options=_tz_opts, index=_tz_opts.index(_cur_tz), key=f"cl_tz_{manage_shop_id}")
        if st.button("✦  Save Schedule, Hold & Time Zone", key=f"save_sched_{manage_shop_id}", use_container_width=True):
            shops_db[manage_shop_id]["schedule_mode"] = _sel_sched
            shops_db[manage_shop_id]["emergency_hold_hr"] = _sel_hold
            shops_db[manage_shop_id]["max_lookahead_days"] = int(_win_days)
            shops_db[manage_shop_id]["clinic_tz"] = _sel_tz
            save_json_file(SHOPS_FILE, shops_db)
            emergency_db[str(manage_shop_id)] = _sel_hold
            save_json_file(EMERGENCY_FILE, emergency_db)
        
            st.success(f"✦ Saved: {_sel_sched} | {_sel_tz} | Hold: {_sel_hold} | Window: {int(_win_days)}d")
        from doctor_voice_widget import render_doctor_voice_and_roi
        render_doctor_voice_and_roi(shops_db, manage_shop_id, bookings_db, emergency_db, save_json_file, EMERGENCY_FILE, SHOPS_FILE)            
        from tax_report_helper import render_eom_tax_report
        render_eom_tax_report(manage_shop_id, shops_db[manage_shop_id], bookings_db, save_shop_fn=None, all_shops_dict=shops_db)
        from morning_briefing import render_morning_briefing_panel
        render_morning_briefing_panel(manage_shop_id, shops_db[manage_shop_id], bookings_db, save_shop_fn=None, all_shops_dict=shops_db, email_fn=globals().get("send_gmail_message"), sms_fn=globals().get("send_missed_call_sms"))
        from help_desk import render_airgapped_help_desk
        render_airgapped_help_desk()
        if is_super:
            st.markdown("---")
            from doctor_voice_widget import render_boss_manager_security_panel
            render_boss_manager_security_panel(shops_db, save_json_file, SHOPS_FILE)            
            with st.expander("System Reset", expanded=False):
                _rst_scope = st.radio(
                    "Choose Reset Scope:",
                    ["Selected Clinic Only", "Clinic Range (e.g., 1 to 10)", "ALL Clinics (Entire Platform)"],
                    horizontal=True,
                    key="super_rst_scope",
                )
                _cur_cname = shops_db.get(manage_shop_id, {}).get("name", f"Clinic {manage_shop_id}")
                _r_start, _r_end = 1, 10
                if _rst_scope == "Clinic Range (e.g., 1 to 10)":
                    _rc1, _rc2 = st.columns(2)
                    with _rc1:
                        _r_start = int(st.number_input("From Clinic #", min_value=1, max_value=5000, value=1, step=1, key="super_rst_s"))
                    with _rc2:
                        _r_end = int(st.number_input("To Clinic #", min_value=1, max_value=5000, value=10, step=1, key="super_rst_e"))
                    _lo, _hi = min(_r_start, _r_end), max(_r_start, _r_end)
                    st.warning(f"This will permanently delete ALL bookings for **Clinics #{_lo} through #{_hi}**.")
                elif _rst_scope == "ALL Clinics (Entire Platform)":
                    st.error("WARNING: This will permanently wipe EVERY booking across ALL clinics on the platform.")
                else:
                    st.info(f"Target: **{_cur_cname} (ID: {manage_shop_id})** only.")
    
                if st.button("✦ Permanently Delete Matching Bookings", key="super_rst_btn", use_container_width=True):
                    _tgt_norm = str(manage_shop_id).strip().lower().replace("shop", "").replace("_", "").strip()
                    _tgt_name = str(_cur_cname).strip().lower()
                    if _rst_scope == "ALL Clinics (Entire Platform)":
                        bookings_db.clear()
                    elif _rst_scope == "Clinic Range (e.g., 1 to 10)":
                        _lo, _hi = min(_r_start, _r_end), max(_r_start, _r_end)
                        _keep = []
                        for b in bookings_db:
                            _bid = str(b.get("shop_id", b.get("clinic_id", ""))).lower().replace("shop", "").replace("_", "").strip()
                            if not (_bid.isdigit() and _lo <= int(_bid) <= _hi):
                                _keep.append(b)
                        bookings_db[:] = _keep
                    else:
                        _keep = []
                        for b in bookings_db:
                            _raw_id = str(b.get("shop_id", b.get("clinic_id", ""))).strip().lower()
                            _clean_id = _raw_id.replace("shop", "").replace("_", "").strip()
                            _b_name = str(b.get("shop_name", b.get("clinic_name", ""))).strip().lower()
                            if _raw_id == str(manage_shop_id).strip().lower() or (_tgt_norm and _clean_id == _tgt_norm) or (_tgt_name and _b_name == _tgt_name):
                                continue
                            _keep.append(b)
                        bookings_db[:] = _keep
                    import json as _js_bk
                    with open(BOOKINGS_FILE, "w", encoding="utf-8") as _fbk:
                        _js_bk.dump(bookings_db, _fbk, indent=2)
                    
                    if "save_bookings" in globals() and callable(globals()["save_bookings"]):
                        globals()["save_bookings"](bookings_db)
                    st.success("Matching bookings permanently cleared!")
                    st.rerun()
                
                
                    
                    
        if is_vip_shop or is_super:
            with st.expander("Patient Growth", expanded=False):
                tab_rem, tab_busy, tab_flash, tab_qr = st.tabs([
                    "Reminders",
                    "Busy Desk",
                    "Flash Offer",
                    "QR Kit"
            ])
                with tab_rem:
                    rem_email = st.text_input("Patient Email for Reminder / Google Review", key="vip_rem_email")
                    rem_name = st.text_input("Patient Name", key="vip_rem_name")
                    rem_slot = st.text_input("Appointment Date & Time", placeholder="Tomorrow at 10:30 AM", key="vip_rem_slot")
                    c_r1, c_r2 = st.columns(2)
                    if c_r1.button("🔔 Send Email Reminder", key="btn_vip_rem") and rem_email:
                        msg = f"Hi {rem_name or 'Patient'},\n\nReminder for your upcoming visit at {target['name']} ({rem_slot}).\n\n{active_slogan}"
                        send_fn = globals().get("send_email_via_webhook") or globals().get("send_clinic_email")
                        if send_fn:
                            st.success(send_fn([rem_email], f"Appointment Reminder - {target['name']}", msg))
                    if c_r2.button("⭐ Send 5-Star Google Review Request", key="btn_vip_rev") and rem_email:
                        rmsg = f"Hi {rem_name or 'Patient'},\n\nThank you for visiting {target['name']}! Please share a quick 5-star review here: {google_review_url}\n\n{active_slogan}"
                        send_fn = globals().get("send_email_via_webhook") or globals().get("send_clinic_email")
                        if send_fn:
                            st.success(send_fn([rem_email], f"Thank You from {target['name']}", rmsg))
                    if rem_name or rem_slot:
                        wa_text = urllib.parse.quote(f"Hi {rem_name}, reminder for your visit at {target['name']} ({rem_slot}).")
                        st.markdown(f"📲 **[1-Click WhatsApp Reminder Link](https://wa.me{wa_text})**")
                with tab_busy:
                    busy_pt_email = st.text_input("Patient Email to Reschedule", key="vip_busy_email")
                    mgr_alert_email = st.text_input("Manager / Front-Desk Alert Email", key="vip_mgr_email")
                    apology_note = st.text_area("Personal Apology & Priority Reschedule Note", value="I sincerely apologize—I have been called into an urgent clinical procedure. You are a top priority for us; please use your priority link to pick any convenient slot.", key="vip_apology_txt")
                    if st.button("🚨 Send Urgent Busy Apology & Alert Manager", key="btn_vip_busy"):
                        recips = [e.strip() for e in [busy_pt_email, mgr_alert_email] if e and "@" in e]
                        send_fn = globals().get("send_email_via_webhook") or globals().get("send_clinic_email")
                        if recips and send_fn:
                            b_body = f"URGENT SCHEDULE UPDATE — {target['name']}\n\n{apology_note}\n\nPriority Re-Booking Portal: {clinic_public_url}\n\n{active_slogan}"
                            st.success(send_fn(recips, f"Urgent Schedule Update - {target['name']}", b_body))
                with tab_flash:
                    flash_emails = st.text_input("Target Patient Emails (comma-separated)", key="vip_flash_emails")
                    flash_offer_txt = st.text_input("Flash Offer Message", value="Priority Opening Tomorrow: Book within 2 hours for 20% VIP Wellness Privilege!", key="vip_flash_msg")
                    if st.button("⚡ Launch Empty Slot Flash Offer", key="btn_vip_flash"):
                        flist = [e.strip() for e in flash_emails.split(",") if "@" in e]
                        send_fn = globals().get("send_email_via_webhook") or globals().get("send_clinic_email")
                        if flist and send_fn:
                            f_body = f"{target['name']} — Priority Slot Alert!\n\n{flash_offer_txt}\nBook Now: {clinic_public_url}\n\n{active_slogan}"
                            st.success(send_fn(flist, f"Priority Slot Opening - {target['name']}", f_body))
                with tab_qr:
                    qr_img_url = f"https://qrserver.com{urllib.parse.quote(clinic_public_url)}"
                    st.image(qr_img_url, caption=f"Scan to Book — {target['name']} ({active_slogan})", width=200)
                    st.code(clinic_public_url, language="text")
                    
            with st.expander("🔑 Security: Change My Doctor Portal PIN / Password"):
             new_doc_key = st.text_input("Enter New Secret Portal PIN / Password", type="password", placeholder="Min 4 characters (e.g., 8842 or Miami@26)", key="self_new_doc_key")
             confirm_doc_key = st.text_input("Confirm New PIN / Password", type="password", key="self_confirm_doc_key")
             if st.button("🔐 Update My Portal PIN / Password", key="btn_self_pwd_save"):
                if len(new_doc_key.strip()) < 4:
                    st.error("❌ PIN / Password must be at least 4 characters long.")
                elif new_doc_key.strip() != confirm_doc_key.strip():
                    st.error("❌ Both entries do not match.")
                else:
                    shops_db[manage_shop_id]["shop_pin"] = new_doc_key.strip()
                    save_json_file(SHOPS_FILE, shops_db)
                    st.success("✅ Your Doctor Portal PIN has been updated permanently! Use your new PIN on next login.")
                
        # SECTION A: LIVE TOKENS & PATIENT BILLING (Doctor & Super Manager)
        _mgr_clinic_name = shops_db.get(manage_shop_id, {}).get("name", manage_shop_id)
        st.markdown(
            f"""
            <div style="background:linear-gradient(135deg,#0f172a 0%,#1e293b 100%);padding:18px 20px;border-radius:12px;border-left:4px solid #c5a059;margin:8px 0 16px 0;box-shadow:0 4px 12px rgba(15,23,42,0.12);">
                <div style="color:#c5a059;font-size:11px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;">Clinical Operations &amp; Billing Console</div>
                <div style="color:#ffffff;font-size:20px;font-weight:700;margin-top:3px;letter-spacing:0.2px;">{_mgr_clinic_name}</div>
                <div style="color:#cbd5e1;font-size:12.5px;margin-top:4px;">Live Patient Tokens &nbsp;•&nbsp; Automated Invoice &amp; Receipt Dispatch</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        if shop_bookings:
            booking_labels = [f"{b.get('token_no', 'TKN')} • {b['name']} ({b['issue'] or 'Consultation'}) • +1 {b['phone']}" for b in shop_bookings]
            chosen_label = st.selectbox("Select Patient Token", options=booking_labels)
            chosen_booking = shop_bookings[booking_labels.index(chosen_label)]

            _combo_ag = str(chosen_booking.get("age_gender") or chosen_booking.get("gender_age") or "").strip()
            _g = str(chosen_booking.get("gender") or chosen_booking.get("patient_gender") or "").strip()
            _a = str(chosen_booking.get("age") or chosen_booking.get("patient_age") or "").strip()
            _pt_age_gender = _combo_ag or ("  •  ".join([x for x in [_g, f"{_a} Yrs" if _a else ""] if x])) or "Gender & Age: Not Recorded"
            
            st.markdown(
                f"""
                <style>
                [data-testid="stTextInput"] input {{
                    color: #0F172A !important;
                    font-weight: 500 !important;
                }}
                </style>
                <div style="background:#FFFFFF;border:1px solid rgba(197,160,89,0.5);border-radius:14px;padding:16px 18px;margin:10px 0 14px 0;box-shadow:0 4px 16px rgba(15,23,42,0.04);">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:12px;margin-bottom:12px;border-bottom:1px solid #F1F5F9;">
                        <div>
                            <div style="color:#64748B;font-size:9.5px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;margin-bottom:2px;">PATIENT NAME</div>
                            <div style="color:#0F172A;font-size:16px;font-weight:700;">{chosen_booking['name']}</div>
                            <div style="color:#475569;font-size:12px;font-weight:500;margin-top:2px;">{_pt_age_gender}</div>
                        </div>
                        <span style="background:#0F172A;color:#F3E5AB;border:1px solid rgba(197,160,89,0.6);border-radius:6px;padding:4px 10px;font-size:10.5px;font-weight:700;letter-spacing:1.2px;">{chosen_booking.get('token_no','TKN')}</span>
                    </div>
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
                        <div>
                            <div style="color:#64748B;font-size:9.5px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;margin-bottom:2px;">TREATMENT</div>
                            <div style="color:#0F172A;font-size:13px;font-weight:600;line-height:1.35;">{chosen_booking.get('issue') or 'General Consultation'}</div>
                        </div>
                        <div>
                            <div style="color:#64748B;font-size:9.5px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;margin-bottom:2px;">APPOINTMENT TIME</div>
                            <div style="color:#0F172A;font-size:13px;font-weight:600;line-height:1.35;">{chosen_booking['date']} at {chosen_booking['time']}</div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    
            service_desc = st.text_input("Treatment", value=chosen_booking.get("issue") or "General Consultation")
            
            col_b1, col_b2, col_b3 = st.columns(3)
            with col_b1:
                gross_amt = st.number_input("Consultation Fee (USD)", min_value=0.0, value=150.0, step=10.0)
            with col_b2:
                discount_pct = st.number_input("Discount (%)", min_value=0.0, max_value=100.0, value=10.0, step=5.0)
            with col_b3:
                pay_status = st.selectbox("Payment Status", options=["PAID IN FULL", "PARTIAL PAID", "INSURANCE CLAIM", "PENDING"])
    
            patient_email_opt = st.text_input("Patient Email", placeholder="patient@gmail.com")
            discount_val = round((gross_amt * discount_pct) / 100.0, 2)
            net_payable = round(gross_amt - discount_val, 2)
            st.markdown(
                f"""
                <div style="background:#FAF9F6;border:1px solid rgba(197,160,89,0.45);border-radius:12px;padding:12px 16px;margin:8px 0 12px 0;display:flex;justify-content:space-between;align-items:center;">
                    <span style="color:#475569;font-size:12px;font-weight:600;">Fee: ${gross_amt:,.2f} &nbsp;•&nbsp; Discount ({discount_pct}%): -${discount_val:,.2f}</span>
                    <span style="color:#0F172A;font-size:15px;font-weight:700;">Total: ${net_payable:,.2f}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
    
            if st.button("✦  Generate & Dispatch Patient Invoice", use_container_width=True):
            
                    bill_record = {
                        "bill_id": f"INV-{uuid.uuid4().hex[:6].upper()}",
                        "booking_id": chosen_booking["booking_id"],
                        "shop_id": manage_shop_id,
                        "patient_name": chosen_booking["name"],
                        "service": service_desc,
                        "subtotal": gross_amt,
                        "discount_pct": discount_pct,
                        "discount": discount_val,
                        "final_total": net_payable,
                        "status": pay_status,
                        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    }
                    bills_db.append(bill_record)
                    save_json_file(BILLS_FILE, bills_db)
    
                    bill_pdf = create_official_pdf(chosen_booking, bill_info=bill_record)
                    st.session_state.manager_bill_pdf = bill_pdf
                    st.session_state.manager_bill_name = f"PatientBill_{chosen_booking.get('token_no', 'TKN')}_{bill_record['bill_id']}.pdf"
    
                    mail_res = dispatch_master_emails(
                        subject=f"Patient Clinic Bill [{chosen_booking.get('token_no', 'TKN')}] - {chosen_booking['name']} (${net_payable:,.2f})",
                        body_text=(
                            f"OFFICIAL CLINIC PATIENT RECEIPT\n"
                            f"Clinic: {chosen_booking['shop_name']} ({manage_shop_id})\n"
                            f"Token: {chosen_booking.get('token_no', 'TKN')} | Patient: {chosen_booking['name']}\n"
                            f"Service: {service_desc}\n"
                            f"Fee: ${gross_amt:,.2f} | Discount ({discount_pct}%): -${discount_val:,.2f}\n"
                            f"Final Payable: ${net_payable:,.2f} [{pay_status}]\n"
                        ),
                        pdf_bytes=bill_pdf,
                        pdf_filename=st.session_state.manager_bill_name,
                        shop_id=manage_shop_id,
                        extra_to=patient_email_opt,
                    )
                    st.success(f"✅ Patient Bill Saved & Sent! {mail_res}")
    
                    if st.session_state.get("manager_bill_pdf"):
                        st.download_button(
                            label="⬇️ Download Patient Final Bill PDF",
                            data=st.session_state.manager_bill_pdf,
                            file_name=st.session_state.manager_bill_name,
                            mime="application/pdf",
                            use_container_width=True,
                        )
        else:
            st.info("No patient tokens booked in this clinic yet.")
            # SECTION B: SUPER MANAGER ONLY (Individual Setup & Single / All-Shop Monthly Billing)
        if is_super:
            st.divider()
            st.markdown(f"### 🏥 Custom Clinic Profile, Plan & Doctor PIN ({manage_shop_id})")
            edit_name = st.text_input("Clinic Name", value=target["name"])
            auto_suggested_slug = make_clean_slug(edit_name, target["shop_no"])
            edit_slug = st.text_input("Custom Website URL Name (Slug)", value=target.get("slug", auto_suggested_slug))
            edit_tagline = st.text_input("Clinic Tagline", value=target.get("tagline", "24x7 Private Specialist Consultation & Outpatient Surgery"))
            col_a, col_b = st.columns(2)
            with col_a:
                edit_city = st.text_input("City, State", value=target["city"])
                edit_phone = st.text_input("Clinic Phone", value=target["phone"])
                saved_plan_fee = float(target.get("custom_monthly_fee", 299.0))
                edit_plan_fee = st.number_input(f"Saved Monthly Plan Rate ({manage_shop_id} $)", min_value=0.0, value=saved_plan_fee, step=10.0)
            with col_b:
                edit_timings = st.text_input("Operating Hours", value=target["timings"])
                edit_pin = st.text_input("Doctor Portal PIN (This Shop)", value=str(target.get("shop_pin", "1001")))
                saved_plan_disc = float(target.get("custom_discount_pct", 15.0))
                edit_plan_disc = st.number_input(f"Saved Discount ({manage_shop_id} %)", min_value=0.0, max_value=100.0, value=saved_plan_disc, step=5.0)
            edit_addr = st.text_input("Street Address", value=target["address"])
            col_vip1, col_vip2, col_vip3 = st.columns(3)
            vip_toggle = col_vip1.toggle("👑 VIP Subscription (Doctor Portal Tag & Suite)", value=bool(target.get("vip_subscription", False)), key="mgr_vip_toggle")
            multi_mode = col_vip2.toggle("🏢 Multi-Branch Group Mode", value=int(target.get("branch_count", 1)) > 1, key="mgr_multi_toggle")
            branch_num = col_vip3.number_input("Total Branches (1 to 100)", min_value=1, max_value=100, value=max(1, int(target.get("branch_count", 1))) if multi_mode else 1, disabled=not multi_mode, key="mgr_branch_num")
            saved_slogan = target.get("clinic_slogan", CLINIC_SLOGAN_OPTIONS[0])
            slogan_idx = CLINIC_SLOGAN_OPTIONS.index(saved_slogan) if saved_slogan in CLINIC_SLOGAN_OPTIONS else 0
            selected_slogan = st.selectbox("⚕️ Select Clinic Mission Slogan (Save to Activate)", CLINIC_SLOGAN_OPTIONS, index=slogan_idx, key="mgr_slogan_pick")
            google_rev_input = st.text_input("Clinic Google Review Link", value=target.get("google_review_url", ""), placeholder="https://g.page...", key="mgr_g_rev")

            if st.button(f"💾 Save {manage_shop_id} Settings & Plan Permanently", use_container_width=True):
                clean_slug_final = make_clean_slug(edit_slug if edit_slug.strip() else edit_name, target["shop_no"])
                shops_db[manage_shop_id]["name"] = edit_name.strip()
                shops_db[manage_shop_id]["slug"] = clean_slug_final
                shops_db[manage_shop_id]["tagline"] = edit_tagline.strip()
                shops_db[manage_shop_id]["city"] = edit_city.strip()
                shops_db[manage_shop_id]["address"] = edit_addr.strip()
                shops_db[manage_shop_id]["phone"] = edit_phone.strip()
                shops_db[manage_shop_id]["timings"] = edit_timings.strip()
                shops_db[manage_shop_id]["shop_pin"] = edit_pin.strip()
                shops_db[manage_shop_id]["custom_monthly_fee"] = float(edit_plan_fee)
                shops_db[manage_shop_id]["custom_discount_pct"] = float(edit_plan_disc)
                shops_db[manage_shop_id]["vip_subscription"] = bool(vip_toggle)
                shops_db[manage_shop_id]["branch_count"] = int(branch_num)
                shops_db[manage_shop_id]["clinic_slogan"] = selected_slogan
                shops_db[manage_shop_id]["google_review_url"] = google_rev_input.strip()
                save_json_file(SHOPS_FILE, shops_db)
                st.success(f"✅ {manage_shop_id} ({edit_name.strip()}) saved permanently!")
                st.rerun()

            st.divider()
            st.markdown(f"### 📆 Monthly Shop Billing (Single Shop or Send All 1–1000)")
            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                billing_month = st.text_input("Billing Month", value=datetime.now().strftime("%B %Y"))
            with col_m2:
                monthly_fee = st.number_input("Monthly Fee ($ USD)", min_value=0.0, value=float(target.get("custom_monthly_fee", 299.0)), step=10.0)
            with col_m3:
                shop_disc_pct = st.number_input("Discount (%)", min_value=0.0, max_value=100.0, value=float(target.get("custom_discount_pct", 15.0)), step=5.0)

            shop_owner_email = st.text_input(
                f"Shop Owner Email ({manage_shop_id})",
                value=target.get("branch_email", ""),
                placeholder="shopowner@clinic.com",
            )
            shop_disc_val = round((monthly_fee * shop_disc_pct) / 100.0, 2)
            shop_net_monthly = round(monthly_fee - shop_disc_val, 2)
            st.info(
                f"**{billing_month} ({manage_shop_id}):** `${monthly_fee:,.2f}`  |  **Discount ({shop_disc_pct}%):** `-${shop_disc_val:,.2f}`  |  "
                f"**Net Due:** `${shop_net_monthly:,.2f}`"
            )

            col_send1, col_send2 = st.columns(2)
            with col_send1:
                send_single_clicked = st.button(f"📨 Send ({manage_shop_id} Only)", use_container_width=True)
            with col_send2:
                send_all_clicked = st.button("🚀 Send All (All Configured Shops)", use_container_width=True)
                if send_single_clicked:
                    monthly_inv_id = f"MTH-{uuid.uuid4().hex[:6].upper()}"
                    shop_dummy_record = {"booking_id": monthly_inv_id, "token_no": f"MONTHLY-{target['shop_no']}", "shop_id": manage_shop_id, "shop_name": target["name"], "name": f"{target['name']} (Owner)", "age_gender": "Monthly Subscription", "phone": target["phone"], "issue": f"Monthly Clinic Portal License ({billing_month})", "department": "Enterprise Clinic Network", "doctor": "Super Manager Billing", "date": billing_month, "time": "Monthly Cycle"}
                    monthly_bill_info = {"service": f"Monthly Clinic Portal Subscription - {billing_month}", "subtotal": monthly_fee, "discount_pct": shop_disc_pct, "discount": shop_disc_val, "final_total": shop_net_monthly, "status": "MONTHLY INVOICE SENT"}
                    monthly_pdf = create_official_pdf(shop_dummy_record, bill_info=monthly_bill_info)
                    st.session_state.monthly_shop_pdf = monthly_pdf
                    st.session_state.monthly_shop_pdf_name = f"Monthly_Bill_{manage_shop_id.replace(' ', '_')}_{monthly_inv_id}.pdf"
                    bills_db.append({"bill_id": monthly_inv_id, "booking_id": "MONTHLY-SUB", "shop_id": manage_shop_id, "patient_name": target["name"], "service": f"Monthly Bill ({billing_month})", "subtotal": monthly_fee, "discount_pct": shop_disc_pct, "discount": shop_disc_val, "final_total": shop_net_monthly, "status": "SENT TO SHOP", "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
                    save_json_file(BILLS_FILE, bills_db)
                    m_mail_res = dispatch_master_emails(subject=f"Monthly Clinic Bill [{billing_month}] - {target['name']} (${shop_net_monthly:,.2f})", body_text=f"MONTHLY CLINIC NETWORK INVOICE\nShop: {target['name']} ({manage_shop_id})\nBilling Month: {billing_month}\nInvoice ID: {monthly_inv_id}\nMonthly Plan: ${monthly_fee:,.2f}\nDiscount: -${shop_disc_val:,.2f} ({shop_disc_pct}%)\nNet Payable: ${shop_net_monthly:,.2f}\n", pdf_bytes=monthly_pdf, pdf_filename=st.session_state.monthly_shop_pdf_name, shop_id=manage_shop_id, extra_to=shop_owner_email)
                    st.success(f"✅ Sent to {manage_shop_id} Only! {m_mail_res}")
                    

            if send_all_clicked:
                sent_shops_count = 0
                for s_key, s_obj in shops_db.items():
                    s_mail = str(s_obj.get("branch_email", "")).strip()
                    if s_mail and "@" in s_mail:
                        s_fee = float(s_obj.get("custom_monthly_fee", monthly_fee))
                        s_disc = float(s_obj.get("custom_discount_pct", shop_disc_pct))
                        s_disc_amt = round((s_fee * s_disc) / 100.0, 2)
                        s_net = round(s_fee - s_disc_amt, 2)
                        bulk_inv_id = f"MTH-{uuid.uuid4().hex[:6].upper()}"
                        bulk_rec = {
                            "booking_id": bulk_inv_id,
                            "token_no": f"MONTHLY-{s_obj['shop_no']}",
                            "shop_id": s_key,
                            "shop_name": s_obj["name"],
                            "name": f"{s_obj['name']} (Owner)",
                            "age_gender": "Monthly Subscription",
                            "phone": s_obj["phone"],
                            "issue": f"Monthly Clinic Portal License ({billing_month})",
                            "department": "Enterprise Clinic Network",
                            "doctor": "Super Manager Billing",
                            "date": billing_month,
                            "time": "Monthly Cycle",
                        }
                        bulk_bill = {
                            "service": f"Monthly Clinic Portal Subscription - {billing_month}",
                            "subtotal": s_fee,
                            "discount_pct": s_disc,
                            "discount": s_disc_amt,
                            "final_total": s_net,
                            "status": "MONTHLY INVOICE SENT",
                        }
                        bulk_pdf = create_official_pdf(bulk_rec, bill_info=bulk_bill)
                        bills_db.append({
                            "bill_id": bulk_inv_id,
                            "booking_id": "MONTHLY-BULK",
                            "shop_id": s_key,
                            "patient_name": s_obj["name"],
                            "service": f"Monthly Bill ({billing_month})",
                            "subtotal": s_fee,
                            "discount_pct": s_disc,
                            "discount": s_disc_amt,
                            "final_total": s_net,
                            "status": "SENT TO ALL SHOPS",
                            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        })
                        dispatch_master_emails(
                            subject=f"Monthly Clinic Bill [{billing_month}] - {s_obj['name']} (${s_net:,.2f})",
                            body_text=(
                                f"MONTHLY CLINIC NETWORK INVOICE\n"
                                f"Shop: {s_obj['name']} ({s_key})\n"
                                f"Month: {billing_month} | Plan: ${s_fee:,.2f} | Discount: -${s_disc_amt:,.2f} | Net Due: ${s_net:,.2f}\n"
                            ),
                            pdf_bytes=bulk_pdf,
                            pdf_filename=f"Monthly_Bill_{s_key.replace(' ', '_')}_{bulk_inv_id}.pdf",
                            shop_id=s_key,
                            extra_to=s_mail,
                        )
                        sent_shops_count += 1
                save_json_file(BILLS_FILE, bills_db)
                if sent_shops_count > 0:
                    st.success(f"🚀 Sent Monthly Bills to ALL {sent_shops_count} active shop(s) with their custom plans!")
                else:
                    st.warning("No shops have a saved Shop Owner Email yet. Save emails in each shop first.")

            if st.session_state.get("monthly_shop_pdf"):
                st.download_button(
                    label="⬇️ Download Monthly Shop Bill PDF",
                    data=st.session_state.monthly_shop_pdf,
                    file_name=st.session_state.monthly_shop_pdf_name,
                    mime="application/pdf",
                    use_container_width=True,
                )

            st.divider()
            st.markdown("### 📧 Super Manager: Shop Owner Email & Sender Gmails")
            edit_branch_email = st.text_input(
                f"Default Shop Owner / Doctor Email ({manage_shop_id})",
                value=target.get("branch_email", ""),
                placeholder="shopowner@clinic.com",
            )
            if st.button("📩 Save Shop Owner Email", use_container_width=True):
                shops_db[manage_shop_id]["branch_email"] = edit_branch_email.strip()
                save_json_file(SHOPS_FILE, shops_db)
                st.success("Shop owner email saved!")

            s_gmail = st.text_input("Add Sender Gmail", placeholder="sender.clinic@gmail.com")
            s_pass = st.text_input("16-Digit Google App Password", type="password", placeholder="xxxx xxxx xxxx xxxx")
            s_scope = st.selectbox("Assign Sender To", options=["ALL", manage_shop_id])
            if st.button("🔐 Save Sender Gmail", use_container_width=True):
                if "@" in s_gmail and len(s_pass.strip()) >= 8:
                    sender_pool_db.append({"email": s_gmail.strip(), "app_password": s_pass.strip(), "scope": s_scope})
                    save_json_file(SENDER_POOL_FILE, sender_pool_db)
                    st.success(f"Sender {s_gmail.strip()} saved!")
                    st.rerun()
                else:
                    st.error("Enter valid Gmail and 16-digit App Password.")

            if sender_pool_db:
                for idx_s, s_item in enumerate(sender_pool_db):
                    st.caption(f"Sender {idx_s + 1}: `{s_item['email']}` → Scope: `{s_item['scope']}`")

            st.divider()
            st.markdown("### 🔒 Private Records & Excel/CSV Export")
            csv_buf = io.StringIO()
            writer = csv.writer(csv_buf)
            writer.writerow(["Token", "Clinic", "Patient", "Age_Gender", "Phone", "Issue", "Doctor", "Date", "Time"])
            for b in shop_bookings:
                writer.writerow([
                    b.get("token_no", ""), b.get("shop_id", ""), b.get("name", ""),
                    b.get("age_gender", ""), b.get("phone", ""), b.get("issue", ""),
                    b.get("doctor", ""), b.get("date", ""), b.get("time", "")
                ])
            st.download_button(
                label=f"📥 Download {manage_shop_id} Private Excel/CSV",
                data=csv_buf.getvalue().encode("utf-8"),
                file_name=f"{manage_shop_id.replace(' ', '_')}_Records.csv",
                mime="text/csv",
                use_container_width=True,
            )

            st.divider()
            st.markdown("### 🌐 Generated Links For This Clinic (1–1000)")
            saved_slug = shops_db[manage_shop_id].get("slug", make_clean_slug(shops_db[manage_shop_id]["name"], target["shop_no"]))
            default_live_url = "https://" + "clinic-chatbot-9xk64x29ylh9gozrsod7.streamlit.app"
            base_app_url = st.text_input("Main Website URL", value=default_live_url).rstrip("/")

            st.write(f"**1. Patient Booking Website Link ({shops_db[manage_shop_id]['name']}):**")
            st.code(f"{base_app_url}/?clinic={saved_slug}", language="text")
            st.write(f"**2. Doctor Billing Portal Link (PIN: `{shops_db[manage_shop_id]['shop_pin']}`):**")
            st.code(f"{base_app_url}/?portal=doctor", language="text")

elif locals().get("entered_key") or locals().get("admin_key") or locals().get("entered_pin"):
    st.error("Access Denied: Invalid Super Manager Key or Doctor PIN")
        
else:
    selected_shop_id = resolve_clinic_from_url()

    if "chat_history" not in st.session_state or st.session_state.get("active_shop") != selected_shop_id:
        reset_patient_session(selected_shop_id)
    current_shop = shops_db[selected_shop_id]
    custom_tagline = current_shop.get("tagline", "Comprehensive Specialist Care & Priority Outpatient Consultations")

    st.markdown(
        f"""
        <div class="clinic-card" style="border:none !important;border-radius:18px;box-shadow:0 14px 34px rgba(15,23,42,0.12);padding:12px 14px 16px 14px !important;min-height:290px !important;display:flex;flex-direction:column;justify-content:space-between;">
            <div style="color:rgba(241,245,249,0.85);font-size:10px;font-weight:600;letter-spacing:2.4px;text-transform:uppercase;">PRIVATE CLINIC</div>
            <div style="margin-top:auto;">
                <div style="font-family:'Cormorant Garamond',Georgia,serif;color:#FFFFFF;font-size:26px;font-weight:600;line-height:1.15;letter-spacing:-0.2px;text-shadow:0 2px 10px rgba(0,0,0,0.35);">{current_shop['name']}</div>
                <div style="height:1px;background:rgba(255,255,255,0.20);margin:6px 0 6px 0;"></div>
                <div style="color:rgba(241,245,249,0.88);font-size:10.5px;line-height:1.35;letter-spacing:0.15px;">{current_shop['address']} &nbsp;•&nbsp; {current_shop['timings']} &nbsp;•&nbsp; {current_shop['phone']}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    active_slogan_banner = current_shop.get("clinic_slogan", CLINIC_SLOGAN_OPTIONS[0])
    st.markdown(
        f"""
        <style>
        [data-testid="stChatMessageAvatarAssistant"] {{
            background: transparent !important;
            color: #C5A059 !important;
            font-size: 20px !important;
            box-shadow: none !important;
        }}
        </style>
        <div style="text-align:center;color:#64748B;font-size:12px;font-weight:500;letter-spacing:0.3px;margin:10px 0 18px 0;">
            <span style="color:#475569;margin-right:5px;">✦</span> {active_slogan_banner}
        </div>
        """,
        unsafe_allow_html=True,
    )
    
    
    
    st.markdown("""<style>[data-testid='stChatMessageAvatarAssistant'],[data-testid='stChatMessageAvatarUser'],[data-testid='stChatMessage']>div:first-child{display:none !important;}[data-testid='stChatMessage']{display:flex !important;flex-direction:column !important;align-items:flex-start !important;background:#FFFFFF !important;border:1px solid rgba(197,160,89,0.4) !important;border-radius:14px !important;padding:14px 16px !important;margin-bottom:10px !important;box-shadow:0 4px 14px rgba(15,23,42,0.04) !important;}[data-testid='stChatMessage']>div{width:100% !important;}[data-testid='stChatMessage']:has([data-testid='stChatMessageAvatarAssistant'])::before{content:"✦  AURELIA CONCIERGE";display:block;width:100%;font-size:10px;font-weight:700;letter-spacing:2px;color:#A17A32;padding-bottom:6px;margin-bottom:8px;border-bottom:1px solid rgba(197,160,89,0.22);}[data-testid='stChatMessage']:has([data-testid='stChatMessageAvatarUser']){background:#F1F5F9 !important;border:1px solid #94A3B8 !important;box-shadow:0 4px 12px rgba(15,23,42,0.05) !important;}[data-testid='stChatMessage']:has([data-testid='stChatMessageAvatarUser'])::before{content:"PATIENT";display:block;width:100%;font-size:10px;font-weight:700;letter-spacing:2px;color:#334155;padding-bottom:5px;margin-bottom:6px;border-bottom:1px solid #CBD5E1;}[data-testid='stChatMessage']:has([data-testid='stChatMessageAvatarUser']) p{color:#0F172A !important;font-weight:500 !important;}</style>""", unsafe_allow_html=True)
    
    
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
        
                

    if st.session_state.step == "completed" and st.session_state.get("latest_pdf"):
        tkn_label = st.session_state.patient_data.get("token_no", "TKN-001")
        st.markdown(
            f"""
            <style>
            [data-testid="stLinkButton"] a {{
                background: #FFFFFF !important;
                color: #0F172A !important;
                border: 1.5px solid #FFFFFF !important;
                border-radius: 14px !important;
                padding: 12px 18px !important;
                font-weight: 600 !important;
                box-shadow: 0 6px 20px rgba(15, 23, 42, 0.07) !important;
                position: relative !important;
            }}
            [data-testid="stLinkButton"] a::before {{
                content: "31";
                position: absolute; left: 14px; top: 50%; transform: translateY(-50%);
                background: #0F172A; color: #F8DF8B; font-size: 11px; font-weight: 700;
                padding: 5px 7px; border-radius: 7px; border-top: 3px solid #D4AF37;
                line-height: 1; letter-spacing: 0.3px;
            }}
            [data-testid="stDownloadButton"] button {{
                background: #FFFFFF !important;
                color: #0F172A !important;
                border: 1.5px solid #FFFFFF !important;
                border-radius: 14px !important;
                padding: 13px 18px !important;
                box-shadow: 0 6px 20px rgba(15, 23, 42, 0.07) !important;
            }}
            [data-testid="stDownloadButton"] button,
            [data-testid="stDownloadButton"] button:hover,
            [data-testid="stDownloadButton"] button:focus,
            [data-testid="stDownloadButton"] button:active {{
                background: #0F172A !important;
                background-color: #0F172A !important;
                color: #FFFFFF !important;
                border: 1.5px solid #FFFFFF !important;
                border-radius: 14px !important;
                padding: 13px 18px !important;
                box-shadow: 0 8px 22px rgba(15, 23, 42, 0.14) !important;
                opacity: 1 !important;
            }}
            [data-testid="stDownloadButton"] button * {{
                color: #FFFFFF !important;
                font-size: 14px !important;
                font-weight: 600 !important;
                letter-spacing: 0.3px !important;
                opacity: 1 !important;
            }}
            [data-testid="stLinkButton"] a * {{
                color: #0F172A !important;
                font-size: 14px !important;
                font-weight: 600 !important;
                letter-spacing: 0.2px !important;
            }}
                    
            [data-testid="stChatInput"] textarea {{
                min-height: 54px !important;
                padding-top: 10px !important;
                padding-bottom: 10px !important;
                line-height: 1.4 !important;
            }}
            </style>
            <div style="background-image:linear-gradient(180deg, rgba(15,23,42,0.48), rgba(15,23,42,0.84)), url('https://unsplash.com'); background-size:cover; background-position:center; padding:18px 20px; border-radius:16px; border:1.5px solid #FFFFFF; box-shadow:0 8px 24px rgba(15,23,42,0.12); margin-bottom:10px;">
                <div style="color:#E2C07D;font-size:10px;font-weight:700;letter-spacing:2px;text-transform:uppercase;">OFFICIAL MEDICAL PASS READY • {tkn_label}</div>
                <div style="font-family:'Playfair Display',Georgia,serif;color:#FFFFFF;font-size:21px;font-weight:600;margin-top:4px;text-shadow:0 2px 10px rgba(0,0,0,0.4);">{current_shop['name']} — Appointment Slip</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.download_button(
            label="Download Appointment PDF",
            data=st.session_state.latest_pdf,
            file_name=f"Appointment_{tkn_label}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
        st.markdown(
            f"""
            <div style="background:linear-gradient(135deg,#FCFBF8 0%,#F7F4EC 100%);border:1.5px solid #FFFFFF;border-radius:14px;padding:12px 16px;margin-top:8px;margin-bottom:8px;box-shadow:0 6px 20px rgba(15,23,42,0.06);">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
                    <div style="display:flex;align-items:center;gap:6px;color:#0F172A;font-size:11px;font-weight:700;letter-spacing:1.1px;text-transform:uppercase;">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="10" fill="#15803D"/><path d="M8 12.5L10.5 15L16 9.5" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>
                        <span>CLINICAL PASS VERIFIED</span>
                    </div>
                    <span style="background:#0F172A;color:#FFFFFF;border:1px solid #FFFFFF;font-size:10.5px;font-weight:700;letter-spacing:1px;padding:4px 11px;border-radius:999px;">MRN • {tkn_label}</span>
                </div>
                <div style="color:#64748B;font-size:11.5px;font-weight:500;letter-spacing:0.2px;border-top:1px solid rgba(15,23,42,0.06);padding-top:6px;margin-top:4px;">256-Bit TLS Encrypted • Private Concierge</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        import urllib.parse
        _gcal_title = urllib.parse.quote(f"Appointment at {current_shop['name']} ({tkn_label})")
        _gcal_details = urllib.parse.quote(f"Specialist: {st.session_state.patient_data.get('service','Consultation')} | Token: {tkn_label}")
        _gcal_loc = urllib.parse.quote(current_shop.get("address", ""))
        _gcal_scheme = "https" + "://"
        _gcal_domain = "calendar." + "google.com"
        _gcal_route = "/calendar" + "/render"
        _gcal_query = f"?action=TEMPLATE&text={_gcal_title}&details={_gcal_details}&location={_gcal_loc}"
        _gcal_url = _gcal_scheme + _gcal_domain + _gcal_route + _gcal_query
        st.link_button("Add to Google Calendar", _gcal_url, use_container_width=True)
                
        
    import re as _re_slots
    _cur_s = str(st.session_state.get("step", ""))
    if _cur_s == "ask_date":
        _d_cols = st.columns(2)
        for _di, _dlbl in enumerate(["Today", "Tomorrow"]):
            if _d_cols[_di].button(_dlbl, key=f"qdate_{_di}", use_container_width=True):
                st.session_state["_quick_chip"] = _dlbl
                st.rerun()
    elif _cur_s == "ask_time":
        _last_b = st.session_state.chat_history[-1]["content"] if st.session_state.get("chat_history") else ""
        _t_slots = list(dict.fromkeys(_re_slots.findall(r"\b\d{1,2}:\d{2}\s*(?:AM|PM)\b", _last_b)))[:4]
        if _t_slots:
            _t_cols = st.columns(len(_t_slots))
            for _ti, _tlbl in enumerate(_t_slots):
                if _t_cols[_ti].button(_tlbl, key=f"qtime_{_ti}", use_container_width=True):
                    st.session_state["_quick_chip"] = _tlbl
                    st.rerun()
                        
                        
                        
        st.markdown("<div style='height:75px'></div>", unsafe_allow_html=True)
        
                        
    user_reply = st.chat_input("Describe your symptom, surgery, dental concern, or reply...")
    if not user_reply and st.session_state.get("_quick_chip"):
            user_reply = st.session_state.pop("_quick_chip")
            
    if user_reply and user_reply.strip():
        clean_reply = user_reply.strip()
        st.session_state.chat_history.append({"role": "user", "content": clean_reply})
        with st.chat_message("user"):
            st.markdown(clean_reply)

        step = st.session_state.step
        data = st.session_state.patient_data
        bot_reply = ""

        if step == "ask_issue":
            if is_skipped_issue(clean_reply):
                data["issue"] = "General Consultation"
                st.session_state.step = "ask_name"
                bot_reply = "Understood. Please enter the **Patient's Full Name**:"
            else:
                    med_keywords = {"pain", "ache", "fever", "cough", "cold", "flu", "skin", "rash", "acne", "allergy", "tooth", "teeth", "dental", "dentist", "root", "canal", "gum", "implant", "implants", "veneers", "invisalign", "cavity", "crown", "braces", "whitening", "eye", "vision", "lasik", "cataract", "retina", "ear", "nose", "throat", "ent", "sinus", "heart", "cardio", "cardiologist", "chest", "bp", "pressure", "diabetes", "sugar", "thyroid", "stomach", "gastro", "gas", "acidity", "ulcer", "liver", "kidney", "stone", "urology", "back", "spine", "neck", "knee", "hip", "joint", "bone", "fracture", "ortho", "orthopedic", "physio", "therapy", "surgery", "surgeon", "plastic", "cosmetic", "rhinoplasty", "liposuction", "tummy", "breast", "facelift", "hernia", "appendix", "gallbladder", "piles", "laser", "botox", "filler", "fillers", "medspa", "hair", "transplant", "fue", "prp", "facial", "derma", "dermatologist", "neuro", "neurologist", "neurosurgery", "brain", "nerve", "seizure", "stroke", "ivf", "fertility", "pregnancy", "gyno", "gynecologist", "period", "child", "pediatric", "headache", "migraine", "dizzy", "vomit", "nausea", "infection", "wound", "burn", "swelling", "bleeding", "cancer", "oncology", "tumor", "biopsy", "bariatric", "weight", "checkup", "consult", "consultation", "specialist", "scan", "xray", "x-ray", "mri", "ct", "ultrasound", "blood", "test", "lab", "vaccine", "mental", "psychiatrist", "anxiety", "stress", "sleep", "asthma", "breathing"}
                    has_med_word = any(k in clean_reply.lower() for k in med_keywords)
                    if not has_med_word or len(clean_reply.strip()) < 4 or clean_reply.strip().isdigit():
                        bot_reply = "❌ Please enter a valid **symptom, pain, dental, or surgery issue** first (do not enter your name yet)."
                    else:
                            matched = analyze_and_fix_symptom(clean_reply)
                            if not matched:
                                bot_reply = "❌ Please enter a valid symptom, pain, dental, or surgery issue first."
                                   
                            else:
                                data["issue"] = matched["issue"]
                                data["department"] = matched["department"]
                                data["doctor"] = matched["doctor"]
                                st.session_state.step = "ask_name"
                                bot_reply = (
                                    f"Noted: **{data['issue']}**\n"
                                    f"🏥 **Department:** {data['department']}\n"
                                    f"👨‍⚕️ **Specialist:** {data['doctor']}\n\n"
                                    "Please enter the **Patient's Full Name**:"
                        )

        elif step == "ask_name":
                if not validate_strict_name(clean_reply):
                    bot_reply = "❌ Invalid name. Please enter the **Patient's Full Name** using letters only (e.g., *Sophia Miller*):"
                else:
                    data["name"] = clean_reply.title()
                    st.session_state.step = "ask_age_gender"
                    bot_reply = f"Thank you, **{data['name']}**. Please enter **Age & Gender** (e.g., *32 Female* or *40 Male*):"
    
        elif step == "ask_age_gender":
                if len(clean_reply) < 3 or not re.search(r"\d", clean_reply):
                    bot_reply = "❌ Please enter both **Age and Gender** (e.g., *35 Male*):"
                else:
                    data["age_gender"] = clean_reply.title()
                    st.session_state.step = "ask_phone"
                    bot_reply = "Please enter your **exact 10-digit mobile number** (9 or 11 digits will not be accepted):"
    
        elif step == "ask_phone":
                formatted_phone = validate_strict_10_digit_phone(clean_reply)
                if not formatted_phone:
                    digits_count = len(re.sub(r"\D", "", clean_reply))
                    bot_reply = (
                        f"❌ **Invalid Phone Number ({digits_count} digits).** Please enter **strictly 10 valid digits** (e.g., `2125550147`):"
                    )
                else:
                    data["phone"] = formatted_phone
                    st.session_state.step = "ask_date"
                    bot_reply = f"✅ Number verified (**+1 {data['phone']}**). Which **Date** would you like to book? (e.g., *Tomorrow* or *Dec 24*):"
    
        elif step == "ask_date":
                import re
                from datetime import timedelta
                _d_raw = clean_reply.strip()
                _d_low = _d_raw.lower()
                _m_rel = re.match(r"^(today|tomorrow|tommorrow|day\s*3|day\s*2|day\s*1)\b(.*)$", _d_low)
                _day_label = None
                _embedded_time = ""
                if _m_rel:
                    _w = _m_rel.group(1).replace(" ", "")
                    _off = 0 if _w in ("today", "day1") else (1 if _w in ("tomorrow", "tommorrow", "day2") else 2)
                    _day_label = (datetime.now() + timedelta(days=_off)).strftime("%b %d, %Y")
                    _rest = _m_rel.group(2).strip()
            
                    if _rest:
                        _m_num = re.search(r"\b(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)\b", _rest)
                        if _m_num and not re.search(r"[a-z]{3,}", re.sub(r"\b(?:am|pm|at|on)\b", "", _rest)):
                            _embedded_time = _m_num.group(1).strip()
                        else:
                            _day_label = None
                elif len(_d_raw) >= 3 and re.search(r"\d", _d_raw) and not re.search(r"[^a-z0-9\s,/\-:]", _d_low):
                    _day_label = _d_raw

                if not _day_label:
                    bot_reply = "✦ Please enter a valid **Date** (e.g., **Today**, **Tomorrow**, or **Tomorrow 4 PM**)."
                else:
                    def _day_open_hours(d_str):
                        _b_mins = []
                        for _b in bookings_db:
                            if _b.get("shop_id") == selected_shop_id and str(_b.get("date", "")).strip().lower() == d_str.lower():
                                _ms = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b", str(_b.get("time", "")).lower())
                                if _ms:
                                    _h, _m = int(_ms.group(1)), int(_ms.group(2) or 0)
                                    _ap = _ms.group(3)
                                    if _ap == "am": _h24 = 0 if _h == 12 else _h
                                    elif _ap == "pm": _h24 = 12 if _h == 12 else _h + 12
                                    else: _h24 = _h + 12 if 1 <= _h <= 7 else _h
                                    _b_mins.append(_h24 * 60 + _m)
                        _hrs = []
                        for _h in range(9, 19):
                            _hm = _h * 60
                            if _hm == 12 * 60 + 30 or (16 * 60 < _hm < 16 * 60 + 30):
                                continue
                            if sum(1 for bm in _b_mins if abs(bm - _hm) < 30) == 0 or sum(1 for bm in _b_mins if abs(bm - (_hm + 30)) < 30) == 0:
                                _hh = 12 if (_h % 12 == 0) else (_h % 12)
                                _ap_s = "AM" if _h < 12 else "PM"
                                _hrs.append(f"{_hh:02d}:00 {_ap_s}")
                        return _hrs

                    _avail_hrs = _day_open_hours(_day_label)
                    if not _avail_hrs:
                        _max_d = int(shops_db[selected_shop_id].get("max_lookahead_days", 3))
                        _next_days = [(datetime.now() + timedelta(days=i)).strftime("%b %d, %Y") for i in range(1, _max_d)]
                        
                        _found_day, _found_hrs = None, []
                        for _nd in _next_days:
                            _nh = _day_open_hours(_nd)
                            if _nh:
                                _found_day, _found_hrs = _nd, _nh
                                break
                        if _found_day:
                            data["date"] = _found_day
                            st.session_state.step = "ask_time"
                            bot_reply = (
                                f"✦ **All slots for {_day_label} are completely booked.**\n\n"
                                f"✦ Next available day is **{_found_day}** — open hours: **{', '.join(_found_hrs[:6])}**.\n\n"
                                f"✦ Please reply with your preferred time for **{_found_day}**."
                            )
                        else:
                            bot_reply = f"✦ **All slots for {_day_label} and the next {_max_d} day(s) are completely booked.** Please enter a later date."
                    elif _embedded_time:
                        data["date"] = _day_label
                        st.session_state.step = "ask_time"
                        clean_reply = _embedded_time
                        step = "ask_time"
                    else:
                        data["date"] = _day_label
                        st.session_state.step = "ask_time"
                        bot_reply = (
                            f"✦ **{ _day_label }** selected — open hours: **{', '.join(_avail_hrs[:6])}**.\n\n"
                            "✦ Please reply with your preferred **Time** (e.g., **04:00 PM** or **Morning / Afternoon / Evening**):"
                        )

        if step == "ask_time":
            import re
            t_clean = clean_reply.strip().lower()
            m_time = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b", t_clean)
            valid_slot = False
            if t_clean in {"morning", "afternoon", "evening"}:
                valid_slot = True
            elif m_time:
                hr = int(m_time.group(1))
                mins = int(m_time.group(2) or 0)
                mer = m_time.group(3)
                if 1 <= hr <= 12 and 0 <= mins <= 59:
                    if mer == "am":
                        hr24 = 12 if hr == 12 else hr
                    elif mer == "pm":
                        hr24 = 12 if hr == 12 else hr + 12
                    else:
                        hr24 = hr if 9 <= hr <= 12 else (hr + 12 if 1 <= hr <= 7 else -1)
                    if hr24 != -1:
                        total_mins = hr24 * 60 + mins
                        in_morning = (9 * 60) <= total_mins <= (12 * 60)
                        in_afternoon = (13 * 60) <= total_mins <= (16 * 60)
                        in_evening = (16 * 60 + 30) <= total_mins <= (19 * 60)
                        valid_slot = in_morning or in_afternoon or in_evening
            if not valid_slot:
                bot_reply = "❌ Outside open clinic slots! Break hours (**12:01 PM–12:59 PM** & **04:01 PM–04:29 PM**) and after **07:00 PM** are closed. Please enter a time within **09:00 AM–12:00 PM**, **01:00 PM–04:00 PM**, or **04:30 PM–07:00 PM**."
            else:
                def _parse_slot_mins(t_str):
                    m_s = re.search(r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b", str(t_str).strip().lower())
                    if not m_s:
                        return -1
                    h_v = int(m_s.group(1))
                    m_v = int(m_s.group(2) or 0)
                    mer_v = m_s.group(3)
                    if not (1 <= h_v <= 12 and 0 <= m_v <= 59):
                        return -1
                    if mer_v == "am":
                        h24_v = 0 if h_v == 12 else h_v
                    elif mer_v == "pm":
                        h24_v = 12 if h_v == 12 else h_v + 12
                    else:
                        h24_v = h_v if 9 <= h_v <= 12 else (h_v + 12 if 1 <= h_v <= 7 else -1)
                    return (h24_v * 60 + m_v) if h24_v != -1 else -1

                def fmt_mins(total_m):
                    h24_v = (total_m // 60) % 24
                    m_v = total_m % 60
                    mer_v = "AM" if h24_v < 12 else "PM"
                    h12_v = 12 if (h24_v % 12) == 0 else (h24_v % 12)
                    return f"{h12_v:02d}:{m_v:02d} {mer_v}"

                def _is_clinic_open_mins(total_m):
                        _sm = str(shops_db[selected_shop_id].get("schedule_mode", "12-Hour (09:00 AM - 09:00 PM)"))
                        _em_raw = shops_db[selected_shop_id].get("emergency_hold_hr", [])
                        _em_list = _em_raw if isinstance(_em_raw, list) else ([_em_raw] if (_em_raw and _em_raw != "None") else [])
                        for _em_item in _em_list:
                            _em_m = _parse_slot_mins(str(_em_item))
                            if _em_m != -1 and _em_m <= total_m < _em_m + 60:
                                return False
                        if "8-Hour" in _sm:
                            return (9 * 60 <= total_m < 12 * 60) or (13 * 60 <= total_m < 17 * 60)
                        elif "16-Hour" in _sm:
                            return (7 * 60 <= total_m < 12 * 60) or (13 * 60 <= total_m < 16 * 60) or (16 * 60 + 30 <= total_m < 23 * 60)
                        elif "24-Hour" in _sm:
                            return 0 <= total_m < 24 * 60
                        return (9 * 60 <= total_m < 12 * 60) or (13 * 60 <= total_m < 16 * 60) or (16 * 60 + 30 <= total_m < 21 * 60)
                        

                same_day_mins = []
                for b in bookings_db:
                    if b.get("shop_id") == selected_shop_id and str(b.get("date", "")).strip().lower() == str(data.get("date", "")).strip().lower():
                        bm = _parse_slot_mins(b.get("time", ""))
                        if bm != -1:
                            same_day_mins.append(bm)

                req_hr_start = (hr24 * 60) if m_time else (9 * 60 if t_clean == "morning" else (13 * 60 if t_clean == "afternoon" else (16 * 60 + 30)))
                assigned_mins = None
                for cand_m in [req_hr_start, req_hr_start + 30]:
                    if _is_clinic_open_mins(cand_m) and sum(1 for bm in same_day_mins if abs(bm - cand_m) < 30) == 0:
                        assigned_mins = cand_m
                        break

                if assigned_mins is None:
                            from zoneinfo import ZoneInfo
                            _tz_lookup = {
                                "US Eastern (New York / Miami)": "America/New_York",
                                "US Central (Texas / Chicago)": "America/Chicago",
                                "US Mountain (Denver / Phoenix)": "America/Denver",
                                "US Pacific (California / LA)": "America/Los_Angeles",
                            }
                            _cl_tz = _tz_lookup.get(shops_db[selected_shop_id].get("clinic_tz", "US Eastern (New York / Miami)"), "America/New_York")
                            _cl_now = datetime.now(ZoneInfo(_cl_tz))
                            _is_today_sel = str(data.get("date", "")).strip() in ("Today", _cl_now.strftime("%Y-%m-%d"), _cl_now.strftime("%b %d, %Y"))
                            _min_allowed_m = (_cl_now.hour * 60 + _cl_now.minute + 15) if _is_today_sel else 0
                            _open_hours = []
                            for _hr in range(0, 24):
                                _hm = _hr * 60
                                if _hm >= _min_allowed_m and _is_clinic_open_mins(_hm) and (sum(1 for bm in same_day_mins if abs(bm - _hm) < 30) == 0 or sum(1 for bm in same_day_mins if abs(bm - (_hm + 30)) < 30) == 0):
                                    _open_hours.append(fmt_mins(_hm))
                            _open_list_txt = ", ".join(_open_hours[:8]) if _open_hours else "None"
                            next_suggested = None
                            for check_m in range(0, 24 * 60, 30):
                                if check_m >= _min_allowed_m and _is_clinic_open_mins(check_m) and sum(1 for bm in same_day_mins if abs(bm - check_m) < 30) == 0:
                                    next_suggested = fmt_mins(check_m)
                                    break
                            if next_suggested:
                                bot_reply = (
                                    f"✦ **That time is unavailable.**\n\n"
                                    f"✦ **Available open hours on {data['date']}:** {_open_list_txt}\n\n"
                                    f"✦ Next earliest available slot is **{next_suggested}** — reply with **{next_suggested}** (or any open time above) to confirm."
                                )
                            else:
                                bot_reply = f"✦ **No remaining slots on {data['date']}.** Please enter another date and time (e.g., **Tomorrow at 11:00 AM**)."
                                
                else:
                    final_time_str = fmt_mins(assigned_mins)
                            
                    data["time"] = final_time_str
                    data["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    shop_existing_count = len([b for b in bookings_db if b.get("shop_id") == selected_shop_id])
                    token_number = f"TKN-{shop_existing_count + 1:03d}"
                    data["token_no"] = token_number
                    st.session_state.step = "completed"
                    
                    bookings_db.append(dict(data))
                    pdf_bytes = create_official_pdf(data)
                    st.session_state.latest_pdf = pdf_bytes
                    issue_text = data["issue"] if data["issue"] else "Private Consultation"

                    try:
                        save_json_file(BOOKINGS_FILE, list(bookings_db))
                    except Exception:
                        pass
                    try:
                        mail_status = dispatch_master_emails(
                            subject=f"Confirmed: {data.get('name', 'Patient')} ({token_number}) — {data.get('date', '')} at {data.get('time', '')}",
                            body_text=(
                                f"VIP Appointment Confirmed — {data.get('shop_name', 'Clinic')}\n\n"
                                f"• Patient: {data.get('name', '')} ({data.get('age_gender', '')})\n"
                                f"• Phone: +1 {data.get('phone', '')}\n"
                                f"• Token: {token_number}\n"
                                f"• Service: {issue_text}\n"
                                f"• Specialist: {data.get('doctor', 'Assigned Specialist')}\n"
                                f"• Date & Time: {data.get('date', '')} at {data.get('time', '')}\n\n"
                                f"Official VIP Pass PDF is attached below."
                            ),
                            pdf_bytes=pdf_bytes,
                            pdf_filename=f"Appointment_{token_number}.pdf",
                            shop_id=data.get("shop_id", "Shop 1"),
                        )
                    except Exception as _me:
                        mail_status = f"Error: {_me}"
    
                    bot_reply = (
                        f"✅ **Appointment Confirmed — {data['shop_name']}**\n\n"
                        f"- **Token Number:** `{token_number}`\n"
                        f"- **Patient Name:** {data['name']} ({data['age_gender']})\n"
                        f"- **Phone Number:** +1 {data['phone']}\n"
                        f"- **Care / Surgery:** {issue_text}\n"
                        f"- **Specialist:** {data['doctor']}\n"
                        f"- **Date & Time:** {data['date']} at {data['time']}\n"
                        f"- **Doctor Alert:** {mail_status}\n\n"
                        "⬇️ Download your **Official Appointment & Token Slip (PDF)** below and present it at the clinic (or type **new**):"
                    )
                    active_slogan_pt = shops_db[selected_shop_id].get("clinic_slogan", CLINIC_SLOGAN_OPTIONS[0])
                    ref_code = f"CARE-{str(token_number).replace('TKN-', '')}-VIP"
                    st.session_state.latest_ics = build_ics_invite(data["shop_name"], data["name"], str(data["date"]), str(data["time"]), token_number, active_slogan_pt)
                    st.session_state.latest_ref_code = ref_code

        elif step == "completed":
                if clean_reply.strip().lower() in ["new", "reset", "book"]:
                    reset_patient_session(selected_shop_id)
                    st.rerun()
                else:
                    bot_reply = "✦ **Your appointment is confirmed.** Download your PDF pass below or type **new** to schedule another visit."
                    

        st.session_state.chat_history.append({"role": "assistant", "content": bot_reply})
        with st.chat_message("assistant", avatar="✨"):
            st.markdown(bot_reply)
        st.rerun()
        # --- AI Missed-Call 5-Second Text-Back Engine ---
def send_missed_call_sms(caller_phone: str, shop_id: str, base_app_url: str = ""):
    shop_cfg = shops_db.get(shop_id, {})
    if not shop_cfg.get("missed_call_sms_enabled", True):
        return False, "Disabled for this clinic"
    sid = os.environ.get("TWILIO_SID", "")
    tok = os.environ.get("TWILIO_TOKEN", "")
    from_num = (os.environ.get("TWILIO_PHONE", "") or shop_cfg.get("twilio_number", "")).strip()
    if not sid or not tok or not from_num:
        return False, "Twilio credentials pending"
    clinic_slug = urllib.parse.quote(shop_cfg.get("name", "Clinic"))
    link = f"{base_app_url.rstrip('/')}/?clinic={clinic_slug}" if base_app_url else f"?clinic={clinic_slug}"
    tpl = shop_cfg.get("missed_call_tpl") or f"Hi! Sorry we missed your call at {shop_cfg.get('name', 'our clinic')}. Book instantly here: {link}"
    body_txt = tpl.replace("{booking_link}", link)
    try:
        import base64
        auth = base64.b64encode(f"{sid}:{tok}".encode()).decode()
        data_enc = urllib.parse.urlencode({"To": caller_phone, "From": from_num, "Body": body_txt}).encode("utf-8")
        req = urllib.request.Request(
            "".join(["https://", "api.", "twilio", ".com/2010-04-01/Accounts/", sid, "/Messages.json"]),
            data=data_enc,
            headers={"Authorization": f"Basic {auth}", "Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=8)
        return True, body_txt
    except urllib.error.HTTPError as he:
        return False, he.read().decode("utf-8", errors="ignore")
    except Exception as e:
        return False, str(e)

if st.query_params.get("missed_call_from"):
    _caller = str(st.query_params.get("missed_call_from")).strip()
    _target_sid = str(st.query_params.get("shop_id", "1")).strip()
    _ok, _res_msg = send_missed_call_sms(_caller, _target_sid)
    st.success(f"✦ Missed-Call Text-Back Triggered: {_res_msg}" if _ok else f"✦ Text-Back Standby: {_res_msg}")
    # --- Smart Google Review Booster + Negative Feedback Shield ---
if st.query_params.get("review") == "1":
    _rev_clinic_q = str(st.query_params.get("clinic", "")).strip().lower()
    _rev_sid = "1"
    for _k_id, _s_val in shops_db.items():
        if _rev_clinic_q and _rev_clinic_q in str(_s_val.get("name", "")).lower():
            _rev_sid = _k_id
            break
    _rev_shop = shops_db.get(_rev_sid, {})
    _rev_cname = _rev_shop.get("name", "Aurelia Medical")
    _g_link = _rev_shop.get("google_review_url", "").strip()
    if "vip_star_rating" not in st.session_state:
        st.session_state["vip_star_rating"] = 5

    st.markdown(f"""
    <style>
      .stChatMessage, [data-testid="stChatInput"], [data-testid="stBottom"] {{ display: none !important; }}
      .million-card {{
        max-width: 600px; margin: 14px auto 18px auto; padding: 34px 30px;
        background: linear-gradient(145deg, #FFFFFF 0%, #FAF7F0 100%);
        border: 1.5px solid #D4AF37; border-radius: 24px;
        box-shadow: 0 20px 50px rgba(15, 23, 42, 0.10), inset 0 1px 0 rgba(255,255,255,0.9);
        text-align: center;
      }}
      .million-crown {{
        display: inline-block; padding: 6px 16px; border-radius: 999px;
        background: #0F172A; color: #F3D06B; font-size: 11px;
        font-weight: 700; letter-spacing: 2px; text-transform: uppercase;
      }}
      .million-title {{
        margin: 14px 0 8px 0; font-family: Georgia, serif; font-size: 28px;
        font-weight: 700; color: #0F172A; letter-spacing: 0.3px;
      }}
      .million-divider {{
        width: 64px; height: 2px; background: linear-gradient(90deg, transparent, #D4AF37, transparent);
        margin: 12px auto 14px auto;
      }}
      .million-sub {{
        margin: 0 auto; max-width: 460px; font-size: 15px; color: #475569; line-height: 1.6;
      }}
      .gold-stars-display {{
        font-size: 38px; letter-spacing: 8px; margin: 18px 0 6px 0;
        color: #EAB308; text-shadow: 0 4px 14px rgba(234, 179, 8, 0.35);
      }}
      .gold-rating-label {{
        font-size: 12px; font-weight: 700; letter-spacing: 1.6px;
        color: #8A6D2F; text-transform: uppercase;
      }}
      div[data-testid="stLinkButton"] a {{
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%) !important;
        color: #F8DF8B !important; border: 1.5px solid #D4AF37 !important;
        border-radius: 14px !important; padding: 14px 24px !important;
        font-size: 16px !important; font-weight: 700 !important;
        letter-spacing: 0.6px !important; box-shadow: 0 10px 25px rgba(15, 23, 42, 0.22) !important;
      }}
      div[data-testid="stLinkButton"] a:hover {{
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%) !important;
        color: #FFFFFF !important; border-color: #F59E0B !important;
      }}
    </style>
    """, unsafe_allow_html=True)

    _cur_s = st.session_state["vip_star_rating"]
    _star_visual = ("★" * _cur_s) + ("☆" * (5 - _cur_s))
    _label_map = {
        5: "5.0 / 5.0 — EXCEPTIONAL CONCIERGE CARE",
        4: "4.0 / 5.0 — DISTINGUISHED EXPERIENCE",
        3: "3.0 / 5.0 — STANDARD VISIT",
        2: "2.0 / 5.0 — BELOW EXPECTATIONS",
        1: "1.0 / 5.0 — IMMEDIATE EXECUTIVE ATTENTION",
    }

    st.markdown(f"""
    <div class="million-card">
      <div class="million-crown">✦ Private Patient Concierge</div>
      <div class="million-title">{_rev_cname}</div>
      <div class="million-divider"></div>
      <p class="million-sub">Your health and experience define our legacy. Select your star rating below to share your private feedback.</p>
      <div class="gold-stars-display">{_star_visual}</div>
      <div class="gold-rating-label">{_label_map.get(_cur_s, "")}</div>
    </div>
    """, unsafe_allow_html=True)

    _scols = st.columns(5)
    for _idx in range(1, 6):
        with _scols[_idx - 1]:
            _btn_txt = f"★ {_idx} Star" if _idx == 1 else f"★ {_idx} Stars"
            if st.button(_btn_txt, key=f"vip_s_{_idx}", use_container_width=True):
                st.session_state["vip_star_rating"] = _idx
                st.rerun()

    if _cur_s >= 4:
        st.markdown(
            "<p style='text-align:center; color:#0F172A; font-size:15px; font-weight:600; margin:14px 0 10px 0;'>"
            "✦ We are honored by your 5-star distinction. Kindly publish your review on Google to help others discover our practice:"
            "</p>",
            unsafe_allow_html=True,
        )
        if _g_link:
            st.link_button("✦ Publish Official 5-Star Review on Google →", _g_link, use_container_width=True)
        else:
            st.info("✦ Official Google Review link will appear here once configured by the clinic.")
    else:
        st.warning("✦ Your satisfaction is our highest priority. Share your thoughts confidentially with our Executive Medical Director:")
        _p_name = st.text_input("Patient Full Name (Optional)", key="priv_rev_name")
        _p_msg = st.text_area("Confidential Note for Executive Management", key="priv_rev_msg")
        if st.button("✦ Transmit Confidential Feedback to Director", key="priv_rev_btn", use_container_width=True, type="primary"):
            if _p_msg.strip():
                _clist = shops_db[_rev_sid].setdefault("private_complaints", [])
                _clist.append({
                    "stars": _cur_s,
                    "name": _p_name.strip() or "Anonymous Patient",
                    "message": _p_msg.strip(),
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                })
                save_json_file(SHOPS_FILE, shops_db)
                st.success("✦ Received with gratitude. Our Executive Medical Director has been notified privately.")
                
