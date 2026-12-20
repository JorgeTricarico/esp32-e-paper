"""Generador de sprites 1-bit (128x128) para 'nube' (nube_a.png y nube_b.png)."""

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
        draw_filled_closed_curve,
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
        draw_filled_closed_curve,
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        quadratic_bezier,
        save_sprite_pair,
    )


def _arc_points(cx: float, cy: float, r: float, deg_start: float, deg_end: float, steps: int = 20) -> List[Point]:
    """Muestrea un arco circular en coordenadas pantalla (y hacia abajo)."""
    pts: List[Point] = []
    for i in range(steps + 1):
        deg = deg_start + (deg_end - deg_start) * (i / steps)
        rad = math.radians(deg)
        pts.append((cx + math.cos(rad) * r, cy + math.sin(rad) * r))
    return pts


def draw_fluffy_cloud(draw: ImageDraw.ImageDraw, y_offset: float = 0.0) -> None:
    """Dibuja una nube grande bien esponjosa con arcos limpios sin costuras internas."""
    # Círculos que forman la nube (centros y radios)
    # Base inferior en y ~ 72 + y_offset
    base_y = 72.0 + y_offset
    lobes: List[Tuple[float, float, float]] = [
        (30.0, base_y - 13.0, 15.0),   # lóbulo izquierdo
        (43.0, base_y - 25.0, 17.0),   # arriba-izquierda
        (65.0, base_y - 31.0, 21.0),   # cúpula central alta
        (87.0, base_y - 23.0, 16.5),   # arriba-derecha
        (98.5, base_y - 12.0, 14.0),   # lóbulo derecho
    ]

    # Paso 1: dibujar contorno negro externo combinando círculos + rectángulo base
    pad_px = STROKE * 0.5 / SCALE
    for cx, cy, r in lobes:
        rr = r + pad_px
        draw.ellipse(pt(cx - rr, cy - rr) + pt(cx + rr, cy + rr), fill=BLACK)
    draw.rounded_rectangle(
        pt(27.0 - pad_px, base_y - 18.0) + pt(101.0 + pad_px, base_y + 2.0 + pad_px),
        radius=(10.0 + pad_px) * SCALE,
        fill=BLACK,
    )

    # Paso 2: rellenar el interior en blanco (encogiendo por pad_px para grosor uniforme)
    inset = pad_px
    for cx, cy, r in lobes:
        rr = r - inset
        draw.ellipse(pt(cx - rr, cy - rr) + pt(cx + rr, cy + rr), fill=WHITE)
    draw.rounded_rectangle(
        pt(27.0 + inset, base_y - 18.0) + pt(101.0 - inset, base_y + 2.0 - inset),
        radius=max(1, int(round((10.0 - inset) * SCALE))),
        fill=WHITE,
    )


def draw_cloud_face(draw: ImageDraw.ImageDraw, y_offset: float = 0.0, big_smile: bool = False) -> None:
    """Dibuja la carita tierna en el centro de la nube."""
    cx = 64.0
    eye_y = 50.0 + y_offset

    if not big_smile:
        # Frame A: ojitos redondos brillantes + mejillas suaves + sonrisita dulce
        for ex in (cx - 12.5, cx + 12.5):
            r = 3.8
            draw.ellipse(pt(ex - r, eye_y - r) + pt(ex + r, eye_y + r), fill=BLACK)
            draw.ellipse(pt(ex - 2.0, eye_y - 2.2) + pt(ex - 0.2, eye_y - 0.4), fill=WHITE)

        # Rayitas sutiles de mejillas
        for mx in (cx - 20.5, cx + 17.5):
            draw_thick_curve(draw, [(mx, eye_y + 6.5), (mx + 3.0, eye_y + 4.5)], width=1.8 * SCALE, fill=BLACK)

        # Sonrisita tierna
        draw_thick_curve(
            draw,
            quadratic_bezier((cx - 5.5, eye_y + 6.5), (cx, eye_y + 12.0), (cx + 5.5, eye_y + 6.5)),
            width=THIN_STROKE,
            fill=BLACK,
        )
    else:
        # Frame B: ojitos alegres arqueados + sonrisa abierta grande
        for ex in (cx - 13.0, cx + 13.0):
            draw_thick_curve(
                draw,
                quadratic_bezier((ex - 5.0, eye_y + 1.2), (ex, eye_y - 5.5), (ex + 5.0, eye_y + 1.2)),
                width=2.8 * SCALE,
                fill=BLACK,
            )

        # Sonrisa abierta grande
        mouth_y = eye_y + 5.5
        mouth_pts = (
            [(cx - 8.5, mouth_y), (cx + 8.5, mouth_y)]
            + quadratic_bezier((cx + 8.5, mouth_y), (cx + 8.0, mouth_y + 10.5), (cx, mouth_y + 10.5), steps=12)
            + quadratic_bezier((cx, mouth_y + 10.5), (cx - 8.0, mouth_y + 10.5), (cx - 8.5, mouth_y), steps=12)
        )
        draw_filled_closed_curve(draw, mouth_pts, fill=BLACK, outline=BLACK, width=1.8 * SCALE)
        # Lengüita blanca abajo dentro de la boca
        draw.ellipse(pt(cx - 4.0, mouth_y + 5.8) + pt(cx + 4.0, mouth_y + 9.4), fill=WHITE)


def draw_raindrop(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float = 5.5) -> None:
    """Dibuja una gotita de lluvia simpática con brillo blanco."""
    pts = (
        quadratic_bezier((cx, cy - size), (cx + size * 0.9, cy + size * 0.1), (cx + size * 0.72, cy + size * 0.55), steps=10)
        + quadratic_bezier((cx + size * 0.72, cy + size * 0.55), (cx, cy + size * 1.15), (cx - size * 0.72, cy + size * 0.55), steps=10)
        + quadratic_bezier((cx - size * 0.72, cy + size * 0.55), (cx - size * 0.9, cy + size * 0.1), (cx, cy - size), steps=10)
    )
    draw_filled_closed_curve(draw, pts, fill=BLACK, outline=BLACK, width=1.5 * SCALE)
    # Puntito de brillo blanco
    draw.ellipse(pt(cx - 1.4, cy + 1.2) + pt(cx - 0.1, cy + 3.0), fill=WHITE)


def draw_frame_a() -> Image.Image:
    img, draw = new_hi_canvas()
    draw_fluffy_cloud(draw, y_offset=0.0)
    draw_cloud_face(draw, y_offset=0.0, big_smile=False)
    return finalize_1bit(img)


def draw_frame_b() -> Image.Image:
    img, draw = new_hi_canvas()
    draw_fluffy_cloud(draw, y_offset=0.0)
    draw_cloud_face(draw, y_offset=0.0, big_smile=True)

    # 7 gotitas de lluvia simpáticas en dos filas escalonadas debajo
    row1_x = (30.0, 52.5, 75.5, 98.0)
    for x in row1_x:
        draw_raindrop(draw, x, 88.0, size=5.4)

    row2_x = (41.0, 64.0, 87.0)
    for x in row2_x:
        draw_raindrop(draw, x, 108.0, size=5.4)

    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("nube", img_a, img_b)
    print(f"Guardado: {pa}")
    print(f"Guardado: {pb}")


if __name__ == "__main__":
    main()
