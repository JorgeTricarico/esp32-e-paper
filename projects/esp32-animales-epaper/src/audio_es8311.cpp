#include "audio_es8311.h"
#include <Wire.h>
#include <LittleFS.h>
#ifdef ENABLE_SD_FALLBACK
#include <SD.h>
#include <SPI.h>
#endif

// Decodificador MP3 compacto en C puro (CC0 public domain)
#define MINIMP3_ONLY_MP3
#define MINIMP3_NO_SIMD
#define MINIMP3_IMPLEMENTATION
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wall"
#pragma GCC diagnostic ignored "-Wextra"
#pragma GCC diagnostic ignored "-Wunused-function"
#include "minimp3.h"
#pragma GCC diagnostic pop

// Buffers estaticos en BSS para no cargar el stack de taskAudio (6144 B)
static mp3dec_t s_mp3Dec;
static uint8_t s_mp3InBuf[4096];
static int16_t s_mp3PcmBuf[MINIMP3_MAX_SAMPLES_PER_FRAME];
static int16_t s_mp3StereoBuf[MINIMP3_MAX_SAMPLES_PER_FRAME * 2];

// Indice en RAM/PSRAM del bundle data/audio_pack.bin (formato APK1)
static const char *AUDIO_PACK_PATH = "/audio_pack.bin";
struct __attribute__((packed)) AudioPackEntry {
    char key[28];
    uint32_t offset;
    uint32_t length;
};
static AudioPackEntry *s_audioPackIndex = nullptr;
static uint16_t s_audioPackCount = 0;

static void loadAudioPackIndex() {
    if (s_audioPackIndex) {
        free(s_audioPackIndex);
        s_audioPackIndex = nullptr;
        s_audioPackCount = 0;
    }
    File f = LittleFS.open(AUDIO_PACK_PATH, "r");
    if (!f) {
        log_w("Bundle %s no encontrado; usando archivos sueltos", AUDIO_PACK_PATH);
        return;
    }
    uint8_t hdr[8];
    if (f.read(hdr, sizeof(hdr)) != sizeof(hdr) || memcmp(hdr, "APK1", 4) != 0) {
        log_e("Cabecera APK1 invalida en %s", AUDIO_PACK_PATH);
        f.close();
        return;
    }
    uint16_t count = (uint16_t)(hdr[4] | (hdr[5] << 8));
    if (count == 0 || count > 1024) {
        f.close();
        return;
    }
    size_t idxBytes = (size_t)count * sizeof(AudioPackEntry);
    AudioPackEntry *buf = psramFound()
                              ? (AudioPackEntry *)ps_malloc(idxBytes)
                              : (AudioPackEntry *)malloc(idxBytes);
    if (!buf) buf = (AudioPackEntry *)malloc(idxBytes);
    if (!buf || f.read((uint8_t *)buf, idxBytes) != idxBytes) {
        if (buf) free(buf);
        f.close();
        log_e("Error leyendo indice APK1 (%u bytes)", (unsigned)idxBytes);
        return;
    }
    f.close();
    s_audioPackIndex = buf;
    s_audioPackCount = count;
    log_i("Indice audio_pack.bin cargado: %u clips (%u B)", (unsigned)count, (unsigned)idxBytes);
}

static void normalizeAudioPackKey(const char *path, char *out, size_t outLen) {
    out[0] = '\0';
    if (!path || outLen == 0) return;
    size_t n = strlen(path);
    if (n >= 4 && (strcmp(path + n - 4, ".wav") == 0 || strcmp(path + n - 4, ".adp") == 0)) {
        n -= 4;
    }
    if (n >= outLen) n = outLen - 1;
    memcpy(out, path, n);
    out[n] = '\0';
}

static bool lookupAudioPack(const char *path, uint32_t &outOff, uint32_t &outLen) {
    if (!s_audioPackIndex || s_audioPackCount == 0 || !path) return false;
    char key[28];
    normalizeAudioPackKey(path, key, sizeof(key));
    if (key[0] == '\0') return false;

    int lo = 0;
    int hi = (int)s_audioPackCount - 1;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        int cmp = strncmp(key, s_audioPackIndex[mid].key, sizeof(AudioPackEntry::key));
        if (cmp == 0) {
            outOff = s_audioPackIndex[mid].offset;
            outLen = s_audioPackIndex[mid].length;
            return true;
        }
        if (cmp < 0) hi = mid - 1;
        else lo = mid + 1;
    }
    return false;
}

AudioEs8311 audio;

static uint8_t calcVolumeReg(uint8_t volume) {
    if (volume == 0) return 0x00;
    if (volume > 100) volume = 100;
    // 100% -> 192 (0 dBFS limpio sin saturar el altavoz 1W/8ohm)
    if (volume <= 50) {
        return (uint8_t)(80 + ((int)volume * 95) / 50);
    }
    int reg = 175 + (((int)volume - 50) * 17) / 50;
    return (uint8_t)(reg > 192 ? 192 : reg);
}

AudioEs8311::AudioEs8311()
    : initialized(false), currentVolume(85), lastSampleRate(AUDIO_DEFAULT_SAMPLE_RATE),
      sessionActive(false), ampActive(false), dmaHasAudio(false), abortRequested(false) {}

AudioEs8311::~AudioEs8311() {
    powerOff();
}

bool AudioEs8311::writeReg(uint8_t reg, uint8_t val) {
    Wire.beginTransmission(ES8311_I2C_ADDR);
    Wire.write(reg);
    Wire.write(val);
    return (Wire.endTransmission() == 0);
}

void AudioEs8311::powerOn() {
    pinMode(PIN_AUDIO_PWR, OUTPUT);
    digitalWrite(PIN_AUDIO_PWR, AUDIO_PWR_ON);
    pinMode(PIN_AUDIO_PA, OUTPUT);
    digitalWrite(PIN_AUDIO_PA, AUDIO_PA_OFF); // PA apagado hasta reproducir
    delay(15);
}

void AudioEs8311::powerOff() {
    enableSpeakerAmp(false);
    mute(true);
    digitalWrite(PIN_AUDIO_PWR, AUDIO_PWR_OFF);
}

void AudioEs8311::enableSpeakerAmp(bool enable) {
    digitalWrite(PIN_AUDIO_PA, enable ? AUDIO_PA_ON : AUDIO_PA_OFF);
    ampActive = enable;
}

void AudioEs8311::beginSession() {
    sessionActive = true;
}

void AudioEs8311::drainDma() {
    if (abortRequested) {
        i2s_zero_dma_buffer(I2S_NUM_0);
        dmaHasAudio = false;
        return;
    }
    if (!dmaHasAudio) {
        return;
    }
    int16_t zeros[512];
    memset(zeros, 0, sizeof(zeros));
    size_t bytesWritten = 0;
    for (int f = 0; f < 17 && !abortRequested; f++) {
        i2s_write(I2S_NUM_0, zeros, sizeof(zeros), &bytesWritten, pdMS_TO_TICKS(150));
    }
    i2s_zero_dma_buffer(I2S_NUM_0);
    dmaHasAudio = false;
}

void AudioEs8311::flushDma() {
    if (ampActive && dmaHasAudio && !abortRequested) {
        drainDma();
    }
}

void AudioEs8311::endSession() {
    sessionActive = false;
    if (ampActive) {
        drainDma();
        enableSpeakerAmp(false);
        mute(true);
    }
}

void AudioEs8311::requestAbort() {
    abortRequested = true;
}

void AudioEs8311::clearAbort() {
    abortRequested = false;
}

bool AudioEs8311::initCodecRegisters() {
    writeReg(0x44, 0x08);
    writeReg(0x44, 0x08);

    // Soft reset & Power-on
    if (!writeReg(0x00, 0x1F)) return false;
    delay(20);
    writeReg(0x00, 0x00);
    writeReg(0x00, 0x80);

    // Clocks (MCLK/BCLK/DAC)
    writeReg(0x01, 0x3F);
    writeReg(0x02, 0x00);
    writeReg(0x03, 0x10);
    writeReg(0x04, 0x10);
    writeReg(0x05, 0x00);
    writeReg(0x06, 0x03); // BCLK div = 4
    writeReg(0x07, 0x00);
    writeReg(0x08, 0xFF);

    // 16-bit Standard I2S
    writeReg(0x09, 0x0C);
    writeReg(0x0A, 0x0C);

    // System Power & DAC output
    writeReg(0x0B, 0x00);
    writeReg(0x0C, 0x00);
    writeReg(0x0D, 0x01);
    writeReg(0x0E, 0x02);
    writeReg(0x10, 0x1F);
    writeReg(0x11, 0x7F);
    writeReg(0x12, 0x00);
    writeReg(0x13, 0x10);
    writeReg(0x14, 0x1A);

    writeReg(0x37, 0x08);
    writeReg(0x45, 0x00);

    setVolume(currentVolume);
    mute(true); // Silencio hasta reproducir
    return true;
}

bool AudioEs8311::initI2S() {
    i2s_config_t i2s_config = {
        .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX),
        .sample_rate = AUDIO_DEFAULT_SAMPLE_RATE,
        .bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT,
        .channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT,
        .communication_format = I2S_COMM_FORMAT_STAND_I2S,
        .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
        .dma_buf_count = 8,
        .dma_buf_len = 512,
        .use_apll = false,
        .tx_desc_auto_clear = true,
        .fixed_mclk = 0
    };

    i2s_pin_config_t pin_config = {
        .mck_io_num = PIN_I2S_MCLK,
        .bck_io_num = PIN_I2S_BCLK,
        .ws_io_num = PIN_I2S_WS,
        .data_out_num = PIN_I2S_DOUT,
        .data_in_num = PIN_I2S_DIN
    };

    if (i2s_driver_install(I2S_NUM_0, &i2s_config, 0, nullptr) != ESP_OK) {
        return false;
    }
    if (i2s_set_pin(I2S_NUM_0, &pin_config) != ESP_OK) {
        return false;
    }
    i2s_set_clk(I2S_NUM_0, AUDIO_DEFAULT_SAMPLE_RATE, I2S_BITS_PER_SAMPLE_16BIT, I2S_CHANNEL_STEREO);
    return true;
}

bool AudioEs8311::begin(uint8_t volume) {
    currentVolume = volume;
    powerOn();
    Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL, I2C_FREQ_HZ);

    if (!initCodecRegisters()) {
        log_e("ES8311 no responde en I2C 0x%02X", ES8311_I2C_ADDR);
        return false;
    }
    if (!initI2S()) {
        log_e("Fallo inicializando I2S_NUM_0");
        return false;
    }

    loadAudioPackIndex();
    initialized = true;
    log_i("ES8311 listo (Vol=%u%%, PA apagado en reposo)", currentVolume);
    return true;
}

void AudioEs8311::setVolume(uint8_t volume) {
    currentVolume = (volume > 100) ? 100 : volume;
    writeReg(0x32, calcVolumeReg(currentVolume));
}

void AudioEs8311::mute(bool enable) {
    writeReg(0x31, enable ? 0x60 : 0x00);
}

static const int8_t kImaIndexTable[16] = {
    -1, -1, -1, -1, 2, 4, 6, 8,
    -1, -1, -1, -1, 2, 4, 6, 8
};

static const int16_t kImaStepTable[89] = {
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17,
    19, 21, 23, 25, 28, 31, 34, 37, 41, 45,
    50, 55, 60, 66, 73, 80, 88, 97, 107, 118,
    130, 143, 157, 173, 190, 209, 230, 253, 279, 307,
    337, 371, 408, 449, 494, 544, 598, 658, 724, 796,
    876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066,
    2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358,
    5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899,
    15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767
};

static inline int16_t decodeImaNibble(uint8_t nibble, int32_t &predictor, int32_t &stepIndex) {
    int32_t step = kImaStepTable[stepIndex];
    int32_t delta = step >> 3;
    if (nibble & 4) delta += step;
    if (nibble & 2) delta += step >> 1;
    if (nibble & 1) delta += step >> 2;
    if (nibble & 8) predictor -= delta;
    else predictor += delta;

    if (predictor > 32767) predictor = 32767;
    else if (predictor < -32768) predictor = -32768;

    stepIndex += kImaIndexTable[nibble & 0x0F];
    if (stepIndex < 0) stepIndex = 0;
    else if (stepIndex > 88) stepIndex = 88;

    return (int16_t)predictor;
}

static void buildAdpSiblingPath(const char *path, char *out, size_t outLen) {
    out[0] = '\0';
    if (!path) return;
    size_t n = strlen(path);
    if (n >= 4 && strcmp(path + n - 4, ".wav") == 0 && n + 1 <= outLen) {
        memcpy(out, path, n - 4);
        memcpy(out + n - 4, ".adp", 5);
    }
}

static bool openAudioFileFromStorage(const char *path, File &outFile) {
    uint32_t packOff = 0, packLen = 0;
    if (lookupAudioPack(path, packOff, packLen)) {
        outFile = LittleFS.open(AUDIO_PACK_PATH, "r");
        if (outFile && outFile.seek(packOff)) return true;
        if (outFile) outFile.close();
    }

    outFile = LittleFS.open(path, "r");
#ifdef ENABLE_SD_FALLBACK
    if (!outFile) outFile = SD.open(path, FILE_READ);
#endif
    if (outFile) return true;

    char adpPath[96];
    buildAdpSiblingPath(path, adpPath, sizeof(adpPath));
    if (adpPath[0] != '\0') {
        outFile = LittleFS.open(adpPath, "r");
#ifdef ENABLE_SD_FALLBACK
        if (!outFile) outFile = SD.open(adpPath, FILE_READ);
#endif
        if (outFile) return true;
    }
    return false;
}

bool AudioEs8311::fileExists(const char *path) {
    if (!path) return false;
    uint32_t packOff = 0, packLen = 0;
    if (lookupAudioPack(path, packOff, packLen)) return true;
    if (LittleFS.exists(path)) return true;
#ifdef ENABLE_SD_FALLBACK
    if (SD.exists(path)) return true;
#endif
    char adpPath[96];
    buildAdpSiblingPath(path, adpPath, sizeof(adpPath));
    if (adpPath[0] != '\0') {
        if (LittleFS.exists(adpPath)) return true;
#ifdef ENABLE_SD_FALLBACK
        if (SD.exists(adpPath)) return true;
#endif
    }
    return false;
}

void AudioEs8311::prepareOutputForRate(uint32_t sampleRate) {
    if (sampleRate != lastSampleRate) {
        if (ampActive && dmaHasAudio && !abortRequested) {
            drainDma();
        }
        i2s_set_clk(I2S_NUM_0, sampleRate, I2S_BITS_PER_SAMPLE_16BIT, I2S_CHANNEL_STEREO);
        lastSampleRate = sampleRate;
    }
    if (!ampActive) {
        int16_t silence[512];
        memset(silence, 0, sizeof(silence));
        size_t bytesWritten = 0;
        mute(false);
        enableSpeakerAmp(true);
        vTaskDelay(pdMS_TO_TICKS(45)); // Soft-start completo del NS4150B
        for (int w = 0; w < 4; w++) {
            i2s_write(I2S_NUM_0, silence, sizeof(silence), &bytesWritten, portMAX_DELAY);
        }
    }
}

void AudioEs8311::finishPlayback() {
    if (!sessionActive || abortRequested) {
        drainDma();
        enableSpeakerAmp(false);
        mute(true);
    }
}

static bool parseWavHeader(File &f, uint32_t &sampleRate, uint16_t &channels, uint32_t &dataBytes) {
    size_t basePos = f.position();
    uint8_t hdr[44];
    if (f.read(hdr, sizeof(hdr)) != sizeof(hdr)) return false;
    if (memcmp(hdr, "RIFF", 4) != 0 || memcmp(hdr + 8, "WAVE", 4) != 0) return false;

    channels = (uint16_t)(hdr[22] | (hdr[23] << 8));
    sampleRate = (uint32_t)(hdr[24] | (hdr[25] << 8) | (hdr[26] << 16) | (hdr[27] << 24));
    uint16_t bits = (uint16_t)(hdr[34] | (hdr[35] << 8));
    if (bits != 16 || (channels != 1 && channels != 2)) return false;
    if (sampleRate < 8000 || sampleRate > 48000) return false;

    // Buscar chunk 'data' (soporta headers extendidos y padding RIFF par)
    f.seek(basePos + 12);
    uint8_t chunkHdr[8];
    while (f.read(chunkHdr, 8) == 8) {
        uint32_t sz = (uint32_t)(chunkHdr[4] | (chunkHdr[5] << 8) | (chunkHdr[6] << 16) | (chunkHdr[7] << 24));
        if (memcmp(chunkHdr, "data", 4) == 0) {
            dataBytes = sz;
            return true;
        }
        uint32_t skip = sz + (sz & 1U);
        f.seek(f.position() + skip);
    }
    return false;
}

static bool parseAdpHeader(File &f, uint32_t &sampleRate, uint32_t &sampleCount) {
    uint8_t hdr[12];
    if (f.read(hdr, sizeof(hdr)) != sizeof(hdr)) return false;
    if (memcmp(hdr, "ADP1", 4) != 0) return false;
    sampleRate = (uint32_t)(hdr[4] | (hdr[5] << 8) | (hdr[6] << 16) | (hdr[7] << 24));
    sampleCount = (uint32_t)(hdr[8] | (hdr[9] << 8) | (hdr[10] << 16) | (hdr[11] << 24));
    if (sampleRate < 8000 || sampleRate > 48000) return false;
    return (sampleCount > 0);
}

uint32_t AudioEs8311::playAdpcmStream(File &f, AudioProgressCallback onProgress, void *ctx) {
    uint32_t sampleRate = AUDIO_DEFAULT_SAMPLE_RATE;
    uint32_t sampleCount = 0;
    if (!parseAdpHeader(f, sampleRate, sampleCount)) {
        log_e("Cabecera ADP1 invalida");
        return 0;
    }

    prepareOutputForRate(sampleRate);

    const size_t ADPCM_BUF_BYTES = 128; // 256 muestras por bloque
    uint8_t adpcmBuf[ADPCM_BUF_BYTES];
    int16_t stereoBuf[ADPCM_BUF_BYTES * 4];
    size_t bytesWritten = 0;

    int32_t predictor = 0;
    int32_t stepIndex = 0;
    uint32_t totalSamplesPlayed = 0;
    int32_t lastDs = -1;

    while (totalSamplesPlayed < sampleCount && !abortRequested) {
        uint32_t remainingSamples = sampleCount - totalSamplesPlayed;
        size_t maxBytes = (size_t)min((uint32_t)ADPCM_BUF_BYTES, (remainingSamples + 1) / 2);
        int nRead = f.read(adpcmBuf, maxBytes);
        if (nRead <= 0) break;

        size_t chunkSamples = 0;
        for (int bIdx = 0; bIdx < nRead && totalSamplesPlayed < sampleCount; bIdx++) {
            uint8_t b = adpcmBuf[bIdx];
            int16_t s0 = decodeImaNibble(b & 0x0F, predictor, stepIndex);
            stereoBuf[chunkSamples * 2] = s0;
            stereoBuf[chunkSamples * 2 + 1] = s0;
            chunkSamples++;
            totalSamplesPlayed++;

            if (totalSamplesPlayed < sampleCount) {
                int16_t s1 = decodeImaNibble((b >> 4) & 0x0F, predictor, stepIndex);
                stereoBuf[chunkSamples * 2] = s1;
                stereoBuf[chunkSamples * 2 + 1] = s1;
                chunkSamples++;
                totalSamplesPlayed++;
            }
        }

        if (chunkSamples == 0) break;
        i2s_write(I2S_NUM_0, stereoBuf, chunkSamples * 4, &bytesWritten, portMAX_DELAY);
        dmaHasAudio = true;

        if (onProgress != nullptr && !abortRequested) {
            uint8_t pct = (uint8_t)min(100ULL, (totalSamplesPlayed * 100ULL) / sampleCount);
            uint16_t ds = (uint16_t)min(65535ULL, ((uint64_t)totalSamplesPlayed * 10ULL) / sampleRate);
            if ((int32_t)ds > lastDs) {
                lastDs = (int32_t)ds;
                onProgress(pct, ds, ctx);
            }
        }
    }

    finishPlayback();
    return (uint32_t)((totalSamplesPlayed * 1000ULL) / sampleRate);
}

uint32_t AudioEs8311::playAdpcmFileSlice(const char *path, uint32_t offset, uint32_t byteLen,
                                         uint32_t sampleCount, uint32_t sampleRate) {
    if (!initialized || !path || byteLen == 0 || sampleCount == 0 || abortRequested) return 0;
    if (sampleRate < 8000 || sampleRate > 48000) sampleRate = AUDIO_DEFAULT_SAMPLE_RATE;

    File f = LittleFS.open(path, "r");
    if (!f) {
        log_w("Audio slice no encontrado: %s", path);
        return 0;
    }
    if (!f.seek(offset)) {
        f.close();
        return 0;
    }

    prepareOutputForRate(sampleRate);

    uint8_t adpcmBuf[128];
    int16_t stereoBuf[256 * 4];
    size_t bytesWritten = 0;
    int32_t predictor = 0;
    int32_t stepIndex = 0;
    uint32_t remainingBytes = byteLen;
    uint32_t totalSamplesPlayed = 0;

    while (remainingBytes > 0 && totalSamplesPlayed < sampleCount && !abortRequested) {
        size_t toRead = min((size_t)remainingBytes, sizeof(adpcmBuf));
        int nRead = f.read(adpcmBuf, toRead);
        if (nRead <= 0) break;
        remainingBytes -= (uint32_t)nRead;

        size_t chunkSamples = 0;
        for (int i = 0; i < nRead && totalSamplesPlayed < sampleCount; i++) {
            for (int half = 0; half < 2 && totalSamplesPlayed < sampleCount; half++) {
                uint8_t nibble = half ? ((adpcmBuf[i] >> 4) & 0x0F) : (adpcmBuf[i] & 0x0F);
                int16_t s = decodeImaNibble(nibble, predictor, stepIndex);
                stereoBuf[chunkSamples * 2] = s;
                stereoBuf[chunkSamples * 2 + 1] = s;
                chunkSamples++;
                totalSamplesPlayed++;
            }
        }
        if (chunkSamples == 0) break;
        i2s_write(I2S_NUM_0, stereoBuf, chunkSamples * 4, &bytesWritten, portMAX_DELAY);
        dmaHasAudio = true;
    }

    f.close();
    finishPlayback();
    return (uint32_t)((totalSamplesPlayed * 1000ULL) / sampleRate);
}

uint32_t AudioEs8311::playAdpcmFile(const char *path, AudioProgressCallback onProgress, void *ctx) {
    if (!initialized || !path || abortRequested) return 0;

    File f;
    if (!openAudioFileFromStorage(path, f)) {
        log_w("Audio ADP no encontrado: %s", path);
        return 0;
    }

    uint32_t playedMs = playAdpcmStream(f, onProgress, ctx);
    f.close();
    return playedMs;
}

uint32_t AudioEs8311::playMp3File(const char *path, AudioProgressCallback onProgress, void *ctx) {
    if (!initialized || !path || abortRequested) return 0;

    File f = LittleFS.open(path, "r");
    if (!f) {
        log_w("Audio MP3 no encontrado: %s", path);
        return 0;
    }

    size_t totalBytes = f.size();
    if (totalBytes == 0) {
        f.close();
        return 0;
    }

    mp3dec_init(&s_mp3Dec);
    size_t inFill = 0;
    size_t bytesConsumed = 0;
    bool eof = false;
    bool ratePrepared = false;
    uint32_t sampleRate = AUDIO_DEFAULT_SAMPLE_RATE;
    uint32_t totalSamplesPlayed = 0;
    int32_t lastDs = -1;
    size_t bytesWritten = 0;

    while (!abortRequested) {
        if (!eof && inFill < 1536) {
            int nRead = f.read(s_mp3InBuf + inFill, sizeof(s_mp3InBuf) - inFill);
            if (nRead > 0) {
                inFill += (size_t)nRead;
            } else {
                eof = true;
            }
        }
        if (inFill == 0) break;

        mp3dec_frame_info_t info;
        int samples = mp3dec_decode_frame(&s_mp3Dec, s_mp3InBuf, (int)inFill, s_mp3PcmBuf, &info);
        if (info.frame_bytes == 0) {
            if (eof || inFill >= sizeof(s_mp3InBuf)) break;
            continue;
        }

        bytesConsumed += (size_t)info.frame_bytes;
        inFill -= (size_t)info.frame_bytes;
        if (inFill > 0) {
            memmove(s_mp3InBuf, s_mp3InBuf + info.frame_bytes, inFill);
        }

        if (samples > 0 && !abortRequested) {
            if (!ratePrepared) {
                sampleRate = (info.hz >= 8000 && info.hz <= 48000) ? (uint32_t)info.hz : AUDIO_DEFAULT_SAMPLE_RATE;
                prepareOutputForRate(sampleRate);
                ratePrepared = true;
            }
            if (info.channels == 1) {
                for (int i = 0; i < samples; i++) {
                    int16_t s = s_mp3PcmBuf[i];
                    s_mp3StereoBuf[i * 2] = s;
                    s_mp3StereoBuf[i * 2 + 1] = s;
                }
            } else {
                memcpy(s_mp3StereoBuf, s_mp3PcmBuf, (size_t)samples * 4);
            }
            i2s_write(I2S_NUM_0, s_mp3StereoBuf, (size_t)samples * 4, &bytesWritten, portMAX_DELAY);
            dmaHasAudio = true;
            totalSamplesPlayed += (uint32_t)samples;

            if (onProgress != nullptr && !abortRequested) {
                uint8_t pct = (uint8_t)min(100ULL, ((uint64_t)bytesConsumed * 100ULL) / (uint64_t)totalBytes);
                uint16_t ds = (uint16_t)min(65535ULL, ((uint64_t)totalSamplesPlayed * 10ULL) / sampleRate);
                if ((int32_t)ds > lastDs) {
                    lastDs = (int32_t)ds;
                    onProgress(pct, ds, ctx);
                }
            }
        }
    }

    f.close();
    finishPlayback();
    return (uint32_t)((totalSamplesPlayed * 1000ULL) / sampleRate);
}

uint32_t AudioEs8311::playWavFile(const char *path) {
    if (!initialized || !path || abortRequested) return 0;

    File f;
    if (!openAudioFileFromStorage(path, f)) {
        log_w("Audio no encontrado: %s", path);
        return 0;
    }

    size_t startPos = f.position();
    uint8_t magic[4] = {0};
    if (f.read(magic, sizeof(magic)) == sizeof(magic) && memcmp(magic, "ADP1", 4) == 0) {
        f.seek(startPos);
        uint32_t playedMs = playAdpcmStream(f, nullptr, nullptr);
        f.close();
        return playedMs;
    }
    f.seek(startPos);

    uint32_t sampleRate = AUDIO_DEFAULT_SAMPLE_RATE;
    uint16_t channels = 1;
    uint32_t dataBytes = 0;
    if (!parseWavHeader(f, sampleRate, channels, dataBytes)) {
        log_e("Cabecera WAV invalida en %s", path);
        f.close();
        return 0;
    }

    prepareOutputForRate(sampleRate);

    const size_t CHUNK_SAMPLES = 256;
    int16_t monoBuf[CHUNK_SAMPLES];
    int16_t stereoBuf[CHUNK_SAMPLES * 2];
    size_t bytesWritten = 0;

    uint32_t remaining = dataBytes;
    uint32_t totalSamplesPlayed = 0;

    while (remaining > 0 && !abortRequested) {
        if (channels == 1) {
            size_t toRead = min((size_t)remaining, sizeof(monoBuf));
            int nRead = f.read((uint8_t *)monoBuf, toRead);
            if (nRead <= 0) break;
            size_t samples = (size_t)nRead / 2;
            for (size_t i = 0; i < samples; i++) {
                stereoBuf[i * 2] = monoBuf[i];
                stereoBuf[i * 2 + 1] = monoBuf[i];
            }
            i2s_write(I2S_NUM_0, stereoBuf, samples * 4, &bytesWritten, portMAX_DELAY);
            dmaHasAudio = true;
            totalSamplesPlayed += samples;
            remaining -= (uint32_t)nRead;
        } else {
            size_t toRead = min((size_t)remaining, sizeof(stereoBuf));
            int nRead = f.read((uint8_t *)stereoBuf, toRead);
            if (nRead <= 0) break;
            i2s_write(I2S_NUM_0, stereoBuf, (size_t)nRead, &bytesWritten, portMAX_DELAY);
            dmaHasAudio = true;
            totalSamplesPlayed += (uint32_t)nRead / 4;
            remaining -= (uint32_t)nRead;
        }
    }

    finishPlayback();
    f.close();

    return (uint32_t)((totalSamplesPlayed * 1000ULL) / sampleRate);
}

uint32_t AudioEs8311::playAdpcmProgmem(const uint8_t *data, uint32_t byteLen, uint32_t sampleCount,
                                       uint32_t sampleRate) {
    if (!initialized || !data || byteLen == 0 || sampleCount == 0 || abortRequested) return 0;
    if (sampleRate < 8000 || sampleRate > 48000) sampleRate = AUDIO_DEFAULT_SAMPLE_RATE;

    prepareOutputForRate(sampleRate);

    const size_t CHUNK_SAMPLES = 256;
    int16_t stereoBuf[CHUNK_SAMPLES * 2];
    size_t bytesWritten = 0;

    int32_t predictor = 0;
    int32_t stepIndex = 0;
    uint32_t byteIdx = 0;
    uint32_t totalSamplesPlayed = 0;
    uint8_t curByte = 0;
    bool highNibble = false;

    while (totalSamplesPlayed < sampleCount && !abortRequested) {
        size_t chunkSamples = 0;
        while (chunkSamples < CHUNK_SAMPLES && totalSamplesPlayed < sampleCount && !abortRequested) {
            if (!highNibble) {
                if (byteIdx >= byteLen) break;
                curByte = pgm_read_byte(data + byteIdx++);
            }
            uint8_t nibble = highNibble ? ((curByte >> 4) & 0x0F) : (curByte & 0x0F);
            highNibble = !highNibble;

            int16_t s = decodeImaNibble(nibble, predictor, stepIndex);
            stereoBuf[chunkSamples * 2] = s;
            stereoBuf[chunkSamples * 2 + 1] = s;
            chunkSamples++;
            totalSamplesPlayed++;
        }

        if (chunkSamples == 0) break;
        i2s_write(I2S_NUM_0, stereoBuf, chunkSamples * 4, &bytesWritten, portMAX_DELAY);
        dmaHasAudio = true;
    }

    finishPlayback();
    return (uint32_t)((totalSamplesPlayed * 1000ULL) / sampleRate);
}
