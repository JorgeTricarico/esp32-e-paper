"""Generador de sprites 1-bit (128x128) para 'koala' (koala_a.png y koala_b.png)."""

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
        draw_sparkle,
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
        draw_sparkle,
        draw_thick_curve,
        finalize_1bit,
        new_hi_canvas,
        pt,
        quadratic_bezier,
        save_sprite_pair,
    )


def draw_eucalyptus_leaf(
    draw: ImageDraw.ImageDraw,
    p0: Point,
    p1: Point,
    ctrl_a: Point,
    ctrl_b: Point,
) -> None:
    """Dibuja una hojita alargada de eucalipto con nervadura central."""
    leaf_pts = (
        quadratic_bezier(p0, ctrl_a, p1, steps=14)
        + quadratic_bezier(p1, ctrl_b, p0, steps=14)[1:]
    )
    draw_filled_closed_curve(draw, leaf_pts, fill=WHITE, outline=BLACK, width=THIN_STROKE)
    mid = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
    draw_thick_curve(draw, [p0, mid], width=1.6 * SCALE, fill=BLACK)


def draw_branch(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la rama diagonal de eucalipto de abajo-izquierda a arriba-derecha."""
    branch_pts = [
        (11.0, 111.0),
        (110.0, 54.0),
        (115.0, 62.5),
        (16.0, 118.0),
    ]
    draw_filled_closed_curve(draw, branch_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Marcas sutiles de corteza en la rama
    draw_thick_curve(draw, [(25.0, 108.0), (36.0, 102.0)], width=1.8 * SCALE, fill=BLACK)
    draw_thick_curve(draw, [(94.0, 68.0), (104.0, 62.0)], width=1.8 * SCALE, fill=BLACK)

    # Hojitas de eucalipto en el extremo superior derecho (con >= 7 px de margen)
    draw_eucalyptus_leaf(draw, (103.0, 57.0), (116.0, 41.0), (102.0, 45.0), (116.0, 53.0))
    draw_eucalyptus_leaf(draw, (110.0, 61.0), (119.0, 73.0), (119.0, 61.0), (111.0, 71.0))
    # Hojita abajo a la izquierda
    draw_eucalyptus_leaf(draw, (22.0, 104.0), (12.0, 88.0), (11.0, 100.0), (23.0, 93.0))


def draw_fluffy_ear(draw: ImageDraw.ImageDraw, cx: float, cy: float, side: int) -> None:
    """Dibuja una oreja grande y redonda con onditas esponjosas de pelito (side: -1 izq, +1 der)."""
    r = 14.8
    # 3 lóbulos redondeados suaves en el borde exterior
    bumps = [
        (cx + 11.2 * side, cy - 8.2, 5.2),
        (cx + 13.6 * side, cy - 0.5, 5.4),
        (cx + 11.2 * side, cy + 7.2, 5.0),
    ]
    for bx, by, br in bumps:
        draw.ellipse(pt(bx - br, by - br) + pt(bx + br, by + br), fill=WHITE, outline=BLACK, width=int(round(STROKE)))

    # Círculo principal de la oreja encima para fundir el contorno suavemente
    draw.ellipse(pt(cx - r, cy - r) + pt(cx + r, cy + r), fill=WHITE, outline=BLACK, width=int(round(STROKE)))
    # Limpieza interior para dejar los lóbulos exteriores abiertos hacia adentro
    for bx, by, br in bumps:
        ri = br - 1.6
        draw.ellipse(pt(bx - ri, by - ri) + pt(bx + ri, by + ri), fill=WHITE)
    r_in = r - 1.8
    draw.ellipse(pt(cx - r_in, cy - r_in) + pt(cx + r_in, cy + r_in), fill=WHITE)

    # Detalle interior de oreja (curva suave peluda)
    in_x = cx + 2.4 * side
    inner = (
        quadratic_bezier((in_x - 3.5 * side, cy - 5.8), (in_x + 5.5 * side, cy - 4.8), (in_x + 5.5 * side, cy + 1.0), steps=10)
        + quadratic_bezier((in_x + 5.5 * side, cy + 1.0), (in_x + 4.5 * side, cy + 6.2), (in_x - 2.5 * side, cy + 5.2), steps=10)[1:]
    )
    draw_thick_curve(draw, inner, width=2.0 * SCALE, fill=BLACK)


def draw_koala_body_and_head(draw: ImageDraw.ImageDraw, happy: bool = False) -> None:
    """Dibuja el cuerpo abrazado a la rama, la cabeza, orejas, nariz y expresión."""
    # --- Patita trasera inferior asomando debajo de la rama ---
    hind = cubic_bezier((45.0, 93.0), (44.0, 107.0), (58.0, 110.0), (66.0, 99.0), steps=16)
    draw_filled_closed_curve(draw, hind + [(55.0, 87.0)], fill=WHITE, outline=BLACK, width=STROKE)

    # --- Cuerpo regordete sobre/detrás de la rama ---
    body_pts = (
        cubic_bezier((46.0, 60.0), (27.0, 70.0), (27.0, 96.0), (47.0, 99.0), steps=20)
        + cubic_bezier((47.0, 99.0), (63.0, 101.0), (77.0, 88.0), (74.0, 64.0), steps=20)[1:]
    )
    draw_filled_closed_curve(draw, body_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # --- Bracito derecho abrazando la rama por arriba ---
    arm_y_shift = 2.5 if happy else 0.0
    arm_top = (
        cubic_bezier((63.0, 67.0 + arm_y_shift), (78.0, 64.0 + arm_y_shift), (86.0, 70.5 + arm_y_shift), (81.5, 76.5 + arm_y_shift), steps=14)
        + quadratic_bezier((81.5, 76.5 + arm_y_shift), (75.0, 78.5 + arm_y_shift), (65.0, 75.5 + arm_y_shift), steps=10)[1:]
    )
    draw_filled_closed_curve(draw, arm_top, fill=WHITE, outline=BLACK, width=STROKE)

    # --- Bracito delantero izquierdo abrazando el frente de la rama (nace suave del hombro) ---
    arm_front = (
        cubic_bezier((40.0, 69.0), (39.0, 86.0), (55.0, 92.0), (64.0, 85.0), steps=16)
        + cubic_bezier((64.0, 85.0), (67.0, 79.5), (58.0, 76.0), (50.0, 74.0), steps=14)[1:]
    )
    draw_filled_closed_curve(draw, arm_front, fill=WHITE, outline=BLACK, width=STROKE)
    # Limpiar unión interna hombro izquierdo sin tocar el contorno exterior del torso
    draw.ellipse(pt(41.5, 68.0) + pt(51.5, 76.0), fill=WHITE)

    # --- Orejas grandes y redondas con pelitos ---
    hcx, hcy = 55.0, 42.0
    draw_fluffy_ear(draw, hcx - 21.0, hcy - 7.0, side=-1)
    draw_fluffy_ear(draw, hcx + 21.0, hcy - 7.0, side=1)

    # --- Cabeza redonda y tierna ---
    rx, ry = 23.5, 20.5
    draw.ellipse(pt(hcx - rx, hcy - ry) + pt(hcx + rx, hcy + ry), fill=WHITE, outline=BLACK, width=int(round(STROKE)))

    # --- Nariz ovalada negra grande ---
    nrx, nry = 4.8, 7.6
    ncy = hcy + 3.2
    draw.ellipse(pt(hcx - nrx, ncy - nry) + pt(hcx + nrx, ncy + nry), fill=BLACK)
    # Brillo blanco en la nariz
    draw.ellipse(pt(hcx - 2.3, ncy - 4.4) + pt(hcx - 0.5, ncy - 2.0), fill=WHITE)

    # --- Ojos y boca ---
    eye_y = hcy - 2.5
    if not happy:
        # Frame A: ojos redondos brillantes + boquita dulce
        for ex in (hcx - 11.0, hcx + 11.0):
            r_eye = 3.8
            draw.ellipse(pt(ex - r_eye, eye_y - r_eye) + pt(ex + r_eye, eye_y + r_eye), fill=BLACK)
            draw.ellipse(pt(ex - 2.1, eye_y - 2.2) + pt(ex - 0.2, eye_y - 0.3), fill=WHITE)
        draw_thick_curve(
            draw,
            quadratic_bezier((hcx - 3.6, hcy + 13.0), (hcx, hcy + 16.0), (hcx + 3.6, hcy + 13.0)),
            width=2.1 * SCALE,
            fill=BLACK,
        )
    else:
        # Frame B: ojos felices arqueados ^ ^ + boquita abierta masticando hojita
        for ex in (hcx - 11.0, hcx + 11.0):
            draw_thick_curve(
                draw,
                quadratic_bezier((ex - 4.5, eye_y + 1.5), (ex, eye_y - 4.5), (ex + 4.5, eye_y + 1.5)),
                width=2.7 * SCALE,
                fill=BLACK,
            )
        # Boquita abierta
        mouth = (
            [(hcx - 4.2, hcy + 12.2), (hcx + 4.2, hcy + 12.2)]
            + quadratic_bezier((hcx + 4.2, hcy + 12.2), (hcx + 3.8, hcy + 17.5), (hcx, hcy + 17.5), steps=10)
            + quadratic_bezier((hcx, hcy + 17.5), (hcx - 3.8, hcy + 17.5), (hcx - 4.2, hcy + 12.2), steps=10)
        )
        draw_filled_closed_curve(draw, mouth, fill=BLACK, outline=BLACK, width=1.5 * SCALE)

        # Hojita de eucalipto saliendo clara hacia la derecha sobre fondo blanco
        draw_eucalyptus_leaf(
            draw,
            (hcx + 3.0, hcy + 14.5),
            (hcx + 21.0, hcy + 13.0),
            (hcx + 11.5, hcy + 8.5),
            (hcx + 12.5, hcy + 19.5),
        )


def draw_frame_a() -> Image.Image:
    img, draw = new_hi_canvas()
    draw_branch(draw)
    draw_koala_body_and_head(draw, happy=False)
    return finalize_1bit(img)


def draw_frame_b() -> Image.Image:
    img, draw = new_hi_canvas()
    draw_branch(draw)
    draw_koala_body_and_head(draw, happy=True)

    # Destellitos de alegría alrededor del koala
    draw_sparkle(draw, 22.0, 18.0, r=5.0)
    draw_sparkle(draw, 91.0, 20.0, r=4.8)
    draw_sparkle(draw, 98.0, 44.0, r=4.0)
    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("koala", img_a, img_b)
    print(f"Guardado: {pa}")
    print(f"Guardado: {pb}")


if __name__ == "__main__":
    main()
