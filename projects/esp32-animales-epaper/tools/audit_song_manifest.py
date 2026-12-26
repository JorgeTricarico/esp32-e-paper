#!/usr/bin/env python3
"""Linter ejecutable para auditar el pack de cancion ESP32 e-Paper (SSD1681, 200x128 1-bit).
Valida binarios, zlib9 <= 4096 B, tinta 6-24%, margen limpio 4 px, backdrop_group aislado,
full_refresh al cambiar escenario, cadencias >= 520 ms, cobertura oneshot 75-95%,
coalescencia cue_ds +/-2 ds y limites de texto en parts[].

Uso:
  python tools/audit_song_manifest.py --song <id>
  python tools/audit_song_manifest.py   # modo legado (manifest_patch.json en raiz)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import zlib
from pathlib import Path

import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOOLS_DIR.parent


def unpack_1bit_msb(raw: bytes, w: int = 200, h: int = 128) -> np.ndarray:
    bits = np.unpackbits(np.frombuffer(raw, dtype=np.uint8), bitorder="big")
    return bits.reshape((h, w))  # 1=White, 0=Black


def audit_song(m: dict, audit: dict, frames_base_dir: Path, allow_25_warn: bool = False) -> int:
    errors = []
    warnings = []

    song_id = m["id"]
    dur = float(m["duration_sec"])
    frame_groups = {}

    # 1. Validate binary frames
    for item in audit["frames"]:
        idx = item["index"]
        rel_file = item["file"]
        bin_path = frames_base_dir / rel_file
        if not bin_path.exists():
            # Fallback si el path ya incluye subdirectorio relativo a ROOT_DIR
            alt_path = ROOT_DIR / rel_file
            if alt_path.exists():
                bin_path = alt_path
            else:
                errors.append(f"Falta binario {rel_file} (buscado en {bin_path})")
                continue
        raw = bin_path.read_bytes()
        if len(raw) != 3200:
            errors.append(f"{rel_file}: len={len(raw)} != 3200")
        z = zlib.compress(raw, level=9)
        if len(z) > 4096:
            errors.append(f"{rel_file}: zlib9={len(z)} > 4096 B")
        bits = unpack_1bit_msb(raw)
        ink_pct = float((bits == 0).mean() * 100.0)
        if not (6.0 <= ink_pct <= 24.0):
            errors.append(f"{rel_file}: ink_pct={ink_pct:.2f}% fuera de [6%, 24%]")
        border_black = int(
            (bits[:4, :] == 0).sum() + (bits[-4:, :] == 0).sum() +
            (bits[:, :4] == 0).sum() + (bits[:, -4:] == 0).sum()
        )
        if border_black != 0:
            errors.append(f"{rel_file}: {border_black} px negros en margen de 4 px")
        frame_groups[idx] = item["backdrop_group"]

    # 2. Validate parts[]
    parts = m.get("parts", [])
    if len(parts) < 4:
        errors.append(f"parts[] tiene {len(parts)} entradas (minimo 4)")
    prev_pct = -1
    part_ds_list = []
    for i, p in enumerate(parts):
        pct = p["cue_pct"]
        sec = float(p.get("cue_sec", (pct / 100.0) * dur))
        if i == 0 and pct != 0:
            errors.append("parts[0].cue_pct debe ser 0")
        if not (0 <= pct <= 98):
            errors.append(f"parts[{i}].cue_pct={pct} fuera de 0..98")
        if pct <= prev_pct:
            errors.append(f"parts[{i}].cue_pct={pct} no es estrictamente creciente")
        prev_pct = pct
        part_ds_list.append(round(sec * 10))
        lines = p.get("lines", [])
        if not (1 <= len(lines) <= 3):
            errors.append(f"parts[{i}] tiene {len(lines)} lineas (max 3)")
        for li, line in enumerate(lines):
            if allow_25_warn:
                if len(line) > 25:
                    errors.append(f"parts[{i}].lines[{li}] tiene {len(line)} chars (>25): {line!r}")
                elif len(line) > 22:
                    warnings.append(f"parts[{i}].lines[{li}] tiene {len(line)} chars (23..25): {line!r}")
            else:
                if len(line) > 22:
                    errors.append(f"parts[{i}].lines[{li}] tiene {len(line)} chars (>22): {line!r}")

    # 3. Validate acts[]
    acts = m.get("acts", [])
    if not acts:
        errors.append("acts[] vacio")
    if acts and acts[0]["cue_pct"] != 0:
        errors.append("acts[0].cue_pct debe ser 0")

    prev_group = None
    for i, a in enumerate(acts):
        grp = a["backdrop_group"]
        frames = a["frames"]
        interval = a["frame_interval_ms"]
        fg = bool(a.get("fast_ghost", False))
        oshot = bool(a.get("oneshot", False))
        full_r = bool(a.get("full_refresh", False))

        if not (1 <= len(frames) <= 32):
            errors.append(f"acts[{i}].frames longitud {len(frames)} fuera de 1..32")
        # Backdrop isolation
        for fi in frames:
            if frame_groups.get(fi) != grp:
                errors.append(f"acts[{i}]: frame {fi} pertenece a {frame_groups.get(fi)!r}, no a {grp!r}")
        # Full refresh on backdrop change
        if prev_group is not None and grp != prev_group and not full_r:
            errors.append(f"acts[{i}]: cambia backdrop_group ({prev_group}->{grp}) sin full_refresh=true")
        prev_group = grp

        # Cadence checks
        if interval < 520:
            errors.append(f"acts[{i}]: frame_interval_ms={interval} < 520 ms")
        if fg and not (520 <= interval <= 600):
            errors.append(f"acts[{i}]: fast_ghost con interval={interval} fuera de 520..600 ms")
        if (not fg) and interval < 650:
            errors.append(f"acts[{i}]: parcial normal con interval={interval} < 650 ms")

        # Oneshot coverage check (75%..95%)
        act_start = float(a.get("cue_sec", (a["cue_pct"] / 100.0) * dur))
        if i + 1 < len(acts):
            act_end = float(acts[i + 1].get("cue_sec", (acts[i + 1]["cue_pct"] / 100.0) * dur))
        else:
            act_end = dur
        act_dur = act_end - act_start
        if oshot:
            seq_dur = len(frames) * (interval / 1000.0)
            cov = seq_dur / act_dur * 100.0
            if not (75.0 <= cov <= 95.0):
                errors.append(f"acts[{i}]: oneshot cobertura={cov:.1f}% fuera de 75..95%")

        # Coalescence check against parts[]
        act_ds = round(act_start * 10)
        min_diff = min(abs(act_ds - pds) for pds in part_ds_list)
        if min_diff > 2:
            errors.append(f"acts[{i}] (cue_ds={act_ds}) desalineado > 2 ds de parts[] (min_diff={min_diff})")

    print(f"=== AUDITORIA SONG PACK: {song_id} ===")
    print(f"Frames: {len(audit['frames'])} | Total zlib9: {audit['total_zlib_bytes']} B | Acts: {len(acts)} | Parts: {len(parts)}")
    if warnings:
        for w in warnings:
            print("WARN:", w)
    if errors:
        for e in errors:
            print("FAIL:", e)
        return 1
    print("PASS: Todas las reglas de hardware SSD1681, memoria, cadencia y coalescencia aprobadas (0 errores).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Auditor de packs de canciones e-Paper")
    parser.add_argument("--song", help="ID de la cancion en song_lyrics_manifest.json")
    args = parser.parse_args()

    if args.song:
        manifest_path = TOOLS_DIR / "song_lyrics_manifest.json"
        audit_path = ROOT_DIR / "assets" / "song_scenes" / args.song / "frame_audit.json"
        if not audit_path.exists():
            print(f"[ERR] No existe {audit_path}")
            return 1
        manifest_list = json.loads(manifest_path.read_text(encoding="utf-8"))
        by_id = {entry["id"]: entry for entry in manifest_list}
        if args.song not in by_id:
            print(f"[ERR] '{args.song}' no encontrado en {manifest_path}")
            return 1
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        return audit_song(
            by_id[args.song],
            audit,
            frames_base_dir=ROOT_DIR / "assets" / "song_scenes" / args.song,
            allow_25_warn=True,
        )

    # Modo legado
    base_dir = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    manifest_path = base_dir / "manifest_patch.json"
    audit_path = base_dir / "frame_audit.json"
    m = json.loads(manifest_path.read_text(encoding="utf-8"))
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    return audit_song(m, audit, frames_base_dir=base_dir, allow_25_warn=False)


if __name__ == "__main__":
    sys.exit(main())
