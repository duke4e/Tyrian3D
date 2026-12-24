#!/usr/bin/env python3
"""Episode 6 in the game's own formats (docs/plans/2026-10-09-epizoda-6.md), written to
assets/content/episode6: tyrian6.lvl (the levels and the episode's item data), levels6.dat (the
script: shops, levels, texts) and cubetxt6.dat (the data cubes). The game reads them as it reads
episodes 1-5 (src/file.c finds them in the content directory).

usage: tools/content/episode6/build.py

The levels are tools/content/episode6/levels/*.json (made by generate.py: new maps of tile
numbers and events naming enemies by the episode they are from); this brings those enemies into
the episode's item data (enemydata.py: episode 5's, with what other episodes' enemies need) and
writes the binary files. Standard library only: it runs at build time.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import compose  # noqa: E402
import enemydata  # noqa: E402
import story  # noqa: E402
import tyrdata  # noqa: E402
import tyrformat as tf  # noqa: E402
import waves  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "assets", "content", "episode6")
LEVELS_DIR = os.path.join(HERE, "levels")

ENEMY_D1 = {6, 7, 10, 12, 15, 17, 18, 23, 32, 56, 33, 45, 59, 68}
VALUE_FACTOR = 2.5


def stages():
    """The story's stages whose levels are generated."""
    return [st for st in story.STAGES if os.path.exists(os.path.join(LEVELS_DIR, f"{st['level']}.json"))]


def layout():
    """The script's sections: each main stage a shop and its level, a secret or bonus stage only
    its level. Returns (sections: level slug -> its level's section, entries: stage index -> the
    section a game enters it at, the ending's section)."""
    sections, entries = {}, {}
    section = 1
    for i, stage in enumerate(stages()):
        if stage.get("kind") in ("secret", "bonus"):
            entries[i] = sections[stage["level"]] = section
            section += 1
        else:
            entries[i], sections[stage["level"]] = section, section + 1
            section += 2
    return sections, entries, section


def story_text(stage):
    """A stage's message before its level, as the originals give theirs: over a picture (]P, as
    every ]W of theirs; else it showed over the screen before it, the store's old map or the black
    after a level), a warning ("Warning:" first: ]Wy, the alarm) or a story text (]Wn)."""
    lines = stage["warning"]
    kind = "]Wy 01[" if lines[0].startswith("Warning") else "]Wn 03["
    return [f"]P {story.WARNING_PICTURE:03d}[", kind] + lines + ["#"]


def script(levels):
    """levels6.dat: for each main stage a shop section (its cubes, the planet map's one
    destination, the items), then the level's section (a warning before it); a secret stage's level
    after its parent's (only a warp orb leads there), a bonus stage's level after the one before it;
    then the ending. A level goes on to the next stage that is not secret (a secret level to where
    its parent goes)."""
    sections, entries, ending = layout()
    all_stages = stages()

    def following(i):
        for j in range(i + 1, len(all_stages)):
            if all_stages[j].get("kind") != "secret":
                return entries[j]
        return ending

    lines = []
    origin = 4
    number = 0
    previous = []  # the secret cubes a game may bring to the next shop
    for i, (stage, level) in enumerate(zip(all_stages, levels)):
        kind = stage.get("kind", "main")
        section = sections[stage["level"]]
        if kind == "main":
            number += 1
            # The cubes: the stage's own (given), then the secret ones picked up in the level
            # before (counted by the game as they are picked up; shown in this order).
            cubes = stage["cubes"] + previous
            assert len(cubes) <= 4, f"{stage['level']}: more than 4 cubes"
            listed = " ".join(f"{c:03d}" for c in cubes)
            lines += [f"*{section - 1} SECTION - Episode 6 Stage {number} - Selection"]
            if stage["cubes"]:
                lines += [f"]+[ {len(stage['cubes']):02d}"]
            lines += [f"]?[ {len(cubes):02d} {listed}".rstrip(),
                      f"]G[ {origin:02d} 1 {stage['planet']:02d} {section:03d}", "]I["] + stage["shop"]
            if story.SPECIALS.get(stage["level"]):
                lines += [" Spec   " + " ".join(str(k) for k in story.SPECIALS[stage["level"]])]  # (game_menu.c's 10th list)
            lines += [""]
            origin = stage["planet"]
            previous = []
        lines += [f"*{section} SECTION - Episode 6 {'Stage %d' % number if kind == 'main' else kind.title()}"]
        if stage.get("warning"):
            lines += story_text(stage)
        if kind == "secret":
            parent = next(j for j, s in enumerate(all_stages) if s["level"] == stage["parent"])
            assert not all_stages[parent].get("secret"), "a level with a secret level hides no cube"
            after = following(parent)
        else:
            after = following(i)
        if stage.get("kit"):
            lines += ["]k["]  # (the mini-game's weapons for the level, tyrian2.c kit_restore)
        if stage.get("rail"):
            lines += ["]r["]  # (flown on the rail, as Star Fox flies: src/rail.c)
        lines += [tf.level_line(after, level["name"], level["song"], i + 1, bonus=kind != "main"), ""]
        previous += stage.get("secret") or []
    # The ending, then the end of the episode (]Q reads hints after it, as many as E5 has).
    lines += [f"*{ending} SECTION - Episode 6 Ending", "]M 008[", "]P 005[", "]Wn 03["] + story.ENDING + \
             ["#", "]F[", "]Q[", "#"]
    for k in range(9):
        lines += story.HINTS[k % len(story.HINTS)] + ["#"]
    lines += [""]
    return lines


def cubes():
    """cubetxt6.dat."""
    lines = []
    for n, (face, title, header, text) in enumerate(story.CUBES, 1):  # (the stages name them by number)
        lines += [f"*{n:02d} {face:02d}", title, header] + text
    return lines + ["*"]


def tables(maps):
    """Each layer's shape table (128 shape numbers) and its map bytes. Layer 1 has 72 tiles,
    layer 2 71 and an empty one (71), layer 3 70 and empty ones (70, 71)."""
    out = []
    for k, grid in enumerate(maps):
        empty = {0: None, 1: 71, 2: 70}[k]
        shapes = sorted({s for row in grid for s in row if s})
        limit = (72, 71, 70)[k]
        assert len(shapes) <= limit, f"layer {k + 1}: {len(shapes)} tiles (at most {limit})"
        index = {s: i for i, s in enumerate(shapes)}
        # Every entry a real shape number (JE_loadMap sets a tile only for those).
        table = shapes + [shapes[0] if shapes else 1] * (128 - len(shapes))
        raw = bytearray()
        for row in grid:
            for s in row:
                raw.append(index[s] if s else (empty if empty is not None else 0))
        out.append((table, bytes(raw)))
    return out


ITEMS = {}  # episode -> its enemies (tyrdata)


def unseen(episode, number, sheets):
    """Whether what an enemy launches, and what it leaves, are of sheets outside the level's (they
    would fly or lie there unseen: TYRIAN X's middle piece's launches in DIG SITE, whose four sheets
    are all in use)."""
    if episode not in ITEMS:
        ITEMS[episode] = tyrdata.load_items(episode)["enemies"]
    enemies = ITEMS[episode]
    e = enemies[number]
    launched = (e["elaunchtype"] % 1000 if number <= 1000 else e["elaunchtype"]) if e["elaunchfreq"] else 0
    return tuple(0 < other <= tyrdata.ENEMY_NUM and bool(waves.sheets_of(enemies, other) - sheets - {0})
                 for other in (launched, e["eenemydie"]))


def sheet_of(episode, number):
    if episode not in ITEMS:
        ITEMS[episode] = tyrdata.load_items(episode)["enemies"]
    return ITEMS[episode][number]["shapebank"]


def level_entries(level, importer):
    """The level's two entries: its header and events, and its maps."""
    letter = level["shapes"].upper().encode("latin1")
    head = letter + letter + struct.pack("<3H", 1, 1, 1) + struct.pack("<H", 0)
    events = level["events"]
    sheets = set()
    body = struct.pack("<H", len(events))
    for e in events:
        d1 = e["d1"]
        if e["type"] == 5:
            # (the sheets loaded from here on: THE HOARD changes them for each boss)
            sheets = {e["d1"], e["d2"], e["d3"], e["d4"]}
        elif e["type"] == 210:  # (Tyrian3D's: the level's sheets 5-8)
            sheets = sheets | {e["d1"], e["d2"], e["d3"], e["d4"]}
        if e["type"] in waves.SPAWNS and isinstance(e.get("ep"), int) and d1 > 0:
            bank = sheet_of(e["ep"], d1)
            # (the game would crash drawing it, or draw another enemy's pictures: GLACIER's escorts, 2026-12-21)
            assert bank in sheets | {0, 21, 26}, \
                f"{level['name']}: enemy {d1} of episode {e['ep']} at {e['t']} is of sheet {bank}, not loaded ({sorted(sheets)})"
        if e["type"] == 214 and d1 > 0:  # (Tyrian3D's: what a link's enemies launch, episode 7's)
            assert sheet_of(e["ep"], d1) in sheets | {21, 26}, \
                f"{level['name']}: enemy {d1} of episode {e['ep']}, launched at {e['t']}, is of a sheet not loaded ({sorted(sheets)})"
            d1 = importer.launched(e["ep"], d1, e["hp"], tuple(e["move"]), tuple(e["accel"]))
        elif e["type"] == 12 and "ep" in e:
            d1 = importer.enemy_block(e["ep"], d1)
        elif e["type"] in waves.SPAWNS and "ep" in e and e.get("worth"):
            # (a boss's part that left a data cube in its original: worth credits here, compose.place)
            d1 = importer.custom(e["ep"], d1, e["worth"], *unseen(e["ep"], d1, sheets))
        elif (e["type"] in waves.SPAWNS and "ep" in e and isinstance(e["ep"], int) and d1 > 0
              and any(unseen(e["ep"], d1, sheets))):  # (episode 7's own, "gbc" and "boss": its importer's)
            d1 = importer.unseen_left_out(e["ep"], d1, *unseen(e["ep"], d1, sheets))
        elif e["type"] in ENEMY_D1 and "ep" in e:
            d1 = importer.enemy(e["ep"], d1)
        body += struct.pack("<HBhhbbbB", e["t"], e["type"], d1, e["d2"], e["d3"], e["d5"], e["d6"], e["d4"])
    maps = b""
    raws = b""
    for table, raw in tables(level["maps"]):
        maps += struct.pack(">128H", *table)
        raws += raw
    return [head + body, maps + raws]


PLAIN_GUN = 115  # (episode 5's plain aimed shot, 2 damage, which stays that in episode 6's item data: main)


def main():
    os.makedirs(OUT, exist_ok=True)
    levels = [json.load(open(os.path.join(LEVELS_DIR, f"{st['level']}.json"))) for st in stages()]
    for level in levels:
        level["events"] = compose.expand(level)
        if "fire" in level:  # (its enemies that never fire do: tyrian2.c arm_quiet; sting: percent more its shots do)
            f = level["fire"]
            level["events"].insert(0, dict(t=0, type=213, d1=f.get("nth", 1), d2=f.get("apart", 0), d3=f.get("pace", 0), d5=0,
                                           d6=f.get("sting", 0), d4=PLAIN_GUN if "nth" in f else 0))
    sections = layout()[0]
    # Episode 5's enemies the levels use as they are keep their weapons; the others' weapons may go
    # to enemies brought in from other episodes.
    probe = enemydata.Importer()
    kept = set()
    for level in levels:
        for e in level["events"]:
            if e["type"] in ENEMY_D1 and "ep" in e and e["d1"] > 0:
                for k in range(4 if e["type"] == 12 else 1):
                    if e["ep"] == 5 or probe._same_enemy(e["ep"], e["d1"] + k):
                        kept.add(e["d1"] + k)
    importer = enemydata.Importer(kept)
    # A warp orb takes the game to its secret level's section (its value: 10000 + the section).
    for level in levels:
        for e in level["events"]:
            if e.get("warp"):
                assert e["warp"] in sections, f"{level['name']}: no secret level {e['warp']}"
                e["d1"] = importer.custom(e.pop("ep"), e["d1"], value=10000 + sections[e.pop("warp")])
            elif e.get("value"):
                # (a pickup that gives a special weapon: compose.courier_events)
                e["d1"] = importer.custom(e.pop("ep"), e["d1"], value=e.pop("value"))
    entries = []
    for level in levels:
        entries += level_entries(level, importer)
    # Episode 6 pays better: enemies worth more credits (the user, 2026-10-09: levels gave too
    # few), on top of the coins and gems its waves leave (compose.py).
    importer.scale_values(VALUE_FACTOR)
    at = importer.weapons[PLAIN_GUN]
    gun = importer.data[at:at + enemydata.WEAPON_SIZE]
    assert (gun[3], gun[9] > 0, gun[10]) == (1, True, 2), "the plain gun of the levels' \"fire\" was given to another enemy"
    entries.append(bytes(importer.data))
    tf.write_level_file(os.path.join(OUT, "tyrian6.lvl"), entries)
    tf.write_strings(os.path.join(OUT, "levels6.dat"), script(levels))
    tf.write_strings(os.path.join(OUT, "cubetxt6.dat"), cubes())
    print(f"{OUT}: {len(levels)} levels, {len(importer.enemy_map)} enemies and {len(importer.weapon_map)} weapons "
          f"brought in" + (f", {type(importer).full} as episode 5's most like them (no slot left)" if type(importer).full else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
