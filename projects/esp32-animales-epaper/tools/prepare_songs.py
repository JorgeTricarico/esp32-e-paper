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
MAX_CLIP_SEC = 34.0

ROOT_DIR = TOOLS_DIR.parent
CACHE_DIR = TOOLS_DIR / ".song_cache"
STEM_CACHE_DIR = CACHE_DIR / "demucs_stems"
OUT_DATA_DIR = ROOT_DIR / "data" / "songs"
OUT_PREVIEW_DIR = TOOLS_DIR / "songs_preview"
OUT_MANIFEST = TOOLS_DIR / "song_lyrics_manifest.json"


# Especificacion por cancion validada con Whisper word_timestamps
SONG_SPECS: List[Dict[str, Any]] = [
    {
        "id": "lechuza",
        "probe_from": 14.0,
        "vocal_demucs": False,  # Ya es voz dulce cuna sin bateria
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=CoqTMFENkbo"),
            ("yt", "https://www.youtube.com/watch?v=FNUiHrFNZIM"),
        ],
        "vocal_start": 15.6,
        "vocal_dur": 32.8,
        "parts": [
            {"lines": ["LA LECHUZA, LA LECHUZA,", "HACE SHHH, HACE SHHH"], "cue_sec": 15.6},
            {"lines": ["TODOS CALLADITOS", "COMO LA LECHUZA,", "QUE HACE SHHH"], "cue_sec": 24.5},
            {"lines": ["LA LECHUZA, LA LECHUZA,", "HACE SHHH, HACE SHHH"], "cue_sec": 32.5},
            {"lines": ["TODOS CALLADITOS", "COMO LA LECHUZA,", "¡SHHH, SHHH!"], "cue_sec": 40.5},
        ],
    },
    {
        "id": "golpeteo",
        "probe_from": 14.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=9BhCwRR9ixU"),
            ("yt", "https://www.youtube.com/watch?v=rd6Yly1ad-A"),
        ],
        "vocal_start": 14.4,
        "vocal_dur": 25.4,
        "parts": [
            {"lines": ["SI GOLPEO Y GOLPETEO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 14.4},
            {"lines": ["SI APLAUDO Y APLAUDO,", "LAS DOS MANOS", "SUENAN ASÍ"], "cue_sec": 21.1},
            {"lines": ["SI ENLAZO LOS DEDOS,", "SE PARECE A UN", "PUERCOESPÍN"], "cue_sec": 27.1},
            {"lines": ["PARA AFUERA Y ADENTRO,", "CON LAS MANOS", "JUEGO ASÍ"], "cue_sec": 33.1},
        ],
    },
    {
        "id": "boton",
        "probe_from": 46.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=0CaPFVSCb_Q"),
            ("yt", "https://www.youtube.com/watch?v=tNWPf8Bh2P4"),
        ],
        "vocal_start": 48.8,
        "vocal_dur": 26.2,
        "parts": [
            {"lines": ["DEBAJO DE UN BOTÓN,", "TON, TON,", "QUE ENCONTRÓ MARTÍN"], "cue_sec": 48.8},
            {"lines": ["HABÍA UN RATÓN,", "¡AY QUÉ CHIQUITÍN,", "TIN, TIN!"], "cue_sec": 54.0},
            {"lines": ["ERA EL RATÓN, TON, TON,", "QUE ENCONTRÓ MARTÍN", "DEBAJO DE UN BOTÓN"], "cue_sec": 62.9},
            {"lines": ["¿DÓNDE ESTABA EL RATÓN?", "¡DEBAJO DE UN BOTÓN!"], "cue_sec": 68.7},
        ],
    },
    {
        "id": "cucu",
        "probe_from": 8.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=pdSGbZPq1Gg"),
            ("yt", "https://www.youtube.com/watch?v=aZ8jEz00qGc"),
        ],
        "vocal_start": 9.7,
        "vocal_dur": 33.4,
        "parts": [
            {"lines": ["CUCÚ, CANTABA LA RANA,", "CUCÚ, DEBAJO DEL AGUA"], "cue_sec": 9.7},
            {"lines": ["CUCÚ, PASÓ UN CABALLERO", "DE CAPA Y SOMBRERO"], "cue_sec": 16.06},
            {"lines": ["PASÓ UNA SEÑORA,", "PASÓ UN MARINERO", "VENDIENDO FLOREROS"], "cue_sec": 21.98},
            {"lines": ["CUCÚ, PIDIÓLE UN RAMITO", "Y NO SE LO DIERON,", "SE PUSO A LLORAR"], "cue_sec": 33.96},
        ],
    },
    {
        "id": "barquito",
        "probe_from": 12.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=cpefXJXrH3s"),
            ("yt", "https://www.youtube.com/watch?v=bfQT4uYHMBE"),
        ],
        "vocal_start": 13.7,
        "vocal_dur": 29.5,
        "parts": [
            {"lines": ["HABÍA UNA VEZ", "UN BARCO CHIQUITO"], "cue_sec": 13.7},
            {"lines": ["QUE NO PODÍA,", "NO PODÍA NAVEGAR"], "cue_sec": 21.48},
            {"lines": ["PASARON UNA, DOS, TRES,", "CUATRO, CINCO, SEIS,", "SIETE SEMANAS"], "cue_sec": 25.20},
            {"lines": ["Y EL BARQUITO", "QUE NO PODÍA NAVEGAR"], "cue_sec": 38.74},
        ],
    },
    {
        "id": "tapita",
        "probe_from": 4.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=Ic_MbWSYh54"),
            ("yt", "https://www.youtube.com/watch?v=XTpWPVXIRFE"),
        ],
        "vocal_start": 4.8,
        "vocal_dur": 33.1,
        "parts": [
            {"lines": ["LA BRUJITA TAPITA", "VIVÍA EN UN TAPÓN", "SIN PUERTA NI BALCÓN"], "cue_sec": 4.8},
            {"lines": ["VIVÍA EN UN TAPÓN", "CON UNA ESCOBITA", "Y UN ESCOBILLÓN"], "cue_sec": 13.56},
            {"lines": ["LA BRUJITA HACÍA", "MUCHAS BRUJERÍAS"], "cue_sec": 21.54},
            {"lines": ["EN UN CORCHO REDONDO", "SE LANZÓ AL MAR"], "cue_sec": 28.70},
        ],
    },
    {
        "id": "sol",
        "probe_from": 78.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=Cb6Y4N8cCtw"),
            ("yt", "https://www.youtube.com/watch?v=CuHXVYsY5Vo"),
        ],
        "vocal_start": 79.4,
        "vocal_dur": 34.0,
        "parts": [
            {"lines": ["SOL, SOLECITO,", "CALIÉNTAME UN POQUITO", "POR TODA LA SEMANA"], "cue_sec": 79.4},
            {"lines": ["LUNA LUNERA,", "CASCABELERA,", "CINCO POLLITOS"], "cue_sec": 87.94},
            {"lines": ["CARACOL, CARACOL,", "A LA UNA SALE EL SOL,", "PINOCHO TOCA TAMBOR"], "cue_sec": 96.92},
            {"lines": ["SOL, SOLECITO,", "CALIÉNTAME UN POQUITO", "POR TODA LA SEMANA"], "cue_sec": 105.78},
        ],
    },
    {
        "id": "quiero",
        "probe_from": 24.0,
        "vocal_demucs": True,
        "vocal_sources": [
            ("yt", "https://www.youtube.com/watch?v=5bWM2gGB-Fs"),
            ("yt", "https://www.youtube.com/watch?v=voQBoXWTRWY"),
        ],
        "vocal_start": 25.0,
        "vocal_dur": 33.4,
        "parts": [
            {"lines": ["QUIERO PARA MÍ,", "PARA JUGAR EN LA ARENA,", "CLARO QUE SÍ"], "cue_sec": 25.0},
            {"lines": ["UNA VELOZ BICICLETA", "PARA GANAR LA CARRERA"], "cue_sec": 34.16},
            {"lines": ["MÁS QUE ESO QUIERO PEDIR:", "NO SEA TODO PARA MÍ"], "cue_sec": 46.00},
            {"lines": ["SOLO LO DISFRUTARÉ", "SI LO PUEDO COMPARTIR"], "cue_sec": 52.42},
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


def render_clean_clip(
    ffmpeg: str,
    input_path: Path,
    clip_ss: float,
    dur_sec: float,
    adp_out: Path,
    preview_wav: Path,
) -> Tuple[int, float, int, int, float]:
    """Aplica EQ anti-saturacion micro-parlante 1W y codifica .adp + preview .wav."""
    dur_sec = min(dur_sec, MAX_CLIP_SEC)
    tmp_wav = CACHE_DIR / f"_tmp_{adp_out.stem}.wav"
    fade_out_st = max(0.5, dur_sec - 0.50)

    hp_freq = 420 if adp_out.stem.startswith("golpeteo") else 360
    filters = [
        f"highpass=f={hp_freq}:p=2",
        f"highpass=f={hp_freq}:p=2",
        "lowpass=f=4800:p=2",
        "equalizer=f=1400:t=q:w=1.2:g=1.5",
        "alimiter=limit=0.80:attack=7:release=80:level=disabled",
        "afade=t=in:st=0:d=0.30",
        f"afade=t=out:st={fade_out_st:.2f}:d=0.50",
    ]

    cmd = [
        ffmpeg, "-y", "-ss", f"{max(0.0, clip_ss):.2f}", "-t", f"{dur_sec:.2f}",
        "-i", str(input_path),
        "-af", ",".join(filters),
        "-ar", str(SAMPLE_RATE), "-ac", "1", "-sample_fmt", "s16",
        str(tmp_wav),
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    with wave.open(str(tmp_wav), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    tmp_wav.unlink(missing_ok=True)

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
    arr_scaled = np.clip(np.round(arr), -32768, 32767).astype(np.int16)
    samples = arr_scaled.tolist()

    adp_size, sample_count = cla.write_adp_file(adp_out, samples, SAMPLE_RATE)
    _, _, decoded = cla.read_adp_file(adp_out)

    preview_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(preview_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(struct.pack(f"<{len(decoded)}h", *decoded))

    dec_np = np.array(decoded, dtype=np.float64)
    dec_peak = int(np.max(np.abs(dec_np)))
    dec_rms = int(np.sqrt(np.mean(dec_np * dec_np)))
    spec = np.abs(np.fft.rfft(dec_np[:min(len(dec_np), SAMPLE_RATE * 10)])) ** 2
    freqs = np.fft.rfftfreq(min(len(dec_np), SAMPLE_RATE * 10), 1.0 / SAMPLE_RATE)
    low_pct = 100.0 * float(np.sum(spec[freqs < 300])) / max(float(np.sum(spec)), 1e-9)

    if dec_peak <= 10000 or dec_rms < 2200:
        raise RuntimeError(f"{adp_out.name}: energia baja tras codificar (peak={dec_peak}, rms={dec_rms})")
    return adp_size, sample_count / float(SAMPLE_RATE), dec_rms, dec_peak, low_pct


def cleanup_obsolete_songs() -> None:
    valid_keep = {f"{s['id']}_v" for s in SONG_SPECS}
    for folder in (OUT_DATA_DIR, OUT_PREVIEW_DIR):
        if not folder.exists():
            continue
        for f in folder.iterdir():
            if not f.is_file():
                continue
            if f.name in ("modo_canciones.adp", "modo_canciones.wav"):
                continue
            # Elimina viejos *_i.adp / *_i.wav y canciones viejas, preservando .bin de escenas/letras
            if f.suffix in (".adp", ".wav") and f.stem not in valid_keep:
                f.unlink()


def compute_cue_pcts(spec: Dict[str, Any], segs: List[Dict[str, Any]]) -> List[int]:
    """Calcula cue_pct[4] buscando las palabras ancla de cada parte dentro [vocal_start .. vocal_start+vocal_dur]."""
    v_start = float(spec["vocal_start"])
    v_dur = float(spec["vocal_dur"])
    words = [w for seg in segs for w in seg.get("words", [])]
    cues = [0]
    min_search_t = v_start + 1.0
    for idx in range(1, 4):
        part = spec["parts"][idx]
        if "cue_sec" in part:
            rel_t = max(0.0, float(part["cue_sec"]) - v_start)
            pct = int(round(100.0 * rel_t / max(v_dur, 1.0)))
        else:
            anchor = norm_text(part.get("anchor", ""))
            found_t = None
            for w in words:
                wt = float(w["start_abs"])
                if wt >= min_search_t and wt <= v_start + v_dur - 1.5:
                    if anchor and anchor in norm_text(w["word"]):
                        found_t = wt
                        break
            if found_t is not None:
                min_search_t = found_t + 1.5
                pct = int(round(100.0 * (found_t - v_start) / max(v_dur, 1.0)))
            else:
                pct = idx * 25
        pct = max(cues[-1] + 5, min(92, pct))
        cues.append(pct)
    return cues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", action="store_true", help="Transcribe las 8 ventanas con Whisper y muestra timestamps")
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

    global _DEMUCS_MODEL
    if args.probe:
        stems_by_id: Dict[str, Tuple[Path, Path]] = {}
        for spec in SONG_SPECS:
            sid = spec["id"]
            src = fetch_source(sid, "v", spec["vocal_sources"])
            if src is None:
                print(f"[ERR] Sin fuente para {sid}", flush=True)
                return 1
            print(f"[DEMUCS] Separando {sid} (48s)...", flush=True)
            stems_by_id[sid] = extract_probe_stems(ffmpeg, sid, src, float(spec["probe_from"]))

        _DEMUCS_MODEL = None
        gc.collect()

        for spec in SONG_SPECS:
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
    for spec in SONG_SPECS:
        sid = spec["id"]
        src = fetch_source(sid, "v", spec["vocal_sources"])
        if src is None:
            print(f"[ERR] No se pudo descargar fuente vocal para {sid}", flush=True)
            return 1
        if spec["vocal_demucs"]:
            print(f"[DEMUCS] Separando {sid} (48s)...", flush=True)
            voc_wav, mix_wav = extract_probe_stems(ffmpeg, sid, src, float(spec["probe_from"]))
        else:
            voc_wav, mix_wav = src, src
        sources_by_id[sid] = (src, voc_wav, mix_wav)

    _DEMUCS_MODEL = None
    gc.collect()

    for spec in SONG_SPECS:
        sid = spec["id"]
        src, voc_wav, mix_wav = sources_by_id[sid]
        has_all_cues = all("cue_sec" in p for p in spec["parts"])
        segs = [] if has_all_cues else transcribe_probe(ffmpeg, sid, voc_wav, float(spec["probe_from"]))

        v_start = float(spec["vocal_start"])
        v_dur = min(MAX_CLIP_SEC, float(spec["vocal_dur"]))
        if spec["vocal_demucs"]:
            input_path = mix_wav
            clip_ss = max(0.0, v_start - float(spec["probe_from"]))
        else:
            input_path = src
            clip_ss = v_start

        v_adp = OUT_DATA_DIR / f"{sid}_v.adp"
        v_prev = OUT_PREVIEW_DIR / f"{sid}_v.wav"
        v_sz, actual_dur, v_rms, v_pk, v_low = render_clean_clip(
            ffmpeg, input_path, clip_ss, v_dur, v_adp, v_prev,
        )
        total_bytes += v_sz

        cues = compute_cue_pcts(spec, segs)
        parts_out = [
            {"lines": p["lines"], "cue_pct": cues[i]}
            for i, p in enumerate(spec["parts"])
        ]
        manifest.append({
            "id": sid,
            "vocal_start_abs": v_start,
            "duration_sec": round(actual_dur, 2),
            "adp_bytes": v_sz,
            "rms": v_rms,
            "peak": v_pk,
            "low_pct": round(v_low, 2),
            "cue_pct": cues,
            "parts": parts_out,
        })
        print(
            f"  [OK] {v_adp.name:16s} ({actual_dur:.1f}s, {v_sz/1024:5.1f} KB, "
            f"RMS={v_rms:4d}, peak={v_pk:5d}, <300Hz={v_low:4.1f}%, cues={cues})",
            flush=True,
        )

    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Splash "Modo canciones."
    splash_wav = OUT_PREVIEW_DIR / "modo_canciones.wav"
    splash_adp = OUT_DATA_DIR / "modo_canciones.adp"
    splash_samples = pna.synthesize_12k(ffmpeg, "Modo canciones.", splash_wav)
    sp_sz, sp_sc = cla.write_adp_file(splash_adp, splash_samples, SAMPLE_RATE)
    _, _, sp_dec = cla.read_adp_file(splash_adp)
    pna.save_wav_12k(splash_wav, sp_dec)
    total_bytes += sp_sz

    print(f"\n[OK] modo_canciones.adp ({sp_sz} B ADP1, {sp_sc / SAMPLE_RATE:.2f}s)")
    print(f"[OK] Manifest de letras guardado en {OUT_MANIFEST}")
    print(f"[OK] Total audios canciones (8 canciones vocales): {total_bytes / 1024:.1f} KB en {OUT_DATA_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
