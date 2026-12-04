export interface WarningSignItem {
  sign: string;
  evidence: string;
  explanation: string;
}

export interface OfficialGuidanceItem {
  source: string;
  label: string;
  url_or_number: string;
  instruction: string;
}

export interface TrustShieldReport {
  pii_redacted_count: number;
  pii_breakdown: Record<string, number>;
  faces_blurred: number;
  qr_codes_blurred: number;
  ocr_pii_boxes_blurred: number;
  links_disabled_count: number;
  disabled_links: string[];
  official_guidance_verified: boolean;
  language_validation_status: string;
  image_safety_status: "passed" | "not_applicable" | "failed";
  safety_warnings: string[];
}

export interface CarouselSlideContent {
  slide_number: number;
  role: string;
  headline: string;
  body: string;
  visual_cue: string;
}

export interface PosterContent {
  headline: string;
  subheadline: string;
  warning_signs: string[];
  action_text: string;
  official_help_line: string;
}

export interface ReelSceneContent {
  scene_number: number;
  duration_seconds: number;
  title: string;
  caption: string;
  narration: string;
  visual_cue: string;
}

export interface ScamAnalysisResponse {
  campaign_id: string;
  scam_name: string;
  scam_category: string;
  classification: "Confirmed suspicious pattern" | "Potentially suspicious" | "Insufficient evidence";
  confidence: number;
  urgency_level: "High" | "Medium" | "Low";
  summary: string;
  hook: string;
  psychological_tactic: string;
  emotion_exploited: string;
  warning_signs: WarningSignItem[];
  target_audience: string[];
  potential_risks: string[];
  safe_actions: string[];
  official_guidance: OfficialGuidanceItem[];
  family_forward_message: string;
  language: string;
  audience: string;
  input_type: "text" | "image" | "audio" | "url";
  sanitized_text: string;
  sanitized_image_url?: string | null;
  extracted_transcript?: string | null;
  analysis_mode: "gemini_ai" | "fallback_rule_engine";
  safety_notes: string[];
  trust_shield: TrustShieldReport;
  carousel_slides: CarouselSlideContent[];
  poster_content?: PosterContent | null;
  reel_scenes: ReelSceneContent[];
  created_at: string;
}

export interface CarouselArtifact {
  status: "completed" | "failed";
  slides: {
    slide_number: number;
    role: string;
    headline: string;
    body: string;
    image_url: string;
    alt_text: string;
    size_bytes: number;
  }[];
  zip_url?: string | null;
  alt_texts: string[];
  error?: string | null;
}

export interface PosterArtifact {
  status: "completed" | "failed";
  phone_url?: string | null;
  a4_url?: string | null;
  bw_preview_url?: string | null;
  alt_text: string;
  error?: string | null;
}

export interface ReelArtifact {
  status: "completed" | "incomplete" | "failed";
  video_url?: string | null;
  audio_url?: string | null;
  captions_srt_url?: string | null;
  duration_seconds: number;
  scenes: {
    scene_number: number;
    title: string;
    duration_seconds: number;
    caption: string;
    narration: string;
    image_url: string;
  }[];
  script_text: string;
  error?: string | null;
}

export interface CampaignBundle {
  campaign_id: string;
  analysis: ScamAnalysisResponse;
  carousel?: CarouselArtifact | null;
  poster?: PosterArtifact | null;
  reel?: ReelArtifact | null;
  generated_at: string;
}

export interface CampaignSummaryItem {
  campaign_id: string;
  scam_name: string;
  scam_category: string;
  classification: string;
  confidence: number;
  language: string;
  audience: string;
  input_type: string;
  created_at: string;
  has_carousel: boolean;
  has_poster: boolean;
  has_reel: boolean;
  preview_poster?: string | null;
  preview_slide?: string | null;
}

export interface SampleManifest {
  slug: string;
  title: string;
  scam_category: string;
  description: string;
  original_input_preview: string;
  sanitized_input_preview: string;
  en_analysis_url: string;
  hi_analysis_url: string;
  en_carousel_slides: string[];
  hi_carousel_slides: string[];
  en_carousel_zip: string;
  hi_carousel_zip: string;
  en_poster_phone: string;
  en_poster_a4: string;
  hi_poster_phone: string;
  hi_poster_a4: string;
  en_reel_mp4?: string | null;
  hi_reel_mp4?: string | null;
}
