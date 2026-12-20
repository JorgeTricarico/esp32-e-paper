# Instrucciones de Proyecto — `esp32-paper`

## Protocolo Obligatorio de Flasheo en Espera (USB + WiFi OTA)

Después de completar cualquier cambio de firmware o `data/` que pase las pruebas y compile sin errores (`pio run` / `pytest`), **SIEMPRE** lanzá automáticamente el script de flasheo inteligente del proyecto en segundo plano, salvo que el usuario indique explícitamente que no flashees todavía.

- **No esperes a que el usuario avise que conectó la placa**, ni omitas el flasheo si `pio device list --serial` no muestra un puerto COM: los scripts quedan escuchando en bucle hasta detectar una conexión USB o un check-in WiFi OTA (`UDP:32320`).
- **Evitá instancias duplicadas:** antes de lanzar uno nuevo, verificá y cerrá cualquier proceso previo de `flash.py` o `smart_flash.py` del mismo proyecto para no colisionar en `UDP:32320` ni en el puerto serie.
- **Comandos por proyecto:**
  - `projects/esp32-animales-epaper`:
    - `python tools/flash.py` *(si solo cambió firmware/assets en Flash)*
    - `python tools/flash.py --both` *(si cambió cualquier archivo en `data/` / LittleFS)*
  - `projects/copito`: `python scripts/smart_flash.py`
  - `projects/_template`: `python tools/flash.py`
- **Cómo lanzarlo:** ejecutalo en segundo plano (`run_command` con `WaitMsBeforeAsync` corto, p. ej. `2000` ms, `IsDaemon: false`) para que quede esperando USB/OTA y notifique automáticamente cuando termine de flashear, e informá al usuario que el listener quedó esperando.
