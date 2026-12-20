"""Generador de sprites 1-bit (128x128) para Casa (casa_a.png y casa_b.png)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import _style as s
else:
    from . import _style as s

Point = s.Point


def draw_heart(draw, cx: float, cy: float, size: float = 6.0) -> None:
    """Dibuja un corazoncito relleno negro redondeado y tierno."""
    pts = (
        s.cubic_bezier((cx, cy + size * 0.9), (cx - size * 1.1, cy + size * 0.1), (cx - size * 1.1, cy - size * 0.75), (cx - size * 0.45, cy - size * 0.75))
        + s.quadratic_bezier((cx - size * 0.45, cy - size * 0.75), (cx - size * 0.08, cy - size * 0.75), (cx, cy - size * 0.32))
        + s.quadratic_bezier((cx, cy - size * 0.32), (cx + size * 0.08, cy - size * 0.75), (cx + size * 0.45, cy - size * 0.75))
        + s.cubic_bezier((cx + size * 0.45, cy - size * 0.75), (cx + size * 1.1, cy - size * 0.75), (cx + size * 1.1, cy + size * 0.1), (cx, cy + size * 0.9))
    )
    s.draw_filled_closed_curve(draw, pts, fill=s.BLACK, outline=s.BLACK, width=1.6 * s.SCALE)


def draw_grass_base(draw, y_ground: float = 112.0) -> None:
    """Dibuja linea de suelo con mechoncitos de pasto tiernos a los lados."""
    s.draw_thick_curve(draw, [(14, y_ground), (114, y_ground)], width=s.THIN_STROKE, fill=s.BLACK)

    # Mechoncito de pasto izquierdo
    tuft_l = (
        s.quadratic_bezier((22, y_ground), (19, y_ground - 8), (15, y_ground - 10))
        + s.quadratic_bezier((15, y_ground - 10), (22, y_ground - 6), (25, y_ground - 12))
        + s.quadratic_bezier((25, y_ground - 12), (26, y_ground - 5), (30, y_ground - 7))
        + s.quadratic_bezier((30, y_ground - 7), (28, y_ground - 2), (28, y_ground))
    )
    s.draw_filled_closed_curve(draw, tuft_l, fill=s.WHITE, outline=s.BLACK, width=s.THIN_STROKE)

    # Mechoncito de pasto derecho
    tuft_r = (
        s.quadratic_bezier((100, y_ground), (99, y_ground - 6), (96, y_ground - 8))
        + s.quadratic_bezier((96, y_ground - 8), (102, y_ground - 5), (104, y_ground - 12))
        + s.quadratic_bezier((104, y_ground - 12), (106, y_ground - 6), (112, y_ground - 9))
        + s.quadratic_bezier((112, y_ground - 9), (109, y_ground - 3), (108, y_ground))
    )
    s.draw_filled_closed_curve(draw, tuft_r, fill=s.WHITE, outline=s.BLACK, width=s.THIN_STROKE)


def draw_house_base(draw, door_open: bool = False) -> None:
    """Dibuja la casita compartida (paredes, chimenea, techo, puerta y ventana)."""
    cx = 64.0
    y_ground = 112.0

    # 1. Chimenea al lado derecho (detras del techo)
    chimney = [(81, 52), (81, 32), (93, 32), (93, 56)]
    s.draw_filled_closed_curve(draw, chimney, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)
    # Sombrerete redondeado de la chimenea
    chim_cap = s.pt(79, 28) + s.pt(95, 34)
    draw.rounded_rectangle(chim_cap, radius=2.5 * s.SCALE, fill=s.WHITE, outline=s.BLACK, width=int(round(s.STROKE)))

    # 2. Cuerpo de la casa (paredes con base limpia)
    walls = [
        (30, 62),
        (64, 38),
        (98, 62),
        (98, y_ground),
        (30, y_ground),
    ]
    s.draw_filled_closed_curve(draw, walls, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # 3. Techo a dos aguas gordito y redondeado con aleros amables
    roof = (
        s.quadratic_bezier((20, 66), (18, 61), (24, 57))
        + [(60, 31)]
        + s.quadratic_bezier((60, 31), (64, 28), (68, 31))
        + [(104, 57)]
        + s.quadratic_bezier((104, 57), (110, 61), (108, 66))
        + s.quadratic_bezier((108, 66), (104, 68), (99, 65))
        + [(64, 40), (29, 65)]
        + s.quadratic_bezier((29, 65), (24, 68), (20, 66))
    )
    s.draw_filled_closed_curve(draw, roof, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # Ventanita redonda chiquita en el atico bajo el pico del techo
    draw.ellipse(s.pt(59, 47) + s.pt(69, 57), fill=s.WHITE, outline=s.BLACK, width=int(round(s.THIN_STROKE)))

    # 4. Puerta en el lado izquierdo (x=39..57, y=75..112)
    dx0, dy0, dx1, dy1 = 39.0, 74.0, 57.0, y_ground
    door_arch = (
        [(dx0, dy1), (dx0, dy0 + 8)]
        + s.quadratic_bezier((dx0, dy0 + 8), (dx0, dy0), ((dx0 + dx1) / 2, dy0))
        + s.quadratic_bezier(((dx0 + dx1) / 2, dy0), (dx1, dy0), (dx1, dy0 + 8))
        + [(dx1, dy1)]
    )

    if not door_open:
        # Puerta cerrada con picaporte
        s.draw_filled_closed_curve(draw, door_arch, fill=s.WHITE, outline=s.BLACK, width=s.THIN_STROKE)
        # Picaporte negro nitido
        draw.ellipse(s.pt(51.5, 93.0) + s.pt(54.8, 96.3), fill=s.BLACK)
    else:
        # Vano oscuro acogedor de la puerta abierta
        s.draw_filled_closed_curve(draw, door_arch, fill=s.BLACK, outline=s.BLACK, width=s.THIN_STROKE)
        # Hoja de puerta abierta hacia afuera-izquierda en perspectiva suave
        open_leaf = [
            (dx0, dy1),
            (dx0, dy0 + 5),
            (dx0 - 11, dy0 + 8),
            (dx0 - 11, dy1 + 2),
        ]
        s.draw_filled_closed_curve(draw, open_leaf, fill=s.WHITE, outline=s.BLACK, width=s.THIN_STROKE)
        # Picaporte en la hoja abierta
        draw.ellipse(s.pt(dx0 - 9.0, 94.0) + s.pt(dx0 - 6.3, 96.7), fill=s.BLACK)

    # 5. Ventanita con cruz en el lado derecho (x=68..88, y=74..93)
    wx0, wy0, wx1, wy1 = 68.0, 74.0, 88.0, 93.0
    draw.rounded_rectangle(
        s.pt(wx0, wy0) + s.pt(wx1, wy1),
        radius=3.0 * s.SCALE,
        fill=s.WHITE,
        outline=s.BLACK,
        width=int(round(s.THIN_STROKE)),
    )
    # Cruz de la ventana
    wmx, wmy = (wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0
    s.draw_thick_curve(draw, [(wmx, wy0 + 1), (wmx, wy1 - 1)], width=2.0 * s.SCALE, fill=s.BLACK)
    s.draw_thick_curve(draw, [(wx0 + 1, wmy), (wx1 - 1, wmy)], width=2.0 * s.SCALE, fill=s.BLACK)
    # Alfeizar tierno debajo de la ventana
    draw.rounded_rectangle(
        s.pt(wx0 - 2.0, wy1 - 0.5) + s.pt(wx1 + 2.0, wy1 + 3.5),
        radius=1.5 * s.SCALE,
        fill=s.WHITE,
        outline=s.BLACK,
        width=int(round(2.0 * s.SCALE)),
    )

    # 6. Base de pastito y suelo
    draw_grass_base(draw, y_ground=y_ground)


def draw_puff(draw, cx: float, cy: float, r: float) -> None:
    """Dibuja una bolita/nubecita de humo esponjosa."""
    draw.ellipse(
        s.pt(cx - r, cy - r) + s.pt(cx + r, cy + r),
        fill=s.WHITE,
        outline=s.BLACK,
        width=int(round(s.THIN_STROKE)),
    )


def draw_frame_a() -> s.Image.Image:
    """Frame A: casita clasica en reposo con puerta cerrada."""
    img, draw = s.new_hi_canvas()
    draw_house_base(draw, door_open=False)
    return s.finalize_1bit(img)


def draw_frame_b() -> s.Image.Image:
    """Frame B: misma casita con humo alegre, puerta abierta, destellos y corazoncito."""
    img, draw = s.new_hi_canvas()
    draw_house_base(draw, door_open=True)

    # Humo rizado y bolitas saliendo alegremente de la chimenea (y=11..25)
    s.draw_thick_curve(
        draw,
        s.cubic_bezier((87, 26), (83, 23), (88, 20), (86, 17)),
        width=2.0 * s.SCALE,
        fill=s.BLACK,
    )
    draw_puff(draw, cx=91.5, cy=21.0, r=3.4)
    draw_puff(draw, cx=98.5, cy=15.0, r=4.8)
    draw_puff(draw, cx=108.0, cy=11.5, r=3.8)

    # Corazoncito alegre flotando sobre el techo (lado izquierdo para equilibrar)
    draw_heart(draw, cx=36.0, cy=28.0, size=6.0)

    # Destellos de luz calida alrededor de la ventana y techo (bien separados de los bordes)
    s.draw_sparkle(draw, cx=108.0, cy=76.0, r=4.2)
    s.draw_sparkle(draw, cx=24.0, cy=40.0, r=3.8)

    return s.finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = s.save_sprite_pair("casa", img_a, img_b)
    print(f"Generados: {pa} y {pb}")


if __name__ == "__main__":
    main()
