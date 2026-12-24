#!/usr/bin/env python3
"""
Procesa las 8 ilustraciones maestras de Gemini de "La Brujita Tapita"
(assets/song_scenes/tapita_src/raw_00.jpg .. raw_07.jpg) y genera el pack de
12 frames 200x128 1-bit Atkinson optimizados para e-Paper SSD1681:

  00: Casa-tapon + Tapita saluda con brazos abiertos (raw_00)
  01: Casa-tapon + Tapita senala la pared + pajarito cantando (raw_01)
  02: Escobita y escobillon barriendo polvo y hojitas (raw_02)
  03: Escobillon parado + escobita levitando con chispas (raw_03)
  04: Caldero magico + varita + ranita saltando + gatito (raw_04)
  05: Caldero magico + risa + humo y mariposas + gatito saltando (raw_05)
  06: Corcho en el mar + remando con escoba + pez saltando (raw_06)
  07: Corcho en el mar + saludando + gatito cantando (raw_07)
  08: Destello magico intermedio del caldero (varita + chispas/estrellas + gatito saltando)
  09: Corcho hundiendose en las olas con salpicaduras ("El corcho se hundio")
  10: Tapita medio fantasma (desvaneciendose 55% sobre casa-tapon intacta)
  11: Tapita desaparecida (casa-tapon intacta + estrellitas donde estaba Tapita,
      pensado para aprovechar el ghosting fisico real del e-Paper en "uno, dos y tres")

Uso:
  python tools/build_tapita_frames.py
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
SRC_DIR = ROOT_DIR / "assets" / "song_scenes" / "tapita_src"
OUT_DIR = ROOT_DIR / "assets" / "song_scenes" / "tapita"
PREVIEW_PATH = TOOLS_DIR / "preview_tapita_frames.png"

STAGE_W = 200
STAGE_H = 128

# Recortes exactos con proporcion 200:128 = 1.5625 sobre 2496x1664
# Escenas del tapon (00..05): mismo encuadre fijo para que el tapon y la luna no se muevan ni 1 px
HOUSE_CROP = (56, 76, 2446, 1606)  # 2390 x 1530 (ratio 1.5621)
# Escenas del mar (06..07): mismo encuadre fijo para el bote-corcho y la luna
SEA_CROP = (96, 128, 2406, 1606)   # 2310 x 1478 (ratio 1.5629)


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
    w, h = img_bin.size
    assert w == STAGE_W and h == STAGE_H
    px = img_bin.load()
    row_bytes = w // 8
    out = bytearray(row_bytes * h)
    for y in range(h):
        for x in range(w):
            if px[x, y] > 127:
                out[y * row_bytes + (x >> 3)] |= (0x80 >> (x & 7))
    return bytes(out)


def to_stage_gray(
    img_gray: Image.Image,
    crop_box: Tuple[int, int, int, int],
    white_min: int = 242,
    black_pt: int = 92,
    gamma: float = 1.25,
) -> Image.Image:
    """Recorta, escala a 200x128 con realce de trazos y normaliza niveles para 1-bit nitido."""
    cropped = img_gray.crop(crop_box)
    fitted = cropped.resize((STAGE_W, STAGE_H), Image.Resampling.LANCZOS)
    fitted = fitted.filter(ImageFilter.UnsharpMask(radius=1.0, percent=150, threshold=3))

    arr = np.asarray(fitted, dtype=np.float32)
    w_pt = float(white_min)
    b_pt = float(black_pt)
    norm = np.clip((arr - b_pt) / max(1.0, w_pt - b_pt), 0.0, 1.0)
    norm = np.power(norm, gamma)
    out = np.clip(norm * 255.0, 0.0, 255.0)
    out = np.where(arr >= w_pt, 255.0, out)
    out = np.where(arr <= b_pt, 0.0, out).astype(np.uint8)
    return Image.fromarray(out, mode="L")


def draw_sparkle_hi(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, lw: int = 7) -> None:
    """Estrellita de 4 puntas estilo tinta a mano en alta resolucion (2496x1664)."""
    # Cruz principal con relleno tipo diamante para que quede nitida al reducir a 200x128
    pts = [
        (cx, cy - r),
        (cx + max(4, r // 4), cy - max(4, r // 4)),
        (cx + r, cy),
        (cx + max(4, r // 4), cy + max(4, r // 4)),
        (cx, cy + r),
        (cx - max(4, r // 4), cy + max(4, r // 4)),
        (cx - r, cy),
        (cx - max(4, r // 4), cy - max(4, r // 4)),
    ]
    d.polygon(pts, fill=18, outline=0)


def draw_ring_hi(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, lw: int = 8) -> None:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255, outline=15, width=lw)


def make_magic_burst_frame(raw04: Image.Image, raw05: Image.Image) -> Image.Image:
    """
    Frame 08: Climax magico intermedio entre raw_04 (varita+rana) y raw_05 (humo+gatito saltando).
    Combina el cuerpo con varita en alto de raw_04, el gatito saltando de raw_05,
    y agrega destellos/estrellas/burbujas en fase alta para estela magica en GHOST_FAST.
    """
    a4 = np.asarray(raw04, dtype=np.float32)
    a5 = np.asarray(raw05, dtype=np.float32)
    out = a4.copy()

    # Tomar la zona derecha inferior del gatito saltando de raw_05 (x >= 1980, y >= 980)
    out[980:1570, 1980:2450] = a5[980:1570, 1980:2450]
    # Mezclar suavemente el humo/mariposas de raw_05 sobre el caldero (conservar lo mas oscuro)
    smoke_region = np.minimum(a4[600:1220, 1740:2150], a5[600:1220, 1740:2150] * 0.6 + 255.0 * 0.4)
    out[600:1220, 1740:2150] = smoke_region

    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="L")
    d = ImageDraw.Draw(im)
    # Estrellas magicas y chispas rodeando la punta de la varita y subiendo del caldero
    for cx, cy, r in [
        (1780, 480, 42),
        (1960, 560, 34),
        (1700, 620, 30),
        (1890, 740, 36),
        (2060, 790, 28),
        (1640, 470, 24),
        (2020, 650, 26),
    ]:
        draw_sparkle_hi(d, cx, cy, r)
    for cx, cy, r in [
        (1830, 640, 24),
        (1950, 880, 22),
        (1770, 860, 18),
    ]:
        draw_ring_hi(d, cx, cy, r, lw=8)
    return im


def make_sinking_cork_frame(raw06: Image.Image) -> Image.Image:
    """
    Frame 09: "El corcho se hundio!" — parte de raw_06, desplaza el corcho + Tapita + gatito
    hacia abajo en el agua (~130 px en alta res -> ~10 px en 200x128) manteniendo la luna fija,
    recorta la base sumergida bajo las olas y suma salpicaduras de agua subiendo.
    """
    w, h = raw06.size
    a6 = np.asarray(raw06, dtype=np.uint8)
    out = np.full_like(a6, 255)

    # 1. Mantener cielo superior + luna fija (derecha arriba)
    out[0:620, 1750:w] = a6[0:620, 1750:w]

    # 2. Copiar el bloque central (Tapita + notas + corcho + gatito) desplazado 125 px hacia abajo
    #    y ligeramente inclinado 3 grados para efecto de chapuzon/balanceo
    shift_y = 125
    boat_layer = Image.new("L", (w, h), 255)
    # Pegar todo excepto la luna y el borde inferior del mar
    tmp = a6.copy()
    tmp[0:620, 1750:w] = 255   # quitar luna para no duplicarla
    tmp[1020:1420, 1840:w] = 255  # quitar pez derecho para que no se corte con la ola
    tmp[1310:h, :] = 255       # quitar olas de abajo para que el corcho "se meta" en el agua
    boat_im = Image.fromarray(tmp, mode="L")
    boat_rot = boat_im.rotate(-3.2, resample=Image.Resampling.BICUBIC, center=(1200, 1050), fillcolor=255)
    boat_layer.paste(boat_rot, (0, shift_y))
    boat_arr = np.asarray(boat_layer, dtype=np.uint8)

    # Combinar luna + barco sumergido (quedarse con trazos oscuros)
    out = np.minimum(out, boat_arr)

    # 3. Tapar la parte inferior sumergida del corcho con olas vivas de la franja marina de raw_06
    #    desplazadas levemente para animar el agua
    water_band = a6[1260:1580, :]
    water_shifted = np.roll(water_band, 45, axis=1)
    # Transicion limpia en y=1260..1310 para tapar el fondo del corcho bajo el agua
    out[1290:1580, :] = water_shifted[30:320, :]
    out[1260:1290, :] = np.minimum(out[1260:1290, :], water_shifted[0:30, :])

    im = Image.fromarray(out, mode="L")
    d = ImageDraw.Draw(im)
    # Salpicaduras de agua (gotas y arcos de espuma a ambos lados del corcho)
    splashes = [
        (560, 1180, 18), (610, 1110, 14), (500, 1230, 15),
        (1790, 1130, 18), (1860, 1070, 15), (1910, 1170, 16),
        (720, 1040, 12), (1710, 1030, 13),
    ]
    for cx, cy, r in splashes:
        d.ellipse([cx - r, cy - r * 1.3, cx + r, cy + r * 1.3], fill=255, outline=12, width=8)
    # Lineas curvas de ola frontal tapando el borde del corcho
    for y0, x0, x1 in [(1295, 580, 1020), (1320, 1120, 1780), (1345, 760, 1380)]:
        d.arc([x0, y0 - 25, x1, y0 + 45], start=190, end=350, fill=10, width=10)
    return im


def make_ghost_fade_frames(raw00: Image.Image) -> Tuple[Image.Image, Image.Image]:
    """
    Frames 10 y 11 ("Quiso desaparecer mirandose al espejo: uno, dos y tres"):
      - Frame 10: casa-tapon + luna 100% intactos; Tapita aclarada al ~55% (semi-transparente) + chispas.
      - Frame 11: casa-tapon + luna 100% intactos; Tapita desaparecida (blanco + 5 estrellitas
        donde estaba). En e-Paper con GHOST_FAST, el fantasma fisico deja flotando su silueta real.
    """
    a0 = np.asarray(raw00, dtype=np.float32)
    h, w = a0.shape

    # Mascara de Tapita (x >= 1095, evitando la luna en x >= 1800, y <= 600 y el suelo inferior y >= 1520)
    ys, xs = np.mgrid[0:h, 0:w]
    witch_mask = (xs >= 1095) & (xs <= 1940) & (ys >= 210) & (ys <= 1525)
    # Excluir esquina superior derecha donde estan las estrellitas de la luna
    moon_excl = (xs >= 1815) & (ys <= 560)
    witch_mask = witch_mask & (~moon_excl)

    # Frame 10: Tapita semi-transparente (empuja hacia blanco, suaviza rellenos, conserva contorno fantasma)
    a10 = a0.copy()
    # Aclarar fuerte la zona de Tapita para que Atkinson la dibuje rala/fantasmal
    faded = 255.0 - (255.0 - a0) * 0.42
    a10 = np.where(witch_mask, faded, a0)
    im10 = Image.fromarray(np.clip(a10, 0, 255).astype(np.uint8), mode="L")
    d10 = ImageDraw.Draw(im10)
    for cx, cy, r in [(1210, 560, 28), (1790, 660, 32), (1180, 1140, 24), (1830, 1080, 26)]:
        draw_sparkle_hi(d10, cx, cy, r)

    # Frame 11: Tapita desaparecida (blanco limpio en su silueta + 5 estrellitas flotando + linea de piso suave)
    a11 = a0.copy()
    a11 = np.where(witch_mask, 255.0, a0)
    im11 = Image.fromarray(np.clip(a11, 0, 255).astype(np.uint8), mode="L")
    d11 = ImageDraw.Draw(im11)
    # Continuar sutilmente la linea de piso/pasto donde estaban los zapatitos
    d11.line([(1140, 1465), (1440, 1475)], fill=85, width=6)
    d11.line([(1540, 1475), (1820, 1460)], fill=85, width=6)
    # 5 estrellitas magicas donde desaparecio Tapita (poof!)
    for cx, cy, r in [
        (1470, 520, 44),
        (1270, 760, 34),
        (1690, 790, 36),
        (1450, 990, 40),
        (1340, 1210, 28),
        (1640, 1190, 30),
    ]:
        draw_sparkle_hi(d11, cx, cy, r)
    # Circulitos de polvo magico flotando
    for cx, cy, r in [(1360, 640, 16), (1590, 650, 14), (1520, 860, 18), (1490, 1140, 14)]:
        draw_ring_hi(d11, cx, cy, r, lw=7)

    return im10, im11


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raws: List[Image.Image] = []
    for i in range(8):
        p = SRC_DIR / f"raw_{i:02d}.jpg"
        if not p.exists():
            print(f"[ERR] Falta {p}")
            return 1
        raws.append(Image.open(p).convert("L"))

    # Armar las 12 escenas maestras (con su recorte y parametros optimos)
    im08 = make_magic_burst_frame(raws[4], raws[5])
    im09 = make_sinking_cork_frame(raws[6])
    im10, im11 = make_ghost_fade_frames(raws[0])

    specs = [
        ("tapita_00", "Casa tapon · saluda", raws[0], HOUSE_CROP, 242, 92, 1.25),
        ("tapita_01", "Casa tapon · senala + pajaro", raws[1], HOUSE_CROP, 242, 92, 1.25),
        ("tapita_02", "Escobas · barriendo", raws[2], HOUSE_CROP, 242, 92, 1.25),
        ("tapita_03", "Escobas · levitando", raws[3], HOUSE_CROP, 242, 92, 1.25),
        ("tapita_04", "Brujerias · caldero + rana", raws[4], HOUSE_CROP, 242, 92, 1.25),
        ("tapita_05", "Brujerias · humo + mariposas", raws[5], HOUSE_CROP, 242, 92, 1.25),
        ("tapita_06", "Mar · corcho + pez", raws[6], SEA_CROP, 242, 92, 1.25),
        ("tapita_07", "Mar · saluda + gatito canta", raws[7], SEA_CROP, 242, 92, 1.25),
        ("tapita_08", "Brujerias · chispazo PUF!", im08, HOUSE_CROP, 242, 92, 1.25),
        ("tapita_09", "Mar · corcho hundiendose", im09, SEA_CROP, 242, 92, 1.25),
        ("tapita_10", "Espejo · medio fantasma", im10, HOUSE_CROP, 245, 92, 1.15),
        ("tapita_11", "Espejo · desaparecida!", im11, HOUSE_CROP, 242, 92, 1.25),
    ]

    # Limpiar posibles bins viejos en OUT_DIR
    for old in OUT_DIR.glob("tapita_*.bin"):
        old.unlink()
    for old in OUT_DIR.glob("tapita_*_1bit.png"):
        old.unlink()

    audit = []
    bin_imgs: List[Tuple[str, str, Image.Image, float, int]] = []

    for idx, (fid, label, src_im, crop_box, wmin, bpt, gamma) in enumerate(specs):
        gray_200 = to_stage_gray(src_im, crop_box, white_min=wmin, black_pt=bpt, gamma=gamma)
        bin_img = atkinson_dither(gray_200)
        raw_bin = pack_1bit(bin_img)
        assert len(raw_bin) == 3200
        z_len = len(zlib.compress(raw_bin, level=9))
        assert z_len <= 4096, f"{fid} zlib {z_len} > 4096"
        px_data = bin_img.get_flattened_data() if hasattr(bin_img, "get_flattened_data") else bin_img.getdata()
        ink_pct = 100.0 * sum(1 for v in px_data if v == 0) / float(STAGE_W * STAGE_H)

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
        bin_imgs.append((fid, label, bin_img, ink_pct, z_len))
        print(f"  [{idx:02d}] {fid} ({label}) -> tinta={ink_pct:4.1f}% z={z_len:4d} B")

    (OUT_DIR / "frame_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")

    # Hoja de previsualizacion 4x3 (2x escala para inspeccion nitida)
    scale = 2
    cols, rows = 4, 3
    cw, ch = STAGE_W * scale + 16, STAGE_H * scale + 36
    sheet = Image.new("L", (cols * cw + 16, rows * ch + 16), 230)
    sd = ImageDraw.Draw(sheet)
    for idx, (fid, label, bimg, ink, zlen) in enumerate(bin_imgs):
        r, c = divmod(idx, cols)
        x = 16 + c * cw
        y = 16 + r * ch
        up = bimg.resize((STAGE_W * scale, STAGE_H * scale), Image.Resampling.NEAREST)
        sheet.paste(up, (x, y + 20))
        sd.rectangle([x - 1, y + 19, x + STAGE_W * scale, y + 20 + STAGE_H * scale], outline=0, width=1)
        sd.text((x, y + 4), f"#{idx:02d} {label} ({ink:.1f}% / {zlen}B)", fill=0)

    sheet.save(PREVIEW_PATH)
    print(f"\n[OK] 12 frames generados en {OUT_DIR}")
    print(f"[OK] Preview: {PREVIEW_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
