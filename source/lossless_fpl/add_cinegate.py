#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
"""Make the display hook (dsqz_fpl.S, desqueeze 1.5x or normal-lens 1.0x) act ONLY in CINE mode.

    python3 add_cinegate.py IN_PATCH OUT_PATCH

Finds the dsqz block at BASE in IN, recovers its build parameters by re-assembling candidates until one is
byte-identical to what is there, then re-assembles the same parameters with CINE_ONLY and rewrites the block
and the 9 hook-site BLs. Everything else in the patch list is untouched. Refuses if nothing matches exactly.
"""
import sys, struct, pathlib, itertools
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_dsqz_patch as D

def main():
    stby = '--stby-skip' in sys.argv; sys.argv = [a for a in sys.argv if a != '--stby-skip']
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    lines = src.read_text().rstrip('\n').split('\n')
    m = {}
    for l in lines:
        if l.startswith('mem set'):
            m[int(l.split()[2], 16)] = int(l.split()[3], 16)
    if D.BASE not in m: raise SystemExit('no dsqz block in ' + str(src))
    factor, wfac = m[D.BASE], m[D.BASE + 0x48]
    old_len = 0
    while D.BASE + old_len in m and D.BASE + old_len < 0xC072F800: old_len += 4
    old = b''.join(struct.pack('<I', m[D.BASE + i]) for i in range(0, old_len, 4))
    sq_src = 65536 / wfac
    ta_cands = sorted({int(round(65536 * sq_src)), int(65536 * sq_src), int(round(65536 * 65536 / wfac)),
                       int(round(65536 * round(sq_src, 6)))} | {int(round(65536 * x)) for x in (1, 1.2, 4/3, 1.5, 1.8, 2.0, 2.25)})
    found = None
    for width, pillar, diag in itertools.product((True, False), (False, True), (False, True)):
        for ta in (ta_cands if pillar else [0]):
            code, a, b, c = D.assemble(factor, diag, wfac, width, pillar, ta)
            code += b'\0' * (-len(code) % 4)
            if len(code) <= old_len and code == old[:len(code)] and all(m.get(D.BASE + i) is None or i < len(code)
                                                                          for i in range(0, old_len, 4)):
                if len(code) == old_len:
                    found = (width, pillar, diag, ta); break
        if found: break
    if not found: raise SystemExit('could not reproduce the existing dsqz block byte-for-byte')
    width, pillar, diag, ta = found
    o = D.assemble(factor, diag, wfac, width, pillar, ta)
    oa, ob, oc = o[1:]
    code, a, b, c = D.assemble(factor, diag, wfac, width, pillar, ta, cine_only=True, stby_skip=stby)
    code += b'\0' * (-len(code) % 4)
    lim = 0xC072F740 if diag else 0xC072F800
    assert D.BASE + len(code) <= lim, hex(len(code))
    for x in range(D.BASE + old_len, D.BASE + len(code), 4):
        assert x not in m, f'0x{x:08X} already used by another patch'
    # hook sites must currently point at the OLD entry points
    assert m[D.SITE_A[0]] == D.bl(D.SITE_A[0], D.BASE + oa) and m[D.SITE_B[0]] == D.bl(D.SITE_B[0], D.BASE + ob)
    for s in D.SITES_C: assert m[s] == D.bl(s, D.BASE + oc)
    new = {D.BASE + i: struct.unpack_from('<I', code, i)[0] for i in range(0, len(code), 4)}
    new[D.SITE_A[0]] = D.bl(D.SITE_A[0], D.BASE + a)
    new[D.SITE_B[0]] = D.bl(D.SITE_B[0], D.BASE + b)
    for s in D.SITES_C: new[s] = D.bl(s, D.BASE + c)
    out, done = [], set()
    for l in lines:
        if l.startswith('mem set'):
            ad = int(l.split()[2], 16)
            if D.BASE <= ad < D.BASE + old_len:
                if ad == D.BASE:                       # whole new block goes where the old one started
                    out += [f'mem set 0x{x:08X} 0x{new[x]:08X}' for x in sorted(k for k in new if D.BASE <= k < D.BASE + len(code))]
                continue
            if ad in new and not (D.BASE <= ad < D.BASE + len(code)):
                out.append(f'mem set 0x{ad:08X} 0x{new[ad]:08X}'); continue
        out.append(l)
    dst.write_text('\n'.join(out) + '\n')
    print(f'{src.name}: factor 0x{factor:X} wfac 0x{wfac:X} width={width} pillar={pillar} diag={diag} ta=0x{ta:X}; '
          f'block {old_len} -> {len(code)} B, A+0x{oa:X}->0x{a:X} B+0x{ob:X}->0x{b:X} C+0x{oc:X}->0x{c:X}')

if __name__ == '__main__':
    main()
