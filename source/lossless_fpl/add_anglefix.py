#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
"""Shutter-ANGLE fix for every mode-204 format card (OG / 1:1 / 4:3 / 6:5, normal or desqueeze, lossless or not).

    python3 add_anglefix.py IN_PATCH OUT_PATCH

Bug: all format cards run on sensor mode 204, whose record keeps nominal fps 57 (+0x40, 0xC0B91EC0). The
shutter-angle branch converts angle -> time with that number, so 180 deg at 25p became 1/125 (SSD clips
A001_951-956). Fix (proven on card 176, clips A001_968-971): right after the fps cave stores the timing pair
(0xC072FEF8..FF04, both the OG cave and the hfps wrapper end there), write the matching nominal fps into the
record; unknown timing writes the stock 57 back. Code at 0xC072FC90, cave exit 0xC072FF08 re-pointed at it.
Timing itself is untouched.
"""
import sys, struct, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_wkw_patch import asm, b, B, WRAP, REC204_NOM, NOM_STOCK, CAVE_EXIT, CAVE_B

# vmax|x<<16 word the caves store -> nominal fps
NOMINAL = {0x000C1434: 24, 0x000C1364: 25, 0x000C102E: 30, 0x000C0A1A: 48, 0x000C09B2: 50}

def movw_imm(w):
    return ((w >> 4) & 0xF000) | (w & 0xFFF)

def main():
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    lines = src.read_text().rstrip('\n').split('\n')
    m = {int(l.split()[2], 16): int(l.split()[3], 16) for l in lines if l.startswith('mem set')}
    stock = (HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes()
    word = lambda a: m.get(a, struct.unpack_from('<I', stock, a - B)[0])
    for a, v in {0xC072FEF8: 0xE301213C, 0xC072FEFC: 0xE34C20B9, 0xC072FF00: 0xE5820000, 0xC072FF04: 0xE5823004,
                 CAVE_B: b(CAVE_B, CAVE_EXIT)}.items():
        assert word(a) == v, f'{src.name}: {a:#x} = {word(a):#010x}, expected {v:#010x}'
    assert struct.unpack_from('<I', stock, REC204_NOM - B)[0] == NOM_STOCK
    assert not any(WRAP <= a < WRAP + 0x70 for a in m), f'{src.name}: 0xC072FC90 cave already used'
    # which vmax words does this list's fps code actually store? (movw r3, #imm in the cave)
    stored = {movw_imm(v) for a, v in m.items() if 0xC072F000 <= a < 0xC0730000 and (v & 0xFFF0F000) == 0xE3003000}
    table = {k: f for k, f in NOMINAL.items() if (k & 0xFFFF) in stored}
    assert {24, 25, 30} <= set(table.values()), f'{src.name}: fps cave not recognised ({sorted(map(hex, stored))})'
    body = '\n'.join(f'    movw ip, #{k & 0xFFFF:#x}\n    movt ip, #{k >> 16:#x}\n    cmp r3, ip\n    moveq r0, #{f}'
                     for k, f in sorted(table.items(), key=lambda kv: kv[1]))
    code = asm(f""".syntax unified
.arm
.text
    movw r2, #{REC204_NOM & 0xFFFF:#x}
    movt r2, #{REC204_NOM >> 16:#x}
    mov  r0, #{NOM_STOCK}
{body}
    str  r0, [r2]
    nop
""")
    assert len(code) <= 0x70, len(code)
    ws = list(struct.unpack(f'<{len(code) // 4}I', code))
    ws[-1] = b(WRAP + 4 * (len(ws) - 1), CAVE_EXIT)
    new = {WRAP + 4 * i: v for i, v in enumerate(ws)}
    new[CAVE_B] = b(CAVE_B, WRAP)
    out = [l for l in lines if not (l.startswith('mem set') and int(l.split()[2], 16) in new)]
    out += [f'mem set 0x{a:08x} 0x{v:08x}' for a, v in sorted(new.items())]
    dst.write_text('\n'.join(out) + '\n')
    print(f'{src.name}: nominal fps {sorted(table.values())}, {len(code)} B at {WRAP:#x}')

if __name__ == '__main__':
    main()
