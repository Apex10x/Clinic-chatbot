from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st

_TZ_LOOKUP = {
    "US Eastern (New York / Miami)": "America/New_York",
    "US Central (Texas / Chicago)": "America/Chicago",
    "US Mountain (Denver / Phoenix)": "America/Denver",
    "US Pacific (California / LA)": "America/Los_Angeles",
}

def build_morning_briefing_text(shop_id: str, shop_data: dict, bookings_list: list) -> str:
    clinic_name = shop_data.get("name", f"Clinic #{shop_id}")
    tz_label = shop_data.get("clinic_tz", "US Eastern (New York / Miami)")
    iana_tz = _TZ_LOOKUP.get(tz_label, "America/New_York")
    us_now = datetime.now(ZoneInfo(iana_tz))
    today_iso = us_now.strftime("%Y-%m-%d")
    today_pretty = us_now.strftime("%A, %b %d, %Y")

    todays_appts = [
        b for b in bookings_list
        if str(b.get("shop_id", b.get("clinic_id", ""))) == str(shop_id)
        and str(b.get("date", "")).strip() in ("Today", today_iso, us_now.strftime("%b %d, %Y"))
    ]

    vip_keywords = ("implant", "veneer", "laser", "botox", "filler", "full", "smile", "vip", "consult")
    vip_list = []
    booked_hours = set()
    appt_lines = []

    for b in sorted(todays_appts, key=lambda x: str(x.get("time", ""))):
        pt_name = str(b.get("patient_name", b.get("name", "Patient")))
        tm_str = str(b.get("time", "Scheduled"))
        sym_str = str(b.get("symptom", "Consultation"))
        is_vip = any(k in sym_str.lower() for k in vip_keywords)
        tag = " [VIP / HIGH-TICKET]" if is_vip else ""
        if is_vip:
            vip_list.append(f"{pt_name} ({tm_str} — {sym_str})")
        appt_lines.append(f"• {tm_str}: {pt_name} — {sym_str}{tag}")
        for h in range(0, 24):
            lbl_12 = f"{(h % 12 or 12):02d}:00 {'AM' if h < 12 else 'PM'}"
            if lbl_12.lstrip("0") in tm_str.lstrip("0"):
                booked_hours.add(h)

    sched_mode = shop_data.get("schedule_mode", "12-Hour (09:00 AM - 09:00 PM)")
    if "8-Hour" in sched_mode:
        op_range = range(9, 17)
    elif "16-Hour" in sched_mode:
        op_range = range(7, 23)
    elif "24-Hour" in sched_mode:
        op_range = range(0, 24)
    else:
        op_range = range(9, 21)

    hold_hr = str(shop_data.get("emergency_hold_hr", "None")).strip()
    break_slots = []
    for h in op_range:
        slot_lbl = f"{(h % 12 or 12):02d}:00 {'AM' if h < 12 else 'PM'}"
        if hold_hr != "None" and slot_lbl.lstrip("0") == hold_hr.lstrip("0"):
            continue
        if h not in booked_hours:
            break_slots.append(slot_lbl)

    break_summary = ", ".join(break_slots[:6]) if break_slots else "None (All regular hours booked)"
    vip_summary = "; ".join(vip_list) if vip_list else "None flagged yet"
    schedule_block = "\n".join(appt_lines) if appt_lines else "• No appointments scheduled yet for today."

    if hold_hr and hold_hr != "None":
        emergency_block = (
            f"3. RESERVED EMERGENCY / VIP HOLD SLOT: {hold_hr} (Locked Daily)\n"
            f"   ↳ Reserved For: Family, friends, direct VIP walk-ins, urgent cases, or extra personal/clinic work. "
            f"You can modify or release this slot anytime in your Doctor Manager Portal."
        )
    else:
        emergency_block = (
            "3. RESERVED EMERGENCY / VIP HOLD SLOT: Not Set\n"
            "   ↳ Tip: You can lock a daily private slot in your Doctor Manager Portal anytime for family, friends, direct VIP patients, or extra work."
        )

    return (
        f"✦ GOOD MORNING DR. — {clinic_name.upper()} BRIEFING ({today_pretty})\n\n"
        f"1. TOTAL APPOINTMENTS TODAY: {len(todays_appts)}\n"
        f"{schedule_block}\n\n"
        f"2. VIP / HIGH-TICKET PATIENTS: {vip_summary}\n\n"
        f"{emergency_block}\n\n"
        f"4. OPEN / BREAK HOURS TODAY: {break_summary}\n\n"
        f"— Powered by Luxury Clinic OS (8:00 AM Auto-Briefing)"
    )

def render_morning_briefing_panel(
    shop_id: str,
    shop_data: dict,
    bookings_list: list,
    save_shop_fn=None,
    all_shops_dict=None,
    email_fn=None,
    sms_fn=None,
):
    st.markdown("---")
    st.markdown("### ✦ AI Daily 8:00 AM Doctor Morning Briefing (1-Minute VIP Summary)")

    tz_label = shop_data.get("clinic_tz", "US Eastern (New York / Miami)")
    iana_tz = _TZ_LOOKUP.get(tz_label, "America/New_York")
    us_now = datetime.now(ZoneInfo(iana_tz))
    today_iso = us_now.strftime("%Y-%m-%d")

    b1, b2, b3 = st.columns([1.1, 1.2, 1.2])
    with b1:
        auto_8am = st.toggle(
            "Auto-Send at 8:00 AM Local Time",
            value=bool(shop_data.get("auto_8am_briefing", True)),
            key=f"mb_tog_{shop_id}",
        )
    with b2:
        doc_phone = st.text_input(
            "Doctor Mobile (SMS)",
            value=str(shop_data.get("doctor_briefing_phone", "")),
            placeholder="+13055550199",
            key=f"mb_ph_{shop_id}",
        )
    with b3:
        doc_email = st.text_input(
            "Doctor Email",
            value=str(shop_data.get("doctor_briefing_email", shop_data.get("email", ""))),
            placeholder="doctor@clinic.com",
            key=f"mb_em_{shop_id}",
        )

    if (
        auto_8am != bool(shop_data.get("auto_8am_briefing", True))
        or doc_phone.strip() != str(shop_data.get("doctor_briefing_phone", ""))
        or doc_email.strip() != str(shop_data.get("doctor_briefing_email", shop_data.get("email", "")))
    ):
        shop_data["auto_8am_briefing"] = bool(auto_8am)
        shop_data["doctor_briefing_phone"] = doc_phone.strip()
        shop_data["doctor_briefing_email"] = doc_email.strip()
        if save_shop_fn and all_shops_dict is not None:
            save_shop_fn(all_shops_dict)

    briefing_msg = build_morning_briefing_text(shop_id, shop_data, bookings_list)

    if auto_8am and us_now.hour >= 8 and shop_data.get("last_briefing_date") != today_iso:
        if doc_email.strip() and email_fn:
            try:
                email_fn(doc_email.strip(), f"8:00 AM VIP Briefing — {shop_data.get('name', 'Clinic')}", briefing_msg)
            except Exception:
                pass
        if doc_phone.strip().startswith("+") and sms_fn:
            try:
                sms_fn(doc_phone.strip(), shop_id, briefing_msg)
            except Exception:
                pass
        shop_data["last_briefing_date"] = today_iso
        if save_shop_fn and all_shops_dict is not None:
            save_shop_fn(all_shops_dict)

    with st.expander("✦ Preview Today's 8:00 AM Doctor Briefing", expanded=False):
        st.code(briefing_msg, language=None)
        import json
        import streamlit.components.v1 as components
        _safe_js_txt = json.dumps(briefing_msg.replace("✦", "").replace("↳", ""))
        components.html(
            f"""
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:6px;">
              <button onclick='
                window.speechSynthesis.cancel();
                const u = new SpeechSynthesisUtterance({_safe_js_txt});
                u.lang = "en-US";
                u.rate = 0.96;
                u.pitch = 1.08;
                const vs = window.speechSynthesis.getVoices();
                const fv = vs.find(v => v.lang.includes("en") && /female|samantha|ava|zira|jenny|aria|victoria|karen/i.test(v.name));
                if (fv) u.voice = fv;
                window.speechSynthesis.speak(u);
              ' style="background:linear-gradient(135deg,#d4af37,#b58e22);color:#0c0d10;border:none;padding:8px 14px;border-radius:8px;font-weight:700;cursor:pointer;">
                ✦ Female Concierge Voice
              </button>
              <button onclick='
                window.speechSynthesis.cancel();
                const u = new SpeechSynthesisUtterance({_safe_js_txt});
                u.lang = "en-US";
                u.rate = 0.95;
                u.pitch = 0.90;
                const vs = window.speechSynthesis.getVoices();
                const mv = vs.find(v => v.lang.includes("en") && /male|alex|daniel|david|guy|mark|tom|aaron/i.test(v.name) && !/female/i.test(v.name));
                if (mv) u.voice = mv;
                window.speechSynthesis.speak(u);
              ' style="background:linear-gradient(135deg,#1e222b,#2c3240);color:#f3d27a;border:1px solid rgba(212,175,55,0.5);padding:8px 14px;border-radius:8px;font-weight:700;cursor:pointer;">
                ✦ Male Executive Voice
              </button>
              <button onclick='window.speechSynthesis.cancel();'
                style="background:#14161c;color:#e5e5e5;border:1px solid #444;padding:8px 12px;border-radius:8px;cursor:pointer;">
                ⏹ Stop
              </button>
            </div>
            """,
            height=52,
        )
        
        
        
        
    if st.button("✦  Send 1-Minute Morning Briefing to Doctor Now", key=f"mb_send_{shop_id}", use_container_width=True):
        sent_channels = []
        if doc_email.strip() and email_fn:
            try:
                email_fn(doc_email.strip(), f"VIP Morning Briefing — {shop_data.get('name', 'Clinic')}", briefing_msg)
                sent_channels.append(f"Email ({doc_email.strip()})")
            except Exception:
                pass
        if doc_phone.strip().startswith("+") and sms_fn:
            try:
                sms_fn(doc_phone.strip(), shop_id, briefing_msg)
                sent_channels.append(f"SMS ({doc_phone.strip()})")
            except Exception:
                pass
        if sent_channels:
            st.success(f"✦ 1-Minute Morning Briefing dispatched via {' & '.join(sent_channels)}!")
        else:
            st.info("✦ Briefing generated above! Add Doctor Mobile (+1...) or Email to dispatch directly to phone.")
          
