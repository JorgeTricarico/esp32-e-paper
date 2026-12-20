#!/usr/bin/env python3
"""
Renderiza las 32 escenas SVG vectoriales (8 canciones x 4 etapas) mediante
Chrome headless en paralelo a assets/song_scenes/<id>_<0..3>.png (1280x820).

Uso:
  python tools/compose_song_scenes.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, Tuple

from PIL import Image

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import song_svg_common as c  # noqa: E402
import song_svg_part1 as p1  # noqa: E402
import song_svg_part2 as p2  # noqa: E402

OUT_DIR = c.ROOT_DIR / "assets" / "song_scenes"
SVG_TMP_DIR = TOOLS_DIR / ".svg_render_tmp"


def find_browser() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for p in candidates:
        if Path(p).exists():
            return p
    raise FileNotFoundError("No se encontro Chrome ni Edge para renderizar SVGs")


def render_one_svg(browser: str, name: str, svg_xml: str) -> Tuple[str, Path]:
    SVG_TMP_DIR.mkdir(parents=True, exist_ok=True)
    html_path = SVG_TMP_DIR / f"{name}.html"
    png_out = OUT_DIR / f"{name}.png"
    html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<style>*{{margin:0;padding:0}}html,body{{width:{c.W}px;height:{c.H}px;overflow:hidden;background:#fff;}}"
        f"svg{{display:block;width:{c.W}px;height:{c.H}px;}}</style></head>"
        f"<body>{svg_xml}</body></html>"
    )
    html_path.write_text(html, encoding="utf-8")

    # Directorio de perfil temporal por worker para paralelismo limpio sin locks de Chrome
    profile_dir = SVG_TMP_DIR / f"prof_{name}"
    profile_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        f"--user-data-dir={profile_dir}",
        f"--window-size={c.W},{c.H}",
        f"--screenshot={png_out}",
        html_path.as_uri(),
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=30)

    # Verificar dimension exacta 1280x960
    with Image.open(png_out) as im:
        rgb = im.convert("RGB")
        if rgb.size != (c.W, c.H):
            rgb = rgb.resize((c.W, c.H), Image.Resampling.LANCZOS)
        rgb.save(png_out)
    return name, png_out


def main() -> int:
    browser = find_browser()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if SVG_TMP_DIR.exists():
        shutil.rmtree(SVG_TMP_DIR, ignore_errors=True)
    SVG_TMP_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[ART] Generando 32 SVGs vectoriales con {Path(browser).name}...", flush=True)
    all_svgs: Dict[str, str] = {}
    all_svgs.update(p1.build_part1_svgs())
    all_svgs.update(p2.build_part2_svgs())

    done = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(render_one_svg, browser, k, v) for k, v in all_svgs.items()]
        for fut in as_completed(futs):
            name, _ = fut.result()
            done += 1

    shutil.rmtree(SVG_TMP_DIR, ignore_errors=True)
    print(f"[OK] Renderizadas {done} escenas SVG limpias en {OUT_DIR}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
