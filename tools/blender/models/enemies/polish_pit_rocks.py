"""The grey boulders in the pit of TYRIAN, HOLES and TYRIAN X, and the pit with its glowing pool once they are blown
away, polished (2026-10-22, round 32; it replaces wave3_aa_rocks.py's convex hulls painted by the sprite and
wave3_ap_pit.py's pool and lumps). One 72 x 56 picture that the game puts together from six 2x2 sprites of sheet E:
E 1 3 5 above 39 41 43 (models holes_rocks_tl, _tm, _tr, _bl, _bm, _br) and the damaged look E 7 9 11 above 45 47 49
(holes_rocks_tl_damaged ... _br_damaged).

PLACEMENT (the level events, tools/content/tyrdata.py's enemy data; episodes 1-3 share it)

- TYRIAN (episode 1) t1308: enemies 516-521 (E 1 3 5 39 41 43; armour 20, no damaged look (dgr 0), 516 worth 50),
  event 6 (ground), link 29: 516 at (210, y - 28), 517 (234, y - 28), 518 (258, y - 28), 519 (210, y), 520 (234, y),
  521 (258, y): the picture whole. The ground map paints the pit under them (tiles 341 342 343 above 351 352 353 at
  map row 243, columns 10-12: a dark crater, rubble round its rim, grey teeth in its front half); TYRIAN's terrain is
  flat (0) there. Shot, the six die together (one link) and leave the game's slumped wrecks of these models.
- TYRIAN t1868: enemies 522-527, the same sprites with armour 40, dgr 7 9 11 45 47 49 and dlevel -1, worth 10015,
  link 30, at x 258, 282, 306 (map row 223, columns 12-14; the third column in the wide view's side columns): shot,
  the six switch together to the damaged look (they stay, enemyAvail 2), and flying over it warps the ship to
  section 15 of episode 1, the bonus stage BUBBLES (mainint.c: a value over 10000 on a piece left standing is the
  section to warp to). The pool is that way in.
- HOLES (episode 1) t790: 516-521 on the top layer (event 7, link 22, x 144-192, dat5 -29 / -1): HOLES' background 3
  (solid, its terrain 0 there) paints the same pit tiles (row 505, column 6).
- TYRIAN X (episode 3) t1308 and t1868: 516-521 both times (link 29 and 30): no damaged look, no warp.
- No episode 6 level places them (GRAVITRON's enemies 520 and 521 are episode 5's, sheet 5 sprites). No other enemy
  shows these sprites (catalog.json, launched ones too) and none is another sprite's pixels mirrored, turned or in
  other ramps: no frame models, no twins.

THE BOULDERS (E 1 3 5 above 39 41 43, as the sprites and their 4x upscales draw them; columns and rows of the picture)

Grey stone (ramp 0, 0x02-0x0b) in the pit: the big block (columns 27-66 of rows 0-31), a cube turned to the camera, its
top a broad low ridged roof (lit 0x07-0x08 on the left of the ridge from its back (46, 1) down to its front corner
(43, 16), darker 0x05-0x06 on the right), the lit diagonal along the roof's left edge (0x09-0x0b), a steep dark face
under it, the crease down its front corner and the broad right-front face; in front of its steep face a boulder in its
shadow (29-46, 18-31) with a lit edge down its front; left of it the middle boulder (12-32, 11-31), its top in shade
and a broad lit face down its front (16-25, 19-28), and the left boulder (0-16, 13-33), lit along its left and on a
face at its right; the boulders' dark lower faces (rows 28-36), dark stones at the big block's right foot (45-61,
21-34), a few low stones and pebbles lying on the pit's floor in front. The dirt round the pit and the pit's dark
floor (0x20) are the map's (the sprites carry a copy of them; the game's HD tiles paint the crater with its teeth):
not modelled.

Each boulder is the convex hull of points placed where the camera sees them (Boulder: columns, rows and heights of the
picture, each moved TILT z down the screen, so that the game's camera, 20 degrees from straight down, sees every
point where the sprite draws it; a roof plane through three points gives the big block's two flat roof planes), the
tops on the hidden back getting feet under them (upright walls, BACK_LEAN back), a few seeded chips off their corners,
its edges chamfered (CHAMFER), standing on FOOT a little under the ground, their feet where the map's pit floor begins
(rows 28 to 32). Each face painted one grey (boulder_value): the median of the sprite's shades where the camera sees
that face (rays along its line of sight through the pixels), up to LIFT lighter (LIFT_FOOT of it at the floor, all of it
from LIFT_FULL up: the game's light reads palette greys darker), and ORIENT shades per unit lighter or darker as the face looks up
more or less than UP_REF (the game's light shades the faces evenly: lit tops, darker sides, fronts and lower faces, as
the sprite draws them); chamfers facing the sun a highlight. Then weathered (polish_asteroids.roughen: the faces the
camera sees retriangulated evenly and moved along their normals by smooth noise), darker where boulders meet (CREVICE:
the faces cut along contours of the distance to the other boulders) and at the foot (GROUNDED). The big block's top
12.8 high, the middle boulder 9, the left 7.4, the two at its right foot 5-6.

WEATHERED (2026-12-19, the QA report on HOLES, episode 1 section 28: in the game the boulders stood as clean
flat-shaded grey faces, like plastic, on finely detailed brown terrain: "grey rock with plain faces"; their shape
matches the sprite, what was missing is stone). The intact look's stones only; the pit's (the damaged look) are as they
were. Their hulls, their faces' greys from the sprite and its lit and dark faces stay; then:

- the faces are rough and uneven: roughen's amount 0.42 on the boulders (0.08 before: nothing the game's view showed)
  and swells and hollows about five pixels across (its new broad, 0.5), their points 1.1 apart; the cobbles and
  pebbles (under SMALL high) 0.14. The hulls' straight edges wander with it;
- mottled in three neighbouring greys (polish_asteroids.mottle: a noise cut along its contours into patches a shade
  darker and lighter than the face's own grey, about two pixels across, the darker in the surface's hollows, the
  lighter on its bumps and edges: cavity 1.3);
- darker crevices: within 0.7 of another boulder three shades darker, within 1.5 two, within 2.4 one (0.6: three, 1.3:
  one before), and at their feet under 0.5 two shades, under 1.3 one (0.6: one);
- matt: roughness 0.92 (0.62).
The heap was 28 900 triangles for it (13 400), the patches' borders being cuts. Checked in the game's own view (tools/
shot.py, HOLES frame 922, export/critic/fixes/rocks/holes_f922.png) and on the board (page 753): two rounds, the first
with roughen 0.27 and broad 0.3, whose relief the game's light barely showed. (The cobbles and pebbles are gone since.)

BROKEN UP (2026-12-22, the model critic's round 2: the front pieces bl, bm and br 2.9 to 3.9 of 10, "nearly black", "a
straight beam", loose stones "floating"; the back ones 5.9). The big block, the middle and the left boulder are parted
along the creases the sprite draws (split, boulder_blocks(): each block a little higher or lower, its
top tilted its own way). Greys: the lift no longer fades to nothing at the floor (LIFT_FOOT), nothing starts from a
darker shade than DARKEST, and the crevices' and feet's darkening is narrower. The patches are larger and the relief's
points further apart (the triangles).

THE OBJECT ALONE (2026-12-22, the user: never a piece of the map's own ground in a model). Compared pixel by pixel with
TYRIAN's map where the pit lies, the sprites' dirt, the pit's dark floor, the stones along its front (the "teeth" of rows
28-43), the pebbles and the rubble round its rim are the map's. So the intact look has the boulders only (the dark
stones at the middle and left boulders' feet, the cobbles and the pebbles are gone, the boulders' feet end where the
map's floor begins), and the damaged look lost its teeth and clods of dirt. (The grey stones and pebbles both looks have
since are the two rounds' below.)

WHOLE STONES IN FRONT (2026-12-22, the model critic's round 3: bl and br 5 and 4 of 10, "loose splinters", "dark, sharp
wedges held by a thin bar"). The lower three pieces held only what the cut at row 28 left of the boulders' feet. Now
the boulders stay whole in the upper three pieces, running out over their lower edge (the six stand and fall together,
one link), and the lower three hold seven rounded stones of their own, nestled against the heap's foot where the
sprites draw their light greys (STONES): the heap's middle grey, the facets towards the light lighter (stone_value).
(Plain polyhedra then; cracked and bevelled in the next round.)
Tried first and dropped: boulders ending over row 28 and the stones below it: in play a straight edge with a row of
pebbles before it.

CRACKED, WITH PEBBLES (2026-12-22, the model critic's next round: bl and br 4 of 10, "two bare polyhedra": cracks, chipped
ledges, bevelled edges, pebbles, light tops and dark feet asked for). As polish_sky_rocks.py's rock_a does it, few large
rounded blocks parted by dark cracks:
- cracked() breaks a convex solid round given points into blocks, each with its own ledge, CRACK_GAP and CRACK_BEVEL
  making a V about 0.8 wide between them, over a dark core CORE (1 pixel) deep that closes it: no ground shows through
  any more. The seven stones (STONES: three blocks the big ones, a broken-off corner the small) and the split boulders
  of the upper three pieces go through it;
- bevelled() gives every edge a true bevel 0.6 to 0.85 wide (Blender's bevel stopped at the shortest edge);
- PEBBLES: four a lower piece, 2 to 3 pixels wide, where the sprites scatter their grey bits (the grey stones alone: the
  dirt and the pit's dark floor stay the map's);
- the tops lighter, the feet darker (STONE_GROUNDED, GROUNDED); the boulders' lighter patches are gone (they read as
  camouflage), the darker ones in the hollows stay;
- the damaged look keeps the same stones and pebbles in the same places, with RUBBLE round the pool's far side where its
  sprites have grey bits: what is left of the boulders.

A BOWL (2026-12-22, the model critic's round 4: the damaged look 4 to 5 of 10, "a 2 px plate with blue rings painted on
it", its lower pieces' blue "a loose sliver"). The pool's water now falls three pixels from its rim to its middle, a
bowl with a whirl's low arms (RIPPLE), its blues in six softer steps, inside a closed ring of broken stones 3 to 6 high,
what is left of the boulders (rim_stones(), one against the next along the outline, lower in front of the water).

THE PIT (E 7 9 11 above 45 47 49)

The boulders gone, in the pit (the map's) a pool of glowing blue water (ramp 9, its rim dark purple ramp 5), a whirl
of brighter crescents round a darker middle (the brightest at its upper left and down its right); the teeth in front of
it, the rubble and the clods round it are the map's. The pool: rings from its middle out to its outline (traced from the
sprite's blue and purple pixels, rays from its middle, no further down the screen than POOL_ELLIPSE), the water rising
from POOL_Z's middle to its rim (a bowl), a wall down to the feet; painted by the sprite's blues (blurred)
along smooth contours (polish_orb_red.band_split) in POOL_BANDS (0x91 to 0x9d, glowing 0.1 to 0.56).

Each look is built whole and cut along the planes the camera sees as the sprites' edges (polish_stone_face.view_cut:
x = -12 and 12 upright, the pool also at y = 0 leaning back up the screen; the caps 0x04, the uncut rock's shading), each piece moved so
that its sprite's centre is its origin, every mesh triangulated (polish_k_pod.triangulate).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up from the ground; the whole's origin
is the picture's centre (pixel corner 36, 28); P(c, r, z) is the world point the camera sees at the picture's pixel
corner (c, r) at height z. The pieces' centres: tl (-24, 14), tm (0, 14), tr (24, 14), bl (-24, -14), bm (0, -14),
br (24, -14).

models.cfg: the model lines stay (holes_rocks_<tl..br> and holes_rocks_<tl..br>_damaged, origin); the sprite lines of
E 1 3 5 39 41 43 and 7 9 11 45 47 49 get height=-4 (set on the terrain, as their polished neighbours). Replaces
wave3_aa_rocks.py (all of it) and wave3_ap_pit.py (all of it), and the pixels only they read: wave3_aa_art.py's ROCKS
and wave3_ap_art.py's ROCKS_DMG.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <any value> (the silhouettes as the game's
camera sees them, of each look's whole and of each piece, against the sprites' own pixels: the embedded pictures),
--preview <prefix> (each piece's top and 3/4 views, and each look's whole), --whole <prefix> (each look's uncut whole
as <prefix>holes_rocks[_damaged].glb), --only <model,...>, --looks intact,damaged (default both).
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402
import polish_asteroids as pa  # noqa: E402
from polish_coral_manta import split_contour  # noqa: E402
from polish_deli_boss import join, drop_unused  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402
from polish_orb_red import band_split  # noqa: E402
from polish_stone_face import view_cut, view_coverage  # noqa: E402

TILT = math.tan(math.radians(20.0))
W, H = 72, 56
LIGHT = Vector((-0.6, 0.6, 1.0)).normalized()
CAMERA = Vector((0.0, -math.sin(math.radians(20.0)), math.cos(math.radians(20.0))))
FOOT = -0.6                 # the boulders' feet, a little under the ground
BACK_LEAN = 0.3             # how far back of upright their hidden back walls stand


def P(c, r, z=0.0):
    """The world point the game's camera sees at the picture's pixel corner (c, r), z above the ground."""
    return Vector((c - 36.0, 28.0 - r - TILT * z, z))


def picture(v):
    """Where the camera sees a world point: the picture's (column, row) of pixel corners."""
    return v.x + 36.0, 28.0 - (v.y + TILT * v.z)


# --- The art --------------------------------------------------------------------------------------------------------

def load_art(rows):
    a = np.full((len(rows), len(rows[0])), -1, int)
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch != ".":
                a[r, c] = int(ch, 16)
    return a


# The intact sprites' greys (ramp 0's shades as hex digits; '.' the dirt, the pit's floor and the transparent).
ROCKS_ART = [
    "........................................................................",
    "...........................................6675.........................",
    "......................................327666777624......................",
    "...................................66764877777773445....................",
    "............................2...5788776487777776556877665...............",
    "............................2889988777658777777647978888874.............",
    "............................5a99877777668777777688788888864442..........",
    "............................469b87777776777777888788888875555543........",
    "............................4459b87777766777788778888885555556653.......",
    "............................44479b9777776677777788887755555566664.......",
    "............................444559a987777766777888765555555666664.......",
    "............................4444559a9877777668887655555666666666........",
    "...............5666663.....244445556a987777768876555666666666665........",
    ".............4666555565...64244445555998777767555566666666666665........",
    "...........26677544445223557534445555589877657566666666666666665........",
    "..........467754334443345555763444555558866656455555556666666655........",
    "........567765334444455555555753445555555666598876666655666655542.......",
    ".......5767533445666644555555575345555555566586666666665565555443.......",
    "...2556754445455665555445555555744.345555566586666666666435543322.......",
    "..568775555665444557886445555543223344455556576666666665542433333.......",
    "..698666666678324798777754554432444334444444576666666655443233332.......",
    "..5a66666667783359877777753444234444334444445666666654444433.332........",
    "..5976666677883457977777773353234444435444566566655444444434.33..2......",
    ".45867666778883455987777854552334444436445655334444443..22442.2.........",
    ".4475667778846344579777784555233444453645655643444442.2334443....2......",
    ".327445667749824455877786455423344445365655643344442.23335443...22......",
    ".22644444539882345568787455542334444536655563334444.233345443...22......",
    ".2.63444437555.244556785455542334444537455642234444.23345443...22.......",
    "...33334364443.234556874555442334444534555622224442.23354433...2........",
    "...22222254443..2345666455443234555552555642..2432..23533332...2........",
    "......22.43332...334444455432345555543555622...4.23..433333....2........",
    ".........422......2444434442345555545334642.33..3542.33332.....2........",
    ".........322.......33443334234555546675364..33.25443.332.......2........",
    "...................2233333323455546555643..23..45433.3.........2........",
    "........22..........2223333.245554655555...22..44333....................",
    ".......22222..22.....222233.2345436555532..2...33333....................",
    ".........22..3222......2223.2344226555522..2...33332....................",
    ".............3...2.......22.2342..555542...2...3332..........22.........",
    "..................2.......2..322..54553....2...332...........222........",
    "..................................54542.......222.......................",
    "..................................54422.......22........................",
    "...................2.....232......4332..................................",
    "...................2....2332......2322.......2332.......................",
    "..................22.3...2222......22.......222.........................",
    ".................2...32...232..............2222..243....................",
    "...........................................222...232....................",
] + ["." * 72] * 10


# The damaged look's pool (ramp 9; its rim's dark purple as 0 and 1).
POOL_ART = ["." * 72] * 16 + [
    "......................00000111111111111111111...........................",
    "................000003333223444455544443346777643..00...................",
    "..............00046799985556789aaaa9875432245577872000..................",
    ".............00379abdddc9668accccccb98765322355778a85200..0.............",
    "............003778bdfffeb879abcbbba98756654455566369a862000.............",
    "...........0058359ceffffc9657888988754456655544454146ba6100.............",
    "..........01473348ceffedb86545789885433457755323331016dc50000...........",
    "..........017412379ccdcb8543348abb974223577542111100139ee3000...........",
    "..........016511235899985432249cdca83213565431000001258bf6000...........",
    "..........1255101123454432111279ba85211345421000001249adf3100...........",
    "..........0125520000000000000124443211134431000011358abeb2100...........",
    "...........000264100000000000011111001223431111123588ba65220............",
    ".............00001000...00..0000000012223321222223476430201..0..........",
    "..............000000.........0.......1111110111110111100......0.........",
    "...............................0......00000000000.00000.................",
    "......................................00000000..........................",
    "........................................00000.0.........................",
    ".........................................000............................",
] + ["." * 72] * 22


# --- Boulders -------------------------------------------------------------------------------------------------------

class Boulder:
    """A boulder: the convex hull of points given as the camera sees them ((column, row, height) of the picture; a
    height given as the name of one of its roofs takes that roof's height there: a roof is a plane through three
    such points), its tops marked "b" getting a foot under them on the hidden back (an upright wall, BACK_LEAN back),
    a few chips off its corners (random planes, seed). split: the boulder broken into blocks round seeds (column, row,
    how much higher the block sits), a crack apart (cracked())."""

    def __init__(self, name, points, chips=3, seed=0, roofs=None, split=None):
        self.name = name
        self.split = split
        self.chips = chips
        self.seed = seed
        planes = {}
        for key, ((c1, r1, z1), (c2, r2, z2), (c3, r3, z3)) in (roofs or {}).items():
            u, v = Vector((c2 - c1, r2 - r1, z2 - z1)), Vector((c3 - c1, r3 - r1, z3 - z1))
            n = u.cross(v)
            planes[key] = (n, n.dot(Vector((c1, r1, z1))))
        self.points = []
        for p in points:
            c, r, z = p[0], p[1], p[2]
            if isinstance(z, str):
                n, d = planes[z]
                z = (d - n.x * c - n.y * r) / n.z
            self.points.append((c, r, z) + tuple(p[3:]))


BOULDERS = [
    # The big block, a cube turned to the camera: its top a low ridged roof (the ridge from the back down to the front
    # corner; the left plane's edge the lit diagonal), a steep face under the lit diagonal, the crease down its front
    # corner, the broad right-front face, the right wall; its lower faces running down onto the pit's floor.
    Boulder("big", [
        (28.6, 5.2, "L", "b"), (36.0, 2.2, "L", "b"), (46.0, 0.7, 12.6, "b"), (56.0, 3.4, "R", "b"),
        (64.6, 7.2, "R", "b"), (43.4, 16.2, 12.8), (40.4, 15.8, "L"), (63.8, 13.4, "R"), (65.9, 11.0, 2.0, "b"),
        (65.8, 17.0, 0.0), (62.6, 25.8, 0.0), (55.0, 29.4, 0.0), (47.6, 30.0, 0.0), (43.6, 24.0, 0.0),
        (27.5, 13.0, 0.0)],
        roofs={"L": ((46.0, 0.7, 12.6), (43.4, 16.2, 12.8), (28.6, 5.2, 11.2)),
               "R": ((46.0, 0.7, 12.6), (43.4, 16.2, 12.8), (64.6, 7.2, 9.8))}, chips=0, seed=1,
        split=[(34.4, 9.6, 0.2), (43.8, 3.4, -0.9), (53.6, 9.0, 0.5), (49.6, 19.4, -0.5), (61.0, 20.6, -1.3)]),
    # In front of the big block's steep face: a boulder in its shadow, a lit edge down its front, its front face running
    # down to the floor.
    Boulder("under", [
        (30.6, 18.4, 5.6, "b"), (43.0, 22.2, 6.2, "b"), (37.0, 24.4, 6.6),
        (29.4, 22.4, 0.0), (29.0, 30.4, 0.0), (36.6, 32.4, 0.0), (44.0, 31.4, 0.0), (46.2, 28.6, 0.0)],
        chips=1, seed=2),
    # The middle boulder: its top, a broad face down its front, its right face in shade.
    Boulder("mid", [
        (13.6, 13.2, 7.0, "b"), (19.0, 11.6, 8.0, "b"), (27.4, 13.6, 7.6, "b"), (30.4, 17.6, 5.8, "b"),
        (15.6, 19.4, 8.8), (25.2, 19.8, 9.0),
        (12.4, 15.6, 0.0), (12.6, 21.4, 0.0), (14.8, 30.6, 0.0), (24.6, 32.4, 0.0), (29.8, 31.6, 0.0),
        (31.8, 23.6, 0.0)], chips=1, seed=3, split=[(18.0, 14.6, -0.3), (27.2, 16.2, -0.7), (20.6, 23.6, 0.3), (28.6, 27.4, -0.4)]),
    # The left boulder: lit along its left and on a face at its right, dark below.
    Boulder("left", [
        (10.6, 14.2, 6.2, "b"), (15.6, 13.4, 6.4, "b"), (3.2, 17.8, 5.4, "b"), (9.2, 20.6, 7.4), (14.2, 21.2, 7.2),
        (0.6, 21.6, 0.0), (0.8, 28.6, 0.0), (4.0, 31.0, 0.0), (10.0, 32.0, 0.0), (14.6, 30.6, 0.0),
        (16.0, 24.4, 0.0), (16.2, 17.6, 0.0)], chips=1, seed=4, split=[(9.0, 16.2, 0.0), (4.6, 24.4, 0.3), (12.4, 23.6, -0.4)]),
    # At the big block's right foot two smaller ones.
    Boulder("rs_a", [
        (43.8, 24.6, 5.2, "b"), (51.6, 22.8, 5.0, "b"), (47.0, 28.2, 4.6), (45.0, 29.8, 3.4),
        (42.8, 28.0, 0.0), (42.6, 31.8, 0.0), (45.6, 32.6, 0.0), (50.6, 31.0, 0.0), (53.4, 25.0, 0.0)],
        chips=1, seed=7),
    Boulder("rs_b", [
        (54.6, 22.6, 5.6, "b"), (60.4, 19.8, 6.0, "b"), (55.8, 27.4, 5.6), (59.6, 25.6, 4.4),
        (53.0, 27.0, 0.0), (53.2, 31.0, 0.0), (55.6, 31.6, 0.0), (60.2, 29.4, 0.0), (61.8, 24.0, 0.0)],
        chips=1, seed=8),
]


# The stones lying at the heap's foot (2026-12-22), each whole in one of the lower pieces: (the piece, their middle's
# column and row on the ground, half width, half depth, height, how far turned (degrees), how many points, a seed, the
# blocks it is cracked into: (where in it, -1..1 across and up the screen, how much lower that block's ledge lies)).
BIG = [((-0.42, 0.10), 0.0), ((0.42, 0.42), 0.9), ((0.36, -0.50), 1.8)]
BIG_B = [((0.10, 0.45), 0.0), ((-0.62, -0.25), 1.1), ((0.42, -0.45), 1.7)]
SMALL = [((-0.26, 0.16), 0.0), ((0.62, -0.42), 1.1)]          # (a corner broken off, no slit down the middle)
SMALL_B = [((0.28, 0.12), 0.0), ((-0.62, -0.30), 1.1)]
SMALL_C = [((-0.22, -0.20), 0.0), ((0.52, 0.50), 1.0)]
STONES = [
    ("bl", 6.8, 32.8, 5.0, 3.5, 5.2, 10, 15, 1, BIG), ("bl", 15.2, 33.8, 3.2, 2.7, 3.6, -18, 14, 2, SMALL_B),
    ("bm", 30.4, 35.2, 2.7, 2.3, 3.0, 14, 13, 3, SMALL), ("bm", 37.4, 34.2, 5.4, 4.2, 6.6, -8, 17, 4, BIG_B),
    ("bm", 45.0, 32.7, 3.2, 2.6, 3.8, 20, 14, 5, SMALL_C),
    ("br", 55.8, 33.0, 5.0, 3.5, 5.6, -12, 15, 6, BIG_B), ("br", 63.4, 31.0, 3.1, 2.6, 3.5, 24, 14, 7, SMALL),
]
# The pebbles, where the sprites scatter their loose grey bits: (the piece, column, row, half width, half depth, height, a
# seed); PEBBLES in both looks, RUBBLE round the pool, what is left of the boulders.
PEBBLES = [
    ("bl", 9.6, 38.4, 1.5, 1.1, 1.7, 1), ("bl", 14.0, 39.2, 1.1, 0.9, 1.3, 2), ("bl", 18.6, 42.0, 1.4, 1.1, 1.6, 3),
    ("bl", 22.0, 38.4, 1.1, 1.0, 1.3, 4),
    ("bm", 26.6, 42.6, 1.6, 1.2, 1.8, 5), ("bm", 32.0, 39.6, 1.0, 0.9, 1.2, 6), ("bm", 44.8, 43.0, 1.5, 1.3, 1.8, 7),
    ("bm", 43.8, 37.6, 1.1, 0.9, 1.3, 8),
    ("br", 51.0, 44.0, 1.4, 1.1, 1.6, 9), ("br", 50.4, 37.6, 1.1, 0.9, 1.3, 10), ("br", 62.0, 37.8, 1.6, 1.1, 1.7, 11),
    ("br", 66.6, 34.4, 1.1, 1.0, 1.3, 12),
]
RUBBLE = [
    ("tl", 15.6, 12.2, 1.5, 1.2, 1.9, 21), ("tl", 7.6, 19.4, 1.4, 1.2, 1.7, 22), ("tl", 12.0, 17.6, 1.0, 0.9, 1.3, 23),
    ("tl", 6.8, 24.6, 1.1, 0.9, 1.3, 24),
    ("tm", 29.0, 14.6, 1.2, 1.0, 1.4, 25), ("tm", 41.8, 14.8, 1.6, 1.2, 1.9, 26), ("tm", 46.8, 13.4, 1.4, 1.1, 1.8, 27),
    ("tr", 51.0, 10.4, 1.3, 1.1, 1.7, 28), ("tr", 52.6, 15.2, 1.5, 1.3, 2.1, 29), ("tr", 59.2, 16.0, 1.6, 1.3, 2.0, 30),
    ("tr", 63.0, 24.4, 1.3, 1.1, 1.6, 31),
]
CRACK_GAP = 0.13           # half a crack's width under its bevels
CRACK_BEVEL = 0.26         # its edges' bevels (they reach as deep as the block's own are wide: a V)
CORE = 1.0                 # how deep the cracks go: the dark core's distance under the surface


def ball_points(rx, ry, h, turn, count, rng, rough=0.07):
    """Points spread over a flattened ball standing on FOOT, a little uneven."""
    a0 = math.radians(turn)
    pts = []
    for n in range(count):
        up = 1.0 - 1.35 * (n + 0.5) / count          # from the top to a little under its middle
        a = n * math.pi * (3.0 - math.sqrt(5.0)) + rng.uniform(-0.25, 0.25)
        f = rng.uniform(1.0 - rough, 1.0 + 0.4 * rough)
        ring = max(0.0, 1.0 - up * up) ** 0.42 * f
        x, y = ring * math.cos(a) * rx, ring * math.sin(a) * ry
        pts.append(Vector((x * math.cos(a0) - y * math.sin(a0), x * math.sin(a0) + y * math.cos(a0),
                           FOOT + (h - FOOT) * (0.35 + 0.65 * up * f))))
    return pts + [Vector((p.x, p.y, FOOT)) for p in pts if p.z < FOOT + 0.45 * (h - FOOT)]


def bevelled(name, planes, mat, width, sharp=(), bottom=FOOT):
    """The convex solid of the half-spaces (unit n, d) above z = bottom, its edges bevelled `width` wide (the solid sunk
    that far, every corner pushed out again along each of its faces' normals, their hull), the bevels tagged "chamfer".
    sharp: more half-spaces, whose edges are bevelled CRACK_BEVEL wide only. None if nothing is left."""
    planes = [(n, d, width) for n, d in planes] + [(n, d, min(CRACK_BEVEL, width)) for n, d in sharp]
    bm = None
    for f_ in (1.0, 0.6, 0.3):
        inner = solid(name, [(n, d - w * f_) for n, d, w in planes], mat, bottom + width * f_)
        source = bmesh.new()
        source.from_mesh(inner.data)
        bpy.data.objects.remove(inner)
        points = []
        for v in source.verts:
            for f in v.link_faces:
                w = max(planes, key=lambda q: q[0].dot(f.normal))[2] if f.normal.z > -0.99 else width
                points.append(v.co + f.normal * w * f_)
        source.free()
        if len(points) < 12:
            continue
        bm = bmesh.new()
        for q in points:
            bm.verts.new(q)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
        res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
        loose = {g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)}
        if loose:
            bmesh.ops.delete(bm, geom=list(loose), context="VERTS")
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts[:], edges=bm.edges[:])
        break
    if bm is None:
        return None
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    middle = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    turned = [f for f in bm.faces if f.normal.dot(f.calc_center_median() - middle) < 0.0]
    if len(turned) > len(bm.faces) / 2:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    tag = bm.faces.layers.int.new("chamfer")
    for f in bm.faces:
        if f.normal.z > -0.9 and all(f.normal.dot(n) < 0.995 for n, _, _ in planes):
            f[tag] = 1
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj


def height_under(planes, x, y):
    """How high the solid of the half-spaces is over a point of the ground."""
    return min((d - n.x * x - n.y * y) / n.z for n, d in planes if n.z > 0.05)


def cracked(name, planes, seeds, m, width, rng, slant=0.14, trim=None):
    """A convex solid (its half-spaces) cracked into blocks round seeds [(point, how much lower its ledge lies)]: each
    block the part nearest to its seed, CRACK_GAP back from the next (a little more at the top), its top a slanting
    plane at its ledge, its edges bevelled (trim: the block keeps the solid's own top, sunk to its ledge, but for a slanting
    plane that far under its highest point); and under them, CORE deep, a dark core that closes the cracks (its blocks run
    into each other). Returns (blocks, cores)."""
    blocks, cores = [], []
    for i, (q, drop) in enumerate(seeds):
        sides, inside = [], []
        top = height_under(planes, q.x, q.y)
        for j, (o, _) in enumerate(seeds):
            if j != i:
                n = (o - q).to_2d().normalized().to_3d()
                lean = (n + Vector((0.0, 0.0, 0.06))).normalized()
                mid = ((o + q) / 2).to_2d().to_3d() + Vector((0.0, 0.0, 0.6 * top))
                sides.append((lean, lean.dot(mid) - CRACK_GAP))
                inside.append((n, n.dot(mid) + 0.35))
        tilt = Vector((rng.uniform(-slant, slant), rng.uniform(-slant, slant), 1.0)).normalized()
        own = planes
        if trim is None:
            roof = [(tilt, tilt.dot(Vector((q.x, q.y, top - drop))))]
        else:
            own = [(n, d - n.z * drop) for n, d in planes]
            shape = solid(name, own + sides, m[0x06])
            reach = max([v.co.dot(tilt) for v in shape.data.vertices] or [0.0])
            bpy.data.objects.remove(shape)
            roof = [(tilt, reach - rng.uniform(*trim))]
        block = bevelled("%s_%d" % (name, i), own + roof, m[0x06], width, sides)
        if block is None:
            continue
        blocks.append(block)
        core = solid("%s_core%d" % (name, i), [(n, d - CORE) for n, d in own + roof] + inside, m[0x02])
        if core.data.polygons:
            cores.append(core)
        else:
            bpy.data.objects.remove(core)
    return blocks, cores


def stone_objects(i, spec, m):
    """A stone of STONES: a rounded ball of broad facets, cracked into two or three blocks with ledges between."""
    part, c, r, rx, ry, h, turn, count, seed, split = spec
    rng = random.Random(seed * 101 + 7)
    base = P(c, r, 0.0)
    planes = hull_planes([p + base for p in ball_points(rx, ry, h, turn, count, rng)])
    a0 = math.radians(turn)
    seeds = []
    for (u, v), drop in split:
        x, y = u * rx, v * ry
        seeds.append((base + Vector((x * math.cos(a0) - y * math.sin(a0), x * math.sin(a0) + y * math.cos(a0), 0.0)),
                      drop * h / 5.5))
    return cracked("stone_%s_%d" % (part, i), planes, seeds, m, 0.85 if len(split) > 2 else 0.6, rng)


def pebble_object(spec, m):
    """A pebble: a chipped lump of a dozen facets, its edges bevelled."""
    part, c, r, rx, ry, h, seed = spec
    rng = random.Random(seed * 211 + 3)
    base = P(c, r, 0.0)
    planes = hull_planes([p + base for p in ball_points(rx, ry, h, rng.uniform(-40, 40), 9, rng, 0.18)])
    return bevelled("stone_%s_p%d" % (part, seed), planes, m[0x06], 0.3)


STONE_GREY, STONE_LIT, STONE_FOOT = 5.9, 4.8, 1.2


def stone_value(shade, normal, chamfer_, z):
    """The stones' greys: the heap's middle grey, the facets that look to the light lighter, the foot darker."""
    return (STONE_GREY + STONE_LIT * max(0.0, normal.dot(LIGHT)) ** 1.5 - STONE_FOOT * (1.0 - mk.smoothstep(0.0, 1.6, z)) +
            (0.8 if chamfer_ and normal.z > 0.3 else 0.0))


def hull_points(b):
    """The boulder's points in the world (each moved TILT z down the screen from where the camera sees it); the feet
    at FOOT; under each top marked "b" a foot on the hidden back (an upright wall, leaning BACK_LEAN back)."""
    pts = []
    for p in b.points:
        c, r, z = p[0], p[1], p[2]
        top = P(c, r, z)
        pts.append(top if z > 0 else Vector((top.x, top.y, FOOT)))
        if len(p) > 3 and "b" in p[3]:
            pts.append(Vector((top.x, top.y + BACK_LEAN, FOOT)))
    return pts


def hull_planes(pts):
    """The planes (n, d: n . p <= d inside) of the faces of the points' convex hull."""
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    planes = []
    for f in sorted(bm.faces, key=lambda f: tuple(round(c, 5) for c in f.calc_center_median())):
        n = f.normal.copy()
        planes.append((n, n.dot(f.verts[0].co)))
    bm.free()
    return planes


def chip_planes(b, pts):
    """Chips off the boulder's upper corners: planes a little in from a top point, leaning outward (seeded)."""
    rng = random.Random(b.seed * 7919 + 17)
    tops = [p for p in pts if p.z > 1.0]
    centre = sum(pts, Vector()) / len(pts)
    out = []
    order = sorted(range(len(tops)), key=lambda i: rng.random())
    for i in order[:b.chips]:
        t = tops[i]
        outward = t - centre
        outward.z = 0.0
        if outward.length < 1e-6:
            continue
        outward.normalize()
        depth = rng.uniform(0.5, 1.0)
        n = (outward * rng.uniform(0.7, 1.3) + Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 1.0))).normalized()
        out.append((n, n.dot(t - n * depth)))
    return out


def solid(name, planes, mat, bottom=FOOT):
    """The convex polyhedron of the half-spaces (n, d: n . p <= d) above z = bottom (polish_asteroids.solid's)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(160.0, 160.0, 80.0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0.0, 0.0, 30.0), verts=bm.verts)
    for n, d in [(Vector((0.0, 0.0, -1.0)), -bottom)] + planes:
        length = n.length
        n, d = n / length, d / length
        if not bm.faces:
            break
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=n * d,
                               plane_no=n, clear_outer=True)
        open_edges = [e for e in bm.edges if e.is_boundary]
        if open_edges:
            bmesh.ops.holes_fill(bm, edges=open_edges, sides=0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.2), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj


def boulder_object(b, mat):
    pts = hull_points(b)
    planes = hull_planes(pts) + chip_planes(b, pts)
    return bevelled("rock_" + b.name, planes, mat, CHAMFER)


CHAMFER = 0.7               # (0.35 before 2026-12-22)


def boulder_blocks(b, m):
    """(the boulder's blocks, the dark cores under its cracks): cracked() round its seeds (b.split), each block's top a
    little tilted and higher or lower than the next's."""
    if not b.split:
        return [boulder_object(b, m[0x06])], []
    pts = hull_points(b)
    high = max(p.z for p in pts)
    planes = hull_planes(pts) + chip_planes(b, pts)
    seeds = [Vector(P(c, r, 0.8 * high).to_2d()).to_3d() for c, r, _ in b.split]
    rng = random.Random(b.seed * 31 + 5)
    most = max(up for _, _, up in b.split)
    return cracked("rock_" + b.name, [(n, d + n.z * most) for n, d in planes],
                   [(q, most - up) for q, (_, _, up) in zip(seeds, b.split)], m, CHAMFER, rng, slant=0.2,
                   trim=(0.25, 0.7))


# --- Painting from the picture ---------------------------------------------------------------------------------------

def visible_faces(objects, art):
    """For each of the picture's pixels the art has: the object and face the camera sees there (rays along its line of
    sight through the pixel's middle); returns {(object index, face index): [shades]}."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    trees = [BVHTree.FromObject(o, depsgraph) for o in objects]
    d = Vector((0.0, TILT, -1.0)).normalized()
    seen = {}
    for r in range(art.shape[0]):
        for c in range(art.shape[1]):
            if art[r, c] < 0:
                continue
            origin = P(c + 0.5, r + 0.5, 60.0)
            best = None
            for i, t in enumerate(trees):
                hit = t.ray_cast(origin, d)
                if hit[0] is not None and (best is None or hit[3] < best[2]):
                    best = (i, hit[2], hit[3])
            if best is not None:
                seen.setdefault((best[0], best[1]), []).append(int(art[r, c]))
    return seen


def paint_faces(objects, art, m, value_of, greys=(0x02, 0x0b)):
    """Each face one grey: value_of(the median shade of the pixels where the camera sees it (None for faces it sees
    nowhere: then their neighbours'), the face's normal, whether it is a chamfer), the hidden ones dark."""
    seen = visible_faces(objects, art)
    for i, obj in enumerate(objects):
        mesh = obj.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        tag = bm.faces.layers.int.get("chamfer")
        shade = {}
        for f in bm.faces:
            s_ = seen.get((i, f.index))
            if s_ and len(s_) >= (1 if tag is None or not f[tag] else 2):
                shade[f.index] = float(np.median(s_))
        values = {}
        for f in bm.faces:
            sh = shade.get(f.index)
            if sh is None:
                near = [shade[g.index] for e in f.edges for g in e.link_faces if g.index in shade]
                sh = sum(near) / len(near) if near else None
            hidden = f.normal.dot(CAMERA) < 0.0 or f.calc_center_median().z < FOOT + 0.1
            values[f.index] = 3.0 if hidden else value_of(sh, f.normal, bool(tag is not None and f[tag]),
                                                          f.calc_center_median().z)
        bm.free()
        slots = {}
        for poly in mesh.polygons:
            index = int(max(greys[0], min(greys[1], round(values[poly.index]))))
            mat = m[index]
            if mat.name not in slots:
                slots[mat.name] = mk.slot_of(obj, mat)
            poly.material_index = slots[mat.name]
        drop_unused([obj])


LIFT = 2.1
LIFT_FULL = 6.0


def boulder_value(shade, normal, chamfer, z):
    """The intact boulders' greys: the picture's shade where the camera sees the face, up to LIFT lighter
    (LIFT_FOOT of it at the floor, all of it from LIFT_FULL up), and by ORIENT shades per unit how much more or less the
    face looks up than UP_REF (the game's light shades its faces evenly: the tops lit, the sides and fronts and the lower faces darker, as the sprite draws
    them); chamfers facing the sun a highlight."""
    lit = max(0.0, normal.dot(LIGHT))
    lift = LIFT * (LIFT_FOOT + (1.0 - LIFT_FOOT) * mk.smoothstep(0.0, LIFT_FULL, z))
    value = max(DARKEST, 4.5 if shade is None else shade) + lift + ORIENT * (normal.z - UP_REF)
    if chamfer and lit > 0.6:
        value += 1.8
    return value


ORIENT, UP_REF = 3.2, 0.72
LIFT_FOOT, DARKEST = 0.75, 3.8     # (2026-12-22: 0 and 2 before: the front pieces came out nearly black)


def darken(objects, m, rules, lowest=0x02):
    """Darker greys where a field is low: rules [(field(obj, bmesh) -> {vertex: value}, [(threshold, shades darker)
    ...])]: the faces cut along the field's contours at the thresholds (polish_coral_manta.split_contour) and taken
    that many shades darker where the field's mean over their corners is under a threshold (the most that applies)."""
    index_of = {mat.name: i for i, mat in m.items() if isinstance(i, int)}
    for obj in objects:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        for field, steps in rules:
            vals = field(obj, bm)
            fields = {"f": vals}
            for t, _ in sorted(steps):
                split_contour(bm, fields, "f", t)
            for f in bm.faces:
                mean = sum(vals[v] for v in f.verts) / len(f.verts)
                shift = max([n for t, n in steps if mean < t] or [0])
                if shift:
                    name = obj.data.materials[f.material_index].name
                    if name in index_of:
                        f.material_index = mk.slot_of(obj, m[max(lowest, index_of[name] - shift)])
        bm.to_mesh(obj.data)
        bm.free()
        drop_unused([obj])


def crevice_field(objects):
    """How far each point lies from the other boulders' surfaces (where boulders meet: their crevices)."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    trees = [BVHTree.FromObject(o, depsgraph) for o in objects]

    def field(obj, bm):
        others = [t for o, t in zip(objects, trees) if o is not obj]
        out = {}
        for v in bm.verts:
            best = 9.0
            for t in others:
                hit = t.find_nearest(v.co, 9.0)
                if hit[0] is not None:
                    best = min(best, hit[3])
            out[v] = best
        return out
    return field


def height_field(obj, bm):
    return {v: v.co.z for v in bm.verts}


WEATHER = (3.0, 0.36, 0.45)           # the boulders': roughen's spacing, amount, broad (0.08 before, no swells)
MOTTLE = {"bands": [(-9.0, -1), (-0.17, 0)], "scale": 0.27, "fine": 0.2, "cavity": 1.3}
CREVICE = [(0.62, 3), (1.1, 1)]       # within this far of another boulder: this many shades darker
GROUNDED = [(0.9, 2), (2.0, 1)]      # this low over the ground: darker
ROUGHNESS = 0.92             # the stone's (0.62 before)


# --- The pool ---------------------------------------------------------------------------------------------------

POOL_CENTRE = (35.6, 23.4)     # where the camera sees the pool's middle (picture)
POOL_Z = (0.3, 3.3)            # its water's height at the middle and at the rim: a bowl, a whirl's
RIPPLE = 0.2                   # the whirl's arms, this high
POOL_ELLIPSE = (25.6, 6.6)     # how far it reaches down the screen at most: an ellipse's half-axes
POOL_RINGS, POOL_SEGMENTS = 16, 108
POOL_BANDS = [(-99.0, 0x91, 0.1), (1.6, 0x93, 0.15), (3.4, 0x95, 0.21), (5.2, 0x97, 0.28), (7.4, 0x9a, 0.4),
              (10.8, 0x9d, 0.56)]    # (lowest shade of POOL_ART, palette index, emission strength)
RIM_STEP = 4.3                 # the broken stones round the pool: how far apart along its outline


def pool_outline():
    """How far the pool's pixels reach from its middle in each of POOL_SEGMENTS directions (picture pixels, rays in
    steps of a quarter pixel, the last pixel's far edge), smoothed round the outline."""
    mask = load_art(POOL_ART) >= 0
    cx, cy = POOL_CENTRE
    reach = []
    for j in range(POOL_SEGMENTS):
        a = 2 * math.pi * j / POOL_SEGMENTS
        dx, dy = math.cos(a), -math.sin(a)
        t, last = 0.0, 0.0
        while t < 40.0:
            c, r = cx + dx * t, cy + dy * t
            if 0 <= int(r) < mask.shape[0] and 0 <= int(c) < mask.shape[1] and mask[int(r), int(c)]:
                last = t
            t += 0.25
        if dy > 0:  # down the screen: no further than the ellipse (the dark pixels under its middle are the teeth's)
            ex, ey = POOL_ELLIPSE
            last = min(last, 1.0 / math.sqrt((dx / ex) ** 2 + (dy / ey) ** 2))
        reach.append(last + 0.35)
    smooth = []
    for j in range(POOL_SEGMENTS):
        smooth.append(sum(reach[(j + d) % POOL_SEGMENTS] for d in range(-3, 4)) / 7.0)
    return smooth


def pool_object(m):
    """The pool: rings from its middle out to its outline, the water's height rising from POOL_Z's middle to its rim
    (where the camera sees each point: moved TILT z down the screen), a wall down to the feet and a flat underside;
    painted by POOL_ART's shades (blurred), banded into glowing blues."""
    reach = pool_outline()
    cx, cy = POOL_CENTRE
    zc, zr = POOL_Z
    verts, faces = [P(cx, cy, zc)], []
    rings = []
    for kk in range(1, POOL_RINGS + 1):
        f = kk / POOL_RINGS
        ring = []
        for j in range(POOL_SEGMENTS):
            a = 2 * math.pi * j / POOL_SEGMENTS
            z = zc + (zr - zc) * f ** 1.6 + RIPPLE * math.sin(3 * a + 9.0 * f) * math.sin(math.pi * f)
            c, r = cx + math.cos(a) * reach[j] * f, cy - math.sin(a) * reach[j] * f
            ring.append(len(verts))
            verts.append(P(c, r, z))
        rings.append(ring)
    n = POOL_SEGMENTS
    for j in range(n):
        faces.append((0, rings[0][j], rings[0][(j + 1) % n]))
    for a_, b_ in zip(rings, rings[1:]):
        for j in range(n):
            faces.append((a_[j], b_[j], b_[(j + 1) % n], a_[(j + 1) % n]))
    foot = []
    for j in range(n):
        v = verts[rings[-1][j]]
        foot.append(len(verts))
        verts.append(Vector((v.x, v.y, FOOT)))
    for j in range(n):
        faces.append((rings[-1][j], foot[j], foot[(j + 1) % n], rings[-1][(j + 1) % n]))
    faces.append(tuple(reversed(foot)))
    obj = k.mesh_object("pool", verts, faces, m["pool"][0])
    k.recalc_normals(obj)
    sample = blurred(load_art(POOL_ART), 1.1)
    values = []
    for v in obj.data.vertices:
        if v.co.z < zc - 0.05:
            values.append(-99.0)
            continue
        c, r = picture(v.co)
        sh = sample(c, r)
        values.append(0.0 if sh is None else sh)
    band_split(obj, values, [(lo, mat) for (lo, _, _), mat in zip(POOL_BANDS, m["pool"])])
    return obj


def rim_stones():
    """The broken stones round the pool, what is left of the boulders, one against the next along its outline: specs of
    STONES (the larger, cracked) and of PEBBLES (the smaller); lower in front of the water than behind it."""
    reach = pool_outline()
    cx, cy = POOL_CENTRE
    rng = random.Random(77)
    at = []
    for j in range(POOL_SEGMENTS):
        a = 2 * math.pi * j / POOL_SEGMENTS
        at.append((cx + math.cos(a) * reach[j], cy - math.sin(a) * reach[j], a))
    large, small, gone, step = [], [], 0.0, 0.0
    for (c, r, a), (c1, r1, _) in zip(at, at[1:] + at[:1]):
        gone += math.hypot(c1 - c, r1 - r)
        if gone < step:
            continue
        gone, step = 0.0, RIM_STEP * rng.uniform(0.8, 1.2)
        front = max(0.0, -math.sin(a))
        big = rng.random() < 0.6
        rx, ry = (rng.uniform(2.5, 3.4), rng.uniform(2.0, 2.7)) if big else (rng.uniform(1.7, 2.2), rng.uniform(1.5, 1.9))
        h = (rng.uniform(4.6, 6.4) if big else rng.uniform(3.6, 4.4)) * (1.0 - 0.3 * front)
        c, r = c + math.cos(a) * 0.45 * rx, r - math.sin(a) * 0.45 * ry
        place = ("t" if r < H / 2 else "b") + ("l" if c < 24 else "m" if c < 48 else "r")
        n = 100 + len(large) + len(small)
        if big:
            large.append((place, c, r, rx, ry, h, rng.uniform(-40, 40), 14, n, rng.choice([SMALL, SMALL_B, SMALL_C])))
        else:
            small.append((place, c, r, rx, ry, h, n))
    return large, small


def blurred(art, sigma):
    """The art's shades blurred (a gaussian sigma pixels wide), only its own pixels counted (normalized convolution):
    a function of picture positions (column, row of pixel corners) -> shade (None where it has no pixels near)."""
    radius = int(math.ceil(2.5 * sigma))
    xs = np.arange(-radius, radius + 1)
    g = np.exp(-0.5 * (xs / sigma) ** 2)
    g /= g.sum()
    have = (art >= 0).astype(float)
    vals = np.where(art >= 0, art, 0).astype(float)

    def conv(a):
        a = np.pad(a, radius)
        a = np.apply_along_axis(lambda row: np.convolve(row, g, mode="valid"), 0, a)
        return np.apply_along_axis(lambda row: np.convolve(row, g, mode="valid"), 1, a)
    num, den = conv(vals * have), conv(have)
    hgt, wid = art.shape

    def sample(c, r):
        x, y = c - 0.5, r - 0.5
        x0, y0 = int(math.floor(x)), int(math.floor(y))
        fx, fy = x - x0, y - y0
        acc_n = acc_d = 0.0
        for dy, wy in ((0, 1 - fy), (1, fy)):
            for dx, wx in ((0, 1 - fx), (1, fx)):
                yy, xx = min(max(y0 + dy, 0), hgt - 1), min(max(x0 + dx, 0), wid - 1)
                acc_n += wy * wx * num[yy, xx]
                acc_d += wy * wx * den[yy, xx]
        return acc_n / acc_d if acc_d > 0.05 else None
    return sample


# --- Whole -------------------------------------------------------------------------------------------------------

def materials():
    def grey(i):
        return k.material("pit_rock", palette=i, metallic=0.0, roughness=ROUGHNESS)
    m = {i: grey(i) for i in range(0x02, 0x0c)}
    m["cap"] = k.material("pit_rock_inside", palette=0x04, metallic=0.0, roughness=0.7)
    pal = k.level_palette()
    m["pool"] = [k.material("pit_pool", palette=i, metallic=0.0, roughness=0.12, emission=pal[i], emission_strength=e)
                 for _, i, e in POOL_BANDS]
    return m


def weathered_stones(m, pebbles, more=(), shades=None):
    """The stones and pebbles at the heap's foot (and more stones), painted and weathered: light tops, dark feet, dark
    cracks; in shades, the lightest and darkest grey."""
    lo, hi = shades or STONE_RANGE
    blocks, cores = [], []
    for i, spec in enumerate(list(STONES) + list(more)):
        some, dark = stone_objects(i, spec, m)
        blocks += some
        cores += dark
    small = [o for o in (pebble_object(spec, m) for spec in pebbles) if o is not None]
    paint_faces(blocks + small, load_art(ROCKS_ART), m, stone_value, (lo, hi))
    for i, obj in enumerate(blocks):
        pa.roughen(obj, spacing=2.4, amount=0.14, seed=i + 1)
    darken(blocks, m, [(height_field, STONE_GROUNDED)], lo)
    return blocks + small + cores


STONE_RANGE = (0x03, 0x0a)
PIT_RANGE = (0x03, 0x09)                   # (the pool's six blues, these seven and the cut's: the game's 15 materials)
STONE_GROUNDED = [(0.7, 3), (1.6, 1)]      # this low over the ground: this many shades darker


def build_look(m, damaged):
    """The whole of a look: its boulders, painted from the picture and weathered, the stones at their foot; damaged, the
    pool, the same stones and the rubble round it."""
    if damaged:
        large, small = rim_stones()
        objs = [pool_object(m)] + weathered_stones(m, PEBBLES + RUBBLE + small, large, PIT_RANGE)
    else:
        lo, hi = 0x02, 0x0b
        blocks, cores = [], []
        for b in BOULDERS:
            some, dark = boulder_blocks(b, m)
            blocks += some
            cores += dark
        paint_faces(blocks, load_art(ROCKS_ART), m, boulder_value, (lo, hi))
        # Weathered stone: the faces rough and uneven, mottled a shade darker in their hollows,
        # darker where the boulders meet and at their feet.
        for i, obj in enumerate(blocks):
            spacing, amount, broad = WEATHER
            pa.roughen(obj, spacing=spacing, amount=amount, seed=i + 1, broad=broad)
            pa.mottle(obj, lambda index: m[index], seed=i + 1, lowest=lo, highest=hi, **MOTTLE)
        darken(blocks, m, [(crevice_field(blocks), CREVICE), (height_field, GROUNDED)], lo)
        objs = blocks + cores + weathered_stones(m, PEBBLES)
    for obj in objs:
        k.smooth(obj, 25.0 if obj.name.startswith(("rock_", "pool")) else 32.0)
    return objs


LOOKS = [("intact", ["holes_rocks_tl", "holes_rocks_tm", "holes_rocks_tr", "holes_rocks_bl", "holes_rocks_bm",
                     "holes_rocks_br"], [1, 3, 5, 39, 41, 43]),
         ("damaged", ["holes_rocks_tl_damaged", "holes_rocks_tm_damaged", "holes_rocks_tr_damaged",
                      "holes_rocks_bl_damaged", "holes_rocks_bm_damaged", "holes_rocks_br_damaged"],
          [7, 9, 11, 45, 47, 49])]
BOXES = [(-36.0, -12.0, 0.0, 28.0), (-12.0, 12.0, 0.0, 28.0), (12.0, 36.0, 0.0, 28.0),
         (-36.0, -12.0, -28.0, 0.0), (-12.0, 12.0, -28.0, 0.0), (12.0, 36.0, -28.0, 0.0)]


def art_mask(*arts):
    return [[any(bool(a[r, c] >= 0) for a in arts) for c in range(W)] for r in range(H)]


def build():
    options = k.args()
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    looks = options.get("looks", "intact,damaged").split(",")
    for label, names, sprites in LOOKS:
        if label not in looks or (only and not any(n in only for n in names) and "whole" not in options):
            continue
        k.reset()
        bpy.context.scene.view_settings.view_transform = "Standard"
        damaged = label == "damaged"
        m = materials()
        objs = build_look(m, damaged)
        triangulate(objs)
        arts = (load_art(POOL_ART if damaged else ROCKS_ART),)
        print("pit rocks %s whole: %d triangles" % (label, mk.triangles(objs)))
        if "check" in options:
            mk.compare("whole (%s) as the camera sees it" % label, view_coverage(objs, W, H), art_mask(*arts))
        if "whole" in options:
            mk.export(objs, options["whole"] + ("holes_rocks_damaged.glb" if damaged else "holes_rocks.glb"))
        if "preview" in options:
            mk.preview(options["preview"] + ("holes_rocks_damaged" if damaged else "holes_rocks"), objs, size=(W, H),
                       scale=8)
        for name, sprite, box in zip(names, sprites, BOXES):
            if only and name not in only:
                continue
            open_box = tuple(None if abs(v) > 30.0 else v for v in box)
            place = name.replace("_damaged", "")[-2:]
            parts = []
            for o in objs:      # each stone whole in its piece; the pool cut into the six, the boulders into the upper three
                if o.name.startswith("stone_"):
                    if not o.name.startswith("stone_%s_" % place):
                        continue
                    part = view_cut(o, (None,) * 4, m["cap"])
                elif damaged:
                    part = view_cut(o, open_box, m["cap"])
                else:
                    part = view_cut(o, (*open_box[:2], None, None), m["cap"]) if place[0] == "t" else None
                    if part is not None and min(part.dimensions) < 1.1:  # (a crumb)
                        part = None
                if part is not None:
                    parts.append(part)
            centre = Vector(((box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0.0))
            mk.transform(parts, Matrix.Translation(-centre))
            bpy.context.view_layer.update()
            drop_unused(parts)
            triangulate(parts)
            piece = join(parts, name)
            piece.data.name = name
            for o in objs:
                o.hide_render = True
            if "check" in options:
                c0, r0 = int(box[0] + 36), int(28 - box[3])
                sub = [row[c0:c0 + 24] for row in art_mask(*arts)[r0:r0 + 28]]
                mk.compare("%s (E %d) as the camera sees it" % (name, sprite), view_coverage([piece], 24, 28), sub)
            mk.report(name, [piece], os.path.join(out, name + ".glb"))
            if "preview" in options:
                mk.preview(options["preview"] + name, [piece])
            data = piece.data
            bpy.data.objects.remove(piece)
            if data.users == 0:
                bpy.data.meshes.remove(data)
            for o in objs:
                o.hide_render = False


if __name__ == "__main__":
    build()
