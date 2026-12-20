#!/usr/bin/env python3
"""
Flasheo inteligente USB -> fallback OTA:
1. Pre-verifica que los binarios compilados existan antes de escuchar.
2. Detecta USB con pyserial (<5 ms) y flashea directo con esptool.py (<0.5 s)
   para atrapar ventanas breves de conexion CDC en ESP32-S3.
3. Si falla un intento USB (ej. desconexion transitoria), sigue escuchando en
   bucle tanto USB como check-in OTA (UDP:32320) sin cerrarse.

Uso:
  python tools/flash.py            # Solo firmware
  python tools/flash.py --fs       # Solo LittleFS
  python tools/flash.py --both     # Firmware + LittleFS
"""

from __future__ import annotations

import argparse
import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

UDP_PORT = 32320
ROOT_DIR = Path(__file__).resolve().parent.parent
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


def ensure_bins_ready(targets: list[str]) -> bool:
    """Verifica que los .bin requeridos existan; si falta alguno, compila una vez antes de escuchar."""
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
        if not fs_bin.exists():
            print("[FLASH-PREP] Falta littlefs.bin. Generando una vez...")
            res = subprocess.run(
                ["pio", "run", "-e", "esp32-s3-paper", "-t", "buildfs"],
                cwd=str(ROOT_DIR),
            )
            if res.returncode != 0:
                print(f"[FLASH-PREP] Error generando littlefs.bin (codigo {res.returncode}).")
                return False

    return True


def _flash_usb_esptool(port: str, targets: list[str]) -> int:
    flash_args: list[str] = []
    if "upload" in targets:
        flash_args.extend(
            [
                "0x0000",
                str(BUILD_DIR / "bootloader.bin"),
                "0x8000",
                str(BUILD_DIR / "partitions.bin"),
                "0xe000",
                str(BOOT_APP0_BIN),
                "0x10000",
                str(BUILD_DIR / "firmware.bin"),
            ]
        )
    if "uploadfs" in targets:
        flash_args.extend(["0x410000", str(BUILD_DIR / "littlefs.bin")])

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


def flash_usb(port: str, targets: list[str]) -> int:
    print(f"[FLASH-USB] ESP32 detectado en {port}. Flasheando al instante...")
    if ESPTOOL_PY.exists() and (BOOT_APP0_BIN.exists() or "upload" not in targets):
        rc = _flash_usb_esptool(port, targets)
    else:
        rc = _flash_usb_pio(port, targets)

    if rc == 0:
        print("[FLASH-USB] Flasheo por USB completado!")
    return rc


def wait_and_flash_ota_or_usb(targets: list[str]) -> int:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.settimeout(0.25)
    sock.bind(("0.0.0.0", UDP_PORT))

    print(f"[FLASH-WAIT] Esperando conexion USB o check-in OTA en UDP:{UDP_PORT}...")
    try:
        while True:
            # 1. Si se conecto por USB mientras esperaba, flashea directo al instante
            port = find_esp32_usb_port()
            if port:
                rc = flash_usb(port, targets)
                if rc == 0:
                    return 0
                print(f"[FLASH-USB] Fallo en {port} (codigo {rc}). Sigo escuchando USB/OTA...")
                time.sleep(1.5)
                continue

            # 2. Si no hay USB, escucha check-in OTA
            try:
                data, addr = sock.recvfrom(256)
            except socket.timeout:
                continue

            msg = data.decode("utf-8", errors="ignore").strip()
            if "OTA_CHECK" not in msg:
                continue

            parts = msg.split()
            esp_ip = parts[1] if len(parts) > 1 else addr[0]
            print(f"[FLASH-OTA] ESP32 detectado en {esp_ip}! Enviando OTA_READY...")
            sock.sendto(b"OTA_READY", addr)

            for tgt in targets:
                cmd = ["pio", "run", "-e", "esp32-s3-paper-ota", "-t", tgt, "--upload-port", esp_ip]
                print(f"[FLASH-OTA] Ejecutando: {' '.join(cmd)}")
                res = subprocess.run(cmd, cwd=str(ROOT_DIR))
                if res.returncode != 0:
                    print(f"[FLASH-OTA] Fallo {tgt} (codigo {res.returncode}). Sigo escuchando...")
                    break
            else:
                print("[FLASH-OTA] Flasheo OTA completado con exito!")
                return 0
    finally:
        sock.close()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    parser = argparse.ArgumentParser(description="Flash inteligente USB o espera USB/OTA")
    parser.add_argument("--fs", action="store_true", help="Subir LittleFS (uploadfs)")
    parser.add_argument("--both", action="store_true", help="Subir firmware y LittleFS")
    args = parser.parse_args()

    targets = ["upload", "uploadfs"] if args.both else (["uploadfs"] if args.fs else ["upload"])

    if not ensure_bins_ready(targets):
        return 1

    port = find_esp32_usb_port()
    if port:
        rc = flash_usb(port, targets)
        if rc == 0:
            return 0
        print(f"[FLASH-USB] Fallo inicial en {port} (codigo {rc}). Paso a modo espera USB/OTA...")
    return wait_and_flash_ota_or_usb(targets)


if __name__ == "__main__":
    sys.exit(main())
