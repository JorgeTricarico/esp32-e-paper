"""Generador de sprites 1-bit (128x128) para la Uva (uva_a.png y uva_b.png)."""

from __future__ import annotations

import math
from typing import List, Sequence, Tuple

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


def _rotate_points(
    points: Sequence[Point], cx: float, cy: float, angle_deg: float
) -> List[Point]:
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    out: List[Point] = []
    for x, y in points:
        rx = x * ca - y * sa + cx
        ry = x * sa + y * ca + cy
        out.append((rx, ry))
    return out


def _draw_vine_stem(draw, curl_offset: float = 0.0) -> None:
    """Dibuja el tallito curvo superior y un zarcillo en espiral."""
    # Tallito principal con relleno blanco y contorno grueso
    left_edge = quadratic_bezier((55.0, 46.0), (52.0, 26.0), (45.0, 14.0), steps=20)
    top_cap = quadratic_bezier((45.0, 14.0), (49.5, 11.0), (54.0, 14.0), steps=10)
    right_edge = quadratic_bezier((54.0, 14.0), (60.0, 26.0), (63.5, 46.0), steps=20)
    stem_pts = left_edge + top_cap + right_edge
    draw_filled_closed_curve(draw, stem_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Zarcillo en espiral hacia la izquierda
    co = curl_offset
    tendril = (
        cubic_bezier(
            (52.0, 28.0),
            (41.0, 22.0 + co),
            (31.0, 26.0 + co),
            (30.0, 34.0 + co),
            steps=20,
        )
        + cubic_bezier(
            (30.0, 34.0 + co),
            (30.0, 41.0 + co),
            (40.0, 41.0 + co),
            (40.0, 34.5 + co),
            steps=18,
        )
        + quadratic_bezier(
            (40.0, 34.5 + co),
            (39.0, 30.5 + co),
            (35.5, 31.5 + co),
            steps=10,
        )
    )
    draw_thick_curve(draw, tendril, width=THIN_STROKE, fill=BLACK)


def _draw_grape_leaf(draw, angle_deg: float) -> None:
    """Dibuja una hoja grande de parra lobulada con nervaduras."""
    pivot_x, pivot_y = 63.0, 38.0

    # Contorno simetrico en coordenadas locales (tallo en (0, 0), punta en (0, -33))
    outline_local: List[Point] = (
        quadratic_bezier((-2.0, -3.0), (-10.5, -2.0), (-15.0, -6.5), steps=12)
        + quadratic_bezier((-15.0, -6.5), (-11.5, -10.0), (-10.0, -12.0), steps=10)
        + quadratic_bezier((-10.0, -12.0), (-20.0, -14.5), (-21.0, -20.0), steps=14)
        + quadratic_bezier((-21.0, -20.0), (-14.0, -21.0), (-10.5, -22.0), steps=10)
        + quadratic_bezier((-10.5, -22.0), (-7.5, -30.0), (0.0, -33.5), steps=14)
        + quadratic_bezier((0.0, -33.5), (7.5, -30.0), (10.5, -22.0), steps=14)
        + quadratic_bezier((10.5, -22.0), (14.0, -21.0), (21.0, -20.0), steps=10)
        + quadratic_bezier((21.0, -20.0), (20.0, -14.5), (10.0, -12.0), steps=14)
        + quadratic_bezier((10.0, -12.0), (11.5, -10.0), (15.0, -6.5), steps=10)
        + quadratic_bezier((15.0, -6.5), (10.5, -2.0), (2.0, -3.0), steps=12)
    )

    leaf_pts = _rotate_points(outline_local, pivot_x, pivot_y, angle_deg)
    draw_filled_closed_curve(draw, leaf_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Nervaduras
    veins_local = [
        [(0.0, -3.0), (0.0, -27.5)],
        [(0.0, -10.5), (-15.0, -18.0)],
        [(0.0, -10.5), (15.0, -18.0)],
        [(0.0, -6.0), (-10.0, -7.0)],
        [(0.0, -6.0), (10.0, -7.0)],
    ]
    for vein in veins_local:
        v_pts = _rotate_points(vein, pivot_x, pivot_y, angle_deg)
        draw_thick_curve(draw, v_pts, width=THIN_STROKE * 0.85, fill=BLACK)


def _draw_single_grape(draw, cx: float, cy: float, r: float) -> None:
    """Dibuja una uva negra brillante con separacion blanca y brillo specular."""
    # Halo blanco para separar uvas superpuestas con nitidez 1-bit
    rw = r + 2.1
    draw.ellipse(pt(cx - rw, cy - rw) + pt(cx + rw, cy + rw), fill=WHITE)
    # Cuerpo negro de la uva
    draw.ellipse(pt(cx - r, cy - r) + pt(cx + r, cy + r), fill=BLACK)

    # Brillo blanco arriba-izquierda (pequeno arco/gota + puntito)
    hx = cx - r * 0.36
    hy = cy - r * 0.34
    hrx = r * 0.24
    hry = r * 0.17
    shine_pts = _rotate_points(
        [
            (hrx * math.cos(a), hry * math.sin(a))
            for a in [i * 2.0 * math.pi / 16.0 for i in range(16)]
        ],
        hx,
        hy,
        -35.0,
    )
    draw.polygon([pt(x, y) for x, y in shine_pts], fill=WHITE)
    # Puntito secundario sutil
    dx = cx - r * 0.04
    dy = cy - r * 0.56
    dr = r * 0.10
    draw.ellipse(pt(dx - dr, dy - dr) + pt(dx + dr, dy + dr), fill=WHITE)


def _draw_grape_cluster(draw) -> None:
    """Dibuja el racimo piramidal de 12 uvas de atras hacia adelante."""
    # (cx, cy, r) ordenados de fondo a frente
    grapes: List[Tuple[float, float, float]] = [
        # Fondo superior y laterales
        (53.5, 46.5, 10.2),
        (70.5, 46.5, 10.2),
        (37.5, 61.0, 10.2),
        (86.5, 61.5, 10.2),
        # Centro-superior frente
        (53.5, 60.5, 10.5),
        (70.5, 60.5, 10.5),
        # Fila media
        (45.5, 76.5, 10.3),
        (78.0, 76.5, 10.3),
        (61.8, 76.0, 10.7),
        # Fila inferior
        (53.5, 92.0, 10.2),
        (70.0, 92.0, 10.2),
        # Punta inferior
        (61.8, 106.5, 10.4),
    ]
    for gx, gy, gr in grapes:
        _draw_single_grape(draw, gx, gy, gr)


def draw_frame_a():
    img, draw = new_hi_canvas()
    _draw_vine_stem(draw, curl_offset=0.0)
    _draw_grape_leaf(draw, angle_deg=54.0)
    _draw_grape_cluster(draw)
    return finalize_1bit(img)


def draw_frame_b():
    img, draw = new_hi_canvas()
    _draw_vine_stem(draw, curl_offset=-2.0)
    _draw_grape_leaf(draw, angle_deg=67.0)
    _draw_grape_cluster(draw)

    # Destellos brillantes alrededor del racimo
    draw_sparkle(draw, 22.0, 44.0, r=5.8)
    draw_sparkle(draw, 107.0, 66.0, r=5.5)
    draw_sparkle(draw, 27.0, 92.0, r=4.8)
    draw_sparkle(draw, 94.0, 104.0, r=5.4)

    return finalize_1bit(img)


def main() -> None:
    path_a, path_b = save_sprite_pair("uva", draw_frame_a(), draw_frame_b())
    print(f"Generados: {path_a}, {path_b}")


if __name__ == "__main__":
    main()
