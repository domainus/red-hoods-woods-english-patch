"""Compare all loose tables with the original RJ259845 data."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import localize
import rvdata2

source = Path(sys.argv[1])
catalog = json.loads(Path(__file__).with_name("english.json").read_text("utf-8"))
assert "Map002" in catalog and "Map030" in catalog
assert any(
    row["source"] == "In not time Red Hood was surrounded by spiders,"
    and row["english"] == "In no time, Red Hood was surrounded by spiders,"
    and row["count"] == 1
    for row in catalog["Map002"]
)
assert any(
    row["source"] == "Fishman sperm poured deep into Red Hood's throat."
    and row["english"] == "The fishman’s seed poured deep into her throat."
    and row["count"] == 1
    for row in catalog["Map002"]
)
total = 0
with TemporaryDirectory() as tmp:
    output = Path(tmp) / "Data"
    localize.build(source, output)
    assert {p.stem for p in output.iterdir()} == set(catalog)
    for name, rows in catalog.items():
        filename = name + ".rvdata2"
        original = (source / filename).read_bytes()
        result = rvdata2.loads((output / filename).read_bytes())
        expected = {r["source"].encode(): r["english"].encode() for r in rows}
        assert sum(row["count"] * (row["english"].count("“") - row["english"].count("”"))
                   for row in rows) == 0, name
        changed = 0
        for before, after in zip(rvdata2.iter_strings(rvdata2.loads(original)),
                                 rvdata2.iter_strings(result), strict=True):
            assert after.data == expected.get(before.data, before.data), name
            changed += before.data != after.data
            after.data = before.data
        assert changed == sum(row["count"] for row in rows), name
        assert rvdata2.dumps(result) == original, name
        total += changed
    for change in ({"english": "Missing actor name"}, {"count": 1}):
        row = catalog["Map006"][0] | change
        try:
            localize.translate((source / "Map006.rvdata2").read_bytes(), [row])
        except ValueError:
            continue
        raise AssertionError(change)
print(f"Verified {total} edits across {len(catalog)} tables and both rejection cases.")
