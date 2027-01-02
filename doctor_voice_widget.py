import json
import streamlit as st
import streamlit.components.v1 as components
from security_shield import hash_secret, is_clinic_locked, reset_clinic_lock_by_boss
from voice_engine import build_time_aware_greeting, get_us_local_clock_and_calendar

def _render_handsfree_dr_atlas_orb(role: str, clinic_name: str, greet_en: str, greet_hi: str, secret_hash: str, stats_en: str, stats_hi: str, bookings_preview: list = None):
    """Pure Black Liquid Orb + Instant Barge-In Interruption + Ultra-Luxury Live Appointment Card + PhD Brain."""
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
      .atlas-shell {{
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      }}
      .liquid-wrap {{
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 10px 6px;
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
       .lux-appt-board {{
        display: none;
        margin-top: 12px;
        background: linear-gradient(145deg, #0B1120 0%, #162033 100%);
        border: 1.5px solid #D4AF37;
        border-radius: 16px;
        padding: 14px 16px;
        color: #F8FAFC;
        box-shadow: 0 12px 28px rgba(11, 17, 32, 0.25);
      }}
      #luxApptRows {{
        max-height: 190px;
        overflow-y: auto;
        padding-right: 4px;
        margin-top: 6px;
      }}
      #luxApptRows::-webkit-scrollbar {{
        width: 4px;
      }}
      #luxApptRows::-webkit-scrollbar-thumb {{
        background: #D4AF37;
        border-radius: 99px;
      }}
      .lux-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 12px;
        margin-top: 8px;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(212, 175, 55, 0.22);
        border-radius: 10px;
        font-size: 12.5px;
        color: #F8FAFC;
      }}
    </style>
<div class="atlas-shell">
      <div class="liquid-wrap">
        <button id="atlasOrbBtn" class="black-water-orb" onclick="toggleDrAtlas()" aria-label="Voice Orb"></button>
        <div id="atlasSubtitle" class="orb-caption">
          काले गोल बटन को दबाएं — Dr. Atlas लगातार सुनेगा, बीच में टोकने पर तुरंत रुकेगा और हर सवाल का जवाब देगा।
        </div>
      </div>
      <div id="luxApptBoard" class="lux-appt-board">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:10.5px;font-weight:700;letter-spacing:1.6px;color:#E2C07D;">✦ ULTRA-LUXURY LIVE APPOINTMENT LEDGER</span>
          <span onclick="document.getElementById('luxApptBoard').style.display='none'" style="cursor:pointer;color:#94A3B8;font-size:13px;">✕</span>
        </div>
        <div id="luxApptRows"></div>
      </div>
    </div>
    <script>
      const ROLE = {json.dumps(role)};
      const GREET_EN = {json.dumps(greet_en)};
      const GREET_HI = {json.dumps(greet_hi)};
      const TARGET_HASH = {json.dumps(secret_hash)};
      const STATS_EN = {json.dumps(stats_en)};
      const STATS_HI = {json.dumps(stats_hi)};
      const APPTS_DATA = {json.dumps(bookings_preview or [])};

      let activeLoop = false;
      let unlocked = (ROLE === 'boss');
      let wrongCount = 0;
      let recognizer = null;
      let variantFlip = 0;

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

      function renderLuxuryAppointments() {{
        const board = document.getElementById('luxApptBoard');
        const rows = document.getElementById('luxApptRows');
        if (!board || !rows) return;
        if (!APPTS_DATA.length) {{
          rows.innerHTML = '<div class="lux-row"><span>No active appointments scheduled yet.</span><span style="color:#E2C07D;">OPEN</span></div>';
        }} else {{
          rows.innerHTML = APPTS_DATA.map((a, i) =>
            `<div class="lux-row"><div><span style="display:inline-block;background:#064E3B;color:#6EE7B7;border:1px solid #10B981;border-radius:6px;padding:2px 8px;font-weight:700;letter-spacing:0.3px;">#${{i+1}} ${{a.patient || 'VIP Guest'}}</span><br><span style="color:#CBD5E1;font-size:11.5px;display:inline-block;margin-top:4px;">${{a.service || 'Consultation'}}</span></div><div style="text-align:right;"><b style="color:#F8FAFC;">${{a.date || ''}}</b><br><span style="color:#E2C07D;">${{a.time || ''}}</span></div></div>`
          ).join('');
        }}
        board.style.display = 'block';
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

      function speakWithBargeIn(text, lang) {{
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
        window.speechSynthesis.speak(u);
      }}
async function bossFullBrainReply(said, isHi) {{
        const q = said.toLowerCase();
        const now = new Date();
        variantFlip = 1 - variantFlip;

        if (q.includes('weather') || q.includes('temperature') || q.includes('temp') || q.includes('mausam') || q.includes('mosham') || q.includes('tapman')) {{
          try {{
            const res = await fetch('https://open-meteo.com');
            const data = await res.json();
            const c = Math.round(data.current_weather.temperature);
            const f = Math.round((c * 9) / 5 + 32);
            return isHi
              ? `वर्तमान मौसमीय आंकड़ों के अनुसार बाहर का तापमान ${{c}} डिग्री सेल्सियस, अर्थात् लगभग ${{f}} डिग्री फ़ारेनहाइट है।`
              : `According to live meteorological readings, the ambient temperature is ${{f}} degrees Fahrenheit, or ${{c}} degrees Celsius.`;
          }} catch (e) {{
            return isHi ? "इस क्षण मौसम केंद्र से संपर्क स्थापित नहीं हो पा रहा है।" : "The live meteorological feed is momentarily unreachable.";
          }}
        }}

        const mathMatch = q.replace(/plus|jodo/g,'+').replace(/minus|ghatao/g,'-').replace(/into|multiply|guna|x/g,'*').replace(/divided by|bhag/g,'/').match(/(\\d+\\s*[\\+\\-\\*\\/]\\s*\\d+)/);
        if (mathMatch) {{
          try {{
            const ans = Function('"use strict";return (' + mathMatch[1] + ')')();
            return isHi
              ? `गणितीय विश्लेषण के अनुसार इसका सटीक परिणाम ${{ans}} प्राप्त होता है।`
              : `From a precise mathematical standpoint, the exact figure evaluates to ${{ans}}.`;
          }} catch (e) {{}}
        }}

        if (q.includes('time') || q.includes('date') || q.includes('day') || q.includes('samay') || q.includes('tarikh') || q.includes('din')) {{
          const tStr = now.toLocaleTimeString([], {{hour: '2-digit', minute: '2-digit'}});
          const dStr = now.toLocaleDateString([], {{weekday: 'long', month: 'long', day: 'numeric', year: 'numeric'}});
          return isHi
            ? `आज ${{dStr}} है और घड़ी में इस समय ${{tStr}} बज रहे हैं।`
            : `Today is ${{dStr}}, and the current time stands at ${{tStr}}.`;
        }}

        if (q.includes('appointment') || q.includes('booking') || q.includes('detail') || q.includes('list') || q.includes('dikhao') || q.includes('mariz')) {{
          renderLuxuryAppointments();
          return isHi ? ("स्क्रीन पर सभी अपॉइंटमेंट्स का विवरण प्रस्तुत कर दिया गया है। " + STATS_HI) : ("I have displayed the live appointment ledger on your screen. " + STATS_EN);
        }}

        if (q.includes('clinic') || q.includes('report') || q.includes('status') || q.includes('kitne')) {{
          return isHi ? STATS_HI : STATS_EN;
        }}

        const concepts = [
          {{
            tags: ['business', 'strategy', 'grow', 'client', 'revenue', 'sales', 'vyapar', 'kamai'],
            hi: [
              "चिकित्सा व्यवसाय में स्थायी विस्तार तीन स्तंभों पर टिकता है: एक भी मरीज़ की कॉल न छूटने देना, पहले ही सप्ताह में ठोस आर्थिक लाभ दिखाना, और अटूट गोपनीयता बनाए रखना।",
              "अधिक संख्या के पीछे भागने के बजाय उन प्रीमियम क्लिनिक्स पर ध्यान केंद्रित करें जहाँ केवल दो अतिरिक्त अपॉइंटमेंट्स से ही आपकी पूरी मासिक फीस निकल आती है।"
            ],
            en: [
              "Sustainable growth in healthcare software rests on three pillars: eliminating missed patient calls, proving undeniable ROI in week one, and maintaining uncompromising trust.",
              "Rather than chasing volume, focus on high-value clinics where just two recovered appointments cover your entire monthly retainer."
            ]
          }},
          {{
            tags: ['security', 'hack', 'safe', 'protect', 'data', 'suraksha', 'chori', 'privacy'],
            hi: [
              "वास्तविक साइबर सुरक्षा शून्य-विश्वास सिद्धांत पर आधारित होती है: कभी कच्ची ऑडियो रिकॉर्डिंग न रखें, संदेश भेजते ही मरीज़ की पहचान मिटा दें, और हर क्लिनिक को अलग तिजोरी में लॉक रखें।",
              "एक सक्षम रक्षा प्रणाली नुकसान की प्रतीक्षा नहीं करती; संदिग्ध गतिविधि दिखते ही पुराने क्रेडेंशियल अमान्य हो जाते हैं और पोर्टल स्वतः लॉक हो जाता है।"
            ],
            en: [
              "True cybersecurity relies on zero-trust isolation: never retain raw audio, purge patient identifiers immediately after dispatch, and lock every clinic in its own encrypted vault.",
              "An intelligent defense never waits for damage; the instant anomalous input appears, credentials rotate and the vault seals automatically."
            ]
          }},
          {{
            tags: ['hello', 'hi', 'namaste', 'kaise ho', 'how are you', 'kya haal', 'who are you', 'tum kaun'],
            hi: [
              "आपकी आवाज़ सुनकर प्रसन्नता हुई। मैं Dr. Atlas हूँ—आपका कार्यकारी सहायक और विचार-विमर्श सहयोगी। बताइए आज किस विषय पर गहराई से चर्चा करें?",
              "सदैव आपकी सेवा में तत्पर हूँ। मेरा संपूर्ण विश्लेषण तंत्र सक्रिय है—कृपया अपना विचार या प्रश्न साझा करें।"
            ],
            en: [
              "Always a privilege to speak with you. I am Dr. Atlas, your executive Chief of Staff—where shall we direct our analytical focus today?",
              "Good to hear your voice. My reasoning faculties are sharp and ready; tell me what is on your mind."
            ]
          }}
        ];

        for (const item of concepts) {{
          if (item.tags.some(t => q.includes(t))) {{
            return isHi ? item.hi[variantFlip] : item.en[variantFlip];
          }}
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
                  return isHi ? `विश्व ज्ञानकोष के प्रामाणिक संदर्भ के अनुसार: ${{shortSummary}}` : `According to verified encyclopedic synthesis: ${{shortSummary}}`;
                }}
              }}
            }}
          }}
        }} catch (e) {{}}

        const fallbacksHi = [
          "यह एक अत्यंत विचारणीय दृष्टिकोण है। किसी भी जटिल विषय को समझने का सर्वोत्तम मार्ग उसके मूल सिद्धांत और व्यावहारिक परिणामों का संतुलन देखना है।",
          "आपकी जिज्ञासा अत्यंत सार्थक है। प्रत्येक सुदृढ़ निर्णय स्पष्ट तर्क, प्रमाणित तथ्यों और दीर्घकालिक दूरदर्शिता पर टिकता है।"
        ];
        const fallbacksEn = [
          "That is a deeply perceptive line of inquiry. The soundest way to evaluate any complex question is to weigh its first principles against real-world outcomes.",
          "A compelling point to examine. Every enduring decision rests on clear reasoning, empirical evidence, and disciplined foresight."
        ];
        return isHi ? fallbacksHi[variantFlip] : fallbacksEn[variantFlip];
      }}
let awakeSession = false;

      function startContinuousBargeInListener() {{
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SR || !activeLoop) return;
        if (recognizer) {{
          try {{ recognizer.abort(); }} catch (e) {{}}
        }}
        recognizer = new SR();
        recognizer.lang = 'en-US';
        recognizer.continuous = true;
        recognizer.interimResults = false;

        recognizer.onspeechstart = function() {{
          if (window.speechSynthesis && window.speechSynthesis.speaking) {{
            window.speechSynthesis.cancel();
          }}
        }};

        recognizer.onresult = async function(e) {{
          const lastIdx = e.results.length - 1;
          if (!e.results[lastIdx].isFinal) return;
          const heard = e.results[lastIdx][0].transcript.trim();
          if (!heard) return;

          const low = heard.toLowerCase();
          const hasWakeWord = low.includes('atlas') || low.includes('doctor atlas') || low.includes('dr atlas');

          // Wake-Word Gate: If sleeping, wakes up the instant you say "Dr. Atlas" or "Atlas"!
          if (!awakeSession && !hasWakeWord) {{
            return;
          }}
          awakeSession = true;
          setOrbWave(true);

          const cleanCommand = heard.replace(/doctor atlas|dr\.?\s*atlas|atlas/gi, '').trim() || 'hello';
          const cmdLow = cleanCommand.toLowerCase();
          const isHi = /hindi|kya|kitne|batao|namaste|kaise|tum|samay|tarikh|shukriya|dhanyawad|mausam|mosham|tapman|band|dikhao|mariz|so jao/.test(cmdLow);

          if (cmdLow.includes('sleep') || cmdLow.includes('so jao') || cmdLow.includes('standby')) {{
            awakeSession = false;
            setOrbWave(false);
            speakWithBargeIn(isHi ? "जी बॉस, मैं स्टैंडबाय पर हूँ। बस 'Dr. Atlas' बोलिएगा, मैं तुरंत हाज़िर हो जाऊँगा।" : "Standing by, Boss. Just say 'Dr. Atlas' anytime to wake me.", isHi ? 'hi-IN' : 'en-US');
            return;
          }}

          if (!unlocked) {{
            const cleaned = cleanCommand.replace(/\\s+/g, '');
            const h1 = await sha256Hex(cleanCommand);
            const h2 = await sha256Hex(cleaned);
            if (TARGET_HASH && (h1 === TARGET_HASH || h2 === TARGET_HASH)) {{
              unlocked = true;
              renderLuxuryAppointments();
              speakWithBargeIn(isHi ? ("शाबाश! कोड मैच हो गया। " + STATS_HI) : ("Access verified! " + STATS_EN), isHi ? 'hi-IN' : 'en-US');
            }} else {{
              wrongCount += 1;
              const tease = isHi ? "अरे वाह! बिना असली चाबी के Dr. Atlas से सीक्रेट निकलवाने आए हैं? सही कोड बोलिए!" : "Nice try! Wrong code — speak the exact Manager Code first!";
              speakWithBargeIn(tease, isHi ? 'hi-IN' : 'en-US');
            }}
            return;
          }}

          if (ROLE !== 'boss') {{
            if (cmdLow.includes('appointment') || cmdLow.includes('booking') || cmdLow.includes('detail') || cmdLow.includes('dikhao') || cmdLow.includes('list')) {{
              renderLuxuryAppointments();
            }}
            const senapatiReply = isHi ? ("जी डॉक्टर साहब, " + STATS_HI) : ("At your service Doctor. " + STATS_EN);
            speakWithBargeIn(senapatiReply, isHi ? 'hi-IN' : 'en-US');
            return;
          }}

          const bossReply = await bossFullBrainReply(cleanCommand, isHi);
          speakWithBargeIn(bossReply, isHi ? 'hi-IN' : 'en-US');
        }};

        recognizer.onend = function() {{
          if (activeLoop) setTimeout(startContinuousBargeInListener, 250);
        }};
        recognizer.onerror = function() {{
          if (activeLoop) setTimeout(startContinuousBargeInListener, 600);
        }};
        try {{ recognizer.start(); }} catch (e) {{}}
      }}

      function toggleDrAtlas() {{
        if (activeLoop) {{
          stopDrAtlas();
        }} else {{
          activeLoop = true;
          awakeSession = true;
          startContinuousBargeInListener();
          speakWithBargeIn(GREET_HI, 'hi-IN');
        }}
      }}

      function stopDrAtlas() {{
        activeLoop = false;
        awakeSession = false;
        setOrbWave(false);
        if (recognizer) {{ try {{ recognizer.abort(); }} catch (e) {{}} }}
        if (window.speechSynthesis) window.speechSynthesis.cancel();
        document.getElementById('atlasSubtitle').innerText = "1 बार काला गोला दबाकर Always-On चालू करें — फिर बस 'Dr. Atlas' बोलिए।";
      }}
      
    </script>
    """
    components.html(html_code, height=420)
def render_boss_manager_security_panel(shops_db, save_fn, shops_file):
    boss_greet_en = build_time_aware_greeting("boss", "Asia/Kolkata", "en")
    boss_greet_hi = build_time_aware_greeting("boss", "Asia/Kolkata", "hi")
    total_clinics = len(shops_db) if isinstance(shops_db, dict) else 0
    boss_stats_en = f"All {total_clinics} clinics are isolated and protected under Dr. Atlas Security Shield."
    boss_stats_hi = f"बॉस, सभी {total_clinics} क्लिनिक पूरी तरह अलग और सुरक्षित हैं।"

    _render_handsfree_dr_atlas_orb("boss", "Headquarters", boss_greet_en, boss_greet_hi, "", boss_stats_en, boss_stats_hi, [])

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
            st.success("Clinic unlocked immediately!")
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
        st.error(f"SECURITY LOCKOUT ACTIVE (24-Hour Hard Lock): Locked for **{rem_str}**. Contact Super-Admin Manager Portal.")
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
        "Activate Persistent Dr. Atlas Hands-Free Assistant",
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
        st.info("Dr. Atlas is in standby. Turn ON the switch above to launch the black liquid voice orb.")
        return

    preview_list = [
        {
            "patient": b.get("customer_name") or b.get("name") or "VIP Patient",
            "service": b.get("service") or "Consultation",
            "date": b.get("date") or "",
            "time": b.get("time") or "",
        }
        for b in clinic_bookings
    ]

    greet_en = build_time_aware_greeting("doctor", tz_name, "en", clinic_name)
    greet_hi = build_time_aware_greeting("doctor", tz_name, "hi", clinic_name)
    stats_en = (
        f"{clk['phase_en']} Doctor. Local time is {clk['time_12h']} on {clk['date_human']}. "
        f"You have {saved_calls} confirmed appointments worth approximately {est_value} dollars, "
        f"with {rescued_clashes} rescheduled visits, and emergency blocked hours are: {em_str}."
    )
    stats_hi = (
        f"{clk['phase_hi']} डॉक्टर साहब। अभी समय {clk['time_12h']} ({clk['date_human']}) है। "
        f"कुल {saved_calls} अपॉइंटमेंट बुक हैं, लगभग {est_value} डॉलर का रेवेन्यू सुरक्षित है, "
        f"और इमरजेंसी ब्लॉक घंटे: {em_str} हैं।"
    )

    _render_handsfree_dr_atlas_orb(
        "doctor",
        clinic_name,
        greet_en,
        greet_hi,
        cfg.get("assistant_code_hash", ""),
        stats_en,
        stats_hi,
        preview_list,
    )    
      
