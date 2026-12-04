"""Automated verification tests for Privacy Shield, OCR/QR/Face Blur, AI & Output Generators."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.services.carousel_generator import generate_carousel
from app.services.ocr_service import extract_text_and_boxes
from app.services.poster_generator import generate_poster
from app.services.privacy_service import sanitize_image, sanitize_text_and_links
from app.services.scam_analyzer import run_scam_analysis
from app.utils.text_utils import count_words, validate_script_integrity


def test_text_privacy_and_links():
    raw = (
        "Dear Amit Sharma, send Rs. 500 to scammer@okaxis or call +91 9876543210. "
        "Email help@fake-sbi.in, A/C 123456789012, PAN ABCDE1234F, Aadhaar 2345 6789 0123. "
        "Click https://fake-sbi.in/kyc or cybercrime.gov.in"
    )
    res = sanitize_text_and_links(raw)
    assert "9876543210" not in res.sanitized_text
    assert "scammer@okaxis" not in res.sanitized_text
    assert "help@fake-sbi.in" not in res.sanitized_text
    assert "123456789012" not in res.sanitized_text
    assert "ABCDE1234F" not in res.sanitized_text
    assert "2345 6789 0123" not in res.sanitized_text
    assert "Amit Sharma" not in res.sanitized_text
    assert "hxxps://fake-sbi[.]in/kyc" in res.sanitized_text
    assert "cybercrime.gov.in" in res.sanitized_text  # official domain preserved!
    assert res.pii_count >= 6
    assert res.links_disabled_count == 1
    print("[PASS] test_text_privacy_and_links")


def test_image_ocr_and_pii_redaction():
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "fake_sms.png"
        out = Path(tmp) / "sanitized.png"
        img = Image.new("RGB", (800, 320), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        draw.text((40, 40), "URGENT KYC ALERT", fill=(0, 0, 0))
        draw.text((40, 110), "Call +91 9876543210 immediately", fill=(0, 0, 0))
        draw.text((40, 180), "Pay to fraud@okaxis", fill=(0, 0, 0))
        img.save(src)

        text, boxes, err = extract_text_and_boxes(src)
        assert err is None
        assert len(boxes) >= 2
        img_res = sanitize_image(src, out, boxes)
        assert img_res.status == "passed"
        assert out.exists()
        assert img_res.ocr_pii_boxes_blurred >= 1
    print("[PASS] test_image_ocr_and_pii_redaction")


def test_hindi_carousel_and_poster_constraints():
    cid = "test_ci_hi"
    analysis, err = run_scam_analysis(
        campaign_id=cid,
        input_type="text",
        language="hi",
        audience="Senior citizens",
        text_input="Your electricity bill is overdue. Call +91 9876543210 or tap http://bijli-cut.in",
    )
    assert err is None and analysis is not None
    assert "9876543210" not in analysis.sanitized_text
    assert "hxxp://bijli-cut[.]in" in analysis.sanitized_text
    assert 5 <= len(analysis.carousel_slides) <= 8
    for slide in analysis.carousel_slides:
        wc = count_words(f"{slide.headline} {slide.body}")
        assert wc <= 12, f"Slide {slide.slide_number} exceeded 12 words: {wc}"

    ok, msg = validate_script_integrity(analysis.hook + " " + analysis.summary, "hi")
    assert ok, msg

    c_art = generate_carousel(analysis)
    assert c_art.status == "completed"
    assert len(c_art.slides) >= 5

    p_art = generate_poster(analysis)
    assert p_art.status == "completed"
    assert p_art.phone_url and p_art.a4_url and p_art.bw_preview_url
    print("[PASS] test_hindi_carousel_and_poster_constraints")


def test_insufficient_evidence_handling():
    cid = "test_ci_short"
    analysis, err = run_scam_analysis(
        campaign_id=cid,
        input_type="text",
        language="en",
        audience="General public",
        text_input="Hi hello",
    )
    assert err is None and analysis is not None
    assert analysis.classification == "Insufficient evidence"
    print("[PASS] test_insufficient_evidence_handling")


if __name__ == "__main__":
    test_text_privacy_and_links()
    test_image_ocr_and_pii_redaction()
    test_hindi_carousel_and_poster_constraints()
    test_insufficient_evidence_handling()
    print("ALL PIPELINE TESTS PASSED!")
