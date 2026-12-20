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


def catmull_rom(points, steps_per_seg=14, closed=False):
    """Interpola una curva suave Catmull-Rom (abierta o cerrada)."""
    if len(points) < 3:
        return points
    if closed:
        pts = [points[-1]] + list(points) + [points[0], points[1]]
    else:
        if len(points) < 4:
            return points
        pts = list(points)

    out = []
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
    out.append(pts[-2])
    return out


def draw_thick_curve(draw, pts, width=STROKE, fill=0):
    """Dibuja una polilinea gruesa con extremos y uniones redondeadas."""
    spts = [sc(x, y) for x, y in pts]
    draw.line(spts, fill=fill, width=width, joint="curve")
    r = width // 2
    for sx, sy in spts:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def draw_leaf(draw, base, tip, ctrl_a, ctrl_b):
    """Dibuja una hojita blanca con contorno negro y nervadura central."""
    upper = catmull_rom([base, base, ctrl_a, tip, tip], steps_per_seg=12)
    lower = catmull_rom([tip, tip, ctrl_b, base, base], steps_per_seg=12)
    poly = upper + lower[1:]
    draw.polygon([sc(x, y) for x, y in poly], fill=255)
    draw_thick_curve(draw, poly, width=STROKE - 1, fill=0)

    mid_x = base[0] * 0.45 + tip[0] * 0.55
    mid_y = base[1] * 0.45 + tip[1] * 0.55
    vein_end = (base[0] * 0.25 + tip[0] * 0.75, base[1] * 0.25 + tip[1] * 0.75)
    draw_thick_curve(draw, [base, (mid_x, mid_y), vein_end], width=STROKE - 6, fill=0)


def draw_branch(draw):
    """Dibuja una ramita limpia con brote izquierdo sin costura y dos hojitas a la derecha."""
    # Contorno superior izquierdo hasta la bifurcacion del brote, brote, y continuacion superior
    top_left = catmull_rom([(10, 100), (12, 100), (22, 99), (24, 99)], steps_per_seg=6)
    stub_outer = [(23, 99), (13, 91), (16, 88.5), (29, 97.5)]
    top_main = catmull_rom(
        [(28, 97.5), (29, 97.5), (56, 95.5), (88, 94.5), (120, 93), (144, 90.5), (146, 90.5)],
        steps_per_seg=10,
    )
    bot_main = catmull_rom(
        [(146, 96), (144, 96), (118, 99.5), (84, 101.5), (48, 103.5), (12, 107.5), (10, 107.5)],
        steps_per_seg=10,
    )

    branch_poly = top_left + stub_outer[1:] + top_main + [(148.5, 93)] + bot_main + [(9.5, 103.8)]
    draw.polygon([sc(x, y) for x, y in branch_poly], fill=255)
    draw_thick_curve(draw, branch_poly + [branch_poly[0]], width=STROKE - 1, fill=0)

    # Dos hojitas en el extremo derecho
    draw_leaf(draw, base=(123, 93), tip=(147, 74), ctrl_a=(130, 78), ctrl_b=(141, 88))
    draw_leaf(draw, base=(132, 97), tip=(154, 109), ctrl_a=(147, 97), ctrl_b=(139, 110))


def draw_legs(draw):
    """Dibuja las dos patitas finas posadas sobre la ramita con deditos abrazando el borde."""
    leg_positions = [(61, 84, 63, 95), (76, 84, 78, 95)]
    for hip_x, hip_y, foot_x, foot_y in leg_positions:
        # Tarso fino
        draw_thick_curve(draw, [(hip_x, hip_y), (foot_x, foot_y)], width=STROKE - 4, fill=0)
        # Deditos abrazando el borde superior de la rama sin despegarse
        draw_thick_curve(
            draw,
            [(foot_x, foot_y), (foot_x + 3.2, foot_y + 0.8), (foot_x + 4.2, foot_y + 2.0)],
            width=STROKE - 4,
            fill=0,
        )
        draw_thick_curve(
            draw,
            [(foot_x, foot_y), (foot_x - 3.0, foot_y + 0.8), (foot_x - 3.6, foot_y + 1.9)],
            width=STROKE - 4,
            fill=0,
        )


def draw_sparrow_body(draw, open_beak=False):
    """Dibuja el cuerpo regordete, cola corta hacia arriba, cabeza redonda, ojo, pico y babero."""
    # 1. Silueta unificada (cola + lomo + cabeza + pecho + panza) rellena de blanco
    tail_outer = [(45, 67), (22, 52), (26, 58), (22, 63), (45, 76)]
    back_head = catmull_rom(
        [
            (43, 68),
            (45, 67),
            (52, 59),
            (57, 50),
            (58, 38),
            (65, 28),
            (77, 25),
            (89, 28),
            (94, 36),
            (94.5, 41),
            (94.5, 43),
        ],
        steps_per_seg=12,
    )
    chest_belly = catmull_rom(
        [
            (94.5, 48),
            (94.5, 50),
            (95, 59),
            (93, 70),
            (86, 80),
            (74, 86),
            (59, 86),
            (48, 80),
            (45, 76),
            (43, 74),
        ],
        steps_per_seg=12,
    )

    ordered_poly = [(45, 67)] + back_head + chest_belly + [(45, 76), (22, 63), (26, 58), (22, 52)]
    draw.polygon([sc(x, y) for x, y in ordered_poly], fill=255)

    # Contornos exteriores limpios
    draw_thick_curve(draw, tail_outer, width=STROKE, fill=0)
    draw_thick_curve(draw, back_head, width=STROKE, fill=0)
    draw_thick_curve(draw, chest_belly, width=STROKE, fill=0)

    # Linea interna sutil de pluma en la cola
    draw_thick_curve(draw, [(39, 66), (26, 58)], width=STROKE - 5, fill=0)

    # 2. Mancha / babero negro caracteristico en garganta y pecho
    bib_ctrl = [
        (87, 50),
        (94.5, 50),
        (95, 59),
        (92, 69),
        (87, 71),
        (83.5, 68),
        (79.5, 68),
        (78, 63),
        (80, 57),
        (84, 52),
    ]
    bib_pts = catmull_rom(bib_ctrl, steps_per_seg=10, closed=True)
    draw.polygon([sc(x, y) for x, y in bib_pts], fill=0)

    # 3. Ojo grande expresivo con brillo blanco
    eye_cx, eye_cy, eye_r = 83.5, 40.0, 5.1 * SCALE
    ex, ey = sc(eye_cx, eye_cy)
    draw.ellipse([ex - eye_r, ey - eye_r, ex + eye_r, ey + eye_r], fill=0)
    br = 2.0 * SCALE
    bx, by = sc(eye_cx - 1.7, eye_cy - 1.7)
    draw.ellipse([bx - br, by - br, bx + br, by + br], fill=255)

    # 4. Pico conico corto
    if not open_beak:
        beak_poly = [(94, 40.5), (109, 44.5), (94, 49.5)]
        draw.polygon([sc(x, y) for x, y in beak_poly], fill=255)
        draw_thick_curve(
            draw,
            [(94, 40.5), (109, 44.5), (94, 49.5), (94, 40.5)],
            width=STROKE - 1,
            fill=0,
        )
        draw_thick_curve(draw, [(94.5, 45.0), (108, 44.5)], width=STROKE - 4, fill=0)
    else:
        # Interior de la boca abierta cantando
        mouth_inner = [(94, 41), (109.5, 38.5), (103, 45), (108.5, 51.5), (94, 49.5)]
        draw.polygon([sc(x, y) for x, y in mouth_inner], fill=0)
        # Lenguita blanca nitida adentro
        tx1, ty1 = sc(96.0, 45.5)
        tx2, ty2 = sc(102.5, 49.2)
        draw.ellipse([tx1, ty1, tx2, ty2], fill=255)

        # Mandibula superior (inclinada hacia arriba)
        upper_beak = [(94, 40.5), (110.5, 38), (94.5, 44.8)]
        draw.polygon([sc(x, y) for x, y in upper_beak], fill=255)
        draw_thick_curve(
            draw,
            [(94, 40.5), (110.5, 38), (94.5, 44.8), (94, 40.5)],
            width=STROKE - 1,
            fill=0,
        )

        # Mandibula inferior (inclinada hacia abajo, unida en comisura)
        lower_beak = [(94.5, 44.8), (109.5, 52), (94, 49.5)]
        draw.polygon([sc(x, y) for x, y in lower_beak], fill=255)
        draw_thick_curve(
            draw,
            [(94.5, 44.8), (109.5, 52), (94, 49.5), (94.5, 44.8)],
            width=STROKE - 1,
            fill=0,
        )


def draw_wing_folded(draw):
    """Dibuja el ala plegada sobre el costado, marcada con 2 plumitas (Frame A)."""
    wing_ctrl = [
        (72, 60),
        (74, 65),
        (71, 72),
        (60, 78),
        (46, 74),
        (42, 70),
        (46, 65),
        (58, 59),
        (69, 59),
    ]
    wing_pts = catmull_rom(wing_ctrl, steps_per_seg=12, closed=True)
    draw.polygon([sc(x, y) for x, y in wing_pts], fill=255)
    draw_thick_curve(draw, wing_pts, width=STROKE - 1, fill=0)

    # Dos plumitas marcadas dentro del ala
    feather1 = catmull_rom([(62, 63.5), (62, 63.5), (54, 66), (46, 67), (46, 67)], steps_per_seg=8)
    feather2 = catmull_rom([(65, 69.5), (65, 69.5), (57, 72), (49, 73), (49, 73)], steps_per_seg=8)
    draw_thick_curve(draw, feather1, width=STROKE - 4, fill=0)
    draw_thick_curve(draw, feather2, width=STROKE - 4, fill=0)


def draw_wing_lifted(draw):
    """Dibuja el ala levemente levantada con 2 plumitas y trazos de movimiento (Frame B)."""
    wing_ctrl = [
        (72, 61),
        (72, 67),
        (64, 70),
        (51, 65),
        (41, 56),
        (40, 48),
        (47, 46),
        (60, 50),
        (69, 57),
    ]
    wing_pts = catmull_rom(wing_ctrl, steps_per_seg=12, closed=True)
    draw.polygon([sc(x, y) for x, y in wing_pts], fill=255)
    draw_thick_curve(draw, wing_pts, width=STROKE - 1, fill=0)

    # Dos plumitas marcadas en el ala levantada
    feather1 = catmull_rom([(61, 58), (61, 58), (53, 54), (45, 50), (45, 50)], steps_per_seg=8)
    feather2 = catmull_rom([(64, 64), (64, 64), (55, 60), (47, 56), (47, 56)], steps_per_seg=8)
    draw_thick_curve(draw, feather1, width=STROKE - 4, fill=0)
    draw_thick_curve(draw, feather2, width=STROKE - 4, fill=0)

    # Rayita de movimiento limpia encima del ala sin tocar la cabeza
    motion = catmull_rom([(39, 41), (39, 41), (45, 39.5), (51, 41), (51, 41)], steps_per_seg=8)
    draw_thick_curve(draw, motion, width=STROKE - 5, fill=0)


def draw_music_note(draw, cx, cy, scale_factor=1.0):
    """Dibuja una nota musical (corchea) nitida en 1-bit."""
    rx = 2.8 * scale_factor * SCALE
    ry = 2.1 * scale_factor * SCALE
    hx, hy = sc(cx, cy)
    draw.ellipse([hx - rx, hy - ry, hx + rx, hy + ry], fill=0)

    stem_x = cx + 2.2 * scale_factor
    stem_top_y = cy - 9.0 * scale_factor
    draw_thick_curve(
        draw,
        [(stem_x, cy), (stem_x, stem_top_y)],
        width=max(6, int((STROKE - 5) * scale_factor)),
        fill=0,
    )
    flag_pts = [
        (stem_x, stem_top_y),
        (stem_x + 4.0 * scale_factor, stem_top_y + 2.4 * scale_factor),
        (stem_x + 3.2 * scale_factor, stem_top_y + 5.2 * scale_factor),
    ]
    draw_thick_curve(
        draw,
        flag_pts,
        width=max(6, int((STROKE - 5) * scale_factor)),
        fill=0,
    )


def draw_speech_bubble(draw):
    """Dibuja la burbuja de onomatopeya '¡PÍO PÍO!' arriba a la derecha."""
    bx1, by1 = 97 * SCALE, 3 * SCALE
    bx2, by2 = 164 * SCALE, 27 * SCALE

    tail = [
        (117 * SCALE, 26 * SCALE),
        (114 * SCALE, 33 * SCALE),
        (127 * SCALE, 26 * SCALE),
    ]
    draw.polygon(tail, fill=255)
    draw.line([tail[0], tail[1]], fill=0, width=STROKE - 2)
    draw.line([tail[1], tail[2]], fill=0, width=STROKE - 2)

    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=9 * SCALE, fill=255, outline=0, width=STROKE - 1)
    # Tapa blanca sobre el borde inferior en la union de la colita
    draw.polygon(
        [
            (118 * SCALE, 23 * SCALE),
            (115 * SCALE, 30 * SCALE),
            (126 * SCALE, 23 * SCALE),
        ],
        fill=255,
    )

    font = get_font(11 * SCALE)
    text = "¡PÍO PÍO!"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (bx1 + bx2 - tw) // 2 - bbox[0]
    ty = (by1 + by2 - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=0, font=font)


def finalize_1bit(img_high):
    """Reduce a 168x128 y aplica umbral 1-bit puro (0/255)."""
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: 255 if p > 127 else 0)


def main():
    project_root = Path(__file__).resolve().parents[2]
    out_dir = project_root / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Frame A: posado tranquilo sobre la ramita
    img_a = Image.new("L", (SW, SH), 255)
    draw_a = ImageDraw.Draw(img_a)
    draw_branch(draw_a)
    draw_legs(draw_a)
    draw_sparrow_body(draw_a, open_beak=False)
    draw_wing_folded(draw_a)
    path_a = out_dir / "gorrion_a.png"
    finalize_1bit(img_a).save(path_a)

    # Frame B: cantando ¡PÍO PÍO! con pico abierto y ala levemente levantada
    img_b = Image.new("L", (SW, SH), 255)
    draw_b = ImageDraw.Draw(img_b)
    draw_branch(draw_b)
    draw_legs(draw_b)
    draw_sparrow_body(draw_b, open_beak=True)
    draw_wing_lifted(draw_b)
    draw_speech_bubble(draw_b)
    draw_music_note(draw_b, cx=127, cy=50, scale_factor=0.95)
    draw_music_note(draw_b, cx=144, cy=42, scale_factor=0.85)
    path_b = out_dir / "gorrion_b.png"
    finalize_1bit(img_b).save(path_b)

    print(f"Generados: {path_a} y {path_b}")


if __name__ == "__main__":
    main()
