# Source code — TIPSYTIGER FPL CineMod v4.0

This folder is the complete corresponding source for the seven cards in [`../cards/`](../cards/)
(`AutoRun.txt` + `FPX.BIN`). It is distributed under the **GNU General Public License v3.0**
([`../LICENSE`](../LICENSE)), because `FPX.BIN` contains a modified version of
**fpLossless** from bei's **[fpSup](https://github.com/ijigen/fpSup)** (GPL-3.0).

## Layout

| Path | What it is |
| :--- | :--- |
| `lossless_fpl/src/lossless/` | fpLossless (C + `native/card.S`) by **bei**, **modified** for the SIGMA fp L 3.02 (see *Modifications*) |
| `lossless_fpl/src/uishare/` | bei's shared UI helpers used by fpLossless (unmodified) |
| `lossless_fpl/loader_echo_fpl.S` | SD loader started from `AutoRun.txt`; reads `FPX.BIN` and applies it |
| `lossless_fpl/build_lossless_fpl.py` | builds `FPX.BIN` (fpLossless blob + stage 2 + patch tables) and `AutoRun.txt` |
| `lossless_fpl/build_release_cards.py` | builds the seven release cards (format patch list + rasta + shutter-angle fix + CINE gate + lossless) |
| `lossless_fpl/og*_bitLL_dsqz10p*.txt` | per-format patch lists (sensor windows, rasters, 48/50p, display hook, menu labels) |
| `lossless_fpl/build_wide_formats.py`, `og78_hfps_bitLL.txt` | generates the 16:9 / 21:9 lists (`og169_*`, `og219_*`) from the Open Gate list |
| `lossless_fpl/rasta_colors_only.txt`, `bitLL_csv.txt`, `bitLL10_csv.txt` | menu colours and the Bit Depth menu labels (`12 bit LL` / `10 bit LL`) |
| `lossless_fpl/dsqz_fpl.S`, `hfps_wrapper.S` | correct-aspect display hook and 48/50p wrapper |
| `lossless_fpl/add_anglefix.py`, `add_cinegate.py`, `build_dsqz_patch.py`, `set_label.py` | patch-list stages |
| `lossless_fpl/build_wkw_patch.py`, `set_fps_labels.py` | Wong Kar-wai style step-print (card 07): 25p → 8 fps, 29.97p → 6 fps with matching shutter angle, Frame Rate menu labels `WKW8` / `WKW6` |
| `lossless_fpl/retarget.py`, `ADDR_MAP_fp502_to_fpL302.json` | rewrote fp 5.02 addresses in `src/` to fp L 3.02 |
| `fpSup_ref/` | the three unmodified build helpers from fpSup (`build_card.py`, `armasm.py`, `elf_text.py`) at fpSup commit `eda5b21`, in fpSup's own folder layout, with fpSup's `LICENSE` and `NOTICE` |

## Build

Requirements: **Python 3.10+**, **clang** with the ARM target (Apple clang and LLVM clang both work).

You also need the **SIGMA fp L firmware 3.02 code image** loaded at `0xC0000000`, saved as
`source/fpl_302_unpacked_c0000000.bin` (49,549,550 bytes,
SHA-256 `81bd3b00f9229f1ace4038bccb4a8d6099fa3b650b2ad048cc737c19aa09521e`).
It is SIGMA's copyrighted firmware and is **not** included. The build reads it only to check hook sites
and to copy original instructions that the patches relocate.

```bash
cd source
./build_release.sh            # writes source/out/<card>/AutoRun.txt + FPX.BIN
```

The output is byte-identical to `../cards/` (checked before release):

| Card | `FPX.BIN` SHA-256 (first 16) |
| :--- | :--- |
| `01_OG3.2K_3x2` | `880463bd5b55f00b` |
| `02_1x1_2K_48_50p` | `ae23b206d1588dc1` |
| `03_4x3_2.8K_48_50p` | `2b5ca97fb8f5f83b` |
| `04_6x5_2.5K_48_50p` | `42697e2cda57d4cb` |
| `05_16x9_3K_48_50p` | `3c3b64c92b978bd1` |
| `06_21x9_3K_48_50p` | `d44346edd6c15305` |
| `07_OG3.2K_WKW_step_print` | `b8a59a44dba5eecb` |

## Modifications to fpLossless (GPL-3.0 §5a)

Modified by Gueipul, November – December 2026:

* All SIGMA fp 5.02 firmware addresses rewritten to SIGMA fp L 3.02 (`retarget.py` + the address map,
  mapped by masked instruction signatures and tested on the camera).
* fpLossless's own menu row is not used (`menu_page.c` stubbed). Lossless is switched on by a RAM word set from `AutoRun.txt`,
  and the camera's **Bit Depth** menu shows `8 bit` / `10 bit LL` / `12 bit LL`
  (`FPL_ONLY_12BIT` + `FPL_ALSO_10BIT` in `control.c`; 8-bit stays stock uncompressed).
* Diagnostics added for the port: init / block / state words (`card.S`, `FPL_MARK`) and first-failed-frame
  fields (`flush_site.h`, `flush_site.c`).
* Runs from the TIPSYTIGER loader (`FPX.BIN`) together with the fp L format patches, instead of the fpSup card loader.

The other files in `lossless_fpl/` are Gueipul's own work.
The gyro (Gyroflow) port is **not** part of this release.

## License of this folder

Everything here is **GPL-3.0-or-later** (see [`../LICENSE`](../LICENSE) and [`../NOTICE`](../NOTICE)).
Gueipul's own files carry an `SPDX-License-Identifier` header. bei's files in `lossless_fpl/src/` and
`fpSup_ref/` keep bei's copyright and fpSup's supplemental terms (GPL-3.0 §7, see `fpSup_ref/NOTICE`):
a modified version must use a name clearly different from "fpSup", and "fpSup" may not be used to promote it.
Gueipul's own work also carries supplemental terms (GPL-3.0 §7, see `../NOTICE`): keep the credit
"Based on TIPSYTIGER FPL CineMod by Gueipul" with a link to the repository, and give a modified version
a name clearly different from "TIPSYTIGER".
The SIGMA firmware image is not part of this source and must not be added to it or redistributed.
