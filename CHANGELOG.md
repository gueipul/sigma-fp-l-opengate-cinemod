# Changelog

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
