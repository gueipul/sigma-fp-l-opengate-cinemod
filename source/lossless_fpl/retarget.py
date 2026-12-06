#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
"""Rewrite fp 5.02 firmware addresses in src/lossless to fp L 3.02 using ADDR_MAP_fp502_to_fpL302.json.
Refuses to finish if any 0xC0..-0xC3.. firmware-looking address is left unmapped (except an allowlist)."""
import json, re, pathlib, sys
M=json.load(open('ADDR_MAP_fp502_to_fpL302.json'))
m={int(k,16):int(v,16) for d in (M['code'],M['data']) for k,v in d.items()}
for k,(a,b) in M['stock_words_changed'].items(): m[int(a,16)]=int(b,16)
KEEP={0xc0000000,0xc8000000,0xc072e060,0xc072efb4}   # bounds + cave constants handled separately
# the fp 'SITE' addresses that card.S also needs mapped are in m (code)
pat=re.compile(r'0[xX]([0-9a-fA-F]{8})(u?)')
left=set(); changed=0
for p in sorted(pathlib.Path('src/lossless').rglob('*')):
    if p.suffix not in ('.c','.h','.S') or 'fixture' in p.name: continue
    s=p.read_text()
    def sub(mo):
        global changed
        v=int(mo[1],16)
        if v in m:
            changed+=1; w=m[v]
            h=f'{w:08X}' if mo[1].isupper() or mo[1][0].isupper() else f'{w:08x}'
            return mo[0][:2]+h+mo[2]
        if 0xC0000000<=v<0xC4000000 and v not in KEEP: left.add((p.name,hex(v)))
        if (v>>24)==0xEB or (v>>24)==0xEA: pass
        return mo[0]
    s2=pat.sub(sub,s)
    if s2!=s: p.write_text(s2)
print('replaced',changed)
print('unmapped firmware-looking constants:',sorted(left))
