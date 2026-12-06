#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
"""Build the seven TIPSYTIGER FPL CineMod v4.0 cards (AutoRun.txt + FPX.BIN).

    python3 build_release_cards.py OUTDIR

For every card the format patch list goes through the same stages:
    format list + rasta_colors_only.txt + bitLL10_csv.txt
      -> add_anglefix.py   (shutter-angle fix for sensor mode 204)
         [07 WKW: instead set_label.py "OG3.2K WongKarWai" + build_wkw_patch.py --fps 8 6 --nomfix,
          i.e. 25p -> 8 fps and 29.97p -> 6 fps with matching shutter angle]
      -> add_cinegate.py   (display hook acts in CINE mode only)
      -> [21:9 only] drop the 7 frame-guide rescale sites (hook C) of the display hook:
         on 21:9 they drew thin white marks at the left of the picture
      -> [07 WKW only] set_fps_labels.py WKW8 WKW6  (Frame Rate menu rows 25p / 29.97p)
      -> build_lossless_fpl.py --switch-on --clean --only12 --ll10 --bin FPX.BIN --og LIST
Needs ../fpl_302_unpacked_c0000000.bin (SIGMA fp L 3.02 code image, not included; see ../README.md).
"""
import sys, subprocess, pathlib, tempfile, struct, shutil

HERE = pathlib.Path(__file__).resolve().parent
BIN = 'FPX.BIN'

# (release folder, format patch list, drop hook C, WKW step-print)
CARDS = [('01_OG3.2K_3x2',             'og78_plus_bitLL_dsqz10p.txt',         False, False),
         ('02_1x1_2K_48_50p',          'og87_hfps_bitLL_dsqz10p.txt',         False, False),
         ('03_4x3_2.8K_48_50p',        'og99_hfps_bitLL_dsqz10p.txt',         False, False),
         ('04_6x5_2.5K_48_50p',        'og100_hfps_bitLL_dsqz10p.txt',        False, False),
         ('05_16x9_3K_48_50p',         'og169_hfps_bitLL_dsqz10p_label.txt',  False, False),
         ('06_21x9_3K_48_50p',         'og219_hfps_bitLL_dsqz10p_label.txt',  True,  False),
         ('07_OG3.2K_WKW_step_print',  'og78_plus_bitLL_dsqz10p.txt',         False, True)]


def run(*a):
    subprocess.run([sys.executable, *map(str, a)], cwd=HERE, check=True, capture_output=True)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    from build_dsqz_patch import SITES_C
    out = pathlib.Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    extra = (HERE / 'rasta_colors_only.txt').read_text() + (HERE / 'bitLL10_csv.txt').read_text()
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for name, lst, no_hook_c, wkw in CARDS:
            src, af, cg = t / f'{name}.txt', t / f'{name}_af.txt', t / f'{name}_cg.txt'
            src.write_text((HERE / lst).read_text().rstrip('\n') + '\n' + extra)
            if wkw:
                lab = t / f'{name}_lab.txt'
                run('set_label.py', src, lab, 'OG3.2K WongKarWai')
                run('build_wkw_patch.py', lab, af, '--fps', '8', '6', '--nomfix')
            else:
                run('add_anglefix.py', src, af)
            run('add_cinegate.py', af, cg)
            if wkw:
                fl = t / f'{name}_fl.txt'
                run('set_fps_labels.py', cg, fl, 'WKW8', 'WKW6')
                cg = fl
            if no_hook_c:
                lines = cg.read_text().rstrip('\n').split('\n')
                keep = [l for l in lines if not (l.startswith('mem set') and int(l.split()[2], 16) in SITES_C)]
                assert len(lines) - len(keep) == len(SITES_C), name
                cg.write_text('\n'.join(keep) + '\n')
            dst = out / name
            if dst.exists():
                shutil.rmtree(dst)
            run('build_lossless_fpl.py', dst, '--switch-on', '--clean', '--only12', '--ll10', '--bin', BIN, '--og', cg)
            for f in ('layout.json', 'build.json'):
                (dst / f).unlink(missing_ok=True)
            d = (dst / BIN).read_bytes()
            fix = d.find(struct.pack('<II', 0xC072FF08, 0xEAFFFF60)) >= 0
            assert fix, f'{name}: shutter-angle / nominal-fps fix missing'
            print(f'{name:24s} {len(d)} B')


if __name__ == '__main__':
    main()
