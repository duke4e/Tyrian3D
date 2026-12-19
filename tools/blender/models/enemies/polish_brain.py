"""BRAINIAC's brain, the level's boss, which COLLECTOR brings too (sheet 5: ten 2x2 sprites laid out as one 96 x 84
picture: 196 198 200 over 233 235 237 239 over 272 274 276; top-layer enemies 630-639, one frame each, none animated,
no damaged looks (dgr 0), armour 255), polished (2026-10-22, round 37; it replaces wave3_l_parts.py's brain, an
inflated outline banded by the shades with nerves inflated from their pixels, 17.9 pixels high).

Where it appears: BRAINIAC t7000 (event 7, the top layer, link 254: 196 198 200 at x 180 204 228 and dat5 -56, 233 235
237 239 at x 168 192 216 240 and -28, 272 274 276 at 180 204 228 and 0: the middle row 12 pixels further left, as the
sheet lays it out) and COLLECTOR t5700 (episode 6's composer brings BRAINIAC's boss whole; 272 and 274 there are
enemies 1660 and 1661, the same sprites with other guns). No other enemy shows these sprites, none is another sprite's
pixels mirrored, turned or in other ramps. From t7050 its pieces launch (event 31, every 100 ticks) 640 (5 19, a small
red ember: polish_red_ember.py's) and 644 (5 278, polish_lava_star's).

As the sprites and their 4x upscales draw it (the picture's columns and rows; lit from the upper left; ramp 4's
fleshy reds, 0x40 and 0x01 its darkest): a brain seen from above, two hemispheres (columns 9-86 of rows 3-62) parted by
the deep fissure down the middle (columns 47-49, from row 13), folded into gyri (the lit ridges, shades 7-f) between
dark sulci (0x40, 0x41); the frontal lobes rounded at the top, notched at the fissure (rows 3-12); the lower part
darker (rows 45-62, the brain curving away underneath); under it a dark base (rows 60-66) with two blue glands side by
side (ramp 3, columns 40-57 of rows 64-73, lit on their upper left); and nerves hanging below in three loops (rows
66-82: a loop on the left, columns 23-36, one on the right, 59-73, and one round the glands' stalk in the middle,
37-58), thin strands with dark rims.

Built for the game's camera as polish_skull_chest.py and polish_green_shell.py are (one heightfield in the picture's
plane, sheared along the camera's line of sight, y - z tan 20, on polish_gyges_wall.Plate's grid, 0.5 pixel apart,
whose lines are the sprites' edges, so each piece is the cells of its sprite's box and every point is where the
sprite draws it): each hemisphere a dome over its half of the outline (DOME: its height, how far in it rises), the two
parted by the fissure's own dark pixels (FISSURE: each dome rises from them as from the outline), the lower part
curving away (LOWER), the outline's last pixel falling to the layer (EDGE); the gyri as relief from the sprite's fine
shading (GYRI) and the sulci, its darkest pixels, creased (CREASE); the glands domes (GLANDS) glowing a little in their
own blue (a dome reads dark from the slanted camera); the nerves round strands over their pixels (NERVE). Painted by
the sprites' shades (polish_nose_drip_face's Paint, polish_green_shell's way: each face the shade of the pixels under
it, blurred, lifted and lighter where the game's sun lights it less), the sulci and the outline dark (0x40). Heights:
0 to 13.8 (z over the layer: the pieces stand on it, origin; the old brain reached 17.9).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; the picture's
middle (its pixel edge 48, 42) is the origin: column c's left edge is x = c - 48, row r's top edge y = 42 - r; a piece
whose sprite's top left pixel is (c0, r0) has its origin at (c0 + 12 - 48, 28 - r0) (models.cfg origin).

models.cfg: the model and sprite lines of brain_top_l ... brain_bot_r stay as they are (origin, yaw=0).

Replaces wave3_l_parts.py's brain (BRAIN, BRAIN_PIECES, build_brain(), brain_piece(), their PIECES entries and the
w.whole("brain", ...) registration) and wave3_l_art.py's BRAIN.

2026-12-19 (the critic's finding on rules 384-386: the brain's outline stepped pixel by pixel, the top of 385 a comb
fringe): the outline is polish_gyges_wall.Contour's smooth curve (the mass's, the glands' and the nerves' blurs, their
own 0.5 contour, where the fine masks cut them on the fine grid's cells), which Plate's border follows; all ten pieces
are one plate, so all ten are made again, and they meet along their cuts as before. The paint reads the pixels at the
middle of each face's cell and the flesh runs down to its darkest shades beside the dark pixels (polish_nose_drip_face's
Paint.keys' cell and Paint.rim, RIM): the dark rim along the top was a row of dark teeth, every other triangle.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the outline as the camera
sees it against the sprites' pixels, the whole and each piece), --preview <prefix>, --only <name,...>.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_gyges_wall as gw  # noqa: E402  (Plate, the shear to the camera, the faces' light)
from polish_green_shell import edt  # noqa: E402
from polish_nose_drip_face import (S, Ink, Paint, Picture, coverage_check, dome, export_pieces, rounded,  # noqa: E402
                                   smoothstep)

W, H = 96, 84
LAYOUT = [("brain_top_l", 196, 12, 0), ("brain_top_m", 198, 36, 0), ("brain_top_r", 200, 60, 0),
          ("brain_mid_1", 233, 0, 28), ("brain_mid_2", 235, 24, 28), ("brain_mid_3", 237, 48, 28),
          ("brain_mid_4", 239, 72, 28), ("brain_bot_l", 272, 12, 56), ("brain_bot_m", 274, 36, 56),
          ("brain_bot_r", 276, 60, 56)]

DOME = (12.5, 15.0)              # the hemispheres' height and how far in from their outline they rise to it
FISSURE = (45, 52, 8, 64)        # the fissure: its dark pixels in these columns and rows part the hemispheres (each
#                                  dome rises from them as from the outline)
GYRI = (0.42, 1.3)               # the fine shading as relief: per shade, its limit (pixels)
CREASE = 2.0                     # the sulci (the darkest pixels inside) creased this deep (on the full height)
LOWER = (44.0, 64.0, 0.7)        # the lower part (rows) curving away underneath: its height down to this fraction
EDGE = 1.2                       # the outline's last pixel falls to the layer over this (low walls round it)
GLANDS = [((44.0, 68.6), (4.7, 4.9), 4.6), ((52.6, 68.4), (4.6, 4.8), 4.4)]   # middle (column, row), radii, height
GLAND_ROWS = (63, 75)
NERVE_ROWS = 69                  # the nerves: the pixels below this row (but the glands; the dark band over them,
#                                  rows 62-68, is the brain's underside, where they hang from)
NERVE = (1.3, 1.9, 1.3)          # their strands' foot height, rise, and the half-width they rise over
RIM = 4.0                        # the inks this many shades darker beside the dark pixels (Paint.rim)


class Brain:
    """The brain's heightfield in the picture's plane, from the sprites' pixels, on the fine grid (S cells a pixel)."""

    def __init__(self):
        pic = self.pic = Picture(BRAIN, W, H, 3)
        a = pic.a
        body = a >= 0
        rows = np.arange(H)[:, None] + np.zeros((1, W), int)
        cols = np.arange(W)[None, :] + np.zeros((H, 1), int)
        gland_zone = (cols >= 38) & (cols < 60) & (rows >= GLAND_ROWS[0]) & (rows < GLAND_ROWS[1])
        self.gland_pixels = pic.ramp == 3
        mass = body & (rows < NERVE_ROWS) & ~gland_zone
        glands = body & gland_zone
        nerves = body & ~mass & ~glands
        dark = (a == 0x40) | (a == 0x01)
        self.dark = dark
        X, Y = pic.fine_xy()
        frow = pic.top - Y                                    # the fine cells' rows (pixel units)
        fine_body = pic.soft_mask(body)
        fine_mass = pic.soft_mask(mass, 1.0) & fine_body
        fine_glands = pic.soft_mask(glands, 0.6) & fine_body & ~fine_mass
        fine_nerves = pic.soft_mask(nerves, 0.5) & fine_body & ~fine_mass & ~fine_glands
        # The hemispheres: domes over the outline, parted by the fissure's valley.
        c0, c1, r0, r1 = FISSURE
        fissure = dark & (cols >= c0) & (cols < c1) & (rows >= r0) & (rows < r1)
        d_out = edt(fine_mass, 1.0 / S)
        d = edt(fine_mass & ~pic.soft_mask(fissure, 0.5), 1.0 / S)
        z = rounded(d, DOME[0], DOME[1]) * smoothstep(0.0, EDGE, d_out) ** 0.5
        z = z * (1.0 - (1.0 - LOWER[2]) * smoothstep(LOWER[0], LOWER[1], frow))
        # The gyri and sulci from the sprite's shading.
        known = body & ~dark & (pic.ramp == 4) & (a != 0x41)
        soft = gw.blur(gw.fill(pic.shade, known), 0.6)
        broad = gw.blur(gw.fill(pic.shade, known), 2.4)
        fine_rel = pic.coarse(soft - broad)(X, Y)
        z = z + np.clip(GYRI[0] * fine_rel, -GYRI[1], GYRI[1]) * smoothstep(0.5, 3.0, z)
        p = np.pad(body, 1)
        surrounded = np.ones_like(body)
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            surrounded &= p[1 + dr:1 + dr + H, 1 + dc:1 + dc + W]
        crease = pic.coarse(gw.blur((dark & surrounded & mass).astype(float), 0.5))(X, Y)
        z = z - CREASE * np.clip(crease, 0.0, 1.0) * np.clip(z / 6.0, 0.0, 1.0)
        z_mass = np.maximum(z, 0.3)
        # The glands: domes on the dark base between them.
        zg = np.full(X.shape, 1.2)
        for (c, r), radii, h in GLANDS:
            zg = np.maximum(zg, 1.0 + dome(X, Y, (pic.x(c), pic.y(r)), radii, h, power=0.55))
        zg = np.minimum(zg, rounded(edt(fine_glands | fine_mass, 1.0 / S), 9.0, 1.2))
        # The nerves: round strands over their pixels.
        e_n = edt(fine_nerves, 1.0 / S)
        zn = NERVE[0] + NERVE[1] * np.sqrt(1.0 - (1.0 - np.clip(e_n / NERVE[2], 0.0, 1.0)) ** 2)
        Z = np.where(fine_mass, z_mass, np.where(fine_glands, zg, np.where(fine_nerves, zn, 0.0)))
        self.inside_fine = fine_mass | fine_glands | fine_nerves
        # The outline without the pixels' steps (polish_gyges_wall.Contour): the same blurs' own 0.5 contour, which
        # Plate's border follows (the fine masks above are these fields cut at a half on the fine grid's cells).
        soft = lambda mask, sigma: gw.blur(pic.up(mask.astype(float)), sigma * S)   # noqa: E731
        self.outline = gw.Contour(pic, None, fine=S, soft=np.minimum(
            soft(body, 0.8), np.maximum(soft(mass, 1.0), np.maximum(soft(glands, 0.6), soft(nerves, 0.5)))))
        self.field = pic.fine(Z)
        self.inside = pic.fine(self.inside_fine.astype(float))
        self.glands = pic.fine(fine_glands.astype(float))

    def heights(self, X, Y):
        return self.field(X, Y)

    def cells(self, X, Y):
        return self.outline.inside(X, Y)


GLAND_GLOWS = {0x35: 0.14, 0x37: 0.18, 0x39: 0.22, 0x3b: 0.26}
INKS = lambda pic: [   # noqa: E731
    Ink("flesh", (pic.ramp == 4) & (pic.a >= 0x41), [0x42, 0x43, 0x44, 0x45, 0x46, 0x47, 0x48, 0x49, 0x4a, 0x4b, 0x4d],
        (0.08, 0.4), lift=1.0, comp=1.4),
    Ink("gland", pic.ramp == 3, [0x35, 0x37, 0x39, 0x3b], (0.1, 0.18), lift=1.0, comp=1.0, glows=GLAND_GLOWS,
        sigma=0.6),
]
DARK = 0x40


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    brain = Brain()
    pic = brain.pic
    if "check" in options and only is None:
        sheets = options["check"]
        coverage_check("the brain (its 96 x 84 picture)", pic, brain.cells, LAYOUT,
                       os.path.join(sheets, "enemy_5.png") if os.path.isdir(sheets) else sheets)
    plate = gw.Plate((pic.left, -pic.left, -pic.top, pic.top), brain.heights, cells=brain.cells,
                     outline=brain.outline.signed)
    paint = Paint(pic, INKS(pic), brain.dark, "brain", DARK)

    def paint_faces(obj, kinds, wall_z):
        centres, normals = gw.face_data(obj)
        centres, normals = np.round(centres, 4), np.round(normals, 4)
        on_gland = brain.glands(centres[:, 0], centres[:, 1]) > 0.5
        gland = gw.blur(brain.gland_pixels.astype(float), 0.6)
        near = pic.coarse(gland)(centres[:, 0], centres[:, 1]) > 0.3
        force = ["gland" if g and n else None for g, n in zip(on_gland, near)]
        top = paint.keys(centres[:, 0], centres[:, 1], normals, force=force, cell=gw.STEP,
                         offset=paint.rim(centres[:, 0], centres[:, 1], RIM, gw.STEP))
        paint.assign(obj, [top[i] if kinds[i] == 0 else "dark" for i in range(len(kinds))])
    export_pieces(pic, plate, LAYOUT, paint_faces, out, options, only)


# --- The sprites' pixels ------------------------------------------------------------------------------------------------
# Each pixel its palette index as two hex digits ('..' none), rows 3-82 of the 96 x 84 picture (the rest are empty).

BRAIN = """
........................................................................0101010101..............................0101010101......................................................................
......................................................................01414242424101..........................01414242424101....................................................................
..............................................................010101414042444544434140404040..........404040404143434443410140010101............................................................
............................................................0142444340424445454544434142414101......0141414140424344444443410142434201..........................................................
..........................................................40414546454542444647474644434344444201..01414242414142444545444240434445444140........................................................
..........................................................404546474747444445474945444445454444434041424242424142434745434242454545444301........................................................
................................................40404041424145464748474546464446454445454747454442434345454343424243424444434546454443014040404040..............................................
..............................................014142434341414546484a49464848464444444648484848464245464645454341424143454543464846444301014142424101............................................
............................................40424344454544414446484948464648474643454648494a4b4643454a484746444240434344434345464544420142434444434240..........................................
..........................................40434545464646464144464847484546474645444346474a4b4c4542444b49484444414142424342414444454341014444444444444240........................................
........................................404145434345474849464244474746464748484746454444484a4a4601454a4846434242434445444342424343410143464645434242444140......................................
........................................41444342424346484c494643454546474849494949484741424646410143464443424445464646454443424141014245494544414041424340......................................
....................................404041414143434447484b4946444344464748494a4b4a4a48474240434001414243444546474748474644434240014042454745454241414040404040..................................
..................................0141434443424142434648484545444444464748484a4b4b4b4a48464001400140424445464848484847454443424040404141444544414001414243424101................................
................................40414445474847464144464744464647474747474748494a4b4c4c4a4744404040404245474a4a4948474645434343434343424240434241014445474644434140..............................
................................0141434547474a4947434344464648494a4a4948484748494a4b4c4b4a474340410143474a4e4a4847464544454445464645444242400101454748464644424101..............................
................................404243444547494a49484446464748494a4a4b4b4a494748494a4b4b4b494742414142474a4e494846454446474747464645444342424044464847454343424140..............................
................................01404141414546484c494346474747484848494a4c4d4a4748494a4a4a494844424044474a4c48474544474a494645444444434343420145484644430140400101..............................
..............................0142434444454145474b4c49434646474747474748494c4f4a4647494848484846420144464749484644474d4946444343434343424201454847444301434343424101............................
............................40434345474847464144494c4d484545454647484949494a4d4b4543454544464745430101434546454444494a474644454443424141414449484542014345474644424340..........................
............................40444445474a4947424244484c4c4a49484848494a4a49494b4c46444746434143454301010144454444464948454545464544444445464848444041404447484644434440..........................
............................40454444464848474242414447494c4b4a4a4a4d4f4c4a48494a4544484a4843414343010142464846444648464447484c4946464647484543404042404446464443434540..........................
............................40454544454647464243434043474848494a4b4d4e4c4947484844454a4b4a460144430101454a4b47454647454246484a4947464544444342404142014344444343444540..........................
..............................4144434444454345454342010144464848494a4a484747484944464c4e4c4a43414301434a4c4e49444547454143444646454444434241014043424240424242424340............................
............................40404344414344464748434246474644424344454545454749484445494f4e4a47014201464a4e4f4743454746424142434342424243444442014444444341400143420140..........................
..........................4040414142424345474b4a454448494a4b474443454647484849464445464d4f4b48014001474b4f4c444445474745434141424143454746454441444648444240014140404040........................
........................404101424342434247484a4a4646484a4b4c4c4744464949494a49444546454a4f4a49420101484a4f4743444546484745444443424448484746444343464745440140414241014140......................
........................0140414445454444454748484648484a4b4b4a4845494a4b4c4b4742484745494f4b48420101474b4d4643454746474849474645414446474746444442444544424141444443404001......................
......................40414041444647454446464648454748494a4a4946474a4d4d4c4a44434b4a45484e4b47430141464b4d4645494a4845484949494643424546464544434144434343414245454340404140....................
......................0141424143464545444546454444464748494846464a4c4e4d4b4742444e4b44484e4b46010101464a4d47454a4c46414648494a4846424244454443424040424342414243444240414101....................
......................4042444340444344464749454445464747474746474b4c4c4a47444643464944484c4a4301010144494a474448484301434647484847434243434343424140424644434141420142434240....................
......................014243424044434448494a474346464345464643474949484744464745454344484a4941010101424848474344414245434446464545430142424101424201444746454141420141424201....................
......................0142434045464345494b49454347484546474745434645434446494a47444243484a4301010101404448474442434647474342444443014143434241444301424648464341444301424201....................
......................40424044474644474b48464346484a494648484743404042454b4d4c494543464a4742010101014141454846424446494a4742434101404344444245464442404345484542444543014240....................
......................01424143474546494846444946494c4b4847494947444244484b4e4c4a464649474444010101404344424547434247494b4845424141434545434447484542464143454744434542404101....................
....................01014140424644484845434a4946494d4b4948484a4c494747494a4b4b494849494646440101014345464544474644444848474544434548464444454749454246474043464642444101400101..................
..................4040014141404444494642454a4947484a4b4a4948494b4d4b4848494a4948494947464946014041444848484545464642444746444447494745444546474644434647420144474242014040014040................
..................4040414241404244484542474a4a4847494a494743474a4c4e4c494849484a4a484548494701404245494d48464245474741454545484a484643014345464543444747444043464241014041414040................
..................4041424242414044474443464a4c4a47474847454446474a4d4e4c4747484a4b4744474946010143474a49484642444847424143484a49464342404143444343464947444142454201404141424140................
....................0141434240404346454344474b4d4a47464547474546484c4f4e484746494a47434546430101444847464644414548474343444a4c484442414343414243464a48454241434441010141424101..................
......................0142414140424546444145494b4e4c4a4949484746464b4d4d474545484b494641420101404548464444414447494643414449494742424344454546484a48474301424443400140404101....................
........................404140414244454644414647494d4c4b4a49464644494a4a47464446494b48450101014045464543414546494744434244474645404242454647484947454401424443424040014001......................
..........................40424344414446454341454647484a4846474843464746464645454848494844010101444443414547484746444444434344430144434244464544444301414344420142424101........................
........................4041424345444145464443414143454542464a49434243484b4b4545444443434240010144430143454545454444464948454001404647430142424101014142444301424342414001......................
......................0143414343444341434545444343414242454849474244454a4d49434243410101010101404341014142434444434346494a47424101444645420101014141424343410141434242404201....................
......................4143414243434442414444444443434344464846424445494b4842414448494743010101014341010101464748464444444748464241014345434140414142424242014042424241404241....................
....................014243414242434242424143434342424244454542444347494542014147494b4b4941010101424001014346484846454342444446444041014242414040404141410140404142414140424201..................
....................01424442424243424142424141414141414243434342434746434041454a4a4d4b4943010101400101014346484a47474443424344444001404040010101010101014040014142414141434201..................
....................0142454441424240424342414344444341424342444245474643444648494a4a494741010101400101014044464747464544434143444201410140400141424241014041400141414043444201..................
......................014345444241414344434143444645444244434343464644454647484849484742400140014001010140414445464545444342414343404040414042434442410141424140404143444201....................
........................42444543414142444341434445454541424846444643454647474747474542404140400140010101414041434444444444434240434143454001434343424101414241404042444342......................
........................40434343414242444441434344434143454948444345454747474646434041434341014040010140424341404243434444444242404145474341014142414101424241414042424240......................
........................40424141414242444441424243424142444645414445474746464643404042424301014041010101424142404041434343444442410143444240014041404001424241414040404140......................
........................404143424142424345444142434141434444434144464746464545454340404101010140410140014141014042434242434344444201414242410101414001424342414140414241........................
........................404142424142424245454441414241434344414344464544424546484441434343400140414040414343420142454342404243444241014241410140010142434341414140414241........................
..........................0141424240424244454544444342424343414344454441434344454143444646420140424201434646444201434241410142434241014141404041424243434241410141424101........................
............................014141400142424445454444434143434143444441424343434143444648454401414342014445484644420141414140014242410141410141424243434241410140414101..........................
..............................40010140424243434444444443424141434241444443410142434445454543014343420143454545444342014041424201404101014041424242424141414140010140............................
......................................4041424343434443414142424241444544420141424344444443014044444301014344444443424101424443420140404001014142414141414140....................................
........................................404040404040400141404040424243434201424242434442420143444442410142424443424242014243434242404040410140404040404040......................................
..........................................40404041414142424140014142424242404241414241410101424342424101014141424141424042424242410140414242414141404040........................................
............................................4040404142424242410140414242414140414142014030310142424001313340014241414041414242414001414242424241404040..........................................
..............................................404040414242414140414041414141414040403433300132014101323231313240404041414141414041404141424241404040............................................
..............................................40404040414141414040414040400101..4035363635333233403435353433323440..01014040404140404141414140404040............................................
..............................................4041410140404040404001404040....40343836373736333340353636363434323440....4040400140404040404001414140............................................
..............................................404142404040404040404040........40333639373837363440373737373635323440........404040404040404040424140............................................
..............................................40414240........404340..........013333363a3938373440363737373631323501..........404340........40424140............................................
................................................014240........404340........0140403333363a3b38344036393835323233404001........404340........404201..............................................
................................................01424440......404440......0141414040403334343230403234323031404040414101......404440......40444201..............................................
..................................................01424440....404540......014140......4033333230400131323240......404101......404540....40444201................................................
....................................................01424440..40454340..404240........0140433541404032344040........404240..40434540..40444201..................................................
......................................................0142430101434640..404240........0143410101424001404340........404240..4046430101434201....................................................
........................................................0142434343444640404440........4043454144424441454340........4044404046444343434201......................................................
..........................................................40404040404346404740..........014241454346424501..........40474046434040404040........................................................
....................................................................0143464840............01414740464140............4048464301..................................................................
......................................................................0144474540..........01444801464240..........4045474401....................................................................
........................................................................4043484440....0101444642014146440101....4044484340......................................................................
..........................................................................0143464440404446454201400142454644404044464301........................................................................
............................................................................400144454647440101......010144474645440140..........................................................................
................................................................................4040404040..............4040404040..............................................................................
"""


if __name__ == "__main__":
    build()
