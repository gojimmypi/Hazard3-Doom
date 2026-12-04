/* Standalone CPU smoke test. No stack, C runtime, timer or GPIO required.
 * Scratch words: result, misa, mcause, test stage, external RAM readback.
 * Result: 0 = incomplete, 0x600d600d = pass, 0xbad00000 = fail/trap.
 */
.section .text.entry, "ax", @progbits
.globl _start
.option norelax
_start:
    li s0, 0x0001ffc0
    sw zero, 0(s0)
    sw zero, 4(s0)
    sw zero, 8(s0)
    sw zero, 12(s0)
    sw zero, 16(s0)
    la t0, trap
    csrw mtvec, t0
    csrw mie, zero
    csrci mstatus, 8
    csrr t0, misa
    sw t0, 4(s0)

    /* Stage 1: RV32I loads/stores and external RAM. */
    li t0, 1
    sw t0, 12(s0)
    li t0, 0x20401000
    li t1, 0x12345678
    sw t1, 0(t0)
    lw t2, 0(t0)
    sw t2, 16(s0)
    bne t1, t2, fail

    /* Stage 2: M extension. */
    li t0, 2
    sw t0, 12(s0)
    li t1, 7
    li t2, 6
    mul t3, t1, t2
    li t4, 42
    bne t3, t4, fail
    div t3, t3, t2
    bne t3, t1, fail

    /* Stage 3: explicit compressed instruction. */
    li t0, 3
    sw t0, 12(s0)
    li t1, 40
    c.addi t1, 2
    bne t1, t4, fail

    /* Stage 4: Zba. */
    li t0, 4
    sw t0, 12(s0)
    li t1, 5
    li t2, 7
    sh2add t3, t1, t2
    li t4, 27
    bne t3, t4, fail

    /* Stage 5: Zbb. */
    li t0, 5
    sw t0, 12(s0)
    li t1, 0xf0a5
    cpop t3, t1
    li t4, 8
    bne t3, t4, fail

    /* Stage 6: Zbs. */
    li t0, 6
    sw t0, 12(s0)
    li t1, 5
    bseti t3, t1, 7
    li t4, 0x85
    bne t3, t4, fail

    /* Stage 7: Zifencei. */
    li t0, 7
    sw t0, 12(s0)
    fence.i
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
