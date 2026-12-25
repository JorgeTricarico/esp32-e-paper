#include <Arduino.h>
#include <LittleFS.h>
#include <Preferences.h>
#include <ctype.h>
#include <esp_sleep.h>
#include <driver/rtc_io.h>
#include "soc/usb_serial_jtag_struct.h"
#ifdef ENABLE_SD_FALLBACK
#include <SD.h>
#include <SPI.h>
#endif

#include "board_pins.h"
#include "epd_driver.h"
#include "audio_es8311.h"
#include "app_state.h"
#include "input_manager.h"
#include "assets/animals_gfx.h"
#include "assets/abc_gfx.h"
#include "assets/abc_sfx.h"
#include "assets/abc_phrases.h"
#include "assets/abc_extra.h"
#include "assets/abc_extra_sfx.h"
#include "assets/num_gfx.h"
#include "assets/songs_gfx.h"

// Estado persistente entre Deep Sleeps (RTC RAM) y reinicios frios (NVS)
static const uint32_t RTC_STATE_MAGIC = 0xABC20263UL;
RTC_DATA_ATTR static uint32_t s_rtcMagic = 0;
RTC_DATA_ATTR static uint8_t  s_rtcMode = MODE_ANIMALS;
RTC_DATA_ATTR static uint8_t  s_rtcAnimalIdx = 0;
RTC_DATA_ATTR static uint8_t  s_rtcAbcIdx = 0;
RTC_DATA_ATTR static uint8_t  s_rtcNumIdx = 0;
RTC_DATA_ATTR static uint8_t  s_rtcSongIdx = 0;
RTC_DATA_ATTR static bool     s_rtcSpellMode = true;

static AppMode s_bootMode = MODE_ANIMALS;
static uint8_t s_bootAnimalIdx = 0;
static uint8_t s_bootAbcIdx = 0;
static uint8_t s_bootNumIdx = 0;
static uint8_t s_bootSongIdx = 0;
static bool    s_bootSpellMode = true;

// Colas FreeRTOS entre tareas
static QueueHandle_t s_eventQueue = nullptr;
static QueueHandle_t s_audioQueue = nullptr;
static SemaphoreHandle_t s_epdReadySem = nullptr;
static volatile bool s_abortAudio = false;
static volatile bool s_sleepRequested = false;
static volatile bool s_ledAudioActive = false;
static volatile bool s_ledGestureHolding = false;

static inline void setUserLed(bool on) {
    digitalWrite(PIN_USER_LED, on ? LOW : HIGH); // Active LOW
}

static inline void updateUserLed(uint32_t nowMs) {
    if (s_sleepRequested) {
        setUserLed(false);
    } else if (s_ledGestureHolding) {
        setUserLed(((nowMs / 120UL) & 1UL) == 0);
    } else {
        setUserLed(s_ledAudioActive);
    }
}

struct AppEventMsg {
    AppEventType type;
    int8_t letterIdx;
};

struct AudioCmd {
    AppMode mode;
    uint8_t itemIndex;
    bool spellLetters;
    bool isModeSplash;
    uint8_t abcSlot;
};

static AppMode sanitizeMode(uint8_t raw) {
    if (raw == (uint8_t)MODE_ABC) return MODE_ABC;
    if (raw == (uint8_t)MODE_NUMBERS) return MODE_NUMBERS;
    if (raw == (uint8_t)MODE_SONGS) return MODE_SONGS;
    return MODE_ANIMALS;
}

static void loadSavedState(AppMode &mode, uint8_t &animalIdx, uint8_t &abcIdx,
                           uint8_t &numIdx, uint8_t &songIdx, bool &spellMode) {
    if (s_rtcMagic == RTC_STATE_MAGIC) {
        mode = sanitizeMode(s_rtcMode);
        animalIdx = (ANIMAL_COUNT > 0) ? (uint8_t)(s_rtcAnimalIdx % ANIMAL_COUNT) : 0;
        abcIdx = (ABC_COUNT > 0) ? (uint8_t)(s_rtcAbcIdx % ABC_COUNT) : 0;
        numIdx = (NUM_COUNT > 0) ? (uint8_t)(s_rtcNumIdx % NUM_COUNT) : 0;
        songIdx = (SONG_COUNT > 0) ? (uint8_t)(s_rtcSongIdx % SONG_COUNT) : 0;
        spellMode = s_rtcSpellMode;
        return;
    }

    mode = MODE_ANIMALS;
    animalIdx = 0;
    abcIdx = 0;
    numIdx = 0;
    songIdx = 0;
    spellMode = true;

    Preferences prefs;
    if (prefs.begin("libro_cfg", true)) {
        uint8_t m = prefs.getUChar("mode", (uint8_t)MODE_ANIMALS);
        uint8_t a = prefs.getUChar("animal", 0);
        uint8_t c = prefs.getUChar("abc", 0);
        uint8_t n = prefs.getUChar("num", 0);
        uint8_t sng = prefs.getUChar("song", 0);
        bool s = prefs.getBool("spell", true);
        prefs.end();

        mode = sanitizeMode(m);
        animalIdx = (ANIMAL_COUNT > 0) ? (uint8_t)(a % ANIMAL_COUNT) : 0;
        abcIdx = (ABC_COUNT > 0) ? (uint8_t)(c % ABC_COUNT) : 0;
        numIdx = (NUM_COUNT > 0) ? (uint8_t)(n % NUM_COUNT) : 0;
        songIdx = (SONG_COUNT > 0) ? (uint8_t)(sng % SONG_COUNT) : 0;
        spellMode = s;
    }

    s_rtcMagic = RTC_STATE_MAGIC;
    s_rtcMode = (uint8_t)mode;
    s_rtcAnimalIdx = animalIdx;
    s_rtcAbcIdx = abcIdx;
    s_rtcNumIdx = numIdx;
    s_rtcSongIdx = songIdx;
    s_rtcSpellMode = spellMode;
}

static void savePersistedState(AppMode mode, uint8_t animalIdx, uint8_t abcIdx,
                               uint8_t numIdx, uint8_t songIdx, bool spellMode) {
    s_rtcMagic = RTC_STATE_MAGIC;
    s_rtcMode = (uint8_t)mode;
    s_rtcAnimalIdx = animalIdx;
    s_rtcAbcIdx = abcIdx;
    s_rtcNumIdx = numIdx;
    s_rtcSongIdx = songIdx;
    s_rtcSpellMode = spellMode;

    Preferences prefs;
    if (prefs.begin("libro_cfg", false)) {
        if (prefs.getUChar("mode", 255) != (uint8_t)mode) {
            prefs.putUChar("mode", (uint8_t)mode);
        }
        if (prefs.getUChar("animal", 255) != animalIdx) {
            prefs.putUChar("animal", animalIdx);
        }
        if (prefs.getUChar("abc", 255) != abcIdx) {
            prefs.putUChar("abc", abcIdx);
        }
        if (prefs.getUChar("num", 255) != numIdx) {
            prefs.putUChar("num", numIdx);
        }
        if (prefs.getUChar("song", 255) != songIdx) {
            prefs.putUChar("song", songIdx);
        }
        if (!prefs.isKey("spell") || prefs.getBool("spell", !spellMode) != spellMode) {
            prefs.putBool("spell", spellMode);
        }
        prefs.end();
    }
}

static bool isUsbHostConnected() {
    uint32_t sof1 = USB_SERIAL_JTAG.fram_num.sof_frame_index;
    vTaskDelay(pdMS_TO_TICKS(10));
    uint32_t sof2 = USB_SERIAL_JTAG.fram_num.sof_frame_index;
    return sof1 != sof2;
}

static void buildLetterWavPath(char key, char *out, size_t len) {
    if (key == '~') {
        snprintf(out, len, "/letters/ny.wav");
    } else {
        char c = (char)tolower((unsigned char)key);
        snprintf(out, len, "/letters/%c.wav", c);
    }
}

static inline bool sendAppEvent(AppEventType type, int8_t letterIdx = -1, TickType_t waitTicks = 0) {
    AppEventMsg msg = {type, letterIdx};
    return (xQueueSend(s_eventQueue, &msg, waitTicks) == pdTRUE);
}

struct SongStageProgressCtx {
    uint16_t stepStart;
    uint8_t stepCount;
    uint8_t nextStep;
};

static volatile uint8_t s_songProgressPct = 0;
static volatile uint16_t s_songProgressDs = 0;

static int8_t findSongActForDs(const SongAsset &song, uint16_t ds) {
    if (song.act_count == 0) return -1;
    int8_t found = 0;
    for (uint8_t i = 0; i < song.act_count; i++) {
        if (ds >= SONG_ACTS[song.act_start + i].cue_ds) {
            found = static_cast<int8_t>(i);
        } else {
            break;
        }
    }
    return found;
}

static void onSongVocalProgress(uint8_t pct, uint16_t elapsedDs, void *rawCtx) {
    SongStageProgressCtx *ctx = static_cast<SongStageProgressCtx *>(rawCtx);
    if (!ctx || s_abortAudio) return;
    s_songProgressPct = pct;
    s_songProgressDs = elapsedDs;
    while (ctx->nextStep < ctx->stepCount &&
           elapsedDs >= SONG_STEPS[ctx->stepStart + ctx->nextStep].cue_ds) {
        sendAppEvent(EVT_SONG_STAGE, static_cast<int8_t>(ctx->nextStep), 0);
        ctx->nextStep++;
    }
}

static void abortableDelayMs(uint32_t ms) {
    uint32_t elapsed = 0;
    while (elapsed < ms && !s_abortAudio) {
        uint32_t step = (ms - elapsed > 15) ? 15 : (ms - elapsed);
        vTaskDelay(pdMS_TO_TICKS(step));
        elapsed += step;
    }
}

static uint8_t sampleBatteryLevel() {
    uint32_t sum = 0;
    for (int i = 0; i < 4; i++) {
        sum += (uint32_t)analogReadMilliVolts(PIN_VBAT_ADC) * 2;
        delayMicroseconds(150);
    }
    uint32_t mv = sum / 4;
    if (mv < 2500 || mv > 5000) return 3; // USB sin bateria o lectura fuera de rango
    if (mv >= 3950) return 3;
    if (mv >= 3750) return 2;
    if (mv >= 3580) return 1;
    return 0; // Bateria baja (< 3.58V): pila vacia para avisar carga
}

static void enterDeepSleep(bool drawSleepMsg) {
    log_i("Entrando en Deep Sleep (drawSleepMsg=%d)...", drawSleepMsg);

    s_sleepRequested = true;
    s_abortAudio = true;
    audio.requestAbort();
    if (s_epdReadySem) xSemaphoreGive(s_epdReadySem);

    if (drawSleepMsg) {
        epd.drawSleepScreen();
        epd.displayFull();
        vTaskDelay(pdMS_TO_TICKS(1800));
    }
    // Siempre dejar fija la portada ilustrada al dormir (manual o por inactividad)
    // para que nunca parezca "congelado" en el ultimo animal.
    epd.drawCoverScreen();
    epd.displayFull();

    epd.sleep();
    audio.powerOff();

    // Esperar a que el usuario suelte PWR y BOOT antes de dormir para evitar re-wakeup inmediato
    uint32_t waitStart = millis();
    while ((digitalRead(PIN_BTN_PWR) == LOW || digitalRead(PIN_BTN_BOOT) == LOW) &&
           (millis() - waitStart) < 3000) {
        vTaskDelay(pdMS_TO_TICKS(20));
    }

    gpio_reset_pin((gpio_num_t)PIN_USER_LED);
    pinMode(PIN_USER_LED, OUTPUT);
    digitalWrite(PIN_USER_LED, HIGH); // LED apagado (active LOW)

    digitalWrite(PIN_EPD_PWR, EPD_PWR_OFF);
    digitalWrite(PIN_MAIN_PWR, MAIN_PWR_OFF);

    // Mantener pull-up RTC en BOOT (y PWR si esta HIGH) para despertar de forma confiable
    rtc_gpio_init((gpio_num_t)PIN_BTN_BOOT);
    rtc_gpio_set_direction((gpio_num_t)PIN_BTN_BOOT, RTC_GPIO_MODE_INPUT_ONLY);
    rtc_gpio_pullup_en((gpio_num_t)PIN_BTN_BOOT);
    rtc_gpio_pulldown_dis((gpio_num_t)PIN_BTN_BOOT);
    esp_sleep_enable_ext0_wakeup((gpio_num_t)PIN_BTN_BOOT, 0);

    if (digitalRead(PIN_BTN_PWR) == HIGH) {
        rtc_gpio_init((gpio_num_t)PIN_BTN_PWR);
        rtc_gpio_set_direction((gpio_num_t)PIN_BTN_PWR, RTC_GPIO_MODE_INPUT_ONLY);
        rtc_gpio_pullup_en((gpio_num_t)PIN_BTN_PWR);
        rtc_gpio_pulldown_dis((gpio_num_t)PIN_BTN_PWR);
        esp_sleep_enable_ext1_wakeup((1ULL << PIN_BTN_PWR), ESP_EXT1_WAKEUP_ANY_LOW);
    }

    esp_deep_sleep_start();
}

// ==============================================================================
// CORE 0: task_audio — Inicializa ES8311 y reproduce WAVs sin trabar UI/SPI
// ==============================================================================
static void taskAudio(void *pvParameters) {
    if (!audio.begin(98)) {
        log_e("Fallo inicializando AudioEs8311 en Core 0");
    }

    AudioCmd cmd;
    while (true) {
        if (xQueueReceive(s_audioQueue, &cmd, portMAX_DELAY) == pdTRUE) {
            if (!s_sleepRequested) {
                s_abortAudio = false;
                audio.clearAbort();
            }

            if (cmd.isModeSplash) {
                s_ledAudioActive = true;
                if (!s_abortAudio) {
                    if (cmd.mode == MODE_NUMBERS) {
                        audio.playAdpcmFile("/nums/modo_numeros.adp");
                    } else if (cmd.mode == MODE_SONGS) {
                        audio.playAdpcmFile("/songs/modo_canciones.adp");
                    } else {
                        const char *splashWav = (cmd.mode == MODE_ABC) ? "/abc/modo_abc.wav" : "/abc/modo_animales.wav";
                        audio.playWavFile(splashWav);
                    }
                }
                s_ledAudioActive = false;
                continue;
            }

            s_ledAudioActive = true;
            if (cmd.mode == MODE_SONGS) {
                if (cmd.itemIndex < SONG_COUNT && !s_abortAudio) {
                    const SongAsset &song = SONGS[cmd.itemIndex];
                    log_i("Reproduciendo Cancion %s (voz + letras sincronizadas)...", song.id);
                    audio.setVolume(88);
                    audio.beginSession();

                    s_songProgressPct = 0;
                    s_songProgressDs = 0;
                    sendAppEvent(EVT_SONG_STAGE, 0, 0);
                    SongStageProgressCtx progCtx = {song.step_start, song.step_count, 1};
                    audio.playMp3File(song.vocal_path, onSongVocalProgress, &progCtx);

                    audio.endSession();
                    audio.setVolume(98);
                }
            } else if (cmd.mode == MODE_NUMBERS) {
                if (cmd.itemIndex < NUM_COUNT && !s_abortAudio) {
                    uint8_t numVal = (uint8_t)(cmd.itemIndex + 1);
                    log_i("Reproduciendo Numero %u (conteo=%d)...", (unsigned)numVal, (int)cmd.spellLetters);
                    audio.beginSession();

                    auto playNumIdx = [](uint8_t idx) {
                        if (idx < NUM_COUNT && !s_abortAudio) {
                            char numPath[24];
                            snprintf(numPath, sizeof(numPath), "/nums/%u.adp", (unsigned)(idx + 1));
                            audio.playAdpcmFile(numPath);
                        }
                    };

                    if (!cmd.spellLetters || numVal == 1) {
                        playNumIdx(cmd.itemIndex);
                    } else if (numVal <= 10) {
                        for (uint8_t step = 1; step <= numVal && !s_abortAudio; step++) {
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_NUM_STEP, (int8_t)step, portMAX_DELAY);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                            if (s_abortAudio) break;
                            // Pausa breve de anticipacion pedagogica antes del total final (active recall)
                            if (step == numVal && numVal >= 3) {
                                abortableDelayMs(320);
                                if (s_abortAudio) break;
                            }
                            playNumIdx((uint8_t)(step - 1));
                            if (step < numVal && !s_abortAudio) {
                                abortableDelayMs(70);
                            }
                        }
                        if (!s_abortAudio) {
                            // Cierre celebratorio de cardinalidad: toda la coleccion activa (-2)
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_NUM_STEP, -2, portMAX_DELAY);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                        }
                    } else {
                        // 11..30: primero las decenas ("Diez" -> "Veinte" -> "Treinta") y luego las unidades sueltas
                        uint8_t tens = (uint8_t)(numVal / 10);
                        uint8_t units = (uint8_t)(numVal % 10);
                        for (uint8_t t = 1; t <= tens && !s_abortAudio; t++) {
                            uint8_t stepVal = (uint8_t)(t * 10);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_NUM_STEP, (int8_t)stepVal, portMAX_DELAY);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                            if (s_abortAudio) break;
                            playNumIdx((uint8_t)(stepVal - 1));
                            if ((t < tens || units > 0) && !s_abortAudio) {
                                abortableDelayMs(110);
                            }
                        }
                        for (uint8_t u = 1; u <= units && !s_abortAudio; u++) {
                            uint8_t stepVal = (uint8_t)(tens * 10 + u);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_NUM_STEP, (int8_t)stepVal, portMAX_DELAY);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                            if (s_abortAudio) break;
                            if (u == units && units >= 2) {
                                abortableDelayMs(320);
                                if (s_abortAudio) break;
                            }
                            playNumIdx((uint8_t)(stepVal - 1));
                            if (u < units && !s_abortAudio) {
                                abortableDelayMs(70);
                            }
                        }
                        if (!s_abortAudio) {
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_NUM_STEP, -2, portMAX_DELAY);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                        }
                    }

                    audio.endSession();
                }
            } else if (cmd.mode == MODE_ABC) {
                if (cmd.itemIndex < ABC_COUNT && !s_abortAudio) {
                    const AbcAsset &asset = ABC_ITEMS[cmd.itemIndex];
                    uint8_t slot = cmd.abcSlot;
                    if (slot >= ABC_SLOTS_PER_LETTER) slot = 0;
                    log_i("Reproduciendo ABC %s (slot %u/3)...", asset.id, (unsigned)(slot + 1));
                    audio.beginSession();

                    if (slot == 0) {
                        // Slot 0: frase natural completa "<Letra> de <Palabra>"
                        // (DISP_PARTIAL_SPRITE_B ya invirtio la letra y dejo Frame A; si !spellLetters, ya marco ► PALABRA ◄)
                        if (cmd.itemIndex < ABC_PHRASE_COUNT && !s_abortAudio) {
                            const AbcPhraseAsset &phrase = ABC_PHRASES[cmd.itemIndex];
                            if (phrase.adpcm_data != nullptr && phrase.adpcm_len > 0) {
                                audio.playAdpcmProgmem(phrase.adpcm_data, phrase.adpcm_len,
                                                       phrase.sample_count, ABC_PHRASE_SAMPLE_RATE);
                            }
                            audio.flushDma();
                        }

                        char namePath[32];
                        if (asset.name_audio) {
                            snprintf(namePath, sizeof(namePath), "%s", asset.name_audio);
                        } else {
                            snprintf(namePath, sizeof(namePath), "/names/%s.wav", asset.id);
                        }

                        // Sonido sincronizado con Frame B (letra vuelve a normal y el dibujo cobra vida)
                        if (cmd.itemIndex < ABC_SFX_COUNT && !s_abortAudio) {
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_ABC_PHASE, 1, portMAX_DELAY);
                            // 110 ms alinea el arranque del audio (~20 ms I2S) con el giro fisico del e-Ink (~120-150 ms)
                            abortableDelayMs(110);
                            if (!s_abortAudio) {
                                const AbcSfxAsset &sfx = ABC_SFX[cmd.itemIndex];
                                if (sfx.wav_path != nullptr && audio.fileExists(sfx.wav_path)) {
                                    audio.playWavFile(sfx.wav_path);
                                } else if (sfx.adpcm_data != nullptr && sfx.adpcm_len > 0) {
                                    audio.playAdpcmProgmem(sfx.adpcm_data, sfx.adpcm_len, sfx.sample_count, ABC_SFX_SAMPLE_RATE);
                                }
                                audio.flushDma();
                            }
                            if (!s_abortAudio && s_epdReadySem) {
                                xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(500));
                            }
                        }

                        // Volver dibujo a Frame A y deletrear letra por letra (si esta activado)
                        if (cmd.spellLetters && !s_abortAudio) {
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_ABC_PHASE, 0, portMAX_DELAY);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                            if (!s_abortAudio) {
                                abortableDelayMs(120);
                            }
                            for (uint8_t i = 0; i < asset.letter_count && !s_abortAudio; i++) {
                                char letterPath[32];
                                buildLetterWavPath(asset.letter_keys[i], letterPath, sizeof(letterPath));
                                if (!audio.fileExists(letterPath)) {
                                    log_w("Letra faltante, omitiendo: %s", letterPath);
                                    continue;
                                }
                                if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                                sendAppEvent(EVT_SPELL_LETTER, (int8_t)i, portMAX_DELAY);
                                if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                                if (s_abortAudio) break;

                                if (audio.playWavFile(letterPath) > 0 && !s_abortAudio) {
                                    abortableDelayMs(50);
                                }
                            }
                            if (!s_abortAudio) {
                                if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                                sendAppEvent(EVT_SPELL_LETTER, -2, portMAX_DELAY);
                                if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                                if (!s_abortAudio) {
                                    // Pausa pedagogica de sintesis: invita al nino a leer/anticipar la palabra completa
                                    abortableDelayMs(300);
                                    if (!s_abortAudio) audio.playWavFile(namePath);
                                }
                                if (!s_abortAudio) {
                                    if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                                    sendAppEvent(EVT_SPELL_LETTER, -1, portMAX_DELAY);
                                    if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                                }
                            }
                        }
                    } else {
                        // Slots 1 y 2: frase drenada + Frame B sincronizado con SFX (al terminar avanza al siguiente sin reproducir)
                        const AbcExtraItem &ex = ABC_EXTRA[cmd.itemIndex][slot - 1];
                        audio.playAdpcmFileSlice(ABC_EXTRA_PHRASE_PATH, ex.audio_off, ex.audio_len,
                                                 ex.audio_samples, ABC_EXTRA_PHRASE_RATE);
                        audio.flushDma();
                        if (!s_abortAudio) {
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_ABC_PHASE, (int8_t)(slot * 4 + 1), portMAX_DELAY);
                            abortableDelayMs(110);
                        }
                        if (!s_abortAudio) {
                            if (ex.sfx_kind == ABC_EXTRA_SFX_ANIMAL && ex.sfx_idx < ANIMAL_COUNT) {
                                const char *sp = ANIMALS[ex.sfx_idx].audio_path;
                                if (sp != nullptr && audio.fileExists(sp)) {
                                    audio.playWavFile(sp);
                                }
                            } else if (ex.sfx_kind == ABC_EXTRA_SFX_BASE && ex.sfx_idx < ABC_SFX_COUNT) {
                                const AbcSfxAsset &sfx = ABC_SFX[ex.sfx_idx];
                                if (sfx.wav_path != nullptr && audio.fileExists(sfx.wav_path)) {
                                    audio.playWavFile(sfx.wav_path);
                                } else if (sfx.adpcm_data != nullptr && sfx.adpcm_len > 0) {
                                    audio.playAdpcmProgmem(sfx.adpcm_data, sfx.adpcm_len,
                                                           sfx.sample_count, ABC_SFX_SAMPLE_RATE);
                                }
                            } else if (ex.sfx_kind == ABC_EXTRA_SFX_EXTRA && ex.sfx_idx < ABC_EXTRA_SFX_COUNT) {
                                const AbcExtraSfxAsset &esfx = ABC_EXTRA_SFX[ex.sfx_idx];
                                if (esfx.adpcm_data != nullptr && esfx.adpcm_len > 0) {
                                    audio.playAdpcmProgmem(esfx.adpcm_data, esfx.adpcm_len,
                                                           esfx.sample_count, ABC_EXTRA_SFX_SAMPLE_RATE);
                                }
                            }
                            audio.flushDma();
                        }
                        if (!s_abortAudio && s_epdReadySem) {
                            xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(500));
                        }
                    }

                    audio.endSession();
                }
            } else {
                if (cmd.itemIndex < ANIMAL_COUNT && !s_abortAudio) {
                    const AnimalAsset &asset = ANIMALS[cmd.itemIndex];
                    log_i("Reproduciendo %s...", asset.audio_path);
                    if (cmd.spellLetters) {
                        // Mantener el amplificador encendido desde el sonido inicial para que
                        // la primera letra no sufra el soft-start del NS4150B.
                        audio.beginSession();
                    }
                    audio.playWavFile(asset.audio_path);

                    if (cmd.spellLetters && !s_abortAudio) {
                        abortableDelayMs(220);
                        for (uint8_t i = 0; i < asset.letter_count && !s_abortAudio; i++) {
                            char letterPath[32];
                            buildLetterWavPath(asset.letter_keys[i], letterPath, sizeof(letterPath));
                            if (!audio.fileExists(letterPath)) {
                                log_w("Letra faltante, omitiendo: %s", letterPath);
                                continue;
                            }
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_SPELL_LETTER, (int8_t)i, portMAX_DELAY);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                            if (s_abortAudio) break;

                            if (audio.playWavFile(letterPath) > 0 && !s_abortAudio) {
                                abortableDelayMs(50);
                            }
                        }
                        if (!s_abortAudio) {
                            // Resaltar toda la palabra completa (-2) al decir el nombre entero
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                            sendAppEvent(EVT_SPELL_LETTER, -2, portMAX_DELAY);
                            if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                            if (!s_abortAudio) {
                                // Pausa pedagogica de sintesis: invita al nino a anticipar el nombre completo
                                abortableDelayMs(300);
                                if (!s_abortAudio) {
                                    char namePath[32];
                                    snprintf(namePath, sizeof(namePath), "/names/%s.wav", asset.id);
                                    audio.playWavFile(namePath);
                                }
                            }

                            // Limpiar resaltado y repetir el sonido del animal al terminar la palabra
                            if (!s_abortAudio) {
                                if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, 0);
                                sendAppEvent(EVT_SPELL_LETTER, -1, portMAX_DELAY);
                                if (s_epdReadySem) xSemaphoreTake(s_epdReadySem, pdMS_TO_TICKS(600));
                                if (!s_abortAudio) {
                                    abortableDelayMs(140);
                                    audio.playWavFile(asset.audio_path);
                                }
                            }
                        }
                        audio.endSession();
                    }
                }
            }
            s_ledAudioActive = false;
            if (!s_abortAudio) {
                sendAppEvent(EVT_AUDIO_DONE, -1, portMAX_DELAY);
            }
        }
    }
}

// ==============================================================================
// CORE 1: task_input — Lectura de botones PWR y BOOT con debounce 50 ms
// ==============================================================================
static void taskInput(void *pvParameters) {
    pinMode(PIN_BTN_BOOT, INPUT_PULLUP);
    pinMode(PIN_BTN_PWR, INPUT_PULLUP);

    DualButtonManager btnMgr;

    while (true) {
        uint32_t now = millis();
        bool rawPwr = (digitalRead(PIN_BTN_PWR) == LOW);
        bool rawBoot = (digitalRead(PIN_BTN_BOOT) == LOW);

        AppEventType evt = btnMgr.update(rawPwr, rawBoot, now);
        s_ledGestureHolding = btnMgr.isHoldingGesture(now);
        updateUserLed(now);
        if (evt != EVT_NONE) {
            sendAppEvent(evt);
        }

        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

// ==============================================================================
// CORE 1: task_display — Maquina de estados, framebuffer y refrescos EPD
// ==============================================================================
static void drawActiveModeScreen(AppMode m, uint8_t idx, uint8_t abcSlot = 0) {
    if (m == MODE_ABC) {
        epd.drawAbcScreen(idx, false, abcSlot);
    } else if (m == MODE_NUMBERS) {
        epd.drawNumScreen(idx, -1);
    } else if (m == MODE_SONGS) {
        epd.drawSongScreen(idx, 0, -1);
    } else {
        epd.drawAnimalScreen(idx, false);
    }
}

static void taskDisplay(void *pvParameters) {
    AppStateMachine fsm(ANIMAL_COUNT, ABC_COUNT, NUM_COUNT, SONG_COUNT);
    fsm.setInitialState(s_bootMode, s_bootAnimalIdx, s_bootAbcIdx, s_bootSpellMode, s_bootNumIdx, s_bootSongIdx);

    uint32_t lastActivityMs = millis();
    uint32_t lastBattCheckMs = millis();
    uint32_t animStartMs = 0;
    bool animTimerSent = false;
    uint8_t abcSlot = 0;
    uint8_t lastSongStage = 0xFF;
    int8_t activeSongAct = -1;
    int8_t lastHandledSongStep = -1;
    uint8_t activeActFrameIdx = 0;
    uint32_t lastSongFrameMs = 0;

    while (true) {
        AppEventMsg msg = {EVT_NONE, -1};
        if (xQueueReceive(s_eventQueue, &msg, pdMS_TO_TICKS(50)) == pdTRUE) {
            AppEventType evt = msg.type;
            if (evt == EVT_NEXT_ANIMAL || evt == EVT_PLAY_ANIMAL ||
                evt == EVT_TOGGLE_SPELL_MODE || evt == EVT_TOGGLE_MODE ||
                evt == EVT_POWER_OFF || evt == EVT_AUDIO_DONE) {
                lastActivityMs = millis();
            }

            if (evt == EVT_ABC_PHASE) {
                if (fsm.getState() == STATE_ANIMATING && fsm.getMode() == MODE_ABC) {
                    uint8_t phase = (uint8_t)msg.letterIdx;
                    uint8_t slot = phase / 4;
                    uint8_t sub = phase % 4;
                    if (slot > 2) slot = 0;
                    log_i("ABC_PHASE idx=%u slot=%u sub=%u", (unsigned)fsm.getCurrentAbc(), (unsigned)slot, (unsigned)sub);
                    epd.drawAbcZone2(fsm.getCurrentAbc(), sub == 2, sub == 1, slot);
                    if (sub >= 2) {
                        epd.drawAbcLetterHighlight(fsm.getCurrentAbc(), (sub == 2) ? -2 : -1, slot);
                        epd.displayPartialWindow(0, 22, EPD_WIDTH, EPD_HEIGHT - 22);
                    } else {
                        epd.displayPartialWindow(0, 22, EPD_WIDTH, 130);
                    }
                }
                if (s_epdReadySem) {
                    xSemaphoreGive(s_epdReadySem);
                }
                continue;
            }

            if (evt == EVT_NUM_STEP) {
                if (fsm.getState() == STATE_ANIMATING && fsm.getMode() == MODE_NUMBERS) {
                    epd.drawNumZone2(fsm.getCurrentNum(), msg.letterIdx);
                    epd.displayPartialWindow(0, 22, EPD_WIDTH, 132);
                }
                if (s_epdReadySem) {
                    xSemaphoreGive(s_epdReadySem);
                }
                continue;
            }

            if (evt == EVT_SONG_STAGE) {
                if (fsm.getState() == STATE_ANIMATING && fsm.getMode() == MODE_SONGS) {
                    uint8_t songIdx = fsm.getCurrentSong();
                    if (songIdx < SONG_COUNT) {
                        const SongAsset &song = SONGS[songIdx];
                        if (song.step_count > 0) {
                            uint8_t stepIdx = (msg.letterIdx < 0) ? 0 : (uint8_t)msg.letterIdx;
                            if (stepIdx >= song.step_count) stepIdx = (uint8_t)(song.step_count - 1);
                            const SongStep &step = SONG_STEPS[song.step_start + stepIdx];
                            lastHandledSongStep = static_cast<int8_t>(stepIdx);
                            if (song.act_count > 0) {
                                int8_t wantAct = findSongActForDs(song, s_songProgressDs);
                                epd.drawSongFooter(songIdx, static_cast<int8_t>(stepIdx));
                                if (wantAct >= 0 && wantAct != activeSongAct) {
                                    activeSongAct = wantAct;
                                    activeActFrameIdx = 0;
                                    const SongAct &act = SONG_ACTS[song.act_start + (uint8_t)activeSongAct];
                                    uint8_t firstFrame = (act.frame_seq_len > 0)
                                                             ? SONG_ACT_FRAMES[act.frame_seq_start]
                                                             : 0;
                                    epd.drawSongStage(songIdx, firstFrame);
                                    lastSongStage = firstFrame;
                                    if ((act.flags & SONG_ACT_FLAG_FULL_REFRESH) && activeSongAct > 0) {
                                        epd.displayFull();
                                    } else {
                                        // Al entrar al acto tambien cambia la letra: usar parcial normal para texto nitido
                                        epd.displayPartialWindow(0, SONG_STAGE_Y, EPD_WIDTH, EPD_HEIGHT - SONG_STAGE_Y);
                                    }
                                    lastSongFrameMs = millis();
                                } else {
                                    epd.displayPartialWindow(0, 146, EPD_WIDTH, EPD_HEIGHT - 146);
                                }
                            } else {
                                if (step.stage_idx != lastSongStage) {
                                    epd.drawSongStage(songIdx, step.stage_idx);
                                    epd.drawSongFooter(songIdx, static_cast<int8_t>(stepIdx));
                                    epd.displayPartialWindow(0, SONG_STAGE_Y, EPD_WIDTH, EPD_HEIGHT - SONG_STAGE_Y);
                                    lastSongStage = step.stage_idx;
                                } else {
                                    epd.drawSongFooter(songIdx, static_cast<int8_t>(stepIdx));
                                    epd.displayPartialWindow(0, 146, EPD_WIDTH, EPD_HEIGHT - 146);
                                }
                            }
                        }
                    }
                }
                continue;
            }

            if (evt == EVT_SPELL_LETTER) {
                if (fsm.getState() == STATE_ANIMATING) {
                    if (fsm.getMode() == MODE_ABC) {
                        epd.drawAbcLetterHighlight(fsm.getCurrentAbc(), msg.letterIdx);
                    } else {
                        epd.drawLetterHighlight(fsm.getCurrentAnimal(), msg.letterIdx);
                    }
                    epd.displayPartial();
                }
                if (s_epdReadySem) {
                    xSemaphoreGive(s_epdReadySem);
                }
                continue;
            }

            bool abortPlay = (evt == EVT_PLAY_ANIMAL && (fsm.getMode() == MODE_SONGS || fsm.getMode() == MODE_ABC));
            if ((evt == EVT_NEXT_ANIMAL || evt == EVT_TOGGLE_MODE || abortPlay) &&
                fsm.getState() == STATE_ANIMATING) {
                // Cancelar de inmediato el audio/deletreo/cancion en curso
                s_abortAudio = true;
                s_ledAudioActive = false;
                audio.requestAbort();
                if (s_epdReadySem) xSemaphoreGive(s_epdReadySem);
            }
            if (evt == EVT_NEXT_ANIMAL || evt == EVT_TOGGLE_MODE) {
                abcSlot = 0;
                lastSongStage = 0xFF;
                activeSongAct = -1;
                lastHandledSongStep = -1;
                activeActFrameIdx = 0;
                lastSongFrameMs = 0;
                s_songProgressPct = 0;
                s_songProgressDs = 0;
            }

            StepResult res = fsm.handleEvent(evt);
            const char *itemId = (res.mode == MODE_ABC)
                                     ? ((res.animalIndex < ABC_COUNT) ? ABC_ITEMS[res.animalIndex].id : "?")
                                     : ((res.mode == MODE_NUMBERS)
                                            ? "num"
                                            : ((res.mode == MODE_SONGS)
                                                   ? ((res.animalIndex < SONG_COUNT) ? SONGS[res.animalIndex].id : "?")
                                                   : ((res.animalIndex < ANIMAL_COUNT) ? ANIMALS[res.animalIndex].id : "?")));
            log_i("EVT=%u -> mode=%u item=%u (%s) action=%u",
                  (unsigned)evt, (unsigned)res.mode, (unsigned)res.animalIndex,
                  itemId, (unsigned)res.displayAction);

            if (res.triggerAudio) {
                // Confirmacion fisica inmediata (<15 ms) con el LED verde antes de abrir audio/MP3
                s_ledAudioActive = true;
                AudioCmd cmd = {res.mode, res.animalIndex, fsm.isSpellModeEnabled(), false, abcSlot};
                xQueueSend(s_audioQueue, &cmd, 0);
                animStartMs = millis();
                animTimerSent = false;
            }

            switch (res.displayAction) {
                case DISP_FULL_ANIMAL:
                    epd.setBatteryLevel(sampleBatteryLevel());
                    drawActiveModeScreen(res.mode, res.animalIndex, abcSlot);
                    epd.displayFull();
                    break;

                case DISP_PARTIAL_ANIMAL:
                    if ((millis() - lastBattCheckMs) >= 300000UL) {
                        lastBattCheckMs = millis();
                        epd.setBatteryLevel(sampleBatteryLevel());
                    }
                    drawActiveModeScreen(res.mode, res.animalIndex, abcSlot);
                    epd.displayPartial();
                    break;

                case DISP_PARTIAL_TOGGLE_SPELL:
                    epd.setSpellMode(fsm.isSpellModeEnabled());
                    savePersistedState(fsm.getMode(), fsm.getCurrentAnimal(), fsm.getCurrentAbc(),
                                       fsm.getCurrentNum(), fsm.getCurrentSong(), fsm.isSpellModeEnabled());
                    drawActiveModeScreen(res.mode, res.animalIndex, abcSlot);
                    epd.displayPartial();
                    break;

                case DISP_PARTIAL_SPRITE_B:
                    if (res.mode == MODE_ABC) {
                        // Tarjeta de letra invertida + dibujo del slot actual durante la frase
                        epd.drawAbcZone2(res.animalIndex, true, false, abcSlot);
                        if (abcSlot > 0 || !fsm.isSpellModeEnabled()) {
                            epd.drawAbcLetterHighlight(res.animalIndex, -2, abcSlot);
                        }
                        epd.displayPartialWindow(0, 22, EPD_WIDTH, EPD_HEIGHT - 22);
                    } else if (res.mode == MODE_NUMBERS) {
                        // En modo rapido (o numero 1), resaltar de inmediato todas las manzanas/canastas (-2).
                        // En conteo paso a paso (N>=2), EVT_NUM_STEP dibuja cada paso sincronizado con el audio.
                        if (!fsm.isSpellModeEnabled() || res.animalIndex == 0) {
                            epd.drawNumZone2(res.animalIndex, -2);
                            epd.displayPartialWindow(0, 22, EPD_WIDTH, 132);
                        }
                    } else if (res.mode == MODE_SONGS) {
                        // EVT_SONG_STAGE(0) dispara el refresco de parte 0 al iniciar el canto
                        lastSongStage = 0xFF;
                        activeSongAct = -1;
                        lastHandledSongStep = -1;
                        activeActFrameIdx = 0;
                        lastSongFrameMs = 0;
                        s_songProgressPct = 0;
                        s_songProgressDs = 0;
                    } else {
                        epd.drawAnimalSpriteOnly(res.animalIndex, true);
                        epd.displayPartialWindow(GFX_ZONE2_X, GFX_ZONE2_Y, GFX_ZONE2_W, GFX_ZONE2_H);
                    }
                    break;

                case DISP_PARTIAL_SPRITE_A:
                    if (res.mode == MODE_ABC) {
                        abcSlot = (uint8_t)((abcSlot + 1) % ABC_SLOTS_PER_LETTER);
                        epd.drawAbcZone2(res.animalIndex, false, false, abcSlot);
                        epd.drawAbcLetterHighlight(res.animalIndex, -1, abcSlot);
                        epd.displayPartialWindow(0, 22, EPD_WIDTH, EPD_HEIGHT - 22);
                    } else if (res.mode == MODE_NUMBERS) {
                        epd.drawNumZone2(res.animalIndex, -1);
                        epd.displayPartialWindow(0, 22, EPD_WIDTH, 132);
                    } else if (res.mode == MODE_SONGS) {
                        lastSongStage = 0xFF;
                        activeSongAct = -1;
                        lastHandledSongStep = -1;
                        activeActFrameIdx = 0;
                        lastSongFrameMs = 0;
                        s_songProgressPct = 0;
                        s_songProgressDs = 0;
                        epd.drawSongStage(res.animalIndex, 0);
                        epd.drawSongFooter(res.animalIndex, -1);
                        if (res.animalIndex < SONG_COUNT && SONGS[res.animalIndex].act_count > 0) {
                            // Limpiar carga DC acumulada tras canciones con rafagas de actos/ghosting
                            epd.displayFull();
                        } else {
                            epd.displayPartialWindow(0, SONG_STAGE_Y, EPD_WIDTH, EPD_HEIGHT - SONG_STAGE_Y);
                        }
                    } else {
                        epd.drawAnimalSpriteOnly(res.animalIndex, false);
                        epd.displayPartialWindow(GFX_ZONE2_X, GFX_ZONE2_Y, GFX_ZONE2_W, GFX_ZONE2_H);
                    }
                    break;

                case DISP_MODE_SPLASH_AND_FULL: {
                    savePersistedState(res.mode, fsm.getCurrentAnimal(), fsm.getCurrentAbc(),
                                       fsm.getCurrentNum(), fsm.getCurrentSong(), fsm.isSpellModeEnabled());
                    AudioCmd splashCmd = {res.mode, res.animalIndex, false, true, 0};
                    xQueueSend(s_audioQueue, &splashCmd, 0);
                    epd.drawModeSplash(res.mode);
                    epd.displayPartial();
                    vTaskDelay(pdMS_TO_TICKS(1050));
                    epd.setBatteryLevel(sampleBatteryLevel());
                    drawActiveModeScreen(res.mode, res.animalIndex, abcSlot);
                    epd.displayFull();
                    AppEventMsg junk;
                    while (xQueueReceive(s_eventQueue, &junk, 0) == pdTRUE) {
                        if (junk.type == EVT_POWER_OFF) {
                            savePersistedState(fsm.getMode(), fsm.getCurrentAnimal(), fsm.getCurrentAbc(),
                                               fsm.getCurrentNum(), fsm.getCurrentSong(), fsm.isSpellModeEnabled());
                            enterDeepSleep(true);
                        }
                    }
                    lastActivityMs = millis();
                    break;
                }

                case DISP_SLEEP_SCREEN:
                    savePersistedState(fsm.getMode(), fsm.getCurrentAnimal(), fsm.getCurrentAbc(),
                                       fsm.getCurrentNum(), fsm.getCurrentSong(), fsm.isSpellModeEnabled());
                    enterDeepSleep(true);
                    break;

                case DISP_DEEP_SLEEP_KEEP_SCREEN:
                    savePersistedState(fsm.getMode(), fsm.getCurrentAnimal(), fsm.getCurrentAbc(),
                                       fsm.getCurrentNum(), fsm.getCurrentSong(), fsm.isSpellModeEnabled());
                    enterDeepSleep(false);
                    break;

                case DISP_NONE:
                default:
                    break;
            }
        }

        // Animacion por actos/frames sincronizados para canciones con SONG_ACTS
        if (fsm.getState() == STATE_ANIMATING && fsm.getMode() == MODE_SONGS &&
            uxQueueMessagesWaiting(s_eventQueue) == 0) {
            uint8_t songIdx = fsm.getCurrentSong();
            if (songIdx < SONG_COUNT) {
                const SongAsset &song = SONGS[songIdx];
                if (song.act_count > 0) {
                    int8_t wantAct = findSongActForDs(song, s_songProgressDs);
                    if (wantAct >= 0 && wantAct != activeSongAct) {
                        const SongAct &act = SONG_ACTS[song.act_start + (uint8_t)wantAct];
                        int16_t nextStep = (int16_t)lastHandledSongStep + 1;
                        bool deferForStep = false;
                        if (nextStep >= 0 && nextStep < song.step_count) {
                            uint16_t stepDs = SONG_STEPS[song.step_start + (uint16_t)nextStep].cue_ds;
                            int32_t diff = (int32_t)stepDs - (int32_t)act.cue_ds;
                            if (diff >= -2 && diff <= 2 &&
                                (uint16_t)(s_songProgressDs + 2) >= stepDs &&
                                s_songProgressDs < (uint16_t)(stepDs + 3)) {
                                deferForStep = true;
                            }
                        }
                        if (!deferForStep) {
                            activeSongAct = wantAct;
                            activeActFrameIdx = 0;
                            uint8_t firstFrame = (act.frame_seq_len > 0)
                                                     ? SONG_ACT_FRAMES[act.frame_seq_start]
                                                     : 0;
                            epd.drawSongStage(songIdx, firstFrame);
                            lastSongStage = firstFrame;
                            if ((act.flags & SONG_ACT_FLAG_FULL_REFRESH) && activeSongAct > 0) {
                                epd.displayFull();
                            } else if (act.flags & SONG_ACT_FLAG_FAST_GHOST) {
                                epd.displayPartialFast();
                            } else {
                                epd.displayPartialWindow(0, SONG_STAGE_Y, EPD_WIDTH, SONG_STAGE_H);
                            }
                            lastSongFrameMs = millis();
                        }
                    } else if (activeSongAct >= 0) {
                        const SongAct &act = SONG_ACTS[song.act_start + (uint8_t)activeSongAct];
                        bool isOneShot = (act.flags & SONG_ACT_FLAG_ONESHOT) != 0;
                        bool canAdvance = (act.frame_seq_len > 1) &&
                                          (!isOneShot || (activeActFrameIdx + 1 < act.frame_seq_len));
                        if (canAdvance && (millis() - lastSongFrameMs) >= act.frame_interval_ms) {
                            activeActFrameIdx = isOneShot
                                                    ? (uint8_t)(activeActFrameIdx + 1)
                                                    : (uint8_t)((activeActFrameIdx + 1) % act.frame_seq_len);
                            uint8_t nextFrame = SONG_ACT_FRAMES[act.frame_seq_start + activeActFrameIdx];
                            if (nextFrame != lastSongStage) {
                                epd.drawSongStage(songIdx, nextFrame);
                                if (act.flags & SONG_ACT_FLAG_FAST_GHOST) {
                                    epd.displayPartialFast();
                                } else {
                                    epd.displayPartialWindow(0, SONG_STAGE_Y, EPD_WIDTH, SONG_STAGE_H);
                                }
                                lastSongStage = nextFrame;
                            }
                            lastSongFrameMs = millis();
                        }
                    }
                }
            }
        }

        // Control de duracion minima de Frame B (~700 ms)
        if (fsm.getState() == STATE_ANIMATING && !animTimerSent) {
            if ((millis() - animStartMs) >= ANIM_MIN_DURATION_MS) {
                if (sendAppEvent(EVT_ANIM_TIMER_DONE)) {
                    animTimerSent = true;
                }
            }
        }

        // Ahorro de energia: 3 minutos de inactividad -> Deep Sleep (omitir si hay host USB conectado)
        if (fsm.getState() == STATE_IDLE && (millis() - lastActivityMs) >= INACTIVITY_TIMEOUT_MS) {
            if (isUsbHostConnected()) {
                log_i("Host USB activo: se evita auto-sleep por inactividad");
                lastActivityMs = millis();
            } else {
                sendAppEvent(EVT_INACTIVITY_TIMEOUT);
            }
        }
    }
}

void setup() {
    rtc_gpio_deinit((gpio_num_t)PIN_BTN_BOOT);
    rtc_gpio_deinit((gpio_num_t)PIN_BTN_PWR);

    // 1. Retener energia de bateria/perifericos y configurar LED verde onboard (active LOW)
    pinMode(PIN_MAIN_PWR, OUTPUT);
    digitalWrite(PIN_MAIN_PWR, MAIN_PWR_ON);
    gpio_reset_pin((gpio_num_t)PIN_USER_LED);
    pinMode(PIN_USER_LED, OUTPUT);
    setUserLed(false);

    Serial.begin(115200);
    delay(150);

    log_i("=== Libro de Animales Interactivo (ESP32-S3-ePaper-1.54) ===");

    // 2. Montar LittleFS (y SD opcional)
    if (!LittleFS.begin(true)) {
        log_e("Error montando LittleFS!");
    } else {
        log_i("LittleFS montado correctamente");
    }

#ifdef ENABLE_SD_FALLBACK
    SPIClass sdSpi(HSPI);
    sdSpi.begin(PIN_SD_SCK, PIN_SD_MISO, PIN_SD_MOSI, PIN_SD_CS);
    if (SD.begin(PIN_SD_CS, sdSpi)) {
        log_i("Tarjeta TF/SD montada como fallback");
    }
#endif

    // 3. Restaurar estado guardado e inicializar pantalla e-Paper con 1 Refresco Completo
    loadSavedState(s_bootMode, s_bootAnimalIdx, s_bootAbcIdx, s_bootNumIdx, s_bootSongIdx, s_bootSpellMode);
    pinMode(PIN_VBAT_ADC, INPUT);
    if (!epd.begin()) {
        log_e("Fallo inicializando EpdDriver!");
    } else {
        uint8_t battLvl = sampleBatteryLevel();
        epd.setBatteryLevel(battLvl);
        epd.setSpellMode(s_bootSpellMode);
        if (battLvl == 0) {
            // Aviso amigable de bateria baja al despertar (3 destellos LED + icono de carga)
            for (int b = 0; b < 3; b++) {
                setUserLed(true);
                delay(120);
                setUserLed(false);
                delay(120);
            }
            epd.drawLowBatteryScreen();
            epd.displayFull();
            delay(1600);
        }
        uint8_t idx = (s_bootMode == MODE_ABC)
                          ? s_bootAbcIdx
                          : ((s_bootMode == MODE_NUMBERS)
                                 ? s_bootNumIdx
                                 : ((s_bootMode == MODE_SONGS) ? s_bootSongIdx : s_bootAnimalIdx));
        drawActiveModeScreen(s_bootMode, idx);
        epd.displayFull();
    }

    // 4. Crear colas, semaforo de sync y tareas Dual-Core FreeRTOS
    s_eventQueue = xQueueCreate(24, sizeof(AppEventMsg));
    s_audioQueue = xQueueCreate(4, sizeof(AudioCmd));
    s_epdReadySem = xSemaphoreCreateBinary();

    xTaskCreatePinnedToCore(taskAudio, "task_audio", 28672, nullptr, 2, nullptr, 0);
    xTaskCreatePinnedToCore(taskInput, "task_input", 3072, nullptr, 3, nullptr, 1);
    xTaskCreatePinnedToCore(taskDisplay, "task_display", 6144, nullptr, 2, nullptr, 1);
}

void loop() {
    // Todas las operaciones corren en las tareas FreeRTOS
    vTaskDelay(pdMS_TO_TICKS(1000));
}
