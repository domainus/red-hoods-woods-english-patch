# Red Hood’s Woods English patch

For the English DLsite release RJ259845. The portable edition uses the
original RPG Maker VX Ace runtime and audio. It needs the VX Ace RTP.

## Install

1. Extract the original RJ259845.zip. Use Japanese (CP932) filename encoding
   if the audio filenames appear garbled.
2. Extract the contents of RJ259845-English.7z directly into the folder
   containing Game.exe. On a clean installation no file needs replacing.
   If prompted to overwrite a file, check for an existing mod or patch.
3. Run English.exe. On Proton, use the same RTP-enabled prefix as the game.
   The inventory tab reads “Armor” in the patch and “Armors” in Game.exe.

Both launchers share the save folder. Back up existing saves before playing.
Some saves retain old event text for the current map. Start a new game to
check the patch. Do not import trial saves.

To return to the original, launch Game.exe. On a clean install, the only
additions are Data, Graphics, English.exe, English.ini, rhw_scaler.dll and the
two English text files. Keep your saves. Do not remove shared mod folders.

## Package

The single solid 7z archive compresses duplicate graphics together. It
contains 243 files, including a byte-identical copy of Game.exe under
the name English.exe and the zero-CRT GPU scaler DLL (`rhw_scaler.dll`). The
stock launcher uses the original game archive.
The second launcher reads the edited loose data and graphics. The package
includes game resources. Keep it private with your copy of the game.

## Build and test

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

The catalog covers 1,466 text occurrences in 41 tables. The grammar pass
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
  Style, Screen Shake, Screen Flash, and FPS Counter.
- **Audio**: Master, Music (BGM), Ambience (BGS), Fanfares (ME), Sound Effects
  (SE), Mute All, and Mute When Unfocused.
- **Controls**: Classic and WASD presets, individual keyboard rebinding for all
  game actions (with native gamepad input preserved), and Reset Controls.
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
