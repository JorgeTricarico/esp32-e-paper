# Instrucciones de Proyecto — `esp32-paper` (Harness de Ingeniería, UX e-Paper y Pedagogía)

Este archivo define las reglas operativas, el contrato técnico de hardware/UI y los principios pedagógicos obligatorios para cualquier agente o persona que trabaje en `esp32-paper`.

Para el blueprint completo de UX infantil, pedagogía significativa, diseño óptico 1-bit y roadmap de mejoras de `esp32-animales-epaper`, leer siempre:
- [`projects/esp32-animales-epaper/docs/HARNESS_UX_PEDAGOGIA.md`](projects/esp32-animales-epaper/docs/HARNESS_UX_PEDAGOGIA.md)

---

## 1. Arquitectura Real de `projects/esp32-animales-epaper`

- **Placa:** Waveshare **ESP32-S3-ePaper-1.54** (`ESP32-S3`, 240 MHz Dual-Core, 8 MB Flash, pantalla **200×200 px 1-bit `SSD1681`**, códec **ES8311** + amp **NS4150B** + micrófono onboard, LED verde `GPIO 3`, 2 botones físicos: `BOOT` = `GPIO 0` y `PWR` = `GPIO 18`).
- **Particiones (USB-only, sin OTA):** `app0` factory (`1.5 MB`) + LittleFS (`6.5 MB`, `partitions_animales_8MB.csv`). **No reintroducir WiFi/OTA** en `esp32-animales-epaper` sin pedido explícito (hay tests que lo bloquean).
- **4 Modos educativos:**
  1. `MODE_ANIMALS` (24 personajes, sonido real + Frame A/B + deletreo sincronizado).
  2. `MODE_ABC` (27 letras × 3 dibujos animados = 81 ítems, frase `<Letra> de <Palabra>` + SFX + deletreo).
  3. `MODE_NUMBERS` (1–30, conteo uno-a-uno 1..10 y descomposición en decenas + unidades 11..30).
  4. `MODE_SONGS` (8 canciones en MP3 40 kbps mono @ 16 kHz con `minimp3.h`, escenas 1-bit comprimidas con ROM `miniz` en `data/songs/songs_gfx.zpk`, letra sincronizada y motor de actos animados `SONG_ACTS`).
- **Assets comprimidos:**
  - Gráficos 1-bit: `zlib` nivel 9 descomprimidos en vivo por ROM `esp32s3/rom/miniz.h` (`s_songZBuf[4096]` → ningún frame/panel comprimido puede superar `4096 B`).
  - Clips cortos de audio: empaquetados en `data/audio_pack.bin` (formato `APK1`, IMA-ADPCM 4-bit 16 kHz mono).

---

## 2. Física Expresiva del e-Paper (`SSD1681`) y Reglas Ópticas 1-Bit

La pantalla mide solo **27.6 × 27.6 mm (~184 DPI)** en 1-bit puro (`bit 1 = Blanco`, `bit 0 = Negro`). **No luchar contra la tinta electrónica: usar sus propiedades físicas como recurso expresivo y pedagógico.**

- **Tres modos de refresco en `EpdDriver` (`src/epd_driver.cpp`):**
  1. `displayFull()` (`WF_Full_1IN54`, ~1.5–2 s, DC-balanced): usar como **corte teatral o efecto mágico** (ej. en un *"¡ABRACADABRA, PUF!"* o cambio grande de escena), en cambios de modo, al **finalizar/detener canciones con actos** y siempre antes de Deep Sleep. Nunca dispararlo ciegamente en medio de una frase o verso si rompe la inmersión.
  2. `displayPartial()` (`WF_PARTIAL_1IN54_0`, ~300 ms): estándar nítido para UI, subrayado de letras, cambio de versos de texto y animaciones pausadas.
  3. `displayPartialFast()` (`WF_PARTIAL_FAST_1IN54`, ~180 ms, mismos voltajes seguros de fábrica con `TP0A=0x09`): reservado para **ráfagas de acción y efecto fantasma/estela artístico** (`SONG_ACT_FLAG_FAST_GHOST`, ~260–480 ms/frame) en escenas de magia, vuelo, agua o desaparición.
- **Regla de oro de salud del panel (anti-DC bias):**
  - Se permite y alienta encadenar 20–40+ refrescos parciales dentro de un acto o canción para fluidez y estela artística, **siempre y cuando** existan `displayFull()` narrativos estratégicos en canciones largas y **1 `displayFull()` garantizado al volver a reposo o dormir**. Jamás eliminar el Full Refresh de cierre.
- **Alineación y registro entre frames:**
  - Toda zona parcial dinámica debe respetar `X % 8 == 0` y `W % 8 == 0`.
  - Dentro de un mismo acto/escena (pares A/B o secuencias de 4–12 frames), **mantener el fondo/encuadre pixel-locked**: como el SSD1681 solo excita píxeles que cambian entre RAM `0x24` y `0x26`, el fondo estático recibe 0 V y queda inmóvil mientras solo se animan personajes/efectos.
  - Cuando entra un acto `fast_ghost` y también cambia el texto del footer, refrescar el primer tick con parcial normal (o `displayFull()`) para que la letra quede negro puro, y los frames internos del acto con `displayPartialFast()`.
- **Calidad visual a 2.76 cm:**
  - Fondo blanco dominante (cobertura negra objetivo `8%–24%`, máximo `<=65%`), márgenes seguros de `4–6 px`, trazos UI `>=2 px`, siluetas protagonistas `3–4 px`, sin anti-aliasing grisáceo.
  - Para arte IA/ilustrado importado con fondo blanco limpio: normalización de niveles + `UnsharpMask` + tramado **Atkinson** (sin Floyd-Steinberg en zonas parciales). Auditar siempre las hojas `tools/preview_*.png` visualmente antes de dar por bueno cualquier cambio gráfico.

### Protocolo Obligatorio de Arte, Ilustraciones y Audio (Cero Diseños Paupérrimos)

1. **Prohibición de primitivas geométricas para seres vivos/escenas:** queda estrictamente **prohibido** diseñar o rediseñar animales, personas, monstruos o escenas narrativas mediante primitivas geométricas manuales (`<ellipse>`, `<rect>`, `<polygon>` en SVG o scripts PIL geométricos). Las primitivas geométricas solo se permiten para micro-íconos de UI (pila, flechas, barras de progreso, puntos de paginador, badges tipográficos).
2. **Estándar único de ilustración (nivel libro infantil):** todo personaje/animal nuevo o rediseñado debe partir de una **ilustración real estilo cuento infantil clásico a tinta negra pura sobre fondo `#FFFFFF`** (referencias aprobadas: *Elefante* `elefante_sheet.jpg`, *Golpeteo* y *La Brujita Tapita*), generada en formato **hoja 2-paneles lado a lado** (Frame A reposo a la izquierda, Frame B acción a la derecha, misma escala, sin marcos/líneas divisorias/texto/burbujas) y procesada de forma determinista con `tools/build_storybook_animals.py` (`UnsharpMask(1.0, 145, 3)` + normalización `white_min~236`, `black_pt~128`, `gamma~1.60` + tramado **Atkinson**; burbuja de onomatopeya vectorizada estampada *solo* en `assets/custom_sprites/<id>_b.png` y versión `128×128` sin burbuja para ABC).
3. **Gate de Calidad Visual y Regla de No-Regresión:** es obligatorio inspeccionar con `read_file` **tanto** la hoja maestra como el render 1-bit final (`tools/preview_storybook_6.png`, `tools/preview_sheet.png`, `tools/preview_abc_*.png`), validando anatomía natural, expresividad infantil, contraste nítido y ausencia de ruido/recortes o solapamiento de burbujas. Si un rediseño no supera de forma indiscutible al sprite anterior, **se descarta o revierte de inmediato**; nunca se commitea ni flashea una regresión visual.
4. **Contingencia sin degradación ante HTTP 503:** si el generador de imágenes IA devuelve error de capacidad (`HTTP 503`), **nunca** improvisar un reemplazo geométrico SVG/PIL. Mantener intacto el sprite previo y entregar al usuario el prompt exacto listo para generar externamente y procesar con `tools/build_storybook_animals.py`.
5. **Gate de Calidad Auditiva:** todo sonido de animal o SFX nuevo o reemplazado debe **escucharse realmente** con `read_file` antes de empaquetarse en `data/audio_pack.bin` (`tools/update_audio_pack.py`), validando fidelidad semántica (que suene exactamente a lo pedido, sin chillidos, ruido áspero ni subgraves fangosos `<180 Hz` para el parlante 1W) y niveles (`peak > 10000`, `RMS >= 2400`, fade-out limpio).

---

## 3. Principios de UX Infantil y Pedagogía Significativa (2 a 6 años)

Todo cambio de interfaz, audio o contenido en `esp32-animales-epaper` debe evaluarse contra estos 6 criterios:

1. **Causa-efecto inmediata y sin frustración:** pulsar `BOOT` (jugar/cantar/activar) o `PWR` (pasar página) debe responder en `<250 ms` e interrumpir cualquier audio/animación en curso sin clics ni chasquidos (`flushDma` / `drainDma`). No hay "pantallas de error" ni callejones sin salida para el niño.
2. **Ergonomía estricta de 2 botones:**
   - **Acciones del niño (clic corto):** `BOOT` = *"que pase la magia"*, `PWR` = *"siguiente"*.
   - **Mediación adulta / niño mayor (hold/acorde):** `PWR + BOOT` (~0.9 s) = cambiar modo, `BOOT` largo (3 s) = alternar deletreo/conteo, `PWR` largo (3 s) = dormir con portada ilustrada.
   - Toda acción debe ser autoexplicativa con íconos simples (`►`, puntos de página, `[A]`, pila) y/o feedback del LED `GPIO 3`, sin textos minúsculos de instrucciones.
3. **Multisensorialidad sincronizada (Imagen + Voz/SFX + Palabra/Número):** la acción visual debe coincidir con el momento exacto del audio (ej. `110 ms` de adelanto visual en e-Ink para compensar el giro físico de las cápsulas frente al arranque I2S; golpes visuales en sílabas clave en canciones).
4. **Aprendizaje significativo (no repetición mecánica):**
   - *Variedad para transferir:* múltiples ejemplos por concepto (ej. 3 palabras distintas por letra en ABC) evitan asociaciones rígidas.
   - *Concreto → simbólico:* en Números, cada cantidad se ve y se cuenta paso a paso (1..10 uno a uno; 11..30 en cajones de 10 + unidades).
   - *Anticipación y recuperación activa:* privilegiar momentos donde el niño pueda adivinar, contar, imitar un gesto o completar un estribillo (*"uno, dos y tres"*, *"¡SHHH!"*, *"¡PUF!"*) antes o durante la revelación.
5. **Atención compartida y juego simbólico (cero "pantallismo"):** el dispositivo es un **libro/juguete ilustrado sin luz azul**, pensado para cantar, señalar y reírse junto a un adulto. Al dormir (`0 µA`), siempre muestra una portada de libro cerrada y cálida.
6. **Audio sano y claro para oídos infantiles:** sin graves excesivos que saturen el parlante (`<300 Hz` controlado), sin cortes abruptos al final (fade-out limpio verificado por tests), voz cálida, pausada y en español rioplatense/latinoamericano natural.

---

## 4. Pipeline de Validación Obligatoria

Antes de cerrar cualquier cambio en `projects/esp32-animales-epaper`:
1. Si cambiaron gráficos o manifiestos de canciones/modos: regenerar headers/packs (`tools/generate_*_graphics.py`) e **inspeccionar visualmente** el PNG generado (`tools/preview_*.png`).
2. Ejecutar pruebas automatizadas: `pytest -v tests/test_assets_and_firmware.py` (en `projects/esp32-animales-epaper`).
3. Compilar firmware: `pio run` (verificando márgenes de RAM/Flash y sin errores).

---

## 5. Protocolo Obligatorio de Flasheo en Espera (USB + WiFi OTA)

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

---

## 6. Protocolo Obligatorio de Control de Versiones (Git Commit + Push por Feature)

Para evitar perder trabajo o tener que retroceder a versiones muy antiguas ante un cambio que rompa el proyecto, todo feature o hito funcional debe quedar respaldado en Git y GitHub al cerrarse:

- **Granularidad (por feature, no por micro-paso):**
  - **No** hacer commits por cada paso intermedio, prueba parcial o ajuste en curso.
  - **SIEMPRE** crear un commit limpio y hacer `git push` al **cerrar un feature completo, bugfix validado o hito funcional** que pase todo el pipeline de la Sección 4 (`pytest`, `pio run` y auditoría visual si hubo cambios de arte/UI), salvo que el usuario pida explícitamente no commitear/pushear todavía.
- **Checkpoint antes de cambios riesgosos:**
  - Antes de iniciar un refactor grande o experimento riesgoso, revisar `git status`. Si hay un feature previo ya terminado y validado sin commitear, cerrarlo primero con `commit` + `push` para asegurar un punto de restauración limpio.
- **Higiene y formato:**
  - Revisar `git status` antes de agregar archivos para evitar incluir temporales, cachés, logs, secretos o binarios no deseados fuera de `.gitignore`.
  - Usar mensajes descriptivos en estilo convencional (`feat(esp32-animales): ...`, `fix(esp32-animales): ...`, `docs: ...`) resumiendo el alcance real del feature.
- **Resguardo remoto (`git push`):**
  - Ejecutar `git push` a `origin` tras cada commit de cierre de feature para garantizar copia fuera del disco local.
  - **Prohibido** usar `git push --force` o reescribir historia publicada sin pedido explícito. Si el `push` falla (red, credenciales o divergencia), reportar el error exacto al usuario.
