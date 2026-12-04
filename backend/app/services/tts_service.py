"""Text-to-Speech narration generator using Edge TTS with gTTS/pyttsx3 fallbacks."""

from __future__ import annotations

import asyncio
from pathlib import Path

from app.config import SUPPORTED_LANGUAGES


async def _edge_tts_save(text: str, voice: str, out_path: Path) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate="+4%")
    await communicate.save(str(out_path))


def synthesize_speech_clip(text: str, language: str, output_path: Path) -> tuple[bool, str | None]:
    """
    Generate an MP3/WAV voiceover clip for a reel scene.
    Tries Edge TTS first, then gTTS, then offline pyttsx3.
    Returns (success, error_message).
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    voice = SUPPORTED_LANGUAGES.get(language, SUPPORTED_LANGUAGES["en"])["tts_voice"]

    # 1. Primary: Edge TTS (high quality Indian voices)
    try:
        asyncio.run(_edge_tts_save(text, voice, output_path))
        if output_path.exists() and output_path.stat().st_size > 200:
            return True, None
        edge_err = "Edge TTS generated empty file"
    except Exception as exc:
        edge_err = f"Edge TTS error: {exc}"

    # 2. Secondary: gTTS
    try:
        from gtts import gTTS

        g_lang = language if language in ("en", "hi", "ta") else "en"
        tts = gTTS(text=text, lang=g_lang, tld="co.in" if g_lang == "en" else "com")
        tts.save(str(output_path))
        if output_path.exists() and output_path.stat().st_size > 200:
            return True, None
    except Exception as g_exc:
        g_err = f"gTTS error: {g_exc}"
    else:
        g_err = "gTTS empty"

    # 3. Offline Windows SAPI5 fallback (WAV)
    try:
        import pyttsx3

        wav_out = output_path.with_suffix(".wav")
        engine = pyttsx3.init()
        engine.save_to_file(text, str(wav_out))
        engine.runAndWait()
        if wav_out.exists() and wav_out.stat().st_size > 200:
            if wav_out != output_path:
                wav_out.replace(output_path)
            return True, None
    except Exception as p_exc:
        return False, f"All TTS backends failed ({edge_err}; {g_err}; pyttsx3: {p_exc})"

    return False, f"TTS failed ({edge_err}; {g_err})"
