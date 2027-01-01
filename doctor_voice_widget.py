import json
import streamlit as st
import streamlit.components.v1 as components
from security_shield import (
    hash_secret,
    is_clinic_locked,
    reset_clinic_lock_by_boss,
)
from voice_engine import (
    build_time_aware_greeting,
    process_doctor_assistant_query,
    get_us_local_clock_and_calendar,
)

def render_boss_manager_security_panel(shops_db, save_fn, shops_file):
    """Super-Admin Manager Portal ('Hello Boss!'): Issue separate clinic codes & instant 24h unlock."""
    boss_greet = build_time_aware_greeting("boss", "Asia/Kolkata", "hi")
    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%);border:1.5px solid #E2C07D;border-radius:16px;padding:18px 20px;margin-bottom:14px;color:#FFFFFF;">
            <div style="font-size:10.5px;font-weight:700;letter-spacing:1.8px;color:#E2C07D;text-transform:uppercase;">SUPER-ADMIN COMMAND VAULT • BOSS OVERRIDE</div>
            <div style="font-size:16px;font-weight:600;margin-top:6px;line-height:1.45;">{boss_greet}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not isinstance(shops_db, dict) or not shops_db:
        st.info("No clinics registered yet.")
        return

    sel_cid = st.selectbox(
        "Select Clinic / Shop to Manage Security Code & Lockout",
        options=list(shops_db.keys()),
        format_func=lambda k: f"{shops_db[k].get('name', k)} (ID: {k})",
        key="boss_sel_clinic",
    )
    locked, rem_str = is_clinic_locked(sel_cid)
    if locked:
        st.error(f"LOCKED (24h Hard Lockout Active — Remaining: {rem_str})")
        if st.button("Instant Boss Unlock (Remove 24h Lock Now)", key=f"boss_unlock_{sel_cid}", use_container_width=True):
            reset_clinic_lock_by_boss(sel_cid)
            st.success("Clinic unlocked immediately! Doctor portal & assistant restored.")
            st.rerun()
    else:
        st.success("Status: Active & Secure (0 Active Lockouts)")

    new_code = st.text_input(
        "Set / Update Separate Manager Assistant Code for this Clinic (Different from Portal PIN)",
        type="password",
        placeholder="Enter new secret assistant code (e.g., ATLAS-901)",
        key=f"boss_set_code_{sel_cid}",
    )
    if st.button("Save Encrypted Clinic Assistant Code", key=f"boss_save_code_{sel_cid}", use_container_width=True):
        if len(new_code.strip()) < 4:
            st.warning("Code must be at least 4 characters.")
        else:
            shops_db[sel_cid]["assistant_code_hash"] = hash_secret(new_code.strip())
            save_fn(shops_file, shops_db)
            st.success(f"Encrypted assistant access code saved exclusively for {shops_db[sel_cid].get('name', sel_cid)}.")
def _inject_google_assistant_gol_button(clinic_name: str, initial_prompt_en: str, initial_prompt_hi: str):
    """Renders floating Google-Assistant style circular side button that asks for code & speaks in EN/HI."""
    html_code = f"""
    <style>
      .g-asst-fab {{
        position: fixed;
        right: 20px;
        bottom: 88px;
        width: 58px;
        height: 58px;
        border-radius: 50%;
        background: radial-gradient(circle at 30% 30%, #1E293B, #0F172A);
        border: 2px solid #E2C07D;
        box-shadow: 0 10px 26px rgba(15,23,42,0.42);
        color: #FFFFFF;
        font-size: 24px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        z-index: 999999;
      }}
      .g-asst-box {{
        display: none;
        position: fixed;
        right: 20px;
        bottom: 156px;
        width: 310px;
        background: #0F172A;
        color: #F8FAFC;
        border: 1.5px solid #E2C07D;
        border-radius: 18px;
        padding: 15px;
        box-shadow: 0 18px 42px rgba(0,0,0,0.48);
        z-index: 999999;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      }}
      .g-chip {{
        background: #1E293B;
        color: #E2C07D;
        border: 1px solid rgba(226,192,125,0.45);
        border-radius: 999px;
        padding: 5px 11px;
        font-size: 11px;
        cursor: pointer;
        margin: 4px 4px 0 0;
        display: inline-block;
      }}
    </style>
    <div id="gAsstBox" class="g-asst-box">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:10.5px;font-weight:700;letter-spacing:1.4px;color:#E2C07D;">{clinic_name.upper()} • EXECUTIVE AI</span>
        <span onclick="toggleGAsst()" style="cursor:pointer;color:#94A3B8;font-size:14px;">✕</span>
      </div>
      <div id="gAsstText" style="font-size:12.5px;color:#E2E8F0;margin-top:8px;line-height:1.45;">
        Tap below to hear greeting & speak your Manager Access Code.
      </div>
      <div style="margin-top:8px;">
        <span class="g-chip" onclick="speakGreeting('en')">🎙️ Ask Code (EN)</span>
        <span class="g-chip" onclick="speakGreeting('hi')">🎙️ कोड पूछें (हिंदी)</span>
        <span class="g-chip" onclick="listenCodeVoice()">🗣️ Speak Live</span>
      </div>
    </div>
    <button class="g-asst-fab" onclick="toggleGAsst()" title="Executive Voice Assistant">🎙️</button>
    <script>
      const msgEn = {json.dumps(initial_prompt_en)};
      const msgHi = {json.dumps(initial_prompt_hi)};

      function pickLeaderVoice(langPrefix) {{
        const voices = window.speechSynthesis.getVoices();
        return voices.find(v => v.lang.startsWith(langPrefix) && v.name.includes('Google'))
            || voices.find(v => v.lang.startsWith(langPrefix))
            || null;
      }}

      function sayOutLoud(text, lang) {{
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(text);
        u.lang = lang;
        const best = pickLeaderVoice(lang.slice(0, 2));
        if (best) u.voice = best;
        u.rate = 0.96;
        u.pitch = 1.0;
        window.speechSynthesis.speak(u);
      }}

      function toggleGAsst() {{
        const box = document.getElementById('gAsstBox');
        const opening = (box.style.display !== 'block');
        box.style.display = opening ? 'block' : 'none';
        if (opening) speakGreeting('en');
      }}

      function speakGreeting(mode) {{
        const el = document.getElementById('gAsstText');
        if (mode === 'hi') {{
          el.innerText = msgHi;
          sayOutLoud(msgHi, 'hi-IN');
        }} else {{
          el.innerText = msgEn;
          sayOutLoud(msgEn, 'en-US');
        }}
      }}

      function listenCodeVoice() {{
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        const el = document.getElementById('gAsstText');
        if (!SR) {{
          el.innerText = "Use the secure code box in Doctor Portal to unlock.";
          return;
        }}
        const rec = new SR();
        rec.lang = 'en-US';
        el.innerText = "Listening for your Manager Access Code...";
        rec.onresult = function(e) {{
          const heard = e.results[0][0].transcript;
          const tease = "Nice try! Enter your exact Manager Code in the vault box below so I can verify securely without exposing it in voice logs.";
          el.innerHTML = "<b>Heard:</b> " + heard + "<br>" + tease;
          sayOutLoud(tease, 'en-US');
        }};
        rec.start();
      }}
    </script>
    """
    components.html(html_code, height=0)

def render_doctor_voice_and_roi(shops_db, manage_shop_id, bookings_db, emergency_db, save_fn, emergency_file, shops_file):
    cfg = shops_db.get(manage_shop_id, {})
    clinic_name = cfg.get("name", "Private Clinic")
    tz_name = cfg.get("timezone", "America/New_York")

    # 1. Check 24-Hour (1-Day) Hard Lockout FIRST
    locked, rem_str = is_clinic_locked(manage_shop_id)
    if locked:
        st.error(
            f"SECURITY LOCKOUT ACTIVE (24-Hour Hard Lock): Too many wrong attempts. "
            f"Portal & Assistant are locked for **{rem_str}**. Contact Super-Admin Manager Portal for instant unlock."
        )
        return

    clk = get_us_local_clock_and_calendar(tz_name)
    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%);border:1px solid rgba(255,255,255,0.18);border-radius:16px;padding:16px 20px;margin-bottom:14px;color:#FFFFFF;">
            <div style="font-size:10.5px;font-weight:700;letter-spacing:1.8px;color:#E2C07D;text-transform:uppercase;">AI CLINIC OS • {clk['timezone']} • {clk['date_human']} ({clk['time_12h']})</div>
            <div style="font-size:18px;font-weight:600;margin-top:4px;">Live Revenue Recovery & Executive Voice Vault</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Persistent Post-Login Activation Toggle (Stays active even if phone/tab closes)
    is_active = bool(cfg.get("persistent_assistant_active", False))
    act_toggle = st.toggle(
        "Activate Persistent Executive Voice Assistant (Remains active across sessions until turned off)",
        value=is_active,
        key=f"persist_asst_{manage_shop_id}",
    )
    if act_toggle != is_active:
        shops_db[manage_shop_id]["persistent_assistant_active"] = act_toggle
        save_fn(shops_file, shops_db)
        st.rerun()

    # 3. Live ROI Metrics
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

    if not act_toggle:
        st.info("Executive Voice Assistant is currently standby. Turn ON the toggle above after login to activate the floating assistant.")
        return

    # 4. Inject Floating Google-Assistant Gol Button
    greet_en = build_time_aware_greeting("doctor", tz_name, "en", clinic_name)
    greet_hi = build_time_aware_greeting("doctor", tz_name, "hi", clinic_name)
    _inject_google_assistant_gol_button(clinic_name, greet_en, greet_hi)

    # 5. Secure Manager-Issued Code Verification & Zero-PHI Briefing
    st.markdown("---")
    st.markdown("#### Executive Assistant Vault (Manager Access Code Required)")
    lang_choice = st.radio("Assistant Language", ["en", "hi"], format_func=lambda x: "English (US Executive)" if x == "en" else "हिंदी (शिष्टाचार मोड)", horizontal=True, key=f"asst_lang_{manage_shop_id}")
    code_input = st.text_input("Speak or Enter Manager-Issued Assistant Code", type="password", key=f"asst_code_{manage_shop_id}")
    q_input = st.text_input("Ask Assistant (e.g., 'How many appointments today?' or 'Check emergency hold status')", key=f"asst_q_{manage_shop_id}")

    if st.button("Verify Code & Ask Executive Assistant", key=f"asst_ask_btn_{manage_shop_id}", use_container_width=True):
        stored_hash = cfg.get("assistant_code_hash", "")
        if not stored_hash:
            st.warning("No Manager Assistant Code issued for this clinic yet. Set it from Super-Admin Manager Portal ('Hello Boss!').")
        else:
            em_hours = emergency_db.get(str(manage_shop_id), []) if isinstance(emergency_db, dict) else []
            reply, unlocked, anon_slots = process_doctor_assistant_query(
                manage_shop_id, q_input, code_input, stored_hash, cfg, bookings_db, em_hours, lang_choice
            )
            if unlocked:
                st.success(reply)
                if anon_slots:
                    st.write("**Occupied Appointment Slots (Zero-PHI Voice Memory):**", anon_slots)
            else:
                st.warning(reply)            
