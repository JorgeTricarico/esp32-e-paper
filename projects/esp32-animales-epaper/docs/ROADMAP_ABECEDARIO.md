# Roadmap v2 — Modo Abecedario (esp32-animales-epaper)

Mejoras futuras pospuestas deliberadamente para mantener v1 simple, estable y dentro del presupuesto de memoria LittleFS / Flash:

1. **Minúscula escolar bajo el badge (`SHOW_LOWERCASE_BADGE = True`)**
   - Activar la bandera `SHOW_LOWERCASE_BADGE = True` en `tools/generate_abc_graphics.py` y regenerar `src/assets/abc_gfx.h`.
   - Muestra la mayúscula arriba (`y=28..99`, `ABC_BADGE_INV_H=72`) y la minúscula escolar debajo (`y=106..143`) dentro de la Subzona 2A para asociar ambos grafemas.

2. **Filtro "Solo Vocales (A–E–I–O–U)" (0 KB extra)**
   - Sub-filtro opcional dentro del modo Abecedario que recorre únicamente las 5 vocales (`avion`, `elefante`, `isla`, `oveja`, `uva`), aprovechando la distinción visual de las vocales (micro-estrellita 5×5 en el recuadro de la letra).

3. **Modo "Adivina la letra" (`¿Con qué letra empieza?`)**
   - Reutiliza los sprites actuales mostrando un signo `?` en Subzona 2A y dos botones de selección en Zona 3 para que el niño identifique la letra inicial de la palabra ilustrada.

4. **Conciencia silábica con palmas (1 WAV aplauso ~8 KB)**
   - Al reproducir la palabra en modo Abecedario, acompañar cada sílaba con un sonido corto de palma/aplauso (`clap.wav` ~8 KB en LittleFS) y resaltado por sílaba.

5. **Micro-SFX opcionales en objetos del abecedario**
   - Efectos de sonido breves (avión, barco, reloj, xilófono, etc.) almacenados en LittleFS o tarjeta SD si se amplía la capacidad de almacenamiento de audio.
