#include "usb_dfu_runtime.h"
#include "usb_dfu_proto.h"

static uint8_t runtime_interface;
static bool detach_requested;

static bool detach_done(struct usb_xfer *xfer)
{
    (void)xfer;
    /* Only a successful EP0 status-stage ACK may trigger reconfiguration. */
    detach_requested = true;
    return true;
}

static enum usb_fnd_resp runtime_request(struct usb_ctrl_req *req,
                                         struct usb_xfer *xfer)
{
    if (req->bmRequestType != 0x21u && req->bmRequestType != 0xa1u)
        return USB_FND_CONTINUE;
    if (req->wIndex != runtime_interface)
        return USB_FND_CONTINUE;
    if (usb_get_state() != USB_DS_CONFIGURED)
        return USB_FND_ERROR;

    switch (req->wRequestAndType) {
    case USB_RT_DFU_DETACH:
        if (req->wLength || req->wValue > 1000u || detach_requested)
            return USB_FND_ERROR;
        xfer->len = 0;
        xfer->cb_done = detach_done;
        return USB_FND_SUCCESS;
    case USB_RT_DFU_GETSTATUS:
        if (req->wValue || req->wLength != 6u)
            return USB_FND_ERROR;
        xfer->data[0] = OK;
        xfer->data[1] = xfer->data[2] = xfer->data[3] = 0;
        xfer->data[4] = detach_requested ? appDETACH : appIDLE;
        xfer->data[5] = 0;
        xfer->len = 6;
        return USB_FND_SUCCESS;
    case USB_RT_DFU_GETSTATE:
        if (req->wValue || req->wLength != 1u)
            return USB_FND_ERROR;
        xfer->data[0] = detach_requested ? appDETACH : appIDLE;
        xfer->len = 1;
        return USB_FND_SUCCESS;
    default:
        /* Runtime never accepts download, upload, abort or clear-status. */
        return USB_FND_ERROR;
    }
}

static enum usb_fnd_resp runtime_set_intf(const struct usb_intf_desc *base,
                                          const struct usb_intf_desc *sel)
{
    if (base->bInterfaceNumber != runtime_interface)
        return USB_FND_CONTINUE;
    return sel->bAlternateSetting == 0 ? USB_FND_SUCCESS : USB_FND_ERROR;
}

static enum usb_fnd_resp runtime_get_intf(const struct usb_intf_desc *base,
                                          uint8_t *alt)
{
    if (base->bInterfaceNumber != runtime_interface)
        return USB_FND_CONTINUE;
    *alt = 0;
    return USB_FND_SUCCESS;
}

static struct usb_fn_drv runtime_driver = {
    .ctrl_req = runtime_request,
    .set_intf = runtime_set_intf,
    .get_intf = runtime_get_intf,
};

void usb_dfu_runtime_init(uint8_t interface_number)
{
    runtime_interface = interface_number;
    detach_requested = false;
    usb_register_function_driver(&runtime_driver);
}

bool usb_dfu_runtime_detach_requested(void)
{
    return detach_requested;
}
