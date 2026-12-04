import { ArrowRight, CheckCircle2, Globe } from "lucide-react";
import { Link } from "react-router-dom";
import { assetUrl } from "../services/api";
import type { CampaignSummaryItem } from "../types/scam";

interface CampaignCardProps {
  item: CampaignSummaryItem;
}

export function CampaignCard({ item }: CampaignCardProps) {
  const thumb = item.preview_slide || item.preview_poster;

  return (
    <Link
      to={`/campaigns/${item.campaign_id}`}
      className="group glass-card flex flex-col overflow-hidden rounded-2xl transition hover:border-violet-500/40"
    >
      <div className="relative h-44 w-full bg-[#060912] overflow-hidden">
        {thumb ? (
          <img
            src={assetUrl(thumb)}
            alt={item.scam_name}
            className="h-full w-full object-cover object-top transition duration-300 group-hover:scale-105"
          />
        ) : (
          <div className="flex h-full items-center justify-center text-xs text-slate-500">
            Analysis Saved • Ready to Generate
          </div>
        )}
        <div className="absolute right-3 top-3 flex items-center gap-1 rounded-full bg-black/70 px-2.5 py-1 text-[11px] font-bold text-cyan-300 backdrop-blur">
          <Globe className="h-3 w-3" />
          <span className="uppercase">{item.language}</span>
        </div>
      </div>

      <div className="flex flex-1 flex-col justify-between p-4">
        <div>
          <div className="text-[11px] font-bold uppercase tracking-wider text-violet-300">
            {item.scam_category}
          </div>
          <h3 className="mt-1 line-clamp-2 text-sm font-bold text-white">
            {item.scam_name}
          </h3>
        </div>

        <div className="mt-4 flex items-center justify-between border-t border-slate-800 pt-3 text-xs">
          <div className="flex items-center gap-1.5 text-slate-400">
            {item.has_carousel && (
              <span className="inline-flex items-center gap-1 text-emerald-300">
                <CheckCircle2 className="h-3 w-3" /> Carousel
              </span>
            )}
            {item.has_poster && (
              <span className="inline-flex items-center gap-1 text-cyan-300">
                <CheckCircle2 className="h-3 w-3" /> Poster
              </span>
            )}
            {item.has_reel && (
              <span className="inline-flex items-center gap-1 text-violet-300">
                <CheckCircle2 className="h-3 w-3" /> Reel
              </span>
            )}
          </div>
          <ArrowRight className="h-4 w-4 text-slate-400 transition group-hover:translate-x-0.5 group-hover:text-white" />
        </div>
      </div>
    </Link>
  );
}
