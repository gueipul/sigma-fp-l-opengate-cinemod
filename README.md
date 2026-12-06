<div align="center">

  <img src="logo.png" alt="TIPSYTIGER FPL CineMod" width="240" />

  <h1>TIPSYTIGER FPL CineMod</h1>

  <p><b><i>Cinema Firmware Modification for SIGMA fp L</i></b><br />by <b>Gueipul</b></p>

  <p>
    <img src="https://img.shields.io/badge/version-v4.0-e62222?style=flat-square" alt="version v4.0" />
    <img src="https://img.shields.io/badge/SIGMA%20fp%20L-firmware%203.02-ffd700?style=flat-square" alt="SIGMA fp L firmware 3.02" />
    <img src="https://img.shields.io/badge/file-FPX.BIN-18b838?style=flat-square" alt="file FPX.BIN" />
    <img src="https://img.shields.io/badge/license-MIT%20%2B%20GPL--3.0-lightgrey?style=flat-square" alt="license MIT + GPL-3.0" />
    <img src="https://img.shields.io/badge/NEW-Wong%20Kar--wai%20Style%20Step--Print-8a2be2?style=flat-square" alt="NEW: Wong Kar-wai Style Step-Print" />
  </p>

  <p>
    <b>Wong Kar-wai Style Step-Print</b> &nbsp;·&nbsp; <b>Open Gate 3:2</b> &nbsp;·&nbsp; <b>1:1</b> &nbsp;·&nbsp; <b>4:3</b> &nbsp;·&nbsp; <b>6:5</b> &nbsp;·&nbsp; <b>16:9 3K</b> &nbsp;·&nbsp; <b>21:9 3K</b> &nbsp;·&nbsp; <b>48 / 50p</b> &nbsp;·&nbsp; <b>12 / 10-bit lossless</b><br />
    Correct-aspect live view, in-camera playback &amp; HDMI &nbsp;·&nbsp; Ready in ~15 s
  </p>

  <h3>🎞️ NEW: <a href="#wkw-step-print">Wong Kar-wai Style Step-Print</a></h3>
  <p>Shoot <b>8 fps</b> and <b>6 fps</b> straight from the sensor, full-frame Open Gate, lossless —<br />
  smeared, stuttering step-printed motion <b>in camera</b>, no plugin needed.</p>
  <p><sub>A tribute to Wong Kar-wai and his cinematographers <b>Christopher Doyle</b> (<i>Chungking Express</i>, <i>Fallen Angels</i>) and <b>Andrew Lau</b> (<i>Chungking Express</i>),<br />
  and to the step-printed look of their films. Not affiliated with or endorsed by Wong Kar-wai, the cinematographers or the films' rights holders.</sub></p>

  <table>
    <tr>
      <td align="center">🌐 <b>Website</b><br /><a href="https://gueipul.com">gueipul.com</a></td>
      <td align="center">📥 <b>Download</b><br /><a href="https://github.com/gueipul/sigma-fp-l-opengate-cinemod/tree/main/cards">cards/</a></td>
      <td align="center">🗂️ <b>Files</b><br /><code>AutoRun.txt</code> + <code>FPX.BIN</code></td>
      <td align="center">☕ <b>Support</b><br /><a href="https://ko-fi.com/gueipul">ko-fi.com/gueipul</a></td>
    </tr>
  </table>

  <p>
    🐯 Developed for the SIGMA fp L by <b>Gueipul</b>.<br />
    🙏 With thanks to <b>bei</b> (<a href="https://github.com/ijigen/fpSup">fpSup</a>, SIGMA fp research and fpLossless)
    and the Desqueeze method of <b>Jose Hurtado</b> (<a href="https://elcacharrista.com">El Cacharrista</a>) — see <a href="#-credits-tools--references">Credits</a>.
  </p>

  <sub>Independent firmware research and runtime memory modification for <b>SIGMA fp L Firmware Ver. 3.02</b> only.<br />
  Memory addresses differ on other firmware versions and on the standard SIGMA fp.</sub>

</div>

---

## 🐯 About This Project

This project brings open gate and a few cinema extras to the **SIGMA fp L**. bei's fpSup was made for the SIGMA fp (firmware 5.02), and the fp L runs different firmware, so the addresses, sensor modes and display paths were looked up again on fp L 3.02 and tried out step by step on the camera. What's in it:

* 🎞️ A **Wong Kar-wai Style Step-Print** card: 8 and 6 fps straight from the sensor, with the shutter angle following along.
* 🔍 Mapping the fp L 3.02 firmware (memory, sensor mode 204, recording and playback profiles, display layers) through RAM dumps and a lot of test shooting.
* ⚡ A small loader started from `AutoRun.txt` that reads one `FPX.BIN`, so the card is ready in about 15 seconds.
* 🎞️ The recording formats: Open Gate 3.2K 3:2, 1:1 2K, 4:3 2.8K, 6:5 2.5K, 16:9 3K and 21:9 3K, plus 48/50p.
* 🖥️ A correct-aspect view for live view, playback and HDMI, following Jose Hurtado's Desqueeze method.
* 🎚️ Shutter-angle fix, menu labels and a rasta colour theme.
* 📦 bei's fpLossless brought over to the fp L and connected to every format, with `10 bit LL` added.

Big thanks to **bei** and **Jose**: without their work on the SIGMA fp, none of this would exist.

---

## 🆕 What's New in v4.0

* ✅ **Wong Kar-wai Style Step-Print** (card 07, by Gueipul): Open Gate 3.2K at **8 fps** and **6 fps** straight from the sensor, with long shutter for smeared, stuttering motion. The Frame Rate menu shows **WKW8** and **WKW6** (see *Wong Kar-wai Style Step-Print*).
* ✅ **Lossless CinemaDNG:** **12 bit LL** and **10 bit LL** in the Bit Depth menu. Bit-exact lossless (LJ92) compression, roughly **35–50 % smaller** than uncompressed (depends on the scene): 12-bit 24/25p fits on an SD card (tested with 6:5), and 48/50p takes run much longer on an SSD (see *Data Rates*).
* ✅ **Format display in CINE only:** the correct-aspect display hook is active in CINE mode only. With card 01 (Open Gate 3:2) the STILL mode live view is stock again; for cards 02–06 see the note under *Which Card?*.
* ✅ **Two new wide formats: 16:9 3K** (`3152 × 1772`) and **21:9 3K** (`3152 × 1350`), full sensor width, 24 – 50p, with letterbox bars on the LCD and HDMI (standby, REC and playback).
* ✅ Lossless clips play back in camera and open in DaVinci Resolve like normal CinemaDNG.
* Lossless is a modified port of **fpLossless** by **bei** (fpSup), released with bei's permission. Because of that, the cards (`FPX.BIN`) are **GPL-3.0** and the full source is in [`source/`](source/). Gueipul's own code stays free to use under **MIT**.

The uncompressed (non-lossless) v3.0 cards stay available: download **`TIPSYTIGER_FPL_CineMod_v3.0.zip`** from the [v3.0 release](https://github.com/gueipul/sigma-fp-l-opengate-cinemod/releases/tag/v3.0), or browse them in the [last v3 commit](https://github.com/gueipul/sigma-fp-l-opengate-cinemod/tree/2a87c0a/cards) (with the shutter-angle fix).

### What came in v3.0

* ✅ **Four recording formats:** full-frame **Open Gate 3.2K (3:2)**, **1:1 2K**, **4:3 2.8K** and **6:5 2.5K**, each with its own card.
* ✅ **48p and 50p** on the 1:1, 4:3 and 6:5 formats (see *Data Rates*).
* ✅ **Correct aspect everywhere:** live view, in-camera playback and HDMI during recording now show the real aspect (3:2 / 1:1 / 4:3 / 6:5) instead of being stretched to 16:9. Both "work in progress" items from v2.1 are done.
* ✅ **Ready in about 15 seconds** after power-on (v2.1: about 45 seconds). Each card is now `AutoRun.txt` + `FPX.BIN`.
* ✅ **Resolution menu labels** per card: `OG3.2K`, `1:1 2K`, `4:3 2.8K`, `6:5 2.5K`.
* 🎨 **Rasta menu theme** (Record Settings colours).

Older versions (v1, v2.0, v2.1) remain in the repository history ([v2.1 commit](https://github.com/gueipul/sigma-fp-l-opengate-cinemod/tree/ed60b1f)).

---

## 🗂️ Which Card?

Each folder in [`cards/`](cards/) is one complete card. Copy **both files** from **one** folder to the root of the SD card.

| Folder | Format (active / DNG raster) | Frame rates | Tested on camera (v4.0) | STILL mode (photos) |
| :--- | :--- | :--- | :--- | :--- |
| `01_OG3.2K_3x2` | Open Gate 3:2 · `3152 × 2110` / `3168 × 2120` | 24 / 25 / 29.97 | ✅ 12 bit LL 24p | ✅ normal live view |
| `02_1x1_2K_48_50p` | 1:1 · `2096 × 2096` / `2112 × 2106` | 24 / 25 / 29.97 / 48 / 50 | ✅ 12 bit LL 24p + 50p (97 s take) | ⚠️ live view squeezed & cropped |
| `03_4x3_2.8K_48_50p` | 4:3 · `2800 × 2100` / `2816 × 2110` | 24 / 25 / 29.97 / 48 / 50 | ✅ 12 bit LL 24p | ⚠️ live view squeezed & cropped |
| `04_6x5_2.5K_48_50p` | 6:5 · `2528 × 2106` / `2544 × 2116` | 24 / 25 / 29.97 / 48 / 50 | ✅ 12 bit LL 25p | ⚠️ live view squeezed & cropped |
| `05_16x9_3K_48_50p` | 16:9 · `3152 × 1772` / `3168 × 1782` | 24 / 25 / 29.97 / 48 / 50 | ✅ 24p + 50p (20 s take) | ⚠️ live view squeezed & cropped |
| `06_21x9_3K_48_50p` | 21:9 · `3152 × 1350` / `3168 × 1360` | 24 / 25 / 29.97 / 48 / 50 | ✅ 24/25p + 50p (12.5 s take) | ⚠️ live view squeezed & cropped |
| `07_OG3.2K_WKW_step_print` | Open Gate 3:2 · `3152 × 2110` / `3168 × 2120` | 24 / **WKW8** (8 fps) / **WKW6** (6 fps) | ✅ 12 bit LL, 8 and 6 fps, shutter angle 360° → 11° | ✅ normal live view |

> **📷 Photos with cards 02–06:** in STILL mode these cards still read the narrower video area of the sensor, so the **live view is squeezed and its left and right edges are cut off** (JPG and DNG alike). **The photo itself is full and correct** (full sensor, chosen aspect), as playback shows. For stills, use card **01 (Open Gate 3:2)**, or **power off, remove the SD card and restart** for stock behaviour. Removing the card while the camera is on changes nothing: the mod stays in RAM until power-off.

---

<a name="wkw-step-print"></a>

## 🎞️ Wong Kar-wai Style Step-Print

Card **07** records full-frame Open Gate 3.2K at **8 fps** or **6 fps** straight from the sensor, with a long shutter: the smeared, stuttering motion of step-printed films like *Chungking Express* and *Fallen Angels*, right in the camera. Lossless, 12 or 10 bit. Made by **Gueipul**.

<sub>A tribute to Wong Kar-wai and his cinematographers <b>Christopher Doyle</b> (<i>Chungking Express</i>, <i>Fallen Angels</i>) and <b>Andrew Lau</b> (<i>Chungking Express</i>), and to the step-printed look of their films. Not affiliated with or endorsed by Wong Kar-wai, the cinematographers or the films' rights holders.</sub>

* **Resolution:** `OG3.2K WongKarWai`.
* **Frame Rate:** `24p` is normal 24 fps, **`WKW8`** records **8 fps**, **`WKW6`** records **6 fps**.
* **Shutter:** use **shutter angle** mode. The angle follows the real frame rate: 360° = 1/8 s at WKW8 and 1/6 s at WKW6, 180° = 1/16 and 1/12, 90° ≈ 1/32 and 1/24. Shutter speed mode does not go slower than about 1/30. Long shutters need ND in daylight.
* **In DaVinci Resolve:** the DNG files still say 25 / 29.97 fps. Select the clips, **Clip Attributes → Video Frame Rate**: clips that read **25** → **8**, clips that read **29.97** → **6**. Use retime **Nearest**.
  * **24p timeline (recommended):** every frame is held exactly 3× at 8 fps and 4× at 6 fps — an even step rhythm.
  * **25p timeline (PAL):** works too; the hold alternates (mostly 3×, sometimes 4× at 8 fps), a slightly looser, more hand-printed rhythm.

---

## 🧭 Development Guide & Disclaimer

> **⚠️ Warning**
> This repository contains experimental firmware research and unofficial runtime memory modifications. Some findings, memory offsets, or configurations may be incomplete, untested, or unstable. Using them may cause failed recordings, data loss, broken settings, or an unresponsive camera.
>
> * **SIGMA fp L Firmware Ver. 3.02 ONLY.** Do not run this on other firmware versions or on the standard SIGMA fp (non-L), as memory addresses differ and will cause the system to hang.
> * This repository **does not** distribute proprietary firmware binaries, source code, or copyrighted assets belonging to SIGMA Corporation.
> * All modifications live in RAM and revert to stock behavior once the camera is powered off or the battery is removed. Nothing is flashed.
> * **This project is not affiliated with, endorsed, or supported by SIGMA Corporation. Use at your own risk.**

---

## 📊 Current Build Status

| Parameter | Status / Test Result | Notes |
| :--- | :--- | :--- |
| **Open Gate 3:2** | ✅ `3152 × 2110` | Full sensor width and height, 24 / 25 / 29.97 |
| **1:1 / 4:3 / 6:5** | ✅ | Full sensor height (3×3 readout), 24 – 50p |
| **16:9 3K / 21:9 3K** | ✅ | Full sensor width, height cut (centred), 24 – 50p |
| **Recording Format** | ✅ CinemaDNG **12 bit LL & 10 bit LL** (lossless) | `8 bit` = stock uncompressed |
| **Frame order** | ✅ Sequential, no drops | Within the data-rate limits below |
| **LCD Live View (Standby / REC)** | ✅ Correct aspect | |
| **HDMI Output (Standby / REC)** | ✅ Correct aspect | v2.1: 16:9 during REC |
| **In-Camera Playback** | ✅ Correct aspect, no glitch | v2.1: shown in a 16:9 box |
| **Startup time** | ✅ ~15 s | v2.1: ~45 s |
| **RAW DNG in DaVinci Resolve** | ✅ Verified & clean | |
| **UHD (stock slot)** | ✅ Records stock `3840 × 2160` | |

---

## 📈 Data Rates (lossless CinemaDNG)

Lossless rates depend on the scene (detail, noise, ISO). Measured on the fp L:

| Format | 12 bit LL 24/25p | 12 bit LL 48/50p | 10 bit LL 48/50p |
| :--- | :--- | :--- | :--- |
| Open Gate 3:2 | ✅ SD or SSD | — | — |
| 1:1 2K | ✅ | ✅ ~170 MB/s (97 s take tested, ~63 % of frames compressed) | ✅ |
| 6:5 2.5K | ✅ SD tested (25p) | ⚠️ ~225–250 MB/s, borderline | ✅ |
| 4:3 2.8K | ✅ | ❌ stops by itself after ~10–22 s | ✅ ~234–248 MB/s, 40–72 s takes tested |
| 16:9 3K | ✅ | — | ✅ 50p 20 s take tested (~44 % of frames compressed) |
| 21:9 3K | ✅ | — | ✅ 50p 12.5 s take tested (~65 % of frames compressed) |

* **24 / 25 / 29.97p:** SD card or SSD.
* **48 / 50p:** SSD only. The recorder sustains about **265 MB/s**; above that the camera stops the take on its own.
* **For long 48/50p takes use 10 bit LL** (or 1:1 2K at 12 bit LL).
* At 48/50p the compression engine cannot keep up with every frame: frames it cannot take in time are written **uncompressed** in between (still lossless quality, no dropped frames; the data rates above include this).

---

## 🎥 Required Camera Settings (How to Use)

1. **Verify Firmware Version:** **System → Firmware Update** must show **Ver. 3.02**.
2. **Mode Switch:** **CINE**.
3. **Resolution:** pick the card's own format (the second entry: **OG3.2K**, **1:1 2K**, **4:3 2.8K**, **6:5 2.5K**, **16:9 3K** or **21:9 3K**). It is the camera's FHD slot, renamed. **UHD** records stock UHD.
4. **Crop Zoom:** **OFF (`x1.00`)**.
5. **Frame Rate:** **24p**, **25p** or **29.97p**; **48p / 50p** on cards 02–06. Card 07: **24p**, **WKW8** or **WKW6** (see *Wong Kar-wai Style Step-Print*).
   * ⚠️ Do **not** use `23.98p`, `59.94p` or higher (wrong sensor timing / beyond the sensor's ~57 fps limit in these modes).
6. **Bit Depth:** **`12 bit LL`** (best quality, 24–30p) or **`10 bit LL`** (48/50p). `8 bit` is stock uncompressed. Uncompressed 10/12-bit is not in the menu while the card is installed (use the v3.0 cards from the [v3.0 release](https://github.com/gueipul/sigma-fp-l-opengate-cinemod/releases/tag/v3.0) for that).
7. **External monitor (HDMI):** no special settings needed — the camera already sends the picture in the correct aspect. Keep the monitor's own aspect / desqueeze **off (normal)**.

---

## 🛠️ Installation Guide

1. Open [`cards/`](cards/) and choose **one** folder (see *Which Card?*).
2. Copy **`AutoRun.txt`** and **`FPX.BIN`** from that folder to the **root** of your SD card. The names must stay exactly as they are.
3. On macOS, **eject** the card before removing it.
4. Insert the SD card into your **SIGMA fp L (Ver. 3.02)**, power it on, and wait about **15 seconds** before opening the menu or connecting the SSD.
5. To return to stock: remove `AutoRun.txt` and `FPX.BIN` (or use another card) and restart the camera.

---

## 🔬 Technical Summary (Firmware 3.02, v4.0)

1. **Loader:** `AutoRun.txt` writes a small loader into a free RAM area and starts it through the firmware's `echo` shell command slot. The loader reads `FPX.BIN` from the SD card, applies its patch table (code areas first, then the rest, with cache maintenance after each phase) and returns. This replaces the ~700 `mem set` lines of v2.1, which is why the card is ready in ~15 s.
2. **Recording formats:** sensor mode 204 (3×3 binning, full sensor area) with per-format sensor windows, resizer ratios and RAW rasters (width a multiple of 16 for playback). The 48/50p timings are selected by a small wrapper from the active profile's frame rate.
3. **Correct-aspect display:** a hook where the firmware lays out the picture layer rescales the display area from its **width** and the format's aspect. Areas that are too tall are narrowed instead (pillarbox), and the original rectangle is handed back to the one call that needs it, so recording is untouched. This fixes 16:9 playback and 16:9 HDMI during recording for every format.
4. **Menu labels:** the Resolution list (`B2_5_3.cvm`, an 89-byte CSV in the firmware's NBR resource container) is rewritten in place; dropping its unused `IMAGE` column leaves room for labels up to 22 characters.
5. **Menu colours:** keyframe colours in the Record Settings UI resources are replaced (rasta theme).
6. **Lossless:** `FPX.BIN` also carries **Gueipul's port of bei's fpLossless** to the fp L. bei wrote fpLossless for the SIGMA fp 5.02; Gueipul mapped it to fp L 3.02 (addresses found by instruction signatures and verified on the camera), integrated it with the TIPSYTIGER loader and the fp L format patches (Open Gate, 1:1, 4:3, 6:5, 16:9, 21:9, 48/50p), added `10 bit LL` next to `12 bit LL` in the Bit Depth menu, and tested it on the camera. During recording it takes each 10/12-bit frame, compresses it with the camera's own lossless JPEG (LJ92) engine and writes a standard compressed CinemaDNG. The Bit Depth labels `10 bit LL` / `12 bit LL` select it; `8 bit` stays uncompressed.
7. **Shutter angle / CINE gate:** the fp L's nominal frame rate for the open-gate sensor mode is corrected per frame rate, and the display hook checks a CINE-mode flag so it only acts in CINE mode. (The sensor-area patches are not gated yet, hence the STILL live view note for cards 02–06.)
8. **Step-print (card 07):** the Open Gate sensor timing for the 25p and 29.97p slots is replaced by 8 fps and 6 fps timings, and the mode's nominal frame rate is set to match, so the shutter angle converts to the right exposure time. The Frame Rate menu rows are renamed `WKW8` / `WKW6` in the six frame-rate menu lists.

Method: values were read from the running camera (RAM dumps written with the firmware's own `mem save` command) and fp 5.02 findings were mapped to fp L 3.02 by masked instruction signatures, then verified on the camera.

---

## 🧩 Source Code & Building

The complete source of v4.0 is in [`source/`](source/): the SD loader, the format patches (sensor windows, 48/50p, correct-aspect display, menu labels), the shutter-angle fix, and the fp L port of bei's fpLossless. **Use it freely:** Gueipul's own code is **MIT**, so you can use, change and share it, also commercially, as long as you keep Gueipul's name in the copyright notice. Only the lossless part from bei is **GPL-3.0**: if you share the cards or a modified `FPX.BIN`, share the source too.

To build the seven cards yourself you need Python 3.10+, clang with the ARM target and your own copy of the SIGMA fp L firmware 3.02 code image (not included). `source/build_release.sh` then rebuilds `cards/` byte for byte. See [`source/README.md`](source/README.md).

---

## 🙏 Credits, Tools, & References

Created by **Gueipul**: research, development and hardware testing.

* **bei ([ijigen](https://github.com/ijigen))**, creator of **[fpSup](https://github.com/ijigen/fpSup)** — the SIGMA fp Enhancement Project. The `AutoRun` method, the open gate canvas layout, the playback profile findings and the menu-resource approach used here all build on bei's research for the SIGMA fp. **The lossless recording in v4.0 is a modified port of bei's fpLossless (GPL-3.0), released with bei's permission.**
* **Jose Antonio Hurtado ([jahurtado](https://github.com/jahurtado) · El Cacharrista, [elcacharrista.com](https://elcacharrista.com))** — the correct-aspect display is an own implementation for the fp L, **based on the method of Jose's Desqueeze** for the SIGMA fp. Used with permission.
* **Reverse Engineering & Binary Analysis:** **Ghidra**, **Python** (`struct`, `capstone`), **clang** (ARM assembly).
* **AI Research & Documentation Assistance:** **Claude Code** and **Gemini** for memory structure mapping, offset verification, script generation, and documentation.

---

## ☕ Support Development

If this is useful to you, or you want to support ongoing work:

👉 **Support via Ko-fi:** <a href="https://ko-fi.com/gueipul">ko-fi.com/gueipul</a>

**In development for the SIGMA fp L:**
* 🎬 **In-camera anamorphic desqueeze (1.5x)** — desqueezed preview on LCD & HDMI (standby, recording, playback)
* 🌀 **Gyro data for Gyroflow** — `.gcsv` written beside every take for post stabilization

---

## 📄 License

* **Gueipul's own work — MIT** ([`LICENSE-MIT`](LICENSE-MIT)): the loader, format / display / 48-50p / shutter-angle / step-print patches, menu labels, build tools and documentation. Free to use, change and share, also commercially; just keep the copyright notice with Gueipul's name. A credit like *"Based on TIPSYTIGER FPL CineMod by Gueipul"* is appreciated.
* **The cards (`FPX.BIN`) and bei's fpLossless — GPL-3.0-or-later** ([`LICENSE`](LICENSE)): `FPX.BIN` contains a modified version of bei's fpLossless (fpSup, GPL-3.0), so the cards as a whole are GPL-3.0. If you share the cards or a modified `FPX.BIN`, share its source too; everything is in [`source/`](source/). Details in [`NOTICE`](NOTICE).
* fpSup's supplemental terms (GPL-3.0 §7) apply to that part: modified versions must use a name clearly different from "fpSup", and "fpSup" may not be used to promote them.
* v3.0 and older releases (no fpSup code) remain under the MIT License.
* **SIGMA:** this project is not affiliated with, endorsed by or supported by SIGMA Corporation. "SIGMA", "SIGMA fp" and "fp L" are SIGMA's trademarks, used only to name the camera. SIGMA's firmware is **not** included or licensed here; the GPL-3.0 covers only this project's (and fpSup's) own work. To build from source you need firmware 3.02 you obtained yourself (do not redistribute it). Details in [`NOTICE`](NOTICE).
* **No warranty:** use at your own risk. The authors accept no liability for damage to cameras, cards or recordings (MIT and GPL-3.0 warranty disclaimers). Using unofficial modifications may affect your warranty or support from SIGMA.
