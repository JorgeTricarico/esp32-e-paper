#!/usr/bin/env python3
"""
Generador automatizado de graficos 1-bit para el Modo Numeros (1 al 30)
Propuesta C: Cajon horizontal 2x5 Ten-Frame + capsula grande 10+U / 20+U.
Placa objetivo: Waveshare ESP32-S3-ePaper-1.54 (200x200 px, 1-bit B/N).

Genera:
  - src/assets/num_gfx.h
  - tools/preview_num_sheet.png

Uso:
  python tools/generate_num_graphics.py
"""

from __future__ import annotations

import math
import sys
import zlib
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
OUT_HEADER = ROOT_DIR / "src" / "assets" / "num_gfx.h"
OUT_PREVIEW = TOOLS_DIR / "preview_num_sheet.png"

S = 4  # 4x supersampling
WHITE = 255
BLACK = 0

EPD_W = 200
EPD_H = 200

NUM_DIGIT_W = 40
NUM_DIGIT_H = 64

NUM_DIGIT_SM_W = 32
NUM_DIGIT_SM_H = 48

NUM_APPLE_BIG_W = 32
NUM_APPLE_BIG_H = 30

NUM_APPLE_SM_W = 24
NUM_APPLE_SM_H = 24

NUM_CRATE_W = 96
NUM_CRATE_H = 36

NUM_PILL_GLYPH_W = 16
NUM_PILL_GLYPH_H = 20

NUM_NAME_W = 200
NUM_NAME_H = 36

NUM_WORDS_30: List[str] = [
    "UNO", "DOS", "TRES", "CUATRO", "CINCO",
    "SEIS", "SIETE", "OCHO", "NUEVE", "DIEZ",
    "ONCE", "DOCE", "TRECE", "CATORCE", "QUINCE",
    "DIECISÉIS", "DIECISIETE", "DIECIOCHO", "DIECINUEVE", "VEINTE",
    "VEINTIUNO", "VEINTIDÓS", "VEINTITRÉS", "VEINTICUATRO", "VEINTICINCO",
    "VEINTISÉIS", "VEINTISIETE", "VEINTIOCHO", "VEINTINUEVE", "TREINTA",
]

PILL_CHARS = "0123456789+"


def load_font(candidates: List[str], size: int) -> ImageFont.FreeTypeFont:
    for path in candidates:
        p = Path(path)
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def comic_font(size: int) -> ImageFont.FreeTypeFont:
    return load_font([
        r"C:\Windows\Fonts\comicbd.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ], size)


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


def render_digit_outlined(digit: int, w_px: int, h_px: int, font_px: int) -> Image.Image:
    img, d = new_hi(w_px, h_px)
    s = str(digit)
    font = comic_font(font_px * S)
    bb = d.textbbox((0, 0), s, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = (w_px * S - tw) / 2.0 - bb[0] - 1.1 * S
    ty = (h_px * S - th) / 2.0 - bb[1] - 1.1 * S
    sw = max(2, int((font_px / 20.0) * S))
    off = max(2, int((font_px / 17.0) * S))
    d.text((tx + off, ty + off), s, font=font, fill=BLACK, stroke_width=sw, stroke_fill=BLACK)
    d.text((tx, ty), s, font=font, fill=WHITE, stroke_width=sw, stroke_fill=BLACK)
    return downsample_1bit(img, cutoff=150)


def render_apple(w_px: int, h_px: int, state: str) -> Image.Image:
    """Manzana ilustrada 1-bit en 3 estados: 'dim', 'idle', 'act'."""
    img, d = new_hi(w_px, h_px)
    W, H = w_px * S, h_px * S
    size = min(W, H)
    cx = W * 0.50
    cy = H * (0.58 if state != "act" else 0.56)
    r = size * (0.32 if state != "act" else 0.27)
    lw = max(3, int((1.0 if state == "dim" else (1.7 if state == "act" else 1.45)) * S))

    if state == "act":
        hr = size * 0.45
        d.ellipse([cx - hr, H * 0.50 - hr, cx + hr, H * 0.50 + hr],
                  fill=WHITE, outline=BLACK, width=max(4, int(1.5 * S)))

    d.ellipse([cx - r * 1.12, cy - r * 0.84, cx + r * 0.25, cy + r * 0.94], fill=WHITE, outline=BLACK, width=lw)
    d.ellipse([cx - r * 0.25, cy - r * 0.84, cx + r * 1.12, cy + r * 0.94], fill=WHITE, outline=BLACK, width=lw)
    d.ellipse([cx - r * 0.90, cy - r * 0.68, cx + r * 0.90, cy + r * 0.78], fill=WHITE)
    d.arc([cx - r * 0.36, cy - r * 0.92, cx + r * 0.36, cy - r * 0.40], start=20, end=160, fill=BLACK, width=lw)

    if state != "dim":
        d.arc([cx - r * 0.82, cy - r * 0.50, cx - r * 0.16, cy + r * 0.34],
              start=132, end=232, fill=BLACK, width=max(3, int(1.05 * S)))

    if state == "act":
        d.arc([cx + r * 0.05, cy - r * 0.35, cx + r * 0.86, cy + r * 0.62],
              start=340, end=85, fill=BLACK, width=max(3, int(1.1 * S)))

    d.line([(cx, cy - r * 0.75), (cx + r * 0.08, cy - r * 1.24)], fill=BLACK, width=lw)
    leaf = [
        (cx + r * 0.08, cy - r * 1.06),
        (cx + r * 0.55, cy - r * 1.42),
        (cx + r * 0.95, cy - r * 1.12),
        (cx + r * 0.50, cy - r * 0.86),
    ]
    d.polygon(leaf, fill=BLACK if state == "act" else WHITE, outline=BLACK)
    d.line(leaf + [leaf[0]], fill=BLACK, width=max(3, int(1.05 * S)))

    if state == "dim":
        px = img.load()
        for y in range(0, img.height, 2 * S):
            for x in range(0, img.width, 2 * S):
                for dy in range(S):
                    for dx in range(S):
                        if x + dx < img.width and y + dy < img.height:
                            px[x + dx, y + dy] = WHITE

    return downsample_1bit(img, cutoff=155)


def draw_mini_apple(d: ImageDraw.ImageDraw, cx: float, cy: float, rx: float, ry: float,
                    lw: int, filled: bool = False) -> None:
    fill_col = BLACK if filled else WHITE
    d.ellipse([cx - rx * 1.06, cy - ry * 0.85, cx + rx * 0.25, cy + ry * 0.95], fill=fill_col, outline=BLACK, width=lw)
    d.ellipse([cx - rx * 0.25, cy - ry * 0.85, cx + rx * 1.06, cy + ry * 0.95], fill=fill_col, outline=BLACK, width=lw)
    d.ellipse([cx - rx * 0.80, cy - ry * 0.66, cx + rx * 0.80, cy + ry * 0.78], fill=fill_col)

    if not filled:
        d.arc([cx - rx * 0.36, cy - ry * 0.95, cx + rx * 0.36, cy - ry * 0.38],
              start=20, end=160, fill=BLACK, width=max(2, lw - 1))
    else:
        d.ellipse([cx - rx * 0.58, cy - ry * 0.36, cx - rx * 0.14, cy + ry * 0.12], fill=WHITE)

    d.line([(cx, cy - ry * 0.76), (cx + rx * 0.16, cy - ry * 1.32)], fill=BLACK, width=max(2, lw))


def render_crate_10(active: bool) -> Image.Image:
    """Cajon horizontal 2x5 Ten-Frame (96x36 px) con chapita '10' y 10 manzanitas."""
    w_px, h_px = NUM_CRATE_W, NUM_CRATE_H
    img, d = new_hi(w_px, h_px)
    W, H = w_px * S, h_px * S
    lw = max(4, int((1.7 if active else 1.4) * S))

    pad = int(1.5 * S)
    d.rounded_rectangle([pad, pad, W - pad, H - pad], radius=int(4.5 * S),
                        fill=WHITE, outline=BLACK, width=lw)

    # Manijita recortada tipo cajon de verduleria en el borde derecho
    hx = W - pad - int(2.8 * S)
    d.rounded_rectangle([hx - int(1.4 * S), H * 0.34, hx + int(1.4 * S), H * 0.66],
                        radius=int(1.2 * S), fill=WHITE, outline=BLACK, width=int(0.95 * S))

    # Chapita "10" a la izquierda (x = 0..22)
    div_x = int(22 * S)
    d.rectangle([pad + S, pad + S, div_x, H - pad - S], fill=BLACK if active else WHITE)
    d.line([(div_x, pad), (div_x, H - pad)], fill=BLACK, width=lw)
    if not active:
        for ny in [pad + 4 * S, H - pad - 4 * S]:
            d.ellipse([pad + 2.8 * S, ny - 0.9 * S, pad + 4.6 * S, ny + 0.9 * S], fill=BLACK)

    f10 = comic_font(int(13 * S))
    bb = d.textbbox((0, 0), "10", font=f10)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((pad + div_x - tw) / 2.0 - bb[0] + 0.2 * S, (H - th) / 2.0 - bb[1] - 0.5 * S),
           "10", font=f10, fill=WHITE if active else BLACK)

    # Ten-Frame 2x5 = 10 manzanas limpias
    gx0 = div_x + int(3.0 * S)
    gx1 = W - pad - int(5.5 * S)
    gy0 = pad + int(3.2 * S)
    gy1 = H - pad - int(2.4 * S)
    cw = (gx1 - gx0) / 5.0
    ch = (gy1 - gy0) / 2.0

    mid_y = (gy0 + gy1) / 2.0
    d.line([(div_x + 2 * S, mid_y), (gx1 + 1 * S, mid_y)], fill=BLACK, width=int(0.65 * S))

    for row in range(2):
        for col in range(5):
            ax = gx0 + cw * (col + 0.5)
            ay = gy0 + ch * (row + 0.56)
            draw_mini_apple(d, ax, ay, rx=4.7 * S, ry=4.1 * S,
                            lw=int((1.45 if active else 1.15) * S), filled=active)

    return downsample_1bit(img, cutoff=155)


def render_pill_glyph(ch: str) -> Tuple[Image.Image, int]:
    """Glifo 16x20 Comic Bold para la capsula '10 + 4' / '20 + 4' + su ancho visual."""
    img, d = new_hi(NUM_PILL_GLYPH_W, NUM_PILL_GLYPH_H)
    font = comic_font(16 * S)
    bb = d.textbbox((0, 0), ch, font=font)
    gw = bb[2] - bb[0]
    gh = bb[3] - bb[1]
    # Alinear horizontalmente cerca de x=1 px para componer con avance exacto
    tx = 1 * S - bb[0]
    ty = (NUM_PILL_GLYPH_H * S - gh) / 2.0 - bb[1] - 0.5 * S
    d.text((tx, ty), ch, font=font, fill=BLACK)
    bin_img = downsample_1bit(img, cutoff=145)
    vis_w = max(6, min(15, int(math.ceil(gw / float(S))) + 2))
    return bin_img, vis_w


def render_name_banner(word: str) -> Image.Image:
    img, d = new_hi(NUM_NAME_W, NUM_NAME_H)
    fsize = 22 if len(word) <= 8 else (19 if len(word) <= 10 else 17)
    font = label_font(fsize * S)
    bb = d.textbbox((0, 0), word, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = (NUM_NAME_W * S - tw) / 2.0 - bb[0]
    ty = (NUM_NAME_H * S - th) / 2.0 - bb[1]
    d.text((tx, ty), word, font=font, fill=BLACK)
    return downsample_1bit(img, cutoff=145)


def render_splash_numeros() -> Image.Image:
    img, d = new_hi(EPD_W, EPD_H)
    W = EPD_W * S
    lw = 3 * S

    d.rounded_rectangle([8 * S, 8 * S, 192 * S, 192 * S], radius=14 * S, fill=WHITE, outline=BLACK, width=lw)
    d.rounded_rectangle([13 * S, 13 * S, 187 * S, 187 * S], radius=11 * S, fill=WHITE, outline=BLACK, width=S)

    f_top = label_font(15 * S)
    bb = d.textbbox((0, 0), "MODO", font=f_top)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 22 * S - bb[1]), "MODO", font=f_top, fill=BLACK)

    f_big = comic_font(44 * S)
    txt = "1 2 3"
    bb = d.textbbox((0, 0), txt, font=f_big)
    tx = (W - (bb[2] - bb[0])) / 2 - bb[0]
    ty = 56 * S - bb[1]
    d.text((tx + 3 * S, ty + 3 * S), txt, font=f_big, fill=BLACK, stroke_width=2 * S, stroke_fill=BLACK)
    d.text((tx, ty), txt, font=f_big, fill=WHITE, stroke_width=int(2.4 * S), stroke_fill=BLACK)

    apple_hi = render_apple(28, 28, "idle").resize((28 * S, 28 * S), Image.Resampling.NEAREST)
    for ax in [48, 86, 124]:
        img.paste(apple_hi, (ax * S, 114 * S))

    f_bot = label_font(22 * S)
    bot = "NÚMEROS"
    bb = d.textbbox((0, 0), bot, font=f_bot)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], 154 * S - bb[1]), bot, font=f_bot, fill=BLACK)

    return downsample_1bit(img, cutoff=150)


def _paste_transparent(canvas: Image.Image, sprite: Image.Image, x: int, y: int) -> None:
    cpx = canvas.load()
    spx = sprite.load()
    for sy in range(sprite.height):
        dy = y + sy
        if dy < 0 or dy >= canvas.height:
            continue
        for sx in range(sprite.width):
            dx = x + sx
            if dx < 0 or dx >= canvas.width:
                continue
            if spx[sx, sy] < 128:
                cpx[dx, dy] = BLACK


def _compose_preview_screen(num_val: int, active: bool,
                            digits_big, digits_sm,
                            apples_big, apples_sm,
                            crate_idle, crate_act,
                            pill_glyphs, pill_widths,
                            name_imgs) -> Image.Image:
    """Replica exacta de drawNumScreen en C++ para verificar visualmente 4, 14, 24, 29, 30."""
    c = Image.new("L", (200, 200), WHITE)
    d = ImageDraw.Draw(c)
    # Header simplificado
    d.rectangle([0, 18, (num_val * 200) // 30 - 1, 19], fill=BLACK)
    d.line([(0, 20), (199, 20)], fill=BLACK)

    tens = num_val // 10
    units = num_val % 10

    if num_val <= 10:
        if num_val < 10:
            _paste_transparent(c, digits_big[num_val], 20, 52)
        else:
            _paste_transparent(c, digits_big[1], 2, 52)
            _paste_transparent(c, digits_big[0], 38, 52)
        for y in range(26, 149, 4):
            c.putpixel((81, y), BLACK)
        rows = (num_val + 1) // 2
        spacing_y = 25 if rows >= 5 else 27
        total_h = (rows - 1) * spacing_y + NUM_APPLE_BIG_H
        y0 = max(22, 22 + (130 - total_h) // 2)
        for i in range(num_val):
            sp = apples_big["act" if active else "idle"]
            _paste_transparent(c, sp, 96 + (i & 1) * 46, y0 + (i >> 1) * spacing_y)
    else:
        _paste_transparent(c, digits_sm[tens], 10, 23)
        _paste_transparent(c, digits_sm[units], 40, 23)
        # Capsula grande
        if num_val == 30:
            pill_txt = "10+10+10"
            px, py, pw, ph = 82, 33, 112, 28
        elif units == 0:
            pill_txt = "10 + 10"
            px, py, pw, ph = 84, 32, 108, 30
        else:
            pill_txt = f"{tens * 10} + {units}"
            px, py, pw, ph = 84, 32, 108, 30

        d.rounded_rectangle([px, py, px + pw - 1, py + ph - 1], radius=8,
                            fill=BLACK if active else WHITE, outline=BLACK, width=2)
        total_tw = sum(5 if ch == " " else pill_widths[PILL_CHARS.index(ch)] for ch in pill_txt)
        tx = px + (pw - total_tw) // 2
        ty = py + (ph - NUM_PILL_GLYPH_H) // 2
        for ch in pill_txt:
            if ch == " ":
                tx += 5
                continue
            idx = PILL_CHARS.index(ch)
            g = pill_glyphs[idx]
            gpx = g.load()
            cpx = c.load()
            for gy in range(NUM_PILL_GLYPH_H):
                for gx in range(NUM_PILL_GLYPH_W):
                    if gpx[gx, gy] < 128:
                        cpx[tx + gx, ty + gy] = WHITE if active else BLACK
            tx += pill_widths[idx]

        for x in range(10, 190, 4):
            c.putpixel((x, 73), BLACK)

        crate_sp = crate_act if active else crate_idle
        apple_sp = apples_sm["act" if active else "idle"]
        if num_val == 20:
            _paste_transparent(c, crate_sp, 3, 96)
            _paste_transparent(c, crate_sp, 101, 96)
        elif num_val == 30:
            _paste_transparent(c, crate_sp, 3, 77)
            _paste_transparent(c, crate_sp, 101, 77)
            _paste_transparent(c, crate_sp, 52, 116)
        else:
            if tens == 1:
                _paste_transparent(c, crate_sp, 6, 96)
            else:
                _paste_transparent(c, crate_sp, 6, 77)
                _paste_transparent(c, crate_sp, 6, 116)
            for y in range(79, 150, 4):
                c.putpixel((107, y), BLACK)
            if units <= 4:
                cols, dx, dy = 2, 34, 32
            elif units <= 6:
                cols, dx, dy = 3, 27, 32
            else:
                cols, dx, dy = 3, 27, 25
            rows = (units + cols - 1) // cols
            grid_w = (cols - 1) * dx + NUM_APPLE_SM_W
            grid_h = (rows - 1) * dy + NUM_APPLE_SM_H
            x0 = 112 + max(0, (86 - grid_w) // 2)
            y0 = 77 + max(0, (75 - grid_h) // 2)
            for i in range(units):
                _paste_transparent(c, apple_sp, x0 + (i % cols) * dx, y0 + (i // cols) * dy)

    d.line([(16, 155), (183, 155)], fill=BLACK)
    c.paste(name_imgs[num_val - 1], (0, 160))
    return c


def main() -> int:
    OUT_HEADER.parent.mkdir(parents=True, exist_ok=True)
    blob = bytearray()
    raw_total = 0

    def push_z(raw_bytes: bytes) -> Tuple[int, int]:
        nonlocal raw_total
        raw_total += len(raw_bytes)
        comp = zlib.compress(raw_bytes, level=9)
        off = len(blob)
        blob.extend(comp)
        return off, len(comp)

    def ref_str(off_len: Tuple[int, int]) -> str:
        return f"{{ {off_len[0]}U, {off_len[1]}U }}"

    digits_big = []
    digits_sm = []
    digit_refs = []
    digit_sm_refs = []
    for dig in range(10):
        im_b = render_digit_outlined(dig, NUM_DIGIT_W, NUM_DIGIT_H, 44)
        digits_big.append(im_b)
        digit_refs.append(ref_str(push_z(pack_1bit(im_b))))

        im_s = render_digit_outlined(dig, NUM_DIGIT_SM_W, NUM_DIGIT_SM_H, 34)
        digits_sm.append(im_s)
        digit_sm_refs.append(ref_str(push_z(pack_1bit(im_s))))

    apple_imgs = {}
    apple_defs = []
    for sz_tag, w, h in [("big", NUM_APPLE_BIG_W, NUM_APPLE_BIG_H), ("sm", NUM_APPLE_SM_W, NUM_APPLE_SM_H)]:
        apple_imgs[sz_tag] = {}
        for st in ["dim", "idle", "act"]:
            im = render_apple(w, h, st)
            apple_imgs[sz_tag][st] = im
            ao, al = push_z(pack_1bit(im))
            macro_base = f"NUM_APPLE_{sz_tag.upper()}_{st.upper()}_Z"
            apple_defs.append(f"#define {macro_base}_OFF {ao}U\n#define {macro_base}_LEN {al}U")

    crate_idle = render_crate_10(False)
    crate_act = render_crate_10(True)
    crate_defs = []
    for tag, im in [("idle", crate_idle), ("act", crate_act)]:
        co, cl = push_z(pack_1bit(im))
        macro_base = f"NUM_CRATE_{tag.upper()}_Z"
        crate_defs.append(f"#define {macro_base}_OFF {co}U\n#define {macro_base}_LEN {cl}U")

    pill_glyphs = []
    pill_widths = []
    pill_refs = []
    for idx, ch in enumerate(PILL_CHARS):
        im, vw = render_pill_glyph(ch)
        pill_glyphs.append(im)
        pill_widths.append(vw)
        pill_refs.append(ref_str(push_z(pack_1bit(im))))

    name_imgs = []
    name_entries = []
    for idx, word in enumerate(NUM_WORDS_30, start=1):
        im = render_name_banner(word)
        name_imgs.append(im)
        no, nl = push_z(pack_1bit(im))
        name_entries.append(f"    {{ {no}U, {nl}U }}, // {idx}: {word}")

    splash_im = render_splash_numeros()
    sp_off, sp_len = push_z(pack_1bit(splash_im))

    digit_table = ", ".join(digit_refs)
    digit_sm_table = ", ".join(digit_sm_refs)
    pill_table = ", ".join(pill_refs)
    pill_w_table = ", ".join(str(w) for w in pill_widths)
    z_array = format_c_array("gfx_num_z", bytes(blob))

    header = f"""#ifndef NUM_GFX_H
#define NUM_GFX_H

// ==============================================================================
// ARCHIVO GENERADO AUTOMATICAMENTE POR tools/generate_num_graphics.py
// Modo Numeros (1 al 30) - Propuesta C: Cajon Ten-Frame 2x5 + capsula 10+U/20+U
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

#define NUM_COUNT          30
#define NUM_DIGIT_W        {NUM_DIGIT_W}
#define NUM_DIGIT_H        {NUM_DIGIT_H}
#define NUM_DIGIT_SM_W     {NUM_DIGIT_SM_W}
#define NUM_DIGIT_SM_H     {NUM_DIGIT_SM_H}
#define NUM_APPLE_BIG_W    {NUM_APPLE_BIG_W}
#define NUM_APPLE_BIG_H    {NUM_APPLE_BIG_H}
#define NUM_APPLE_SM_W     {NUM_APPLE_SM_W}
#define NUM_APPLE_SM_H     {NUM_APPLE_SM_H}
#define NUM_CRATE_W        {NUM_CRATE_W}
#define NUM_CRATE_H        {NUM_CRATE_H}
#define NUM_PILL_GLYPH_W   {NUM_PILL_GLYPH_W}
#define NUM_PILL_GLYPH_H   {NUM_PILL_GLYPH_H}
#define NUM_NAME_W         {NUM_NAME_W}
#define NUM_NAME_H         {NUM_NAME_H}

#define GFX_SPLASH_NUMEROS_Z_OFF {sp_off}U
#define GFX_SPLASH_NUMEROS_Z_LEN {sp_len}U

{chr(10).join(apple_defs)}
{chr(10).join(crate_defs)}

typedef struct {{
    uint32_t off;
    uint16_t len;
}} NumGfxRef;

{z_array}

static const NumGfxRef NUM_DIGITS[10] = {{
    {digit_table}
}};

static const NumGfxRef NUM_DIGITS_SM[10] = {{
    {digit_sm_table}
}};

// Indices 0..9 = '0'..'9', indice 10 = '+'
static const NumGfxRef NUM_PILL_GLYPHS[11] = {{
    {pill_table}
}};

static const uint8_t NUM_PILL_CHAR_W[11] = {{
    {pill_w_table}
}};

static const NumGfxRef NUM_NAMES[NUM_COUNT] = {{
{chr(10).join(name_entries)}
}};

#endif // NUM_GFX_H
"""
    OUT_HEADER.write_text(header, encoding="utf-8")

    # Preview visual compuesto con pantallas reales 200x200: 4, 14, 24 (activo), 29, 30
    cases = [(4, False), (14, False), (24, True), (29, False), (30, False)]
    sheet = Image.new("L", (len(cases) * 212 + 12, 224), 220)
    for idx, (nv, act) in enumerate(cases):
        scr = _compose_preview_screen(
            nv, act, digits_big, digits_sm,
            apple_imgs["big"], apple_imgs["sm"],
            crate_idle, crate_act,
            pill_glyphs, pill_widths, name_imgs,
        )
        sheet.paste(scr, (12 + idx * 212, 12))
    sheet.save(OUT_PREVIEW)

    print(f"[OK] Generado {OUT_HEADER} ({len(blob) / 1024:.1f} KB zlib vs {raw_total / 1024:.1f} KB raw PROGMEM) y {OUT_PREVIEW}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
