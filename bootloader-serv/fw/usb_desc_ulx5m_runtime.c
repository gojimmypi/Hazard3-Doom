/*
 * USB DFU runtime descriptor for standalone ULX5M-GS development.
 * VID:PID below is inherited from ULX3S firmware for local bench testing;
 * it is NOT a registered ULX5M product identity. Do not distribute unchanged.
 * Runtime accepts DETACH only; it has no flash access.
 */
#include "usb.h"

#define NUM_ELEMENTS(a) (sizeof(a) / sizeof((a)[0]))

static const struct {
    struct usb_conf_desc conf;
    struct usb_intf_desc intf;
    struct usb_dfu_desc dfu;
} __attribute__((packed)) runtime_conf = {
    .conf = {
        .bLength = sizeof(struct usb_conf_desc),
        .bDescriptorType = USB_DT_CONF,
        .wTotalLength = sizeof(runtime_conf),
        .bNumInterfaces = 1,
        .bConfigurationValue = 1,
        .iConfiguration = 0,
        .bmAttributes = 0x80,
        .bMaxPower = 0x32,
    },
    .intf = {
        .bLength = sizeof(struct usb_intf_desc),
        .bDescriptorType = USB_DT_INTF,
        .bInterfaceNumber = 0,
        .bAlternateSetting = 0,
        .bNumEndpoints = 0,
        .bInterfaceClass = 0xfe,
        .bInterfaceSubClass = 0x01,
        .bInterfaceProtocol = 0x01,
        .iInterface = 0,
    },
    .dfu = {
        .bLength = sizeof(struct usb_dfu_desc),
        .bDescriptorType = USB_DT_DFU,
        .bmAttributes = 0x08, /* bitWillDetach; no upload/download in runtime */
        .wDetachTimeOut = 1000,
        .wTransferSize = 64,
        .bcdDFUVersion = 0x0110,
    },
};

/* English (US) and a distinct bench product string. */
static const struct usb_str_desc runtime_lang = {
    .bLength = 4,
    .bDescriptorType = USB_DT_STR,
    .wString = { 0x0409 },
};

static const struct usb_str_desc runtime_product = {
    .bLength = 42, /* 20 UTF-16LE code units */
    .bDescriptorType = USB_DT_STR,
    .wString = {
        'U', 'L', 'X', '5', 'M', '-', 'G', 'S', ' ', 'D', 'F', 'U',
        ' ', 'R', 'u', 'n', 't', 'i', 'm', 'e',
    },
};

static const struct usb_str_desc * const runtime_str_list[] = {
    &runtime_lang,
    &runtime_product,
};

static const struct usb_dev_desc runtime_dev = {
    .bLength = sizeof(struct usb_dev_desc),
    .bDescriptorType = USB_DT_DEV,
    .bcdUSB = 0x0200,
    .bDeviceClass = 0,
    .bDeviceSubClass = 0,
    .bDeviceProtocol = 0,
    .bMaxPacketSize0 = 64,
    .idVendor = 0x1d50,
    .idProduct = 0x614b,
    .bcdDevice = 0x0100,
    .iManufacturer = 0,
    .iProduct = 1,
    .iSerialNumber = 0,
    .bNumConfigurations = 1,
};

static const struct usb_conf_desc * const runtime_conf_list[] = {
    &runtime_conf.conf,
};

const struct usb_stack_descriptors ulx5m_runtime_desc = {
    .dev = &runtime_dev,
    .bos = 0,
    .conf = runtime_conf_list,
    .n_conf = NUM_ELEMENTS(runtime_conf_list),
    .str = runtime_str_list,
    .n_str = NUM_ELEMENTS(runtime_str_list),
};
