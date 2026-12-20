"""Generador de sprites 1-bit (128x128) para 'isla' (isla_a.png y isla_b.png)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List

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
        draw_motion_lines,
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
        draw_motion_lines,
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        quadratic_bezier,
        save_sprite_pair,
    )


def draw_sand_mound(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja el montículo de arena redondeado."""
    sand_pts = (
        cubic_bezier((21.0, 100.0), (34.0, 81.0), (92.0, 81.0), (107.0, 100.0), steps=30)
        + [(21.0, 100.0)]
    )
    draw_filled_closed_curve(draw, sand_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Pequeños trazos de textura de arena
    draw_thick_curve(draw, quadratic_bezier((38.0, 93.0), (45.0, 91.5), (51.0, 93.0)), width=1.8 * SCALE, fill=BLACK)
    draw_thick_curve(draw, quadratic_bezier((74.0, 94.0), (81.0, 92.5), (87.0, 94.0)), width=1.8 * SCALE, fill=BLACK)


def draw_water(draw: ImageDraw.ImageDraw, wavy: bool = False) -> None:
    """Dibuja el agua tranquila (Frame A) o con olitas más marcadas (Frame B)."""
    if not wavy:
        # Agua tranquila: líneas largas muy suaves
        draw_thick_curve(draw, [(10.0, 101.0), (118.0, 101.0)], width=STROKE, fill=BLACK)
        draw_thick_curve(draw, [(18.0, 109.0), (54.0, 109.0)], width=THIN_STROKE, fill=BLACK)
        draw_thick_curve(draw, [(68.0, 109.0), (110.0, 109.0)], width=THIN_STROKE, fill=BLACK)
        draw_thick_curve(draw, [(32.0, 117.0), (96.0, 117.0)], width=THIN_STROKE, fill=BLACK)
        return

    # Frame B: olitas rítmicas bien marcadas
    def wave_row(y0: float, x_start: float, x_end: float, count: int, amp: float, width: float) -> None:
        pts: List[Point] = []
        step_w = (x_end - x_start) / count
        for i in range(count):
            xa = x_start + i * step_w
            xb = xa + step_w
            xm = (xa + xb) * 0.5
            seg = quadratic_bezier((xa, y0), (xm, y0 - amp), (xb, y0), steps=10)
            if i == 0:
                pts.extend(seg)
            else:
                pts.extend(seg[1:])
        draw_thick_curve(draw, pts, width=width, fill=BLACK)

    wave_row(102.0, 9.0, 119.0, count=6, amp=4.0, width=STROKE)
    wave_row(110.5, 16.0, 112.0, count=5, amp=3.5, width=THIN_STROKE)
    wave_row(118.0, 28.0, 100.0, count=4, amp=3.0, width=THIN_STROKE)


def _draw_palm_leaf(
    draw: ImageDraw.ImageDraw,
    base: Point,
    tip: Point,
    bend: Point,
    half_width: float = 5.5,
) -> None:
    """Dibuja una hoja de palmera arqueada blanca con contorno grueso y nervadura."""
    spine = quadratic_bezier(base, bend, tip, steps=20)
    upper: List[Point] = []
    lower: List[Point] = []
    n = len(spine) - 1
    for i, (px, py) in enumerate(spine):
        t = i / n
        # Tangente aproximada
        p_prev = spine[max(0, i - 1)]
        p_next = spine[min(n, i + 1)]
        tx = p_next[0] - p_prev[0]
        ty = p_next[1] - p_prev[1]
        length = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / length, tx / length
        w = math.sin(math.pi * t) * half_width
        upper.append((px + nx * w, py + ny * w))
        lower.append((px - nx * w, py - ny * w))

    poly = upper + list(reversed(lower[1:-1]))
    draw_filled_closed_curve(draw, poly, fill=WHITE, outline=BLACK, width=2.8 * SCALE)
    draw_thick_curve(draw, spine[2:-2], width=1.6 * SCALE, fill=BLACK)


def draw_palm_tree(draw: ImageDraw.ImageDraw, sway: float = 0.0) -> None:
    """Dibuja la palmera alta con anillos en el tronco, cocos y hojas grandes."""
    base_x, base_y = 58.0, 86.0
    top_x, top_y = 65.0 + sway, 37.0 + abs(sway) * 0.2

    # Lados izquierdo y derecho del tronco curvado
    left_edge = cubic_bezier(
        (base_x - 5.2, base_y),
        (base_x - 4.5 + sway * 0.25, 68.0),
        (top_x - 3.5, 52.0),
        (top_x - 2.6, top_y),
        steps=20,
    )
    right_edge = cubic_bezier(
        (top_x + 2.6, top_y),
        (top_x + 3.0, 52.0),
        (base_x + 4.8 + sway * 0.25, 68.0),
        (base_x + 5.2, base_y),
        steps=20,
    )
    trunk_poly = left_edge + right_edge
    draw_filled_closed_curve(draw, trunk_poly, fill=WHITE, outline=BLACK, width=STROKE)

    # Anillos característicos del tronco
    for idx in (4, 8, 12, 16):
        lx, ly = left_edge[idx]
        rx, ry = right_edge[len(right_edge) - 1 - idx]
        mx = (lx + rx) * 0.5
        my = (ly + ry) * 0.5 + 1.8
        draw_thick_curve(draw, quadratic_bezier((lx + 0.8, ly), (mx, my), (rx - 0.8, ry), steps=8), width=1.8 * SCALE, fill=BLACK)

    # Hojas grandes bien definidas (5 hojas radiantes desde top)
    leaves = [
        # Izquierda baja
        ((top_x - 1.0, top_y + 1.0), (top_x - 33.0 + sway * 0.3, top_y + 16.0 - sway * 0.2), (top_x - 19.0, top_y - 3.0), 6.2),
        # Izquierda alta
        ((top_x - 1.0, top_y), (top_x - 27.0 + sway * 0.5, top_y - 12.0 - sway * 0.3), (top_x - 16.0, top_y - 14.0), 5.8),
        # Arriba / centro
        ((top_x, top_y - 1.0), (top_x + 4.0 + sway * 0.7, top_y - 25.0), (top_x - 1.0 + sway * 0.4, top_y - 17.0), 5.4),
        # Derecha alta
        ((top_x + 1.0, top_y), (top_x + 31.0 + sway * 0.5, top_y - 9.0 + sway * 0.35), (top_x + 18.0 + sway * 0.3, top_y - 13.0), 5.8),
        # Derecha baja
        ((top_x + 1.0, top_y + 1.0), (top_x + 35.0 + sway * 0.4, top_y + 17.0 + sway * 0.45), (top_x + 21.0 + sway * 0.3, top_y - 1.0), 6.2),
    ]
    for b, t, c, hw in leaves:
        _draw_palm_leaf(draw, b, t, c, half_width=hw)

    # 3 cocos debajo de la copa con halo blanco para separarlos de las nervaduras
    coconuts = [
        (top_x - 4.4, top_y + 4.4),
        (top_x + 4.4, top_y + 4.4),
        (top_x, top_y + 8.0),
    ]
    r_co = 3.9
    r_halo = 5.3
    for cx_c, cy_c in coconuts:
        draw.ellipse(pt(cx_c - r_halo, cy_c - r_halo) + pt(cx_c + r_halo, cy_c + r_halo), fill=WHITE)
    for cx_c, cy_c in coconuts:
        draw.ellipse(pt(cx_c - r_co, cy_c - r_co) + pt(cx_c + r_co, cy_c + r_co), fill=BLACK, outline=BLACK)
        draw.ellipse(pt(cx_c - 1.7, cy_c - 1.9) + pt(cx_c - 0.2, cy_c - 0.4), fill=WHITE)


def draw_sun(draw: ImageDraw.ImageDraw, cx: float = 21.0, cy: float = 21.0) -> None:
    """Dibuja un solecito simpático arriba a la izquierda (Frame B)."""
    r_sun = 7.8
    # Rayos alternados alrededor del sol
    for i in range(8):
        ang = i * (math.pi / 4.0)
        r0 = r_sun + 2.8
        r1 = r_sun + (6.2 if i % 2 == 0 else 4.8)
        p0 = (cx + math.cos(ang) * r0, cy + math.sin(ang) * r0)
        p1 = (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)
        draw_thick_curve(draw, [p0, p1], width=2.2 * SCALE, fill=BLACK)

    draw.ellipse(
        pt(cx - r_sun, cy - r_sun) + pt(cx + r_sun, cy + r_sun),
        fill=WHITE,
        outline=BLACK,
        width=int(round(THIN_STROKE)),
    )


def draw_frame_a() -> Image.Image:
    img, draw = new_hi_canvas()
    draw_palm_tree(draw, sway=0.0)
    draw_sand_mound(draw)
    draw_water(draw, wavy=False)
    return finalize_1bit(img)


def draw_frame_b() -> Image.Image:
    img, draw = new_hi_canvas()
    draw_sun(draw, cx=21.0, cy=21.0)
    draw_palm_tree(draw, sway=6.5)
    # Brisa / líneas de movimiento bien separadas de la hoja derecha
    draw_motion_lines(draw, [[(101.0, 21.0), (111.0, 19.0)], [(105.0, 27.0), (115.0, 26.0)]], width=2.0 * SCALE)
    draw_sand_mound(draw)
    draw_water(draw, wavy=True)
    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("isla", img_a, img_b)
    print(f"Guardado: {pa}")
    print(f"Guardado: {pb}")


if __name__ == "__main__":
    main()
