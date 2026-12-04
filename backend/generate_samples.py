"""Generate the 3 mandatory end-to-end sample campaigns in /samples using the real pipeline."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND_DIR))

from app.config import SAMPLES_DIR
from app.services.carousel_generator import generate_carousel
from app.services.poster_generator import generate_poster
from app.services.reel_generator import generate_reel
from app.services.scam_analyzer import run_scam_analysis
from app.utils.file_utils import get_campaign_dir, save_json

SYNTHETIC_SAMPLES = [
    {
        "slug": "sample_1_electricity_bill",
        "title": "Fake Electricity Bill Disconnection SMS",
        "scam_category": "Electricity bill scams",
        "description": "Synthetic SMS threatening overnight power cut unless victim calls a private mobile number or taps a fake link.",
        "audience": "Senior citizens",
        "text": (
            "Dear Customer, your electricity power will be disconnected tonight at 9:30 PM "
            "from Electricity Board because your previous month bill was not updated. "
            "Immediately call our electricity officer Mr. Ramesh Verma on +91 9876543210 "
            "or pay Rs. 12 via http://bijli-quick-update.in/pay to avoid disconnection."
        ),
    },
    {
        "slug": "sample_2_fake_job_offer",
        "title": "Fake Work-From-Home Job Offer Demanding Registration Fee",
        "scam_category": "Fake job offers",
        "description": "Synthetic WhatsApp/Telegram job scam promising ₹5,000/day and demanding a refundable UPI registration fee.",
        "audience": "Job seekers",
        "text": (
            "CONGRATULATIONS! Part-Time Work From Home Job with Amazon Logistics Partners. "
            "Earn Rs. 5,000 to Rs. 8,000 daily by rating products from your phone. "
            "No interview needed! Seats closing in 30 minutes. Pay refundable registration fee "
            "Rs. 999 to UPI hr.onboarding@okaxis and message HR Priya Nair at +91 9123456789 "
            "or visit http://wfh-amazon-career-desk.xyz/apply."
        ),
    },
    {
        "slug": "sample_3_fake_kyc_otp",
        "title": "Fake Bank KYC Update & OTP Scam",
        "scam_category": "Fake KYC update",
        "description": "Synthetic bank alert claiming account freeze within 24 hours unless PAN KYC & OTP are submitted on a fake domain.",
        "audience": "Digital payment users",
        "text": (
            "URGENT SBI ALERT: Dear Amit Kulkarni, your savings A/C 304512349876 and debit card "
            "will be blocked today within 24 hours due to pending PAN KYC. Update KYC immediately at "
            "https://sbi-kyc-portal-verify.in/update or share the 6-digit OTP with support "
            "+91 9988776655 (support@sbi-verify-help.com)."
        ),
    },
]


def _copy_outputs(campaign_id: str, dest_dir: Path) -> dict:
    src_dir = get_campaign_dir(campaign_id)
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(src_dir / "analysis.json", dest_dir / "analysis.json")
    shutil.copy2(src_dir / "sanitized_input.txt", dest_dir / "sanitized_input.txt")

    for sub in ("carousel", "poster", "reel"):
        if (src_dir / sub).exists():
            shutil.copytree(src_dir / sub, dest_dir / sub)

    return {
        "slides": sorted((dest_dir / "carousel").glob("slide_*.png")),
        "zip": (dest_dir / "carousel" / "carousel_slides.zip").exists(),
        "poster_phone": (dest_dir / "poster" / "poster_phone.png").exists(),
        "poster_a4": (dest_dir / "poster" / "poster_a4_print.png").exists(),
        "reel_mp4": (dest_dir / "reel" / "awareness_reel.mp4").exists(),
    }


def main():
    print(f"Generating samples in: {SAMPLES_DIR}")
    for spec in SYNTHETIC_SAMPLES:
        slug = spec["slug"]
        sample_root = SAMPLES_DIR / slug
        sample_root.mkdir(parents=True, exist_ok=True)
        (sample_root / "original_input.txt").write_text(spec["text"], encoding="utf-8")

        manifest = {
            "slug": slug,
            "title": spec["title"],
            "scam_category": spec["scam_category"],
            "description": spec["description"],
            "original_input_preview": spec["text"],
            "sanitized_input_preview": "",
            "en_analysis_url": f"/api/samples/{slug}/files/en/analysis.json",
            "hi_analysis_url": f"/api/samples/{slug}/files/hi/analysis.json",
            "en_carousel_slides": [],
            "hi_carousel_slides": [],
            "en_carousel_zip": f"/api/samples/{slug}/files/en/carousel/carousel_slides.zip",
            "hi_carousel_zip": f"/api/samples/{slug}/files/hi/carousel/carousel_slides.zip",
            "en_poster_phone": f"/api/samples/{slug}/files/en/poster/poster_phone.png",
            "en_poster_a4": f"/api/samples/{slug}/files/en/poster/poster_a4_print.png",
            "hi_poster_phone": f"/api/samples/{slug}/files/hi/poster/poster_phone.png",
            "hi_poster_a4": f"/api/samples/{slug}/files/hi/poster/poster_a4_print.png",
            "en_reel_mp4": None,
            "hi_reel_mp4": None,
        }

        for lang in ("en", "hi"):
            cid = f"sample_{slug}_{lang}"
            analysis, err = run_scam_analysis(
                campaign_id=cid,
                input_type="text",
                language=lang,
                audience=spec["audience"],
                text_input=spec["text"],
            )
            if err or analysis is None:
                raise RuntimeError(f"Failed analyzing {slug} ({lang}): {err}")

            if lang == "en":
                manifest["sanitized_input_preview"] = analysis.sanitized_text
                (sample_root / "sanitized_input.txt").write_text(
                    analysis.sanitized_text, encoding="utf-8"
                )

            c_art = generate_carousel(analysis)
            p_art = generate_poster(analysis)
            r_art = generate_reel(analysis)

            print(
                f"[{slug} | {lang}] carousel={c_art.status} ({len(c_art.slides)} slides), "
                f"poster={p_art.status}, reel={r_art.status}"
                + (f" ({r_art.error})" if r_art.error else f" ({r_art.duration_seconds}s)")
            )

            info = _copy_outputs(cid, sample_root / lang)
            slide_urls = [
                f"/api/samples/{slug}/files/{lang}/carousel/{p.name}"
                for p in info["slides"]
            ]
            if lang == "en":
                manifest["en_carousel_slides"] = slide_urls
                manifest["en_reel_mp4"] = (
                    f"/api/samples/{slug}/files/en/reel/awareness_reel.mp4"
                    if info["reel_mp4"]
                    else None
                )
            else:
                manifest["hi_carousel_slides"] = slide_urls
                manifest["hi_reel_mp4"] = (
                    f"/api/samples/{slug}/files/hi/reel/awareness_reel.mp4"
                    if info["reel_mp4"]
                    else None
                )

        save_json(sample_root / "sample_manifest.json", manifest)
    print("All sample campaigns generated successfully!")


if __name__ == "__main__":
    main()
