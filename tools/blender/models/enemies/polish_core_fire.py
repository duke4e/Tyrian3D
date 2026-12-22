"""CORE's great fire (sheet 3: fourteen 2x2 sprites, 3 22 23 39 44 60 61 77 82 96 98 99 101 117 118, that the level
puts together into one 84 x 98 blaze), polished (2026-10-22, round 36; it replaces wave3_n_fire.py, an outline inflated
into a molten pillow painted in bands of the fire's shades that glowed up to 2.2: one white blob).

Where it appears: CORE's boss (episode 4, t5350; THE CORE in episode 6 brings the same wave, enemies 1672-1685, copies
of 366-379): fourteen top enemies (event 7, link 199, armour 250, then 255 and 254 by events 25), placed at x 140,
164, 176, 200 as the sheet lays the sprites out: 39 77 96 at the picture's column 0 (rows 14, 42, 56), 22 60 98 117
at column 24 (rows 0, 28, 56, 70), 23 61 99 118 at column 36 (the same rows), 44 82 101 at column 60 (rows 14, 42, 56):
windows into one picture, overlapping (columns 36-47 of the two middle columns, rows 56-69 of the side columns and
70-83 of the middle ones show the same pixels twice). The boss bar is link 199; the events move it about the screen
(event 20) and make it fire. One frame each, not animated; no other enemy shows these sprites, and none is another
sprite's pixels mirrored, turned or in other ramps.

As the sprites and their 4x upscales draw it (the picture's columns and rows; all in the fire ramp, 7, 70-7f): a
blaze of flames licking up the screen, its middle (columns 24-60) the tallest, three long tongues reaching to row 0
(columns 32-36, 45-52), the sides' flames shorter (columns 4-12 and 72-80 from row 20), white-hot yellow cores (7b-7f)
streaking up the middle of each tongue, orange round them, dark red at its edges and in the gaps between the tongues;
at its feet two dark loops, see-through (columns 15-23 and 61-70 of rows 63-82), and a ragged base (rows 80-97).

Built for the game's camera as the round 35 bosses are: designed in the picture's plane (where the camera sees each
point) and sheared along the camera's line of sight (polish_gyges_wall.shear_to_camera). The blaze is one field: a low
rolling body of embers inside the sprites' outline (Fire.body), and out of it the sprites' own streaks as separate
strands of flame (STRANDS: each a spine down the picture from its thin tip to its hot, thick, round foot, with its
half-width and its height at each point): the four tall tongues round cones that stand clear of the outline, the hanging
drops of the middle pears with thin tails, the loops round tubes, the foot three rolling curls. Strands are joined
softly, so each keeps its own round back with a dark crease beside it; at the foot softer still (JOIN_FOOT), so the
curls melt into each other. The heat is the sprites' shades, hotter on the strands' crests, cooler in the creases and at
the foot; cut into bands of the fire ramp's own palette indices along smooth contours (polish_orb_red.band_split), each
glowing in its own colour, matte.

The pieces (as polish_fire_wall.py's): each is the surface of the one field over the part of the picture it keeps
(PIECES: the overlaps split in their middles, at column 42 and rows 63 and 77); beyond that part it sinks, raggedly,
under its neighbours' surface (sunk): drawn together the blaze is there once and shows no seam, and a piece alone ends
as fire does, not in a cut block. The six pieces of its foot (WHOLE) show their whole sprites, where a neighbour keeps
the part too just under its surface (UNDER), and sink only beyond their sprites, their upper ends round. The fire is a
top enemy (38 + the terrain's headroom): its base on that layer, its top far under the player's plane.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera. The whole has its
origin at the picture's middle (42, 49): column edge c is x = c - 42, row edge r is y = 49 - r; a piece whose sprite's
top left corner is the picture's (c0, r0) has its origin at its sprite's centre (c0 + 12 - 42, 49 - r0 - 14)
(models.cfg origin).

models.cfg: the model and sprite lines of core_fire_* stay as they are (origin; yaw=0).

Earlier rounds:
- 2026-10-22: it replaced wave3_n_fire.py (an outline inflated into a molten pillow that glowed up to 2.2): one
  heightfield, the pixels' blurred shades as its heights, on the pixels' own grid.
- 2026-12-22, the model critic's finding (rules 451-464, overall 4 to 5 of 10: "blocky", "a slab", "target rings"): the
  grid's cells were the outline's stairs, the straight cuts the slabs, and a relief of blurred shades had no flame of
  its own in it: broad humps with nested contours. The field of strands above replaces it.
- 2026-12-22, round 3, the critic's finding (core_fire_118, 5 of 10: "a red coral with knobs"): the foot's lumps were
  separate bulbs with dark creases round them; they are the crests of three rolling curls now. The piece showed less
  than half its sprite (its yellow corners lay in the overlap it had left to its neighbours) under a row of thin
  points: 96, 98, 99, 101, 117 and 118 show their whole sprites, with round upper ends.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each piece's silhouette as the
camera sees it against the part of its sprite it keeps), --only <model,...>, --preview <prefix> (each piece's top and
3/4 views).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
from polish_gyges_wall import Pic, parse, blur, shear_to_camera  # noqa: E402
from polish_fire_wall import surface_net  # noqa: E402
from polish_orb_red import band_split  # noqa: E402

W, H = 84, 98
LEFT, TOP = -42.0, 49.0

# Sheet 3 22 23 39 44 60 61 77 82 96 98 99 101 117 118: CORE's fire, the 84 x 98 picture the fourteen sprites are
# windows into (the sheet's pixels x 0-83, y 14-111, inside the sprites' boxes): each pixel its palette index in hex,
# '..' none (trailing ones left out).
FIRE_ART = """
....................................................................72..............................73
..................................................................727572..........................737473
..................................................................727672..........................737573
..................................................................727672..........................737573
..................................................................727672..........................737573
..................................................................727672..........................737573
................................................................71737672..........................73757472
..............................................................7172747772..........................73757472
..............................................................7173757772..........................73757472
..............................................................717476777471........................73757572
..............................................................717476777471........................7375757372
..............................................................717476777471........................7375767472
..............................................................717576777471........................7375777672
..............................................................717676777471........................7375787673
............................................................71757776777571........................737578787571
............................................................71767976777571........................737578797571
..........................................................7172767976777571........................737578797572
........................................................717271777976777571........................73757879767370
......................................................71727471787976777571........................7374787976737271
............70........................................71747572797876777571........................737478797774727170........................................70
............7070....................................7073777474797876787571........................737378797775737170......................................7071
............707270..................................71747573757a77757876727170..............71....72737879787573727070..................................707271
............707370................................7172747274787a7775797672737170..........727572..72737879787574727070..................................717271
............707370................................7172737376787a7776797672747271..........727674..7272787978757473717170................................717371
............707470................................707273767779797776797773747371....72..70747674717372787978757473717271................................717371
............707571................................7072747879797976777a7773747472..72747271757675707472777978757473727371................................717371
............707671................................717276797a7a7877787a77747474727172747271757775737573777978757473727371................................717371
............707871..............................717372787b7b797876787b77757574737172757271757775737573767878757473727471..............................71737371
............707871..............................727472787d7b7977767a7b7776757574717375727275787574767475777875757373747371............................71747371
............707972..............................727571787d7c7977777c79777675757471737673727579757477757477787575747374747271..........................71747371
............70797371..........................71747574787d7c79777c7a79777675757471747673727679767578757477787475747374747371..........................71757371
............71797572..........................71757574787d7c79787d797977767675747274767473777a777579767476787475757374757372..........................71757371
............717a777470......................7172787775787d7c79797b797877767775747274767473787a78757976747577747575747475737372......................7174757371
............717a797672......................7174787875787d7c79787b7978777677757573747674737a7c79767977757577747575747476747371......................7174757371
............707a79767471....................7176787975787d7b79777b797877767775767374767473777977767977767576737576757476747371....................717474757371
............707b7976747270..................7177787974787a7978777b797776767775777474767573767776767977767576737576757476747371..................70737475757371
............717b7976757370..................717578797578797978777b797776767775777474767574737575767978777576737576767476747271..................70737475757371
............717b7977767470..................717278797577787877767b797676767875777574767675747374767a78777676737476777576747271..................70737475757370
..........70737c7a7877747070..................7178797876777877777a797676767976787574767776757573777a797876767474767776767471..................707074757675737270
..........70747c7a7877747270..7170......70..7072787a7878757776797a797576777976787574767878777674787a797876767574767876767370......70........71727174757675737270
........7072757c7a787775737071767270..7074707075787a79787875767a7a7974767779767876747578797a7775787a797876767574767877767370..707072......717474737576767573727270
........7073787c7a787776737172787471727377717277787a79787876797a7a7973767779767976747577797a7976787a7978757676747578777775707074707371..70747575737576767473727270
........70757a7e7a78797a757274797571737679757777787a797879787a7a7a7974777879767a77747477787c7c77787a79787576777675787877757071757173727074767675737677767473727270
........70757b7e7b77797b77737579767274777a777877787a797879787a7a7a7976777979757a78747576797c7e79797a79777476787875787978757172757274737375767675757776767473727270
........70757a7c7a767a7b78737679777475787a787877797a797879787a7a7a797678797976797b777576787b7f7a7a7a78777277797974777978767273757375737375767675767776767472727170
........0174787a78757b7d7774767a777476787a7878787a7a79797a787a7a7a787679797777777b7a7677787a7f7b7a7978767376787772777a79767274757375737376767576777776767472727070
........7072767776727b7d7874777a777476787a78787a7a7a78797a787b7a7977767978777777787b7b7a7a7a7e7b797978777574747371777a79767375767376737376757678777676757372727070
........7072727274757c7f7875787b787576787a78797b7a79787a7b787b79787777797877797677797c7e7c7a7b7b797878777676757371777b79777375767377747376747879777676757372717070
......707172737372777c7f7976797b787676787b787a7c7a78787a7b787b78767677797877797777777a7d7f7b7a7a7a7878777676747271777a7977747676737776747874797a777675747272707070
......707273747373797b7d7877797b777676787b787b7c7a77787b7b797b777576787a777879777776787a7d7c79787a7878777675747171767878777376767377767478737c7a777675747271707270
......7073747575747a797a78777a7c777777797b787b7c7977797b7c797b767576787a77787a77757576797a797675797978777675737170747677747577767377777478737d79777675747170717270
......7074757576767b797877787a7c7877787a7b797b7c7977797b7c797c757576787b77787a777575757777767472777878777674737171737474757578767377787579737d78777575727071727170
......7074757676777c797877797c7c7878797b7b797b7c79767a7b7c7a7d767576787b77787a777575767876757573747879767573727172747676757579767377787579737c78767574707171727170
......7074757677797c797876797e7c79797a7c7b797b7c77757a7c7e7b7c777376787b77777b787675767a7776767474767876757372707274777675757976737778757a737c777675747071727170
......7074767677797d7a7876797d7a797a7c7c7b797a7b76747b7e7f7b7c787375787d77787b7a7676787b7877767473757776747271707375787675767976747779757c747b7775747370717270
......70727677777a7e7a7876777979797b7d7c7b78797874737b7c7f7b7c797475787f7a7a7d7a7777797b7978777574737775747271707476797674767a7674787a767a73797675747370707170
......70717677797a7f7b7878767778797b7c7b7a7877757574797b7c7a7b7a7675797f7d7d7d7b79777a7c7a797676747377757372717074777a7673777b7674787a767972797675737373737170
........017777797b7f7c7879767578797a7b7a79777677767574777a7a7c7b7876797f7d7c7b7a79777a7e7a787676747376747272717174787c7773787c7773797b78777277767473747575737070
........0177787a7c7e7b7779767478797a7a7a7977777b7a77757278797d7d7b777a7d7d7a787a7975787a76767576757375737272717174787c7873797d77727a7d78767178757473757676737170
......717278797b7c7e7a777976727678787a7b7a787a7a76767674777a7f7f7c787a7e7d7976777873747573747477757375737272717274797e7975797f7a72797b7875737875737475777473717070
......7074787a7c7d7c78777a76707477787a7b7a77777574757674777b7f7f7a787a7f7c7875757873727273747577757375737272727274797c79777b7e797376777570767975737576767472707070
......0175797b7c7d7978787b7701727577797a787573727375757377797c7a77777a7e7c7675737973727374747779767474737272727374767a76777b7c79707374717377787574757676737170717170
......7075797b7c7e7a78787c7771017375767876747070747875727777777777787b7e7b777473797372747476797a787474737272727373747776767a7975717271727476767675757576737071737170
......7074787a7c7d7a78787b7874017072737473017072747874727779777777797d7f7c787473797573747576797a79757473737272747374787876767471747472717374767776757477737172747170
......017376797a7c7a78777b7876717071707170707373777a747377797776767a7f7f7d7a75727a7573747677797b797674747372727472757a78757271707373707173737478777474787371737570
......01017476777978797779797673707070......7072777b757378797874777a7f7f7f7c76747a76737577787a7b7a777374737372757274787773727170707070717274747876747478747173767170
......717172747577787977787875740171..........70787b77747a7b7975777a7d7f7c7a77747b78737577797a7b7a787374747372757372747372727170......727376777876737578747173777270
......707372727577787b78787776747370..........70787b77747b7c797677787c7f7b7972767a78747578797b7b7a7973757473737674727171727170........7274777879757376787671747a7570
......727374747375797c79767776757370..........70797d78747c7d7a747776797d7a7374777a79767577797b7d7b7a73757573737676747271707070........727376757674737679777174777470
......707375757472777a78767577757370..........707b7e77757c7f797477757475727475787c7a777577797b7e7b7a737576737377777472717070..........72737573747373767b767074747270
......707375757472777a78767577757370..........707b7e77757c7f797477757475727475787c7a777577797b7e7b777375777473777774727170............727375737273727677757073727071
........7074757471767877757373747170..........707a7e77737a7e7873787574757576767b7e7c777376787a7c79737576777473777974727070............7273757372727172747070717071
..........70727572747575727178787570..........70797c7873787b7975787674767877797d7e7d79717577777673747577787573787a7672717070..........73747573727271717070717070
............707070727373717779777570..........70767b7873757678767877737779787a7c7e7d7a727676737374757678787573777b767472717070........737575727272727272717070
................7070707071767779787470........7075787874747577767878737679787a7c7e7e7b737777747475767778787472767b767473717170......7274787472717171707071
........................707276777a777570......70767778747677787578787374757676797c7e79727776747576787878777470757a757473707070....7375787573727070
..........................707376777a787570....70787779757778797478787472737474767778727477767375777878787672707479747476727070707376797573727170
............................707375767b7a76707071767a79757878797378787774727272727371747478767274787878777370707376757a747376737476797673727271
..............................707375757b7d7b7a77727b78757678797478797979767574747474777778757072747676747070717275777d717a767678797573727271
................................7073747675767474727978757677797578797a7a7a7877757576777877747070707071717071727375777b717c7c7a777573727270
..................................707274737373727477767476777a7576797a7a7a7a797677787878757370707070727373737473757778707775767573737271
....................................7070727171737775737476777a767478797a7a7a7a79797978767471727270727476767675757574777372737473737170
........................................707070707170707376787b7775737578797a7a7979787574727374747274767777767675757374767270707070
................................................7070727375787b787775747375767676767473727374757473757778787776757471707270
..................................................7071737578797876767675737272737473737374757575737577787877757473717070
..................................................70707273757776767778787776747475757273747575747374767777757474737070
....................................................7070707274757778787877767474757572727374747272737476767574737070
..........................................................70727476787878777574757574707173737372727373747473727070
............................................................7071727475767574747572707070707272727272737373717070
..............................................................70707071737374737070....7070707071717171717070
..................................................................707070707071..............70707070707070
..
..
..
..
..
..
..
"""

# The pieces: sprite, its top left corner in the picture (column, row), the part of the picture it keeps (columns
# c0..c1, rows r0..r1: the overlaps split in their middles).
PIECES = [(39, (0, 14), (0, 24, 14, 42)), (77, (0, 42), (0, 24, 42, 63)), (96, (0, 56), (0, 24, 63, 84)),
          (22, (24, 0), (24, 42, 0, 28)), (23, (36, 0), (42, 60, 0, 28)),
          (60, (24, 28), (24, 42, 28, 56)), (61, (36, 28), (42, 60, 28, 56)),
          (98, (24, 56), (24, 42, 56, 77)), (99, (36, 56), (42, 60, 56, 77)),
          (117, (24, 70), (24, 42, 77, 98)), (118, (36, 70), (42, 60, 77, 98)),
          (44, (60, 14), (60, 84, 14, 42)), (82, (60, 42), (60, 84, 42, 63)), (101, (60, 56), (60, 84, 63, 84))]
# The pieces of the blaze's foot show their whole sprites: over the part a neighbour keeps too, there just under its
# surface (UNDER), in the same colours and the same shading.
WHOLE = (96, 98, 99, 101, 117, 118)
UNDER = 0.35


# --- The strands ------------------------------------------------------------------------------------------------------
# The sprites' streaks, each from its tip down to its foot: (column edge, row edge, half-width, height over the body[,
# how many shades hotter than the sprites draw it: their dull red lumps, which the camera sees from above, lit]).
STRANDS = [
    # The four tall tongues.
    [(34.6, -1.5, 0.25, 0.7), (34.6, 5, 0.9, 1.9), (34.5, 12, 1.5, 3.0), (34.3, 19, 2.0, 4.0), (33.7, 26, 2.4, 4.4),
     (32.5, 33, 2.4, 4.2), (31.6, 40, 2.1, 3.4), (31.2, 46, 1.4, 1.6)],
    [(50.4, -1.5, 0.25, 0.7), (50.4, 5, 0.9, 1.9), (51.0, 12, 1.6, 3.2), (52.0, 19, 2.0, 4.2), (52.8, 26, 2.2, 4.4),
     (53.2, 33, 2.0, 3.4), (52.6, 40, 1.4, 1.6)],
    [(6.5, 17.5, 0.25, 0.7), (7.0, 23, 0.9, 1.8), (7.4, 29, 1.5, 3.0), (7.7, 35, 2.2, 4.0), (7.4, 41, 2.7, 4.6),
     (7.1, 43.5, 2.5, 4.2)],
    [(78.5, 17.5, 0.25, 0.7, 1.4), (77.9, 24, 1.0, 1.9, 1.4), (76.9, 31, 1.7, 3.2, 1.4), (75.4, 38, 2.3, 4.0, 1.4),
     (73.6, 44, 2.4, 3.8, 1.4),
     (71.6, 50, 2.0, 3.2, 1.4), (70.2, 56, 1.5, 1.6, 1.4)],
    # Licks on the left tongue's shoulders.
    [(32.0, 5.5, 0.25, 0.6), (31.9, 11, 0.9, 1.6), (31.2, 18, 1.5, 2.8), (29.6, 25, 2.2, 4.0), (28.7, 31, 2.7, 4.8),
     (28.7, 34, 2.4, 4.2)],
    [(28.4, 14.5, 0.25, 0.6), (27.6, 20, 1.0, 1.8), (26.4, 26, 1.5, 2.6), (25.2, 33, 1.7, 3.0), (24.4, 40, 1.8, 3.2),
     (23.4, 47, 1.9, 3.4), (22.8, 53, 1.9, 3.0)],
    [(23.6, 28.5, 0.25, 0.5), (23.4, 33, 0.9, 1.6), (22.6, 39, 1.1, 1.6), (21.8, 45, 1.0, 1.0)],
    [(36.9, 17.5, 0.25, 0.6), (37.6, 23, 1.1, 2.0), (38.2, 29, 1.6, 2.8), (38.0, 36, 1.5, 2.4), (37.4, 42, 1.1, 1.2)],
    # Between the tall ones.
    [(42.4, 21.5, 0.25, 0.6), (42.5, 26, 1.0, 1.8), (42.3, 32, 1.5, 2.6), (41.4, 38, 1.4, 2.2)],
    [(46.4, 18.5, 0.25, 0.6), (46.5, 23, 0.9, 1.8), (46.4, 28, 1.4, 2.8), (46.3, 32.5, 2.0, 3.8), (46.3, 34, 1.8, 3.4)],
    [(49.4, 26, 0.3, 0.8), (49.4, 32, 1.3, 2.4), (49.8, 38, 1.7, 3.2), (50.3, 45, 1.7, 3.0), (50.4, 52, 1.3, 1.6)],
    # The arrow's hot spot.
    [(38.9, 37, 0.4, 0.6), (39.7, 41, 1.0, 1.8), (41.2, 45, 1.5, 3.2), (43.6, 48.2, 1.9, 4.6), (44.8, 48.8, 1.8, 4.6)],
    [(44.3, 38, 0.4, 0.8), (45.4, 41.5, 1.4, 3.0), (46.3, 45.2, 1.9, 5.0), (45.4, 48.2, 1.7, 4.8)],
    # The right tongue's shoulder.
    [(55.2, 12.5, 0.25, 0.6), (56.2, 18, 1.1, 1.8), (57.4, 25, 1.6, 2.6), (58.0, 32, 1.7, 2.8), (58.6, 39, 1.7, 3.0),
     (58.8, 46, 1.6, 3.0), (58.8, 50, 1.3, 2.0)],
    [(58.8, 18.5, 0.25, 0.6), (60.0, 24, 1.0, 1.7), (61.0, 31, 1.4, 2.2), (61.3, 38, 1.3, 1.8)],
    [(54.6, 34, 0.4, 0.6), (55.0, 40, 1.2, 1.8), (54.8, 45, 1.5, 2.4), (54.4, 52, 1.0, 0.8)],
    # The left side.
    [(3.8, 38, 0.3, 0.6), (3.5, 43, 1.1, 1.8), (3.6, 49, 1.6, 2.6), (4.0, 56, 1.7, 2.6), (4.2, 62, 1.5, 1.8)],
    [(9.6, 33, 0.3, 0.7), (10.4, 38, 1.0, 2.0), (11.2, 43, 1.6, 3.2), (11.4, 48, 2.0, 4.6), (11.4, 49.5, 1.7, 4.0)],
    [(9.9, 47, 0.4, 0.8), (9.8, 52, 1.3, 3.2), (9.2, 57, 2.0, 4.8), (8.0, 61, 2.6, 5.4), (7.7, 63, 2.3, 4.8)],
    [(12.9, 49, 0.4, 0.8), (12.8, 55, 1.2, 2.4), (12.6, 61, 1.5, 3.0), (13.4, 66, 1.3, 1.8)],
    [(15.4, 37.5, 0.25, 0.6), (15.4, 43, 1.0, 2.0), (15.1, 49, 1.5, 3.2), (14.7, 53.5, 2.0, 4.4), (14.7, 55, 1.7, 3.8)],
    [(18.2, 38.5, 0.25, 0.5), (18.0, 44, 1.0, 1.8), (17.8, 50, 1.2, 2.0), (17.2, 55, 1.2, 1.4)],
    [(20.6, 37.5, 0.25, 0.6), (20.6, 43, 1.2, 2.4), (20.2, 50, 1.6, 3.4), (19.2, 56, 2.4, 4.6), (19.3, 60, 2.2, 4.0)],
    [(25.6, 54, 0.4, 0.8), (24.6, 57.5, 1.1, 2.0), (22.8, 59.5, 1.3, 2.2)],
    [(10.6, 63, 0.5, 1.0), (10.6, 67, 1.6, 3.0), (10.7, 70.5, 1.6, 3.0)],
    [(5.4, 65, 0.8, 1.2), (5.8, 69, 1.8, 2.4), (6.6, 71.5, 1.5, 1.6)],
    # The middle's drops.
    [(26.8, 36, 0.4, 0.8), (27.4, 42, 1.1, 2.2), (27.9, 48, 1.7, 3.6), (28.1, 54, 2.4, 5.4), (28.1, 56, 2.0, 4.6)],
    [(30.6, 46, 0.4, 0.8), (30.5, 52, 1.2, 2.6), (30.9, 57, 1.9, 4.4), (31.2, 60, 2.2, 5.2), (31.2, 61.5, 1.8, 4.4)],
    [(35.4, 42, 0.4, 0.9), (35.5, 49, 1.3, 2.8), (35.6, 56, 1.8, 4.4), (35.5, 62, 2.3, 5.4), (35.5, 66, 2.9, 6.0),
     (35.6, 67.5, 2.5, 5.4)],
    [(38.6, 42, 0.4, 0.8), (38.8, 48, 1.2, 2.2), (38.8, 53, 1.7, 3.4), (37.8, 57, 1.6, 4.0)],
    [(43.6, 49.5, 0.4, 1.0), (43.6, 54, 1.4, 3.0), (43.6, 57, 2.0, 4.2), (43.6, 58.5, 1.7, 3.6)],
    [(23.7, 58, 0.8, 1.0), (23.7, 65, 1.0, 1.3), (23.7, 72, 0.8, 1.0)],            # the left loop's inner rim
    [(25.3, 58, 0.7, 1.2), (25.3, 62, 1.0, 1.9), (25.4, 66, 1.3, 2.8), (25.4, 71, 1.8, 4.0),
     (25.5, 78, 1.2, 2.2), (25.4, 81, 0.9, 1.2)],
    [(29.6, 60, 0.4, 0.9), (29.4, 65, 1.4, 3.0), (29.4, 70, 2.0, 4.6), (29.5, 72, 1.7, 4.0)],
    [(29.6, 73, 0.5, 1.0), (30.2, 78, 1.4, 2.6), (30.7, 83, 1.8, 3.2), (30.8, 85, 1.4, 2.4)],
    [(32.6, 60, 0.4, 0.8), (32.5, 66, 1.0, 1.8), (32.7, 72, 1.0, 1.6)],
    [(40.4, 58, 0.4, 0.9), (40.4, 64, 1.3, 2.8), (40.5, 70, 2.1, 4.6), (40.9, 74, 2.8, 5.4), (41.0, 75, 2.6, 5.0)],
    [(47.7, 58, 0.4, 1.0), (47.6, 63, 1.8, 3.6), (47.5, 68, 2.7, 5.2), (47.5, 70.5, 2.5, 4.8)],
    [(51.8, 52, 0.4, 0.6), (51.8, 59, 1.0, 1.4), (51.8, 65, 1.0, 1.2)],
    # The crescent under them, the lumps beside it, the foot's bulbs.
    [(32.6, 73, 0.6, 1.0), (33.2, 77, 1.7, 3.0), (35.6, 80.6, 2.4, 4.2), (39.0, 81.6, 2.5, 4.4), (42.6, 80.2, 2.2, 3.8),
     (44.8, 76.6, 1.5, 2.6), (45.2, 73, 0.8, 1.2)],
    [(52.6, 69, 0.6, 1.0, 1.8), (52.2, 73, 1.9, 3.0, 1.8), (50.2, 76.4, 2.5, 3.8, 1.8), (48.8, 77.2, 2.0, 3.0, 1.8)],
    # The foot: three curls of fire rolling out of the streaks above them, each round its own hot crest (the sprites'
    # lumps at columns 34, 46 and 52), thinning out where they turn up again.
    [(29.6, 74.5, 0.8, 1.4), (30.2, 79.5, 1.5, 2.8, 0.6), (30.9, 83.4, 2.1, 4.0, 1.4), (33.6, 86.3, 2.7, 4.8, 2.6),
     (36.8, 87.0, 2.5, 4.0, 1.2), (39.8, 85.8, 2.0, 3.2, 1.0), (41.4, 83.6, 1.2, 2.0, 1.0)],
    [(44.4, 74.0, 0.8, 1.4), (44.2, 78.6, 1.4, 2.6, 0.8), (43.4, 82.6, 1.9, 3.4, 1.4), (44.8, 86.0, 2.5, 4.2, 2.4),
     (47.6, 87.4, 2.3, 3.8, 2.4), (50.6, 88.2, 1.7, 2.6, 1.8), (53.4, 88.0, 1.0, 1.4, 1.2)],
    [(57.0, 80.6, 1.0, 1.8, 1.0), (56.8, 83.4, 1.7, 3.0, 1.8), (54.4, 85.4, 2.4, 4.2, 2.4), (51.2, 85.0, 2.7, 4.9, 2.6),
     (49.2, 82.8, 2.1, 4.0, 2.2), (50.2, 80.8, 1.3, 2.4, 1.6), (52.2, 80.4, 0.8, 1.4, 1.2)],
    [(25.6, 80.6, 0.8, 1.2, 1.2), (27.2, 83.2, 1.4, 2.0, 1.8), (29.4, 85.4, 1.4, 2.0, 1.8)],
    # The loops at its feet: round tubes of flame.
    [(13.2, 72.4, 1.7, 3.0), (15.2, 74.8, 1.9, 3.8), (17.6, 77.0, 2.0, 4.0), (20.6, 78.8, 2.0, 4.0),
     (23.8, 79.3, 1.9, 3.4)],
    [(18.0, 64.4, 0.9, 1.2), (17.3, 68, 1.0, 1.4), (17.0, 72, 1.0, 1.4), (17.6, 75, 0.9, 1.0)],
    [(56.0, 67, 0.4, 0.8), (56.3, 72, 1.5, 3.0, 0.8), (56.9, 75.8, 1.7, 3.6, 1.2), (58.4, 79.2, 1.9, 4.0, 2.0)],
    [(58.4, 79.6, 1.8, 3.2), (61.6, 79.2, 2.0, 4.0), (64.8, 77.2, 2.0, 4.0), (67.4, 74.6, 1.9, 3.8),
     (69.4, 71.6, 1.7, 3.2), (69.9, 67.6, 1.4, 2.2), (69.6, 64, 1.0, 1.2)],
    # The right side's comb of drops.
    [(58.6, 50, 0.4, 0.8), (58.6, 55, 1.3, 2.8), (58.6, 60, 1.9, 4.2), (58.7, 62, 1.6, 3.6)],
    [(62.5, 47.5, 0.4, 0.8), (62.5, 53, 1.2, 2.6), (62.5, 58, 1.7, 3.8), (62.5, 61.5, 2.1, 4.6), (62.5, 63, 1.7, 3.8)],
    [(65.6, 47, 0.4, 0.8), (65.8, 52, 1.1, 2.4), (66.2, 57, 1.6, 3.6), (66.4, 59.5, 1.7, 3.6)],
    [(68.6, 45, 0.4, 0.8), (68.6, 50, 1.2, 2.4), (68.6, 55, 1.5, 3.0), (68.6, 58, 1.2, 2.2)],
    [(65.6, 37.5, 0.25, 0.6), (65.6, 42, 0.9, 1.6), (65.2, 47, 1.0, 1.2)],
    [(62.8, 39, 0.25, 0.6), (62.6, 43, 0.9, 1.6), (62.4, 47, 0.9, 1.0)],
    [(71.8, 38, 0.25, 0.6), (71.0, 42, 1.0, 1.8), (69.8, 46, 1.1, 1.4)],
    [(80.2, 38, 0.3, 0.6, 1.4), (79.8, 43, 1.2, 1.8, 1.4), (78.6, 49, 1.7, 2.4, 1.4), (76.8, 55, 1.7, 2.2, 1.4),
     (75.6, 59, 1.1, 1.0, 1.4)],
    [(71.6, 57, 0.4, 0.8, 1.4), (71.6, 62, 1.3, 2.4, 1.4), (71.6, 66, 1.6, 3.0, 1.4), (71.6, 67.5, 1.3, 2.4, 1.4)],
    [(75.8, 57, 0.4, 0.8, 1.4), (75.7, 62, 1.2, 2.4, 1.4), (75.5, 67, 1.6, 3.2, 1.4), (75.5, 70, 1.8, 3.4, 1.4),
     (75.5, 71.5, 1.4, 2.6, 1.4)],
    [(79.4, 60, 0.4, 0.8, 1.4), (79.5, 64, 1.2, 2.2, 1.4), (79.5, 67.6, 1.7, 3.0, 1.4), (79.5, 69, 1.4, 2.4, 1.4)],
    # Low dark red ones between them, and the small licks along the top.
    [(33.4, 47, 0.4, 0.6), (33.2, 53, 1.2, 1.6), (33.2, 59, 1.3, 1.8)],
    [(41.2, 49, 0.4, 0.6), (41.2, 55, 1.3, 1.8), (41.4, 60, 1.2, 1.6)],
    [(47.4, 49, 0.4, 0.6), (47.4, 54, 1.4, 1.9), (47.0, 59, 1.0, 1.2)],
    [(53.6, 50, 0.4, 0.6, 1.4), (54.0, 57, 1.5, 1.9, 1.4), (54.2, 64, 1.8, 2.2, 1.4), (54.0, 70, 1.5, 1.8, 1.4)],
    [(56.4, 48, 0.4, 0.6), (56.2, 54, 1.2, 1.7), (56.0, 61, 1.3, 1.8)],
    [(38.0, 59, 0.4, 0.6), (37.9, 65, 1.2, 1.8), (37.6, 71, 1.4, 2.2), (37.0, 75, 1.1, 1.6)],
    [(44.2, 60, 0.4, 0.6), (44.2, 66, 1.2, 1.8), (44.4, 71, 1.1, 1.5)],
    [(39.9, 20.5, 0.25, 0.5), (40.2, 26, 1.0, 1.6), (40.0, 33, 1.3, 2.0), (39.6, 39, 1.0, 1.0)],
    [(44.4, 21, 0.25, 0.5), (44.4, 26, 0.9, 1.5), (44.2, 33, 1.2, 1.9), (43.6, 39, 0.9, 1.0)],
    [(48.3, 20, 0.25, 0.5), (48.3, 26, 0.9, 1.5), (47.9, 33, 1.0, 1.4)],
    [(12.9, 34, 0.25, 0.5), (13.1, 39, 0.9, 1.6), (13.2, 45, 1.2, 1.9), (13.0, 50, 0.9, 1.0)],
    [(16.8, 37.5, 0.25, 0.4), (16.8, 42, 0.8, 1.3), (16.4, 48, 0.9, 1.0)],
    [(64.2, 37, 0.25, 0.5), (64.1, 42, 0.9, 1.4), (64.0, 48, 1.1, 1.6), (64.2, 54, 1.0, 1.2)],
    [(67.4, 37.5, 0.25, 0.5), (67.4, 42, 0.9, 1.5), (67.2, 49, 1.0, 1.4)],
    [(60.7, 44, 0.3, 0.5), (60.6, 50, 1.1, 1.6), (60.5, 57, 1.2, 1.7), (60.6, 63, 1.0, 1.2)],
    [(73.8, 50, 0.4, 0.6), (73.6, 57, 1.3, 1.8), (73.6, 64, 1.3, 1.8), (73.2, 70, 1.1, 1.4)],
    [(77.6, 55, 0.4, 0.6), (77.5, 62, 1.2, 1.7), (77.6, 69, 1.2, 1.7)],
    [(5.9, 45, 0.4, 0.6), (5.9, 51, 1.3, 1.9), (5.6, 57, 1.3, 1.8)],
    [(15.6, 57, 0.4, 0.6), (15.5, 62, 1.2, 1.8), (15.2, 68, 1.2, 1.7)],
    [(8.2, 64, 0.4, 0.6), (8.3, 68, 1.2, 1.8), (8.6, 71.5, 1.2, 1.8)],
    [(27.4, 60, 0.4, 0.6), (27.4, 67, 1.0, 1.4), (27.6, 76, 1.1, 1.5), (27.8, 81, 1.0, 1.4)],
]
WIDER = 1.18                     # all of them this much wider than listed (the streaks' dark sides are theirs too)
SWAY = 0.6                       # how far a strand swings to and fro on its way (each in its own time)

# The body of embers under them: how far inside the sprites' outline it begins (at the top farther: the licks end it),
# over how many pixels it rolls up, its height, how much a shade of the broad heat adds to it, and the streaks running
# up it (their height).
BODY_INSET, BODY_INSET_TOP, BODY_ROLL, BODY_HEIGHT, BODY_HEAT, BODY_STREAKS = 0.9, 3.4, 7.0, 2.6, 0.18, 0.35
JOIN, JOIN_FOOT = 2.1, 1.25      # how softly the strands grow together (per pixel: higher is sharper), and at the foot,
FOOT_ROWS = (75.0, 81.0)         # whose curls melt into each other, from these rows on
CREASE = 1.5                     # how far a crease's shade reaches

# The heat bands: (lowest heat, palette index, emission strength in the palette colour): polish_fire_wall.py's bands
# (heat as the sprites' shades of the fire ramp, 7), the low ones glowing a little more (this is a molten mass, its
# dark red body glowing, not flames over the ground), all well under 1: the game's bloom brightens them further.
BANDS = [(-99.0, 0x72, 0.2), (3.0, 0x73, 0.22), (4.2, 0x74, 0.24), (5.2, 0x75, 0.27), (6.2, 0x76, 0.3),
         (7.2, 0x77, 0.33), (8.1, 0x78, 0.36), (9.0, 0x79, 0.38), (9.9, 0x7a, 0.4), (10.8, 0x7b, 0.42),
         (11.8, 0x7c, 0.44), (12.8, 0x7d, 0.47), (13.8, 0x7e, 0.5), (14.8, 0x7f, 0.55)]


def materials():
    """The bands' materials: (lowest heat, material). Fire has no gloss to speak of."""
    pal = k.level_palette()
    return [(lowest, k.material("core_fire_%02x" % index, palette=index, metallic=0.0, roughness=0.9,
                                emission=pal[index], emission_strength=glow))
            for lowest, index, glow in BANDS]


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# --- The field --------------------------------------------------------------------------------------------------------

FINE = 0.25                      # the survey's raster
ROOM = 8.0                       # how far it reaches round the picture


def distance_inside(inside, step):
    """How far each point of a raster lies from the nearest point outside (exact, in two passes)."""
    big = 1e6
    h, w = inside.shape
    g = np.where(inside, big, 0.0)
    for axis in (0, 1):
        n = g.shape[axis]
        offsets = (np.arange(n)[:, None] - np.arange(n)[None, :]) ** 2
        moved = np.moveaxis(g, axis, 0)
        out = np.empty_like(moved)
        for i in range(n):
            out[i] = (moved + offsets[i][:, None]).min(0)
        g = np.moveaxis(out, 0, axis)
    return np.sqrt(np.minimum(g, big)) * step


def spine(points, phase):
    """A strand's points as a smooth curve (Catmull-Rom), swaying: arrays x, y, half-width, height, added heat, a point
    every third of a pixel."""
    p = np.array([tuple(q) + (0.0,) * (5 - len(q)) for q in points], float)
    p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for i in range(1, len(p) - 2):
        n = max(2, int(math.hypot(*(p[i + 1, :2] - p[i, :2])) * 3))
        t = np.arange(n)[:, None] / n
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    q = np.concatenate(out + [p[-2:-1]])
    long = math.hypot(*(p[-2, :2] - p[1, :2]))
    swing = SWAY * min(1.0, long / 14.0) * np.sin(2 * math.pi * q[:, 1] / 15.0 + phase)
    q[:, 0] += swing
    return q[:, 0] + LEFT, TOP - q[:, 1], np.maximum(q[:, 2], 0.2) * WIDER, np.maximum(q[:, 3], 0.2), q[:, 4]


class Fire:
    """The blaze in the picture's plane: on a fine raster its top, how much hotter a strand's crest makes it, the shade of
    the creases, the sprites' shades and its slope."""

    def __init__(self):
        rows = parse(FIRE_ART)
        self.pic = pic = Pic([row + [None] * (W - len(row)) for row in rows], LEFT, TOP)
        mask = (pic.a >= 0).astype(float)
        shade = np.where(pic.a >= 0, pic.a & 15, 0).astype(float)
        fine = blur(shade, 0.62) / np.maximum(blur(mask, 0.62), 0.12)
        broad = blur(shade, 2.4) / np.maximum(blur(mask, 2.4), 0.12)
        nx, ny = int((W + 2 * ROOM) / FINE) + 1, int((H + 2 * ROOM) / FINE) + 1
        self.x0, self.y0 = LEFT - ROOM, TOP - H - ROOM
        X, Y = np.meshgrid(self.x0 + FINE * np.arange(nx), self.y0 + FINE * np.arange(ny))
        # The outline: the pixels' steps blurred away.
        soft = blur(np.pad(mask, 12), 1.15)
        padded = Pic([[0]], LEFT - 12, TOP + 12)
        padded.a, padded.h, padded.w = soft, soft.shape[0], soft.shape[1]
        within = padded.sample(soft, X, Y) > 0.5
        depth = distance_inside(within, FINE) - distance_inside(~within, FINE)
        # The body: rolled up from inside the outline as a quarter of an ellipse, thicker where the fire is hotter.
        depth = depth - (BODY_INSET + (BODY_INSET_TOP - BODY_INSET) * smoothstep(4.0, 14.0, Y - 1.5 * np.sin(0.9 * X)))
        share = np.clip(depth / BODY_ROLL, 0.0, 1.0)
        roll = np.sqrt(np.clip(1 - (1 - share) ** 2, 0.0, 1.0))
        streaks = BODY_STREAKS * np.sin(2.1 * X + 1.1 * np.sin(0.42 * Y + 0.3 * X) + 0.12 * Y)
        body = np.where(depth > 0, roll * (BODY_HEIGHT + BODY_HEAT * (pic.sample(broad, X, Y) - 5.0) + streaks),
                        1.3 * depth)
        body = np.maximum(body, -6.0)
        join = JOIN + (JOIN_FOOT - JOIN) * smoothstep(FOOT_ROWS[0], FOOT_ROWS[1], TOP - Y)
        # The strands.
        total = np.ones_like(X)
        crest = np.zeros_like(X)
        for i, points in enumerate(STRANDS):
            sx, sy, sw, sh, hot = spine(points, 2.4 * i)
            reach = 2.6 * sw.max() + 1.0
            box = np.s_[max(0, int((sy.min() - reach - self.y0) / FINE)):int((sy.max() + reach - self.y0) / FINE) + 2,
                        max(0, int((sx.min() - reach - self.x0) / FINE)):int((sx.max() + reach - self.x0) / FINE) + 2]
            bx, by = X[box], Y[box]
            best, wide, high, at_x, at_y, warm = (np.full(bx.shape, v) for v in (1e9, 1.0, 0.0, 0.0, 0.0, 0.0))
            for x, y, w, h, g in zip(sx, sy, sw, sh, hot):
                d = ((bx - x) ** 2 + (by - y) ** 2) / (w * w)     # (the nearest by its own width: a round foot)
                near = d < best
                best, wide, high = np.where(near, d, best), np.where(near, w, wide), np.where(near, h, high)
                at_x, at_y, warm = np.where(near, x, at_x), np.where(near, y, at_y), np.where(near, g, warm)
            across = np.sqrt(best)
            fi = np.clip((at_x - self.x0) / FINE, 0, nx - 1).astype(int)
            fj = np.clip((at_y - self.y0) / FINE, 0, ny - 1).astype(int)
            top = np.maximum(body[fj, fi], 0.0) + high
            height = top - (high + 0.9) * across ** 1.9
            weight = np.exp(join[box] * np.clip(height - body[box], -12.0, 16.0))
            total[box] += weight
            crest[box] += weight * (0.9 + warm) * (1 - np.minimum(across, 1.0) ** 1.6)
        height = body + np.log(total) / join
        around = np.zeros_like(height)
        for i in range(8):
            a = i * math.pi / 4
            dx, dy = int(round(CREASE * math.cos(a) / FINE)), int(round(CREASE * math.sin(a) / FINE))
            around += np.clip(np.roll(height, (dy, dx), (0, 1)) - height, 0.0, 4.0) / 8
        gy, gx = np.gradient(height, FINE)
        slope = np.sqrt(1 + np.minimum(gx ** 2 + gy ** 2, 16.0))
        self.maps = np.stack([height, crest / total, around, pic.sample(fine, X, Y), slope, gx, gy], -1)
        print("fire: %d strands, top %.2f" % (len(STRANDS), height.max()))

    def at(self, x, y):
        """The survey at points: top, crest, around, shade, slope, its two slopes."""
        m = self.maps
        fx = np.clip((np.asarray(x) - self.x0) / FINE, 0, m.shape[1] - 1.001)
        fy = np.clip((np.asarray(y) - self.y0) / FINE, 0, m.shape[0] - 1.001)
        i, j = fx.astype(int), fy.astype(int)
        u, v = (fx - i)[..., None], (fy - j)[..., None]
        return np.moveaxis((m[j, i] * (1 - u) + m[j, i + 1] * u) * (1 - v) +
                           (m[j + 1, i] * (1 - u) + m[j + 1, i + 1] * u) * v, -1, 0)


# --- The pieces -------------------------------------------------------------------------------------------------------

STEP = 0.85                      # the grid's step
MARGIN = 4.0                     # how far the grid reaches over the part a piece keeps
FACES = 1650                     # a 24 x 28 piece's triangles before its bands are cut (they come out some 3.5 times that)
FACES_WHOLE = 1050               # the same for a piece that shows its whole sprite


def sunk(p, box):
    """How deep a piece's surface lies under its neighbours' at points outside the part it keeps (box: that part, the
    part it shows, whether its upper end is round): just under them where it still shows its sprite; beyond that it
    sinks away, beside its strands in long waves, over their upper ends raggedly (points of flame, not a line; the
    foot's pieces round: alone they are lumps, and points stood on them like thorns), under their feet round."""
    (k0, k1, l0, l1), (x0, x1, y0, y1), rounded = box
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    other = np.maximum(np.maximum(x - k1, k0 - x), np.maximum(y - l1, l0 - y))
    ex = np.maximum(np.maximum(x - x1, x0 - x), 0.0) * (1.05 + 0.25 * np.sin(0.38 * y + 0.2 * x0))
    corner = np.clip(np.maximum(x - x1, x0 - x) + 1.5, 0.0, 2.0)                 # (no lone wisps at the upper corners)
    if rounded:
        ragged = 1.25 + 0.15 * np.sin(0.7 * x + 1.0) + 0.2 * np.clip(z - 1.0, 0.0, 6.0)
    else:
        ragged = 0.75 + 0.4 * np.sin(1.3 * x + 0.3 * z) + 0.2 * np.sin(2.3 * x + 1.9)
        ragged = np.clip(ragged, 0.35 + 0.35 * corner, 1.4)
    lap = 1.6 if rounded and l1 == y1 else 0.0           # (no neighbour shows the rows under this edge: no groove)
    up = np.maximum(y - y1 - lap, 0.0) * ragged
    up = up * (1.0 + 0.16 * np.clip(z - 2.0, 0.0, 6.0))      # (a neighbour's high drop ends in a point, not in a stump)
    down = np.maximum(y0 - y, 0.0) * (1.15 + 0.2 * np.sin(0.8 * x + 1.0))
    under = UNDER * smoothstep(0.0, 1.2, other) if (k0, k1, l0, l1) != (x0, x1, y0, y1) else 0.0
    return under + 1.1 * ex * ex + 0.7 * up * up + 1.1 * down * down + 1.2 * ex * up


def piece_field(fire, p, box):
    top, _, _, _, slope, _, _ = fire.at(p[:, 0], p[:, 1])
    return np.maximum((p[:, 2] - top) / slope + sunk(p, box), -0.3 - p[:, 2])


def heat_of(fire, p, box):
    """The heat of points on the surface (the fire ramp's shades, 0-15): the sprites' own, hotter on the crests, cooler
    in the creases, at the foot and where a piece ends."""
    _, crest, around, shade, _, _, _ = fire.at(p[:, 0], p[:, 1])
    foot = 2.6 * (1 - smoothstep(0.0, 1.7, p[:, 2]))
    end = 1.5 * np.sqrt(np.clip(sunk(p, box) - 0.6 - UNDER * box[2], 0.0, 9.0))
    return shade + 0.9 + crest - 1.1 * np.minimum(around, 1.6) - foot - end


def shade_smoothly(fire, obj, box):
    """The field's own normals (so that two pieces are shaded alike where they meet), where a piece sinks away those
    of its own surface."""
    mesh = obj.data
    p = np.array([v.co for v in mesh.vertices], float)
    gx, gy = fire.at(p[:, 0], p[:, 1])[5:7]
    field = np.stack([-gx, -gy, np.ones(len(p))], 1)
    field /= np.linalg.norm(field, axis=1)[:, None]
    own = np.array([v.normal for v in mesh.vertices], float)
    w = smoothstep(0.3, 2.0, sunk(p, box) - UNDER * box[2])[:, None]
    n = field * (1 - w) + own * w
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.normals_split_custom_set([tuple(n[loop.vertex_index]) for loop in mesh.loops])


def build_piece(name, fire, box, bands):
    x0, x1, y0, y1 = box[1]
    xs = np.arange(x0 - MARGIN, x1 + MARGIN + STEP, STEP)
    ys = np.arange(y0 - MARGIN, y1 + MARGIN + STEP, STEP)
    zs = np.arange(-1.6, 12.9, STEP)
    grid = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1).reshape(-1, 3)
    f = piece_field(fire, grid, box).reshape(len(xs), len(ys), len(zs))
    for side in (np.s_[[0, -1], :, :], np.s_[:, [0, -1], :], np.s_[:, :, [0, -1]]):
        f[side] = np.maximum(f[side], 0.01)
    vertices, quads = surface_net(f, np.array([xs[0], ys[0], zs[0]]), STEP)
    obj = k.mesh_object(name, vertices, quads.tolist())
    # Fewer faces where it is smooth, then every vertex back on the surface.
    modifier = obj.modifiers.new("fewer", "DECIMATE")
    faces = FACES_WHOLE if box[2] else FACES * ((x1 - x0) * (y1 - y0) / 504.0) ** 1.3
    modifier.ratio = min(0.45, faces / (2 * len(quads)))
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj.modifiers.clear()
    obj.data = mesh
    p = np.array([v.co for v in mesh.vertices], float)
    for _ in range(2):
        e = 0.12
        v = piece_field(fire, p, box)
        g = np.stack([(piece_field(fire, p + d, box) - piece_field(fire, p - d, box)) / (2 * e)
                      for d in np.eye(3) * e], 1)
        p += g * np.clip(-v / np.maximum((g * g).sum(1), 0.25), -0.4, 0.4)[:, None] * 0.8
    for v, co in zip(mesh.vertices, p):
        v.co = co
    # The flat underside goes (nothing sees it), and crumbs the grid leaves of the thinnest tips.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm, geom=[face for face in bm.faces if all(v.co.z < -0.15 for v in face.verts)], context="FACES")
    seen, crumbs = set(), []
    for start in bm.verts:
        if start in seen:
            continue
        part, stack = [], [start]
        seen.add(start)
        while stack:
            v = stack.pop()
            part.append(v)
            for edge in v.link_edges:
                w = edge.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        if len(part) < 40:
            crumbs += part
    bmesh.ops.delete(bm, geom=crumbs, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(face.normal.z * face.calc_area() for face in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    p = np.array([v.co for v in mesh.vertices], float)
    band_split(obj, heat_of(fire, p, box).tolist(), bands)
    shade_smoothly(fire, obj, box)
    shear_to_camera([obj])
    return obj


# --- Checks, export ---------------------------------------------------------------------------------------------------

def keep_coverage(fire, keep):
    """Which pixels of the kept part the fire covers (in the picture's plane: as the camera sees it)."""
    c0, c1, r0, r1 = keep
    out = []
    for r in range(r0, r1):
        gx, gy = np.meshgrid(LEFT + np.arange(c0, c1) + 0.5, TOP - r - np.array([0.25, 0.75]))
        out.append(list((fire.at(gx, gy)[0] > 0.0).sum(0) >= 1))
    return out


def keep_mask(sheet, sprite, at, keep):
    """The sprite's own pixels in the part of the picture its piece keeps."""
    m = k.sprite_mask(sheet, sprite)
    c0, c1, r0, r1 = keep
    return [[m[r - at[1]][c - at[0]] for c in range(c0, c1)] for r in range(r0, r1)]


def build():
    options = k.args()
    k.reset()
    bpy.context.scene.view_settings.view_transform = "Standard"
    fire = Fire()
    bands = materials()
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    sheet = os.path.join(options["check"], "enemy_3.png") if "check" in options else None
    for sprite, at, keep in PIECES:
        show = (at[0], at[0] + 24, at[1], at[1] + 28) if sprite in WHOLE else keep
        name = "core_fire_%d" % sprite
        if only and name not in only:
            continue
        kept, shown = ((LEFT + c0, LEFT + c1, TOP - r1, TOP - r0) for c0, c1, r0, r1 in (keep, show))
        box = (kept, shown, sprite in WHOLE)
        obj = build_piece(name, fire, box, bands)
        obj.data.transform(Matrix.Translation((-(LEFT + at[0] + 12.0), -(TOP - at[1] - 14.0), 0.0)))
        bpy.context.view_layer.update()
        if sheet:
            mk.compare("%s (3 %d, its part, as the camera sees it)" % (name, sprite), keep_coverage(fire, show),
                       keep_mask(sheet, sprite, at, show))
        mk.report(name, [obj], os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, [obj])
        bpy.data.objects.remove(obj)


if __name__ == "__main__":
    build()
