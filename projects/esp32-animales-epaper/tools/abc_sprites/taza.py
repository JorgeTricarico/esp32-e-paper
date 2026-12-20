"""Generador de sprites 1-bit (128x128) para TAZA (taza_a.png y taza_b.png)."""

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
    from _style import (
        BLACK,
        SCALE,
        STROKE,
        THIN_STROKE,
        WHITE,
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


def draw_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float = 8.5) -> None:
    """Dibuja un corazon suave y simetrico en (cx, cy)."""
    # Construimos el corazon con dos mitades de Bezier cubica
    top_dip = (cx, cy - size * 0.28)
    bot_tip = (cx, cy + size * 0.92)

    right_half = cubic_bezier(
        top_dip,
        (cx + size * 0.55, cy - size * 1.05),
        (cx + size * 1.35, cy - size * 0.15),
        bot_tip,
        steps=24,
    )
    left_half = cubic_bezier(
        bot_tip,
        (cx - size * 1.35, cy - size * 0.15),
        (cx - size * 0.55, cy - size * 1.05),
        top_dip,
        steps=24,
    )
    pts = right_half + left_half
    draw_filled_closed_curve(draw, pts, fill=BLACK, outline=BLACK, width=1.6 * SCALE)

    # Brillo curvo blanco sutil en el lobulo superior izquierdo
    shine_pts = quadratic_bezier(
        (cx - size * 0.62, cy - size * 0.10),
        (cx - size * 0.65, cy - size * 0.42),
        (cx - size * 0.34, cy - size * 0.45),
        steps=10,
    )
    draw_thick_curve(draw, shine_pts, width=1.5 * SCALE, fill=WHITE)


def draw_cup_and_saucer(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la taza gordita sobre su platito, asa a la derecha y corazon al frente."""
    cx = 56.0

    # --- Platito (base inferior y plato principal) ---
    # Pie sutil del platito
    draw.ellipse(
        pt(cx - 21.0, 102.0) + pt(cx + 21.0, 111.5),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE * 0.9)),
    )
    # Disco del platito
    draw.ellipse(
        pt(cx - 39.5, 90.0) + pt(cx + 39.5, 108.5),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )
    # Aro interior del platito
    draw.arc(
        pt(cx - 28.0, 93.5) + pt(cx + 28.0, 104.5),
        start=10,
        end=170,
        fill=BLACK,
        width=int(round(THIN_STROKE * 0.85)),
    )

    # --- Asa curva a la derecha (dibujada antes del cuerpo para union limpia) ---
    handle_pts = cubic_bezier(
        (80.0, 62.0),
        (106.5, 59.0),
        (106.5, 89.0),
        (78.0, 86.5),
        steps=32,
    )
    draw_thick_curve(draw, handle_pts, width=10.5 * SCALE, fill=BLACK)
    draw_thick_curve(draw, handle_pts, width=4.0 * SCALE, fill=WHITE)

    # --- Cuerpo gordito de la taza ---
    cup_body = (
        [(cx - 29.0, 54.0)]
        + cubic_bezier((cx - 29.0, 54.0), (cx - 29.5, 81.0), (cx - 20.5, 98.0), (cx - 10.0, 99.5), steps=24)
        + quadratic_bezier((cx - 10.0, 99.5), (cx, 101.2), (cx + 10.0, 99.5), steps=12)
        + cubic_bezier((cx + 10.0, 99.5), (cx + 20.5, 98.0), (cx + 29.5, 81.0), (cx + 29.0, 54.0), steps=24)
    )
    draw_filled_closed_curve(draw, cup_body, fill=WHITE, outline=BLACK, width=STROKE)

    # --- Boca superior eliptica y bebida caliente ---
    draw.ellipse(
        pt(cx - 29.0, 46.5) + pt(cx + 29.0, 61.5),
        fill=WHITE,
        outline=BLACK,
        width=int(round(STROKE)),
    )
    # Superficie de cafe/chocolate oscuro dentro de la taza
    draw.ellipse(
        pt(cx - 22.8, 50.8) + pt(cx + 22.8, 59.0),
        fill=BLACK,
    )
    # Reflejo blanco sutil sobre la bebida
    draw_thick_curve(
        draw,
        quadratic_bezier((cx - 14.0, 55.2), (cx - 6.0, 57.0), (cx + 2.0, 56.2), steps=14),
        width=1.4 * SCALE,
        fill=WHITE,
    )

    # --- Corazon en el frente de la taza ---
    draw_heart(draw, cx=cx, cy=77.5, size=8.6)


def draw_steam_and_sparkles(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja 3 ondas fluidas de vapor caliente y destellitos alrededor."""
    # Tres ondas en S amplias y fluidas subiendo desde la boca de la taza
    steam_left = (
        cubic_bezier((40.0, 43.0), (34.0, 35.0), (46.5, 29.0), (40.5, 21.0), steps=20)
        + quadratic_bezier((40.5, 21.0), (36.5, 16.0), (41.0, 12.0), steps=12)
    )
    steam_mid = (
        cubic_bezier((56.0, 42.5), (62.5, 34.0), (49.5, 26.5), (56.5, 18.0), steps=20)
        + quadratic_bezier((56.5, 18.0), (60.5, 13.0), (55.5, 8.5), steps=12)
    )
    steam_right = (
        cubic_bezier((72.0, 43.0), (66.5, 35.0), (78.5, 29.0), (72.5, 21.0), steps=20)
        + quadratic_bezier((72.5, 21.0), (68.5, 16.0), (73.0, 12.0), steps=12)
    )

    for s_pts in (steam_left, steam_mid, steam_right):
        draw_thick_curve(draw, s_pts, width=2.6 * SCALE, fill=BLACK)

    # Destellitos alrededor (margen >= 8 px)
    draw_sparkle(draw, cx=24.0, cy=24.0, r=4.4, fill=BLACK, width=THIN_STROKE)
    draw_sparkle(draw, cx=91.0, cy=22.0, r=4.6, fill=BLACK, width=THIN_STROKE)
    draw_sparkle(draw, cx=14.0, cy=62.0, r=4.0, fill=BLACK, width=THIN_STROKE)
    draw_sparkle(draw, cx=110.0, cy=48.0, r=4.2, fill=BLACK, width=THIN_STROKE)


def draw_frame_a():
    img, draw = new_hi_canvas(WHITE)
    draw_cup_and_saucer(draw)
    return finalize_1bit(img)


def draw_frame_b():
    img, draw = new_hi_canvas(WHITE)
    draw_cup_and_saucer(draw)
    draw_steam_and_sparkles(draw)
    return finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = save_sprite_pair("taza", img_a, img_b)
    print(f"Generado taza: {pa}, {pb}")


if __name__ == "__main__":
    main()
