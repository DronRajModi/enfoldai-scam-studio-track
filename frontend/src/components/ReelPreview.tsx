import { AlertTriangle, Download, FileText, Volume2 } from "lucide-react";
import { assetUrl } from "../services/api";
import type { ReelArtifact } from "../types/scam";
import { WhatsAppShareButton } from "./WhatsAppShareButton";

interface ReelPreviewProps {
  reel: ReelArtifact;
  shareText?: string;
}

export function ReelPreview({ reel, shareText = "" }: ReelPreviewProps) {
  if (reel.status !== "completed" || !reel.video_url) {
    return (
      <div className="space-y-4 rounded-2xl border border-amber-500/30 bg-amber-500/10 p-6">
        <div className="flex items-center gap-2 text-amber-300 font-bold">
          <AlertTriangle className="h-5 w-5" />
          <span>Reel Generation Incomplete</span>
        </div>
        <p className="text-xs text-amber-100">
          {reel.error || "Edge TTS or FFmpeg could not assemble the MP4 video."}
        </p>
        {reel.script_text && (
          <pre className="whitespace-pre-wrap rounded-xl bg-[#070B14] p-4 text-xs text-slate-300">
            {reel.script_text}
          </pre>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-base font-bold text-white">
            Vertical Awareness Reel (9:16 MP4 • {reel.duration_seconds}s)
          </h3>
          <p className="text-xs text-slate-400">
            Hook in first 2.5 seconds, AI voiceover narration, matching on-screen captions, and official CTA.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <WhatsAppShareButton
            fileUrl={reel.video_url}
            fileName="scam_studio_awareness_reel.mp4"
            mimeType="video/mp4"
            title="EnfoldAI Scam Awareness Reel"
            shareText={shareText}
            label="Share Reel on WhatsApp"
          />
          {reel.captions_srt_url && (
            <a
              href={assetUrl(reel.captions_srt_url)}
              download="captions.srt"
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2 text-xs font-semibold text-white hover:bg-slate-800"
            >
              <FileText className="h-3.5 w-3.5 text-cyan-400" />
              <span>Captions (.SRT)</span>
            </a>
          )}
          {reel.audio_url && (
            <a
              href={assetUrl(reel.audio_url)}
              download="voiceover.mp3"
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2 text-xs font-semibold text-white hover:bg-slate-800"
            >
              <Volume2 className="h-3.5 w-3.5 text-violet-400" />
              <span>Voiceover (.MP3)</span>
            </a>
          )}
          <a
            href={assetUrl(reel.video_url)}
            download="awareness_reel.mp4"
            className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-violet-600 to-cyan-500 px-4 py-2 text-xs font-bold text-white"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Download Reel (.MP4)</span>
          </a>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[340px_1fr]">
        <div className="flex justify-center rounded-2xl border border-slate-800 bg-[#060912] p-4">
          <video
            src={assetUrl(reel.video_url)}
            controls
            playsInline
            className="aspect-[9/16] w-full max-w-[300px] rounded-xl border border-slate-700 bg-black"
          />
        </div>

        <div className="space-y-3">
          <div className="text-xs font-bold uppercase tracking-wider text-cyan-300">
            Scene-by-Scene Script &amp; Timed Captions
          </div>
          {reel.scenes.map((sc) => (
            <div
              key={sc.scene_number}
              className="rounded-xl border border-slate-800 bg-[#090F1E] p-3.5"
            >
              <div className="flex items-center justify-between text-xs">
                <span className="font-bold text-violet-300">
                  Scene {sc.scene_number}: {sc.title}
                </span>
                <span className="text-slate-400">{sc.duration_seconds}s</span>
              </div>
              <div className="mt-1.5 text-sm font-bold text-white">
                Caption: {sc.caption}
              </div>
              <p className="mt-1 text-xs text-slate-300">Voiceover: {sc.narration}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
