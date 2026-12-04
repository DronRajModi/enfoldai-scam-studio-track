"""FastAPI REST endpoints for EnfoldAI Scam Studio."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.config import (
    BRAND_NAME,
    CAMPAIGNS_DIR,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    OFFICIAL_GUIDANCE,
    SAMPLES_DIR,
    STUDIO_NAME,
    SUPPORTED_AUDIENCES,
    SUPPORTED_LANGUAGES,
)
from app.schemas.analysis import ScamAnalysisResponse
from app.schemas.campaign import (
    CampaignBundle,
    CarouselArtifact,
    GenerateRequest,
    PosterArtifact,
    ReelArtifact,
)
from app.services.carousel_generator import generate_carousel
from app.services.poster_generator import generate_poster
from app.services.reel_generator import generate_reel
from app.services.render_service import find_browser_executable
from app.services.scam_analyzer import run_scam_analysis
from app.utils.file_utils import (
    generate_campaign_id,
    get_campaign_dir,
    load_json,
    save_json,
    validate_upload_extension,
    validate_upload_size,
)

router = APIRouter(prefix="/api", tags=["Scam Studio API"])


def _load_analysis_or_404(campaign_id: str) -> ScamAnalysisResponse:
    c_dir = get_campaign_dir(campaign_id)
    data = load_json(c_dir / "analysis.json")
    if not data:
        raise HTTPException(status_code=404, detail=f"Campaign '{campaign_id}' not found.")
    return ScamAnalysisResponse(**data)


def _save_bundle_part(campaign_id: str, analysis: ScamAnalysisResponse, **updates) -> CampaignBundle:
    c_dir = get_campaign_dir(campaign_id)
    existing = load_json(c_dir / "campaign.json") or {}
    bundle_dict = {
        "campaign_id": campaign_id,
        "analysis": analysis.model_dump(),
        "carousel": existing.get("carousel"),
        "poster": existing.get("poster"),
        "reel": existing.get("reel"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    for k, v in updates.items():
        if v is not None:
            bundle_dict[k] = v.model_dump() if hasattr(v, "model_dump") else v
    save_json(c_dir / "campaign.json", bundle_dict)
    return CampaignBundle(**bundle_dict)


@router.get("/health")
def health_check():
    import imageio_ffmpeg

    try:
        ffmpeg_ok = bool(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception:
        ffmpeg_ok = False

    return {
        "status": "ok",
        "brand": BRAND_NAME,
        "studio": STUDIO_NAME,
        "gemini_configured": bool(GEMINI_API_KEY),
        "gemini_model": GEMINI_MODEL,
        "browser_renderer_available": bool(find_browser_executable()),
        "ffmpeg_available": ffmpeg_ok,
        "supported_languages": SUPPORTED_LANGUAGES,
        "supported_audiences": SUPPORTED_AUDIENCES,
        "official_guidance": OFFICIAL_GUIDANCE,
    }


@router.post("/analyze", response_model=ScamAnalysisResponse)
async def analyze_scam(
    input_type: str = Form("text"),
    language: str = Form("en"),
    audience: str = Form("General public"),
    text_input: str = Form(""),
    context_note: str = Form(""),
    url_input: str = Form(""),
    file: UploadFile | None = File(None),
):
    if input_type not in ("text", "image", "audio", "url"):
        raise HTTPException(status_code=400, detail="input_type must be one of: text, image, audio, url.")

    campaign_id = generate_campaign_id()
    campaign_dir = get_campaign_dir(campaign_id)
    uploaded_path: Path | None = None

    if input_type in ("image", "audio"):
        if file is None or not file.filename:
            raise HTTPException(status_code=400, detail=f"Please upload a valid {input_type} file.")
        ext_ok, ext_or_err = validate_upload_extension(file.filename, input_type)
        if not ext_ok:
            raise HTTPException(status_code=400, detail=ext_or_err)

        content = await file.read()
        size_ok, size_err = validate_upload_size(len(content))
        if not size_ok:
            raise HTTPException(status_code=400, detail=size_err)

        uploaded_path = campaign_dir / f"raw_upload{ext_or_err}"
        uploaded_path.write_bytes(content)

    elif input_type == "text" and not text_input.strip():
        raise HTTPException(status_code=400, detail="Please paste suspicious text or a scam story to analyze.")

    elif input_type == "url" and not url_input.strip():
        raise HTTPException(status_code=400, detail="Please provide a public news or advisory URL.")

    analysis, err = run_scam_analysis(
        campaign_id=campaign_id,
        input_type=input_type,
        language=language,
        audience=audience,
        text_input=text_input,
        context_note=context_note,
        url_input=url_input,
        uploaded_file_path=uploaded_path,
    )
    if err or analysis is None:
        raise HTTPException(status_code=422, detail=err or "Analysis failed.")

    _save_bundle_part(campaign_id, analysis)
    return analysis


@router.post("/generate/carousel", response_model=CarouselArtifact)
def api_generate_carousel(req: GenerateRequest):
    analysis = _load_analysis_or_404(req.campaign_id)
    artifact = generate_carousel(analysis)
    _save_bundle_part(req.campaign_id, analysis, carousel=artifact)
    return artifact


@router.post("/generate/poster", response_model=PosterArtifact)
def api_generate_poster(req: GenerateRequest):
    analysis = _load_analysis_or_404(req.campaign_id)
    artifact = generate_poster(analysis)
    _save_bundle_part(req.campaign_id, analysis, poster=artifact)
    return artifact


@router.post("/generate/reel", response_model=ReelArtifact)
def api_generate_reel(req: GenerateRequest):
    analysis = _load_analysis_or_404(req.campaign_id)
    artifact = generate_reel(analysis)
    _save_bundle_part(req.campaign_id, analysis, reel=artifact)
    return artifact


@router.post("/generate/all", response_model=CampaignBundle)
def api_generate_all(req: GenerateRequest):
    analysis = _load_analysis_or_404(req.campaign_id)
    carousel = generate_carousel(analysis)
    poster = generate_poster(analysis)
    reel = generate_reel(analysis)
    return _save_bundle_part(
        req.campaign_id,
        analysis,
        carousel=carousel,
        poster=poster,
        reel=reel,
    )


@router.get("/campaigns")
def list_campaigns():
    items: list[dict] = []
    if not CAMPAIGNS_DIR.exists():
        return {"campaigns": []}

    for c_dir in sorted(CAMPAIGNS_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if not c_dir.is_dir():
            continue
        analysis_data = load_json(c_dir / "analysis.json")
        if not analysis_data:
            continue
        bundle_data = load_json(c_dir / "campaign.json") or {}
        items.append(
            {
                "campaign_id": analysis_data["campaign_id"],
                "scam_name": analysis_data["scam_name"],
                "scam_category": analysis_data["scam_category"],
                "classification": analysis_data["classification"],
                "confidence": analysis_data["confidence"],
                "language": analysis_data["language"],
                "audience": analysis_data["audience"],
                "input_type": analysis_data["input_type"],
                "created_at": analysis_data.get("created_at", ""),
                "has_carousel": bool((bundle_data.get("carousel") or {}).get("status") == "completed"),
                "has_poster": bool((bundle_data.get("poster") or {}).get("status") == "completed"),
                "has_reel": bool((bundle_data.get("reel") or {}).get("status") == "completed"),
                "preview_poster": (bundle_data.get("poster") or {}).get("phone_url"),
                "preview_slide": (((bundle_data.get("carousel") or {}).get("slides") or [{}])[0]).get("image_url"),
            }
        )
    return {"campaigns": items}


@router.get("/campaigns/{campaign_id}", response_model=CampaignBundle)
def get_campaign(campaign_id: str):
    c_dir = get_campaign_dir(campaign_id)
    bundle = load_json(c_dir / "campaign.json")
    if bundle:
        return CampaignBundle(**bundle)
    analysis = _load_analysis_or_404(campaign_id)
    return CampaignBundle(campaign_id=campaign_id, analysis=analysis)


@router.get("/campaigns/{campaign_id}/files/{file_path:path}")
def download_campaign_file(campaign_id: str, file_path: str):
    c_dir = get_campaign_dir(campaign_id).resolve()
    target = (c_dir / file_path).resolve()
    if not str(target).startswith(str(c_dir)) or not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Requested file not found.")
    return FileResponse(path=target, filename=target.name)


@router.get("/samples")
def list_samples():
    """Return metadata & asset URLs for all synthetic sample campaigns in /samples."""
    samples: list[dict] = []
    if not SAMPLES_DIR.exists():
        return {"samples": []}

    for s_dir in sorted(SAMPLES_DIR.iterdir()):
        if not s_dir.is_dir():
            continue
        manifest = load_json(s_dir / "sample_manifest.json")
        if manifest:
            samples.append(manifest)
    return {"samples": samples}


@router.get("/samples/{sample_slug}/files/{file_path:path}")
def serve_sample_file(sample_slug: str, file_path: str):
    base = (SAMPLES_DIR / sample_slug).resolve()
    target = (base / file_path).resolve()
    if not str(target).startswith(str(SAMPLES_DIR.resolve())) or not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Sample file not found.")
    return FileResponse(path=target, filename=target.name)
