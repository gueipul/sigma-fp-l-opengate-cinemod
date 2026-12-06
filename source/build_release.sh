#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Gueipul
# Build the seven v4.0 cards (AutoRun.txt + FPX.BIN) into source/out/<card>/.
# Needs python3, clang (ARM target) and source/fpl_302_unpacked_c0000000.bin (see README.md).
set -e
cd "$(dirname "$0")"
[ -f fpl_302_unpacked_c0000000.bin ] || { echo "missing fpl_302_unpacked_c0000000.bin (see README.md)"; exit 1; }
cd lossless_fpl
python3 build_release_cards.py ../out
