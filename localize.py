"""Apply the English catalog to loose RPG Maker VX Ace data files."""

import argparse
import json
from pathlib import Path
import re

import rvdata2

CONTROLS = re.compile(r"\\(?:[A-Za-z]+(?:\[\d+\])?|.)")


def translate(data, rows):
    edits = []
    seen = set()
    for row in rows:
        old, new, count = row["source"], row["english"], row["count"]
        if old in seen or not new.strip() or count < 1:
            raise ValueError(f"Invalid or duplicate translation for {old!r}")
        if CONTROLS.findall(old) != CONTROLS.findall(new):
            raise ValueError(f"Changed control codes in {old!r}")
        seen.add(old)
        edits.extend([(old, new)] * count)
    return rvdata2.replace_strings(data, edits)


def build(source, output):
    catalog = json.loads(Path(__file__).with_name("english.json").read_text("utf-8"))
    files = {}
    for table, rows in catalog.items():
        name = table + ".rvdata2"
        files[name] = translate((source / name).read_bytes(), rows)
    output.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        (output / name).write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.source, args.output)
