#!/usr/bin/env python3
"""
Sprites vectoriales 1-bit B/N (512x512 -> 128x128) para ABC Extra Parte 2 (N..Z):
24 sprites nuevos de estilo libro infantil con trazos bold uniformes (14-16 px).
"""

from __future__ import annotations

from typing import Dict


def build_extra_part2() -> Dict[str, str]:
    sw = 15
    s: Dict[str, str] = {}

    # N1: NARANJA (naranja entera + gajo/media naranja adelante)
    s["naranja"] = f"""
    <g>
      <path d="M 226 116 L 236 74" stroke="#000000" stroke-width="14"/>
      <path d="M 234 106 Q 294 64 334 98 Q 304 134 234 106 Z" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <circle cx="222" cy="248" r="134" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Poros suaves -->
      <circle cx="154" cy="196" r="6" fill="#000000"/>
      <circle cx="182" cy="170" r="6" fill="#000000"/>
      <circle cx="144" cy="236" r="6" fill="#000000"/>
      <!-- Media naranja adelante derecha -->
      <path d="M 218 334 A 110 110 0 0 0 438 334 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 238 342 A 90 88 0 0 0 418 342" fill="none" stroke="#000000" stroke-width="9"/>
      <line x1="328" y1="334" x2="278" y2="394" stroke="#000000" stroke-width="9"/>
      <line x1="328" y1="334" x2="328" y2="412" stroke="#000000" stroke-width="9"/>
      <line x1="328" y1="334" x2="378" y2="394" stroke="#000000" stroke-width="9"/>
    </g>"""

    # N2: NIDO (nidito con 3 huevitos sobre una rama)
    s["nido"] = f"""
    <g>
      <path d="M 64 384 Q 256 356 448 394" fill="none" stroke="#000000" stroke-width="18"/>
      <path d="M 382 378 Q 422 332 456 352 Q 430 388 382 378 Z" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <!-- Tres huevitos asomando -->
      <ellipse cx="192" cy="240" rx="40" ry="52" transform="rotate(-12 192 240)" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <ellipse cx="320" cy="240" rx="40" ry="52" transform="rotate(12 320 240)" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <ellipse cx="256" cy="224" rx="42" ry="56" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <!-- Cuenco del nido tejido -->
      <path d="M 104 268 Q 256 306 408 268 C 402 368 336 392 256 392 C 176 392 110 368 104 268 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 122 308 Q 256 344 390 308" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 146 348 Q 256 376 366 348" fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""

    # NY1: NOQUIS (plato con gnoquis estriados + tenedor)
    gnoqui_1 = """
      <g transform="translate(206, 250) rotate(-15)">
        <ellipse cx="0" cy="0" rx="44" ry="28" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
        <line x1="-18" y1="-22" x2="-18" y2="22" stroke="#000000" stroke-width="8"/>
        <line x1="0" y1="-24" x2="0" y2="24" stroke="#000000" stroke-width="8"/>
        <line x1="18" y1="-22" x2="18" y2="22" stroke="#000000" stroke-width="8"/>
      </g>"""
    gnoqui_2 = """
      <g transform="translate(306, 254) rotate(16)">
        <ellipse cx="0" cy="0" rx="44" ry="28" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
        <line x1="-18" y1="-22" x2="-18" y2="22" stroke="#000000" stroke-width="8"/>
        <line x1="0" y1="-24" x2="0" y2="24" stroke="#000000" stroke-width="8"/>
        <line x1="18" y1="-22" x2="18" y2="22" stroke="#000000" stroke-width="8"/>
      </g>"""
    gnoqui_3 = """
      <g transform="translate(256, 206)">
        <ellipse cx="0" cy="0" rx="44" ry="28" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
        <line x1="-18" y1="-22" x2="-18" y2="22" stroke="#000000" stroke-width="8"/>
        <line x1="0" y1="-24" x2="0" y2="24" stroke="#000000" stroke-width="8"/>
        <line x1="18" y1="-22" x2="18" y2="22" stroke="#000000" stroke-width="8"/>
      </g>"""
    s["noquis"] = f"""
    <g>
      <!-- Vapor suave arriba -->
      <path d="M 206 142 Q 190 112 206 86" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 256 134 Q 272 104 256 78" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 306 142 Q 290 112 306 86" fill="none" stroke="#000000" stroke-width="10"/>
      <!-- Plato redondo -->
      <ellipse cx="256" cy="296" rx="178" ry="86" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="256" cy="292" rx="134" ry="58" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      {gnoqui_3}
      {gnoqui_1}
      {gnoqui_2}
      <!-- Tenedor a la derecha -->
      <line x1="392" y1="216" x2="452" y2="112" stroke="#000000" stroke-width="13"/>
      <path d="M 366 226 L 392 180 M 382 236 L 408 190 M 398 244 L 424 198" fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""

    # NY2: NU (ñu de frente/tres cuartos con cuernos curvos caracteristicos y melena)
    s["nu"] = f"""
    <g>
      <path d="M 88 438 Q 256 426 424 438" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Cuerpo compacto con 4 patitas -->
      <path d="M 108 320 C 102 246 154 202 234 214 L 336 224 L 352 420 L 314 420 L 314 342
               L 198 342 L 198 420 L 160 420 L 160 332 C 132 344 114 336 108 320 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Cola -->
      <path d="M 112 266 Q 72 288 86 346" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Cuernos curvos del ñu -->
      <path d="M 272 152 C 216 98 184 148 216 174" fill="none" stroke="#000000" stroke-width="18"/>
      <path d="M 358 152 C 414 98 446 148 414 174" fill="none" stroke="#000000" stroke-width="18"/>
      <!-- Cabeza alargada amigable + barbita -->
      <path d="M 264 166 C 264 134 366 134 366 166 L 358 270 C 356 306 274 306 272 270 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 294 294 Q 315 336 336 294" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="292" cy="196" r="10" fill="#000000"/>
      <circle cx="338" cy="196" r="10" fill="#000000"/>
      <circle cx="300" cy="254" r="7" fill="#000000"/>
      <circle cx="330" cy="254" r="7" fill="#000000"/>
    </g>"""

    # O1: OSO (osito sentado tierno)
    s["oso"] = f"""
    <g>
      <circle cx="164" cy="126" r="38" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="164" cy="126" r="18" fill="#000000"/>
      <circle cx="348" cy="126" r="38" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="348" cy="126" r="18" fill="#000000"/>
      <!-- Cuerpo sentado + bracitos -->
      <ellipse cx="256" cy="322" rx="112" ry="102" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="256" cy="336" rx="68" ry="62" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <path d="M 152 278 Q 108 326 148 352 Q 174 352 184 316" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 360 278 Q 404 326 364 352 Q 338 352 328 316" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Patas abajo -->
      <ellipse cx="176" cy="404" rx="44" ry="34" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="336" cy="404" rx="44" ry="34" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Cabeza + hocico -->
      <circle cx="256" cy="186" r="96" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="256" cy="216" rx="44" ry="32" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <ellipse cx="256" cy="204" rx="18" ry="12" fill="#000000"/>
      <path d="M 234 230 Q 256 246 278 230" fill="none" stroke="#000000" stroke-width="9"/>
      <circle cx="216" cy="168" r="12" fill="#000000"/>
      <circle cx="212" cy="164" r="4" fill="#FFFFFF"/>
      <circle cx="296" cy="168" r="12" fill="#000000"/>
      <circle cx="292" cy="164" r="4" fill="#FFFFFF"/>
    </g>"""

    # O2: OJO (ojo grande con pestanas e iris brillante)
    s["ojo"] = f"""
    <g>
      <!-- Pestañas arriba -->
      <line x1="158" y1="184" x2="128" y2="128" stroke="#000000" stroke-width="13"/>
      <line x1="208" y1="158" x2="192" y2="98" stroke="#000000" stroke-width="13"/>
      <line x1="256" y1="150" x2="256" y2="86" stroke="#000000" stroke-width="13"/>
      <line x1="304" y1="158" x2="320" y2="98" stroke="#000000" stroke-width="13"/>
      <line x1="354" y1="184" x2="384" y2="128" stroke="#000000" stroke-width="13"/>
      <!-- Almendra del ojo -->
      <path d="M 74 264 Q 256 116 438 264 Q 256 412 74 264 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Iris y pupila -->
      <circle cx="256" cy="264" r="78" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <circle cx="256" cy="264" r="38" fill="#000000"/>
      <circle cx="238" cy="244" r="15" fill="#FFFFFF"/>
    </g>"""

    # P2: PELOTA (pelota clasica de futbol/playa con pentagono)
    s["pelota"] = f"""
    <g>
      <path d="M 136 434 Q 256 444 376 434" fill="none" stroke="#000000" stroke-width="12"/>
      <circle cx="256" cy="252" r="166" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <polygon points="256,192 314,234 292,302 220,302 198,234" fill="#000000"/>
      <line x1="256" y1="192" x2="256" y2="90" stroke="#000000" stroke-width="13"/>
      <line x1="314" y1="234" x2="410" y2="194" stroke="#000000" stroke-width="13"/>
      <line x1="292" y1="302" x2="354" y2="386" stroke="#000000" stroke-width="13"/>
      <line x1="220" y1="302" x2="158" y2="386" stroke="#000000" stroke-width="13"/>
      <line x1="198" y1="234" x2="102" y2="194" stroke="#000000" stroke-width="13"/>
      <polygon points="256,86 226,112 286,112" fill="#000000"/>
      <polygon points="418,194 388,168 394,226" fill="#000000"/>
      <polygon points="94,194 124,168 118,226" fill="#000000"/>
    </g>"""

    # Q1: QUIRQUINCHO (mulita/armadillo con bandas nitidas y orejitas)
    s["quirquincho"] = f"""
    <g>
      <path d="M 68 408 Q 256 398 444 408" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Cola -->
      <path d="M 102 330 Q 62 356 64 384 Q 98 378 124 352" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Patas -->
      <ellipse cx="164" cy="382" rx="26" ry="20" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="298" cy="382" rx="26" ry="20" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Caparazon curvo con 4 bandas limpias -->
      <path d="M 96 346 C 96 200 220 156 318 206 C 350 224 358 292 344 350 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 170 202 Q 154 276 172 348" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 216 190 Q 202 270 218 348" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 264 190 Q 252 270 266 348" fill="none" stroke="#000000" stroke-width="11"/>
      <!-- Cabeza con hocico largo + orejitas paradas -->
      <ellipse cx="348" cy="216" rx="18" ry="38" transform="rotate(-18 348 216)" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <ellipse cx="378" cy="222" rx="18" ry="38" transform="rotate(8 378 222)" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <path d="M 332 252 C 378 242 448 278 446 312 C 444 342 368 348 330 330 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="440" cy="306" r="10" fill="#000000"/>
      <circle cx="384" cy="284" r="10" fill="#000000"/>
      <circle cx="381" cy="281" r="3" fill="#FFFFFF"/>
      <path d="M 384 316 Q 406 328 424 316" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""

    # Q2: QUITASOL (sombrilla de playa a rayas abierta en la arena)
    s["quitasol"] = f"""
    <g>
      <path d="M 96 426 Q 256 396 416 426" fill="none" stroke="#000000" stroke-width="14"/>
      <line x1="256" y1="102" x2="256" y2="412" stroke="#000000" stroke-width="15"/>
      <path d="M 78 258 C 96 108 416 108 434 258 Q 374 230 316 258 Q 256 230 196 258 Q 138 230 78 258 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 256 122 Q 204 176 196 258" fill="none" stroke="#000000" stroke-width="12"/>
      <path d="M 256 122 Q 308 176 316 258" fill="none" stroke="#000000" stroke-width="12"/>
      <circle cx="256" cy="100" r="14" fill="#000000"/>
    </g>"""

    # R1: RATON (ratoncito de perfil bien reconocible con orejas redondas y cola)
    s["raton"] = f"""
    <g>
      <path d="M 88 386 Q 256 382 424 386" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 136 334 Q 58 314 78 250 Q 94 214 64 196" fill="none" stroke="#000000" stroke-width="14"/>
      <circle cx="276" cy="170" r="56" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="276" cy="170" r="28" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <circle cx="348" cy="166" r="46" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Cuerpo gordo + cara -->
      <ellipse cx="222" cy="300" rx="108" ry="76" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 294 252 C 338 228 424 258 430 300 C 432 342 326 352 292 330"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="428" cy="296" r="16" fill="#000000"/>
      <circle cx="352" cy="272" r="12" fill="#000000"/>
      <circle cx="349" cy="268" r="4" fill="#FFFFFF"/>
      <line x1="396" y1="292" x2="454" y2="274" stroke="#000000" stroke-width="9"/>
      <line x1="398" y1="308" x2="458" y2="312" stroke="#000000" stroke-width="9"/>
      <ellipse cx="182" cy="370" rx="30" ry="16" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="288" cy="370" rx="30" ry="16" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
    </g>"""

    # R2: REGALO (caja con cinta y mono grande)
    s["regalo"] = f"""
    <g>
      <!-- Lazos del moño arriba -->
      <path d="M 256 164 C 210 92 146 112 162 152 C 174 176 226 174 256 164 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 256 164 C 302 92 366 112 350 152 C 338 176 286 174 256 164 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <circle cx="256" cy="162" r="18" fill="#000000"/>
      <!-- Caja y tapa -->
      <rect x="116" y="218" width="280" height="202" rx="14" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="98" y="166" width="316" height="58" rx="12" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Cinta vertical y horizontal -->
      <rect x="232" y="166" width="48" height="254" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <rect x="116" y="294" width="280" height="44" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
    </g>"""

    # S2: SANDIA (tajada grande en medialuna con cascara doble y semillas)
    s["sandia"] = f"""
    <g>
      <path d="M 74 218 A 184 184 0 0 0 438 218 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 104 226 A 152 152 0 0 0 408 226" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Semillitas bien ordenadas -->
      <ellipse cx="182" cy="264" rx="8" ry="13" fill="#000000"/>
      <ellipse cx="256" cy="264" rx="8" ry="13" fill="#000000"/>
      <ellipse cx="330" cy="264" rx="8" ry="13" fill="#000000"/>
      <ellipse cx="218" cy="316" rx="8" ry="13" fill="#000000"/>
      <ellipse cx="294" cy="316" rx="8" ry="13" fill="#000000"/>
    </g>"""

    # U1: UNICORNIO (cabeza y cuello de unicornio simpatico con cuerno y crin)
    s["unicornio"] = f"""
    <g>
      <!-- Crin ondulada atras -->
      <path d="M 218 144 C 148 146 130 208 164 238 C 122 266 132 330 168 354
               C 138 386 164 426 202 426 L 238 426 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Oreja + Cuerno espiralado -->
      <polygon points="244,158 220,96 274,144" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <polygon points="312,158 372,56 344,174" fill="#FFFFFF" stroke="#000000" stroke-width="14"/>
      <line x1="322" y1="138" x2="352" y2="148" stroke="#000000" stroke-width="9"/>
      <line x1="336" y1="110" x2="358" y2="118" stroke="#000000" stroke-width="9"/>
      <!-- Cuello + cabeza + hocico -->
      <path d="M 196 426 L 214 202 C 216 144 300 136 336 168 L 414 234
               C 434 252 424 294 388 302 L 328 298 L 328 426 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="322" cy="212" r="12" fill="#000000"/>
      <circle cx="319" cy="208" r="4" fill="#FFFFFF"/>
      <path d="M 358 272 Q 382 288 400 272" fill="none" stroke="#000000" stroke-width="10"/>
    </g>"""

    # U2: URRACA (pajarito estilizado con cola larga en ramita)
    s["urraca"] = f"""
    <g>
      <path d="M 76 382 Q 256 364 436 392" fill="none" stroke="#000000" stroke-width="14"/>
      <!-- Cola larga en diagonal abajo-izq -->
      <polygon points="196,312 72,418 110,436 226,332" fill="#000000"/>
      <!-- Cuerpo blanco con espalda/ala negra caracteristica -->
      <ellipse cx="258" cy="278" rx="84" ry="64" transform="rotate(-18 258 278)"
               fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 188 266 C 214 226 276 232 302 274 C 276 308 214 316 188 266 Z" fill="#000000"/>
      <!-- Cabeza + pico largo -->
      <circle cx="332" cy="184" r="52" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <polygon points="378,176 446,192 378,208" fill="#000000"/>
      <circle cx="344" cy="174" r="10" fill="#000000"/>
      <circle cx="341" cy="171" r="3" fill="#FFFFFF"/>
      <line x1="252" y1="336" x2="244" y2="372" stroke="#000000" stroke-width="11"/>
      <line x1="286" y1="332" x2="288" y2="372" stroke="#000000" stroke-width="11"/>
    </g>"""

    # V1: VELERO (barco con dos velas triangulares y olas)
    s["velero"] = f"""
    <g>
      <line x1="252" y1="78" x2="252" y2="342" stroke="#000000" stroke-width="14"/>
      <polygon points="252,78 308,96 252,114" fill="#000000"/>
      <!-- Vela mayor derecha + foque izquierda -->
      <polygon points="262,126 392,312 262,312" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <polygon points="240,148 136,312 240,312" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Casco -->
      <polygon points="104,332 408,332 368,396 144,396" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Olas -->
      <path d="M 68 412 Q 130 388 194 412 Q 256 436 318 412 Q 382 388 444 412"
            fill="none" stroke="#000000" stroke-width="13"/>
    </g>"""

    # V2: VIOLIN (violin clasico inclinado + arco)
    s["violin"] = f"""
    <g>
      <!-- Arco cruzando atras -->
      <line x1="106" y1="142" x2="424" y2="366" stroke="#000000" stroke-width="11"/>
      <g transform="rotate(28 256 266)">
        <!-- Mastil y clavijero -->
        <rect x="242" y="64" width="28" height="128" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
        <circle cx="256" cy="58" r="18" fill="#000000"/>
        <!-- Caja en 8 -->
        <path d="M 224 186 C 172 190 170 250 202 270 C 166 296 164 388 256 388
                 C 348 388 346 296 310 270 C 342 250 340 190 288 186 Z"
              fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        <!-- Efes, puente y cordal -->
        <path d="M 218 256 Q 210 286 222 306" fill="none" stroke="#000000" stroke-width="9"/>
        <path d="M 294 256 Q 302 286 290 306" fill="none" stroke="#000000" stroke-width="9"/>
        <line x1="234" y1="286" x2="278" y2="286" stroke="#000000" stroke-width="10"/>
        <polygon points="244,328 268,328 262,384 250,384" fill="#000000"/>
      </g>
    </g>"""

    # W1: WOMBAT (wombat rechoncho de campo simpatico con nariz ancha)
    s["wombat"] = f"""
    <g>
      <path d="M 76 410 Q 256 398 436 410" fill="none" stroke="#000000" stroke-width="12"/>
      <ellipse cx="164" cy="382" rx="30" ry="22" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="292" cy="382" rx="30" ry="22" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="362" cy="378" rx="28" ry="20" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Cuerpo gordo -->
      <ellipse cx="234" cy="290" rx="134" ry="92" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Orejitas cortas -->
      <ellipse cx="326" cy="186" rx="22" ry="30" transform="rotate(-18 326 186)" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="394" cy="194" rx="20" ry="28" transform="rotate(14 394 194)" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Cabeza ancha -->
      <ellipse cx="362" cy="266" rx="78" ry="66" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="408" cy="272" rx="22" ry="15" fill="#000000"/>
      <circle cx="354" cy="242" r="11" fill="#000000"/>
      <circle cx="351" cy="238" r="3.5" fill="#FFFFFF"/>
      <path d="M 366 302 Q 390 314 408 298" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""

    # W2: WOK (sarten wok honda con mango largo + verduritas/vapor)
    s["wok"] = f"""
    <g>
      <!-- Vapor suave -->
      <path d="M 164 166 Q 150 132 164 102" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 224 148 Q 240 114 224 84" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 284 166 Q 270 132 284 102" fill="none" stroke="#000000" stroke-width="10"/>
      <!-- Ingredientes saltando -->
      <circle cx="176" cy="222" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <circle cx="244" cy="198" r="20" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <ellipse cx="294" cy="232" rx="24" ry="14" transform="rotate(-24 294 232)" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <!-- Mango largo derecha -->
      <path d="M 358 262 L 456 218 Q 470 228 456 244 L 352 286 Z" fill="#000000"/>
      <!-- Cuenco profundo del wok -->
      <path d="M 76 266 L 368 266 C 354 374 296 398 222 398 C 148 398 90 374 76 266 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="222" cy="266" rx="146" ry="26" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
    </g>"""

    # X1: XILOFONISTA (nene feliz tocando xilofon de barras)
    s["xilofonista"] = f"""
    <g>
      <!-- Torso y cabeza del niño atras -->
      <path d="M 184 222 Q 256 208 328 222 L 340 318 L 172 318 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="256" cy="138" r="64" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 192 128 C 204 72 308 72 320 128 Q 256 104 192 128 Z" fill="#000000"/>
      <circle cx="234" cy="138" r="8.5" fill="#000000"/>
      <circle cx="278" cy="138" r="8.5" fill="#000000"/>
      <path d="M 234 166 Q 256 184 278 166" fill="none" stroke="#000000" stroke-width="10"/>
      <!-- Brazos con baquetas -->
      <line x1="176" y1="244" x2="140" y2="306" stroke="#000000" stroke-width="13"/>
      <line x1="336" y1="244" x2="372" y2="306" stroke="#000000" stroke-width="13"/>
      <line x1="140" y1="306" x2="196" y2="328" stroke="#000000" stroke-width="9"/>
      <line x1="372" y1="306" x2="316" y2="328" stroke="#000000" stroke-width="9"/>
      <circle cx="198" cy="328" r="14" fill="#000000"/>
      <circle cx="314" cy="328" r="14" fill="#000000"/>
      <!-- Xilofon adelante con 5 barras -->
      <polygon points="94,328 418,328 434,424 78,424" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="114" y="346" width="38" height="62" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <rect x="174" y="348" width="36" height="58" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <rect x="234" y="352" width="34" height="52" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <rect x="292" y="356" width="32" height="46" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
      <rect x="348" y="360" width="30" height="40" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="10"/>
    </g>"""

    # X2: XOLO (perrito xoloitzcuintle simpatico sin pelo, orejas en V erguidas)
    s["xolo"] = f"""
    <g>
      <path d="M 78 424 Q 256 414 434 424" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Cola curva -->
      <path d="M 134 304 Q 78 260 98 206" fill="none" stroke="#000000" stroke-width="14"/>
      <!-- Cuerpo estilizado + patas largas -->
      <path d="M 130 296 C 148 256 276 254 314 274 L 336 412 L 302 412 L 294 342
               L 196 342 L 188 412 L 154 412 L 156 322 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Orejas grandes puntiagudas -->
      <polygon points="300,174 268,86 334,144" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <polygon points="354,162 390,82 384,174" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Cabeza con hocico largo -->
      <path d="M 294 186 C 304 140 374 142 390 184 L 444 208 Q 442 246 392 246 L 352 246 L 330 290 L 284 272 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Penachito clasico -->
      <path d="M 332 146 L 344 122 L 356 146" fill="none" stroke="#000000" stroke-width="10"/>
      <circle cx="442" cy="214" r="11" fill="#000000"/>
      <circle cx="358" cy="192" r="10" fill="#000000"/>
      <circle cx="355" cy="188" r="3" fill="#FFFFFF"/>
      <path d="M 380 228 Q 402 238 418 226" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""

    # Y1: YATE (lancha moderna con cabina y ventanitas redondas sobre olas)
    s["yate"] = f"""
    <g>
      <!-- Cabina y puente -->
      <polygon points="154,264 198,176 326,176 364,264" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="256" y1="176" x2="256" y2="128" stroke="#000000" stroke-width="12"/>
      <polygon points="256,128 302,142 256,156" fill="#000000"/>
      <circle cx="222" cy="222" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="294" cy="222" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <!-- Casco afilado -->
      <polygon points="74,264 446,264 402,356 106,356" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <line x1="94" y1="306" x2="424" y2="306" stroke="#000000" stroke-width="11"/>
      <!-- Olas -->
      <path d="M 64 388 Q 128 364 192 388 Q 256 412 320 388 Q 384 364 448 388"
            fill="none" stroke="#000000" stroke-width="14"/>
      <path d="M 96 424 Q 176 404 256 424 Q 336 444 416 424" fill="none" stroke="#000000" stroke-width="11"/>
    </g>"""

    # Y2: YACARE (cocodrilo/yacare sonriente con trompa larga y escamas dorsales)
    s["yacare"] = f"""
    <g>
      <path d="M 64 388 Q 256 376 448 388" fill="none" stroke="#000000" stroke-width="12"/>
      <!-- Cola con picos -->
      <path d="M 148 320 Q 74 334 62 284 Q 98 292 148 286" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Patitas -->
      <ellipse cx="182" cy="368" rx="28" ry="18" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="304" cy="368" rx="28" ry="18" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Cuerpo + lomo con placas -->
      <path d="M 134 328 C 134 256 266 238 338 266 L 444 274 C 458 296 446 336 396 340 L 164 340 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Ojo sobresaliente -->
      <circle cx="332" cy="244" r="24" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <circle cx="336" cy="242" r="10" fill="#000000"/>
      <!-- Placas dorsales -->
      <path d="M 184 260 L 204 236 L 224 256 L 244 234 L 264 256 L 284 236 L 302 258"
            fill="none" stroke="#000000" stroke-width="11"/>
      <!-- Sonrisa + dientitos -->
      <path d="M 358 310 Q 402 322 440 304" fill="none" stroke="#000000" stroke-width="10"/>
      <polygon points="376,314 388,314 382,330" fill="#000000"/>
      <polygon points="410,312 422,310 416,328" fill="#000000"/>
    </g>"""

    # Z1: ZAPATO (zapatilla simpatica con cordones y suela curva)
    s["zapato"] = f"""
    <g>
      <path d="M 106 164 L 224 164 L 258 244 Q 320 262 394 274 C 432 282 436 342 398 352
               L 106 352 Q 88 260 106 164 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Suela gruesa -->
      <rect x="94" y="346" width="332" height="36" rx="16" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Puntera curva + lengueta + cordones -->
      <path d="M 346 270 Q 340 326 374 346" fill="none" stroke="#000000" stroke-width="11"/>
      <line x1="234" y1="224" x2="278" y2="210" stroke="#000000" stroke-width="12"/>
      <line x1="248" y1="252" x2="294" y2="238" stroke="#000000" stroke-width="12"/>
      <line x1="264" y1="280" x2="310" y2="266" stroke="#000000" stroke-width="12"/>
    </g>"""

    # Z2: ZANAHORIA (inclinada grande con hojas frondosas y rayitas)
    s["zanahoria"] = f"""
    <g transform="rotate(32 256 266)">
      <!-- Hojas arriba -->
      <path d="M 244 146 Q 204 66 234 52 Q 258 76 256 146" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 256 146 Q 256 46 286 58 Q 288 94 266 146" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 268 146 Q 314 78 326 110 Q 302 134 272 152" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <!-- Cuerpo conico redondeado -->
      <path d="M 192 164 C 192 134 320 134 320 164 C 316 256 278 418 256 436 C 234 418 196 256 192 164 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <!-- Rayitas transversales limpias -->
      <path d="M 206 218 Q 238 228 264 218" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 246 278 Q 274 286 294 276" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 226 340 Q 252 348 274 338" fill="none" stroke="#000000" stroke-width="11"/>
    </g>"""

    return s
