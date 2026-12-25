# Harness de UX Infantil, Pedagogía Significativa y Arte e-Paper (`esp32-animales-epaper`)

Documento rector para evolucionar **Mi Libro Interactivo e-Paper** (`Waveshare ESP32-S3-ePaper-1.54`, 200×200 1-bit `SSD1681`, `ES8311` + `NS4150B`, 2 botones físicos) cuidando tanto la **artesanía técnica de la tinta electrónica** como la **significatividad pedagógica** de la experiencia para niños de **2 a 6 años**.

---

## 1. Filosofía de Producto: "Libro Mágico de Tinta", no "Mini-Tablet"

Una pantalla e-Paper 1.54" sin retroiluminación ni táctil no compite con una tablet: **juega en una liga mejor para la primera infancia**.
- **Sin luz azul ni dopamina de scroll infinito:** cada pantalla es una página ilustrada que respira, invita a mirar en detalle, señalar con el dedo y conversar con mamá/papá.
- **Biestabilidad con sentido (`0 µA`):** cuando el libro se duerme, cierra con su **portada ilustrada**, igual que un cuento físico en la mesa de luz.
- **Física visible como magia:** el giro físico de las microcápsulas, la estela fantasma (*ghosting* controlado) y el destello de un *Full Refresh* son recursos teatrales únicos que despiertan curiosidad y asombro cuando se usan con intención.

---

## 2. Contrato Técnico de Refresco Expresivo (`SSD1681`)

| Modo en `EpdDriver` | LUT | Tiempo aprox. | Uso recomendado | Efecto visual y cuidado del panel |
| :--- | :--- | :---: | :--- | :--- |
| **`displayFull()`** | `WF_Full_1IN54` | ~1.5–2.0 s | Cambios de modo, **cortes teatrales / flashes mágicos** (*"¡ABRACADABRA, PUF!"*), fin de canciones con actos y pre-Deep Sleep. | Blanco puro + negro profundo; **neutraliza 100% el DC bias**. |
| **`displayPartial()`** | `WF_PARTIAL_1IN54_0` | ~300 ms | UI, cambios de letra/verso, subrayados de deletreo, conteo de manzanas y escenas narrativas tranquilas. | Nítido, sin parpadeo, estela mínima. |
| **`displayPartialFast()`** | `WF_PARTIAL_FAST_1IN54` (`TP0A=0x09`) | ~180 ms | **Ráfagas de acción / magia** (`SONG_ACT_FLAG_FAST_GHOST`, 260–480 ms/frame): vuelo, olas, chispas, humo, truco de desaparición. | Estela grisácea orgánica (*motion trail* / fantasma). Mismos voltajes de fábrica (sin sobrevoltaje). |

### Reglas de oro de implementación
1. **Protección del texto:** cuando un acto `fast_ghost` arranca junto con un verso nuevo, el primer tick refresca el conjunto con parcial normal (o `displayFull()`) para que la tipografía quede **100% negra y legible**; los ticks siguientes solo tocan la escena superior (`SONG_STAGE_Y..145`) con `displayPartialFast()`, dejando el footer intacto (`0 V`).
2. **Encuadre pixel-locked por bloque de escena:** todas las variantes de un mismo escenario (ej. casa-tapón `00..05` + `08, 10, 11`, o mar `06, 07, 09` en *La Brujita Tapita*) deben usar exactamente la misma caja de recorte y posición de fondo. Así el fondo recibe `0 V` y solo cobran vida los elementos en movimiento.
3. **Limpieza obligatoria al cerrar:** toda canción con `act_count > 0` ejecuta `displayFull()` al finalizar o detenerse (`DISP_PARTIAL_SPRITE_A`), evitando cualquier acumulación de carga DC a largo plazo.

---

## 3. Mapa Pedagógico de los 4 Modos (Estado Actual + Significatividad)

| Modo | Contenido actual | Qué desarrolla en el niño (2–6 años) | Clave pedagógica de diseño |
| :--- | :--- | :--- | :--- |
| **1. Animales** | 24 personajes (A/B + sonido real + deletreo) | Vocabulario fauna local/universal, discriminación auditiva, vínculo sonido–imagen–palabra escrita. | Subrayado letra a letra sincronizado + cierre con palabra entera (`► PALABRA ◄`) + repetición del sonido para fijación multisensorial. |
| **2. Abecedario** | 27 letras × 3 dibujos = **81 ítems** + SFX 100% | Conciencia fonémica, principio alfabético y **generalización** (una letra inicia múltiples palabras). | Rotar 3 objetos distintos por letra evita memorizar "A = avión" como etiqueta única. Voz pausada (`tempo 0.80`) + nombres claros de letras (*be larga*, *ve corta*, *doble ve*). |
| **3. Números** | 1 al 30 (manzanas + cajones de 10 + cápsula `10+U`) | Correspondencia biunívoca (`1..10`), cardinalidad y **valor posicional concreto** (`11..30`). | Cada número pronunciado enciende su manzana o cajón correspondiente en pantalla, traduciendo el símbolo abstracto `14` a `10 + 4` visible. |
| **4. Canciones** | 8 canciones de jardín (MP3 40k + escenas + actos) | Ritmo, memoria verbal, lenguaje expresivo, juego simbólico, anticipación y **atención compartida** con adultos. | Escenas que evolucionan con la historia + letras legibles para que el adulto cante a la par + humor y magia visual sincronizada. |

---

## 4. Backlog Priorizado de Mejoras (Harness, Motor, UX Infantil y Pedagogía)

Ordenado de mayor impacto pedagógico/experiencial a menor costo técnico, respetando estrictamente los **2 botones físicos (`BOOT`, `PWR`)**, la pantalla `200×200 1-bit` y el presupuesto de `8 MB Flash` / `6.5 MB LittleFS`.

### Prioridad 1 — Llevar las Canciones al siguiente nivel (Motor de Narrativa v2)
- [x] **Secuencias *one-shot* y más de 4 frames por acto (`SongAct` v2):** implementado con tabla plana `SONG_ACT_FRAMES[]` (`frame_seq_start`, `frame_seq_len` hasta 32+ frames) y flag `SONG_ACT_FLAG_ONESHOT (0x04)` (activo en *Tapita* Acto 5 de 6 frames y Acto 6 de desaparición en el espejo).
- [x] **Sincronización por tiempo exacto (`cue_ds` en décimas de segundo, ±100 ms):** `AudioEs8311::playMp3File` y `playAdpcmStream` reportan `elapsedDs` exacto derivado de muestras PCM enviadas a I2S; `SongStep` y `SongAct` soportan `cue_sec` explícito o `cue_ds` calculado desde `duration_sec`.
- [ ] **Packs visuales completos por canción (modelo *La Brujita Tapita* 20–28 frames):**
  - Cubrir cada giro narrativo sin reciclar escenas: en *Tapita*, sumar pares alineados para **(a)** volar en la flecha + flecha rota, **(b)** espejo vs. pared despistada, **(c)** escoba *Super Sport* sin motor, y **(d)** *"pata de cabra"* en el clímax de 24 s. Costo en LittleFS: solo ~1.5 KB por frame (~20 KB para 14 frames nuevos).
- [ ] **Señales visuales de participación corporal en canciones:**
  - Incluir micro-íconos o gestos claros dentro de las escenas en momentos interactivos (*"¡SHHH!"* en *La Lechuza*, palmas/dedos en *Golpeteo*, conteo visual `1 - 2 - 3` en *Tapita*) para disparar imitación motriz y participación del niño.

### Prioridad 2 — Ergonomía Infantil, Feedback Físico y Consistencia de Interfaz
- [x] **Feedback luminoso inteligente con el LED verde (`GPIO 3`):** implementado (`updateUserLed` + `DualButtonManager::isHoldingGesture`): encendido fijo al hablar/cantar, parpadeo rítmico (`120 ms`) al mantener `PWR+BOOT` o hold largo `BOOT`/`PWR`, y 3 destellos al despertar con batería baja.
- [x] **Feedback físico inmediato al pulsar `BOOT` (`<15 ms`):** el LED verde se enciende al encolar `res.triggerAudio` antes de abrir LittleFS/MP3.
- [ ] **Unificación del Header (`y = 0..17/20`) y affordance de botones en reposo:**
  - Mantener consistencia total de altura, posición de pila (`x=183`), ícono de modo y estado `[A]` en los 4 modos.
  - En pantallas de reposo, reforzar la pista visual no verbal de `►` (tocar `BOOT` para activar) y puntos/carrusel (tocar `PWR` para pasar página).
- [x] **Indicador de batería baja amigable:** implementada `EpdDriver::drawLowBatteryScreen()` (ícono grande de pilita + rayo + `CARGAR`) al despertar cuando `batteryLevel == 0` (`<3.58 V`), acompañada de 3 destellos LED.

### Prioridad 3 — Profundidad Pedagógica (Alfabetización y Pensamiento Matemático)
- [x] **Doble grafema Mayúscula + minúscula escolar en Modo Abecedario:** activado `SHOW_LOWERCASE_BADGE = True` en `generate_abc_graphics.py` con margen limpio de `14 px` respecto a los puntos de slot en `y=144`.
- [x] **Pausas de anticipación pedagógica (*Active Recall*) y refuerzo de cardinalidad:** pausa abortable de `320 ms` antes del número final en Números + cierre celebratorio (`-2`) de toda la colección, y pausa abortable de síntesis de `300 ms` en `► PALABRA ◄` antes de leer el nombre completo en Animales y Abecedario.
- [ ] **Conciencia silábica rítmica (puente real hacia la lectura en español):**
  - En español la unidad fonológica más natural para niños de 3–5 años es la **sílaba** antes que la letra aislada.
  - *Propuesta:* en Modo Animales/Abecedario, agregar una fase previa o alternativa de **separación en sílabas con micro-palma** (ej. `PE - RRO`, `TOR - TU - GA`, `E - LE - FAN - TE`) subrayando cada bloque silábico al ritmo de una palma suave (~8 KB en LittleFS).
- [ ] **Micro-juego de "Anticipación / Adivinanza" (*Active Recall* sin botones extra):**
  - El aprendizaje significativo se multiplica cuando el niño **predice** antes de ver la respuesta.
  - *En Animales (opcional por toggle adulto):* al pasar de página suena primero el sonido real del animal con una silueta o signo `?` grande en pantalla; al tocar `BOOT`, se revela el animal ilustrado y se dice su nombre (*"¡Adiviná quién es!"*).
  - *En Números:* tras contar hasta `N-1`, hacer una pausa breve (~350 ms) con la última manzana parpadeando en contorno antes de iluminarla y decir el total, invitando al niño a decir el último número en voz alta.
- [ ] **Filtro "Solo Vocales (`A E I O U`)" en Abecedario:**
  - Ideal para niños de 2.5–4 años que recién arrancan con las 5 vocales sin abrumarse con 27 letras (0 KB extra de audio/gráficos).

### Prioridad 4 — Interacción por Voz / Sonido con el Micrófono Onboard (`ES8311`)
- [ ] **Disparador mágico por voz o aplauso (VAD ultra-liviano en Core 0):**
  - La placa ya integra micrófono conectado al `ES8311`. Sin necesidad de reconocimiento de voz en la nube ni WiFi, un detector simple de pico de energía/soplido/aplauso permite momentos mágicos 100% offline:
    - En *La Brujita Tapita*: soplar o gritar *"¡PUF!"* cuando está en reposo para lanzar el hechizo y empezar la canción.
    - En *Animales*: imitar el rugido/ladrido o aplaudir para que el animal vuelva a saltar.

---

## 5. Pipeline Estándar para Producir Nuevas Escenas de Canciones (Estilo Gemini / Ilustrado)

Cuando se incorporen nuevas ilustraciones generadas o dibujadas para cualquier canción:

1. **Consistencia de prompt y cámara:**
   - Fondo **blanco puro (`#FFFFFF`)**, tinta negra limpia + sombreado suave aguado, sin bordes cortados, proporción **3:2** (se recorta limpio a `200×128` = `1.5625:1`).
   - Pedir pares o tríos **"mismo fondo, misma cámara, mismo personaje, solo cambia pose/acción/objetos"** para garantizar registro pixel-locked en `SSD1681`.
2. **Script dedicado reproducible (`tools/build_<cancion>_frames.py`):**
   - Guardar originales en `assets/song_scenes/<id>_src/`.
   - Aplicar recorte fijo por bloque de escenario (`HOUSE_CROP`, `SEA_CROP`, etc.), `UnsharpMask`, normalización limpia (`white_min ~242`, `black_pt ~92`, `gamma ~1.25`) y tramado **Atkinson**.
   - Derivar frames de efecto e-Ink (chispas intermedias, desvanecimiento fantasma 50% → 0% sobre fondo intacto, balanceo/salpicadura) manteniendo 100% el trazo de las maestras.
   - Exportar `assets/song_scenes/<id>/<id>_XX.bin` (`3200 B` exactos) + `<id>_XX_1bit.png` + `frame_audit.json` + hoja `tools/preview_<id>_frames.png`.
3. **Auditoría visual obligatoria antes de compilar:**
   - Inspeccionar cada frame en `tools/preview_<id>_frames.png` y `tools/preview_songs_part*.png`:
     - Ningún elemento cortado ni artefacto en bordes.
     - Cobertura de tinta entre `6%` y `25%` (excepciones justificadas `<=65%`).
     - Peso `zlib` de cada frame `<= 4096 B` (margen recomendado `< 2500 B`).
4. **Coreografía en `tools/song_lyrics_manifest.json`:**
   - Alternar actos tranquilos (`fast_ghost: false`, 600–1500 ms) con ráfagas expresivas (`fast_ghost: true`, 260–480 ms).
   - Colocar `full_refresh: true` **solo** en cortes narrativos / golpes musicales (2–3 veces en canciones de 2–4 min).
5. **Verificación y flasheo:**
   - `python tools/generate_song_graphics.py`
   - `pytest -v tests/test_assets_and_firmware.py`
   - `pio run`
   - `python tools/flash.py --both`

---

## 6. Protocolo Obligatorio de Ilustraciones de Animales/Personajes y Gate de Calidad

Todo personaje nuevo o rediseñado en `MODE_ANIMALS` y `MODE_ABC` sigue un estándar estricto para garantizar estética de **libro infantil publicado** (como *Elefante*, *Golpeteo* y *La Brujita Tapita*):

1. **Sin primitivas geométricas para seres vivos:** prohibido construir animales, personas o monstruos con `<ellipse>`/`<rect>`/`<polygon>` manuales en SVG o PIL. Las primitivas quedan reservadas solo para UI (pila, flechas, barras, puntos, burbujas).
2. **Hoja maestra 2-paneles (`assets/custom_sprites_src/<id>_sheet.(png|jpg)`):**
   - Proporción **16:9**, fondo **100% blanco puro (`#FFFFFF`)**, tinta negra limpia y expresiva.
   - **Izquierda (Frame A):** pose de reposo simpática. **Derecha (Frame B):** pose de acción/sonido con amplio aire blanco arriba a la derecha.
   - Mismo personaje y misma escala en ambos lados; **sin recuadros, sin línea divisoria, sin texto ni burbujas**.
3. **Conversión determinista (`tools/build_storybook_animals.py`):**
   - Detecta automáticamente el valle blanco central (40%–60%) y recorta cada panel por bounding box de tinta.
   - Aplica `UnsharpMask(1.0, 145, 3)`, normalización `white_min=236`, `black_pt=128`, `gamma=1.60` y tramado **Atkinson** clásico.
   - Exporta `168×128` con burbuja de onomatopeya vectorizada *solo* en Frame B (`assets/custom_sprites/<id>_{a,b}.png`) y `128×128` sin burbuja para ABC (`assets/abc_sprites/` o `assets/abc_extra_sprites/`).
   - `generate_abc_reused_sprites.py` y `generate_abc_extra_reused.py` respetan automáticamente cualquier `<id>_sheet.*` existente para no pisarlo jamás.
4. **Criterios de aceptación / rechazo (Gate Visual):**
   - Inspeccionar con `read_file` la hoja original y los renders 1-bit (`tools/preview_storybook_6.png`, `tools/preview_sheet.png`, `tools/preview_abc_*.png`).
   - Rechazar y revertir si hay anatomía rígida/artificial, texto espurio, ruido en el fondo blanco, recorte de extremidades, burbuja tapando la cara, `diff_AB < 7.5%` (en ABC Extra) o encogimiento relativo (`hb/ha < 0.92` o `wb/wa < 0.92` en Slot 0).
   - **Contingencia HTTP 503:** si `image-generator` no tiene capacidad, no improvisar SVGs; mantener el sprite previo y entregar al usuario el prompt exacto listo para generar externamente.
5. **Gate Auditivo (`tools/update_audio_pack.py`):**
   - Todo sonido de animal o SFX reemplazado debe masterizarse a PCM **16 kHz, 16-bit, Mono** (`highpass=f=180..220`, compresión suave, `fade-in 12 ms`, `fade-out 65 ms`, normalizado a `-1 dBFS`, `peak > 10000`, `RMS >= 2400`).
   - Es obligatorio **escucharlo con `read_file`** antes de inyectarlo en `data/audio_pack.bin` (`APK1`/`ADP1`) con `python tools/update_audio_pack.py <id>=<ruta.wav>`.
