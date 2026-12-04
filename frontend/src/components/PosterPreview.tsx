import { Download, Printer, Smartphone } from "lucide-react";
import { useState } from "react";
import { assetUrl } from "../services/api";
import type { PosterArtifact } from "../types/scam";
import { WhatsAppShareButton } from "./WhatsAppShareButton";

interface PosterPreviewProps {
  poster: PosterArtifact;
  shareText?: string;
}

export function PosterPreview({ poster, shareText = "" }: PosterPreviewProps) {
  const [variant, setVariant] = useState<"phone" | "a4" | "bw">("phone");

  if (poster.status !== "completed") {
    return (
      <div className="rounded-2xl border border-rose-500/30 bg-rose-500/10 p-6 text-sm text-rose-200">
        Poster generation failed: {poster.error || "Unknown error"}
      </div>
    );
  }

  const activeUrl =
    variant === "phone"
      ? poster.phone_url
      : variant === "a4"
      ? poster.a4_url
      : poster.bw_preview_url;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-base font-bold text-white">
            Awareness Poster (Phone 9:16 + A4 Print + B&amp;W Verified)
          </h3>
          <p className="text-xs text-slate-400">
            Designed to land in 3 seconds and stay legible in black-and-white print on a shop counter.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {activeUrl && (
            <WhatsAppShareButton
              fileUrl={activeUrl}
              fileName={`scam_studio_poster_${variant}.png`}
              mimeType="image/png"
              title="EnfoldAI Scam Awareness Poster"
              shareText={shareText}
              label="Share Poster on WhatsApp"
            />
          )}
          {poster.phone_url && (
            <a
              href={assetUrl(poster.phone_url)}
              download="poster_phone.png"
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2 text-xs font-semibold text-white hover:bg-slate-800"
            >
              <Smartphone className="h-3.5 w-3.5 text-cyan-400" />
              <span>Phone PNG</span>
            </a>
          )}
          {poster.a4_url && (
            <a
              href={assetUrl(poster.a4_url)}
              download="poster_a4_print.png"
              className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-violet-600 to-cyan-500 px-4 py-2 text-xs font-bold text-white"
            >
              <Download className="h-3.5 w-3.5" />
              <span>Download A4 Print PNG</span>
            </a>
          )}
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {[
          { id: "phone", label: "Phone Size (1080×1920)", icon: Smartphone },
          { id: "a4", label: "A4 Print Size (1240×1754)", icon: Printer },
          { id: "bw", label: "B&W Print Check", icon: Printer },
        ].map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            type="button"
            onClick={() => setVariant(id as "phone" | "a4" | "bw")}
            className={`inline-flex items-center gap-1.5 rounded-xl border px-3.5 py-2 text-xs font-semibold transition ${
              variant === id
                ? "border-cyan-400 bg-cyan-500/15 text-white"
                : "border-slate-800 bg-slate-900/60 text-slate-400 hover:text-white"
            }`}
          >
            <Icon className="h-3.5 w-3.5" />
            <span>{label}</span>
          </button>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-[400px_1fr]">
        <div className="flex justify-center rounded-2xl border border-slate-800 bg-[#060912] p-4">
          {activeUrl && (
            <img
              src={assetUrl(activeUrl)}
              alt={poster.alt_text}
              className="max-h-[560px] rounded-xl border border-slate-700 object-contain"
            />
          )}
        </div>

        <div className="space-y-4">
          <div className="rounded-xl border border-slate-800 bg-[#090F1E] p-4 text-xs">
            <div className="font-bold uppercase tracking-wider text-cyan-300">
              Accessibility Alt Text
            </div>
            <p className="mt-1.5 leading-relaxed text-slate-300">{poster.alt_text}</p>
          </div>
          <div className="rounded-xl border border-slate-800 bg-[#090F1E] p-4 text-xs text-slate-300 space-y-1.5">
            <div className="font-bold text-white">Print &amp; Contrast Checklist</div>
            <div>• High-contrast dark ink on off-white stock for cheap B&amp;W printers</div>
            <div>• Numbered warning badges [! 1], [! 2], [! 3] — never color-only</div>
            <div>• Official help locked to 1930, cybercrime.gov.in, and Chakshu</div>
            <div>• EnfoldAI Scam Studio watermark included</div>
          </div>
        </div>
      </div>
    </div>
  );
}
