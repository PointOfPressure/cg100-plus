/* V210PACK: the first bytes of a packed CGOS.g3a (README.md). The loader calls the first one at 0x00300000: r4 'MPM0', r5 its list of tags */
    .section .text.start, "ax"
    .global _start, _head
_start:                         ! (these run at 0x00300000, not where stub.ld says: from .Lgo's jump on that is right)
    bra     1f
    nop
    .balign 4
_head:  .space 32               ! packcore.py fills it (struct head, main.c)
1:  mov.l   r4, @-r15           ! V210CUBIN: is it a loader at all? Where the copy of the file begins, or 0 (message.c)
    mov.l   r5, @-r15
    sts.l   pr, @-r15
    mov.l   .Lhead, r6
    mov.l   .Lcopied, r0
    jsr     @r0
    nop
    lds.l   @r15+, pr
    mov.l   @r15+, r5
    tst     r0, r0
    bt.s    9f
    mov.l   @r15+, r4
    mov     r0, r3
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
9:  sts.l   pr, @-r15           ! no: say so, and go back as if CG100+ had been left
    mov.l   .Lneeds, r4
    mov.l   .Lmessage, r0
    jsr     @r0
    mov     #1, r5
    lds.l   @r15+, pr
    rts
    mov     #0, r0
    .balign 4
.Lhead: .long 0x00300000 + _head - _start
.Lcopied: .long copied_here     ! (stub.ld: these three where the add-in runs)
.Lneeds: .long needs_here
.Lmessage: .long message_here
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
