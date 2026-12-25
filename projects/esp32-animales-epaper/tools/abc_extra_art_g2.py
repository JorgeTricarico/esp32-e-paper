#!/usr/bin/env python3
"""
Arte ilustrado 1-bit B/N (512x512 -> 128x128) para ABC Extra — Grupo 2 (10 sprites):
iglu, jugo, jabon, kiwi, kayak, luna, manzana, naranja, nido, noquis.
"""

from __future__ import annotations

from typing import Callable, Dict

from abc_extra_art_g1 import _note, _sparkle


def _iglu(fb: bool) -> str:
    ground = (
        '<path d="M 38 408 Q 256 386 474 408 Q 474 456 256 456 Q 38 456 38 408 Z" fill="#000000"/>'
        '<path d="M 76 414 Q 256 398 436 414" fill="none" stroke="#FFFFFF" stroke-width="14"/>'
    )
    dome = """
    <g>
      <path d="M 66 406 C 66 172 152 118 256 118 C 360 118 446 172 446 406 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <path d="M 112 200 Q 256 176 400 200" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 80 268 Q 256 242 432 268" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 68 336 Q 256 310 444 336" fill="none" stroke="#000000" stroke-width="11"/>
      <line x1="208" y1="124" x2="208" y2="190" stroke="#000000" stroke-width="10"/>
      <line x1="304" y1="124" x2="304" y2="190" stroke="#000000" stroke-width="10"/>
      <line x1="164" y1="192" x2="154" y2="258" stroke="#000000" stroke-width="10"/>
      <line x1="348" y1="192" x2="358" y2="258" stroke="#000000" stroke-width="10"/>
      <line x1="118" y1="260" x2="112" y2="326" stroke="#000000" stroke-width="10"/>
      <line x1="394" y1="260" x2="400" y2="326" stroke="#000000" stroke-width="10"/>
      <path d="M 98 270 L 150 262 L 144 322 L 86 332 Z" fill="#000000"/>
      <path d="M 364 262 L 414 270 L 426 332 L 368 322 Z" fill="#000000"/>
      <!-- Entrada amplia -->
      <path d="M 156 410 L 156 284 C 156 222 356 222 356 284 L 356 410 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <path d="M 182 410 L 182 294 C 182 246 330 246 330 294 L 330 410 Z" fill="#000000"/>
    </g>"""
    if fb:
        # Pinguino grande saliendo adelante saludando con ambas alitas + humo + copos grandes
        penguin = (
            '<ellipse cx="256" cy="364" rx="64" ry="62" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
            '<circle cx="256" cy="298" r="46" fill="#000000"/>'
            '<circle cx="238" cy="292" r="12" fill="#FFFFFF"/><circle cx="241" cy="292" r="5" fill="#000000"/>'
            '<circle cx="274" cy="292" r="12" fill="#FFFFFF"/><circle cx="271" cy="292" r="5" fill="#000000"/>'
            '<polygon points="240,308 272,308 256,332" fill="#FFFFFF"/>'
            # Ambas alitas levantadas saludando afuera de la puerta
            '<path d="M 196 346 L 138 296 L 148 338 Z" fill="#000000"/>'
            '<path d="M 316 346 L 374 296 L 364 338 Z" fill="#000000"/>'
            '<ellipse cx="232" cy="418" rx="22" ry="11" fill="#000000"/>'
            '<ellipse cx="280" cy="418" rx="22" ry="11" fill="#000000"/>'
        )
        snow = (
            '<path d="M 244 114 Q 222 86 248 64 Q 272 48 254 24" fill="none" stroke="#000000" stroke-width="13"/>'
            '<path d="M 284 116 Q 306 90 282 70" fill="none" stroke="#000000" stroke-width="11"/>'
            + _sparkle(84, 92, 34) + _sparkle(182, 54, 28) + _sparkle(342, 58, 30)
            + _sparkle(426, 94, 34) + _sparkle(56, 206, 26) + _sparkle(458, 206, 26)
        )
    else:
        penguin = ""
        snow = '<circle cx="122" cy="86" r="10" fill="#000000"/><circle cx="394" cy="82" r="10" fill="#000000"/>'
    return ground + dome + penguin + snow


def _jugo(fb: bool) -> str:
    straw_rot = -14 if fb else 0
    liq_y = 296 if fb else 222
    glass = f"""
    <g>
      <ellipse cx="256" cy="442" rx="134" ry="20" fill="#000000"/>
      <!-- Sorbete a rayas que se inclina al sorber -->
      <g transform="rotate({straw_rot} 280 220)">
        <path d="M 272 246 L 312 88 L 412 58 L 422 86 L 336 112 L 300 250 Z"
              fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
        <line x1="296" y1="146" x2="326" y2="154" stroke="#000000" stroke-width="10"/>
        <line x1="354" y1="74" x2="366" y2="102" stroke="#000000" stroke-width="10"/>
      </g>
      <!-- Rodaja grande de naranja en el borde -->
      <circle cx="144" cy="166" r="68" fill="#000000"/>
      <circle cx="144" cy="166" r="52" fill="#FFFFFF"/>
      <line x1="144" y1="114" x2="144" y2="218" stroke="#000000" stroke-width="8"/>
      <line x1="92" y1="166" x2="196" y2="166" stroke="#000000" stroke-width="8"/>
      <line x1="108" y1="130" x2="180" y2="202" stroke="#000000" stroke-width="8"/>
      <line x1="180" y1="130" x2="108" y2="202" stroke="#000000" stroke-width="8"/>
      <!-- Vaso alto con liquido claro con ondas (no negro macizo tipo gaseosa) -->
      <path d="M 152 162 L 360 162 L 332 426 Q 330 436 318 436 L 194 436 Q 182 436 180 426 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <!-- Superficie de jugo ondulada + rayas claras de frescura -->
      <path d="M {168 if fb else 160} {liq_y} Q 214 {liq_y-18} 256 {liq_y} T {344 if fb else 352} {liq_y}"
            fill="none" stroke="#000000" stroke-width="13"/>
      <path d="M 184 352 Q 256 372 328 352" fill="none" stroke="#000000" stroke-width="9" stroke-dasharray="20 14"/>
      <path d="M 192 396 Q 256 414 320 396" fill="none" stroke="#000000" stroke-width="9" stroke-dasharray="20 14"/>
      <!-- Cubos de hielo grandes -->
      <rect x="196" y="{liq_y+18}" width="50" height="48" rx="9"
            transform="rotate(-12 221 {liq_y+42})" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <rect x="258" y="{liq_y+26}" width="46" height="44" rx="9"
            transform="rotate(14 281 {liq_y+48})" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
    </g>"""
    fx = (
        '<circle cx="216" cy="116" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        '<circle cx="262" cy="82" r="14" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>'
        '<circle cx="436" cy="138" r="15" fill="#000000"/>'
        '<circle cx="456" cy="204" r="11" fill="#000000"/>'
        + _sparkle(420, 276, 26) + _sparkle(78, 258, 22)
        if fb else ""
    )
    return glass + fx


def _jabon(fb: bool) -> str:
    tilt = -16 if fb else -22
    soap = f"""
    <g transform="translate(244,312) rotate({tilt})">
      <ellipse cx="0" cy="96" rx="146" ry="22" fill="#000000"/>
      <!-- Pastilla con volumen 3D -->
      <rect x="-148" y="-36" width="296" height="122" rx="48" fill="#000000"/>
      <rect x="-148" y="-66" width="296" height="118" rx="48" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <!-- Estampado central y brillos -->
      <ellipse cx="0" cy="-8" rx="76" ry="32" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M -98 -28 Q -66 -46 -32 -44" fill="none" stroke="#000000" stroke-width="9"/>
      <circle cx="-18" cy="-8" r="7" fill="#000000"/>
      <circle cx="18" cy="-8" r="7" fill="#000000"/>
      <path d="M -16 6 Q 0 18 16 6" fill="none" stroke="#000000" stroke-width="8"/>
    </g>"""
    if fb:
        bubbles = (
            # Gran racimo de burbujas flotando + estallido pop
            '<circle cx="118" cy="148" r="56" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>'
            '<path d="M 88 126 Q 100 108 122 110" fill="none" stroke="#000000" stroke-width="9"/>'
            '<circle cx="248" cy="96" r="46" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>'
            '<path d="M 226 78 Q 238 64 256 68" fill="none" stroke="#000000" stroke-width="8"/>'
            '<circle cx="380" cy="134" r="62" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>'
            '<path d="M 346 108 Q 362 90 388 94" fill="none" stroke="#000000" stroke-width="10"/>'
            '<circle cx="322" cy="216" r="28" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
            '<circle cx="182" cy="196" r="26" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
            '<circle cx="436" cy="250" r="20" fill="#000000"/>'
            + _sparkle(454, 74, 20) + _sparkle(64, 232, 20)
        )
    else:
        bubbles = (
            '<circle cx="152" cy="186" r="36" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
            '<circle cx="272" cy="142" r="44" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
            '<path d="M 250 124 Q 262 112 278 114" fill="none" stroke="#000000" stroke-width="8"/>'
            '<circle cx="378" cy="184" r="30" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        )
    return bubbles + soap


def _kiwi(fb: bool) -> str:
    import math
    seeds = ""
    for i in range(12):
        a = i * math.pi / 6.0
        sx = 310 + math.cos(a) * 66
        sy = 278 + math.sin(a) * 76
        seeds += f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="9" ry="13" transform="rotate({i*30} {sx:.1f} {sy:.1f})" fill="#000000"/>'
    rays = "".join(
        f'<line x1="{310 + math.cos(i*math.pi/6)*32:.0f}" y1="{278 + math.sin(i*math.pi/6)*36:.0f}" '
        f'x2="{310 + math.cos(i*math.pi/6)*52:.0f}" y2="{278 + math.sin(i*math.pi/6)*58:.0f}" '
        f'stroke="#000000" stroke-width="6"/>'
        for i in range(12)
    )
    shift = 20 if fb else 0
    return (
        '<ellipse cx="256" cy="434" rx="164" ry="20" fill="#000000"/>'
        # Kiwi entero izquierdo blanco con contorno grueso y pelitos (no mancha negra solida)
        f'<g transform="translate({-shift},{-shift*0.5:.0f})">'
        '<ellipse cx="158" cy="248" rx="102" ry="122" transform="rotate(-14 158 248)" '
        'fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<path d="M 102 186 L 78 174 M 88 242 L 62 242 M 96 300 L 72 312 M 132 134 L 122 108 M 176 126 L 182 100" '
        'stroke="#000000" stroke-width="9"/>'
        '<path d="M 122 212 L 138 220 M 114 268 L 130 274 M 156 184 L 172 190 M 148 318 L 166 312" '
        'stroke="#000000" stroke-width="8"/>'
        '<ellipse cx="156" cy="134" rx="18" ry="10" fill="#000000"/>'
        '</g>'
        # Mitad cortada derecha
        f'<g transform="translate({shift*0.5:.0f},{-14 if fb else 0})">'
        '<ellipse cx="310" cy="278" rx="126" ry="144" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>'
        '<ellipse cx="310" cy="278" rx="106" ry="122" fill="#FFFFFF" stroke="#000000" stroke-width="8"/>'
        '<ellipse cx="310" cy="278" rx="34" ry="42" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>'
        + rays + seeds
        + '</g>'
        + ('<circle cx="448" cy="128" r="14" fill="#000000"/><circle cx="412" cy="88" r="11" fill="#000000"/>'
           + _sparkle(446, 206, 24) + _sparkle(82, 108, 24)
           if fb else '')
    )


def _kiosco(fb: bool) -> str:
    ground = '<path d="M 38 450 L 474 450 L 474 470 L 38 470 Z" fill="#000000"/>'
    # Kiosco argentino clasico: toldo a rayas, ventanilla grande, mostrador, caramelos/alfajores y cartel KIOSCO
    awning_y = -18 if fb else 0
    if fb:
        stripes = (
            '<polygon points="86,118 108,118 84,192 56,192" fill="#000000"/>'
            '<polygon points="164,118 228,118 228,192 152,192" fill="#000000"/>'
            '<polygon points="284,118 348,118 360,192 284,192" fill="#000000"/>'
            '<polygon points="404,118 426,118 456,192 428,192" fill="#000000"/>'
        )
    else:
        stripes = (
            '<polygon points="108,118 164,118 152,192 84,192" fill="#000000"/>'
            '<polygon points="228,118 284,118 284,192 228,192" fill="#000000"/>'
            '<polygon points="348,118 404,118 428,192 360,192" fill="#000000"/>'
        )
    awning = f"""
    <g transform="translate(0,{awning_y})">
      <polygon points="56,192 456,192 426,118 86,118" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      {stripes}
      <path d="M 56 192 Q 86 226 116 192 Q 146 226 176 192 Q 206 226 236 192 Q 266 226 296 192 Q 326 226 356 192 Q 386 226 416 192 Q 446 226 456 192"
            fill="none" stroke="#000000" stroke-width="14"/>
    </g>"""
    body = (
        '<rect x="86" y="196" width="340" height="252" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>'
        '<rect x="122" y="226" width="268" height="122" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>'
        '<circle cx="170" cy="264" r="18" fill="#000000"/>'
        '<line x1="170" y1="282" x2="170" y2="340" stroke="#000000" stroke-width="8"/>'
        '<rect x="214" y="286" width="54" height="54" rx="8" fill="#000000"/>'
        '<rect x="226" y="298" width="30" height="16" fill="#FFFFFF"/>'
        '<circle cx="316" cy="272" r="20" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        '<line x1="316" y1="292" x2="316" y2="340" stroke="#000000" stroke-width="8"/>'
        '<circle cx="358" cy="296" r="14" fill="#000000"/>'
        '<line x1="358" y1="310" x2="358" y2="340" stroke="#000000" stroke-width="7"/>'
        '<rect x="64" y="344" width="384" height="28" rx="8" fill="#000000"/>'
        '<rect x="108" y="384" width="296" height="48" rx="8" fill="#000000"/>'
        '<line x1="136" y1="408" x2="376" y2="408" stroke="#FFFFFF" stroke-width="10"/>'
    )
    sign_y = -18 if fb else 0
    sign = (
        f'<g transform="translate(0,{sign_y})">'
        '<rect x="150" y="60" width="212" height="58" rx="14" fill="#000000"/>'
        '<text x="256" y="102" text-anchor="middle" font-family="Arial Black, Arial" font-size="38" font-weight="900" fill="#FFFFFF">KIOSCO</text>'
        '</g>'
    )
    fx = (
        '<path d="M 38 112 Q 86 64 134 112 M 378 112 Q 426 64 474 112" fill="none" stroke="#000000" stroke-width="14"/>'
        + _sparkle(56, 62, 30) + _sparkle(456, 62, 30)
        + _sparkle(458, 268, 26) + _sparkle(54, 268, 26)
        + '<circle cx="256" cy="252" r="28" fill="#000000"/><circle cx="256" cy="252" r="12" fill="#FFFFFF"/>'
        '<rect x="128" y="384" width="256" height="48" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        '<text x="256" y="420" text-anchor="middle" font-family="Arial Black, Arial" font-size="32" font-weight="900" fill="#000000">ABIERTO</text>'
        if fb else ""
    )
    return ground + body + awning + sign + fx


def _luna(fb: bool) -> str:
    rot = -8 if fb else 0
    moon = f"""
    <g transform="rotate({rot} 256 256)">
      <path d="M 308 82 C 182 72 86 168 96 292 C 106 410 212 464 328 426
               C 368 412 400 386 418 352 C 330 374 232 324 220 228
               C 210 156 252 104 308 82 Z"
            fill="#000000"/>
      <!-- Cara interior blanca con crateres -->
      <path d="M 274 102 C 182 118 118 196 126 286 C 134 380 220 426 314 398
               C 242 384 196 318 192 238 C 188 176 220 128 274 102 Z"
            fill="#FFFFFF"/>
      <circle cx="164" cy="222" r="18" fill="#000000"/>
      <circle cx="160" cy="218" r="10" fill="#FFFFFF"/>
      <circle cx="176" cy="318" r="14" fill="#000000"/>
      <circle cx="172" cy="314" r="7" fill="#FFFFFF"/>
      <circle cx="226" cy="368" r="11" fill="#000000"/>
      <!-- Carita dulce en el borde de la media luna -->
      {('<path d="M 164 266 Q 178 250 192 266" fill="none" stroke="#000000" stroke-width="11"/>'
        '<path d="M 186 288 Q 204 304 220 284" fill="none" stroke="#000000" stroke-width="9"/>'
        if fb else
        '<path d="M 166 268 Q 182 280 196 266" fill="none" stroke="#000000" stroke-width="10"/>')}
    </g>"""
    stars = (
        _sparkle(368, 128, 36) + _sparkle(428, 226, 26) + _sparkle(338, 248, 22)
        + _sparkle(74, 114, 24) + _sparkle(406, 314, 20)
        + '<circle cx="316" cy="176" r="10" fill="#000000"/>'
        '<circle cx="446" cy="144" r="11" fill="#000000"/>'
        if fb else
        _sparkle(354, 148, 26) + _sparkle(414, 232, 18) + _sparkle(324, 250, 14)
    )
    return moon + stars


def _manzana(fb: bool) -> str:
    lift = -18 if fb else 0
    return (
        f'<g transform="translate(0,{lift})">'
        # Cabito y hoja con nervaduras
        '<path d="M 250 156 Q 248 94 282 64" fill="none" stroke="#000000" stroke-width="18"/>'
        '<path d="M 262 124 C 296 76 364 72 388 106 C 350 146 296 148 262 124 Z" fill="#000000"/>'
        '<path d="M 284 118 Q 328 104 370 106" fill="none" stroke="#FFFFFF" stroke-width="7"/>'
        # Manzana carnosa con contraste
        '<path d="M 256 168 C 202 128 96 154 96 266 C 96 368 176 446 228 434 '
        'C 246 430 250 416 256 416 C 262 416 266 430 284 434 '
        'C 336 446 416 368 416 266 C 416 154 310 128 256 168 Z" '
        'fill="#FFFFFF" stroke="#000000" stroke-width="16"/>'
        # Sombra media-luna negra a la derecha
        '<path d="M 358 188 C 396 224 404 308 356 376 C 330 410 296 426 276 422 '
        'C 334 396 366 320 358 242 C 356 218 354 202 358 188 Z" fill="#000000"/>'
        # Brillo izquierdo en negro solido
        '<path d="M 142 228 C 130 264 134 302 148 332" fill="none" stroke="#000000" stroke-width="16"/>'
        '<circle cx="164" cy="196" r="11" fill="#000000"/>'
        # Mordisco + gusanito feliz o semillas en Frame B
        + (
            '<circle cx="388" cy="264" r="56" fill="#FFFFFF"/><circle cx="378" cy="212" r="28" fill="#FFFFFF"/>'
            '<circle cx="374" cy="312" r="28" fill="#FFFFFF"/>'
            # Gusanito simpatico asomando de la mordida!
            '<circle cx="394" cy="260" r="32" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
            '<circle cx="384" cy="252" r="6" fill="#000000"/>'
            '<circle cx="406" cy="252" r="6" fill="#000000"/>'
            '<path d="M 384 270 Q 396 282 408 268" fill="none" stroke="#000000" stroke-width="7"/>'
            '<path d="M 384 232 L 376 210 M 404 232 L 414 210" stroke="#000000" stroke-width="7"/>'
            '<circle cx="374" cy="206" r="6" fill="#000000"/>'
            '<circle cx="416" cy="206" r="6" fill="#000000"/>'
            + _sparkle(96, 134, 22) + _sparkle(428, 138, 22)
            if fb else
            '<path d="M 226 176 Q 256 196 286 176" fill="none" stroke="#000000" stroke-width="10"/>'
        )
        + '</g>'
        '<ellipse cx="256" cy="458" rx="116" ry="16" fill="#000000"/>'
    )


def _naranja(fb: bool) -> str:
    slice_dx = 38 if fb else 0
    slice_dy = -42 if fb else 0
    slice_rot = -18 if fb else 0
    return (
        '<ellipse cx="256" cy="442" rx="154" ry="18" fill="#000000"/>'
        # Hoja batiendo en Frame B
        f'<g transform="rotate({-12 if fb else 0} 218 118)">'
        '<path d="M 218 118 Q 214 78 240 60" fill="none" stroke="#000000" stroke-width="15"/>'
        '<path d="M 226 104 C 258 62 322 62 344 96 C 306 128 258 128 226 104 Z" fill="#000000"/>'
        '<path d="M 244 100 Q 286 90 326 94" fill="none" stroke="#FFFFFF" stroke-width="6"/>'
        '</g>'
        '<circle cx="206" cy="264" r="144" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>'
        # Sombra y brillo limpio (sin puntitos chiquitos tipo ruido)
        '<path d="M 98 282 C 112 358 180 406 248 398 C 188 388 128 342 120 266 C 116 230 122 198 138 172 '
        'C 106 200 90 238 98 282 Z" fill="#000000"/>'
        '<path d="M 156 188 Q 186 156 226 158" fill="none" stroke="#000000" stroke-width="12"/>'
        '<circle cx="154" cy="222" r="12" fill="#000000"/>'
        # Gajo grande con segmentos marcados que salta en Frame B
        f'<g transform="translate({slice_dx},{slice_dy}) rotate({slice_rot} 326 322)">'
        '<path d="M 212 322 L 444 322 A 116 116 0 0 1 212 322 Z" fill="#000000"/>'
        '<path d="M 232 328 L 424 328 A 96 96 0 0 1 232 328 Z" fill="#FFFFFF"/>'
        '<line x1="328" y1="328" x2="328" y2="420" stroke="#000000" stroke-width="10"/>'
        '<line x1="328" y1="328" x2="262" y2="394" stroke="#000000" stroke-width="10"/>'
        '<line x1="328" y1="328" x2="394" y2="394" stroke="#000000" stroke-width="10"/>'
        '<line x1="328" y1="328" x2="294" y2="412" stroke="#000000" stroke-width="7"/>'
        '<line x1="328" y1="328" x2="362" y2="412" stroke="#000000" stroke-width="7"/>'
        '</g>'
        + ('<circle cx="446" cy="182" r="15" fill="#000000"/><circle cx="408" cy="140" r="11" fill="#000000"/>'
           '<circle cx="464" cy="236" r="10" fill="#000000"/>' + _sparkle(424, 96, 24) + _sparkle(76, 128, 22)
           if fb else '')
    )


def _nido(fb: bool) -> str:
    # Escalado +28% para llenar mejor el encuadre y pollito blanco con contorno negro nitido
    branch = (
        '<path d="M 18 416 Q 256 388 494 426" fill="none" stroke="#000000" stroke-width="26"/>'
        '<path d="M 96 410 C 60 368 38 346 60 332 C 92 348 110 380 96 410 Z" fill="#000000"/>'
        '<path d="M 418 414 C 450 368 480 346 494 364 C 472 396 444 412 418 414 Z" fill="#000000"/>'
    )
    eggs_or_chick = (
        # Frame B: pollito grande BLANCO con contorno negro + cascaron + notas grandes
        '<ellipse cx="164" cy="252" rx="48" ry="60" transform="rotate(-14 164 252)" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>'
        '<ellipse cx="348" cy="252" rx="46" ry="58" transform="rotate(14 348 252)" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>'
        '<circle cx="256" cy="196" r="74" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<path d="M 240 124 Q 256 88 274 122" fill="#000000"/>'
        '<circle cx="230" cy="186" r="13" fill="#000000"/><circle cx="225" cy="180" r="4.5" fill="#FFFFFF"/>'
        '<circle cx="282" cy="186" r="13" fill="#000000"/><circle cx="277" cy="180" r="4.5" fill="#FFFFFF"/>'
        '<polygon points="236,204 276,204 256,238" fill="#000000"/>'
        '<path d="M 206 254 L 228 232 L 256 262 L 284 232 L 306 256 L 306 308 L 206 308 Z" '
        'fill="#FFFFFF" stroke="#000000" stroke-width="13"/>'
        + _note(102, 114, 1.45) + _note(406, 98, 1.5) + _sparkle(452, 198, 22)
        if fb else
        '<ellipse cx="164" cy="242" rx="52" ry="68" transform="rotate(-14 164 242)" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<circle cx="152" cy="222" r="10" fill="#000000"/><circle cx="178" cy="248" r="8" fill="#000000"/>'
        '<ellipse cx="348" cy="242" rx="52" ry="68" transform="rotate(14 348 242)" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<circle cx="336" cy="222" r="10" fill="#000000"/><circle cx="362" cy="248" r="8" fill="#000000"/>'
        '<ellipse cx="256" cy="224" rx="58" ry="74" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>'
        '<circle cx="242" cy="198" r="12" fill="#000000"/><circle cx="276" cy="222" r="9" fill="#000000"/>'
    )
    nest = (
        '<path d="M 74 268 C 98 386 170 424 256 424 C 342 424 414 386 438 268 '
        'Q 256 306 74 268 Z" fill="#000000"/>'
        '<path d="M 96 308 Q 256 340 416 308" fill="none" stroke="#FFFFFF" stroke-width="11"/>'
        '<path d="M 122 352 Q 256 378 390 352" fill="none" stroke="#FFFFFF" stroke-width="11"/>'
        '<path d="M 156 392 Q 256 410 356 392" fill="none" stroke="#FFFFFF" stroke-width="9"/>'
        '<line x1="158" y1="294" x2="188" y2="372" stroke="#FFFFFF" stroke-width="8"/>'
        '<line x1="256" y1="306" x2="246" y2="394" stroke="#FFFFFF" stroke-width="8"/>'
        '<line x1="354" y1="294" x2="324" y2="372" stroke="#FFFFFF" stroke-width="8"/>'
        '<path d="M 94 324 L 40 306 M 418 324 L 472 302 M 120 374 L 74 386 M 392 372 L 444 384" '
        'stroke="#000000" stroke-width="12"/>'
    )
    return branch + eggs_or_chick + nest


def _noquis(fb: bool) -> str:
    plate_tx = f'transform="translate(0,{-14 if fb else 0}) rotate({-5 if fb else 0} 256 360)"'
    plate = (
        f'<g {plate_tx}>'
        '<ellipse cx="256" cy="402" rx="188" ry="40" fill="#000000"/>'
        '<ellipse cx="256" cy="368" rx="200" ry="62" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<ellipse cx="256" cy="360" rx="146" ry="38" fill="#000000"/>'
        '<ellipse cx="256" cy="354" rx="134" ry="30" fill="#FFFFFF"/>'
        # Montaña de ñoquis acanalados
        '<g>'
        '<ellipse cx="192" cy="336" rx="44" ry="26" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        '<ellipse cx="320" cy="336" rx="44" ry="26" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        '<ellipse cx="256" cy="322" rx="46" ry="27" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        '<ellipse cx="222" cy="288" rx="40" ry="24" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        '<ellipse cx="292" cy="288" rx="40" ry="24" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        # Estrias tipicas de tenedor
        '<path d="M 180 326 L 204 344 M 192 318 L 214 334 M 244 312 L 268 332 M 308 326 L 332 344 '
        'M 212 278 L 232 296 M 282 278 L 302 296" stroke="#000000" stroke-width="7"/>'
        # Salsa rica arriba + hojita de albahaca
        '<path d="M 210 296 Q 256 268 302 296 Q 282 322 256 308 Q 230 322 210 296 Z" fill="#000000"/>'
        '<path d="M 256 268 C 236 244 268 228 292 246 C 280 264 264 268 256 268 Z" fill="#000000"/>'
        '</g></g>'
    )
    steam = (
        f'<path d="M 164 {188 if fb else 224} Q 134 {136 if fb else 184} 168 {74 if fb else 144}" fill="none" stroke="#000000" stroke-width="{16 if fb else 12}"/>'
        f'<path d="M 248 {170 if fb else 208} Q 282 {120 if fb else 168} 246 {58 if fb else 128}" fill="none" stroke="#000000" stroke-width="{16 if fb else 12}"/>'
        f'<path d="M 326 {196 if fb else 224} Q 352 {150 if fb else 184} 324 {102 if fb else 144}" fill="none" stroke="#000000" stroke-width="{14 if fb else 12}"/>'
    )
    fork = ""
    if fb:
        fork = (
            # Tenedor grande levantando un ñoqui humeante!
            '<g transform="translate(382,130) rotate(24)">'
            '<rect x="-12" y="-104" width="24" height="142" rx="10" fill="#000000"/>'
            '<path d="M -34 36 L 34 36 L 28 96 L -28 96 Z" fill="#000000"/>'
            '<line x1="-22" y1="96" x2="-22" y2="122" stroke="#000000" stroke-width="10"/>'
            '<line x1="0" y1="96" x2="0" y2="126" stroke="#000000" stroke-width="10"/>'
            '<line x1="22" y1="96" x2="22" y2="122" stroke="#000000" stroke-width="10"/>'
            '<ellipse cx="0" cy="122" rx="44" ry="25" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>'
            '</g>'
            + _sparkle(96, 148, 30) + _sparkle(114, 232, 22) + _sparkle(446, 250, 24)
        )
    return steam + plate + fork


def build_group2() -> Dict[str, Callable[[bool], str]]:
    return {
        "iglu": _iglu,
        "jugo": _jugo,
        "jabon": _jabon,
        "kiwi": _kiwi,
        "kiosco": _kiosco,
        "luna": _luna,
        "manzana": _manzana,
        "naranja": _naranja,
        "nido": _nido,
        "noquis": _noquis,
    }
