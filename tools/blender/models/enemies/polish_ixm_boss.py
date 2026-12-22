"""IXMUCANE's boss (sheet R, written r in models.cfg), polished (2026-10-22, round 36): the machine heap (16 2x2
sprites), the boss's eye and lamps lit (enemies of their own over the machine, four frames each) and the heap of
boulders that covers it (12 2x2 sprites). It replaces wave3_af_heap.py (all of it: the heaps of convex boulders on a
mound, the machine as stepped slabs painted pixel by pixel, the eye and lamps halfway through their animation).

Where it appears: IXMUCANE (episode 3, t4300) lays it out from ground enemies: the machine heap 642-657 (event 6, link
142) at x 124 + 24 i, 84 - 28 j pixels above the bottom row, the sheet's layout (R 159 161 163 165 / 197 199 201 203 /
235 237 239 241 / 273 275 277 279: one 96 x 112 picture); the eye 658 (R 167, link 142) at x 134, 53 above (its
sprite's top left pixel at the picture's column 10, row 31) and the lamps 659 (R 169, link 42) at x 134, 25 above (row
59); the cover 630-641 (event 10, ground 2, link 141: drawn after the ground enemies, over the machine heap) at x 100 +
24 i (R 153 155 157 / 191 193 195 / 229 231 233 / 267 269 271: one 72 x 112 picture, 24 pixels left of the machine
heap, so its right two thirds lie over the machine's 48 left columns and hide the machine, the eye and the lamps).
The boss bar is link 142; the events then hold the heaps on the screen and slide them apart and together again
(event 20: the cover about 27 pixels left and back, then the machine heap with the eye and lamps right and back),
over and over. Every heap piece is armour 255 or 0 (never destroyed); the eye (armour 25, animate 1: 167 167 205 205
243 243 281 281 243 243 205 205, cooling from white-hot yellow to red and back) is the target; the lamps (armour 25,
animate 1: 169 ... 283) switch at armour 10 to their damaged sprite R 115, which is blank (default volume: nothing),
so the machine's own dull lamps show then. REEF (episode 6, t5700: compose.expand takes IXMUCANE's boss block by its
boss bar's link 142) brings the machine heap (1548-1563) and the eye (1564) the same way, without the cover and the
lamps: there the machine and its own dull lamps show all fight long. No other enemy, launched ones included, shows
any of these sprites (frame models are safe); R 155 is also dropped by enemies in SAVARA Y's arcade games, where it
shows that piece of the cover. None is another sprite's pixels mirrored, turned or in other ramps.

As the sprites and their 4x upscales draw them (the pictures' columns and rows; lit from the upper left):
- the machine heap: a grey machine on its left (ramp 0, columns 0-37 of rows 13-87; the sprite cuts it straight at
  column 0, where the cover lies over it): a vent block with four vertical fins (columns 5, 9, 13, 17 of rows 19-35,
  their lower ends lit 08-0d) and lower ribs between them; a silver ring (columns 9-33 of rows 37-57) round a big red
  eye (ramp 7 with deep red edges of ramp 4: columns 11-31 of rows 39-55); a lit rod right of the ring (columns
  32-35); under the ring a spine (columns 12-31 of rows 57-86) with three red lamps in silver sockets, the largest
  first (columns 16-27 of rows 60-66, 18-25 of 71-75, 19-24 of 80-82); dark rails off to the left (columns 0-12 of
  rows 66-86); boulders heaped over its top (rows 5-14) and all over the picture's right (columns 28-95): angular
  brown-grey stones (ramp 10, a2-ab) and golden tan ones (ramp 1), a few blue-grey (ramp 0), lit facets at their
  upper left, dark crevices (01, a0-a2) between them;
- the eye's frames (R 167 205 243 281): the lit orb, drawn 3 rows lower than the machine's eye (sprite rows 11-27 =
  the picture's rows 42-58), with the machine's greys round it; the lamps' frames (R 169 207 245 283): the machine's
  pixels round the three lamps (rows 0-8, 11-17, 20-27), each lamp lit in turn;
- the cover: a heap of the same boulders, about 22 of them, 6-25 pixels across (columns 2-64 of rows 0-102).

Built for the game's camera, as GYGES' maw and CORAL's citadel are, in the picture's plane (x, y as the sprites draw
it, z up from the ground) and sheared along the camera's line of sight (y - z tan 20, polish_gyges_wall's
shear_to_camera), so the camera sees every point where the sprites draw it; then cut along the sprites' boxes (bm_cut:
the cuts capped dark):
- the boulders (since 2026-12-22): 44 in the machine heap, 33 on the cover, laid by hand from the sprites (BOSS_STONES,
  COVER_STONES: each its outline, the points of its top with their heights, the height of its girth): each a solid of
  its own (Stone: the convex hull of them with rounded shoulders, its large faces broken into planes, its edges chipped;
  the big ones with ledges and here and there a crack; two on the cover split by clefts laid by hand), leaning on its
  neighbours;
- under them dark rubble (rubble()): a low-poly bed inside the heap's outline, with small stones in its bare places
  (pebbles());
- the machine: the housing, the vent's bed and the spine one plate of the picture's heights (Machine: 2.2, rising from
  its outline over 0.9); what is round on it is round: the ring and the lamps' sockets turned rings, the dull red eye
  and lamps domes, the rod, the rails and conduits pipes with clamps and open mouths, four fins standing in the vent
  (machine_round, conduit).
Painted by the sprite: each boulder in its commonest ramp (golden from a GOLDEN share of ramp 1's pixels on), the mean
shade of its pixels, BOULDER_LIFT lighter; its faces up to FACE_OWN of the way to their own pixels' shade, lighter
towards the game's sun (SUNLIT) and darker where a neighbour or a cleft's other side stands over them (CLEFT_DARK,
covered()); the rubble the sprite's smoothed shade held in ramp 1's dark shades (MOUND); the machine its own greys,
the ring, rod and sockets silver, the dull eye and lamps red glass with a faint glow of their own. A heap's rock takes
ROCK_KEYS colours in all, the same in every piece (a boulder cut by a piece's edge keeps its colour); at most 15
materials a piece. Heights: 0-14 pixels; the cover stands higher than the machine wherever it lies over it
(COVER_HIGH, its second ellipse over the lowest lamp: in play its socket stood through the rubble), so it hides the
machine, the eye and the lamps as the sprites do; background 2 is far above here: IXMUCANE's rock walls are at the
screen's sides.

The eye and the lamps (their own models, at their sprites' centres, sheared the same way): the eye a glowing lens
dome over the machine's eye (its rim at 3.4 in the ring, its top 6.2: it bulges out of the ring), the lamps three
lenses in the sockets (to 4.85); painted by their frames' heat, smoothed between the pixels (ramp 7 its shade, the
deep reds darker, golden glints warm): eight shades of ramp 7 glowing 0.21-0.57 the hotter the more, the rim 0x72.
The eye's frames draw the orb 3 rows lower than the machine's eye: the model lays it on the machine's eye, in its
ring (a sprite 3 pixels off its hitbox, as the old model did); models.cfg moves its glow onto it (dx -0.5, dy 2.3).
Frame models (each frame its own heat): ixm_boss_eye (167), _205, _243, _281; ixm_boss_lamps (169), _207, _245, _283.
The eye leaves a wreck of its current frame's model where it dies (tyrian2.c leave_wreck, as any ground enemy).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera. The machine
heap's whole has its origin at its picture's middle (48, 56): column c is x = c + 0.5 - 48, row r is y = 55.5 - r;
the cover's at its own middle (36, 56). A piece whose sprite's top left corner is the picture's (c0, r0) has its
origin at its sprite's centre (models.cfg origin); the eye's origin is the picture's corner (22, 45), the lamps' (22,
73). All on the ground: height=-4 sets them on the terrain (the same for every piece, the eye and the lamps).

models.cfg: the model lines of ixm_boss_*, ixm_cover_* stay; new model lines ixm_boss_eye_205/_243/_281,
ixm_boss_lamps_207/_245/_283 (origin) and their frame lines; the sprite lines of all of them get height=-4, the eye's
glow dx -0.5 dy 2.3.

2026-12-22, the ratings' finding (the pieces marked 3.8-5.9: "flat", a relief of the sprite with its shading painted
on): the watershed's caps of one heightfield replaced by the solid boulders above, the machine's round parts by round
solids. A brown-grey boulder takes the warm ramp 1 only under WARM 4.3 (it was 5.5: the cover read olive where the
sprite is chestnut and pinkish brown with a few golden stones). The boulders are the object, not the map's ground:
IXMUCANE's ground is plain earth and its walls tan scales, no such stone stands anywhere on its maps, and both heaps
slide over the ground (event 20). (The notes of 2026-12-19 below on seams, caps, facets and the heat of the heap's own
eye are about the heightfield it replaced.)

2026-12-22, round 3, the critic's finding on those boulders (4-6: "large plain facets, ridge lines that look drawn on,
the browns dull or dark"): the light crest lines are gone; the stones are broken as described above (chop, wear,
split: planes, chips of 1-2 pixels, ledges, cracks), so their ridges are shape. The first try, a straight crack or two
through every big stone, read as scratches again: under half of them have one now, a crooked one from the rim. A third
of a boulder's shade is the light on its faces, so its top is the lightest, as the sprite's highlights are. R 153's
lump is three stones along the sprite's diagonal and R 271's two (COVER_CLEFTS); a small stone each at the feet of R
165's and R 279's. The pipes are 2.4-3.5 thick with pairs of flanges, end caps with a dark bore and a bright line
along their tops. The brown boulders of middle shade are lifted less (BROWN: R 153's read as pinkish tan). Of the
brown boulders' middle shades the faces away from the sun are ramp 1's (COOL_SIDE; drawn face by face at random they
were speckles on the chips). The cover's rubble keeps over what of the machine lies under it (over_machine; ray cast
from above and along the camera's sight: nothing of it shows through the closed heap). ROCK_KEYS is 9 on the machine
heap: with more, two pieces went over fifteen materials and the merging changed the glass's and the ring's colour at
the cut.

2026-12-19, the critic's finding (rules 985-1000 and 1003-1014: outlines stepping pixel by pixel, the seams wide black
blotches with stepped borders, the eye and the lamps tiled with hard-edged squares, the rock in shade grey-brown where
the sprite's is chestnut):
- the outline: polish_gyges_wall's Contour of the sprite's mask (OUTLINE), given to the Plate (outline=): its border
  points lie on that curve and the mound rises from it (it rose from the cells' own stepped border); the Plate's top
  is the heights between the grid's points, so the moved points keep the caps' planes;
- the seams: the cells along the borders between the boulders' caps (Whole.seam, SEAM_BLUR, LINE), dark, a cell's two
  triangles the same, the boulder's colour running SEAM_RIM shades down beside them. They were the sprite's near-black
  pixels under each triangle's middle: wide blotches, their borders combs of triangles, and not where the caps meet;
- the mound between the caps (the sprite's boulders in shade, which have no cap): the sprite's shade, smoothed
  (MOUND_BLUR), in ramp 1's dark shades (MOUND; RAMP_SHADES[1] down to shade 2). It was the crevices' 0xa2 all over;
- the boulders' colours: BOULDER_LIFT by the ramp (the brown-grey ramp 0xa and the greys 1.4, the warm ramp 1 0.5:
  ramp 0xa's middle shades are grey-brown, not brown, and the game's light takes them darker than ramp 1's); a
  boulder of ramp 0xa whose mean shade is under WARM is painted in ramp 1 (0xa's shades 5-8 are grey-brown, the
  sprite's rock in shade is the chestnut of 0xa's shades 2-4 and of ramp 1);
- a cell across a crease between two facets, or down a cap's side, keeps the heightfield's smooth normals
  (FACET_FLAT): flat, its two triangles differed, a hatched comb along every steep side;
- the dull eye and the lamps in the heap: their heat smoothed between the pixels (Whole.heat, GLASS_BLUR), as the
  lit lenses are (they were the pixel under each face: squares).
The silhouettes as the camera sees them still cover the sprites' (--check: 0.92-1.00 a piece, as before); the lit
eye's and lamps' models (group lit) are as they were. Left: a facet that grazes the sun shows a fine regular hatch on
the critic's board (sprites 195, 233): the game's shadow map on a face along the light, the same with sharp shadows
(TYR3D_SHADOW_SOFTNESS=0) and with smooth normals; not the model's.

Replaces wave3_af_heap.py (all of it: delete it) and, with polish_flying_stone.py (which replaces wave3_af.py),
wave3_af_kit.py and wave3_af_art.py (only those two read them: delete them).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each piece's silhouette
against enemy_R.png as the camera sees it, and from straight above), --only <model or group,...> (groups ixm_boss,
lit (the eye and the lamps), ixm_cover), --preview <prefix> (each model's top and 3/4 views).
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
from mathutils.geometry import delaunay_2d_cdt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_deli_boss as db  # noqa: E402  (join)
import polish_dread_kit as dk  # noqa: E402  (region_outlines)
import polish_gyges_wall as gw  # noqa: E402  (the picture-plane heightfield, its grid solids, the camera's shear)
from polish_gyges_wall import Pic, parse, blur, Plate, shear_to_camera, dilate, smoothstep  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402

TAN_T = gw.TAN_T
SUN = np.array(gw.SUN)
STEP = gw.STEP                    # the heightfield's grid (pixels); its lines are the sprites' edges

# Sheet R 159-165 / 197-203 / 235-241 / 273-279: the machine heap, 96 x 112 (rows top to bottom; each pixel its
# palette index in hex, '..' none; trailing transparent pixels left out).
BOSS_ART = """
..
..
..
..
......................................................................................010101010101010101
............................................................................0101010101a0a1a1a2a2a2a1a001
....01....................01010101..............................010101010101a2a3a4151515a4a3a2a2a2a1a0a201
....01010101........01010101a4a4a30101................01010101010115151616171817161616a4a3a3a2a2a1a0a1a4a0
....a00101010101..01a6a6a7a7a5a5a5a5a301..............01a3a4a3a3..a41716171716151515a4a4a3a3a1..01a1a1a5a101
....a1a0a0a2a1010101a6a9a7a6a5a5a5a5a4a10101......010101a4a4a4a4..a41516171615151515a3a1a1....a2a301a0a3a101
....a1a2a2a3a2a1a0a2a3a8a8a6a6a5a6a5a5a3a10101..0101a4a3a4a6a7a6..a4a4151716151515a3a1a415a3a1a1a2a201a0a101
....a2a4a2a5a1a2a1a1a2a4a6a8a7a6a6a6a5a4a0a20101a3a3a4a5a7a7a5a4a1a4a4a41618161515a3a11515a1a3a3a3a3a2a00101
..a1a1a4a6a6a5a4a1a1a2a3a4a5a6a7a8a6a5a3a0a2a4a6a7a7a8a7a5a4010101a2a4a4a416181515a301a2a1a2a3a3a3a3a3a2a00101
0101a0a0a0a2a2a3a2a0a1a3a4a4a4a5a5a5a4a3a0a1a2a5a5a5a5a3a30101a2a2a0a2a3a4a41518a5a2a0a1a2a3a3a3a3a3a3a3a101a201
0101010101a1a2a3a3a2a0a2a3a3a3a3a3a3a3a2a0a1a1a1a2a3a3a30101a3a2a2a2a001a1a3a3a6a4a1a3a3a4a3a3a3a3a3a3a3a2a0a3a301
0101010101a1a2a3a2a2a1a1a3a3a3a3a3a3a3a1a0a0a2a2a0a1a30101a3a3a3a2a2a1a10101a0a0a0a2a3a4a3a3a3a3a3a3a3a3a2a1a3a1a301
0101010101a1a2a2a2a2a0a0a1a2a3a3a3a3a3a1a0a2a2a3a2a1a201a1a3a4a4a3a3a2a2a001a1a1a1a1a1a4a3a3a3a3a3a3a3a3a1a1a3a2a4a401........0101010101
0101010101a0a1a2a2a1a0a0a2a2a2a2a2a2a2a0a0a2a2a3a3a1a101a2a3a4a4a4a4a3a3a0a1a2a2a3a4a2a1a3a3a3a3a3a3a3a1a1a1a1a2a4a5a401010101a1a2a2a1a0a1a0
0101010101a0a1a2a2a1a0a0a1a2a2a2a2a1a1a0a0a1a2a3a3a1a001a2a3a4a4a4a5a4a3a0a1a304040504a0a1a3a3a3a3a2a2a2a3a3a4a3a1a3a3a3a2a3a3a3a4a2a2a2a1a1a0
010101010101a0a1a1a1a0a0a1a0a0a0a2a0a0a0a0a0a1a2a2a1a001a2a3a4a5a5a4a3a3a0a4040505050403a0a2a2a2a2a3a4a4a3a4a5a5a3a1a2a2a2a4a415a2a2a2a2a2a2a001
01010101010101a0010101a0010101a0010101a0a0a0a1a2a1a0a001a2a3a4a4a3a3a3a2a1a4050505060403a3a3a3a3a4a4a5a5a3a4a5a5a5a1a2a4a41515a4a2a2a2a2a2a2a2a001
0101010101020101010201010102010101020101010101a0a0010101a2a3a3a3a3a3a3a2a40505050506040303a3a3a4a5a5a5a5a3a3a4a5a4a31515161615a3a2a2a2a2a2a2a2a2a001
0202020201020101010201010102010101020101010101a0a0010402a2a3a3a3a3a2a203050505050507040303a4a5a5a5a5a5a5a4a2a3a3a4161616171715a3a2a2a2a2a2a2a2a2a101
02020202010201010102010101020101010201020204010101010502a2a3a3a3a3a20405050505050607040404a5a5a5a5a5a4a4a4a3a61717171717171915a3a2a2a2a2a2a2a2a2a2a001010101
01010202010301010103010201030101010301020304040303040502a2a3a3a3a1a20505050505060608040404a5a5a5a4a4a6a6a6a5a61817191818181915a3a2a2a2a2a2a2a2a2a2a101a0a1a0a2a0
02020102010401010104010201040101010401020404040403040502a2a3a3a1a2a50505050506060608040404a5a3a4a5a6a6a6a6a6a51618191919191a15a3a2a2a2a2a2a2a2a2a2a001a1a2a4a4a2a1
02020102010401010204010302040201020401020506060403040503a2a3a2a1a505050506060606060a040404a3a3a4a7a7a6a6a6a6a6151617191a1a1a16a3a2a2a2a2a2a2a2a2a2a0a0a0a2a4a5a3a2a0
04030103020601020306010403060202030601010101010102030503a2a3a1a31505050606060707090a040403a4a4a6a7a9a7a6a6a6a6a615a417191a1c16a3a2a2a2a2a2a2a2a2a201a0a1a3a4a6a4a3a201
05030103010701030307010403070202030602040707060604010503a2a2a21505050606060607090908030303a4a4a6a6a8aaa8a7a6a6a6a6a3a317191c16a3a2a2a2a2a2a2a2a2a101a0a2a3a4a7a3a3a301
06040103010901050409010504090203040802040706060604030402a0a0a405050506060708090805030303a3a4a5a6a7a7a9aaa8a7a6a6a6a5a2a3171815a3a2a2a2a2a2a2a2a2a001a1a3a4a5a8a3a3a301
05040204030d0106050d0106050d0205050d01050a0c0d0c07020102a1a10505050606090808050404a3a3a3a3a4a5a6a7a7a8a9aaa9a7a6a6a6a4a2a31615a2..a0a0a0a0a1a2a1a0a1a2a4a5a5a9a3a3a301
04030203020a0205040a0105040a0305040a02040603040504010102a1a104060707070704040404a3a3a3a2a3a4a5a6a7a7a7a8a9aaa9a6a6a6a5a3a1a2a4..01a2a2a2a1a001a0a1a2a3a3a4a5a5a3a3a201
010102030208030504080204040803050408030406040b0704020204a2a30203040404040404a4a2a4a5a5a5a3a3a5a6a7a7a7a8a8a8aaa8a6a6a6a4a20101a0a2a2a2a2a2a1a1a1a1a3a3a3a3a3a3a3a2a101
03040403010803050408020504080305040803040603090604030607a2a4a4020203040403a2a2a2a5a6a5a6a4a2a3a5a6a7a7a7a8a8a8aaa9a6a6a5a4a101a3a2a2a2a2a2a2a0a1a2a3a3a3a3a3a3a2a20101
040404040208030504080206040803060408030506020a0503040706a2a4a3a202020202a2a3a5a7a8a8a6a6a4a4a2a3a5a6a7a7a8a8a8a8aaa9a6a5a5a4a0a2a3a2a2a2a2a001a2a2a2a3a3a3a3a2a0a101
04040404030a0305040a0206040a0306040a030606020804020607050303030201a3a4a4a4a7a9a9aaa9a8a7a6a3a101a5a6a6a7a7a8a8a8a8a9a9a7a5a5a3a0a2a2a2a2a001a1a1a2a2a2a3a2a0a0a0a001
......0403030205030302060304020503030206060306040406070505040201020304a5a5a5a5a4a4a3a3a3a3a3a101a4a5a6a7a7a8a8a8a8a8a8a8a7a5a4a1a0a1a1a001a0a1a1a1a2a2a1a1a2a2a1a101
..........04040506060607080a02040506050606040601030706020302040405050605a5a4a4a3a3a3a3a3a3a1a0a0a5a5a6a7a7a7a8a8a8a8a8a8a8a6a5a30101010101a0a0a1a1a1a0a1a4a4a3a10101
............040506060708080b0104060606060503010203040203050403050505050503a3a3a3a3a3a3a3a101a1a1a5a5a6a6a7a7a8a8a8a8a8a8a8a7a6a4a4a20101a0a0a001a0a0a1a3a4a4a3a2a101
..............0506070708080b010305a571717272724343030405060401030403030303a0a10101a1a1a2a1a3a2a0a4a5a6a5a5a5a6a7a8a8a8a8a7a6a4a4a4a1a101010101a0a2a2a4a4a4a4a2a1a1a101
..............05070708080c0701a57171747473737474727012040603020202050505010101a1a4a6a6a6a6a6a4a2a1a3a3a3a3a3a3a3a3a3a3a3a3a3a3a3a2a0a0a1a1a2a2a4a4a5a5a6a5a4a2a1a1a1a101
................0708080b050243717374747473757876747372707002050606050503030604a4a6a6a6a6a6a6a4a3a1a0a2a2a2a2a2a2a2a2a2a2a2a2a2a101a0a0a3a5a4a4a5a5a5a5a5a5a4a2a1a1a1a10101
..................0a0c0502447274767576757577797775737373720104060606060404070705a6a6a6a6a7a6a2a0a0a0a1a1a1a1a1a1a1a1a1a1a1a1a001a0a1a0a3a5a5a5a5a5a5a5a5a5a5a1a1a1a1a1a10101
..................0201024473747577797a7a7676777675747374757342050606060504070707a6a6a7a8a6a4a1a0a1a1a0a1a1a1a1a1a1a1a0a0a0a0a0a0a1a101a4a6a5a5a5a5a5a5a5a5a5a1a1a1a1a1a1a101
..................0302a571747477787e7f7d7775757677747374767572a40706060402070707a7a9a8a6a4a2a1a1a1a1a1a2a3a2a0a1a2a1a1a1a1a1a1a1a1a101a5a8a6a5a5a5a5a5a5a5a1a1a1a1a1a1a1a101
..................01014371747576797e7f7e7877787a79757374787474430806070201070706a9a8a5a3a3a0a2a2a2a3a3a4a4a4a201a1a2a2a2a2a2a2a2a2a2a0a4a5a8a7a5a5a5a5a5a5a1a1a1a1a1a1a1a101
..................02027071737575777a7b7a7576787a797573747974734208040a0301020907a9a4a3a3a0a1a3a4a4a4a4a5a5a5a5a4a1a1a3a3a3a3a3a3a2a0a0a3a4a5a7a8a6a5a5a5a1a1a1a1a1a1a1a1a1a101
....................047070717375767475767574757676737478797574710a010d030401010501a3a3a2a2a4a4a4a4a4a41515151515a5a2a101a1a1a1a101a0a2a3a4a4a5a7a9a8a5a4a1a1a1a1a1a1a1a1a1a10101
....................04707171717375757575747373747373777a797575420b020c030503010101a3a3a0a415161616151515161515151515a5a2a2a1a10101a2a3a3a4a4a5a5a5aaa5a1a1a1a1a1a1a1a1a1a1a10101
....................067171727171717273737373727374767a7c747475420a030a030605010101a2a0a2a3161616161616161516151615151515a5a5a4a1a0a3a3a3a4a4a5a5a5a5a5a1a1a1a1a1a1a1a1a1a1010101
....................0708707272727271717172727375787b7d77737573430b02080306060301a3a201a3a4161716161716161615161516151615151515a4a1a3a3a3a4a4a5a4a2a2a5a1a1a1a1a1a1a1a1a1a0010101
....................090a7071727272727373747578797a7a7573747472a30b01010206060401a101a1a4a4a4171817161716161616161516151615151515a4a2a3a3a4a4a2a1a1a1a4a1a1a1a1a0a0a0010101010101
..................02060c090471727373737475767676767374757372120a0801010206060201a0a1a4a5a4a4151817171617161716161616161516151515a5a2a3a3a3a2a1a1a1a1a3a1a0a0a0..5050a0010101a00101
..................0103070b09707172737374757575737475757242a20c090701010205050201a1a3a4a4a4a4151619171716171617161716161616161615a4a2a2a2a2a2a1a1a1a1a3a10101020202020101a1a2a1a101
................05030305080c0a07427172757676757473727242070d0b0702030403030301a3a4a6a5a4a4a4151517181817171717171617161616161515a5a101a1a1a1a1a1a1a1a001a002020303020101a2a2a20101
..............0604040203060a0a09070442727272727142a2a20a0c090503010304050101a1a5a6a5a4a4a415151516181817171717171717171818171515a3a001a0a1a1a1a1a1a101010203030303025001a20101
............030504050303030609090706010202020102060a0a0b080303030103040603a1a4a7a5a4a3a4a51515151517191817171717171718181615a4a3a101010101a0a0a1a1a101a002020303020250010101
..........04030504050504030304040605010108060201050707050303030401030405a2a0a3a3a2a3a41515151515151619191717171718191716a4a3a3a3a0a1a1a1a0a1a001a0a00101500202020250a001
..........04030504050506040404030303020201010101030402020303040402030404a2a0a1a1a0a2a4151515151515151619191717191916a4a3a3a3a3a3a1a2a2a2a2a1a101a0a101015001010150a001
..........0303050405050606050405090a0a0906040404040404030304040403020404a3a3a1a1a2a4a41515151515151515171917191815a4a3a3a3a3a3a2a1a2a2a2a2a3a1a0a0a0a001..505050a00101
..........05040504050506060503090c08017001707272727205050405040405020203a3a3a1a2a2a3a41515151515151515171c191816a4a3a3a3a3a3a3a1a1a2a3a3a4a4a3a3a0010101a0....a0a001
..........04030504050506040202060901700101017273737272060603020305040301a1a2a3a3a2a3a41515151515151515161c1916a4a3a3a3a3a3a3a2a1a2a3a4a4a4a4a4a4a3a1a101010101a00101
..........03020403040405010101017273767371727576747374720102010205040401a2a3a4a3a2a3a4a415151515151515151a1715a3a3a3a3a3a3a3a1a1a2a3a4a4a4a4a4a4a4a3a3a101a0a0a001
..........02010302030404010101017376777401017474727476720201010103040401a2a4a5a3a3a2a3a415151515a51515151aa4a3a3a3a3a3a3a3a2a1a1a2a3a4a4a4a4a4a4a4a4a4a3a2a101a00101
..........01010201020303050101017273757101010171727676720202010102030301a3a4a5a5a3a2a3a4a4151515151515151aa4a3a3a3a3a3a3a2a1a1a1a2a3a4a4a4a4a4a4a4a4a4a4a4a3a101a201
..........01010201020303070101010172717001010170757772060501010102030301a3a4a5a5a3a3a2a3a4a415151515151519a4a3a3a3a3a3a2a1a1a0a1a2a3a4a4a4a4a4a4a4a4a4a4a4a4a3a1a301
..........01010101020303040501010103010101017173737206080501010101030301a3a4a5a5a4a3a2a2a3a4a4151515151518a4a3a3a3a3a2a1a3a2a0a1a2a3a4a4a4a4a4a4a4a4a4a4a4a5a4a2a101
..........05050505050606060103010103020603030303030304040101010102030301a3a5a5a5a5a4a3a1a3a3a4a41515151518a4a3a3a2a2a1a4a6a4a2a1a2a3a4a4a4a4a4a4a4a4a4a4a4a5a5a2a2a201
........01010101010101010101030302050907070606060403010101010102030301a1a3a5a5a5a5a4a4a2a1a2a3a4a4a4151517a3a2a2a2a1a0a3a4a3a2a1a0a2a3a4a4a4a4a4a4a4a4a4a4a6a5a2a2a201
......01010101010102020202020303050b08737574727372050402010101030301a3a3a2a3a4a5a5a4a3a2a1a0a0a2a4a4a4a416a2a2a2a1a1a0a2a3a3a2a1a0a1a2a4a4a4a4a4a4a4a4a5a6a5a2a2a2a201
....0304040404040405060601010303020509070706060604030101010101020303a4a4a3a3a3a3a3a3a3a2a2a2a1a0a0a2a3a3a2a0a0a0a0a001a1a2a2a2a101a0a1a2a3a4a5a6a6a6a6a6a5a2a2a2a2a201
01010101010101010101020202020303050b08737573707171050301010105030301a4a4a4a4a3a3a2a2a2a1a3a4a4a3a2a1a1a1a2a0a0a1a1a1a001a0a1a1a0a0a0a1a0a1a2a2a2a2a2a2a2a2a2a2a2a2a201
01010101010101010102030306020303070a73767a757171717201010101050301a4a5a5a4a4a4a4a4a4a2a1a3a4a3a3a2a1a0a0a1a2020202020201a0a0a0a0a0a1a1a1a0a1a2a2a2a2a2a2a2a2a2a2a2a201
030303030303030303040506020203030506727474707001747301010101050201a41515151514a4a4a4a4a4a3a3a3a3a3a0a203030302020202020201a001a2a3a2a1a1a1a1a1a1a2a2a2a2a2a2a2a2a2a201
010101010101010101010202030303030405720101010172757301010101020101a5151515151515a5a4a4a4a4a3a3a2a2a00303030404020202020201a0..a3a3a3a2a1a1a1a2a1a1a1a2a2a2a2a2a2a20101
010101010101010101020303060103030304037001010172010604010101a4a4a5a5151515151515151515a4a4a4a4a4a3a1030303030403020202020101a01414a3a3a3a1a1a2a2a2a1a1a1a2a2a2a20101
010101010101010101020203020203030303040403030304050605010101a4a4a5a615151515151515151515a4a4a4a4a3a103030303040503020202a101a015141414a3a3a2a2a2a2a2a2a2a1a1a10101
010101010101010201010106020704040404057275767372720603010201a3a4a516151515151515151515151514a4a4a4a1a20303030405030202a1a101a01514141414a3a3a3a2a2a2a2a2a2a20101
010101010101010201010105010602030303040373737272040501010201a3a4151615151515151515151516161616a5a4a2a203030404050302a2a1a0a0a0a31614141414a3a3a3a3a2a2a2a2a201
010101010101010201010104030202020304060905040404040401010101a4a4a5a6151515151515161616161617171716a3a202030405040202a0a0a0a0a001151514141414a3a3a3a3a3a2a2a201
010202020201010201010104020101010203080474720171040301010101a3a4a5a615151515161616161616171717171614a3a10203040302a0a0a0a0a0a0a0a216151414141414a3a3a3a3a2a201
010101010101010101010104020501010201017173700101720301010101a3a4a5a616151616161616161717171717161514a4a3a1a0a1a1a0a0a0a0a0a0a0a0a01416151414141414a3a3a3a3a301
01010101010101......0103010401010101010101010101010201010201a3a4a5a617161616161617171717171615141414a4a4a3a101a0a0a0a0a0a0a1a1a0a0a21416141414141414a3a3a3a301
01010101010101......0103010201010101010101020302010101010201a3a4a5a6161717171717171717161514141414a4a4a4a3a201a0a0a0a0a1a1a1a2a2a0a0a2161614141414141414a3a301
01010101010101......0103010302030303030301010101030303030301a201a1a3a4141414141414141414141414a4a4a4a4a2a3a101a0a0a0a1a1a1a2a2a3a2a0a1a21616141414141414a4a401
01010101010101......0103010201010101010101....01010101010101a2a2a0a2a3a3a41414141414a3a3a3a3a3a3a3a3a3a20101010101a0a1a1a2a2a3a3a4a0a0a1a21615141414a3a3a30101
....................0102010101............................01a2a2a2a1a1a1a0a1a0a1a1a1a2a2a2a2a2a2a3a3a2a1a00101010101a1a1a2a3a3a4a5a1a0a0a0a3a3a3a3a3a3a30101
..........................................................01a2a2a2a2a0a1a2a3a2a1a0a1a1a2a2a2a2a3a2a101a1a1a001010101a0a1a3a3a4a4a3a0a1a2a2a1a0a0a0a3a301
..........................................................01a2a2a2a2a1a1a4a4a3a3a101a1a1a2a2a2a0a0a0a1a1a1a001010101a0a2a3a4a4a3a1a0a2a3a4a0a0a0010101
..........................................................01a2a2a2a2a1a1a4a4a4a3a2a101a0a2a2a0a0a1a1a1a1a1a10101010101a2a2a2a1a0a0a2a3a4a1a0a001
..........................................................a101a1a2a2a0a2a4a4a3a3a2a201a0a1a0a0a1a1a1a1a2a2a1010101010101a0a0a0a0a0a1a1a1a0010101
..........................................................0101a1a1a001a4a4a4a3a2a2a2a0a0a001a0a1a1a1a1a2a2a3a20101010101a0a0a0a0a0a0a0a0a001
..........................................................0101a0a001a2a4a4a4a3a2a2a2a2a00101a0a1a1a1a1a2a2a2a3a10101010101a0a0a0a0a0a00101
............................................................01a2a201a3a4a4a4a2a2a2a2a2a00101a0a1a1a1a2a2a2a2a2a4a101010101010101a0a00101
............................................................01a4a301a4a4a4a4a2a2a2a2a2a00101a0a1a1a1a2a2a2a3a3a4a6a101a0010101010101
............................................................01a3a201a4a4a4a4a2a2a2a2a2a10101a0a1a1a2a2a2a3a3a3a4a5a6a201a001010101
............................................................01a0a101a4a4a4a3a2a2a2a2a2a10101a0a1a1a2a2a3a3a3a4a4a4a5a6a1a1a00101
..............................................................010101a4a4a4a3a2a2a2a2a2a1a001a1a1a2a2a3a3a3a4a4a4a4a4a5a3a20101
................................................................0101a4a4a3a3a2a2a2a2a2010101a1a1a2a3a3a3a4a4a4a4a4a4a4a4a301
..................................................................01a4a4a3a3a2a2a2a2a201..0101a1a2a3a3a4a4a4a4a4a4a4a3a3a201
..................................................................01a4a4a3a2a2a2a2a20101....0101a1a1a4a4a4a4a3a2a2a2a2a2a101
..................................................................01a4a4a2a2a2a2a20101........0101a1a1a2a2a2a2a1a1a1a1a1a101
..................................................................01a4a2a2a201010101............0101a1a1a1a1a1a1a1a1a1a1a101
....................................................................01010101......................01a1a1a1a1a1a1a1a1a1a10101
..................................................................................................0101a1a1a101010101010101
....................................................................................................0101010101
..
..
..
..
..
..
"""

# Sheet R 153-157 / 191-195 / 229-233 / 267-271: the cover, 72 x 112.
COVER_ART = """
................................................................................0101a1a2a2a2a3a3a20101
................................................................................01a2a3a4a4a5a5a5a5a5a201
................................................................................01a3a4a4a5a5a5a5a5a5a5a201
................................................................................01a4a4a5a5a5a5a6a6a6a6a6a201
..............................................................................0101a5a5a5a5a5a6a6a6a6a6a6a6a101
............................................................................0101a3a6a5a5a5a6a6a6a6a6a6a6a7a3a20101
..................................................010101010101010101010101010101a4a7a5a5a6a6a6a6a6a6a6a6a7a3a5a301
................................................01a0a0a2a3a3a3a3a3a3a3a301010101a5a7a5a5a6a6a6a6a6a6a7a7a8a4a5a401
................................................01a1a2a4a4a4141414a4a40101a001a0a5a7a5a5a6a6a6a6a6a7a7a7a8a5a5a401
................................................01a0a4171414141414..01a4a2a2a0a0a5a8a5a6a6a6a6a6a7a7a7a7a8a5a5a401
................................................01a01416141414a3....a4a4a4a3a0a1a4a8a7a6a6a6a6a7a7a7a7a7a8a5a5a1a0
..............................................01a2a215161414....1514a5a5a4a4a2a1a2a8a7a6a6a6a7a7a7a7a7a7a8a5a20101
..............................................01a1a3151714....161616a6a4a4a4a3a1a2a7a8a6a6a7a7a7a7a7a7a7a8a40101
..............................................01a1a31416....a31516a6a5a5a4a4a4a2a2a6a9a6a7a7a7a7a7a7a7a8a6a0
............................................0101a2a314..a2a2a3a5a6a6a7a7a7a6a5a2a2a6a9a7a7a7a7a7a7a7a7a7a0
..................................010101010101a4a401..a0a2a2a3a5a6a6a6a7a8a7a6a4a3a4a9a7a7a7a7a7a7a7a8a2
................................01a0a2a2a10101010101a1a0a1a3a3a5a6a6a6a6a7a8a6a6a5a3a9a8a7a7a7a7a7a8a701
..............................01a0a2a2a3a3a3a3a4a4a4a3a1a2a3a4a6a6a6a6a6a7a7a8a6a6a3a7a9a8a7a7a7a8a8a401
..........................0101a0a2a3a4a4a4a4a4a4a4a5a5a3a1a3a5a6a6a6a6a6a7a7a8a8a6a4a5a9a8a8a8a8a8a9a401
......................0101a0a1a3a3a4a4a4a4a4a4a5a4a4a5a5a5a2a3a5a6a6a6a6a7a7a7a8a7a5a4a9a9a8a8a8a9a9a301
..................0101a0a2a2a2a3a4a4a4a4a4a4a5a5a3a4a4a6a6a5a2a3a5a6a6a7a7a7a7a8a6a5a4a6a9a9a9a9aaa8a301
..................01a1a2a2a2a2a2a3a4a4a4a4a5a5a5a3a4a4a5a6a6a6a2a1a5a7a7a7a7a8a8a6a4a4a4a9a9a9aaaba7a401
................01a0a1a2a2a3a3a3a2a3a4a4a5a5a5a5a3a4a4a4a5a6a6a6a3a2a5a7a8a8a8a6a5a4a4a2a8a9a9aaaba7a4a1
................01a0a1a2a3a3a4a4a3a2a3a4a4a5a5a5a3a4a4a4a4a5a6a6a6a3a0a3a5a5a5a5a5a4a4a2a6a9a9aaaba5a4a2
................01a0a1a2a2a4a5a5a4a3a3a3a4a3a3a3a3a4a4a4a4a4a6a7a8a5a0a1a3a4a5a4a4a4a3a0a4aaaaaaaba5a4a2
................01a0a1a2a1a4a5a5a5a5a4a3a3a4a4a4a4a4a4a4a4a5a6a7a8a6a3a001a1a1a1a1a2a2a1a3a9aaaaaba5a4a2
..................01a1a2a1a4a5a6a6a6a5a5a4a3a4a4a4a4a4a4a4a5a7a8a9a6a3a2a1a2a2a3a2a3a3a2a2a7abababa5a4a2
..................01a1a2a0a4a5a6a6a6a6a6a5a5a4a4a4a4a4a4a5a6a8a8a9a5a2a2a4a5a4a1a416a7a4a3a5a9ababa5a4a2
....................010101a4a4a5a6a6a7a7a7a7a7a6a5a5a7a8a8a8a8a9aaa4a3a3a3a4a2a216191716a4a4a7abaaa5a4a2
....................010101a3a3a4a5a6a6a7a7a8a8a8a8a8a8a8a8a8a9aaaaa3a3a3a3a3a2a4177b171716a4a5a8a7a5a5a3
................0101a1a1a101a2a3a4a5a5a6a6a7a8a8a9a9a8a8a8a8aaaba9a3a3a3a3a3a2a4161c19181717a5a5a5a5a5a3
............0101a3a4a4a3a10101a2a3a4a4a5a6a7a7a7a8aaaaa9a9aaaaaba7a3a3a3a3a3a21516161a1a181717a6a4a3a101
..........01a2a4a4a4141414a2a201a2a4a4a4a4a5a5a6a7a7a9abababababa5a3a3a3a3a2a21616161617191918a7a7a6a3a1
........01a4a414141414141414a301a0a3a4a5a4a4a4a5a6a7a7a8aaacadaaa3a3a3a3a3a2a2a41616161616171919a6a6a5a2
......01a315151515141414141414a201a3a3a5a5a5a5a4a4a4a6a7a7a9acaaa3a3a3a3a3a1a3a4151616161616161717a5a4a1
....01141515151515151514141414a30101a3a5a5a5a5a5a5a4a4a6a7a7a9a7a3a3a3a3a1a1a2a3151516161616161615a4a201
..01a3151515151515151514141414a3a101a3a4a5a5a5a5a5a5a4a3a4a5a7a6a3a3a2a1a2a3a3a2a415151616161616a4a4a5a3a2a3a2a3a101
01a3a4151515151515151514141414a3a301a2a4a5a5a5a5a5a5a5a4a3a2a2a2a1a1a1a3a3a3a3a2a2a4151516151515a4a5a6a6a5a5a5a5a4a10101
01a1a2a3141515151515141414a3a3a3a301a2a3a4a4a5a5a5a5a5a3a2a5a6a4a3a4a4a4a3a3a3a3a2a1a3a4a4151515a3a5a6a8a7a7a7a6a6a5a5a001
..01a1a2a2a2a2a2a2a2a2a0010101010101a2a2a3a4a4a4a5a5a4a2a3a608060505040404040404a4a3a2a1a1a4a4a4a3a5a6a9a8a7a7a6a6a6a6a6a101
....01a1a1a2a2a2a2a2a0a1a4a5a5a5a5a6a6a2a2a3a3a4a4a4a4a3a4060807060505040404040405a6a4a2a0a1a2a3a0a5a6a8a9a7a7a7a7a6a6a6a5a0
......01a0a1a2a2a201a2a5a5a5a5a5a5a5a5a6a5a3a3a3a3a3a3a3a4060908070605050404040506a5a3a3a2a1a1a201a5a5a7aaa8a8a7a7a7a6a6a6a301
........01a0a0a101a2a5a5a5a5a5a5a5a5a5a6a6a6a5a3a3a3a3a3a3060908070706050505050606a4a3a3a2a3a4a201a3a5a7a9aaa8a8a7a7a7a6a6a5a001
..........010101a4a5a5a5a5a5a5a5a5a5a5a6a6a6a6a6a5a3a3a3a40509090807070606060607a3a3a3a3a2a4a5a3a2a1a5a5a8aaa8a8a8a8a7a7a7a6a301
..........0101a5a5a5a5a5a5a5a5a5a5a6a6a6a6a6a6a6a6a6a5a5a404080a0808070707070806a4a3a3a3a1a4a5a5a4a1a4a5a6aaa9a8a8a8a8a7a7a7a601
........0101a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a503060a0908080808090504a4a4a3a3a1a4a6a6a6a1a2a5a6a9aaa8a8a8a8a8a8a7a6a1
........01a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a7a7a7a6a6a504070a090909090706a5a4a3a3a3a3a4a6a8a9a3a1a3a6a8aaa9a8a8a8a8a8a8a7a5
........01a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a6a7a7a7a7a7a8a7a6a504090a0a09060505a5a4a3a2a3a3a3a3a4a4a4a2a0a5a6aaa9a8a9a9a9a9a9a9a8a0
........01a4a5a6a7a7a7a7a7a7a7a7a7a7a7a7a7a7a7a7a7a7a8a9a7a6a6a504070807050505a5a4a1a1a3a2a1a3a4a4a4a4a2a2a6a9aaaaaaaaaaaaabaaa501
........01a4a4a4a4a5a6a6a7a7a7a7a7a7a7a7a7a7a7a7a8a8aba9a7a6a6a6a2030605050505a4a101a2a3a4a2a1a2a3a4a4a3a3a4a7aaaaaaaaabaaa7a4a3a1
........0101a4a4a4a4a4a5a6a6a7a7a7a7a7a7a7a8a8a8a9aaa9a6a6a5a5a5a3a1a3040404a3a101a1a4a4a4a4a2a1a2a3a3a3a3a4a4a9abaaa8a7a5a4a3a3a1
..........01a4a4a4a4a4a4a4a4a5a6a7a7a7a8a8a8a9a9a9a7a6a6a5a5a5a5a4a3a2a2a2a2a2a101a3a4a4a4a4a4a2a2a1a0a2a4a5a2a4a7a7a4a4a3a3a3a301
..........01a2a3a4a4a4a4a4a4a4a4a5a6a6a6a6a6a6a6a6a6a5a5a5a5a5a4a3a2a3a3a3a3a101a2a4a4a4a4a4a4a5a5a4a5a3a4a4a4a3a3a4a4a3a3a3a301
..........0101a2a2a4a4a4a4a4a4a4a4a4a4a4a5a5a5a5a5a5a5a5a5a5a4a3a214151615a3a1a3a4a4a4a4a4a5a5a5a5a6a6a6a5a5a5a5a2a2a2a3a3a3a301
............0101a2a2a4a4a4a4a4a4a4a4a4a4a4a4a4a4a5a5a5a5a5a4a3a2a315161714a2a3a4a4a4a4a5a6a6a6a6a6a6a6a6a6a6a5a5a5a1a2a3a3a301
............01a1a0a1a2a3a3a4a4a4a4a4a4a4a4a4a4a4a4a4a4a4a4a3a3a2a316171514a3a5a5a6a5a5a6a6a6a6a6a6a6a6a6a6a6a6a5a6a3a2a2a301
............01a0a0a0a0a1a1a3a3a4a4a4a4a4a4a4a4a4a4a4a4a4a3a3a3a2a3a31414a3a4a5a6a5a6a6a6a6a6a6a6a6a6a6a6a6a6a7a5a5a5a2a201
..........01030350a2a1a001a0a1a2a3a3a4a4a4a3a3a3a3a2a2a3a3a3a3a3a2a3a3a3a3a4a6a5a6a6a7a6a6a6a6a6a6a6a7a6a7a7a7a5a5a5a401
............04020202a2a2a2a0a1a0a2a3a2a2a3a3a3a3a3a2a5a4a4a4a4a4a4a3a2a2a3a6a5a7a6a7a6a7a6a7a6a7a6a7a6a7a7a7a8a5a5a4a401
............0603020203a3a3a3a3a3a3a2a2a314a4a3a3a3a2a5a5a5a5a5a5a5a5a5a3a5a6a7a7a7a7a7a6a7a6a7a6a7a6a7a6a7a7a8a5a5a4a401
............0606050404040403a3a3a21414141414a4a3a3a2a6a5a5a5a5a5a5a5a5a4a5a7a7a7a7a7a7a7a6a7a6a7a6a7a6a7a7a7a8a5a5a4a401
............040706050505040404a4a21515151514a4a4a3a2a6a6a6a6a6a6a6a6a6a5a7a8a8a7a8a7a7a7a7a7a7a7a7a7a7a7a7a7a8a5a5a4a401
............030407060505050404a3a1141616161514a4a3a2a6a6a6a6a6a6a6a6a6a5a5a8a8a8a7a8a7a8a7a7a7a7a7a7a7a7a7a7a8a3a3a4a401
..............0404070706050302a2a2a21616161515a4a4a3a6a7a7a6a6a6a6a6a6a6a5a7a8a8a8a7a8a7a8a7a8a7a8a7a8a7a7a7a8a3a3a4a401
..............01030304040250a1a1a1a21516161615a4a4a3a5a7a7a7a6a6a6a6a6a6a5a5a7a8a8a8a8a8a7a8a7a8a7a8a7a8a7a8a7a3a3a3a401
................010101010101a0a0a0a0a31616161615a4a3a3a8a7a7a7a6a6a6a6a6a6a5a5a7a8a8a8a8a8a8a8a8a8a8a8a8a8a7a3a2a2a3a301
................a0a0a0a2a2a2a2a1a0a0a2161616161615a4a3a6a8a7a7a7a6a6a6a6a6a6a5a3a7a8a8a8a8a8a8a8a8a8a8a8a6a3a2a2a2a2a301
............0101a2a2a3a3a3a3a2a2a001a1161616161616a4a2a1a7a8a7a7a7a7a6a6a6a6a6a3a3a7a7a8a9a9a9a9a9a9a7a5a2a2a2a2a2a2a201
..........01a3a3a3a3a3a3a3a3a3a2a1a0a1a31616161614a2a2a0a4a7a8a7a7a7a7a6a6a6a6a4a2a3a4a5a5a5a5a5a5a5a4a2a2a2a2a2a1a101
......0101a6a3a3a3a3a3a3a3a3a3a4a3a0a2a215161614a2a2a2a1a3a5a6a8a8a7a7a7a7a6a5a4a2a0a3a4a4a4a4a4a4a4a4a3a2a2a2a001a0
....01a2a3a8a5a4a4a3a3a4a4a4a4a4a2a0a001a1a2a2a2a2a2a2a1a2a3a4a4a4a4a4a4a4a4a4a4a3a2a1a3a3a4a4a4a4a4a4a3a2a2a001a1
....01a2a4a7a6a5a5a4a4a4a3a2a2a2a1010101a0a2a2a2a2a2a2a1a1a2a3a4a4a4a4a4a4a4a4a4a3a4a3a2a2a3a3a3a3a3a3a2a10101
....01a3a4a5a6a5a3a2a2a2a2a2a1a0a0a001a00101a1a2a2a2a1a1a1a0a2a3a4a4a4a4a4a4a4a3a4a5a5a3a2a4a5a5a5a5a5a4a3a0
......01a0a1a1a1a1a1a1a1a1a1a1a0a0a001a0a0a0a1a1a1a0500102025001a3a4a4a4a4a3a3a4a5a5a5a6a3a4a4a5a5a5a5a5a3a0
......01a0a0a1a1a1a1a1a1a1a1a1a0a0a001a0a0a102020303030303030250a1a0a1a2a1a4a5a5a5a5a5a6a3a4a4a4a4a4a4a4a4a0
........01a0a1a1a1a1a1a1a1a1a1a0a0a001a0020303030303030304040202a101a0a001a2a4a5a5a5a6a5a3a2a4a4a4a4a4a4a4a0
........01a0a0a1a1a1a1a1a1a1a1a0a001a002030404040404040404050302a101a1a2a1a1a2a3a4a5a4a4a4a1a3a4a4a4a4a4a4a0
..........01a0a0a1a1a1a1a1a0a0a0a001a203040404040404040405050303a201a2a2a2a2a1a1a2a3a4a4a4a3a0a3a4a4a4a4a401
............01a0a1a1a1a0a0a0a0a001a103040404040404040405060403a3a1a1a3a4a4a3a2a2a1a2a3a3a3a3a2a0a3a4a4a4a301
............01a0a0a0a0a0a0a0a0a0a00304040505050505050506050303a3a1a3a5a5a4a3a3a3a2a2a1a3a3a2a2a101a3a3a3a201
..............01a0a0a0a0a0a0a001020404050505050505050605040303a1a2a4a6a5a4a3a3a3a2a2a0a0a2a2a2a201a0a2a2a101
................01010101010101010204040505050505050605030303a1a2a3a5a6a5a4a3a3a2a2a2a201a1a2a2a0a1a0a0a00101
..................010101010101010104040505050506060503030302a3a3a4a5a6a5a3a3a2a2a2a2a2a2a0a0a1a0a2a2a1a00101
............................01a1a1030404050506060403030302a3a4a4a5a6a6a3a3a3a2a2a2a2a2a2a2a001a1a2a3a3a3a001
............................01a2a20104040405040303a3a3a2a3a3a4a4a5a7a5a3a3a3a2a2a2a2a2a2a2a1a0a2a3a314a4a301
............................01a4a30201020202a2a2a2a2a2a3a4a4a4a4a5a8a5a3a3a3a2a2a2a2a2a2a1a1a2a314151514a4a0
............................01a5a7a3015001a1a1a1a1a2a3a3a4a4a4a5a5a8a5a3a3a3a2a2a2a2a2a2a1a1a21415151514a4a0
............................01a3a6a4a3a2a2a1a1a0a1a3a3a3a4a4a5a5a7a9a5a3a3a2a2a2a2a2a2a1a1a1a21615151414a4a0
............................0101a2a2a2a2a1a1a1a0a1a3a3a3a4a5a7a7a9a8a5a3a3a2a2a2a2a2a2a1a1a1a217151414a4a4a0
..............................0101a2a2a1a1a001a0a2a3a4a5a6a6a6a5a5a4a3a3a2a2a2a2a2a2a2a1a1a1a217151414a4a401
................................01010101010101a2a4a5a5a5a4a3a4a4a3a3a1a1a1a2a2a2a2a2a2a0a1a1a217141414a4a301
............................................01a2a3a2a2a2a2a3a3a3a3a3a0a0a1a1a2a2a2a2a0a0a1a1a218141414a4a1a1
............................................01a1a2a2a2a2a2a3a3a3a3a3a0a0a1a1a1a1a2a2a0a0a1a1a2171514a4a3a101
............................................01a1a2a2a2a2a2a3a3a3a3a3a0a0a1a1a1a1a1a2a0a0a1a1a2151614a4a301
............................................01a1a2a2a2a2a2a3a3a3a3a3a0a0a1a1a1a1a1a10101a1a1a2a31615a4a201
............................................01a1a2a2a2a2a2a3a3a3a3a3a0a0a1a1a1a1a1a101a0a0a1a2a215a6a401
..............................................01a1a2a2a2a2a3a3a3a3a3a0a0a1a1a1a1a1010101..a0a2a2a3a5a201
................................................01a1a2a2a2a3a3a3a3a3a0a0a1a1a1a10101....01a0a1a2a2a2a301
................................................01a1a2a2a2a3a3a3a3a3a0a0a1a1a101..........0101a2a2a201
..................................................0101a1a2a3a3a3a3a3a0a0a1a101..............0101a2a201
......................................................0101a2a3a3a3a301a00101..................010101
..........................................................0101a1a2a201a001
..............................................................a001a101a0
................................................................010101
..
..
..
..
..
..
..
..
"""

# R 167: the eye, lit (24 x 28).
EYE_167 = """
..
..
..
..
..
..
..
..
..
..
0708080b0104060606060503010203040203050403050505
0708080b0103051749797a7a191643030405060401030403
08080c0701a5797a7c7c7b7b7c7b7a481615060302020205
080b050215797b7c7c7c7b7d7f7e7c7b7a79480205060605
0c0502167a7c7e7d7e7d7d7f7f7f7d7b7b7b7a1504060606
0102447a7c7d7f7f7f7f7e7e7f7e7d7c7b7c7d1a16050606
02a5497b7c7f7f7f7f7f7f7d7d7e7f7c7b7c7e7d1aa40706
0145797c7d7e7f7f7f7f7f7f7f7f7f7d7b7c7f7c7a160806
0247797b7d7d7f7f7f7f7d7e7f7f7f7d7b7c7f7c7a170804
047878797b7d7e7c7d7e7d7c7d7e7e7b7c7f7f7d7b190a01
04787979797b7d7d7d7d7c7b7b7c7b7b7f7f7f7d7b180b02
0649797a7979797a7b7b7b7b7a7b7c7e7f7f7c7c7b170a03
0719797a7a7a7a7979797a7a7b7d7f7f7f7f7b7d7a170b02
090a49797a7a7a7a7b7b7c7d7f7f7f7f7d7b7c7b1aa70b01
060c0918797a7b7b7b7c7d7e7e7e7e7b7c7d7b1a180a0801
03070ba949797a7b7b7c7d7d7d7b7c7d7d7a17180c090701
0305080c0aa817797a7d7e7e7d7c7b7a1917070d0b070203
0203060a0a0906a616197a7a7a491616170a0c0905030103
"""

# R 205: the eye, lit (24 x 28).
EYE_205 = """
..
..
..
..
..
..
..
..
..
..
0708080b0104060606060503010203040203050403050505
0708080b0103054648787878474644a40405060401030403
08080c07014547777a7a79797a79784745a5060302020205
080b05024548797a7a7a797b7e7c7a79784746a305060605
0c050245487a7c7b7c7b7b7d7f7d7b797979784404060606
010244497a7b7d7f7f7f7c7c7d7c7b7a797a7b4915050606
02a547797a7d7e7f7f7f7d7b7b7c7d7a797a7c7b48a40706
0143777a7b7c7f7f7f7f7e7d7e7f7f7b797a7e7a79150806
027677797b7b7d7f7f7f7b7c7e7f7f7b797a7f7a79460804
04757677797b7c7a7b7c7b7a7b7c7c797a7e7f7b7a480a01
0475777777797b7b7b7b7a79797a79797d7f7f7b7b170b02
06477778777777787979797978797a7c7f7f7a7a7b160a03
074876787878787777777878797b7e7f7f7d797b79170b02
09a948777878787879797a7b7e7f7f7f7b797a7a48170b01
060ca84777787979797a7b7c7c7c7c797a7b7948170a0801
03070ba948777879797a7b7b7b797a7b7b7846a70c090701
0305080c0aa74677787b7c7c7b7a79784847a80d0b070203
0203060a0a0906a54548494948474615a60a0c0905030103
"""

# R 243: the eye, lit (24 x 28).
EYE_243 = """
..
..
..
..
..
..
..
..
..
..
0708080b0104060606060503010203040203050403050505
0708080b010305a575757675754543030405060401030403
08080c0701a57575787877777878757444a4060302020205
080b050244757778787877797c7a78767574450205060605
0c05024575787a797a79797b7d7b79777777754304060606
0102457678797b7d7e7e7a7a7b7a79787778794745a50606
02447578787b7c7f7f7f7b79797a7b7877787a7976a40706
01447578797a7d7f7f7f7c7b7c7e7d7977787c7878430806
0273757779797b7e7f7e797a7c7e7d7977787d7877450804
0473747577797a78797a7978797a7a77787c7d7978470a01
047475757577797979797877777877777b7e7d7979460b02
0646757675757576777777777677787a7e7f787879460a03
07a77576767676757575767677797c7f7f7b777977460b02
090a477576767676777778797c7d7e7e7977787875a60b01
060ca846757677777778797a7a7a7a7778797775460a0801
03070ba8477576777778797979777879797645a60c090701
0305080ca9a7457576797a7a797877764646070d0b070203
0203060a0a0906a54446477575744545a60a0c0905030103
"""

# R 281: the eye, lit (24 x 28).
EYE_281 = """
..
..
..
..
..
..
..
..
..
..
0708080b0104060606060503010203040203050403050505
0708080b010305a573737474744343030405060401030403
08080c0701a5737376767575767574721204060302020205
080b050243737576767675777a7876757373720205060605
0c05024474767877787777797b7977757575734304060606
010244757677797b7c7c7878797877767576777444050606
02a5737676797a7f7f7f7977777879767576787774a50706
0143737677787b7f7f7f7a797a7c7b7775767a7676450806
027273757777797c7d7c77787a7c7b7775767b7675450804
04727273757778767778777677787875767a7b7776450a01
04437373737577777777767575767575797c7b7777450b02
064573747373737475757575747576787c7e767677450a03
07084474747474737373747475777a7d7f79757775450b02
090a467374747474757576777a7b7c7c7775767674a60b01
060c09a573747575757677787878787576777574a60a0801
03070b09464574757576777777757677777444a60c090701
0305080c0aa7447374777878777675747445070d0b070203
0203060a0a0907a443737474737344a2a20a0c0905030103
"""

# R 169: the lamps, lit (24 x 28).
LAMPS_169 = """
050606050405090a0a090604040404040403030404040302
05060605050a0c0874757474747474740505040504050502
05060605080c0a74787b7875757575747406070504040604
04050504080a74787f7f7f7a787876757674070701040504
04040402050775787e7f7d79787674767874090701010304
030303020404747577777674737374787874090701010203
030303020204047474747271727377797408090501010203
030303020101020372727272737373720608070101010103
060606010201010302060303030303030404010101010203
..
..
010101010303020509070706060604030101010101020303
020202020303050b087a7c7b797a49050402010101030301
060606020303070a1b7d7f7f7d7b7a4906040101010301a4
0202020203030506797c7f7f7d797b7a06040101010201a4
030303030303040549797b7b797b7d1a06040101010101a5
050606010303030415484949797a1a1806040101a4a4a5a5
0202020203030303040403030304050605010101a4a4a5a6
..
..
0303030303030304060905040404040401010101a4a4a5a6
0203030303030304090576767474050402010101a3a4a5a6
0106020704040404057477787574740603010201a3a4a5a6
0105010602030303040375757474040501010201a3a4a5a6
0104010502030303030303030303020101010201a3a4a5a6
0104010402030303020101010101010101010201a3a4a5a6
0104010402030303030201010101010101020301a1a4a5a6
010301040203030303030101030102020203030101a3a5a6
"""

# R 207: the lamps, lit (24 x 28).
LAMPS_207 = """
050606050405090a0a090604040404040403030404040302
05060605050a0c0876777676767676760505040504050502
05060605080c0a767a7d7a77777777767606070504040604
04050504080a767a7f7f7f7c7a7a78777876070701040504
040404020507777a7f7f7f7b7a7876787a76090701010304
0303030204047677797978767575767a7a76090701010203
0303030202040476767674737475797b7608090501010203
030303020101020376767676777777760608070101010103
060606010201010302060303030303030404010101010203
..
..
010101010303020509070706060604030101010101020303
020202020303050b08797b7a787978050402010101030301
060606020303070a797c7f7f7c7a787806040101010301a4
0202020203030506787b7f7f7c787a7906040101010201a4
030303030303040578787a7a787a7c7906040101010101a5
050606010303030403787777797b780606040101a4a4a5a5
0202020203030303040403030304050605010101a4a4a5a6
..
..
0303030303030304060905040404040401010101a4a4a5a6
0203030303030304090578787676050402010101a3a4a5a6
01060207040404040576797a7776760603010201a3a4a5a6
0105010602030303040377777676040501010201a3a4a5a6
0104010502030303030303030303020101010201a3a4a5a6
0104010402030303020101010101010101010201a3a4a5a6
0104010402030303030201010101010101020301a1a4a5a6
010301040203030303030101030102020203030101a3a5a6
"""

# R 245: the lamps, lit (24 x 28).
LAMPS_245 = """
050606050405090a0a090604040404040403030404040302
05060605050a0c08797a7979797979790505040504050502
05060605080c0a797d7f7d7a7a7a7a797906070504040604
04050504080a797d7f7f7f7f7d7d7b7a7b79070701040504
0404040205077a7d7f7f7f7e7d7b797b7d79090701010304
030303020404797a7c7c7b797878797d7d79090701010203
03030302020404797979774777787c7e7908090501010203
0303030201010203797979797a7a7a790608070101010103
060606010201010302060303030303030404010101010203
..
..
010101010303020509070706060604030101010101020303
020202020303050b08777978767776050402010101030301
060606020303070a777a7f7d7a78767606040101010301a4
020202020303050676797d7d7a76787706040101010201a4
03030303030304057676787876787a7706040101010101a5
0506060103030304037675757779760606040101a4a4a5a5
0202020203030303040403030304050605010101a4a4a5a6
..
..
0303030303030304060905040404040401010101a4a4a5a6
0203030303030304090579797777050402010101a3a4a5a6
010602070404040405777a7b7877770603010201a3a4a5a6
0105010602030303040378787777040501010201a3a4a5a6
0104010502030303030303030303020101010201a3a4a5a6
0104010402030303020101010101010101010201a3a4a5a6
0104010402030303030201010101010101020301a1a4a5a6
010301040203030303030101030102020203030101a3a5a6
"""

# R 283: the lamps, lit (24 x 28).
LAMPS_283 = """
050606050405090a0a090604040404040403030404040302
05060605050a0c087b7c7b7b7b7b7b7b0505040504050502
05060605080c0a7b7f7f7f7c7c7c7c7b7b06070504040604
04050504080a7b7f7f7f7f7f7f7f7d7c7d7b070701040504
0404040205077c7f7f7f7f7f7f7d7b7d7f7b090701010304
0303030204047b7c7e7e7d7b7a7a7b7f7f7b090701010203
030303020204047b7b7b797a797a7e7f7b08090501010203
03030302010102037a7a7a7a7b7b7b7a0608070101010103
060606010201010302060303030303030404010101010203
..
..
010101010303020509070706060604030101010101020303
020202020303050b08757776747574050402010101030301
060606020303070a75787e7b7876747406040101010301a4
020202020303050674777b7b7874767506040101010201a4
0303030303030405747476767476787506040101010101a5
0506060103030304037473737577740606040101a4a4a5a5
0202020203030303040403030304050605010101a4a4a5a6
..
..
0303030303030304060905040404040401010101a4a4a5a6
020303030303030409057c7c7a7a050402010101a3a4a5a6
0106020704040404057a7d7e7b7a7a0603010201a3a4a5a6
010501060203030304037b7b7a7a040501010201a3a4a5a6
0104010502030303030303030303020101010201a3a4a5a6
0104010402030303020101010101010101010201a3a4a5a6
0104010402030303030201010101010101020301a1a4a5a6
010301040203030303030101030102020203030101a3a5a6
"""


# --- Pictures -----------------------------------------------------------------------------------------------------

def picture(text, width, left, top):
    rows = parse(text)
    return Pic([row + [None] * (width - len(row)) for row in rows], left, top)


BOSS_W, BOSS_H = 96, 112
COVER_W, COVER_H = 72, 112
# The machine heap's whole has its origin at its picture's middle (48, 56), the cover's at its own (36, 56).
BOSS_LEFT, BOSS_TOP = -48.0, 56.0
COVER_LEFT, COVER_TOP = -36.0, 56.0
# The pieces: their sprites row by row (columns 0, 24, 48 (, 72); rows 0, 28, 56, 84 of the pictures).
BOSS_SPRITES = [[159, 161, 163, 165], [197, 199, 201, 203], [235, 237, 239, 241], [273, 275, 277, 279]]
COVER_SPRITES = [[153, 155, 157], [191, 193, 195], [229, 231, 233], [267, 269, 271]]
# The eye's and the lamps' sprites: their top left pixels in the machine heap's picture (the events' offsets).
EYE_AT, LAMPS_AT = (10, 31), (10, 59)
EYE_FRAMES = (167, 205, 243, 281)
LAMP_FRAMES = (169, 207, 245, 283)
EYE_SHIFT = 3                     # the eye's sprite draws the orb 3 rows lower than the machine's eye


def piece_boxes(sprites, left, top):
    """(sprite, box (x0, x1, y0, y1), centre) of each piece."""
    out = []
    for j, row in enumerate(sprites):
        for i, sprite in enumerate(row):
            x0, y1 = left + 24 * i, top - 28 * j
            out.append((sprite, (x0, x0 + 24.0, y1 - 28.0, y1), (x0 + 12.0, y1 - 14.0)))
    return out


def inside_poly(poly, X, Y):
    """Even-odd inside test of points against a polygon."""
    res = np.zeros(np.shape(X), bool)
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        cond = (y0 > Y) != (y1 > Y)
        with np.errstate(divide="ignore", invalid="ignore"):
            xc = x0 + (Y - y0) * (x1 - x0) / np.where(y1 - y0 == 0, 1e-12, y1 - y0)
        res ^= cond & (X < xc)
    return res


def chamfer(mask, step):
    """For each cell of a mask, its distance (in pixels, cells step apart) to the nearest cell outside it (two-pass
    3-4 chamfer, deterministic); 0 outside."""
    h, w = mask.shape
    big = 1e6
    d = np.where(mask, big, 0.0)
    a, b = step, step * math.sqrt(2)
    for r in range(h):
        row = d[r]
        prev = d[r - 1] if r > 0 else None
        for c in range(w):
            if row[c] == 0:
                continue
            best = row[c]
            if c > 0:
                best = min(best, row[c - 1] + a)
            else:
                best = min(best, a)
            if prev is not None:
                best = min(best, prev[c] + a)
                best = min(best, (prev[c - 1] if c > 0 else 0.0) + b)
                best = min(best, (prev[c + 1] if c < w - 1 else 0.0) + b)
            else:
                best = min(best, a)
            row[c] = best
    for r in range(h - 1, -1, -1):
        row = d[r]
        nxt = d[r + 1] if r < h - 1 else None
        for c in range(w - 1, -1, -1):
            if row[c] == 0:
                continue
            best = row[c]
            best = min(best, (row[c + 1] if c < w - 1 else 0.0) + a)
            if nxt is not None:
                best = min(best, nxt[c] + a)
                best = min(best, (nxt[c + 1] if c < w - 1 else 0.0) + b)
                best = min(best, (nxt[c - 1] if c > 0 else 0.0) + b)
            else:
                best = min(best, a)
            row[c] = best
    return d


# --- The boulders: a solid each, laid out by hand over the sprites' ---------------------------------------------------
# (outline: (column, row) pixel edges round the boulder as the sprite draws it; tops: (column, row, height over its
# girdle) the points its faces meet at: its crest's ends, its apex, its flat top's corners; the height of its girdle,
# where it is widest, over the ground).

BOSS_STONES = [
    # the row over the machine's top
    ([(1.2, 9.4), (6.0, 8.4), (9.4, 10.2), (8.6, 13.6), (4.0, 13.8), (1.0, 12.4)], [(3.6, 11.0, 2.6), (6.8, 11.2, 2.4)], 2.0),
    ([(5.2, 13.0), (9.0, 12.2), (10.2, 15.0), (9.4, 19.2), (6.0, 19.6), (4.8, 16.0)], [(7.0, 14.2, 2.6), (7.6, 17.6, 2.2)],
     2.2),
    ([(10.2, 8.2), (13.2, 6.8), (17.0, 7.0), (19.6, 9.2), (20.4, 12.4), (19.6, 17.2), (17.0, 19.8), (12.6, 19.4),
      (10.2, 16.2), (9.8, 12.0)], [(11.6, 10.6, 3.8), (17.0, 13.4, 4.8), (17.6, 9.6, 4.0), (13.0, 8.6, 3.4)], 2.2),
    ([(21.0, 12.2), (25.0, 10.4), (28.6, 8.0), (32.2, 7.8), (32.6, 10.6), (30.0, 13.2), (26.0, 15.0), (22.0, 15.0)],
     [(23.4, 12.8, 3.2), (31.0, 10.4, 3.8), (29.4, 9.2, 3.0)], 2.4),
    ([(20.8, 15.6), (25.0, 14.8), (27.2, 17.6), (25.6, 20.6), (22.0, 20.8), (20.6, 18.0)], [(23.8, 17.2, 2.8)], 2.2),
    ([(33.0, 7.0), (38.0, 5.4), (44.0, 5.6), (45.2, 8.6), (42.0, 12.2), (41.0, 15.0), (37.6, 15.0), (34.0, 12.8),
      (32.4, 10.0)], [(35.8, 8.6, 4.0), (40.0, 13.4, 4.8), (43.0, 7.2, 4.0)], 3.0),
    ([(44.6, 6.2), (48.0, 4.6), (52.0, 5.0), (53.4, 9.0), (50.4, 10.6), (45.2, 9.2)], [(47.6, 7.0, 3.2), (50.8, 7.2, 2.8)],
     2.0),
    ([(42.6, 12.8), (46.0, 9.8), (50.2, 9.8), (53.0, 12.8), (54.6, 17.0), (51.4, 20.4), (46.4, 20.6), (42.8, 17.4)],
     [(46.6, 13.0, 5.4), (50.0, 13.4, 5.6), (50.4, 17.2, 4.4), (46.4, 17.2, 4.6)], 2.6),
    ([(53.6, 12.4), (56.4, 14.0), (59.2, 16.8), (58.6, 19.0), (55.0, 18.6), (53.0, 15.6)], [(56.8, 16.8, 2.8)], 1.6),
    # the machine's right shoulder
    ([(28.4, 15.4), (31.2, 12.8), (35.0, 13.6), (37.2, 17.0), (36.2, 21.0), (33.0, 25.2), (30.2, 29.6), (28.0, 27.6),
      (27.6, 19.0)], [(31.4, 17.0, 4.2), (33.6, 19.6, 4.0), (30.0, 25.6, 3.2)], 2.6),
    ([(38.8, 17.8), (43.0, 17.4), (45.2, 21.0), (45.2, 27.2), (41.6, 30.2), (36.0, 33.8), (31.2, 34.4), (29.8, 31.2),
      (34.0, 25.0)], [(41.6, 20.4, 5.2), (41.8, 27.6, 5.6), (33.0, 31.0, 3.6), (37.0, 24.8, 4.6)], 3.2),
    ([(45.0, 21.0), (49.0, 19.2), (55.0, 19.6), (57.4, 21.6), (55.0, 25.2), (49.0, 25.4), (45.2, 24.4)],
     [(48.6, 21.4, 3.2), (54.4, 21.4, 3.4)], 3.2),
    ([(33.4, 36.4), (38.0, 32.2), (43.0, 30.6), (45.8, 33.0), (46.2, 37.2), (44.2, 39.8), (38.0, 39.8), (34.6, 38.4)],
     [(37.4, 35.6, 3.6), (44.0, 35.2, 4.4), (42.4, 32.6, 3.6)], 3.0),
    ([(39.0, 40.8), (46.0, 39.8), (47.8, 42.2), (45.2, 45.4), (41.6, 48.0), (38.8, 48.2), (36.8, 43.2)],
     [(40.0, 45.4, 3.6), (45.0, 42.4, 3.8), (40.6, 42.4, 3.0)], 2.8),
    # the big ones
    ([(46.0, 26.0), (50.0, 23.8), (55.2, 23.8), (58.4, 27.8), (61.4, 32.0), (65.2, 38.0), (65.0, 40.4), (48.0, 41.0),
      (45.6, 34.0)], [(49.6, 27.4, 7.0), (59.6, 36.2, 7.8), (50.8, 38.2, 5.4), (60.8, 38.8, 5.6), (54.4, 26.0, 5.6)], 4.6),
    ([(54.8, 24.2), (58.0, 20.4), (62.8, 17.6), (69.4, 17.2), (73.2, 20.8), (74.2, 25.0), (72.6, 29.2), (68.0, 30.8),
      (62.4, 31.2), (58.6, 28.2)], [(62.6, 20.6, 6.4), (62.0, 28.6, 7.4), (69.6, 21.4, 4.8), (70.0, 26.8, 4.6)], 3.4),
    ([(63.6, 31.4), (69.2, 30.8), (71.0, 33.4), (69.4, 36.6), (65.4, 37.0), (63.0, 34.4)], [(66.6, 33.4, 3.0)], 3.2),
    ([(74.2, 26.0), (76.2, 23.6), (80.2, 23.8), (82.8, 28.0), (82.4, 33.2), (79.4, 36.4), (74.0, 37.2), (70.8, 35.0),
      (72.8, 30.8)], [(78.4, 26.0, 4.8), (78.4, 31.4, 5.8), (74.0, 34.2, 4.0)], 2.2),
    ([(66.6, 41.2), (71.8, 39.6), (78.0, 36.4), (83.2, 40.2), (86.4, 45.0), (88.4, 49.0), (85.2, 51.6), (75.2, 51.8),
      (70.0, 55.0), (65.2, 54.4), (64.8, 49.6), (66.2, 46.0)],
     [(68.2, 43.8, 5.6), (74.4, 48.8, 7.8), (77.6, 41.2, 7.0), (83.0, 46.8, 4.6)], 2.6),
    ([(75.8, 54.0), (79.0, 51.8), (82.2, 52.8), (83.8, 56.2), (82.2, 59.8), (78.0, 60.2), (75.8, 58.0)],
     [(78.6, 54.8, 3.4), (80.4, 56.6, 3.4)], 2.0),
    ([(83.8, 53.0), (88.2, 52.4), (89.2, 55.2), (86.2, 57.0), (83.8, 56.2)], [(86.0, 54.2, 2.4)], 1.4),
    ([(46.8, 41.4), (56.0, 40.8), (66.2, 40.8), (66.2, 46.2), (58.0, 47.2), (47.0, 46.4)],
     [(50.0, 43.4, 2.6), (62.0, 43.2, 2.8)], 3.2),
    ([(45.0, 47.4), (50.0, 44.6), (57.0, 44.8), (63.2, 48.0), (65.4, 52.0), (64.8, 57.0), (62.2, 63.4), (58.0, 68.6),
      (53.0, 71.4), (47.0, 69.4), (42.2, 63.6), (41.0, 57.0), (42.4, 52.0)],
     [(52.6, 60.0, 10.6), (46.8, 49.8, 6.4), (62.4, 54.4, 6.2), (52.6, 69.0, 5.0), (43.4, 58.6, 4.4)], 3.8),
    ([(39.8, 52.2), (43.8, 48.8), (46.2, 51.4), (43.4, 56.0), (42.0, 60.4), (38.0, 60.4), (36.8, 55.4)],
     [(42.4, 52.6, 3.8), (40.4, 57.4, 3.6)], 2.4),
    ([(36.4, 61.6), (40.0, 60.8), (43.2, 66.0), (42.2, 70.2), (36.6, 70.0), (35.4, 66.0)], [(38.4, 63.0, 3.2),
                                                                                         (39.4, 67.4, 3.6)], 2.4),
    ([(44.8, 69.0), (48.2, 70.0), (50.4, 74.0), (45.0, 75.2), (41.0, 72.4), (41.0, 70.0)], [(45.4, 71.8, 3.4)], 2.2),
    ([(30.8, 74.4), (34.0, 71.2), (42.0, 72.6), (48.0, 74.8), (50.4, 78.0), (52.6, 81.0), (51.2, 84.4), (46.0, 87.0),
      (36.0, 86.4), (30.8, 85.4), (29.6, 79.0)],
     [(33.6, 75.0, 5.2), (43.4, 75.4, 5.4), (49.2, 79.6, 5.6), (46.4, 82.0, 5.8), (33.8, 83.4, 5.2)], 2.8),
    ([(50.6, 74.2), (54.0, 71.8), (59.4, 71.8), (60.6, 76.0), (58.4, 80.2), (54.0, 81.4), (50.6, 79.2)],
     [(55.4, 74.6, 4.4), (55.0, 79.4, 4.4)], 2.4),
    ([(57.8, 67.0), (60.2, 65.6), (63.0, 67.0), (63.4, 70.2), (60.2, 71.4)], [(60.6, 68.0, 3.2)], 2.8),
    # the right side and the lower end
    ([(63.8, 61.0), (70.0, 59.8), (75.4, 61.2), (79.4, 64.0), (82.0, 67.0), (82.4, 72.4), (80.2, 76.0), (74.0, 76.0),
      (69.0, 73.4), (64.8, 68.2)],
     [(66.8, 63.0, 5.4), (77.2, 64.8, 5.8), (77.4, 69.2, 6.0), (70.4, 70.4, 5.8), (72.0, 61.6, 4.8)], 2.6),
    ([(64.4, 57.4), (70.0, 56.4), (74.4, 57.4), (75.4, 60.2), (70.0, 60.6), (65.0, 60.4)], [(69.2, 58.4, 2.8)], 2.6),
    ([(78.8, 60.8), (82.2, 60.8), (82.4, 66.0), (80.2, 66.4)], [(80.6, 63.2, 2.8)], 1.8),
    ([(62.8, 75.0), (67.0, 73.2), (72.2, 75.8), (78.2, 77.6), (79.0, 84.2), (75.2, 88.0), (70.0, 87.4), (65.6, 83.2),
      (63.0, 79.2)], [(65.0, 77.0, 5.0), (69.8, 84.2, 6.2), (73.0, 79.0, 4.8), (76.4, 83.6, 4.4)], 2.0),
    ([(58.8, 84.0), (63.0, 82.0), (65.8, 84.8), (65.2, 88.8), (61.0, 90.0), (58.6, 87.6)], [(61.6, 87.0, 3.2),
                                                                                         (63.6, 84.6, 3.0)], 2.0),
    ([(65.8, 87.8), (69.2, 86.6), (70.0, 90.2), (66.0, 91.0)], [(68.0, 88.6, 2.4)], 1.4),
    ([(33.6, 93.0), (35.8, 88.0), (39.0, 86.2), (42.2, 90.0), (44.4, 94.2), (43.4, 99.4), (39.2, 103.4), (34.0, 103.8)],
     [(37.6, 89.0, 5.0), (37.0, 100.8, 5.2), (40.4, 94.6, 4.2)], 1.6),
    ([(45.8, 96.2), (47.8, 91.0), (52.0, 88.2), (55.4, 91.8), (58.2, 95.0), (61.4, 98.0), (61.6, 102.4), (58.2, 105.0),
      (51.0, 105.8), (46.8, 101.2)], [(55.4, 94.0, 5.4), (59.4, 98.8, 5.4), (50.4, 100.2, 5.0), (50.4, 92.6, 3.6)], 1.6),
    ([(29.4, 87.2), (33.0, 86.6), (34.6, 90.0), (33.4, 94.0), (29.6, 92.6)], [(31.6, 88.6, 2.8), (32.0, 91.6, 2.6)], 1.6),
    ([(30.2, 94.0), (33.2, 93.8), (33.4, 98.4), (31.0, 98.0)], [(31.8, 95.4, 2.0)], 1.2),
    ([(41.6, 87.0), (50.4, 86.2), (52.4, 88.0), (47.0, 91.0), (42.0, 90.2)], [(46.4, 88.4, 2.8)], 2.0),
    ([(58.6, 90.4), (64.0, 90.4), (69.0, 91.4), (66.0, 94.4), (61.8, 97.2), (57.8, 93.4)], [(62.6, 92.6, 2.4)], 1.4),
    # small ones at the feet of the boulders the sprites' boxes cut (R 165's right side, R 279's)
    ([(80.0, 24.8), (81.9, 25.0), (83.3, 27.2), (82.5, 29.4), (80.6, 28.8)], [(81.3, 26.6, 1.7), (81.9, 27.4, 1.4)], 1.3),
    ([(73.0, 21.6), (75.0, 22.2), (75.8, 24.4), (74.0, 25.4), (72.6, 24.0)], [(74.2, 23.4, 2.0)], 1.5),
    ([(76.6, 84.8), (78.6, 84.4), (79.5, 86.2), (78.0, 88.2), (76.4, 87.4)], [(77.6, 86.0, 1.9), (78.2, 86.8, 1.5)], 1.2),
]
COVER_STONES = [
    # the top
    ([(40.8, 1.2), (45.0, 0.0), (50.0, 0.0), (53.4, 2.6), (54.0, 9.0), (52.8, 14.6), (50.6, 17.4), (43.0, 17.6),
      (40.4, 10.0)], [(42.0, 6.0, 8.0), (46.6, 2.6, 7.6), (52.0, 6.0, 8.6), (51.4, 13.4, 8.8), (43.6, 15.4, 7.8)], 4.6),
    ([(53.8, 3.6), (57.0, 5.0), (57.4, 11.2), (54.0, 14.0), (52.8, 10.0)], [(55.4, 6.0, 3.6), (54.9, 10.6, 3.8)], 2.4),
    ([(42.4, 17.8), (51.0, 17.4), (51.8, 24.0), (50.4, 31.0), (46.6, 31.0), (44.2, 24.0)],
     [(44.8, 19.6, 6.6), (49.6, 19.4, 6.8), (49.0, 28.8, 6.0), (47.0, 28.4, 5.8)], 4.8),
    ([(46.0, 31.2), (52.0, 30.8), (52.4, 36.2), (49.6, 37.0), (47.2, 33.6)], [(49.8, 32.8, 3.6), (50.4, 34.8, 3.4)], 4.0),
    ([(24.0, 8.4), (28.0, 6.0), (37.0, 5.8), (35.2, 9.0), (30.0, 12.6), (26.8, 15.6), (22.4, 15.4)],
     [(27.6, 8.8, 4.6), (26.6, 13.4, 4.4), (33.6, 7.8, 4.0)], 2.6),
    ([(37.0, 7.0), (40.4, 4.8), (41.0, 10.0), (37.6, 10.6)], [(39.2, 7.6, 3.0)], 2.6),
    ([(28.0, 15.0), (31.0, 11.4), (36.0, 8.8), (39.8, 10.0), (41.8, 16.0), (42.4, 23.0), (38.0, 25.6), (34.4, 23.8),
      (30.0, 19.2)], [(35.4, 14.4, 6.4), (39.4, 19.4, 6.8), (38.0, 23.0, 5.4), (31.8, 16.6, 4.8), (33.0, 12.8, 4.8)], 4.2),
    # the big ones at the left
    ([(8.6, 20.2), (13.4, 18.0), (18.0, 16.0), (26.0, 16.6), (31.0, 20.8), (34.8, 25.0), (33.8, 32.0), (32.2, 37.6),
      (28.0, 38.6), (21.0, 36.6), (14.6, 31.2), (11.0, 28.2), (8.4, 25.4)],
     [(14.6, 24.8, 7.0), (22.6, 29.2, 9.0), (31.2, 34.6, 8.4), (32.6, 25.4, 7.8), (28.0, 20.2, 7.0), (19.4, 20.0, 6.4)],
     4.2),
    ([(17.0, 32.4), (21.6, 36.4), (28.0, 38.6), (28.6, 41.4), (24.0, 42.0), (18.8, 40.0)], [(21.4, 37.6, 3.8),
                                                                                         (26.0, 40.0, 3.4)], 3.4),
    ([(0.6, 38.0), (6.0, 32.6), (10.0, 30.2), (14.2, 31.8), (16.4, 36.0), (17.0, 39.2), (10.0, 41.0), (9.0, 43.4),
      (5.0, 43.4), (2.2, 41.2)], [(5.0, 35.4, 4.6), (12.0, 33.8, 4.8), (11.6, 38.4, 4.8), (4.0, 38.8, 4.0)], 2.0),
    ([(4.8, 47.0), (8.0, 43.6), (13.0, 40.8), (20.0, 40.4), (27.0, 43.8), (31.2, 47.0), (33.4, 51.0), (31.2, 55.4),
      (26.0, 58.4), (17.0, 58.8), (9.0, 56.0), (5.0, 52.2)],
     [(8.0, 47.6, 6.2), (20.0, 51.6, 9.0), (28.0, 47.6, 7.8), (20.4, 43.0, 6.6), (13.0, 43.6, 6.0)], 3.8),
    ([(6.0, 56.8), (10.0, 57.8), (15.2, 60.2), (15.8, 63.6), (12.0, 66.0), (7.8, 65.2), (5.6, 62.0)],
     [(7.4, 59.6, 3.8), (10.4, 63.6, 4.2), (13.8, 62.0, 3.8)], 2.0),
    ([(2.0, 71.0), (5.8, 67.4), (11.0, 65.6), (16.4, 66.8), (17.4, 72.0), (16.8, 79.2), (12.0, 82.6), (7.0, 81.0),
      (3.6, 76.2)], [(5.6, 69.8, 5.6), (8.0, 72.4, 6.4), (15.4, 71.8, 6.4), (11.0, 67.8, 5.0)], 2.0),
    # the middle
    ([(28.8, 38.4), (34.0, 37.8), (41.8, 38.4), (41.4, 43.0), (39.6, 48.0), (37.0, 51.8), (33.8, 51.2), (29.6, 46.0)],
     [(31.0, 40.4, 6.6), (35.0, 47.6, 8.0), (40.0, 41.0, 6.8)], 4.6),
    ([(33.8, 27.0), (39.0, 25.8), (41.4, 29.0), (40.4, 34.0), (40.6, 37.4), (33.0, 37.8), (33.2, 31.0)],
     [(36.6, 28.8, 4.4), (37.2, 34.6, 4.0)], 4.6),
    ([(40.0, 26.6), (45.0, 26.6), (48.2, 31.0), (50.4, 36.0), (47.8, 40.0), (41.0, 38.8), (39.0, 33.0)],
     [(41.6, 29.2, 5.8), (48.0, 34.0, 6.4), (47.0, 38.0, 5.2), (41.4, 36.0, 4.6)], 5.0),
    ([(44.8, 41.0), (49.0, 41.2), (50.8, 45.0), (49.8, 49.6), (46.0, 50.4), (44.2, 46.0)], [(47.0, 43.6, 3.8),
                                                                                         (48.0, 46.6, 4.2)], 4.6),
    ([(40.4, 39.8), (44.6, 40.2), (44.8, 46.0), (43.0, 50.2), (39.8, 50.4)], [(42.4, 43.0, 3.6), (42.0, 47.0, 3.2)], 4.4),
    ([(49.8, 37.0), (56.0, 35.6), (60.2, 37.8), (63.4, 42.0), (64.8, 47.2), (60.0, 51.6), (55.0, 52.4), (52.0, 47.2),
      (49.8, 42.0)], [(52.0, 39.0, 6.4), (56.2, 50.0, 7.4), (63.2, 47.4, 5.8), (58.4, 39.4, 6.0)], 3.8),
    ([(57.8, 51.4), (64.8, 47.8), (65.0, 52.0), (61.2, 56.6), (57.4, 55.4)], [(61.8, 51.8, 3.8), (59.8, 54.0, 3.4)], 2.2),
    ([(37.4, 57.4), (41.6, 53.0), (49.0, 50.8), (55.0, 52.8), (59.0, 56.8), (60.4, 62.0), (58.2, 68.0), (51.0, 71.4),
      (43.0, 71.2), (39.2, 67.0), (36.2, 62.0)],
     [(39.8, 60.4, 7.8), (46.0, 54.6, 8.0), (54.2, 56.4, 8.4), (54.8, 64.4, 9.6), (50.0, 67.4, 9.0), (43.0, 66.6, 8.8)],
     5.2),
    ([(32.8, 52.2), (36.8, 52.2), (37.8, 55.6), (35.0, 58.0), (32.2, 56.2)], [(35.0, 54.4, 3.8)], 4.6),
    ([(37.8, 51.8), (42.0, 49.8), (46.0, 51.2), (41.2, 54.0), (38.4, 56.6)], [(41.0, 52.0, 3.2)], 4.8),
    ([(25.8, 57.8), (33.0, 57.6), (38.2, 60.0), (40.4, 66.0), (41.6, 70.4), (39.0, 74.6), (31.0, 74.4), (27.2, 68.0),
      (25.6, 63.0)], [(28.2, 59.8, 6.4), (28.4, 65.0, 7.0), (32.6, 69.8, 7.6), (38.8, 68.6, 7.4), (36.0, 60.6, 6.6)], 4.4),
    ([(16.0, 60.2), (21.0, 59.2), (24.8, 62.0), (25.8, 68.0), (23.0, 71.0), (19.2, 69.4), (16.8, 63.0)],
     [(19.2, 62.2, 5.0), (21.2, 69.0, 5.4), (24.0, 67.0, 4.8)], 3.2),
    ([(20.0, 70.6), (27.0, 71.0), (30.6, 73.2), (22.0, 74.0), (18.6, 73.0)], [(25.0, 72.0, 2.6)], 3.4),
    # the lower end
    ([(16.6, 82.0), (18.8, 77.0), (22.8, 73.8), (30.0, 73.2), (33.0, 77.0), (31.4, 82.0), (25.0, 86.0), (18.8, 86.6)],
     [(19.8, 83.4, 5.2), (24.8, 82.0, 6.4), (30.6, 76.4, 6.0), (23.0, 75.6, 5.2)], 2.6),
    ([(14.6, 84.4), (17.0, 83.4), (20.0, 86.6), (22.4, 90.4), (17.0, 91.0), (14.6, 88.2)], [(16.6, 86.4, 3.2),
                                                                                         (19.0, 88.6, 2.8)], 1.6),
    ([(23.0, 91.0), (24.6, 87.2), (28.0, 84.0), (33.0, 79.4), (36.0, 77.4), (41.0, 79.4), (44.2, 84.0), (45.4, 90.0),
      (43.0, 95.2), (38.0, 100.4), (34.0, 104.4), (29.0, 101.2), (23.4, 97.0)],
     [(33.4, 88.4, 10.4), (35.4, 79.8, 6.6), (25.6, 90.6, 5.8), (34.6, 101.0, 4.6), (42.8, 89.6, 4.8)], 2.4),
    ([(37.4, 76.0), (41.0, 71.6), (44.2, 71.2), (45.4, 75.0), (45.8, 80.0), (42.0, 80.0), (37.8, 77.6)],
     [(42.6, 73.8, 4.6), (43.4, 78.0, 4.2), (40.0, 76.0, 3.8)], 4.2),
    ([(45.4, 71.6), (54.0, 71.6), (54.2, 80.4), (49.0, 80.8), (45.8, 76.0)], [(47.6, 73.2, 5.4), (52.4, 73.6, 5.4),
                                                                          (51.4, 78.6, 5.0)], 4.0),
    ([(43.6, 80.2), (48.0, 80.8), (50.2, 82.8), (46.4, 86.0), (43.8, 83.4)], [(46.6, 82.6, 3.4), (47.8, 83.0, 3.0)], 4.4),
    ([(46.2, 87.0), (50.0, 82.8), (53.8, 83.6), (54.0, 92.2), (51.4, 98.4), (49.0, 101.0), (45.6, 97.2)],
     [(48.0, 87.6, 5.0), (49.0, 96.4, 4.8), (51.6, 85.4, 4.6)], 1.8),
]

# Clefts laid by hand in a boulder (its place in the list): a line over the picture, how deep, half its width, how much
# lower the side to its right is (walking along it).
BOSS_CLEFTS = {}
COVER_CLEFTS = {
    7: [([(13.0, 17.4), (18.6, 22.4), (25.5, 28.4)], 2.0, 0.85, 1.0), ([(18.0, 21.8), (13.4, 25.0), (11.6, 30.5)], 1.9, 0.8, 1.3)],
    32: [([(44.6, 94.6), (49.6, 93.0), (55.0, 90.2)], 2.0, 0.85, 1.7)],
}


def simplify(poly, count):
    """Visvalingam: the polygon's vertices removed, the one spanning the smallest triangle first, down to count."""
    pts = list(poly)

    def area(i):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        return abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
    while len(pts) > count:
        i = min(range(len(pts)), key=lambda j: (area(j), j))
        pts.pop(i)
    return pts


GIRDLE = (0.86, 0.5, 0.55)        # a boulder's foot is this share of its outline; its girdle's points up and down; the
#                                   outline this much wider than drawn (the chips take as much away)
SHOULDER = (0.84, 0.05, 0.66, 0.1)  # the points between its girdle and its top: how far out (a share, and at random),
#                                   how high (a share of the nearest top point, and at random)
FLAT = 4.0                        # faces within this many degrees are one
CHIP = (0.7, 1.9)                 # its edges are broken off, chip by chip, this wide (pixels, by its size)
CHIP_LONG = 3.6                   # a chip to each this many pixels of an edge
FACET = (7.0, (7.0, 17.0), (0.35, 0.95))  # a face larger than this many square pixels is broken into planes this many
#                                   degrees apart, the cuts this deep at its rim
BIG = 55.0                        # a boulder from this many square pixels on has ledges and cracks
LEDGE = (0.6, 1.2)                # how deep a ledge is broken off (it rises again to the face over LEDGE_RUN pixels)
LEDGE_RUN = (4.0, 7.5)
CRACKED = 0.45                    # this share of the big ones has a crack
CRACK = (0.7, 1.15, 0.45)         # how deep a crack is, half its width
MOUND_SPACING, MOUND_ROUGH = 3.0, 0.9   # the rubble under the boulders: its points apart, up and down at random
MOUND_BLUR = 0.9                  # its colour: the rock's shade blurred this much
PEBBLE = (1.2, 2.5, 0.9)          # the stones in the bare rubble: their radius, how far they may reach under a boulder


def chop(bm, co, no):
    """What a convex solid has beyond a plane taken away, the cut closed (not where that is most of it)."""
    if sum((v.co - co).dot(no) > 0.0 for v in bm.verts) > 0.4 * len(bm.verts):
        return
    got = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=co, plane_no=no,
                                 clear_outer=True)
    sides = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and len(e.link_faces) == 1]
    if len(sides) > 2:
        bmesh.ops.holes_fill(bm, edges=sides, sides=0)


class Stone:
    """A boulder: the convex hull of its foot, its girdle (the outline the sprite draws), a ring of shoulder points and
    the tops its faces meet at. Then worn: its edges and corners broken off chip by chip, its large faces into planes
    (cuts of the solid: chop); a big one has ledges broken from its faces and cracks in them (split)."""

    def __init__(self, index, pic, spec, seed, clefts=()):
        outline, tops, z0 = spec
        rng = random.Random(seed * 1009 + index)
        self.index = index
        girdle = [(pic.left + c, pic.top - r) for c, r in outline]
        peaks = [(pic.left + c, pic.top - r, z0 + h) for c, r, h in tops]
        gx = sum(p[0] for p in girdle) / len(girdle)
        gy = sum(p[1] for p in girdle) / len(girdle)
        wide = [1.0 + GIRDLE[2] / max(1.0, math.hypot(x - gx, y - gy)) for x, y in girdle]
        girdle = [(gx + q * (x - gx), gy + q * (y - gy)) for q, (x, y) in zip(wide, girdle)]
        pts = []
        for x, y in girdle:
            pts.append((gx + GIRDLE[0] * (x - gx), gy + GIRDLE[0] * (y - gy), 0.0))
            pts.append((x, y, z0 + rng.uniform(-GIRDLE[1], GIRDLE[1])))
            near = min(peaks, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
            s = SHOULDER[0] + rng.uniform(-SHOULDER[1], SHOULDER[1])
            up = SHOULDER[2] + rng.uniform(-SHOULDER[3], SHOULDER[3])
            pts.append((gx + s * (x - gx), gy + s * (y - gy), z0 + up * (near[2] - z0)))
        pts += peaks
        self.top = max(p[2] for p in peaks)
        self.area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(girdle, girdle[1:] + girdle[:1]))) / 2
        self.girdle = girdle
        self.middle = Vector((gx, gy, 0.4 * self.top))
        bm = bmesh.new()
        for p in pts:
            bm.verts.new(p)
        hull = bmesh.ops.convex_hull(bm, input=bm.verts[:])
        dead = {g for g in hull["geom_interior"] + hull["geom_unused"] if isinstance(g, bmesh.types.BMVert) and g.is_valid}
        bmesh.ops.delete(bm, geom=sorted(dead, key=lambda v: v.index), context="VERTS")
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(FLAT), verts=bm.verts[:], edges=bm.edges[:])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        self.bm = bm
        self.wear(rng)
        lines = [([(pic.left + c, pic.top - r) for c, r in line], depth, half, drop) for line, depth, half, drop in clefts]
        self.split(rng, lines)

    def wear(self, rng):
        """The large faces broken into planes a few degrees apart, then the edges and corners broken off."""
        bm = self.bm
        bm.normal_update()
        size = min(1.0, max(0.45, math.sqrt(self.area) / 15.0))
        cuts = []
        for f in bm.faces:
            area, n = f.calc_area(), f.normal.copy()
            if area < FACET[0] or n.z < -0.2:
                continue
            c = f.calc_center_median()
            side = max(f.edges, key=lambda e: e.calc_length())
            u = (side.verts[1].co - side.verts[0].co).normalized()
            turn = rng.uniform(0, 2 * math.pi)
            for i in range(2 if area < 16.0 else 3 if area < 32.0 else 5 if area < 70.0 else 7):
                a = turn + i * 2.4 + rng.uniform(-0.5, 0.5)
                t = u * math.cos(a) + n.cross(u) * math.sin(a)
                tilt = math.radians(rng.uniform(*FACET[1]))
                no = (n + t * math.tan(tilt)).normalized()
                reach = max((v.co - c).dot(no) for v in f.verts)
                cuts.append((c + no * (reach - rng.uniform(*FACET[2])), no))
        for co, no in cuts:
            chop(bm, co, no)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(FLAT), verts=bm.verts[:], edges=bm.edges[:])
        bm.normal_update()
        cuts = []
        for e in bm.edges:
            if len(e.link_faces) != 2 or max(v.co.z for v in e.verts) < 0.3 or max(f.normal.z for f in e.link_faces) < 0.05:
                continue
            bend = e.calc_face_angle(0.0)
            if bend < math.radians(16.0):
                continue
            a, b = e.verts[0].co.copy(), e.verts[1].co.copy()
            n1, n2 = (f.normal.copy() for f in e.link_faces)
            length = (b - a).length
            many = max(1, int(round(length / CHIP_LONG)))
            for i in range(many):
                if rng.random() < 0.18:
                    continue
                wide = size * rng.uniform(*CHIP) * min(1.0, 0.45 + bend)
                deep = min(0.7, wide * math.tan(bend / 2) / 2)
                t = (i + 0.5 + rng.uniform(-0.25, 0.25)) / many
                along = (b - a).normalized() * rng.uniform(-1.0, 1.0) * min(0.4, 2.0 * deep * many / max(length, 0.5))
                no = ((n1 + n2).normalized() + along + (n1 - n2) * rng.uniform(-0.2, 0.2)).normalized()
                cuts.append((a.lerp(b, t) - no * deep, no))
        for v in bm.verts:
            if v.co.z > 0.8 and v.normal.z > -0.2 and rng.random() < 0.7:
                no = (v.normal + Vector([rng.uniform(-0.25, 0.25) for _ in range(3)])).normalized()
                cuts.append((v.co - no * size * rng.uniform(0.25, 0.7), no))
        for co, no in cuts:
            chop(bm, co, no)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.12)
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(FLAT), verts=bm.verts[:], edges=bm.edges[:])
        bm.normal_update()

    def split(self, rng, lines):
        """A big boulder's ledges (a plane's far side broken off to a depth, rising again to the face) and cracks, and the
        clefts laid by hand (CLEFTS: a line over the picture, how deep, half its width, how much lower its right side)."""
        bm = self.bm
        moves = []
        if self.area >= BIG and not lines:
            a = rng.uniform(0, 2 * math.pi)
            for i in range(1 if self.area < 110 else 2 if self.area < 260 else 3):
                a += 2.2 + rng.uniform(-0.5, 0.5)
                no = Vector((math.cos(a), math.sin(a), rng.uniform(-0.5, 0.35))).normalized()
                r = 0.5 * math.sqrt(self.area) * rng.uniform(0.25, 0.8)
                co = Vector((self.middle.x, self.middle.y, self.top * 0.75)) + no * r
                side = Vector((-no.y, no.x, 0.0)).normalized()
                moves.append(("ledge", co, no, side, rng.uniform(*LEDGE), rng.uniform(*LEDGE_RUN),
                              0.5 * math.sqrt(self.area) * rng.uniform(0.35, 0.7), rng.uniform(-0.3, 0.3)))
            # some a crooked crack, in from the rim and past the middle on one side of it
            if rng.random() < CRACKED:
                a, size = rng.uniform(0, 2 * math.pi), math.sqrt(self.area)
                x, y = self.middle.x + 0.5 * size * math.cos(a), self.middle.y + 0.5 * size * math.sin(a)
                a += math.pi + rng.choice((-1, 1)) * rng.uniform(0.35, 0.8)
                line, turn = [(x, y)], rng.choice((-1, 1))
                for j in range(rng.randint(3, 4)):
                    b, turn = a + turn * rng.uniform(0.25, 0.75), -turn
                    step = size * rng.uniform(0.13, 0.27)
                    x, y = x + step * math.cos(b), y + step * math.sin(b)
                    line.append((x, y))
                deep = rng.uniform(*CRACK[:2])
                lines = [(line[j:j + 2], deep * q, CRACK[2], 0.0) for j, q in zip(range(len(line) - 1), (1.0, 0.9, 0.7, 0.5))]
        for line, depth, half, drop in lines:
            for p, q in zip(line, line[1:]):
                p, q = Vector((*p, 0.0)), Vector((*q, 0.0))
                d = (q - p).normalized()
                moves.append(("cleft", (p + q) / 2, Vector((d.y, -d.x, 0.0)), d, depth, half, (q - p).length / 2, drop))
        if not moves:
            return
        for kind, co, no, side, deep, wide, half, more in moves:
            back, ahead = (0.0, wide) if kind == "ledge" else (-wide, wide + (9.0 if more and kind == "cleft" else 0.0))
            far = half + (wide if kind == "cleft" else 0.0)

            def geom():
                """The faces the change reaches (with their edges and vertices): the others stay as they are."""
                near = [f for f in bm.faces if f.normal.z > -0.35
                        and min((v.co - co).dot(no) for v in f.verts) < ahead and max((v.co - co).dot(no) for v in f.verts) > back
                        and min((v.co - co).dot(side) for v in f.verts) < far
                        and max((v.co - co).dot(side) for v in f.verts) > -far]
                return near + list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts})
            at = (0.0, 0.3, 0.55 * wide, wide) if kind == "ledge" else (-wide, 0.0, wide)
            for t in at:
                bmesh.ops.bisect_plane(bm, geom=geom(), dist=1e-3, plane_co=co + no * t, plane_no=no)
            for t in (-half, -0.55 * half, 0.55 * half, half) if kind != "cleft" else ():
                bmesh.ops.bisect_plane(bm, geom=geom(), dist=1e-3, plane_co=co + side * t, plane_no=side)
            if kind == "cleft":
                for t in (-half, half):
                    bmesh.ops.bisect_plane(bm, geom=geom(), dist=1e-3, plane_co=co + side * t, plane_no=side)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.1)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY",
                                  ngon_method="BEAUTY")
            bm.normal_update()
            for v in bm.verts:
                if v.co.z < 0.05:
                    continue
                p = v.co - co
                s, t = p.dot(side), p.dot(no)
                fade = min(1.0, max(0.0, (1.0 - abs(s) / half) / 0.45))
                if kind == "ledge":
                    if t < 0.15:
                        continue
                    much = deep * max(0.0, 1.0 - max(0.0, t - 0.3) / (wide - 0.3)) * fade
                else:
                    over = max(0.0, abs(s) - half)
                    much = deep * max(0.0, 1.0 - math.hypot(t, over) / wide)
                    if more and t > 0.0 and abs(s) <= half + 0.01:
                        much = max(much, more * min(1.0, t / wide) * max(0.0, 1.0 - max(0.0, t - wide) / 9.0))
                if much <= 0.0:
                    continue
                out = v.co - self.middle
                v.co -= out.normalized() * min(much, 0.5 * out.length)
                v.co.z = max(v.co.z, 0.0)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.1)
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(FLAT), verts=bm.verts[:], edges=bm.edges[:])
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
        bm.normal_update()

    def paint(self, pic, around):
        """The faces' colours (their keys, by material index): the sprite's pixels under each, lighter towards the sun,
        darker where its neighbours stand over it (around: a BVH tree of the heap)."""
        bm = self.bm
        bm.normal_update()
        counts, faces = {}, {}
        for i, f in enumerate(bm.faces):
            got = {}
            if f.normal.z > 0.05:
                for x, y in face_points(f):
                    v = pixel_at(pic, x, y)
                    if not dark(v) and (v >> 4) in RAMP_SHADES and (v >> 4) not in (7, 4):
                        got.setdefault(v >> 4, []).append(v & 15)
            faces[i] = got
            for ramp, s in got.items():
                counts.setdefault(ramp, []).extend(s)
        if counts:
            ramp0 = max(sorted(counts), key=lambda q: len(counts[q]))
            if len(counts.get(0x1, ())) > GOLDEN * sum(map(len, counts.values())):
                ramp0 = 0x1
            mean0 = float(np.mean(counts[ramp0]))
        else:
            ramp0, mean0 = 0x1, 2.0
        self.ramp = ramp0
        base = max(mean0, DARKEST) + BOULDER_LIFT.get(self.ramp, 0.0)
        if self.ramp == 0xa and BROWN[0] < mean0 < BROWN[1]:
            base = mean0 + BROWN[2]
        share = CHESTNUT[3 if mean0 < WARM else 2]
        rng = random.Random(self.index * 77 + 5)
        # The warm faces are those that look away from the sun (each boulder a little otherwise), so chips side by side agree.
        cool = Vector([q + rng.uniform(-0.3, 0.3) for q in COOL_SIDE]).normalized()
        self.keys = []
        for i, f in enumerate(bm.faces):
            own = [s for q in sorted(faces[i]) for s in faces[i][q]]
            shade = base + FACE_OWN * (min(2.5, max(-2.0, float(np.mean(own)) - mean0)) if own else -0.6)
            shade += SUNLIT * (float(lit([tuple(f.normal)])[0]) - LIT_MEAN) + rng.uniform(-0.25, 0.25)
            shade -= CLEFT_DARK * max(0.0, covered(around, f) - CLEFT_FREE)
            f.material_index = len(self.keys)
            self.keys.append((rock_index(self.ramp, shade, share - 0.5 - 0.5 * f.normal.dot(cool)), ROCK, 0.0))
        self.cap = len(self.keys)
        self.keys.append((rock_index(self.ramp, base - 1.0), ROCK, 0.0))
        return self


def rock_index(ramp, shade, warm=0.0):
    """A boulder's palette colour. The brown-grey ramp 0xa is chestnut only in its dark shades, and the game's light
    takes those to grey: a brown boulder's faces in shade are ramp 1's chestnut (0x13, 0x14), and of its middle shades
    some (warm over 0: the side away from the sun) are ramp 1's, which beside the greyer ones read as the sprite's
    brown."""
    if ramp == 0xa and (shade < CHESTNUT[0] or (shade < CHESTNUT[1] and warm > 0.0)):
        ramp = 0x1
    return quantize(ramp, max(shade, 1.6))


RAYS = [(math.sqrt((i + 0.5) / 18), i * 2.39996) for i in range(18)]     # over a face: cosine-weighted, in a spiral


def covered(tree, f, reach=6.0):
    """How much of what a face looks out on other stones cover near by (0-1)."""
    n = f.normal
    u = n.orthogonal().normalized()
    w = n.cross(u)
    p = f.calc_center_median() + n * 0.08
    hits = 0.0
    for r, a in RAYS:
        d = u * (r * math.cos(a)) + w * (r * math.sin(a)) + n * math.sqrt(max(0.0, 1.0 - r * r))
        far = tree.ray_cast(p, d, reach)[3]
        if far is not None:
            hits += 1.0 - 0.5 * far / reach
    return hits / len(RAYS)


def pebbles(pic, outline, stones, seed):
    """Small stones in the heap's bare rubble: their specs, as the boulders' (outline, tops, girdle's height)."""
    rng = random.Random(seed * 31 + 3)
    lines = [[(x - pic.left, pic.top - y) for x, y in s.girdle] for s in stones]
    specs, placed = [], []
    spots = [(c + rng.uniform(-0.4, 0.4), r + rng.uniform(-0.4, 0.4)) for r in range(int(pic.h)) for c in range(int(pic.w))]
    rng.shuffle(spots)

    def away(c, r):
        """How far a point is from the nearest boulder's outline (negative inside one)."""
        best = 99.0
        for line in lines:
            inside, near = False, 99.0
            for (ax, ay), (bx, by) in zip(line, line[1:] + line[:1]):
                if (ay > r) != (by > r) and c < (bx - ax) * (r - ay) / (by - ay) + ax:
                    inside = not inside
                t = max(0.0, min(1.0, ((c - ax) * (bx - ax) + (r - ay) * (by - ay)) / max(1e-9, (bx - ax) ** 2 + (by - ay) ** 2)))
                near = min(near, math.hypot(c - ax - t * (bx - ax), r - ay - t * (by - ay)))
            best = min(best, -near if inside else near)
        return best
    for want in (PEBBLE[1], 0.5 * (PEBBLE[0] + PEBBLE[1]), PEBBLE[0]):
        for c, r in spots:
            x, y = pic.left + c, pic.top - r
            if not outline.inside(x, y):
                continue
            rim = float(outline.depth(np.array([x]), np.array([y]))[0])
            if rim < want * 0.9 or any(math.hypot(c - a, r - b) < 0.85 * (want + q) for a, b, q in placed):
                continue
            if away(c, r) < want - PEBBLE[2]:
                continue
            placed.append((c, r, want))
            many, turn, slim = rng.randint(6, 8), rng.uniform(0, 6.3), rng.uniform(0.75, 1.0)
            line = []
            for i in range(many):
                a = 2 * math.pi * i / many + rng.uniform(-0.25, 0.25)
                q = want * rng.uniform(0.85, 1.1)
                u, v = q * math.cos(a), q * slim * math.sin(a)
                line.append((c + u * math.cos(turn) - v * math.sin(turn), r + u * math.sin(turn) + v * math.cos(turn)))
            tops = [(c + rng.uniform(-0.35, 0.35) * want, r + rng.uniform(-0.35, 0.35) * want, want * rng.uniform(0.75, 1.1))
                    for _ in range(3)]
            specs.append((line, tops, (c, r)))
    return specs


def face_points(f, step=0.7):
    """Points over a face in the picture's plane (its fan of triangles, about `step` apart)."""
    vs = [v.co for v in f.verts]
    for a, b, c in zip([vs[0]] * (len(vs) - 2), vs[1:-1], vs[2:]):
        area = abs((b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)) / 2
        n = max(1, min(14, int(math.sqrt(area) / step) + 1))
        for i in range(n):
            for j in range(n - i):
                s, t = (i + 1 / 3) / n, (j + 1 / 3) / n
                yield a.x + s * (b.x - a.x) + t * (c.x - a.x), a.y + s * (b.y - a.y) + t * (c.y - a.y)


def rubble(pic, mask, outline, height, edge, seed, high=None, over=None):
    """The dark rubble the boulders lie in: its outline the sprite's, rising from it over `edge` pixels to `height`, a
    net of large facets, up and down at random, but no lower than what it hides (over). Returns a bmesh and its faces'
    keys."""
    rng = random.Random(seed)
    loops = dk.region_outlines(mask, [None], pic.left, pic.top, sigma=0.8)[0]
    verts, edges = [], []
    for loop in loops:
        pts = simplify(loop, max(12, int(len(loop) * 0.22)))
        first = len(verts)
        verts += [Vector(p) for p in pts]
        edges += [(first + i, first + (i + 1) % len(pts)) for i in range(len(pts))]
    rim = len(verts)
    ny, nx = int(pic.h / MOUND_SPACING) + 1, int(pic.w / MOUND_SPACING) + 1
    for j in range(ny):
        for i in range(nx):
            x = pic.left + (i + 0.5 * (j % 2) + rng.uniform(-0.3, 0.3)) * MOUND_SPACING
            y = pic.top - (j + rng.uniform(-0.3, 0.3)) * MOUND_SPACING
            if outline.inside(x, y) and float(outline.depth(np.array([x]), np.array([y]))[0]) > 0.9:
                verts.append(Vector((x, y)))
    co, _, tris, vo, _, _ = delaunay_2d_cdt(verts, edges, [], 0, 1e-4)
    on_rim = {i for i, src in enumerate(vo) if any(s < rim for s in src)}
    X, Y = np.array([p.x for p in co]), np.array([p.y for p in co])
    depth = outline.depth(X, Y)
    t = np.clip(depth / edge, 0.0, 1.0)
    # (The picture's own edge, where the sprite is cut straight, is no outline: the rubble goes on to it.)
    Z = 0.8 + (height - 0.8) * np.sqrt(t * (2.0 - t))
    for (hc, hr), (hu, hv), more, steep in high or ():
        Z += more * smoothstep(0.0, 0.45, 1.0 - np.hypot((X - pic.left - hc) / hu, (pic.top - Y - hr) / hv)) * \
            np.minimum(1.0, steep * t)
    bm = bmesh.new()
    top = []
    for i, p in enumerate(co):
        z = float(Z[i])
        if i not in on_rim:
            z = max(0.6, z + rng.uniform(-1, 1) * MOUND_ROUGH, over(p.x - pic.left, pic.top - p.y) if over else 0.0)
        top.append(bm.verts.new((p.x, p.y, z)))
    low = {}
    keep = []
    for tri in tris:
        cx, cy = sum(co[i].x for i in tri) / 3, sum(co[i].y for i in tri) / 3
        if outline.inside(cx, cy):
            keep.append(tuple(tri))
    count = {}
    for tri in keep:
        for a, b in zip(tri, tri[1:] + tri[:1]):
            count[(a, b)] = count.get((a, b), 0) + 1
    faces = [bm.faces.new([top[i] for i in tri]) for tri in keep]
    for (a, b) in sorted(count):
        if (b, a) not in count:                         # an outer side: a wall down to the ground, leaning in a little
            for i in (a, b):
                if i not in low:
                    low[i] = bm.verts.new((co[i].x, co[i].y, 0.0))
            faces.append(bm.faces.new([top[b], top[a], low[a], low[b]]))
    bm.normal_update()
    soft = blur(gw.fill(np.where(pic.a >= 0, pic.a & 15, 0).astype(float), mask, default=1.0), MOUND_BLUR)
    keys = []
    for f in faces:
        c = f.calc_center_median()
        s = float(pic.sample(soft, c.x, c.y)) + MOUND[0] + rng.uniform(-0.5, 0.5)
        f.material_index = len(keys)
        keys.append((quantize(0x1, min(max(s, MOUND[1]), MOUND[2])), ROCK, 0.0))
    return bm, keys


def bm_object(name, bm, keys, palette, smooth=False):
    """A bmesh whose faces' material indices count `keys` as an object with the palette's materials, faces flat (or
    smooth but for its edges over 35 degrees)."""
    mesh = bpy.data.meshes.new(name)
    order = sorted(set(keys))
    for f in bm.faces:
        f.material_index = order.index(keys[f.material_index])
        f.smooth = smooth
    for e in bm.edges:
        e.smooth = smooth and len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(35.0)
    bm.to_mesh(mesh)
    for key in order:
        mesh.materials.append(palette.get(key))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def bm_cut(source, box):
    """A closed bmesh's part inside a box of the plane, its cuts closed (their faces' index -1 -> the last key); None
    if nothing of it is inside."""
    x0, x1, y0, y1 = box
    xs, ys = [v.co.x for v in source.verts], [v.co.y for v in source.verts]
    if max(xs) <= x0 + 1e-4 or min(xs) >= x1 - 1e-4 or max(ys) <= y0 + 1e-4 or min(ys) >= y1 - 1e-4:
        return None
    bm = source.copy()
    for co, no in (((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, -1, 0)), ((0, y1, 0), (0, 1, 0))):
        got = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co,
                                     plane_no=no, clear_outer=True)
        sides = [e for e in got["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and len(e.link_faces) == 1]
        if sides:
            for f in bmesh.ops.holes_fill(bm, edges=sides, sides=0)["faces"]:
                f.material_index = CAP_INDEX
        if not bm.faces:
            bm.free()
            return None
    return bm


CAP_INDEX = 900                   # the faces that close a cut (bm_cut), until they get their key


# --- The machine ---------------------------------------------------------------------------------------------------
# Its parts in the machine heap's picture: (column, row) pixel corners (u, v); its heights over the ground.

MACHINE_POLY = [(0.0, 13.5), (25.5, 13.5), (27.5, 29.0), (30.5, 33.0), (30.5, 35.5), (38.0, 35.5), (38.0, 57.0),
                (31.5, 58.5), (31.5, 87.0), (0.0, 87.0)]
HOUSING, HOUSING_FALL = 2.2, 0.9          # the housing's top and how far in from its outline it rises to it
EMBOSS = (0.1, -0.3, 0.5)               # the sprite's shading as relief: per shade over 4.5, its limits
EYE_C, EYE_R = (21.5, 47.3), (10.2, 8.4)  # the eye (its pixels: columns 11-31 of rows 39-55)
RING_R, RING_HALF, RING_H = (11.2, 9.4), 1.35, 2.5
EYE_BASE, EYE_H = 0.5, 1.7                # the dull eye: over the housing, its dome
ROD = (33.8, 1.6, 37.0, 57.0, 1.9)        # the rod right of the ring: column, half-width, rows, height
SPINE_POLY = [(12.5, 57.0), (30.5, 57.0), (31.0, 86.5), (12.0, 86.5)]
SPINE_H = 0.9
LAMPS = [((22.0, 63.5), (6.0, 3.5)), ((22.0, 73.5), (4.0, 2.5)), ((22.0, 81.5), (3.0, 1.6))]
SOCKET_GROW, SOCKET_HALF, SOCKET_H = 0.95, 0.75, 1.15
LAMP_BASE, LAMP_H = 0.35, 0.95            # the dull lamps: over the spine, their domes
# Part codes.
P_HOUSING, P_ROD, P_SPINE = range(3)


def machine_mask(pic):
    h, w = pic.a.shape
    cc, rr = np.meshgrid(np.arange(w) + 0.5, np.arange(h) + 0.5)
    ramp = pic.a >> 4
    return inside_poly(MACHINE_POLY, cc, rr) & (pic.a >= 0) & np.isin(ramp, (0, 7, 4))


def ellipse_rho(u, v, centre, radii):
    return np.sqrt(((u - centre[0]) / radii[0]) ** 2 + ((v - centre[1]) / radii[1]) ** 2)


def machine_heights(pic, mask):
    """The machine as a function of the picture's points: (Z, part); -inf outside it."""
    soft = blur(mask.astype(float), 0.5)
    shade = np.where(pic.a >= 0, pic.a & 15, 0).astype(float)
    num, den = blur(shade * mask, 0.55), blur(mask.astype(float), 0.55)
    sm = np.where(den > 1e-3, num / np.maximum(den, 1e-6), 0.0)

    def heights(X, Y):
        u, v = X - pic.left, pic.top - Y
        inside = pic.sample(soft, X, Y) > 0.5
        d = chamfer(inside, STEP)
        t = np.clip(d / HOUSING_FALL, 0.0, 1.0)
        z = 0.2 + (HOUSING - 0.2) * np.sqrt(t * (2.0 - t))
        part = np.full(z.shape, P_HOUSING)
        k_, lo, hi = EMBOSS
        z = z + np.clip((pic.sample(sm, X, Y) - 4.5) * k_, lo, hi) * t
        # The spine: a raised plate under the lamps.
        sp = inside_poly([(a_, b_) for a_, b_ in SPINE_POLY], u, v)
        z = np.where(sp, z + SPINE_H, z)
        part = np.where(sp, P_SPINE, part)
        # The rod right of the ring.
        rc, rw, r0, r1, rh = ROD
        rod = np.sqrt(np.clip(1.0 - ((u - rc) / rw) ** 2, 0.0, None)) * smoothstep(r0, r0 + 1.2, v) * \
            (1.0 - smoothstep(r1 - 1.2, r1, v))
        rz = HOUSING + rh * rod
        part = np.where((rod > 0.05) & (rz > z), P_ROD, part)
        z = np.maximum(z, np.where(rod > 0.0, rz, -np.inf))
        z = np.where(inside, z, -np.inf)
        return z, part
    return heights


# --- Colours -------------------------------------------------------------------------------------------------------

LIFT = 0.8                        # painted this many shades lighter than drawn (the game reads darker)
MACHINE_LIFT = 1.7                # the machine's dark steel more (its sprite is mostly near-black)
COMP, LIT_MEAN = 0.8, 0.72        # and lighter where the game's sun lights a face less (gyges_wall's way)
BOULDER_LIFT = {0xa: 0.9, 0x0: 1.6, 0x1: 1.2}   # a boulder's faces: this much lighter than its pixels' mean, by
#                                   its ramp (the game reads the brown-grey and the grey darker, the tan of ramp 1 less)
BROWN = (4.6, 6.3, 0.2)           # a boulder of ramp 0xa between these means is lifted by the third only: lighter, its
#                                   shades 7 and 8 are pinkish grey where the sprite is brown
FACE_OWN = 0.6                    # a face's shade: this share its own pixels', the rest its boulder's
DARKEST = 4.2                     # the boulders the sprite leaves in shade are painted no darker than this
SUNLIT = 2.4                      # a face the sun lights fully is this much lighter than one it misses
GOLDEN = 0.35                     # a boulder with this share of golden pixels (ramp 1) is a golden one
CLEFT_DARK, CLEFT_FREE = 3.6, 0.24  # a face its neighbours stand over: darker by its covered share over CLEFT_FREE
CHESTNUT = (4.4, 6.3, 0.52, 0.75)   # rock_index: under the first shade all of a brown boulder's faces are ramp 1's, under
#                                   the second this share of them, of one the sprite draws in shade (WARM) that share
COOL_SIDE = (-0.68, 0.68, 0.2)     # towards the game's sun, lower
ROCK_KEYS = (9, 14)              # a heap's boulders and rubble take this many colours all together (the machine heap,
#                                   the cover), the same in every piece (a piece has fifteen materials: merged piece by
#                                   piece, a boulder changed its colour at the cut)
STEEL_SHADES = (2, 4, 6, 9)       # the machine's plate
DULL_SHADES = (3, 5, 8, 11, 14)   # its dull eye and lamps
PLATE_FLAT = 4.0                  # the machine's plate: neighbouring faces within this many degrees are one
CREVICE = 0xa2                    # the machine's floor where it runs on under the boulders
UNDER = 3                         # (this many pixels)
OUTLINE = 0.9                     # the heaps' outline: the pixels blurred this much (polish_gyges_wall.Contour)
WARM = 4.3                        # a brown-grey boulder (ramp 10) darker than this shade takes ramp 1's shade of the
#                                   same number: ramp 10's dark shades are chestnut, as the sprite's boulders in shade
#                                   are, but the game's light reads them grey-brown
MOUND = (-0.3, 1.6, 3.4)           # the rubble: this much lighter than the sprite's shade there, held between these
#                                   shades of ramp 1
GLASS_BLUR = 0.9                  # the machine's dull eye and lamps: their pixels' heat blurred this much
ROCK = (0.05, 0.78)               # finishes (metallic, roughness)
STEEL = (0.45, 0.36)
SILVER = (0.6, 0.24)
GLASS = (0.2, 0.22)
RAMP_SHADES = {0xa: (3, 4, 5, 6, 7, 8, 9, 10, 11), 0x1: (2, 3, 4, 5, 6, 7, 8, 9, 10, 11), 0x0: (2, 4, 6, 8, 10, 12, 13),
               0xb: (3, 4, 5, 6, 7), 0x7: (1, 3, 5, 7, 9, 11, 13), 0x4: (2, 3, 4, 5)}


def lit(normals):
    """How much the game's sun lights faces of these normals (0-1), after the shear."""
    n = np.array(normals, float)
    n = np.stack([n[..., 0], n[..., 1], n[..., 2] + TAN_T * n[..., 1]], -1)
    n /= np.linalg.norm(n, axis=-1)[..., None]
    return np.clip(n @ SUN, 0.0, 1.0)


def quantize(ramp, shade):
    shades = RAMP_SHADES.get(ramp, (3, 5, 7, 9, 11))
    return ramp * 16 + min(shades, key=lambda s: (abs(s - shade), s))


class Palette:
    """The materials of a model: (index, finish, glow) -> material, made on first use."""

    def __init__(self, prefix):
        self.prefix, self.mats = prefix, {}

    def get(self, key):
        if key not in self.mats:
            index, finish, glow = key
            metallic, roughness = finish
            extra = {}
            if glow > 0:
                extra = dict(emission=k.level_palette()[index], emission_strength=glow)
            name = "%s_%s%x" % (self.prefix, {ROCK: "r", STEEL: "s", SILVER: "m", GLASS: "g"}.get(finish, "x"), index)
            if glow > 0:
                name += "e"
            self.mats[key] = k.material(name, palette=index, metallic=metallic, roughness=roughness, **extra)
        return self.mats[key]


# --- The whole heaps -----------------------------------------------------------------------------------------------

def grid(left, top, w, h, offset=0.0):
    nx, ny = int(round(w / STEP)), int(round(h / STEP))
    count = (nx + 1, ny + 1) if offset == 0.0 else (nx, ny)
    xs = left + offset + STEP * np.arange(count[0])
    ys = top - h + offset + STEP * np.arange(count[1])
    return np.meshgrid(xs, ys)


class Machine:
    """The machine as one heightfield: Z on the grid's points; on its cells' middles the part (-1: the dark floor that
    runs UNDER pixels on under the boulders beside it)."""

    def __init__(self, pic, mask):
        self.pic = pic
        w, h = pic.w, pic.h
        self.box = (pic.left, pic.left + w, pic.top - h, pic.top)
        obj = pic.a >= 0
        # The outline without the pixels' steps (polish_gyges_wall.Contour), which the plate's border follows.
        self.outline = gw.Contour(pic, dilate(mask, UNDER) & obj, sigma=OUTLINE)
        self.X, self.Y = grid(pic.left, pic.top, w, h)
        self.CX, self.CY = grid(pic.left, pic.top, w, h, STEP / 2)
        self.cell_in = self.outline.inside(self.CX, self.CY)
        # (No plate under the eye and the lamps: their rings and domes close the holes.)
        u, v = self.CX - pic.left, pic.top - self.CY
        for centre, radii in [(EYE_C, EYE_R)] + LAMPS:
            self.cell_in &= ellipse_rho(u, v, centre, radii) > 0.94
        # The dull eye's and lamps' heat (ramp 7 its shade, the deep reds of ramp 4 darker, as frame_sampler's),
        # smoothed between the pixels.
        glass = obj & np.isin(pic.a >> 4, (7, 4))
        heat = np.where(pic.a >> 4 == 7, pic.a & 15, 0.6 * (pic.a & 15))
        self.heat = blur(gw.fill(heat, glass, default=2.0), GLASS_BLUR)
        heights = machine_heights(pic, mask)
        Z, _ = heights(self.X, self.Y)
        self.Z = np.where(Z > 0.6, Z, 0.6)
        Zc, part = heights(self.CX, self.CY)
        self.part = np.where(Zc > 0.0, part, -1)

    def cell_of(self, x, y):
        i = int(math.floor((x - self.box[0]) / STEP))
        j = int(math.floor((y - self.box[2]) / STEP))
        return max(0, min(self.part.shape[0] - 1, j)), max(0, min(self.part.shape[1] - 1, i))

    def plate(self):
        ny, nx = self.Z.shape[0] - 1, self.Z.shape[1] - 1

        def top(X, Y):
            # The heights between the grid's points too (the plate's outline asks for them a little inside it).
            fi = np.clip((np.asarray(X, float) - self.box[0]) / STEP, 0.0, nx)
            fj = np.clip((np.asarray(Y, float) - self.box[2]) / STEP, 0.0, ny)
            i = np.minimum(np.floor(fi).astype(int), nx - 1)
            j = np.minimum(np.floor(fj).astype(int), ny - 1)
            ti, tj = fi - i, fj - j
            Z = self.Z
            return ((Z[j, i] * (1 - ti) + Z[j, i + 1] * ti) * (1 - tj) +
                    (Z[j + 1, i] * (1 - ti) + Z[j + 1, i + 1] * ti) * tj)

        def cells(X, Y):
            i = np.clip(np.floor((X - self.box[0]) / STEP).astype(int), 0, self.cell_in.shape[1] - 1)
            j = np.clip(np.floor((Y - self.box[2]) / STEP).astype(int), 0, self.cell_in.shape[0] - 1)
            return self.cell_in[j, i]
        return Plate(self.box, top, cells=cells, outline=self.outline.signed)


# The machine's conduits and its vent's fins, solids over its plate: ((column, row) of one end, of the other), height of
# their axis, radius, the clamps' places (a share of the way), which of their ends hang free, open: conduit).
PIPES = [
    ((5.5, 17.0), (5.5, 36.0), 2.5, 1.15, (0.93,), 0),          # the vent's fins, their lower ends lit
    ((9.5, 17.0), (9.5, 36.0), 2.5, 1.15, (0.93,), 0),
    ((13.5, 17.0), (13.5, 36.0), 2.5, 1.15, (0.93,), 0),
    ((17.5, 17.0), (17.5, 36.0), 2.5, 1.15, (0.93,), 0),
    ((4.6, 67.4), (14.0, 67.4), 2.6, 1.35, (0.3, 0.8), 2),
    ((0.0, 71.2), (13.0, 71.2), 2.5, 1.55, (0.25, 0.7), 0),
    ((0.0, 74.6), (10.6, 74.6), 2.4, 1.3, (0.45,), 0),
    ((11.4, 75.4), (11.4, 88.0), 2.7, 1.3, (0.3, 0.68), 1),
    ((14.4, 75.4), (14.4, 87.8), 2.6, 1.2, (0.3, 0.68), 1),
    ((0.0, 85.1), (7.6, 85.1), 2.1, 1.75, (0.22, 0.66), 1),
    ((16.4, 85.1), (30.6, 85.1), 2.1, 1.75, (0.2, 0.48, 0.76), 2),   # (none past its 28th column: the cover ends there)
]
FLANGE = (0.32, 0.75, 0.42)       # a clamp: two flange rings, half as long as this, this proud of the pipe, this far apart
CAP = (1.1, 0.4)                  # a free end's cap: its length, how proud


def conduit(pic, spec, index):
    """A conduit of the machine (a bmesh and its faces' keys): a round pipe with a pair of flange rings at each clamp
    (the finding of 2026-12-22 on R 273: grey stubs), a proud cap with a dark bore at the ends that hang free (mouth: 1
    its far end, 2 its near one, 3 both) and the light along its top."""
    (c0, r0), (c1, r1), z, rad, clamps, mouth = spec
    p0, p1 = Vector((pic.left + c0, pic.top - r0, z)), Vector((pic.left + c1, pic.top - r1, z))
    length = (p1 - p0).length
    (half, proud, gap), (cap, over) = FLANGE, CAP
    proud = min(proud, 0.45 * rad)
    prof = [(1.4, rad * 0.5), (0.0, rad * 0.62), (0.0, rad + over - 0.15), (0.15, rad + over), (cap, rad + over), (cap + 0.1, rad)] \
        if mouth & 2 else [(0.0, rad)]
    for t in clamps:
        m = t * length
        for q in (m - half - gap / 2, m + half + gap / 2):
            prof += [(q - half - 0.05, rad), (q - half, rad + proud), (q + half, rad + proud), (q + half + 0.05, rad)]
    prof += [(length - cap - 0.1, rad), (length - cap, rad + over), (length - 0.15, rad + over), (length, rad + over - 0.15),
             (length, rad * 0.62), (length - 1.4, rad * 0.5)] if mouth & 1 else [(length - 0.2, rad), (length, rad - 0.2)]
    obj = dk.turned("pipe%d" % index, prof, tuple(p0), tuple((p1 - p0).normalized()), None, segments=12)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bpy.data.objects.remove(obj)
    bm.normal_update()
    axis = (p1 - p0).normalized()
    keys = [(0x06, STEEL, 0.0), (0x0a, SILVER, 0.0), (0x02, STEEL, 0.0), (0x0d, SILVER, 0.0)]
    for f in bm.faces:
        q = f.calc_center_median() - p0
        t = q.dot(axis)
        far = (q - axis * t).length
        end = (mouth & 1 and t > length - 1.5) or (mouth & 2 and t < 1.5)
        # (A pipe that runs in under the rocks is dark behind its last clamp: its light shone beside the closed cover.)
        under = mouth == 2 and t > clamps[-1] * length + 1.2
        f.material_index = 2 if under or (end and far < rad * 0.7) else 1 if far > rad + 0.05 else 3 if f.normal.z > 0.9 else 0
    return bm, keys


def mesh_solid(name, verts, rings, segments, close, key_of):
    """A solid of `rings` rings of `segments` points (its last ring closed to verts' last point where `close`, else
    joined to its first), smooth, its faces' keys key_of(middle) in dummy materials ("key<n>"): (object, keys)."""
    faces = []
    for i in range(rings - (1 if close else 0)):
        for j in range(segments):
            a, b = i * segments + j, i * segments + (j + 1) % segments
            c, d = ((i + 1) % rings) * segments + (j + 1) % segments, ((i + 1) % rings) * segments + j
            faces.append((a, b, c, d))
    if close:
        last = (rings - 1) * segments
        faces += [(last + j, last + (j + 1) % segments, len(verts) - 1) for j in range(segments)]
        faces.append(tuple(reversed(range(segments))))
    obj = k.mesh_object(name, verts, faces, None)
    keys = [key_of(p.center) for p in obj.data.polygons]
    order = sorted(set(keys))
    for i, _ in enumerate(order):
        name_ = "key%d" % i
        obj.data.materials.append(bpy.data.materials.get(name_) or bpy.data.materials.new(name_))
    for p, key in zip(obj.data.polygons, keys):
        p.material_index = order.index(key)
    k.recalc_normals(obj)
    return k.smooth(obj, 60), order


def machine_round(pic, heat):
    """The machine's round parts, solids over its plate: the silver ring round the eye and the lamps' sockets (turned
    rings), the dull eye and the dull lamps (domes of red glass, their pixels' heat in them)."""
    out = []

    def ring(name, centre, radii, half, z0, height, segments):
        cx, cy = pic.left + centre[0], pic.top - centre[1]
        verts = []
        section = [(math.cos(math.pi * i / 5), math.sin(math.pi * i / 5)) for i in range(6)] + [(0.0, -0.5)]
        for sx, sz in section:
            for j in range(segments):
                a = 2 * math.pi * j / segments
                verts.append((cx + (radii[0] + half * sx) * math.cos(a), cy + (radii[1] + half * sx) * math.sin(a),
                              z0 + height * sz))
        out.append(mesh_solid(name, verts, len(section), segments, False, lambda c: (0x0a, SILVER, 0.0)))

    def dome(name, centre, radii, z0, height, rings, segments):
        cx, cy = pic.left + centre[0], pic.top - centre[1]
        verts = [(cx + radii[0] * math.cos(a), cy + radii[1] * math.sin(a), 0.4)
                 for a in (2 * math.pi * j / segments for j in range(segments))]
        for i in range(rings):
            rho = 1.0 - (i / rings) ** 1.5
            for j in range(segments):
                a = 2 * math.pi * j / segments
                verts.append((cx + radii[0] * rho * math.cos(a), cy + radii[1] * rho * math.sin(a),
                              z0 + height * math.sqrt(1.0 - rho * rho)))
        verts.append((cx, cy, z0 + height))
        out.append(mesh_solid(name, verts, rings + 1, segments, True, lambda c: (
            0x70 + min(DULL_SHADES, key=lambda q: abs(q - float(pic.sample(heat, c.x, c.y)) - 0.5)), GLASS, 0.15)))
    ring("ring", EYE_C, RING_R, RING_HALF, HOUSING, RING_H, 44)
    dome("eye", EYE_C, (RING_R[0] - 0.2, RING_R[1] - 0.2), HOUSING + EYE_BASE, EYE_H, 9, 40)
    top = HOUSING + SPINE_H
    for i, (centre, rad) in enumerate(LAMPS):
        grown = (rad[0] + SOCKET_GROW, rad[1] + SOCKET_GROW)
        ring("socket%d" % i, centre, grown, SOCKET_HALF, top, SOCKET_H, 26)
        dome("lamp%d" % i, centre, (grown[0] - 0.2, grown[1] - 0.2), top + LAMP_BASE, LAMP_H, 5, 22)
    return out


class Heap:
    """A heap: its boulders (solids), the rubble they lie in and, for the machine heap, the machine."""

    def __init__(self, pic, rock, specs, height, edge, seed, clefts, machine=None, high=None, over=None):
        self.pic = pic
        self.box = (pic.left, pic.left + pic.w, pic.top - pic.h, pic.top)
        outline = gw.Contour(pic, rock, sigma=OUTLINE)
        self.rubble, self.rubble_keys = rubble(pic, rock, outline, height, edge, seed, high, over)
        self.stones = [Stone(i, pic, spec, seed, clefts.get(i, ())) for i, spec in enumerate(specs)]
        self.boulders = len(self.stones)
        bed = BVHTree.FromBMesh(self.rubble)
        for i, (line, tops, (c, r)) in enumerate(pebbles(pic, outline, self.stones, seed)):
            z = bed.ray_cast(Vector((pic.left + c, pic.top - r, 60.0)), Vector((0.0, 0.0, -1.0)))[0]
            self.stones.append(Stone(500 + i, pic, (line, tops, z.z + 0.1 if z else 1.0), seed))
        verts, polys = [], []
        for bm in [b.bm for b in self.stones] + [self.rubble]:
            bm.verts.index_update()
            polys += [[v.index + len(verts) for v in f.verts] for f in bm.faces]
            verts += [v.co.copy() for v in bm.verts]
        around = BVHTree.FromPolygons(verts, polys)
        for b in self.stones:
            b.paint(pic, around)
        for f in self.rubble.faces:
            key = self.rubble_keys[f.material_index]
            shade = (key[0] & 15) - 0.4 * CLEFT_DARK * max(0.0, covered(around, f) - CLEFT_FREE)
            self.rubble_keys[f.material_index] = (quantize(0x1, max(shade, MOUND[1])), ROCK, 0.0)
        self.machine = machine
        # The rock's colours merged over the whole heap, the ones on the smallest area first.
        used = {}
        for keys, bm in [(b, b.bm) for b in self.stones] + [(None, self.rubble)]:
            for f in bm.faces:
                key = (keys.keys if keys else self.rubble_keys)[f.material_index]
                used[key] = used.get(key, 0.0) + f.calc_area()
        turn = {key: key for key in used}
        while len(used) > ROCK_KEYS[0 if machine else 1]:
            rare = min(used, key=lambda q: (used[q], q))
            near = min([q for q in used if q != rare and q[0] >> 4 == rare[0] >> 4] or [q for q in used if q != rare],
                       key=lambda q: (abs((q[0] & 15) - (rare[0] & 15)), q))
            used[near] += used.pop(rare)
            turn = {key: near if to == rare else to for key, to in turn.items()}
        print("keys", " ".join("%x" % q[0] for q in sorted(used)))
        for b in self.stones:
            b.keys = [turn.get(key, min(used, key=lambda q: (q[0] >> 4 != key[0] >> 4, abs(q[0] - key[0])))) for key in b.keys]
        self.rubble_keys = [turn[key] for key in self.rubble_keys]
        self.round = machine_round(pic, machine.heat) if machine else []
        self.pipes = [conduit(pic, spec, i) for i, spec in enumerate(PIPES)] if machine else []


def pixel_at(pic, x, y):
    c = int(math.floor(x - pic.left))
    r = int(math.floor(pic.top - y))
    if 0 <= r < pic.h and 0 <= c < pic.w:
        return int(pic.a[r, c])
    return -1


def dark(index):
    return index < 0 or index in (0x01, 0x00) or ((index >> 4) in (0xa, 0x1, 0xb, 0x0) and (index & 15) <= 2)


def machine_colour(whole, part, x, y, normal):
    """A machine face's (index, finish, glow) from the sprite's pixel under it."""
    pic = whole.pic
    v = pixel_at(pic, x, y)
    light = float(lit([normal])[0])
    comp = COMP * (LIT_MEAN - light)
    ramp, shade = (v >> 4, v & 15) if v >= 0 else (0, 2)
    if part == P_ROD:
        return (0x0a, SILVER, 0.0)
    if ramp == 0:
        s = max(shade, 2) + MACHINE_LIFT + comp
        return (min(STEEL_SHADES, key=lambda q: (abs(q - s), q)), STEEL, 0.0)
    if ramp in (7, 4):
        return (0x73, GLASS, 0.15)
    return (quantize(ramp if ramp in RAMP_SHADES else 0xa, shade + LIFT + comp), ROCK, 0.0)


def limit_materials(keys, counts, limit=15):
    """Merges the rarest keys into the nearest of the same finish and ramp until at most `limit` remain."""
    keys = dict(keys)
    while len(set(keys.values())) > limit:
        used = {}
        for face, key in keys.items():
            used[key] = used.get(key, 0) + 1
        rare = min([q for q in used if q[1] not in (GLASS, ROCK)] or used, key=lambda q: (used[q], q))
        # (the glass keeps its heat, the rock the heap's colours: the machine's greys give way)
        others = [q for q in used if q != rare]
        same = [q for q in others if q[1] == rare[1] and q[0] >> 4 == rare[0] >> 4] or \
            [q for q in others if q[0] >> 4 == rare[0] >> 4] or [q for q in others if q[1] == rare[1]] or others
        near = min(same, key=lambda q: (abs((q[0] & 15) - (rare[0] & 15)), q))
        keys = {face: (near if key == rare else key) for face, key in keys.items()}
    return keys


def machine_keys(machine, obj, kinds):
    """Every face's key of the machine's part of a piece."""
    mesh = obj.data
    normals = [tuple(n.vector) for n in mesh.corner_normals]
    keys = []
    current = -1
    for poly, kind in zip(mesh.polygons, kinds):
        if kind == 0:
            c = poly.center
            current = int(machine.part[machine.cell_of(c.x, c.y)])
            if current >= 0:
                keys.append(machine_colour(machine, current, c.x, c.y, normals[poly.loop_indices[0]]))
                continue
        keys.append((0x02, STEEL, 0.0) if current >= 0 else (CREVICE, ROCK, 0.0))
    return keys


def heap_pieces(heap, sprites, name, palette, options):
    """The heap cut into its pieces (each what stands in its sprite's box; the machine's plate the cells of it),
    painted, sheared for the camera, moved to its sprite's centre and exported, one mesh each."""
    plate = heap.machine.plate() if heap.machine else None
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    sheet = os.path.join(options["check"], "enemy_R.png") if "check" in options else None
    for sprite, box, centre in piece_boxes(sprites, heap.box[0], heap.box[3]):
        model = "%s_%d" % (name, sprite)
        if only and model not in only and name not in only:
            continue
        x0, x1, y0, y1 = box
        e = 1e-6
        solids = []                      # (bmesh, its faces' keys, the key of its cuts)
        for stone in heap.stones:
            bm = bm_cut(stone.bm, box)
            if bm is not None:
                solids.append((bm, stone.keys, stone.keys[stone.cap]))
        rock = len(solids)
        for pipe, keys in heap.pipes:
            bm = bm_cut(pipe, box)
            if bm is not None:
                solids.append((bm, keys, keys[2]))
        round_ = range(rock, len(solids))
        bm = bm_cut(heap.rubble, box)
        if bm is not None:
            solids.append((bm, heap.rubble_keys, (0x12, ROCK, 0.0)))
        used, turned = {}, []
        for i, (src, order) in enumerate(heap.round):
            got = mk.cut(src, box, bpy.data.materials.get("key0"))
            if got is not None:
                turned.append(got)
                slots = [order[int(m.name[3:])] for m in got.data.materials]
                for p in got.data.polygons:
                    used[(-2 - len(turned), p.index)] = slots[p.material_index]
        for i, (bm, keys, cap) in enumerate(solids):
            for j, f in enumerate(bm.faces):
                used[(i, j)] = cap if f.material_index == CAP_INDEX else keys[f.material_index]
        obj = None
        if plate is not None:
            obj, kinds, _ = plate.mesh(model, lambda X, Y: (X > x0 + e) & (X < x1 - e) & (Y > y0 + e) & (Y < y1 - e))
            if obj is not None:
                used.update({(-1, j): key for j, key in enumerate(machine_keys(heap.machine, obj, kinds))})
        used = limit_materials(used, None)
        parts = []
        if obj is not None:
            keys = [used[(-1, j)] for j in range(len(obj.data.polygons))]
            order = sorted(set(keys))
            for key in order:
                obj.data.materials.append(palette.get(key))
            for poly, key in zip(obj.data.polygons, keys):
                poly.material_index = order.index(key)
            # The plate's flat cells of one colour merged (it is a grid of half pixels).
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(PLATE_FLAT), verts=bm.verts[:], edges=bm.edges[:],
                                     delimit={"MATERIAL"})
            bm.to_mesh(obj.data)
            bm.free()
            parts.append(k.smooth(obj, 40))
        for i, got in enumerate(turned):
            keys = [used[(-3 - i, p.index)] for p in got.data.polygons]
            order = sorted(set(keys))
            got.data.materials.clear()
            for key in order:
                got.data.materials.append(palette.get(key))
            for p, key in zip(got.data.polygons, keys):
                p.material_index = order.index(key)
            parts.append(got)
        for i, (bm, _keys, _cap) in enumerate(solids):
            keys = []
            for j, f in enumerate(bm.faces):
                keys.append(used[(i, j)])
                f.material_index = j
            parts.append(bm_object("%s_%d" % (model, i), bm, keys, palette, i in round_))
            bm.free()
        if not parts:
            print("== %s: empty" % model)
            continue
        bpy.context.view_layer.update()
        if sheet:
            mk.compare("%s (R %d, as the camera sees it)" % (model, sprite), mk.coverage(parts, 24, 28, centre=centre),
                       k.sprite_mask(sheet, sprite))
        shear_to_camera(parts)
        for o in parts:
            o.data.transform(Matrix.Translation((-centre[0], -centre[1], 0.0)))
        parts = [db.join(triangulate(parts), model)]
        parts[0].data.name = model
        bpy.context.view_layer.update()
        mk.report(model, parts, os.path.join(out, model + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + model, parts)
        for o in parts:
            bpy.data.objects.remove(o)


# --- The eye and the lamps, lit (enemies of their own over the machine's) -------------------------------------------

EYE_LENS = (3.4, 2.8)                 # the lit eye: its rim's height (in the ring) and its dome over it
LAMP_LENS = [(3.5, 1.35), (3.5, 1.1), (3.5, 0.9)]
HOT_SHADES = (2, 4, 6, 8, 10, 12, 14, 15)
RIM = 0x72                            # the lens's rim (where the sprite draws its golden or dark red bezel)


def hot_key(heat):
    """A lit lens face's (index, finish, glow) for a heat (a shade of ramp 7, 0-15; None: the rim): its own red,
    glowing the more the hotter."""
    if heat is None or heat < 1.0:
        return (RIM, GLASS, 0.22)
    s = min(HOT_SHADES, key=lambda q: (abs(q - heat), q))
    return (0x70 + s, GLASS, round(0.16 + 0.027 * s, 3))


def lens(name, pic, centre, radii, base, height, sample, palette, rings=10, segments=44):
    """A glowing lens over an ellipse of the picture (pixel corners (u, v) of the machine heap): a dome rising from
    its rim at `base` to `base + height`, a skirt under its rim, its faces painted by sample(u, v) -> palette index."""
    (uc, vc), (ru, rv) = centre, radii
    cx, cy = pic.left + uc, pic.top - vc
    verts, faces = [], []
    ring_rho = [1.0 - (i / rings) ** 1.6 for i in range(rings)]  # finer towards the rim
    profile = [(1.02, base - 0.7)] + [(rho, base + height * (1.0 - rho * rho) ** 0.55) for rho in ring_rho]
    for rho, z in profile:
        for s in range(segments):
            a = 2 * math.pi * s / segments
            verts.append((cx + ru * rho * math.cos(a), cy + rv * rho * math.sin(a), z))
    top = len(verts)
    verts.append((cx, cy, base + height))
    bottom = len(verts)
    verts.append((cx, cy, base - 0.7))
    n = len(profile)
    for i in range(n - 1):
        for s in range(segments):
            a0, a1 = i * segments + s, i * segments + (s + 1) % segments
            faces.append((a0, a1, a1 + segments, a0 + segments))
    last = (n - 1) * segments
    for s in range(segments):
        faces.append((last + s, last + (s + 1) % segments, top))
        faces.append(((s + 1) % segments, s, bottom))
    obj = k.mesh_object(name, verts, faces, None)
    keys = []
    for poly in obj.data.polygons:
        c = poly.center
        keys.append(hot_key(sample(c.x - pic.left, pic.top - c.y)) if c.z > base - 0.05 else (RIM, GLASS, 0.22))
    order = sorted(set(keys))
    for key in order:
        obj.data.materials.append(palette.get(key))
    for poly, key in zip(obj.data.polygons, keys):
        poly.material_index = order.index(key)
    k.recalc_normals(obj)
    return k.smooth(obj, 70)


def frame_sampler(text, at, shift=0):
    """The frame's heat under a point of the machine heap's picture (u, v), smoothed between its pixels: ramp 7 its
    shade, the deep reds (ramp 4) darker, the golden glints (ramp 1) warm, the bezel (ramp a) cool; its sprite's top
    left pixel at `at`, sampled `shift` rows lower (the eye's sprite draws its orb lower than the machine's eye)."""
    rows = parse(text)
    heat = np.zeros((28, 24))
    for r, row in enumerate(rows[:28]):
        for c, v in enumerate(row[:24]):
            if v is None:
                continue
            ramp, shade = v >> 4, v & 15
            heat[r, c] = {7: shade, 4: 0.6 * shade, 1: 6.0, 0xa: 1.5}.get(ramp, 0.0)
    heat = blur(heat, 0.6)

    def sample(u, v):
        fc = u - at[0] - 0.5
        fr = v - at[1] + shift - 0.5
        if not (-0.5 <= fc <= 23.5 and -0.5 <= fr <= 27.5):
            return None
        fc, fr = min(max(fc, 0.0), 22.999), min(max(fr, 0.0), 26.999)
        c0, r0 = int(fc), int(fr)
        tc, tr = fc - c0, fr - r0
        return float((heat[r0, c0] * (1 - tc) + heat[r0, c0 + 1] * tc) * (1 - tr) +
                     (heat[r0 + 1, c0] * (1 - tc) + heat[r0 + 1, c0 + 1] * tc) * tr)
    return sample


def frame_text(prefix, frame):
    return globals()["%s_%d" % (prefix, frame)]


def lit_models(pic, options):
    """The eye (four frames) and the lamps (four frames), each at its sprite's centre."""
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    eye_centre = (pic.left + EYE_AT[0] + 12, pic.top - EYE_AT[1] - 14)
    lamps_centre = (pic.left + LAMPS_AT[0] + 12, pic.top - LAMPS_AT[1] - 14)
    jobs = []
    for i, f in enumerate(EYE_FRAMES):
        jobs.append(("ixm_boss_eye" if i == 0 else "ixm_boss_eye_%d" % f, "EYE", f, eye_centre))
    for i, f in enumerate(LAMP_FRAMES):
        jobs.append(("ixm_boss_lamps" if i == 0 else "ixm_boss_lamps_%d" % f, "LAMPS", f, lamps_centre))
    for name, kind, f, centre in jobs:
        if only and name not in only and "lit" not in only:
            continue
        palette = Palette("ixml%d" % f)
        objs = []
        if kind == "EYE":
            sample = frame_sampler(frame_text(kind, f), EYE_AT, EYE_SHIFT)
            objs.append(lens(name, pic, EYE_C, EYE_R, EYE_LENS[0], EYE_LENS[1], sample, palette, rings=12, segments=56))
        else:
            sample = frame_sampler(frame_text(kind, f), LAMPS_AT)
            for i, ((c, rad), (base, height)) in enumerate(zip(LAMPS, LAMP_LENS)):
                objs.append(lens("%s_%d" % (name, i), pic, c, rad, base, height, sample, palette,
                                 rings=8, segments=36 - 6 * i))
        shear_to_camera(objs)
        for o in objs:
            o.data.transform(Matrix.Translation((-centre[0], -centre[1], 0.0)))
        parts = triangulate(objs)
        bpy.context.view_layer.update()
        mk.report(name, parts, os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, parts)
        for o in parts:
            bpy.data.objects.remove(o)


# --- Build ---------------------------------------------------------------------------------------------------------

BOSS_MOUND, BOSS_EDGE = 3.2, 7.0      # the rubble's height and how far in from its outline it rises to it
COVER_MOUND, COVER_EDGE = 3.6, 7.0
# The cover's rubble over the machine's eye and lamps: ellipses of the picture, their radii, how much higher (it hides
# them, up to z 6.2), how fast from the outline in (the lowest lamp lies 4-10 pixels from the cover's right edge).
COVER_HIGH = [((45.5, 52.0), (14.0, 24.0), 2.8, 1.0), ((45.5, 82.0), (8.0, 9.0), 2.4, 2.5)]
# What of the machine lies under the cover in play (closed, 24 columns right of the machine's own; the same line of
# sight): boxes of the cover's picture (columns, rows) and their tops: the fins, the ring, the lamps' sockets, the rails
# and pipes. The rubble stays MARGIN over them, and over the eye's dome.
COVER_UNDER = [((28.0, 44.0), (17.0, 38.0), 3.8), ((33.0, 58.0), (37.0, 58.0), 4.2), ((36.0, 56.0), (57.0, 87.0), 4.6),
               ((24.0, 37.0), (64.0, 88.0), 4.6)]
UNDER_EYE = ((45.5, 47.8), (10.5, 8.5), 3.4, 2.9)       # its middle, its radii, its rim's height, its rise
MARGIN, MARGIN_WIDE = 0.4, 2.0


def over_machine(c, r):
    """The least height of the cover's rubble at a point of its picture."""
    z = max([t for (c0, c1), (r0, r1), t in COVER_UNDER
             if c0 - MARGIN_WIDE <= c <= c1 + MARGIN_WIDE and r0 - MARGIN_WIDE <= r <= r1 + MARGIN_WIDE] or [0.0])
    (ec, er), (eu, ev), rim, rise = UNDER_EYE
    q = ((c - ec) / (eu + MARGIN_WIDE)) ** 2 + ((r - er) / (ev + MARGIN_WIDE)) ** 2
    if q < 1.0:
        z = max(z, rim + 0.2 + rise * math.sqrt(1.0 - q))
    return z + MARGIN if z else 0.0


def build():
    options = k.args()
    k.reset()
    bpy.context.scene.view_settings.view_transform = "Standard"
    groups = options["only"].split(",") if "only" in options else ["ixm_boss", "lit", "ixm_cover"]
    want = lambda g: any(n == g or n.startswith(g + "_") or (g == "lit" and n.startswith("ixm_boss_e"))  # noqa: E731
                         or (g == "lit" and n.startswith("ixm_boss_l")) for n in groups)
    boss = picture(BOSS_ART, BOSS_W, BOSS_LEFT, BOSS_TOP)
    if want("ixm_boss") or want("lit"):
        mask = machine_mask(boss)
        rock = (boss.a >= 0) & ~mask
        if want("ixm_boss"):
            heap = Heap(boss, rock, BOSS_STONES, BOSS_MOUND, BOSS_EDGE, 7, BOSS_CLEFTS, Machine(boss, mask))
            print("machine heap: %d boulders, %d stones, up to z %.2f" % (heap.boulders, len(heap.stones) - heap.boulders, max(b.top for b in heap.stones)))
            heap_pieces(heap, BOSS_SPRITES, "ixm_boss", Palette("ixmb"), options)
        if want("lit"):
            lit_models(boss, options)
    if want("ixm_cover"):
        cover = picture(COVER_ART, COVER_W, COVER_LEFT, COVER_TOP)
        heap = Heap(cover, cover.a >= 0, COVER_STONES, COVER_MOUND, COVER_EDGE, 5, COVER_CLEFTS, high=COVER_HIGH, over=over_machine)
        print("cover: %d boulders, %d stones, up to z %.2f" % (heap.boulders, len(heap.stones) - heap.boulders, max(b.top for b in heap.stones)))
        heap_pieces(heap, COVER_SPRITES, "ixm_cover", Palette("ixmc"), options)


if __name__ == "__main__":
    build()
