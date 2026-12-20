#!/usr/bin/env python3
"""
Renderiza en paralelo los 42 sprites ilustrados nuevos (Frame A + Frame B = 84 PNGs
512x512 B/N) del catalogo ABC extra mediante Chrome headless hacia
assets/abc_extra_sprites/<id>_a.png y <id>_b.png, e imprime metricas 1-bit en 128x128.

Uso:
  python tools/compose_abc_extra_sprites.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable, Dict, Tuple

from PIL import Image, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import abc_extra_art_g1 as g1  # noqa: E402
import abc_extra_art_g2 as g2  # noqa: E402
import abc_extra_art_g3 as g3  # noqa: E402
import abc_extra_art_g4 as g4  # noqa: E402
import abc_extra_catalog as cat  # noqa: E402

ROOT_DIR = TOOLS_DIR.parent
OUT_DIR = ROOT_DIR / "assets" / "abc_extra_sprites"
TMP_DIR = TOOLS_DIR / ".abc_extra_svg_tmp"
SIZE = 512


def find_browser() -> str:
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        if Path(p).exists():
            return p
    raise FileNotFoundError("No se encontro Chrome ni Edge para renderizar sprites")


def wrap_512(body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}">'
        f'<rect width="{SIZE}" height="{SIZE}" fill="#FFFFFF"/>'
        f'<g stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>'
    )


def render_one(browser: str, key: str, svg_xml: str) -> Tuple[str, Path]:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    html_path = TMP_DIR / f"{key}.html"
    png_out = OUT_DIR / f"{key}.png"
    html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<style>*{{margin:0;padding:0}}html,body{{width:{SIZE}px;height:{SIZE}px;overflow:hidden;background:#fff;}}"
        f"svg{{display:block;width:{SIZE}px;height:{SIZE}px;}}</style></head>"
        f"<body>{svg_xml}</body></html>"
    )
    html_path.write_text(html, encoding="utf-8")

    prof = TMP_DIR / f"prof_{key}"
    prof.mkdir(parents=True, exist_ok=True)
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--disable-extensions",
        "--no-first-run",
        "--no-default-browser-check",
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        f"--user-data-dir={prof}",
        f"--window-size={SIZE},{SIZE}",
        f"--screenshot={png_out}",
        html_path.as_uri(),
    ]
    last_exc = None
    for attempt in range(2):
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=45)
            last_exc = None
            break
        except Exception as exc:
            last_exc = exc
            png_out.unlink(missing_ok=True)
    if last_exc is not None:
        raise last_exc

    with Image.open(png_out) as im:
        rgb = im.convert("RGB")
        if rgb.size != (SIZE, SIZE):
            rgb = rgb.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
        rgb.save(png_out)
    return key, png_out


def measure_pair_128(name: str) -> Tuple[float, float]:
    ia = Image.open(OUT_DIR / f"{name}_a.png").convert("L")
    ib = Image.open(OUT_DIR / f"{name}_b.png").convert("L")
    ba = ia.point(lambda v: 255 if v < 225 else 0, mode="L").getbbox()
    bb = ib.point(lambda v: 255 if v < 225 else 0, mode="L").getbbox()
    assert ba is not None and bb is not None, f"Sprite vacio: {name}"
    ux0 = max(0, min(ba[0], bb[0]) - 8)
    uy0 = max(0, min(ba[1], bb[1]) - 8)
    ux1 = min(ia.width, max(ba[2], bb[2]) + 8)
    uy1 = min(ia.height, max(ba[3], bb[3]) + 8)
    uw, uh = max(1, ux1 - ux0), max(1, uy1 - uy0)
    scale = min(116.0 / float(uw), 116.0 / float(uh))
    nw, nh = max(1, int(round(uw * scale))), max(1, int(round(uh * scale)))
    ox, oy = (128 - nw) // 2, (128 - nh) // 2

    out = []
    for im in (ia, ib):
        c = im.crop((ux0, uy0, ux1, uy1)).resize((nw, nh), Image.Resampling.LANCZOS)
        cv = Image.new("L", (128, 128), 255)
        cv.paste(c, (ox, oy))
        out.append(cv.point(lambda v: 0 if v < 170 else 255, mode="L"))
    fa, fb = out
    da = list(fa.get_flattened_data())
    db = list(fb.get_flattened_data())
    bbox_a = ImageOps.invert(fa).getbbox()
    if bbox_a:
        area_a = max(1, (bbox_a[2] - bbox_a[0]) * (bbox_a[3] - bbox_a[1]))
        ink_bbox_pct = 100.0 * sum(1 for x in da if x == 0) / float(area_a)
    else:
        ink_bbox_pct = 0.0
    diff_pct = 100.0 * sum(1 for x, y in zip(da, db) if x != y) / float(len(da))
    return ink_bbox_pct, diff_pct


def main() -> int:
    browser = find_browser()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if TMP_DIR.exists():
        shutil.rmtree(TMP_DIR, ignore_errors=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    builders: Dict[str, Callable[[bool], str]] = {}
    builders.update(g1.build_group1())
    builders.update(g2.build_group2())
    builders.update(g3.build_group3())
    builders.update(g4.build_group4())

    expected_ids = set(cat.new_sprite_ids())
    assert set(builders.keys()) == expected_ids, (
        f"Diferencia en sprites: faltan={expected_ids - set(builders.keys())}, "
        f"sobran={set(builders.keys()) - expected_ids}"
    )

    jobs: Dict[str, str] = {}
    only_filter = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        if idx + 1 < len(sys.argv):
            only_filter = {x.strip() for x in sys.argv[idx + 1].split(",") if x.strip()}
    for name, fn in sorted(builders.items()):
        if only_filter is not None and name not in only_filter:
            continue
        jobs[f"{name}_a"] = wrap_512(fn(False))
        jobs[f"{name}_b"] = wrap_512(fn(True))

    print(f"[ABC-ART] Renderizando {len(jobs)} frames ({len(jobs)//2} pares A/B) con {Path(browser).name}...", flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(render_one, browser, k, v) for k, v in jobs.items()]
        for fut in as_completed(futs):
            fut.result()
            done += 1
            if done % 14 == 0 or done == len(jobs):
                print(f"  [PROG] {done}/{len(jobs)}", flush=True)

    shutil.rmtree(TMP_DIR, ignore_errors=True)

    warns = 0
    for name in sorted(builders.keys()):
        ink_pct, diff_pct = measure_pair_128(name)
        flag = ""
        if ink_pct < 15.0 or diff_pct < 3.5:
            flag = " [WARN]"
            warns += 1
        print(f"  {name:12s}: ink_bbox={ink_pct:4.1f}%, diff_AB={diff_pct:4.1f}%{flag}")

    print(f"[OK] {done} frames renderizados en {OUT_DIR} (avisos={warns})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
