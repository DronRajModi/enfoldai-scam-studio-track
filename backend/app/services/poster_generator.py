"""Automated Poster Generator: Phone (1080x1920), A4 Print (1240x1754), and B&W preview."""

from __future__ import annotations

import html
from pathlib import Path

from app.config import BRAND_NAME
from app.schemas.analysis import ScamAnalysisResponse
from app.schemas.campaign import PosterArtifact
from app.services.render_service import convert_png_to_bw_preview, render_session
from app.utils.file_utils import get_campaign_dir


def _build_poster_html(
    analysis: ScamAnalysisResponse,
    width: int,
    height: int,
) -> str:
    poster = analysis.poster_content
    headline = poster.headline if poster else analysis.hook
    subheadline = poster.subheadline if poster else analysis.scam_name
    signs = (poster.warning_signs if poster else [w.sign for w in analysis.warning_signs])[:3]
    action_text = poster.action_text if poster else "Verify only on official apps"

    is_a4 = width > 1100
    pad = "76px 80px" if is_a4 else "68px 64px"
    h1_size = "74px" if is_a4 else "70px"
    sign_font = "34px" if is_a4 else "32px"

    signs_html = "".join(
        f"""
        <div class="sign-row">
          <div class="sign-num">! {idx + 1}</div>
          <div class="sign-text">{html.escape(s)}</div>
        </div>
        """
        for idx, s in enumerate(signs)
    )

    return f"""<!DOCTYPE html>
<html lang="{html.escape(analysis.language)}">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {width}px;
    height: {height}px;
    font-family: "Nirmala UI", "Noto Sans Devanagari", "Noto Sans Tamil", "Noto Sans", "Segoe UI", system-ui, sans-serif;
    background: #F8FAFC;
    color: #0F172A;
    padding: {pad};
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border: 14px solid #0F172A;
  }}
  .header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 4px solid #0F172A;
    padding-bottom: 22px;
  }}
  .brand {{
    font-size: 28px;
    font-weight: 900;
    letter-spacing: 1px;
    color: #0F172A;
    display: flex;
    align-items: center;
    gap: 12px;
  }}
  .brand-box {{
    background: #0F172A;
    color: #FFFFFF;
    padding: 8px 18px;
    border-radius: 10px;
  }}
  .category-tag {{
    border: 3px solid #0F172A;
    background: #E2E8F0;
    padding: 8px 20px;
    border-radius: 999px;
    font-size: 22px;
    font-weight: 800;
    text-transform: uppercase;
  }}
  .hero {{
    background: #0F172A;
    color: #FFFFFF;
    border-radius: 28px;
    padding: 42px 44px;
    display: flex;
    align-items: center;
    gap: 34px;
  }}
  .hero-icon {{
    flex-shrink: 0;
  }}
  .hero h1 {{
    font-size: {h1_size};
    line-height: 1.15;
    font-weight: 900;
    margin-bottom: 14px;
  }}
  .hero p {{
    font-size: 32px;
    line-height: 1.35;
    color: #E2E8F0;
    font-weight: 600;
  }}
  .section-label {{
    font-size: 24px;
    font-weight: 900;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #0F172A;
    margin-bottom: 14px;
  }}
  .signs-wrap {{
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}
  .sign-row {{
    display: flex;
    align-items: center;
    gap: 24px;
    background: #FFFFFF;
    border: 4px solid #0F172A;
    border-radius: 20px;
    padding: 24px 28px;
  }}
  .sign-num {{
    min-width: 78px;
    height: 62px;
    border-radius: 14px;
    background: #0F172A;
    color: #FFFFFF;
    font-size: 28px;
    font-weight: 900;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .sign-text {{
    font-size: {sign_font};
    font-weight: 700;
    line-height: 1.3;
    color: #0F172A;
  }}
  .action-box {{
    background: #E0F2FE;
    border: 4px solid #0F172A;
    border-left: 18px solid #0F172A;
    border-radius: 20px;
    padding: 28px 32px;
  }}
  .action-kicker {{
    font-size: 20px;
    font-weight: 900;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    margin-bottom: 8px;
  }}
  .action-val {{
    font-size: 38px;
    font-weight: 900;
    line-height: 1.25;
  }}
  .help-strip {{
    background: #0F172A;
    color: #FFFFFF;
    border-radius: 22px;
    padding: 28px 34px;
    display: grid;
    grid-template-columns: 0.9fr 1.1fr 1.2fr;
    gap: 18px;
    align-items: center;
  }}
  .help-item {{
    border-left: 3px solid rgba(255,255,255,0.35);
    padding-left: 16px;
  }}
  .help-item:first-child {{
    border-left: none;
    padding-left: 0;
  }}
  .help-k {{
    font-size: 18px;
    font-weight: 700;
    color: #CBD5E1;
    text-transform: uppercase;
    letter-spacing: 1px;
  }}
  .help-v {{
    font-size: 28px;
    font-weight: 900;
    color: #FFFFFF;
    margin-top: 4px;
  }}
  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 21px;
    font-weight: 700;
    color: #334155;
    padding-top: 8px;
  }}
</style>
</head>
<body>
  <div class="header">
    <div class="brand">
      <span class="brand-box">{BRAND_NAME}</span>
      <span>SCAM STUDIO</span>
    </div>
    <div class="category-tag">{html.escape(analysis.scam_category)}</div>
  </div>

  <div class="hero">
    <div class="hero-icon">
      <svg viewBox="0 0 110 110" width="128" height="128" fill="none">
        <path d="M55 10L100 92H10L55 10Z" fill="#F59E0B" stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round"/>
        <rect x="51" y="38" width="8" height="28" rx="4" fill="#0F172A"/>
        <circle cx="55" cy="77" r="5" fill="#0F172A"/>
      </svg>
    </div>
    <div>
      <h1>{html.escape(headline)}</h1>
      <p>{html.escape(subheadline)}</p>
    </div>
  </div>

  <div>
    <div class="section-label">WARNING SIGNS TO SPOT IN 3 SECONDS</div>
    <div class="signs-wrap">
      {signs_html}
    </div>
  </div>

  <div class="action-box">
    <div class="action-kicker">WHAT TO DO RIGHT NOW</div>
    <div class="action-val">{html.escape(action_text)}</div>
  </div>

  <div class="help-strip">
    <div class="help-item">
      <div class="help-k">CALL HELPLINE</div>
      <div class="help-v">1930</div>
    </div>
    <div class="help-item">
      <div class="help-k">REPORT ONLINE</div>
      <div class="help-v">cybercrime.gov.in</div>
    </div>
    <div class="help-item">
      <div class="help-k">CHAKSHU PORTAL</div>
      <div class="help-v">sancharsaathi.gov.in</div>
    </div>
  </div>

  <div class="footer">
    <span>Public Cyber Awareness Poster • Print &amp; Share Safely</span>
    <span>Generated by {BRAND_NAME} Scam Studio</span>
  </div>
</body>
</html>"""


def generate_poster(analysis: ScamAnalysisResponse) -> PosterArtifact:
    """Generate phone (1080x1920), A4 print (1240x1754), and B&W verification PNG."""
    campaign_dir = get_campaign_dir(analysis.campaign_id)
    poster_dir = campaign_dir / "poster"
    poster_dir.mkdir(parents=True, exist_ok=True)

    try:
        phone_path = poster_dir / "poster_phone.png"
        a4_path = poster_dir / "poster_a4_print.png"
        bw_path = poster_dir / "poster_bw_preview.png"

        with render_session() as render_png:
            render_png(_build_poster_html(analysis, 1080, 1920), phone_path, 1080, 1920, True)
            render_png(_build_poster_html(analysis, 1240, 1754), a4_path, 1240, 1754, True)
        convert_png_to_bw_preview(a4_path, bw_path)

        poster = analysis.poster_content
        headline = poster.headline if poster else analysis.hook
        signs = ", ".join(poster.warning_signs[:3]) if poster else ""
        alt_text = (
            f"Scam awareness poster by {BRAND_NAME}: {headline}. "
            f"Warning signs: {signs}. Report at 1930, cybercrime.gov.in, or Chakshu on sancharsaathi.gov.in."
        )

        return PosterArtifact(
            status="completed",
            phone_url=f"/api/campaigns/{analysis.campaign_id}/files/poster/poster_phone.png",
            a4_url=f"/api/campaigns/{analysis.campaign_id}/files/poster/poster_a4_print.png",
            bw_preview_url=f"/api/campaigns/{analysis.campaign_id}/files/poster/poster_bw_preview.png",
            alt_text=alt_text,
        )
    except Exception as exc:
        return PosterArtifact(status="failed", error=str(exc))
