#!/usr/bin/env python3
"""
Generador automatizado de graficos 1-bit para el modo Abecedario (27 letras A-Z + N~)
Placa objetivo: Waveshare ESP32-S3-ePaper-1.54 (200x200 px, 1-bit B/N).

Genera:
  - src/assets/abc_gfx.h        (bitmaps PROGMEM + ABC_ITEMS[27] + splashes)
  - tools/preview_abc_sheet.png (grilla visual 200x200 Frame A vs Frame B + splashes)

Uso:
  python tools/generate_abc_graphics.py
"""

from __future__ import annotations

import math
import sys
import zlib
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import generate_graphics as gg  # noqa: E402

# Bandera configurable: False = mayuscula gigante centrada; True = mayuscula + minuscula escolar
SHOW_LOWERCASE_BADGE = True

EPD_W = gg.EPD_W
EPD_H = gg.EPD_H
WHITE = gg.WHITE
BLACK = gg.BLACK

ABC_ZONE2A_X = 8
ABC_ZONE2A_Y = 24
ABC_ZONE2A_W = 56
ABC_ZONE2A_H = 128

ABC_ZONE2B_X = 64
ABC_ZONE2B_Y = 24
ABC_ZONE2B_W = 128
ABC_ZONE2B_H = 128

if SHOW_LOWERCASE_BADGE:
    ABC_BADGE_INV_X = 8
    ABC_BADGE_INV_Y = 26
    ABC_BADGE_INV_W = 56
    ABC_BADGE_INV_H = 68
else:
    ABC_BADGE_INV_X = 8
    ABC_BADGE_INV_Y = 38
    ABC_BADGE_INV_W = 56
    ABC_BADGE_INV_H = 92

ROOT_DIR = TOOLS_DIR.parent
CUSTOM_SPRITES_DIR = ROOT_DIR / "assets" / "custom_sprites"
ABC_SPRITES_DIR = ROOT_DIR / "assets" / "abc_sprites"
OUT_HEADER = ROOT_DIR / "src" / "assets" / "abc_gfx.h"
OUT_PREVIEW = TOOLS_DIR / "preview_abc_sheet.png"

VOWELS = {"A", "E", "I", "O", "U"}

# (id, letter_glyph, word_upper, letter_keys, reused_from_custom_sprites)
ABC_ITEMS: List[Tuple[str, str, str, str, bool]] = [
    ("avion", "A", "AVIÓN", "avion", False),
    ("barco", "B", "BARCO", "barco", False),
    ("casa", "C", "CASA", "casa", False),
    ("dado", "D", "DADO", "dado", False),
    ("elefante", "E", "ELEFANTE", "elefante", True),
    ("foca", "F", "FOCA", "foca", False),
    ("gato", "G", "GATO", "gato", True),
    ("helado", "H", "HELADO", "helado", False),
    ("isla", "I", "ISLA", "isla", False),
    ("jirafa", "J", "JIRAFA", "jirafa", True),
    ("koala", "K", "KOALA", "koala", False),
    ("leon", "L", "LEÓN", "leon", True),
    ("mono", "M", "MONO", "mono", True),
    ("nube", "N", "NUBE", "nube", False),
    ("nandu", "~", "ÑANDÚ", "~andu", False),
    ("oveja", "O", "OVEJA", "oveja", True),
    ("pato", "P", "PATO", "pato", True),
    ("queso", "Q", "QUESO", "queso", False),
    ("reloj", "R", "RELOJ", "reloj", False),
    ("sol", "S", "SOL", "sol", False),
    ("taza", "T", "TAZA", "taza", False),
    ("uva", "U", "UVA", "uva", False),
    ("vaca", "V", "VACA", "vaca", True),
    ("waffle", "W", "WAFFLE", "waffle", False),
    ("xilofono", "X", "XILOFÓN", "xilofon", False),
    ("yoyo", "Y", "YOYÓ", "yoyo", False),
    ("zorro", "Z", "ZORRO", "zorro", True),
]


def _draw_micro_star_5x5(img: Image.Image, cx: int, cy: int) -> None:
    """Dibuja una micro-estrellita de 5x5 px crisp en negro."""
    px = img.load()
    offsets = [
        (0, -2),
        (-1, -1), (0, -1), (1, -1),
        (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
        (-1, 1), (0, 1), (1, 1),
        (0, 2),
    ]
    for dx, dy in offsets:
        x, y = cx + dx, cy + dy
        if 0 <= x < img.width and 0 <= y < img.height:
            px[x, y] = BLACK


def _fit_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    box_x0: int,
    box_y0: int,
    box_x1: int,
    box_y1: int,
    max_size: int,
    min_size: int,
    pad_x: int = 6,
    pad_y: int = 8,
) -> None:
    max_w = (box_x1 - box_x0 + 1) - pad_x * 2
    max_h = (box_y1 - box_y0 + 1) - pad_y * 2
    chosen = gg.find_bold_font(min_size)
    chosen_bb = draw.textbbox((0, 0), text, font=chosen)

    for size in range(max_size, min_size - 1, -2):
        font = gg.find_bold_font(size)
        bb = draw.textbbox((0, 0), text, font=font)
        tw = bb[2] - bb[0]
        th = bb[3] - bb[1]
        if tw <= max_w and th <= max_h:
            chosen = font
            chosen_bb = bb
            break

    tw = chosen_bb[2] - chosen_bb[0]
    th = chosen_bb[3] - chosen_bb[1]
    tx = box_x0 + ((box_x1 - box_x0 + 1) - tw) // 2 - chosen_bb[0]
    ty = box_y0 + ((box_y1 - box_y0 + 1) - th) // 2 - chosen_bb[1]
    draw.text((tx, ty), text, font=chosen, fill=BLACK)


def render_badge_bitmap(letter_glyph: str) -> Image.Image:
    """Renderiza Subzona 2A (56x128 px) con el recuadro de la letra."""
    img, d = gg.new_canvas(ABC_ZONE2A_W, ABC_ZONE2A_H)
    display_upper = "Ñ" if letter_glyph == "~" else letter_glyph.upper()
    display_lower = "ñ" if letter_glyph == "~" else letter_glyph.lower()
    is_vowel = display_upper in VOWELS

    box_x0 = ABC_BADGE_INV_X - ABC_ZONE2A_X
    box_y0 = ABC_BADGE_INV_Y - ABC_ZONE2A_Y
    box_x1 = box_x0 + ABC_BADGE_INV_W - 1
    box_y1 = box_y0 + ABC_BADGE_INV_H - 1

    d.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=6, fill=WHITE, outline=BLACK, width=2)

    if SHOW_LOWERCASE_BADGE:
        _fit_centered_text(
            d, display_upper, box_x0, box_y0 + (4 if is_vowel else 0), box_x1, box_y1,
            max_size=44, min_size=24, pad_x=6, pad_y=6,
        )
        # Minuscula escolar abajo (y_pantalla = 98..130 -> local y = 74..106, libre de los puntos slot en y=144)
        _fit_centered_text(
            d, display_lower, 0, 74, ABC_ZONE2A_W - 1, 106,
            max_size=28, min_size=18, pad_x=6, pad_y=2,
        )
    else:
        _fit_centered_text(
            d, display_upper, box_x0, box_y0 + (4 if is_vowel else 0), box_x1, box_y1,
            max_size=62, min_size=30, pad_x=6, pad_y=8,
        )

    out = gg.threshold_1bit(img, cutoff=140)
    if is_vowel:
        _draw_micro_star_5x5(out, box_x1 - 7, box_y0 + 7)
    return out


def _draw_placeholder_sprite(item_id: str, letter_glyph: str, idx: int, frame_b: bool) -> Image.Image:
    """Placeholder geometrico distinto por letra para compilar antes de la Oleada 2."""
    img, d = gg.new_canvas(ABC_ZONE2B_W, ABC_ZONE2B_H)
    cx, cy = ABC_ZONE2B_W // 2, ABC_ZONE2B_H // 2
    display_ch = "Ñ" if letter_glyph == "~" else letter_glyph.upper()

    sides = 3 + (idx % 6)
    radius = 44 if not frame_b else 48
    rot = (idx * 0.37) + (0.28 if frame_b else 0.0)
    poly = []
    for k in range(sides):
        ang = rot + (2.0 * math.pi * k) / sides
        r_mod = radius * (0.72 if (idx % 2 == 1 and k % 2 == 1) else 1.0)
        poly.append((cx + math.cos(ang) * r_mod, cy + math.sin(ang) * r_mod))

    d.polygon(poly, fill=WHITE, outline=BLACK, width=3)
    if frame_b:
        d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=WHITE, outline=BLACK, width=2)
        for sx, sy in ((18, 18), (110, 18), (18, 110), (110, 110)):
            d.line([(sx - 5, sy), (sx + 5, sy)], fill=BLACK, width=2)
            d.line([(sx, sy - 5), (sx, sy + 5)], fill=BLACK, width=2)

    _fit_centered_text(d, display_ch, 24, 24, 104, 104, max_size=40, min_size=24)
    return gg.threshold_1bit(img, cutoff=128)


def _fit_sprite_pair_union(
    raw_a: Image.Image,
    raw_b: Image.Image,
    cutoff: int = 168,
) -> Tuple[Image.Image, Image.Image]:
    """Encaja dos frames en 128x128 usando union_bbox, misma escala y mismo offset."""
    gray_a = raw_a.convert("L")
    gray_b = raw_b.convert("L")
    boxes = [b for b in (ImageOps.invert(gray_a).getbbox(), ImageOps.invert(gray_b).getbbox()) if b is not None]
    if not boxes:
        blank = Image.new("L", (ABC_ZONE2B_W, ABC_ZONE2B_H), WHITE)
        return blank, blank.copy()

    ux0 = max(0, min(b[0] for b in boxes) - 2)
    uy0 = max(0, min(b[1] for b in boxes) - 2)
    ux1 = min(gray_a.width, max(b[2] for b in boxes) + 2)
    uy1 = min(gray_a.height, max(b[3] for b in boxes) + 2)

    uw = max(1, ux1 - ux0)
    uh = max(1, uy1 - uy0)
    scale = min(120.0 / uw, 120.0 / uh)
    tw = max(1, int(round(uw * scale)))
    th = max(1, int(round(uh * scale)))
    ox = (ABC_ZONE2B_W - tw) // 2
    oy = (ABC_ZONE2B_H - th) // 2

    out: List[Image.Image] = []
    for raw in (gray_a, gray_b):
        cropped = raw.crop((ux0, uy0, ux1, uy1))
        resized = cropped.resize((tw, th), Image.Resampling.LANCZOS)
        canvas = Image.new("L", (ABC_ZONE2B_W, ABC_ZONE2B_H), WHITE)
        canvas.paste(resized, (ox, oy))
        out.append(gg.threshold_1bit(canvas, cutoff=cutoff))
    return out[0], out[1]


def load_abc_sprite_pair(
    item_id: str,
    letter_glyph: str,
    idx: int,
    reused: bool,
) -> Tuple[Image.Image, Image.Image]:
    """Carga el par (Frame A, Frame B) desde assets/abc_sprites/ (27 pares).

    Si por fallback usara custom_sprites/, aplica union_bbox(A, B) + misma escala
    + mismo offset (ox, oy) para garantizar 0% encogimiento relativo.
    """
    abc_a = ABC_SPRITES_DIR / f"{item_id}_a.png"
    abc_b = ABC_SPRITES_DIR / f"{item_id}_b.png"
    if abc_a.exists() and abc_b.exists():
        raw_a = Image.open(abc_a).convert("L")
        raw_b = Image.open(abc_b).convert("L")
        if raw_a.size == (ABC_ZONE2B_W, ABC_ZONE2B_H) and raw_b.size == (ABC_ZONE2B_W, ABC_ZONE2B_H):
            return gg.threshold_1bit(raw_a, cutoff=128), gg.threshold_1bit(raw_b, cutoff=128)
        return _fit_sprite_pair_union(raw_a, raw_b, cutoff=128)

    if reused:
        src_a = CUSTOM_SPRITES_DIR / f"{item_id}_a.png"
        src_b = CUSTOM_SPRITES_DIR / f"{item_id}_b.png"
        if not (src_a.exists() and src_b.exists()):
            raise FileNotFoundError(f"Falta sprite reutilizado: {src_a} / {src_b}")
        raw_a = Image.open(src_a).convert("L")
        raw_b = Image.open(src_b).convert("L")
        return _fit_sprite_pair_union(raw_a, raw_b, cutoff=168)

    print(f"[WARN] placeholder para {item_id}")
    return (
        _draw_placeholder_sprite(item_id, letter_glyph, idx, frame_b=False),
        _draw_placeholder_sprite(item_id, letter_glyph, idx, frame_b=True),
    )


def render_splash_abc() -> Image.Image:
    """Splash 200x200 para cambio a Modo Abecedario."""
    img, d = gg.new_canvas(EPD_W, EPD_H)
    d.rounded_rectangle([4, 4, EPD_W - 5, EPD_H - 5], radius=12, fill=WHITE, outline=BLACK, width=3)

    # 3 cubos A B C con sombra simple
    cubes = [("A", 26, 46), ("B", 80, 34), ("C", 134, 46)]
    size = 40
    f_cube = gg.find_bold_font(26)
    for ch, x0, y0 in cubes:
        d.rounded_rectangle([x0 + 3, y0 + 3, x0 + size + 3, y0 + size + 3], radius=6, fill=BLACK)
        d.rounded_rectangle([x0, y0, x0 + size, y0 + size], radius=6, fill=WHITE, outline=BLACK, width=3)
        bb = d.textbbox((0, 0), ch, font=f_cube)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text((x0 + (size - tw) // 2 - bb[0], y0 + (size - th) // 2 - bb[1]), ch, font=f_cube, fill=BLACK)

    d.line([(20, 108), (179, 108)], fill=BLACK, width=2)

    f_title = gg.find_bold_font(23)
    title = "ABECEDARIO"
    tb = d.textbbox((0, 0), title, font=f_title)
    d.text(((EPD_W - (tb[2] - tb[0])) // 2 - tb[0], 122 - tb[1]), title, font=f_title, fill=BLACK)

    f_sub = gg.find_bold_font(14)
    sub = "A · B · C · ... · Z"
    sb = d.textbbox((0, 0), sub, font=f_sub)
    d.text(((EPD_W - (sb[2] - sb[0])) // 2 - sb[0], 156 - sb[1]), sub, font=f_sub, fill=BLACK)

    return gg.threshold_1bit(img, cutoff=140)


def render_splash_animales() -> Image.Image:
    """Splash 200x200 para cambio a Modo Animales."""
    img, d = gg.new_canvas(EPD_W, EPD_H)
    d.rounded_rectangle([4, 4, EPD_W - 5, EPD_H - 5], radius=12, fill=WHITE, outline=BLACK, width=3)

    # Huella grande centrada
    # Almohadilla principal
    d.ellipse([72, 62, 128, 104], fill=BLACK)
    d.ellipse([80, 72, 120, 100], fill=BLACK)
    # 4 deditos superiores
    toes = [
        (56, 46, 74, 68),
        (76, 30, 96, 54),
        (104, 30, 124, 54),
        (126, 46, 144, 68),
    ]
    for box in toes:
        d.ellipse(list(box), fill=BLACK)

    d.line([(20, 114), (179, 114)], fill=BLACK, width=2)

    f_title = gg.find_bold_font(25)
    title = "ANIMALES"
    tb = d.textbbox((0, 0), title, font=f_title)
    d.text(((EPD_W - (tb[2] - tb[0])) // 2 - tb[0], 125 - tb[1]), title, font=f_title, fill=BLACK)

    f_sub = gg.find_bold_font(14)
    sub = "24 PERSONAJES"
    sb = d.textbbox((0, 0), sub, font=f_sub)
    d.text(((EPD_W - (sb[2] - sb[0])) // 2 - sb[0], 158 - sb[1]), sub, font=f_sub, fill=BLACK)

    return gg.threshold_1bit(img, cutoff=140)


def compose_abc_screen(
    index: int,
    total: int,
    badge: Image.Image,
    sprite: Image.Image,
    name_bmp: Image.Image,
    first_letter_box: Tuple[int, int] | None = None,
) -> Image.Image:
    """Compone pantalla simulada 200x200 para el modo Abecedario."""
    screen, d = gg.new_canvas(EPD_W, EPD_H)

    # Zona 1: Indicador compacto de pagina ABC (ej. "1/27")
    spacing = 6
    start_x = (EPD_W - (total - 1) * spacing) // 2
    for i in range(total):
        px = start_x + i * spacing
        py = 10
        if i == index:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=BLACK)
        else:
            d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=BLACK)

    d.line([(8, 20), (191, 20)], fill=BLACK, width=1)
    screen.paste(badge, (ABC_ZONE2A_X, ABC_ZONE2A_Y))
    screen.paste(sprite, (ABC_ZONE2B_X, ABC_ZONE2B_Y))
    d.line([(8, 154), (191, 154)], fill=BLACK, width=1)
    screen.paste(name_bmp, (0, gg.ZONE3_Y))
    if first_letter_box is not None:
        lx, lw = first_letter_box
        x0 = lx + 1
        x1 = lx + lw - 2
        if x1 < x0:
            x0, x1 = lx, lx + lw - 1
        d.line([(max(2, x0), 192), (min(EPD_W - 3, x1), 192)], fill=BLACK, width=1)
    return screen


def build_abc_preview_sheet(
    screens: List[Tuple[str, Image.Image, Image.Image]],
    splash_abc: Image.Image,
    splash_animales: Image.Image,
) -> None:
    cols = 2
    rows = len(screens) + 1
    pad = 16
    label_h = 20
    cell_w = EPD_W + pad * 2
    cell_h = EPD_H + label_h + pad

    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h + pad), (235, 235, 235))
    d = ImageDraw.Draw(sheet)
    font = gg.find_bold_font(12)

    for idx, (label, scr_a, scr_b) in enumerate(screens):
        for col, (tag, scr) in enumerate([("Frame A", scr_a), ("Frame B", scr_b)]):
            ox = col * cell_w + pad
            oy = idx * cell_h + pad
            d.text((ox, oy), f"{label} - {tag}", font=font, fill=(30, 30, 30))
            sheet.paste(scr.convert("RGB"), (ox, oy + label_h))
            d.rectangle([ox - 1, oy + label_h - 1, ox + EPD_W, oy + label_h + EPD_H], outline=(100, 100, 100))

    oy = len(screens) * cell_h + pad
    for col, (tag, scr) in enumerate([("SPLASH ABC", splash_abc), ("SPLASH ANIMALES", splash_animales)]):
        ox = col * cell_w + pad
        d.text((ox, oy), tag, font=font, fill=(30, 30, 30))
        sheet.paste(scr.convert("RGB"), (ox, oy + label_h))
        d.rectangle([ox - 1, oy + label_h - 1, ox + EPD_W, oy + label_h + EPD_H], outline=(100, 100, 100))

    OUT_PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_PREVIEW)


def main() -> int:
    OUT_HEADER.parent.mkdir(parents=True, exist_ok=True)

    blob = bytearray()
    entries_c: List[str] = []
    preview_screens: List[Tuple[str, Image.Image, Image.Image]] = []
    raw_total = 0

    def push_z(raw_bytes: bytes) -> Tuple[int, int]:
        nonlocal raw_total
        raw_total += len(raw_bytes)
        comp = zlib.compress(raw_bytes, level=9)
        off = len(blob)
        blob.extend(comp)
        return off, len(comp)

    for idx, (item_id, letter_glyph, word_upper, letter_keys, reused) in enumerate(ABC_ITEMS):
        badge = render_badge_bitmap(letter_glyph)
        spr_a, spr_b = load_abc_sprite_pair(item_id, letter_glyph, idx, reused=reused)
        name_bmp, letter_boxes = gg.render_name_bitmap(word_upper)

        assert len(letter_boxes) == len(letter_keys), (
            f"Desajuste de letras para {item_id}: {len(letter_boxes)} boxes vs {len(letter_keys)} keys"
        )

        bd_off, bd_len = push_z(gg.pack_1bit(badge))
        fa_off, fa_len = push_z(gg.pack_1bit(spr_a))
        fb_off, fb_len = push_z(gg.pack_1bit(spr_b))
        nm_off, nm_len = push_z(gg.pack_1bit(name_bmp))

        lx_vals = [str(b[0]) for b in letter_boxes] + ["0"] * (12 - len(letter_boxes))
        lw_vals = [str(b[1]) for b in letter_boxes] + ["0"] * (12 - len(letter_boxes))

        letter_audio = "/letters/ny.wav" if letter_glyph == "~" else f"/letters/{letter_glyph.lower()}.wav"
        name_audio = f"/names/{item_id}.wav"

        entries_c.append(
            f'    {{ "{item_id}", {bd_off}, {bd_len}, {fa_off}, {fa_len}, {fb_off}, {fb_len}, '
            f'{nm_off}, {nm_len}, "{letter_audio}", "{name_audio}", '
            f'{len(letter_boxes)}, {{ {", ".join(lx_vals)} }}, {{ {", ".join(lw_vals)} }}, "{letter_keys}" }},'
        )

        display_ch = "Ñ" if letter_glyph == "~" else letter_glyph
        scr_a = compose_abc_screen(idx, len(ABC_ITEMS), badge, spr_a, name_bmp, letter_boxes[0])
        scr_b = compose_abc_screen(idx, len(ABC_ITEMS), badge, spr_b, name_bmp, letter_boxes[0])
        preview_screens.append((f"{display_ch} - {word_upper}", scr_a, scr_b))

    splash_abc = render_splash_abc()
    splash_animales = render_splash_animales()
    sp_abc_off, sp_abc_len = push_z(gg.pack_1bit(splash_abc))
    sp_ani_off, sp_ani_len = push_z(gg.pack_1bit(splash_animales))
    z_array = gg.format_c_array("gfx_abc_z", bytes(blob))

    header_content = f"""#ifndef ABC_GFX_H
#define ABC_GFX_H

// ==============================================================================
// ARCHIVO GENERADO AUTOMATICAMENTE POR tools/generate_abc_graphics.py
// Bitmaps 1-bit comprimidos sin perdida con zlib (ROM miniz en ESP32-S3).
// SHOW_LOWERCASE_BADGE = {"true" if SHOW_LOWERCASE_BADGE else "false"}
// ==============================================================================

#include <stdint.h>
#ifdef ARDUINO
#include <pgmspace.h>
#else
#ifndef PROGMEM
#define PROGMEM
#endif
#endif

#define ABC_ZONE2A_X        {ABC_ZONE2A_X}
#define ABC_ZONE2A_Y        {ABC_ZONE2A_Y}
#define ABC_ZONE2A_W        {ABC_ZONE2A_W}
#define ABC_ZONE2A_H        {ABC_ZONE2A_H}
#define ABC_ZONE2A_BYTES    ({ABC_ZONE2A_W} * {ABC_ZONE2A_H} / 8)

#define ABC_ZONE2B_X        {ABC_ZONE2B_X}
#define ABC_ZONE2B_Y        {ABC_ZONE2B_Y}
#define ABC_ZONE2B_W        {ABC_ZONE2B_W}
#define ABC_ZONE2B_H        {ABC_ZONE2B_H}
#define ABC_ZONE2B_BYTES    ({ABC_ZONE2B_W} * {ABC_ZONE2B_H} / 8)

#define ABC_BADGE_INV_X     {ABC_BADGE_INV_X}
#define ABC_BADGE_INV_Y     {ABC_BADGE_INV_Y}
#define ABC_BADGE_INV_W     {ABC_BADGE_INV_W}
#define ABC_BADGE_INV_H     {ABC_BADGE_INV_H}

#define GFX_SPLASH_ABC_Z_OFF      {sp_abc_off}U
#define GFX_SPLASH_ABC_Z_LEN      {sp_abc_len}U
#define GFX_SPLASH_ANIMALES_Z_OFF {sp_ani_off}U
#define GFX_SPLASH_ANIMALES_Z_LEN {sp_ani_len}U

typedef struct {{
    const char* id;
    uint32_t badge_off;
    uint16_t badge_len;
    uint32_t fa_off;
    uint16_t fa_len;
    uint32_t fb_off;
    uint16_t fb_len;
    uint32_t name_off;
    uint16_t name_len;
    const char* letter_audio;    // ej. "/letters/a.wav" o "/letters/ny.wav"
    const char* name_audio;      // ej. "/names/avion.wav"
    uint8_t letter_count;        // Cantidad de letras en la palabra
    uint8_t letter_x[12];        // Posicion X de cada letra en Zona 3
    uint8_t letter_w[12];        // Ancho de cada letra en Zona 3
    const char* letter_keys;     // Letras ASCII para /letters/<c>.wav ('~' -> ny.wav)
}} AbcAsset;

{z_array}

static const uint8_t ABC_COUNT = {len(ABC_ITEMS)};

static const AbcAsset ABC_ITEMS[ABC_COUNT] = {{
{chr(10).join(entries_c)}
}};

#endif // ABC_GFX_H
"""
    OUT_HEADER.write_text(header_content, encoding="utf-8")
    build_abc_preview_sheet(preview_screens, splash_abc, splash_animales)

    print(f"[OK] Generado: {OUT_HEADER} ({len(blob)/1024:.1f} KB zlib vs {raw_total/1024:.1f} KB raw, {len(ABC_ITEMS)} items)")
    print(f"[OK] Preview:  {OUT_PREVIEW}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
