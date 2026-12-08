#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
"""WKW step-print on chosen Frame Rate slots of an hfps list; every other slot keeps its stock timing.

    python3 build_wkw_slot.py IN_PATCH OUT_PATCH SLOT=FPS:LABEL [SLOT=FPS:LABEL ...]
    e.g.  30=8:WKW8          (29.97 slot -> 8 fps, menu row "WKW8")
          30=33.333:33.3     (29.97 slot -> 33.333 fps, menu row "33"; labels up to 4 chars, space-padded)
          48=8:WKW8 50=6:WKW6 (= build_wkw_4850.py)

SLOT is 25, 30 (29.97), 48 or 50. IN must be an hfps list (0xC072FEA4 -> wrapper 0xC072F940, hfps_wrapper.S)
WITHOUT add_anglefix. Writes the new timing into the wrapper, the nominal-fps fix (table 24/25/30/48/50 with the
changed slots replaced, so the shutter angle is right on every slot) and the 4-character menu labels.
Run add_cinegate.py after it.
"""
import sys, struct, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv, sys.argv = sys.argv, sys.argv[:1]          # build_wkw_patch parses argv at import
from build_wkw_patch import asm, b, B, WRAP, REC204_NOM, NOM_STOCK, CAVE_EXIT, CAVE_B, tuple_for, fps
sys.argv = _argv

HFPS = 0xC072F940
CSVS = (0xC0F9E588, 0xC0F9E68C, 0xC0F9E790, 0xC0F9E894, 0xC0F9E998, 0xC0F9EA9C)
CSV_LEN = 257
# slot -> (wrapper label, stock vmax word, menu row prefix)
SLOTS = {25: ('f25', 0x000C1364, b'\n3,0317,'), 30: ('f30', 0x000C102E, b'\n4,0318,'),
         48: ('f48', 0x000C0A1A, b'\n5,2115,'), 50: ('f50', 0x000C09B2, b'\n6,0319,')}


def timing(f):
    """tuple_for(f) when 72 MHz / f is whole; else the nearest whole period with the same hmax/tail rules."""
    if f == int(f) and 72_000_000 % int(f) == 0:
        return tuple_for(int(f))
    total = round(72_000_000 / f)
    for hmax in (580, 1122):
        for v1 in range(total // hmax, 0, -1):
            tail = total - hmax * v1
            if 600 <= tail <= 1460:
                if v1 + 1 <= 16383:
                    return (hmax | tail << 16, (v1 + 1) | 0xC << 16)
                break
    raise ValueError(f)


def wrapper(subs):
    s = (HERE / 'hfps_wrapper.S').read_text()
    for lbl, t in subs.items():
        pat = re.compile(rf'({lbl}: movw r0, #)0x[0-9a-f]+(.*?\n\s+movt r0, #)0x[0-9a-f]+(.*?\n\s+movw r3, #)0x[0-9a-f]+(.*?\n\s+movt r3, #)0x[0-9a-f]+')
        s, n = pat.subn(lambda m: f'{m.group(1)}{t[0] & 0xFFFF:#06x}{m.group(2)}{t[0] >> 16:#06x}{m.group(3)}{t[1] & 0xFFFF:#06x}{m.group(4)}{t[1] >> 16:#06x}', s)
        assert n == 1, lbl
    w = asm(s)
    return list(struct.unpack(f'<{len(w) // 4}I', w))


def main():
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    req = {}
    for a in sys.argv[3:]:
        slot, rest = a.split('=')
        f, lab = rest.split(':')
        assert int(slot) in SLOTS and 1 <= len(lab) <= 4, a
        req[int(slot)] = (float(f), lab.ljust(4))         # menu text is padded to 4 characters (CSV length fixed)
    assert req, __doc__
    lines = src.read_text().rstrip('\n').split('\n')
    m = {int(l.split()[2], 16): int(l.split()[3], 16) for l in lines if l.startswith('mem set')}
    stock = (HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes()
    word = lambda a: m.get(a, struct.unpack_from('<I', stock, a - B)[0])
    assert word(0xC072FEA4) == b(0xC072FEA4, HFPS), 'not an hfps list (0xC072FEA4 must branch to 0xC072F940)'
    old = wrapper({})
    assert all(word(HFPS + 4 * i) == v for i, v in enumerate(old)), 'hfps wrapper in the list differs from hfps_wrapper.S'
    assert word(CAVE_B) == b(CAVE_B, CAVE_EXIT), 'run this BEFORE add_anglefix'
    assert not any(WRAP <= a < WRAP + 0x70 for a in m), '0xC072FC90 cave already used'
    T = {s: timing(f) for s, (f, _) in req.items()}
    new_w = wrapper({SLOTS[s][0]: t for s, t in T.items()})
    assert len(new_w) == len(old)
    new = {HFPS + 4 * i: v for i, v in enumerate(new_w) if v != old[i]}
    table = {0x000C1434: 24}
    for s, (_, vmax, _) in SLOTS.items():
        if s in req:
            table[T[s][1]] = round(req[s][0])          # nominal fps is an integer (33.33 -> 33)
        else:
            table[vmax] = 30 if s == 30 else s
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
    fl = bytearray(stock)
    for a, v in {**m, **new}.items():
        fl[a - B:a - B + 4] = struct.pack('<I', v)
    words = set()
    for s in CSVS:
        cur = bytes(fl[s - B:s - B + CSV_LEN])
        for slot, (_, lab) in req.items():
            row = SLOTS[slot][2]
            assert cur.count(row) == 1, f'{s:#x}: frame-rate CSV row for {slot} not found'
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
    print('; '.join(f'slot {s} -> {fps(T[s]):.4f} fps ({req[s][1]})' for s in req) +
          f'; {sum(1 for a in new if HFPS <= a < HFPS + 0x100)} wrapper words; nominal {sorted(table.values())}; {len(words)} menu words')


if __name__ == '__main__':
    main()
