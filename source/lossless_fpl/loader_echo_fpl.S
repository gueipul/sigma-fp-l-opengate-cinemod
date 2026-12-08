@ fp L 3.02 loader, Bei-style: run once from the borrowed `echo` slot (0xC0BD2544).
@ Reads BIN_PATH (VBIN) into a 64 KiB allocator buffer and calls its first section (stage2) with r0 = buffer.
@ Diagnostics: MARK+0 step, +4 open rc, +8 buffer addr, +12 F_VOL result, +16 read rc, +20 vol used.
.syntax unified
.arm
.text
.equ H_GET,   0xC001D740
.equ H_ADDR,  0xC001D7F0
.equ H_FREE,  0xC001D7A0
.equ F_MGR,   0xC04408B8
.equ F_VOL,   0xC04408F8
.equ F_CTOR,  0xC03660A8
.equ F_DTOR,  0xC03660E8
.equ F_OPEN,  0xC03661C8
.equ F_CLOSE, 0xC0366238
.equ F_READ,  0xC0366278
.equ F_DC,    0xC000E91C
.equ F_IC,    0xC000EABC
.equ MAGIC,   0x4E494256
.equ VOL_SD,  1
.equ READLEN, 0x8000
.macro LDA reg, v
    movw \reg, #:lower16:\v
    movt \reg, #:upper16:\v
.endm
.macro CALL t
    LDA  ip, \t
    blx  ip
.endm
.global boot
boot:
    push {r4, r5, r6, r7, r8, r9, r10, lr}
#ifdef WARMSKIP
    @ 2026-12-08: switching the fp L off and on keeps RAM every second time (warm start): the patched code,
    @ our cave and MARK survive, AutoRun runs again and a second load froze the buttons (v4.0 bug report,
    @ reproduced; without SD the warm start keeps the mod and works). MARK == 6 = already loaded -> do nothing.
    @ A cold start reloads the code image, MARK is 0 there.
    LDA  r0, MARK
    ldr  r1, [r0]
    cmp  r1, #6
    beq  fail
#ifdef GYRO_PTR
    LDA  r0, GYRO_PTR               @ cold start only (was an AutoRun line): 0 = gsup_launch asks the allocator
    mov  r1, #0
    str  r1, [r0]
#endif
#endif
    mov  r8, #0
    LDA  r10, MARK
    mov  r0, #1
    str  r0, [r10]
    LDA  r9, POOL_DESC
    mov  r0, r9
    mov  r1, #0
    mov  r2, #0x10000
    mov  r3, #0
    CALL H_GET
    mov  r0, r9
    CALL H_ADDR
    str  r0, [r10, #8]
    cmp  r0, #0
    beq  fail
    mov  r4, r0
    add  r5, r4, #0
    add  r6, r4, #0x1000
    mov  r0, #0
    str  r0, [r6]
    mov  r0, #2
    str  r0, [r10]
    CALL F_MGR
    mov  r1, #0
    CALL F_VOL
    str  r0, [r10, #12]
    mov  r7, r0
1:  str  r7, [r10, #20]
    mov  r0, r5
    mov  r1, r7
    CALL F_CTOR
    mov  r0, r5
    adr  r1, path
    mov  r2, #1
    CALL F_OPEN
    str  r0, [r10, #4]
    cmp  r0, #0
    bne  2f
    mov  r0, r5
    mov  r1, #2
    CALL F_DTOR
    cmp  r7, #VOL_SD
    beq  stop
    mov  r7, #VOL_SD
    b    1b
2:  mov  r0, #3
    str  r0, [r10]
    mov  r0, r5
    mov  r1, r6
    mov  r2, #READLEN
    mov  r3, #0
    CALL F_READ
    str  r0, [r10, #16]
    mov  r0, #4
    str  r0, [r10]
    mov  r0, r5
    CALL F_CLOSE
    mov  r0, r5
    mov  r1, #2
    CALL F_DTOR
    ldr  r0, [r6]
    LDA  r1, MAGIC
    cmp  r0, r1
    bne  stop
    mov  r0, #5
    str  r0, [r10]
    CALL F_DC
    CALL F_IC
    ldr  r1, [r6, #4]
    add  r1, r6, r1, lsl #3
    add  r1, r1, #16
    mov  r0, r6
    blx  r1
    mov  r8, #1
    mov  r0, #6
    str  r0, [r10]
stop:
    mov  r0, r9
    mov  r1, #2
    CALL H_FREE
fail:
    mov  r0, #0
    pop  {r4, r5, r6, r7, r8, r9, r10, pc}
path:
    .asciz BIN_PATH
    .align 2
