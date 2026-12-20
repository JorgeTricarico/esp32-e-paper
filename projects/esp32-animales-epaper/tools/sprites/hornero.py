"""Genera los sprites monocromáticos 1-bit del hornero (hornero_a.png y hornero_b.png).

Tamaño exacto: 168x128 px, blanco (255) y negro (0) puro, sin grises ni dithering.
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
STROKE = 12  # 3 px al reducir 4x

WHITE = 255
BLACK = 0


def sc(x: float, y: float) -> tuple[int, int]:
    """Escala coordenadas del lienzo 168x128 al lienzo supersampleado 4x."""
    return round(x * SCALE), round(y * SCALE)


def sc_box(x0: float, y0: float, x1: float, y1: float) -> list[int]:
    """Escala un bounding box [x0, y0, x1, y1] al lienzo 4x."""
    return [round(x0 * SCALE), round(y0 * SCALE), round(x1 * SCALE), round(y1 * SCALE)]


def get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Intenta cargar una fuente bold legible en Windows; fallback a default."""
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
        "C:/Windows/Fonts/seguisb.ttf",
        "C:/Windows/Fonts/verdanab.ttf",
        "C:/Windows/Fonts/comicbd.ttf",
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
    """Interpola una curva suave Catmull-Rom a través de los puntos de control."""
    if len(points) < 3:
        return points

    if closed:
        pts = [points[-1]] + list(points) + [points[0], points[1]]
    else:
        if len(points) < 4:
            return points
        pts = list(points)

    out: list[tuple[float, float]] = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for step in range(steps_per_seg):
            t = step / steps_per_seg
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    if not closed:
        out.append(pts[-2])
    return out


def draw_thick_polyline(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    width: int = STROKE,
    fill: int = BLACK,
    closed: bool = False,
) -> None:
    """Dibuja una polilínea suave con remates y uniones redondeadas."""
    if not pts:
        return
    spts = [sc(x, y) for x, y in pts]
    if closed:
        spts = spts + [spts[0]]
    draw.line(spts, fill=fill, width=width, joint="curve")
    r = width / 2.0
    for sx, sy in spts:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def draw_filled_shape(
    draw: ImageDraw.ImageDraw,
    ctrl_pts: list[tuple[float, float]],
    width: int = STROKE,
    fill: int = WHITE,
    outline: int = BLACK,
    steps_per_seg: int = 14,
) -> list[tuple[float, float]]:
    """Dibuja una forma cerrada suave Catmull-Rom rellena y con contorno."""
    pts = catmull_rom(ctrl_pts, steps_per_seg=steps_per_seg, closed=True)
    draw.polygon([sc(x, y) for x, y in pts], fill=fill)
    if outline is not None and width > 0:
        draw_thick_polyline(draw, pts, width=width, fill=outline, closed=True)
    return pts


def draw_rotated_ellipse(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float,
    fill: int = BLACK,
    outline: int | None = None,
    width: int = STROKE,
    steps: int = 36,
) -> None:
    """Dibuja una elipse rotada suave (útil para cabezas de notas musicales)."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts: list[tuple[float, float]] = []
    for i in range(steps):
        t = 2.0 * math.pi * i / steps
        lx = rx * math.cos(t)
        ly = ry * math.sin(t)
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    draw.polygon([sc(x, y) for x, y in pts], fill=fill)
    if outline is not None and width > 0:
        draw_thick_polyline(draw, pts, width=width, fill=outline, closed=True)


def draw_leaf(
    draw: ImageDraw.ImageDraw,
    base_x: float,
    base_y: float,
    tip_x: float,
    tip_y: float,
    bulge: float = 4.2,
) -> None:
    """Dibuja una hojita orgánica con nervadura central."""
    dx = tip_x - base_x
    dy = tip_y - base_y
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length, dx / length
    mx, my = (base_x + tip_x) * 0.5, (base_y + tip_y) * 0.5

    ctrl = [
        (base_x, base_y),
        (mx + nx * bulge, my + ny * bulge),
        (tip_x, tip_y),
        (mx - nx * bulge, my - ny * bulge),
    ]
    draw_filled_shape(draw, ctrl, width=STROKE - 2, fill=WHITE, outline=BLACK, steps_per_seg=10)
    draw_thick_polyline(
        draw,
        [(base_x + dx * 0.16, base_y + dy * 0.16), (base_x + dx * 0.68, base_y + dy * 0.68)],
        width=7,
        fill=BLACK,
    )


def draw_branch(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja una rama natural orgánica con bifurcaciones y hojitas."""
    # Hojitas brotando hacia arriba-izquierda y hacia la punta derecha
    draw_leaf(draw, 14, 100, 5, 84, bulge=4.2)
    draw_leaf(draw, 12, 106, 3, 106, bulge=3.6)
    draw_leaf(draw, 148, 97, 161, 88, bulge=4.0)
    draw_leaf(draw, 149, 100, 162, 106, bulge=3.8)

    # Tronco / rama principal orgánica: más gruesa a la izquierda y afinándose hacia la punta derecha
    branch_ctrl = [
        (8, 105),
        (16, 102),
        (36, 100),
        (68, 100),
        (98, 101),
        (128, 99),
        (152, 97),
        (154, 99),
        (151, 101),
        (128, 105),
        (96, 108),
        (62, 110),
        (30, 112),
        (14, 114),
        (7, 112),
    ]
    draw_filled_shape(draw, branch_ctrl, width=STROKE, fill=WHITE, outline=BLACK, steps_per_seg=10)

    # Texturas suaves de corteza
    draw_thick_polyline(draw, [(84, 105), (96, 105)], width=7, fill=BLACK)
    draw_thick_polyline(draw, [(131, 102), (140, 101)], width=7, fill=BLACK)


def draw_hornero_nest(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la icónica casita de barro (horno) en domo con entrada en medialuna/arco."""
    # Domo de barro redondeado asentado sobre la rama izquierda/centro
    dome_ctrl = [
        (19, 101),
        (16, 86),
        (19, 66),
        (30, 50),
        (47, 45),
        (64, 50),
        (74, 66),
        (77, 86),
        (73, 101),
        (46, 102),
    ]
    draw_filled_shape(draw, dome_ctrl, width=STROKE, fill=WHITE, outline=BLACK, steps_per_seg=14)

    # Dos trazos curvos orgánicos siguiendo la curvatura del barro
    draw_thick_polyline(
        draw,
        catmull_rom([(32, 54), (34, 53), (41, 50), (47, 50)], steps_per_seg=8),
        width=7,
        fill=BLACK,
    )
    draw_thick_polyline(
        draw,
        catmull_rom([(24, 72), (25, 70), (29, 64), (34, 61)], steps_per_seg=8),
        width=7,
        fill=BLACK,
    )

    # Reborde curvo del tabique interno que define la entrada en medialuna
    lip_pts = catmull_rom([(46, 97), (48, 86), (46, 72), (52, 60), (60, 57)], steps_per_seg=10)
    draw_thick_polyline(draw, lip_pts, width=8, fill=BLACK)

    # Entrada oscura semicircular en forma de medialuna / arco orientada hacia el hornero
    door_ctrl = [
        (51, 97),
        (54, 86),
        (53, 73),
        (58, 63),
        (64, 66),
        (68, 78),
        (66, 92),
        (59, 98),
    ]
    door_pts = catmull_rom(door_ctrl, steps_per_seg=12, closed=True)
    draw.polygon([sc(x, y) for x, y in door_pts], fill=BLACK)


def draw_wing_folded(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja el ala plegada sobre el lomo/costado del hornero (Frame A)."""
    wing_ctrl = [
        (114, 65),
        (124, 62),
        (134, 67),
        (138, 75),
        (130, 79),
        (118, 76),
        (113, 71),
    ]
    draw_filled_shape(draw, wing_ctrl, width=STROKE - 1, fill=WHITE, outline=BLACK, steps_per_seg=10)
    draw_thick_polyline(
        draw,
        catmull_rom([(119, 69), (121, 69), (128, 71), (132, 73)], steps_per_seg=8),
        width=7,
        fill=BLACK,
    )
    draw_thick_polyline(
        draw,
        catmull_rom([(119, 73), (121, 73), (125, 74), (129, 75)], steps_per_seg=7),
        width=7,
        fill=BLACK,
    )


def draw_far_wing_open(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la segunda ala levantada detrás del lomo al cantar (Frame B)."""
    wing_ctrl = [
        (121, 56),
        (128, 45),
        (138, 42),
        (142, 47),
        (137, 55),
        (127, 60),
    ]
    draw_filled_shape(draw, wing_ctrl, width=STROKE - 1, fill=WHITE, outline=BLACK, steps_per_seg=10)
    draw_thick_polyline(
        draw,
        catmull_rom([(127, 53), (129, 51), (135, 48), (137, 46)], steps_per_seg=6),
        width=7,
        fill=BLACK,
    )
    # Rayita sutil de vibración alegre arriba del ala
    draw_thick_polyline(
        draw,
        catmull_rom([(126, 39), (128, 38), (134, 37), (137, 37)], steps_per_seg=6),
        width=7,
        fill=BLACK,
    )


def draw_near_wing_open(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja el ala cercana desplegada un poquito hacia arriba/atrás al cantar (Frame B)."""
    wing_ctrl = [
        (116, 62),
        (128, 54),
        (143, 52),
        (149, 57),
        (144, 65),
        (131, 69),
        (118, 68),
    ]
    draw_filled_shape(draw, wing_ctrl, width=STROKE - 1, fill=WHITE, outline=BLACK, steps_per_seg=10)
    # Líneas de plumas abiertas en abanico
    draw_thick_polyline(
        draw,
        catmull_rom([(123, 61), (125, 60), (136, 58), (143, 57)], steps_per_seg=8),
        width=7,
        fill=BLACK,
    )
    draw_thick_polyline(
        draw,
        catmull_rom([(123, 65), (125, 64), (134, 63), (140, 62)], steps_per_seg=8),
        width=7,
        fill=BLACK,
    )
    # Pequeño arco de movimiento bajo/junto a la punta del ala
    draw_thick_polyline(
        draw,
        catmull_rom([(148, 48), (149, 49), (153, 53), (154, 56)], steps_per_seg=6),
        width=7,
        fill=BLACK,
    )


def draw_legs(draw: ImageDraw.ImageDraw, body_lift: float = 0.0) -> None:
    """Dibuja las patitas finas de hornero posadas sobre la rama con deditos visibles."""
    leg_w = 8   # ~2 px: patitas finas nítidas
    toe_w = 7   # deditos finos agarrando la rama

    legs = [
        (112, 83 + body_lift, 115, 91 + body_lift * 0.4, 112, 99),
        (122, 82 + body_lift, 125, 91 + body_lift * 0.4, 122, 99),
    ]
    for hx, hy, kx, ky, fx, fy in legs:
        draw_thick_polyline(draw, [(hx, hy), (kx, ky), (fx, fy)], width=leg_w, fill=BLACK)
        # Dedito delantero delicado apoyado sobre el borde superior de la rama
        draw_thick_polyline(draw, [(fx, fy), (fx - 4.5, fy - 0.5)], width=toe_w, fill=BLACK)


def draw_beak(draw: ImageDraw.ImageDraw, is_singing: bool, head_dy: float) -> None:
    """Dibuja el pico fino y levemente curvo (cerrado en Frame A, abierto cantando en Frame B)."""
    beak_w = 8  # ~2 px para silueta fina y punta delicada

    if not is_singing:
        # Frame A: pico fino levemente curvo hacia abajo, apuntando hacia la casita
        beak_ctrl = [
            (99, 49.5 + head_dy),
            (91, 50.5 + head_dy),
            (82.5, 55.2 + head_dy),
            (91, 54.0 + head_dy),
            (99, 55.0 + head_dy),
        ]
        pts = catmull_rom(beak_ctrl, steps_per_seg=10, closed=True)
        draw.polygon([sc(x, y) for x, y in pts], fill=WHITE)
        draw_thick_polyline(
            draw,
            catmull_rom([
                (99, 49.5 + head_dy),
                (95, 49.6 + head_dy),
                (89, 51.2 + head_dy),
                (82.5, 55.2 + head_dy),
                (90, 54.2 + head_dy),
                (99, 55.0 + head_dy),
            ]),
            width=beak_w,
            fill=BLACK,
        )
    else:
        # Frame B: pico fino bien abierto cantando alegre hacia arriba-izquierda
        mouth_interior = [
            sc(99, 47.5 + head_dy),
            sc(84, 44.5 + head_dy),
            sc(89, 51.5 + head_dy),
            sc(85, 56.5 + head_dy),
            sc(99, 55.5 + head_dy),
        ]
        draw.polygon(mouth_interior, fill=BLACK)

        # Mandíbula superior
        upper_pts = catmull_rom(
            [
                (99, 47.0 + head_dy),
                (92, 44.8 + head_dy),
                (83.5, 44.2 + head_dy),
                (91, 47.6 + head_dy),
                (99, 49.5 + head_dy),
            ],
            steps_per_seg=8,
            closed=True,
        )
        draw.polygon([sc(x, y) for x, y in upper_pts], fill=WHITE)
        draw_thick_polyline(
            draw,
            [(99, 47.0 + head_dy), (91, 44.8 + head_dy), (83.5, 44.2 + head_dy), (91, 47.6 + head_dy), (99, 49.5 + head_dy)],
            width=beak_w,
            fill=BLACK,
        )

        # Mandíbula inferior
        lower_pts = catmull_rom(
            [
                (99, 52.5 + head_dy),
                (92, 54.4 + head_dy),
                (85, 57.0 + head_dy),
                (92, 57.5 + head_dy),
                (99, 56.0 + head_dy),
            ],
            steps_per_seg=8,
            closed=True,
        )
        draw.polygon([sc(x, y) for x, y in lower_pts], fill=WHITE)
        draw_thick_polyline(
            draw,
            [(99, 52.5 + head_dy), (92, 54.4 + head_dy), (85, 57.0 + head_dy), (92, 57.5 + head_dy), (99, 56.0 + head_dy)],
            width=beak_w,
            fill=BLACK,
        )


def draw_hornero(draw: ImageDraw.ImageDraw, is_singing: bool = False) -> None:
    """Dibuja al hornero simpático parado sobre la rama mirando hacia su casita."""
    body_lift = -2.0 if is_singing else 0.0
    head_dy = -3.0 if is_singing else 0.0

    # 1. Segunda ala detrás del lomo (visible al cantar con alas un poquito abiertas)
    if is_singing:
        draw_far_wing_open(draw)

    # 2. Colita detrás del cuerpo (separada limpiamente del ala abierta)
    if not is_singing:
        tail_ctrl = [
            (132, 77),
            (145, 79),
            (156, 80),
            (155, 85),
            (142, 85),
            (129, 83),
        ]
    else:
        tail_ctrl = [
            (131, 74),
            (144, 73),
            (155, 73),
            (155, 78),
            (142, 79),
            (130, 80),
        ]
    draw_filled_shape(draw, tail_ctrl, width=STROKE, fill=WHITE, outline=BLACK, steps_per_seg=10)
    if not is_singing:
        draw_thick_polyline(draw, [(139, 82), (150, 82.5)], width=7, fill=BLACK)
    else:
        draw_thick_polyline(draw, [(139, 76), (150, 75.5)], width=7, fill=BLACK)

    # 3. Patitas finas posadas sobre la rama
    draw_legs(draw, body_lift=body_lift)

    # 4. Silueta unificada de cabeza + pecho + panza + lomo
    body_ctrl = [
        (98, 50 + head_dy),     # frente / inicio del pico
        (100, 42 + head_dy),    # frente alta
        (109, 38 + head_dy),    # coronilla
        (119, 41 + head_dy),    # nuca superior
        (124, 50 + head_dy),    # nuca
        (129, 59 + body_lift),  # espalda alta
        (137, 69 + body_lift),  # rabadilla
        (137, 79 + body_lift),  # base inferior de cola
        (125, 85 + body_lift),  # panza trasera
        (109, 85 + body_lift),  # panza delantera
        (98, 77 + body_lift),   # pecho bajo
        (96, 65 + body_lift),   # pecho alto
        (98, 55 + head_dy),     # garganta
    ]
    draw_filled_shape(draw, body_ctrl, width=STROKE, fill=WHITE, outline=BLACK, steps_per_seg=12)

    # 5. Pico (cerrado en Frame A, abierto cantando en Frame B)
    draw_beak(draw, is_singing=is_singing, head_dy=head_dy)

    # 6. Ojo expresivo con brillo + mejillita tierna
    eye_cx, eye_cy, eye_r = 106.5, 48.5 + head_dy, 3.9
    draw.ellipse(sc_box(eye_cx - eye_r, eye_cy - eye_r, eye_cx + eye_r, eye_cy + eye_r), fill=BLACK)
    draw.ellipse(sc_box(eye_cx - 2.0, eye_cy - 2.2, eye_cx + 0.3, eye_cy + 0.1), fill=WHITE)
    # Dos rayitas sutiles de mejilla alegre (estilo libro infantil)
    draw_thick_polyline(draw, [(112.5, 52.5 + head_dy), (114.5, 50.5 + head_dy)], width=7, fill=BLACK)
    draw_thick_polyline(draw, [(116.0, 53.3 + head_dy), (118.0, 51.3 + head_dy)], width=7, fill=BLACK)

    # 7. Ala cercana (plegada en Frame A, ligeramente abierta en Frame B)
    if not is_singing:
        draw_wing_folded(draw)
    else:
        draw_near_wing_open(draw)


def draw_musical_notes(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja dos notas musicales nítidas en el cielo sobre la casita (Frame B)."""
    stem_w = 8   # ~2 px
    beam_w = 10  # ~2.5 px

    # Corchea simple
    nx, ny = 64.0, 29.0
    draw_rotated_ellipse(draw, nx, ny, rx=3.1, ry=2.2, angle_deg=-22, fill=BLACK, outline=None)
    sx = nx + 2.3
    draw_thick_polyline(draw, [(sx, ny - 0.5), (sx, ny - 11.5)], width=stem_w, fill=BLACK)
    flag_pts = catmull_rom([(sx, ny - 11.5), (sx + 1, ny - 11), (sx + 4.5, ny - 8.5), (sx + 5.5, ny - 4.5)], steps_per_seg=8)
    draw_thick_polyline(draw, flag_pts, width=stem_w, fill=BLACK)

    # Par de corcheas ligadas
    n1x, n1y = 32.0, 23.0
    n2x, n2y = 43.5, 20.5
    draw_rotated_ellipse(draw, n1x, n1y, rx=3.0, ry=2.1, angle_deg=-22, fill=BLACK, outline=None)
    draw_rotated_ellipse(draw, n2x, n2y, rx=3.0, ry=2.1, angle_deg=-22, fill=BLACK, outline=None)
    s1x = n1x + 2.2
    s2x = n2x + 2.2
    top1_y = n1y - 11.5
    top2_y = n2y - 11.5
    draw_thick_polyline(draw, [(s1x, n1y - 0.4), (s1x, top1_y)], width=stem_w, fill=BLACK)
    draw_thick_polyline(draw, [(s2x, n2y - 0.4), (s2x, top2_y)], width=stem_w, fill=BLACK)
    draw_thick_polyline(draw, [(s1x, top1_y), (s2x, top2_y)], width=beam_w, fill=BLACK)


def draw_speech_bubble(draw: ImageDraw.ImageDraw, text: str = "¡KI-KI-KI!") -> None:
    """Dibuja la burbuja de canto '¡KI-KI-KI!' arriba a la derecha (Frame B)."""
    bx1, by1 = 78 * SCALE, 3 * SCALE
    bx2, by2 = 164 * SCALE, 28 * SCALE

    # Colita limpia apuntando hacia el pico/cabeza sin tocarlos
    tail = [
        (100 * SCALE, 27 * SCALE),
        (95 * SCALE, 34 * SCALE),
        (110 * SCALE, 27 * SCALE),
    ]
    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=9 * SCALE, fill=WHITE, outline=BLACK, width=STROKE - 1)
    draw.polygon([
        (101 * SCALE, 25 * SCALE),
        (96 * SCALE, 32 * SCALE),
        (109 * SCALE, 25 * SCALE),
    ], fill=WHITE)
    draw.line([tail[0], tail[1]], fill=BLACK, width=STROKE - 2)
    draw.line([tail[1], tail[2]], fill=BLACK, width=STROKE - 2)
    r_tip = (STROKE - 2) / 2.0
    draw.ellipse([tail[1][0] - r_tip, tail[1][1] - r_tip, tail[1][0] + r_tip, tail[1][1] + r_tip], fill=BLACK)

    font = get_font(11 * SCALE)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (bx1 + bx2 - tw) // 2 - bbox[0]
    ty = (by1 + by2 - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=BLACK, font=font)


def finalize_1bit(img_high: Image.Image) -> Image.Image:
    """Reduce de 4x a 168x128 y aplica umbral estricto para blanco/negro puro."""
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: WHITE if p > 127 else BLACK)


def render_frame_a() -> Image.Image:
    """Renderiza el Frame A: casita de barro y hornero mirando hacia ella."""
    img = Image.new("L", (SW, SH), WHITE)
    draw = ImageDraw.Draw(img)
    draw_branch(draw)
    draw_hornero_nest(draw)
    draw_hornero(draw, is_singing=False)
    return finalize_1bit(img)


def render_frame_b() -> Image.Image:
    """Renderiza el Frame B: hornero cantando alegre con alas abiertas, notas y burbuja."""
    img = Image.new("L", (SW, SH), WHITE)
    draw = ImageDraw.Draw(img)
    draw_branch(draw)
    draw_hornero_nest(draw)
    draw_hornero(draw, is_singing=True)
    draw_musical_notes(draw)
    draw_speech_bubble(draw, "¡KI-KI-KI!")
    return finalize_1bit(img)


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    out_dir = project_root / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    path_a = out_dir / "hornero_a.png"
    path_b = out_dir / "hornero_b.png"

    render_frame_a().save(path_a)
    render_frame_b().save(path_b)
    print(f"Generados: {path_a} y {path_b}")


if __name__ == "__main__":
    main()
