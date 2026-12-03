/* Copyright (C) 2026 gojimmypi
 * SPDX-License-Identifier: GPL-3.0-or-later
 * Freestanding RISC-V analysis fixture, not a hardware-specific application.
 * _start initializes a scratch stack and calls a real C application loop.
 */
#include <stdint.h>

__asm__(".section .text.start,\"ax\",@progbits\n"
        ".global _start\n_start:\n"
        "li sp, 0x20000\ncall firmware_main\n1: j 1b\n"
        ".previous\n");

static volatile uint32_t state[32] = {1};
static volatile uint32_t ticks = 1;
static const uint32_t polynomial = 0xedb88320u;

__attribute__((noinline)) uint32_t checksum(uint32_t seed, uint32_t value)
{
    seed ^= value;
    for (unsigned bit = 0; bit < 32; ++bit)
        seed = (seed >> 1) ^ ((0u - (seed & 1u)) & polynomial);
    return seed;
}

__attribute__((noinline)) uint32_t sample(uint32_t tick)
{
    uint32_t x = tick ^ 0x12345678u;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}

__attribute__((noinline)) void process(uint32_t tick)
{
    uint32_t sum = 0;
    for (unsigned i = 0; i < 32; ++i) {
        uint32_t v = sample(tick + i);
        state[i] = v;
        sum = checksum(sum, v);
    }
    state[0] = sum;
}

__attribute__((noinline, noreturn)) void firmware_main(void)
{
    for (;;) {
        process(ticks);
        ++ticks;
    }
}
