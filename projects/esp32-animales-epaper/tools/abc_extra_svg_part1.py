#!/usr/bin/env python3
"""
Sprites vectoriales 1-bit B/N (512x512 -> 128x128) para ABC Extra Parte 1 (A..M):
18 sprites nuevos de estilo libro infantil con trazos bold uniformes (14-16 px).
"""

from __future__ import annotations

import math
from typing import Dict


def _star5_path(cx: float, cy: float, r_out: float, r_in: float) -> str:
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5.0
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + math.cos(ang)*r:.1f},{cy + math.sin(ang)*r:.1f}")
    return " ".join(pts)


def build_extra_part1() -> Dict[str, str]:
    sw = 15
    s: Dict[str, str] = {}

    # A1: ARBOL
    s["arbol"] = f"""
    <g>
      <path d="M 110 456 Q 256 436 402 456" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Tronco con raices -->
      <path d="M 222 280 L 214 420 Q 204 446 178 450 L 334 450 Q 308 446 298 420 L 290 280 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 256 320 L 222 290" fill="none" stroke="#000000" stroke-width="11"/>
      <ellipse cx="256" cy="378" rx="14" ry="20" fill="#000000"/>
      <!-- Copa frondosa nube 5 lobulos -->
      <path d="M 136 286 C 84 282 78 202 128 182 C 118 118 186 78 232 106 C 254 58 334 68 352 120
               C 418 124 434 200 390 236 C 420 278 368 320 318 302 C 282 320 226 318 196 300
               C 168 314 140 302 136 286 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Manzanas/frutitas en la copa -->
      <circle cx="176" cy="210" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="272" cy="148" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="342" cy="222" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="244" cy="242" r="16" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
    </g>"""

    # A2: ARANA (amigable colgando de un hilo, 8 patitas claras 4+4)
    legs_l = "".join(
        f'<path d="M 200 {272 + i*16} Q {118 - i*8} {218 + i*26} {92 + i*8} {310 + i*28}" '
        f'fill="none" stroke="#000000" stroke-width="13"/>'
        for i in range(4)
    )
    legs_r = "".join(
        f'<path d="M 312 {272 + i*16} Q {394 + i*8} {218 + i*26} {420 - i*8} {310 + i*28}" '
        f'fill="none" stroke="#000000" stroke-width="13"/>'
        for i in range(4)
    )
    s["arana"] = f"""
    <g>
      <line x1="256" y1="30" x2="256" y2="210" stroke="#000000" stroke-width="10"/>
      {legs_l}
      {legs_r}
      <circle cx="256" cy="238" r="52" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="256" cy="316" rx="68" ry="56" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Ojos grandes tiernos -->
      <circle cx="234" cy="306" r="15" fill="#000000"/>
      <circle cx="229" cy="301" r="5" fill="#FFFFFF"/>
      <circle cx="278" cy="306" r="15" fill="#000000"/>
      <circle cx="273" cy="301" r="5" fill="#FFFFFF"/>
      <path d="M 234 336 Q 256 356 278 336" fill="none" stroke="#000000" stroke-width="11"/>
    </g>"""

    # B2: BANANA (dos bananas juntas super claras)
    s["banana"] = f"""
    <g>
      <!-- Banana trasera -->
      <path d="M 152 108 C 228 96 364 176 392 316 C 398 346 376 370 350 358
               C 316 244 222 174 140 150 C 122 142 128 112 152 108 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Banana delantera curva -->
      <path d="M 130 144 C 154 274 246 364 388 386 C 414 390 428 362 406 340
               C 298 308 212 228 184 128 C 174 102 126 112 130 144 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Cabito superior comun -->
      <rect x="132" y="88" width="38" height="36" rx="10" transform="rotate(-18 151 106)"
            fill="#000000"/>
      <path d="M 192 228 Q 256 306 346 348" fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""

    # C1: CARACOL
    s["caracol"] = f"""
    <g>
      <path d="M 68 416 Q 256 402 444 416" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Cuerpo alargado con cabeza erguida -->
      <path d="M 88 394 C 82 362 148 348 258 352 C 330 354 360 318 368 258
               C 374 214 428 214 434 258 C 440 316 420 398 350 402 L 118 402 C 98 402 90 400 88 394 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Caparazon grande en espiral -->
      <circle cx="220" cy="276" r="106" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 220 276 m -56 0 a 56 56 0 1 1 112 0 a 36 36 0 1 1 -72 0 a 18 18 0 1 1 36 0"
            fill="none" stroke="#000000" stroke-width="13"/>
      <!-- Antenitas -->
      <line x1="392" y1="224" x2="378" y2="164" stroke="#000000" stroke-width="11"/>
      <line x1="418" y1="230" x2="442" y2="174" stroke="#000000" stroke-width="11"/>
      <circle cx="378" cy="156" r="14" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <circle cx="444" cy="166" r="14" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <!-- Ojo y sonrisa -->
      <circle cx="406" cy="264" r="11" fill="#000000"/>
      <circle cx="403" cy="260" r="3.5" fill="#FFFFFF"/>
      <path d="M 392 294 Q 412 310 426 292" fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""

    # D1: DINOSAURIO (cuello largo amigable + manchas + placas suaves)
    s["dinosaurio"] = f"""
    <g>
      <path d="M 70 442 Q 256 432 442 442" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Cuerpo + cola + cuello largo + cabeza -->
      <path d="M 96 366 C 120 356 144 334 156 286 C 176 232 246 220 302 252
               C 326 202 332 146 336 106 C 340 76 382 66 414 82
               C 442 96 442 136 408 144 C 388 148 378 146 370 144
               C 366 196 362 264 334 328 L 334 424 L 292 424 L 292 362
               Q 244 370 206 362 L 206 424 L 164 424 L 164 358 C 126 382 88 386 76 374 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Panzita y manchitas -->
      <circle cx="242" cy="290" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <circle cx="288" cy="312" r="13" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <!-- Placas dorsales -->
      <path d="M 192 248 Q 204 214 222 240 Q 244 206 262 238 Q 282 212 294 248"
            fill="none" stroke="#000000" stroke-width="12"/>
      <circle cx="386" cy="102" r="10" fill="#000000"/>
      <circle cx="383" cy="99" r="3" fill="#FFFFFF"/>
      <path d="M 382 126 Q 406 136 424 122" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""

    # D2: DELFIN (saltando en arco sobre olas)
    s["delfin"] = f"""
    <g>
      <!-- Cuerpo arqueado + pico + cola + aletas -->
      <path d="M 118 338 C 102 222 184 126 294 128 C 352 130 398 168 416 218
               L 452 234 Q 442 252 406 248 C 384 260 356 264 334 252
               C 264 214 198 242 182 326 L 218 362 L 154 366 L 116 406 L 106 364 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Aleta dorsal -->
      <path d="M 226 144 Q 204 82 260 98 Q 272 114 274 134" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Aleta pectoral -->
      <path d="M 294 244 Q 278 298 318 292 Q 332 272 328 248" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <circle cx="364" cy="186" r="11" fill="#000000"/>
      <circle cx="361" cy="182" r="3.5" fill="#FFFFFF"/>
      <!-- Olas abajo -->
      <path d="M 74 402 Q 134 374 194 402 Q 254 430 314 402 Q 374 374 438 402"
            fill="none" stroke="#000000" stroke-width="14"/>
      <path d="M 102 440 Q 178 418 256 440 Q 334 462 410 440"
            fill="none" stroke="#000000" stroke-width="11"/>
    </g>"""

    # E1: ESTRELLA (gran estrella feliz de cuento + 3 brillitos)
    s["estrella"] = f"""
    <g>
      <polygon points="{_star5_path(256, 266, 178, 82)}"
               fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="222" cy="246" r="13" fill="#000000"/>
      <circle cx="218" cy="241" r="4" fill="#FFFFFF"/>
      <circle cx="290" cy="246" r="13" fill="#000000"/>
      <circle cx="286" cy="241" r="4" fill="#FFFFFF"/>
      <path d="M 226 286 Q 256 314 286 286" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Destellos chiquitos -->
      <line x1="92" y1="120" x2="92" y2="160" stroke="#000000" stroke-width="11"/>
      <line x1="72" y1="140" x2="112" y2="140" stroke="#000000" stroke-width="11"/>
      <line x1="418" y1="110" x2="418" y2="146" stroke="#000000" stroke-width="11"/>
      <line x1="400" y1="128" x2="436" y2="128" stroke="#000000" stroke-width="11"/>
    </g>"""

    # F1: FLOR (margarita gigante de 6 petalos con hojas y macetita/pasto)
    petals = "".join(
        f'<ellipse cx="{256 + math.cos(i*math.pi/3)*84:.1f}" cy="{196 + math.sin(i*math.pi/3)*84:.1f}" '
        f'rx="48" ry="34" transform="rotate({i*60} {256 + math.cos(i*math.pi/3)*84:.1f} {196 + math.sin(i*math.pi/3)*84:.1f})" '
        f'fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>'
        for i in range(6)
    )
    s["flor"] = f"""
    <g>
      <path d="M 256 244 Q 246 346 256 444" fill="none" stroke="#000000" stroke-width="16"/>
      <path d="M 252 366 Q 170 318 156 368 Q 186 404 252 384 Z" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 258 344 Q 340 296 354 346 Q 324 382 258 362 Z" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 164 446 Q 256 432 348 446" fill="none" stroke="#000000" stroke-width="12"/>
      {petals}
      <circle cx="256" cy="196" r="50" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="238" cy="188" r="8" fill="#000000"/>
      <circle cx="274" cy="188" r="8" fill="#000000"/>
      <path d="M 238 210 Q 256 226 274 210" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""

    # F2: FRUTILLA (grande con hojitas de corona arriba y semillas nitidas)
    s["frutilla"] = f"""
    <g>
      <path d="M 134 196 C 120 144 192 124 256 126 C 320 124 392 144 378 196
               C 366 286 306 416 256 432 C 206 416 146 286 134 196 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Corona de hojas + cabito -->
      <path d="M 256 126 L 256 76" stroke="#000000" stroke-width="15"/>
      <path d="M 156 154 Q 204 110 256 142 Q 308 110 356 154 Q 310 176 280 156 L 256 184 L 232 156 Q 202 176 156 154 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Semillitas -->
      <circle cx="204" cy="226" r="9" fill="#000000"/>
      <circle cx="256" cy="218" r="9" fill="#000000"/>
      <circle cx="308" cy="226" r="9" fill="#000000"/>
      <circle cx="228" cy="282" r="9" fill="#000000"/>
      <circle cx="284" cy="282" r="9" fill="#000000"/>
      <circle cx="256" cy="342" r="9" fill="#000000"/>
    </g>"""

    # H2: HONGO (hongo de cuento con lunares y pastito)
    s["hongo"] = f"""
    <g>
      <path d="M 102 436 Q 256 418 410 436" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Tallo grueso -->
      <path d="M 206 254 L 194 426 Q 256 440 318 426 L 306 254 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Sombrero redondo grande -->
      <path d="M 94 258 C 86 130 168 78 256 78 C 344 78 426 130 418 258
               Q 338 278 256 270 Q 174 278 94 258 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Lunares nitidos -->
      <circle cx="176" cy="186" r="24" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="264" cy="144" r="28" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="348" cy="196" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="254" cy="222" r="16" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
    </g>"""

    # I1: IMAN (herradura clasica inclinada con rayitos magneticos)
    s["iman"] = f"""
    <g transform="rotate(-12 256 260)">
      <path d="M 148 118 L 148 272 A 108 116 0 0 0 364 272 L 364 118 L 298 118 L 298 272
               A 42 50 0 0 1 214 272 L 214 118 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="148" y1="184" x2="214" y2="184" stroke="#000000" stroke-width="14"/>
      <line x1="298" y1="184" x2="364" y2="184" stroke="#000000" stroke-width="14"/>
      <!-- Rayitos arriba de las puntas -->
      <polyline points="172,56 154,84 182,84 166,108" fill="none" stroke="#000000" stroke-width="10"/>
      <polyline points="342,56 324,84 352,84 336,108" fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""

    # I2: IGLU (domo de nieve con bloques + entrada arqueada)
    s["iglu"] = f"""
    <g>
      <path d="M 54 412 Q 256 394 458 412" fill="none" stroke="#000000" stroke-width="14"/>
      <!-- Domo principal -->
      <path d="M 88 402 A 168 176 0 0 1 424 402 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Lineas horizontales de bloques -->
      <path d="M 102 332 Q 256 344 410 332" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 134 268 Q 256 280 378 268" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 192 214 Q 256 224 320 214" fill="none" stroke="#000000" stroke-width="10"/>
      <!-- Uniones verticales -->
      <line x1="176" y1="270" x2="162" y2="334" stroke="#000000" stroke-width="10"/>
      <line x1="336" y1="270" x2="350" y2="334" stroke="#000000" stroke-width="10"/>
      <line x1="256" y1="218" x2="256" y2="274" stroke="#000000" stroke-width="10"/>
      <!-- Entrada arqueada saliente -->
      <path d="M 192 406 L 192 338 A 64 64 0 0 1 320 338 L 320 406 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 218 406 L 218 352 A 38 40 0 0 1 294 352 L 294 406 Z"
            fill="#000000"/>
    </g>"""

    # J1: JUGO (vaso con rodaja de fruta en borde y bombilla)
    s["jugo"] = f"""
    <g>
      <!-- Bombilla doblada -->
      <polyline points="282,256 292,102 364,76" fill="none" stroke="#000000" stroke-width="15"/>
      <!-- Rodaja de naranja -->
      <circle cx="338" cy="170" r="56" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <circle cx="338" cy="170" r="40" fill="#FFFFFF" stroke="#000000" stroke-width="9"/>
      <line x1="302" y1="170" x2="374" y2="170" stroke="#000000" stroke-width="7"/>
      <line x1="338" y1="134" x2="338" y2="206" stroke="#000000" stroke-width="7"/>
      <!-- Vaso alto -->
      <polygon points="154,174 342,174 316,426 180,426"
               fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Nivel ondulado del jugo + cubito -->
      <path d="M 164 260 Q 214 242 248 260 Q 286 276 332 256" fill="none" stroke="#000000" stroke-width="12"/>
      <rect x="200" y="290" width="44" height="44" rx="8" transform="rotate(14 222 312)"
            fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
    </g>"""

    # J2: JABON (pastilla ovalada limpia + burbujas flotando)
    s["jabon"] = f"""
    <g>
      <!-- Sombra base suave y pastilla inclinada -->
      <ellipse cx="246" cy="316" rx="146" ry="86" transform="rotate(-14 246 316)"
               fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="242" cy="306" rx="94" ry="44" transform="rotate(-14 242 306)"
               fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <!-- Burbujas redondas con brillo -->
      <circle cx="136" cy="176" r="36" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <path d="M 120 162 Q 126 152 138 152" fill="none" stroke="#000000" stroke-width="8"/>
      <circle cx="230" cy="128" r="46" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <path d="M 210 110 Q 220 98 234 98" fill="none" stroke="#000000" stroke-width="8"/>
      <circle cx="336" cy="154" r="30" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <circle cx="386" cy="212" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
    </g>"""

    # K1: KIWI (medio kiwi cortado + rodaja/kiwi entero)
    seeds = "".join(
        f'<circle cx="{268 + math.cos(i*math.pi/5)*58:.1f}" cy="{276 + math.sin(i*math.pi/5)*58:.1f}" r="8" fill="#000000"/>'
        for i in range(10)
    )
    s["kiwi"] = f"""
    <g>
      <!-- Kiwi entero atras izquierda -->
      <ellipse cx="164" cy="224" rx="96" ry="78" transform="rotate(-20 164 224)"
               fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Medio kiwi adelante derecha con centro radial -->
      <circle cx="268" cy="276" r="132" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="268" cy="276" r="106" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <ellipse cx="268" cy="276" rx="34" ry="28" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      {seeds}
    </g>"""

    # K2: KAYAK (kayak visto de costado con remo doble pala y olas)
    s["kayak"] = f"""
    <g>
      <!-- Nene chiquito sentado en el cockpit -->
      <circle cx="256" cy="204" r="38" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 226 244 Q 256 236 286 244 L 296 312 L 216 312 Z" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Remo diagonal doble pala -->
      <line x1="126" y1="364" x2="386" y2="162" stroke="#000000" stroke-width="13"/>
      <ellipse cx="114" cy="374" rx="34" ry="18" transform="rotate(-38 114 374)" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <ellipse cx="398" cy="152" rx="34" ry="18" transform="rotate(-38 398 152)" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <!-- Casco del kayak -->
      <path d="M 52 294 C 138 304 374 304 460 294 C 426 358 352 384 256 384 C 160 384 86 358 52 294 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Olas limpias -->
      <path d="M 74 410 Q 134 388 194 410 Q 256 432 318 410 Q 378 388 438 410"
            fill="none" stroke="#000000" stroke-width="13"/>
    </g>"""

    # L1: LUNA (creciente sonriente + 4 estrellas)
    s["luna"] = f"""
    <g>
      <path d="M 294 96 A 164 164 0 1 0 364 388 A 126 142 0 1 1 294 96 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 176 232 Q 194 214 212 232" fill="none" stroke="#000000" stroke-width="12"/>
      <path d="M 186 286 Q 214 306 236 284" fill="none" stroke="#000000" stroke-width="11"/>
      <!-- Estrellas 4 puntas limpias -->
      <path d="M 358 148 Q 368 172 392 182 Q 368 192 358 216 Q 348 192 324 182 Q 348 172 358 148 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M 396 254 Q 403 270 420 278 Q 403 286 396 302 Q 388 286 372 278 Q 388 270 396 254 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
    </g>"""

    # M1: MANZANA (manzana grande jugosa con hojita y brillo)
    s["manzana"] = f"""
    <g>
      <path d="M 256 154 C 248 118 264 92 284 78" fill="none" stroke="#000000" stroke-width="15"/>
      <path d="M 264 128 Q 324 72 362 114 Q 332 154 264 128 Z" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 256 164 C 202 132 112 162 112 260 C 112 358 184 432 234 424
               Q 256 418 278 424 C 328 432 400 358 400 260 C 400 162 310 132 256 164 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Brillo curvo -->
      <path d="M 164 218 Q 146 256 162 300" fill="none" stroke="#000000" stroke-width="12"/>
    </g>"""

    return s
