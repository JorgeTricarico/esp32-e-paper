#!/usr/bin/env python3
"""
Generador de las 27 frases completas y naturales del Modo Abecedario ("Ce de casa.",
"Eme de mono.", "Eñe de ñandú.", etc.) con voz unica Google TTS es-419.

Las frases se sintetizan de corrido (sin empalmes entre archivos), se remuestrean a
12 kHz 16-bit Mono normalizado a -1 dBFS y se codifican en IMA-ADPCM 4-bit en PROGMEM
(src/assets/abc_phrases.h), dejando 0 bytes extra en LittleFS y generando previews WAV
en tools/abc_phrases_preview/<id>.wav para el Studio Web.

Uso:
  python tools/prepare_abc_phrases.py
"""

from __future__ import annotations

import math
import struct
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import wave
from pathlib import Path
from typing import List, Tuple

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import prepare_abc_sfx as sfx  # noqa: E402
import prepare_letters as pl  # noqa: E402

PHRASE_SAMPLE_RATE = 10000
PHRASE_TEMPO = 0.80
TARGET_PEAK = int(32767 * (10 ** (-1.0 / 20.0)))

ROOT_DIR = TOOLS_DIR.parent
OUT_HEADER = ROOT_DIR / "src" / "assets" / "abc_phrases.h"
OUT_PREVIEW_DIR = TOOLS_DIR / "abc_phrases_preview"

# Orden exacto 0..26 alineado 1:1 con ABC_ITEMS
ABC_PHRASE_ITEMS: List[Tuple[str, str]] = [
    ("avion", "A de avión."),
    ("barco", "Ve larga de barco."),
    ("casa", "Ce de casa."),
    ("dado", "De de dado."),
    ("elefante", "E de elefante."),
    ("foca", "Efe de foca."),
    ("gato", "Ge de gato."),
    ("helado", "Hache de helado."),
    ("isla", "I de isla."),
    ("jirafa", "Jota de jirafa."),
    ("koala", "Ka de koala."),
    ("leon", "Ele de león."),
    ("mono", "Eme de mono."),
    ("nube", "Ene de nube."),
    ("nandu", "Eñe de ñandú."),
    ("oveja", "O de oveja."),
    ("pato", "Pe de pato."),
    ("queso", "Cu de queso."),
    ("reloj", "Erre de reloj."),
    ("sol", "Ese de sol."),
    ("taza", "Te de taza."),
    ("uva", "U de uva."),
    ("vaca", "Ve corta de vaca."),
    ("waffle", "Doble ve de guafle."),
    ("xilofono", "Equis de xilofón."),
    ("yoyo", "I griega de yoyó."),
    ("zorro", "Zeta de zorro."),
]


def synthesize_phrase_12k(ffmpeg: str, text: str, tmp_base: Path) -> List[int]:
    url = (
        "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob"
        f"&tl=es-419&q={urllib.parse.quote(text)}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    tmp_mp3 = tmp_base.with_suffix(".gtts.mp3")
    tmp_wav = tmp_base.with_suffix(".12k.wav")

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
            raise RuntimeError(f"gTTS fallo para '{text}': {last_err}")
        tmp_mp3.write_bytes(mp3_bytes)
        time.sleep(0.06)

        filters = [
            "highpass=f=85",
            "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.025:start_threshold=-54dB",
            "areverse",
            "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.03:start_threshold=-50dB",
            "areverse",
            "afade=t=in:st=0:d=0.005",
            f"atempo={PHRASE_TEMPO:.2f}",
            "acompressor=threshold=-20dB:ratio=4:attack=5:release=70:makeup=5dB",
            "apad=pad_dur=0.06",
        ]
        cmd = [
            ffmpeg, "-y", "-i", str(tmp_mp3),
            "-af", ",".join(filters),
            "-ar", str(PHRASE_SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16",
            str(tmp_wav),
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        with wave.open(str(tmp_wav), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
        samples = list(struct.unpack(f"<{len(raw) // 2}h", raw))
        peak = max((abs(s) for s in samples), default=0)
        if peak > 0:
            scale = TARGET_PEAK / float(peak)
            samples = [max(-32768, min(32767, int(s * scale))) for s in samples]
        return samples
    finally:
        tmp_mp3.unlink(missing_ok=True)
        tmp_wav.unlink(missing_ok=True)


def save_wav_12k(path: Path, samples: List[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(PHRASE_SAMPLE_RATE)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def main() -> int:
    ffmpeg = pl.find_real_ffmpeg()
    if not ffmpeg:
        print("[ERR] No se encontro ffmpeg real.")
        return 1

    OUT_HEADER.parent.mkdir(parents=True, exist_ok=True)
    OUT_PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    arrays_c: List[str] = []
    entries_c: List[str] = []
    total_adpcm_bytes = 0

    print(f"[TTS] Generando 27 frases completas naturales (gtts es-419, {PHRASE_SAMPLE_RATE} Hz, tempo={PHRASE_TEMPO})...", flush=True)
    for item_id, spoken in ABC_PHRASE_ITEMS:
        preview_wav = OUT_PREVIEW_DIR / f"{item_id}.wav"
        samples = synthesize_phrase_12k(ffmpeg, spoken, preview_wav)
        adpcm_bytes, sample_count = sfx.encode_ima_adpcm(samples)
        decoded = sfx.decode_ima_adpcm(adpcm_bytes, sample_count)
        save_wav_12k(preview_wav, decoded)

        total_adpcm_bytes += len(adpcm_bytes)
        arrays_c.append(sfx.format_c_array(f"phrase_abc_{item_id}", adpcm_bytes))
        entries_c.append(
            f"    {{ phrase_abc_{item_id}, {len(adpcm_bytes)}, {sample_count} }}, // {item_id}: {spoken}"
        )
        dur = sample_count / float(PHRASE_SAMPLE_RATE)
        rms = math.sqrt(sum(x * x for x in decoded) / max(1, len(decoded)))
        print(f"  [OK] {item_id:10s} <- '{spoken}' ({len(adpcm_bytes):5d} B ADPCM, {dur:.2f}s, RMS={rms:.0f})", flush=True)

    header = f"""#ifndef ABC_PHRASES_H
#define ABC_PHRASES_H

// ==============================================================================
// ARCHIVO GENERADO AUTOMATICAMENTE POR tools/prepare_abc_phrases.py
// 27 frases completas y naturales ("Ce de casa", "Eme de mono", etc.)
// Voz unica gTTS es-419, IMA-ADPCM 4-bit ({PHRASE_SAMPLE_RATE} Hz) en PROGMEM (0 bytes LittleFS).
// ==============================================================================

#include <stdint.h>
#ifdef ARDUINO
#include <pgmspace.h>
#else
#ifndef PROGMEM
#define PROGMEM
#endif
#endif

#define ABC_PHRASE_SAMPLE_RATE {PHRASE_SAMPLE_RATE}

typedef struct {{
    const uint8_t* adpcm_data;
    uint32_t adpcm_len;
    uint32_t sample_count;
}} AbcPhraseAsset;

{chr(10).join(arrays_c)}

static const uint8_t ABC_PHRASE_COUNT = {len(ABC_PHRASE_ITEMS)};

static const AbcPhraseAsset ABC_PHRASES[ABC_PHRASE_COUNT] = {{
{chr(10).join(entries_c)}
}};

#endif // ABC_PHRASES_H
"""
    OUT_HEADER.write_text(header, encoding="utf-8")
    print(f"[OK] Generado: {OUT_HEADER} (27 frases ADPCM = {total_adpcm_bytes / 1024:.1f} KB en PROGMEM)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
