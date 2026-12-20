#!/usr/bin/env python3
"""
Comprime los audios PCM WAV existentes en LittleFS (data/) a formato binario
ADP1 (IMA-ADPCM 4-bit @ 16 kHz) reduciendo el peso de ~3.5 MB a ~0.9 MB,
dejando espacio amplio en LittleFS para canciones y numeros a 16 kHz.

Los WAV originales se respaldan fuera de data/ en tools/.wav_backup/.

Uso:
  python tools/compress_littlefs_adpcm.py
"""

from __future__ import annotations

import math
import shutil
import struct
import sys
import wave
from pathlib import Path
from typing import List, Tuple

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import prepare_abc_sfx as sfx  # noqa: E402

ROOT_DIR = TOOLS_DIR.parent
DATA_DIR = ROOT_DIR / "data"
BACKUP_DIR = TOOLS_DIR / ".wav_backup"
TARGET_SUBDIRS = ["sounds", "letters", "names", "abc"]


def write_adp_file(path: Path, samples: List[int], sample_rate: int = 16000) -> Tuple[int, int]:
    """Codifica PCM 16-bit a IMA-ADPCM 4-bit y escribe cabecera ADP1 (12 bytes) + payload."""
    adpcm_bytes, sample_count = sfx.encode_ima_adpcm(samples)
    header = b"ADP1" + struct.pack("<II", sample_rate, sample_count)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + adpcm_bytes)
    return len(header) + len(adpcm_bytes), sample_count


def read_adp_file(path: Path) -> Tuple[int, int, List[int]]:
    """Lee un archivo ADP1 y devuelve (sample_rate, sample_count, muestras_decodificadas)."""
    raw = path.read_bytes()
    if len(raw) < 12 or raw[:4] != b"ADP1":
        raise ValueError(f"Cabecera ADP1 invalida en {path}")
    sample_rate, sample_count = struct.unpack("<II", raw[4:12])
    payload = raw[12:]
    decoded = sfx.decode_ima_adpcm(payload, sample_count)
    return sample_rate, sample_count, decoded


def convert_wav_to_adp(wav_path: Path, backup_root: Path = BACKUP_DIR) -> Tuple[int, int]:
    """Respalda el WAV, genera <stem>.adp y elimina el .wav de data/."""
    rel = wav_path.relative_to(DATA_DIR)
    backup_path = backup_root / rel
    if not backup_path.exists():
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(wav_path, backup_path)

    with wave.open(str(wav_path), "rb") as wf:
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2:
            raise ValueError(f"{wav_path}: se esperaba Mono 16-bit")
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())

    samples = list(struct.unpack(f"<{len(raw) // 2}h", raw))
    adp_path = wav_path.with_suffix(".adp")
    adp_size, sample_count = write_adp_file(adp_path, samples, sr)

    _, _, decoded = read_adp_file(adp_path)
    peak = max((abs(s) for s in decoded), default=0)
    rms = math.sqrt(sum(x * x for x in decoded) / max(1, len(decoded)))
    if peak <= 10000 or rms < 2400:
        raise ValueError(f"{adp_path}: nivel bajo tras compresion (peak={peak}, rms={rms:.1f})")

    orig_size = wav_path.stat().st_size
    wav_path.unlink()
    return orig_size, adp_size


def main() -> int:
    total_orig = 0
    total_adp = 0
    converted = 0

    for sub in TARGET_SUBDIRS:
        folder = DATA_DIR / sub
        if not folder.exists():
            continue
        wavs = sorted(folder.glob("*.wav"))
        for wav_path in wavs:
            orig_sz, adp_sz = convert_wav_to_adp(wav_path)
            total_orig += orig_sz
            total_adp += adp_sz
            converted += 1

    print(
        f"[OK] Comprimidos {converted} WAVs -> .adp: "
        f"{total_orig / 1024:.1f} KB -> {total_adp / 1024:.1f} KB "
        f"(ahorro {(total_orig - total_adp) / 1024:.1f} KB)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
