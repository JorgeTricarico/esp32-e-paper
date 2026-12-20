"""Generador de sprites 1-bit (128x128) para 'nandu' (nandu_a.png y nandu_b.png)."""

from __future__ import annotations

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


def draw_grass(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la línea de suelo con mechoncitos de pasto pampeano."""
    draw_thick_curve(draw, [(18.0, 116.0), (110.0, 116.0)], width=THIN_STROKE, fill=BLACK)
    # Mechoncitos de pasto a los costados sin pisar las patas
    for gx in (24.0, 36.0, 86.0, 100.0):
        draw_thick_curve(draw, [(gx, 116.0), (gx - 2.5, 110.0)], width=1.9 * SCALE, fill=BLACK)
        draw_thick_curve(draw, [(gx + 1.5, 116.0), (gx + 3.5, 111.0)], width=1.9 * SCALE, fill=BLACK)


def draw_leg_with_toes(draw: ImageDraw.ImageDraw, pts: List[Point], toe_dir: float = 1.0) -> None:
    """Dibuja una pata larga articulada con tres deditos al final."""
    draw_thick_curve(draw, pts, width=3.2 * SCALE, fill=BLACK)
    fx, fy = pts[-1]
    # Dedos hacia adelante/abajo
    draw_thick_curve(draw, [(fx, fy), (fx + 7.5 * toe_dir, fy + 0.5)], width=2.4 * SCALE, fill=BLACK)
    draw_thick_curve(draw, [(fx, fy), (fx + 6.0 * toe_dir, fy + 3.0)], width=2.2 * SCALE, fill=BLACK)
    draw_thick_curve(draw, [(fx, fy), (fx - 3.0 * toe_dir, fy + 1.2)], width=2.2 * SCALE, fill=BLACK)


def draw_body_and_neck(
    draw: ImageDraw.ImageDraw,
    body_cx: float,
    body_cy: float,
    head_cx: float,
    head_cy: float,
    running: bool = False,
) -> None:
    """Dibuja el cuerpo ovalado plumoso, cuello largo, cabeza con pico corto y ojito."""
    # --- Cuerpo ovalado bien robusto con cola plumosa atrás (izquierda) ---
    bx, by = body_cx, body_cy
    body_pts = (
        cubic_bezier((bx + 20.0, by - 9.0), (bx + 5.0, by - 22.0), (bx - 16.0, by - 19.0), (bx - 26.0, by - 6.0), steps=18)
        # Cola con 3 ondas plumosas suaves atrás
        + quadratic_bezier((bx - 26.0, by - 6.0), (bx - 33.0, by - 2.0), (bx - 27.0, by + 3.0), steps=8)[1:]
        + quadratic_bezier((bx - 27.0, by + 3.0), (bx - 33.0, by + 8.0), (bx - 25.0, by + 11.0), steps=8)[1:]
        + quadratic_bezier((bx - 25.0, by + 11.0), (bx - 26.0, by + 17.0), (bx - 16.0, by + 15.0), steps=8)[1:]
        + cubic_bezier((bx - 16.0, by + 15.0), (bx - 2.0, by + 20.0), (bx + 16.0, by + 18.0), (bx + 22.0, by + 4.0), steps=18)[1:]
    )
    draw_filled_closed_curve(draw, body_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # --- Cuello largo en S suave hasta la cabeza ---
    neck_left = cubic_bezier(
        (bx + 11.0, by - 10.0),
        (bx + 18.0, by - 22.0),
        (head_cx - 8.0, head_cy + 16.0),
        (head_cx - 4.2, head_cy + 3.0),
        steps=20,
    )
    neck_right = cubic_bezier(
        (head_cx + 3.8, head_cy + 4.0),
        (head_cx + 1.0, head_cy + 18.0),
        (bx + 26.0, by - 14.0),
        (bx + 20.0, by + 4.0),
        steps=20,
    )
    draw_filled_closed_curve(draw, neck_left + neck_right, fill=WHITE, outline=BLACK, width=STROKE)

    # Limpiar unión del cuello con el pecho
    draw.ellipse(pt(bx + 11.0, by - 9.0) + pt(bx + 20.0, by + 3.0), fill=WHITE)

    # --- Alas ---
    if not running:
        # Ala recogida con onditas de plumas sobre el lomo
        wing_pts = (
            cubic_bezier((bx + 8.0, by - 6.0), (bx - 4.0, by - 10.0), (bx - 16.0, by - 4.0), (bx - 18.0, by + 4.0), steps=14)
            + quadratic_bezier((bx - 18.0, by + 4.0), (bx - 12.0, by + 8.0), (bx - 8.0, by + 5.0), steps=8)[1:]
            + quadratic_bezier((bx - 8.0, by + 5.0), (bx - 2.0, by + 9.0), (bx + 3.0, by + 5.0), steps=8)[1:]
            + quadratic_bezier((bx + 3.0, by + 5.0), (bx + 9.0, by + 6.0), (bx + 10.0, by), steps=8)[1:]
        )
        draw_thick_curve(draw, wing_pts, width=THIN_STROKE, fill=BLACK)
    else:
        # Ala plumosa abierta hacia arriba-atrás (Frame B, bien separada de la cola)
        wing_open = (
            cubic_bezier((bx + 6.0, by - 10.0), (bx - 6.0, by - 31.0), (bx - 24.0, by - 35.0), (bx - 32.0, by - 25.0), steps=18)
            + quadratic_bezier((bx - 32.0, by - 25.0), (bx - 27.0, by - 19.0), (bx - 22.0, by - 20.0), steps=8)[1:]
            + quadratic_bezier((bx - 22.0, by - 20.0), (bx - 25.0, by - 13.0), (bx - 17.0, by - 14.0), steps=8)[1:]
            + quadratic_bezier((bx - 17.0, by - 14.0), (bx - 12.0, by - 7.0), (bx - 2.0, by - 7.0), steps=10)[1:]
        )
        draw_filled_closed_curve(draw, wing_open, fill=WHITE, outline=BLACK, width=STROKE)
        # Detalle de pluma interior del ala
        draw_thick_curve(draw, quadratic_bezier((bx - 3.0, by - 14.0), (bx - 14.0, by - 23.0), (bx - 24.0, by - 24.0)), width=1.8 * SCALE, fill=BLACK)

    # --- Cabeza redonda y pico corto ---
    hrx, hry = 10.2, 9.0
    draw.ellipse(
        pt(head_cx - hrx, head_cy - hry) + pt(head_cx + hrx, head_cy + hry),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )
    # Limpiar línea superior del cuello entrando en la cabeza
    draw.ellipse(pt(head_cx - 6.8, head_cy - 4.0) + pt(head_cx + 6.8, head_cy + 7.2), fill=WHITE)

    # Plumitas simpáticas en la coronilla
    draw_thick_curve(draw, quadratic_bezier((head_cx - 3.5, head_cy - 8.5), (head_cx - 7.5, head_cy - 13.5), (head_cx - 10.5, head_cy - 12.0)), width=2.0 * SCALE, fill=BLACK)
    draw_thick_curve(draw, quadratic_bezier((head_cx - 1.0, head_cy - 9.0), (head_cx - 3.2, head_cy - 14.5), (head_cx - 6.8, head_cy - 14.5)), width=2.0 * SCALE, fill=BLACK)

    # Pico corto
    if not running:
        beak = [
            (head_cx + 8.2, head_cy - 2.5),
            (head_cx + 18.0, head_cy + 0.8),
            (head_cx + 8.2, head_cy + 3.8),
        ]
        draw_filled_closed_curve(draw, beak, fill=WHITE, outline=BLACK, width=THIN_STROKE)
        draw_thick_curve(draw, [(head_cx + 9.0, head_cy + 0.8), (head_cx + 16.0, head_cy + 0.8)], width=1.6 * SCALE, fill=BLACK)
    else:
        # Pico abierto alegre mientras corre
        upper_beak = [
            (head_cx + 8.0, head_cy - 3.2),
            (head_cx + 18.0, head_cy - 1.5),
            (head_cx + 8.5, head_cy + 0.8),
        ]
        lower_beak = [
            (head_cx + 8.5, head_cy + 1.0),
            (head_cx + 16.5, head_cy + 3.5),
            (head_cx + 8.0, head_cy + 4.3),
        ]
        draw_filled_closed_curve(draw, upper_beak, fill=WHITE, outline=BLACK, width=2.1 * SCALE)
        draw_filled_closed_curve(draw, lower_beak, fill=WHITE, outline=BLACK, width=2.1 * SCALE)

    # Ojito redondo brillante con buen espacio respecto al borde superior
    ex, ey = head_cx + 2.8, head_cy - 0.8
    draw.ellipse(pt(ex - 2.6, ey - 2.6) + pt(ex + 2.6, ey + 2.6), fill=BLACK)
    draw.ellipse(pt(ex - 1.4, ey - 1.5) + pt(ex - 0.1, ey - 0.2), fill=WHITE)


def draw_dust_cloud(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float = 1.0) -> None:
    """Dibuja una nubecita de polvo detrás de las patas en Frame B."""
    pts = (
        quadratic_bezier((cx - 8 * s, cy + 3 * s), (cx - 10 * s, cy - 4 * s), (cx - 3 * s, cy - 4 * s), steps=10)
        + quadratic_bezier((cx - 3 * s, cy - 4 * s), (cx + 1 * s, cy - 9 * s), (cx + 6 * s, cy - 3 * s), steps=10)[1:]
        + quadratic_bezier((cx + 6 * s, cy - 3 * s), (cx + 11 * s, cy - 2 * s), (cx + 8 * s, cy + 4 * s), steps=10)[1:]
        + [(cx - 8 * s, cy + 3 * s)]
    )
    draw_filled_closed_curve(draw, pts, fill=WHITE, outline=BLACK, width=2.2 * SCALE)


def draw_frame_a() -> Image.Image:
    img, draw = new_hi_canvas()
    draw_grass(draw)

    # Dos patas largas quietas apoyadas justo sobre la línea de suelo
    draw_leg_with_toes(draw, [(50.0, 81.0), (47.0, 96.0), (50.0, 113.0)], toe_dir=1.0)
    draw_leg_with_toes(draw, [(61.0, 81.0), (58.0, 96.0), (61.0, 113.0)], toe_dir=1.0)

    draw_body_and_neck(draw, body_cx=54.0, body_cy=68.0, head_cx=82.0, head_cy=26.0, running=False)
    return finalize_1bit(img)


def draw_frame_b() -> Image.Image:
    img, draw = new_hi_canvas()

    # Patas en tijera / zancada amplia
    # Pata trasera estirada hacia atrás (despejada de las nubecitas de polvo)
    draw_leg_with_toes(draw, [(56.0, 79.0), (44.0, 92.0), (37.0, 102.0)], toe_dir=0.8)
    # Pata delantera estirada hacia adelante
    draw_leg_with_toes(draw, [(70.0, 79.0), (85.0, 91.0), (99.0, 102.0)], toe_dir=1.0)

    draw_body_and_neck(draw, body_cx=64.0, body_cy=67.0, head_cx=94.0, head_cy=28.0, running=True)

    # Nubecitas de polvo y líneas de velocidad detrás (izquierda, sin tapar los dedos)
    draw_dust_cloud(draw, 19.0, 112.0, s=1.0)
    draw_dust_cloud(draw, 33.0, 114.0, s=0.68)
    draw_motion_lines(
        draw,
        [
            [(9.0, 56.0), (25.0, 56.0)],
            [(11.0, 64.0), (28.0, 64.0)],
            [(8.0, 72.0), (24.0, 72.0)],
        ],
        width=2.2 * SCALE,
    )
    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("nandu", img_a, img_b)
    print(f"Guardado: {pa}")
    print(f"Guardado: {pb}")


if __name__ == "__main__":
    main()
