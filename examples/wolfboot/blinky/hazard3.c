/* SPDX-License-Identifier: Apache-2.0 */
#include <stdint.h>
#include "pattern.h"

/* GPIO and timer addresses match the Hazard3-Doom resident monitor. */
#define GPIO_OUT (*(volatile uint32_t *)0x40008000u)
#define TIMER_MTIME (*(volatile uint32_t *)0x40000008u)
#define BLINK_INTERVAL_TICKS 250000u

void blinky_main(void)
{
    uint8_t leds = 0u;

    /* The running resident monitor has already enabled the timer. */
    for (;;) {
        uint32_t start;

        leds = blinky_next(leds);
        GPIO_OUT = (uint32_t)leds;
        start = TIMER_MTIME;
        /* Unsigned subtraction also handles low-word timer wraparound. */
        while ((uint32_t)(TIMER_MTIME - start) < BLINK_INTERVAL_TICKS) {
            /* Poll without interrupts. */
        }
    }
}
