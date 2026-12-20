#!/usr/bin/env python3
"""
Generador de efectos de sonido para las 27 tarjetas del Modo Abecedario.

- Los 9 animales reutilizados apuntan directo a sus WAVs en LittleFS (/sounds/<id>.wav).
- Los 18 objetos/animales nuevos se preparan a 16 kHz 16-bit Mono (desde assets/raw_abc_sfx/<id>.*
  si existe, o por sintesis DSP limpia y reconocible para parlante 1W/8ohm), se codifican en
  IMA-ADPCM 4-bit en PROGMEM (src/assets/abc_sfx.h) y se guardan previews WAV en
  tools/abc_sfx_preview/<id>.wav para el Studio Web (0 bytes en LittleFS).

Uso:
  python tools/prepare_abc_sfx.py
"""

from __future__ import annotations

import math
import random
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SAMPLE_RATE = 16000
MAX_DURATION_SEC = 1.35
TARGET_PEAK = int(32767 * (10 ** (-1.0 / 20.0)))  # -1 dBFS (~29204)

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_ABC_DIR = ROOT_DIR / "assets" / "raw_abc_sfx"
OUT_HEADER = ROOT_DIR / "src" / "assets" / "abc_sfx.h"
OUT_PREVIEW_DIR = ROOT_DIR / "tools" / "abc_sfx_preview"

# Mismo orden exacto 0..26 que ABC_ITEMS en generate_abc_graphics.py
ABC_SFX_ORDER: List[Tuple[str, bool]] = [
    ("avion", False),
    ("barco", False),
    ("casa", False),
    ("dado", False),
    ("elefante", True),
    ("foca", False),
    ("gato", True),
    ("helado", False),
    ("isla", False),
    ("jirafa", True),
    ("koala", False),
    ("leon", True),
    ("mono", True),
    ("nube", False),
    ("nandu", False),
    ("oveja", True),
    ("pato", True),
    ("queso", False),
    ("reloj", False),
    ("sol", False),
    ("taza", False),
    ("uva", False),
    ("vaca", True),
    ("waffle", False),
    ("xilofono", False),
    ("yoyo", False),
    ("zorro", True),
]

# Tablas estandar IMA-ADPCM
IMA_INDEX_TABLE = [
    -1, -1, -1, -1, 2, 4, 6, 8,
    -1, -1, -1, -1, 2, 4, 6, 8,
]

IMA_STEP_TABLE = [
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17,
    19, 21, 23, 25, 28, 31, 34, 37, 41, 45,
    50, 55, 60, 66, 73, 80, 88, 97, 107, 118,
    130, 143, 157, 173, 190, 209, 230, 253, 279, 307,
    337, 371, 408, 449, 494, 544, 598, 658, 724, 796,
    876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066,
    2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358,
    5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899,
    15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767,
]


def encode_ima_adpcm(samples: List[int]) -> Tuple[bytes, int]:
    """Codifica PCM 16-bit a IMA-ADPCM 4-bit (low nibble primero). Retorna (bytes, sample_count)."""
    n_samples = len(samples)
    padded = list(samples)
    if len(padded) % 2 != 0:
        padded.append(0)

    predictor = 0
    step_index = 0
    out = bytearray()

    for idx in range(0, len(padded), 2):
        nibbles = [0, 0]
        for j in range(2):
            sample = max(-32768, min(32767, int(padded[idx + j])))
            step = IMA_STEP_TABLE[step_index]
            diff = sample - predictor
            nibble = 0
            if diff < 0:
                nibble = 8
                diff = -diff
            delta = step >> 3
            if diff >= step:
                nibble |= 4
                diff -= step
                delta += step
            step >>= 1
            if diff >= step:
                nibble |= 2
                diff -= step
                delta += step
            step >>= 1
            if diff >= step:
                nibble |= 1
                delta += step

            if nibble & 8:
                predictor -= delta
            else:
                predictor += delta
            if predictor > 32767:
                predictor = 32767
            elif predictor < -32768:
                predictor = -32768

            step_index += IMA_INDEX_TABLE[nibble]
            if step_index < 0:
                step_index = 0
            elif step_index > 88:
                step_index = 88

            nibbles[j] = nibble & 0x0F

        out.append(nibbles[0] | (nibbles[1] << 4))

    return bytes(out), n_samples


def decode_ima_adpcm(data: bytes, sample_count: int) -> List[int]:
    """Decodificador de referencia exacto (identico al firmware C++)."""
    predictor = 0
    step_index = 0
    out: List[int] = []
    for b in data:
        for shift in (0, 4):
            if len(out) >= sample_count:
                return out
            nibble = (b >> shift) & 0x0F
            step = IMA_STEP_TABLE[step_index]
            delta = step >> 3
            if nibble & 4:
                delta += step
            if nibble & 2:
                delta += step >> 1
            if nibble & 1:
                delta += step >> 2
            if nibble & 8:
                predictor -= delta
            else:
                predictor += delta
            if predictor > 32767:
                predictor = 32767
            elif predictor < -32768:
                predictor = -32768
            step_index += IMA_INDEX_TABLE[nibble]
            if step_index < 0:
                step_index = 0
            elif step_index > 88:
                step_index = 88
            out.append(predictor)
    return out


def find_real_ffmpeg() -> Optional[str]:
    candidate = shutil.which("ffmpeg")
    if candidate and "ffmpeg-stub" not in candidate.lower():
        return candidate
    winget_dir = Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages"
    if winget_dir.exists():
        for exe in winget_dir.glob("Gyan.FFmpeg*/*/bin/ffmpeg.exe"):
            return str(exe)
        for exe in winget_dir.glob("Gyan.FFmpeg*/*/*/bin/ffmpeg.exe"):
            return str(exe)
    return None


def find_raw_abc_audio(item_id: str) -> Optional[Path]:
    for ext in (".wav", ".mp3", ".ogg", ".flac", ".m4a"):
        candidate = RAW_ABC_DIR / f"{item_id}{ext}"
        if candidate.exists():
            return candidate
    return None


def normalize_and_fade(buf: List[float]) -> List[int]:
    if not buf:
        return []
    # High-pass ligero (DC block / 120 Hz) para parlante 1W/8ohm sin clipping en graves
    out = [0.0] * len(buf)
    prev_x = 0.0
    prev_y = 0.0
    alpha = 0.96
    for i, x in enumerate(buf):
        y = alpha * (prev_y + x - prev_x)
        prev_x = x
        prev_y = y
        out[i] = y

    # Fade in 8 ms, fade out 25 ms
    fi = min(len(out), int(0.008 * SAMPLE_RATE))
    fo = min(len(out), int(0.025 * SAMPLE_RATE))
    for i in range(fi):
        out[i] *= i / float(max(1, fi))
    for i in range(fo):
        out[len(out) - 1 - i] *= i / float(max(1, fo))

    peak = max((abs(v) for v in out), default=0.0)
    if peak < 1e-9:
        return [0] * len(out)
    scale = TARGET_PEAK / peak
    return [max(-32768, min(32767, int(round(v * scale)))) for v in out]


def convert_raw_with_ffmpeg(src: Path) -> Optional[List[int]]:
    ffmpeg = find_real_ffmpeg()
    if not ffmpeg:
        return None
    tmp = src.with_suffix(".abc_tmp.wav")
    cmd = [
        ffmpeg, "-y", "-i", str(src), "-t", str(MAX_DURATION_SEC),
        "-af", "highpass=f=140,silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,acompressor=threshold=-20dB:ratio=4:attack=5:release=60:makeup=5dB",
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16", str(tmp),
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if res.returncode != 0 or not tmp.exists():
        tmp.unlink(missing_ok=True)
        return None
    try:
        with wave.open(str(tmp), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
        samples = list(struct.unpack(f"<{len(raw) // 2}h", raw))
        return normalize_and_fade([float(s) for s in samples])
    finally:
        tmp.unlink(missing_ok=True)


def _add_bell_note(buf: List[float], t_start: float, dur: float, freq: float, amp: float = 0.6, bright: float = 0.3) -> None:
    i0 = max(0, int(t_start * SAMPLE_RATE))
    n = min(len(buf) - i0, int(dur * SAMPLE_RATE))
    for k in range(n):
        t = k / float(SAMPLE_RATE)
        env = min(1.0, t / 0.006) * math.exp(-t / max(0.06, dur * 0.38))
        sig = (
            math.sin(2.0 * math.pi * freq * t)
            + 0.40 * bright * math.sin(2.0 * math.pi * (freq * 2.0) * t) * math.exp(-t * 8.0)
            + 0.22 * bright * math.sin(2.0 * math.pi * (freq * 3.01) * t) * math.exp(-t * 14.0)
        )
        buf[i0 + k] += amp * env * sig


def _add_wood_bar(buf: List[float], t_start: float, freq: float, amp: float = 0.7) -> None:
    dur = 0.34
    i0 = max(0, int(t_start * SAMPLE_RATE))
    n = min(len(buf) - i0, int(dur * SAMPLE_RATE))
    for k in range(n):
        t = k / float(SAMPLE_RATE)
        env = min(1.0, t / 0.0025) * math.exp(-t * 14.0)
        strike = math.exp(-t * 95.0) * 0.28 * math.sin(2.0 * math.pi * freq * 3.98 * t)
        body = math.sin(2.0 * math.pi * freq * t) + 0.18 * math.sin(2.0 * math.pi * freq * 2.0 * t) * math.exp(-t * 25.0)
        buf[i0 + k] += amp * (env * body + strike)


def _add_sweep(buf: List[float], t_start: float, dur: float, f0: float, f1: float, amp: float = 0.65, exp_decay: float = 6.0) -> None:
    i0 = max(0, int(t_start * SAMPLE_RATE))
    n = min(len(buf) - i0, int(dur * SAMPLE_RATE))
    phase = 0.0
    for k in range(n):
        t = k / float(SAMPLE_RATE)
        u = t / max(1e-4, dur)
        f = f0 + (f1 - f0) * u
        phase += 2.0 * math.pi * f / SAMPLE_RATE
        env = min(1.0, t / 0.005) * math.exp(-u * exp_decay) * min(1.0, (dur - t) / 0.01)
        buf[i0 + k] += amp * env * math.sin(phase)


def _add_band_noise_burst(buf: List[float], rng: random.Random, t_start: float, dur: float, fc: float, bw: float, amp: float = 0.5) -> None:
    i0 = max(0, int(t_start * SAMPLE_RATE))
    n = min(len(buf) - i0, int(dur * SAMPLE_RATE))
    # Resonador biquad sencillo paso-banda
    w0 = 2.0 * math.pi * fc / SAMPLE_RATE
    q = max(0.7, fc / max(40.0, bw))
    alpha = math.sin(w0) / (2.0 * q)
    b0 = alpha
    b2 = -alpha
    a0 = 1.0 + alpha
    a1 = -2.0 * math.cos(w0)
    a2 = 1.0 - alpha
    x1 = x2 = y1 = y2 = 0.0
    for k in range(n):
        t = k / float(SAMPLE_RATE)
        x = rng.uniform(-1.0, 1.0)
        y = (b0 * x + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1 = x1, x
        y2, y1 = y1, y
        env = min(1.0, t / 0.004) * math.exp(-t / max(0.015, dur * 0.35))
        buf[i0 + k] += amp * env * y


def synthesize_abc_sfx(item_id: str) -> List[int]:
    rng = random.Random(hash(item_id) & 0xFFFFFFFF)

    if item_id == "avion":
        dur = 1.15
        n = int(SAMPLE_RATE * dur)
        buf = [0.0] * n
        phase = 0.0
        lp = 0.0
        for i in range(n):
            t = i / float(SAMPLE_RATE)
            u = t / dur
            env = math.sin(math.pi * u) ** 0.75
            # Motor de helice con barrido Doppler suave + aire
            f_prop = 145.0 + 95.0 * math.sin(math.pi * u)
            phase += 2.0 * math.pi * f_prop / SAMPLE_RATE
            prop = 0.55 * math.sin(phase) + 0.35 * math.sin(2.0 * phase) + 0.18 * math.sin(3.0 * phase)
            lp = 0.85 * lp + 0.15 * rng.uniform(-1.0, 1.0)
            buf[i] = env * (0.65 * prop + 0.45 * lp)
        return normalize_and_fade(buf)

    if item_id == "barco":
        dur = 1.10
        n = int(SAMPLE_RATE * dur)
        buf = [0.0] * n
        # Rumor de olas suave
        lp = 0.0
        for i in range(n):
            t = i / float(SAMPLE_RATE)
            lp = 0.90 * lp + 0.10 * rng.uniform(-1.0, 1.0)
            buf[i] += 0.22 * (0.5 + 0.5 * math.sin(2.0 * math.pi * 0.9 * t)) * lp
        # Dos toques calidos de bocina naval (acorde 220/277/440 Hz)
        for t0, d in [(0.08, 0.30), (0.48, 0.50)]:
            i0 = int(t0 * SAMPLE_RATE)
            m = min(n - i0, int(d * SAMPLE_RATE))
            for k in range(m):
                t = k / float(SAMPLE_RATE)
                env = min(1.0, t / 0.025) * min(1.0, (d - t) / 0.04)
                horn = (
                    0.55 * math.sin(2.0 * math.pi * 220.0 * t)
                    + 0.40 * math.sin(2.0 * math.pi * 277.18 * t)
                    + 0.35 * math.sin(2.0 * math.pi * 440.0 * t)
                    + 0.15 * math.sin(2.0 * math.pi * 660.0 * t)
                )
                buf[i0 + k] += 0.65 * env * horn
        return normalize_and_fade(buf)

    if item_id == "casa":
        buf = [0.0] * int(SAMPLE_RATE * 1.00)
        _add_bell_note(buf, 0.05, 0.45, 659.25, amp=0.75, bright=0.35)  # DING (E5)
        _add_bell_note(buf, 0.38, 0.58, 523.25, amp=0.80, bright=0.32)  # DONG (C5)
        return normalize_and_fade(buf)

    if item_id == "dado":
        buf = [0.0] * int(SAMPLE_RATE * 0.95)
        # Rebotes de dado sobre mesa de madera
        hits = [(0.05, 0.07, 900, 0.7), (0.14, 0.07, 1150, 0.85), (0.28, 0.09, 780, 0.95),
                (0.42, 0.08, 960, 0.75), (0.54, 0.07, 1080, 0.55), (0.63, 0.06, 1200, 0.40),
                (0.70, 0.05, 1300, 0.28), (0.76, 0.05, 1350, 0.18)]
        for t0, d, fc, a in hits:
            _add_band_noise_burst(buf, rng, t0, d, fc=fc, bw=420, amp=a)
            _add_sweep(buf, t0, 0.035, fc * 0.42, fc * 0.32, amp=0.32 * a, exp_decay=8.0)
        return normalize_and_fade(buf)

    if item_id == "foca":
        buf = [0.0] * int(SAMPLE_RATE * 1.05)
        # 3 ladridos alegres de foca + 2 aplausitos
        for t0, f_base in [(0.06, 360.0), (0.28, 390.0), (0.50, 420.0)]:
            d = 0.14
            i0 = int(t0 * SAMPLE_RATE)
            m = int(d * SAMPLE_RATE)
            ph = 0.0
            for k in range(m):
                t = k / float(SAMPLE_RATE)
                u = t / d
                f = f_base * (1.0 + 0.32 * math.sin(math.pi * u))
                ph += 2.0 * math.pi * f / SAMPLE_RATE
                env = math.sin(math.pi * u) ** 0.7
                bark = 0.65 * math.sin(ph) + 0.45 * math.sin(2.0 * ph) + 0.25 * math.sin(3.0 * ph)
                buf[i0 + k] += 0.65 * env * bark
        _add_band_noise_burst(buf, rng, 0.74, 0.08, fc=1500, bw=900, amp=0.55)
        _add_band_noise_burst(buf, rng, 0.87, 0.09, fc=1550, bw=900, amp=0.55)
        return normalize_and_fade(buf)

    if item_id == "helado":
        buf = [0.0] * int(SAMPLE_RATE * 1.05)
        for t0, freq in [(0.05, 1046.50), (0.24, 1318.51), (0.43, 1567.98), (0.62, 2093.00)]:
            _add_bell_note(buf, t0, 0.36, freq, amp=0.70, bright=0.45)
        return normalize_and_fade(buf)

    if item_id == "isla":
        dur = 1.15
        n = int(SAMPLE_RATE * dur)
        buf = [0.0] * n
        lp = 0.0
        for i in range(n):
            t = i / float(SAMPLE_RATE)
            lp = 0.86 * lp + 0.14 * rng.uniform(-1.0, 1.0)
            wave_env = 0.35 + 0.65 * math.sin(math.pi * (t / dur))
            buf[i] += 0.48 * wave_env * lp
        # Gaviota amigable
        _add_sweep(buf, 0.22, 0.18, 1350, 1850, amp=0.45, exp_decay=3.0)
        _add_sweep(buf, 0.46, 0.24, 1750, 1280, amp=0.45, exp_decay=3.5)
        return normalize_and_fade(buf)

    if item_id == "koala":
        buf = [0.0] * int(SAMPLE_RATE * 0.95)
        # Masticado tierno de hojitas + ronroneo suave
        for t0 in (0.08, 0.30, 0.52):
            _add_band_noise_burst(buf, rng, t0, 0.13, fc=1650, bw=750, amp=0.65)
        _add_sweep(buf, 0.66, 0.24, 240, 290, amp=0.50, exp_decay=4.0)
        return normalize_and_fade(buf)

    if item_id == "nube":
        dur = 1.10
        n = int(SAMPLE_RATE * dur)
        buf = [0.0] * n
        lp = 0.0
        for i in range(n):
            t = i / float(SAMPLE_RATE)
            lp = 0.82 * lp + 0.18 * rng.uniform(-1.0, 1.0)
            buf[i] += 0.26 * math.sin(math.pi * t / dur) * lp
        for t0, f0, f1 in [(0.08, 720, 1450), (0.24, 880, 1720), (0.40, 640, 1320),
                           (0.56, 950, 1880), (0.72, 760, 1520), (0.88, 1020, 1980)]:
            _add_sweep(buf, t0, 0.09, f0, f1, amp=0.62, exp_decay=5.0)
        return normalize_and_fade(buf)

    if item_id == "nandu":
        buf = [0.0] * int(SAMPLE_RATE * 1.00)
        # Pasos rapidos de trote + llamado suave
        for idx, t0 in enumerate([0.06, 0.19, 0.32, 0.45, 0.58, 0.71]):
            _add_band_noise_burst(buf, rng, t0, 0.07, fc=480 + (idx % 2) * 80, bw=320, amp=0.65)
            _add_sweep(buf, t0, 0.045, 190, 95, amp=0.55, exp_decay=7.0)
        _add_sweep(buf, 0.76, 0.20, 420, 310, amp=0.45, exp_decay=4.0)
        return normalize_and_fade(buf)

    if item_id == "queso":
        buf = [0.0] * int(SAMPLE_RATE * 0.95)
        # Ratoncito simpatico (iik-iik-iik!) + mordisquito
        for t0, f0, f1 in [(0.08, 1750, 2550), (0.28, 1900, 2750), (0.48, 1850, 2650)]:
            _add_sweep(buf, t0, 0.11, f0, f1, amp=0.72, exp_decay=3.5)
        _add_band_noise_burst(buf, rng, 0.68, 0.11, fc=1900, bw=800, amp=0.50)
        return normalize_and_fade(buf)

    if item_id == "reloj":
        buf = [0.0] * int(SAMPLE_RATE * 1.10)
        # Tic-tac
        _add_band_noise_burst(buf, rng, 0.06, 0.04, fc=2400, bw=700, amp=0.65)
        _add_band_noise_burst(buf, rng, 0.24, 0.04, fc=1900, bw=700, amp=0.60)
        # Ring-ring de despertador metalico
        for t0 in (0.42, 0.74):
            d = 0.24
            i0 = int(t0 * SAMPLE_RATE)
            m = int(d * SAMPLE_RATE)
            for k in range(m):
                t = k / float(SAMPLE_RATE)
                ring_am = 0.55 + 0.45 * math.sin(2.0 * math.pi * 24.0 * t)
                env = min(1.0, t / 0.006) * math.exp(-t * 4.0) * ring_am
                metal = math.sin(2.0 * math.pi * 2250.0 * t) + 0.65 * math.sin(2.0 * math.pi * 3580.0 * t)
                buf[i0 + k] += 0.65 * env * metal
        return normalize_and_fade(buf)

    if item_id == "sol":
        buf = [0.0] * int(SAMPLE_RATE * 1.05)
        for t0, freq in [(0.05, 523.25), (0.19, 659.25), (0.33, 783.99), (0.47, 987.77), (0.61, 1046.50)]:
            _add_bell_note(buf, t0, 0.42, freq, amp=0.62, bright=0.38)
        return normalize_and_fade(buf)

    if item_id == "taza":
        buf = [0.0] * int(SAMPLE_RATE * 1.05)
        # Burbujeo de liquido sirviendose + tintineo de cucharita
        for k in range(8):
            _add_sweep(buf, 0.05 + k * 0.065, 0.055, 360 + k * 85, 520 + k * 105, amp=0.45, exp_decay=5.0)
        _add_bell_note(buf, 0.62, 0.28, 2280.0, amp=0.72, bright=0.25)
        _add_bell_note(buf, 0.78, 0.26, 2450.0, amp=0.68, bright=0.25)
        return normalize_and_fade(buf)

    if item_id == "uva":
        buf = [0.0] * int(SAMPLE_RATE * 0.85)
        for t0, f0, f1 in [(0.08, 480, 1280), (0.30, 560, 1460), (0.52, 650, 1680)]:
            _add_sweep(buf, t0, 0.11, f0, f1, amp=0.75, exp_decay=5.5)
        return normalize_and_fade(buf)

    if item_id == "waffle":
        buf = [0.0] * int(SAMPLE_RATE * 0.95)
        _add_band_noise_burst(buf, rng, 0.06, 0.16, fc=1800, bw=950, amp=0.68)
        _add_band_noise_burst(buf, rng, 0.26, 0.16, fc=2100, bw=950, amp=0.62)
        _add_bell_note(buf, 0.48, 0.44, 1174.66, amp=0.80, bright=0.40)  # DING! tostadora
        return normalize_and_fade(buf)

    if item_id == "xilofono":
        buf = [0.0] * int(SAMPLE_RATE * 1.10)
        for t0, freq in [(0.05, 523.25), (0.21, 587.33), (0.37, 659.25), (0.53, 783.99), (0.69, 1046.50)]:
            _add_wood_bar(buf, t0, freq, amp=0.72)
        return normalize_and_fade(buf)

    if item_id == "yoyo":
        buf = [0.0] * int(SAMPLE_RATE * 1.00)
        _add_sweep(buf, 0.05, 0.28, 1250, 320, amp=0.72, exp_decay=2.5)
        # Zumbido giratorio abajo
        i0 = int(0.32 * SAMPLE_RATE)
        m = int(0.30 * SAMPLE_RATE)
        for k in range(m):
            t = k / float(SAMPLE_RATE)
            env = math.sin(math.pi * t / 0.30)
            buf[i0 + k] += 0.50 * env * (math.sin(2.0 * math.pi * 310 * t) + 0.5 * math.sin(2.0 * math.pi * 620 * t))
        _add_sweep(buf, 0.62, 0.30, 340, 1450, amp=0.75, exp_decay=3.0)
        return normalize_and_fade(buf)

    raise ValueError(f"Sin sintesis para {item_id}")


def save_wav_mono16(path: Path, samples: List[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def format_c_array(name: str, data: bytes) -> str:
    lines = [f"const uint8_t {name}[{len(data)}] PROGMEM = {{"]
    for i in range(0, len(data), 16):
        chunk = ", ".join(f"0x{b:02X}" for b in data[i : i + 16])
        lines.append(f"    {chunk},")
    lines.append("};")
    return "\n".join(lines)


def main() -> int:
    OUT_HEADER.parent.mkdir(parents=True, exist_ok=True)
    OUT_PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    arrays_c: List[str] = []
    entries_c: List[str] = []
    total_adpcm_bytes = 0

    for item_id, reused in ABC_SFX_ORDER:
        if reused:
            wav_path = ROOT_DIR / "data" / "sounds" / f"{item_id}.wav"
            assert wav_path.exists(), f"Falta sonido reciclado: {wav_path}"
            entries_c.append(f'    {{ "/sounds/{item_id}.wav", nullptr, 0, 0 }}, // {item_id}')
            continue

        raw_path = find_raw_abc_audio(item_id)
        samples = convert_raw_with_ffmpeg(raw_path) if raw_path else None
        if samples is None:
            samples = synthesize_abc_sfx(item_id)

        adpcm_bytes, sample_count = encode_ima_adpcm(samples)
        decoded = decode_ima_adpcm(adpcm_bytes, sample_count)
        save_wav_mono16(OUT_PREVIEW_DIR / f"{item_id}.wav", decoded)

        total_adpcm_bytes += len(adpcm_bytes)
        arrays_c.append(format_c_array(f"sfx_abc_{item_id}", adpcm_bytes))
        entries_c.append(
            f"    {{ nullptr, sfx_abc_{item_id}, {len(adpcm_bytes)}, {sample_count} }}, // {item_id}"
        )
        dur = sample_count / float(SAMPLE_RATE)
        rms = math.sqrt(sum(x * x for x in decoded) / max(1, len(decoded)))
        print(f"  [OK] {item_id:10s}: {len(adpcm_bytes):5d} B ADPCM ({dur:.2f}s, RMS={rms:.0f})")

    header = f"""#ifndef ABC_SFX_H
#define ABC_SFX_H

// ==============================================================================
// ARCHIVO GENERADO AUTOMATICAMENTE POR tools/prepare_abc_sfx.py
// Efectos de sonido del Modo Abecedario:
//   - 9 animales reciclados desde LittleFS (/sounds/<id>.wav)
//   - 18 sonidos nuevos en IMA-ADPCM 4-bit (16 kHz) en PROGMEM (0 bytes en LittleFS)
// ==============================================================================

#include <stdint.h>
#include <stddef.h>
#ifdef ARDUINO
#include <pgmspace.h>
#else
#ifndef PROGMEM
#define PROGMEM
#endif
#endif

#define ABC_SFX_SAMPLE_RATE {SAMPLE_RATE}

typedef struct {{
    const char* wav_path;       // Ruta LittleFS si se recicla sonido existente, o nullptr
    const uint8_t* adpcm_data;  // Buffer IMA-ADPCM en PROGMEM si es nuevo, o nullptr
    uint32_t adpcm_len;         // Tamano en bytes de adpcm_data
    uint32_t sample_count;      // Cantidad de muestras PCM a decodificar
}} AbcSfxAsset;

{chr(10).join(arrays_c)}

static const uint8_t ABC_SFX_COUNT = {len(ABC_SFX_ORDER)};

static const AbcSfxAsset ABC_SFX[ABC_SFX_COUNT] = {{
{chr(10).join(entries_c)}
}};

#endif // ABC_SFX_H
"""
    OUT_HEADER.write_text(header, encoding="utf-8")
    print(f"[OK] Generado: {OUT_HEADER} (18 ADPCM = {total_adpcm_bytes / 1024:.1f} KB en PROGMEM, 9 WAVs reciclados)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
