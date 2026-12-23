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
additions are Data, Graphics, English.exe, English.ini and the two English
text files. Keep your saves. Do not remove shared mod folders.

## Package

The single solid 7z archive compresses duplicate graphics together. It
contains 242 files, including a byte-identical copy of Game.exe under
the name English.exe. The stock launcher uses the original game archive.
The second launcher reads the edited loose data and graphics. The package
includes game resources. Keep it private with your copy of the game.

## Build and test

Building requires Python 3.11+, 7-Zip, a clean game folder and an editable
source project containing the original Data and Graphics directories.
The game ZIP alone suffices for installing the prebuilt patch. The source
repository excludes game content, builds and saves. Use fresh output paths.

```sh
python3 build_game.py /path/to/RJ259845 /path/to/project build
python3 portable.py build dist/RJ259845-English.7z
python3 test_localize.py /path/to/project/Data
python3 test_patch.py /path/to/RJ259845.zip /path/to/project dist/RJ259845-English.7z
```

The catalog covers 355 text occurrences in ten tables, including deposit
dialogue and choices, gear, skills, enemy names and system terms. The deposit
uses gold to match the G balance. The builder also edits Grandmother’s note,
battle and error messages, the readme and the optional hint.

The portable test compares the installed files with a fresh build and
verifies all 74 original files plus a sample save. The localization test
restores source text in memory and compares serialized tables byte for byte.

## Runtime coverage

Both launchers reached the inventory under GE-Proton10-34 at 640 × 480
on the same clean extraction. Earlier tests of the same loose data covered
the note, menus, selected equipment, Meteor Shower and the deposit event.
Temporary saves provided access to Map006 and sample gear. Normal progression
to that map, audio and a full playthrough remain unverified.
