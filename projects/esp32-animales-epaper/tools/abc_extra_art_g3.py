#!/usr/bin/env python3
"""
Arte ilustrado 1-bit B/N (512x512 -> 128x128) para ABC Extra — Grupo 3 (11 sprites):
nu, oso, ojo, pelota, quirquincho, quitasol, raton, regalo, sandia, unicornio, urraca.
"""

from __future__ import annotations

import math
from typing import Callable, Dict

from abc_extra_art_g1 import _note, _sparkle


def _nu(fb: bool) -> str:
    lift = -26 if fb else 0
    ground = '<path d="M 48 450 Q 256 428 464 450 Q 464 470 256 470 Q 48 470 48 450 Z" fill="#000000"/>'
    if fb:
        legs = (
            '<line x1="126" y1="336" x2="82" y2="412" stroke="#000000" stroke-width="26"/>'
            '<line x1="170" y1="344" x2="150" y2="420" stroke="#000000" stroke-width="22"/>'
            '<line x1="274" y1="340" x2="322" y2="408" stroke="#000000" stroke-width="22"/>'
            '<line x1="316" y1="330" x2="372" y2="392" stroke="#000000" stroke-width="26"/>'
        )
    else:
        legs = (
            '<line x1="128" y1="340" x2="128" y2="438" stroke="#000000" stroke-width="26"/>'
            '<line x1="172" y1="344" x2="172" y2="438" stroke="#000000" stroke-width="22"/>'
            '<line x1="270" y1="344" x2="270" y2="438" stroke="#000000" stroke-width="22"/>'
            '<line x1="314" y1="336" x2="314" y2="438" stroke="#000000" stroke-width="26"/>'
        )
    body = f"""
    <g transform="translate(0,{lift})">
      <!-- Cola alegre con mechon -->
      <path d="M 102 276 Q 48 {242 if fb else 324} 58 {194 if fb else 376}" fill="none" stroke="#000000" stroke-width="14"/>
      <ellipse cx="58" cy="{186 if fb else 388}" rx="22" ry="26" fill="#000000"/>
      {legs}
      <!-- Cuerpo simpatico de ñu con lomo curvado -->
      <path d="M 96 292 C 92 216 172 184 260 198 C 322 206 350 234 348 290
               C 346 352 294 366 216 366 C 138 366 98 342 96 292 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <path d="M 118 240 C 166 202 266 200 328 232 C 258 232 184 248 118 286 Z" fill="#000000"/>
      <!-- Melena y barbita caracteristicas -->
      <path d="M 226 206 C 252 142 308 134 358 156 L 336 226 Z" fill="#000000"/>
      <path d="M 310 278 L 338 346 L 368 294 L 388 338 L 404 278 Z" fill="#000000"/>
      <!-- Cabeza tierna + cuernos curvos bien definidos -->
      <g transform="translate(382,198) rotate({-8 if fb else 0})">
        <path d="M -26 -62 Q -96 -74 -92 -120 Q -90 -144 -60 -128" fill="none" stroke="#000000" stroke-width="20"/>
        <path d="M 18 -62 Q 92 -74 88 -120 Q 86 -144 56 -128" fill="none" stroke="#000000" stroke-width="20"/>
        <path d="M -58 -6 C -68 -74 -30 -100 14 -84 C 50 -70 66 16 58 62
                 C 50 100 -18 98 -42 64 Z"
              fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
        <ellipse cx="32" cy="52" rx="34" ry="26" fill="#000000"/>
        <circle cx="20" cy="48" r="6" fill="#FFFFFF"/>
        <circle cx="44" cy="48" r="6" fill="#FFFFFF"/>
        <circle cx="-4" cy="-12" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>
        <circle cx="1" cy="-12" r="9" fill="#000000"/>
        <circle cx="-3" cy="-16" r="3.5" fill="#FFFFFF"/>
        {('<path d="M 12 72 Q 32 90 52 72" fill="none" stroke="#FFFFFF" stroke-width="7"/>' if fb else '')}
      </g>
    </g>"""
    fx = (
        '<path d="M 46 318 L 96 318 M 36 358 L 86 358 M 398 424 L 444 416" stroke="#000000" stroke-width="12"/>'
        + _sparkle(456, 152, 24) + _sparkle(136, 118, 20)
        if fb else ""
    )
    return ground + body + fx


def _oso(fb: bool) -> str:
    # Brazos abiertos en diagonal con aire blanco respecto a las orejas (sin silueta rara tipo cangrejo)
    arm_l = "M 164 292 L 76 218" if fb else "M 164 292 L 106 348"
    arm_r = "M 348 292 L 436 218" if fb else "M 348 292 L 406 348"
    paw_l = (72, 214) if fb else (106, 352)
    paw_r = (440, 214) if fb else (406, 352)
    return f"""
    <g>
      <ellipse cx="256" cy="450" rx="146" ry="18" fill="#000000"/>
      <circle cx="172" cy="108" r="46" fill="#000000"/><circle cx="172" cy="110" r="24" fill="#FFFFFF"/>
      <circle cx="340" cy="108" r="46" fill="#000000"/><circle cx="340" cy="110" r="24" fill="#FFFFFF"/>
      <!-- Brazos blancos con contorno grueso y patitas -->
      <line x1="{arm_l.split()[1]}" y1="{arm_l.split()[2]}" x2="{arm_l.split()[4]}" y2="{arm_l.split()[5]}" stroke="#000000" stroke-width="58"/>
      <line x1="{arm_l.split()[1]}" y1="{arm_l.split()[2]}" x2="{arm_l.split()[4]}" y2="{arm_l.split()[5]}" stroke="#FFFFFF" stroke-width="30"/>
      <circle cx="{paw_l[0]}" cy="{paw_l[1]}" r="26" fill="#000000"/>
      <line x1="{arm_r.split()[1]}" y1="{arm_r.split()[2]}" x2="{arm_r.split()[4]}" y2="{arm_r.split()[5]}" stroke="#000000" stroke-width="58"/>
      <line x1="{arm_r.split()[1]}" y1="{arm_r.split()[2]}" x2="{arm_r.split()[4]}" y2="{arm_r.split()[5]}" stroke="#FFFFFF" stroke-width="30"/>
      <circle cx="{paw_r[0]}" cy="{paw_r[1]}" r="26" fill="#000000"/>
      <!-- Cuerpo claro con contorno grueso estilo koala/leon -->
      <ellipse cx="256" cy="336" rx="108" ry="100" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <ellipse cx="256" cy="346" rx="64" ry="62" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>
      <!-- Patas inferiores -->
      <circle cx="192" cy="422" r="44" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <circle cx="192" cy="428" r="18" fill="#000000"/>
      <circle cx="176" cy="404" r="7" fill="#000000"/><circle cx="192" cy="398" r="7" fill="#000000"/><circle cx="208" cy="404" r="7" fill="#000000"/>
      <circle cx="320" cy="422" r="44" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <circle cx="320" cy="428" r="18" fill="#000000"/>
      <circle cx="304" cy="404" r="7" fill="#000000"/><circle cx="320" cy="398" r="7" fill="#000000"/><circle cx="336" cy="404" r="7" fill="#000000"/>
      <ellipse cx="256" cy="186" rx="102" ry="88" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <circle cx="216" cy="166" r="16" fill="#000000"/><circle cx="211" cy="160" r="6" fill="#FFFFFF"/>
      <circle cx="296" cy="166" r="16" fill="#000000"/><circle cx="291" cy="160" r="6" fill="#FFFFFF"/>
      <ellipse cx="256" cy="216" rx="44" ry="34" fill="#000000"/>
      <ellipse cx="256" cy="200" rx="18" ry="12" fill="#FFFFFF"/>
      <circle cx="256" cy="202" r="10" fill="#000000"/>
      {('<path d="M 232 222 Q 256 248 280 222 Z" fill="#FFFFFF"/>'
        if fb else '<path d="M 238 224 Q 256 238 274 224" fill="none" stroke="#FFFFFF" stroke-width="8"/>')}
      {(_sparkle(74, 146, 22) + _sparkle(438, 146, 22) if fb else '')}
    </g>"""


def _ojo(fb: bool) -> str:
    lashes = "".join(
        f'<line x1="{172 + i*34}" y1="{182 - (2 - abs(i-2.5))*16:.0f}" '
        f'x2="{158 + i*39}" y2="{118 - (2 - abs(i-2.5))*20:.0f}" stroke="#000000" stroke-width="15"/>'
        for i in range(6)
    )
    if fb:
        # Guiño expresivo con destellos y pestañas abajo
        return (
            lashes
            + '<path d="M 74 268 Q 256 172 438 268" fill="none" stroke="#000000" stroke-width="24"/>'
            '<path d="M 102 288 Q 256 368 410 288" fill="none" stroke="#000000" stroke-width="14"/>'
            '<path d="M 186 334 L 172 374 M 256 346 L 256 390 M 326 334 L 340 374" stroke="#000000" stroke-width="13"/>'
            + _sparkle(436, 134, 34) + _sparkle(74, 146, 26) + _sparkle(432, 378, 22)
        )
    return (
        lashes
        + '<path d="M 62 268 C 122 152 390 152 450 268 C 390 384 122 384 62 268 Z" '
        'fill="#FFFFFF" stroke="#000000" stroke-width="18"/>'
        # Iris detallado y pupila negra brillante
        '<circle cx="256" cy="268" r="88" fill="#000000"/>'
        '<circle cx="256" cy="268" r="68" fill="#FFFFFF"/>'
        + "".join(
            f'<line x1="{256 + math.cos(i*math.pi/6)*40:.0f}" y1="{268 + math.sin(i*math.pi/6)*40:.0f}" '
            f'x2="{256 + math.cos(i*math.pi/6)*64:.0f}" y2="{268 + math.sin(i*math.pi/6)*64:.0f}" '
            f'stroke="#000000" stroke-width="7"/>'
            for i in range(12)
        )
        + '<circle cx="256" cy="268" r="42" fill="#000000"/>'
        '<circle cx="236" cy="244" r="18" fill="#FFFFFF"/>'
        '<circle cx="278" cy="288" r="9" fill="#FFFFFF"/>'
        '<path d="M 186 356 L 176 384 M 256 364 L 256 394 M 326 356 L 336 384" stroke="#000000" stroke-width="11"/>'
    )


def _pelota(fb: bool) -> str:
    cy = 186 if fb else 264
    sh_rx = 76 if fb else 132
    rot = 36 if fb else 0
    # Pelota de futbol clasica con pentagonos negros solidos
    p_center = " ".join(f"{256 + math.cos(-math.pi/2+i*2*math.pi/5)*54:.1f},{cy + math.sin(-math.pi/2+i*2*math.pi/5)*54:.1f}" for i in range(5))
    patches = ""
    spokes = ""
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        x0, y0 = 256 + math.cos(a) * 52, cy + math.sin(a) * 52
        x1, y1 = 256 + math.cos(a) * 116, cy + math.sin(a) * 116
        spokes += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#000000" stroke-width="12"/>'
        patches += f'<circle cx="{256 + math.cos(a)*132:.1f}" cy="{cy + math.sin(a)*132:.1f}" r="36" fill="#000000"/>'
    ball = f"""
    <g transform="rotate({rot} 256 {cy})">
      <defs><clipPath id="bp"><circle cx="256" cy="{cy}" r="134"/></clipPath></defs>
      <circle cx="256" cy="{cy}" r="138" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <g clip-path="url(#bp)">{spokes}{patches}<polygon points="{p_center}" fill="#000000"/></g>
      <circle cx="256" cy="{cy}" r="138" fill="none" stroke="#000000" stroke-width="16"/>
      <path d="M 164 {cy-66} Q 186 {cy-98} 218 {cy-106}" fill="none" stroke="#FFFFFF" stroke-width="12"/>
    </g>"""
    fx = (
        '<line x1="172" y1="346" x2="172" y2="412" stroke="#000000" stroke-width="11"/>'
        '<line x1="256" y1="358" x2="256" y2="424" stroke="#000000" stroke-width="11"/>'
        '<line x1="340" y1="346" x2="340" y2="412" stroke="#000000" stroke-width="11"/>'
        + _sparkle(82, 118, 22) + _sparkle(432, 112, 22)
        if fb else ""
    )
    return f'<ellipse cx="256" cy="442" rx="{sh_rx}" ry="20" fill="#000000"/>' + fx + ball


def _quena(fb: bool) -> str:
    rot = -28 if fb else -38
    lift = -18 if fb else 0
    # Quena andina tradicional en diagonal con embocadura en U, banda decorativa y agujeros bien nitidos
    holes = "".join(
        f'<circle cx="256" cy="{196 + i * 38}" r="12" fill="#000000"/>'
        for i in range(5)
    )
    flute = f"""
    <g transform="translate(0,{lift}) rotate({rot} 256 266)">
      <!-- Cuerpo de caña de quena -->
      <rect x="220" y="64" width="72" height="388" rx="18" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <!-- Embocadura superior en U caracteristica de la quena -->
      <path d="M 234 64 C 234 102 278 102 278 64 Z" fill="#000000"/>
      <!-- Bandas tejidas andinas decorativas -->
      <rect x="220" y="132" width="72" height="24" fill="#000000"/>
      <path d="M 228 144 L 242 136 L 256 144 L 270 136 L 284 144" fill="none" stroke="#FFFFFF" stroke-width="5"/>
      <rect x="220" y="392" width="72" height="26" fill="#000000"/>
      <path d="M 228 405 L 242 397 L 256 405 L 270 397 L 284 405" fill="none" stroke="#FFFFFF" stroke-width="5"/>
      {holes}
      <!-- Sombra lateral limpia -->
      <line x1="278" y1="164" x2="278" y2="386" stroke="#000000" stroke-width="6"/>
    </g>"""
    # Notas musicales y ondas de sonido grandes en Frame B para >10% de cambio A->B
    fx = (
        _note(384, 128, 1.9) + _note(426, 224, 1.65) + _note(112, 168, 1.55)
        + '<path d="M 92 108 Q 134 86 168 118 M 62 146 Q 112 120 148 156" fill="none" stroke="#000000" stroke-width="12"/>'
        + _sparkle(368, 336, 26) + _sparkle(136, 366, 24)
        if fb else
        '<ellipse cx="272" cy="456" rx="140" ry="14" fill="#000000"/>'
    )
    return flute + fx


def _quincho(fb: bool) -> str:
    ground = '<path d="M 38 446 L 474 446 L 474 468 L 38 468 Z" fill="#000000"/>'
    roof_fill = "#FFFFFF" if fb else "#000000"
    roof_stripe = "#000000" if fb else "#FFFFFF"
    roof = f"""
    <g>
      <rect x="82" y="218" width="28" height="232" fill="#000000"/>
      <rect x="402" y="218" width="28" height="232" fill="#000000"/>
      <polygon points="34,232 256,86 478,232" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <path d="M 74 232 L 256 112 L 438 232 Z" fill="{roof_fill}"/>
      <line x1="120" y1="224" x2="256" y2="132" stroke="{roof_stripe}" stroke-width="10"/>
      <line x1="184" y1="224" x2="256" y2="174" stroke="{roof_stripe}" stroke-width="10"/>
      <line x1="392" y1="224" x2="256" y2="132" stroke="{roof_stripe}" stroke-width="10"/>
      <line x1="328" y1="224" x2="256" y2="174" stroke="{roof_stripe}" stroke-width="10"/>
      <path d="M 34 232 Q 66 258 98 232 Q 130 258 162 232 Q 194 258 226 232 Q 256 258 286 232 Q 318 258 350 232 Q 382 258 414 232 Q 446 258 478 232"
            fill="none" stroke="#000000" stroke-width="13"/>
      <rect x="148" y="346" width="216" height="96" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <rect x="160" y="384" width="192" height="46" rx="6" fill="#000000"/>
      <line x1="172" y1="346" x2="172" y2="384" stroke="#000000" stroke-width="9"/>
      <line x1="206" y1="346" x2="206" y2="384" stroke="#000000" stroke-width="9"/>
      <line x1="240" y1="346" x2="240" y2="384" stroke="#000000" stroke-width="9"/>
      <line x1="274" y1="346" x2="274" y2="384" stroke="#000000" stroke-width="9"/>
      <line x1="308" y1="346" x2="308" y2="384" stroke="#000000" stroke-width="9"/>
      <line x1="340" y1="346" x2="340" y2="384" stroke="#000000" stroke-width="9"/>
      <rect x="334" y="96" width="44" height="72" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
    </g>"""
    fx = (
        # Nubes grandes de humo del asado + llamas altas en la parrilla + destellos!
        '<circle cx="356" cy="64" r="30" fill="#000000"/>'
        '<circle cx="404" cy="48" r="34" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>'
        '<circle cx="452" cy="52" r="26" fill="#000000"/>'
        '<circle cx="104" cy="68" r="26" fill="#000000"/>'
        '<circle cx="152" cy="56" r="20" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        '<path d="M 184 344 Q 204 268 228 344 Q 256 244 284 344 Q 308 272 330 344 Z" fill="#000000"/>'
        + _sparkle(256, 258, 28) + _sparkle(144, 294, 22) + _sparkle(368, 294, 22)
        if fb else
        '<path d="M 352 78 Q 344 54 364 42" fill="none" stroke="#000000" stroke-width="10"/>'
    )
    return ground + roof + fx


def _raton(fb: bool) -> str:
    lift = -34 if fb else 0
    ground = '<path d="M 52 426 Q 256 406 460 426 Q 460 446 256 446 Q 52 446 52 426 Z" fill="#000000"/>'
    cheese = (
        '<g transform="translate(364,138) rotate(-14)">'
        '<polygon points="0,48 84,48 64,-24" fill="#000000"/>'
        '<circle cx="48" cy="28" r="10" fill="#FFFFFF"/>'
        '<circle cx="62" cy="4" r="7" fill="#FFFFFF"/>'
        '</g>'
        + _sparkle(426, 76, 26) + _sparkle(108, 120, 22)
        if fb else ""
    )
    mouse = f"""
    <g transform="translate(0,{lift})">
      <!-- Colita en espiral graciosa -->
      <path d="M 118 352 C 52 352 38 280 94 246 C 122 230 96 188 64 198"
            fill="none" stroke="#000000" stroke-width="14"/>
      <!-- Orejas grandes estilo cuento -->
      <circle cx="242" cy="176" r="62" fill="#000000"/>
      <circle cx="242" cy="178" r="34" fill="#FFFFFF"/>
      <!-- Cuerpo redondito y tierno -->
      <path d="M 112 372 C 102 256 196 208 290 232 C 356 248 394 300 428 334
               C 436 360 410 388 364 390 L 140 390 C 120 390 112 382 112 372 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <path d="M 136 292 C 170 238 242 224 298 250 C 262 268 216 284 136 292 Z" fill="#000000"/>
      <circle cx="304" cy="190" r="58" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <circle cx="304" cy="192" r="30" fill="#000000"/>
      <!-- Ojo grande tierno, nariz y bigotes -->
      <circle cx="350" cy="288" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="8"/>
      <circle cx="354" cy="288" r="10" fill="#000000"/>
      <circle cx="350" cy="283" r="4" fill="#FFFFFF"/>
      <circle cx="430" cy="340" r="19" fill="#000000"/>
      <path d="M 384 334 L 468 308 M 386 350 L 474 350 M 382 366 L 460 386"
            stroke="#000000" stroke-width="8"/>
      <ellipse cx="182" cy="396" rx="32" ry="17" fill="#000000"/>
      <ellipse cx="304" cy="396" rx="32" ry="17" fill="#000000"/>
    </g>"""
    return ground + mouse + cheese


def _regalo(fb: bool) -> str:
    lid_dy = -86 if fb else 0
    lid_rot = -18 if fb else 0
    burst = ""
    if fb:
        burst = (
            '<line x1="256" y1="196" x2="256" y2="86" stroke="#000000" stroke-width="11"/>'
            '<line x1="202" y1="206" x2="146" y2="122" stroke="#000000" stroke-width="10"/>'
            '<line x1="310" y1="206" x2="366" y2="122" stroke="#000000" stroke-width="10"/>'
            + _sparkle(256, 78, 30) + _sparkle(136, 114, 24) + _sparkle(384, 112, 24)
            + '<circle cx="192" cy="146" r="12" fill="#000000"/>'
            '<circle cx="322" cy="148" r="12" fill="#000000"/>'
        )
    box = (
        '<ellipse cx="256" cy="450" rx="154" ry="18" fill="#000000"/>'
        # Caja con lunares y moño negro vertical
        '<rect x="108" y="232" width="296" height="206" rx="14" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>'
        '<circle cx="164" cy="296" r="14" fill="#000000"/><circle cx="164" cy="378" r="14" fill="#000000"/>'
        '<circle cx="348" cy="296" r="14" fill="#000000"/><circle cx="348" cy="378" r="14" fill="#000000"/>'
        '<rect x="224" y="232" width="64" height="206" fill="#000000"/>'
        '<rect x="242" y="232" width="12" height="206" fill="#FFFFFF" opacity="0.4"/>'
    )
    lid = f"""
    <g transform="translate(0,{lid_dy}) rotate({lid_rot} 256 208)">
      <!-- Lazo grande negro arriba -->
      <path d="M 256 172 C 188 86 112 126 146 178 C 176 196 226 184 256 172 Z" fill="#000000"/>
      <path d="M 256 172 C 324 86 400 126 366 178 C 336 196 286 184 256 172 Z" fill="#000000"/>
      <circle cx="198" cy="148" r="14" fill="#FFFFFF"/>
      <circle cx="314" cy="148" r="14" fill="#FFFFFF"/>
      <circle cx="256" cy="166" r="22" fill="#000000" stroke="#FFFFFF" stroke-width="8"/>
      <!-- Tapa gruesa -->
      <rect x="86" y="176" width="340" height="66" rx="14" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <rect x="224" y="176" width="64" height="66" fill="#000000"/>
    </g>"""
    return burst + box + lid


def _sandia(fb: bool) -> str:
    lift = -18 if fb else 0
    return (
        '<ellipse cx="256" cy="424" rx="164" ry="18" fill="#000000"/>'
        f'<g transform="translate(0,{lift})">'
        # Cascara gruesa negra con rayas blancas
        '<path d="M 52 214 L 460 214 C 446 346 360 406 256 406 C 152 406 66 346 52 214 Z" fill="#000000"/>'
        '<path d="M 88 214 L 424 214 C 408 318 338 364 256 364 C 174 364 104 318 88 214 Z" fill="#FFFFFF"/>'
        # Pulpa interior contrastada
        '<path d="M 108 214 L 404 214 C 388 298 326 338 256 338 C 186 338 124 298 108 214 Z" '
        'fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        # Rayitas blancas en la cascara
        '<path d="M 118 342 Q 146 366 178 378 M 334 378 Q 366 366 394 342" fill="none" stroke="#FFFFFF" stroke-width="10"/>'
        # Semillas negras grandes en forma de gota
        '<ellipse cx="164" cy="248" rx="12" ry="18" transform="rotate(-18 164 248)" fill="#000000"/>'
        '<ellipse cx="222" cy="264" rx="12" ry="18" transform="rotate(-6 222 264)" fill="#000000"/>'
        '<ellipse cx="288" cy="264" rx="12" ry="18" transform="rotate(6 288 264)" fill="#000000"/>'
        '<ellipse cx="348" cy="248" rx="12" ry="18" transform="rotate(18 348 248)" fill="#000000"/>'
        '<ellipse cx="256" cy="306" rx="12" ry="17" fill="#000000"/>'
        + (
            # Mordisco grande arriba + gotitas jugosas y destellos!
            '<circle cx="256" cy="196" r="56" fill="#FFFFFF"/>'
            '<circle cx="210" cy="212" r="30" fill="#FFFFFF"/>'
            '<circle cx="302" cy="212" r="30" fill="#FFFFFF"/>'
            '<circle cx="192" cy="126" r="13" fill="#000000"/>'
            '<circle cx="318" cy="124" r="13" fill="#000000"/>'
            + _sparkle(96, 134, 24) + _sparkle(416, 132, 24)
            if fb else ""
        )
        + '</g>'
    )


def _unicornio(fb: bool) -> str:
    rot = -10 if fb else 0
    return f"""
    <g transform="rotate({rot} 256 340)">
      <!-- Cuerno magico espiralado -->
      <polygon points="310,126 392,38 348,148" fill="#000000"/>
      <line x1="330" y1="108" x2="352" y2="128" stroke="#FFFFFF" stroke-width="8"/>
      <line x1="348" y1="84" x2="366" y2="100" stroke="#FFFFFF" stroke-width="8"/>
      <line x1="368" y1="62" x2="378" y2="74" stroke="#FFFFFF" stroke-width="7"/>
      <!-- Crin abundante estilizada en negro/blanco -->
      <path d="M 244 128 C 166 138 124 210 132 288 C 156 270 174 268 186 272
               C 162 316 142 362 128 414 L 222 414 L 252 222 Z" fill="#000000"/>
      <path d="M 218 158 C 176 184 156 226 156 262" fill="none" stroke="#FFFFFF" stroke-width="11"/>
      <path d="M 206 238 C 178 286 164 336 158 386" fill="none" stroke="#FFFFFF" stroke-width="11"/>
      <!-- Cuello y cabeza elegante -->
      <path d="M 196 426 C 194 344 218 264 238 190 C 244 128 292 108 338 130
               L 416 196 C 436 218 422 264 388 264 L 326 244
               C 314 316 322 368 340 426 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <!-- Oreja -->
      <path d="M 264 134 L 244 74 L 296 116 Z" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Ojo magico con pestañas y hocico -->
      <circle cx="316" cy="186" r="16" fill="#000000"/><circle cx="311" cy="180" r="6" fill="#FFFFFF"/>
      <path d="M 298 168 L 288 156 M 316 164 L 314 150 M 332 168 L 338 156" stroke="#000000" stroke-width="7"/>
      <circle cx="394" cy="224" r="9" fill="#000000"/>
      {('<path d="M 358 242 Q 388 266 410 246" fill="none" stroke="#000000" stroke-width="9"/>'
        if fb else '<path d="M 366 244 Q 384 256 402 246" fill="none" stroke="#000000" stroke-width="8"/>')}
    </g>""" + (
        # Arco de estrellas magicas en Frame B!
        _sparkle(102, 134, 28) + _sparkle(426, 98, 30) + _sparkle(446, 198, 22)
        + _sparkle(98, 258, 20) + _sparkle(208, 66, 20)
        if fb else _sparkle(418, 96, 18)
    )


def _ukelele(fb: bool) -> str:
    rot = 16 if fb else 26
    lift = -18 if fb else 0
    # Ukelele alegre en diagonal (cuerpo en 8, boca, puente, 4 cuerdas, clavijero con 4 clavijas)
    uku = f"""
    <g transform="translate(0,{lift}) rotate({rot} 256 266)">
      <!-- Clavijero y clavijas -->
      <rect x="228" y="42" width="56" height="64" rx="12" fill="#000000"/>
      <circle cx="212" cy="58" r="10" fill="#000000"/>
      <circle cx="212" cy="88" r="10" fill="#000000"/>
      <circle cx="300" cy="58" r="10" fill="#000000"/>
      <circle cx="300" cy="88" r="10" fill="#000000"/>
      <!-- Mastil con trastes -->
      <rect x="236" y="102" width="40" height="122" fill="#000000"/>
      <line x1="238" y1="128" x2="274" y2="128" stroke="#FFFFFF" stroke-width="5"/>
      <line x1="238" y1="156" x2="274" y2="156" stroke="#FFFFFF" stroke-width="5"/>
      <line x1="238" y1="184" x2="274" y2="184" stroke="#FFFFFF" stroke-width="5"/>
      <!-- Caja de madera en 8 redondeada -->
      <path d="M 256 212 C 176 212 160 278 192 312 C 142 342 136 446 256 446
               C 376 446 370 342 320 312 C 352 278 336 212 256 212 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="18"/>
      <!-- Boca central y puente -->
      <circle cx="256" cy="296" r="40" fill="#000000"/>
      <circle cx="256" cy="296" r="28" fill="#FFFFFF" stroke="#000000" stroke-width="6"/>
      <circle cx="256" cy="296" r="20" fill="#000000"/>
      <rect x="208" y="378" width="96" height="22" rx="8" fill="#000000"/>
      <!-- 4 cuerdas -->
      <line x1="242" y1="104" x2="242" y2="380" stroke="#000000" stroke-width="4"/>
      <line x1="251" y1="104" x2="251" y2="380" stroke="#000000" stroke-width="4"/>
      <line x1="261" y1="104" x2="261" y2="380" stroke="#000000" stroke-width="4"/>
      <line x1="270" y1="104" x2="270" y2="380" stroke="#000000" stroke-width="4"/>
    </g>"""
    fx = (
        '<path d="M 96 290 Q 70 250 100 212 M 414 274 Q 442 236 410 198" fill="none" stroke="#000000" stroke-width="13"/>'
        + _note(96, 134, 1.85) + _note(392, 108, 1.8) + _note(426, 338, 1.55)
        + _sparkle(136, 382, 26)
        if fb else
        '<ellipse cx="256" cy="454" rx="134" ry="14" fill="#000000"/>'
    )
    return uku + fx


def build_group3() -> Dict[str, Callable[[bool], str]]:
    return {
        "nu": _nu,
        "oso": _oso,
        "ojo": _ojo,
        "pelota": _pelota,
        "quena": _quena,
        "quincho": _quincho,
        "raton": _raton,
        "regalo": _regalo,
        "sandia": _sandia,
        "unicornio": _unicornio,
        "ukelele": _ukelele,
    }
