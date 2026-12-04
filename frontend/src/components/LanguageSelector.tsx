import { Globe, Users } from "lucide-react";
import { cn } from "../lib/utils";

interface LanguageSelectorProps {
  language: string;
  onLanguageChange: (lang: string) => void;
  audience: string;
  onAudienceChange: (aud: string) => void;
}

const LANGUAGES = [
  { code: "en", label: "English", sub: "Simple Indian English" },
  { code: "hi", label: "हिन्दी (Hindi)", sub: "Natural Devanagari" },
  { code: "ta", label: "தமிழ் (Tamil)", sub: "Bonus Indian Language" },
];

const AUDIENCES = [
  "General public",
  "Senior citizens",
  "Students",
  "Job seekers",
  "Small business owners",
  "Digital payment users",
];

export function LanguageSelector({
  language,
  onLanguageChange,
  audience,
  onAudienceChange,
}: LanguageSelectorProps) {
  return (
    <div className="grid gap-4 md:grid-cols-2">
      <div className="rounded-2xl border border-slate-800 bg-[#090F1D] p-4">
        <div className="mb-2.5 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-300">
          <Globe className="h-4 w-4 text-cyan-400" />
          <span>Output Language</span>
        </div>
        <div className="grid grid-cols-3 gap-2">
          {LANGUAGES.map((l) => (
            <button
              key={l.code}
              type="button"
              onClick={() => onLanguageChange(l.code)}
              className={cn(
                "rounded-xl border p-2.5 text-left transition",
                language === l.code
                  ? "border-cyan-400 bg-cyan-500/15 text-white"
                  : "border-slate-800 bg-slate-900/60 text-slate-400 hover:border-slate-700"
              )}
            >
              <div className="text-xs font-bold sm:text-sm">{l.label}</div>
              <div className="mt-0.5 text-[10px] text-slate-400">{l.sub}</div>
            </button>
          ))}
        </div>
      </div>

      <div className="rounded-2xl border border-slate-800 bg-[#090F1D] p-4">
        <div className="mb-2.5 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-300">
          <Users className="h-4 w-4 text-violet-400" />
          <span>Target Audience</span>
        </div>
        <select
          value={audience}
          onChange={(e) => onAudienceChange(e.target.value)}
          className="w-full rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2.5 text-sm font-medium text-slate-100 focus:border-violet-500 focus:outline-none"
        >
          {AUDIENCES.map((a) => (
            <option key={a} value={a}>
              {a}
            </option>
          ))}
        </select>
        <p className="mt-2 text-[11px] text-slate-400">
          Tone and examples adapt automatically for parents, elders, students, or shop owners.
        </p>
      </div>
    </div>
  );
}
