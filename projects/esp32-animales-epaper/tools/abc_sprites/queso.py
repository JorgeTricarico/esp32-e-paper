"""Generador de sprites 1-bit (128x128) para QUESO (queso_a.png y queso_b.png)."""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import ImageDraw

try:
    from tools.abc_sprites._style import (
        BLACK,
        SCALE,
        STROKE,
        THIN_STROKE,
        WHITE,
        cubic_bezier,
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
    from _style import (
        BLACK,
        SCALE,
        STROKE,
        THIN_STROKE,
        WHITE,
        cubic_bezier,
        draw_filled_closed_curve,
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        quadratic_bezier,
        save_sprite_pair,
    )


def draw_3d_hole(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    depth_dx: float = 0.0,
    depth_dy: float = 1.8,
) -> None:
    """Dibuja un agujero redondo/ovalado con profundidad 3D en 1-bit limpio."""
    draw.ellipse(pt(cx - rx, cy - ry) + pt(cx + rx, cy + ry), fill=BLACK)
    if rx >= 4.2:
        inner_rx = max(1.5, rx - 1.8)
        inner_ry = max(1.2, ry - 1.5)
        draw.ellipse(
            pt(cx + depth_dx - inner_rx, cy + depth_dy - inner_ry)
            + pt(cx + depth_dx + inner_rx, cy + depth_dy + inner_ry),
            fill=WHITE,
        )
        draw.ellipse(
            pt(cx - inner_rx * 0.92, cy - inner_ry * 0.95)
            + pt(cx + inner_rx * 0.92, cy + inner_ry * 0.65),
            fill=BLACK,
        )
        draw.ellipse(
            pt(cx - rx, cy - ry) + pt(cx + rx, cy + ry),
            fill=None,
            outline=BLACK,
            width=int(round(2.0 * SCALE)),
        )


def draw_cheese_wedge(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la cuna de queso gruyere 3D comun a Frame A y Frame B."""
    wedge_outer = (
        quadratic_bezier((16, 73), (54, 59), (95, 45), steps=20)
        + quadratic_bezier((95, 45), (112, 49), (113, 69), steps=18)
        + [(113, 95)]
        + quadratic_bezier((113, 95), (113, 101), (106, 101), steps=10)
        + quadratic_bezier((106, 101), (62, 100), (20, 95), steps=20)
        + quadratic_bezier((20, 95), (15, 94), (15, 89), steps=10)
        + [(15, 77)]
        + quadratic_bezier((15, 77), (15, 73), (19, 72), steps=10)
    )
    draw_filled_closed_curve(draw, wedge_outer, fill=WHITE, outline=BLACK, width=STROKE)

    # Arista frontal superior (divide la cara superior de la cara frontal)
    front_top_edge = quadratic_bezier((16, 75), (65, 72), (112, 69), steps=24)
    draw_thick_curve(draw, front_top_edge, width=STROKE * 0.92, fill=BLACK)

    # --- Agujeros en la cara superior ---
    draw_3d_hole(draw, cx=74.0, cy=59.5, rx=11.5, ry=5.8, depth_dx=0.0, depth_dy=1.6)
    draw_3d_hole(draw, cx=46.0, cy=65.0, rx=5.2, ry=2.9, depth_dx=0.0, depth_dy=1.1)
    draw.ellipse(pt(89.0, 50.5) + pt(95.8, 54.6), fill=BLACK)

    # --- Agujeros en la cara frontal ---
    draw_3d_hole(draw, cx=41.0, cy=86.5, rx=6.6, ry=6.3, depth_dx=0.5, depth_dy=1.4)
    draw_3d_hole(draw, cx=83.0, cy=85.5, rx=6.2, ry=5.9, depth_dx=0.4, depth_dy=1.3)
    draw.ellipse(pt(22.0, 82.0) + pt(28.5, 88.5), fill=BLACK)
    draw.ellipse(pt(97.5, 76.0) + pt(105.0, 83.2), fill=BLACK)

    # Muesca semicircular en la base inferior frontal
    notch_cx, notch_cy, notch_r = 62.5, 100.5, 5.2
    draw.ellipse(
        pt(notch_cx - notch_r, notch_cy - notch_r) + pt(notch_cx + notch_r, notch_cy + notch_r),
        fill=WHITE,
    )
    arc_pts = quadratic_bezier(
        (notch_cx - notch_r, notch_cy),
        (notch_cx, notch_cy - notch_r * 1.9),
        (notch_cx + notch_r, notch_cy),
        steps=18,
    )
    draw_thick_curve(draw, arc_pts, width=STROKE * 0.85, fill=BLACK)
    draw.rectangle(
        pt(notch_cx - notch_r + 1.2, notch_cy + 0.8) + pt(notch_cx + notch_r - 1.2, notch_cy + notch_r + 3.0),
        fill=WHITE,
    )


def draw_mouse_peeking(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja un ratoncito tierno asomando desde el agujero superior del queso."""
    mx = 74.0

    # Hombritos/cuerpo blanco asomando desde dentro del agujero
    body_pts = (
        quadratic_bezier((mx - 10.5, 60.0), (mx - 11.0, 48.0), (mx - 8.0, 46.0), steps=12)
        + [(mx + 8.0, 46.0)]
        + quadratic_bezier((mx + 8.0, 46.0), (mx + 11.0, 48.0), (mx + 10.5, 60.0), steps=12)
    )
    draw_filled_closed_curve(draw, body_pts, fill=WHITE, outline=BLACK, width=STROKE * 0.9)

    # Orejitas redondas grandes (blanco limpio por dentro, detalle interior sutil)
    for sign in (-1, 1):
        ex = mx + sign * 13.5
        ey = 26.0
        er = 7.6
        draw.ellipse(
            pt(ex - er, ey - er) + pt(ex + er, ey + er),
            fill=WHITE,
            outline=BLACK,
            width=int(round(3.0 * SCALE)),
        )
        # Curvita interior delicada dejando abundante blanco
        ir = 4.2
        draw.arc(
            pt(ex - ir, ey - ir) + pt(ex + ir, ey + ir),
            start=190 if sign == -1 else 250,
            end=40 if sign == -1 else 100,
            fill=BLACK,
            width=int(round(1.5 * SCALE)),
        )

    # Cabecita ovalada ancha y tierna
    hx0, hy0 = pt(mx - 14.5, 27.5)
    hx1, hy1 = pt(mx + 14.5, 51.0)
    draw.ellipse((hx0, hy0, hx1, hy1), fill=WHITE, outline=BLACK, width=int(round(STROKE)))

    # Ojitos redondos brillantes
    for sign in (-1, 1):
        ox = mx + sign * 5.8
        oy = 36.8
        r = 2.5
        draw.ellipse(pt(ox - r, oy - r) + pt(ox + r, oy + r), fill=BLACK)
        draw.ellipse(pt(ox - 1.2, oy - 1.4) + pt(ox + 0.4, oy + 0.2), fill=WHITE)

    # Naricita ovalada tierna
    draw.ellipse(pt(mx - 2.3, 40.5) + pt(mx + 2.3, 43.8), fill=BLACK)

    # Sonrisita tierna (:3) bien centrada y separada del borde
    draw_thick_curve(
        draw,
        quadratic_bezier((mx - 4.0, 44.5), (mx - 2.0, 47.2), (mx, 44.5)),
        width=1.8 * SCALE,
        fill=BLACK,
    )
    draw_thick_curve(
        draw,
        quadratic_bezier((mx, 44.5), (mx + 2.0, 47.2), (mx + 4.0, 44.5)),
        width=1.8 * SCALE,
        fill=BLACK,
    )

    # Bigotes finitos (en espacio libre sobre el queso)
    for sign in (-1, 1):
        draw_thick_curve(
            draw,
            quadratic_bezier((mx + sign * 11.5, 38.5), (mx + sign * 17.5, 37.0), (mx + sign * 23.5, 35.5)),
            width=1.8 * SCALE,
            fill=BLACK,
        )
        draw_thick_curve(
            draw,
            quadratic_bezier((mx + sign * 12.2, 41.2), (mx + sign * 18.5, 41.2), (mx + sign * 24.5, 41.2)),
            width=1.8 * SCALE,
            fill=BLACK,
        )
        draw_thick_curve(
            draw,
            quadratic_bezier((mx + sign * 11.5, 44.0), (mx + sign * 17.0, 45.2), (mx + sign * 22.5, 46.8)),
            width=1.8 * SCALE,
            fill=BLACK,
        )

    # Manitas blancas apoyadas sobre el borde delantero del agujero
    for sign in (-1, 1):
        px = mx + sign * 6.5
        py = 62.2
        draw.ellipse(
            pt(px - 3.4, py - 2.3) + pt(px + 3.4, py + 2.3),
            fill=WHITE,
            outline=BLACK,
            width=int(round(2.0 * SCALE)),
        )

    # Lineas onduladas suaves arriba (curvas en S claras y fluidas)
    wave_left = cubic_bezier((51.0, 16.5), (56.0, 11.5), (50.0, 9.0), (55.5, 6.0), steps=24)
    wave_mid = cubic_bezier((73.0, 15.0), (78.0, 10.5), (71.5, 8.5), (76.5, 5.5), steps=24)
    wave_right = cubic_bezier((94.0, 17.0), (99.0, 12.0), (93.0, 9.5), (98.5, 6.5), steps=24)
    for w_pts in (wave_left, wave_mid, wave_right):
        draw_thick_curve(draw, w_pts, width=2.0 * SCALE, fill=BLACK)


def draw_frame_a():
    img, draw = new_hi_canvas(WHITE)
    draw_cheese_wedge(draw)
    draw_thick_curve(draw, [(14.0, 105.0), (114.0, 105.0)], width=THIN_STROKE * 0.85, fill=BLACK)
    return finalize_1bit(img)


def draw_frame_b():
    img, draw = new_hi_canvas(WHITE)
    draw_cheese_wedge(draw)
    draw_thick_curve(draw, [(14.0, 105.0), (114.0, 105.0)], width=THIN_STROKE * 0.85, fill=BLACK)
    draw_mouse_peeking(draw)
    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("queso", img_a, img_b)
    print(f"Generado queso: {pa}, {pb}")


if __name__ == "__main__":
    main()
