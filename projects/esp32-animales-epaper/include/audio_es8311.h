#ifndef AUDIO_ES8311_H
#define AUDIO_ES8311_H

#include <Arduino.h>
#include <FS.h>
#include <driver/i2s.h>
#include "board_pins.h"

#define AUDIO_DEFAULT_SAMPLE_RATE 16000

typedef void (*AudioProgressCallback)(uint8_t percent, uint16_t elapsedDs, void *ctx);

/**
 * Driver I2C + I2S para codec ES8311 y amplificador NS4150B.
 * Habilita PA_EN (GPIO 46) unicamente durante la reproduccion para
 * evitar ruido blanco (hiss) en reposo y ahorrar bateria.
 */
class AudioEs8311 {
public:
    AudioEs8311();
    ~AudioEs8311();

    bool begin(uint8_t volume = 85);
    void powerOn();
    void powerOff();
    void setVolume(uint8_t volume); // 0..100
    void mute(bool enable);

    // Verifica si existe el archivo de audio (acepta fallback automatico .wav -> .adp)
    bool fileExists(const char *path);

    // Reproduce un archivo WAV PCM o ADP (IMA-ADPCM) desde LittleFS (con fallback opcional a SD)
    // Retorna la duracion reproducida en ms (0 si fallo).
    uint32_t playWavFile(const char *path);

    // Reproduce un archivo binario ADP1 (IMA-ADPCM 4-bit) desde LittleFS/SD con progreso 0..100%
    uint32_t playAdpcmFile(const char *path, AudioProgressCallback onProgress = nullptr, void *ctx = nullptr);

    // Reproduce un archivo MP3 mono/estereo desde LittleFS usando minimp3 con progreso 0..100%
    uint32_t playMp3File(const char *path, AudioProgressCallback onProgress = nullptr, void *ctx = nullptr);

    // Reproduce audio comprimido IMA-ADPCM 4-bit desde PROGMEM (Flash)
    // Retorna la duracion reproducida en ms (0 si fallo).
    uint32_t playAdpcmProgmem(const uint8_t *data, uint32_t byteLen, uint32_t sampleCount,
                              uint32_t sampleRate = AUDIO_DEFAULT_SAMPLE_RATE);

    // Reproduce un tramo IMA-ADPCM crudo (sin cabecera) dentro de un archivo binario de LittleFS
    uint32_t playAdpcmFileSlice(const char *path, uint32_t offset, uint32_t byteLen,
                                uint32_t sampleCount, uint32_t sampleRate);

    // Mantiene el amplificador activo entre reproducciones consecutivas (deletreo/cancion)
    void beginSession();
    void endSession();
    // Drena las muestras ya escritas en DMA sin repetir silencio si no hay audio pendiente
    void flushDma();
    void requestAbort();
    void clearAbort();

private:
    bool initialized;
    uint8_t currentVolume;
    uint32_t lastSampleRate;
    bool sessionActive;
    bool ampActive;
    bool dmaHasAudio;
    volatile bool abortRequested;

    bool writeReg(uint8_t reg, uint8_t val);
    bool initCodecRegisters();
    bool initI2S();
    void enableSpeakerAmp(bool enable);
    void drainDma();
    void prepareOutputForRate(uint32_t sampleRate);
    void finishPlayback();
    uint32_t playAdpcmStream(File &f, AudioProgressCallback onProgress, void *ctx);
};

extern AudioEs8311 audio;

#endif // AUDIO_ES8311_H
