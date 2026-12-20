#include <cassert>
#include <iostream>

#include "app_state.h"
#include "input_manager.h"
#include "ota_manager.h"

static void test_circular_navigation_and_full_refresh_every_6() {
    AppStateMachine fsm(8, 27);
    assert(fsm.getMode() == MODE_ANIMALS);
    assert(fsm.getCurrentAnimal() == 0);
    assert(fsm.getCurrentIndex() == 0);

    // Primeros 5 cambios -> refresco parcial
    for (int i = 1; i <= 5; i++) {
        StepResult r = fsm.handleEvent(EVT_NEXT_ANIMAL);
        assert(r.displayAction == DISP_PARTIAL_ANIMAL);
        assert(r.mode == MODE_ANIMALS);
        assert(r.animalIndex == (uint8_t)i);
        assert(fsm.getPartialRefreshCount() == (uint8_t)i);

        // Verificar que al reproducir sonido en ese animal, coincide el indice
        StepResult play = fsm.handleEvent(EVT_PLAY_ANIMAL);
        assert(play.triggerAudio == true);
        assert(play.mode == MODE_ANIMALS);
        assert(play.animalIndex == (uint8_t)i);
        assert(play.displayAction == DISP_PARTIAL_SPRITE_B);

        // Finalizar animacion
        fsm.handleEvent(EVT_ANIM_TIMER_DONE);
        StepResult done = fsm.handleEvent(EVT_AUDIO_DONE);
        assert(done.displayAction == DISP_PARTIAL_SPRITE_A);
        assert(done.mode == MODE_ANIMALS);
        assert(done.animalIndex == (uint8_t)i);
    }

    // 6to cambio -> refresco completo automatico y reset del contador
    StepResult r6 = fsm.handleEvent(EVT_NEXT_ANIMAL);
    assert(r6.displayAction == DISP_FULL_ANIMAL);
    assert(r6.animalIndex == 6);
    assert(fsm.getPartialRefreshCount() == 0);

    // Ciclo circular (7 -> 0)
    fsm.handleEvent(EVT_NEXT_ANIMAL);
    StepResult rWrap = fsm.handleEvent(EVT_NEXT_ANIMAL);
    assert(rWrap.animalIndex == 0);
}

static void test_animation_spell_toggle_and_next_cancels() {
    AppStateMachine fsm(8, 27);

    // Por defecto el deletreo esta activado (spellMode = true); toggle con BOOT largo
    assert(fsm.isSpellModeEnabled() == true);
    StepResult togOff = fsm.handleEvent(EVT_TOGGLE_SPELL_MODE);
    assert(togOff.displayAction == DISP_PARTIAL_TOGGLE_SPELL);
    assert(fsm.isSpellModeEnabled() == false);
    StepResult togOn = fsm.handleEvent(EVT_TOGGLE_SPELL_MODE);
    assert(togOn.displayAction == DISP_PARTIAL_TOGGLE_SPELL);
    assert(fsm.isSpellModeEnabled() == true);

    // Pulsar BOOT inicia animacion + audio
    StepResult start = fsm.handleEvent(EVT_PLAY_ANIMAL);
    assert(fsm.getState() == STATE_ANIMATING);
    assert(start.displayAction == DISP_PARTIAL_SPRITE_B);
    assert(start.triggerAudio == true);

    // Pulsaciones repetidas de BOOT durante animacion deben ignorarse
    StepResult spamBoot = fsm.handleEvent(EVT_PLAY_ANIMAL);
    assert(spamBoot.displayAction == DISP_NONE);
    assert(spamBoot.triggerAudio == false);

    // Toggle de deletreo durante animacion tambien se ignora
    StepResult spamSpell = fsm.handleEvent(EVT_TOGGLE_SPELL_MODE);
    assert(spamSpell.displayAction == DISP_NONE);

    // Solo vuelve a Frame A cuando terminan tanto el timer como el audio
    StepResult r1 = fsm.handleEvent(EVT_ANIM_TIMER_DONE);
    assert(r1.displayAction == DISP_NONE);
    assert(fsm.getState() == STATE_ANIMATING);

    StepResult r2 = fsm.handleEvent(EVT_AUDIO_DONE);
    assert(r2.displayAction == DISP_PARTIAL_SPRITE_A);
    assert(fsm.getState() == STATE_IDLE);

    // EVT_NEXT_ANIMAL durante STATE_ANIMATING cancela inmediatamente y avanza al siguiente
    StepResult start2 = fsm.handleEvent(EVT_PLAY_ANIMAL);
    assert(start2.displayAction == DISP_PARTIAL_SPRITE_B);
    assert(fsm.getState() == STATE_ANIMATING);

    StepResult cancelNext = fsm.handleEvent(EVT_NEXT_ANIMAL);
    assert(cancelNext.displayAction == DISP_PARTIAL_ANIMAL);
    assert(cancelNext.animalIndex == 1);
    assert(fsm.getState() == STATE_IDLE);
    // Eventos rezagados de la animacion abortada ya no deben disparar DISP_PARTIAL_SPRITE_A
    assert(fsm.handleEvent(EVT_AUDIO_DONE).displayAction == DISP_NONE);
}

static void test_abc_mode_toggle_independent_indices_and_27_wrap() {
    AppStateMachine fsm(24, 27);

    // Avanzar en animales hasta indice 3
    fsm.handleEvent(EVT_NEXT_ANIMAL); // 1
    fsm.handleEvent(EVT_NEXT_ANIMAL); // 2
    fsm.handleEvent(EVT_NEXT_ANIMAL); // 3
    assert(fsm.getCurrentAnimal() == 3);
    assert(fsm.getPartialRefreshCount() == 3);

    // Cambiar a Modo ABC desde STATE_IDLE
    StepResult toAbc = fsm.handleEvent(EVT_TOGGLE_MODE);
    assert(toAbc.displayAction == DISP_MODE_SPLASH_AND_FULL);
    assert(toAbc.mode == MODE_ABC);
    assert(toAbc.animalIndex == 0);
    assert(fsm.getMode() == MODE_ABC);
    assert(fsm.getCurrentAbc() == 0);
    assert(fsm.getCurrentAnimal() == 3);
    assert(fsm.getPartialRefreshCount() == 0);
    assert(fsm.isSpellModeEnabled() == true);

    // Compartir spellMode entre modos
    fsm.handleEvent(EVT_TOGGLE_SPELL_MODE);
    assert(fsm.isSpellModeEnabled() == false);

    // Recorrer las 27 letras en circulo (0 -> 26 -> 0) con full refresh cada 6
    for (int i = 1; i <= 26; i++) {
        StepResult step = fsm.handleEvent(EVT_NEXT_ANIMAL);
        assert(step.mode == MODE_ABC);
        assert(step.animalIndex == (uint8_t)i);
        if ((i % FULL_REFRESH_INTERVAL) == 0) {
            assert(step.displayAction == DISP_FULL_ANIMAL);
        } else {
            assert(step.displayAction == DISP_PARTIAL_ANIMAL);
        }
    }
    assert(fsm.getCurrentAbc() == 26);

    StepResult wrapAbc = fsm.handleEvent(EVT_NEXT_ANIMAL);
    assert(wrapAbc.mode == MODE_ABC);
    assert(wrapAbc.animalIndex == 0);
    assert(fsm.getCurrentAbc() == 0);

    // Dejar ABC en indice 5 y reproducir
    for (int i = 0; i < 5; i++) {
        fsm.handleEvent(EVT_NEXT_ANIMAL);
    }
    assert(fsm.getCurrentAbc() == 5);
    StepResult playAbc = fsm.handleEvent(EVT_PLAY_ANIMAL);
    assert(playAbc.displayAction == DISP_PARTIAL_SPRITE_B);
    assert(playAbc.triggerAudio == true);
    assert(playAbc.mode == MODE_ABC);
    assert(playAbc.animalIndex == 5);
    assert(fsm.getState() == STATE_ANIMATING);

    // EVT_TOGGLE_MODE mientras anima debe cancelar animacion y pasar a MODE_NUMBERS
    StepResult toNums = fsm.handleEvent(EVT_TOGGLE_MODE);
    assert(toNums.displayAction == DISP_MODE_SPLASH_AND_FULL);
    assert(toNums.mode == MODE_NUMBERS);
    assert(toNums.animalIndex == 0);
    assert(fsm.getState() == STATE_IDLE);
    assert(fsm.getMode() == MODE_NUMBERS);
    assert(fsm.getCurrentAnimal() == 3);
    assert(fsm.getCurrentAbc() == 5);
    assert(fsm.getCurrentNum() == 0);
    assert(fsm.isSpellModeEnabled() == false); // Conserva spellMode compartido

    // Recorrer los 30 numeros en circulo (0 -> 29 -> 0)
    for (int i = 1; i <= 29; i++) {
        StepResult step = fsm.handleEvent(EVT_NEXT_ANIMAL);
        assert(step.mode == MODE_NUMBERS);
        assert(step.animalIndex == (uint8_t)i);
    }
    assert(fsm.getCurrentNum() == 29);
    StepResult wrapNum = fsm.handleEvent(EVT_NEXT_ANIMAL);
    assert(wrapNum.mode == MODE_NUMBERS);
    assert(wrapNum.animalIndex == 0);
    fsm.handleEvent(EVT_NEXT_ANIMAL); // dejar en indice 1 (numero 2)
    assert(fsm.getCurrentNum() == 1);

    // Otro EVT_TOGGLE_MODE pasa a MODE_SONGS
    StepResult toSongs = fsm.handleEvent(EVT_TOGGLE_MODE);
    assert(toSongs.displayAction == DISP_MODE_SPLASH_AND_FULL);
    assert(toSongs.mode == MODE_SONGS);
    assert(toSongs.animalIndex == 0);
    assert(fsm.getState() == STATE_IDLE);
    assert(fsm.getMode() == MODE_SONGS);

    // Navegar las 8 canciones en circulo (0..7 -> 0) y probar Play + Stop con BOOT
    for (int i = 1; i <= 7; i++) {
        StepResult step = fsm.handleEvent(EVT_NEXT_ANIMAL);
        assert(step.mode == MODE_SONGS);
        assert(step.animalIndex == (uint8_t)i);
    }
    StepResult wrapSong = fsm.handleEvent(EVT_NEXT_ANIMAL);
    assert(wrapSong.mode == MODE_SONGS);
    assert(wrapSong.animalIndex == 0);

    StepResult playSong = fsm.handleEvent(EVT_PLAY_ANIMAL);
    assert(playSong.triggerAudio == true);
    assert(playSong.displayAction == DISP_PARTIAL_SPRITE_B);
    assert(fsm.getState() == STATE_ANIMATING);

    // En MODE_SONGS, volver a pulsar BOOT detiene la cancion y vuelve a reposo
    StepResult stopSong = fsm.handleEvent(EVT_PLAY_ANIMAL);
    assert(stopSong.triggerAudio == false);
    assert(stopSong.displayAction == DISP_PARTIAL_SPRITE_A);
    assert(fsm.getState() == STATE_IDLE);

    // Otro EVT_TOGGLE_MODE vuelve a MODE_ANIMALS conservando indice 3
    StepResult toAnimals = fsm.handleEvent(EVT_TOGGLE_MODE);
    assert(toAnimals.displayAction == DISP_MODE_SPLASH_AND_FULL);
    assert(toAnimals.mode == MODE_ANIMALS);
    assert(toAnimals.animalIndex == 3);
    assert(fsm.getState() == STATE_IDLE);
    assert(fsm.getMode() == MODE_ANIMALS);
    assert(fsm.getCurrentAnimal() == 3);
    assert(fsm.getCurrentAbc() == 5);
    assert(fsm.getCurrentNum() == 1);
    assert(fsm.getCurrentSong() == 0);
    assert(fsm.isSpellModeEnabled() == false);

    // Verificar setInitialState con numIdx y songIdx
    fsm.setInitialState(MODE_SONGS, 12, 26, true, 14, 2);
    assert(fsm.getMode() == MODE_SONGS);
    assert(fsm.getCurrentAnimal() == 12);
    assert(fsm.getCurrentAbc() == 26);
    assert(fsm.getCurrentNum() == 14);
    assert(fsm.getCurrentSong() == 2);
    assert(fsm.getCurrentIndex() == 2);
    assert(fsm.isSpellModeEnabled() == true);
}

static void test_power_off_and_inactivity_sleep() {
    AppStateMachine fsm1(8, 27);
    StepResult off = fsm1.handleEvent(EVT_POWER_OFF);
    assert(fsm1.getState() == STATE_SLEEP);
    assert(off.displayAction == DISP_SLEEP_SCREEN);
    assert(off.enterDeepSleep == true);
    assert(fsm1.handleEvent(EVT_TOGGLE_MODE).displayAction == DISP_NONE);

    AppStateMachine fsm2(8, 27);
    StepResult idleTimeout = fsm2.handleEvent(EVT_INACTIVITY_TIMEOUT);
    assert(fsm2.getState() == STATE_SLEEP);
    assert(idleTimeout.displayAction == DISP_DEEP_SLEEP_KEEP_SCREEN);
    assert(idleTimeout.enterDeepSleep == true);
}

static void test_button_debouncer_short_vs_long() {
    ButtonDebouncer pwr(true);

    // Rebote menor a 50 ms no dispara nada
    assert(pwr.update(true, 10, true) == EVT_NONE);
    assert(pwr.update(true, 40, true) == EVT_NONE);

    // Presion estable a los 60 ms
    assert(pwr.update(true, 60, true) == EVT_NONE);
    // Suelta a los 400 ms (< 1500 ms) -> pulsacion corta
    assert(pwr.update(false, 400, true) == EVT_NONE); // debounce de soltado
    assert(pwr.update(false, 460, true) == EVT_NEXT_ANIMAL);

    // Pulsacion larga >= 3000 ms
    assert(pwr.update(true, 1000, true) == EVT_NONE);
    assert(pwr.update(true, 1060, true) == EVT_NONE);
    assert(pwr.update(true, 4059, true) == EVT_NONE);
    assert(pwr.update(true, 4060, true) == EVT_POWER_OFF);
    // Soltar despues de long press no debe disparar EVT_NEXT_ANIMAL
    assert(pwr.update(false, 4200, true) == EVT_NONE);
    assert(pwr.update(false, 4260, true) == EVT_NONE);
}

static void test_dual_button_manager_chord_and_single() {
    DualButtonManager mgr;

    // 1. Pulsacion simple PWR corto -> EVT_NEXT_ANIMAL
    assert(mgr.update(true, false, 0) == EVT_NONE);
    assert(mgr.update(true, false, 60) == EVT_NONE);
    assert(mgr.update(false, false, 200) == EVT_NONE);
    assert(mgr.update(false, false, 260) == EVT_NEXT_ANIMAL);

    // 2. Pulsacion simple BOOT corto -> EVT_PLAY_ANIMAL
    assert(mgr.update(false, true, 500) == EVT_NONE);
    assert(mgr.update(false, true, 560) == EVT_NONE);
    assert(mgr.update(false, false, 700) == EVT_NONE);
    assert(mgr.update(false, false, 760) == EVT_PLAY_ANIMAL);

    // 3. Chord exitoso (900 ms) con liberacion escalonada (>3000 ms sin falsos eventos)
    assert(mgr.update(true, false, 1000) == EVT_NONE);
    assert(mgr.update(true, false, 1060) == EVT_NONE); // PWR estable en 1060
    assert(mgr.update(true, true, 1200) == EVT_NONE);
    assert(mgr.update(true, true, 1260) == EVT_NONE);  // BOOT estable en 1260 (delta 200ms <= 400ms) -> chordStart=1260
    assert(mgr.update(true, true, 2150) == EVT_NONE);  // 890ms < 900ms
    assert(mgr.update(true, true, 2160) == EVT_TOGGLE_MODE); // Exacto a 900ms
    // Seguir sosteniendo ambos no debe re-emitir ni disparar PWR_LONG / BOOT_LONG
    assert(mgr.update(true, true, 2500) == EVT_NONE);
    // Soltar PWR primero (staggered release)
    assert(mgr.update(false, true, 2600) == EVT_NONE);
    assert(mgr.update(false, true, 2660) == EVT_NONE); // No EVT_NEXT_ANIMAL
    // Mantener BOOT mucho mas de 3000 ms tras soltar PWR -> no debe disparar EVT_TOGGLE_SPELL_MODE
    assert(mgr.update(false, true, 5500) == EVT_NONE);
    // Soltar BOOT finalmente -> no debe disparar EVT_PLAY_ANIMAL
    assert(mgr.update(false, false, 5600) == EVT_NONE);
    assert(mgr.update(false, false, 5660) == EVT_NONE);

    // 4. Chord cancelado antes de los 900 ms -> suprime individuales hasta soltar ambos
    assert(mgr.update(false, true, 6000) == EVT_NONE);
    assert(mgr.update(false, true, 6060) == EVT_NONE); // BOOT estable en 6060
    assert(mgr.update(true, true, 6150) == EVT_NONE);
    assert(mgr.update(true, true, 6210) == EVT_NONE);  // PWR estable en 6210 -> chordStart=6210
    // Suelta BOOT a los 6600 (390ms < 900ms)
    assert(mgr.update(true, false, 6600) == EVT_NONE);
    assert(mgr.update(true, false, 6660) == EVT_NONE); // No EVT_PLAY_ANIMAL
    // Mantiene PWR pasado 3000 ms -> no debe disparar EVT_POWER_OFF
    assert(mgr.update(true, false, 9500) == EVT_NONE);
    // Suelta PWR -> no debe disparar EVT_NEXT_ANIMAL
    assert(mgr.update(false, false, 9600) == EVT_NONE);
    assert(mgr.update(false, false, 9660) == EVT_NONE);

    // 5. Tras soltar ambos, vuelven a funcionar PWR largo y BOOT largo normalmente
    assert(mgr.update(true, false, 10000) == EVT_NONE);
    assert(mgr.update(true, false, 10060) == EVT_NONE);
    assert(mgr.update(true, false, 13060) == EVT_POWER_OFF);
    assert(mgr.update(false, false, 13200) == EVT_NONE);
    assert(mgr.update(false, false, 13260) == EVT_NONE);

    assert(mgr.update(false, true, 14000) == EVT_NONE);
    assert(mgr.update(false, true, 14060) == EVT_NONE);
    assert(mgr.update(false, true, 17060) == EVT_TOGGLE_SPELL_MODE);
    assert(mgr.update(false, false, 17200) == EVT_NONE);
    assert(mgr.update(false, false, 17260) == EVT_NONE);
}

static void test_ota_checkin_schedule() {
    // Primera hora: 6 ciclos de 10 minutos
    for (uint16_t q = 0; q < 6; q++) {
        assert(calcNextCheckinMinutes(q) == 10);
    }
    // Luego backoff exponencial con tope 720 min (12 h)
    assert(calcNextCheckinMinutes(6) == 20);
    assert(calcNextCheckinMinutes(7) == 40);
    assert(calcNextCheckinMinutes(8) == 80);
    assert(calcNextCheckinMinutes(9) == 160);
    assert(calcNextCheckinMinutes(10) == 320);
    assert(calcNextCheckinMinutes(11) == 640);
    assert(calcNextCheckinMinutes(12) == 720);
    assert(calcNextCheckinMinutes(13) == 720);
    assert(calcNextCheckinMinutes(14) == 0);
    assert(calcNextCheckinMinutes(20) == 0);
}

int main() {
    test_circular_navigation_and_full_refresh_every_6();
    test_animation_spell_toggle_and_next_cancels();
    test_abc_mode_toggle_independent_indices_and_27_wrap();
    test_power_off_and_inactivity_sleep();
    test_button_debouncer_short_vs_long();
    test_dual_button_manager_chord_and_single();
    test_ota_checkin_schedule();
    std::cout << "[OK] Todos los tests C++ de maquina de estados pasaron." << std::endl;
    return 0;
}
