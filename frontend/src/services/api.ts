import type {
  CampaignBundle,
  CampaignSummaryItem,
  CarouselArtifact,
  PosterArtifact,
  ReelArtifact,
  SampleManifest,
  ScamAnalysisResponse,
} from "../types/scam";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "";

export function assetUrl(path?: string | null): string {
  if (!path) return "";
  if (path.startsWith("http")) return path;
  return `${API_BASE}${path}`;
}

async function handleJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) message = typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail);
    } catch {
      // ignore json parse failure
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/api/health`);
  return handleJson<{
    status: string;
    brand: string;
    studio: string;
    gemini_configured: boolean;
    gemini_model: string;
    browser_renderer_available: boolean;
    ffmpeg_available: boolean;
  }>(res);
}

export async function analyzeScam(payload: {
  inputType: "text" | "image" | "audio" | "url";
  language: string;
  audience: string;
  textInput?: string;
  contextNote?: string;
  urlInput?: string;
  file?: File | null;
}): Promise<ScamAnalysisResponse> {
  const form = new FormData();
  form.append("input_type", payload.inputType);
  form.append("language", payload.language);
  form.append("audience", payload.audience);
  form.append("text_input", payload.textInput || "");
  form.append("context_note", payload.contextNote || "");
  form.append("url_input", payload.urlInput || "");
  if (payload.file) {
    form.append("file", payload.file);
  }
  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    body: form,
  });
  return handleJson<ScamAnalysisResponse>(res);
}

export async function generateCarousel(campaignId: string): Promise<CarouselArtifact> {
  const res = await fetch(`${API_BASE}/api/generate/carousel`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ campaign_id: campaignId }),
  });
  return handleJson<CarouselArtifact>(res);
}

export async function generatePoster(campaignId: string): Promise<PosterArtifact> {
  const res = await fetch(`${API_BASE}/api/generate/poster`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ campaign_id: campaignId }),
  });
  return handleJson<PosterArtifact>(res);
}

export async function generateReel(campaignId: string): Promise<ReelArtifact> {
  const res = await fetch(`${API_BASE}/api/generate/reel`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ campaign_id: campaignId }),
  });
  return handleJson<ReelArtifact>(res);
}

export async function generateAllFormats(campaignId: string): Promise<CampaignBundle> {
  const res = await fetch(`${API_BASE}/api/generate/all`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ campaign_id: campaignId }),
  });
  return handleJson<CampaignBundle>(res);
}

export async function fetchCampaigns(): Promise<CampaignSummaryItem[]> {
  const res = await fetch(`${API_BASE}/api/campaigns`);
  const data = await handleJson<{ campaigns: CampaignSummaryItem[] }>(res);
  return data.campaigns || [];
}

export async function fetchCampaignById(campaignId: string): Promise<CampaignBundle> {
  const res = await fetch(`${API_BASE}/api/campaigns/${campaignId}`);
  return handleJson<CampaignBundle>(res);
}

export async function fetchSamples(): Promise<SampleManifest[]> {
  const res = await fetch(`${API_BASE}/api/samples`);
  const data = await handleJson<{ samples: SampleManifest[] }>(res);
  return data.samples || [];
}
