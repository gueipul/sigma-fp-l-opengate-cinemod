#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
"""Gyro-only card for the SIGMA fp L 3.02: bei's fpGyroSup (gcsv edition, retargeted in this folder)
loaded by the fp L echo loader (lossless_fpl/loader_echo_fpl.S) from OPENGATE.BIN.

    python3 build_gyro_fpl.py OUTDIR [--edition gcsv|base]

OPENGATE.BIN = VBIN { stage2 (cache sync, blx blob) + gsup_launch blob }. gsup_launch asks the allocator for
the 1 MiB pool, copies the writer to pool+0x44000 and runs gsup_boot, which takes its veneers from the cave
allocator ([0xC072E060] = 0xC072EE00) and arms the hooks (accel/start/stop/mode, verified on fp L).
"""
import sys, pathlib, struct, hashlib, json
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'lossless_fpl'))
import build_base_card as BB
import build_lossless_fpl as L

STAGE2_GYRO = r'''
.syntax unified
.arm
.text
@ stage2: make the staged blob runnable, run gsup_launch (it copies the writer into its own pool), return.
s2:
    push {r4, lr}
    movw ip, #:lower16:0xC000E91C
    movt ip, #:upper16:0xC000E91C
    blx  ip
    movw ip, #:lower16:0xC000EABC
    movt ip, #:upper16:0xC000EABC
    blx  ip
    adr  r4, blob
    blx  r4
    pop  {r4, pc}
    .balign 8
blob:
'''

def main():
    out = pathlib.Path(sys.argv[1])
    ed = sys.argv[sys.argv.index('--edition') + 1] if '--edition' in sys.argv else 'gcsv'
    if '--hooks' in sys.argv:                       # fp L bisect: 1 accel, 2 start, 4 stop, 8 mode
        src, defs = BB.EDITIONS[ed]
        BB.EDITIONS[ed] = (src, tuple(defs) + (f'HOOK_MASK={int(sys.argv[sys.argv.index("--hooks") + 1], 0)}',))
    reloc = '--relocate' in sys.argv              # veneers at 0xC072F200, pool ptr at 0xC072F1F8 (the area card 165 proved)
    if reloc:
        import tempfile, shutil
        tmp = pathlib.Path(tempfile.mkdtemp())
        for f in HERE.glob('*.S'):
            t = f.read_text().replace('0xC072EDF8', '0xC072F1F8').replace('.equ CAVE_ARENA_END, 0xC072EFB4', '.equ CAVE_ARENA_END, 0xC072F3F0')
            (tmp / f.name).write_text(t)
        BB.HERE = tmp
    blob, wl = BB.launch(ed)
    if '--no-boot' in sys.argv:                     # copy the writer into the pool but never run gsup_boot
        wstart = len(blob) - wl
        assert struct.unpack_from('<I', blob, wstart + 0x18)[0] != 0
        blob = blob[:wstart + 0x18] + b'\0' * 4 + blob[wstart + 0x1C:]
    s2 = L.asm_text(STAGE2_GYRO, [])
    s2 += b'\0' * (-len(s2) % 8)
    sec = s2 + blob
    sec += b'\0' * (-len(sec) % 8)
    vbin = struct.pack('<4sIII', b'VBIN', 2, 0, len(sec)) + struct.pack('<2I', 0, len(sec)) + struct.pack('<2I', 0, 0) + sec
    assert len(vbin) <= L.READLEN
    vbin += b'\0' * (-len(vbin) % 0x1000)
    out.mkdir(parents=True, exist_ok=True)
    (out / L.BIN_NAME).write_bytes(vbin)
    ldr = L.loader_bytes()
    A = ['mem set 0xC072EDF8 0x00000000', f'mem set 0x{L.CAVE_BUMP_WORD:08X} 0x{L.CAVE_BLOCK:08X}']   # private pool ptr, cave bump
    if reloc:
        A = ['mem set 0xC072F1F8 0x00000000', f'mem set 0x{L.CAVE_BUMP_WORD:08X} 0xC072F200']
    A += [f'mem set 0x{L.LOADER_BASE + i:08X} 0x{struct.unpack_from("<I", ldr, i)[0]:08X}' for i in range(0, len(ldr), 4)]
    A += ['mem set 0xC0BD2544 0xC000E91C', 'echo', 'mem set 0xC0BD2544 0xC000EABC', 'echo',
          f'mem set 0xC0BD2544 0x{L.LOADER_BASE:08X}', 'echo', 'mem set 0xC0BD2544 0xC03D9BB8', 'echo']
    if '--diag' in sys.argv:      # loader marks + the pool pointer + cave bump, ~3 min after boot
        A += ['ctrl sleep 150000', r'mem save \GYLDR.BIN 0xC072EF80,,0x80', r'mem save \GYPOOL.BIN 0xC072EDF8,,0x8',
              r'mem save \GYCAVE.BIN 0xC072E060,,0x4', r'mem save \GYVEN.BIN 0xC072EE00,,0x80']
    (out / 'AutoRun.txt').write_text('\n'.join(A) + '\n')
    info = dict(edition=ed, blob=len(blob), writer=wl, vbin=len(vbin), lines=len(A),
                sha256=hashlib.sha256(vbin).hexdigest())
    (out / 'build.json').write_text(json.dumps(info, indent=1))
    print(info)

if __name__ == '__main__':
    main()
