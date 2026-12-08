#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
"""Free-length texts in the six Frame Rate pop-up CSVs (257 B each), e.g. "33 fps" instead of the 4-char "33  ".

    python3 set_fps_rows.py IN_PATCH OUT_PATCH ROW=TEXT [ROW=TEXT ...] [off=ROW,ROW]   e.g. 1="33 fps" off=7,8,9
    off=7,8,9 hides rows 7-9 (59.94 / 100 / 119.88, not handled by the hfps wrapper): Enabled,Enabled2 = 0,0,
    the way the stock CSVs grey out rates a mode does not offer (card 230)

Same trick as set_label.py (Resolution pop-up, tested card 144): the IMAGE column ("blank") is dropped, which
frees 6 bytes per row, and the NO column is zero-padded so every CSV keeps its exact length. Rows already
relabelled by build_wkw_slot.py / add_2398_slot.py keep their text, with the space padding removed.
The camera's string tables are read at boot (before AutoRun), so renaming "23.98 fps" there does nothing (card 223).
"""
import sys, struct, pathlib
HERE = pathlib.Path(__file__).resolve().parent
B = 0xC0000000
CSVS = (0xC0F9E588, 0xC0F9E68C, 0xC0F9E790, 0xC0F9E894, 0xC0F9E998, 0xC0F9EA9C)
N = 257
BOM = b'\xef\xbb\xbf'


def main():
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    args = [a.split('=', 1) for a in sys.argv[3:]]
    off = {int(r) for k, v in args if k == 'off' for r in v.split(',')}
    req = {int(k): v.encode() for k, v in args if k != 'off'}
    lines = src.read_text().rstrip('\n').split('\n')
    m = {int(l.split()[2], 16): int(l.split()[3], 16) for l in lines if l.startswith('mem set')}
    fl = bytearray((HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes())
    for a, v in m.items():
        fl[a - B:a - B + 4] = struct.pack('<I', v)
    new = {}
    for s in CSVS:
        cur = bytes(fl[s - B:s - B + N])
        conv = cur.startswith(BOM + b'NO,TEXT,Popup,Enabled,Enabled2\r\n')     # already rewritten once: re-run OK
        assert conv or cur.startswith(BOM + b'NO,TEXT,Popup,IMAGE,Enabled,Enabled2\r\n'), hex(s)
        rows = []
        for r in cur[len(BOM):].split(b'\r\n')[1:-1]:
            if conv:
                no, text, popup, en, en2 = r.split(b',')
            else:
                no, text, popup, _img, en, en2 = r.split(b',')
            text = req.get(int(no), text.rstrip(b' '))
            assert b',' not in text and b'\r' not in text
            if int(no) in off: en, en2 = b'0', b'0'
            rows.append([int(no), text, popup, en, en2])
        body = lambda z: (BOM + b'NO,TEXT,Popup,Enabled,Enabled2\r\n' +
                          b''.join(b'0' * z[i] + b'%d,%s,%s,%s,%s\r\n' % (no, t, p, e, e2)
                                   for i, (no, t, p, e, e2) in enumerate(rows)))
        pad = N - len(body([0] * len(rows)))
        assert pad >= 0, f'{s:#x}: texts too long by {-pad} bytes'
        z = [pad // len(rows) + (1 if i < pad % len(rows) else 0) for i in range(len(rows))]
        out = body(z)
        assert len(out) == N
        fl[s - B:s - B + N] = out
        for a in range(s & ~3, (s + N + 3) & ~3, 4):
            new[a] = struct.unpack_from('<I', fl, a - B)[0]
        print(hex(s), out[len(BOM):].replace(b'\r\n', b'|').decode())
    out = [l for l in lines if not (l.startswith('mem set') and int(l.split()[2], 16) in new)]
    out += [f'mem set 0x{a:08x} 0x{v:08x}' for a, v in sorted(new.items())]
    dst.write_text('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
