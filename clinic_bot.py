import streamlit as st
import json
import os
import re
import uuid
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from datetime import datetime
from fpdf import FPDF

# ---------------------------------------------------------
# 1. Page Configuration & Security Keys
# ---------------------------------------------------------
st.set_page_config(
    page_title="Private Luxury Clinic Portal",
    page_icon="🌿",
    layout="centered",
)

SHOPS_FILE = "usa_clinics_1000.json"
BOOKINGS_FILE = "usa_private_bookings.json"
BILLS_FILE = "usa_billing_ledger.json"
EMAIL_LIST_FILE = "usa_notification_emails.json"
SUPER_ADMIN_KEY = "USAELITE2026"
TOTAL_SHOPS = 1000

# ---------------------------------------------------------
# 2. Boutique Luxury Emerald & Ivory UI Styling
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f4f8f6 0%, #fafcfa 55%, #ffffff 100%) !important;
        color: #14362b !important;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {background: transparent !important;}
    [data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #d9e8e2 !important;
    }
    [data-testid="stSidebar"] * {
        color: #14362b !important;
    }
    .clinic-card {
        background: linear-gradient(135deg, #11382c 0%, #1b4d3e 100%);
        border: 1.5px solid #c5a059;
        border-radius: 18px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow: 0 10px 28px rgba(17, 56, 44, 0.14);
    }
    .clinic-badge {
        display: inline-block;
        background: rgba(197, 160, 89, 0.2);
        color: #f3d999;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
        padding: 3px 10px;
        border-radius: 20px;
        margin-bottom: 8px;
    }
    .clinic-title {
        color: #ffffff !important;
        font-size: 1.38rem;
        font-weight: 700;
        margin: 0;
        line-height: 1.3;
    }
    .clinic-meta {
        color: #cde3da !important;
        font-size: 0.86rem;
        margin-top: 6px;
    }
    .stChatMessage {
        background-color: #ffffff !important;
        border: 1px solid #e1ede8 !important;
        border-radius: 16px !important;
        padding: 14px 18px !important;
        margin-bottom: 10px !important;
        box-shadow: 0 3px 12px rgba(20, 54, 43, 0.04) !important;
    }
    .stChatMessage p, .stChatMessage li, .stChatMessage span, .stChatMessage div {
        color: #14362b !important;
        font-size: 14.8px !important;
        line-height: 1.6 !important;
    }
    .stChatMessage code {
        background-color: #ebf5f0 !important;
        color: #11382c !important;
        padding: 2px 7px !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
    }
    .stButton > button, .stDownloadButton > button {
        background: linear-gradient(135deg, #1b4d3e 0%, #11382c 100%) !important;
        color: #ffffff !important;
        border: 1px solid #c5a059 !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1rem !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: #ffffff !important;
        color: #14362b !important;
        border: 1.5px solid #9ec4b6 !important;
        border-radius: 14px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# ---------------------------------------------------------
# 3. Persistent Storage (1,000 Clinics, Bookings, Bills & Emails)
# ---------------------------------------------------------
def load_json_file(filepath, default_data):
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    save_json_file(filepath, default_data)
    return default_data

def save_json_file(filepath, data):
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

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
        shops[shop_id] = {
            "shop_no": i,
            "name": f"Aurelia Private Clinic • Suite #{i}",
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

# ---------------------------------------------------------
# 4. Luxury PDF Clinic Slip & Invoice Generator
# ---------------------------------------------------------
def create_official_pdf(record: dict, bill_info: dict = None) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_fill_color(17, 56, 44)
    pdf.rect(10, 10, 190, 30, "F")
    pdf.set_draw_color(197, 160, 89)
    pdf.set_line_width(0.7)
    pdf.rect(10, 10, 190, 30, "D")

    pdf.set_text_color(243, 217, 153)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_xy(10, 14)
    safe_clinic = record["shop_name"].encode("latin-1", "replace").decode("latin-1")
    pdf.cell(190, 8, safe_clinic, align="C", ln=True)

    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "", 9.5)
    doc_type = "PRIVATE CLINIC RECEIPT & INVOICE" if bill_info else "PRIVATE CLINIC APPOINTMENT SLIP"
    pdf.cell(190, 6, f"{record['shop_id']}  |  {doc_type}", align="C", ln=True)

    pdf.set_text_color(25, 25, 25)
    pdf.set_xy(12, 46)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(95, 7, f"Slip ID: {record['booking_id']}")
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(90, 7, f"Date: {datetime.now().strftime('%m/%d/%Y %I:%M %p')}", align="R", ln=True)

    pdf.line(10, 54, 200, 54)
    pdf.ln(4)

    details = [
        ("Clinic", f"{record['shop_name']} ({record['shop_id']})"),
        ("Patient Name", record["name"]),
        ("Age & Gender", record["age_gender"]),
        ("US Phone", f"+1 {record['phone']}"),
        ("Care / Procedure", record["issue"] or "Private Physician Consultation"),
        ("Specialty", record["department"]),
        ("Consultant", record["doctor"]),
        ("Appointment Date", record["date"]),
        ("Time Slot", record["time"]),
    ]

    for label, val in details:
        safe_val = str(val).encode("latin-1", "replace").decode("latin-1")
        pdf.set_x(14)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(52, 8, f"{label}:", border=0)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(128, 8, safe_val, border=0)

    if bill_info:
        pdf.ln(3)
        pdf.set_fill_color(244, 248, 246)
        pdf.rect(12, pdf.get_y(), 186, 44, "F")
        pdf.set_xy(15, pdf.get_y() + 3)
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.cell(180, 7, "PAYMENT & BILLING SUMMARY (USD)", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_x(15)
        pdf.cell(180, 7, f"Service : {bill_info['service']}", ln=True)
        pdf.set_x(15)
        pdf.cell(180, 7, f"Amount  : ${bill_info['subtotal']:,.2f}   |   Discount ({bill_info['discount_pct']}%): -${bill_info['discount']:,.2f}", ln=True)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_x(15)
        pdf.cell(180, 8, f"Total   : ${bill_info['final_total']:,.2f}  [{bill_info['status']}]", ln=True)

    pdf.ln(6)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "I", 8.5)
    pdf.set_text_color(95, 95, 95)
    pdf.multi_cell(182, 5, "CONFIDENTIAL CLINIC SLIP: Private HIPAA-protected patient record. Please arrive 10 minutes early.")
    return bytes(pdf.output())

# ---------------------------------------------------------
# 5. Single Master Email Dispatcher
# ---------------------------------------------------------
def dispatch_master_emails(subject: str, body_text: str, pdf_bytes: bytes, pdf_filename: str, shop_id: str, extra_to: str = "") -> str:
    sender = st.secrets.get("SMTP_EMAIL", "") if hasattr(st, "secrets") else ""
    password = st.secrets.get("SMTP_PASSWORD", "") if hasattr(st, "secrets") else ""
    master_receiver = st.secrets.get("MASTER_RECEIVER_EMAIL", sender) if hasattr(st, "secrets") else sender

    if not sender or not password:
        return "Saved privately (Add SMTP Secrets for live email alerts)."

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

    if not recipients:
        return "No recipient emails configured."

    try:
        with smtplib.SMTP_SSL("https://gmail.com", 465) as server:
            server.login(sender, password)
            for to_addr in recipients:
                msg = MIMEMultipart()
                msg["Subject"] = subject
                msg["From"] = sender
                msg["To"] = to_addr
                msg.attach(MIMEText(body_text, "plain", "utf-8"))
                if pdf_bytes:
                    part = MIMEApplication(pdf_bytes, _subtype="pdf")
                    part.add_header("Content-Disposition", "attachment", filename=pdf_filename)
                    msg.attach(part)
                server.send_message(msg)
        return f"Sent via Master Email to {len(recipients)} recipient(s)"
    except Exception as e:
        return f"Saved privately (Email error: {e})"
        # ---------------------------------------------------------
# 6. Clinic Specialties, Procedures & Strict Validation
# ---------------------------------------------------------
SKIP_KEYWORDS = {"skip", "none", "later", "direct", "consultation", "not sure"}

CLINIC_SPECIALTIES = [
    {"keywords": ["heart", "cardiac", "chest pain", "bypass", "angioplasty", "bp", "blood pressure"], "condition": "Cardiology & Heart Care", "department": "Cardiology Clinic", "doctor": "Dr. Michael Vance, MD"},
    {"keywords": ["knee", "hip", "bone", "fracture", "spine", "back pain", "joint", "arthritis", "ortho", "replacement"], "condition": "Orthopedics & Joint Care", "department": "Orthopedic & Sports Clinic", "doctor": "Dr. Jonathan Miller, MD"},
    {"keywords": ["surgery", "operation", "hernia", "appendix", "gallbladder", "piles", "laparoscopic", "laser", "lump", "biopsy"], "condition": "Minimally Invasive & Laser Surgery", "department": "Outpatient Surgery Suite", "doctor": "Dr. Sarah Jenkins, MD"},
    {"keywords": ["brain", "neuro", "migraine", "headache", "seizure", "nerve", "vertigo"], "condition": "Neurology & Headache Care", "department": "Neurology Clinic", "doctor": "Dr. David Chen, MD"},
    {"keywords": ["stomach", "gastro", "acid", "reflux", "ulcer", "liver", "endoscopy", "gallstone"], "condition": "Gastroenterology & Digestive Care", "department": "Digestive Wellness Clinic", "doctor": "Dr. Rachel Adams, MD"},
    {"keywords": ["kidney", "urology", "prostate", "urine", "kidney stone", "bladder"], "condition": "Urology & Stone Care", "department": "Urology Clinic", "doctor": "Dr. Robert Brooks, MD"},
    {"keywords": ["eye", "cataract", "lasik", "vision", "retina", "glaucoma"], "condition": "Vision, Cataract & LASIK Care", "department": "Eye & Vision Clinic", "doctor": "Dr. Emily Carter, MD"},
    {"keywords": ["ear", "nose", "throat", "ent", "sinus", "tonsil", "hearing"], "condition": "ENT & Sinus Care", "department": "ENT Clinic", "doctor": "Dr. William Foster, MD"},
    {"keywords": ["tooth", "teeth", "dental", "root canal", "implant", "wisdom", "jaw", "crown"], "condition": "Cosmetic Dentistry & Oral Surgery", "department": "Dental & Implant Studio", "doctor": "Dr. Sophia Martinez, DDS"},
    {"keywords": ["pregnancy", "obgyn", "gynecology", "pcos", "maternity", "fibroid", "ivf"], "condition": "Women's Health & Gynecology", "department": "Women's Wellness Clinic", "doctor": "Dr. Olivia Bennett, MD"},
    {"keywords": ["skin", "dermatology", "acne", "rash", "eczema", "plastic surgery", "cosmetic", "botox", "scar"], "condition": "Dermatology & Aesthetic Care", "department": "Skin & Aesthetic Clinic", "doctor": "Dr. Ethan Sterling, MD"},
    {"keywords": ["cancer", "oncology", "tumor", "chemo"], "condition": "Oncology Consultation", "department": "Oncology Care Clinic", "doctor": "Dr. Victoria Hayes, MD"},
    {"keywords": ["child", "pediatric", "baby", "kid", "vaccine"], "condition": "Pediatrics & Child Care", "department": "Pediatric Clinic", "doctor": "Dr. Hannah Wright, MD"},
    {"keywords": ["fever", "flu", "cold", "cough", "diabetes", "thyroid", "asthma", "pain", "checkup", "physical"], "condition": "Primary Care & Wellness Checkup", "department": "Private Primary Care", "doctor": "Dr. Benjamin Cole, MD"},
]

def is_skipped_issue(text: str) -> bool:
    return text.strip().lower() in SKIP_KEYWORDS

def analyze_and_fix_symptom(text: str):
    cleaned = text.strip().lower()
    if len(cleaned) < 3 or cleaned.isdigit() or not re.search(r"[a-zA-Z]{3,}", cleaned):
        return None
    for entry in CLINIC_SPECIALTIES:
        for kw in entry["keywords"]:
            if kw in cleaned:
                return {"issue": entry["condition"], "department": entry["department"], "doctor": entry["doctor"]}
    if len(re.findall(r"[a-zA-Z]", cleaned)) >= 4:
        return {"issue": text.strip().title(), "department": "Private General Consultation", "doctor": "Dr. Benjamin Cole, MD"}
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
    return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"

# ---------------------------------------------------------
# 7. Session & Direct URL Branch Support (?shop=1 to 1000)
# ---------------------------------------------------------
shop_ids = [f"Shop {i}" for i in range(1, TOTAL_SHOPS + 1)]
url_shop = st.query_params.get("shop", None)
default_shop = "Shop 1"
if url_shop and str(url_shop).isdigit():
    s_num = int(url_shop)
    if 1 <= s_num <= TOTAL_SHOPS:
        default_shop = f"Shop {s_num}"

def reset_patient_session(selected_shop_id: str):
    shop = shops_db[selected_shop_id]
    st.session_state.active_shop = selected_shop_id
    st.session_state.latest_pdf = None
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": (
                f"Welcome to **{shop['name']}** (`{selected_shop_id}` • {shop['city']}). 🌿\n\n"
                "Book your appointment 24x7 below. Please share your **symptom, treatment, or surgery/procedure** "
                "(or type **skip** for a general consultation):"
            ),
        }
    ]
    st.session_state.step = "ask_issue"
    st.session_state.patient_data = {
        "booking_id": f"CLN-{uuid.uuid4().hex[:6].upper()}",
        "shop_id": selected_shop_id,
        "shop_name": shop["name"],
        "issue": None,
        "department": "Private Primary Care",
        "doctor": "Dr. Benjamin Cole, MD",
        "name": None,
        "age_gender": None,
        "phone": None,
        "date": None,
        "time": None,
    }
    # ---------------------------------------------------------
# 8. Separate Routing: Manager Portal vs Clean Patient Portal
# ---------------------------------------------------------
portal_mode = str(st.query_params.get("portal", "")).strip().lower()

if portal_mode == "manager":
    st.markdown(
        """
        <div class="clinic-card">
            <div class="clinic-badge">Executive Control Center • 1,000 Clinics</div>
            <div class="clinic-title">🔐 Clinic Network Manager Portal</div>
            <div class="clinic-meta">Manage Clinics • Broadcast Emails • Billing & Discounts • Private Records</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    entered_key = st.text_input("Enter Super Admin Key or Clinic Branch PIN", type="password")
    is_super = entered_key == SUPER_ADMIN_KEY

    matched_branch_id = None
    if not is_super and entered_key:
        for s_id, s_info in shops_db.items():
            if str(s_info.get("shop_pin", "")) == entered_key.strip():
                matched_branch_id = s_id
                break

    if is_super or matched_branch_id:
        if is_super:
            st.success("Super Admin Access Granted — Full Control Over All 1,000 Clinics")
            manage_shop_id = st.selectbox("Select Clinic Branch (1–1000)", options=shop_ids, index=0)
        else:
            manage_shop_id = matched_branch_id
            st.success(f"Clinic Owner / Manager Access — {manage_shop_id}")

        target = shops_db[manage_shop_id]
        st.info(f"🔗 **24x7 Patient Link for {manage_shop_id}:** Add `?shop={target['shop_no']}` to your main website URL")

        tab1, tab2, tab3, tab4 = st.tabs([
            "🏥 Edit Clinic",
            "💳 Billing & Discount",
            "📧 Email Broadcast",
            "🔒 Private Records"
        ])

        with tab1:
            edit_name = st.text_input("Clinic Name", value=target["name"])
            edit_city = st.text_input("City, State", value=target["city"])
            edit_addr = st.text_input("Street Address", value=target["address"])
            edit_phone = st.text_input("Clinic Phone", value=target["phone"])
            edit_email = st.text_input("Clinic Notification Email", value=target.get("branch_email", ""))
            edit_timings = st.text_input("Operating Hours", value=target["timings"])
            edit_pin = st.text_input("Private Clinic PIN", value=str(target.get("shop_pin", "1001")))

            if st.button("💾 Save Clinic Changes Permanently", use_container_width=True):
                shops_db[manage_shop_id]["name"] = edit_name.strip()
                shops_db[manage_shop_id]["city"] = edit_city.strip()
                shops_db[manage_shop_id]["address"] = edit_addr.strip()
                shops_db[manage_shop_id]["phone"] = edit_phone.strip()
                shops_db[manage_shop_id]["branch_email"] = edit_email.strip()
                shops_db[manage_shop_id]["timings"] = edit_timings.strip()
                shops_db[manage_shop_id]["shop_pin"] = edit_pin.strip()
                save_json_file(SHOPS_FILE, shops_db)
                st.success(f"✅ {manage_shop_id} saved permanently!")

        with tab2:
            shop_bookings = [b for b in bookings_db if b.get("shop_id") == manage_shop_id]
            if shop_bookings:
                booking_labels = [f"{b['booking_id']} - {b['name']} ({b['phone']})" for b in shop_bookings]
                chosen_label = st.selectbox("Select Patient Appointment", options=booking_labels)
                chosen_booking = shop_bookings[booking_labels.index(chosen_label)]

                service_desc = st.text_input("Treatment / Surgery / Service", value=chosen_booking.get("issue") or "Consultation")
                gross_amt = st.number_input("Gross Bill Amount ($ USD)", min_value=0.0, value=150.0, step=10.0)
                discount_pct = st.number_input("Discount (%)", min_value=0.0, max_value=100.0, value=10.0, step=5.0)
                pay_status = st.selectbox("Payment Status", options=["PAID IN FULL", "PARTIAL PAID", "PENDING"])
                patient_email_opt = st.text_input("Patient Email (Optional - Send Receipt PDF)", placeholder="patient@gmail.com")

                discount_val = round((gross_amt * discount_pct) / 100.0, 2)
                net_payable = round(gross_amt - discount_val, 2)
                st.markdown(f"**Discount:** `-${discount_val:,.2f}`  |  **Net Payable:** `${net_payable:,.2f}`")

                if st.button("💳 Generate Bill, Save & Send Email", use_container_width=True):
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
                    st.session_state.manager_bill_name = f"Receipt_{bill_record['bill_id']}.pdf"

                    mail_res = dispatch_master_emails(
                        subject=f"Clinic Receipt [{bill_record['bill_id']}] - {chosen_booking['name']} (${net_payable:,.2f})",
                        body_text=(
                            f"PRIVATE CLINIC RECEIPT\n"
                            f"Clinic: {chosen_booking['shop_name']} ({manage_shop_id})\n"
                            f"Patient: {chosen_booking['name']} | +1 {chosen_booking['phone']}\n"
                            f"Service: {service_desc}\n"
                            f"Subtotal: ${gross_amt:,.2f} | Discount: -${discount_val:,.2f}\n"
                            f"Net Total: ${net_payable:,.2f} [{pay_status}]\n"
                        ),
                        pdf_bytes=bill_pdf,
                        pdf_filename=f"Receipt_{bill_record['bill_id']}.pdf",
                        shop_id=manage_shop_id,
                        extra_to=patient_email_opt,
                    )
                    st.success(f"Bill Saved! {mail_res}")

                if st.session_state.get("manager_bill_pdf"):
                    st.download_button(
                        label="⬇️ Download Billing PDF Receipt",
                        data=st.session_state.manager_bill_pdf,
                        file_name=st.session_state.manager_bill_name,
                        mime="application/pdf",
                        use_container_width=True,
                    )
            else:
                st.info("No patient appointments in this clinic yet.")

        with tab3:
            new_notif_email = st.text_input("Add Recipient Email Address", placeholder="doctor@usaclinic.com")
            email_scope = st.selectbox("Receive Alerts For", options=["ALL", manage_shop_id] if is_super else [manage_shop_id])
            if st.button("➕ Add & Save Email", use_container_width=True):
                if "@" in new_notif_email and "." in new_notif_email:
                    extra_emails_db.append({"email": new_notif_email.strip(), "scope": email_scope})
                    save_json_file(EMAIL_LIST_FILE, extra_emails_db)
                    st.success(f"Saved {new_notif_email.strip()} ({email_scope})")
                    st.rerun()
                else:
                    st.error("Please enter a valid email address.")

            if extra_emails_db:
                st.markdown("**Saved Emails:**")
                for item_e in extra_emails_db[-10:]:
                    st.text(f"• {item_e['email']}  [{item_e['scope']}]")

        with tab4:
            shop_bookings = [b for b in bookings_db if b.get("shop_id") == manage_shop_id]
            shop_bills = [bl for bl in bills_db if bl.get("shop_id") == manage_shop_id]
            st.write(f"**Appointments ({manage_shop_id}):** {len(shop_bookings)}  |  **Bills:** {len(shop_bills)}")
            for b in reversed(shop_bookings[-20:]):
                st.markdown(
                    f"- **{b['name']}** (`{b['booking_id']}`) • +1 {b['phone']} • "
                    f"{b['issue'] or 'Consultation'} • {b['date']} ({b['time']})"
                )
    elif entered_key:
        st.error("Access Denied: Invalid Super Admin Key or Branch PIN")
        else:
    if url_shop and str(url_shop).isdigit() and 1 <= int(url_shop) <= TOTAL_SHOPS:
        selected_shop_id = f"Shop {int(url_shop)}"
    else:
        with st.sidebar:
            st.markdown("### 🌿 Select Clinic Branch")
            current_idx = shop_ids.index(st.session_state.get("active_shop", default_shop))
            selected_shop_id = st.selectbox("Clinic Suite (1–1000)", options=shop_ids, index=current_idx)
            if st.button("✨ New Appointment", use_container_width=True):
                reset_patient_session(selected_shop_id)
                st.rerun()

    if "chat_history" not in st.session_state or st.session_state.get("active_shop") != selected_shop_id:
        reset_patient_session(selected_shop_id)

    current_shop = shops_db[selected_shop_id]

    st.markdown(
        f"""
        <div class="clinic-card">
            <div class="clinic-badge">24x7 Online Appointment • {selected_shop_id}</div>
            <div class="clinic-title">{current_shop['name']}</div>
            <div class="clinic-meta">📍 {current_shop['address']}  •  🕒 {current_shop['timings']}  •  ☎️ {current_shop['phone']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for msg in st.session_state.chat_history:
        avatar = "🌿" if msg["role"] == "assistant" else "🧑"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    if st.session_state.step == "completed" and st.session_state.get("latest_pdf"):
        st.download_button(
            label="📄 Download Private Appointment Slip (PDF)",
            data=st.session_state.latest_pdf,
            file_name=f"Slip_{st.session_state.patient_data['booking_id']}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    user_reply = st.chat_input("Type your concern, surgery/procedure, or answer...")

    if user_reply and user_reply.strip():
        clean_reply = user_reply.strip()
        st.session_state.chat_history.append({"role": "user", "content": clean_reply})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(clean_reply)

        step = st.session_state.step
        data = st.session_state.patient_data
        bot_reply = ""

        if step == "ask_issue":
            if is_skipped_issue(clean_reply):
                data["issue"] = None
                st.session_state.step = "ask_name"
                bot_reply = "No problem at all. May I have the **Patient's Full Name**?"
            else:
                matched = analyze_and_fix_symptom(clean_reply)
                if not matched:
                    bot_reply = (
                        "❌ Please enter a valid **symptom, condition, or surgery/procedure** "
                        "(e.g., *skin care, dental implant, hernia surgery, knee pain, checkup*) or type **skip**:"
                    )
                else:
                    data["issue"] = matched["issue"]
                    data["department"] = matched["department"]
                    data["doctor"] = matched["doctor"]
                    st.session_state.step = "ask_name"
                    bot_reply = (
                        f"Noted: **{data['issue']}** ({data['department']} • {data['doctor']}).\n\n"
                        "May I have the **Patient's Full Name**?"
                    )

        elif step == "ask_name":
            if not validate_strict_name(clean_reply):
                bot_reply = "❌ Please enter a valid **Full Name** using letters only (e.g., *Sophia Miller*):"
            else:
                data["name"] = clean_reply.title()
                st.session_state.step = "ask_age_gender"
                bot_reply = f"Thank you, **{data['name']}**. Please enter **Age & Gender** (e.g., *32 Female*):"

        elif step == "ask_age_gender":
            if len(clean_reply) < 3 or not re.search(r"\d", clean_reply):
                bot_reply = "❌ Please enter both **Age and Gender** (e.g., *35 Male*):"
            else:
                data["age_gender"] = clean_reply.title()
                st.session_state.step = "ask_phone"
                bot_reply = "Please enter your **exact 10-digit US mobile number** (e.g., `2125550147`):"

        elif step == "ask_phone":
            formatted_phone = validate_strict_10_digit_phone(clean_reply)
            if not formatted_phone:
                digits_count = len(re.sub(r"\D", "", clean_reply))
                bot_reply = (
                    f"❌ **Invalid Phone ({digits_count} digits).** Please enter **strictly 10 digits** only (e.g., `2125550147`):"
                )
            else:
                data["phone"] = formatted_phone
                st.session_state.step = "ask_date"
                bot_reply = f"✅ Number verified (**+1 {data['phone']}**). Which **Date** works best for your visit?"

        elif step == "ask_date":
            if len(clean_reply) < 3:
                bot_reply = "❌ Please enter a valid **Date** (e.g., *Tomorrow* or *Dec 24*):"
            else:
                data["date"] = clean_reply
                st.session_state.step = "ask_time"
                bot_reply = (
                    "Choose a preferred **Time Slot**:\n\n"
                    "- **Morning:** 09:00 AM – 12:00 PM\n"
                    "- **Afternoon:** 01:00 PM – 04:00 PM\n"
                    "- **Evening:** 04:30 PM – 07:00 PM"
                )

        elif step == "ask_time":
            data["time"] = clean_reply
            data["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            st.session_state.step = "completed"

            bookings_db.append(dict(data))
            save_json_file(BOOKINGS_FILE, bookings_db)

            pdf_bytes = create_official_pdf(data)
            st.session_state.latest_pdf = pdf_bytes

            issue_text = data["issue"] if data["issue"] else "Private Consultation"
            mail_status = dispatch_master_emails(
                subject=f"New Clinic Booking [{data['shop_id']}] - {data['name']} ({data['booking_id']})",
                body_text=(
                    f"PRIVATE CLINIC APPOINTMENT\n"
                    f"Clinic: {data['shop_name']} ({data['shop_id']})\n"
                    f"Slip ID: {data['booking_id']}\n"
                    f"Patient: {data['name']} ({data['age_gender']})\n"
                    f"US Phone: +1 {data['phone']}\n"
                    f"Care: {issue_text} ({data['doctor']})\n"
                    f"Date & Time: {data['date']} at {data['time']}\n"
                ),
                pdf_bytes=pdf_bytes,
                pdf_filename=f"Slip_{data['booking_id']}.pdf",
                shop_id=data["shop_id"],
            )

            bot_reply = (
                f"✅ **Appointment Confirmed — {data['shop_name']} (`{data['shop_id']}`)**\n\n"
                f"- **Slip ID:** `{data['booking_id']}`\n"
                f"- **Patient:** {data['name']} ({data['age_gender']})\n"
                f"- **US Phone:** +1 {data['phone']}\n"
                f"- **Care / Procedure:** {issue_text}\n"
                f"- **Consultant:** {data['doctor']}\n"
                f"- **Date & Time:** {data['date']} at {data['time']}\n"
                f"- **Alert Status:** {mail_status}\n\n"
                "⬇️ Download your **Private Appointment Slip (PDF)** below and visit the clinic at your scheduled time, "
                "or type **new** for another booking."
            )

        elif step == "completed":
            if clean_reply.lower() in {"new", "restart", "reset", "book again"}:
                reset_patient_session(selected_shop_id)
                st.rerun()
            else:
                bot_reply = "Your appointment is confirmed! ✅ Download your PDF slip below or type **new**."

        st.session_state.chat_history.append({"role": "assistant", "content": bot_reply})
        with st.chat_message("assistant", avatar="🌿"):
            st.markdown(bot_reply)
        st.rerun()
