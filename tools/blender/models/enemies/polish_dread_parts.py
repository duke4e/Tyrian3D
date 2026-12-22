"""DREAD-NOT's machine at the level's start, the parts it lays round the armoured head (polish_dome_heads.py): the two
anchors, the bladed shell and the two shoulders (sheet 9, 2x2 sprites); rebuilt as a machine of separate solids
(2026-10-23, round 38: the quality redo). It replaces round 36's heightfields of the parts' pictures painted by their
pixels (themselves replacing wave3_aj_dread.py and wave2_e_parts.py's anchors).

Where the level puts them (DREAD-NOT's events; the map stands still, every part moves down 1 pixel a tick with its
link group until t190; positions at t101 relative to the head's top left corner, the head's 309 at (130, y)):
- the anchors (enemies 358-361, 362-365, ground, t101): anchor_l_side 235 at (-10, 41), anchor_l_gun 236 at (2, 41),
  anchor_l_hip 254 at (-10, 55), anchor_l_legs 274 at (2, 69) (the four overlap: one 36 x 56 picture), the right one
  (238 239 258 276) its mirror image at (48, 41): a hooded body, a gun pointing in at the head, four struts reaching out
  to the ground;
- the bladed shell (enemies 442-445 above 446-449, ground 2, t96 and t68: 159 161 163 165 above 197 199 201 203 at
  (-12 + 24 i, 60) and (-12 + 24 i, 88), as the sheet lays them out, 96 x 56): two domed shells, three curved blades
  fanning out under each, a broad segmented plate between them round a notch where the head's jaw shows;
- the shoulders (enemies 434-437 and 438-441, ground 2, t100: 77 79 above 115 117 at (-10, -24), 81 83 above 119 121
  at (32, -24), 48 x 56 each, the right one the left one's pixels mirrored a pixel over, 98 %): a tall shoulder cap
  with a square plate on its top, under it an armoured arm reaching down and out over the head's dome, four glossy red
  bulbs in it, a white lamp at its end.
The game draws ground enemies in their slots' order, then ground 2's: the cannons (t99, polish_dread_cannons.py)
under the head, the head under the anchors, all of them under the shell and the shoulders. Each part is built over
what it covers, in the picture's plane (where whatever stands higher covers what lies under it): it stands on a
smooth floor (polish_dread_kit.Envelope) GAP over the tops under it, the head's (polish_dome_heads.Head: its knob,
brows and bulbs included), the anchors' for the shell, the cannons' barrels for the shoulders (their pixels,
polish_dread_cannons.CANNON_ART, CANNON_TOP high). Shown together they are DREAD-NOT's machine as its sprites draw it.
All are armour 255 and never destroyed; one frame each, no damaged look, nothing launched; no other enemy shows them,
and no other sprite is their pixels mirrored, turned or in other ramps. DREAD-NOT's machine is symmetric but for
small shifts: the right shoulder is the left one mirrored about the head's axis (x -0.5), the right anchor about
x -1.0 (93 % of its outline), the shell about x 0.5 (its own middle): each right part is its left one's solids
mirrored, cut along its own sprites' boxes.

As the sprites and their 4x upscales draw them (lit from the upper left; grey armour, ramp 0):
- the anchor (its picture's columns and rows): a hooded body (columns 9-23 of rows 0-27, its crest at the top); the
  gun (columns 18-29 of rows 4-13), its bright muzzle ring at its right end; the struts: outwards (columns 0-12 of rows
  10-15), down and out (2-12 of 25-34), down and in (17-31 of 26-34), down (20-26 of 30-44).
- the shell: the domes (columns 6-42 and 54-90 of rows 4-28), glossy; under each three blades curving out and down to
  points (their tips at (2, 33), (4, 48), (11, 53) and their mirror images), each lit along its upper edge; the plate
  (columns 25-71 of rows 28-55) round the notch (columns 43-54 of rows 0-33): an upper segment each side of the notch
  and the broad tail under them.
- the shoulder (the left one's columns and rows): the cap (columns 14-47 of rows 5-27), its top flat and lit, its
  lower left side a broad chamfer, a raised square plate on it (columns 36-44 of rows 12-19); the arm (columns 4-43 of
  rows 24-53) down to the lower left; the red bulbs (ramp 4) at (8.9, 29.5), (22.0, 29.3), (36.8, 33.0) and
  (28.3, 44.0) in dark sockets; the white lamp at (11.7, 46.9).

Built as such a machine, from separate solids (polish_dread_kit.py), each in one palette material from the sprites'
own ramps, the shading left to the geometry and the game's light: the parts' outlines are the sprites' own pixels
inside hand-drawn regions (traced on a grid four times finer, smoothed: no pixel steps); the anchor's body a bevelled
block, the gun a turned barrel with its bright ring and dark bore, the struts tubes out of sockets (see below; they
were tubes on ball joints); the shell's domes
domes, each blade a plate highest along its lit upper edge (its crest), the plate's segments bevelled plates; the
shoulder's cap a block with its chamfer and the square plate on it, the arm a plate with sockets, the bulbs glossy red
ellipsoids glowing a little, the lamp a white lens glowing 0.5; under the shell's and the shoulders' plates a dark plate
over their whole outline, seen in the seams between them (SEAM). Materials: armour 0x08 (metallic 0.3), the anchors'
iron 0x07 (matt), their collars 0x09, their yoke 0x05, the shell's domes 0x09 (glossy), dark 0x03 (seams, sockets, bores, the cuts), the guns' rings 0x0c, the
bulbs 0x48 (emission 0.16), their insides 0x43, the lamps 0x0e (emission 0.5). Heights (z 0: the base on the terrain):
the anchors up to 14.1 (over the jaw's sides), the shell up to 17.9 (its domes over the jaw's lower corners and the
anchors' struts; its tail 5-9, over nothing), the shoulders up to 20.3 (over the dome, the brows' upper ends and the
cannons' barrels); with --check the build prints how far each part stands over what it covers.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera. Everything is built
in the head's model coordinates (its picture's middle at 0, 0: column c of the head's picture at x = c - 36, row r at
y = 42 - r), each part's picture placed at PLACES; a piece whose sprite's top left pixel is (c0, r0) of the head's
picture has its origin at (c0 - 24, 28 - r0), its sprite's middle (models.cfg origin).

The anchors' surface (2026-12-19, the critic's finding on rules 222-229: "bare smooth shapes: a plain bucket, a smooth
scoop with a pipe, a glossy black slab with a pipe ... the sprite pieces are a lumpy dark cast body with seams and
highlights"; a loose sliver under the left gun's piece). As the sprite draws them, each strut leaves the body through
a socket: the strut, a dark seam, then a lit rim on the body (the left strut: its end at column 11, the seam at 12,
the rim at 13-14; the lower left one: the seam from (13, 23) to (15, 27), the rim from (14, 22) to (16, 25); the
down one: the rim at row 30, the seam at 31); the gun's highlight turns down into the body at columns 17-19 (rows
10-14); a light dot at (18, 17) and a dark one at (11, 17) on the body, a dark hole at the down strut's tip (23, 42);
under the body's lower end a dark patch (rows 25-30) the lower struts come out of. Built so: the ball joints are gone;
the body's outline is notched where the left and the lower left struts enter it, and in each notch stands the
strut's socket, a collar (A_SOCKET: a turned ring 0.95 wider than the strut, in the lighter "rim" iron) and a dark
seam ring between it and the strut, over a dark plate low in the notch (A_UNDER: so the seam is dark and not what
the anchor lies on); the down strut starts two rows lower, out of such a socket under the yoke (A_YOKE: a lower,
darker block under the body's end; it stops at column 24, so that the gun's piece, which owns the columns right of
it above row 28, has no loose sliver of it); round the gun's breech a collar and under it a lug on the body
(A_MOUNT); a bolt, a rivet hole and the strut's pin hole (A_BOLTS). The iron is matt now (roughness 0.55, it was
0.3) and the anchors' cuts are capped in it (they were capped near black, which read as a black slab on a piece
seen from the side). What the finding also names and is not a fault: a piece is the part of the anchor its sprite
alone shows (the four sprites overlap and the game draws them over each other: anchor_l_side owns only the columns
0-12 of rows 0-14, a quarter of its sprite), and the right anchor is the left one's solids mirrored but cut along
its own sprites' boxes, which the level draws in another order (gun, side, legs, hip), so its pieces are not the
left pieces' mirror images. The shell stands GAP over the anchors' tops: built over these it would stand up to 0.2
higher (pieces 161, 163); its models were not exported again (it still clears the anchors by 0.4).

models.cfg: unchanged (the model lines anchor_*, dread_shell_*, dread_shoulder_* ... origin; every sprite line of these
with height=-4, as the head's: on the terrain, together).

2026-12-22, the ratings' finding (the anchors marked 3.9-5.6: "blob", dark lumps without parts; the shell's 199 and 201 4.8:
the knee a flat disc, the tail one smooth plate):
- the anchors: a stepped, polished gun barrel with its bore and bright muzzle ring (A_GUN), an armour plate with rivets on the
  body (A_PLATES, A_RIVETS), two lighter armour shells on each strut round its dark core (A_SHELLS), the feet bright with a
  dark bore; and each of their pieces holds all that its own sprite shows (part_pieces whole=True: their sprites overlap,
  and a piece alone was a stump);
- the shell: the knees half-round bosses 5.4 high (S_KNEE) with the sprite's glint as a bright band across them (S_BAND), the
  tail one smooth back falling 13 degrees from the knees to its lower edge (tail_plate, S_TILT) with two sunk seams across
  it, the blades' edges two clean chamfers.

2026-12-22, round 3, the critic's finding on the anchors ("blocky": a straight-walled box under good relief, all one grey):
under its rounded top the body's wall, and the yoke's, steps in over a dark belt and runs in towards the ground (A_HULL,
slanted), the lower hull darker than the body; the gun's barrel polished blue-grey steel, apart from the body's iron.
The tops are where they were (the shell stands on them: not exported again).

Replaces round 36's polish_dread_parts.py (this file, rewritten: nothing else to remove).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each piece's outline as the
camera sees it against its sprite's own pixels), --preview <prefix>, --only <name,...> (or the groups anchors, shell,
shoulders), --whole <file.glb> (the whole machine with the head, sheared, for looking at).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_dread_kit as dk  # noqa: E402
import polish_dome_heads as dh  # noqa: E402
import polish_dread_cannons as dc  # noqa: E402  (its pixels: what the shoulders lie over)

GAP = 0.6                         # a part stands at least this far over what it covers
SEAM = (0.45, 0.5)                # the parts' plates lie this far in from their dark under plate's outline (the seams
                                  # between them), the under plate this high over its floor
CANNON_TOP = 10.4                 # the cannons' barrels' top (polish_dread_cannons: 9.9) and a little
PLACES = {"anchor_l": (-10, 41), "anchor_r": (48, 41), "shell": (-12, 60), "shoulder_l": (-10, -24),
          "shoulder_r": (32, -24)}
AXES = {"anchor": -1.0, "shell": 0.5, "shoulder": -0.5}   # the mirror lines (model x)

MATS = {   # palette index, metallic, roughness, emission (in its own colour)
    "armour": (0x08, 0.3, 0.32, 0.0),     # the shoulders' painted steel
    "anchor": (0x06, 0.35, 0.46, 0.0),    # the anchors' dark iron (2026-12-19 matt, 0.55: it was 0.35, 0.3, glossy)
    "hull": (0x04, 0.3, 0.55, 0.0),       # their body's lower hull, darker
    "plate": (0x09, 0.45, 0.4, 0.0),      # their armour: the plates on the body, the struts' shells
    "barrel": (0x6b, 0.7, 0.2, 0.0),      # their guns' polished barrels
    "rim": (0x09, 0.3, 0.5, 0.0),         # their sockets' collars, the gun's mount, a bolt: the iron's lit edges
    "yoke": (0x05, 0.3, 0.6, 0.0),        # the dark yoke under the body's lower end, where the lower struts leave it
    "shell": (0x09, 0.3, 0.38, 0.0),      # the shell's blades, knees and tail
    "dome": (0x09, 0.25, 0.2, 0.0),       # the shell's glossy domes
    "dark": (0x03, 0.3, 0.5, 0.0),        # sockets, bores; the cuts' insides
    "band": (0x0e, 0.4, 0.34, 0.0),       # the bright bands across the shell's knees
    "steel": (0x0d, 0.5, 0.24, 0.0),      # the guns' bright muzzle rings
    "bulb": (0x48, 0.05, 0.14, 0.16),     # the red glass bulbs
    "redcut": (0x43, 0.1, 0.4, 0.0),
    "lamp": (0x0e, 0.1, 0.15, 0.5),       # the shoulders' white lamps
}

# --- The anchor (the left one's picture: 36 x 56) ---------------------------------------------------------------------
A_BODY = [(19.4, 0.2), (21.2, 0.5), (21.6, 4.4), (22.8, 13.6), (22.9, 24.0), (21.2, 26.6), (18.4, 27.1), (15.4, 22.9),
          (10.1, 22.8), (9.5, 17.8), (10.6, 16.5), (14.5, 16.2), (14.5, 9.9), (10.7, 9.8), (10.6, 9.2), (14.2, 4.6)]
                                  # the hooded body (its outline as drawn), notched where the left strut and the
                                  # lower left one enter it (their sockets' collars stand in the notches)
A_BODY_Z = (2.6, 1.4, 1.0)        # its height over the highest floor under it, its rounding, its crown
A_HULL = (1.4, 4.2, 0.55, 0.35)   # under its rounded top the body runs in: from this far under the top's edge, this much at the
                                  # ground; the step in there and its height (a dark belt)
A_GUN = ((8.8, 16.6), [(0.0, 4.2), (3.0, 4.2), (3.2, 3.55), (5.9, 3.55), (6.0, 4.1), (7.2, 4.1), (7.3, 3.55), (9.5, 3.55),
                       (9.7, 4.6), (12.4, 4.6), (13.0, 4.1), (13.05, 2.9), (11.0, 2.6)], 0.88, (9.5, 13.1))
                                  # the gun: axis (row, from column), profile (t, radius; its last points the bore), its
                                  # section squashed, the bright muzzle ring's span (t)
A_PLATES = [[(12.0, 18.7), (15.8, 18.2), (20.8, 17.6), (21.0, 23.0), (19.9, 24.8), (18.6, 24.9), (16.4, 21.4), (12.0, 21.3)]]
A_PLATE_Z = (1.1, 0.7)            # the armour plate on the body (its outline), their height over it, their rounding
A_RIVETS = [(12.9, 20.0), (16.2, 19.2), (20.0, 18.6), (20.2, 22.4), (18.9, 23.9), (19.7, 2.6), (15.4, 6.6)]
A_SHELLS = ((0.1, 0.48, 1.13), (0.58, 0.93, 1.16), 0.84)   # a strut's two armour shells (from, to: shares of its way; their
                                  # radius over the strut's) and the strut's own share between them: a dark joint
A_MOUNT = ((0.5, 2.5, 4.8), [(16.9, 12.2), (19.4, 12.2), (19.4, 15.5), (16.9, 15.5)], 0.5)
                                  # the gun's mount: a collar round its breech (t from, to, radius) and under it a lug
                                  # on the body (its outline, its height over the body's top)
A_STRUTS = [  # (path (column, row), radius at its root and its tip, whether it leaves a socket)
    ([(12.0, 12.3), (6.5, 12.4), (0.8, 12.6)], (2.6, 2.1), True),
    ([(14.4, 25.5), (8.2, 29.6), (3.6, 32.8)], (2.6, 2.0), True),
    ([(15.8, 29.4), (21.0, 30.6), (26.0, 31.6), (30.6, 32.4)], (2.5, 2.0), False),
    ([(23.4, 31.6), (23.3, 37.0), (23.0, 43.6)], (3.1, 2.3), True),
]
A_SOCKET = ((2.7, 0.9, 0.95), (0.3, 0.2))   # a socket, in from the strut's root along its axis: the collar (from, to,
                                  # its radius over the strut's), then the dark seam between it and the strut (its
                                  # radius over the strut's, how far it reaches along the strut)
A_YOKE = ([(15.6, 24.6), (22.6, 24.6), (23.5, 25.6), (23.5, 29.9), (20.0, 30.2), (16.6, 29.4), (15.0, 27.4)], 2.9, 0.9)
                                  # the yoke: its outline (not right of column 24: the three dark pixels there above
                                  # row 28 are the gun's sprite's, and would be a loose sliver of that piece), its
                                  # height over the highest floor under it (at most the body's less its rounding), its
                                  # rounding
A_UNDER = ([[(10.2, 9.5), (14.8, 9.5), (14.8, 16.7), (10.2, 16.9)],
            [(9.7, 22.4), (16.0, 22.4), (17.2, 25.2), (12.2, 28.4), (9.5, 25.4)]], 0.6)
                                  # dark plates low in the body's two notches (their outlines, their height over the
                                  # floor): under the sockets, so that the seams round them are dark and not whatever
                                  # the anchor lies on
A_BOLTS = [((18.5, 17.5), 0.85, 0.4, "rim"), ((11.5, 17.5), 0.6, 0.05, "dark"), ((23.1, 42.0), 0.55, 0.05, "dark")]
                                  # (column, row), radius, height: the body's bolt and rivet hole (the sprite's light
                                  # and dark dots), the pin hole at the down strut's tip

# --- The shell (96 x 56; its left half, mirrored about its column 48.5) -----------------------------------------------------
S_DOME = [(8.0, 10.0), (12.0, 6.0), (18.0, 4.2), (30.0, 4.2), (36.0, 6.0), (40.0, 9.0), (41.6, 14.0), (41.2, 20.0),
          (39.8, 25.0), (37.4, 27.8), (33.5, 25.6), (28.0, 22.2), (20.0, 20.2), (12.0, 18.6), (5.0, 17.6), (3.4, 15.0),
          (5.0, 12.0)]
S_SEG = [(26.0, 35.0), (28.5, 31.0), (32.5, 28.4), (37.0, 27.8), (40.8, 29.6), (44.5, 32.6), (46.4, 34.2),
         (43.5, 36.5), (39.0, 38.6), (34.5, 40.6), (29.5, 42.4), (26.2, 40.0)]
S_TAIL = [(48.5, 57.0), (40.0, 57.0), (30.0, 54.0), (24.6, 48.6), (25.0, 44.6), (29.5, 42.4), (34.5, 40.6),
          (39.0, 38.6), (43.5, 36.5), (46.4, 34.2), (48.5, 33.4)]   # the tail's left half, from the axis round to it
# ... and the plate on it (2026-12-22): one smooth back between two edges (left halves, from its side to the axis), its
# rows across it: (share of the way from the upper edge to the lower one, pixels on from there, height: 1 its top, 0
# its foot, less than 0 the dark floor of a seam), so that its edges and its two seams run clean.
S_TAIL_EDGES = ([(30.2, 42.8), (34.0, 41.3), (39.0, 39.2), (43.0, 37.2), (45.6, 35.9), (48.5, 35.5)],
                [(25.4, 48.6), (29.0, 51.7), (34.0, 54.0), (39.5, 55.5), (44.0, 56.2), (48.5, 56.3)])
S_TAIL_ROWS = [(0.0, 0.0, 0.0), (0.0, 0.25, 0.7), (0.0, 0.9, 1.0), (0.2, 0.0, 1.0), (0.4, 0.0, 1.0), (0.6, -0.7, 1.0),
               (0.6, -0.3, -1.0), (0.6, 0.3, -1.0), (0.6, 0.7, 1.0), (0.73, 0.0, 1.0), (0.86, -0.7, 1.0), (0.86, -0.3, -1.0),
               (0.86, 0.3, -1.0), (0.86, 0.65, 0.95), (1.0, -0.5, 0.85), (1.0, -0.15, 0.55), (1.0, 0.0, 0.0)]
S_SEAM_DEEP = 1.0                 # its seams: how deep
S_TILT = (36.0, 55.0, 4.4)        # it falls from the knees to its lower edge (rows from, to; how much): 13 degrees
S_KNEE = (5.4, 6.4)               # the knees: height, how far in they round up
S_BAND = ([(35.4, 28.7), (37.2, 30.2), (38.0, 32.4), (39.4, 34.0), (40.6, 35.2), (39.4, 36.8), (37.4, 38.2), (35.0, 39.3)],
          0.85)                   # the bright band across a knee (its path, its radius), where the sprite's glint runs
S_BLADES = [   # (region, crest along its lit upper edge)
    ([(-2.0, 10.0), (10.0, 12.0), (24.0, 14.0), (36.0, 18.0), (42.0, 26.0), (40.0, 31.0), (33.0, 31.4), (24.0, 28.8),
      (16.0, 27.4), (10.0, 28.4), (6.2, 31.4), (3.6, 35.6), (-2.0, 36.0)],
     [(40.0, 27.6), (33.0, 25.4), (27.0, 22.6), (20.0, 20.9), (13.0, 19.6), (8.0, 20.4), (4.6, 23.6), (2.6, 28.0),
      (1.6, 32.6)]),
    ([(-2.0, 30.0), (8.0, 26.0), (16.0, 25.0), (24.0, 26.0), (34.0, 28.0), (33.4, 37.0), (26.0, 37.8), (18.0, 37.4),
      (12.6, 40.0), (8.6, 44.0), (6.8, 50.0), (-2.0, 50.0)],
     [(32.0, 30.6), (26.0, 29.4), (18.0, 29.4), (12.0, 31.6), (8.0, 35.6), (5.6, 40.6), (4.4, 47.0)]),
    ([(2.0, 40.0), (14.0, 34.0), (24.0, 34.0), (31.0, 36.0), (29.0, 40.0), (27.4, 44.2), (22.4, 48.2), (19.0, 49.4),
      (15.4, 50.6), (14.0, 57.0), (2.0, 57.0)],
     [(28.6, 38.8), (22.0, 39.2), (16.6, 42.0), (13.0, 46.4), (11.2, 52.0)]),
]
S_DOME_H = (5.6, 8.0)             # the domes: height over their floor, how far in they round up
S_BLADE = (1.0, 2.0, 4.0, 0.8)    # the blades: height at their lower edge, how much more at their crest, its fall
                                  # (pixels), their rounding
S_PLATE = (2.4, 0.9)              # the tail's plate: height, the chamfer at its sides
S_BASE = 5.0                      # the shell stands at least this high (its tail lies over nothing)
S_TAIL_CROWN = ((48.5, 46.5), (22.0, 9.0), 1.4)  # the tail's crown: middle, radii, height

# --- The shoulder (the left one's picture: 48 x 56) -----------------------------------------------------------------------
H_CAP = [(30.6, 5.0), (44.8, 4.8), (47.2, 7.0), (47.2, 23.6), (44.8, 26.6), (34.0, 27.6), (27.0, 26.0), (20.0, 24.8),
         (14.6, 24.4), (13.8, 22.0), (20.0, 12.8), (24.6, 8.4)]
H_CHAMFER = ([(14.6, 24.4), (13.8, 22.0), (20.0, 12.8), (24.6, 8.4), (30.6, 5.0)], 0.4, 5.0)   # the cap's lower left
                                  # edge: its height there (a share), how far in it rises to full
H_CAP_Z = (3.6, 2.4, 0.8)         # the cap: height over the arm's top, rounding, its crown
H_PLATE = ((36.0, 44.2, 12.0, 19.8), 1.2, (0.9, 0.5))   # the square plate on it: columns, rows, its corner; height,
                                  # rounding
H_ARM = (2.8, 2.0, 1.4)           # the arm: height over its floor, rounding, its crown (in its middle)
H_RIM = ([(6.6, 31.0), (5.9, 36.0), (5.8, 41.0), (6.3, 45.6), (7.9, 49.0), (10.6, 51.3), (14.0, 52.3), (18.0, 52.0)],
         1.0, 1.7)                # the rolled rim along the arm's outer edge: path, height, half width
H_LIMB = ([(31.0, 24.6), (26.4, 30.6), (23.6, 37.4), (20.4, 44.2), (16.0, 49.6), (12.0, 51.8)], 3.2, (0.7, 1.4))
                                  # the limb down the arm: path, half width; its height over the arm, rounding
H_BULBS = [(8.9, 29.5, 4.0, 4.9, 30.0, 0.4), (22.0, 29.3, 3.6, 3.5, 0.0, 1.0), (36.8, 33.0, 6.2, 4.9, 10.0, 1.0),
           (28.3, 44.0, 4.2, 4.8, 25.0, 1.0)]      # (column, row, radii, tilt, its collar's share: the outer one at
                                                  # the arm's edge has a narrow one)
H_BULB = (0.75, 1.0, 0.6, 1.3, 0.9)   # the bulbs: their height (a share of their smaller radius), how far their middle
                                  # lies under the arm's top; the dark gap round them, the collar round that and its
                                  # height
H_LAMP = ((11.7, 46.9), (1.9, 1.7), 1.2)   # the lamp: middle, radii, height

ANCHOR_L_ART = """
    ......................................0101..............................
    ..................................01010303..............................
    ................................0103030303..............................
    ..............................010303030303..............................
    ............................01030303030302010101010101010102............
    ..........................0103030303030304040404040404030203............
    ........................010303030304040404040405050505050403............
    ......................01030303030404040404040505050505050602............
    ......................01030303040405050504050606060606060a03............
    ....................0103050404040505050506080706060607080c03............
    ..0101010101010101010101040a050405060708090a0b0b0b0b0b0a0e03............
    01050505050607060606050401080a050609090909070605050404040603............
    0106090809090807070806050303090606090b0a04030303030303030402............
    0103040405050607070706070403080507090b0905010101010101010303............
    01010102020103030505050501050605070708060403............................
    ......01010101020202030301060505060505050403............................
    ..............010101010103050405050505050403............................
    ..................0104020404040505050705040303..........................
    ..................0103030304040505050505040403..........................
    ..................0103030304040405050505040403..........................
    ..................0103030304040404050505040403..........................
    ..................0103030303040404040404040403..........................
    ..................0103030504070504040404040403..........................
    ....................01020102040705040404040403..........................
    ....................01010201010308030303030303..........................
    ..................010404060703010703030303030303........................
    ................0103040508080401040403030302010201......................
    ............0101030406080805050101040302020102020103....................
    ..........01030305090a06050402010204030303020202020303..................
    ........010303070907060402010101070504030303020303030303................
    ......0104030809070503010101..01030605040403060607070503030303..........
    ....010405090a0503020101........010305050501010102040805030303..........
    ....0104020804020101..............0101030401040507060306040303..........
    ......0104040101......................010101050508060103040303..........
    ........0101..............................0105070604010101010101........
    ........................................0102050805050101................
    ........................................01030508050501..................
    ........................................01030608050501..................
    ........................................01030709050501..................
    ........................................010407080501....................
    ........................................010509090501....................
    ........................................01050a080501....................
    ........................................0105020701......................
    ........................................0105090702......................
    ..........................................010201........................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
"""
ANCHOR_R_ART = """
    ....................20010120............................................
    ....................200203010120........................................
    ....................01020303030120......................................
    ......20............0102030303030120....................................
    ..200101010101010101020203030303030120..................................
    ..20020203040404040404040303030303030120................................
    ..2003040505050505040404040404030303030120..............................
    ..2002060505050505050404040404040303030301..............................
    ..20040a060606060606050405050504040303030220............................
    ..01040c08070606060708060505050504040405030120..........................
    ..01040e0a0b0b0b0b0b0a090807060504050a040101020201010101010101..........
    ..200306040404050506070909090906050a0801040506060607060505050501........
    ..20020403030303030303040a0b090606090303050608070708090908090601........
    ..2002020101010101010105090b090705080304070607070706050504040301........
    ..20202020........0103040608070705060501050505050303010202010101........
    ..................0103040505050605050601030302020201010101..............
    ................2001030405050505050405030101010101......................
    ................20020304050705050504040402040120........................
    ................01030404050505050504040303030120........................
    ................01030404050505050404040303030120........................
    ................01030404050505040404040303030120........................
    ................01030404040404040404030303030120........................
    ................010304040404040405070405030301..........................
    ................010304040404040507040201020120..........................
    ..............20010303030303030803010102010120..........................
    ..............2002030303030303070103070604040120........................
    ..........20200102010203030304040104080805040301........................
    ..........200201020201020203040202050508070604030101....................
    ..........030302020202030303040201020405060a0905030301..................
    ........030303030302030303040507010101020406070907030301................
    ..03030303050707060603040405060301..0101010305070908030401..............
    ..030303050804020101010505050301........01010203050a09050401............
    ..0303040603060705040104030101..............0101020408020401............
    ..030304030106080505010101......................0101040401..............
    0101010101010406070501..............................0101................
    ........0101050508050201................................................
    ..........01050508050301................................................
    ..........01050508060301................................................
    ..........01050509070301................................................
    ............010508070401................................................
    ............010509090501................................................
    ............0105080a0501................................................
    ..............0107020501................................................
    ..............0207090501................................................
    ................010201..................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
    ........................................................................
"""
SHELL_ART = """
    ................................................................................................................................................................................................
    ................................................................................................................................................................................................
    ................................................................................................................................................................................................
    ................................................................................................................................................................................................
    ........................................05050505050505060505050505..............................................................02020202020302020202020202......................................
    ....................................0503050506070708080808080807060405......................................................0201030405050505050504040302020102..................................
    ................................040606060607070708080808090909090908070304..............................................010104050606060606050505050404040303030302..............................
    ............................040405060606060707070808090909090a0a0a0909080704..........................................010405060607070706060606050504040403030303030202..........................
    ..........................040505050606060707070808080909090a0a0a0a0a0a09080705......................................0204050607070707070706060605050504040403030303030302........................
    ........................04050505060606060707070808080909090a0a0a0a0a0a0a09080505..................................020105080a0807070707070606060505050404040303030303030302......................
    ......................0404050506060606060707070808080909090a0a0a0a0a0a0a0a090805..................................0205070b0a070707070707060606050505040404030303030303030202....................
    ....................040505050506060606060707070808080909090a0a0a0a0b0b0b0a0a0805..................................02070a0b0907070707070706060605050504040403030303030303030302..................
    ..................04050505050506060606060707070808080809090a0a0a0c0d0e0c0a0a0905..................................02070d0c080707070707070606050505050404040303030303030303030302................
    ................010305050505050606060606070707080808080909090a0a0d0e0f0d0b0a0904..................................01070e0c08070707070706060605050505040404030303030303030303030101..............
    ..............01010305050505050606060606070707080808080909090a0a0d0e0f0e0c0b090605..............................0203080e0d0707070707070606060505050504040403030303030303030303010101............
    ............0201010205050505050606060606070707070808080909090a0a0c0e0f0e0d0b090705..............................02040a0e0b080707070707060606050505040404040303030303030303030301010102..........
    ..........01010101020505050505060606060607070707080808080909090a0a0c0e0e0c0b090805..............................0205090a0807070707070606060505050504040404030303030303030303030101010101........
    ........0202020102030505050505060505040506060605080808080909090a0a0a0c0d0d0a0a0904..............................01050909080707070707060606050505050203030302010202030303030303010101020202......
    ......020203020202030505050504050607070707070707060606080a0909090a0a0a0b0b0a0a090505..........................020305070707070707070606060705030303040404040404040302020303030301010202030202....
    ....02030303020203030505040405070708080809090a0a0a0b0907080a09090a0a0a0a0a0a0a090504..........................02040507070707070707060607050406080707070606050505040403020203030102020203030302..
    ....0203040302020303040405060708080707070707070707090c0c06080b09090a0a0a0a0a0909050304......................0202040506070707070706060805030909060404040404040404050505040302020202020203040302..
    ..0202040303030304040505080706070606060606070707070708090c06070c0909090a0a090907050301......................020204050606070706060609040309060504040404040303030303040405060303030303030303040202
    ..0205030303030304040508070606070606060606060707070708080a0d06080c09090909090805030101......................020303040606060606060905030a07050504040404030303030303040404050603030303030303030502
    ..020503030303030405080707060606050505050606070707070808080a0c05090c0a0909080604010105........................0101030506060607090602090705050504040404030302020202030404050506040303030303030502
    ..02050303030304050807070706050505050505060606070707070808080a0b05070b0c0b0902010106............................01010306080908040208070505050404040403030302020202030304050505070404030303030502
    ..02050303030404080706070705040405050505050606070707070808080a0b0504050705040107....................................0101020402010208070505050404040403030202020202020203050505060704040303030502
    ..02050303040408070606070504040405050505050607080707070808080a09040a060403070206....................................0204010103070106070505050404040504030202020202020202030505050708040403030502
    ..02050304040806060606050404040405050505050506070807070708080a0803050509080b0905..................................020608050602020105070505040404050403020202020202020202020305050606080404030502
    ..0205040408050404060503040505050405050505050504080909090a0a080505090a0b0b0b0a0804..............................01050708090807060202050707060606050102020202020202030303020204050404050804040502
    ..020504080404030304030305050505050505050505060405070707050505080a0a0a090a0c0a090904..........................010606070b080607070705020202040404020103020202020203030303030202040303040408040502
    ..020609030401..02030304040505050505050406070605040606050408090a09080809090c0a09090306......................04010606070b0706050506070605010203030102030403010202030303030303020302..010403090602
    ..02080402........010304040505050504050707060505040304050809090808080808090d0a0909030206..................0404010606070c07050505050506060502010101020203040403020303030303030201........02040802
    ..020502..........010304040505050607070707060505030304090908080808080808080c0b0909090304..................02010606060a0c06050505050505050606010101020203040405050403030303030301..........020502
    ..0103..........0103030304040509080706060706050403040809070707080808080808090d0a0909080303..............0101050606070d070505050505050404040605010101020304040405060703030303030301..........0301
    ..01..........020103030304080809070706060606040304060608070707070808080808080a0d0b090906030101020301010102030606090c0805050505050504040404050303010101030304040505070707030303030102..........01
    ..............0101030303080906070706060604030305060606080707070708080808080808090e0c060609080909080807060703040b0d070505050505050504040404050303030201010204040405050508080303030101............
    ............0201030304080606060706060603020406060606060708070707070808080808090c0a06080b0b0a0a0908080808090805030709060505050505040404040504030303030301010104040405050506080403030102..........
    ............01010305090605050507060503020405050606060606080807070707080808090c0a060608090a0a0b0b090a0908070605030307090605050504040404050503030303030303020101030405050505060905030101..........
    ..........020103050805050505050606020305050505050606060504080807070707080a0b090606080808090909090808070706050505030306080705040404040505010203030303030303030101040405050505050805030102........
    ..........01010507040505050504050202050505050505050606060405080807080a0a0a07050708080808080909080808070705050505050402040707070504050502010303030303030303030301010404050505050407050101........
    ........02020506040202010102020301050505050505050505070706040608090a0804040609090808080808080808080807060505050505060603010105070605030103040403030303030303030301020202010102020406050202......
    ........0204060301........0101010205050505050506060606070604030505040506080908080808080808070707070606060505050505040506050302010202010103040404040403030303030301010101........0103060402......
    ........02060301..............01040405050506070706060505050603060809090808070707070707070707070706060606050505050404040405050606050301030303030404050504030303030301..............01030602......
    ........020502..............010303040406070706060605050505040208060606060607070707070707070707060606060505050505040404040404040404060102030303030404040505040303030301..............020502......
    ........0202................010303030606060606060605050504030307060606060606060606060606060606060606050505050504040404040404040404050101020303030404040404050603030301................0202......
    ........0102..............0103030407050505070606060605040403060805060606060606060606060606060606050505050504040404040404040404040306040102020304040404050505050704030301..............0201......
    ........01................0203040705050505050607060604030305080605040505050606060606060605050505050505050404040404040404040404030304060301010204040505050505050507040302................01......
    ........01..............01030407060605050505050606030203060806050505050505050505050505050505050505050404040404040404040404040303030304060401010104050505050505060607040301..............01......
    ........02..............03030707060201010102020201010507080705050505050505050505050505050505050404040404040404040404040403030303030303050605030101020202010101020607070303..............02......
    ......................010307040101................0105060706060505050505050505050505040404040404040404040404040404040303030303030303040405050501................010104070301....................
    ......................01060302......................010507080707060605040404040404040404040404040404040404040403030303030303030404050506060501......................02030601....................
    ......................010401..........................01010506070606050504040404040404040303030303030303030303030303030303040405050606050101..........................010401....................
    ......................0202................................010103040606060605040404040303030303030303030303030303030303040505050504030101................................0202....................
    ......................01........................................020202030405050404040403030303030303030303030404040405050403020202........................................01....................
    ......................................................................020202020304040404040303030303030304040404040302020202....................................................................
    ............................................................................020202020202020202020202020202020202020202..........................................................................
"""
SHOULDER_L_ART = """
    ................................................................................................
    ................................................................................................
    ................................................................................................
    ................................................................................................
    ................................................................................................
    ................................................................010101010101010101010101........
    ..........................................................01010104050505050505050505040301......
    ......................................................01010304050606060606060606060606050301....
    ..................................................010103040506060606060606060606060608060401....
    ................................................01030405060606060606060606060606060609060501....
    ..............................................fe03040505060606060606060606060606060709060601....
    ............................................fe0304040506060606060606060606060606060709060601....
    ..........................................fe03040404050606060606060607070707070708090a060601....
    ........................................fe02030405040506060606060607070706040505060708050501....
    ........................................fe03040505040506060606060707070706060808080a0b080601....
    ......................................fe01040505050403050606060607070708090709090a0b0c090501....
    ......................................fe050207050604030405060606070808090a070a0a0a0b0d080501....
    ....................................fe030407030906050303040506060707070709030708090a0b080501....
    ....................................fe030405090309060503030304050606060607030606060609070401....
    ..................................fe02030405070308060605030303030303030305020404040407070401....
    ................................fe0203030405060308060606050403030303030405020405050507050401....
    ..............................fe020303030405060308070606060604030303040405020505050506050301....
    ............................fe01030303030405060106070706060606050404040405030405050505050301....
    ............................fe03030303030405060207070707060606060605050506040405050505050201....
    ................fefefefefefefe03030303030405060407080807070606060606060606050506060605040201....
    ..............fe424244434342fe03030303030501fefe01070a080706060607070604040404040404020301......
    ............fe4142434a4642fe030303030405024243434301060807060607060403030202020202010101........
    ..........fe40414243454342fe0403030406024242444543420106060607050403010101010101010201..........
    ..........0143424242434201030401040601424344444745410105060705050301434344434241400101..........
    ..........4044424242424201030402060202444344444544430106060705030142444647474645424101..........
    ..........404544424242010304040207014245454344444301050608050401434545474d4a464644434301........
    ..........404544434342010305040207010142444441420105070708040143454645464948474645444301........
    ..........404445434301040405040206050140424141010506080809034345464748464545454545444301........
    ........01014243414101020705040203070501010101050608070709034345464646484744444544444301........
    ........01030142410105060307040101040807050404060807070609044345454545454746444344434301........
    ........010302010101050608030602010101030404060908070606060a05444545454545464443434301..........
    ........0103020103040505060703060102020304060909080706060606080544454545444443424301............
    ........01030301030405050506070105020303050909090806060605060508044242424142424201..............
    ........010304010204050505040702050404050808090907060101050605050702010101010101................
    ........01050403010204040403020103020408080808080701424201040405050401..........................
    ........01070404030105040301010203010507070808070142434342010304050401..........................
    ........01080504040301050601020309010206070707014343434444420103040401..........................
    ........0108050404040201050602010202010506070701424343474b454201020101..........................
    ........01060404040201010105060101010306060607014043434447464343010201..........................
    ........01030304030103030201050604030506060607014042434444444343420101..........................
    ........010203020201050505050106080706060606070601414343444444434201............................
    ..........010302010205070a080501060807060606070603014243434343434201............................
    ..........010203010103070e0c07040106090707070705040201414343434301..............................
    ............0102020204040808030303010608070706050503020141414301................................
    ..............010503030404050303040401060606050505040201010101..................................
    ................01050401010206050403020106050505030301..........................................
    ..................0104050403040303020301010101010101............................................
    ....................010303020303030201..........................................................
    ......................01010101010101............................................................
    ................................................................................................
    ................................................................................................
"""
SHOULDER_R_ART = """
    ................................................................................................
    ................................................................................................
    ................................................................................................
    ................................................................................................
    ................................................................................................
    ..........010101010101010101010101..............................................................
    ........01030405050505050505050504010101........................................................
    ......01030506060606060606060606060504030101....................................................
    ......010406080606060606060606060606060504030101................................................
    ......01050609060606060606060606060606060605040301..............................................
    ......0106060907060606060606060606060606060505040301............................................
    ......010606090706060606060606060606060606060504040301..........................................
    ......0106060a090807070707070706060606060606050404040301........................................
    ......0105050807060505040607070706060606060605040504030201......................................
    ......0106080b0a080808060607070707060606060605040505040301......................................
    ......0105090c0b0a090907090807070706060606050304050505040101....................................
    ......0105080d0b0a0a0a070a0908080706060605040304060507020501....................................
    ......0105080b0a0908070309070707070606050403030506090307040301..................................
    ......01040709060606060307060606060504030303050609030905040301..................................
    ......0104070704040404020503030303030303030506060803070504030201................................
    ......010405070505050402050403030303030405060606080306050403030201..............................
    ......01030506050505050205040403030304060606060708030605040303030201............................
    ......0103050505050504030504040404050606060607070601060504030303030101..........................
    ......0102050505050504040605050506060606060707070702060504030303030301..........................
    ......0102040506060605050606060606060606070708080704060504030303030301010101010101..............
    ........0103020404040404040406070706060607080a07010101010503030303030142434344424201............
    ..........0101010202020202030304060706060708060143434342020504030303030142464a43424101..........
    ............0102010101010101010304050706060601424345444242020604030304014243454342414001........
    ............0101404142434443430103050507060501414547444443420106040104030142434242424301........
    ............0141424546474746444201030507060601434445444443440202060204030142424242424440........
    ..........0143434446464a4d47454543010405080605014344444345454201070204040301424242444540........
    ..........014344454647484946454645430104080707050142414444420101070204050301424343444540........
    ..........014344454545454546484746454303090808060501414142400105060204050404014343454440........
    ..........01434444454444474846464645430309070708060501010101050703020405070201414143420101......
    ..........01434344434446474545454545430409060707080604040507080401010407030605014142010301......
    ............014343434446454545454544050a06060607080906040403010101020603080605010101020301......
    ..............0143424344444545454405080606060607080909060403020201060307060505040301020301......
    ................01424242414242420408050605060606080909090503030205010706050505040301030301......
    ..................010101010101020705050605010106070909080805040405020704050505040201040301......
    ............................01040505040401424201070808080808040203010203040404020103040501......
    ............................01040504030142434342010708080707050103020101030405010304040701......
    ............................01040403014244444343430107070706020109030201060501030404050801......
    ............................0101020142454b474343420107070605010202010206050102040404050801......
    ............................01020143434647444343400107060606030101010605010101020404040601......
    ............................01014243434444444342400107060606050304060501020303010304030301......
    ..............................014243444444434341010607060606060708060105050505010202030201......
    ..............................0142434343434342010306070606060708060105080a07050201020301........
    ................................014343434341010204050707070709060104070c0e07030101030201........
    ..................................0143414101020305050607070806010303030808040402020201..........
    ....................................010101010204050505060606010404030305040403030501............
    ............................................01030305050506010203040506020101040501..............
    ..............................................0101010101010103020303040304050401................
    ............................................................010203030302030301..................
    ..............................................................01010101010101....................
    ................................................................................................
    ................................................................................................
"""


def materials():
    return dk.materials("dread", MATS)


def frame(part):
    """A part's picture's top left corner in the head's model coordinates."""
    px, py = PLACES[part]
    return px - 36.0, 42.0 - py


def PP(part, u, v):
    left, top = frame(part)
    return (left + u, top - v)


def art(var, w=None, h=56):
    w = w or {"ANCHOR_L_ART": 36, "ANCHOR_R_ART": 36, "SHELL_ART": 96, "SHOULDER_L_ART": 48, "SHOULDER_R_ART": 48}[var]
    return dk.parse_art(globals()[var], w, h)


def poly_d(points):
    """The distance to a polyline (model points)."""
    def d(x, y):
        best = 1e9
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            ex, ey = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * ex + (y - ay) * ey) / max(ex * ex + ey * ey, 1e-12)))
            best = min(best, math.hypot(x - ax - t * ex, y - ay - t * ey))
        return best
    return d


# --- What the parts lie over --------------------------------------------------------------------------------------------

def cannon_floor():
    """CANNON_TOP over the cannons' pixels (a pixel round them), 0 elsewhere: the two pairs at (-10, 1) and (34, 1)
    (the second one mirrored) and the lone barrels at (-10, 29) (its 14: columns 0-23) and (58, 29) (169: the mirrored
    pair's columns 24-47), on the head's picture."""
    pic = dk.parse_art(dc.CANNON_ART, 48, 28) >= 0
    grown = pic.copy()
    p = np.pad(pic, 1)
    for dr in (-1, 0, 1):
        for dc_ in (-1, 0, 1):
            grown |= p[1 + dr:1 + dr + 28, 1 + dc_:1 + dc_ + 48]
    places = [(-10, 1, False, (0, 48)), (34, 1, True, (0, 48)), (-10, 29, False, (0, 24)), (34, 29, True, (24, 48))]

    def floor(X, Y):
        C = np.asarray(X, float) + 36.0
        R = 42.0 - np.asarray(Y, float)
        out = np.zeros(C.shape)
        for c0, r0, mirror, (u0, u1) in places:
            u = np.floor(C - c0).astype(int)
            v = np.floor(R - r0).astype(int)
            ok = (v >= 0) & (v < 28) & (u >= u0) & (u < u1)
            uu = np.clip(np.where(mirror, 47 - u, u), 0, 47)
            vv = np.clip(v, 0, 27)
            out = np.where(ok & grown[vv, uu], CANNON_TOP, out)
        return out
    return floor


def tops(*fns):
    def top(X, Y):
        z = np.zeros(np.shape(X))
        for f in fns:
            z = np.maximum(z, f(X, Y))
        return z
    return top


def box_of(polys, margin=3.0):
    xs = [p[0] for poly in polys for p in poly]
    ys = [p[1] for poly in polys for p in poly]
    return (min(xs) - margin, max(xs) + margin, min(ys) - margin, max(ys) + margin)


# --- The anchor -----------------------------------------------------------------------------------------------------------

def along(pts, radii, t):
    """The point a share t of the way along a path, and its radius there."""
    far = [0.0]
    for a, b in zip(pts, pts[1:]):
        far.append(far[-1] + math.dist(a, b))
    at = min(max(t, 0.0), 1.0) * far[-1]
    i = max(0, min(len(pts) - 2, max(j for j, f in enumerate(far) if f <= at)))
    s = (at - far[i]) / max(far[i + 1] - far[i], 1e-9)
    return tuple(p + (q - p) * s for p, q in zip(pts[i], pts[i + 1])), radii[i] + (radii[i + 1] - radii[i]) * s


def slanted(obj, inside, z1, mat):
    """The body's straight wall under z1 as a hull that runs in to the ground (A_HULL), a step and a dark belt between
    the two (the critic's finding of 2026-12-22, "blocky": a straight-walled box under good relief)."""
    _, deep, step, belt = A_HULL
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for z in (z1, z1 - 0.02, z1 - belt):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=(0, 0, z), plane_no=(0, 0, 1))
    slot = len(obj.data.materials)
    obj.data.materials.append(mat)

    def run_in(x, y, far, e=0.35):
        """A point of the outline `far` pixels on towards the body's middle (and along it, at a narrow end)."""
        while far > 0.0:
            g = Vector((inside(x + e, y) - inside(x - e, y), inside(x, y + e) - inside(x, y - e)))
            if g.length < 0.08:
                break
            g = g.normalized() * min(0.25, far)
            x, y, far = x + g.x, y + g.y, far - 0.25
        return x, y
    # (Not its top, which at a narrow end lies lower than z1.)
    bm.normal_update()
    top = {f for f in bm.faces if abs(f.normal.z) > 0.25 and f.calc_center_median().z > 0.2}
    low = [v for v in bm.verts if v.co.z < z1 - 0.01 and not top.intersection(v.link_faces)]
    for f in bm.faces:
        if f.calc_center_median().z < z1 - 0.005 and f not in top:
            f.material_index = slot
    for v in low:
        t = max(0.0, (z1 - belt - v.co.z) / (z1 - belt))
        v.co.xy = run_in(v.co.x, v.co.y, step + (deep - step) * t ** 1.3)
    bm.to_mesh(obj.data)
    bm.free()
    return k.smooth(obj, 40)


def anchor(m, under, part):
    """An anchor's solids (head model coordinates) over `under`: the left one's shapes, mirrored for the right one
    (its picture's columns u -> 32 - u), its outline its own pixels."""
    right = part == "anchor_r"
    left, top = frame(part)
    own = art("ANCHOR_R_ART" if right else "ANCHOR_L_ART") >= 0

    def U(u):
        return 32.0 - u if right else u
    body_poly = [(U(c), r) for c, r in A_BODY]
    body = dk.region_outlines(own, [body_poly], left, top, sigma=0.9)[0]
    floor = dk.Envelope(under, box_of(body, 10.0), gap=GAP, reach=2.5, sigma=1.5)
    zb, rb, crown = A_BODY_Z
    base = max(floor(x, y) for poly in body for x, y in poly[::3])
    inside = dk.fw.InsideDistance(body, step=0.25, sigma=1.2)

    def body_top(x, y, d):
        # a block: as high everywhere as over its highest floor, its top crowned a little, its edge rounded
        return base + 0.3 + ((zb - 0.3) + crown * dk.sstep(rb, rb + 4.0, inside(x, y))) * dk.rounded(d, rb)
    parts = [slanted(dk.plate(part + "_body", body, body_top, m["anchor"], bottom=0.0, spacing=0.75, band=2.4, smooth_angle=45.0),
                     inside, base + zb - rb - A_HULL[0], m["hull"])]
    # the yoke: a lower, darker block under the body's lower end (the sprite's dark patch between the body and the
    # lower struts' roots)
    yoke_poly, yoke_z, yoke_r = A_YOKE
    yoke = dk.region_outlines(own, [[(U(c), r) for c, r in yoke_poly]], left, top, sigma=0.9)[0]
    yoke_top = min(max(floor(x, y) for poly in yoke for x, y in poly[::3]) + yoke_z, base + zb - rb)
    block = dk.plate(part + "_yoke", yoke, lambda x, y, d: yoke_top - yoke_r * (1.0 - dk.rounded(d, yoke_r)),
                     m["yoke"], bottom=0.0, spacing=0.5, band=1.6, smooth_angle=45.0)
    parts.append(slanted(block, dk.fw.InsideDistance(yoke, step=0.25, sigma=0.8), yoke_top - yoke_r - 0.6, m["dark"]))
    under_polys, under_z = A_UNDER
    for j, poly in enumerate(under_polys):
        loops = dk.region_outlines(own, [[(U(c), r) for c, r in poly]], left, top, sigma=0.9)[0]
        if loops:
            low = max(floor(x, y) for loop in loops for x, y in loop[::3]) + under_z
            parts.append(dk.plate("%s_under%d" % (part, j), loops, lambda x, y, d, low=low: low, m["yoke"],
                                  bottom=low - 0.8, spacing=0.6, smooth_angle=45.0))
    # the gun: its axis as high as the floor under its whole length; it points in at the head
    (row, c0), profile, squash, (ring0, ring1) = A_GUN
    x0, y = PP(part, U(c0), row)
    sign = -1.0 if right else 1.0
    length = profile[-1][0]
    rad = max(r for _, r in profile)
    samples = [floor(x0 + sign * t, y + dy) for t in np.linspace(0.0, length, 12) for dy in (-rad * 0.9, 0.0, rad * 0.9)]
    z = max(samples) - 0.2
    gun = dk.turned(part + "_gun", profile, (x0, y, z), (sign, 0, 0), m["barrel"], segments=24, squash=squash)
    k.smooth(gun, 38)
    mk.paint(gun, lambda c, n: m["dark"] if sign * (c.x - x0) > ring0 and math.hypot(c.y - y, (c.z - z) / squash) < 2.85
             else m["steel"] if ring0 < sign * (c.x - x0) < ring1 + 0.3 else None)
    parts.append(gun)
    # its mount: a collar round its breech and a lug under it on the body
    (t0, t1, mount_r), lug_poly, lug_z = A_MOUNT
    collar = dk.turned(part + "_mount", [(t0, mount_r - 0.4), (t0 + 0.3, mount_r), (t1 - 0.3, mount_r), (t1, mount_r - 0.4)],
                       (x0, y, z), (sign, 0, 0), m["rim"], segments=28, squash=squash)
    parts.append(k.smooth(collar, 40))
    lug = [PP(part, U(c), r) for c, r in lug_poly]
    lug = lug if dk.fw.area(lug) > 0 else lug[::-1]
    lug_base = min(body_top(x, yy, inside(x, yy)) for x, yy in lug) - 0.3
    lug_top = max(body_top(x, yy, inside(x, yy)) for x, yy in lug) + lug_z
    parts.append(dk.plate(part + "_lug", [lug], lambda x, yy, d: lug_top - 0.3 * (1.0 - dk.rounded(d, 0.3)), m["rim"],
                          bottom=lug_base, spacing=0.5, smooth_angle=40.0))
    # the struts, each out of its socket: a collar at the body, a dark seam, the strut
    (collar0, collar1, collar_r), (seam_r, seam_out) = A_SOCKET
    tips = []
    for i, (path, (r0, r1), socket) in enumerate(A_STRUTS):
        pts = []
        dense = mk.chaikin([(U(c), r) for c, r in path], 2, closed=False)
        radii = [r0 + (r1 - r0) * j / (len(dense) - 1) for j in range(len(dense))]
        for j, (c, r) in enumerate(dense):
            x, yy = PP(part, c, r)
            pts.append((x, yy, max(floor(x, yy) + 0.2, radii[j] * 0.85 + 0.1)))   # its underside on the ground at least
        core = [along(pts, radii, t) for t in np.linspace(0.0, 0.92, 9)]
        strut = dk.tube_path("%s_strut%d" % (part, i), [p for p, _ in core], r0, m["yoke"], segments=12,
                             radii=[q * A_SHELLS[2] for _, q in core], squash=0.85)
        k.smooth(strut, 50)
        parts.append(strut)
        for j, (s0, s1, over) in enumerate(A_SHELLS[:2]):
            path3, rads = [], []
            for t, f in ((s0, 0.95), (s0 + 0.03, 1.0), ((s0 + s1) / 2, 1.0), (s1 - 0.03, 1.0), (s1, 0.95)):
                p, q = along(pts, radii, t)
                path3.append(p)
                rads.append(q * over * f)
            shell_ = dk.tube_path("%s_shell%d_%d" % (part, i, j), path3, r0, m["plate"], segments=14, radii=rads, squash=0.85)
            parts.append(k.smooth(shell_, 40))
        # its foot: a bright ring round a dark bore
        end, back = Vector(pts[-1]), Vector(along(pts, radii, 0.94)[0])
        axis = (end - back).normalized()
        foot = dk.turned("%s_foot%d" % (part, i), [(-0.9, r1 * 0.95), (-0.7, r1 * 1.08), (0.2, r1 * 1.08), (0.45, r1 * 0.9),
                                                   (0.45, r1 * 0.55), (-0.4, r1 * 0.5)], end, axis, m["steel"], segments=14,
                         squash=0.85)
        mk.paint(foot, lambda c, n, end=end, axis=axis, r1=r1: m["dark"] if ((c - end) - axis * (c - end).dot(axis)).length
                 < r1 * 0.56 else None)
        parts.append(k.smooth(foot, 40))
        tips.append((pts[-1], radii[-1]))
        if not socket:
            continue
        o = Vector(pts[0])
        d = (Vector(pts[1]) - o)
        d.z = 0.0
        d.normalize()
        big = r0 + collar_r
        ring = dk.turned("%s_collar%d" % (part, i), [(-collar0, big - 0.45), (-collar0 + 0.3, big), (-collar1 - 0.3, big),
                                                     (-collar1, big - 0.45)], o, d, m["rim"], segments=24, squash=0.85)
        parts.append(k.smooth(ring, 40))
        seam = dk.turned("%s_seam%d" % (part, i), [(-collar1 - 0.1, r0 + seam_r), (seam_out, r0 + seam_r)], o, d, m["dark"],
                         segments=20, squash=0.85)
        parts.append(k.smooth(seam, 40))
    # the armour plates on the body and their rivets
    (ph, pr) = A_PLATE_Z
    for j, poly in enumerate(A_PLATES):
        for loop in dk.region_outlines(own, [[(U(c), r) for c, r in poly]], left, top, sigma=0.6)[0]:
            parts.append(dk.plate("%s_plate%d" % (part, j), [loop],
                                  lambda x, yy, d: body_top(x, yy, inside(x, yy)) + 0.05 + ph * dk.rounded(d, pr), m["plate"],
                                  bottom=base, spacing=1.0, band=1.0, smooth_angle=45.0))
    for j, (c, r) in enumerate(A_RIVETS):
        x, yy = PP(part, U(c), r)
        z0 = body_top(x, yy, inside(x, yy)) + (ph if r > 10 else 0.05)
        rivet = dk.turned("%s_rivet%d" % (part, j), [(-0.3, 0.5), (0.25, 0.5), (0.5, 0.28)], (x, yy, z0), (0, 0, 1),
                          m["steel"], segments=8, up=(0.0, 1.0, 0.0))
        parts.append(k.smooth(rivet, 50))
    # the bolt and the rivet hole on the body, the pin hole at the down strut's tip
    for j, ((c, r), radius, height, mat) in enumerate(A_BOLTS):
        x, yy = PP(part, U(c), r)
        if inside(x, yy) > 0:
            z0 = body_top(x, yy, inside(x, yy))
        else:
            (tx, ty, tz), tr = tips[3]
            z0 = tz + tr * 0.85 * math.sqrt(max(0.0, 1.0 - ((x - tx) / tr) ** 2))
        bolt = dk.turned("%s_bolt%d" % (part, j), [(-0.3, radius), (height * 0.7, radius), (height, radius * 0.7)],
                         (x, yy, z0), (0, 0, 1), m[mat], segments=12, up=(0.0, 1.0, 0.0))
        parts.append(k.smooth(bolt, 40))
    for obj in parts:
        mk.apply(obj)
    return parts


# --- The shell ------------------------------------------------------------------------------------------------------------

def tail_plate(edges, axis, top, floor, m, side):
    """The tail's plate: a net between its two edges (the left halves, mirrored about x = axis), its rows S_TAIL_ROWS,
    chamfered at its sides, walls down to the layer; its seams' floors dark."""
    def at(path, t):
        return Vector(along(path, [0.0] * len(path), t)[0])
    half = [0.0, None, None] + [0.12, 0.25, 0.4, 0.55, 0.7, 0.85, 1.0]      # (None: S_PLATE's chamfer, in pixels)
    span = (at(edges[0], 1.0) - at(edges[0], 0.0)).length
    half[1], half[2] = 0.25 / span, side / span
    columns = [(t, h, False) for t, h in zip(half, [0.0, 0.7] + [1.0] * 8)]
    columns += [(t, h, True) for t, h, _f in reversed(columns[:-1])]
    bm = bmesh.new()
    grid = []
    for t, hu, flip in columns:
        a, b = at(edges[0], t), at(edges[1], t)
        way = (b - a).length
        column = []
        for share, on, hv in S_TAIL_ROWS:
            p = a.lerp(b, min(1.0, max(0.0, share + on / way)))
            x = 2.0 * axis - p.x if flip else p.x
            foot, crown = floor(x, p.y), top(x, p.y)
            z = foot + (crown - foot) * hu * hv if hv >= 0.0 else foot + (crown - foot - S_SEAM_DEEP) * hu
            column.append(bm.verts.new((x, p.y, z)))
        grid.append(column)
    n = len(S_TAIL_ROWS)
    for i in range(len(grid) - 1):
        for j in range(n - 1):
            f = bm.faces.new([grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]])
            f.material_index = 1 if S_TAIL_ROWS[j][2] < 0.0 and S_TAIL_ROWS[j + 1][2] < 0.0 else 0
    ring = [c[0] for c in grid] + grid[-1][1:] + [c[-1] for c in reversed(grid[:-1])] + grid[0][-2:0:-1]
    foot = [bm.verts.new((v.co.x, v.co.y, 0.0)) for v in ring]
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        bm.faces.new([ring[i], foot[i], foot[j], ring[j]])
    bm.faces.new(foot)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new("shell_tail")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("shell_tail", mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(m["shell"])
    mesh.materials.append(m["dark"])
    return k.smooth(obj, 32)


def shell(m, under):
    part = "shell"
    left, top = frame(part)
    own = art("SHELL_ART") >= 0
    tail = S_TAIL + [(97.0 - c, r) for c, r in reversed(S_TAIL[1:-1])]   # both halves (about its column 48.5)
    regions = [S_DOME, S_SEG, tail] + [b for b, _ in S_BLADES]
    outl = dk.region_outlines(own, regions, left, top, sigma=1.3, shrink=SEAM[0])
    under_plate = dk.region_outlines(own, [None], left, top, sigma=1.3)[0]
    allpolys = [p for o in outl for p in o]
    env = dk.Envelope(under, box_of(allpolys + under_plate, 8.0), gap=GAP, reach=4.0, sigma=3.0)

    def floor(x, y):
        return max(env(x, y), S_BASE)

    def inset(r):          # a plate's edge: two flat chamfers, their borders cut into its top (a round one, sampled
        return [(lambda x, y, d: d, r * 0.3), (lambda x, y, d: d, r)]      # on the grid, came out ragged)

    def edge(d, r):
        t = min(1.0, max(0.0, d / r))
        return t / 0.3 * 0.7 if t < 0.3 else 0.7 + 0.3 * (t - 0.3) / 0.7
    half, whole = [], []
    dh_, dr_ = S_DOME_H

    def dome_top(x, y, d):
        t = min(1.0, d / dr_)
        return floor(x, y) + 0.3 + dh_ * math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2))
    for i, poly in enumerate(outl[0]):
        half.append(dk.plate("shell_dome%d" % i, [poly], dome_top, m["dome"], bottom=0.0, spacing=0.5, band=3.5,
                             smooth_angle=70.0))
    ph, pr = S_PLATE
    (tc, tr), (trx, tr_y), th = S_TAIL_CROWN
    tcx, tcy = PP(part, tc, tr)
    r0, r1, drop = S_TILT
    kh, kr = S_KNEE

    def knee_top(x, y, d):
        t = min(1.0, d / kr)
        return floor(x, y) + 0.3 + kh * math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2))

    def tail_top(x, y):
        q = max(0.0, 1.0 - ((x - tcx) / trx) ** 2 - ((y - tcy) / tr_y) ** 2)
        down = min(1.0, max(0.0, (top - y - r0) / (r1 - r0)))
        return floor(x, y) + 0.3 + ph + th * math.sqrt(q) + drop * (1.0 - down)
    for i, poly in enumerate(outl[1]):
        knee = dk.plate("shell_seg%d" % i, [poly], knee_top, m["shell"], bottom=0.0, spacing=0.6, band=4.0,
                        smooth_angle=70.0)
        half.append(knee)
        if i:
            continue
        bpy.context.view_layer.update()
        hit = mk.surface([knee])
        path, radius = S_BAND
        pts = []
        for x, y in mk.chaikin([PP(part, c, r) for c, r in path], 2, closed=False):
            h = hit(x, y)
            if h:
                pts.append(h[0] + h[1] * 0.2)
        pts = ([pts[0] + (pts[0] - pts[1]).normalized() * 0.6 - Vector((0.0, 0.0, 0.7))] + pts +
               [pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.6 - Vector((0.0, 0.0, 0.7))])
        half.append(k.smooth(mk.tube("shell_band", pts, radius, m["band"], 10), 60))
    whole.append(tail_plate([[PP(part, c, r) for c, r in e] for e in S_TAIL_EDGES], PP(part, 48.5, 0.0)[0], tail_top,
                            floor, m, pr))
    low, crest_h, fall, rnd = S_BLADE
    for b, (_region, crest) in enumerate(S_BLADES):
        cd = poly_d([PP(part, c, r) for c, r in crest])

        def blade_top(x, y, d, cd=cd):
            h = low + crest_h * max(0.0, 1.0 - cd(x, y) / fall)
            return floor(x, y) + 0.3 + h * edge(d, rnd)
        for i, poly in enumerate(outl[3 + b]):
            half.append(dk.plate("shell_blade%d_%d" % (b, i), [poly], blade_top, m["shell"], bottom=0.0,
                                 spacing=0.75, band=3.0, smooth_angle=50.0, borders=inset(rnd)))
    whole.append(dk.plate("shell_under", under_plate, lambda x, y, d: floor(x, y) + SEAM[1] * dk.rounded(d, 0.6),
                          m["dark"], bottom=0.0, spacing=0.8, band=1.0, smooth_angle=45.0))
    for obj in half + whole:
        mk.apply(obj)
    return half, whole


# --- The shoulder ---------------------------------------------------------------------------------------------------------

def shoulder(m, under):
    part = "shoulder_l"
    left, top = frame(part)
    own = art("SHOULDER_L_ART") >= 0
    cap_o, arm_o = dk.region_outlines(own, [H_CAP, None], left, top, sigma=1.3, shrink=SEAM[0])
    under_plate = dk.region_outlines(own, [None], left, top, sigma=1.3)[0]
    floor = dk.Envelope(under, box_of(cap_o + arm_o, 8.0), gap=GAP, reach=5.0, sigma=6.0)
    parts = []
    za, ra, acrown = H_ARM
    sockets, bulbs = [], []
    share, sink, gap_w, collar_w, collar_h = H_BULB
    inside = dk.fw.InsideDistance(arm_o, step=0.25, sigma=1.5)

    rim_d = poly_d([PP(part, c, r) for c, r in mk.chaikin(H_RIM[0], 2, closed=False)])
    rim_h, rim_w = H_RIM[1], H_RIM[2]

    def arm_top(x, y, d):
        rim = rim_h * max(0.0, 1.0 - (rim_d(x, y) / rim_w) ** 2) ** 1.5
        return floor(x, y) + 0.3 + ((za - 0.3) + acrown * dk.sstep(ra, ra + 5.0, inside(x, y)) + rim) * \
            dk.rounded(d, ra)

    def ring(name, x, y, rx, ry, tilt, width, collar):
        """A socket: a dark ring round a bulb, a raised collar round that."""
        zt = arm_top(x, y, 9.0)
        e0 = dk.ellipse_poly(x, y, max(rx - 0.4, 0.3), max(ry - 0.4, 0.3), tilt, 44)
        e1 = dk.ellipse_poly(x, y, rx + width, ry + width, tilt, 44)
        e2 = dk.ellipse_poly(x, y, rx + width + collar, ry + width + collar, tilt, 48)
        dark = dk.plate(name, [e1, e0], lambda px, py, d, zt=zt: zt + 0.1 + 0.2 * dk.rounded(d, 0.3), m["dark"],
                        bottom=zt - 1.0, spacing=0.45, smooth_angle=50.0)
        rim = dk.plate(name + "_collar", [e2, e1], lambda px, py, d, zt=zt: zt + 0.1 + collar_h * dk.rounded(d, collar * 0.45),
                       m["armour"], bottom=zt - 1.0, spacing=0.4, smooth_angle=60.0)
        return [dark, rim], zt
    for i, (c, r, rx, ry, tilt, cshare) in enumerate(H_BULBS):
        x, y = PP(part, c, r)
        socket, zt = ring("sh_socket%d" % i, x, y, rx, ry, tilt, gap_w * (0.5 + 0.5 * cshare), collar_w * cshare)
        sockets += socket
        bulbs.append(dk.ball("sh_bulb%d" % i, (x, y, zt - sink), (rx, ry, min(rx, ry) * share + sink), m["bulb"],
                             segments=30, rings=14, angle=tilt))
    (lc, lr), (lrx, lry), lh = H_LAMP
    lx, ly = PP(part, lc, lr)
    socket, zl = ring("sh_lamp_socket", lx, ly, lrx, lry, 0.0, 0.5, 0.9)
    sockets += socket
    lamp = dk.ball("sh_lamp", (lx, ly, zl - 0.6), (lrx, lry, lh + 0.6), m["lamp"], segments=28, rings=14)
    parts.append(dk.plate("sh_arm", arm_o, arm_top, m["armour"], bottom=0.0, spacing=0.5, band=2.2,
                          smooth_angle=45.0))
    parts.append(dk.plate("sh_under", under_plate, lambda x, y, d: floor(x, y) + SEAM[1] * dk.rounded(d, 0.6),
                          m["dark"], bottom=0.0, spacing=0.8, band=1.0, smooth_angle=45.0))
    parts += sockets + bulbs + [lamp]
    # the limb: a raised bar down the arm between the bulbs
    path, hw, (lhz, lrnd) = H_LIMB
    pts = [PP(part, c, r) for c, r in mk.chaikin(path, 2, closed=False)]
    edge_a, edge_b = [], []
    for i, (x, y) in enumerate(pts):
        ax, ay = pts[max(i - 1, 0)]
        bx, by = pts[min(i + 1, len(pts) - 1)]
        ln = math.hypot(bx - ax, by - ay)
        nx, ny = -(by - ay) / ln, (bx - ax) / ln
        w = hw * (1.0 - 0.35 * i / (len(pts) - 1))
        edge_a.append((x + nx * w, y + ny * w))
        edge_b.append((x - nx * w, y - ny * w))
    limb = mk.chaikin(edge_a + list(reversed(edge_b)), 1, closed=True)
    parts.append(dk.plate("sh_limb", [limb], lambda x, y, d: arm_top(x, y, 9.0) + 0.1 + lhz * dk.rounded(d, lrnd),
                          m["armour"], bottom=0.0, spacing=0.4, smooth_angle=50.0))
    # the cap: as high over its floor as the arm's top beside it, its chamfer on its lower left side
    zc, rc, crown = H_CAP_Z
    cham = poly_d([PP(part, c, r) for c, r in H_CHAMFER[0]])
    share_c, run = H_CHAMFER[1], H_CHAMFER[2]
    base = max(floor(x, y) for poly in cap_o for x, y in poly[::4]) + za

    def cap_top(x, y, d):
        s = share_c + (1.0 - share_c) * dk.sstep(0.0, run, cham(x, y))
        return base + 0.3 + (zc - 0.3 + crown * dk.sstep(rc, rc + 6.0, d)) * dk.rounded(d, rc) * s
    for i, poly in enumerate(cap_o):
        parts.append(dk.plate("sh_cap%d" % i, [poly], cap_top, m["armour"], bottom=0.0, spacing=0.45, band=2.6,
                              smooth_angle=45.0))
    (pc0, pc1, pr0, pr1), ph, (pcorner, prnd) = H_PLATE[0], H_PLATE[1], H_PLATE[2]
    cx, cy = PP(part, (pc0 + pc1) / 2, (pr0 + pr1) / 2)
    plate_poly = mk.rounded_rect_ring((cx, cy), (pc1 - pc0) / 2, (pr1 - pr0) / 2, pcorner, 0.0, 64)
    plate_poly = [(p.x, p.y) for p in plate_poly]

    def plate_top(x, y, d):
        return base + zc + 0.1 + ph * dk.rounded(d, prnd)
    parts.append(dk.plate("sh_plate", [plate_poly], plate_top, m["armour"], bottom=base, spacing=0.35,
                          smooth_angle=45.0))
    for obj in parts:
        mk.apply(obj)
    return parts


# --- Pieces ---------------------------------------------------------------------------------------------------------------

ANCHOR_PIECES = {"anchor_l": [("anchor_l_side", 235, (0, 0)), ("anchor_l_gun", 236, (12, 0)), ("anchor_l_hip", 254, (0, 14)),
                              ("anchor_l_legs", 274, (12, 28))],
                 "anchor_r": [("anchor_r_gun", 238, (0, 0)), ("anchor_r_side", 239, (12, 0)), ("anchor_r_legs", 276, (0, 28)),
                              ("anchor_r_hip", 258, (12, 14))]}   # in drawing order (each over the ones before it)
SHELL_SPRITES = (159, 161, 163, 165, 197, 199, 201, 203)
SHOULDER_SPRITES = {"shoulder_l": (77, 79, 115, 117), "shoulder_r": (81, 83, 119, 121)}


def part_pieces(part, specs, picture, whole=False):
    """[(name, own rects, origin, mask)] of a part's pieces: specs [(name, sprite, (c0, r0) in the part's picture)] in
    drawing order. whole: the sprites overlap, and each piece holds all that its own sprite shows (what two of them show
    stands in both, at the same place)."""
    left, top = frame(part)
    boxes = {name: (left + c0, left + c0 + 24, top - r0 - 28, top - r0) for name, _s, (c0, r0) in specs}
    if whole:
        x0, x1 = min(b[0] for b in boxes.values()), max(b[1] for b in boxes.values())
        y0, y1 = min(b[2] for b in boxes.values()), max(b[3] for b in boxes.values())
        rects = {name: [(b[0] - (8.0 if b[0] == x0 else 0.0), b[1] + (8.0 if b[1] == x1 else 0.0),
                         b[2] - (8.0 if b[2] == y0 else 0.0), b[3] + (8.0 if b[3] == y1 else 0.0))]
                 for name, b in boxes.items()}
    else:
        rects = dk.own_rects(boxes, [name for name, _s, _p in specs])
    out = []
    for name, _sprite, (c0, r0) in specs:
        mask = np.zeros((28, 24), bool)
        for rr in range(28):
            for cc in range(24):
                pr, pc = r0 + rr, c0 + cc
                if 0 <= pr < picture.shape[0] and 0 <= pc < picture.shape[1] and picture[pr, pc] >= 0:
                    x, y = left + pc + 0.5, top - pr - 0.5
                    mask[rr, cc] = any(a <= x < b and c <= y < d for a, b, c, d in rects[name])
        origin = (left + c0 + 12.0, top - r0 - 14.0)
        out.append((name, rects[name], origin, mask.tolist()))
    return out


def pieces():
    out = {}
    out["anchor_l"] = part_pieces("anchor_l", ANCHOR_PIECES["anchor_l"], art("ANCHOR_L_ART"), True)
    out["anchor_r"] = part_pieces("anchor_r", ANCHOR_PIECES["anchor_r"], art("ANCHOR_R_ART"), True)
    out["shell"] = part_pieces("shell", [("dread_shell_%d" % s, s, (24 * (i % 4), 28 * (i // 4)))
                                         for i, s in enumerate(SHELL_SPRITES)], art("SHELL_ART"))
    for side, var in (("shoulder_l", "SHOULDER_L_ART"), ("shoulder_r", "SHOULDER_R_ART")):
        tag = side[-1]
        out[side] = part_pieces(side, [("dread_shoulder_%s_%d" % (tag, s), s, (24 * (i % 2), 28 * (i // 2)))
                                       for i, s in enumerate(SHOULDER_SPRITES[side])], art(var))
    return out


GROUPS = {"anchors": [n for side in ("anchor_l", "anchor_r") for n, _s, _p in ANCHOR_PIECES[side]],
          "shell": ["dread_shell_%d" % s for s in SHELL_SPRITES],
          "shoulders": ["dread_shoulder_l_%d" % s for s in SHOULDER_SPRITES["shoulder_l"]] +
                       ["dread_shoulder_r_%d" % s for s in SHOULDER_SPRITES["shoulder_r"]]}


def cap_of(m):
    def cap(src):
        if src.name.startswith("anchor"):      # (the anchors' cuts in their own iron: a cut face seen from the side
            return m["anchor"]                 # read as a black slab on the piece)
        return m["redcut"] if "bulb" in src.name else m["dark"]
    return cap


def build_all(m):
    """The head (hidden) and the parts over it: {group: objects}."""
    head = dh.Head()
    head_top = head.top
    left_anchor = anchor(m, head_top, "anchor_l")
    right_anchor = anchor(m, head_top, "anchor_r")
    anchors_top = dk.Surface(left_anchor + right_anchor).top
    half, whole = shell(m, tops(head_top, anchors_top))
    shells = half + dk.mirror(half, AXES["shell"], "_r") + whole
    left_sh = shoulder(m, tops(head_top, cannon_floor()))
    shoulders = left_sh + dk.mirror(left_sh, AXES["shoulder"], "_r")
    return head, {"anchor_l": left_anchor, "anchor_r": right_anchor, "shell": shells,
                  "shoulder_l": left_sh, "shoulder_r": shoulders[len(left_sh):]}


def clearance(label, objects, under, part, var):
    """Prints how far a part's top stands over what it covers at its sprite pixels' middles (a quarter pixel apart):
    the share of them where what is under pokes through, and the lowest margin."""
    left, top = frame(part)
    pic = art(var) >= 0
    rr, cc = np.nonzero(pic)
    xs, ys = [], []
    for r, c in zip(rr, cc):
        for dy in (0.25, 0.75):
            for dx in (0.25, 0.75):
                xs.append(left + c + dx)
                ys.append(top - r - dy)
    X, Y = np.array(xs), np.array(ys)
    own = dk.Surface(objects).top(X, Y)
    low = under(X, Y)
    there = own > 0.01
    margin = (own - low)[there]
    bad = margin < 0.05
    print("clearance %-10s %5.1f %% of the points it stands on under what it covers (lowest margin %.2f); it misses "
          "%.1f %% of its pixels' points; its top %.2f..%.2f" % (label, 100.0 * bad.mean(), margin.min(),
                                                                100.0 * (1 - there.mean()), own[there].min(),
                                                                own.max()))


def build():
    options = k.args()
    out = mk.outdir(options)
    only = None
    if "only" in options:
        only = set()
        for name in options["only"].split(","):
            only |= set(GROUPS.get(name, [name]))
    k.reset()
    m = materials()
    head, groups = build_all(m)
    if "check" in options:
        head_top = head.top
        anchors_top = dk.Surface(groups["anchor_l"] + groups["anchor_r"]).top
        clearance("anchor_l", groups["anchor_l"], head_top, "anchor_l", "ANCHOR_L_ART")
        clearance("anchor_r", groups["anchor_r"], head_top, "anchor_r", "ANCHOR_R_ART")
        clearance("shell", groups["shell"], tops(head_top, anchors_top), "shell", "SHELL_ART")
        clearance("shoulder_l", groups["shoulder_l"], tops(head_top, cannon_floor()), "shoulder_l", "SHOULDER_L_ART")
        clearance("shoulder_r", groups["shoulder_r"], tops(head_top, cannon_floor()), "shoulder_r", "SHOULDER_R_ART")
    for name, objs in groups.items():
        low, high = mk.bounds(objs)
        print("== %s: %d triangles, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
            name, mk.triangles(objs), low.x, high.x, low.y, high.y, low.z, high.z))
    if "whole" in options:
        for obj in head.objects:
            obj.hide_render = False
        dk.export_whole(head.objects + [o for objs in groups.values() for o in objs], options["whole"])
    dk.remove(head.objects)
    specs = pieces()
    results = {}
    everything = [o for objs in groups.values() for o in objs]
    for part, objs in groups.items():
        others = [o for o in everything if o not in objs]
        for o in others:
            o.hide_render = True
        results.update(dk.export_pieces(objs, specs[part], cap_of(m), options, out, only, check="check" in options))
        for o in others:
            o.hide_render = False
    for name, score in results.items():
        if score is not None:
            print("overlap %-24s %.3f" % (name, score))


if __name__ == "__main__":
    build()
