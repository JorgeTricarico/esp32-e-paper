"""Generador de sprites 1-bit (128x128) para Barco (barco_a.png y barco_b.png)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List, Sequence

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


def circle_pts(rx: float, ry: float, ox: float = 0.0, oy: float = 0.0, steps: int = 20) -> List[Point]:
    """Genera puntos de una elipse centrada en (ox, oy) en coordenadas locales."""
    out: List[Point] = []
    for i in range(steps):
        a = 2.0 * math.pi * i / steps
        out.append((ox + rx * math.cos(a), oy + ry * math.sin(a)))
    return out


def draw_sailboat(
    draw,
    cx: float,
    cy: float,
    angle_deg: float = 0.0,
    waving_flag: bool = False,
) -> None:
    """Dibuja el velero redondeado con centro de referencia (cx, cy) en la linea de flotacion."""
    t = lambda pts: transform_pts(pts, cx, cy, angle_deg)

    # 1. Mastil vertical
    mast_x = -4.0
    s.draw_thick_curve(draw, t([(mast_x, -12), (mast_x, -68)]), width=s.STROKE, fill=s.BLACK)

    # 2. Vela grande triangular (derecha) con ligera curvatura amable
    main_sail = (
        [(mast_x + 5.0, -61)]
        + s.quadratic_bezier((mast_x + 5.0, -61), (25, -42), (39, -19))
        + s.quadratic_bezier((39, -19), (19, -17), (mast_x + 5.0, -19))
    )
    s.draw_filled_closed_curve(draw, t(main_sail), fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # 3. Vela menor / foque (izquierda) con separacion nitida del mastil
    jib_sail = (
        [(mast_x - 5.0, -54)]
        + s.quadratic_bezier((mast_x - 5.0, -54), (-22, -38), (-33, -20))
        + s.quadratic_bezier((-33, -20), (-18, -18), (mast_x - 5.0, -20))
    )
    s.draw_filled_closed_curve(draw, t(jib_sail), fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # 4. Banderin en la punta del mastil
    if not waving_flag:
        # Banderin quieto colgando suavemente
        flag = (
            [(mast_x, -68)]
            + s.quadratic_bezier((mast_x, -68), (11, -67), (15, -63))
            + s.quadratic_bezier((15, -63), (8, -60), (mast_x, -60))
        )
        s.draw_filled_closed_curve(draw, t(flag), fill=s.BLACK, outline=s.BLACK, width=1.8 * s.SCALE)
    else:
        # Banderin flameando alegremente al viento
        flag_wave = (
            s.quadratic_bezier((mast_x, -68), (5, -73), (12, -68))
            + s.quadratic_bezier((12, -68), (17, -64), (21, -67))
            + s.quadratic_bezier((21, -67), (15, -59), (9, -62))
            + s.quadratic_bezier((9, -62), (4, -64), (mast_x, -60))
        )
        s.draw_filled_closed_curve(draw, t(flag_wave), fill=s.BLACK, outline=s.BLACK, width=1.8 * s.SCALE)

    # Remate redondito en la punta del mastil
    s.draw_filled_closed_curve(
        draw,
        t(circle_pts(2.4, 2.4, mast_x, -69.5, steps=14)),
        fill=s.WHITE,
        outline=s.BLACK,
        width=s.THIN_STROKE,
    )

    # 5. Casco redondeado tierno (desde y=-14 hasta y=+9 bajo flotacion)
    hull = (
        s.quadratic_bezier((-41, -13), (0, -10), (43, -14))
        + s.cubic_bezier((43, -14), (40, -1), (31, 8), (20, 9))
        + [(-22, 9)]
        + s.cubic_bezier((-22, 9), (-33, 8), (-39, -1), (-41, -13))
    )
    s.draw_filled_closed_curve(draw, t(hull), fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # Franja superior decorativa del casco
    s.draw_thick_curve(
        draw,
        t(s.quadratic_bezier((-38, -7), (0, -4.5), (40, -8))),
        width=s.THIN_STROKE,
        fill=s.BLACK,
    )

    # Dos ojitos de buey redondos en el casco
    for px in (-14.0, 12.0):
        s.draw_filled_closed_curve(
            draw,
            t(circle_pts(3.4, 3.4, px, 0.5, steps=16)),
            fill=s.BLACK,
            outline=s.BLACK,
            width=1.2 * s.SCALE,
        )
        s.draw_filled_closed_curve(
            draw,
            t(circle_pts(1.2, 1.2, px - 0.9, -0.4, steps=10)),
            fill=s.WHITE,
            outline=None,
        )


def draw_droplet(draw, cx: float, cy: float, angle_deg: float = 0.0, scale: float = 1.0) -> None:
    """Dibuja una gotita de agua en forma de lagrima redondeada."""
    pts_local = (
        s.quadratic_bezier((0, -5.5 * scale), (4.2 * scale, 1.5 * scale), (0, 4.5 * scale))
        + s.quadratic_bezier((0, 4.5 * scale), (-4.2 * scale, 1.5 * scale), (0, -5.5 * scale))
    )
    pts = transform_pts(pts_local, cx, cy, angle_deg)
    s.draw_filled_closed_curve(draw, pts, fill=s.WHITE, outline=s.BLACK, width=2.0 * s.SCALE)


def draw_frame_a() -> s.Image.Image:
    """Frame A: velero sobre agua tranquila."""
    img, draw = s.new_hi_canvas()

    draw_sailboat(draw, cx=64.0, cy=94.0, angle_deg=0.0, waving_flag=False)

    # Mascara blanca abajo de la linea de agua tranquila para asentar el casco
    water_mask = [(8, 99), (120, 99), (120, 120), (8, 120)]
    draw.polygon([s.pt(x, y) for x, y in water_mask], fill=s.WHITE)

    # Lineas de agua tranquila (ondas muy suaves)
    wave1 = (
        s.quadratic_bezier((12, 99), (25, 97), (38, 99))
        + s.quadratic_bezier((38, 99), (51, 101), (64, 99))
        + s.quadratic_bezier((64, 99), (77, 97), (90, 99))
        + s.quadratic_bezier((90, 99), (103, 101), (116, 99))
    )
    wave2 = (
        s.quadratic_bezier((22, 109), (38, 107), (54, 109))
        + s.quadratic_bezier((54, 109), (70, 111), (86, 109))
        + s.quadratic_bezier((86, 109), (98, 107), (108, 109))
    )
    s.draw_thick_curve(draw, wave1, width=s.STROKE, fill=s.BLACK)
    s.draw_thick_curve(draw, wave2, width=s.THIN_STROKE, fill=s.BLACK)

    return s.finalize_1bit(img)


def draw_frame_b() -> s.Image.Image:
    """Frame B: velero inclinado navegando sobre olas altas y curvas con gotitas."""
    img, draw = s.new_hi_canvas()

    # Barquito ligeramente inclinado y elevado sobre la cresta para lucir los ojitos de buey
    draw_sailboat(draw, cx=64.0, cy=86.0, angle_deg=-8.5, waving_flag=True)

    # Ola alta delantera que cubre la base inferior del casco con crestas curvas
    wave_front_fill = (
        s.quadratic_bezier((8, 97), (18, 86), (30, 95))
        + s.quadratic_bezier((30, 95), (42, 103), (54, 92))
        + s.quadratic_bezier((54, 92), (66, 82), (78, 93))
        + s.quadratic_bezier((78, 93), (91, 103), (104, 91))
        + s.quadratic_bezier((104, 91), (113, 84), (120, 94))
        + [(120, 122), (8, 122)]
    )
    draw.polygon([s.pt(x, y) for x, y in wave_front_fill], fill=s.WHITE)

    wave_front_line = (
        s.quadratic_bezier((10, 97), (19, 86), (30, 95))
        + s.quadratic_bezier((30, 95), (42, 103), (54, 92))
        + s.quadratic_bezier((54, 92), (66, 82), (78, 93))
        + s.quadratic_bezier((78, 93), (91, 103), (104, 91))
        + s.quadratic_bezier((104, 91), (112, 85), (118, 94))
    )
    s.draw_thick_curve(draw, wave_front_line, width=s.STROKE, fill=s.BLACK)

    # Segunda ola curva inferior
    wave_low = (
        s.quadratic_bezier((16, 111), (32, 102), (48, 111))
        + s.quadratic_bezier((48, 111), (64, 118), (80, 110))
        + s.quadratic_bezier((80, 110), (96, 102), (112, 111))
    )
    s.draw_thick_curve(draw, wave_low, width=s.THIN_STROKE, fill=s.BLACK)

    # Gotitas de salpicadura en proa y popa
    draw_droplet(draw, cx=17.0, cy=73.0, angle_deg=-32.0, scale=0.95)
    draw_droplet(draw, cx=12.0, cy=83.0, angle_deg=-55.0, scale=0.75)
    draw_droplet(draw, cx=111.0, cy=72.0, angle_deg=35.0, scale=0.95)
    draw_droplet(draw, cx=116.0, cy=82.0, angle_deg=55.0, scale=0.75)

    return s.finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = s.save_sprite_pair("barco", img_a, img_b)
    print(f"Generados: {pa} y {pb}")


if __name__ == "__main__":
    main()
