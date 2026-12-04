"""Pydantic schemas for campaign generation requests and artifacts."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field

from app.schemas.analysis import ScamAnalysisResponse


class GenerateRequest(BaseModel):
    campaign_id: str
    language: str | None = None
    audience: str | None = None


class CarouselArtifact(BaseModel):
    status: Literal["completed", "failed"] = "completed"
    slides: list[dict] = Field(default_factory=list)
    zip_url: str | None = None
    alt_texts: list[str] = Field(default_factory=list)
    error: str | None = None


class PosterArtifact(BaseModel):
    status: Literal["completed", "failed"] = "completed"
    phone_url: str | None = None
    a4_url: str | None = None
    bw_preview_url: str | None = None
    alt_text: str = ""
    error: str | None = None


class ReelArtifact(BaseModel):
    status: Literal["completed", "incomplete", "failed"] = "incomplete"
    video_url: str | None = None
    audio_url: str | None = None
    captions_srt_url: str | None = None
    duration_seconds: float = 0.0
    scenes: list[dict] = Field(default_factory=list)
    script_text: str = ""
    error: str | None = None


class CampaignBundle(BaseModel):
    campaign_id: str
    analysis: ScamAnalysisResponse
    carousel: CarouselArtifact | None = None
    poster: PosterArtifact | None = None
    reel: ReelArtifact | None = None
    generated_at: str = ""
