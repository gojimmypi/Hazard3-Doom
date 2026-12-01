/* SPDX-License-Identifier: Apache-2.0 */
#include <stdio.h>
#include "pattern.h"

int main(void)
{
    uint8_t leds = 0u;
    unsigned int step;

    puts("Host blinky simulation (not authenticated firmware)");
    for (step = 0u; step < 16u; ++step) {
        leds = blinky_next(leds);
        printf("LEDs: 0x%02X\n", (unsigned int)leds);
    }
    return 0;
}
