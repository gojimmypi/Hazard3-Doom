/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "gate.h"
#include "hal.h"

#define GPIO_OUT (*(volatile uint32_t *)0x40008000u)
volatile uint32_t secure_status;
extern enum secure_result secure_verify(uint8_t *image, size_t payload_size);

/* No flash operations are supported in this volatile demonstration. */
void hal_init(void) { }
void hal_flash_unlock(void) { }
void hal_flash_lock(void) { }
int hal_flash_write(uint32_t address, const uint8_t *data, int len)
{
    (void)address; (void)data; (void)len;
    return -1;
}
int hal_flash_erase(uint32_t address, int len)
{
    (void)address; (void)len;
    return -1;
}
void hal_prepare_boot(void) { }

__attribute__((noreturn)) void secure_reject(void)
{
    GPIO_OUT = 0xa5u;
    for (;;) { __asm__ volatile ("nop"); }
}

static void secure_panic(void)
{
    secure_status = SECURE_PANIC;
    secure_reject();
    for (;;) { }
}

void secure_main(void)
{
    enum secure_result result;
    void (*application)(void) = (void (*)(void))(uintptr_t)SECURE_APP_ADDRESS;
    hal_init();
    secure_status = SECURE_CHECKING;
    GPIO_OUT = 0u;
    result = secure_prepare((uint8_t *)(uintptr_t)SECURE_STAGE_ADDRESS,
        SECURE_STAGE_SIZE, (uint8_t *)(uintptr_t)SECURE_APP_ADDRESS,
        SECURE_APP_CAPACITY, secure_verify);
    secure_status = (uint32_t)result;
    if (result != SECURE_OK) {
        secure_reject();
    }
    /* Only the authenticated, fixed-address payload may be executed. */
    hal_prepare_boot();
    __asm__ volatile ("fence rw,rw\n\tfence.i" ::: "memory");
    application();
    secure_panic();
}
