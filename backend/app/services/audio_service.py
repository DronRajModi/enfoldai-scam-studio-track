"""Audio transcription service for MP3/WAV/M4A call recordings & voice notes."""

from __future__ import annotations

import subprocess
from pathlib import Path

import imageio_ffmpeg
from google import genai

from app.config import GEMINI_API_KEY, GEMINI_MODEL


def transcribe_audio_file(audio_path: Path) -> tuple[str, str | None]:
    """
    Transcribe uploaded audio recording.
    1) Primary: Gemini multimodal audio transcription (supports Hindi, English, Hinglish, regional).
    2) Fallback: Convert to 16kHz WAV via FFmpeg + SpeechRecognition Google Web Speech API.
    Returns (transcript, error_message).
    """
    # 1. Primary: Gemini multimodal transcription
    if GEMINI_API_KEY:
        try:
            client = genai.Client(api_key=GEMINI_API_KEY)
            uploaded = client.files.upload(file=str(audio_path))
            prompt = (
                "Transcribe this audio recording verbatim in its original spoken language "
                "(English, Hindi, or Indian languages). Return only the plain transcript text "
                "without commentary."
            )
            candidate_models = []
            for m in (GEMINI_MODEL, "gemini-3.5-flash-lite", "gemini-3.5-flash"):
                if m and m not in candidate_models:
                    candidate_models.append(m)

            last_exc: Exception | None = None
            for model_name in candidate_models:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=[uploaded, prompt],
                    )
                    text = (response.text or "").strip()
                    if text:
                        return text, None
                except Exception as inner_exc:
                    last_exc = inner_exc
                    continue
            gemini_err = str(last_exc or "Empty Gemini transcript")
        except Exception as exc:
            gemini_err = str(exc)
    else:
        gemini_err = "GEMINI_API_KEY not configured"

    # 2. Fallback: FFmpeg -> WAV + SpeechRecognition
    wav_path = audio_path.with_suffix(".converted.wav")
    try:
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-i",
                str(audio_path),
                "-ar",
                "16000",
                "-ac",
                "1",
                str(wav_path),
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )
        import speech_recognition as sr

        recognizer = sr.Recognizer()
        with sr.AudioFile(str(wav_path)) as source:
            audio_data = recognizer.record(source)

        # Try Indian English first, then Hindi
        for lang_code in ("en-IN", "hi-IN"):
            try:
                transcript = recognizer.recognize_google(audio_data, language=lang_code)
                if transcript.strip():
                    return transcript.strip(), None
            except Exception:
                continue
        return "", f"Could not transcribe audio automatically ({gemini_err}). Please paste the call transcript or configure GEMINI_API_KEY."
    except Exception as exc:
        return "", f"Audio transcription failed ({exc}). Please configure GEMINI_API_KEY or paste text directly."
    finally:
        if wav_path.exists():
            try:
                wav_path.unlink()
            except OSError:
                pass
