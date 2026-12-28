
! V210PACK: uint8_t *unlzw(uint8_t *out, uint8_t const *z): unpacks a block of CGOS.g3a's image; where it ends. lib/host/lzwords.c packed it and says
! how; packcore.py has tried that it unpacks to the same bytes, and main.c's sum() says that it is that one: so nothing is checked here.
! This runs at every start, before anything is on the screen: each kind of token, by its six upper bits, has a piece of code of its own, 64 bytes
! long, which copies just as many words as it says and goes on to the next one's.
!
! r4 where the next word goes, r5 the packed words, r3 the distance, r1 a match's source, r7 the table of pieces, r6 -4, r2 0xfc0, r10 0x3ff,
! r8 and r9 for the long ones
    .text
    .balign 32
    .global _unlzw

    .macro NEXT                 ! (one kind after another; 6 bits up by 6, as many bytes as a piece has)
    mov.w @r5+, r3
    mov r3, r0
    shld r6, r0
    and r2, r0
    add r7, r0
    jmp @r0
    and r10, r3
    .endm

    .macro LITERALS n
    .if \n > 0
    mov.w @r5+, r0
    mov.w r0, @r4
    .endif
    .if \n > 1
    mov.w @r5+, r0
    mov.w r0, @(2, r4)
    .endif
    .if \n
    add #(2 * \n), r4
    .endif
    .endm

    .macro WORDS n, at=0
    .if \n
    mov.w @r1+, r0
    mov.w r0, @(\at, r4)
    WORDS (\n - 1), (\at + 2)
    .endif
    .endm

    .macro PIECE far, literals, match
    .balign 64
    .if \literals == 3
    bra more_literals
    nop
    .else
    LITERALS \literals
    .if \far
    mov.w @r5+, r0
    shll16 r3
    extu.w r0, r0
    or r0, r3
    .endif
    add r3, r3
    mov r4, r1
    .if \match == 7
    .if \far
    bra more_match_far
    .else
    bra more_match
    .endif
    sub r3, r1
    .else
    sub r3, r1
    WORDS (\match + 2 + \far)
    .if \far
    bra next
    add #(2 * (\match + 3)), r4
    .else
    add #(2 * (\match + 2)), r4
    NEXT
    .endif
    .endif
    .endif
    .endm

    .macro MATCHES far, literals
    .irp m, 0, 1, 2, 3, 4, 5, 6, 7
    PIECE \far, \literals, \m
    .endr
    .endm

    .balign 64
pieces:
    .irp l, 0, 1, 2, 3
    MATCHES 0, \l
    .endr
    .irp l, 0, 1, 2, 3
    MATCHES 1, \l
    .endr

    .balign 32
next:
    NEXT

more_literals:                  ! then the piece with none, for the match
    sub r7, r0
    mov r0, r9
    mov.w @r5+, r0
    extu.w r0, r0
    add #3, r0
    mov r0, r8
    and #7, r0
    mov r0, r1                  ! those over eights first
    shll2 r0
    neg r0, r0
    add #(2f - 1f), r0
    add r1, r4
    add r1, r4
    mov r4, r1
    braf r0
    add #-16, r1
1:
    .irp a, 2, 4, 6, 8, 10, 12, 14
    mov.w @r5+, r0
    mov.w r0, @(\a, r1)
    .endr
2:  shlr2 r8
    shlr r8
    tst r8, r8
    bt 4f
3:
    .irp a, 0, 2, 4, 6, 8, 10, 12, 14
    mov.w @r5+, r0
    mov.w r0, @(\a, r4)
    .endr
    dt r8
    bf.s 3b
    add #16, r4
4:  mov.l .Lmatch, r0
    and r9, r0
    add r7, r0
    jmp @r0
    nop
    .balign 4
.Lmatch: .long 0x9c0            ! (without the two bits of the literals)

more_match_far:
    mov.w @r5+, r0
    extu.w r0, r0
    bra 1f
    add #9, r0
more_match:                     ! how many more than 8, a far one 9; as above, from r1
    mov.w @r5+, r0
    extu.w r0, r0
    tst r0, r0
    bt end
    add #8, r0
1:  mov r0, r8
    and #7, r0
    mov r0, r9
    shll2 r0
    neg r0, r0
    add #(3f - 2f), r0
    add r9, r4
    add r9, r4
    mov r4, r9
    braf r0
    add #-16, r9
2:
    .irp a, 2, 4, 6, 8, 10, 12, 14
    mov.w @r1+, r0
    mov.w r0, @(\a, r9)
    .endr
3:  shlr2 r8
    shlr r8
4:
    .irp a, 0, 2, 4, 6, 8, 10, 12, 14
    mov.w @r1+, r0
    mov.w r0, @(\a, r4)
    .endr
    dt r8
    bf.s 4b
    add #16, r4
    NEXT

end:
    mov r4, r0
    mov.l @r15+, r10
    mov.l @r15+, r9
    rts
    mov.l @r15+, r8

_unlzw:
    mov.l r8, @-r15
    mov.l r9, @-r15
    mov.l r10, @-r15
    mova pieces_at, r0
    mov.l @r0+, r7
    mov.l @r0+, r2
    mov.l @r0+, r10
    bra next
    mov #-4, r6
    .balign 4
pieces_at: .long pieces, 0xfc0, 0x3ff
