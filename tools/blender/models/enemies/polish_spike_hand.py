"""The two spiked hands of SURFACE's boss (and of COLLECTOR): grey gauntlets each with a blue eye set in it and four long
spikes, one reaching up and to the left (sheet ^, x5e in models.cfg: 11 beside 13 at the top, the 1x1 49 and 50 beside
52 below), its twin up and to the right (92 beside 94, 129 beside 131 and the 1x1 133); one 60 x 56 picture each;
polished (2026-10-22, round 37). It replaces wave3_i.py's hand_whole() (a palm raised from the pixels, lathed cones for
spikes, an ellipsoid eye in a tube rim).

Where the levels put them: SURFACE (episode 4's enemies 260-264 at t5900, link 99: 260 (11) at x 220, 261 (13) at
244, both y -56; 262 (49) at 214, y -35; 263 (50) at 232, 264 (52) at 256, y -28; and 265-269 at t5930, link 198:
265 (92) at x -6, 266 (94) at 16, y -56; 267 (129) at -20, 268 (131) at 4, y -28; 269 (133) at 22, y -35), sky
enemies coming down a pixel a frame until t6040 / t6070, when they stop and bob (eycc 5, eyrev 3) either side of the
last rock machine (polish_rock_machine.py), SURFACE's boss; COLLECTOR (episode 6) puts both hands together the same
way (t936 the right one, 266 and 268 as its own 1656 and 1657; t2434 the left one, 260 and 263 as 1658 and 1659),
with the same bobbing. Each piece has armour 150 (260, 263, 266 and 268 fire, tur 116); a hand's pieces share a link,
so shooting one down destroys the hand; one frame each, no damaged look, nothing launched. A 2x2 sprite is drawn at
(ex - 6, ey - 7), a 1x1 at (ex, ey) (no event 26 in either level): the left hand's sprites meet edge to edge (11 at
columns 0-23 and 13 at 24-47 of rows 0-27; 49 at columns 0-11 of rows 28-41; 50 at 12-35 and 52 at 36-59 of rows
28-55), but the right hand's 92 lies two columns further right than its pixels were drawn for (columns 14-37, over
94's first two; 94 at 36-59, 129 at 0-23 and 131 at 24-47 of rows 28-55, 133 at 48-59 of rows 28-41): the game shows
its knuckles and its upright spike two pixels to the right of the rest, and so do these models (they are built in
the game's layout, 94 drawn over 92). FRUIT's launched enemies listed in the catalogue's launched list as "^ 13, 49,
50, 52" are episode 5's 1261-1264 (polish_launched_fruit.py, polish_launched_last.py), not these. No other enemy shows
these sprites; the right hand is the left one's pixels mirrored (column c to 59 - c) and redrawn without the dark
outline, so its shapes are the left one's mirrored, on its own pixels.

As the sprites and their 4x upscales draw the left hand (columns and rows of its 60 x 56 picture; grey ramp 0 lit from
the upper left, blue ramp 3): the gauntlet (columns 18-60 of rows 22-55), its top face (with the eye) to the upper
right of a lit ridge from the knuckles (column 36, row 31) down to its right edge (column 53, row 44), its left side
face below that in shade; the eye (columns 34-46 of rows 36-43), a blue lens glowing at its upper middle (0x3d,
0x3e); the knuckles where the spikes join the gauntlet's upper edge (rows 18-34), small bright joints between dark
gaps; four long spikes: A up the screen from (34.5, 21) to its point at (35.5, 0), B from (29.5, 24) to (18.5, 1.5),
C from (23, 27) to (5.5, 7.5), D from (20, 34.5) to (0.5, 17.5), each a lit ridge down its middle. The right hand the
same mirrored (no outline: a pixel thinner all round), painted a little lighter.

Built for the game's camera with flesh_sculpt.py: each hand is one sculpted body (the gauntlet a block over its foot's
outline under three faces, PALM and PALM_TOPS; boulders along its edge, MASSES; knuckles; the claws tapering tubes with
rings standing out round them, CLAWS and RINGS_AT; the sprite's bright lines raised as crests, its dark ones cut as
cracks), painted in the grey ramp's shades by the light its surface gets and by how the sprite shades it there. The eye
is a ball of its own in a socket between a heavy upper lid and a thin lower one, glossy, glowing in its own blues
(0.2-0.65). The right hand is the left one's shapes mirrored about column 30 (u to 60 - u), its claws thinner
(CLAW_THIN), moved two pixels right over 92's box (blended over three pixels at its lower and right edges, so the pieces
meet without a step). Sheared along the camera's line of sight and cut along the sprites' edges. Sky enemies (22 pixels
up, plus the terrain's headroom): under the player's plane.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera (z 0: the sky
enemies' plane). Each hand's origin is its picture's middle (column 30, row 28): column c is x = c + 0.5 - 30, row r is
y = 27.5 - r; the pieces' origins (their sprites' middles): 11 (-18, 14), 13 (6, 14), 49 (-24, -7), 50 (-6, -14), 52
(18, -14); 92 (-4, 14), 94 (18, 14), 129 (-18, -14), 131 (6, -14), 133 (24, -7) (models.cfg origin).

models.cfg: the ten model and sprite lines stay as they are (spike_hand_tl ... origin; yaw=0).

Replaces wave3_i.py's hands: HAND, HAND_R, SPIKES, SPIKES_R, hand_whole(), its two w.WHOLES entries ("hand",
"hand_r") and the two loops registering spike_hand_* and spike_hand_r_*, the spike_hand paragraph of its docstring
("hand,hand_r" in its --whole usage line), and wave3_i_art.py's HAND and HAND_R (only hand_whole() reads them).

2026-12-19 (the critic's findings on rules 343-351: the spikes' and the palms' outlines were staircases, a saw's teeth
along every slanted edge, and the grey read wet where the sprite is matt): the outline is polish_gyges_wall.Contour's
smooth curve (the pixels blurred OUTLINE on a grid FINE cells a pixel; along each spike blurred along the spike only,
so that its thin tip is kept), which Plate's border follows (outline=): the spikes are cones with straight sides and
the palm's long edges straight lines; the pieces meet along their cuts as before. The grey's finish matt (FINISH:
metallic 0.1, roughness 0.62; it was 0.32, 0.34).

2026-12-22 (the critic's finding: the hands read as flat reliefs of their sprites, the claws as plain slats, the eye as a
disc): made again as sculpted bodies (above) in place of the heightfield that the note of 2026-12-19 speaks of; its
OUTLINE, FINE and Plate are gone from this script. A second look (the critic's finding on spike_hand_r_tip: a long dark claw
where the sprite has a short round stub): SPUR, the 1x1 pieces' stub, is as short as the three pixels their sprites draw.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each piece's outline as the
camera sees it against its sprite's pixels), --preview <prefix>, --only <name,...>.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_sheet9_kit as nk  # noqa: E402
import flesh_sculpt as fs  # noqa: E402
from polish_gyges_wall import finish_piece, pal  # noqa: E402
from polish_sheet9_kit import Pic, parse, blur, smoothstep  # noqa: E402

MIRROR = 60.0                     # the right hand's shapes: the left one's at u' = MIRROR - u
SHIFT = (2.0, (26.5, 29.5), (34.5, 38.0))  # over 92's box: this far right; blended over these rows and columns
SHADES = [0x04, 0x06, 0x07, 0x08, 0x0a, 0x0c]      # ramp 0: the folds to the worn edges
STONE = (0.12, 0.55)              # its finish: metallic, roughness (matt: lower looked wet)
BLUE = [0x32, 0x34, 0x36, 0x38, 0x3a, 0x3d]
BLUE_GLOW = {0x32: 0.2, 0x34: 0.24, 0x36: 0.3, 0x38: 0.38, 0x3a: 0.48, 0x3d: 0.65}
CUT = 0x04                        # inside, where a neighbour is missing
TRIANGLES = 5000                  # a whole hand's before its shades' borders are cut into it
# The claws of the left hand from their roots to their points: (column, row, height, radius) (pixel edges); the right
# hand's are CLAW_THIN times as thick (its sprites draw no dark outline). KNUCKLE_RINGS: where along each (the control
# point, so many points of the curve on) a ring stands out round it.
CLAWS = [
    [(35.0, 24.6, 4.6, 3.3), (34.6, 20.2, 5.8, 2.75), (34.1, 15.4, 6.6, 2.35), (34.3, 10.4, 6.6, 1.9), (34.9, 5.4, 5.6, 1.4),
     (35.6, 0.3, 4.0, 0.3)],
    [(29.8, 26.4, 4.6, 3.2), (27.6, 21.6, 5.8, 2.7), (25.3, 16.8, 6.6, 2.3), (22.9, 11.8, 6.6, 1.85), (20.5, 6.4, 5.6, 1.35),
     (18.2, 1.3, 4.0, 0.3)],
    [(23.8, 29.4, 4.4, 3.1), (19.6, 24.6, 5.6, 2.65), (15.9, 20.0, 6.4, 2.2), (12.3, 15.8, 6.4, 1.8), (8.9, 11.8, 5.4, 1.3),
     (5.5, 7.6, 3.8, 0.3)],
    [(20.6, 34.8, 4.0, 3.0), (16.2, 30.9, 5.0, 2.55), (12.2, 27.4, 5.8, 2.15), (8.2, 24.4, 5.8, 1.75), (4.4, 21.3, 5.0, 1.25),
     (0.4, 17.6, 3.6, 0.3)],
]
CLAW_THIN = 0.84
RINGS_AT = (0.24, 0.5, 0.73)      # knuckle rings: at these shares of a claw's length
RING_OUT, RING_WIDE = 0.42, 0.5   # how far they stand out, how thick their bead is
# The stub under the lowest claw (the 1x1 piece's: its sprite draws three pixels of it, short and round).
SPUR = [(12.8, 27.6, 4.4, 1.7), (11.6, 28.4, 3.9, 1.4), (10.7, 29.0, 3.5, 1.05)]
# The gauntlet: a block over the outline of its foot (column, row, clockwise on the screen), its sides leaning in, under
# three faces: the back with the eye, its left side falling away from the ridge at the knuckles, its right side falling
# to the wrist from the sprite's bright edge. PALM_TOPS: a point (column, row, height) and how fast each falls to the
# right and down the screen (height a pixel).
PALM = [(17.4, 34.0), (24.0, 28.6), (33.0, 24.6), (41.4, 23.6), (46.4, 26.4), (59.4, 42.6), (59.4, 50.6), (46.4, 56.6),
        (36.0, 56.6), (17.0, 37.6)]
PALM_TOPS = [((40.0, 38.0, 7.7), (0.0, 0.03)), ((38.0, 42.0, 7.7), (-0.2, 0.24)), ((50.4, 45.0, 7.6), (0.34, 0.2))]
PALM_SLANT, PALM_SOFT = 32.0, 1.5
# Boulders on it (middle column and row, height, radii, angle, blend): the lobes along its upper right edge, the lump at
# the lowest claw's root.
MASSES = [
    ((42.8, 28.4), 4.6, (4.9, 4.4, 4.4), -30.0, 1.3), ((49.6, 34.4), 4.4, (4.8, 4.4, 4.3), -40.0, 1.3),
    ((55.4, 42.2), 3.2, (4.2, 3.8, 3.9), -40.0, 1.3), ((21.4, 35.4), 3.8, (4.0, 3.5, 4.1), -30.0, 1.0),
]
KNUCKLES = [((35.4, 25.6), 6.2, 2.9), ((30.4, 27.6), 6.4, 2.6), ((25.4, 30.4), 6.2, 2.7), ((21.0, 34.6), 5.6, 2.5),
            ((28.0, 31.6), 6.4, 1.8), ((32.6, 29.4), 7.0, 1.7)]
# Crests raised on it along the sprite's bright lines (column, row, how far they stand out, radius): the chevron beside
# the eye, the edge from the eye's right down to the wrist, the ragged one down the left of its back.
CRESTS = [[(34.0, 28.4, 0.3, 1.0), (36.2, 30.8, 1.2, 1.5), (39.4, 34.6, 1.3, 1.5), (43.0, 34.0, 0.8, 1.2), (45.0, 31.6, 0.2, 0.8)],
          [(45.6, 34.2, 0.3, 1.0), (48.0, 37.2, 1.1, 1.5), (50.8, 40.4, 1.2, 1.6), (52.8, 43.0, 1.2, 1.6),
           (50.6, 46.6, 1.0, 1.4), (47.8, 50.0, 0.8, 1.2), (45.0, 53.6, 0.2, 0.8)],
          [(32.0, 30.4, 0.2, 0.9), (30.0, 32.8, 1.0, 1.3), (32.6, 35.6, 1.0, 1.3), (29.4, 38.2, 1.0, 1.3),
           (31.0, 41.0, 0.9, 1.2), (28.0, 44.0, 0.2, 0.8)]]
# Cracks between its plates (column, row, depth, radius).
CRACKS = [[(37.8, 25.0, 0.6, 0.6), (38.6, 28.0, 1.0, 0.7), (40.6, 31.4, 1.0, 0.7), (45.4, 31.0, 0.9, 0.7), (47.0, 27.8, 0.5, 0.5)],
          [(24.6, 37.4, 0.7, 0.6), (26.4, 34.4, 1.1, 0.8), (29.0, 30.4, 0.9, 0.6)],
          [(33.6, 46.2, 0.3, 0.5), (36.6, 48.0, 0.9, 0.7), (37.8, 51.0, 0.9, 0.7), (40.8, 53.6, 0.4, 0.5)],
          [(25.6, 43.4, 0.3, 0.5), (29.4, 47.4, 0.8, 0.7), (32.4, 52.0, 0.4, 0.5)]]
PITS = [(34.6, 42.8, 0.8), (42.4, 52.6, 0.7), (27.4, 41.0, 0.6), (49.4, 50.8, 0.6)]      # pocks (column, row, radius)
# The eye: its middle, half-widths, how it lies (degrees), its height; the middle of its light (column, row).
EYE = ((39.9, 39.8), (4.9, 3.4, 3.0), 30.0, 6.9)
EYE_LIGHT = (41.2, 38.7)
HANDS = {
    "l": ("LEFT_ART", False, [("spike_hand_tl", (0, 0), True), ("spike_hand_tr", (24, 0), True),
                              ("spike_hand_tip", (0, 28), False), ("spike_hand_bl", (12, 28), True),
                              ("spike_hand_br", (36, 28), True)]),
    "r": ("RIGHT_ART", True, [("spike_hand_r_tl", (14, 0), True), ("spike_hand_r_tr", (36, 0), True),
                              ("spike_hand_r_bl", (0, 28), True), ("spike_hand_r_bc", (24, 28), True),
                              ("spike_hand_r_tip", (48, 28), False)]),
}
# 92's box (the right hand's top left piece) holds only the columns 94 does not draw over (14-35).
KEEP = {"spike_hand_r_tl": (14, 36, 0, 28)}

# The left hand's pixels (palette indices).
LEFT_ART = """
    ....................................................................010b01..............................................
    ....................................01............................010a0b01..............................................
    ..................................010a01..........................010b0a01..............................................
    ..................................01080b01........................010b0a01..............................................
    ....................................010b0901......................010b0901..............................................
    ....................................01090b01......................010b0901..............................................
    ....................................01050b0901..................01050b0901..............................................
    ..........0101........................01090b01..................01040b0901..............................................
    ..........010901......................01060b0901................01060a0901..............................................
    ..........01090c01......................010a0b01................01070a0901..............................................
    ............01090b01....................01070b0901..............01070a0901..............................................
    ..............010a0a01..................0105080b0701..........010408090901..............................................
    ..............01060a0b01..................01070a0901..........010508090801..............................................
    ................01080a0901................0106070a0801........010608090801..............................................
    ..................01080b0901..............010406090a01........010607090801..............................................
    ..................0102080a0901..............010608090601......010506090801..............................................
    ....................0104080a0801............01040708090501....010605090801..............................................
    01....................0106090a0901............010606080701....010705080701..............................................
    0c0101..................0107090a0901..........01050507080401..01050308070801............................................
    010a0b01................010307090a0901..........010505070601010105020607060801..........................................
    ..01080a0101..............010407090a0901........01050406070301040301050405060201........................................
    ....01090a0901..............010307090a0801........010404050501020101020306070401........................................
    ......01070a0a0101............010408090a0601......01040405020705030305070907050301......................................
    ........0107090a0801............0104070a090601..01050402030808060306070909070304040101..................................
    ..........0107090a080101..........0104080a0706010205050506090c07020607070a0603030304030101..............................
    ............0105080a08060101......0105050809070404030606060705060205060608010305050606050501............................
    ..............0106070a09050401......0106060808020207030504040406010203020404050707080808050501..........................
    ................010506080907060101....010606060501080b060102020204020505070507080808080908050401........................
    ..................010505070908060401....01050602020809080401030807070504060608080808080a09070501........................
    ....................0104050607080704010105020203060706070403050a05060a09080707070808080a0b090601........................
    ......................01010406060808050302040405060405040306080504070a0c0a0907070709080a0b0806010101....................
    ..........................01040405060604020204030402030104070505070808090c0a090707070a0a0b070606050401..................
    ............................01040505030101050402010101040906040708080808090c0a090807070a0706070908060501................
    ..............................01010203010609080704030105040509060808080808090b0b090807070508080a0b09070301..............
    ................................0103050609090807070303030507080a06080808090b0a0b09080704070a08090a0a070401..............
    ................................010404050607070606030304060708080b070809090908040404040404080a080808080601..............
    ..................................01050606060605050103040607070a0607080908040404343333350404080b0808080701..............
    ....................................0104040505060303030406070905060809080404323338393834340405080b0808080601............
    ......................................0103030301010303040608050608080904043131373b3d3b3832040407090b08080601............
    ........................................01030303030303050804040707080404343236383d3e3b373104030707090b08080601..........
    ..........................................01030303030307040305050607043634353537393a3a34040402070707090b08080601........
    ............................................0103030303060303030405050436383432333331333304030407070707090c08080601......
    ..............................................01030303060303030303050434373b38343534360403020507070707080e0a08070601....
    ................................................010303050403030303030404343639383804040302050707070707080b090808070501..
    ..................................................0103040403030303010304040404040404020205070707070707070a08080705050501
    ....................................................01030404030303030303030303030303030507070707070707090707070505050501
    ......................................................010304040303030303040404050505060707070707070709070505050505050501
    ........................................................0103030303030304040405050506060707070707070907050505050505050501
    ..........................................................01030303030404040405050506070707070707090705050505050505050401
    ............................................................010303030404040505050606070707070708070505050505050505050301
    ..............................................................0103030404050505050606070707070707050505050505050504030101
    ................................................................010303040505050506060707070707050505050505040304010101..
    ..................................................................0103030405050506060607070705050505040403010101........
    ....................................................................01020304050505060607070605050404010101..06..........
    ......................................................................010203040505050505050302010101....................
    ........................................................................0101020303030404010101..........................
"""
# The right hand's, as the game puts its sprites together (92 two columns right of where it was drawn for, 94 over it).
RIGHT_ART = """
    ....................................................0b..................................................................
    ....................................................0b0a................................................................
    ....................................................0a0b..........................0a....................................
    ....................................................0a0b........................0b08....................................
    ....................................................090b......................090b......................................
    ....................................................090b......................0b09......................................
    ....................................................090b05..................090b05......................................
    ....................................................090b04..................0b09........................................
    ....................................................090a06................090b06..........................09............
    ....................................................090a07................0b0a..........................0c09............
    ....................................................090a07..............090b07........................0b09..............
    ....................................................09090804............0b0805......................0a0a................
    ....................................................08090805............0a07......................0b0a06................
    ....................................................08090806............0706....................090a08..................
    ....................................................08090706............0604..................090b08....................
    ....................................................08090605..........060608................090a0802....................
    ....................................................08090506........05090407..............080a0804......................
    ....................................................07080507........07080606............090a0906........................
    ..................................................0807080305......0408070505..........090a0907........................0c
    ................................................080607060205......06070505..........090a090703....................0b0a..
    ..............................................0206050405010304010307060405........090a090704....................0a08....
    ..............................................04070603020101020105050404........080a090703..................090a09......
    ............................................0305070907050303050702050404......060a090804..................0a0a07........
    ..........................................04040307090907060306080803020405..06090a0704................080a0907..........
    ......................................0304030303060a07070602070c090605050506070a0804................080a0907............
    ..................................05050606050503010806060502060507060606040709080505............06080a0805..............
    ................................05050808080707050404020302010604040405030208080606..........0405090a0706................
    ..............................04050809080808080705070505020402020201060b05060606..........060709080605..................
    ..........................0507090a08080808080606040507070803010408090802020605........04060809070505....................
    ..........................06090b0a08080807070708090a06050a0503040706070603020205....04070807060504......................
    ..........................06080b0a0809070707090a0c0a070405080603040504060504040203050808060604..........................
    ....................04050606070b0a0a070707090a0c09080807050507040103020403040202040606050404............................
    ..................050608090706070a070708090a0c09080808080704060904010101020405010103050504..............................
    ................0307090b0a080805070708090b0b090808080808060905040501030407080906010302..................................
    ................04070a0a09080a07040708090b0a0b09080808060a0807050303030707080909060503..................................
    ................06080808080a080404040404040809090908070b080807060403030606070706050404..................................
    ................070808080b0804043533333404040408090807060a07070604030105050606060605....................................
    ..............060808080b0805043434383938333204040809080605090706040303030605050404......................................
    ..............0608080b0907040432383b3d3b3731310404090808060508060403030101030303........................................
    ............0608080b090707030431373b3e3d38363234040408070704040805030303030303..........................................
    ..........0608080b09070707020404343a3a39373535343604070605050304070303030303............................................
    ........0608080c0907070707040304333331333332343836040505040303030603030303..............................................
    ......0607080a0e08070707070502030436343534383b37340405030303030306030303................................................
    ....05070808090b080707070707050203040438383936340404030303030304050303..................................................
    ..0505050708080a0707070707070705020204040404040404030103030303040403....................................................
    ..0505050507070709070707070707070503030303030303030303030303040403......................................................
    ..05050505050505070907070707070707060505050404040303030303040403........................................................
    ..050505050505050507090707070707070606050505040404030303030303..........................................................
    ..0405050505050505050709070707070707060505050404040403030303............................................................
    ..03050505050505050505070807070707070606050505040404030303..............................................................
    ..010304050505050505050507070707070706060505050504040303................................................................
    ........0403040505050505050707070707060605050505040303..................................................................
    ..............03040405050505070707060606050505040303....................................................................
    ..........06........040405050607070606050505040302......................................................................
    ..........................0203050505050505040302........................................................................
    ................................040403030302............................................................................
"""


class Hand:
    """A hand of flesh_sculpt's shapes (the right one the left one's mirrored, moved as SHIFT says)."""

    def __init__(self, text, right):
        self.pic = Pic(parse(text), -30.0, 28.0)
        self.right = right
        own = self.pic.a >= 0
        grey = own & (self.pic.a >> 4 == 0)
        self.soft = blur(nk.fill(np.where(own, self.pic.a & 15, 0).astype(float), grey), 1.3)
        self.stone = self.sculpture()
        self.eye = self.eyeball()

    def at(self, c, r):
        """A point of the left hand's picture (pixel edges) as this hand's x, y."""
        if self.right:
            c = MIRROR - c
            far, (r0, r1), (c0, c1) = SHIFT
            c = c + far * float(smoothstep(r1, r0, r)) * float(smoothstep(c1, c0, c))
        return c - 30.0, 28.0 - r

    def turn(self, angle):
        return 180.0 - angle if self.right else angle

    def sculpture(self):
        f = fs.Flesh()

        def T(points, thin=1.0):
            return [(*self.at(c, r), z, w * thin) for c, r, z, w in points]
        outline = [self.at(c, r) for c, r in PALM]
        if not self.right:
            outline = outline[::-1]
        way = -1.0 if self.right else 1.0
        tops = [((way * right, -down, 1.0), (*self.at(c, r), z)) for (c, r, z), (right, down) in PALM_TOPS]
        f.add(fs.block(outline, tops, PALM_SLANT, PALM_SOFT))
        for (c, r), z, radii, angle, blend in MASSES:
            f.ball((*self.at(c, r), z), radii, self.turn(angle), blend=blend)
        for (c, r), z, w in KNUCKLES:
            f.ball((*self.at(c, r), z), (w, w, 0.9 * w), blend=0.7)
        thin = CLAW_THIN if self.right else 1.0
        for claw in CLAWS:
            line = T(claw, thin)
            f.limb(line, 0.8)
            curve = fs.spline(line, 0.4)
            for share in RINGS_AT:
                i = int(share * (len(curve) - 1))
                x, y, z, w = curve[i]
                way = curve[min(i + 2, len(curve) - 1)][:3] - curve[i - 2][:3]
                way = way / np.linalg.norm(way)
                side = np.cross(way, (0.0, 0.0, 1.0))
                side = side / np.linalg.norm(side)
                up = np.cross(side, way)
                ring = [(*(np.array((x, y, z)) + (w + RING_OUT - RING_WIDE) *
                           (side * math.cos(a) + up * math.sin(a))), RING_WIDE)
                        for a in (2 * math.pi * j / 10 for j in range(10))]
                f.limb(ring, 0.45, closed=True)
        f.limb(T(SPUR, thin), 0.8)
        for crest in CRESTS:
            f.ridge(T(crest), 1.0)
        for crack in CRACKS:
            f.crack(T(crack), 0.5)
        for c, r, w in PITS:
            x, y = self.at(c, r)
            f.dent((x, y, f.height(x, y) + 0.35 * w), (w, w, w), blend=0.4)
        (ec, er), (rx, ry, rz), angle, z = EYE
        x, y = self.at(ec, er)
        f.dent((x, y, z + 1.6), (rx + 0.35, ry + 0.35, rz), self.turn(angle), blend=0.5)
        a = math.radians(self.turn(angle))
        for half, w in ((1.0, 0.95), (-1.0, 0.7)):              # the lids: the upper heavy, the lower thin
            lid = []
            for i in range(9):
                t = math.pi * i / 8
                u, v = (rx + 0.75) * math.cos(t), half * (ry + 0.7) * math.sin(t)
                lid.append((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a),
                            z + 1.0 + 0.9 * math.sin(t), w * (0.45 + 0.55 * math.sin(t))))
            if (lid[4][1] - y) * half < 0:                       # (mirrored: the heavy one stays the upper)
                lid = [(2 * x - p[0], 2 * y - p[1], p[2], p[3]) for p in lid]
            f.limb(lid, 0.55)
        return f

    def eyeball(self):
        (ec, er), radii, angle, z = EYE
        return fs.Flesh().ball((*self.at(ec, er), z - 0.4), radii, self.turn(angle))

    def eye_tone(self, ink, P, N, folds):
        """Its light: brightest a little up from its middle, a dark ring round the iris, a paler rim."""
        x, y = self.at(*EYE_LIGHT)
        d = np.hypot(P[:, 0] - x, (P[:, 1] - y) * 1.25)
        return 13.6 - 3.4 * d + 5.2 * smoothstep(2.6, 4.2, d) - 1.6 * smoothstep(4.0, 5.4, d) + 1.6 * smoothstep(2.0, 2.6, d)


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    for side, (var, right, pieces) in HANDS.items():
        if only is not None and not any(n in only for n, _, _ in pieces):
            continue
        k.reset()
        hand = Hand(globals()[var], right)
        pic = hand.pic
        tone = fs.drawn_tone(lambda x, y: pic.sample(hand.soft, x, y), 7.0, share=0.55, lift=0.9 if right else 1.3,
                             floor=3.5)
        stone = hand.stone.sculpt(TRIANGLES, tone, {"skin": SHADES}, (hand.eye,))
        eye = hand.eye.sculpt(360, hand.eye_tone, {"skin": BLUE})
        for name, (c0, r0), large in pieces:
            if only is not None and name not in only:
                continue
            w, h = (24, 28) if large else (12, 14)
            box = (c0 - 30.0, c0 + w - 30.0, 28.0 - r0 - h, 28.0 - r0)
            c1 = c0 + w
            if name in KEEP:                     # 92: the columns 94 draws over are 94's
                c0, c1, _, _ = KEEP[name]
            planes = fs.box_planes(c0 - 30.0 if c0 > 0 else None, c1 - 30.0 if c1 < 60 else None,
                                   28.0 - r0 - h if r0 == 0 else None, 28.0 - r0 if r0 > 0 else None)
            k.reset()
            cut = pal("hand_cut", CUT, 0.1, 0.6)
            mats = {("skin", s): pal("hand", s, *STONE) for s in SHADES}
            blue = {("skin", s): pal("hand_eye", s, 0.0, 0.12, BLUE_GLOW[s]) for s in BLUE}
            mats["cut"] = blue["cut"] = cut
            parts = [hand.stone.finish(stone, "stone", mats, planes, "cut"),
                     hand.eye.finish(eye, "eye", blue, planes, "cut")]
            finish_piece(name, [p for p in parts if p is not None], box, out, options)


if __name__ == "__main__":
    build()
