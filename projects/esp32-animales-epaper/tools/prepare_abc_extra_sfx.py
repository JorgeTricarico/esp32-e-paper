#!/usr/bin/env python3
"""
Generador del banco compacto de 16 efectos de sonido DSP adicionales para los
Slots 1 y 2 del Modo Abecedario (42 items nuevos).

- Todos los 54 items de ABC_EXTRA resuelven de forma determinista a:
    0 (ABC_EXTRA_SFX_ANIMAL): sonido real en LittleFS (/sounds/<id>.wav|.adp)
    1 (ABC_EXTRA_SFX_BASE):   sonido existente en ABC_SFX[27] (0 bytes extra)
    2 (ABC_EXTRA_SFX_EXTRA):  uno de los 16 SFX DSP IMA-ADPCM a 10 kHz en PROGMEM
- Guarda previews WAV en tools/abc_extra_sfx_preview/<id>.wav.

Uso:
  python tools/prepare_abc_extra_sfx.py
"""

from __future__ import annotations

import math
import random
import struct
import sys
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import abc_extra_catalog as cat  # noqa: E402
import generate_graphics as gg  # noqa: E402
import prepare_abc_sfx as sfx  # noqa: E402

EXTRA_SFX_SAMPLE_RATE = 10000
TARGET_PEAK = int(32767 * (10 ** (-1.0 / 20.0)))

ROOT_DIR = TOOLS_DIR.parent
OUT_HEADER = ROOT_DIR / "src" / "assets" / "abc_extra_sfx.h"
OUT_PREVIEW_DIR = TOOLS_DIR / "abc_extra_sfx_preview"

SFX_KIND_ANIMAL = 0
SFX_KIND_BASE = 1
SFX_KIND_EXTRA = 2

ANIMAL_IDX_BY_ID: Dict[str, int] = {aid: i for i, (aid, _, _) in enumerate(gg.ANIMALS)}
BASE_SFX_IDX_BY_ID: Dict[str, int] = {sid: i for i, (sid, _) in enumerate(sfx.ABC_SFX_ORDER)}

EXTRA_SFX_IDS: List[str] = [
    "breeze_leaves",   # 0: arbol, flor
    "scurry",          # 1: arana
    "crunch",          # 2: banana, frutilla, kiwi, manzana, naranja, sandia, zanahoria
    "dino_roar",       # 3: dinosaurio, yacare
    "dolphin",         # 4: delfin
    "magic_twinkle",   # 5: estrella, kiosco, luna, regalo, unicornio, wifi
    "boing_pop",       # 6: caracol, hongo, ojo
    "magnet_snap",     # 7: iman, rayosx
    "icy_wind",        # 8: iglu
    "bubbles",         # 9: jabon
    "quena_flute",     # 10: quena
    "bear_growl",      # 11: oso
    "ball_bounce",     # 12: pelota
    "violin",          # 13: ukelele, violin
    "sizzle",          # 14: quincho, wok, noquis
    "footsteps",       # 15: zapato
]

EXTRA_SFX_IDX_BY_ID: Dict[str, int] = {eid: i for i, eid in enumerate(EXTRA_SFX_IDS)}

ANIMAL_ALIAS: Dict[str, str] = {
    "nido": "gorrion",
}

BASE_SFX_MAP: Dict[str, str] = {
    "jugo": "taza",
    "nu": "nandu",
    "raton": "queso",
    "velero": "isla",
    "xilofonista": "xilofono",
    "yate": "barco",
}

EXTRA_SFX_MAP: Dict[str, str] = {
    "arbol": "breeze_leaves",
    "flor": "breeze_leaves",
    "arana": "scurry",
    "banana": "crunch",
    "frutilla": "crunch",
    "kiwi": "crunch",
    "manzana": "crunch",
    "naranja": "crunch",
    "sandia": "crunch",
    "zanahoria": "crunch",
    "dinosaurio": "dino_roar",
    "yacare": "dino_roar",
    "delfin": "dolphin",
    "estrella": "magic_twinkle",
    "kiosco": "magic_twinkle",
    "luna": "magic_twinkle",
    "regalo": "magic_twinkle",
    "unicornio": "magic_twinkle",
    "wifi": "magic_twinkle",
    "caracol": "boing_pop",
    "hongo": "boing_pop",
    "ojo": "boing_pop",
    "iman": "magnet_snap",
    "rayosx": "magnet_snap",
    "iglu": "icy_wind",
    "jabon": "bubbles",
    "quena": "quena_flute",
    "oso": "bear_growl",
    "pelota": "ball_bounce",
    "ukelele": "violin",
    "violin": "violin",
    "quincho": "sizzle",
    "wok": "sizzle",
    "noquis": "sizzle",
    "zapato": "footsteps",
}


def resolve_extra_sfx(item_id: str, reused_animal: Optional[str]) -> Tuple[int, int]:
    """Retorna (sfx_kind, sfx_idx) determinista para cualquier entrada de ABC_EXTRA."""
    if reused_animal is not None:
        return (SFX_KIND_ANIMAL, ANIMAL_IDX_BY_ID[reused_animal])
    if item_id in ANIMAL_ALIAS:
        return (SFX_KIND_ANIMAL, ANIMAL_IDX_BY_ID[ANIMAL_ALIAS[item_id]])
    if item_id in BASE_SFX_MAP:
        return (SFX_KIND_BASE, BASE_SFX_IDX_BY_ID[BASE_SFX_MAP[item_id]])
    if item_id in EXTRA_SFX_MAP:
        return (SFX_KIND_EXTRA, EXTRA_SFX_IDX_BY_ID[EXTRA_SFX_MAP[item_id]])
    raise KeyError(f"Item ABC extra sin mapeo de SFX: {item_id}")


def normalize_and_fade(buf: List[float], sr: int = EXTRA_SFX_SAMPLE_RATE) -> List[int]:
    if not buf:
        return []
    # High-pass suave ~120 Hz para parlante 1W/8ohm sin saturacion en graves
    out = [0.0] * len(buf)
    rc = 1.0 / (2.0 * math.pi * 120.0)
    dt = 1.0 / float(sr)
    alpha = rc / (rc + dt)
    prev_x = 0.0
    prev_y = 0.0
    for i, x in enumerate(buf):
        y = alpha * (prev_y + x - prev_x)
        prev_x = x
        prev_y = y
        out[i] = y

    fi = min(len(out), int(0.008 * sr))
    fo = min(len(out), int(0.025 * sr))
    for i in range(fi):
        out[i] *= i / float(max(1, fi))
    for i in range(fo):
        out[len(out) - 1 - i] *= i / float(max(1, fo))

    peak = max((abs(v) for v in out), default=0.0)
    if peak < 1e-9:
        return [0] * len(out)
    scale = TARGET_PEAK / peak
    return [max(-32768, min(32767, int(round(v * scale)))) for v in out]


def _add_bell(buf: List[float], t_start: float, dur: float, freq: float, amp: float = 0.65,
              bright: float = 0.35, sr: int = EXTRA_SFX_SAMPLE_RATE) -> None:
    i0 = max(0, int(t_start * sr))
    n = min(len(buf) - i0, int(dur * sr))
    for k in range(n):
        t = k / float(sr)
        env = min(1.0, t / 0.005) * math.exp(-t / max(0.05, dur * 0.42))
        sig = (
            math.sin(2.0 * math.pi * freq * t)
            + 0.42 * bright * math.sin(2.0 * math.pi * (freq * 2.0) * t) * math.exp(-t * 8.0)
            + 0.20 * bright * math.sin(2.0 * math.pi * (freq * 3.01) * t) * math.exp(-t * 14.0)
        )
        buf[i0 + k] += amp * env * sig


def _add_sweep(buf: List[float], t_start: float, dur: float, f0: float, f1: float,
               amp: float = 0.7, exp_decay: float = 4.0, sr: int = EXTRA_SFX_SAMPLE_RATE) -> None:
    i0 = max(0, int(t_start * sr))
    n = min(len(buf) - i0, int(dur * sr))
    phase = 0.0
    for k in range(n):
        t = k / float(sr)
        u = t / max(1e-4, dur)
        f = f0 + (f1 - f0) * u
        phase += 2.0 * math.pi * f / float(sr)
        env = min(1.0, t / 0.005) * math.exp(-u * exp_decay) * min(1.0, (dur - t) / 0.010)
        buf[i0 + k] += amp * env * math.sin(phase)


def _add_band_noise(buf: List[float], rng: random.Random, t_start: float, dur: float,
                    fc: float, bw: float, amp: float = 0.6, decay_mul: float = 0.42,
                    sr: int = EXTRA_SFX_SAMPLE_RATE) -> None:
    i0 = max(0, int(t_start * sr))
    n = min(len(buf) - i0, int(dur * sr))
    fc_c = min(fc, sr * 0.44)
    w0 = 2.0 * math.pi * fc_c / float(sr)
    q = max(0.7, fc_c / max(40.0, bw))
    alpha = math.sin(w0) / (2.0 * q)
    b0 = alpha
    b2 = -alpha
    a0 = 1.0 + alpha
    a1 = -2.0 * math.cos(w0)
    a2 = 1.0 - alpha
    x1 = x2 = y1 = y2 = 0.0
    for k in range(n):
        t = k / float(sr)
        x = rng.uniform(-1.0, 1.0)
        y = (b0 * x + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1 = x1, x
        y2, y1 = y1, y
        env = min(1.0, t / 0.004) * math.exp(-t / max(0.015, dur * decay_mul))
        buf[i0 + k] += amp * env * y


def _add_tone_burst(buf: List[float], t_start: float, dur: float, f0: float, f1: float,
                    amp: float = 0.65, vib_hz: float = 0.0, vib_depth: float = 0.0,
                    warmth: float = 0.4, sr: int = EXTRA_SFX_SAMPLE_RATE) -> None:
    i0 = max(0, int(t_start * sr))
    n = min(len(buf) - i0, int(dur * sr))
    phase = 0.0
    for k in range(n):
        t = k / float(sr)
        u = t / max(1e-4, dur)
        f = f0 + (f1 - f0) * u
        if vib_hz > 0.0:
            f *= 1.0 + vib_depth * math.sin(2.0 * math.pi * vib_hz * t)
        phase += 2.0 * math.pi * f / float(sr)
        env = min(1.0, t / 0.025) * min(1.0, (dur - t) / 0.035)
        sig = (
            math.sin(phase)
            + warmth * math.sin(2.0 * phase)
            + 0.22 * warmth * math.sin(3.0 * phase)
        )
        buf[i0 + k] += amp * env * sig


def synthesize_extra_sfx(sfx_id: str) -> List[int]:
    sr = EXTRA_SFX_SAMPLE_RATE
    rng = random.Random(hash(sfx_id) & 0xFFFFFFFF)

    if sfx_id == "breeze_leaves":
        dur = 0.62
        n = int(sr * dur)
        buf = [0.0] * n
        _add_band_noise(buf, rng, 0.02, 0.56, fc=1650, bw=1100, amp=0.95, decay_mul=0.80)
        _add_band_noise(buf, rng, 0.14, 0.44, fc=2400, bw=1200, amp=0.65, decay_mul=0.75)
        _add_bell(buf, 0.10, 0.30, 880.0, amp=0.52, bright=0.28)
        _add_bell(buf, 0.24, 0.32, 1174.66, amp=0.56, bright=0.30)
        _add_bell(buf, 0.38, 0.22, 1318.51, amp=0.48, bright=0.25)
        return normalize_and_fade(buf)

    if sfx_id == "scurry":
        dur = 0.56
        n = int(sr * dur)
        buf = [0.0] * n
        steps = [0.03, 0.10, 0.17, 0.24, 0.31, 0.38, 0.45]
        freqs = [780, 920, 840, 1020, 900, 1100, 1220]
        for t0, f in zip(steps, freqs):
            _add_band_noise(buf, rng, t0, 0.045, fc=f * 1.4, bw=600, amp=0.70, decay_mul=0.45)
            _add_sweep(buf, t0, 0.055, f, f * 1.35, amp=0.72, exp_decay=5.0)
        return normalize_and_fade(buf)

    if sfx_id == "crunch":
        dur = 0.58
        n = int(sr * dur)
        buf = [0.0] * n
        for t0, fc in ((0.03, 1850), (0.09, 2300), (0.24, 1750), (0.30, 2400)):
            _add_band_noise(buf, rng, t0, 0.12, fc=fc, bw=1150, amp=0.95, decay_mul=0.50)
        _add_sweep(buf, 0.05, 0.07, 420, 220, amp=0.45, exp_decay=6.0)
        _add_sweep(buf, 0.26, 0.07, 460, 240, amp=0.45, exp_decay=6.0)
        _add_sweep(buf, 0.43, 0.11, 520, 1180, amp=0.70, exp_decay=4.0)  # Pop alegre
        return normalize_and_fade(buf)

    if sfx_id == "dino_roar":
        dur = 0.68
        n = int(sr * dur)
        buf = [0.0] * n
        # Pisada pesada amistosa
        _add_sweep(buf, 0.02, 0.16, 210, 110, amp=0.80, exp_decay=3.5)
        _add_band_noise(buf, rng, 0.02, 0.14, fc=340, bw=280, amp=0.85, decay_mul=0.50)
        # Rugido calido modulado (sin graves perdidos en 1W/8ohm)
        i0 = int(0.16 * sr)
        m = min(n - i0, int(0.48 * sr))
        ph = 0.0
        for k in range(m):
            t = k / float(sr)
            u = t / 0.48
            growl_am = 0.72 + 0.28 * math.sin(2.0 * math.pi * 24.0 * t)
            f = 195.0 + 75.0 * math.sin(math.pi * u) - 45.0 * u
            ph += 2.0 * math.pi * f / float(sr)
            env = min(1.0, t / 0.03) * min(1.0, (0.48 - t) / 0.08) * growl_am
            roar = (
                0.65 * math.sin(ph)
                + 0.55 * math.sin(2.0 * ph)
                + 0.35 * math.sin(3.0 * ph)
                + 0.25 * math.sin(4.0 * ph)
            )
            buf[i0 + k] += 0.72 * env * roar
        _add_band_noise(buf, rng, 0.18, 0.44, fc=850, bw=650, amp=0.58, decay_mul=0.65)
        return normalize_and_fade(buf)

    if sfx_id == "dolphin":
        dur = 0.68
        n = int(sr * dur)
        buf = [0.0] * n
        # Clics rapidos de ecolocalizacion
        for t0 in (0.03, 0.09, 0.15):
            _add_band_noise(buf, rng, t0, 0.025, fc=3100, bw=900, amp=0.55, decay_mul=0.55)
        # Silbido melodico caracteristico
        i0 = int(0.17 * sr)
        m = min(n - i0, int(0.48 * sr))
        ph = 0.0
        for k in range(m):
            t = k / float(sr)
            u = t / 0.48
            f = 1550.0 + 950.0 * math.sin(math.pi * min(1.0, u * 1.15)) + 170.0 * math.sin(2.0 * math.pi * 16.0 * t)
            ph += 2.0 * math.pi * f / float(sr)
            env = min(1.0, t / 0.02) * min(1.0, (0.48 - t) / 0.06)
            buf[i0 + k] += 0.85 * env * (math.sin(ph) + 0.25 * math.sin(2.0 * ph))
        return normalize_and_fade(buf)

    if sfx_id == "magic_twinkle":
        dur = 0.66
        n = int(sr * dur)
        buf = [0.0] * n
        notes = [(0.02, 783.99), (0.11, 987.77), (0.20, 1174.66), (0.29, 1567.98), (0.38, 1975.53), (0.47, 2349.32)]
        for t0, f in notes:
            _add_bell(buf, t0, 0.26, f, amp=0.68, bright=0.45)
        return normalize_and_fade(buf)

    if sfx_id == "boing_pop":
        dur = 0.56
        n = int(sr * dur)
        buf = [0.0] * n
        i0 = int(0.02 * sr)
        m = int(0.32 * sr)
        ph = 0.0
        for k in range(m):
            t = k / float(sr)
            u = t / 0.32
            f = 340.0 + 260.0 * math.sin(2.0 * math.pi * 8.5 * t) * math.exp(-u * 1.8) + 220.0 * u
            ph += 2.0 * math.pi * f / float(sr)
            env = min(1.0, t / 0.008) * math.exp(-u * 1.7)
            buf[i0 + k] += 0.82 * env * (math.sin(ph) + 0.32 * math.sin(2.0 * ph))
        _add_sweep(buf, 0.37, 0.14, 480, 1450, amp=0.80, exp_decay=3.5)
        return normalize_and_fade(buf)

    if sfx_id == "magnet_snap":
        dur = 0.56
        n = int(sr * dur)
        buf = [0.0] * n
        _add_tone_burst(buf, 0.02, 0.34, 240.0, 980.0, amp=0.72, vib_hz=18.0, vib_depth=0.05, warmth=0.55)
        _add_band_noise(buf, rng, 0.35, 0.07, fc=2400, bw=900, amp=1.05, decay_mul=0.35)
        _add_bell(buf, 0.36, 0.19, 1380.0, amp=0.75, bright=0.40)
        return normalize_and_fade(buf)

    if sfx_id == "icy_wind":
        dur = 0.62
        n = int(sr * dur)
        buf = [0.0] * n
        _add_band_noise(buf, rng, 0.02, 0.56, fc=1100, bw=750, amp=0.88, decay_mul=0.90)
        _add_sweep(buf, 0.06, 0.42, 620, 1180, amp=0.32, exp_decay=1.6)
        for t0, f in ((0.18, 1760.0), (0.31, 2093.0), (0.43, 2637.0)):
            _add_bell(buf, t0, 0.20, f, amp=0.58, bright=0.35)
        return normalize_and_fade(buf)

    if sfx_id == "bubbles":
        dur = 0.62
        n = int(sr * dur)
        buf = [0.0] * n
        pops = [
            (0.03, 420, 980),
            (0.12, 520, 1220),
            (0.22, 460, 1120),
            (0.32, 610, 1480),
            (0.41, 700, 1650),
            (0.49, 820, 1900),
        ]
        for t0, f0, f1 in pops:
            _add_sweep(buf, t0, 0.085, f0, f1, amp=0.82, exp_decay=4.0)
        return normalize_and_fade(buf)

    if sfx_id == "quena_flute":
        dur = 0.68
        n = int(sr * dur)
        buf = [0.0] * n
        # 3 notas dulces de quena andina (Mi5 -> Sol5 -> La5) con soplo suave y vibrato
        notes = ((0.02, 0.19, 659.25, 0.72), (0.22, 0.19, 783.99, 0.78), (0.42, 0.24, 880.00, 0.82))
        for t0, d, freq, amp in notes:
            _add_tone_burst(buf, t0, d, freq, freq * 1.004, amp=amp, vib_hz=5.8, vib_depth=0.014, warmth=0.22)
            _add_band_noise(buf, rng, t0, d * 0.85, fc=freq * 1.8, bw=600, amp=0.18, decay_mul=0.9)
        return normalize_and_fade(buf)

    if sfx_id == "bear_growl":
        dur = 0.64
        n = int(sr * dur)
        buf = [0.0] * n
        for t0, d, f0, f1 in ((0.03, 0.24, 185.0, 235.0), (0.31, 0.28, 220.0, 175.0)):
            i0 = int(t0 * sr)
            m = min(n - i0, int(d * sr))
            ph = 0.0
            for k in range(m):
                t = k / float(sr)
                u = t / d
                am = 0.68 + 0.32 * math.sin(2.0 * math.pi * 22.0 * t)
                f = f0 + (f1 - f0) * u
                ph += 2.0 * math.pi * f / float(sr)
                env = min(1.0, t / 0.025) * min(1.0, (d - t) / 0.04) * am
                sig = (
                    0.70 * math.sin(ph)
                    + 0.60 * math.sin(2.0 * ph)
                    + 0.38 * math.sin(3.0 * ph)
                )
                buf[i0 + k] += 0.78 * env * sig
            _add_band_noise(buf, rng, t0, d, fc=620, bw=420, amp=0.48, decay_mul=0.65)
        return normalize_and_fade(buf)

    if sfx_id == "ball_bounce":
        dur = 0.66
        n = int(sr * dur)
        buf = [0.0] * n
        bounces = [(0.02, 0.13, 0.90), (0.21, 0.11, 0.72), (0.36, 0.09, 0.56), (0.48, 0.075, 0.42), (0.57, 0.06, 0.30)]
        for t0, d, a in bounces:
            _add_sweep(buf, t0, d, 240, 560, amp=a, exp_decay=2.8)
            _add_sweep(buf, t0, d * 0.6, 480, 920, amp=a * 0.35, exp_decay=3.5)
            _add_band_noise(buf, rng, t0, 0.03, fc=700, bw=500, amp=a * 0.38, decay_mul=0.45)
        return normalize_and_fade(buf)

    if sfx_id == "violin":
        dur = 0.68
        n = int(sr * dur)
        buf = [0.0] * n
        # 3 notas expresivas calidas con vibrato suave
        _add_tone_burst(buf, 0.02, 0.21, 440.0, 445.0, amp=0.65, vib_hz=6.0, vib_depth=0.015, warmth=0.52)
        _add_tone_burst(buf, 0.23, 0.21, 523.25, 528.0, amp=0.70, vib_hz=6.2, vib_depth=0.015, warmth=0.50)
        _add_tone_burst(buf, 0.44, 0.23, 659.25, 659.25, amp=0.75, vib_hz=6.5, vib_depth=0.018, warmth=0.48)
        return normalize_and_fade(buf)

    if sfx_id == "sizzle":
        dur = 0.60
        n = int(sr * dur)
        buf = [0.0] * n
        _add_band_noise(buf, rng, 0.02, 0.48, fc=2900, bw=1600, amp=0.95, decay_mul=0.95)
        _add_band_noise(buf, rng, 0.06, 0.42, fc=1950, bw=1200, amp=0.70, decay_mul=0.80)
        _add_bell(buf, 0.38, 0.21, 1480.0, amp=0.62, bright=0.38)
        return normalize_and_fade(buf)

    if sfx_id == "footsteps":
        dur = 0.56
        n = int(sr * dur)
        buf = [0.0] * n
        for idx, t0 in enumerate((0.03, 0.20, 0.37)):
            fc = 720 if idx % 2 == 0 else 860
            _add_band_noise(buf, rng, t0, 0.09, fc=fc, bw=480, amp=0.95, decay_mul=0.40)
            _add_sweep(buf, t0, 0.065, 310 + (idx % 2) * 50, 150, amp=0.78, exp_decay=5.0)
        return normalize_and_fade(buf)

    raise ValueError(f"Sin sintesis DSP para {sfx_id}")


def save_wav(path: Path, samples: List[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(EXTRA_SFX_SAMPLE_RATE)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def main() -> int:
    # Verificar cobertura 100% de las 54 entradas de ABC_EXTRA_BY_LETTER
    counts = {SFX_KIND_ANIMAL: 0, SFX_KIND_BASE: 0, SFX_KIND_EXTRA: 0}
    for _, s1, s2 in cat.ABC_EXTRA_BY_LETTER:
        for entry in (s1, s2):
            kind, idx = resolve_extra_sfx(str(entry["id"]), entry["reused"])
            counts[kind] += 1
            if kind == SFX_KIND_ANIMAL:
                assert 0 <= idx < len(gg.ANIMALS)
            elif kind == SFX_KIND_BASE:
                assert 0 <= idx < len(sfx.ABC_SFX_ORDER)
            else:
                assert 0 <= idx < len(EXTRA_SFX_IDS)
    assert sum(counts.values()) == 54

    OUT_HEADER.parent.mkdir(parents=True, exist_ok=True)
    OUT_PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    arrays_c: List[str] = []
    entries_c: List[str] = []
    total_adpcm_bytes = 0

    print(f"[SFX] Generando {len(EXTRA_SFX_IDS)} efectos extra ({EXTRA_SFX_SAMPLE_RATE} Hz IMA-ADPCM)...", flush=True)
    for eid in EXTRA_SFX_IDS:
        samples = synthesize_extra_sfx(eid)
        adpcm_bytes, sample_count = sfx.encode_ima_adpcm(samples)
        decoded = sfx.decode_ima_adpcm(adpcm_bytes, sample_count)
        save_wav(OUT_PREVIEW_DIR / f"{eid}.wav", decoded)

        total_adpcm_bytes += len(adpcm_bytes)
        arrays_c.append(sfx.format_c_array(f"sfx_abc_extra_{eid}", adpcm_bytes))
        entries_c.append(
            f"    {{ sfx_abc_extra_{eid}, {len(adpcm_bytes)}, {sample_count} }}, // {eid}"
        )
        dur = sample_count / float(EXTRA_SFX_SAMPLE_RATE)
        rms = math.sqrt(sum(x * x for x in decoded) / max(1, len(decoded)))
        pk = max(abs(x) for x in decoded)
        print(f"  [OK] {eid:15s}: {len(adpcm_bytes):4d} B ADPCM ({dur:.2f}s, peak={pk}, RMS={rms:.0f})", flush=True)

    header = f"""#ifndef ABC_EXTRA_SFX_H
#define ABC_EXTRA_SFX_H

// ==============================================================================
// ARCHIVO GENERADO AUTOMATICAMENTE POR tools/prepare_abc_extra_sfx.py
// Banco compacto de 16 SFX DSP en IMA-ADPCM 4-bit ({EXTRA_SFX_SAMPLE_RATE} Hz) en PROGMEM
// para los Slots 1 y 2 del Modo Abecedario (0 bytes extra en LittleFS).
// ==============================================================================

#include <stdint.h>
#ifdef ARDUINO
#include <pgmspace.h>
#else
#ifndef PROGMEM
#define PROGMEM
#endif
#endif

#define ABC_EXTRA_SFX_SAMPLE_RATE {EXTRA_SFX_SAMPLE_RATE}

typedef struct {{
    const uint8_t* adpcm_data;
    uint32_t adpcm_len;
    uint32_t sample_count;
}} AbcExtraSfxAsset;

{chr(10).join(arrays_c)}

static const uint8_t ABC_EXTRA_SFX_COUNT = {len(EXTRA_SFX_IDS)};

static const AbcExtraSfxAsset ABC_EXTRA_SFX[ABC_EXTRA_SFX_COUNT] = {{
{chr(10).join(entries_c)}
}};

#endif // ABC_EXTRA_SFX_H
"""
    OUT_HEADER.write_text(header, encoding="utf-8")
    print(f"[OK] Generado: {OUT_HEADER} ({len(EXTRA_SFX_IDS)} ADPCM = {total_adpcm_bytes / 1024:.1f} KB PROGMEM)")
    print(f"[OK] Cobertura 54/54 items: animal={counts[0]}, base_sfx={counts[1]}, extra_sfx={counts[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
