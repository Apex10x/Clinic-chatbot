import streamlit as st

def render_privacy_first_sales_portal(payment_link: str = "https://wise.com"):
    st.markdown(
        """
        <div style="background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%);border:1.5px solid #FFFFFF;border-radius:18px;padding:24px;color:#FFFFFF;box-shadow:0 12px 32px rgba(15,23,42,0.16);margin-bottom:18px;">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <span style="color:#E2C07D;font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;">AI CLINIC OS • PRIVATE ENTERPRISE ONBOARDING</span>
                <span style="background:#064E3B;color:#6EE7B7;border:1px solid #10B981;font-size:10.5px;font-weight:700;padding:4px 12px;border-radius:999px;">PRIVACY-FIRST & HIPAA READY</span>
            </div>
            <div style="font-family:'Playfair Display',Georgia,serif;font-size:26px;font-weight:600;line-height:1.25;">24/7 Omnichannel Voice Receptionist, Chat Sync & Smart Emergency Vault</div>
            <p style="color:#CBD5E1;font-size:14px;margin-top:10px;line-height:1.55;">Built exclusively for high-ticket US & UK Cosmetic Dentistry, Implant, Plastic Surgery & Aesthetic MedSpa practices. Zero audio recording retention, single-tenant US cloud isolation, and strict TCPA consent guardrails.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.info("**Privacy-First Architecture**\n\nSingle-tenant US-East cloud isolation with zero third-party audio storage and minimum-PHI SMS rules.")
    with c2:
        st.info("**Sub-500ms Voice & Chat**\n\nNatural interruption handling, instant calendar sync, VIP PDF passes, and automated apology callbacks.")
    with c3:
        st.info("**Zero-Call Onboarding**\n\nAsk any technical or compliance question below, then reserve your private clinic build slot.")

    st.markdown("---")
    st.markdown("### Ask Our Clinic Deployment Concierge")
    st.caption("Get instant answers on HIPAA compliance, EHR/Calendar sync, or custom clinic setup — no phone call required.")

    if "sales_bot_msgs" not in st.session_state:
        st.session_state.sales_bot_msgs = [
            {
                "role": "assistant",
                "content": "Welcome to **AI Clinic OS**. Ask me anything about our **Privacy-First HIPAA architecture**, **24/7 Voice & Emergency Engine**, or how to reserve your clinic's **Priority Pre-Registration Slot**.",
            }
        ]

    for msg in st.session_state.sales_bot_msgs:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    user_q = st.chat_input("Ask a question (e.g., How does HIPAA privacy work? How fast is setup?)...")
    if user_q:
        st.session_state.sales_bot_msgs.append({"role": "user", "content": user_q})
        q_low = user_q.lower()
        if any(w in q_low for w in ["price", "cost", "monthly", "fee", "rate", "how much", "plan"]):
            ans = (
                "Our **Enterprise Retainer** is customized privately based on your clinic's specialty, locations, and call volume — "
                "and is shared directly with you via private message after onboarding.\n\n"
                "To lock in your dedicated single-tenant build and custom voice/chat setup right now, you only need our **$499 Priority Pre-Registration Fee** below (which is credited toward your deployment)."
            )
        elif any(w in q_low for w in ["hipaa", "privacy", "security", "data", "record", "tcpa", "safe"]):
            ans = (
                "We operate on a strict **Privacy-First Architecture**:\n"
                "- **Single-Tenant US Cloud Isolation:** Dedicated GCP US-East environment covered under HIPAA BAA + Twilio Healthcare BAA.\n"
                "- **Zero Audio Retention:** Live call audio is processed in RAM (<500ms) and never written to disk.\n"
                "- **TCPA & Minimum-PHI Guardrails:** Automated SMS/calls require logged consent, honor instant `STOP` opt-outs, and never transmit medical diagnoses over SMS."
            )
        elif any(w in q_low for w in ["setup", "time", "fast", "install", "ehr", "calendar", "how long"]):
            ans = (
                "Once your **$499 Priority Pre-Registration** is confirmed, our engineering team provisions your dedicated US-East instance, "
                "connects your +1 clinic line, syncs your working hours & emergency vault, and delivers your live system within **24 to 48 hours** — with zero disruption to your front desk."
            )
        else:
            ans = (
                "Great question. **AI Clinic OS** handles 24/7 inbound voice calls (<500ms latency), website/WhatsApp chat booking, "
                "doctor voice-controlled emergency blocking with automatic patient apology & rescheduling, and VIP PDF passes.\n\n"
                "Would you like to reserve your private clinic build slot with our **$499 Priority Pre-Registration** below?"
            )
        st.session_state.sales_bot_msgs.append({"role": "assistant", "content": ans})
        st.rerun()

    st.markdown("---")
    st.markdown(
        """
        <div style="background:linear-gradient(135deg,#FCFBF8 0%,#F7F4EC 100%);border:1.5px solid #0F172A;border-radius:16px;padding:20px 22px;margin-top:12px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="color:#0F172A;font-size:11px;font-weight:700;letter-spacing:1.4px;text-transform:uppercase;">PRIORITY DEPLOYMENT RESERVATION</span>
                <span style="background:#0F172A;color:#F8DF8B;font-size:11px;font-weight:700;padding:4px 12px;border-radius:999px;">CONFIDENTIAL ENTERPRISE TIER</span>
            </div>
            <div style="color:#0F172A;font-size:22px;font-weight:700;margin-top:6px;">$499 Priority Pre-Registration Fee</div>
            <div style="color:#475569;font-size:13px;margin-top:4px;">Reserves your single-tenant US cloud slot, custom clinic voice/chat branding, and 24–48 hr deployment. Custom monthly retainer is shared privately via message.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.link_button("Reserve My Clinic Slot — Pay $499 Pre-Registration", payment_link, use_container_width=True)
  
