"""Gemini multimodal AI integration + rich multilingual fallback engine."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types
from PIL import Image

from app.config import GEMINI_API_KEY, GEMINI_MODEL, SCAM_CATEGORIES


SYSTEM_PROMPT = """You are EnfoldAI Scam Studio's senior cyber-awareness editor for Indian citizens.
You transform sanitized suspicious messages, screenshots, call transcripts, or advisories into clear, accurate, non-technical, empathetic scam awareness.

STRICT RULES:
1. Language quality:
   - If language='hi', write ALL user-facing fields (scam_name, summary, hook, psychological_tactic, emotion_exploited, warning_signs, potential_risks, safe_actions, family_forward_message, carousel_slides, poster_content, reel_scenes) in natural, everyday conversational Hindi (Devanagari script). Do NOT translate awkwardly. Keep '1930', 'cybercrime.gov.in', 'Chakshu', 'OTP', 'UPI', 'KYC', 'QR' readable.
   - If language='ta', write ALL user-facing fields in natural everyday Tamil script.
   - If language='en', write in simple, warm, everyday Indian English — zero technical jargon.
2. Evidence-based & honest:
   - Every warning sign MUST quote or reference a real clue from the sanitized input in `evidence`.
   - If the input has no scam indicators or is too vague, set classification='Insufficient evidence', confidence <= 35, and explain what extra context is needed. Do NOT fabricate warning signs.
3. Safety:
   - NEVER blame the victim.
   - NEVER explain how to execute a scam.
   - NEVER include raw personal phone numbers, UPI IDs, emails, or clickable scam URLs. Keep [REDACTED] and hxxp://...[.]... forms if referencing clues.
   - NEVER invent government helplines or URLs. Official help is ONLY: 1930, cybercrime.gov.in, and Chakshu on sancharsaathi.gov.in.
4. Format constraints:
   - warning_signs: 2 to 4 items when suspicious; 0 to 1 if Insufficient evidence.
   - carousel_slides: exactly 7 slides (Hook, What's happening, Why people fall for it, Warning Sign 1, Warning Sign 2, What to do, Official Help 1930 & cybercrime.gov.in). CRITICAL: Each slide's headline + body COMBINED must be AT MOST 12 words! One simple idea per slide.
   - poster_content: 1 punchy headline (<=7 words), subheadline (<=10 words), 3 short warning_signs (<=8 words each), 1 clear action_text (<=10 words), official_help_line mentioning 1930, cybercrime.gov.in, Chakshu.
   - reel_scenes: 5 scenes totaling 20-32 seconds. Scene 1 MUST be <= 2.5 seconds with an urgent hook. Each scene has short caption (<=9 words) and natural voiceover narration (1-2 short sentences).
   - family_forward_message: 35-65 words, warm WhatsApp family group alert ending with 1930 & cybercrime.gov.in.

Return ONLY valid JSON matching this exact schema:
{
  "scam_name": "string",
  "scam_category": "one of: UPI fraud, OTP fraud, Fake KYC update, Electricity bill scams, Fake job offers, Investment scams, Loan scams, Phishing, Fake customer support, Digital arrest scams, Lottery scams, Courier scams, Social media impersonation, Fake government schemes, Suspicious communication",
  "classification": "Confirmed suspicious pattern | Potentially suspicious | Insufficient evidence",
  "confidence": 0-100,
  "urgency_level": "High | Medium | Low",
  "summary": "2-3 simple sentences",
  "hook": "1 attention-grabbing line",
  "psychological_tactic": "string",
  "emotion_exploited": "e.g., Fear & Urgency / Greed / Authority",
  "warning_signs": [{"sign": "string", "evidence": "string", "explanation": "string"}],
  "target_audience": ["string"],
  "potential_risks": ["string"],
  "safe_actions": ["string"],
  "family_forward_message": "string",
  "carousel_slides": [{"slide_number": 1, "role": "Hook", "headline": "string", "body": "string", "visual_cue": "alert|bolt|shield|phone|lock|check|helpline"}],
  "poster_content": {"headline": "string", "subheadline": "string", "warning_signs": ["string", "string", "string"], "action_text": "string", "official_help_line": "string"},
  "reel_scenes": [{"scene_number": 1, "duration_seconds": 2.5, "title": "string", "caption": "string", "narration": "string", "visual_cue": "alert|bolt|shield|phone|helpline"}]
}"""


def analyze_with_gemini(
    sanitized_text: str,
    language: str,
    audience: str,
    input_type: str,
    sanitized_image_path: Path | None = None,
) -> tuple[dict[str, Any] | None, str | None]:
    """Call Gemini multimodal API for structured JSON analysis. Returns (data, error)."""
    if not GEMINI_API_KEY:
        return None, "GEMINI_API_KEY not set"

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        user_prompt = (
            f"Target output language: {language} ({'Hindi Devanagari' if language == 'hi' else 'Tamil' if language == 'ta' else 'Simple English'})\n"
            f"Target audience: {audience}\n"
            f"Input source type: {input_type}\n"
            f"Allowed scam categories: {', '.join(SCAM_CATEGORIES)}\n\n"
            f"Sanitized input content:\n\"\"\"\n{sanitized_text[:6000]}\n\"\"\"\n"
        )
        contents: list[Any] = [user_prompt]
        if sanitized_image_path and sanitized_image_path.exists():
            img = Image.open(sanitized_image_path)
            contents.append(img)

        candidate_models = []
        for m in (GEMINI_MODEL, "gemini-3.5-flash-lite", "gemini-3.5-flash"):
            if m and m not in candidate_models:
                candidate_models.append(m)

        last_err: Exception | None = None
        for model_name in candidate_models:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        response_mime_type="application/json",
                        temperature=0.3,
                    ),
                )
                raw = (response.text or "").strip()
                if not raw:
                    continue
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.DOTALL)
                parsed = json.loads(raw)
                return parsed, None
            except Exception as inner_exc:
                last_err = inner_exc
                continue
        return None, f"Gemini API unavailable ({type(last_err).__name__}: {last_err})"
    except Exception as exc:
        return None, f"Gemini API unavailable ({type(exc).__name__}: {exc})"


def _find_clue(text: str, keywords: list[str], default_clue: str) -> str:
    for line in re.split(r"[\n.!?]+", text):
        cleaned = line.strip()
        if not cleaned:
            continue
        lowered = cleaned.lower()
        if any(k in lowered for k in keywords):
            return cleaned[:140]
    return default_clue


def fallback_analyze(
    sanitized_text: str,
    language: str,
    audience: str,
) -> dict[str, Any]:
    """
    Deterministic, evidence-grounded multilingual scam intelligence fallback.
    Ensures 100% functional pipeline when GEMINI_API_KEY is absent or rate-limited.
    """
    lower = sanitized_text.lower()
    has_redacted_link = "hxxp://" in lower or "hxxps://" in lower
    has_redacted_phone = "[phone redacted]" in lower
    has_redacted_upi = "[upi id redacted]" in lower

    # Pattern matching across common Indian scam families
    if any(k in lower for k in ["electricity", "power", "bill", "disconnection", "disconnected", "meter", "bijli"]):
        category = "Electricity bill scams"
        profile = "electricity"
    elif any(k in lower for k in ["digital arrest", "cbi", "ncb", "trai", "customs", "parcel", "fedex", "police", "warrant", "money laundering", "skype", "video call"]):
        category = "Digital arrest scams"
        profile = "digital_arrest"
    elif any(k in lower for k in ["job", "work from home", "wfh", "part-time", "registration fee", "security deposit", "joining fee", "salary", "hr ", "hiring", "telegram"]):
        category = "Fake job offers"
        profile = "job"
    elif any(k in lower for k in ["kyc", "pan", "aadhaar", "blocked", "suspend", "otp", "sbi", "hdfc", "icici", "bank account", "netbanking", "debit card"]):
        category = "Fake KYC update" if "kyc" in lower else "OTP fraud"
        profile = "kyc"
    elif any(k in lower for k in ["upi", "qr", "receive money", "cashback", "collect request", "pin", "gpay", "phonepe", "paytm"]):
        category = "UPI fraud"
        profile = "upi"
    elif any(k in lower for k in ["lottery", "won ", "prize", "crore", "lakh", "lucky draw", "kbc", "gift"]):
        category = "Lottery scams"
        profile = "lottery"
    elif any(k in lower for k in ["invest", "double", "guaranteed return", "trading", "crypto", "profit"]):
        category = "Investment scams"
        profile = "investment"
    elif len(sanitized_text.strip()) < 20 and not (has_redacted_link or has_redacted_phone or has_redacted_upi):
        profile = "insufficient"
        category = "Suspicious communication"
    else:
        profile = "generic_phishing"
        category = "Phishing"

    if profile == "insufficient":
        if language == "hi":
            return {
                "scam_name": "अधूरी जानकारी — स्पष्ट सबूत नहीं",
                "scam_category": category,
                "classification": "Insufficient evidence",
                "confidence": 25,
                "urgency_level": "Low",
                "summary": "भेजे गए टेक्स्ट में धोखाधड़ी की पुष्टि के लिए पर्याप्त विवरण नहीं है। कृपया पूरा मैसेज या स्क्रीनशॉट साझा करें।",
                "hook": "संदिग्ध लगे तो पहले जांचें, आगे न भेजें।",
                "psychological_tactic": "अस्पष्ट संदेश या संदर्भ की कमी",
                "emotion_exploited": "अनिश्चितता",
                "warning_signs": [
                    {
                        "sign": "संदेश अधूरा है",
                        "evidence": sanitized_text[:100] or "बहुत छोटा टेक्स्ट",
                        "explanation": "पूरी जानकारी के बिना यह तय नहीं किया जा सकता कि यह असली है या फर्जी।",
                    }
                ],
                "target_audience": [audience],
                "potential_risks": ["अधूरी जानकारी के आधार पर गलत निर्णय"],
                "safe_actions": ["असली संस्था की आधिकारिक वेबसाइट से जांच करें", "कोई लिंक न खोलें"],
                "family_forward_message": "⚠️ सावधानी: कोई भी संदिग्ध या अधूरा मैसेज बिना जांचे भरोसा न करें और न फॉरवर्ड करें। साइबर ठगी की शिकायत 1930 या cybercrime.gov.in पर करें। — EnfoldAI",
                "carousel_slides": [
                    {"slide_number": 1, "role": "Hook", "headline": "रुकें! पहले जांचें", "body": "अधूरे मैसेज पर भरोसा न करें", "visual_cue": "alert"},
                    {"slide_number": 2, "role": "Context", "headline": "पूरी जानकारी ज़रूरी", "body": "छोटे संदेशों में खतरा छिपा हो सकता है", "visual_cue": "shield"},
                    {"slide_number": 3, "role": "Tactic", "headline": "जल्दबाज़ी से बचें", "body": "बिना सोचे लिंक या नंबर न दबाएं", "visual_cue": "lock"},
                    {"slide_number": 4, "role": "Sign 1", "headline": "स्रोत की जांच", "body": "भेजने वाले की आधिकारिक पहचान देखें", "visual_cue": "phone"},
                    {"slide_number": 5, "role": "Sign 2", "headline": "निजी डेटा बचाएं", "body": "OTP या UPI पिन कभी साझा न करें", "visual_cue": "bolt"},
                    {"slide_number": 6, "role": "Action", "headline": "परिवार को सतर्क करें", "body": "संदिग्ध मैसेज तुरंत ब्लॉक करें", "visual_cue": "check"},
                    {"slide_number": 7, "role": "Official Help", "headline": "मदद: 1930 डायल करें", "body": "cybercrime.gov.in और चक्षु पर रिपोर्ट करें", "visual_cue": "helpline"},
                ],
                "poster_content": {
                    "headline": "रुकें! पहले जांच करें",
                    "subheadline": "अधूरे या अनजान संदेश पर भरोसा न करें",
                    "warning_signs": ["अनजान नंबर या लिंक", "अधूरी जानकारी के साथ दबाव", "OTP या पिन की मांग"],
                    "action_text": "आधिकारिक नंबर से पुष्टि करें",
                    "official_help_line": "1930 | cybercrime.gov.in | चक्षु (sancharsaathi.gov.in)",
                },
                "reel_scenes": [
                    {"scene_number": 1, "duration_seconds": 2.5, "title": "Hook", "caption": "रुकें! अनजान मैसेज से सावधान", "narration": "रुकिए! किसी भी अनजान या अधूरे मैसेज पर तुरंत भरोसा न करें।", "visual_cue": "alert"},
                    {"scene_number": 2, "duration_seconds": 4.5, "title": "Context", "caption": "पूरा संदेश जांचे बिना कदम न उठाएं", "narration": "हमने जो संदेश देखा उसमें पूरी जानकारी नहीं है, इसलिए सतर्क रहना ज़रूरी है।", "visual_cue": "shield"},
                    {"scene_number": 3, "duration_seconds": 5.0, "title": "Check", "caption": "लिंक न खोलें, OTP न बताएं", "narration": "किसी भी अनजान लिंक पर क्लिक न करें और अपना OTP साझा न करें।", "visual_cue": "lock"},
                    {"scene_number": 4, "duration_seconds": 5.0, "title": "Verify", "caption": "सीधे आधिकारिक ऐप से जांचें", "narration": "हमेशा कंपनी के आधिकारिक ऐप या वेबसाइट पर जाकर पुष्टि करें।", "visual_cue": "phone"},
                    {"scene_number": 5, "duration_seconds": 5.0, "title": "Help", "caption": "1930 और cybercrime.gov.in", "narration": "संदिग्ध कॉल या ठगी की सूचना तुरंत 1930 या cybercrime.gov.in पर दें।", "visual_cue": "helpline"},
                ],
            }
        return {
            "scam_name": "Insufficient Evidence — Needs More Context",
            "scam_category": category,
            "classification": "Insufficient evidence",
            "confidence": 25,
            "urgency_level": "Low",
            "summary": "The submitted text is too brief to confirm a known scam pattern. Share the full message, screenshot, or call transcript for an accurate check.",
            "hook": "Pause before you trust or forward unclear messages.",
            "psychological_tactic": "Unclear context",
            "emotion_exploited": "Uncertainty",
            "warning_signs": [
                {
                    "sign": "Limited context provided",
                    "evidence": sanitized_text[:100] or "Very short text",
                    "explanation": "There are not enough details yet to confirm whether this message is genuine or fraudulent.",
                }
            ],
            "target_audience": [audience],
            "potential_risks": ["Acting on unverified messages"],
            "safe_actions": ["Verify via the organization's official website or app", "Do not click unknown links"],
            "family_forward_message": "⚠️ Safety Tip: Never trust or forward incomplete or unverified messages. Always verify directly on official apps. Report suspected fraud on 1930, cybercrime.gov.in, or Chakshu (sancharsaathi.gov.in). — EnfoldAI",
            "carousel_slides": [
                {"slide_number": 1, "role": "Hook", "headline": "Pause Before You Tap", "body": "Unclear messages need a second check", "visual_cue": "alert"},
                {"slide_number": 2, "role": "Context", "headline": "Need Full Details", "body": "Short messages can hide risky links", "visual_cue": "shield"},
                {"slide_number": 3, "role": "Tactic", "headline": "Do Not Rush", "body": "Verify sender through official channels first", "visual_cue": "lock"},
                {"slide_number": 4, "role": "Sign 1", "headline": "Check The Sender", "body": "Unknown numbers are not official support", "visual_cue": "phone"},
                {"slide_number": 5, "role": "Sign 2", "headline": "Guard Your PIN", "body": "Never share OTP or UPI PIN", "visual_cue": "bolt"},
                {"slide_number": 6, "role": "Action", "headline": "Ask Before Acting", "body": "Share full screenshot to analyze safely", "visual_cue": "check"},
                {"slide_number": 7, "role": "Official Help", "headline": "Report: Call 1930", "body": "cybercrime.gov.in or Chakshu on sancharsaathi.gov.in", "visual_cue": "helpline"},
            ],
            "poster_content": {
                "headline": "PAUSE BEFORE YOU TAP",
                "subheadline": "Do not trust unclear or unverified messages",
                "warning_signs": ["Unknown sender or unverified link", "Urgency without clear details", "Requests for OTP, PIN, or money"],
                "action_text": "Verify on official apps only",
                "official_help_line": "1930 | cybercrime.gov.in | Chakshu (sancharsaathi.gov.in)",
            },
            "reel_scenes": [
                {"scene_number": 1, "duration_seconds": 2.5, "title": "Hook", "caption": "Wait! Check before you trust", "narration": "Stop! Before you reply to an unclear message, take ten seconds to check.", "visual_cue": "alert"},
                {"scene_number": 2, "duration_seconds": 4.5, "title": "Context", "caption": "Not enough info to trust safely", "narration": "Short or vague texts do not give enough proof that the sender is genuine.", "visual_cue": "shield"},
                {"scene_number": 3, "duration_seconds": 5.0, "title": "Protect", "caption": "Never share OTP or PIN", "narration": "Never click unverified links or share your OTP or UPI PIN with anyone.", "visual_cue": "lock"},
                {"scene_number": 4, "duration_seconds": 5.0, "title": "Verify", "caption": "Use official apps to confirm", "narration": "Always open the official app or website yourself to verify.", "visual_cue": "phone"},
                {"scene_number": 5, "duration_seconds": 5.0, "title": "Help", "caption": "Call 1930 | cybercrime.gov.in", "narration": "Report suspected fraud calls or messages on Chakshu or call 1930.", "visual_cue": "helpline"},
            ],
        }

    # Build rich, tailored Hindi / Tamil / English packs for detected scam profile
    return _build_profile_payload(profile, category, sanitized_text, language, audience)


def _build_profile_payload(
    profile: str,
    category: str,
    sanitized_text: str,
    language: str,
    audience: str,
) -> dict[str, Any]:
    clue_urgency = _find_clue(
        sanitized_text,
        ["today", "tonight", "urgent", "immediately", "24", "30 min", "9:30", "block", "disconnect", "suspend", "last chance"],
        "Threatens immediate penalty, blocking, or disconnection.",
    )
    clue_payment_or_link = _find_clue(
        sanitized_text,
        ["hxxp", "redacted", "fee", "deposit", "otp", "pin", "qr", "upi", "call", "click", "link"],
        "Asks to click an external link, call a private number, or send money/OTP.",
    )
    clue_impersonation = _find_clue(
        sanitized_text,
        ["bank", "sbi", "hdfc", "electricity", "board", "police", "cbi", "hr", "amazon", "gov", "kyc", "officer"],
        "Claims to represent a trusted bank, utility, employer, or government body.",
    )

    if language == "hi":
        templates_hi = {
            "electricity": {
                "scam_name": "फर्जी बिजली बिल और कनेक्शन काटने की धमकी",
                "hook": "रात 9:30 बजे बिजली कटने का SMS? सावधान, यह ठगी है!",
                "summary": "ठग बिजली विभाग के नाम पर फर्जी SMS भेजकर तुरंत लाइन कटने का डर दिखाते हैं। वे दिए गए अनजान नंबर पर कॉल या नकली लिंक से पैसे ठगते हैं।",
                "tactic": "तुरंत बिजली कटने का डर दिखाकर बिना सोचे पैसे या ऐप डाउनलोड करवाना",
                "emotion": "डर और जल्दबाज़ी",
                "signs": [
                    ("तुरंत कनेक्शन कटने की धमकी", clue_urgency, "असली बिजली बोर्ड कभी एक SMS पर तुरंत रात में बिजली नहीं काटता।"),
                    ("निजी मोबाइल नंबर या अनजान लिंक", clue_payment_or_link, "सरकारी बिजली कंपनी व्यक्तिगत नंबर पर कॉल करने या फर्जी लिंक खोलने को नहीं कहती।"),
                    ("अधूरा या फर्जी बिल विवरण", clue_impersonation, "इसमें आपका सही कंज्यूमर नंबर या आधिकारिक वेबसाइट नहीं होती।"),
                ],
                "risks": ["बैंक खाते से पैसे कटना", "स्क्रीन-शेयरिंग ऐप से पूरा फोन हैक होना"],
                "actions": ["दिए गए नंबर पर कॉल न करें", "अपना बिजली ऐप या आधिकारिक वेबसाइट खोलकर बिल जांचें", "परिवार के बड़ों को तुरंत बताएं"],
                "forward": "⚠️ परिवार अलर्ट: 'आज रात बिजली कट जाएगी' वाले SMS से सावधान! यह फ्रॉड है। किसी अनजान नंबर पर कॉल या लिंक पर क्लिक न करें। हमेशा आधिकारिक बिजली ऐप से बिल जांचें। ठगी होने पर तुरंत 1930 पर कॉल करें या cybercrime.gov.in और चक्षु (sancharsaathi.gov.in) पर रिपोर्ट करें। — EnfoldAI",
                "slides": [
                    ("Hook", "आज रात बिजली कटेगी?", "रुकें! यह एक फर्जी ठगी SMS है", "alert"),
                    ("What", "ठगी का तरीका", "बिजली बोर्ड बनकर डर का मैसेज भेजते हैं", "bolt"),
                    ("Why", "लोग क्यों फंसते हैं", "अंधेरे और परेशानी के डर से घबरा जाते हैं", "shield"),
                    ("Sign 1", "पहला संकेत: जल्दबाज़ी", "तुरंत बिल भरने का झूठा दबाव बनाते हैं", "alert"),
                    ("Sign 2", "दूसरा संकेत: निजी नंबर", "कॉल के लिए अनजान मोबाइल नंबर देते हैं", "phone"),
                    ("Action", "सही कदम उठाएं", "सिर्फ आधिकारिक बिजली ऐप से बिल जांचें", "check"),
                    ("Official Help", "मदद: 1930 डायल करें", "cybercrime.gov.in और चक्षु पर शिकायत करें", "helpline"),
                ],
                "poster": (
                    "बिजली कटने का SMS? यह ठगी है!",
                    "अनजान नंबर पर कॉल या पेमेंट बिल्कुल न करें",
                    ["रात में कनेक्शन काटने की धमकी", "कॉल के लिए निजी मोबाइल नंबर", "फर्जी लिंक या ऐप डाउनलोड की मांग"],
                    "सिर्फ आधिकारिक बिजली ऐप से बिल जांचें",
                ),
                "reel": [
                    (2.5, "Hook", "आज रात बिजली कटने का SMS? रुकिए!", "रुकिए! क्या आपको भी आज रात बिजली कटने का मैसेज आया है? यह फ्रॉड है!"),
                    (5.0, "What", "ठग बिजली विभाग के नाम से डराते हैं", "ठग बिजली कंपनी बनकर झूठा डर दिखाते हैं ताकि आप बिना सोचे कॉल करें।"),
                    (5.5, "Signs", "निजी नंबर और तुरंत धमकी = पक्का फ्रॉड", "असली बिजली बोर्ड कभी निजी मोबाइल नंबर पर कॉल या अनजान लिंक से बिल नहीं मांगता।"),
                    (5.0, "Action", "सिर्फ आधिकारिक ऐप से जांचें", "मैसेज को ब्लॉक करें और हमेशा कंपनी के आधिकारिक ऐप पर अपना बिल चेक करें।"),
                    (5.0, "Help", "कॉल 1930 | cybercrime.gov.in", "ठगी की कोशिश की रिपोर्ट चक्षु या cybercrime.gov.in पर करें और पैसे कटें तो 1930 मिलाएं।"),
                ],
            },
            "job": {
                "scam_name": "फर्जी वर्क-फ्रॉम-होम नौकरी और फीस ठगी",
                "hook": "घर बैठे रोज़ ₹5,000? नौकरी के नाम पर पैसे न दें!",
                "summary": "ठग WhatsApp या Telegram पर आसान पार्ट-टाइम नौकरी और मोटी कमाई का लालच देते हैं। जॉइनिंग या रजिस्ट्रेशन फीस के नाम पर छोटे-बड़े पेमेंट लेकर गायब हो जाते हैं।",
                "tactic": "बिना इंटरव्यू मोटी सैलरी का लालच और रजिस्ट्रेशन फीस की मांग",
                "emotion": "लालच और उम्मीद",
                "signs": [
                    ("नौकरी से पहले पैसे मांगना", clue_payment_or_link, "कोई भी असली कंपनी रजिस्ट्रेशन, ट्रेनिंग या किट के नाम पर पैसे नहीं लेती।"),
                    ("जल्दी सीट भरने का दबाव", clue_urgency, "ठग तुरंत फीस भरने का दबाव डालते हैं ताकि आप जांच न कर सकें।"),
                    ("बड़ी कंपनी का नकली नाम", clue_impersonation, "वे बिना आधिकारिक कंपनी ईमेल के WhatsApp या Telegram से बात करते हैं।"),
                ],
                "risks": ["रजिस्ट्रेशन और टास्क के नाम पर लाखों का नुकसान", "बैंक और ID दस्तावेज़ों का गलत इस्तेमाल"],
                "actions": ["नौकरी के लिए कभी एक रुपया भी न दें", "कंपनी के आधिकारिक करियर पेज पर जांचें", "ऐसे नंबर को तुरंत रिपोर्ट करें"],
                "forward": "⚠️ जॉब अलर्ट: घर बैठे आसान काम और रोज़ हज़ारों कमाने वाले मैसेज से सावधान! असली नौकरी कभी रजिस्ट्रेशन या डिपॉजिट फीस नहीं मांगती। किसी को पैसे न भेजें। ठगी होने पर तुरंत 1930 पर कॉल करें या cybercrime.gov.in और चक्षु (sancharsaathi.gov.in) पर रिपोर्ट करें। — EnfoldAI",
                "slides": [
                    ("Hook", "घर बैठे मोटी कमाई?", "फीस मांगने वाली नौकरी फर्जी है!", "alert"),
                    ("What", "कैसे होती है ठगी", "आसान काम का लालच देकर पैसे मांगते हैं", "bolt"),
                    ("Why", "लोग क्यों फंसते हैं", "जल्दी और आसान कमाई का भरोसा कर लेते हैं", "shield"),
                    ("Sign 1", "रजिस्ट्रेशन फीस की मांग", "असली कंपनी नौकरी देने के पैसे नहीं लेती", "lock"),
                    ("Sign 2", "बिना इंटरव्यू ऑफर", "WhatsApp पर तुरंत ऑफर लेटर भेज देते हैं", "phone"),
                    ("Action", "एक रुपया भी न दें", "आधिकारिक करियर वेबसाइट से ही जांच करें", "check"),
                    ("Official Help", "मदद: 1930 डायल करें", "cybercrime.gov.in और चक्षु पर रिपोर्ट करें", "helpline"),
                ],
                "poster": (
                    "फीस मांगने वाली नौकरी फर्जी है!",
                    "वर्क-फ्रॉम-होम ऑफर के नाम पर पैसे न भेजें",
                    ["रजिस्ट्रेशन या ट्रेनिंग फीस की मांग", "बिना इंटरव्यू रोज़ हज़ारों की गारंटी", "Telegram या अनजान WhatsApp से ऑफर"],
                    "नौकरी के लिए कभी पैसे न दें",
                ),
                "reel": [
                    (2.5, "Hook", "घर बैठे मोटी कमाई? सावधान!", "रुकिए! अगर कोई नौकरी देने से पहले फीस मांग रहा है, तो वह सौ प्रतिशत फ्रॉड है।"),
                    (5.0, "What", "आसान काम और मोटी सैलरी का जाल", "ठग पार्ट-टाइम काम का लालच देकर आपसे रजिस्ट्रेशन या टास्क के नाम पर पैसे लेते हैं।"),
                    (5.5, "Signs", "असली कंपनी कभी फीस नहीं लेती", "बिना इंटरव्यू ऑफर लेटर और Telegram पर पेमेंट मांगना सबसे बड़ा खतरा है।"),
                    (5.0, "Action", "कंपनी की असली वेबसाइट जांचें", "कभी एडवांस पैसे न दें और कंपनी के आधिकारिक पोर्टल पर नौकरी की पुष्टि करें।"),
                    (5.0, "Help", "1930 और cybercrime.gov.in", "ठगी होने पर तुरंत 1930 पर कॉल करें और चक्षु या cybercrime.gov.in पर शिकायत करें।"),
                ],
            },
            "kyc": {
                "scam_name": "फर्जी बैंक KYC अपडेट और OTP ठगी",
                "hook": "बैंक खाता बंद होने का मैसेज? लिंक और OTP हरगिज़ न दें!",
                "summary": "ठग बैंक अधिकारी बनकर SMS भेजते हैं कि KYC न करने पर खाता या कार्ड बंद हो जाएगा। वे नकली लिंक या कॉल के ज़रिए आपका OTP और पिन चुरा लेते हैं।",
                "tactic": "खाता ब्लॉक होने का डर दिखाकर लिंक पर क्लिक और OTP साझा करवाना",
                "emotion": "डर और घबराहट",
                "signs": [
                    ("खाता तुरंत बंद होने की चेतावनी", clue_urgency, "बैंक कभी अनजान लिंक से 24 घंटे में KYC करने की धमकी नहीं देता।"),
                    ("संदिग्ध नकली बैंक लिंक या OTP मांग", clue_payment_or_link, "असली बैंक कभी SMS में लिंक या फोन पर OTP नहीं पूछता।"),
                    ("नकली बैंक पहचान का इस्तेमाल", clue_impersonation, "लिंक का पता बैंक की असली वेबसाइट से अलग होता है।"),
                ],
                "risks": ["मिनटों में बैंक खाता खाली होना", "नेटबैंकिंग और कार्ड का पूरा नियंत्रण खोना"],
                "actions": ["SMS में आए किसी भी लिंक को न खोलें", "OTP, CVV या PIN किसी को न बताएं", "सीधे बैंक शाखा या आधिकारिक ऐप पर जाएं"],
                "forward": "⚠️ बैंक सुरक्षा अलर्ट: 'आपका KYC पूरा नहीं है, खाता बंद होगा' जैसे SMS से सावधान! बैंक कभी लिंक भेजकर OTP नहीं मांगता। ऐसे लिंक पर क्लिक न करें। गलती से पैसे कटें तो तुरंत 1930 पर कॉल करें और cybercrime.gov.in या चक्षु (sancharsaathi.gov.in) पर रिपोर्ट करें। — EnfoldAI",
                "slides": [
                    ("Hook", "बैंक खाता बंद होगा?", "यह KYC मैसेज एक बड़ा फ्रॉड है!", "alert"),
                    ("What", "क्या करते हैं ठग", "बैंक बनकर नकली लिंक से OTP चुराते हैं", "bolt"),
                    ("Why", "क्यों फंसते हैं लोग", "खाता बंद होने के डर से घबरा जाते हैं", "shield"),
                    ("Sign 1", "लिंक से KYC मांगना", "बैंक कभी SMS लिंक से KYC नहीं कराता", "lock"),
                    ("Sign 2", "OTP या पिन पूछना", "कोई बैंक कर्मचारी कभी OTP नहीं मांगता", "phone"),
                    ("Action", "सिर्फ बैंक ऐप खोलें", "सीधे बैंक शाखा या आधिकारिक ऐप इस्तेमाल करें", "check"),
                    ("Official Help", "तुरंत 1930 डायल करें", "cybercrime.gov.in और चक्षु पर शिकायत करें", "helpline"),
                ],
                "poster": (
                    "फर्जी KYC लिंक? खाता खाली हो सकता है!",
                    "बैंक कभी SMS लिंक या फोन पर OTP नहीं मांगता",
                    ["24 घंटे में खाता बंद करने की धमकी", "नकली बैंक वेबसाइट का लिंक", "कॉल या फॉर्म में OTP/PIN की मांग"],
                    "सिर्फ बैंक की शाखा या आधिकारिक ऐप से जांचें",
                ),
                "reel": [
                    (2.5, "Hook", "बैंक KYC बंद? लिंक न खोलें!", "रुकिए! क्या आपके पास भी KYC न करने पर बैंक खाता बंद होने का SMS आया है?"),
                    (5.0, "What", "नकली लिंक से OTP चुराने का जाल", "ठग बैंक के नाम पर नकली लिंक भेजते हैं और आपका OTP या कार्ड पिन मांगते हैं।"),
                    (5.5, "Signs", "बैंक कभी फोन पर OTP नहीं मांगता", "खाता बंद होने की धमकी और अनजान लिंक इस ठगी की सबसे बड़ी पहचान है।"),
                    (5.0, "Action", "सिर्फ आधिकारिक बैंक ऐप खोलें", "SMS लिंक डिलीट करें और सीधे अपने बैंक के आधिकारिक ऐप या ब्रांच में जाएं।"),
                    (5.0, "Help", "1930 | cybercrime.gov.in", "अगर OTP चला जाए या पैसे कटें तो बिना देर किए 1930 पर कॉल करें और cybercrime.gov.in पर रिपोर्ट करें।"),
                ],
            },
        }
        chosen = templates_hi.get(profile, templates_hi["kyc"])
        if profile not in templates_hi:
            if profile == "digital_arrest":
                chosen["scam_name"] = "फर्जी 'डिजिटल अरेस्ट' और पुलिस कॉल ठगी"
                chosen["hook"] = "पुलिस या CBI वीडियो कॉल पर डराए? कोई 'डिजिटल अरेस्ट' नहीं होता!"
                chosen["summary"] = "ठग पुलिस, CBI या कस्टम्स अधिकारी बनकर वीडियो कॉल करते हैं और फर्जी केस में फंसाने की धमकी देकर पैसे ट्रांसफर करवाते हैं।"
            elif profile == "upi":
                chosen["scam_name"] = "फर्जी UPI पेमेंट और QR कोड ठगी"
                chosen["hook"] = "पैसे पाने के लिए UPI पिन नहीं डालना पड़ता! सावधान रहें!"
                chosen["summary"] = "ठग पैसे भेजने का झांसा देकर QR कोड स्कैन करवाते हैं या UPI कलेक्ट रिक्वेस्ट भेजते हैं, जिससे पैसे आने के बजाय आपके खाते से कट जाते हैं।"
            elif profile == "lottery":
                chosen["scam_name"] = "फर्जी लॉटरी और इनाम ठगी"
                chosen["hook"] = "बिना खेले करोड़ों की लॉटरी? टैक्स के नाम पर पैसे न दें!"
                chosen["summary"] = "ठग बड़ा इनाम जीतने का झांसा देकर प्रोसेसिंग फीस या टैक्स के नाम पर पैसे ठगते हैं।"
            elif profile == "investment":
                chosen["scam_name"] = "फर्जी निवेश और दोगुने मुनाफे की ठगी"
                chosen["hook"] = "पैसे दोगुने करने की गारंटी? यह पक्का निवेश फ्रॉड है!"
                chosen["summary"] = "ठग शेयर बाज़ार या क्रिप्टो में पक्के मुनाफे का लालच देकर नकली ऐप में पैसे जमा करवाते हैं।"

        return _assemble_dict(
            chosen, category, audience, language,
            "1930 | cybercrime.gov.in | चक्षु (sancharsaathi.gov.in)",
        )

    if language == "ta":
        templates_ta = {
            "electricity": {
                "scam_name": "போலி மின்சார கட்டண இணைப்பு துண்டிப்பு மோசடி",
                "hook": "இன்று இரவு மின்சாரம் துண்டிக்கப்படும் SMS? இது மோசடி!",
                "summary": "மின்சார வாரியம் போல நடித்து உடனே இணைப்பு துண்டிக்கப்படும் என மிரட்டி, தெரியாத எண்ணில் அழைக்கவோ போலி லிங்கை கிளிக் செய்யவோ சொல்கிறார்கள்.",
                "tactic": "பயம் மற்றும் அவசரம் மூலம் பணம் பறித்தல்",
                "emotion": "பயம் மற்றும் அவசரம்",
                "signs": [
                    ("உடனடி மின் துண்டிப்பு மிரட்டல்", clue_urgency, "அரசு மின்வாரியம் ஒரு SMS மூலம் இரவில் உடனே இணைப்பை துண்டிக்காது."),
                    ("தனிப்பட்ட மொபைல் எண் அல்லது லிங்க்", clue_payment_or_link, "அதிகாரப்பூர்வ வாரியம் தனிப்பட்ட எண்ணில் பேசச் சொல்லாது."),
                    ("போலி அடையாள பயன்பாடு", clue_impersonation, "அதிகாரப்பூர்வ இணையதளம் அல்லது நுகர்வோர் எண் இதில் இருக்காது."),
                ],
                "risks": ["வங்கி கணக்கிலிருந்து பணம் திருடப்படுதல்", "போன் கட்டுப்பாட்டை இழத்தல்"],
                "actions": ["தெரியாத எண்ணிற்கு அழைக்காதீர்கள்", "அதிகாரப்பூர்வ மின்வாரிய செயலியில் சரிபார்க்கவும்", "குடும்பத்தினருக்கு தெரியப்படுத்தவும்"],
                "forward": "⚠️ குடும்ப எச்சரிக்கை: 'இன்று இரவு மின்சாரம் துண்டிக்கப்படும்' என்ற SMS-ஐ நம்பாதீர்கள்! இது மோசடி. எந்த லிங்கையும் கிளிக் செய்யாதீர்கள். பணம் இழந்தால் உடனே 1930 அழைக்கவும் அல்லது cybercrime.gov.in மற்றும் சக்ஷு (sancharsaathi.gov.in) தளத்தில் புகாரளிக்கவும். — EnfoldAI",
                "slides": [
                    ("Hook", "இரவில் மின்சாரம் துண்டிப்பா?", "நில்லுங்கள்! இது போலி மோசடி SMS", "alert"),
                    ("What", "எப்படி ஏமாற்றுகிறார்கள்", "மின்வாரியம் போல மிரட்டி பணம் கேட்கிறார்கள்", "bolt"),
                    ("Why", "ஏன் மக்கள் ஏமாறுகிறார்கள்", "பயத்தில் அவசரமாக செயல்பட்டு விடுகிறார்கள்", "shield"),
                    ("Sign 1", "அவசர மிரட்டல்", "உடனே கட்டவில்லை என்றால் துண்டிப்போம் என்பார்கள்", "alert"),
                    ("Sign 2", "தனிப்பட்ட எண்", "அதிகாரப்பூர்வமற்ற மொபைல் எண் கொடுப்பார்கள்", "phone"),
                    ("Action", "சரியான வழி", "அதிகாரப்பூர்வ செயலியில் மட்டுமே சரிபார்க்கவும்", "check"),
                    ("Official Help", "உதவி: 1930 அழைக்கவும்", "cybercrime.gov.in & சக்ஷு தளத்தில் புகார் செய்யுங்கள்", "helpline"),
                ],
                "poster": (
                    "மின் இணைப்பு துண்டிப்பு SMS? இது மோசடி!",
                    "தெரியாத எண்ணிற்கு அழைக்கவோ பணம் அனுப்பவோ வேண்டாம்",
                    ["இரவில் இணைப்பு துண்டிப்பு மிரட்டல்", "தனிப்பட்ட மொபைல் எண் / போலி லிங்க்", "அதிகாரப்பூர்வ பில் விவரம் இல்லை"],
                    "அதிகாரப்பூர்வ செயலியில் மட்டுமே சரிபார்க்கவும்",
                ),
                "reel": [
                    (2.5, "Hook", "மின்சாரம் துண்டிக்கப்படும் SMS? நில்லுங்கள்!", "நில்லுங்கள்! இன்று இரவு மின்சாரம் துண்டிக்கப்படும் என SMS வந்ததா? அது மோசடி!"),
                    (5.0, "What", "பயம் காட்டி பணம் பறிக்கும் தந்திரம்", "மின்வாரியம் போல மிரட்டி உங்களை தெரியாத எண்ணிற்கு அழைக்க வைக்கிறார்கள்."),
                    (5.5, "Signs", "தனிப்பட்ட எண் மற்றும் அவசரம் = மோசடி", "அரசு மின்வாரியம் ஒருபோதும் தனிப்பட்ட எண்ணில் பேசவோ லிங்க் கிளிக் செய்யவோ சொல்லாது."),
                    (5.0, "Action", "அதிகாரப்பூர்வ செயலியில் பாருங்கள்", "அந்த செய்தியை டெலிட் செய்து அதிகாரப்பூர்வ செயலியில் பில் சரிபார்க்கவும்."),
                    (5.0, "Help", "1930 | cybercrime.gov.in", "மோசடி புகார்களுக்கு 1930 அழைக்கவும் அல்லது cybercrime.gov.in மற்றும் சக்ஷுவில் புகாரளிக்கவும்."),
                ],
            },
        }
        chosen = templates_ta.get(profile)
        if chosen is None:
            # Generic natural Tamil template adapted with category
            chosen = {
                "scam_name": f"சந்தேகத்திற்குரிய {category} எச்சரிக்கை",
                "hook": "அவசரமாக பணம், OTP அல்லது லிங்க் கேட்டால் நில்லுங்கள்!",
                "summary": "மோசடியாளர்கள் நம்பிக்கையான நிறுவனம் போல நடித்து பயம் அல்லது ஆசை மூலம் உங்கள் பணம் அல்லது OTP தகவலை பெற முயற்சிக்கிறார்கள்.",
                "tactic": "பயம், அவசரம் அல்லது பெரிய லாப ஆசை காட்டி ஏமாற்றுதல்",
                "emotion": "பயம் மற்றும் அவசரம்",
                "signs": [
                    ("அவசர நடவடிக்கை மிரட்டல்", clue_urgency, "சட்டபூர்வமான நிறுவனங்கள் உடனடி அபராதம் என மிரட்டாது."),
                    ("போலி லிங்க் அல்லது பணம்/OTP கோரிக்கை", clue_payment_or_link, "OTP, PIN அல்லது முன் கட்டணம் கேட்பது மோசடி அடையாளம்."),
                    ("நம்பிக்கையான நிறுவனத்தின் போலி பெயர்", clue_impersonation, "அதிகாரப்பூர்வ தளத்தில் சரிபார்க்காமல் நம்ப வேண்டாம்."),
                ],
                "risks": ["வங்கி பண இழப்பு", "தனிப்பட்ட விவரங்கள் திருட்டு"],
                "actions": ["எந்த லிங்கையும் கிளிக் செய்யாதீர்கள்", "OTP அல்லது UPI PIN பகிராதீர்கள்", "அதிகாரப்பூர்வ செயலியில் உறுதி செய்யவும்"],
                "forward": "⚠️ குடும்ப எச்சரிக்கை: அவசரமாக பணம், கட்டணம் அல்லது OTP கேட்கும் எந்த SMS, WhatsApp செய்தியையும் நம்பாதீர்கள். அதிகாரப்பூர்வ செயலியில் சரிபார்க்கவும். சந்தேகம் இருந்தால் 1930 அழைக்கவும் அல்லது cybercrime.gov.in மற்றும் சக்ஷு (sancharsaathi.gov.in) தளத்தில் புகாரளிக்கவும். — EnfoldAI",
                "slides": [
                    ("Hook", "நில்லுங்கள்! இது மோசடியா?", "அவசர செய்திகளை நம்பும் முன் யோசியுங்கள்", "alert"),
                    ("What", "என்ன நடக்கிறது", "நம்பிக்கையான பெயரில் ஏமாற்ற முயற்சி", "bolt"),
                    ("Why", "ஏன் சிக்கிக்கொள்கிறோம்", "பயம் அல்லது ஆசையால் அவசரப்படுகிறோம்", "shield"),
                    ("Sign 1", "அவசர மிரட்டல்", "உடனே செய்ய வேண்டும் என அழுத்தம்", "alert"),
                    ("Sign 2", "OTP / பணம் கோரிக்கை", "உண்மை நிறுவனங்கள் OTP அல்லது கட்டணம் கேட்காது", "lock"),
                    ("Action", "பாதுகாப்பாக இருங்கள்", "அதிகாரப்பூர்வ செயலி மூலம் மட்டும் உறுதிப்படுத்துங்கள்", "check"),
                    ("Official Help", "உதவி: 1930 அழைக்கவும்", "cybercrime.gov.in மற்றும் சக்ஷுவில் புகாரளிக்கவும்", "helpline"),
                ],
                "poster": (
                    "அவசர செய்தி? இது மோசடியாக இருக்கலாம்!",
                    "OTP, UPI PIN அல்லது பணம் அனுப்பும் முன் சரிபார்க்கவும்",
                    ["உடனடி அபராதம் அல்லது கணக்கு முடக்க மிரட்டல்", "போலி இணையதள லிங்க் அல்லது கட்டண கோரிக்கை", "அதிகாரப்பூர்வ செயலியில் உறுதி செய்யாத தகவல்"],
                    "அதிகாரப்பூர்வ செயலி அல்லது எண்ணில் உறுதி செய்யவும்",
                ),
                "reel": [
                    (2.5, "Hook", "நில்லுங்கள்! OTP, பணம் பகிராதீர்கள்!", "நில்லுங்கள்! அவசரமாக பணம் அல்லது OTP கேட்கும் செய்தி வந்தால் எச்சரிக்கை!"),
                    (5.0, "What", "போலி பெயரில் ஏமாற்றும் முயற்சி", "மோசடியாளர்கள் வங்கி, மின்வாரியம் அல்லது வேலை தருபவர் போல நடித்து ஏமாற்றுகிறார்கள்."),
                    (5.5, "Signs", "அவசரம் + லிங்க் + OTP = மோசடி", "உடனடி மிரட்டலும் போலி லிங்கும் இந்த மோசடியின் முக்கிய அறிகுறிகள்."),
                    (5.0, "Action", "அதிகாரப்பூர்வ செயலியில் சரிபாருங்கள்", "எந்த லிங்கையும் தொடாதீர்கள்; நேரடியாக அதிகாரப்பூர்வ செயலியில் பாருங்கள்."),
                    (5.0, "Help", "1930 | cybercrime.gov.in", "உடனே 1930 அழைக்கவும்; cybercrime.gov.in மற்றும் சக்ஷுவில் புகாரளிக்கவும்."),
                ],
            }
        return _assemble_dict(
            chosen, category, audience, language,
            "1930 | cybercrime.gov.in | சக்ஷு (sancharsaathi.gov.in)",
        )

    # English templates
    templates_en = {
        "electricity": {
            "scam_name": "Fake Electricity Bill Disconnection Scam",
            "hook": "Power cut tonight at 9:30 PM? Stop — it's a scam!",
            "summary": "Scammers send urgent SMS or WhatsApp alerts pretending to be your electricity board. They scare you into calling a private phone number or clicking a fake payment link.",
            "tactic": "Threatening an immediate overnight power cut to force a panic call or payment.",
            "emotion": "Fear & Panic",
            "signs": [
                ("Threat of same-night disconnection", clue_urgency, "Official electricity boards never threaten sudden disconnection via an informal SMS."),
                ("Private phone number or fake link", clue_payment_or_link, "Utilities ask you to check your official app or bill portal, not a random mobile number."),
                ("Impersonates electricity department", clue_impersonation, "Uses authority branding without your verified consumer account details."),
            ],
            "risks": ["Direct money loss via fake UPI/card links", "Phone takeover if told to install remote support apps"],
            "actions": ["Do not call the number in the SMS", "Check your bill only on your official electricity app", "Warn parents and elders at home"],
            "forward": "⚠️ Family Alert: Beware of SMS claiming 'Your electricity will be disconnected tonight.' This is a scam! Never call the random number or tap the link. Always check your official electricity app. If money is lost, call 1930 immediately or report on cybercrime.gov.in and Chakshu (sancharsaathi.gov.in). — EnfoldAI",
            "slides": [
                ("Hook", "Power Cut Tonight?", "Stop! That urgent SMS is a scam", "alert"),
                ("What", "How It Works", "Scammers pretend to be your electricity board", "bolt"),
                ("Why", "Why People Fall", "Fear of losing power makes people rush", "shield"),
                ("Sign 1", "Urgent Night Threat", "Real boards never disconnect on one SMS", "alert"),
                ("Sign 2", "Private Phone Number", "Official bills never ask for random calls", "phone"),
                ("Action", "Check Official App", "Verify bill only inside your official portal", "check"),
                ("Official Help", "Dial 1930 Immediately", "Report at cybercrime.gov.in & Chakshu", "helpline"),
            ],
            "poster": (
                "POWER CUT TONIGHT SMS? IT'S A SCAM!",
                "Never call private numbers or tap links in bill alerts",
                ["Threatens sudden disconnection tonight", "Gives a private mobile number or fake link", "Lacks verified consumer account details"],
                "Check bills ONLY in your official electricity app",
            ),
            "reel": [
                (2.5, "Hook", "Power cut tonight? Stop — it's fake!", "Stop! Got an SMS saying your electricity will be cut tonight? Don't panic — it's a scam!"),
                (5.0, "What", "Fake electricity board scare tactic", "Scammers pose as your power company to scare you into calling a private number."),
                (5.5, "Signs", "Same-night threat + random number = fraud", "Real electricity boards never ask you to pay through a personal number or unknown link."),
                (5.0, "Action", "Verify inside your official app", "Delete the message and check your bill status directly on the official power app."),
                (5.0, "Help", "Call 1930 | cybercrime.gov.in", "Report scam texts on Chakshu or cybercrime.gov.in, and call 1930 immediately if money was sent."),
            ],
        },
        "job": {
            "scam_name": "Fake Work-From-Home Job & Registration Fee Scam",
            "hook": "Earn ₹5,000 daily from home? Never pay for a job!",
            "summary": "Scammers lure job seekers on WhatsApp or Telegram with easy work-from-home tasks and high daily pay. Once hooked, they demand a registration, training, or deposit fee and vanish.",
            "tactic": "Promising unrealistic daily income with zero interview, then demanding upfront fees.",
            "emotion": "Hope & Greed",
            "signs": [
                ("Asks for registration or deposit fee", clue_payment_or_link, "Genuine employers pay you for work — they never charge fees to give you a job."),
                ("Artificial deadline to pay", clue_urgency, "Pushes you to pay quickly before checking if the offer is real."),
                ("Unofficial chat hiring", clue_impersonation, "Uses well-known brand names on WhatsApp or Telegram instead of official company emails."),
            ],
            "risks": ["Loss of registration and escalating 'task' deposits", "Misuse of uploaded Aadhaar, PAN, or bank details"],
            "actions": ["Never pay any fee to get a job", "Verify openings on the company's official career page", "Block and report the sender"],
            "forward": "⚠️ Job Scam Alert: Watch out for WhatsApp or Telegram messages offering ₹3,000–₹8,000/day for simple tasks! Genuine companies NEVER ask for registration or security fees. Never pay money for a job. Report scams on Chakshu (sancharsaathi.gov.in), cybercrime.gov.in, or call 1930. — EnfoldAI",
            "slides": [
                ("Hook", "Paid To Like Videos?", "If a job asks fees, it's fake!", "alert"),
                ("What", "The Fee Trap", "Easy money promises hide upfront deposit demands", "bolt"),
                ("Why", "Why People Fall", "High daily pay makes the offer tempting", "shield"),
                ("Sign 1", "Upfront Fee Demand", "Real employers never charge joining fees", "lock"),
                ("Sign 2", "Chat-Only Hiring", "No proper interview, only Telegram or WhatsApp", "phone"),
                ("Action", "Never Pay To Work", "Verify jobs only on official company websites", "check"),
                ("Official Help", "Dial 1930 For Help", "Report at cybercrime.gov.in & Chakshu", "helpline"),
            ],
            "poster": (
                "NEVER PAY A FEE TO GET A JOB!",
                "Work-from-home offers asking deposits are scams",
                ["Demands registration, training, or deposit fee", "Promises unrealistic daily pay without interview", "Contacts only via Telegram or random WhatsApp"],
                "Verify openings ONLY on official company portals",
            ),
            "reel": [
                (2.5, "Hook", "Easy daily pay? Don't pay a rupee!", "Wait! If a work-from-home offer asks you for a registration fee, walk away right now!"),
                (5.0, "What", "High pay bait, then fee trap", "Scammers promise thousands per day for easy clicks, then ask for deposits to unlock payouts."),
                (5.5, "Signs", "Genuine jobs pay you — never charge", "No real company hires only on Telegram without an interview and asks for money."),
                (5.0, "Action", "Check official career pages only", "Never transfer money for a job and verify offers on the company's real website."),
                (5.0, "Help", "Call 1930 | cybercrime.gov.in", "If you paid money, call 1930 right away and report the number on cybercrime.gov.in or Chakshu."),
            ],
        },
        "kyc": {
            "scam_name": "Fake Bank KYC Update & OTP Scam",
            "hook": "Bank account blocked today? Never tap KYC links or share OTP!",
            "summary": "Scammers send fake bank alerts warning that your account or card will be blocked unless you update KYC immediately. Their link or caller steals your OTP, PIN, or netbanking login.",
            "tactic": "Creating panic about an account freeze to steal OTPs and banking credentials.",
            "emotion": "Fear & Panic",
            "signs": [
                ("Account freeze threat", clue_urgency, "Banks do not freeze accounts instantly via an unverified SMS deadline."),
                ("Asks to click link or share OTP", clue_payment_or_link, "No bank ever asks for OTP, PIN, CVV, or KYC via a random SMS link."),
                ("Fake bank identity", clue_impersonation, "The domain or caller pretends to be your bank without official verification."),
            ],
            "risks": ["Instant unauthorized transfers from your bank account", "Compromised debit card or UPI access"],
            "actions": ["Never click KYC links in SMS or WhatsApp", "Never share OTP, PIN, or CVV with anyone", "Visit your bank branch or official banking app"],
            "forward": "⚠️ Bank Safety Alert: Ignore SMS saying 'Update KYC today or your bank account will be blocked.' Banks NEVER send KYC links or ask for OTP on calls. Always use your official bank app. If cheated, call 1930 immediately or report on cybercrime.gov.in and Chakshu (sancharsaathi.gov.in). — EnfoldAI",
            "slides": [
                ("Hook", "Account Blocked Today?", "Stop! Fake KYC links steal your money", "alert"),
                ("What", "The KYC Trap", "Fake bank texts steal OTP and PIN", "bolt"),
                ("Why", "Why People Fall", "Fear of losing bank access causes panic", "shield"),
                ("Sign 1", "SMS KYC Link", "Banks never update KYC via random links", "lock"),
                ("Sign 2", "Asking For OTP", "No bank staff ever asks your OTP", "phone"),
                ("Action", "Use Official Bank App", "Visit your branch or official app directly", "check"),
                ("Official Help", "Call 1930 Immediately", "Report at cybercrime.gov.in & Chakshu", "helpline"),
            ],
            "poster": (
                "FAKE KYC LINK? PROTECT YOUR OTP!",
                "Banks NEVER send SMS links to block your account",
                ["Threatens account freeze within 24 hours", "Asks you to tap an unverified KYC link", "Requests OTP, PIN, CVV, or netbanking login"],
                "Check KYC ONLY in your official bank app or branch",
            ),
            "reel": [
                (2.5, "Hook", "Account blocked? Never tap KYC links!", "Stop! Got a text saying your bank account will be blocked today without KYC? It's a trap!"),
                (5.0, "What", "Fake links built to steal OTPs", "Scammers send lookalike bank links that steal your login, PIN, and OTP in seconds."),
                (5.5, "Signs", "Banks never ask OTP or link KYC", "Urgent freeze threats and suspicious website links are classic red flags."),
                (5.0, "Action", "Open your real banking app instead", "Never tap links in messages — always open your bank's official app or visit the branch."),
                (5.0, "Help", "Call 1930 | cybercrime.gov.in", "Shared an OTP or lost money? Call 1930 immediately and report on cybercrime.gov.in or Chakshu."),
            ],
        },
    }

    chosen = templates_en.get(profile)
    if chosen is None:
        title_map = {
            "digital_arrest": ("Fake 'Digital Arrest' & Police Call Scam", "Police on video call? 'Digital Arrest' is 100% fake!"),
            "upi": ("Fake UPI Payment & QR Code Scam", "You NEVER enter a UPI PIN to receive money!"),
            "lottery": ("Fake Lottery & Prize Money Scam", "Won a lottery you never entered? Never pay fees!"),
            "investment": ("Fake High-Return Investment Scam", "Guaranteed double returns? Walk away — it's a scam!"),
            "generic_phishing": ("Suspicious Phishing & Impersonation Alert", "Pause before tapping unknown links or sharing details!"),
        }
        s_name, s_hook = title_map.get(profile, title_map["generic_phishing"])
        chosen = {
            "scam_name": s_name,
            "hook": s_hook,
            "summary": "Scammers impersonate trusted officials, brands, or payers and use urgency or tempting rewards to trick victims into sending money or sharing OTPs/PINs.",
            "tactic": "Urgency, authority fear, or too-good-to-be-true promises",
            "emotion": "Fear or Greed",
            "signs": [
                ("Creates urgent pressure", clue_urgency, "Scammers rush you so you don't pause to verify with family or official sources."),
                ("Suspicious link, QR, or money demand", clue_payment_or_link, "Legitimate agencies never demand instant UPI transfers, QR scans, or OTPs."),
                ("Unverified official identity", clue_impersonation, "Uses trusted names without verifiable official channels."),
            ],
            "risks": ["Unauthorized financial loss", "Identity or account compromise"],
            "actions": ["Stop and hang up or ignore the message", "Verify independently via official websites", "Never scan a QR or enter UPI PIN to receive money"],
            "forward": f"⚠️ Scam Alert: {s_hook} Real officials and banks never ask for OTP, UPI PIN, or instant transfers on calls or random links. Verify independently first. Report suspected scams on Chakshu (sancharsaathi.gov.in), cybercrime.gov.in, or call 1930 immediately if money is lost. — EnfoldAI",
            "slides": [
                ("Hook", "Wait! Is This Real?", "Urgent demands for money or OTP are traps", "alert"),
                ("What", "How It Tricks You", "Fake urgency hides a real financial trap", "bolt"),
                ("Why", "Why People Fall", "Panic or excitement stops us from checking", "shield"),
                ("Sign 1", "Artificial Urgency", "Forces instant action with zero time to think", "alert"),
                ("Sign 2", "PIN, OTP, Or Link", "Never tap links or enter PIN to receive money", "lock"),
                ("Action", "Verify Independently", "Call official numbers or check real apps", "check"),
                ("Official Help", "Dial 1930 Immediately", "Report at cybercrime.gov.in & Chakshu", "helpline"),
            ],
            "poster": (
                "PAUSE! DON'T FALL FOR URGENT SCAMS!",
                "Never share OTP, UPI PIN, or scan unknown QR codes",
                ["Creates panic or artificial 30-minute deadline", "Asks to tap unknown links or scan QR to receive money", "Claims authority without verifiable official channel"],
                "Stop, verify independently, and protect your PIN",
            ),
            "reel": [
                (2.5, "Hook", "Stop! Don't tap or pay in panic!", "Stop! Before you tap that link, scan that QR, or transfer money — take a breath!"),
                (5.0, "What", "Fake authority or reward trap", "Scammers pose as trusted agencies or buyers and push you to act immediately."),
                (5.5, "Signs", "Urgency + PIN or link = red flag", "Real officials never demand instant transfers or ask for your OTP or UPI PIN."),
                (5.0, "Action", "Verify on official channels only", "Hang up, block the sender, and verify directly through official apps or family."),
                (5.0, "Help", "Call 1930 | cybercrime.gov.in", "Report fraud attempts on Chakshu or cybercrime.gov.in, and call 1930 immediately if money was sent."),
            ],
        }

    return _assemble_dict(
        chosen, category, audience, language,
        "1930 | cybercrime.gov.in | Chakshu (sancharsaathi.gov.in)",
    )


def _assemble_dict(
    chosen: dict[str, Any],
    category: str,
    audience: str,
    language: str,
    official_line: str,
) -> dict[str, Any]:
    slides = [
        {
            "slide_number": idx + 1,
            "role": role,
            "headline": headline,
            "body": body,
            "visual_cue": cue,
        }
        for idx, (role, headline, body, cue) in enumerate(chosen["slides"])
    ]
    p_head, p_sub, p_signs, p_act = chosen["poster"]
    reel_scenes = [
        {
            "scene_number": idx + 1,
            "duration_seconds": dur,
            "title": title,
            "caption": cap,
            "narration": nar,
            "visual_cue": "helpline" if idx == 4 else ("alert" if idx == 0 else "shield"),
        }
        for idx, (dur, title, cap, nar) in enumerate(chosen["reel"])
    ]
    return {
        "scam_name": chosen["scam_name"],
        "scam_category": category,
        "classification": "Confirmed suspicious pattern",
        "confidence": 91,
        "urgency_level": "High",
        "summary": chosen["summary"],
        "hook": chosen["hook"],
        "psychological_tactic": chosen["tactic"],
        "emotion_exploited": chosen["emotion"],
        "warning_signs": [
            {"sign": s, "evidence": ev, "explanation": ex}
            for s, ev, ex in chosen["signs"]
        ],
        "target_audience": [audience],
        "potential_risks": chosen["risks"],
        "safe_actions": chosen["actions"],
        "family_forward_message": chosen["forward"],
        "carousel_slides": slides,
        "poster_content": {
            "headline": p_head,
            "subheadline": p_sub,
            "warning_signs": p_signs,
            "action_text": p_act,
            "official_help_line": official_line,
        },
        "reel_scenes": reel_scenes,
    }
