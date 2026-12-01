/* SPDX-License-Identifier: Apache-2.0 */
#include <stdio.h>
#include "pattern.h"

int main(void)
{
    unsigned int input;
    unsigned int step;
    uint8_t leds = 0u;
    const uint8_t expected[] = {1u, 2u, 4u, 8u, 16u, 32u, 64u, 128u};

    for (step = 0u; step < 24u; ++step) {
        leds = blinky_next(leds);
        if (leds != expected[step % 8u]) {
            fprintf(stderr, "Pattern failure at step %u\n", step);
            return 1;
        }
    }
    /* Exhaustively test all possible uint8_t inputs, including invalid states. */
    for (input = 0u; input < 256u; ++input) {
        uint8_t result = 1u;
        unsigned int index;
        for (index = 0u; index < 7u; ++index) {
            if (input == expected[index]) {
                result = expected[index + 1u];
            }
        }
        if (blinky_next((uint8_t)input) != result) {
            fprintf(stderr, "Unexpected transition for input %u\n", input);
            return 1;
        }
    }
    puts("PASS: 24 pattern steps and all 256 input states");
    return 0;
}
