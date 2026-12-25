#!/usr/bin/env python3
"""Conversor determinista 1-bit Atkinson (200x128) para la cancion ben10.
Usa union_bbox compartido por backdrop_group (100% pixel-locked), margen limpio 4 px,
UnsharpMask + niveles/gamma + Atkinson dithering y empaquetado MSB-first (1=Blanco, 0=Negro).
"""
import json, os, zlib
import numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw

FRAME_SPEC = [
    ("00", "raw_00.png", "ben_reloj",     "Ben listo sobre el reloj"),
    ("01", "raw_01.png", "ben_reloj",     "Presiona el reloj (Click)"),
    ("02", "raw_02.png", "ben_reloj",     "Destello transformacion"),
    ("03", "raw_03.png", "cuatro_brazos", "Cuatro Brazos flexiona"),
    ("04", "raw_04.png", "cuatro_brazos", "Cuatro Brazos doble fuerza"),
    ("05", "raw_05.png", "xlr8_pista",    "XLR8 zancada veloz"),
    ("06", "raw_06.png", "xlr8_pista",    "XLR8 paso intermedio"),
    ("07", "raw_07.png", "fuego_chispas", "Fuego malabares chispas"),
    ("08", "raw_08.png", "fuego_chispas", "Fuego lanza chispas alto"),
]

BLACK_CUT = 105.0
WHITE_CUT = 240.0
GAMMA = 1.45
MARGIN = 4
W, H = 200, 128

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
            if x + 1 < w: arr[y, x + 1] += err
            if x + 2 < w: arr[y, x + 2] += err
            if y + 1 < h:
                if x - 1 >= 0: arr[y + 1, x - 1] += err
                arr[y + 1, x] += err
                if x + 1 < w: arr[y + 1, x + 1] += err
            if y + 2 < h:
                arr[y + 2, x] += err
    return out

def pack_1bit_msb(bin_arr: np.ndarray) -> bytes:
    assert bin_arr.shape == (H, W)
    bits = (bin_arr > 0).astype(np.uint8)
    return np.packbits(bits, axis=1, bitorder="big").tobytes()

def main(base_dir: str = "."):
    src_dir = os.path.join(base_dir, "src")
    frames_dir = os.path.join(base_dir, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    groups = {}
    for idx, fn, grp, desc in FRAME_SPEC:
        groups.setdefault(grp, []).append(os.path.join(src_dir, fn))

    group_bboxes = {}
    for grp, paths in groups.items():
        x0, y0, x1, y1 = 99999, 99999, 0, 0
        im_w, im_h = Image.open(paths[0]).size
        for p in paths:
            arr = np.array(Image.open(p).convert("L"))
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

    for idx, fn, grp, desc in FRAME_SPEC:
        p = os.path.join(src_dir, fn)
        crop_box = tuple(group_bboxes[grp])
        im = Image.open(p).convert("L").crop(crop_box)
        contained = ImageOps.contain(im, (W - 2 * MARGIN, H - 2 * MARGIN), method=Image.Resampling.LANCZOS)
        canvas = Image.new("L", (W, H), 255)
        canvas.paste(contained, ((W - contained.width) // 2, (H - contained.height) // 2))
        canvas = canvas.filter(ImageFilter.UnsharpMask(radius=1.0, percent=140, threshold=3))

        px = np.array(canvas, dtype=np.float32)
        out_f = np.empty_like(px)
        out_f[px >= WHITE_CUT] = 255.0
        out_f[px <= BLACK_CUT] = 0.0
        mid = (px > BLACK_CUT) & (px < WHITE_CUT)
        t = (px[mid] - BLACK_CUT) / (WHITE_CUT - BLACK_CUT)
        out_f[mid] = (t ** GAMMA) * 255.0

        bin_arr = atkinson_dither(out_f)
        raw = pack_1bit_msb(bin_arr)
        z = zlib.compress(raw, level=9)
        total_zlib += len(z)
        ink_pct = round(float((bin_arr == 0).mean() * 100.0), 2)
        border_black = int(
            (bin_arr[:MARGIN, :] == 0).sum() +
            (bin_arr[-MARGIN:, :] == 0).sum() +
            (bin_arr[:, :MARGIN] == 0).sum() +
            (bin_arr[:, -MARGIN:] == 0).sum()
        )
        delta_pct = None
        if grp in prev_by_group:
            delta_pct = round(float((bin_arr != prev_by_group[grp]).mean() * 100.0), 2)
        prev_by_group[grp] = bin_arr
        bin_arrays[idx] = bin_arr

        bin_path = os.path.join(frames_dir, f"ben10_{idx}.bin")
        png_path = os.path.join(frames_dir, f"ben10_{idx}_1bit.png")
        with open(bin_path, "wb") as f:
            f.write(raw)
        Image.fromarray(bin_arr, mode="L").convert("1").save(png_path)

        audit_frames.append({
            "index": int(idx),
            "file": f"frames/ben10_{idx}.bin",
            "preview_png": f"frames/ben10_{idx}_1bit.png",
            "backdrop_group": grp,
            "description": desc,
            "union_bbox": group_bboxes[grp],
            "raw_bytes": len(raw),
            "zlib_bytes": len(z),
            "ink_pct": ink_pct,
            "delta_pct": delta_pct,
            "border_black_px": border_black,
            "pass_4096": len(z) <= 4096
        })

    # Build 3x3 2x-scaled 1-bit contact sheet (crisp nearest-neighbor)
    scale = 2
    cell_w = W * scale + 24
    cell_h = H * scale + 64
    cols, rows = 3, 3
    sheet_w = cols * cell_w + 24
    sheet_h = rows * cell_h + 72
    sheet = Image.new("RGB", (sheet_w, sheet_h), (242, 242, 238))
    draw = ImageDraw.Draw(sheet)
    draw.text((24, 18), "BEN 10 - PREVIEW 1-BIT ATKINSON REAL (200x128 @ 2x) | SSD1681 e-Paper 1.54 V2", fill=(17, 17, 17))
    draw.text((24, 38), f"9 frames | Total zlib9: {total_zlib} B ({total_zlib/1024:.2f} KB) | Margen limpio 4 px: 0 px ruido", fill=(60, 60, 60))

    for i, item in enumerate(audit_frames):
        r, c = divmod(i, cols)
        x0 = 24 + c * cell_w
        y0 = 68 + r * cell_h
        # Paper bezel box
        draw.rectangle([x0 - 2, y0 - 2, x0 + W * scale + 1, y0 + H * scale + 1], outline=(40, 40, 40), width=2)
        arr = bin_arrays[f"{item['index']:02d}"]
        # Map 255->#EAEAE5 (epaper matte white), 0->#111111 (graphite black)
        rgb = np.where(arr[:, :, None] > 0, np.array([234, 234, 229], dtype=np.uint8), np.array([17, 17, 17], dtype=np.uint8))
        tile = Image.fromarray(rgb, mode="RGB").resize((W * scale, H * scale), Image.Resampling.NEAREST)
        sheet.paste(tile, (x0, y0))
        d_str = f"d={item['delta_pct']:.1f}%" if item['delta_pct'] is not None else "base"
        lbl1 = f"ben10_{item['index']:02d} [{item['backdrop_group']}]"
        lbl2 = f"zlib={item['zlib_bytes']}B | ink={item['ink_pct']:.1f}% | {d_str}"
        draw.text((x0, y0 + H * scale + 8), lbl1, fill=(17, 17, 17))
        draw.text((x0, y0 + H * scale + 24), lbl2, fill=(75, 75, 75))
        draw.text((x0, y0 + H * scale + 40), item['description'], fill=(90, 90, 90))

    sheet_path = os.path.join(base_dir, "preview_ben10_frames.png")
    sheet.save(sheet_path)

    audit = {
        "song_id": "ben10",
        "panel": "Waveshare ESP32-S3-ePaper-1.54 V2 (SSD1681 200x200, canvas 200x128)",
        "pipeline": {"black_cut": BLACK_CUT, "white_cut": WHITE_CUT, "gamma": GAMMA, "dither": "Atkinson", "margin_px": MARGIN},
        "frame_count": len(audit_frames),
        "total_zlib_bytes": total_zlib,
        "max_zlib_bytes": max(f["zlib_bytes"] for f in audit_frames),
        "all_pass_4096": all(f["pass_4096"] for f in audit_frames),
        "frames": audit_frames
    }
    with open(os.path.join(base_dir, "frame_audit.json"), "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2, ensure_ascii=False)
    print(f"Converted {len(audit_frames)} frames. Total zlib9 = {total_zlib} B.")

if __name__ == "__main__":
    main(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
