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
    lift = -22 if fb else 0
    ground = '<path d="M 52 448 Q 256 426 460 448 Q 460 468 256 468 Q 52 468 52 448 Z" fill="#000000"/>'
    # Patas anatomicas limpias (galope en Frame B, sin bucles doblados raros)
    if fb:
        legs = (
            '<line x1="126" y1="336" x2="86" y2="414" stroke="#000000" stroke-width="26"/>'
            '<line x1="168" y1="344" x2="152" y2="418" stroke="#000000" stroke-width="22"/>'
            '<line x1="274" y1="340" x2="316" y2="410" stroke="#000000" stroke-width="22"/>'
            '<line x1="316" y1="330" x2="366" y2="394" stroke="#000000" stroke-width="26"/>'
        )
    else:
        legs = (
            '<line x1="126" y1="340" x2="126" y2="438" stroke="#000000" stroke-width="26"/>'
            '<line x1="170" y1="344" x2="170" y2="438" stroke="#000000" stroke-width="22"/>'
            '<line x1="272" y1="344" x2="272" y2="438" stroke="#000000" stroke-width="22"/>'
            '<line x1="316" y1="336" x2="316" y2="438" stroke="#000000" stroke-width="26"/>'
        )
    body = f"""
    <g transform="translate(0,{lift})">
      <!-- Cola peluda larga -->
      <path d="M 102 270 Q 54 {268 if fb else 324} 58 {224 if fb else 378}" fill="none" stroke="#000000" stroke-width="14"/>
      <ellipse cx="58" cy="{214 if fb else 390}" rx="20" ry="26" fill="#000000"/>
      {legs}
      <!-- Cuerpo robusto de ñu (sin rayas verticales tipo cebra; sombra de lomo limpia) -->
      <path d="M 96 292 C 92 222 166 190 256 200 C 318 206 346 232 346 286
               C 346 348 296 364 218 364 C 138 364 98 342 96 292 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <path d="M 118 242 C 166 204 264 202 326 232 C 258 232 182 246 118 286 Z" fill="#000000"/>
      <!-- Crin/melena oscura gruesa en cuello -->
      <path d="M 232 206 C 258 148 312 138 358 158 L 338 228 L 232 206 Z" fill="#000000"/>
      <!-- Barba oscura del pecho -->
      <path d="M 308 272 L 340 344 L 368 290 L 386 336 L 404 274 Z" fill="#000000"/>
      <!-- Cabeza alargada de ñu + cuernos anchos curvados hacia afuera y arriba -->
      <path d="M 326 190 C 316 126 352 98 394 114 C 430 128 446 212 438 258
               C 430 296 364 294 342 260 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <path d="M 358 134 Q 290 122 292 78 Q 294 56 322 70" fill="none" stroke="#000000" stroke-width="20"/>
      <path d="M 398 134 Q 468 122 466 78 Q 464 56 436 70" fill="none" stroke="#000000" stroke-width="20"/>
      <ellipse cx="412" cy="248" rx="34" ry="26" fill="#000000"/>
      <circle cx="400" cy="244" r="6" fill="#FFFFFF"/>
      <circle cx="424" cy="244" r="6" fill="#FFFFFF"/>
      <circle cx="378" cy="186" r="12" fill="#000000"/><circle cx="374" cy="182" r="4" fill="#FFFFFF"/>
    </g>"""
    fx = (
        '<path d="M 48 318 L 92 318 M 40 356 L 80 356" stroke="#000000" stroke-width="11"/>'
        + _sparkle(456, 174, 20)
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


def _quirquincho(fb: bool) -> str:
    ground = '<path d="M 48 416 Q 256 396 464 416 Q 464 438 256 438 Q 48 438 48 416 Z" fill="#000000"/>'
    if fb:
        # En Frame B corre alegre levantando polvo con estela de velocidad!
        return (
            ground
            + '<path d="M 54 276 L 110 276 M 42 322 L 98 322 M 64 232 L 122 232" stroke="#000000" stroke-width="12"/>'
            '<g transform="translate(18,-18) rotate(-8 256 300)">'
            # Caparazon con bandas negras/blancas
            '<path d="M 116 322 C 118 196 202 152 288 162 C 350 170 388 228 386 322 Z" fill="#000000"/>'
            '<path d="M 156 208 Q 186 258 176 322 M 214 166 Q 244 238 232 322 M 274 164 Q 302 238 292 322 M 328 188 Q 348 248 342 322" '
            'fill="none" stroke="#FFFFFF" stroke-width="18"/>'
            # Cola y cabeza feliz
            '<path d="M 116 320 L 66 348" stroke="#000000" stroke-width="18"/>'
            '<ellipse cx="422" cy="298" rx="46" ry="30" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>'
            '<path d="M 382 272 L 368 214 L 408 252 Z" fill="#000000"/>'
            '<circle cx="426" cy="292" r="9" fill="#000000"/>'
            '<circle cx="464" cy="300" r="8" fill="#000000"/>'
            # Patitas corriendo
            '<rect x="148" y="318" width="28" height="72" rx="10" transform="rotate(28 162 318)" fill="#000000"/>'
            '<rect x="208" y="318" width="28" height="72" rx="10" transform="rotate(-24 222 318)" fill="#000000"/>'
            '<rect x="288" y="318" width="28" height="72" rx="10" transform="rotate(26 302 318)" fill="#000000"/>'
            '<rect x="336" y="318" width="28" height="72" rx="10" transform="rotate(-28 350 318)" fill="#000000"/>'
            '</g>'
            '<ellipse cx="102" cy="396" rx="26" ry="12" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>'
            + _sparkle(426, 168, 22)
        )
    return (
        ground
        + '<path d="M 104 328 L 54 364" stroke="#000000" stroke-width="18"/>'
        '<path d="M 108 332 C 110 206 196 164 282 174 C 344 182 380 238 378 332 Z" fill="#000000"/>'
        '<path d="M 148 218 Q 178 268 168 332 M 206 176 Q 236 248 224 332 M 266 174 Q 294 248 284 332 M 320 198 Q 340 258 334 332" '
        'fill="none" stroke="#FFFFFF" stroke-width="18"/>'
        '<ellipse cx="414" cy="316" rx="46" ry="30" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>'
        '<path d="M 374 288 L 364 236 L 402 272 Z" fill="#000000"/>'
        '<circle cx="416" cy="308" r="9" fill="#000000"/>'
        '<circle cx="456" cy="316" r="8" fill="#000000"/>'
        '<rect x="148" y="330" width="28" height="72" rx="10" fill="#000000"/>'
        '<rect x="196" y="330" width="28" height="72" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        '<rect x="282" y="330" width="28" height="72" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        '<rect x="330" y="330" width="28" height="72" rx="10" fill="#000000"/>'
    )


def _quitasol(fb: bool) -> str:
    tilt = 10 if fb else -4
    beach = (
        '<path d="M 42 418 Q 256 382 470 418 L 470 462 L 42 462 Z" fill="#000000"/>'
        '<path d="M 74 426 Q 160 404 246 426 T 430 426" fill="none" stroke="#FFFFFF" stroke-width="9"/>'
    )
    sun = (
        '<circle cx="414" cy="96" r="34" fill="#000000"/>'
        + "".join(
            f'<line x1="{414+math.cos(i*math.pi/4)*46:.0f}" y1="{96+math.sin(i*math.pi/4)*46:.0f}" '
            f'x2="{414+math.cos(i*math.pi/4)*66:.0f}" y2="{96+math.sin(i*math.pi/4)*66:.0f}" '
            f'stroke="#000000" stroke-width="9"/>'
            for i in range(8)
        )
        if fb else ""
    )
    umb = f"""
    <g transform="rotate({tilt} 256 410)">
      <line x1="256" y1="86" x2="256" y2="416" stroke="#000000" stroke-width="18"/>
      <!-- Cupula playera a rayas negras y blancas -->
      <path d="M 76 238 C 82 114 164 82 256 82 C 348 82 430 114 436 238
               Q 392 216 348 238 Q 302 216 256 238 Q 210 216 164 238 Q 120 216 76 238 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <!-- Rayas negras gruesas -->
      <path d="M 256 82 C 194 94 148 148 140 232 Q 178 218 206 232 C 210 156 230 104 256 82 Z" fill="#000000"/>
      <path d="M 256 82 C 318 94 364 148 372 232 Q 334 218 306 232 C 302 156 282 104 256 82 Z" fill="#000000"/>
      <circle cx="256" cy="78" r="14" fill="#000000"/>
    </g>"""
    wind = (
        '<path d="M 48 142 Q 86 128 112 146 M 38 184 Q 76 172 100 188" fill="none" stroke="#000000" stroke-width="10"/>'
        if fb else ""
    )
    return sun + beach + umb + wind


def _raton(fb: bool) -> str:
    lift = -26 if fb else 0
    ground = '<path d="M 60 416 Q 256 398 452 416 Q 452 434 256 434 Q 60 434 60 416 Z" fill="#000000"/>'
    cheese = (
        # Quesito triangulo sostenido arriba en Frame B!
        '<g transform="translate(362,158) rotate(-14)">'
        '<polygon points="0,42 74,42 58,-18" fill="#000000"/>'
        '<circle cx="44" cy="24" r="9" fill="#FFFFFF"/>'
        '<circle cx="56" cy="4" r="6" fill="#FFFFFF"/>'
        '</g>'
        + _sparkle(424, 98, 22) + _sparkle(116, 134, 18)
        if fb else ""
    )
    mouse = f"""
    <g transform="translate(0,{lift})">
      <!-- Cola larga ondulada -->
      <path d="M 118 342 C 58 342 46 278 96 248 C 122 232 96 196 68 202"
            fill="none" stroke="#000000" stroke-width="13"/>
      <!-- Oreja trasera negra -->
      <circle cx="238" cy="186" r="56" fill="#000000"/>
      <circle cx="238" cy="188" r="32" fill="#FFFFFF"/>
      <!-- Cuerpo redondito con lomo oscuro -->
      <path d="M 110 368 C 102 262 194 218 282 236 C 350 250 388 304 422 332
               C 430 356 406 382 362 384 L 138 384 C 118 384 110 378 110 368 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <path d="M 134 294 C 166 242 236 228 292 252 C 258 268 214 282 134 294 Z" fill="#000000"/>
      <!-- Oreja delantera grande -->
      <circle cx="298" cy="198" r="54" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <circle cx="298" cy="200" r="28" fill="#000000"/>
      <!-- Ojo, nariz negra y bigotes -->
      <circle cx="348" cy="288" r="14" fill="#000000"/><circle cx="344" cy="283" r="5" fill="#FFFFFF"/>
      <circle cx="426" cy="340" r="18" fill="#000000"/>
      <path d="M 382 334 L 462 310 M 384 348 L 468 348 M 380 362 L 456 382"
            stroke="#000000" stroke-width="8"/>
      <!-- Patitas -->
      <ellipse cx="182" cy="390" rx="30" ry="16" fill="#000000"/>
      <ellipse cx="302" cy="390" rx="30" ry="16" fill="#000000"/>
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


def _urraca(fb: bool) -> str:
    branch = (
        '<path d="M 38 358 Q 256 328 474 374" fill="none" stroke="#000000" stroke-width="22"/>'
        '<path d="M 106 346 C 72 312 52 292 72 280 C 100 294 118 320 106 346 Z" fill="#000000"/>'
    )
    lift = -36 if fb else 0
    wings_b = (
        # Ambas alas desplegadas en vuelo/salto sobre la rama
        '<path d="M 222 214 C 122 104 68 88 46 126 C 98 172 146 226 196 258 Z" fill="#000000"/>'
        '<path d="M 88 128 Q 140 168 188 214" fill="none" stroke="#FFFFFF" stroke-width="12"/>'
        '<path d="M 296 218 C 356 126 420 112 444 148 C 398 188 352 224 308 248 Z" fill="#000000"/>'
        '<path d="M 412 152 Q 368 182 326 214" fill="none" stroke="#FFFFFF" stroke-width="11"/>'
        if fb else ""
    )
    bird = f"""
        <g transform="translate(0,{lift})">
          {wings_b}
          <!-- Cola larga elegante negra -->
          <path d="M 192 282 L 58 432 L 94 446 L 222 308 Z" fill="#000000"/>
          <!-- Patitas -->
          <line x1="252" y1="312" x2="246" y2="352" stroke="#000000" stroke-width="12"/>
          <line x1="286" y1="312" x2="294" y2="352" stroke="#000000" stroke-width="12"/>
          <!-- Cuerpo contraste blanco y negro caracteristico de urraca -->
          <ellipse cx="268" cy="248" rx="92" ry="66" transform="rotate(-14 268 248)"
                   fill="#000000"/>
          <path d="M 218 278 C 258 312 328 298 348 246 C 318 242 268 246 218 278 Z" fill="#FFFFFF"/>
          <!-- Ala doblada blanca/negra -->
          <path d="M 206 238 C 242 212 292 218 308 248 C 272 262 232 258 206 238 Z"
                fill="#FFFFFF" stroke="#000000" stroke-width="9"/>
          <!-- Cabeza negra brillante + ojo -->
          <circle cx="332" cy="176" r="56" fill="#000000"/>
          <circle cx="348" cy="166" r="13" fill="#FFFFFF"/>
          <circle cx="351" cy="166" r="7" fill="#000000"/>
          {('<polygon points="382,158 456,142 384,180" fill="#000000"/>'
            '<polygon points="384,182 448,202 380,198" fill="#000000"/>'
            if fb else
            '<polygon points="384,164 452,180 382,192" fill="#000000"/>')}
        </g>"""
    fx = (
        _note(430, 82, 1.55) + _note(332, 58, 1.35) + _sparkle(136, 78, 24)
        + '<line x1="250" y1="324" x2="244" y2="352" stroke="#000000" stroke-width="11"/>'
        '<line x1="292" y1="324" x2="298" y2="352" stroke="#000000" stroke-width="11"/>'
        if fb else ""
    )
    return branch + bird + fx


def build_group3() -> Dict[str, Callable[[bool], str]]:
    return {
        "nu": _nu,
        "oso": _oso,
        "ojo": _ojo,
        "pelota": _pelota,
        "quirquincho": _quirquincho,
        "quitasol": _quitasol,
        "raton": _raton,
        "regalo": _regalo,
        "sandia": _sandia,
        "unicornio": _unicornio,
        "urraca": _urraca,
    }
