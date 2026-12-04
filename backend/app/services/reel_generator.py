"""Automated 9:16 Vertical Awareness Reel Generator (Edge TTS + Chromium Scenes + FFmpeg)."""

from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg

from app.config import BRAND_NAME
from app.schemas.analysis import ReelSceneContent, ScamAnalysisResponse
from app.schemas.campaign import ReelArtifact
from app.services.carousel_generator import SVG_ICONS
from app.services.render_service import render_session
from app.services.tts_service import synthesize_speech_clip
from app.utils.file_utils import get_campaign_dir


def _probe_audio_duration(ffmpeg_exe: str, audio_path: Path, fallback: float) -> float:
    try:
        proc = subprocess.run(
            [ffmpeg_exe, "-i", str(audio_path)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
        if m:
            hrs, mins, secs = int(m.group(1)), int(m.group(2)), float(m.group(3))
            dur = hrs * 3600 + mins * 60 + secs
            if dur > 0.5:
                return dur
    except Exception:
        pass
    return fallback


def _format_srt_time(seconds: float) -> str:
    ms = int(round((seconds - int(seconds)) * 1000))
    total_sec = int(seconds)
    s = total_sec % 60
    m = (total_sec // 60) % 60
    h = total_sec // 3600
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _build_reel_scene_html(
    scene: ReelSceneContent,
    total_scenes: int,
    analysis: ScamAnalysisResponse,
) -> str:
    icon_svg = SVG_ICONS.get(scene.visual_cue, SVG_ICONS["alert"])
    is_hook = scene.scene_number == 1
    is_help = scene.scene_number == total_scenes
    accent = "#F59E0B" if is_hook else "#22D3EE" if is_help else "#A78BFA"

    progress_bars = "".join(
        f'<div class="pbar {"filled" if i < scene.scene_number else ""}"></div>'
        for i in range(total_scenes)
    )

    help_badge = ""
    if is_help:
        help_badge = """
        <div class="help-box">
          <div>CALL <strong>1930</strong></div>
          <div>cybercrime.gov.in • Chakshu (sancharsaathi.gov.in)</div>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="{html.escape(analysis.language)}">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px;
    height: 1920px;
    font-family: "Nirmala UI", "Noto Sans Devanagari", "Noto Sans Tamil", "Noto Sans", "Segoe UI", system-ui, sans-serif;
    background: radial-gradient(circle at 50% 18%, rgba(124,58,237,0.32), transparent 48%),
                radial-gradient(circle at 50% 82%, rgba(6,182,212,0.24), transparent 52%),
                linear-gradient(170deg, #060913 0%, #0C1327 55%, #060A15 100%);
    color: #FFFFFF;
    padding: 72px 68px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .top-section {{
    display: flex;
    flex-direction: column;
    gap: 28px;
  }}
  .progress-row {{
    display: grid;
    grid-template-columns: repeat({total_scenes}, 1fr);
    gap: 12px;
  }}
  .pbar {{
    height: 10px;
    border-radius: 999px;
    background: rgba(255,255,255,0.18);
  }}
  .pbar.filled {{
    background: linear-gradient(90deg, #7C3AED, #22D3EE);
  }}
  .header-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .brand {{
    background: rgba(255,255,255,0.08);
    border: 2px solid rgba(255,255,255,0.16);
    border-radius: 999px;
    padding: 12px 26px;
    font-size: 26px;
    font-weight: 800;
    letter-spacing: 0.5px;
  }}
  .scene-tag {{
    border: 2px solid {accent};
    color: {accent};
    background: rgba(15,23,42,0.75);
    padding: 10px 24px;
    border-radius: 999px;
    font-size: 24px;
    font-weight: 800;
    text-transform: uppercase;
  }}
  .main-stage {{
    background: rgba(15, 23, 42, 0.72);
    border: 2px solid rgba(148,163,184,0.22);
    border-radius: 40px;
    padding: 76px 58px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 38px;
    box-shadow: 0 28px 80px rgba(0,0,0,0.5);
  }}
  .scam-title {{
    font-size: 32px;
    font-weight: 700;
    color: #94A3B8;
  }}
  .caption-box {{
    background: #0B1120;
    border: 3px solid {accent};
    border-radius: 28px;
    padding: 40px 44px;
    width: 100%;
  }}
  .caption-text {{
    font-size: 62px;
    line-height: 1.24;
    font-weight: 900;
    color: #FFFFFF;
  }}
  .narration-sub {{
    font-size: 36px;
    line-height: 1.42;
    color: #CBD5E1;
    font-weight: 500;
  }}
  .help-box {{
    width: 100%;
    background: rgba(6,182,212,0.16);
    border: 2px solid #22D3EE;
    border-radius: 22px;
    padding: 24px;
    font-size: 30px;
    line-height: 1.45;
    color: #ECFEFF;
  }}
  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(15,23,42,0.86);
    border: 2px solid rgba(255,255,255,0.14);
    border-radius: 22px;
    padding: 22px 32px;
    font-size: 24px;
    font-weight: 700;
    color: #CBD5E1;
  }}
  .footer strong {{
    color: #22D3EE;
  }}
</style>
</head>
<body>
  <div class="top-section">
    <div class="progress-row">{progress_bars}</div>
    <div class="header-row">
      <div class="brand">{BRAND_NAME} • SCAM STUDIO</div>
      <div class="scene-tag">{html.escape(scene.title)}</div>
    </div>
  </div>

  <div class="main-stage">
    <div>{icon_svg}</div>
    <div class="scam-title">{html.escape(analysis.scam_name)}</div>
    <div class="caption-box">
      <div class="caption-text">{html.escape(scene.caption)}</div>
    </div>
    <div class="narration-sub">{html.escape(scene.narration)}</div>
    {help_badge}
  </div>

  <div class="footer">
    <span><strong>1930</strong> • cybercrime.gov.in</span>
    <span>Awareness by <strong>{BRAND_NAME}</strong></span>
  </div>
</body>
</html>"""


def generate_reel(analysis: ScamAnalysisResponse) -> ReelArtifact:
    """
    Generate vertical 9:16 awareness reel MP4 with synchronized Edge TTS voiceover & captions.
    Never fakes success: returns status='incomplete' with real error if FFmpeg/TTS fails.
    """
    campaign_dir = get_campaign_dir(analysis.campaign_id)
    reel_dir = campaign_dir / "reel"
    reel_dir.mkdir(parents=True, exist_ok=True)

    scenes = analysis.reel_scenes
    if not scenes:
        return ReelArtifact(status="incomplete", error="No reel scenes in analysis.")

    try:
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:
        return ReelArtifact(status="incomplete", error=f"FFmpeg unavailable: {exc}")

    segment_paths: list[Path] = []
    audio_paths: list[Path] = []
    srt_entries: list[str] = []
    scene_records: list[dict] = []
    elapsed = 0.0
    total_scenes = len(scenes)

    try:
        with render_session() as render_png:
            for idx, scene in enumerate(scenes):
                scene_png = reel_dir / f"scene_{idx + 1:02d}.png"
                html_doc = _build_reel_scene_html(scene, total_scenes, analysis)
                render_png(html_doc, scene_png, 1080, 1920, True)

        for idx, scene in enumerate(scenes):
            scene_png = reel_dir / f"scene_{idx + 1:02d}.png"
            scene_audio = reel_dir / f"scene_{idx + 1:02d}.mp3"
            scene_seg = reel_dir / f"seg_{idx + 1:02d}.mp4"

            tts_ok, tts_err = synthesize_speech_clip(scene.narration, analysis.language, scene_audio)
            if not tts_ok:
                return ReelArtifact(
                    status="incomplete",
                    error=f"Voiceover generation failed on scene {idx + 1}: {tts_err}",
                    script_text="\n".join(f"[{s.title}] {s.narration}" for s in scenes),
                )

            actual_dur = _probe_audio_duration(ffmpeg_exe, scene_audio, scene.duration_seconds)
            # Slight padding so voiceover breathes cleanly
            seg_dur = round(actual_dur + 0.25, 2)

            # Encode single-scene MP4 segment
            subprocess.run(
                [
                    ffmpeg_exe,
                    "-y",
                    "-loop",
                    "1",
                    "-i",
                    str(scene_png),
                    "-i",
                    str(scene_audio),
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "26",
                    "-t",
                    str(seg_dur),
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "128k",
                    "-ar",
                    "44100",
                    "-ac",
                    "2",
                    "-shortest",
                    str(scene_seg),
                ],
                check=True,
                capture_output=True,
                timeout=60,
            )

            segment_paths.append(scene_seg)
            audio_paths.append(scene_audio)
            start_ts = _format_srt_time(elapsed)
            end_ts = _format_srt_time(elapsed + seg_dur)
            srt_entries.append(f"{idx + 1}\n{start_ts} --> {end_ts}\n{scene.caption}\n")
            elapsed += seg_dur

            scene_records.append(
                {
                    "scene_number": idx + 1,
                    "title": scene.title,
                    "duration_seconds": seg_dur,
                    "caption": scene.caption,
                    "narration": scene.narration,
                    "image_url": f"/api/campaigns/{analysis.campaign_id}/files/reel/scene_{idx + 1:02d}.png",
                }
            )

        concat_list = reel_dir / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{p.resolve().as_posix()}'" for p in segment_paths),
            encoding="utf-8",
        )

        final_mp4 = reel_dir / "awareness_reel.mp4"
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_list),
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(final_mp4),
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )

        srt_path = reel_dir / "captions.srt"
        srt_path.write_text("\n".join(srt_entries), encoding="utf-8")

        # Also combine voiceover MP3 for standalone audio download
        voice_concat = reel_dir / "voice_concat.txt"
        voice_concat.write_text(
            "\n".join(f"file '{p.resolve().as_posix()}'" for p in audio_paths),
            encoding="utf-8",
        )
        full_audio = reel_dir / "voiceover.mp3"
        subprocess.run(
            [
                ffmpeg_exe,
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(voice_concat),
                "-c",
                "copy",
                str(full_audio),
            ],
            check=False,
            capture_output=True,
            timeout=30,
        )

        # Cleanup intermediate segments to keep campaign folder lightweight
        for seg in segment_paths:
            seg.unlink(missing_ok=True)
        concat_list.unlink(missing_ok=True)
        voice_concat.unlink(missing_ok=True)

        if not final_mp4.exists() or final_mp4.stat().st_size < 1024:
            return ReelArtifact(status="incomplete", error="Final MP4 file was not produced.")

        return ReelArtifact(
            status="completed",
            video_url=f"/api/campaigns/{analysis.campaign_id}/files/reel/awareness_reel.mp4",
            audio_url=(
                f"/api/campaigns/{analysis.campaign_id}/files/reel/voiceover.mp3"
                if full_audio.exists()
                else None
            ),
            captions_srt_url=f"/api/campaigns/{analysis.campaign_id}/files/reel/captions.srt",
            duration_seconds=round(elapsed, 2),
            scenes=scene_records,
            script_text="\n\n".join(f"[{s.title}] {s.narration}" for s in scenes),
        )
    except Exception as exc:
        return ReelArtifact(
            status="incomplete",
            error=f"Reel assembly error: {exc}",
            script_text="\n\n".join(f"[{s.title}] {s.narration}" for s in scenes),
        )
