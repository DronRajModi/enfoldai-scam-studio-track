# SCAM STUDIO — by EnfoldAI

> **Turn scams into awareness. Before they go viral.**

An AI-powered, multilingual scam-awareness creative studio built for Indian citizens and family WhatsApp groups. Paste any suspicious SMS, upload a screenshot or QR code, drop a call recording, or paste a public news/advisory URL — **Scam Studio** automatically redacts sensitive PII, extracts evidence-backed scam intelligence, and generates ready-to-share **9:16 Narrated Reels**, **Instagram Carousels**, and **Phone + A4 Printable Posters** in **English**, **Hindi (हिन्दी)**, and **Tamil (தமிழ்)**.

---

## What Formats Work

1. **9:16 Awareness Reel (`.mp4` + `.srt` + `.mp3`)**
   - Hook in the first 2.5 seconds
   - Natural Indian voiceover (`edge-tts`: `hi-IN-SwaraNeural`, `en-IN-NeerjaNeural`, `ta-IN-PallaviNeural`) with `gTTS`/`pyttsx3` fallback
   - Synchronized on-screen captions and `.srt` subtitles assembled via FFmpeg
2. **Instagram Carousel (7 × `1080×1350` PNGs + `.zip`)**
   - One idea per slide, strictly **≤ 12 words per slide**
   - Slide 1 hook → What's happening → Why people fall → Warning signs → Action → Official Help
   - Per-slide accessibility alt text and ZIP bundle download
3. **Static Awareness Poster (`1080×1920` Phone + `1240×1754` A4 Print + B&W Print Preview)**
   - Designed to land in 3 seconds and print cleanly in black & white on shop counters
4. **Family Forward Mode**
   - One-tap copy & WhatsApp share message written in warm, non-technical language

---

## Privacy, Safety & Trust Shield

Every input passes through our **Privacy & Safety Engine** *before* AI analysis and output rendering:
- **Text PII Redaction**: Indian phone numbers, UPI IDs, bank accounts, card numbers, Aadhaar-like numbers, PAN, emails, addresses, and contextual personal names are replaced with `[REDACTED]` tags.
- **Link Defanging**: Suspicious URLs are converted to `hxxp://fake-domain[.]in` and never rendered clickable.
- **Image Redaction**: OpenCV blurs detected faces, overlays QR codes with a `QR REDACTED` badge, and masks OCR-detected PII bounding boxes via RapidOCR.
- **Official Sources Only**: Helpline advice is strictly locked to **1930**, **https://cybercrime.gov.in/**, and **Chakshu on https://sancharsaathi.gov.in/**.
- **Script Accuracy**: Rendered via Chromium HarfBuzz + `Nirmala UI` / `Noto Sans Devanagari` so Hindi and Tamil ligatures/matras render with zero broken glyphs.

---

## Architecture

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Lucide React, React Router (`frontend/`)
- **Backend**: Python 3.12, FastAPI, Pydantic, Uvicorn, Google Gemini API (`google-genai`), OpenCV, RapidOCR, Edge TTS, ImageIO-FFmpeg, Chromium headless renderer (`backend/`)
- **Samples**: 3 end-to-end synthetic campaigns (`samples/`) with English & Hindi Carousels, Posters, Reels, original vs sanitized text, and analysis JSON.

---

## Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Google Chrome / Microsoft Edge / Chromium (for script-accurate PNG rendering)
- FFmpeg (bundled automatically via `imageio-ffmpeg` in `requirements.txt`, or install system `ffmpeg`)

### 1. Backend Setup
```bash
cd backend
cp .env.example .env
# Optional: Add GEMINI_API_KEY in .env (if omitted, the built-in evidence rule engine runs automatically)
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

### 3. Run Pipeline Verification Tests & Regenerate Samples
```bash
python backend/tests/test_pipeline.py
python backend/generate_samples.py
```

---

## API Endpoints

- `GET /api/health` — System & renderer status
- `POST /api/analyze` — Ingest text/image/audio/URL, sanitize PII/media, return Scam DNA & Trust Shield JSON
- `POST /api/generate/carousel` — Render 1080×1350 PNG slides + ZIP
- `POST /api/generate/poster` — Render Phone, A4 Print & B&W Preview PNGs
- `POST /api/generate/reel` — Render 9:16 MP4 reel with voiceover + SRT captions
- `POST /api/generate/all` — One-click generation of all three formats
- `GET /api/campaigns` & `GET /api/campaigns/{id}` — List and retrieve generated campaigns
- `GET /api/samples` — List synthetic sample gallery campaigns

---

## Repository Submission Checklist
- Public Git repository with write access granted to `developer@enfold.ai`
- `samples/` folder containing outputs from 3 synthetic scam inputs in English & Hindi
- `.env.example` (no `.env` or API keys committed)
