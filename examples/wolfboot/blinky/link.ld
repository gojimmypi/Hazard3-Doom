/* SPDX-License-Identifier: Apache-2.0 */
OUTPUT_ARCH(riscv)
ENTRY(_start)

/* Temporary reservation within the ULX3S-85F SDRAM heap.
 * Only use after the resident monitor is running, before loading Doom. */
MEMORY
{
    RAM (rwx) : ORIGIN = 0x20400000, LENGTH = 64K
}
PHDRS
{
    code PT_LOAD FLAGS(5);
    data PT_LOAD FLAGS(6);
}
SECTIONS
{
    .text : {
        KEEP(*(.text.start))
        *(.text .text.*)
        *(.rodata .rodata.* .srodata .srodata.*)
    } > RAM :code
    .data : ALIGN(16) {
        *(.data .data.* .sdata .sdata.*)
    } > RAM :data
    .bss (NOLOAD) : ALIGN(4) {
        __bss_start = .;
        *(.bss .bss.* .sbss .sbss.* COMMON)
        . = ALIGN(4);
        __bss_end = .;
    } > RAM :data
    __stack_top = ORIGIN(RAM) + LENGTH(RAM);
    __stack_bottom = __stack_top - 4096;
    ASSERT(__bss_end <= __stack_bottom, "Blinky overlaps stack")
    ASSERT(_start == ORIGIN(RAM), "Unexpected blinky entry address")
}
