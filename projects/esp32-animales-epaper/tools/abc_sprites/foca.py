"""Generador de sprites 1-bit (128x128) para Foca (foca_a.png y foca_b.png)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List

from PIL import Image, ImageDraw

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import _style as s
else:
    from . import _style as s

Point = s.Point


def draw_beach_ball(img: Image.Image, draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float = 13.0) -> None:
    """Dibuja una pelotita de playa rayada con gajos limpios alternados blanco y negro."""
    pad = r + 4.0
    box_px = int(round(pad * 2 * s.SCALE))
    local_c = pad

    ball_img = Image.new("L", (box_px, box_px), s.WHITE)
    bdraw = ImageDraw.Draw(ball_img)
    mask = Image.new("L", (box_px, box_px), 0)
    mdraw = ImageDraw.Draw(mask)

    # Mascara circular exacta
    mdraw.ellipse(
        s.pt(local_c - r, local_c - r) + s.pt(local_c + r, local_c + r),
        fill=255,
    )

    # Polo superior descentrado para dar volumen 3D
    px, py = local_c - r * 0.25, local_c - r * 0.45

    # Gajo negro izquierdo (entre dos curvas meridianas desde el polo al borde inferior-izq)
    gajo_left = (
        [(px, py)]
        + s.quadratic_bezier((px, py), (local_c - r * 0.85, local_c - r * 0.55), (local_c - r * 1.15, local_c + r * 0.15))
        + [(local_c - r * 1.1, local_c + r * 1.05), (local_c - r * 0.45, local_c + r * 1.15)]
        + s.quadratic_bezier((local_c - r * 0.45, local_c + r * 1.15), (local_c - r * 0.52, local_c + r * 0.30), (px, py))
    )
    bdraw.polygon([s.pt(x, y) for x, y in gajo_left], fill=s.BLACK)

    # Gajo negro derecho angosto (deja gajo blanco a su derecha para alternar 4 franjas)
    gajo_right = (
        [(px, py)]
        + s.quadratic_bezier((px, py), (local_c + r * 0.12, local_c + r * 0.25), (local_c + r * 0.14, local_c + r * 1.15))
        + [(local_c + r * 0.62, local_c + r * 1.10)]
        + s.quadratic_bezier((local_c + r * 0.62, local_c + r * 1.10), (local_c + r * 0.58, local_c + r * 0.15), (px, py))
    )
    bdraw.polygon([s.pt(x, y) for x, y in gajo_right], fill=s.BLACK)

    # Lineas meridianas limpias hacia la derecha y arriba para completar los gajos blancos
    s.draw_thick_curve(
        bdraw,
        s.quadratic_bezier((px, py), (local_c + r * 0.45, local_c - r * 0.40), (local_c + r * 1.12, local_c - r * 0.10)),
        width=1.8 * s.SCALE,
        fill=s.BLACK,
    )
    s.draw_thick_curve(
        bdraw,
        s.quadratic_bezier((px, py), (local_c - r * 0.05, local_c - r * 0.85), (local_c + r * 0.28, local_c - r * 1.1)),
        width=1.8 * s.SCALE,
        fill=s.BLACK,
    )

    # Pegar dentro del circulo recortado en el lienzo principal
    paste_x = int(round((cx - local_c) * s.SCALE))
    paste_y = int(round((cy - local_c) * s.SCALE))
    img.paste(ball_img, (paste_x, paste_y), mask)

    # Contorno exterior nitido y botoncito blanco en el polo
    draw.ellipse(
        s.pt(cx - r, cy - r) + s.pt(cx + r, cy + r),
        fill=None,
        outline=s.BLACK,
        width=int(round(s.THIN_STROKE)),
    )
    gpx = cx - r * 0.25
    gpy = cy - r * 0.45
    pr = 2.6
    draw.ellipse(
        s.pt(gpx - pr, gpy - pr) + s.pt(gpx + pr, gpy + pr),
        fill=s.WHITE,
        outline=s.BLACK,
        width=int(round(1.6 * s.SCALE)),
    )


def draw_seal_body(draw: ImageDraw.ImageDraw, cx: float = 52.0) -> None:
    """Dibuja la colita bifurcada y el cuerpo gordito sentado de la foquita."""
    # Colita trasera bifurcada hacia la izquierda abajo
    tail = (
        s.quadratic_bezier((cx - 17, 100), (cx - 31, 97), (cx - 35, 89))
        + s.quadratic_bezier((cx - 35, 89), (cx - 30, 86), (cx - 24, 95))
        + s.quadratic_bezier((cx - 24, 95), (cx - 34, 97), (cx - 38, 105))
        + s.quadratic_bezier((cx - 38, 105), (cx - 33, 112), (cx - 17, 112))
    )
    s.draw_filled_closed_curve(draw, tail, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # Cuerpo gordito en gota suave
    body = (
        s.cubic_bezier((cx - 15, 67), (cx - 24, 84), (cx - 24, 112), (cx - 10, 113))
        + [(cx + 10, 113)]
        + s.cubic_bezier((cx + 10, 113), (cx + 24, 112), (cx + 24, 84), (cx + 15, 67))
    )
    s.draw_filled_closed_curve(draw, body, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)


def draw_seal_whiskers(draw: ImageDraw.ImageDraw, cx: float, cy: float) -> None:
    """Dibuja 3 bigotes cortitos y curvados hacia abajo tipicos de foquita."""
    for side in (-1, 1):
        s.draw_thick_curve(
            draw,
            s.quadratic_bezier((cx + side * 8.5, cy), (cx + side * 14, cy + 0.5), (cx + side * 18.5, cy + 2.5)),
            width=1.8 * s.SCALE,
            fill=s.BLACK,
        )
        s.draw_thick_curve(
            draw,
            s.quadratic_bezier((cx + side * 8.5, cy + 3.0), (cx + side * 14, cy + 4.5), (cx + side * 18.0, cy + 7.0)),
            width=1.8 * s.SCALE,
            fill=s.BLACK,
        )


def draw_frame_a() -> Image.Image:
    """Frame A: foquita kawaii sentada sobre sus aletas con pelotita rayada al lado."""
    img, draw = s.new_hi_canvas()
    cx = 52.0

    # Linea de suelo comun
    s.draw_thick_curve(draw, [(12, 114), (116, 114)], width=s.THIN_STROKE, fill=s.BLACK)

    draw_seal_body(draw, cx=cx)

    # Aletas laterales anchas de foca apoyadas hacia afuera en el suelo
    flipper_l = (
        s.cubic_bezier((cx - 14, 86), (cx - 29, 93), (cx - 33, 108), (cx - 24, 112))
        + s.quadratic_bezier((cx - 24, 112), (cx - 15, 113), (cx - 11, 100))
    )
    s.draw_filled_closed_curve(draw, flipper_l, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)
    draw.ellipse(s.pt(cx - 17, 84) + s.pt(cx - 8, 99), fill=s.WHITE)

    flipper_r = (
        s.cubic_bezier((cx + 14, 86), (cx + 29, 93), (cx + 33, 108), (cx + 24, 112))
        + s.quadratic_bezier((cx + 24, 112), (cx + 15, 113), (cx + 11, 100))
    )
    s.draw_filled_closed_curve(draw, flipper_r, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)
    draw.ellipse(s.pt(cx + 8, 84) + s.pt(cx + 17, 99), fill=s.WHITE)

    # Cabeza redondeada tierna (sin orejas!)
    draw.ellipse(
        s.pt(cx - 20.5, 36) + s.pt(cx + 20.5, 73),
        fill=s.WHITE,
        outline=s.BLACK,
        width=int(round(s.STROKE)),
    )

    # Ojitos grandes brillantes
    for ex in (cx - 9.0, cx + 9.0):
        ey = 50.5
        r = 4.2
        draw.ellipse(s.pt(ex - r, ey - r) + s.pt(ex + r, ey + r), fill=s.BLACK)
        draw.ellipse(s.pt(ex - 2.3, ey - 2.5) + s.pt(ex - 0.1, ey - 0.3), fill=s.WHITE)
        draw.ellipse(s.pt(ex + 0.9, ey + 0.9) + s.pt(ex + 2.1, ey + 2.1), fill=s.WHITE)

    # Hociquito + naricita ovalada con brillito
    draw.ellipse(s.pt(cx - 3.8, 55.0) + s.pt(cx + 3.8, 59.8), fill=s.BLACK)
    draw.ellipse(s.pt(cx - 1.8, 56.0) + s.pt(cx - 0.2, 57.4), fill=s.WHITE)

    # Sonrisa tierna
    s.draw_thick_curve(draw, s.quadratic_bezier((cx - 5.2, 62.0), (cx - 2.3, 65.5), (cx, 61.0)), width=2.1 * s.SCALE, fill=s.BLACK)
    s.draw_thick_curve(draw, s.quadratic_bezier((cx, 61.0), (cx + 2.3, 65.5), (cx + 5.2, 62.0)), width=2.1 * s.SCALE, fill=s.BLACK)

    draw_seal_whiskers(draw, cx, 58.5)

    # Pelotita de playa rayada apoyada en el suelo al lado
    draw_beach_ball(img, draw, cx=98.0, cy=100.0, r=13.0)

    return s.finalize_1bit(img)


def draw_frame_b() -> Image.Image:
    """Frame B: foquita feliz aplaudiendo y equilibrando la pelotita en la punta de su nariz."""
    img, draw = s.new_hi_canvas()
    cx = 52.0

    # Linea de suelo comun
    s.draw_thick_curve(draw, [(12, 114), (116, 114)], width=s.THIN_STROKE, fill=s.BLACK)

    draw_seal_body(draw, cx=cx)

    # Cabeza inclinada mirando arriba con un hociquito superior sobresaliente para sostener la pelota
    head = (
        s.cubic_bezier((cx - 20.5, 57), (cx - 20.5, 45), (cx - 10, 42), (cx - 6, 40))
        + s.quadratic_bezier((cx - 6, 40), (cx, 35.5), (cx + 6, 40))
        + s.cubic_bezier((cx + 6, 40), (cx + 10, 42), (cx + 20.5, 45), (cx + 20.5, 57))
        + s.cubic_bezier((cx + 20.5, 57), (cx + 20.5, 70), (cx + 10, 73), (cx, 73))
        + s.cubic_bezier((cx, 73), (cx - 10, 73), (cx - 20.5, 70), (cx - 20.5, 57))
    )
    s.draw_filled_closed_curve(draw, head, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # Ojitos felices arqueados ^ ^
    for ex in (cx - 9.0, cx + 9.0):
        ey = 55.0
        s.draw_thick_curve(
            draw,
            s.quadratic_bezier((ex - 4.0, ey), (ex, ey - 5.6), (ex + 4.0, ey)),
            width=2.5 * s.SCALE,
            fill=s.BLACK,
        )

    # Boquita feliz abierta sonriendo
    mouth_pts = (
        [(cx - 4.8, 60.5), (cx + 4.8, 60.5)]
        + s.quadratic_bezier((cx + 4.8, 60.5), (cx + 4.2, 67.2), (cx, 67.2))
        + s.quadratic_bezier((cx, 67.2), (cx - 4.2, 67.2), (cx - 4.8, 60.5))
    )
    s.draw_filled_closed_curve(draw, mouth_pts, fill=s.BLACK, outline=s.BLACK, width=1.6 * s.SCALE)
    draw.ellipse(s.pt(cx - 2.3, 64.2) + s.pt(cx + 2.3, 66.5), fill=s.WHITE)

    # Bigotes de foquita
    draw_seal_whiskers(draw, cx, 57.0)

    # Pelotita de playa rayada equilibrada justo en la punta superior de la nariz!
    draw_beach_ball(img, draw, cx=cx, cy=22.5, r=12.5)

    # Naricita negra justo en la punta del hociquito tocando la base de la pelotita
    draw.ellipse(s.pt(cx - 3.8, 35.0) + s.pt(cx + 3.8, 39.5), fill=s.BLACK)
    draw.ellipse(s.pt(cx - 1.6, 36.0) + s.pt(cx - 0.1, 37.3), fill=s.WHITE)

    # Aletas delanteras levantadas al frente aplaudiendo
    clap_l = (
        s.cubic_bezier((cx - 14, 85), (cx - 20, 97), (cx - 8, 97), (cx - 2, 84))
        + s.quadratic_bezier((cx - 2, 84), (cx - 6, 77), (cx - 13, 81))
    )
    s.draw_filled_closed_curve(draw, clap_l, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    clap_r = (
        s.cubic_bezier((cx + 14, 85), (cx + 20, 97), (cx + 8, 97), (cx + 2, 84))
        + s.quadratic_bezier((cx + 2, 84), (cx + 6, 77), (cx + 13, 81))
    )
    s.draw_filled_closed_curve(draw, clap_r, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # Rayitas de aplauso sobre las aletas
    s.draw_motion_lines(
        draw,
        [
            [(cx - 5, 75), (cx - 8, 71)],
            [(cx + 5, 75), (cx + 8, 71)],
        ],
        width=2.0 * s.SCALE,
    )

    # Destellitos alrededor de la pelotita y la foquita feliz
    s.draw_sparkle(draw, cx=26.0, cy=23.0, r=4.6)
    s.draw_sparkle(draw, cx=78.0, cy=21.0, r=5.0)
    s.draw_sparkle(draw, cx=93.0, cy=48.0, r=4.2)
    s.draw_sparkle(draw, cx=95.0, cy=88.0, r=4.4)

    return s.finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = s.save_sprite_pair("foca", img_a, img_b)
    print(f"Generados: {pa} y {pb}")


if __name__ == "__main__":
    main()
