"""Central configuration and approved official guidance for Scam Studio by EnfoldAI."""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BASE_DIR.parent

load_dotenv(BASE_DIR / ".env")
load_dotenv(REPO_ROOT / ".env")

GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"

CORS_ORIGINS: list[str] = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]

MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "15"))
MAX_UPLOAD_BYTES: int = MAX_UPLOAD_SIZE_MB * 1024 * 1024

OUTPUTS_DIR: Path = BASE_DIR / "outputs"
UPLOADS_DIR: Path = OUTPUTS_DIR / "uploads"
CAMPAIGNS_DIR: Path = OUTPUTS_DIR / "campaigns"
SAMPLES_DIR: Path = REPO_ROOT / "samples"

for _dir in (OUTPUTS_DIR, UPLOADS_DIR, CAMPAIGNS_DIR, SAMPLES_DIR):
    _dir.mkdir(parents=True, exist_ok=True)

BRAND_NAME = "EnfoldAI"
STUDIO_NAME = "SCAM STUDIO"
TAGLINE = "Turn scams into awareness. Before they go viral."

SUPPORTED_LANGUAGES = {
    "en": {"label": "English", "native": "English", "tts_voice": "en-IN-NeerjaNeural"},
    "hi": {"label": "Hindi", "native": "हिन्दी", "tts_voice": "hi-IN-SwaraNeural"},
    "ta": {"label": "Tamil", "native": "தமிழ்", "tts_voice": "ta-IN-PallaviNeural"},
}

SUPPORTED_AUDIENCES = [
    "General public",
    "Students",
    "Job seekers",
    "Senior citizens",
    "Small business owners",
    "Digital payment users",
]

SCAM_CATEGORIES = [
    "UPI fraud",
    "OTP fraud",
    "Fake KYC update",
    "Electricity bill scams",
    "Fake job offers",
    "Investment scams",
    "Loan scams",
    "Phishing",
    "Fake customer support",
    "Digital arrest scams",
    "Lottery scams",
    "Courier scams",
    "Social media impersonation",
    "Fake government schemes",
    "Suspicious communication",
]

# Approved official sources ONLY — never allow LLM to invent other helplines or URLs.
OFFICIAL_GUIDANCE = {
    "helpline": {
        "number": "1930",
        "name_en": "National Cybercrime Helpline",
        "name_hi": "राष्ट्रीय साइबर क्राइम हेल्पलाइन",
        "name_ta": "தேசிய சைபர் குற்ற உதவி எண்",
        "desc_en": "Call 1930 immediately if money was sent or financial fraud is suspected.",
        "desc_hi": "पैसे कटने या वित्तीय धोखाधड़ी के शक पर तुरंत 1930 पर कॉल करें।",
        "desc_ta": "பணம் இழப்பு அல்லது நிதி மோசடி சந்தேகம் இருந்தால் உடனே 1930 அழைக்கவும்.",
    },
    "portal": {
        "url": "https://cybercrime.gov.in/",
        "display": "cybercrime.gov.in",
        "name_en": "National Cyber Crime Reporting Portal",
        "name_hi": "राष्ट्रीय साइबर अपराध रिपोर्टिंग पोर्टल",
        "name_ta": "தேசிய சைபர் குற்றப் புகார் தளம்",
        "desc_en": "File a formal cybercrime report online at cybercrime.gov.in.",
        "desc_hi": "cybercrime.gov.in पर ऑनलाइन साइबर शिकायत दर्ज करें।",
        "desc_ta": "cybercrime.gov.in இணையதளத்தில் ஆன்லைனில் புகார் பதிவு செய்யுங்கள்.",
    },
    "chakshu": {
        "url": "https://sancharsaathi.gov.in/",
        "display": "Chakshu on sancharsaathi.gov.in",
        "name_en": "Chakshu (Sanchar Saathi)",
        "name_hi": "चक्षु (संचार साथी)",
        "name_ta": "சக்ஷு (சஞ்சார் சாத்தி)",
        "desc_en": "Report suspected fraud calls, SMS, or WhatsApp messages on Chakshu (sancharsaathi.gov.in).",
        "desc_hi": "संदिग्ध फ्रॉड कॉल, SMS या व्हाट्सएप मैसेज की रिपोर्ट चक्षु (sancharsaathi.gov.in) पर करें।",
        "desc_ta": "சந்தேகத்திற்குரிய அழைப்பு, SMS, WhatsApp செய்திகளை சக்ஷு (sancharsaathi.gov.in) மூலம் புகாரளிக்கவும்.",
    },
}

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a"}
