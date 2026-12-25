"""Generador de sprites 1-bit (168x128) para el cerdito rediseñado (Frame A y Frame B)."""

from pathlib import Path
from PIL import Image

from _svg_render import HEIGHT, WIDTH, render_svg_1bit, speech_bubble_svg

OUT_DIR = Path(__file__).resolve().parents[2] / "assets" / "custom_sprites"


def _pig_svg(happy: bool, with_bubble: bool) -> str:
    dy = -8 if happy else 0
    ground = (
        '<path d="M 20 120 Q 84 115 148 120" fill="none" stroke="#000000" stroke-width="3.0"/>'
        + ('<path d="M 38 113 L 26 110 M 116 113 L 128 110" stroke="#000000" stroke-width="2.4"/>' if happy else '')
    )
    tail = (
        f'<path d="M 36 {74+dy} C 18 {70+dy} 14 {52+dy} 26 {54+dy} C 35 {56+dy} 26 {68+dy} 20 {60+dy}" '
        f'fill="none" stroke="#000000" stroke-width="3.4"/>'
    )
    if happy:
        legs = (
            '<path d="M 48 88 L 38 106" stroke="#000000" stroke-width="14"/>'
            '<path d="M 48 88 L 38 106" stroke="#FFFFFF" stroke-width="7"/>'
            '<circle cx="37" cy="108" r="5.5" fill="#000000"/>'
            '<path d="M 88 88 L 98 106" stroke="#000000" stroke-width="14"/>'
            '<path d="M 88 88 L 98 106" stroke="#FFFFFF" stroke-width="7"/>'
            '<circle cx="99" cy="108" r="5.5" fill="#000000"/>'
        )
    else:
        legs = (
            '<rect x="44" y="88" width="12" height="27" rx="5" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
            '<rect x="43" y="109" width="14" height="7" rx="3" fill="#000000"/>'
            '<line x1="50" y1="112" x2="50" y2="116" stroke="#FFFFFF" stroke-width="1.8"/>'
            '<rect x="84" y="88" width="12" height="27" rx="5" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
            '<rect x="83" y="109" width="14" height="7" rx="3" fill="#000000"/>'
            '<line x1="90" y1="112" x2="90" y2="116" stroke="#FFFFFF" stroke-width="1.8"/>'
        )

    ear_l = (
        '<path d="M 82 42 L 72 22 L 94 34 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
        '<path d="M 83 37 L 78 28 L 89 34 Z" fill="#000000"/>'
        if happy else
        '<path d="M 80 42 L 68 30 L 89 34 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
        '<path d="M 68 30 L 62 42 L 76 41 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.0"/>'
    )
    ear_r = (
        '<path d="M 106 38 L 116 18 L 122 44 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
        '<path d="M 110 38 L 115 26 L 118 40 Z" fill="#000000"/>'
        if happy else
        '<path d="M 106 40 L 116 26 L 122 46 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>'
        '<path d="M 116 26 L 128 36 L 116 42 Z" fill="#FFFFFF" stroke="#000000" stroke-width="3.0"/>'
    )
    mouth = (
        '<path d="M 97 74 Q 108 87 119 74 Z" fill="#000000"/>'
        '<path d="M 103 80 Q 108 77 113 80" fill="#FFFFFF"/>'
        if happy else
        '<path d="M 98 76 Q 108 82 117 75" fill="none" stroke="#000000" stroke-width="2.6"/>'
    )
    spots = (
        '<ellipse cx="52" cy="54" rx="10" ry="7" transform="rotate(-14 52 54)" fill="#000000"/>'
        '<circle cx="42" cy="68" r="4.5" fill="#000000"/>'
    )
    body = f"""
    <g transform="translate(0,{dy})">
      {legs}
      <!-- Cuerpo redondito y tierno -->
      <ellipse cx="68" cy="72" rx="38" ry="27" fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
      {spots}
      <!-- Pezuña frontal cercana -->
      <rect x="64" y="92" width="12" height="23" rx="5" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>
      <rect x="63" y="109" width="14" height="7" rx="3" fill="#000000"/>
      {ear_l}
      <!-- Cabeza redonda adorable -->
      <ellipse cx="104" cy="59" rx="26" ry="24" fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
      {ear_r}
      <!-- Mejilla alegre -->
      <ellipse cx="87" cy="64" rx="4.5" ry="2.8" fill="#000000"/>
      <!-- Ojos brillantes -->
      <ellipse cx="95" cy="50" rx="4.2" ry="4.8" fill="#000000"/>
      <circle cx="94" cy="48.5" r="1.5" fill="#FFFFFF"/>
      <ellipse cx="115" cy="50" rx="4.2" ry="4.8" fill="#000000"/>
      <circle cx="114" cy="48.5" r="1.5" fill="#FFFFFF"/>
      {mouth}
      <!-- Hocico ovalado prominente -->
      <ellipse cx="109" cy="64" rx="13.5" ry="9.5" fill="#FFFFFF" stroke="#000000" stroke-width="3.4"/>
      <ellipse cx="104.5" cy="64" rx="2.6" ry="4.0" fill="#000000"/>
      <ellipse cx="113.5" cy="64" rx="2.6" ry="4.0" fill="#000000"/>
    </g>"""
    fx = (
        '<path d="M 14 48 Q 10 56 14 64 M 18 44 Q 14 54 18 66" fill="none" stroke="#000000" stroke-width="2.4"/>'
        if happy else ""
    )
    bubble = speech_bubble_svg("¡OINC!", bx0=112, by0=4, bx1=164, by1=27) if (happy and with_bubble) else ""
    return ground + tail + body + fx + bubble


def render_pig(happy: bool = False, with_bubble: bool = True) -> Image.Image:
    return render_svg_1bit(_pig_svg(happy=happy, with_bubble=with_bubble))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_pig(happy=False, with_bubble=False).save(OUT_DIR / "cerdo_a.png")
    render_pig(happy=True, with_bubble=True).save(OUT_DIR / "cerdo_b.png")
    print(f"Generados: {OUT_DIR / 'cerdo_a.png'} y {OUT_DIR / 'cerdo_b.png'}")


if __name__ == "__main__":
    main()
