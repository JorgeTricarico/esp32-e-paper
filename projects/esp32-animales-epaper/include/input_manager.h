#ifndef INPUT_MANAGER_H
#define INPUT_MANAGER_H

#include <stdint.h>
#include "app_state.h"

#define BTN_DEBOUNCE_MS      50UL
#define BTN_PWR_SHORT_MAX_MS 1500UL
#define BTN_PWR_LONG_MS      3000UL
#define BTN_CHORD_MS         900UL
#define BTN_CHORD_ENTRY_MS   400UL

/**
 * Detector de pulsaciones con debounce (50 ms) y distincion corta/larga.
 * Desacoplado de GPIO para permitir pruebas unitarias en host.
 */
class ButtonDebouncer {
public:
    explicit ButtonDebouncer(bool detectLongPress = false);

    // Actualiza con lectura cruda (true = presionado, activo LOW en hardware)
    // y timestamp actual en ms. Retorna evento si se disparo en este tick.
    AppEventType update(bool rawPressed, uint32_t nowMs, bool isPwrButton);

private:
    bool longPressEnabled;
    bool stableState;
    bool lastRawState;
    uint32_t lastBounceMs;
    uint32_t pressStartMs;
    bool longFired;
};

/**
 * Gestor dual de botones PWR + BOOT con soporte de acorde simultaneo (chord):
 * - Si ambos se presionan dentro de BTN_CHORD_ENTRY_MS y se mantienen >= BTN_CHORD_MS,
 *   emite EVT_TOGGLE_MODE una sola vez y suprime eventos individuales hasta soltar ambos.
 * - Pulsaciones individuales mantienen 100% el comportamiento corto/largo original.
 */
class DualButtonManager {
public:
    DualButtonManager();

    AppEventType update(bool rawPwrPressed, bool rawBootPressed, uint32_t nowMs);
    bool isHoldingGesture(uint32_t nowMs) const;

private:
    bool pwrStable;
    bool pwrLastRaw;
    uint32_t pwrLastBounceMs;
    uint32_t pwrPressStartMs;
    bool pwrLongFired;

    bool bootStable;
    bool bootLastRaw;
    uint32_t bootLastBounceMs;
    uint32_t bootPressStartMs;
    bool bootLongFired;

    uint32_t firstPressMs;
    bool chordActive;
    uint32_t chordStartMs;
    bool chordConsumed;
    bool suppressIndividual;
};

#endif // INPUT_MANAGER_H
