import { Check, Loader2, Share2 } from "lucide-react";
import { useState } from "react";
import { assetUrl } from "../services/api";

interface WhatsAppShareButtonProps {
  fileUrl: string;
  fileName: string;
  mimeType: string;
  title: string;
  shareText: string;
  label?: string;
}

export function WhatsAppShareButton({
  fileUrl,
  fileName,
  mimeType,
  title,
  shareText,
  label = "Share on WhatsApp",
}: WhatsAppShareButtonProps) {
  const [busy, setBusy] = useState(false);
  const [hint, setHint] = useState<string | null>(null);

  const handleShare = async () => {
    setBusy(true);
    setHint(null);
    const resolvedUrl = assetUrl(fileUrl);
    const fallbackCaption =
      shareText ||
      `${title}\n\nReport scams: Call 1930 | cybercrime.gov.in | Chakshu (sancharsaathi.gov.in) — EnfoldAI Scam Studio`;

    try {
      const resp = await fetch(resolvedUrl);
      const blob = await resp.blob();
      const file = new File([blob], fileName, { type: blob.type || mimeType });

      // 1. Native Web Share API with file attachment (mobile WhatsApp & supported browsers)
      if (
        typeof navigator !== "undefined" &&
        typeof navigator.share === "function" &&
        typeof navigator.canShare === "function" &&
        navigator.canShare({ files: [file] })
      ) {
        await navigator.share({
          files: [file],
          title,
          text: fallbackCaption,
        });
        setHint("Shared!");
        return;
      }

      // 2. Desktop fallback: copy image if PNG, trigger file download, and open WhatsApp with caption
      if (mimeType === "image/png" && typeof ClipboardItem !== "undefined" && navigator.clipboard?.write) {
        try {
          await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
        } catch {
          // ignore clipboard image permission errors
        }
      }

      const objUrl = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = objUrl;
      a.download = fileName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(objUrl);

      window.open(
        `https://wa.me/?text=${encodeURIComponent(fallbackCaption)}`,
        "_blank",
        "noopener,noreferrer"
      );
      setHint(
        mimeType === "image/png"
          ? "Downloaded & copied! Paste/attach in WhatsApp."
          : "File downloaded! Attach it in WhatsApp."
      );
    } catch {
      window.open(
        `https://wa.me/?text=${encodeURIComponent(fallbackCaption)}`,
        "_blank",
        "noopener,noreferrer"
      );
      setHint("Opened WhatsApp with alert text.");
    } finally {
      setBusy(false);
      setTimeout(() => setHint(null), 4500);
    }
  };

  return (
    <div className="inline-flex flex-col items-end gap-1">
      <button
        type="button"
        disabled={busy}
        onClick={handleShare}
        className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-2 text-xs font-bold text-white shadow-sm transition hover:bg-emerald-500 disabled:opacity-60"
      >
        {busy ? (
          <Loader2 className="h-3.5 w-3.5 animate-spin" />
        ) : hint === "Shared!" ? (
          <Check className="h-3.5 w-3.5" />
        ) : (
          <Share2 className="h-3.5 w-3.5" />
        )}
        <span>{busy ? "Preparing..." : label}</span>
      </button>
      {hint && (
        <span className="text-[11px] font-medium text-emerald-300">{hint}</span>
      )}
    </div>
  );
}
