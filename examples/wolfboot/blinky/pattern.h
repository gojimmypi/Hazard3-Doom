/* SPDX-License-Identifier: Apache-2.0 */
#ifndef BLINKY_PATTERN_H
#define BLINKY_PATTERN_H

#include <stdint.h>

/* One step of the eight-LED walking pattern. */
uint8_t blinky_next(uint8_t current);

#endif
