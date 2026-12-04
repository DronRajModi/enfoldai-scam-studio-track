import { FileAudio, FileImage, Link2, MessageSquareText, UploadCloud, X } from "lucide-react";
import { useRef, useState } from "react";
import { cn } from "../lib/utils";

interface UploadZoneProps {
  inputType: "text" | "image" | "audio" | "url";
  onInputTypeChange: (t: "text" | "image" | "audio" | "url") => void;
  textInput: string;
  onTextInputChange: (v: string) => void;
  contextNote: string;
  onContextNoteChange: (v: string) => void;
  urlInput: string;
  onUrlInputChange: (v: string) => void;
  file: File | null;
  onFileChange: (f: File | null) => void;
  onQuickPreset?: (text: string) => void;
}

const INPUT_MODES = [
  { id: "text", label: "Text / SMS / Story", icon: MessageSquareText },
  { id: "image", label: "Screenshot / QR", icon: FileImage },
  { id: "audio", label: "Call Audio", icon: FileAudio },
  { id: "url", label: "Article URL", icon: Link2 },
] as const;

const QUICK_PRESETS = [
  {
    label: "Electricity Bill SMS",
    text: "Dear Customer, your electricity power will be disconnected tonight at 9:30 PM from electricity board because your previous month bill was not updated. Immediately call our officer Mr. Rajesh Verma at +91 9876543210 or pay via http://bijli-bill-pay.in/quick",
  },
  {
    label: "WFH Job Offer",
    text: "CONGRATULATIONS! Part-time Work From Home job with Amazon Partners. Earn Rs. 5000 to Rs. 8000 daily by liking videos. Pay refundable registration fee Rs. 999 to UPI hr.desk@okaxis and contact +91 9123456789 on Telegram.",
  },
  {
    label: "Bank KYC Update",
    text: "URGENT SBI ALERT: Dear Rahul Sharma, your account A/C 304512349876 will be blocked today within 24 hours. Complete PAN KYC immediately at https://sbi-kyc-verify-now.xyz/login or share OTP with support +91 9988776655.",
  },
];

export function UploadZone({
  inputType,
  onInputTypeChange,
  textInput,
  onTextInputChange,
  contextNote,
  onContextNoteChange,
  urlInput,
  onUrlInputChange,
  file,
  onFileChange,
}: UploadZoneProps) {
  const [dragActive, setDragActive] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const accept =
    inputType === "image"
      ? ".jpg,.jpeg,.png,.webp"
      : inputType === "audio"
      ? ".mp3,.wav,.m4a"
      : undefined;

  const validateAndPickFile = (picked: File | null) => {
    setLocalError(null);
    if (!picked) {
      onFileChange(null);
      return;
    }
    const name = picked.name.toLowerCase();
    if (inputType === "image" && !/\.(jpg|jpeg|png|webp)$/.test(name)) {
      setLocalError("Unsupported image format. Use JPG, JPEG, PNG, or WEBP.");
      return;
    }
    if (inputType === "audio" && !/\.(mp3|wav|m4a)$/.test(name)) {
      setLocalError("Unsupported audio format. Use MP3, WAV, or M4A.");
      return;
    }
    if (picked.size > 15 * 1024 * 1024) {
      setLocalError("File exceeds 15 MB limit.");
      return;
    }
    onFileChange(picked);
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        {INPUT_MODES.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            type="button"
            onClick={() => {
              onInputTypeChange(id);
              setLocalError(null);
              if (id === "text" || id === "url") onFileChange(null);
            }}
            className={cn(
              "flex items-center justify-center gap-2 rounded-xl border px-3 py-2.5 text-xs font-semibold transition sm:text-sm",
              inputType === id
                ? "border-violet-500 bg-violet-600/20 text-white shadow-sm shadow-violet-600/20"
                : "border-slate-800 bg-slate-900/60 text-slate-400 hover:border-slate-700 hover:text-slate-200"
            )}
          >
            <Icon className="h-4 w-4 shrink-0" />
            <span>{label}</span>
          </button>
        ))}
      </div>

      {inputType === "text" && (
        <div className="space-y-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-medium text-slate-400">Try synthetic test scams:</span>
            {QUICK_PRESETS.map((p) => (
              <button
                key={p.label}
                type="button"
                onClick={() => onTextInputChange(p.text)}
                className="rounded-full border border-cyan-500/30 bg-cyan-500/10 px-3 py-1 text-xs font-medium text-cyan-300 transition hover:bg-cyan-500/20"
              >
                {p.label}
              </button>
            ))}
          </div>
          <textarea
            rows={6}
            value={textInput}
            onChange={(e) => onTextInputChange(e.target.value)}
            placeholder="Paste a suspicious SMS, WhatsApp forward, email, fake job offer, RBI/police advisory, or victim story..."
            className="w-full rounded-2xl border border-slate-700/80 bg-[#080D1A] p-4 text-sm text-slate-100 placeholder-slate-500 focus:border-violet-500 focus:outline-none focus:ring-1 focus:ring-violet-500"
          />
        </div>
      )}

      {(inputType === "image" || inputType === "audio") && (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragActive(true);
          }}
          onDragLeave={() => setDragActive(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragActive(false);
            const dropped = e.dataTransfer.files?.[0] || null;
            validateAndPickFile(dropped);
          }}
          onClick={() => fileRef.current?.click()}
          className={cn(
            "cursor-pointer rounded-2xl border-2 border-dashed p-8 text-center transition",
            dragActive
              ? "border-cyan-400 bg-cyan-500/10"
              : "border-slate-700 bg-[#080D1A]/70 hover:border-violet-500/70"
          )}
        >
          <input
            ref={fileRef}
            type="file"
            accept={accept}
            className="hidden"
            onChange={(e) => validateAndPickFile(e.target.files?.[0] || null)}
          />
          <UploadCloud className="mx-auto h-10 w-10 text-violet-400" />
          <p className="mt-3 text-sm font-semibold text-white">
            {inputType === "image"
              ? "Drop suspicious screenshot or QR image here, or click to browse"
              : "Drop call recording or voice note here, or click to browse"}
          </p>
          <p className="mt-1 text-xs text-slate-400">
            {inputType === "image"
              ? "Supports JPG, JPEG, PNG, WEBP (up to 15 MB). Faces, QR codes & PII are auto-blurred."
              : "Supports MP3, WAV, M4A (up to 15 MB). Auto-transcribed & PII-redacted."}
          </p>

          {file && (
            <div
              onClick={(e) => e.stopPropagation()}
              className="mt-4 inline-flex items-center gap-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-2 text-xs text-emerald-200"
            >
              <span className="font-semibold">{file.name}</span>
              <span className="text-emerald-300/80">
                ({(file.size / 1024).toFixed(1)} KB • Ready)
              </span>
              <button
                type="button"
                onClick={() => onFileChange(null)}
                className="rounded p-0.5 hover:bg-emerald-500/20"
              >
                <X className="h-3.5 w-3.5" />
              </button>
            </div>
          )}
          {localError && <p className="mt-3 text-xs font-semibold text-rose-400">{localError}</p>}
        </div>
      )}

      {inputType === "url" && (
        <div className="space-y-2">
          <input
            type="url"
            value={urlInput}
            onChange={(e) => onUrlInputChange(e.target.value)}
            placeholder="https://example-news-site.com/scam-advisory-article"
            className="w-full rounded-xl border border-slate-700/80 bg-[#080D1A] px-4 py-3 text-sm text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
          />
          <p className="text-xs text-slate-400">
            Safe read-only fetch: Scam Studio extracts public article text only and never opens suspicious links in a browser.
          </p>
        </div>
      )}

      <div>
        <label className="mb-1.5 block text-xs font-medium text-slate-400">
          Optional context (e.g., &ldquo;Received on my father&apos;s WhatsApp&rdquo;)
        </label>
        <input
          type="text"
          value={contextNote}
          onChange={(e) => onContextNoteChange(e.target.value)}
          placeholder="Add any helpful context..."
          className="w-full rounded-xl border border-slate-800 bg-[#080D1A] px-4 py-2.5 text-sm text-slate-200 placeholder-slate-500 focus:border-violet-500 focus:outline-none"
        />
      </div>
    </div>
  );
}
