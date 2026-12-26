/* fx-CG50 add-ins: entry, running the add-in, the call gate and the exception table. */

    .section .text.start, "ax"
    .global _start
/* r4 = 'MPM0', r5 = the loader's list. Runs at 0x00300000; goes on at the linked address (P1), if the
   loader put the code there: the list's end of free RAM says where it is. */
_start:
    mov.l   @(20, r5), r1
    mov.l   .Lbase, r0
    cmp/eq  r0, r1
    bf      1f
    mov.l   .Lgo, r0
    jmp     @r0
    nop
1:  rts
    mov     #0, r0
    .align 2
.Lbase: .long 0x8C7E0000
.Lgo:   .long go

    .text
    .align 2
go: mov.l   r8, @-r15
    sts.l   pr, @-r15
    mov.l   .Lbss, r1
    mov.l   .Lbss_end, r2
    mov     #0, r0
1:  mov.l   r0, @r1
    add     #4, r1
    cmp/hs  r2, r1
    bf      1b
    mov.l   .Lmain, r0
    jsr     @r0
    mov     r5, r4
    lds.l   @r15+, pr
    rts
    mov.l   @r15+, r8
    .align 2
.Lbss:     .long _bss_start
.Lbss_end: .long _bss_end
.Lmain:    .long _layer_main

/* int enter(u32 entry, u32 sp): the add-in, on its own stack; leave(code) ends it from anywhere */
    .global _enter, _leave
_enter:
    mov.l   r8, @-r15
    mov.l   r9, @-r15
    mov.l   r10, @-r15
    mov.l   r11, @-r15
    mov.l   r12, @-r15
    mov.l   r13, @-r15
    mov.l   r14, @-r15
    sts.l   pr, @-r15
    stc.l   gbr, @-r15
    stc.l   sr, @-r15
    mov.l   .Lkeep, r0
    mov.l   r15, @r0
    mov     r5, r15
    mov     r4, r0
    mov     #1, r4
    jsr     @r0
    mov     #0, r5
    mov     r0, r4
_leave:                             /* (from the add-in, a call of its or a dialog) */
    mov.l   .Lkeep, r0
    mov.l   @r0, r15
    mov     r4, r0
    ldc.l   @r15+, sr
    ldc.l   @r15+, gbr
    lds.l   @r15+, pr
    mov.l   @r15+, r14
    mov.l   @r15+, r13
    mov.l   @r15+, r12
    mov.l   @r15+, r11
    mov.l   @r15+, r10
    mov.l   @r15+, r9
    rts
    mov.l   @r15+, r8
    .align 2
.Lkeep: .long _keep_sp

/* The call gate: every 0x80020070 of the add-in's leads here. r0 = the call's number, r4-r7 and the
   stack its arguments; r1-r3 are free. */
    .global _gate
_gate:
    mov.l   .Lwanted, r1
    mov.b   @r1, r1
    tst     r1, r1
    bf      home_first
gate_on:
    mov.l   .Lnums, r1
    cmp/hs  r1, r0
    bt      unknown
    mov.l   .Lindex, r1
    mov.b   @(r0, r1), r1
    extu.b  r1, r1
    tst     r1, r1
    bt      unknown
    shll2   r1
    mov.l   .Lcalls, r2
    add     r2, r1
    mov.l   @r1, r1
    jmp     @r1
    nop
unknown:
    mov.l   .Lunknown, r1
    jmp     @r1
    mov     r0, r4
    .align 2
.Lnums:    .long 0x2000
.Lindex:   .long _call_index
.Lcalls:   .long _call_table
.Lunknown: .long _call_unknown
.Lwanted:  .long _home_wanted

home_first:                     /* the menu, then the call as it was */
    sts.l   pr, @-r15
    mov.l   r0, @-r15
    mov.l   r4, @-r15
    mov.l   r5, @-r15
    mov.l   r6, @-r15
    mov.l   .Llook, r1
    jsr     @r1
    mov.l   r7, @-r15
    mov.l   @r15+, r7
    mov.l   @r15+, r6
    mov.l   @r15+, r5
    mov.l   @r15+, r4
    mov.l   @r15+, r0
    bra     gate_on
    lds.l   @r15+, pr
    .align 2
.Llook:    .long _look_home

/* Call 12: gint's TLB-miss handler, with its four registers pushed (macl, mach, gbr, pr) */
    .global _call_tlb
_call_tlb:
    stc     sr, r1
    mov.l   .Lbl, r2
    tst     r2, r1
    bt      unknown
    mov.l   .Lframe, r0
    stc.l   ssr, @-r0
    stc.l   spc, @-r0
    mov.l   @r15+, r1
    mov.l   r1, @-r0
    mov.l   @r15+, r1
    mov.l   r1, @-r0
    mov.l   @r15+, r1
    mov.l   r1, @-r0
    mov.l   @r15+, r1
    mov.l   r1, @-r0
    bra     save_regs
    mov     #4, r5
    .align 2
.Lbl:      .long 0x10000000

/* An exception, SR.BL = 1, register bank 1: everything saved in exc_frame, exc_c(frame, what) on a
   stack of our own in P1; it returns 0 (go on, with the frame as it is now) or where to jump to. */
save_all:
    mov.l   .Lframe, r0
    stc.l   ssr, @-r0
    stc.l   spc, @-r0
    sts.l   macl, @-r0
    sts.l   mach, @-r0
    stc.l   gbr, @-r0
    sts.l   pr, @-r0
save_regs:
    mov.l   r15, @-r0
    mov.l   r14, @-r0
    mov.l   r13, @-r0
    mov.l   r12, @-r0
    mov.l   r11, @-r0
    mov.l   r10, @-r0
    mov.l   r9, @-r0
    mov.l   r8, @-r0
    stc.l   r7_bank, @-r0
    stc.l   r6_bank, @-r0
    stc.l   r5_bank, @-r0
    stc.l   r4_bank, @-r0
    stc.l   r3_bank, @-r0
    stc.l   r2_bank, @-r0
    stc.l   r1_bank, @-r0
    stc.l   r0_bank, @-r0
    mov     r0, r15
    mov.l   .Lexc, r1
    jsr     @r1
    mov     r0, r4
    mov     r0, r2
    mov.l   .Lframe0, r0
load_all:                           /* r0 = a frame, r2 = 0 or where to jump */
    ldc.l   @r0+, r0_bank
    ldc.l   @r0+, r1_bank
    ldc.l   @r0+, r2_bank
    ldc.l   @r0+, r3_bank
    ldc.l   @r0+, r4_bank
    ldc.l   @r0+, r5_bank
    ldc.l   @r0+, r6_bank
    ldc.l   @r0+, r7_bank
    mov.l   @r0+, r8
    mov.l   @r0+, r9
    mov.l   @r0+, r10
    mov.l   @r0+, r11
    mov.l   @r0+, r12
    mov.l   @r0+, r13
    mov.l   @r0+, r14
    mov.l   @r0+, r15
    lds.l   @r0+, pr
    ldc.l   @r0+, gbr
    lds.l   @r0+, mach
    lds.l   @r0+, macl
    ldc.l   @r0+, spc
    ldc.l   @r0+, ssr
    tst     r2, r2
    bf      1f
    rte
    nop
1:  jmp     @r2
    nop
    .align 2
.Lframe:   .long _exc_frame + 88
.Lframe0:  .long _exc_frame
.Lexc:     .long _exc_c

/* void resume(struct frame *f): back to what a dialog interrupted */
    .global _resume
_resume:
    mov.l   .Lsr_exc, r0
    mov     r4, r3                  /* (bank 0's r4) */
    mov.l   .Lresume_at, r1
    mov.l   r3, @r1
    ldc     r0, sr                  /* BL and RB on: bank 1 from here */
    nop
    mov.l   .Lresume_at, r1
    mov.l   @r1, r0
    bra     load_all
    mov     #0, r2
    .align 2
.Lsr_exc:    .long 0x700000F0
.Lresume_at: .long _resume_at

/* u32 get_vbr(void), void set_vbr(u32), u32 get_sr(void), void set_sr(u32) */
    .global _get_vbr, _set_vbr, _get_sr, _set_sr
_get_vbr:
    rts
    stc     vbr, r0
_set_vbr:
    rts
    ldc     r4, vbr
_get_sr:
    rts
    stc     sr, r0
_set_sr:
    ldc     r4, sr
    rts
    nop

/* void utlb_set(int entry, u32 address word, u32 data word): straight into the UTLB's arrays, from P2 */
    .global _utlb_set
_utlb_set:
    mova    1f, r0
    mov.l   .Lp2, r1
    or      r1, r0
    jmp     @r0
    shll8   r4
    .align 2
1:  mov.l   .Luaddr, r1
    mov.l   .Ludata, r2
    or      r4, r1
    or      r4, r2
    mov     #0, r0
    mov.l   r0, @r1                 /* not valid while the two words don't belong together */
    mov.l   r6, @r2
    mov.l   r5, @r1
    mov.l   .Lp2, r0
    .word   0x00E3                  /* icbi @r0: nothing fetched before goes on */
    rts
    nop
    .align 2
.Lp2:      .long 0xA0000000
.Luaddr:   .long 0xF6000000
.Ludata:   .long 0xF7000000

    .section .text.vbr, "ax"
    .balign 1024
    .global _layer_vbr
_layer_vbr:
    .org 0x100
    .global _layer_exc
_layer_exc:
    mov.l   1f, r0
    jmp     @r0
    mov     #1, r5
    .align 2
1:  .long   save_all
    .org 0x400
    mov.l   1f, r0
    jmp     @r0
    mov     #4, r5
    .align 2
1:  .long   save_all
    .org 0x600
    mov.l   1f, r0
    jmp     @r0
    mov     #6, r5
    .align 2
1:  .long   save_all

    .section .bss
    .align 2
    .global _keep_sp, _exc_frame, _resume_at
_keep_sp:   .long 0
_resume_at: .long 0
    .space 3072                     /* exc_c's stack */
_exc_frame: .space 88
