#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "usb_dfu_runtime.h"
#include "usb_dfu_proto.h"

static struct usb_fn_drv *registered;
static enum usb_dev_state device_state = USB_DS_CONFIGURED;

void usb_register_function_driver(struct usb_fn_drv *driver)
{
    registered = driver;
}

enum usb_dev_state usb_get_state(void)
{
    return device_state;
}

static uint8_t data[64];
static struct usb_xfer xfer;

static enum usb_fnd_resp request(uint16_t type, uint16_t value,
                                 uint16_t interface, uint16_t len)
{
    struct usb_ctrl_req req = {
        .wRequestAndType = type, .wValue = value,
        .wIndex = interface, .wLength = len,
    };
    memset(&xfer, 0, sizeof(xfer));
    memset(data, 0xcc, sizeof(data));
    xfer.data = data;
    xfer.len = sizeof(data);
    return registered->ctrl_req(&req, &xfer);
}

int main(void)
{
    const struct usb_stack_descriptors *desc = &ulx5m_runtime_desc;
    const struct usb_conf_desc *conf = desc->conf[0];
    const struct usb_intf_desc *intf = (const void *)((const uint8_t *)conf + conf->bLength);
    const struct usb_dfu_desc *dfu = (const void *)((const uint8_t *)intf + intf->bLength);
    assert(desc->dev->idVendor == 0x1d50 && desc->dev->idProduct == 0x614b);
    assert(desc->dev->bcdDevice == 0x0100 && desc->n_conf == 1);
    assert(conf->wTotalLength == 27 && conf->bNumInterfaces == 1);
    assert(intf->bInterfaceClass == 0xfe && intf->bInterfaceSubClass == 1);
    assert(intf->bInterfaceProtocol == 1 && intf->bNumEndpoints == 0);
    assert(dfu->bmAttributes == 8 && dfu->wDetachTimeOut == 1000);
    assert(dfu->wTransferSize == 64 && dfu->bcdDFUVersion == 0x0110);
    assert(desc->str[1]->bLength == 42);

    usb_dfu_runtime_init(0);
    assert(registered && !usb_dfu_runtime_detach_requested());
    uint8_t alt = 0xff;
    struct usb_intf_desc invalid = *intf;
    invalid.bAlternateSetting = 1;
    assert(registered->set_intf(intf, intf) == USB_FND_SUCCESS);
    assert(registered->set_intf(intf, &invalid) == USB_FND_ERROR);
    assert(registered->get_intf(intf, &alt) == USB_FND_SUCCESS && alt == 0);
    assert(request(USB_RT_DFU_GETSTATUS, 0, 0, 6) == USB_FND_SUCCESS);
    assert(xfer.len == 6 && !memcmp(data, (uint8_t[6]){0}, 6));
    assert(request(USB_RT_DFU_GETSTATE, 0, 0, 1) == USB_FND_SUCCESS);
    assert(xfer.len == 1 && data[0] == appIDLE);
    assert(request(USB_RT_DFU_GETSTATE, 1, 0, 1) == USB_FND_ERROR);
    assert(request(USB_RT_DFU_GETSTATUS, 0, 0, 5) == USB_FND_ERROR);
    assert(request(USB_RT_DFU_DETACH, 1000, 1, 0) == USB_FND_CONTINUE);
    assert(request(USB_RT_DFU_DETACH, 1000, 0, 1) == USB_FND_ERROR);
    assert(request(USB_RT_DFU_DETACH, 1001, 0, 0) == USB_FND_ERROR);
    assert(request(USB_RT_DFU_DNLOAD, 0, 0, 64) == USB_FND_ERROR);
    assert(request(USB_RT_DFU_UPLOAD, 0, 0, 64) == USB_FND_ERROR);
    assert(request(USB_RT_DFU_CLRSTATUS, 0, 0, 0) == USB_FND_ERROR);
    assert(request(USB_RT_DFU_ABORT, 0, 0, 0) == USB_FND_ERROR);
    assert(request(USB_RT_GET_STATUS_DEV, 0, 0, 2) == USB_FND_CONTINUE);
    device_state = USB_DS_ADDRESS;
    assert(request(USB_RT_DFU_DETACH, 1000, 0, 0) == USB_FND_ERROR);
    device_state = USB_DS_CONFIGURED;

    /* SETUP accepted but an aborted/unacknowledged status stage must not reboot. */
    assert(request(USB_RT_DFU_DETACH, 1000, 0, 0) == USB_FND_SUCCESS);
    assert(xfer.len == 0 && xfer.cb_done && !usb_dfu_runtime_detach_requested());
    assert(request(USB_RT_DFU_GETSTATE, 0, 0, 1) == USB_FND_SUCCESS);
    assert(data[0] == appIDLE && !usb_dfu_runtime_detach_requested());
    assert(request(USB_RT_DFU_DETACH, 1000, 0, 0) == USB_FND_SUCCESS);
    assert(xfer.cb_done(&xfer) && usb_dfu_runtime_detach_requested());
    assert(request(USB_RT_DFU_GETSTATE, 0, 0, 1) == USB_FND_SUCCESS);
    assert(data[0] == appDETACH);
    assert(request(USB_RT_DFU_DETACH, 1000, 0, 0) == USB_FND_ERROR);
    usb_dfu_runtime_init(2);
    assert(!usb_dfu_runtime_detach_requested());
    assert(request(USB_RT_DFU_GETSTATE, 0, 0, 1) == USB_FND_CONTINUE);
    assert(request(USB_RT_DFU_GETSTATE, 0, 2, 1) == USB_FND_SUCCESS);
    puts("[PASS] runtime descriptors, request validation and ACK-gated DETACH");
    return 0;
}
