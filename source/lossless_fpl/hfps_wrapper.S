@ SPDX-License-Identifier: GPL-3.0-or-later
@ Copyright (C) 2026 Gueipul
@ Wrapper timing for the format cards on sensor mode 204, extended with 48p and 50p.
@ Entered from 0xC072FEA4 with r3 = descriptor +0x30 (fps float), r1 = descriptor+0x5C; writes the mode-204
@ timing pair (hmax|tail<<16, vmax|x<<16) like the stock wrapper, then continues at 0xC072FEF8 (store).
.syntax unified
.arm
.text
t:
    movw r2, #0
    movt r2, #0x41c8            @ 25.0
    cmp  r3, r2
    beq  f25
    movt r2, #0x41f0            @ 30.0 (29.97)
    cmp  r3, r2
    beq  f30
    movt r2, #0x4240            @ 48.0
    cmp  r3, r2
    beq  f48
    movt r2, #0x4248            @ 50.0
    cmp  r3, r2
    beq  f50
    movw r0, #0x0244            @ default 24.000 (mode 172)
    movt r0, #0x0334
    movw r3, #0x1434
    movt r3, #0x000c
    b    out
f25: movw r0, #0x0244           @ mode 171
    movt r0, #0x05b4
    movw r3, #0x1364
    movt r3, #0x000c
    b    out
f30: movw r0, #0x0244           @ mode 170
    movt r0, #0x026c
    movw r3, #0x102e
    movt r3, #0x000c
    b    out
f48: movw r0, #0x0244           @ mode 168: 48.004
    movt r0, #0x02bc
    movw r3, #0x0a1a
    movt r3, #0x000c
    b    out
f50: movw r0, #0x0244           @ mode 167: 50.015
    movt r0, #0x03fc
    movw r3, #0x09b2
    movt r3, #0x000c
out:
    movw r2, #0xFEF8            @ r2, not ip: ip may be live at the hooked site; r2 is reset at FEF8
    movt r2, #0xC072
    bx   r2
