/* SPDX-License-Identifier: Apache-2.0 */
#include "gate.h"

static uint32_t read_le32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
           ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

enum secure_result secure_prepare(uint8_t *stage, size_t stage_size,
    uint8_t *destination, size_t capacity, secure_verify_fn verify)
{
    uint8_t *image;
    uint8_t *payload;
    uint32_t image_size;
    uint32_t payload_size;
    size_t i;
    enum secure_result result;

    if (stage == NULL || destination == NULL || verify == NULL ||
        stage_size != SECURE_STAGE_SIZE || capacity != SECURE_APP_CAPACITY) {
        return SECURE_BAD_LENGTH;
    }
    image_size = read_le32(stage);
    if (image_size <= SECURE_HEADER_SIZE || image_size > stage_size - 4u) {
        return SECURE_BAD_LENGTH;
    }
    image = stage + 4u;
    if (read_le32(image) != 0x464c4f57u) {
        return SECURE_BAD_MAGIC;
    }
    payload_size = read_le32(image + 4u);
    if (payload_size == 0u || payload_size > capacity ||
        payload_size != image_size - SECURE_HEADER_SIZE) {
        return SECURE_BAD_PAYLOAD;
    }
    result = verify(image, payload_size);
    if (result != SECURE_OK) {
        return result;
    }
    payload = image + SECURE_HEADER_SIZE;
    for (i = 0; i < payload_size; ++i) {
        destination[i] = payload[i];
    }
    for (i = 0; i < payload_size; ++i) {
        if (destination[i] != payload[i]) {
            return SECURE_BAD_COPY;
        }
    }
    return SECURE_OK;
}
