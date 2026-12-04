import { AlertTriangle, CheckCircle2, EyeOff, Link2Off, QrCode, ShieldCheck, UserX } from "lucide-react";
import { assetUrl } from "../services/api";
import type { TrustShieldReport } from "../types/scam";

interface TrustShieldProps {
  report: TrustShieldReport;
  sanitizedImageUrl?: string | null;
  safetyNotes: string[];
}

export function TrustShield({ report, sanitizedImageUrl, safetyNotes }: TrustShieldProps) {
  const hasFailures =
    report.image_safety_status === "failed" ||
    report.language_validation_status.startsWith("Warning:") ||
    report.safety_warnings.length > 0;

  const checks = [
    {
      label: "PII Redacted",
      value: `${report.pii_redacted_count} item(s)`,
      ok: true,
      icon: EyeOff,
    },
    {
      label: "Suspicious Links Disabled",
      value: `${report.links_disabled_count} defanged`,
      ok: true,
      icon: Link2Off,
    },
    {
      label: "Faces Blurred",
      value:
        report.image_safety_status === "not_applicable"
          ? "N/A (non-image)"
          : `${report.faces_blurred} blurred`,
      ok: report.image_safety_status !== "failed",
      icon: UserX,
    },
    {
      label: "QR Codes Blurred",
      value:
        report.image_safety_status === "not_applicable"
          ? "N/A (non-image)"
          : `${report.qr_codes_blurred} redacted`,
      ok: report.image_safety_status !== "failed",
      icon: QrCode,
    },
  ];

  return (
    <div className="glass-card rounded-2xl p-5">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 pb-3.5">
        <div className="flex items-center gap-2.5">
          <div
            className={`flex h-9 w-9 items-center justify-center rounded-xl ${
              hasFailures
                ? "bg-amber-500/15 text-amber-300"
                : "bg-emerald-500/15 text-emerald-300"
            }`}
          >
            {hasFailures ? (
              <AlertTriangle className="h-5 w-5" />
            ) : (
              <ShieldCheck className="h-5 w-5" />
            )}
          </div>
          <div>
            <h3 className="text-sm font-bold text-white">TRUST SHIELD • SAFETY CHECK</h3>
            <p className="text-xs text-slate-400">
              Verified privacy redaction before AI &amp; rendering
            </p>
          </div>
        </div>
        <span
          className={`rounded-full border px-3 py-1 text-xs font-bold ${
            hasFailures
              ? "border-amber-500/40 bg-amber-500/15 text-amber-300"
              : "border-emerald-500/40 bg-emerald-500/15 text-emerald-300"
          }`}
        >
          {hasFailures ? "Check Warnings" : "All Safety Checks Passed"}
        </span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
        {checks.map(({ label, value, ok, icon: Icon }) => (
          <div
            key={label}
            className="rounded-xl border border-slate-800 bg-[#090E1A] p-3"
          >
            <div className="flex items-center justify-between">
              <Icon className="h-4 w-4 text-cyan-400" />
              {ok ? (
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
              ) : (
                <AlertTriangle className="h-3.5 w-3.5 text-amber-400" />
              )}
            </div>
            <div className="mt-2 text-sm font-bold text-white">{value}</div>
            <div className="text-[11px] text-slate-400">{label}</div>
          </div>
        ))}
      </div>

      <div className="mt-4 flex flex-wrap gap-2 text-xs">
        <span className="rounded-lg border border-cyan-500/30 bg-cyan-500/10 px-2.5 py-1 text-cyan-200">
          Official Guidance: {report.official_guidance_verified ? "Verified (1930 / cybercrime.gov.in / Chakshu)" : "Needs Review"}
        </span>
        <span className="rounded-lg border border-violet-500/30 bg-violet-500/10 px-2.5 py-1 text-violet-200">
          Script: {report.language_validation_status}
        </span>
      </div>

      {report.disabled_links.length > 0 && (
        <div className="mt-3 rounded-xl border border-slate-800 bg-[#070B14] p-3 text-xs">
          <div className="font-semibold text-slate-300">Defanged Links (Non-clickable):</div>
          <div className="mt-1 flex flex-wrap gap-2">
            {report.disabled_links.map((lnk, i) => (
              <code
                key={i}
                className="rounded bg-slate-900 px-2 py-0.5 text-amber-300"
              >
                {lnk}
              </code>
            ))}
          </div>
        </div>
      )}

      {sanitizedImageUrl && (
        <div className="mt-4 rounded-xl border border-slate-800 bg-[#070B14] p-3">
          <div className="mb-2 text-xs font-semibold text-slate-300">
            Sanitized Image Sent to Pipeline (Faces / QR / PII Redacted):
          </div>
          <img
            src={assetUrl(sanitizedImageUrl)}
            alt="Sanitized input screenshot with faces, QR codes, and PII redacted"
            className="max-h-56 rounded-lg border border-slate-800 object-contain"
          />
        </div>
      )}

      {(report.safety_warnings.length > 0 || safetyNotes.length > 0) && (
        <div className="mt-3 space-y-1 text-xs text-slate-400">
          {report.safety_warnings.map((w, i) => (
            <div key={i} className="text-amber-300">
              • Warning: {w}
            </div>
          ))}
          {safetyNotes.map((n, i) => (
            <div key={i}>• {n}</div>
          ))}
        </div>
      )}
    </div>
  );
}
