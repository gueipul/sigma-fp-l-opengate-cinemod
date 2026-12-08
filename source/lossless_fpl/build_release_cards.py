#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
"""Build the thirteen TIPSYTIGER FPL CineMod v5.0 cards (AutoRun.txt + FPX.BIN).

    python3 build_release_cards.py OUTDIR [--only 01,05]

Every card = its final format patch list (below) built with
    build_lossless_fpl.py --switch-on --clean --only12 --ll10 --bin FPX.BIN --gyro --poff --og LIST
  --only12 --ll10  Bit Depth menu: 8 bit / 10 bit LL / 12 bit LL (bei's fpLossless, ported)
  --gyro           Gyroflow logging (.gcsv + .json next to the DNGs; bei's fpGyroSup, ported)
  --poff           power-off restore (bei's loader-v2 rule): at power-off every firmware word the card
                   changed is written back to stock, so the next power-on never freezes
How each list was made (format list -> rasta colours -> Bit Depth labels -> menu label -> WKW slots ->
33 fps slot -> Frame Rate rows -> CINE gate) is written at the top of the stage scripts:
set_label.py, build_wkw_slot.py, build_wkw_4850.py, add_2398_slot.py, set_fps_rows.py, add_cinegate.py,
build_dsqz_patch.py, build_wide_formats.py.
Needs ../fpl_302_unpacked_c0000000.bin (SIGMA fp L 3.02 code image, not included; see ../README.md).
"""
import sys, subprocess, pathlib, tempfile, shutil

HERE = pathlib.Path(__file__).resolve().parent
FLAGS = ['--switch-on', '--clean', '--only12', '--ll10', '--bin', 'FPX.BIN', '--gyro', '--poff']

CARDS = [
    ('01_3x2_OG3.2K',                 'og78_hfps_bitLL_dsqz10p_rasta_wkw4850_cine_label_2398x33_rows_off789.txt'),
    ('02_4x3_2.8K',                   'og99_hfps_bitLL_dsqz10p_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('03_1x1_2K',                     'og87_hfps_bitLL_dsqz10p_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('04_6x5_2.5K',                   'og100_hfps_bitLL_dsqz10p_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('05_16x9_3.2K',                  'og169_hfps_bitLL_dsqz10p_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('06_21x9_3.2K',                  'og219_hfps_bitLL_dsqz10p_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('07_2x1_3.2K',                   'og21_hfps_bitLL_dsqz10p_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('08_1.85x1_3.2K_DCP_flat',       'og185_hfps_bitLL_dsqz10p_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('09_2.39x1_3.2K_scope',          'og239_hfps_bitLL_dsqz10p_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('10_ANAMORPHIC_1.5x_3x2_OG3.2K', 'og78_hfps_bitLL_dsqz15w_rasta_wkw4850_cine_label_2398x33_rows_off789.txt'),
    ('11_ANAMORPHIC_1.5x_4x3_2.8K',   'og99_hfps_bitLL_dsqz15w_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('12_ANAMORPHIC_1.5x_1x1_2K',     'og87_hfps_bitLL_dsqz15wp_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
    ('13_ANAMORPHIC_1.5x_6x5_2.5K',   'og100_hfps_bitLL_dsqz15w_label_rasta_wkw30_50_2398x33_rows_off789_cine.txt'),
]

ONLY = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith('--'):
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1]).resolve()
    for name, lst in CARDS:
        if ONLY and name[:2] not in ONLY:
            continue
        with tempfile.TemporaryDirectory() as t:
            subprocess.run([sys.executable, 'build_lossless_fpl.py', t, *FLAGS, '--og', lst],
                           cwd=HERE, check=True, capture_output=True)
            d = out / name
            d.mkdir(parents=True, exist_ok=True)
            for f in ('AutoRun.txt', 'FPX.BIN'):
                shutil.copy(pathlib.Path(t) / f, d / f)
        print(name)


if __name__ == '__main__':
    main()
