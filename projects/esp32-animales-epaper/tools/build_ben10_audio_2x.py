#!/usr/bin/env python3
"""
Genera data/songs/ben10_v.mp3 con la intro latina clasica de Ben 10 repetida 2 veces
(~110.25 s, 32 kbps CBR 16 kHz mono, sin Xing ni ID3) desde tools/.song_cache/ben10_raw.webm.

Valida los 5 umbrales de test_assets_and_firmware.py:
  - dur in [50.0, 275.0]
  - 10000 < peak <= 26500
  - 2200 <= rms <= 4800
  - rms_tail < 400.0 (ultimos 0.20 s)
  - low_pct < 20.0 (< 300 Hz en primeros 10 s)

Uso:
  python tools/build_ben10_audio_2x.py
"""

from __future__ import annotations

import json
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

import prepare_letters as pl  # noqa: E402

SRC_WEBM = TOOLS_DIR / ".song_cache" / "ben10_raw.webm"
OUT_MP3 = ROOT_DIR / "data" / "songs" / "ben10_v.mp3"
STATS_PATH = TOOLS_DIR / ".song_cache" / "ben10_2x_stats.json"


def analyze_mp3(ffmpeg: str, mp3_path: Path) -> dict:
    with tempfile.TemporaryDirectory() as td:
        wav_p = Path(td) / "check.wav"
        subprocess.run(
            [
                ffmpeg, "-y", "-loglevel", "error",
                "-i", str(mp3_path),
                "-ac", "1", "-ar", "16000", "-f", "wav", str(wav_p),
            ],
            check=True,
        )
        with wave.open(str(wav_p), "rb") as wf:
            sr = wf.getframerate()
            n = wf.getnframes()
            raw = wf.readframes(n)
    arr = np.array(struct.unpack(f"<{n}h", raw), dtype=np.float64)
    dur = n / float(sr)
    peak = int(np.max(np.abs(arr)))
    rms = float(np.sqrt(np.mean(arr * arr)))
    tail = arr[-int(0.20 * sr):]
    rms_tail = float(np.sqrt(np.mean(tail * tail)))
    spec = np.abs(np.fft.rfft(arr[:min(len(arr), sr * 10)])) ** 2
    freqs = np.fft.rfftfreq(min(len(arr), sr * 10), 1.0 / sr)
    low_pct = 100.0 * float(np.sum(spec[freqs < 300])) / max(float(np.sum(spec)), 1e-9)
    return {
        "mp3_bytes": mp3_path.stat().st_size,
        "duration_sec": round(dur, 2),
        "peak": peak,
        "rms": round(rms, 1),
        "rms_tail": round(rms_tail, 1),
        "low_pct": round(low_pct, 2),
    }


def main() -> int:
    ffmpeg = pl.find_real_ffmpeg()
    if not ffmpeg:
        print("[ERR] No se encontro ffmpeg real.")
        return 1
    if not SRC_WEBM.exists():
        print(f"[ERR] Falta fuente {SRC_WEBM}")
        return 1

    base_eq = "highpass=f=280,lowpass=f=6800,volume=-0.5dB,alimiter=limit=0.58:level=disabled"
    fc = (
        f"[0:a]{base_eq},atrim=start=5.70:duration=55.00,asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.06,afade=t=out:st=54.70:d=0.30[a1];"
        f"[0:a]{base_eq},atrim=start=5.70:duration=55.00,asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.08,afade=t=out:st=54.50:d=0.50,apad=pad_dur=0.25[a2];"
        f"[a1][a2]concat=n=2:v=0:a=1[out]"
    )

    OUT_MP3.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg, "-y", "-loglevel", "error",
            "-i", str(SRC_WEBM),
            "-filter_complex", fc,
            "-map", "[out]",
            "-ac", "1", "-ar", "16000",
            "-c:a", "libmp3lame", "-b:a", "32k",
            "-compression_level", "0",
            "-write_xing", "0", "-id3v2_version", "0",
            str(OUT_MP3),
        ],
        check=True,
    )

    stats = analyze_mp3(ffmpeg, OUT_MP3)
    STATS_PATH.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    ok = (
        50.0 <= stats["duration_sec"] <= 275.0
        and 10000 < stats["peak"] <= 26500
        and 2200 <= stats["rms"] <= 4800
        and stats["rms_tail"] < 400.0
        and stats["low_pct"] < 20.0
    )
    print(f"[{'OK' if ok else 'FAIL'}] {OUT_MP3.name}: {stats}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
