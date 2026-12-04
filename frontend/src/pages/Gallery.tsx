import { Download, FolderArchive, Globe, Loader2 } from "lucide-react";
import { useEffect, useState } from "react";
import { WhatsAppShareButton } from "../components/WhatsAppShareButton";
import { assetUrl, fetchSamples } from "../services/api";
import type { SampleManifest } from "../types/scam";

export function Gallery() {
  const [samples, setSamples] = useState<SampleManifest[]>([]);
  const [loading, setLoading] = useState(true);
  const [langMap, setLangMap] = useState<Record<string, "en" | "hi">>({});

  useEffect(() => {
    fetchSamples()
      .then((res) => {
        setSamples(res);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20 text-slate-400">
        <Loader2 className="mr-2 h-5 w-5 animate-spin" /> Loading sample gallery...
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-white">Sample Gallery</h1>
        <p className="text-sm text-slate-400">
          Three synthetic scam inputs processed end-to-end by Scam Studio into English &amp; Hindi carousels, A4/phone posters, and 9:16 narrated reels.
        </p>
      </div>

      {samples.length === 0 ? (
        <div className="glass-card rounded-2xl p-8 text-center text-sm text-slate-400">
          No sample campaigns found in <code>samples/</code> yet.
        </div>
      ) : (
        <div className="space-y-8">
          {samples.map((s) => {
            const lang = langMap[s.slug] || "hi";
            const slides = lang === "hi" ? s.hi_carousel_slides : s.en_carousel_slides;
            const zipUrl = lang === "hi" ? s.hi_carousel_zip : s.en_carousel_zip;
            const posterPhone = lang === "hi" ? s.hi_poster_phone : s.en_poster_phone;
            const posterA4 = lang === "hi" ? s.hi_poster_a4 : s.en_poster_a4;
            const reelMp4 = lang === "hi" ? s.hi_reel_mp4 : s.en_reel_mp4;

            return (
              <div key={s.slug} className="glass-card rounded-3xl p-6 space-y-5">
                <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-800 pb-4">
                  <div>
                    <span className="rounded-full border border-violet-500/30 bg-violet-500/15 px-3 py-1 text-xs font-bold text-violet-200">
                      {s.scam_category}
                    </span>
                    <h2 className="mt-2 text-xl font-extrabold text-white">{s.title}</h2>
                    <p className="mt-1 text-xs text-slate-400">{s.description}</p>
                  </div>

                  <div className="flex items-center gap-2">
                    <Globe className="h-4 w-4 text-cyan-400" />
                    {(["hi", "en"] as const).map((code) => (
                      <button
                        key={code}
                        type="button"
                        onClick={() => setLangMap({ ...langMap, [s.slug]: code })}
                        className={`rounded-xl border px-3.5 py-1.5 text-xs font-bold transition ${
                          lang === code
                            ? "border-cyan-400 bg-cyan-500/15 text-white"
                            : "border-slate-700 bg-slate-900 text-slate-400"
                        }`}
                      >
                        {code === "hi" ? "हिन्दी (Hindi)" : "English"}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Original vs Sanitized */}
                <div className="grid gap-3 md:grid-cols-2">
                  <div className="rounded-xl border border-slate-800 bg-[#080D1A] p-3.5 text-xs">
                    <div className="font-bold text-slate-400">Synthetic Input</div>
                    <p className="mt-1 text-slate-300">{s.original_input_preview}</p>
                  </div>
                  <div className="rounded-xl border border-emerald-500/20 bg-emerald-950/15 p-3.5 text-xs">
                    <div className="font-bold text-emerald-300">Sanitized Before AI (PII &amp; Links Redacted)</div>
                    <p className="mt-1 text-slate-200">{s.sanitized_input_preview}</p>
                  </div>
                </div>

                {/* Carousel Strip */}
                <div>
                  <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                    <span className="text-xs font-bold uppercase tracking-wider text-slate-300">
                      Carousel Slides ({slides.length})
                    </span>
                    <div className="flex flex-wrap items-center gap-2">
                      {slides[0] && (
                        <WhatsAppShareButton
                          fileUrl={slides[0]}
                          fileName={`${s.slug}_${lang}_slide_01.png`}
                          mimeType="image/png"
                          title={s.title}
                          shareText={`⚠️ ${s.title} — Stay safe! Report cyber scams: 1930 | cybercrime.gov.in | Chakshu (sancharsaathi.gov.in) — EnfoldAI`}
                          label="Share Slide 1 on WhatsApp"
                        />
                      )}
                      {zipUrl && (
                        <a
                          href={assetUrl(zipUrl)}
                          download
                          className="inline-flex items-center gap-1.5 text-xs font-semibold text-cyan-400 hover:underline"
                        >
                          <FolderArchive className="h-3.5 w-3.5" />
                          <span>Download ZIP</span>
                        </a>
                      )}
                    </div>
                  </div>
                  <div className="grid grid-cols-3 gap-2.5 sm:grid-cols-7">
                    {slides.map((url, idx) => (
                      <img
                        key={idx}
                        src={assetUrl(url)}
                        alt={`${s.title} slide ${idx + 1}`}
                        className="aspect-[4/5] w-full rounded-xl border border-slate-800 object-cover"
                      />
                    ))}
                  </div>
                </div>

                {/* Poster & Reel Preview */}
                <div className="grid gap-5 md:grid-cols-2">
                  <div className="rounded-2xl border border-slate-800 bg-[#070B14] p-4 space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                      <span className="font-bold text-white">Printable &amp; Phone Poster</span>
                      <div className="flex items-center gap-2">
                        <WhatsAppShareButton
                          fileUrl={posterPhone}
                          fileName={`${s.slug}_${lang}_poster.png`}
                          mimeType="image/png"
                          title={s.title}
                          shareText={`⚠️ ${s.title} — Stay safe! Report cyber scams: 1930 | cybercrime.gov.in | Chakshu (sancharsaathi.gov.in) — EnfoldAI`}
                          label="Share Poster"
                        />
                        <a
                          href={assetUrl(posterA4)}
                          download
                          className="inline-flex items-center gap-1 text-cyan-400 hover:underline"
                        >
                          <Download className="h-3.5 w-3.5" /> A4 PNG
                        </a>
                      </div>
                    </div>
                    <img
                      src={assetUrl(posterPhone)}
                      alt={`${s.title} awareness poster`}
                      className="mx-auto max-h-80 rounded-xl border border-slate-800 object-contain"
                    />
                  </div>

                  <div className="rounded-2xl border border-slate-800 bg-[#070B14] p-4 space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                      <span className="font-bold text-white">9:16 Narrated Reel (MP4)</span>
                      {reelMp4 && (
                        <div className="flex items-center gap-2">
                          <WhatsAppShareButton
                            fileUrl={reelMp4}
                            fileName={`${s.slug}_${lang}_reel.mp4`}
                            mimeType="video/mp4"
                            title={s.title}
                            shareText={`⚠️ ${s.title} — Watch & share! Report cyber scams: 1930 | cybercrime.gov.in | Chakshu (sancharsaathi.gov.in) — EnfoldAI`}
                            label="Share Reel"
                          />
                          <a
                            href={assetUrl(reelMp4)}
                            download
                            className="inline-flex items-center gap-1 text-cyan-400 hover:underline"
                          >
                            <Download className="h-3.5 w-3.5" /> MP4
                          </a>
                        </div>
                      )}
                    </div>
                    {reelMp4 ? (
                      <video
                        src={assetUrl(reelMp4)}
                        controls
                        className="mx-auto max-h-80 rounded-xl border border-slate-800 bg-black"
                      />
                    ) : (
                      <div className="py-12 text-center text-xs text-slate-500">
                        Reel not available for this language variant.
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
