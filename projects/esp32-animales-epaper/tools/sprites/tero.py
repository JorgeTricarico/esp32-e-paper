"""Generador de sprites 1-bit (168x128) para el tero argentino rediseñado (Frame A y Frame B)."""

from pathlib import Path
from PIL import Image

from _svg_render import HEIGHT, WIDTH, render_svg_1bit, speech_bubble_svg

OUT_DIR = Path(__file__).resolve().parents[2] / "assets" / "custom_sprites"


def _tero_svg(alert: bool, with_bubble: bool) -> str:
    dy = -8 if alert else 0
    ground = (
        '<path d="M 18 119 Q 84 115 150 119" fill="none" stroke="#000000" stroke-width="3.0"/>'
        '<path d="M 30 118 L 24 106 M 34 118 L 36 105 M 126 118 L 130 107 M 132 118 L 140 109" stroke="#000000" stroke-width="2.4"/>'
    )
    legs = (
        '<path d="M 70 84 L 62 112" stroke="#000000" stroke-width="3.6"/>'
        '<path d="M 62 112 L 54 116 M 62 112 L 64 117 M 62 112 L 70 115" stroke="#000000" stroke-width="2.6"/>'
        '<path d="M 86 84 L 94 110" stroke="#000000" stroke-width="3.6"/>'
        '<path d="M 94 110 L 86 115 M 94 110 L 96 116 M 94 110 L 102 114" stroke="#000000" stroke-width="2.6"/>'
        if alert else
        '<path d="M 72 82 L 70 117" stroke="#000000" stroke-width="3.6"/>'
        '<path d="M 70 117 L 60 118 M 70 117 L 78 118" stroke="#000000" stroke-width="2.6"/>'
        '<path d="M 86 82 L 88 117" stroke="#000000" stroke-width="3.6"/>'
        '<path d="M 88 117 L 79 118 M 88 117 L 97 118" stroke="#000000" stroke-width="2.6"/>'
    )
    wings_b = (
        # Alas desplegadas en alerta tipicas del tero argentino!
        '<path d="M 70 58 C 46 30 22 24 14 38 C 30 52 46 66 64 70 Z" fill="#000000"/>'
        '<path d="M 28 38 L 54 54 M 36 48 L 58 60" stroke="#FFFFFF" stroke-width="2.4"/>'
        '<path d="M 92 58 C 118 30 142 26 148 40 C 132 54 114 66 96 70 Z" fill="#000000"/>'
        '<path d="M 134 40 L 108 54 M 126 50 L 104 60" stroke="#FFFFFF" stroke-width="2.4"/>'
        if alert else ""
    )
    beak = (
        '<polygon points="104,33 128,25 106,39" fill="#000000"/>'
        '<polygon points="106,40 126,48 103,44" fill="#000000"/>'
        if alert else
        '<polygon points="105,36 128,42 104,45" fill="#000000"/>'
    )
    body = f"""
    <g transform="translate(0,{dy})">
      {wings_b}
      {legs}
      <!-- Cola -->
      <polygon points="48,70 24,62 28,74 50,78" fill="#000000"/>
      <!-- Cuerpo estilizado con pecho negro caracteristico del tero -->
      <ellipse cx="78" cy="68" rx="31" ry="18" transform="rotate(-12 78 68)" fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>
      <path d="M 88 50 C 102 52 108 66 100 78 C 92 84 82 82 80 74 C 82 64 84 56 88 50 Z" fill="#000000"/>
      <!-- Ala plegada -->
      {('' if alert else
        '<path d="M 48 64 C 66 56 84 58 88 68 C 76 74 58 76 48 64 Z" fill="#000000"/>'
        '<path d="M 56 64 Q 70 62 80 66" fill="none" stroke="#FFFFFF" stroke-width="2.0"/>')}
      <!-- Cuello y cabeza con copete fino caracteristico -->
      <path d="M 84 56 L 86 38 C 88 26 106 26 108 40 L 104 58 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>
      <path d="M 88 30 L 66 16 M 88 33 L 70 24" stroke="#000000" stroke-width="3.2"/>
      <!-- Antifaz negro y ojo redondo -->
      <path d="M 92 31 C 100 31 106 34 106 42 L 96 42 C 92 40 90 35 92 31 Z" fill="#000000"/>
      <circle cx="99" cy="36" r="3.4" fill="#FFFFFF"/>
      <circle cx="100" cy="36" r="1.8" fill="#000000"/>
      {beak}
    </g>"""
    bubble = speech_bubble_svg("¡TERO!", bx0=106, by0=4, bx1=164, by1=27) if (alert and with_bubble) else ""
    return ground + body + bubble


def render_tero(alert: bool = False, with_bubble: bool = True) -> Image.Image:
    return render_svg_1bit(_tero_svg(alert=alert, with_bubble=with_bubble))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_tero(alert=False, with_bubble=False).save(OUT_DIR / "tero_a.png")
    render_tero(alert=True, with_bubble=True).save(OUT_DIR / "tero_b.png")
    print(f"OK: {OUT_DIR / 'tero_a.png'} y {OUT_DIR / 'tero_b.png'}")


if __name__ == "__main__":
    main()
