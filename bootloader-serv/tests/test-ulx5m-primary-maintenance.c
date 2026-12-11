/* Native-host tests of the isolated SRAM primary writer; no MMIO. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "ulx5m-at25ql321-mock.h"
#include "ulx5m_flash_hw_test.h"
#include "ulx5m_dfu_stream.h"
#include "usb_dfu_proto.h"

static struct ulx5m_spi_mock mock;
static uint8_t image[ULX5M_PRIMARY_BYTES];
static uint8_t buf[64];

static enum usb_fnd_resp request(uint8_t type, uint8_t cmd, uint16_t val,
                                 uint16_t idx, unsigned len, struct usb_xfer *x)
{
    struct usb_ctrl_req req = {.bmRequestType=type, .bRequest=cmd,
                              .wValue=val, .wIndex=idx, .wLength=len};
    memset(x, 0, sizeof(*x));
    x->data = buf;
    x->len = sizeof(buf);
    return (type == 0xc0 || type == 0x40) ?
        ulx5m_flash_hw_test_req(&req, x) : ulx5m_dfu_stream_req(&req, x);
}
static void put32(uint8_t *p, uint32_t v)
{
    for (unsigned i = 0; i < 4; ++i)
        p[i] = (uint8_t)(v >> (8u*i));
}
static uint32_t get32(const uint8_t *p)
{
    return (uint32_t)p[0] | (uint32_t)p[1]<<8 | (uint32_t)p[2]<<16 | (uint32_t)p[3]<<24;
}
static uint32_t crc32(const uint8_t *p, unsigned n)
{
    uint32_t crc = 0xffffffffu;
    while (n--) {
        crc ^= *p++;
        for (unsigned b = 0; b < 8; ++b)
            crc = (crc >> 1) ^ ((crc & 1u) ? 0xedb88320u : 0u);
    }
    return crc ^ 0xffffffffu;
}
static unsigned phase(void)
{
    struct usb_xfer x;
    assert(request(0xc0, 0x5d, 0, 0, 24, &x) == USB_FND_SUCCESS);
    assert(memcmp(x.data, "FWPM", 4) == 0);
    return get32(x.data+4);
}
static void arm(unsigned size, uint32_t crc, const char *magic)
{
    struct usb_xfer x;
    assert(request(0x40, 0x5c, 1, 0x504d, 16, &x) == USB_FND_SUCCESS);
    memcpy(x.data, magic, 4);
    put32(x.data+4, size);
    put32(x.data+8, crc);
    put32(x.data+12, ULX5M_HW_ARM_TOKEN);
    x.ofs = 16;
    assert(x.cb_done(&x));
}
static void block(unsigned offset)
{
    struct usb_xfer x;
    assert(request(0x21, USB_REQ_DFU_DNLOAD, offset/64u, 0, 64, &x) == USB_FND_SUCCESS);
    memcpy(x.data, image+offset, 64);
    x.ofs = 64;
    unsigned erases = mock.erases, pages = mock.pages;
    assert(x.cb_done(&x));
    assert(erases == mock.erases && pages == mock.pages);
    assert(request(0xa1, USB_REQ_DFU_GETSTATUS, 0, 0, 6, &x) == USB_FND_SUCCESS);
    assert(x.data[4] == dfuDNBUSY);
    ulx5m_dfu_stream_tick();
    assert(request(0xa1, USB_REQ_DFU_GETSTATUS, 0, 0, 6, &x) == USB_FND_SUCCESS);
    assert(x.data[4] == dfuDNLOAD_IDLE && x.data[0] == OK);
}
int main(void)
{
    struct usb_xfer x;
    struct ulx5m_at25ql321 chip;
    uint8_t id[3], layout[32];
    ulx5m_spi_mock_init(&mock);
    struct ulx5m_at25ql321_bus bus = ulx5m_spi_mock_bus(&mock);
    ulx5m_at25ql321_init(&chip, &bus);
    assert(ulx5m_at25ql321_identify(&chip, id) == ULX5M_AT25_OK);
    memset(mock.memory, 0x71, sizeof(mock.memory));
    for (unsigned i = 0; i < sizeof(image); ++i)
        image[i] = (uint8_t)(i ^ (i >> 9));
    memcpy(image, "\xd9\x01\xed\x96", 4);
    const uint32_t crc = crc32(image, sizeof(image));
    ulx5m_flash_layout_encode(layout);
    assert(get32(layout+16) == ULX5M_PRIMARY_BYTES);
    assert(get32(layout+20) == ULX5M_FLASH_BYTES-ULX5M_PRIMARY_BYTES);
    assert(ulx5m_flash_check_erase(ULX5M_PRIMARY_BYTES-4096, 4096) == ULX5M_FLASH_WRITE_OK);
    assert(ulx5m_flash_check_erase(ULX5M_PRIMARY_BYTES-4096, 8192) == ULX5M_FLASH_WRITE_PROTECTED);
    assert(ulx5m_flash_check_program(ULX5M_PRIMARY_BYTES, 1) == ULX5M_FLASH_WRITE_PROTECTED);
    assert(ulx5m_at25ql321_erase_4k(&chip, ULX5M_PRIMARY_BYTES) == ULX5M_AT25_RANGE);
    assert(ulx5m_at25ql321_program_page(&chip, ULX5M_PRIMARY_BYTES, image, 1) == ULX5M_AT25_RANGE);
    assert(!mock.write_enables);
    ulx5m_dfu_stream_reset();
    ulx5m_flash_hw_test_set_test_bus(&bus);
    assert(phase() == 0);
    assert(request(0x40, 0x5c, 1, 0x2000, 16, &x) == USB_FND_ERROR);
    assert(request(0x21, USB_REQ_DFU_DNLOAD, 0, 0, 64, &x) == USB_FND_ERROR);
    ulx5m_dfu_stream_reset();
    arm(sizeof(image), crc, "U5WF");
    assert(phase() == 3 && !mock.erases);
    ulx5m_dfu_stream_reset();
    arm(sizeof(image)-1, crc, "U5WP");
    assert(phase() == 3 && !mock.erases);
    ulx5m_dfu_stream_reset();
    arm(sizeof(image)+1, crc, "U5WP");
    assert(phase() == 3 && !mock.erases);
    ulx5m_dfu_stream_reset();
    mock.jedec[2] = 0;
    arm(sizeof(image), crc, "U5WP");
    assert(phase() == 3 && !mock.erases);
    ulx5m_dfu_stream_reset();
    mock.jedec[2] = ULX5M_AT25QL321_JEDEC2;
    arm(sizeof(image), crc, "U5WP");
    assert(phase() == 1 && !mock.erases);
    assert(request(0x40, 0x5e, 0x5afe, 0x504d, 0, &x) == USB_FND_ERROR);
    for (unsigned off = 0; off < sizeof(image); off += 64u)
        block(off);
    assert(request(0x40, 0x5e, 0x5afe, 0x2026, 0, &x) == USB_FND_ERROR);
    assert(request(0x40, 0x5e, 0x5afe, 0x504d, 0, &x) == USB_FND_SUCCESS);
    assert(x.cb_done(&x));
    assert(phase() == 4);
    for (unsigned i = 0; i < 2050 && phase() == 4; ++i)
        ulx5m_flash_hw_test_tick();
    assert(phase() == 2);
    assert(mock.erases == 128 && mock.pages == 2048);
    assert(memcmp(mock.memory, image, sizeof(image)) == 0);
    for (unsigned i = sizeof(image); i < sizeof(mock.memory); ++i)
        assert(mock.memory[i] == 0x71);
    assert(!mock.writes_to_factory && !mock.bad_command);
    puts("[PASS] Isolated primary writer: exact 512 KiB, explicit arm, full CRC/readback, protected tail unchanged");
    return 0;
}
