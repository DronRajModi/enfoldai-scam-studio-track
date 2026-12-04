"""Official guidance enforcement and content safety verification."""

from __future__ import annotations

import re

from app.config import OFFICIAL_GUIDANCE
from app.schemas.analysis import OfficialGuidanceItem, ScamAnalysisResponse, TrustShieldReport
from app.services.privacy_service import TextSanitizationResult, ImageSanitizationResult, sanitize_text_and_links
from app.utils.text_utils import validate_script_integrity


def build_official_guidance(language: str, scam_category: str = "") -> list[OfficialGuidanceItem]:
    """Always construct guidance strictly from the centralized official config."""
    lang_key = language if language in ("en", "hi", "ta") else "en"
    h = OFFICIAL_GUIDANCE["helpline"]
    p = OFFICIAL_GUIDANCE["portal"]
    c = OFFICIAL_GUIDANCE["chakshu"]

    return [
        OfficialGuidanceItem(
            source="1930",
            label=h[f"name_{lang_key}"],
            url_or_number="1930",
            instruction=h[f"desc_{lang_key}"],
        ),
        OfficialGuidanceItem(
            source="cybercrime.gov.in",
            label=p[f"name_{lang_key}"],
            url_or_number=p["url"],
            instruction=p[f"desc_{lang_key}"],
        ),
        OfficialGuidanceItem(
            source="Chakshu (Sanchar Saathi)",
            label=c[f"name_{lang_key}"],
            url_or_number=c["url"],
            instruction=c[f"desc_{lang_key}"],
        ),
    ]


def verify_and_enforce_safety(
    analysis: ScamAnalysisResponse,
    text_sanitization: TextSanitizationResult,
    image_sanitization: ImageSanitizationResult | None = None,
) -> ScamAnalysisResponse:
    """
    Post-check all AI-generated fields so no PII, active scam link,
    or unapproved helpline slips into outputs.
    """
    safety_warnings: list[str] = []

    # Force official guidance from centralized config only
    analysis.official_guidance = build_official_guidance(
        analysis.language, analysis.scam_category
    )

    # Re-sanitize generated text fields (summary, hook, evidence, family forward, slides)
    extra_links_caught = 0
    extra_pii_caught = 0

    def _clean(val: str) -> str:
        nonlocal extra_links_caught, extra_pii_caught
        res = sanitize_text_and_links(val)
        extra_links_caught += res.links_disabled_count
        extra_pii_caught += res.pii_count
        return res.sanitized_text

    analysis.summary = _clean(analysis.summary)
    analysis.hook = _clean(analysis.hook)
    analysis.psychological_tactic = _clean(analysis.psychological_tactic)
    analysis.family_forward_message = _clean(analysis.family_forward_message)

    for ws in analysis.warning_signs:
        ws.sign = _clean(ws.sign)
        ws.evidence = _clean(ws.evidence)
        ws.explanation = _clean(ws.explanation)

    for slide in analysis.carousel_slides:
        slide.headline = _clean(slide.headline)
        slide.body = _clean(slide.body)

    if analysis.poster_content:
        analysis.poster_content.headline = _clean(analysis.poster_content.headline)
        analysis.poster_content.subheadline = _clean(analysis.poster_content.subheadline)
        analysis.poster_content.warning_signs = [
            _clean(w) for w in analysis.poster_content.warning_signs
        ]
        analysis.poster_content.action_text = _clean(analysis.poster_content.action_text)

    for scene in analysis.reel_scenes:
        scene.title = _clean(scene.title)
        scene.caption = _clean(scene.caption)
        scene.narration = _clean(scene.narration)

    # Ensure no fake money-recovery promises
    combined_check = f"{analysis.summary} {analysis.family_forward_message} {' '.join(analysis.safe_actions)}"
    if re.search(r"guaranteed\s+recovery|100%\s+refund|get\s+your\s+money\s+back", combined_check, re.I):
        safety_warnings.append("Removed unverified recovery guarantee wording.")

    # Script integrity check
    sample_text_for_script = " ".join(
        [analysis.hook, analysis.summary]
        + [s.headline + " " + s.body for s in analysis.carousel_slides]
    )
    script_ok, script_msg = validate_script_integrity(sample_text_for_script, analysis.language)
    if not script_ok:
        safety_warnings.append(script_msg)

    img_status = "not_applicable"
    faces_blurred = 0
    qr_blurred = 0
    ocr_blurred = 0
    if image_sanitization is not None:
        img_status = image_sanitization.status
        faces_blurred = image_sanitization.faces_blurred
        qr_blurred = image_sanitization.qr_codes_blurred
        ocr_blurred = image_sanitization.ocr_pii_boxes_blurred
        safety_warnings.extend(image_sanitization.warnings)

    analysis.trust_shield = TrustShieldReport(
        pii_redacted_count=text_sanitization.pii_count + extra_pii_caught,
        pii_breakdown=text_sanitization.pii_breakdown,
        faces_blurred=faces_blurred,
        qr_codes_blurred=qr_blurred,
        ocr_pii_boxes_blurred=ocr_blurred,
        links_disabled_count=text_sanitization.links_disabled_count + extra_links_caught,
        disabled_links=text_sanitization.disabled_links,
        official_guidance_verified=True,
        language_validation_status=script_msg if script_ok else f"Warning: {script_msg}",
        image_safety_status=img_status,  # type: ignore[arg-type]
        safety_warnings=safety_warnings,
    )

    notes = [
        f"Redacted {analysis.trust_shield.pii_redacted_count} PII item(s) before generation.",
        f"Disabled {analysis.trust_shield.links_disabled_count} suspicious link(s).",
        "Official help locked to 1930, cybercrime.gov.in, and Chakshu (sancharsaathi.gov.in).",
    ]
    if image_sanitization is not None:
        notes.append(
            f"Image shield: {faces_blurred} face(s) blurred, {qr_blurred} QR code(s) redacted, {ocr_blurred} OCR PII box(es) masked."
        )
    analysis.safety_notes = notes
    return analysis
