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
    page_title="Elite USA Multi-Specialty Medical & Surgery Network (1000 Clinics)",
    page_icon="🏥",
    layout="centered",
)

SHOPS_FILE = "usa_clinics_1000.json"
BOOKINGS_FILE = "usa_private_bookings.json"
BILLS_FILE = "usa_billing_ledger.json"
EMAIL_LIST_FILE = "usa_notification_emails.json"
SUPER_ADMIN_KEY = "ravIyzx09N"
TOTAL_SHOPS = 1000

# Top Elite Premium UI Styling
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #0b132b 0%, #1c2541 100%);
        color: #f8fafc;
    }
    .elite-banner {
        background: linear-gradient(90deg, #1e3a8a 0%, #0f172a 100%);
        border: 1px solid #d4af37;
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 18px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    }
    .elite-title {
        color: #facc15;
        font-size: 1.55rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: 0.4px;
    }
    .elite-sub {
        color: #cbd5e1;
        font-size: 0.92rem;
        margin-top: 4px;
    }
    .stChatMessage {
        background-color: rgba(30, 41, 59, 0.78) !important;
        border: 1px solid rgba(212, 175, 55, 0.25);
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# ---------------------------------------------------------
# 2. Persistent JSON Storage (Saves Everything Permanently)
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
        "New York, NY", "Los Angeles, CA", "Chicago, IL", "Houston, TX",
        "Phoenix, AZ", "Miami, FL", "Dallas, TX", "Seattle, WA",
        "Boston, MA", "Atlanta, GA"
    ]
    shops = {}
    for i in range(1, TOTAL_SHOPS + 1):
        shop_id = f"Shop {i}"
        city_label = us_cities[(i - 1) % len(us_cities)]
        shops[shop_id] = {
            "shop_no": i,
            "name": f"American Elite Medical & Surgery Center - Branch #{i}",
            "city": city_label,
            "address": f"{100 + i} Madison Medical Plaza, {city_label}",
            "phone": "(800) 555-0199",
            "branch_email": "",
            "timings": "08:00 AM - 08:00 PM EST",
            "shop_pin": f"{1000 + i}",
        }
    save_json_file(SHOPS_FILE, shops)
    return shops


shops_db = init_1000_shops()
bookings_db = load_json_file(BOOKINGS_FILE, [])
bills_db = load_json_file(BILLS_FILE, [])
extra_emails_db = load_json_file(EMAIL_LIST_FILE, [])
# ---------------------------------------------------------
# 3. Official USA PDF Slip & Invoice Generator
# ---------------------------------------------------------
def create_official_pdf(record: dict, bill_info: dict = None) -> bytes:
    pdf = FPDF()
    pdf.add_page()

    # Elite Navy & Gold Header
    pdf.set_fill_color(11, 19, 43)
    pdf.rect(10, 10, 190, 32, "F")
    pdf.set_draw_color(212, 175, 55)
    pdf.set_line_width(0.8)
    pdf.rect(10, 10, 190, 32, "D")

    pdf.set_text_color(250, 204, 21)
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_xy(10, 14)
    safe_clinic = record["shop_name"].encode("latin-1", "replace").decode("latin-1")
    pdf.cell(190, 8, safe_clinic, align="C", ln=True)

    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "", 9.5)
    doc_type = "OFFICIAL BILLING INVOICE & PAYMENT RECEIPT" if bill_info else "OFFICIAL APPOINTMENT & SURGERY SLIP"
    pdf.cell(190, 6, f"{record['shop_id']} | {doc_type}", align="C", ln=True)
    pdf.cell(190, 5, "HIPAA-Compliant Private Patient Record | United States", align="C", ln=True)

    # Meta Line
    pdf.set_text_color(20, 20, 20)
    pdf.set_xy(12, 47)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(95, 7, f"Record ID: {record['booking_id']}")
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(90, 7, f"Issued: {datetime.now().strftime('%m/%d/%Y %I:%M %p')}", align="R", ln=True)

    pdf.line(10, 55, 200, 55)
    pdf.ln(4)

    details = [
        ("Clinic Branch", f"{record['shop_name']} ({record['shop_id']})"),
        ("Patient Full Name", record["name"]),
        ("Age & Gender", record["age_gender"]),
        ("US Mobile Number", f"+1 {record['phone']}"),
        ("Condition / Surgery", record["issue"] or "Direct Physician Consultation"),
        ("Specialty Dept.", record["department"]),
        ("Attending Specialist", record["doctor"]),
        ("Scheduled Date", record["date"]),
        ("Preferred Time Slot", record["time"]),
    ]

    for label, val in details:
        safe_val = str(val).encode("latin-1", "replace").decode("latin-1")
        pdf.set_x(14)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(55, 8, f"{label}:", border=0)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(125, 8, safe_val, border=0)

    # Billing Section if Payment/Discount Added by Manager
    if bill_info:
        pdf.ln(3)
        pdf.set_fill_color(241, 245, 249)
        pdf.rect(12, pdf.get_y(), 186, 46, "F")
        pdf.set_xy(15, pdf.get_y() + 3)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(180, 7, "BILLING & PAYMENT SUMMARY (USD)", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_x(15)
        pdf.cell(180, 7, f"Service / Procedure : {bill_info['service']}", ln=True)
        pdf.set_x(15)
        pdf.cell(180, 7, f"Gross Amount        : ${bill_info['subtotal']:,.2f}", ln=True)
        pdf.set_x(15)
        pdf.cell(180, 7, f"Manager Discount    : -${bill_info['discount']:,.2f} ({bill_info['discount_pct']}%)", ln=True)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_x(15)
        pdf.cell(180, 8, f"Net Payable / Paid  : ${bill_info['final_total']:,.2f} [{bill_info['status']}]", ln=True)

    pdf.ln(6)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    pdf.set_x(14)
    pdf.set_font("Helvetica", "I", 8.5)
    pdf.set_text_color(85, 85, 85)
    pdf.multi_cell(
        182,
        5,
        "CONFIDENTIAL MEDICAL NOTICE: This document contains private patient information protected under "
        "US healthcare privacy standards. Please arrive 15 minutes prior to your appointment with valid ID.",
    )
    return bytes(pdf.output())
    # ---------------------------------------------------------
# 4. Single Master Email Dispatcher (Fixed SMTP Server)
# ---------------------------------------------------------
def dispatch_master_emails(subject: str, body_text: str, pdf_bytes: bytes, pdf_filename: str, shop_id: str, extra_to: str = "") -> str:
    sender = st.secrets.get("PROBUSINESS1SAVETIME10X@GMAIL.COM", "") if hasattr(st, "secrets") else ""
    password = st.secrets.get("qgrm gswa ihxz ifwn", "") if hasattr(st, "secrets") else ""
    master_receiver = st.secrets.get("PROBUSINESS1SAVETIME10X@GMAIL.COM", sender) if hasattr(st, "secrets") else sender

    if not sender or not password:
        return "Saved locally (Configure SMTP_EMAIL & SMTP_PASSWORD in Secrets for live email)."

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

        return f"Sent via Master Gmail to {len(recipients)} recipient(s)"
    except Exception as e:
        return f"Saved locally (Email error: {e})"
        # ---------------------------------------------------------
# 5. USA Disease, Surgery & Specialist Routing + Strict Validation
# ---------------------------------------------------------
SKIP_KEYWORDS = {"skip", "none", "later", "direct", "consultation", "not sure"}

USA_MEDICAL_DB = [
    {
        "keywords": ["heart", "cardiac", "chest pain", "bypass", "angioplasty", "stent", "bp", "blood pressure", "pacemaker"],
        "condition": "Cardiology & Cardiothoracic Surgery",
        "department": "Department of Cardiology & Heart Surgery",
        "doctor": "Dr. Michael Vance, MD, FACC (Chief Cardiothoracic Surgeon)",
    },
    {
        "keywords": ["knee", "hip", "bone", "fracture", "spine", "back pain", "joint", "arthritis", "ortho", "acl", "replacement"],
        "condition": "Orthopedic & Robotic Joint Replacement Surgery",
        "department": "Orthopedics & Spine Surgery Institute",
        "doctor": "Dr. Jonathan Miller, MD (Board-Certified Orthopedic Surgeon)",
    },
    {
        "keywords": ["surgery", "operation", "hernia", "appendix", "gallbladder", "piles", "hemorrhoid", "laparoscopic", "robotic", "laser", "lump", "biopsy"],
        "condition": "General, Robotic & Minimally Invasive Surgery",
        "department": "Department of General & Robotic Surgery",
        "doctor": "Dr. Sarah Jenkins, MD, FACS (Chief General Surgeon)",
    },
    {
        "keywords": ["brain", "neuro", "migraine", "headache", "seizure", "stroke", "nerve", "paralysis", "vertigo", "tumor"],
        "condition": "Neurology & Neurosurgery Consultation",
        "department": "Neuroscience & Neurosurgery Center",
        "doctor": "Dr. David Chen, MD, PhD (Senior Neurosurgeon)",
    },
    {
        "keywords": ["stomach", "gastro", "acid", "reflux", "ulcer", "liver", "colonoscopy", "endoscopy", "ibd", "gallstone"],
        "condition": "Gastroenterology & Hepatobiliary Care",
        "department": "Digestive Health & Gastroenterology",
        "doctor": "Dr. Rachel Adams, MD (Gastroenterologist)",
    },
    {
        "keywords": ["kidney", "urology", "prostate", "urine", "kidney stone", "bladder", "dialysis"],
        "condition": "Urology & Laser Kidney Stone Surgery",
        "department": "Urology & Pelvic Surgery",
        "doctor": "Dr. Robert Brooks, MD (Urologic Surgeon)",
    },
    {
        "keywords": ["eye", "cataract", "lasik", "vision", "retina", "glaucoma", "ophthalmology"],
        "condition": "Ophthalmology, Cataract & LASIK Microsurgery",
        "department": "Advanced Vision & Eye Surgery Center",
        "doctor": "Dr. Emily Carter, MD (Ophthalmic Surgeon)",
    },
    {
        "keywords": ["ear", "nose", "throat", "ent", "sinus", "tonsil", "hearing", "sleep apnea"],
        "condition": "Otolaryngology (ENT) & Head-Neck Surgery",
        "department": "ENT & Sinus Surgery Center",
        "doctor": "Dr. William Foster, MD (ENT Surgeon)",
    },
    {
        "keywords": ["tooth", "teeth", "dental", "root canal", "implant", "wisdom", "jaw", "oral surgery", "crown"],
        "condition": "Dental & Oral Maxillofacial Surgery",
        "department": "Dental Implant & Oral Surgery",
        "doctor": "Dr. Sophia Martinez, DDS, MD (Oral Surgeon)",
    },
    {
        "keywords": ["pregnancy", "obgyn", "gynecology", "pcos", "maternity", "c-section", "hysterectomy", "fibroid", "ivf"],
        "condition": "OB/GYN, Maternity & Laparoscopic Pelvic Surgery",
        "department": "Women's Health & OB/GYN Surgery",
        "doctor": "Dr. Olivia Bennett, MD, FACOG (OB/GYN Surgeon)",
    },
    {
        "keywords": ["skin", "dermatology", "acne", "rash", "eczema", "plastic surgery", "cosmetic", "botox", "burn", "scar", "melanoma"],
        "condition": "Dermatology, Reconstructive & Plastic Surgery",
        "department": "Dermatology & Plastic Surgery Center",
        "doctor": "Dr. Ethan Sterling, MD (Plastic & Reconstructive Surgeon)",
    },
    {
        "keywords": ["cancer", "oncology", "chemo", "radiation", "mastectomy", "lymphoma"],
        "condition": "Surgical & Medical Oncology Evaluation",
        "department": "Comprehensive Cancer & Oncology Institute",
        "doctor": "Dr. Victoria Hayes, MD (Surgical Oncologist)",
    },
    {
        "keywords": ["child", "pediatric", "baby", "infant", "kid", "vaccine", "newborn"],
        "condition": "Pediatrics & Adolescent Medicine",
        "department": "Children's Health & Pediatrics",
        "doctor": "Dr. Hannah Wright, MD, FAAP (Senior Pediatrician)",
    },
    {
        "keywords": ["fever", "flu", "cold", "cough", "diabetes", "thyroid", "asthma", "pain", "checkup", "physical", "urgent"],
        "condition": "Primary Care & Internal Medicine Consultation",
        "department": "Internal Medicine & Urgent Care",
        "doctor": "Dr. Benjamin Cole, MD (Internal Medicine)",
    },
]


def is_skipped_issue(text: str) -> bool:
    return text.strip().lower() in SKIP_KEYWORDS


def analyze_and_fix_symptom(text: str):
    cleaned = text.strip().lower()
    if len(cleaned) < 3 or cleaned.isdigit() or not re.search(r"[a-zA-Z]{3,}", cleaned):
        return None

    for entry in USA_MEDICAL_DB:
        for kw in entry["keywords"]:
            if kw in cleaned:
                return {
                    "issue": entry["condition"],
                    "department": entry["department"],
                    "doctor": entry["doctor"],
                }

    # Allow valid descriptive medical terms with at least 4 letters
    if len(re.findall(r"[a-zA-Z]", cleaned)) >= 4:
        return {
            "issue": text.strip().title(),
            "department": "General Medicine & Multi-Specialty Evaluation",
            "doctor": "Dr. Benjamin Cole, MD (Chief Medical Officer)",
        }
    return None


def validate_strict_name(name: str) -> bool:
    cleaned = name.strip()
    # Must be at least 3 chars, letters/spaces/hyphens only, no digits
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z\s\.\-']{2,49}", cleaned))


def validate_strict_10_digit_phone(phone: str):
    cleaned = phone.strip()
    # Reject immediately if any alphabet or invalid symbol is entered
    if re.search(r"[A-Za-z]", cleaned):
        return None
    digits = re.sub(r"\D", "", cleaned)
    # Strictly must be EXACTLY 10 digits (not 9, not 11)
    if len(digits) != 10:
        return None
    return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    # ---------------------------------------------------------
# 6. Session Initialization & URL Branch Routing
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
                f"Welcome to **{shop['name']}** (`{selected_shop_id}` • {shop['city']})! 🏥\n\n"
                "We offer **24/7 Specialist Consultations, Diagnostics, and Advanced Surgeries** "
                "with strict HIPAA-grade privacy.\n\n"
                "👉 Please describe your **disease, symptom, or surgery you want to schedule** "
                "(or type **skip** for a general physician consultation):"
            ),
        }
    ]
    st.session_state.step = "ask_issue"
    st.session_state.patient_data = {
        "booking_id": f"USA-{uuid.uuid4().hex[:6].upper()}",
        "shop_id": selected_shop_id,
        "shop_name": shop["name"],
        "issue": None,
        "department": "Internal Medicine & Urgent Care",
        "doctor": "Dr. Benjamin Cole, MD",
        "name": None,
        "age_gender": None,
        "phone": None,
        "date": None,
        "time": None,
    }
    # ---------------------------------------------------------
# 7. Sidebar: Shop Selector & Manager Portal (Part A: Edit & Save)
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### 🇺🇸 USA Clinic Network (1–1000)")
    current_idx = shop_ids.index(st.session_state.get("active_shop", default_shop))

    selected_shop_id = st.selectbox(
        "Select Clinic Branch",
        options=shop_ids,
        index=current_idx,
    )

    if "chat_history" not in st.session_state or st.session_state.get("active_shop") != selected_shop_id:
        reset_patient_session(selected_shop_id)

    current_shop = shops_db[selected_shop_id]
    st.info(
        f"**{current_shop['name']}**\n\n"
        f"📍 **Location:** {current_shop['address']}\n\n"
        f"🕒 **Hours:** {current_shop['timings']}\n\n"
        f"☎️ **Desk:** {current_shop['phone']}"
    )

    if st.button("🔄 New Patient Appointment", use_container_width=True):
        reset_patient_session(selected_shop_id)
        st.rerun()

    st.divider()

    # Elite Manager Portal
    with st.expander("🔐 Elite Manager Portal (Edit, Email & Billing)", expanded=False):
        entered_key = st.text_input("Enter Shop PIN or Super Admin Key", type="password")

        is_super = entered_key == SUPER_ADMIN_KEY
        is_branch_mgr = entered_key == str(current_shop.get("shop_pin", ""))

        if is_super or is_branch_mgr:
            manage_shop_id = selected_shop_id
            if is_super:
                st.success("Super Admin Mode: Full Access to All 1,000 Shops")
                manage_shop_id = st.selectbox("Select Shop to Manage", options=shop_ids, index=current_idx, key="mgr_shop_box")
            else:
                st.success(f"Branch Manager Mode: {selected_shop_id}")

            target = shops_db[manage_shop_id]
            st.markdown("#### 1️⃣ Edit & Save Clinic Details")
            edit_name = st.text_input("Clinic / Hospital Name", value=target["name"])
            edit_city = st.text_input("City, State", value=target["city"])
            edit_addr = st.text_input("Street Address", value=target["address"])
            edit_phone = st.text_input("Clinic Phone", value=target["phone"])
            edit_email = st.text_input("Branch Notification Email", value=target.get("branch_email", ""))
            edit_timings = st.text_input("Operating Hours", value=target["timings"])
            edit_pin = st.text_input("Branch Private PIN", value=str(target.get("shop_pin", "1001")))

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
                st.rerun()
                # ---------------------------------------------------------
            # 8. Manager Portal (Part B: Add Emails, Billing, Discount & Send)
            # ---------------------------------------------------------
            st.divider()
            st.markdown("#### 2️⃣ Add Emails for Master Broadcast")
            new_notif_email = st.text_input("Add Recipient Email Address", placeholder="doctor@usaclinic.com")
            email_scope = st.selectbox("Receive Alerts For", options=["ALL", manage_shop_id])
            if st.button("➕ Add & Save Email", use_container_width=True):
                if "@" in new_notif_email and "." in new_notif_email:
                    extra_emails_db.append({"email": new_notif_email.strip(), "scope": email_scope})
                    save_json_file(EMAIL_LIST_FILE, extra_emails_db)
                    st.success(f"Added {new_notif_email.strip()} ({email_scope})")
                    st.rerun()
                else:
                    st.error("Please enter a valid email address.")

            if extra_emails_db:
                st.caption(f"Saved Broadcast Emails: {len(extra_emails_db)}")
                for idx_e, item_e in enumerate(extra_emails_db[-5:]):
                    st.text(f"• {item_e['email']} [{item_e['scope']}]")

            st.divider()
            st.markdown("#### 3️⃣ Bill Payment, Discount & Send Slip")
            shop_bookings = [b for b in bookings_db if b.get("shop_id") == manage_shop_id]

            if shop_bookings:
                booking_labels = [f"{b['booking_id']} - {b['name']} ({b['phone']})" for b in shop_bookings]
                chosen_label = st.selectbox("Select Patient Booking", options=booking_labels)
                chosen_booking = shop_bookings[booking_labels.index(chosen_label)]

                service_desc = st.text_input(
                    "Treatment / Surgery / Consultation Item",
                    value=chosen_booking.get("issue") or "Specialist Consultation",
                )
                gross_amt = st.number_input("Gross Bill Amount ($ USD)", min_value=0.0, value=250.0, step=10.0)
                discount_pct = st.number_input("Discount (%)", min_value=0.0, max_value=100.0, value=10.0, step=5.0)
                pay_status = st.selectbox("Payment Status", options=["PAID IN FULL", "PARTIAL PAID", "PENDING INVOICE"])
                patient_email_opt = st.text_input("Patient Email (Optional - to send PDF)", placeholder="patient@gmail.com")

                discount_val = round((gross_amt * discount_pct) / 100.0, 2)
                net_payable = round(gross_amt - discount_val, 2)
                st.write(f"**Discount:** -${discount_val:,.2f} | **Final Total:** `${net_payable:,.2f}`")

                if st.button("💳 Generate Bill Slip, Save & Send Email", use_container_width=True):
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
                    st.session_state.manager_bill_name = f"Invoice_{bill_record['bill_id']}.pdf"

                    # Send to Master Emails + Patient Email if entered
                    if patient_email_opt and "@" in patient_email_opt:
                        extra_emails_db.append({"email": patient_email_opt.strip(), "scope": manage_shop_id})

                    mail_res = dispatch_master_emails(
                        subject=f"Payment Receipt [{bill_record['bill_id']}] - {chosen_booking['name']} (${net_payable:,.2f})",
                        body_text=(
                            f"OFFICIAL BILLING & PAYMENT RECEIPT\n"
                            f"Clinic: {chosen_booking['shop_name']} ({manage_shop_id})\n"
                            f"Patient: {chosen_booking['name']} | Phone: +1 {chosen_booking['phone']}\n"
                            f"Service: {service_desc}\n"
                            f"Gross Amount: ${gross_amt:,.2f}\n"
                            f"Discount ({discount_pct}%): -${discount_val:,.2f}\n"
                            f"Net Amount: ${net_payable:,.2f} ({pay_status})\n"
                        ),
                        pdf_bytes=bill_pdf,
                        pdf_filename=f"Invoice_{bill_record['bill_id']}.pdf",
                        shop_id=manage_shop_id,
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
                st.info("No bookings in this branch yet to bill.")

            st.divider()
            st.markdown(f"#### 4️⃣ Saved Branch Records ({len(shop_bookings)})")
            for b in shop_bookings[-10:]:
                st.caption(f"• {b['name']} | +1 {b['phone']} | {b['issue'] or 'Direct'} | {b['date']}")

        elif entered_key:
            st.error("Invalid PIN or Super Admin Key")
            # ---------------------------------------------------------
# 9. Main Elite Header & Strict Patient Intake Flow
# ---------------------------------------------------------
st.markdown(
    f"""
    <div class="elite-banner">
        <div class="elite-title">🏥 {current_shop['name']}</div>
        <div class="elite-sub">
            Branch ID: <b>{selected_shop_id}</b> • {current_shop['city']} • HIPAA-Private Portal • All Diseases & Surgeries
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

for msg in st.session_state.chat_history:
    avatar = "🩺" if msg["role"] == "assistant" else "🧑"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

if st.session_state.step == "completed" and st.session_state.get("latest_pdf"):
    st.download_button(
        label="📄 Download Official Appointment Slip (PDF)",
        data=st.session_state.latest_pdf,
        file_name=f"Slip_{st.session_state.patient_data['booking_id']}.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

user_reply = st.chat_input("Enter your disease, surgery, or response here...")

if user_reply and user_reply.strip():
    clean_reply = user_reply.strip()
    st.session_state.chat_history.append({"role": "user", "content": clean_reply})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(clean_reply)

    step = st.session_state.step
    data = st.session_state.patient_data
    bot_reply = ""

    # STEP 1: Strict Disease / Surgery Check
    if step == "ask_issue":
        if is_skipped_issue(clean_reply):
            data["issue"] = None
            st.session_state.step = "ask_name"
            bot_reply = (
                "No problem, our physician will evaluate your health issue during your visit.\n\n"
                "Please enter the **Patient's Full Name** (letters only):"
            )
        else:
            matched = analyze_and_fix_symptom(clean_reply)
            if not matched:
                bot_reply = (
                    "❌ **Invalid Health Issue / Procedure.** Please enter a valid symptom, disease, or surgery "
                    "(e.g., *chest pain, knee replacement, hernia surgery, cataract, dental implant*) or type **skip**:"
                )
            else:
                data["issue"] = matched["issue"]
                data["department"] = matched["department"]
                data["doctor"] = matched["doctor"]
                st.session_state.step = "ask_name"
                bot_reply = (
                    f"Understood. We have mapped your case to **{data['issue']}**.\n"
                    f"- **Department:** {data['department']}\n"
                    f"- **Specialist:** {data['doctor']}\n\n"
                    "Please enter the **Patient's Full Name** (letters only):"
                )

    # STEP 2: Strict Full Name Validation (Loops until valid)
    elif step == "ask_name":
        if not validate_strict_name(clean_reply):
            bot_reply = (
                "❌ **Invalid Name.** Numbers or symbols are not allowed, and the name must be at least 3 letters.\n\n"
                "Please enter a valid **Full Name** (e.g., *Johnathan Doe*):"
            )
        else:
            data["name"] = clean_reply.title()
            st.session_state.step = "ask_age_gender"
            bot_reply = (
                f"Thank you, **{data['name']}**.\n\n"
                "Please enter the patient's **Age and Gender** (e.g., *38 Male* or *29 Female*):"
            )

    # STEP 3: Age & Gender Validation
    elif step == "ask_age_gender":
        if len(clean_reply) < 3 or not re.search(r"\d", clean_reply):
            bot_reply = "❌ Please include both **Age (number) and Gender** (e.g., *42 Male* or *31 Female*):"
        else:
            data["age_gender"] = clean_reply.title()
            st.session_state.step = "ask_phone"
            bot_reply = (
                "Please enter your **exact 10-digit US Mobile Number** (digits only, e.g., `2125550147`):\n"
                "⚠️ *Entering fewer or more than 10 digits will show an error.*"
            )

    # STEP 4: Strict 10-Digit Phone Validation (Rejects <10 or >10 digits)
    elif step == "ask_phone":
        formatted_phone = validate_strict_10_digit_phone(clean_reply)
        if not formatted_phone:
            digits_count = len(re.sub(r"\D", "", clean_reply))
            bot_reply = (
                f"❌ **Invalid Phone Number ({digits_count} digits detected).** "
                "You must enter **strictly 10 digits**—no more, no less (e.g., `2125550147`).\n\n"
                "Please re-enter your **10-digit US phone number**:"
            )
        else:
            data["phone"] = formatted_phone
            st.session_state.step = "ask_date"
            bot_reply = (
                f"✅ Verified US Number: **+1 {data['phone']}**\n\n"
                "Which **Date** would you like to book? (e.g., *Tomorrow*, *Dec 24, 2026*, or *12/24/2026*):"
            )
            # STEP 5: Ask Date
    elif step == "ask_date":
        if len(clean_reply) < 3:
            bot_reply = "❌ Please enter a valid **appointment date**:"
        else:
            data["date"] = clean_reply
            st.session_state.step = "ask_time"
            bot_reply = (
                "Select your preferred **US Time Slot**:\n\n"
                "- **Morning Session:** 08:30 AM – 12:00 PM\n"
                "- **Afternoon Surgery/OPD:** 01:00 PM – 04:30 PM\n"
                "- **Evening Session:** 05:00 PM – 08:00 PM"
            )

    # STEP 6: Finalize, Save Permanently, Generate PDF & Dispatch Master Email
    elif step == "ask_time":
        data["time"] = clean_reply
        data["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.step = "completed"

        # Save permanently to disk
        bookings_db.append(dict(data))
        save_json_file(BOOKINGS_FILE, bookings_db)

        # Generate Official PDF Slip
        pdf_bytes = create_official_pdf(data)
        st.session_state.latest_pdf = pdf_bytes

        # Send via Single Master Gmail to all configured recipients
        issue_text = data["issue"] if data["issue"] else "Direct Physician Consultation"
        email_subject = f"New US Clinic Booking [{data['shop_id']}] - {data['name']} ({data['booking_id']})"
        email_body = (
            f"NEW APPOINTMENT CONFIRMATION\n"
            f"==========================================\n"
            f"Branch      : {data['shop_name']} ({data['shop_id']})\n"
            f"Booking ID  : {data['booking_id']}\n"
            f"Patient     : {data['name']} ({data['age_gender']})\n"
            f"US Phone    : +1 {data['phone']}\n"
            f"Condition   : {issue_text}\n"
            f"Department  : {data['department']}\n"
            f"Specialist  : {data['doctor']}\n"
            f"Date & Time : {data['date']} at {data['time']}\n"
            f"==========================================\n"
            f"Official Appointment PDF Slip attached.\n"
        )
        mail_status = dispatch_master_emails(
            subject=email_subject,
            body_text=email_body,
            pdf_bytes=pdf_bytes,
            pdf_filename=f"Slip_{data['booking_id']}.pdf",
            shop_id=data["shop_id"],
        )

        bot_reply = (
            f"✅ **Appointment Confirmed at {data['shop_name']} (`{data['shop_id']}`)**\n\n"
            f"- **Booking ID:** `{data['booking_id']}`\n"
            f"- **Patient:** {data['name']} ({data['age_gender']})\n"
            f"- **US Phone:** +1 {data['phone']}\n"
            f"- **Condition / Surgery:** {issue_text}\n"
            f"- **Department:** {data['department']}\n"
            f"- **Specialist:** {data['doctor']}\n"
            f"- **Date & Time:** {data['date']} at {data['time']}\n"
            f"- **Notification Status:** {mail_status}\n\n"
            "⬇️ Click **Download Official Appointment Slip (PDF)** below, or type **new** to book another patient."
        )

    # STEP 7: Post-Booking
    elif step == "completed":
        if clean_reply.lower() in {"new", "restart", "reset", "book again"}:
            reset_patient_session(selected_shop_id)
            st.rerun()
        else:
            bot_reply = "Your appointment is already confirmed! ✅ Download your PDF slip below or type **new**."

    st.session_state.chat_history.append({"role": "assistant", "content": bot_reply})
    with st.chat_message("assistant", avatar="🩺"):
        st.markdown(bot_reply)
    st.rerun()
