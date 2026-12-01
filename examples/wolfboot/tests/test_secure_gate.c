/* SPDX-License-Identifier: Apache-2.0 */
#include "gate.h"
#include <stdio.h>
#include <string.h>

static uint8_t stage[SECURE_STAGE_SIZE];
static uint8_t app[SECURE_APP_CAPACITY];
static unsigned calls;
static enum secure_result verdict;

static void write32(uint8_t *p, uint32_t n)
{
    unsigned i;
    for (i = 0; i < 4u; ++i) { p[i] = (uint8_t)(n >> (8u * i)); }
}
static enum secure_result mock_verify(uint8_t *image, size_t size)
{
    ++calls;
    if (image != stage + 4u || size != 3u) { return SECURE_BAD_IMAGE; }
    return verdict;
}
static void setup(void)
{
    memset(stage, 0, sizeof(stage));
    memset(app, 0x55, sizeof(app));
    write32(stage, SECURE_HEADER_SIZE + 3u);
    write32(stage + 4u, 0x464c4f57u);
    write32(stage + 8u, 3u);
    stage[4u + SECURE_HEADER_SIZE] = 1u;
    stage[5u + SECURE_HEADER_SIZE] = 2u;
    stage[6u + SECURE_HEADER_SIZE] = 3u;
    calls = 0;
    verdict = SECURE_OK;
}
static int run(enum secure_result expected, unsigned expected_calls)
{
    size_t i;
    enum secure_result actual = secure_prepare(stage, sizeof(stage), app, sizeof(app), mock_verify);
    if (actual != expected || calls != expected_calls) { return 1; }
    for (i = 0; i < sizeof(app); ++i) {
        uint8_t wanted = 0x55u;
        if (expected == SECURE_OK && i < 3u) { wanted = (uint8_t)(i + 1u); }
        if (app[i] != wanted) { return 1; }
    }
    return 0;
}
#define CHECK(expr) do { if (!(expr)) { fprintf(stderr, "FAIL line %d\n", __LINE__); return 1; } } while (0)
int main(void)
{
    setup(); CHECK(run(SECURE_OK, 1u) == 0);
    setup(); write32(stage, 0u); CHECK(run(SECURE_BAD_LENGTH, 0u) == 0);
    setup(); write32(stage, 0xffffffffu); CHECK(run(SECURE_BAD_LENGTH, 0u) == 0);
    setup(); stage[4] ^= 1u; CHECK(run(SECURE_BAD_MAGIC, 0u) == 0);
    setup(); write32(stage + 8, 4u); CHECK(run(SECURE_BAD_PAYLOAD, 0u) == 0);
    setup(); write32(stage + 8, 0xffffffffu); CHECK(run(SECURE_BAD_PAYLOAD, 0u) == 0);
    setup(); write32(stage, SECURE_HEADER_SIZE + 2u); CHECK(run(SECURE_BAD_PAYLOAD, 0u) == 0);
    setup(); verdict = SECURE_BAD_IMAGE; CHECK(run(verdict, 1u) == 0);
    setup(); verdict = SECURE_BAD_HASH; CHECK(run(verdict, 1u) == 0);
    setup(); verdict = SECURE_BAD_SIGNATURE; CHECK(run(verdict, 1u) == 0);
    setup(); verdict = SECURE_BAD_FLAGS; CHECK(run(verdict, 1u) == 0);
    puts("PASS: 11 gate cases (mock verifier; no cryptography)");
    return 0;
}
