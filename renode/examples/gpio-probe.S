/* CPU-driven GPIO smoke test. Expected final GPIO value: 0xA5.
 * This is NOT a wolfBoot authentication test.
 */
.section .text.entry, "ax", @progbits
.globl _start
.option norelax
_start:
    li s0, 0x0001ffc0
    sw zero, 0(s0)
    sw zero, 8(s0)
    sw zero, 12(s0)
    la t0, trap
    csrw mtvec, t0
    csrw mie, zero
    csrci mstatus, 8
    li t0, 0x40008000
    li t1, 1
    sw t1, 12(s0)
    sw zero, 0(t0)
    lw t2, 0(t0)
    bnez t2, fail
    li t1, 2
    sw t1, 12(s0)
    li t1, 0x55
    sw t1, 0(t0)
    lw t2, 0(t0)
    bne t1, t2, fail
    li t1, 3
    sw t1, 12(s0)
    li t1, 0x123456a5
    sw t1, 0(t0)
    lw t2, 0(t0)
    li t1, 0xa5
    bne t1, t2, fail
    li t0, 0x600d600d
    sw t0, 0(s0)
    j done
.balign 4
trap:
    csrr t0, mcause
    sw t0, 8(s0)
fail:
    li t0, 0xbad00000
    sw t0, 0(s0)
done:
    j done
