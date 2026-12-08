#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
"""Rewrite fp 5.02 addresses in this folder's gyro sources to fp L 3.02 (ADDR_MAP_gyro_fp502_to_fpL302.json).
Reports firmware-looking constants left unmapped."""
import json, re, pathlib
M=json.load(open('ADDR_MAP_gyro_fp502_to_fpL302.json'))
m={int(k,16):int(v,16) for d in (M['code'],M['data']) for k,v in d.items()}
KEEP={0xc0000000,0xc072e060,0xc072efb4,0xc072e064,0xc072efa0}
pat=re.compile(r'0[xX]([0-9a-fA-F]{8})')
left={}; changed=0
for p in sorted(pathlib.Path('.').glob('*')):
    if p.suffix not in ('.S','.py') or p.name.startswith('retarget') or p.name=='build_gyro_fpl.py': continue
    s=p.read_text()
    def sub(mo):
        global changed
        v=int(mo[1],16)
        if v in m:
            changed+=1; w=m[v]; return mo[0][:2]+(f'{w:08X}' if mo[1]==mo[1].upper() else f'{w:08x}')
        if 0xC0000000<=v<0xC4000000 and v not in KEEP and not (0xC072E000<=v<0xC0730000): left.setdefault(hex(v),set()).add(p.name)
        return mo[0]
    s2=pat.sub(sub,s)
    if s2!=s: p.write_text(s2)
print('replaced',changed)
for k,v in sorted(left.items()): print('UNMAPPED',k,sorted(v))
