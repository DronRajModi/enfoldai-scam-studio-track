import { motion } from "framer-motion";
import { ArrowRight, FileAudio, FileImage, Film, Layers, Link2, MessageSquareText, Printer, ShieldCheck, Sparkles } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CampaignCard } from "../components/CampaignCard";
import { assetUrl, fetchCampaigns, fetchSamples } from "../services/api";
import type { CampaignSummaryItem, SampleManifest } from "../types/scam";

export function Dashboard() {
  const [campaigns, setCampaigns] = useState<CampaignSummaryItem[]>([]);
  const [samples, setSamples] = useState<SampleManifest[]>([]);

  useEffect(() => {
    fetchCampaigns().then(setCampaigns).catch(() => {});
    fetchSamples().then(setSamples).catch(() => {});
  }, []);

  return (
    <div className="space-y-8">
      {/* Hero Banner */}
      <motion.section
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35 }}
        className="relative overflow-hidden rounded-3xl border border-violet-500/25 bg-gradient-to-br from-[#0F172A] via-[#0B1121] to-[#081523] p-6 sm:p-10"
      >
        <div className="absolute -right-24 -top-24 h-72 w-72 rounded-full bg-violet-600/20 blur-3xl" />
        <div className="absolute -bottom-24 left-1/3 h-64 w-64 rounded-full bg-cyan-500/15 blur-3xl" />

        <div className="relative max-w-3xl space-y-4">
          <div className="inline-flex items-center gap-2 rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3.5 py-1 text-xs font-bold text-cyan-300">
            <ShieldCheck className="h-3.5 w-3.5" />
            <span>EnfoldAI • Multilingual Scam Awareness Studio</span>
          </div>
          <h1 className="text-3xl font-black tracking-tight text-white sm:text-5xl">
            Make the warning travel <span className="studio-gradient-text">as fast as the scam.</span>
          </h1>
          <p className="text-sm leading-relaxed text-slate-300 sm:text-base">
            Paste any suspicious SMS, upload a screenshot or QR code, or drop a call recording.
            Scam Studio redacts personal info automatically and turns it into shareable Hindi, English,
            and Tamil reels, Instagram carousels, and printable A4 posters in seconds.
          </p>
          <div className="flex flex-wrap items-center gap-3 pt-2">
            <Link
              to="/create"
              className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-cyan-500 px-6 py-3 text-sm font-bold text-white shadow-lg shadow-violet-600/30 transition hover:opacity-95"
            >
              <Sparkles className="h-4 w-4" />
              <span>Create New Campaign</span>
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/samples"
              className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900/70 px-5 py-3 text-sm font-semibold text-slate-200 hover:bg-slate-800"
            >
              <span>Explore Sample Gallery</span>
            </Link>
          </div>
        </div>
      </motion.section>

      {/* Studio Metrics & Capabilities */}
      <section className="grid gap-4 md:grid-cols-3">
        <div className="glass-card rounded-2xl p-5">
          <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
            Campaigns Generated
          </div>
          <div className="mt-2 text-3xl font-black text-white">
            {campaigns.length + samples.length}
          </div>
          <p className="mt-1 text-xs text-slate-400">
            {campaigns.length} studio run(s) + {samples.length} verified sample pack(s)
          </p>
        </div>

        <div className="glass-card rounded-2xl p-5">
          <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
            Supported Input Formats
          </div>
          <div className="mt-3 flex flex-wrap gap-2 text-xs">
            <span className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-slate-200">
              <MessageSquareText className="h-3.5 w-3.5 text-violet-400" /> SMS / Text
            </span>
            <span className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-slate-200">
              <FileImage className="h-3.5 w-3.5 text-cyan-400" /> Screenshots / QR
            </span>
            <span className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-slate-200">
              <FileAudio className="h-3.5 w-3.5 text-amber-400" /> Call Audio
            </span>
            <span className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-slate-200">
              <Link2 className="h-3.5 w-3.5 text-emerald-400" /> Article URL
            </span>
          </div>
        </div>

        <div className="glass-card rounded-2xl p-5">
          <div className="text-xs font-bold uppercase tracking-wider text-slate-400">
            Automated Output Formats
          </div>
          <div className="mt-3 flex flex-wrap gap-2 text-xs">
            <span className="inline-flex items-center gap-1 rounded-lg border border-violet-500/30 bg-violet-500/10 px-2.5 py-1 text-violet-200">
              <Film className="h-3.5 w-3.5" /> 9:16 Narrated Reel
            </span>
            <span className="inline-flex items-center gap-1 rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-2.5 py-1 text-cyan-200">
              <Layers className="h-3.5 w-3.5" /> 7-Slide Carousel
            </span>
            <span className="inline-flex items-center gap-1 rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-emerald-200">
              <Printer className="h-3.5 w-3.5" /> Phone &amp; A4 Poster
            </span>
          </div>
        </div>
      </section>

      {/* Recent Campaigns */}
      {campaigns.length > 0 && (
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-white">Recent Studio Campaigns</h2>
            <Link to="/campaigns" className="text-xs font-semibold text-cyan-400 hover:underline">
              View all →
            </Link>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {campaigns.slice(0, 6).map((c) => (
              <CampaignCard key={c.campaign_id} item={c} />
            ))}
          </div>
        </section>
      )}

      {/* Example Awareness Preview from Samples */}
      {samples.length > 0 && (
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-lg font-bold text-white">Example Awareness Outputs</h2>
              <p className="text-xs text-slate-400">
                Real Hindi &amp; English outputs generated by our automated pipeline.
              </p>
            </div>
            <Link to="/samples" className="text-xs font-semibold text-cyan-400 hover:underline">
              Open Sample Gallery →
            </Link>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {samples.map((s) => (
              <Link
                key={s.slug}
                to="/samples"
                className="glass-card group overflow-hidden rounded-2xl transition hover:border-cyan-500/40"
              >
                <div className="grid grid-cols-2 gap-1 bg-[#060912] p-2">
                  {s.en_carousel_slides[0] && (
                    <img
                      src={assetUrl(s.en_carousel_slides[0])}
                      alt={`${s.title} English hook`}
                      className="aspect-[4/5] w-full rounded-lg object-cover"
                    />
                  )}
                  {s.hi_carousel_slides[0] && (
                    <img
                      src={assetUrl(s.hi_carousel_slides[0])}
                      alt={`${s.title} Hindi hook`}
                      className="aspect-[4/5] w-full rounded-lg object-cover"
                    />
                  )}
                </div>
                <div className="p-4">
                  <div className="text-[11px] font-bold uppercase tracking-wider text-cyan-300">
                    {s.scam_category}
                  </div>
                  <h3 className="mt-1 text-sm font-bold text-white">{s.title}</h3>
                  <p className="mt-1 line-clamp-2 text-xs text-slate-400">{s.description}</p>
                </div>
              </Link>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
