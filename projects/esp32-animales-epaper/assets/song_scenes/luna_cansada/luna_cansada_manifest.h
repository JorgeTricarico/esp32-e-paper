#pragma once
#include <stdint.h>

// Canción: Luna Cansada (Canticuénticos · video oficial tudwNZGbWXY · ~205 s = 03:25)
// Secuencia de 9 tramos fiel al video oficial: Estrofa 1 -> Estribillo 1 (cintas/ronda) ->
// Estrofa 2 (poetas) -> Estribillo 2 (cintas/ronda) -> Estrofa 3 (paisajes) -> Estribillo 3 -> Final
// Sin audio IA: colocar /songs/luna_cansada.mp3 (CBR 40 kbps, 16 kHz mono, sin -q:a 0)

struct SongFrameSpec { const char* file_z; uint16_t zlib_bytes; };
struct SongActSpec {
    uint8_t cue_pct;
    bool full_refresh;
    uint16_t frame_interval_ms;
    uint8_t frame_count;
    uint8_t frames[4];
};

static constexpr SongFrameSpec LUNA_CANSADA_FRAMES[12] = {
    { "/songs/luna_cansada_00.z", 440 }, // Cerros · centro (2.67% ink)
    { "/songs/luna_cansada_01.z", 446 }, // Cerros · mira izq. (2.66% ink)
    { "/songs/luna_cansada_02.z", 444 }, // Cerros · sueño / parpadeo (2.7% ink)
    { "/songs/luna_cansada_03.z", 1033 }, // Cintas · alas arriba (7.72% ink)
    { "/songs/luna_cansada_04.z", 962 }, // Cintas · alas abajo (7.33% ink)
    { "/songs/luna_cansada_05.z", 1214 }, // Ronda · 0° (12.84% ink)
    { "/songs/luna_cansada_06.z", 1198 }, // Ronda · 18° (12.94% ink)
    { "/songs/luna_cansada_07.z", 1229 }, // Ronda · 36° (12.96% ink)
    { "/songs/luna_cansada_08.z", 1215 }, // Ronda · 54° (12.95% ink)
    { "/songs/luna_cansada_09.z", 1014 }, // Lago · centro (8.1% ink)
    { "/songs/luna_cansada_10.z", 1025 }, // Lago · mira llamas (8.12% ink)
    { "/songs/luna_cansada_11.z", 1013 }, // Lago · mira músico + ♪ (8.16% ink)
};

static constexpr SongActSpec LUNA_CANSADA_ACTS[9] = {
    {  0, true , 2000, 4, {  0,  1,  0,  2 } }, // 00:00 01 · Intro y Estrofa 1
    { 18, false, 1100, 2, {  3,  4,  0,  0 } }, // 00:37 02 · Estribillo 1 (cintas)
    { 28, false,  680, 4, {  5,  6,  7,  8 } }, // 00:57 03 · Estribillo 1 (ronda)
    { 38, true , 2100, 4, {  2,  1,  0,  2 } }, // 01:18 04 · Estrofa 2 (poetas)
    { 48, false, 1050, 2, {  3,  4,  0,  0 } }, // 01:38 05 · Estribillo 2 (cintas)
    { 58, false,  650, 4, {  5,  6,  7,  8 } }, // 01:59 06 · Estribillo 2 (ronda)
    { 68, true , 1900, 4, {  9, 10,  9, 11 } }, // 02:20 07 · Estrofa 3 (paisajes)
    { 80, false, 1000, 2, {  3,  4,  0,  0 } }, // 02:44 08 · Estribillo 3 (cintas)
    { 88, true , 1500, 4, {  9, 10, 11,  9 } }, // 03:00 09 · Final (lago y ronda)
};
