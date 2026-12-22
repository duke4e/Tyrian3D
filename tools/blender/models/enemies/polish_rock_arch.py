"""The tan rock arch of SURFACE and DESERTRUN (and episode 6's ROOST and COLLECTOR), polished (2026-10-20; it replaces
wave3_n_rocks.py's ridge of tan rock and wave2_h.py's desert_rock_tip). Sheet 3, ramp 1's tans. The levels put it
together from 2x2 sprites, each an enemy of its own (213-222 and 228-233 in episodes 4 and 6; the nub is 212):

- rock_arch_198 (the left foot), 162 above 200 and 164 above 202 (the left leg and the start of the span), then
  either the right leg at once (the short version, 132 x 56: SURFACE's events at 1196 and 1308, DESERTRUN's at 48
  and on) or three more columns of span first, 166/204, 168/206, 170/208 (the long version, 204 x 56: SURFACE's
  1644). The right leg is 241 above 279, 262 a column on and 14 rows lower, 281 below 262 and 282 12 pixels right
  of 281; it joins whichever column comes last, 72 or 144 pixels from 198's left edge. Its sprites overlap (their
  pixels are the same where they do): 262 keeps its top half, 281 its left half, 282 all of it.
- desert_rock_tip (3 180, 1x1): the nub in the notch of the left leg. DESERTRUN puts it there (6 pixels right of
  198's x and 22 above its y: drawn one row above the notch); SURFACE, ROOST and COLLECTOR put it at 162's x and
  116 pixels down (194 below the notch), where it is a stray rock.
The levels mostly put the feet (198, 281, 282) and the nub on the ground layers and the rest on the top one;
models.cfg's layer=ground draws all of them on the ground enemies' layer, where they meet.

As the sprites and their 4x upscales draw it: a natural arch of golden sandstone seen from above and a little from
the south. Its span runs along the top of the picture, lit on its north side (shades c-f) and smooth there, darker
on its south side (over the opening between the legs), which dark cracks break into blocks; its legs come down to
the bottom of the picture, the left one sinewy (light ribs and dark grooves running down it), the right one
fractured; a light boulder lies at each foot.

Built as such an arch in the round, of broken rock. The legs stand on the sand (below the sprites' bottom edge,
where the maps paint their feet: see 2026-12-19) as steep shoulders of rock, and rise to the span, which is
lifted over the opening (its underside HS pixels up, its crest HC): the span's north face steep, its south face a
long slope down to a lip over the opening (the game's sun casts the span's shadow under it), from which teeth of rock
hang; the legs' inner feet are the spring lines of the opening's vault, its underside rising from them to the soffit
SPRING pixels in. Seen from above the rock covers the sprites' pixels (the outline a little smoothed). The form is
broken into slabs (2026-12-22, below). Its colours are the sprite's shades, mostly one for a slab (its median), the
slabs that stand out and their edges towards the sun paler, the cracks between them dark; the undersides dark.

The arch is built whole (the long version) as a signed distance field on a grid H pixels apart, its surface
extracted (surface nets) and smoothed a little, then cut along the sprites' edges into the pieces (the cuts capped),
each piece's triangles reduced to about TARGET with the vertices on its cuts kept where they are and its normals
those of the dense whole: pieces meet exactly and shade as one rock. The span is the same round both joints (x 72
and 144, so that the right leg meets either: the short version puts 241/279 after 164/202): the field there is the
mean of both neighbourhoods, its slabs (JOINT_SLABS) and noise the same, its triangles split alike. Each piece is
moved so that its sprite's centre is its origin. The nub is a small boulder of its own (not cut from the whole: the
game draws it a row above the notch), lying in the notch against the leg's edge.

2026-12-19, the critic's findings (the arch as it stands in 4:2 SURFACE, 4:29 DESERTRUN and 7:12 OASIS: "a pale lid
on two dark stumps", "ends below in one ruler-straight level cut"; and "peppered with round black pits"):
- The feet. The seam was not between the sprites' two rows (both are this model) but along the sprites' bottom edge:
  SURFACE's and DESERTRUN's ground maps paint the legs' feet under every arch (flat ground, dark and in the maps' own
  hand), and the model ended in a level cut where the sprites end, its legs flaring into the sand right on top of
  the painting. The feet are now rock too (FOOT_LEFT, FOOT_RIGHT: their shades as the maps paint them): the pieces
  that stand over them (198, 200, 202, 281, 282: FEET) go on below their sprites and cover the painting, whose
  shadow round the feet stays as the rock's contact shadow. Where a map paints no feet (OASIS) the arch has its legs
  all the same. The crest line (SPINE) goes on to the feet's ends (FLARE 0.5, from 0.6).
- The pits. They were not in the colours: each was a wall of the relief (a groove's, a lump's, a step's of the
  bedding) that fell away from the game's sun at 50 degrees or more, so lay in its own shadow, near black whatever
  its normal or colour. (That round took all such walls out and left the relief so low that the arch was a smooth lump:
  2026-12-22 has them back as long ledges and cracks, which read as rock where round spots read as pits.)
- The pixel art's dark outline is left out of the colours (no_outline(): it was a dark rim on the rock's edge, and
  along the sprites' bottom edge a dark band across the legs).
- The pieces' normals are the dense whole's averaged over about a triangle of theirs (shade_like()), not those of
  the one dense face nearest each vertex.
The feet's pieces are larger than their sprites' cells (the critic's model boards show them over the cells below).

2026-12-22, the model critic's findings (all sixteen: "smooth loaf", "lump of clay", "fan of stretched triangles",
"thin tail"): real rock, as the upscaled sprites and the maps' feet draw it.
- The slabs (SLABS, slabs()): some 80 flat faces, laid by hand after the upscales along the span and down the legs, each
  a plane fitted to the arch's form, tilted its own way (SLAB_TILT) and 1-2.5 pixels proud of it or under it, with
  dark cracks between them (CRACK: up to 2.2 deep, each border its own depth), broken once more by smaller cells
  (CHIPS). The sprite's pale ridges are slabs that stand out, its dark hollows slabs set back.
- The rims are broken ledges, 5.6 high and 4 deep (LEDGE), each slab's at its own height; rock hangs from the span's lip
  in teeth up to 5 long (TEETH). The legs are fuller, and their feet end in rock HF high instead of running out into
  the sand; the 4-8 pixel cleft the maps paint into the right foot is closed (picture(): it cut the foot in two).
- The cuts are broken rock on an even net of points (cap()), not fans of triangles: the "streaked, stretched
  triangles" of 162 and 164 were their south cuts, which only a board shows. Their edges stay where they were: the
  pieces meet there as before.
- The cuts lie elsewhere where they left splinters (GIVEN): 202's 80 pixel tail goes with the left leg (200) from
  row 48 down, 262 goes down to row 42 and 281 begins there, 281 and 282 meet at column 186 (from 180). The levels
  always place these pieces together (4:2, 4:29, 7:12, 7:14 looked through).
- A vertex whose nearest dense face lay in a pinch of the dense rock took that face's normal and was a black speck
  (shade_like()); triangles the reduction folded over were another (unfold()).
Not the models': where DESERTRUN's terrain raises the painted feet (18 pixels, tools/terrain/levels.json) a little of
the right foot's still shows through 281: its level pads were made for the arch without feet (a ground log older than
2026-12-19).

Coordinates: 1 unit = 1 game pixel; the whole's x is the picture's column edge (0-204; the feet reach from -14 to
210), y = 28 - row (the feet down to row 107), z up from the
sand (z = 0). The rock reaches SKIRT under the sand: the pieces and the nub stand on the terrain with height=-4.
models.cfg (the model lines stay as they are): sprite 3 198 rock_arch_198 yaw=0 layer=ground height=-4, the same for
162, 200, 164, 202, 166, 204, 168, 206, 170, 208, 241, 262, 279, 281 and 282, and sprite 3 180 desert_rock_tip yaw=0
layer=ground height=-4 (on the ground where the levels put the nub on the top layer).

Replaces wave3_n_rocks.py (the arch was all it still built), wave3_n_art.py's ROCK_A and ROCK_B, and wave2_h.py's
desert_rock_tip() and ROCK_TIP.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes of the whole
and of each piece against enemy_3.png), --preview <prefix> (each piece's top and 3/4 views), --whole <prefix> (the
whole's), --only <model,...>.
"""
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402

# The arch's pixels as the levels put its sprites together (the long version, 204 x 56): each pixel its shade in
# ramp 1 (palette index 0x10 + digit), '.' none. Columns 0-23 rows 28-55 are 3 198, then two rows of 24 x 28 columns
# (162 above 200, 164/202, 166/204, 168/206, 170/208, 241/279), 3 262 at columns 168-191 rows 14-41, 281 at
# 168-191 rows 28-55, 282 at 180-203 rows 28-55 (where they overlap their pixels are the same).
ARCH = """
.
.
....................................................................11130001111.............................................................0110055
..............................................................11110368abbaa8776631011...................................................000039bcbaa4
........................................................11121479aabcccccccccccccaa772111...................................1101123110100178acccccbb972
.......................................................116abbccccccccccccccccccccbbaa87401110........3332221011111111021..1.2589bcb887689bcccccccbba8735
.....................................................107bcabbbbbbbbbbcccccccccccbbbbbbbb87733210101357777667765546899ba998777acdddbaaaaaaabccccccbba97635
....................................................15adddbbcccddefdbbcccccccccbbbbbbbbbbbbb66654788aaaaaaaaaaaaaabccccccccddeedbbbbaaaaaaabcccccbbb975510
.............................................11111027bddddddddddeeeedbbcbbbbbbbbbbbbbbbbbbbbbb978abbbbbbbbbbbbbbbbbbccccddeeedcbccbbbbbaaaaaabbbbbba87572233
...........................................10257698acdddddddeedeeeddcbaabbbbbbbbbbbbbbbbbbbbbbba7abbbbbbcccccccccdddeeeeeeecbabccbbbbbbbbaaaaaabbaa975468675223
.........................................1148dcbdcdddddddddefeeeedcbaabaabbbbbbbbbbbbbbbbbbbbbbb9bbbbbbbbbbccccdddeedddddbbaaabca978777778888999aaa9777aa99998613
.......................................1158cdddddcccdddcdefeffeedbabaaa999999aaaabbbbbbbbbbbbbbaabbbbbbbbbbbbbaaaaaaaaaaaaaabcca8667888999aaaaaa99968aaaaaaaaa97433
....................................1059adddddcccccccccefecbaabbbaaaaaaaaaaa98aaa9aabbbbbbbbbbaaabaaaaaaaaaaaaabbbbbbbbbcccdddca778899aaaaaaaaaaaaa69aaaaaaaaaaaa764422
.................................1128addddddccccccccccefbaaaaaaaaaaaaaaaaaaa88aaaa99aa9abbbbbaaaabbbbbbbbbbbbbbbbbbbbbbccdddddb868889aaaaaaaaaaaaa77aaaaaaaaaaaaaa887541
................................108bcddddddacccccccccffaaaaaaaaaaaaaaaaaaa9abccdcc979899889999aaabbbbbbbbbbbbbbbbbbbbccccdddeda88999aa9aaaaaaaaaa97aaaa999999aaaaaa888661112
................................16bcbbcbbddddcccccdeeeaaaaaaaaaaaaaaaaaabaacbcccbba6889999888889abbbbbbbbbbbbbbcccccccccddddecba999999aaaaaaaaaab88aaaaa999999aaaaaa988764411
................................18ccccccdddddeddddeeeaaaaaaaaaabbbbcccdcbcccccbbaa768aaaa9999999bccccccccccccccbbbbbcdcddddedbba999abbbbbaaaaaaab9abbaaaaa99999aaaaaaa99824511
...............................106bccccccdeeeeeddfde999999999aabbccbbbbcccbaaaaaa8668999aaa9999acbabbbbbbbbbbbbbbbcccccdddefdbbbaa9bbbbbbbbaabbcaaccbbbbaaa99999aaaaaaaa963311..1
...............................15bccbcccccccdddfed98999999aaaabbbbbbbbbbbaaaaaa9766667789ab99999aaaaaabbbbbbbbbbbcccddccfffcbba9a9bbbbbbbbbbcccc9ccccbaaaaa99999999aaa9976aa420111
...........................11149ccbbbcbbccbbcdeec86899999aaaaaaaabbbbbbaaa98876666667787789abaa9aaaaaaaaabbbcccccdddccdeffecbaa9abbbbbbbbbcccccb9deddcaaaaa99999888888883899b43221
..........................02689998addccccddcdbbb93588899999999988777766666666666666778876789899bbcdccbbbbbbcccccccccddffedbbbbbbbbbbbbbbbbba876757bbcccaaa999998887777653688aa44321
.........................258ba88ab99cdddddbdb966358777777777788778887777777777777777877765666898aabeeddbaa9aabccccdddca99999999bbaa9988888876667765799cca99999987776577876788b644321
.........................18ba79aacfa9cdccbca87543687777777777777777777777777777777777777524444334779cfeabbcdcccccc9a88898877777776554445566667777777678b9998887545546899966889b545341
........................06a96578abbfa9dbbc987656866877777777777777777777777777777777777743334555555547c88888888866666676666667665455665245777777777777579988862456679999986788aa445321
........................6abaded76abcc8cdc8677788785777777777777777777777777777777777777732222566666665a988888866666544332333435444577775257877777777876578765034589999999977889a5455301
........................aaaccdde77bbc7bca667789aba7577777777777777777777777777777777777445564344666654a97777776544332233445545455566677754687777777787765884124368999999997778898555542
........................aacbbbbbf89bb7bb666788999b74777777777777777777777777777777777753566665543111178977777762223344455555656666666667644487777778788746423555443367899997788885555542
........................acbaaaaadeaba6a96668888889607777777777777777777777777777777654366666666666414677777777423445554555555666666666666654687777777764200466677765543569987888885555532
....................19a6cbaaaaabbfac96a866788888895167777777777777777777777766555543466666666666423466665556653245555423455555556666666665654577777554333211458a97666665434677888855555521
....................3b6cbaaaaabcdc6b86a66678887779515775566677777777777777655424434455556666665324455544555553124555640133335555566666665555536675554444443256bba76666666654225888666555501
..................205accaaaabbcbaa48746667788877785401455566666666666465555633345455555556666432222222224544300344454334320124555555555555555255554455555444246a9876666666665514887666654311
..................06accabbbccb9888359666677886666664431455666655555555435533435555555555555543354334443233222033344412366532333455555555555332555566655556543214a9986666666666503776555553112
.................048bcbbbbb99888853677667788666665554223333333222333343210113555555555555554333544555541222212223303344666654322344555554421114416666655555555535898776665555555535666555412201
................0479aaa88888888874677668787665554222222233333333333322222101455555555554442222455555553012211222110..024456665311001222332111013256666666555455522597666655555555544576554212111
...............127998888888888866667756775555422233333333344444444444302112355555555553321211455555552001..1122211......32111131121111122010110112333456665555555224866666555555555544755532321122
...............15977888888888877666767755553221223333333344444566533112100234444444442333223355555542201................................11011224033234325666656668746876666555555555547655422433311
...............18777888a88887786665665555432222234444344334555664432101110222201211211032342555554334....................................1111234131201232155666655765687666665555555555755533244421
...............187777788a778777665765554332222334444444443445564332011224444410121..3221032355533334......................................1113554443344442244666744646676666665555555556655422244401
...............1577678888987776656865533332223335444444443356644333333355544310.......4211234432233........................................013455444322344234667667543534666666555555555755530134421
..............115676888898777765687654344322233554444444433564423344445443222..........3000111111...........................................00143244444434542266786455563245666655555555765420134440
............1110565677777777765687654344432223554444444443223424344454300...............41111110...............................................013233323023452247899999983777766655555555642112444511
...........023146556666777777557765434443223355444444444422332243444441....................213....................................................22222..123342247778888a7466666655555555653234445530
..........11432665666667777755785543444432335654444444444223224455432.....................................................................................2223343366778887366666665555555664524444532
..........1465356666666777775577552344434455654444455544313535455442.......................................................................................1332344447888886266666655555555564214444421
..........166545666666777787556652344434467774433455554412444455565..........................................................................................32323344788888456666665555555555113444431
.........1366525666667777897566523344345677954434555554334444555..............................................................................................03434334788887266666654355555452124445213
.........146772656677777788566542334435577954424455555324453445.................................................................................................033333378888556666642145555543123334411
........1246784257777777789655422334346669654224555654234532345..................................................................................................0023343778863666663223555554412243330
........144778916677677778855532333435779654324555665334553035.....................................................................................................021332467714466611033555553201442311
.......1153889b3356867778a655422333335786553335556663334430..........................................................................................................22340345131351122234455531224413101
......00553989a8157667779a65532233333686553435556666324433.............................................................................................................3469998842111233324555411033231211
......0565388a9c63746778b855522233324665553335566664234321..............................................................................................................4a999a986113333323455512123311411
.....146654779aba7566778b755422223335755534345666663334223..............................................................................................................3bccb778862333444335552221212254
....1566542889aae913678a965532222325655533345566664234432...............................................................................................................38ac97778743344454345521103223531
...10456430777ada632278b86553222233555533335566666322321................................................................................................................257b977777634445555344422221345422
...05776333797dc767526aa6555532234555532334556666421221.................................................................................................................1659a777777434555553444434211554233
"""

# The legs' feet, as the ground maps of SURFACE and DESERTRUN paint them under every arch (the same two paintings each
# time, in the same ramp; taken from the maps as exported, export/maps: the map's pixel (x, y) is the picture's column
# x - 480, row y - 1 at SURFACE's first long arch). The sprites end at the picture's row 55; the maps go on from there:
# the left foot from column -14 on, the right one from column 168 (under 281 and 282, so it comes with the right leg
# to either joint). Each text's first line is row 56.
FOOT_LEFT = (-14, 56, """
...............01599988536aa856577853555555444444422444355666663112
..............10467788865787555579db1055554444444214444356666650002
............1000467777864975555689dea11454444431132344435666661000
...........0122346777797585555568a96bb4433444101233444345666620000
...........23543567767966755554788546a7334200000044444356665400001
..........346633567667a767554459654458753212010102234435665320000
..........2675325676669655434376554466553302200012111221220000000
..........288641676556964333365554456655442431234554424563420000
.........2255331676556962333475555555655442542134544435455421103
.........1444320665556952234754555555554432962224544224555301113
.........2444221665566952246744545555554424853314444334555201124
.........244321165556693226654445555555442574330444423455400223
........2233320155566692235744345555454434564423444324455304323
........1133220255566682345742345555454424664413443224455003323
........1122210355566682355621345555454324644304433224553023323
........0011100455566682356610235535444125544113333324551034323
.......00111000555566682456520025534433245544003333324550034433
.......1011100355556676355631001443433235544401333332553023443
......11001100355556674455620000433410256444301333332553123443
......200011025555566634666000102333003554433013333325420334433
......0000111555555666456650011102101235543330234333222023344433
.....30001375555555666556610012200001345533330234333220123443333
.....20001894555555576556500122320112444332320134332210133433333
....310005ca4555555567556100124331013445322100234332310232333333
....300037b84555555547654000243332103465321000244332310223333333
....310254984555555555666100233331013554320010233332220123333333
....312534975454555555676500233320024544300000233322320023336333
...3235334875444555555687500233200244544201102233323312023334333
..3226433577653255555567865023210034455320110223332331201333333
.33355321276664245555557775001000044453320111232332222202333333
.33144333476664225555567772000001244453211211242112222202333333
.32133333477665225555567742000002444555311211231122222202333333
.31023333467665325555677731000002445555302211332222222203333333
.3102333326666632555566853100001344555430011233222222200333333
.3102333305666633555667752300012345555430211234222222200333333
.3002333304466634555678323300002344554430201234222222200333333
3302233331646663455677823330000234445444011223322222220023332
.302233330646663555878323320000233333344022222322222220023311
.313233330546664555788233320000233332210032223332222221012303
.323233331046665556682233300002231100000332233332222222020123
..123223310366655576422333100121121011132232333322222331100
....2313311266665754223332100200232022201333344422222331000
.....200330356667a42233332000221111001023235444442222333200
.....300120046666311333332000000000130232244333333223333333
.....30000004566320112333100000000000233444433333333333333
.....3003100556200002333200010000000122333332222332333
.....21231301200101332201000100020122221001213301123
.....6254220000000000000200121200013333222......13
.....765..4413311..................43223
.....666
......5
""")
FOOT_RIGHT = (168, 56, """
06358877777643556666433445443025342
063378677776435666665314454112255331
057348666677455666665413352034344423
1088457766674556666663000245444444231
.178765567663466666532213355444443332
.178875255774545555456631224444444332
.057888403234346666666653213444444423
.007889843432455666666664112344444423
..07889877775455666666665312234444422
..058888777754556666666665101234444324
..215888777764455666666666322224334433
...34888777764355666666666421202323423
...13788777775355566666766420001224331
....0888777776345566666654440013333231
....07887777763454467665444100333433133
....07877777752334446655444112333433044
....06777677651333446755443202333443024
....04777776640333444765431220333443304
....13776766640333344465511320133443301
....03777766630233344445512341123444311
....045766666202333444455323420323443304
....0457666663033334444453234401234433034
....0256666664033333444443234420234443014
....1146666664033333334444223430233443124
....0245666663033333333333323440233443114
....1265666663123333333333322441133444204
....1155666643013333333333332341033444304
...32125566612023333333333332244033444303
...314045665.1013333333333333234033444303
....56434655.1113333333333333223023444323
....66765545.12233333333333333220133433333
....7777665...3333333333333333320253333333
....677777.....333333333333333330133333333
....567775......3333333333333333013333333
....447763.......33333333333333311333333
.....2454..........3333333333333202333
...................333333333333330122
....................33333333333330122
....................33333333333310
.....................3333333333310
.....................3333333333322
......................33333333333
....................240333333333
......................201222333
......................0
......................444434
""")


# --- Layout ---------------------------------------------------------------------------------------------------------
# The pieces: model, sprite, its sprite's top left pixel in the picture (column, row) and, where the right leg's
# sprites overlap, the part of it the piece keeps (columns c0-c1, rows r0-r1, ends exclusive).
PIECES = [
    ("rock_arch_198", 198, (0, 28), None),
    ("rock_arch_162", 162, (24, 0), None), ("rock_arch_200", 200, (24, 28), None),
    ("rock_arch_164", 164, (48, 0), None), ("rock_arch_202", 202, (48, 28), None),
    ("rock_arch_166", 166, (72, 0), None), ("rock_arch_204", 204, (72, 28), None),
    ("rock_arch_168", 168, (96, 0), None), ("rock_arch_206", 206, (96, 28), None),
    ("rock_arch_170", 170, (120, 0), None), ("rock_arch_208", 208, (120, 28), None),
    ("rock_arch_241", 241, (144, 0), None), ("rock_arch_279", 279, (144, 28), None),
    ("rock_arch_262", 262, (168, 14), (168, 192, 14, 28)),
    ("rock_arch_281", 281, (168, 28), (168, 186, 28, 56)),
    ("rock_arch_282", 282, (180, 28), (186, 204, 28, 56)),
]
# The nub: its 12 x 14 cell's top left pixel in the picture, where DESERTRUN puts it (6 right of 198's x and 22 above
# its y: a 1x1 sprite is drawn at (x, y), a 2x2 one at (x - 6, y - 7)).
TIP = ("desert_rock_tip", 180, (12, 13))
JOINTS = (72.0, 144.0)      # where the right leg joins the span: after 164/202 (short) or after 170/208 (long)


FAR = 1000.0
# The pieces that take the feet with them: their boxes go on below the sprites (and, for the outermost two, sideways)
# as far as the feet reach. (279 does not: the right foot lies under 281 and 282 alone.)
FEET = {"rock_arch_198": (-FAR, None), "rock_arch_200": (None, None), "rock_arch_202": (None, None),
        "rock_arch_281": (None, None), "rock_arch_282": (None, FAR)}


# Rock a piece takes from its neighbour, which always stands beside it: boxes (x0, x1, y0, y1) in the whole. 202's
# share of the left leg would be a splinter 2-6 pixels wide and 80 long: below row 48 it goes with the leg (200), and
# 202 ends as a hanging rock. 262, all of its sprite's rock left of 282, down to row 42, where 281 begins.
GIVEN = [("rock_arch_202", "rock_arch_200", (48.0, 72.0, -FAR, -20.0)),
         ("rock_arch_281", "rock_arch_262", (168.0, 186.0, -14.0, 0.0))]


def kept(piece):
    """A piece's boxes in the whole's coordinates [(x0, x1, y0, y1), ...] and its origin (its sprite's centre)."""
    name, _, (c, r), keep = piece
    c0, c1, r0, r1 = keep or (c, c + 24, r, r + 28)
    x0, x1, y0, y1 = float(c0), float(c1), 28.0 - r1, 28.0 - r0
    if name in FEET:
        left, right = FEET[name]
        x0, x1, y0 = (x0 if left is None else left), (x1 if right is None else right), -FAR
    boxes = [(x0, x1, y0, y1)]
    for giver, taker, (gx0, gx1, gy0, gy1) in GIVEN:
        if name == giver:       # (given from its top or its bottom, over its whole width)
            boxes[0] = (x0, x1, y0, gy0) if gy1 >= y1 else (x0, x1, gy1, y1)
        elif name == taker:
            boxes.append((gx0, gx1, gy0, gy1))
    return boxes, (c + 12.0, 14.0 - r)


# --- The form ---------------------------------------------------------------------------------------------------------
HC = 22.0                   # the crest of the span over the sand
HF = 10.0                   # the crest at the feet's ends (their rims are broken ledges down to the sand)
HS = 11.0                   # the opening under the span (the soffit's height)
LIP = 2.6                   # how thick the lifted rock's edges are (the lips over the opening)
SKIRT = 1.5                 # how far the grounded rock reaches under the sand
FOOT = 0.6                  # how high the grounded rock's edges stand over the sand
RHO_C = 0.3                 # where the crest lies across the band: 0 its outer edge, 1 its inner edge
K_SIDE, K_BOT = 0.7, 0.8    # rounding of the edges where the sides meet the top and the underside
FLARE = 0.4                 # the legs' rise from their feet (smoothstep ** FLARE: the feet flare into the sand)
# The arch's crest line, from the left foot's end (where the maps' painting of it ends) up the left leg, along the
# span and down the right leg to its foot's end: its height is the arch's height at the points nearest it. The legs
# reach the span's height at SPAN's vertices, outside the joints' neighbourhoods (the span is the same at both joints).
SPINE = [(15.0, -78.0), (17.0, -70.0), (18.5, -58.0), (22.0, -43.0),
         (28.5, -30.0), (32.5, -22.0), (37.5, -14.0), (43.0, -6.0), (49.5, 2.0), (56.0, 8.5), (63.0, 12.5),
         (72.0, 13.5), (144.0, 13.5), (152.0, 12.5), (159.0, 8.5), (166.0, 1.5), (172.5, -6.5), (178.5, -14.5),
         (183.0, -22.0), (185.5, -30.0),
         (189.0, -43.0), (191.0, -58.0), (193.0, -68.0), (193.0, -74.0)]
SPAN = (10, 13)
# The opening under the arch, seen from above: inside it the rock's underside rises from the spring lines (along the
# legs' inner feet, then straight on under the span, 12 pixels short of either joint) to the soffit, SPRING pixels in,
# so that the soffit is level round both joints.
VOID = [(56.5, -40.0), (58.5, -24.0), (61.5, -20.0), (61.0, -15.0), (60.0, -12.0), (60.0, 40.0), (156.0, 40.0),
        (156.0, -12.0), (156.5, -13.0), (158.0, -16.0), (164.0, -21.0), (167.0, -24.0), (167.5, -40.0)]
SPRING = 6.0
# The slabs the rock is broken into (2026-12-22), as the upscaled sprites and the maps' feet paint them: flat faces
# along the span and down the legs, dark cracks between them, some standing proud of their neighbours. Each is
# (column, row) of its middle in the picture, half its length and width (pixels), the direction of its length (degrees,
# counterclockwise from the picture's right) and how far it stands over (or under) the arch's form. A point belongs to
# the slab it is nearest to, measured in their lengths and widths. JOINT_SLABS lie round both joints alike (columns
# from the joint), so that the right leg meets either.
JOINT_SLABS = [
    (0, 6, 14, 5.5, -4, 1.0), (-1, 17, 13, 5.0, 3, 0.2), (3, 27, 9, 4.6, 8, 1.2), (-6, 32, 6, 3.0, 14, -1.6),
]
SLABS = [
    # the left leg from its foot's side up to the span: the outer edge, then the ribs
    (8, 52, 9, 4.0, 58, -1.8), (17, 43, 14, 3.6, 62, 1.6), (22, 30, 7, 3.0, 50, -1.4), (22.5, 50, 8, 2.4, 68, -2.0),
    (30, 27, 7, 4.6, 48, 2.2), (31, 19, 9, 2.6, 42, -1.4), (29, 45, 14, 3.2, 66, 1.8), (36, 36, 9, 2.2, 58, -2.2),
    (40, 21, 12, 3.6, 46, 1.2), (42, 11, 8, 2.8, 26, -0.4), (36.5, 49, 11, 2.8, 70, -2.0), (43, 38, 14, 3.4, 58, 0.8),
    (49, 26, 9, 2.8, 46, -1.6), (48, 48, 9, 3.4, 66, 1.4), (55, 11, 14, 3.4, 36, 2.2),
    (57, 22, 6, 3.6, 24, -0.6), (56, 35, 13, 3.0, 40, 1.0), (57, 46, 9, 2.8, 56, -1.2),
    # the span between the joints
    (90, 8, 7, 5.0, -3, -0.9), (91, 19, 8, 4.4, -10, 1.5), (85, 29, 5, 4.6, 30, -0.9), (92, 34, 7, 4.0, 48, 1.0),
    (82, 37, 5, 2.8, 25, -1.4), (107, 7.5, 13, 3.6, 2, 1.2), (107, 16, 13, 4.2, 1, -0.7),
    (106, 25.5, 9, 3.8, 6, 1.4), (104, 34, 8, 3.0, 24, -1.0), (118, 31, 6, 3.6, 10, 0.4), (123, 14, 12, 3.6, 50, 2.3),
    (124, 26, 5, 4.0, 14, -1.4), (127, 33.5, 6, 2.8, 0, 0.9),
    # the right leg down to its foot
    (159, 6, 5, 3.4, -36, -1.4), (160, 15, 10, 5.4, -32, 1.5), (157, 26, 9, 3.6, -36, -1.2),
    (158, 35, 10, 3.2, -26, 1.2), (163, 43, 9, 2.8, -46, -1.0), (171, 13, 8, 3.2, -48, -1.4),
    (175, 23, 13, 3.4, -55, 2.3), (170, 34, 10, 3.6, -56, -0.7), (181, 35, 14, 4.2, -60, 0.8),
    (182, 21, 9, 2.4, -52, -1.0),
    (190, 34, 12, 2.6, -60, -1.6), (174, 45, 8, 3.2, -66, 1.2), (183, 50, 9, 4.0, -70, -0.4),
    (191, 47, 13, 2.8, -66, 1.4), (198, 45, 12, 2.4, -64, -1.2), (173, 54.5, 5, 4.4, -80, 2.4),
    (199, 57, 8, 2.6, -72, 0.6),
    # the left foot
    (2, 76, 21, 5.2, 80, 2.4), (-7, 82, 16, 3.6, 66, -1.4), (-1, 61, 9, 2.8, 62, -1.4), (13, 64, 12, 3.2, 58, 1.2),
    (12, 82, 10, 3.6, 78, -2.4), (21, 74, 16, 3.8, 78, 0.6), (28, 65, 10, 2.8, 68, 1.6),
    (36, 58, 8, 3.0, -4, 0.6), (33, 78, 15, 3.2, 88, -1.2), (27, 88, 10, 3.0, 82, -0.6),
    (41, 80, 16, 4.0, 90, 1.5), (47, 64, 10, 3.0, 84, -1.0),
    (8, 98, 9, 3.8, 72, -0.6), (18, 98, 9, 3.6, 85, 1.0), (-4, 100, 8, 3.4, 78, 0.5), (32, 98, 7, 3.6, 92, 0.4),
    # the right foot
    (172.5, 68, 14, 4.2, 95, 1.8), (181, 62, 8, 3.6, 110, -0.8), (186, 78, 19, 5.6, 98, 1.0),
    (172.5, 86, 7, 3.8, 85, 1.0),
    (179, 84, 9, 2.6, 100, -2.2), (194, 66, 14, 2.8, 106, -1.2), (199, 74, 14, 2.6, 103, 1.0),
    (205, 78, 10, 2.8, 96, -1.0), (196, 89, 9, 3.2, 95, -0.7), (187, 98, 6, 4.4, 88, -0.4),
]
SLAB_WARP = (0.9, 8.0, 0.22, 2.0)  # how much the slabs' borders waver: two noises (amplitude, scale in pixels)
SLAB_FLAT = 0.9             # how flat the slabs are: 0 the arch's form, 1 planes
SLAB_TILT = 0.13            # each slab's own tilt (rise over run, at most, either way)
SLAB_LIFT = 1.0             # their lifts' measure
CRACK = (2.2, 0.75, 0.15)   # the cracks between them: depth, half their width, the shallowest's share of the depth
# The slabs broken once more, by smaller cells along them (length, width): their own lifts (at most) and cracks (depth).
CHIPS = (8.0, 3.6, 0.4, 0.3)
# The rock's rims: broken ledges, a riser and a tread each (their height and depth in pixels; how much they waver).
LEDGE = (5.6, 4.0, 1.6)
TEETH = (5.0, 5.0, 5.0)     # rock hanging from the span's lip: how far at most, how wide, how far in from the lip
# Weathering: smooth noise (amplitude, scale in pixels), sandstone's bedding as grooves round the walls (depth,
# spacing).
NOISE = ((0.16, 2.6), (0.08, 1.2))
STRATA = (0.45, 3.0)
OUTLINE = (3.0, 2)          # the pixel art's dark outline: shades below this within so many pixels of the rock's edge
DARK_KEEP = 0.8             # the share of the sprite's darkening (below shade 9.5) the colours keep (the light adds)
# The colours: a slab's own shade (the sprite's mean over it) and the sprite's under each face, mixed; the cracks
# darker, the slabs' edges towards the sun paler (shades).
SLAB_TONE = 0.7
SLAB_DARKEST = 5.8          # (no slab's own shade darker than this: only the cracks are)
CRACK_DARK = 5.5
EDGE_LIGHT = 2.0
PALE = 11.0                 # shades over this are pressed together (the sprite's e and f are white in the game's light)
LIGHTER = 1.2               # all of it paler (the game's light is dimmer than the sprite's)
DARKEST = 3                 # the darkest shade the rock takes
DITHER = 0.15               # noise on the shades before they are rounded to the palette's
BANDS = 0.35                # the bedding's colour: the layers a shade lighter between the grooves

# --- The grid the solid is sampled on -------------------------------------------------------------------------------
H = 0.4
X0, NX = -19.2, 588         # 72 and 144 are grid points (i = 228 and 408); the feet reach columns -14 and 210
Y0, NY = -84.0, 286         # (the left foot's end is at row 107, y = -80)
Z0, NZ = -2.0, 76
XS = X0 + H * np.arange(NX)
YS = Y0 + H * np.arange(NY)
ZS = Z0 + H * np.arange(NZ)
I72 = int(round((JOINTS[0] - X0) / H))
SHIFT = int(round((JOINTS[1] - JOINTS[0]) / H))
LOCK = (4.8, 10.0)          # the joints' neighbourhoods made the same: wholly within the first, blended to the second


# --- Numbers ----------------------------------------------------------------------------------------------------------

def smoothstep(e0, e1, x):
    t = np.clip((np.asarray(x, dtype=np.float64) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smax(a, b, k):
    """A smooth maximum (rounds the edge where two surfaces of a solid meet, k pixels wide)."""
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0.0, 1.0)
    return b + (a - b) * h + k * h * (1.0 - h)


def art(text, width):
    rows = text.strip("\n").split("\n")
    out = np.full((len(rows), width), np.nan)
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch != ".":
                out[r, c] = int(ch, 16)
    return out


def fill_outside(a, steps=16):
    """The pixels without a value take their neighbours' (step by step outwards): shades to sample near edges."""
    a = a.copy()
    for _ in range(steps):
        known = ~np.isnan(a)
        if known.all():
            break
        v = np.pad(np.where(known, a, 0.0), 1)
        kn = np.pad(known.astype(np.float64), 1)
        acc = v[:-2, 1:-1] + v[2:, 1:-1] + v[1:-1, :-2] + v[1:-1, 2:]
        cnt = kn[:-2, 1:-1] + kn[2:, 1:-1] + kn[1:-1, :-2] + kn[1:-1, 2:]
        new = ~known & (cnt > 0)
        a[new] = acc[new] / cnt[new]
    a[np.isnan(a)] = 8.0
    return a


CLOSE = 5
COL0 = 20                   # the picture with the feet: its columns left of the sprites' column 0
ROWS, COLS = 112, 204 + 2 * COL0


def picture():
    """The arch's shades with its feet (ROWS x COLS, NaN where there is no rock): the sprites' column c is column
    c + COL0. Rows 0-55 are the sprites', from 56 on the feet as the maps paint them."""
    pic = np.full((ROWS, COLS), np.nan)
    pic[:56, COL0:COL0 + 204] = art(ARCH, 204)
    for col, row, text in (FOOT_LEFT, FOOT_RIGHT):
        lines = text.strip("\n").split("\n")
        foot = art(text, max(len(line) for line in lines))
        pic[row:row + foot.shape[0], COL0 + col:COL0 + col + foot.shape[1]] = foot
    # The clefts the maps paint into the feet (the right one's is 4-8 pixels wide and cut it in two) are rock too: the
    # feet's outline closed, CLOSE pixels.
    rock = ~np.isnan(pic)
    rr, cc = np.nonzero(np.hypot(*np.mgrid[-CLOSE:CLOSE + 1, -CLOSE:CLOSE + 1]) <= CLOSE + 0.3)

    def spread(m):
        p = np.pad(m, CLOSE)
        return np.any([p[r:r + m.shape[0], c:c + m.shape[1]] for r, c in zip(rr, cc)], axis=0)
    closed = ~spread(~spread(rock)) & ~rock
    closed[:58] = False
    pic[closed] = fill_outside(pic)[closed]
    return pic


def no_outline(pic):
    """The picture without the pixel art's dark outline: the rock's pixels darker than OUTLINE[0] within OUTLINE[1]
    pixels of its edge take the mean of the rock near them (two pixels round) that is not such an outline. (On the
    model the outline was a row of black blots along the rims.)"""
    rock = ~np.isnan(pic)
    core = rock.copy()
    for _ in range(OUTLINE[1]):
        p = np.pad(core, 1)
        core = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    line = rock & ~core & (np.nan_to_num(pic, nan=99.0) < OUTLINE[0])
    out = pic.copy()
    for _ in range(3):
        good = rock & ~line
        v = np.pad(np.where(good, out, 0.0), 2)
        g = np.pad(good.astype(np.float64), 2)
        acc, cnt = np.zeros(pic.shape), np.zeros(pic.shape)
        for dr in range(5):
            for dc in range(5):
                acc += v[dr:dr + pic.shape[0], dc:dc + pic.shape[1]]
                cnt += g[dr:dr + pic.shape[0], dc:dc + pic.shape[1]]
        new = line & (cnt > 0)
        out[new] = acc[new] / cnt[new]
        line = line & ~new
    return out


def sample(a, x, y, pad=0.0):
    """Bilinear sample of the picture's array a[row, column] (values at the pixels' centres) at whole coordinates."""
    rows, cols = a.shape
    u, v = x - 0.5 + COL0, 27.5 - y
    c0, r0 = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - c0, v - r0

    def at(r, c):
        ok = (r >= 0) & (r < rows) & (c >= 0) & (c < cols)
        return np.where(ok, a[np.clip(r, 0, rows - 1), np.clip(c, 0, cols - 1)], pad)
    return ((1 - fu) * (1 - fv) * at(r0, c0) + fu * (1 - fv) * at(r0, c0 + 1) + (1 - fu) * fv * at(r0 + 1, c0) +
            fu * fv * at(r0 + 1, c0 + 1))


def blur(a, sigma):
    """A Gaussian blur (sigma in pixels) of a field on the grid's x, y."""
    s = sigma / H
    r = int(math.ceil(3 * s))
    kernel = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    kernel /= kernel.sum()
    out = a
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (r, r)
        p = np.pad(out, pad, mode="edge")
        acc = np.zeros_like(out)
        for i, w in enumerate(kernel):
            acc += w * (p[i:i + out.shape[0], :] if axis == 0 else p[:, i:i + out.shape[1]])
        out = acc
    return out


def contour(f, level=0.5):
    """Where a field on the grid's x, y crosses level: points (x, y) and, for each, the grid point beside it on the
    side below level (i, j)."""
    pts, outside = [], []
    a, b = f[:-1, :], f[1:, :]
    i, j = np.nonzero((a - level) * (b - level) < 0)
    t = (level - a[i, j]) / (b[i, j] - a[i, j])
    pts.append(np.stack([XS[i] + t * H, YS[j]], 1))
    outside.append(np.stack([np.where(a[i, j] < level, i, i + 1), j], 1))
    a, b = f[:, :-1], f[:, 1:]
    i, j = np.nonzero((a - level) * (b - level) < 0)
    t = (level - a[i, j]) / (b[i, j] - a[i, j])
    pts.append(np.stack([XS[i], YS[j] + t * H], 1))
    outside.append(np.stack([i, np.where(a[i, j] < level, j, j + 1)], 1))
    return np.concatenate(pts), np.concatenate(outside)


def nearest(px, py, pts, subsets=(), chunk=1024):
    """The distance from each point (px, py) to the nearest of pts, then to the nearest of each subset (masks)."""
    p = np.stack([px, py], 1).astype(np.float32)
    q = pts.astype(np.float32)
    out = [np.empty(len(p), np.float32) for _ in range(1 + len(subsets))]
    for s in range(0, len(p), chunk):
        d2 = ((p[s:s + chunk, None, :] - q[None, :, :]) ** 2).sum(-1)
        out[0][s:s + chunk] = d2.min(1)
        for o, m in zip(out[1:], subsets):
            o[s:s + chunk] = d2[:, m].min(1) if m.any() else 1e12
    return [np.sqrt(o) for o in out]


def polygon_sdf(px, py, poly):
    """Signed distance to a closed polygon (negative inside)."""
    d = np.full(px.shape, np.inf)
    inside = np.zeros(px.shape, bool)
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        d = np.minimum(d, np.hypot(px - x0 - t * dx, py - y0 - t * dy))
        if y0 != y1:
            inside ^= ((y0 > py) != (y1 > py)) & (px < x0 + (x1 - x0) * (py - y0) / (y1 - y0))
    return np.where(inside, -d, d)


def spine_height(px, py):
    """The arch's height at the points of its crest line nearest (px, py): the span's crest, falling down the legs."""
    pts = np.array(SPINE, float)
    seg = pts[1:] - pts[:-1]
    lengths = np.hypot(seg[:, 0], seg[:, 1])
    arc = np.concatenate([[0.0], np.cumsum(lengths)])
    best = np.full(px.shape, np.inf)
    along = np.zeros(px.shape)
    for i in range(len(seg)):
        t = np.clip(((px - pts[i, 0]) * seg[i, 0] + (py - pts[i, 1]) * seg[i, 1]) / lengths[i] ** 2, 0.0, 1.0)
        dist = np.hypot(px - pts[i, 0] - t * seg[i, 0], py - pts[i, 1] - t * seg[i, 1])
        better = dist < best
        best = np.where(better, dist, best)
        along = np.where(better, arc[i] + t * lengths[i], along)
    rise = np.minimum(along / arc[SPAN[0]], (arc[-1] - along) / (arc[-1] - arc[SPAN[1]]))
    return HF + (HC - HF) * smoothstep(0.0, 1.0, rise) ** FLARE


# Smooth gradient noise (Perlin's), vectorized.
_GRAD = np.array([[1, 1, 0], [-1, 1, 0], [1, -1, 0], [-1, -1, 0], [1, 0, 1], [-1, 0, 1], [1, 0, -1], [-1, 0, -1],
                  [0, 1, 1], [0, -1, 1], [0, 1, -1], [0, -1, -1]], np.float64)


def _hash(ix, iy, iz, seed):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 2654435761)
    h &= 0xFFFFFFFF
    h = ((h >> 16) ^ h) * 0x45D9F3B & 0xFFFFFFFF
    h = ((h >> 16) ^ h) * 0x45D9F3B & 0xFFFFFFFF
    return (h >> 16) ^ h


def noise3(x, y, z, seed=0):
    x0, y0, z0 = np.floor(x), np.floor(y), np.floor(z)
    fx, fy, fz = x - x0, y - y0, z - z0
    ix, iy, iz = x0.astype(np.int64), y0.astype(np.int64), z0.astype(np.int64)
    u, v, w = (f * f * f * (f * (f * 6 - 15) + 10) for f in (fx, fy, fz))
    total = np.zeros(x.shape)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                g = _GRAD[_hash(ix + dx, iy + dy, iz + dz, seed) % 12]
                dot = g[:, 0] * (fx - dx) + g[:, 1] * (fy - dy) + g[:, 2] * (fz - dz)
                total += (u if dx else 1 - u) * (v if dy else 1 - v) * (w if dz else 1 - w) * dot
    return total


def locked(fn, x, *args):
    """fn(x, ...) made the same round both joints: past the middle of the span (x > 108) it is fn(x - 72, ...),
    blended over 16 pixels (keeping the noise's strength)."""
    w = smoothstep(100.0, 116.0, x)
    out = np.zeros(x.shape)
    a = w < 1.0
    b = w > 0.0
    out[a] += fn(x[a], *[v[a] for v in args]) * (1.0 - w[a])
    out[b] += fn(x[b] - (JOINTS[1] - JOINTS[0]), *[v[b] for v in args]) * w[b]
    return out / np.sqrt((1.0 - w) ** 2 + w ** 2)


def lock(a):
    """The array (along x on the grid) made the same round both joints: the mean of both neighbourhoods, wholly
    within LOCK[0] of them, blended to each's own by LOCK[1]."""
    n1, n2 = int(round(LOCK[0] / H)), int(round(LOCK[1] / H))
    for kk in range(-n2, n2 + 1):
        w = 1.0 if abs(kk) <= n1 else float(smoothstep(n2, n1, abs(kk)))
        p, q = a[I72 + kk].copy(), a[I72 + SHIFT + kk].copy()
        m = 0.5 * (p + q)
        a[I72 + kk] = p + (m - p) * w
        a[I72 + SHIFT + kk] = q + (m - q) * w
    return a


# --- The solid ----------------------------------------------------------------------------------------------------------

def fields():
    """The arch's plan fields on the grid's x, y: the sides' distance, the top's and the underside's heights, the
    sprite's shades for the colours."""
    t0 = time.time()
    shade = art(ARCH, 204)
    mask = ~np.isnan(shade)
    ext_shade = picture()                                           # (with the feet)
    ext = ~np.isnan(ext_shade)
    ext_shade = no_outline(ext_shade)
    gx, gy = np.meshgrid(XS, YS, indexing="ij")
    mf = blur(sample(ext.astype(np.float64), gx, gy), 0.45)
    # The outline: its inner part faces the opening between the legs (it lies inside the crest line, closed from
    # one foot's end to the other's), the rest is its outer part.
    pts, _ = contour(mf)
    inner = polygon_sdf(pts[:, 0], pts[:, 1], SPINE) < 0.0
    d_all, d_in, d_out = nearest(gx.ravel(), gy.ravel(), pts, (inner, ~inner))
    d_all, d_in, d_out = (a.reshape(gx.shape).astype(np.float64) for a in (d_all, d_in, d_out))
    side = np.where(mf >= 0.5, -d_all, d_all)
    # The rock stays inside the pieces' boxes (none would keep what is outside them: the feet's pieces' go on
    # below the sprites, kept()).
    union = np.zeros_like(mf)
    for piece in PIECES:
        for x0, x1, y0, y1 in kept(piece)[0]:
            union[(gx >= x0) & (gx <= x1) & (gy >= y0) & (gy <= y1)] = 1.0
    union = blur(union, 0.3)
    upts, _ = contour(union)
    (du,) = nearest(gx.ravel(), gy.ravel(), upts)
    du = du.reshape(gx.shape).astype(np.float64)
    side = smax(side, np.where(union >= 0.5, -du, du), 0.8)
    # The underside: on the sand (under it) round the opening, rising inside it to the soffit.
    s = np.clip(-polygon_sdf(gx, gy, VOID) / SPRING, 0.0, 1.0)
    z_void = HS * np.sqrt(1.0 - (1.0 - s) ** 2)
    bot = z_void - SKIRT * np.clip(1.0 - z_void, 0.0, 1.0)
    # The arch's form: across the band from its outer edge up to the crest (RHO_C of the way) and down to its inner
    # edge; the legs' shoulders are steep, the span's north face steep and its south face a long slope down to the lip.
    lifted = blur(np.clip(z_void / 2.0, 0.0, 1.0), 5.0)
    rho = d_out / np.maximum(d_out + d_in, 1e-3)
    outer = rho <= RHO_C
    u = np.clip(np.where(outer, rho / RHO_C, (1.0 - rho) / (1.0 - RHO_C)), 0.0, 1.0)
    f_ground = 1.0 - (1.0 - u) ** 2.8
    f_lifted = 1.0 - (1.0 - u) ** np.where(outer, 2.6, 1.8)
    f = f_ground + (f_lifted - f_ground) * lifted
    crest = blur(spine_height(gx, gy), 1.5)
    edge = FOOT + (HS + LIP - FOOT) * lifted
    form = blur(edge + (crest - edge) * f, 1.2)
    rock = side < 0.0
    cells, border, (nx, ny), cleft = slabs(gx, gy)
    # Each slab a plane laid on the form (not on its rims, which the ledges make), tilted and lifted.
    top = form.copy()
    level = np.zeros_like(form)
    rng = np.random.default_rng(12)
    for n, spec in enumerate(slab_list()):
        own = cells == n
        inner_part = own & (side < -2.0)
        if inner_part.sum() < 40:
            inner_part = own & rock
        tilt = rng.uniform(-SLAB_TILT, SLAB_TILT, 2)
        if inner_part.sum() < 12:
            continue
        mx, my = gx[inner_part].mean(), gy[inner_part].mean()
        a = np.stack([np.ones(inner_part.sum()), gx[inner_part] - mx, gy[inner_part] - my], 1)
        (c0, c1, c2), *_ = np.linalg.lstsq(a, form[inner_part], rcond=None)
        flat = c0 + (c1 + tilt[0]) * (gx[own] - mx) + (c2 + tilt[1]) * (gy[own] - my)
        top[own] += SLAB_FLAT * np.clip(flat - form[own], -3.0, 3.0)
        level[own] = spec[5] * SLAB_LIFT
    chips, chip_border, chip_lift = small_cells(gx, gy, cells)
    top += level + CHIPS[2] * chip_lift
    top = blur(top, 0.22)
    crack = cleft * np.exp(-(border / CRACK[1]) ** 2)
    top -= CRACK[0] * crack + CHIPS[3] * np.exp(-(chip_border / 0.5) ** 2)
    # The rims: broken ledges up from the lip or the sand.
    wall = np.maximum(-side, 0.0)
    wavering = LEDGE[2] * locked(lambda a, b, c: noise3(a / 8.0, b / 8.0, c, 27), gx.ravel(), gy.ravel(),
                                 np.full(gx.size, 0.5)).reshape(gx.shape)
    # (each slab's ledges its own way up and its own height: they break off at the cracks)
    few = len(JOINT_SLABS)
    own_way = np.array([(n % few if n < 2 * few else n) * 0.618 % 1.0 for n in range(len(slab_list()))])[cells]
    own_way = blur(own_way, 0.3)
    wavering += LEDGE[1] * (own_way - 0.5)
    v = np.maximum(wall + wavering * np.clip(wall / 1.5, 0.0, 1.0), 0.0) / (LEDGE[1] * (0.85 + 0.5 * own_way))
    ledges = edge + LEDGE[0] * (np.floor(v) + smoothstep(0.0, 0.4, v - np.floor(v)) + 0.12 * (v - np.floor(v)))
    top = -smax(-top, -ledges, 0.5)
    # Never thinner than a lip over the opening, nor lower than a little over the sand.
    hang = teeth(gx, gy, d_in, z_void)
    bot = bot - hang
    top = smax(top, np.where(z_void > 0.0, z_void + LIP, 0.35), 0.6)
    print("fields: %.1f s" % (time.time() - t0))
    # The colours: the sprite's broad shading (the light it paints in) lifted towards the middle, as the game's light
    # adds it again; a slab mostly of one shade, dark cracks round it, its edges towards the sun pale.
    filled = fill_outside(ext_shade)
    s_px = blur(sample(filled, gx, gy), 0.55)
    s_px = np.where(s_px < 9.5, 9.5 + (s_px - 9.5) * DARK_KEEP, s_px)
    tone = s_px.copy()
    for n in range(len(slab_list())):
        own = (cells == n) & rock
        if own.any():
            tone[cells == n] = max(np.median(s_px[own]), SLAB_DARKEST)
    paint = LIGHTER + SLAB_TONE * tone + (1.0 - SLAB_TONE) * s_px + 0.5 * chip_lift + 0.5 * level
    sunward = np.clip((-nx + ny) / math.sqrt(2.0), 0.0, 1.0)
    paint += EDGE_LIGHT * sunward * np.exp(-((border - 1.5) / 0.8) ** 2)
    paint = np.where(paint > PALE, PALE + 0.35 * (paint - PALE), paint)
    paint -= CRACK_DARK * cleft * np.exp(-(border / 0.85) ** 2)
    return {"side": side, "top": lock(top), "bot": bot, "paint": lock(paint), "mask": mask, "shade": shade}


def slab_list():
    """All the slabs, those round the joints at both of them."""
    return [(j + c, r, *rest) for j in JOINTS for c, r, *rest in JOINT_SLABS] + SLABS


def slabs(gx, gy):
    """The slab each point of the grid lies in, how far it is from the border with the next (pixels) and the direction
    out of the slab there."""
    amp, scale, amp2, scale2 = SLAB_WARP
    flat = np.full(gx.size, 0.5)

    def waver(seed):
        return (amp * locked(lambda a, b, c: noise3(a / scale, b / scale, c, seed), gx.ravel(), gy.ravel(), flat) +
                amp2 * locked(lambda a, b, c: noise3(a / scale2, b / scale2, c, seed + 1), gx.ravel(), gy.ravel(),
                              flat)).reshape(gx.shape)
    px, py = gx + waver(61), gy + waver(71)
    best = np.full(gx.shape, np.inf)
    second = np.full(gx.shape, np.inf)
    cells = np.zeros(gx.shape, int)
    others = np.zeros(gx.shape, int)
    # (how much farther the other slabs count near a joint: from 7 to 13 pixels off it, so that no border runs straight)
    side_of = np.where(gx < 108.0, gx - JOINTS[0], gx - JOINTS[1])
    reach = 10.0 + 3.0 * np.sin(gy / 3.6 + np.where(side_of < 0.0, 0.0, 2.2))
    keep_off = 1.0 + 5.0 * smoothstep(reach + 2.5, reach - 2.5, np.abs(side_of)) * smoothstep(-14.0, -8.0, gy)
    for n, (c, r, length, width, angle, _) in enumerate(slab_list()):
        ux, uy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        dx, dy = px - c, py - (28.0 - r)
        q = np.hypot((dx * ux + dy * uy) / length, (dy * ux - dx * uy) / width)
        if n >= 2 * len(JOINT_SLABS):   # (kept off the joints, whose neighbourhoods are the joint slabs' alone)
            q = q * keep_off
        nearer = q < best
        others = np.where(nearer, cells, np.where(q < second, n, others))
        second = np.where(nearer, best, np.minimum(second, q))
        cells = np.where(nearer, n, cells)
        best = np.where(nearer, q, best)
    gap = second - best
    sx, sy = np.gradient(blur(gap, 0.4), H)
    steep = np.maximum(np.hypot(sx, sy), 0.03)
    # Some of the borders are deep clefts, some hardly a line (each pair of slabs its own; the joints' alike at both).
    twice = 2 * len(JOINT_SLABS)
    a, b = (np.where(m < twice, m % len(JOINT_SLABS), m).astype(np.int64) for m in (cells, others))
    h = _hash(np.minimum(a, b), np.maximum(a, b), np.zeros_like(a), 3)
    cleft = CRACK[2] + (1.0 - CRACK[2]) * smoothstep(0.15, 0.75, (h % 1009) / 1009.0)
    for joint in JOINTS:
        near = (np.abs(gx - joint) < LOCK[0]) & ((cells >= twice) | (others >= twice)) & (gy < 28.0) & (gy > -8.0)
        if near.any():
            print("slabs of one joint alone near x %.0f: %s" % (joint, sorted(set(cells[near]) | set(others[near]))))
    return cells, np.minimum(gap / steep, 9.0), (-sx / steep, -sy / steep), blur(cleft, 0.8)


def small_cells(gx, gy, cells):
    """The slabs broken into smaller cells along them: a cell's number at each point, the distance to its border and
    its own lift (-1 to 1): the nearest of points strewn about a lattice that lies along each slab."""
    length, width = CHIPS[:2]
    number = np.zeros(gx.shape, int)
    border = np.full(gx.shape, 9.0)
    lift = np.zeros(gx.shape)
    for n, (c, r, _, _, angle, _) in enumerate(slab_list()):
        own = cells == n
        if not own.any():
            continue
        # (the joints' slabs alike at both)
        seed = n % len(JOINT_SLABS) if n < 2 * len(JOINT_SLABS) else n
        ux, uy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        dx, dy = gx[own] - c, gy[own] - (28.0 - r)
        a, b = (dx * ux + dy * uy) / length, (dy * ux - dx * uy) / width
        ia, ib = np.floor(a).astype(np.int64), np.floor(b).astype(np.int64)
        d1, d2 = np.full(a.shape, np.inf), np.full(a.shape, np.inf)
        who = np.zeros(a.shape, np.int64)
        for da in (-1, 0, 1):
            for db in (-1, 0, 1):
                h = _hash(ia + da, ib + db, np.full(a.shape, seed), 5)
                q = np.hypot(ia + da + (h % 997) / 997.0 - a, ib + db + (h // 997 % 991) / 991.0 - b)
                near = q < d1
                d2 = np.where(near, d1, np.minimum(d2, q))
                who = np.where(near, h, who)
                d1 = np.where(near, q, d1)
        number[own] = who % 100003
        border[own] = (d2 - d1) * 0.5 * width
        lift[own] = (who // 7 % 1009) / 504.5 - 1.0
    return number, border, lift


def teeth(gx, gy, d_in, z_void):
    """How far the rock hangs under the span's soffit: broken teeth along the lip over the opening, of different lengths
    (none by the spring lines, none far in)."""
    reach, wide, deep = TEETH
    x = gx.ravel()
    n = locked(lambda a, b, c: noise3(a / wide, b / (3.0 * wide), c, 83), x, gy.ravel(), np.full(x.size, 0.5))
    n = smoothstep(-0.08, 0.32, n).reshape(gx.shape)
    near = np.clip(1.0 - np.abs(d_in - 0.35 * deep) / deep, 0.0, 1.0)
    return reach * n * smoothstep(0.0, 0.6, near) * smoothstep(0.55 * HS, HS, z_void)


def strata_warp(x, y):
    """How far the bedding's layers waver up and down (pixels) at x, y."""
    return 0.8 * locked(lambda a, b, c: noise3(a / 11.0, b / 11.0, c, 5), x, y, np.full(np.shape(x), 0.37))


def solid(fl):
    """The arch's signed distance on the grid (negative inside), weathered, the same round both joints."""
    t0 = time.time()
    z = ZS.astype(np.float32)[None, None, :]
    d = smax(fl["side"].astype(np.float32)[:, :, None], z - fl["top"].astype(np.float32)[:, :, None], K_SIDE)
    d = smax(d, fl["bot"].astype(np.float32)[:, :, None] - z, K_BOT).astype(np.float32)
    gz = np.gradient(d, H, axis=2)
    i, j, kz = np.nonzero(np.abs(d) < 2.0)
    x, y, zz = XS[i], YS[j], ZS[kz]
    detail = np.zeros(len(i))
    for n, (amp, scale) in enumerate(NOISE):
        detail += amp * locked(lambda a, b, c, n=n, scale=scale: noise3(a / scale, b / scale, c / scale, 11 + n),
                               x, y, zz)
    # The bedding: grooves at heights wavering a little, round the steep walls (not on the tops, not underground).
    wall = np.clip(1.0 - 1.3 * np.abs(gz[i, j, kz]), 0.0, 1.0) * np.clip(zz / 0.8, 0.0, 1.0)
    detail *= np.clip((zz - 0.1) / 0.8, 0.0, 1.0)  # (none under the sand)
    phase = (zz + strata_warp(x, y)) / STRATA[1] - 0.32   # under each layer's lip
    depth = STRATA[0] * (0.6 + 0.8 * np.clip(locked(lambda a, b, c: noise3(a / 6.0, b / 6.0, c / 6.0, 9), x, y, zz)
                                             + 0.5, 0.0, 1.0))
    detail += depth * wall * np.exp(-((phase - np.round(phase)) / 0.2) ** 2)
    d[i, j, kz] += detail.astype(np.float32)
    # Smoothed a little (no features finer than the grid, which the surface would pinch at).
    for axis in range(3):
        p = np.pad(d, [(1, 1) if ax == axis else (0, 0) for ax in range(3)], mode="edge")
        d = 0.25 * np.take(p, range(0, d.shape[axis]), axis=axis) + 0.5 * d + \
            0.25 * np.take(p, range(2, d.shape[axis] + 2), axis=axis)
    d = d.astype(np.float32)
    lock(d)
    print("solid: %.1f s, %d points weathered" % (time.time() - t0, len(i)))
    return d


def surface_nets(f, origin, h):
    """The surface where f (on a grid h apart from origin) crosses 0, as quads: a vertex in each cell the surface
    passes (the mean of where it crosses the cell's edges), a quad round each grid edge it crosses. Faces outward."""
    inside = f < 0
    nx, ny, nz = f.shape
    count = np.zeros((nx - 1, ny - 1, nz - 1), np.float32)
    acc = np.zeros((nx - 1, ny - 1, nz - 1, 3), np.float32)
    crossings = []
    for axis in range(3):
        a = np.take(f, range(f.shape[axis] - 1), axis=axis)
        b = np.take(f, range(1, f.shape[axis]), axis=axis)
        cross = np.take(inside, range(f.shape[axis] - 1), axis=axis) != np.take(inside, range(1, f.shape[axis]), axis=axis)
        t = np.where(cross, a / np.where(cross, a - b, 1.0), 0.0).astype(np.float32)
        c = cross.astype(np.float32)
        others = [ax for ax in range(3) if ax != axis]
        for d1 in (0, 1):
            for d2 in (0, 1):
                sl = [slice(None)] * 3
                sl[others[0]] = slice(d1, d1 + (nx, ny, nz)[others[0]] - 1)
                sl[others[1]] = slice(d2, d2 + (nx, ny, nz)[others[1]] - 1)
                sl = tuple(sl)
                count += c[sl]
                acc[..., axis] += t[sl]
                acc[..., others[0]] += c[sl] * d1
                acc[..., others[1]] += c[sl] * d2
        crossings.append(cross)
    active = count > 0
    cells = np.argwhere(active)
    verts = (cells + acc[active] / count[active][:, None]) * h + np.asarray(origin)
    vid = np.full(count.shape, -1, np.int64)
    vid[active] = np.arange(len(cells))
    quads = []
    for axis, cross in enumerate(crossings):
        sl = [slice(None)] * 3
        others = [ax for ax in range(3) if ax != axis]
        for ax in others:
            sl[ax] = slice(1, (nx, ny, nz)[ax] - 1)
        idx = np.argwhere(cross[tuple(sl)])
        for ax in others:
            idx[:, ax] += 1
        i, j, kk = idx[:, 0], idx[:, 1], idx[:, 2]
        if axis == 0:
            q = np.stack([vid[i, j - 1, kk - 1], vid[i, j, kk - 1], vid[i, j, kk], vid[i, j - 1, kk]], 1)
            flip = ~inside[i, j, kk]
        elif axis == 1:
            q = np.stack([vid[i - 1, j, kk - 1], vid[i, j, kk - 1], vid[i, j, kk], vid[i - 1, j, kk]], 1)
            flip = inside[i, j, kk]
        else:
            q = np.stack([vid[i - 1, j - 1, kk], vid[i, j - 1, kk], vid[i, j, kk], vid[i - 1, j, kk]], 1)
            flip = ~inside[i, j, kk]
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    return verts, np.concatenate(quads)


def mesh_object(name, verts, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts.tolist(), [], faces.tolist())
    mesh.validate()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def finish_whole(obj, smooth=1):
    """Triangulates the surface nets' quads, smooths away their steps, shades smooth."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    # (split the same way everywhere, not by their shape: the two joints' neighbourhoods, the same but 72 pixels apart,
    # must be triangulated alike to the last bit)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="FIXED")
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    obj.data.update()
    return obj


# --- Colours ----------------------------------------------------------------------------------------------------------

def materials():
    return {i: k.material("arch_rock", palette=i, metallic=0.0, roughness=0.86) for i in range(0x10, 0x20)}


CAP = 0x16                  # the cuts between the pieces (inside the rock where the pieces meet): their middle shade


def cap_shades(centres, normals, boxes):
    """The broken cuts' palette indices: paler where they stand out and face up, dark in the hollows."""
    x, y, z = centres.T
    planes = [(x, b) for box in boxes for b in box[:2]] + [(y, b) for box in boxes for b in box[2:]]
    back = np.min([np.abs(c - b) for c, b in planes if abs(b) < FAR], axis=0)
    s = (CAP - 0x10) + 2.4 - 1.1 * back + 2.0 * np.clip(normals[:, 2], -0.6, 1.0)
    s += 0.8 * noise3(x / 1.7, y / 1.7, z / 1.7, 43)
    return 0x10 + np.clip(np.round(s), DARKEST, 11).astype(int)


def sample_grid(a, x, y):
    """Bilinear sample of a field on the grid's x, y."""
    u = np.clip((x - X0) / H, 0.0, NX - 1.001)
    v = np.clip((y - Y0) / H, 0.0, NY - 1.001)
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - i, v - j
    return (a[i, j] * (1 - fu) * (1 - fv) + a[i + 1, j] * fu * (1 - fv) + a[i, j + 1] * (1 - fu) * fv +
            a[i + 1, j + 1] * fu * fv)


def face_data(obj):
    mesh = obj.data
    n = len(mesh.polygons)
    centres = np.empty(3 * n)
    normals = np.empty(3 * n)
    mesh.polygons.foreach_get("center", centres)
    mesh.polygons.foreach_get("normal", normals)
    return centres.reshape(n, 3), normals.reshape(n, 3)


def shades(centres, normals, field, s=None):
    """Each face's palette index: the colours' shade under it (from field, or s), the undersides dark, grained a
    little and banded with the bedding's layers."""
    if s is None:
        s = sample_grid(field, centres[:, 0], centres[:, 1])
    s = np.where(normals[:, 2] < -0.3, np.minimum(s, DARKEST + 0.2), s)
    # The shades' borders broken up a little (the grain of the stone), the same round both joints.
    x, y, z = centres[:, 0], centres[:, 1], centres[:, 2]
    s = s + DITHER * locked(lambda a, b, c: noise3(a / 1.3, b / 1.3, c / 1.3, 41), x, y, z)
    s = s - BANDS * np.cos(2.0 * math.pi * (z + strata_warp(x, y)) / STRATA[1]) * (z > 0.3)
    return 0x10 + np.clip(np.round(s), DARKEST, 14).astype(int)


def assign(obj, indices, mats):
    """Gives the faces the palette materials of their indices (only the materials used)."""
    mesh = obj.data
    used = sorted(set(indices.tolist()))
    mesh.materials.clear()
    for u in used:
        mesh.materials.append(mats[u])
    slot = {u: s for s, u in enumerate(used)}
    mesh.polygons.foreach_set("material_index", [slot[u] for u in indices.tolist()])
    mesh.update()


# --- Pieces -----------------------------------------------------------------------------------------------------------

def cut_piece(whole, boxes, name):
    """The part of the whole inside the boxes [(x0, x1, y0, y1), ...], open at its cuts. Returns the object and the
    indices of its vertices on the cuts (none where two boxes of a piece meet: there it is one rock)."""
    parts = []
    for x0, x1, y0, y1 in boxes:
        bm = bmesh.new()
        bm.from_mesh(whole.data)
        for co, no in (((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, -1, 0)),
                       ((0, y1, 0), (0, 1, 0))):
            if bm.faces:
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=co,
                                       plane_no=no, clear_outer=True)
        # (the other boxes' planes scored into this one, so that their edges meet vertex to vertex)
        for ox0, ox1, oy0, oy1 in boxes:
            for co, no in (((ox0, 0, 0), (1, 0, 0)), ((ox1, 0, 0), (1, 0, 0)), ((0, oy0, 0), (0, 1, 0)),
                           ((0, oy1, 0), (0, 1, 0))):
                if bm.faces and len(boxes) > 1:
                    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=co,
                                           plane_no=no)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        parts.append(mesh)
    bm = bmesh.new()
    for mesh in parts:
        bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
    if not bm.faces:
        bm.free()
        return None, set()
    if len(boxes) > 1:
        planes = [b for box in boxes for b in box]
        bmesh.ops.remove_doubles(bm, dist=2e-4, verts=[
            v for v in bm.verts if min(min(abs(v.co.x - b), abs(v.co.y - b)) for b in planes) < 1e-4])
    bm.verts.index_update()
    rim = {v.index for e in bm.edges if len(e.link_faces) == 1 for v in e.verts}
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.materials.append(bpy.data.materials.get("arch_rock@%d" % 0x18))
    mesh.materials.append(bpy.data.materials.get("arch_rock@%d" % CAP))
    return obj, rim


def unfold(obj, bvh, rounds=8):
    """The triangles the reduction folded over (they face away from the dense whole's surface beside them, and show as
    black specks in the game's light) taken out: the shortest edge of each drawn together, onto its end on a cut if it
    has one."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    left = 0
    for turn in range(rounds + 1):
        bm.normal_update()
        folded = []
        for f in bm.faces:
            _, n, _, _ = bvh.find_nearest(f.calc_center_median())
            if n is not None and f.normal.dot(n) < 0.0 and f.calc_area() > 1e-5:
                folded.append(f)
        if turn == 0:
            first = len(folded)
        left = len(folded)
        if not folded or turn == rounds:
            break
        weld, touched = {}, set()
        for f in folded:
            for e in sorted(f.edges, key=lambda e: e.calc_length()):
                a, b = e.verts
                if (a.is_boundary and b.is_boundary) or a in touched or b in touched:
                    continue
                if a.is_boundary:
                    a, b = b, a
                elif not b.is_boundary:
                    b.co = (a.co + b.co) * 0.5
                weld[a] = b
                touched |= {a, b}
                break
        if not weld:
            break
        bmesh.ops.weld_verts(bm, targetmap=weld)
    if first:
        print("%s: %d folded triangles, %d left" % (obj.name, first, left))
    bm.to_mesh(obj.data)
    bm.free()
    return obj


# The cuts' faces: how far apart their points lie, how far they are broken back into the piece at most, how high the
# layers of their broken rock are (pixels).
BREAK = (1.5, 4.0, 5.0)


def cap(obj, boxes, seed, bvh):
    """Closes a piece's cuts with broken rock (material slot 1): an even net of points between the cut's edges, which
    stay where they are (the pieces meet there), broken back into the piece in layers and lumps. Inside the arch none
    of it is seen; alone, a piece ends in rock and not in a sawn face. (Until 2026-12-22 a fan of triangles.) bvh: the
    whole's surface, under which the broken rock stays by a pixel (a cleft beside a cut is open to the sky)."""
    step, deep, layer = BREAK
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    planes = []
    for x0, x1, y0, y1 in boxes:
        planes += [(0, x0, -1.0), (0, x1, 1.0), (1, y0, -1.0), (1, y1, 1.0)]
    corners = {}
    done = set()
    for axis, at, out in planes:
        if abs(at) >= FAR or (axis, at) in done:
            continue
        done.add((axis, at))
        edges = [e for e in bm.edges if len(e.link_faces) == 1 and all(abs(v.co[axis] - at) < 1e-4 for v in e.verts)]
        if not edges:
            continue
        # (which side the piece lies on: its two boxes may lie either way)
        side = sum((e.link_faces[0].calc_center_median()[axis] - at) for e in edges)
        out = -1.0 if side > 0.0 else 1.0
        # Where two cuts of a piece meet inside the rock (a box taken from its neighbour): the upright line between.
        ends = {}
        for e in edges:
            for v in e.verts:
                ends[v] = ends.get(v, 0) + 1
        loose = sorted((v for v, n in ends.items() if n % 2), key=lambda v: (round(v.co[1 - axis], 2), v.co.z))
        segments = [tuple(e.verts) for e in edges]
        for a, b in zip(loose[::2], loose[1::2]):
            key = (a, b)
            if key not in corners:
                count = max(1, int(round((b.co.z - a.co.z) / step)))
                line = [a] + [bm.verts.new(a.co.lerp(b.co, i / count)) for i in range(1, count)] + [b]
                corners[key] = line
            line = corners[key]
            segments += list(zip(line, line[1:]))
        verts = list(dict.fromkeys(v for seg in segments for v in seg))    # (in the same order every run)
        index = {v: i for i, v in enumerate(verts)}
        flat = np.array([(v.co[1 - axis], v.co.z) for v in verts])
        seg = np.array([(index[a], index[b]) for a, b in segments])
        p0, p1 = flat[seg[:, 0]], flat[seg[:, 1]]

        def inside(q):
            y0, y1 = p0[None, :, 1], p1[None, :, 1]
            crosses = (y0 > q[:, None, 1]) != (y1 > q[:, None, 1])
            with np.errstate(divide="ignore", invalid="ignore"):
                x = p0[None, :, 0] + (q[:, None, 1] - y0) * (p1[None, :, 0] - p0[None, :, 0]) / (y1 - y0)
            return (np.where(crosses, q[:, None, 0] < x, False).sum(1) % 2) == 1

        def to_rim(q):
            d = p1 - p0
            t = np.clip(((q[:, None] - p0[None]) * d[None]).sum(-1) / np.maximum((d * d).sum(-1), 1e-12)[None], 0.0, 1.0)
            return np.sqrt((((q[:, None] - p0[None]) - t[..., None] * d[None]) ** 2).sum(-1).min(1))
        lo, hi = flat.min(0), flat.max(0)
        us, vs = np.arange(lo[0], hi[0] + step, step), np.arange(lo[1], hi[1] + step, step * 0.87)
        gu, gv = np.meshgrid(us, vs, indexing="ij")
        gu = gu + (np.arange(len(vs)) % 2)[None, :] * step * 0.5
        jitter = np.random.default_rng(seed).uniform(-0.28, 0.28, (2, gu.size)) * step
        pts = np.stack([gu.ravel(), gv.ravel()], 1) + jitter.T
        pts = pts[inside(pts)]
        away = to_rim(pts) if len(pts) else np.zeros(0)
        pts, away = pts[away > 0.55 * step], away[away > 0.55 * step]
        # Broken back in layers (each its own depth, the lower ones hollowed under them) and lumps.
        u, w = pts[:, 0], pts[:, 1]
        flat_noise = np.full(len(pts), 0.5)
        phase = w / layer + 0.5 * noise3(u / 7.0, w / 7.0, flat_noise, seed + 1) + 0.3 * seed
        part = phase - np.floor(phase)
        block = (_hash(np.floor(phase).astype(np.int64), np.floor(u / 6.0 + 0.37 * np.floor(phase)).astype(np.int64),
                       np.zeros(len(pts), np.int64), seed) % 101) / 100.0
        back = deep * (0.1 + 0.55 * block + 0.45 * smoothstep(0.35, 0.0, part) +
                       0.35 * noise3(u / 2.6, w / 2.6, flat_noise, seed + 2))
        back = np.clip(np.minimum(back, 0.9 * away), 0.0, deep)
        coords = [Vector(p) for p in np.concatenate([flat, pts])]
        out_verts, _, faces, orig, _, _ = delaunay_2d_cdt(coords, [tuple(map(int, e)) for e in seg], [], 0, 1e-6)
        made = []
        for i, co in enumerate(out_verts):
            src = [o for o in orig[i]]
            rims = [o for o in src if o < len(verts)]
            if rims:
                made.append(verts[rims[0]])
                continue
            depth = back[src[0] - len(verts)] if src else 0.0
            place = [0.0, 0.0, co.y]
            place[axis], place[1 - axis] = at - out * depth, co.x
            while depth > 0.05:
                near, normal, _, _ = bvh.find_nearest(Vector(place))
                if (Vector(place) - near).dot(normal) < -min(1.0, 0.6 * away[src[0] - len(verts)]):
                    break
                depth *= 0.6
                place[axis] = at - out * depth
            made.append(bm.verts.new(place))
        centre = np.array([[sum(out_verts[i][c] for i in f) / len(f) for c in (0, 1)] for f in faces])
        for f, ok in zip(faces, inside(centre)):
            corner = [made[i] for i in f]
            if not ok or len(set(corner)) < 3 or bm.faces.get(corner):
                continue
            face = bm.faces.new(corner)
            face.normal_update()
            if face.normal[axis] * out < 0.0:
                face.normal_flip()
            face.material_index = 1
            face.smooth = False
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    # (a sliver's hole where the net's points fell together)
    gaps = [e for e in bm.edges if len(e.link_faces) == 1]
    if gaps:
        bmesh.ops.remove_doubles(bm, verts=list(dict.fromkeys(v for e in gaps for v in e.verts)), dist=5e-3)
        gaps = [e for e in bm.edges if len(e.link_faces) == 1]
        for face in bmesh.ops.holes_fill(bm, edges=gaps, sides=8)["faces"]:
            face.material_index = 1
            face.smooth = False
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    left = [e for e in bm.edges if len(e.link_faces) == 1]
    if left:
        print("%s: %d open edges: %s" % (obj.name, len(left), [[tuple(round(c, 3) for c in v.co) for v in e.verts]
                                                               for e in left[:4]]))
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return obj


def decimate(obj, rim, target):
    """Collapses the rock's triangles to about target, the vertices on the cuts kept where they are (so pieces cut
    from the same rock meet exactly)."""
    n = len(obj.data.polygons)
    if n <= target:
        return obj
    group = obj.vertex_groups.new(name="free")
    free = [i for i in range(len(obj.data.vertices)) if i not in rim]
    group.add(free, 1.0, "REPLACE")
    if rim:
        group.add(sorted(rim), 0.0, "REPLACE")
    mod = obj.modifiers.new("decimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = target / n
    mod.use_collapse_triangulate = True
    mod.vertex_group = "free"
    mod.vertex_group_factor = 1000.0
    mk.apply(obj)
    obj.vertex_groups.clear()
    return obj


# The pieces' normals: the dense whole's mean normal this far round each vertex (pixels), over rings of points at these
# shares of it with these weights: about a triangle of a piece (0.5-1 pixel; the dense rock's are 0.4). Wider (1.2 until
# 2026-12-22), the slabs' edges went soft as clay.
SHADE_R = 0.5
SHADE_RINGS = ((0.35, 1.0), (0.7, 0.8), (1.0, 0.5))
_DIRS = [Vector(d).normalized()
         for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 1, 1), (-1, 1, 1),
                   (1, -1, 1), (-1, -1, 1), (1, 1, -1), (-1, 1, -1), (1, -1, -1), (-1, -1, -1))]
_ROUND = [(d * (share * SHADE_R), weight) for share, weight in SHADE_RINGS for d in _DIRS]


def shade_like(obj, shading):
    """The rock's normals those of the dense whole round the same points: the weighted mean of its faces' normals
    nearest the vertex and the points of _ROUND about it (the same for the two pieces that share a vertex on a cut,
    so the pieces shade as one rock across the cuts); the caps flat. Normals that face away from most (the
    other side of a thin lip or of a foot's edge) are left out.

    (Until 2026-12-19 a vertex took the normal of the one dense face nearest it. The dense rock's relief is finer than
    a piece's triangles: a vertex that fell on the wall of a groove took that wall's normal, and the 2-3 pixels of
    triangles round it showed it whole.)"""
    mesh = obj.data
    mean = {}
    for v in mesh.vertices:
        near = [(shading.bvh.find_nearest(v.co)[1], 1.0)]
        near += [(shading.bvh.find_nearest(v.co + off)[1], weight) for off, weight in _ROUND]
        near = [(n, weight) for n, weight in near if n is not None]
        # (against their sum, not the nearest face's own: where the dense rock pinches, that one may face anywhere, and
        # was a black speck)
        most = sum((n * weight for n, weight in near), Vector())
        total = sum((n * weight for n, weight in near if n.dot(most) > 0.0), Vector())
        mean[v.index] = total.normalized() if total.length > 1e-6 else None
    normals = []
    for poly in mesh.polygons:
        flat = poly.material_index == 1
        for li in poly.loop_indices:
            n = None if flat else mean[mesh.loops[li].vertex_index]
            normals.append(tuple(n if n is not None else poly.normal))
    mesh.normals_split_custom_set(normals)


def piece_mask(sheet, piece):
    """The pixels of a piece's sprite it keeps (rows of bools, 24 x 28)."""
    _, sprite, (c, r), _ = piece
    full = k.sprite_mask(sheet, sprite)
    boxes = kept(piece)[0]
    return [[full[y][x] and any(x0 < c + x + 0.5 < x1 and y0 < 27.5 - r - y < y1 for x0, x1, y0, y1 in boxes)
             for x in range(24)] for y in range(28)]


def whole_mask(fl):
    return fl["mask"].tolist()


# --- The nub (3 180) ----------------------------------------------------------------------------------------------------

TIP_SHAPE = ((24.0, 2.0), 62.0, (3.6, 1.8, 1.6))    # its middle (x, y), long axis (degrees), radii (along, across, up)


def tip(mats, field):
    """A small boulder of the same rock: it fills the notch of the left leg where DESERTRUN puts it, and stands as a
    rock of its own where SURFACE puts it (far from the arch). Origin at its cell's centre."""
    hh = 0.15
    xs, ys, zs = np.arange(17.0, 31.0, hh), np.arange(-4.0, 9.0, hh), np.arange(-2.2, 5.0, hh)
    gx, gy, gz = np.meshgrid(xs, ys, zs, indexing="ij")
    (cx, cy), angle, (ra, rc, rz) = TIP_SHAPE
    ux, uy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    px, py = gx - cx, gy - cy
    along, across = px * ux + py * uy, -px * uy + py * ux
    # higher towards the leg (the sprite's lit top at its lower right), flat underneath under the sand
    rise = 1.0 + 0.15 * along / ra - 0.25 * across / rc
    d = (np.sqrt((along / ra) ** 2 + (across / rc) ** 2 + (gz / (rz * rise)) ** 2) - 1.0) * 1.4
    d = smax(d, -(gz + SKIRT), 0.4)
    flat = d.ravel()
    near = np.abs(flat) < 1.2
    x, y, z = gx.ravel()[near], gy.ravel()[near], gz.ravel()[near]
    flat[near] += 0.22 * noise3(x / 1.6, y / 1.6, z / 1.6, 31) + 0.07 * noise3(x / 0.7, y / 0.7, z / 0.7, 37)
    d = flat.reshape(d.shape)
    verts, quads = surface_nets(d, (xs[0], ys[0], zs[0]), hh)
    obj = finish_whole(mesh_object("desert_rock_tip", verts, quads), smooth=1)
    decimate(obj, set(), 900)
    k.smooth(obj, 180)
    centres, normals = face_data(obj)
    # The leg's lit edge's shades (the sprite's 1a, 19 on its top), darker low round its foot.
    own = np.clip(sample_grid(field, centres[:, 0], centres[:, 1]), 8.5, 11.5)
    own = own - 3.0 * (1.0 - np.clip(normals[:, 2], 0.0, 1.0)) * (centres[:, 2] < 0.6)
    assign(obj, shades(centres, normals, field, own), mats)
    ox, oy = TIP[2][0] + 6.0, 28.0 - TIP[2][1] - 7.0
    obj.data.transform(Matrix.Translation((-ox, -oy, 0.0)))
    obj.data.validate()
    bpy.context.view_layer.update()
    return obj


# --- Build --------------------------------------------------------------------------------------------------------------

TARGET = 5200               # triangles per full piece (fewer for pieces with less rock, more for those with a foot)


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    sheet = os.path.join(options["check"], "enemy_3.png") if "check" in options else None
    k.reset()
    bpy.context.scene.view_settings.view_transform = "Standard"
    mats = materials()
    fl = fields()
    d = solid(fl)
    t0 = time.time()
    verts, quads = surface_nets(d, (X0, Y0, Z0), H)
    del d
    whole = finish_whole(mesh_object("arch_whole", verts, quads))
    print("whole: %d vertices, %d triangles (%.1f s)" % (len(whole.data.vertices), len(whole.data.polygons),
                                                        time.time() - t0))
    shading = mk.NormalSource(whole)
    dense = len(whole.data.polygons)
    if "whole" in options or sheet:
        preview = whole.copy()
        preview.data = whole.data.copy()
        bpy.context.scene.collection.objects.link(preview)
        centres, normals = face_data(preview)
        assign(preview, shades(centres, normals, fl["paint"]), mats)
        whole.hide_render = True
        if sheet:
            mk.compare("whole (long)", mk.coverage([preview], 204, 56, centre=(102.0, 0.0)), whole_mask(fl))
        if "whole" in options:
            mk.preview(options["whole"] + "rock_arch_whole", [preview], size=(236, 112), scale=6, distance=4.2,
                       centre=(98.0, -26.0))
        bpy.data.objects.remove(preview)
        whole.hide_render = False
    for piece in PIECES:
        name = piece[0]
        if only and name not in only:
            continue
        boxes, (ox, oy) = kept(piece)
        obj, rim = cut_piece(whole, boxes, name)
        if obj is None:
            print("== %s: nothing" % name)
            continue
        whole.hide_render = True
        share = len(obj.data.polygons) / max(1.0, dense * 672.0 / (204 * 56))  # of an average piece's
        decimate(obj, rim, int(TARGET * min(2.4 if name in FEET else 1.0, share)))
        unfold(obj, shading.bvh)
        cap(obj, boxes, piece[1], shading.bvh)
        shade_like(obj, shading)
        centres, normals = face_data(obj)
        indices = shades(centres, normals, fl["paint"])
        flags = np.empty(len(obj.data.polygons), np.int64)
        obj.data.polygons.foreach_get("material_index", flags)
        broken = flags == 1
        indices[broken] = cap_shades(centres[broken], normals[broken], boxes)
        assign(obj, indices, mats)
        obj.data.transform(Matrix.Translation((-ox, -oy, 0.0)))
        obj.data.validate()
        bpy.context.view_layer.update()
        if sheet:
            mk.compare("%s (3 %d)" % (name, piece[1]), mk.coverage([obj], 24, 28), piece_mask(sheet, piece))
        mk.report(name, [obj], os.path.join(out, name + ".glb"))
        if "preview" in options:
            if name in FEET:    # (the piece with its foot: three cells high, its sprite's the top one)
                mk.preview(options["preview"] + name, [obj], size=(56, 84), scale=8, distance=2.5, centre=(0.0, -26.0))
            else:
                mk.preview(options["preview"] + name, [obj])
        bpy.data.objects.remove(obj)
        whole.hide_render = False
    if not only or TIP[0] in only:
        for obj in list(bpy.context.scene.objects):
            if obj.type == "MESH":
                obj.hide_render = True
        stone = tip(mats, fl["paint"])
        if sheet:
            mk.compare("%s (3 %d)" % (TIP[0], TIP[1]), mk.coverage([stone], 12, 14), k.sprite_mask(sheet, TIP[1], False))
        mk.report(TIP[0], [stone], os.path.join(out, TIP[0] + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + TIP[0], [stone], size=(12, 14), scale=24)


if __name__ == "__main__":
    build()
