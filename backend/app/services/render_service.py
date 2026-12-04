"""HTML/SVG-to-PNG rendering service using local Chromium/Chrome/Edge headless.

Why HTML/SVG + Chromium instead of bare Pillow text:
Pillow without libraqm cannot shape Devanagari or Tamil matras/conjuncts properly.
Chromium's HarfBuzz + DirectWrite engine with Nirmala UI / Noto Sans renders
Hindi, Tamil, and English scripts with zero broken glyphs, crisp SVG icons,
and exact pixel dimensions.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image


def find_browser_executable() -> str | None:
    candidates = [
        os.getenv("CHROME_PATH", "").strip(),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Chromium\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("msedge") or "",
    ]
    for path in candidates:
        if path and Path(path).exists():
            return path
    return None


def render_html_to_png(
    html_content: str,
    output_png_path: Path,
    width: int,
    height: int,
    optimize_png: bool = True,
) -> Path:
    """Render an HTML document at exact width x height pixels to a PNG file."""
    browser = find_browser_executable()
    if not browser:
        raise RuntimeError(
            "No Chromium/Chrome/Edge browser executable found for script-safe rendering."
        )

    output_png_path = output_png_path.resolve()
    output_png_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        html_file = tmp_path / "render.html"
        user_data_dir = tmp_path / "profile"
        html_file.write_text(html_content, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--user-data-dir={user_data_dir}",
            f"--window-size={width},{height}",
            f"--screenshot={output_png_path}",
            html_file.as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

    if not output_png_path.exists():
        raise RuntimeError(
            f"Renderer did not produce PNG at {output_png_path}. "
            f"returncode={proc.returncode}, stderr={proc.stderr[:400]}"
        )

    # Guarantee exact dimensions & optimize file size for cheap Indian smartphones
    with Image.open(output_png_path) as im:
        if im.size != (width, height):
            im = im.resize((width, height), Image.Resampling.LANCZOS)
        if optimize_png:
            im.convert("RGB").save(output_png_path, format="PNG", optimize=True)
        else:
            im.save(output_png_path, format="PNG")

    return output_png_path


def convert_png_to_bw_preview(source_png: Path, bw_png: Path) -> Path:
    """Create a high-contrast black-and-white print preview PNG to verify B&W legibility."""
    bw_png.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source_png) as im:
        gray = im.convert("L")
        gray.save(bw_png, format="PNG", optimize=True)
    return bw_png
