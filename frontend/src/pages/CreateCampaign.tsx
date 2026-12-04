import { motion } from "framer-motion";
import { AlertTriangle, FileImage, Film, Layers, Loader2, ShieldAlert, Sparkles } from "lucide-react";
import { useState } from "react";
import { CarouselPreview } from "../components/CarouselPreview";
import { LanguageSelector } from "../components/LanguageSelector";
import { PosterPreview } from "../components/PosterPreview";
import { ReelPreview } from "../components/ReelPreview";
import { ScamAnalysis } from "../components/ScamAnalysis";
import { UploadZone } from "../components/UploadZone";
import {
  analyzeScam,
  generateAllFormats,
  generateCarousel,
  generatePoster,
  generateReel,
} from "../services/api";
import type {
  CarouselArtifact,
  PosterArtifact,
  ReelArtifact,
  ScamAnalysisResponse,
} from "../types/scam";

export function CreateCampaign() {
  const [inputType, setInputType] = useState<"text" | "image" | "audio" | "url">("text");
  const [language, setLanguage] = useState("hi");
  const [audience, setAudience] = useState("General public");
  const [textInput, setTextInput] = useState("");
  const [contextNote, setContextNote] = useState("");
  const [urlInput, setUrlInput] = useState("");
  const [file, setFile] = useState<File | null>(null);

  const [analyzing, setAnalyzing] = useState(false);
  const [generating, setGenerating] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [analysis, setAnalysis] = useState<ScamAnalysisResponse | null>(null);
  const [carousel, setCarousel] = useState<CarouselArtifact | null>(null);
  const [poster, setPoster] = useState<PosterArtifact | null>(null);
  const [reel, setReel] = useState<ReelArtifact | null>(null);
  const [activeTab, setActiveTab] = useState<"intelligence" | "carousel" | "poster" | "reel">(
    "intelligence"
  );

  const handleAnalyze = async () => {
    setError(null);
    setAnalyzing(true);
    setCarousel(null);
    setPoster(null);
    setReel(null);
    setActiveTab("intelligence");

    try {
      const res = await analyzeScam({
        inputType,
        language,
        audience,
        textInput,
        contextNote,
        urlInput,
        file,
      });
      setAnalysis(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze input.");
    } finally {
      setAnalyzing(false);
    }
  };

  const handleGenerateAll = async () => {
    if (!analysis) return;
    setError(null);
    setGenerating("all");
    try {
      const bundle = await generateAllFormats(analysis.campaign_id);
      if (bundle.carousel) setCarousel(bundle.carousel);
      if (bundle.poster) setPoster(bundle.poster);
      if (bundle.reel) setReel(bundle.reel);
      setActiveTab("carousel");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Generation failed.");
    } finally {
      setGenerating(null);
    }
  };

  const handleGenerateOne = async (fmt: "carousel" | "poster" | "reel") => {
    if (!analysis) return;
    setError(null);
    setGenerating(fmt);
    try {
      if (fmt === "carousel") {
        setCarousel(await generateCarousel(analysis.campaign_id));
        setActiveTab("carousel");
      } else if (fmt === "poster") {
        setPoster(await generatePoster(analysis.campaign_id));
        setActiveTab("poster");
      } else {
        setReel(await generateReel(analysis.campaign_id));
        setActiveTab("reel");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : `Failed to generate ${fmt}.`);
    } finally {
      setGenerating(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-extrabold text-white">Create Awareness Campaign</h1>
          <p className="text-sm text-slate-400">
            Submit any suspicious message, screenshot, QR code, call audio, or article URL.
          </p>
        </div>
      </div>

      {/* Input & Configuration Panel */}
      <div className="glass-card rounded-2xl p-5 sm:p-6 space-y-5">
        <UploadZone
          inputType={inputType}
          onInputTypeChange={setInputType}
          textInput={textInput}
          onTextInputChange={setTextInput}
          contextNote={contextNote}
          onContextNoteChange={setContextNote}
          urlInput={urlInput}
          onUrlInputChange={setUrlInput}
          file={file}
          onFileChange={setFile}
        />

        <LanguageSelector
          language={language}
          onLanguageChange={setLanguage}
          audience={audience}
          onAudienceChange={setAudience}
        />

        {error && (
          <div className="flex items-center gap-2 rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
            <AlertTriangle className="h-4 w-4 shrink-0 text-rose-400" />
            <span>{error}</span>
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
          <div className="text-xs text-slate-400">
            Privacy Shield automatically redacts phones, UPI IDs, accounts, faces, QR codes, and links before AI analysis.
          </div>
          <button
            type="button"
            disabled={analyzing}
            onClick={handleAnalyze}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-cyan-500 px-6 py-3 text-sm font-extrabold uppercase tracking-wide text-white shadow-lg shadow-violet-600/30 transition hover:opacity-95 disabled:opacity-60"
          >
            {analyzing ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Sanitizing &amp; Analyzing...</span>
              </>
            ) : (
              <>
                <ShieldAlert className="h-4 w-4" />
                <span>ANALYZE SCAM</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Processing Animation */}
      {analyzing && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="glass-card flex items-center gap-4 rounded-2xl p-6"
        >
          <Sparkles className="h-8 w-8 animate-pulse text-cyan-400" />
          <div>
            <div className="text-sm font-bold text-white">
              Running Privacy Redaction &amp; Scam Intelligence...
            </div>
            <p className="text-xs text-slate-400">
              Masking personal details, extracting evidence-backed warning signs, and preparing multilingual assets.
            </p>
          </div>
        </motion.div>
      )}

      {/* Analysis & Generated Format Tabs */}
      {analysis && !analyzing && (
        <div className="space-y-5">
          <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-3">
            {[
              { id: "intelligence", label: "Scam DNA & Trust Shield", icon: ShieldAlert, ready: true },
              { id: "carousel", label: "Carousel (7 Slides)", icon: Layers, ready: Boolean(carousel) },
              { id: "poster", label: "Poster (Phone & A4)", icon: FileImage, ready: Boolean(poster) },
              { id: "reel", label: "9:16 Video Reel", icon: Film, ready: Boolean(reel) },
            ].map(({ id, label, icon: Icon, ready }) => (
              <button
                key={id}
                type="button"
                onClick={() => setActiveTab(id as typeof activeTab)}
                className={`inline-flex items-center gap-2 rounded-xl border px-4 py-2 text-xs font-bold transition sm:text-sm ${
                  activeTab === id
                    ? "border-violet-500 bg-violet-600/20 text-white"
                    : "border-slate-800 bg-slate-900/60 text-slate-400 hover:text-white"
                }`}
              >
                <Icon className="h-4 w-4" />
                <span>{label}</span>
                {ready && id !== "intelligence" && (
                  <span className="h-2 w-2 rounded-full bg-emerald-400" />
                )}
              </button>
            ))}
          </div>

          {activeTab === "intelligence" && (
            <ScamAnalysis
              analysis={analysis}
              generating={generating}
              onGenerateAll={handleGenerateAll}
              onGenerateOne={handleGenerateOne}
            />
          )}

          {activeTab === "carousel" && (
            <div className="glass-card rounded-2xl p-5 sm:p-6">
              {carousel ? (
                <CarouselPreview carousel={carousel} shareText={analysis.family_forward_message} />
              ) : (
                <div className="text-center py-8 space-y-3">
                  <p className="text-sm text-slate-300">Carousel has not been generated yet.</p>
                  <button
                    type="button"
                    onClick={() => handleGenerateOne("carousel")}
                    disabled={Boolean(generating)}
                    className="rounded-xl bg-violet-600 px-5 py-2.5 text-xs font-bold text-white"
                  >
                    {generating === "carousel" ? "Generating..." : "Generate Carousel Now"}
                  </button>
                </div>
              )}
            </div>
          )}

          {activeTab === "poster" && (
            <div className="glass-card rounded-2xl p-5 sm:p-6">
              {poster ? (
                <PosterPreview poster={poster} shareText={analysis.family_forward_message} />
              ) : (
                <div className="text-center py-8 space-y-3">
                  <p className="text-sm text-slate-300">Poster has not been generated yet.</p>
                  <button
                    type="button"
                    onClick={() => handleGenerateOne("poster")}
                    disabled={Boolean(generating)}
                    className="rounded-xl bg-violet-600 px-5 py-2.5 text-xs font-bold text-white"
                  >
                    {generating === "poster" ? "Generating..." : "Generate Poster Now"}
                  </button>
                </div>
              )}
            </div>
          )}

          {activeTab === "reel" && (
            <div className="glass-card rounded-2xl p-5 sm:p-6">
              {reel ? (
                <ReelPreview reel={reel} shareText={analysis.family_forward_message} />
              ) : (
                <div className="text-center py-8 space-y-3">
                  <p className="text-sm text-slate-300">Reel has not been generated yet.</p>
                  <button
                    type="button"
                    onClick={() => handleGenerateOne("reel")}
                    disabled={Boolean(generating)}
                    className="rounded-xl bg-violet-600 px-5 py-2.5 text-xs font-bold text-white"
                  >
                    {generating === "reel" ? "Generating Reel (TTS + FFmpeg)..." : "Generate Reel Now"}
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
