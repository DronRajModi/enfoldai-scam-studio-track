"""Automated Instagram-style 1080x1350 Carousel PNG + ZIP generator."""

from __future__ import annotations

import html
from pathlib import Path

from app.config import BRAND_NAME, SUPPORTED_LANGUAGES
from app.schemas.analysis import CarouselSlideContent, ScamAnalysisResponse
from app.schemas.campaign import CarouselArtifact
from app.services.render_service import render_session
from app.utils.file_utils import create_zip_from_files, get_campaign_dir


SVG_ICONS = {
    "alert": """<svg viewBox="0 0 120 120" width="140" height="140" fill="none">
      <circle cx="60" cy="60" r="54" fill="rgba(245,158,11,0.14)" stroke="#F59E0B" stroke-width="3"/>
      <path d="M60 24L98 90H22L60 24Z" fill="rgba(245,158,11,0.22)" stroke="#FBBF24" stroke-width="4" stroke-linejoin="round"/>
      <rect x="56.5" y="46" width="7" height="24" rx="3.5" fill="#FEF3C7"/>
      <circle cx="60" cy="79" r="4.5" fill="#FEF3C7"/>
    </svg>""",
    "bolt": """<svg viewBox="0 0 120 120" width="140" height="140" fill="none">
      <circle cx="60" cy="60" r="54" fill="rgba(124,58,237,0.18)" stroke="#8B5CF6" stroke-width="3"/>
      <path d="M66 20L32 66H58L52 100L88 52H62L66 20Z" fill="#A78BFA" stroke="#DDD6FE" stroke-width="3" stroke-linejoin="round"/>
    </svg>""",
    "shield": """<svg viewBox="0 0 120 120" width="140" height="140" fill="none">
      <circle cx="60" cy="60" r="54" fill="rgba(6,182,212,0.16)" stroke="#06B6D4" stroke-width="3"/>
      <path d="M60 22L90 34V58C90 78 76 92 60 99C44 92 30 78 30 58V34L60 22Z" fill="rgba(6,182,212,0.25)" stroke="#22D3EE" stroke-width="4" stroke-linejoin="round"/>
      <path d="M47 59L56 68L75 49" stroke="#ECFEFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    "lock": """<svg viewBox="0 0 120 120" width="140" height="140" fill="none">
      <circle cx="60" cy="60" r="54" fill="rgba(244,63,94,0.16)" stroke="#FB7185" stroke-width="3"/>
      <rect x="33" y="53" width="54" height="40" rx="9" fill="rgba(244,63,94,0.22)" stroke="#FDA4AF" stroke-width="4"/>
      <path d="M43 53V41C43 31.6 50.6 24 60 24C69.4 24 77 31.6 77 41V53" stroke="#FDA4AF" stroke-width="4" stroke-linecap="round"/>
      <circle cx="60" cy="72" r="5.5" fill="#FFF1F2"/>
    </svg>""",
    "phone": """<svg viewBox="0 0 120 120" width="140" height="140" fill="none">
      <circle cx="60" cy="60" r="54" fill="rgba(6,182,212,0.16)" stroke="#22D3EE" stroke-width="3"/>
      <rect x="40" y="22" width="40" height="76" rx="8" fill="rgba(15,23,42,0.85)" stroke="#67E8F9" stroke-width="4"/>
      <line x1="53" y1="30" x2="67" y2="30" stroke="#67E8F9" stroke-width="3" stroke-linecap="round"/>
      <circle cx="60" cy="87" r="4" fill="#67E8F9"/>
      <path d="M49 54L60 44L71 54" stroke="#FBBF24" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    "check": """<svg viewBox="0 0 120 120" width="140" height="140" fill="none">
      <circle cx="60" cy="60" r="54" fill="rgba(16,185,129,0.16)" stroke="#34D399" stroke-width="3"/>
      <circle cx="60" cy="60" r="34" fill="rgba(16,185,129,0.22)" stroke="#6EE7B7" stroke-width="4"/>
      <path d="M44 61L55 72L77 48" stroke="#ECFDF5" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    "helpline": """<svg viewBox="0 0 120 120" width="140" height="140" fill="none">
      <circle cx="60" cy="60" r="54" fill="rgba(6,182,212,0.2)" stroke="#22D3EE" stroke-width="3"/>
      <path d="M60 22L89 33V57C89 76 76 91 60 98C44 91 31 76 31 57V33L60 22Z" fill="rgba(124,58,237,0.35)" stroke="#67E8F9" stroke-width="4"/>
      <text x="60" y="68" text-anchor="middle" fill="#FFFFFF" font-family="Segoe UI, sans-serif" font-weight="800" font-size="24">1930</text>
    </svg>""",
}


def _build_slide_html(
    slide: CarouselSlideContent,
    total_slides: int,
    analysis: ScamAnalysisResponse,
    is_last_slide: bool,
) -> str:
    lang_label = SUPPORTED_LANGUAGES.get(analysis.language, {}).get("native", "English")
    icon_svg = SVG_ICONS.get(slide.visual_cue, SVG_ICONS["shield"])
    accent = "#F59E0B" if slide.slide_number == 1 else "#22D3EE" if is_last_slide else "#A78BFA"
    badge_bg = "rgba(245,158,11,0.18)" if slide.slide_number == 1 else "rgba(6,182,212,0.18)" if is_last_slide else "rgba(124,58,237,0.22)"

    official_cards_html = ""
    if is_last_slide:
        official_cards_html = """
        <div class="official-grid">
          <div class="official-card">
            <div class="off-tag">HELPLINE</div>
            <div class="off-val">1930</div>
          </div>
          <div class="official-card">
            <div class="off-tag">PORTAL</div>
            <div class="off-val">cybercrime.gov.in</div>
          </div>
          <div class="official-card">
            <div class="off-tag">CHAKSHU</div>
            <div class="off-val">sancharsaathi.gov.in</div>
          </div>
        </div>
        """

    dots_html = "".join(
        f'<span class="dot {"active" if i + 1 == slide.slide_number else ""}"></span>'
        for i in range(total_slides)
    )

    return f"""<!DOCTYPE html>
<html lang="{html.escape(analysis.language)}">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px;
    height: 1350px;
    font-family: "Nirmala UI", "Noto Sans Devanagari", "Noto Sans Tamil", "Noto Sans", "Segoe UI", system-ui, sans-serif;
    background: radial-gradient(circle at 18% 15%, rgba(124,58,237,0.28), transparent 45%),
                radial-gradient(circle at 85% 82%, rgba(6,182,212,0.22), transparent 48%),
                linear-gradient(155deg, #060913 0%, #0B1224 52%, #070C18 100%);
    color: #F8FAFC;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 64px 72px;
    overflow: hidden;
  }}
  .top-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .brand-pill {{
    display: inline-flex;
    align-items: center;
    gap: 14px;
    background: rgba(255,255,255,0.06);
    border: 1.5px solid rgba(255,255,255,0.14);
    border-radius: 999px;
    padding: 12px 24px;
    font-size: 24px;
    font-weight: 700;
    letter-spacing: 0.5px;
    color: #E2E8F0;
  }}
  .brand-dot {{
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: linear-gradient(135deg, #7C3AED, #06B6D4);
  }}
  .slide-counter {{
    font-size: 26px;
    font-weight: 800;
    color: #94A3B8;
    letter-spacing: 2px;
  }}
  .center-card {{
    background: rgba(15, 23, 42, 0.72);
    border: 2px solid rgba(148, 163, 184, 0.18);
    border-radius: 36px;
    padding: 68px 64px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 34px;
    box-shadow: 0 24px 64px rgba(0,0,0,0.45);
  }}
  .role-badge {{
    display: inline-block;
    padding: 10px 24px;
    border-radius: 999px;
    background: {badge_bg};
    border: 2px solid {accent};
    color: {accent};
    font-size: 24px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 1.5px;
  }}
  .icon-wrap {{
    margin: 4px 0;
  }}
  h1 {{
    font-size: 70px;
    line-height: 1.18;
    font-weight: 800;
    color: #FFFFFF;
    word-break: break-word;
  }}
  p.body-text {{
    font-size: 42px;
    line-height: 1.38;
    font-weight: 500;
    color: #CBD5E1;
  }}
  .official-grid {{
    width: 100%;
    display: grid;
    grid-template-columns: 1fr;
    gap: 18px;
    margin-top: 8px;
  }}
  .official-card {{
    background: rgba(6, 182, 212, 0.12);
    border: 2px solid rgba(34, 211, 238, 0.45);
    border-radius: 20px;
    padding: 18px 26px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .off-tag {{
    font-size: 20px;
    font-weight: 800;
    color: #67E8F9;
    letter-spacing: 1.5px;
  }}
  .off-val {{
    font-size: 30px;
    font-weight: 800;
    color: #FFFFFF;
  }}
  .footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .dots {{
    display: flex;
    gap: 12px;
    align-items: center;
  }}
  .dot {{
    width: 14px;
    height: 14px;
    border-radius: 999px;
    background: rgba(148,163,184,0.28);
  }}
  .dot.active {{
    width: 44px;
    background: linear-gradient(90deg, #7C3AED, #06B6D4);
  }}
  .watermark {{
    font-size: 22px;
    font-weight: 700;
    color: #94A3B8;
  }}
  .watermark strong {{
    color: #22D3EE;
  }}
</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-pill">
      <span class="brand-dot"></span>
      <span>{BRAND_NAME} • SCAM STUDIO</span>
    </div>
    <div class="slide-counter">{slide.slide_number:02d} / {total_slides:02d}</div>
  </div>

  <div class="center-card">
    <span class="role-badge">{html.escape(slide.role)}</span>
    <div class="icon-wrap">{icon_svg}</div>
    <h1>{html.escape(slide.headline)}</h1>
    <p class="body-text">{html.escape(slide.body)}</p>
    {official_cards_html}
  </div>

  <div class="footer">
    <div class="dots">{dots_html}</div>
    <div class="watermark">Swipe to stay safe • <strong>{BRAND_NAME}</strong> ({html.escape(lang_label)})</div>
  </div>
</body>
</html>"""


def generate_carousel(analysis: ScamAnalysisResponse) -> CarouselArtifact:
    """Render all carousel slides (1080x1350 PNG) and package into a ZIP."""
    campaign_dir = get_campaign_dir(analysis.campaign_id)
    carousel_dir = campaign_dir / "carousel"
    carousel_dir.mkdir(parents=True, exist_ok=True)

    slides = analysis.carousel_slides
    if not slides:
        return CarouselArtifact(status="failed", error="No carousel slide content available.")

    total = len(slides)
    rendered_files: list[Path] = []
    slide_records: list[dict] = []
    alt_texts: list[str] = []

    try:
        with render_session() as render_png:
            for idx, slide in enumerate(slides):
                is_last = idx == total - 1
                html_doc = _build_slide_html(slide, total, analysis, is_last)
                out_png = carousel_dir / f"slide_{idx + 1:02d}.png"
                render_png(html_doc, out_png, 1080, 1350, True)
                rendered_files.append(out_png)
                alt = f"Slide {idx + 1} of {total} ({slide.role}): {slide.headline}. {slide.body} — {BRAND_NAME}"
                alt_texts.append(alt)
                slide_records.append(
                    {
                        "slide_number": idx + 1,
                        "role": slide.role,
                        "headline": slide.headline,
                        "body": slide.body,
                        "image_url": f"/api/campaigns/{analysis.campaign_id}/files/carousel/slide_{idx + 1:02d}.png",
                        "alt_text": alt,
                        "size_bytes": out_png.stat().st_size,
                    }
                )

        zip_path = carousel_dir / "carousel_slides.zip"
        create_zip_from_files(rendered_files, zip_path)

        return CarouselArtifact(
            status="completed",
            slides=slide_records,
            zip_url=f"/api/campaigns/{analysis.campaign_id}/files/carousel/carousel_slides.zip",
            alt_texts=alt_texts,
        )
    except Exception as exc:
        return CarouselArtifact(status="failed", error=str(exc))
