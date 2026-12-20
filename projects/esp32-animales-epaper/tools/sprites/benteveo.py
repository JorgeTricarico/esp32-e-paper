import os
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


def sc(x, y):
    """Escala coordenadas del lienzo 168x128 al lienzo supersampleado 4x."""
    return (round(x * SCALE), round(y * SCALE))


def catmull_rom(points, steps_per_seg=14):
    """Interpola una curva suave Catmull-Rom a traves de los puntos de control."""
    if len(points) < 4:
        return points
    out = []
    for i in range(1, len(points) - 2):
        p0, p1, p2, p3 = points[i - 1], points[i], points[i + 1], points[i + 2]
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
    out.append(points[-2])
    return out


def draw_thick_polyline(draw, pts, width=STROKE, fill=0):
    """Dibuja una polilinea gruesa con extremos y uniones redondeadas."""
    spts = [sc(x, y) for x, y in pts]
    draw.line(spts, fill=fill, width=width, joint="curve")
    r = width / 2.0
    for sx, sy in (spts[0], spts[-1]):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def get_font(size):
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
            except Exception:
                pass
    return ImageFont.load_default()


def draw_leaf(draw, base, tip, width_factor=0.33):
    """Dibuja una hojita limpia con nervadura central desde base hasta tip."""
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length, dx / length
    mid_x = bx + dx * 0.46
    mid_y = by + dy * 0.46
    w = length * width_factor

    ctrl = [
        base,
        base,
        (mid_x + nx * w, mid_y + ny * w),
        tip,
        (mid_x - nx * w * 0.85, mid_y - ny * w * 0.85),
        base,
        base,
    ]
    pts = catmull_rom(ctrl, steps_per_seg=10)
    draw.polygon([sc(x, y) for x, y in pts], fill=255)
    draw_thick_polyline(draw, pts, width=STROKE - 2, fill=0)

    vein_start = (bx + dx * 0.14, by + dy * 0.14)
    vein_end = (bx + dx * 0.72, by + dy * 0.72)
    draw_thick_polyline(draw, [vein_start, vein_end], width=6, fill=0)


def draw_branch(draw):
    """Dibuja una ramita curva natural con bifurcacion y hojitas."""
    top_ctrl = [(13, 108), (14, 108), (46, 106), (78, 105), (112, 101), (136, 97), (138, 97)]
    bot_ctrl = [(137, 101), (136, 101), (112, 106), (78, 111), (46, 113), (14, 115), (13, 115)]

    top_pts = catmull_rom(top_ctrl, steps_per_seg=10)
    bot_pts = catmull_rom(bot_ctrl, steps_per_seg=10)

    # Silueta blanca de la rama principal
    branch_poly = top_pts + bot_pts
    draw.polygon([sc(x, y) for x, y in branch_poly], fill=255)

    # Bifurcacion hacia arriba-derecha
    twig_poly = [(104, 102), (124, 89), (127, 92), (112, 105)]
    draw.polygon([sc(x, y) for x, y in twig_poly], fill=255)

    # Contorno exterior suave de la ramita (extremo izquierdo redondeado)
    draw_thick_polyline(draw, top_pts, width=STROKE, fill=0)
    draw_thick_polyline(draw, bot_pts, width=STROKE, fill=0)
    draw_thick_polyline(draw, [(14, 108), (11, 111.5), (14, 115)], width=STROKE, fill=0)
    draw_thick_polyline(draw, [(136, 97), (137, 101)], width=STROKE, fill=0)

    # Contornos de la bifurcacion
    draw_thick_polyline(draw, [(104, 102), (124, 89)], width=STROKE - 1, fill=0)
    draw_thick_polyline(draw, [(112, 105), (127, 92)], width=STROKE - 1, fill=0)

    # Textura sutil de corteza
    draw_thick_polyline(draw, [(31, 110), (43, 109.5)], width=5, fill=0)
    draw_thick_polyline(draw, [(85, 107), (97, 105.5)], width=5, fill=0)

    # Dos hojitas limpias arriba y adelante de la ramita
    draw_leaf(draw, (125, 90), (143, 75), width_factor=0.34)
    draw_leaf(draw, (136, 99), (156, 93), width_factor=0.31)


def draw_tail(draw):
    """Dibuja la cola limpia del benteveo cayendo detras de la ramita."""
    tail_outline = [
        (43, 79),
        (16, 118),
        (23, 122),
        (27, 117),
        (48, 89),
    ]
    draw.polygon([sc(x, y) for x, y in tail_outline], fill=255)
    draw_thick_polyline(draw, tail_outline, width=STROKE, fill=0)
    # Linea central limpia de la cola
    draw_thick_polyline(draw, [(41, 87), (22, 118)], width=7, fill=0)


def draw_legs_and_claws(draw):
    """Dibuja las patitas y deditos abrazando claramente la ramita."""
    for hip_x, foot_x, foot_y in [(55, 52, 105), (70, 69, 104.5)]:
        # Tarso limpio desde el pecho inferior hasta la rama
        draw_thick_polyline(draw, [(hip_x, 94), (foot_x, foot_y)], width=10, fill=0)
        # Dedos curvos abrazando el borde superior de la ramita
        draw_thick_polyline(draw, [(foot_x, foot_y), (foot_x - 3.5, foot_y + 3.5)], width=8, fill=0)
        draw_thick_polyline(draw, [(foot_x, foot_y), (foot_x + 0.5, foot_y + 4.5)], width=8, fill=0)
        draw_thick_polyline(draw, [(foot_x, foot_y), (foot_x + 4.0, foot_y + 3.5)], width=8, fill=0)
        # Dedo posterior apoyado atras
        draw_thick_polyline(draw, [(foot_x, foot_y), (foot_x - 4.8, foot_y + 0.5)], width=7, fill=0)


def draw_wing(draw, singing=False):
    """Dibuja el ala limpia plegada suavemente dentro del lomo sin dejar huecos."""
    dy = -1.0 if singing else 0.0
    wing_ctrl = [
        (55, 63 + dy),
        (59, 62 + dy),
        (65, 70 + dy),
        (59, 82 + dy),
        (45, 88 + dy),
        (33, 89 + dy),
        (37, 76 + dy),
        (46, 66 + dy),
        (55, 63 + dy),
        (59, 62 + dy),
    ]
    wing_pts = catmull_rom(wing_ctrl, steps_per_seg=12)
    draw.polygon([sc(x, y) for x, y in wing_pts], fill=255)
    draw_thick_polyline(draw, wing_pts, width=STROKE, fill=0)

    # Dos trazos curvos limpios de plumas dentro del ala
    draw_thick_polyline(
        draw,
        catmull_rom([(51, 70 + dy), (52, 71 + dy), (47, 79 + dy), (39, 84 + dy), (37, 85 + dy)], steps_per_seg=8),
        width=7,
        fill=0,
    )
    draw_thick_polyline(
        draw,
        catmull_rom([(56, 73 + dy), (55, 75 + dy), (50, 80 + dy), (43, 84 + dy), (41, 85 + dy)], steps_per_seg=8),
        width=6,
        fill=0,
    )


def draw_beak(draw, hy=0.0, singing=False):
    """Dibuja el pico recto, fuerte y largo del benteveo (cerrado o cantando)."""
    if not singing:
        # Pico recto, fuerte y largo en reposo
        beak_poly = [
            (84, 44.5 + hy),
            (113, 50.5 + hy),
            (84, 56.5 + hy),
        ]
        draw.polygon([sc(x, y) for x, y in beak_poly], fill=255)
        draw_thick_polyline(draw, [(84, 44.5 + hy), (113, 50.5 + hy)], width=STROKE - 1, fill=0)
        draw_thick_polyline(draw, [(113, 50.5 + hy), (84, 56.5 + hy)], width=STROKE - 1, fill=0)
        draw_thick_polyline(draw, [(84, 44.5 + hy), (84, 56.5 + hy)], width=STROKE - 2, fill=0)
        # Linea recta limpia entre mandibulas (sin empastar la punta)
        draw_thick_polyline(draw, [(84, 50.5 + hy), (107, 50.5 + hy)], width=6, fill=0)
    else:
        # Frame B: Pico bien abierto cantando (sincronizado con hy de la cabeza)
        mouth_interior = [
            (82, 45.0 + hy),
            (108, 39.5 + hy),
            (94, 51.0 + hy),
            (106, 63.0 + hy),
            (82, 57.5 + hy),
        ]
        draw.polygon([sc(x, y) for x, y in mouth_interior], fill=0)

        # Mandibula superior recta y fuerte inclinada hacia arriba
        upper_poly = [(82, 43.5 + hy), (111, 38.5 + hy), (85, 50.0 + hy)]
        draw.polygon([sc(x, y) for x, y in upper_poly], fill=255)
        draw_thick_polyline(
            draw,
            [(82, 43.5 + hy), (111, 38.5 + hy), (85, 50.0 + hy), (82, 43.5 + hy)],
            width=STROKE - 1,
            fill=0,
        )

        # Mandibula inferior recta inclinada hacia abajo
        lower_poly = [(85, 52.0 + hy), (108, 63.5 + hy), (82, 58.0 + hy)]
        draw.polygon([sc(x, y) for x, y in lower_poly], fill=255)
        draw_thick_polyline(
            draw,
            [(85, 52.0 + hy), (108, 63.5 + hy), (82, 58.0 + hy), (85, 52.0 + hy)],
            width=STROKE - 1,
            fill=0,
        )


def draw_crest(draw, hy=0.0, singing=False):
    """Dibuja el copete en la coronilla: elegante en Frame A, plumitas erizadas en Frame B."""
    if not singing:
        # Pequeno copete limpio peinado hacia atras sobre la coronilla negra
        tuft_ctrl = [
            (63, 32 + hy),
            (60, 31 + hy),
            (53, 29 + hy),
            (47, 29.5 + hy),
            (52, 34 + hy),
            (58, 35 + hy),
            (63, 32 + hy),
            (60, 31 + hy),
        ]
        tuft_pts = catmull_rom(tuft_ctrl, steps_per_seg=8)
        draw.polygon([sc(x, y) for x, y in tuft_pts], fill=0)
    else:
        # Copete erizado en 4 plumitas organicas puntiagudas que nacen de la coronilla
        feathers = [
            [(53, 34 + hy), (49, 28 + hy), (45, 22 + hy), (51, 25 + hy), (57, 31 + hy)],
            [(58, 31 + hy), (56, 24 + hy), (56, 16 + hy), (61, 22 + hy), (63, 30 + hy)],
            [(64, 30 + hy), (65, 22 + hy), (67, 15 + hy), (70, 22 + hy), (69, 30 + hy)],
            [(70, 31 + hy), (74, 24 + hy), (78, 19 + hy), (77, 27 + hy), (74, 33 + hy)],
        ]
        for pts in feathers:
            draw.polygon([sc(x, y) for x, y in pts], fill=0)
            draw_thick_polyline(draw, pts[:3], width=6, fill=0)


def draw_benteveo(draw, singing=False):
    """Dibuja el benteveo completo: silueta, coronilla negra, ceja blanca, antifaz y ojo."""
    hy = -1.5 if singing else 0.0

    # 1. Silueta continua blanca de cuerpo + pecho redondeado + cabeza
    body_ctrl = [
        (82, 43 + hy),  # frente sobre el pico
        (84, 42 + hy),
        (75, 33 + hy),  # coronilla derecha
        (62, 32 + hy),  # coronilla izquierda
        (52, 38 + hy),  # nuca superior
        (49, 49 + hy),  # nuca
        (47, 59),       # espalda alta
        (43, 68),       # lomo cubierto limpiamente por el ala
        (40, 79),       # lomo bajo cubierto por el ala
        (38, 89),       # base trasera
        (47, 96),       # panza izquierda
        (62, 98),       # panza centro
        (76, 94),       # pecho inferior
        (86, 84),       # pecho blanco redondeado
        (88, 71),       # pecho alto
        (84, 61),       # garganta
        (82, 55 + hy),  # menton bajo el pico
        (84, 49 + hy),  # frente al pico
        (82, 43 + hy),
        (84, 42 + hy),
    ]
    body_pts = catmull_rom(body_ctrl, steps_per_seg=12)
    draw.polygon([sc(x, y) for x, y in body_pts], fill=255)

    # 2. Coronilla negra arriba (sobre la ceja blanca nitida)
    crown_ctrl = [
        (51, 41.5 + hy),
        (51, 39.5 + hy),
        (56, 33.5 + hy),
        (65, 31.5 + hy),
        (76, 33.0 + hy),
        (84, 40.5 + hy),
        (84, 41.5 + hy),
        (74, 38.8 + hy),
        (63, 38.8 + hy),
        (53, 41.8 + hy),
        (51, 41.5 + hy),
        (51, 39.5 + hy),
    ]
    crown_pts = catmull_rom(crown_ctrl, steps_per_seg=10)
    draw.polygon([sc(x, y) for x, y in crown_pts], fill=0)

    # 3. Antifaz negro ancho atravesando el ojo (deja franja blanca nitida arriba para la ceja)
    mask_ctrl = [
        (85, 43.8 + hy),
        (85, 44.2 + hy),
        (74, 43.2 + hy),
        (61, 43.8 + hy),
        (50, 46.8 + hy),
        (49, 53.0 + hy),
        (51, 57.5 + hy),
        (62, 58.0 + hy),
        (75, 57.2 + hy),
        (85, 55.2 + hy),
        (86, 50.0 + hy),
        (85, 43.8 + hy),
        (85, 44.2 + hy),
    ]
    mask_pts = catmull_rom(mask_ctrl, steps_per_seg=10)
    draw.polygon([sc(x, y) for x, y in mask_pts], fill=0)

    # 4. Ojo grande expresivo centrado dentro del antifaz negro ancho
    eye_x, eye_y = 72.5, 50.2 + hy
    eye_r = 4.5
    draw.ellipse(
        [
            round((eye_x - eye_r) * SCALE),
            round((eye_y - eye_r) * SCALE),
            round((eye_x + eye_r) * SCALE),
            round((eye_y + eye_r) * SCALE),
        ],
        fill=255,
    )
    pr = 2.7
    px = eye_x + 0.45
    py = eye_y - 0.1
    draw.ellipse(
        [
            round((px - pr) * SCALE),
            round((py - pr) * SCALE),
            round((px + pr) * SCALE),
            round((py + pr) * SCALE),
        ],
        fill=0,
    )
    br = 0.85
    bx, by = px - 1.0, py - 1.0
    draw.ellipse(
        [
            round((bx - br) * SCALE),
            round((by - br) * SCALE),
            round((bx + br) * SCALE),
            round((by + br) * SCALE),
        ],
        fill=255,
    )

    # 5. Contorno exterior limpio de cabeza, nuca y pecho blanco redondeado
    outline_back_head = catmull_rom(
        [
            (46, 63),
            (46, 63),
            (47, 59),
            (49, 49 + hy),
            (52, 38 + hy),
            (62, 32 + hy),
            (75, 33 + hy),
            (84, 42 + hy),
            (85, 44 + hy),
        ],
        steps_per_seg=12,
    )
    draw_thick_polyline(draw, outline_back_head, width=STROKE, fill=0)

    outline_chest = catmull_rom(
        [
            (82, 55 + hy),
            (82, 55 + hy),
            (84, 61),
            (88, 71),
            (86, 84),
            (76, 94),
            (62, 98),
            (47, 96),
            (38, 89),
            (37, 87),
        ],
        steps_per_seg=12,
    )
    draw_thick_polyline(draw, outline_chest, width=STROKE, fill=0)

    # 6. Copete arriba (elegante en A, erizado en B)
    draw_crest(draw, hy=hy, singing=singing)

    # 7. Ala limpia sobre el lomo
    draw_wing(draw, singing=singing)

    # 8. Pico recto, fuerte y largo
    draw_beak(draw, hy=hy, singing=singing)


def draw_speech_bubble(draw, text="¡BICHO FEO!"):
    """Dibuja la burbuja de texto '¡BICHO FEO!' arriba a la derecha sin tapar al pajaro."""
    bx1, by1 = 82 * SCALE, 3 * SCALE
    bx2, by2 = 165 * SCALE, 27 * SCALE

    tail = [
        (103 * SCALE, 25 * SCALE),
        (100 * SCALE, 32 * SCALE),
        (113 * SCALE, 25 * SCALE),
    ]
    draw.polygon(tail, fill=255, outline=0)
    draw.line([tail[0], tail[1]], fill=0, width=STROKE - 2)
    draw.line([tail[1], tail[2]], fill=0, width=STROKE - 2)

    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=9 * SCALE, fill=255, outline=0, width=STROKE - 1)
    # Relleno blanco para abrir limpiamente el interior de la colita
    draw.polygon(
        [
            (104 * SCALE, 23 * SCALE),
            (101 * SCALE, 29 * SCALE),
            (112 * SCALE, 23 * SCALE),
        ],
        fill=255,
    )

    font = get_font(10 * SCALE)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (bx1 + bx2 - tw) // 2 - bbox[0]
    ty = (by1 + by2 - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=0, font=font)


def finalize_1bit(img_high):
    """Reduce a 168x128 y binariza estrictamente a 0 o 255."""
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: 255 if p > 127 else 0)


def render_frame(singing=False):
    img = Image.new("L", (SW, SH), 255)
    draw = ImageDraw.Draw(img)
    draw_tail(draw)
    draw_branch(draw)
    draw_benteveo(draw, singing=singing)
    draw_legs_and_claws(draw)
    if singing:
        draw_speech_bubble(draw, "¡BICHO FEO!")
    return finalize_1bit(img)


def main():
    project_root = Path(__file__).resolve().parents[2]
    out_dir = project_root / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    path_a = out_dir / "benteveo_a.png"
    path_b = out_dir / "benteveo_b.png"

    render_frame(singing=False).save(path_a)
    render_frame(singing=True).save(path_b)

    print(f"Generados: {path_a} y {path_b}")


if __name__ == "__main__":
    main()
