"""Generador de sprites 1-bit (168x128) para el caballito rediseñado (Frame A y Frame B)."""

from pathlib import Path
from PIL import Image

from _svg_render import HEIGHT, WIDTH, render_svg_1bit, speech_bubble_svg

OUT_DIR = Path(__file__).resolve().parents[2] / "assets" / "custom_sprites"


def draw_speech_bubble(_draw=None) -> str:
    return speech_bubble_svg("¡HIII!", bx0=108, by0=4, bx1=164, by1=27)


def _horse_svg(frame_b: bool, with_bubble: bool) -> str:
    dy = -6 if frame_b else 0
    ground = '<path d="M 18 120 Q 84 115 150 120" fill="none" stroke="#000000" stroke-width="3.0"/>'

    # Cola ondeante negra gruesa
    tail = (
        f'<path d="M 118 {68+dy} C 142 {58+dy} 152 {40+dy} 144 {28+dy} C 136 {40+dy} 138 {52+dy} 122 {60+dy} Z" fill="#000000"/>'
        f'<path d="M 118 {68+dy} C 148 {68+dy} 156 {84+dy} 144 {102+dy} C 142 {84+dy} 130 {76+dy} 116 {78+dy} Z" fill="#000000"/>'
        if frame_b else
        '<path d="M 116 68 C 138 66 146 84 138 110 C 130 98 128 84 114 78 Z" fill="#000000"/>'
    )

    if frame_b:
        # Patas en galope alegre!
        legs = (
            '<path d="M 60 80 L 42 74 L 30 92" fill="none" stroke="#000000" stroke-width="11"/>'
            '<path d="M 60 80 L 42 74 L 30 92" fill="none" stroke="#FFFFFF" stroke-width="5"/>'
            '<circle cx="29" cy="94" r="5" fill="#000000"/>'
            '<path d="M 70 84 L 58 106" stroke="#000000" stroke-width="11"/>'
            '<path d="M 70 84 L 58 106" stroke="#FFFFFF" stroke-width="5"/>'
            '<circle cx="57" cy="108" r="5" fill="#000000"/>'
            '<path d="M 102 82 L 116 106" stroke="#000000" stroke-width="12"/>'
            '<path d="M 102 82 L 116 106" stroke="#FFFFFF" stroke-width="5.5"/>'
            '<circle cx="117" cy="108" r="5.2" fill="#000000"/>'
            '<path d="M 112 78 L 130 98" stroke="#000000" stroke-width="12"/>'
            '<path d="M 112 78 L 130 98" stroke="#FFFFFF" stroke-width="5.5"/>'
            '<circle cx="131" cy="100" r="5.2" fill="#000000"/>'
        )
    else:
        legs = (
            '<rect x="57" y="80" width="10" height="36" rx="4" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
            '<rect x="56" y="110" width="12" height="7" rx="3" fill="#000000"/>'
            '<rect x="70" y="80" width="10" height="36" rx="4" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
            '<rect x="69" y="110" width="12" height="7" rx="3" fill="#000000"/>'
            '<rect x="97" y="80" width="10" height="36" rx="4" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
            '<rect x="96" y="110" width="12" height="7" rx="3" fill="#000000"/>'
            '<rect x="110" y="78" width="10" height="38" rx="4" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
            '<rect x="109" y="110" width="12" height="7" rx="3" fill="#000000"/>'
        )

    head_rot = -12 if frame_b else 0
    mouth = (
        '<path d="M 19 49 L 33 52 L 30 62 L 21 59 Z" fill="#000000"/>'
        '<path d="M 22 57 Q 26 54 30 58" fill="#FFFFFF"/>'
        if frame_b else
        '<path d="M 23 52 Q 29 56 35 52" fill="none" stroke="#000000" stroke-width="2.4"/>'
    )

    body = f"""
    <g transform="translate(0,{dy})">
      {legs}
      <!-- Cuerpo curvo y dinamico de caballito de cuento -->
      <path d="M 52 72 C 50 56 76 54 110 56 C 126 57 128 78 114 84 C 94 92 64 90 52 72 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
      <!-- Montura/manta decorativa divertida -->
      <path d="M 74 56 C 84 68 96 68 106 56 L 106 68 C 96 76 84 76 74 68 Z" fill="#000000"/>
      <path d="M 79 62 Q 90 68 101 62" fill="none" stroke="#FFFFFF" stroke-width="2.0"/>
      <!-- Cuello arqueado + crin abundante -->
      <path d="M 68 58 C 72 36 68 22 54 20 C 66 28 66 42 58 58 Z" fill="#000000"/>
      <path d="M 58 64 C 52 46 48 34 48 26 L 68 28 C 76 42 80 56 76 68 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>
      <path d="M 64 26 Q 78 30 78 44 Q 84 50 74 60 Q 68 46 64 26 Z" fill="#000000"/>
      <!-- Cabeza expresiva -->
      <g transform="rotate({head_rot} 50 40)">
        <!-- Orejas -->
        <polygon points="50,24 54,10 61,24" fill="#FFFFFF" stroke="#000000" stroke-width="3.2"/>
        <polygon points="41,26 43,12 51,25" fill="#FFFFFF" stroke="#000000" stroke-width="3.2"/>
        <polygon points="43,22 45,15 48,22" fill="#000000"/>
        <!-- Flequillo -->
        <path d="M 48 23 C 38 22 34 30 42 32 C 36 34 42 40 49 34 Z" fill="#000000"/>
        <!-- Perfil de cabeza -->
        <path d="M 48 22 C 62 22 68 38 60 50 C 52 60 36 62 24 58 C 16 54 16 42 26 38 C 36 34 40 22 48 22 Z"
              fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
        <!-- Ojo grande tierno -->
        <ellipse cx="48" cy="39" rx="4.4" ry="5.0" fill="#000000"/>
        <circle cx="46.8" cy="37.2" r="1.6" fill="#FFFFFF"/>
        <!-- Linea de hocico y fosa nasal -->
        <path d="M 34 39 Q 38 47 35 56" fill="none" stroke="#000000" stroke-width="2.2"/>
        <ellipse cx="26" cy="45" rx="2.6" ry="1.9" fill="#000000"/>
        {mouth}
      </g>
    </g>"""
    fx = (
        '<path d="M 10 42 L 18 38 M 8 52 L 17 52 M 136 112 L 148 108" stroke="#000000" stroke-width="2.6"/>'
        if frame_b else ""
    )
    bubble = (draw_speech_bubble() or "") if (frame_b and with_bubble) else ""
    return ground + tail + body + fx + bubble


def render_horse(frame_b: bool = False, with_bubble: bool = True) -> Image.Image:
    return render_svg_1bit(_horse_svg(frame_b=frame_b, with_bubble=with_bubble))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_horse(frame_b=False, with_bubble=False).save(OUT_DIR / "caballo_a.png")
    render_horse(frame_b=True, with_bubble=True).save(OUT_DIR / "caballo_b.png")
    print(f"OK: {OUT_DIR / 'caballo_a.png'} y {OUT_DIR / 'caballo_b.png'}")


if __name__ == "__main__":
    main()
