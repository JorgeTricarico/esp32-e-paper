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

WHITE = 255
BLACK = 0


def sc(x: float, y: float) -> tuple[int, int]:
    """Escala coordenadas logicas (168x128) al lienzo supersampleado 4x."""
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
    ]
    for path in candidates:
        if os.path.exists(path):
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
    n = len(points)
    if n < 3:
        return points
    if closed:
        pts = [points[-1]] + list(points) + [points[0], points[1]]
        end_idx = len(pts) - 2
    else:
        pts = [points[0]] + list(points) + [points[-1]]
        end_idx = len(pts) - 2

    out: list[tuple[float, float]] = []
    for i in range(1, end_idx):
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
        out.append(points[-1])
    return out


def draw_thick_polyline(
    draw: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    width: int = STROKE,
    fill: int = BLACK,
    closed: bool = False,
) -> None:
    """Dibuja una polilinea gruesa con extremos y uniones redondeadas."""
    spts = [sc(x, y) for x, y in pts]
    if closed and len(spts) > 2:
        spts.append(spts[0])
    draw.line(spts, fill=fill, width=width, joint="curve")
    r = width // 2
    for sx, sy in (spts if closed else (spts[0], spts[-1])):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=fill)


def draw_night_sky(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja una lunita creciente pequena y estrellitas arriba a la izquierda."""
    # Lunita creciente construida por interseccion exacta de dos circulos
    mx, my, r_out = 21.0, 21.0, 9.2
    ix, iy, r_in = 26.2, 17.5, 7.6

    dx = ix - mx
    dy = iy - my
    d = math.hypot(dx, dy)
    a = (r_out * r_out - r_in * r_in + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r_out * r_out - a * a))
    px = mx + a * dx / d
    py = my + a * dy / d
    rx_off = -dy * (h / d)
    ry_off = dx * (h / d)

    p1 = (px + rx_off, py + ry_off)
    p2 = (px - rx_off, py - ry_off)

    ang_out_1 = math.atan2(p1[1] - my, p1[0] - mx)
    ang_out_2 = math.atan2(p2[1] - my, p2[0] - mx)
    if ang_out_2 < ang_out_1:
        ang_out_2 += 2 * math.pi
    # Elegimos el arco exterior largo (lado izquierdo/inferior)
    if (ang_out_2 - ang_out_1) < math.pi:
        ang_out_1, ang_out_2 = ang_out_2, ang_out_1 + 2 * math.pi

    outer_arc = []
    steps = 32
    for i in range(steps + 1):
        ang = ang_out_1 + (ang_out_2 - ang_out_1) * (i / steps)
        outer_arc.append((mx + r_out * math.cos(ang), my + r_out * math.sin(ang)))

    # Arco interior conectando el punto final de outer_arc de vuelta al inicial
    start_in = outer_arc[-1]
    end_in = outer_arc[0]
    ang_in_1 = math.atan2(start_in[1] - iy, start_in[0] - ix)
    ang_in_2 = math.atan2(end_in[1] - iy, end_in[0] - ix)
    # Tomamos el arco corto del circulo interior que pasa por el lado hacia (mx, my)
    diff = (ang_in_2 - ang_in_1 + math.pi) % (2 * math.pi) - math.pi
    inner_arc = []
    for i in range(1, steps):
        ang = ang_in_1 + diff * (i / steps)
        inner_arc.append((ix + r_in * math.cos(ang), iy + r_in * math.sin(ang)))

    crescent = outer_arc + inner_arc
    draw.polygon([sc(x, y) for x, y in crescent], fill=WHITE)
    draw_thick_polyline(draw, crescent, width=STROKE - 4, fill=BLACK, closed=True)

    # Dos estrellitas pequenas de noche (destellos de 4 puntas limpios)
    for sx, sy, sr in [(37.0, 12.0, 3.2), (11.0, 41.0, 2.5)]:
        draw.line([sc(sx - sr, sy), sc(sx + sr, sy)], fill=BLACK, width=6)
        draw.line([sc(sx, sy - sr), sc(sx, sy + sr)], fill=BLACK, width=6)
        draw.ellipse(sc_box(sx - 1.2, sy - 1.2, sx + 1.2, sy + 1.2), fill=BLACK)


def draw_leaf(
    draw: ImageDraw.ImageDraw,
    base_x: float,
    base_y: float,
    tip_x: float,
    tip_y: float,
    width: float = 4.6,
) -> None:
    """Dibuja una hojita limpia orientada desde base hacia tip."""
    vx = tip_x - base_x
    vy = tip_y - base_y
    length = math.hypot(vx, vy) or 1.0
    ux, uy = vx / length, vy / length
    nx, ny = -uy, ux

    mid1_x = base_x + vx * 0.42 + nx * width
    mid1_y = base_y + vy * 0.42 + ny * width
    mid2_x = base_x + vx * 0.42 - nx * width
    mid2_y = base_y + vy * 0.42 - ny * width

    pts = catmull_rom(
        [(base_x, base_y), (mid1_x, mid1_y), (tip_x, tip_y), (mid2_x, mid2_y)],
        steps_per_seg=10,
        closed=True,
    )
    draw.polygon([sc(x, y) for x, y in pts], fill=WHITE)
    draw_thick_polyline(draw, pts, width=STROKE - 4, fill=BLACK, closed=True)
    # Nervadura central corta
    draw.line(
        [sc(base_x + vx * 0.2, base_y + vy * 0.2), sc(base_x + vx * 0.72, base_y + vy * 0.72)],
        fill=BLACK,
        width=5,
    )


def draw_branch(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la rama de arbol sobre la que se posa la lechuza."""
    # Ramita secundaria izquierda y derecha con hojas bien visibles
    draw_thick_polyline(draw, [(31, 108), (22, 115)], width=STROKE - 4, fill=BLACK)
    draw_leaf(draw, 22, 115, 11, 116, width=4.0)

    draw_thick_polyline(draw, [(125, 100), (139, 90)], width=STROKE - 4, fill=BLACK)
    draw_leaf(draw, 139, 90, 154, 82, width=4.6)
    draw_leaf(draw, 133, 94, 128, 80, width=4.0)

    # Tronco principal de la rama (ligeramente curvo y natural)
    top_edge = catmull_rom(
        [(9, 103), (38, 100), (70, 99), (105, 99.5), (144, 96), (153, 96.5)],
        steps_per_seg=10,
    )
    bot_edge = catmull_rom(
        [(153, 103.5), (144, 104), (105, 108.5), (70, 109), (38, 109), (9, 111.5)],
        steps_per_seg=10,
    )
    branch_poly = top_edge + bot_edge
    draw.polygon([sc(x, y) for x, y in branch_poly], fill=WHITE)
    draw_thick_polyline(draw, branch_poly, width=STROKE - 1, fill=BLACK, closed=True)

    # Detalles suaves de corteza
    draw_thick_polyline(draw, [(26, 105), (42, 104.5)], width=5, fill=BLACK)
    draw_thick_polyline(draw, [(96, 104), (114, 103.5)], width=5, fill=BLACK)


def draw_owl_tail(draw: ImageDraw.ImageDraw, cx: float) -> None:
    """Dibuja las plumas de la cola asomando debajo de la rama."""
    for dx, bottom_y in [(-5.5, 119.0), (0.0, 121.5), (5.5, 119.0)]:
        fx = cx + dx
        draw.ellipse(
            sc_box(fx - 4.2, 105.0, fx + 4.2, bottom_y),
            fill=WHITE,
            outline=BLACK,
            width=STROKE - 3,
        )


def draw_owl_wings(draw: ImageDraw.ImageDraw, cx: float, wings_open: bool) -> None:
    """Dibuja las alitas plegadas (Frame A) o un poco abiertas (Frame B)."""
    for side in (-1, 1):
        if not wings_open:
            # Alitas plegadas suavemente contra los costados del cuerpo ovalado
            wing_pts = catmull_rom(
                [
                    (cx + side * 22.5, 57.0),
                    (cx + side * 28.5, 67.0),
                    (cx + side * 28.0, 82.0),
                    (cx + side * 21.5, 92.0),
                    (cx + side * 17.0, 85.0),
                    (cx + side * 19.0, 68.0),
                ],
                steps_per_seg=10,
                closed=True,
            )
            draw.polygon([sc(x, y) for x, y in wing_pts], fill=WHITE)
            draw_thick_polyline(draw, wing_pts, width=STROKE - 1, fill=BLACK, closed=True)
            # Lineita de plumaje en el ala
            draw_thick_polyline(
                draw,
                [(cx + side * 23.0, 68.0), (cx + side * 24.5, 77.0), (cx + side * 22.0, 84.0)],
                width=6,
                fill=BLACK,
            )
        else:
            # Alitas un poco abiertas hacia afuera con puntitas redondeadas
            wing_pts = catmull_rom(
                [
                    (cx + side * 21.0, 56.0),
                    (cx + side * 34.5, 52.0),
                    (cx + side * 42.5, 57.5),
                    (cx + side * 41.0, 67.0),
                    (cx + side * 37.5, 74.5),
                    (cx + side * 31.0, 80.5),
                    (cx + side * 21.5, 83.0),
                    (cx + side * 19.0, 70.0),
                ],
                steps_per_seg=10,
                closed=True,
            )
            draw.polygon([sc(x, y) for x, y in wing_pts], fill=WHITE)
            draw_thick_polyline(draw, wing_pts, width=STROKE - 1, fill=BLACK, closed=True)
            # Dos plumitas internas en el ala abierta
            draw_thick_polyline(
                draw,
                [(cx + side * 26.0, 62.5), (cx + side * 35.5, 61.0)],
                width=6,
                fill=BLACK,
            )
            draw_thick_polyline(
                draw,
                [(cx + side * 25.5, 69.5), (cx + side * 33.5, 70.5)],
                width=6,
                fill=BLACK,
            )
            # Rayitas de movimiento suaves al costado exterior del ala (lejos de la burbuja)
            draw_thick_polyline(
                draw,
                [(cx + side * 46.5, 55.0), (cx + side * 48.0, 62.0), (cx + side * 46.5, 69.0)],
                width=6,
                fill=BLACK,
            )
            draw_thick_polyline(
                draw,
                [(cx + side * 51.0, 58.0), (cx + side * 51.5, 65.5)],
                width=5,
                fill=BLACK,
            )


def draw_owl_body_and_face(draw: ImageDraw.ImageDraw, cx: float, frame_b: bool) -> None:
    """Dibuja el cuerpo ovalado, disco facial en corazon, ojos enormes, pico y panza."""
    # 1. Cuerpo ovalado redondeado (cabeza + panza unificadas en una silueta tierna)
    body_ctrl = [
        (cx, 20.5),
        (cx + 16.0, 21.5),
        (cx + 25.0, 32.5),
        (cx + 26.0, 48.0),
        (cx + 27.5, 68.0),
        (cx + 24.5, 88.0),
        (cx + 13.5, 99.0),
        (cx, 100.5),
        (cx - 13.5, 99.0),
        (cx - 24.5, 88.0),
        (cx - 27.5, 68.0),
        (cx - 26.0, 48.0),
        (cx - 25.0, 32.5),
        (cx - 16.0, 21.5),
    ]
    body_pts = catmull_rom(body_ctrl, steps_per_seg=12, closed=True)
    draw.polygon([sc(x, y) for x, y in body_pts], fill=WHITE)
    draw_thick_polyline(draw, body_pts, width=STROKE, fill=BLACK, closed=True)

    # Pequenas plumitas / orejitas redondeadas en la coronilla
    for side in (-1, 1):
        tuft = catmull_rom(
            [
                (cx + side * 14.0, 22.5),
                (cx + side * 20.5, 16.5),
                (cx + side * 24.0, 19.0),
                (cx + side * 22.0, 28.0),
            ],
            steps_per_seg=8,
            closed=False,
        )
        draw.polygon([sc(x, y) for x, y in tuft], fill=WHITE)
        draw_thick_polyline(draw, tuft, width=STROKE - 2, fill=BLACK, closed=False)

    # 2. Plumitas en V en la panza (tres filas escalonadas limpias)
    v_rows = [
        (71.0, (-7.0, 7.0)),
        (80.0, (-13.0, 0.0, 13.0)),
        (89.5, (-6.5, 6.5)),
    ]
    for vy, offsets in v_rows:
        for dx in offsets:
            vx = cx + dx
            draw_thick_polyline(
                draw,
                [(vx - 3.6, vy), (vx, vy + 3.8), (vx + 3.6, vy)],
                width=7,
                fill=BLACK,
            )

    # 3. Disco facial en corazon con cejas marcadas (dejando margen limpio con la coronilla)
    brow_lift = -1.0 if frame_b else 0.0
    disc_ctrl = [
        (cx, 36.5 + brow_lift),
        (cx + 8.0, 29.5 + brow_lift),
        (cx + 19.0, 30.5 + brow_lift),
        (cx + 23.5, 40.5),
        (cx + 21.5, 53.0),
        (cx + 12.0, 60.0),
        (cx, 63.0),
        (cx - 12.0, 60.0),
        (cx - 21.5, 53.0),
        (cx - 23.5, 40.5),
        (cx - 19.0, 30.5 + brow_lift),
        (cx - 8.0, 29.5 + brow_lift),
    ]
    disc_pts = catmull_rom(disc_ctrl, steps_per_seg=10, closed=True)
    draw.polygon([sc(x, y) for x, y in disc_pts], fill=WHITE)
    draw_thick_polyline(draw, disc_pts, width=STROKE - 4, fill=BLACK, closed=True)

    # Cejas marcadas sobre los ojos siguiendo el arco superior del corazon
    for side in (-1, 1):
        brow_pts = catmull_rom(
            [
                (cx + side * 3.5, 35.5 + brow_lift),
                (cx + side * 10.5, 30.0 + brow_lift),
                (cx + side * 18.5, 31.2 + brow_lift),
            ],
            steps_per_seg=8,
        )
        draw_thick_polyline(draw, brow_pts, width=STROKE - 2, fill=BLACK)

    # 4. Ojos enormes redondos
    eye_dx = 11.2
    eye_y = 44.0
    eye_r = 9.4 if frame_b else 8.7
    pupil_r = 4.7 if frame_b else 5.1

    for side in (-1, 1):
        ex = cx + side * eye_dx
        # Globo ocular blanco con contorno grueso
        draw.ellipse(
            sc_box(ex - eye_r, eye_y - eye_r, ex + eye_r, eye_y + eye_r),
            fill=WHITE,
            outline=BLACK,
            width=STROKE - 3,
        )
        # Pupila grande redonda
        px = ex - side * 0.5
        py = eye_y + (0.0 if frame_b else 0.4)
        draw.ellipse(
            sc_box(px - pupil_r, py - pupil_r, px + pupil_r, py + pupil_r),
            fill=BLACK,
        )
        # Brillo principal en el ojo
        draw.ellipse(
            sc_box(px - 2.9, py - 3.1, px + 0.3, py + 0.1),
            fill=WHITE,
        )
        # Segundo destello pequeno en Frame B (ojos bien abiertos y despiertos)
        if frame_b:
            draw.ellipse(
                sc_box(px + 1.0, py + 1.0, px + 2.7, py + 2.7),
                fill=WHITE,
            )

    # 5. Piquito corto triangular en el medio
    if not frame_b:
        beak_pts = [sc(cx - 4.8, 49.5), sc(cx + 4.8, 49.5), sc(cx, 57.2)]
        draw.polygon(beak_pts, fill=WHITE)
        draw_thick_polyline(
            draw,
            [(cx - 4.8, 49.5), (cx + 4.8, 49.5), (cx, 57.2)],
            width=STROKE - 4,
            fill=BLACK,
            closed=True,
        )
    else:
        # Frame B: boquita ovalada abierta debajo del piquito ululando "¡UH-UH!"
        draw.ellipse(sc_box(cx - 2.8, 52.5, cx + 2.8, 58.2), fill=BLACK)
        upper_beak = [(cx - 4.8, 48.8), (cx + 4.8, 48.8), (cx, 54.0)]
        draw.polygon([sc(x, y) for x, y in upper_beak], fill=WHITE)
        draw_thick_polyline(draw, upper_beak, width=STROKE - 4, fill=BLACK, closed=True)


def draw_owl_claws(draw: ImageDraw.ImageDraw, cx: float) -> None:
    """Dibuja las garritas sujetando la rama."""
    for foot_dx in (-9.5, 9.5):
        fx = cx + foot_dx
        for toe_dx in (-3.6, 0.0, 3.6):
            tx = fx + toe_dx
            draw.ellipse(
                sc_box(tx - 2.1, 97.2, tx + 2.1, 104.5),
                fill=WHITE,
                outline=BLACK,
                width=STROKE - 6,
            )


def draw_speech_bubble(draw: ImageDraw.ImageDraw) -> None:
    """Dibuja la burbuja de onomatopeya '¡UH-UH!' arriba a la derecha."""
    bx1, by1 = 105 * SCALE, 5 * SCALE
    bx2, by2 = 164 * SCALE, 34 * SCALE

    tail = [
        (114 * SCALE, 32 * SCALE),
        (102 * SCALE, 42 * SCALE),
        (124 * SCALE, 33 * SCALE),
    ]
    draw.polygon(tail, fill=WHITE, outline=BLACK)
    draw.line([tail[0], tail[1]], fill=BLACK, width=STROKE - 2)
    draw.line([tail[1], tail[2]], fill=BLACK, width=STROKE - 2)

    draw.rounded_rectangle(
        [bx1, by1, bx2, by2],
        radius=10 * SCALE,
        fill=WHITE,
        outline=BLACK,
        width=STROKE - 1,
    )
    draw.polygon(
        [
            (115 * SCALE, 29 * SCALE),
            (105 * SCALE, 39 * SCALE),
            (124 * SCALE, 30 * SCALE),
        ],
        fill=WHITE,
    )

    font = get_font(11 * SCALE)
    text = "¡UH-UH!"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (bx1 + bx2 - tw) // 2 - bbox[0]
    ty = (by1 + by2 - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=BLACK, font=font)


def finalize_1bit(img_high: Image.Image) -> Image.Image:
    """Reduce 4x a 168x128 y aplica umbral 1-bit puro (0 o 255)."""
    img_small = img_high.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return img_small.point(lambda p: WHITE if p > 127 else BLACK)


def render_frame(owl_cx: float, frame_b: bool) -> Image.Image:
    """Renderiza un cuadro completo de la lechuza."""
    img = Image.new("L", (SW, SH), WHITE)
    draw = ImageDraw.Draw(img)

    draw_night_sky(draw)
    draw_owl_tail(draw, owl_cx)
    draw_branch(draw)
    if frame_b:
        draw_owl_wings(draw, owl_cx, wings_open=True)
        draw_owl_body_and_face(draw, owl_cx, frame_b=True)
        draw_speech_bubble(draw)
    else:
        draw_owl_body_and_face(draw, owl_cx, frame_b=False)
        draw_owl_wings(draw, owl_cx, wings_open=False)
    draw_owl_claws(draw, owl_cx)

    return finalize_1bit(img)


def main() -> None:
    root_dir = Path(__file__).resolve().parents[2]
    out_dir = root_dir / "assets" / "custom_sprites"
    out_dir.mkdir(parents=True, exist_ok=True)

    owl_cx = 70.0
    path_a = out_dir / "lechuza_a.png"
    path_b = out_dir / "lechuza_b.png"

    render_frame(owl_cx, frame_b=False).save(path_a)
    render_frame(owl_cx, frame_b=True).save(path_b)

    print(f"Generados: {path_a} y {path_b}")


if __name__ == "__main__":
    main()
