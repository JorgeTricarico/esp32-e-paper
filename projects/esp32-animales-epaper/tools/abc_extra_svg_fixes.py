#!/usr/bin/env python3
"""Reemplazos de sprites ABC extra tras la auditoria de los jueces (ronda 2)."""

from __future__ import annotations

from typing import Dict


def build_fixes() -> Dict[str, str]:
    s: Dict[str, str] = {}
    sw = 14

    def legs(xs, y0, h, w=30, rx=14, sw_=13):
        return "".join(
            f'<rect x="{x}" y="{y0}" width="{w}" height="{h}" rx="{rx}" fill="#FFFFFF" stroke="#000000" stroke-width="{sw_}"/>'
            for x in xs
        )

    s["quirquincho"] = f"""
    <g>
      <path d="M 68 410 Q 256 400 444 410" fill="none" stroke="#000000" stroke-width="12"/>
      {legs((128, 178, 262, 312), 330, 70)}
      <path d="M 102 330 Q 62 356 64 384 Q 98 378 124 352" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <path d="M 96 346 C 96 200 220 156 318 206 C 350 224 358 292 344 350 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 150 190 Q 134 270 150 348" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 196 176 Q 182 270 198 348" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 244 176 Q 232 270 246 348" fill="none" stroke="#000000" stroke-width="11"/>
      <path d="M 292 190 Q 282 270 294 348" fill="none" stroke="#000000" stroke-width="11"/>
      <ellipse cx="348" cy="216" rx="18" ry="38" transform="rotate(-18 348 216)" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <ellipse cx="378" cy="222" rx="18" ry="38" transform="rotate(8 378 222)" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <path d="M 332 252 C 378 242 448 278 446 312 C 444 342 368 348 330 330 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="440" cy="306" r="10" fill="#000000"/>
      <circle cx="384" cy="284" r="10" fill="#000000"/>
      <circle cx="381" cy="281" r="3" fill="#FFFFFF"/>
      <path d="M 384 316 Q 406 328 424 316" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""

    s["wombat"] = f"""
    <g>
      <path d="M 76 412 Q 256 400 436 412" fill="none" stroke="#000000" stroke-width="12"/>
      {legs((130, 190, 300, 350), 340, 62, 38, 16)}
      <ellipse cx="234" cy="290" rx="134" ry="92" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="326" cy="186" rx="22" ry="30" transform="rotate(-18 326 186)" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="394" cy="194" rx="20" ry="28" transform="rotate(14 394 194)" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="362" cy="266" rx="78" ry="66" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="408" cy="272" rx="22" ry="15" fill="#000000"/>
      <circle cx="354" cy="242" r="11" fill="#000000"/>
      <circle cx="351" cy="238" r="3.5" fill="#FFFFFF"/>
      <path d="M 366 302 Q 390 314 408 298" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""

    s["yacare"] = f"""
    <g>
      <path d="M 64 410 Q 256 398 448 410" fill="none" stroke="#000000" stroke-width="12"/>
      {legs((150, 204, 296, 346), 326, 70, 30, 14)}
      <path d="M 148 320 Q 74 334 62 284 Q 98 292 148 286" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 134 328 C 134 256 266 238 338 266 L 444 274 C 458 296 446 336 396 340 L 164 340 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="332" cy="244" r="24" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <circle cx="336" cy="242" r="10" fill="#000000"/>
      <polygon points="184,262 200,226 218,258" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <polygon points="226,258 244,222 262,258" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <polygon points="270,260 288,228 304,262" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <path d="M 358 310 Q 402 322 440 304" fill="none" stroke="#000000" stroke-width="10"/>
      <polygon points="376,314 388,314 382,330" fill="#000000"/>
      <polygon points="410,312 422,310 416,328" fill="#000000"/>
    </g>"""

    bars = ""
    for i in range(5):
        top = 352 + i * 10
        bars += (
            f'<rect x="{104 + i * 62}" y="{top}" width="50" height="{424 - top}" rx="8" '
            f'fill="#FFFFFF" stroke="#000000" stroke-width="11"/>'
        )
    s["xilofonista"] = f"""
    <g>
      <path d="M 186 214 Q 256 200 326 214 L 336 340 L 176 340 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="256" cy="124" r="62" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 196 112 C 208 58 304 58 316 112 Q 256 90 196 112 Z" fill="#000000"/>
      <circle cx="234" cy="128" r="8.5" fill="#000000"/>
      <circle cx="278" cy="128" r="8.5" fill="#000000"/>
      <path d="M 234 156 Q 256 174 278 156" fill="none" stroke="#000000" stroke-width="10"/>
      <path d="M 196 232 Q 140 210 112 160" fill="none" stroke="#000000" stroke-width="26"/>
      <path d="M 196 232 Q 140 210 112 160" fill="none" stroke="#FFFFFF" stroke-width="12"/>
      <path d="M 316 232 Q 372 210 400 160" fill="none" stroke="#000000" stroke-width="26"/>
      <path d="M 316 232 Q 372 210 400 160" fill="none" stroke="#FFFFFF" stroke-width="12"/>
      <circle cx="110" cy="152" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <circle cx="402" cy="152" r="18" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <line x1="110" y1="152" x2="150" y2="340" stroke="#000000" stroke-width="10"/>
      <line x1="402" y1="152" x2="362" y2="340" stroke="#000000" stroke-width="10"/>
      <circle cx="150" cy="342" r="15" fill="#000000"/>
      <circle cx="362" cy="342" r="15" fill="#000000"/>
      {bars}
    </g>"""

    s["nu"] = f"""
    <g>
      <path d="M 88 438 Q 256 428 424 438" fill="none" stroke="#000000" stroke-width="12"/>
      {legs((140, 184, 282, 326), 326, 100, 28, 12, 12)}
      <path d="M 112 270 Q 68 296 82 350" fill="none" stroke="#000000" stroke-width="12"/>
      <ellipse cx="226" cy="290" rx="124" ry="70" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="318" cy="238" r="44" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <circle cx="334" cy="288" r="40" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <path d="M 364 168 C 330 104 296 142 326 176" fill="none" stroke="#000000" stroke-width="16"/>
      <path d="M 420 172 C 462 112 486 150 458 184" fill="none" stroke="#000000" stroke-width="16"/>
      <ellipse cx="396" cy="244" rx="48" ry="64" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 372 296 Q 396 352 420 296" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="380" cy="222" r="10" fill="#000000"/>
      <circle cx="377" cy="218" r="3" fill="#FFFFFF"/>
      <ellipse cx="400" cy="284" rx="12" ry="8" fill="#000000"/>
    </g>"""

    s["xolo"] = f"""
    <g>
      <path d="M 78 424 Q 256 414 434 424" fill="none" stroke="#000000" stroke-width="12"/>
      {legs((140, 184, 268, 312), 330, 94, 26, 12, 12)}
      <path d="M 122 290 Q 70 262 92 206" fill="none" stroke="#000000" stroke-width="14"/>
      <path d="M 296 258 L 316 176 L 384 196 L 352 280 Z" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="222" cy="298" rx="112" ry="54" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <polygon points="316,176 296,92 356,150" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <polygon points="372,172 410,92 414,190" fill="#FFFFFF" stroke="#000000" stroke-width="13"/>
      <ellipse cx="368" cy="204" rx="52" ry="44" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="426" cy="224" rx="34" ry="24" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <circle cx="452" cy="220" r="10" fill="#000000"/>
      <circle cx="372" cy="192" r="11" fill="#000000"/>
      <circle cx="369" cy="188" r="3.5" fill="#FFFFFF"/>
      <path d="M 410 242 Q 428 252 444 240" fill="none" stroke="#000000" stroke-width="9"/>
    </g>"""

    s["violin"] = f"""
    <g>
      <g transform="translate(-40 0)">
        <rect x="244" y="86" width="24" height="118" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
        <circle cx="256" cy="66" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
        <line x1="226" y1="104" x2="244" y2="104" stroke="#000000" stroke-width="9"/>
        <line x1="268" y1="124" x2="286" y2="124" stroke="#000000" stroke-width="9"/>
        <path d="M 224 190 C 172 194 170 252 202 272 C 166 298 164 392 256 392
                 C 348 392 346 298 310 272 C 342 252 340 194 288 190 Z"
              fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
        <path d="M 216 262 Q 208 292 220 312" fill="none" stroke="#000000" stroke-width="9"/>
        <path d="M 296 262 Q 304 292 292 312" fill="none" stroke="#000000" stroke-width="9"/>
        <line x1="246" y1="204" x2="246" y2="360" stroke="#000000" stroke-width="5"/>
        <line x1="266" y1="204" x2="266" y2="360" stroke="#000000" stroke-width="5"/>
        <line x1="234" y1="290" x2="278" y2="290" stroke="#000000" stroke-width="11"/>
        <rect x="244" y="336" width="24" height="46" rx="6" fill="#000000"/>
      </g>
      <!-- Arco aparte a la derecha -->
      <line x1="418" y1="84" x2="418" y2="418" stroke="#000000" stroke-width="11"/>
      <line x1="446" y1="104" x2="446" y2="400" stroke="#000000" stroke-width="5"/>
      <path d="M 418 84 L 446 104" stroke="#000000" stroke-width="9" fill="none"/>
      <rect x="402" y="388" width="52" height="34" rx="8" fill="#000000"/>
    </g>"""

    s["jabon"] = f"""
    <g>
      <ellipse cx="246" cy="318" rx="146" ry="86" transform="rotate(-14 246 318)"
               fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <ellipse cx="242" cy="308" rx="94" ry="44" transform="rotate(-14 242 308)"
               fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="120" cy="374" r="26" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="170" cy="404" r="20" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="372" cy="388" r="24" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
      <circle cx="136" cy="176" r="36" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <path d="M 120 162 Q 126 152 138 152" fill="none" stroke="#000000" stroke-width="8"/>
      <circle cx="230" cy="128" r="46" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <path d="M 210 110 Q 220 98 234 98" fill="none" stroke="#000000" stroke-width="8"/>
      <circle cx="336" cy="154" r="30" fill="#FFFFFF" stroke="#000000" stroke-width="12"/>
      <circle cx="386" cy="212" r="22" fill="#FFFFFF" stroke="#000000" stroke-width="11"/>
    </g>"""

    s["zapato"] = f"""
    <g>
      <path d="M 106 164 L 224 164 L 258 244 Q 320 262 394 274 C 432 282 436 342 398 352
               L 106 352 Q 88 260 106 164 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <rect x="94" y="346" width="332" height="36" rx="16" fill="#FFFFFF" stroke="#000000" stroke-width="{sw}"/>
      <path d="M 346 270 Q 340 326 374 346" fill="none" stroke="#000000" stroke-width="11"/>
      <line x1="150" y1="204" x2="206" y2="204" stroke="#000000" stroke-width="12"/>
      <line x1="150" y1="240" x2="224" y2="240" stroke="#000000" stroke-width="12"/>
      <line x1="150" y1="276" x2="250" y2="276" stroke="#000000" stroke-width="12"/>
    </g>"""

    return s
