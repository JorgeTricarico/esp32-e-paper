"""Generador de sprites 1-bit (128x128) para el Xilofono (xilofono_a.png y xilofono_b.png)."""

from __future__ import annotations

import math
from typing import List

try:
    from ._style import (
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


def _draw_xylophone(draw) -> None:
    """Dibuja la base trapezoidal y las 7 barritas decrecientes con tornillos."""
    # Base trapezoidal con profundidad 3D
    base_front = [
        (13.0, 49.0),
        (115.0, 60.0),
        (115.0, 77.0),
        (13.0, 88.0),
    ]
    base_lip = [
        (13.0, 88.0),
        (115.0, 77.0),
        (115.0, 82.5),
        (13.0, 94.0),
    ]
    draw_filled_closed_curve(draw, base_lip, fill=BLACK, outline=BLACK, width=THIN_STROKE)
    draw_filled_closed_curve(draw, base_front, fill=WHITE, outline=BLACK, width=STROKE)

    # Rieles oscuros detras de las barritas
    draw_thick_curve(draw, [(16.0, 56.0), (112.0, 64.0)], width=4.2 * SCALE, fill=BLACK)
    draw_thick_curve(draw, [(16.0, 81.0), (112.0, 73.0)], width=4.2 * SCALE, fill=BLACK)

    # 7 barritas de izquierda (grande) a derecha (chica)
    cy = 67.5
    bar_w = 10.6
    x_centers = [21.5, 35.5, 49.5, 63.5, 77.5, 91.5, 105.5]
    heights = [52.0, 47.0, 42.0, 37.0, 32.0, 28.0, 24.0]

    for bx, bh in zip(x_centers, heights):
        y0 = cy - bh * 0.5
        y1 = cy + bh * 0.5
        x0 = bx - bar_w * 0.5
        x1 = bx + bar_w * 0.5
        draw.rounded_rectangle(
            pt(x0, y0) + pt(x1, y1),
            radius=3.0 * SCALE,
            fill=WHITE,
            outline=BLACK,
            width=int(round(STROKE * 0.90)),
        )
        # Puntitos de tornillos arriba y abajo de cada barra
        screw_r = 1.40
        for sy in (y0 + 4.8, y1 - 4.8):
            draw.ellipse(
                pt(bx - screw_r, sy - screw_r) + pt(bx + screw_r, sy + screw_r),
                fill=BLACK,
            )


def _draw_mallet(draw, head_x: float, head_y: float, tail_x: float, tail_y: float, halo: bool = False) -> None:
    """Dibuja una baqueta con mango redondeado y cabeza negra brillante."""
    r = 4.8
    if halo:
        draw_thick_curve(draw, [(tail_x, tail_y), (head_x, head_y)], width=6.2 * SCALE, fill=WHITE)
        rw = r + 2.0
        draw.ellipse(pt(head_x - rw, head_y - rw) + pt(head_x + rw, head_y + rw), fill=WHITE)

    # Mango
    draw_thick_curve(draw, [(tail_x, tail_y), (head_x, head_y)], width=3.2 * SCALE, fill=BLACK)
    # Cabeza redonda
    draw.ellipse(pt(head_x - r, head_y - r) + pt(head_x + r, head_y + r), fill=BLACK)
    # Pequeno brillo blanco en la cabeza
    draw.ellipse(pt(head_x - 2.3, head_y - 2.3) + pt(head_x - 0.5, head_y - 0.5), fill=WHITE)


def _draw_impact_burst(draw, cx: float, cy: float, side: str) -> None:
    """Dibuja 3 rayitas de impacto alejadas del mango de la baqueta."""
    angles = (-100.0, -68.0, -36.0) if side == "left" else (-144.0, -112.0, -80.0)
    for ang_deg in angles:
        rad = math.radians(ang_deg)
        dx, dy = math.cos(rad), math.sin(rad)
        p0 = (cx + dx * 7.8, cy + dy * 7.8)
        p1 = (cx + dx * 12.8, cy + dy * 12.8)
        draw_thick_curve(draw, [p0, p1], width=THIN_STROKE * 0.9, fill=BLACK)


def _draw_notehead(draw, cx: float, cy: float) -> None:
    """Dibuja una cabeza de nota ovalada ligeramente inclinada."""
    rx, ry = 4.2, 3.0
    ang = math.radians(-22.0)
    ca, sa = math.cos(ang), math.sin(ang)
    pts: List[Point] = []
    for i in range(20):
        t = 2.0 * math.pi * i / 20.0
        lx = rx * math.cos(t)
        ly = ry * math.sin(t)
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    draw.polygon([pt(x, y) for x, y in pts], fill=BLACK)


def _draw_musical_notes(draw) -> None:
    """Dibuja una corchea suelta y un par de corcheas unidas flotando arriba."""
    # Corchea suelta izquierda
    nh_x, nh_y = 44.0, 31.5
    _draw_notehead(draw, nh_x, nh_y)
    stem_top = (nh_x + 3.2, nh_y - 16.0)
    draw_thick_curve(draw, [(nh_x + 3.2, nh_y - 1.0), stem_top], width=2.4 * SCALE, fill=BLACK)
    flag = quadratic_bezier(stem_top, (nh_x + 10.5, nh_y - 12.5), (nh_x + 8.5, nh_y - 5.5), steps=14)
    draw_thick_curve(draw, flag, width=2.8 * SCALE, fill=BLACK)

    # Doble corchea unida derecha
    n1_x, n1_y = 66.0, 30.5
    n2_x, n2_y = 82.0, 26.5
    _draw_notehead(draw, n1_x, n1_y)
    _draw_notehead(draw, n2_x, n2_y)
    t1 = (n1_x + 3.2, n1_y - 15.5)
    t2 = (n2_x + 3.2, n2_y - 15.5)
    draw_thick_curve(draw, [(n1_x + 3.2, n1_y - 1.0), t1], width=2.4 * SCALE, fill=BLACK)
    draw_thick_curve(draw, [(n2_x + 3.2, n2_y - 1.0), t2], width=2.4 * SCALE, fill=BLACK)
    draw_thick_curve(draw, [t1, t2], width=3.8 * SCALE, fill=BLACK)


def draw_frame_a():
    img, draw = new_hi_canvas()
    _draw_xylophone(draw)

    # Dos baquetas apoyadas abajo en reposo
    _draw_mallet(draw, head_x=25.0, head_y=106.0, tail_x=57.0, tail_y=111.0, halo=False)
    _draw_mallet(draw, head_x=103.0, head_y=106.0, tail_x=71.0, tail_y=111.0, halo=False)

    return finalize_1bit(img)


def draw_frame_b():
    img, draw = new_hi_canvas()
    _draw_xylophone(draw)

    # Baquetas levantadas golpeando la barrita 2 (x=35.5) y la barrita 5 (x=77.5)
    _draw_mallet(draw, head_x=35.5, head_y=47.0, tail_x=13.5, tail_y=21.0, halo=True)
    _draw_mallet(draw, head_x=77.5, head_y=54.0, tail_x=109.0, tail_y=27.0, halo=True)

    # Lineas de impacto
    _draw_impact_burst(draw, 35.5, 46.0, side="left")
    _draw_impact_burst(draw, 77.5, 53.0, side="right")

    # Notas musicales flotando arriba
    _draw_musical_notes(draw)

    return finalize_1bit(img)


def main() -> None:
    path_a, path_b = save_sprite_pair("xilofono", draw_frame_a(), draw_frame_b())
    print(f"Generados: {path_a}, {path_b}")


if __name__ == "__main__":
    main()
