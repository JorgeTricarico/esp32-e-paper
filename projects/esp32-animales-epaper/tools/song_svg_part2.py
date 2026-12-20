#!/usr/bin/env python3
"""
Ilustraciones SVG progresivas (4 etapas, lienzo 1280x820 -> 200x128 1-bit)
para Canciones 4..7:
  4. barquito  5. tapita  6. sol  7. quiero
En TODAS las canciones el protagonista principal ya aparece en Stage 0 (reposo),
con sincronia exacta entre estrofa (P0..P3) y escena visual.
"""

from __future__ import annotations

from typing import Dict

import song_svg_common as c


def svg_cute_whale(cx: float, cy: float) -> str:
    sw = 13
    body = (
        f"M {cx - 110} {cy + 16} "
        f"C {cx - 114} {cy - 84}, {cx + 38} {cy - 90}, {cx + 62} {cy - 16} "
        f"Q {cx + 98} {cy - 16} {cx + 112} {cy - 58} "
        f"Q {cx + 142} {cy - 78} {cx + 144} {cy - 48} "
        f"Q {cx + 128} {cy - 20} {cx + 154} {cy + 4} "
        f"Q {cx + 140} {cy + 28} {cx + 106} {cy + 10} "
        f"Q {cx + 80} {cy + 44} {cx - 28} {cy + 52} "
        f"C {cx - 86} {cy + 54}, {cx - 108} {cy + 38}, {cx - 110} {cy + 16} Z"
    )
    return f"""
    <g>
      <path d="{body}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="28"/>
      <path d="M {cx - 26} {cy - 70} Q {cx - 32} {cy - 126} {cx - 76} {cy - 132}" fill="none" stroke="#FFFFFF" stroke-width="22"/>
      <path d="M {cx - 20} {cy - 70} Q {cx - 10} {cy - 126} {cx + 32} {cy - 132}" fill="none" stroke="#FFFFFF" stroke-width="22"/>
      <path d="M {cx - 26} {cy - 70} Q {cx - 32} {cy - 126} {cx - 76} {cy - 132}" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M {cx - 20} {cy - 70} Q {cx - 10} {cy - 126} {cx + 32} {cy - 132}" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="{body}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx - 58}" cy="{cy - 8}" r="12" fill="#000000"/>
      <circle cx="{cx - 62}" cy="{cy - 12}" r="4" fill="#FFFFFF"/>
      <path d="M {cx - 102} {cy + 24} Q {cx - 66} {cy + 38} {cx - 38} {cy + 22}" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M {cx - 14} {cy + 46} Q {cx + 20} {cy + 40} {cx + 46} {cy + 22}" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""


def svg_jumping_fish(cx: float, cy: float) -> str:
    """Pecito grande y simpatico saltando LIBRE por encima de las olas (halo limpio)."""
    sw = 12
    return f"""
    <g>
      <ellipse cx="{cx}" cy="{cy}" rx="56" ry="34" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="22"/>
      <polygon points="{cx - 48},{cy} {cx - 82},{cy - 28} {cx - 82},{cy + 28}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="18"/>
      <polygon points="{cx - 48},{cy} {cx - 82},{cy - 28} {cx - 82},{cy + 28}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx}" cy="{cy}" rx="56" ry="34" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="{cx + 24}" cy="{cy - 8}" r="8" fill="#000000"/>
      <path d="M {cx + 14} {cy + 12} Q {cx + 28} {cy + 20} {cx + 42} {cy + 10}" fill="none" stroke="#000000" stroke-width="9"/>
      <circle cx="{cx + 66}" cy="{cy - 28}" r="9" fill="#FFFFFF" stroke="#000000" stroke-width="8"/>
    </g>"""


def svg_brujita_tapita(cx: float, foot_y: float) -> str:
    sw = 13
    return f"""
    <g>
      <ellipse cx="{cx}" cy="{foot_y - 205}" rx="135" ry="215" fill="#FFFFFF"/>
      <!-- Escobita inclinada con base elevada sobre el pasto -->
      <line x1="{cx - 48}" y1="{foot_y - 212}" x2="{cx - 94}" y2="{foot_y - 36}" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 116} {foot_y - 52} L {cx - 72} {foot_y - 40} L {cx - 78} {foot_y - 10} L {cx - 128} {foot_y - 22} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <ellipse cx="{cx - 28}" cy="{foot_y - 10}" rx="25" ry="13" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx + 26}" cy="{foot_y - 10}" rx="25" ry="13" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 36} {foot_y - 188} L {cx + 36} {foot_y - 188} L {cx + 72} {foot_y - 40} L {cx - 72} {foot_y - 40} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 24} {foot_y - 98} Q {cx} {foot_y - 82} {cx + 24} {foot_y - 98}" fill="none" stroke="#000000" stroke-width="9"/>
      <path d="M {cx - 40} {foot_y - 168} Q {cx - 66} {foot_y - 140} {cx - 58} {foot_y - 116}"
            fill="none" stroke="#000000" stroke-width="{sw + 11}"/>
      <path d="M {cx - 40} {foot_y - 168} Q {cx - 66} {foot_y - 140} {cx - 58} {foot_y - 116}"
            fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
      <circle cx="{cx - 58}" cy="{foot_y - 113}" r="16" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M {cx + 40} {foot_y - 168} Q {cx + 82} {foot_y - 146} {cx + 110} {foot_y - 160}"
            fill="none" stroke="#000000" stroke-width="{sw + 11}"/>
      <path d="M {cx + 40} {foot_y - 168} Q {cx + 82} {foot_y - 146} {cx + 110} {foot_y - 160}"
            fill="none" stroke="#FFFFFF" stroke-width="{sw - 4}"/>
      <line x1="{cx + 110}" y1="{foot_y - 160}" x2="{cx + 156}" y2="{foot_y - 196}" stroke="#000000" stroke-width="10"/>
      <circle cx="{cx + 110}" cy="{foot_y - 160}" r="15" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M {cx - 78} {foot_y - 234} Q {cx - 88} {foot_y - 186} {cx - 54} {foot_y - 192}" fill="none" stroke="#000000" stroke-width="13"/>
      <path d="M {cx + 78} {foot_y - 234} Q {cx + 88} {foot_y - 186} {cx + 54} {foot_y - 192}" fill="none" stroke="#000000" stroke-width="13"/>
      <circle cx="{cx}" cy="{foot_y - 248}" r="66" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 62} {foot_y - 300} Q {cx - 26} {foot_y - 418} {cx + 52} {foot_y - 434} Q {cx + 32} {foot_y - 362} {cx + 62} {foot_y - 300} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx}" cy="{foot_y - 300}" rx="108" ry="22" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="{cx - 22}" y="{foot_y - 338}" width="44" height="24" rx="5" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <circle cx="{cx - 23}" cy="{foot_y - 252}" r="10" fill="#000000"/>
      <circle cx="{cx + 23}" cy="{foot_y - 252}" r="10" fill="#000000"/>
      <path d="M {cx - 25} {foot_y - 218} Q {cx} {foot_y - 196} {cx + 25} {foot_y - 218}" fill="none" stroke="#000000" stroke-width="11"/>
    </g>"""


def svg_cauldron(cx: float, foot_y: float) -> str:
    sw = 13
    return f"""
    <g>
      <circle cx="{cx}" cy="{foot_y - 82}" r="88" fill="#FFFFFF"/>
      <line x1="{cx - 56}" y1="{foot_y - 6}" x2="{cx + 56}" y2="{foot_y + 2}" stroke="#000000" stroke-width="12"/>
      <line x1="{cx - 50}" y1="{foot_y + 2}" x2="{cx + 50}" y2="{foot_y - 8}" stroke="#000000" stroke-width="12"/>
      <line x1="{cx - 40}" y1="{foot_y - 28}" x2="{cx - 50}" y2="{foot_y - 4}" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx + 40}" y1="{foot_y - 28}" x2="{cx + 50}" y2="{foot_y - 4}" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="{cx}" cy="{foot_y - 74}" rx="70" ry="58" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="{cx - 60}" y="{foot_y - 144}" width="120" height="24" rx="12" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 68} {foot_y - 102} Q {cx - 92} {foot_y - 102} {cx - 88} {foot_y - 74}" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M {cx + 68} {foot_y - 102} Q {cx + 92} {foot_y - 102} {cx + 88} {foot_y - 74}" fill="none" stroke="#000000" stroke-width="11"/>
      <circle cx="{cx - 18}" cy="{foot_y - 174}" r="14" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <circle cx="{cx + 16}" cy="{foot_y - 200}" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <circle cx="{cx - 6}" cy="{foot_y - 232}" r="12" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>
    </g>"""


def svg_cork_boat_waves(cx: float, foot_y: float) -> str:
    """Corchito redondo navegando sobre el mar ('en un corcho redondo se lanzo al mar')."""
    sw = 11
    return f"""
    <g>
      <rect x="{cx - 125}" y="{foot_y - 110}" width="250" height="145" fill="#FFFFFF"/>
      <polygon points="{cx - 58},{foot_y - 30} {cx + 58},{foot_y - 30} {cx + 46},{foot_y + 22} {cx - 46},{foot_y + 22}"
               fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx}" y1="{foot_y - 30}" x2="{cx}" y2="{foot_y - 108}" stroke="#000000" stroke-width="10"/>
      <polygon points="{cx},{foot_y - 106} {cx + 54},{foot_y - 52} {cx},{foot_y - 42}"
               fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <path d="M {cx - 108} {foot_y + 24} Q {cx - 54} {foot_y + 6} {cx} {foot_y + 24} Q {cx + 54} {foot_y + 42} {cx + 108} {foot_y + 24}"
            fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M {cx - 88} {foot_y + 50} Q {cx - 34} {foot_y + 34} {cx + 20} {foot_y + 50} Q {cx + 68} {foot_y + 64} {cx + 104} {foot_y + 48}"
            fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""


def svg_chicks_flock(start_x: float, foot_y: float) -> str:
    """Cuatro pollitos redondos simpaticos picoteando juntos ('cinco pollitos')."""
    out = ['<g>']
    for i in range(4):
        px = start_x + i * 64
        py = foot_y - (4 if i % 2 else 0)
        out.append(f'<ellipse cx="{px}" cy="{py - 18}" rx="20" ry="16" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>')
        out.append(f'<circle cx="{px + 12}" cy="{py - 34}" r="13" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>')
        out.append(f'<polygon points="{px + 23},{py - 36} {px + 33},{py - 33} {px + 23},{py - 29}" fill="#000000"/>')
        out.append(f'<circle cx="{px + 15}" cy="{py - 36}" r="3.5" fill="#000000"/>')
        out.append(f'<line x1="{px - 6}" y1="{py - 2}" x2="{px - 6}" y2="{py + 8}" stroke="#000000" stroke-width="7"/>')
        out.append(f'<line x1="{px + 6}" y1="{py - 2}" x2="{px + 6}" y2="{py + 8}" stroke="#000000" stroke-width="7"/>')
    out.append('</g>')
    return "".join(out)


def svg_cute_snail(cx: float, foot_y: float) -> str:
    sw = 11
    return f"""
    <g>
      <ellipse cx="{cx}" cy="{foot_y - 34}" rx="76" ry="42" fill="#FFFFFF"/>
      <circle cx="{cx - 12}" cy="{foot_y - 44}" r="38" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx - 12} {foot_y - 44} m -16 0 a 16 16 0 1 1 32 0 a 10 10 0 1 1 -20 0"
            fill="none" stroke="#000000" stroke-width="8"/>
      <path d="M {cx - 58} {foot_y - 6} Q {cx} {foot_y - 26} {cx + 58} {foot_y - 12}
               Q {cx + 68} {foot_y - 44} {cx + 46} {foot_y - 54}
               Q {cx + 26} {foot_y - 52} {cx + 26} {foot_y - 18} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx + 40}" y1="{foot_y - 52}" x2="{cx + 34}" y2="{foot_y - 76}" stroke="#000000" stroke-width="8"/>
      <line x1="{cx + 54}" y1="{foot_y - 48}" x2="{cx + 62}" y2="{foot_y - 72}" stroke="#000000" stroke-width="8"/>
      <circle cx="{cx + 34}" cy="{foot_y - 78}" r="7" fill="#000000"/>
      <circle cx="{cx + 62}" cy="{foot_y - 74}" r="7" fill="#000000"/>
      <circle cx="{cx + 50}" cy="{foot_y - 34}" r="5" fill="#000000"/>
    </g>"""


def svg_beach_umbrella_and_bucket() -> str:
    """Sombrilla a la izquierda cuyo palo cae libre (x=420, LEJOS del niño x=605!) + balde con pala."""
    sw = 13
    return f"""
    <g>
      <line x1="395" y1="240" x2="460" y2="680" stroke="#FFFFFF" stroke-width="26"/>
      <line x1="395" y1="240" x2="460" y2="680" stroke="#000000" stroke-width="{sw}"/>
      <g transform="rotate(-11 395 250)">
        <path d="M 215 362 C 235 202, 555 202, 575 362 Q 515 336 455 362 Q 395 336 335 362 Q 275 336 215 362 Z"
              fill="#FFFFFF" stroke="#FFFFFF" stroke-width="22"/>
        <path d="M 215 362 C 235 202, 555 202, 575 362 Q 515 336 455 362 Q 395 336 335 362 Q 275 336 215 362 Z"
              fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        <path d="M 395 242 Q 348 290 335 362" fill="none" stroke="#000000" stroke-width="11"/>
        <path d="M 395 242 Q 442 290 455 362" fill="none" stroke="#000000" stroke-width="11"/>
        <circle cx="395" cy="234" r="13" fill="#000000"/>
      </g>

      <g>
        <line x1="108" y1="620" x2="148" y2="548" stroke="#000000" stroke-width="10"/>
        <circle cx="154" cy="538" r="14" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
        <polygon points="62,620 154,620 142,716 74,716" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        <rect x="55" y="604" width="106" height="18" rx="9" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        <path d="M 62 616 Q 108 666 154 616" fill="none" stroke="#000000" stroke-width="9"/>
      </g>
    </g>"""


def svg_two_friends_standing(cx: float, foot_y: float) -> str:
    """Dos amigos DE PIE con piernas reales, shorts/vestido, zapatillas y manos tomadas."""
    sw = 12
    kx1 = cx - 72
    kx2 = cx + 72

    def one_kid(kx: float, is_girl: bool) -> str:
        hair = c.svg_hair_cap(kx, foot_y - 285, 56, "bob" if is_girl else "boy")
        outfit = (
            f'<path d="M {kx - 36} {foot_y - 222} L {kx + 36} {foot_y - 222} L {kx + 56} {foot_y - 98} L {kx - 56} {foot_y - 98} Z" '
            f'fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
            f'<path d="M {kx - 20} {foot_y - 220} Q {kx} {foot_y - 200} {kx + 20} {foot_y - 220}" fill="none" stroke="#000000" stroke-width="9"/>'
            if is_girl else
            f'<path d="M {kx - 42} {foot_y - 146} L {kx + 42} {foot_y - 146} L {kx + 48} {foot_y - 92} '
            f'L {kx + 8} {foot_y - 92} L {kx} {foot_y - 110} L {kx - 8} {foot_y - 92} L {kx - 48} {foot_y - 92} Z" '
            f'fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
            f'<path d="M {kx - 44} {foot_y - 224} Q {kx} {foot_y - 236} {kx + 44} {foot_y - 224} '
            f'L {kx + 48} {foot_y - 146} L {kx - 48} {foot_y - 146} Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
            f'<line x1="{kx - 44}" y1="{foot_y - 178}" x2="{kx + 44}" y2="{foot_y - 178}" stroke="#000000" stroke-width="8"/>'
        )
        return f"""
        <g>
          <ellipse cx="{kx}" cy="{foot_y - 180}" rx="74" ry="185" fill="#FFFFFF"/>
          {c.svg_organic_kid_legs(kx, foot_y - 96, foot_y, sitting=False, sw=sw)}
          {outfit}
          {hair}
          <circle cx="{kx}" cy="{foot_y - 285}" r="56" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
          {c.svg_hair_cap(kx, foot_y - 285, 56, "bob" if is_girl else "boy")}
          <circle cx="{kx - 18}" cy="{foot_y - 285}" r="8" fill="#000000"/>
          <circle cx="{kx + 18}" cy="{foot_y - 285}" r="8" fill="#000000"/>
          <path d="M {kx - 18} {foot_y - 256} Q {kx} {foot_y - 240} {kx + 18} {foot_y - 256}" fill="none" stroke="#000000" stroke-width="9"/>
        </g>"""

    hands_joined = f"""
    <g>
      <path d="M {kx1 + 42} {foot_y - 208} Q {cx} {foot_y - 184} {kx2 - 42} {foot_y - 208}"
            fill="none" stroke="#000000" stroke-width="11"/>
      <circle cx="{cx}" cy="{foot_y - 196}" r="14" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <path d="M {kx1 - 42} {foot_y - 208} Q {kx1 - 70} {foot_y - 178} {kx1 - 48} {foot_y - 148}"
            fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M {kx2 + 42} {foot_y - 208} Q {kx2 + 70} {foot_y - 178} {kx2 + 48} {foot_y - 148}"
            fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""
    return one_kid(kx1, False) + one_kid(kx2, True) + hands_joined


def svg_cute_bicycle(cx: float, foot_y: float) -> str:
    sw = 12
    r = 52
    return f"""
    <g>
      <circle cx="{cx - 80}" cy="{foot_y - r}" r="{r + 12}" fill="#FFFFFF"/>
      <circle cx="{cx + 80}" cy="{foot_y - r}" r="{r + 12}" fill="#FFFFFF"/>
      <circle cx="{cx - 80}" cy="{foot_y - r}" r="{r}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx - 128}" y1="{foot_y - r}" x2="{cx - 32}" y2="{foot_y - r}" stroke="#000000" stroke-width="7"/>
      <line x1="{cx - 80}" y1="{foot_y - r - 48}" x2="{cx - 80}" y2="{foot_y - r + 48}" stroke="#000000" stroke-width="7"/>
      <circle cx="{cx - 80}" cy="{foot_y - r}" r="13" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>
      <circle cx="{cx + 80}" cy="{foot_y - r}" r="{r}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx + 32}" y1="{foot_y - r}" x2="{cx + 128}" y2="{foot_y - r}" stroke="#000000" stroke-width="7"/>
      <line x1="{cx + 80}" y1="{foot_y - r - 48}" x2="{cx + 80}" y2="{foot_y - r + 48}" stroke="#000000" stroke-width="7"/>
      <circle cx="{cx + 80}" cy="{foot_y - r}" r="13" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>
      <polygon points="{cx - 80},{foot_y - r} {cx - 16},{foot_y - r - 66} {cx + 58},{foot_y - r - 66} {cx},{foot_y - r}"
               fill="none" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx - 16}" y1="{foot_y - r - 66}" x2="{cx - 26}" y2="{foot_y - r - 96}" stroke="#000000" stroke-width="{sw}"/>
      <rect x="{cx - 46}" y="{foot_y - r - 108}" width="44" height="14" rx="7" fill="#000000"/>
      <line x1="{cx + 80}" y1="{foot_y - r}" x2="{cx + 52}" y2="{foot_y - r - 108}" stroke="#000000" stroke-width="{sw}"/>
      <path d="M {cx + 38} {foot_y - r - 108} Q {cx + 66} {foot_y - r - 116} {cx + 80} {foot_y - r - 96}" fill="none" stroke="#000000" stroke-width="{sw}"/>
    </g>"""


def svg_sandcastle(cx: float, foot_y: float) -> str:
    sw = 12
    return f"""
    <g>
      <rect x="{cx - 82}" y="{foot_y - 170}" width="164" height="175" fill="#FFFFFF" opacity="0.95"/>
      <rect x="{cx - 60}" y="{foot_y - 98}" width="32" height="86" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="{cx + 28}" y="{foot_y - 98}" width="32" height="86" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="{cx - 32}" y="{foot_y - 134}" width="64" height="122" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <polygon points="{cx - 66},{foot_y - 98} {cx - 44},{foot_y - 128} {cx - 22},{foot_y - 98}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <polygon points="{cx + 22},{foot_y - 98} {cx + 44},{foot_y - 128} {cx + 66},{foot_y - 98}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="{cx}" y1="{foot_y - 134}" x2="{cx}" y2="{foot_y - 184}" stroke="#000000" stroke-width="10"/>
      <polygon points="{cx},{foot_y - 184} {cx + 38},{foot_y - 168} {cx},{foot_y - 152}" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <path d="M {cx - 14} {foot_y - 12} L {cx - 14} {foot_y - 50} A 14 14 0 0 1 {cx + 14} {foot_y - 50} L {cx + 14} {foot_y - 12} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <path d="M {cx - 82} {foot_y - 8} Q {cx} {foot_y - 20} {cx + 82} {foot_y - 8}" fill="none" stroke="#000000" stroke-width="11"/>
    </g>"""


def build_part2_svgs() -> Dict[str, str]:
    svgs: Dict[str, str] = {}
    sw = 13

    # ------------------------------------------------------------------
    # 4. EL BARQUITO (Barco completo + nube intacta con margen superior >= 45px!)
    # ------------------------------------------------------------------
    bar_1 = c.nano_base_data_uri("barquito_1", thicken=3, crop_mode="bottom")
    b0 = (
        f'<image href="{bar_1}" x="105" y="65" width="1070" height="690"/>'
        # Tapar resto de nube cortada arriba-izq del raster y continuar olas suavemente hasta bordes x=0..1280
        + f'<rect x="0" y="0" width="460" height="190" fill="#FFFFFF"/>'
        + f'<rect x="0" y="545" width="128" height="275" fill="#FFFFFF"/>'
        + f'<rect x="1152" y="545" width="128" height="275" fill="#FFFFFF"/>'
        + f'<path d="M -20 622 Q 80 595 160 618" fill="none" stroke="#000000" stroke-width="12"/>'
        + f'<path d="M -20 692 Q 90 665 180 688" fill="none" stroke="#000000" stroke-width="12"/>'
        + f'<path d="M 1110 618 Q 1200 595 1300 622" fill="none" stroke="#000000" stroke-width="12"/>'
        + f'<path d="M 1110 688 Q 1200 665 1300 692" fill="none" stroke="#000000" stroke-width="12"/>'
        + c.svg_cloud_fluffy(225, 132, sc=0.78, sw=12)
        + c.svg_gull(915, 180, sc=0.95, sw=11)
    )
    svgs["barquito_0"] = c.wrap_svg(b0)

    b1 = (
        b0
        + c.svg_gull(765, 225, sc=0.82, sw=10)
        + svg_jumping_fish(185, 475)
    )
    svgs["barquito_1"] = c.wrap_svg(b1)

    b2 = b1 + svg_cute_whale(945, 625)
    svgs["barquito_2"] = c.wrap_svg(b2)

    b3 = (
        b2
        + c.svg_sun_happy(1090, 148, r=58, rays=10, sw=12)
        + c.svg_note_eighth(770, 345, sc=0.92, double=True)
        + c.svg_note_eighth(885, 310, sc=0.86, double=False)
    )
    svgs["barquito_3"] = c.wrap_svg(b3)

    # ------------------------------------------------------------------
    # 5. BRUJITA TAPITA (Sin garabato abajo-izq, sin puerta en tapon, P3 con corcho en mar!)
    # ------------------------------------------------------------------
    tap_0 = c.nano_base_data_uri("tapita_0", thicken=3, crop_mode="bottom")
    spr_gato, gaw, gah = c.project_sprite_data_uri("assets/custom_sprites/gato_a.png", halo_px=12)

    t_base = (
        f'<image href="{tap_0}" x="-25" y="0" width="{c.W}" height="{c.H}"/>'
        # Tapar garabato inferior izquierdo (x=0..480, y=640..820) y la derecha de x=530
        + f'<rect x="0" y="645" width="490" height="175" fill="#FFFFFF"/>'
        + f'<rect x="520" y="635" width="760" height="185" fill="#FFFFFF"/>'
        # Tapar puerta completa del tapon ("sin puerta ni balcon") sin trazos rotos y dejar vetas de corcho
        + f'<rect x="190" y="452" width="106" height="164" rx="22" fill="#FFFFFF"/>'
        + f'<path d="M 212 520 Q 243 512 275 520" fill="none" stroke="#000000" stroke-width="8"/>'
        + f'<path d="M 218 558 Q 248 564 276 556" fill="none" stroke="#000000" stroke-width="8"/>'
        + f'<path d="M -20 652 Q 250 632 525 654 Q 890 704 1290 676" fill="none" stroke="#000000" stroke-width="12"/>'
        + c.svg_crescent_moon(1110, 140, 68, sw=12)
        + svg_brujita_tapita(605, 692)
    )
    svgs["tapita_0"] = c.wrap_svg(t_base)

    t1 = (
        t_base
        + c.svg_star4(520, 185, 28, sw=10)
        + c.svg_star4(815, 165, 26, sw=10)
        + c.svg_star4(975, 250, 22, sw=9)
    )
    svgs["tapita_1"] = c.wrap_svg(t1)

    t2 = (
        t1
        + svg_cauldron(870, 702)
        + c.svg_img(spr_gato, 1085, 608, gaw, gah, 182, flip_x=True)
    )
    svgs["tapita_2"] = c.wrap_svg(t2)

    # P3: "en un corcho redondo se lanzo al mar" -> aparece el corchito navegando en las olas!
    t3 = (
        t1
        + svg_cauldron(825, 702)
        + c.svg_img(spr_gato, 975, 612, gaw, gah, 170, flip_x=True)
        + svg_cork_boat_waves(1155, 695)
        + c.svg_note_eighth(895, 215, sc=0.92, double=True)
    )
    svgs["tapita_3"] = c.wrap_svg(t3)

    # ------------------------------------------------------------------
    # 6. SOL SOLECITO (Stage 0 rico >=10%, P1 luna+pollitos, P2 caracol+flores, P3 arcoiris alto!)
    # ------------------------------------------------------------------
    sol_0 = c.nano_base_data_uri("sol_0", thicken=3, crop_mode="bottom")
    sun_el = c.svg_sun_happy(640, 265, r=56, rays=10, sw=12)
    clouds_el = c.svg_cloud_fluffy(270, 235, sc=0.88, sw=12) + c.svg_cloud_fluffy(1010, 235, sc=0.88, sw=12)
    fence_s = "".join(
        f'<path d="M {fx} 635 L {fx} 585 L {fx + 14} 568 L {fx + 28} 585 L {fx + 28} 635 Z" '
        f'fill="#FFFFFF" stroke="#000000" stroke-width="9"/>'
        for fx in (365, 415, 465, 515)
    )

    s0 = (
        f'<image href="{sol_0}" x="0" y="25" width="{c.W}" height="{c.H}"/>'
        + f'<rect x="0" y="0" width="{c.W}" height="380" fill="#FFFFFF" opacity="0.0"/>'
        + f'<line x1="355" y1="605" x2="555" y2="605" stroke="#000000" stroke-width="9"/>'
        + fence_s
        + clouds_el
        + sun_el
    )
    svgs["sol_0"] = c.wrap_svg(s0)

    # P1: "Luna lunera, cascabelera, cinco pollitos"
    s1 = s0 + c.svg_crescent_moon(1135, 118, 44, sw=10) + svg_chicks_flock(385, 725)
    svgs["sol_1"] = c.wrap_svg(s1)

    # P2: "Caracol, caracol, a la una sale el sol" -> caracol + margaritas bien espaciadas!
    s2 = (
        s1
        + c.svg_daisy(720, 728, sc=0.72, sw=11)
        + c.svg_daisy(815, 738, sc=0.66, sw=11)
        + svg_cute_snail(985, 725)
    )
    svgs["sol_2"] = c.wrap_svg(s2)

    # P3: arcoiris limpio muy por encima de los rayos del sol (r_top ~ 65px) con margen >= 8px bajo y=0!
    rainbow_el = (
        f'<defs><clipPath id="rbClip"><rect x="210" y="38" width="860" height="232"/></clipPath></defs>'
        f'<g clip-path="url(#rbClip)">'
        f'<path d="M 250 265 A 390 202 0 0 1 1030 265" fill="none" stroke="#000000" stroke-width="10"/>'
        f'<path d="M 282 265 A 358 176 0 0 1 998 265" fill="none" stroke="#000000" stroke-width="10"/>'
        f'<path d="M 314 265 A 326 150 0 0 1 966 265" fill="none" stroke="#000000" stroke-width="10"/>'
        f'</g>'
    )
    s3 = (
        f'<image href="{sol_0}" x="0" y="25" width="{c.W}" height="{c.H}"/>'
        + f'<line x1="355" y1="605" x2="555" y2="605" stroke="#000000" stroke-width="9"/>'
        + fence_s
        + rainbow_el
        + clouds_el
        + sun_el
        + c.svg_crescent_moon(1135, 118, 44, sw=10)
        + svg_chicks_flock(385, 725)
        + c.svg_daisy(720, 728, sc=0.72, sw=11)
        + c.svg_daisy(815, 738, sc=0.66, sw=11)
        + svg_cute_snail(985, 725)
        + c.svg_note_eighth(850, 355, sc=0.90, double=True)
    )
    svgs["sol_3"] = c.wrap_svg(s3)

    # ------------------------------------------------------------------
    # 7. QUIERO PARA MI (Nenes DE PIE proporcionados, bici en P1, castillo en P2, corazon P3!)
    # ------------------------------------------------------------------
    q_beach = f"""
    <g>
      <path d="M -20 385 Q 320 374 640 385 Q 960 396 1300 382" fill="none" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 120 445 Q 340 430 560 445" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 760 438 Q 980 424 1200 440" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M -20 532 Q 320 502 650 538 Q 980 570 1300 526 L 1300 840 L -20 840 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
    </g>"""

    beach_ball = (
        f'<g>'
        f'<circle cx="215" cy="698" r="30" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        f'<path d="M 188 684 Q 215 708 242 684" fill="none" stroke="#000000" stroke-width="8"/>'
        f'<path d="M 215 668 Q 200 698 215 728" fill="none" stroke="#000000" stroke-width="8"/>'
        f'</g>'
    )

    q0 = (
        q_beach
        + svg_beach_umbrella_and_bucket()
        + beach_ball
        + svg_two_friends_standing(685, 765)
    )
    svgs["quiero_0"] = c.wrap_svg(q0)

    # P1: "Una veloz bicicleta para ganar la carrera" -> bici aparece en P1 + sol!
    q1 = q0 + c.svg_sun_happy(160, 142, r=56, rays=10, sw=12) + svg_cute_bicycle(1085, 750)
    svgs["quiero_1"] = c.wrap_svg(q1)

    # P2: "Mas que eso quiero pedir..." -> castillo de arena espaciado en centro-izq (x=335)!
    q2 = (
        q_beach
        + svg_beach_umbrella_and_bucket()
        + beach_ball
        + svg_sandcastle(335, 768)
        + svg_two_friends_standing(685, 765)
        + c.svg_sun_happy(160, 142, r=56, rays=10, sw=12)
        + svg_cute_bicycle(1085, 750)
    )
    svgs["quiero_2"] = c.wrap_svg(q2)

    q3 = (
        q2
        + c.svg_heart(685, 345, sc=0.90, sw=11)
        + c.svg_note_eighth(895, 220, sc=0.95, double=True)
        + c.svg_note_eighth(1035, 185, sc=0.88, double=False)
    )
    svgs["quiero_3"] = c.wrap_svg(q3)

    return svgs
