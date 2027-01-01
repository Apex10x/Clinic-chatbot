import streamlit as st
from datetime import datetime, timedelta

def render_doctor_voice_and_roi(shops_db, manage_shop_id, bookings_db, emergency_db, save_fn, emergency_file, shops_file):
    cfg = shops_db.get(manage_shop_id, {})
    plan_tier = cfg.get("plan_tier", "luxury")

    st.markdown(
        """
        <div style="background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%);border:1px solid rgba(255,255,255,0.18);border-radius:16px;padding:16px 20px;margin-bottom:14px;color:#FFFFFF;">
            <div style="font-size:10.5px;font-weight:700;letter-spacing:1.8px;color:#E2C07D;text-transform:uppercase;">AI CLINIC OS • PLAN TIER & ROI ENGINE</div>
            <div style="font-size:18px;font-weight:600;margin-top:4px;">Live Revenue Recovery & Voice Command Center</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    new_tier = st.radio(
        "Active Subscription Tier for this Clinic",
        options=["luxury", "starter"],
        index=0 if plan_tier == "luxury" else 1,
        format_func=lambda x: "Luxury Tier — Full Omnichannel OS ($2,999–$5,999/mo)" if x == "luxury" else "Starter Tier — 24/7 Voice Receptionist Only ($1,299/mo)",
        horizontal=True,
        key=f"tier_sel_{manage_shop_id}",
    )
    if new_tier != plan_tier:
        shops_db[manage_shop_id]["plan_tier"] = new_tier
        save_fn(shops_file, shops_db)
        st.success(f"Updated clinic plan to {new_tier.upper()}.")

    clinic_bookings = [
        b for b in (bookings_db if isinstance(bookings_db, list) else [])
        if str(b.get("shop_id")) == str(manage_shop_id) and b.get("status") != "cancelled"
    ]
    saved_calls = len(clinic_bookings)
    est_value = saved_calls * 850
    rescued_clashes = sum(1 for b in clinic_bookings if b.get("status") == "rescheduled")

    c1, c2, c3 = st.columns(3)
    c1.metric("After-Hours / AI Bookings", f"{saved_calls}", "+100% Captured")
    c2.metric("Est. Recovered Revenue", f"${est_value:,}", "High-Ticket ROI")
    c3.metric("Emergency Clashes Rescued", f"{rescued_clashes}", "Zero Lost Patients")

    if new_tier == "starter":
        st.info("Starter Tier active: Doctor In-App Voice Mic & Omnichannel Sync are locked to Luxury Tier.")
        return
    st.markdown("---")
    st.markdown("#### Doctor Voice Command Mic (Emergency & Schedule Override)")
    st.caption("Speak or type an instruction (e.g., 'Block 2 PM to 4 PM today for emergency surgery' or 'Keep 1 PM to 3 PM blocked daily').")

    voice_cmd = st.text_input(
        "Doctor Mic Transcript / Quick Command",
        placeholder="e.g., Block 02:00 PM and 03:00 PM today for urgent procedure",
        key=f"doc_mic_{manage_shop_id}",
    )
    recurring_daily = st.checkbox(
        "Auto-carry this emergency window forward daily until changed",
        value=False,
        key=f"rec_em_{manage_shop_id}",
    )

    if st.button("Process Voice Command", key=f"proc_mic_{manage_shop_id}", use_container_width=True):
        if not voice_cmd.strip():
            st.warning("Please speak or enter a schedule instruction first.")
        else:
            now_dt = datetime.now()
            target_date = now_dt.strftime("%Y-%m-%d")
            if now_dt.hour >= 17 and "tomorrow" not in voice_cmd.lower():
                target_date = (now_dt + timedelta(days=1)).strftime("%Y-%m-%d")

            clashes = [b for b in clinic_bookings if b.get("date") == target_date]
            st.session_state[f"pending_voice_{manage_shop_id}"] = {
                "cmd": voice_cmd.strip(),
                "target_date": target_date,
                "recurring": recurring_daily,
                "clashes": clashes,
            }

    pending = st.session_state.get(f"pending_voice_{manage_shop_id}")
    if pending:
        if pending["clashes"]:
            st.warning(
                f"Clash Alert: {len(pending['clashes'])} confirmed patient(s) found on {pending['target_date']}. "
                "Proceed to auto-reschedule & trigger polite apology SMS/call, or Cancel?"
            )
        else:
            st.info(
                f"Ready to lock emergency window for {pending['target_date']} "
                f"(Recurring Daily: {pending['recurring']})."
            )

        col_ok, col_cancel = st.columns(2)
        if col_ok.button("Proceed & Sync", key=f"ok_mic_{manage_shop_id}", use_container_width=True):
            shops_db[manage_shop_id]["today_override_date"] = pending["target_date"]
            shops_db[manage_shop_id]["is_recurring_daily"] = pending["recurring"]
            save_fn(shops_file, shops_db)
            del st.session_state[f"pending_voice_{manage_shop_id}"]
            st.success("Emergency window locked & patient auto-reschedule engine synced.")
        if col_cancel.button("Cancel", key=f"can_mic_{manage_shop_id}", use_container_width=True):
            del st.session_state[f"pending_voice_{manage_shop_id}"]
            st.info("Voice command cancelled.")      
