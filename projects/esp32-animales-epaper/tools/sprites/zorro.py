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


def quadratic_bezier(p0, p1, p2, steps=20):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def cubic_bezier(p0, p1, p2, p3, steps=24):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def rotate_point(pt, origin, angle_deg):
    """Rota un punto alrededor de origin en grados (negativo = hacia arriba-izquierda)."""
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    dx = pt[0] - origin[0]
    dy = pt[1] - origin[1]
    return (
        origin[0] + dx * cos_a - dy * sin_a,
        origin[1] + dx * sin_a + dy * cos_a,
    )


def rotate_points(pts, origin, angle_deg):
    if angle_deg == 0:
        return list(pts)
    return [rotate_point(p, origin, angle_deg) for p in pts]


def draw_thick_polyline(draw, pts, width=STROKE, fill=BLACK):
    """Dibuja una polilinea gruesa con extremos y uniones redondeadas."""
    spts = [sc(x, y) for x, y in pts]
    draw.line(spts, fill=fill, width=width, joint="curve")
    r = width / 2.0
    for sx, sy in (spts[0], spts[-1]):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def draw_filled_closed_curve(draw, pts, fill=WHITE, outline=BLACK, width=STROKE):
    """Rellena un poligono suave y dibuja su contorno grueso redondeado."""
    spts = [sc(x, y) for x, y in pts]
    if fill is not None:
        draw.polygon(spts, fill=fill)
    if outline is not None:
        draw.line(spts + [spts[0]], fill=outline, width=width, joint="curve")
        r = width / 2.0
        for sx, sy in spts[::max(1, len(spts) // 18)]:
            draw.ellipse([sx - r * 0.42, sy - r * 0.42, sx + r * 0.42, sy + r * 0.42], fill=outline)


def draw_tail(draw, raised=False):
    """Cola larga y esponjosa curvada hacia arriba con punta blanca bien diferenciada."""
    if not raised:
        outer = (
            cubic_bezier((54, 106), (33, 115), (14, 102), (12, 79), steps=22)
            + cubic_bezier((12, 79), (10, 60), (20, 42), (38, 37), steps=22)
        )
        inner = (
            cubic_bezier((38, 37), (42, 48), (38, 63), (35, 78), steps=18)
            + cubic_bezier((35, 78), (33, 90), (42, 96), (55, 95), steps=16)
        )
        zigzag = [(13, 63), (20, 59), (24, 65), (30, 59), (36, 64)]
        dark_poly = (
            cubic_bezier((54, 106), (33, 115), (14, 102), (12, 79), steps=18)
            + cubic_bezier((12, 79), (11, 72), (12, 67), (13, 63), steps=8)
            + zigzag
            + cubic_bezier((36, 64), (36, 68), (35, 73), (35, 78), steps=8)
            + cubic_bezier((35, 78), (33, 90), (42, 96), (55, 95), steps=14)
        )
        white_tip_poly = (
            cubic_bezier((13, 63), (16, 51), (25, 40), (38, 37), steps=16)
            + cubic_bezier((38, 37), (42, 47), (39, 57), (36, 64), steps=14)
            + list(reversed(zigzag))
        )
        fur_lines = [
            cubic_bezier((47, 102), (30, 105), (21, 93), (20, 78), steps=14),
            cubic_bezier((28, 84), (27, 77), (27, 71), (29, 66), steps=10),
        ]
    else:
        outer = (
            cubic_bezier((54, 103), (33, 108), (15, 93), (13, 69), steps=22)
            + cubic_bezier((13, 69), (12, 49), (21, 33), (36, 27), steps=22)
        )
        inner = (
            cubic_bezier((36, 27), (41, 38), (38, 53), (36, 69), steps=18)
            + cubic_bezier((36, 69), (35, 83), (43, 91), (55, 92), steps=16)
        )
        zigzag = [(14, 54), (21, 50), (24, 56), (31, 50), (37, 55)]
        dark_poly = (
            cubic_bezier((54, 103), (33, 108), (15, 93), (13, 69), steps=18)
            + cubic_bezier((13, 69), (13, 62), (13, 58), (14, 54), steps=8)
            + zigzag
            + cubic_bezier((37, 55), (37, 60), (36, 65), (36, 69), steps=8)
            + cubic_bezier((36, 69), (35, 83), (43, 91), (55, 92), steps=14)
        )
        white_tip_poly = (
            cubic_bezier((14, 54), (16, 42), (24, 31), (36, 27), steps=16)
            + cubic_bezier((36, 27), (41, 37), (39, 47), (37, 55), steps=14)
            + list(reversed(zigzag))
        )
        fur_lines = [
            cubic_bezier((47, 98), (30, 98), (22, 85), (22, 69), steps=14),
            cubic_bezier((29, 75), (28, 68), (29, 61), (31, 56), steps=10),
        ]

    full_poly = outer + inner
    draw.polygon([sc(x, y) for x, y in full_poly], fill=WHITE)
    draw.polygon([sc(x, y) for x, y in dark_poly], fill=BLACK)
    draw.polygon([sc(x, y) for x, y in white_tip_poly], fill=WHITE)

    for fl in fur_lines:
        draw_thick_polyline(draw, fl, width=7, fill=WHITE)

    draw_thick_polyline(draw, full_poly + [full_poly[0]], width=STROKE, fill=BLACK)
    draw_thick_polyline(draw, zigzag, width=8, fill=BLACK)

    if raised:
        # Lineas de movimiento suaves al costado izquierdo de la cola
        draw_thick_polyline(
            draw,
            cubic_bezier((7, 71), (6, 61), (8, 51), (11, 42), steps=10),
            width=8,
            fill=BLACK,
        )
        draw_thick_polyline(
            draw,
            cubic_bezier((12, 36), (16, 29), (21, 24), (28, 21), steps=10),
            width=8,
            fill=BLACK,
        )


def draw_body_and_paws(draw):
    """Dibuja cuerpo sentado 3/4 perfil: lomo oscuro, muslo doblado, pechera blanca y patitas juntas."""
    # 1. Silueta completa del torso sentado (borde derecho alineado con la patita delantera)
    body_poly = (
        cubic_bezier((67, 60), (55, 68), (50, 84), (52, 102), steps=18)
        + cubic_bezier((52, 102), (53, 111), (60, 115), (72, 115), steps=12)
        + [(91, 115)]
        + cubic_bezier((91, 115), (92, 101), (92, 85), (90, 73), steps=16)
        + cubic_bezier((90, 73), (88, 65), (86, 61), (83, 59), steps=10)
    )
    draw_filled_closed_curve(draw, body_poly, fill=WHITE, outline=BLACK, width=STROKE)

    # 2. Lomo oscuro en espalda y hombro (siguiendo exactamente la curva del muslo trasero)
    thigh_curve = cubic_bezier((52, 98), (56, 89), (66, 87), (72, 94), steps=14)
    lomo_poly = (
        cubic_bezier((67, 60), (55, 68), (50, 84), (52, 98), steps=16)
        + thigh_curve
        + cubic_bezier((72, 94), (75, 82), (75, 70), (74, 60), steps=12)
    )
    draw.polygon([sc(x, y) for x, y in lomo_poly], fill=BLACK)
    draw_thick_polyline(
        draw,
        cubic_bezier((67, 60), (55, 68), (50, 84), (52, 98), steps=16),
        width=STROKE,
        fill=BLACK,
    )

    # Muslo trasero doblado y patita trasera (blancos con contorno limpio)
    draw_thick_polyline(draw, thigh_curve, width=STROKE - 1, fill=BLACK)
    hind_paw = (
        cubic_bezier((58, 115), (58, 108), (68, 107), (72, 113), steps=12)
        + [(72, 115), (58, 115)]
    )
    draw_filled_closed_curve(draw, hind_paw, fill=WHITE, outline=BLACK, width=STROKE - 2)

    # 3. Patitas delanteras juntas y rectas al frente (x=73..91, y=85..115)
    # Limpiar zona superior para que nazcan suavemente de la pechera blanca
    draw.rectangle([sc(73, 82), sc(90, 96)], fill=WHITE)
    left_leg = [(73, 86), (73, 111)]
    right_leg = [(91, 86), (91, 111)]
    mid_div = [(82, 90), (82, 110)]

    draw_thick_polyline(draw, left_leg, width=STROKE - 1, fill=BLACK)
    draw_thick_polyline(draw, right_leg, width=STROKE - 1, fill=BLACK)
    draw_thick_polyline(draw, mid_div, width=STROKE - 2, fill=BLACK)

    # Dos patitas redondeadas juntas bien nitidas (interior blanco claro encima del suelo)
    for px in (77.2, 86.8):
        draw.ellipse(
            [sc(px - 5.2, 107.2), sc(px + 5.2, 115.8)],
            fill=WHITE,
            outline=BLACK,
            width=8,
        )
        # Un dedito corto sutil en el borde inferior para dejar el centro blanco limpio
        draw_thick_polyline(draw, [(px, 113.2), (px, 115.2)], width=5, fill=BLACK)

    # 4. Linea de suelo limpia separada debajo de las patitas
    draw_thick_polyline(draw, [(48, 118.5), (102, 118.5)], width=8, fill=BLACK)


def draw_ear(draw, base_left, tip, base_right, pivot, tilt_deg):
    """Dibuja una oreja grande triangular puntiaguda con interior marcado."""
    cx = (base_left[0] + base_right[0]) / 2.0
    cy = (base_left[1] + base_right[1]) / 2.0

    def lerp(p, target, t):
        return (p[0] + (target[0] - p[0]) * t, p[1] + (target[1] - p[1]) * t)

    outer = rotate_points(
        quadratic_bezier(base_left, lerp(base_left, tip, 0.55), tip, steps=10)
        + quadratic_bezier(tip, lerp(base_right, tip, 0.55), base_right, steps=10),
        pivot,
        tilt_deg,
    )
    draw_filled_closed_curve(draw, outer, fill=WHITE, outline=BLACK, width=STROKE)

    # Interior triangular marcado en negro
    in_l = lerp(base_left, (cx, cy), 0.34)
    in_r = lerp(base_right, (cx, cy), 0.34)
    in_tip = lerp((cx, cy), tip, 0.72)
    in_mid = lerp((cx, cy), tip, 0.16)
    inner = rotate_points([in_l, in_tip, in_r, in_mid], pivot, tilt_deg)
    draw.polygon([sc(x, y) for x, y in inner], fill=BLACK)


def draw_fox_head(draw, is_howling=False):
    """Dibuja cabeza en 3/4 perfil: orejas triangulares, mejillas blancas, frente oscura, hocico fino y ojo."""
    pivot = (74.0, 63.0)
    tilt = -21.0 if is_howling else 0.0

    def tr(pts):
        return rotate_points(pts, pivot, tilt)

    def tr_p(p):
        return rotate_point(p, pivot, tilt)

    # 1. Oreja lejana (detras de la cabeza)
    draw_ear(draw, base_left=(76, 33), tip=(90, 14), base_right=(90, 38), pivot=pivot, tilt_deg=tilt)

    # 2. Silueta de cabeza + hocico fino en punta + mejilla esponjosa (sin auto-interseccion)
    if not is_howling:
        head_outline = (
            cubic_bezier((60, 37), (67, 29), (83, 30), (93, 37), steps=14)
            + cubic_bezier((93, 37), (98, 41), (106, 44), (114, 46), steps=12)
            + cubic_bezier((114, 46), (117, 48), (115, 52), (109, 53), steps=8)
            + cubic_bezier((109, 53), (100, 55), (92, 59), (82, 61), steps=12)
            + cubic_bezier((82, 61), (68, 62), (57, 55), (57, 45), steps=14)
            + [(60, 37)]
        )
    else:
        jaw_drop = 26.0
        lower_tip = rotate_point((110, 52), (95, 52), jaw_drop)
        lower_mid = rotate_point((102, 54), (95, 52), jaw_drop * 0.72)
        head_outline = (
            cubic_bezier((60, 37), (67, 29), (83, 30), (93, 37), steps=14)
            + cubic_bezier((93, 37), (98, 41), (106, 44), (114, 46), steps=12)
            + cubic_bezier((114, 46), (116, 48), (114, 50), (104, 51), steps=8)
            + [(96, 52), lower_mid, lower_tip, (95, 59)]
            + cubic_bezier((95, 59), (88, 61), (82, 61), (76, 61), steps=10)
            + cubic_bezier((76, 61), (65, 61), (57, 55), (57, 45), steps=12)
            + [(60, 37)]
        )

    draw_filled_closed_curve(draw, tr(head_outline), fill=WHITE, outline=BLACK, width=STROKE)

    # 3. Patron de mejillas blancas separadas de la frente oscura
    # Curva en S estilizada que sube hacia los costados dejando mejillas amplias y blancas
    forehead_mask = (
        cubic_bezier((60, 37), (67, 29), (83, 30), (93, 37), steps=14)
        + cubic_bezier((93, 37), (98, 41), (104, 43), (108, 45), steps=10)
        + cubic_bezier((108, 45), (100, 47), (92, 48), (85, 49), steps=10)
        + cubic_bezier((85, 49), (74, 49), (66, 45), (58, 44), steps=12)
        + [(60, 37)]
    )
    draw.polygon([sc(x, y) for x, y in tr(forehead_mask)], fill=BLACK)
    cheek_divider = (
        cubic_bezier((58, 44), (66, 45), (74, 49), (85, 49), steps=12)
        + cubic_bezier((85, 49), (92, 48), (100, 47), (108, 45), steps=10)
    )
    draw_thick_polyline(draw, tr(cheek_divider), width=8, fill=BLACK)

    # Reafirmar contorno superior del craneo y puente del hocico
    draw_thick_polyline(
        draw,
        tr(
            cubic_bezier((60, 37), (67, 29), (83, 30), (93, 37), steps=14)
            + cubic_bezier((93, 37), (98, 41), (106, 44), (114, 46), steps=12)
        ),
        width=STROKE,
        fill=BLACK,
    )

    # 4. Boca: sonrisa amable (Frame A) o boca abierta aullando con lenguita (Frame B)
    if not is_howling:
        smile = cubic_bezier((101, 52), (106, 53.2), (110, 52.2), (113, 50.2), steps=10)
        draw_thick_polyline(draw, tr(smile), width=8, fill=BLACK)
    else:
        jaw_drop = 26.0
        lower_tip = rotate_point((110, 52), (95, 52), jaw_drop)
        mouth_cav = tr([(96, 51), (111, 50), lower_tip, (97, 58)])
        draw.polygon([sc(x, y) for x, y in mouth_cav], fill=BLACK)
        # Lenguita blanca alegre
        tongue_c = tr_p((103.5, 55.2))
        draw.ellipse(
            [sc(tongue_c[0] - 3.6, tongue_c[1] - 2.2), sc(tongue_c[0] + 3.6, tongue_c[1] + 2.2)],
            fill=WHITE,
        )
        draw_thick_polyline(draw, tr([(96, 51), (112, 49.5)]), width=9, fill=BLACK)
        draw_thick_polyline(draw, tr([(96, 58), lower_tip]), width=9, fill=BLACK)

    # 5. Naricita negra redonda bien nitida en la punta del hocico fino
    nc = tr_p((114.2, 46.8))
    nrx, nry = 3.6, 3.4
    draw.ellipse([sc(nc[0] - nrx, nc[1] - nry), sc(nc[0] + nrx, nc[1] + nry)], fill=BLACK)
    nb = tr_p((113.1, 45.7))
    draw.ellipse([sc(nb[0] - 1.0, nb[1] - 0.9), sc(nb[0] + 1.0, nb[1] + 0.9)], fill=WHITE)

    # 6. Ojo expresivo con brillo (aro blanco uniforme alrededor de la pupila)
    ec = tr_p((83.6, 41.2))
    erx, ery = 5.4, 5.6
    draw.ellipse([sc(ec[0] - erx, ec[1] - ery), sc(ec[0] + erx, ec[1] + ery)], fill=WHITE)
    pc = tr_p((84.0, 41.4))
    prx, pry = 3.4, 3.6
    draw.ellipse([sc(pc[0] - prx, pc[1] - pry), sc(pc[0] + prx, pc[1] + pry)], fill=BLACK)
    bc = tr_p((82.7, 39.8))
    draw.ellipse([sc(bc[0] - 1.4, bc[1] - 1.4), sc(bc[0] + 1.4, bc[1] + 1.4)], fill=WHITE)

    # 7. Oreja cercana grande y triangular (en primer plano sobre la corona)
    draw_ear(draw, base_left=(58, 38), tip=(60, 11), base_right=(74, 31), pivot=pivot, tilt_deg=tilt)


def draw_speech_bubble(draw):
    """Dibuja la burbuja de onomatopeya '¡YIP!' arriba a la derecha."""
    bx1, by1 = 111 * SCALE, 5 * SCALE
    bx2, by2 = 164 * SCALE, 32 * SCALE

    tail_pts = [(121, 31), (114, 38), (131, 31)]
    draw.polygon([sc(x, y) for x, y in tail_pts], fill=WHITE)
    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=10 * SCALE, fill=WHITE, outline=BLACK, width=STROKE - 1)
    draw_thick_polyline(draw, tail_pts, width=STROKE - 2, fill=BLACK)
    draw.polygon([sc(122, 29), sc(115.5, 36.2), sc(129.5, 29)], fill=WHITE)

    font = get_font(12 * SCALE)
    text = "¡YIP!"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (bx1 + bx2 - tw) // 2 - bbox[0]
    ty = (by1 + by2 - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=BLACK, font=font)


def finalize_1bit(img_high):
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: 255 if p > 127 else 0)


def main():
    root = Path(__file__).resolve().parents[2]
    out_dir = root / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    img_a = Image.new("L", (SW, SH), WHITE)
    draw_a = ImageDraw.Draw(img_a)
    draw_tail(draw_a, raised=False)
    draw_body_and_paws(draw_a)
    draw_fox_head(draw_a, is_howling=False)
    path_a = out_dir / "zorro_a.png"
    finalize_1bit(img_a).save(path_a)

    img_b = Image.new("L", (SW, SH), WHITE)
    draw_b = ImageDraw.Draw(img_b)
    draw_tail(draw_b, raised=True)
    draw_body_and_paws(draw_b)
    draw_fox_head(draw_b, is_howling=True)
    draw_speech_bubble(draw_b)
    path_b = out_dir / "zorro_b.png"
    finalize_1bit(img_b).save(path_b)

    print(f"Generados: {path_a} y {path_b}")


if __name__ == "__main__":
    main()
