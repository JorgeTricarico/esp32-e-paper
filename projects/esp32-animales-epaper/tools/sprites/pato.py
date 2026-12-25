"""Generador de sprites 1-bit (168x128) para el patito rediseñado (Frame A y Frame B)."""

from pathlib import Path
from PIL import Image

from _svg_render import HEIGHT, WIDTH, render_svg_1bit, speech_bubble_svg

OUT_DIR = Path(__file__).resolve().parents[2] / "assets" / "custom_sprites"


def draw_speech_bubble(_draw=None, text: str = "¡CUAC!") -> str:
    return speech_bubble_svg(text, bx0=108, by0=4, bx1=164, by1=27)


def _duck_svg(frame_b: bool, with_bubble: bool) -> str:
    dy = -6 if frame_b else 0
    water = (
        '<path d="M 14 98 Q 36 90 58 98 T 102 98 T 146 98 L 154 98 L 154 126 L 14 126 Z" fill="#FFFFFF"/>'
        '<path d="M 14 98 Q 36 90 58 98 T 102 98 T 146 98" fill="none" stroke="#000000" stroke-width="3.6"/>'
        '<path d="M 28 112 Q 52 106 76 112 T 126 112" fill="none" stroke="#000000" stroke-width="3.0"/>'
    )
    beak = (
        '<path d="M 102 42 L 130 34 Q 134 42 124 46 L 104 48 Z" fill="#000000"/>'
        '<path d="M 104 49 L 128 54 Q 126 62 114 60 L 100 54 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.2"/>'
        if frame_b else
        '<path d="M 102 42 C 118 40 130 46 128 53 C 125 58 110 57 100 52 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>'
        '<path d="M 103 49 Q 116 52 126 50" fill="none" stroke="#000000" stroke-width="2.4"/>'
    )
    wing = (
        '<path d="M 56 76 C 34 52 38 30 56 32 C 62 42 66 56 74 72 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>'
        '<path d="M 46 42 L 60 54 M 44 52 L 58 64 M 50 64 L 64 70" stroke="#000000" stroke-width="2.4"/>'
        if frame_b else
        '<path d="M 50 76 C 64 66 84 68 88 80 C 80 90 60 92 50 76 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>'
        '<path d="M 60 80 Q 70 84 80 78" fill="none" stroke="#000000" stroke-width="2.2"/>'
    )
    eye = (
        '<path d="M 88 38 Q 93 32 98 38" fill="none" stroke="#000000" stroke-width="3.0"/>'
        if frame_b else
        '<circle cx="92" cy="39" r="4.4" fill="#000000"/><circle cx="90.6" cy="37.4" r="1.5" fill="#FFFFFF"/>'
    )
    splashes = (
        '<circle cx="20" cy="84" r="3.4" fill="#000000"/>'
        '<circle cx="136" cy="82" r="3.6" fill="#000000"/>'
        '<path d="M 26 90 L 18 76 M 126 90 L 138 74 M 142 94 L 150 86" stroke="#000000" stroke-width="2.6"/>'
        if frame_b else ""
    )
    body = f"""
    <g transform="translate(0,{dy})">
      <!-- Cuerpo adorable con colita respingada y cabeza bien proporcionada -->
      <path d="M 32 98 C 28 84 26 74 18 64 C 28 60 36 68 46 68
               C 58 68 62 56 64 42 C 66 24 88 18 102 30
               C 110 38 110 54 102 64 C 110 74 110 92 100 102 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
      <!-- Mechon simpatico de plumas en la cabeza -->
      <path d="M 78 22 C 74 12 82 10 85 19 C 88 12 94 14 91 22" fill="none" stroke="#000000" stroke-width="3.0"/>
      {beak}
      {eye}
      {wing}
    </g>"""
    bubble = draw_speech_bubble() if (frame_b and with_bubble) else ""
    return body + water + splashes + bubble


def render_frame_a(out_path: Path) -> None:
    render_svg_1bit(_duck_svg(frame_b=False, with_bubble=False)).save(out_path, format="PNG")


def render_frame_b(out_path: Path) -> None:
    bub = draw_speech_bubble() is not None
    render_svg_1bit(_duck_svg(frame_b=True, with_bubble=bub)).save(out_path, format="PNG")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_frame_a(OUT_DIR / "pato_a.png")
    render_frame_b(OUT_DIR / "pato_b.png")
    print(f"Generado: {OUT_DIR / 'pato_a.png'} y {OUT_DIR / 'pato_b.png'}")


if __name__ == "__main__":
    main()
