#!/usr/bin/env python3
"""
Procesa las 4 ilustraciones maestras de "Golpeteo" (raw_00..03.png, 1248x832) y
los 2 apoyos de puercoespin saltando (raw_06_ai.jpg, raw_07_ai.jpg) para construir
un pack de 8 frames 200x128 1-bit Atkinson pixel-locked para SSD1681:

  00: Golpeteo  · punos chocando (maestra raw_00)
  01: Golpeteo  · puno superior levantado preparando el golpe (derivada de raw_00)
  02: Aplauso   · palmas juntas aplaudiendo (maestra raw_01)
  03: Aplauso   · palmas abiertas separadas listas para aplaudir (derivada de raw_01)
  04: Puercoespin · dedos entrelazados + puercoespin en el piso (maestra raw_02)
  05: Puercoespin · dedos vibrando como puas + puercoespin saltando (raw_06_ai + lift)
  06: Afuera/adentro · manos hacia adentro + notas + puercoespin (maestra raw_03)
  07: Afuera/adentro · manos girando + notas bailando + puercoespin saltando (raw_07_ai + lift)

Mantiene la cabeza/rostro/cabello/cuello del nino 100% pixel-locked respecto a
cada maestra para que en e-Paper solo se animen manos, notas y puercoespin.

Uso:
  python tools/build_golpeteo_frames.py
"""

from __future__ import annotations

import json
import sys
import zlib
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
SRC_DIR = ROOT_DIR / "assets" / "song_scenes" / "golpeteo_src"
OUT_DIR = ROOT_DIR / "assets" / "song_scenes" / "golpeteo"
PREVIEW_PATH = TOOLS_DIR / "preview_golpeteo_frames.png"

STAGE_W = 200
STAGE_H = 128
MASTER_W = 1248
MASTER_H = 832


def atkinson_dither(gray_img: Image.Image) -> Image.Image:
    """Tramado Atkinson clasico (error * 1/8 a 6 vecinos) sobre imagen L."""
    arr = np.asarray(gray_img, dtype=np.float32).copy()
    h, w = arr.shape
    for y in range(h):
        row = arr[y]
        for x in range(w):
            old = row[x]
            new = 255.0 if old >= 128.0 else 0.0
            row[x] = new
            err = (old - new) * 0.125
            if err == 0.0:
                continue
            if x + 1 < w:
                row[x + 1] += err
            if x + 2 < w:
                row[x + 2] += err
            if y + 1 < h:
                nxt = arr[y + 1]
                if x - 1 >= 0:
                    nxt[x - 1] += err
                nxt[x] += err
                if x + 1 < w:
                    nxt[x + 1] += err
            if y + 2 < h:
                arr[y + 2, x] += err
    out = np.where(arr >= 128.0, 255, 0).astype(np.uint8)
    return Image.fromarray(out, mode="L")


def pack_1bit(img_bin: Image.Image) -> bytes:
    arr = np.asarray(img_bin, dtype=np.uint8)
    bits = (arr > 127).astype(np.uint8)
    return np.packbits(bits, axis=1, bitorder="big").tobytes()


def convert_to_stage(gray_img: Image.Image) -> Image.Image:
    """Conversor validado del handoff de Golpeteo (200x128, gamma=1.45, Atkinson)."""
    contained = ImageOps.contain(gray_img, (STAGE_W, STAGE_H), method=Image.Resampling.LANCZOS)
    canvas = Image.new("L", (STAGE_W, STAGE_H), 255)
    canvas.paste(contained, ((STAGE_W - contained.width) // 2, (STAGE_H - contained.height) // 2))
    sharp = canvas.filter(ImageFilter.UnsharpMask(radius=1.0, percent=140, threshold=3))
    arr = np.asarray(sharp, dtype=np.float32)

    out = np.empty_like(arr)
    out[arr >= 240.0] = 255.0
    out[arr <= 105.0] = 0.0
    mid = (arr > 105.0) & (arr < 240.0)
    t = (arr[mid] - 105.0) / (240.0 - 105.0)
    out[mid] = (t ** 1.45) * 255.0
    return atkinson_dither(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="L"))


def _overlay_ink(dst: np.ndarray, src: np.ndarray, dx: int = 0, dy: int = 0) -> None:
    """Superpone trazos oscuros (min) desplazados (dx, dy) sobre dst."""
    h, w = dst.shape
    sh, sw = src.shape
    x0_dst = max(0, dx)
    y0_dst = max(0, dy)
    x1_dst = min(w, dx + sw)
    y1_dst = min(h, dy + sh)
    if x1_dst <= x0_dst or y1_dst <= y0_dst:
        return
    sx0 = x0_dst - dx
    sy0 = y0_dst - dy
    sx1 = sx0 + (x1_dst - x0_dst)
    sy1 = sy0 + (y1_dst - y0_dst)
    dst[y0_dst:y1_dst, x0_dst:x1_dst] = np.minimum(
        dst[y0_dst:y1_dst, x0_dst:x1_dst], src[sy0:sy1, sx0:sx1]
    )


def _best_shift(master: np.ndarray, gen: np.ndarray, box: Tuple[int, int, int, int], max_shift: int = 16) -> Tuple[int, int]:
    """Encuentra el pequeno desplazamiento (dx, dy) que mejor alinea gen sobre master."""
    x0, y0, x1, y1 = box
    ref = master[y0:y1, x0:x1].astype(np.float32)
    best = (0, 0)
    best_err = float("inf")
    for dy in range(-max_shift, max_shift + 1, 2):
        for dx in range(-max_shift, max_shift + 1, 2):
            sub = gen[y0 + dy:y1 + dy, x0 + dx:x1 + dx].astype(np.float32)
            err = float(np.mean(np.abs(ref - sub)))
            if err < best_err:
                best_err = err
                best = (dx, dy)
    return best


def _pixel_lock_head(master: np.ndarray, target: np.ndarray, exclude_sides: bool = False) -> np.ndarray:
    """Fija la cabeza/pelo/rostro/cuello identicos a la maestra para evitar parpadeo en e-Paper."""
    out = target.copy()
    if exclude_sides:
        # Excluye las notas musicales a los costados en raw_03
        out[0:425, 438:812] = master[0:425, 438:812]
    else:
        out[0:425, 340:910] = master[0:425, 340:910]
    return out


def _draw_spark_lines(d: ImageDraw.ImageDraw, lines: List[Tuple[Tuple[int, int], Tuple[int, int]]], width: int = 6) -> None:
    for p0, p1 in lines:
        d.line([p0, p1], fill=12, width=width)


def make_golpeteo_01_fist_up(raw0: Image.Image) -> Image.Image:
    """Frame 01 (par de 00): Puno superior claramente levantado preparando el golpe."""
    base = np.asarray(raw0, dtype=np.uint8).copy()

    # 1. Extraer puno superior (cerrado y limpio) y borrar las 3 rayitas de impacto
    fist_box = (540, 528, 662, 616)
    fist_crop = raw0.crop(fist_box)

    # Limpiar zona de puno superior original + rayitas de impacto (x: 660..712, y: 545..608)
    # Conservamos intacta la linea de borde superior del puno inferior (y >= 624)
    base[520:618, 540:662] = 255
    base[540:615, 658:720] = 255

    im = Image.fromarray(base, mode="L")
    # Pegar puno superior elevado ~40 px y ligeramente rotado hacia arriba
    fist_rot = fist_crop.rotate(6, resample=Image.Resampling.BICUBIC, fillcolor=255)
    f_arr = np.asarray(fist_rot, dtype=np.uint8)
    fx, fy = 546, 488
    out = np.asarray(im, dtype=np.uint8).copy()
    _overlay_ink(out, f_arr, fx, fy)

    # Lineas limpias de movimiento vertical hacia abajo (preparando el golpe!)
    im_out = Image.fromarray(out, mode="L")
    do = ImageDraw.Draw(im_out)
    # Lineas de movimiento "arriba -> listo para bajar"
    _draw_spark_lines(do, [
        ((568, 586), (568, 612)),
        ((608, 584), (608, 614)),
        ((646, 586), (646, 612)),
    ], width=5)
    # Pequenas rayitas arriba del puno indicando que subio
    _draw_spark_lines(do, [
        ((566, 464), (576, 478)),
        ((608, 452), (608, 472)),
        ((650, 464), (640, 478)),
    ], width=5)
    return im_out


def make_golpeteo_03_hands_open(raw1: Image.Image) -> Image.Image:
    """Frame 03 (par de 01): Palmas claramente separadas hacia los lados listas para aplaudir."""
    base = np.asarray(raw1, dtype=np.uint8).copy()

    # Recortar mano izquierda y derecha limpiamente desde las munecas
    left_hand = raw1.crop((520, 502, 620, 668))
    right_hand = raw1.crop((622, 502, 728, 668))

    # Limpiar zona central de ambas manos + rayitas de sonido de aplauso
    base[490:670, 502:748] = 255

    # Desplazar izquierda hacia afuera (-52 px, rot +12°) y derecha (+52 px, rot -12°)
    lh = np.asarray(left_hand.rotate(13, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=255), dtype=np.uint8)
    rh = np.asarray(right_hand.rotate(-13, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=255), dtype=np.uint8)

    _overlay_ink(base, lh, 462, 488)
    _overlay_ink(base, rh, 668, 488)

    im = Image.fromarray(base, mode="L")
    d = ImageDraw.Draw(im)
    # Lineas limpias en el centro invitando a juntar las palmas ("¡PLAS!")
    _draw_spark_lines(d, [
        ((594, 558), (610, 558)),
        ((638, 558), (654, 558)),
        ((602, 588), (614, 582)),
        ((646, 588), (634, 582)),
    ], width=5)
    return im


def _lift_hedgehog_and_add_jump(
    master_arr: np.ndarray,
    ai_arr: np.ndarray,
    exclude_sides: bool,
    lift_px: int = 70,
) -> np.ndarray:
    """Fija al nino desde la maestra y eleva el puercoespin saltando con arcos bien claros."""
    out = _pixel_lock_head(master_arr, ai_arr, exclude_sides=exclude_sides)

    # Extraer el puercoespin saltando desde ai_arr (zona inferior derecha)
    hx0, hy0, hx1, hy1 = 895, 595, 1175, 818
    hog = Image.fromarray(ai_arr[hy0:hy1, hx0:hx1], mode="L")
    hog_rot = np.asarray(hog.rotate(6, resample=Image.Resampling.BICUBIC, fillcolor=255), dtype=np.uint8)

    # Limpiar zona inferior derecha original
    out[580:830, 885:1185] = 255
    _overlay_ink(out, hog_rot, hx0 + 4, hy0 - lift_px)

    im = Image.fromarray(out, mode="L")
    d = ImageDraw.Draw(im)
    # Rayitas y arcos de salto bien separados debajo de las patitas (cero "mesa" pegada!)
    base_y = hy1 - lift_px + 20
    _draw_spark_lines(d, [
        ((964, base_y), (956, base_y + 24)),
        ((1026, base_y + 4), (1026, base_y + 30)),
        ((1088, base_y), (1096, base_y + 24)),
    ], width=6)
    return np.asarray(im, dtype=np.uint8)


def make_golpeteo_05_porcupine_jump(raw2: Image.Image, raw6_ai: Image.Image) -> Image.Image:
    """Frame 05 (par de 02): Dedos vibrando como puas + puercoespin saltando alto."""
    m = np.asarray(raw2, dtype=np.uint8)
    g = np.asarray(raw6_ai.resize((MASTER_W, MASTER_H), Image.Resampling.LANCZOS), dtype=np.uint8)
    dx, dy = _best_shift(m, g, (390, 60, 860, 410), max_shift=12)
    if dx != 0 or dy != 0:
        shifted = np.full_like(g, 255)
        _overlay_ink(shifted, g, -dx, -dy)
        g = shifted

    out = _lift_hedgehog_and_add_jump(m, g, exclude_sides=False, lift_px=78)
    # Agregar puas/chispas de movimiento alrededor de los dedos entrelazados para lectura inmediata
    im = Image.fromarray(out, mode="L")
    d = ImageDraw.Draw(im)
    _draw_spark_lines(d, [
        ((558, 514), (534, 488)),
        ((592, 498), (582, 464)),
        ((628, 492), (628, 456)),
        ((664, 498), (674, 464)),
        ((696, 514), (722, 488)),
        ((544, 548), (512, 536)),
        ((710, 548), (742, 536)),
    ], width=6)
    return im


def _draw_note_hi(d: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0) -> None:
    r = int(14 * scale)
    d.ellipse([cx - r, cy - int(r * 0.78), cx + r, cy + int(r * 0.78)], fill=12)
    sx = cx + int(r * 0.72)
    sy_top = cy - int(56 * scale)
    d.line([(sx, cy), (sx, sy_top)], fill=12, width=max(5, int(7 * scale)))
    d.polygon([
        (sx, sy_top),
        (sx + int(32 * scale), sy_top + int(12 * scale)),
        (sx + int(28 * scale), sy_top + int(26 * scale)),
        (sx, sy_top + int(16 * scale)),
    ], fill=12)


def make_golpeteo_07_in_out_dance(raw3: Image.Image, raw7_ai: Image.Image) -> Image.Image:
    """Frame 07 (par de 03): Notas bailando + manos animadas afuera + puercoespin saltando."""
    m = np.asarray(raw3, dtype=np.uint8)
    g = np.asarray(raw7_ai.resize((MASTER_W, MASTER_H), Image.Resampling.LANCZOS), dtype=np.uint8)
    dx, dy = _best_shift(m, g, (440, 60, 810, 410), max_shift=12)
    if dx != 0 or dy != 0:
        shifted = np.full_like(g, 255)
        _overlay_ink(shifted, g, -dx, -dy)
        g = shifted

    out = _lift_hedgehog_and_add_jump(m, g, exclude_sides=True, lift_px=76).copy()

    # Mover las 3 notas musicales enteras (cajas amplias sin cortar ningun palo)
    notes_specs = [
        ((336, 128, 444, 248), (-34, -36), 14),
        ((758, 50, 862, 182), (24, -18), -12),
        ((822, 186, 942, 286), (34, 42), 16),
    ]
    crops = []
    for box, delta, rot in notes_specs:
        c = Image.fromarray(m[box[1]:box[3], box[0]:box[2]], mode="L")
        crops.append((box, delta, np.asarray(c.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=255), dtype=np.uint8)))
        out[box[1]:box[3], box[0]:box[2]] = 255
    for (x0, y0, _, _), (ndx, ndy), carr in crops:
        _overlay_ink(out, carr, x0 + ndx, y0 + ndy)

    # Elevar suavemente el bloque de manos entrelazadas y resaltar las flechas hacia afuera
    im = Image.fromarray(out, mode="L")
    d = ImageDraw.Draw(im)
    # Pequeno movimiento extra en flechas exteriores ("afuera y adentro!")
    _draw_spark_lines(d, [
        ((312, 578), (288, 568)),
        ((308, 608), (282, 608)),
        ((910, 564), (936, 550)),
        ((916, 594), (944, 592)),
    ], width=6)
    _draw_note_hi(d, 266, 266, scale=0.85)
    # Estrellita de ritmo cerca del puercoespin saltando
    cx, cy, sr = 1098, 488, 20
    d.polygon([
        (cx, cy - sr), (cx + 6, cy - 6), (cx + sr, cy), (cx + 6, cy + 6),
        (cx, cy + sr), (cx - 6, cy + 6), (cx - sr, cy), (cx - 6, cy - 6),
    ], fill=12)
    return im


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raws = [Image.open(SRC_DIR / f"raw_{i:02d}.png").convert("L") for i in range(4)]
    raw6_ai = Image.open(SRC_DIR / "raw_06_ai.jpg").convert("L")
    raw7_ai = Image.open(SRC_DIR / "raw_07_ai.jpg").convert("L")

    im01 = make_golpeteo_01_fist_up(raws[0])
    im03 = make_golpeteo_03_hands_open(raws[1])
    im05 = make_golpeteo_05_porcupine_jump(raws[2], raw6_ai)
    im07 = make_golpeteo_07_in_out_dance(raws[3], raw7_ai)

    specs = [
        ("golpeteo_00", "Golpeteo · punos chocan", raws[0]),
        ("golpeteo_01", "Golpeteo · puno arriba", im01),
        ("golpeteo_02", "Aplauso · palmas juntas", raws[1]),
        ("golpeteo_03", "Aplauso · palmas abiertas", im03),
        ("golpeteo_04", "Puercoespin · quieto", raws[2]),
        ("golpeteo_05", "Puercoespin · salta!", im05),
        ("golpeteo_06", "Afuera/adentro · base", raws[3]),
        ("golpeteo_07", "Afuera/adentro · baila!", im07),
    ]

    for old in OUT_DIR.glob("golpeteo_*.bin"):
        old.unlink()
    for old in OUT_DIR.glob("golpeteo_*_1bit.png"):
        old.unlink()

    audit = []
    preview_items: List[Tuple[str, str, Image.Image, float, int]] = []
    for idx, (fid, label, src_im) in enumerate(specs):
        bin_img = convert_to_stage(src_im)
        raw_bin = pack_1bit(bin_img)
        assert len(raw_bin) == 3200
        z_len = len(zlib.compress(raw_bin, level=9))
        assert z_len <= 4096, f"{fid} zlib {z_len} > 4096"
        arr = np.asarray(bin_img, dtype=np.uint8)
        ink_pct = 100.0 * float((arr == 0).mean())

        (OUT_DIR / f"{fid}.bin").write_bytes(raw_bin)
        bin_img.save(OUT_DIR / f"{fid}_1bit.png")
        audit.append({
            "idx": idx,
            "id": fid,
            "label": label,
            "width": STAGE_W,
            "height": STAGE_H,
            "raw_bytes": len(raw_bin),
            "zlib_bytes": z_len,
            "ink_pct": round(ink_pct, 2),
        })
        preview_items.append((fid, label, bin_img, ink_pct, z_len))
        print(f"  [{idx:02d}] {fid} ({label}) -> tinta={ink_pct:4.1f}% z={z_len:4d} B")

    (OUT_DIR / "frame_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")

    # Hoja de preview 4x2 a escala 2x para inspeccion nitida
    scale = 2
    cols, rows = 4, 2
    cw, ch = STAGE_W * scale, STAGE_H * scale
    pad = 12
    lbl_h = 22
    sheet = Image.new("RGB", (cols * (cw + pad) + pad, rows * (ch + lbl_h + pad) + pad), (235, 235, 235))
    sd = ImageDraw.Draw(sheet)
    for idx, (fid, label, bim, ink, zlen) in enumerate(preview_items):
        r, c = divmod(idx, cols)
        x = pad + c * (cw + pad)
        y = pad + r * (ch + lbl_h + pad)
        sd.text((x + 2, y + 3), f"#{idx:02d} {label} ({ink:.1f}% / {zlen}B)", fill=(20, 20, 20))
        big = bim.resize((cw, ch), Image.Resampling.NEAREST).convert("RGB")
        sheet.paste(big, (x, y + lbl_h))
        sd.rectangle([x - 1, y + lbl_h - 1, x + cw, y + lbl_h + ch], outline=(70, 70, 70))
    sheet.save(PREVIEW_PATH)
    print(f"[OK] Preview guardado en {PREVIEW_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
