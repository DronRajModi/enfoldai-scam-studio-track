import { Check, ChevronDown, Instagram, Loader2, MessageCircle, Send, Share2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { assetUrl } from "../services/api";

interface SocialShareMenuProps {
  fileUrl: string;
  fileName: string;
  mimeType: string;
  title: string;
  shareText: string;
  whatsappLabel?: string;
}

type Platform = "whatsapp" | "instagram" | "facebook" | "telegram" | "x" | "native";

export function SocialShareMenu({
  fileUrl,
  fileName,
  mimeType,
  title,
  shareText,
  whatsappLabel = "Share on WhatsApp",
}: SocialShareMenuProps) {
  const [busy, setBusy] = useState(false);
  const [open, setOpen] = useState(false);
  const [hint, setHint] = useState<string | null>(null);
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const close = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);

  const triggerShare = async (platform: Platform) => {
    setOpen(false);
    setBusy(true);
    setHint(null);

    const resolvedUrl = assetUrl(fileUrl);
    const caption =
      shareText ||
      `${title}\n\nReport cyber scams: Call 1930 | cybercrime.gov.in | Chakshu (sancharsaathi.gov.in) — EnfoldAI Scam Studio`;

    try {
      const resp = await fetch(resolvedUrl);
      const blob = await resp.blob();
      const file = new File([blob], fileName, { type: blob.type || mimeType });

      // Use native OS/mobile share sheet when user picks "Device Share" or on mobile WhatsApp/Instagram
      const canNativeFiles =
        typeof navigator !== "undefined" &&
        typeof navigator.share === "function" &&
        typeof navigator.canShare === "function" &&
        navigator.canShare({ files: [file] });

      if (platform === "native" && canNativeFiles) {
        await navigator.share({ files: [file], title, text: caption });
        setHint("Shared via device sheet!");
        return;
      }

      if (platform === "whatsapp" && canNativeFiles && /Android|iPhone|iPad/i.test(navigator.userAgent)) {
        await navigator.share({ files: [file], title, text: caption });
        setHint("Shared to WhatsApp!");
        return;
      }

      // Copy caption text to clipboard for easy paste into Instagram/Facebook/WhatsApp
      try {
        await navigator.clipboard.writeText(caption);
      } catch {
        // ignore clipboard text failure
      }

      // Copy image into clipboard when PNG
      if (mimeType === "image/png" && typeof ClipboardItem !== "undefined" && navigator.clipboard?.write) {
        try {
          await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
        } catch {
          // ignore clipboard image failure
        }
      }

      // Download generated media file so user can attach it immediately
      const objUrl = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = objUrl;
      a.download = fileName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(objUrl);

      const encoded = encodeURIComponent(caption);
      if (platform === "whatsapp") {
        window.open(`https://wa.me/?text=${encoded}`, "_blank", "noopener,noreferrer");
        setHint("Media downloaded! Attach/paste in WhatsApp.");
      } else if (platform === "instagram") {
        window.open("https://www.instagram.com/", "_blank", "noopener,noreferrer");
        setHint("Media downloaded & caption copied! Upload on Instagram.");
      } else if (platform === "facebook") {
        window.open(
          `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent("https://cybercrime.gov.in/")}&quote=${encoded}`,
          "_blank",
          "noopener,noreferrer"
        );
        setHint("Media downloaded & text copied! Attach in Facebook post.");
      } else if (platform === "telegram") {
        window.open(
          `https://t.me/share/url?url=${encodeURIComponent("https://cybercrime.gov.in/")}&text=${encoded}`,
          "_blank",
          "noopener,noreferrer"
        );
        setHint("Media downloaded! Attach in Telegram.");
      } else if (platform === "x") {
        window.open(
          `https://twitter.com/intent/tweet?text=${encodeURIComponent(caption.slice(0, 260))}`,
          "_blank",
          "noopener,noreferrer"
        );
        setHint("Media downloaded! Attach to your X post.");
      } else if (canNativeFiles) {
        await navigator.share({ files: [file], title, text: caption });
      } else {
        setHint("File downloaded & caption copied!");
      }
    } catch {
      const encoded = encodeURIComponent(caption);
      if (platform === "whatsapp") {
        window.open(`https://wa.me/?text=${encoded}`, "_blank", "noopener,noreferrer");
      } else if (platform === "instagram") {
        window.open("https://www.instagram.com/", "_blank", "noopener,noreferrer");
      } else if (platform === "facebook") {
        window.open("https://www.facebook.com/", "_blank", "noopener,noreferrer");
      } else if (platform === "telegram") {
        window.open(`https://t.me/share/url?url=https://cybercrime.gov.in/&text=${encoded}`, "_blank", "noopener,noreferrer");
      } else if (platform === "x") {
        window.open(`https://twitter.com/intent/tweet?text=${encoded}`, "_blank", "noopener,noreferrer");
      }
      setHint("Opened platform with alert caption.");
    } finally {
      setBusy(false);
      setTimeout(() => setHint(null), 5000);
    }
  };

  return (
    <div className="relative inline-flex flex-col items-end gap-1" ref={menuRef}>
      <div className="inline-flex rounded-xl shadow-sm">
        <button
          type="button"
          disabled={busy}
          onClick={() => triggerShare("whatsapp")}
          className="inline-flex items-center gap-1.5 rounded-l-xl bg-emerald-600 px-3 py-2 text-xs font-bold text-white transition hover:bg-emerald-500 disabled:opacity-60"
        >
          {busy ? (
            <Loader2 className="h-3.5 w-3.5 animate-spin" />
          ) : hint?.includes("Shared") ? (
            <Check className="h-3.5 w-3.5" />
          ) : (
            <MessageCircle className="h-3.5 w-3.5" />
          )}
          <span>{busy ? "Preparing..." : whatsappLabel}</span>
        </button>

        <button
          type="button"
          disabled={busy}
          onClick={() => setOpen((p) => !p)}
          className="inline-flex items-center gap-1 rounded-r-xl border-l border-emerald-500/40 bg-emerald-700 px-2.5 py-2 text-xs font-bold text-white transition hover:bg-emerald-600 disabled:opacity-60"
          aria-label="More social platforms"
          title="Share on Instagram, Facebook, Telegram, X"
        >
          <Share2 className="h-3.5 w-3.5" />
          <ChevronDown className="h-3.5 w-3.5" />
        </button>
      </div>

      {open && (
        <div className="absolute right-0 top-10 z-30 w-56 rounded-2xl border border-slate-700 bg-[#0D1323] p-1.5 shadow-2xl">
          <button
            type="button"
            onClick={() => triggerShare("instagram")}
            className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs font-semibold text-slate-200 hover:bg-pink-500/15 hover:text-pink-200"
          >
            <Instagram className="h-4 w-4 text-pink-400" />
            <span>Instagram (Reel / Post)</span>
          </button>
          <button
            type="button"
            onClick={() => triggerShare("facebook")}
            className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs font-semibold text-slate-200 hover:bg-blue-500/15 hover:text-blue-200"
          >
            <Share2 className="h-4 w-4 text-blue-400" />
            <span>Facebook</span>
          </button>
          <button
            type="button"
            onClick={() => triggerShare("telegram")}
            className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs font-semibold text-slate-200 hover:bg-sky-500/15 hover:text-sky-200"
          >
            <Send className="h-4 w-4 text-sky-400" />
            <span>Telegram</span>
          </button>
          <button
            type="button"
            onClick={() => triggerShare("x")}
            className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs font-semibold text-slate-200 hover:bg-slate-700/60 hover:text-white"
          >
            <Share2 className="h-4 w-4 text-slate-300" />
            <span>X (Twitter)</span>
          </button>
          <button
            type="button"
            onClick={() => triggerShare("native")}
            className="mt-1 flex w-full items-center gap-2.5 border-t border-slate-800 px-3 py-2 pt-2.5 text-left text-xs font-semibold text-cyan-300 hover:bg-cyan-500/10"
          >
            <Share2 className="h-4 w-4 text-cyan-400" />
            <span>Device Share Sheet / Copy</span>
          </button>
        </div>
      )}

      {hint && (
        <span className="text-[11px] font-medium text-emerald-300">{hint}</span>
      )}
    </div>
  );
}
