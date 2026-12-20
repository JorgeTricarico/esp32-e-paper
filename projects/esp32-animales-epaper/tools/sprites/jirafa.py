"""Genera los sprites monocromaticos 1-bit de la jirafa (jirafa_a.png y jirafa_b.png).

Tamano exacto: 168x128 px, fondo blanco (255) y trazos negros (0) puros.
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Configuracion de lienzo final 1-bit (168x128 px)
WIDTH = 168
HEIGHT = 128
SCALE = 4  # Supersampling 4x para curvas suaves y trazos limpios
SW = WIDTH * SCALE
SH = HEIGHT * SCALE
STROKE = 12  # ~3 px al reducir 4x

WHITE = 255
BLACK = 0


def sc(val: float) -> int:
    return int(round(val * SCALE))


def pt(x: float, y: float) -> tuple[int, int]:
    return (sc(x), sc(y))


def get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Intenta cargar una fuente bold legible en Windows; fallback a default."""
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
        "C:/Windows/Fonts/seguisb.ttf",
        "C:/Windows/Fonts/verdanab.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def catmull_rom(
    points: list[tuple[float, float]],
    steps_per_seg: int = 16,
    closed: bool = False,
) -> list[tuple[float, float]]:
    """Interpola una curva suave Catmull-Rom a traves de los puntos de control."""
    if len(points) < 3:
        return list(points)

    if closed:
        pts = [points[-1]] + list(points) + [points[0], points[1]]
    else:
        if len(points) < 4:
            return list(points)
        pts = list(points)

    out: list[tuple[float, float]] = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for step in range(steps_per_seg):
            t = step / steps_per_seg
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    if not closed:
        out.append(pts[-2])
    return out


def draw_thick_curve(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[float, float]],
    width: int = STROKE,
    fill: int = BLACK,
    closed: bool = False,
) -> None:
    """Dibuja una polilinea suave con remates y uniones redondeadas."""
    if not points:
        return
    spts = [pt(x, y) for x, y in points]
    if closed:
        spts = spts + [spts[0]]
    draw.line(spts, fill=fill, width=width, joint="curve")
    r = width / 2.0
    for sx, sy in spts:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def draw_filled_shape(
    draw: ImageDraw.ImageDraw,
    ctrl_pts: list[tuple[float, float]],
    fill: int = WHITE,
    outline: int | None = BLACK,
    width: int = STROKE,
    steps_per_seg: int = 12,
) -> None:
    """Dibuja una forma cerrada Catmull-Rom rellena y con contorno limpio."""
    pts = catmull_rom(ctrl_pts, steps_per_seg=steps_per_seg, closed=True)
    draw.polygon([pt(x, y) for x, y in pts], fill=fill)
    if outline is not None and width > 0:
        draw_thick_curve(draw, pts, width=width, fill=outline, closed=True)


def draw_leaf(
    draw: ImageDraw.ImageDraw,
    base: tuple[float, float],
    tip: tuple[float, float],
    bulge: float = 3.8,
    stroke: int = STROKE - 3,
    stem: bool = False,
) -> None:
    """Dibuja una hojita alargada con contorno, relleno blanco y nervadura central."""
    bx, by = base
    tx, ty = tip
    dx = tx - bx
    dy = ty - by
    length = math.hypot(dx, dy)
    if length < 1e-3:
        return
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux

    if stem:
        stem_start = (bx - ux * 2.5, by - uy * 2.5)
        draw_thick_curve(draw, [stem_start, base], width=6, fill=BLACK)

    # Forma de hoja afinada hacia la punta para no verse circular
    m1 = (bx + dx * 0.38 + nx * bulge, by + dy * 0.38 + ny * bulge)
    m2 = (bx + dx * 0.40 - nx * bulge, by + dy * 0.40 - ny * bulge)
    taper1 = (bx + dx * 0.72 + nx * (bulge * 0.55), by + dy * 0.72 + ny * (bulge * 0.55))
    taper2 = (bx + dx * 0.72 - nx * (bulge * 0.55), by + dy * 0.72 - ny * (bulge * 0.55))

    pts = catmull_rom([base, m1, taper1, tip, taper2, m2], steps_per_seg=8, closed=True)
    draw.polygon([pt(x, y) for x, y in pts], fill=WHITE)
    draw_thick_curve(draw, pts, width=stroke, fill=BLACK, closed=True)

    vein_start = (bx + dx * 0.14, by + dy * 0.14)
    vein_end = (bx + dx * 0.70, by + dy * 0.70)
    draw_thick_curve(draw, [vein_start, vein_end], width=5, fill=BLACK)


def draw_giraffe_spot(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float = 0.0,
    sides: int = 5,
    phase: float = 0.3,
) -> None:
    """Dibuja una manchita poligonal-redondeada bien definida de jirafa."""
    rad_rot = math.radians(angle_deg)
    ca, sa = math.cos(rad_rot), math.sin(rad_rot)
    ctrl: list[tuple[float, float]] = []
    for i in range(sides):
        ang = 2.0 * math.pi * i / sides + phase
        mod = 1.0 + 0.12 * math.sin(2.0 * ang + phase * 1.7)
        lx = rx * mod * math.cos(ang)
        ly = ry * mod * math.sin(ang)
        gx = cx + lx * ca - ly * sa
        gy = cy + lx * sa + ly * ca
        ctrl.append((gx, gy))
    pts = catmull_rom(ctrl, steps_per_seg=6, closed=True)
    draw.polygon([pt(x, y) for x, y in pts], fill=BLACK)


def draw_leg(
    draw: ImageDraw.ImageDraw,
    top_x: float,
    top_y: float,
    bot_x: float,
    bot_y: float,
    w_top: float = 6.6,
    w_bot: float = 5.6,
    open_top: bool = True,
) -> None:
    """Dibuja una pata larga y esbelta de jirafa con pezuña negra."""
    tl = (top_x - w_top / 2.0, top_y)
    tr = (top_x + w_top / 2.0, top_y)
    br = (bot_x + w_bot / 2.0, bot_y - 4.0)
    bl = (bot_x - w_bot / 2.0, bot_y - 4.0)

    draw.polygon([pt(*tl), pt(*tr), pt(*br), pt(*bl)], fill=WHITE)
    if open_top:
        draw_thick_curve(draw, [tl, bl], width=STROKE - 2)
        draw_thick_curve(draw, [tr, br], width=STROKE - 2)
    else:
        draw_thick_curve(draw, [tl, tr, br, bl], width=STROKE - 2, closed=True)

    hx0 = bot_x - w_bot / 2.0 - 0.6
    hx1 = bot_x + w_bot / 2.0 + 0.8
    hy0 = bot_y - 5.2
    hy1 = bot_y + 0.8
    draw.rounded_rectangle(
        [sc(hx0), sc(hy0), sc(hx1), sc(hy1)],
        radius=sc(2.2),
        fill=BLACK,
    )


def draw_tree(draw: ImageDraw.ImageDraw, frame_b: bool = False) -> None:
    """Dibuja el arbol alto a la derecha con rama y hojas al alcance de la jirafa."""
    # Base de pastito sutil en el tronco
    draw_thick_curve(
        draw,
        [(139, 120.5), (148, 120.0), (159, 120.0), (165, 120.5)],
        width=8,
        fill=BLACK,
    )

    # Tronco y rama principal saliendo hacia la izquierda (x >= 119)
    trunk_pts = [
        (148, 120),
        (150, 98),
        (149, 75),
        (146, 58),
        (136, 48),
        (124, 41),
        (119, 39),
        (120, 36),
        (131, 40),
        (147, 50),
        (153, 42),
        (158, 43),
        (156, 56),
        (158, 78),
        (159, 100),
        (161, 120),
    ]
    draw.polygon([pt(x, y) for x, y in trunk_pts], fill=WHITE)
    draw_thick_curve(
        draw,
        [(148, 120), (150, 98), (149, 75), (146, 58), (136, 48), (124, 41), (119, 39)],
        width=STROKE - 1,
    )
    draw_thick_curve(
        draw,
        [(161, 120), (159, 100), (158, 78), (156, 56), (159, 43)],
        width=STROKE - 1,
    )
    draw_thick_curve(
        draw,
        [(147, 50), (136, 43), (123, 37)],
        width=STROKE - 2,
    )
    # Lineas sutiles de corteza en el tronco
    draw_thick_curve(draw, [(154, 112), (154, 86), (152, 66)], width=6)

    # Copa frondosa festoneada arriba a la derecha (x = 123..166)
    canopy_ctrl = [
        (125, 34),
        (121, 26),
        (125, 17),
        (133, 14),
        (140, 8),
        (150, 7),
        (158, 12),
        (164, 18),
        (166, 27),
        (164, 37),
        (158, 43),
        (149, 43),
        (139, 40),
        (131, 38),
    ]
    draw_filled_shape(draw, canopy_ctrl, fill=WHITE, outline=BLACK, width=STROKE, steps_per_seg=8)

    # Arcos suaves de follaje dentro de la copa (curvas redondeadas hacia abajo)
    draw.arc([sc(129), sc(17), sc(144), sc(26)], start=190, end=350, fill=BLACK, width=7)
    draw.arc([sc(146), sc(22), sc(160), sc(31)], start=190, end=350, fill=BLACK, width=7)
    draw.arc([sc(135), sc(27), sc(149), sc(35)], start=185, end=345, fill=BLACK, width=6)

    # Hojitas individuales en la rama alta (al alcance de la jirafa)
    if not frame_b:
        draw_leaf(draw, (122, 36), (112, 26), bulge=3.7, stroke=STROKE - 3)
        draw_leaf(draw, (119, 39), (104, 40), bulge=3.8, stroke=STROKE - 3)
        draw_leaf(draw, (123, 42), (112, 52), bulge=3.7, stroke=STROKE - 3)
        draw_leaf(draw, (132, 44), (126, 55), bulge=3.5, stroke=STROKE - 3)
    else:
        # La hoja central fue arrancada/mordida; quedan las de arriba y abajo bien separadas del hocico
        draw_leaf(draw, (123, 35), (115, 24), bulge=3.6, stroke=STROKE - 3)
        draw_leaf(draw, (124, 43), (117, 54), bulge=3.6, stroke=STROKE - 3)
        draw_leaf(draw, (133, 44), (128, 56), bulge=3.5, stroke=STROKE - 3)

        # Hojitas alargadas cayendo suavemente debajo de la rama
        draw_leaf(draw, (118, 61), (108, 70), bulge=3.0, stroke=STROKE - 3, stem=True)
        draw_leaf(draw, (127, 74), (136, 84), bulge=3.0, stroke=STROKE - 3, stem=True)
        draw_leaf(draw, (112, 89), (103, 99), bulge=2.9, stroke=STROKE - 3, stem=True)

        # Curvas sutiles de movimiento al caer
        draw_thick_curve(draw, [(119, 57), (120, 60)], width=5)
        draw_thick_curve(draw, [(124, 68), (123, 71)], width=5)
        draw_thick_curve(draw, [(115, 83), (116, 86)], width=5)


def draw_ear(
    draw: ImageDraw.ImageDraw,
    base: tuple[float, float],
    tip: tuple[float, float],
    bulge: float = 3.0,
    inner_line: bool = True,
) -> None:
    """Dibuja una orejita almendrada de jirafa."""
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    m1 = (bx + dx * 0.45 + nx * bulge, by + dy * 0.45 + ny * bulge)
    m2 = (bx + dx * 0.45 - nx * bulge, by + dy * 0.45 - ny * bulge)
    draw_filled_shape(draw, [base, m1, tip, m2], fill=WHITE, outline=BLACK, width=STROKE - 2, steps_per_seg=8)
    if inner_line:
        draw_thick_curve(
            draw,
            [(bx + ux * 2.5, by + uy * 2.5), (bx + dx * 0.62, by + dy * 0.62)],
            width=5,
            fill=BLACK,
        )


def draw_ossicone(
    draw: ImageDraw.ImageDraw,
    base: tuple[float, float],
    tip: tuple[float, float],
    ball_r: float = 3.0,
) -> None:
    """Dibuja un cuernito (osicono) de jirafa delgado con bolita redonda en la punta."""
    draw_thick_curve(draw, [base, tip], width=7, fill=BLACK)
    tx, ty = tip
    draw.ellipse(
        [sc(tx - ball_r), sc(ty - ball_r), sc(tx + ball_r), sc(ty + ball_r)],
        fill=BLACK,
    )


def draw_giraffe(draw: ImageDraw.ImageDraw, frame_b: bool = False) -> None:
    """Dibuja la jirafa simpatica con cuello largo, manchitas y patas largas."""
    if not frame_b:
        far_hind = ((33, 88), (34, 120))
        near_hind = ((26, 87), (26, 120))
        far_front = ((53, 88), (54, 120))
        near_front = ((59, 87), (60, 120))

        tail_pts = [(24, 79), (18, 86), (16, 97)]
        tail_tip = (16, 98.5)

        torso_ctrl = [
            (25, 76),
            (39, 73),
            (55, 70),
            (63, 76),
            (63, 86),
            (54, 92),
            (38, 93),
            (26, 90),
            (22, 83),
        ]

        neck_back = [(50, 72), (59, 55), (68, 38)]
        neck_front = [(62, 82), (69, 62), (76, 43)]

        body_spots = [
            (32, 83, 4.4, 3.6, -15, 0.2),
            (44, 80, 4.8, 3.8, 12, 1.1),
            (55, 81, 4.0, 3.4, -10, 0.7),
            (40, 88, 3.6, 2.8, 5, 1.9),
        ]
        # 3 manchas bien definidas y centradas en el cuello (lejos del menton)
        neck_spots = [
            (58, 70, 3.3, 2.8, 18, 0.4),
            (63, 60, 3.0, 2.5, -20, 1.2),
            (67, 50, 2.6, 2.2, 15, 0.8),
        ]
    else:
        # Frame B: inclinada/estirada hacia las hojas con buen aire respecto al arbol y a la burbuja
        far_hind = ((36, 88), (33, 120))
        near_hind = ((29, 87), (26, 120))
        far_front = ((58, 88), (62, 120))
        near_front = ((64, 87), (70, 120))

        tail_pts = [(26, 79), (18, 83), (14, 91)]
        tail_tip = (13.2, 92.5)

        torso_ctrl = [
            (28, 76),
            (43, 72),
            (59, 69),
            (68, 76),
            (68, 86),
            (59, 92),
            (43, 93),
            (30, 90),
            (25, 83),
        ]

        neck_back = [(54, 71), (67, 53), (79, 36)]
        neck_front = [(66, 82), (77, 60), (86, 43)]

        body_spots = [
            (35, 83, 4.4, 3.6, -10, 0.2),
            (48, 80, 4.8, 3.8, 15, 1.1),
            (59, 81, 4.0, 3.4, -8, 0.7),
            (45, 88, 3.6, 2.8, 8, 1.9),
        ]
        neck_spots = [
            (62, 69, 3.3, 2.8, 28, 0.4),
            (69, 59, 3.0, 2.5, -12, 1.2),
            (75, 49, 2.6, 2.2, 22, 0.8),
        ]

    # 1. Patas lejanas
    draw_leg(draw, far_hind[0][0], far_hind[0][1], far_hind[1][0], far_hind[1][1], open_top=False)
    draw_leg(draw, far_front[0][0], far_front[0][1], far_front[1][0], far_front[1][1], open_top=False)

    # 2. Colita fina con mechoncito
    tail_curve = catmull_rom([tail_pts[0], tail_pts[0], tail_pts[1], tail_pts[2], tail_pts[2]], steps_per_seg=8)
    draw_thick_curve(draw, tail_curve, width=8, fill=BLACK)
    draw.ellipse(
        [sc(tail_tip[0] - 2.3), sc(tail_tip[1] - 3.2), sc(tail_tip[0] + 2.3), sc(tail_tip[1] + 3.2)],
        fill=BLACK,
    )

    # 3. Torso
    draw_filled_shape(draw, torso_ctrl, fill=WHITE, outline=BLACK, width=STROKE, steps_per_seg=10)

    # 4. Patas cercanas
    draw_leg(draw, near_hind[0][0], near_hind[0][1], near_hind[1][0], near_hind[1][1], open_top=True)
    draw_leg(draw, near_front[0][0], near_front[0][1], near_front[1][0], near_front[1][1], open_top=True)

    # 5. Cuello largo
    neck_back_smooth = catmull_rom([neck_back[0], neck_back[0], neck_back[1], neck_back[2], neck_back[2]], steps_per_seg=10)
    neck_front_smooth = catmull_rom([neck_front[0], neck_front[0], neck_front[1], neck_front[2], neck_front[2]], steps_per_seg=10)
    neck_poly = neck_back_smooth + list(reversed(neck_front_smooth))
    draw.polygon([pt(x, y) for x, y in neck_poly], fill=WHITE)
    draw_thick_curve(draw, neck_back_smooth, width=STROKE)
    draw_thick_curve(draw, neck_front_smooth, width=STROKE)

    # 6. Manchitas poligonales/redondas en el cuerpo y el cuello
    for cx, cy, rx, ry, ang, ph in body_spots:
        draw_giraffe_spot(draw, cx, cy, rx, ry, angle_deg=ang, sides=5, phase=ph)
    for cx, cy, rx, ry, ang, ph in neck_spots:
        draw_giraffe_spot(draw, cx, cy, rx, ry, angle_deg=ang, sides=5, phase=ph)

    # 7. Cabeza, osiconos, orejitas, ojo y boca
    if not frame_b:
        draw_ear(draw, (69, 32), (61, 25), bulge=2.6, inner_line=False)
        draw_ear(draw, (68, 35), (55, 34), bulge=3.0, inner_line=True)

        draw_ossicone(draw, (76.5, 30.5), (79.0, 20.5), ball_r=3.0)
        draw_ossicone(draw, (71.0, 31.5), (69.0, 21.0), ball_r=3.0)

        # Cabeza con hocico dulce mirando a la derecha
        head_ctrl = [
            (67, 36),
            (70, 30),
            (79, 30),
            (86, 34),
            (94, 37),
            (95, 42),
            (91, 47),
            (82, 47),
            (74, 44),
            (68, 41),
        ]
        draw_filled_shape(draw, head_ctrl, fill=WHITE, outline=BLACK, width=STROKE, steps_per_seg=10)

        # Ojo grande con brillo
        ex, ey, er = 78.5, 36.5, 3.7
        draw.ellipse([sc(ex - er), sc(ey - er), sc(ex + er), sc(ey + er)], fill=BLACK)
        draw.ellipse([sc(ex - 2.1), sc(ey - 2.2), sc(ex + 0.3), sc(ey + 0.2)], fill=WHITE)

        # Fosa nasal y sonrisa
        draw.ellipse([sc(89.2), sc(38.0), sc(92.0), sc(40.2)], fill=BLACK)
        smile_pts = catmull_rom(
            [(83.5, 41.5), (83.5, 41.5), (87.5, 43.3), (91.5, 42.0), (91.5, 42.0)],
            steps_per_seg=8,
        )
        draw_thick_curve(draw, smile_pts, width=STROKE - 4, fill=BLACK)
    else:
        # Orejitas bien separadas de la burbuja de dialogo (x <= 72)
        draw_ear(draw, (81, 30), (77, 23), bulge=2.5, inner_line=False)
        draw_ear(draw, (79, 34), (68, 37), bulge=2.9, inner_line=True)

        # Osiconos nitidos con bolita redonda
        draw_ossicone(draw, (87.5, 29.0), (90.0, 19.0), ball_r=3.0)
        draw_ossicone(draw, (82.0, 30.0), (80.0, 19.5), ball_r=3.0)

        # Cabeza estirada hacia la derecha con mandibula bien abierta masticando
        head_ctrl = [
            (78, 34),
            (81, 28),
            (90, 28),
            (98, 32),
            (104, 34),
            (104, 37.5),
            (94, 40.5),
            (102, 46.5),
            (100, 49.5),
            (90, 47.5),
            (83, 43.5),
            (79, 39),
        ]
        draw_filled_shape(draw, head_ctrl, fill=WHITE, outline=BLACK, width=STROKE, steps_per_seg=8)

        # Cavidad bucal abierta amplia en V para contraste claro arriba y abajo de la hoja
        mouth_poly = [
            (92.5, 39.5),
            (103.5, 37.2),
            (101.5, 46.8),
            (92.5, 44.0),
        ]
        draw.polygon([pt(x, y) for x, y in mouth_poly], fill=BLACK)

        # Hojita nitida mordida/masticada saliendo entre ambas mandibulas
        draw_leaf(draw, (96.5, 42.0), (111.5, 43.2), bulge=3.2, stroke=7, stem=True)

        # Ojo grande con brillo
        ex, ey, er = 89.0, 34.0, 3.7
        draw.ellipse([sc(ex - er), sc(ey - er), sc(ex + er), sc(ey + er)], fill=BLACK)
        draw.ellipse([sc(ex - 2.1), sc(ey - 2.2), sc(ex + 0.3), sc(ey + 0.2)], fill=WHITE)

        # Fosa nasal
        draw.ellipse([sc(99.5), sc(34.2), sc(102.0), sc(36.3)], fill=BLACK)


def draw_speech_bubble(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la burbuja '¡ÑAM ÑAM!' arriba a la izquierda/centro sin tapar cabeza ni arbol."""
    bx1, by1 = 3 * SCALE, 3 * SCALE
    bx2, by2 = 72 * SCALE, 27 * SCALE

    # Piquito apuntando suavemente hacia la cabeza sin tocar la oreja
    tail = [
        (54 * SCALE, 26 * SCALE),
        (65 * SCALE, 31 * SCALE),
        (62 * SCALE, 25 * SCALE),
    ]
    draw.polygon(tail, fill=WHITE, outline=BLACK)
    draw.line([tail[0], tail[1]], fill=BLACK, width=STROKE - 2)
    draw.line([tail[1], tail[2]], fill=BLACK, width=STROKE - 2)
    r_tip = (STROKE - 2) / 2.0
    draw.ellipse([tail[1][0] - r_tip, tail[1][1] - r_tip, tail[1][0] + r_tip, tail[1][1] + r_tip], fill=BLACK)

    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=8 * SCALE, fill=WHITE, outline=BLACK, width=STROKE - 1)
    draw.polygon([
        (55 * SCALE, 24 * SCALE),
        (63 * SCALE, 29 * SCALE),
        (62 * SCALE, 24 * SCALE),
    ], fill=WHITE)

    # Fuente limpia donde la virgulilla de la Ñ queda separada de la N
    font = get_font(int(10.5 * SCALE))
    text = "¡ÑAM ÑAM!"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (bx1 + bx2 - tw) // 2 - bbox[0]
    ty = (by1 + by2 - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=BLACK, font=font)


def finalize_1bit(img_high: Image.Image) -> Image.Image:
    """Reduce 4x a 168x128 aplicando umbral estricto a blanco/negro 1-bit puro."""
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: WHITE if p > 127 else BLACK)


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    out_dir = project_root / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    img_a = Image.new("L", (SW, SH), WHITE)
    draw_a = ImageDraw.Draw(img_a)
    draw_tree(draw_a, frame_b=False)
    draw_giraffe(draw_a, frame_b=False)
    path_a = out_dir / "jirafa_a.png"
    finalize_1bit(img_a).save(path_a)

    img_b = Image.new("L", (SW, SH), WHITE)
    draw_b = ImageDraw.Draw(img_b)
    draw_tree(draw_b, frame_b=True)
    draw_giraffe(draw_b, frame_b=True)
    draw_speech_bubble(draw_b)
    path_b = out_dir / "jirafa_b.png"
    finalize_1bit(img_b).save(path_b)

    for p in (path_a, path_b):
        im = Image.open(p)
        colors = set(im.get_flattened_data())
        assert im.size == (WIDTH, HEIGHT), f"Tamano invalido en {p}: {im.size}"
        assert colors <= {BLACK, WHITE}, f"Colores grises en {p}: {colors}"

    print(f"Generados: {path_a} y {path_b}")


if __name__ == "__main__":
    main()
