#!/usr/bin/env python3
"""
Arte ilustrado 1-bit B/N (512x512 -> 128x128) para ABC Extra — Grupo 4 (10 sprites):
velero, violin, wombat, wok, xilofonista, xolo, yate, yacare, zapato, zanahoria.
"""

from __future__ import annotations

from typing import Callable, Dict

from abc_extra_art_g1 import _note, _sparkle


def _velero(fb: bool) -> str:
    tilt = 8 if fb else 0
    dx = 14 if fb else 0
    waves = (
        '<path d="M 32 386 Q 92 346 152 386 T 272 386 T 392 386 T 482 386 L 482 456 L 32 456 Z" fill="#000000"/>'
        '<path d="M 52 410 Q 124 378 196 410 T 340 410 T 462 410" fill="none" stroke="#FFFFFF" stroke-width="11"/>'
    )
    boat = f"""
    <g transform="translate({dx},0) rotate({tilt} 256 340)">
      <line x1="252" y1="62" x2="252" y2="306" stroke="#000000" stroke-width="16"/>
      <polygon points="252,66 {176 if fb else 196},88 252,110" fill="#000000"/>
      <!-- Velas blancas limpias con contorno negro estilo Slot 0 B-BARCO -->
      <path d="M 264 98 C 368 156 416 232 418 292 L 264 292 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <line x1="264" y1="196" x2="380" y2="196" stroke="#000000" stroke-width="12"/>
      <path d="M 238 120 L 112 292 L 238 292 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
      <line x1="162" y1="226" x2="238" y2="226" stroke="#000000" stroke-width="10"/>
      <!-- Casco blanco separado del agua oscura por linea gruesa -->
      <path d="M 78 304 L 436 304 L 392 372 L 118 372 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <line x1="98" y1="336" x2="416" y2="336" stroke="#000000" stroke-width="10"/>
      <circle cx="192" cy="354" r="9" fill="#000000"/>
      <circle cx="256" cy="354" r="9" fill="#000000"/>
      <circle cx="320" cy="354" r="9" fill="#000000"/>
    </g>"""
    fx = (
        '<path d="M 48 156 Q 94 142 126 164 M 40 200 Q 82 188 112 206" fill="none" stroke="#000000" stroke-width="11"/>'
        '<path d="M 382 88 Q 404 62 426 84 Q 446 60 468 84" fill="none" stroke="#000000" stroke-width="11"/>'
        '<circle cx="436" cy="316" r="11" fill="#000000"/>'
        if fb else ""
    )
    return boat + waves + fx


def _violin(fb: bool) -> str:
    bow_dy = 18 if fb else 0
    v_rot = -2 if fb else -14
    v_dx = -16 if fb else -32
    return (
        f'<g transform="translate({v_dx},0) rotate({v_rot} 236 276)">'
        # Mastil negro + clavijero
        '<rect x="218" y="42" width="36" height="162" rx="8" fill="#000000"/>'
        '<circle cx="236" cy="52" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        '<circle cx="204" cy="74" r="9" fill="#000000"/><circle cx="268" cy="74" r="9" fill="#000000"/>'
        '<circle cx="204" cy="100" r="9" fill="#000000"/><circle cx="268" cy="100" r="9" fill="#000000"/>'
        # Caja armonica clasica con volumen
        '<path d="M 236 184 C 154 184 142 252 178 286 C 194 300 184 316 158 332 '
        'C 118 360 128 456 236 456 C 344 456 354 360 314 332 '
        'C 288 316 278 300 294 286 C 330 252 318 184 236 184 Z" '
        'fill="#000000"/>'
        '<path d="M 236 204 C 174 204 166 256 196 284 C 210 298 198 318 176 334 '
        'C 144 358 152 436 236 436 C 320 436 328 358 296 334 '
        'C 274 318 262 298 276 284 C 306 256 298 204 236 204 Z" fill="#FFFFFF"/>'
        # Efes (f-holes) y cordal negro
        '<path d="M 184 328 C 172 356 196 376 184 402" fill="none" stroke="#000000" stroke-width="10"/>'
        '<path d="M 288 328 C 300 356 276 376 288 402" fill="none" stroke="#000000" stroke-width="10"/>'
        '<polygon points="214,442 258,442 248,376 224,376" fill="#000000"/>'
        '<rect x="216" y="346" width="40" height="10" fill="#000000"/>'
        # Cuerdas
        '<line x1="226" y1="112" x2="226" y2="376" stroke="#000000" stroke-width="4"/>'
        '<line x1="236" y1="112" x2="236" y2="376" stroke="#000000" stroke-width="4"/>'
        '<line x1="246" y1="112" x2="246" y2="376" stroke="#000000" stroke-width="4"/>'
        '</g>'
        + (
            # Arco barrido cruzando las cuerdas + vibraciones + 3 notas musicales grandes!
            f'<g transform="translate(0,{bow_dy}) rotate(-18 256 296)">'
            '<line x1="48" y1="296" x2="466" y2="296" stroke="#000000" stroke-width="18"/>'
            '<line x1="66" y1="316" x2="448" y2="316" stroke="#000000" stroke-width="8"/>'
            '</g>'
            '<path d="M 96 272 Q 112 244 134 268 M 368 206 Q 386 178 408 202" fill="none" stroke="#000000" stroke-width="10"/>'
            + _note(392, 108, 1.55) + _note(444, 198, 1.35) + _note(96, 178, 1.25)
            + _sparkle(116, 104, 24)
            if fb else
            '<g transform="translate(418,266)">'
            '<line x1="0" y1="-178" x2="0" y2="176" stroke="#000000" stroke-width="14"/>'
            '<line x1="-14" y1="-156" x2="-14" y2="156" stroke="#000000" stroke-width="6"/>'
            '</g>'
        )
    )


def _wombat(fb: bool) -> str:
    ground = '<path d="M 48 424 Q 256 404 464 424 Q 464 446 256 446 Q 48 446 48 424 Z" fill="#000000"/>'
    leaf = (
        '<g transform="translate(424,296)">'
        '<path d="M 0 0 C 26 -38 66 -28 56 12 C 30 30 6 20 0 0 Z" fill="#000000"/>'
        '<path d="M 10 -4 Q 32 -12 46 2" fill="none" stroke="#FFFFFF" stroke-width="6"/>'
        '</g>'
        + _sparkle(368, 128, 22)
        if fb else ""
    )
    return (
        ground
        + f"""
        <g transform="translate(0,{-14 if fb else 0})">
          <!-- Cuerpo rechoncho peludo con sombra dorsal -->
          <ellipse cx="222" cy="294" rx="142" ry="100" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
          <path d="M 106 244 C 154 196 256 190 318 226 C 244 226 168 242 106 286 Z" fill="#000000"/>
          <!-- Pelitos -->
          <path d="M 148 316 L 166 322 M 192 332 L 210 338 M 242 322 L 260 326 M 132 288 L 148 292"
                stroke="#000000" stroke-width="9"/>
          <!-- Patas cortas robustas -->
          <rect x="122" y="362" width="48" height="58" rx="16" fill="#000000"/>
          <rect x="248" y="362" width="48" height="58" rx="16" fill="#000000"/>
          <!-- Orejas redondas -->
          <circle cx="308" cy="186" r="28" fill="#000000"/>
          <circle cx="386" cy="186" r="28" fill="#000000"/>
          <!-- Cabeza grande y adorable -->
          <ellipse cx="352" cy="262" rx="88" ry="74" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
          <circle cx="328" cy="242" r="12" fill="#000000"/><circle cx="324" cy="237" r="4.5" fill="#FFFFFF"/>
          <circle cx="384" cy="242" r="12" fill="#000000"/><circle cx="380" cy="237" r="4.5" fill="#FFFFFF"/>
          <!-- Nariz gigante negra clasica del wombat -->
          <ellipse cx="364" cy="284" rx="28" ry="20" fill="#000000"/>
          <ellipse cx="356" cy="278" rx="8" ry="4" fill="#FFFFFF"/>
          {('<path d="M 346 310 Q 368 332 390 310 Z" fill="#000000"/>'
            if fb else '<path d="M 348 310 Q 366 322 384 310" fill="none" stroke="#000000" stroke-width="8"/>')}
        </g>"""
        + leaf
    )


def _wok(fb: bool) -> str:
    tilt = -10 if fb else 0
    lift = -22 if fb else 0
    return f"""
    <g>
      <ellipse cx="222" cy="430" rx="146" ry="18" fill="#000000"/>
      <!-- Llamita debajo del wok en Frame B -->
      {('<path d="M 164 422 Q 178 386 196 422 Q 222 372 248 422 Q 272 384 290 422 Z" fill="#000000"/>'
        if fb else '')}
      <g transform="translate(0,{lift}) rotate({tilt} 222 316)">
        <!-- Mango largo -->
        <path d="M 366 286 L 468 232 L 478 262 L 372 316 Z" fill="#000000"/>
        <circle cx="458" cy="252" r="6" fill="#FFFFFF"/>
        <!-- Cuenco del wok negro solido brillante -->
        <path d="M 68 278 L 380 278 C 372 374 304 408 224 408 C 144 408 76 374 68 278 Z" fill="#000000"/>
        <path d="M 116 322 Q 162 378 232 384" fill="none" stroke="#FFFFFF" stroke-width="14"/>
        <ellipse cx="224" cy="278" rx="156" ry="24" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
        <!-- Comida saltando dentro/arriba -->
        <circle cx="164" cy="{186 if fb else 262}" r="22" fill="#000000"/>
        <circle cx="232" cy="{128 if fb else 252}" r="26" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
        <circle cx="302" cy="{174 if fb else 264}" r="20" fill="#000000"/>
        <rect x="192" y="{196 if fb else 250}" width="32" height="18" rx="8" transform="rotate(-24 208 205)" fill="#000000"/>
        <rect x="266" y="{120 if fb else 246}" width="34" height="18" rx="8" transform="rotate(32 283 129)" fill="#000000"/>
      </g>
      <!-- Vapor -->
      <path d="M 148 164 Q 126 126 150 86 M 248 106 Q 272 72 246 42 M 332 146 Q 354 112 332 76"
            fill="none" stroke="#000000" stroke-width="10"/>
      {(_sparkle(96, 114, 22) + _sparkle(386, 106, 20) if fb else '')}
    </g>"""


def _xilofonista(fb: bool) -> str:
    arm_l = "M 206 226 L 96 102" if fb else "M 206 226 L 148 310"
    arm_r = "M 306 226 L 416 104" if fb else "M 306 226 L 364 310"
    mal_l = (96, 102) if fb else (148, 310)
    mal_r = (416, 104) if fb else (364, 310)
    jump_y = -24 if fb else 0
    # Teclas BLANCAS escalonadas con contorno negro bien separadas (estilo Slot 0 X-XILOFON)
    bars = ""
    for i in range(5):
        bh = 114 - i * 13
        bx = 104 + i * 64
        by = 344 + (114 - bh) // 2
        bars += f'<rect x="{bx}" y="{by}" width="46" height="{bh}" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>'
        bars += f'<circle cx="{bx+23}" cy="{by+20}" r="5" fill="#000000"/>'
    notes = (
        _note(64, 134, 1.55) + _note(444, 118, 1.55) + _note(162, 62, 1.25)
        + _sparkle(344, 58, 26) + _sparkle(256, 48, 22)
        if fb else ""
    )
    return f"""
    <g>
      {notes}
      <g transform="translate(0,{jump_y})">
        <circle cx="256" cy="144" r="56" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
        <path d="M 198 142 C 196 76 316 76 314 142 C 294 110 220 110 198 142 Z" fill="#000000"/>
        <circle cx="236" cy="148" r="9" fill="#000000"/>
        <circle cx="276" cy="148" r="9" fill="#000000"/>
        {('<path d="M 232 170 Q 256 196 280 170 Z" fill="#000000"/>'
          if fb else '<path d="M 234 172 Q 256 188 278 172" fill="none" stroke="#000000" stroke-width="9"/>')}
        <path d="M 198 326 L 208 206 L 304 206 L 314 326 Z" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
        <rect x="206" y="238" width="100" height="20" fill="#000000"/>
        <rect x="202" y="282" width="108" height="20" fill="#000000"/>
        <path d="{arm_l}" stroke="#000000" stroke-width="15"/>
        <path d="{arm_r}" stroke="#000000" stroke-width="15"/>
        <circle cx="{mal_l[0]}" cy="{mal_l[1]}" r="20" fill="#000000"/>
        <circle cx="{mal_r[0]}" cy="{mal_r[1]}" r="20" fill="#000000"/>
      </g>
      {bars}
    </g>"""


def _xolo(fb: bool) -> str:
    ground = '<path d="M 52 440 Q 256 420 460 440 Q 460 460 256 460 Q 52 460 52 440 Z" fill="#000000"/>'
    tail_end = (64, 182) if fb else (72, 238)
    jaw = (
        '<path d="M 380 194 L 456 172 L 444 208 Z" fill="#000000"/>'
        '<path d="M 380 208 L 448 232 L 424 244 Z" fill="#000000"/>'
        '<path d="M 464 162 L 486 150 M 468 198 L 494 202" stroke="#000000" stroke-width="10"/>'
        if fb else
        '<path d="M 374 190 L 448 208 C 454 226 434 240 400 234 L 368 220 Z" fill="#000000"/>'
    )
    # Patas redondeadas y animadas en trote en Frame B
    if fb:
        legs = (
            '<line x1="138" y1="316" x2="104" y2="416" stroke="#000000" stroke-width="26"/>'
            '<line x1="184" y1="316" x2="176" y2="424" stroke="#000000" stroke-width="24"/>'
            '<line x1="286" y1="316" x2="316" y2="418" stroke="#000000" stroke-width="24"/>'
            '<line x1="328" y1="306" x2="376" y2="394" stroke="#000000" stroke-width="26"/>'
        )
    else:
        legs = (
            '<line x1="138" y1="316" x2="138" y2="430" stroke="#000000" stroke-width="26"/>'
            '<line x1="182" y1="316" x2="182" y2="430" stroke="#000000" stroke-width="24"/>'
            '<line x1="284" y1="316" x2="284" y2="430" stroke="#000000" stroke-width="24"/>'
            '<line x1="326" y1="316" x2="326" y2="430" stroke="#000000" stroke-width="26"/>'
        )
    return (
        ground
        + f"""
        <g transform="translate(0,{-16 if fb else 0})">
          <path d="M 118 282 Q 72 252 {tail_end[0]} {tail_end[1]}" fill="none" stroke="#000000" stroke-width="18"/>
          {legs}
          <!-- Cuerpo amigable y redondeado con brillo y pecho blanco -->
          <path d="M 110 288 C 118 232 216 218 308 234 L 324 166 L 366 176 L 346 286
                   C 338 336 276 340 224 334 C 166 328 106 334 110 288 Z"
                fill="#000000"/>
          <path d="M 152 264 Q 222 246 292 256" fill="none" stroke="#FFFFFF" stroke-width="12"/>
          <ellipse cx="332" cy="272" rx="18" ry="30" fill="#FFFFFF"/>
          <!-- Collar con medallita -->
          <rect x="306" y="216" width="54" height="16" rx="8" fill="#FFFFFF"/>
          <circle cx="352" cy="242" r="12" fill="#FFFFFF" stroke="#000000" stroke-width="6"/>
          <!-- Orejas redondeadas simpaticas (menos cuernos) -->
          <path d="M 316 178 C 296 118 304 82 326 92 C 344 100 350 138 348 164 Z" fill="#000000"/>
          <path d="M 322 158 C 312 126 318 106 328 112 C 336 118 338 140 338 156 Z" fill="#FFFFFF"/>
          <path d="M 346 168 C 354 110 374 78 392 92 C 406 104 398 142 384 170 Z" fill="#000000"/>
          <path d="M 358 154 C 364 126 374 106 382 114 C 388 122 384 142 374 158 Z" fill="#FFFFFF"/>
          <circle cx="352" cy="190" r="38" fill="#000000"/>
          <circle cx="362" cy="182" r="13" fill="#FFFFFF"/>
          <circle cx="365" cy="182" r="6" fill="#000000"/>
          {jaw}
        </g>"""
        + (_sparkle(48, 152, 20) if fb else "")
    )


def _yate(fb: bool) -> str:
    lift = -14 if fb else 0
    waves = (
        '<path d="M 32 374 Q 92 332 152 374 T 272 374 T 392 374 T 482 374 L 482 456 L 32 456 Z" fill="#000000"/>'
        '<path d="M 52 400 Q 124 366 196 400 T 340 400 T 462 400" fill="none" stroke="#FFFFFF" stroke-width="11"/>'
        '<path d="M 86 432 Q 176 408 266 432 T 446 432" fill="none" stroke="#FFFFFF" stroke-width="8"/>'
    )
    yacht = f"""
    <g transform="translate(0,{lift}) rotate({-4 if fb else 0} 256 320)">
      <!-- Bandera y antena -->
      <line x1="256" y1="74" x2="256" y2="162" stroke="#000000" stroke-width="12"/>
      <polygon points="256,78 {186 if fb else 206},98 256,118" fill="#000000"/>
      <!-- Cabina superior moderna -->
      <path d="M 164 214 L 194 152 L 322 152 L 348 214 Z" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <rect x="206" y="168" width="44" height="28" rx="6" fill="#000000"/>
      <rect x="264" y="168" width="44" height="28" rx="6" fill="#000000"/>
      <!-- Cubierta media -->
      <path d="M 118 282 L 154 214 L 366 214 L 404 282 Z" fill="#000000"/>
      <rect x="176" y="232" width="38" height="28" rx="6" fill="#FFFFFF"/>
      <rect x="234" y="232" width="44" height="28" rx="6" fill="#FFFFFF"/>
      <rect x="298" y="232" width="38" height="28" rx="6" fill="#FFFFFF"/>
      <!-- Casco deportivo elegante -->
      <path d="M 60 282 L 456 282 L 406 382 L 88 382 Z" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
      <path d="M 78 334 L 428 334 L 414 362 L 88 362 Z" fill="#000000"/>
      <circle cx="156" cy="308" r="11" fill="#000000"/>
      <circle cx="212" cy="308" r="11" fill="#000000"/>
      <circle cx="268" cy="308" r="11" fill="#000000"/>
      <circle cx="324" cy="308" r="11" fill="#000000"/>
    </g>"""
    fx = (
        '<circle cx="446" cy="322" r="16" fill="#000000"/>'
        '<circle cx="468" cy="288" r="11" fill="#000000"/>'
        '<path d="M 68 124 Q 102 108 134 128" fill="none" stroke="#000000" stroke-width="10"/>'
        + _sparkle(398, 128, 22)
        if fb else ""
    )
    return yacht + waves + fx


def _yacare(fb: bool) -> str:
    # Yacare tierno y robusto (+35% altura), panza y ojo grandes blancos con borde negro
    water = (
        '<path d="M 32 372 Q 112 332 192 372 T 352 372 T 482 372 L 482 456 L 32 456 Z" fill="#000000"/>'
        if fb else
        '<path d="M 32 396 Q 112 368 192 396 T 352 396 T 482 396 L 482 456 L 32 456 Z" fill="#000000"/>'
    ) + (
        '<path d="M 60 422 Q 152 400 244 422 T 438 422" fill="none" stroke="#FFFFFF" stroke-width="10"/>'
    )
    jaw = (
        '<path d="M 326 226 L 478 134 C 496 150 484 190 448 210 L 336 268 Z" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<polygon points="356,214 372,238 388,200" fill="#000000"/>'
        '<polygon points="402,190 418,214 434,176" fill="#000000"/>'
        '<path d="M 332 288 L 474 334 C 476 364 450 378 418 368 L 328 334 Z" fill="#000000"/>'
        '<polygon points="366,298 382,276 394,304" fill="#FFFFFF"/>'
        '<polygon points="410,312 426,288 438,318" fill="#FFFFFF"/>'
        if fb else
        '<path d="M 328 234 L 468 258 C 482 286 462 326 426 328 L 326 328 Z" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>'
        '<path d="M 336 290 L 462 290" stroke="#000000" stroke-width="11"/>'
        '<polygon points="360,290 374,312 388,290" fill="#000000"/>'
        '<polygon points="406,290 420,312 434,290" fill="#000000"/>'
    )
    return (
        water
        + f"""
        <g transform="translate(0,{-18 if fb else 0})">
          <!-- Escamas dorsales en sierra -->
          <polygon points="88,242 114,196 140,242" fill="#000000"/>
          <polygon points="146,226 176,174 206,226" fill="#000000"/>
          <polygon points="212,222 244,168 274,222" fill="#000000"/>
          <!-- Cola levantada en Frame B -->
          <path d="M 42 {228 if fb else 306} C 98 206 204 214 332 232 L 332 342 L 106 342 C 62 342 32 296 42 {228 if fb else 306} Z"
                fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
          <!-- Lomo sombreado y panza blanca segmentada -->
          <path d="M 78 272 C 122 234 214 226 316 242 L 316 286 Q 198 276 78 298 Z" fill="#000000"/>
          <line x1="158" y1="306" x2="158" y2="340" stroke="#000000" stroke-width="9"/>
          <line x1="214" y1="306" x2="214" y2="340" stroke="#000000" stroke-width="9"/>
          <line x1="270" y1="306" x2="270" y2="340" stroke="#000000" stroke-width="9"/>
          <!-- Ojo salton grande bien legible -->
          <circle cx="316" cy="198" r="34" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
          <circle cx="324" cy="198" r="14" fill="#000000"/>
          <circle cx="320" cy="192" r="5" fill="#FFFFFF"/>
          {jaw}
          <!-- Patas cortas robustas con garras -->
          <rect x="148" y="328" width="44" height="68" rx="14" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
          <rect x="266" y="328" width="44" height="68" rx="14" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
        </g>"""
        + ('<circle cx="446" cy="96" r="18" fill="#000000"/><circle cx="62" cy="156" r="18" fill="#000000"/>'
           '<path d="M 46 318 Q 22 276 58 262 M 462 296 Q 492 260 456 244" fill="none" stroke="#000000" stroke-width="12"/>'
           + _sparkle(402, 92, 28) + _sparkle(136, 138, 22)
           if fb else "")
    )


def _zapato(fb: bool) -> str:
    rot = -20 if fb else 0
    lift = -34 if fb else 0
    ground = '<ellipse cx="256" cy="434" rx="170" ry="18" fill="#000000"/>'
    fx = (
        '<path d="M 64 388 L 122 388 M 44 342 L 106 342" stroke="#000000" stroke-width="12"/>'
        '<ellipse cx="146" cy="416" rx="28" ry="12" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>'
        + _sparkle(436, 176, 22)
        if fb else ""
    )
    return (
        ground + fx
        + f"""
        <g transform="translate(0,{lift}) rotate({rot} 256 320)">
          <!-- Zapatilla deportiva detallada -->
          <path d="M 102 184 L 222 184 C 248 258 316 286 408 292 C 446 294 456 364 416 376
                   L 106 376 C 84 376 76 352 84 294 Z"
                fill="#FFFFFF" stroke="#000000" stroke-width="16"/>
          <!-- Panel lateral oscuro + puntera -->
          <path d="M 104 290 C 176 266 244 282 292 350 L 104 350 Z" fill="#000000"/>
          <path d="M 358 294 L 414 296 C 442 308 446 348 418 358 L 358 358 Z" fill="#000000"/>
          <!-- Suela gruesa rayada -->
          <rect x="84" y="346" width="356" height="44" rx="18" fill="#FFFFFF" stroke="#000000" stroke-width="15"/>
          <path d="M 136 346 L 122 390 M 196 346 L 182 390 M 256 346 L 242 390 M 316 346 L 302 390 M 376 346 L 362 390"
                stroke="#000000" stroke-width="10"/>
          <!-- Estrellas/franja en panel lateral -->
          <path d="M 142 326 L 236 306" stroke="#FFFFFF" stroke-width="12"/>
          <!-- Cordones claros -->
          <line x1="226" y1="222" x2="274" y2="206" stroke="#000000" stroke-width="12"/>
          <line x1="254" y1="254" x2="306" y2="236" stroke="#000000" stroke-width="12"/>
          <line x1="286" y1="284" x2="338" y2="266" stroke="#000000" stroke-width="12"/>
        </g>"""
    )


def _zanahoria(fb: bool) -> str:
    rot = 16 if fb else 26
    lift = -22 if fb else 0
    return (
        '<ellipse cx="256" cy="442" rx="126" ry="16" fill="#000000"/>'
        f'<g transform="translate(0,{lift}) rotate({rot} 256 266)">'
        # Penacho frondoso de hojitas negras con nervadura blanca
        '<path d="M 244 134 C 216 62 246 32 268 48 C 276 74 266 106 258 134 Z" fill="#000000"/>'
        '<path d="M 232 138 C 166 96 160 56 196 58 C 218 76 232 106 242 134 Z" fill="#000000"/>'
        '<path d="M 264 138 C 316 88 352 80 342 114 C 316 128 286 136 264 138 Z" fill="#000000"/>'
        '<path d="M 254 128 L 254 66" stroke="#FFFFFF" stroke-width="6"/>'
        # Cuerpo gordo de zanahoria con sombra y surcos
        '<path d="M 192 152 C 204 114 308 114 320 152 C 334 218 292 368 256 436 '
        'C 220 368 178 218 192 152 Z" fill="#FFFFFF" stroke="#000000" stroke-width="16"/>'
        # Lado derecho sombreado en negro para contraste
        '<path d="M 284 140 C 316 154 316 206 300 264 C 284 322 268 378 256 422 '
        'C 278 366 308 262 292 186 Z" fill="#000000"/>'
        # Surcos clasicos horizontales
        '<path d="M 204 196 Q 238 206 268 194 M 212 252 Q 246 262 274 250 '
        'M 222 308 Q 250 318 272 308 M 234 362 Q 252 368 266 360" '
        'fill="none" stroke="#000000" stroke-width="11"/>'
        + (
            # Mordisco crocante + destellos en Frame B!
            '<circle cx="192" cy="242" r="38" fill="#FFFFFF"/>'
            '<circle cx="204" cy="204" r="22" fill="#FFFFFF"/>'
            '<circle cx="204" cy="280" r="22" fill="#FFFFFF"/>'
            if fb else ""
        )
        + '</g>'
        + (_sparkle(102, 186, 24) + _sparkle(414, 166, 24) + '<circle cx="118" cy="264" r="11" fill="#000000"/>'
           if fb else "")
    )


def build_group4() -> Dict[str, Callable[[bool], str]]:
    return {
        "velero": _velero,
        "violin": _violin,
        "wombat": _wombat,
        "wok": _wok,
        "xilofonista": _xilofonista,
        "xolo": _xolo,
        "yate": _yate,
        "yacare": _yacare,
        "zapato": _zapato,
        "zanahoria": _zanahoria,
    }
