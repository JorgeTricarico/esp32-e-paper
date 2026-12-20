"""Generador de sprites 1-bit (128x128) para el Yoyo (yoyo_a.png y yoyo_b.png)."""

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
        draw_motion_lines,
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
        draw_motion_lines,
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        quadratic_bezier,
        save_sprite_pair,
    )


def _ellipse_arc(
    cx: float, cy: float, rx: float, ry: float, a0_deg: float, a1_deg: float, steps: int = 24
) -> List[Point]:
    pts: List[Point] = []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
        pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
    return pts


def _draw_star_3_4(
    draw, cx: float, cy: float, r_outer: float, r_inner: float, squash_x: float, rot_deg: float
) -> None:
    """Dibuja una estrella de 5 puntas en perspectiva 3/4."""
    pts: List[Point] = []
    for i in range(10):
        r = r_outer if i % 2 == 0 else r_inner
        ang = math.radians(-90.0 + rot_deg + i * 36.0)
        pts.append((cx + r * math.cos(ang) * squash_x, cy + r * math.sin(ang)))
    draw_filled_closed_curve(draw, pts, fill=BLACK, outline=BLACK, width=1.4 * SCALE)


def _draw_yoyo_3_4(
    draw,
    cx: float,
    cy: float,
    string_pts: List[Point],
    star_rot_deg: float = 0.0,
    spinning: bool = False,
) -> None:
    """Dibuja un yoyo clasico en 3/4 con eje/ranura visible y cuerda entrando al centro."""
    rx, ry = 17.5, 26.5
    dx, dy = 14.5, -3.5  # Desplazamiento 3/4 para ver la ranura y cuerda enrollada
    bx, by = cx + dx, cy + dy

    # 1. Disco trasero
    draw.ellipse(
        pt(bx - rx, by - ry) + pt(bx + rx, by + ry),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )

    # 2. Eje central y cuerda enrollada en la ranura entre ambos discos
    axle_x, axle_y = cx + dx * 0.56, cy + dy * 0.56
    axle_rx, axle_ry = 8.5, 10.5
    draw.ellipse(
        pt(axle_x - axle_rx, axle_y - axle_ry) + pt(axle_x + axle_rx, axle_y + axle_ry),
        fill=WHITE,
        outline=BLACK,
        width=int(round(THIN_STROKE)),
    )
    # Vueltas de cuerda enrollada visibles en la ranura
    for wy in (-4.5, 0.0, 4.5):
        draw_thick_curve(
            draw,
            quadratic_bezier(
                (axle_x - 2.0, axle_y + wy),
                (axle_x + 3.5, axle_y + wy - 1.5),
                (axle_x + 7.5, axle_y + wy + 0.5),
                steps=10,
            ),
            width=1.6 * SCALE,
            fill=BLACK,
        )

    # 3. Cuerda saliendo desde la ranura entre ambos discos (detras del disco delantero)
    draw_thick_curve(draw, string_pts, width=THIN_STROKE, fill=BLACK)

    # 4. Disco delantero con borde grueso
    draw.ellipse(
        pt(cx - rx, cy - ry) + pt(cx + rx, cy + ry),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )
    # Anillo interno decorativo
    irx, iry = rx - 4.8, ry - 5.8
    draw.ellipse(
        pt(cx - irx, cy - iry) + pt(cx + irx, cy + iry),
        fill=WHITE,
        outline=BLACK,
        width=int(round(THIN_STROKE * 0.85)),
    )

    if not spinning:
        _draw_star_3_4(draw, cx, cy, r_outer=10.5, r_inner=4.5, squash_x=rx / ry, rot_deg=star_rot_deg)
    else:
        _draw_star_3_4(draw, cx, cy, r_outer=9.0, r_inner=3.9, squash_x=rx / ry, rot_deg=star_rot_deg)
        for a0, a1 in ((-150.0, -75.0), (30.0, 105.0)):
            arc = _ellipse_arc(cx, cy, irx - 3.8, iry - 4.8, a0, a1, steps=16)
            draw_thick_curve(draw, arc, width=1.5 * SCALE, fill=BLACK)


def _draw_finger_and_loop(draw) -> None:
    """Dibuja una manito infantil redondeada arriba sosteniendo el lazo en el dedo indice."""
    # 1. Parte trasera del lazo asomando claramente arriba del dedo indice
    draw.ellipse(
        pt(59.8, 8.2) + pt(68.2, 16.5),
        fill=WHITE,
        outline=BLACK,
        width=int(round(THIN_STROKE)),
    )

    # 2. Silueta principal de muneca entrando por la derecha + palma redondeada + indice apuntando a la izquierda
    hand_pts = (
        # Borde superior de muneca entrando por la derecha y curva suave sobre el dorso de la mano
        [(128.0, 14.0), (114.0, 14.0)]
        + quadratic_bezier((114.0, 14.0), (104.0, 10.0), (92.0, 10.5), steps=10)
        + quadratic_bezier((92.0, 10.5), (86.0, 11.0), (82.0, 12.2), steps=8)
        # Dedo indice extendido apuntando a la izquierda con punta redondita
        + quadratic_bezier((82.0, 12.2), (66.0, 12.2), (51.5, 13.0), steps=12)
        + quadratic_bezier((51.5, 13.0), (46.5, 16.5), (52.0, 20.5), steps=12)
        + quadratic_bezier((52.0, 20.5), (67.0, 21.0), (81.0, 21.0), steps=12)
        # Curva suave bajando por la base de la palma hacia el talon y la muneca
        + quadratic_bezier((81.0, 21.0), (86.0, 23.0), (87.0, 32.0), steps=10)
        + quadratic_bezier((87.0, 32.0), (97.0, 36.5), (109.0, 29.0), steps=10)
        + quadratic_bezier((109.0, 29.0), (114.0, 25.2), (117.0, 25.2), steps=8)
        + [(128.0, 25.2)]
    )
    draw_filled_closed_curve(draw, hand_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # 3. Deditos cerrados suavemente en curva (medio, anular y menique) asomando abajo del indice
    curled_fingers = [
        (67.0, 20.5, 84.5, 26.5),   # medio
        (70.5, 25.5, 86.5, 31.2),   # anular
        (76.0, 30.2, 89.5, 35.5),   # menique
    ]
    for fx0, fy0, fx1, fy1 in curled_fingers:
        draw.rounded_rectangle(
            pt(fx0, fy0) + pt(fx1, fy1),
            radius=2.9 * SCALE,
            fill=WHITE,
            outline=BLACK,
            width=int(round(THIN_STROKE)),
        )

    # 4. Pulgar tierno recogido / ligeramente separado abajo sobre la base de la palma
    thumb_pts = (
        quadratic_bezier((101.0, 22.5), (92.0, 24.5), (86.5, 31.0), steps=10)
        + quadratic_bezier((86.5, 31.0), (83.0, 36.0), (88.5, 37.8), steps=10)
        + quadratic_bezier((88.5, 37.8), (97.0, 38.2), (105.5, 31.0), steps=10)
        + quadratic_bezier((105.5, 31.0), (108.0, 25.5), (101.0, 22.5), steps=8)
    )
    draw_filled_closed_curve(draw, thumb_pts, fill=WHITE, outline=BLACK, width=THIN_STROKE)
    # Limpiar union interna del pulgar con la palma para integrarlo natural
    draw.ellipse(pt(96.5, 21.8) + pt(106.5, 30.0), fill=WHITE)

    # 5. Lazo visible por delante del dedo indice y nudito debajo
    draw_thick_curve(
        draw,
        quadratic_bezier((63.8, 12.3), (62.2, 16.5), (64.0, 21.3), steps=12),
        width=THIN_STROKE,
        fill=BLACK,
    )
    draw.ellipse(pt(61.8, 20.3) + pt(66.2, 24.3), fill=BLACK)


def _draw_spin_arc_with_arrow(
    draw, cx: float, cy: float, rx: float, ry: float, a0: float, a1: float
) -> None:
    """Dibuja un arco circular de rotacion con punta de flecha al final."""
    pts = _ellipse_arc(cx, cy, rx, ry, a0, a1, steps=20)
    draw_thick_curve(draw, pts, width=THIN_STROKE, fill=BLACK)
    px, py = pts[-1]
    px0, py0 = pts[-2]
    vx, vy = px - px0, py - py0
    norm = math.hypot(vx, vy) or 1.0
    ux, uy = vx / norm, vy / norm
    nx, ny = -uy, ux
    wing1 = (px - ux * 4.5 + nx * 3.0, py - uy * 4.5 + ny * 3.0)
    wing2 = (px - ux * 4.5 - nx * 3.0, py - uy * 4.5 - ny * 3.0)
    draw_thick_curve(draw, [wing1, (px, py), wing2], width=THIN_STROKE, fill=BLACK)


def draw_frame_a():
    img, draw = new_hi_canvas()

    # Anilla/lazo arriba
    draw.ellipse(
        pt(58.0, 10.0) + pt(70.0, 20.5),
        fill=WHITE,
        outline=BLACK,
        width=int(round(THIN_STROKE)),
    )
    # Nudito del lazo
    draw.ellipse(pt(61.8, 19.0) + pt(66.2, 23.0), fill=BLACK)

    # Cuerda suave bajando hacia el eje dentro de la ranura
    string_pts = cubic_bezier((64.0, 22.0), (54.0, 35.0), (74.0, 48.0), (66.5, 68.0), steps=28)

    # Yoyo 3/4 en reposo
    _draw_yoyo_3_4(draw, cx=56.5, cy=78.0, string_pts=string_pts, star_rot_deg=0.0, spinning=False)

    return finalize_1bit(img)


def draw_frame_b():
    img, draw = new_hi_canvas()

    # Cuerda larga recta bajando desde el lazo hasta el eje dentro de la ranura
    string_pts = [(64.0, 21.5), (64.0, 76.0)]

    # Yoyo abajo en pleno giro
    _draw_yoyo_3_4(draw, cx=56.5, cy=88.0, string_pts=string_pts, star_rot_deg=28.0, spinning=True)

    # Dedo/mano con el lazo arriba
    _draw_finger_and_loop(draw)

    # Lineas de movimiento vertical flanqueando la cuerda (despejadas del pulgar)
    draw_motion_lines(draw, 35.0, 49.0, angle_deg=90.0, length=14.0, spread=6.5, count=2)
    draw_motion_lines(draw, 93.0, 51.0, angle_deg=90.0, length=14.0, spread=6.5, count=2)

    # Arcos circulares de rotacion alrededor del yoyo
    _draw_spin_arc_with_arrow(draw, 56.5, 88.0, 24.5, 33.0, 145.0, 215.0)
    _draw_spin_arc_with_arrow(draw, 71.0, 84.5, 24.5, 33.0, -35.0, 35.0)

    return finalize_1bit(img)


def main() -> None:
    path_a, path_b = save_sprite_pair("yoyo", draw_frame_a(), draw_frame_b())
    print(f"Generados: {path_a}, {path_b}")


if __name__ == "__main__":
    main()
