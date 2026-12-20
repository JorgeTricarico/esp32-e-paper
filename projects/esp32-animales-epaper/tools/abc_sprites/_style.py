"""Estilo compartido 4x supersampled (128x128 -> 512x512) para sprites del modo Abecedario.

Mantiene la estetica limpia de alto contraste (1-bit sin dithering) de
tools/sprites/gato.py para que los 18 sprites nuevos armonicen con los 9
sprites de animales reutilizados.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple, Union

from PIL import Image, ImageDraw

WIDTH = 128
HEIGHT = 128
SCALE = 4
W = WIDTH * SCALE   # 512
H = HEIGHT * SCALE  # 512

STROKE = 3.5 * SCALE
THIN_STROKE = 2.4 * SCALE

WHITE = 255
BLACK = 0

ROOT_DIR = Path(__file__).resolve().parents[2]
ABC_SPRITES_DIR = ROOT_DIR / "assets" / "abc_sprites"

Point = Tuple[float, float]


def pt(x: float, y: float) -> Point:
    """Escala coordenadas logicas (0..128) a resolucion 4x (0..512)."""
    return (x * SCALE, y * SCALE)


def new_hi_canvas(bg: int = WHITE) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Crea un lienzo 512x512 en escala de grises L y su ImageDraw."""
    img = Image.new("L", (W, H), bg)
    return img, ImageDraw.Draw(img)


def draw_thick_curve(
    draw: ImageDraw.ImageDraw,
    points: Sequence[Point],
    width: float = STROKE,
    fill: int = BLACK,
) -> None:
    """Dibuja una polilinea suave con extremos redondeados."""
    if len(points) < 2:
        return
    scaled = [pt(x, y) for x, y in points]
    draw.line(scaled, fill=fill, width=max(1, int(round(width))), joint="curve")
    r = width / 2.0
    for sx, sy in (scaled[0], scaled[-1]):
        draw.ellipse((sx - r, sy - r, sx + r, sy + r), fill=fill)


def quadratic_bezier(p0: Point, p1: Point, p2: Point, steps: int = 24) -> List[Point]:
    """Muestrea una curva Bezier cuadratica en `steps + 1` puntos."""
    pts: List[Point] = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def cubic_bezier(p0: Point, p1: Point, p2: Point, p3: Point, steps: int = 32) -> List[Point]:
    """Muestrea una curva Bezier cubica en `steps + 1` puntos."""
    pts: List[Point] = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = (u**3) * p0[0] + 3.0 * (u**2) * t * p1[0] + 3.0 * u * (t**2) * p2[0] + (t**3) * p3[0]
        y = (u**3) * p0[1] + 3.0 * (u**2) * t * p1[1] + 3.0 * u * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((x, y))
    return pts


def draw_filled_closed_curve(
    draw: ImageDraw.ImageDraw,
    points: Sequence[Point],
    fill: Optional[int] = WHITE,
    outline: Optional[int] = BLACK,
    width: float = STROKE,
) -> None:
    """Rellena un poligono cerrado y opcionalmente traza su contorno suave."""
    if len(points) < 3:
        return
    scaled = [pt(x, y) for x, y in points]
    if fill is not None:
        draw.polygon(scaled, fill=fill)
    if outline is not None:
        w = max(1, int(round(width)))
        draw.line(scaled + [scaled[0]], fill=outline, width=w, joint="curve")
        r = width / 2.0
        for sx, sy in scaled:
            draw.ellipse((sx - r * 0.4, sy - r * 0.4, sx + r * 0.4, sy + r * 0.4), fill=outline)


def draw_sparkle(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float = 5.0,
    fill: int = BLACK,
    width: float = THIN_STROKE,
) -> None:
    """Dibuja un destello de 4 puntas estilizado en (cx, cy) con radio r."""
    inner = r * 0.28
    pts = (
        quadratic_bezier((cx, cy - r), (cx + inner * 0.4, cy - inner * 0.4), (cx + r, cy), steps=8)
        + quadratic_bezier((cx + r, cy), (cx + inner * 0.4, cy + inner * 0.4), (cx, cy + r), steps=8)
        + quadratic_bezier((cx, cy + r), (cx - inner * 0.4, cy + inner * 0.4), (cx - r, cy), steps=8)
        + quadratic_bezier((cx - r, cy), (cx - inner * 0.4, cy - inner * 0.4), (cx, cy - r), steps=8)
    )
    draw_filled_closed_curve(draw, pts, fill=fill, outline=fill, width=max(1.2 * SCALE, width * 0.6))


def draw_motion_lines(
    draw: ImageDraw.ImageDraw,
    lines_or_cx: Union[Sequence[Sequence[Point]], float],
    cy: Optional[float] = None,
    angle_deg: float = 0.0,
    length: float = 10.0,
    spread: float = 6.0,
    count: int = 3,
    width: float = THIN_STROKE,
    fill: int = BLACK,
) -> None:
    """Dibuja lineas de movimiento.

    Uso 1: draw_motion_lines(draw, [[(x0, y0), (x1, y1)], ...], width=THIN_STROKE)
    Uso 2: draw_motion_lines(draw, cx, cy, angle_deg=0, length=10, spread=6, count=3)
    """
    if isinstance(lines_or_cx, (int, float)):
        if cy is None:
            raise ValueError("Si pasa cx numerico, debe pasar cy")
        cx = float(lines_or_cx)
        rad = math.radians(angle_deg)
        dx, dy = math.cos(rad), math.sin(rad)
        nx, ny = -dy, dx
        half = (count - 1) / 2.0
        for i in range(count):
            offset = (i - half) * spread
            bx = cx + nx * offset
            by = cy + ny * offset
            seg_len = length * (1.0 if i == count // 2 else 0.78)
            p0 = (bx - dx * seg_len * 0.5, by - dy * seg_len * 0.5)
            p1 = (bx + dx * seg_len * 0.5, by + dy * seg_len * 0.5)
            draw_thick_curve(draw, [p0, p1], width=width, fill=fill)
        return

    for line in lines_or_cx:
        draw_thick_curve(draw, line, width=width, fill=fill)


def finalize_1bit(img_hi: Image.Image) -> Image.Image:
    """Reduce de 512x512 a 128x128 con LANCZOS y aplica umbral binario puro 0/255."""
    small = img_hi.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return small.point(lambda p: WHITE if p > 127 else BLACK, mode="L")


def save_sprite_pair(item_id: str, img_a: Image.Image, img_b: Image.Image) -> Tuple[Path, Path]:
    """Valida 128x128 1-bit y guarda `<item_id>_a.png` y `<item_id>_b.png` en assets/abc_sprites/."""
    ABC_SPRITES_DIR.mkdir(parents=True, exist_ok=True)
    for tag, img in (("a", img_a), ("b", img_b)):
        if img.size != (WIDTH, HEIGHT):
            raise ValueError(f"{item_id}_{tag}: tamano esperado {(WIDTH, HEIGHT)}, recibido {img.size}")
        vals = set(img.convert("L").getdata())
        if not vals.issubset({BLACK, WHITE}):
            raise ValueError(f"{item_id}_{tag}: valores no binarios detectados: {vals}")

    path_a = ABC_SPRITES_DIR / f"{item_id}_a.png"
    path_b = ABC_SPRITES_DIR / f"{item_id}_b.png"
    img_a.convert("L").save(path_a)
    img_b.convert("L").save(path_b)
    return path_a, path_b
