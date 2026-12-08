#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
"""Rewrite the Resolution popup CSV (B2_5_3.cvm, 0xC0F9E52C, 89 B) so slot 2 reads TEXT (<= 22 chars):
IMAGE column dropped, NO column zero-padded to keep 89 bytes (tested card 144).
    python3 set_label.py IN_PATCH OUT_PATCH "TEXT" [ROW]      ROW 2 (default, FHD slot) or 1 (UHD slot; FHD keeps 0314)"""
import sys, struct, pathlib
HERE = pathlib.Path(__file__).resolve().parent
B, S, N = 0xC0000000, 0xC0F9E52C, 89
src, dst, text = sys.argv[1], sys.argv[2], sys.argv[3].encode()
row = int(sys.argv[4]) if len(sys.argv) > 4 else 2
fl = bytearray((HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes())
lines = pathlib.Path(src).read_text().rstrip('\n').split('\n')
for l in lines:
    if l.startswith('mem set'):
        a, v = int(l.split()[2], 16), int(l.split()[3], 16); fl[a - B:a - B + 4] = struct.pack('<I', v)
t1, t2 = (text, b'0314') if row == 1 else (b'0313', text)
body = lambda z1, z2: (b'\xef\xbb\xbfNO,TEXT,Popup,Enabled,Enabled2\r\n' + b'0' * z1 + b'1,' + t1 + b',Popup,1,2\r\n' +
                       b'0' * z2 + b'2,' + t2 + b',Popup,1,2\r\n')
pad = N - len(body(0, 0)); assert 0 <= pad, 'label too long'
new = body(pad // 2, pad - pad // 2); assert len(new) == N
fl[S - B:S - B + N] = new
lo, hi = S & ~3, (S + N + 3) & ~3
out = [l for l in lines if not (l.startswith('mem set') and lo <= int(l.split()[2], 16) < hi)]
out += [f'mem set 0x{a:08X} 0x{struct.unpack_from("<I", fl, a - B)[0]:08X}' for a in range(lo, hi, 4)]
pathlib.Path(dst).write_text('\n'.join(out) + '\n')
print(new)
