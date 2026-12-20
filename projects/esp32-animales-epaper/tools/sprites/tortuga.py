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
STROKE = 12  # ~3 px al reducir 4x


def s(val):
    return val * SCALE


def pt(x, y):
    return (x * SCALE, y * SCALE)


def get_font(size):
    """Intenta cargar una fuente bold legible en Windows; fallback a default."""
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/trebucbd.ttf",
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


def cubic_bezier(p0, p1, p2, p3, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def draw_thick_curve(draw, points, width=STROKE, fill=0):
    scaled = [pt(x, y) for x, y in points]
    draw.line(scaled, fill=fill, width=width, joint="curve")
    r = width / 2.0
    for x, y in (scaled[0], scaled[-1]):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def draw_grass(draw):
    """Dibuja pastito limpio y estilizado debajo de la tortuga."""
    # Linea suave de suelo
    draw_thick_curve(draw, [(11, 111), (156, 111)], width=STROKE - 3, fill=0)

    # Mechoncitos de pasto bien espaciados sin chocar con las patitas
    blade_groups = [
        [
            cubic_bezier((17, 111), (16, 107), (14, 104), (12, 102), steps=10),
            cubic_bezier((19, 111), (19, 105), (19, 102), (19, 99), steps=10),
            cubic_bezier((21, 111), (22, 107), (24, 105), (26, 103), steps=10),
        ],
        [
            cubic_bezier((99, 111), (98, 107), (97, 105), (95, 103), steps=10),
            cubic_bezier((101, 111), (102, 106), (102, 103), (103, 100), steps=10),
            cubic_bezier((103, 111), (105, 107), (107, 105), (109, 103), steps=10),
        ],
        [
            cubic_bezier((129, 111), (128, 107), (126, 105), (125, 103), steps=10),
            cubic_bezier((131, 111), (132, 106), (133, 103), (133, 100), steps=10),
            cubic_bezier((133, 111), (135, 107), (137, 105), (139, 103), steps=10),
        ],
    ]
    for group in blade_groups:
        for blade in group:
            draw_thick_curve(draw, blade, width=STROKE - 4, fill=0)

    # Detalles sutiles de textura bajo el suelo
    draw_thick_curve(draw, [(22, 117), (44, 117)], width=STROKE - 5, fill=0)
    draw_thick_curve(draw, [(64, 118), (90, 118)], width=STROKE - 5, fill=0)
    draw_thick_curve(draw, [(112, 117), (136, 117)], width=STROKE - 5, fill=0)


def draw_tail(draw, happy=False):
    """Colita chiquita saliendo por la izquierda del caparazon."""
    if not happy:
        poly = (
            cubic_bezier((26, 81), (19, 82), (14, 83), (11, 85.5), steps=12)
            + cubic_bezier((11, 85.5), (15, 88), (21, 88), (27, 87), steps=12)
        )
    else:
        poly = (
            cubic_bezier((26, 80), (19, 78), (14, 76), (11, 76), steps=12)
            + cubic_bezier((11, 76), (13, 81), (19, 85), (27, 86), steps=12)
        )

    draw.polygon([pt(x, y) for x, y in poly], fill=255)
    draw_thick_curve(draw, poly, width=STROKE - 1, fill=0)


def draw_leg(draw, x_center, y_top, y_bot, width=13, tilt_x=0, draw_toes=True):
    """Dibuja una patita corta y redondeada con uñitas tiernas en la base."""
    hw = width / 2.0
    x_bot = x_center + tilt_x
    left_side = cubic_bezier(
        (x_center - hw, y_top),
        (x_center - hw - 1.5, (y_top + y_bot) / 2),
        (x_bot - hw - 1.0, y_bot - 4),
        (x_bot - hw + 2.0, y_bot),
        steps=14,
    )
    bottom_pad = cubic_bezier(
        (x_bot - hw + 2.0, y_bot),
        (x_bot - 2.0, y_bot + 1.8),
        (x_bot + 2.0, y_bot + 1.8),
        (x_bot + hw - 2.0, y_bot),
        steps=10,
    )
    right_side = cubic_bezier(
        (x_bot + hw - 2.0, y_bot),
        (x_bot + hw + 1.0, y_bot - 4),
        (x_center + hw + 1.5, (y_top + y_bot) / 2),
        (x_center + hw, y_top),
        steps=14,
    )
    poly = left_side + bottom_pad + right_side
    draw.polygon([pt(x, y) for x, y in poly], fill=255)
    draw_thick_curve(draw, poly, width=STROKE - 1, fill=0)

    if draw_toes:
        # Dos marquitas curvas de deditos en el frente de la pata
        t1x = x_bot + 0.8
        t2x = x_bot + 4.0
        for tx in (t1x, t2x):
            draw.arc(
                (s(tx - 1.5), s(y_bot - 3.6), s(tx + 1.5), s(y_bot + 0.5)),
                start=180,
                end=360,
                fill=0,
                width=STROKE - 5,
            )


def draw_plastron(draw):
    """Dibuja la pancita / plastron inferior suavemente curvada."""
    plastron_curve = cubic_bezier((29, 84), (42, 95), (78, 95), (92, 84), steps=24)
    plastron_poly = plastron_curve + [(88, 79), (32, 79)]
    draw.polygon([pt(x, y) for x, y in plastron_poly], fill=255)
    draw_thick_curve(draw, plastron_curve, width=STROKE - 1, fill=0)


def draw_shell_dome_and_rim(img, draw):
    """Dibuja el caparazon abovedado con placas hexagonales nitidas y borde continuo."""
    # 1. Forma abovedada principal del caparazon (x=24..96, y=40..82)
    dome_top = cubic_bezier((24, 81), (25, 27), (95, 27), (96, 81), steps=48)
    dome_bottom = cubic_bezier((96, 81), (75, 84), (45, 84), (24, 81), steps=24)
    dome_poly = dome_top + dome_bottom
    scaled_dome = [pt(x, y) for x, y in dome_poly]

    # Relleno blanco del domo
    draw.polygon(scaled_dome, fill=255)

    # 2. Placas hexagonales geometricas nitidas recortadas exactamente al interior del domo
    mask = Image.new("L", (SW, SH), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.polygon(scaled_dome, fill=255)

    hex_layer = Image.new("L", (SW, SH), 255)
    hex_draw = ImageDraw.Draw(hex_layer)

    cx0, cy0 = 60.0, 62.5
    r = 11.2
    dx_step = 1.5 * r
    dy_step = math.sqrt(3) * r

    for col in range(-2, 3):
        for row in range(-2, 3):
            hx = cx0 + col * dx_step
            hy = cy0 + (row + (0.5 if col % 2 else 0.0)) * dy_step
            verts = []
            for k in range(6):
                ang = math.radians(60 * k)
                verts.append((hx + r * math.cos(ang), hy + r * math.sin(ang)))
            verts.append(verts[0])
            draw_thick_curve(hex_draw, verts, width=STROKE - 3, fill=0)

    # Pegar las lineas hexagonales usando la mascara del domo
    img.paste(hex_layer, (0, 0), mask)

    # 3. Borde inferior del caparazon (faldon / placas marginales) continuo por encima de las patas
    rim_top = cubic_bezier((22, 80), (46, 83), (74, 83), (98, 80), steps=24)
    rim_bot = cubic_bezier((98, 86), (74, 89), (46, 89), (22, 86), steps=24)
    rim_left = [(22, 86), (20.5, 83), (22, 80)]
    rim_right = [(98, 80), (99.5, 83), (98, 86)]
    rim_poly = rim_top + rim_right + rim_bot + rim_left
    draw.polygon([pt(x, y) for x, y in rim_poly], fill=255)
    draw_thick_curve(draw, rim_poly + [rim_poly[0]], width=STROKE - 1, fill=0)

    # Divisiones nitidas en el borde del caparazon
    for rx in (34, 47, 60, 73, 86):
        t = (rx - 22.0) / 76.0
        y_mid = 84.5 + 2.8 * math.sin(math.pi * t)
        draw_thick_curve(draw, [(rx, y_mid - 2.6), (rx, y_mid + 2.6)], width=STROKE - 3, fill=0)

    # 4. Contorno exterior grueso del domo para sellar perfectamente las placas
    draw_thick_curve(draw, dome_top, width=STROKE, fill=0)


def draw_head_and_neck(draw, eating=False):
    """Dibuja el cuello saliendo por la derecha y la cabeza redonda con ojo grande brillante."""
    dx = 2.0 if eating else 0.0
    dy = 1.0 if eating else 0.0

    # Silueta unificada de cuello + cabeza bien redonda
    neck_top = cubic_bezier((92, 72), (98, 70), (99, 64), (100, 57 + dy), steps=14)
    head_crown = cubic_bezier(
        (100, 57 + dy),
        (101, 41 + dy),
        (128 + dx, 41 + dy),
        (130 + dx, 57 + dy),
        steps=24,
    )
    if not eating:
        cheek_chin = cubic_bezier(
            (130 + dx, 57 + dy),
            (131 + dx, 73 + dy),
            (114 + dx, 78 + dy),
            (106 + dx, 74 + dy),
            steps=18,
        )
    else:
        # En Frame B, la mandibula superior y el menton forman la boca abierta mordiendo la hojita
        cheek_chin = cubic_bezier(
            (130 + dx, 57 + dy),
            (131 + dx, 62 + dy),
            (129 + dx, 64.5 + dy),
            (126 + dx, 65.5 + dy),
            steps=10,
        ) + [
            (118 + dx, 66.5 + dy),
            (125.5 + dx, 73 + dy),
        ] + cubic_bezier(
            (125.5 + dx, 73 + dy),
            (122 + dx, 78 + dy),
            (111 + dx, 78 + dy),
            (106 + dx, 74 + dy),
            steps=12,
        )

    neck_bot = cubic_bezier(
        (106 + dx, 74 + dy),
        (102, 82),
        (96, 86),
        (90, 85),
        steps=14,
    )
    head_poly = neck_top + head_crown + cheek_chin + neck_bot
    draw.polygon([pt(x, y) for x, y in head_poly], fill=255)
    draw_thick_curve(draw, head_poly, width=STROKE, fill=0)

    # Boca
    if eating:
        mouth_poly = [
            (117.5 + dx, 66.5 + dy),
            (129.5 + dx, 64 + dy),
            (126 + dx, 73 + dy),
            (118 + dx, 73.5 + dy),
        ]
        draw.polygon([pt(x, y) for x, y in mouth_poly], fill=0)
        # Lenguita curvilinea blanca
        draw.chord(
            (s(118 + dx), s(69 + dy), s(125 + dx), s(74.5 + dy)),
            start=180,
            end=360,
            fill=255,
        )
        draw_thick_curve(
            draw,
            [(129.5 + dx, 64 + dy), (117.5 + dx, 66.5 + dy), (125.5 + dx, 73 + dy)],
            width=STROKE - 4,
            fill=0,
        )
    else:
        # Sonrisa dulce en Frame A
        smile = cubic_bezier(
            (117.5, 67),
            (122, 70),
            (126.5, 68.5),
            (129, 65.5),
            steps=14,
        )
        draw_thick_curve(draw, smile, width=STROKE - 3, fill=0)
        draw_thick_curve(draw, [(116.5, 65.5), (118.5, 68)], width=STROKE - 5, fill=0)

    # Ojo grande brillante con aro blanco limpio y destello contenido en la pupila
    ex, ey = 116.5 + dx, 55.5 + dy
    er = 6.6
    draw.ellipse((s(ex - er), s(ey - er), s(ex + er), s(ey + er)), fill=255, outline=0, width=STROKE - 4)
    pr = 3.7
    px, py = ex + 0.3, ey + 0.2
    draw.ellipse((s(px - pr), s(py - pr), s(px + pr), s(py + pr)), fill=0)
    # Brillo nitido dentro de la pupila negra
    br = 1.2
    draw.ellipse((s(px - 0.9 - br), s(py - 1.0 - br), s(px - 0.9 + br), s(py - 1.0 + br)), fill=255)

    # Cejita amigable y fosa nasal chiquita
    brow = cubic_bezier((112 + dx, 46.8 + dy), (116 + dx, 45.3 + dy), (120 + dx, 46 + dy), (122 + dx, 47.5 + dy), steps=10)
    draw_thick_curve(draw, brow, width=STROKE - 5, fill=0)
    draw.ellipse((s(126.2 + dx), s(58.0 + dy), s(128.4 + dx), s(60.2 + dy)), fill=0)


def draw_leaf_snack(draw):
    """Dibuja un tallito con hojitas frescas siendo mordidas justo frente a la boca."""
    # Tallo curvo naciendo desde el pastito derecho hacia la base de la hojita
    stem = cubic_bezier((149, 111), (151, 93), (150, 80), (149, 69), steps=20)
    draw_thick_curve(draw, stem, width=STROKE - 4, fill=0)

    # Hojita secundaria chiquita abajo a la derecha del tallo
    small_top = cubic_bezier((150, 91), (154, 84), (160, 85), (162, 89), steps=14)
    small_bot = cubic_bezier((162, 89), (158, 94), (153, 95), (150, 91), steps=14)
    small_leaf = small_top + small_bot
    draw.polygon([pt(x, y) for x, y in small_leaf], fill=255)
    draw_thick_curve(draw, small_leaf, width=STROKE - 4, fill=0)
    draw_thick_curve(draw, [(152, 91), (158, 89)], width=STROKE - 6, fill=0)

    # Hojita principal alargada en forma de hoja apuntando directo hacia la boca abierta (x=129..150)
    leaf_upper = cubic_bezier((150, 69), (145, 59), (136, 59), (129, 67), steps=16)
    leaf_lower = cubic_bezier((129, 67), (136, 75), (145, 74), (150, 69), steps=16)
    main_leaf = leaf_upper + leaf_lower
    draw.polygon([pt(x, y) for x, y in main_leaf], fill=255)
    draw_thick_curve(draw, main_leaf, width=STROKE - 2, fill=0)

    # Nervadura central y dos nervios en V para lectura inmediata de hoja
    vein = cubic_bezier((148.5, 69), (144, 67.5), (139, 67), (134, 67), steps=12)
    draw_thick_curve(draw, vein, width=STROKE - 5, fill=0)
    draw_thick_curve(draw, [(144, 67.5), (140.5, 63.5)], width=STROKE - 6, fill=0)
    draw_thick_curve(draw, [(143, 67.5), (140.5, 71)], width=STROKE - 6, fill=0)


def draw_speech_bubble(draw, text="¡ÑAM!"):
    """Dibuja la burbuja de onomatopeya arriba a la derecha sin tapar el caparazon."""
    bx1, by1 = 105 * SCALE, 4 * SCALE
    bx2, by2 = 164 * SCALE, 35 * SCALE

    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=10 * SCALE, fill=255, outline=0, width=STROKE - 1)

    tail_outer = [(117 * SCALE, 34 * SCALE), (108 * SCALE, 42 * SCALE), (127 * SCALE, 34 * SCALE)]
    draw.polygon(tail_outer, fill=255)
    draw.line([tail_outer[0], tail_outer[1]], fill=0, width=STROKE - 2)
    draw.line([tail_outer[1], tail_outer[2]], fill=0, width=STROKE - 2)
    # Limpiar la union interna para que la colita conecte limpiamente con el interior blanco
    draw.polygon([
        (117.5 * SCALE, 31.5 * SCALE),
        (110.5 * SCALE, 39.5 * SCALE),
        (126.5 * SCALE, 31.5 * SCALE),
    ], fill=255)

    font = get_font(13 * SCALE)
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=1)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (bx1 + bx2 - tw) // 2 - bbox[0]
    ty = (by1 + by2 - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=0, font=font, stroke_width=1, stroke_fill=0)


def draw_turtle(img, draw, frame_b=False):
    """Dibuja la tortuga completa (Frame A reposo, Frame B comiendo hojita y avanzando)."""
    # 1. Patas del plano trasero (detras de la pancita y el caparazon)
    draw_leg(draw, x_center=49, y_top=85, y_bot=107, width=11, tilt_x=1, draw_toes=False)
    draw_leg(draw, x_center=83, y_top=85, y_bot=107, width=11, tilt_x=1, draw_toes=False)

    # 2. Colita chiquita (izquierda)
    draw_tail(draw, happy=frame_b)

    # 3. Pancita / plastron inferior
    draw_plastron(draw)

    # 4. Patas del primer plano (delante del plastron, saliendo limpias por debajo del borde)
    draw_leg(draw, x_center=37, y_top=85, y_bot=111, width=13, tilt_x=0, draw_toes=True)
    if not frame_b:
        draw_leg(draw, x_center=71, y_top=85, y_bot=111, width=13, tilt_x=0, draw_toes=True)
    else:
        # Patita delantera levantada avanzando feliz hacia la hojita
        draw_leg(draw, x_center=68, y_top=85, y_bot=102, width=13, tilt_x=6, draw_toes=True)

    # 5. Cabeza y cuello (saliendo por la derecha debajo del caparazon)
    draw_head_and_neck(draw, eating=frame_b)

    # 6. Caparazon abovedado con placas hexagonales y faldon continuo por encima
    draw_shell_dome_and_rim(img, draw)


def finalize_1bit(img_high):
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: 255 if p > 127 else 0)


def main():
    root_dir = Path(__file__).resolve().parents[2]
    out_dir = root_dir / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Frame A: tortuga de perfil sobre pastito
    img_a = Image.new("L", (SW, SH), 255)
    draw_a = ImageDraw.Draw(img_a)
    draw_grass(draw_a)
    draw_turtle(img_a, draw_a, frame_b=False)
    path_a = out_dir / "tortuga_a.png"
    finalize_1bit(img_a).save(path_a)

    # Frame B: feliz comiendo una hojita + patita levantada + burbuja "¡ÑAM!"
    img_b = Image.new("L", (SW, SH), 255)
    draw_b = ImageDraw.Draw(img_b)
    draw_grass(draw_b)
    draw_turtle(img_b, draw_b, frame_b=True)
    draw_leaf_snack(draw_b)
    draw_speech_bubble(draw_b, "¡ÑAM!")
    path_b = out_dir / "tortuga_b.png"
    finalize_1bit(img_b).save(path_b)

    print(f"Generados: {path_a} y {path_b}")


if __name__ == "__main__":
    main()
