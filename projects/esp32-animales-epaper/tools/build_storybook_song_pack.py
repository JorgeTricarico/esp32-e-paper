#!/usr/bin/env python3
"""
Conversor determinista 1-bit Atkinson (200x128) para packs multiframe estilo
cuento infantil en MODE_SONGS: boton, cucu, lechuza, barquito, sol.

Caracteristicas:
  - Carga raw_00..07.(png|jpg|jpeg|webp) desde assets/song_scenes/<id>_src/.
  - Compone RGBA sobre #FFFFFF puro y normaliza al tamano del maestro de su grupo.
  - Alinea frames companeros con busqueda de desplazamiento minimo (±24 px, paso 2)
    sobre una region estatica opcional para minimizar parpadeo en e-Paper.
  - Calcula union_bbox compartido por backdrop_group (+ pad=16) para registro pixel-locked.
  - Encaja en (192x120) centrado en 200x128 blanco puro (0 px negros en margen de 4 px).
  - UnsharpMask(1.0, 140, 3) + niveles + gamma + tramado Atkinson.
  - Empaqueta 1-bit MSB-first (1=Blanco, 0=Negro, 3200 B) en assets/song_scenes/<id>/
    junto con <id>_XX_1bit.png, frame_audit.json y tools/preview_<id>_frames.png.

Uso:
  python tools/build_storybook_song_pack.py --song boton
  python tools/build_storybook_song_pack.py --all
"""

from __future__ import annotations

import argparse
import json
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
SCENES_ROOT = ROOT_DIR / "assets" / "song_scenes"

W, H = 200, 128
MARGIN = 4


@dataclass(frozen=True)
class FrameSpec:
    idx: int
    group: str
    desc: str
    align_to: Optional[int] = None
    # Fraccion (x0, y0, x1, y1) del lienzo donde el fondo es estatico para alinear
    align_region: Optional[Tuple[float, float, float, float]] = None


@dataclass(frozen=True)
class SongPackConfig:
    song_id: str
    title: str
    black_cut: float
    white_cut: float
    gamma: float
    frames: List[FrameSpec]


SONG_PACKS: Dict[str, SongPackConfig] = {
    "boton": SongPackConfig(
        song_id="boton",
        title="DEBAJO DE UN BOTÓN",
        black_cut=105.0,
        white_cut=240.0,
        gamma=1.45,
        frames=[
            FrameSpec(0, "boton_escena", "Boton + raton asoma"),
            FrameSpec(1, "boton_escena", "Raton sale olfateando", align_to=0, align_region=(0.08, 0.14, 0.54, 0.78)),
            FrameSpec(2, "boton_escena", "Raton + queso", align_to=0, align_region=(0.08, 0.14, 0.54, 0.78)),
            FrameSpec(3, "boton_escena", "Raton come queso", align_to=2, align_region=(0.08, 0.14, 0.54, 0.78)),
            FrameSpec(4, "boton_escena", "Martin mira al raton", align_to=0, align_region=(0.08, 0.14, 0.54, 0.78)),
            FrameSpec(5, "boton_escena", "Martin rie, raton salta", align_to=4, align_region=(0.08, 0.14, 0.54, 0.78)),
            FrameSpec(6, "boton_escena", "Musica y queso", align_to=0, align_region=(0.08, 0.14, 0.54, 0.78)),
            FrameSpec(7, "boton_escena", "Fiesta y baile final", align_to=6, align_region=(0.08, 0.14, 0.54, 0.78)),
        ],
    ),
    "cucu": SongPackConfig(
        song_id="cucu",
        title="CUCÚ LA RANA",
        black_cut=105.0,
        white_cut=240.0,
        gamma=1.45,
        frames=[
            FrameSpec(0, "cucu_estanque", "Rana cantando feliz"),
            FrameSpec(1, "cucu_estanque", "Rana infla y canta", align_to=0, align_region=(0.02, 0.05, 0.30, 0.42)),
            FrameSpec(2, "cucu_estanque", "Pasa el caballero", align_to=0, align_region=(0.02, 0.05, 0.30, 0.42)),
            FrameSpec(3, "cucu_estanque", "Caballero saluda galera", align_to=2, align_region=(0.02, 0.05, 0.30, 0.42)),
            FrameSpec(4, "cucu_estanque", "Pasa el marinero", align_to=0, align_region=(0.02, 0.05, 0.30, 0.42)),
            FrameSpec(5, "cucu_estanque", "Rana pide el ramito", align_to=4, align_region=(0.02, 0.05, 0.30, 0.42)),
            FrameSpec(6, "cucu_estanque", "Rana triste llora", align_to=0, align_region=(0.02, 0.05, 0.30, 0.42)),
            FrameSpec(7, "cucu_estanque", "Rana seca lagrima", align_to=6, align_region=(0.02, 0.05, 0.30, 0.42)),
        ],
    ),
    "lechuza": SongPackConfig(
        song_id="lechuza",
        title="LA LECHUZA",
        black_cut=105.0,
        white_cut=240.0,
        gamma=1.45,
        frames=[
            FrameSpec(0, "lechuza_rama", "Lechuza en la rama"),
            FrameSpec(1, "lechuza_rama", "Lechuza hace shhh", align_to=0, align_region=(0.72, 0.04, 0.96, 0.36)),
            FrameSpec(2, "lechuza_rama", "Llegan conejo y ardilla", align_to=0, align_region=(0.72, 0.04, 0.96, 0.36)),
            FrameSpec(3, "lechuza_rama", "Todos hacen shhh", align_to=2, align_region=(0.72, 0.04, 0.96, 0.36)),
            FrameSpec(4, "lechuza_vuelo", "Lechuza vuela en calma"),
            FrameSpec(5, "lechuza_vuelo", "Planeo alto en silencio", align_to=4, align_region=(0.72, 0.04, 0.96, 0.36)),
            FrameSpec(6, "lechuza_rama", "Bostezo y suenito", align_to=2, align_region=(0.72, 0.04, 0.96, 0.36)),
            FrameSpec(7, "lechuza_rama", "Todos dormiditos", align_to=6, align_region=(0.72, 0.04, 0.96, 0.36)),
        ],
    ),
    "barquito": SongPackConfig(
        song_id="barquito",
        title="EL BARQUITO",
        black_cut=105.0,
        white_cut=240.0,
        gamma=1.45,
        frames=[
            FrameSpec(0, "barquito_mar", "Barquito en olas suaves"),
            FrameSpec(1, "barquito_mar", "Inclinado a la derecha", align_to=0, align_region=(0.05, 0.04, 0.95, 0.30)),
            FrameSpec(2, "barquito_mar", "Capitan rema con pez", align_to=0, align_region=(0.05, 0.04, 0.95, 0.30)),
            FrameSpec(3, "barquito_mar", "Cresta de ola y salto", align_to=2, align_region=(0.05, 0.04, 0.95, 0.30)),
            FrameSpec(4, "barquito_ballena", "Barquito y ballena bebe"),
            FrameSpec(5, "barquito_ballena", "Ballena lanza chorro", align_to=4, align_region=(0.05, 0.04, 0.95, 0.28)),
            FrameSpec(6, "barquito_fiesta", "Barquito navega veloz"),
            FrameSpec(7, "barquito_fiesta", "Festejo con musica", align_to=6, align_region=(0.05, 0.04, 0.95, 0.28)),
        ],
    ),
    "sol": SongPackConfig(
        song_id="sol",
        title="SOL SOLECITO",
        black_cut=105.0,
        white_cut=240.0,
        gamma=1.45,
        frames=[
            FrameSpec(0, "sol_manana", "Sol sobre casita y arbol"),
            FrameSpec(1, "sol_manana", "Sol guina + mariposa", align_to=0, align_region=(0.05, 0.45, 0.42, 0.88)),
            FrameSpec(2, "sol_luna", "Luna cascabel + 5 pollitos"),
            FrameSpec(3, "sol_luna", "Pollitos saltan felices", align_to=2, align_region=(0.68, 0.04, 0.96, 0.38)),
            FrameSpec(4, "sol_caracol", "Caracol asoma con nube"),
            FrameSpec(5, "sol_caracol", "Sale el sol y saluda", align_to=4, align_region=(0.04, 0.72, 0.96, 0.96)),
            FrameSpec(6, "sol_pinocho", "Pinocho toca el tambor"),
            FrameSpec(7, "sol_pinocho", "Alterna cuchara y tenedor", align_to=6, align_region=(0.68, 0.55, 0.96, 0.92)),
        ],
    ),
}


def find_source_image(src_dir: Path, idx: int) -> Path:
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = src_dir / f"raw_{idx:02d}.{ext}"
        if p.exists():
            return p
    raise FileNotFoundError(f"Falta imagen fuente raw_{idx:02d}.* en {src_dir}")


def load_grayscale_on_white(path: Path) -> Image.Image:
    with Image.open(path) as im:
        if im.mode in ("RGBA", "LA") or "transparency" in im.info:
            rgba = im.convert("RGBA")
            bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            gray = Image.alpha_composite(bg, rgba).convert("L")
        else:
            gray = im.convert("L")
        return gray


def atkinson_dither(gray_f32: np.ndarray) -> np.ndarray:
    arr = gray_f32.copy()
    h, w = arr.shape
    out = np.empty((h, w), dtype=np.uint8)
    for y in range(h):
        for x in range(w):
            old = arr[y, x]
            new = 255.0 if old >= 128.0 else 0.0
            out[y, x] = 255 if new > 0 else 0
            err = (old - new) / 8.0
            if err == 0.0:
                continue
            if x + 1 < w:
                arr[y, x + 1] += err
            if x + 2 < w:
                arr[y, x + 2] += err
            if y + 1 < h:
                if x - 1 >= 0:
                    arr[y + 1, x - 1] += err
                arr[y + 1, x] += err
                if x + 1 < w:
                    arr[y + 1, x + 1] += err
            if y + 2 < h:
                arr[y + 2, x] += err
    return out


def pack_1bit_msb(bin_arr: np.ndarray) -> bytes:
    assert bin_arr.shape == (H, W)
    bits = (bin_arr > 0).astype(np.uint8)
    return np.packbits(bits, axis=1, bitorder="big").tobytes()


def best_shift(master: np.ndarray, target: np.ndarray, region_frac: Tuple[float, float, float, float], max_shift: int = 24) -> Tuple[int, int]:
    h, w = master.shape
    x0 = max(max_shift, int(region_frac[0] * w))
    y0 = max(max_shift, int(region_frac[1] * h))
    x1 = min(w - max_shift, int(region_frac[2] * w))
    y1 = min(h - max_shift, int(region_frac[3] * h))
    if x1 - x0 < 32 or y1 - y0 < 32:
        return (0, 0)
    # Trabajar en resolucion reducida x2 para velocidad y robustez
    ref = master[y0:y1:2, x0:x1:2].astype(np.float32)
    if float((ref < 230).mean()) < 0.01:
        return (0, 0)
    best = (0, 0)
    best_err = float("inf")
    for dy in range(-max_shift, max_shift + 1, 2):
        for dx in range(-max_shift, max_shift + 1, 2):
            sub = target[y0 + dy:y1 + dy:2, x0 + dx:x1 + dx:2].astype(np.float32)
            err = float(np.mean(np.abs(ref - sub)))
            if err < best_err:
                best_err = err
                best = (dx, dy)
    # Solo aplicar si mejora significativamente sobre (0, 0)
    zero_sub = target[y0:y1:2, x0:x1:2].astype(np.float32)
    zero_err = float(np.mean(np.abs(ref - zero_sub)))
    if best_err < zero_err * 0.94:
        return best
    return (0, 0)


def apply_shift(arr: np.ndarray, dx: int, dy: int) -> np.ndarray:
    """Desplaza arr para cancelar un offset detectado (target[y+dy, x+dx] ~= master[y, x])."""
    if dx == 0 and dy == 0:
        return arr
    h, w = arr.shape
    out = np.full_like(arr, 255)
    # dst[y, x] = src[y + dy, x + dx]
    sy0 = max(0, dy)
    sx0 = max(0, dx)
    sy1 = min(h, h + dy)
    sx1 = min(w, w + dx)
    dy0 = sy0 - dy
    dx0 = sx0 - dx
    out[dy0:dy0 + (sy1 - sy0), dx0:dx0 + (sx1 - sx0)] = arr[sy0:sy1, sx0:sx1]
    return out


def build_song_pack(cfg: SongPackConfig) -> int:
    src_dir = SCENES_ROOT / f"{cfg.song_id}_src"
    out_dir = SCENES_ROOT / cfg.song_id
    out_dir.mkdir(parents=True, exist_ok=True)
    preview_path = TOOLS_DIR / f"preview_{cfg.song_id}_frames.png"

    # Cargar imagenes crudas y agrupar
    raw_by_idx: Dict[int, Image.Image] = {}
    group_master_size: Dict[str, Tuple[int, int]] = {}
    for spec in cfg.frames:
        p = find_source_image(src_dir, spec.idx)
        im = load_grayscale_on_white(p)
        if spec.group not in group_master_size:
            group_master_size[spec.group] = im.size
        elif im.size != group_master_size[spec.group]:
            im = im.resize(group_master_size[spec.group], Image.Resampling.LANCZOS)
        raw_by_idx[spec.idx] = im

    # Alinear companeros al maestro de su grupo si aplica
    aligned_arrs: Dict[int, np.ndarray] = {}
    shifts_log: Dict[int, Tuple[int, int]] = {}
    for spec in cfg.frames:
        arr = np.asarray(raw_by_idx[spec.idx], dtype=np.uint8)
        if spec.align_to is not None and spec.align_region is not None and spec.align_to in aligned_arrs:
            master_arr = aligned_arrs[spec.align_to]
            dx, dy = best_shift(master_arr, arr, spec.align_region, max_shift=24)
            if dx != 0 or dy != 0:
                arr = apply_shift(arr, dx, dy)
            shifts_log[spec.idx] = (dx, dy)
        else:
            shifts_log[spec.idx] = (0, 0)
        aligned_arrs[spec.idx] = arr

    # Calcular union_bbox por backdrop_group (+ pad=16)
    group_bboxes: Dict[str, List[int]] = {}
    groups_map: Dict[str, List[int]] = {}
    for spec in cfg.frames:
        groups_map.setdefault(spec.group, []).append(spec.idx)

    for grp, idxs in groups_map.items():
        ih, iw = aligned_arrs[idxs[0]].shape
        x0, y0, x1, y1 = iw, ih, 0, 0
        for i in idxs:
            ys, xs = np.where(aligned_arrs[i] < 235)
            if len(xs) == 0:
                continue
            x0 = min(x0, int(xs.min()))
            y0 = min(y0, int(ys.min()))
            x1 = max(x1, int(xs.max()) + 1)
            y1 = max(y1, int(ys.max()) + 1)
        pad = 16
        group_bboxes[grp] = [max(0, x0 - pad), max(0, y0 - pad), min(iw, x1 + pad), min(ih, y1 + pad)]

    # Limpiar bins previos en out_dir
    for old in out_dir.glob(f"{cfg.song_id}_*.bin"):
        old.unlink()
    for old in out_dir.glob(f"{cfg.song_id}_*_1bit.png"):
        old.unlink()

    audit_frames = []
    bin_arrays: Dict[int, np.ndarray] = {}
    prev_by_group: Dict[str, np.ndarray] = {}
    total_zlib = 0
    bad_frames = []

    print(f"\n=== BUILD SONG PACK: {cfg.song_id} ({cfg.title}) ===")
    for spec in cfg.frames:
        crop_box = tuple(group_bboxes[spec.group])
        im = Image.fromarray(aligned_arrs[spec.idx], mode="L").crop(crop_box)
        contained = ImageOps.contain(im, (W - 2 * MARGIN, H - 2 * MARGIN), method=Image.Resampling.LANCZOS)
        canvas = Image.new("L", (W, H), 255)
        canvas.paste(contained, ((W - contained.width) // 2, (H - contained.height) // 2))
        canvas = canvas.filter(ImageFilter.UnsharpMask(radius=1.0, percent=140, threshold=3))

        px = np.asarray(canvas, dtype=np.float32)
        out_f = np.empty_like(px)
        out_f[px >= cfg.white_cut] = 255.0
        out_f[px <= cfg.black_cut] = 0.0
        mid = (px > cfg.black_cut) & (px < cfg.white_cut)
        t = (px[mid] - cfg.black_cut) / max(1.0, cfg.white_cut - cfg.black_cut)
        out_f[mid] = (t ** cfg.gamma) * 255.0

        bin_arr = atkinson_dither(out_f)
        raw = pack_1bit_msb(bin_arr)
        z = zlib.compress(raw, level=9)
        total_zlib += len(z)
        ink_pct = round(float((bin_arr == 0).mean() * 100.0), 2)
        border_black = int(
            (bin_arr[:MARGIN, :] == 0).sum()
            + (bin_arr[-MARGIN:, :] == 0).sum()
            + (bin_arr[:, :MARGIN] == 0).sum()
            + (bin_arr[:, -MARGIN:] == 0).sum()
        )
        delta_pct = None
        if spec.group in prev_by_group:
            delta_pct = round(float((bin_arr != prev_by_group[spec.group]).mean() * 100.0), 2)
        prev_by_group[spec.group] = bin_arr
        bin_arrays[spec.idx] = bin_arr

        fname = f"{cfg.song_id}_{spec.idx:02d}.bin"
        pname = f"{cfg.song_id}_{spec.idx:02d}_1bit.png"
        (out_dir / fname).write_bytes(raw)
        Image.fromarray(bin_arr, mode="L").convert("1").save(out_dir / pname)

        ok = (len(z) <= 4096) and (6.0 <= ink_pct <= 24.0) and (border_black == 0)
        if not ok:
            bad_frames.append((spec.idx, len(z), ink_pct, border_black))

        dx, dy = shifts_log[spec.idx]
        d_str = f"d={delta_pct:4.1f}%" if delta_pct is not None else "base  "
        print(
            f"  [{'OK' if ok else 'WARN'}] {fname} [{spec.group:16s}] "
            f"ink={ink_pct:4.1f}% z={len(z):4d}B {d_str} bdr={border_black} sh=({dx:+d},{dy:+d}) | {spec.desc}"
        )

        audit_frames.append({
            "index": spec.idx,
            "file": fname,
            "preview_png": pname,
            "backdrop_group": spec.group,
            "description": spec.desc,
            "union_bbox": group_bboxes[spec.group],
            "shift_px": [dx, dy],
            "raw_bytes": len(raw),
            "zlib_bytes": len(z),
            "ink_pct": ink_pct,
            "delta_pct": delta_pct,
            "border_black_px": border_black,
            "pass_4096": len(z) <= 4096,
        })

    # Hoja de contacto 4x2 @ 2x
    scale = 2
    cols, rows = 4, 2
    cell_w = W * scale + 20
    cell_h = H * scale + 60
    sheet_w = cols * cell_w + 20
    sheet_h = rows * cell_h + 68
    sheet = Image.new("RGB", (sheet_w, sheet_h), (242, 242, 238))
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 14), f"{cfg.title} ({cfg.song_id}) - PREVIEW 1-BIT ATKINSON (200x128 @ 2x)", fill=(17, 17, 17))
    draw.text(
        (20, 34),
        f"{len(audit_frames)} frames | Total zlib9: {total_zlib} B ({total_zlib/1024:.2f} KB) | "
        f"black={cfg.black_cut:.0f} white={cfg.white_cut:.0f} gamma={cfg.gamma:.2f}",
        fill=(60, 60, 60),
    )

    for i, item in enumerate(audit_frames):
        r, c = divmod(i, cols)
        x0 = 20 + c * cell_w
        y0 = 64 + r * cell_h
        draw.rectangle([x0 - 2, y0 - 2, x0 + W * scale + 1, y0 + H * scale + 1], outline=(40, 40, 40), width=2)
        arr = bin_arrays[item["index"]]
        rgb = np.where(
            arr[:, :, None] > 0,
            np.array([234, 234, 229], dtype=np.uint8),
            np.array([17, 17, 17], dtype=np.uint8),
        )
        tile = Image.fromarray(rgb, mode="RGB").resize((W * scale, H * scale), Image.Resampling.NEAREST)
        sheet.paste(tile, (x0, y0))
        d_str = f"d={item['delta_pct']:.1f}%" if item["delta_pct"] is not None else "base"
        draw.text((x0, y0 + H * scale + 6), f"{cfg.song_id}_{item['index']:02d} [{item['backdrop_group']}]", fill=(17, 17, 17))
        draw.text((x0, y0 + H * scale + 22), f"z={item['zlib_bytes']}B | ink={item['ink_pct']:.1f}% | {d_str} | bdr={item['border_black_px']}", fill=(70, 70, 70))
        draw.text((x0, y0 + H * scale + 38), item["description"], fill=(90, 90, 90))

    sheet.save(preview_path)

    audit = {
        "song_id": cfg.song_id,
        "panel": "Waveshare ESP32-S3-ePaper-1.54 V2 (SSD1681 200x200, canvas 200x128)",
        "pipeline": {
            "black_cut": cfg.black_cut,
            "white_cut": cfg.white_cut,
            "gamma": cfg.gamma,
            "dither": "Atkinson",
            "margin_px": MARGIN,
        },
        "frame_count": len(audit_frames),
        "total_zlib_bytes": total_zlib,
        "max_zlib_bytes": max(f["zlib_bytes"] for f in audit_frames),
        "all_pass_4096": all(f["pass_4096"] for f in audit_frames),
        "frames": audit_frames,
    }
    (out_dir / "frame_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] Preview: {preview_path} | Total zlib9 = {total_zlib} B ({total_zlib/1024:.2f} KB)")
    if bad_frames:
        print(f"[WARN] Frames fuera de umbral (idx, z, ink, bdr): {bad_frames}")
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Build 1-bit Atkinson song packs")
    parser.add_argument("--song", choices=list(SONG_PACKS.keys()), help="Cancion a construir")
    parser.add_argument("--all", action="store_true", help="Construir las 5 canciones")
    args = parser.parse_args()

    if not args.song and not args.all:
        parser.error("Indica --song <id> o --all")

    targets = list(SONG_PACKS.keys()) if args.all else [args.song]
    rc = 0
    for sid in targets:
        rc |= build_song_pack(SONG_PACKS[sid])
    return rc


if __name__ == "__main__":
    sys.exit(main())
