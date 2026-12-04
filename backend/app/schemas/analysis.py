"""Pydantic schemas for scam analysis, safety checks, and trust shield."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class WarningSignItem(BaseModel):
    sign: str = Field(..., description="Short, plain-language warning sign")
    evidence: str = Field(..., description="Exact sanitized clue from the submitted input")
    explanation: str = Field(..., description="Simple explanation of why this is a red flag")


class OfficialGuidanceItem(BaseModel):
    source: str
    label: str
    url_or_number: str
    instruction: str


class TrustShieldReport(BaseModel):
    pii_redacted_count: int = 0
    pii_breakdown: dict[str, int] = Field(default_factory=dict)
    faces_blurred: int = 0
    qr_codes_blurred: int = 0
    ocr_pii_boxes_blurred: int = 0
    links_disabled_count: int = 0
    disabled_links: list[str] = Field(default_factory=list)
    official_guidance_verified: bool = True
    language_validation_status: str = "verified"
    image_safety_status: Literal["passed", "not_applicable", "failed"] = "not_applicable"
    safety_warnings: list[str] = Field(default_factory=list)


class CarouselSlideContent(BaseModel):
    slide_number: int
    role: str
    headline: str
    body: str
    visual_cue: str = "shield"


class PosterContent(BaseModel):
    headline: str
    subheadline: str
    warning_signs: list[str]
    action_text: str
    official_help_line: str


class ReelSceneContent(BaseModel):
    scene_number: int
    duration_seconds: float
    title: str
    caption: str
    narration: str
    visual_cue: str = "alert"


class ScamAnalysisResponse(BaseModel):
    campaign_id: str
    scam_name: str
    scam_category: str
    classification: Literal[
        "Confirmed suspicious pattern",
        "Potentially suspicious",
        "Insufficient evidence",
    ]
    confidence: int = Field(ge=0, le=100)
    urgency_level: Literal["High", "Medium", "Low"] = "High"
    summary: str
    hook: str
    psychological_tactic: str
    emotion_exploited: str = "Fear and Urgency"
    warning_signs: list[WarningSignItem] = Field(default_factory=list)
    target_audience: list[str] = Field(default_factory=list)
    potential_risks: list[str] = Field(default_factory=list)
    safe_actions: list[str] = Field(default_factory=list)
    official_guidance: list[OfficialGuidanceItem] = Field(default_factory=list)
    family_forward_message: str = ""
    language: str = "en"
    audience: str = "General public"
    input_type: Literal["text", "image", "audio", "url"] = "text"
    sanitized_text: str = ""
    sanitized_image_url: str | None = None
    extracted_transcript: str | None = None
    analysis_mode: Literal["gemini_ai", "fallback_rule_engine"] = "fallback_rule_engine"
    safety_notes: list[str] = Field(default_factory=list)
    trust_shield: TrustShieldReport = Field(default_factory=TrustShieldReport)
    carousel_slides: list[CarouselSlideContent] = Field(default_factory=list)
    poster_content: PosterContent | None = None
    reel_scenes: list[ReelSceneContent] = Field(default_factory=list)
    created_at: str = ""
