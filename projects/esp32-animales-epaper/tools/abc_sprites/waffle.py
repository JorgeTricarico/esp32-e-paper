"""Generador de sprites 1-bit (128x128) para el Waffle (waffle_a.png y waffle_b.png)."""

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


def _ellipse_arc_pts(
    cx: float, cy: float, rx: float, ry: float, a0_deg: float, a1_deg: float, steps: int = 32
) -> List[Point]:
    pts: List[Point] = []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
        pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
    return pts


def _draw_plate(draw) -> None:
    """Dibuja el platito redondo en ligera perspectiva."""
    cx, cy = 64.0, 77.0
    # Pie del plato debajo
    foot_pts = (
        [(cx - 32.0, cy + 20.0)]
        + _ellipse_arc_pts(cx, cy + 12.0, 32.0, 21.0, 155.0, 25.0, steps=28)
        + [(cx + 32.0, cy + 20.0)]
    )
    draw_filled_closed_curve(draw, foot_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Plato principal
    rx, ry = 53.0, 29.0
    draw.ellipse(
        pt(cx - rx, cy - ry) + pt(cx + rx, cy + ry),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )
    # Borde interno sutil del plato
    irx, iry = 44.5, 22.5
    draw.ellipse(
        pt(cx - irx, cy - iry) + pt(cx + irx, cy + iry),
        fill=None,
        outline=BLACK,
        width=int(round(THIN_STROKE * 0.75)),
    )


def _draw_waffle_base(draw) -> None:
    """Dibuja el waffle belga redondo con cuadricula continua y huecos 3D nitidos."""
    cx, cy_top = 64.0, 60.0
    rx, ry = 41.0, 25.0
    wall_h = 8.5

    # Pared lateral 3D del waffle
    side_pts = (
        _ellipse_arc_pts(cx, cy_top, rx, ry, 180.0, 0.0, steps=32)
        + _ellipse_arc_pts(cx, cy_top + wall_h, rx, ry, 0.0, 180.0, steps=32)
    )
    draw_filled_closed_curve(draw, side_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Cara superior del waffle (borde limpio de un solo trazo grueso)
    draw.ellipse(
        pt(cx - rx, cy_top - ry) + pt(cx + rx, cy_top + ry),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )

    # Cuadricula continua recortada dentro de la elipse interna (rx=36.5, ry=21.5)
    grid_rx, grid_ry = 36.5, 21.5
    dx = 10.5
    dy = 7.2

    # Lineas verticales de cuadricula
    for col in range(-3, 4):
        vx = cx + col * dx - dx * 0.5
        if abs(vx - cx) >= grid_rx - 1.5:
            continue
        span_y = grid_ry * math.sqrt(max(0.0, 1.0 - ((vx - cx) / grid_rx) ** 2))
        draw_thick_curve(
            draw,
            [(vx, cy_top - span_y), (vx, cy_top + span_y)],
            width=1.8 * SCALE,
            fill=BLACK,
        )
    # Extra ultima linea vertical derecha
    vx_last = cx + 3.5 * dx
    if abs(vx_last - cx) < grid_rx - 1.5:
        span_y = grid_ry * math.sqrt(max(0.0, 1.0 - ((vx_last - cx) / grid_rx) ** 2))
        draw_thick_curve(
            draw,
            [(vx_last, cy_top - span_y), (vx_last, cy_top + span_y)],
            width=1.8 * SCALE,
            fill=BLACK,
        )

    # Lineas horizontales de cuadricula
    for row in range(-3, 4):
        hy = cy_top + (row - 0.5) * dy
        if abs(hy - cy_top) >= grid_ry - 1.5:
            continue
        span_x = grid_rx * math.sqrt(max(0.0, 1.0 - ((hy - cy_top) / grid_ry) ** 2))
        draw_thick_curve(
            draw,
            [(cx - span_x, hy), (cx + span_x, hy)],
            width=1.8 * SCALE,
            fill=BLACK,
        )

    # Sombras internas 3D en L dentro de cada celda para dar profundidad de waffle
    pw = 6.2
    ph = 3.8
    for col in range(-3, 4):
        px = cx + col * dx
        for row in range(-2, 3):
            py = cy_top + row * dy
            inside = True
            for sx in (-1.0, 1.0):
                for sy in (-1.0, 1.0):
                    ex = (px + sx * (pw * 0.55) - cx) / (grid_rx - 1.0)
                    ey = (py + sy * (ph * 0.55) - cy_top) / (grid_ry - 1.0)
                    if ex * ex + ey * ey > 1.0:
                        inside = False
                        break
                if not inside:
                    break
            if not inside:
                continue

            x0, y0 = px - pw * 0.5, py - ph * 0.5
            x1, y1 = px + pw * 0.5, py + ph * 0.5
            # Sombra L arriba-izquierda dentro de la celda
            draw_thick_curve(
                draw,
                [(x0, y1), (x0, y0), (x1, y0)],
                width=2.1 * SCALE,
                fill=BLACK,
            )


def _draw_syrup_and_butter(draw) -> None:
    """Dibuja chorritos de miel escurriendo por la cuadricula y un cubito de manteca arriba."""
    # Charco estilizado de miel bajo la manteca con 3 chorritos bien definidos
    syrup_pts: List[Point] = (
        cubic_bezier((51.0, 52.0), (50.0, 46.0), (57.0, 44.5), (64.0, 44.5), steps=14)
        + cubic_bezier((64.0, 44.5), (72.0, 44.5), (78.5, 46.5), (77.5, 52.5), steps=14)
        # Chorrito derecho
        + cubic_bezier((77.5, 52.5), (77.0, 58.0), (82.0, 62.0), (81.5, 71.0), steps=14)
        + cubic_bezier((81.5, 71.0), (81.0, 75.5), (76.8, 75.5), (76.5, 71.0), steps=10)
        + cubic_bezier((76.5, 71.0), (76.5, 63.0), (74.0, 57.5), (71.5, 57.5), steps=12)
        # Chorrito central cayendo sobre el frente del waffle
        + cubic_bezier((71.5, 57.5), (69.0, 61.0), (70.5, 80.0), (69.2, 87.5), steps=16)
        + cubic_bezier((69.2, 87.5), (68.8, 91.5), (64.0, 91.5), (64.0, 87.0), steps=10)
        + cubic_bezier((64.0, 87.0), (64.0, 76.0), (63.2, 60.5), (60.5, 58.5), steps=14)
        # Chorrito izquierdo corto
        + cubic_bezier((60.5, 58.5), (58.0, 59.5), (57.0, 71.0), (54.0, 72.5), steps=12)
        + cubic_bezier((54.0, 72.5), (50.2, 73.0), (50.0, 66.5), (52.5, 60.5), steps=12)
        + cubic_bezier((52.5, 60.5), (54.0, 56.5), (51.5, 56.0), (51.0, 52.0), steps=12)
    )

    # Halo blanco para separar nitidamente la miel de la cuadricula
    draw_filled_closed_curve(draw, syrup_pts, fill=BLACK, outline=WHITE, width=4.4 * SCALE)
    draw_filled_closed_curve(draw, syrup_pts, fill=BLACK, outline=BLACK, width=1.6 * SCALE)

    # Brillos curvos blancos sobre la miel
    draw_thick_curve(
        draw,
        quadratic_bezier((66.3, 71.5), (66.8, 79.0), (66.5, 86.0), steps=10),
        width=1.6 * SCALE,
        fill=WHITE,
    )
    draw_thick_curve(
        draw,
        quadratic_bezier((79.0, 63.5), (79.4, 67.8), (79.1, 71.5), steps=8),
        width=1.5 * SCALE,
        fill=WHITE,
    )
    draw_thick_curve(
        draw,
        quadratic_bezier((53.2, 63.5), (53.0, 66.5), (53.5, 69.0), steps=8),
        width=1.4 * SCALE,
        fill=WHITE,
    )

    # Cubito de manteca 3D blanco brillante arriba al centro
    butter_body = [
        (52.5, 42.5),
        (63.5, 36.0),
        (76.0, 41.5),
        (76.0, 48.5),
        (64.5, 54.5),
        (52.5, 49.5),
    ]
    draw_filled_closed_curve(draw, butter_body, fill=WHITE, outline=BLACK, width=STROKE)
    draw_thick_curve(draw, [(52.5, 42.5), (64.5, 48.0), (76.0, 41.5)], width=THIN_STROKE, fill=BLACK)
    draw_thick_curve(draw, [(64.5, 48.0), (64.5, 54.5)], width=THIN_STROKE, fill=BLACK)


def draw_frame_a():
    img, draw = new_hi_canvas()
    _draw_plate(draw)
    _draw_waffle_base(draw)
    return finalize_1bit(img)


def draw_frame_b():
    img, draw = new_hi_canvas()
    _draw_plate(draw)
    _draw_waffle_base(draw)
    _draw_syrup_and_butter(draw)

    # Destellitos de rico bien libres fuera del plato
    draw_sparkle(draw, 21.0, 32.0, r=5.5)
    draw_sparkle(draw, 107.0, 30.0, r=5.8)
    draw_sparkle(draw, 14.0, 54.0, r=4.4)
    draw_sparkle(draw, 114.0, 54.0, r=4.6)

    return finalize_1bit(img)


def main() -> None:
    path_a, path_b = save_sprite_pair("waffle", draw_frame_a(), draw_frame_b())
    print(f"Generados: {path_a}, {path_b}")


if __name__ == "__main__":
    main()
