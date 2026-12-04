import { ShieldAlert, Sparkles, Menu } from "lucide-react";
import { Link } from "react-router-dom";

interface NavbarProps {
  onMenuToggle: () => void;
  geminiConfigured?: boolean;
}

export function Navbar({ onMenuToggle, geminiConfigured }: NavbarProps) {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-[#070B14]/90 backdrop-blur-md">
      <div className="flex h-16 items-center justify-between px-4 sm:px-6 lg:px-8">
        <div className="flex items-center gap-3">
          <button
            onClick={onMenuToggle}
            className="rounded-lg border border-slate-800 p-2 text-slate-300 hover:bg-slate-800/70 lg:hidden"
            aria-label="Toggle navigation"
          >
            <Menu className="h-5 w-5" />
          </button>
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-violet-600 to-cyan-500 shadow-lg shadow-violet-600/25">
              <ShieldAlert className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-sm font-extrabold tracking-wide text-white sm:text-base">
                  SCAM STUDIO
                </span>
                <span className="rounded-full border border-cyan-500/30 bg-cyan-500/10 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-cyan-300">
                  EnfoldAI
                </span>
              </div>
              <p className="hidden text-[11px] text-slate-400 sm:block">
                Turn scams into awareness. Before they go viral.
              </p>
            </div>
          </Link>
        </div>

        <div className="flex items-center gap-3">
          <div className="hidden items-center gap-2 rounded-full border border-slate-800 bg-slate-900/70 px-3 py-1 text-xs text-slate-300 sm:flex">
            <span
              className={`h-2 w-2 rounded-full ${
                geminiConfigured ? "bg-emerald-400" : "bg-amber-400"
              }`}
            />
            <span>
              {geminiConfigured ? "Gemini Multimodal Ready" : "Rule Engine + Safety Active"}
            </span>
          </div>
          <Link
            to="/create"
            className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-violet-600 to-cyan-500 px-3.5 py-2 text-xs font-bold text-white shadow-lg shadow-violet-600/25 transition hover:opacity-95 sm:text-sm"
          >
            <Sparkles className="h-4 w-4" />
            <span>Create Campaign</span>
          </Link>
        </div>
      </div>
    </header>
  );
}
