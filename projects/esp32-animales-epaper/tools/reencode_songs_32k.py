#!/usr/bin/env python3
"""
Re-encodea los 8 MP3 existentes (40 kbps -> 32 kbps CBR 16 kHz mono) desde los
WAV lossless en tools/songs_preview/<id>_v.wav para liberar espacio en LittleFS
antes de sumar frames animados a las 5 canciones restantes.

Uso:
  python tools/reencode_songs_32k.py
"""

from __future__ import annotations

import json
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Dict, Any, List

import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

import prepare_letters as pl  # noqa: E402

PREVIEW_DIR = TOOLS_DIR / "songs_preview"
OUT_DIR = ROOT_DIR / "data" / "songs"
MANIFEST_PATH = TOOLS_DIR / "song_lyrics_manifest.json"

SONGS_TO_REENCODE: List[str] = [
    "lechuza",
    "golpeteo",
    "boton",
    "cucu",
    "barquito",
    "tapita",
    "sol",
    "luna_cansada",
]


def data_block_bytes(data_dir: Path) -> int:
    total = 0
    for f in data_dir.rglob("*"):
        if f.is_file():
            sz = f.stat().st_size
            total += ((sz + 4095) // 4096) * 4096
    return total


def analyze_mp3(ffmpeg: str, mp3_path: Path) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        wav_p = Path(td) / "check.wav"
        subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", str(mp3_path),
             "-ac", "1", "-ar", "16000", "-f", "wav", str(wav_p)],
            check=True,
        )
        with wave.open(str(wav_p), "rb") as wf:
            sr = wf.getframerate()
            n = wf.getnframes()
            raw = wf.readframes(n)
    samples = struct.unpack(f"<{n}h", raw)
    arr = np.array(samples, dtype=np.float64)
    dur = n / float(sr)
    peak = int(np.max(np.abs(arr)))
    rms = float(np.sqrt(np.mean(arr * arr)))
    tail = arr[-int(0.20 * sr):]
    rms_tail = float(np.sqrt(np.mean(tail * tail)))
    spec = np.abs(np.fft.rfft(arr[:min(len(arr), sr * 10)])) ** 2
    freqs = np.fft.rfftfreq(min(len(arr), sr * 10), 1.0 / sr)
    low_pct = 100.0 * float(np.sum(spec[freqs < 300])) / max(float(np.sum(spec)), 1e-9)
    return {
        "dur": dur,
        "peak": peak,
        "rms": rms,
        "rms_tail": rms_tail,
        "low_pct": low_pct,
    }


def main() -> int:
    ffmpeg = pl.find_real_ffmpeg()
    if not ffmpeg:
        print("[ERR] No se encontro ffmpeg real (no usar stub).")
        return 1
    print(f"[INFO] Usando ffmpeg: {ffmpeg}")

    before_blocks = data_block_bytes(ROOT_DIR / "data")
    print(f"[INFO] data/ ANTES: {before_blocks / 1024:.1f} KB en bloques 4K")

    manifest: List[Dict[str, Any]] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_id = {m["id"]: m for m in manifest}

    failures = []
    saved_raw = 0
    for sid in SONGS_TO_REENCODE:
        wav_path = PREVIEW_DIR / f"{sid}_v.wav"
        mp3_path = OUT_DIR / f"{sid}_v.mp3"
        if not wav_path.exists():
            print(f"[ERR] Falta fuente lossless: {wav_path}")
            return 1
        old_sz = mp3_path.stat().st_size if mp3_path.exists() else 0

        subprocess.run(
            [
                ffmpeg, "-y", "-loglevel", "error",
                "-i", str(wav_path),
                "-ac", "1", "-ar", "16000",
                "-c:a", "libmp3lame", "-b:a", "32k",
                "-compression_level", "0",
                "-write_xing", "0", "-id3v2_version", "0",
                str(mp3_path),
            ],
            check=True,
        )
        new_sz = mp3_path.stat().st_size
        saved_raw += (old_sz - new_sz)
        stats = analyze_mp3(ffmpeg, mp3_path)

        ok = (
            50.0 <= stats["dur"] <= 275.0
            and 10000 < stats["peak"] <= 26500
            and 2200 <= stats["rms"] <= 4800
            and stats["rms_tail"] < 400.0
            and stats["low_pct"] < 20.0
        )
        tag = "OK" if ok else "FAIL"
        print(
            f"  [{tag}] {sid:12s}: {old_sz/1024:6.1f} -> {new_sz/1024:6.1f} KB "
            f"| dur={stats['dur']:6.2f}s peak={stats['peak']:5d} rms={stats['rms']:6.1f} "
            f"tail={stats['rms_tail']:5.1f} low={stats['low_pct']:5.2f}%"
        )
        if not ok:
            failures.append((sid, stats))

        if sid in by_id:
            by_id[sid]["mp3_bytes"] = new_sz
            by_id[sid]["rms"] = int(round(stats["rms"]))
            by_id[sid]["peak"] = int(stats["peak"])
            by_id[sid]["low_pct"] = round(stats["low_pct"], 2)

    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    after_blocks = data_block_bytes(ROOT_DIR / "data")
    print(f"[INFO] Ahorro neto bytes: {saved_raw / 1024:.1f} KB")
    print(f"[INFO] data/ DESPUES: {after_blocks / 1024:.1f} KB en bloques 4K (ahorro {(before_blocks - after_blocks)/1024:.1f} KB)")
    if failures:
        print(f"[ERR] Fallaron validaciones en: {[f[0] for f in failures]}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
