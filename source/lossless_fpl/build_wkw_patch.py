#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
"""WKW step-print: low frame rates straight from the sensor on the OG format cards (mode 204).

    python3 build_wkw_patch.py IN_PATCH OUT_PATCH

Changes, on top of an og78-style patch list (OG cave at 0xC072FEA0 picks the mode-204 timing by the
descriptor fps float and stores it at 0xC0B9113C/40):
  * fps slot 25    -> 12.000 fps  (hmax 580, tail 1060, vmax 10344: 72e6 / (580*10343 + 1060))
  * fps slot 29.97 ->  8.000 fps  (hmax 580, tail  720, vmax 15517: 72e6 / (580*15516 +  720))
  * slot 24/23.98 unchanged (24.000).
  * Shutter ANGLE: the angle branch asks the mode record for its nominal fps (callsite 0xC0205FB4 =
    fp 5.02 0xC02092CC, Bei's SHUTTER_ANGLE_NOMINAL_FPS.md). It is re-pointed at a wrapper (0xC072FC90)
    that calls the stock getter first and returns 12 / 8 only when the timing pair is exactly one of the
    two tuples above; anything else keeps the stock answer. So 360 deg = 1/12 or 1/8 s.
The DNG still carries the slot's fps tag (25 / 29.97): set the clip to 12 / 8 fps in Resolve.
"""
import sys, struct, pathlib, subprocess, tempfile
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_lossless_fpl import elf_text_raw

B = 0xC0000000
WRAP = 0xC072FC90                      # free in every list up to now (0xC072FC90-0xC072FD00, 112 B)
CALLSITE, GETTER = 0xC0205FB4, 0xC032C820
VMAX_MAX = 16383                       # per-mode limit word (0x3FFF) in the sensor timing table; stock max vmax is 12412

def tuple_for(f):
    """(hmax | tail<<16, vmax | x<<16) for an exact integer fps: 72e6 = hmax*(vmax-1) + tail, tail 600..1460.
    hmax 580 (mode 204 stock) when vmax fits under VMAX_MAX, else 1122 (stock hmax of the 9.96 fps modes 0/129)."""
    total = 72_000_000 // f
    assert total * f == 72_000_000
    for hmax in (580, 1122):
        for v1 in range(total // hmax, 0, -1):
            tail = total - hmax * v1
            if 600 <= tail <= 1460:
                if v1 + 1 <= VMAX_MAX:
                    return (hmax | tail << 16, (v1 + 1) | 0xC << 16)
                break
    raise ValueError(f)

# --fps A B : fps for slot 25 and slot 29.97 (default 12 8 = card 173)
FA, FB = (int(x) for x in sys.argv[sys.argv.index('--fps') + 1:][:2]) if '--fps' in sys.argv else (12, 8)
# stock OG cave tuples (24.000 / 25.000 / 29.97); a slot asked at its own rate keeps its stock timing
S24, S25, S30 = (0x03340244, 0x000C1434), (0x05B40244, 0x000C1364), (0x026C0244, 0x000C102E)
T12 = S25 if FA == 25 else tuple_for(FA)
T8 = S30 if FB in (30, 2997) else tuple_for(FB)
FB = 30 if FB == 2997 else FB          # nominal is an integer: 29.97 -> 30 (180 deg = 1/60)

def fps(t):
    hmax, tail, vmax = t[0] & 0xFFFF, t[0] >> 16, t[1] & 0xFFFF
    return 72e6 / (hmax * (vmax - 1) + tail)

def asm(src):
    with tempfile.TemporaryDirectory() as t:
        s = pathlib.Path(t) / 's.S'; s.write_text(src); o = pathlib.Path(t) / 's.o'
        subprocess.run(['clang', '-x', 'assembler-with-cpp', '-target', 'armv7a-none-eabi', '-c', '-o', str(o), str(s)],
                       check=True)
        return elf_text_raw(o.read_bytes())

def bl(at, to):
    off = (to - (at + 8)) >> 2
    assert -(1 << 23) <= off < (1 << 23)
    return 0xEB000000 | (off & 0xFFFFFF)

WRAP_S = f"""
.syntax unified
.arm
.text
    push  {{r4, lr}}
    nop                                    @ -> bl GETTER (stock getter, r0 = mode), filled in below
    movw  r3, #0x113c
    movt  r3, #0xc0b9
    ldr   r1, [r3]
    ldr   r2, [r3, #4]
    movw  r3, #{T12[0] & 0xFFFF:#x}
    movt  r3, #{T12[0] >> 16:#x}
    cmp   r1, r3
    bne   1f
    movw  r3, #{T12[1] & 0xFFFF:#x}
    movt  r3, #{T12[1] >> 16:#x}
    cmp   r2, r3
    moveq r0, #{FA}
    pop   {{r4, pc}}
1:  movw  r3, #{T8[0] & 0xFFFF:#x}
    movt  r3, #{T8[0] >> 16:#x}
    cmp   r1, r3
    bne   2f
    movw  r3, #{T8[1] & 0xFFFF:#x}
    movt  r3, #{T8[1] >> 16:#x}
    cmp   r2, r3
    moveq r0, #{FB}
2:  pop   {{r4, pc}}
"""

TIMING_S = f"""
.syntax unified
.arm
.text
    movw r0, #{T12[0] & 0xFFFF:#x}
    movt r0, #{T12[0] >> 16:#x}
    movw r3, #{T12[1] & 0xFFFF:#x}
    movw r0, #{T8[0] & 0xFFFF:#x}
    movt r0, #{T8[0] >> 16:#x}
    movw r3, #{T8[1] & 0xFFFF:#x}
"""

# --nomfix: instead of the angle-callsite wrapper, write the selected nominal fps into mode 204's record (+0x40,
# stock 57) right after the OG cave stores the timing pair, so EVERY reader (angle branch, AE limits, UI) sees it.
# Slot 24/23.98 gets 24. Matched on the vmax word just stored (r3); anything else writes the stock 57 back. r0/r2/r3/ip are free there
# (popped at 0xC072FF74).
NOMFIX = '--nomfix' in sys.argv
REC204_NOM, NOM_STOCK, CAVE_EXIT, CAVE_B = 0xC0B91EC0, 57, 0xC072FF74, 0xC072FF08
NOM_S = f"""
.syntax unified
.arm
.text
    movw  r2, #{REC204_NOM & 0xFFFF:#x}
    movt  r2, #{REC204_NOM >> 16:#x}
    mov   r0, #{NOM_STOCK}
    movw  ip, #{S24[1] & 0xFFFF:#x}
    movt  ip, #{S24[1] >> 16:#x}
    cmp   r3, ip
    moveq r0, #24
    movw  ip, #{T12[1] & 0xFFFF:#x}
    movt  ip, #{T12[1] >> 16:#x}
    cmp   r3, ip
    moveq r0, #{FA}
    movw  ip, #{T8[1] & 0xFFFF:#x}
    movt  ip, #{T8[1] >> 16:#x}
    cmp   r3, ip
    moveq r0, #{FB}
    str   r0, [r2]
    nop                                    @ -> b CAVE_EXIT
"""

def b(at, to):
    return (bl(at, to) & 0x00FFFFFF) | 0xEA000000

def main():
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    lines = src.read_text().rstrip('\n').split('\n')
    m = {int(l.split()[2], 16): int(l.split()[3], 16) for l in lines if l.startswith('mem set')}
    stock = pathlib.Path(HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes()
    word = lambda a: m.get(a, struct.unpack_from('<I', stock, a - B)[0])
    # the OG fps cave must be the known one
    expect = {0xC072FEA4: 0xE3002000, 0xC072FEA8: 0xE34421C8, 0xC072FEB4: 0xE34421F0,
              0xC072FED8: 0xE34005B4, 0xC072FEDC: 0xE3013364, 0xC072FEEC: 0xE340026C, 0xC072FEF0: 0xE301302E,
              0xC072FEF8: 0xE301213C, 0xC072FEFC: 0xE34C20B9, CALLSITE: bl(CALLSITE, GETTER),
              0xC072FED4: 0xE3000244, 0xC072FEE8: 0xE3000244, CAVE_B: b(CAVE_B, CAVE_EXIT)}
    assert struct.unpack_from('<I', stock, REC204_NOM - B)[0] == NOM_STOCK and struct.unpack_from('<I', stock, REC204_NOM - 0x40 - B)[0] == 204
    for a, v in expect.items():
        assert word(a) == v, f'{a:#x}: {word(a):#010x} != {v:#010x}'
    assert not any(WRAP <= a < WRAP + 0x70 for a in m), 'wrapper cave already used'
    t = struct.unpack('<6I', asm(TIMING_S))
    new = {0xC072FED4: t[0], 0xC072FED8: t[1], 0xC072FEDC: t[2], 0xC072FEE8: t[3], 0xC072FEEC: t[4], 0xC072FEF0: t[5]}
    tail = []
    if NOMFIX:
        w = asm(NOM_S)
        ws = list(struct.unpack(f'<{len(w) // 4}I', w))
        ws[-1] = b(WRAP + 4 * (len(ws) - 1), CAVE_EXIT)
        new.update({WRAP + 4 * i: v for i, v in enumerate(ws)})
        new[CAVE_B] = b(CAVE_B, WRAP)
        what = f'nominal fix {len(w)} B at {WRAP:#x}'
    else:
        w = asm(WRAP_S)
        assert len(w) <= 0x70, len(w)
        ws = list(struct.unpack(f'<{len(w) // 4}I', w))
        ws[1] = bl(WRAP + 4, GETTER)                # exact BL, independent of how the assembler resolved it
        new.update({WRAP + 4 * i: v for i, v in enumerate(ws)})
        tail = [f'mem set 0x{CALLSITE:08x} 0x{bl(CALLSITE, WRAP):08x}']
        what = f'wrapper {len(w)} B at {WRAP:#x}'
    assert len(w) <= 0x70
    # unchanged words need no line
    new = {a: v for a, v in new.items() if word(a) != v}
    cave = [f'mem set 0x{a:08x} 0x{v:08x}' for a, v in sorted(new.items())]
    out = [l for l in lines if not (l.startswith('mem set') and int(l.split()[2], 16) in new)]
    # cave words first (with the rest of the cave code), callsite last
    out += cave + tail
    dst.write_text('\n'.join(out) + '\n')
    print(f'25 slot -> {fps(T12):.4f} fps {T12[0]:#010x}/{T12[1]:#010x}, 29.97 slot -> {fps(T8):.4f} fps {T8[0]:#010x}/{T8[1]:#010x}; {what}')

if __name__ == '__main__':
    main()
