"""Check a portable release against a clean extraction and its source project."""

from collections import Counter
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import zlib

from build_game import build
from patch import HINT, README
import rvdata2

source, project, package = map(Path, sys.argv[1:])
with TemporaryDirectory() as tmp, ZipFile(source, metadata_encoding="cp932") as archive:
    archive.extractall(tmp)
    game = Path(tmp) / "RJ259845"
    out = Path(tmp) / "expected"
    build(game, project, out)
    save = game / "Save01.rvdata2"
    save.write_bytes(b"keep this save")
    originals = {p: p.read_bytes() for p in game.rglob("*") if p.is_file()}
    subprocess.run(["7z", "x", "-aoa", str(package), "-o" + str(game)], check=True)
    assert all(p.read_bytes() == data for p, data in originals.items())
    additions = {p.relative_to(game) for p in game.rglob("*") if p.is_file() and p not in originals}
    expected = {p.relative_to(out): p for folder in ("Data", "Graphics")
                for p in (out / folder).rglob("*") if p.is_file()}
    for ext in ("exe", "ini"):
        expected[Path("English." + ext)] = game / ("Game." + ext)
    expected[Path("rhw_scaler.dll")] = out / "rhw_scaler.dll"
    for doc in (HINT, README):
        expected[Path("English " + Path(doc).name)] = out / Path(doc).name
    assert additions == set(expected)
    for dest, src in expected.items():
        data = src.read_bytes()
        if dest.suffix == ".txt":
            data = data.replace(b"Open Game.exe", b"Open English.exe")
        assert (game / dest).read_bytes() == data, dest
    readme = (game / "English read_me.txt").read_text("utf-8-sig")
    assert "Open English.exe" in readme
    credits = archive.read(README).decode("cp932").split("■Credits", 1)[1]
    assert readme.split("Credits", 1)[1] == credits.replace("\r\n", "\n")
    assert "イニミニマニモ？" in readme and "English.exe" in readme
    assert "Press Enter" in readme and "Press Esc" in readme
    assert "Options.ini" in readme
    assert "Title Screen" in readme
    assert "necklaces" in (out / Path(HINT).name).read_text("utf-8-sig")

    def strings(name):
        root = rvdata2.loads((game / name).read_bytes())
        nodes = list(rvdata2.iter_strings(root))
        values = Counter(node.data.decode("utf-8") for node in nodes)
        return len(nodes), values

    original_note_root = rvdata2.loads((project / "Data/Map003.rvdata2").read_bytes())
    old_note_count = len(list(rvdata2.iter_strings(original_note_root)))
    new_note_count, note = strings("Data/Map003.rvdata2")
    assert new_note_count == old_note_count - 1
    for line in (
        "Dear Red Hood,",
        "It’s going to rain all night, so stay inside!",
        "The Big Bad Wolf is prowling around outside.",
        "Be a good girl and look after the house",
        "until I get back.",
        "Whatever you do, stay out of the basement.",
        "—Grandmother",
    ):
        assert note[line] == 1, line
    for line in (
        "To Red Hood",
        "It'll be raining all night long tonight, ",
        "so no going out! ",
        "The Big Bad Wolf is prowling outside.",
        "Be a good girl and watch the house",
        "until grandma returns.",
        "And don't go into the basement no matter what.",
    ):
        assert line not in note, line

    _, system = strings("Data/System.rvdata2")
    assert system["Armor"] == 1 and "Armors" not in system
    assert system["Title Screen"] == 1 and "To Title" not in system

    _, skills = strings("Data/Skills.rvdata2")
    assert skills["Give Up"] == 1 and "Give up." not in skills

    _, map002 = strings("Data/Map002.rvdata2")
    assert map002["In no time, Red Hood was surrounded by spiders,"] == 1
    assert map002["The fishman’s seed poured deep into her throat."] == 1
    assert "In not time Red Hood was surrounded by spiders," not in map002

    scripts = rvdata2.loads((game / "Data/Scripts.rvdata2").read_bytes())
    orig_scripts = rvdata2.loads((project / "Data/Scripts.rvdata2").read_bytes())
    assert len(scripts.children) == len(orig_scripts.children) + 1
    vocab = None
    options_script = None
    titles = []
    for entry in scripts.children:
        nodes = list(rvdata2.iter_strings(entry))
        if len(nodes) >= 3:
            title = nodes[1].data.decode("utf-8", "replace")
            titles.append(title)
            if title == "Vocab":
                vocab = zlib.decompress(nodes[2].data).decode("utf-8")
            elif title == "Options":
                options_script = zlib.decompress(nodes[2].data).decode("utf-8")
    assert vocab is not None
    assert options_script is not None
    assert titles[-2:] == ["Options", "Main"]
    for token in ("module RHWOptions", "class Scene_Options", "Options.ini", "PRESET_WASD"):
        assert token in options_script, token
    assert 'ExpNext         = "To Next %s"' in vocab
    assert 'DebuffAdd       = "%s\'s %s went down!"' in vocab
    assert 'PlayerPosError  = "Player starting position is not set."' in vocab
    assert 'EventOverflow   = "Common event calls exceeded the limit."' in vocab
    assert 'ExpNext         = "To next %s"' not in vocab
    assert 'def self.formation;   "Formation";' in vocab
    for verb in ("recovered", "gained", "lost", "was drained of"):
        assert vocab.count(f'"%1$s {verb} %3$s %2$s!"') == 2, verb
    assert "wend down!" not in vocab
    assert "プレイヤーの初期位置" not in vocab

    print(f"Verified {len(additions)} additions, {len(originals)-1} originals and one save.")
