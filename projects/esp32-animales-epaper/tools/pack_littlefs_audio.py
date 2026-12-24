#!/usr/bin/env python3
"""
Empaqueta los 127 archivos .adp chicos de LittleFS en un unico data/audio_pack.bin
(formato APK1) SIN recodificar ni un solo sample (calidad 100% bit-identica).

Elimina fragmentacion de bloques 4K (~260 KB ahorrados) y borra el obsoleto
data/abc/de.adp (no referenciado por el firmware).

Formato APK1:
  - Header (8 B): "APK1" (4 B) + uint16 count (LE) + uint16 reserved (0)
  - Indice ordenado alfabeticamente (count * 36 B):
      char key[28] (NUL-padded, ej. "/letters/a", "/names/perro", "/nums/1")
      uint32 offset (LE)
      uint32 length (LE)
  - Datos: blobs ADP1 concatenados tal cual.
"""

from __future__ import annotations

import shutil
import struct
import sys
from pathlib import Path
from typing import List, Tuple

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import compress_littlefs_adpcm as cla  # noqa: E402

ROOT_DIR = TOOLS_DIR.parent
DATA_DIR = ROOT_DIR / "data"
OUT_PACK = DATA_DIR / "audio_pack.bin"
KEY_LEN = 28
ENTRY_SIZE = KEY_LEN + 8  # 36 bytes
HEADER_SIZE = 8


def collect_entries() -> List[Tuple[str, Path]]:
    entries: List[Tuple[str, Path]] = []

    for sub in ("letters", "names", "nums", "sounds"):
        d = DATA_DIR / sub
        if not d.exists():
            continue
        for fp in sorted(d.glob("*.adp")):
            key = f"/{sub}/{fp.stem}"
            entries.append((key, fp))

    extras = [
        ("/abc/modo_abc", DATA_DIR / "abc" / "modo_abc.adp"),
        ("/abc/modo_animales", DATA_DIR / "abc" / "modo_animales.adp"),
        ("/songs/modo_canciones", DATA_DIR / "songs" / "modo_canciones.adp"),
    ]
    for key, fp in extras:
        if fp.exists():
            entries.append((key, fp))

    entries.sort(key=lambda item: item[0])
    return entries


def read_pack_index(pack_path: Path) -> List[Tuple[str, int, int]]:
    raw = pack_path.read_bytes()
    assert raw[:4] == b"APK1", "Magic APK1 invalido"
    count, _ = struct.unpack_from("<HH", raw, 4)
    out = []
    pos = HEADER_SIZE
    for _ in range(count):
        k_bytes = raw[pos:pos + KEY_LEN]
        key = k_bytes.split(b"\x00", 1)[0].decode("ascii")
        off, length = struct.unpack_from("<II", raw, pos + KEY_LEN)
        out.append((key, off, length))
        pos += ENTRY_SIZE
    return out


def main() -> int:
    entries = collect_entries()
    if not entries:
        print("[ERR] No se encontraron archivos .adp chicos para empaquetar.")
        return 1

    # Validar claves y contenido ADP1 antes de escribir o borrar nada
    blobs: List[Tuple[str, Path, bytes]] = []
    total_4k_before = 0
    for key, fp in entries:
        key_b = key.encode("ascii")
        if len(key_b) >= KEY_LEN:
            raise ValueError(f"Clave demasiado larga ({len(key_b)} >= {KEY_LEN}): {key}")
        data = fp.read_bytes()
        if data[:4] != b"ADP1" or len(data) <= 12:
            raise ValueError(f"Archivo ADP1 invalido: {fp}")
        sr, sc = struct.unpack_from("<II", data, 4)
        if not (8000 <= sr <= 48000 and sc > 0):
            raise ValueError(f"Cabecera ADP1 fuera de rango en {fp}: sr={sr} sc={sc}")
        total_4k_before += ((len(data) + 4095) // 4096) * 4096
        blobs.append((key, fp, data))

    data_offset = HEADER_SIZE + len(blobs) * ENTRY_SIZE
    header = struct.pack("<4sHH", b"APK1", len(blobs), 0)
    index_buf = bytearray()
    payload = bytearray()

    for key, _fp, data in blobs:
        k_padded = key.encode("ascii").ljust(KEY_LEN, b"\x00")
        index_buf.extend(k_padded)
        index_buf.extend(struct.pack("<II", data_offset + len(payload), len(data)))
        payload.extend(data)

    pack_bytes = header + bytes(index_buf) + bytes(payload)
    OUT_PACK.write_bytes(pack_bytes)

    # Verificar el pack recien escrito decodificando las muestras de control
    idx = read_pack_index(OUT_PACK)
    assert len(idx) == len(blobs)
    keys = [k for k, _, _ in idx]
    assert keys == sorted(keys), "Indice APK1 no esta ordenado"
    for (key, off, length), (exp_key, _fp, exp_data) in zip(idx, blobs):
        assert key == exp_key
        chunk = pack_bytes[off:off + length]
        assert chunk == exp_data
        # Validar que el blob ADP1 sea decodificable
        sr, sc = struct.unpack_from("<II", chunk, 4)
        expected_min_bytes = 12 + (sc + 1) // 2
        assert len(chunk) >= expected_min_bytes

    # Borrar obsoleto data/abc/de.adp si existe
    obsolete_de = DATA_DIR / "abc" / "de.adp"
    if obsolete_de.exists():
        obsolete_de.unlink()
        print(f"[DEL] Obsoleto eliminado: {obsolete_de}")

    # Borrar los 127 .adp ya empaquetados y carpetas vacias
    for _key, fp, _data in blobs:
        fp.unlink()
    for sub in ("letters", "names", "nums", "sounds"):
        d = DATA_DIR / sub
        if d.exists() and not any(d.iterdir()):
            shutil.rmtree(d)

    pack_4k = ((len(pack_bytes) + 4095) // 4096) * 4096
    print(f"[OK] {OUT_PACK}: {len(blobs)} clips, {len(pack_bytes)/1024:.1f} KB raw ({pack_4k/1024:.1f} KB 4K)")
    print(f"[OK] Antes (archivos sueltos 4K): {total_4k_before/1024:.1f} KB -> Ahorro: {(total_4k_before - pack_4k)/1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
