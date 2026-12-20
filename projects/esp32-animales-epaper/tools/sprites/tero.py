"""Genera los sprites monocromaticos 1-bit del tero (tero_a.png y tero_b.png).

Tamano exacto: 168x128 px, blanco (255) y negro (0) puro, sin grises ni dithering.
"""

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

BLACK = 0
WHITE = 255


def sc(x, y):
    """Escala coordenadas del lienzo 168x128 al lienzo supersampleado 4x."""
    return (round(x * SCALE), round(y * SCALE))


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


def cubic_bezier(p0, p1, p2, p3, steps=20):
    """Evalua una curva Bezier cubica en coordenadas 1x."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def draw_thick_polyline(draw, pts, width=STROKE, fill=BLACK):
    """Dibuja una polilinea suave con extremos redondeados."""
    spts = [sc(x, y) for x, y in pts]
    draw.line(spts, fill=fill, width=width, joint="curve")
    r = width // 2
    for sx, sy in (spts[0], spts[-1]):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def draw_grass(draw, base_y=118.0):
    """Dibuja un suelo suave con mechoncitos de pastito debajo del tero."""
    # Linea de piso en dos tramos suaves para que respire alrededor de las patas
    ground_pts = catmull_rom([
        (20, base_y + 1),
        (24, base_y),
        (55, base_y - 1),
        (88, base_y),
        (122, base_y - 1),
        (134, base_y),
        (138, base_y + 1),
    ], steps_per_seg=10)
    draw_thick_polyline(draw, ground_pts, width=STROKE - 2, fill=BLACK)

    # Tres mechoncitos de pastito simpaticos sin cruzar las cañas de las patas
    tufts = [
        # Izquierda
        [
            cubic_bezier((30, base_y), (28, base_y - 5), (25, base_y - 9), (22, base_y - 11), 10),
            cubic_bezier((32, base_y), (32, base_y - 6), (32, base_y - 11), (33, base_y - 14), 10),
            cubic_bezier((34, base_y), (36, base_y - 5), (38, base_y - 8), (41, base_y - 10), 10),
        ],
        # Entre las patas (bajito y centrado para no tocarlas)
        [
            cubic_bezier((69, base_y), (68, base_y - 3), (67, base_y - 5), (66, base_y - 7), 8),
            cubic_bezier((71, base_y), (71, base_y - 3), (72, base_y - 5), (73, base_y - 7), 8),
        ],
        # Derecha
        [
            cubic_bezier((108, base_y), (106, base_y - 5), (104, base_y - 8), (102, base_y - 10), 10),
            cubic_bezier((110, base_y), (111, base_y - 6), (112, base_y - 11), (113, base_y - 14), 10),
            cubic_bezier((112, base_y), (115, base_y - 5), (118, base_y - 8), (121, base_y - 9), 10),
        ],
    ]
    for tuft in tufts:
        for blade in tuft:
            draw_thick_polyline(draw, blade, width=STROKE - 4, fill=BLACK)


def draw_single_leg(draw, hip, knee, ankle, foot_dir=1.0, width=9):
    """Dibuja una pata larga y fina con articulacion trasera (tarso) y deditos."""
    # Pequeno manguito plumado arriba en la union con la panza
    cuff = [
        (hip[0] - 3.5, hip[1] - 1.5),
        (hip[0] + 3.5, hip[1] - 1.5),
        (hip[0] + 1.8, hip[1] + 5.0),
        (hip[0] - 1.8, hip[1] + 5.0),
    ]
    draw.polygon([sc(x, y) for x, y in cuff], fill=WHITE)
    draw_thick_polyline(draw, [cuff[0], cuff[3]], width=STROKE - 3, fill=BLACK)
    draw_thick_polyline(draw, [cuff[1], cuff[2]], width=STROKE - 3, fill=BLACK)

    # Caña larga y fina
    leg_pts = [(hip[0], hip[1] + 3.5), knee, ankle]
    draw_thick_polyline(draw, leg_pts, width=width, fill=BLACK)
    # Articulacion sutil en el talon
    kx, ky = sc(*knee)
    kr = int(width * 0.62)
    draw.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], fill=BLACK)

    # Deditos apoyados sobre el pastito
    draw_thick_polyline(draw, [ankle, (ankle[0] + 7.5 * foot_dir, ankle[1] + 0.8)], width=width - 1, fill=BLACK)
    draw_thick_polyline(draw, [ankle, (ankle[0] + 5.5 * foot_dir, ankle[1] - 1.2)], width=width - 2, fill=BLACK)
    draw_thick_polyline(draw, [ankle, (ankle[0] - 4.0 * foot_dir, ankle[1] + 0.5)], width=width - 2, fill=BLACK)


def draw_legs(draw, base_y=117.5, alert=False):
    """Dibuja ambas patas largas y finas del tero."""
    if not alert:
        # Pata trasera (izquierda/atras)
        draw_single_leg(draw, hip=(63, 83), knee=(58, 99), ankle=(62, base_y - 1.5), width=9)
        # Pata delantera (derecha/cercana)
        draw_single_leg(draw, hip=(78, 84), knee=(73, 100), ankle=(78, base_y), width=9)
    else:
        # Frame B: cuerpo apenas mas erguido, pata trasera firme y delantera dando pasito de alerta
        draw_single_leg(draw, hip=(62, 81), knee=(57, 98), ankle=(61, base_y - 1.5), width=9)
        draw_single_leg(draw, hip=(77, 81), knee=(74, 96), ankle=(82, base_y - 3.5), width=9)


def draw_crest(draw, nape_pt, alert=False):
    """Dibuja el caracteristico copete fino (plumita larga) saliendo hacia atras desde la nuca."""
    nx, ny = nape_pt
    if not alert:
        # Plumita principal larga y fina hacia atras-arriba con leve caida elegante
        top_c = cubic_bezier((nx + 1, ny - 2), (nx - 10, ny - 9), (nx - 22, ny - 12), (nx - 32, ny - 10), 16)
        bot_c = cubic_bezier((nx - 32, ny - 10), (nx - 21, ny - 9), (nx - 10, ny - 5), (nx, ny + 1), 16)
        # Plumita secundaria cortita paralela en la base
        sub = cubic_bezier((nx, ny + 0.5), (nx - 8, ny - 3), (nx - 15, ny - 4), (nx - 21, ny - 3), 12)
    else:
        # En alerta, el copete fino se levanta un poco mas arriba
        top_c = cubic_bezier((nx + 1, ny - 2), (nx - 9, ny - 12), (nx - 20, ny - 17), (nx - 30, ny - 17), 16)
        bot_c = cubic_bezier((nx - 30, ny - 17), (nx - 19, ny - 14), (nx - 9, ny - 8), (nx, ny + 1), 16)
        sub = cubic_bezier((nx, ny + 0.5), (nx - 7, ny - 5), (nx - 14, ny - 8), (nx - 20, ny - 8), 12)

    poly = [sc(x, y) for x, y in (top_c + bot_c)]
    draw.polygon(poly, fill=BLACK)
    draw_thick_polyline(draw, top_c, width=6, fill=BLACK)
    draw_thick_polyline(draw, sub, width=6, fill=BLACK)


def draw_beak(draw, head_x, head_y, open_beak=False):
    """Dibuja el pico recto caracteristico (Frame A) o abierto hacia arriba en alerta (Frame B)."""
    if not open_beak:
        # Pico recto estilizado apuntando horizontalmente a la derecha
        bx0, by0 = head_x + 11.0, head_y - 2.4
        tip_x, tip_y = head_x + 32.0, head_y + 1.0
        bx1, by1 = head_x + 10.5, head_y + 4.8

        beak_poly = [(bx0, by0), (tip_x, tip_y), (bx1, by1)]
        draw.polygon([sc(x, y) for x, y in beak_poly], fill=WHITE)
        # Puntita negra del pico (ultimo tercio, tipico del tero)
        tip_black = [
            (bx0 + (tip_x - bx0) * 0.72, by0 + (tip_y - by0) * 0.72),
            (tip_x, tip_y),
            (bx1 + (tip_x - bx1) * 0.72, by1 + (tip_y - by1) * 0.72),
        ]
        draw.polygon([sc(x, y) for x, y in tip_black], fill=BLACK)

        draw_thick_polyline(draw, [beak_poly[0], beak_poly[1], beak_poly[2]], width=STROKE - 2, fill=BLACK)
        # Linea media del pico recto
        draw_thick_polyline(draw, [(bx0 - 0.5, (by0 + by1) * 0.5), (tip_x - 2, tip_y)], width=STROKE - 5, fill=BLACK)
    else:
        # Frame B: pico recto abierto e inclinado hacia arriba en alerta
        mouth_cx = (head_x + 10.0, head_y + 1.8)
        up_base = (head_x + 10.5, head_y - 2.6)
        up_tip = (head_x + 28.0, head_y - 11.0)
        low_base = (head_x + 8.5, head_y + 5.0)
        low_tip = (head_x + 29.5, head_y + 2.2)

        # Interior negro de la boca bien abierto en V gritando
        interior = [up_base, up_tip, mouth_cx, low_tip, low_base]
        draw.polygon([sc(x, y) for x, y in interior], fill=BLACK)

        # Mandibula superior (contorno nitido e interior blanco para leer bien la abertura)
        upper_poly = [up_base, up_tip, mouth_cx]
        draw.polygon([sc(x, y) for x, y in upper_poly], fill=WHITE)
        up_tip_blk = [
            (up_base[0] + (up_tip[0] - up_base[0]) * 0.75, up_base[1] + (up_tip[1] - up_base[1]) * 0.75),
            up_tip,
            (mouth_cx[0] + (up_tip[0] - mouth_cx[0]) * 0.75, mouth_cx[1] + (up_tip[1] - mouth_cx[1]) * 0.75),
        ]
        draw.polygon([sc(x, y) for x, y in up_tip_blk], fill=BLACK)
        draw_thick_polyline(draw, [up_base, up_tip, mouth_cx], width=STROKE - 3, fill=BLACK)

        # Mandibula inferior
        lower_poly = [mouth_cx, low_tip, low_base]
        draw.polygon([sc(x, y) for x, y in lower_poly], fill=WHITE)
        low_tip_blk = [
            (mouth_cx[0] + (low_tip[0] - mouth_cx[0]) * 0.75, mouth_cx[1] + (low_tip[1] - mouth_cx[1]) * 0.75),
            low_tip,
            (low_base[0] + (low_tip[0] - low_base[0]) * 0.75, low_base[1] + (low_tip[1] - low_base[1]) * 0.75),
        ]
        draw.polygon([sc(x, y) for x, y in low_tip_blk], fill=BLACK)
        draw_thick_polyline(draw, [mouth_cx, low_tip, low_base], width=STROKE - 3, fill=BLACK)


def draw_wing_folded(draw, dy=0.0):
    """Dibuja el ala plegada sobre el costado del cuerpo (Frame A)."""
    wing_ctrl = [
        (46, 75 + dy),
        (43, 75 + dy),
        (50, 66 + dy),
        (65, 62 + dy),
        (76, 65 + dy),
        (77, 73 + dy),
        (68, 79 + dy),
        (52, 78 + dy),
        (43, 75 + dy),
        (50, 66 + dy),
    ]
    wing_pts = catmull_rom(wing_ctrl, steps_per_seg=12)
    draw.polygon([sc(x, y) for x, y in wing_pts], fill=WHITE)
    draw_thick_polyline(draw, wing_pts, width=STROKE, fill=BLACK)

    # Trazos limpios de plumas internas en el ala plegada
    draw_thick_polyline(draw, cubic_bezier((51, 73 + dy), (59, 71 + dy), (67, 70 + dy), (72, 70 + dy), 10),
                        width=STROKE - 4, fill=BLACK)
    draw_thick_polyline(draw, cubic_bezier((48, 76 + dy), (56, 75 + dy), (62, 75 + dy), (67, 74 + dy), 10),
                        width=STROKE - 5, fill=BLACK)


def draw_wing_raised(draw):
    """Dibuja una ala levantada hacia arriba-izquierda en alerta (Frame B)."""
    # Silueta abierta del ala con 3 puntas suaves de plumas primarias hacia la izquierda
    wing_outer = (
        cubic_bezier((67, 63), (58, 46), (43, 31), (26, 29), 16)
        + cubic_bezier((26, 29), (22, 33), (25, 39), (32, 41), 8)
        + cubic_bezier((32, 41), (24, 42), (24, 48), (33, 50), 8)
        + cubic_bezier((33, 50), (28, 53), (31, 59), (41, 59), 8)
        + cubic_bezier((41, 59), (47, 63), (56, 67), (64, 68), 10)
    )
    draw.polygon([sc(x, y) for x, y in wing_outer], fill=WHITE)
    draw_thick_polyline(draw, wing_outer, width=STROKE, fill=BLACK)

    # Nervaduras de plumas desplegadas hacia las puntas
    draw_thick_polyline(draw, cubic_bezier((58, 60), (49, 48), (39, 39), (30, 35), 10), width=STROKE - 4, fill=BLACK)
    draw_thick_polyline(draw, cubic_bezier((56, 62), (48, 54), (40, 48), (34, 45), 10), width=STROKE - 5, fill=BLACK)
    draw_thick_polyline(draw, cubic_bezier((55, 64), (49, 59), (44, 56), (39, 54), 10), width=STROKE - 5, fill=BLACK)

    # Rayitas dinamicas de movimiento alrededor del ala levantada (lejos del copete)
    draw_thick_polyline(draw, cubic_bezier((19, 32), (17, 38), (18, 45), (21, 50), 10), width=STROKE - 4, fill=BLACK)
    draw_thick_polyline(draw, cubic_bezier((14, 36), (13, 41), (14, 46), (16, 50), 10), width=STROKE - 5, fill=BLACK)


def draw_tero(draw, alert=False):
    """Dibuja el cuerpo completo del tero (silueta unificada, pechera negra, ojo, copete, pico y alas)."""
    # Desplazamientos para pose de alerta en Frame B (mas erguido)
    hx = 85.0 if not alert else 84.0
    hy = 44.0 if not alert else 40.5
    dy_body = 0.0 if not alert else -2.5

    # 1. Patas largas y finas (detras/debajo del cuerpo)
    draw_legs(draw, base_y=117.5, alert=alert)

    # 2. Copete fino saliendo hacia atras desde la nuca (detras de la cabeza)
    nape_pt = (hx - 9.5, hy - 5.5)
    draw_crest(draw, nape_pt, alert=alert)

    # 3. Silueta unificada de cola + lomo + cuello + cabeza + pecho + vientre
    # Construimos un contorno continuo suave Catmull-Rom para evitar costuras internas.
    tail_tip_top = (19.0, 81.5 + dy_body)
    tail_tip_bot = (24.0, 87.5 + dy_body)
    silhouette_ctrl = [
        (42.0, 79.0 + dy_body),     # guia cierre
        (24.0, 87.5 + dy_body),     # punta inferior cola
        (19.0, 81.5 + dy_body),     # punta superior cola
        (38.0, 72.0 + dy_body),     # rabadilla
        (54.0, 62.5 + dy_body),     # lomo
        (71.0, 55.0 + dy_body),     # base trasera del cuello
        (hx - 10.0, hy + 4.0),      # cuello atras
        (hx - 10.5, hy - 5.0),      # nuca
        (hx - 2.0, hy - 11.5),      # coronilla
        (hx + 8.0, hy - 8.5),       # frente
        (hx + 12.0, hy - 1.5),      # zona superior pico
        (hx + 11.0, hy + 5.5),      # zona inferior pico / barbilla
        (hx + 8.5, hy + 10.5),      # garganta frontal
        (98.0, 63.0 + dy_body),     # pecho alto prominente
        (96.0, 76.0 + dy_body),     # pecho bajo
        (82.0, 84.5 + dy_body),     # vientre delantero
        (60.0, 84.5 + dy_body),     # vientre trasero
        (42.0, 79.0 + dy_body),     # base inferior cola
        tail_tip_bot,
        tail_tip_top,
    ]
    body_pts = catmull_rom(silhouette_ctrl, steps_per_seg=12)

    # Relleno blanco base de toda la silueta
    draw.polygon([sc(x, y) for x, y in body_pts], fill=WHITE)

    # 4. Banda negra en la punta de la cola (detalle natural del tero)
    tail_black = [
        (18.0, 80.0 + dy_body),
        (31.0, 74.0 + dy_body),
        (34.5, 83.0 + dy_body),
        (22.0, 89.0 + dy_body),
    ]
    # Recortamos al interior de la silueta usando un poligono bien ajustado a la cola
    tail_patch = [
        (29.5, 76.0 + dy_body),
        (19.5, 81.5 + dy_body),
        (24.0, 87.2 + dy_body),
        (33.5, 83.2 + dy_body),
    ]
    draw.polygon([sc(x, y) for x, y in tail_patch], fill=BLACK)

    # 5. Pechera negra marcada en el pecho (y corbatita sutil desde la garganta)
    # Se dibuja ANTES del contorno exterior negro para que el borde del pecho quede impecable.
    chest_left_curve = cubic_bezier(
        (hx + 5.5, hy + 10.0),
        (79.0, 58.0 + dy_body),
        (76.5, 69.0 + dy_body),
        (84.5, 83.8 + dy_body),
        steps=16,
    )
    chest_right_edge = [
        (97.0, 76.5 + dy_body),
        (99.5, 63.0 + dy_body),
        (hx + 9.0, hy + 10.5),
        (hx + 8.0, hy + 6.5),
        (hx + 5.0, hy + 6.5),
    ]
    bib_poly = chest_left_curve + chest_right_edge
    draw.polygon([sc(x, y) for x, y in bib_poly], fill=BLACK)

    # 6. Contorno exterior continuo (dejando limpia la zona del pico)
    # Tramo 1: desde barbilla/pecho abajo por vientre, cola, espalda y cabeza hasta la base superior del pico
    outline_pts = catmull_rom([
        (hx + 11.0, hy + 5.5),
        (hx + 10.0, hy + 4.5),
        (hx + 8.5, hy + 10.5),
        (98.0, 63.0 + dy_body),
        (96.0, 76.0 + dy_body),
        (82.0, 84.5 + dy_body),
        (60.0, 84.5 + dy_body),
        (42.0, 79.0 + dy_body),
        (24.5, 87.3 + dy_body),
        (24.0, 87.5 + dy_body),
    ], steps_per_seg=12)
    draw_thick_polyline(draw, outline_pts, width=STROKE, fill=BLACK)

    # Punta afilada de la cola
    draw_thick_polyline(draw, [(24.0, 87.5 + dy_body), (19.0, 81.5 + dy_body), (38.0, 72.0 + dy_body)],
                        width=STROKE, fill=BLACK)

    # Tramo 2: lomo, cuello trasero, cabeza hasta frente (base superior del pico)
    back_head_pts = catmull_rom([
        (34.0, 74.0 + dy_body),
        (38.0, 72.0 + dy_body),
        (54.0, 62.5 + dy_body),
        (71.0, 55.0 + dy_body),
        (hx - 10.0, hy + 4.0),
        (hx - 10.5, hy - 5.0),
        (hx - 2.0, hy - 11.5),
        (hx + 8.0, hy - 8.5),
        (hx + 12.0, hy - 1.5),
        (hx + 12.5, hy - 0.5),
    ], steps_per_seg=12)
    draw_thick_polyline(draw, back_head_pts, width=STROKE, fill=BLACK)

    # 7. Ojo expresivo con brillo
    ex, ey = hx + 2.5, hy - 2.0
    er = 3.9
    draw.ellipse([sc(ex - er, ey - er)[0], sc(ex - er, ey - er)[1],
                  sc(ex + er, ey + er)[0], sc(ex + er, ey + er)[1]], fill=BLACK)
    # Brillito blanco en el ojo
    draw.ellipse([sc(ex - 2.1, ey - 2.2)[0], sc(ex - 2.1, ey - 2.2)[1],
                  sc(ex + 0.3, ey + 0.2)[0], sc(ex + 0.3, ey + 0.2)[1]], fill=WHITE)

    # 8. Pico (Frame A recto, Frame B abierto hacia arriba en alerta)
    draw_beak(draw, hx, hy, open_beak=alert)

    # 9. Ala (Frame A plegada sobre el costado, Frame B levantada en alerta)
    if not alert:
        draw_wing_folded(draw, dy=dy_body)
    else:
        draw_wing_raised(draw)


def draw_speech_bubble(draw, text="¡TERO TERO!"):
    """Dibuja la burbuja de onomatopeya arriba a la derecha (Frame B)."""
    bx1, by1 = 79 * SCALE, 2 * SCALE
    bx2, by2 = 165 * SCALE, 25 * SCALE

    # Colita apuntando hacia la cabeza/pico del tero sin tocarlo
    tail = [
        (104 * SCALE, 23 * SCALE),
        (98 * SCALE, 30 * SCALE),
        (114 * SCALE, 24 * SCALE),
    ]
    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=8 * SCALE, fill=WHITE, outline=BLACK, width=STROKE - 2)
    draw.polygon(tail, fill=WHITE)
    draw.line([tail[0], tail[1]], fill=BLACK, width=STROKE - 3, joint="curve")
    draw.line([tail[1], tail[2]], fill=BLACK, width=STROKE - 3, joint="curve")
    # Tapar el tramo de borde inferior dentro de la base de la colita
    draw.polygon([
        (105 * SCALE, 21 * SCALE),
        (100 * SCALE, 27 * SCALE),
        (113 * SCALE, 22 * SCALE),
    ], fill=WHITE)

    font = get_font(11 * SCALE)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (bx1 + bx2 - tw) // 2 - bbox[0]
    ty = (by1 + by2 - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=BLACK, font=font)


def finalize_1bit(img_high):
    """Reduce 4x a 168x128 y aplica umbral estricto >127 para 1-bit puro."""
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: 255 if p > 127 else 0)


def main():
    project_root = Path(__file__).resolve().parents[2]
    out_dir = project_root / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Frame A: Tero estilizado parado sobre pastito
    img_a = Image.new("L", (SW, SH), WHITE)
    draw_a = ImageDraw.Draw(img_a)
    draw_grass(draw_a, base_y=118.0)
    draw_tero(draw_a, alert=False)
    path_a = out_dir / "tero_a.png"
    finalize_1bit(img_a).save(path_a)

    # Frame B: Pico abierto hacia arriba en alerta, una ala levantada y burbuja ¡TERO TERO!
    img_b = Image.new("L", (SW, SH), WHITE)
    draw_b = ImageDraw.Draw(img_b)
    draw_grass(draw_b, base_y=118.0)
    draw_tero(draw_b, alert=True)
    draw_speech_bubble(draw_b, "¡TERO TERO!")
    path_b = out_dir / "tero_b.png"
    finalize_1bit(img_b).save(path_b)

    for p in (path_a, path_b):
        im = Image.open(p)
        colors = set(im.get_flattened_data())
        assert im.size == (WIDTH, HEIGHT), f"{p} tamano invalido: {im.size}"
        assert colors <= {0, 255}, f"{p} contiene grises: {colors}"
        print(f"OK: {p} ({im.size}, colores={sorted(colors)})")


if __name__ == "__main__":
    main()
