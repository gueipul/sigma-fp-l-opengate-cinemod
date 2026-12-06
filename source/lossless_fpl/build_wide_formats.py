#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
"""Wide formats on the OG path (sensor mode 204 3x3, preview == RAW, ratio 1025, window 3184x2124):
full width kept (raster 3168 / crop 3152), only the HEIGHT cut -> 16:9 3K and 21:9 3K.
    python3 build_wide_formats.py        -> og169_hfps_bitLL.txt, og219_hfps_bitLL.txt (+ _dsqz10p_label variants)
Base og78_hfps_bitLL.txt (OG + lossless bit-depth label + 48/50p timing). Height sites = the 22 places the 6:5 card
(og100) changes 2120/2110 (verified identical set). Display template = stock 16:9 (911/180) like 4:3/6:5.
Display hook = desqueeze 1.0x '--width --pillar --src W/H' (normal-lens view, letterbox to the real ratio)."""
import subprocess, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
RAW_H, CROP_H = 0x848, 0x83E                    # 2120 / 2110
TPL = {0xC072FE24: (0x438, 0x38F), 0xC072FE38: (0xD5, 0xB4)}   # LCD 1080->911, HDMI 213->180 (= og100)
# 2026-12-05 standby LV descriptor (+0x0C == 1928): raster/consumer H +0x10/+0xE0 = 1276, visible +0x28 = 1266 (card 64,
# full 3:2). Smaller H = the camera crops the CENTRE (stock 16:9 = 1081/1071). Scale 1266/2110 = 0.6 -> visible = crop_h x 0.6.
STUB_AT = 0xC072F7C0                            # free (dsqz block ends 0xC072F6A0, cave code starts 0xC072F800)
CINE_WORD = 0xC31BEEF8
def b_arm(at, to): return 0xEA000000 | (((to - at - 8) >> 2) & 0xFFFFFF)
def stub(vis):
    # replaces FE44..FE58 (movw r3,#1276 / str +10,+E0 / movw r3,#1266 / str +28 / b FF74); r1 = descriptor, r2/r3 free
    import build_lossless_fpl as L
    src = f'''.syntax unified
.arm
    movw r2, #:lower16:{CINE_WORD}
    movt r2, #:upper16:{CINE_WORD}
    ldr  r2, [r2]
    cmp  r2, #1
    movw r3, #1276
    movweq r3, #{vis + 10}
    str  r3, [r1, #0x10]
    str  r3, [r1, #0xe0]
    movw r3, #1266
    movweq r3, #{vis}
    str  r3, [r1, #0x28]
    b    .+(0xC072FF74 - ({STUB_AT} + 44))
'''
    code = L.asm_text(src, [])
    assert len(code) == 48 and STUB_AT + 48 <= 0xC072F800
    return [f'mem set 0x{STUB_AT + i:08x} 0x{int.from_bytes(code[i:i+4], "little"):08x}' for i in range(0, 48, 4)]
FORMATS = {'og169': (1772, '16:9 3K'), 'og219': (1350, '21:9 3K')}

def mv(w): return ((w >> 4) & 0xF000) | (w & 0xFFF)
def mvset(w, v): return (w & 0xFFF0F000) | ((v >> 12) << 16) | (v & 0xFFF)
def ismv(w): return (w & 0x0FF00000) == 0x03000000

def make(crop_h):
    m = {RAW_H: crop_h + 10, CROP_H: crop_h}
    out, n = [], 0
    for l in (HERE / 'og78_hfps_bitLL.txt').read_text().rstrip('\n').split('\n'):
        if l.startswith('mem set'):
            a, v = int(l.split()[2], 16), int(l.split()[3], 16)
            if 0xC0C00000 <= a < 0xC0CB0000 and v in m: v = m[v]; n += 1
            elif 0xC072F800 <= a < 0xC0730000 and ismv(v) and mv(v) in m: v = mvset(v, m[mv(v)]); n += 1
            elif a == 0xC072FE44:                   # -> CINE-gated stub (STILL keeps the full 3:2 standby: test 188 = oval)
                assert mv(v) == 0x4FC; v = b_arm(a, STUB_AT)
            elif a in TPL:
                assert mv(v) == TPL[a][0], hex(a); v = mvset(v, TPL[a][1])
            l = f'mem set 0x{a:08x} 0x{v:08x}'
        out.append(l)
    assert n == 22, n
    out += stub((crop_h * 3 // 5 + 1) & ~1)
    return '\n'.join(out) + '\n'

for name, (crop_h, label) in FORMATS.items():
    assert crop_h % 2 == 0 and (crop_h + 10) * 1025 // 1024 <= 2124
    base = HERE / f'{name}_hfps_bitLL.txt'; base.write_text(make(crop_h))
    d = HERE / f'{name}_hfps_bitLL_dsqz10p.txt'; lab = HERE / f'{name}_hfps_bitLL_dsqz10p_label.txt'
    src = f'3152/{crop_h}'
    r = subprocess.run([sys.executable, 'build_dsqz_patch.py', '1.0', base, d, '--width', '--src', src],   # no --pillar: a wide target never needs it (room for STBY_SKIP)
                       cwd=HERE, capture_output=True, text=True, check=True); print(name, r.stdout.strip().splitlines()[-1])
    subprocess.run([sys.executable, 'set_label.py', d, lab, label], cwd=HERE, check=True, capture_output=True)
    print(f'{name}: raster 3168x{crop_h + 10}, crop 3152x{crop_h} ({3152 / crop_h:.3f}:1), label "{label}" -> {lab.name}')
