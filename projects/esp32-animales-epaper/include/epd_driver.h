#ifndef EPD_DRIVER_H
#define EPD_DRIVER_H

#include <Arduino.h>
#include "board_pins.h"
#include "app_state.h"

/**
 * Driver SPI de bajo nivel para pantalla e-Paper 1.54" 200x200 (SSD1681).
 * Soporta refresco completo (anti-ghosting) y refresco parcial por ventana
 * alineada a multiplos de 8 en X (0x44/0x45).
 */
class EpdDriver {
public:
    EpdDriver();
    ~EpdDriver();

    bool begin();
    void powerOn();
    void powerOff();

    void initFull();
    void initPartial();
    void initPartialFast();
    void sleep();

    void clear(uint8_t color = 0xFF);
    void displayFull();
    void displayPartial();
    void displayPartialFast();
    void displayPartialWindow(int x, int y, int w, int h);

    // Primitivas de renderizado sobre el framebuffer de 5000 bytes (1=Blanco, 0=Negro)
    void setPixel(int x, int y, bool black);
    void drawHLine(int x0, int x1, int y, bool black = true);
    void drawCircle(int cx, int cy, int r, bool filled, bool black = true);
    void fillRect(int x, int y, int w, int h, bool black);
    void invertRect(int x, int y, int w, int h);
    void drawRectOutline(int x, int y, int w, int h, int thickness = 1, bool black = true);
    void drawGlyph5x7(int x, int y, char asciiChar, bool black, uint8_t scale = 1);
    void drawAbcBadgeMini(int x, int y);
    void drawNumBadgeMini(int x, int y);
    void drawSongBadgeMini(int x, int y);
    void drawBitmap1Bit(int x, int y, int w, int h, const uint8_t *bitmap);
    void drawBitmap1BitTransparent(int x, int y, int w, int h, const uint8_t *bitmap);
    void drawBitmap1BitColor(int x, int y, int w, int h, const uint8_t *bitmap, bool blackInk);
    void drawBitmap1BitZ(int x, int y, int w, int h, const uint8_t *zdata, size_t zlen);
    void drawBitmap1BitTransparentZ(int x, int y, int w, int h, const uint8_t *zdata, size_t zlen);
    void drawBitmap1BitColorZ(int x, int y, int w, int h, const uint8_t *zdata, size_t zlen, bool blackInk);
    void drawRoundedRect(int x, int y, int w, int h, int radius, bool filled, bool black);

    // Composicion de pantallas del Libro de Animales
    void setBatteryLevel(uint8_t level0to3);
    void setSpellMode(bool enabled);
    void drawPageIndicator(uint8_t currentIndex, uint8_t totalCount);
    void drawBatteryIcon(uint8_t level0to3);
    void drawSpellModeIcon(bool enabled);
    void drawAnimalScreen(uint8_t animalIndex, bool frameB);
    void drawAnimalSpriteOnly(uint8_t animalIndex, bool frameB);
    void drawLetterHighlight(uint8_t animalIndex, int8_t letterPos);
    void drawSleepScreen();
    void drawLowBatteryScreen();
    void drawCoverScreen();

    // Composicion de pantallas del Modo Abecedario y cambio de modo
    void drawAbcHeader(uint8_t abcIndex, uint8_t totalCount);
    void drawAbcZone2(uint8_t abcIndex, bool invertBadge, bool frameB, uint8_t slot = 0);
    void drawAbcSpriteOnly(uint8_t abcIndex, bool frameB);
    void drawAbcLetterHighlight(uint8_t abcIndex, int8_t letterPos, uint8_t slot = 0);
    void drawAbcSlotIndicator(uint8_t activeSlot);
    void drawAbcScreen(uint8_t abcIndex, bool frameB, uint8_t slot = 0);
    // Composicion de pantallas del Modo Numeros (1..30)
    void drawNumHeader(uint8_t numIndex, uint8_t totalCount);
    void drawNumZone2(uint8_t numIndex, int8_t stepCount);
    void drawNumScreen(uint8_t numIndex, int8_t stepCount = -1);

    // Composicion de pantallas del Modo Canciones (paisaje progresivo en 4 etapas)
    void drawSongHeader(uint8_t songIndex, uint8_t totalCount);
    void drawSongStage(uint8_t songIndex, uint8_t stage);
    void drawSongFooter(uint8_t songIndex, int8_t lyricPart);
    void drawSongScreen(uint8_t songIndex, uint8_t stage = 0, int8_t lyricPart = -1);

    void drawModeSplash(AppMode targetMode);

    uint8_t *getBuffer() { return buffer; }

private:
    uint8_t *buffer;
    uint8_t lutMode;  // 0 = FULL, 1 = PARTIAL, 2 = PARTIAL_FAST
    uint8_t batteryLevel;
    bool spellModeEnabled;

    void spiWriteByte(uint8_t data);
    void sendCommand(uint8_t cmd);
    void sendData(uint8_t data);
    void sendDataBytes(const uint8_t *data, size_t len);
    void waitBusy();
    void setLut(const uint8_t *lut);
    void setWindows(uint16_t xStart, uint16_t yStart, uint16_t xEnd, uint16_t yEnd);
    void setCursor(uint16_t x, uint16_t y);
};

extern EpdDriver epd;

#endif // EPD_DRIVER_H
