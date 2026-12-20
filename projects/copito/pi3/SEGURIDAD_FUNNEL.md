# Auditoría de seguridad: funnels Copito / pull-OTA

**Fecha:** 2026-11-21  
**Estado:** solo lectura. No se modificó código, no se compiló firmware, no se flasheó ninguna placa.  
**Destinatario:** agente que vaya a implementar estos cambios.

El staging de OTA en `192.168.0.110` quedó **restaurado** a `5ad84bb00e971c76a8f06e137aee06a1` (el que tenía la placa). El backup sigue en `~/bot/fw_history/fw_prev_5ad84bb0.bin`. No hay vigilantes ni loops de OTA corriendo.

---

## Alcance revisado

| Archivo | Versión | Rol |
|---|---|---|
| `projects/copito/pi3/copito_funnel_proxy.py` | repo (desactualizada) | proxy del funnel, :8899 |
| `jorge@192.168.0.110:~/bot/copito_funnel_proxy.py` | producción (más nueva) | proxy real, :8899 |
| `projects/copito/src/wifi_portal.cpp` | repo | pull-OTA del firmware (líneas 2090-2258) |
| `projects/copito/include/config.h` | repo | `funnel_key`, `music_pub_host` |
| `jorge@192.168.0.110:~/bot/pi_music_api.py` | producción | `:5000/api/ota_version`, `/api/ota_bin` |
| `Cuentos-Backend/copito_story.py` | repo hermano | back :8890 (contrato ESP32) |

---

## Hallazgos, ordenados por prioridad

### P0-1. El funnel trunca el firmware a 1 MiB: la OTA por funnel nunca funciona

**Qué pasa.** `/api/ota_version` anuncia un bin de 1.450.800 B, pero `/api/ota_bin` servido **por el funnel** entrega 1.048.577 B. Directo al Pi3 (:5000) entrega los 1.450.800 B correctos.

**Evidencia** (sin imprimir la clave):

```
proxy ota_version : 200 61 application/json
                    body={"version":"5ad84bb00e971c76a8f06e137aee06a1","size":1450800}
proxy ota_bin     : 200 1048577
pi3 directo       : 200 1450800
md5 proxy bin     : 1570cb73ae6f18016f32f8a6e0fb1aa7   <- truncado
md5 original      : 5ad84bb00e971c76a8f06e137aee06a1
```

**Causa.** `copito_funnel_proxy.py`: `BODY_MAX = 1024 * 1024` y `forward()` hace `resp.read(BODY_MAX + 1)` para **todas** las rutas. El límite está pensado para JSON/WAV, pero también se aplica al bin OTA.

**Por qué importa (seguridad/corrección).** El firmware (`wifi_portal.cpp:2147`) llama a `otaDownloadAndFlash(total = 1450800, expectMd5 = ...)` y lee hasta `total`; el stream corta en 1.048.577, entra en `if (written < total) { Update.end(); return false; }` y vuelve con `Pull-OTA: fallo descarga/verificacion, sigo con el actual`. Resultado: **nunca se actualiza por funnel y el log culpa a "descarga/verificación", no al proxy**. Cualquier despliegue que confíe en el funnel se queda con firmware viejo de forma silenciosa.

**Qué hacer.**
- Límite por ruta: OTA hasta 4 MiB (el firmware ya rechaza `total > 4194304`), resto 1 MiB.
- Hacer streaming con `shutil.copyfileobj` y comparar `len(body)` contra el `size` de `/api/ota_version` antes de responder; si no coincide, responder 502 con log explícito.
- Test de regresión: `curl -w '%{size_download}' /api/ota_bin` debe igualar `size` de `/api/ota_version` y su MD5 debe ser el del archivo staged.

---

### P0-2. Pull-OTA sin firma = ejecución remota de código en la placa

**Qué pasa.** `/api/ota_version` y `/api/ota_bin` son públicos **a propósito**: el proxy los excluye del guard (`ota = path.startswith(...)` y `if not ota and KEY and ...`), y el firmware los pide **sin** `X-Copito-Key` (`wifi_portal.cpp:2108` y `:2154`). El "ancla de confianza" es el MD5 devuelto por el **mismo servidor** que el bin.

**Por qué importa.** El bin no es secreto, pero sí lo es la integridad: si alguien logra escribir `~/bot/copito_fw.bin` (otro servicio, otra sesión, un restore, compromiso del Pi3), el firmware descarga y graba código arbitrario sin objections. `Update.setMD5()` solo detecta corrupción en tránsito; **no autentica** al emisor.

**Qué hacer.**
- Firma Ed25519 del `.bin` con clave pública embebida en el firmware; verificar la firma **antes** de `Update.begin()`/`Update.write()`. Publicar `ota_sig` junto a `ota_version`.
- Mínimo aceptable si no hay Ed25519: HMAC con clave en NVS y rotación documentada, además de restringir el archivo staged a un usuario dedicado y `chmod 400`.
- Si se quiere meter OTA detrás de `X-Copito-Key`, hay que cambiar **también** el firmware (hoy no la manda). No basta con tocar el proxy.
- TLS termina en tailscaled con certificado válido: el atacante no necesita MITM, necesita acceso al servidor. Priorizar la firma, no el canal.

---

### P1-3. Fail-open si falta la clave del funnel

**Qué pasa.** `KEY = load_key()` se lee una sola vez. Si `~/.config/copito/funnel_key` no existe o no es legible, `KEY == ""` y la condición `if not ota and KEY and ...` deja **todas** las rutas abiertas en un funnel público (el docstring lo llama "modo LAN").

**Por qué importa.** Un `rm`, un cambio de usuario, un cron que corre con otro HOME o un restore puede convertir un serviço privado en público sin que nadie se entere. Hoy el archivo existe (65 B), pero no hay ninguna señal de alerta.

**Qué hacer.** Modo explícito `COPITO_PUBLIC=1`: en modo público, sin clave → negar todo salvo `health` y OTA; en modo LAN → permitir. Recargar la clave por `mtime` sin reiniciar el proxy y dejar un log de警示 al arrancar sin clave. Nunca depositar la decisión de seguridad en la ausencia de un archivo.

---

### P1-4. El rate limit se puede evadir con `X-Forwarded-For`

**Qué pasa.** `get_client_ip()` devuelve `xff.split(",")[0].strip()`, es decir, **confía en el primer valor** de `X-Forwarded-For`, que es el que controla el cliente. Detrás de tailscaled, si éste *añade* la IP real en vez de reemplazar el header, el atacante pone `X-Forwarded-For: 9.9.9.9` y obtiene un bucket propio.

**Por qué importa.** Afecta al límite general (120 req/min) y, lo más caro, al de generación (6 req/min en `/story` y `/book` → Ollama/TTS). Es un vector de abuso de recursos, no de lectura de datos.

**Qué hacer.** Tomar la **última** IP de la cadena (la que añade el proxy de confianza) o configurar tailscaled para limpiar el header entrante; parametrizar con un flag `TRUST_XFF_SUFFIX`. Verificar con una petición de prueba con `-H 'X-Forwarded-For: 9.9.9.9'` y revisando a qué IP atribuye el log.

---

### P1-5. Evasión de la whitelist con rutas relativas (SSRF interno)

**Qué pasa.** El filtro es por prefijo: `path.startswith("/story")`, `path.startswith("/book")`, etc. Una petición `/copito/story/../admin` pasa el prefijo y `urllib.request` normaliza la URL a `/admin` en el Pi5. Lo mismo con `%2e%2e`, `%2f`, `//` o barras invertidas.

**Por qué importa.** El proxy se presenta como "solo estas rutas existen; no es proxy abierto", pero la normalización del cliente HTTP puede alcanzar rutas del Pi5/Pi3 que no estaban pensadas para exponerse.

**Qué hacer.** `urlsplit` + `posixpath.normpath`; rechazar cualquier path con `..`, `%2e`, `%2f`, `\`, `//` o esquema; comparar contra una whitelist de **plantillas exactas** (`/story`, `/story/img/<slug>`, `/book`, `/book/img|jpg|audio|layout/<slug>`, `/tts`, `/demo`, `/health`, `/api/...`). No usar `startswith` para decidir autorización.

---

### P2-6. Clave única y persistente en NVS

Una sola clave compartida para todos los llaveros, guardada en NVS (`config.funnel_key`, `prefs.putString("fk", ...)`) y **renderizada en el portal** (`value='"` + `config.funnel_key`). Perder un dispositivo obliga a rotar la clave de todos.

**Qué hacer.** Clave por dispositivo o derivada de un device id; rotación con clave antigua + nueva conviviendo unos días; en el portal mostrar solo enmascarada (`••••`) y un botón de rotación, nunca el valor plano en el HTML.

---

### P2-7. Denegación de servicio por conexiones lentas

`ThreadingHTTPServer` sin `daemon_threads` ni techo de hilos, y `rfile.read(length)` sin timeout de socket. Un cliente que envía el `Content-Length` y nunca completa el body ocupa un hilo indefinidamente. (El chequeo `length > BODY_MAX` antes de leer está bien.)

**Qué hacer.** `self.connection.settimeout(10)`, `daemon_threads = True`, límite de hilos y `server_close` ordenado.

---

### P2-8. Fuga de información menor en logs y caché

`log_message()` guarda la URI completa, incluido `?topic=...` (puede contener nombres del niño). Las respuestas no llevan `Cache-Control: no-store` ni `X-Content-Type-Options: nosniff`. El `/health` devuelve `{"key": bool(KEY), "pi5": "100.66.50.66"}` (está tras clave, pero revela la IP interna a quien la tenga).

**Qué hacer.** Loggear solo `urlsplit(self.path).path`; `no-store` en rutas autenticadas; no devolver el host interno en `/health`.

---

### P2-9. Superficie LAN sin autenticar

El back `:8890` (incluido el endpoint observability `/book/activity`) y el front `:3001` escuchan en `0.0.0.0` sin autenticación. Es aceptable dentro de la LAN, pero conviene hacerlo explícito: `/book/activity` detrás de clave o ligado a localhost, y documentar que el front es público en LAN.

---

## Observaciones que no son seguridad pero afectan la mantenibilidad

1. **El repo está desincronizado de producción.** `projects/copito/pi3/copito_funnel_proxy.py` no tiene las rutas `/api/*` ni la excepción OTA que sí tiene `~/bot/copito_funnel_proxy.py` en el Pi3. Si otro agente implementa los cambios, debe hacerlo primero **en el repo** y luego sincronizar al Pi3; si no, la fuente de verdad seguirá siendo el archivo remoto.
2. **Supervisión del proxy.** No aparece un `systemctl --user status copito-funnel-proxy`; el arranque es por cron `@reboot`. Confirmar que existe rotación de logs y que un crash se reinicia solo.
3. **No mezclar MD5s.** `ESP.getSketchMD5()` y el MD5 del `.bin` completo no son el mismo valor (`sketch_md5.py` da otro hash). Históricamente `/status` de la placa coincide con el MD5 del archivo completo; usar `/status` como fuente de verdad y no comparar con el sketch MD5 calculado en host.
4. **Correctitud antes que endurecimiento.** Arreglar P0-1 (truncamiento) antes de tocar la autenticación OTA: si se protege OTA con clave sin cambiar el firmware, se rompe el pull-OTA de inmediato.

---

## Cómo reproducir la verificación (solo lectura)

En el Pi3, sin imprimir la clave:

```bash
K=$(cat ~/.config/copito/funnel_key)
curl -s -m 10 http://127.0.0.1:8899/api/ota_version
curl -s -m 30 -H "X-Copito-Key: $K" -o /tmp/fw.bin \
  -w 'http=%{http_code} bytes=%{size_download}\n' http://127.0.0.1:8899/api/ota_bin
curl -s -m 30 -o /tmp/fw2.bin \
  -w 'http=%{http_code} bytes=%{size_download}\n' http://127.0.0.1:5000/api/ota_bin
md5sum /tmp/fw.bin /tmp/fw2.bin ~/bot/copito_fw.bin
```

Comparar `bytes` del funnel contra el campo `size` de `/api/ota_version`. Hoy: 1048577 vs 1450800.

---

## Resumen para el agente que implemente

1. P0-1: límite de body por ruta + streaming + check de tamaño/MD5. (Es un bug, no una decisión de diseño.)
2. P0-2: firma del firmware; el MD5 servido no es autenticación.
3. P1-3 / P1-4 / P1-5: fail-closed, IP confiable del proxy, whitelist estricta de paths.
4. P2-6 / P2-7 / P2-8 / P2-9: clave por dispositivo, timeouts, logs sin query, LAN documentada.
5. Sincronizar el repo con producción antes de desplegar cualquier cambio.
