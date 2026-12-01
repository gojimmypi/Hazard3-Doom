/* SPDX-License-Identifier: Apache-2.0 */
#ifndef HAZARD3_SECURE_GATE_H
#define HAZARD3_SECURE_GATE_H
#include <stddef.h>
#include <stdint.h>

#define SECURE_HEADER_SIZE 256u
#define SECURE_APP_CAPACITY 0xf000u
#define SECURE_STAGE_SIZE 0x10000u
#define SECURE_APP_ADDRESS 0x20400000u
#define SECURE_STAGE_ADDRESS 0x20500000u
#define SECURE_BOOT_ADDRESS 0x20600000u

enum secure_result {
    SECURE_OK = 0,
    SECURE_BAD_LENGTH = 1,
    SECURE_BAD_MAGIC = 2,
    SECURE_BAD_PAYLOAD = 3,
    SECURE_BAD_IMAGE = 4,
    SECURE_BAD_HASH = 5,
    SECURE_BAD_SIGNATURE = 6,
    SECURE_BAD_FLAGS = 7,
    SECURE_BAD_COPY = 8,
    SECURE_PANIC = 9,
    SECURE_CHECKING = 10
};

typedef enum secure_result (*secure_verify_fn)(uint8_t *image, size_t payload_size);
/* The stage and destination must be disjoint, fixed-size buffers owned by the
 * caller. No concurrent writers are permitted during verification/handoff. */
enum secure_result secure_prepare(uint8_t *stage, size_t stage_size,
    uint8_t *destination, size_t capacity, secure_verify_fn verify);
#endif
