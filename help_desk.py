import streamlit as st

# 100% AIR-GAPPED KNOWLEDGE BASE (NO ACCESS TO CLINIC OR PATIENT DATA)
VERIFIED_FEATURE_GUIDES = {
    "schedule": {
        "title": "Operating Hours, US Time Zone & Emergency Hold",
        "keywords": ["schedule", "time", "timezone", "zone", "hour", "hours", "emergency", "hold", "vip", "slot", "open", "close", "est", "pst", "cst", "mst"],
        "answer": (
            "1. Open **Clinic Schedule & Emergency Hold** in your Manager Portal.\n"
            "2. Select your **Operating Hours** (`8-Hour`, `12-Hour`, `16-Hour`, or `24-Hour`).\n"
            "3. Choose your **US Time Zone** (`Eastern`, `Central`, `Mountain`, or `Pacific`) so slots match your exact local clock.\n"
            "4. Set an **Emergency / VIP Hold** hour to block 1 priority slot daily, then click **Save Schedule, Hold & Time Zone**."
        ),
    },
    "missed_call": {
        "title": "AI Missed-Call 5-Second Text-Back",
        "keywords": ["missed", "call", "sms", "text", "twilio", "phone", "forward", "auto", "reply"],
        "answer": (
            "1. Turn ON **Enable Instant Missed-Call SMS Auto-Reply** in your portal.\n"
            "2. Enter your clinic's **Twilio / Forward Number** and customize your SMS template (keep `{booking_link}` inside).\n"
            "3. Set conditional call forwarding (*When Busy / Unanswered*) on your clinic phone to your Twilio number — missed callers receive a booking SMS in 5 seconds."
        ),
    },
    "reviews": {
        "title": "4.9★ Google Review Booster + Negative Shield",
        "keywords": ["review", "reviews", "google", "rating", "star", "stars", "shield", "negative", "complaint", "feedback"],
        "answer": (
            "1. Paste your official Google Business review link (`https://g.page`) into **Official Google Review Page URL** and click **Save Review Link**.\n"
            "2. Share your Smart Rating Link (`?review=1&clinic=...`) with patients after visits.\n"
            "3. **4★ & 5★** patients go straight to your public Google page; **1★–3★** complaints stay locked inside your **Private Negative Feedback Shield**."
        ),
    },
    "treatment_closer": {
        "title": "AI Treatment Plan Follow-Up Closer ($2,000+ Leads)",
        "keywords": ["treatment", "plan", "follow", "followup", "implant", "implants", "veneer", "veneers", "laser", "quote", "closer", "stripe", "payment"],
        "answer": (
            "1. Enter the patient's name, email/phone, treatment (`Implants`, `Veneers`, `Laser`), quote value, and your Stripe/payment link under **AI Treatment Plan Follow-Up Closer**.\n"
            "2. After 3 days, the system flags the lead as **DUE NOW (3+ Days)**.\n"
            "3. Click **Send Follow-Up + Pay Link** to dispatch an instant follow-up with your booking/payment link."
        ),
    },
    "billing": {
        "title": "Billing, PDF Passes & Patient Reminders",
        "keywords": ["bill", "billing", "invoice", "pdf", "pass", "token", "reminder", "email", "discount"],
        "answer": (
            "1. Every booked patient automatically receives an official **VIP PDF Pass**.\n"
            "2. Use the portal's billing and reminder controls to generate invoices or send 1-click appointment reminders to upcoming patients."
        ),
    },
}

def render_airgapped_help_desk():
    st.markdown("---")
    st.markdown("### ✦ 24/7 Clinic OS Setup & Feature Assistant (Verified Knowledge Only)")
    st.caption("Ask how to configure any feature below. Strictly isolated from clinic & patient records.")
    _q = st.text_input(
        "Ask a setup question (e.g., 'How do I set Emergency Hold?' or 'How does Review Shield work?')",
        placeholder="Type your question here...",
        key="airgapped_help_q",
    )
    if _q.strip():
        _ql = _q.strip().lower()
        _matched = []
        for _item in VERIFIED_FEATURE_GUIDES.values():
            if any(_kw in _ql for _kw in _item["keywords"]):
                _matched.append(_item)
        if _matched:
            for _m in _matched:
                st.info(f"**✦ {_m['title']}**\n\n{_m['answer']}")
        else:
            st.warning(
                "✦ This assistant only answers verified **Clinic OS Feature & Setup** questions "
                "(Schedules & Time Zones, Missed-Call Text-Back, 4.9★ Review Shield, Treatment Plan Closer, and Billing)."
            )
