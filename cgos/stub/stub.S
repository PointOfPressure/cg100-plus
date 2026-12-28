/* V210PACK: the first bytes of a packed CGOS.g3a (README.md). The loader calls the first one at 0x00300000: r4 'MPM0', r5 its list of tags */
    .section .text.start, "ax"
    .global _start, _head
_start:                         ! (these run at 0x00300000, not where stub.ld says: from .Lgo's jump on that is right)
    bra     1f
    mov     #0x11, r1
    .balign 4
_head:  .space 32               ! packcore.py fills it (struct head, main.c)
1:  mov     r5, r2              ! tag 0x11: where the copy of the file begins
2:  mov.l   @r2+, r0
    tst     r0, r0
    bt      9f
    cmp/eq  r1, r0
    bf.s    2b
    mov.l   @r2+, r3
    mov.l   .Lcore, r6
    mov.l   @(_head - _start + 12, r6), r7      ! the bytes of the stub, whole cache lines
    mov.l   .Lhome, r1
    mov.l   .Lp2, r2
    or      r1, r2
    shlr2   r7
    shlr2   r7
    shlr    r7
3:  ocbi    @r1                 ! nothing of this memory in a cache, then the copy past them
    icbi    @r1
    .rept 8
    mov.l   @r6+, r0
    mov.l   r0, @r2
    add     #4, r2
    .endr
    dt      r7
    bf.s    3b
    add     #32, r1
    synco
    mov.l   .Lgo, r1
    jmp     @r1
    nop
9:  rts                         ! no such tag: no loader we know
    mov     #0, r0
    .balign 4
.Lhome: .long _start
.Lp2:   .long 0x20000000
.Lgo:   .long go

go:                             ! here from now on: where stub.ld says. r3: the packed file, r5: the tags
    mov.l   r4, @-r15
    mov.l   r5, @-r15
    sts.l   pr, @-r15
    mov.l   r3, @-r15
    mov.l   .Lmain, r0
    jsr     @r0                 ! unpack(the file, the tags): how far below the file the image begins, or -1
    mov     r3, r4
    cmp/eq  #-1, r0
    bt      8f
    mov.l   .Lremap, r1
    jsr     @r1
    mov     r0, r4
    add     #4, r15
    lds.l   @r15+, pr
    mov.l   @r15+, r5
    mov.l   .Lcore, r0
    jmp     @r0                 ! the core's own first instruction, as the loader calls it
    mov.l   @r15+, r4
8:  add     #4, r15             ! (the message has been read)
    lds.l   @r15+, pr
    add     #8, r15
    rts
    mov     #0, r0
    .balign 4
.Lmain:  .long _unpack
.Lremap: .long _remap + 0x20000000
.Lcore:  .long 0x00300000
