/* V210PACK: the stub runs at the start of the free RAM every loader gives (tag 0x10). Behind it: packcore.py's table of the blocks and the marks */
OUTPUT_ARCH(sh4)
OUTPUT_FORMAT(elf32-sh)
ENTRY(_start)
SECTIONS
{
    . = 0x8C200000;
    .text : { *(.text.start) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); _blocks = . ; }
    /DISCARD/ : { *(.comment) *(.eh_frame) }
    .data : { *(.data .data.* .bss .bss.* COMMON) }
    ASSERT(SIZEOF(.data) == 0, "the stub has no variables: nothing sets them")
}
