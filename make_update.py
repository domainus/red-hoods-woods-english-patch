"""Build a single-file translation update from two installed English editions."""


import rvdata2


def changes(before, after):
    """Store only changed Marshal strings and verify the rest of the file."""
    old, new = rvdata2.loads(before), rvdata2.loads(after)
    cursor = 0
    edits = []
    for a, b in zip(rvdata2.iter_strings(old), rvdata2.iter_strings(new), strict=True):
        if a.data == b.data:
            continue
        src, dst = rvdata2._dump(a), rvdata2._dump(b)
        start = before.index(src, cursor)
        edits.append([start, len(src), dst.decode("latin1")])
        cursor = start + len(src)
    return edits


def generate(old, new, output):
    records = {}
    for file in sorted(new.rglob("*")):
        name = file.relative_to(new).as_posix()
        if not (name.startswith("Data/") and name.endswith(".rvdata2")
                or name.startswith("English ") and name.endswith(".txt")):
            continue
        before, after = (old / name).read_bytes(), file.read_bytes()
        if before == after:
            continue
        edits = changes(before, after) if name.startswith("Data/") else [
            [0, len(before), after.decode("latin1")]
        ]
        if apply_edits(before, edits) != after:
            raise ValueError(f"Unexpected structural change in {name}")
        records[name] = [digest(before), digest(after), edits]
    if not records:
        raise ValueError("No changes")
    payload = base64.b85encode(zlib.compress(json.dumps(records, ensure_ascii=False).encode(), 9))
    template = Path(__file__).read_text().split("# Installer starts here\n", 1)[1].split("# Installer ends here", 1)[0]
    output.write_text(template + f"\ninstall({payload!r})\n", encoding="utf-8")


# Installer starts here
"""Red Hood’s Woods v0.2.0. Run beside English.exe with Python 3.11+."""

import argparse
import base64
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib


def digest(data):
    return hashlib.sha256(data).hexdigest()


def apply_edits(data, edits):
    result = bytearray(data)
    for offset, length, replacement in reversed(edits):
        result[offset:offset + length] = replacement.encode("latin1")
    return bytes(result)


def install(payload):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path(__file__).resolve().parent)
    game = parser.parse_args().folder
    if not (game / "English.exe").is_file():
        parser.error("Select the v0.1.0 folder containing English.exe")
    pending = {}
    for name, (old, new, edits) in json.loads(zlib.decompress(base64.b85decode(payload))).items():
        path = game / name
        if not path.is_file() or path.is_symlink() or path.parent.is_symlink():
            parser.error(f"Missing or linked file: {name}")
        original = path.read_bytes()
        if digest(original) == new:
            continue
        if digest(original) != old:
            parser.error(f"Unexpected version of {name}. No files were changed.")
        updated = apply_edits(original, edits)
        if digest(updated) != new:
            parser.error(f"Verification failed for {name}. No files were changed.")
        pending[name] = (original, updated)
    if not pending:
        print("Already updated to v0.2.0.")
        return
    backup = game / "English-backup-v0.1.0"
    with TemporaryDirectory(dir=game) as temp:
        stage = Path(temp)
        for name, (original, updated) in pending.items():
            saved = backup / name
            saved.parent.mkdir(parents=True, exist_ok=True)
            if saved.exists():
                if saved.read_bytes() != original:
                    parser.error(f"Conflicting backup for {name}")
            else:
                saved.write_bytes(original)
            (stage / name).parent.mkdir(parents=True, exist_ok=True)
            (stage / name).write_bytes(updated)
        for name in pending:
            (stage / name).replace(game / name)
    print(f"Updated {len(pending)} files to v0.2.0. Backups: {backup}")


# Installer ends here
if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("old", "new", "output"):
        cli.add_argument(arg, type=Path)
    generate(**vars(cli.parse_args()))
