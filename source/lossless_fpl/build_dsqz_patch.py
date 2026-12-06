#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
"""Desqueeze live view (fp L 3.02): emit mem-set lines for dsqz_fpl.S at BASE plus the 9 hook BLs.

    python3 build_dsqz_patch.py SQUEEZE IN_PATCH.txt OUT_PATCH.txt      (SQUEEZE e.g. 1.5)

OUT = IN + the desqueeze lines (cave code first in the list; build_lossless_fpl --og applies cave
0xC0720000-0xC0730000 before the hook sites anyway). Hook sites/originals verified on fpl_302_unpacked.
"""
import sys, struct, pathlib, subprocess, tempfile
HERE = pathlib.Path(__file__).resolve().parent
BASE = 0xC072F400
SITE_A = (0xC02EC324, 0xE12FFF33)                       # blx r3
SITE_B = (0xC0308054, 0xC0308648)                       # bl ORIG_B
SITES_C = [0xC0302580, 0xC03025A4, 0xC03025C4, 0xC0302608, 0xC0302660, 0xC0308DD8, 0xC0308E38]
ORIG_C = 0xC02F2B78

def bl(at, to):
    off = (to - at - 8) >> 2
    assert -(1 << 23) <= off < (1 << 23)
    return 0xEB000000 | (off & 0xFFFFFF)

CINE_WORD = 0xC31BEEF8   # CinemaMode value (1 = CINE), see dsqz_fpl.S CINE_ONLY
REC_UI, REC_MV = 0xC3033A58, 0xC3776170   # recorder states (2 / 6 = recording), see dsqz_fpl.S STBY_SKIP

def assemble(factor, diag=False, wfactor=0, width=False, pillar=False, tafactor=0, cine_only=False, stby_skip=False):
    import build_lossless_fpl as L
    defs = [f'FACTOR=0x{factor:X}', f'WFACTOR=0x{wfactor:X}'] + (['DSQZ_DIAG=1'] if diag else []) + (['WFACTOR_ON=1'] if width else []) + ([f'PILLAR=1', f'TAFACTOR=0x{tafactor:X}'] if pillar else []) + ([f'CINE_ONLY=1', f'CINE_WORD=0x{CINE_WORD:X}'] if cine_only else []) + ([f'STBY_SKIP=1', f'REC_UI=0x{REC_UI:X}', f'REC_MV=0x{REC_MV:X}'] if stby_skip else [])
    code = L.asm_text((HERE / 'dsqz_fpl.S').read_text(), defs)
    with tempfile.TemporaryDirectory() as t:
        s = pathlib.Path(t) / 's.S'; s.write_text((HERE / 'dsqz_fpl.S').read_text()); o = pathlib.Path(t) / 's.o'
        subprocess.run(['clang', '-x', 'assembler-with-cpp', '-target', 'armv7a-none-eabi', '-c', '-o', str(o), str(s),
                        ] + [f'-D{d}' for d in defs], check=True)
        nm = subprocess.run(['llvm-nm' if subprocess.run(['which', 'llvm-nm'], capture_output=True).returncode == 0 else 'nm', str(o)],
                            capture_output=True, text=True).stdout
    sym = {l.split()[-1]: int(l.split()[0], 16) for l in nm.splitlines() if len(l.split()) == 3}
    return code, sym['A_OFF'], sym['B_OFF'], sym['C_OFF']

def main():
    diag = '--diag' in sys.argv; sys.argv = [a for a in sys.argv if a != '--diag']
    width = '--width' in sys.argv; sys.argv = [a for a in sys.argv if a != '--width']
    pillar = '--pillar' in sys.argv; sys.argv = [a for a in sys.argv if a != '--pillar']
    cine = '--cine-only' in sys.argv; sys.argv = [a for a in sys.argv if a != '--cine-only']
    src = 1.5                                                    # source aspect of the format (OG3.2K 3:2)
    if '--src' in sys.argv:
        i = sys.argv.index('--src'); src = eval(sys.argv[i + 1], {}); del sys.argv[i:i + 2]
    sq = float(sys.argv[1]); factor = int(round(65536 / sq))
    wfactor = int(round(65536 / (src * sq)))
    code, a, b, c = assemble(factor, diag, wfactor, width, pillar, int(round(65536 * src * sq)), cine)
    code += b'\0' * (-len(code) % 4)
    assert BASE + len(code) <= (0xC072F740 if diag else 0xC072F800), hex(len(code))
    fw = (HERE.parent / 'fpl_302_unpacked_c0000000.bin').read_bytes()
    word = lambda x: struct.unpack_from('<I', fw, x - 0xC0000000)[0]
    assert word(SITE_A[0]) == SITE_A[1]
    assert word(SITE_B[0]) == bl(SITE_B[0], SITE_B[1])
    for s in SITES_C: assert word(s) == bl(s, ORIG_C), hex(s)
    L = [f'mem set 0x{BASE + i:08X} 0x{struct.unpack_from("<I", code, i)[0]:08X}' for i in range(0, len(code), 4)]
    L.append(f'mem set 0x{SITE_A[0]:08X} 0x{bl(SITE_A[0], BASE + a):08X}')
    L.append(f'mem set 0x{SITE_B[0]:08X} 0x{bl(SITE_B[0], BASE + b):08X}')
    L += [f'mem set 0x{s:08X} 0x{bl(s, BASE + c):08X}' for s in SITES_C]
    src = pathlib.Path(sys.argv[2]).read_text().rstrip('\n').split('\n')
    pathlib.Path(sys.argv[3]).write_text('\n'.join(src + L) + '\n')
    print(f'wfactor 0x{wfactor:X} squeeze {sq} factor 0x{factor:X}, code {len(code)} B at 0x{BASE:X}, A+0x{a:X} B+0x{b:X} C+0x{c:X}, {len(L)} lines')

if __name__ == '__main__':
    sys.path.insert(0, str(HERE)); main()
