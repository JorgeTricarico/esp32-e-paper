"""Generador de sprites 1-bit (168x128) para el tigre rediseñado DE PERFIL (Frame A y Frame B)."""

from pathlib import Path
from PIL import Image

from _svg_render import HEIGHT, WIDTH, render_svg_1bit, speech_bubble_svg

OUT_DIR = Path(__file__).resolve().parents[2] / "assets" / "custom_sprites"


def _tiger_svg(frame_b: bool, with_bubble: bool) -> str:
    # Tigre de cuerpo entero de perfil/acecho: inconfundible (ya NO parece un gato sentado!)
    dy = -10 if frame_b else 0
    ground = '<path d="M 16 120 Q 84 115 152 120" fill="none" stroke="#000000" stroke-width="3.0"/>'

    tail = (
        f'<path d="M 122 {66+dy} C 148 {58+dy} 158 {38+dy} 146 {26+dy}" fill="none" stroke="#000000" stroke-width="9"/>'
        f'<path d="M 122 {66+dy} C 148 {58+dy} 158 {38+dy} 146 {26+dy}" fill="none" stroke="#FFFFFF" stroke-width="3.5"/>'
        f'<circle cx="146" cy="{26+dy}" r="4.5" fill="#000000"/>'
        f'<line x1="138" y1="{58+dy}" x2="144" y2="{62+dy}" stroke="#000000" stroke-width="3.2"/>'
        f'<line x1="147" y1="{44+dy}" x2="155" y2="{45+dy}" stroke="#000000" stroke-width="3.2"/>'
        if frame_b else
        '<path d="M 122 72 C 146 74 154 90 144 104" fill="none" stroke="#000000" stroke-width="9"/>'
        '<path d="M 122 72 C 146 74 154 90 144 104" fill="none" stroke="#FFFFFF" stroke-width="3.5"/>'
        '<circle cx="144" cy="104" r="4.5" fill="#000000"/>'
        '<line x1="136" y1="74" x2="138" y2="82" stroke="#000000" stroke-width="3.2"/>'
        '<line x1="146" y1="86" x2="154" y2="88" stroke="#000000" stroke-width="3.2"/>'
    )

    if frame_b:
        legs = (
            '<path d="M 56 80 L 38 72 L 26 88" fill="none" stroke="#000000" stroke-width="12"/>'
            '<path d="M 56 80 L 38 72 L 26 88" fill="none" stroke="#FFFFFF" stroke-width="5.5"/>'
            '<circle cx="25" cy="89" r="5.8" fill="#000000"/>'
            '<path d="M 70 84 L 58 106" stroke="#000000" stroke-width="12"/>'
            '<path d="M 70 84 L 58 106" stroke="#FFFFFF" stroke-width="5.5"/>'
            '<circle cx="57" cy="108" r="5.5" fill="#000000"/>'
            '<path d="M 106 82 L 118 108" stroke="#000000" stroke-width="13"/>'
            '<path d="M 106 82 L 118 108" stroke="#FFFFFF" stroke-width="6"/>'
            '<circle cx="119" cy="109" r="5.8" fill="#000000"/>'
            '<path d="M 118 76 L 134 98" stroke="#000000" stroke-width="13"/>'
            '<path d="M 118 76 L 134 98" stroke="#FFFFFF" stroke-width="6"/>'
            '<circle cx="135" cy="100" r="5.8" fill="#000000"/>'
        )
    else:
        legs = (
            '<rect x="52" y="78" width="12" height="36" rx="5" fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>'
            '<ellipse cx="56" cy="114" rx="8" ry="4.5" fill="#FFFFFF" stroke="#000000" stroke-width="3.2"/>'
            '<rect x="68" y="78" width="12" height="38" rx="5" fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>'
            '<ellipse cx="72" cy="116" rx="8" ry="4.5" fill="#FFFFFF" stroke="#000000" stroke-width="3.2"/>'
            '<rect x="102" y="78" width="12" height="36" rx="5" fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>'
            '<ellipse cx="106" cy="114" rx="8" ry="4.5" fill="#FFFFFF" stroke="#000000" stroke-width="3.2"/>'
            '<rect x="116" y="76" width="12" height="38" rx="5" fill="#FFFFFF" stroke="#000000" stroke-width="3.6"/>'
            '<ellipse cx="120" cy="114" rx="8" ry="4.5" fill="#FFFFFF" stroke="#000000" stroke-width="3.2"/>'
        )

    mouth = (
        '<path d="M 22 52 L 38 50 L 34 66 L 20 62 Z" fill="#000000"/>'
        '<polygon points="24,52 27,57 30,51" fill="#FFFFFF"/>'
        '<polygon points="31,51 34,56 36,50" fill="#FFFFFF"/>'
        '<ellipse cx="28" cy="63" rx="4.2" ry="2.2" fill="#FFFFFF"/>'
        if frame_b else
        '<path d="M 26 55 Q 32 60 39 56" fill="none" stroke="#000000" stroke-width="2.5"/>'
    )

    body = f"""
    <g transform="translate(0,{dy})">
      {legs}
      <!-- Cuerpo musculoso y agil de tigre de perfil -->
      <path d="M 48 64 C 54 50 92 48 122 56 C 134 60 136 80 122 86 C 98 94 60 92 48 76 Z"
            fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
      <!-- Rayas negras audaces en el lomo -->
      <polygon points="72,51 80,51 77,70 74,66" fill="#000000"/>
      <polygon points="88,50 96,51 92,72 89,67" fill="#000000"/>
      <polygon points="104,52 112,53 107,74 104,68" fill="#000000"/>
      <polygon points="118,56 124,59 118,74" fill="#000000"/>
      <!-- Cabeza de tigre con orejas redondas y mejillas peludas -->
      <g transform="rotate({-10 if frame_b else 0} 44 48)">
        <circle cx="52" cy="27" r="9.5" fill="#000000"/><circle cx="52" cy="27" r="4.2" fill="#FFFFFF"/>
        <circle cx="34" cy="28" r="8.5" fill="#000000"/><circle cx="34" cy="28" r="3.6" fill="#FFFFFF"/>
        <path d="M 22 44 C 22 28 56 26 62 42 C 66 56 54 68 38 66 C 24 65 18 56 22 44 Z"
              fill="#FFFFFF" stroke="#000000" stroke-width="3.8"/>
        <!-- Rayas en la frente y mejillas -->
        <polygon points="40,29 46,29 43,39" fill="#000000"/>
        <line x1="56" y1="42" x2="62" y2="41" stroke="#000000" stroke-width="3.0"/>
        <line x1="55" y1="50" x2="62" y2="52" stroke="#000000" stroke-width="3.0"/>
        <line x1="52" y1="57" x2="58" y2="61" stroke="#000000" stroke-width="2.6"/>
        <!-- Ojo feroz-simpatico -->
        <ellipse cx="39" cy="43" rx="4.2" ry="4.5" fill="#000000"/>
        <circle cx="37.8" cy="41.5" r="1.5" fill="#FFFFFF"/>
        <!-- Hocico/nariz -->
        <polygon points="22,46 31,46 26,52" fill="#000000"/>
        <!-- Bigotes -->
        <path d="M 24 51 L 12 48 M 24 54 L 11 55 M 24 57 L 13 62" stroke="#000000" stroke-width="1.9"/>
        {mouth}
      </g>
    </g>"""
    fx = (
        '<path d="M 10 38 Q 6 48 12 58 M 6 34 Q 2 48 9 62" fill="none" stroke="#000000" stroke-width="2.6"/>'
        if frame_b else ""
    )
    bubble = speech_bubble_svg("¡ROAR!", bx0=102, by0=4, bx1=164, by1=27) if (frame_b and with_bubble) else ""
    return ground + tail + body + fx + bubble


def draw_frame_a() -> Image.Image:
    return render_svg_1bit(_tiger_svg(frame_b=False, with_bubble=False))


def draw_frame_b(with_bubble: bool = True) -> Image.Image:
    return render_svg_1bit(_tiger_svg(frame_b=True, with_bubble=with_bubble))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_frame_a().save(OUT_DIR / "tigre_a.png")
    draw_frame_b(with_bubble=True).save(OUT_DIR / "tigre_b.png")
    print(f"Guardados: {OUT_DIR / 'tigre_a.png'} y {OUT_DIR / 'tigre_b.png'}")


if __name__ == "__main__":
    main()
