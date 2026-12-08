<div align="center">

  <img src="logo.png" alt="TIPSYTIGER FPL CineMod" width="240" />

  <h1>TIPSYTIGER FPL CineMod</h1>

  <p><b><i>Cinema Firmware Modification for SIGMA fp L</i></b><br />by <b>Gueipul</b></p>

  <h3><i>Less limitation. More possibilities.</i></h3>

  <p>
    <img src="https://img.shields.io/badge/version-v5.0-e62222?style=flat-square" alt="version v5.0" />
    <img src="https://img.shields.io/badge/SIGMA%20fp%20L-firmware%203.02-ffd700?style=flat-square" alt="SIGMA fp L firmware 3.02" />
    <img src="https://img.shields.io/badge/file-FPX.BIN-18b838?style=flat-square" alt="file FPX.BIN" />
    <img src="https://img.shields.io/badge/license-MIT%20%2B%20GPL--3.0-lightgrey?style=flat-square" alt="license MIT + GPL-3.0" />
    <img src="https://img.shields.io/badge/NEW-Wong%20Kar--wai%20Style%20Step--Print-8a2be2?style=flat-square" alt="NEW: Wong Kar-wai Style Step-Print" />
    <img src="https://img.shields.io/badge/NEW-Gyroflow-1f8fff?style=flat-square" alt="NEW: Gyroflow" />
    <img src="https://img.shields.io/badge/NEW-Anamorphic%201.5x%20Desqueeze-ff7a00?style=flat-square" alt="NEW: Anamorphic 1.5x Desqueeze" />
  </p>

  <p>
    <b>Wong Kar-wai Style Step-Print</b> &nbsp;·&nbsp; <b>Open Gate</b> &nbsp;·&nbsp; <b>Multiple Aspect Ratios</b> &nbsp;·&nbsp; <b>12 / 10-bit Lossless</b> &nbsp;·&nbsp; <b>Gyro (Gyroflow)</b> &nbsp;·&nbsp; <b>Anamorphic 1.5x Desqueeze</b><br />
    Correct-aspect live view, in-camera playback &amp; HDMI &nbsp;·&nbsp; Ready in ~15 s
  </p>

  <h3>🎞️ NEW: <a href="#wkw-step-print">Wong Kar-wai Style Step-Print</a></h3>
  <p>Shoot <b>8 fps</b> and <b>6 fps</b> straight from the sensor, lossless, now on <b>every card</b> —<br />
  smeared, stuttering step-printed motion <b>in camera</b>, no plugin needed.</p>
  <p><sub>A tribute to Wong Kar-wai and his cinematographers <b>Christopher Doyle</b> (<i>Chungking Express</i>, <i>Fallen Angels</i>) and <b>Andrew Lau</b> (<i>Chungking Express</i>),<br />
  and to the step-printed look of their films. Not affiliated with or endorsed by Wong Kar-wai, the cinematographers or the films' rights holders.</sub></p>

  <h3>🌀 NEW: <a href="#wkw-step-print">Gyroflow</a></h3>
  <p>Every clip gets a <b>.gcsv</b> + <b>.json</b> gyro log next to its DNGs (IMU at 2500 Hz) —<br />
  stabilize in <b>Gyroflow</b> or the Gyroflow plugin in DaVinci Resolve, on every card.</p>

  <h3>🎬 NEW: <a href="#which-card">Anamorphic 1.5x Desqueeze</a></h3>
  <p>Open Gate 3:2, 4:3, 1:1 and 6:5 for <b>1.5x anamorphic lenses</b>,<br />
  with a <b>desqueezed preview</b> on the LCD and HDMI (standby, recording, playback).</p>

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
    🙏 With thanks to <b>bei</b> (<a href="https://github.com/ijigen/fpSup">fpSup</a>, SIGMA fp research, fpLossless, fpGyroSup and the power-off restore)
    and the Desqueeze method of <b>Jose Hurtado</b> (<a href="https://elcacharrista.com">El Cacharrista</a>) — see <a href="#-credits-tools--references">Credits</a>.
  </p>

  <sub>Independent firmware research and runtime memory modification for <b>SIGMA fp L Firmware Ver. 3.02</b> only.<br />
  Memory addresses differ on other firmware versions and on the standard SIGMA fp.</sub>

</div>

---

## 🐯 About This Project

This project brings open gate and a few cinema extras to the **SIGMA fp L**. bei's fpSup was made for the SIGMA fp (firmware 5.02), and the fp L runs different firmware, so the addresses, sensor modes and display paths were looked up again on fp L 3.02 and tried out step by step on the camera. What's in it:

* 🌀 **Gyro data for Gyroflow** on every card (bei's fpGyroSup, brought over to the fp L).
* 🎬 **Anamorphic 1.5x** cards with a desqueezed preview on the LCD and HDMI.
* 🎞️ **Wong Kar-wai Style Step-Print** on every card: 8 and 6 fps straight from the sensor, with the shutter angle following along.
* 🔍 Mapping the fp L 3.02 firmware (memory, sensor mode 204, recording and playback profiles, display layers) through RAM dumps and a lot of test shooting.
* ⚡ A small loader started from `AutoRun.txt` that reads one `FPX.BIN`, so the card is ready in about 15 seconds.
* 🎞️ The recording formats: Open Gate 3.2K 3:2, 1:1 2K, 4:3 2.8K, 6:5 2.5K, 16:9, 21:9, 2:1, 1.85:1 and 2.39:1, plus 33 and 48 fps.
* 🖥️ A correct-aspect view for live view, playback and HDMI, following Jose Hurtado's Desqueeze method.
* 🎚️ Shutter-angle fix, menu labels and a rasta colour theme.
* 📦 bei's fpLossless brought over to the fp L and connected to every format, with `10 bit LL` added.

Big thanks to **bei** and **Jose**: without their work on the SIGMA fp, none of this would exist.

---

## 🆕 What's New in v5.0

* ✅ **Gyro data for Gyroflow** on every card: each clip gets a `.gcsv` + `.json` next to its DNGs (IMU at 2500 Hz), ready for Gyroflow / the Gyroflow plugin in DaVinci Resolve. A port of **bei's fpGyroSup**, with bei's permission.
* ✅ **Anamorphic 1.5x** (cards 10–13): Open Gate 3:2, 4:3, 1:1 and 6:5 with a **desqueezed 1.5x preview** on the LCD and HDMI.
* ✅ **Cinema formats, full sensor width:** **2:1** (`3152 × 1576`), **1.85:1 DCP Flat** (`3152 × 1704`) and **2.39:1 Scope** (`3152 × 1318`).
* ✅ **Full Frame Rate menu on every card:** `33 fps`, `24`, `25`, **WKW8**, **WKW6** and `48 fps` slow motion (see *Frame Rate Menu*).
* ✅ **Fixed: freeze on the second power-on.** The fp L power switch is a warm restart; with v4.0 the buttons could freeze after switching the camera on again (battery pull needed). v5.0 writes every firmware change back to stock at power-off, following **bei's power-off restore design** (with permission). Tested with ~10 power cycles.

### What came in v4.0

* ✅ **Lossless CinemaDNG:** `12 bit LL` and `10 bit LL` (bei's fpLossless, ported), roughly 35–50 % smaller than uncompressed.
* ✅ **16:9 and 21:9** formats, **Wong Kar-wai Style Step-Print** (8 / 6 fps), correct-aspect display in CINE mode only.

The v4.0 cards stay in the [v4.0 release](https://github.com/gueipul/sigma-fp-l-opengate-cinemod/releases/tag/v4.0); the uncompressed v3.0 cards in the [v3.0 release](https://github.com/gueipul/sigma-fp-l-opengate-cinemod/releases/tag/v3.0).

### What came in v3.0

* ✅ **Four recording formats:** full-frame **Open Gate 3.2K (3:2)**, **1:1 2K**, **4:3 2.8K** and **6:5 2.5K**, each with its own card.
* ✅ **48p and 50p** on the 1:1, 4:3 and 6:5 formats (see *Data Rates*).
* ✅ **Correct aspect everywhere:** live view, in-camera playback and HDMI during recording now show the real aspect (3:2 / 1:1 / 4:3 / 6:5) instead of being stretched to 16:9. Both "work in progress" items from v2.1 are done.
* ✅ **Ready in about 15 seconds** after power-on (v2.1: about 45 seconds). Each card is now `AutoRun.txt` + `FPX.BIN`.
* ✅ **Resolution menu labels** per card: `OG3.2K`, `1:1 2K`, `4:3 2.8K`, `6:5 2.5K`.
* 🎨 **Rasta menu theme** (Record Settings colours).

Older versions (v1, v2.0, v2.1) remain in the repository history ([v2.1 commit](https://github.com/gueipul/sigma-fp-l-opengate-cinemod/tree/ed60b1f)).

---

<a name="which-card"></a>

## 🗂️ Which Card?

Each folder in [`cards/`](cards/) is one complete card. Copy **both files** from **one** folder to the root of the SD card.

| Folder | Format (active picture) | Lens |
| :--- | :--- | :--- |
| `01_3x2_OG3.2K` | Open Gate 3:2 · `3152 × 2110` | normal |
| `02_4x3_2.8K` | 4:3 · `2800 × 2100` | normal |
| `03_1x1_2K` | 1:1 · `2096 × 2096` | normal |
| `04_6x5_2.5K` | 6:5 · `2528 × 2106` | normal |
| `05_16x9_3.2K` | 16:9 · `3152 × 1772` | normal |
| `06_21x9_3.2K` | 21:9 · `3152 × 1350` | normal |
| `07_2x1_3.2K` | 2:1 · `3152 × 1576` | normal |
| `08_1.85x1_3.2K_DCP_flat` | 1.85:1 · `3152 × 1704` (DCP Flat) | normal |
| `09_2.39x1_3.2K_scope` | 2.39:1 · `3152 × 1318` (DCP Scope) | normal |
| `10_ANAMORPHIC_1.5x_3x2_OG3.2K` | Open Gate 3:2 → **4752 × 2112** desqueezed (2.25:1) | 1.5x anamorphic |
| `11_ANAMORPHIC_1.5x_4x3_2.8K` | 4:3 → **4224 × 2112** desqueezed (2:1) | 1.5x anamorphic |
| `12_ANAMORPHIC_1.5x_1x1_2K` | 1:1 → **3168 × 2112** desqueezed (3:2) | 1.5x anamorphic |
| `13_ANAMORPHIC_1.5x_6x5_2.5K` | 6:5 → **3801 × 2112** desqueezed (1.8:1) | 1.5x anamorphic |

All cards: 12 / 10 bit LL, gyro (Gyroflow), the full Frame Rate menu, power-off fix, rasta menu colours.

> **📷 Photos with cards 02–09 and 11–13:** in STILL mode these cards still read the narrower video area of the sensor, so the **live view is squeezed and its left and right edges are cut off** (JPG and DNG alike). **The photo itself is full and correct** (full sensor, chosen aspect), as playback shows. For stills, use card **01 (Open Gate 3:2)**, or **power off, remove the SD card and restart** for stock behaviour. Removing the card while the camera is on changes nothing: the mod stays in RAM until power-off.

---

<a name="wkw-step-print"></a>

## 🎞️ Frame Rate Menu & Wong Kar-wai Style Step-Print

| Menu row | Cards 02–09, 11–13 | Open Gate cards 01, 10 |
| :--- | :--- | :--- |
| `33 fps` (23.98 row) | real **33 fps**, no zoom | real **33 fps**, no zoom (SSD) |
| `24` / `25` | normal | normal (`29.97` too) |
| `WKW8` | 29.97 row → **8 fps** | 48 row → **8 fps** |
| `48 fps` | real **48 fps** slow motion | — (too much data for lossless) |
| `WKW6` | 50 row → **6 fps** | 50 row → **6 fps** |

Record Settings and the live view still show the original numbers (23.98 / 29.97 / 48 / 50). 59.94 and higher are hidden.

**Wong Kar-wai Style Step-Print:** WKW8 and WKW6 record **8 fps** and **6 fps** straight from the sensor, with a long shutter: the smeared, stuttering motion of step-printed films like *Chungking Express* and *Fallen Angels*, right in the camera. Made by **Gueipul**.

<sub>A tribute to Wong Kar-wai and his cinematographers <b>Christopher Doyle</b> (<i>Chungking Express</i>, <i>Fallen Angels</i>) and <b>Andrew Lau</b> (<i>Chungking Express</i>), and to the step-printed look of their films. Not affiliated with or endorsed by Wong Kar-wai, the cinematographers or the films' rights holders.</sub>

* **Shutter:** use **shutter angle** mode. The angle follows the real frame rate: 360° = 1/8 s at WKW8 and 1/6 s at WKW6, 180° = 1/16 and 1/12. Long shutters need ND in daylight.
* **In DaVinci Resolve** (Clip Attributes → Video Frame Rate, retime **Nearest**): WKW8 clips → **8**, WKW6 clips → **6** on a 24p timeline (each frame held 3× / 4×). `33 fps` clips: **33** for normal speed, or **24** for a gentle slow motion. `48 fps` clips → **24** for 2× slow motion.
* **Anamorphic cards:** Clip Attributes → Pixel Aspect Ratio **Anamorphic 1.5** (or Inspector Zoom X 1.5).
* **Gyroflow:** open the clip in Gyroflow (or use the Gyroflow plugin in Resolve); the `.gcsv` next to the DNGs is found automatically.
* **Colour:** Camera Raw → Color Space **Blackmagic Design**, Gamma **Blackmagic Design Film** gives a clean starting point.

---

## 🧭 Development Guide & Disclaimer

> **⚠️ Warning**
> This repository contains experimental firmware research and unofficial runtime memory modifications. Some findings, memory offsets, or configurations may be incomplete, untested, or unstable. Using them may cause failed recordings, data loss, broken settings, or an unresponsive camera.
>
> * **SIGMA fp L Firmware Ver. 3.02 ONLY.** Do not run this on other firmware versions or on the standard SIGMA fp (non-L), as memory addresses differ and will cause the system to hang.
> * This repository **does not** distribute proprietary firmware binaries, source code, or copyrighted assets belonging to SIGMA Corporation.
> * All modifications live in RAM and are written back to stock at power-off (or gone when the battery is removed). Nothing is flashed.
> * **This project is not affiliated with, endorsed, or supported by SIGMA Corporation. Use at your own risk.**

---

## 📊 Current Build Status

| Parameter | Status / Test Result | Notes |
| :--- | :--- | :--- |
| **Open Gate 3:2** | ✅ `3152 × 2110` | Full sensor width and height, 24 / 25 / 29.97 |
| **1:1 / 4:3 / 6:5** | ✅ | Full sensor height (3×3 readout), 33 / 24 / 25 / 48 fps + WKW8 / WKW6 |
| **16:9 / 21:9 / 2:1 / 1.85:1 / 2.39:1** | ✅ | Full sensor width, height cut (centred), 33 / 24 / 25 / 48 fps + WKW8 / WKW6 |
| **Anamorphic 1.5x** | ✅ Desqueezed preview | LCD + HDMI, CINE mode |
| **Gyroflow data** | ✅ `.gcsv` + `.json` per clip | IMU 2500 Hz |
| **Power off / on** | ✅ No freeze | v4.0: second power-on could freeze |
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

Lossless rates depend on the scene (detail, noise, ISO). Measured on the fp L with v4.0 (50p there; v5.0's 48 fps needs about 4 % less):

| Format | 12 bit LL 24/25p | 12 bit LL 48/50p | 10 bit LL 48/50p |
| :--- | :--- | :--- | :--- |
| Open Gate 3:2 | ✅ SD or SSD | — | — |
| 1:1 2K | ✅ | ✅ ~170 MB/s (97 s take tested, ~63 % of frames compressed) | ✅ |
| 6:5 2.5K | ✅ SD tested (25p) | ⚠️ ~225–250 MB/s, borderline | ✅ |
| 4:3 2.8K | ✅ | ❌ stops by itself after ~10–22 s | ✅ ~234–248 MB/s, 40–72 s takes tested |
| 16:9 3K | ✅ | — | ✅ 50p 20 s take tested (~44 % of frames compressed) |
| 21:9 3K | ✅ | — | ✅ 50p 12.5 s take tested (~65 % of frames compressed) |

* **24 / 25 / 29.97p:** SD card or SSD.
* **48 fps (v5.0):** SSD, or 10 bit LL on the SD. The recorder sustains about **265 MB/s**; above that the camera stops the take on its own. **4:3 2.8K (cards 02, 11) at 12 bit LL 48 fps stops by itself after ~7 s — use 10 bit LL** (30 s+ takes tested).
* **33 fps on Open Gate:** SSD (~165 MB/s at 12 bit LL).
* **For long 48/50p takes use 10 bit LL** (or 1:1 2K at 12 bit LL).
* At 48/50p the compression engine cannot keep up with every frame: frames it cannot take in time are written **uncompressed** in between (still lossless quality, no dropped frames; the data rates above include this).

---

## 🎥 Required Camera Settings (How to Use)

1. **Verify Firmware Version:** **System → Firmware Update** must show **Ver. 3.02**.
2. **Mode Switch:** **CINE**.
3. **Resolution:** pick the card's own format (the second entry, e.g. **OG3.2K+WongKarWaiStyle**, **4:3 2.8K+WongKarWai**, **3:2 3.2K 1.5x+WKW**). It is the camera's FHD slot, renamed. **UHD** records stock UHD.
4. **Crop Zoom:** **OFF (`x1.00`)**.
5. **Frame Rate:** see *Frame Rate Menu* (`33 fps`, `24`, `25`, `WKW8`, `48 fps`, `WKW6`).
6. **Bit Depth:** **`12 bit LL`** (best quality) or **`10 bit LL`** (48 fps on the SD, long 48 fps takes). `8 bit` is stock uncompressed. Uncompressed 10/12-bit is not in the menu while the card is installed (use the v3.0 cards from the [v3.0 release](https://github.com/gueipul/sigma-fp-l-opengate-cinemod/releases/tag/v3.0) for that).
7. **External monitor (HDMI):** no special settings needed — the camera already sends the picture in the correct aspect (desqueezed on cards 10–13). Keep the monitor's own aspect / desqueeze **off (normal)**.
8. **Power off normally** with the switch; the card restores the camera to stock on the way down, and the next power-on loads the mod again.

---

## 🛠️ Installation Guide

1. Open [`cards/`](cards/) and choose **one** folder (see *Which Card?*).
2. Copy **`AutoRun.txt`** and **`FPX.BIN`** from that folder to the **root** of your SD card. The names must stay exactly as they are.
3. On macOS, **eject** the card before removing it.
4. Insert the SD card into your **SIGMA fp L (Ver. 3.02)**, power it on, and wait about **15 seconds** before opening the menu or connecting the SSD.
5. To return to stock: remove `AutoRun.txt` and `FPX.BIN` (or use another card) and restart the camera.

---

## 🔬 Technical Summary (Firmware 3.02, v5.0)

1. **Loader:** `AutoRun.txt` writes a small loader into a free RAM area and starts it through the firmware's `echo` shell command slot. The loader reads `FPX.BIN` from the SD card, applies its patch table (code areas first, then the rest, with cache maintenance after each phase) and returns. This replaces the ~700 `mem set` lines of v2.1, which is why the card is ready in ~15 s.
2. **Recording formats:** sensor mode 204 (3×3 binning, full sensor area) with per-format sensor windows, resizer ratios and RAW rasters (width a multiple of 16 for playback). The 48/50p timings are selected by a small wrapper from the active profile's frame rate.
3. **Correct-aspect display:** a hook where the firmware lays out the picture layer rescales the display area from its **width** and the format's aspect. Areas that are too tall are narrowed instead (pillarbox), and the original rectangle is handed back to the one call that needs it, so recording is untouched. This fixes 16:9 playback and 16:9 HDMI during recording for every format.
4. **Menu labels:** the Resolution list (`B2_5_3.cvm`, an 89-byte CSV in the firmware's NBR resource container) is rewritten in place; dropping its unused `IMAGE` column leaves room for labels up to 22 characters.
5. **Menu colours:** keyframe colours in the Record Settings UI resources are replaced (rasta theme).
6. **Lossless:** `FPX.BIN` also carries **Gueipul's port of bei's fpLossless** to the fp L. bei wrote fpLossless for the SIGMA fp 5.02; Gueipul mapped it to fp L 3.02 (addresses found by instruction signatures and verified on the camera), integrated it with the TIPSYTIGER loader and the fp L format patches (Open Gate, 1:1, 4:3, 6:5, 16:9, 21:9, 48/50p), added `10 bit LL` next to `12 bit LL` in the Bit Depth menu, and tested it on the camera. During recording it takes each 10/12-bit frame, compresses it with the camera's own lossless JPEG (LJ92) engine and writes a standard compressed CinemaDNG. The Bit Depth labels `10 bit LL` / `12 bit LL` select it; `8 bit` stays uncompressed.
7. **Shutter angle / CINE gate:** the fp L's nominal frame rate for the open-gate sensor mode is corrected per frame rate, and the display hook checks a CINE-mode flag so it only acts in CINE mode. (The sensor-area patches are not gated yet, hence the STILL live view note.)
8. **Step-print (WKW8 / WKW6):** the sensor timing of the step-print slots is replaced by 8 fps and 6 fps timings, and the mode's nominal frame rate is set to match, so the shutter angle converts to the right exposure time. The Frame Rate menu rows are renamed `WKW8` / `WKW6` in the six frame-rate menu lists.

9. **Gyro:** bei's fpGyroSup (gcsv edition) mapped to fp L 3.02: it reads the IMU ring at 2500 Hz during recording and writes a Gyroflow `.gcsv` + `.json` beside each clip.
10. **Power-off restore:** the loader registers a callback with the camera's power-off manager (both lists) and, at power-off, writes every firmware word the card changed (patches and the lossless / gyro hook sites) back to stock. The fp L power switch is a warm restart, so without this the next power-on could jump into freed memory and freeze. Design by bei (fpSup), own implementation for the fp L.
11. **Frame-rate slots:** the 23.98 slot is moved from sensor mode 143 to mode 204 with its own 33 fps timing (DNG tag 33); the 29.97 / 48 / 50 slots get 8 fps and 6 fps step-print timings; the Frame Rate pop-up lists are rewritten for the new row names.

Method: values were read from the running camera (RAM dumps written with the firmware's own `mem save` command) and fp 5.02 findings were mapped to fp L 3.02 by masked instruction signatures, then verified on the camera.

---

## 🧩 Source Code & Building

The complete source of v5.0 is in [`source/`](source/): the SD loader with the power-off restore, the format patches (sensor windows, 33 / 48 fps, step-print, correct-aspect and anamorphic display, menu labels), the shutter-angle fix, and the fp L ports of bei's fpLossless and fpGyroSup. **Use it freely:** Gueipul's own code is **MIT**, so you can use, change and share it, also commercially, as long as you keep Gueipul's name in the copyright notice. Only the lossless and gyro parts from bei are **GPL-3.0**: if you share the cards or a modified `FPX.BIN`, share the source too.

To build the thirteen cards yourself you need Python 3.10+, clang with the ARM target and your own copy of the SIGMA fp L firmware 3.02 code image (not included). `source/build_release.sh` then rebuilds `cards/` byte for byte. See [`source/README.md`](source/README.md).

---

## 🙏 Credits, Tools, & References

Created by **Gueipul**: research, development and hardware testing.

* **bei ([ijigen](https://github.com/ijigen))**, creator of **[fpSup](https://github.com/ijigen/fpSup)** — the SIGMA fp Enhancement Project. The `AutoRun` method, the open gate canvas layout, the playback profile findings and the menu-resource approach used here all build on bei's research for the SIGMA fp. **The lossless recording and the Gyroflow logging are modified ports of bei's fpLossless and fpGyroSup (GPL-3.0), and the power-off fix follows bei's power-off restore design — all released with bei's permission.**
* **Jose Antonio Hurtado ([jahurtado](https://github.com/jahurtado) · El Cacharrista, [elcacharrista.com](https://elcacharrista.com))** — the correct-aspect display is an own implementation for the fp L, **based on the method of Jose's Desqueeze** for the SIGMA fp, including the anamorphic 1.5x preview. Used with permission.
* **Reverse Engineering & Binary Analysis:** **Ghidra**, **Python** (`struct`, `capstone`), **clang** (ARM assembly).
* **AI Research & Documentation Assistance:** **Claude Code** and **Gemini** for memory structure mapping, offset verification, script generation, and documentation.

---

## ☕ Support Development

If this is useful to you, or you want to support ongoing work:

👉 **Support via Ko-fi:** <a href="https://ko-fi.com/gueipul">ko-fi.com/gueipul</a>

**In development for the SIGMA fp L:**
* 🎥 **Super 35 mode — Alexa Mini look:** UHD from an S35-size area of the sensor (Crop Zoom 1.24x), normal and anamorphic 1.5x
* 🎞️ **S35 Open Gate 3.8K:** Alexa-style open gate on a Super 35 area, for S35 anamorphic lenses
* 📷 **STILL mode live view fix:** normal photo live view on every card

---

## 📄 License

* **Gueipul's own work — MIT** ([`LICENSE-MIT`](LICENSE-MIT)): the loader, format / display / anamorphic / 33-48 fps / shutter-angle / step-print / power-off patches, menu labels, build tools and documentation. Free to use, change and share, also commercially; just keep the copyright notice with Gueipul's name. A credit like *"Based on TIPSYTIGER FPL CineMod by Gueipul"* is appreciated.
* **The cards (`FPX.BIN`) and bei's fpLossless / fpGyroSup — GPL-3.0-or-later** ([`LICENSE`](LICENSE)): `FPX.BIN` contains modified versions of bei's fpLossless and fpGyroSup (fpSup, GPL-3.0), so the cards as a whole are GPL-3.0. If you share the cards or a modified `FPX.BIN`, share its source too; everything is in [`source/`](source/). Details in [`NOTICE`](NOTICE).
* fpSup's supplemental terms (GPL-3.0 §7) apply to that part: modified versions must use a name clearly different from "fpSup", and "fpSup" may not be used to promote them.
* v3.0 and older releases (no fpSup code) remain under the MIT License.
* **SIGMA:** this project is not affiliated with, endorsed by or supported by SIGMA Corporation. "SIGMA", "SIGMA fp" and "fp L" are SIGMA's trademarks, used only to name the camera. SIGMA's firmware is **not** included or licensed here; the GPL-3.0 covers only this project's (and fpSup's) own work. To build from source you need firmware 3.02 you obtained yourself (do not redistribute it). Details in [`NOTICE`](NOTICE).
* **No warranty:** use at your own risk. The authors accept no liability for damage to cameras, cards or recordings (MIT and GPL-3.0 warranty disclaimers). Using unofficial modifications may affect your warranty or support from SIGMA.
