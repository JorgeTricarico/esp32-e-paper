"""Generador de sprites 1-bit (128x128) para RELOJ (reloj_a.png y reloj_b.png)."""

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
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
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
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        save_sprite_pair,
    )

Point = Tuple[float, float]


def polar(cx: float, cy: float, r: float, deg: float) -> Point:
    rad = math.radians(deg)
    return (cx + r * math.cos(rad), cy + r * math.sin(rad))


def draw_bell(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    angle_deg: float,
    dist: float = 37.5,
    bell_radius: float = 11.5,
    stem_extra: float = 0.0,
) -> None:
    """Dibuja una campana de despertador orientada en angle_deg desde el centro del reloj."""
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    tx, ty = -uy, ux  # vector tangente perpendicular

    # Vastago que une la carcasa con la campana
    p_base = (cx + 32.0 * ux, cy + 32.0 * uy)
    p_top = (cx + (dist + 3.0 + stem_extra) * ux, cy + (dist + 3.0 + stem_extra) * uy)
    draw_thick_curve(draw, [p_base, p_top], width=3.4 * SCALE, fill=BLACK)

    # Semidisco del domo de la campana centrado en p_dome_base
    bx = cx + (dist + stem_extra) * ux
    by = cy + (dist + stem_extra) * uy
    dome_pts: List[Point] = []
    steps = 24
    for i in range(steps + 1):
        a = math.pi * (1.0 - i / steps)  # de pi a 0 (arco hacia afuera)
        lx = bell_radius * math.cos(a)
        ly = bell_radius * 0.85 * math.sin(a)
        dome_pts.append((bx + tx * lx + ux * ly, by + ty * lx + uy * ly))

    draw_filled_closed_curve(draw, dome_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Remache/bolita en el tope de la campana
    kx = bx + ux * (bell_radius * 0.85 + 2.2)
    ky = by + uy * (bell_radius * 0.85 + 2.2)
    draw.ellipse(pt(kx - 2.2, ky - 2.2) + pt(kx + 2.2, ky + 2.2), fill=BLACK)


def draw_legs(draw: ImageDraw.ImageDraw, cx: float, cy: float, dy_offset: float = 0.0) -> None:
    """Dibuja las dos patitas inferiores del despertador."""
    for sign in (-1, 1):
        p0 = (cx + sign * 18.0, cy + 29.0 + dy_offset)
        p1 = (cx + sign * 28.0, cy + 43.0 + dy_offset)
        draw_thick_curve(draw, [p0, p1], width=5.6 * SCALE, fill=BLACK)
        # Centro blanco grueso sutil para dar sensacion de patita metalica con contorno
        draw_thick_curve(draw, [p0, p1], width=1.8 * SCALE, fill=WHITE)
        # Bolita en la punta del pie
        draw.ellipse(
            pt(p1[0] - 3.6, p1[1] - 3.6) + pt(p1[0] + 3.6, p1[1] + 3.6),
            fill=BLACK,
        )


def draw_hammer(draw: ImageDraw.ImageDraw, cx: float, cy: float, tilt_deg: float = 0.0) -> None:
    """Dibuja el martillito superior entre ambas campanas."""
    rad = math.radians(-90.0 + tilt_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    tx, ty = -uy, ux

    p0 = (cx + 33.0 * ux, cy + 33.0 * uy)
    p1 = (cx + 46.5 * ux, cy + 46.5 * uy)
    draw_thick_curve(draw, [p0, p1], width=2.8 * SCALE, fill=BLACK)

    # Cabeza horizontal del martillo
    h0 = (p1[0] - tx * 4.5, p1[1] - ty * 4.5)
    h1 = (p1[0] + tx * 4.5, p1[1] + ty * 4.5)
    draw_thick_curve(draw, [h0, h1], width=4.6 * SCALE, fill=BLACK)


def draw_clock_body_and_dial(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    hour_deg: float,
    minute_deg: float,
) -> None:
    """Dibuja el cuerpo circular del reloj, esfera, marcas de hora y agujas."""
    r_outer = 34.0
    r_dial = 27.5

    # Carcasa exterior
    draw.ellipse(
        pt(cx - r_outer, cy - r_outer) + pt(cx + r_outer, cy + r_outer),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )
    # Aro interior de la esfera
    draw.ellipse(
        pt(cx - r_dial, cy - r_dial) + pt(cx + r_dial, cy + r_dial),
        fill=WHITE,
        outline=BLACK,
        width=int(round(THIN_STROKE)),
    )

    # Marcas de hora (sin numeros): rayas en 12,3,6,9 y puntos en las intermedias
    for h in range(12):
        deg = -90.0 + h * 30.0
        if h % 3 == 0:
            p0 = polar(cx, cy, r_dial - 2.6, deg)
            p1 = polar(cx, cy, r_dial - 7.0, deg)
            draw_thick_curve(draw, [p0, p1], width=2.6 * SCALE, fill=BLACK)
        else:
            pm = polar(cx, cy, r_dial - 4.4, deg)
            r_dot = 1.4
            draw.ellipse(
                pt(pm[0] - r_dot, pm[1] - r_dot) + pt(pm[0] + r_dot, pm[1] + r_dot),
                fill=BLACK,
            )

    # Aguja de minutos (larga, sin chocar con la marca de las 12)
    m_tip = polar(cx, cy, 17.5, minute_deg)
    draw_thick_curve(draw, [(cx, cy), m_tip], width=2.5 * SCALE, fill=BLACK)

    # Aguja de hora (corta y un poco mas gruesa)
    h_tip = polar(cx, cy, 13.0, hour_deg)
    draw_thick_curve(draw, [(cx, cy), h_tip], width=3.4 * SCALE, fill=BLACK)

    # Pivote central limpio
    draw.ellipse(pt(cx - 3.0, cy - 3.0) + pt(cx + 3.0, cy + 3.0), fill=BLACK)
    draw.ellipse(pt(cx - 1.0, cy - 1.0) + pt(cx + 1.0, cy + 1.0), fill=WHITE)


def draw_sound_arc(
    draw: ImageDraw.ImageDraw,
    origin_x: float,
    origin_y: float,
    radius: float,
    start_deg: float,
    end_deg: float,
) -> None:
    """Dibuja un arco de sonido suave con extremos redondeados."""
    pts: List[Point] = []
    steps = 20
    for i in range(steps + 1):
        deg = start_deg + (end_deg - start_deg) * (i / steps)
        pts.append(polar(origin_x, origin_y, radius, deg))
    draw_thick_curve(draw, pts, width=2.3 * SCALE, fill=BLACK)


def draw_frame_a():
    img, draw = new_hi_canvas(WHITE)
    cx, cy = 64.0, 71.0

    # Linea de suelo sutil
    draw_thick_curve(draw, [(26.0, 118.0), (102.0, 118.0)], width=2.0 * SCALE, fill=BLACK)

    draw_legs(draw, cx, cy)
    draw_bell(draw, cx, cy, angle_deg=-133.0, dist=37.5)
    draw_bell(draw, cx, cy, angle_deg=-47.0, dist=37.5)
    draw_hammer(draw, cx, cy, tilt_deg=0.0)

    # 10:10 -> hora en 10 + 10/60 (-90 + 10.167*30 = 215 deg), minuto en 2 (-30 deg)
    draw_clock_body_and_dial(draw, cx, cy, hour_deg=215.0, minute_deg=-30.0)
    return finalize_1bit(img)


def draw_frame_b():
    img, draw = new_hi_canvas(WHITE)
    cx, cy = 64.0, 71.0

    # Linea de suelo sutil
    draw_thick_curve(draw, [(26.0, 118.0), (102.0, 118.0)], width=2.0 * SCALE, fill=BLACK)

    # Patitas ligeramente levantadas/vibrando
    draw_legs(draw, cx, cy, dy_offset=-1.5)

    # Campanitas levemente desplazadas y vibrantes
    draw_bell(draw, cx, cy, angle_deg=-138.0, dist=39.0, stem_extra=1.2)
    draw_bell(draw, cx, cy, angle_deg=-42.0, dist=39.0, stem_extra=1.2)
    # Martillito inclinado golpeando una campana
    draw_hammer(draw, cx, cy, tilt_deg=-22.0)

    # 3:00 -> hora a las 3 (0 deg), minuto a las 12 (-90 deg)
    draw_clock_body_and_dial(draw, cx, cy, hour_deg=0.0, minute_deg=-90.0)

    # Arcos de sonido (( )) a ambos costados de las campanas (respetando >= 5 px de margen)
    # Centro aproximado de campana izquierda: polar(64, 71, 44, -138) ~ (31.3, 41.6)
    lb_x, lb_y = polar(cx, cy, 42.0, -138.0)
    draw_sound_arc(draw, lb_x, lb_y, radius=16.5, start_deg=155.0, end_deg=235.0)
    draw_sound_arc(draw, lb_x, lb_y, radius=22.5, start_deg=160.0, end_deg=230.0)

    # Centro aproximado de campana derecha: polar(64, 71, 42, -42) ~ (95.2, 42.9)
    rb_x, rb_y = polar(cx, cy, 42.0, -42.0)
    draw_sound_arc(draw, rb_x, rb_y, radius=16.5, start_deg=-55.0, end_deg=25.0)
    draw_sound_arc(draw, rb_x, rb_y, radius=22.5, start_deg=-50.0, end_deg=20.0)

    # Rayitas sutiles de vibracion junto a los costados inferiores
    draw_sound_arc(draw, cx, cy, radius=41.5, start_deg=152.0, end_deg=172.0)
    draw_sound_arc(draw, cx, cy, radius=41.5, start_deg=8.0, end_deg=28.0)

    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("reloj", img_a, img_b)
    print(f"Generado reloj: {pa}, {pb}")


if __name__ == "__main__":
    main()
