#include "epd_driver.h"
#ifdef ARDUINO
#include "esp32s3/rom/miniz.h"
#endif
#include "assets/animals_gfx.h"
#include "assets/abc_gfx.h"
#include "assets/abc_extra.h"
#include "assets/num_gfx.h"
#include "assets/songs_gfx.h"
#include "assets/cover_gfx.h"
#include <LittleFS.h>
#include <SPI.h>

// ==============================================================================
// LUTs OFICIALES WAVESHARE 1.54" (SSD1681)
// ==============================================================================
static const uint8_t WF_Full_1IN54[159] = {
    0x80, 0x48, 0x40, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x40, 0x48, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x80, 0x48, 0x40, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x40, 0x48, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x0A, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x08, 0x01, 0x00, 0x08, 0x01, 0x00, 0x02,
    0x0A, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x22, 0x22, 0x22, 0x22, 0x22, 0x22, 0x00, 0x00, 0x00,
    0x22, 0x17, 0x41, 0x00, 0x32, 0x20
};

static const uint8_t WF_PARTIAL_1IN54_0[159] = {
    0x00, 0x40, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x80, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x40, 0x40, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x0F, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x01, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x22, 0x22, 0x22, 0x22, 0x22, 0x22, 0x00, 0x00, 0x00,
    0x02, 0x17, 0x41, 0xB0, 0x32, 0x28
};

// LUT parcial rapida (~180 ms): mismos voltajes seguros de fabrica (VGH/VGL/VSH/VSL/VCOM),
// acortando solo TP0A (0x0F -> 0x09) para rafagas de animacion con estela/ghosting artistico.
static const uint8_t WF_PARTIAL_FAST_1IN54[159] = {
    0x00, 0x40, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x80, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x40, 0x40, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x80, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x09, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x01, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x22, 0x22, 0x22, 0x22, 0x22, 0x22, 0x00, 0x00, 0x00,
    0x02, 0x17, 0x41, 0xB0, 0x32, 0x28
};

static const uint8_t EPD_LUT_FULL         = 0;
static const uint8_t EPD_LUT_PARTIAL      = 1;
static const uint8_t EPD_LUT_PARTIAL_FAST = 2;

EpdDriver epd;

EpdDriver::EpdDriver() : buffer(nullptr), lutMode(EPD_LUT_FULL), batteryLevel(3), spellModeEnabled(true) {}

EpdDriver::~EpdDriver() {
    if (buffer) {
        free(buffer);
        buffer = nullptr;
    }
}

bool EpdDriver::begin() {
    if (buffer) {
        free(buffer);
        buffer = nullptr;
    }

    if (psramFound()) {
        buffer = (uint8_t *)ps_malloc(EPD_BUFFER_SIZE);
    }
    if (!buffer) {
        buffer = (uint8_t *)malloc(EPD_BUFFER_SIZE);
    }
    if (!buffer) {
        log_e("No se pudo reservar el framebuffer EPD de %d bytes", EPD_BUFFER_SIZE);
        return false;
    }
    memset(buffer, 0xFF, EPD_BUFFER_SIZE);

    pinMode(PIN_EPD_PWR, OUTPUT);
    pinMode(PIN_EPD_CS, OUTPUT);
    pinMode(PIN_EPD_DC, OUTPUT);
    pinMode(PIN_EPD_RST, OUTPUT);
    pinMode(PIN_EPD_BUSY, INPUT);

    digitalWrite(PIN_EPD_CS, HIGH);
    digitalWrite(PIN_EPD_DC, HIGH);
    digitalWrite(PIN_EPD_RST, HIGH);

    powerOn();
    delay(50);

    SPI.begin(PIN_EPD_SCK, -1, PIN_EPD_MOSI, -1);

    initFull();
    return true;
}

void EpdDriver::powerOn() {
    digitalWrite(PIN_EPD_PWR, EPD_PWR_ON);
    delay(20);
}

void EpdDriver::powerOff() {
    digitalWrite(PIN_EPD_PWR, EPD_PWR_OFF);
}

void EpdDriver::waitBusy() {
    unsigned long start = millis();
    while (digitalRead(PIN_EPD_BUSY) == HIGH) {
        vTaskDelay(pdMS_TO_TICKS(1));
        if (millis() - start > 6000) {
            log_w("EPD Busy timeout!");
            break;
        }
    }
}

void EpdDriver::spiWriteByte(uint8_t data) {
    SPI.transfer(data);
}

void EpdDriver::sendCommand(uint8_t cmd) {
    SPI.beginTransaction(SPISettings(16000000, MSBFIRST, SPI_MODE0));
    digitalWrite(PIN_EPD_DC, LOW);
    digitalWrite(PIN_EPD_CS, LOW);
    spiWriteByte(cmd);
    digitalWrite(PIN_EPD_CS, HIGH);
    SPI.endTransaction();
}

void EpdDriver::sendData(uint8_t data) {
    SPI.beginTransaction(SPISettings(16000000, MSBFIRST, SPI_MODE0));
    digitalWrite(PIN_EPD_DC, HIGH);
    digitalWrite(PIN_EPD_CS, LOW);
    spiWriteByte(data);
    digitalWrite(PIN_EPD_CS, HIGH);
    SPI.endTransaction();
}

void EpdDriver::sendDataBytes(const uint8_t *data, size_t len) {
    SPI.beginTransaction(SPISettings(16000000, MSBFIRST, SPI_MODE0));
    digitalWrite(PIN_EPD_DC, HIGH);
    digitalWrite(PIN_EPD_CS, LOW);
    SPI.writeBytes(data, len);
    digitalWrite(PIN_EPD_CS, HIGH);
    SPI.endTransaction();
}

void EpdDriver::setWindows(uint16_t xStart, uint16_t yStart, uint16_t xEnd, uint16_t yEnd) {
    sendCommand(0x44);
    sendData((xStart >> 3) & 0xFF);
    sendData((xEnd >> 3) & 0xFF);

    sendCommand(0x45);
    sendData(yStart & 0xFF);
    sendData((yStart >> 8) & 0xFF);
    sendData(yEnd & 0xFF);
    sendData((yEnd >> 8) & 0xFF);
}

void EpdDriver::setCursor(uint16_t x, uint16_t y) {
    sendCommand(0x4E);
    sendData((x >> 3) & 0xFF);

    sendCommand(0x4F);
    sendData(y & 0xFF);
    sendData((y >> 8) & 0xFF);
}

void EpdDriver::setLut(const uint8_t *lut) {
    sendCommand(0x32);
    sendDataBytes(lut, 153);
    waitBusy();

    sendCommand(0x3F);
    sendData(lut[153]);

    sendCommand(0x03);
    sendData(lut[154]);

    sendCommand(0x04);
    sendData(lut[155]);
    sendData(lut[156]);
    sendData(lut[157]);

    sendCommand(0x2C);
    sendData(lut[158]);
}

void EpdDriver::initFull() {
    digitalWrite(PIN_EPD_RST, HIGH);
    delay(50);
    digitalWrite(PIN_EPD_RST, LOW);
    delay(20);
    digitalWrite(PIN_EPD_RST, HIGH);
    delay(50);
    waitBusy();

    sendCommand(0x12); // Software Reset
    waitBusy();

    sendCommand(0x01); // Driver output control
    sendData(0xC7);
    sendData(0x00);
    sendData(0x01);

    sendCommand(0x11); // Data entry mode (Y decrement, X increment)
    sendData(0x01);

    setWindows(0, EPD_WIDTH - 1, EPD_HEIGHT - 1, 0);

    sendCommand(0x3C); // Border Waveform
    sendData(0x01);

    sendCommand(0x18);
    sendData(0x80);

    sendCommand(0x22);
    sendData(0xB1);
    sendCommand(0x20);

    setCursor(0, EPD_HEIGHT - 1);
    waitBusy();

    setLut(WF_Full_1IN54);
    lutMode = EPD_LUT_FULL;
}

void EpdDriver::initPartial() {
    setLut(WF_PARTIAL_1IN54_0);

    sendCommand(0x37);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);
    sendData(0x40);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);

    sendCommand(0x3C);
    sendData(0x80);

    // No disparar 0x22/0xC0/0x20 aqui: 0xCF en displayPartial() ya habilita
    // el driver y evita el doble barrido / parpadeo en la primera animacion.
    lutMode = EPD_LUT_PARTIAL;
}

void EpdDriver::initPartialFast() {
    setLut(WF_PARTIAL_FAST_1IN54);

    sendCommand(0x37);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);
    sendData(0x40);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);
    sendData(0x00);

    sendCommand(0x3C);
    sendData(0x80);

    lutMode = EPD_LUT_PARTIAL_FAST;
}

void EpdDriver::clear(uint8_t color) {
    if (buffer) {
        memset(buffer, color, EPD_BUFFER_SIZE);
    }
}

void EpdDriver::displayFull() {
    if (!buffer) return;
    if (lutMode != EPD_LUT_FULL) {
        initFull();
    }

    setWindows(0, EPD_WIDTH - 1, EPD_HEIGHT - 1, 0);
    setCursor(0, EPD_HEIGHT - 1);
    sendCommand(0x24);
    sendDataBytes(buffer, EPD_BUFFER_SIZE);

    // Sincronizar RAM previa (0x26) para evitar ghosting en futuros parciales
    setCursor(0, EPD_HEIGHT - 1);
    sendCommand(0x26);
    sendDataBytes(buffer, EPD_BUFFER_SIZE);

    sendCommand(0x22);
    sendData(0xC7);
    sendCommand(0x20);
    waitBusy();
}

void EpdDriver::displayPartial() {
    if (!buffer) return;
    if (lutMode != EPD_LUT_PARTIAL) {
        initPartial();
    }
    setWindows(0, EPD_WIDTH - 1, EPD_HEIGHT - 1, 0);
    setCursor(0, EPD_HEIGHT - 1);
    sendCommand(0x24);
    sendDataBytes(buffer, EPD_BUFFER_SIZE);

    sendCommand(0x22);
    sendData(0xCF);
    sendCommand(0x20);
    waitBusy();

    setWindows(0, EPD_WIDTH - 1, EPD_HEIGHT - 1, 0);
    setCursor(0, EPD_HEIGHT - 1);
    sendCommand(0x26);
    sendDataBytes(buffer, EPD_BUFFER_SIZE);
}

void EpdDriver::displayPartialFast() {
    if (!buffer) return;
    if (lutMode != EPD_LUT_PARTIAL_FAST) {
        initPartialFast();
    }
    setWindows(0, EPD_WIDTH - 1, EPD_HEIGHT - 1, 0);
    setCursor(0, EPD_HEIGHT - 1);
    sendCommand(0x24);
    sendDataBytes(buffer, EPD_BUFFER_SIZE);

    sendCommand(0x22);
    sendData(0xCF);
    sendCommand(0x20);
    waitBusy();

    setWindows(0, EPD_WIDTH - 1, EPD_HEIGHT - 1, 0);
    setCursor(0, EPD_HEIGHT - 1);
    sendCommand(0x26);
    sendDataBytes(buffer, EPD_BUFFER_SIZE);
}

void EpdDriver::displayPartialWindow(int x, int y, int w, int h) {
    // Refresca usando el framebuffer completo en modo parcial:
    // Como Zona 1 y Zona 3 son identicas entre 0x24 y 0x26, el SSD1681
    // solo excita los pixeles de Zona 2 que cambiaron, evitando cualquier
    // desincronizacion de ventana 0x44/0x45 en 0x26.
    (void)x; (void)y; (void)w; (void)h;
    displayPartial();
}

void EpdDriver::sleep() {
    sendCommand(0x10);
    sendData(0x01);
    delay(100);
}

void EpdDriver::setPixel(int x, int y, bool black) {
    if (!buffer || x < 0 || x >= EPD_WIDTH || y < 0 || y >= EPD_HEIGHT) return;
    int byteIdx = y * (EPD_WIDTH / 8) + (x >> 3);
    uint8_t mask = (uint8_t)(0x80 >> (x & 7));
    if (black) {
        buffer[byteIdx] &= (uint8_t)(~mask);
    } else {
        buffer[byteIdx] |= mask;
    }
}

void EpdDriver::drawHLine(int x0, int x1, int y, bool black) {
    for (int x = x0; x <= x1; x++) {
        setPixel(x, y, black);
    }
}

void EpdDriver::drawCircle(int cx, int cy, int r, bool filled, bool black) {
    for (int dy = -r; dy <= r; dy++) {
        for (int dx = -r; dx <= r; dx++) {
            int d2 = dx * dx + dy * dy;
            if (filled) {
                if (d2 <= r * r) setPixel(cx + dx, cy + dy, black);
            } else {
                if (d2 <= r * r && d2 >= (r - 1) * (r - 1)) {
                    setPixel(cx + dx, cy + dy, black);
                }
            }
        }
    }
}

void EpdDriver::fillRect(int x, int y, int w, int h, bool black) {
    if (!buffer || w <= 0 || h <= 0) return;
    int x0 = (x < 0) ? 0 : x;
    int y0 = (y < 0) ? 0 : y;
    int x1 = (x + w > EPD_WIDTH) ? EPD_WIDTH : (x + w);
    int y1 = (y + h > EPD_HEIGHT) ? EPD_HEIGHT : (y + h);
    for (int py = y0; py < y1; py++) {
        for (int px = x0; px < x1; px++) {
            setPixel(px, py, black);
        }
    }
}

void EpdDriver::invertRect(int x, int y, int w, int h) {
    if (!buffer || w <= 0 || h <= 0) return;
    int x0 = (x < 0) ? 0 : x;
    int y0 = (y < 0) ? 0 : y;
    int x1 = (x + w > EPD_WIDTH) ? EPD_WIDTH : (x + w);
    int y1 = (y + h > EPD_HEIGHT) ? EPD_HEIGHT : (y + h);
    const int stride = EPD_WIDTH / 8;
    for (int py = y0; py < y1; py++) {
        int rowOffset = py * stride;
        for (int px = x0; px < x1; px++) {
            buffer[rowOffset + (px >> 3)] ^= (uint8_t)(0x80 >> (px & 7));
        }
    }
}

void EpdDriver::drawRectOutline(int x, int y, int w, int h, int thickness, bool black) {
    if (!buffer || w <= 0 || h <= 0 || thickness <= 0) return;
    for (int t = 0; t < thickness; t++) {
        int x0 = x + t;
        int y0 = y + t;
        int x1 = x + w - 1 - t;
        int y1 = y + h - 1 - t;
        if (x0 > x1 || y0 > y1) break;
        drawHLine(x0, x1, y0, black);
        drawHLine(x0, x1, y1, black);
        for (int py = y0; py <= y1; py++) {
            setPixel(x0, py, black);
            setPixel(x1, py, black);
        }
    }
}

static const uint8_t FONT_5X7_AZ[26][7] = {
    { 0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 }, // A
    { 0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E }, // B
    { 0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E }, // C
    { 0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C }, // D
    { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F }, // E
    { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10 }, // F
    { 0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0E }, // G
    { 0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 }, // H
    { 0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E }, // I
    { 0x07, 0x02, 0x02, 0x02, 0x12, 0x12, 0x0C }, // J
    { 0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11 }, // K
    { 0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F }, // L
    { 0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11 }, // M
    { 0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11 }, // N
    { 0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E }, // O
    { 0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10 }, // P
    { 0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D }, // Q
    { 0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11 }, // R
    { 0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E }, // S
    { 0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04 }, // T
    { 0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E }, // U
    { 0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04 }, // V
    { 0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11 }, // W
    { 0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11 }, // X
    { 0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04 }, // Y
    { 0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F }  // Z
};

static const uint8_t FONT_5X7_09[10][7] = {
    { 0x0E, 0x13, 0x15, 0x15, 0x19, 0x11, 0x0E }, // 0
    { 0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E }, // 1
    { 0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F }, // 2
    { 0x1E, 0x01, 0x01, 0x0E, 0x01, 0x01, 0x1E }, // 3
    { 0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02 }, // 4
    { 0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E }, // 5
    { 0x0E, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x0E }, // 6
    { 0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08 }, // 7
    { 0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E }, // 8
    { 0x0E, 0x11, 0x11, 0x0F, 0x01, 0x01, 0x0E }  // 9
};

static const uint8_t FONT_5X7_PLUS[7]  = { 0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00 };
static const uint8_t FONT_5X7_SLASH[7] = { 0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10 };

void EpdDriver::drawGlyph5x7(int x, int y, char asciiChar, bool black, uint8_t scale) {
    if (!buffer || scale == 0) return;

    bool isEnie = (asciiChar == '~');
    char c = isEnie ? 'N' : asciiChar;
    if (c >= 'a' && c <= 'z') {
        c = (char)(c - 'a' + 'A');
    }

    const uint8_t *rows = nullptr;
    if (c >= 'A' && c <= 'Z') {
        rows = FONT_5X7_AZ[(uint8_t)(c - 'A')];
    } else if (c >= '0' && c <= '9') {
        rows = FONT_5X7_09[(uint8_t)(c - '0')];
    } else if (c == '+') {
        rows = FONT_5X7_PLUS;
    } else if (c == '/') {
        rows = FONT_5X7_SLASH;
    } else {
        return;
    }

    for (int r = 0; r < 7; r++) {
        uint8_t bits = rows[r];
        for (int col = 0; col < 5; col++) {
            if (bits & (0x10 >> col)) {
                fillRect(x + col * scale, y + r * scale, scale, scale, black);
            }
        }
    }

    if (isEnie) {
        // Virgulilla extendida sobre la N (en y - 2*scale, dejando 1*scale de aire)
        const uint8_t tildeBits = 0x0E; // .###.
        for (int col = 0; col < 5; col++) {
            if (tildeBits & (0x10 >> col)) {
                fillRect(x + col * scale, y - 2 * (int)scale, scale, scale, black);
            }
        }
    }
}

void EpdDriver::drawAbcBadgeMini(int x, int y) {
    fillRect(x, y, 22, 11, true);
    drawGlyph5x7(x + 2, y + 2, 'A', false, 1);
    drawGlyph5x7(x + 8, y + 2, 'B', false, 1);
    drawGlyph5x7(x + 14, y + 2, 'C', false, 1);
}

void EpdDriver::drawNumBadgeMini(int x, int y) {
    fillRect(x, y, 22, 11, true);
    drawGlyph5x7(x + 2, y + 2, '1', false, 1);
    drawGlyph5x7(x + 8, y + 2, '2', false, 1);
    drawGlyph5x7(x + 14, y + 2, '3', false, 1);
}

void EpdDriver::drawSongBadgeMini(int x, int y) {
    // Corchea 10x10 minimalista en tinta negra (y=4..13)
    drawCircle(x + 2, y + 7, 2, true, true);
    drawCircle(x + 8, y + 6, 2, true, true);
    for (int py = y + 1; py <= y + 7; py++) {
        setPixel(x + 4, py, true);
    }
    for (int py = y; py <= y + 6; py++) {
        setPixel(x + 10, py, true);
    }
    drawHLine(x + 4, x + 10, y, true);
    drawHLine(x + 4, x + 10, y + 1, true);
}

void EpdDriver::drawBitmap1BitTransparent(int x, int y, int w, int h, const uint8_t *bitmap) {
    drawBitmap1BitColor(x, y, w, h, bitmap, true);
}

void EpdDriver::drawBitmap1BitColor(int x, int y, int w, int h, const uint8_t *bitmap, bool blackInk) {
    if (!buffer || !bitmap) return;
    int srcStride = (w + 7) / 8;
    for (int row = 0; row < h; row++) {
        int dy = y + row;
        if (dy < 0 || dy >= EPD_HEIGHT) continue;
        for (int col = 0; col < w; col++) {
            uint8_t b = pgm_read_byte(bitmap + row * srcStride + (col >> 3));
            if ((b & (0x80 >> (col & 7))) == 0) {
                setPixel(x + col, dy, blackInk);
            }
        }
    }
}

void EpdDriver::drawRoundedRect(int x, int y, int w, int h, int radius, bool filled, bool black) {
    if (!buffer || w <= 0 || h <= 0) return;
    int r = radius;
    if (r * 2 > w) r = w / 2;
    if (r * 2 > h) r = h / 2;
    if (r <= 0) {
        if (filled) fillRect(x, y, w, h, black);
        else drawRectOutline(x, y, w, h, 1, black);
        return;
    }

    for (int py = 0; py < h; py++) {
        int inset = 0;
        if (py < r) {
            int dy = r - py;
            while ((r - inset) * (r - inset) + dy * dy > r * r && inset < r) inset++;
        } else if (py >= h - r) {
            int dy = py - (h - 1 - r);
            while ((r - inset) * (r - inset) + dy * dy > r * r && inset < r) inset++;
        }
        int x0 = x + inset;
        int x1 = x + w - 1 - inset;
        if (filled) {
            drawHLine(x0, x1, y + py, black);
        } else if (py == 0 || py == h - 1) {
            drawHLine(x0, x1, y + py, black);
        } else {
            setPixel(x0, y + py, black);
            setPixel(x1, y + py, black);
        }
    }
}

void EpdDriver::drawBitmap1Bit(int x, int y, int w, int h, const uint8_t *bitmap) {
    if (!buffer || !bitmap) return;
    int srcStride = (w + 7) / 8;
    int dstStride = EPD_WIDTH / 8;

    // Copia rapida por bytes cuando X y W estan alineados a 8
    if ((x & 7) == 0 && (w & 7) == 0 && x >= 0 && x + w <= EPD_WIDTH) {
        int xByte = x >> 3;
        for (int row = 0; row < h; row++) {
            int dy = y + row;
            if (dy < 0 || dy >= EPD_HEIGHT) continue;
            memcpy_P(buffer + dy * dstStride + xByte, bitmap + row * srcStride, srcStride);
        }
        return;
    }

    for (int row = 0; row < h; row++) {
        for (int col = 0; col < w; col++) {
            uint8_t b = pgm_read_byte(bitmap + row * srcStride + (col >> 3));
            bool isWhite = (b & (0x80 >> (col & 7))) != 0;
            setPixel(x + col, y + row, !isWhite);
        }
    }
}

// Helper de descompresion zlib sin perdida usando ROM miniz del ESP32-S3
static uint8_t s_bmpScratch[EPD_BUFFER_SIZE];
static uint8_t s_songZBuf[4096];
#ifdef ARDUINO
static tinfl_decompressor s_sharedInfl;
#endif

static bool decompressZlib(const uint8_t *src, size_t srcLen, uint8_t *dst, size_t expectedLen) {
#ifdef ARDUINO
    if (!src || !dst || srcLen == 0 || expectedLen == 0) return false;
    size_t inLen = srcLen;
    size_t outLen = expectedLen;
    tinfl_init(&s_sharedInfl);
    tinfl_status st = tinfl_decompress(
        &s_sharedInfl,
        src,
        &inLen,
        dst,
        dst,
        &outLen,
        TINFL_FLAG_PARSE_ZLIB_HEADER | TINFL_FLAG_USING_NON_WRAPPING_OUTPUT_BUF
    );
    return (st == TINFL_STATUS_DONE && outLen == expectedLen);
#else
    (void)src; (void)srcLen; (void)dst; (void)expectedLen;
    return false;
#endif
}

void EpdDriver::drawBitmap1BitZ(int x, int y, int w, int h, const uint8_t *zdata, size_t zlen) {
    size_t expected = (size_t)((w + 7) / 8) * (size_t)h;
    if (expected > sizeof(s_bmpScratch)) return;
    if (!decompressZlib(zdata, zlen, s_bmpScratch, expected)) return;
    drawBitmap1Bit(x, y, w, h, s_bmpScratch);
}

void EpdDriver::drawBitmap1BitTransparentZ(int x, int y, int w, int h, const uint8_t *zdata, size_t zlen) {
    drawBitmap1BitColorZ(x, y, w, h, zdata, zlen, true);
}

void EpdDriver::drawBitmap1BitColorZ(int x, int y, int w, int h, const uint8_t *zdata, size_t zlen, bool blackInk) {
    size_t expected = (size_t)((w + 7) / 8) * (size_t)h;
    if (expected > sizeof(s_bmpScratch)) return;
    if (!decompressZlib(zdata, zlen, s_bmpScratch, expected)) return;
    drawBitmap1BitColor(x, y, w, h, s_bmpScratch, blackInk);
}

void EpdDriver::setBatteryLevel(uint8_t level0to3) {
    batteryLevel = (level0to3 > 3) ? 3 : level0to3;
}

void EpdDriver::setSpellMode(bool enabled) {
    spellModeEnabled = enabled;
}

void EpdDriver::drawSpellModeIcon(bool enabled) {
    // Icono minimalista "A" (7x7 px) arriba a la izquierda (x=4..10, y=7..13)
    const int x0 = 4;
    const int y0 = 7;
    // Barra superior de la A
    drawHLine(x0 + 1, x0 + 5, y0, true);
    // Patas verticales
    for (int y = y0 + 1; y <= y0 + 6; y++) {
        setPixel(x0, y, true);
        setPixel(x0 + 6, y, true);
    }
    // Travesano medio
    drawHLine(x0 + 1, x0 + 5, y0 + 3, true);

    // Si esta desactivado, tachar con una linea diagonal
    if (!enabled) {
        for (int i = 0; i <= 8; i++) {
            int px = x0 - 1 + i;
            int py = y0 + 7 - i;
            setPixel(px, py, true);
            setPixel(px, py - 1, true);
        }
    }
}

void EpdDriver::drawBatteryIcon(uint8_t level0to3) {
    // Pilita minimalista 14x7 px arriba a la derecha (x=183..197, y=7..13)
    const int x0 = 183;
    const int y0 = 7;
    const int w = 12;
    const int h = 7;

    // Contorno exterior
    drawHLine(x0, x0 + w - 1, y0, true);
    drawHLine(x0, x0 + w - 1, y0 + h - 1, true);
    for (int y = y0; y < y0 + h; y++) {
        setPixel(x0, y, true);
        setPixel(x0 + w - 1, y, true);
    }
    // Borne positivo derecho
    for (int y = y0 + 2; y <= y0 + 4; y++) {
        setPixel(x0 + w, y, true);
        setPixel(x0 + w + 1, y, true);
    }

    // 1 a 3 barritas internas (0 = vacia -> aviso de carga)
    for (uint8_t b = 0; b < level0to3 && b < 3; b++) {
        int bx = x0 + 2 + b * 3;
        for (int y = y0 + 2; y <= y0 + h - 3; y++) {
            setPixel(bx, y, true);
            setPixel(bx + 1, y, true);
        }
    }
}

void EpdDriver::drawPageIndicator(uint8_t currentIndex, uint8_t totalCount) {
    const int spacing = (totalCount > 21) ? 6 : ((totalCount > 17) ? 7 : ((totalCount > 13) ? 10 : ((totalCount > 10) ? 13 : 16)));
    const int activeR = (totalCount > 17) ? 3 : 4;
    const int idleR = (totalCount > 17) ? 1 : 2;
    const int startX = (EPD_WIDTH - (int)(totalCount - 1) * spacing) / 2;
    const int py = 10;

    for (uint8_t i = 0; i < totalCount; i++) {
        int px = startX + (int)i * spacing;
        if (i == currentIndex) {
            drawCircle(px, py, activeR, true, true);
        } else {
            drawCircle(px, py, idleR, false, true);
        }
    }
    drawSpellModeIcon(spellModeEnabled);
    drawBatteryIcon(batteryLevel);
    drawHLine(16, 183, 20, true);
}

void EpdDriver::drawLetterHighlight(uint8_t animalIndex, int8_t letterPos) {
    if (animalIndex >= ANIMAL_COUNT) return;
    const AnimalAsset &asset = ANIMALS[animalIndex];
    drawBitmap1BitZ(0, GFX_ZONE3_Y, GFX_ZONE3_W, GFX_ZONE3_H,
                    gfx_animals_z + asset.name_off, asset.name_len);

    if (letterPos >= 0 && (uint8_t)letterPos < asset.letter_count) {
        int x0 = asset.letter_x[letterPos];
        int x1 = x0 + asset.letter_w[letterPos] - 1;
        if (x0 < 2) x0 = 2;
        if (x1 > EPD_WIDTH - 3) x1 = EPD_WIDTH - 3;
        // Barra gruesa debajo de la letra activa (y=194..196)
        drawHLine(x0, x1, 194, true);
        drawHLine(x0, x1, 195, true);
        drawHLine(x0, x1, 196, true);
    } else if (letterPos == -2 && asset.letter_count > 0) {
        // Subrayar toda la palabra completa y dibujar puntas de flecha ► / ◄ a los costados
        int x0 = asset.letter_x[0] - 2;
        int last = asset.letter_count - 1;
        int x1 = asset.letter_x[last] + asset.letter_w[last] + 1;
        if (x0 < 2) x0 = 2;
        if (x1 > EPD_WIDTH - 3) x1 = EPD_WIDTH - 3;

        // Subrayado grueso continuo debajo de toda la palabra
        drawHLine(x0, x1, 194, true);
        drawHLine(x0, x1, 195, true);
        drawHLine(x0, x1, 196, true);

        // Flechitas a los costados apuntando a la palabra (y=170..180, centro y=175)
        const int cy = 175;
        for (int d = 0; d <= 4; d++) {
            int half = 4 - d;
            int lx = x0 - 6 + d;
            int rx = x1 + 6 - d;
            for (int dy = -half; dy <= half; dy++) {
                if (lx >= 2) setPixel(lx, cy + dy, true);
                if (rx <= EPD_WIDTH - 3) setPixel(rx, cy + dy, true);
            }
        }
    }
}

void EpdDriver::drawAnimalSpriteOnly(uint8_t animalIndex, bool frameB) {
    if (animalIndex >= ANIMAL_COUNT) return;
    const AnimalAsset &asset = ANIMALS[animalIndex];
    uint32_t off = frameB ? asset.fb_off : asset.fa_off;
    uint16_t len = frameB ? asset.fb_len : asset.fa_len;
    drawBitmap1BitZ(GFX_ZONE2_X, GFX_ZONE2_Y, GFX_ZONE2_W, GFX_ZONE2_H,
                    gfx_animals_z + off, len);
}

void EpdDriver::drawAnimalScreen(uint8_t animalIndex, bool frameB) {
    if (animalIndex >= ANIMAL_COUNT) return;
    clear(0xFF);
    drawPageIndicator(animalIndex, ANIMAL_COUNT);
    drawAnimalSpriteOnly(animalIndex, frameB);
    drawHLine(16, 183, 154, true);
    const AnimalAsset &asset = ANIMALS[animalIndex];
    drawBitmap1BitZ(0, GFX_ZONE3_Y, GFX_ZONE3_W, GFX_ZONE3_H,
                    gfx_animals_z + asset.name_off, asset.name_len);
}

void EpdDriver::drawCoverScreen() {
    drawBitmap1BitZ(0, 0, EPD_WIDTH, EPD_HEIGHT, gfx_cover_z, GFX_COVER_Z_LEN);
}

void EpdDriver::drawSleepScreen() {
    clear(0xFF);
    drawBitmap1BitZ(0, 0, EPD_WIDTH, EPD_HEIGHT,
                    gfx_animals_z + GFX_SLEEP_Z_OFF, GFX_SLEEP_Z_LEN);
}

void EpdDriver::drawLowBatteryScreen() {
    clear(0xFF);
    // Marco amigable doble con margen seguro de 6 px
    drawRoundedRect(6, 6, 188, 188, 14, false, true);
    drawRoundedRect(7, 7, 186, 186, 13, false, true);
    drawRoundedRect(12, 12, 176, 176, 10, false, true);

    // Pilita grande centrada (x=46..146, y=56..112) + borne positivo derecho
    drawRoundedRect(46, 56, 100, 56, 8, false, true);
    drawRoundedRect(47, 57, 98, 54, 7, false, true);
    drawRoundedRect(48, 58, 96, 52, 6, false, true);
    fillRect(146, 72, 10, 24, true);

    // Rayo simple de carga en el centro de la pila
    for (int i = 0; i < 16; i++) {
        int x = 104 - (i * 12) / 16;
        int y = 66 + i;
        fillRect(x, y, 7, 2, true);
    }
    fillRect(88, 82, 22, 4, true);
    for (int i = 0; i < 16; i++) {
        int x = 102 - (i * 12) / 16;
        int y = 85 + i;
        fillRect(x, y, 7, 2, true);
    }

    // Etiqueta clara "CARGAR" en escala 2 (6 chars * 12 - 2 = 70 px, centrada)
    const char *msg = "CARGAR";
    int ox = (EPD_WIDTH - 70) / 2;
    for (int i = 0; msg[i]; i++) {
        drawGlyph5x7(ox + i * 12, 136, msg[i], true, 2);
    }
}

static inline char getAbcDisplayChar(uint8_t idx) {
    if (idx >= ABC_COUNT || !ABC_ITEMS[idx].letter_keys) return ' ';
    char k = ABC_ITEMS[idx].letter_keys[0];
    if (k >= 'a' && k <= 'z') return (char)(k - 'a' + 'A');
    return k;
}

void EpdDriver::drawAbcHeader(uint8_t abcIndex, uint8_t totalCount) {
    if (totalCount == 0 || abcIndex >= ABC_COUNT) return;

    drawSpellModeIcon(spellModeEnabled);
    drawAbcBadgeMini(16, 5);

    // Carrusel de 5 letras vecinas centrado en x=110
    if (abcIndex > 2) {
        fillRect(50, 9, 2, 2, true);
        fillRect(54, 9, 2, 2, true);
    }
    if (abcIndex >= 2 && (uint8_t)(abcIndex - 2) < ABC_COUNT) {
        drawGlyph5x7(68, 6, getAbcDisplayChar((uint8_t)(abcIndex - 2)), true, 1);
    }
    if (abcIndex >= 1 && (uint8_t)(abcIndex - 1) < ABC_COUNT) {
        drawGlyph5x7(86, 6, getAbcDisplayChar((uint8_t)(abcIndex - 1)), true, 1);
    }

    // Caja negra central para la letra activa (x=103..117, y=4..16)
    fillRect(103, 4, 15, 13, true);
    drawGlyph5x7(108, 7, getAbcDisplayChar(abcIndex), false, 1);

    if ((uint8_t)(abcIndex + 1) < totalCount && (uint8_t)(abcIndex + 1) < ABC_COUNT) {
        drawGlyph5x7(128, 6, getAbcDisplayChar((uint8_t)(abcIndex + 1)), true, 1);
    }
    if ((uint8_t)(abcIndex + 2) < totalCount && (uint8_t)(abcIndex + 2) < ABC_COUNT) {
        drawGlyph5x7(146, 6, getAbcDisplayChar((uint8_t)(abcIndex + 2)), true, 1);
    }
    if ((uint16_t)abcIndex + 2 < (uint16_t)(totalCount - 1)) {
        fillRect(164, 9, 2, 2, true);
        fillRect(168, 9, 2, 2, true);
    }

    // Micro-barra de progreso y=18..19
    int barW = ((int)(abcIndex + 1) * EPD_WIDTH) / (int)totalCount;
    if (barW > EPD_WIDTH) barW = EPD_WIDTH;
    fillRect(0, 18, barW, 2, true);

    drawBatteryIcon(batteryLevel);
    drawHLine(0, EPD_WIDTH - 1, 20, true);
}

// ---- Slots extra del Abecedario (dibujos 2 y 3 por letra, zlib ROM miniz en PROGMEM) ----
static uint8_t s_extraPack[ABC_EXTRA_PACK_BYTES];
static int16_t s_extraKey = -1;

static bool loadExtraSlot(uint8_t abcIndex, uint8_t slot) {
    if (abcIndex >= ABC_COUNT || slot < 1 || slot > 2) return false;
    int16_t key = (int16_t)(abcIndex * 4 + slot);
    if (key == s_extraKey) return true;
    const AbcExtraItem &ex = ABC_EXTRA[abcIndex][slot - 1];
    if (!decompressZlib(gfx_abc_extra_z + ex.gfx_off, ex.gfx_len, s_extraPack, sizeof(s_extraPack))) {
        s_extraKey = -1;
        return false;
    }
    s_extraKey = key;
    return true;
}

void EpdDriver::drawAbcSlotIndicator(uint8_t activeSlot) {
    static const int xs[3] = {22, 36, 50};
    for (uint8_t i = 0; i < 3; i++) {
        if (i == activeSlot) {
            drawCircle(xs[i], 144, 3, true, true);
        } else {
            drawCircle(xs[i], 144, 2, false, true);
        }
    }
}

void EpdDriver::drawAbcZone2(uint8_t abcIndex, bool invertBadge, bool frameB, uint8_t slot) {
    if (abcIndex >= ABC_COUNT) return;
    const AbcAsset &asset = ABC_ITEMS[abcIndex];
    fillRect(0, 22, EPD_WIDTH, 130, false);
    drawBitmap1BitZ(ABC_ZONE2A_X, ABC_ZONE2A_Y, ABC_ZONE2A_W, ABC_ZONE2A_H,
                    gfx_abc_z + asset.badge_off, asset.badge_len);
    if (invertBadge) {
        invertRect(ABC_BADGE_INV_X, ABC_BADGE_INV_Y, ABC_BADGE_INV_W, ABC_BADGE_INV_H);
    }
    if (slot >= 1 && slot <= 2 && loadExtraSlot(abcIndex, slot)) {
        drawBitmap1Bit(ABC_ZONE2B_X, ABC_ZONE2B_Y, ABC_ZONE2B_W, ABC_ZONE2B_H,
                       frameB ? (s_extraPack + ABC_ZONE2B_BYTES) : s_extraPack);
    } else {
        slot = 0;
        uint32_t off = frameB ? asset.fb_off : asset.fa_off;
        uint16_t len = frameB ? asset.fb_len : asset.fa_len;
        drawBitmap1BitZ(ABC_ZONE2B_X, ABC_ZONE2B_Y, ABC_ZONE2B_W, ABC_ZONE2B_H,
                        gfx_abc_z + off, len);
    }
    drawAbcSlotIndicator(slot);
}

void EpdDriver::drawAbcSpriteOnly(uint8_t abcIndex, bool frameB) {
    drawAbcZone2(abcIndex, frameB, frameB);
}

void EpdDriver::drawAbcLetterHighlight(uint8_t abcIndex, int8_t letterPos, uint8_t slot) {
    if (abcIndex >= ABC_COUNT) return;
    struct AbcView {
        uint8_t letter_count;
        const uint8_t *letter_x;
        const uint8_t *letter_w;
    } asset;
    if (slot >= 1 && slot <= 2 && loadExtraSlot(abcIndex, slot)) {
        const AbcExtraItem &ex = ABC_EXTRA[abcIndex][slot - 1];
        asset = {ex.letter_count, ex.letter_x, ex.letter_w};
        drawBitmap1Bit(0, GFX_ZONE3_Y, GFX_ZONE3_W, GFX_ZONE3_H,
                       s_extraPack + (ABC_ZONE2B_BYTES * 2));
    } else {
        const AbcAsset &base = ABC_ITEMS[abcIndex];
        asset = {base.letter_count, base.letter_x, base.letter_w};
        drawBitmap1BitZ(0, GFX_ZONE3_Y, GFX_ZONE3_W, GFX_ZONE3_H,
                        gfx_abc_z + base.name_off, base.name_len);
    }

    if (asset.letter_count == 0) return;

    if (letterPos >= 0 && (uint8_t)letterPos < asset.letter_count) {
        int x0 = asset.letter_x[letterPos];
        int x1 = x0 + asset.letter_w[letterPos] - 1;
        if (x0 < 2) x0 = 2;
        if (x1 > EPD_WIDTH - 3) x1 = EPD_WIDTH - 3;
        drawHLine(x0, x1, 194, true);
        drawHLine(x0, x1, 195, true);
        drawHLine(x0, x1, 196, true);
    } else if (letterPos == -2) {
        int x0 = asset.letter_x[0] - 2;
        int last = asset.letter_count - 1;
        int x1 = asset.letter_x[last] + asset.letter_w[last] + 1;
        if (x0 < 2) x0 = 2;
        if (x1 > EPD_WIDTH - 3) x1 = EPD_WIDTH - 3;

        drawHLine(x0, x1, 194, true);
        drawHLine(x0, x1, 195, true);
        drawHLine(x0, x1, 196, true);

        const int cy = 175;
        for (int d = 0; d <= 4; d++) {
            int half = 4 - d;
            int lx = x0 - 6 + d;
            int rx = x1 + 6 - d;
            for (int dy = -half; dy <= half; dy++) {
                if (lx >= 2) setPixel(lx, cy + dy, true);
                if (rx <= EPD_WIDTH - 3) setPixel(rx, cy + dy, true);
            }
        }
    } else {
        // Reposo: linea fina y discreta de 1 px bajo la primera letra (y=192)
        int x0 = asset.letter_x[0] + 1;
        int x1 = asset.letter_x[0] + asset.letter_w[0] - 2;
        if (x1 < x0) {
            x0 = asset.letter_x[0];
            x1 = x0 + asset.letter_w[0] - 1;
        }
        if (x0 < 2) x0 = 2;
        if (x1 > EPD_WIDTH - 3) x1 = EPD_WIDTH - 3;
        drawHLine(x0, x1, 192, true);
    }
}

void EpdDriver::drawAbcScreen(uint8_t abcIndex, bool frameB, uint8_t slot) {
    if (abcIndex >= ABC_COUNT) return;
    clear(0xFF);
    drawAbcHeader(abcIndex, ABC_COUNT);
    drawAbcZone2(abcIndex, false, frameB, slot);
    drawHLine(16, 183, 154, true);
    drawAbcLetterHighlight(abcIndex, -1, slot);
}

static int pillCharIndex(char ch) {
    if (ch >= '0' && ch <= '9') return (int)(ch - '0');
    if (ch == '+') return 10;
    return -1;
}

static void drawDecompPill(EpdDriver &epdRef, int x, int y, int w, int h, const char *text, bool inverted) {
    if (!text) return;
    if (inverted) {
        epdRef.drawRoundedRect(x, y, w, h, 8, true, true);
    } else {
        epdRef.drawRoundedRect(x, y, w, h, 8, true, false);
        epdRef.drawRoundedRect(x, y, w, h, 8, false, true);
        epdRef.drawRoundedRect(x + 1, y + 1, w - 2, h - 2, 7, false, true);
    }

    int totalW = 0;
    for (const char *p = text; *p; p++) {
        if (*p == ' ') {
            totalW += 5;
        } else {
            int gi = pillCharIndex(*p);
            if (gi >= 0) totalW += NUM_PILL_CHAR_W[gi];
        }
    }

    int tx = x + (w - totalW) / 2;
    int ty = y + (h - NUM_PILL_GLYPH_H) / 2;
    for (const char *p = text; *p; p++) {
        if (*p == ' ') {
            tx += 5;
            continue;
        }
        int gi = pillCharIndex(*p);
        if (gi >= 0) {
            epdRef.drawBitmap1BitColorZ(tx, ty, NUM_PILL_GLYPH_W, NUM_PILL_GLYPH_H,
                                        gfx_num_z + NUM_PILL_GLYPHS[gi].off,
                                        NUM_PILL_GLYPHS[gi].len, !inverted);
            tx += NUM_PILL_CHAR_W[gi];
        }
    }
}

void EpdDriver::drawNumHeader(uint8_t numIndex, uint8_t totalCount) {
    if (totalCount == 0 || numIndex >= NUM_COUNT) return;

    drawSpellModeIcon(spellModeEnabled);
    drawNumBadgeMini(16, 5);

    // Indicador centrado "N/30" (ej. "14/30")
    uint8_t numVal = (uint8_t)(numIndex + 1);
    char label[8];
    snprintf(label, sizeof(label), "%u/%u", (unsigned)numVal, (unsigned)totalCount);
    int len = (int)strlen(label);
    int tw = len * 6 - 1;
    int ox = (EPD_WIDTH - tw) / 2;
    for (int i = 0; i < len; i++) {
        drawGlyph5x7(ox + i * 6, 7, label[i], true, 1);
    }

    // Micro-barra de progreso y=18..19
    int barW = ((int)(numIndex + 1) * EPD_WIDTH) / (int)totalCount;
    if (barW > EPD_WIDTH) barW = EPD_WIDTH;
    fillRect(0, 18, barW, 2, true);

    drawBatteryIcon(batteryLevel);
    drawHLine(0, EPD_WIDTH - 1, 20, true);
}

void EpdDriver::drawNumZone2(uint8_t numIndex, int8_t stepCount) {
    if (numIndex >= NUM_COUNT) return;
    fillRect(0, 22, EPD_WIDTH, 132, false);

    uint8_t numVal = (uint8_t)(numIndex + 1);
    uint8_t tens = (uint8_t)(numVal / 10);
    uint8_t units = (uint8_t)(numVal % 10);
    bool counting = (stepCount >= 0);
    bool allActive = (stepCount == -2);

    if (numVal <= 10) {
        // 1..10: numero grande a la izquierda + manzanas grandes 32x30 a la derecha
        if (numVal < 10) {
            drawBitmap1BitTransparentZ(20, 52, NUM_DIGIT_W, NUM_DIGIT_H,
                                       gfx_num_z + NUM_DIGITS[numVal].off, NUM_DIGITS[numVal].len);
        } else {
            drawBitmap1BitTransparentZ(2, 52, NUM_DIGIT_W, NUM_DIGIT_H,
                                       gfx_num_z + NUM_DIGITS[1].off, NUM_DIGITS[1].len);
            drawBitmap1BitTransparentZ(38, 52, NUM_DIGIT_W, NUM_DIGIT_H,
                                       gfx_num_z + NUM_DIGITS[0].off, NUM_DIGITS[0].len);
        }
        for (int y = 26; y <= 148; y += 4) {
            setPixel(81, y, true);
        }

        int rows = (numVal + 1) / 2;
        int spacingY = (rows >= 5) ? 25 : 27;
        int totalH = (rows - 1) * spacingY + NUM_APPLE_BIG_H;
        int y0 = 22 + (130 - totalH) / 2;
        if (y0 < 22) y0 = 22;

        for (uint8_t i = 0; i < numVal; i++) {
            int col = i & 1;
            int row = i >> 1;
            uint32_t aoff = NUM_APPLE_BIG_IDLE_Z_OFF;
            uint16_t alen = NUM_APPLE_BIG_IDLE_Z_LEN;
            if (allActive || (counting && (int8_t)(i + 1) <= stepCount)) {
                aoff = NUM_APPLE_BIG_ACT_Z_OFF;
                alen = NUM_APPLE_BIG_ACT_Z_LEN;
            } else if (counting) {
                aoff = NUM_APPLE_BIG_DIM_Z_OFF;
                alen = NUM_APPLE_BIG_DIM_Z_LEN;
            }
            drawBitmap1BitTransparentZ(96 + col * 46, y0 + row * spacingY,
                                       NUM_APPLE_BIG_W, NUM_APPLE_BIG_H,
                                       gfx_num_z + aoff, alen);
        }
        return;
    }

    // 11..30 (Propuesta C): banda superior con digitos compactos + capsula grande 10+U/20+U
    drawBitmap1BitTransparentZ(10, 23, NUM_DIGIT_SM_W, NUM_DIGIT_SM_H,
                               gfx_num_z + NUM_DIGITS_SM[tens].off, NUM_DIGITS_SM[tens].len);
    drawBitmap1BitTransparentZ(40, 23, NUM_DIGIT_SM_W, NUM_DIGIT_SM_H,
                               gfx_num_z + NUM_DIGITS_SM[units].off, NUM_DIGITS_SM[units].len);

    char pillText[16];
    int px = 84, py = 32, pw = 108, ph = 30;
    if (numVal == 30) {
        snprintf(pillText, sizeof(pillText), "10+10+10");
        px = 82; py = 33; pw = 112; ph = 28;
    } else if (units == 0) {
        snprintf(pillText, sizeof(pillText), "10 + 10");
    } else {
        snprintf(pillText, sizeof(pillText), "%u + %u", (unsigned)(tens * 10), (unsigned)units);
    }
    bool pillActive = allActive || (counting && stepCount >= 10);
    drawDecompPill(*this, px, py, pw, ph, pillText, pillActive);

    // Separador horizontal punteado en y=73
    for (int x = 10; x < 190; x += 4) {
        setPixel(x, 73, true);
    }

    bool c1Act = allActive || (counting && stepCount >= 10);
    bool c2Act = allActive || (counting && stepCount >= 20);
    bool c3Act = allActive || (counting && stepCount >= 30);

    if (numVal == 20) {
        drawBitmap1BitTransparentZ(3, 96, NUM_CRATE_W, NUM_CRATE_H,
                                   gfx_num_z + (c1Act ? NUM_CRATE_ACT_Z_OFF : NUM_CRATE_IDLE_Z_OFF),
                                   c1Act ? NUM_CRATE_ACT_Z_LEN : NUM_CRATE_IDLE_Z_LEN);
        drawBitmap1BitTransparentZ(101, 96, NUM_CRATE_W, NUM_CRATE_H,
                                   gfx_num_z + (c2Act ? NUM_CRATE_ACT_Z_OFF : NUM_CRATE_IDLE_Z_OFF),
                                   c2Act ? NUM_CRATE_ACT_Z_LEN : NUM_CRATE_IDLE_Z_LEN);
    } else if (numVal == 30) {
        drawBitmap1BitTransparentZ(3, 77, NUM_CRATE_W, NUM_CRATE_H,
                                   gfx_num_z + (c1Act ? NUM_CRATE_ACT_Z_OFF : NUM_CRATE_IDLE_Z_OFF),
                                   c1Act ? NUM_CRATE_ACT_Z_LEN : NUM_CRATE_IDLE_Z_LEN);
        drawBitmap1BitTransparentZ(101, 77, NUM_CRATE_W, NUM_CRATE_H,
                                   gfx_num_z + (c2Act ? NUM_CRATE_ACT_Z_OFF : NUM_CRATE_IDLE_Z_OFF),
                                   c2Act ? NUM_CRATE_ACT_Z_LEN : NUM_CRATE_IDLE_Z_LEN);
        drawBitmap1BitTransparentZ(52, 116, NUM_CRATE_W, NUM_CRATE_H,
                                   gfx_num_z + (c3Act ? NUM_CRATE_ACT_Z_OFF : NUM_CRATE_IDLE_Z_OFF),
                                   c3Act ? NUM_CRATE_ACT_Z_LEN : NUM_CRATE_IDLE_Z_LEN);
    } else {
        // 11..19 (1 cajon) o 21..29 (2 cajones apilados) + separador + unidades 24x24 a la derecha
        if (tens == 1) {
            drawBitmap1BitTransparentZ(6, 96, NUM_CRATE_W, NUM_CRATE_H,
                                       gfx_num_z + (c1Act ? NUM_CRATE_ACT_Z_OFF : NUM_CRATE_IDLE_Z_OFF),
                                       c1Act ? NUM_CRATE_ACT_Z_LEN : NUM_CRATE_IDLE_Z_LEN);
        } else {
            drawBitmap1BitTransparentZ(6, 77, NUM_CRATE_W, NUM_CRATE_H,
                                       gfx_num_z + (c1Act ? NUM_CRATE_ACT_Z_OFF : NUM_CRATE_IDLE_Z_OFF),
                                       c1Act ? NUM_CRATE_ACT_Z_LEN : NUM_CRATE_IDLE_Z_LEN);
            drawBitmap1BitTransparentZ(6, 116, NUM_CRATE_W, NUM_CRATE_H,
                                       gfx_num_z + (c2Act ? NUM_CRATE_ACT_Z_OFF : NUM_CRATE_IDLE_Z_OFF),
                                       c2Act ? NUM_CRATE_ACT_Z_LEN : NUM_CRATE_IDLE_Z_LEN);
        }

        for (int y = 79; y <= 149; y += 4) {
            setPixel(107, y, true);
        }

        int cols = (units <= 4) ? 2 : 3;
        int dx = (units <= 4) ? 34 : 27;
        int dy = (units <= 6) ? 32 : 25;
        int rows = (units + cols - 1) / cols;
        int gridW = (cols - 1) * dx + NUM_APPLE_SM_W;
        int gridH = (rows - 1) * dy + NUM_APPLE_SM_H;
        int x0 = 112 + (86 - gridW) / 2;
        int y0 = 77 + (75 - gridH) / 2;
        if (x0 < 112) x0 = 112;
        if (y0 < 77) y0 = 77;

        int8_t baseTens = (int8_t)(tens * 10);
        for (uint8_t i = 0; i < units; i++) {
            int col = i % cols;
            int row = i / cols;
            uint32_t aoff = NUM_APPLE_SM_IDLE_Z_OFF;
            uint16_t alen = NUM_APPLE_SM_IDLE_Z_LEN;
            if (allActive || (counting && (int8_t)(baseTens + i + 1) <= stepCount)) {
                aoff = NUM_APPLE_SM_ACT_Z_OFF;
                alen = NUM_APPLE_SM_ACT_Z_LEN;
            } else if (counting) {
                aoff = NUM_APPLE_SM_DIM_Z_OFF;
                alen = NUM_APPLE_SM_DIM_Z_LEN;
            }
            drawBitmap1BitTransparentZ(x0 + col * dx, y0 + row * dy,
                                       NUM_APPLE_SM_W, NUM_APPLE_SM_H,
                                       gfx_num_z + aoff, alen);
        }
    }
}

void EpdDriver::drawNumScreen(uint8_t numIndex, int8_t stepCount) {
    if (numIndex >= NUM_COUNT) return;
    clear(0xFF);
    drawNumHeader(numIndex, NUM_COUNT);
    drawNumZone2(numIndex, stepCount);
    drawHLine(16, 183, 155, true);
    drawBitmap1BitZ(0, 160, NUM_NAME_W, NUM_NAME_H,
                    gfx_num_z + NUM_NAMES[numIndex].off, NUM_NAMES[numIndex].len);
}

void EpdDriver::drawSongHeader(uint8_t songIndex, uint8_t totalCount) {
    if (totalCount == 0 || songIndex >= SONG_COUNT) return;

    drawSongBadgeMini(8, 3);

    const int spacing = (totalCount > 6) ? 14 : 16;
    const int activeR = (totalCount > 6) ? 3 : 4;
    const int startX = (EPD_WIDTH - (int)(totalCount - 1) * spacing) / 2;
    const int py = 8;
    for (uint8_t i = 0; i < totalCount; i++) {
        int px = startX + (int)i * spacing;
        if (i == songIndex) {
            drawCircle(px, py, activeR, true, true);
        } else {
            drawCircle(px, py, 2, false, true);
        }
    }

    drawBatteryIcon(batteryLevel);
    drawHLine(0, EPD_WIDTH - 1, 17, true);
}

void EpdDriver::drawSongStage(uint8_t songIndex, uint8_t stage) {
    if (songIndex >= SONG_COUNT) return;
    const SongAsset &song = SONGS[songIndex];
    if (song.frame_count == 0) {
        fillRect(0, SONG_STAGE_Y, SONG_STAGE_W, SONG_STAGE_H, false);
        return;
    }
    uint8_t safeFrame = (stage >= song.frame_count) ? (uint8_t)(song.frame_count - 1) : stage;
    const SongFrame &frame = SONG_FRAMES[song.frame_start + safeFrame];
    uint32_t off = frame.off;
    uint16_t len = frame.len;

    if (len == 0 || len > sizeof(s_songZBuf)) {
        fillRect(0, SONG_STAGE_Y, SONG_STAGE_W, SONG_STAGE_H, false);
        return;
    }

    File f = LittleFS.open(SONG_GFX_ZPK_PATH, "r");
    if (!f || !f.seek(off) || f.read(s_songZBuf, len) != len) {
        if (f) f.close();
        log_w("Escena zpk invalida %s_%u (off=%u len=%u)", song.id, (unsigned)safeFrame, (unsigned)off, (unsigned)len);
        fillRect(0, SONG_STAGE_Y, SONG_STAGE_W, SONG_STAGE_H, false);
        return;
    }
    f.close();

    if (!decompressZlib(s_songZBuf, len, s_bmpScratch, SONG_STAGE_BYTES)) {
        log_w("Error zlib en escena %s_%u", song.id, (unsigned)safeFrame);
        fillRect(0, SONG_STAGE_Y, SONG_STAGE_W, SONG_STAGE_H, false);
        return;
    }
    drawBitmap1Bit(0, SONG_STAGE_Y, SONG_STAGE_W, SONG_STAGE_H, s_bmpScratch);
}

void EpdDriver::drawSongFooter(uint8_t songIndex, int8_t lyricPart) {
    if (songIndex >= SONG_COUNT) return;
    const SongAsset &song = SONGS[songIndex];
    fillRect(0, 146, EPD_WIDTH, EPD_HEIGHT - 146, false);
    drawHLine(12, EPD_WIDTH - 13, 146, true);

    if (lyricPart < 0 || (uint8_t)lyricPart >= song.step_count) {
        drawBitmap1BitZ(0, SONG_LYRIC_Y, SONG_LYRIC_W, SONG_LYRIC_H,
                        gfx_songs_z + song.title_off, song.title_len);
        return;
    }

    const SongStep &step = SONG_STEPS[song.step_start + (uint8_t)lyricPart];
    uint32_t off = step.lyric_off;
    uint16_t len = step.lyric_len;
    if (len == 0 || len > sizeof(s_songZBuf)) {
        drawBitmap1BitZ(0, SONG_LYRIC_Y, SONG_LYRIC_W, SONG_LYRIC_H,
                        gfx_songs_z + song.title_off, song.title_len);
        return;
    }

    File f = LittleFS.open(SONG_GFX_ZPK_PATH, "r");
    if (!f || !f.seek(off) || f.read(s_songZBuf, len) != len) {
        if (f) f.close();
        log_w("Letra zpk invalida %s p%d", song.id, (int)lyricPart);
        drawBitmap1BitZ(0, SONG_LYRIC_Y, SONG_LYRIC_W, SONG_LYRIC_H,
                        gfx_songs_z + song.title_off, song.title_len);
        return;
    }
    f.close();

    if (!decompressZlib(s_songZBuf, len, s_bmpScratch, SONG_LYRIC_BYTES)) {
        log_w("Error zlib en letra %s p%d", song.id, (int)lyricPart);
        drawBitmap1BitZ(0, SONG_LYRIC_Y, SONG_LYRIC_W, SONG_LYRIC_H,
                        gfx_songs_z + song.title_off, song.title_len);
        return;
    }
    drawBitmap1Bit(0, SONG_LYRIC_Y, SONG_LYRIC_W, SONG_LYRIC_H, s_bmpScratch);
}

void EpdDriver::drawSongScreen(uint8_t songIndex, uint8_t stage, int8_t lyricPart) {
    if (songIndex >= SONG_COUNT) return;
    clear(0xFF);
    drawSongHeader(songIndex, SONG_COUNT);
    drawSongStage(songIndex, stage);
    drawSongFooter(songIndex, lyricPart);
}

void EpdDriver::drawModeSplash(AppMode targetMode) {
    if (targetMode == MODE_ABC) {
        drawBitmap1BitZ(0, 0, EPD_WIDTH, EPD_HEIGHT,
                        gfx_abc_z + GFX_SPLASH_ABC_Z_OFF, GFX_SPLASH_ABC_Z_LEN);
    } else if (targetMode == MODE_NUMBERS) {
        drawBitmap1BitZ(0, 0, EPD_WIDTH, EPD_HEIGHT,
                        gfx_num_z + GFX_SPLASH_NUMEROS_Z_OFF, GFX_SPLASH_NUMEROS_Z_LEN);
    } else if (targetMode == MODE_SONGS) {
        drawBitmap1BitZ(0, 0, EPD_WIDTH, EPD_HEIGHT,
                        gfx_songs_z + GFX_SPLASH_CANCIONES_Z_OFF, GFX_SPLASH_CANCIONES_Z_LEN);
    } else {
        drawBitmap1BitZ(0, 0, EPD_WIDTH, EPD_HEIGHT,
                        gfx_abc_z + GFX_SPLASH_ANIMALES_Z_OFF, GFX_SPLASH_ANIMALES_Z_LEN);
    }
}
