<div align="center">

  <img src="logo.png" alt="TIPSYTIGER FPL CineMod" width="240" />

  <h1>TIPSYTIGER FPL CineMod</h1>

  <p><b><i>Cinema Firmware Modification for SIGMA fp L</i></b></p>

  <p>
    <img src="https://img.shields.io/badge/version-v3.0-e62222?style=flat-square" alt="version v3.0" />
    <img src="https://img.shields.io/badge/SIGMA%20fp%20L-firmware%203.02-ffd700?style=flat-square" alt="SIGMA fp L firmware 3.02" />
    <img src="https://img.shields.io/badge/file-FPX.BIN-18b838?style=flat-square" alt="file FPX.BIN" />
    <img src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square" alt="license MIT" />
  </p>

  <p>
    <b>Open Gate 3:2</b> &nbsp;·&nbsp; <b>1:1</b> &nbsp;·&nbsp; <b>4:3</b> &nbsp;·&nbsp; <b>6:5</b> &nbsp;·&nbsp; <b>48 / 50p</b><br />
    Correct-aspect live view, in-camera playback &amp; HDMI &nbsp;·&nbsp; Ready in ~15 s
  </p>

  <table>
    <tr>
      <td align="center">🌐 <b>Website</b><br /><a href="https://gueipul.com">gueipul.com</a></td>
      <td align="center">📥 <b>Download</b><br /><a href="https://github.com/gueipul/sigma-fp-l-opengate-cinemod/tree/main/cards">cards/</a></td>
      <td align="center">🗂️ <b>Files</b><br /><code>AutoRun.txt</code> + <code>FPX.BIN</code></td>
      <td align="center">☕ <b>Support</b><br /><a href="https://ko-fi.com/gueipul">ko-fi.com/gueipul</a></td>
    </tr>
  </table>

  <p>
    🙏 Built on the SIGMA fp research of <b>bei</b> (<a href="https://github.com/ijigen/fpSup">fpSup</a>)
    and the Desqueeze method of <b>Jose Hurtado</b> (<a href="https://elcacharrista.com">El Cacharrista</a>) — see <a href="#-credits-tools--references">Credits</a>.
  </p>

  <sub>Independent firmware research and runtime memory modification for <b>SIGMA fp L Firmware Ver. 3.02</b> only.<br />
  Memory addresses differ on other firmware versions and on the standard SIGMA fp.</sub>

</div>

---

## 🆕 What's New in v3.0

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

| Folder | Format (active / DNG raster) | Frame rates | Tested on camera |
| :--- | :--- | :--- | :--- |
| `01_OG3.2K_3x2` | Open Gate 3:2 · `3152 × 2110` / `3168 × 2120` | 24 / 25 / 29.97 | ✅ |
| `02_1x1_2K_48_50p` | 1:1 · `2096 × 2096` / `2112 × 2106` | 24 / 25 / 29.97 / 48 / 50 | ✅ |
| `03_4x3_2.8K_48_50p` | 4:3 · `2800 × 2100` / `2816 × 2110` | 24 / 25 / 29.97 / 48 / 50 | ✅ |
| `04_6x5_2.5K_48_50p` | 6:5 · `2528 × 2106` / `2544 × 2116` | 24 / 25 / 29.97 / 48 / 50 | ✅ |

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
| **Recording Format** | ✅ CinemaDNG **12-bit & 10-bit** | 8-bit not tested |
| **Frame order** | ✅ Sequential, no drops | Within the data-rate limits below |
| **LCD Live View (Standby / REC)** | ✅ Correct aspect | |
| **HDMI Output (Standby / REC)** | ✅ Correct aspect | v2.1: 16:9 during REC |
| **In-Camera Playback** | ✅ Correct aspect, no glitch | v2.1: shown in a 16:9 box |
| **Startup time** | ✅ ~15 s | v2.1: ~45 s |
| **RAW DNG in DaVinci Resolve** | ✅ Verified & clean | |
| **UHD (stock slot)** | ✅ Records stock `3840 × 2160` | LCD framing in UHD not re-checked in v3.0 |

---

## 📈 Data Rates (uncompressed CinemaDNG)

The recorder sustains roughly **300 MB/s** to an SSD; an SD card much less (use 10-bit or 24/25p).

| Format | 12-bit 24p | 12-bit 50p | 10-bit 50p |
| :--- | :--- | :--- | :--- |
| Open Gate 3:2 | ~244 MB/s | — | — |
| 1:1 2K | ~162 MB/s | ~338 MB/s ⚠️ | ~282 MB/s |
| 6:5 2.5K | ~197 MB/s | ~410 MB/s ⚠️ | ~342 MB/s ⚠️ |
| 4:3 2.8K | ~216 MB/s | ~450 MB/s ⚠️ | ~375 MB/s ⚠️ |

⚠️ Above ~300 MB/s the camera stops the recording on its own after a few seconds. **For long 48/50p takes use 1:1 2K at 10-bit**, or keep 4:3 / 6:5 at 48/50p for short takes. 24 – 30p is safe in every format at 12-bit on an SSD.

---

## 🎥 Required Camera Settings (How to Use)

1. **Verify Firmware Version:** **System → Firmware Update** must show **Ver. 3.02**.
2. **Mode Switch:** **CINE**.
3. **Resolution:** pick the card's own format (the second entry: **OG3.2K**, **1:1 2K**, **4:3 2.8K** or **6:5 2.5K**). It is the camera's FHD slot, renamed. **UHD** records stock UHD.
4. **Crop Zoom:** **OFF (`x1.00`)**.
5. **Frame Rate:** **24p**, **25p** or **29.97p**; **48p / 50p** on cards 02–04.
   * ⚠️ Do **not** use `23.98p`, `59.94p` or higher (wrong sensor timing / beyond the sensor's ~57 fps limit in these modes).
6. **Bit Depth:** **12-bit** or **10-bit** CinemaDNG. External **SSD** recommended.
7. **External monitor (HDMI):** no special settings needed — the camera already sends the picture in the correct aspect. Keep the monitor's own aspect / desqueeze **off (normal)**.

---

## 🛠️ Installation Guide

1. Open [`cards/`](cards/) and choose **one** folder (see *Which Card?*).
2. Copy **`AutoRun.txt`** and **`FPX.BIN`** from that folder to the **root** of your SD card. The names must stay exactly as they are.
3. On macOS, **eject** the card before removing it.
4. Insert the SD card into your **SIGMA fp L (Ver. 3.02)**, power it on, and wait about **15 seconds** before opening the menu or connecting the SSD.
5. To return to stock: remove `AutoRun.txt` and `FPX.BIN` (or use another card) and restart the camera.

---

## 🔬 Technical Summary (Firmware 3.02, v3.0)

1. **Loader:** `AutoRun.txt` writes a small loader into a free RAM area and starts it through the firmware's `echo` shell command slot. The loader reads `FPX.BIN` from the SD card, applies its patch table (code areas first, then the rest, with cache maintenance after each phase) and returns. This replaces the ~700 `mem set` lines of v2.1, which is why the card is ready in ~15 s.
2. **Recording formats:** sensor mode 204 (3×3 binning, full sensor area) with per-format sensor windows, resizer ratios and RAW rasters (width a multiple of 16 for playback). The 48/50p timings are selected by a small wrapper from the active profile's frame rate.
3. **Correct-aspect display:** a hook where the firmware lays out the picture layer rescales the display area from its **width** and the format's aspect. Areas that are too tall are narrowed instead (pillarbox), and the original rectangle is handed back to the one call that needs it, so recording is untouched. This fixes 16:9 playback and 16:9 HDMI during recording for every format.
4. **Menu labels:** the Resolution list (`B2_5_3.cvm`, an 89-byte CSV in the firmware's NBR resource container) is rewritten in place; dropping its unused `IMAGE` column leaves room for labels up to 22 characters.
5. **Menu colours:** keyframe colours in the Record Settings UI resources are replaced (rasta theme).

Method: values were read from the running camera (RAM dumps written with the firmware's own `mem save` command) and fp 5.02 findings were mapped to fp L 3.02 by masked instruction signatures, then verified on the camera.

---

## 🙏 Credits, Tools, & References

Research and hardware testing by **Gueipul**.

* **bei ([ijigen](https://github.com/ijigen))**, creator of **[fpSup](https://github.com/ijigen/fpSup)** — the SIGMA fp Enhancement Project. The `AutoRun` method, the open gate canvas layout, the playback profile findings and the menu-resource approach used here all build on bei's research for the SIGMA fp.
* **Jose Antonio Hurtado ([jahurtado](https://github.com/jahurtado) · El Cacharrista, [elcacharrista.com](https://elcacharrista.com))** — the correct-aspect display is an own implementation for the fp L, **based on the method of Jose's Desqueeze** for the SIGMA fp. Used with his permission.
* **Reverse Engineering & Binary Analysis:** **Ghidra**, **Python** (`struct`, `capstone`), **clang** (ARM assembly).
* **AI Research & Documentation Assistance:** **Claude Code** and **Gemini** for memory structure mapping, offset verification, script generation, and documentation.

---

## ☕ Support Development

If this is useful to you, or you want to support ongoing work:

👉 **Support via Ko-fi:** <a href="https://ko-fi.com/gueipul">ko-fi.com/gueipul</a>

**In development for the SIGMA fp L:**
* 🎬 **In-camera anamorphic desqueeze (1.5x)** — desqueezed preview on LCD & HDMI (standby, recording, playback)
* 🗜️ **12-bit lossless CinemaDNG** — smaller files and longer 48/50p takes
* 🌀 **Gyro data for Gyroflow** — `.gcsv` written beside every take for post stabilization

---

## 📄 License

* Cards, tools and scripts in this repository are licensed under the **MIT License**.
* Research notes and documentation are licensed under **CC BY-NC-SA 4.0**.
* This release contains **no code from fpSup**.
