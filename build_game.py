"""Assemble the playable English edition from an existing loose VX Ace project."""

import argparse
from pathlib import Path
from shutil import copy2, copytree

import localize
from patch import HINT, README, patch_map, patch_scripts, revise


def build(game, project, output):
    data = project / "Data"
    for path in (game / "Game.exe", game / "Game.ini", game / "System",
                 game / "Audio", project / "Graphics", data / "Scripts.rvdata2"):
        if not path.exists():
            raise FileNotFoundError(path)
    dest = output / "Data"
    output.mkdir(parents=True, exist_ok=False)
    localize.build(data, dest)
    for path in data.glob("*.rvdata2"):
        target = dest / path.name
        if path.stem == "Map003":
            target.write_bytes(patch_map(path.read_bytes()))
        elif path.stem == "Scripts":
            target.write_bytes(patch_scripts(path.read_bytes()))
        elif not target.exists():
            copy2(path, target)
    for name in ("Game.exe", "Game.ini"):
        copy2(game / name, output / name)
    scaler_dll = Path(__file__).with_name("rhw_scaler.dll")
    if scaler_dll.exists():
        copy2(scaler_dll, output / "rhw_scaler.dll")
    for doc in (README, HINT):
        name = Path(doc).name
        (output / name).write_bytes(revise(doc, (game / name).read_bytes()))
    for name in ("System", "Audio"):
        copytree(game / name, output / name)
    copytree(project / "Graphics", output / "Graphics")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("game", "project", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    build(args.game, args.project, args.output)
