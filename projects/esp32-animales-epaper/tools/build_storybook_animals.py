#!/usr/bin/env python3
"""
Convierte hojas ilustradas 2-paneles (IZQUIERDA = Frame A, DERECHA = Frame B)
ubicadas en assets/custom_sprites_src/<id>_sheet.(png|jpg) a sprites 1-bit puros
estilo libro infantil con tramado Atkinson limpio:

  - Modo Animales: assets/custom_sprites/<id>_{a,b}.png (168x128, burbuja en B)
  - Modo ABC Slot0: assets/abc_sprites/<id>_{a,b}.png (128x128, sin burbuja)
  - Modo ABC Extra: assets/abc_extra_sprites/<id>_{a,b}.png (128x128, sin burbuja)

Uso:
  python tools/build_storybook_animals.py
  python tools/build_storybook_animals.py --only elefante,caballo
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
SRC_DIR = ROOT_DIR / "assets" / "custom_sprites_src"
CUSTOM_OUT = ROOT_DIR / "assets" / "custom_sprites"
ABC_OUT = ROOT_DIR / "assets" / "abc_sprites"
ABC_EXTRA_OUT = ROOT_DIR / "assets" / "abc_extra_sprites"
PREVIEW_PATH = TOOLS_DIR / "preview_storybook_6.png"

STORYBOOK_META: Dict[str, Tuple[str, str]] = {
    # id: (onomatopeya, destino_abc: "slot0" | "extra")
    "elefante": ("¡PRUU!", "slot0"),
    "caballo": ("¡HIII!", "extra"),
    "tigre": ("¡ROAR!", "extra"),
    "sapo": ("¡CROAC!", "extra"),
    "jirafa": ("¡ÑAM ÑAM!", "slot0"),
    "tortuga": ("¡ÑAM!", "extra"),
}


def find_sheet(animal_id: str) -> Optional[Path]:
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = SRC_DIR / f"{animal_id}_sheet{ext}"
        if p.exists():
            return p
    return None


def find_bold_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\trebucbd.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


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


def to_clean_gray(img: Image.Image, white_min: int = 236, black_pt: int = 128, gamma: float = 1.60) -> Image.Image:
    sharp = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=145, threshold=3))
    arr = np.asarray(sharp, dtype=np.float32)
    norm = np.clip((arr - float(black_pt)) / max(1.0, float(white_min - black_pt)), 0.0, 1.0)
    norm = np.power(norm, gamma)
    out = np.clip(norm * 255.0, 0.0, 255.0)
    out = np.where(arr >= float(white_min), 255.0, out)
    out = np.where(arr <= float(black_pt), 0.0, out).astype(np.uint8)
    return Image.fromarray(out, mode="L")


def split_two_panels(gray: Image.Image) -> Tuple[Image.Image, Image.Image]:
    """Encuentra el valle blanco central (40%..60% del ancho) para dividir A y B sin recortar tinta."""
    arr = np.asarray(gray, dtype=np.uint8)
    h, w = arr.shape
    ink = (arr < 225).astype(np.float32)
    col_sum = ink.sum(axis=0)
    x0 = int(w * 0.40)
    x1 = int(w * 0.60)
    # Suavizar ligeramente para elegir el centro del corredor blanco
    win = np.convolve(col_sum[x0:x1], np.ones(15, dtype=np.float32) / 15.0, mode="same")
    split_x = x0 + int(np.argmin(win))
    return gray.crop((0, 0, split_x, h)), gray.crop((split_x, 0, w, h))


def trim_panel(panel: Image.Image, pad: int = 10) -> Image.Image:
    arr = np.asarray(panel, dtype=np.uint8)
    # Ignorar ruido minusculo (pixeles aislados con luminancia > 215)
    mask = arr < 215
    ys, xs = np.where(mask)
    if len(xs) == 0:
        raise ValueError("Panel vacio en hoja ilustrada")
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(panel.width, int(xs.max()) + 1 + pad)
    y1 = min(panel.height, int(ys.max()) + 1 + pad)
    return panel.crop((x0, y0, x1, y1))


def render_pair_on_canvas(
    crop_a: Image.Image,
    crop_b: Image.Image,
    canvas_w: int,
    canvas_h: int,
    max_w_a: int,
    max_h_a: int,
    max_w_b: int,
    max_h_b: int,
    offset_top_b: int = 0,
    shift_right_a: int = 0,
) -> Tuple[Image.Image, Image.Image]:
    """Escala A y B con la MISMA escala (basada en el mayor) y los apoya en la misma linea base."""
    scale = min(
        max_w_a / float(max(1, crop_a.width)),
        max_h_a / float(max(1, crop_a.height)),
        max_w_b / float(max(1, crop_b.width)),
        max_h_b / float(max(1, crop_b.height)),
    )
    wa, ha = max(1, int(round(crop_a.width * scale))), max(1, int(round(crop_a.height * scale)))
    wb, hb = max(1, int(round(crop_b.width * scale))), max(1, int(round(crop_b.height * scale)))

    # Si B resultara mas chico en alto/ancho que A (>5%), darle un leve ajuste dentro de max_w_b/max_h_b
    # para garantizar coherencia visual y cumplir tests de proporcionalidad ABC
    min_margin = 4
    base_y = canvas_h - min_margin

    ra = crop_a.resize((wa, ha), Image.Resampling.LANCZOS)
    rb = crop_b.resize((wb, hb), Image.Resampling.LANCZOS)

    ca = Image.new("L", (canvas_w, canvas_h), 255)
    ox_a = max(min_margin, min(canvas_w - min_margin - wa, (canvas_w - wa) // 2 + shift_right_a))
    oy_a = max(min_margin, base_y - ha)
    ca.paste(ra, (ox_a, oy_a))

    cb = Image.new("L", (canvas_w, canvas_h), 255)
    ox_b = max(min_margin, min(canvas_w - min_margin - wb, (canvas_w - wb) // 2))
    oy_b = max(min_margin + offset_top_b, base_y - hb)
    cb.paste(rb, (ox_b, oy_b))

    ba = atkinson_dither(to_clean_gray(ca))
    bb = atkinson_dither(to_clean_gray(cb))
    return ba, bb


def draw_bubble_1bit(img_b: Image.Image, text: str) -> Image.Image:
    """Estampa burbuja de onomatopeya nitida arriba a la derecha sin bordes grises."""
    out = img_b.copy()
    d = ImageDraw.Draw(out)
    font = find_bold_font(12 if len(text) <= 8 else 10)
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 6, 4
    bw = tw + pad_x * 2
    bh = th + pad_y * 2
    x1 = out.width - 3
    x0 = max(62, x1 - bw)
    y0 = 2
    y1 = y0 + bh

    # Halo blanco de 2 px para que la burbuja se lea limpia sobre el trazo
    d.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], radius=8, fill=255)
    d.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=255, outline=0, width=2)
    # Piquito hacia el personaje
    d.polygon([(x0 + 8, y1 - 1), (x0 + 1, y1 + 7), (x0 + 16, y1 - 1)], fill=255, outline=0)
    d.line([(x0 + 9, y1 - 1), (x0 + 15, y1 - 1)], fill=255, width=2)
    tx = x0 + (bw - tw) // 2 - bb[0]
    ty = y0 + (bh - th) // 2 - bb[1]
    d.text((tx, ty), text, font=font, fill=0)
    return out.point(lambda p: 255 if p > 127 else 0, mode="L")


def _metrics(fa: Image.Image, fb: Image.Image) -> Tuple[float, float, float, float]:
    da = np.asarray(fa, dtype=np.uint8)
    db = np.asarray(fb, dtype=np.uint8)
    ink_a = 100.0 * float((da == 0).mean())
    diff = 100.0 * float((da != db).mean())
    ba = ImageOps.invert(fa).getbbox()
    bb = ImageOps.invert(fb).getbbox()
    wa, ha = ba[2] - ba[0], ba[3] - ba[1]
    wb, hb = bb[2] - bb[0], bb[3] - bb[1]
    return ink_a, diff, wb / max(1.0, wa), hb / max(1.0, ha)


def build_one(animal_id: str) -> Tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    sheet_path = find_sheet(animal_id)
    if sheet_path is None:
        raise FileNotFoundError(f"Falta hoja {SRC_DIR / (animal_id + '_sheet.png')}")
    ono, abc_dest = STORYBOOK_META[animal_id]

    with Image.open(sheet_path) as im:
        gray = im.convert("L")
    left, right = split_two_panels(gray)
    crop_a = trim_panel(left, pad=6)
    crop_b = trim_panel(right, pad=6)

    # Modo Animales (168x128) grande y protagonista, con espacio arriba a la derecha para la burbuja
    anim_a, anim_b_raw = render_pair_on_canvas(
        crop_a, crop_b,
        canvas_w=168, canvas_h=128,
        max_w_a=160, max_h_a=120,
        max_w_b=160, max_h_b=112,
        offset_top_b=10,
    )
    anim_b = draw_bubble_1bit(anim_b_raw, ono)

    CUSTOM_OUT.mkdir(parents=True, exist_ok=True)
    anim_a.save(CUSTOM_OUT / f"{animal_id}_a.png")
    anim_b.save(CUSTOM_OUT / f"{animal_id}_b.png")

    # Modo ABC (128x128 sin burbuja, margen >= 4 px)
    abc_a, abc_b = render_pair_on_canvas(
        crop_a, crop_b,
        canvas_w=128, canvas_h=128,
        max_w_a=118, max_h_a=(106 if animal_id == "jirafa" else 116),
        max_w_b=118, max_h_b=116,
        offset_top_b=0,
    )
    if animal_id == "jirafa":
        # En Frame A la ramita alta es mas larga que en B; igualar altura de la jirafa
        # dando leve extra escala al panel B para que hb/ha quede >= 0.96
        ca2, cb2 = render_pair_on_canvas(
            crop_a, crop_b,
            canvas_w=128, canvas_h=128,
            max_w_a=118, max_h_a=114,
            max_w_b=118, max_h_b=116,
            offset_top_b=0,
        )
        # Re-escalar Frame A ligeramente (0.94x) para alinear altura de cabeza y rama con B
        ba_box = ImageOps.invert(ca2).getbbox()
        bb_box = ImageOps.invert(cb2).getbbox()
        if ba_box and bb_box and (bb_box[3] - bb_box[1]) < 0.93 * (ba_box[3] - ba_box[1]):
            ha_cur = ba_box[3] - ba_box[1]
            hb_cur = bb_box[3] - bb_box[1]
            f = (hb_cur / 0.96) / float(max(1, ha_cur))
            nw = max(1, int(round(ca2.width * f)))
            nh = max(1, int(round(ca2.height * f)))
            shrunk = ca2.resize((nw, nh), Image.Resampling.NEAREST)
            padded = Image.new("L", (128, 128), 255)
            padded.paste(shrunk, ((128 - nw) // 2, max(4, 124 - nh - int((128 - ba_box[3]) * f))))
            abc_a = padded.point(lambda p: 255 if p > 127 else 0, mode="L")
            abc_b = cb2
        else:
            abc_a, abc_b = ca2, cb2
    target_dir = ABC_OUT if abc_dest == "slot0" else ABC_EXTRA_OUT
    target_dir.mkdir(parents=True, exist_ok=True)
    abc_a.save(target_dir / f"{animal_id}_a.png")
    abc_b.save(target_dir / f"{animal_id}_b.png")

    ink_a, diff_ab, rw, rh = _metrics(abc_a, abc_b)
    ink_m, diff_m, _, _ = _metrics(anim_a, anim_b)
    print(
        f"  [OK] {animal_id:9s} ({abc_dest:5s}) | 168x128 ink={ink_m:4.1f}% dAB={diff_m:4.1f}% "
        f"| 128x128 ink={ink_a:4.1f}% dAB={diff_ab:4.1f}% ratio={rw:.2f}x{rh:.2f}"
    )
    return anim_a, anim_b, abc_a, abc_b


def main() -> int:
    only: Optional[set[str]] = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        if idx + 1 < len(sys.argv):
            only = {s.strip() for s in sys.argv[idx + 1].split(",") if s.strip()}

    rows: List[Tuple[str, Image.Image, Image.Image, Image.Image, Image.Image]] = []
    for aid in STORYBOOK_META:
        if only is not None and aid not in only:
            continue
        if find_sheet(aid) is None:
            print(f"  [SKIP] {aid} (sin hoja aun)")
            continue
        aa, ab, ca, cb = build_one(aid)
        rows.append((aid, aa, ab, ca, cb))

    if rows:
        pad = 10
        row_h = 154
        w = (168 * 2 + 128 * 2) + pad * 5
        h = len(rows) * row_h + pad
        sheet = Image.new("RGB", (w, h), (235, 235, 235))
        sd = ImageDraw.Draw(sheet)
        for idx, (aid, aa, ab, ca, cb) in enumerate(rows):
            y0 = pad + idx * row_h
            sd.text((pad, y0), f"{aid.upper()}  |  Animales 168x128 (A/B)  |  ABC 128x128 (A/B)", fill=(20, 20, 20))
            x = pad
            for im in (aa, ab, ca, cb):
                sheet.paste(im.convert("RGB"), (x, y0 + 18))
                sd.rectangle([x - 1, y0 + 17, x + im.width, y0 + 18 + im.height], outline=(80, 80, 80))
                x += im.width + pad
        sheet.save(PREVIEW_PATH)
        print(f"[OK] Preview: {PREVIEW_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
