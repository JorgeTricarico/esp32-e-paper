"""Generador de sprites 1-bit (168x128) para el elefantito rediseñado (Frame A y Frame B)."""

from pathlib import Path
from PIL import Image

from _svg_render import HEIGHT, WIDTH, render_svg_1bit, speech_bubble_svg

OUT_DIR = Path(__file__).resolve().parents[2] / "assets" / "custom_sprites"


def draw_speech_bubble(_draw=None, text: str = "¡PRUU!") -> str:
    return speech_bubble_svg(text, bx0=108, by0=4, bx1=164, by1=27)


def _elephant_svg(frame_b: bool, with_bubble: bool) -> str:
    dy = -4 if frame_b else 0
    ground = '<path d="M 16 120 Q 84 115 152 120" fill="none" stroke="#000000" stroke-width="3.0"/>'

    tail = (
        f'<path d="M 30 {76+dy} Q 14 {78+dy} 16 {94+dy}" fill="none" stroke="#000000" stroke-width="3.4"/>'
        f'<ellipse cx="16" cy="{96+dy}" rx="3.5" ry="5" fill="#000000"/>'
    )
    legs = (
        '<rect x="34" y="84" width="18" height="32" rx="6" fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>'
        '<path d="M 37 115 Q 40 109 43 115 M 44 115 Q 47 109 50 115" fill="none" stroke="#000000" stroke-width="2.2"/>'
        '<rect x="76" y="84" width="19" height="32" rx="6" fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>'
        '<path d="M 80 115 Q 83 109 86 115 M 87 115 Q 90 109 93 115" fill="none" stroke="#000000" stroke-width="2.2"/>'
    )

    # Trompa: relajada hacia abajo en Frame A, bien alzada trompeteando en Frame B!
    trunk = (
        '<path d="M 118 62 C 136 60 144 46 138 28 C 134 18 124 20 126 30 C 128 38 122 46 112 46" '
        'fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>'
        '<path d="M 122 50 L 128 54 M 127 42 L 135 44 M 130 33 L 137 33" stroke="#000000" stroke-width="2.2"/>'
        if frame_b else
        '<path d="M 118 56 C 134 62 138 82 130 98 C 126 106 114 106 114 96 C 114 90 120 90 122 94 '
        'C 126 84 122 72 108 68" fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>'
        '<path d="M 122 74 L 129 73 M 123 82 L 131 82" stroke="#000000" stroke-width="2.2"/>'
    )

    # Oreja grande y expresiva con pliegue interior
    ear = (
        '<path d="M 80 42 C 58 22 40 34 44 58 C 48 76 68 80 80 68 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>'
        '<path d="M 74 46 C 60 36 52 44 55 58 C 58 68 68 70 74 63" fill="none" stroke="#000000" stroke-width="2.4"/>'
        if frame_b else
        '<path d="M 82 44 C 62 34 46 50 50 70 C 54 88 74 90 84 74 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>'
        '<path d="M 76 52 C 64 46 58 56 60 68 C 62 76 72 78 76 70" fill="none" stroke="#000000" stroke-width="2.4"/>'
    )

    eye = (
        '<path d="M 96 46 Q 102 40 108 46" fill="none" stroke="#000000" stroke-width="3.2"/>'
        if frame_b else
        '<circle cx="102" cy="48" r="4.2" fill="#000000"/><circle cx="100.8" cy="46.5" r="1.4" fill="#FFFFFF"/>'
    )

    fx = (
        '<path d="M 134 14 L 138 6 M 144 22 L 154 16 M 144 32 L 156 32" stroke="#000000" stroke-width="2.6"/>'
        '<circle cx="146" cy="44" r="2.6" fill="#000000"/>'
        '<circle cx="154" cy="40" r="2.0" fill="#000000"/>'
        if frame_b else ""
    )

    body = f"""
    <g transform="translate(0,{dy})">
      {legs}
      <!-- Cuerpo redondo tierno -->
      <path d="M 28 74 C 28 48 60 40 88 46 C 102 50 104 82 94 92 L 38 92 C 30 90 28 84 28 74 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
      <!-- Cabeza grande tierna -->
      <circle cx="96" cy="52" r="25" fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
      <!-- Colmillito tierno -->
      <path d="M 110 66 Q 120 74 128 66 Q 120 64 112 61 Z" fill="#FFFFFF" stroke="#000000" stroke-width="2.8"/>
      {trunk}
      {ear}
      {eye}
      <!-- Mejilla -->
      <circle cx="94" cy="60" r="3.4" fill="#000000"/>
    </g>"""
    bubble = draw_speech_bubble(text="¡PRUU!") if (frame_b and with_bubble) else ""
    return ground + tail + body + fx + bubble


def generate_frame_a(out_path: Path, with_bubble: bool = False) -> None:
    render_svg_1bit(_elephant_svg(frame_b=False, with_bubble=with_bubble)).save(out_path, format="PNG")


def generate_frame_b(out_path: Path, with_bubble: bool = True) -> None:
    # Compatibilidad con generate_abc_reused_sprites.py que parchea draw_speech_bubble a lambda None
    bub = draw_speech_bubble() is not None
    render_svg_1bit(_elephant_svg(frame_b=True, with_bubble=(with_bubble and bub))).save(out_path, format="PNG")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    generate_frame_a(OUT_DIR / "elefante_a.png")
    generate_frame_b(OUT_DIR / "elefante_b.png")
    print(f"Generados: {OUT_DIR / 'elefante_a.png'} y {OUT_DIR / 'elefante_b.png'}")


if __name__ == "__main__":
    main()
