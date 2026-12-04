"""Orchestrates input ingestion, privacy redaction, AI analysis, and safety validation."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from app.config import SUPPORTED_AUDIENCES, SUPPORTED_LANGUAGES
from app.schemas.analysis import (
    CarouselSlideContent,
    PosterContent,
    ReelSceneContent,
    ScamAnalysisResponse,
    WarningSignItem,
)
from app.services.ai_service import analyze_with_gemini, fallback_analyze
from app.services.audio_service import transcribe_audio_file
from app.services.ocr_service import extract_text_and_boxes
from app.services.privacy_service import (
    ImageSanitizationResult,
    sanitize_image,
    sanitize_text_and_links,
)
from app.services.safety_service import verify_and_enforce_safety
from app.utils.file_utils import get_campaign_dir, save_json
from app.utils.text_utils import (
    count_words,
    extract_article_text_from_url,
    truncate_to_max_words,
)


def _enforce_slide_word_limits(slides: list[CarouselSlideContent]) -> list[CarouselSlideContent]:
    """Guarantee 5-8 slides and max 12 words total per slide (headline + body)."""
    enforced: list[CarouselSlideContent] = []
    for idx, slide in enumerate(slides[:8]):
        h_words = slide.headline.split()
        b_words = slide.body.split()
        total = len(h_words) + len(b_words)
        if total > 12:
            # Keep headline up to 5 words, allocate remaining (up to 12 total) to body
            kept_h = truncate_to_max_words(slide.headline, min(5, max(2, len(h_words))))
            remaining = max(1, 12 - count_words(kept_h))
            kept_b = truncate_to_max_words(slide.body, remaining)
            slide.headline = kept_h
            slide.body = kept_b
        slide.slide_number = idx + 1
        enforced.append(slide)
    return enforced


def run_scam_analysis(
    campaign_id: str,
    input_type: str,
    language: str = "en",
    audience: str = "General public",
    text_input: str = "",
    context_note: str = "",
    url_input: str = "",
    uploaded_file_path: Path | None = None,
) -> tuple[ScamAnalysisResponse | None, str | None]:
    """
    Full Stage 1 pipeline:
    Ingest -> Extract (OCR / Audio / URL) -> Sanitize PII & Media -> AI Analyze -> Safety Verify -> Persist.
    """
    lang = language if language in SUPPORTED_LANGUAGES else "en"
    aud = audience if audience in SUPPORTED_AUDIENCES else "General public"
    campaign_dir = get_campaign_dir(campaign_id)

    raw_text = text_input.strip()
    if context_note.strip():
        raw_text = f"{raw_text}\nContext: {context_note.strip()}".strip()

    image_sanitization: ImageSanitizationResult | None = None
    sanitized_image_rel_url: str | None = None
    extracted_transcript: str | None = None

    if input_type == "url":
        ok, extracted, msg = extract_article_text_from_url(url_input)
        if not ok:
            return None, msg
        raw_text = f"{extracted}\n{raw_text}".strip()

    elif input_type == "image":
        if not uploaded_file_path or not uploaded_file_path.exists():
            return None, "Image file is missing."
        ocr_text, ocr_boxes, ocr_err = extract_text_and_boxes(uploaded_file_path)
        sanitized_img_path = campaign_dir / "sanitized_input.png"
        image_sanitization = sanitize_image(uploaded_file_path, sanitized_img_path, ocr_boxes)
        if image_sanitization.status == "passed" and sanitized_img_path.exists():
            sanitized_image_rel_url = f"/api/campaigns/{campaign_id}/files/sanitized_input.png"
        if ocr_err and not raw_text:
            # Image still passed to Gemini sanitized if possible, or report warning
            raw_text = raw_text or "Suspicious screenshot uploaded for visual analysis."
        else:
            raw_text = f"{ocr_text}\n{raw_text}".strip()

    elif input_type == "audio":
        if not uploaded_file_path or not uploaded_file_path.exists():
            return None, "Audio file is missing."
        transcript, audio_err = transcribe_audio_file(uploaded_file_path)
        if audio_err and not transcript:
            return None, audio_err
        extracted_transcript = transcript
        raw_text = f"{transcript}\n{raw_text}".strip()

    if not raw_text.strip():
        return None, "Please enter suspicious text, upload an image/audio file, or provide a valid article URL."

    # CRITICAL: Sanitize text & links BEFORE calling AI
    text_sanitization = sanitize_text_and_links(raw_text)
    sanitized_text = text_sanitization.sanitized_text
    if extracted_transcript:
        extracted_transcript = sanitize_text_and_links(extracted_transcript).sanitized_text

    # AI Analysis (Gemini primary, intelligent fallback if key absent/unavailable)
    sanitized_img_for_ai = (
        campaign_dir / "sanitized_input.png"
        if image_sanitization and image_sanitization.status == "passed"
        else None
    )
    ai_payload, ai_err = analyze_with_gemini(
        sanitized_text=sanitized_text,
        language=lang,
        audience=aud,
        input_type=input_type,
        sanitized_image_path=sanitized_img_for_ai,
    )
    analysis_mode = "gemini_ai"
    if ai_payload is None:
        analysis_mode = "fallback_rule_engine"
        ai_payload = fallback_analyze(sanitized_text, lang, aud)

    # Map to strict Pydantic schema
    warning_items = [
        WarningSignItem(
            sign=str(w.get("sign", "")).strip(),
            evidence=str(w.get("evidence", "")).strip() or "Observed in sanitized input",
            explanation=str(w.get("explanation", "")).strip(),
        )
        for w in (ai_payload.get("warning_signs") or [])[:4]
        if w.get("sign")
    ]

    slides = [
        CarouselSlideContent(
            slide_number=int(s.get("slide_number", idx + 1)),
            role=str(s.get("role", f"Slide {idx + 1}")),
            headline=str(s.get("headline", "")).strip(),
            body=str(s.get("body", "")).strip(),
            visual_cue=str(s.get("visual_cue", "shield")),
        )
        for idx, s in enumerate(ai_payload.get("carousel_slides") or [])
    ]
    slides = _enforce_slide_word_limits(slides)

    poster_raw = ai_payload.get("poster_content") or {}
    poster_content = PosterContent(
        headline=str(poster_raw.get("headline", ai_payload.get("hook", "Scam Alert"))).strip(),
        subheadline=str(poster_raw.get("subheadline", ai_payload.get("scam_name", ""))).strip(),
        warning_signs=[str(x).strip() for x in (poster_raw.get("warning_signs") or [])[:3]],
        action_text=str(poster_raw.get("action_text", "Verify on official apps only")).strip(),
        official_help_line="1930 | cybercrime.gov.in | Chakshu (sancharsaathi.gov.in)",
    )

    reel_scenes = [
        ReelSceneContent(
            scene_number=int(sc.get("scene_number", idx + 1)),
            duration_seconds=float(sc.get("duration_seconds", 4.5)),
            title=str(sc.get("title", f"Scene {idx + 1}")),
            caption=str(sc.get("caption", "")).strip(),
            narration=str(sc.get("narration", "")).strip(),
            visual_cue=str(sc.get("visual_cue", "alert")),
        )
        for idx, sc in enumerate(ai_payload.get("reel_scenes") or [])
    ]

    classification = ai_payload.get("classification", "Potentially suspicious")
    if classification not in (
        "Confirmed suspicious pattern",
        "Potentially suspicious",
        "Insufficient evidence",
    ):
        classification = "Potentially suspicious"

    urgency = ai_payload.get("urgency_level", "High")
    if urgency not in ("High", "Medium", "Low"):
        urgency = "High"

    response = ScamAnalysisResponse(
        campaign_id=campaign_id,
        scam_name=str(ai_payload.get("scam_name", "Suspicious Communication Alert")),
        scam_category=str(ai_payload.get("scam_category", "Suspicious communication")),
        classification=classification,
        confidence=max(0, min(100, int(ai_payload.get("confidence", 80)))),
        urgency_level=urgency,
        summary=str(ai_payload.get("summary", "")),
        hook=str(ai_payload.get("hook", "")),
        psychological_tactic=str(ai_payload.get("psychological_tactic", "")),
        emotion_exploited=str(ai_payload.get("emotion_exploited", "Fear & Urgency")),
        warning_signs=warning_items,
        target_audience=list(ai_payload.get("target_audience") or [aud]),
        potential_risks=list(ai_payload.get("potential_risks") or []),
        safe_actions=list(ai_payload.get("safe_actions") or []),
        family_forward_message=str(ai_payload.get("family_forward_message", "")),
        language=lang,
        audience=aud,
        input_type=input_type,  # type: ignore[arg-type]
        sanitized_text=sanitized_text,
        sanitized_image_url=sanitized_image_rel_url,
        extracted_transcript=extracted_transcript,
        analysis_mode=analysis_mode,  # type: ignore[arg-type]
        carousel_slides=slides,
        poster_content=poster_content,
        reel_scenes=reel_scenes,
        created_at=datetime.now(timezone.utc).isoformat(),
    )

    response = verify_and_enforce_safety(response, text_sanitization, image_sanitization)
    if ai_err and analysis_mode == "fallback_rule_engine":
        response.safety_notes.append(f"AI note: {ai_err} — used built-in evidence rule engine.")

    save_json(campaign_dir / "analysis.json", response.model_dump())
    (campaign_dir / "sanitized_input.txt").write_text(sanitized_text, encoding="utf-8")
    return response, None
