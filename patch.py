"""English text edits for the RJ259845 loose VX Ace project."""

from pathlib import Path

import rvdata2

README = "RJ259845/read_me.txt"
HINT = "RJ259845/For those who want to advance quickly.txt"

OLD_SIGNATURE = "\u3000" * 18 + "   -Grandmother"

NOTE_EDITS = [
    ("To Red Hood", "Dear Red Hood,"),
    (
        "It'll be raining all night long tonight, ",
        "It’s going to rain all night, so stay inside!",
    ),
    (
        "The Big Bad Wolf is prowling outside.",
        "The Big Bad Wolf is prowling around outside.",
    ),
    ("Be a good girl and watch the house", "Be a good girl and look after the house"),
    ("until grandma returns.", "until I get back."),
    (
        "And don't go into the basement no matter what.",
        "Whatever you do, stay out of the basement.",
    ),
    (OLD_SIGNATURE, "—Grandmother"),
]

# The engine supplies battler, stat, amount. English puts the amount first.
VOCAB_EDITS = [
    ('def self.formation;   command(8);', 'def self.formation;   "Formation";'),
    ('"Possession"', '"Owned"'),
    ('"%s took initiative!"', '"%s took the initiative!"'),
    ('"%s starts running away!"', '"%s tried to escape!"'),
    ('"But the escape path was blocked!"', '"But the way was blocked!"'),
    ('"%s Gold found!"', '"Found %s gold!"'),
    ('"%s was dealt %s damage!"', '"%s took %s damage!"'),
    ('"%s negated the magic!"', '"%s reflected the spell!"'),
    ('"Drained %s %s from %s!"', '"%1$s was drained of %3$s %2$s!"'),
    ('"%s was drained of %s %s!"', '"%1$s was drained of %3$s %2$s!"'),
    *[
        (f'{side}{kind:<10} = "%s {verb} %s %s!"',
         f'{side}{kind:<10} = "%1$s {verb} %3$s %2$s!"')
        for side in ("Enemy", "Actor")
        for kind, verb in (("Recovery", "recovered"), ("Gain", "gained"), ("Loss", "lost"))
    ],
    ('ExpNext         = "To next %s"', 'ExpNext         = "To Next %s"'),
    ('DebuffAdd       = "%s\'s %s wend down!"', 'DebuffAdd       = "%s\'s %s went down!"'),
    (
        'PlayerPosError  = "プレイヤーの初期位置が設定されていません。"',
        'PlayerPosError  = "Player starting position is not set."',
    ),
    (
        'EventOverflow   = "コモンイベントの呼び出しが上限を超えました。"',
        'EventOverflow   = "Common event calls exceeded the limit."',
    ),
]


def _find_string_path(node, needle, path=()):
    path = path + (node,)
    if isinstance(node, rvdata2.String):
        return path if node.data == needle else None
    if isinstance(node, (rvdata2.Seq, rvdata2.Wrapped)):
        for child in node.children:
            found = _find_string_path(child, needle, path)
            if found is not None:
                return found
    return None


def patch_map(data):
    """Apply the table note rewrite and remove the superseded extra line."""
    data = rvdata2.replace_strings(data, NOTE_EDITS)
    root = rvdata2.loads(data)
    path = _find_string_path(root, b"so no going out! ")
    if path is None:
        raise ValueError("Could not find the superseded table note line")
    index = len(path) - 2
    while index >= 0 and not isinstance(path[index], rvdata2.Seq):
        index -= 1
    params = path[index]
    command = path[index - 1]
    commands = path[index - 2]
    if not (
        params.tag == "["
        and isinstance(commands, rvdata2.Seq)
        and commands.tag == "["
        and command in commands.children
    ):
        raise ValueError("Unexpected table note command structure")
    commands.children.remove(command)
    return rvdata2.dumps(root)


def patch_scripts(data):
    data = rvdata2.replace_script(data, "Vocab", VOCAB_EDITS)
    options_code = Path(__file__).with_name("options.rb").read_text("utf-8")
    return rvdata2.insert_script(data, "Main", "Options", options_code)


def revise(name, data):
    if name == HINT:
        text = (
            "Examine the crack in the basement several times.\n\n"
            "You’ll find three necklaces. One doubles the experience you earn, "
            "one doubles the gold you earn, and one doubles the chance of an item drop.\n"
        )
    else:
        original = data.decode("cp932").replace("\r\n", "\n")
        creator = original.split("■Created by: circle ", 1)[1].splitlines()[0]
        credits = original.split("■Credits", 1)[1]
        text = f"""Thank you for buying Red Hood’s Woods!

This is my first game. I’m a little nervous about how it turned out,
but I hope you enjoy it all the way to the end!

Created by the group {creator}

Getting started

The original release lists Windows XP through Windows 8 as supported.
The game was made with RPG Maker VX Ace by Enterbrain. It requires
the RPG Maker VX Ace Run Time Package (RTP).

1. Install the RPG Maker VX Ace RTP if you don’t already have it.
   https://www.rpgmakerweb.com/download/additional/run-time-packages
2. Extract the game to a folder of your choice.
3. Open Game.exe in the extracted folder.

Start a new game. Saves from the trial version are incompatible with
the full game and may cause problems even if they appear to load.

Keyboard controls

Use the arrow keys to move or select a command.
Press Enter to examine an object, confirm a choice, or advance text.
Press Esc to open the menu or go back one step.
Press F11 anytime to toggle Windowed Fullscreen.
Open Options from the title screen or pause menu to adjust graphics,
audio volumes, rebindable keys, and gameplay settings (saved in Options.ini).

To save, open the menu and choose Save. Formation is unavailable
when Red Hood is alone.
To leave the game, choose Quit, then Quit again. Choose Title Screen
instead if you want to return to the title screen.

Important information

This game is for adults only. Do not play if you are below the age
of majority in your country.

This is a work of fiction. Any resemblance to actual people, living
or dead, or to real events is coincidental.

You may not copy, reproduce, distribute, or publish this work without
the author's permission.

Credits{credits}"""
    return text.replace("\n", "\r\n").encode("utf-8-sig")
