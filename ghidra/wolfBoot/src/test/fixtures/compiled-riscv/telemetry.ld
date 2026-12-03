/* Copyright (C) 2026 gojimmypi
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
ENTRY(_start)
SECTIONS {
    . = 0x10000;
    .text : { KEEP(*(.text.start)) *(.text .text.*) }
    .rodata : { *(.rodata .rodata.*) }
    .data : { *(.sdata .sdata.*) *(.data .data.*) }
    /DISCARD/ : { *(.comment) *(.riscv.attributes) *(.eh_frame*) }
}
