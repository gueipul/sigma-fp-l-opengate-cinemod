# Source code — TIPSYTIGER FPL CineMod v5.0

This folder is the complete corresponding source for the thirteen cards in [`../cards/`](../cards/)
(`AutoRun.txt` + `FPX.BIN`). Gueipul's own files are **MIT** ([`../LICENSE-MIT`](../LICENSE-MIT)).
The cards are distributed under the **GNU General Public License v3.0** ([`../LICENSE`](../LICENSE)),
because `FPX.BIN` contains modified versions of **fpLossless** and **fpGyroSup** from bei's
**[fpSup](https://github.com/ijigen/fpSup)** (GPL-3.0), and follows bei's power-off restore design;
this folder is their complete source.

## Layout

| Path | What it is |
| :--- | :--- |
| `lossless_fpl/src/lossless/` | fpLossless (C + `native/card.S`) by **bei**, **modified** for the SIGMA fp L 3.02 (see *Modifications*) |
| `lossless_fpl/src/uishare/` | bei's shared UI helpers used by fpLossless (unmodified) |
| `lossless_fpl/loader_echo_fpl.S` | SD loader started from `AutoRun.txt`; reads `FPX.BIN` and applies it |
| `lossless_fpl/build_lossless_fpl.py` | builds `FPX.BIN` (fpLossless blob + stage 2 + patch tables) and `AutoRun.txt` |
| `lossless_fpl/build_release_cards.py` | builds the thirteen release cards from their final patch lists (`--gyro --poff`) |
| `lossless_fpl/og*_rows_off789*.txt` | the thirteen final per-card patch lists (format, display / desqueeze, menus, frame-rate slots) |
| `lossless_fpl/build_wkw_slot.py`, `build_wkw_4850.py`, `add_2398_slot.py`, `set_fps_rows.py` | patch-list stages for v5.0: WKW8 / WKW6 slots, 33 fps on the 23.98 slot, Frame Rate menu rows |
| `gyro_fpl/` | fpGyroSup (gcsv edition) by **bei**, **modified** for the SIGMA fp L 3.02: writes a Gyroflow `.gcsv` + `.json` next to every clip (see `gyro_fpl/README.md`) |
| `fpSup_ref/fpSup/fp_usb_shell/putfile.py` | unmodified fpSup helper imported by the gyro build |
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
| `01_3x2_OG3.2K` | `69eb27e96120fe6f` |
| `02_4x3_2.8K` | `9e1f57161952aea8` |
| `03_1x1_2K` | `1e17439f0fc1898d` |
| `04_6x5_2.5K` | `e569f40da1825a6a` |
| `05_16x9_3.2K` | `30589e265cb3d5b7` |
| `06_21x9_3.2K` | `e1e85bfeaeb804ee` |
| `07_2x1_3.2K` | `2db0f94e23d642f3` |
| `08_1.85x1_3.2K_DCP_flat` | `97ad5a88b2ea9bd7` |
| `09_2.39x1_3.2K_scope` | `a6ec9a3da7a4c0b7` |
| `10_ANAMORPHIC_1.5x_3x2_OG3.2K` | `eb033b46baff8a96` |
| `11_ANAMORPHIC_1.5x_4x3_2.8K` | `f4e9feaf111946e1` |
| `12_ANAMORPHIC_1.5x_1x1_2K` | `9a570c754d8ff969` |
| `13_ANAMORPHIC_1.5x_6x5_2.5K` | `e375ac696c8c89fe` |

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

## Modifications to fpGyroSup (GPL-3.0 §5a)

`gyro_fpl/` holds bei's fpGyroSup (gcsv edition, from fpSup's `gyro/` folder), modified by Gueipul, December 2026:

* All SIGMA fp 5.02 firmware addresses rewritten to SIGMA fp L 3.02 (`gyro_fpl/retarget_gyro.py` +
  `ADDR_MAP_gyro_fp502_to_fpL302.json`, mapped by masked instruction signatures; IMU ring, mode hook and
  writer tested on the camera: `.gcsv` + `.json` per clip, 2500 Hz).
* `build_base_card.py`: path to fpSup's `fp_usb_shell` helpers and one fp L address.
* Runs from the TIPSYTIGER loader together with fpLossless and the format patches (`build_lossless_fpl.py --gyro`).

## Power-off restore (`--poff`)

The fp L power switch is a warm restart: the patched firmware stays in memory but the heap (lossless block,
gyro pool) is rebuilt, so without a restore the next power-on with a card inserted froze. Following bei's
loader-v2 rule from fpSup (`HOOKS_AT_POWER_OFF.md`: every firmware word a card changes is back to stock at
power-off), stage 2 of the loader registers a callback with the camera's power-off manager and writes every
changed word (format patches + the 12 lossless and 4 gyro hook sites) back to stock at power-off.
Own implementation for the fp L (`build_lossless_fpl.py`, `STAGE2_MERGE`, `#if POFF`), after bei's design, used with permission.

The other files in `lossless_fpl/` and `gyro_fpl/retarget_gyro.py`, `gyro_fpl/build_gyro_fpl.py` are Gueipul's own work.

## License of this folder

Gueipul's own files carry `SPDX-License-Identifier: MIT`: use them freely, just keep the copyright notice
with Gueipul's name. bei's files in `lossless_fpl/src/`, `gyro_fpl/` and
`fpSup_ref/` keep bei's copyright and fpSup's supplemental terms (GPL-3.0 §7, see `fpSup_ref/NOTICE`):
a modified version must use a name clearly different from "fpSup", and "fpSup" may not be used to promote it.
The cards built from this folder (`FPX.BIN`, which links bei's GPL code) are GPL-3.0-or-later:
if you share them or a modified `FPX.BIN`, share this source too.
The SIGMA firmware image is not part of this source and must not be added to it or redistributed.
