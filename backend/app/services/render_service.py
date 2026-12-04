"""HTML/SVG-to-PNG rendering service using local Chromium/Chrome/Edge.

Uses a single Playwright Chromium session per generation batch (with system
Chromium/Chrome executable) so multi-slide carousels, posters, and reel scenes
render in seconds with minimal memory and 100% HarfBuzz Devanagari/Tamil shaping.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterator

from PIL import Image

_RENDER_LOCK = threading.Lock()


def find_browser_executable() -> str | None:
    candidates = [
        os.getenv("CHROME_PATH", "").strip(),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Chromium\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
        shutil.which("chromium") or "",
        shutil.which("chromium-browser") or "",
        shutil.which("google-chrome") or "",
        shutil.which("msedge") or "",
    ]
    for path in candidates:
        if path and Path(path).exists():
            return path
    return None


def _chromium_args() -> list[str]:
    args = [
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--disable-software-rasterizer",
        "--disable-extensions",
        "--disable-background-networking",
        "--disable-default-apps",
        "--disable-sync",
        "--no-first-run",
        "--mute-audio",
        "--hide-scrollbars",
        "--js-flags=--max-old-space-size=128",
    ]
    if os.name != "nt":
        args.append("--no-zygote")
    return args


def _finalize_png(output_png_path: Path, width: int, height: int, optimize_png: bool) -> Path:
    with Image.open(output_png_path) as im:
        if im.size != (width, height):
            im = im.resize((width, height), Image.Resampling.LANCZOS)
        if optimize_png:
            im.convert("RGB").save(output_png_path, format="PNG", optimize=True)
        else:
            im.save(output_png_path, format="PNG")
    return output_png_path


def _subprocess_render_html_to_png(
    browser: str,
    html_content: str,
    output_png_path: Path,
    width: int,
    height: int,
    optimize_png: bool = True,
) -> Path:
    output_png_path = output_png_path.resolve()
    output_png_path.parent.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    if os.name != "nt":
        env.setdefault("DBUS_SESSION_BUS_ADDRESS", "/dev/null")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        html_file = tmp_path / "render.html"
        user_data_dir = tmp_path / "profile"
        html_file.write_text(html_content, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            *_chromium_args(),
            "--force-device-scale-factor=1",
            f"--user-data-dir={user_data_dir}",
            f"--window-size={width},{height}",
            f"--screenshot={output_png_path}",
            html_file.as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90, env=env)

    if not output_png_path.exists():
        raise RuntimeError(
            f"Renderer did not produce PNG at {output_png_path}. "
            f"returncode={proc.returncode}, stderr={proc.stderr[:400]}"
        )
    return _finalize_png(output_png_path, width, height, optimize_png)


@contextmanager
def render_session() -> Iterator[Callable[[str, Path, int, int, bool], Path]]:
    """
    Open ONE Playwright Chromium browser for a batch of PNG renders,
    closing it cleanly when finished. Falls back to CLI subprocess if Playwright
    cannot launch in the current runtime.
    """
    browser_exe = find_browser_executable()
    if not browser_exe:
        raise RuntimeError(
            "No Chromium/Chrome/Edge browser executable found for script-safe rendering."
        )

    with _RENDER_LOCK:
        try:
            from playwright.sync_api import sync_playwright

            env = os.environ.copy()
            if os.name != "nt":
                env.setdefault("DBUS_SESSION_BUS_ADDRESS", "/dev/null")

            with sync_playwright() as p:
                browser = p.chromium.launch(
                    executable_path=browser_exe,
                    headless=True,
                    args=_chromium_args(),
                    env=env,
                    timeout=90000,
                )
                try:
                    page = browser.new_page(device_scale_factor=1)

                    def _render(
                        html_content: str,
                        output_png_path: Path,
                        width: int,
                        height: int,
                        optimize_png: bool = True,
                    ) -> Path:
                        output_png_path = output_png_path.resolve()
                        output_png_path.parent.mkdir(parents=True, exist_ok=True)
                        page.set_viewport_size({"width": width, "height": height})
                        page.set_content(html_content, wait_until="load", timeout=60000)
                        page.screenshot(path=str(output_png_path), type="png", timeout=60000)
                        return _finalize_png(output_png_path, width, height, optimize_png)

                    yield _render
                    return
                finally:
                    browser.close()
        except Exception:
            # Fallback to single-shot CLI subprocess per image
            def _fallback_render(
                html_content: str,
                output_png_path: Path,
                width: int,
                height: int,
                optimize_png: bool = True,
            ) -> Path:
                return _subprocess_render_html_to_png(
                    browser_exe, html_content, output_png_path, width, height, optimize_png
                )

            yield _fallback_render


def render_html_to_png(
    html_content: str,
    output_png_path: Path,
    width: int,
    height: int,
    optimize_png: bool = True,
) -> Path:
    """Render a single HTML document at exact width x height pixels to a PNG file."""
    with render_session() as render_fn:
        return render_fn(html_content, output_png_path, width, height, optimize_png)


def convert_png_to_bw_preview(source_png: Path, bw_png: Path) -> Path:
    """Create a high-contrast black-and-white print preview PNG to verify B&W legibility."""
    bw_png.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source_png) as im:
        gray = im.convert("L")
        gray.save(bw_png, format="PNG", optimize=True)
    return bw_png
