import { ArrowLeft, FileImage, Film, Layers, Loader2, ShieldAlert } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { CampaignCard } from "../components/CampaignCard";
import { CarouselPreview } from "../components/CarouselPreview";
import { PosterPreview } from "../components/PosterPreview";
import { ReelPreview } from "../components/ReelPreview";
import { ScamAnalysis } from "../components/ScamAnalysis";
import {
  fetchCampaignById,
  fetchCampaigns,
  generateAllFormats,
  generateCarousel,
  generatePoster,
  generateReel,
} from "../services/api";
import type { CampaignBundle, CampaignSummaryItem } from "../types/scam";

export function CampaignResults() {
  const { id } = useParams<{ id?: string }>();
  const [list, setList] = useState<CampaignSummaryItem[]>([]);
  const [bundle, setBundle] = useState<CampaignBundle | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState<string | null>(null);
  const [tab, setTab] = useState<"intelligence" | "carousel" | "poster" | "reel">("intelligence");

  useEffect(() => {
    setLoading(true);
    if (id) {
      fetchCampaignById(id)
        .then((b) => {
          setBundle(b);
          setLoading(false);
        })
        .catch(() => setLoading(false));
    } else {
      fetchCampaigns()
        .then((items) => {
          setList(items);
          setLoading(false);
        })
        .catch(() => setLoading(false));
    }
  }, [id]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20 text-slate-400">
        <Loader2 className="mr-2 h-5 w-5 animate-spin" /> Loading campaigns...
      </div>
    );
  }

  if (!id) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-extrabold text-white">My Campaigns</h1>
            <p className="text-sm text-slate-400">
              All awareness campaigns generated in this studio.
            </p>
          </div>
          <Link
            to="/create"
            className="rounded-xl bg-gradient-to-r from-violet-600 to-cyan-500 px-4 py-2 text-xs font-bold text-white"
          >
            + New Campaign
          </Link>
        </div>

        {list.length === 0 ? (
          <div className="glass-card rounded-2xl p-10 text-center space-y-3">
            <p className="text-sm text-slate-300">No campaigns generated yet.</p>
            <Link
              to="/create"
              className="inline-block rounded-xl bg-violet-600 px-5 py-2.5 text-xs font-bold text-white"
            >
              Create Your First Campaign
            </Link>
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {list.map((c) => (
              <CampaignCard key={c.campaign_id} item={c} />
            ))}
          </div>
        )}
      </div>
    );
  }

  if (!bundle) {
    return (
      <div className="glass-card rounded-2xl p-8 text-center">
        <p className="text-sm text-rose-300">Campaign not found.</p>
        <Link to="/campaigns" className="mt-3 inline-block text-xs text-cyan-400 underline">
          Back to My Campaigns
        </Link>
      </div>
    );
  }

  const handleGenerateAll = async () => {
    setGenerating("all");
    try {
      const updated = await generateAllFormats(bundle.campaign_id);
      setBundle(updated);
      setTab("carousel");
    } finally {
      setGenerating(null);
    }
  };

  const handleGenerateOne = async (fmt: "carousel" | "poster" | "reel") => {
    setGenerating(fmt);
    try {
      if (fmt === "carousel") {
        const carousel = await generateCarousel(bundle.campaign_id);
        setBundle({ ...bundle, carousel });
        setTab("carousel");
      } else if (fmt === "poster") {
        const poster = await generatePoster(bundle.campaign_id);
        setBundle({ ...bundle, poster });
        setTab("poster");
      } else {
        const reel = await generateReel(bundle.campaign_id);
        setBundle({ ...bundle, reel });
        setTab("reel");
      }
    } finally {
      setGenerating(null);
    }
  };

  return (
    <div className="space-y-5">
      <Link
        to="/campaigns"
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-400 hover:text-white"
      >
        <ArrowLeft className="h-4 w-4" />
        <span>Back to My Campaigns</span>
      </Link>

      <div className="flex flex-wrap gap-2 border-b border-slate-800 pb-3">
        {[
          { id: "intelligence", label: "Scam DNA & Trust Shield", icon: ShieldAlert },
          { id: "carousel", label: "Carousel", icon: Layers },
          { id: "poster", label: "Poster", icon: FileImage },
          { id: "reel", label: "Reel", icon: Film },
        ].map(({ id: tid, label, icon: Icon }) => (
          <button
            key={tid}
            type="button"
            onClick={() => setTab(tid as typeof tab)}
            className={`inline-flex items-center gap-2 rounded-xl border px-4 py-2 text-xs font-bold transition sm:text-sm ${
              tab === tid
                ? "border-violet-500 bg-violet-600/20 text-white"
                : "border-slate-800 bg-slate-900/60 text-slate-400 hover:text-white"
            }`}
          >
            <Icon className="h-4 w-4" />
            <span>{label}</span>
          </button>
        ))}
      </div>

      {tab === "intelligence" && (
        <ScamAnalysis
          analysis={bundle.analysis}
          generating={generating}
          onGenerateAll={handleGenerateAll}
          onGenerateOne={handleGenerateOne}
        />
      )}

      {tab === "carousel" && (
        <div className="glass-card rounded-2xl p-6">
          {bundle.carousel ? (
            <CarouselPreview carousel={bundle.carousel} shareText={bundle.analysis.family_forward_message} />
          ) : (
            <button
              type="button"
              onClick={() => handleGenerateOne("carousel")}
              className="rounded-xl bg-violet-600 px-5 py-2.5 text-xs font-bold text-white"
            >
              Generate Carousel
            </button>
          )}
        </div>
      )}

      {tab === "poster" && (
        <div className="glass-card rounded-2xl p-6">
          {bundle.poster ? (
            <PosterPreview poster={bundle.poster} shareText={bundle.analysis.family_forward_message} />
          ) : (
            <button
              type="button"
              onClick={() => handleGenerateOne("poster")}
              className="rounded-xl bg-violet-600 px-5 py-2.5 text-xs font-bold text-white"
            >
              Generate Poster
            </button>
          )}
        </div>
      )}

      {tab === "reel" && (
        <div className="glass-card rounded-2xl p-6">
          {bundle.reel ? (
            <ReelPreview reel={bundle.reel} shareText={bundle.analysis.family_forward_message} />
          ) : (
            <button
              type="button"
              onClick={() => handleGenerateOne("reel")}
              className="rounded-xl bg-violet-600 px-5 py-2.5 text-xs font-bold text-white"
            >
              Generate Reel
            </button>
          )}
        </div>
      )}
    </div>
  );
}
