#include "input_manager.h"

ButtonDebouncer::ButtonDebouncer(bool detectLongPress)
    : longPressEnabled(detectLongPress),
      stableState(false),
      lastRawState(false),
      lastBounceMs(0),
      pressStartMs(0),
      longFired(false) {}

AppEventType ButtonDebouncer::update(bool rawPressed, uint32_t nowMs, bool isPwrButton) {
    if (rawPressed != lastRawState) {
        lastBounceMs = nowMs;
        lastRawState = rawPressed;
    }

    if ((nowMs - lastBounceMs) < BTN_DEBOUNCE_MS) {
        return EVT_NONE;
    }

    if (rawPressed != stableState) {
        stableState = rawPressed;
        if (stableState) {
            // Flanco de bajada (presionado)
            pressStartMs = nowMs;
            longFired = false;
            if (!isPwrButton && !longPressEnabled) {
                return EVT_PLAY_ANIMAL;
            }
        } else {
            // Flanco de subida (soltado)
            if (!longFired) {
                uint32_t heldMs = nowMs - pressStartMs;
                if (heldMs < BTN_PWR_SHORT_MAX_MS) {
                    return isPwrButton ? EVT_NEXT_ANIMAL : EVT_PLAY_ANIMAL;
                }
            }
        }
    } else if (stableState && longPressEnabled && !longFired) {
        if ((nowMs - pressStartMs) >= BTN_PWR_LONG_MS) {
            longFired = true;
            return isPwrButton ? EVT_POWER_OFF : EVT_TOGGLE_SPELL_MODE;
        }
    }

    return EVT_NONE;
}

DualButtonManager::DualButtonManager()
    : pwrStable(false),
      pwrLastRaw(false),
      pwrLastBounceMs(0),
      pwrPressStartMs(0),
      pwrLongFired(false),
      bootStable(false),
      bootLastRaw(false),
      bootLastBounceMs(0),
      bootPressStartMs(0),
      bootLongFired(false),
      firstPressMs(0),
      chordActive(false),
      chordStartMs(0),
      chordConsumed(false),
      suppressIndividual(false) {}

AppEventType DualButtonManager::update(bool rawPwrPressed, bool rawBootPressed, uint32_t nowMs) {
    if (rawPwrPressed != pwrLastRaw) {
        pwrLastBounceMs = nowMs;
        pwrLastRaw = rawPwrPressed;
    }
    bool pwrChanged = false;
    if ((nowMs - pwrLastBounceMs) >= BTN_DEBOUNCE_MS && rawPwrPressed != pwrStable) {
        pwrStable = rawPwrPressed;
        pwrChanged = true;
    }

    if (rawBootPressed != bootLastRaw) {
        bootLastBounceMs = nowMs;
        bootLastRaw = rawBootPressed;
    }
    bool bootChanged = false;
    if ((nowMs - bootLastBounceMs) >= BTN_DEBOUNCE_MS && rawBootPressed != bootStable) {
        bootStable = rawBootPressed;
        bootChanged = true;
    }

    bool pwrPressedEdge = pwrChanged && pwrStable;
    bool pwrReleasedEdge = pwrChanged && !pwrStable;
    bool bootPressedEdge = bootChanged && bootStable;
    bool bootReleasedEdge = bootChanged && !bootStable;

    if (pwrPressedEdge) {
        pwrPressStartMs = nowMs;
        pwrLongFired = false;
        if (!bootStable) {
            firstPressMs = nowMs;
        }
    }
    if (bootPressedEdge) {
        bootPressStartMs = nowMs;
        bootLongFired = false;
        if (!pwrStable) {
            firstPressMs = nowMs;
        }
    }
    if (pwrPressedEdge && bootPressedEdge) {
        firstPressMs = nowMs;
    }

    if (!chordActive && !chordConsumed && !suppressIndividual && pwrStable && bootStable) {
        if ((nowMs - firstPressMs) <= BTN_CHORD_ENTRY_MS) {
            chordActive = true;
            chordStartMs = nowMs;
            suppressIndividual = true;
        }
    }

    AppEventType outEvt = EVT_NONE;

    if (chordActive) {
        if (!pwrStable || !bootStable) {
            chordActive = false;
            suppressIndividual = true;
        } else if ((nowMs - chordStartMs) >= BTN_CHORD_MS) {
            chordActive = false;
            chordConsumed = true;
            suppressIndividual = true;
            outEvt = EVT_TOGGLE_MODE;
        }
    } else if (!chordConsumed && !suppressIndividual) {
        if (pwrReleasedEdge && !pwrLongFired) {
            if ((nowMs - pwrPressStartMs) < BTN_PWR_SHORT_MAX_MS) {
                outEvt = EVT_NEXT_ANIMAL;
            }
        } else if (pwrStable && !pwrLongFired && (nowMs - pwrPressStartMs) >= BTN_PWR_LONG_MS) {
            pwrLongFired = true;
            outEvt = EVT_POWER_OFF;
        }

        if (outEvt == EVT_NONE) {
            if (bootReleasedEdge && !bootLongFired) {
                if ((nowMs - bootPressStartMs) < BTN_PWR_SHORT_MAX_MS) {
                    outEvt = EVT_PLAY_ANIMAL;
                }
            } else if (bootStable && !bootLongFired && (nowMs - bootPressStartMs) >= BTN_PWR_LONG_MS) {
                bootLongFired = true;
                outEvt = EVT_TOGGLE_SPELL_MODE;
            }
        }
    }

    if (!pwrStable && !bootStable) {
        chordActive = false;
        chordConsumed = false;
        suppressIndividual = false;
    }

    return outEvt;
}

bool DualButtonManager::isHoldingGesture(uint32_t nowMs) const {
    if (chordActive) {
        return true;
    }
    if (!chordConsumed && !suppressIndividual) {
        if (pwrStable && !pwrLongFired && (nowMs - pwrPressStartMs) >= 350UL) {
            return true;
        }
        if (bootStable && !bootLongFired && (nowMs - bootPressStartMs) >= 350UL) {
            return true;
        }
    }
    return false;
}
