#!/usr/bin/env python3
"""Genera los 9 pares 128x128 1-bit en assets/abc_sprites/ para los animales reutilizados.

Diferencias clave respecto a assets/custom_sprites/ (168x128 para Modo Animales):
  1. Se omite la burbuja de onomatopeya en Frame B (en Modo Abecedario no hay burbuja).
  2. Se calcula el bounding box UNION de Frame A y Frame B, se aplica UNA SOLA
     escala uniforme para encajar en 120x120 y UN SOLO offset (ox, oy) centrado en
     128x128, garantizando 0% encogimiento relativo entre Frame A y Frame B.

No modifica assets/custom_sprites/ ni la estetica del Modo Animales.

Uso:
    python tools/generate_abc_reused_sprites.py
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, Tuple

from PIL import Image, ImageDraw, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
SPRITES_DIR = TOOLS_DIR / "sprites"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
if str(SPRITES_DIR) not in sys.path:
    sys.path.insert(0, str(SPRITES_DIR))

from abc_sprites._style import BLACK, HEIGHT, WHITE, WIDTH, save_sprite_pair  # noqa: E402

REUSED_ANIMALS = (
    "elefante",
    "gato",
    "jirafa",
    "leon",
    "mono",
    "oveja",
    "pato",
    "vaca",
    "zorro",
)

FIT_BOX = 120.0
CUTOFF = 168
UNION_PAD = 2


def _load_sprite_module(animal_id: str):
    """Importa un modulo de tools/sprites/<id>.py de forma aislada."""
    path = SPRITES_DIR / f"{animal_id}.py"
    spec = importlib.util.spec_from_file_location(f"_sprite_reused_{animal_id}", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"No se pudo cargar {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _render_via_temp_paths(
    fn_a: Callable[[Path], None],
    fn_b: Callable[[Path], None],
) -> Tuple[Image.Image, Image.Image]:
    """Ejecuta generadores que guardan a disco usando un directorio temporal."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        pa = tmp / "a.png"
        pb = tmp / "b.png"
        fn_a(pa)
        fn_b(pb)
        return Image.open(pa).convert("L").copy(), Image.open(pb).convert("L").copy()


def _render_elefante(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    return _render_via_temp_paths(mod.generate_frame_a, mod.generate_frame_b)


def _render_gato(mod) -> Tuple[Image.Image, Image.Image]:
    return mod.draw_frame_a().convert("L"), mod.draw_frame_b(with_bubble=False).convert("L")


def _render_jirafa(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    img_a = Image.new("L", (mod.SW, mod.SH), mod.WHITE)
    draw_a = ImageDraw.Draw(img_a)
    mod.draw_tree(draw_a, frame_b=False)
    mod.draw_giraffe(draw_a, frame_b=False)

    img_b = Image.new("L", (mod.SW, mod.SH), mod.WHITE)
    draw_b = ImageDraw.Draw(img_b)
    mod.draw_tree(draw_b, frame_b=True)
    mod.draw_giraffe(draw_b, frame_b=True)

    return mod.finalize_1bit(img_a).convert("L"), mod.finalize_1bit(img_b).convert("L")


def _render_leon(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    return _render_via_temp_paths(
        lambda p: mod.render_leon(roaring=False, out_path=str(p)),
        lambda p: mod.render_leon(roaring=True, out_path=str(p)),
    )


def _render_mono(mod) -> Tuple[Image.Image, Image.Image]:
    return mod.draw_frame_a().convert("L"), mod.draw_frame_b(with_bubble=False).convert("L")


def _render_oveja(mod) -> Tuple[Image.Image, Image.Image]:
    if hasattr(mod, "render_oveja_frame"):
        return mod.render_oveja_frame(jumping=False, with_bubble=False).convert("L"), mod.render_oveja_frame(jumping=True, with_bubble=False).convert("L")
    mod.draw_speech_bubble = lambda *a, **k: None
    img_a = Image.new("L", (mod.WIDTH, mod.HEIGHT), 255)
    draw_a = ImageDraw.Draw(img_a)
    mod.draw_sheep(draw_a, dx=0, dy=0, jumping=False)

    img_b = Image.new("L", (mod.WIDTH, mod.HEIGHT), 255)
    draw_b = ImageDraw.Draw(img_b)
    mod.draw_sheep(draw_b, dx=0, dy=-6, jumping=True)

    return mod.to_pure_bw(img_a).convert("L"), mod.to_pure_bw(img_b).convert("L")


def _render_pato(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    return _render_via_temp_paths(mod.render_frame_a, mod.render_frame_b)


def _render_vaca(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    return mod.render_cow(frame_b=False).convert("L"), mod.render_cow(frame_b=True).convert("L")


def _render_zorro(mod) -> Tuple[Image.Image, Image.Image]:
    mod.draw_speech_bubble = lambda *a, **k: None
    img_a = Image.new("L", (mod.SW, mod.SH), mod.WHITE)
    draw_a = ImageDraw.Draw(img_a)
    mod.draw_tail(draw_a, raised=False)
    mod.draw_body_and_paws(draw_a)
    mod.draw_fox_head(draw_a, is_howling=False)

    img_b = Image.new("L", (mod.SW, mod.SH), mod.WHITE)
    draw_b = ImageDraw.Draw(img_b)
    mod.draw_tail(draw_b, raised=True)
    mod.draw_body_and_paws(draw_b)
    mod.draw_fox_head(draw_b, is_howling=True)

    return mod.finalize_1bit(img_a).convert("L"), mod.finalize_1bit(img_b).convert("L")


RENDERERS: Dict[str, Callable[[object], Tuple[Image.Image, Image.Image]]] = {
    "elefante": _render_elefante,
    "gato": _render_gato,
    "jirafa": _render_jirafa,
    "leon": _render_leon,
    "mono": _render_mono,
    "oveja": _render_oveja,
    "pato": _render_pato,
    "vaca": _render_vaca,
    "zorro": _render_zorro,
}


def fit_pair_with_union_bbox(
    raw_a: Image.Image,
    raw_b: Image.Image,
) -> Tuple[Image.Image, Image.Image, dict]:
    """Escala y centra Frame A y Frame B usando union_bbox, una escala y un offset."""
    if raw_a.size != raw_b.size:
        raise ValueError(f"Tamanos dispares entre A {raw_a.size} y B {raw_b.size}")

    bbox_a = ImageOps.invert(raw_a).getbbox()
    bbox_b = ImageOps.invert(raw_b).getbbox()
    if bbox_a is None or bbox_b is None:
        raise ValueError("Algun frame quedo vacio")

    ux0 = max(0, min(bbox_a[0], bbox_b[0]) - UNION_PAD)
    uy0 = max(0, min(bbox_a[1], bbox_b[1]) - UNION_PAD)
    ux1 = min(raw_a.width, max(bbox_a[2], bbox_b[2]) + UNION_PAD)
    uy1 = min(raw_a.height, max(bbox_a[3], bbox_b[3]) + UNION_PAD)
    union_bbox = (ux0, uy0, ux1, uy1)

    uw = ux1 - ux0
    uh = uy1 - uy0
    scale = min(FIT_BOX / uw, FIT_BOX / uh)
    tw = max(1, int(round(uw * scale)))
    th = max(1, int(round(uh * scale)))
    ox = (WIDTH - tw) // 2
    oy = (HEIGHT - th) // 2

    out_frames = []
    for raw in (raw_a, raw_b):
        cropped = raw.crop(union_bbox)
        resized = cropped.resize((tw, th), Image.Resampling.LANCZOS)
        canvas = Image.new("L", (WIDTH, HEIGHT), WHITE)
        canvas.paste(resized, (ox, oy))
        binarized = canvas.point(lambda p: WHITE if p > CUTOFF else BLACK, mode="L")
        out_frames.append(binarized)

    out_a, out_b = out_frames
    out_bb_a = ImageOps.invert(out_a).getbbox()
    out_bb_b = ImageOps.invert(out_b).getbbox()

    def _margins(bb):
        return (bb[0], bb[1], WIDTH - bb[2], HEIGHT - bb[3])

    metrics = {
        "raw_bbox_a": bbox_a,
        "raw_bbox_b": bbox_b,
        "union_bbox": union_bbox,
        "scale": scale,
        "target_size": (tw, th),
        "offset": (ox, oy),
        "out_bbox_a": out_bb_a,
        "out_bbox_b": out_bb_b,
        "margins_a": _margins(out_bb_a),
        "margins_b": _margins(out_bb_b),
    }
    return out_a, out_b, metrics


def main() -> int:
    print(f"Generando {len(REUSED_ANIMALS)} pares sin burbuja en assets/abc_sprites/ ...")
    for animal_id in REUSED_ANIMALS:
        src_sheet_candidates = list((ROOT_DIR / "assets" / "custom_sprites_src").glob(f"{animal_id}_sheet.*"))
        if src_sheet_candidates:
            print(f"  [SKIP] {animal_id:8s} (usa hoja ilustrada en assets/custom_sprites_src/)")
            continue
        mod = _load_sprite_module(animal_id)
        raw_a, raw_b = RENDERERS[animal_id](mod)
        out_a, out_b, m = fit_pair_with_union_bbox(raw_a, raw_b)

        for tag, margins in (("A", m["margins_a"]), ("B", m["margins_b"])):
            if min(margins) < 4:
                raise AssertionError(
                    f"{animal_id} frame {tag} viola margen >= 4 px: margins={margins}"
                )

        save_sprite_pair(animal_id, out_a, out_b)
        ha = m["out_bbox_a"][3] - m["out_bbox_a"][1]
        hb = m["out_bbox_b"][3] - m["out_bbox_b"][1]
        wa = m["out_bbox_a"][2] - m["out_bbox_a"][0]
        wb = m["out_bbox_b"][2] - m["out_bbox_b"][0]
        print(
            f"  [OK] {animal_id:8s} | scale={m['scale']:.3f} offset={m['offset']} "
            f"| outA={wa}x{ha} margins={m['margins_a']} "
            f"| outB={wb}x{hb} margins={m['margins_b']}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
