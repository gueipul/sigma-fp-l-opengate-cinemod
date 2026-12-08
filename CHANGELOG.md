# Changelog

## v5.0 — Gyroflow, anamorphic 1.5x, cinema formats, power-off fix

**Install: copy `AutoRun.txt` + `FPX.BIN` from one folder in `cards/`.** Thirteen cards, all with 12/10 bit LL, gyro and the full frame-rate menu.

### Added
- **Gyro data for Gyroflow** on every card: a `.gcsv` + `.json` is written next to the DNGs of every clip (IMU at 2500 Hz). Port of bei's fpGyroSup.
- **Anamorphic 1.5x cards** (10–13): Open Gate 3:2, 4:3, 1:1 and 6:5 with a desqueezed 1.5x preview on the LCD and HDMI (CINE mode).
- **Cinema formats, full sensor width:** **2:1** (`3152 × 1576`), **1.85:1 DCP Flat** (`3152 × 1704`) and **2.39:1 Scope** (`3152 × 1318`) (cards 07–09).
- **Frame Rate menu on every card:** `33 fps` (23.98 row, real 33 fps, no zoom), `24`, `25`, **WKW8** (8 fps step-print), **WKW6** (6 fps step-print) and `48 fps` slow motion. Open Gate cards (01, 10): `29.97` stays normal, WKW8 / WKW6 sit on the 48 / 50 rows, no 48 fps.
- Full source in `source/` (rebuilds the thirteen cards byte for byte).

### Fixed
- **Freeze on the second power-on** (v4.0): the fp L power switch is a warm restart, and with a card in the slot the buttons could freeze after switching on again (battery pull needed). Now every firmware change is written back to stock at power-off (bei's power-off restore design, ported to the fp L). Tested with ~10 power cycles, with and without recording.

### Changed
- Every format card now carries the step-print rows (v4.0 had them on card 07 only); card 07 `OG3.2K_WKW_step_print` is replaced by card 01.
- `50p` is replaced by WKW6 on every card; use `48 fps` for slow motion.
- Card numbering changed (see the README table).

### Known limitations
- **48 fps:** use an SSD, or 10 bit LL on the SD. **4:3 2.8K (cards 02, 11) at 12 bit LL 48 fps stops by itself after ~7 s** (beyond the recorder's ~265 MB/s); use **10 bit LL** for 48 fps on 4:3 (30 s+ takes tested, every frame compressed).
- Lossless at 48 fps: frames the engine cannot take in time are written uncompressed (still lossless quality).
- STILL mode live view on cards 02–09 / 11–13 is squeezed and cropped (photos are full and correct), same as v4.0.
- In Record Settings and the live view the rows still read 23.98 / 29.97 / 48 / 50; DNG frame-rate tags: 33 for `33 fps`, 29.97 / 48 / 50 for the WKW rows (set the clip to 8 / 6 fps in Resolve).
- Do not use 59.94p or higher (hidden in the menu).

## v4.0 — Lossless CinemaDNG (12 bit LL / 10 bit LL)

**Install: copy `AutoRun.txt` + `FPX.BIN` from one folder in `cards/`.** Bit Depth → `12 bit LL` or `10 bit LL`.

### Added
- **Lossless CinemaDNG:** `12 bit LL` and `10 bit LL` in the Bit Depth menu, on all formats. Bit-exact LJ92 compression with the camera's own engine; files are roughly 35–50 % smaller (scene dependent). Plays back in camera and opens in DaVinci Resolve.
- **New formats 16:9 3K** (`3152 × 1772`) and **21:9 3K** (`3152 × 1350`): full sensor width, height cut, 24 – 50p, letterbox bars on LCD and HDMI (cards 05 and 06).
- **Wong Kar-wai Style Step-Print** (card 07, `07_OG3.2K_WKW_step_print`): Open Gate 3.2K, 12/10 bit LL, Frame Rate `WKW8` = 8 fps and `WKW6` = 6 fps from the sensor (24p stays normal), shutter angle follows the real frame rate. In Resolve set the clips to 8 / 6 fps (Clip Attributes) on a 24p timeline.
- 12-bit 24/25p on an SD card (tested with 6:5 2.5K).
- Longer 48/50p takes on an SSD: 10 bit LL in every format; 12 bit LL on 1:1 2K.
- Full source in `source/` (rebuilds the seven cards byte for byte).

### Changed
- **License:** Gueipul's own work stays **MIT** (free to use, keep the name). The cards (`FPX.BIN`) are **GPL-3.0**, because they now contain a modified port of bei's fpLossless (fpSup, GPL-3.0), used with bei's permission. See `NOTICE`.
- The correct-aspect display hook is active in CINE mode only (STILL live view is stock with card 01).
- Uncompressed 10/12-bit is no longer in the Bit Depth menu while a v4.0 card is installed (`8 bit` stays uncompressed). The uncompressed v3.0 cards remain in the v3.0 release (zip) and in commit `2a87c0a`.

### Known limitations
- **Cards 02–06 (1:1, 4:3, 6:5, 16:9, 21:9): STILL mode live view is squeezed and cropped** (JPG and DNG), because the sensor still reads the narrower video area. Photos are full and correct. For stills use card 01, or power off, remove the card and restart.
- At 48/50p not every frame is compressed: frames the engine cannot take in time are written uncompressed in between (no dropped frames). 1:1 2K 12 bit LL 50p: ~63 % compressed.
- Tested on camera: 1:1 (24p, 50p 97 s), 4:3 (24p), Open Gate 3:2 and 6:5 (24/25p). 16:9 (24p, 50p 20 s) and 21:9 (24/25p, 50p 12.5 s).
- 4:3 2.8K at 12 bit LL 48/50p exceeds the recorder (~265 MB/s) and stops after ~10–22 s; use 10 bit LL.
- The first frame of a take is stored uncompressed.
- Do not use 23.98p, 59.94p or higher.

## v3.0 — Four formats, 48/50p, correct-aspect live view, playback & HDMI

**Install: copy `AutoRun.txt` + `FPX.BIN` from one folder in `cards/`.** Resolution → the card's own entry (FHD slot, renamed).

### Added
- Recording formats **1:1 2K** (`2096 × 2096`), **4:3 2.8K** (`2800 × 2100`) and **6:5 2.5K** (`2528 × 2106`) next to Open Gate 3.2K (`3152 × 2110`).
- **48p / 50p** on 1:1, 4:3 and 6:5 (sensor mode 204 tops out at ~57 fps; see the data-rate table in the README).
- **Correct-aspect display:** live view, in-camera playback and HDMI during recording show the real aspect (pillarbox where needed). Method based on Jose Hurtado's Desqueeze for the SIGMA fp, used with permission.
- Resolution labels per card (`OG3.2K`, `1:1 2K`, `4:3 2.8K`, `6:5 2.5K`).
- Rasta colour theme in Record Settings.

### Changed
- New loader: `AutoRun.txt` starts a small loader that reads `FPX.BIN` and applies the patch table. **Ready in ~15 s** (v2.1: ~45 s).
- The single v2.1 `AutoRun.txt` and the v1 `generate_autorun.py` are replaced by the cards in `cards/` (older files remain in the git history).

### Fixed
- In-camera playback no longer squeezed into a 16:9 box.
- HDMI during recording no longer 16:9.

### Known limitations
- Without compression, 12-bit 48/50p is ~340–450 MB/s, above the recorder's ~300 MB/s: the camera stops such takes after a few seconds. 1:1 2K at 10-bit 50p (~282 MB/s) fits.
- Do not use 23.98p or 59.94p and above.
- Frame guide lines are not rescaled to the narrower (pillarbox) picture.
- In UHD (stock slot) the LCD framing was not re-checked for v3.0; the UHD file itself is stock.

## v2.1 — "OG3.2K" in the Resolution menu, UHD playback fixed

**Camera setting: Resolution → OG3.2K** (the FHD slot, renamed). Recording is the same as v2.0.

### Added
- The Resolution menu shows **UHD 3840x2160** and **OG3.2K** (the FHD entry is renamed by rewriting the menu CSV in place).

### Fixed
- In-camera playback of **UHD** clips no longer shows the red glitch. Only the three FHD playback profiles are changed now (v2.0 changed all six, including the UHD ones), and the playback hook skips UHD clips.

### Known limitations
- The OG3.2K label appears about **45 seconds after power-on**, or right after changing frame rate / bit depth once. Before that the menu still shows UHD / FHD (FHD already records open gate).
- The Record Settings summary next to "Resolution" may show a number instead of the name.
- In UHD, the LCD live view still uses the 3:2 open gate framing (the UHD file is normal 16:9).
- Stock 1920 × 1080 FHD is not available while the file is installed.
- Everything listed for v2.0 below still applies (HDMI 16:9 during recording, OG playback in a 16:9 box, no 23.98p / 48p / 50p / 59.94p).

## v2.0 — Full-frame open gate, true open gate live view, glitch-free playback

**Camera setting: FHD resolution slot** (v1 used UHD).

### Added
- Full-frame open gate 3:2 recording: RAW `3168 × 2120`, active `3152 × 2110`, CinemaDNG 12-bit and 10-bit.
- Standby live view shows the full open gate frame (same framing as recording) on the LCD.
- HDMI shows open gate in standby (no 16:9 black bars).
- Clean live view during recording on LCD and HDMI (no freeze, no glitch).
- In-camera playback without the magenta/red glitch.
- Real sensor frame rates for 24p, 25p and 29.97p (sequential frames, no drops), SSD and SD card.

### Changed
- Pipeline moved from UHD to FHD.
- RAW width set to a multiple of 16 (needed for in-camera playback).
- Display templates switch to 3:2 only in standby and return to stock while recording.

### Known limitations
- HDMI during recording is 16:9.
- In-camera playback is shown inside a 16:9 box (slightly squashed).
- Do not use 23.98p, 48p, 50p or 59.94p. 8-bit not tested.
- `generate_autorun.py` only builds v1 (kept in `legacy-v1/`).

## v1.0 — OG3.2K (UHD slot)

- Open gate 3:2, `3168 × 2112` active / `3184 × 2122` RAW raster.
- Live view 3:2 in standby and recording.
- In-camera playback showed a magenta glitch.
