#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
"""WKW step-print on the 48p / 50p slots of an hfps list, keeping 24 / 25 / 29.97 normal.

    python3 build_wkw_4850.py IN_PATCH OUT_PATCH [--fps 8 6] [--labels WKW8 WKW6]

IN must be an hfps list (0xC072FEA4 branches to the 48/50p wrapper at 0xC072F940, hfps_wrapper.S)
WITHOUT add_anglefix. This script
  * rewrites the 48p and 50p timing pairs inside the wrapper to FA / FB fps (tuples from build_wkw_patch),
  * adds the nominal-fps fix (as add_anglefix.py) with table 24, 25, 30, FA, FB so the shutter angle is right
    on every slot,
  * renames Frame Rate menu rows 5 (48p, text 2115) and 6 (50p, text 0319) to the 4-character labels.
Run add_cinegate.py after it, as for every card.
"""
import sys, struct, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_wkw_patch import asm, b, B, WRAP, REC204_NOM, NOM_STOCK, CAVE_EXIT, CAVE_B, tuple_for, fps
from build_wkw_hfps import HFPS, wrapper as _unused  # noqa: F401  (same wrapper source)
import re

CSVS = (0xC0F9E588, 0xC0F9E68C, 0xC0F9E790, 0xC0F9E894, 0xC0F9E998, 0xC0F9EA9C)
CSV_LEN = 257


def opt(name, default):
    if name in sys.argv:
        i = sys.argv.index(name)
        v = sys.argv[i + 1:i + 3]
        del sys.argv[i:i + 3]
        return v
    return default


FA, FB = (int(x) for x in opt('--fps', ['8', '6']))
LA, LB = opt('--labels', [f'WKW{FA}', f'WKW{FB}'])
assert len(LA) == 4 and len(LB) == 4, 'labels must be 4 characters'
T48, T50 = tuple_for(FA), tuple_for(FB)


def wrapper(t48=None, t50=None):
    s = (HERE / 'hfps_wrapper.S').read_text()
    def sub(lbl, t, s):
        if t is None:
            return s
        pat = re.compile(rf'({lbl}: movw r0, #)0x[0-9a-f]+(.*?\n\s+movt r0, #)0x[0-9a-f]+(.*?\n\s+movw r3, #)0x[0-9a-f]+(.*?\n\s+movt r3, #)0x[0-9a-f]+')
        s2, n = pat.subn(lambda m: f'{m.group(1)}{t[0] & 0xFFFF:#06x}{m.group(2)}{t[0] >> 16:#06x}{m.group(3)}{t[1] & 0xFFFF:#06x}{m.group(4)}{t[1] >> 16:#06x}', s)
        assert n == 1, lbl
        return s2
    w = asm(sub('f50', t50, sub('f48', t48, s)))
    return list(struct.unpack(f'<{len(w) // 4}I', w))


def main():
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    lines = src.read_text().rstrip('\n').split('\n')
    m = {int(l.split()[2], 16): int(l.split()[3], 16) for l in lines if l.startswith('mem set')}
    stock = (HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes()
    word = lambda a: m.get(a, struct.unpack_from('<I', stock, a - B)[0])
    assert word(0xC072FEA4) == b(0xC072FEA4, HFPS), 'not an hfps list (0xC072FEA4 must branch to 0xC072F940)'
    old = wrapper()
    assert all(word(HFPS + 4 * i) == v for i, v in enumerate(old)), 'hfps wrapper in the list differs from hfps_wrapper.S'
    assert word(CAVE_B) == b(CAVE_B, CAVE_EXIT), 'run this BEFORE add_anglefix'
    assert not any(WRAP <= a < WRAP + 0x70 for a in m), '0xC072FC90 cave already used'
    new_w = wrapper(T48, T50)
    assert len(new_w) == len(old)
    new = {HFPS + 4 * i: v for i, v in enumerate(new_w) if v != old[i]}
    table = {0x000C1434: 24, 0x000C1364: 25, 0x000C102E: 30, T48[1]: FA, T50[1]: FB}
    assert len(table) == 5, 'vmax keys collide'
    body = '\n'.join(f'    movw ip, #{k & 0xFFFF:#x}\n    movt ip, #{k >> 16:#x}\n    cmp r3, ip\n    moveq r0, #{f}'
                     for k, f in table.items())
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
    new.update({WRAP + 4 * i: v for i, v in enumerate(ws)})
    new[CAVE_B] = b(CAVE_B, WRAP)
    # Frame Rate menu labels, rows 5 (48p) and 6 (50p)
    fl = bytearray(stock)
    for a, v in {**m, **new}.items():
        fl[a - B:a - B + 4] = struct.pack('<I', v)
    words = set()
    for s in CSVS:
        cur = bytes(fl[s - B:s - B + CSV_LEN])
        for row, lab in ((b'\n5,2115,', LA), (b'\n6,0319,', LB)):
            assert cur.count(row) == 1, f'{s:#x}: frame-rate CSV not recognised'
            i = s - B + cur.index(row)
            rep = row[:3] + lab.encode() + b','
            fl[i:i + len(rep)] = rep
            words.update(range((B + i) & ~3, (B + i + len(rep) + 3) & ~3, 4))
    assert not (words & set(m)), 'frame-rate CSV already patched'
    for a in words:
        new[a] = struct.unpack_from('<I', fl, a - B)[0]
    out = [l for l in lines if not (l.startswith('mem set') and int(l.split()[2], 16) in new)]
    out += [f'mem set 0x{a:08x} 0x{v:08x}' for a, v in sorted(new.items())]
    dst.write_text('\n'.join(out) + '\n')
    print(f'48p slot -> {fps(T48):.4f} fps ({LA}), 50p slot -> {fps(T50):.4f} fps ({LB}); '
          f'{sum(1 for a in new if HFPS <= a < HFPS + 0x100)} wrapper words; nominal {sorted(table.values())} '
          f'({len(code)} B); {len(words)} menu words')


if __name__ == '__main__':
    main()
