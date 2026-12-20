#ifndef APP_STATE_H
#define APP_STATE_H

#include <stdint.h>

#define INACTIVITY_TIMEOUT_MS   180000UL  // 3 minutos
#define ANIM_MIN_DURATION_MS    700UL     // Duracion minima Frame B
#define FULL_REFRESH_INTERVAL   6         // 1 Full Refresh cada 6 cambios

enum AppMode : uint8_t {
    MODE_ANIMALS = 0,
    MODE_ABC     = 1,
    MODE_NUMBERS = 2,
    MODE_SONGS   = 3
};

enum AppState : uint8_t {
    STATE_IDLE = 0,
    STATE_ANIMATING,
    STATE_SWITCHING,
    STATE_SLEEP
};

enum AppEventType : uint8_t {
    EVT_NONE = 0,
    EVT_NEXT_ANIMAL,
    EVT_PLAY_ANIMAL,
    EVT_TOGGLE_SPELL_MODE,
    EVT_TOGGLE_MODE,
    EVT_ABC_PHASE,
    EVT_NUM_STEP,
    EVT_SONG_STAGE,
    EVT_SPELL_LETTER,
    EVT_AUDIO_DONE,
    EVT_ANIM_TIMER_DONE,
    EVT_POWER_OFF,
    EVT_INACTIVITY_TIMEOUT
};

enum DisplayAction : uint8_t {
    DISP_NONE = 0,
    DISP_FULL_ANIMAL,            // Refresco completo del elemento actual (Frame A)
    DISP_PARTIAL_ANIMAL,         // Refresco parcial de toda la pantalla (Frame A)
    DISP_PARTIAL_TOGGLE_SPELL,   // Actualiza icono [A] / [A/] en Zona 1
    DISP_PARTIAL_SPRITE_B,       // Refresco parcial solo Zona 2 (Frame B + audio)
    DISP_PARTIAL_SPRITE_A,       // Refresco parcial solo Zona 2 (vuelta a Frame A)
    DISP_MODE_SPLASH_AND_FULL,   // Splash de cambio de modo + refresco completo del nuevo modo
    DISP_SLEEP_SCREEN,           // Pantalla "¡HASTA PRONTO!" + Deep Sleep
    DISP_DEEP_SLEEP_KEEP_SCREEN  // Deep Sleep manteniendo pantalla/portada
};

struct StepResult {
    DisplayAction displayAction;
    bool triggerAudio;
    AppMode mode;
    uint8_t animalIndex;
    bool enterDeepSleep;
};

/**
 * Maquina de estados pura del Libro Interactivo (sin dependencias FreeRTOS/Arduino).
 * Soporta Modo Animales y Modo Abecedario con pruebas unitarias en host.
 */
class AppStateMachine {
public:
    explicit AppStateMachine(uint8_t totalAnimals = 24, uint8_t totalAbc = 27,
                             uint8_t totalNums = 30, uint8_t totalSongs = 8);

    AppState getState() const { return state; }
    AppMode getMode() const { return mode; }
    uint8_t getCurrentAnimal() const { return currentAnimal; }
    uint8_t getCurrentAbc() const { return currentAbc; }
    uint8_t getCurrentNum() const { return currentNum; }
    uint8_t getCurrentSong() const { return currentSong; }
    uint8_t getCurrentIndex() const {
        if (mode == MODE_ABC) return currentAbc;
        if (mode == MODE_NUMBERS) return currentNum;
        if (mode == MODE_SONGS) return currentSong;
        return currentAnimal;
    }
    uint8_t getPartialRefreshCount() const { return partialRefreshCount; }
    bool isSpellModeEnabled() const { return spellMode; }

    void setInitialState(AppMode m, uint8_t animalIdx, uint8_t abcIdx, bool spell,
                         uint8_t numIdx = 0, uint8_t songIdx = 0);
    StepResult handleEvent(AppEventType evt);

private:
    uint8_t animalCount;
    uint8_t abcCount;
    uint8_t numCount;
    uint8_t songCount;
    AppMode mode;
    AppState state;
    uint8_t currentAnimal;
    uint8_t currentAbc;
    uint8_t currentNum;
    uint8_t currentSong;
    uint8_t partialRefreshCount;
    bool spellMode;
    bool audioDone;
    bool timerDone;

    StepResult finishAnimationIfReady();
};

#endif // APP_STATE_H
