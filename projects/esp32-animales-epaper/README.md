# 🐾 Mi Libro Interactivo — ESP32-S3 e-Paper (4 Modos Educativos)

Libro infantil interactivo autónomo para la placa **Waveshare ESP32-S3-ePaper-1.54** (`ESP32-S3`, pantalla e-Paper 200×200 1-bit `SSD1681`, códec de audio `ES8311` + amplificador `NS4150B`, 8 MB Flash USB-only con **6.5 MB LittleFS**).

Diseñado para acompañar la primera infancia (**2 a 6 años**) sin luz azul ni pantallas sobreestimulantes: combina **animales con sonidos reales**, **abecedario ilustrado (81 ítems)**, **números del 1 al 30 con valor posicional concreto** y **canciones infantiles ilustradas con animación sincronizada y efecto fantasma e-Ink**.

> **Harness de UX Infantil, Pedagogía y Arte e-Paper:** ver [`docs/HARNESS_UX_PEDAGOGIA.md`](docs/HARNESS_UX_PEDAGOGIA.md) y el [`AGENTS.md`](../../AGENTS.md) raíz del repositorio.

<p align="center">
  <img src="tools/cover_preview.png" alt="Portada e-Paper 200x200" width="240" />
</p>

---

## ✨ Los 4 Modos Educativos

1. **🐾 Modo Animales (24 personajes):**
   - `Perro`, `Gorrión`, `Gato`, `Benteveo`, `Vaca`, `Hornero`, `Pato`, `Tero`, `León`, `Colibrí`, `Oveja`, `Lechuza`, `Sapo`, `Jirafa`, `Elefante`, `Tortuga`, `Mono`, `Zorro`, `Caballo`, `Tigre`, `Grillo`, `Cerdo`, `Esqueleto` y `Monstruo`.
   - Frame A/B + sonido real + deletreo letra por letra sincronizado en pantalla (`B` = *"be larga"*, `V` = *"ve corta"*, `W` = *"doble ve"*, `Y` = *"i griega"*) + palabra completa (`► PALABRA ◄`) + sonido de cierre.
2. **🔤 Modo Abecedario (27 letras × 3 dibujos = 81 ítems):**
   - Cada letra rota entre 3 palabras ilustradas distintas con animación A/B, voz natural pausada (`<Letra> de <Palabra>`), 100% de cobertura SFX y deletreo interactivo.
3. **🔢 Modo Números (1 al 30):**
   - `1..10`: conteo uno-a-uno encendiendo cada manzana sincronizada con la voz.
   - `11..30`: descomposición concreta en cajones de 10 (`10 + U`, `20 + U`, `10+10+10`) + manzanas sueltas.
4. **🎵 Modo Canciones (8 canciones de jardín):**
   - *La Lechuza*, *Golpeteo*, *Debajo de un Botón*, *Cucú la Rana*, *El Barquito*, *La Brujita Tapita* (12 frames ilustrados + 11 actos con ráfagas `GHOST_FAST` y efecto fantasma real al desaparecer), *Sol Solecito* y *Luna Cansada* (12 frames + 11 actos).
   - Audio MP3 40 kbps CBR mono @ 16 kHz (`minimp3.h`), gráficos 1-bit comprimidos en `data/songs/songs_gfx.zpk` (descompresión ROM `miniz`) y letra sincronizada en el footer.

---

## 🎮 Controles (2 Botones Físicos)

| Botón | Gesto | Acción |
| :--- | :--- | :--- |
| **`BOOT`** (`GPIO 0`) | **Clic corto** | Activa la magia: reproduce sonido/deletreo, cuenta el número o inicia/detiene la canción. |
| **`BOOT`** (`GPIO 0`) | **Mantener 3 s** | Activa / desactiva el modo deletreo / conteo paso a paso (ícono `[A]` / `[A̶]`). |
| **`PWR`** (`GPIO 18`) | **Clic corto** | Pasa al siguiente ítem (cancela al instante cualquier audio/animación en curso). |
| **`PWR`** (`GPIO 18`) | **Mantener 3 s** | Muestra *"¡HASTA PRONTO!"*, fija la portada ilustrada (`0 µA`) y entra en **Deep Sleep**. |
| **`PWR + BOOT`** | **Acorde ~0.9 s** | Cambia entre los 4 modos (`Animales → Abecedario → Números → Canciones`). |

> Tras **3 minutos** de inactividad (cuando no hay host USB conectado), fija la portada ilustrada y entra automáticamente en Deep Sleep (`0 µA`).

---

## 🧱 Arquitectura

```text
projects/esp32-animales-epaper/
├── docs/
│   ├── HARNESS_UX_PEDAGOGIA.md     # Contrato e-Paper, pedagogía infantil y roadmap priorizado
│   └── ROADMAP_ABECEDARIO.md       # Mejoras futuras específicas del Modo Abecedario
├── include/
│   ├── app_state.h                 # Máquina de estados pura (4 modos, testeable en host)
│   ├── audio_es8311.h              # Driver I2C/I2S ES8311 + ADPCM APK1 + streaming MP3
│   ├── board_pins.h                # Pinout Waveshare ESP32-S3-ePaper-1.54
│   ├── epd_driver.h                # Driver SPI SSD1681 (Full + Partial + PartialFast)
│   ├── input_manager.h             # Debouncer dual + acorde PWR+BOOT
│   └── minimp3.h                   # Decodificador MP3 liviano
├── src/
│   ├── main.cpp                    # Dual-Core FreeRTOS (Core 0: Audio | Core 1: Input/EPD)
│   ├── epd_driver.cpp              # LUTs Full / Partial / PartialFast + descompresión ROM miniz
│   └── assets/                     # Headers PROGMEM comprimidos (animals, abc, abc_extra, num, songs, cover)
├── data/                           # Partición LittleFS (6.5 MB)
│   ├── audio_pack.bin              # Pack APK1 con 127+ clips cortos IMA-ADPCM
│   ├── abc/extra_phrases.bin       # Frases slots 2 y 3 del Abecedario
│   └── songs/                      # 8 MP3 40k + songs_gfx.zpk (escenas y letras zlib)
├── tools/
│   ├── flash.py                    # Auto-flasheo USB en espera (--both para Firmware + LittleFS)
│   ├── build_tapita_frames.py      # Pipeline de 12 frames 1-bit + ghosting para La Brujita Tapita
│   ├── generate_*_graphics.py      # Generadores de assets 1-bit + hojas preview_*.png
│   ├── prepare_*.py                # Generadores de audio y manifiestos
│   ├── pack_littlefs_audio.py      # Empaquetador APK1 para LittleFS
│   └── studio_server.py / studio.html
└── tests/
    └── test_assets_and_firmware.py # Suite automatizada de integridad (17 tests)
```

---

## 🚀 Cómo Compilar, Probar y Flashear

```powershell
cd projects\esp32-animales-epaper

# 1. Regenerar gráficos de canciones (si se editaron escenas o song_lyrics_manifest.json)
python tools/generate_song_graphics.py

# 2. Ejecutar suite de verificación de assets, particiones y firmware
pytest tests/test_assets_and_firmware.py -v

# 3. Compilar firmware
pio run -e esp32-s3-paper

# 4. Flashear solo firmware (espera conexión USB automáticamente)
python tools/flash.py

# 5. Flashear firmware + LittleFS completo (si cambió data/)
python tools/flash.py --both
```
