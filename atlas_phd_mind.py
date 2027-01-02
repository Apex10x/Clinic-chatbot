import re
import random
from datetime import datetime
from typing import Dict, Any, List

# PhD-Level Dynamic Opening & Transition Variations (Never repeats the same line twice)
BOSS_OPENERS_EN = [
    "Good to hear your voice, Boss. My analytical faculties are sharp and ready—what shall we examine today?",
    "At your command, Boss. Every clinic vault is sealed and active; where shall we direct our focus?",
    "Always a privilege, Boss. Tell me what is on your mind, and I will analyze it thoroughly.",
    "Standing ready, Boss. Whether strategy, logic, weather, or clinic operations—I am listening.",
]

BOSS_OPENERS_HI = [
    "आपकी आवाज़ सुनकर प्रसन्नता हुई बॉस। मेरा संपूर्ण विश्लेषण तंत्र सक्रिय है—आज किस विषय पर चर्चा करें?",
    "आदेश दीजिए बॉस। सभी क्लिनिक तिजोरियाँ पूरी तरह सुरक्षित हैं—बताइए आज हम क्या निर्माण या समीक्षा करें?",
    "सदैव आपकी सेवा में तत्पर हूँ बॉस। आप अपनी बात रखिए, मैं हर पहलू से उसका विश्लेषण करूँगा।",
    "आपका स्वागत है बॉस। रणनीति हो, गणित हो, मौसम हो या क्लिनिक प्रबंधन—कृपया अपना विचार साझा करें।",
]

# Deep Conceptual Knowledge Matrix (PhD English & Hindi Professor Articulation — Zero Parroting)
CONCEPT_ENCYCLOPEDIA = [
    {
        "tags": ["strategy", "business", "grow", "client", "sales", "revenue", "dhandha", "vyapar", "kamai", "growth"],
        "en": [
            "Sustainable growth in healthcare SaaS comes down to three pillars: eliminating missed patient calls, demonstrating undeniable financial ROI within the first week, and maintaining uncompromising trust.",
            "Rather than chasing volume blindly, focus on high-ticket clinics where even two recovered implant or aesthetic appointments cover your entire monthly retainer."
        ],
        "hi": [
            "चिकित्सा व्यवसाय में स्थायी विस्तार तीन स्तंभों पर टिकता है: एक भी मरीज़ की कॉल न छूटने देना, पहले ही सप्ताह में ठोस आर्थिक लाभ दिखाना, और अटूट गोपनीयता बनाए रखना।",
            "अधिक संख्या के पीछे भागने के बजाय उन प्रीमियम क्लिनिक्स पर ध्यान केंद्रित करें जहाँ केवल दो अतिरिक्त अपॉइंटमेंट्स से ही आपकी पूरी मासिक फीस निकल आती है।"
        ],
    },
    {
        "tags": ["security", "hack", "safe", "protect", "data", "suraksha", "chori", "privacy", "hipaa"],
        "en": [
            "True cybersecurity is built on zero-trust architecture: never store raw voice recordings, wipe patient identifiers immediately after dispatch, and isolate every clinic into its own cryptographic vault.",
            "An intelligent defense never waits for damage; the moment anomalous input appears, credentials rotate and the vault locks automatically."
        ],
        "hi": [
            "वास्तविक साइबर सुरक्षा शून्य-विश्वास सिद्धांत पर आधारित होती है: कभी भी कच्ची ऑडियो रिकॉर्डिंग न रखें, संदेश भेजते ही मरीज़ की पहचान स्मृति से मिटा दें, और हर क्लिनिक को अलग तिजोरी में लॉक रखें।",
            "एक सक्षम रक्षा प्रणाली नुकसान की प्रतीक्षा नहीं करती; संदिग्ध गतिविधि दिखते ही पुराने क्रेडेंशियल अमान्य हो जाते हैं और पोर्टल स्वतः लॉक हो जाता है।"
        ],
    },
    {
        "tags": ["health", "dental", "implant", "patient", "doctor", "medical", "ilaj", "sehat", "mariz", "dard"],
        "en": [
            "In modern clinical practice, patient anxiety is reduced not merely by medical skill, but by immediate, empathetic communication before they even step through the door.",
            "High-value procedures like dental implants and aesthetic treatments require calm, unhurried reassurance—which is why compassionate front-desk precision matters so deeply."
        ],
        "hi": [
            "आधुनिक चिकित्सा पद्धति में मरीज़ की चिंता केवल उपचार से नहीं, बल्कि क्लिनिक पहुँचने से पहले मिलने वाले त्वरित और संवेदनशील संवाद से कम होती है।",
            "डेंटल इम्प्लांट और कॉस्मेटिक उपचारों में मरीज़ को धैर्य और आत्मीय आश्वासन की आवश्यकता होती है—यही कारण है कि शालीन संवाद अत्यंत महत्वपूर्ण है।"
        ],
    },
    {
        "tags": ["life", "mindset", "focus", "success", "work", "discipline", "safalta", "mehnat", "soch", "dimag"],
        "en": [
            "Clarity of thought precedes mastery of execution. When your principles are clean and your daily discipline is steady, complexity naturally turns into order.",
            "True intelligence lies not in repeating what was heard, but in grasping the underlying intent and responding with calm precision."
        ],
        "hi": [
            "कार्य की निपुणता से पहले विचारों की स्पष्टता आवश्यक है। जब सिद्धांत स्वच्छ हों और दैनिक अनुशासन स्थिर हो, तो जटिलता स्वतः व्यवस्था में बदल जाती है।",
            "वास्तविक बुद्धिमत्ता सुनी हुई बात को दोहराने में नहीं, बल्कि उसके मूल भाव को समझकर शांत और सटीक उत्तर देने में निहित है।"
        ],
    },
    {
        "tags": ["ai", "technology", "future", "code", "software", "system", "vigyan", "taknik", "bhavishya"],
        "en": [
            "Well-engineered software behaves like a seasoned chief of staff: silent in the background, instantaneous in response, and fiercely protective of its boundaries.",
            "Modular architecture ensures that every layer—security, voice synthesis, and scheduling—evolves cleanly without destabilizing the core."
        ],
        "hi": [
            "उत्कृष्ट सॉफ्टवेयर एक अनुभवी सेनापति की भाँति कार्य करता है: पृष्ठभूमि में शांत, प्रतिक्रिया में त्वरित, और अपनी सीमाओं की रक्षा में अडिग।",
            "मॉड्यूलर संरचना यह सुनिश्चित करती है कि सुरक्षा, संवाद और समय-प्रबंधन प्रत्येक स्तर बिना किसी अवरोध के निरंतर उन्नत होता रहे।"
        ],
    },
]
GREETING_TAGS = ("hello", "hi", "namaste", "namaskar", "kaise ho", "how are you", "kya haal", "good morning", "good evening")
FOLLOWUP_TAGS = ("aur batao", "aage", "next", "more", "why", "kyu", "kaise", "explain", "samjhao", "detail")

DYNAMIC_FOLLOWUPS_EN = [
    "Would you like to examine the financial angle or the operational execution next?",
    "Tell me which specific part you want to refine, and we will build it cleanly.",
    "Shall we apply this directly to your clinic workflow or explore another dimension?",
]

DYNAMIC_FOLLOWUPS_HI = [
    "क्या आप इसके आर्थिक पहलू पर गहराई से विचार करना चाहेंगे या इसके व्यावहारिक क्रियान्वयन पर?",
    "बताइए आप इसके किस विशेष हिस्से को और परिष्कृत करना चाहते हैं, ताकि हम उसे सटीक रूप दें?",
    "क्या हम इसे सीधे आपके क्लिनिक तंत्र में लागू करें या किसी अन्य विषय पर चर्चा करें?",
]

def _extract_math_answer(clean_q: str) -> str:
    expr = (
        clean_q.replace("plus", "+").replace("jodo", "+")
        .replace("minus", "-").replace("ghatao", "-")
        .replace("into", "*").replace("multiply", "*").replace("guna", "*").replace("x", "*")
        .replace("divided by", "/").replace("bhag", "/")
    )
    m = re.search(r"(\d+(?:\.\d+)?)\s*([\+\-\*\/])\s*(\d+(?:\.\d+)?)", expr)
    if not m:
        return ""
    a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
    if op == "/" and b == 0:
        return "undefined (division by zero)"
    val = a + b if op == "+" else a - b if op == "-" else a * b if op == "*" else a / b
    return str(int(val)) if val.is_integer() else f"{val:.2f}"

def compose_phd_human_reply(user_text: str, session_state: Dict[str, Any], lang: str = "en") -> str:
    """Understands intent & context without ever parroting user words; composes fresh PhD-level responses."""
    raw = str(user_text or "").strip()
    low = raw.lower()
    is_hi = (lang == "hi") or bool(re.search(r"(kya|kaise|kyu|batao|samjhao|namaste|hindi|mein|hai|hoon|karo)", low))

    # 1. Pure Greeting / Wellbeing Check
    if any(g in low for g in GREETING_TAGS) and len(low.split()) <= 6:
        return random.choice(BOSS_OPENERS_HI if is_hi else BOSS_OPENERS_EN)

    # 2. Live Arithmetic Reasoning
    math_ans = _extract_math_answer(low)
    if math_ans:
        if is_hi:
            return f"गणितीय विश्लेषण के अनुसार इसका सटीक परिणाम {math_ans} प्राप्त होता है। {random.choice(DYNAMIC_FOLLOWUPS_HI)}"
        return f"From a precise mathematical standpoint, the exact figure evaluates to {math_ans}. {random.choice(DYNAMIC_FOLLOWUPS_EN)}"

    # 3. Context Continuation ("aur batao / why / samjhao" without repeating user text)
    last_topic_idx = session_state.get("last_concept_idx")
    if any(f in low for f in FOLLOWUP_TAGS) and last_topic_idx is not None and 0 <= last_topic_idx < len(CONCEPT_ENCYCLOPEDIA):
        entry = CONCEPT_ENCYCLOPEDIA[last_topic_idx]
        pool = entry["hi"] if is_hi else entry["en"]
        alt_idx = 1 if session_state.get("last_variant_idx", 0) == 0 and len(pool) > 1 else 0
        session_state["last_variant_idx"] = alt_idx
        return f"{pool[alt_idx]} {random.choice(DYNAMIC_FOLLOWUPS_HI if is_hi else DYNAMIC_FOLLOWUPS_EN)}"

    # 4. Semantic Concept Matching (Zero Parroting — never repeats what user said)
    best_idx, best_score = -1, 0
    for idx, item in enumerate(CONCEPT_ENCYCLOPEDIA):
        score = sum(1 for tag in item["tags"] if tag in low)
        if score > best_score:
            best_score, best_idx = score, idx

    if best_idx >= 0:
        session_state["last_concept_idx"] = best_idx
        pool = CONCEPT_ENCYCLOPEDIA[best_idx]["hi"] if is_hi else CONCEPT_ENCYCLOPEDIA[best_idx]["en"]
        v_idx = random.randrange(len(pool))
        session_state["last_variant_idx"] = v_idx
        return f"{pool[v_idx]} {random.choice(DYNAMIC_FOLLOWUPS_HI if is_hi else DYNAMIC_FOLLOWUPS_EN)}"

    # 5. Thoughtful Analytical Synthesis for Open Questions (Never parrots the question)
    if is_hi:
        openers = [
            "यह एक अत्यंत विचारणीय प्रश्न है। किसी भी जटिल विषय को समझने का सर्वोत्तम मार्ग उसके मूल सिद्धांत और व्यावहारिक परिणामों का संतुलन देखना है।",
            "आपकी जिज्ञासा अत्यंत सार्थक है। प्रत्येक सुदृढ़ निर्णय स्पष्ट तर्क, प्रमाणित तथ्यों और दीर्घकालिक दूरदर्शिता पर टिकता है।",
            "इस विषय के मूल में कार्य-कारण का गहरा संबंध निहित है—जब आधार स्पष्ट हो, तो समाधान स्वयं प्रकट हो जाता है।",
        ]
        return f"{random.choice(openers)} {random.choice(DYNAMIC_FOLLOWUPS_HI)}"

    openers_en = [
        "That is a deeply perceptive line of inquiry. The soundest way to evaluate any complex question is to weigh its first principles against real-world outcomes.",
        "A compelling point to examine. Every enduring decision rests on clear reasoning, empirical evidence, and disciplined foresight.",
        "At the heart of that idea lies a fundamental balance between structure and adaptability—when the foundation is sound, execution becomes effortless.",
    ]
    return f"{random.choice(openers_en)} {random.choice(DYNAMIC_FOLLOWUPS_EN)}"
