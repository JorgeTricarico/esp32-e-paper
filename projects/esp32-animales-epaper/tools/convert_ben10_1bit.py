#!/usr/bin/env python3
"""Conversor determinista 1-bit Atkinson (200x128) para la cancion ben10 (19 frames, 8 aliens).
Usa union_bbox compartido por backdrop_group (100% pixel-locked), margen limpio 4 px,
UnsharpMask + niveles/gamma + Atkinson dithering y empaquetado MSB-first (1=Blanco, 0=Negro).

Lee desde assets/song_scenes/ben10_src/ y escribe en:
  - assets/song_scenes/ben10/ben10_00..18.bin
  - assets/song_scenes/ben10/ben10_00..18_1bit.png
  - assets/song_scenes/ben10/frame_audit.json
  - tools/preview_ben10_frames.png
"""
from __future__ import annotations

import json
import os
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
SRC_DIR = ROOT_DIR / "assets" / "song_scenes" / "ben10_src"
OUT_DIR = ROOT_DIR / "assets" / "song_scenes" / "ben10"
PREVIEW_PATH = TOOLS_DIR / "preview_ben10_frames.png"

FRAME_SPEC = [
    ("00", "raw_00", "ben_reloj",        "Ben listo sobre el reloj"),
    ("01", "raw_01", "ben_reloj",        "Presiona el reloj (Click)"),
    ("02", "raw_02", "ben_reloj",        "Destello transformacion"),
    ("03", "raw_03", "cuatro_brazos",    "Cuatro Brazos flexiona"),
    ("04", "raw_04", "cuatro_brazos",    "Cuatro Brazos doble fuerza"),
    ("05", "raw_05", "xlr8_pista",       "XLR8 zancada veloz"),
    ("06", "raw_06", "xlr8_pista",       "XLR8 paso intermedio"),
    ("07", "raw_07", "fuego_chispas",    "Fuego malabares chispas"),
    ("08", "raw_08", "fuego_chispas",    "Fuego lanza chispas alto"),
    ("09", "raw_09", "diamante_cristal", "Diamante guardia firme"),
    ("10", "raw_10", "diamante_cristal", "Diamante lanza cristales"),
    ("11", "raw_11", "ultrat_circuito",  "Ultra-T saluda feliz"),
    ("12", "raw_12", "ultrat_circuito",  "Ultra-T rayo de energia"),
    ("13", "raw_13", "insectoide_vuelo", "Insectoide alas arriba"),
    ("14", "raw_14", "insectoide_vuelo", "Insectoide alas abajo"),
    ("15", "raw_15", "bestia_salto",     "Bestia listo para saltar"),
    ("16", "raw_16", "bestia_salto",     "Bestia salto alegre"),
    ("17", "raw_17", "materia_gris",     "Materia Gris pensando"),
    ("18", "raw_18", "materia_gris",     "Materia Gris idea brillante"),
    ("19", "raw_21", "acuatico_mar",     "Acuatico nadando feliz"),
    ("20", "raw_22", "acuatico_mar",     "Acuatico cola y burbujas"),
    ("21", "raw_19", "cannonbolt_bola",  "Rayo de Canon de pie"),
]

# Overrides opcionales de niveles por backdrop_group (si un grupo requiere ajuste fino)
GROUP_TUNING = {}

BLACK_CUT = 105.0
WHITE_CUT = 240.0
GAMMA = 1.45
MARGIN = 4
W, H = 200, 128


def find_raw(stem: str) -> Path:
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = SRC_DIR / f"{stem}{ext}"
        if p.exists():
            return p
    raise FileNotFoundError(f"No se encontro {stem}.* en {SRC_DIR}")


def atkinson_dither(gray_f32: np.ndarray) -> np.ndarray:
    arr = gray_f32.copy()
    h, w = arr.shape
    out = np.empty((h, w), dtype=np.uint8)
    for y in range(h):
        for x in range(w):
            old = arr[y, x]
            new = 255.0 if old >= 128.0 else 0.0
            out[y, x] = 255 if new > 0 else 0
            err = (old - new) / 8.0
            if x + 1 < w:
                arr[y, x + 1] += err
            if x + 2 < w:
                arr[y, x + 2] += err
            if y + 1 < h:
                if x - 1 >= 0:
                    arr[y + 1, x - 1] += err
                arr[y + 1, x] += err
                if x + 1 < w:
                    arr[y + 1, x + 1] += err
            if y + 2 < h:
                arr[y + 2, x] += err
    return out


def pack_1bit_msb(bin_arr: np.ndarray) -> bytes:
    assert bin_arr.shape == (H, W)
    bits = (bin_arr > 0).astype(np.uint8)
    return np.packbits(bits, axis=1, bitorder="big").tobytes()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("ben10_*.bin"):
        old.unlink()
    for old in OUT_DIR.glob("ben10_*_1bit.png"):
        old.unlink()

    groups: dict[str, list[Path]] = {}
    resolved_paths: dict[str, Path] = {}
    for idx, stem, grp, _ in FRAME_SPEC:
        p = find_raw(stem)
        resolved_paths[idx] = p
        groups.setdefault(grp, []).append(p)

    group_bboxes: dict[str, list[int]] = {}
    for grp, paths in groups.items():
        with Image.open(paths[0]) as im0:
            im_w, im_h = im0.size
        x0, y0, x1, y1 = im_w, im_h, 0, 0
        for p in paths:
            with Image.open(p) as im:
                if im.size != (im_w, im_h):
                    im = im.resize((im_w, im_h), Image.Resampling.LANCZOS)
                arr = np.array(im.convert("L"))
            ys, xs = np.where(arr < 235)
            x0 = min(x0, int(xs.min()))
            y0 = min(y0, int(ys.min()))
            x1 = max(x1, int(xs.max()) + 1)
            y1 = max(y1, int(ys.max()) + 1)
        pad = 16
        group_bboxes[grp] = [max(0, x0 - pad), max(0, y0 - pad), min(im_w, x1 + pad), min(im_h, y1 + pad)]

    audit_frames = []
    bin_arrays = {}
    prev_by_group = {}
    total_zlib = 0
    bad = []

    for idx, stem, grp, desc in FRAME_SPEC:
        p = resolved_paths[idx]
        crop_box = tuple(group_bboxes[grp])
        with Image.open(p) as raw_im:
            im_g = raw_im.convert("L")
            # Igualar dimensiones a la referencia del grupo
            with Image.open(groups[grp][0]) as ref_im:
                if im_g.size != ref_im.size:
                    im_g = im_g.resize(ref_im.size, Image.Resampling.LANCZOS)
        im = im_g.crop(crop_box)
        contained = ImageOps.contain(im, (W - 2 * MARGIN, H - 2 * MARGIN), method=Image.Resampling.LANCZOS)
        canvas = Image.new("L", (W, H), 255)
        canvas.paste(contained, ((W - contained.width) // 2, (H - contained.height) // 2))
        canvas = canvas.filter(ImageFilter.UnsharpMask(radius=1.0, percent=140, threshold=3))

        b_cut, w_cut, gam = GROUP_TUNING.get(grp, (BLACK_CUT, WHITE_CUT, GAMMA))
        px = np.array(canvas, dtype=np.float32)
        out_f = np.empty_like(px)
        out_f[px >= w_cut] = 255.0
        out_f[px <= b_cut] = 0.0
        mid = (px > b_cut) & (px < w_cut)
        t = (px[mid] - b_cut) / (w_cut - b_cut)
        out_f[mid] = (t ** gam) * 255.0

        bin_arr = atkinson_dither(out_f)
        raw = pack_1bit_msb(bin_arr)
        z = zlib.compress(raw, level=9)
        total_zlib += len(z)
        ink_pct = round(float((bin_arr == 0).mean() * 100.0), 2)
        border_black = int(
            (bin_arr[:MARGIN, :] == 0).sum()
            + (bin_arr[-MARGIN:, :] == 0).sum()
            + (bin_arr[:, :MARGIN] == 0).sum()
            + (bin_arr[:, -MARGIN:] == 0).sum()
        )
        delta_pct = None
        if grp in prev_by_group:
            delta_pct = round(float((bin_arr != prev_by_group[grp]).mean() * 100.0), 2)
        prev_by_group[grp] = bin_arr
        bin_arrays[idx] = bin_arr

        bin_name = f"ben10_{idx}.bin"
        png_name = f"ben10_{idx}_1bit.png"
        (OUT_DIR / bin_name).write_bytes(raw)
        Image.fromarray(bin_arr, mode="L").convert("1").save(OUT_DIR / png_name)

        ok = (len(z) <= 4096) and (6.0 <= ink_pct <= 24.0) and (border_black == 0)
        if not ok:
            bad.append((idx, grp, len(z), ink_pct, border_black))
        d_str = f"d={delta_pct:4.1f}%" if delta_pct is not None else "base  "
        print(f"  [{'OK' if ok else 'WARN'}] {bin_name} [{grp:16s}] ink={ink_pct:4.1f}% z={len(z):4d}B {d_str} bdr={border_black} | {desc}")

        audit_frames.append({
            "index": int(idx),
            "file": bin_name,
            "preview_png": png_name,
            "backdrop_group": grp,
            "description": desc,
            "union_bbox": group_bboxes[grp],
            "raw_bytes": len(raw),
            "zlib_bytes": len(z),
            "ink_pct": ink_pct,
            "delta_pct": delta_pct,
            "border_black_px": border_black,
            "pass_4096": len(z) <= 4096,
        })

    # Contact sheet 5x5 @ 2x
    scale = 2
    cols, rows = 5, 5
    cell_w = W * scale + 20
    cell_h = H * scale + 60
    sheet_w = cols * cell_w + 20
    sheet_h = rows * cell_h + 70
    sheet = Image.new("RGB", (sheet_w, sheet_h), (242, 242, 238))
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), "BEN 10 (EXTENDED / 10 ALIENS CLASICOS) - PREVIEW 1-BIT ATKINSON REAL (200x128 @ 2x) | SSD1681", fill=(17, 17, 17))
    draw.text((20, 34), f"{len(audit_frames)} frames | Total zlib9: {total_zlib} B ({total_zlib/1024:.2f} KB) | Margen limpio 4 px", fill=(60, 60, 60))

    for i, item in enumerate(audit_frames):
        r, c = divmod(i, cols)
        x0 = 20 + c * cell_w
        y0 = 64 + r * cell_h
        draw.rectangle([x0 - 2, y0 - 2, x0 + W * scale + 1, y0 + H * scale + 1], outline=(40, 40, 40), width=2)
        arr = bin_arrays[f"{item['index']:02d}"]
        rgb = np.where(arr[:, :, None] > 0, np.array([234, 234, 229], dtype=np.uint8), np.array([17, 17, 17], dtype=np.uint8))
        tile = Image.fromarray(rgb, mode="RGB").resize((W * scale, H * scale), Image.Resampling.NEAREST)
        sheet.paste(tile, (x0, y0))
        d_str = f"d={item['delta_pct']:.1f}%" if item["delta_pct"] is not None else "base"
        draw.text((x0, y0 + H * scale + 6), f"ben10_{item['index']:02d} [{item['backdrop_group']}]", fill=(17, 17, 17))
        draw.text((x0, y0 + H * scale + 22), f"z={item['zlib_bytes']}B | ink={item['ink_pct']:.1f}% | {d_str} | bdr={item['border_black_px']}", fill=(75, 75, 75))
        draw.text((x0, y0 + H * scale + 38), item["description"], fill=(90, 90, 90))

    sheet.save(PREVIEW_PATH)

    audit = {
        "song_id": "ben10",
        "panel": "Waveshare ESP32-S3-ePaper-1.54 V2 (SSD1681 200x200, canvas 200x128)",
        "pipeline": {"black_cut": BLACK_CUT, "white_cut": WHITE_CUT, "gamma": GAMMA, "dither": "Atkinson", "margin_px": MARGIN},
        "frame_count": len(audit_frames),
        "total_zlib_bytes": total_zlib,
        "max_zlib_bytes": max(f["zlib_bytes"] for f in audit_frames),
        "all_pass_4096": all(f["pass_4096"] for f in audit_frames),
        "frames": audit_frames,
    }
    (OUT_DIR / "frame_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Converted {len(audit_frames)} frames. Total zlib9 = {total_zlib} B ({total_zlib/1024:.2f} KB). Preview: {PREVIEW_PATH}")
    if bad:
        print(f"[WARN] Frames fuera de umbral: {bad}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
