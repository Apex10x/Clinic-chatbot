import json
import streamlit as st
import streamlit.components.v1 as components
from security_shield import hash_secret, is_clinic_locked, reset_clinic_lock_by_boss
from voice_engine import build_time_aware_greeting, get_us_local_clock_and_calendar

def _render_handsfree_dr_atlas_orb(role: str, clinic_name: str, greet_en: str, greet_hi: str, secret_hash: str, stats_en: str, stats_hi: str):
    """Pure Logo-Free Obsidian Black Liquid Orb + Smart Wikipedia Search World Knowledge + Live Weather."""
    html_code = f"""
    <style>
      @keyframes waterIdle {{
        0%, 100% {{ border-radius: 50%; transform: scale(1); }}
        50% {{ border-radius: 54% 46% 52% 48% / 48% 53% 47% 52%; transform: scale(1.02); }}
      }}
      @keyframes waterVoiceRipple {{
        0%, 100% {{
          border-radius: 58% 42% 55% 45% / 46% 56% 44% 54%;
          transform: scale(1.06);
          box-shadow: 0 0 0 7px rgba(15, 23, 42, 0.16), 0 0 24px rgba(0, 0, 0, 0.55);
        }}
        50% {{
          border-radius: 44% 56% 43% 57% / 55% 44% 56% 45%;
          transform: scale(1.11);
          box-shadow: 0 0 0 12px rgba(15, 23, 42, 0.08), 0 0 30px rgba(0, 0, 0, 0.65);
        }}
      }}
      .liquid-wrap {{
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 10px 6px;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      }}
      .black-water-orb {{
        width: 64px;
        height: 64px;
        border: none;
        outline: none;
        cursor: pointer;
        flex-shrink: 0;
        background: radial-gradient(circle at 34% 28%, #2B2B2B 0%, #0A0A0A 58%, #000000 100%);
        box-shadow: inset -4px -6px 12px rgba(255,255,255,0.08), 0 10px 24px rgba(0,0,0,0.42);
        border-radius: 50%;
        animation: waterIdle 4.5s ease-in-out infinite;
      }}
      .black-water-orb.active-wave {{
        animation: waterVoiceRipple 1.5s ease-in-out infinite;
      }}
      .orb-caption {{
        font-size: 13px;
        color: #1E293B;
        line-height: 1.45;
        font-weight: 500;
      }}
    </style>
    <div class="liquid-wrap">
      <button id="atlasOrbBtn" class="black-water-orb" onclick="toggleDrAtlas()" aria-label="Voice Orb"></button>
      <div id="atlasSubtitle" class="orb-caption">
        काले गोल बटन को दबाएं — Dr. Atlas सुनेगा और बोलेगा (दोबारा दबाने पर रुकेगा)।
      </div>
    </div>
    <script>
      const ROLE = {json.dumps(role)};
      const GREET_EN = {json.dumps(greet_en)};
      const GREET_HI = {json.dumps(greet_hi)};
      const TARGET_HASH = {json.dumps(secret_hash)};
      const STATS_EN = {json.dumps(stats_en)};
      const STATS_HI = {json.dumps(stats_hi)};

      let activeLoop = false;
      let unlocked = (ROLE === 'boss');
      let wrongCount = 0;

      if (window.speechSynthesis) {{
        window.speechSynthesis.getVoices();
        window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
      }}

      function setOrbWave(isMoving) {{
        const btn = document.getElementById('atlasOrbBtn');
        if (!btn) return;
        if (isMoving) btn.classList.add('active-wave');
        else btn.classList.remove('active-wave');
      }}

      async function sha256Hex(str) {{
        const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(str.trim()));
        return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, '0')).join('');
      }}

      function pickVoice(langCode) {{
        const vs = window.speechSynthesis ? window.speechSynthesis.getVoices() : [];
        return vs.find(v => v.lang.startsWith(langCode) && v.name.includes('Google'))
            || vs.find(v => v.lang.startsWith(langCode)) || null;
      }}

      function speakAndThenListen(text, lang) {{
        if (!activeLoop) return;
        setOrbWave(true);
        document.getElementById('atlasSubtitle').innerText = text;
        if (!window.speechSynthesis) return;
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(text);
        u.lang = lang;
        const v = pickVoice(lang.slice(0, 2));
        if (v) u.voice = v;
        u.rate = 0.96;
        u.volume = 1.0;
        u.onend = function() {{ if (activeLoop) autoListen(); }};
        u.onerror = function() {{ if (activeLoop) autoListen(); }};
        window.speechSynthesis.speak(u);
      }}

      async function bossFullBrainReply(said, isHi) {{
        const q = said.toLowerCase();
        const now = new Date();
        if (q.includes('weather') || q.includes('temperature') || q.includes('temp') || q.includes('mausam') || q.includes('mosham') || q.includes('tapman')) {{
          try {{
            const res = await fetch('https://open-meteo.com');
            const data = await res.json();
            const c = Math.round(data.current_weather.temperature);
            const f = Math.round((c * 9) / 5 + 32);
            return isHi ? `बॉस, अभी बाहर का लाइव तापमान ${{c}} डिग्री सेल्सियस (${{f}} डिग्री फ़ारेनहाइट) है।` : `Boss, the current live temperature is ${{f}} degrees Fahrenheit (${{c}} degrees Celsius).`;
          }} catch (e) {{
            return isHi ? "बॉस, अभी मौसम सर्वर से संपर्क नहीं हो पा रहा है।" : "Boss, unable to reach the live weather feed right now.";
          }}
        }}
        const mathMatch = q.replace(/plus|jodo/g,'+').replace(/minus|ghatao/g,'-').replace(/into|multiply|guna|x/g,'*').replace(/divided by|bhag/g,'/').match(/(\\d+\\s*[\\+\\-\\*\\/]\\s*\\d+)/);
        if (mathMatch) {{
          try {{
            const ans = Function('"use strict";return (' + mathMatch[1] + ')')();
            return isHi ? `बॉस, इसका सही हिसाब ${{ans}} होता है।` : `Boss, that calculates to ${{ans}}.`;
          }} catch (e) {{}}
        }}
        if (q.includes('time') || q.includes('date') || q.includes('day') || q.includes('samay') || q.includes('tarikh') || q.includes('din')) {{
          const tStr = now.toLocaleTimeString([], {{hour: '2-digit', minute: '2-digit'}});
          const dStr = now.toLocaleDateString([], {{weekday: 'long', month: 'long', day: 'numeric', year: 'numeric'}});
          return isHi ? `बॉस, आज ${{dStr}} है और अभी समय ${{tStr}} है।` : `Boss, today is ${{dStr}}, and the time is ${{tStr}}.`;
        }}
        if (q.includes('clinic') || q.includes('report') || q.includes('status') || q.includes('kitne') || q.includes('appointment')) {{
          return isHi ? STATS_HI : STATS_EN;
        }}
        try {{
          const cleanTopic = said.replace(/what is|who is|tell me about|kya hota hai|kaun the|kaun hai|ke bare mein batao|batao/gi, '').trim();
          if (cleanTopic.length > 2) {{
            const sRes = await fetch('https://wikipedia.org' + encodeURIComponent(cleanTopic) + '&limit=1&format=json&origin=*');
            if (sRes.ok) {{
              const sData = await sRes.json();
              const bestTitle = (sData[1] && sData[1][0]) ? sData[1][0] : cleanTopic;
              const wRes = await fetch('https://wikipedia.org' + encodeURIComponent(bestTitle));
              if (wRes.ok) {{
                const wData = await wRes.json();
                if (wData.extract) {{
                  const shortSummary = wData.extract.split('. ').slice(0, 2).join('. ') + '.';
                  return isHi ? `बॉस, विश्व ज्ञानकोष के अनुसार: ${{shortSummary}}` : `Boss, according to my world knowledge base: ${{shortSummary}}`;
                }}
              }}
            }}
          }}
        }} catch (e) {{}}
        return isHi
          ? `जी बॉस, आपने "${{said}}" के बारे में पूछा है। आप मुझसे दुनिया के किसी भी विषय, मौसम, समय, गणित, या क्लिनिक रिपोर्ट के बारे में पूछ सकते हैं!`
          : `I hear you, Boss, regarding "${{said}}". Ask me about any world topic, live weather, calculations, or clinic reports!`;
      }}
function autoListen() {{
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SR || !activeLoop) return;
        setOrbWave(true);
        const rec = new SR();
        rec.lang = 'en-US';
        rec.interimResults = false;
        rec.onresult = async function(e) {{
          const heard = e.results[0][0].transcript.trim();
          const low = heard.toLowerCase();
          const isHi = /hindi|kya|kitne|batao|namaste|kaise|tum|samay|tarikh|shukriya|dhanyawad|mausam|mosham|tapman|band/.test(low);
          if (low.includes('bye') || low.includes('stop listening') || low.includes('band karo')) {{
            speakAndThenListen(isHi ? "जी ठीक है, मैं विश्राम लेता हूँ।" : "Very well, standing by.", isHi ? 'hi-IN' : 'en-US');
            setTimeout(stopDrAtlas, 2200);
            return;
          }}
          if (!unlocked) {{
            const cleaned = heard.replace(/\\s+/g, '');
            const h1 = await sha256Hex(heard);
            const h2 = await sha256Hex(cleaned);
            if (TARGET_HASH && (h1 === TARGET_HASH || h2 === TARGET_HASH)) {{
              unlocked = true;
              speakAndThenListen(isHi ? ("शाबाश! कोड मैच हो गया। " + STATS_HI) : ("Access verified! " + STATS_EN), isHi ? 'hi-IN' : 'en-US');
            }} else {{
              wrongCount += 1;
              const tease = isHi ? "अरे वाह! बिना असली चाबी के Dr. Atlas से सीक्रेट निकलवाने आए हैं? सही कोड बोलिए!" : "Nice try! Wrong code — speak the exact Manager Code first!";
              speakAndThenListen(tease, isHi ? 'hi-IN' : 'en-US');
            }}
            return;
          }}
          if (ROLE !== 'boss') {{
            const senapatiReply = isHi ? ("जी डॉक्टर साहब, " + STATS_HI) : ("At your service Doctor. " + STATS_EN);
            speakAndThenListen(senapatiReply, isHi ? 'hi-IN' : 'en-US');
            return;
          }}
          const bossReply = await bossFullBrainReply(heard, isHi);
          speakAndThenListen(bossReply, isHi ? 'hi-IN' : 'en-US');
        }};
        rec.onerror = function() {{ if (activeLoop) setTimeout(autoListen, 900); }};
        rec.start();
      }}

      function toggleDrAtlas() {{
        if (activeLoop) {{
          stopDrAtlas();
        }} else {{
          activeLoop = true;
          speakAndThenListen(GREET_HI, 'hi-IN');
        }}
      }}

      function stopDrAtlas() {{
        activeLoop = false;
        setOrbWave(false);
        if (window.speechSynthesis) window.speechSynthesis.cancel();
        document.getElementById('atlasSubtitle').innerText = "शांत अवस्था — दोबारा बात करने के लिए काले गोले को दबाएं।";
      }}
    </script>
    """
    components.html(html_code, height=96)

def render_boss_manager_security_panel(shops_db, save_fn, shops_file):
    boss_greet_en = build_time_aware_greeting("boss", "Asia/Kolkata", "en")
    boss_greet_hi = build_time_aware_greeting("boss", "Asia/Kolkata", "hi")
    total_clinics = len(shops_db) if isinstance(shops_db, dict) else 0
    boss_stats_en = f"All {total_clinics} clinics are isolated and protected under Dr. Atlas Security Shield. Which clinic code shall we configure, Boss?"
    boss_stats_hi = f"बॉस, सभी {total_clinics} क्लिनिक पूरी तरह अलग और सुरक्षित हैं। बताइए किस क्लिनिक का कोड सेट करना है?"

    _render_handsfree_dr_atlas_orb("boss", "Headquarters", boss_greet_en, boss_greet_hi, "", boss_stats_en, boss_stats_hi)

    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%);border:1.5px solid #E2C07D;border-radius:16px;padding:18px 20px;margin-bottom:14px;color:#FFFFFF;">
            <div style="font-size:10.5px;font-weight:700;letter-spacing:1.8px;color:#E2C07D;text-transform:uppercase;">SUPER-ADMIN COMMAND VAULT • DR. ATLAS BOSS MODE</div>
            <div style="font-size:16px;font-weight:600;margin-top:6px;line-height:1.45;">{boss_greet_hi}</div>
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
            st.success("Clinic unlocked immediately! Doctor portal & Dr. Atlas restored.")
            st.rerun()
    else:
        st.success("Status: Active & Secure (0 Active Lockouts)")

    new_code = st.text_input(
        "Set / Update Separate Manager Assistant Code for this Clinic (Different from Portal PIN)",
        type="password",
        placeholder="Enter new secret assistant code (e.g., 1234)",
        key=f"boss_set_code_{sel_cid}",
    )
    if st.button("Save Encrypted Clinic Assistant Code", key=f"boss_save_code_{sel_cid}", use_container_width=True):
        if len(new_code.strip()) < 4:
            st.warning("Code must be at least 4 characters.")
        else:
            shops_db[sel_cid]["assistant_code_hash"] = hash_secret(new_code.strip())
            save_fn(shops_file, shops_db)
            st.success(f"Encrypted Dr. Atlas code saved exclusively for {shops_db[sel_cid].get('name', sel_cid)}.")

def render_doctor_voice_and_roi(shops_db, manage_shop_id, bookings_db, emergency_db, save_fn, emergency_file, shops_file):
    cfg = shops_db.get(manage_shop_id, {})
    clinic_name = cfg.get("name", "Private Clinic")
    tz_name = cfg.get("timezone", "America/New_York")

    locked, rem_str = is_clinic_locked(manage_shop_id)
    if locked:
        st.error(
            f"SECURITY LOCKOUT ACTIVE (24-Hour Hard Lock): Too many wrong attempts. "
            f"Portal & Dr. Atlas are locked for **{rem_str}**. Contact Super-Admin Manager Portal for instant unlock."
        )
        return

    clk = get_us_local_clock_and_calendar(tz_name)
    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%);border:1px solid rgba(255,255,255,0.18);border-radius:16px;padding:16px 20px;margin-bottom:14px;color:#FFFFFF;">
            <div style="font-size:10.5px;font-weight:700;letter-spacing:1.8px;color:#E2C07D;text-transform:uppercase;">DR. ATLAS OS • {clk['timezone']} • {clk['date_human']} ({clk['time_12h']})</div>
            <div style="font-size:18px;font-weight:600;margin-top:4px;">Live Revenue Recovery & Senapati Voice Vault</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    is_active = bool(cfg.get("persistent_assistant_active", False))
    act_toggle = st.toggle(
        "Activate Persistent Dr. Atlas Hands-Free Assistant (Remains active across sessions until turned off)",
        value=is_active,
        key=f"persist_asst_{manage_shop_id}",
    )
    if act_toggle != is_active:
        shops_db[manage_shop_id]["persistent_assistant_active"] = act_toggle
        save_fn(shops_file, shops_db)
        st.rerun()

    clinic_bookings = [
        b for b in (bookings_db if isinstance(bookings_db, list) else [])
        if str(b.get("shop_id")) == str(manage_shop_id) and b.get("status") != "cancelled"
    ]
    saved_calls = len(clinic_bookings)
    est_value = saved_calls * 850
    rescued_clashes = sum(1 for b in clinic_bookings if b.get("status") == "rescheduled")
    em_hours = emergency_db.get(str(manage_shop_id), []) if isinstance(emergency_db, dict) else []
    em_str = ", ".join(em_hours) if em_hours else "none"

    c1, c2, c3 = st.columns(3)
    c1.metric("After-Hours / AI Bookings", f"{saved_calls}", "+100% Captured")
    c2.metric("Est. Recovered Revenue", f"${est_value:,}", "High-Ticket ROI")
    c3.metric("Emergency Clashes Rescued", f"{rescued_clashes}", "Zero Lost Patients")

    if not act_toggle:
        st.info("Dr. Atlas is in standby. Turn ON the switch above after login to launch the black liquid voice orb.")
        return

    greet_en = build_time_aware_greeting("doctor", tz_name, "en", clinic_name)
    greet_hi = build_time_aware_greeting("doctor", tz_name, "hi", clinic_name)
    stats_en = (
        f"{clk['phase_en']} Doctor. Local time is {clk['time_12h']} on {clk['date_human']}. "
        f"You have {saved_calls} confirmed appointments worth approximately {est_value} dollars, "
        f"with {rescued_clashes} rescheduled visits, and emergency blocked hours are: {em_str}. "
        f"How else may I assist you?"
    )
    stats_hi = (
        f"{clk['phase_hi']} डॉक्टर साहब। अभी समय {clk['time_12h']} ({clk['date_human']}) है। "
        f"कुल {saved_calls} अपॉइंटमेंट बुक हैं, लगभग {est_value} डॉलर का रेवेन्यू सुरक्षित है, "
        f"और इमरजेंसी ब्लॉक घंटे: {em_str} हैं। बताइए और क्या सहायता करूँ?"
    )

    _render_handsfree_dr_atlas_orb(
        "doctor",
        clinic_name,
        greet_en,
        greet_hi,
        cfg.get("assistant_code_hash", ""),
        stats_en,
        stats_hi,
    )      
