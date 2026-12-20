#!/usr/bin/env python3
"""
Genera audios de voz humana consistente (Google TTS Latino es-419, voz única)
para las 27 letras del abecedario (data/letters/*.wav), los 42 nombres
(data/names/*.wav: 24 animales + 18 palabras ABC) y los clips del modo ABC
(data/abc/*.wav: de.wav, modo_abc.wav, modo_animales.wav) en formato PCM
16 kHz, 16-bit, Mono, -1 dBFS con pre-roll limpio.

Mantiene también synthesize_piper() para el Studio local (tools/studio_server.py).
"""

from __future__ import annotations

import math
import shutil
import struct
import subprocess
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path
from typing import List, Optional, Tuple

SAMPLE_RATE_OUT = 16000
TARGET_PEAK = int(32767 * (10 ** (-1.0 / 20.0)))  # -1 dBFS (~29204)
LITTLEFS_BLOCK_SIZE = 4096
LITTLEFS_LIMIT_KB = 3800.0  # Margen comodo bajo 3,968 KB de particion LittleFS

ROOT_DIR = Path(__file__).resolve().parent.parent
VOICES_DIR = ROOT_DIR / "tools" / "voices"
OUT_LETTERS_DIR = ROOT_DIR / "data" / "letters"
OUT_NAMES_DIR = ROOT_DIR / "data" / "names"
OUT_ABC_DIR = ROOT_DIR / "data" / "abc"

LETTER_TEMPO = 0.95
WORD_TEMPO = 0.84
ABC_MODE_TEMPO = 0.92

LETTER_ITEMS: List[Tuple[str, str]] = [
    ("a", "a."), ("b", "Ve larga"), ("c", "Ce"), ("d", "De"), ("e", "E"),
    ("f", "Efe"), ("g", "Ge"), ("h", "Hache"), ("i", "I"), ("j", "Jota"),
    ("k", "Ka"), ("l", "Ele"), ("m", "Eme"), ("n", "Ene"), ("ny", "Eñe."),
    ("o", "O"), ("p", "Pe"), ("q", "Cu"), ("r", "Erre"), ("s", "Ese"),
    ("t", "Te"), ("u", "U"), ("v", "Ve corta"), ("w", "Doble ve"),
    ("x", "Equis"), ("y", "I griega"), ("z", "Zeta"),
]

NAME_ITEMS: List[Tuple[str, str]] = [
    ("perro", "Perro"), ("gorrion", "Gorrión"), ("gato", "Gato"), ("benteveo", "Benteveo"),
    ("vaca", "Vaca"), ("hornero", "Hornero"), ("pato", "Pato"), ("tero", "Tero"),
    ("leon", "León"), ("colibri", "Colibrí"), ("oveja", "Oveja"), ("lechuza", "Lechuza"),
    ("sapo", "Sapo"), ("jirafa", "Jirafa"), ("elefante", "Elefante"), ("tortuga", "Tortuga"),
    ("mono", "Mono"), ("zorro", "Zorro"), ("caballo", "Caballo"), ("tigre", "Tigre"),
    ("grillo", "Grillo"), ("cerdo", "Cerdo"), ("esqueleto", "Esqueleto"), ("monstruo", "Monstruo"),
]

ABC_NEW_NAME_ITEMS: List[Tuple[str, str]] = [
    ("avion", "Avión"), ("barco", "Barco"), ("casa", "Casa"), ("dado", "Dado"),
    ("foca", "Foca"), ("helado", "Helado"), ("isla", "Isla"), ("koala", "Koala"),
    ("nube", "Nube"), ("nandu", "Ñandú"), ("queso", "Queso"), ("reloj", "Reloj"),
    ("sol", "Sol"), ("taza", "Taza"), ("uva", "Uva"), ("waffle", "Guafle"),
    ("xilofono", "Xilofón"), ("yoyo", "Yoyó"),
]

ALL_NAME_ITEMS: List[Tuple[str, str]] = NAME_ITEMS + ABC_NEW_NAME_ITEMS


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


def _normalize_wav(tmp_16k: Path, dst_wav: Path) -> float:
    with wave.open(str(tmp_16k), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    samples = list(struct.unpack(f"<{len(raw) // 2}h", raw))
    peak = max((abs(s) for s in samples), default=0)
    if peak > 0:
        scale = TARGET_PEAK / float(peak)
        samples = [max(-32768, min(32767, int(s * scale))) for s in samples]

    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE_OUT)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))

    return math.sqrt(sum(x * x for x in samples) / max(1, len(samples)))


def synthesize_piper(voice, ffmpeg: str, text: str, dst_wav: Path, length_scale: float) -> float:
    from piper import SynthesisConfig
    tmp_raw = dst_wav.with_suffix(".piper.wav")
    tmp_16k = dst_wav.with_suffix(".16k.wav")

    cfg = SynthesisConfig(length_scale=length_scale, noise_scale=0.35, noise_w_scale=0.35)
    with wave.open(str(tmp_raw), "wb") as wf:
        voice.synthesize_wav(text, wf, syn_config=cfg)

    af = (
        "highpass=f=90,"
        "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.035:start_threshold=-48dB,"
        "afade=t=in:st=0:d=0.005,"
        "acompressor=threshold=-18dB:ratio=3:attack=5:release=80:makeup=4dB,"
        "apad=pad_dur=0.07"
    )
    cmd = [
        ffmpeg, "-y", "-i", str(tmp_raw),
        "-af", af,
        "-ar", str(SAMPLE_RATE_OUT), "-ac", "1", "-sample_fmt", "s16",
        str(tmp_16k),
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    tmp_raw.unlink(missing_ok=True)
    try:
        return _normalize_wav(tmp_16k, dst_wav)
    finally:
        tmp_16k.unlink(missing_ok=True)


def wav_duration_sec(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())


def synthesize_gtts(
    ffmpeg: str,
    text: str,
    dst_wav: Path,
    tempo: float,
    tl: str = "es-419",
    pad_dur: float = 0.04,
) -> float:
    url = (
        "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob"
        f"&tl={urllib.parse.quote(tl)}&q={urllib.parse.quote(text)}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    tmp_mp3 = dst_wav.with_suffix(".gtts.mp3")
    tmp_16k = dst_wav.with_suffix(".16k.wav")

    with urllib.request.urlopen(req, timeout=15) as r:
        tmp_mp3.write_bytes(r.read())

    filters = [
        "highpass=f=85",
        "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.035:start_threshold=-54dB",
        "afade=t=in:st=0:d=0.005",
    ]
    if abs(tempo - 1.0) >= 0.03:
        t = max(0.5, min(2.0, tempo))
        filters.append(f"atempo={t:.2f}")
    filters.append("acompressor=threshold=-20dB:ratio=4:attack=5:release=70:makeup=5dB")
    filters.append(f"apad=pad_dur={pad_dur:.2f}")

    cmd = [
        ffmpeg, "-y", "-i", str(tmp_mp3),
        "-af", ",".join(filters),
        "-ar", str(SAMPLE_RATE_OUT), "-ac", "1", "-sample_fmt", "s16",
        str(tmp_16k),
    ]
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        return _normalize_wav(tmp_16k, dst_wav)
    finally:
        tmp_mp3.unlink(missing_ok=True)
        tmp_16k.unlink(missing_ok=True)


def synthesize_de_wav(ffmpeg: str, dst_wav: Path) -> Tuple[float, float]:
    """Sintetiza 'de casa' con gTTS es-419, recorta la silaba 'de' y normaliza a -1 dBFS."""
    url = (
        "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob"
        f"&tl={urllib.parse.quote('es-419')}&q={urllib.parse.quote('de casa')}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    tmp_mp3 = dst_wav.with_suffix(".gtts.mp3")
    tmp_16k = dst_wav.with_suffix(".16k.wav")

    with urllib.request.urlopen(req, timeout=15) as r:
        tmp_mp3.write_bytes(r.read())

    filters = [
        "highpass=f=85",
        "silenceremove=start_periods=1:start_duration=0.01:start_silence=0.035:start_threshold=-54dB",
        "afade=t=in:st=0:d=0.005",
        "atempo=0.95",
        "acompressor=threshold=-20dB:ratio=4:attack=5:release=70:makeup=5dB",
        "atrim=0:0.16",
        "afade=t=out:st=0.135:d=0.025",
        "apad=pad_dur=0.03",
    ]
    cmd = [
        ffmpeg, "-y", "-i", str(tmp_mp3),
        "-af", ",".join(filters),
        "-ar", str(SAMPLE_RATE_OUT), "-ac", "1", "-sample_fmt", "s16",
        str(tmp_16k),
    ]
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        rms = _normalize_wav(tmp_16k, dst_wav)
    finally:
        tmp_mp3.unlink(missing_ok=True)
        tmp_16k.unlink(missing_ok=True)

    dur = wav_duration_sec(dst_wav)
    if not (0.14 <= dur <= 0.22):
        raise RuntimeError(f"de.wav fuera de rango esperado (0.14..0.22s): {dur:.3f}s")
    return rms, dur


def measure_data_usage() -> Tuple[int, float, dict[str, Tuple[int, int, float]]]:
    data_root = ROOT_DIR / "data"
    raw_total = 0
    blk_total = 0
    breakdown: dict[str, Tuple[int, int, float]] = {}

    for sub in sorted(p for p in data_root.iterdir() if p.is_dir()):
        files = [f for f in sub.iterdir() if f.is_file()]
        sub_raw = sum(f.stat().st_size for f in files)
        sub_blk = sum(
            ((f.stat().st_size + LITTLEFS_BLOCK_SIZE - 1) // LITTLEFS_BLOCK_SIZE) * LITTLEFS_BLOCK_SIZE
            for f in files
        )
        raw_total += sub_raw
        blk_total += sub_blk
        breakdown[sub.name] = (len(files), sub_raw, sub_blk / 1024.0)

    return raw_total, blk_total / 1024.0, breakdown


def generate_all(ffmpeg: str, pad_dur: float = 0.04) -> None:
    # Limpiar audios previos en letters/, names/ y abc/ para evitar mezclas de voces
    for d in (OUT_LETTERS_DIR, OUT_NAMES_DIR, OUT_ABC_DIR):
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.wav"):
            old.unlink()

    print(f"[TTS] Generando {len(LETTER_ITEMS)} letras (gtts es-419, tempo={LETTER_TEMPO}, pad={pad_dur:.2f}s)...", flush=True)
    for key, spoken in LETTER_ITEMS:
        dst = OUT_LETTERS_DIR / f"{key}.wav"
        rms = synthesize_gtts(ffmpeg, spoken, dst, tempo=LETTER_TEMPO, tl="es-419", pad_dur=pad_dur)
        dur = wav_duration_sec(dst)
        print(f"  [OK] {key}.wav <- '{spoken}' ({dst.stat().st_size} B, {dur:.2f}s, RMS={rms:.0f})")

    print(f"[TTS] Generando {len(ALL_NAME_ITEMS)} nombres (gtts es-419, tempo={WORD_TEMPO}, pad={pad_dur:.2f}s)...", flush=True)
    for key, spoken in ALL_NAME_ITEMS:
        dst = OUT_NAMES_DIR / f"{key}.wav"
        rms = synthesize_gtts(ffmpeg, spoken, dst, tempo=WORD_TEMPO, tl="es-419", pad_dur=pad_dur)
        dur = wav_duration_sec(dst)
        print(f"  [OK] {key}.wav <- '{spoken}' ({dst.stat().st_size} B, {dur:.2f}s, RMS={rms:.0f})")

    print("[TTS] Generando 3 clips ABC en data/abc/ (gtts es-419)...", flush=True)
    de_dst = OUT_ABC_DIR / "de.wav"
    de_rms, de_dur = synthesize_de_wav(ffmpeg, de_dst)
    print(f"  [OK] de.wav <- 'de casa' [recortado] ({de_dst.stat().st_size} B, {de_dur:.3f}s, RMS={de_rms:.0f})")

    for key, spoken in [("modo_abc", "¡Modo abecedario!"), ("modo_animales", "¡Modo animales!")]:
        dst = OUT_ABC_DIR / f"{key}.wav"
        rms = synthesize_gtts(ffmpeg, spoken, dst, tempo=ABC_MODE_TEMPO, tl="es-419", pad_dur=pad_dur)
        dur = wav_duration_sec(dst)
        print(f"  [OK] {key}.wav <- '{spoken}' ({dst.stat().st_size} B, {dur:.2f}s, RMS={rms:.0f})")


def main() -> int:
    ffmpeg = find_real_ffmpeg()
    if not ffmpeg:
        print("[ERR] No se encontro ffmpeg real.")
        return 1

    generate_all(ffmpeg, pad_dur=0.04)
    raw_total, blk_kb, breakdown = measure_data_usage()

    if blk_kb >= 3750.0:
        print(f"[WARN] data/ con bloques 4KB = {blk_kb:.1f} KB >= 3750 KB; regenerando con apad=0.02s...", flush=True)
        generate_all(ffmpeg, pad_dur=0.02)
        raw_total, blk_kb, breakdown = measure_data_usage()

    print("\n=== RESUMEN LITTLEFS data/ ===")
    for name, (count, sub_raw, sub_blk_kb) in breakdown.items():
        print(f"  {name:10s}: {count:2d} archivos | raw {sub_raw / 1024.0:7.1f} KB | bloques 4KB {sub_blk_kb:7.1f} KB")
    print(f"  TOTAL     : raw {raw_total / 1024.0:7.1f} KB | bloques 4KB {blk_kb:7.1f} KB (limite {LITTLEFS_LIMIT_KB:.0f} KB / 3968 KB)")

    if blk_kb >= LITTLEFS_LIMIT_KB:
        print("[ERR] El tamano en LittleFS supera el umbral seguro de 3,800 KB.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
