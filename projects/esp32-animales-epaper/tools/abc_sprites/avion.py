"""Generador de sprites 1-bit (128x128) para Avion (avion_a.png y avion_b.png)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List, Sequence, Tuple

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import _style as s
else:
    from . import _style as s

Point = s.Point


def transform_pts(
    pts: Sequence[Point],
    cx: float,
    cy: float,
    angle_deg: float = 0.0,
) -> List[Point]:
    """Rota puntos locales alrededor de (0, 0) y los traslada a (cx, cy)."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def circle_pts(rx: float, ry: float, ox: float = 0.0, oy: float = 0.0, steps: int = 24) -> List[Point]:
    """Genera puntos de una elipse centrada en (ox, oy) en coordenadas locales."""
    out: List[Point] = []
    for i in range(steps):
        a = 2.0 * math.pi * i / steps
        out.append((ox + rx * math.cos(a), oy + ry * math.sin(a)))
    return out


def draw_plane(draw, cx: float, cy: float, angle_deg: float = 0.0) -> None:
    """Dibuja el avioncito comercial/juguete redondeado en (cx, cy) rotado angle_deg."""
    t = lambda pts: transform_pts(pts, cx, cy, angle_deg)

    # 1. Ala superior lejana (mas adelantada en el fuselaje para leerse como el otro ala)
    far_wing = (
        s.quadratic_bezier((10, -11), (1, -25), (-9, -24))
        + s.quadratic_bezier((-9, -24), (-8, -16), (-2, -11))
    )
    s.draw_filled_closed_curve(draw, t(far_wing), fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # 2. Estabilizador horizontal trasero (mas sutil e integrado detras de la cola)
    tail_horiz = (
        s.quadratic_bezier((-31, -2), (-40, -6), (-42, -2))
        + s.quadratic_bezier((-42, -2), (-40, 2), (-31, 3))
    )
    s.draw_filled_closed_curve(draw, t(tail_horiz), fill=s.WHITE, outline=s.BLACK, width=s.THIN_STROKE)

    # 3. Cola / estabilizador vertical redondeado
    tail_fin = (
        [(-37, -3)]
        + s.cubic_bezier((-37, -3), (-44, -17), (-44, -27), (-35, -27))
        + s.cubic_bezier((-35, -27), (-29, -27), (-25, -16), (-19, -9))
    )
    s.draw_filled_closed_curve(draw, t(tail_fin), fill=s.WHITE, outline=s.BLACK, width=s.STROKE)
    # Franja simpatica en la cola
    s.draw_thick_curve(draw, t([(-38, -19), (-29, -19)]), width=s.THIN_STROKE, fill=s.BLACK)

    # 4. Fuselaje principal gordito y redondeado (mirando a la derecha)
    fuselage = (
        s.cubic_bezier((-37, -6), (-24, -14), (8, -15), (27, -11))
        + s.cubic_bezier((27, -11), (42, -8), (46, 0), (44, 7))
        + s.cubic_bezier((44, 7), (41, 14), (24, 14), (6, 14))
        + s.cubic_bezier((6, 14), (-16, 14), (-33, 9), (-38, 2))
        + s.quadratic_bezier((-38, 2), (-40, -2), (-37, -6))
    )
    s.draw_filled_closed_curve(draw, t(fuselage), fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # 5. Cabina del piloto (parabrisas panoramico en la nariz)
    cockpit = (
        s.quadratic_bezier((22, -9), (32, -9), (37, -2))
        + [(26, -1), (21, -4)]
    )
    s.draw_filled_closed_curve(draw, t(cockpit), fill=s.BLACK, outline=s.BLACK, width=1.8 * s.SCALE)
    # Reflejo blanco dentro del parabrisas
    s.draw_thick_curve(draw, t([(25.5, -6.5), (30.5, -6.2)]), width=1.6 * s.SCALE, fill=s.WHITE)

    # 6. Linea decorativa suave en el fuselaje
    s.draw_thick_curve(
        draw,
        t(s.quadratic_bezier((-32, 3), (-6, 5), (22, 4))),
        width=1.8 * s.SCALE,
        fill=s.BLACK,
    )

    # 7. Tres ventanitas redondas nitidas
    for wx in (-14.0, -3.5, 7.0):
        wy = -3.0
        s.draw_filled_closed_curve(
            draw,
            t(circle_pts(3.4, 3.4, wx, wy)),
            fill=s.BLACK,
            outline=s.BLACK,
            width=1.2 * s.SCALE,
        )
        # Puntito blanco de brillo en cada ventana
        s.draw_filled_closed_curve(
            draw,
            t(circle_pts(1.1, 1.1, wx - 1.0, wy - 1.0, steps=12)),
            fill=s.WHITE,
            outline=None,
        )

    # 8. Ala principal en primer plano (hacia abajo-izquierda, tapa el borde inferior)
    near_wing = (
        s.quadratic_bezier((8, 4), (-2, 4), (-12, 16))
        + s.cubic_bezier((-12, 16), (-20, 26), (-14, 29), (-5, 25))
        + s.quadratic_bezier((-5, 25), (8, 18), (15, 7))
        + s.quadratic_bezier((15, 7), (13, 4), (8, 4))
    )
    s.draw_filled_closed_curve(draw, t(near_wing), fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # 9. Turbina limpia bajo el ala
    nacelle = (
        s.quadratic_bezier((2, 14), (11, 13), (14, 18))
        + s.quadratic_bezier((14, 18), (12, 24), (2, 24))
        + s.quadratic_bezier((2, 24), (-2, 20), (2, 14))
    )
    s.draw_filled_closed_curve(draw, t(nacelle), fill=s.WHITE, outline=s.BLACK, width=s.THIN_STROKE)
    # Toma de aire frontal de la turbina
    s.draw_filled_closed_curve(
        draw,
        t(circle_pts(2.4, 3.6, 11.2, 18.8, steps=16)),
        fill=s.BLACK,
        outline=s.BLACK,
        width=1.2 * s.SCALE,
    )
    s.draw_filled_closed_curve(
        draw,
        t(circle_pts(0.9, 1.3, 11.4, 18.3, steps=10)),
        fill=s.WHITE,
        outline=None,
    )


def draw_cloud(draw, cx: float, cy: float, scale: float = 1.0) -> None:
    """Dibuja una nubecita esponjosa infantil con lobulos redondeados."""
    pts = (
        s.quadratic_bezier((cx - 19 * scale, cy + 5 * scale), (cx - 25 * scale, cy - 3 * scale), (cx - 14 * scale, cy - 6 * scale))
        + s.quadratic_bezier((cx - 14 * scale, cy - 6 * scale), (cx - 12 * scale, cy - 16 * scale), (cx - 2 * scale, cy - 12 * scale))
        + s.quadratic_bezier((cx - 2 * scale, cy - 12 * scale), (cx + 5 * scale, cy - 20 * scale), (cx + 13 * scale, cy - 9 * scale))
        + s.quadratic_bezier((cx + 13 * scale, cy - 9 * scale), (cx + 25 * scale, cy - 7 * scale), (cx + 20 * scale, cy + 5 * scale))
        + s.quadratic_bezier((cx + 20 * scale, cy + 5 * scale), (cx, cy + 8 * scale), (cx - 19 * scale, cy + 5 * scale))
    )
    s.draw_filled_closed_curve(draw, pts, fill=s.WHITE, outline=s.BLACK, width=s.THIN_STROKE)


def draw_frame_a() -> s.Image.Image:
    """Frame A: avion nivelado en reposo/vuelo tranquilo."""
    img, draw = s.new_hi_canvas()
    draw_plane(draw, cx=64.0, cy=64.0, angle_deg=0.0)
    return s.finalize_1bit(img)


def draw_frame_b() -> s.Image.Image:
    """Frame B: avion inclinado despegando con estela de velocidad y nubecita debajo."""
    img, draw = s.new_hi_canvas()

    # Nubecita simpatica abajo-izquierda/centro (bien separada del avion)
    draw_cloud(draw, cx=42.0, cy=103.0, scale=0.95)

    # Avion despegando hacia arriba-derecha
    draw_plane(draw, cx=69.0, cy=52.0, angle_deg=-22.0)

    # Lineas de velocidad / estela detras de la cola
    s.draw_motion_lines(
        draw,
        [
            s.quadratic_bezier((11, 82), (17, 79), (24, 75)),
            s.quadratic_bezier((9, 73), (17, 70), (26, 65)),
            s.quadratic_bezier((14, 63), (20, 60), (27, 56)),
        ],
        width=s.THIN_STROKE,
    )

    return s.finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = s.save_sprite_pair("avion", img_a, img_b)
    print(f"Generados: {pa} y {pb}")


if __name__ == "__main__":
    main()
