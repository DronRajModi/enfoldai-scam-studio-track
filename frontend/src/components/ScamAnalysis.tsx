import { Film, FileImage, Layers, Loader2, Sparkles } from "lucide-react";
import type { ScamAnalysisResponse } from "../types/scam";
import { ScamDNA } from "./ScamDNA";
import { TrustShield } from "./TrustShield";

interface ScamAnalysisProps {
  analysis: ScamAnalysisResponse;
  generating: string | null;
  onGenerateAll: () => void;
  onGenerateOne: (format: "carousel" | "poster" | "reel") => void;
}

export function ScamAnalysis({
  analysis,
  generating,
  onGenerateAll,
  onGenerateOne,
}: ScamAnalysisProps) {
  return (
    <div className="space-y-6">
      {/* One-Click Studio Generation Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-violet-500/30 bg-gradient-to-r from-violet-950/60 via-[#0F172A] to-cyan-950/50 p-5">
        <div>
          <h3 className="text-base font-extrabold text-white">
            Ready to Generate Awareness Formats
          </h3>
          <p className="text-xs text-slate-300">
            One-click generation creates EnfoldAI-branded Carousel slides, Phone &amp; A4 Posters, and a narrated 9:16 Reel.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            type="button"
            disabled={Boolean(generating)}
            onClick={onGenerateAll}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-cyan-500 px-5 py-2.5 text-sm font-bold text-white shadow-lg shadow-violet-600/25 transition hover:opacity-95 disabled:opacity-50"
          >
            {generating === "all" ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Sparkles className="h-4 w-4" />
            )}
            <span>{generating === "all" ? "Generating All Formats..." : "Generate Full Campaign"}</span>
          </button>

          <button
            type="button"
            disabled={Boolean(generating)}
            onClick={() => onGenerateOne("carousel")}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2.5 text-xs font-semibold text-slate-200 hover:bg-slate-800 disabled:opacity-50"
          >
            {generating === "carousel" ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Layers className="h-3.5 w-3.5" />}
            <span>Carousel</span>
          </button>

          <button
            type="button"
            disabled={Boolean(generating)}
            onClick={() => onGenerateOne("poster")}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2.5 text-xs font-semibold text-slate-200 hover:bg-slate-800 disabled:opacity-50"
          >
            {generating === "poster" ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <FileImage className="h-3.5 w-3.5" />}
            <span>Poster</span>
          </button>

          <button
            type="button"
            disabled={Boolean(generating)}
            onClick={() => onGenerateOne("reel")}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2.5 text-xs font-semibold text-slate-200 hover:bg-slate-800 disabled:opacity-50"
          >
            {generating === "reel" ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Film className="h-3.5 w-3.5" />}
            <span>Reel</span>
          </button>
        </div>
      </div>

      <TrustShield
        report={analysis.trust_shield}
        sanitizedImageUrl={analysis.sanitized_image_url}
        safetyNotes={analysis.safety_notes}
      />

      <ScamDNA analysis={analysis} />

      <div className="glass-card rounded-2xl p-5">
        <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
          Sanitized Input Text (After PII &amp; Link Redaction)
        </div>
        <pre className="mt-2 whitespace-pre-wrap rounded-xl border border-slate-800 bg-[#060912] p-3.5 font-mono text-xs leading-relaxed text-slate-300">
          {analysis.sanitized_text}
        </pre>
      </div>
    </div>
  );
}
