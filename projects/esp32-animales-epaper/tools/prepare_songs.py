#!/usr/bin/env python3
"""
Generador de audios limpios y letras sincronizadas para el Modo 4: Canciones
(8 canciones de rutina/ronda de Nivel Inicial - Sala de 4):
  0. lechuza  - La lechuza hace shhh (referencia aprobada)
  1. golpeteo - Golpeteo (Vuelta Canela - del informe del jardin)
  2. boton    - Debajo de un boton
  3. cucu     - Cucu cantaba la rana
  4. barquito - El barquito chiquitito
  5. tapita   - La brujita Tapita
  6. sol      - Sol solecito
  7. quiero   - Quiero para mi (Canticuenticos - del informe del jardin)

Elimina bateria y bajos con Demucs htdemucs (solo voz + melodia sin segunda
parte instrumental), transcribe timestamps exactos con faster-whisper, recorta
~28-34 s por cancion y genera:
  - data/songs/<id>_v.adp         (16 kHz IMA-ADPCM limpio, <300Hz < 20%)
  - tools/songs_preview/<id>_v.wav
  - tools/song_lyrics_manifest.json (4 partes de letra + cue_pct reales)
  - data/songs/modo_canciones.adp

Uso:
  python tools/prepare_songs.py --probe   # Transcribe ventanas de 48s con Whisper
  python tools/prepare_songs.py           # Genera audios y manifest final
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import shutil
import struct
import subprocess
import sys
import unicodedata
import urllib.request
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import compress_littlefs_adpcm as cla  # noqa: E402
import prepare_letters as pl  # noqa: E402
import prepare_num_audio as pna  # noqa: E402

SAMPLE_RATE = 16000
TARGET_RMS = 3800.0
MAX_PEAK = 23170  # -3 dBFS estricto para cero saturacion en NS4150B
PROBE_WINDOW_SEC = 48.0
MAX_CLIP_SEC = 280.0
FADE_IN_SEC = 0.25
TAIL_SILENCE_SEC = 0.25
DEFAULT_CROSSFADE_SEC = 1.5
DEFAULT_FADE_OUT_SEC = 1.5
DEMUCS_OTHER_GAIN = 0.32

ROOT_DIR = TOOLS_DIR.parent
CACHE_DIR = TOOLS_DIR / ".song_cache"
STEM_CACHE_DIR = CACHE_DIR / "demucs_stems"
OUT_DATA_DIR = ROOT_DIR / "data" / "songs"
OUT_PREVIEW_DIR = TOOLS_DIR / "songs_preview"
OUT_MANIFEST = TOOLS_DIR / "song_lyrics_manifest.json"
AUDIO_PACK_PATH = ROOT_DIR / "data" / "audio_pack.bin"


# Especificacion por cancion validada con Whisper word_timestamps + envolventes RMS
SONG_SPECS: List[Dict[str, Any]] = [
    {
        "id": "lechuza",
        "enabled": True,
        "probe_from": 14.0,
        "vocal_demucs": False,  # Ya es voz dulce cuna sin bateria
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=CoqTMFENkbo"),
            ("yt", "https://www.youtube.com/watch?v=FNUiHrFNZIM"),
        ],
        "segments": [(15.2, 103.5)],
        "fade_out_sec": 2.8,
        "parts": [
            {"lines": ["LA LECHUZA, LA LECHUZA,", "HACE SHHH, HACE SHHH"], "cue_sec": 15.2, "stage": 0},
            {"lines": ["TODOS CALLADITOS", "COMO LA LECHUZA,", "QUE HACE SHHH"], "cue_sec": 24.5, "stage": 1},
            {"lines": ["LA LECHUZA, LA LECHUZA,", "HACE SHHH, HACE SHHH"], "cue_sec": 32.5, "stage": 2},
            {"lines": ["TODOS CALLADITOS", "COMO LA LECHUZA,", "QUE HACE SHHH"], "cue_sec": 40.5, "stage": 3},
            {"lines": ["LA LECHUZA, LA LECHUZA,", "HACE SHHH, HACE SHHH"], "cue_sec": 49.0, "stage": 0},
            {"lines": ["TODOS CALLADITOS", "COMO LA LECHUZA,", "QUE HACE SHHH"], "cue_sec": 57.0, "stage": 1},
            {"lines": ["LA LECHUZA, LA LECHUZA,", "HACE SHHH, HACE SHHH"], "cue_sec": 65.0, "stage": 2},
            {"lines": ["TODOS CALLADITOS", "COMO LA LECHUZA,", "QUE HACE SHHH"], "cue_sec": 73.0, "stage": 3},
            {"lines": ["LA LECHUZA, LA LECHUZA,", "HACE SHHH, HACE SHHH"], "cue_sec": 80.9, "stage": 2},
            {"lines": ["TODOS CALLADITOS", "COMO LA LECHUZA,", "¡SHHH, SHHH!"], "cue_sec": 89.0, "stage": 3},
        ],
    },
    {
        "id": "golpeteo",
        "enabled": True,
        "probe_from": 14.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=9BhCwRR9ixU"),
            ("yt", "https://www.youtube.com/watch?v=rd6Yly1ad-A"),
        ],
        "segments": [(14.0, 135.2)],
        "fade_out_sec": 1.5,
        "parts": [
            # R1
            {"lines": ["SI GOLPEO Y GOLPETEO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 14.4, "stage": 0},
            {"lines": ["SI APLAUDO Y APLAUDO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 21.1, "stage": 1},
            {"lines": ["SI ENLAZO LOS DEDOS,", "SE PARECE A UN", "PUERCOESPÍN"], "cue_sec": 27.1, "stage": 2},
            {"lines": ["PARA AFUERA Y ADENTRO,", "CON LAS MANOS", "JUEGO ASÍ"], "cue_sec": 33.1, "stage": 3},
            # R2
            {"lines": ["SI GOLPEO Y GOLPETEO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 39.9, "stage": 0},
            {"lines": ["SI APLAUDO Y APLAUDO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 45.9, "stage": 1},
            {"lines": ["SI ENLAZO LOS DEDOS,", "SE PARECE A UN", "PUERCOESPÍN"], "cue_sec": 51.9, "stage": 2},
            {"lines": ["PARA AFUERA Y ADENTRO,", "CON LAS MANOS", "JUEGO ASÍ"], "cue_sec": 56.9, "stage": 3},
            # R3
            {"lines": ["SI GOLPEO Y GOLPETEO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 62.9, "stage": 0},
            {"lines": ["SI APLAUDO Y APLAUDO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 68.9, "stage": 1},
            {"lines": ["SI ENLAZO LOS DEDOS,", "SE PARECE A UN", "PUERCOESPÍN"], "cue_sec": 74.9, "stage": 2},
            {"lines": ["PARA AFUERA Y ADENTRO,", "CON LAS MANOS", "JUEGO ASÍ"], "cue_sec": 79.9, "stage": 3},
            # R4
            {"lines": ["SI GOLPEO Y GOLPETEO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 85.9, "stage": 0},
            {"lines": ["SI APLAUDO Y APLAUDO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 91.9, "stage": 1},
            {"lines": ["SI ENLAZO LOS DEDOS,", "SE PARECE A UN", "PUERCOESPÍN"], "cue_sec": 97.9, "stage": 2},
            {"lines": ["PARA AFUERA Y ADENTRO,", "CON LAS MANOS", "JUEGO ASÍ"], "cue_sec": 102.9, "stage": 3},
            # R5
            {"lines": ["SI GOLPEO Y GOLPETEO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 108.9, "stage": 0},
            {"lines": ["SI APLAUDO Y APLAUDO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 114.8, "stage": 1},
            {"lines": ["SI ENLAZO LOS DEDOS,", "SE PARECE A UN", "PUERCOESPÍN"], "cue_sec": 120.5, "stage": 2},
            {"lines": ["PARA AFUERA Y ADENTRO,", "CON LAS MANOS", "JUEGO ASÍ"], "cue_sec": 126.2, "stage": 3},
        ],
    },
    {
        "id": "boton",
        "enabled": True,
        "probe_from": 46.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=0CaPFVSCb_Q"),
            ("yt", "https://www.youtube.com/watch?v=tNWPf8Bh2P4"),
        ],
        "segments": [(20.3, 97.2)],
        "fade_out_sec": 1.2,
        "parts": [
            {"lines": ["DEBAJO DE UN BOTÓN,", "TON, TON,", "QUE ENCONTRÓ MARTÍN"], "cue_sec": 20.3, "stage": 0},
            {"lines": ["HABÍA UN RATÓN,", "¡AY QUÉ CHIQUITÍN,", "TIN, TIN!"], "cue_sec": 25.0, "stage": 1},
            {"lines": ["ERA EL RATÓN, TON, TON,", "QUE ENCONTRÓ MARTÍN", "DEBAJO DE UN BOTÓN"], "cue_sec": 32.0, "stage": 2},
            {"lines": ["¿DÓNDE ENCONTRÓ", "EL RATÓN MARTÍN?", "¿EN SU CASA? ¡NO!"], "cue_sec": 40.0, "stage": 3},
            {"lines": ["DEBAJO DE UN BOTÓN,", "TON, TON,", "QUE ENCONTRÓ MARTÍN"], "cue_sec": 48.0, "stage": 0},
            {"lines": ["HABÍA UN RATÓN,", "¡AY QUÉ CHIQUITÍN,", "TIN, TIN!"], "cue_sec": 53.5, "stage": 1},
            {"lines": ["ERA EL RATÓN, TON, TON,", "QUE ENCONTRÓ MARTÍN", "DEBAJO DE UN BOTÓN"], "cue_sec": 61.5, "stage": 2},
            {"lines": ["¿DÓNDE ESTABA EL RATÓN?", "¡DEBAJO DE UN BOTÓN!"], "cue_sec": 68.0, "stage": 3},
            {"lines": ["DEBAJO DE UN BOTÓN,", "TON, TON,", "QUE ENCONTRÓ MARTÍN"], "cue_sec": 76.5, "stage": 0},
            {"lines": ["HABÍA UN RATÓN,", "¡AY QUÉ CHIQUITÍN,", "TIN, TIN!"], "cue_sec": 82.5, "stage": 1},
            {"lines": ["ERA EL RATÓN, TON, TON,", "QUE ENCONTRÓ MARTÍN", "¡DEBAJO DE UN BOTÓN!"], "cue_sec": 89.0, "stage": 3},
        ],
    },
    {
        "id": "cucu",
        "enabled": True,
        "probe_from": 8.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=pdSGbZPq1Gg"),
            ("yt", "https://www.youtube.com/watch?v=aZ8jEz00qGc"),
        ],
        "segments": [(9.5, 44.2), (53.5, 96.8)],
        "crossfade_sec": 1.5,
        "fade_out_sec": 2.5,
        "parts": [
            # R1
            {"lines": ["CUCÚ, CANTABA LA RANA,", "CUCÚ, DEBAJO DEL AGUA"], "cue_sec": 9.5, "stage": 0},
            {"lines": ["CUCÚ, PASÓ UN CABALLERO", "DE CAPA Y SOMBRERO"], "cue_sec": 16.0, "stage": 1},
            {"lines": ["PASÓ UNA SEÑORA,", "PASÓ UN MARINERO", "VENDIENDO FLOREROS"], "cue_sec": 22.0, "stage": 2},
            {"lines": ["CUCÚ, PIDIÓLE UN RAMITO", "Y NO SE LO DIERON,", "SE PUSO A LLORAR"], "cue_sec": 34.0, "stage": 3},
            # R2
            {"lines": ["CUCÚ, CANTABA LA RANA,", "CUCÚ, DEBAJO DEL AGUA"], "cue_sec": 58.0, "stage": 0},
            {"lines": ["CUCÚ, PASÓ UN CABALLERO", "DE CAPA Y SOMBRERO"], "cue_sec": 67.0, "stage": 1},
            {"lines": ["PASÓ UNA SEÑORA,", "PASÓ UN MARINERO", "VENDIENDO FLOREROS"], "cue_sec": 73.0, "stage": 2},
            {"lines": ["CUCÚ, PIDIÓLE UN RAMITO", "Y NO SE LO DIERON,", "SE PUSO A LLORAR"], "cue_sec": 85.0, "stage": 3},
        ],
    },
    {
        "id": "barquito",
        "enabled": True,
        "probe_from": 12.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=cpefXJXrH3s"),
            ("yt", "https://www.youtube.com/watch?v=bfQT4uYHMBE"),
        ],
        "segments": [(13.5, 120.5)],
        "fade_out_sec": 1.0,
        "parts": [
            # R1
            {"lines": ["HABÍA UNA VEZ", "UN BARCO CHIQUITO"], "cue_sec": 13.5, "stage": 0},
            {"lines": ["QUE NO PODÍA,", "NO PODÍA NAVEGAR"], "cue_sec": 21.5, "stage": 1},
            {"lines": ["PASARON UNA, DOS, TRES,", "CUATRO, CINCO, SEIS,", "SIETE SEMANAS"], "cue_sec": 25.2, "stage": 2},
            {"lines": ["Y EL BARQUITO", "QUE NO PODÍA NAVEGAR"], "cue_sec": 38.7, "stage": 1},
            {"lines": ["Y SI ESTA HISTORIA", "NO LES PARECE LARGA,", "LA VOLVEREMOS A EMPEZAR"], "cue_sec": 43.0, "stage": 3},
            # R2
            {"lines": ["HABÍA UNA VEZ", "UN BARCO CHIQUITO"], "cue_sec": 66.0, "stage": 0},
            {"lines": ["QUE NO PODÍA,", "NO PODÍA NAVEGAR"], "cue_sec": 77.0, "stage": 1},
            {"lines": ["PASARON UNA, DOS, TRES,", "CUATRO, CINCO, SEIS,", "SIETE SEMANAS"], "cue_sec": 81.0, "stage": 2},
            {"lines": ["Y EL BARQUITO", "QUE NO PODÍA NAVEGAR"], "cue_sec": 95.0, "stage": 1},
            {"lines": ["Y SI ESTA HISTORIA", "NO LES PARECE LARGA,", "¡LA VOLVEREMOS A EMPEZAR!"], "cue_sec": 99.0, "stage": 3},
        ],
    },
    {
        "id": "tapita",
        "enabled": True,
        "probe_from": 4.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=Ic_MbWSYh54"),
            ("yt", "https://www.youtube.com/watch?v=XTpWPVXIRFE"),
        ],
        "segments": [(4.5, 132.5)],
        "fade_out_sec": 1.2,
        "parts": [
            {"lines": ["LA BRUJITA TAPITA", "VIVÍA EN UN TAPÓN", "SIN PUERTA NI BALCÓN"], "cue_sec": 4.5, "stage": 0},
            {"lines": ["VIVÍA EN UN TAPÓN", "CON UNA ESCOBITA", "Y UN ESCOBILLÓN"], "cue_sec": 13.6, "stage": 1},
            {"lines": ["LA BRUJITA HACÍA", "MUCHAS BRUJERÍAS,", "¡ABRACADABRA, PUF!"], "cue_sec": 21.5, "stage": 2},
            {"lines": ["LA BRUJITA TAPITA", "QUERÍA NAVEGAR,", "EN UN CORCHO AL MAR"], "cue_sec": 29.8, "stage": 3},
            {"lines": ["TAMBIÉN QUISO VOLAR", "Y SUBIÓ A UNA FLECHA", "JUSTO A LA MITAD"], "cue_sec": 38.0, "stage": 1},
            {"lines": ["EL CORCHO SE HUNDIÓ,", "LA FLECHA SE ROMPIÓ,", "¡ABRACADABRA, PUF!"], "cue_sec": 46.0, "stage": 2},
            {"lines": ["QUISO DESAPARECER", "MIRÁNDOSE AL ESPEJO:", "UNO, DOS Y TRES"], "cue_sec": 54.5, "stage": 0},
            {"lines": ["NO SE VIO, ¿POR QUÉ?", "¡PORQUE LA DESPISTADA", "MIRABA LA PARED!"], "cue_sec": 62.5, "stage": 2},
            {"lines": ["¡ABRACADABRA,", "PATA DE CABRA,", "¡PUF, PUF, PUF!"], "cue_sec": 78.0, "stage": 2},
            {"lines": ["TAPITA SE COMPRÓ", "ESCOBA SUPER SPORT,", "¡SE OLVIDÓ EL MOTOR!"], "cue_sec": 102.0, "stage": 1},
            {"lines": ["LA BRUJITA HACÍA", "MUCHAS BRUJERÍAS,", "¡ABRACADABRA, PUF!"], "cue_sec": 118.0, "stage": 3},
        ],
    },
    {
        "id": "sol",
        "enabled": True,
        "probe_from": 78.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=Cb6Y4N8cCtw"),
            ("yt", "https://www.youtube.com/watch?v=CuHXVYsY5Vo"),
        ],
        "segments": [(23.0, 58.2), (75.0, 132.6)],
        "crossfade_sec": 1.5,
        "fade_out_sec": 1.0,
        "parts": [
            # R1
            {"lines": ["SOL, SOLECITO,", "CALIÉNTAME UN POQUITO", "POR TODA LA SEMANA"], "cue_sec": 23.0, "stage": 0},
            {"lines": ["LUNA LUNERA,", "CASCABELERA,", "CINCO POLLITOS"], "cue_sec": 31.2, "stage": 1},
            {"lines": ["CARACOL, CARACOL,", "A LA UNA SALE EL SOL,", "PINOCHO TOCA TAMBOR"], "cue_sec": 40.0, "stage": 2},
            {"lines": ["SOL, SOLECITO,", "CALIÉNTAME UN POQUITO", "POR TODA LA SEMANA"], "cue_sec": 49.0, "stage": 3},
            # R2
            {"lines": ["SOL, SOLECITO,", "CALIÉNTAME UN POQUITO", "POR TODA LA SEMANA"], "cue_sec": 79.4, "stage": 0},
            {"lines": ["LUNA LUNERA,", "CASCABELERA,", "CINCO POLLITOS"], "cue_sec": 88.2, "stage": 1},
            {"lines": ["CARACOL, CARACOL,", "A LA UNA SALE EL SOL,", "PINOCHO TOCA TAMBOR"], "cue_sec": 97.0, "stage": 2},
            # R3
            {"lines": ["SOL, SOLECITO,", "CALIÉNTAME UN POQUITO", "POR TODA LA SEMANA"], "cue_sec": 105.8, "stage": 0},
            {"lines": ["LUNA LUNERA,", "CASCABELERA,", "CINCO POLLITOS"], "cue_sec": 114.4, "stage": 1},
            {"lines": ["CARACOL, CARACOL,", "PINOCHO TOCA TAMBOR,", "¡CUCHARA Y TENEDOR!"], "cue_sec": 123.2, "stage": 3},
        ],
    },
    {
        "id": "luna_cansada",
        "enabled": True,
        "probe_from": 19.0,
        "vocal_demucs": False,  # Conservar arreglo acustico completo (guitarra, quenas, violin, clarinete)
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=tudwNZGbWXY"),
        ],
        "segments": [(4.2, 253.5)],
        "fade_out_sec": 2.2,
        "acts": [
            {"cue_sec": 4.2,   "full_refresh": False, "frame_interval_ms": 2000, "frames": [0, 1, 0, 2]},
            {"cue_sec": 48.5,  "full_refresh": False, "frame_interval_ms": 1100, "frames": [3, 4]},
            {"cue_sec": 62.3,  "full_refresh": False, "frame_interval_ms": 680,  "frames": [5, 6, 7, 8]},
            {"cue_sec": 76.0,  "full_refresh": True,  "frame_interval_ms": 2100, "frames": [2, 1, 0, 2]},
            {"cue_sec": 103.5, "full_refresh": False, "frame_interval_ms": 1050, "frames": [3, 4]},
            {"cue_sec": 116.8, "full_refresh": False, "frame_interval_ms": 650,  "frames": [5, 6, 7, 8]},
            {"cue_sec": 131.5, "full_refresh": True,  "frame_interval_ms": 1800, "frames": [9, 10, 11, 10]},
            {"cue_sec": 163.5, "full_refresh": False, "frame_interval_ms": 1900, "frames": [9, 10, 9, 11]},
            {"cue_sec": 190.8, "full_refresh": False, "frame_interval_ms": 1000, "frames": [3, 4]},
            {"cue_sec": 204.6, "full_refresh": False, "frame_interval_ms": 650,  "frames": [5, 6, 7, 8]},
            {"cue_sec": 218.2, "full_refresh": True,  "frame_interval_ms": 1500, "frames": [9, 10, 11, 9]},
        ],
        "parts": [
            {"lines": ["LUNA CANSADA", "CANTICUÉNTICOS"], "cue_sec": 4.2, "stage": 0},
            {"lines": ["LUNA ESTÁ CANSADA,", "NO LA NOMBREN MÁS"], "cue_sec": 19.6, "stage": 0},
            {"lines": ["QUE DE TANTA POESÍA", "SE ESTÁ QUERIENDO", "ESCAPAR"], "cue_sec": 26.8, "stage": 1},
            {"lines": ["POR LAS NOCHES TENGO", "MUCHA SOLEDAD"], "cue_sec": 34.4, "stage": 2},
            {"lines": ["QUIERO OÍR OTRA HISTORIA,", "QUIERO CAMBIARME", "EL DISFRAZ"], "cue_sec": 41.7, "stage": 0},
            {"lines": ["LUNA, LUNA, LUNA,", "TE QUEREMOS PINTAR"], "cue_sec": 48.7, "stage": 3},
            {"lines": ["LA CARITA REDONDA", "DEL COLOR DEL CARNAVAL"], "cue_sec": 55.5, "stage": 4},
            {"lines": ["LUNA, LUNA, LUNA,", "LA TRISTEZA SE IRÁ"], "cue_sec": 62.4, "stage": 5},
            {"lines": ["Y HAREMOS UNA RONDA", "PARA INVITARTE A BAILAR"], "cue_sec": 69.2, "stage": 7},
            {"lines": ["VIEJA ESTÁ LA LUNA,", "VIEJA DE ESPERAR"], "cue_sec": 76.2, "stage": 2},
            {"lines": ["QUE POR FIN LOS POETAS", "DEJEN DE HACERLA LLORAR"], "cue_sec": 83.1, "stage": 1},
            {"lines": ["TENGO EL PELO BLANCO,", "SUEÑO OTRO COLOR"], "cue_sec": 90.0, "stage": 0},
            {"lines": ["TANTA MELANCOLÍA", "YA ME ABURRIÓ", "EL CORAZÓN"], "cue_sec": 96.9, "stage": 2},
            {"lines": ["LUNA, LUNA, LUNA,", "TE QUEREMOS PINTAR"], "cue_sec": 103.7, "stage": 3},
            {"lines": ["LA CARITA REDONDA", "DEL COLOR DEL CARNAVAL"], "cue_sec": 110.5, "stage": 4},
            {"lines": ["LUNA, LUNA, LUNA,", "LA TRISTEZA SE IRÁ"], "cue_sec": 117.0, "stage": 5},
            {"lines": ["Y HAREMOS UNA RONDA", "PARA INVITARTE A BAILAR"], "cue_sec": 124.0, "stage": 7},
            {"lines": ["SUENA LA QUENA", "Y EL CHARANGO..."], "cue_sec": 131.5, "stage": 11},
            {"lines": ["PAISAJES DORADOS,", "RÁFAGAS DE MAR"], "cue_sec": 163.6, "stage": 9},
            {"lines": ["DE SU ENORME MOCHILA", "VAN EMPEZANDO A ASOMAR"], "cue_sec": 170.3, "stage": 10},
            {"lines": ["BASTA DE TRISTEZAS", "Y PENAS DE AMOR"], "cue_sec": 177.4, "stage": 9},
            {"lines": ["DE NOSTALGIAS AJENAS", "YA TENGO LA COLECCIÓN"], "cue_sec": 184.2, "stage": 11},
            {"lines": ["LUNA, LUNA, LUNA,", "TE QUEREMOS PINTAR"], "cue_sec": 191.0, "stage": 3},
            {"lines": ["LA CARITA REDONDA", "DEL COLOR DEL CARNAVAL"], "cue_sec": 197.9, "stage": 4},
            {"lines": ["LUNA, LUNA, LUNA,", "LA TRISTEZA SE IRÁ"], "cue_sec": 204.8, "stage": 5},
            {"lines": ["Y HAREMOS UNA RONDA", "PARA INVITARTE A BAILAR"], "cue_sec": 211.8, "stage": 7},
            {"lines": ["LUNA, LUNA, LUNA,", "LA TRISTEZA SE IRÁ"], "cue_sec": 218.4, "stage": 9},
            {"lines": ["Y HAREMOS UNA RONDA", "¡PARA INVITARTE A BAILAR!"], "cue_sec": 225.4, "stage": 11},
        ],
    },
    {
        "id": "quiero",
        "enabled": False,  # Archivada (no se flashea ni se elimina de disco)
        "probe_from": 24.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=5bWM2gGB-Fs"),
            ("yt", "https://www.youtube.com/watch?v=voQBoXWTRWY"),
        ],
        "segments": [(25.0, 58.4)],
        "fade_out_sec": 1.2,
        "parts": [
            {"lines": ["QUIERO PARA MÍ,", "PARA JUGAR EN LA ARENA,", "CLARO QUE SÍ"], "cue_sec": 25.0, "stage": 0},
            {"lines": ["UNA VELOZ BICICLETA", "PARA GANAR LA CARRERA"], "cue_sec": 34.16, "stage": 1},
            {"lines": ["MÁS QUE ESO QUIERO PEDIR:", "NO SEA TODO PARA MÍ"], "cue_sec": 46.00, "stage": 2},
            {"lines": ["SOLO LO DISFRUTARÉ", "SI LO PUEDO COMPARTIR"], "cue_sec": 52.42, "stage": 3},
        ],
    },
]

_DEMUCS_MODEL = None
_WHISPER_MODEL = None


def norm_text(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s.lower())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def get_demucs_model():
    global _DEMUCS_MODEL
    if _DEMUCS_MODEL is None:
        import torch
        from demucs.pretrained import get_model
        print("[DEMUCS] Cargando modelo 'htdemucs' en CPU...", flush=True)
        model = get_model("htdemucs")
        model.eval()
        model.to("cpu")
        _DEMUCS_MODEL = (torch, model)
    return _DEMUCS_MODEL


def get_whisper_model():
    global _WHISPER_MODEL
    if _WHISPER_MODEL is None:
        from faster_whisper import WhisperModel
        print("[WHISPER] Cargando faster-whisper 'small' (int8 CPU)...", flush=True)
        _WHISPER_MODEL = WhisperModel("small", device="cpu", compute_type="int8")
    return _WHISPER_MODEL


def extract_probe_stems(ffmpeg: str, song_id: str, src_path: Path, probe_from: float) -> Tuple[Path, Path]:
    """Separa una ventana larga (PROBE_WINDOW_SEC) con Demucs y cachea stems vocals + mix."""
    STEM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    vocals_wav = STEM_CACHE_DIR / f"{song_id}_win_vocals.wav"
    mix_wav = STEM_CACHE_DIR / f"{song_id}_win_mix.wav"
    if vocals_wav.exists() and vocals_wav.stat().st_size > 16384 and mix_wav.exists() and mix_wav.stat().st_size > 16384:
        return vocals_wav, mix_wav

    torch, model = get_demucs_model()
    from demucs.apply import apply_model

    sr_model = model.samplerate  # 44100 Hz
    pad_pre = min(2.0, probe_from)
    win_start = probe_from - pad_pre
    win_dur = pad_pre + PROBE_WINDOW_SEC + 2.0

    tmp_in = STEM_CACHE_DIR / f"_{song_id}_win_in.wav"
    subprocess.run(
        [
            ffmpeg, "-y", "-ss", f"{win_start:.2f}", "-t", f"{win_dur:.2f}",
            "-i", str(src_path), "-ar", str(sr_model), "-ac", "2", "-sample_fmt", "s16",
            str(tmp_in),
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )

    audio_np, _ = sf.read(str(tmp_in), dtype="float32", always_2d=True)
    tmp_in.unlink(missing_ok=True)
    wav_t = torch.from_numpy(audio_np.T).unsqueeze(0)

    ref = wav_t.mean(1, keepdim=True)
    wav_norm = (wav_t - ref.mean()) / (ref.std() + 1e-8)

    with torch.no_grad():
        sources = apply_model(model, wav_norm, device="cpu", shifts=0, split=True, overlap=0.25, progress=False)
    sources = sources * (ref.std() + 1e-8) + ref.mean()

    idx_other = model.sources.index("other")
    idx_vocals = model.sources.index("vocals")
    other = sources[0, idx_other].mean(dim=0).cpu().numpy()
    vocals = sources[0, idx_vocals].mean(dim=0).cpu().numpy()

    i0 = int(pad_pre * sr_model)
    i1 = i0 + int(PROBE_WINDOW_SEC * sr_model)
    voc_cut = vocals[i0:min(len(vocals), i1)]
    mix_cut = (vocals + 0.25 * other)[i0:min(len(vocals), i1)]

    for arr, out_p in ((voc_cut, vocals_wav), (mix_cut, mix_wav)):
        pk = float(np.max(np.abs(arr))) if len(arr) else 1.0
        if pk > 0.95:
            arr = arr * (0.95 / pk)
        sf.write(str(out_p), arr, sr_model, subtype="PCM_16")

    return vocals_wav, mix_wav


def transcribe_probe(ffmpeg: str, song_id: str, vocals_wav: Path, probe_from: float) -> List[Dict[str, Any]]:
    json_cache = STEM_CACHE_DIR / f"{song_id}_whisper.json"
    if json_cache.exists():
        return json.loads(json_cache.read_text(encoding="utf-8"))

    # Resample a 16k mono para Whisper
    tmp_16k = STEM_CACHE_DIR / f"_{song_id}_16k.wav"
    subprocess.run(
        [ffmpeg, "-y", "-i", str(vocals_wav), "-ar", "16000", "-ac", "1", "-sample_fmt", "s16", str(tmp_16k)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    model = get_whisper_model()
    segments, _ = model.transcribe(
        str(tmp_16k),
        language="es",
        word_timestamps=True,
        vad_filter=False,
        condition_on_previous_text=False,
        no_speech_threshold=0.98,
        log_prob_threshold=-2.0,
        beam_size=5,
    )
    segs_out: List[Dict[str, Any]] = []
    for seg in segments:
        words = []
        if seg.words:
            for w in seg.words:
                words.append({
                    "word": w.word.strip(),
                    "start_abs": round(probe_from + float(w.start), 2),
                    "end_abs": round(probe_from + float(w.end), 2),
                })
        segs_out.append({
            "start_abs": round(probe_from + float(seg.start), 2),
            "end_abs": round(probe_from + float(seg.end), 2),
            "text": seg.text.strip(),
            "words": words,
        })
    tmp_16k.unlink(missing_ok=True)
    json_cache.write_text(json.dumps(segs_out, ensure_ascii=False, indent=2), encoding="utf-8")
    return segs_out


def download_http(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 16384:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            dest.write_bytes(resp.read())
        return dest.exists() and dest.stat().st_size > 16384
    except Exception as exc:
        print(f"    [WARN] HTTP fallo {url}: {exc}", flush=True)
        dest.unlink(missing_ok=True)
        return False


def download_yt(url: str, dest_base: Path) -> Optional[Path]:
    existing = sorted(dest_base.parent.glob(f"{dest_base.name}.*"))
    for p in existing:
        if p.stat().st_size > 16384:
            return p
    dest_base.parent.mkdir(parents=True, exist_ok=True)
    uvx = shutil.which("uvx")
    if uvx:
        cmd_prefix = [uvx, "--from", "yt-dlp[default]", "yt-dlp"]
    else:
        yt = shutil.which("yt-dlp") or r"C:\Users\admin\AppData\Local\hermes\hermes-agent\venv\Scripts\yt-dlp.exe"
        cmd_prefix = [yt]

    out_tpl = str(dest_base) + ".%(ext)s"
    cmd = cmd_prefix + [
        "--js-runtimes", "node",
        "--remote-components", "ejs:github",
        "--no-warnings",
        "--no-playlist",
        "-f", "ba/b",
        "-o", out_tpl,
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if res.returncode != 0:
        print(f"    [WARN] yt-dlp fallo {url}: {res.stderr.strip()[-220:]}", flush=True)
        return None
    found = sorted(dest_base.parent.glob(f"{dest_base.name}.*"))
    for p in found:
        if p.stat().st_size > 16384:
            return p
    return None


def fetch_source(song_id: str, kind: str, sources: List[Tuple[str, str]]) -> Optional[Path]:
    for idx, (stype, url) in enumerate(sources):
        base = CACHE_DIR / f"{song_id}_{kind}_src{idx}"
        if stype == "http":
            ext = Path(url.split("?")[0]).suffix or ".bin"
            dest = base.with_suffix(ext)
            if download_http(url, dest):
                return dest
        elif stype == "yt":
            p = download_yt(url, base)
            if p is not None:
                return p
    return None


def extract_full_stems(ffmpeg: str, song_id: str, src_path: Path, max_end_sec: float) -> Tuple[Path, Path]:
    """Separa desde 0.0 hasta max_end_sec+2.0 con Demucs y cachea stems *_full_*.wav."""
    STEM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    vocals_wav = STEM_CACHE_DIR / f"{song_id}_full_vocals.wav"
    mix_wav = STEM_CACHE_DIR / f"{song_id}_full_mix.wav"
    if vocals_wav.exists() and vocals_wav.stat().st_size > 32768 and mix_wav.exists() and mix_wav.stat().st_size > 32768:
        return vocals_wav, mix_wav

    torch, model = get_demucs_model()
    from demucs.apply import apply_model

    sr_model = model.samplerate  # 44100 Hz
    win_dur = max(10.0, max_end_sec + 2.0)

    tmp_in = STEM_CACHE_DIR / f"_{song_id}_full_in.wav"
    subprocess.run(
        [
            ffmpeg, "-y", "-ss", "0.00", "-t", f"{win_dur:.2f}",
            "-i", str(src_path), "-ar", str(sr_model), "-ac", "2", "-sample_fmt", "s16",
            str(tmp_in),
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )

    audio_np, _ = sf.read(str(tmp_in), dtype="float32", always_2d=True)
    tmp_in.unlink(missing_ok=True)
    wav_t = torch.from_numpy(audio_np.T).unsqueeze(0)

    ref = wav_t.mean(1, keepdim=True)
    wav_norm = (wav_t - ref.mean()) / (ref.std() + 1e-8)

    with torch.no_grad():
        sources = apply_model(model, wav_norm, device="cpu", shifts=0, split=True, overlap=0.25, progress=False)
    sources = sources * (ref.std() + 1e-8) + ref.mean()

    idx_other = model.sources.index("other")
    idx_vocals = model.sources.index("vocals")
    other = sources[0, idx_other].mean(dim=0).cpu().numpy()
    vocals = sources[0, idx_vocals].mean(dim=0).cpu().numpy()

    mix = vocals + DEMUCS_OTHER_GAIN * other

    for arr, out_p in ((vocals, vocals_wav), (mix, mix_wav)):
        pk = float(np.max(np.abs(arr))) if len(arr) else 1.0
        if pk > 0.95:
            arr = arr * (0.95 / pk)
        sf.write(str(out_p), arr, sr_model, subtype="PCM_16")

    return vocals_wav, mix_wav


def _load_mono_44k(ffmpeg: str, input_path: Path, t0: float, t1: float) -> Tuple[np.ndarray, int]:
    """Extrae [t0, t1] en mono float64 a 44100 Hz desde cualquier archivo multimedia."""
    sr = 44100
    dur = max(0.1, t1 - t0)
    tmp = CACHE_DIR / f"_seg_{input_path.stem}_{int(t0*100)}_{int(t1*100)}.wav"
    subprocess.run(
        [
            ffmpeg, "-y", "-ss", f"{max(0.0, t0):.3f}", "-t", f"{dur:.3f}",
            "-i", str(input_path), "-ar", str(sr), "-ac", "1", "-sample_fmt", "s16",
            str(tmp),
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    arr, got_sr = sf.read(str(tmp), dtype="float64", always_2d=False)
    tmp.unlink(missing_ok=True)
    return arr, int(got_sr)


def assemble_segments_wav(
    ffmpeg: str,
    input_path: Path,
    segments: List[Tuple[float, float]],
    crossfade_sec: float,
    out_wav: Path,
) -> float:
    """Ensambla 1 o mas segmentos con equal-power cosine crossfade y devuelve duracion en seg."""
    assert len(segments) >= 1
    out_arr, sr = _load_mono_44k(ffmpeg, input_path, segments[0][0], segments[0][1])

    for s0, s1 in segments[1:]:
        cur_arr, _ = _load_mono_44k(ffmpeg, input_path, s0, s1)
        n_fade = int(round(max(0.05, crossfade_sec) * sr))
        n_fade = min(n_fade, len(out_arr) // 2, len(cur_arr) // 2)
        if n_fade > 0:
            theta = np.linspace(0.0, np.pi * 0.5, n_fade, endpoint=False)
            w_out = np.cos(theta)
            w_in = np.sin(theta)
            overlap = out_arr[-n_fade:] * w_out + cur_arr[:n_fade] * w_in
            out_arr = np.concatenate([out_arr[:-n_fade], overlap, cur_arr[n_fade:]])
        else:
            out_arr = np.concatenate([out_arr, cur_arr])

    pk = float(np.max(np.abs(out_arr))) if len(out_arr) else 1.0
    if pk > 0.98:
        out_arr = out_arr * (0.98 / pk)
    sf.write(str(out_wav), out_arr, sr, subtype="PCM_16")
    return len(out_arr) / float(sr)


def map_source_time_to_clip(
    t_src: float,
    segments: List[Tuple[float, float]],
    crossfade_sec: float,
) -> float:
    """Mapea un timestamp absoluto de la fuente original al tiempo dentro del clip ensamblado."""
    acc = 0.0
    for idx, (s0, s1) in enumerate(segments):
        if idx > 0:
            acc = max(0.0, acc - crossfade_sec)
        if t_src < s0:
            return acc
        if s0 <= t_src <= s1:
            return acc + (t_src - s0)
        acc += (s1 - s0)
    return acc


def render_clean_clip(
    ffmpeg: str,
    input_path: Path,
    segments: List[Tuple[float, float]],
    crossfade_sec: float,
    fade_out_sec: float,
    song_id: str,
    adp_out: Path,
    preview_wav: Path,
) -> Tuple[int, float, int, int, float]:
    """Ensambla segmentos, aplica EQ anti-saturacion, normaliza RMS+tanh y luego aplica fades + silencio final."""
    tmp_assembled = CACHE_DIR / f"_assembled_{song_id}.wav"
    tmp_eq = CACHE_DIR / f"_tmp_{song_id}_eq.wav"

    assembled_dur = assemble_segments_wav(ffmpeg, input_path, segments, crossfade_sec, tmp_assembled)
    if assembled_dur > MAX_CLIP_SEC:
        raise RuntimeError(f"{song_id}: duracion ensamblada ({assembled_dur:.1f}s) excede MAX_CLIP_SEC ({MAX_CLIP_SEC:.1f}s)")

    hp_freq = 420 if song_id.startswith("golpeteo") else 360
    # SIN afade aqui: el fade-in y fade-out van DESPUES de la normalizacion RMS + tanh
    filters = [
        f"highpass=f={hp_freq}:p=2",
        f"highpass=f={hp_freq}:p=2",
        "lowpass=f=4800:p=2",
        "equalizer=f=1400:t=q:w=1.2:g=1.5",
        "alimiter=limit=0.80:attack=7:release=80:level=disabled",
    ]

    cmd = [
        ffmpeg, "-y",
        "-i", str(tmp_assembled),
        "-af", ",".join(filters),
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16",
        str(tmp_eq),
    ]
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        with wave.open(str(tmp_eq), "rb") as wf:
            raw = wf.readframes(wf.getnframes())
    finally:
        tmp_assembled.unlink(missing_ok=True)
        tmp_eq.unlink(missing_ok=True)

    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float64)
    rms_init = float(np.sqrt(np.mean(arr * arr))) if len(arr) else 1.0
    if rms_init > 4300.0 or float(np.max(np.abs(arr))) > MAX_PEAK:
        scale_down = min(TARGET_RMS / max(rms_init, 1.0), MAX_PEAK / max(float(np.max(np.abs(arr))), 1.0))
        arr = arr * scale_down
    for _ in range(2):
        rms_cur = float(np.sqrt(np.mean(arr * arr))) if len(arr) else 1.0
        if rms_cur >= 2900.0 and float(np.max(np.abs(arr))) <= MAX_PEAK:
            break
        gain = min(12.0, TARGET_RMS / max(rms_cur, 1.0))
        arr = MAX_PEAK * np.tanh((arr * gain) / MAX_PEAK)

    # Aplicar fades DESPUES de RMS + tanh para que la ganancia nunca levante la cola del fade-out
    n_fi = min(int(round(FADE_IN_SEC * SAMPLE_RATE)), len(arr) // 4)
    if n_fi > 0:
        t_fi = np.linspace(0.0, 1.0, n_fi, endpoint=False)
        arr[:n_fi] *= 0.5 * (1.0 - np.cos(np.pi * t_fi))

    n_fo = min(int(round(max(0.2, fade_out_sec) * SAMPLE_RATE)), len(arr) // 3)
    if n_fo > 0:
        t_fo = np.linspace(0.0, 1.0, n_fo, endpoint=True)
        arr[-n_fo:] *= 0.5 * (1.0 + np.cos(np.pi * t_fo))

    # Agregar 0.25 s de silencio limpio al final para que drainDma()/NS4150B no recorte el acorde final
    tail_zeros = np.zeros(int(round(TAIL_SILENCE_SEC * SAMPLE_RATE)), dtype=np.float64)
    arr = np.concatenate([arr, tail_zeros])

    arr_scaled = np.clip(np.round(arr), -32768, 32767).astype(np.int16)
    samples = arr_scaled.tolist()

    preview_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(preview_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))

    adp_out.unlink(missing_ok=True)

    dec_np = arr_scaled.astype(np.float64)
    dec_peak = int(np.max(np.abs(dec_np)))
    dec_rms = int(np.sqrt(np.mean(dec_np * dec_np)))
    spec = np.abs(np.fft.rfft(dec_np[:min(len(dec_np), SAMPLE_RATE * 10)])) ** 2
    freqs = np.fft.rfftfreq(min(len(dec_np), SAMPLE_RATE * 10), 1.0 / SAMPLE_RATE)
    low_pct = 100.0 * float(np.sum(spec[freqs < 300])) / max(float(np.sum(spec)), 1e-9)

    if dec_peak <= 10000 or dec_rms < 2200:
        raise RuntimeError(f"{song_id}: energia baja tras procesar (peak={dec_peak}, rms={dec_rms})")
    return 0, len(samples) / float(SAMPLE_RATE), dec_rms, dec_peak, low_pct


def audio_pack_has_key(key: str) -> bool:
    if not AUDIO_PACK_PATH.exists():
        return False
    raw = AUDIO_PACK_PATH.read_bytes()
    if raw[:4] != b"APK1" or len(raw) < 8:
        return False
    count, _ = struct.unpack_from("<HH", raw, 4)
    pos = 8
    for _ in range(count):
        if pos + 36 > len(raw):
            break
        k = raw[pos:pos + 28].split(b"\x00", 1)[0].decode("ascii", errors="ignore")
        if k == key:
            return True
        pos += 36
    return False


def cleanup_obsolete_songs() -> None:
    active_keep = {f"{s['id']}_v" for s in SONG_SPECS if s.get("enabled", True)}
    all_known_keep = {f"{s['id']}_v" for s in SONG_SPECS}

    if OUT_DATA_DIR.exists():
        for f in OUT_DATA_DIR.iterdir():
            if not f.is_file():
                continue
            if f.name in ("modo_canciones.adp", "modo_canciones.wav"):
                continue
            if f.suffix in (".adp", ".wav") and f.stem not in active_keep:
                f.unlink()

    if OUT_PREVIEW_DIR.exists():
        for f in OUT_PREVIEW_DIR.iterdir():
            if not f.is_file():
                continue
            if f.name in ("modo_canciones.adp", "modo_canciones.wav"):
                continue
            # Preservar previews de canciones archivadas (ej. quiero_v.wav)
            if f.suffix in (".adp", ".wav") and f.stem not in all_known_keep:
                f.unlink()


def compute_cue_pcts(
    spec: Dict[str, Any],
    segments: List[Tuple[float, float]],
    crossfade_sec: float,
    total_dur: float,
) -> List[int]:
    """Calcula cue_pct[N] mapeando cue_sec desde tiempo fuente al clip ensamblado (estrictamente creciente)."""
    parts = spec["parts"]
    n_parts = len(parts)
    if n_parts == 0:
        return []
    raw_cues: List[int] = [0]
    for idx in range(1, n_parts):
        t_src = float(parts[idx]["cue_sec"])
        t_clip = map_source_time_to_clip(t_src, segments, crossfade_sec)
        pct = int(round(100.0 * t_clip / max(total_dur, 1.0)))
        pct = max(0, min(97, pct))
        raw_cues.append(pct)

    min_step = 1 if n_parts > 22 else (2 if n_parts > 16 else 3)
    cues = [0]
    for idx in range(1, n_parts):
        pct = max(cues[-1] + min_step, raw_cues[idx])
        cues.append(pct)

    # Si el ultimo cue supero 97%, compactar suavemente hacia atras manteniendo orden estricto
    max_cue = 97
    if cues[-1] > max_cue:
        cues[-1] = max_cue
        for idx in range(n_parts - 2, 0, -1):
            if cues[idx] >= cues[idx + 1] - 1:
                cues[idx] = max(1, cues[idx + 1] - 1)
    assert cues[0] == 0 and all(cues[i] < cues[i + 1] for i in range(n_parts - 1)), f"Cues invalidos en {spec['id']}: {cues}"
    return cues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", action="store_true", help="Transcribe ventanas con Whisper y muestra timestamps")
    args = parser.parse_args()

    ffmpeg = pl.find_real_ffmpeg()
    if not ffmpeg:
        print("[ERR] No se encontro ffmpeg real.")
        return 1

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    STEM_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    cleanup_obsolete_songs()

    active_specs = [s for s in SONG_SPECS if s.get("enabled", True)]

    global _DEMUCS_MODEL
    if args.probe:
        stems_by_id: Dict[str, Tuple[Path, Path]] = {}
        for spec in active_specs:
            sid = spec["id"]
            src = fetch_source(sid, "v", spec["vocal_sources"])
            if src is None:
                print(f"[ERR] Sin fuente para {sid}", flush=True)
                return 1
            print(f"[DEMUCS] Separando {sid} (48s)...", flush=True)
            stems_by_id[sid] = extract_probe_stems(ffmpeg, sid, src, float(spec["probe_from"]))

        _DEMUCS_MODEL = None
        gc.collect()

        for spec in active_specs:
            sid = spec["id"]
            voc_wav, mix_wav = stems_by_id[sid]
            segs = transcribe_probe(ffmpeg, sid, voc_wav, float(spec["probe_from"]))
            if not segs:
                json_cache = STEM_CACHE_DIR / f"{sid}_whisper.json"
                json_cache.unlink(missing_ok=True)
                segs = transcribe_probe(ffmpeg, sid, mix_wav, float(spec["probe_from"]))
            print(f"\n=== {sid.upper()} (probe_from={spec['probe_from']}s) ===", flush=True)
            for s in segs:
                w_str = " | ".join(f"{w['word']}@{w['start_abs']:.2f}" for w in s["words"][:12])
                print(f"  [{s['start_abs']:5.2f} -> {s['end_abs']:5.2f}] {s['text']}", flush=True)
                if w_str:
                    print(f"     words: {w_str}", flush=True)
        return 0

    total_bytes = 0
    manifest: List[Dict[str, Any]] = []
    sources_by_id: Dict[str, Tuple[Path, Path, Path]] = {}
    for spec in active_specs:
        sid = spec["id"]
        src = fetch_source(sid, "v", spec["vocal_sources"])
        if src is None:
            print(f"[ERR] No se pudo descargar fuente vocal para {sid}", flush=True)
            return 1
        segments: List[Tuple[float, float]] = [(float(a), float(b)) for a, b in spec["segments"]]
        max_end = max(b for _, b in segments)
        if spec["vocal_demucs"]:
            print(f"[DEMUCS] Separando {sid} completo (0..{max_end:.1f}s)...", flush=True)
            voc_wav, mix_wav = extract_full_stems(ffmpeg, sid, src, max_end)
        else:
            voc_wav, mix_wav = src, src
        sources_by_id[sid] = (src, voc_wav, mix_wav)

    _DEMUCS_MODEL = None
    gc.collect()

    for spec in active_specs:
        sid = spec["id"]
        src, _voc_wav, mix_wav = sources_by_id[sid]
        segments = [(float(a), float(b)) for a, b in spec["segments"]]
        crossfade_sec = float(spec.get("crossfade_sec", DEFAULT_CROSSFADE_SEC))
        fade_out_sec = float(spec.get("fade_out_sec", DEFAULT_FADE_OUT_SEC))
        input_path = mix_wav if spec["vocal_demucs"] else src

        v_adp = OUT_DATA_DIR / f"{sid}_v.adp"
        v_mp3 = OUT_DATA_DIR / f"{sid}_v.mp3"
        v_prev = OUT_PREVIEW_DIR / f"{sid}_v.wav"
        _, actual_dur, v_rms, v_pk, v_low = render_clean_clip(
            ffmpeg, input_path, segments, crossfade_sec, fade_out_sec, sid, v_adp, v_prev,
        )
        subprocess.run([
            ffmpeg, "-y", "-loglevel", "error",
            "-i", str(v_prev),
            "-ac", "1", "-ar", str(SAMPLE_RATE),
            "-c:a", "libmp3lame", "-b:a", "40k",
            "-compression_level", "0",
            "-write_xing", "0", "-id3v2_version", "0",
            str(v_mp3),
        ], check=True)
        v_adp.unlink(missing_ok=True)
        v_sz = v_mp3.stat().st_size
        total_bytes += v_sz

        cues = compute_cue_pcts(spec, segments, crossfade_sec, actual_dur)
        acts_out: List[Dict[str, Any]] = []
        raw_acts = spec.get("acts", [])
        if raw_acts:
            prev_act_cue = -1
            for act_idx, act in enumerate(raw_acts):
                if act_idx == 0:
                    a_cue = 0
                else:
                    t_clip = map_source_time_to_clip(float(act["cue_sec"]), segments, crossfade_sec)
                    a_cue = int(round(100.0 * t_clip / max(actual_dur, 1.0)))
                    a_cue = max(prev_act_cue + 1, min(98, a_cue))
                prev_act_cue = a_cue
                acts_out.append({
                    "cue_pct": a_cue,
                    "full_refresh": bool(act.get("full_refresh", False)),
                    "frame_interval_ms": int(act.get("frame_interval_ms", 1500)),
                    "frames": [int(f) for f in act["frames"]],
                })
        parts_out = [
            {
                "lines": p["lines"],
                "stage": int(p["stage"]),
                "cue_pct": cues[i],
            }
            for i, p in enumerate(spec["parts"])
        ]
        manifest.append({
            "id": sid,
            "segments": [[round(a, 2), round(b, 2)] for a, b in segments],
            "crossfade_sec": round(crossfade_sec, 2) if len(segments) > 1 else 0.0,
            "fade_out_sec": round(fade_out_sec, 2),
            "duration_sec": round(actual_dur, 2),
            "mp3_bytes": v_sz,
            "rms": v_rms,
            "peak": v_pk,
            "low_pct": round(v_low, 2),
            "cue_pct": cues,
            "acts": acts_out,
            "parts": parts_out,
        })
        print(
            f"  [OK] {v_mp3.name:16s} ({actual_dur:5.1f}s, {v_sz/1024:5.1f} KB, "
            f"pasos={len(parts_out):2d}, RMS={v_rms:4d}, peak={v_pk:5d}, <300Hz={v_low:4.1f}%, cues={cues})",
            flush=True,
        )

    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Solo regenerar modo_canciones.adp suelto si no existe en data/audio_pack.bin
    if audio_pack_has_key("/songs/modo_canciones"):
        obsolete_splash = OUT_DATA_DIR / "modo_canciones.adp"
        if obsolete_splash.exists():
            obsolete_splash.unlink()
        print("\n[OK] /songs/modo_canciones ya vive en data/audio_pack.bin (sin .adp suelto)")
    else:
        splash_wav = OUT_PREVIEW_DIR / "modo_canciones.wav"
        splash_adp = OUT_DATA_DIR / "modo_canciones.adp"
        splash_samples = pna.synthesize_12k(ffmpeg, "Modo canciones.", splash_wav)
        sp_sz, sp_sc = cla.write_adp_file(splash_adp, splash_samples, SAMPLE_RATE)
        _, _, sp_dec = cla.read_adp_file(splash_adp)
        pna.save_wav_12k(splash_wav, sp_dec)
        total_bytes += sp_sz
        print(f"\n[OK] modo_canciones.adp ({sp_sz} B ADP1, {sp_sc / SAMPLE_RATE:.2f}s)")

    print(f"[OK] Manifest de letras guardado en {OUT_MANIFEST}")
    print(f"[OK] Total audios canciones ({len(active_specs)} canciones activas): {total_bytes / 1024:.1f} KB en {OUT_DATA_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
