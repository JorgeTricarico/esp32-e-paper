#!/usr/bin/env python3
"""
Generador automatizado de graficos 1-bit para el Modo 4: Canciones (9 canciones).
Convierte las ilustraciones progresivas 4x8 de assets/song_scenes/<id>_<0..3>.png
(1280x820 -> 200x128 1-bit) y renderiza banners de titulo (200x52) + bloques de
letra sincronizados en 4 partes (4 x 200x52 = 5200 B en data/songs/<id>_l.bin).

Genera:
  - data/songs/<id>_0.bin .. _3.bin  (32 bitmaps 200x128 de 3200 B en LittleFS)
  - data/songs/<id>_l.bin            (8 packs de 4 paneles de letra 200x52 = 5200 B)
  - src/assets/songs_gfx.h           (Splash 5000 B + 8 banners titulo + cues)
  - tools/preview_songs_sheet.png    (Hoja completa combinada)
  - tools/preview_songs_part1.png    (Canciones 0..3 en viewport 200x182: Idle + P0..P3)
  - tools/preview_songs_part2.png    (Canciones 4..7 en viewport 200x182: Idle + P0..P3)

Uso:
  python tools/generate_song_graphics.py
"""

from __future__ import annotations

import json
import math
import sys
import zlib
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
SRC_SCENES_DIR = ROOT_DIR / "assets" / "song_scenes"
MANIFEST_PATH = TOOLS_DIR / "song_lyrics_manifest.json"
OUT_DATA_DIR = ROOT_DIR / "data" / "songs"
OUT_HEADER = ROOT_DIR / "src" / "assets" / "songs_gfx.h"
OUT_PREVIEW = TOOLS_DIR / "preview_songs_sheet.png"
OUT_PREVIEW_1 = TOOLS_DIR / "preview_songs_part1.png"
OUT_PREVIEW_2 = TOOLS_DIR / "preview_songs_part2.png"

S = 4  # 4x supersampling para splash, banners y paneles de letra
WHITE = 255
BLACK = 0

EPD_W = 200
EPD_H = 200
SONG_STAGE_W = 200
SONG_STAGE_H = 128
SONG_STAGE_Y = 18
SONG_LYRIC_W = 200
SONG_LYRIC_H = 52
SONG_LYRIC_Y = 148

AI_DITHER_SONGS = {"boton", "cucu"}

SONGS_CONFIG: List[Tuple[str, str]] = [
    ("lechuza", "LA LECHUZA"),
    ("golpeteo", "GOLPETEO"),
    ("boton", "DEBAJO DE UN BOTÓN"),
    ("cucu", "CUCÚ LA RANA"),
    ("barquito", "EL BARQUITO"),
    ("tapita", "BRUJITA TAPITA"),
    ("sol", "SOL SOLECITO"),
    ("luna_cansada", "LUNA CANSADA"),
    ("ben10", "BEN 10"),
]

# Canciones archivadas (no se flashean ni se eliminan sus archivos fuente/preview)
ARCHIVED_SONGS_CONFIG: List[Tuple[str, str]] = [
    ("quiero", "QUIERO PARA MÍ"),
]


def load_font(candidates: List[str], size: int) -> ImageFont.FreeTypeFont:
    for path in candidates:
        p = Path(path)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def label_font(size: int) -> ImageFont.FreeTypeFont:
    return load_font([
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ], size)


def new_hi(w: int, h: int) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("L", (w * S, h * S), WHITE)
    return img, ImageDraw.Draw(img)


def downsample_1bit(img_hi: Image.Image, cutoff: int = 155) -> Image.Image:
    w = img_hi.width // S
    h = img_hi.height // S
    small = img_hi.resize((w, h), Image.Resampling.LANCZOS)
    return small.point(lambda p: WHITE if p >= cutoff else BLACK, mode="L")


def pack_1bit(img_bin: Image.Image) -> bytes:
    w, h = img_bin.size
    assert w % 8 == 0, f"Ancho {w} debe ser multiplo de 8"
    px = img_bin.load()
    row_bytes = w // 8
    out = bytearray(row_bytes * h)
    for y in range(h):
        for x in range(w):
            if px[x, y] > 127:
                out[y * row_bytes + (x >> 3)] |= (0x80 >> (x & 7))
    return bytes(out)


def format_c_array(name: str, data: bytes) -> str:
    lines = [f"const uint8_t {name}[{len(data)}] PROGMEM = {{"]
    for i in range(0, len(data), 16):
        chunk = ", ".join(f"0x{b:02X}" for b in data[i:i + 16])
        lines.append(f"    {chunk},")
    lines.append("};")
    return "\n".join(lines)


def compute_shared_crop_box(song_id: str) -> Tuple[int, int, int, int]:
    """Calcula un recorte comun usando Stage 3 (escena completa) para alinear las 4 etapas sin saltos."""
    p3 = SRC_SCENES_DIR / f"{song_id}_3.png"
    with Image.open(p3) as im:
        gray = im.convert("L")
        w, h = gray.size
        inv = gray.point(lambda p: 255 if p < 225 else 0, mode="L")
        bbox = inv.getbbox()
        if not bbox:
            return (0, 0, w, h)
        x0, y0, x1, y1 = bbox
        pad_x = max(8, int((x1 - x0) * 0.03))
        pad_y = max(6, int((y1 - y0) * 0.03))
        x0 = max(0, x0 - pad_x)
        y0 = max(0, y0 - pad_y)
        x1 = min(w, x1 + pad_x)
        y1 = min(h, y1 + pad_y)
        bw, bh = x1 - x0, y1 - y0
        target_ratio = SONG_STAGE_W / float(SONG_STAGE_H)
        if bw / max(1, bh) < target_ratio:
            want_w = min(w, int(bh * target_ratio))
            cx = (x0 + x1) // 2
            x0 = max(0, cx - want_w // 2)
            x1 = min(w, x0 + want_w)
            x0 = max(0, x1 - want_w)
        else:
            want_h = min(h, int(bw / target_ratio))
            cy = (y0 + y1) // 2
            y0 = max(0, cy - want_h // 2)
            y1 = min(h, y0 + want_h)
            y0 = max(0, y1 - want_h)
        return (x0, y0, x1, y1)


def atkinson_dither(gray_img: Image.Image) -> Image.Image:
    """Aplica tramado Atkinson clasico (error * 1/8 a 6 vecinos) sobre imagen L."""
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


def convert_ai_scene_to_1bit(
    png_path: Path,
    crop_box: Tuple[int, int, int, int] | None = None,
    white_min: int = 240,
    black_pt: int = 105,
    gamma: float = 1.45,
) -> Image.Image:
    """Convierte ilustracion IA a 200x128 1-bit con fondo blanco puro y tramado Atkinson."""
    with Image.open(png_path) as im:
        if im.mode in ("RGBA", "LA") or ("transparency" in im.info):
            rgba = im.convert("RGBA")
            bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            gray = Image.alpha_composite(bg, rgba).convert("L")
        else:
            gray = im.convert("L")

    if crop_box is not None:
        gray = gray.crop(crop_box)

    fitted = ImageOps.contain(gray, (SONG_STAGE_W, SONG_STAGE_H), method=Image.Resampling.LANCZOS)
    canvas = Image.new("L", (SONG_STAGE_W, SONG_STAGE_H), WHITE)
    ox = (SONG_STAGE_W - fitted.width) // 2
    oy = (SONG_STAGE_H - fitted.height) // 2
    canvas.paste(fitted, (ox, oy))

    # Realce de trazos finos antes de normalizar niveles para evitar lineas cortadas
    canvas = canvas.filter(ImageFilter.UnsharpMask(radius=1.0, percent=140, threshold=3))

    arr = np.asarray(canvas, dtype=np.float32)
    # Usar umbral fijo limpio (>= white_min -> 255 puro) para evitar ruido en el fondo blanco
    white_pt = float(white_min)
    b_pt = float(black_pt)

    norm = np.clip((arr - b_pt) / max(1.0, white_pt - b_pt), 0.0, 1.0)
    # Gamma > 1 afirma contornos y da volumen legible en e-paper 1-bit sin ensuciar el cielo
    norm = np.power(norm, gamma)
    out_gray = np.clip(norm * 255.0, 0.0, 255.0)
    out_gray = np.where(arr >= white_pt, 255.0, out_gray)
    out_gray = np.where(arr <= b_pt, 0.0, out_gray).astype(np.uint8)

    return atkinson_dither(Image.fromarray(out_gray, mode="L"))


def convert_scene_to_1bit(png_path: Path, crop_box: Tuple[int, int, int, int], cutoff: int = 185) -> Image.Image:
    """Convierte una ilustracion PNG a 200x128 1-bit puro manteniendo alineacion exacta."""
    with Image.open(png_path) as im:
        if im.mode in ("RGBA", "LA") or ("transparency" in im.info):
            rgba = im.convert("RGBA")
            bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            gray = Image.alpha_composite(bg, rgba).convert("L")
        else:
            gray = im.convert("L")

    cropped = gray.crop(crop_box)
    fitted = ImageOps.contain(cropped, (SONG_STAGE_W - 4, SONG_STAGE_H - 2), method=Image.Resampling.LANCZOS)
    canvas = Image.new("L", (SONG_STAGE_W, SONG_STAGE_H), WHITE)
    ox = (SONG_STAGE_W - fitted.width) // 2
    oy = (SONG_STAGE_H - fitted.height) // 2
    canvas.paste(fitted, (ox, oy))

    canvas = ImageOps.autocontrast(canvas, cutoff=1)
    canvas = canvas.filter(ImageFilter.SHARPEN)
    bin_img = canvas.point(lambda p: WHITE if p >= cutoff else BLACK, mode="L")
    return bin_img


def draw_sun_happy(d: ImageDraw.ImageDraw, cx: float, cy: float, r_px: int = 13) -> None:
    lw = max(4, int(1.5 * S))
    r = r_px * S
    for i in range(10):
        ang = i * math.pi / 5
        d.line([(cx + math.cos(ang) * r * 1.2, cy + math.sin(ang) * r * 1.2),
                (cx + math.cos(ang) * r * 1.65, cy + math.sin(ang) * r * 1.65)], fill=BLACK, width=lw)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=BLACK, width=lw)
    d.ellipse([cx - r * 0.38, cy - r * 0.25, cx - r * 0.16, cy - r * 0.03], fill=BLACK)
    d.ellipse([cx + r * 0.16, cy - r * 0.25, cx + r * 0.38, cy - r * 0.03], fill=BLACK)
    d.arc([cx - r * 0.40, cy - r * 0.10, cx + r * 0.40, cy + r * 0.45], start=20, end=160, fill=BLACK, width=max(3, int(1.2 * S)))


def draw_sparkle(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float) -> None:
    d.line([(cx - r, cy), (cx + r, cy)], fill=BLACK, width=int(1.6 * S))
    d.line([(cx, cy - r), (cx, cy + r)], fill=BLACK, width=int(1.6 * S))


def make_splash_canciones() -> Image.Image:
    img, d = new_hi(EPD_W, EPD_H)
    lw = max(4, int(1.8 * S))

    d.rounded_rectangle([6 * S, 6 * S, 194 * S, 194 * S], radius=14 * S, fill=WHITE, outline=BLACK, width=lw)
    d.rounded_rectangle([11 * S, 11 * S, 189 * S, 189 * S], radius=11 * S, fill=WHITE, outline=BLACK, width=max(3, int(1.0 * S)))

    draw_sun_happy(d, 52 * S, 52 * S, 13)
    draw_sparkle(d, 152 * S, 42 * S, 6 * S)
    draw_sparkle(d, 162 * S, 92 * S, 4.5 * S)

    nx1, ny1 = 84 * S, 102 * S
    nx2, ny2 = 128 * S, 94 * S
    r = 11 * S
    d.ellipse([nx1 - r, ny1 - r * 0.78, nx1 + r, ny1 + r * 0.78], fill=BLACK)
    d.ellipse([nx2 - r, ny2 - r * 0.78, nx2 + r, ny2 + r * 0.78], fill=BLACK)
    d.ellipse([nx1 - r * 0.45, ny1 - r * 0.35, nx1 - r * 0.05, ny1 - r * 0.05], fill=WHITE)
    d.ellipse([nx2 - r * 0.45, ny2 - r * 0.35, nx2 - r * 0.05, ny2 - r * 0.05], fill=WHITE)
    stem_w = max(5, int(2.6 * S))
    d.line([(nx1 + r * 0.75, ny1), (nx1 + r * 0.75, 44 * S)], fill=BLACK, width=stem_w)
    d.line([(nx2 + r * 0.75, ny2), (nx2 + r * 0.75, 36 * S)], fill=BLACK, width=stem_w)
    d.polygon([
        (nx1 + r * 0.75, 44 * S),
        (nx2 + r * 0.75 + 2 * S, 36 * S),
        (nx2 + r * 0.75 + 2 * S, 48 * S),
        (nx1 + r * 0.75, 56 * S),
    ], fill=BLACK)

    f_mod = label_font(12 * S)
    bb1 = d.textbbox((0, 0), "MODO", font=f_mod)
    d.text(((EPD_W * S - (bb1[2] - bb1[0])) / 2 - bb1[0], 130 * S), "MODO", font=f_mod, fill=BLACK)

    f_title = label_font(22 * S)
    bb2 = d.textbbox((0, 0), "CANCIONES", font=f_title)
    d.text(((EPD_W * S - (bb2[2] - bb2[0])) / 2 - bb2[0], 150 * S), "CANCIONES", font=f_title, fill=BLACK)

    return downsample_1bit(img)


def make_idle_title_panel(title: str) -> Image.Image:
    """Genera el panel 200x52 para reposo: titulo grande + indicacion simple 'A CANTAR'."""
    img, d = new_hi(SONG_LYRIC_W, SONG_LYRIC_H)

    # Ajustar tamano del titulo dentro de 172 px dejando espacio para triangulo Play
    font = label_font(16 * S)
    for pt in (16, 15, 14, 13, 12):
        f_try = label_font(pt * S)
        bb = d.textbbox((0, 0), title, font=f_try)
        if (bb[2] - bb[0]) <= 170 * S:
            font = f_try
            break

    bb = d.textbbox((0, 0), title, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = (SONG_LYRIC_W * S - tw) / 2 - bb[0] + 6 * S
    ty = 17 * S - th / 2 - bb[1]

    tri_x = max(8 * S, tx - 14 * S)
    tri = [(tri_x, 11 * S), (tri_x + 9 * S, 17 * S), (tri_x, 23 * S)]
    d.polygon(tri, fill=BLACK)
    d.text((tx, ty), title, font=font, fill=BLACK)

    # Subtitulo limpio inferior en pastilla redondeada blanca con borde fino
    sub = "A CANTAR"
    f_sub = label_font(10 * S)
    sbb = d.textbbox((0, 0), sub, font=f_sub)
    stw, sth = sbb[2] - sbb[0], sbb[3] - sbb[1]
    pill_w = stw + 20 * S
    px0 = (SONG_LYRIC_W * S - pill_w) / 2
    d.rounded_rectangle([px0, 31 * S, px0 + pill_w, 46 * S], radius=7 * S, fill=BLACK)
    d.text(((SONG_LYRIC_W * S - stw) / 2 - sbb[0], 38.5 * S - sth / 2 - sbb[1]), sub, font=f_sub, fill=WHITE)

    return downsample_1bit(img, cutoff=175)


def make_lyric_panel(part_idx: int, total_parts: int, lines: List[str]) -> Image.Image:
    """Genera un panel 200x52 1-bit con barra de progreso superior + 2-3 lineas nitidas."""
    img, d = new_hi(SONG_LYRIC_W, SONG_LYRIC_H)

    # Barra de progreso superior en y = 2..5 px (3 px de alto, nitida y con aire hacia texto)
    margin_x = 12 * S
    bar_w = (SONG_LYRIC_W * S) - 2 * margin_x
    if total_parts <= 8:
        seg_gap = 4 * S
        total_w = bar_w - max(0, total_parts - 1) * seg_gap
        seg_w = total_w / float(max(1, total_parts))
        for i in range(total_parts):
            x0 = margin_x + i * (seg_w + seg_gap)
            x1 = x0 + seg_w
            if i <= part_idx:
                d.rounded_rectangle([x0, 2 * S, x1, 5 * S], radius=1.5 * S, fill=BLACK)
            else:
                d.rounded_rectangle([x0, 2 * S, x1, 5 * S], radius=1.5 * S, fill=WHITE, outline=BLACK, width=S)
    else:
        # Barra continua proporcional para canciones largas (> 8 pasos)
        d.rounded_rectangle([margin_x, 2 * S, margin_x + bar_w, 5 * S], radius=1.5 * S, fill=WHITE, outline=BLACK, width=S)
        frac = min(1.0, max(0.0, float(part_idx + 1) / float(max(1, total_parts))))
        fill_w = max(4 * S, bar_w * frac)
        d.rounded_rectangle([margin_x, 2 * S, margin_x + fill_w, 5 * S], radius=1.5 * S, fill=BLACK)

    clean_lines = [ln.strip() for ln in lines if ln.strip()][:3]
    if not clean_lines:
        return downsample_1bit(img, cutoff=175)

    n_lines = len(clean_lines)
    # Zona texto limpia y=9..50 (41 px disponibles, >=4 px de aire respecto a la barra)
    max_pt = 13 if n_lines <= 2 else 11
    chosen_font = label_font(9 * S)
    for pt in range(max_pt, 8, -1):
        f_try = label_font(pt * S)
        widths = [d.textbbox((0, 0), ln, font=f_try)[2] - d.textbbox((0, 0), ln, font=f_try)[0] for ln in clean_lines]
        ref_try = d.textbbox((0, 0), "ÁÉÍÓÚÑ¡¿Qygp", font=f_try)
        gh = ref_try[3] - ref_try[1]
        min_gap = 2.0 * S if n_lines == 3 else 3.0 * S
        if max(widths) <= 190 * S and (gh * n_lines + min_gap * (n_lines - 1)) <= 40 * S:
            chosen_font = f_try
            break

    ref_bb = d.textbbox((0, 0), "ÁÉÍÓÚÑ¡¿Qygp", font=chosen_font)
    glyph_h = ref_bb[3] - ref_bb[1]
    gap_y = max(2 * S, int((40 * S - n_lines * glyph_h) / max(1, n_lines)))
    total_block_h = n_lines * glyph_h + (n_lines - 1) * gap_y
    y_cur = 9 * S + max(0, (41 * S - total_block_h) / 2.0)

    for ln in clean_lines:
        bb = d.textbbox((0, 0), ln, font=chosen_font)
        tw = bb[2] - bb[0]
        tx = (SONG_LYRIC_W * S - tw) / 2.0 - bb[0]
        ty = y_cur - ref_bb[1]
        d.text((tx, ty), ln, font=chosen_font, fill=BLACK)
        y_cur += glyph_h + gap_y

    return downsample_1bit(img, cutoff=175)


def cleanup_obsolete_bins() -> None:
    valid_ids = {sid for sid, _ in SONGS_CONFIG}
    if not OUT_DATA_DIR.exists():
        return
    for f in OUT_DATA_DIR.glob("*.bin"):
        sid = f.stem.rsplit("_", 1)[0]
        if sid not in valid_ids:
            f.unlink()


def build_part_sheet(
    items: List[Tuple[str, List[Image.Image], Image.Image, List[Tuple[int, int, Image.Image]]]],
    lbl_f,
) -> Image.Image:
    # 5 columnas x N filas: [Idle (Stage0 + Title)] + [4 pasos representativos]
    col_w = 204
    row_h = 192
    w = 5 * col_w + 16
    h = len(items) * row_h + 16
    sheet = Image.new("L", (w, h), 235)
    sd = ImageDraw.Draw(sheet)

    for r, (sid, stages, title_img, step_samples) in enumerate(items):
        y_base = 8 + r * row_h
        n_steps = len(step_samples)
        if n_steps <= 4:
            chosen = step_samples
        else:
            idxs = [0, n_steps // 3, (2 * n_steps) // 3, n_steps - 1]
            chosen = [step_samples[i] for i in idxs]

        cols = [
            (f"{sid} IDLE", stages[0], title_img),
        ] + [
            (f"{sid} P{p_idx}/S{st_idx}", stages[st_idx], lp_img)
            for p_idx, st_idx, lp_img in chosen
        ]
        for c_idx, (tag, st_img, bot_img) in enumerate(cols):
            px = 8 + c_idx * col_w
            sheet.paste(st_img, (px, y_base))
            sd.line([(px + 12, y_base + SONG_STAGE_H + 1), (px + EPD_W - 12, y_base + SONG_STAGE_H + 1)], fill=0, width=1)
            sheet.paste(bot_img, (px, y_base + SONG_STAGE_H + 2))
            sd.rectangle([px - 1, y_base - 1, px + EPD_W, y_base + SONG_STAGE_H + 2 + SONG_LYRIC_H], outline=0, width=1)
            ink = 100.0 * sum(1 for v in st_img.getdata() if v == 0) / float(SONG_STAGE_W * SONG_STAGE_H)
            sd.text((px + 3, y_base + 2), f"{tag} ({ink:.0f}%)", font=lbl_f, fill=0)

    return sheet


def unpack_1bit_to_image(raw: bytes, w: int = SONG_STAGE_W, h: int = SONG_STAGE_H) -> Image.Image:
    row_bytes = w // 8
    img = Image.new("L", (w, h), WHITE)
    px = img.load()
    for y in range(h):
        base = y * row_bytes
        for x in range(w):
            if (raw[base + (x >> 3)] & (0x80 >> (x & 7))) == 0:
                px[x, y] = BLACK
    return img


def main() -> int:
    OUT_DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HEADER.parent.mkdir(parents=True, exist_ok=True)
    cleanup_obsolete_bins()

    if not MANIFEST_PATH.exists():
        print(f"[ERR] Falta {MANIFEST_PATH}. Ejecuta primero tools/prepare_songs.py")
        return 1
    manifest_list: List[Dict[str, Any]] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_by_id: Dict[str, Dict[str, Any]] = {m["id"]: m for m in manifest_list}

    progmem_blob = bytearray()
    progmem_raw = 0
    zpk_blob = bytearray()
    zpk_raw = 0
    entries_c: List[str] = []
    frames_c: List[str] = []
    steps_c: List[str] = []
    acts_c: List[str] = []
    act_frames_c: List[int] = []

    def push_progmem(raw_bytes: bytes) -> Tuple[int, int]:
        nonlocal progmem_raw
        progmem_raw += len(raw_bytes)
        comp = zlib.compress(raw_bytes, level=9)
        off = len(progmem_blob)
        progmem_blob.extend(comp)
        return off, len(comp)

    def push_zpk(raw_bytes: bytes) -> Tuple[int, int]:
        nonlocal zpk_raw
        zpk_raw += len(raw_bytes)
        comp = zlib.compress(raw_bytes, level=9)
        off = len(zpk_blob)
        zpk_blob.extend(comp)
        return off, len(comp)

    splash_img = make_splash_canciones()
    sp_off, sp_len = push_progmem(pack_1bit(splash_img))

    lbl_f = label_font(10)
    rendered_rows: List[Tuple[str, List[Image.Image], Image.Image, List[Tuple[int, int, Image.Image]]]] = []

    for sid, title in SONGS_CONFIG:
        if sid not in manifest_by_id:
            print(f"[ERR] '{sid}' no esta en {MANIFEST_PATH}")
            return 1
        meta = manifest_by_id[sid]

        prepacked_dir = SRC_SCENES_DIR / sid
        prepacked_bins = sorted(prepacked_dir.glob(f"{sid}_*.bin")) if prepacked_dir.is_dir() else []

        frame_start = len(frames_c)
        stages_imgs: List[Image.Image] = []

        if prepacked_bins:
            for idx, bin_path in enumerate(prepacked_bins):
                raw_bin = bin_path.read_bytes()
                assert len(raw_bin) == 3200, f"{bin_path} debe medir 3200 B (tiene {len(raw_bin)})"
                so, sl = push_zpk(raw_bin)
                assert sl <= 4096, f"Escena comprimida {bin_path.stem} ({sl} B) excede s_songZBuf[4096]"
                frames_c.append(f"    {{ {so}U, {sl}U }}, // {sid} f{idx}")
                prev_png = prepacked_dir / f"{sid}_{idx:02d}_1bit.png"
                if prev_png.exists():
                    with Image.open(prev_png) as pim:
                        bin_img = pim.convert("L").point(lambda p: WHITE if p >= 128 else BLACK, mode="L")
                else:
                    bin_img = unpack_1bit_to_image(raw_bin)
                ink_pct = 100.0 * sum(1 for v in bin_img.getdata() if v == 0) / float(SONG_STAGE_W * SONG_STAGE_H)
                print(f"  [BIN] {bin_path.stem} -> tinta={ink_pct:4.1f}% z={sl} B", flush=True)
                stages_imgs.append(bin_img)
        else:
            for st in range(4):
                p = SRC_SCENES_DIR / f"{sid}_{st}.png"
                if not p.exists():
                    print(f"[ERR] Falta ilustracion fuente: {p}")
                    return 1

            is_ai = sid in AI_DITHER_SONGS
            crop_box = None if is_ai else compute_shared_crop_box(sid)
            for st in range(4):
                p = SRC_SCENES_DIR / f"{sid}_{st}.png"
                bin_img = convert_ai_scene_to_1bit(p) if is_ai else convert_scene_to_1bit(p, crop_box)
                raw_bin = pack_1bit(bin_img)
                assert len(raw_bin) == 3200
                so, sl = push_zpk(raw_bin)
                assert sl <= 4096, f"Escena comprimida {sid}_{st} ({sl} B) excede s_songZBuf[4096]"
                frames_c.append(f"    {{ {so}U, {sl}U }}, // {sid} f{st}")
                ink_pct = 100.0 * sum(1 for v in bin_img.getdata() if v == 0) / float(SONG_STAGE_W * SONG_STAGE_H)
                mode_tag = "AI-ATK" if is_ai else "GFX"
                print(f"  [{mode_tag}] {sid}_{st} -> tinta={ink_pct:4.1f}% z={sl} B", flush=True)
                stages_imgs.append(bin_img)

        frame_count = len(stages_imgs)

        # Empaquetar todos los paneles de letra 200x52 comprimidos individualmente dentro de songs_gfx.zpk
        duration_sec = float(meta.get("duration_sec", 100.0))
        parts = meta["parts"]
        n_parts = len(parts)
        assert n_parts >= 4, f"{sid} debe tener al menos 4 pasos"
        step_start = len(steps_c)
        step_samples: List[Tuple[int, int, Image.Image]] = []
        prev_cue = -1
        prev_step_ds = -1
        for part_idx, part in enumerate(parts):
            cue = int(part["cue_pct"])
            stage_idx = int(part.get("stage", min(frame_count - 1, part_idx)))
            assert 0 <= stage_idx < frame_count, f"stage invalido en {sid} p{part_idx}: {stage_idx} (frame_count={frame_count})"
            assert cue > prev_cue and cue <= 99, f"cue invalido en {sid} p{part_idx}: {cue} (prev={prev_cue})"
            prev_cue = cue

            if "cue_sec" in part:
                step_ds = max(0, int(round(float(part["cue_sec"]) * 10.0)))
            else:
                step_ds = 0 if part_idx == 0 else max(1, int(round((cue / 100.0) * duration_sec * 10.0)))
            if part_idx > 0 and step_ds <= prev_step_ds:
                step_ds = prev_step_ds + 1
            prev_step_ds = step_ds

            lp_img = make_lyric_panel(part_idx, n_parts, part["lines"])
            lp_bin = pack_1bit(lp_img)
            assert len(lp_bin) == 1300
            lo, ll = push_zpk(lp_bin)
            assert ll <= 4096, f"Letra comprimida {sid}_p{part_idx} ({ll} B) excede s_songZBuf[4096]"
            steps_c.append(f"    {{ {lo}U, {ll}U, {stage_idx}U, {cue}U, {step_ds}U }}, // {sid} p{part_idx}")
            step_samples.append((part_idx, stage_idx, lp_img))

        raw_acts = meta.get("acts", [])
        act_start = len(acts_c)
        prev_act_cue = -1
        prev_act_ds = -1
        for act_idx, act in enumerate(raw_acts):
            a_cue = int(act["cue_pct"])
            assert a_cue > prev_act_cue and a_cue <= 99, f"act cue invalido en {sid} a{act_idx}: {a_cue}"
            prev_act_cue = a_cue

            if "cue_sec" in act:
                a_ds = max(0, int(round(float(act["cue_sec"]) * 10.0)))
            else:
                a_ds = 0 if act_idx == 0 else max(1, int(round((a_cue / 100.0) * duration_sec * 10.0)))
            if act_idx > 0 and a_ds <= prev_act_ds:
                a_ds = prev_act_ds + 1
            prev_act_ds = a_ds

            a_flags = (
                (1 if act.get("full_refresh", False) else 0)
                | (2 if act.get("fast_ghost", False) else 0)
                | (4 if act.get("oneshot", False) else 0)
            )
            a_ms = int(act.get("frame_interval_ms", 1500))
            a_frames = [int(f) for f in act["frames"]]
            assert 1 <= len(a_frames) <= 32, f"act {sid} a{act_idx} frame_count invalido: {len(a_frames)}"
            for fv in a_frames:
                assert 0 <= fv < frame_count, f"act {sid} a{act_idx} frame invalido: {fv}"
            seq_start = len(act_frames_c)
            act_frames_c.extend(a_frames)
            acts_c.append(
                f"    {{ {a_ds}U, {a_cue}U, {a_flags}U, {a_ms}U, {seq_start}U, {len(a_frames)}U }}, // {sid} a{act_idx}"
            )
        act_count = len(raw_acts)

        title_img = make_idle_title_panel(title)
        title_bin = pack_1bit(title_img)
        assert len(title_bin) == 1300
        ti_off, ti_len = push_progmem(title_bin)

        entries_c.append(
            f'    {{ "{sid}", {ti_off}, {ti_len}, "/songs/{sid}_v.mp3", '
            f'{frame_start}U, {frame_count}U, {step_start}U, {n_parts}U, {act_start}U, {act_count}U }},'
        )
        rendered_rows.append((sid, stages_imgs, title_img, step_samples))

    # Escribir pack unico data/songs/songs_gfx.zpk y eliminar los .bin sueltos
    zpk_path = OUT_DATA_DIR / "songs_gfx.zpk"
    zpk_path.write_bytes(bytes(zpk_blob))
    for old_bin in OUT_DATA_DIR.glob("*.bin"):
        old_bin.unlink()

    p1 = build_part_sheet(rendered_rows[:4], lbl_f)
    p2 = build_part_sheet(rendered_rows[4:], lbl_f)
    p1.save(OUT_PREVIEW_1)
    p2.save(OUT_PREVIEW_2)

    full = Image.new("L", (p1.width, p1.height + p2.height + 220), 235)
    full.paste(p1, (0, 0))
    full.paste(p2, (0, p1.height))
    full.paste(splash_img, (8, p1.height + p2.height + 8))
    full.save(OUT_PREVIEW)

    acts_block = "\n".join(acts_c) if acts_c else "    { 0U, 0U, 0U, 0U, 0U, 0U },"
    acts_define = len(acts_c) if acts_c else 1
    if not act_frames_c:
        act_frames_c = [0]
    act_frames_define = len(act_frames_c)
    act_frames_lines = []
    for i in range(0, len(act_frames_c), 16):
        chunk = ", ".join(f"{fv}U" for fv in act_frames_c[i:i + 16])
        act_frames_lines.append(f"    {chunk},")
    act_frames_block = "\n".join(act_frames_lines)

    z_array = format_c_array("gfx_songs_z", bytes(progmem_blob))
    header = f"""#ifndef SONGS_GFX_H
#define SONGS_GFX_H

// ==============================================================================
// ARCHIVO GENERADO AUTOMATICAMENTE POR tools/generate_song_graphics.py
// Modo 4: Canciones infantiles ({len(SONGS_CONFIG)} canciones, {len(frames_c)} frames, {len(steps_c)} pasos, {len(acts_c)} actos)
// Bitmaps 1-bit comprimidos sin perdida con zlib (ROM miniz en ESP32-S3).
// ==============================================================================

#include <stdint.h>
#ifdef ARDUINO
#include <pgmspace.h>
#else
#ifndef PROGMEM
#define PROGMEM
#endif
#endif

#define SONG_COUNT             {len(SONGS_CONFIG)}
#define SONG_TOTAL_FRAMES      {len(frames_c)}
#define SONG_TOTAL_STEPS       {len(steps_c)}
#define SONG_TOTAL_ACTS        {acts_define}
#define SONG_TOTAL_ACT_FRAMES  {act_frames_define}
#define SONG_STAGE_W           {SONG_STAGE_W}
#define SONG_STAGE_H           {SONG_STAGE_H}
#define SONG_STAGE_Y           {SONG_STAGE_Y}
#define SONG_STAGE_BYTES       {(SONG_STAGE_W // 8) * SONG_STAGE_H}
#define SONG_LYRIC_W           {SONG_LYRIC_W}
#define SONG_LYRIC_H           {SONG_LYRIC_H}
#define SONG_LYRIC_Y           {SONG_LYRIC_Y}
#define SONG_LYRIC_BYTES       {(SONG_LYRIC_W // 8) * SONG_LYRIC_H}
#define SONG_GFX_ZPK_PATH      "/songs/songs_gfx.zpk"

#define GFX_SPLASH_CANCIONES_Z_OFF {sp_off}U
#define GFX_SPLASH_CANCIONES_Z_LEN {sp_len}U

typedef struct {{
    uint32_t off;
    uint16_t len;
}} SongFrame;

typedef struct {{
    uint32_t lyric_off;
    uint16_t lyric_len;
    uint8_t stage_idx;
    uint8_t cue_pct;
    uint16_t cue_ds;
}} SongStep;

#define SONG_ACT_FLAG_FULL_REFRESH 0x01U
#define SONG_ACT_FLAG_FAST_GHOST   0x02U
#define SONG_ACT_FLAG_ONESHOT      0x04U

typedef struct {{
    uint16_t cue_ds;
    uint8_t cue_pct;
    uint8_t flags;
    uint16_t frame_interval_ms;
    uint16_t frame_seq_start;
    uint8_t frame_seq_len;
}} SongAct;

typedef struct {{
    const char *id;
    uint32_t title_off;
    uint32_t title_len;
    const char *vocal_path;      // "/songs/<id>_v.mp3"
    uint16_t frame_start;
    uint8_t frame_count;
    uint16_t step_start;
    uint8_t step_count;
    uint16_t act_start;
    uint8_t act_count;
}} SongAsset;

{z_array}

static const SongFrame SONG_FRAMES[SONG_TOTAL_FRAMES] = {{
{chr(10).join(frames_c)}
}};

static const SongStep SONG_STEPS[SONG_TOTAL_STEPS] = {{
{chr(10).join(steps_c)}
}};

static const uint8_t SONG_ACT_FRAMES[SONG_TOTAL_ACT_FRAMES] = {{
{act_frames_block}
}};

static const SongAct SONG_ACTS[SONG_TOTAL_ACTS] = {{
{acts_block}
}};

static const SongAsset SONGS[SONG_COUNT] = {{
{chr(10).join(entries_c)}
}};

#endif // SONGS_GFX_H
"""
    OUT_HEADER.write_text(header, encoding="utf-8")
    print(f"\n[OK] Header generado en {OUT_HEADER} ({len(progmem_blob)/1024:.1f} KB zlib vs {progmem_raw/1024:.1f} KB raw, {len(frames_c)} frames, {len(steps_c)} pasos, {len(acts_c)} actos)")
    print(f"[OK] Pack LittleFS: {zpk_path} ({len(zpk_blob)/1024:.1f} KB zlib vs {zpk_raw/1024:.1f} KB raw)")
    print(f"[OK] Hojas visuales: {OUT_PREVIEW_1}, {OUT_PREVIEW_2}, {OUT_PREVIEW}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
