/* Test add-in: appends ID to a log in free RAM and returns. With CHAIN, its first
   run returns 0x41: the loader should start add-in 1, then this one again. */
    .text
    mov.l   1f, r1
    mov.l   @r1, r2         ! runs so far
    mov     r2, r3
    add     #1, r3
    mov.l   r3, @r1
    shll2   r3
    add     r1, r3
    mov     #ID, r0
    mov.l   r0, @r3
#ifdef CHAIN
    tst     r2, r2
    bf      2f
    rts
    mov     #0x41, r0
#endif
2:  rts
    mov     #0, r0
    .align 2
1:  .long 0x8c600000
