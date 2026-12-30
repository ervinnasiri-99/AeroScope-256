/*
 * AeroScope-256 — Zero-IC Dual 8-bit R-2R DAC Parallel Driver for Raspberry Pi 4
 * Aksu Ucak Bakim MTAL — 10. Sinif Dijital Elektrik Atolyesi Projesi
 *
 * Uses /dev/gpiomem (no root required if user is in 'gpio' group) to write
 * all 16 bits (8-bit X + 8-bit Y) simultaneously via BCM2711 GPSET0 / GPCLR0.
 */

#define _POSIX_C_SOURCE 200809L

#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>

#define BLOCK_SIZE (4 * 1024)
#define GPSET0_OFFSET 7   /* 0x1C / 4 */
#define GPCLR0_OFFSET 10  /* 0x28 / 4 */

/* BCM GPIO Pin Mapping (LSB -> MSB) */
static const int X_PINS[8] = {4, 5, 6, 7, 8, 9, 10, 11};
static const int Y_PINS[8] = {12, 13, 16, 17, 18, 19, 20, 21};

static volatile uint32_t *gpio_map = NULL;
static uint32_t all_dac_mask = 0;
static volatile int stop_flag = 0;

/* Precomputed lookup tables for instant 1-cycle bitmask building */
static uint32_t x_lut[256];
static uint32_t y_lut[256];

static void build_luts(void) {
    all_dac_mask = 0;
    for (int bit = 0; bit < 8; bit++) {
        all_dac_mask |= (1u << X_PINS[bit]);
        all_dac_mask |= (1u << Y_PINS[bit]);
    }
    for (int val = 0; val < 256; val++) {
        uint32_t xm = 0;
        uint32_t ym = 0;
        for (int bit = 0; bit < 8; bit++) {
            if (val & (1 << bit)) {
                xm |= (1u << X_PINS[bit]);
                ym |= (1u << Y_PINS[bit]);
            }
        }
        x_lut[val] = xm;
        y_lut[val] = ym;
    }
}

static void set_pin_output(int pin) {
    int reg = pin / 10;
    int shift = (pin % 10) * 3;
    uint32_t val = gpio_map[reg];
    val &= ~(7u << shift); /* clear FSEL bits */
    val |= (1u << shift);  /* set as OUTPUT (001) */
    gpio_map[reg] = val;
}

int dac_init(void) {
    if (gpio_map != NULL) {
        return 0;
    }

    int fd = open("/dev/gpiomem", O_RDWR | O_SYNC);
    if (fd < 0) {
        perror("AeroScope-256: failed to open /dev/gpiomem");
        return -1;
    }

    void *map = mmap(NULL, BLOCK_SIZE, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);

    if (map == MAP_FAILED) {
        perror("AeroScope-256: mmap failed");
        return -2;
    }

    gpio_map = (volatile uint32_t *)map;
    build_luts();

    for (int i = 0; i < 8; i++) {
        set_pin_output(X_PINS[i]);
        set_pin_output(Y_PINS[i]);
    }

    /* Center beam at (128, 128) */
    uint32_t set_mask = x_lut[128] | y_lut[128];
    uint32_t clr_mask = all_dac_mask & ~set_mask;
    gpio_map[GPSET0_OFFSET] = set_mask;
    gpio_map[GPCLR0_OFFSET] = clr_mask;

    return 0;
}

static inline void write_xy_fast(uint8_t x, uint8_t y) {
    uint32_t set_mask = x_lut[x] | y_lut[y];
    uint32_t clr_mask = all_dac_mask & ~set_mask;
    gpio_map[GPSET0_OFFSET] = set_mask;
    gpio_map[GPCLR0_OFFSET] = clr_mask;
}

void dac_write_xy(uint8_t x, uint8_t y) {
    if (!gpio_map) return;
    write_xy_fast(x, y);
}

void dac_request_stop(void) {
    stop_flag = 1;
}

static inline uint64_t now_ns(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000ULL + (uint64_t)ts.tv_nsec;
}

int dac_render_frame(const uint8_t *xs, const uint8_t *ys, int count,
                     int sample_rate_hz, int repeats) {
    if (!gpio_map || !xs || !ys || count <= 0) {
        return -1;
    }
    if (sample_rate_hz < 1000) sample_rate_hz = 1000;
    if (sample_rate_hz > 2000000) sample_rate_hz = 2000000;
    if (repeats < 1) repeats = 1;

    uint64_t step_ns = 1000000000ULL / (uint64_t)sample_rate_hz;
    stop_flag = 0;

    uint64_t next_tick = now_ns();
    for (int r = 0; r < repeats && !stop_flag; r++) {
        for (int i = 0; i < count && !stop_flag; i++) {
            write_xy_fast(xs[i], ys[i]);
            next_tick += step_ns;
            while (now_ns() < next_tick) {
                /* Tight busy-wait for jitter-free DSO X-Y timing */
            }
        }
    }
    return 0;
}

void dac_cleanup(void) {
    if (gpio_map) {
        gpio_map[GPCLR0_OFFSET] = all_dac_mask;
        munmap((void *)gpio_map, BLOCK_SIZE);
        gpio_map = NULL;
    }
}
