#!/usr/bin/env python3
"""
Arte ilustrado 1-bit B/N (512x512 -> 128x128) para ABC Extra — Grupo 1 (11 sprites):
arbol, arana, banana, caracol, dinosaurio, delfin, estrella, flor, frutilla, hongo, iman.

Cada funcion recibe `frame_b: bool` y devuelve SVG interior de 512x512 con:
  - Estilo libro infantil rico (alto contraste B/N, rellenos negros con brillos blancos,
    tramas 1-bit, caras tiernas, contexto/suelo).
  - Animacion Frame A -> Frame B clara y expresiva sincronizada con el SFX.
"""

from __future__ import annotations

import math
from typing import Callable, Dict


def _star_pts(cx: float, cy: float, r_out: float, r_in: float, n: int = 5, rot: float = -math.pi / 2) -> str:
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + math.cos(a) * r:.1f},{cy + math.sin(a) * r:.1f}")
    return " ".join(pts)


def _sparkle(cx: float, cy: float, r: float = 16.0) -> str:
    ri = r * 0.28
    return (
        f'<path d="M {cx:.1f} {cy-r:.1f} Q {cx+ri:.1f} {cy-ri:.1f} {cx+r:.1f} {cy:.1f} '
        f'Q {cx+ri:.1f} {cy+ri:.1f} {cx:.1f} {cy+r:.1f} '
        f'Q {cx-ri:.1f} {cy+ri:.1f} {cx-r:.1f} {cy:.1f} '
        f'Q {cx-ri:.1f} {cy-ri:.1f} {cx:.1f} {cy-r:.1f} Z" fill="#000000"/>'
    )


def _note(cx: float, cy: float, s: float = 1.0) -> str:
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({s:.2f})">'
        f'<ellipse cx="0" cy="18" rx="13" ry="10" transform="rotate(-18 0 18)" fill="#000000"/>'
        f'<line x1="10" y1="15" x2="10" y2="-28" stroke="#000000" stroke-width="8"/>'
        f'<path d="M 10 -28 Q 34 -20 30 0 Q 20 -10 10 -12 Z" fill="#000000"/>'
        f'</g>'
    )


def _arbol(fb: bool) -> str:
    sway = 14 if fb else 0
    ground = (
        '<path d="M 68 452 Q 256 426 444 452 Q 446 472 256 472 Q 66 472 68 452 Z" fill="#000000"/>'
        '<path d="M 106 448 Q 256 432 406 448" fill="none" stroke="#FFFFFF" stroke-width="7"/>'
        '<path d="M 102 442 L 90 416 M 116 440 L 122 414 M 392 440 L 402 414 M 408 442 L 424 420" '
        'stroke="#000000" stroke-width="10"/>'
    )
    trunk = (
        '<path d="M 212 258 C 210 340 202 406 160 448 L 352 448 C 310 406 302 340 300 258 Z" '
        'fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<path d="M 226 292 C 228 334 220 376 196 428" fill="none" stroke="#000000" stroke-width="10"/>'
        '<path d="M 278 286 C 276 336 286 382 314 428" fill="none" stroke="#000000" stroke-width="10"/>'
        '<path d="M 248 282 L 244 316" fill="none" stroke="#000000" stroke-width="9"/>'
        '<ellipse cx="256" cy="358" rx="22" ry="26" fill="#000000"/>'
        + ('<circle cx="248" cy="354" r="5" fill="#FFFFFF"/><circle cx="264" cy="354" r="5" fill="#FFFFFF"/>' if fb else '')
    )
    # 4 manzanas blancas limpias con contorno negro y tallito (sin arcos que parezcan cara triste)
    apples = (
        '<circle cx="164" cy="196" r="24" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        '<path d="M 164 172 Q 172 156 184 162" fill="none" stroke="#000000" stroke-width="7"/>'
        '<circle cx="266" cy="134" r="24" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        '<path d="M 266 110 Q 274 96 286 102" fill="none" stroke="#000000" stroke-width="7"/>'
        '<circle cx="354" cy="204" r="23" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        '<path d="M 354 181 Q 362 166 374 172" fill="none" stroke="#000000" stroke-width="7"/>'
        + ('' if fb else
           '<circle cx="236" cy="238" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
           '<path d="M 236 216 Q 244 202 256 208" fill="none" stroke="#000000" stroke-width="7"/>')
    )
    canopy = f"""
    <g transform="translate({sway},0)">
      <path d="M 118 282 C 58 274 52 184 114 162 C 102 92 182 48 238 80
               C 262 30 356 42 374 104 C 446 108 466 198 412 240
               C 444 286 386 332 326 306 C 288 332 224 328 190 302
               C 156 320 124 304 118 282 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <path d="M 128 276 C 156 306 184 294 202 286 C 234 312 284 314 318 290
               C 368 312 414 278 398 246 C 362 276 312 268 276 268
               C 220 278 164 268 128 276 Z" fill="#000000"/>
      {apples}
    </g>"""
    anim = (
        # Manzana cayendo libre con mini rayitas de movimiento (sin hilo vertical tipo pendulo)
        '<circle cx="122" cy="368" r="24" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        '<path d="M 122 344 Q 130 330 142 336" fill="none" stroke="#000000" stroke-width="7"/>'
        '<path d="M 104 318 L 104 334 M 142 316 L 142 332" stroke="#000000" stroke-width="8"/>'
        '<path d="M 412 114 Q 440 94 458 122 Q 430 134 412 114 Z" fill="#000000"/>'
        '<path d="M 426 296 Q 456 278 468 308 Q 440 318 426 296 Z" fill="#000000"/>'
        '<path d="M 44 106 Q 76 92 98 112 M 36 142 Q 70 128 96 146" fill="none" stroke="#000000" stroke-width="10"/>'
        '<path d="M 416 72 Q 434 52 452 68 Q 468 50 484 70" fill="none" stroke="#000000" stroke-width="10"/>'
        if fb else ""
    )
    return ground + trunk + canopy + anim


def _arana(fb: bool) -> str:
    dy = 42 if fb else 0
    # Telarana detallada en esquina superior izquierda
    web = (
        '<path d="M 24 24 L 24 196 M 24 24 L 188 118 M 24 24 L 196 24 M 24 24 L 122 182" '
        'fill="none" stroke="#000000" stroke-width="7"/>'
        '<path d="M 24 72 Q 58 68 72 48 Q 84 36 86 24" fill="none" stroke="#000000" stroke-width="6"/>'
        '<path d="M 24 122 Q 86 112 110 74 Q 130 50 136 24" fill="none" stroke="#000000" stroke-width="6"/>'
    )
    thread = f'<line x1="256" y1="22" x2="256" y2="{190 + dy}" stroke="#000000" stroke-width="10"/>'
    # 8 patitas peludas articuladas (suben/bailan en Frame B)
    leg_lift = -26 if fb else 0
    legs = ""
    for i in range(4):
        y0 = 236 + dy + i * 16
        spread = 86 + (2 - abs(i - 1.5)) * 34
        yk = y0 - 52 + i * 16 + (leg_lift if i % 2 == 0 else -leg_lift * 0.4)
        yf = y0 + 28 + i * 18 + (-leg_lift * 0.6 if i % 2 == 1 else leg_lift * 0.3)
        legs += f'<path d="M 192 {y0:.0f} L {256-spread:.0f} {yk:.0f} L {256-spread-36:.0f} {yf:.0f}" fill="none" stroke="#000000" stroke-width="15"/>'
        legs += f'<path d="M 320 {y0:.0f} L {256+spread:.0f} {yk:.0f} L {256+spread+36:.0f} {yf:.0f}" fill="none" stroke="#000000" stroke-width="15"/>'
    body = f"""
    <g transform="translate(0,{dy})">
      <!-- Abdomen grande negro con patron de estrella/rayas blancas -->
      <ellipse cx="256" cy="212" rx="68" ry="56" fill="#000000"/>
      <ellipse cx="232" cy="192" rx="20" ry="11" transform="rotate(-24 232 192)" fill="#FFFFFF"/>
      <path d="M 222 232 Q 256 248 290 232" fill="none" stroke="#FFFFFF" stroke-width="8"/>
      <circle cx="282" cy="206" r="8" fill="#FFFFFF"/>
      <!-- Cabeza redonda tierna -->
      <circle cx="256" cy="296" r="68" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <!-- Pelito/copete -->
      <path d="M 244 232 Q 256 210 268 232" fill="#000000"/>
      <!-- Ojos grandes expresivos -->
      <circle cx="228" cy="290" r="22" fill="#000000"/>
      <circle cx="220" cy="281" r="8" fill="#FFFFFF"/>
      <circle cx="234" cy="298" r="4" fill="#FFFFFF"/>
      <circle cx="284" cy="290" r="22" fill="#000000"/>
      <circle cx="276" cy="281" r="8" fill="#FFFFFF"/>
      <circle cx="290" cy="298" r="4" fill="#FFFFFF"/>
      <!-- Mejillas y boca -->
      <ellipse cx="204" cy="316" rx="10" ry="6" fill="#000000"/>
      <ellipse cx="308" cy="316" rx="10" ry="6" fill="#000000"/>
      {('<path d="M 230 322 Q 256 356 282 322 Z" fill="#000000"/><path d="M 242 324 L 246 336 L 252 324 M 260 324 L 266 336 L 270 324" fill="#FFFFFF"/>'
        if fb else '<path d="M 232 324 Q 256 346 280 324" fill="none" stroke="#000000" stroke-width="11"/>')}
    </g>"""
    fx = (
        _sparkle(414, 108, 22) + _sparkle(446, 168, 15) + _sparkle(98, 418, 18)
        + '<line x1="234" y1="88" x2="234" y2="142" stroke="#000000" stroke-width="8"/>'
        '<line x1="278" y1="102" x2="278" y2="150" stroke="#000000" stroke-width="8"/>'
        if fb else _sparkle(418, 128, 14)
    )
    return web + thread + legs + body + fx


def _banana(fb: bool) -> str:
    if not fb:
        return """
        <g>
          <ellipse cx="264" cy="436" rx="146" ry="22" fill="#000000"/>
          <!-- Banana trasera -->
          <path d="M 164 114 C 242 98 378 184 410 328 C 416 360 390 384 362 370
                   C 324 252 228 178 148 156 C 128 148 138 118 164 114 Z"
                fill="#000000"/>
          <path d="M 178 132 C 254 134 342 216 374 328" fill="none" stroke="#FFFFFF" stroke-width="12"/>
          <!-- Banana delantera curva -->
          <path d="M 122 152 C 146 296 248 394 402 414 C 430 416 444 384 418 360
                   C 304 324 218 238 190 132 C 178 104 118 116 122 152 Z"
                fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
          <path d="M 156 178 C 180 278 260 356 376 382" fill="none" stroke="#000000" stroke-width="11"/>
          <path d="M 192 174 C 216 254 274 316 346 344" fill="none" stroke="#000000" stroke-width="7"/>
          <path d="M 118 118 L 146 72 Q 162 62 178 82 L 194 134 L 122 152 Z" fill="#000000"/>
          <ellipse cx="422" cy="390" rx="18" ry="15" fill="#000000"/>
        </g>"""
    else:
        return (
            '<g>'
            '<ellipse cx="264" cy="436" rx="142" ry="20" fill="#000000"/>'
            # Misma banana curva, ahora con la cascara bajada mostrando la pulpa blanca limpia (sin cara)
            '<path d="M 192 114 C 228 84 268 96 276 130 C 288 184 304 238 338 286 '
            'L 272 308 C 234 256 206 196 192 114 Z" '
            'fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
            '<path d="M 228 142 C 242 186 258 228 286 268" fill="none" stroke="#000000" stroke-width="7" stroke-dasharray="14 14"/>'
            # Cascara curvada izquierda bajada
            '<path d="M 218 224 C 162 204 114 238 96 308 C 142 304 188 278 232 254 Z" '
            'fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
            '<path d="M 206 238 C 162 228 134 254 118 288" fill="none" stroke="#000000" stroke-width="8"/>'
            # Cascara curvada derecha bajada
            '<path d="M 294 218 C 350 186 410 210 434 272 C 390 278 342 260 298 244 Z" '
            'fill="#000000"/>'
            '<path d="M 314 226 C 356 208 390 226 412 258" fill="none" stroke="#FFFFFF" stroke-width="9"/>'
            # Mitad inferior con cascara intacta
            '<path d="M 204 250 C 228 334 292 396 398 410 C 424 412 436 382 414 360 '
            'C 350 342 304 296 286 244 Z" '
            'fill="#FFFFFF" stroke="#000000" stroke-width="16"/>'
            '<path d="M 238 286 C 266 336 312 372 378 386" fill="none" stroke="#000000" stroke-width="11"/>'
            '<ellipse cx="418" cy="388" rx="18" ry="15" fill="#000000"/>'
            + _sparkle(136, 128, 22) + _sparkle(364, 118, 24) + _sparkle(156, 192, 14)
            + '</g>'
        )


def _caracol(fb: bool) -> str:
    dx = 16 if fb else 0
    lift = -18 if fb else 0
    ground = (
        '<path d="M 52 426 Q 256 408 460 426 Q 460 448 256 448 Q 52 448 52 426 Z" fill="#000000"/>'
        '<path d="M 90 420 Q 150 412 200 420" fill="none" stroke="#FFFFFF" stroke-width="7"/>'
        + ('<path d="M 58 394 Q 108 386 154 396" fill="none" stroke="#000000" stroke-width="9" stroke-dasharray="14 14"/>'
           if fb else '')
    )
    body = f"""
    <g transform="translate({dx},0)">
      <!-- Cuerpo gordo con textura -->
      <path d="M 68 400 C 66 364 142 350 264 354 C 336 356 362 {316+lift} 376 {242+lift}
               C 386 {196+lift} 444 {204+lift} 442 {260+lift}
               C 440 340 414 406 336 410 L 96 410 C 78 410 68 408 68 400 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <!-- Franja oscura panza / sombreado -->
      <path d="M 86 392 Q 248 384 364 392 C 344 406 144 408 86 392 Z" fill="#000000"/>
      <!-- Antenitas con ojitos grandes -->
      <line x1="398" y1="{212+lift}" x2="{382 + (14 if fb else 0)}" y2="{132+lift}" stroke="#000000" stroke-width="11"/>
      <line x1="428" y1="{218+lift}" x2="{452 + (12 if fb else 0)}" y2="{148+lift}" stroke="#000000" stroke-width="11"/>
      <circle cx="{380 + (14 if fb else 0)}" cy="{122+lift}" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="{384 + (14 if fb else 0)}" cy="{122+lift}" r="10" fill="#000000"/>
      <circle cx="{380 + (14 if fb else 0)}" cy="{117+lift}" r="4" fill="#FFFFFF"/>
      <circle cx="{454 + (12 if fb else 0)}" cy="{140+lift}" r="20" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="{458 + (12 if fb else 0)}" cy="{140+lift}" r="9" fill="#000000"/>
      <circle cx="{454 + (12 if fb else 0)}" cy="{135+lift}" r="3.5" fill="#FFFFFF"/>
      <!-- Sonrisa -->
      <path d="M 402 {286+lift} Q 424 {308+lift} 440 {282+lift}" fill="none" stroke="#000000" stroke-width="9"/>
      <!-- Caparazon grande con bandas negras en espiral -->
      <circle cx="212" cy="272" r="118" fill="#000000"/>
      <circle cx="212" cy="272" r="98" fill="#FFFFFF"/>
      <path d="M 212 272 m -84 0 a 84 84 0 1 1 168 0 a 62 62 0 1 1 -124 0 a 40 40 0 1 1 80 0 a 18 18 0 1 1 -36 0"
            fill="none" stroke="#000000" stroke-width="18"/>
      <!-- Detalles radiales de caparazon -->
      <line x1="212" y1="158" x2="212" y2="188" stroke="#000000" stroke-width="9"/>
      <line x1="120" y1="214" x2="146" y2="232" stroke="#000000" stroke-width="9"/>
      <line x1="106" y1="304" x2="136" y2="294" stroke="#000000" stroke-width="9"/>
      <line x1="298" y1="204" x2="274" y2="224" stroke="#000000" stroke-width="9"/>
      <ellipse cx="164" cy="206" rx="18" ry="9" transform="rotate(-38 164 206)" fill="#FFFFFF"/>
    </g>"""
    fx = _sparkle(338, 92, 18) + _sparkle(102, 128, 16) + _sparkle(474, 210, 14) if fb else ""
    return ground + body + fx


def _dinosaurio(fb: bool) -> str:
    ground = (
        '<path d="M 42 452 Q 256 432 470 452 Q 470 472 256 472 Q 42 472 42 452 Z" fill="#000000"/>'
        '<path d="M 76 436 L 62 406 M 424 434 L 438 404 M 442 438 L 460 416" stroke="#000000" stroke-width="10"/>'
    )
    lift = -34 if fb else 0
    leg_l = 0 if fb else 0
    leg_r = -28 if fb else 0
    # Dino brontosaurio/stegosaurio simpatico, mas robusto, con cuello curvo y placas dorsales bien claras
    head = (
        '<g transform="translate(346,126) rotate(-14)">'
        '<path d="M -52 28 C -56 -34 -12 -64 44 -54 C 86 -46 106 -22 96 4 L 28 8 L 88 34 '
        'C 76 58 22 60 -52 28 Z" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<path d="M 28 8 L 94 2 L 82 34 Z" fill="#000000"/>'
        '<polygon points="40,7 48,20 56,5" fill="#FFFFFF"/>'
        '<polygon points="64,5 72,18 80,3" fill="#FFFFFF"/>'
        '<circle cx="2" cy="-24" r="20" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
        '<circle cx="8" cy="-24" r="10" fill="#000000"/>'
        '<circle cx="4" cy="-29" r="4" fill="#FFFFFF"/>'
        '<circle cx="72" cy="-30" r="6" fill="#000000"/>'
        '</g>'
        if fb else
        '<g transform="translate(346,136)">'
        '<path d="M -50 26 C -54 -34 -10 -62 46 -52 C 92 -42 108 -4 88 32 '
        'C 72 62 12 58 -50 26 Z" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<circle cx="6" cy="-20" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>'
        '<circle cx="11" cy="-20" r="9" fill="#000000"/>'
        '<circle cx="7" cy="-25" r="3.5" fill="#FFFFFF"/>'
        '<circle cx="66" cy="-20" r="6" fill="#000000"/>'
        '<path d="M 14 14 Q 50 28 82 4" fill="none" stroke="#000000" stroke-width="10"/>'
        '</g>'
    )
    plates = (
        '<path d="M 116 296 L 138 248 L 166 286 Z" fill="#000000"/>'
        '<path d="M 168 274 L 198 220 L 228 268 Z" fill="#000000"/>'
        '<path d="M 228 266 L 260 212 L 288 264 Z" fill="#000000"/>'
        '<path d="M 284 260 L 306 218 L 326 254 Z" fill="#000000"/>'
        '<path d="M 294 218 L 258 198 L 298 172 Z" fill="#000000"/>'
    )
    body = f"""
    <g transform="translate(0,{lift})">
      {plates}
      <!-- Cuerpo robusto con cola alegre -->
      <path d="M 46 {300 if fb else 334} C 92 288 148 272 214 264 C 266 258 292 232 296 154
               L 356 158 C 358 258 370 356 322 388 L 178 388 C 118 388 74 368 46 {300 if fb else 334} Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <!-- Pancita curva y manchitas bonitas -->
      <path d="M 190 364 Q 254 382 322 360" fill="none" stroke="#000000" stroke-width="10"/>
      <ellipse cx="186" cy="306" rx="22" ry="16" fill="#000000"/>
      <ellipse cx="246" cy="296" rx="20" ry="14" fill="#000000"/>
      <ellipse cx="136" cy="328" rx="16" ry="12" fill="#000000"/>
      <ellipse cx="298" cy="316" rx="18" ry="14" fill="#000000"/>
      {head}
      <g transform="translate(0,{leg_l})">
        <path d="M 156 368 L 156 440 L 214 440 L 214 376 Z" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
        <path d="M 176 440 L 176 418 M 196 440 L 196 418" stroke="#000000" stroke-width="9"/>
      </g>
      <g transform="translate(0,{leg_r})">
        <path d="M 272 368 L 272 440 L 330 440 L 330 370 Z" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
        <path d="M 292 440 L 292 418 M 312 440 L 312 418" stroke="#000000" stroke-width="9"/>
      </g>
    </g>"""
    # Hojita tierna flotando cerca en Frame A, rugido + estrellitas + lineas de salto en Frame B
    fx = (
        '<path d="M 432 76 Q 470 112 436 154 M 460 50 Q 504 108 468 178" '
        'fill="none" stroke="#000000" stroke-width="14"/>'
        '<path d="M 96 420 L 56 410 M 108 440 L 58 440 M 356 418 L 404 404 M 360 440 L 414 440" '
        'stroke="#000000" stroke-width="12"/>'
        + _sparkle(420, 210, 24) + _sparkle(108, 126, 24)
        if fb else
        '<path d="M 426 118 C 460 88 486 118 462 146 C 440 160 422 142 426 118 Z" fill="#000000"/>'
    )
    return ground + body + fx


def _delfin(fb: bool) -> str:
    lift = -34 if fb else 0
    rot = -10 if fb else 0
    waves = (
        '<path d="M 36 378 Q 92 332 148 378 T 260 378 T 372 378 T 476 378 L 476 462 L 36 462 Z" '
        'fill="#000000"/>'
        '<path d="M 52 396 Q 108 362 164 396 T 276 396 T 388 396 T 462 396" '
        'fill="none" stroke="#FFFFFF" stroke-width="11"/>'
        '<path d="M 76 430 Q 146 404 216 430 T 356 430 T 456 430" '
        'fill="none" stroke="#FFFFFF" stroke-width="8"/>'
    )
    body = f"""
    <g transform="translate(0,{lift}) rotate({rot} 256 230)">
      <!-- Aleta dorsal -->
      <path d="M 218 164 C 228 96 276 80 286 104 C 276 128 286 156 286 168 Z" fill="#000000"/>
      <!-- Cuerpo curvo saltando -->
      <path d="M 96 318 C 118 192 206 132 308 158 C 362 172 392 212 406 232
               L 456 244 C 464 252 456 272 436 272 L 380 264
               C 332 232 246 218 164 334 Z"
            fill="#000000"/>
      <!-- Panza blanca brillante -->
      <path d="M 150 326 C 194 236 284 216 372 254 C 392 260 408 260 426 262
               C 386 282 326 254 274 268 C 220 282 184 308 162 332 Z"
            fill="#FFFFFF"/>
      <!-- Brillo superior lomo -->
      <path d="M 176 196 Q 248 156 324 176" fill="none" stroke="#FFFFFF" stroke-width="11"/>
      <!-- Aleta pectoral -->
      <path d="M 272 248 C 254 282 222 304 212 292 C 218 266 236 242 258 232 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <!-- Cola bifurcada -->
      <path d="M 116 308 C 82 316 56 346 46 368 C 76 364 102 350 124 330
               C 138 358 162 376 184 382 C 176 352 160 328 140 314 Z"
            fill="#000000"/>
      <!-- Ojo tierno + sonrisa -->
      <circle cx="352" cy="212" r="11" fill="#FFFFFF"/>
      <circle cx="354" cy="212" r="6" fill="#000000"/>
      <circle cx="352" cy="209" r="2.5" fill="#FFFFFF"/>
      <path d="M 380 248 Q 412 256 440 248" fill="none" stroke="#000000" stroke-width="7"/>
    </g>"""
    fx = (
        # Salpicaduras, arco de agua y gotas
        '<path d="M 112 318 C 92 272 78 250 64 238 M 140 328 C 132 288 128 262 118 242" '
        'fill="none" stroke="#000000" stroke-width="10"/>'
        '<circle cx="62" cy="212" r="11" fill="#000000"/>'
        '<circle cx="110" cy="208" r="13" fill="#000000"/>'
        '<circle cx="430" cy="144" r="12" fill="#000000"/>'
        '<circle cx="394" cy="108" r="9" fill="#000000"/>'
        '<path d="M 358 128 Q 378 86 418 76" fill="none" stroke="#000000" stroke-width="9"/>'
        + _sparkle(426, 294, 16) + _sparkle(178, 98, 18)
        if fb else '<circle cx="426" cy="166" r="10" fill="#000000"/>'
    )
    return body + waves + fx


def _estrella(fb: bool) -> str:
    rot = -math.pi / 2 + (0.14 if fb else 0.0)
    r_out = 176 if fb else 160
    r_in = 84 if fb else 76
    pts = _star_pts(256, 260, r_out, r_in, n=5, rot=rot)
    inner_pts = _star_pts(256, 260, r_out - 28, r_in - 16, n=5, rot=rot)
    rays = ""
    if fb:
        for i in range(5):
            a = rot + (i + 0.5) * 2 * math.pi / 5
            x0, y0 = 256 + math.cos(a) * 142, 260 + math.sin(a) * 142
            x1, y1 = 256 + math.cos(a) * 212, 260 + math.sin(a) * 212
            rays += f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x1:.0f}" y2="{y1:.0f}" stroke="#000000" stroke-width="13"/>'
    face = (
        # Guiño feliz y sonrisa grande en Frame B
        '<circle cx="222" cy="242" r="19" fill="#000000"/><circle cx="215" cy="235" r="7" fill="#FFFFFF"/>'
        '<path d="M 272 246 Q 290 222 308 246" fill="none" stroke="#000000" stroke-width="13"/>'
        '<ellipse cx="194" cy="272" rx="14" ry="8" fill="#000000"/>'
        '<ellipse cx="318" cy="272" rx="14" ry="8" fill="#000000"/>'
        '<path d="M 218 282 Q 256 332 294 282 Z" fill="#000000"/>'
        '<path d="M 238 308 Q 256 296 274 308" fill="#FFFFFF"/>'
        if fb else
        '<circle cx="222" cy="244" r="17" fill="#000000"/><circle cx="216" cy="238" r="6" fill="#FFFFFF"/>'
        '<circle cx="290" cy="244" r="17" fill="#000000"/><circle cx="284" cy="238" r="6" fill="#FFFFFF"/>'
        '<ellipse cx="194" cy="272" rx="11" ry="7" fill="#000000"/>'
        '<ellipse cx="318" cy="272" rx="11" ry="7" fill="#000000"/>'
        '<path d="M 224 284 Q 256 314 288 284" fill="none" stroke="#000000" stroke-width="12"/>'
    )
    sparks = (
        _sparkle(82, 108, 28) + _sparkle(436, 114, 24) + _sparkle(88, 398, 22) + _sparkle(428, 394, 26)
        if fb else _sparkle(96, 116, 18) + _sparkle(420, 128, 16)
    )
    return (
        rays
        + f'<polygon points="{pts}" fill="#000000" stroke="#000000" stroke-width="18"/>'
        + f'<polygon points="{inner_pts}" fill="#FFFFFF"/>'
        + face
        + sparks
    )


def _flor(fb: bool) -> str:
    ground = (
        '<path d="M 96 456 Q 256 434 416 456 Q 416 474 256 474 Q 96 474 96 456 Z" fill="#000000"/>'
        '<path d="M 134 452 Q 124 416 112 396 M 378 452 Q 392 414 406 398" stroke="#000000" stroke-width="10"/>'
    )
    stem = (
        f'<path d="M 256 266 Q {272 if fb else 242} 360 256 452" fill="none" stroke="#000000" stroke-width="20"/>'
        # Dos hojas gruesas con relleno negro y nervadura blanca
        '<path d="M 254 398 C 194 402 142 362 132 324 C 190 318 238 352 254 398 Z" fill="#000000"/>'
        '<path d="M 148 334 Q 198 362 246 392" fill="none" stroke="#FFFFFF" stroke-width="8"/>'
        '<path d="M 258 372 C 318 376 370 338 380 298 C 322 292 274 328 258 372 Z" fill="#000000"/>'
        '<path d="M 364 308 Q 314 338 266 368" fill="none" stroke="#FFFFFF" stroke-width="8"/>'
    )
    n_pet = 8
    r_p = 64 if fb else 56
    dist = 96 if fb else 84
    rot_off = 0.2 if fb else 0.0
    petals = ""
    for i in range(n_pet):
        a = rot_off + i * 2 * math.pi / n_pet
        px = 256 + math.cos(a) * dist
        py = 186 + math.sin(a) * dist
        fill = "#000000" if i % 2 == 0 else "#FFFFFF"
        petals += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r_p}" fill="{fill}" stroke="#000000" stroke-width="14"/>'
        if i % 2 == 0:
            petals += f'<circle cx="{px + math.cos(a)*14:.1f}" cy="{py + math.sin(a)*14:.1f}" r="14" fill="#FFFFFF"/>'
    center = (
        '<circle cx="256" cy="186" r="68" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<circle cx="234" cy="176" r="11" fill="#000000"/>'
        '<circle cx="278" cy="176" r="11" fill="#000000"/>'
        + ('<path d="M 228 202 Q 256 232 284 202 Z" fill="#000000"/>'
           if fb else '<path d="M 232 204 Q 256 226 280 204" fill="none" stroke="#000000" stroke-width="10"/>')
    )
    bee = ""
    if fb:
        bee = (
            '<g transform="translate(416,104)">'
            '<ellipse cx="-8" cy="-22" rx="16" ry="22" transform="rotate(-22 -8 -22)" fill="#FFFFFF" stroke="#000000" stroke-width="8"/>'
            '<ellipse cx="14" cy="-20" rx="14" ry="20" transform="rotate(24 14 -20)" fill="#FFFFFF" stroke="#000000" stroke-width="8"/>'
            '<ellipse cx="0" cy="4" rx="28" ry="20" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>'
            '<rect x="-12" y="-15" width="10" height="38" fill="#000000"/>'
            '<rect x="6" y="-15" width="9" height="38" fill="#000000"/>'
            '<circle cx="-18" cy="0" r="4" fill="#000000"/>'
            '</g>'
            '<path d="M 358 142 Q 378 164 398 134" fill="none" stroke="#000000" stroke-width="7" stroke-dasharray="10 10"/>'
            + _sparkle(96, 108, 20)
        )
    return ground + stem + petals + center + bee


def _frutilla(fb: bool) -> str:
    lift = -18 if fb else 0
    return f"""
    <g transform="translate(0,{lift})">
      <!-- Cuerpo BLANCO con contorno negro grueso y semillas negras nitidas -->
      <path d="M 134 176 C 102 246 134 358 214 422 C 242 444 270 444 298 422
               C 378 358 410 246 378 176 C 352 130 296 128 256 146
               C 216 128 160 130 134 176 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <!-- Caliz de hojas separado claramente con borde blanco -->
      <path d="M 256 118 C 248 74 264 56 280 62 C 276 88 270 106 266 118 Z" fill="#000000"/>
      <path d="M 256 126 C 216 90 156 102 128 148 C 176 170 224 162 256 140
               C 288 162 336 170 384 148 C 356 102 296 90 256 126 Z"
            fill="#000000" stroke="#FFFFFF" stroke-width="8"/>
      <path d="M 256 136 L 220 184 L 256 160 L 292 184 Z" fill="#000000"/>
      <path d="M 156 142 Q 202 146 244 134 M 356 142 Q 310 146 268 134" fill="none" stroke="#FFFFFF" stroke-width="7"/>
      <!-- Brillo curvo lateral + semillas negras clasicas -->
      <path d="M 158 210 C 144 256 156 306 184 342" fill="none" stroke="#000000" stroke-width="12"/>
      <ellipse cx="218" cy="218" rx="9" ry="14" fill="#000000"/>
      <ellipse cx="272" cy="212" rx="9" ry="14" fill="#000000"/>
      <ellipse cx="322" cy="222" rx="9" ry="14" fill="#000000"/>
      <ellipse cx="204" cy="272" rx="9" ry="14" fill="#000000"/>
      <ellipse cx="256" cy="264" rx="9" ry="14" fill="#000000"/>
      <ellipse cx="308" cy="274" rx="9" ry="14" fill="#000000"/>
      <ellipse cx="228" cy="326" rx="9" ry="14" fill="#000000"/>
      <ellipse cx="282" cy="328" rx="9" ry="14" fill="#000000"/>
      <ellipse cx="256" cy="378" rx="9" ry="14" fill="#000000"/>
      {('<circle cx="384" cy="256" r="46" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        '<circle cx="404" cy="256" r="48" fill="#FFFFFF"/>'
        '<circle cx="372" cy="206" r="24" fill="#FFFFFF"/>'
        '<circle cx="368" cy="306" r="26" fill="#FFFFFF"/>'
        '<circle cx="436" cy="284" r="12" fill="#000000"/>'
        '<circle cx="422" cy="228" r="10" fill="#000000"/>'
        if fb else '')}
    </g>""" + (
        _sparkle(102, 128, 22) + _sparkle(420, 122, 24)
        + '<ellipse cx="256" cy="456" rx="96" ry="14" fill="#000000"/>'
        if fb else
        '<ellipse cx="256" cy="456" rx="116" ry="16" fill="#000000"/>'
    )


def _hongo(fb: bool) -> str:
    lift = -34 if fb else 0
    ground = (
        '<path d="M 66 452 Q 256 428 446 452 Q 446 472 256 472 Q 66 472 66 452 Z" fill="#000000"/>'
        '<path d="M 102 442 L 88 410 M 120 440 L 128 408 M 388 440 L 398 408 M 408 442 L 424 412" '
        'stroke="#000000" stroke-width="11"/>'
    )
    mush = f"""
    <g transform="translate(0,{lift})">
      <!-- Tronquito simpatico -->
      <path d="M 192 276 C 186 356 172 414 198 438 L 314 438 C 340 414 326 356 320 276 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <!-- Laminas bajo el sombrero -->
      <path d="M 96 276 Q 256 312 416 276" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <line x1="154" y1="286" x2="188" y2="274" stroke="#000000" stroke-width="8"/>
      <line x1="358" y1="286" x2="324" y2="274" stroke="#000000" stroke-width="8"/>
      <!-- Carita tierna -->
      <circle cx="230" cy="348" r="14" fill="#000000"/><circle cx="226" cy="343" r="5" fill="#FFFFFF"/>
      <circle cx="282" cy="348" r="14" fill="#000000"/><circle cx="278" cy="343" r="5" fill="#FFFFFF"/>
      <ellipse cx="206" cy="368" rx="10" ry="6" fill="#000000"/>
      <ellipse cx="306" cy="368" rx="10" ry="6" fill="#000000"/>
      {('<path d="M 234 374 Q 256 404 278 374 Z" fill="#000000"/>'
        if fb else '<path d="M 236 376 Q 256 394 276 376" fill="none" stroke="#000000" stroke-width="10"/>')}
      <!-- Sombrero grande negro con lunares blancos -->
      <path d="M 78 276 C 84 128 164 68 256 68 C 348 68 428 128 434 276
               Q 256 312 78 276 Z"
            fill="#000000"/>
      <circle cx="158" cy="206" r="28" fill="#FFFFFF"/>
      <circle cx="256" cy="144" r="34" fill="#FFFFFF"/>
      <circle cx="352" cy="206" r="28" fill="#FFFFFF"/>
      <circle cx="196" cy="126" r="16" fill="#FFFFFF"/>
      <circle cx="322" cy="122" r="15" fill="#FFFFFF"/>
      <circle cx="256" cy="236" r="22" fill="#FFFFFF"/>
    </g>"""
    fx = (
        '<line x1="164" y1="418" x2="164" y2="444" stroke="#000000" stroke-width="9"/>'
        '<line x1="348" y1="418" x2="348" y2="444" stroke="#000000" stroke-width="9"/>'
        + _sparkle(96, 108, 22) + _sparkle(418, 96, 24)
        if fb else ""
    )
    return ground + mush + fx


def _iman(fb: bool) -> str:
    rot = 14 if fb else 18
    body = f"""
    <g transform="rotate({rot} 256 266)">
      <!-- Brazo izquierdo + derecho en herradura gruesa -->
      <path d="M 122 104 L 122 288 C 122 392 390 392 390 288 L 390 104 L 308 104 L 308 276
               C 308 326 204 326 204 276 L 204 104 Z"
            fill="#000000"/>
      <!-- Franja blanca de brillo en arco -->
      <path d="M 152 214 L 152 284 C 152 356 360 356 360 284 L 360 214"
            fill="none" stroke="#FFFFFF" stroke-width="18"/>
      <!-- Puntas metalicas blancas con borde negro -->
      <rect x="122" y="104" width="82" height="72" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <rect x="308" y="104" width="82" height="72" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <!-- Símbolos N / S contrastados -->
      <path d="M 144 156 L 144 122 L 182 156 L 182 122" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 366 126 Q 348 118 336 128 Q 332 138 352 140 Q 370 144 364 156 Q 348 164 332 154"
            fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""
    if fb:
        fx = (
            # Ondas magneticas potentes + tornillo y clip pegandose con chispas
            '<path d="M 146 82 Q 232 42 320 74" fill="none" stroke="#000000" stroke-width="11"/>'
            '<path d="M 176 116 Q 238 86 298 108" fill="none" stroke="#000000" stroke-width="9"/>'
            '<rect x="76" y="64" width="52" height="20" rx="6" transform="rotate(28 102 74)" fill="#000000"/>'
            '<circle cx="150" cy="96" r="14" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>'
            # Clip metalico atraido al polo derecho
            '<rect x="358" y="96" width="58" height="26" rx="13" transform="rotate(-32 387 109)" '
            'fill="none" stroke="#000000" stroke-width="10"/>'
            # Rayitos / chispas
            '<polygon points="244,44 224,90 250,90 236,136 276,78 248,78" fill="#000000"/>'
            + _sparkle(424, 178, 22) + _sparkle(84, 168, 20)
        )
    else:
        fx = (
            '<path d="M 152 84 Q 236 52 322 76" fill="none" stroke="#000000" stroke-width="9"/>'
            '<polygon points="246,48 228,88 250,88 240,122 272,78 250,78" fill="#000000"/>'
        )
    return body + fx


def build_group1() -> Dict[str, Callable[[bool], str]]:
    return {
        "arbol": _arbol,
        "arana": _arana,
        "banana": _banana,
        "caracol": _caracol,
        "dinosaurio": _dinosaurio,
        "delfin": _delfin,
        "estrella": _estrella,
        "flor": _flor,
        "frutilla": _frutilla,
        "hongo": _hongo,
        "iman": _iman,
    }
