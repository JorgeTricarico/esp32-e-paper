"""Generador de sprites 1-bit (128x128) para Dado (dado_a.png y dado_b.png)."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import _style as s
else:
    from . import _style as s

Point = s.Point
Vec3 = Tuple[float, float, float]


def rot_x(v: Vec3, deg: float) -> Vec3:
    r = math.radians(deg)
    c, sn = math.cos(r), math.sin(r)
    return (v[0], v[1] * c - v[2] * sn, v[1] * sn + v[2] * c)


def rot_y(v: Vec3, deg: float) -> Vec3:
    r = math.radians(deg)
    c, sn = math.cos(r), math.sin(r)
    return (v[0] * c + v[2] * sn, v[1], -v[0] * sn + v[2] * c)


def rot_z(v: Vec3, deg: float) -> Vec3:
    r = math.radians(deg)
    c, sn = math.cos(r), math.sin(r)
    return (v[0] * c - v[1] * sn, v[0] * sn + v[1] * c, v[2])


def rotate_vec(v: Vec3, rx: float, ry: float, rz: float) -> Vec3:
    """Aplica rotacion Ry -> Rx -> Rz."""
    v = rot_y(v, ry)
    v = rot_x(v, rx)
    v = rot_z(v, rz)
    return v


def proj(v: Vec3, cx: float, cy: float, size: float) -> Point:
    """Proyeccion ortografica a coordenadas 2D (Y positivo hacia abajo en pantalla)."""
    return (cx + v[0] * size, cy - v[1] * size)


# Definicion de las 6 caras de un dado estandar (opuestas suman 7)
# Cada entrada: (value, normal, u_axis, v_axis)
FACES: List[Tuple[int, Vec3, Vec3, Vec3]] = [
    (1, (0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, -1.0)),   # +Y
    (6, (0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)),   # -Y
    (2, (1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0)),   # +X
    (5, (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0)),   # -X
    (3, (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),    # +Z
    (4, (0.0, 0.0, -1.0), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),  # -Z
]

PIP_LAYOUTS: Dict[int, List[Tuple[float, float]]] = {
    1: [(0.0, 0.0)],
    2: [(-0.42, 0.42), (0.42, -0.42)],
    3: [(-0.44, 0.44), (0.0, 0.0), (0.44, -0.44)],
    4: [(-0.42, 0.42), (0.42, 0.42), (-0.42, -0.42), (0.42, -0.42)],
    5: [(-0.44, 0.44), (0.44, 0.44), (0.0, 0.0), (-0.44, -0.44), (0.44, -0.44)],
    6: [
        (-0.40, 0.46), (0.40, 0.46),
        (-0.40, 0.00), (0.40, 0.00),
        (-0.40, -0.46), (0.40, -0.46),
    ],
}


def rounded_polygon(pts: Sequence[Point], corner_frac: float = 0.16) -> List[Point]:
    """Suaviza las esquinas de un poligono convexo con curvas Bezier cuadraticas."""
    n = len(pts)
    out: List[Point] = []
    for i in range(n):
        prev_p = pts[(i - 1) % n]
        curr_p = pts[i]
        next_p = pts[(i + 1) % n]
        p_in = (
            curr_p[0] + (prev_p[0] - curr_p[0]) * corner_frac,
            curr_p[1] + (prev_p[1] - curr_p[1]) * corner_frac,
        )
        p_out = (
            curr_p[0] + (next_p[0] - curr_p[0]) * corner_frac,
            curr_p[1] + (next_p[1] - curr_p[1]) * corner_frac,
        )
        out.extend(s.quadratic_bezier(p_in, curr_p, p_out, steps=8))
    return out


def draw_die(
    draw,
    cx: float,
    cy: float,
    size: float,
    rx: float,
    ry: float,
    rz: float,
) -> float:
    """Dibuja un dado 3D redondeado y retorna su coordenada Y inferior (para apoyar en el suelo)."""
    # 1. Calcular los 8 vertices del cubo en 3D y 2D
    cube_verts: List[Vec3] = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                cube_verts.append(rotate_vec((sx, sy, sz), rx, ry, rz))

    pts_2d = [proj(v, cx, cy, size) for v in cube_verts]
    # Ordenar vertices por z para encontrar el vertice frontal comun a las 3 caras visibles
    front_idx = max(range(8), key=lambda i: cube_verts[i][2])
    front_2d = pts_2d[front_idx]

    # Los 6 vertices del contorno hexagonal exterior son todos excepto front_idx y su opuesto (back_idx)
    back_idx = min(range(8), key=lambda i: cube_verts[i][2])
    hull_indices = [i for i in range(8) if i not in (front_idx, back_idx)]
    # Ordenar angularmente alrededor de (cx, cy)
    hull_indices.sort(key=lambda i: math.atan2(pts_2d[i][1] - cy, pts_2d[i][0] - cx))
    hull_pts = [pts_2d[i] for i in hull_indices]

    # Silueta exterior redondeada del dado
    smooth_hull = rounded_polygon(hull_pts, corner_frac=0.16)
    s.draw_filled_closed_curve(draw, smooth_hull, fill=s.WHITE, outline=s.BLACK, width=s.STROKE)

    # Aristas internas desde front_2d hacia sus 3 vecinos (aquellos con distancia ~2 en cubo)
    fv = cube_verts[front_idx]
    for i in hull_indices:
        dv = cube_verts[i]
        d2 = (fv[0] - dv[0]) ** 2 + (fv[1] - dv[1]) ** 2 + (fv[2] - dv[2]) ** 2
        if abs(d2 - 4.0) < 0.1:
            # Acortar un poquito hacia el borde exterior para no romper el redondeo de esquina
            end_pt = (
                front_2d[0] + (pts_2d[i][0] - front_2d[0]) * 0.94,
                front_2d[1] + (pts_2d[i][1] - front_2d[1]) * 0.94,
            )
            s.draw_thick_curve(draw, [front_2d, end_pt], width=s.THIN_STROKE, fill=s.BLACK)

    # 2. Dibujar puntos (pips) en cada cara visible (normal z > 0.05)
    pip_r = 0.155
    for val, norm, u_ax, v_ax in FACES:
        rn = rotate_vec(norm, rx, ry, rz)
        if rn[2] <= 0.05:
            continue
        ru = rotate_vec(u_ax, rx, ry, rz)
        rv = rotate_vec(v_ax, rx, ry, rz)
        for pu, pv in PIP_LAYOUTS[val]:
            # Muestrear un circulo en el plano de la cara y proyectarlo en perspectiva
            circle_3d = []
            for k in range(18):
                ang = 2.0 * math.pi * k / 18
                lu = pu + pip_r * math.cos(ang)
                lv = pv + pip_r * math.sin(ang)
                p3 = (
                    rn[0] + ru[0] * lu + rv[0] * lv,
                    rn[1] + ru[1] * lu + rv[1] * lv,
                    rn[2] + ru[2] * lu + rv[2] * lv,
                )
                circle_3d.append(proj(p3, cx, cy, size))
            s.draw_filled_closed_curve(draw, circle_3d, fill=s.BLACK, outline=s.BLACK, width=1.0 * s.SCALE)

    return max(y for _, y in smooth_hull)


def draw_frame_a() -> s.Image.Image:
    """Frame A: dado apoyado en el suelo mostrando caras 3, 1 y 2."""
    img, draw = s.new_hi_canvas()

    # Orientacion para que +Z (3) quede amplio al frente-izquierda, +Y (1) arriba, +X (2) derecha
    bottom_y = draw_die(draw, cx=64.0, cy=65.0, size=25.5, rx=28.0, ry=-34.0, rz=0.0)

    # Linea de suelo limpia justo debajo de la base del dado
    ground_y = bottom_y + 2.0
    s.draw_thick_curve(draw, [(20, ground_y), (108, ground_y)], width=s.THIN_STROKE, fill=s.BLACK)

    return s.finalize_1bit(img)


def draw_frame_b() -> s.Image.Image:
    """Frame B: dado saltando e inclinado mostrando caras 6, 4 y 5 con lineas de rebote."""
    img, draw = s.new_hi_canvas()

    # Orientacion exacta para ver -Y (6), -Z (4) y -X (5), mas arriba e inclinado
    draw_die(draw, cx=64.0, cy=51.0, size=25.5, rx=-32.0, ry=140.0, rz=14.0)

    # Lineas de rebote / movimiento abajo
    s.draw_thick_curve(draw, [(38, 113), (90, 113)], width=s.THIN_STROKE, fill=s.BLACK)
    s.draw_motion_lines(
        draw,
        [
            [(50, 99), (47, 108)],
            [(64, 98), (64, 109)],
            [(78, 99), (81, 108)],
        ],
        width=s.THIN_STROKE,
    )
    # Rayitas de giro/salto arriba a los costados
    s.draw_motion_lines(
        draw,
        [
            s.quadratic_bezier((20, 38), (17, 46), (20, 54)),
            s.quadratic_bezier((107, 30), (111, 39), (108, 48)),
        ],
        width=s.THIN_STROKE,
    )

    return s.finalize_1bit(img)


def main() -> None:
    img_a = draw_frame_a()
    img_b = draw_frame_b()
    pa, pb = s.save_sprite_pair("dado", img_a, img_b)
    print(f"Generados: {pa} y {pb}")


if __name__ == "__main__":
    main()
