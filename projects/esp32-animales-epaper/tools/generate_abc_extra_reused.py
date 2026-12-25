#!/usr/bin/env python3
"""
Genera pares 128x128 1-bit limpios (sin burbuja de texto) para los 12 animales
reutilizados en los Slots 1 y 2 del Modo Abecedario, usando bounding box UNION
entre Frame A y Frame B para garantizar 0% encogimiento relativo.

Salida: assets/abc_extra_sprites/<id>_a.png y <id>_b.png
No modifica assets/custom_sprites/ ni el Modo Animales.

Uso:
  python tools/generate_abc_extra_reused.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Callable, Dict, Tuple

from PIL import Image, ImageDraw, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
SPRITES_DIR = TOOLS_DIR / "sprites"
OUT_DIR = ROOT_DIR / "assets" / "abc_extra_sprites"
if str(SPRITES_DIR) not in sys.path:
    sys.path.insert(0, str(SPRITES_DIR))

REUSED_12 = (
    "benteveo",
    "caballo",
    "esqueleto",
    "gorrion",
    "grillo",
    "hornero",
    "lechuza",
    "monstruo",
    "perro",
    "sapo",
    "tortuga",
    "tigre",
)

SIZE = 128
FIT_BOX = 116.0
CUTOFF = 168
UNION_PAD = 2


def _load_mod(animal_id: str):
    path = SPRITES_DIR / f"{animal_id}.py"
    spec = importlib.util.spec_from_file_location(f"_extra_reused_{animal_id}", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"No se pudo cargar {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _draw_note(d: ImageDraw.ImageDraw, cx: float, cy: float, s: float = 1.0) -> None:
    rx, ry = 4.2 * s, 3.2 * s
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=0)
    sx = cx + rx - 1.2 * s
    d.line((sx, cy, sx, cy - 12.0 * s), fill=0, width=max(2, int(round(2.3 * s))))
    d.polygon([
        (sx, cy - 12.0 * s),
        (sx + 7.5 * s, cy - 8.5 * s),
        (sx + 6.0 * s, cy - 4.0 * s),
        (sx, cy - 7.5 * s),
    ], fill=0)


def _sparkle_pil(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float = 12.0) -> None:
    pts = []
    ri = r * 0.28
    for i in range(8):
        if i % 2 == 0:
            ang = i * 3.14159265 / 4.0
            rad = r
        else:
            ang = i * 3.14159265 / 4.0
            rad = ri
        import math
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.polygon(pts, fill=0)


def _paste_shifted(base: Image.Image, layer: Image.Image, dx: int, dy: int) -> None:
    # Pega solo los pixeles no-blancos de layer desplazados (dx, dy)
    mask = layer.point(lambda v: 255 if v < 250 else 0, mode="L")
    base.paste(layer, (dx, dy), mask)


def _render_benteveo(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    S = mod.SCALE
    pad_t = 22 * S
    w, h = mod.SW, mod.SH + pad_t

    img_a = Image.new("L", (w, h), 255)
    raw_a = Image.new("L", (mod.SW, mod.SH), 255)
    da = ImageDraw.Draw(raw_a)
    mod.draw_tail(da)
    mod.draw_branch(da)
    mod.draw_benteveo(da, singing=False)
    mod.draw_legs_and_claws(da)
    img_a.paste(raw_a, (0, pad_t))

    img_b = Image.new("L", (w, h), 255)
    branch_b = Image.new("L", (mod.SW, mod.SH), 255)
    mod.draw_branch(ImageDraw.Draw(branch_b))
    img_b.paste(branch_b, (0, pad_t))

    bird_b = Image.new("L", (mod.SW, mod.SH), 255)
    dbird = ImageDraw.Draw(bird_b)
    mod.draw_tail(dbird)
    mod.draw_benteveo(dbird, singing=True)
    mod.draw_legs_and_claws(dbird)
    _paste_shifted(img_b, bird_b, 0, pad_t - 18 * S)

    db = ImageDraw.Draw(img_b)
    # Notas musicales grandes + ondas de canto + rayitas de salto
    _draw_note(db, 128 * S, 24 * S, 1.55 * S)
    _draw_note(db, 150 * S, 16 * S, 1.35 * S)
    db.arc((114 * S, 28 * S, 146 * S, 62 * S), start=-55, end=50, fill=0, width=3 * S)
    db.arc((122 * S, 20 * S, 158 * S, 70 * S), start=-55, end=50, fill=0, width=3 * S)
    db.line((58 * S, 108 * S + pad_t, 52 * S, 120 * S + pad_t), fill=0, width=3 * S)
    db.line((76 * S, 108 * S + pad_t, 82 * S, 120 * S + pad_t), fill=0, width=3 * S)
    _sparkle_pil(db, 24 * S, 26 * S, 9 * S)
    _sparkle_pil(db, 152 * S, 56 * S, 7.5 * S)
    return img_a.point(lambda p: 255 if p > 127 else 0), img_b.point(lambda p: 255 if p > 127 else 0)


def _render_caballo(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    return mod.render_horse(frame_b=False).convert("L"), mod.render_horse(frame_b=True).convert("L")


def _render_esqueleto(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    img_a = Image.new("L", (mod.WIDTH, mod.HEIGHT), 255)
    mod.draw_skeleton(ImageDraw.Draw(img_a), cx=72, dy=0, dancing=False)
    img_b = Image.new("L", (mod.WIDTH, mod.HEIGHT), 255)
    mod.draw_skeleton(ImageDraw.Draw(img_b), cx=72, dy=-2, dancing=True)
    return mod.to_pure_bw(img_a).convert("L"), mod.to_pure_bw(img_b).convert("L")


def _render_gorrion(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    S = mod.SCALE
    pad_t = 22 * S
    w, h = mod.SW, mod.SH + pad_t

    img_a = Image.new("L", (w, h), 255)
    raw_a = Image.new("L", (mod.SW, mod.SH), 255)
    da = ImageDraw.Draw(raw_a)
    mod.draw_branch(da)
    mod.draw_legs(da)
    mod.draw_sparrow_body(da, open_beak=False)
    mod.draw_wing_folded(da)
    img_a.paste(raw_a, (0, pad_t))

    img_b = Image.new("L", (w, h), 255)
    branch_b = Image.new("L", (mod.SW, mod.SH), 255)
    mod.draw_branch(ImageDraw.Draw(branch_b))
    img_b.paste(branch_b, (0, pad_t))

    bird_b = Image.new("L", (mod.SW, mod.SH), 255)
    dbird = ImageDraw.Draw(bird_b)
    mod.draw_legs(dbird)
    mod.draw_sparrow_body(dbird, open_beak=True)
    mod.draw_wing_lifted(dbird)
    _paste_shifted(img_b, bird_b, 0, pad_t - 18 * S)

    db = ImageDraw.Draw(img_b)
    mod.draw_music_note(db, cx=126, cy=32, scale_factor=1.85)
    mod.draw_music_note(db, cx=149, cy=20, scale_factor=1.55)
    db.arc((32 * S, 10 * S, 72 * S, 46 * S), start=195, end=315, fill=0, width=3 * S)
    db.arc((40 * S, 4 * S, 82 * S, 40 * S), start=200, end=310, fill=0, width=3 * S)
    db.line((68 * S, 98 * S + pad_t, 64 * S, 112 * S + pad_t), fill=0, width=3 * S)
    db.line((88 * S, 98 * S + pad_t, 92 * S, 112 * S + pad_t), fill=0, width=3 * S)
    _sparkle_pil(db, 24 * S, 36 * S, 9 * S)
    return img_a.point(lambda p: 255 if p > 127 else 0), img_b.point(lambda p: 255 if p > 127 else 0)


def _render_grillo(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    img_a = Image.new("L", (mod.WIDTH, mod.HEIGHT), 255)
    mod.draw_cricket(ImageDraw.Draw(img_a), dx=2, dy=8, singing=False)

    img_b = Image.new("L", (mod.WIDTH, mod.HEIGHT), 255)
    db = ImageDraw.Draw(img_b)
    mod.draw_cricket(db, dx=2, dy=-12, singing=True)
    # Sombra abajo + 2 notas musicales nitidas para que el salto se note al instante en 1.54"
    db.ellipse((34, 114, 102, 122), fill=0)
    _draw_note(db, 126, 22, 1.35)
    _draw_note(db, 146, 14, 1.15)
    return mod.to_pure_bw(img_a).convert("L"), mod.to_pure_bw(img_b).convert("L")


def _render_hornero(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    S = mod.SCALE
    pad_t = 22 * S
    w, h = mod.SW, mod.SH + pad_t

    img_a = Image.new("L", (w, h), 255)
    raw_a = Image.new("L", (mod.SW, mod.SH), 255)
    da = ImageDraw.Draw(raw_a)
    mod.draw_branch(da)
    mod.draw_hornero_nest(da)
    mod.draw_hornero(da, is_singing=False)
    img_a.paste(raw_a, (0, pad_t))

    img_b = Image.new("L", (w, h), 255)
    base_b = Image.new("L", (mod.SW, mod.SH), 255)
    dbase = ImageDraw.Draw(base_b)
    mod.draw_branch(dbase)
    mod.draw_hornero_nest(dbase)
    img_b.paste(base_b, (0, pad_t))

    bird_b = Image.new("L", (mod.SW, mod.SH), 255)
    mod.draw_hornero(ImageDraw.Draw(bird_b), is_singing=True)
    _paste_shifted(img_b, bird_b, 4 * S, pad_t - 18 * S)

    db = ImageDraw.Draw(img_b)
    _draw_note(db, 38 * S, 24 * S, 1.55 * S)
    _draw_note(db, 66 * S, 30 * S, 1.4 * S)
    _draw_note(db, 146 * S, 22 * S, 1.5 * S)
    db.arc((88 * S, 14 * S, 128 * S, 54 * S), start=195, end=330, fill=0, width=3 * S)
    db.line((104 * S, 98 * S + pad_t, 100 * S, 112 * S + pad_t), fill=0, width=3 * S)
    db.line((122 * S, 98 * S + pad_t, 126 * S, 112 * S + pad_t), fill=0, width=3 * S)
    _sparkle_pil(db, 20 * S, 42 * S, 8 * S)
    _sparkle_pil(db, 152 * S, 54 * S, 8 * S)
    return img_a.point(lambda p: 255 if p > 127 else 0), img_b.point(lambda p: 255 if p > 127 else 0)


def _render_lechuza(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    S = mod.SCALE
    owl_cx = 70.0
    pad_t = 22 * S
    w, h = mod.SW, mod.SH + pad_t

    img_a = Image.new("L", (w, h), 255)
    raw_a = Image.new("L", (mod.SW, mod.SH), 255)
    da = ImageDraw.Draw(raw_a)
    mod.draw_night_sky(da)
    mod.draw_owl_tail(da, owl_cx)
    mod.draw_branch(da)
    mod.draw_owl_body_and_face(da, owl_cx, frame_b=False)
    mod.draw_owl_wings(da, owl_cx, wings_open=False)
    mod.draw_owl_claws(da, owl_cx)
    img_a.paste(raw_a, (0, pad_t))

    img_b = Image.new("L", (w, h), 255)
    base_b = Image.new("L", (mod.SW, mod.SH), 255)
    dbase = ImageDraw.Draw(base_b)
    mod.draw_night_sky(dbase)
    mod.draw_branch(dbase)
    img_b.paste(base_b, (0, pad_t))

    owl_b = Image.new("L", (mod.SW, mod.SH), 255)
    dowl = ImageDraw.Draw(owl_b)
    mod.draw_owl_tail(dowl, owl_cx)
    mod.draw_owl_wings(dowl, owl_cx, wings_open=True)
    mod.draw_owl_body_and_face(dowl, owl_cx, frame_b=True)
    mod.draw_owl_claws(dowl, owl_cx)
    _paste_shifted(img_b, owl_b, 0, pad_t - 18 * S)

    db = ImageDraw.Draw(img_b)
    # Notas musicales nocturnas + ondas de ulular + estrellas grandes
    _draw_note(db, 118 * S, 28 * S, 1.55 * S)
    _draw_note(db, 142 * S, 18 * S, 1.35 * S)
    db.arc((106 * S, 36 * S, 136 * S, 68 * S), start=-50, end=50, fill=0, width=3 * S)
    db.arc((114 * S, 28 * S, 148 * S, 76 * S), start=-50, end=50, fill=0, width=3 * S)
    _sparkle_pil(db, 20 * S, 28 * S, 10 * S)
    _sparkle_pil(db, 152 * S, 56 * S, 9 * S)
    _sparkle_pil(db, 38 * S, 16 * S, 7.5 * S)
    db.line((58 * S, 104 * S + pad_t, 52 * S, 116 * S + pad_t), fill=0, width=3 * S)
    db.line((82 * S, 104 * S + pad_t, 88 * S, 116 * S + pad_t), fill=0, width=3 * S)
    return img_a.point(lambda p: 255 if p > 127 else 0), img_b.point(lambda p: 255 if p > 127 else 0)


def _render_monstruo(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    mod.draw_tail = lambda *a, **k: None
    img_a = Image.new("L", (mod.WIDTH, mod.HEIGHT), 255)
    mod.draw_monster(ImageDraw.Draw(img_a), roaring=False)
    img_b = Image.new("L", (mod.WIDTH, mod.HEIGHT), 255)
    mod.draw_monster(ImageDraw.Draw(img_b), roaring=True)
    return mod.to_pure_bw(img_a).convert("L"), mod.to_pure_bw(img_b).convert("L")


def _render_perro(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    return mod.render_frame("a").convert("L"), mod.render_frame("b").convert("L")


def _render_sapo(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    frog_cx = 72 * mod.SCALE
    frog_cy = 77 * mod.SCALE
    pad_cx, pad_cy, pad_rx, pad_ry = 76 * mod.SCALE, 106 * mod.SCALE, 58 * mod.SCALE, 13 * mod.SCALE
    img_a = Image.new("L", (mod.SW, mod.SH), 255)
    da = ImageDraw.Draw(img_a)
    mod.draw_lilypad(da, cx=pad_cx, cy=pad_cy, rx=pad_rx, ry=pad_ry)
    mod.draw_frog(da, cx=frog_cx, cy=frog_cy, is_croaking=False)

    img_b = Image.new("L", (mod.SW, mod.SH), 255)
    db = ImageDraw.Draw(img_b)
    mod.draw_lilypad(db, cx=pad_cx, cy=pad_cy, rx=pad_rx, ry=pad_ry)
    mod.draw_frog(db, cx=frog_cx, cy=frog_cy - 18 * mod.SCALE, is_croaking=True)
    for r_off in (38, 52):
        db.arc((frog_cx + 12 * mod.SCALE - r_off * mod.SCALE // 2, frog_cy - 44 * mod.SCALE - r_off * mod.SCALE // 2,
                frog_cx + 12 * mod.SCALE + r_off * mod.SCALE, frog_cy - 44 * mod.SCALE + r_off * mod.SCALE // 2),
               start=-45, end=35, fill=0, width=3 * mod.SCALE)
    fx, fy = 132 * mod.SCALE, 28 * mod.SCALE
    db.ellipse((fx - 6 * mod.SCALE, fy - 4 * mod.SCALE, fx + 6 * mod.SCALE, fy + 4 * mod.SCALE), fill=0)
    db.ellipse((fx - 9 * mod.SCALE, fy - 11 * mod.SCALE, fx + 1 * mod.SCALE, fy - 2 * mod.SCALE), fill=255, outline=0, width=2 * mod.SCALE)
    db.ellipse((fx - 1 * mod.SCALE, fy - 11 * mod.SCALE, fx + 9 * mod.SCALE, fy - 2 * mod.SCALE), fill=255, outline=0, width=2 * mod.SCALE)
    return mod.finalize_1bit(img_a).convert("L"), mod.finalize_1bit(img_b).convert("L")


def _render_tortuga(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    S = mod.SCALE
    pad_t = 16 * S
    w, h = mod.SW, mod.SH + pad_t

    img_a = Image.new("L", (w, h), 255)
    raw_a = Image.new("L", (mod.SW, mod.SH), 255)
    da = ImageDraw.Draw(raw_a)
    mod.draw_grass(da)
    mod.draw_turtle(raw_a, da, frame_b=False)
    img_a.paste(raw_a, (0, pad_t))

    img_b = Image.new("L", (w, h), 255)
    grass_b = Image.new("L", (mod.SW, mod.SH), 255)
    mod.draw_grass(ImageDraw.Draw(grass_b))
    img_b.paste(grass_b, (0, pad_t))

    turtle_b = Image.new("L", (mod.SW, mod.SH), 255)
    mod.draw_turtle(turtle_b, ImageDraw.Draw(turtle_b), frame_b=True)
    # Paso alegre adelante y arriba para que el cambio sea clarisimo
    _paste_shifted(img_b, turtle_b, 8 * S, pad_t - 10 * S)

    db = ImageDraw.Draw(img_b)
    # Flor blanca grande con contorno negro claramente separada del hocico
    fx, fy = 150 * S, 56 * S + pad_t
    db.line((fx, fy + 10 * S, fx + 4 * S, 108 * S + pad_t), fill=0, width=3 * S + 1)
    import math
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        px = fx + math.cos(a) * 11 * S
        py = fy + math.sin(a) * 11 * S
        db.ellipse((px - 7.5 * S, py - 7.5 * S, px + 7.5 * S, py + 7.5 * S),
                   fill=255, outline=0, width=2 * S + 2)
    db.ellipse((fx - 6.5 * S, fy - 6.5 * S, fx + 6.5 * S, fy + 6.5 * S), fill=0)
    # Rayitas de avance + destellos grandes
    db.line((10 * S, 72 * S + pad_t, 24 * S, 72 * S + pad_t), fill=0, width=3 * S)
    db.line((6 * S, 86 * S + pad_t, 20 * S, 86 * S + pad_t), fill=0, width=3 * S)
    _sparkle_pil(db, 118 * S, 24 * S, 9.5 * S)
    _sparkle_pil(db, 48 * S, 26 * S, 8.5 * S)
    _sparkle_pil(db, 138 * S, 18 * S, 7 * S)
    return img_a.point(lambda p: 255 if p > 127 else 0), img_b.point(lambda p: 255 if p > 127 else 0)


def _render_tigre(mod) -> Tuple[Image.Image, Image.Image]:
    fa = mod.draw_frame_a().convert("L")
    try:
        fb = mod.draw_frame_b(with_bubble=False).convert("L").copy()
        return fa, fb
    except TypeError:
        fb = mod.draw_frame_b().convert("L").copy()
        db = ImageDraw.Draw(fb)
        db.rectangle((96, 2, 168, 42), fill=255)
        db.arc((102, 22, 128, 62), start=-55, end=50, fill=0, width=3)
        db.arc((112, 14, 144, 70), start=-55, end=50, fill=0, width=3)
        db.line((128, 18, 146, 10), fill=0, width=3)
        db.line((132, 34, 152, 32), fill=0, width=3)
        return fa, fb


RENDERERS: Dict[str, Callable] = {
    "benteveo": _render_benteveo,
    "caballo": _render_caballo,
    "esqueleto": _render_esqueleto,
    "gorrion": _render_gorrion,
    "grillo": _render_grillo,
    "hornero": _render_hornero,
    "lechuza": _render_lechuza,
    "monstruo": _render_monstruo,
    "perro": _render_perro,
    "sapo": _render_sapo,
    "tortuga": _render_tortuga,
    "tigre": _render_tigre,
}


def fit_union_128(img_a: Image.Image, img_b: Image.Image) -> Tuple[Image.Image, Image.Image]:
    if img_a.size != img_b.size:
        raise ValueError(f"Dimensiones distintas: {img_a.size} vs {img_b.size}")
    w, h = img_a.size
    ba = ImageOps.invert(img_a).getbbox()
    bb = ImageOps.invert(img_b).getbbox()
    if ba is None or bb is None:
        raise ValueError("Alguno de los frames esta vacio")
    ux0 = max(0, min(ba[0], bb[0]) - UNION_PAD)
    uy0 = max(0, min(ba[1], bb[1]) - UNION_PAD)
    ux1 = min(w, max(ba[2], bb[2]) + UNION_PAD)
    uy1 = min(h, max(ba[3], bb[3]) + UNION_PAD)

    uw = max(1, ux1 - ux0)
    uh = max(1, uy1 - uy0)
    scale = min(FIT_BOX / float(uw), FIT_BOX / float(uh))
    nw = max(1, int(round(uw * scale)))
    nh = max(1, int(round(uh * scale)))
    ox = (SIZE - nw) // 2
    oy = (SIZE - nh) // 2

    out = []
    for img in (img_a, img_b):
        cropped = img.crop((ux0, uy0, ux1, uy1))
        resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("L", (SIZE, SIZE), 255)
        canvas.paste(resized, (ox, oy))
        bw = canvas.point(lambda v: 0 if v < CUTOFF else 255, mode="L")
        out.append(bw)
    return out[0], out[1]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[REUSED-12] Generando 12 pares A/B limpios (sin burbuja) en {OUT_DIR}...", flush=True)
    for aid in REUSED_12:
        if list((ROOT_DIR / "assets" / "custom_sprites_src").glob(f"{aid}_sheet.*")):
            print(f"  [SKIP] {aid:10s} (usa hoja ilustrada en assets/custom_sprites_src/)")
            continue
        mod = _load_mod(aid)
        raw_a, raw_b = RENDERERS[aid](mod)
        fa, fb = fit_union_128(raw_a, raw_b)
        pa = OUT_DIR / f"{aid}_a.png"
        pb = OUT_DIR / f"{aid}_b.png"
        fa.save(pa)
        fb.save(pb)

        da = list(fa.get_flattened_data())
        db = list(fb.get_flattened_data())
        assert set(da).issubset({0, 255}) and set(db).issubset({0, 255})
        diff_pct = 100.0 * sum(1 for x, y in zip(da, db) if x != y) / float(len(da))
        ink_pct = 100.0 * sum(1 for x in da if x == 0) / float(len(da))
        print(f"  [OK] {aid:10s}: inkA={ink_pct:4.1f}%, diff={diff_pct:4.1f}%", flush=True)
        if diff_pct < 2.5:
            print(f"  [WARN] {aid} diff A->B bajo ({diff_pct:.1f}%)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
