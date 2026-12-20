#include "app_state.h"

AppStateMachine::AppStateMachine(uint8_t totalAnimals, uint8_t totalAbc, uint8_t totalNums, uint8_t totalSongs)
    : animalCount(totalAnimals == 0 ? 1 : totalAnimals),
      abcCount(totalAbc == 0 ? 1 : totalAbc),
      numCount(totalNums == 0 ? 1 : totalNums),
      songCount(totalSongs == 0 ? 1 : totalSongs),
      mode(MODE_ANIMALS),
      state(STATE_IDLE),
      currentAnimal(0),
      currentAbc(0),
      currentNum(0),
      currentSong(0),
      partialRefreshCount(0),
      spellMode(true),
      audioDone(false),
      timerDone(false) {}

void AppStateMachine::setInitialState(AppMode m, uint8_t animalIdx, uint8_t abcIdx, bool spell,
                                      uint8_t numIdx, uint8_t songIdx) {
    if (m == MODE_ABC) {
        mode = MODE_ABC;
    } else if (m == MODE_NUMBERS) {
        mode = MODE_NUMBERS;
    } else if (m == MODE_SONGS) {
        mode = MODE_SONGS;
    } else {
        mode = MODE_ANIMALS;
    }
    currentAnimal = (uint8_t)(animalIdx % animalCount);
    currentAbc = (uint8_t)(abcIdx % abcCount);
    currentNum = (uint8_t)(numIdx % numCount);
    currentSong = (uint8_t)(songIdx % songCount);
    spellMode = spell;
    partialRefreshCount = 0;
    audioDone = false;
    timerDone = false;
    state = STATE_IDLE;
}

StepResult AppStateMachine::finishAnimationIfReady() {
    StepResult res = {DISP_NONE, false, mode, getCurrentIndex(), false};
    if (state == STATE_ANIMATING && audioDone && timerDone) {
        state = STATE_IDLE;
        res.displayAction = DISP_PARTIAL_SPRITE_A;
    }
    return res;
}

StepResult AppStateMachine::handleEvent(AppEventType evt) {
    StepResult res = {DISP_NONE, false, mode, getCurrentIndex(), false};

    if (state == STATE_SLEEP) {
        return res;
    }

    switch (evt) {
        case EVT_NEXT_ANIMAL:
            // Si estaba animando/sonando, cancelar y pasar directo al siguiente elemento
            if (state == STATE_SWITCHING) {
                return res;
            }
            audioDone = false;
            timerDone = false;
            state = STATE_SWITCHING;
            if (mode == MODE_ABC) {
                currentAbc = (uint8_t)((currentAbc + 1) % abcCount);
            } else if (mode == MODE_NUMBERS) {
                currentNum = (uint8_t)((currentNum + 1) % numCount);
            } else if (mode == MODE_SONGS) {
                currentSong = (uint8_t)((currentSong + 1) % songCount);
            } else {
                currentAnimal = (uint8_t)((currentAnimal + 1) % animalCount);
            }
            partialRefreshCount++;
            res.mode = mode;
            res.animalIndex = getCurrentIndex();
            if (partialRefreshCount >= FULL_REFRESH_INTERVAL) {
                partialRefreshCount = 0;
                res.displayAction = DISP_FULL_ANIMAL;
            } else {
                res.displayAction = DISP_PARTIAL_ANIMAL;
            }
            // En nuestra arquitectura el refresco de cambio es sincrono en task_display
            state = STATE_IDLE;
            return res;

        case EVT_PLAY_ANIMAL:
            // En Modo Canciones y Abecedario, pulsar BOOT mientras suena detiene y avanza/regresa a reposo
            if (state == STATE_ANIMATING && (mode == MODE_SONGS || mode == MODE_ABC)) {
                state = STATE_IDLE;
                audioDone = false;
                timerDone = false;
                res.displayAction = DISP_PARTIAL_SPRITE_A;
                res.mode = mode;
                res.animalIndex = getCurrentIndex();
                return res;
            }
            // En el resto de modos, ignorar entradas repetidas de BOOT mientras anima/suena
            if (state != STATE_IDLE) {
                return res;
            }
            state = STATE_ANIMATING;
            audioDone = false;
            timerDone = false;
            res.displayAction = DISP_PARTIAL_SPRITE_B;
            res.triggerAudio = true;
            res.mode = mode;
            res.animalIndex = getCurrentIndex();
            return res;

        case EVT_TOGGLE_SPELL_MODE:
            if (state != STATE_IDLE) {
                return res;
            }
            spellMode = !spellMode;
            res.displayAction = DISP_PARTIAL_TOGGLE_SPELL;
            res.mode = mode;
            res.animalIndex = getCurrentIndex();
            return res;

        case EVT_TOGGLE_MODE:
            if (state != STATE_IDLE && state != STATE_ANIMATING) {
                return res;
            }
            audioDone = false;
            timerDone = false;
            partialRefreshCount = 0;
            state = STATE_IDLE;
            if (mode == MODE_ANIMALS) {
                mode = MODE_ABC;
            } else if (mode == MODE_ABC) {
                mode = MODE_NUMBERS;
            } else if (mode == MODE_NUMBERS) {
                mode = MODE_SONGS;
            } else {
                mode = MODE_ANIMALS;
            }
            res.displayAction = DISP_MODE_SPLASH_AND_FULL;
            res.mode = mode;
            res.animalIndex = getCurrentIndex();
            return res;

        case EVT_AUDIO_DONE:
            if (state == STATE_ANIMATING) {
                audioDone = true;
                return finishAnimationIfReady();
            }
            return res;

        case EVT_ANIM_TIMER_DONE:
            if (state == STATE_ANIMATING) {
                timerDone = true;
                return finishAnimationIfReady();
            }
            return res;

        case EVT_POWER_OFF:
            state = STATE_SLEEP;
            res.displayAction = DISP_SLEEP_SCREEN;
            res.enterDeepSleep = true;
            return res;

        case EVT_INACTIVITY_TIMEOUT:
            if (state == STATE_IDLE) {
                state = STATE_SLEEP;
                res.displayAction = DISP_DEEP_SLEEP_KEEP_SCREEN;
                res.enterDeepSleep = true;
            }
            return res;

        case EVT_NONE:
        default:
            return res;
    }
}
