/* SPDX-License-Identifier: Apache-2.0 */
.section .text.start, "ax", @progbits
.globl _start
.type _start, @function
_start:
    /* This is a one-way, machine-mode JTAG verifier entry, not a monitor call. */
    csrci mstatus, 8
    csrw mie, zero
    la sp, __stack_top
    la t0, .Lhalt
    csrw mtvec, t0
    la t0, __bss_start
    la t1, __bss_end
.Lclear:
    bgeu t0, t1, .Lrun
    sw zero, 0(t0)
    addi t0, t0, 4
    j .Lclear
.Lrun:
    fence.i
    call secure_main
.balign 4
.Lhalt:
    j .Lhalt
.size _start, . - _start
