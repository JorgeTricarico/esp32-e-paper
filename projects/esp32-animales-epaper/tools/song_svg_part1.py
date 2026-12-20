#!/usr/bin/env python3
"""
Ilustraciones SVG progresivas (4 etapas, lienzo 1280x820 -> 200x128 1-bit)
para Canciones 0..3:
  0. lechuza  1. golpeteo  2. boton  3. cucu
En TODAS las canciones el protagonista principal ya aparece en Stage 0 (reposo),
con sincronia exacta entre estrofa (P0..P3) y escena visual.
"""

from __future__ import annotations

from typing import Dict

import song_svg_common as c


def svg_clapping_kid(cx: float, foot_y: float, arms_wide: bool = False) -> str:
    """Nene organico de cuerpo entero con chaleco liso (cero rayas detras de manos) y manos bien definidas."""
    sw = 13
    if arms_wide:
        arms_svg = f"""
        <!-- Brazos bien abiertos afuera ('para afuera y adentro') -->
        <path d="M {cx - 60} {foot_y - 262} Q {cx - 128} {foot_y - 275} {cx - 165} {foot_y - 236}"
              fill="none" stroke="#000000" stroke-width="{sw + 13}"/>
        <path d="M {cx - 60} {foot_y - 262} Q {cx - 128} {foot_y - 275} {cx - 165} {foot_y - 236}"
              fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
        <path d="M {cx + 60} {foot_y - 262} Q {cx + 128} {foot_y - 275} {cx + 165} {foot_y - 236}"
              fill="none" stroke="#000000" stroke-width="{sw + 13}"/>
        <path d="M {cx + 60} {foot_y - 262} Q {cx + 128} {foot_y - 275} {cx + 165} {foot_y - 236}"
              fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
        <circle cx="{cx - 172}" cy="{foot_y - 232}" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        <circle cx="{cx + 172}" cy="{foot_y - 232}" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        """
    else:
        arms_svg = f"""
        <!-- Brazos separados del torso con manitos claramente por fuera/arriba del pecho -->
        <path d="M {cx - 60} {foot_y - 262} Q {cx - 118} {foot_y - 245} {cx - 88} {foot_y - 196}"
              fill="none" stroke="#000000" stroke-width="{sw + 13}"/>
        <path d="M {cx - 60} {foot_y - 262} Q {cx - 118} {foot_y - 245} {cx - 88} {foot_y - 196}"
              fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
        <path d="M {cx + 60} {foot_y - 262} Q {cx + 118} {foot_y - 245} {cx + 88} {foot_y - 196}"
              fill="none" stroke="#000000" stroke-width="{sw + 13}"/>
        <path d="M {cx + 60} {foot_y - 262} Q {cx + 118} {foot_y - 245} {cx + 88} {foot_y - 196}"
              fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
        <!-- Manitos redondas con pulgar claro frente a cada lado sin taparse -->
        <circle cx="{cx - 42}" cy="{foot_y - 198}" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        <circle cx="{cx + 42}" cy="{foot_y - 198}" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        """

    return f"""
    <g>
      <ellipse cx="{cx}" cy="{foot_y - 220}" rx="150" ry="215" fill="#FFFFFF" opacity="0.96"/>
      {c.svg_organic_kid_legs(cx, foot_y - 122, foot_y, sitting=False, sw=sw)}
      <!-- Short limpio -->
      <path d="M {cx - 56} {foot_y - 182} Q {cx} {foot_y - 172} {cx + 56} {foot_y - 182}
               L {cx + 66} {foot_y - 114} L {cx + 10} {foot_y - 114} L {cx} {foot_y - 138}
               L {cx - 10} {foot_y - 114} L {cx - 66} {foot_y - 114} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Remera lisa luminosa con cuello redondo para maximo contraste con manos -->
      <path d="M {cx - 62} {foot_y - 284} Q {cx} {foot_y - 300} {cx + 62} {foot_y - 284}
               Q {cx + 70} {foot_y - 228} {cx + 58} {foot_y - 178} L {cx - 58} {foot_y - 178}
               Q {cx - 70} {foot_y - 228} {cx - 62} {foot_y - 284} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 24} {foot_y - 290} Q {cx} {foot_y - 266} {cx + 24} {foot_y - 290}" fill="none" stroke="#000000" stroke-width="10"/>
      {arms_svg}
      <!-- Cabeza + orejitas + pelo -->
      <circle cx="{cx - 78}" cy="{foot_y - 356}" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx + 78}" cy="{foot_y - 356}" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx}" cy="{foot_y - 360}" r="78" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      {c.svg_hair_cap(cx, foot_y - 360, 78, "boy")}
      <circle cx="{cx - 26}" cy="{foot_y - 360}" r="10" fill="#000000"/>
      <circle cx="{cx + 26}" cy="{foot_y - 360}" r="10" fill="#000000"/>
      <path d="M {cx - 28} {foot_y - 320} Q {cx} {foot_y - 298} {cx + 28} {foot_y - 320}" fill="none" stroke="#000000" stroke-width="11"/>
    </g>"""


def svg_clap_burst(cx: float, foot_y: float) -> str:
    """Destellos radiales nitidos entre las manitos aplaudiendo."""
    return f"""
    <g>
      <line x1="{cx}" y1="{foot_y - 232}" x2="{cx}" y2="{foot_y - 262}" stroke="#000000" stroke-width="11"/>
      <line x1="{cx - 28}" y1="{foot_y - 226}" x2="{cx - 50}" y2="{foot_y - 250}" stroke="#000000" stroke-width="10"/>
      <line x1="{cx + 28}" y1="{foot_y - 226}" x2="{cx + 50}" y2="{foot_y - 250}" stroke="#000000" stroke-width="10"/>
    </g>"""


def svg_porcupine(cx: float, foot_y: float) -> str:
    """Erizo adorable con nariz perfectamente pegada sobre el contorno del hocico y 4 patitas nitidas."""
    sw = 13
    quills = (
        f"M {cx - 28} {foot_y - 115} "
        f"L {cx - 8} {foot_y - 172} L {cx + 26} {foot_y - 144} "
        f"L {cx + 58} {foot_y - 190} L {cx + 90} {foot_y - 152} "
        f"L {cx + 132} {foot_y - 180} L {cx + 148} {foot_y - 130} "
        f"L {cx + 186} {foot_y - 140} L {cx + 178} {foot_y - 84} "
        f"L {cx + 196} {foot_y - 48} Q {cx + 112} {foot_y - 18} {cx - 18} {foot_y - 32} Z"
    )
    return f"""
    <g>
      <path d="{quills}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="26"/>
      <ellipse cx="{cx - 18}" cy="{foot_y - 76}" rx="112" ry="68" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="26"/>
      <!-- 4 patitas limpias bien separadas del borde del hocico -->
      <ellipse cx="{cx - 38}" cy="{foot_y - 18}" rx="22" ry="15" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx + 14}" cy="{foot_y - 16}" rx="22" ry="15" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx + 76}" cy="{foot_y - 18}" rx="22" ry="15" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx + 126}" cy="{foot_y - 22}" rx="22" ry="15" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="{quills}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Cara/hocico cuya punta izquierda real llega a cx-106, y=foot_y-60 -->
      <path d="M {cx + 112} {foot_y - 35} C {cx + 134} {foot_y - 118}, {cx + 42} {foot_y - 148}, {cx - 48} {foot_y - 116}
               C {cx - 110} {foot_y - 94}, {cx - 118} {foot_y - 62}, {cx - 100} {foot_y - 38}
               C {cx - 76} {foot_y - 16}, {cx + 50} {foot_y - 16}, {cx + 112} {foot_y - 35} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx + 42}" y1="{foot_y - 108}" x2="{cx + 68}" y2="{foot_y - 128}" stroke="#000000" stroke-width="9"/>
      <line x1="{cx + 85}" y1="{foot_y - 82}" x2="{cx + 118}" y2="{foot_y - 98}" stroke="#000000" stroke-width="9"/>
      <circle cx="{cx + 4}" cy="{foot_y - 124}" r="20" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Nariz negra solapada DIRECTO sobre la punta sin ningun hueco -->
      <circle cx="{cx - 102}" cy="{foot_y - 64}" r="18" fill="#000000"/>
      <circle cx="{cx - 44}" cy="{foot_y - 82}" r="13" fill="#000000"/>
      <circle cx="{cx - 48}" cy="{foot_y - 86}" r="4" fill="#FFFFFF"/>
      <path d="M {cx - 82} {foot_y - 42} Q {cx - 60} {foot_y - 25} {cx - 38} {foot_y - 44}" fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""


def svg_cute_mouse(cx: float, foot_y: float) -> str:
    sw = 13
    return f"""
    <g>
      <path d="M {cx + 82} {foot_y - 48} Q {cx + 148} {foot_y - 64} {cx + 132} {foot_y - 118} Q {cx + 124} {foot_y - 144} {cx + 150} {foot_y - 152}"
            fill="none" stroke="#FFFFFF" stroke-width="24"/>
      <path d="M {cx + 82} {foot_y - 48} Q {cx + 148} {foot_y - 64} {cx + 132} {foot_y - 118} Q {cx + 124} {foot_y - 144} {cx + 150} {foot_y - 152}"
            fill="none" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx + 12}" cy="{foot_y - 76}" rx="108" ry="84" fill="#FFFFFF"/>
      <circle cx="{cx - 40}" cy="{foot_y - 152}" r="40" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx - 40}" cy="{foot_y - 152}" r="20" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>
      <circle cx="{cx + 22}" cy="{foot_y - 160}" r="36" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx + 30}" cy="{foot_y - 68}" rx="72" ry="54" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 74} {foot_y - 68} C {cx - 80} {foot_y - 128}, {cx + 14} {foot_y - 132}, {cx + 26} {foot_y - 72}
               C {cx + 28} {foot_y - 22}, {cx - 78} {foot_y - 20}, {cx - 74} {foot_y - 68} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx - 16}" cy="{foot_y - 14}" rx="25" ry="13" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx + 64}" cy="{foot_y - 14}" rx="25" ry="13" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx - 74}" cy="{foot_y - 68}" r="14" fill="#000000"/>
      <circle cx="{cx - 32}" cy="{foot_y - 92}" r="11" fill="#000000"/>
      <circle cx="{cx - 35}" cy="{foot_y - 95}" r="3.5" fill="#FFFFFF"/>
      <path d="M {cx - 60} {foot_y - 46} Q {cx - 38} {foot_y - 34} {cx - 22} {foot_y - 48}" fill="none" stroke="#000000" stroke-width="9"/>
      <line x1="{cx - 64}" y1="{foot_y - 74}" x2="{cx - 98}" y2="{foot_y - 84}" stroke="#000000" stroke-width="9"/>
      <line x1="{cx - 64}" y1="{foot_y - 64}" x2="{cx - 100}" y2="{foot_y - 60}" stroke="#000000" stroke-width="9"/>
    </g>"""


def svg_martin_crouching(cx: float, foot_y: float) -> str:
    """Martin de cuerpo entero proporcionado (piernas largas, remera curva y manos abiertas)."""
    sw = 13
    return f"""
    <g>
      <ellipse cx="{cx}" cy="{foot_y - 220}" rx="135" ry="215" fill="#FFFFFF" opacity="0.96"/>
      {c.svg_organic_kid_legs(cx, foot_y - 134, foot_y, sitting=False, sw=sw)}
      <path d="M {cx - 56} {foot_y - 196} L {cx + 56} {foot_y - 196} L {cx + 64} {foot_y - 128}
               L {cx + 10} {foot_y - 128} L {cx} {foot_y - 150} L {cx - 10} {foot_y - 128} L {cx - 64} {foot_y - 128} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 60} {foot_y - 296} Q {cx} {foot_y - 310} {cx + 60} {foot_y - 296}
               Q {cx + 68} {foot_y - 242} {cx + 56} {foot_y - 194} L {cx - 56} {foot_y - 194}
               Q {cx - 68} {foot_y - 242} {cx - 60} {foot_y - 296} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 22} {foot_y - 300} Q {cx} {foot_y - 278} {cx + 22} {foot_y - 300}" fill="none" stroke="#000000" stroke-width="10"/>
      <!-- Brazo izquierdo senalando hacia el raton -->
      <path d="M {cx - 60} {foot_y - 280} Q {cx - 110} {foot_y - 248} {cx - 130} {foot_y - 208}"
            fill="none" stroke="#000000" stroke-width="{sw + 12}"/>
      <path d="M {cx - 60} {foot_y - 280} Q {cx - 110} {foot_y - 248} {cx - 130} {foot_y - 208}"
            fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
      <circle cx="{cx - 135}" cy="{foot_y - 202}" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Brazo derecho relajado abajo-afuera -->
      <path d="M {cx + 60} {foot_y - 280} Q {cx + 105} {foot_y - 246} {cx + 96} {foot_y - 206}"
            fill="none" stroke="#000000" stroke-width="{sw + 12}"/>
      <path d="M {cx + 60} {foot_y - 280} Q {cx + 105} {foot_y - 246} {cx + 96} {foot_y - 206}"
            fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
      <circle cx="{cx + 94}" cy="{foot_y - 200}" r="17" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Cabeza mirando al raton -->
      <circle cx="{cx + 76}" cy="{foot_y - 364}" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx - 6}" cy="{foot_y - 368}" r="76" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      {c.svg_hair_cap(cx - 6, foot_y - 368, 76, "boy")}
      <circle cx="{cx - 36}" cy="{foot_y - 368}" r="10" fill="#000000"/>
      <circle cx="{cx + 16}" cy="{foot_y - 368}" r="10" fill="#000000"/>
      <path d="M {cx - 40} {foot_y - 330} Q {cx - 14} {foot_y - 306} {cx + 12} {foot_y - 332}" fill="none" stroke="#000000" stroke-width="11"/>
    </g>"""


def svg_caballero(cx: float, foot_y: float) -> str:
    """Caballero de cuento proporcionado con capa limpia, saco abierto y sombrero de copa."""
    sw = 13
    return f"""
    <g>
      <ellipse cx="{cx}" cy="{foot_y - 220}" rx="142" ry="225" fill="#FFFFFF"/>
      <path d="M {cx + 28} {foot_y - 266} Q {cx + 120} {foot_y - 230} {cx + 128} {foot_y - 102} L {cx + 30} {foot_y - 118} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      {c.svg_organic_kid_legs(cx, foot_y - 138, foot_y, sitting=False, sw=sw)}
      <path d="M {cx - 48} {foot_y - 274} Q {cx} {foot_y - 288} {cx + 48} {foot_y - 274}
               Q {cx + 62} {foot_y - 204} {cx + 58} {foot_y - 134} L {cx - 58} {foot_y - 134}
               Q {cx - 62} {foot_y - 204} {cx - 48} {foot_y - 274} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx}" y1="{foot_y - 270}" x2="{cx}" y2="{foot_y - 134}" stroke="#000000" stroke-width="9"/>
      <!-- Brazo izquierdo saludando -->
      <path d="M {cx - 50} {foot_y - 256} Q {cx - 108} {foot_y - 268} {cx - 120} {foot_y - 314}"
            fill="none" stroke="#000000" stroke-width="{sw + 12}"/>
      <path d="M {cx - 50} {foot_y - 256} Q {cx - 108} {foot_y - 268} {cx - 120} {foot_y - 314}"
            fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
      <circle cx="{cx - 122}" cy="{foot_y - 320}" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx}" cy="{foot_y - 342}" r="64" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="{cx - 50}" y="{foot_y - 462}" width="100" height="72" rx="12" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx - 50}" y1="{foot_y - 408}" x2="{cx + 50}" y2="{foot_y - 408}" stroke="#000000" stroke-width="{sw}"/>
      <rect x="{cx - 84}" y="{foot_y - 396}" width="168" height="20" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx - 22}" cy="{foot_y - 348}" r="9" fill="#000000"/>
      <circle cx="{cx + 20}" cy="{foot_y - 348}" r="9" fill="#000000"/>
      <path d="M {cx - 26} {foot_y - 316} Q {cx} {foot_y - 296} {cx + 22} {foot_y - 316}" fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""


def svg_flower_stand(cx: float, foot_y: float) -> str:
    """Florero con ramito de 3 flores grandes ('vendiendo floreros / pidiole un ramito')."""
    sw = 11
    return f"""
    <g>
      <rect x="{cx - 58}" y="{foot_y - 165}" width="116" height="170" fill="#FFFFFF" opacity="0.95"/>
      <polygon points="{cx - 34},{foot_y - 88} {cx + 34},{foot_y - 88} {cx + 46},{foot_y - 4} {cx - 46},{foot_y - 4}"
               fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="{cx - 40}" y="{foot_y - 104}" width="80" height="18" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx}" y1="{foot_y - 104}" x2="{cx}" y2="{foot_y - 162}" stroke="#000000" stroke-width="10"/>
      <line x1="{cx - 18}" y1="{foot_y - 104}" x2="{cx - 34}" y2="{foot_y - 148}" stroke="#000000" stroke-width="9"/>
      <line x1="{cx + 18}" y1="{foot_y - 104}" x2="{cx + 34}" y2="{foot_y - 148}" stroke="#000000" stroke-width="9"/>
      <circle cx="{cx}" cy="{foot_y - 178}" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx}" cy="{foot_y - 178}" r="7" fill="#000000"/>
      <circle cx="{cx - 38}" cy="{foot_y - 156}" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx + 38}" cy="{foot_y - 156}" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
    </g>"""


def build_part1_svgs() -> Dict[str, str]:
    svgs: Dict[str, str] = {}
    sw = 13

    # ------------------------------------------------------------------
    # 0. LA LECHUZA (crop_mode="top" evita recorte superior + arbol rico en Stage 0!)
    # ------------------------------------------------------------------
    lec_1 = c.nano_base_data_uri("lechuza_1", thicken=3, crop_mode="top")

    l0 = (
        f'<image href="{lec_1}" x="0" y="18" width="{c.W}" height="{c.H}"/>'
        + f'<rect x="0" y="0" width="{c.W}" height="32" fill="#FFFFFF"/>'
        # Base con pastito y honguito acogedor al pie del arbol para 10-13% tinta
        + f'<path d="M -20 755 Q 320 725 640 755 Q 960 785 1300 752 L 1300 840 L -20 840 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        + c.svg_daisy(260, 760, sc=0.72, sw=11)
        + f'<path d="M 415 732 Q 445 675 475 732 Z" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
    )
    svgs["lechuza_0"] = c.wrap_svg(l0)

    l1 = (
        l0
        + c.svg_crescent_moon(1110, 145, 76, sw=13)
        + c.svg_star4(930, 125, 30, sw=11)
        + c.svg_star4(1155, 290, 24, sw=10)
        + c.svg_star4(585, 110, 26, sw=10)
    )
    svgs["lechuza_1"] = c.wrap_svg(l1)

    shhh_bubble = (
        f'<g>'
        f'<rect x="295" y="255" width="310" height="108" rx="38" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="24"/>'
        f'<polygon points="580,315 672,330 565,342" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="16"/>'
        f'<rect x="295" y="255" width="310" height="108" rx="38" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        f'<polygon points="580,315 672,330 565,342" fill="#FFFFFF"/>'
        f'<polyline points="580,315 672,330 565,342" fill="none" stroke="#000000" stroke-width="12"/>'
        f'<text x="450" y="330" text-anchor="middle" font-family="Arial Black, Arial, sans-serif" '
        f'font-weight="900" font-size="56" fill="#000000">¡SHHH!</text>'
        f'</g>'
    )
    l2 = l1 + shhh_bubble
    svgs["lechuza_2"] = c.wrap_svg(l2)

    # P3: silencio nocturno acogedor (conejito/zorrito durmiendo junto al tronco + estrellitas + Zzz, SIN notas!)
    sleeping_critter = f"""
    <g>
      <ellipse cx="1030" cy="742" rx="74" ry="42" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <circle cx="962" cy="726" r="34" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <ellipse cx="950" cy="686" rx="12" ry="22" transform="rotate(-18 950 686)" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <ellipse cx="980" cy="684" rx="12" ry="22" transform="rotate(14 980 684)" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <path d="M 946 728 Q 958 738 970 728" fill="none" stroke="#000000" stroke-width="8"/>
      <text x="1030" y="668" font-family="Arial Black, Arial, sans-serif" font-weight="900" font-size="38" fill="#000000">z z</text>
    </g>"""
    l3 = (
        l2
        + sleeping_critter
        + c.svg_star4(260, 460, 26, sw=10)
        + c.svg_star4(1165, 430, 24, sw=10)
    )
    svgs["lechuza_3"] = c.wrap_svg(l3)

    # ------------------------------------------------------------------
    # 1. GOLPETEO (Cerca solo a izq para despejar erizo, manos nitidas y poses P2/P3)
    # ------------------------------------------------------------------
    fence_left = "".join(
        f'<path d="M {fx} 675 L {fx} 590 L {fx + 20} 562 L {fx + 40} 590 L {fx + 40} 675 Z" '
        f'fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        for fx in (55, 125, 195)
    )
    bush_right = (
        f'<path d="M 1110 675 C 1105 620 1165 600 1190 630 C 1220 595 1275 620 1270 675 Z" '
        f'fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
    )
    g_bg = (
        c.svg_cloud_fluffy(475, 138, sc=0.76, sw=sw)
        + c.svg_cloud_fluffy(1085, 138, sc=0.74, sw=sw)
        + f'<path d="M -20 675 Q 320 622 660 668 Q 980 625 1300 675 L 1300 840 L -20 840 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        + f'<line x1="45" y1="628" x2="245" y2="628" stroke="#000000" stroke-width="10"/>'
        + fence_left
        + bush_right
        + f'<path d="M -20 715 Q 640 668 1300 715 L 1300 840 L -20 840 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        + c.svg_daisy(145, 725, sc=0.86, sw=12)
        + c.svg_daisy(265, 712, sc=0.70, sw=12)
    )

    svgs["golpeteo_0"] = c.wrap_svg(g_bg + svg_clapping_kid(505, 735, arms_wide=False))

    g1 = g_bg + svg_clapping_kid(505, 735, arms_wide=False) + svg_clap_burst(505, 735) + c.svg_sun_happy(170, 145, r=60, rays=10, sw=12)
    svgs["golpeteo_1"] = c.wrap_svg(g1)

    g2 = g1 + svg_porcupine(930, 742)
    svgs["golpeteo_2"] = c.wrap_svg(g2)

    butterfly_g = """
    <g transform="translate(800, 290)">
      <ellipse cx="0" cy="0" rx="50" ry="42" fill="#FFFFFF"/>
      <path d="M -6 -4 C -56 -56, -68 12, -8 14 Z" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M 6 -4 C 56 -56, 68 12, 8 14 Z" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M -4 14 C -44 16, -40 54, -4 36 Z" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M 4 14 C 44 16, 40 54, 4 36 Z" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <rect x="-7" y="-18" width="14" height="56" rx="7" fill="#000000"/>
      <path d="M -3 -16 Q -14 -38 -26 -35" fill="none" stroke="#000000" stroke-width="8"/>
      <path d="M 3 -16 Q 14 -38 26 -35" fill="none" stroke="#000000" stroke-width="8"/>
    </g>"""

    g3 = (
        g_bg
        + svg_clapping_kid(505, 735, arms_wide=True)
        + c.svg_sun_happy(170, 145, r=60, rays=10, sw=12)
        + svg_porcupine(930, 742)
        + butterfly_g
        + c.svg_note_eighth(700, 295, sc=0.95, double=True)
        + c.svg_note_eighth(965, 275, sc=0.90, double=False)
    )
    svgs["golpeteo_3"] = c.wrap_svg(g3)

    # ------------------------------------------------------------------
    # 2. DEBAJO DE UN BOTON (Cuadrito sutil de pared + Martin proporcionado)
    # ------------------------------------------------------------------
    bot_0 = c.nano_base_data_uri("boton_0", thicken=3, crop_mode="bottom")
    spr_queso, qw, qh = c.project_sprite_data_uri("assets/abc_sprites/queso_a.png", halo_px=12)

    wall_frame = (
        f'<g>'
        f'<rect x="930" y="95" width="175" height="125" rx="12" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        f'<rect x="948" y="112" width="139" height="91" rx="6" fill="#FFFFFF" stroke="#000000" stroke-width="6"/>'
        + c.svg_note_eighth(1002, 182, sc=0.65, double=False)
        + f'</g>'
    )
    b_floor = (
        f'<image href="{bot_0}" x="-105" y="0" width="{c.W}" height="{c.H}"/>'
        f'<rect x="435" y="645" width="845" height="180" fill="#FFFFFF"/>'
        f'<line x1="415" y1="685" x2="1280" y2="685" stroke="#000000" stroke-width="12"/>'
        f'<line x1="415" y1="748" x2="1280" y2="748" stroke="#000000" stroke-width="9"/>'
        f'<line x1="760" y1="685" x2="730" y2="748" stroke="#000000" stroke-width="9"/>'
        f'<line x1="1060" y1="685" x2="1030" y2="748" stroke="#000000" stroke-width="9"/>'
        + wall_frame
    )
    b0 = b_floor + svg_cute_mouse(540, 705)
    svgs["boton_0"] = c.wrap_svg(b0)

    b1 = b0 + c.svg_img(spr_queso, 795, 665, qw, qh, 108)
    svgs["boton_1"] = c.wrap_svg(b1)

    b2 = b1 + svg_martin_crouching(1075, 718)
    svgs["boton_2"] = c.wrap_svg(b2)

    b3 = (
        b2
        + c.svg_heart(705, 255, sc=1.05, sw=12)
        + c.svg_note_eighth(515, 210, sc=0.98, double=True)
        + c.svg_note_eighth(855, 200, sc=0.92, double=False)
        + c.svg_star4(1175, 170, 26, sw=10)
        + c.svg_star4(325, 175, 26, sw=10)
    )
    svgs["boton_3"] = c.wrap_svg(b3)

    # ------------------------------------------------------------------
    # 3. CUCU CANTABA LA RANA (sapo_b intacto + caballero en P1 + florero en P2!)
    # ------------------------------------------------------------------
    spr_sapo_a, saw, sah = c.project_sprite_data_uri(
        "assets/custom_sprites/sapo_a.png", halo_px=12, mask_boxes_pct=[(0.0, 0.85, 1.0, 1.0)]
    )
    # Exacto para sapo_b (168x128): globo '¡CROAC!' ocupa x>=0.62, y<=0.38; rana termina x<=0.60 arriba
    spr_sapo_b, sbw, sbh = c.project_sprite_data_uri(
        "assets/custom_sprites/sapo_b.png", halo_px=12, mask_boxes_pct=[(0.62, 0.0, 1.0, 0.38), (0.0, 0.85, 1.0, 1.0)]
    )

    pond_bg = f"""
    <g>
      <path d="M 740 628 C 860 580, 1080 585, 1300 612 L 1300 840 L 660 840 Q 705 718 740 628 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M -20 595 Q 360 562 775 608" fill="none" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="775" cy="705" rx="34" ry="18" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <ellipse cx="835" cy="732" rx="22" ry="12" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <path d="M 92 628 Q 84 468 105 352" fill="none" stroke="#000000" stroke-width="{sw}"/>
      <rect x="92" y="322" width="26" height="76" rx="13" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M 155 628 Q 168 492 180 392" fill="none" stroke="#000000" stroke-width="{sw}"/>
      <rect x="166" y="356" width="24" height="68" rx="12" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M 65 628 Q 40 520 34 445" fill="none" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 122 622 Q 190 528 225 478" fill="none" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 160 735 Q 290 714 420 735" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 480 698 Q 585 680 675 698" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 320 782 Q 450 762 590 782" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 595 648 A 195 54 0 1 1 560 612 L 420 645 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
    </g>"""

    lotus = (
        f'<g>'
        f'<ellipse cx="185" cy="672" rx="52" ry="18" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        f'<path d="M 165 668 Q 185 615 205 668 Z" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        f'<path d="M 148 670 Q 152 630 175 662" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        f'<path d="M 222 670 Q 218 630 195 662" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        f'</g>'
    )

    c0 = (
        pond_bg
        + lotus
        + c.svg_sun_happy(205, 160, r=58, rays=10, sw=12)
        + c.svg_cloud_fluffy(535, 150, sc=0.72, sw=12)
        + c.svg_img(spr_sapo_a, 420, 514, saw, sah, 272)
    )
    svgs["cucu_0"] = c.wrap_svg(c0)

    # P1: "paso un caballero de capa y sombrero" -> Caballero aparece en P1!
    c1 = c0 + svg_caballero(1045, 678)
    svgs["cucu_1"] = c.wrap_svg(c1)

    # P2: "paso una senora, paso un marinero vendiendo floreros" -> Florero con ramito de flores!
    c2 = c1 + svg_flower_stand(785, 676)
    svgs["cucu_2"] = c.wrap_svg(c2)

    # P3: "pidiole un ramito... se puso a llorar" -> sapo_b intacto + lagrimita expresiva + corcheas suaves claras lejos de la nube
    tear = (
        f'<path d="M 488 475 Q 515 512 488 528 Q 465 512 488 475 Z" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>'
    )
    c3 = (
        pond_bg
        + lotus
        + c.svg_sun_happy(205, 160, r=58, rays=10, sw=12)
        + c.svg_cloud_fluffy(535, 150, sc=0.72, sw=12)
        + c.svg_img(spr_sapo_b, 420, 510, sbw, sbh, 278)
        + tear
        + svg_flower_stand(785, 676)
        + svg_caballero(1045, 678)
        + c.svg_note_eighth(655, 325, sc=0.92, double=True)
    )
    svgs["cucu_3"] = c.wrap_svg(c3)

    return svgs
