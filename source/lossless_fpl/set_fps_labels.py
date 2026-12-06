#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
"""Rename two rows of the CINE Frame Rate menu (fp L 3.02).

    python3 set_fps_labels.py IN_PATCH OUT_PATCH LABEL25 LABEL2997

The Frame Rate popup reads six copies of one CSV (0xC0F9E588 .. 0xC0F9EA9C, next to the
Bit Depth and Resolution CSVs). Row 3 (text id 0317) is 25p and row 4 (0318) is 29.97p.
Each label must be exactly 4 characters, so every CSV keeps its length.
"""
import sys, struct, pathlib

HERE = pathlib.Path(__file__).resolve().parent
B = 0xC0000000
CSVS = (0xC0F9E588, 0xC0F9E68C, 0xC0F9E790, 0xC0F9E894, 0xC0F9E998, 0xC0F9EA9C)
CSV_LEN = 257


def main():
    src, dst, l25, l30 = sys.argv[1:5]
    assert len(l25) == 4 and len(l30) == 4, 'labels must be 4 characters'
    stock = (HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes()
    fl = bytearray(stock)
    lines = pathlib.Path(src).read_text().rstrip('\n').split('\n')
    used = set()
    for l in lines:
        if l.startswith('mem set'):
            a, v = int(l.split()[2], 16), int(l.split()[3], 16)
            fl[a - B:a - B + 4] = struct.pack('<I', v)
            used.add(a)
    words = set()
    for s in CSVS:
        old = bytes(fl[s - B:s - B + CSV_LEN])
        for row, new in ((b'\n3,0317,', f'\n3,{l25},'.encode()), (b'\n4,0318,', f'\n4,{l30},'.encode())):
            assert old.count(row) == 1, f'{s:#x}: frame-rate CSV not recognised'
            i = s - B + old.index(row)
            fl[i:i + len(new)] = new
            words.update(range((B + i) & ~3, (B + i + len(new) + 3) & ~3, 4))
    assert not (words & used), 'frame-rate CSV already patched'
    out = lines + [f'mem set 0x{a:08X} 0x{struct.unpack_from("<I", fl, a - B)[0]:08X}' for a in sorted(words)]
    pathlib.Path(dst).write_text('\n'.join(out) + '\n')
    print(f'Frame Rate menu: 25p -> {l25}, 29.97p -> {l30} ({len(words)} words)')


if __name__ == '__main__':
    main()
