"""ASTEROID?'s seeker mine (sheet P sprite 171 and its frames 190 209 228 247 266 285, 1x1: 12 x 14 pixels; enemy 199,
armour 2), new (2026-10-22, round 37: it had no model; the game drew its pixelated stand-in). models.cfg: model
seeker_mine enemies/seeker_mine.glb and model seeker_mine_190 / _209 / _228 / _247 / _266 / _285; sprite p 171
seeker_mine yaw=0 glow=6:0.15:116; frame p 190 seeker_mine_190 ... frame p 285 seeker_mine_285.

Where it comes from (the enemy data, tools/content/tyrdata.py; ASTEROID?'s events, tools/content/tyrevents.py): the
small blocks with lids (P 279, enemy 198: polish_block_parts.py) launch it (their launch type, 199) once the events have
opened their lids and given them a launch frequency (t200-220 and t1096: event 24 opens the lids, event 31 sets
launchfreq 40, then 1 and 10): it rises from the block's well (the block's frames 237 and 239 show its cross glowing in
the well) onto ground 2 (slots 75-99, drawn on the ground layer) and homes on the player (xaccel and yaccel 94, xrev and
yrev 5). It animates always (171 190 209 228 247 266 285 266 ... 190: the cross heats from dark red to white and back);
no other enemy shows these sprites (catalog.json and launched.txt miss it: its launcher's frequency comes from the
events); no twin (no other sprite is these pixels moved, mirrored or recoloured).

As the sprite draws it (columns and rows of the 12 x 14 sprite): a grey ball (columns 2-10, rows 3-11, ramp 0's 0x04-0x0a,
lit at its upper right, darker below and at its left) in a dark outline (0x20), two little studs on its top (row 3:
columns 4-5 and 8), a small plus-shaped lamp in its middle (column 6, row 7: arms a pixel wide, three long) dark red in
171 (0x70 round a 0x71 heart) heating through 190 (0x73 0x75), 209 (0x75 0x77), 228 (0x77 0x79), 247 (0x79 0x7b), 266
(0x7b 0x7d) to 285 (0x7d 0x7f), the ball round it lit more and more (0x0b-0x0e in 285).

Built as such a mine for the game's camera: a ball lofted from explicit rings (BALL: centre and radius), grey steel in
three shades by how the game's sun lights it, a little emission in its lighter grey (balls read near black from the
slanted camera); the lamp a plus-shaped inset glass standing a little out of the ball where the camera sees the
sprite's lamp (the ball's point along the camera's line of sight from its middle: VIEW_TILT), in a dark bezel; two studs
on its far rim. The frames are the same mesh with the lamp's glass and heart in their colours and glows (0.12 to 0.65:
FRAMES) and, in the hotter ones, the ball round the lamp painted lighter (WARM). Centred in height: the game draws it
at ground 2's height (the ground enemies' layer).

2026-12-22, the model critic's mark (5.1: a grey ball with a cross painted on it): the ball is turned about the camera's
line of sight: a dish sunk into its front with a bright lip (DISH), the plus-shaped lamp standing on the dish's floor
with a brighter bead in it (lamp()), a dark groove round the front shell (GROOVE_*), a darker back shell and eight blunt
studs behind it (studs(): the sprite's two pixels over its top edge). All seven frames. polish_block_parts.py builds the
mine in its block's well with build_mine(): its models show this one once they are exported again.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; the origin is the
sprite's middle (column c's left edge x = c - 6, row r's top edge y = 7 - r).

Replaces nothing (new). Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (its
outline as the camera sees it against its sprite), --preview <prefix>, --only <model,...>.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_asteroid_kit as ak  # noqa: E402

BALL = ((0.5, -0.5, 0.0), 4.45)          # its middle (x, y, z) and radius (columns 2-10, rows 3-11)
VIEW = Vector((0.0, -math.sin(math.radians(20.0)), math.cos(math.radians(20.0))))
LAMP_ARM, LAMP_W = 1.5, 0.4              # the lamp's arms: from its middle to their ends, half their width
# Its section from the lamp's dish out, round the camera's line of sight: (out from that line, along it from the ball's
# middle, part): the dish's floor and wall, its lip, the front shell, a groove, the back shell (followed by an arc).
DISH = [(1.72, 3.0, "bezel"), (1.95, 3.86, "lip"), (2.12, 4.06, "lip"), (2.4, 4.02, "lip"), (2.62, 3.62, "shell")]
SHELL_FROM, GROOVE_AT, GROOVE_HALF, GROOVE_DEEP = 36.0, 58.0, 2.6, 0.42    # (degrees from that line; pixels)
STUDS, STUD_AT, STUD_R, STUD_UP = 8, 75.0, 0.6, 0.5    # the studs behind the groove: how many, where, their size
# The frames: sprite, the lamp's glass and heart (palette index, emission), how far the ball round it is lit.
FRAMES = [(171, (0x72, 0.3), (0x74, 0.45), 0.0), (190, (0x74, 0.36), (0x76, 0.5), 0.0),
          (209, (0x76, 0.42), (0x78, 0.52), 0.0), (228, (0x78, 0.46), (0x79, 0.55), 0.6),
          (247, (0x79, 0.42), (0x7b, 0.52), 1.2), (266, (0x7b, 0.5), (0x7d, 0.58), 1.8),
          (285, (0x7d, 0.56), (0x7f, 0.65), 2.4)]
WARM = 2.9                               # the lit ring round the lamp's radius (on the ball, as the camera sees it)


def model_name(sprite):
    return "seeker_mine" if sprite == 171 else "seeker_mine_%d" % sprite


def materials(frame):
    sprite, glass, heart, warm = frame
    m = {"steel_d": ak.pal("mine_steel_d", 0x07, 0.4, 0.36, 0.14, 0x08),
         "steel": ak.pal("mine_steel", 0x0a, 0.35, 0.34, 0.18, 0x09),
         "steel_l": ak.pal("mine_steel_l", 0x0c, 0.4, 0.3, 0.18, 0x0a),
         "bezel": ak.pal("mine_bezel", 0x02, 0.3, 0.55),
         "stud": ak.pal("mine_stud", 0x0a, 0.5, 0.35, 0.14, 0x09),
         "glass": ak.pal("mine_glass_%x" % glass[0], glass[0], 0.0, 0.25, glass[1]),
         "heart": ak.pal("mine_heart_%x" % heart[0], heart[0], 0.0, 0.2, heart[1])}
    if warm:
        m["warm"] = ak.pal("mine_warm_%d" % sprite, 0x0c if warm < 1.5 else 0x0d, 0.3, 0.3, 0.16 + 0.06 * warm, 0x0d)
    return m


def view_frame():
    """The camera's line of sight and the two directions across it."""
    side = Vector((1.0, 0.0, 0.0))
    return VIEW, side, VIEW.cross(side).normalized()


def ball_mesh(name, m, frame):
    """The ball, turned about the camera's line of sight: the lamp's dish sunk into it, its bright lip, the front shell,
    the groove round it and the darker back shell (in the hot frames the lip and the shell round it are lit)."""
    centre, r = Vector(BALL[0]), BALL[1]
    axis, side, up = view_frame()
    stations = list(DISH)
    for i in range(3):
        p = math.radians(SHELL_FROM + (GROOVE_AT - GROOVE_HALF - SHELL_FROM) * i / 2)
        stations.append((r * math.sin(p), r * math.cos(p), "shell" if i < 2 else "groove"))
    for p, rr, part in ((GROOVE_AT - 1.3, r - GROOVE_DEEP, "groove"), (GROOVE_AT + 1.3, r - GROOVE_DEEP, "groove"),
                        (GROOVE_AT + GROOVE_HALF, r, "back"), (74.0, r, "back"), (90.0, r, "back"),
                        (112.0, r, "back"), (140.0, r, "back")):
        stations.append((rr * math.sin(math.radians(p)), rr * math.cos(math.radians(p)), part))
    around = 28
    rings = [[centre + axis * h + (side * math.cos(2 * math.pi * j / around) + up * math.sin(2 * math.pi * j / around)) * o
              for j in range(around)] for o, h, _ in stations]
    obj = k.loft(name, rings[::-1], m["steel"], start_point=centre - axis * r,
                 end_point=centre + axis * stations[0][1])
    k.smooth(obj, 38)
    warm = frame[3]

    def pick(c, n):
        p = c - centre
        h = p.dot(axis)
        out = (p - axis * h).length
        part = "back"
        if h > 0:
            at = math.degrees(math.atan2(out, h))       # (by its angle: the groove's floor lies nearer the axis than its edge)
            if abs(at - GROOVE_AT) < GROOVE_HALF * 0.9:
                part = "groove"
            elif at > GROOVE_AT:
                part = "back"
            elif at > SHELL_FROM:
                part = "shell"
            else:
                part = "bezel" if out < DISH[0][0] else [q for o, z, q in stations if z > 0.5 and o <= out + 0.02][-1]
        if part == "bezel":
            return m["bezel"]
        if warm and h > 0 and out < WARM + 0.25 * warm:
            return m["warm"]
        return {"lip": m["steel_l"], "shell": m["steel"], "groove": m["bezel"], "back": m["steel_d"]}[part]
    mk.paint(obj, pick)
    return obj


def lamp(m):
    """The plus-shaped lamp standing on the dish's floor, below the lip, a brighter bead in its middle."""
    centre, r = Vector(BALL[0]), BALL[1]
    axis, side, up = view_frame()
    floor = DISH[0][1]
    parts = []
    for name, arm, w, top, mat in (("lamp_glass", LAMP_ARM, LAMP_W, floor + 0.62, m["glass"]),
                                   ("lamp_heart", LAMP_W * 1.25, LAMP_W * 0.6, floor + 0.86, m["heart"])):
        plus = [(w, w), (w, arm), (-w, arm), (-w, w), (-arm, w), (-arm, -w), (-w, -w), (-w, -arm), (w, -arm),
                (w, -w), (arm, -w), (arm, w)]
        parts.append(ak.section_loft(name, [[centre + side * u * f + up * v * f + axis * h for u, v in plus]
                                            for h, f in ((floor - 0.2, 1.0), (top - 0.18, 1.0), (top, 0.84))], mat))
    return parts


def studs(m):
    """The studs round the ball behind the groove (two of them stand on the sprite's top edge): short blunt horns."""
    centre, r = Vector(BALL[0]), BALL[1]
    axis, side, up = view_frame()
    out = []
    for i in range(STUDS):
        a = 2 * math.pi * (i + 0.5) / STUDS
        p = math.radians(STUD_AT)
        d = (axis * math.cos(p) + (side * math.cos(a) + up * math.sin(a)) * math.sin(p)).normalized()
        u = d.cross(axis).normalized()
        v = d.cross(u).normalized()
        rings = [[centre + d * (r + h) + (u * math.cos(2 * math.pi * j / 8) + v * math.sin(2 * math.pi * j / 8)) * s
                  for j in range(8)] for h, s in ((-0.15, STUD_R), (STUD_UP - 0.18, STUD_R * 0.8), (STUD_UP, STUD_R * 0.5))]
        stud = k.loft("stud%d" % i, rings, m["stud"], cap_start=False, end_point=centre + d * (r + STUD_UP + 0.04))
        out.append(k.smooth(stud, 50))
    return out


def build_mine(frame, prefix="mine"):
    """The mine's parts for a frame (used by polish_block_parts.py for the mine rising in the block's well too)."""
    m = materials(frame)
    return [ball_mesh(prefix + "_ball", m, frame)] + lamp(m) + studs(m)


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    for frame in FRAMES:
        name = model_name(frame[0])
        if only and name not in only:
            continue
        k.reset()
        bpy.context.scene.view_settings.view_transform = "Standard"
        parts = build_mine(frame)
        mask = None
        if "check" in options:
            mask = k.sprite_mask(os.path.join(options["check"], "enemy_P.png"), frame[0], large=False)
        ak.finish(name, parts, (0.0, 0.0), out, options, mask, size=(12, 14), world=True, ground=False,
                  label="%s (P %d) as the camera sees it" % (name, frame[0]))


if __name__ == "__main__":
    build()
