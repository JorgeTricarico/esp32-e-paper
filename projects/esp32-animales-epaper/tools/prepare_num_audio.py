#!/usr/bin/env python3
"""
Generador de audios del Modo Numeros (1 al 30 + "Modo numeros") en voz unica
Google TTS es-419, comprimidos en archivos ADP1 (IMA-ADPCM 4-bit @ 16 kHz)
en data/nums/ para LittleFS (libera ~133 KB de app0 y mejora claridad de voz).

Uso:
  python tools/prepare_num_audio.py
"""

from __future__ import annotations

import math
import struct
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path
from typing import List, Tuple

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import compress_littlefs_adpcm as cla  # noqa: E402
import prepare_abc_sfx as sfx  # noqa: E402
import prepare_letters as pl  # noqa: E402

NUM_SAMPLE_RATE = 16000
NUM_TEMPO = 0.96
TARGET_PEAK = int(32767 * (10 ** (-1.0 / 20.0)))

ROOT_DIR = TOOLS_DIR.parent
OUT_DATA_DIR = ROOT_DIR / "data" / "nums"
OUT_PREVIEW_DIR = TOOLS_DIR / "num_audio_preview"
LEGACY_HEADER = ROOT_DIR / "src" / "assets" / "num_audio.h"

NUM_SPOKEN_ITEMS: List[Tuple[str, str]] = [
    ("1", "Uno."),
    ("2", "Dos."),
    ("3", "Tres."),
    ("4", "Cuatro."),
    ("5", "Cinco."),
    ("6", "Seis."),
    ("7", "Siete."),
    ("8", "Ocho."),
    ("9", "Nueve."),
    ("10", "Diez."),
    ("11", "Once."),
    ("12", "Doce."),
    ("13", "Trece."),
    ("14", "Catorce."),
    ("15", "Quince."),
    ("16", "Dieciséis."),
    ("17", "Diecisiete."),
    ("18", "Dieciocho."),
    ("19", "Diecinueve."),
    ("20", "Veinte."),
    ("21", "Veintiuno."),
    ("22", "Veintidós."),
    ("23", "Veintitrés."),
    ("24", "Veinticuatro."),
    ("25", "Veinticinco."),
    ("26", "Veintiséis."),
    ("27", "Veintisiete."),
    ("28", "Veintiocho."),
    ("29", "Veintinueve."),
    ("30", "Treinta."),
]


def synthesize_12k(ffmpeg: str, text: str, tmp_base: Path) -> List[int]:
    url = (
        "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob"
        f"&tl=es-419&q={urllib.parse.quote(text)}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    tmp_mp3 = tmp_base.with_suffix(".gtts.mp3")
    tmp_wav = tmp_base.with_suffix(".12k.wav")

    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            tmp_mp3.write_bytes(r.read())

        filters = [
            "highpass=f=85",
            "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.02:start_threshold=-54dB",
            "areverse",
            "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.025:start_threshold=-50dB",
            "areverse",
            "afade=t=in:st=0:d=0.005",
            f"atempo={NUM_TEMPO:.2f}",
            "acompressor=threshold=-20dB:ratio=4:attack=5:release=70:makeup=5dB",
            "apad=pad_dur=0.035",
        ]
        cmd = [
            ffmpeg, "-y", "-i", str(tmp_mp3),
            "-af", ",".join(filters),
            "-ar", str(NUM_SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16",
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
        wf.setframerate(NUM_SAMPLE_RATE)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def main() -> int:
    ffmpeg = pl.find_real_ffmpeg()
    if not ffmpeg:
        print("[ERR] No se encontro ffmpeg real.")
        return 1

    OUT_DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    if LEGACY_HEADER.exists():
        LEGACY_HEADER.unlink()

    total_adpcm_bytes = 0

    print(f"[TTS] Generando {len(NUM_SPOKEN_ITEMS)} numeros + splash (gtts es-419, {NUM_SAMPLE_RATE} Hz, tempo={NUM_TEMPO})...", flush=True)
    for num_id, spoken in NUM_SPOKEN_ITEMS:
        preview_wav = OUT_PREVIEW_DIR / f"num_{num_id}.wav"
        adp_path = OUT_DATA_DIR / f"{num_id}.adp"
        samples = synthesize_12k(ffmpeg, spoken, preview_wav)
        adp_size, sample_count = cla.write_adp_file(adp_path, samples, NUM_SAMPLE_RATE)
        _, _, decoded = cla.read_adp_file(adp_path)
        save_wav_12k(preview_wav, decoded)

        total_adpcm_bytes += adp_size
        dur = sample_count / float(NUM_SAMPLE_RATE)
        rms = math.sqrt(sum(x * x for x in decoded) / max(1, len(decoded)))
        print(f"  [OK] {adp_path.name:6s} <- '{spoken}' ({adp_size:5d} B ADP1, {dur:.2f}s, RMS={rms:.0f})", flush=True)

    # Splash "Modo numeros."
    splash_wav = OUT_PREVIEW_DIR / "modo_numeros.wav"
    splash_adp = OUT_DATA_DIR / "modo_numeros.adp"
    splash_samples = synthesize_12k(ffmpeg, "Modo números.", splash_wav)
    splash_sz, splash_sc = cla.write_adp_file(splash_adp, splash_samples, NUM_SAMPLE_RATE)
    _, _, splash_decoded = cla.read_adp_file(splash_adp)
    save_wav_12k(splash_wav, splash_decoded)
    total_adpcm_bytes += splash_sz
    print(f"  [OK] modo_numeros.adp <- 'Modo números.' ({splash_sz:5d} B ADP1, {splash_sc / NUM_SAMPLE_RATE:.2f}s)", flush=True)

    print(f"[OK] Generados {len(NUM_SPOKEN_ITEMS) + 1} archivos ADP1 en {OUT_DATA_DIR} ({total_adpcm_bytes / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
