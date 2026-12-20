import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Configuracion de lienzo final 1-bit (168x128 px)
WIDTH = 168
HEIGHT = 128
SCALE = 4  # Supersampling 4x para curvas suaves y trazos limpios
SW = WIDTH * SCALE
SH = HEIGHT * SCALE
STROKE = 12  # 3 px al reducir 4x

BLACK = 0
WHITE = 255


def sc(val: float) -> int:
    """Escala una coordenada o radio del lienzo 168x128 al lienzo 4x."""
    return int(round(val * SCALE))


def pt(x: float, y: float) -> tuple[int, int]:
    """Convierte un punto (x, y) del lienzo 168x128 a coordenadas 4x."""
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
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


def catmull_rom(
    points: list[tuple[float, float]],
    steps_per_seg: int = 16,
) -> list[tuple[float, float]]:
    """Interpola una curva suave Catmull-Rom a traves de los puntos de control."""
    if len(points) < 4:
        return points
    out: list[tuple[float, float]] = []
    for i in range(1, len(points) - 2):
        p0, p1, p2, p3 = points[i - 1], points[i], points[i + 1], points[i + 2]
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
    out.append(points[-2])
    return out


def draw_thick_curve(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[float, float]],
    width: int = STROKE,
    fill: int = BLACK,
) -> None:
    """Dibuja una curva suave con remates redondeados en escala 4x."""
    spts = [pt(x, y) for x, y in points]
    draw.line(spts, fill=fill, width=width, joint="curve")
    r = width / 2.0
    for sx, sy in (spts[0], spts[-1]):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def draw_quad_bezier(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    width: int = STROKE,
    fill: int = BLACK,
    steps: int = 24,
) -> None:
    """Dibuja una curva Bezier cuadratica con grosor uniforme."""
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    draw_thick_curve(draw, pts, width=width, fill=fill)


def draw_filled_outlined(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[float, float]],
    fill: int = WHITE,
    outline: int = BLACK,
    width: int = STROKE,
) -> None:
    """Rellena un poligono y traza su contorno cerrado con uniones suaves."""
    spts = [pt(x, y) for x, y in points]
    draw.polygon(spts, fill=fill)
    closed = spts + [spts[0]]
    draw.line(closed, fill=outline, width=width, joint="curve")
    r = width / 2.0
    for sx, sy in spts:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=outline)


def draw_leaf(
    draw: ImageDraw.ImageDraw,
    base: tuple[float, float],
    tip: tuple[float, float],
    bulge: float = 6.5,
) -> None:
    """Dibuja una hojita botanica limpia con nervadura central."""
    bx, by = base
    tx, ty = tip
    dx = tx - bx
    dy = ty - by
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux

    mid1_x = bx + dx * 0.42 + nx * bulge
    mid1_y = by + dy * 0.42 + ny * bulge
    mid2_x = bx + dx * 0.48 - nx * bulge
    mid2_y = by + dy * 0.48 - ny * bulge

    outline_pts = catmull_rom([
        (bx - ux * 2, by - uy * 2),
        base,
        (mid1_x, mid1_y),
        tip,
        (mid2_x, mid2_y),
        base,
        (mid1_x, mid1_y),
    ], steps_per_seg=12)
    draw_filled_outlined(draw, outline_pts, fill=WHITE, outline=BLACK, width=STROKE - 1)

    vein_end = (bx + dx * 0.72, by + dy * 0.72)
    draw_thick_curve(draw, [(bx + ux * 2, by + uy * 2), vein_end], width=7, fill=BLACK)


def draw_flower(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja una flor grande con 6 petalos, tallo curvo y hojitas a la derecha."""
    fx, fy = 140.0, 66.0

    # 1. Tallo curvo con contorno limpio y relleno blanco
    stem_pts = catmull_rom([
        (140.0, 74.0),
        (141.0, 82.0),
        (138.0, 100.0),
        (141.0, 116.0),
        (145.0, 129.0),
        (147.0, 134.0),
    ], steps_per_seg=14)
    draw_thick_curve(draw, stem_pts, width=28, fill=BLACK)
    draw_thick_curve(draw, stem_pts, width=8, fill=WHITE)

    # 2. Dos hojitas en el tallo
    draw_leaf(draw, base=(137.5, 105.0), tip=(114.0, 95.0), bulge=6.0)
    draw_leaf(draw, base=(141.5, 113.0), tip=(163.0, 102.0), bulge=5.8)

    # 3. Seis petalos grandes dispuestos alrededor del centro
    # Angulos en grados (pantalla: +x derecha, +y abajo).
    # 214° y 146° abren una entrada clara a la izquierda (180°) frente al pico.
    petal_angles = [270, 330, 30, 90, 146, 214]
    petal_len = 23.5
    petal_half_w = 9.2

    for deg in petal_angles:
        rad = math.radians(deg)
        ux, uy = math.cos(rad), math.sin(rad)
        nx, ny = -uy, ux

        p_base = (fx + ux * 4.5, fy + uy * 4.5)
        p_left_mid = (fx + ux * 14.5 + nx * petal_half_w, fy + uy * 14.5 + ny * petal_half_w)
        p_left_tip = (fx + ux * (petal_len - 2.0) + nx * (petal_half_w * 0.65),
                      fy + uy * (petal_len - 2.0) + ny * (petal_half_w * 0.65))
        p_tip = (fx + ux * petal_len, fy + uy * petal_len)
        p_right_tip = (fx + ux * (petal_len - 2.0) - nx * (petal_half_w * 0.65),
                       fy + uy * (petal_len - 2.0) - ny * (petal_half_w * 0.65))
        p_right_mid = (fx + ux * 14.5 - nx * petal_half_w, fy + uy * 14.5 - ny * petal_half_w)

        ctrl = [
            p_right_mid,
            p_base,
            p_left_mid,
            p_left_tip,
            p_tip,
            p_right_tip,
            p_right_mid,
            p_base,
            p_left_mid,
        ]
        petal_pts = catmull_rom(ctrl, steps_per_seg=10)
        draw_filled_outlined(draw, petal_pts, fill=WHITE, outline=BLACK, width=STROKE - 1)

        # Nervadura delicada dentro de cada petalo
        v0 = (fx + ux * 10.0, fy + uy * 10.0)
        v1 = (fx + ux * 17.0, fy + uy * 17.0)
        draw_thick_curve(draw, [v0, v1], width=6, fill=BLACK)

    # 4. Centro de la flor con textura de estambres
    cr = 8.4
    draw.ellipse(
        [sc(fx - cr), sc(fy - cr), sc(fx + cr), sc(fy + cr)],
        fill=WHITE, outline=BLACK, width=STROKE,
    )
    # Corazoncito negro y puntitos de polen alrededor
    draw.ellipse(
        [sc(fx - 2.7), sc(fy - 2.7), sc(fx + 2.7), sc(fy + 2.7)],
        fill=BLACK,
    )
    for i in range(6):
        ang = math.radians(i * 60 + 15)
        px = fx + 5.2 * math.cos(ang)
        py = fy + 5.2 * math.sin(ang)
        draw.ellipse([sc(px - 1.2), sc(py - 1.2), sc(px + 1.2), sc(py + 1.2)], fill=BLACK)


def draw_tail_feather(
    draw: ImageDraw.ImageDraw,
    base: tuple[float, float],
    tip: tuple[float, float],
    half_w: float = 4.3,
) -> None:
    """Dibuja una pluma individual de la cola abierta."""
    bx, by = base
    tx, ty = tip
    dx = tx - bx
    dy = ty - by
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux

    ctrl = [
        (bx - nx * 2.0, by - ny * 2.0),
        base,
        (bx + dx * 0.55 + nx * half_w, by + dy * 0.55 + ny * half_w),
        (bx + dx * 0.88 + nx * (half_w * 0.72), by + dy * 0.88 + ny * (half_w * 0.72)),
        tip,
        (bx + dx * 0.88 - nx * (half_w * 0.72), by + dy * 0.88 - ny * (half_w * 0.72)),
        (bx + dx * 0.55 - nx * half_w, by + dy * 0.55 - ny * half_w),
        base,
        (bx + nx * 2.0, by + ny * 2.0),
    ]
    pts = catmull_rom(ctrl, steps_per_seg=10)
    draw_filled_outlined(draw, pts, fill=WHITE, outline=BLACK, width=STROKE - 1)

    # Raquis sutil de la pluma
    draw_thick_curve(
        draw,
        [(bx + dx * 0.25, by + dy * 0.25), (bx + dx * 0.78, by + dy * 0.78)],
        width=6,
        fill=BLACK,
    )


def draw_wing_up_far(draw: ImageDraw.ImageDraw, dy: float = 0.0) -> None:
    """Ala trasera extendida hacia arriba (Frame A)."""
    ctrl = [
        (48.0, 56.0 + dy),
        (54.0, 52.0 + dy),
        (52.0, 34.0 + dy),
        (46.0, 18.0 + dy),
        (37.0, 10.0 + dy),
        (33.0, 14.0 + dy),
        (36.0, 30.0 + dy),
        (42.0, 46.0 + dy),
        (47.0, 56.0 + dy),
        (54.0, 52.0 + dy),
    ]
    pts = catmull_rom(ctrl, steps_per_seg=12)
    draw_filled_outlined(draw, pts, fill=WHITE, outline=BLACK, width=STROKE)
    draw_thick_curve(
        draw,
        [(38.0, 18.0 + dy), (42.0, 30.0 + dy), (45.0, 42.0 + dy)],
        width=7,
        fill=BLACK,
    )


def draw_wing_up_near(draw: ImageDraw.ImageDraw, dy: float = 0.0) -> None:
    """Ala delantera extendida hacia arriba-izquierda (Frame A)."""
    ctrl = [
        (42.0, 68.0 + dy),
        (47.0, 63.0 + dy),
        (41.0, 44.0 + dy),
        (27.0, 29.0 + dy),
        (14.0, 24.0 + dy),
        (12.0, 30.0 + dy),
        (19.0, 44.0 + dy),
        (30.0, 58.0 + dy),
        (41.0, 67.0 + dy),
        (47.0, 63.0 + dy),
    ]
    pts = catmull_rom(ctrl, steps_per_seg=12)
    draw_filled_outlined(draw, pts, fill=WHITE, outline=BLACK, width=STROKE)
    # Lineas de plumitas primarias
    draw_quad_bezier(
        draw,
        (19.0, 31.0 + dy),
        (28.0, 41.0 + dy),
        (37.0, 53.0 + dy),
        width=7,
        fill=BLACK,
    )
    draw_quad_bezier(
        draw,
        (19.0, 40.0 + dy),
        (26.0, 48.0 + dy),
        (34.0, 57.0 + dy),
        width=7,
        fill=BLACK,
    )


def draw_wing_down_far(draw: ImageDraw.ImageDraw, dy: float = 0.0) -> None:
    """Ala trasera en posicion baja hacia adelante-abajo (Frame B)."""
    ctrl = [
        (50.0, 67.0 + dy),
        (55.0, 63.0 + dy),
        (68.0, 72.0 + dy),
        (76.0, 86.0 + dy),
        (74.0, 94.0 + dy),
        (66.0, 93.0 + dy),
        (57.0, 84.0 + dy),
        (50.0, 73.0 + dy),
        (50.0, 67.0 + dy),
        (55.0, 63.0 + dy),
    ]
    pts = catmull_rom(ctrl, steps_per_seg=12)
    draw_filled_outlined(draw, pts, fill=WHITE, outline=BLACK, width=STROKE)
    draw_thick_curve(
        draw,
        [(59.0, 74.0 + dy), (65.0, 81.0 + dy), (70.0, 88.0 + dy)],
        width=7,
        fill=BLACK,
    )


def draw_wing_down_near(draw: ImageDraw.ImageDraw, dy: float = 0.0) -> None:
    """Ala delantera en posicion baja hacia abajo (Frame B)."""
    ctrl = [
        (41.0, 67.0 + dy),
        (48.0, 64.0 + dy),
        (49.0, 81.0 + dy),
        (44.0, 96.0 + dy),
        (36.0, 104.0 + dy),
        (31.0, 99.0 + dy),
        (32.0, 84.0 + dy),
        (36.0, 72.0 + dy),
        (41.0, 67.0 + dy),
        (48.0, 64.0 + dy),
    ]
    pts = catmull_rom(ctrl, steps_per_seg=12)
    draw_filled_outlined(draw, pts, fill=WHITE, outline=BLACK, width=STROKE)
    draw_quad_bezier(
        draw,
        (42.0, 75.0 + dy),
        (41.0, 85.0 + dy),
        (37.0, 96.0 + dy),
        width=7,
        fill=BLACK,
    )
    draw_quad_bezier(
        draw,
        (37.0, 78.0 + dy),
        (36.0, 87.0 + dy),
        (34.0, 94.0 + dy),
        width=7,
        fill=BLACK,
    )


def draw_motion_lines(draw: ImageDraw.ImageDraw, dy: float = 0.0) -> None:
    """Dibuja lineas de movimiento rapido alrededor de las alas en Frame B."""
    # Trazos curvos arriba del hombro mostrando el descenso rapido
    draw_quad_bezier(draw, (22.0, 50.0 + dy), (27.0, 38.0 + dy), (36.0, 30.0 + dy), width=8, fill=BLACK)
    draw_quad_bezier(draw, (16.0, 46.0 + dy), (22.0, 32.0 + dy), (32.0, 23.0 + dy), width=8, fill=BLACK)

    # Trazos de vibracion por debajo del ala delantera baja
    draw_quad_bezier(draw, (32.0, 109.0 + dy), (39.0, 110.0 + dy), (46.0, 106.0 + dy), width=8, fill=BLACK)

    # Trazos de vibracion junto al ala trasera baja
    draw_quad_bezier(draw, (64.0, 62.0 + dy), (71.0, 64.0 + dy), (76.0, 69.0 + dy), width=7, fill=BLACK)
    draw_quad_bezier(draw, (77.0, 73.0 + dy), (82.0, 82.0 + dy), (81.0, 92.0 + dy), width=8, fill=BLACK)
    draw_quad_bezier(draw, (83.0, 76.0 + dy), (87.0, 84.0 + dy), (86.0, 92.0 + dy), width=7, fill=BLACK)


def draw_musical_note(draw: ImageDraw.ImageDraw, x: float, y: float, size: float = 1.0) -> None:
    """Dibuja una notita musical '♪' nitida con geometria vectorial 4x."""
    # Cabeza ovalada inclinada de la nota
    rx = 3.2 * size
    ry = 2.3 * size
    rad = math.radians(-24)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    head_pts: list[tuple[int, int]] = []
    for i in range(24):
        t = 2.0 * math.pi * i / 24
        lx = rx * math.cos(t)
        ly = ry * math.sin(t)
        px = x + lx * cos_a - ly * sin_a
        py = y + lx * sin_a + ly * cos_a
        head_pts.append(pt(px, py))
    draw.polygon(head_pts, fill=BLACK)

    # Plica vertical y corchete curvo
    stem_x = x + 2.3 * size
    stem_top = y - 10.5 * size
    draw_thick_curve(draw, [(stem_x, y - 0.5 * size), (stem_x, stem_top)], width=max(7, sc(1.9 * size)), fill=BLACK)
    draw_quad_bezier(
        draw,
        (stem_x, stem_top),
        (stem_x + 4.8 * size, stem_top + 2.2 * size),
        (stem_x + 3.6 * size, stem_top + 6.2 * size),
        width=max(7, sc(1.9 * size)),
        fill=BLACK,
    )


def draw_speech_bubble(draw: ImageDraw.ImageDraw, text: str = "¡ZUM!") -> None:
    """Dibuja la burbuja de onomatopeya arriba a la derecha (Frame B)."""
    bx0, by0, bx1, by1 = 112.0, 4.0, 164.0, 29.0

    draw.rounded_rectangle(
        [sc(bx0), sc(by0), sc(bx1), sc(by1)],
        radius=9 * SCALE,
        fill=WHITE,
        outline=BLACK,
        width=STROKE - 1,
    )

    # Colita conectada firmemente al borde inferior de la burbuja
    draw_thick_curve(draw, [(121.0, 28.0), (112.5, 37.5), (130.5, 28.0)], width=STROKE - 1, fill=BLACK)
    # Relleno blanco interno para abrir la union sin cortar las lineas negras de la colita
    draw.polygon([pt(122.0, 26.5), pt(116.5, 33.5), pt(129.0, 26.5)], fill=WHITE)

    font = get_font(11 * SCALE)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (sc(bx0) + sc(bx1) - tw) // 2 - bbox[0]
    ty = (sc(by0) + sc(by1) - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=BLACK, font=font)


def draw_picaflor(draw: ImageDraw.ImageDraw, dy: float = 0.0, flap_down: bool = False) -> None:
    """Dibuja al picaflor suspendido en vuelo mirando a la derecha hacia la flor."""
    # 1. Cola abierta (4 plumitas en abanico abajo-izquierda)
    tail_root = (34.0, 82.0 + dy)
    for tip, hw in [
        ((11.0, 76.0 + dy), 4.0),
        ((8.0, 90.0 + dy), 4.3),
        ((13.0, 103.0 + dy), 4.3),
        ((23.0, 112.0 + dy), 4.0),
    ]:
        draw_tail_feather(draw, tail_root, tip, half_w=hw)

    # 2. Ala trasera (detras del cuerpo)
    if not flap_down:
        draw_wing_up_far(draw, dy=dy)
    else:
        draw_wing_down_far(draw, dy=dy)

    # 3. Patitas diminutas recogidas en vuelo (visibles en Frame A)
    if not flap_down:
        draw_thick_curve(draw, [(47.0, 83.0 + dy), (49.5, 88.5 + dy), (46.5, 90.5 + dy)], width=8, fill=BLACK)
        draw_thick_curve(draw, [(52.5, 80.5 + dy), (55.0, 85.5 + dy), (52.0, 87.5 + dy)], width=8, fill=BLACK)

    # 4. Silueta unificada de cuerpo y cabeza
    body_ctrl = [
        (36.0, 86.0 + dy),
        (31.0, 83.0 + dy),
        (33.0, 74.0 + dy),
        (39.0, 63.0 + dy),
        (46.0, 56.0 + dy),
        (48.0, 49.0 + dy),
        (47.0, 41.0 + dy),
        (55.0, 35.5 + dy),
        (66.0, 39.0 + dy),
        (70.0, 47.0 + dy),
        (69.0, 53.5 + dy),
        (64.5, 58.5 + dy),
        (61.5, 68.0 + dy),
        (55.5, 79.0 + dy),
        (45.5, 86.0 + dy),
        (36.0, 86.0 + dy),
        (31.0, 83.0 + dy),
        (33.0, 74.0 + dy),
    ]
    body_pts = catmull_rom(body_ctrl, steps_per_seg=12)
    draw_filled_outlined(draw, body_pts, fill=WHITE, outline=BLACK, width=STROKE)

    # Detalle sutil de gorguera/pechito curvo de colibri
    draw_quad_bezier(
        draw,
        (55.0, 64.0 + dy),
        (58.0, 71.0 + dy),
        (53.0, 78.0 + dy),
        width=6,
        fill=BLACK,
    )

    # 5. Pico muy largo y fino apuntando al corazon de la flor
    beak_poly = [
        pt(67.5, 47.0 + dy),
        pt(113.0, 59.1 + dy),
        pt(113.0, 60.9 + dy),
        pt(67.5, 52.0 + dy),
    ]
    draw.polygon(beak_poly, fill=BLACK)
    # Punta fina redondeada para que quede solida y nitida en 1-bit
    tip_x, tip_y = 113.0, 60.0 + dy
    tip_r = 4.4
    draw.ellipse([sc(tip_x) - tip_r, sc(tip_y) - tip_r, sc(tip_x) + tip_r, sc(tip_y) + tip_r], fill=BLACK)

    # 6. Ojo expresivo con brillito
    ex, ey, er = 60.0, 46.5 + dy, 3.8
    draw.ellipse([sc(ex - er), sc(ey - er), sc(ex + er), sc(ey + er)], fill=BLACK)
    bx, by, br = 58.7, 45.2 + dy, 1.4
    draw.ellipse([sc(bx - br), sc(by - br), sc(bx + br), sc(by + br)], fill=WHITE)

    # 7. Ala delantera (encima del cuerpo)
    if not flap_down:
        draw_wing_up_near(draw, dy=dy)
    else:
        draw_wing_down_near(draw, dy=dy)
        draw_motion_lines(draw, dy=dy)


def finalize_1bit(img_high: Image.Image) -> Image.Image:
    """Reduce 4x a 168x128 y aplica umbral binario estricto >127."""
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: WHITE if p > 127 else BLACK, mode="L")


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    out_dir = project_root / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Frame A: picaflor suspendido con alas hacia arriba, cola abierta y flor grande
    img_a = Image.new("L", (SW, SH), WHITE)
    draw_a = ImageDraw.Draw(img_a)
    draw_flower(draw_a)
    draw_picaflor(draw_a, dy=0.0, flap_down=False)
    path_a = out_dir / "picaflor_a.png"
    finalize_1bit(img_a).save(path_a)

    # Frame B: alas en posicion baja/aleteo rapido + lineas de movimiento + notitas + ¡ZUM!
    img_b = Image.new("L", (SW, SH), WHITE)
    draw_b = ImageDraw.Draw(img_b)
    draw_flower(draw_b)
    draw_picaflor(draw_b, dy=-2.0, flap_down=True)
    draw_musical_note(draw_b, 77.0, 26.0, size=1.0)
    draw_musical_note(draw_b, 92.0, 18.0, size=0.92)
    draw_speech_bubble(draw_b, "¡ZUM!")
    path_b = out_dir / "picaflor_b.png"
    finalize_1bit(img_b).save(path_b)

    print(f"Generados: {path_a} y {path_b}")


if __name__ == "__main__":
    main()
