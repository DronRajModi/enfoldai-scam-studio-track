import { CheckCircle2, EyeOff, Globe, Link2Off, PhoneCall, QrCode, ShieldCheck } from "lucide-react";

export function SafetyAbout() {
  const pillars = [
    {
      icon: EyeOff,
      title: "Automatic PII Redaction",
      desc: "Indian mobile numbers, UPI IDs, bank accounts, card digits, Aadhaar/PAN patterns, emails, and personal names are redacted before AI analysis or rendering.",
    },
    {
      icon: QrCode,
      title: "Face & QR Blur Protection",
      desc: "OpenCV blurs detected faces and overlays scam QR codes with a neutral QR REDACTED graphic, plus masks OCR-detected PII regions directly in uploaded screenshots.",
    },
    {
      icon: Link2Off,
      title: "Zero Active Scam Links",
      desc: "Every suspicious domain or URL is defanged (e.g., hxxp://fake-sbi[.]in) and never rendered as a clickable link in reels, carousels, or posters.",
    },
    {
      icon: Globe,
      title: "Script-Accurate Multilingual Rendering",
      desc: "HTML/SVG + Chromium HarfBuzz shaping with Nirmala UI ensures Hindi (Devanagari) and Tamil glyphs render cleanly with zero broken matras.",
    },
  ];

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h1 className="text-2xl font-extrabold text-white">About EnfoldAI Scam Studio &amp; Safety</h1>
        <p className="mt-1 text-sm text-slate-400">
          Built to make scam awareness accessible, inclusive, and safe for every Indian family WhatsApp group.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        {pillars.map(({ icon: Icon, title, desc }) => (
          <div key={title} className="glass-card rounded-2xl p-5 space-y-2">
            <div className="flex items-center gap-2.5 text-cyan-300">
              <Icon className="h-5 w-5" />
              <h2 className="text-sm font-bold text-white">{title}</h2>
            </div>
            <p className="text-xs leading-relaxed text-slate-300">{desc}</p>
          </div>
        ))}
      </div>

      <div className="glass-card rounded-2xl p-6 space-y-3">
        <div className="flex items-center gap-2 text-emerald-300">
          <PhoneCall className="h-5 w-5" />
          <h2 className="text-base font-bold text-white">Verified Official Sources Only</h2>
        </div>
        <p className="text-xs text-slate-300">
          Guidance in every generated reel, carousel, and poster is locked to a centralized official config—the LLM cannot invent unverified helplines or websites:
        </p>
        <ul className="space-y-2 text-xs text-slate-200">
          <li className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            <span><strong>1930</strong> — National Cybercrime Helpline (for immediate financial fraud reporting)</span>
          </li>
          <li className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            <span><strong>cybercrime.gov.in</strong> — National Cyber Crime Reporting Portal</span>
          </li>
          <li className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
            <span><strong>Chakshu on sancharsaathi.gov.in</strong> — Report suspected fraud calls, SMS, or WhatsApp messages</span>
          </li>
        </ul>
      </div>

      <div className="glass-card rounded-2xl p-5 flex items-center gap-3 text-xs text-slate-300">
        <ShieldCheck className="h-6 w-6 shrink-0 text-violet-400" />
        <span>
          Inclusive Design Guarantee: Strong visual contrast, zero victim-blaming, never red-vs-green color alone, alt text on every image, captions + voiceover on every reel, and lightweight outputs for low-bandwidth phones.
        </span>
      </div>
    </div>
  );
}
