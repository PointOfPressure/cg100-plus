/* As every fx-CG50 add-in: code at 0x00300000, variables at 0x08100000 */
OUTPUT_ARCH(sh4)
ENTRY(_start)
SECTIONS
{
    .text 0x00300000 : { *(.text.start) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) }
    .bss 0x08100000 (NOLOAD) : { *(.bss.log) *(.bss .bss.* COMMON) . = ALIGN(4); __end = .; }
    /DISCARD/ : { *(.comment) *(.eh_frame) }
}
