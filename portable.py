"""Package the integrated build for extraction next to the original Game.exe."""

import argparse
import hashlib
from pathlib import Path
import subprocess
from shutil import copy2
from tempfile import TemporaryDirectory


def package(game, output):
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    with TemporaryDirectory() as temp:
        stage = Path(temp)
        for folder, extension, count in (("Data", ".rvdata2", 68), ("Graphics", ".png", 170)):
            files = [p for p in (game / folder).rglob("*") if p.suffix.lower() == extension]
            if len(files) != count:
                raise ValueError(f"Expected {count} {folder} files for RJ259845")
            for path in files:
                target = stage / path.relative_to(game)
                target.parent.mkdir(parents=True, exist_ok=True)
                copy2(path, target)
        for suffix in ("exe", "ini"):
            copy2(game / f"Game.{suffix}", stage / f"English.{suffix}")
        scaler_dll = game / "rhw_scaler.dll"
        if not scaler_dll.exists():
            raise FileNotFoundError(scaler_dll)
        copy2(scaler_dll, stage / "rhw_scaler.dll")
        for name in ("read_me.txt", "For those who want to advance quickly.txt"):
            text = (game / name).read_text("utf-8-sig").replace("Open Game.exe", "Open English.exe")
            (stage / ("English " + name)).write_text(text, "utf-8-sig", newline="\r\n")
        # One dictionary spans all graphics, including identical files in different folders.
        subprocess.run(["7z", "a", "-t7z", "-mx=9", "-md=64m", "-ms=on", "-mmt=2",
                        "-mtm=off", "-mta=off", "-mtc=off", str(output), "."],
                       cwd=stage, check=True)
    print(hashlib.sha256(output.read_bytes()).hexdigest(), output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    package(args.game, args.output)
