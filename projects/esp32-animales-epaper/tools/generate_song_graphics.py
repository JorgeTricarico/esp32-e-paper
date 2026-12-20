#!/usr/bin/env python3
"""
Generador automatizado de graficos 1-bit para el Modo 4: Canciones (8 canciones).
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
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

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

SONGS_CONFIG: List[Tuple[str, str]] = [
    ("lechuza", "LA LECHUZA"),
    ("golpeteo", "GOLPETEO"),
    ("boton", "DEBAJO DE UN BOTÓN"),
    ("cucu", "CUCÚ LA RANA"),
    ("barquito", "EL BARQUITO"),
    ("tapita", "BRUJITA TAPITA"),
    ("sol", "SOL SOLECITO"),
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


def make_lyric_panel(part_idx: int, lines: List[str]) -> Image.Image:
    """Genera un panel 200x52 1-bit con barra de 4 tramos arriba + 2-3 lineas nitidas."""
    img, d = new_hi(SONG_LYRIC_W, SONG_LYRIC_H)

    # Barra de progreso 4 partes en y = 2..5 px (3 px de alto, nitida y con aire hacia texto)
    seg_gap = 4 * S
    margin_x = 12 * S
    total_w = (SONG_LYRIC_W * S) - 2 * margin_x - 3 * seg_gap
    seg_w = total_w / 4.0
    for i in range(4):
        x0 = margin_x + i * (seg_w + seg_gap)
        x1 = x0 + seg_w
        if i <= part_idx:
            d.rounded_rectangle([x0, 2 * S, x1, 5 * S], radius=1.5 * S, fill=BLACK)
        else:
            d.rounded_rectangle([x0, 2 * S, x1, 5 * S], radius=1.5 * S, fill=WHITE, outline=BLACK, width=S)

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
    items: List[Tuple[str, List[Image.Image], Image.Image, List[Image.Image]]],
    lbl_f,
) -> Image.Image:
    # 5 columnas x N filas: [Idle (Stage0 + Title)] + [Part0..Part3 (Stage_k + Lyric_k)]
    col_w = 204
    row_h = 192
    w = 5 * col_w + 16
    h = len(items) * row_h + 16
    sheet = Image.new("L", (w, h), 235)
    sd = ImageDraw.Draw(sheet)

    for r, (sid, stages, title_img, lyric_imgs) in enumerate(items):
        y_base = 8 + r * row_h
        cols = [
            (f"{sid} IDLE", stages[0], title_img),
        ] + [
            (f"{sid} P{st}", stages[st], lyric_imgs[st])
            for st in range(4)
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


def main() -> int:
    OUT_DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_HEADER.parent.mkdir(parents=True, exist_ok=True)
    cleanup_obsolete_bins()

    if not MANIFEST_PATH.exists():
        print(f"[ERR] Falta {MANIFEST_PATH}. Ejecuta primero tools/prepare_songs.py")
        return 1
    manifest_list: List[Dict[str, Any]] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_by_id: Dict[str, Dict[str, Any]] = {m["id"]: m for m in manifest_list}

    arrays_c: List[str] = []
    entries_c: List[str] = []

    splash_img = make_splash_canciones()
    arrays_c.append(format_c_array("gfx_splash_canciones", pack_1bit(splash_img)))

    lbl_f = label_font(10)
    rendered_rows: List[Tuple[str, List[Image.Image], Image.Image, List[Image.Image]]] = []

    for sid, title in SONGS_CONFIG:
        if sid not in manifest_by_id:
            print(f"[ERR] '{sid}' no esta en {MANIFEST_PATH}")
            return 1
        meta = manifest_by_id[sid]

        for st in range(4):
            p = SRC_SCENES_DIR / f"{sid}_{st}.png"
            if not p.exists():
                print(f"[ERR] Falta ilustracion fuente: {p}")
                return 1

        crop_box = compute_shared_crop_box(sid)
        stages_imgs: List[Image.Image] = []
        for st in range(4):
            p = SRC_SCENES_DIR / f"{sid}_{st}.png"
            bin_img = convert_scene_to_1bit(p, crop_box)
            raw_bin = pack_1bit(bin_img)
            assert len(raw_bin) == 3200
            (OUT_DATA_DIR / f"{sid}_{st}.bin").write_bytes(raw_bin)
            ink_pct = 100.0 * sum(1 for v in bin_img.getdata() if v == 0) / float(SONG_STAGE_W * SONG_STAGE_H)
            print(f"  [GFX] {sid}_{st}.bin -> tinta negra={ink_pct:4.1f}%", flush=True)
            stages_imgs.append(bin_img)

        # Empaquetar 4 paneles de letra 200x52 (4 x 1300 B = 5200 B)
        lyric_imgs: List[Image.Image] = []
        lyric_blob = bytearray()
        for part_idx in range(4):
            part = meta["parts"][part_idx]
            lp_img = make_lyric_panel(part_idx, part["lines"])
            lp_bin = pack_1bit(lp_img)
            assert len(lp_bin) == 1300
            lyric_blob.extend(lp_bin)
            lyric_imgs.append(lp_img)
        (OUT_DATA_DIR / f"{sid}_l.bin").write_bytes(bytes(lyric_blob))

        title_img = make_idle_title_panel(title)
        title_bin = pack_1bit(title_img)
        assert len(title_bin) == 1300
        arrays_c.append(format_c_array(f"gfx_song_{sid}_title", title_bin))

        cues = [int(x) for x in meta["cue_pct"]]
        assert len(cues) == 4
        cue_str = ", ".join(str(c) for c in cues)
        entries_c.append(
            f'    {{ "{sid}", gfx_song_{sid}_title, "/songs/{sid}_v.adp", "/songs/{sid}_l.bin", {{ {cue_str} }} }},'
        )
        rendered_rows.append((sid, stages_imgs, title_img, lyric_imgs))

    p1 = build_part_sheet(rendered_rows[:4], lbl_f)
    p2 = build_part_sheet(rendered_rows[4:], lbl_f)
    p1.save(OUT_PREVIEW_1)
    p2.save(OUT_PREVIEW_2)

    full = Image.new("L", (p1.width, p1.height + p2.height + 220), 235)
    full.paste(p1, (0, 0))
    full.paste(p2, (0, p1.height))
    full.paste(splash_img, (8, p1.height + p2.height + 8))
    full.save(OUT_PREVIEW)

    header = f"""#ifndef SONGS_GFX_H
#define SONGS_GFX_H

// ==============================================================================
// ARCHIVO GENERADO AUTOMATICAMENTE POR tools/generate_song_graphics.py
// Modo 4: Canciones infantiles (8 canciones x 4 etapas + letras sincronizadas)
// ==============================================================================

#include <stdint.h>
#ifdef ARDUINO
#include <pgmspace.h>
#else
#ifndef PROGMEM
#define PROGMEM
#endif
#endif

#define SONG_COUNT       {len(SONGS_CONFIG)}
#define SONG_STAGE_W     {SONG_STAGE_W}
#define SONG_STAGE_H     {SONG_STAGE_H}
#define SONG_STAGE_Y     {SONG_STAGE_Y}
#define SONG_STAGE_BYTES {(SONG_STAGE_W // 8) * SONG_STAGE_H}
#define SONG_LYRIC_W     {SONG_LYRIC_W}
#define SONG_LYRIC_H     {SONG_LYRIC_H}
#define SONG_LYRIC_Y     {SONG_LYRIC_Y}
#define SONG_LYRIC_BYTES {(SONG_LYRIC_W // 8) * SONG_LYRIC_H}

typedef struct {{
    const char *id;
    const uint8_t *title_bitmap; // {SONG_LYRIC_W}x{SONG_LYRIC_H} ({(SONG_LYRIC_W // 8) * SONG_LYRIC_H} B)
    const char *vocal_path;      // "/songs/<id>_v.adp"
    const char *lyrics_path;     // "/songs/<id>_l.bin" (4 x {(SONG_LYRIC_W // 8) * SONG_LYRIC_H} B = 5200 B)
    uint8_t cue_pct[4];
}} SongAsset;

{chr(10).join(arrays_c)}

static const SongAsset SONGS[SONG_COUNT] = {{
{chr(10).join(entries_c)}
}};

#endif // SONGS_GFX_H
"""
    OUT_HEADER.write_text(header, encoding="utf-8")
    print(f"\n[OK] Header generado en {OUT_HEADER}")
    print(f"[OK] Hojas visuales: {OUT_PREVIEW_1}, {OUT_PREVIEW_2}, {OUT_PREVIEW}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
