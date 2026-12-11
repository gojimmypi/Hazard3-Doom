#include <stdint.h>
#include "usb_dfu_runtime.h"

#define RETURN_REQUEST (*(volatile uint32_t *)(uintptr_t)0x84000000u)
#define RETURN_MAGIC 0x44554652u /* RFUD, fixed request; no address supplied */

void _dfu_tick(void) {}

void main(void)
{
    usb_init(&ulx5m_runtime_desc);
    usb_dfu_runtime_init(0);
    usb_connect();
    while (!usb_dfu_runtime_detach_requested())
        usb_poll();

    /* EP0 completion was observed before disconnect. The independent 25 MHz
     * sequencer supplies the minimum disconnect interval and owns warmboot. */
    usb_disconnect();
    RETURN_REQUEST = RETURN_MAGIC;
    while (1) { }
}
