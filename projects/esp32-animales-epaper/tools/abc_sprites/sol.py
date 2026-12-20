"""Generador de sprites 1-bit (128x128) para SOL (sol_a.png y sol_b.png)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List, Tuple

from PIL import ImageDraw

try:
    from tools.abc_sprites._style import (
        BLACK,
        SCALE,
        STROKE,
        THIN_STROKE,
        WHITE,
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
    from _style import (
        BLACK,
        SCALE,
        STROKE,
        THIN_STROKE,
        WHITE,
        draw_filled_closed_curve,
        draw_sparkle,
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        quadratic_bezier,
        save_sprite_pair,
    )

Point = Tuple[float, float]


def polar(cx: float, cy: float, r: float, deg: float) -> Point:
    rad = math.radians(deg)
    return (cx + r * math.cos(rad), cy + r * math.sin(rad))


def draw_sun_ray(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    angle_deg: float,
    r_inner: float,
    r_outer: float,
    half_angle_deg: float = 9.5,
) -> None:
    """Dibuja un rayo triangular con esquinas y punta suavemente redondeadas."""
    p_left = polar(cx, cy, r_inner, angle_deg - half_angle_deg)
    p_right = polar(cx, cy, r_inner, angle_deg + half_angle_deg)
    p_mid_base = polar(cx, cy, r_inner - 0.6, angle_deg)

    # Punta redondeada con Bezier cuadratica cerca de r_outer
    p_tip_l = polar(cx, cy, r_outer - 3.5, angle_deg - half_angle_deg * 0.24)
    p_tip_c = polar(cx, cy, r_outer + 0.5, angle_deg)
    p_tip_r = polar(cx, cy, r_outer - 3.5, angle_deg + half_angle_deg * 0.24)

    pts: List[Point] = (
        quadratic_bezier(p_left, p_mid_base, p_right, steps=8)
        + [p_tip_r]
        + quadratic_bezier(p_tip_r, p_tip_c, p_tip_l, steps=10)
    )
    draw_filled_closed_curve(draw, pts, fill=WHITE, outline=BLACK, width=3.0 * SCALE)


def draw_happy_eye(draw: ImageDraw.ImageDraw, ex: float, ey: float, r: float = 3.8) -> None:
    """Dibuja un ojo redondo con doble brillo estilo libro infantil."""
    draw.ellipse(pt(ex - r, ey - r) + pt(ex + r, ey + r), fill=BLACK)
    draw.ellipse(pt(ex - 2.1, ey - 2.3) + pt(ex - 0.1, ey - 0.3), fill=WHITE)
    draw.ellipse(pt(ex + 0.7, ey + 0.7) + pt(ex + 1.8, ey + 1.8), fill=WHITE)


def draw_sun_core(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_sun: float = 28.0) -> None:
    """Dibuja el disco central del sol con contorno grueso."""
    draw.ellipse(
        pt(cx - r_sun, cy - r_sun) + pt(cx + r_sun, cy + r_sun),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )


def draw_frame_a():
    img, draw = new_hi_canvas(WHITE)
    cx, cy = 64.0, 64.0

    # 12 rayos uniformes alrededor
    for i in range(12):
        draw_sun_ray(draw, cx, cy, angle_deg=i * 30.0, r_inner=33.0, r_outer=48.5, half_angle_deg=9.5)

    draw_sun_core(draw, cx, cy, r_sun=28.0)

    # Carita sonriente simpatica
    draw_happy_eye(draw, cx - 9.5, cy - 4.5, r=3.8)
    draw_happy_eye(draw, cx + 9.5, cy - 4.5, r=3.8)

    # Mejillas suaves (pequenas curvita/rayitas a los lados)
    for sign in (-1, 1):
        bx = cx + sign * 15.5
        by = cy + 2.5
        draw_thick_curve(draw, [(bx - 1.5, by + 1.2), (bx + 1.5, by - 1.2)], width=1.8 * SCALE, fill=BLACK)

    # Sonrisa dulce
    smile_pts = quadratic_bezier((cx - 9.0, cy + 5.5), (cx, cy + 15.5), (cx + 9.0, cy + 5.5), steps=24)
    draw_thick_curve(draw, smile_pts, width=3.0 * SCALE, fill=BLACK)

    return finalize_1bit(img)


def draw_frame_b():
    img, draw = new_hi_canvas(WHITE)
    cx, cy = 64.0, 64.0

    # 12 rayos alternados: largos (56.5) y medianos (44.0)
    for i in range(12):
        if i % 2 == 0:
            draw_sun_ray(draw, cx, cy, angle_deg=i * 30.0, r_inner=33.0, r_outer=56.5, half_angle_deg=9.0)
        else:
            draw_sun_ray(draw, cx, cy, angle_deg=i * 30.0, r_inner=33.0, r_outer=44.0, half_angle_deg=9.5)

    # Destellitos entre los rayos largos (mas alla de los rayos medianos)
    for deg in (30.0, 150.0, 210.0, 330.0):
        sx, sy = polar(cx, cy, 53.5, deg)
        draw_sparkle(draw, sx, sy, r=4.3, fill=BLACK, width=THIN_STROKE)

    draw_sun_core(draw, cx, cy, r_sun=28.0)

    # Ojo izquierdo guinando feliz ^
    wink_pts = quadratic_bezier((cx - 14.0, cy - 2.5), (cx - 9.5, cy - 10.5), (cx - 5.0, cy - 2.5), steps=20)
    draw_thick_curve(draw, wink_pts, width=3.0 * SCALE, fill=BLACK)

    # Ojo derecho abierto con brillo
    draw_happy_eye(draw, cx + 9.5, cy - 4.5, r=3.9)

    # Sonrisa grande abierta radiante con lenguita
    mouth_pts = (
        quadratic_bezier((cx - 11.5, cy + 4.5), (cx, cy + 6.0), (cx + 11.5, cy + 4.5), steps=14)
        + quadratic_bezier((cx + 11.5, cy + 4.5), (cx + 10.5, cy + 18.0), (cx, cy + 18.0), steps=14)
        + quadratic_bezier((cx, cy + 18.0), (cx - 10.5, cy + 18.0), (cx - 11.5, cy + 4.5), steps=14)
    )
    draw_filled_closed_curve(draw, mouth_pts, fill=BLACK, outline=BLACK, width=2.0 * SCALE)
    # Lenguita blanca dentro de la boca abierta
    draw.ellipse(pt(cx - 5.5, cy + 11.8) + pt(cx + 5.5, cy + 16.5), fill=WHITE)

    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("sol", img_a, img_b)
    print(f"Generado sol: {pa}, {pb}")


if __name__ == "__main__":
    main()
