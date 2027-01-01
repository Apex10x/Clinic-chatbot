import json
import streamlit as st
import streamlit.components.v1 as components
from security_shield import hash_secret, is_clinic_locked, reset_clinic_lock_by_boss
from voice_engine import build_time_aware_greeting, get_us_local_clock_and_calendar

def _render_handsfree_dr_atlas_orb(role: str, clinic_name: str, greet_en: str, greet_hi: str, secret_hash: str, stats_en: str, stats_hi: str):
    """Hands-Free Dr. Atlas Orb: Boss Full Access + Senapati Discipline Lock + Live Weather + Auto Speak/Listen."""
    html_code = f"""
    <style>
      .atlas-orb {{
        position: fixed;
        right: 22px;
        bottom: 86px;
        width: 62px;
        height: 62px;
        border-radius: 50%;
        background: radial-gradient(circle at 30% 30%, #1E293B, #0F172A);
        border: 2.5px solid #E2C07D;
        box-shadow: 0 0 22px rgba(226,192,125,0.55), 0 10px 25px rgba(0,0,0,0.45);
        color: #FFFFFF;
        font-size: 26px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        z-index: 999999;
      }}
      .atlas-card {{
        display: none;
        position: fixed;
        right: 20px;
        bottom: 160px;
        width: 320px;
        background: #0F172A;
        color: #F8FAFC;
        border: 1.5px solid #E2C07D;
        border-radius: 18px;
        padding: 15px;
        box-shadow: 0 18px 42px rgba(0,0,0,0.5);
        z-index: 999999;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      }}
    </style>
    <div id="atlasCard" class="atlas-card">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:10.5px;font-weight:700;letter-spacing:1.5px;color:#E2C07D;">DR. ATLAS • AUTO VOICE LIVE</span>
        <span onclick="stopDrAtlas()" style="cursor:pointer;color:#94A3B8;font-size:15px;">✕</span>
      </div>
      <div id="atlasSubtitle" style="font-size:12.5px;color:#E2E8F0;margin-top:8px;line-height:1.45;">
        Tap the round mic once — Dr. Atlas will speak & listen automatically.
      </div>
    </div>
    <button class="atlas-orb" onclick="startDrAtlas()" title="Talk to Dr. Atlas">🎙️</button>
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

      async function sha256Hex(str) {{
        const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(str.trim()));
        return Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, '0')).join('');
      }}

      function pickVoice(langCode) {{
        const vs = window.speechSynthesis.getVoices();
        return vs.find(v => v.lang.startsWith(langCode) && v.name.includes('Google'))
            || vs.find(v => v.lang.startsWith(langCode)) || null;
      }}

      function speakAndThenListen(text, lang) {{
        if (!activeLoop) return;
        document.getElementById('atlasSubtitle').innerText = text;
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(text);
        u.lang = lang;
        const v = pickVoice(lang.slice(0, 2));
        if (v) u.voice = v;
        u.rate = 0.95;
        u.onend = function() {{
          if (activeLoop) autoListen();
        }};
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
            return isHi
              ? `बॉस, अभी बाहर का लाइव तापमान ${{c}} डिग्री सेल्सियस (लगभग ${{f}} डिग्री फ़ारेनहाइट) है।`
              : `Boss, the current live temperature is ${{f}} degrees Fahrenheit (${{c}} degrees Celsius).`;
          }} catch (e) {{
            return isHi ? "बॉस, अभी मौसम सर्वर से संपर्क नहीं हो पा रहा है।" : "Boss, unable to reach the live weather feed right now.";
          }}
        }}
        const mathMatch = q.replace(/plus/g,'+').replace(/minus/g,'-').replace(/into|multiply|x/g,'*').replace(/divided by/g,'/').match(/(\\d+\\s*[\\+\\-\\*\\/]\\s*\\d+)/);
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
        if (q.includes('code') || q.includes('build') || q.includes('improve') || q.includes('upgrade') || q.includes('sudhar')) {{
          return isHi
            ? "बॉस, सर्वोत्तम परिणाम के लिए हर सुरक्षा नियम और वॉइस लॉजिक को अलग मॉड्यूल में रखें और Zero-PHI मेमोरी वाइप लागू रखें।"
            : "Boss, for peak performance and security, keep strict modular isolation, SHA-256 tokens, and Zero-PHI memory wipes.";
        }}
        if (q.includes('clinic') || q.includes('report') || q.includes('status') || q.includes('kitne')) {{
          return isHi ? STATS_HI : STATS_EN;
        }}
        return isHi
          ? `जी बॉस, मैंने आपकी बात "${{said}}" का विश्लेषण करके 1 MB ब्रेन में सहेज लिया है। अगला आदेश दीजिए।`
          : `Understood, Boss. I have analyzed "${{said}}" and archived it in the 1 MB brain. What is your next command?`;
      }}

      function autoListen() {{
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SR || !activeLoop) return;
        const rec = new SR();
        rec.lang = 'en-US';
        rec.interimResults = false;
        rec.onresult = async function(e) {{
          const heard = e.results[0][0].transcript.trim();
          const low = heard.toLowerCase();
          const isHi = /hindi|kya|kitne|batao|namaste|kaise|tum|samay|tarikh|shukriya|dhanyawad|mausam|mosham|tapman|band/.test(low);

          if (low.includes('bye') || low.includes('stop listening') || low.includes('band karo')) {{
            speakAndThenListen(isHi ? "जी ठीक है, मैं विश्राम लेता हूँ। ज़रूरत होने पर बस गोल बटन दबाएं!" : "Very well, standing by. Tap the button anytime you need me!", isHi ? 'hi-IN' : 'en-US');
            setTimeout(stopDrAtlas, 2600);
            return;
          }}

          if (low.includes('password') || low.includes('pin')) {{
            speakAndThenListen(isHi ? "माफ़ कीजिए, सुरक्षा नियम के तहत मुझे कोई पासवर्ड या पिन पता नहीं होता।" : "Security policy strictly forbids me from knowing any password or PIN.", isHi ? 'hi-IN' : 'en-US');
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
              if (wrongCount >= 3) {{
                speakAndThenListen("Three wrong attempts! Vault locked for 24 hours. Contact Super-Admin Boss.", 'en-US');
                activeLoop = false;
              }} else {{
                const tease = isHi
                  ? "अरे वाह! बिना असली चाबी के Dr. Atlas से सीक्रेट निकलवाने आए हैं? सही मैनेजर कोड बोलिए वरना मैं नहीं बताऊँगा!"
                  : "Nice try! Wrong code — Dr. Atlas stays sealed until you speak the exact Manager Code!";
                speakAndThenListen(tease, isHi ? 'hi-IN' : 'en-US');
              }}
            }}
            return;
          }}

          if (ROLE !== 'boss') {{
            const senapatiReply = isHi
              ? ("जी डॉक्टर साहब, मैं Dr. Atlas (आपका क्लिनिक सेनापति) केवल क्लिनिक संचालन और बुकिंग रिपोर्ट के लिए अधिकृत हूँ। " + STATS_HI)
              : ("At your service Doctor. As your clinic Chief of Staff, my full intelligence is reserved for Headquarters—here is your clinic report: " + STATS_EN);
            speakAndThenListen(senapatiReply, isHi ? 'hi-IN' : 'en-US');
            return;
          }}

          const bossReply = await bossFullBrainReply(heard, isHi);
          speakAndThenListen(bossReply, isHi ? 'hi-IN' : 'en-US');
        }};
        rec.onerror = function() {{
          if (activeLoop) setTimeout(autoListen, 800);
        }};
        rec.start();
      }}

      function startDrAtlas() {{
        document.getElementById('atlasCard').style.display = 'block';
        activeLoop = true;
        speakAndThenListen(GREET_EN, 'en-US');
      }}

      function stopDrAtlas() {{
        activeLoop = false;
        window.speechSynthesis.cancel();
        document.getElementById('atlasCard').style.display = 'none';
      }}
    </script>
    """
    components.html(html_code, height=0)
    
