/* CG50.g3a. The loader copies an add-in to the 64 KiB steps under 0x8C7F0000, so one of up to 64 KiB
 * always lies at 0x8C7E0000; it is linked for that address and never moves (start.S checks). */
OUTPUT_ARCH(sh4)
ENTRY(_start)
MEMORY {
    code (rwx) : ORIGIN = 0x8C7E0000, LENGTH = 64K
    vars (rw)  : ORIGIN = 0x8C7C0000, LENGTH = 128K
}
SECTIONS
{
    .text : { *(.text.start) *(.text.vbr) *(.text .text.*) } > code
    .rodata : { *(.rodata .rodata.*) } > code
    .data : { *(.data .data.*) . = ALIGN(32); } > code
    .bss (NOLOAD) : {
        _bss_start = .;
        *(.bss .bss.* COMMON)
        . = ALIGN(32);
        _bss_end = .;
    } > vars
    /DISCARD/ : { *(.comment) *(.eh_frame) *(.gnu*) }
}
