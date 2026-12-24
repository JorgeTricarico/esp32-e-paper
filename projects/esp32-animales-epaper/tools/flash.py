#!/usr/bin/env python3
"""
Flasheo inteligente por USB (modo sin OTA):
1. Lee dinamicamente offsets y presencia de otadata desde partitions_animales_8MB.csv.
2. Verifica/regenera firmware y littlefs.bin si data/ o la tabla de particiones
   son mas recientes que el binario existente.
3. Detecta USB con pyserial (<5 ms) y flashea directo con esptool.py; si falla
   o aun no esta conectado, sigue esperando en bucle hasta completar el flash.

Uso:
  python tools/flash.py            # Solo firmware
  python tools/flash.py --fs       # Solo LittleFS
  python tools/flash.py --both     # Firmware + LittleFS
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, Optional, Tuple

ROOT_DIR = Path(__file__).resolve().parent.parent
PARTITIONS_CSV = ROOT_DIR / "partitions_animales_8MB.csv"
DATA_DIR = ROOT_DIR / "data"
BUILD_DIR = ROOT_DIR / ".pio" / "build" / "esp32-s3-paper"
PIO_HOME = Path.home() / ".platformio"
ESPTOOL_PY = PIO_HOME / "packages" / "tool-esptoolpy" / "esptool.py"
BOOT_APP0_BIN = (
    PIO_HOME
    / "packages"
    / "framework-arduinoespressif32"
    / "tools"
    / "partitions"
    / "boot_app0.bin"
)


def parse_partitions() -> Dict[str, Tuple[int, int]]:
    """Retorna {name: (offset, size)} parseado desde partitions_animales_8MB.csv."""
    parts: Dict[str, Tuple[int, int]] = {}
    for raw_line in PARTITIONS_CSV.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        cols = [c.strip() for c in line.split(",")]
        if len(cols) >= 5:
            name = cols[0]
            offset = int(cols[3], 0)
            size = int(cols[4], 0)
            parts[name] = (offset, size)
    return parts


def _latest_mtime(path: Path) -> float:
    if not path.exists():
        return 0.0
    if path.is_file():
        return path.stat().st_mtime
    latest = path.stat().st_mtime
    for child in path.rglob("*"):
        if child.is_file():
            mt = child.stat().st_mtime
            if mt > latest:
                latest = mt
    return latest


def find_esp32_usb_port() -> Optional[str]:
    """Detecta un puerto serie conectado (prioriza VID 303A / CP210 / CH340)."""
    try:
        from serial.tools import list_ports  # type: ignore

        ports = list(list_ports.comports())
        for p in ports:
            hwid = (p.hwid or "").upper()
            if "303A" in hwid or "CP210" in hwid or "CH340" in hwid:
                return p.device
        if ports:
            return ports[0].device
        return None
    except Exception:
        pass

    res = subprocess.run(
        ["pio", "device", "list", "--serial", "--json-output"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0 or not res.stdout.strip():
        return None
    try:
        ports = json.loads(res.stdout)
    except json.JSONDecodeError:
        return None

    for p in ports:
        hwid = (p.get("hwid") or "").upper()
        if "303A" in hwid or "CP210" in hwid or "CH340" in hwid:
            return p.get("port")
    if ports:
        return ports[0].get("port")
    return None


def ensure_bins_ready(targets: list[str], parts: Dict[str, Tuple[int, int]]) -> bool:
    """Verifica que los .bin requeridos existan y esten actualizados."""
    need_fw = "upload" in targets
    need_fs = "uploadfs" in targets

    if need_fw:
        fw_bins = [
            BUILD_DIR / "bootloader.bin",
            BUILD_DIR / "partitions.bin",
            BUILD_DIR / "firmware.bin",
        ]
        if not all(b.exists() for b in fw_bins):
            print("[FLASH-PREP] Faltan binarios de firmware. Compilando una vez...")
            res = subprocess.run(["pio", "run", "-e", "esp32-s3-paper"], cwd=str(ROOT_DIR))
            if res.returncode != 0:
                print(f"[FLASH-PREP] Error compilando firmware (codigo {res.returncode}).")
                return False

    if need_fs:
        fs_bin = BUILD_DIR / "littlefs.bin"
        expected_fs_size = parts.get("spiffs", (0, 0))[1]
        stale = (
            not fs_bin.exists()
            or fs_bin.stat().st_size != expected_fs_size
            or _latest_mtime(DATA_DIR) > fs_bin.stat().st_mtime
            or _latest_mtime(PARTITIONS_CSV) > fs_bin.stat().st_mtime
        )
        if stale:
            print("[FLASH-PREP] Regenerando littlefs.bin actualizado...")
            res = subprocess.run(
                ["pio", "run", "-e", "esp32-s3-paper", "-t", "buildfs"],
                cwd=str(ROOT_DIR),
            )
            if res.returncode != 0:
                print(f"[FLASH-PREP] Error generando littlefs.bin (codigo {res.returncode}).")
                return False

    return True


def _flash_usb_esptool(port: str, targets: list[str], parts: Dict[str, Tuple[int, int]]) -> int:
    flash_args: list[str] = []
    if "upload" in targets:
        app_offset = parts.get("app0", (0x10000, 0))[0]
        flash_args.extend(
            [
                "0x0000",
                str(BUILD_DIR / "bootloader.bin"),
                "0x8000",
                str(BUILD_DIR / "partitions.bin"),
            ]
        )
        if "otadata" in parts and BOOT_APP0_BIN.exists():
            ota_offset = parts["otadata"][0]
            flash_args.extend([hex(ota_offset), str(BOOT_APP0_BIN)])
        flash_args.extend([hex(app_offset), str(BUILD_DIR / "firmware.bin")])

    if "uploadfs" in targets:
        spiffs_offset = parts["spiffs"][0]
        flash_args.extend([hex(spiffs_offset), str(BUILD_DIR / "littlefs.bin")])

    cmd = [
        sys.executable,
        str(ESPTOOL_PY),
        "--chip",
        "esp32s3",
        "--port",
        port,
        "--baud",
        "460800",
        "--before",
        "default_reset",
        "--after",
        "hard_reset",
        "write_flash",
        "-z",
        "--flash_mode",
        "dio",
        "--flash_freq",
        "80m",
        "--flash_size",
        "8MB",
        *flash_args,
    ]
    time.sleep(0.25)  # Pequena pausa para enumeracion CDC en Windows
    print(f"[FLASH-USB] Ejecutando esptool directo en {port}...")
    print(f"[FLASH-USB] Mapa: {' '.join(flash_args)}")
    res = subprocess.run(cmd, cwd=str(ROOT_DIR))
    return res.returncode


def _flash_usb_pio(port: str, targets: list[str]) -> int:
    for tgt in targets:
        cmd = ["pio", "run", "-e", "esp32-s3-paper", "-t", tgt, "--upload-port", port]
        print(f"[FLASH-USB] Ejecutando fallback PlatformIO: {' '.join(cmd)}")
        res = subprocess.run(cmd, cwd=str(ROOT_DIR))
        if res.returncode != 0:
            return res.returncode
    return 0


def flash_usb(port: str, targets: list[str], parts: Dict[str, Tuple[int, int]]) -> int:
    print(f"[FLASH-USB] ESP32 detectado en {port}. Flasheando al instante...")
    if ESPTOOL_PY.exists():
        rc = _flash_usb_esptool(port, targets, parts)
    else:
        rc = _flash_usb_pio(port, targets)

    if rc == 0:
        print("[FLASH-USB] Flasheo por USB completado!")
    return rc


def wait_and_flash_usb(targets: list[str], parts: Dict[str, Tuple[int, int]]) -> int:
    print("[FLASH-WAIT] Esperando conexion USB...")
    while True:
        port = find_esp32_usb_port()
        if port:
            rc = flash_usb(port, targets, parts)
            if rc == 0:
                return 0
            print(f"[FLASH-USB] Fallo en {port} (codigo {rc}). Sigo esperando USB...")
            time.sleep(1.5)
        else:
            time.sleep(0.25)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(description="Flash inteligente USB (sin OTA)")
    parser.add_argument("--fs", action="store_true", help="Subir LittleFS (uploadfs)")
    parser.add_argument("--both", action="store_true", help="Subir firmware y LittleFS")
    args = parser.parse_args()

    targets = ["upload", "uploadfs"] if args.both else (["uploadfs"] if args.fs else ["upload"])
    parts = parse_partitions()
    if "spiffs" not in parts or "app0" not in parts:
        print(f"[FLASH-ERR] Tabla de particiones invalida: {PARTITIONS_CSV}")
        return 1

    if not ensure_bins_ready(targets, parts):
        return 1

    port = find_esp32_usb_port()
    if port:
        rc = flash_usb(port, targets, parts)
        if rc == 0:
            return 0
        print(f"[FLASH-USB] Fallo inicial en {port} (codigo {rc}). Paso a modo espera USB...")
    return wait_and_flash_usb(targets, parts)


if __name__ == "__main__":
    sys.exit(main())
