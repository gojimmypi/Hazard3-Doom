/* Standalone simulation fixture, not a production Doom linker script. */
OUTPUT_ARCH(riscv)
ENTRY(_start)
PHDRS
{
    text PT_LOAD FLAGS(5);
}
SECTIONS
{
    . = 0x20400000;
    .text : ALIGN(4) { KEEP(*(.text.entry)) *(.text .text.*) } :text
    /DISCARD/ : { *(.comment) *(.note*) }
    ASSERT(SIZEOF(.text) <= 0x1000, "Probe exceeds reserved test area")
}
