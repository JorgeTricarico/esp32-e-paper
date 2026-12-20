#!/usr/bin/env python3
"""
Primitivas SVG y utilidades compartidas para componer ilustraciones infantiles
100% vectoriales (line-art B/N con trazo bold uniforme y halo blanco opaco)
renderizadas via Chrome headless para e-Paper 200x152 1-bit.
"""

from __future__ import annotations

import base64
import io
import math
from collections import deque
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageFilter

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
BRAIN_DIR = Path(r"C:\Users\admin\.gemini\antigravity-cli\brain\fb6e970a-1eb7-4ae9-a2f1-7ab0b46845ef")

W = 1280
H = 820

NANO_BASES: Dict[str, str] = {
    "lechuza_0": "lechuza_0_1797455820187.jpg",
    "lechuza_1": "lechuza_1_1797455840951.jpg",
    "golpeteo_0": "golpeteo_0_1797455818183.jpg",
    "golpeteo_1": "golpeteo_1_1797455842660.jpg",
    "boton_0": "boton_0_1797455818321.jpg",
    "boton_1": "boton_1_1797455844446.jpg",
    "cucu_0": "cucu_0_1797455820391.jpg",
    "cucu_1": "cucu_1_1797455847897.jpg",
    "barquito_0": "barquito_0_1797455837025.jpg",
    "barquito_1": "barquito_1_1797455864914.jpg",
    "tapita_0": "tapita_0_1797455840674.jpg",
    "tapita_1": "tapita_1_1797455862726.jpg",
    "sol_0": "sol_0_1797455840275.jpg",
    "quiero_0": "quiero_0_1797455842460.jpg",
}


def nano_base_data_uri(key: str, thicken: int = 3, crop_mode: str = "center") -> str:
    """Carga base Nano Banana (1280x960), recorta a WxH (1280x820) sin deformar aspecto,
    limpia fondo a blanco puro, engrosa levemente y devuelve data URI PNG."""
    src = BRAIN_DIR / NANO_BASES[key]
    with Image.open(src) as im:
        gray = im.convert("L")
        src_w, src_h = gray.size
        if src_w != W:
            new_h = max(H, int(round(src_h * (W / float(src_w)))))
            gray = gray.resize((W, new_h), Image.Resampling.LANCZOS)
            src_h = new_h
        if src_h > H:
            excess = src_h - H
            if crop_mode == "top":
                y0 = 0
            elif crop_mode == "bottom":
                y0 = excess
            else:
                y0 = excess // 2
            gray = gray.crop((0, y0, W, y0 + H))
        elif src_h < H:
            canvas = Image.new("L", (W, H), 255)
            canvas.paste(gray, (0, (H - src_h) // 2))
            gray = canvas
        arr = np.array(gray)
        arr[arr > 230] = 255
        clean = Image.fromarray(arr, mode="L")
        if thicken >= 3:
            clean = clean.filter(ImageFilter.MinFilter(thicken))
    buf = io.BytesIO()
    clean.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def project_sprite_data_uri(
    rel_path: str,
    halo_px: int = 10,
    mask_boxes_pct: List[Tuple[float, float, float, float]] | None = None,
) -> Tuple[str, int, int]:
    """Carga un sprite B/N 128x128 del proyecto con interior blanco opaco + halo blanco exterior.
    `mask_boxes_pct`: lista opcional de (x0, y0, x1, y1) normalizados 0..1 para blanquear zonas
    indeseadas (ej. globo 'CROAC!' o base duplicada antes de componer).
    """
    p = ROOT_DIR / rel_path
    with Image.open(p) as im:
        arr = np.array(im.convert("L"))
    h, w = arr.shape
    if mask_boxes_pct:
        for bx0, by0, bx1, by1 in mask_boxes_pct:
            x0, y0 = max(0, int(bx0 * w)), max(0, int(by0 * h))
            x1, y1 = min(w, int(bx1 * w)), min(h, int(by1 * h))
            arr[y0:y1, x0:x1] = 255
    ink = arr < 180

    # Flood-fill desde borde para separar exterior transparente del interior opaco
    pad = np.ones((h + 2, w + 2), dtype=bool)
    pad[1:-1, 1:-1] = ~ink
    ext = np.zeros_like(pad)
    q = deque([(0, 0)])
    ext[0, 0] = True
    while q:
        y, x = q.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h + 2 and 0 <= nx < w + 2 and not ext[ny, nx] and pad[ny, nx]:
                ext[ny, nx] = True
                q.append((ny, nx))

    ext_mask = ext[1:-1, 1:-1]
    obj_mask = ~ext_mask
    # Expandir silueta para crear halo blanco de recorte
    sil_img = Image.fromarray((obj_mask.astype(np.uint8)) * 255, mode="L")
    if halo_px > 0:
        sil_img = sil_img.filter(ImageFilter.MaxFilter(halo_px * 2 + 1))
    halo_mask = np.array(sil_img) > 127

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[halo_mask] = [255, 255, 255, 255]
    out[ink] = [0, 0, 0, 255]

    rgba = Image.fromarray(out, mode="RGBA")
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    buf = io.BytesIO()
    rgba.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}", rgba.width, rgba.height


def wrap_svg(body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
        f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>'
        f'<g stroke-linecap="round" stroke-linejoin="round">'
        f'{body}'
        f'</g></svg>'
    )


def svg_img(uri: str, cx: float, cy: float, w_src: int, h_src: int, target_h: float, flip_x: bool = False) -> str:
    sc = target_h / float(max(1, h_src))
    tw = w_src * sc
    th = target_h
    if flip_x:
        return (
            f'<g transform="translate({cx:.1f},{cy:.1f}) scale(-1,1)">'
            f'<image href="{uri}" x="{-tw/2:.1f}" y="{-th/2:.1f}" width="{tw:.1f}" height="{th:.1f}" '
            f'style="image-rendering:pixelated"/>'
            f'</g>'
        )
    return (
        f'<image href="{uri}" x="{cx - tw/2:.1f}" y="{cy - th/2:.1f}" width="{tw:.1f}" height="{th:.1f}" '
        f'style="image-rendering:pixelated"/>'
    )


def svg_star4(cx: float, cy: float, r: float, sw: int = 12) -> str:
    """Estrella concava limpia de 4 puntas con relleno blanco y contorno bold."""
    k = r * 0.32
    d = (
        f"M {cx} {cy - r} Q {cx + k*0.5} {cy - k*0.5} {cx + r} {cy} "
        f"Q {cx + k*0.5} {cy + k*0.5} {cx} {cy + r} "
        f"Q {cx - k*0.5} {cy + k*0.5} {cx - r} {cy} "
        f"Q {cx - k*0.5} {cy - k*0.5} {cx} {cy - r} Z"
    )
    return (
        f'<path d="{d}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="{sw + 14}"/>'
        f'<path d="{d}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
    )


def svg_crescent_moon(cx: float, cy: float, r: float, sw: int = 14) -> str:
    """Luna creciente estilizada tipo cuento infantil (contorno limpio cerrado)."""
    d = (
        f"M {cx + r*0.25} {cy - r*0.92} "
        f"A {r} {r} 0 1 0 {cx + r*0.25} {cy + r*0.92} "
        f"A {r*0.76} {r*0.86} 0 1 1 {cx + r*0.25} {cy - r*0.92} Z"
    )
    return (
        f'<path d="{d}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="{sw + 14}"/>'
        f'<path d="{d}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
    )


def svg_note_eighth(x: float, y: float, sc: float = 1.0, double: bool = False) -> str:
    """Corchea o doble corchea vectorial gruesa con cabezas negras solidas."""
    rx, ry = 18 * sc, 13 * sc
    stem = 74 * sc
    sw = max(10, int(13 * sc))
    if not double:
        return (
            f'<g>'
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx + 9:.1f}" ry="{ry + 9:.1f}" fill="#FFFFFF" transform="rotate(-18 {x:.1f} {y:.1f})"/>'
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#000000" transform="rotate(-18 {x:.1f} {y:.1f})"/>'
            f'<line x1="{x + rx*0.75:.1f}" y1="{y - 3:.1f}" x2="{x + rx*0.75:.1f}" y2="{y - stem:.1f}" stroke="#000000" stroke-width="{sw}"/>'
            f'<path d="M {x + rx*0.75:.1f} {y - stem:.1f} Q {x + rx*2.3:.1f} {y - stem + 18*sc:.1f} {x + rx*1.7:.1f} {y - stem + 44*sc:.1f}" '
            f'fill="none" stroke="#000000" stroke-width="{sw}"/>'
            f'</g>'
        )
    dx = 46 * sc
    dy = -10 * sc
    return (
        f'<g>'
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#000000" transform="rotate(-18 {x:.1f} {y:.1f})"/>'
        f'<ellipse cx="{x + dx:.1f}" cy="{y + dy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#000000" transform="rotate(-18 {x + dx:.1f} {y + dy:.1f})"/>'
        f'<line x1="{x + rx*0.75:.1f}" y1="{y - 3:.1f}" x2="{x + rx*0.75:.1f}" y2="{y - stem:.1f}" stroke="#000000" stroke-width="{sw}"/>'
        f'<line x1="{x + dx + rx*0.75:.1f}" y1="{y + dy - 3:.1f}" x2="{x + dx + rx*0.75:.1f}" y2="{y + dy - stem:.1f}" stroke="#000000" stroke-width="{sw}"/>'
        f'<polygon points="{x + rx*0.75 - 5:.1f},{y - stem:.1f} {x + dx + rx*0.75 + 5:.1f},{y + dy - stem:.1f} '
        f'{x + dx + rx*0.75 + 5:.1f},{y + dy - stem + 18*sc:.1f} {x + rx*0.75 - 5:.1f},{y - stem + 18*sc:.1f}" fill="#000000"/>'
        f'</g>'
    )


def svg_sun_happy(cx: float, cy: float, r: float = 78, rays: int = 10, sw: int = 14) -> str:
    """Sol vectorial de cuento con rayos limpios y cara expresiva legible en 200x152."""
    parts = [f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*1.58:.1f}" fill="#FFFFFF" opacity="0.95"/>']
    for i in range(rays):
        ang = i * 2.0 * math.pi / rays
        x0 = cx + math.cos(ang) * (r * 1.18)
        y0 = cy + math.sin(ang) * (r * 1.18)
        x1 = cx + math.cos(ang) * (r * 1.50)
        y1 = cy + math.sin(ang) * (r * 1.50)
        parts.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#000000" stroke-width="{sw}"/>')
    parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>')
    # Ojos y sonrisa grandes para sobrevivir 200x152
    parts.append(f'<circle cx="{cx - r*0.33:.1f}" cy="{cy - r*0.16:.1f}" r="{r*0.12:.1f}" fill="#000000"/>')
    parts.append(f'<circle cx="{cx + r*0.33:.1f}" cy="{cy - r*0.16:.1f}" r="{r*0.12:.1f}" fill="#000000"/>')
    parts.append(
        f'<path d="M {cx - r*0.34:.1f} {cy + r*0.18:.1f} Q {cx:.1f} {cy + r*0.56:.1f} {cx + r*0.34:.1f} {cy + r*0.18:.1f}" '
        f'fill="none" stroke="#000000" stroke-width="{max(10, sw - 2)}"/>'
    )
    return "\n".join(parts)


def svg_cloud_fluffy(cx: float, cy: float, sc: float = 1.0, sw: int = 14) -> str:
    """Nube mullida de cuento con relleno blanco opaco para tapar arcoiris detras."""
    d = (
        f"M {cx - 115*sc:.1f} {cy + 42*sc:.1f} "
        f"C {cx - 165*sc:.1f} {cy + 42*sc:.1f}, {cx - 165*sc:.1f} {cy - 32*sc:.1f}, {cx - 102*sc:.1f} {cy - 36*sc:.1f} "
        f"C {cx - 88*sc:.1f} {cy - 98*sc:.1f}, {cx + 12*sc:.1f} {cy - 106*sc:.1f}, {cx + 42*sc:.1f} {cy - 54*sc:.1f} "
        f"C {cx + 96*sc:.1f} {cy - 72*sc:.1f}, {cx + 158*sc:.1f} {cy - 22*sc:.1f}, {cx + 136*sc:.1f} {cy + 38*sc:.1f} "
        f"C {cx + 148*sc:.1f} {cy + 44*sc:.1f}, {cx + 130*sc:.1f} {cy + 44*sc:.1f}, {cx + 100*sc:.1f} {cy + 44*sc:.1f} Z"
    )
    return (
        f'<path d="{d}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="{sw + 16}"/>'
        f'<path d="{d}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
    )


def svg_heart(cx: float, cy: float, sc: float = 1.0, sw: int = 14) -> str:
    d = (
        f"M {cx:.1f} {cy + 42*sc:.1f} "
        f"C {cx - 72*sc:.1f} {cy - 6*sc:.1f}, {cx - 64*sc:.1f} {cy - 58*sc:.1f}, {cx:.1f} {cy - 22*sc:.1f} "
        f"C {cx + 64*sc:.1f} {cy - 58*sc:.1f}, {cx + 72*sc:.1f} {cy - 6*sc:.1f}, {cx:.1f} {cy + 42*sc:.1f} Z"
    )
    return (
        f'<path d="{d}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="{sw + 14}"/>'
        f'<path d="{d}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
    )


def svg_daisy(cx: float, base_y: float, sc: float = 1.0, sw: int = 13) -> str:
    """Flor abierta estilo cuento infantil (5 petalos grandes luminosos con centro limpio)."""
    fy = base_y - 128 * sc
    pr = 26 * sc
    dist = 36 * sc
    petals_halo = []
    petals_fill = []
    for i in range(5):
        ang = -math.pi / 2 + i * (2.0 * math.pi / 5.0)
        px = cx + math.cos(ang) * dist
        py = fy + math.sin(ang) * dist
        petals_halo.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr + 10:.1f}" fill="#FFFFFF"/>')
        petals_fill.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{pr:.1f}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>')
    return (
        f'<g>'
        f'<path d="M {cx:.1f} {base_y:.1f} Q {cx - 12*sc:.1f} {base_y - 62*sc:.1f} {cx:.1f} {fy:.1f}" fill="none" stroke="#FFFFFF" stroke-width="{sw + 20}"/>'
        f'<ellipse cx="{cx - 32*sc:.1f}" cy="{base_y - 46*sc:.1f}" rx="{28*sc:.1f}" ry="{13*sc:.1f}" transform="rotate(-28 {cx - 32*sc:.1f} {base_y - 46*sc:.1f})" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="{sw + 14}"/>'
        f'<path d="M {cx:.1f} {base_y:.1f} Q {cx - 12*sc:.1f} {base_y - 62*sc:.1f} {cx:.1f} {fy:.1f}" fill="none" stroke="#000000" stroke-width="{sw}"/>'
        f'<ellipse cx="{cx - 32*sc:.1f}" cy="{base_y - 46*sc:.1f}" rx="{28*sc:.1f}" ry="{13*sc:.1f}" transform="rotate(-28 {cx - 32*sc:.1f} {base_y - 46*sc:.1f})" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        + "".join(petals_halo)
        + "".join(petals_fill)
        + f'<circle cx="{cx:.1f}" cy="{fy:.1f}" r="{20*sc:.1f}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        f'</g>'
    )


def svg_gull(cx: float, cy: float, sc: float = 1.0, sw: int = 12) -> str:
    w = 34 * sc
    h = 18 * sc
    d = f"M {cx - w:.1f} {cy + h*0.3:.1f} Q {cx - w*0.5:.1f} {cy - h:.1f} {cx:.1f} {cy + 2:.1f} Q {cx + w*0.5:.1f} {cy - h:.1f} {cx + w:.1f} {cy + h*0.3:.1f}"
    return (
        f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="{sw + 12}"/>'
        f'<path d="{d}" fill="none" stroke="#000000" stroke-width="{sw}"/>'
    )


def svg_organic_kid_legs(cx: float, top_y: float, foot_y: float, sitting: bool = False, sw: int = 13) -> str:
    """Piernas de doble trazo organico con zapatillas curvas (cero palitos)."""
    if sitting:
        return (
            f'<path d="M {cx - 36:.1f} {top_y:.1f} Q {cx - 64:.1f} {foot_y - 14:.1f} {cx - 38:.1f} {foot_y - 6:.1f}" '
            f'fill="none" stroke="#000000" stroke-width="{sw + 14}"/>'
            f'<path d="M {cx + 36:.1f} {top_y:.1f} Q {cx + 64:.1f} {foot_y - 14:.1f} {cx + 38:.1f} {foot_y - 6:.1f}" '
            f'fill="none" stroke="#000000" stroke-width="{sw + 14}"/>'
            f'<path d="M {cx - 36:.1f} {top_y:.1f} Q {cx - 64:.1f} {foot_y - 14:.1f} {cx - 38:.1f} {foot_y - 6:.1f}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{sw - 2}"/>'
            f'<path d="M {cx + 36:.1f} {top_y:.1f} Q {cx + 64:.1f} {foot_y - 14:.1f} {cx + 38:.1f} {foot_y - 6:.1f}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="{sw - 2}"/>'
            f'<ellipse cx="{cx - 38:.1f}" cy="{foot_y - 6:.1f}" rx="32" ry="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
            f'<ellipse cx="{cx + 38:.1f}" cy="{foot_y - 6:.1f}" rx="32" ry="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        )
    # Piernas rectas/curvas en tubo relleno blanco con contorno negro + zapatillas redondeadas
    return (
        f'<path d="M {cx - 52:.1f} {top_y:.1f} Q {cx - 56:.1f} {(top_y + foot_y)/2:.1f} {cx - 46:.1f} {foot_y - 18:.1f} '
        f'L {cx - 18:.1f} {foot_y - 18:.1f} Q {cx - 20:.1f} {(top_y + foot_y)/2:.1f} {cx - 16:.1f} {top_y:.1f} Z" '
        f'fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        f'<path d="M {cx + 16:.1f} {top_y:.1f} Q {cx + 20:.1f} {(top_y + foot_y)/2:.1f} {cx + 18:.1f} {foot_y - 18:.1f} '
        f'L {cx + 46:.1f} {foot_y - 18:.1f} Q {cx + 56:.1f} {(top_y + foot_y)/2:.1f} {cx + 52:.1f} {top_y:.1f} Z" '
        f'fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        f'<ellipse cx="{cx - 40:.1f}" cy="{foot_y - 12:.1f}" rx="34" ry="16" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        f'<ellipse cx="{cx + 40:.1f}" cy="{foot_y - 12:.1f}" rx="34" ry="16" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
    )


def svg_hair_cap(cx: float, cy: float, r: float, style: str = "boy") -> str:
    """Pelo infantil con acento negro solido y contorno blanco interior (estilo preview_sheet.png)."""
    if style == "bob":
        # Melenita curva hacia abajo alrededor de la cara (cero orejas de oso!)
        return (
            f'<path d="M {cx - r*1.08:.1f} {cy + r*0.42:.1f} '
            f'C {cx - r*1.15:.1f} {cy - r*1.25:.1f}, {cx + r*1.15:.1f} {cy - r*1.25:.1f}, {cx + r*1.08:.1f} {cy + r*0.42:.1f} '
            f'C {cx + r*0.92:.1f} {cy + r*0.22:.1f}, {cx + r*0.86:.1f} {cy - r*0.30:.1f}, {cx + r*0.70:.1f} {cy - r*0.48:.1f} '
            f'Q {cx:.1f} {cy - r*0.18:.1f} {cx - r*0.70:.1f} {cy - r*0.48:.1f} '
            f'C {cx - r*0.86:.1f} {cy - r*0.30:.1f}, {cx - r*0.92:.1f} {cy + r*0.22:.1f}, {cx - r*1.08:.1f} {cy + r*0.42:.1f} Z" '
            f'fill="#000000"/>'
        )
    # Gorra/casquete de pelo simpatico con flequillo para nene
    return (
        f'<path d="M {cx - r*0.96:.1f} {cy - r*0.22:.1f} '
        f'C {cx - r*0.92:.1f} {cy - r*1.25:.1f}, {cx + r*0.92:.1f} {cy - r*1.25:.1f}, {cx + r*0.96:.1f} {cy - r*0.22:.1f} '
        f'Q {cx + r*0.48:.1f} {cy - r*0.58:.1f} {cx:.1f} {cy - r*0.34:.1f} '
        f'Q {cx - r*0.48:.1f} {cy - r*0.62:.1f} {cx - r*0.96:.1f} {cy - r*0.22:.1f} Z" '
        f'fill="#000000"/>'
    )
