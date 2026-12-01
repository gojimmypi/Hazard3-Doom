/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "gate.h"
#include <wolfssl/wolfcrypt/settings.h>
#include "loader.h"
#include "image.h"
#include <string.h>

#if !defined(WOLFBOOT_SIGN_ED25519) || !defined(WOLFBOOT_HASH_SHA256) || \
    defined(WOLFBOOT_NO_SIGN) || defined(WOLFBOOT_SKIP_BOOT_VERIFY)
#error This example requires ED25519/SHA256 signature verification
#endif
#if IMAGE_HEADER_SIZE != SECURE_HEADER_SIZE
#error Mismatched manifest size
#endif

enum secure_result secure_verify(uint8_t *image, size_t payload_size)
{
    struct wolfBoot_image descriptor;
    memset(&descriptor, 0, sizeof(descriptor));
    descriptor.hdr = image;
    if (wolfBoot_open_image_address(&descriptor, image) != 0 ||
        descriptor.fw_size != payload_size ||
        wolfBoot_get_blob_type(image) != (HDR_IMG_TYPE_AUTH_ED25519 | HDR_IMG_TYPE_APP)) {
        return SECURE_BAD_IMAGE;
    }
    if (wolfBoot_verify_integrity(&descriptor) != 0) {
        return SECURE_BAD_HASH;
    }
    if (wolfBoot_verify_authenticity(&descriptor) != 0) {
        return SECURE_BAD_SIGNATURE;
    }
    if (descriptor.hdr_ok != 1u || descriptor.sha_ok != 1u ||
        descriptor.signature_ok != 1u) {
        return SECURE_BAD_FLAGS;
    }
    PART_SANITY_CHECK(&descriptor);
    return SECURE_OK;
}
