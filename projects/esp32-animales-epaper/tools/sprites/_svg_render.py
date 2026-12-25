"""Helper compartido para renderizar sprites vectoriales SVG 168x128 1-bit via Chrome headless."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

WIDTH = 168
HEIGHT = 128
SCALE = 4


def _find_browser() -> str:
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        if Path(p).exists():
            return p
    raise FileNotFoundError("No se encontro Chrome ni Edge para renderizar SVG")


def render_svg_1bit(body: str, w: int = WIDTH, h: int = HEIGHT, cutoff: int = 165) -> Image.Image:
    """Renderiza SVG con viewBox w x h a 4x supersampling y reduce a 1-bit puro (0 o 255)."""
    browser = _find_browser()
    rw, rh = w * SCALE, h * SCALE
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{rw}" height="{rh}">'
        f'<rect width="{w}" height="{h}" fill="#FFFFFF"/>'
        f'<g stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>'
    )
    html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<style>*{{margin:0;padding:0}}html,body{{width:{rw}px;height:{rh}px;overflow:hidden;background:#fff;}}"
        f"svg{{display:block;width:{rw}px;height:{rh}px;}}</style></head>"
        f"<body>{svg}</body></html>"
    )
    tmp = Path(tempfile.mkdtemp(prefix="sprite_svg_"))
    try:
        html_path = tmp / "s.html"
        png_path = tmp / "s.png"
        prof = tmp / "prof"
        prof.mkdir(parents=True, exist_ok=True)
        html_path.write_text(html, encoding="utf-8")
        subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--disable-extensions",
                "--no-first-run",
                "--no-default-browser-check",
                "--hide-scrollbars",
                "--force-device-scale-factor=1",
                f"--user-data-dir={prof}",
                f"--window-size={rw},{rh}",
                f"--screenshot={png_path}",
                html_path.as_uri(),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
            timeout=45,
        )
        with Image.open(png_path) as im:
            gray = im.convert("L")
            if gray.size != (w, h):
                gray = gray.resize((w, h), Image.Resampling.LANCZOS)
            return gray.point(lambda p: 255 if p > cutoff else 0, mode="L")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def speech_bubble_svg(text: str, bx0: float = 104, by0: float = 4, bx1: float = 164, by1: float = 28) -> str:
    """Burbuja de dialogo limpia en la esquina superior derecha para Frame B."""
    cx = (bx0 + bx1) / 2.0
    cy = (by0 + by1) / 2.0 + 4.0
    fs = 11 if len(text) <= 7 else (9.5 if len(text) <= 10 else 8.5)
    px = bx0 + 11
    return (
        f'<polygon points="{px},{by1-2} {px-7},{by1+9} {px+9},{by1-2}" fill="#000000"/>'
        f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="2.6"/>'
        f'<polygon points="{px+1},{by1-3} {px-4},{by1+5} {px+7},{by1-3}" fill="#FFFFFF"/>'
        f'<text x="{cx}" y="{cy}" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" '
        f'font-size="{fs}" font-weight="900" fill="#000000">{text}</text>'
    )
