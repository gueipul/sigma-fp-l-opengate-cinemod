@ SPDX-License-Identifier: GPL-3.0-or-later
@ Copyright (C) 2026 Gueipul
@ Correct-aspect / desqueeze display for the SIGMA fp L 3.02 (own implementation; based on the method of
@ Jose Antonio Hurtado's Desqueeze for the SIGMA fp, used with permission -- hook sites mapped by signature).
@ The picture layer's display height is multiplied by FACTOR (16.16, = 1/squeeze) and centred (letterbox);
@ the call that needs the original rectangle gets it back; frame-guide draws on that layer are scaled the same way.
@ Layout at BASE (DATA): +0 factor, +4 ring index, +8 ring[4] (layer handles), +0x18 table[4] x {key, new, old}.
@ Code follows at BASE+0x50. Entry points (offsets from BASE): A_OFF, B_OFF, C_OFF (see labels).
.syntax unified
.arm
.text
.equ ORIG_B, 0xC0308648
.equ ORIG_C, 0xC02F2B78
base:
factor:   .word FACTOR
ringi:    .word 0
ring:     .word 0, 0, 0, 0
table:    .space 48
wfac:     .word WFACTOR                 @ 16.16 = 1 / (source aspect x squeeze): new height = area WIDTH x wfac
pad:      .space 0x50 - (pad - base)

@ ---- A: replaces `blx r3` at C02EC324 (r0 = layer object, r1 = r6 = its display rectangle) ----
hookA:
    push {r4, r5, r6, r7, r8, lr}
#ifdef DSQZ_DIAG
    push {r0-r3, ip}
    adr  ip, diaglog
    blx  ip
    pop  {r0-r3, ip}
#endif
    blx  r3
    mov  r7, r0
#ifdef CINE_ONLY
    @ 2026-12-05: only in CINE. CinemaMode (getter C0055978 = fp C0058340) is the word at storage C31ACF94 +
    @ 0x11F64 (C00882F0 / id-2 address fn C00B12A8, no lock, identity transform); 1 = CINE (bei, gyro MODE_CINE).
    @ STILL keeps the camera's own display boxes. A lone load: safe in the display path.
    movw ip, #:lower16:CINE_WORD
    movt ip, #:upper16:CINE_WORD
    ldr  ip, [ip]
    cmp  ip, #1
    bne  9f
#endif
#ifdef STBY_SKIP
    @ 2026-12-05 (21:9 / 16:9 3K): in CINE STANDBY the fp L live view is the FULL 3:2 sensor, only REC shows the
    @ crop -> squeezing that 3:2 picture into a 2.33:1 box made it short-and-wide. Standby = an area that is 3:2
    @ (LCD 1024x682, HDMI 1620x1080 / 3240x2160) while NOT recording: leave it alone (whole sensor, true shape).
    @ Playback areas are 16:9, REC sets one of the two recorder states read by canZoom's gate (fp 5.02 c04ae0b8 ->
    @ fp L c04aa318): uiState(C3033830+0x18)+0x210 == 2, or [C37744BC+0x1CB4] == 6.
    movw ip, #:lower16:REC_UI
    movt ip, #:upper16:REC_UI
    ldr  ip, [ip]
    cmp  ip, #2
    beq  8f
    movw ip, #:lower16:REC_MV
    movt ip, #:upper16:REC_MV
    ldr  ip, [ip]
    cmp  ip, #6
    beq  8f
    ldrh r2, [r6, #0x7c]            @ area w
    ldrh r3, [r6, #0x7e]            @ area h
    add  r2, r2, r2                 @ 2w
    add  r3, r3, r3, lsl #1         @ 3h
    subs r2, r2, r3
    rsbmi r2, r2, #0
    cmp  r2, #12                    @ |2w - 3h| small -> 3:2 area
    bls  9f
8:
#endif
    ldr  r4, factor
    cmp  r4, #0
    beq  9f
    ldrh r2, [r6, #0x7e]            @ area height (+0x78/7A buffer, +0x7C/7E area, +0x80/82 x/y: card 138 log)
#ifdef WFACTOR_ON
    ldrh r5, [r6, #0x7c]            @ area width: right for 3:2 AND 16:9 areas (playback, HDMI during REC)
    ldr  r4, wfac
    mul  r5, r5, r4
#else
    mul  r5, r2, r4
#endif
    lsr  r5, r5, #16
    bic  r5, r5, #1
    cmp  r5, #2
    blo  9f
    cmp  r5, r2
#ifdef PILLAR
    bhs  40f                        @ area too TALL for the target: narrow it instead (pillarbox)
#else
    bhs  9f
#endif
    strh r5, [r6, #0x7e]
    sub  r3, r2, r5
    lsr  r3, r3, #1
    bic  r3, r3, #1
    ldrh r1, [r6, #0x82]            @ y
    add  r8, r1, r3
    strh r8, [r6, #0x82]
    orr  r1, r1, r2, lsl #16        @ old y | h << 16
    orr  r8, r8, r5, lsl #16        @ new y | h << 16
    ldrh r2, [r6, #0x78]
    ldrh r3, [r6, #0x7a]
    orr  r2, r2, r3, lsl #16        @ key
    adr  r3, table
    mov  r4, #4
    mov  r0, #0
1:  ldr  ip, [r3]
    cmp  ip, r2
    moveq r0, r3
    beq  2f
    cmp  ip, #0
    cmpeq r0, #0
    moveq r0, r3
    add  r3, r3, #12
    subs r4, r4, #1
    bne  1b
    cmp  r0, #0
    subeq r0, r3, #48
2:  str  r2, [r0]
    str  r8, [r0, #4]
    str  r1, [r0, #8]
9:  mov  r0, r7
    pop  {r4, r5, r6, r7, r8, pc}
#ifdef PILLAR
40: ldrh r3, [r6, #0x7c]            @ area width
    ldr  r4, tafac                  @ 16.16 target aspect (source aspect x squeeze)
    mul  r5, r2, r4
    lsr  r5, r5, #16
    bic  r5, r5, #1
    cmp  r5, #2
    blo  9b
    cmp  r5, r3
    bhs  9b
    strh r5, [r6, #0x7c]
    sub  r0, r3, r5
    lsr  r0, r0, #1
    bic  r0, r0, #1
    ldrh r1, [r6, #0x80]            @ x
    add  r8, r1, r0
    strh r8, [r6, #0x80]
    orr  r1, r1, r3, lsl #16        @ old x | w << 16
    orr  r8, r8, r5, lsl #16        @ new x | w << 16
    ldrh r2, [r6, #0x78]
    ldrh r3, [r6, #0x7a]
    orr  r2, r2, r3, lsl #16        @ key
    adr  r3, ptable
    mov  r4, #4
    mov  r0, #0
44: ldr  ip, [r3]
    cmp  ip, r2
    moveq r0, r3
    beq  45f
    cmp  ip, #0
    cmpeq r0, #0
    moveq r0, r3
    add  r3, r3, #12
    subs r4, r4, #1
    bne  44b
    cmp  r0, #0
    subeq r0, r3, #48
45: str  r2, [r0]
    str  r8, [r0, #4]
    str  r1, [r0, #8]
    b    9b
#endif

@ ---- B: replaces `bl C0308648` at C0308054 (r1 = rectangle record) ----
hookB:
    push {r4, r5, r6, r7, r8, lr}
    sub  sp, sp, #0x18
    mov  r4, r0
    mov  r5, #0
    ldr  ip, factor
    cmp  ip, #0
    beq  5f
    ldrh r3, [r1]
    ldrh r6, [r1, #4]
    orr  r3, r3, r6, lsl #16
    ldr  r7, [r1, #0xc]
    ldr  r6, [r1, #0x14]
    orr  r7, r7, r6, lsl #16
    adr  r6, table
    mov  r8, #4
3:  ldr  ip, [r6]
    cmp  ip, r3
    bne  4f
    ldr  ip, [r6, #4]
    cmp  ip, r7
    beq  6f
4:  add  r6, r6, #12
    subs r8, r8, #1
    bne  3b
#ifdef PILLAR
    ldr  r7, [r1, #8]               @ x | w << 16 against the pillarbox table
    ldr  r6, [r1, #0x10]
    orr  r7, r7, r6, lsl #16
    adr  r6, ptable
    mov  r8, #4
41: ldr  ip, [r6]
    cmp  ip, r3
    bne  42f
    ldr  ip, [r6, #4]
    cmp  ip, r7
    beq  43f
42: add  r6, r6, #12
    subs r8, r8, #1
    bne  41b
    b    5f
43: ldr  r6, [r6, #8]               @ the original x | w << 16
    ldm  r1, {r3, r5, r7, r8, ip, lr}
    uxth r7, r6
    lsr  ip, r6, #16
    stm  sp, {r3, r5, r7, r8, ip, lr}
    mov  r1, sp
    mov  r5, #0                     @ not a letterbox layer: frame guide (hook C) left alone
    b    5f
#else
    b    5f
#endif
6:  ldr  r6, [r6, #8]               @ the original y | h << 16
    ldm  r1, {r3, r5, r7, r8, ip, lr}
    uxth r8, r6
    lsr  lr, r6, #16
    stm  sp, {r3, r5, r7, r8, ip, lr}
    mov  r1, sp
    mov  r5, #1
5:  mov  r0, r4
    movw ip, #:lower16:ORIG_B
    movt ip, #:upper16:ORIG_B
    blx  ip
    mov  r4, r0
    adr  r6, ring
    mov  r8, #4
    mov  r3, #0
7:  ldr  ip, [r6], #4
    cmp  ip, r4
    streq r3, [r6, #-4]
    subs r8, r8, #1
    bne  7b
    cmp  r5, #0
    beq  8f
    ldr  r3, ringi
    adr  r6, ring
    str  r4, [r6, r3, lsl #2]
    add  r3, r3, #1
    and  r3, r3, #3
    str  r3, ringi
8:  mov  r0, r4
    add  sp, sp, #0x18
    pop  {r4, r5, r6, r7, r8, pc}

@ ---- C: replaces `bl C02F2B78` at 7 frame-guide sites (r0 object, r1 rect {x, y, w, h}) ----
hookC:
    ldr  ip, factor
    cmp  ip, #0
    beq  20f
    ldr  ip, [r0, #0xc]
    push {r4, r5, r6, r7, r8, lr}
    adr  r4, ring
    mov  r5, #4
10: ldr  r6, [r4], #4
    cmp  r6, ip
    beq  11f
    subs r5, r5, #1
    bne  10b
    pop  {r4, r5, r6, r7, r8, lr}
20: movw ip, #:lower16:ORIG_C
    movt ip, #:upper16:ORIG_C
    bx   ip
11: sub  sp, sp, #0x10
    ldr  r5, factor
    ldr  r4, [ip, #0x14]
    mul  r6, r4, r5
    lsr  r6, r6, #16
    bic  r6, r6, #1
    sub  r6, r4, r6
    lsr  r6, r6, #1
    bic  r6, r6, #1
    ldm  r1, {r3, r4, r7, r8}
    mul  r4, r4, r5
    asr  r4, r4, #16
    add  r4, r4, r6
    cmp  r8, #0x10
    mulgt r8, r8, r5
    lsrgt r8, r8, #16
    stm  sp, {r3, r4, r7, r8}
    mov  r1, sp
    movw ip, #:lower16:ORIG_C
    movt ip, #:upper16:ORIG_C
    blx  ip
    add  sp, sp, #0x10
    pop  {r4, r5, r6, r7, r8, pc}
#ifdef PILLAR
tafac:    .word TAFACTOR
ptable:   .space 48
#endif
#ifdef DSQZ_DIAG
@ log each distinct display rectangle hook A sees, BEFORE it is changed: 10 entries x 16 bytes at LOG+4,
@ LOG+0 = calls. entry = {+0x78|+0x7a<<16, +0x7c|+0x7e<<16, +0x80|+0x82<<16, vtable of r0 | order<<28 (low 28 bits)}
.equ LOG, 0xC072F740
diaglog:
    push {r4, r5, r6, r7, r8, lr}
    movw r4, #:lower16:LOG
    movt r4, #:upper16:LOG
    ldr  r5, [r4]
    add  r5, r5, #1
    str  r5, [r4]
    ldrh r1, [r6, #0x78]
    ldrh r2, [r6, #0x7a]
    orr  r1, r1, r2, lsl #16
    ldrh r2, [r6, #0x7c]
    ldrh r3, [r6, #0x7e]
    orr  r2, r2, r3, lsl #16
    ldrh r3, [r6, #0x80]
    ldrh r7, [r6, #0x82]
    orr  r3, r3, r7, lsl #16
    ldr  r7, [r0]
    add  r4, r4, #4
    mov  r8, #10
30: ldr  ip, [r4]
    cmp  ip, #0
    beq  31f
    cmp  ip, r1
    ldreq ip, [r4, #4]
    cmpeq ip, r2
    ldreq ip, [r4, #8]
    cmpeq ip, r3
    beq  32f
    add  r4, r4, #16
    subs r8, r8, #1
    bne  30b
    b    32f
31: stmia r4, {r1, r2, r3, r7}
32: pop  {r4, r5, r6, r7, r8, pc}
#endif
end:
.globl A_OFF, B_OFF, C_OFF
.equ A_OFF, hookA - base
.equ B_OFF, hookB - base
.equ C_OFF, hookC - base
