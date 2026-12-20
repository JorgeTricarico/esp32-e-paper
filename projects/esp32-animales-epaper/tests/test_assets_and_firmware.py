import hashlib
import re
import struct
import sys
import wave
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "tools"))

import generate_graphics as gg  # noqa: E402
import generate_abc_graphics as gag  # noqa: E402
import prepare_audio as pa  # noqa: E402
import prepare_abc_sfx as pas  # noqa: E402
import prepare_abc_phrases as pap  # noqa: E402
import generate_num_graphics as gng  # noqa: E402
import generate_song_graphics as gsg  # noqa: E402
import compress_littlefs_adpcm as cla  # noqa: E402


EXPECTED_ANIMALS = [
    "perro", "gorrion", "gato", "benteveo", "vaca", "hornero", "pato", "tero",
    "leon", "colibri", "oveja", "lechuza", "sapo", "jirafa", "elefante",
    "tortuga", "mono", "zorro", "caballo", "tigre", "grillo", "cerdo", "esqueleto", "monstruo",
]

EXPECTED_ABC = [
    "avion", "barco", "casa", "dado", "elefante", "foca", "gato", "helado", "isla",
    "jirafa", "koala", "leon", "mono", "nube", "nandu", "oveja", "pato", "queso",
    "reloj", "sol", "taza", "uva", "vaca", "waffle", "xilofono", "yoyo", "zorro",
]

EXPECTED_ABC_NEW_NAMES = [
    "avion", "barco", "casa", "dado", "foca", "helado", "isla", "koala",
    "nube", "nandu", "queso", "reloj", "sol", "taza", "uva", "waffle", "xilofono", "yoyo",
]

EXPECTED_SONGS = [
    "lechuza", "golpeteo", "boton", "cucu",
    "barquito", "tapita", "sol", "quiero",
]


def load_pcm_samples_any(path_no_ext: Path):
    """Carga muestras PCM 16-bit desde <path>.adp (ADP1) o <path>.wav."""
    adp_path = path_no_ext.with_suffix(".adp")
    wav_path = path_no_ext.with_suffix(".wav")
    if adp_path.exists():
        sr, sc, samples = cla.read_adp_file(adp_path)
        return sr, sc, samples, adp_path.stat().st_size, adp_path
    assert wav_path.exists(), f"Falta audio (.adp o .wav): {path_no_ext}"
    with wave.open(str(wav_path), "rb") as wf:
        assert wf.getnchannels() == 1, f"{wav_path.name} debe ser Mono"
        assert wf.getsampwidth() == 2, f"{wav_path.name} debe ser 16-bit"
        sr = wf.getframerate()
        n = wf.getnframes()
        raw = wf.readframes(n)
    samples = list(struct.unpack(f"<{n}h", raw))
    return sr, n, samples, wav_path.stat().st_size, wav_path


def test_required_project_files_exist():
    required = [
        "platformio.ini",
        "partitions_animales_8MB.csv",
        "PINOUT_CHECK.md",
        "README.md",
        "include/board_pins.h",
        "include/epd_driver.h",
        "include/audio_es8311.h",
        "include/app_state.h",
        "include/input_manager.h",
        "src/main.cpp",
        "src/epd_driver.cpp",
        "src/audio_es8311.cpp",
        "src/app_state.cpp",
        "src/input_manager.cpp",
        "src/assets/animals_gfx.h",
        "src/assets/abc_gfx.h",
        "src/assets/abc_sfx.h",
        "src/assets/abc_phrases.h",
        "src/assets/num_gfx.h",
        "src/assets/songs_gfx.h",
        "tools/generate_graphics.py",
        "tools/generate_abc_graphics.py",
        "tools/generate_num_graphics.py",
        "tools/generate_song_graphics.py",
        "tools/compress_littlefs_adpcm.py",
        "tools/prepare_audio.py",
        "tools/prepare_letters.py",
        "tools/prepare_abc_sfx.py",
        "tools/prepare_abc_phrases.py",
        "tools/prepare_num_audio.py",
        "tools/prepare_songs.py",
        "tools/preview_sheet.png",
        "tools/preview_abc_sheet.png",
        "tools/preview_num_sheet.png",
        "tools/preview_songs_sheet.png",
    ]
    for rel in required:
        assert (ROOT_DIR / rel).exists(), f"Falta archivo requerido: {rel}"


def test_zone_alignment_multiples_of_8():
    assert gg.ZONE2_X % 8 == 0
    assert gg.ZONE2_W % 8 == 0
    assert gg.ZONE3_W % 8 == 0
    assert gg.EPD_W % 8 == 0


def test_animals_gfx_header_structure_and_exact_mapping():
    header = (ROOT_DIR / "src" / "assets" / "animals_gfx.h").read_text(encoding="utf-8")
    assert "ANIMAL_COUNT = 24;" in header
    assert "gfx_sleep_screen[5000] PROGMEM" in header

    # Verificar que el arreglo ANIMALS[] respeta exactamente el orden y mapeo 1:1
    table_match = re.search(r"static const AnimalAsset ANIMALS\[ANIMAL_COUNT\] = \{(.*?)\};", header, re.S)
    assert table_match is not None, "No se encontro la tabla ANIMALS[]"
    rows = re.findall(
        r'\{\s*"(\w+)",\s*(gfx_\w+_a),\s*(gfx_\w+_b),\s*(gfx_\w+_name),\s*"(/sounds/\w+\.wav)"',
        table_match.group(1),
    )
    assert len(rows) == len(EXPECTED_ANIMALS)

    for idx, aid in enumerate(EXPECTED_ANIMALS):
        assert rows[idx] == (
            aid,
            f"gfx_{aid}_a",
            f"gfx_{aid}_b",
            f"gfx_{aid}_name",
            f"/sounds/{aid}.wav",
        ), f"Mapeo incorrecto en indice {idx}: {rows[idx]}"
        assert f"gfx_{aid}_a[2688] PROGMEM" in header
        assert f"gfx_{aid}_b[2688] PROGMEM" in header
        assert f"gfx_{aid}_name[1100] PROGMEM" in header


def test_animal_names_and_sprites_are_distinct_and_non_empty():
    header = (ROOT_DIR / "src" / "assets" / "animals_gfx.h").read_text(encoding="utf-8")
    name_hashes = set()
    sprite_a_hashes = set()
    sprite_b_hashes = set()

    for aid in EXPECTED_ANIMALS:
        for suffix, target_set in [("_name", name_hashes), ("_a", sprite_a_hashes), ("_b", sprite_b_hashes)]:
            m = re.search(rf"const uint8_t gfx_{aid}{suffix}\[\d+\] PROGMEM = \{{(.*?)\}};", header, re.S)
            assert m is not None, f"No se encontro array gfx_{aid}{suffix}"
            hex_bytes = [int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]{2}", m.group(1))]
            raw = bytes(hex_bytes)
            # No puede ser todo blanco (0xFF) ni todo negro (0x00)
            assert any(b != 0xFF for b in raw), f"gfx_{aid}{suffix} esta completamente blanco"
            assert any(b != 0x00 for b in raw), f"gfx_{aid}{suffix} esta completamente negro"
            target_set.add(hashlib.md5(raw).hexdigest())

    assert len(name_hashes) == len(EXPECTED_ANIMALS), "Hay bitmaps de nombres duplicados"
    assert len(sprite_a_hashes) == len(EXPECTED_ANIMALS), "Hay sprites Frame A duplicados"
    assert len(sprite_b_hashes) == len(EXPECTED_ANIMALS), "Hay sprites Frame B duplicados"


def test_pack_1bit_and_threshold_pure_binary():
    from PIL import Image

    img = Image.new("L", (16, 2), 255)
    img.putpixel((0, 0), 0)
    img.putpixel((8, 1), 100)
    binary = gg.threshold_1bit(img)
    assert set(binary.get_flattened_data()).issubset({0, 255})
    packed = gg.pack_1bit(binary)
    assert len(packed) == 4
    assert packed[0] == 0x7F
    assert packed[1] == 0xFF
    assert packed[2] == 0xFF
    assert packed[3] == 0x7F


def test_generated_wavs_format_distinctness_and_energy():
    total_bytes = 0
    wav_hashes = set()
    for aid in EXPECTED_ANIMALS:
        sr, nframes, samples, sz, fpath = load_pcm_samples_any(ROOT_DIR / "data" / "sounds" / aid)
        total_bytes += sz
        assert sr == 16000, f"{fpath.name} debe ser 16 kHz"
        dur = nframes / float(sr)
        assert 0.2 <= dur <= 2.5, f"{fpath.name} duracion fuera de rango: {dur}s"
        wav_hashes.add(hashlib.md5(struct.pack(f"<{nframes}h", *samples)).hexdigest())
        peak = max(abs(s) for s in samples)
        rms = (sum(x * x for x in samples) / float(nframes)) ** 0.5
        assert peak > 10000, f"{fpath.name} tiene pico muy bajo (peak={peak})"
        assert rms >= 2400, f"{fpath.name} tiene volumen RMS muy bajo (rms={rms:.1f})"

    assert len(wav_hashes) == len(EXPECTED_ANIMALS), "Hay archivos de sonido duplicados entre animales"
    assert total_bytes < 2 * 1024 * 1024


def test_letter_wavs_exist_and_valid_format():
    for ch in "abcdefghijklmnopqrstuvwxyz":
        sr, n, s, _, fpath = load_pcm_samples_any(ROOT_DIR / "data" / "letters" / ch)
        assert sr == 16000
        assert n >= 4000, f"{fpath.name} demasiado corto ({n} frames)"
        rms = (sum(x * x for x in s) / float(n)) ** 0.5
        assert rms >= 3200, f"Letra {fpath.name} muy baja (rms={rms:.1f})"

    for aid in EXPECTED_ANIMALS:
        sr, n, s, _, fpath = load_pcm_samples_any(ROOT_DIR / "data" / "names" / aid)
        assert sr == 16000
        assert n >= 4800, f"name {fpath.name} demasiado corto"
        rms = (sum(x * x for x in s) / float(n)) ** 0.5
        assert rms >= 3200, f"Nombre {fpath.name} muy bajo (rms={rms:.1f})"


def test_partitions_littlefs_at_least_2mb():
    csv_text = (ROOT_DIR / "partitions_animales_8MB.csv").read_text(encoding="utf-8")
    m = re.search(r"spiffs,\s*data,\s*spiffs,\s*0x[0-9a-fA-F]+,\s*(0x[0-9a-fA-F]+)", csv_text)
    assert m is not None, "No se encontro particion spiffs/littlefs en default_8MB.csv"
    size_bytes = int(m.group(1), 16)
    assert size_bytes >= 2 * 1024 * 1024


def test_abc_zone_alignment_and_header_mapping():
    assert gag.ABC_ZONE2A_X % 8 == 0
    assert gag.ABC_ZONE2A_W % 8 == 0
    assert gag.ABC_ZONE2B_X % 8 == 0
    assert gag.ABC_ZONE2B_W % 8 == 0

    header = (ROOT_DIR / "src" / "assets" / "abc_gfx.h").read_text(encoding="utf-8")
    assert "ABC_COUNT = 27;" in header
    assert "gfx_splash_abc[5000] PROGMEM" in header
    assert "gfx_splash_animales[5000] PROGMEM" in header

    table_match = re.search(r"static const AbcAsset ABC_ITEMS\[ABC_COUNT\] = \{(.*?)\};", header, re.S)
    assert table_match is not None, "No se encontro ABC_ITEMS[]"
    rows = re.findall(
        r'\{\s*"(\w+)",\s*(gfx_abc_\w+_badge),\s*(gfx_abc_\w+_a),\s*(gfx_abc_\w+_b),\s*(gfx_abc_\w+_name),\s*"(/letters/\w+\.wav)",\s*"(/names/\w+\.wav)"',
        table_match.group(1),
    )
    assert len(rows) == 27

    badge_hashes = set()
    sprite_a_hashes = set()
    sprite_b_hashes = set()
    name_hashes = set()

    EXPECTED_LETTERS_27 = [
        "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "ny",
        "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
    ]
    for idx, aid in enumerate(EXPECTED_ABC):
        expected_letter = EXPECTED_LETTERS_27[idx]
        assert rows[idx] == (
            aid,
            f"gfx_abc_{aid}_badge",
            f"gfx_abc_{aid}_a",
            f"gfx_abc_{aid}_b",
            f"gfx_abc_{aid}_name",
            f"/letters/{expected_letter}.wav",
            f"/names/{aid}.wav",
        ), f"Mapeo ABC incorrecto en indice {idx}: {rows[idx]}"

        for suffix, expected_len, target_set in [
            ("_badge", 896, badge_hashes),
            ("_a", 2048, sprite_a_hashes),
            ("_b", 2048, sprite_b_hashes),
            ("_name", 1100, name_hashes),
        ]:
            m = re.search(rf"const uint8_t gfx_abc_{aid}{suffix}\[(\d+)\] PROGMEM = \{{(.*?)\}};", header, re.S)
            assert m is not None, f"Falta gfx_abc_{aid}{suffix}"
            assert int(m.group(1)) == expected_len
            raw = bytes(int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]{2}", m.group(2)))
            assert len(raw) == expected_len
            assert any(b != 0xFF for b in raw), f"gfx_abc_{aid}{suffix} todo blanco"
            assert any(b != 0x00 for b in raw), f"gfx_abc_{aid}{suffix} todo negro"
            target_set.add(hashlib.md5(raw).hexdigest())

    assert len(badge_hashes) == 27
    assert len(sprite_a_hashes) == 27
    assert len(sprite_b_hashes) == 27
    assert len(name_hashes) == 27


def test_abc_wavs_and_littlefs_budget():
    # Verificar ny + abc/de + abc/modo_* + 18 nuevas palabras (.adp o .wav)
    sr, n, s, _, _ = load_pcm_samples_any(ROOT_DIR / "data" / "letters" / "ny")
    assert sr == 16000 and n >= 4000
    assert (sum(x * x for x in s) / float(n)) ** 0.5 >= 3200

    for rel, min_dur, max_dur in [
        ("data/abc/de", 0.10, 0.28),
        ("data/abc/modo_abc", 0.60, 2.60),
        ("data/abc/modo_animales", 0.60, 2.60),
    ]:
        sr, n, s, _, _ = load_pcm_samples_any(ROOT_DIR / rel)
        assert sr == 16000
        dur = n / 16000.0
        assert min_dur <= dur <= max_dur, f"{rel} duracion fuera de rango: {dur:.3f}s"
        assert (sum(x * x for x in s) / float(n)) ** 0.5 >= 3000

    for aid in EXPECTED_ABC_NEW_NAMES:
        sr, n, s, _, _ = load_pcm_samples_any(ROOT_DIR / "data" / "names" / aid)
        assert sr == 16000
        dur = n / 16000.0
        assert 0.25 <= dur <= 1.80, f"{aid} duracion fuera de rango: {dur:.3f}s"
        assert (sum(x * x for x in s) / float(n)) ** 0.5 >= 3000

    # Presupuesto duro de LittleFS con redondeo a bloques de 4 KB
    block_bytes = 0
    for f in (ROOT_DIR / "data").rglob("*"):
        if f.is_file():
            sz = f.stat().st_size
            block_bytes += ((sz + 4095) // 4096) * 4096
    assert block_bytes < 3850 * 1024, f"data/ excede presupuesto seguro LittleFS: {block_bytes / 1024:.1f} KB"


def test_abc_sfx_header_and_adpcm_integrity():
    header = (ROOT_DIR / "src" / "assets" / "abc_sfx.h").read_text(encoding="utf-8")
    assert "ABC_SFX_COUNT = 27;" in header

    table_match = re.search(r"static const AbcSfxAsset ABC_SFX\[ABC_SFX_COUNT\] = \{(.*?)\};", header, re.S)
    assert table_match is not None, "No se encontro ABC_SFX[]"

    rows = re.findall(
        r'\{\s*(nullptr|"/sounds/\w+\.wav"),\s*(nullptr|sfx_abc_\w+),\s*(\d+),\s*(\d+)\s*\}',
        table_match.group(1),
    )
    assert len(rows) == 27

    reused_count = 0
    adpcm_hashes = set()
    total_adpcm_bytes = 0

    for idx, aid in enumerate(EXPECTED_ABC):
        wav_path, arr_name, byte_len_s, sample_count_s = rows[idx]
        byte_len = int(byte_len_s)
        sample_count = int(sample_count_s)

        if wav_path != "nullptr":
            reused_count += 1
            assert wav_path == f'"/sounds/{aid}.wav"'
            assert arr_name == "nullptr"
            assert (ROOT_DIR / "data" / "sounds" / f"{aid}.wav").exists() or (
                ROOT_DIR / "data" / "sounds" / f"{aid}.adp"
            ).exists()
        else:
            assert arr_name == f"sfx_abc_{aid}"
            assert byte_len > 2000
            assert sample_count >= 9600
            m = re.search(rf"const uint8_t {arr_name}\[(\d+)\] PROGMEM = \{{(.*?)\}};", header, re.S)
            assert m is not None, f"Falta array {arr_name}"
            assert int(m.group(1)) == byte_len
            raw = bytes(int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]{2}", m.group(2)))
            assert len(raw) == byte_len
            total_adpcm_bytes += byte_len
            adpcm_hashes.add(hashlib.md5(raw).hexdigest())

            decoded = pas.decode_ima_adpcm(raw, sample_count)
            dur = len(decoded) / 16000.0
            assert 0.6 <= dur <= 1.4, f"{aid} ADPCM duracion fuera de rango: {dur:.2f}s"
            peak = max(abs(s) for s in decoded)
            rms = (sum(x * x for x in decoded) / float(len(decoded))) ** 0.5
            assert peak > 10000, f"{aid} ADPCM pico muy bajo: {peak}"
            assert rms >= 2400, f"{aid} ADPCM RMS muy bajo: {rms:.1f}"

    assert reused_count == 9
    assert len(adpcm_hashes) == 18
    assert total_adpcm_bytes < 240 * 1024


def test_abc_sprites_frame_a_b_proportionality():
    from PIL import Image, ImageOps

    reused_ids = {"elefante", "gato", "jirafa", "leon", "mono", "oveja", "pato", "vaca", "zorro"}
    for aid in EXPECTED_ABC:
        pa_path = ROOT_DIR / "assets" / "abc_sprites" / f"{aid}_a.png"
        pb_path = ROOT_DIR / "assets" / "abc_sprites" / f"{aid}_b.png"
        assert pa_path.exists() and pb_path.exists(), f"Falta par ABC en assets/abc_sprites/: {aid}"
        ia = Image.open(pa_path).convert("L")
        ib = Image.open(pb_path).convert("L")
        assert ia.size == (128, 128) and ib.size == (128, 128)
        assert set(ia.get_flattened_data()).issubset({0, 255})
        assert set(ib.get_flattened_data()).issubset({0, 255})

        ba = ImageOps.invert(ia).getbbox()
        bb = ImageOps.invert(ib).getbbox()
        assert ba is not None and bb is not None
        wa, ha = ba[2] - ba[0], ba[3] - ba[1]
        wb, hb = bb[2] - bb[0], bb[3] - bb[1]
        assert 0.78 <= (wb / float(wa)) <= 2.05, f"{aid} ancho A->B desproporcionado: {wa}->{wb}"
        assert 0.78 <= (hb / float(ha)) <= 1.75, f"{aid} alto A->B desproporcionado: {ha}->{hb}"
        if aid in reused_ids:
            assert (hb / float(ha)) >= 0.92, f"Animal reutilizado {aid} encogio en alto: {ha}->{hb}"
            assert (wb / float(wa)) >= 0.92, f"Animal reutilizado {aid} encogio en ancho: {wa}->{wb}"


def test_abc_phrases_header_and_adpcm_integrity():
    header = (ROOT_DIR / "src" / "assets" / "abc_phrases.h").read_text(encoding="utf-8")
    assert "ABC_PHRASE_COUNT = 27;" in header
    m_sr = re.search(r"#define\s+ABC_PHRASE_SAMPLE_RATE\s+(\d+)", header)
    assert m_sr is not None
    sr = int(m_sr.group(1))

    table_match = re.search(r"static const AbcPhraseAsset ABC_PHRASES\[ABC_PHRASE_COUNT\] = \{(.*?)\};", header, re.S)
    assert table_match is not None
    rows = re.findall(r"\{\s*(phrase_abc_\w+),\s*(\d+),\s*(\d+)\s*\}", table_match.group(1))
    assert len(rows) == 27

    hashes = set()
    total_bytes = 0
    for idx, aid in enumerate(EXPECTED_ABC):
        arr_name, byte_len_s, sample_count_s = rows[idx]
        byte_len = int(byte_len_s)
        sample_count = int(sample_count_s)
        assert arr_name == f"phrase_abc_{aid}"
        m = re.search(rf"const uint8_t {arr_name}\[(\d+)\] PROGMEM = \{{(.*?)\}};", header, re.S)
        assert m is not None and int(m.group(1)) == byte_len
        raw = bytes(int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]{2}", m.group(2)))
        assert len(raw) == byte_len
        total_bytes += byte_len
        hashes.add(hashlib.md5(raw).hexdigest())

        decoded = pap.sfx.decode_ima_adpcm(raw, sample_count)
        dur = len(decoded) / float(sr)
        assert 0.6 <= dur <= 2.4, f"{aid} frase duracion fuera de rango: {dur:.2f}s"
        peak = max(abs(s) for s in decoded)
        rms = (sum(x * x for x in decoded) / float(len(decoded))) ** 0.5
        assert peak > 10000
        assert rms >= 2400

    assert len(hashes) == 27
    assert total_bytes < 250 * 1024


def test_num_gfx_and_audio_integrity():
    assert gng.NUM_DIGIT_W % 8 == 0
    assert gng.NUM_DIGIT_SM_W % 8 == 0
    assert gng.NUM_APPLE_BIG_W % 8 == 0
    assert gng.NUM_APPLE_SM_W % 8 == 0
    assert gng.NUM_CRATE_W % 8 == 0
    assert gng.NUM_PILL_GLYPH_W % 8 == 0
    assert gng.NUM_NAME_W % 8 == 0

    gfx_header = (ROOT_DIR / "src" / "assets" / "num_gfx.h").read_text(encoding="utf-8")
    assert "#define NUM_COUNT          30" in gfx_header
    assert "gfx_splash_numeros[5000] PROGMEM" in gfx_header
    assert "gfx_num_crate_idle[" in gfx_header
    assert "gfx_num_crate_act[" in gfx_header
    for d in range(10):
        assert f"gfx_num_digit_{d}[" in gfx_header
        assert f"gfx_num_digit_sm_{d}[" in gfx_header
    for n in range(1, 31):
        assert f"gfx_num_name_{n}[" in gfx_header

    # Verificar los 30 audios de numeros + splash en LittleFS (data/nums/*.adp a 16 kHz)
    hashes = set()
    total_bytes = 0
    for idx in range(1, 31):
        sr, sc, decoded, sz, _ = load_pcm_samples_any(ROOT_DIR / "data" / "nums" / str(idx))
        assert sr == 16000
        total_bytes += sz
        hashes.add(hashlib.md5(struct.pack(f"<{len(decoded)}h", *decoded)).hexdigest())
        dur = sc / float(sr)
        assert 0.35 <= dur <= 1.7, f"num {idx}.adp duracion fuera de rango: {dur:.2f}s"
        peak = max(abs(s) for s in decoded)
        rms = (sum(x * x for x in decoded) / float(len(decoded))) ** 0.5
        assert peak > 10000
        assert rms >= 2400

    assert len(hashes) == 30
    sr_sp, sc_sp, dec_sp, sz_sp, _ = load_pcm_samples_any(ROOT_DIR / "data" / "nums" / "modo_numeros")
    assert sr_sp == 16000 and sc_sp >= 8000 and max(abs(s) for s in dec_sp) > 10000
    assert (total_bytes + sz_sp) < 250 * 1024


def test_songs_assets_and_littlefs_budget():
    import re
    import numpy as np

    assert gsg.SONG_STAGE_W % 8 == 0
    assert gsg.SONG_LYRIC_W % 8 == 0

    gfx_header = (ROOT_DIR / "src" / "assets" / "songs_gfx.h").read_text(encoding="utf-8")
    assert "#define SONG_COUNT       8" in gfx_header
    assert "#define SONG_STAGE_BYTES 3200" in gfx_header
    assert "#define SONG_LYRIC_BYTES 1300" in gfx_header
    assert "gfx_splash_canciones[5000] PROGMEM" in gfx_header
    assert not list((ROOT_DIR / "data" / "songs").glob("*_i.adp")), "No debe quedar audio solo instrumental (*_i.adp)"

    bin_hashes = set()
    for sid in EXPECTED_SONGS:
        assert f"gfx_song_{sid}_title[1300] PROGMEM" in gfx_header
        m = re.search(rf'"{sid}",\s*gfx_song_{sid}_title,\s*"/songs/{sid}_v\.adp",\s*"/songs/{sid}_l\.bin",\s*\{{\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\}}', gfx_header)
        assert m, f"Falta entrada SongAsset o cue_pct para {sid}"
        cues = [int(m.group(i)) for i in range(1, 5)]
        assert cues[0] == 0 and cues[0] < cues[1] < cues[2] < cues[3] <= 95, f"cues invalidos en {sid}: {cues}"

        for st in range(4):
            bp = ROOT_DIR / "data" / "songs" / f"{sid}_{st}.bin"
            assert bp.exists(), f"Falta etapa {bp}"
            raw = bp.read_bytes()
            assert len(raw) == 3200
            assert any(b != 0xFF for b in raw)
            assert any(b != 0x00 for b in raw)
            bin_hashes.add(hashlib.md5(raw).hexdigest())

        lp = ROOT_DIR / "data" / "songs" / f"{sid}_l.bin"
        assert lp.exists(), f"Falta pack de letras {lp}"
        lraw = lp.read_bytes()
        assert len(lraw) == 5200
        for part_idx in range(4):
            chunk = lraw[part_idx * 1300:(part_idx + 1) * 1300]
            assert any(b != 0xFF for b in chunk)
            assert any(b != 0x00 for b in chunk)

        sr, sc, dec, _, _ = load_pcm_samples_any(ROOT_DIR / "data" / "songs" / f"{sid}_v")
        assert sr == 16000
        dur = sc / float(sr)
        assert 25.0 <= dur <= 34.5, f"{sid}_v duracion fuera de rango: {dur:.2f}s"
        arr = np.array(dec, dtype=np.float64)
        peak = int(np.max(np.abs(arr)))
        rms = float(np.sqrt(np.mean(arr * arr)))
        assert 10000 < peak <= 25500, f"{sid}_v pico fuera de rango seguro: {peak}"
        assert 2200 <= rms <= 4800, f"{sid}_v RMS fuera de rango limpio: {rms:.1f}"
        spec = np.abs(np.fft.rfft(arr[:min(len(arr), sr * 10)])) ** 2
        freqs = np.fft.rfftfreq(min(len(arr), sr * 10), 1.0 / sr)
        low_pct = 100.0 * float(np.sum(spec[freqs < 300])) / max(float(np.sum(spec)), 1e-9)
        assert low_pct < 20.0, f"{sid}_v exceso de graves <300Hz: {low_pct:.1f}%"

    assert len(bin_hashes) == 32
    sr_m, sc_m, dec_m, _, _ = load_pcm_samples_any(ROOT_DIR / "data" / "songs" / "modo_canciones")
    assert sr_m == 16000 and sc_m >= 8000 and max(abs(s) for s in dec_m) > 10000

    # Verificar nuevamente que TODO data/ entra holgado en LittleFS (3.875 MB)
    block_bytes = 0
    for f in (ROOT_DIR / "data").rglob("*"):
        if f.is_file():
            sz = f.stat().st_size
            block_bytes += ((sz + 4095) // 4096) * 4096
    assert block_bytes < 3850 * 1024, f"data/ excede presupuesto seguro LittleFS: {block_bytes / 1024:.1f} KB"


def test_abc_extra_three_drawings_and_pronunciation():
    import zlib
    import abc_extra_catalog as cat

    letters_src = (ROOT_DIR / "tools" / "prepare_letters.py").read_text(encoding="utf-8")
    phrases_src = (ROOT_DIR / "tools" / "prepare_abc_phrases.py").read_text(encoding="utf-8")
    assert '("b", "Ve larga")' in letters_src
    assert '("waffle", "Guafle")' in letters_src
    assert "Doble ve de guafle." in phrases_src
    assert "Ve larga de barco." in phrases_src

    assert len(cat.ABC_EXTRA_BY_LETTER) == 27
    hdr = (ROOT_DIR / "src" / "assets" / "abc_extra.h").read_text(encoding="utf-8")
    assert "ABC_EXTRA[27][2]" in hdr
    assert "ABC_EXTRA_PHRASE_PATH" in hdr
    assert "ABC_EXTRA_SFX_ANIMAL" in hdr
    assert "ABC_EXTRA_SFX_BASE" in hdr
    assert "ABC_EXTRA_SFX_EXTRA" in hdr
    assert "ABC_EXTRA_PACK_BYTES  5196" in hdr

    z_m = re.search(r"const uint8_t gfx_abc_extra_z\[(\d+)\] PROGMEM = \{(.*?)\};", hdr, re.S)
    assert z_m is not None, "Falta gfx_abc_extra_z en abc_extra.h"
    z_len = int(z_m.group(1))
    z_blob = bytes(int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]{2}", z_m.group(2)))
    assert len(z_blob) == z_len
    assert z_len < 80 * 1024, f"gfx_abc_extra_z excede 80 KB: {z_len / 1024:.1f} KB"

    rate = int(re.search(r"#define ABC_EXTRA_PHRASE_RATE (\d+)", hdr).group(1))
    assert rate >= 8000
    blob = (ROOT_DIR / "data" / "abc" / "extra_phrases.bin").read_bytes()
    rows = re.findall(r"\{ (-?\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), \{", hdr)
    assert len(rows) == 54
    for aidx, skind, sidx, goff, glen, ao, al, asamp, lc in map(lambda r: tuple(map(int, r)), rows):
        assert -1 <= aidx < 24
        assert skind in (0, 1, 2)
        if skind == 0:
            assert 0 <= sidx < 24
        elif skind == 1:
            assert 0 <= sidx < 27
        else:
            assert 0 <= sidx < 16
        assert glen > 0 and goff + glen <= len(z_blob)
        pack = zlib.decompress(z_blob[goff:goff + glen])
        assert len(pack) == 5196
        fa, fb, bn = pack[:2048], pack[2048:4096], pack[4096:]
        assert any(b != 0xFF for b in fa) and any(b != 0x00 for b in fa)
        assert any(b != 0xFF for b in fb) and any(b != 0x00 for b in fb)
        assert any(b != 0xFF for b in bn) and any(b != 0x00 for b in bn)
        assert fa != fb, "Frame A y Frame B no pueden ser identicos"
        diff_px = sum((x ^ y).bit_count() for x, y in zip(fa, fb))
        diff_pct = 100.0 * diff_px / (128 * 128)
        assert diff_pct >= 7.5, f"Animacion A->B demasiado sutil ({diff_pct:.1f}% < 7.5%) en aidx={aidx} goff={goff}"

        assert al > 0 and asamp > 0 and lc > 0
        assert ao + al <= len(blob)
        dec = pas.decode_ima_adpcm(blob[ao:ao + al], asamp)
        assert max(abs(s) for s in dec) > 8000
        assert asamp / float(rate) > 0.5

    # Validar banco compacto de 16 SFX DSP extra en PROGMEM
    esfx_hdr = (ROOT_DIR / "src" / "assets" / "abc_extra_sfx.h").read_text(encoding="utf-8")
    assert "ABC_EXTRA_SFX_COUNT = 16;" in esfx_hdr
    esfx_sr = int(re.search(r"#define ABC_EXTRA_SFX_SAMPLE_RATE (\d+)", esfx_hdr).group(1))
    assert esfx_sr >= 8000 and esfx_sr != rate
    tbl = re.search(r"static const AbcExtraSfxAsset ABC_EXTRA_SFX\[ABC_EXTRA_SFX_COUNT\] = \{(.*?)\};", esfx_hdr, re.S)
    assert tbl is not None
    erows = re.findall(r"\{\s*(sfx_abc_extra_\w+),\s*(\d+),\s*(\d+)\s*\}", tbl.group(1))
    assert len(erows) == 16
    esfx_total = 0
    for arr_name, blen_s, sc_s in erows:
        blen, sc = int(blen_s), int(sc_s)
        m = re.search(rf"const uint8_t {arr_name}\[(\d+)\] PROGMEM = \{{(.*?)\}};", esfx_hdr, re.S)
        assert m is not None and int(m.group(1)) == blen
        raw_sfx = bytes(int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]{2}", m.group(2)))
        assert len(raw_sfx) == blen
        esfx_total += blen
        dec_sfx = pas.decode_ima_adpcm(raw_sfx, sc)
        dur_sfx = len(dec_sfx) / float(esfx_sr)
        assert 0.45 <= dur_sfx <= 0.85, f"{arr_name} duracion fuera de rango: {dur_sfx:.2f}s"
        peak_sfx = max(abs(x) for x in dec_sfx)
        rms_sfx = (sum(x * x for x in dec_sfx) / float(len(dec_sfx))) ** 0.5
        assert peak_sfx > 10000, f"{arr_name} pico bajo: {peak_sfx}"
        assert rms_sfx >= 2400, f"{arr_name} RMS bajo: {rms_sfx:.1f}"
    assert esfx_total < 58 * 1024, f"abc_extra_sfx.h excede 58 KB: {esfx_total / 1024:.1f} KB"

    # Verificar drenaje de DMA antes de cambiar clock I2S (evita corte de frase)
    audio_cpp = (ROOT_DIR / "src" / "audio_es8311.cpp").read_text(encoding="utf-8")
    prep_m = re.search(r"void AudioEs8311::prepareOutputForRate\(uint32_t sampleRate\)\s*\{(.*?)if \(!ampActive\)", audio_cpp, re.S)
    assert prep_m is not None
    prep_body = prep_m.group(1)
    assert "drainDma()" in prep_body and prep_body.index("drainDma()") < prep_body.index("i2s_set_clk(")

    # Verificar que EVT_PLAY_ANIMAL en MODE_ABC salta/detiene cuando ya esta reproduciendo
    app_cpp = (ROOT_DIR / "src" / "app_state.cpp").read_text(encoding="utf-8")
    assert "state == STATE_ANIMATING && (mode == MODE_SONGS || mode == MODE_ABC)" in app_cpp

    # Verificar sincronizacion de Frame B con SFX: flushDma() antes de EVT_ABC_PHASE
    main_cpp = (ROOT_DIR / "src" / "main.cpp").read_text(encoding="utf-8")
    assert "audio.flushDma();" in main_cpp
    assert main_cpp.index("audio.flushDma();") < main_cpp.index("sendAppEvent(EVT_ABC_PHASE, 1,")
    assert "sendAppEvent(EVT_ABC_PHASE, (int8_t)(slot * 4 + 1)," in main_cpp
    assert "isUsbHostConnected()" in main_cpp
    assert "USB_SERIAL_JTAG.fram_num.sof_frame_index" in main_cpp

    block_bytes = 0
    for f in (ROOT_DIR / "data").rglob("*"):
        if f.is_file():
            block_bytes += ((f.stat().st_size + 4095) // 4096) * 4096
    assert block_bytes < 3850 * 1024
