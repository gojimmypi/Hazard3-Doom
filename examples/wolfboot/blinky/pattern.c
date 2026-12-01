/* SPDX-License-Identifier: Apache-2.0 */
#include "pattern.h"

uint8_t blinky_next(uint8_t current)
{
    if (current == 0u || current >= 0x80u) {
        return 1u;
    }
    if ((current & (uint8_t)(current - 1u)) != 0u) {
        return 1u;
    }
    return (uint8_t)(current << 1u);
}
