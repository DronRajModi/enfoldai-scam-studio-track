import { ChevronLeft, ChevronRight, Download, FolderArchive } from "lucide-react";
import { useState } from "react";
import { assetUrl } from "../services/api";
import type { CarouselArtifact } from "../types/scam";
import { WhatsAppShareButton } from "./WhatsAppShareButton";

interface CarouselPreviewProps {
  carousel: CarouselArtifact;
  shareText?: string;
}

export function CarouselPreview({ carousel, shareText = "" }: CarouselPreviewProps) {
  const [active, setActive] = useState(0);

  if (carousel.status !== "completed" || carousel.slides.length === 0) {
    return (
      <div className="rounded-2xl border border-rose-500/30 bg-rose-500/10 p-6 text-sm text-rose-200">
        Carousel generation failed: {carousel.error || "Unknown error"}
      </div>
    );
  }

  const current = carousel.slides[active] || carousel.slides[0];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-base font-bold text-white">
            Instagram Carousel ({carousel.slides.length} Slides • 1080×1350 PNG)
          </h3>
          <p className="text-xs text-slate-400">
            One idea per slide, ≤ 12 words per slide, EnfoldAI branded, official help on last slide.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <WhatsAppShareButton
            fileUrl={current.image_url}
            fileName={`scam_studio_slide_${current.slide_number}.png`}
            mimeType="image/png"
            title={`Slide ${current.slide_number}: ${current.headline}`}
            shareText={shareText}
            label={`Share Slide ${current.slide_number} on WhatsApp`}
          />
          <a
            href={assetUrl(current.image_url)}
            download={`slide_${current.slide_number}.png`}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2 text-xs font-semibold text-white hover:bg-slate-800"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Download Slide {current.slide_number}</span>
          </a>
          {carousel.zip_url && (
            <a
              href={assetUrl(carousel.zip_url)}
              download="carousel_slides.zip"
              className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-violet-600 to-cyan-500 px-4 py-2 text-xs font-bold text-white"
            >
              <FolderArchive className="h-3.5 w-3.5" />
              <span>Download All (ZIP)</span>
            </a>
          )}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
        {/* Interactive Slide Stage */}
        <div className="flex flex-col items-center rounded-2xl border border-slate-800 bg-[#060912] p-4">
          <div className="relative w-full max-w-[340px] overflow-hidden rounded-xl border border-slate-700">
            <img
              src={assetUrl(current.image_url)}
              alt={current.alt_text}
              className="w-full object-contain"
            />
          </div>
          <div className="mt-4 flex items-center gap-4">
            <button
              type="button"
              onClick={() => setActive((p) => (p === 0 ? carousel.slides.length - 1 : p - 1))}
              className="rounded-lg border border-slate-700 bg-slate-900 p-2 text-slate-200 hover:bg-slate-800"
              aria-label="Previous slide"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>
            <span className="text-xs font-bold text-slate-300">
              Slide {current.slide_number} / {carousel.slides.length}
            </span>
            <button
              type="button"
              onClick={() => setActive((p) => (p + 1) % carousel.slides.length)}
              className="rounded-lg border border-slate-700 bg-slate-900 p-2 text-slate-200 hover:bg-slate-800"
              aria-label="Next slide"
            >
              <ChevronRight className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Thumbnails + Alt Text */}
        <div className="space-y-4">
          <div className="grid grid-cols-3 gap-3 sm:grid-cols-4">
            {carousel.slides.map((s, idx) => (
              <button
                key={s.slide_number}
                type="button"
                onClick={() => setActive(idx)}
                className={`overflow-hidden rounded-xl border p-1 text-left transition ${
                  idx === active
                    ? "border-cyan-400 bg-cyan-500/10"
                    : "border-slate-800 bg-slate-900/50 hover:border-slate-700"
                }`}
              >
                <img
                  src={assetUrl(s.image_url)}
                  alt={s.alt_text}
                  className="aspect-[4/5] w-full rounded-lg object-cover"
                />
                <div className="mt-1 px-1 text-[11px] font-semibold text-slate-300">
                  {s.slide_number}. {s.role}
                </div>
              </button>
            ))}
          </div>

          <div className="rounded-xl border border-slate-800 bg-[#090F1E] p-4 text-xs">
            <div className="font-bold uppercase tracking-wider text-cyan-300">
              Accessibility Alt Text (Slide {current.slide_number})
            </div>
            <p className="mt-1.5 text-slate-300">{current.alt_text}</p>
            <div className="mt-2 text-slate-500">
              File size: {(current.size_bytes / 1024).toFixed(1)} KB (optimized for slow mobile data)
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
