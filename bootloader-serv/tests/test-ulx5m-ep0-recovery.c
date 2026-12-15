/* Exercise the real EP0 firmware against RAM-backed USB descriptors. */
#include <assert.h>
#include <string.h>
#include "usb_hw.h"
#include "usb_priv.h"
#include "usb_ep0_diag.h"

static struct usb_core regs;
static struct usb_ep_pair ep;
volatile struct usb_core *usb_regs = &regs;
volatile struct usb_ep_pair *usb_ep_regs = &ep;
struct usb_stack g_usb;
static unsigned logs, abandoned, completed, dispatches;
static struct usb_ctrl_req setup;
static uint8_t reply[64];

int printf(const char *fmt, ...) { (void)fmt; ++logs; return 0; }
void usb_data_read(void *dst, unsigned src_ofs, int len)
{
    assert(src_ofs == 64 && len == sizeof(setup));
    memcpy(dst, &setup, sizeof(setup));
}
void usb_data_write(unsigned dst_ofs, const void *src, int len)
{
    assert(dst_ofs == 0 && len >= 0 && len <= (int)sizeof(reply));
    memcpy(reply, src, len);
}
static bool old_done(struct usb_xfer *x) { (void)x; ++abandoned; return true; }
static bool new_done(struct usb_xfer *x) { (void)x; ++completed; return true; }
enum usb_fnd_resp usb_dispatch_ctrl_req(struct usb_ctrl_req *req, struct usb_xfer *xfer)
{
    assert(req->bRequest == 0x5b);
    ++dispatches;
    memset(xfer->data, 0x5a, 32);
    xfer->len = 32;
    xfer->cb_done = new_done;
    return USB_FND_SUCCESS;
}
int main(void)
{
    uint8_t diag[16];
    unsigned i;
    usb_ep0_reset();
    for (i = 0; i < 1000; ++i) {
        /* New SETUP arrives before the previous status stage completed. */
        g_usb.ctrl.state = STATUS_DONE_OUT;
        g_usb.ctrl.xfer.cb_done = old_done;
        ep.in.bd[0].csr = USB_BD_STATE_RDY_DATA | 32;
        ep.out.bd[0].csr = USB_BD_STATE_RDY_DATA | 64;
        ep.out.bd[1].csr = USB_BD_STATE_DONE_OK | USB_BD_IS_SETUP | 10;
        setup = (struct usb_ctrl_req){.bmRequestType=0xc0,.bRequest=0x5b,.wLength=32};
        regs.ar = 0;
        usb_ep0_poll();
        assert(logs == 0 && abandoned == 0 && dispatches == i+1);
        assert(g_usb.ctrl.state == STATUS_DONE_OUT);
        assert(ep.in.bd[0].csr == (USB_BD_STATE_RDY_DATA | 32));
        assert(ep.out.bd[1].csr == (USB_BD_STATE_RDY_DATA | 64));
        assert(regs.ar == USB_AR_CEL_RELEASE && reply[0] == 0x5a && reply[31] == 0x5a);
        /* Complete replacement transfer: exactly one callback, then IDLE. */
        ep.in.bd[0].csr = USB_BD_STATE_DONE_OK | 32;
        ep.out.bd[0].csr = USB_BD_STATE_DONE_OK | 2;
        usb_ep0_poll();
        assert(completed == i+1 && abandoned == 0 && g_usb.ctrl.state == IDLE);
        usb_ep0_poll();
        assert(completed == i+1);
    }
    usb_ep0_diag_short_snapshot(diag, 3);
    assert(diag[8] == 0xe8 && diag[9] == 3 && diag[10] == 0 && diag[11] == 0);
    return 0;
}
