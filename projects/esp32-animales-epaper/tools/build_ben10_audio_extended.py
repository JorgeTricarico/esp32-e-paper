#!/usr/bin/env python3
"""
Construye el Extended Mix musical de Ben 10 (data/songs/ben10_v.mp3, ~118.5 s,
32 kbps CBR 16 kHz mono, sin Xing ni ID3) SIN repetir la intro ni el outro:
  - Intro + Estrofa 1 (0.00 -> t_loop_start) suena UNA sola vez al comienzo.
  - Cuerpo central (t_loop_start -> t_cut_end: riff -> estrofa 2 -> puente ->
    estribillo -> "¡BEN 10!") suena 3 veces con empalme beat-locked.
  - Gran Final / Outro (t_cut_end -> 55.00) suena UNA sola vez al final real.

Uso:
  python tools/build_ben10_audio_extended.py
  python tools/build_ben10_audio_extended.py --loop-start 12.60 --cut-end 44.30
"""

from __future__ import annotations

import argparse
import json
import math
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
STATS_PATH = TOOLS_DIR / ".song_cache" / "ben10_ext_stats.json"
SR = 16000
XFADE_SEC = 0.045


def load_wav_f32(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        assert wf.getframerate() == SR and wf.getnchannels() == 1 and wf.getsampwidth() == 2
        raw = wf.readframes(wf.getnframes())
    return np.array(struct.unpack(f"<{len(raw)//2}h", raw), dtype=np.float32) / 32768.0


def save_wav_s16(path: Path, samples: np.ndarray) -> None:
    clipped = np.clip(np.round(samples * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(clipped.tobytes())


def envelope(x: np.ndarray, hop: int = 80) -> np.ndarray:
    n = len(x) // hop
    frames = x[:n * hop].reshape(n, hop)
    return np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)


def find_best_splice_points(song: np.ndarray) -> tuple[float, float]:
    """Encuentra t_loop_start en [12.10, 13.50] y t_cut_end en [43.80, 45.40]
    maximizando correlacion de envolvente (energia/beat) tras ambos '¡BEN 10!'."""
    hop = 80  # 5 ms por paso
    env = envelope(song, hop=hop)
    win = int(0.40 * SR / hop)  # ventana de 400 ms

    best_score = -1.0
    best_pair = (12.80, 44.50)

    # Muestrear paso fino (25 ms) en la envolvente para alinear exacto el ataque del riff
    ls_range = range(int(12.20 * SR / hop), int(13.60 * SR / hop), 5)
    ce_range = range(int(43.90 * SR / hop), int(45.60 * SR / hop), 5)

    for ls in ls_range:
        v1 = env[ls:ls + win]
        if len(v1) < win:
            continue
        v1n = v1 - v1.mean()
        n1 = float(np.linalg.norm(v1n)) + 1e-9
        for ce in ce_range:
            v2 = env[ce:ce + win]
            if len(v2) < win:
                continue
            v2n = v2 - v2.mean()
            n2 = float(np.linalg.norm(v2n)) + 1e-9
            corr = float(np.dot(v1n, v2n) / (n1 * n2))
            # Premiar tambien coincidencia de energia media para transicion sin salto de volumen
            lvl_sim = 1.0 - min(1.0, abs(float(v1.mean() - v2.mean())) / max(float(v1.mean()), 0.05))
            score = 0.72 * corr + 0.28 * lvl_sim
            if score > best_score:
                best_score = score
                best_pair = (ls * hop / SR, ce * hop / SR)

    print(f"[AUTO-SPLICE] best corr+lvl score={best_score:.3f} -> t_loop_start={best_pair[0]:.3f}s, t_cut_end={best_pair[1]:.3f}s")
    return best_pair


def crossfade_concat(a: np.ndarray, b: np.ndarray, xfade_n: int) -> np.ndarray:
    t = np.linspace(0.0, 1.0, xfade_n, dtype=np.float32)
    w_out = 0.5 * (1.0 + np.cos(math.pi * t))  # Hann fade out
    w_in = 0.5 * (1.0 - np.cos(math.pi * t))   # Hann fade in
    mid = a[-xfade_n:] * w_out + b[:xfade_n] * w_in
    return np.concatenate([a[:-xfade_n], mid, b[xfade_n:]])


def analyze_mp3(ffmpeg: str, mp3_path: Path) -> dict:
    with tempfile.TemporaryDirectory() as td:
        wav_p = Path(td) / "check.wav"
        subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", str(mp3_path), "-ac", "1", "-ar", str(SR), "-f", "wav", str(wav_p)],
            check=True,
        )
        with wave.open(str(wav_p), "rb") as wf:
            n = wf.getnframes()
            raw = wf.readframes(n)
    arr = np.array(struct.unpack(f"<{n}h", raw), dtype=np.float64)
    dur = n / float(SR)
    peak = int(np.max(np.abs(arr)))
    rms = float(np.sqrt(np.mean(arr * arr)))
    tail = arr[-int(0.20 * SR):]
    rms_tail = float(np.sqrt(np.mean(tail * tail)))
    spec = np.abs(np.fft.rfft(arr[:min(len(arr), SR * 10)])) ** 2
    freqs = np.fft.rfftfreq(min(len(arr), SR * 10), 1.0 / SR)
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--loop-start", type=float, default=None)
    parser.add_argument("--cut-end", type=float, default=None)
    args = parser.parse_args()

    ffmpeg = pl.find_real_ffmpeg()
    if not ffmpeg:
        print("[ERR] No se encontro ffmpeg real.")
        return 1

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        base_wav = td_p / "base.wav"
        af = (
            "atrim=start=5.70:duration=55.00,asetpts=PTS-STARTPTS,"
            "highpass=f=280,lowpass=f=6800,volume=+2.5dB,alimiter=limit=0.72:level=disabled"
        )
        subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", str(SRC_WEBM), "-af", af, "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(base_wav)],
            check=True,
        )
        song = load_wav_f32(base_wav)

        if args.loop_start is not None and args.cut_end is not None:
            t_ls, t_ce = args.loop_start, args.cut_end
            print(f"[MANUAL-SPLICE] t_loop_start={t_ls:.3f}s, t_cut_end={t_ce:.3f}s")
        else:
            t_ls, t_ce = find_best_splice_points(song)

        xfade_n = int(round(XFADE_SEC * SR))
        i_ls = int(round(t_ls * SR))
        i_ce = int(round(t_ce * SR))

        # Intro fade-in suave al principio
        seg1 = song[:i_ce].copy()
        fin_n = int(0.06 * SR)
        seg1[:fin_n] *= np.linspace(0.0, 1.0, fin_n, dtype=np.float32)

        seg2 = song[i_ls:i_ce].copy()
        seg3 = song[i_ls:].copy()
        # Fade-out limpio al final + 0.25 s de silencio
        fout_n = int(0.45 * SR)
        seg3[-fout_n:] *= np.linspace(1.0, 0.0, fout_n, dtype=np.float32)
        seg3 = np.concatenate([seg3, np.zeros(int(0.25 * SR), dtype=np.float32)])

        mixed = crossfade_concat(seg1, seg2, xfade_n)
        t_splice_1 = (len(seg1) - xfade_n) / float(SR)
        r2_delta = (i_ce - xfade_n - i_ls) / float(SR)
        mixed = crossfade_concat(mixed, seg3, xfade_n)
        t_splice_2 = t_splice_1 + (len(seg2) - xfade_n) / float(SR)
        r3_delta = 2.0 * r2_delta
        t_outro = t_splice_2 + (45.80 - t_ls)

        mix_wav = td_p / "mix.wav"
        save_wav_s16(mix_wav, mixed)

        subprocess.run(
            [
                ffmpeg, "-y", "-loglevel", "error",
                "-i", str(mix_wav),
                "-ac", "1", "-ar", str(SR),
                "-c:a", "libmp3lame", "-b:a", "32k",
                "-compression_level", "0",
                "-write_xing", "0", "-id3v2_version", "0",
                str(OUT_MP3),
            ],
            check=True,
        )

    stats = analyze_mp3(ffmpeg, OUT_MP3)
    stats.update({
        "t_loop_start": round(t_ls, 3),
        "t_cut_end": round(t_ce, 3),
        "xfade_sec": XFADE_SEC,
        "r2_delta_sec": round(r2_delta, 3),
        "r3_delta_sec": round(r3_delta, 3),
        "t_splice_1": round(t_splice_1, 3),
        "t_splice_2": round(t_splice_2, 3),
        "t_outro": round(t_outro, 3),
    })
    STATS_PATH.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")

    ok = (
        50.0 <= stats["duration_sec"] <= 275.0
        and 10000 < stats["peak"] <= 26500
        and 2200 <= stats["rms"] <= 4800
        and stats["rms_tail"] < 400.0
        and stats["low_pct"] < 20.0
    )
    print(f"[{'OK' if ok else 'FAIL'}] {OUT_MP3.name}: {json.dumps(stats)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
