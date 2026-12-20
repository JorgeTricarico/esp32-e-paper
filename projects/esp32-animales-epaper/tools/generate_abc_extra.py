#!/usr/bin/env python3
"""
Genera y empaqueta los recursos extra para mostrar 3 dibujos animados por cada una
de las 27 letras del Abecedario (81 ejemplos totales, TODOS con Frame A -> Frame B):
  - 42 sprites ilustrados nuevos (A+B) + 12 animales reutilizados sin burbuja (A+B)
    en assets/abc_extra_sprites/<id>_a.png y <id>_b.png.
  - Cada slot se empaqueta como 1 bloque zlib nivel 9 de 5.196 B:
      Frame A (2048 B) + Frame B (2048 B) + Banner 200x44 (1100 B)
    descomprimido en vivo por tinfl_decompress() en ROM ESP32-S3 (0 B codigo Flash).
  - 54 frases completas gTTS es-419 IMA-ADPCM 4-bit en data/abc/extra_phrases.bin
    (reutilizando cache local de tempo=0.80 en tools/.abc_extra_audio_cache/).
  - Previews 1-bit reales:
      tools/preview_abc_extra_1.png / _2.png (3 dibujos por letra: #1, #2, #3)
      tools/preview_abc_extra_anim_1.png / _2.png (pares A vs B de Slots #2 y #3)

Uso:
  python tools/generate_abc_extra.py
"""

from __future__ import annotations

import hashlib
import math
import struct
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import wave
import zlib
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import abc_extra_catalog as cat  # noqa: E402
import generate_abc_graphics as gag  # noqa: E402
import generate_graphics as gg  # noqa: E402
import prepare_abc_extra_sfx as esfx  # noqa: E402
import prepare_abc_sfx as sfx  # noqa: E402
import prepare_letters as pl  # noqa: E402

ROOT_DIR = TOOLS_DIR.parent
SRC_SPRITES_DIR = ROOT_DIR / "assets" / "abc_extra_sprites"
CACHE_AUDIO_DIR = TOOLS_DIR / ".abc_extra_audio_cache"
OUT_PHRASES_BIN = ROOT_DIR / "data" / "abc" / "extra_phrases.bin"
OUT_HEADER = ROOT_DIR / "src" / "assets" / "abc_extra.h"
OUT_PREVIEW_1 = TOOLS_DIR / "preview_abc_extra_1.png"
OUT_PREVIEW_2 = TOOLS_DIR / "preview_abc_extra_2.png"
OUT_ANIM_1 = TOOLS_DIR / "preview_abc_extra_anim_1.png"
OUT_ANIM_2 = TOOLS_DIR / "preview_abc_extra_anim_2.png"

EXTRA_PHRASE_RATE = 8000  # 4000 B/s ADPCM para mantener data/ < 3835 KB con voz pausada
EXTRA_PHRASE_TEMPO = 0.80
TARGET_PEAK = int(32767 * (10 ** (-1.0 / 20.0)))

SPR_W = gag.ABC_ZONE2B_W  # 128
SPR_H = gag.ABC_ZONE2B_H  # 128
SPR_BYTES = (SPR_W * SPR_H) // 8  # 2048 B
NAME_BYTES = (gg.ZONE3_W * gg.ZONE3_H) // 8  # 1100 B
PACK_BYTES = SPR_BYTES * 2 + NAME_BYTES  # 5196 B

ANIMAL_INDEX_BY_ID: Dict[str, int] = {aid: i for i, (aid, _, _) in enumerate(gg.ANIMALS)}


def load_extra_sprite_pair_1bit(item_id: str, is_reused_animal: bool) -> Tuple[Image.Image, Image.Image]:
    pa = SRC_SPRITES_DIR / f"{item_id}_a.png"
    pb = SRC_SPRITES_DIR / f"{item_id}_b.png"
    if not pa.exists() or not pb.exists():
        raise FileNotFoundError(
            f"Faltan frames extra {pa} / {pb}. Ejecuta generate_abc_extra_reused.py y compose_abc_extra_sprites.py"
        )
    with Image.open(pa) as ima:
        ga = ima.convert("L").copy()
    with Image.open(pb) as imb:
        gb = imb.convert("L").copy()

    if is_reused_animal and ga.size == (SPR_W, SPR_H) and gb.size == (SPR_W, SPR_H):
        return gg.threshold_1bit(ga, cutoff=168), gg.threshold_1bit(gb, cutoff=168)

    # Bounding box UNION entre Frame A y Frame B para 0% salto de escala
    ba = ga.point(lambda v: 255 if v < 225 else 0, mode="L").getbbox()
    bb = gb.point(lambda v: 255 if v < 225 else 0, mode="L").getbbox()
    if ba is None or bb is None:
        raise ValueError(f"Alguno de los frames esta vacio en {item_id}")
    pad = 8
    ux0 = max(0, min(ba[0], bb[0]) - pad)
    uy0 = max(0, min(ba[1], bb[1]) - pad)
    ux1 = min(ga.width, max(ba[2], bb[2]) + pad)
    uy1 = min(ga.height, max(ba[3], bb[3]) + pad)
    uw, uh = max(1, ux1 - ux0), max(1, uy1 - uy0)
    scale = min((SPR_W - 10) / float(uw), (SPR_H - 10) / float(uh))
    nw = max(1, int(round(uw * scale)))
    nh = max(1, int(round(uh * scale)))
    ox = (SPR_W - nw) // 2
    oy = (SPR_H - nh) // 2

    out = []
    for g in (ga, gb):
        cropped = g.crop((ux0, uy0, ux1, uy1))
        resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("L", (SPR_W, SPR_H), gg.WHITE)
        canvas.paste(resized, (ox, oy))
        out.append(gg.threshold_1bit(canvas, cutoff=170))
    return out[0], out[1]


def synthesize_cached_adpcm(ffmpeg: str, item_id: str, text: str, sample_rate: int) -> Tuple[bytes, int, float]:
    CACHE_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    sig = hashlib.md5(f"{sample_rate}|{EXTRA_PHRASE_TEMPO}|{text}".encode("utf-8")).hexdigest()[:10]
    cache_file = CACHE_AUDIO_DIR / f"{item_id}_{sig}.adpchunk"
    if cache_file.exists():
        raw = cache_file.read_bytes()
        sc, rms_int = struct.unpack("<II", raw[:8])
        return raw[8:], sc, float(rms_int)

    url = (
        "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob"
        f"&tl=es-419&q={urllib.parse.quote(text)}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    tmp_mp3 = CACHE_AUDIO_DIR / f"_tmp_{item_id}.mp3"
    tmp_wav = CACHE_AUDIO_DIR / f"_tmp_{item_id}.wav"

    try:
        mp3_bytes = None
        last_err = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    mp3_bytes = r.read()
                if mp3_bytes:
                    break
            except Exception as exc:
                last_err = exc
                time.sleep(1.0 + attempt * 0.8)
        if not mp3_bytes:
            raise RuntimeError(f"gTTS fallo para {item_id} ('{text}'): {last_err}")
        tmp_mp3.write_bytes(mp3_bytes)
        time.sleep(0.06)
        filters = [
            "highpass=f=90",
            "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.025:start_threshold=-54dB",
            "areverse",
            "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.03:start_threshold=-50dB",
            "areverse",
            "afade=t=in:st=0:d=0.005",
            f"atempo={EXTRA_PHRASE_TEMPO:.2f}",
            "acompressor=threshold=-20dB:ratio=4:attack=5:release=70:makeup=5dB",
            "apad=pad_dur=0.06",
        ]
        subprocess.run(
            [ffmpeg, "-y", "-i", str(tmp_mp3), "-af", ",".join(filters),
             "-ar", str(sample_rate), "-ac", "1", "-sample_fmt", "s16", str(tmp_wav)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
        )
        with wave.open(str(tmp_wav), "rb") as wf:
            pcm = list(struct.unpack(f"<{wf.getnframes()}h", wf.readframes(wf.getnframes())))
        pk = max((abs(s) for s in pcm), default=0)
        if pk > 0:
            sc_f = TARGET_PEAK / float(pk)
            pcm = [max(-32768, min(32767, int(s * sc_f))) for s in pcm]
        adpcm_bytes, sc = sfx.encode_ima_adpcm(pcm)
        dec = sfx.decode_ima_adpcm(adpcm_bytes, sc)
        rms = math.sqrt(sum(x * x for x in dec) / max(1, len(dec)))
        cache_file.write_bytes(struct.pack("<II", sc, int(round(rms))) + adpcm_bytes)
        return adpcm_bytes, sc, rms
    finally:
        tmp_mp3.unlink(missing_ok=True)
        tmp_wav.unlink(missing_ok=True)


def compose_slot_preview(
    letter_glyph: str,
    badge: Image.Image,
    spr: Image.Image,
    name_bmp: Image.Image,
    slot: int,
) -> Image.Image:
    scr, d = gg.new_canvas(gg.EPD_W, gg.EPD_H)
    d.text((6, 4), f"{letter_glyph if letter_glyph != '~' else 'Ñ'} #{slot + 1}/3", fill=gg.BLACK)
    d.line([(0, 20), (gg.EPD_W - 1, 20)], fill=gg.BLACK, width=1)
    scr.paste(badge, (gag.ABC_ZONE2A_X, gag.ABC_ZONE2A_Y))
    for i, cx in enumerate((22, 36, 50)):
        if i == slot:
            d.ellipse([cx - 3, 139, cx + 3, 145], fill=gg.BLACK)
        else:
            d.ellipse([cx - 2, 140, cx + 2, 144], fill=gg.WHITE, outline=gg.BLACK, width=1)
    scr.paste(spr, (gag.ABC_ZONE2B_X, gag.ABC_ZONE2B_Y))
    d.line([(16, 154), (183, 154)], fill=gg.BLACK, width=1)
    scr.paste(name_bmp, (0, gg.ZONE3_Y))
    return scr


def build_extra_preview_sheet(rows: List[Tuple[str, Image.Image, Image.Image, Image.Image]], out_path: Path) -> None:
    pad = 8
    cell_w = 204
    cell_h = 206
    sheet = Image.new("RGB", (3 * cell_w + pad, len(rows) * cell_h + pad), (235, 235, 235))
    d = ImageDraw.Draw(sheet)
    for r, (_, s0, s1, s2) in enumerate(rows):
        y = pad + r * cell_h
        for c_idx, img in enumerate((s0, s1, s2)):
            x = pad + c_idx * cell_w
            sheet.paste(img.convert("RGB"), (x, y))
            d.rectangle([x - 1, y - 1, x + 200, y + 200], outline=(80, 80, 80), width=1)
    sheet.save(out_path)


def build_anim_preview_sheet(
    pairs: List[Tuple[str, Image.Image, Image.Image, float, float]],
    out_path: Path,
) -> None:
    """Hoja A vs B (2 pares por fila = 4 sprites de 128x128 por fila)."""
    pad = 8
    cell_w = 132
    pair_w = cell_w * 2 + 10
    row_h = 152
    cols = 2
    rows_n = (len(pairs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * pair_w + pad, rows_n * row_h + pad), (238, 238, 238))
    d = ImageDraw.Draw(sheet)
    for idx, (label, fa, fb, ink_pct, diff_pct) in enumerate(pairs):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * pair_w
        y0 = pad + r * row_h
        d.text((x0 + 2, y0 + 2), f"{label}  (ink={ink_pct:.1f}%  dAB={diff_pct:.1f}%)", fill=(20, 20, 20))
        sheet.paste(fa.convert("RGB"), (x0, y0 + 18))
        d.rectangle([x0 - 1, y0 + 17, x0 + 128, y0 + 146], outline=(80, 80, 80), width=1)
        sheet.paste(fb.convert("RGB"), (x0 + cell_w, y0 + 18))
        d.rectangle([x0 + cell_w - 1, y0 + 17, x0 + cell_w + 128, y0 + 146], outline=(20, 120, 20), width=1)
    sheet.save(out_path)


def measure_total_data_blocks_kb() -> float:
    blk = 0
    for f in (ROOT_DIR / "data").rglob("*"):
        if f.is_file():
            sz = f.stat().st_size
            blk += ((sz + 4095) // 4096) * 4096
    return blk / 1024.0


def main() -> int:
    ffmpeg = pl.find_real_ffmpeg()
    if not ffmpeg:
        print("[ERR] No se encontro ffmpeg real.")
        return 1

    assert len(cat.ABC_EXTRA_BY_LETTER) == len(gag.ABC_ITEMS) == 27

    z_blob = bytearray()
    audio_blob = bytearray()
    matrix_entries: List[List[str]] = []
    preview_rows: List[Tuple[str, Image.Image, Image.Image, Image.Image]] = []
    anim_pairs: List[Tuple[str, Image.Image, Image.Image, float, float]] = []

    sample_rate = EXTRA_PHRASE_RATE
    # Reutilizar audio ya cacheado a 8200 Hz si existe y cabe bajo 3835 KB
    for attempt_rate in (8200, 8000):
        sample_rate = attempt_rate
        z_blob.clear()
        audio_blob.clear()
        matrix_entries.clear()
        preview_rows.clear()
        anim_pairs.clear()

        for abc_idx, (base_item, extra_tuple) in enumerate(zip(gag.ABC_ITEMS, cat.ABC_EXTRA_BY_LETTER)):
            base_id, letter_glyph, base_word, _, base_reused = base_item
            cat_glyph, slot1, slot2 = extra_tuple
            assert letter_glyph == cat_glyph, f"Desalineado {letter_glyph} vs {cat_glyph}"

            badge = gag.render_badge_bitmap(letter_glyph)
            base_spr_a, _ = gag.load_abc_sprite_pair(base_id, letter_glyph, abc_idx, reused=base_reused)
            base_name_bmp, _ = gg.render_name_bitmap(base_word)
            scr0 = compose_slot_preview(letter_glyph, badge, base_spr_a, base_name_bmp, 0)

            slot_screens: List[Image.Image] = [scr0]
            row_c: List[str] = []
            disp_l = "Ñ" if letter_glyph == "~" else letter_glyph

            for slot_idx, entry in enumerate((slot1, slot2), start=1):
                eid = str(entry["id"])
                eword = str(entry["word"])
                ephrase = str(entry["phrase"])
                reused = entry["reused"]

                adp_bytes, sc_audio, _ = synthesize_cached_adpcm(ffmpeg, eid, ephrase, sample_rate)
                audio_off = len(audio_blob)
                audio_blob.extend(adp_bytes)

                aidx = ANIMAL_INDEX_BY_ID[reused] if reused is not None else -1
                spr_a, spr_b = load_extra_sprite_pair_1bit(eid, is_reused_animal=(reused is not None))
                raw_a = gg.pack_1bit(spr_a)
                raw_b = gg.pack_1bit(spr_b)
                assert len(raw_a) == SPR_BYTES and len(raw_b) == SPR_BYTES
                assert raw_a != raw_b, f"Sin animacion A!=B en {eid}"

                name_img, lboxes = gg.render_name_bitmap(eword)
                raw_name = gg.pack_1bit(name_img)
                assert len(raw_name) == NAME_BYTES

                pack_raw = raw_a + raw_b + raw_name
                assert len(pack_raw) == PACK_BYTES
                z_chunk = zlib.compress(pack_raw, level=9)
                assert zlib.decompress(z_chunk) == pack_raw
                gfx_off = len(z_blob)
                z_blob.extend(z_chunk)

                da = list(spr_a.get_flattened_data())
                db = list(spr_b.get_flattened_data())
                ink_pct = 100.0 * sum(1 for x in da if x == 0) / float(len(da))
                diff_pct = 100.0 * sum(1 for x, y in zip(da, db) if x != y) / float(len(da))
                anim_pairs.append((f"{disp_l}#{slot_idx + 1} {eid}", spr_a, spr_b, ink_pct, diff_pct))

                slot_screens.append(compose_slot_preview(letter_glyph, badge, spr_a, name_img, slot_idx))
                sfx_kind, sfx_idx = esfx.resolve_extra_sfx(eid, reused)
                lx_vals = [str(b[0]) for b in lboxes] + ["0"] * (12 - len(lboxes))
                lw_vals = [str(b[1]) for b in lboxes] + ["0"] * (12 - len(lboxes))
                row_c.append(
                    f"        {{ {aidx}, {sfx_kind}, {sfx_idx}, {gfx_off}, {len(z_chunk)}, "
                    f"{audio_off}, {len(adp_bytes)}, {sc_audio}, "
                    f"{len(lboxes)}, {{ {', '.join(lx_vals)} }}, {{ {', '.join(lw_vals)} }} }}, // {eid}"
                )

            matrix_entries.append(row_c)
            preview_rows.append((disp_l, slot_screens[0], slot_screens[1], slot_screens[2]))

        OUT_PHRASES_BIN.parent.mkdir(parents=True, exist_ok=True)
        OUT_PHRASES_BIN.write_bytes(bytes(audio_blob))
        tot_kb = measure_total_data_blocks_kb()
        print(
            f"[INFO] rate={sample_rate} Hz -> gfx_z={len(z_blob)/1024:.1f} KB (54x A+B+Banner), "
            f"extra_phrases.bin={len(audio_blob)/1024:.1f} KB, "
            f"total data/ 4K-blocks={tot_kb:.1f} KB / 3968.0 KB",
            flush=True,
        )
        if tot_kb < 3835.0:
            break

    build_extra_preview_sheet(preview_rows[:14], OUT_PREVIEW_1)
    build_extra_preview_sheet(preview_rows[14:], OUT_PREVIEW_2)
    build_anim_preview_sheet(anim_pairs[:26], OUT_ANIM_1)
    build_anim_preview_sheet(anim_pairs[26:], OUT_ANIM_2)

    rows_str = []
    for rc in matrix_entries:
        rows_str.append(f"    {{\n{rc[0]}\n{rc[1]}\n    }},")

    header = f"""#ifndef ABC_EXTRA_H
#define ABC_EXTRA_H

// ==============================================================================
// ARCHIVO GENERADO AUTOMATICAMENTE POR tools/generate_abc_extra.py
// Slots 1 y 2 adicionales para cada una de las 27 letras (3 dibujos animados por letra).
// Cada slot comprime (Frame A + Frame B + Banner) = 5196 B en zlib nivel 9
// ({len(z_blob) / 1024:.1f} KB en PROGMEM, descomprimido en vivo via ROM ESP32-S3 miniz).
// ==============================================================================

#include <stdint.h>
#ifdef ARDUINO
#include <pgmspace.h>
#else
#ifndef PROGMEM
#define PROGMEM
#endif
#endif

#define ABC_SLOTS_PER_LETTER  3
#define ABC_EXTRA_PHRASE_RATE {sample_rate}
#define ABC_EXTRA_PHRASE_PATH "/abc/extra_phrases.bin"
#define ABC_EXTRA_PACK_BYTES  {PACK_BYTES}

typedef enum : uint8_t {{
    ABC_EXTRA_SFX_ANIMAL = 0,
    ABC_EXTRA_SFX_BASE   = 1,
    ABC_EXTRA_SFX_EXTRA  = 2,
}} AbcExtraSfxKind;

typedef struct {{
    int8_t animal_idx;       // >= 0 si reusa animal de ANIMALS[], -1 si es nuevo
    uint8_t sfx_kind;        // AbcExtraSfxKind
    uint8_t sfx_idx;         // Indice en ANIMALS[], ABC_SFX[] o ABC_EXTRA_SFX[]
    uint32_t gfx_off;        // Offset de bloque zlib (Frame A + Frame B + Banner)
    uint16_t gfx_len;        // Longitud comprimida del bloque zlib
    uint32_t audio_off;      // Offset IMA-ADPCM en ABC_EXTRA_PHRASE_PATH
    uint16_t audio_len;      // Bytes IMA-ADPCM en el slice
    uint32_t audio_samples;  // Muestras PCM del slice
    uint8_t letter_count;
    uint8_t letter_x[12];
    uint8_t letter_w[12];
}} AbcExtraItem;

{gg.format_c_array("gfx_abc_extra_z", bytes(z_blob))}

static const AbcExtraItem ABC_EXTRA[27][2] = {{
{chr(10).join(rows_str)}
}};

#endif // ABC_EXTRA_H
"""
    OUT_HEADER.parent.mkdir(parents=True, exist_ok=True)
    OUT_HEADER.write_text(header, encoding="utf-8")
    print(f"[OK] {OUT_HEADER} generado (zlib PROGMEM = {len(z_blob) / 1024:.1f} KB)")
    print(f"[OK] Previews: {OUT_PREVIEW_1}, {OUT_PREVIEW_2}, {OUT_ANIM_1}, {OUT_ANIM_2}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
