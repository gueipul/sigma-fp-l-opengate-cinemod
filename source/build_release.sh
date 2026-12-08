#!/bin/sh
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Gueipul
# Build the thirteen v5.0 cards (AutoRun.txt + FPX.BIN) into source/out/<card>/.
# Needs python3, clang (ARM target) and source/fpl_302_unpacked_c0000000.bin (see README.md).
set -e
cd "$(dirname "$0")"
[ -f fpl_302_unpacked_c0000000.bin ] || { echo "missing fpl_302_unpacked_c0000000.bin (see README.md)"; exit 1; }
cd lossless_fpl
python3 build_release_cards.py ../out
