import hashlib
import re
import struct
import subprocess
import sys
import tempfile
import wave
import zlib
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "tools"))

import generate_graphics as gg  # noqa: E402
import generate_abc_graphics as gag  # noqa: E402
import prepare_audio as pa  # noqa: E402
import prepare_letters as pl  # noqa: E402
import prepare_abc_sfx as pas  # noqa: E402
import prepare_abc_phrases as pap  # noqa: E402
import generate_num_graphics as gng  # noqa: E402
import generate_song_graphics as gsg  # noqa: E402
import compress_littlefs_adpcm as cla  # noqa: E402
import pack_littlefs_audio as pla  # noqa: E402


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
    "barquito", "tapita", "sol", "luna_cansada", "ben10",
]


_AUDIO_PACK_CACHE = None


def _get_audio_pack():
    global _AUDIO_PACK_CACHE
    if _AUDIO_PACK_CACHE is None:
        pack_path = ROOT_DIR / "data" / "audio_pack.bin"
        assert pack_path.exists(), f"Falta {pack_path}"
        raw = pack_path.read_bytes()
        idx_list = pla.read_pack_index(pack_path)
        keys = [k for k, _, _ in idx_list]
        assert keys == sorted(keys), "Indice APK1 no esta ordenado alfabeticamente"
        _AUDIO_PACK_CACHE = (raw, {k: (o, l) for k, o, l in idx_list})
    return _AUDIO_PACK_CACHE


def _parse_c_byte_blob(header_text: str, array_name: str) -> bytes:
    m = re.search(rf"const uint8_t {re.escape(array_name)}\[(\d+)\] PROGMEM = \{{(.*?)\}};", header_text, re.S)
    assert m is not None, f"No se encontro array {array_name}"
    declared = int(m.group(1))
    blob = bytes(int(x, 16) for x in re.findall(r"0x[0-9A-Fa-f]{2}", m.group(2)))
    assert len(blob) == declared, f"{array_name}: len {len(blob)} != {declared}"
    return blob


def _decode_mp3_pcm_16k(mp3_path: Path):
    ff = pl.find_real_ffmpeg()
    assert ff, "No se encontro ffmpeg real para decodificar MP3 en test"
    with tempfile.TemporaryDirectory() as td:
        wav_p = Path(td) / "out.wav"
        subprocess.run(
            [ff, "-y", "-loglevel", "error", "-i", str(mp3_path), "-ac", "1", "-ar", "16000", "-f", "wav", str(wav_p)],
            check=True,
        )
        with wave.open(str(wav_p), "rb") as wf:
            sr = wf.getframerate()
            n = wf.getnframes()
            raw = wf.readframes(n)
    return sr, n, list(struct.unpack(f"<{n}h", raw))


def load_pcm_samples_any(path_no_ext: Path):
    """Carga muestras PCM 16-bit desde data/audio_pack.bin, <path>.adp o <path>.wav."""
    data_dir = ROOT_DIR / "data"
    pack_path = data_dir / "audio_pack.bin"
    if pack_path.exists():
        rel_key = "/" + path_no_ext.relative_to(data_dir).as_posix()
        raw_pack, idx_map = _get_audio_pack()
        if rel_key in idx_map:
            off, length = idx_map[rel_key]
            chunk = raw_pack[off:off + length]
            assert chunk[:4] == b"ADP1", f"Blob ADP1 invalido para {rel_key}"
            sr, sc = struct.unpack_from("<II", chunk, 4)
            samples = pas.decode_ima_adpcm(chunk[12:], sc)
            return sr, sc, samples, length, pack_path

    adp_path = path_no_ext.with_suffix(".adp")
    wav_path = path_no_ext.with_suffix(".wav")
    if adp_path.exists():
        sr, sc, samples = cla.read_adp_file(adp_path)
        return sr, sc, samples, adp_path.stat().st_size, adp_path
    assert wav_path.exists(), f"Falta audio (audio_pack/.adp/.wav): {path_no_ext}"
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
        "include/minimp3.h",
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
        "data/audio_pack.bin",
        "data/songs/songs_gfx.zpk",
        "tools/generate_graphics.py",
        "tools/generate_abc_graphics.py",
        "tools/generate_num_graphics.py",
        "tools/generate_song_graphics.py",
        "tools/pack_littlefs_audio.py",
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
    z_blob = _parse_c_byte_blob(header, "gfx_animals_z")
    assert len(z_blob) < 60 * 1024

    sleep_off = int(re.search(r"#define GFX_SLEEP_Z_OFF\s+(\d+)U", header).group(1))
    sleep_len = int(re.search(r"#define GFX_SLEEP_Z_LEN\s+(\d+)U", header).group(1))
    sleep_raw = zlib.decompress(z_blob[sleep_off:sleep_off + sleep_len])
    assert len(sleep_raw) == 5000

    table_match = re.search(r"static const AnimalAsset ANIMALS\[ANIMAL_COUNT\] = \{(.*?)\};", header, re.S)
    assert table_match is not None, "No se encontro la tabla ANIMALS[]"
    rows = re.findall(
        r'\{\s*"(\w+)",\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*"(/sounds/\w+\.wav)"',
        table_match.group(1),
    )
    assert len(rows) == len(EXPECTED_ANIMALS)

    for idx, aid in enumerate(EXPECTED_ANIMALS):
        r = rows[idx]
        assert r[0] == aid and r[7] == f"/sounds/{aid}.wav", f"Mapeo incorrecto en indice {idx}: {r}"
        fa_o, fa_l, fb_o, fb_l, nm_o, nm_l = map(int, r[1:7])
        assert len(zlib.decompress(z_blob[fa_o:fa_o + fa_l])) == 2688
        assert len(zlib.decompress(z_blob[fb_o:fb_o + fb_l])) == 2688
        assert len(zlib.decompress(z_blob[nm_o:nm_o + nm_l])) == 1100


def test_animal_names_and_sprites_are_distinct_and_non_empty():
    header = (ROOT_DIR / "src" / "assets" / "animals_gfx.h").read_text(encoding="utf-8")
    z_blob = _parse_c_byte_blob(header, "gfx_animals_z")
    table_match = re.search(r"static const AnimalAsset ANIMALS\[ANIMAL_COUNT\] = \{(.*?)\};", header, re.S)
    rows = re.findall(
        r'\{\s*"(\w+)",\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),',
        table_match.group(1),
    )
    name_hashes = set()
    sprite_a_hashes = set()
    sprite_b_hashes = set()

    for r in rows:
        aid = r[0]
        fa_o, fa_l, fb_o, fb_l, nm_o, nm_l = map(int, r[1:7])
        for suffix, off, length, target_set in [
            ("_name", nm_o, nm_l, name_hashes),
            ("_a", fa_o, fa_l, sprite_a_hashes),
            ("_b", fb_o, fb_l, sprite_b_hashes),
        ]:
            raw = zlib.decompress(z_blob[off:off + length])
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


def test_partitions_littlefs_at_least_6mb_no_ota():
    csv_text = (ROOT_DIR / "partitions_animales_8MB.csv").read_text(encoding="utf-8")
    assert "app1" not in csv_text and "ota_1" not in csv_text, "OTA/app1 debe estar eliminado"
    m = re.search(r"spiffs,\s*data,\s*spiffs,\s*0x[0-9a-fA-F]+,\s*(0x[0-9a-fA-F]+)", csv_text)
    assert m is not None, "No se encontro particion spiffs/littlefs"
    size_bytes = int(m.group(1), 16)
    assert size_bytes >= 6 * 1024 * 1024

    main_cpp = (ROOT_DIR / "src" / "main.cpp").read_text(encoding="utf-8")
    assert "ota_manager.h" not in main_cpp
    assert "<WiFi.h>" not in main_cpp
    assert not (ROOT_DIR / "src" / "ota_manager.cpp").exists()
    assert not (ROOT_DIR / "include" / "ota_manager.h").exists()
    m_stack = re.search(r'xTaskCreatePinnedToCore\(\s*taskAudio,\s*"task_audio",\s*(\d+),', main_cpp)
    assert m_stack is not None and int(m_stack.group(1)) >= 24576, "taskAudio necesita >=24 KB de stack para minimp3"


def test_abc_zone_alignment_and_header_mapping():
    assert gag.ABC_ZONE2A_X % 8 == 0
    assert gag.ABC_ZONE2A_W % 8 == 0
    assert gag.ABC_ZONE2B_X % 8 == 0
    assert gag.ABC_ZONE2B_W % 8 == 0
    assert gag.SHOW_LOWERCASE_BADGE is True, "P3 pedagogia: activar doble grafema Mayuscula + minuscula escolar"

    header = (ROOT_DIR / "src" / "assets" / "abc_gfx.h").read_text(encoding="utf-8")
    assert "ABC_COUNT = 27;" in header
    z_blob = _parse_c_byte_blob(header, "gfx_abc_z")
    assert len(z_blob) < 55 * 1024

    for m_off, m_len in [
        ("GFX_SPLASH_ABC_Z_OFF", "GFX_SPLASH_ABC_Z_LEN"),
        ("GFX_SPLASH_ANIMALES_Z_OFF", "GFX_SPLASH_ANIMALES_Z_LEN"),
    ]:
        off = int(re.search(rf"#define {m_off}\s+(\d+)U", header).group(1))
        ln = int(re.search(rf"#define {m_len}\s+(\d+)U", header).group(1))
        assert len(zlib.decompress(z_blob[off:off + ln])) == 5000

    table_match = re.search(r"static const AbcAsset ABC_ITEMS\[ABC_COUNT\] = \{(.*?)\};", header, re.S)
    assert table_match is not None, "No se encontro ABC_ITEMS[]"
    rows = re.findall(
        r'\{\s*"(\w+)",\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+),\s*"(/letters/\w+\.wav)",\s*"(/names/\w+\.wav)"',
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
        r = rows[idx]
        expected_letter = EXPECTED_LETTERS_27[idx]
        assert r[0] == aid and r[9] == f"/letters/{expected_letter}.wav" and r[10] == f"/names/{aid}.wav"
        bd_o, bd_l, fa_o, fa_l, fb_o, fb_l, nm_o, nm_l = map(int, r[1:9])
        for suffix, off, length, expected_len, target_set in [
            ("_badge", bd_o, bd_l, 896, badge_hashes),
            ("_a", fa_o, fa_l, 2048, sprite_a_hashes),
            ("_b", fb_o, fb_l, 2048, sprite_b_hashes),
            ("_name", nm_o, nm_l, 1100, name_hashes),
        ]:
            raw = zlib.decompress(z_blob[off:off + length])
            assert len(raw) == expected_len
            assert any(b != 0xFF for b in raw), f"gfx_abc_{aid}{suffix} todo blanco"
            assert any(b != 0x00 for b in raw), f"gfx_abc_{aid}{suffix} todo negro"
            target_set.add(hashlib.md5(raw).hexdigest())

    assert len(badge_hashes) == 27
    assert len(sprite_a_hashes) == 27
    assert len(sprite_b_hashes) == 27
    assert len(name_hashes) == 27


def test_abc_wavs_and_littlefs_budget():
    # Verificar ny + abc/modo_* + 18 nuevas palabras dentro de audio_pack.bin
    sr, n, s, _, _ = load_pcm_samples_any(ROOT_DIR / "data" / "letters" / "ny")
    assert sr == 16000 and n >= 4000
    assert (sum(x * x for x in s) / float(n)) ** 0.5 >= 3200

    for rel, min_dur, max_dur in [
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

    # Presupuesto duro de LittleFS con redondeo a bloques de 4 KB (< 5.8 MB -> > 700 KB libres en particion 6528 KB)
    block_bytes = 0
    for f in (ROOT_DIR / "data").rglob("*"):
        if f.is_file():
            sz = f.stat().st_size
            block_bytes += ((sz + 4095) // 4096) * 4096
    assert block_bytes < 6350 * 1024, f"data/ excede presupuesto optimizado LittleFS: {block_bytes / 1024:.1f} KB"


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
            _, idx_map = _get_audio_pack()
            assert f"/sounds/{aid}" in idx_map or (ROOT_DIR / "data" / "sounds" / f"{aid}.adp").exists()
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
    z_blob = _parse_c_byte_blob(gfx_header, "gfx_num_z")
    assert len(z_blob) < 16 * 1024

    sp_off = int(re.search(r"#define GFX_SPLASH_NUMEROS_Z_OFF\s+(\d+)U", gfx_header).group(1))
    sp_len = int(re.search(r"#define GFX_SPLASH_NUMEROS_Z_LEN\s+(\d+)U", gfx_header).group(1))
    assert len(zlib.decompress(z_blob[sp_off:sp_off + sp_len])) == 5000

    for macro_base, expected_len in [
        ("NUM_CRATE_IDLE_Z", (gng.NUM_CRATE_W // 8) * gng.NUM_CRATE_H),
        ("NUM_CRATE_ACT_Z", (gng.NUM_CRATE_W // 8) * gng.NUM_CRATE_H),
    ]:
        co = int(re.search(rf"#define {macro_base}_OFF\s+(\d+)U", gfx_header).group(1))
        cl = int(re.search(rf"#define {macro_base}_LEN\s+(\d+)U", gfx_header).group(1))
        assert len(zlib.decompress(z_blob[co:co + cl])) == expected_len

    for arr_name, expected_cnt, expected_len in [
        ("NUM_DIGITS", 10, (gng.NUM_DIGIT_W // 8) * gng.NUM_DIGIT_H),
        ("NUM_DIGITS_SM", 10, (gng.NUM_DIGIT_SM_W // 8) * gng.NUM_DIGIT_SM_H),
        ("NUM_NAMES", 30, (gng.NUM_NAME_W // 8) * gng.NUM_NAME_H),
    ]:
        m = re.search(rf"{arr_name}\[\w+\]\s*=\s*\{{(.*?)\}};", gfx_header, re.S)
        assert m is not None
        refs = re.findall(r"\{\s*(\d+)U,\s*(\d+)U\s*\}", m.group(1))
        assert len(refs) == expected_cnt
        for o_s, l_s in refs:
            assert len(zlib.decompress(z_blob[int(o_s):int(o_s) + int(l_s)])) == expected_len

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
    import numpy as np

    assert gsg.SONG_STAGE_W % 8 == 0
    assert gsg.SONG_LYRIC_W % 8 == 0

    gfx_header = (ROOT_DIR / "src" / "assets" / "songs_gfx.h").read_text(encoding="utf-8")
    assert "#define SONG_COUNT             9" in gfx_header
    m_frm = re.search(r"#define SONG_TOTAL_FRAMES\s+(\d+)", gfx_header)
    assert m_frm is not None, "Falta SONG_TOTAL_FRAMES en songs_gfx.h"
    total_frames_declared = int(m_frm.group(1))
    m_tot = re.search(r"#define SONG_TOTAL_STEPS\s+(\d+)", gfx_header)
    assert m_tot is not None, "Falta SONG_TOTAL_STEPS en songs_gfx.h"
    total_steps_declared = int(m_tot.group(1))
    m_act = re.search(r"#define SONG_TOTAL_ACTS\s+(\d+)", gfx_header)
    assert m_act is not None, "Falta SONG_TOTAL_ACTS en songs_gfx.h"
    total_acts_declared = int(m_act.group(1))
    m_af = re.search(r"#define SONG_TOTAL_ACT_FRAMES\s+(\d+)", gfx_header)
    assert m_af is not None, "Falta SONG_TOTAL_ACT_FRAMES en songs_gfx.h"
    total_act_frames_declared = int(m_af.group(1))
    assert "#define SONG_ACT_FLAG_ONESHOT      0x04U" in gfx_header
    assert "#define SONG_STAGE_BYTES       3200" in gfx_header
    assert "#define SONG_LYRIC_BYTES       1300" in gfx_header
    z_blob = _parse_c_byte_blob(gfx_header, "gfx_songs_z")
    assert len(z_blob) < 12 * 1024
    sp_off = int(re.search(r"#define GFX_SPLASH_CANCIONES_Z_OFF\s+(\d+)U", gfx_header).group(1))
    sp_len = int(re.search(r"#define GFX_SPLASH_CANCIONES_Z_LEN\s+(\d+)U", gfx_header).group(1))
    assert len(zlib.decompress(z_blob[sp_off:sp_off + sp_len])) == 5000

    # Verificar que "quiero" esta archivada fuera de data/songs sin borrarse
    assert not (ROOT_DIR / "data" / "songs" / "quiero_v.mp3").exists(), "quiero_v.mp3 no debe estar en data/songs/"
    assert (ROOT_DIR / "assets" / "songs_archived" / "quiero_v.mp3").exists(), "quiero_v.mp3 debe preservarse en assets/songs_archived/"
    assert (ROOT_DIR / "assets" / "song_scenes" / "quiero_0.png").exists(), "quiero_0.png debe preservarse en assets/song_scenes/"

    cover_hdr = (ROOT_DIR / "src" / "assets" / "cover_gfx.h").read_text(encoding="utf-8")
    cover_z = _parse_c_byte_blob(cover_hdr, "gfx_cover_z")
    assert len(zlib.decompress(cover_z)) == 5000

    zpk_path = ROOT_DIR / "data" / "songs" / "songs_gfx.zpk"
    assert zpk_path.exists()
    zpk_blob = zpk_path.read_bytes()
    assert len(zpk_blob) < 200 * 1024
    assert not list((ROOT_DIR / "data" / "songs").glob("*_i.adp"))
    assert not list((ROOT_DIR / "data" / "songs").glob("*_v.adp"))

    frames_tbl_m = re.search(r"static const SongFrame SONG_FRAMES\[SONG_TOTAL_FRAMES\] = \{(.*?)\};", gfx_header, re.S)
    assert frames_tbl_m is not None, "Falta tabla SONG_FRAMES"
    frame_rows = [
        tuple(map(int, r))
        for r in re.findall(r"\{\s*(\d+)U?,\s*(\d+)U?\s*\}", frames_tbl_m.group(1))
    ]
    assert len(frame_rows) == total_frames_declared

    steps_tbl_m = re.search(r"static const SongStep SONG_STEPS\[SONG_TOTAL_STEPS\] = \{(.*?)\};", gfx_header, re.S)
    assert steps_tbl_m is not None, "Falta tabla SONG_STEPS"
    step_rows = [
        tuple(map(int, r))
        for r in re.findall(r"\{\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?\s*\}", steps_tbl_m.group(1))
    ]
    assert len(step_rows) == total_steps_declared

    af_tbl_m = re.search(r"static const uint8_t SONG_ACT_FRAMES\[SONG_TOTAL_ACT_FRAMES\] = \{(.*?)\};", gfx_header, re.S)
    assert af_tbl_m is not None, "Falta tabla SONG_ACT_FRAMES"
    act_frame_seq = [int(x) for x in re.findall(r"(\d+)U?", af_tbl_m.group(1))]
    assert len(act_frame_seq) == total_act_frames_declared

    acts_tbl_m = re.search(r"static const SongAct SONG_ACTS\[SONG_TOTAL_ACTS\] = \{(.*?)\};", gfx_header, re.S)
    assert acts_tbl_m is not None, "Falta tabla SONG_ACTS"
    act_rows = re.findall(
        r"\{\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?\s*\}",
        acts_tbl_m.group(1),
    )
    assert len(act_rows) == total_acts_declared

    bin_hashes = set()
    for sid in EXPECTED_SONGS:
        pat = (
            rf'"{sid}",\s*(\d+),\s*(\d+),\s*"/songs/{sid}_v\.mp3",\s*'
            rf'(\d+)U?,\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?,\s*(\d+)U?'
        )
        m = re.search(pat, gfx_header)
        assert m, f"Falta entrada SongAsset para {sid}"
        ti_off, ti_len = int(m.group(1)), int(m.group(2))
        assert len(zlib.decompress(z_blob[ti_off:ti_off + ti_len])) == 1300
        frame_start, frame_count = int(m.group(3)), int(m.group(4))
        step_start, step_count = int(m.group(5)), int(m.group(6))
        act_start, act_count = int(m.group(7)), int(m.group(8))
        assert frame_count >= 4 and frame_start + frame_count <= len(frame_rows)
        assert step_count >= 4 and step_start + step_count <= len(step_rows)
        assert act_start + act_count <= len(act_rows)

        if sid == "luna_cansada":
            assert frame_count == 12, f"luna_cansada debe tener 12 frames (tiene {frame_count})"
            assert act_count >= 9, f"luna_cansada debe tener >=9 actos (tiene {act_count})"
        elif sid == "lechuza":
            assert frame_count == 8, f"lechuza debe tener 8 frames (tiene {frame_count})"
            assert act_count >= 10, f"lechuza debe tener >=10 actos (tiene {act_count})"
        elif sid == "tapita":
            assert frame_count == 12, f"tapita debe tener 12 frames (tiene {frame_count})"
            assert act_count >= 10, f"tapita debe tener >=10 actos (tiene {act_count})"
        elif sid == "golpeteo":
            assert frame_count == 8, f"golpeteo debe tener 8 frames (tiene {frame_count})"
            assert act_count >= 20, f"golpeteo debe tener >=20 actos (tiene {act_count})"
        elif sid == "boton":
            assert frame_count == 8, f"boton debe tener 8 frames (tiene {frame_count})"
            assert act_count >= 10, f"boton debe tener >=10 actos (tiene {act_count})"
        elif sid == "cucu":
            assert frame_count == 8, f"cucu debe tener 8 frames (tiene {frame_count})"
            assert act_count >= 8, f"cucu debe tener >=8 actos (tiene {act_count})"
        elif sid == "barquito":
            assert frame_count == 8, f"barquito debe tener 8 frames (tiene {frame_count})"
            assert act_count >= 10, f"barquito debe tener >=10 actos (tiene {act_count})"
        elif sid == "sol":
            assert frame_count == 8, f"sol debe tener 8 frames (tiene {frame_count})"
            assert act_count >= 10, f"sol debe tener >=10 actos (tiene {act_count})"
        elif sid == "ben10":
            assert frame_count == 19, f"ben10 debe tener 19 frames (tiene {frame_count})"
            assert act_count >= 14, f"ben10 debe tener >=14 actos (tiene {act_count})"

        for st in range(frame_count):
            foff, flen = frame_rows[frame_start + st]
            assert flen <= 4096, f"{sid}_{st} comprimido ({flen} B) excede s_songZBuf[4096]"
            raw = zlib.decompress(zpk_blob[foff:foff + flen])
            assert len(raw) == 3200
            assert any(b != 0xFF for b in raw) and any(b != 0x00 for b in raw)
            bin_hashes.add(hashlib.md5(raw).hexdigest())

        cues = []
        cues_ds = []
        for idx in range(step_count):
            loff, llen, st_idx, cue, cue_ds = step_rows[step_start + idx]
            assert 0 <= st_idx < frame_count, f"stage_idx invalido en {sid} p{idx}: {st_idx}"
            assert llen <= 4096, f"{sid}_p{idx} comprimido ({llen} B) excede s_songZBuf[4096]"
            lraw = zlib.decompress(zpk_blob[loff:loff + llen])
            assert len(lraw) == 1300
            assert any(b != 0xFF for b in lraw) and any(b != 0x00 for b in lraw)
            cues.append(cue)
            cues_ds.append(cue_ds)
        assert cues[0] == 0 and all(cues[i] < cues[i + 1] for i in range(len(cues) - 1)) and cues[-1] <= 98, (
            f"cues invalidos en {sid}: {cues}"
        )
        assert cues_ds[0] == 0 and all(cues_ds[i] < cues_ds[i + 1] for i in range(len(cues_ds) - 1)), (
            f"cues_ds no monotonicos en {sid}: {cues_ds}"
        )

        if act_count > 0:
            act_cues = []
            act_cues_ds = []
            fast_ghost_acts = 0
            oneshot_acts = 0
            max_act_len = 0
            for aidx in range(act_count):
                a_ds, acue, aflags, a_ms, seq_start, seq_len = tuple(map(int, act_rows[act_start + aidx]))
                assert 0 <= aflags <= 7
                if aflags & 2:
                    fast_ghost_acts += 1
                if aflags & 4:
                    oneshot_acts += 1
                assert 1 <= seq_len <= 32 and a_ms >= 200
                assert seq_start + seq_len <= len(act_frame_seq)
                a_frames = act_frame_seq[seq_start:seq_start + seq_len]
                assert all(0 <= fv < frame_count for fv in a_frames)
                max_act_len = max(max_act_len, seq_len)
                act_cues.append(acue)
                act_cues_ds.append(a_ds)
            assert act_cues[0] == 0 and all(act_cues[i] < act_cues[i + 1] for i in range(len(act_cues) - 1)) and act_cues[-1] <= 98
            assert act_cues_ds[0] == 0 and all(act_cues_ds[i] < act_cues_ds[i + 1] for i in range(len(act_cues_ds) - 1))
            if sid == "tapita":
                assert fast_ghost_acts >= 4, f"tapita debe usar fast_ghost en >=4 actos (tiene {fast_ghost_acts})"
                assert oneshot_acts >= 2, f"tapita debe usar oneshot en >=2 actos (tiene {oneshot_acts})"
                assert max_act_len > 4, f"tapita debe aprovechar secuencias >4 frames (max={max_act_len})"

        mp3_path = ROOT_DIR / "data" / "songs" / f"{sid}_v.mp3"
        assert mp3_path.exists(), f"Falta {mp3_path}"
        sr, sc, dec = _decode_mp3_pcm_16k(mp3_path)
        assert sr == 16000
        dur = sc / float(sr)
        assert 50.0 <= dur <= 275.0, f"{sid}_v.mp3 duracion fuera de rango: {dur:.2f}s"
        arr = np.array(dec, dtype=np.float64)
        peak = int(np.max(np.abs(arr)))
        rms = float(np.sqrt(np.mean(arr * arr)))
        assert 10000 < peak <= 26500, f"{sid}_v.mp3 pico fuera de rango seguro: {peak}"
        assert 2200 <= rms <= 4800, f"{sid}_v.mp3 RMS fuera de rango limpio: {rms:.1f}"
        # Verificar final suave en silencio (ultimos 0.20 s)
        tail = arr[-int(0.20 * sr):]
        rms_tail = float(np.sqrt(np.mean(tail * tail)))
        assert rms_tail < 400.0, f"{sid}_v.mp3 no termina en silencio limpio (rms_tail={rms_tail:.1f})"
        spec = np.abs(np.fft.rfft(arr[:min(len(arr), sr * 10)])) ** 2
        freqs = np.fft.rfftfreq(min(len(arr), sr * 10), 1.0 / sr)
        low_pct = 100.0 * float(np.sum(spec[freqs < 300])) / max(float(np.sum(spec)), 1e-9)
        assert low_pct < 20.0, f"{sid}_v.mp3 exceso de graves <300Hz: {low_pct:.1f}%"

    assert len(bin_hashes) == 91
    epd_cpp = (ROOT_DIR / "src" / "epd_driver.cpp").read_text(encoding="utf-8")
    assert "WF_PARTIAL_FAST_1IN54" in epd_cpp and "displayPartialFast" in epd_cpp
    assert "drawLowBatteryScreen" in epd_cpp
    main_cpp_s = (ROOT_DIR / "src" / "main.cpp").read_text(encoding="utf-8")
    assert "SONG_ACT_FLAG_FAST_GHOST" in main_cpp_s and "epd.displayPartialFast()" in main_cpp_s
    assert "SONG_ACT_FLAG_ONESHOT" in main_cpp_s and "findSongActForDs" in main_cpp_s
    assert "updateUserLed" in main_cpp_s and "drawLowBatteryScreen" in main_cpp_s
    inp_cpp = (ROOT_DIR / "src" / "input_manager.cpp").read_text(encoding="utf-8")
    assert "isHoldingGesture" in inp_cpp
    sr_m, sc_m, dec_m, _, _ = load_pcm_samples_any(ROOT_DIR / "data" / "songs" / "modo_canciones")
    assert sr_m == 16000 and sc_m >= 8000 and max(abs(s) for s in dec_m) > 10000

    block_bytes = 0
    for f in (ROOT_DIR / "data").rglob("*"):
        if f.is_file():
            sz = f.stat().st_size
            block_bytes += ((sz + 4095) // 4096) * 4096
    assert block_bytes < 6350 * 1024, f"data/ excede presupuesto optimizado LittleFS: {block_bytes / 1024:.1f} KB"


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
    assert block_bytes < 6350 * 1024


def test_audio_pack_play_wav_preserves_seek_offset():
    audio_cpp = (ROOT_DIR / "src" / "audio_es8311.cpp").read_text(encoding="utf-8")

    # Verificar que playWavFile preserva el offset inicial dentro de /audio_pack.bin
    wav_m = re.search(
        r"uint32_t AudioEs8311::playWavFile\(const char \*path\)\s*\{(.*?)\n\}",
        audio_cpp,
        re.S,
    )
    assert wav_m is not None, "No se encontro AudioEs8311::playWavFile"
    wav_body = wav_m.group(1)
    assert "f.seek(0)" not in wav_body, "playWavFile no debe hacer f.seek(0) absoluto sobre audio_pack.bin"
    assert "f.position()" in wav_body, "playWavFile debe guardar f.position() antes de leer magic"
    assert wav_body.index("f.position()") < wav_body.index("f.read(magic"), (
        "playWavFile debe guardar f.position() antes de leer la cabecera magic"
    )

    # Verificar que parseWavHeader usa offset relativo al inicio del stream
    hdr_m = re.search(
        r"static bool parseWavHeader\(File &f,[^)]*\)\s*\{(.*?)\n\}",
        audio_cpp,
        re.S,
    )
    assert hdr_m is not None, "No se encontro parseWavHeader"
    hdr_body = hdr_m.group(1)
    assert "f.position()" in hdr_body, "parseWavHeader debe guardar f.position()"
    assert "f.seek(12)" not in hdr_body, "parseWavHeader no debe hacer f.seek(12) absoluto"
    assert re.search(r"f\.seek\(\s*\w+\s*\+\s*12\s*\)", hdr_body) is not None, (
        "parseWavHeader debe hacer seek relativo (basePos + 12)"
    )
