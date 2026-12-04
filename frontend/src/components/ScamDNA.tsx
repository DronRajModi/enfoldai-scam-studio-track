import { AlertCircle, Check, Copy, Flame, HeartHandshake, MessageCircle, Shield, Target } from "lucide-react";
import { useState } from "react";
import type { ScamAnalysisResponse } from "../types/scam";

interface ScamDNAProps {
  analysis: ScamAnalysisResponse;
}

export function ScamDNA({ analysis }: ScamDNAProps) {
  const [copied, setCopied] = useState(false);

  const handleCopyForward = async () => {
    try {
      await navigator.clipboard.writeText(analysis.family_forward_message);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // ignore clipboard errors
    }
  };

  const encodedMsg = encodeURIComponent(analysis.family_forward_message);
  const whatsappHref = `https://wa.me/?text=${encodedMsg}`;
  const telegramHref = `https://t.me/share/url?url=${encodeURIComponent("https://cybercrime.gov.in/")}&text=${encodedMsg}`;
  const facebookHref = `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent("https://cybercrime.gov.in/")}&quote=${encodedMsg}`;
  const xHref = `https://twitter.com/intent/tweet?text=${encodeURIComponent(analysis.family_forward_message.slice(0, 260))}`;

  const classColor =
    analysis.classification === "Confirmed suspicious pattern"
      ? "border-rose-500/40 bg-rose-500/15 text-rose-200"
      : analysis.classification === "Potentially suspicious"
      ? "border-amber-500/40 bg-amber-500/15 text-amber-200"
      : "border-slate-600 bg-slate-800 text-slate-300";

  return (
    <div className="space-y-5">
      {/* Header Intelligence Card */}
      <div className="glass-card rounded-2xl p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className={`rounded-full border px-3 py-1 text-xs font-bold ${classColor}`}>
                {analysis.classification}
              </span>
              <span className="rounded-full border border-violet-500/30 bg-violet-500/15 px-3 py-1 text-xs font-semibold text-violet-200">
                {analysis.scam_category}
              </span>
              <span className="rounded-full border border-slate-700 bg-slate-900 px-3 py-1 text-xs text-slate-300">
                Confidence: {analysis.confidence}% • Urgency: {analysis.urgency_level}
              </span>
            </div>
            <h2 className="text-xl font-extrabold text-white sm:text-2xl">
              {analysis.scam_name}
            </h2>
            <p className="text-sm leading-relaxed text-slate-300">{analysis.summary}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-[#080D1A] px-3.5 py-2 text-right text-xs">
            <div className="text-slate-400">Analysis Engine</div>
            <div className="font-bold text-cyan-300">
              {analysis.analysis_mode === "gemini_ai" ? "Gemini Multimodal AI" : "Evidence Rule Engine"}
            </div>
          </div>
        </div>

        {/* SCAM DNA Grid */}
        <div className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-amber-500/25 bg-amber-500/5 p-4">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-amber-300">
              <Flame className="h-4 w-4" />
              <span>The Hook</span>
            </div>
            <p className="mt-2 text-sm font-semibold text-white">{analysis.hook}</p>
          </div>

          <div className="rounded-xl border border-violet-500/25 bg-violet-500/5 p-4">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-violet-300">
              <HeartHandshake className="h-4 w-4" />
              <span>Emotion Exploited</span>
            </div>
            <p className="mt-2 text-sm font-semibold text-white">{analysis.emotion_exploited}</p>
            <p className="mt-1 text-xs text-slate-400">{analysis.psychological_tactic}</p>
          </div>

          <div className="rounded-xl border border-cyan-500/25 bg-cyan-500/5 p-4">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-cyan-300">
              <Target className="h-4 w-4" />
              <span>Target Audience</span>
            </div>
            <div className="mt-2 flex flex-wrap gap-1.5">
              {analysis.target_audience.map((t, i) => (
                <span
                  key={i}
                  className="rounded-md bg-cyan-500/15 px-2 py-0.5 text-xs font-semibold text-cyan-200"
                >
                  {t}
                </span>
              ))}
            </div>
          </div>

          <div className="rounded-xl border border-emerald-500/25 bg-emerald-500/5 p-4">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-emerald-300">
              <Shield className="h-4 w-4" />
              <span>Safe Next Step</span>
            </div>
            <p className="mt-2 text-sm font-semibold text-white">
              {analysis.safe_actions[0] || "Verify via official apps only"}
            </p>
          </div>
        </div>
      </div>

      {/* Evidence-based Warning Signs */}
      <div className="glass-card rounded-2xl p-6">
        <h3 className="flex items-center gap-2 text-base font-bold text-white">
          <AlertCircle className="h-5 w-5 text-amber-400" />
          <span>Evidence-Based Warning Signs ({analysis.warning_signs.length})</span>
        </h3>
        <div className="mt-4 grid gap-3 md:grid-cols-2">
          {analysis.warning_signs.map((w, idx) => (
            <div
              key={idx}
              className="rounded-xl border border-slate-800 bg-[#090F1E] p-4"
            >
              <div className="flex items-center gap-2">
                <span className="flex h-6 w-6 items-center justify-center rounded-md bg-amber-500/20 text-xs font-bold text-amber-300">
                  {idx + 1}
                </span>
                <h4 className="text-sm font-bold text-white">{w.sign}</h4>
              </div>
              <div className="mt-2 rounded-lg border border-slate-800 bg-[#060912] px-3 py-2 text-xs text-cyan-200">
                <span className="font-semibold text-slate-400">Evidence: </span>
                &ldquo;{w.evidence}&rdquo;
              </div>
              <p className="mt-2 text-xs leading-relaxed text-slate-300">{w.explanation}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Family Forward Mode + Official Guidance */}
      <div className="grid gap-5 lg:grid-cols-2">
        <div className="glass-card rounded-2xl p-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <MessageCircle className="h-5 w-5 text-emerald-400" />
              <h3 className="text-sm font-bold text-white">
                FAMILY FORWARD MODE (WHATSAPP READY)
              </h3>
            </div>
            <div className="flex flex-wrap items-center gap-1.5">
              <button
                type="button"
                onClick={handleCopyForward}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1.5 text-xs font-semibold text-slate-200 hover:bg-slate-800"
              >
                {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
                <span>{copied ? "Copied!" : "Copy"}</span>
              </button>
              <a
                href={whatsappHref}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-2.5 py-1.5 text-xs font-bold text-white hover:bg-emerald-500"
              >
                WhatsApp
              </a>
              <a
                href={telegramHref}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 rounded-lg bg-sky-600 px-2.5 py-1.5 text-xs font-bold text-white hover:bg-sky-500"
              >
                Telegram
              </a>
              <a
                href={facebookHref}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-2.5 py-1.5 text-xs font-bold text-white hover:bg-blue-500"
              >
                Facebook
              </a>
              <a
                href={xHref}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs font-bold text-white hover:bg-slate-700"
              >
                X
              </a>
            </div>
          </div>
          <p className="mt-3 whitespace-pre-wrap rounded-xl border border-emerald-500/20 bg-emerald-950/20 p-4 text-sm leading-relaxed text-slate-100">
            {analysis.family_forward_message}
          </p>
        </div>

        <div className="glass-card rounded-2xl p-5">
          <h3 className="text-sm font-bold uppercase tracking-wider text-cyan-300">
            Approved Official Guidance
          </h3>
          <div className="mt-3 space-y-2.5">
            {analysis.official_guidance.map((g, idx) => (
              <div
                key={idx}
                className="rounded-xl border border-slate-800 bg-[#090F1D] p-3"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-white">{g.label}</span>
                  <span className="rounded bg-cyan-500/15 px-2 py-0.5 text-xs font-bold text-cyan-300">
                    {g.source}
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-300">{g.instruction}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
