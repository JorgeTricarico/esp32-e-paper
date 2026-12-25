#!/usr/bin/env python3
"""
Actualiza in-place clips especificos dentro de data/audio_pack.bin (formato APK1 + ADP1
IMA-ADPCM 4-bit @ 16 kHz) preservando bit-identicos todos los demas clips.

Uso:
  python tools/update_audio_pack.py tortuga=ruta/a/tortuga.wav cerdo=ruta/a/cerdo.wav
"""

from __future__ import annotations

import math
import shutil
import struct
import sys
import wave
from pathlib import Path
from typing import Dict, List, Tuple

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import pack_littlefs_audio as pla  # noqa: E402
import prepare_abc_sfx as sfx  # noqa: E402

ROOT_DIR = TOOLS_DIR.parent
PACK_PATH = ROOT_DIR / "data" / "audio_pack.bin"
BACKUP_SOUNDS_DIR = TOOLS_DIR / ".wav_backup" / "sounds"
RAW_AUDIO_DIR = ROOT_DIR / "assets" / "raw_audio"


def encode_wav_to_adp1(wav_path: Path) -> Tuple[bytes, int, int, float, int]:
    with wave.open(str(wav_path), "rb") as wf:
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2:
            raise ValueError(f"{wav_path}: debe ser Mono 16-bit")
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    samples = list(struct.unpack(f"<{len(raw) // 2}h", raw))
    adpcm, sc = sfx.encode_ima_adpcm(samples)
    blob = b"ADP1" + struct.pack("<II", sr, sc) + adpcm
    dec = sfx.decode_ima_adpcm(adpcm, sc)
    peak = max((abs(x) for x in dec), default=0)
    rms = math.sqrt(sum(x * x for x in dec) / max(1, len(dec)))
    return blob, sr, sc, rms, peak


def main() -> int:
    updates: Dict[str, Path] = {}
    for arg in sys.argv[1:]:
        if "=" not in arg:
            print(f"[ERR] Argumento invalido: {arg} (usar id=ruta.wav)")
            return 1
        aid, p_str = arg.split("=", 1)
        p = Path(p_str)
        if not p.exists():
            print(f"[ERR] No existe: {p}")
            return 1
        updates[f"/sounds/{aid.strip()}"] = p

    if not updates:
        print("Uso: python tools/update_audio_pack.py tortuga=tortuga.wav ...")
        return 1

    raw_pack = PACK_PATH.read_bytes()
    idx_list = pla.read_pack_index(PACK_PATH)
    items: Dict[str, bytes] = {}
    for key, off, length in idx_list:
        items[key] = raw_pack[off:off + length]

    BACKUP_SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    RAW_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    for key, wav_path in updates.items():
        if key not in items:
            print(f"[ERR] Clave no encontrada en audio_pack.bin: {key}")
            return 1
        blob, sr, sc, rms, peak = encode_wav_to_adp1(wav_path)
        items[key] = blob
        aid = key.rsplit("/", 1)[1]
        shutil.copy2(wav_path, BACKUP_SOUNDS_DIR / f"{aid}.wav")
        shutil.copy2(wav_path, RAW_AUDIO_DIR / f"{aid}.wav")
        print(f"  [OK] {key:18s}: {len(blob):5d} B ADP1 ({sc/sr:.2f}s, {sr} Hz, peak={peak}, RMS={rms:.0f})")

    sorted_keys = sorted(items.keys())
    data_offset = pla.HEADER_SIZE + len(sorted_keys) * pla.ENTRY_SIZE
    header = struct.pack("<4sHH", b"APK1", len(sorted_keys), 0)
    index_buf = bytearray()
    payload = bytearray()
    for key in sorted_keys:
        data = items[key]
        index_buf.extend(key.encode("ascii").ljust(pla.KEY_LEN, b"\x00"))
        index_buf.extend(struct.pack("<II", data_offset + len(payload), len(data)))
        payload.extend(data)

    new_pack = header + bytes(index_buf) + bytes(payload)
    PACK_PATH.write_bytes(new_pack)
    check = pla.read_pack_index(PACK_PATH)
    assert len(check) == len(sorted_keys)
    print(f"[OK] Actualizado {PACK_PATH} ({len(check)} clips, {len(new_pack)/1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
