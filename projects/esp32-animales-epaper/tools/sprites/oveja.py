"""Generador de sprites 1-bit (168x128) para la ovejita rediseñada (Frame A y Frame B)."""

from pathlib import Path
from PIL import Image

from _svg_render import HEIGHT, WIDTH, render_svg_1bit, speech_bubble_svg

OUT_DIR = Path(__file__).resolve().parents[2] / "assets" / "custom_sprites"


def draw_speech_bubble(text: str = "¡BEEE!") -> str:
    return speech_bubble_svg(text, bx0=110, by0=4, bx1=164, by1=27)


def _sheep_svg(jumping: bool, with_bubble: bool) -> str:
    dy = -10 if jumping else 0
    grass = (
        '<path d="M 18 119 Q 84 114 150 119" fill="none" stroke="#000000" stroke-width="3.2"/>'
        '<path d="M 30 118 L 26 109 M 34 118 L 36 107 M 126 118 L 122 109 M 132 118 L 136 108" '
        'stroke="#000000" stroke-width="2.6"/>'
    )
    if jumping:
        legs = (
            '<path d="M 46 86 L 34 102 L 26 98" fill="none" stroke="#000000" stroke-width="8"/>'
            '<path d="M 60 90 L 48 106 L 40 104" fill="none" stroke="#000000" stroke-width="8"/>'
            '<path d="M 88 90 L 98 104 L 88 109" fill="none" stroke="#000000" stroke-width="8"/>'
            '<path d="M 102 86 L 114 99 L 106 106" fill="none" stroke="#000000" stroke-width="8"/>'
            # Pezuñas redondeadas
            '<circle cx="26" cy="98" r="4.2" fill="#000000"/>'
            '<circle cx="40" cy="104" r="4.2" fill="#000000"/>'
            '<circle cx="88" cy="109" r="4.2" fill="#000000"/>'
            '<circle cx="106" cy="106" r="4.2" fill="#000000"/>'
        )
    else:
        legs = (
            '<rect x="44" y="84" width="9" height="30" rx="4" fill="#000000"/>'
            '<rect x="59" y="86" width="9" height="32" rx="4" fill="#000000"/>'
            '<rect x="85" y="86" width="9" height="32" rx="4" fill="#000000"/>'
            '<rect x="99" y="84" width="9" height="30" rx="4" fill="#000000"/>'
            '<line x1="48.5" y1="112" x2="48.5" y2="115" stroke="#FFFFFF" stroke-width="1.6"/>'
            '<line x1="63.5" y1="115" x2="63.5" y2="118" stroke="#FFFFFF" stroke-width="1.6"/>'
            '<line x1="89.5" y1="115" x2="89.5" y2="118" stroke="#FFFFFF" stroke-width="1.6"/>'
            '<line x1="103.5" y1="112" x2="103.5" y2="115" stroke="#FFFFFF" stroke-width="1.6"/>'
        )

    # Nube de lana esponjosa con rizos de cuento
    wool_circles = [
        (30, 66, 11), (42, 54, 15), (59, 46, 17), (78, 49, 16), (94, 58, 15),
        (38, 76, 14), (55, 82, 16), (74, 83, 16), (91, 77, 15), (67, 65, 22),
    ]
    wool_outer = "".join(f'<circle cx="{x}" cy="{y}" r="{r+3.5}" fill="#000000"/>' for x, y, r in wool_circles)
    wool_inner = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF"/>' for x, y, r in wool_circles)
    wool_curls = (
        '<path d="M 42 58 Q 48 52 55 59 M 61 54 Q 68 48 74 56 M 47 74 Q 54 69 60 76 '
        'M 68 72 Q 75 67 82 74 M 52 63 Q 58 60 63 65" fill="none" stroke="#000000" stroke-width="2.4"/>'
    )

    # Cabeza amigable mirando a la derecha con flequillo de lana y orejitas suaves
    ear_tilt = -18 if jumping else 8
    mouth = (
        '<ellipse cx="115" cy="70" rx="5.5" ry="4.5" fill="#FFFFFF"/>'
        '<ellipse cx="115" cy="71" rx="3.2" ry="2.6" fill="#000000"/>'
        if jumping
        else '<path d="M 109 68 Q 115 73 121 68" fill="none" stroke="#FFFFFF" stroke-width="2.4"/>'
    )
    head = f"""
    <g transform="translate(0,{dy})">
      <g transform="rotate({ear_tilt} 96 54)">
        <ellipse cx="88" cy="56" rx="13" ry="6.5" transform="rotate(-18 88 56)" fill="#000000"/>
        <ellipse cx="88" cy="56" rx="7" ry="2.5" transform="rotate(-18 88 56)" fill="#FFFFFF"/>
      </g>
      <g transform="rotate({-ear_tilt} 132 54)">
        <ellipse cx="137" cy="56" rx="13" ry="6.5" transform="rotate(18 137 56)" fill="#000000"/>
        <ellipse cx="137" cy="56" rx="7" ry="2.5" transform="rotate(18 137 56)" fill="#FFFFFF"/>
      </g>
      <!-- Carita negra con borde blanco limpio -->
      <ellipse cx="115" cy="58" rx="22" ry="20" fill="#FFFFFF"/>
      <ellipse cx="115" cy="58" rx="19" ry="17" fill="#000000"/>
      <!-- Flequillo de lana esponjoso arriba -->
      <circle cx="105" cy="42" r="9.5" fill="#000000"/><circle cx="115" cy="39" r="10.5" fill="#000000"/><circle cx="125" cy="42" r="9.5" fill="#000000"/>
      <circle cx="105" cy="42" r="6.5" fill="#FFFFFF"/><circle cx="115" cy="39" r="7.5" fill="#FFFFFF"/><circle cx="125" cy="42" r="6.5" fill="#FFFFFF"/>
      <!-- Ojos grandes expresivos -->
      <ellipse cx="107.5" cy="54" rx="5.5" ry="6.2" fill="#FFFFFF"/>
      <circle cx="109" cy="55" r="3.1" fill="#000000"/>
      <circle cx="107.8" cy="53.4" r="1.2" fill="#FFFFFF"/>
      <ellipse cx="122.5" cy="54" rx="5.5" ry="6.2" fill="#FFFFFF"/>
      <circle cx="124" cy="55" r="3.1" fill="#000000"/>
      <circle cx="122.8" cy="53.4" r="1.2" fill="#FFFFFF"/>
      <!-- Nariz corazoncito blanca -->
      <polygon points="112,62 118,62 115,65.5" fill="#FFFFFF"/>
      {mouth}
    </g>"""

    fx = (
        '<path d="M 30 34 L 22 26 M 38 28 L 36 18 M 142 36 L 152 30 M 145 48 L 157 46" '
        'stroke="#000000" stroke-width="2.6"/>'
        '<path d="M 48 112 Q 70 116 92 112" fill="none" stroke="#000000" stroke-width="2.2" stroke-dasharray="6 5"/>'
        if jumping and not with_bubble
        else (
            '<path d="M 48 112 Q 70 116 92 112" fill="none" stroke="#000000" stroke-width="2.2" stroke-dasharray="6 5"/>'
            if jumping
            else ""
        )
    )
    bubble = draw_speech_bubble("¡BEEE!") if (jumping and with_bubble) else ""
    return f'{grass}<g transform="translate(0,{dy})">{legs}{wool_outer}{wool_inner}{wool_curls}</g>{head}{fx}{bubble}'


def render_oveja_frame(jumping: bool = False, with_bubble: bool = True) -> Image.Image:
    return render_svg_1bit(_sheep_svg(jumping=jumping, with_bubble=with_bubble))


def to_pure_bw(img: Image.Image) -> Image.Image:
    return img.convert("L").point(lambda p: 255 if p > 127 else 0, mode="L")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    img_a = render_oveja_frame(jumping=False, with_bubble=False)
    img_b = render_oveja_frame(jumping=True, with_bubble=True)
    img_a.save(OUT_DIR / "oveja_a.png")
    img_b.save(OUT_DIR / "oveja_b.png")
    print(f"Generados: {OUT_DIR / 'oveja_a.png'} y {OUT_DIR / 'oveja_b.png'}")


if __name__ == "__main__":
    main()
