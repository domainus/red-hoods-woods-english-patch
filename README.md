# Red Hood’s Woods English & Enhancement Patch

For the English DLsite release RJ259845 (RPG Maker VX Ace; requires the VX Ace RTP).

**Graphics → OLED Mode** turns near-black map tiles, panoramas and battle backgrounds true black. It preserves transparency, window colors and opacity.

## Install (Drag & Drop)

1. Extract the original `RJ259845.zip` (use CP932 / Japanese filename encoding if audio filenames appear garbled).
2. Download `RedHoodsWoods-English-Patch-v0.4.6-DragAndDrop.zip` from the [latest release](https://github.com/domainus/red-hoods-woods-english-patch/releases/latest).
3. Extract all files directly into your `RJ259845` folder (beside `Game.exe` and `Game.rgss3a`), overwriting `Game.ini` when prompted.
4. Launch `Game.exe` normally — no Python, no Proton launch options, and no archive unpacking required (`rhw_scaler.dll` proxies `System\RGSS301.dll` and loads `rhw_options.rb` + `rhw_english.tsv` at startup, applying all 1,815 English edits and the full Options menu live in memory).

To uninstall, edit `Game.ini` and change `library =rhw_scaler.dll` back to `library =System\RGSS301.dll` (and optionally delete `rhw_scaler.dll`, `rhw_options.rb`, `rhw_english.tsv`, and `Options.ini`). Your saves and `Game.rgss3a` are never modified.

## Legacy Loose-Data Build (Optional)

The source repository also retains the legacy loose-data builder (`build_game.py` / `portable.py`) for building an extracted copy locally:

Building requires Python 3.11+, 7-Zip, a clean game folder and an editable
source project containing the original Data and Graphics directories.
The game ZIP alone suffices for installing the prebuilt patch. The source
repository excludes game content, builds and saves. Use fresh output paths.

```sh
make # optional: rebuild rhw_scaler.dll with i686-w64-mingw32-gcc
python3 build_game.py /path/to/RJ259845 /path/to/project build
python3 portable.py build dist/RJ259845-English.7z
python3 test_localize.py /path/to/project/Data
python3 test_patch.py /path/to/RJ259845.zip /path/to/project dist/RJ259845-English.7z
```

The catalog covers 1,815 text occurrences in 47 tables. The latest pass covers repeated dialogue, quotation marks,
staff credits and the message shown when equipment shatters. The grammar pass
adds 550 entries affecting 845 occurrences across dialogue, signs, gear,
skills, enemies, battle messages and menus. The explicit-scene pass adds
266 entries covering the memory and defeat passages in Map002 and their
Map030 counterparts. Text embedded in artwork remains outside this review.
The deposit uses gold to match the G balance. The builder also edits Grandmother’s note, battle and error messages, the
readme and the optional hint, and injects an Options menu (`options.rb`) into
`Data/Scripts.rvdata2`.

## Options menu

Open **Options** from the title screen or the in-game menu to configure:

- **Graphics**: Display Mode (Windowed / Borderless / Windowed Fullscreen /
  Fullscreen), Resolution (640x480 through 2560x1440 and Fit Screen), Aspect
  Ratio (Keep 4:3 / Stretch), Scaling Filter (Smooth / Sharp), Resizable
  Window, Always on Top, Screen Brightness, Window Opacity, Window Theme, Font
  Style, Speaker Style (Name Box / Header + Rule / Default), Dialogue Quotes
  (English `"..."` / Japanese `「...」` / Off), Screen Shake, Screen Flash, and
  FPS Counter.
- **Audio**: Master, Music (BGM), Ambience (BGS), Fanfares (ME), Sound Effects
  (SE), Mute All, and Mute When Unfocused.
- **Controls**: Classic and WASD keyboard presets, individual key rebinding,
  plus XInput controller presets (**Xbox (A=OK)** / **Nintendo (B=OK)**) and
  live per-action controller button rebinding (including `Start` for Options
  and `Back` for Fullscreen) persisted under `[Gamepad]` in `Options.ini`.
- **Gameplay**: Always Dash, Text Speed (Normal / Fast / Instant), Message Skip
  Mode (Hold / Toggle), Battle Speed (0.75x–2.0x), Remember Battle Command, and
  Reset All Options.

Settings persist in `Options.ini` beside `English.exe`, leaving save files
untouched and compatible with both launchers. Press `F11` anytime to toggle
Windowed Fullscreen.

Existing v0.1.0 installations can run RJ259845-English-Update.py beside
English.exe with Python 3.11+ to apply the v0.2.0 text changes and keep
backups in English-backup-v0.1.0. New installations can use the complete
RJ259845-English.7z archive instead. make_update.py rebuilds that updater
from extracted old and new patch overlays.

The portable test compares the installed files with a fresh build and
verifies all 74 original files plus a sample save. The localization test
restores source text in memory and compares serialized tables byte for byte.

## Runtime coverage

For the grammar pass, a fresh game showed the Formation label disabled
with a solo party. A temporary save on Map007 exercised the wolf’s dialogue
and the Kitchen Knife description. A separate engine test formatted all
eight actor and enemy recovery, gain, loss and drain messages with a sample
amount. The default font measurement of all catalog lines found no line
over the test limits of 500 pixels for events and 610 for other text.
These checks do not cover every menu column or dynamic substitution.

For the explicit-scene pass, a temporary Map002 launch displayed the revised
Poisonous Spider memory text under GE-Proton10-34. The same font measurement
passed for the updated catalog.

For v0.3.x, live Proton runs under `Proton-CachyOS Latest` verified the
GPU-accelerated `rhw_scaler.dll` (Direct3D 9 / DXVK Vulkan primary, OpenGL
fallback, and automatic GDI `StretchDIBits` fallback), `Display Mode` switching
(including `F11` Windowed Fullscreen toggle), WASD and Arrow menu navigation
with zero phantom release inputs or duplicate cursor SEs, `F12` soft-reset
recovery during key capture, and live DirectSound audio volume scaling.

For v0.1.0, both launchers reached the inventory under GE-Proton10-34 at 640 × 480
on the same clean extraction. Earlier tests of the same loose data covered
the note, menus, selected equipment, Meteor Shower and the deposit event.
Temporary saves provided access to Map006 and sample gear. Normal progression
to that map, audio and a full playthrough remain unverified.
