#ifndef USB_DFU_RUNTIME_H
#define USB_DFU_RUNTIME_H

#include "usb.h"

/* Register after usb_init(). The application owns disconnect and reboot. */
void usb_dfu_runtime_init(uint8_t interface_number);
bool usb_dfu_runtime_detach_requested(void);

extern const struct usb_stack_descriptors ulx5m_runtime_desc;

#endif
