"""CAMANIS' boss, the flying fortress of sheet b (B in the catalogue): 23 2x2 sprites that the level events lay out as
one 120 x 140 picture, rows spawned 14 ticks apart at vy 2 (28 pixels): 2 4 6 8 at x + 12 ... x + 84 over 39 41 43 45
47 at x ... x + 96, 77-85, 115-123, 154 156 158 160 at x + 12 ... x + 84 (enemies 201-223 of episode 3; the barrels are
224 and 225 in the ground appearance). Polished 2026-10-22; it replaces wave3_ak_boss.py (reliefs inflated from the
pixels and painted pixel by pixel, 28 pixels tall) and wave1_d.py's mast_left / mast_right (b 39 and 47 modelled on
their own before batch AK cut them from the whole boss, unused since). models.cfg: model camanis_boss_<sprite>
enemies/camanis_boss_<sprite>.glb origin for the 23 pieces (unchanged), sprite b <sprite> camanis_boss_<sprite> yaw=0;
the frame and damaged models below.

Where it appears (CAMANIS only; episode 6 does not use it): t 1400, 2500 and 3700 in the sky (link 19, armor 255, at x
128, 28, 128), 5500 on the top layer (x 28) and 5700 in the sky (x 128, link 1), 5900 on the ground for the fight (x
78; its top row on ground2, all link 1, armor 255 until t 6000, then 254 and the boss bar). Every piece of one
appearance shares one link: the game kills them all when one dies and switches them all to their damaged looks when
one is hit down to dlevel 30 (tyrian2.c: the switch spreads to linked enemies with dlevel > 0), so no piece is ever shot
away on its own, and the damaged look is always the whole boss's. Ground pieces leave wrecks (leave_wreck), each piece
its own.

As the sprites and their 4x upscales draw it (the picture's columns and rows; symmetric about the middle of column 59
in coverage, 99.9 %, lit from the upper left): the hull, a wide grey bowl (columns 4-114 of rows 64-137), its deck flat
with a purple wing sloping down each flank (columns 4-17 of rows 70-118, three ribs across it at rows 84-88), a grey
spar and pipes along the crease (columns 18-27 of rows 70-112), the gun port's housing on the deck beside each tank's
bend (columns 24-33 of rows 84-96, its hatch columns 25-31 of rows 89-94), curved plates overlapping round the heart
under it (columns 26-41 of rows 96-107), a ring of plates round the deck's front, the front rolling down to the rim
(rows 129-137); the two barrels lying in dark slots (columns 49-53 of rows 109-121) with their red lamps in housings at
the muzzles (rows 119-129) either side of the nose of the keel that comes down over the machinery (columns 55-63 of
rows 90-121). On the hull the two dark blue tanks (columns
33-52 and 66-85), glossy, running down the screen from under the engine hoods into the heart they turn into (rows
72-103): two bulging lobes over the turns (rows 72-82), a dip between them where the gap between the tanks closes
(row 74), a dark basin inside the rim, the machinery in it (a vent, a grid plate and a block, columns 51-67 of rows
82-103). On each tank a clamp of four grey plates (rows 28-44), a ribbed panel on its upper left (rows 57-71), a rail on
its inner side (column 54 of rows 43-59), a grey collar where it goes in under its hood (rows 15-19), a dark seam where
it meets the heart (row 71). The hoods (columns 21-55 of rows 0-34, mirrored): dark grey wedges, a flat top with three
red vents across its back and a grille (columns 33-48 of rows 1-13), a long chamfer down its outer side, a steep inner
flank, the front sloping down the screen into the purple skirt the tank comes out of (rows 13-33). Beside each tank a
glowing blue lamp (columns 24-31 of rows 47-69) on a purple mount. On the hull's back corners two antenna masts each
side (columns 12-18 of rows 29-81 and 1-9 of rows 45-81): a foot (the inner one a wide block), a neck, a body with a
valve on its outer side, a collar and a beaded tip.

Built as a CAD modeller would (polish_machine_kit): the hull a prism of its outline whose top and underside are cut on
a pixel grid and moved to their surfaces (the flat deck, a dark bed under its plates, a belly curving down to 3.4 under
it), flat stretches dissolved again, its slots cut by exact booleans, plates with curved tops laid on it (shell,
hull_plates); the tanks lofted superellipses (half-width 10.6, half-height 6.2, axis 4.4 over the base); the heart a
heightfield over its outline (the tanks' profile in from its rim, the basin 3 lower inside, the lobes 0.7 higher); the
hoods prisms of their plan cut by the planes of their top, front, chamfer and flank, bevelled, their vents and grille
cut in, slats in the vents; plates and ribs curved over the tanks; the masts turned about axes leaning back up the
screen (7.5 and 11.7 degrees, their tips 10 and 8.8 over the base: the sprite draws them standing up, the game's camera
then sees them where it does); the lamps half-sunk ellipsoids with a light glint at their upper left; the machinery and
the housings bevelled boxes, the keel a lofted beam. Faces are painted by how they face the sun (smooth bands along the
light for the tanks, the heart and the lamps). The left half's parts are built and the right's built the same way and
mirrored about x = -0.5 (each side its own: the ports and lamps differ between the frames, the damage between the
sides); the hull's body, the tanks, the heart, the machinery and the keel are built whole. Each look is built whole and
cut along the sprites' edges (polish_coral_manta.cut: the pieces keep the whole's shading across the cuts, their caps
dark), each piece moved so that its sprite's centre is its origin, its parts joined into one mesh and triangulated (the
same output with and without --check, run after run).

Heights: z from -3.4 (the belly) to 13.2 (the hoods' slats; their tops 12.6, the keel 12.4, tanks 10.6, heart 11.3,
masts 11.6), over the layer it is drawn on: in the sky (22 + the terrain's headroom) its hoods reach 3.2 over
background 3's plane (CAMANIS' background 3 only has small grey flecks) and stay 8.8 under the player's; on the top
layer the player flies through its upper parts, as the 2D game draws the boss over the ship; on the ground (the fight)
its pieces stand at their origin 4 over the terrain (no height= needed: the belly 0.6 over the ground), the game
lifting the 23 pieces onto one height, the terrain's under their middle (render_gpu.c compute_object_lifts).

The guns' frames (animate 2: they play when the guns fire; no other enemy, launched ones included, shows these
sprites), frame models of their pieces: the left port (117; enemy 216: 117 195 233 271 197 235 273 and back) slides its
hatch towards the tank, into the housing (195: 2 pixels, 233: 4, 271: 6 with a dim red fire in the pit), then the fire
grows (197 red, 235 orange, 273 white-hot: camanis_boss_195 ... _273); the right port (121; enemy 218: 121 121 121 199
237 275 201 and back) shows only the fire growing in the dark (the sprites draw the right side in shadow and no hatch
sliding): its frames are the hatch open, the fire 199 dim, 237 red, 275 orange, 201 white-hot; the barrels (156, 158;
enemies 221, 222, 224, 225: 156 191 229 267 229 191 156) only heat their lamps: 191 and 229 are the same pixels
(camanis_boss_191 for both; camanis_boss_193 for the right's 193 and 231), 267 (269) hottest.

Its damaged look (dgr, all pieces at once): seven damaged sprites are their intact sprites' pixels unchanged (12 is 2
drawn a pixel higher; 49 = 39, 51 = 41, 53 = 43, 55 = 45, 208 = 47, 91 = 81): their sprite lines take the intact
models. The other sixteen (14 16 18, 87 89 93 246, 125 127 129 131 284, 164 166 168 170: camanis_boss_<dgr>) are the
pieces of the damaged whole, which the damaged sprites draw differently pixel by pixel (DAMAGE, below): the hull's
plating smashed in over its left (columns 13-42 of rows 69-135) and its lower right (columns 50-100 of rows 98-136),
torn and burnt, debris in the craters, embers in cracks down its right (columns 82-96 of rows 70-100) and across its
lower half; the left hood's inner flank cracked with embers (columns 47-55 of rows 8-21); the right hood burnt over its
top (columns 66-87 of rows 5-14), embers in it, its outer chamfer torn away (columns 86-91 of rows 5-16); the right
outer mast's casing blown off its core (rows 58-70), the wing's purple plating torn up between the right masts' feet;
the right tank's ribbed panel smashed; the left port and the keel's nose shot away, the right barrel broken off, the
left spar and pipes along the crease broken. How: the map blurred into how smashed each point is, faded out towards the
pieces that keep their intact look (SEAM_FADE, so that a damaged piece meets an intact neighbour exactly); the hull's
top pressed in by it (DENT, with noise), faces charred by it (mottled black, 0x02, 0x04, 0x06); small parts shot away
where it is high; the hood's flank cut away by an exact boolean over the gone pixels (each run of rows its own cutter);
seeded debris chunks and ember cracks (0x76 at 0.4) laid on the surface.

Materials (palette indices; at most 15 a piece): greys 0x01 0x02 0x04 0x06 0x08 0x09 0x0b; purples 0x54 0x57 0x5a 0x5c;
the tanks 0x32 0x34 0x36 0x39 (emission 0.04-0.12, so the glossy blue does not read black from the game's camera) and
their glint 0x3d (0.25); the lamps 0x97 (0.32) and their glint 0x8b (0.4); the vents 0x72 (0.2); the barrels' lamps
0x76 (0.4), 0x78 (0.5), 0x7b (0.6); the ports' fire 0x72 (0.3), 0x75 (0.4), 0x78 (0.45), 0x7a (0.5) round cores 0x7c
(0.55), 0x7e (0.6); the embers 0x76 (0.4).

The tanks' straight runs and the hoods, 2026-12-19 (the critic's finding on rules 1163, 1164, 1167 and 1169,
camanis_boss_4, _6, _41 and _45: the tank under each hood a matt drum of flat facets with a white crescent laid on
its top, the hood a light grey block with two thin lines, the column under the clamp a flat-sided blue prism; the
sprite has a glossy blue tank with a soft white shine under a dark grid of panels). The straight runs were painted in
the heart's bands by how they face the sun (TANK_BANDS): on a straight tube those are strips down its whole length,
and band_split makes the faces again, flat, so every face showed as a facet. Now (run_shine) a run is one dark blue
(0x34), shaded smooth again after the split, with a single lighter streak (0x36, a core of 0x39) along the line that
faces the sun (TANK_STREAK) and a round shine on its end under the hood where the sprite draws one (TANK_SHINE: 0x36,
0x39 and a core of 0x3d glowing 0.25, in rings; the game's own highlight on so dark a blue is too faint to read as a
shine); the loft's rings every pixel along it (they were every two). The heart is as it was. The white crescent was
the collar's top, light all the way round the tank: the collar is dark now but for the grey nub the sprite draws at
the tank's top (COLLAR_NUB, columns 42-44). The hood's flat top is 0x06 (it was 0x08: the sprite's is 0x05-0x07)
and its grille has the sprite's second line down (GRILLE_DOWN_2, column 37): two lines across, two down. The
silhouettes are as they were (the whole 0.973). The pieces that changed, exported: camanis_boss_2 4 6 8 39 41 43 45
47 79 81 83 and the damaged look's 14 16 18 89 93 (15 materials a piece at most); the others came out byte for byte
as before.

The hull as a bowl of plates, 2026-12-22 (the critic's finding on rules 1162, 1165, 1168 and 1176-1184: the wings, the
skirt round the heart and the rim flat faces with lines drawn on them, the machinery one plain box, the lamps lying on
the deck, the hoods' purple flanks and the tanks bare). The hull's top is no longer one surface cut by lines: its body
is a flat deck and a dark bed, and what the sprite draws lies on it as plates with curved tops at different heights,
their seams real gaps over the bed. All of them are laid out about the bowl's middle (BOWL_ROW: bowl_at gives a point's
angle and how far in from the outline it is), so the pieces meet by themselves:
- the rim, a panel between each two seams (RIM_SEAMS), rolling down to the outline as a quarter of an ellipse, two
  rivets a panel; inside it the ring plate (RING_*), crowned; between that and the heart three curved plates, the inner
  over the outer, following the heart's outline (COLLARS). The critic's dished oval was the old model's scoop: the
  sprite's dark line there is the edge of a plate over the next;
- the wing, a shell from 1.3 at its outer edge to 6.3 at the spar (wing_z) in three panels, its ribs steps on it;
  the spar a rounded beam to 8.2 in four lengths, two pipes with clips beside it;
- the keel over the machinery (KEEL), rounded, 12.4 at its top, with two pairs of ribs reaching to the tanks' sides, its
  front end the nose between the barrels; the barrels thicker, each lamp in a housing with a visor (LAMP_HOUSE), louvres
  beside it; three grips on the ports' hatches;
- the hoods' outer flanks swell to a rounded leading edge (HOOD_LEFT_SWELL), with panels, and the purple skirt is a
  cowl of three strips swelling round the tank (COWL_*); the vents' slats stand up;
- the tanks have straps, the rail its clips, and a soft light line down their shadow side (TANK_RIM). The dark between
  the tanks stays open (the critic asked for a grating): the sprite shows the level there;
- the heart's mesh follows its outline in rings (it was a pixel grid, whose steps showed as teeth along its edge and
  as white triangles in its glare), its bands painted from the surface's own slope (paint_heart).
The painted glints of the tanks and the blue lamps are rough now (0.4; 0.12 and 0.1 before): as mirrors they threw the
sun back at some places of the screen, a white flare under the game's bloom.
The right half's plates are a shade darker than the left's (shade_side), as the sprites draw them. In the damaged look
the same plates are pressed in, charred and shot away. Sizes, origins and the pieces are as they were.
Round 3, the same day (found while looking at the damaged boss in play): its embers were a red square tile for each red
pixel of the sprites; they are thin cracks winding through those parts now (embers). Only damaged pieces changed.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera (z = 0 the base, on
its layer); the whole's origin is the middle of the picture (60, 70): column c's left edge is x = c - 60, row r's top
edge y = 70 - r; a piece whose sprite's top left corner is (c0, r0) has its origin at (c0 - 48, 56 - r0).

Replaces wave3_ak_boss.py (all of it: the boss is all it builds; nothing imports it) and wave3_ak_art.py (BOSS,
BOSS_DMG, BOSS_LIT: read only through wave3_ak_kit.frame() for wave3_ak_boss.py): delete both, and take frame() and
the import of wave3_ak_art out of wave3_ak_kit.py, which stays (wave3_an_kit.py and wave3_ap_kit.py use its patched,
dent, debris and pipe); and wave1_d.py's masts (its section "# --- The masts of CAMANIS": mast() and the two model()
registrations, and the docstring's mast line; models.cfg's model mast_left / mast_right lines and their GLBs).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes of the wholes
and of each piece against enemy_B.png), --preview <prefix> (the wholes' top and 3/4 views; --pieces 1 also each
piece's), --only <model,...> (models to export; "none": none), --whole <file.glb> (the uncut intact and damaged boss as
well, for looking at: <file>.glb and <file>_damaged.glb), --stats 1 (each piece's largest parts).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, geometry, noise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402
from polish_deli_boss import join, drop_unused  # noqa: E402
from polish_coral_manta import cut  # noqa: E402  (savara's cut, the caps' material set as they are made)
from polish_k_pod import triangulate  # noqa: E402
from polish_orb_red import band_split  # noqa: E402

AX = -0.5                      # the mirror axis: the middle of the picture's column 59
LIGHT = Vector((-0.6, 0.6, 1.0)).normalized()   # towards the sun (from the upper left and above)

# The pieces: sprite, the picture's column and row of its top left corner (the 120 x 140 picture the events lay out).
CELLS = {2: (12, 0), 4: (36, 0), 6: (60, 0), 8: (84, 0),
         39: (0, 28), 41: (24, 28), 43: (48, 28), 45: (72, 28), 47: (96, 28),
         77: (0, 56), 79: (24, 56), 81: (48, 56), 83: (72, 56), 85: (96, 56),
         115: (0, 84), 117: (24, 84), 119: (48, 84), 121: (72, 84), 123: (96, 84),
         154: (12, 112), 156: (36, 112), 158: (60, 112), 160: (84, 112)}
# Each piece's damaged look (dgr); the ones whose sprite is the intact one's pixels unchanged reuse its model.
DAMAGED = {2: 12, 4: 14, 6: 16, 8: 18, 39: 49, 41: 51, 43: 53, 45: 55, 47: 208,
           77: 87, 79: 89, 81: 91, 83: 93, 85: 246, 115: 125, 117: 127, 119: 129, 121: 131, 123: 284,
           154: 164, 156: 166, 158: 168, 160: 170}
SAME_WHEN_DAMAGED = (2, 39, 41, 43, 45, 47, 81)


def XE(c):
    """The left edge of the picture's column c (fractions allowed)."""
    return c - 60.0


def YE(r):
    """The top edge of the picture's row r."""
    return 70.0 - r


def MX(x):
    """The mirror image of x about the axis."""
    return 2 * AX - x


def box_of(sprite):
    c, r = CELLS[sprite]
    return (XE(c), XE(c + 24), YE(r + 28), YE(r))


def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# --- The measures (pixel edges of the picture; the left half, mirrored) -----------------------------------------------

Z_DECK, Z_RIM, Z_RIM_LOW, Z_BELLY = 4.4, 0.9, -0.7, -3.4
# The hull's outline, its left half: from the middle of its back (under the tanks' bend) round the back edge (under
# the masts), down the flank and round the bowl to the middle of its front.
HULL_LEFT = [(59.5, 73.6), (54.4, 73.6), (53.0, 64.4), (32.0, 64.4), (31.0, 66.0), (28.0, 67.2), (23.0, 69.6),
             (20.0, 71.1), (18.0, 72.5), (16.0, 74.0), (13.0, 76.0), (10.0, 78.0), (7.0, 79.6), (5.0, 81.0),
             (4.0, 81.8), (4.0, 87.0), (4.6, 92.0), (5.6, 95.8), (6.8, 98.8), (8.0, 101.4), (9.2, 104.0),
             (10.4, 106.6), (11.6, 109.0), (13.0, 111.4), (14.8, 114.0), (16.6, 116.6), (18.6, 119.0),
             (21.0, 121.6), (24.0, 124.6), (27.0, 127.4), (30.0, 129.6), (33.0, 131.4), (36.0, 133.2),
             (39.0, 134.8), (42.0, 136.2), (46.0, 137.4), (52.0, 138.0), (59.5, 138.0)]
WING_EDGE = 17.6                # the crease between the purple wing and the spar (column edge)
# The hull's plates lie on its bowl: measured round its middle (row BOWL_ROW on the axis) by the angle from straight down
# the screen, and by how far in from its outline. The rim: a turned ring that rolls down to the outline (its width and
# its inner edge's height run out towards the wings), the angles of its seams. The ring plate inside it: how wide, its
# height, its seams.
BOWL_ROW = 80.0
RIM_W, RIM_TOP, RIM_ROLL = (1.3, 7.6), (1.4, 4.1), (81.0, 48.0)
RIM_SEAMS = (2.6, 10.0, 18.5, 27.0, 36.0, 45.0, 54.0, 63.0, 72.0, 82.0)
RING_W, RING_TOP, RING_END, RING_SEAMS = 7.0, 5.5, 55.0, (2.6, 18.5, 36.5)
SEAM = 0.5                      # the gaps between plates (pixels)
WING_Z = (1.3, 6.3)             # the wing's shell: its height along the rim and along the spar
WING_SEAM = (0.40, 0.47)        # the shell's seams: how far down it the one across lies, how far in the one along it
# The curved plates that overlap round the heart: how far from the heart they reach, their heights there; from which row
# of the heart's edge round to which column.
COLLARS = [((0.2, 6.2), (8.0, 6.9), 93.6, 47.6), ((5.7, 11.6), (6.4, 5.7), 95.6, 47.4),
           ((11.1, 16.6), (5.3, 4.8), 96.6, 45.6)]
# The spar along the wing's crease: a rounded beam (columns, rows, height), and two pipes beside it (column, rows).
SPAR = (17.9, 22.3, 72.2, 111.4, 8.2)
SPAR_PIPES = [(24.3, 70.4, 99.0, 0.75), (26.5, 69.6, 83.4, 0.6)]

# The tanks: the left one's axis (x), half-width, half-height, the height of its axis, its superellipse power; its
# straight run from inside the hood down to the bend; the bend a half ellipse round the axis (its half-height).
TANK_X, TANK_W, TANK_H, TANK_Z, TANK_P = -17.0, 10.6, 6.2, 4.4, 2.4
TANK_TOP_Y = YE(14.0)
TANK_JOINT_Y = YE(71.6)         # the seam where the straight runs meet the heart
# The heart the tanks turn into (its left half's outline from the dip between the lobes, round the outer side and the
# bottom to the middle), the basin inside its rim (from how far in, to how far in, how deep), its lobes (column, row,
# reach across, reach along, lift).
HEART_LEFT = [(59.5, 74.2), (57.6, 73.4), (55.6, 72.4), (53.4, 71.6), (32.6, 71.6), (32.6, 84.0), (33.2, 87.0),
              (34.2, 90.0), (35.6, 93.0), (37.4, 96.0), (40.0, 98.6), (43.2, 100.6), (47.0, 102.2), (52.0, 103.2),
              (59.5, 103.6)]
HEART_BASIN = (8.0, 12.0, 3.0)
HEART_LOBE = (46.0, 76.0, 8.0, 3.6, 0.7)
TANK_BANDS = [(-9.0, "t2"), (0.3, "t5"), (0.6, "t8"), (0.84, "tb"), (0.96, "glint")]    # the heart's
# The straight runs: dark blue, smooth, a lighter streak where they face the sun (n . LIGHT from the first number up,
# full at the second: a tube along the screen never faces it more than 0.865; its brightness, 0x36 with a core of
# 0x39) and the shine on each one's end under its hood, where the sprite draws it: its middle (columns left of the
# tank's axis, row) and reach; the bands of that brightness.
TANK_STREAK = (0.70, 0.86, 1.5)
TANK_SHINE = (4.5, 24.5, 6.0)
TANK_RIM = (0.74, 0.16)          # the soft line down its shadow side: where (its normal's x) and its reach
RUN_BANDS = [(-9.0, "t5"), (0.9, "t8"), (1.3, "tb"), (1.9, "glint")]

# On the tank: the clamp's plates (columns, rows), the ribbed panel (columns, rows) and its ribs (rows), the rail.
CLAMP_COLS = [(34.8, 40.3), (41.0, 47.6)]
CLAMP_ROWS = [(28.2, 35.9), (37.4, 44.4)]
RIBS = (35.6, 41.6, 56.6, 71.4)
RIB_ROWS = [58.5, 60.5, 62.5, 64.5, 66.5]

# The hood's vents (columns), their rows, the grille's slots (rows; columns) and the slot down it.
VENTS = [(35.0, 38.0), (39.0, 42.0), (43.0, 46.0)]
VENT_ROWS = (0.8, 5.6)
GRILLE_ROWS = [(6.8, 7.7), (8.8, 9.7)]
GRILLE_COLS = (34.8, 47.4)
GRILLE_DOWN = (40.8, 41.6, 6.6, 10.6)
GRILLE_DOWN_2 = (36.9, 37.7, 7.2, 10.6)   # the grid's other line down (the sprite's column 37)
COLLAR_NUB = (42.0, 45.0)       # the collar's grey nub at the tank's top (columns); the rest of it a dark line

# The masts: their axes' columns, profiles [(row, radius)] from the foot to the tip, the heights of their axes at
# the foot and the tip (leaning back up the screen), their valves (row, radius, offset to the left).
MAST_A_COL, MAST_A_Z = 15.5, (3.2, 10.0)
MAST_A = [(80.6, 2.5), (64.0, 2.5), (55.2, 2.5), (54.4, 3.0), (53.0, 3.5),
          (42.6, 3.5), (42.0, 2.6), (41.6, 1.4), (39.0, 1.4), (38.6, 2.5), (36.4, 2.5), (36.0, 1.2), (33.2, 1.2),
          (32.6, 1.55), (31.8, 1.15), (30.4, 1.45), (29.6, 1.0), (28.8, 0.3)]
MAST_A_VALVE = (47.8, 1.5, 5.0)
MAST_A_FOOT = (9.8, 18.4, 64.2, 81.0, 2.2)   # its foot's block: columns, rows, how high it stands over its axis
MAST_B_COL, MAST_B_Z = 6.5, (1.2, 8.8)
MAST_B = [(81.4, 2.4), (70.6, 2.4), (70.0, 3.0), (68.8, 3.5), (58.6, 3.5), (58.0, 2.6), (57.6, 1.4), (55.0, 1.4),
          (54.6, 2.5), (52.4, 2.5), (52.0, 1.2), (49.2, 1.2), (48.6, 1.55), (47.8, 1.15), (46.4, 1.45), (45.6, 1.0),
          (44.8, 0.3)]
MAST_B_VALVE = (62.6, 1.5, 4.0)
MAST_B_TORN = (58.4, 70.6)       # the right one's casing, gone in its damaged look (rows)
# The purple plating torn up between the right masts' feet in the damaged look (columns and rows in the left half's
# frame, height, tilt).
SHARDS = [(5.0, 11.4, 63.6, 70.2, 4.2, 0.55), (5.0, 11.2, 74.6, 83.6, 3.0, 0.3)]

# The lamp (the middle column, row and height of its ellipsoid, its radii), its purple mount (columns, rows).
LAMP = (31.6, 58.1, 3.2, 8.6, 11.5, 6.0)
LAMP_MOUNT = [(28.8, 66.4), (32.4, 66.4), (32.4, 81.6), (28.8, 81.6)]

# The hull's fittings: the ribs across the wing (rows), the gun port's housing (columns, rows, height over the deck) and
# the pit its hatch closes (columns, rows, floor), the barrels' slots.
WING_RIBS = [84.0, 86.1, 88.2]
PORT_HOUSING = (23.6, 33.6, 83.6, 96.4, 1.0)
PORT_PIT = (24.8, 32.4, 88.4, 95.4)
PORT_FLOOR = Z_DECK - 0.8
SLOT = (48.2, 55.8, 108.6, 121.6, 1.4)
# The barrel (its axis' column, rows, height, radius), its lamp's socket (row of its middle, radius), the housing it sits
# in (columns, rows, height) and the louvres beside it (columns, rows), the keel's nose between the barrels.
BARREL_COL, BARREL_ROWS, BARREL_Z, BARREL_R = 51.5, (110.4, 121.0), Z_DECK + 0.7, 1.6
LAMP_ROW, SOCKET_R = 125.0, 2.4
LAMP_HOUSE = (47.7, 55.4, 119.6, 129.4, 7.6)
LOUVRES = (41.6, 47.0, (120.6, 122.6, 124.6))
BARREL_BROKEN = 114.6            # where the right barrel breaks off in the damaged look (row)
# The machinery in the U: the vent, the grid plate and the block under them (columns, rows, top, bevel).
BLOCKS = [(54.8, 64.2, 81.6, 85.4, 11.4, 0.4), (52.8, 66.2, 85.6, 90.2, 11.8, 0.4),
          (51.6, 67.4, 90.8, 103.0, 10.9, 0.9)]
BLOCK_SLOTS = [(0, 55.6, 63.4, 82.8, 83.4), (0, 55.6, 63.4, 84.0, 84.6), (1, 53.4, 65.6, 88.0, 88.6),
               (1, 56.8, 57.4, 85.8, 90.0), (1, 61.6, 62.2, 85.8, 90.0)]
# The keel that runs from the machinery down over the heart's edge to the deck between the barrels: (row, half-width,
# top), its hatch lines (rows); the ribs across it that reach to the heart's flanks (row, half-length, half-width, top),
# the arms it spreads on the deck (columns, rows, height).
KEEL = [(90.7, 3.6, 11.8), (91.4, 4.2, 12.4), (97.0, 4.2, 12.4), (100.0, 3.6, 12.0), (102.8, 3.0, 11.0),
        (105.4, 2.7, 9.2), (108.0, 3.0, 7.8), (110.4, 3.9, 7.4), (119.4, 3.9, 7.0), (120.8, 3.4, 6.4),
        (121.4, 2.6, 5.6)]
KEEL_LINES = [96.2, 101.6, 107.0, 112.6, 117.4]
KEEL_RIBS = [(93.4, 8.9, 1.35, 11.9), (98.6, 8.9, 1.35, 11.6)]
KEEL_ARMS = [(48.6, 55.6, 104.4, 108.2, 6.0)]
CHIN = (55.6, 63.4, 108.6, 121.4)            # the keel's nose (it is shot away in the damaged look)

# The hood (the left one; mirrored): its plan, its flat top, the planes of its front (sloping down the screen from row
# 13), its left chamfer (falling to the left from column 34) and its right flank (from column 48.5).
HOOD_PLAN = [(33.0, 0.6), (48.0, 0.6), (54.9, 7.6), (54.9, 21.6), (37.4, 21.6), (37.6, 30.4), (32.0, 34.6),
             (24.0, 31.8), (21.2, 27.6), (21.2, 25.4)]
Z_HOOD = 12.6
HOOD_FRONT = (13.2, Z_HOOD, 33.0, 6.2)        # row, height; row, height
HOOD_LEFT = (34.0, Z_HOOD, 21.0, 4.6)         # column, height; column, height
HOOD_LEFT_SWELL = 1.7                         # how far that flank swells over its plane (a rounded leading edge)
HOOD_RIGHT = (48.6, Z_HOOD, 55.0, 7.4)
# The purple cowl on its front, round the tank's left: its edges from the hood's flat top (row 13.8) to its foot: the
# outer one along the flank, the inner one along the tank (columns, rows); how far it swells, the seams in it.
COWL_OUTER = [(33.8, 13.9), (29.6, 18.4), (25.4, 22.6), (22.0, 26.2), (24.4, 31.6)]
COWL_INNER = [(46.6, 13.9), (39.6, 16.6), (35.0, 21.0), (32.9, 27.0), (32.6, 34.2)]
COWL_SWELL, COWL_SEAMS = 2.7, (0.36, 0.68)
HOOD_BOTTOM = 3.0


def materials():
    pal = k.level_palette()

    def mat(name, index, metallic, roughness, glow=None):
        if glow:
            return k.material("cboss_" + name, palette=index, metallic=metallic, roughness=roughness,
                              emission=pal[index], emission_strength=glow)
        return k.material("cboss_" + name, palette=index, metallic=metallic, roughness=roughness)
    return {
        "black": mat("black", 0x01, 0.2, 0.5),
        "dark": mat("dark", 0x02, 0.25, 0.55),
        "g4": mat("g4", 0x04, 0.3, 0.5),
        "g6": mat("g6", 0x06, 0.3, 0.48),
        "g8": mat("g8", 0x08, 0.3, 0.45),
        "g9": mat("g9", 0x09, 0.3, 0.42),
        "gb": mat("gb", 0x0b, 0.3, 0.38),
        "p4": mat("p4", 0x54, 0.25, 0.45),
        "p7": mat("p7", 0x57, 0.25, 0.42),
        "pa": mat("pa", 0x5a, 0.25, 0.4),
        "pc": mat("pc", 0x5c, 0.25, 0.4),
        "t2": mat("t2", 0x32, 0.4, 0.28, 0.04),
        "t5": mat("t5", 0x34, 0.4, 0.24, 0.06),
        "t8": mat("t8", 0x36, 0.4, 0.2, 0.08),
        "tb": mat("tb", 0x39, 0.4, 0.26, 0.12),
        "glint": mat("glint", 0x3d, 0.1, 0.42, 0.25),
        "lamp": mat("lamp", 0x97, 0.05, 0.26, 0.32),
        "lamp_hot": mat("lamp_hot", 0x8b, 0.05, 0.4, 0.4),
        "vent": mat("vent", 0x72, 0.1, 0.4, 0.2),
        "red": mat("red", 0x76, 0.05, 0.2, 0.4),
        "red_hot": mat("red_hot", 0x78, 0.05, 0.2, 0.5),
        "red_hotter": mat("red_hotter", 0x7b, 0.05, 0.2, 0.6),
        "glow1": mat("glow1", 0x72, 0.05, 0.3, 0.3),
        "glow2": mat("glow2", 0x75, 0.05, 0.25, 0.4),
        "glow3": mat("glow3", 0x78, 0.05, 0.2, 0.45),
        "glow4": mat("glow4", 0x7a, 0.05, 0.2, 0.5),
        "core3": mat("core3", 0x7c, 0.0, 0.2, 0.55),
        "core4": mat("core4", 0x7e, 0.0, 0.2, 0.6),
        "ember": mat("ember", 0x76, 0.05, 0.6, 0.4),
    }


# --- Helpers ------------------------------------------------------------------------------------------------------

def ccw(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0 else pts[::-1]


def plan(points):
    """A plan in pixel edges (c, r)."""
    return ccw([(XE(c), YE(r)) for c, r in points])


def whole_plan(left):
    """A plan symmetric about the axis from its left half (pixel edges, from the axis at one end to the axis at the
    other)."""
    pts = [(XE(c), YE(r)) for c, r in left]
    right = [(MX(x), y) for x, y in reversed(pts[1:-1])]
    return ccw(pts + right)


def plane_box(name, top, size=90.0):
    """Everything under z = top(x, y) (a thick slab along it), for intersecting with."""
    s = size
    return mk.wedge(name, [(-s, -s), (s, -s), (s, s), (-s, s)], 0.0, top, bottom=lambda x, y: top(x, y) - 400.0)


def linear(a0, z0, a1, z1):
    return lambda a: z0 + (z1 - z0) * (a - a0) / (a1 - a0)


def grid_prism(name, outline, top, bottom, mat, step=1.0):
    """A prism of a plan whose top and bottom faces are cut along a grid (step apart) and moved to top(x, y) and
    bottom(x, y): a solid with curved top and underside, its flat stretches dissolved into few faces again."""
    obj = mk.prism(name, outline, 0.0, 1.0, mat)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    xs = [p[0] for p in outline]
    ys = [p[1] for p in outline]
    x = math.floor(min(xs)) + step
    while x < max(xs):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(x, 0, 0),
                               plane_no=(1, 0, 0))
        x += step
    y = math.floor(min(ys)) + step
    while y < max(ys):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0, y, 0),
                               plane_no=(0, 1, 0))
        y += step
    for v in bm.verts:
        v.co.z = top(v.co.x, v.co.y) if v.co.z > 0.5 else bottom(v.co.x, v.co.y)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.3), use_dissolve_boundaries=False, verts=bm.verts,
                             edges=bm.edges, delimit={"MATERIAL"})
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def shell(name, place, ns, nt, top, mat, edge=0.3, drop=1.6, angle=50.0):
    """A plate with a curved top: place(s, t) -> (x, y) over the unit square (its sides are the plate's sides), its top
    at top(x, y), its edges eased `edge` in and down (round; crisp with an angle under 45), its walls down to `drop`
    under them; closed."""
    def spread(a, b, n):
        length = max(math.hypot(b[0] - a[0], b[1] - a[1]), 1e-3)
        e = min(0.3, edge / length)
        return [0.0, e] + [e + (1.0 - 2.0 * e) * i / n for i in range(1, n)] + [1.0 - e, 1.0]
    ss = spread(place(0.0, 0.4), place(1.0, 0.4), ns)
    ts = spread(place(0.5, 0.0), place(0.5, 1.0), nt)
    a, b = len(ss), len(ts)
    verts = []
    for i, s in enumerate(ss):
        for j, t in enumerate(ts):
            x, y = place(s, t)
            verts.append((x, y, top(x, y) - (edge if i in (0, a - 1) or j in (0, b - 1) else 0.0)))
    loop = [(i, 0) for i in range(a)] + [(a - 1, j) for j in range(1, b)] + \
        [(i, b - 1) for i in range(a - 2, -1, -1)] + \
           [(0, j) for j in range(b - 2, 0, -1)]
    low = {}
    for i, j in loop:
        x, y, z = verts[i * b + j]
        low[(i, j)] = len(verts)
        verts.append((x, y, z - drop))
    faces = [(i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1)
             for i in range(a - 1) for j in range(b - 1)]
    for p, q in zip(loop, loop[1:] + loop[:1]):
        faces.append((q[0] * b + q[1], p[0] * b + p[1], low[p], low[q]))
    for i in range(a - 1):
        ring = [(i, 0)] + ([(0, j) for j in range(1, b)] if i == 0 else [(i, b - 1)])
        ring += [(i + 1, b - 1)] + ([(a - 1, j) for j in range(b - 2, -1, -1)] if i == a - 2 else [(i + 1, 0)])
        faces.append([low[q] for q in ring])
    p, q, r = (Vector(verts[i]) for i in (b + 1, 2 * b + 1, b + 2))
    if (q - p).cross(r - p).z < 0:
        faces = [tuple(reversed(f)) for f in faces]
    return k.smooth(k.mesh_object(name, verts, faces, mat), angle)


def along(points, t):
    """The point of a polyline at t (0 to 1 of its length), smoothed (Catmull-Rom)."""
    n = len(points) - 1
    f = min(max(t, 0.0), 1.0) * n
    i = min(int(f), n - 1)
    u = f - i
    a, b, c, d = (Vector(points[min(max(j, 0), n)]) for j in (i - 1, i, i + 1, i + 2))
    if i == 0:
        a = 2 * b - c
    if i == n - 1:
        d = 2 * c - b
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)


def stud(name, x, y, z, r, mat):
    """A small round rivet."""
    rings = [[Vector((x + r * c * math.cos(math.pi * j / 3), y + r * c * math.sin(math.pi * j / 3), z + h * r))
              for j in range(6)] for c, h in ((1.0, -0.5), (0.95, 0.35))]
    return k.smooth(k.loft(name, rings, mat, end_point=(x, y, z + 0.75 * r)), 60)


def bar_across(name, points, half, mat, segments=6, foot=1.2):
    """A half-round bar along points (each on its crest's line, their heights the crest's), half wide on either side."""
    rings = []
    pts = [Vector(p) for p in points]
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        n = Vector((-t.y, t.x, 0.0)).normalized()
        ring = [p + n * half - Vector((0, 0, half + foot))]
        for j in range(segments + 1):
            a = math.pi * j / segments
            ring.append(p + n * (half * math.cos(a)) + Vector((0, 0, half * (math.sin(a) - 1.0))))
        ring.append(p - n * half - Vector((0, 0, half + foot)))
        rings.append(ring)
    return k.smooth(k.loft(name, rings, mat), 50)


def mirror_about_axis(objects, suffix="_r"):
    """Copies of objects mirrored about x = AX, keeping their shading (corner normals) and materials."""
    flip = Matrix.Translation((AX, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0)) @ Matrix.Translation((-AX, 0, 0))
    out = []
    for obj in objects:
        mk.apply(obj)
        copy = obj.copy()
        copy.data = obj.data.copy()
        copy.name = obj.name + suffix
        bpy.context.scene.collection.objects.link(copy)
        mesh = copy.data
        corner = {}
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                n = mesh.corner_normals[li].vector
                corner[(poly.index, mesh.loops[li].vertex_index)] = (-n.x, n.y, n.z)
        mesh.transform(flip)
        mesh.flip_normals()
        normals = [None] * len(mesh.loops)
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                normals[li] = corner[(poly.index, mesh.loops[li].vertex_index)]
        mesh.normals_split_custom_set(normals)
        out.append(copy)
    return out


def mirrored(objects):
    """objects moved to their mirror images about the axis (mirror_about_axis, the originals removed)."""
    out = mirror_about_axis(objects)
    for obj in objects:
        data = obj.data
        bpy.data.objects.remove(obj)
        if data.users == 0:
            bpy.data.meshes.remove(data)
    return out


def paint_light(obj, m, bands, under=None, keep=()):
    """Faces by how much they face the sun (n . LIGHT), along smooth borders (band_split): bands [(lowest, name)];
    faces turned down (n.z < -0.3) under."""
    mesh = obj.data
    mesh.update()
    names = {m[n].name for n in keep}
    values = [0.0] * len(mesh.vertices)
    count = [0] * len(mesh.vertices)
    for poly in mesh.polygons:
        for vi in poly.vertices:
            values[vi] += poly.normal.dot(LIGHT)
            count[vi] += 1
    values = [v / max(c, 1) for v, c in zip(values, count)]
    band_split(obj, values, [(lo, m[name]) for lo, name in bands])
    if under:
        mk.paint(obj, lambda c, n: m[under] if n.z < -0.3 else None)
    return obj


def bevelled_box(name, x0, x1, y0, y1, z0, z1, mat, bevel, segments=2, angle=35.0):
    obj = mk.box(name, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, mat)
    if bevel > 0:
        mk.bevel(obj, bevel, segments, angle)
    return obj


def paint_faces(obj, m, top, side, lit=None, under="dark", top_min=0.9, lit_min=0.5, keep=()):
    """Faces by how they face: up (n.z > top_min) top, down under, turned to the sun (n . LIGHT > lit_min) lit, the
    others side; faces of the materials named in keep are kept."""
    names = {m[n].name for n in keep}
    mats = obj.data.materials

    def pick(c, n):
        if n.z > top_min:
            return m[top]
        if n.z < -0.3:
            return m[under]
        if lit and n.dot(LIGHT) > lit_min:
            return m[lit]
        return m[side]
    slots = {}
    for poly in obj.data.polygons:
        cur = mats[poly.material_index]
        if cur is not None and cur.name in names:
            continue
        mat = pick(poly.center, poly.normal)
        if mat.name not in slots:
            slots[mat.name] = mk.slot_of(obj, mat)
        poly.material_index = slots[mat.name]
    return obj


# --- The damage ------------------------------------------------------------------------------------------------------
# How the damaged sprites draw the picture differently, pixel by pixel (the top row's read a row lower): (row, first
# column, the run's pixels) with 'x' smashed (much darker), 's' scorched (darker), 'l' lighter (debris, torn edges),
# 'e' embers (red where it was not), '-' gone, '+' new; '.' as it was.
DAMAGE = [
    (5, 68, 'xs'), (5, 87, '-'), (6, 67, 'xxxs'), (6, 86, 's-'), (7, 66, 'xxxxxx'), (7, 83, 'xss---'),
    (8, 50, 'ssss'), (8, 65, 'sxxxxxxxx.xxe.xxxxxss---'), (9, 48, 'seeess'), (9, 66, 'sxxxxx...e.e...l.xss----'),
    (10, 46, 'sxseee.s'), (10, 67, 'sxxxxxxsexe.xxxxxss----'), (11, 45, 'sxxseee.s'),
    (11, 69, 'sxxxxseeesxxxxsss-----'), (12, 45, 'sxxseee.s'), (12, 70, 'ssxxseeesxxxxxss-----'),
    (13, 45, 'sssseeels'), (13, 72, 's.sess.ssss...s-----'), (14, 45, 'ssxseesle'), (14, 87, '-----'),
    (15, 46, 'sss..l.e'), (15, 88, '-----'), (16, 50, 'l.ee'), (16, 89, 'sss'), (17, 51, 'see'), (17, 89, 'lll'),
    (18, 51, 'ses'), (18, 91, 'll'), (19, 51, 'see'), (19, 92, 'l'), (20, 51, 'see'), (20, 93, 'l'), (21, 52, 'se'),
    (21, 93, 'l'), (22, 93, 'l'), (23, 96, '-'), (24, 96, 's-'), (56, 108, '+++.s.+'), (57, 108, '+++l..+'),
    (58, 79, 'sss'), (58, 108, '+l.ll..-'), (59, 78, 'ss'), (59, 108, '+.xxsxs-'), (60, 78, 'xxxxs'),
    (60, 108, '+.xxssx-'), (61, 78, 'ss'), (61, 108, '+.xxl.s---'), (62, 78, 'xxxxs'), (62, 108, '+.xxssx---'),
    (63, 78, 'ss'), (63, 108, '+.xxssx---'), (64, 78, 'xxxxs'), (64, 108, 'llxxssx---'), (65, 78, 'ss'),
    (65, 104, 'ssssll.xxsx---'), (66, 78, 'xxxxs'), (66, 103, 'xxxsxll.x.sx---'), (67, 78, 'xxsss'),
    (67, 102, 'xxxxsxll.s.xx-'), (68, 78, 'xxsss'), (68, 101, 'sxxxxsxll.llsx-'), (69, 23, 's'), (69, 78, 'sssss'),
    (69, 101, 'xxxxxsxll.l..x-'), (70, 22, 'sssxs'), (70, 80, 'sss'), (70, 89, 'e..x.s.e....xxxsxsx.s'),
    (71, 22, 'sxsxxs'), (71, 89, 'e..x.sx.....xxxsxsx'), (72, 17, 's..sxxxxxxx'),
    (72, 86, 'eeeeeeeeeeess..xxxsxsx.s'), (73, 18, 'sxxxxxxxxx'), (73, 88, 'ee..s.sx.ex....xsxsx.x.s'),
    (74, 17, 'xxxxxxxxxxx'), (74, 88, 'eee...sxeex.xx...xsx.x.x'), (75, 18, 'xxxxxxxxxx'),
    (75, 89, 'e.....xesx.xx.s...x.x.xs'), (76, 18, 'xxxxxxxxxx'), (76, 89, 'eee...xees.xx'), (76, 109, 'x.xx'),
    (77, 18, 'xxxxxxxxxx'), (77, 86, 'eeeeee...xeex.xx'), (77, 111, 'xx'), (78, 18, 'xxxxxxxxxs'),
    (78, 88, 'eee....xesx.xx'), (78, 112, 'xs'), (79, 18, 'sxxxxxxxxx'), (79, 89, 'ee....sesx.sx'),
    (80, 19, 'xxxxxxxxxx'), (80, 89, 'ee....sesx.sx'), (81, 19, 'xxxxxxxxxxx.s'), (81, 89, 'e..s..ses..ss'),
    (82, 19, 'xxxxxxxxxxxxx'), (82, 89, 'e.....sesl'), (83, 19, 'sxxxxxxxxxxxx'), (83, 88, 'eeeeeeesesll'),
    (84, 19, 'sxxxxxxxxxxxx'), (84, 89, 'e....ss.ssl'), (85, 19, 'xxxxxxxxxxxxx'), (85, 91, 'sssxx.ss.ll'),
    (86, 19, 'xxxxxxxxxxxx'), (86, 94, 'ss.ss.sl'), (87, 19, 'xxxx.xxxxxx.x'), (87, 95, 's.ss.ss'),
    (88, 19, 'sxxxlsxxxx.xxx'), (88, 95, 's.ss.ss'), (89, 20, 'xxxllxxxxxxxx'), (89, 95, 's.ss..s'),
    (90, 21, 'xxlxxxxxxxxxs'), (90, 97, 'ss.l'), (91, 21, 'sxsxxxxxxxxxx'), (91, 88, 'e...ss...ss.l'),
    (92, 22, 'slxxxxxxxxxxx'), (92, 88, 'e...ss...ss.s'), (93, 22, 'llxxxxxxxxxxx'), (93, 88, 'e..sss.s.ss.s'),
    (94, 23, 'lsxxxxxxxxxxx'), (94, 84, 'eee.e..sss.s.ss.ss'), (95, 22, 'sl..s.sxxxxxxxs'), (95, 84, 'e.eee'),
    (95, 95, 's.ss.s'), (96, 21, 'sxll..llxxxxxxxxs'), (96, 83, 'ee.eee.ss.....ss'), (97, 21, 'sx....ll..s.xxxxxs'),
    (97, 82, 'ee..ee.sss'), (98, 21, 'sxs'), (98, 33, 'xxxxxxs'), (98, 82, 'ee..e.ls'),
    (99, 21, 'sxs..ssssssxxxxxxxs'), (99, 82, 'ee...sl'), (100, 18, 'ss..s..sxxxxxxxxxxxxxxxxs'),
    (100, 81, 'seee.ssl'), (101, 17, 'xxxxs...xxxxxxxxxxxxxxxexxxs'), (101, 73, 'ssss..s.sesesssl'),
    (102, 17, 'xxxxxs..xxxxxxxxxxxxxxxexxxxxs'), (102, 72, 'ssxsssss.xsesss.l'),
    (103, 17, 'xxxxxxs.sxxxxxxxxxeexeeeeeeeexexse'), (103, 67, 'ssssxxxxssxxsexeess..l'),
    (104, 17, 'xxxxxxxxsxxxxxxxxxxxxxeexxxxxxxxss'), (104, 61, 'ssxxxxxxxxssxxxxxxeexxss.ssl'),
    (105, 17, 'xxxxxxxxxxsxxxxxxxxxxxeexxxxxxxss'), (105, 60, 'ssxxxxxxxxs..sxxxxxxsxxs.ssll..l'),
    (106, 17, 'xxxxxxxxxxxsxxxxxxxxxxxxsssss'), (106, 59, 'ssssss.xsxxsssxxxxxxxsssess.sl.l'),
    (107, 17, 'xxxxxxxxxxxxxxxxxxxxxll.xs'), (107, 59, 'sxxss.xxssxxxxxxxxxs.sxeessssl.l'),
    (108, 17, 'ssxxxxxxxxxxxxxxxxxx.sx.xxs'), (108, 59, 'sxxxssxxxsxxxxxxxs..s.eesssssl'),
    (109, 17, 's.xxxxxxxxxxxxxxxxxsxxxsxxxs'), (109, 59, 'sxxxxx.sslssssxxx..sxseeseesslsssss'),
    (110, 19, 'xxxxxxxxxxxxxxxxsxxxxxxxxs'), (110, 59, 'xxxxxx...lssssxxs.ssxxxexseesl.ssssss'),
    (111, 19, 'xxxxxxxxxxxxxxxxxxxxxxxxxs'), (111, 58, 'sxxxxxs.ll.sssxxxx.sxxxxexeeexllsss..s'),
    (112, 20, 'xxxxxxxxxxxxxxxxxxxssxxxs'), (112, 57, 'sxxxxxxs.llsssxxxxssxxxxxexeexxll.ss..s'),
    (113, 20, 'x.xxxxxxxxxxxxxsxxxssxxxs'), (113, 57, 'sxxxxxxs.lsxxsxxxxxsxxxxeexexxsl..ss....+'),
    (114, 20, 's.xxxxxxxxxxxsssxxxxxxxxs'), (114, 57, 'sxxs.ss..lxxxsxxx..sxxxxeexxxll...ss'),
    (115, 22, 'sxxxxxxxxxxslsxxxxxxxxs'), (115, 57, 'sxxx.....lxxxsxx.xxxxxxxxexxxl...ss'),
    (116, 23, 'sxxxxxxxxxss.sxxxxxxxx'), (116, 57, 'sxxxxs...sxxxsxlssxxxxxxxxxxx.l.ssss'),
    (117, 24, 'sxxxxxxxxxs.sxxxxxxxs'), (117, 57, 'sxxxxxxs.sxxllsl.sxxxxxxxexxxsllssxs'),
    (118, 25, 'ssxxxxxxs.sssxxxxxxs'), (118, 57, 'sxxxxxxx.sxxssxl.xxxxxxxeexxsxs...xss'),
    (119, 27, 'll..s...sxssxxxxs'), (119, 58, 'xxxxxxx.ssxxsxssxxeeexeexxs.sss.sx.s'), (120, 27, 'lll.....sxssxxxl'),
    (120, 56, 'ssxxxxxxxsssxxsxxxeeeeeeexxxxxxxxsxsss'), (121, 27, 'l'), (121, 36, 'ss.xxxss'),
    (121, 55, 'sxsxxxxxxss.ssxsxxxxeeeeex...sxxxxxx'), (122, 27, 'l'), (122, 39, 'xxxxx'),
    (122, 55, 'sxsssssss.....sssxxxxee..xxx..xxxxs'), (123, 27, 'l'), (123, 38, 'sxxxx'), (123, 55, 'sxsssssxs'),
    (123, 70, 'ssxxxxexsxxxxxssxxx'), (124, 37, 'sxxxxxs'), (124, 54, 'sxxxxs.sxss.....sssxxxs.xxxxxxxxxxs'),
    (125, 37, 'sxxxxsxxx'), (125, 53, 'ssxxxx..sxxxss...x.sxxxsxxxxxxxxxxs'), (126, 37, 'xxxxxxsxxx'),
    (126, 53, 'xxxxxxll.sssss...ssxxxxxxxxxxxxxsx'), (127, 36, 'xxxxxxxsxxxx.sxxxxxxxxsl....s.sxxxxxxxssxxxxxxxxxsx'),
    (128, 35, 'sxxxxxxxxxxxxxxsxxxxxsxs'), (128, 66, 'ssxxxxs..xxxxxxxxxxxs'),
    (129, 34, 'sxxxxxxxxxxxxxxxl.sssssxxl'), (129, 67, 'sxxxs..sxxxxsxxxxxss'),
    (130, 33, 'sxxxxxxxsxxxxxxxxl.....sxxl'), (130, 66, 'ssxxs.sxxxxxxsxxxxxs'),
    (131, 35, 'ssxsxxsxxxxxxxxx.l....sxx.l..ssxxxs.sxslxxxxsxxxs'),
    (132, 36, 'ssssxs.sssxxxxss.l...ssxx.s.sxxss.sxxxlxxxxsxss'),
    (133, 38, 'sxxs....xxxxxx.ll...sxxsx.sss..sxxxslsxxxsx'), (134, 39, 'sss....sxxxxxs.l...sssss.....ssxxsllxxxs'),
    (135, 47, 'sssssss.....sssl..sssssss.ssss'), (136, 48, 'sssssssl'), (136, 64, 'ssssssss'),
]
DENT = 2.3                       # how deep the smashed plating is pressed in
SEAM_FADE = (0.3, 1.8)           # the damage fades out towards the pieces that keep their intact look


def damage_cells():
    cells = {}
    for r, c0, run in DAMAGE:
        for i, ch in enumerate(run):
            if ch != ".":
                cells[(c0 + i, r)] = ch
    return cells


def blurred(values, sigma):
    """A 120 x 140 grid of values (a dict by pixel), blurred (a Gaussian of sigma pixels)."""
    radius = int(math.ceil(2.5 * sigma))
    kern = [math.exp(-(i * i) / (2 * sigma * sigma)) for i in range(-radius, radius + 1)]
    total = sum(kern)
    kern = [v / total for v in kern]
    grid = [[values.get((c, r), 0.0) for c in range(120)] for r in range(140)]
    rows = [[sum(kern[i + radius] * grid[r][min(119, max(0, c + i))] for i in range(-radius, radius + 1))
             for c in range(120)] for r in range(140)]
    return [[sum(kern[i + radius] * rows[min(139, max(0, r + i))][c] for i in range(-radius, radius + 1))
             for c in range(120)] for r in range(140)]


class Damage:
    """The damaged look's fields over the picture: how smashed each point is (0-1, smooth), fading out towards the
    pieces whose damaged sprite is their intact one; mirror: read on the other side of the axis (for the right half's
    parts, built on the left and mirrored)."""

    def __init__(self, mirror=False):
        self.mirror = mirror
        self.cells = damage_cells()
        weight = {"x": 1.0, "-": 1.0, "e": 0.85, "l": 0.6, "+": 0.5, "s": 0.45}
        self.field = blurred({cr: weight[ch] for cr, ch in self.cells.items()}, 1.1)
        self.keep = [box_of(sp) for sp in SAME_WHEN_DAMAGED]

    def fade(self, x, y):
        best = 1e9
        for x0, x1, y0, y1 in self.keep:
            dx = max(x0 - x, 0.0, x - x1)
            dy = max(y0 - y, 0.0, y - y1)
            best = min(best, math.hypot(dx, dy))
        return smoothstep(SEAM_FADE[0], SEAM_FADE[1], best)

    def S(self, x, y):
        if self.mirror:
            x = MX(x)
        c, r = x + 60.0 - 0.5, 70.0 - y - 0.5
        c0, r0 = int(math.floor(c)), int(math.floor(r))
        fc, fr = c - c0, r - r0
        v = 0.0
        for dc, dr, w in ((0, 0, (1 - fc) * (1 - fr)), (1, 0, fc * (1 - fr)), (0, 1, (1 - fc) * fr), (1, 1, fc * fr)):
            cc, rr = min(119, max(0, c0 + dc)), min(139, max(0, r0 + dr))
            v += w * self.field[rr][cc]
        return v * self.fade(x, y)

    def cell(self, x, y):
        if self.mirror:
            x = MX(x)
        return self.cells.get((int(math.floor(x + 60.0)), int(math.floor(70.0 - y))))

    def dent(self, x, y):
        """How far the plating at (x, y) is pressed in."""
        n = noise.noise(Vector((x / 2.3, y / 2.3, 0.7)))
        return DENT * self.S(x, y) * (0.72 + 0.28 * n)


def char(objects, m, dmg, keep=()):
    """Faces of smashed parts charred (black where smashed most, dark, scorched grey), as the damaged sprites paint
    them; faces of the materials named in keep (glass, fire) left alone."""
    names = {m[n].name for n in keep}
    for obj in objects:
        mats = obj.data.materials
        mw = obj.matrix_world
        slots = {}
        for poly in obj.data.polygons:
            cur = mats[poly.material_index]
            if cur is not None and cur.name in names:
                continue
            c = mw @ poly.center
            v = dmg.S(c.x, c.y)
            if v < 0.22 or poly.normal.z < -0.2:
                continue
            v += 0.25 * noise.noise(Vector((c.x / 1.7, c.y / 1.7, 2.3)))     # mottled, as burnt plating is
            mat = m["black"] if v > 0.98 else m["dark"] if v > 0.72 else m["g4"] if v > 0.48 else m["g6"]
            if mat.name not in slots:
                slots[mat.name] = mk.slot_of(obj, mat)
            poly.material_index = slots[mat.name]
    return objects


def smashed(dmg, x, y, limit=0.62):
    """Whether a small part at (x, y) is shot away."""
    return dmg is not None and dmg.S(x, y) > limit


def debris(m, dmg, surface):
    """Chunks of torn plating lying in the craters (where the sprites draw it smashed or with lighter bits), each a
    small bent plate turned its own way (seeded: the same every run)."""
    rnd = random.Random(11)
    parts = []
    placed = []
    for (c, r), ch in sorted(dmg.cells.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        if r < 64 or ch not in "xl":
            continue
        if rnd.random() > (0.24 if ch == "l" else 0.07):
            continue
        x, y = XE(c) + rnd.uniform(0.2, 0.8), YE(r) - rnd.uniform(0.2, 0.8)
        if dmg.fade(x, y) < 0.99 or any(math.hypot(x - a, y - b) < 3.0 for a, b in placed):
            continue
        z = surface(x, y)
        if z is None:
            continue
        placed.append((x, y))
        size = rnd.uniform(1.4, 3.4)
        chunk = bevelled_box(f"debris{len(parts)}", -size / 2, size / 2, -size * rnd.uniform(0.2, 0.45),
                             size * rnd.uniform(0.2, 0.45), -0.3, rnd.uniform(0.3, 0.8), m["g8"], 0.12, 1)
        turn = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(rnd.uniform(0, 6.28), 4, "Z") @
                Matrix.Rotation(rnd.uniform(-0.5, 0.5), 4, "X") @ Matrix.Rotation(rnd.uniform(-0.5, 0.5), 4, "Y"))
        chunk.data.transform(turn)
        chunk.data.update()
        paint_faces(chunk, m, "g9" if ch == "l" else "g8", "g6", lit="gb", top_min=0.8, lit_min=0.6)
        parts.append(chunk)
    return parts


EMBER_STEP = 0.44                # the cracks' mesh, in pixels
EMBER_REACH, EMBER_EDGE = 0.75, 0.75    # how far a red pixel's heat spreads, and where it ends
EMBER_WIDTH, EMBER_WIND = 0.17, 2.1     # the cracks' width (of the noise they follow) and how tightly they wind


def embers(m, dmg, surface):
    """The embers glowing in the cracks: thin hot cracks winding through the parts the sprites draw red, wider and
    narrower as they go, lying on the plating."""
    cells = [(XE(c) + 0.5, YE(r) - 0.5) for (c, r), ch in sorted(dmg.cells.items()) if ch == "e"]
    corners = {}

    def heat(i, j):
        """How far the raster's corner lies inside the glow (over 0: glowing)."""
        if (i, j) not in corners:
            x, y = i * EMBER_STEP, j * EMBER_STEP
            near = (math.exp(-((x - a) ** 2 + (y - b) ** 2) / (2 * EMBER_REACH ** 2)) for a, b in cells
                    if abs(x - a) < 2.5 and abs(y - b) < 2.5)
            spread = sum(near) - EMBER_EDGE
            crack = abs(noise.noise(Vector((x / EMBER_WIND, y / EMBER_WIND, 5.1))))
            corners[(i, j)] = min(spread, 2.0 * (EMBER_WIDTH * min(1.0, 0.35 + 0.8 * spread) - crack))
        return corners[(i, j)]

    squares = {(int(math.floor(a / EMBER_STEP)) + di, int(math.floor(b / EMBER_STEP)) + dj)
               for a, b in cells for di in range(-5, 7) for dj in range(-5, 7)}
    verts, faces, known = [], [], {}
    for i, j in sorted(squares):
        around = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        outline = []                                    # the glowing part of the square, cut along the crack's edge
        for p, q in zip(around, around[1:] + around[:1]):
            hp, hq = heat(*p), heat(*q)
            if hp > 0.0:
                outline.append(p)
            if (hp > 0.0) != (hq > 0.0):
                t = hp / (hp - hq)
                outline.append((round(p[0] + (q[0] - p[0]) * t, 3), round(p[1] + (q[1] - p[1]) * t, 3)))
        outline = list(dict.fromkeys(outline))
        heights = [surface(a * EMBER_STEP, b * EMBER_STEP) for a, b in outline]
        if len(outline) < 3 or any(z is None for z in heights):
            continue
        for (a, b), z in zip(outline, heights):
            if (a, b) not in known:
                known[(a, b)] = len(verts)
                verts.append((a * EMBER_STEP, b * EMBER_STEP, z + 0.12))
        faces.append([known[v] for v in outline])
    if not faces:
        return []
    return [k.mesh_object("embers", verts, faces, m["ember"])]


# --- The hull -------------------------------------------------------------------------------------------------------

_BOWL = {}


def bowl_radius(angle):
    """How far the hull's outline is from the bowl's middle at an angle from straight down (radians; symmetric)."""
    key = round(abs(angle) * 720 / math.pi)
    if key not in _BOWL:
        outline = whole_plan(HULL_LEFT)
        cx, cy = AX, YE(BOWL_ROW)
        found = []
        for turn in (-0.03, 0.0, 0.03):                 # (smoothed a little: the outline is a polygon)
            a = key * math.pi / 720 + turn
            dx, dy = -math.sin(a), -math.cos(a)
            best = 0.0
            for i in range(len(outline)):
                (ax, ay), (bx, by) = outline[i], outline[(i + 1) % len(outline)]
                ex, ey = bx - ax, by - ay
                det = dx * -ey + ex * dy
                if abs(det) < 1e-9:
                    continue
                r = ((ax - cx) * -ey + ex * (ay - cy)) / det
                u = (dx * (ay - cy) - dy * (ax - cx)) / det
                if r > 0 and -1e-6 <= u <= 1 + 1e-6:
                    best = max(best, r)
            found.append(best)
        _BOWL[key] = 0.25 * found[0] + 0.5 * found[1] + 0.25 * found[2]
    return _BOWL[key]


def bowl_place(angle, inset):
    """The point `inset` in from the outline at an angle (degrees, to the left)."""
    a = math.radians(angle)
    r = bowl_radius(a) - inset
    return AX - r * math.sin(a), YE(BOWL_ROW) - r * math.cos(a)


def bowl_at(x, y):
    """Where a point lies on the bowl: its angle (degrees) and how far in from the outline; None above it."""
    dx, dy = abs(x - AX), YE(BOWL_ROW) - y
    if dy <= 0:
        return None
    a = math.atan2(dx, dy)
    return math.degrees(a), bowl_radius(a) - math.hypot(dx, dy)


def rim_share(angle):
    return smoothstep(RIM_ROLL[0], RIM_ROLL[1], abs(angle))


def rim_width(angle):
    return RIM_W[0] + (RIM_W[1] - RIM_W[0]) * rim_share(angle)


def rim_z(angle, inset):
    """The rim: from its inner edge rolling down to the outline as a quarter of an ellipse."""
    high = RIM_TOP[0] + (RIM_TOP[1] - RIM_TOP[0]) * rim_share(angle)
    u = min(1.0, max(0.0, 1.0 - inset / rim_width(angle)))
    return Z_RIM_LOW + (high - Z_RIM_LOW) * math.sqrt(max(0.0, 1.0 - u ** 2.2))


def ring_z(angle, inset):
    """The ring plate inside the rim, crowned a little and falling outwards."""
    u = min(1.0, max(0.0, 1.0 - (inset - rim_width(angle)) / RING_W))
    return RING_TOP - 0.9 * u * u


def wing_outer(r):
    """The wing's outer edge (x on the left) at row r: just inside the rim."""
    if r <= 81.8:
        return XE(5.0)
    a = math.radians(80.0)
    y = YE(r)
    for _ in range(30):                                 # the angle at which the rim's inner edge reaches this row
        radius = bowl_radius(a) - rim_width(math.degrees(a)) - 0.25
        a = 0.5 * a + 0.5 * math.acos(max(-1.0, min(1.0, (YE(BOWL_ROW) - y) / radius)))
    return AX - radius * math.sin(a)


_WING = [wing_outer(70.0 + 0.5 * i) for i in range(90)]


def wing_z(x, y):
    """The wing's shell over the left half: from its outer edge up to the spar, round (steep at the rim, level at the
    spar); lower where it runs out to a point."""
    f = min(max((70.0 - y - 70.0) / 0.5, 0.0), 88.9)
    i = int(f)
    xo = _WING[i] + (_WING[i + 1] - _WING[i]) * (f - i)
    wide = max(XE(WING_EDGE) - xo, 0.3)
    u = min(1.0, max(0.0, (x - xo) / wide))
    high = WING_Z[0] + (WING_Z[1] - WING_Z[0]) * min(1.0, wide / 10.0)
    return WING_Z[0] + (high - WING_Z[0]) * math.sin(u * math.pi / 2) ** 0.85


def hull_top(x, y):
    """The top of the hull with its plates: the wing, the rim, the ring plate, the flat deck."""
    if x > AX:
        x = MX(x)
    if x < XE(WING_EDGE) and (y > YE(82.0) or x > wing_outer(70.0 - y)):
        return wing_z(x, y)
    at = bowl_at(x, y)
    if at is None:
        return Z_DECK
    angle, inset = at
    width = rim_width(angle)
    if inset < width:
        return rim_z(angle, inset)
    if inset < width + RING_W and angle < RING_END:
        return ring_z(angle, inset)
    return Z_DECK


def bed_top(x, y):
    """The dark bed under the hull's plates, seen in their seams; the flat deck where there are none."""
    if x > AX:
        x = MX(x)
    at = bowl_at(x, y)
    if x < XE(WING_EDGE) + 1.0 or (at is not None and at[1] < rim_width(at[0]) + (RING_W - 1.0 if at[0] < RING_END else
                                                                                  0.0)):
        return max(Z_RIM_LOW + 0.2, min(hull_top(x, y) - 1.1, hull_top(x + 1.0, y) - 1.1))
    return Z_DECK


def outline_distance(outline):
    """distance(x, y) to the polygon's edges."""
    segs = [(outline[i], outline[(i + 1) % len(outline)]) for i in range(len(outline))]

    def dist(x, y):
        best = 1e9
        for (ax, ay), (bx, by) in segs:
            vx, vy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy + 1e-12)))
            best = min(best, math.hypot(x - ax - t * vx, y - ay - t * vy))
        return best
    return dist


def hull_surface(dmg, top=hull_top):
    """The hull's top as built: intact, or with the smashed plating pressed in."""
    if dmg is None:
        return top
    return lambda x, y: max(Z_RIM_LOW + 0.25, top(x, y) - dmg.dent(x, y))


def hull(m, dmg=None):
    """The hull's body: its flat deck and the dark bed its plates lie on (hull_plates), its belly."""
    outline = whole_plan(HULL_LEFT)
    dist = outline_distance(outline)

    def belly(x, y):
        return Z_RIM_LOW - (Z_RIM_LOW - Z_BELLY) * smoothstep(0.0, 16.0, dist(x, y))
    body = grid_prism("hull", outline, hull_surface(dmg, bed_top), belly, m["g8"], step=1.0)
    mk.paint(body, lambda c, n: m["g8"] if n.z > 0.35 and hull_top(c.x, c.y) == Z_DECK and
             bed_top(c.x, c.y) == Z_DECK else m["dark"])
    mk.cleanup(body, dissolve=0.3)
    mk.shade(body, 30.0)
    return body


def heart_edge(first_row, last_col, count=24):
    """The heart's outline from a row on its outer side round to a column at its bottom: points and outward normals."""
    pts = [Vector((XE(c), YE(r))) for c, r in HEART_LEFT[4:]]
    fine = [along(pts, i / 200.0) for i in range(201)]
    fine = [p for p in fine if p.y <= YE(first_row) and p.x <= XE(last_col)]
    out = []
    for i in range(count + 1):
        j = i * (len(fine) - 1) / count
        a = fine[int(j)]
        b = fine[min(int(j) + 1, len(fine) - 1)]
        p = a.lerp(b, j - int(j))
        t = fine[min(int(j) + 9, len(fine) - 1)] - fine[max(int(j) - 9, 0)]
        n = Vector((t.y, -t.x)).normalized()
        out.append((p, n if n.y < 0 else -n))
    return out


def hull_plates(m, dmg=None):
    """The left half's plates on the hull: the rim's panels with their rivets, the ring plate inside it, the two curved
    plates overlapping round the heart, the wing's shell and its ribs, the spar along the crease with its two pipes.
    Their names begin with hp_ (the right half's are painted a shade darker: shade_side)."""
    parts = []
    dense = 1.0 if dmg is None else 1.6                 # (the smashed plating is bent: it needs more points)

    def pressed(top):
        return top if dmg is None else lambda x, y: max(Z_RIM_LOW + 0.3, top(x, y) - dmg.dent(x, y))

    def on_bowl(fn):
        return lambda x, y: fn(*(bowl_at(x, y) or (90.0, 0.0)))
    # The rim: a panel between each two seams, rolling down to the outline (its points closer where it is steeper).
    for i, (a0, a1) in enumerate([(-RIM_SEAMS[0], RIM_SEAMS[0])] + list(zip(RIM_SEAMS, RIM_SEAMS[1:]))):
        gap = math.degrees(SEAM / 2 / 55.0)

        def place(s, t, a0=a0 + gap, a1=a1 - gap):
            a = a0 + (a1 - a0) * s
            w = rim_width(a) - SEAM / 2
            return bowl_place(a, w * (1.0 - math.sin(t * math.pi / 2)) + 0.05)
        panel = shell(f"hp_rim{i}", place, int(4 * dense), int(5 * dense), pressed(on_bowl(rim_z)), m["g8"], edge=0.22,
                      drop=0.9)
        parts.append(paint_faces(panel, m, "g8", "g8", lit="g9", top_min=0.93, lit_min=0.93))
        if a0 < 0 or a1 > 70:
            continue
        for j in (0.2, 0.8):
            a = a0 + (a1 - a0) * j
            x, y = bowl_place(a, rim_width(a) - 1.7)
            if not smashed(dmg, x, y, 0.4):
                parts.append(stud(f"hp_rivet{i}_{j}", x, y, pressed(on_bowl(rim_z))(x, y), 0.55, m["gb"]))
    # The ring plate.
    seams = [(-RING_SEAMS[0], RING_SEAMS[0])] + list(zip(RING_SEAMS, RING_SEAMS[1:] + (RING_END,)))
    for i, (a0, a1) in enumerate(seams):
        gap = math.degrees(SEAM / 2 / 47.0)

        def place(s, t, a0=a0 + gap, a1=a1 - gap):
            a = a0 + (a1 - a0) * s
            return bowl_place(a, rim_width(a) + SEAM / 2 + (RING_W - SEAM / 2) * (1.0 - t))
        panel = shell(f"hp_ring{i}", place, max(3, int((a1 - a0) / 3.2 * dense)), int(3 * dense),
                      pressed(on_bowl(ring_z)), m["g9"], edge=0.35, drop=1.6)
        parts.append(paint_faces(panel, m, "g9", "g6", lit="gb", top_min=0.8, lit_min=0.97))
    # The plates round the heart, the inner over the outer.
    for i, ((d0, d1), (z0, z1), row, last) in enumerate(COLLARS):
        edge = heart_edge(row, last)

        def place(s, t, edge=edge, d0=d0, d1=d1):
            j = s * (len(edge) - 1)
            a, b = edge[int(j)], edge[min(int(j) + 1, len(edge) - 1)]
            p, n = a[0].lerp(b[0], j - int(j)), a[1].lerp(b[1], j - int(j)).normalized()
            q = p + n * (d0 + (d1 - d0) * t)
            return q.x, q.y
        dist = heart_distance()

        def top(x, y, d0=d0, d1=d1, z0=z0, z1=z1):
            u = min(1.0, max(0.0, (dist(x, y) - d0) / (d1 - d0)))
            return z0 + (z1 - z0) * u * u
        plate = shell(f"hp_collar{i}", place, int(11 * dense), int(4 * dense), pressed(top), m["g9"], edge=0.4,
                      drop=2.4 - 0.7 * i)
        parts.append(paint_faces(plate, m, "g9" if i != 1 else "g8", "g6", lit="gb", top_min=0.8, lit_min=0.965))
    # The wing: a shell in three panels, from the back edge under the masts down to its point.
    across, in_from = WING_SEAM

    def wing_place(s0, s1, t0, t1):
        def place(s, t):
            s, t = s0 + (s1 - s0) * s, t0 + (t1 - t0) * t
            ro, rc = 81.6 + (111.6 - 81.6) * t, 73.0 + (111.6 - 73.0) * t
            outer, inner = Vector((wing_outer(ro) + 0.1, YE(ro))), Vector((XE(WING_EDGE), YE(rc)))
            q = outer.lerp(inner, s)
            return q.x, q.y
        return place
    for i, (s0, s1, t0, t1, ns, nt) in enumerate(((0.0, 1.0, 0.0, across - 0.008, 8, 6),
                                                  (0.0, in_from - 0.03, across + 0.008, 1.0, 4, 7),
                                                  (in_from + 0.03, 1.0, across + 0.008, 1.0, 4, 7))):
        panel = shell(f"hp_wing{i}", wing_place(s0, s1, t0, t1), int(ns * dense), int(nt * dense), pressed(wing_z),
                      m["pa"], edge=0.25, drop=1.3)
        parts.append(paint_faces(panel, m, "pa", "p7", lit="pc", top_min=0.6, lit_min=0.97))
    for i, r in enumerate(WING_RIBS):
        x0, x1 = wing_outer(r + 0.6) + 0.7, XE(WING_EDGE) - 0.15

        def place(s, t, x0=x0, x1=x1, r=r):
            return x0 + (x1 - x0) * s, YE(r + 0.6 - 1.2 * t)
        rib = shell(f"hp_rib{i}", place, int(6 * dense), 1, pressed(lambda x, y: wing_z(x, y) + 0.95), m["pc"],
                    edge=0.3, drop=1.2)
        parts.append(paint_faces(rib, m, "pc", "p4", lit="pc", top_min=0.6, lit_min=0.6))
    # The spar: a rounded beam, in lengths (the damaged look loses those that are smashed), and the two pipes.
    c0, c1, r0, r1, high = SPAR
    cuts, mid = [r0, 78.4, 90.0, 101.4, r1], XE((c0 + c1) / 2)
    lengths = list(zip(cuts, cuts[1:]))
    if dmg is not None:                                 # (what is left of each length between the smashed places)
        left = []
        for a, b in lengths:
            step = (b - a) / 4
            whole = [not smashed(dmg, mid, YE(a + step * (j + 0.5)), 0.5) for j in range(4)] + [False]
            start = None
            for j, stands in enumerate(whole):
                if stands and start is None:
                    start = a + step * j
                elif not stands and start is not None:
                    left.append((start, a + step * j))
                    start = None
        lengths = left
    for i, (a, b) in enumerate(lengths):
        parts.append(spar_length(f"hp_spar{i}", mid, (XE(c1) - XE(c0)) / 2, a + 0.12, b - 0.12, high, m,
                                 b > r1 - 0.1))
    for i, (c, a, b, r) in enumerate(SPAR_PIPES):
        lengths = [(a, b)] if dmg is None else [(a + 3.0 * j, min(a + 3.0 * j + 3.0, b))
                                                for j in range(int(math.ceil((b - a) / 3.0)))]
        for j, (a, b) in enumerate(lengths):
            if smashed(dmg, XE(c), YE((a + b) / 2), 0.45):
                continue
            z = Z_DECK + r + 0.1
            pipe = mk.tube(f"hp_pipe{i}_{j}", [(XE(c), YE(b), z), (XE(c), YE(a), z)], r, m["g8"], 10)
            parts.append(paint_faces(k.smooth(pipe, 50), m, "g9", "g6", lit="gb", top_min=0.75, lit_min=0.75))
        for r_ in (a + 3.0, (a + b) / 2, b - 3.0) if dmg is None else ():
            clip = bevelled_box(f"hp_clip{i}_{r_:.0f}", XE(c) - r - 0.35, XE(c) + r + 0.35, YE(r_ + 0.6), YE(r_ - 0.6),
                                Z_DECK - 0.3, Z_DECK + 2 * r + 0.45, m["g6"], 0.25, 1)
            parts.append(paint_faces(clip, m, "g8", "g4", top_min=0.8))
    # The louvres beside the barrel's lamp.
    c0, c1, rows = LOUVRES
    for i, r in enumerate(rows):
        if smashed(dmg, XE((c0 + c1) / 2), YE(r + 0.7), 0.5):
            continue

        def place(s, t, r=r):
            return XE(c0 + (c1 - c0) * s), YE(r + 1.35 - 1.35 * t)

        def top(x, y, r=r):
            return hull_top(x, y) + 0.35 + 0.65 * (YE(r) + 0.0 - y) / 1.35
        bar = shell(f"hp_louvre{i}", place, 2, 1, pressed(top), m["g8"], edge=0.16, drop=1.3)
        parts.append(paint_faces(bar, m, "gb", "g4", lit="gb", top_min=0.6, lit_min=0.7))
    return parts


def spar_length(name, x, half, r0, r1, high, m, last):
    """A length of the spar: a rounded section, its ends eased; the last one's front rounds down to the deck."""
    rings = []
    rows = [(r0, 0.86), (r0 + 0.35, 1.0)]
    if last:
        rows += [(r0 + (r1 - r0) * 0.62, 1.0)]
        rows += [(r1 - (r1 - r0) * 0.38 * math.cos(math.pi / 2 * i / 6), math.cos(math.pi / 2 * i / 6 * 0.93) ** 0.7)
                 for i in range(1, 7)]
    else:
        rows += [(r1 - 0.35, 1.0), (r1, 0.86)]
    low = Z_DECK - 1.2
    for r, share in reversed(rows):                     # (up the screen: increasing y)
        ring = []
        for j in range(13):
            a = math.pi * j / 12
            u = math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a))
            v = math.sin(a) ** 0.62
            ring.append(Vector((x + u * half * (0.35 + 0.65 * share if last else 0.5 + 0.5 * share), YE(r),
                                low + 1.0 + (high - low - 1.0) * v * share)))
        rings.append([Vector((ring[0].x, YE(r), low))] + ring + [Vector((ring[-1].x, YE(r), low))])
    beam = k.smooth(k.loft(name, rings, m["g9"]), 45)
    return paint_faces(beam, m, "g9", "g6", lit="gb", top_min=0.86, lit_min=0.86)


SIDE_SHADE = {"gb": "g9", "g9": "g8", "g8": "g6", "g6": "g4", "pc": "pa", "pa": "p7", "p7": "p4"}


def shade_side(objects, m):
    """The right half's hull plates a shade darker, as the sprites draw them (lit from the upper left)."""
    swap = {m[a].name: m[b] for a, b in SIDE_SHADE.items()}
    for obj in objects:
        if obj.name.startswith("hp_"):
            mats = obj.data.materials
            for i in range(len(mats)):
                if mats[i] is not None and mats[i].name in swap:
                    mats[i] = swap[mats[i].name]
    return objects


# --- The tanks ------------------------------------------------------------------------------------------------------

def tank_ring(p, t, sw=1.0, sh=1.0, inflate=0.0, segments=32):
    across = Vector((t.y, -t.x, 0.0)).normalized()     # to the right of the path
    up = Vector((0, 0, 1))
    ring = []
    for j in range(segments):
        a = 2 * math.pi * j / segments
        c, s = math.cos(a), math.sin(a)
        u = math.copysign(abs(c) ** (2 / TANK_P), c) * (TANK_W * sw + inflate)
        v = math.copysign(abs(s) ** (2 / TANK_P), s) * (TANK_H * sh + inflate)
        ring.append(p + across * u + up * v)
    return ring


def straight_tank(name, x, m):
    """A tank's straight run, from inside its hood down to the seam at the heart (a closed loft)."""
    rings = []
    ys = []
    y = TANK_TOP_Y
    while y > TANK_JOINT_Y + 0.5:
        ys.append(y)
        y -= 1.5
    ys.append(TANK_JOINT_Y)
    for y in ys:
        rings.append(tank_ring(Vector((x, y, TANK_Z)), Vector((0, -1, 0))))
    obj = k.loft(name, rings, m["t5"])
    k.smooth(obj, 50)
    return obj


def heart_outline():
    """The heart's plan (both halves) and which of its edges are open (the seams, where the tanks run on)."""
    pts = [(XE(c), YE(r)) for c, r in HEART_LEFT]
    right = [(MX(x), y) for x, y in reversed(pts[1:-1])]
    outline = pts + right
    open_edges = set()
    for i in range(len(outline)):
        a, b = outline[i], outline[(i + 1) % len(outline)]
        if abs(a[1] - TANK_JOINT_Y) < 1e-6 and abs(b[1] - TANK_JOINT_Y) < 1e-6:
            open_edges.add(i)
    return outline, open_edges


def heart_z(dist, x, y):
    """The heart's top: its rim rounded as the tanks are (their superellipse, from its outline in), the basin inside
    the rim lower, the two lobes over the turns a little higher."""
    d = dist(x, y)
    u = max(0.0, 1.0 - d / TANK_W)
    z = TANK_Z + TANK_H * (1.0 - u ** TANK_P) ** (1.0 / TANK_P)
    r0, r1, depth = HEART_BASIN
    z -= depth * smoothstep(r0, r1, d)
    c, r, rx, ry, lift = HEART_LOBE
    for cx in (XE(c), MX(XE(c))):
        z += lift * math.exp(-((x - cx) / rx) ** 2 - ((y - YE(r)) / ry) ** 2)
    return z


_HEART = {}


def heart_distance():
    """distance(x, y) from the heart's closed edge (its seams with the straight runs are open)."""
    if "dist" not in _HEART:
        outline, open_edges = heart_outline()
        segs = [(outline[i], outline[(i + 1) % len(outline)]) for i in range(len(outline)) if i not in open_edges]
        known = {}

        def dist(x, y):
            key = (round(x, 4), round(y, 4))
            if key not in known:
                best = 1e9
                for (ax, ay), (bx, by) in segs:
                    vx, vy = bx - ax, by - ay
                    t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy + 1e-12)))
                    best = min(best, math.hypot(x - ax - t * vx, y - ay - t * vy))
                known[key] = best
            return known[key]
        _HEART["dist"] = dist
    return _HEART["dist"]


HEART_RINGS = (0.12, 0.42, 0.95, 1.7, 2.7, 3.9, 5.2, 6.6, 8.0, 9.4, 10.8)


def heart(m):
    """The heart, from points on rings in from its edge (closer where it is steeper: a grid's steps showed as a saw's
    teeth along its rim) and a grid between them, triangulated."""
    outline, open_edges = heart_outline()
    outline = ccw(outline)
    dist = heart_distance()
    edge = []
    for i in range(len(outline)):
        a, b = Vector(outline[i]), Vector(outline[(i + 1) % len(outline)])
        n = max(1, int(round((b - a).length / 1.1)))
        edge += [a.lerp(b, j / n) for j in range(n)]
    points = list(edge)

    def add(q, near):
        if inside(outline, q.x, q.y) and all((q - p).length > near for p in points):
            points.append(q)
    count = len(edge)
    for d in HEART_RINGS:
        ring = []
        for i, p in enumerate(edge):
            t = (edge[(i + 2) % count] - edge[i - 2]).normalized()
            q = p + Vector((-t.y, t.x)) * d
            if abs(dist(q.x, q.y) - d) < 0.06 and (d < 5 or i % 2 == 0):
                ring.append(q)
        for q in ring:
            add(q, min(0.24, 0.6 * d) if d < 1 else 0.7)
    x0, x1 = min(p[0] for p in outline), max(p[0] for p in outline)
    y0, y1 = min(p[1] for p in outline), max(p[1] for p in outline)
    for j in range(int((y1 - y0) / 1.5) + 1):
        for i in range(int((x1 - x0) / 1.5) + 1):
            add(Vector((x0 + 1.5 * (i + 0.5 * (j % 2)), y0 + 1.5 * j)), 0.95)
    found = geometry.delaunay_2d_cdt(points, [(i, (i + 1) % count) for i in range(count)], [], 1, 1e-5)
    flat, faces = found[0], [tuple(f) for f in found[2]]
    verts = [(p.x, p.y, heart_z(dist, p.x, p.y)) for p in flat]
    base = len(verts)
    verts += [(p.x, p.y, TANK_Z - 2.0) for p in flat[:count]]
    a, b, c = (flat[i] for i in faces[0])
    if (b - a).cross(c - a) < 0:
        faces = [f[::-1] for f in faces]
    faces += [((i + 1) % count, i, base + i, base + (i + 1) % count) for i in range(count)]
    faces.append(tuple(base + i for i in reversed(range(count))))
    obj = k.mesh_object("heart", verts, faces, m["t5"])
    k.recalc_normals(obj)
    k.smooth(obj, 60)
    return obj


def run_shine(obj, m, axis_x):
    """A straight run's paint: its brightness per point the streak's (0 to 1) or the shine's (3 at its middle, 0 at
    its reach), split into RUN_BANDS along smooth borders; its underside dark."""
    mesh = obj.data
    mesh.update()
    lit = [0.0] * len(mesh.vertices)
    side = [0.0] * len(mesh.vertices)
    count = [0] * len(mesh.vertices)
    for poly in mesh.polygons:
        for vi in poly.vertices:
            lit[vi] += poly.normal.dot(LIGHT)
            side[vi] += poly.normal.x
            count[vi] += 1
    left, row, reach = TANK_SHINE
    sx, sy = axis_x - left, YE(row)
    values = []
    for v, total, turned, n in zip(mesh.vertices, lit, side, count):
        streak = TANK_STREAK[2] * smoothstep(TANK_STREAK[0], TANK_STREAK[1], total / max(n, 1))
        if v.co.z > TANK_Z:      # the soft line down its shadow side (the sprite's columns 51-52)
            streak = max(streak, 1.6 * max(0.0, 1.0 - abs(turned / max(n, 1) - TANK_RIM[0]) / TANK_RIM[1]))
        shine = 3.0 * max(0.0, 1.0 - math.hypot(v.co.x - sx, v.co.y - sy) / reach) if v.co.z > TANK_Z else 0.0
        values.append(max(streak, shine))
    band_split(obj, values, [(lo, m[name]) for lo, name in RUN_BANDS])
    mk.paint(obj, lambda c, n: m["t2"] if n.z < -0.3 else None)
    k.smooth(obj, 50)        # (band_split makes the faces again, flat: every face of the run showed as a facet)
    return obj


def paint_heart(obj, m):
    """The heart in its bands by how its surface faces the sun (its own slope at each point, not its faces': their
    borders were ragged), the basin's floor dark."""
    dist = heart_distance()
    r0, r1, depth = HEART_BASIN
    floor = TANK_Z + TANK_H - 0.6 * depth
    values = []
    for v in obj.data.vertices:
        x, y, e = v.co.x, v.co.y, 0.35
        if v.co.z < TANK_Z - 1.0:
            values.append(-1.0)
            continue
        n = Vector((heart_z(dist, x - e, y) - heart_z(dist, x + e, y), heart_z(dist, x, y - e) - heart_z(dist, x, y + e),
                    2 * e)).normalized()
        value = n.dot(LIGHT)
        if dist(x, y) > r0 - 1.0:
            value = min(value, TANK_BANDS[1][0] + 0.45 * (v.co.z - floor))
        values.append(value)
    band_split(obj, values, [(lo, m[name]) for lo, name in TANK_BANDS])
    return k.smooth(obj, 60)      # (band_split makes the faces again, flat)


def tanks(m):
    parts = [straight_tank("tank", TANK_X, m), straight_tank("tank_r", MX(TANK_X), m), heart(m)]
    # The straight runs: one dark blue, smooth shaded (painted in the heart's bands by how they face the sun, a run
    # was strips of four blues down its length under a white one: a flat-sided prism), a single lighter streak along
    # the line that faces the sun, and a round soft shine on the end under the hood.
    for o, x in zip(parts[:2], (TANK_X, MX(TANK_X))):
        run_shine(o, m, x)
    paint_heart(parts[2], m)
    # The seams where the tanks meet the heart: dark bands round them.
    for i, x in enumerate((TANK_X, MX(TANK_X))):
        band = k.loft(f"tank_seam{i}", [tank_ring(Vector((x, y, TANK_Z)), Vector((0, -1, 0)), inflate=0.22)
                                       for y in (TANK_JOINT_Y + 0.7, TANK_JOINT_Y - 0.5)], m["t2"])
        parts.append(k.smooth(band, 50))
    return parts


# --- The hoods ------------------------------------------------------------------------------------------------------

def hood_front(x, y):
    r0, z0, r1, z1 = HOOD_FRONT
    return linear(YE(r0), z0, YE(r1), z1)(y)


def hood_left(x, y):
    """The hood's left flank: from the flat top down to the leading edge, swelling (a rounded shoulder)."""
    c0, z0, c1, z1 = HOOD_LEFT
    t = min(1.15, max(0.0, (XE(c0) - x) / (c0 - c1)))
    return linear(XE(c0), z0, XE(c1), z1)(x) + HOOD_LEFT_SWELL * math.sin(math.pi * min(t, 1.0)) ** 0.9


def hood_right(x, y):
    c0, z0, c1, z1 = HOOD_RIGHT
    return linear(XE(c0), z0, XE(c1), z1)(x)


def hood_z(x, y):
    """The (left) hood's unbevelled top over (x, y)."""
    return min(Z_HOOD, hood_front(x, y), hood_left(x, y), hood_right(x, y))


def torn_away(dmg, rows):
    """Cutters over the pixels the damaged sprites draw gone (in the side's own frame), rows r0..r1: for each run of
    rows, per row from outside the part to the last gone pixel, the inner edge ragged as the pixels are."""
    spans = []
    for r in range(rows[0], rows[1] + 1):
        cols = [c for c in range(120) if dmg.cell(XE(c) + 0.5, YE(r) - 0.5) == "-"]
        if cols:
            spans.append((r, min(cols), max(cols) + 1))
    runs = []
    for span in spans:
        if runs and span[0] == runs[-1][-1][0] + 1:
            runs[-1].append(span)
        else:
            runs.append([span])
    polys = []
    for run in runs:
        left = [(XE(c0) - 6.0, YE(r)) for r, c0, c1 in run] + [(XE(run[-1][1]) - 6.0, YE(run[-1][0] + 1))]
        right = []
        for r, c0, c1 in run:
            right += [(XE(c1), YE(r)), (XE(c1), YE(r + 1))]
        out = []
        for q in left + right[::-1]:      # no repeated points, none on a straight line between its neighbours
            if not out or abs(out[-1][0] - q[0]) > 1e-6 or abs(out[-1][1] - q[1]) > 1e-6:
                out.append(q)
        if abs(out[0][0] - out[-1][0]) < 1e-6 and abs(out[0][1] - out[-1][1]) < 1e-6:
            out.pop()
        clean = []
        for i, q in enumerate(out):
            a, b = out[i - 1], out[(i + 1) % len(out)]
            if abs((q[0] - a[0]) * (b[1] - a[1]) - (q[1] - a[1]) * (b[0] - a[0])) > 1e-6:
                clean.append(q)
        if len(clean) >= 3:
            polys.append(ccw(clean))
    return polys


def hood(m, dmg=None):
    body = mk.prism("hood", plan(HOOD_PLAN), HOOD_BOTTOM, 30.0, m["g8"])
    for i, top in enumerate((lambda x, y: Z_HOOD, hood_front, hood_right)):
        mk.boolean(body, plane_box(f"hood_plane{i}", top), "INTERSECT")
    c0, c1 = HOOD_LEFT[0], HOOD_LEFT[2]
    xs = [XE(c1 - 2.0)] + [XE(c1 + (c0 - c1) * i / 9) for i in range(10)]
    flank = [(x, hood_left(x, 0.0)) for x in xs] + [(XE(c0) + 60.0, Z_HOOD), (XE(c0) + 60.0, -20.0), (xs[0], -20.0)]
    mk.boolean(body, mk.prism("hood_flank", flank, -90.0, 90.0, m["g8"], axis="y"), "INTERSECT")
    mk.cleanup(body)
    mk.bevel(body, 0.55, 3, 32.0)
    fy = Vector((0.0, -(HOOD_FRONT[1] - HOOD_FRONT[3]) / (YE(HOOD_FRONT[0]) - YE(HOOD_FRONT[2])), 1.0)).normalized()

    def pick(c, n):
        if n.z < -0.3:
            return m["dark"]
        if n.z > 0.97:
            return m["g6"]           # its flat top (the sprite's 0x05-0x07 between the grille's black lines)
        if n.dot(fy) > 0.97:
            return m["g6"] if c.x > XE(42.0) else m["p4"]     # (the purple cowl lies on it)
        if n.x < -0.12:
            return m["g4"]           # the left flank (its plates lie on it)
        if n.y < -0.5:
            return m["p4"]           # the skirt's foot
        return m["g4"]               # the right flank
    mk.paint(body, pick)
    # The three red vents across its back (rows 1-5) and the grille under them (two slots across, one down).
    cutters = []
    for i, (c0, c1) in enumerate(VENTS):
        cutters.append(mk.box(f"hood_vent{i}", XE(c0), XE(c1), YE(VENT_ROWS[1]), YE(VENT_ROWS[0]) + 2.0,
                              Z_HOOD - 1.0, Z_HOOD + 3.0, m["vent"]))
    for i, (r0, r1) in enumerate(GRILLE_ROWS):
        cutters.append(mk.box(f"hood_grille{i}", XE(GRILLE_COLS[0]), XE(GRILLE_COLS[1]), YE(r1), YE(r0),
                              Z_HOOD - 0.6, Z_HOOD + 3.0, m["black"]))
    c0, c1, r0, r1 = GRILLE_DOWN
    cutters.append(mk.box("hood_grille_down", XE(c0), XE(c1), YE(r1), YE(r0), Z_HOOD - 0.6, Z_HOOD + 3.0, m["black"]))
    c0, c1, r0, r1 = GRILLE_DOWN_2
    cutters.append(mk.box("hood_grille_down2", XE(c0), XE(c1), YE(r1), YE(r0), Z_HOOD - 0.6, Z_HOOD + 3.0,
                          m["black"]))
    for i, torn in enumerate(torn_away(dmg, (0, 30)) if dmg is not None else []):
        cutters.append(mk.prism(f"hood_torn{i}", torn, HOOD_BOTTOM - 2.0, Z_HOOD + 3.0, m["black"]))
    for c in cutters:
        mk.boolean(body, c, "DIFFERENCE")
    mk.cleanup(body, dissolve=0.0)
    mk.shade(body, 30.0)
    parts = [body]
    # The slats in the vents (their floors glow dull red), lit along their tops.
    for i, (c0, c1) in enumerate(VENTS):
        for j in range(2):
            cx = XE(c0) + (j + 1) * (XE(c1) - XE(c0)) / 3
            slat = bevelled_box(f"hood_slat{i}_{j}", cx - 0.24, cx + 0.24, YE(VENT_ROWS[1]) - 0.35,
                                YE(VENT_ROWS[0]) - 0.1, Z_HOOD - 1.0, Z_HOOD + 0.5, m["g8"], 0.16, 1)
            parts.append(paint_faces(slat, m, "gb", "g6", lit="gb", top_min=0.7, lit_min=0.6))
    parts += hood_plates(m, dmg)
    # The collar where the tank goes in under the hood.
    collar = k.loft("tank_collar", [tank_ring(Vector((TANK_X, y, TANK_Z)), Vector((0, -1, 0)), inflate=0.45)
                                    for y in (YE(15.4), YE(17.2), YE(18.2), YE(19.0))], m["g8"])
    k.smooth(collar, 40)
    paint_faces(collar, m, "gb", "g6", lit="g8", top_min=0.8, lit_min=0.6)
    # Only its nub over the tank's top is grey (the sprite's columns 42-44 of rows 17-18); the rest of the ring is the
    # dark line the sprite draws round the tank under the hood (light all the way round, it was a white crescent).
    c0, c1 = COLLAR_NUB
    mk.paint(collar, lambda c, n: None if XE(c0) <= c.x <= XE(c1) or n.z < -0.3 else m["dark"])
    parts.append(collar)
    return parts


def hood_plates(m, dmg=None):
    """The hood's armour: two raised plates on its left flank (the leading edge), the purple cowl swelling on its front
    round the tank, in three strips."""
    parts = []
    out = []
    for r0, r1, top_in, top_out in ((1.5, 13.0, 1.0, 0.0), (13.7, 24.6, 0.0, 0.0)):
        def place(s, t, r0=r0, r1=r1):
            r = r0 + (r1 - r0) * t
            # from the leading edge (the plan's slant from (33, 0.6) to (21.2, 25.4)) in to the flat top's edge or,
            # below it, to the cowl's outer edge
            lead = 33.0 - 11.8 * (r - 0.6) / 24.8 + 1.0
            back = min(33.7, 33.7 - (r - 13.4) * 0.985) if r > 13.4 else 33.7
            return XE(lead + (max(back - 0.5, lead + 0.4) - lead) * s), YE(r)
        out.append((place, r0, r1))
    for i, (place, r0, r1) in enumerate(out):
        if dmg is not None and any(dmg.cell(*place(s, t)) == "-" for s in (0.1, 0.4) for t in (0.2, 0.5, 0.8)):
            continue             # torn off with the flank
        plate = shell(f"hood_plate{i}", place, 5, 4,
                      lambda x, y: min(Z_HOOD - 0.3, hood_left(x, y), hood_front(x, y) + 0.6) + 0.55,
                      m["g6"], edge=0.3, drop=1.0)
        parts.append(paint_faces(plate, m, "g8", "g4", lit="g8", top_min=0.93, lit_min=0.9))
    outer = [Vector((XE(c), YE(r))) for c, r in COWL_OUTER]
    inner = [Vector((XE(c), YE(r))) for c, r in COWL_INNER]
    seams = (0.0,) + COWL_SEAMS + (1.0,)
    for i, (s0, s1) in enumerate(zip(seams, seams[1:])):
        a, b = s0 + (0.018 if i else 0.0), s1 - (0.018 if i < 2 else 0.0)

        def spread(s, t):
            q = along(outer, t).lerp(along(inner, t), s)
            return q, s

        def height(s, t, q):
            swell = COWL_SWELL * math.sin(math.pi * (0.08 + 0.84 * s)) ** 0.8 * smoothstep(0.02, 0.5, t) * \
                (1.0 - 0.75 * smoothstep(0.72, 1.0, t))
            return min(Z_HOOD, hood_front(q.x, q.y)) + 0.45 + max(0.0, swell)
        parts.append(cowl_strip(f"hood_cowl{i}", spread, height, a, b, m))
    return parts


def cowl_strip(name, spread, height, a, b, m, ns=4, nt=9):
    """A strip of the cowl between two of its seams (its own height at each point of its net)."""
    heights = {}

    def place(s, t):
        q, share = spread(a + (b - a) * s, t)
        heights[(round(q.x, 5), round(q.y, 5))] = height(share, t, q)
        return q.x, q.y
    strip = shell(name, place, ns, nt, lambda x, y: heights[(round(x, 5), round(y, 5))], m["p7"], edge=0.28, drop=2.4)
    return paint_faces(strip, m, "pa", "p4", lit="pc", top_min=0.62, lit_min=0.965)


# --- The tanks' fittings ------------------------------------------------------------------------------------------

def tank_surface_z(x, inflate=0.0):
    """The left tank's top over x (its straight run), inflate out from its surface."""
    u = min(1.0, abs(x - TANK_X) / (TANK_W + inflate))
    return TANK_Z + (TANK_H + inflate) * (1.0 - u ** TANK_P) ** (1.0 / TANK_P)


def sleeve(name, x0, x1, y0, y1, lift, mat, step=1.0):
    """A plate curved over the left tank's straight run between columns x0..x1 and y0..y1, lift above its surface (a
    shell 0.45 thick)."""
    rings = []
    y = y0
    ys = []
    while y < y1 - 1e-6:
        ys.append(y)
        y += step
    ys.append(y1)
    for y in ys:
        top, bottom = [], []
        n = max(4, int((x1 - x0) / 0.8))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            top.append(Vector((x, y, tank_surface_z(x, lift + 0.45))))
            bottom.append(Vector((x, y, tank_surface_z(x, lift) - 0.3)))
        rings.append(top + bottom[::-1])
    obj = k.loft(name, rings, mat)
    return obj


def tank_fittings(m, dmg=None):
    parts = []
    # The clamp round the tank (rows 28-44): a band, four plates on it (its grid).
    band = sleeve("clamp_band", XE(32.6), XE(49.6), YE(44.8), YE(27.8), 0.1, m["g4"])
    paint_faces(band, m, "g6", "g4", lit="g6", top_min=0.9, lit_min=0.7)
    k.smooth(band, 35)
    parts.append(band)
    for i, (c0, c1) in enumerate(CLAMP_COLS):
        for j, (r0, r1) in enumerate(CLAMP_ROWS):
            plate = sleeve(f"clamp_plate{i}{j}", XE(c0), XE(c1), YE(r1), YE(r0), 0.55, m["g8"])
            paint_faces(plate, m, "g8", "g6", lit="gb", top_min=0.95, lit_min=0.75)
            k.smooth(plate, 35)
            parts.append(plate)
    # The ribbed panel on the tank's upper left (rows 57-71) and its ribs.
    panel = sleeve("rib_panel", XE(RIBS[0]), XE(RIBS[1]), YE(RIBS[3]), YE(RIBS[2]), 0.1, m["g4"])
    paint_faces(panel, m, "g4", "dark", top_min=0.9)
    parts.append(k.smooth(panel, 35))
    for i, r in enumerate(RIB_ROWS):
        if smashed(dmg, (XE(RIBS[0]) + XE(RIBS[1])) / 2, YE(r), 0.5):
            continue
        rib = sleeve(f"rib{i}", XE(RIBS[0]) + 0.3, XE(RIBS[1]) - 0.3, YE(r + 0.5), YE(r - 0.5), 0.5, m["g8"], step=0.25)
        paint_faces(rib, m, "g9", "g6", lit="gb", top_min=0.95, lit_min=0.7)
        parts.append(k.smooth(rib, 35))
    # The rail along the tank's inner side (column 54, rows 43-59): a pipe with rounded ends in three clips.
    x, z = XE(54.4), TANK_Z + 2.0
    rail = mk.tube("tank_rail", [(x, YE(r), z) for r in (59.6, 59.2, 58.6, 43.4, 42.8, 42.4)], 0.95, m["g8"], 12,
                   radii=[0.35, 0.75, 0.95, 0.95, 0.75, 0.35])
    paint_faces(rail, m, "g9", "g6", lit="gb", top_min=0.8, lit_min=0.6)
    parts.append(k.smooth(rail, 50))
    for i, r in enumerate((45.0, 51.2, 57.2)):
        clip = bevelled_box(f"rail_clip{i}", XE(51.4), x + 1.15, YE(r) - 0.65, YE(r) + 0.65, TANK_Z, z + 1.3, m["g6"],
                            0.3, 1)
        parts.append(paint_faces(clip, m, "g8", "g4", lit="g9", top_min=0.8, lit_min=0.7))
    # The straps round the tank at the clamp's ends, and the ring where its two lengths are joined (rows 51-53).
    for i, (r, wide, proud, name) in enumerate(((27.2, 0.75, 0.75, "g6"), (36.65, 0.5, 0.95, "g4"),
                                                (45.4, 0.75, 0.75, "g6"),
                                                (52.4, 0.55, 0.5, "g4"))):
        rings = [tank_ring(Vector((TANK_X, YE(r) + dy, TANK_Z)), Vector((0, 1, 0)), inflate=out)
                 for dy, out in ((-wide, -0.2), (-wide, proud - 0.25), (-wide + 0.25, proud), (wide - 0.25, proud),
                                 (wide, proud - 0.25), (wide, -0.2))]
        strap = k.smooth(k.loft(f"tank_strap{i}", rings, m[name]), 40)
        parts.append(paint_faces(strap, m, "g8" if name == "g6" else "g6", name, lit="gb" if name == "g6" else "g8",
                                 top_min=0.93, lit_min=0.8))
    return parts


# --- The masts ------------------------------------------------------------------------------------------------------

def lathe_axis(name, profile, base, direction, mat, segments=16):
    """A turned part along an axis from base in direction: profile [(t, radius)] along it."""
    d = Vector(direction).normalized()
    ref = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    a = d.cross(ref).normalized()
    b = d.cross(a).normalized()
    rings = []
    for t, r in profile:
        c = Vector(base) + d * t
        rings.append([c + (a * math.cos(2 * math.pi * j / segments) + b * math.sin(2 * math.pi * j / segments)) *
                      max(r, 0.01) for j in range(segments)])
    return k.loft(name, rings, mat, start_point=Vector(base) + d * profile[0][0],
                  end_point=Vector(base) + d * profile[-1][0])


def mast_frame(col, foot_row, tip_row, foot_z, tip_z):
    """A mast's axis: from its foot (row, height) to its tip; returns (base, direction, scale) where t along the axis
    reaches row r at t = (foot_row - r) * scale."""
    base = Vector((XE(col), YE(foot_row), foot_z))
    tip = Vector((XE(col), YE(tip_row), tip_z))
    d = (tip - base)
    return base, d.normalized(), d.length / (foot_row - tip_row)


def mast_parts(name, col, rows, foot_row, tip_row, foot_z, tip_z, valve, m):
    """A turned mast from its profile [(row, radius)] (foot to tip), a valve on its outer side (row, radius), its
    beads dark."""
    base, d, s = mast_frame(col, foot_row, tip_row, foot_z, tip_z)
    profile = []
    for (ra, rada), (rb, radb) in zip(rows, rows[1:]):
        steps = max(1, int(round(abs(ra - rb) * 2)))
        for i in range(steps):
            f = i / steps
            profile.append(((foot_row - (ra + (rb - ra) * f)) * s, rada + (radb - rada) * f))
    profile.append(((foot_row - rows[-1][0]) * s, rows[-1][1]))
    body = lathe_axis(name, profile, base, d, m["g6"], 16)
    k.smooth(body, 45)
    paint_faces(body, m, "g6", "g4", lit="g9", top_min=0.85, lit_min=0.55)
    parts = [body]
    if valve is None:
        return parts
    vr, vrad, off = valve
    t = (foot_row - vr) * s
    centre = base + d * t + Vector((-off, 0, 0))
    v = mk.ball(name + "_valve", tuple(centre), (vrad, vrad * 1.35, vrad), m["g6"], 16, 8)
    paint_faces(v, m, "g6", "g4", lit="g9", top_min=0.85, lit_min=0.55)
    stem = mk.tube(name + "_valve_stem", [tuple(base + d * t), tuple(centre)], 0.7, m["g4"], 8)
    parts += [v, stem]
    return parts


def mast_foot(m):
    """Mast A's foot: a block on the wing (wider than the mast, as the sprite draws it), its top sloping up with the
    mast, its edges rounded."""
    c0, c1, r0, r1, over = MAST_A_FOOT
    base, d, s = mast_frame(MAST_A_COL, 80.6, 28.6, MAST_A_Z[0], MAST_A_Z[1])
    top = lambda x, y: base.z + over + (y - base.y) * d.z / d.y  # noqa: E731
    foot = mk.wedge("mast_a_foot", plan([(c0, r0), (c1, r0), (c1, r1), (c0, r1)]), Z_RIM - 1.0, top, m["g6"])
    mk.bevel(foot, 0.5, 2, 30.0)
    paint_faces(foot, m, "g6", "g4", lit="g9", top_min=0.9, lit_min=0.55)
    return mk.shade(foot, 35.0)


def masts(m, dmg=None):
    parts = []
    parts += mast_parts("mast_a", MAST_A_COL, MAST_A, 80.6, 28.6, MAST_A_Z[0], MAST_A_Z[1], MAST_A_VALVE, m)
    parts.append(mast_foot(m))
    rows, valve = MAST_B, MAST_B_VALVE
    if dmg is not None and dmg.mirror:
        # The outer mast's casing blown off its core where the damaged sprite draws it gone (rows 58-70), a torn
        # stump of it left at its foot.
        r0, r1 = MAST_B_TORN
        rows = [(r, rad if not (r1 > r > r0) else min(rad, 1.0)) for r, rad in rows]
        rows = sorted(rows + [(r1 - 0.01, 2.7), (r1 - 0.6, 1.0), (r0 + 0.01, 1.0)], key=lambda p: -p[0])
        valve = None
        # Shards of the wing's purple plating torn up between the masts' feet, as the damaged sprite draws them.
        for i, (c0, c1, r0, r1, z0, tilt) in enumerate(SHARDS):
            shard = bevelled_box(f"mast_shard{i}", XE(c0), XE(c1), YE(r1), YE(r0), -0.35, 0.35, m["p7"], 0.15, 1)
            cx, cy = (XE(c0) + XE(c1)) / 2, (YE(r0) + YE(r1)) / 2
            shard.data.transform(Matrix.Translation((cx, cy, z0)) @ Matrix.Rotation(tilt, 4, "X") @
                                 Matrix.Rotation(0.35, 4, "Y") @ Matrix.Translation((-cx, -cy, 0)))
            paint_faces(shard, m, "p7", "p4", lit="pa", top_min=0.85, lit_min=0.6)
            parts.append(shard)
    parts += mast_parts("mast_b", MAST_B_COL, rows, 81.4, 44.6, MAST_B_Z[0], MAST_B_Z[1], valve, m)
    return parts


# --- The lamps -------------------------------------------------------------------------------------------------------

def lamp(m):
    """The blue lamp against the left tank's outer side: half an ellipsoid of glowing glass, its glint at its upper
    left."""
    cx, cy, cz, rx, ry, rz = LAMP
    obj = mk.ball("lamp", (XE(cx), YE(cy), cz), (rx, ry, rz), m["lamp"], 28, 12)
    values = []
    for v in obj.data.vertices:
        dx, dy = (v.co.x - XE(cx)) / rx, (v.co.y - YE(cy)) / ry
        g = math.hypot((dx + 0.42) / 0.4, (dy - 0.18) / 0.45)
        values.append(1.0 - g)
    band_split(obj, values, [(-99.0, m["lamp"]), (0.0, m["lamp_hot"])])
    mk.paint(obj, lambda c, n: m["dark"] if n.z < -0.5 else None)
    k.smooth(obj, 70)
    # Its purple mount along the tank's side, under it and on down to the deck.
    mount = mk.wedge("lamp_mount", plan(LAMP_MOUNT), 0.0, lambda x, y: 5.6 + 0.35 * (x - XE(28.0)), m["p7"])
    mk.bevel(mount, 0.3, 2, 30.0)
    paint_faces(mount, m, "pa", "p4", lit="pa", top_min=0.9, lit_min=0.6)
    return [obj, mk.shade(mount, 35.0)]


# --- The hull's fittings -------------------------------------------------------------------------------------------

def port_shot(dmg):
    c0, c1, r0, r1, h = PORT_HOUSING
    return smashed(dmg, (XE(c0) + XE(c1)) / 2 - 1.5, (YE(r0) + YE(r1)) / 2, 0.55)


def hull_fittings(m, dmg=None):
    """The hull's plates (hull_plates) and the gun port's housing (left; mirrored). Damaged: the housing gone where the
    port is smashed."""
    parts = hull_plates(m, dmg)
    # The gun port's housing (columns 24-33, rows 84-96): a raised block, a pit for the hatch in its top.
    if port_shot(dmg):
        return parts
    c0, c1, r0, r1, h = PORT_HOUSING
    housing = bevelled_box("port_housing", XE(c0), XE(c1), YE(r1), YE(r0), Z_DECK - 1.0, Z_DECK + h, m["g9"], 0.35)
    c0, c1, r0, r1 = PORT_PIT
    pit = mk.box("port_pit", XE(c0), XE(c1), YE(r1), YE(r0), PORT_FLOOR, Z_DECK + 3.0, m["black"])
    mk.boolean(housing, pit, "DIFFERENCE")
    mk.cleanup(housing, dissolve=0.0)
    paint_faces(housing, m, "g9", "g6", lit="gb", top_min=0.9, lit_min=0.6, keep=("black",))
    parts.append(mk.shade(housing, 35.0))
    return parts


# The gun port's looks: the hatch's slide (towards the tank, into the housing) and the fire in the pit (layers of
# material, radius); the frames of the left port (117: 117 195 233 271 197 235 273 and back) and of the right one
# (121: 121 199 237 275 201 and back: the sprites draw no hatch sliding there, only the fire growing in the dark).
PORT_STATES = {"shut": (0.0, []), "slide2": (2.0, []), "slide4": (4.0, []), "dim": (6.0, [("glow1", 1.1)]),
               "red": (7.6, [("glow2", 1.7)]), "orange": (7.6, [("glow3", 2.3), ("core3", 1.25)]),
               "white": (7.6, [("glow4", 2.9), ("core4", 1.8)])}
LEFT_PORT_FRAMES = {195: "slide2", 233: "slide4", 271: "dim", 197: "red", 235: "orange", 273: "white"}
RIGHT_PORT_FRAMES = {199: "dim", 237: "red", 275: "orange", 201: "white"}
# The barrels' lamps: 156 (158) red, 191 and 229 (193, 231) hotter, 267 (269) hottest.
LAMP_FRAMES = {191: ("lamp_l", "red_hot", 156), 267: ("lamp_l", "red_hotter", 156),
               193: ("lamp_r", "red_hot", 158), 269: ("lamp_r", "red_hotter", 158)}


def port_parts(m, state, dmg=None):
    """The left port's hatch and the fire in its pit, as `state` draws them (none where it is smashed)."""
    if port_shot(dmg):
        return []
    slide, fire = PORT_STATES[state]
    parts = port_hatch(m, slide)
    c0, c1, r0, r1 = PORT_PIT
    cx, cy = XE((c0 + c1) / 2), YE((r0 + r1) / 2)
    for i, (name, r) in enumerate(fire):
        ball = mk.ball(f"port_fire{i}", (cx, cy, PORT_FLOOR + 0.1 * i), (r, r * 1.1, r * 0.75), m[name], 24, 10)
        parts.append(k.smooth(ball, 80))
    return parts


def port_hatch(m, slide):
    """The port's hatch slid `slide` towards the tank (into the housing)."""
    c0, c1, r0, r1 = PORT_PIT
    h = PORT_HOUSING[4]
    hatch = bevelled_box("port_hatch", XE(c0) + 0.1 + slide, XE(c1) - 0.1 + slide, YE(r1) + 0.1, YE(r0) - 0.1,
                         Z_DECK + h - 0.75, Z_DECK + h - 0.2, m["g9"], 0.18, 2)
    paint_faces(hatch, m, "g8", "g6", lit="gb", top_min=0.9, lit_min=0.6)
    grips = []
    for r in (r0 + 1.6, r0 + 3.4, r1 - 1.7):
        grip = bevelled_box(f"port_grip{r:.0f}", XE(c0) + 0.9 + slide, XE(c1) - 0.9 + slide, YE(r + 0.45), YE(r - 0.45),
                            Z_DECK + h - 0.5, Z_DECK + h + 0.3, m["g9"], 0.2, 1)
        grips.append(paint_faces(grip, m, "gb", "g6", lit="gb", top_min=0.8, lit_min=0.6))
    return [hatch] + grips


def hull_cuts(m, body):
    """The barrels' slots cut into the hull's deck (both halves)."""
    c0, c1, r0, r1, depth = SLOT
    for side in (1, -1):
        x0, x1 = (XE(c0), XE(c1)) if side > 0 else (MX(XE(c1)), MX(XE(c0)))
        slot = mk.box(f"slot{side}", x0, x1, YE(r1), YE(r0), Z_DECK - depth, Z_DECK + 3.0, m["black"])
        mk.boolean(body, slot, "DIFFERENCE")
    mk.cleanup(body, dissolve=0.0)
    return body


# --- The machinery in the U, the guns ---------------------------------------------------------------------------------

def machinery(m):
    parts = []
    for i, (c0, c1, r0, r1, z1, bev) in enumerate(BLOCKS):
        block = bevelled_box(f"block{i}", XE(c0), XE(c1), YE(r1), YE(r0), TANK_Z, z1, m["g8"], bev)
        paint_faces(block, m, "g8", "g4", lit="g9", top_min=0.9, lit_min=0.55)
        parts.append(mk.shade(block, 35.0))
    # The vent's louvres, the grid plate's slots, the seam across the block: dark grooves across their tops.
    for i, (b, c0, c1, r0, r1) in enumerate(BLOCK_SLOTS):
        z = BLOCKS[b][4]
        slot = mk.box(f"block_slot{i}", XE(c0), XE(c1), YE(r1), YE(r0), z - 0.45, z + 2.0, m["black"])
        mk.boolean(parts[b], slot, "DIFFERENCE")
    for obj in parts:
        mk.cleanup(obj, dissolve=0.0)
        mk.shade(obj, 35.0)
    # The ribs across the block that reach to the heart's flanks: half-round bars bending down at their ends.
    for i, (r, reach, half, top) in enumerate(KEEL_RIBS):
        pts = []
        for j in range(13):
            u = -1.0 + 2.0 * j / 12
            pts.append((AX + reach * u, YE(r), top - 2.6 * max(0.0, abs(u) - 0.62) ** 2 / 0.144))
        rib = bar_across(f"keel_rib{i}", pts, half, m["g8"], segments=8, foot=0.8)
        parts.append(paint_faces(rib, m, "g9", "g6", lit="gb", top_min=0.8, lit_min=0.75))
        for s in (-1, 1):
            parts.append(stud(f"keel_stud{i}{s}", AX + s * 6.4, YE(r), top - 0.25, 0.7, m["gb"]))
    return parts


def keel_at(r):
    """The keel's half-width and height at a row."""
    for (r0, w0, z0), (r1, w1, z1) in zip(KEEL, KEEL[1:]):
        if r <= r1:
            u = max(0.0, (r - r0) / (r1 - r0))
            return w0 + (w1 - w0) * u, z0 + (z1 - z0) * u
    return KEEL[-1][1:]


def keel(m, dmg=None):
    """The rounded keel from the machinery over the heart's edge down to the deck between the barrels, in lengths with
    hatch lines between them, and the arms it spreads on the deck. In the damaged look its nose is shot away."""
    parts = []
    c0, c1, r0, r1 = CHIN
    broken = smashed(dmg, (XE(c0) + XE(c1)) / 2, (YE(r0) + YE(r1)) / 2, 0.55)
    cuts = [KEEL[0][0]] + KEEL_LINES + [KEEL[-1][0]]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        if broken and a > 106.0:
            break
        a, b = a + (0.17 if i else 0.0), b - (0.17 if i < len(cuts) - 2 else 0.0)
        rows = sorted({a, a + 0.3, b - 0.3, b} | {q[0] for q in KEEL if a + 0.5 < q[0] < b - 0.5})
        rings = []
        for r in reversed(rows):
            w, z = keel_at(r)
            if r in (a, b):
                w, z = w - 0.2, z - 0.25
            low = min(z - 2.2, Z_DECK - 0.4 if r > 104.0 else 9.0)
            ring = [Vector((AX + w, YE(r), low))]
            for j in range(15):
                t = math.pi * j / 14
                ring.append(Vector((AX + w * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)), YE(r),
                                    z - 2.0 + 2.0 * math.sin(t) ** 0.6)))
            rings.append(ring + [Vector((AX - w, YE(r), low))])
        length = k.smooth(k.loft(f"keel{i}", rings, m["g9"]), 45)
        parts.append(paint_faces(length, m, "g9", "g6", lit="gb", top_min=0.85, lit_min=0.88))
    for i, (c0, c1, r0, r1, z) in enumerate(KEEL_ARMS):
        for side in (1, -1):
            if smashed(dmg, XE((c0 + c1) / 2) if side > 0 else MX(XE((c0 + c1) / 2)), YE((r0 + r1) / 2), 0.7):
                continue

            def place(s, t, c0=c0, c1=c1, r0=r0, r1=r1, side=side):
                x = XE(c0 + (c1 + 2.0 - c0) * s)
                return x if side > 0 else MX(x), YE(r1 - (r1 - r0) * t)
            arm = shell(f"keel_arm{i}{side}", place, 3, 3,
                        lambda x, y, z=z, c1=c1: z + 1.4 * max(0.0, 1.0 - abs(abs(x - AX) - 3.0) / 6.0), m["g8"], edge=0.4,
                        drop=1.8)
            parts.append(paint_faces(arm, m, "g8", "g4", lit="g9", top_min=0.85, lit_min=0.9))
    return parts


def guns(m, dmg=None):
    """The barrel lying in its slot (the left one) and the socket at its muzzle for its lamp (lamp_lens)."""
    left = []
    bx = XE(BARREL_COL)
    y0, y1 = YE(BARREL_ROWS[1]), YE(BARREL_ROWS[0])
    if smashed(dmg, bx, (y0 + y1) / 2, 0.45):
        y0 = YE(BARREL_BROKEN)       # broken off, a stub left at its back
    z = BARREL_Z
    long, full = y1 - y0, BARREL_R
    barrel = lathe_axis("barrel", [(0.0, 0.01), (0.05, full), (long * 0.18, full), (long * 0.18 + 0.15, full + 0.35),
                                   (long * 0.18 + 1.2, full + 0.35), (long * 0.18 + 1.35, full), (long * 0.68, full),
                                   (long * 0.68 + 0.15, full + 0.35), (long * 0.68 + 1.2, full + 0.35),
                                   (long * 0.68 + 1.35, full), (long - 0.7, full), (long - 0.2, full * 0.7),
                                   (long, 0.01)], (bx, y0, z), (0, 1, 0), m["g8"], 16)
    k.smooth(barrel, 40)
    paint_faces(barrel, m, "gb", "g6", lit="gb", top_min=0.75, lit_min=0.6)
    left.append(barrel)
    left += lamp_house(m, dmg)
    return left


def lamp_house(m, dmg=None):
    """The raised housing at the barrel's muzzle: slanted sides, a round socket for the lamp in its top and a hood over
    the lamp's upper half."""
    c0, c1, r0, r1, top = LAMP_HOUSE
    x0, x1, y0, y1 = XE(c0), XE(c1), YE(r1), YE(r0)
    sx, sy, sr = XE(BARREL_COL), YE(LAMP_ROW), SOCKET_R
    rings = []
    for z, grow in ((Z_DECK - 0.9, 0.6), (Z_DECK + 0.6, 0.5), (top - 0.45, -0.35), (top, -0.8)):
        ring = []
        for j in range(32):
            u, v = mk.superellipse_point(2 * math.pi * j / 32, 4.5)
            ring.append(Vector(((x0 + x1) / 2 + u * ((x1 - x0) / 2 + grow), (y0 + y1) / 2 + v * ((y1 - y0) / 2 + grow), z)))
        rings.append(ring)
    house = k.smooth(k.loft("lamp_house", rings, m["g8"]), 40)
    pit = mk.prism("lamp_pit", [(sx + (sr - 0.35) * math.cos(2 * math.pi * j / 24),
                                 sy + (sr - 0.35) * 1.3 * math.sin(2 * math.pi * j / 24)) for j in range(24)],
                   LENS_Z - 0.3, top + 3.0, m["dark"])
    mk.boolean(house, pit, "DIFFERENCE")
    mk.cleanup(house, dissolve=0.0)
    mk.shade(house, 40.0)
    paint_faces(house, m, "g8", "g6", lit="gb", top_min=0.9, lit_min=0.75, keep=("dark",))
    # The hood: a visor arching over the lamp's upper half, open down the screen.
    rings = []
    for i in range(6):
        u = i / 5
        y = sy + 0.9 + 3.2 * u
        high = 1.75 * math.cos(u * 1.15) ** 0.8
        wide = (sr + 0.35) * (1.0 - 0.42 * u * u)
        outer = [Vector((sx + wide * math.cos(math.pi * j / 12), y, top - 0.45 + high * math.sin(math.pi * j / 12)))
                 for j in range(13)]
        inner = [Vector((sx + (wide - 0.5) * math.cos(math.pi * j / 12), y,
                         top - 0.45 + max(0.05, high - 0.45) * math.sin(math.pi * j / 12))) for j in range(12, -1, -1)]
        rings.append(outer + inner)
    visor = k.smooth(k.loft("lamp_visor", rings, m["g9"]), 45)
    paint_faces(visor, m, "gb", "g6", lit="gb", top_min=0.7, lit_min=0.6)
    return [house, visor]


LENS_Z = LAMP_HOUSE[4] - 0.75    # the lamp's lens sits in its socket


def lamp_lens(m, mat):
    """The (left) barrel's red lamp: a lens in its socket."""
    sx, sy, sr = XE(BARREL_COL), YE(LAMP_ROW), SOCKET_R
    return mk.dome("lamp_lens", (sx, sy), (sr - 0.4, (sr - 0.4) * 1.3, 1.35), LENS_Z, m[mat], 20, 6)


# --- The whole -------------------------------------------------------------------------------------------------------

INTACT = {"port_l": "shut", "port_r": "shut", "lamp_l": "red", "lamp_r": "red", "damaged": False}
GLOWING = ("lamp", "lamp_hot", "glow1", "glow2", "glow3", "glow4", "core3", "core4", "red", "red_hot", "red_hotter",
           "vent")


def build_side(m, port, lamp_mat, dmg):
    """The parts of the boss's left half (the right half is built so and mirrored): the hood, the tank's fittings,
    the masts, the lamp, the hull's fittings, the gun port, the barrel and its lamp; dmg: their damaged look (read on
    the right half for the right one's)."""
    parts = hood(m, dmg) + tank_fittings(m, dmg) + masts(m, dmg) + lamp(m) + hull_fittings(m, dmg)
    parts += guns(m, dmg) + [lamp_lens(m, lamp_mat)] + port_parts(m, port, dmg)
    if dmg is not None:
        char(parts, m, dmg, keep=GLOWING)
    return parts


def inside(poly, x, y):
    hit = False
    for i in range(len(poly)):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % len(poly)]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


def damage_surface(dmg, objects):
    """surface(x, y): the height of the damaged boss's plating at (x, y) for the embers and the debris (the hull
    pressed in, the hoods), or None where they do not go (on the tanks and the heart, off the boss, torn away)."""
    hull_plan = whole_plan(HULL_LEFT)
    heart_plan = heart_outline()[0]
    hood_l = plan(HOOD_PLAN)
    hood_r = [(MX(x), y) for x, y in hood_l]
    trees = []                  # the hull and its plates as they are built
    for obj in objects:
        if obj.name.startswith(("hull", "hp_")):
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bm.transform(obj.matrix_world)
            trees.append(BVHTree.FromBMesh(bm))
            bm.free()

    def top(x, y):
        hits = [tree.ray_cast(Vector((x, y, 40.0)), Vector((0, 0, -1)))[0] for tree in trees]
        hits = [hit.z for hit in hits if hit is not None]
        return max(hits) if hits else None

    def surface(x, y):
        for tx in (TANK_X, MX(TANK_X)):
            if abs(x - tx) < TANK_W + 0.4 and TANK_JOINT_Y - 0.5 < y < TANK_TOP_Y:
                return None
        if inside(heart_plan, x, y):
            return None
        if inside(hood_l, x, y):
            return hood_z(x, y)
        if inside(hood_r, x, y):
            return None if dmg.cell(x, y) == "-" else hood_z(MX(x), y)
        if inside(hull_plan, x, y):
            return top(x, y)
        return None
    return surface


def build_whole(state=None):
    """The whole boss as `state` draws it (INTACT's keys: the ports' looks, the barrels' lamps, the damaged look)."""
    state = dict(INTACT, **(state or {}))
    m = materials()
    dmg = Damage() if state["damaged"] else None
    body = hull(m, dmg)
    hull_cuts(m, body)
    if dmg is not None:
        char([body], m, dmg)
    mk.shade(body, 30.0)
    parts = [body] + tanks(m)
    centre = machinery(m) + keel(m, dmg)
    if dmg is not None:
        char(centre, m, dmg)
    parts += centre
    parts += build_side(m, state["port_l"], state["lamp_l"], dmg)
    parts += shade_side(mirrored(build_side(m, state["port_r"], state["lamp_r"], Damage(mirror=True) if dmg else None)),
                        m)
    if dmg is not None:
        bpy.context.view_layer.update()
        surface = damage_surface(dmg, parts)
        parts += debris(m, dmg, surface) + embers(m, dmg, surface)
    whole = [o for o in mk.meshes() if len(o.data.polygons) > 0]
    for obj in whole:
        mk.apply(obj)
    triangulate(whole)
    bpy.context.view_layer.update()
    return whole, m


# --- Checks, previews, export -----------------------------------------------------------------------------------------

def whole_mask(sheet, mapping=None):
    """The picture's pixels (the sprites placed as the events place them): 120 x 140."""
    mapping = mapping or {}
    mask = [[False] * 120 for _ in range(140)]
    for s, (c0, r0) in CELLS.items():
        for r, row in enumerate(piece_mask(sheet, mapping.get(s, s), s)):
            for c, v in enumerate(row):
                if v:
                    mask[r0 + r][c0 + c] = True
    return mask


def jobs():
    """What to build: (state, [(model, sprite of its look, piece's sprite)]) for the intact boss, the ports' and the
    lamps' frames and the damaged look."""
    out = [(INTACT, [(f"camanis_boss_{s}", s, s) for s in CELLS])]
    for s, st in LEFT_PORT_FRAMES.items():
        out.append(({"port_l": st}, [(f"camanis_boss_{s}", s, 117)]))
    for s, st in RIGHT_PORT_FRAMES.items():
        out.append(({"port_r": st}, [(f"camanis_boss_{s}", s, 121)]))
    for s, (key, mat, piece) in LAMP_FRAMES.items():
        out.append(({key: mat}, [(f"camanis_boss_{s}", s, piece)]))
    out.append(({"damaged": True}, [(f"camanis_boss_{DAMAGED[s]}", DAMAGED[s], s) for s in CELLS
                                    if s not in SAME_WHEN_DAMAGED]))
    return out


def piece_mask(sheet, sprite, piece):
    """The sprite's pixels in its piece's box (the top row's damaged sprites are drawn a pixel higher: read a row
    lower)."""
    mask = k.sprite_mask(sheet, sprite)
    if sprite in (12, 14, 16, 18):
        mask = [[False] * 24] + mask[:-1]
    return mask


def merge_slivers(obj, m, least=8):
    """A shade that only a few faces of a piece have (a sliver of a plate over the cut) painted in the next darker one,
    so that it does not take one of the 15 materials a model may have."""
    mats = obj.data.materials
    slot = {mat.name: i for i, mat in enumerate(mats)}
    count = [0] * len(mats)
    for poly in obj.data.polygons:
        count[poly.material_index] += 1
    turn = {}
    for a, b in SIDE_SHADE.items():
        i = slot.get(m[a].name)
        if i is not None and 0 < count[i] < least and m[b].name in slot:
            turn[i] = slot[m[b].name]
    for poly in obj.data.polygons:
        poly.material_index = turn.get(poly.material_index, poly.material_index)
    if turn:
        drop_unused([obj])


def export_piece(whole, m, name, sprite, piece, options, sheet):
    box = box_of(piece)
    parts = [p for p in (cut(src, box, m["dark"]) for src in whole) if p is not None]
    drop_unused(parts)
    mk.transform(parts, Matrix.Translation((-(box[0] + box[1]) / 2, -(box[2] + box[3]) / 2, 0)))
    bpy.context.view_layer.update()
    triangulate(parts)
    if options.get("stats") == "1":
        for obj in sorted(parts, key=lambda o: -mk.triangles([o]))[:10]:
            print("    %-22s %6d" % (obj.name, mk.triangles([obj])))
    parts = [join(parts, name)]
    merge_slivers(parts[0], m)
    parts[0].data.name = name
    for src in whole:
        src.hide_render = True
    if sheet:
        mk.compare("%s (b %d)" % (name, sprite), mk.coverage(parts, 24, 28), piece_mask(sheet, sprite, piece))
    mk.report(name, parts, os.path.join(mk.outdir(options), name + ".glb"))
    if "preview" in options and options.get("pieces") == "1":
        mk.preview(options["preview"] + name, parts)
    for obj in parts:
        data = obj.data
        bpy.data.objects.remove(obj)
        if data.users == 0:
            bpy.data.meshes.remove(data)
    for src in whole:
        src.hide_render = False


def build():
    options = k.args()
    only = options["only"].split(",") if "only" in options else None
    sheet = None
    if "check" in options:
        sheets = options["check"]
        sheet = os.path.join(sheets, "enemy_B.png") if os.path.isdir(sheets) else sheets
    for state, pieces in jobs():
        if only is not None:
            pieces = [p for p in pieces if p[0] in only]
            wanted = (state is INTACT or state.get("damaged")) and ("whole" in options or "preview" in options)
            if not pieces and not wanted:
                continue
        k.reset()
        whole, m = build_whole(state)
        low, high = mk.bounds(whole)
        label = "damaged" if state.get("damaged") else ", ".join("%s %s" % kv for kv in state.items()
                                                                   if kv[1] != INTACT[kv[0]]) or "intact"
        print("== whole boss (%s): %d triangles, %d objects, %d materials, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
            label, mk.triangles(whole), len(whole), len(mk.materials_of(whole)), low.x, high.x, low.y, high.y, low.z,
            high.z))
        bpy.context.scene.view_settings.view_transform = "Standard"
        if state is INTACT or state.get("damaged"):
            suffix = "_damaged" if state.get("damaged") else ""
            if sheet:
                mapping = DAMAGED if state.get("damaged") else None
                mk.compare("whole%s" % suffix, mk.coverage(whole, 120, 140), whole_mask(sheet, mapping))
            if "preview" in options:
                mk.preview(options["preview"] + "camanis_boss_whole" + suffix, whole, size=(120, 140), scale=6,
                           distance=3.5)
            if "whole" in options:
                path = options["whole"]
                mk.export(whole, path.replace(".glb", suffix + ".glb"))
        for name, sprite, piece in pieces:
            export_piece(whole, m, name, sprite, piece, options, sheet)


if __name__ == "__main__":
    build()
