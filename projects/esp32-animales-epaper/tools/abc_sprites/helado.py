"""Generador de sprites 1-bit (128x128) para 'helado' (helado_a.png y helado_b.png)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw

try:
    from _style import (
        BLACK,
        SCALE,
        STROKE,
        THIN_STROKE,
        WHITE,
        Point,
        cubic_bezier,
        draw_filled_closed_curve,
        draw_sparkle,
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        quadratic_bezier,
        save_sprite_pair,
    )
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from _style import (  # type: ignore[no-redef]
        BLACK,
        SCALE,
        STROKE,
        THIN_STROKE,
        WHITE,
        Point,
        cubic_bezier,
        draw_filled_closed_curve,
        draw_sparkle,
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        quadratic_bezier,
        save_sprite_pair,
    )


def _cone_x_bounds(y: float, top_y: float = 71.0, tip_y: float = 119.0, cx: float = 64.0, half_w: float = 23.5) -> Tuple[float, float]:
    """Devuelve (x_izq, x_der) del cucurucho a altura `y`."""
    t = max(0.0, min(1.0, (y - top_y) / (tip_y - top_y)))
    w = half_w * (1.0 - t)
    return cx - w, cx + w


def _clip_line_to_cone(
    p0: Point,
    p1: Point,
    top_y: float = 72.0,
    tip_y: float = 117.5,
    cx: float = 64.0,
    half_w: float = 22.0,
) -> List[Point]:
    """Recorta un segmento de rejilla al interior del triángulo del cucurucho."""
    samples = 40
    inside: List[Point] = []
    for i in range(samples + 1):
        t = i / samples
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        if top_y <= y <= tip_y:
            xl, xr = _cone_x_bounds(y, top_y=top_y, tip_y=tip_y + 1.5, cx=cx, half_w=half_w)
            if xl + 1.2 <= x <= xr - 1.2:
                inside.append((x, y))
    if len(inside) < 2:
        return []
    return [inside[0], inside[-1]]


def draw_cone(draw: ImageDraw.ImageDraw, cx: float = 64.0) -> None:
    """Dibuja el cucurucho grande con textura de rejilla y borde superior suave."""
    top_y = 70.0
    tip_y = 119.0
    half_w = 24.5

    # Silueta del cono con punta redondeada
    cone_pts = (
        [(cx - half_w, top_y), (cx + half_w, top_y)]
        + [(cx + 3.2, tip_y - 3.5)]
        + quadratic_bezier((cx + 3.2, tip_y - 3.5), (cx, tip_y + 1.5), (cx - 3.2, tip_y - 3.5), steps=10)
    )
    draw_filled_closed_curve(draw, cone_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Textura de rejilla diagonal dentro del cono
    grid_w = 2.0 * SCALE
    for offset in range(-36, 42, 10):
        seg_a = _clip_line_to_cone((cx + offset - 26, 70), (cx + offset + 26, 120), cx=cx)
        if seg_a:
            draw_thick_curve(draw, seg_a, width=grid_w, fill=BLACK)
        seg_b = _clip_line_to_cone((cx + offset + 26, 70), (cx + offset - 26, 120), cx=cx)
        if seg_b:
            draw_thick_curve(draw, seg_b, width=grid_w, fill=BLACK)

    # Labio / cuello del barquillo arriba del cono
    lip_pts = (
        quadratic_bezier((cx - 26.5, 68.0), (cx - 27.5, 73.5), (cx - 22.0, 74.0), steps=10)
        + [(cx + 22.0, 74.0)]
        + quadratic_bezier((cx + 22.0, 74.0), (cx + 27.5, 73.5), (cx + 26.5, 68.0), steps=10)
        + [(cx - 26.5, 68.0)]
    )
    draw_filled_closed_curve(draw, lip_pts, fill=WHITE, outline=BLACK, width=STROKE)


def _scoop_outline(cx: float, cy: float, rx: float, ry: float, lobes: int = 4) -> List[Point]:
    """Genera una bocha cremosa redondeada arriba con olitas suaves en la base."""
    arc_pts: List[Point] = []
    # Arco superior desde pi hasta 0 (izquierda -> arriba -> derecha)
    steps = 36
    for i in range(steps + 1):
        ang = math.pi * (1.0 - i / steps)
        x = cx + math.cos(ang) * rx
        y = cy - math.sin(ang) * ry
        arc_pts.append((x, y))

    # Olitas cremosas en la base (derecha -> izquierda)
    base_y = cy + 2.5
    lobe_w = (2.0 * rx) / lobes
    for i in range(lobes):
        x0 = cx + rx - i * lobe_w
        x1 = x0 - lobe_w
        xm = (x0 + x1) * 0.5
        wave = quadratic_bezier((x0, base_y), (xm, base_y + 7.2), (x1, base_y), steps=10)
        arc_pts.extend(wave[1:])

    return arc_pts


def draw_spoon(draw: ImageDraw.ImageDraw, cx: float = 64.0) -> None:
    """Dibuja una cucharita divertida clavada en diagonal arriba a la derecha."""
    # Mango saliendo en ángulo hacia arriba-derecha
    handle = [
        (cx + 15.0, 34.0),
        (cx + 30.0, 18.0),
        (cx + 34.0, 21.5),
        (cx + 19.0, 38.0),
    ]
    draw_filled_closed_curve(draw, handle, fill=WHITE, outline=BLACK, width=THIN_STROKE)
    # Punta redondeada del mango
    hx, hy = cx + 32.0, 19.5
    r = 3.6
    draw.ellipse(pt(hx - r, hy - r) + pt(hx + r, hy + r), fill=WHITE, outline=BLACK, width=int(round(THIN_STROKE)))
    # Relleno blanco interno para limpiar unión
    draw_thick_curve(draw, [(cx + 17.0, 36.0), (cx + 32.0, 19.5)], width=2.2 * SCALE, fill=WHITE)


def draw_scoops(draw: ImageDraw.ImageDraw, cx: float = 64.0, happy_face: bool = False, with_spoon: bool = False) -> None:
    """Dibuja las dos bochas cremosas, la salsita brillante, cereza y carita."""
    # Bocha inferior (grande y tierna)
    lower_pts = _scoop_outline(cx, 59.5, rx=26.5, ry=19.5, lobes=4)
    draw_filled_closed_curve(draw, lower_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Cucharita detrás/clavada en la bocha superior (Frame B)
    if with_spoon:
        draw_spoon(draw, cx=cx)

    # Bocha superior
    upper_pts = _scoop_outline(cx, 37.5, rx=20.5, ry=16.0, lobes=3)
    draw_filled_closed_curve(draw, upper_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Salsita derretida en la mitad superior de la bocha (negro con brillo blanco)
    sauce_pts: List[Point] = []
    for i in range(28 + 1):
        ang = math.pi * (1.0 - i / 28)
        x = cx + math.cos(ang) * 19.6
        y = 33.5 - math.sin(ang) * 12.6
        sauce_pts.append((x, y))
    # Goterones de salsa cayendo sobre la bocha blanca
    sauce_pts.extend(cubic_bezier((cx + 19.6, 33.5), (cx + 17.5, 37.5), (cx + 13.5, 34.0), (cx + 10.5, 31.0), steps=10)[1:])
    sauce_pts.extend(cubic_bezier((cx + 10.5, 31.0), (cx + 7.5, 38.5), (cx + 1.5, 38.5), (cx - 1.0, 31.5), steps=10)[1:])
    sauce_pts.extend(cubic_bezier((cx - 1.0, 31.5), (cx - 4.5, 36.0), (cx - 9.0, 35.5), (cx - 11.5, 30.5), steps=10)[1:])
    sauce_pts.extend(cubic_bezier((cx - 11.5, 30.5), (cx - 14.5, 36.5), (cx - 18.5, 35.5), (cx - 19.6, 33.5), steps=10)[1:])
    draw_filled_closed_curve(draw, sauce_pts, fill=BLACK, outline=BLACK, width=1.8 * SCALE)

    # Brillo curvo blanco sobre la salsita
    shine_pts = quadratic_bezier((cx - 13.5, 28.0), (cx - 9.0, 23.5), (cx - 3.5, 23.2), steps=12)
    draw_thick_curve(draw, shine_pts, width=2.2 * SCALE, fill=WHITE)

    # Cereza arriba en el centro
    cherry_cx, cherry_cy = cx + 1.0, 16.5
    # Cabito curvo
    stem = quadratic_bezier((cherry_cx, cherry_cy - 4.0), (cherry_cx + 1.5, 8.0), (cherry_cx + 7.5, 7.5), steps=14)
    draw_thick_curve(draw, stem, width=THIN_STROKE, fill=BLACK)
    # Cereza blanca con contorno grueso y brillo (o negra con brillo; blanca con contorno queda súper limpia sobre salsa negra!)
    r_ch = 5.8
    draw.ellipse(
        pt(cherry_cx - r_ch, cherry_cy - r_ch) + pt(cherry_cx + r_ch, cherry_cy + r_ch),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )
    draw.ellipse(
        pt(cherry_cx - 2.6, cherry_cy - 2.8) + pt(cherry_cx - 0.6, cherry_cy - 0.8),
        fill=BLACK,
    )

    # Carita adorable en la bocha inferior
    eye_y = 53.5
    if not happy_face:
        # Frame A: ojitos brillantes + sonrisita dulce en U
        for ex in (cx - 10.0, cx + 10.0):
            r_eye = 3.5
            draw.ellipse(pt(ex - r_eye, eye_y - r_eye) + pt(ex + r_eye, eye_y + r_eye), fill=BLACK)
            draw.ellipse(pt(ex - 1.9, eye_y - 2.1) + pt(ex - 0.1, eye_y - 0.3), fill=WHITE)
        draw_thick_curve(draw, quadratic_bezier((cx - 5.0, 57.5), (cx, 62.0), (cx + 5.0, 57.5)), width=2.2 * SCALE, fill=BLACK)
    else:
        # Frame B: ojitos felices ^ ^ + sonrisa alegre abierta
        for ex in (cx - 9.5, cx + 9.5):
            draw_thick_curve(
                draw,
                quadratic_bezier((ex - 4.2, eye_y + 1.0), (ex, eye_y - 4.8), (ex + 4.2, eye_y + 1.0)),
                width=2.6 * SCALE,
                fill=BLACK,
            )
        mouth = (
            [(cx - 4.8, 57.5), (cx + 4.8, 57.5)]
            + quadratic_bezier((cx + 4.8, 57.5), (cx + 4.2, 63.8), (cx, 63.8), steps=10)
            + quadratic_bezier((cx, 63.8), (cx - 4.2, 63.8), (cx - 4.8, 57.5), steps=10)
        )
        draw_filled_closed_curve(draw, mouth, fill=BLACK, outline=BLACK, width=1.6 * SCALE)
        draw.ellipse(pt(cx - 2.1, 61.0) + pt(cx + 2.1, 63.2), fill=WHITE)


def draw_drip(draw: ImageDraw.ImageDraw, cx: float = 64.0) -> None:
    """Dibuja una gotita cremosa cayendo por el costado izquierdo del cucurucho."""
    # Gota alargada desprendiéndose cerca de (cx - 23, 74) -> (cx - 25, 90)
    dx, dy = cx - 25.0, 86.0
    drip_pts = (
        quadratic_bezier((dx, dy - 7.0), (dx + 4.6, dy + 0.5), (dx + 4.0, dy + 3.5), steps=10)
        + quadratic_bezier((dx + 4.0, dy + 3.5), (dx, dy + 7.2), (dx - 4.0, dy + 3.5), steps=10)
        + quadratic_bezier((dx - 4.0, dy + 3.5), (dx - 4.6, dy + 0.5), (dx, dy - 7.0), steps=10)
    )
    draw_filled_closed_curve(draw, drip_pts, fill=WHITE, outline=BLACK, width=THIN_STROKE)
    # Brillo dentro de la gota
    draw.ellipse(pt(dx - 1.6, dy + 0.6) + pt(dx - 0.1, dy + 2.8), fill=BLACK)


def draw_frame_a() -> Image.Image:
    img, draw = new_hi_canvas()
    cx = 64.0
    draw_cone(draw, cx=cx)
    draw_scoops(draw, cx=cx, happy_face=False, with_spoon=False)
    return finalize_1bit(img)


def draw_frame_b() -> Image.Image:
    img, draw = new_hi_canvas()
    cx = 64.0
    draw_cone(draw, cx=cx)
    draw_scoops(draw, cx=cx, happy_face=True, with_spoon=True)
    draw_drip(draw, cx=cx)

    # Destellitos alrededor
    draw_sparkle(draw, 25.0, 32.0, r=5.2)
    draw_sparkle(draw, 102.0, 42.0, r=4.6)
    draw_sparkle(draw, 97.0, 84.0, r=4.2)
    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("helado", img_a, img_b)
    print(f"Guardado: {pa}")
    print(f"Guardado: {pb}")


if __name__ == "__main__":
    main()
