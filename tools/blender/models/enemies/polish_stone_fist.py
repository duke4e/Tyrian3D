"""BRAINIAC's stone fists (sheet 5 sprites 81 and 83, 2x2: a 21 x 21 stone lying on the cell's diagonal; ground layer;
enemies 527 (81) and 526 (83) of episode 4, seven and twelve of them in BRAINIAC; one frame each, not animated, no
damaged look (dgr 0), armour 20), polished (2026-10-22; they replace wave3_l.py's stone_fist(), a lumpy body over the
sprite's outline collapsed into a few hundred flat facets). models.cfg: model stone_fist / stone_fist_r
enemies/stone_fist.glb, enemies/stone_fist_r.glb and sprite 5 81 stone_fist yaw=0, sprite 5 83 stone_fist_r yaw=0
(the lines as they are: the game centres them in height on the ground enemies' layer, lifting them clear of the
floor).

Two objects, not one of two pieces: 83 is 81 mirrored exactly (column c of the cell is column 23 - c, every palette
index equal), and the levels never put them side by side. Each is an enemy of its own that the level throws in from a
side of the screen, low down (BRAINIAC's event 17, "ground enemy at the bottom": y 190 - 60 or - 90, at 1, 1901, 2001,
2201 to 2401...: 527 (81) at x 300, past the screen's right edge, 526 (83) at x 0, its left edge, each with a link of
its own; 2201, 2251 send 526 alone, 2301 and 2351 two 526 and one 527): 81 flies up the screen and to the left (its
data's move -3, -4), 83 up and to the right (3, -4), slowed by event 20 twenty ticks later, firing for four ticks at
fifty (event 31), sped up again at sixty. They lead with their big end (81's at the upper left, 83's at the upper
right), as fists punch; yaw=0 keeps them so. No other enemy, launched ones included, shows 81 or 83, and they are no
other sprite's pixels turned or in other ramps. Episode 6 takes only BRAINIAC's top layer (GRAVITRON) and its boss
(COLLECTOR): no fist.

As the sprite and its 4x upscale draw 81 (columns and rows of the 24 x 28 cell; greys of ramp 0, a dark red outline
0x70): a fist of faceted grey stone on the diagonal from the upper left (columns 2-18 of rows 2-12) to the lower right
(columns 14-22 of rows 14-22): its big end the knuckles, their top a broad lit face (0x09-0x0e, brightest at columns
10-11 of rows 7-8) under a lit brow along the top edge, their left side dark (0x03-0x05), parted from the top by a
crease (columns 4-6 of rows 6-10, on to columns 9-11 of row 13); at the right a dark notch with a small lit knob in it
(columns 17-21 of rows 9-14: the thumb); under the knuckles, from the crease's end, the middle lump (columns 10-17 of
rows 12-17, mid greys) parted from the dark lower left (by a crease down column 9) and from the bottom strip (the
crease along row 17 to column 12 and down to the bottom edge at column 14); the heel at the lower right (columns
14-22 of rows 14-22), rounded, parted from the thumb by a crease in from the right edge at row 14.

Until 2026-12-19 it was built as the asteroids' grey rock is (polish_asteroids.py's machinery, as
polish_sky_rocks.py's fist of five lumps, D 43): each lump a convex block over its part of the outline (its walls rising steeply from the floor and curving in,
roof planes leaning towards the light where the sprite lights it, a rounded cap of large facets on the heel and the
middle lump, a few chips), the blocks joined, the creases cut in as V-shaped grooves of dark stone (0x04), the
hairlines finer (0x06), the thumb's knob laid on; the faces the game's camera sees retriangulated evenly and
weathered by smooth noise. Greys are the sprite's own indices (ramp 0: the knuckles 0x0b, the heel 0x0a, the knob
0x0b, the middle 0x07, the thumb's notch 0x05, the dark left side and the bottom 0x04), matte stone; the dark red
outline is the sprite's edge against the floor, not modelled. 83's model is 81's mirrored (x -> -x).

A FIST, NOT A BOULDER (2026-12-19, the critic's finding on rules 377-378: "a cracked egg-shaped boulder, pointed at
both ends; the sprite is a fist: a square block of knuckles with a narrower rounded wrist behind it ... Nothing tells
the model from an asteroid"). The asteroids' machinery (lumps over the outline, parted by cracks, chipped) made an
asteroid of it. Built again as a carved stone fist, lying palm down on the sprite's diagonal and punching to the upper
left, in a frame of its own (X to the fist's right, Y the way it punches, turned 45 degrees and set on the sprite's
diagonal):

- the hand: a squared block (12.9 wide, 11.8 long, 7.7 high, its back a low ridged roof falling a little to the
  wrist, its front a shallow chevron under the knuckles), its edges bevelled: the sprite's broad lit face;
- four fingers across its front, each a rounded bar of its own bent down from its knuckle (the knuckles stand 0.2-0.9
  over the back of the hand, the middle finger's highest and foremost, the little finger's lowest and 1.6 further
  back), falling forward to their ends, which are cut along the sprite's upper left corner (the row and the column
  where its outline turns; the middle fingers' ends blunt), shallow grooves between them (0.55 wide, 0.3 deep, 0x06)
  from behind the knuckles on through their ends;
- the thumb along its right side behind the knuckles (the sprite's dark notch, columns 17-21 of rows 9-14), a
  rounded bar lower than the hand (5.9), its knuckle a low boss (0x0b): the notch's small lit knob;
- behind it the wrist: a round stub (9.4-9.8 wide where the hand is 12.9, 6.2 high where it is 7.2), rounded at its
  end.

Stone as before: the sprite's greys (the hand and its fingers 0x0a, the wrist 0x09, the thumb 0x08), matte, the faces
the camera sees retriangulated and weathered (polish_asteroids.roughen, 0.12), mottled a shade lighter and darker in
small patches (polish_asteroids.mottle); no cracks, no chips. The silhouette's overlap with the sprite's is 0.83: the
model leaves out the sprite's dark red rim and the near-black strip along the wrist's lower left (its shadow side,
shades 0x01-0x04), which drew the wrist as wide as the hand. On the board (export/critic/fixes/rocks, page 371) it
reads as a fist at once; one round.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; origin at the
sprite's centre (pixel 12, 14). Flat underneath, 8.5 pixels high.

Replaces wave3_l.py's stone_fist() (its section "# --- 5 81, 5 83: BRAINIAC's stone fists": stone_fist() and the
model("stone_fist", 81) and model("stone_fist_r", 83) registrations, and the stone_fist, stone_fist_r line of its
docstring) and wave3_l_art.py's FIST (read only by stone_fist()): remove them so that they don't overwrite these
models.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <dir with enemy_5.png> (each model's
silhouette against its sprite), --preview <prefix> (top and 3/4 views), --only <name,...>.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_asteroids as pa  # noqa: E402
import polish_asteroid_lumpy as lumpy  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402

NAME, SPRITE, MIRROR_NAME, MIRROR_SPRITE = "stone_fist", 81, "stone_fist_r", 83
ROUGHNESS, METALLIC = 0.6, 0.04

# The fist's own frame: X to its right (up and right on the screen), Y the way it punches (up and left), Z up; its
# origin on the sprite's diagonal, at pixel corner (12.5, 12.5).
ORIGIN = Vector((0.5, 1.5, 0.0))
PLACE = Matrix.Translation(ORIGIN) @ Matrix.Rotation(math.radians(45.0), 4, "Z")
LEAN = 0.07                      # how much the blocks' walls lean in per unit of height
APEX = 14.1                      # where the fingers' ends meet: the sprite's upper left corner (X + Y, Y - X <= APEX)
NOSE = 12.6                      # the middle fingers' blunt ends (Y)
HAND = (-6.7, 6.2)               # the hand's sides (X)
FRONT = (6.6, 1.0, 0.3)          # the hand's front under the knuckles: Y <= FRONT[0] - FRONT[2] * |X - FRONT[1]|
# The fingers, the little one first: (from X, to X, its knuckle's Y, its knuckle's height).
FINGERS = [(-6.7, -3.5, 5.0, 7.9), (-3.5, -0.3, 6.4, 8.3), (-0.3, 2.9, 6.6, 8.6), (2.9, 6.2, 5.4, 8.4)]
GROOVE = (0.55, 0.3)             # the grooves between the fingers: width, depth
SHADES = {"hand": 0x0a, "finger": 0x0a, "thumb": 0x08, "knob": 0x0b, "wrist": 0x09, "groove": 0x06}


def stone(name, x0, x1, y0, y1, tops, mat, extra=(), bevel=0.7):
    """A carved block in the fist's frame: its walls at x0, x1, y0, y1 (leaning in by LEAN), its top the roof planes
    tops ((x, y, z), nx, ny: through that point, leaning as (nx, ny, 1)), more planes (n, d: n . p <= d), its edges
    bevelled."""
    planes = [(Vector((-1.0, 0.0, LEAN)), -x0), (Vector((1.0, 0.0, LEAN)), x1),
              (Vector((0.0, -1.0, LEAN)), -y0), (Vector((0.0, 1.0, LEAN)), y1)]
    planes += [pa.roof(point, nx, ny) for point, nx, ny in tops] + list(extra)
    obj = pa.solid(name, planes, mat)
    mk.bevel(obj, bevel, segments=3, angle=30.0)
    return obj


WRIST_X = -0.3                   # the wrist's middle (X)


def wrist(mat):
    """The wrist: a round stub along the fist's axis behind the hand, a little wider away from it, rounded at its
    end, flat underneath."""
    rings = []
    for y, f in ((-12.25, 0.42), (-11.9, 0.66), (-11.4, 0.84), (-10.8, 0.95), (-10.2, 1.0), (-7.0, 1.0), (-4.0, 1.0)):
        wide = 4.9 - 0.05 * (y + 12.4)
        rings.append(k.ring(y, wide * f, 6.2 * f, 28, z=0.0, x=WRIST_X, power=2.4))
    obj = k.loft("wrist", rings, mat, start_point=(WRIST_X, -12.4, 0.0))
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(0, 0, 0),
                           plane_no=(0, 0, -1), clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    return pa.outward(obj)


def corner(x, y):
    """A point of the fist's frame as polish_asteroids' pixel corner (its px() gives the world point back)."""
    w = PLACE @ Vector((x, y, 0.0))
    return (w.x + 24.0, 28.0 - w.y)


def build_fist(mirror):
    """The fist (one object, triangulated), 83's mirrored."""
    grey = pa.greys(NAME)
    m = {key: grey(index) for key, index in SHADES.items()}
    wedge = [(Vector((1.0, 1.0, 0.1)), APEX), (Vector((-1.0, 1.0, 0.1)), APEX), (Vector((0.0, 1.0, 0.1)), NOSE)]
    y0, x_mid, slope = FRONT
    front = [(Vector((slope, 1.0, LEAN)), y0 + slope * x_mid), (Vector((-slope, 1.0, LEAN)), y0 - slope * x_mid)]
    parts = [
        # The hand: its front part between the knuckles (its front a shallow chevron under them) and the thumb's notch,
        # its back a low ridged roof falling a little towards the wrist; behind it the part beside the thumb.
        stone("hand", HAND[0], HAND[1], -0.5, y0 + 1.0, [((0.0, 6.0, 7.7), 0.0, -0.07), ((-3.0, 4.0, 7.62), -0.1, 0.0),
                                                           ((3.0, 4.0, 7.62), 0.1, 0.0)], m["hand"], extra=front,
              bevel=0.8),
        stone("hand_rear", HAND[0] + 0.3, 3.6, -5.2, 0.5, [((0.0, 0.0, 7.2), 0.0, -0.1), ((-3.0, 0.0, 7.15), -0.1, 0.0),
                                                            ((2.0, 0.0, 7.15), 0.12, 0.0)], m["hand"], bevel=0.8),
        # The thumb along the hand's right side, lower, a rounded bar falling forward from its knuckle.
        stone("thumb", 3.0, 6.75, -5.8, 2.2, [((5.0, -4.4, 5.9), 0.0, 0.2), ((5.0, -4.4, 5.9), 0.22, 0.0),
                                               ((5.0, -4.4, 5.9), 0.0, -0.5)], m["thumb"], bevel=1.1),
    ]
    for i, (x0, x1, ky, top) in enumerate(FINGERS):
        knuckle = ((x0 + x1) / 2, ky, top)
        # A rounded bar bent down from its knuckle: falling forward to its end, and back into the hand.
        parts.append(stone("finger%d" % i, x0 - 0.25, x1 + 0.25, ky - 1.6, APEX + 2.0,
                           [(knuckle, 0.0, 0.38), (knuckle, 0.0, -0.4)], m["finger"], extra=wedge, bevel=1.3))
    knob = mk.ball("thumb_knuckle", (5.2, -4.4, 5.45), (1.4, 1.8, 0.62), m["knob"], segments=16, rings=8)
    parts += [knob, wrist(m["wrist"])]
    for obj in parts:
        obj.data.transform(PLACE)
    rock = parts[0]
    pa.boolean(rock, parts[1:], "UNION")
    pa.tidy(rock)
    # The grooves between the fingers, from behind their knuckles on through their ends.
    surface = pa.Surface(rock)
    cutters = []
    for i, (x0, _, ky, _) in enumerate(FINGERS[1:]):
        end = min(NOSE, APEX - abs(x0)) - 0.5
        line = pa.Crack([corner(x0, ky - 1.2), corner(x0, (ky + end) / 2), corner(x0, end)], GROOVE[0], GROOVE[1],
                        ("in", "out"))
        cutters.append(pa.crack_cutter("groove%d" % i, surface, line, m["groove"], seed=i + 1))
    pa.boolean(rock, cutters, "DIFFERENCE")
    pa.tidy(rock)
    pa.roughen(rock, spacing=0.9, amount=0.12, seed=4)
    pa.mottle(rock, grey, [(-9.0, -1), (-0.24, 0), (0.28, 1)], scale=0.8, fine=0.3, seed=4, lowest=0x06,
              highest=0x0c)
    k.smooth(rock, 34)
    lumpy.finish_materials(rock)
    for mat in rock.data.materials:
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = ROUGHNESS
        bsdf.inputs["Metallic"].default_value = METALLIC
    rock.data.validate()
    if mirror:
        rock.data.transform(Matrix.Scale(-1.0, 4, (1.0, 0.0, 0.0)))
        rock.data.flip_normals()
        rock.data.update()
    triangulate([rock])
    bpy.context.view_layer.update()
    return rock


def build():
    options = k.args()
    only = options["only"].split(",") if "only" in options else None
    for name, sprite, mirror in ((NAME, SPRITE, False), (MIRROR_NAME, MIRROR_SPRITE, True)):
        if only and name not in only:
            continue
        k.reset()
        rock = build_fist(mirror)
        rock.name = rock.data.name = name
        if "check" in options:
            sheet = options["check"]
            sheet = os.path.join(sheet, "enemy_5.png") if os.path.isdir(sheet) else sheet
            mk.compare("%s (5 %d)" % (name, sprite), mk.coverage([rock], 24, 28), k.sprite_mask(sheet, sprite))
        bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
        mk.report(name, [rock], os.path.join(mk.outdir(options), name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, [rock], size=(24, 28), scale=16, distance=0.7)


if __name__ == "__main__":
    build()
