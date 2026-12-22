"""The Plasma Storm's blast (option shapes 22, 23 and 24: 62 x 24, 65 x 28 and 62 x 23 pixels, the top, middle and
bottom of one egg of fire 65 x 75), modelled (2026-10-30, the fifth round of the shots' models: the big shots some
weapons draw blended from the option shapes; until then they went into the shots' captured layer and showed in the 3D
view as flat images of the screen's pixels, a tall flat column of pixel fire). Built with polish_shot_fireball.py's kit
and polish_shot_zflame.py's method (a bed of fire round its hot spot, flames standing out of it, bands of ramp 7 on
the mesh's rings) and cut into its pieces as polish_shot_megacannon.py cuts its blasts.

Who fires it: the sidekick Plasma Storm (option 9, "Ammo 6", 9500, sold from the first shop on: 22 shop lists in
episodes 1-5), on its own key (Left Ctrl for the left sidekick, Left Option/Alt for the right: an ammo sidekick fires
only on its key, mainint.c): weapon 88, the same in all five episodes: multi 3, three shots made together in one tick
that the game moves together, each a piece of the blast: sg 60023 (option shape 22) at by -24, 60024 (23) at by 0,
60025 (24) at by 28, all at bx -32 (drawn from x - 31: the three share their left edge; 23 is 3 pixels wider on the
right), sx 120 (the blast's x follows the player's each tick), sy 10 (up the screen at 10 pixels a tick), attack
252/251 (250 and over: it flies on through what it hits), weapani 0 (no animation: the three shapes are pieces, not
frames), del 255. A blast every 4 ticks while the key is held (shotrepeat 3), one ammo each: six (ammo 6), then one
every (105 - 6) * 4 = 396 ticks: a stream of up to six eggs 40 pixels apart, each 75 tall (overlapping by 35), from
each sidekick that fires. blit_sprite_blend draws each shape from its top left (hue from the shape, value the average of
the screen's and the shape's: half see-through); in 3D models.cfg's "shot options" lines put each piece's model on its
shape's middle (layer3d.c l3d_add_option_shot), keyed and moving between ticks as a shot.

As the shapes draw it together (ramp 7, the fire: 0x72 dark red .. 0x77 red .. 0x7a orange .. 0x7c yellow .. 0x7e pale
yellow; the white is 0x1f, the grey ramp's white, the same colour as 0x7f; one character a pixel below: a hex digit the
shade of ramp 7, 'w' the white): an egg of white-hot plasma 62-65 wide, its white filling most of it (about 45 x 60),
its rim 6-12 pixels of turbulent fire, yellow and pale yellow licks (0x7d, 0x7e) and white flecks in orange (0x7a-0x7c),
a dark red edge (0x72-0x78); 24 is 22 upside down, so its top and bottom are alike.

The model (each blast built whole, then cut into its three pieces; 2026-12-22, the critic's finding: no white-hot core,
its middle a cauliflower. Until then its heat was cooled to a pale yellow heart under big round billows, as an egg white
nearly to its rim had burnt the stream into one white slab: six eggs 40 pixels apart, overlapping, under the game's
bloom. In play the billows read as a string of pumpkins.) Now a white-hot heart with torn flames round it, in the
original's order (white, pale yellow, yellow, orange, a dark red edge) but its white narrower: 17 of the 62 pixels
across, 24 with the pale yellow, so that the stream is a white-hot column between two edges of flame, not a slab.
- the bed: a dome over the egg's outline (its pixels row by row, smoothed, drawn in to BED_RIM of it) round its middle,
  its heart bulging further out of it (HEART_BULGE); its heat HEAT by the way out, in bands of ramp 7 on the mesh's
  rings (kit.Dome), their borders waving (BED_TONGUES).
- the flames: curved licks standing out of the bed (build_lick()), broad and hot where they leave it, thinning and
  cooling to a dark red tip, in two rows (LICKS): the inner ones out of the heart's edge, the outer ones reaching past
  the bed's rim to the outline and a little over it, which is what tears it. They lean back, down the screen (LEAN):
  the blast flies up it. Their places, lengths and leans jittered from a hash (the same every build).
- the bands: BANDS, ramp 7 from 0x74 (the edge) to 0x7f (the heart). The models are drawn as flames (models.cfg
  "flame": a quarter of what glows added to what is behind, layer over layer), so what glows more is hotter: the
  heart's emission is far over the edge's. Tried in play (WINDY's grass, both sidekicks firing): the heart at 1.1 or
  2.2 was a grey window with the ground showing in it, at 3.2 with a wide pale yellow (0x7d from 1.4 up, the heart 28
  across) the slab again; 3.2 with the narrower heart is white-hot and leaves the flames their colours.
- its top and bottom are hotter at the edge than its sides (ENDS_HEAT): they lie over the next blasts' hearts, where a
  dark red edge parted the stream in bands.
- the pieces: bed and flames cut straight along the shapes' edges with open cuts (zflame.cut_open: the three are always
  drawn together, so the cuts are never seen; caps would show, as every layer of a flame does); each piece moved so
  that its shape's middle is its origin; model lines "origin" (drawn at their own origin), shot lines height= the
  blast's height (HEIGHT) and TOP_UNDER more down: its top half a pixel under the player's layer. Centred on the layer
  as the other shots are (height= half its height down), the newest egg (24 pixels above to 51 below the sidekick's y)
  buried the player's ship (the Talon 4.2 pixels tall round the layer) and its sidekicks while firing; the 2D game
  draws them over the shapes, so now they ride on the fire (its base at about the clouds' layer, 30 over the ground).
- no glow (glow=1:0 on all three: an option shot's glow= is its only glow, and 1:0 is none). One glow a blast (64
  pixels at 0.12 in 0x7b on the middle piece, GLOW) was tried: hardly seen round the bright egg, and each glow cost
  about 0.24 ms of GPU time whatever its size (36 or 64 pixels: the light it casts, not its sprite): both streams
  full (twelve blasts) 12.1 ms before, 17.0 ms with the glows, 14.0 without. The 2D shapes had no glow either; the
  egg's own emission carries it. GLOW = None; set it to put the glow back.
- its triangles count (twelve blasts on screen): 29 small billows had cost 0.35 ms more than 14 big ones; the flames
  are kept to about the billows' number.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; the whole blast
built round the point (the sidekick's x - 31 + 31, its y): column c of the whole (the three shapes stacked) is
x = c + 0.5 - 31, row r is y = 23.5 - r (22's rows 0-23 above y 0, 23's rows 24-51, 24's rows 52-74), each piece
then moved onto its own shape's middle (22: 0, 12; 23: 1.5, -14; 24: 0, -39.5); built on z = 0.

models.cfg: see the block's comment; --cfg <file> appends the lines.

Run: Blender -b --factory-startup -P tools/blender/models/shots/polish_shot_plasmastorm.py -- [--only <name,...>]
     [--outdir <dir>] (default assets/models/shots) [--check <any>] (the whole's silhouette against the three shapes'
     pixels above) [--preview <prefix>] (the whole's top, three-quarter
     and game-camera views; with --pieces <any> each piece's too) [--cfg <file>]
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_shot_fireball as kit  # noqa: E402
from polish_shot_fireball import k, mk, triangulate, view  # noqa: E402
from polish_shot_megacannon import polar  # noqa: E402
import polish_shot_zflame as zf  # noqa: E402

# The three shapes stacked as the game draws them (22 rows 0-23, 23 rows 24-51, 24 rows 52-74; 65 columns): a hex digit
# the shade of ramp 7, 'w' the white (0x1f), '.' transparent.
STORM = """
......................46679975556...3234656778344................
....................448aaa9999aa765788899868a874544..............
...................5459bcbbbceedc977898aba7abc9a8855.............
..................57abcecccdwwwed98acbceedbceedcd9976............
.................56ddeeddcdwweddbaacdewwweccdewedc7a7............
................98bcedcddewedcdccbccceewwwdcccdeeb7a96...........
..............78bbbccccdddcdbcedcbceecweeeedccccdc8ab97..........
.............879bcdeedbdcbccddddewwwwdddccewedcccb8aa9966........
...........79989adwwwdabddedewdbewwwwedccddwwwedcb9797bb86.......
..........57aa99dewwwcdbcewwwwwdewwwwecbccdwwwewddba88cdb85......
.........479bbbddwwecdcaewwwwwwedeeeeecdeeedeweewdcaa6adec95.....
.........789bddceeecceddwwwwwwwweeeeeedewewededdeecab87bdda7.....
........599bcdcbcccdwwdewwwwwwwwwwwwwwedewwwwedcewdcdda8cba7.....
........89accdcbdeewwweewwwwwwwwwwwwwwwedewwwwdcwwecdwdaba77.....
........99abcdcdcewwweeewwwwwwwwwwwwwwwwwewwwwdcwweccddcb96......
.......799accdedeewwweewwwwwwwwwwwwwwwwwweewwwdbwwwdccdcca8......
.......8bbdddcdeeewweewwwwwwwwwwwwwwwwwwwwewwwecceeweeeddc8......
......79bcdedcwwdeeeewwwwwwwwwwwwwwwwwwwwweewweeaddewweedc95.....
......5bcbeedewwdeeeewwwwwwwwwwwwwwwwwwwwwweewwcddeeeeddecb7.....
......6bbcwedwwweeeewwwwwwwwwwwwwwwwwwwwwwweeeecewwwweddccc98....
.....57bcewdewwwweewwwwwwwwwwwwwwwwwwwwwwwwewwwedeeeeeeaccdb87...
....89abewwdwwwwwewwwwwwwwwwwwwwwwwwwwwwwwwdewweeeeweedbceeb86...
...88bcdwweewwwwwewwwwwwwwwwwwwwwwwwwwwwwwweewweewwwwwecewwca8...
...79cedwwdewwwwwewwwwwwwwwwwwwwwwwwwwwwwwedeewewwwwwedewdec96...
...a9bcbbceewwwweeeewwwwwwwwwwwwwwwwwwwwwwwwwwwdwwwwddceeccb8....
..78babbccdewwwweedwwwwwwwwwwwwwwwwwwwwwwwwwwwwdwweedeeddba97....
.69bbbdcccewwweedddwwwwwwwwwwwwwwwwwwwwwwwwwwwwdweddeecdab88.....
.78abcwdbbcewwwdddcewwwwwwwwwwwwwwwwwwwwwwwwwwwdwedewwbaaa99.....
59898bweccceweddddeewwwwwwwwwwwwwwwwwwwwwwwwwwwdwecewebbcba9.....
4899acwecdcdwdccdewewwwwwwwwwwwwwwwwwwwwwwwwwwwdwecwweccwc976....
5678baweccccedcddwweewwwwwwwwwwwwwwwwwwwwwwwwwwddecwwebcwca845...
557a98bedcdcdcddewwwewwwwwwwwwwwwwwwwwwwwwwwwwwecwcwwdccdcb9853..
.68a879dccecdddcewwwewwwwwwwwwwwwwwwwwwwwwwwwwwedwddedcbabca974..
.69ca8acbdebdeedewwwewwwwwwwwwwwwwwwwwwwwwwwwwwedweddddbabca874..
..8ac99ccwdbdweddwwwewwwwwwwwwwwwwwwwwwwwwwwwweedwecddwcabda977..
..68aa9addcbewwedewwewwwwwwwwwwwwwwwwwwwwwwwwwcdewddcdwdaaca9a65.
..59bcaaccbbdewddewewwwwwwwwwwwwwwwwwwwwwwwwweeeeeddccddaadba984.
..6aacbabcdbddedeewewwwwwwwwwwwwwwwwwwwwwwwwweweededdbdcbabdca6..
.489abdaaddccddeeeeewwwwwwwwwwwwwwwwwwwwwwwwweweddwedbbccabwwd...
.56a9acaadwdcddwedcwwwwwwwwwwwwwwwwwwwwwwwwwewwedewwebcddaawww8..
..779adbacwddcewdeewwwwwwwwwwwwwwwwwwwwwwwwwewwwddewdbdwcc9bwe85.
..478acbabddddewdewwwwwwwwwwwwwwwwwwwwwwwwwwewwwedeedbedbca9dwa6.
..479acbabcdeddwdewwwwwwwwwwwwwwwwwwwwwwwwwwewwwecdddceccd97ad96.
..3589bcdccdwwcwcewwwwwwwwwwwwwwwwwwwwwwwwwwewwweddcdcdcdeb8ac95.
...548acwcbewwceddwwwwwwwwwwwwwwwwwwwwwwwwwweewwddcdeccccewaba975
....679cwccewwcewdwwwwwwwwwwwwwwwwwwwwwwwwwwwewedccdwdcdcewcabc94
.....9abcbbewecewdwwwwwwwwwwwwwwwwwwwwwwwwwwweeddddewecccewb9cba5
.....99aaabwwedewdwwwwwwwwwwwwwwwwwwwwwwwwwwwecdddwwwecbbdwccca7.
.....88badceeddewdwwwwwwwwwwwwwwwwwwwwwwwwwwwwdddeewwwecccdbbc96.
....79abddeedeewwdwwwwwwwwwwwwwwwwwwwwwwwwwwwwdeewwwwedccbbab87..
....8bcceecddwwwwdwwwwwwwwwwwwwwwwwwwwwwwwwwweeeewwwweecbbcb9a...
...79cedwwdewwwwwewwwwwwwwwwwwwwwwwwwwwwwwwwwwwewwwwwedwwdec97...
...88bcdwweewwwwwewwwwwwwwwwwwwwwwwwwwwwwwweewweewwwwwecewwca8...
....89abewwdwwwwwewwwwwwwwwwwwwwwwwwwwwwwwwdewweeeeweedbceeb86...
.....57bcewdewwwweewwwwwwwwwwwwwwwwwwwwwwwwewwwedeeeeeeaccdb87...
......6bbcwedwwweeeewwwwwwwwwwwwwwwwwwwwwwweeeecewwwweddccc98....
......5bcbeedewwdeeeewwwwwwwwwwwwwwwwwwwwwweewwcddeeeeddecb7.....
......79bcdedcwwdeeeewwwwwwwwwwwwwwwwwwwwweewweeaddewweedc95.....
.......8bbdddcdeeewweewwwwwwwwwwwwwwwwwwwwewwwecceeweeeddc8......
.......799accdedeewwweewwwwwwwwwwwwwwwwwweewwwdbwwwdccdcca8......
........99abcdcdcewwweeewwwwwwwwwwwwwwwwwewwwwdcwweccddcb96......
........89accdcbdeewwweewwwwwwwwwwwwwwwedewwwwdcwwecdwdaba77.....
........599bcdcbcccdwwdewwwwwwwwwwwwwwedewwwwedcewdcdda8cba7.....
.........789bddceeecceddwwwwwwwweeeeeedewewededdeecab87bdda7.....
.........479bbbddwwecdcaewwwwwwedeeeeecdeeedeweewdcaa6adec95.....
..........57aa99dewwwcdbcewwwwwdewwwwecbccdwwwewddba88cdb85......
...........79989adwwwdabddedewdbewwwwedccddwwwedcb9797bb86.......
.............879bcdeedbdcbccddddewwwwdddccewedcccb8aa9966........
..............78bbbccccdddcdbcedcbceecweeeedccccdc8ab97..........
................98bcedcddewedcdccbccceewwwdcccdeeb7a96...........
.................56ddeeddcdwweddbaacdewwweccdewedc7a7............
..................57abcecccdwwwed98acbceedbceedcd9976............
...................5459bcbbbceedc977898aba7abc9a8855.............
....................448aaa9999aa765788899868a874544..............
......................46679975556...3234656778344................
"""
WHITE = 16.0  # (the white's heat: hotter than ramp 7's 0x7e)
X0, Y0 = 31.0, 23.5  # (column c is x = c + 0.5 - X0, row r is y = Y0 - r)

# The pieces: (option shape, its box in the whole (x0, x1, y0, y1)).
PIECES = [(22, (-31.0, 31.0, 0.0, 24.0)), (23, (-31.0, 34.0, -28.0, 0.0)), (24, (-31.0, 31.0, -51.0, -28.0))]

# The fire's bands (lowest heat, palette index, emission), ramp 7 from the edge's dark red to the heart's white; the heat
# is in the shapes' shades (0-15, the white 16).
BANDS = [(-99.0, 0x74, 0.25), (5.5, 0x76, 0.35), (6.9, 0x78, 0.45), (8.2, 0x7a, 0.6), (9.4, 0x7b, 0.8),
         (10.6, 0x7c, 1.2), (11.8, 0x7d, 1.9), (12.9, 0x7e, 2.6), (14.4, 0x7f, 3.2)]

HEIGHT = 13.78               # the blast's height (models.cfg's height= goes by it)
# The bed: how far of the egg's outline it reaches, the power of its profile; its heart, a column down its middle
# (HEART_SPINE either way of it up and down the screen), how far out it bulges, its share of the height; its heat by the
# way out from that spine; the waves of its bands' borders.
BED_RIM, BED_POWER = 0.86, 0.6
HEART_SPINE, HEART_REACH, HEART_BULGE = 11.0, 0.66, 0.42
HEAT = ((0.0, 16.0), (0.3, 14.6), (0.42, 13.2), (0.54, 11.8), (0.68, 10.0), (0.84, 7.6), (1.0, 4.6))
ENDS_HEAT = 3.0              # its rim and its flames' tips this much hotter at its top and its bottom, which lie over
                             # the next blasts' hearts in the stream (dark red there parted the column in pink bands)
BED_TONGUES = (9, 0.022, 1.7)
# The flames, a row each: how many, where they start and end (of the way out to the outline), their half-width, how far
# they stand out, their heat from the root to the tip.
LICKS = ((17, 0.58, 0.99, 4.6, 1.7, (12.4, 5.2)), (12, 0.42, 0.8, 3.6, 1.4, (15.0, 10.0)))
LEAN, CURL = 0.26, 0.3       # how far (radians) a flame at the side leans back on its way out, and its tip further
LICK_STEPS, LICK_ACROSS = 7, (-1.0, -0.45, 0.45, 1.0)

# How far under the player's layer the blast's top lies (height= -(its height + TOP_UNDER)): the player's ship and
# sidekicks ride on the fire.
TOP_UNDER = 0.5

# The glow (glow=), one a blast, on its middle piece: size, strength, colour; None: no glow (see the docstring: each glow's light costs about 0.24 ms).
GLOW = None


def shades():
    """The whole's pixels: an array of shades (rows from the top, 75 x 65), the white WHITE, nan where transparent."""
    rows = STORM.strip("\n").splitlines()
    return np.array([[np.nan if ch == "." else WHITE if ch == "w" else float(int(ch, 16)) for ch in r] for r in rows])


def pixel_xy(r, c):
    return c + 0.5 - X0, Y0 - r


def outline(S):
    """The whole's outline (its pixels' edges row by row), smoothed: a closed polygon."""
    rows = []
    for r in range(S.shape[0]):
        cols = np.where(~np.isnan(S[r]))[0]
        if len(cols):
            rows.append((r, int(cols[0]), int(cols[-1])))
    right = [(c1 + 1 - X0, Y0 - r) for r, _, c1 in rows]
    left = [(c0 - X0, Y0 - r) for r, c0, _ in rows]
    (r0, a0, b0), (r1, a1, b1) = rows[0], rows[-1]
    points = [((a0 + b0 + 1) / 2 - X0, Y0 + 0.5 - r0)] + right + [((a1 + b1 + 1) / 2 - X0, Y0 - 0.5 - r1)] + left[::-1]
    return mk.chaikin(points, iterations=3)


def jitter(i, k):
    """-1..1 from a hash of two numbers (the same every build)."""
    h = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return 2.0 * (h - math.floor(h)) - 1.0


class Blast:
    """The whole blast: its outline, its middle, its bed's height and heat."""

    def __init__(self):
        self.S = shades()
        poly = outline(self.S)
        rr, cc = np.where(~np.isnan(self.S))
        xy = [pixel_xy(r, c) for r, c in zip(rr, cc)]
        self.middle = (sum(x for x, _ in xy) / len(xy), sum(y for _, y in xy) / len(xy))
        self.rim = polar(poly, self.middle, samples=360)
        self.heat = kit.curve(HEAT)

    def bed_radius(self, phi):
        return BED_RIM * self.rim(phi)

    def from_spine(self, dx, dy):
        """How far out a point (from the middle) lies from the heart's spine: 0 on it, 1 at the bed's rim."""
        across = self.bed_radius(0.0 if dx > 0 else math.pi)
        along = self.bed_radius(math.copysign(math.pi / 2, dy)) - HEART_SPINE
        return math.hypot(dx / across, max(0.0, abs(dy) - HEART_SPINE) / along)

    def bed_heat(self, u, phi):
        r = u * self.bed_radius(phi)
        out = min(self.from_spine(r * math.cos(phi), r * math.sin(phi)), 1.0)
        return self.heat(out) + ENDS_HEAT * abs(math.sin(phi)) ** 3 * mk.smoothstep(0.6, 1.0, out) - 0.01 * u

    def bed_top(self, x, y):
        dx, dy = x - self.middle[0], y - self.middle[1]
        r = math.hypot(dx, dy)
        rho = r / self.bed_radius(math.atan2(dy, dx)) if r > 1e-9 else 0.0
        low = max(0.0, 1.0 - rho * rho) ** BED_POWER
        heart = max(0.0, 1.0 - (self.from_spine(dx, dy) / HEART_REACH) ** 2) ** 1.5
        return HEIGHT * ((1.0 - HEART_BULGE) * low + HEART_BULGE * heart)

    def at(self, phi, u):
        """The point u of the way out to the outline."""
        r = u * self.rim(phi)
        return self.middle[0] + r * math.cos(phi), self.middle[1] + r * math.sin(phi)


def build_bed(name, bl, mats):
    dome = kit.Dome(bl.middle, bl.bed_radius, bl.bed_top, bl.bed_heat, BANDS, segments=54, tongues=BED_TONGUES, gap=0.2,
                    middle_fractions=(0.35, 0.7), rim_fractions=(0.5, 1.0))
    return dome.build(name, mats)


def build_lick(name, bl, mats, phi, start, end, half, lift, heats):
    """A flame: a curved, half-round lick on the bed from `start` to `end` of the way out at the angle phi, leaning back
    (down the screen) as it goes, `half` wide either side where it is broadest, tapering to its tip; its heat falling
    from its root to its tip, its sides a little cooler than its ridge. An open sheet, its edges sunk into the bed."""
    way = -math.cos(phi) if abs(math.cos(phi)) > 0.2 else 0.3 * jitter(phi, 5)
    lean, curl = LEAN * way + 0.08 * jitter(phi, 3), CURL * (0.5 + 0.5 * abs(way)) * math.copysign(1.0, way)
    heats = heats[0], heats[1] + ENDS_HEAT * abs(math.sin(phi)) ** 3
    path = []
    for i in range(LICK_STEPS + 1):
        s = i / LICK_STEPS
        path.append(Vector(bl.at(phi + lean * s + curl * s ** 3, start + (end - start) * s)))
    verts, faces, kinds = [], [], []
    n = len(LICK_ACROSS)
    for i, p in enumerate(path[:-1]):
        s = i / LICK_STEPS
        d = (path[i + 1] - path[max(i - 1, 0)]).normalized()
        side = Vector((-d.y, d.x))
        w = half * (0.4 + 0.6 * mk.smoothstep(0.0, 0.35, s)) * (1.0 - max(0.0, (s - 0.3) / 0.7) ** 1.7)
        for v in LICK_ACROSS:
            q = p + side * (v * w)
            z = bl.bed_top(q.x, q.y)
            rise = lift * (1.0 - 0.5 * s) * (1.0 - v * v) ** 0.5
            verts.append((q.x, q.y, max(z - 0.25, 0.15) if abs(v) == 1.0 else max(z, 0.3) + rise))
    tip = path[-1]
    verts.append((tip.x, tip.y, max(bl.bed_top(tip.x, tip.y), 0.3)))
    for i in range(LICK_STEPS):
        s = (i + 0.5) / LICK_STEPS
        for j in range(n - 1):
            a, b = i * n + j, i * n + j + 1
            faces.append((a, a + n, b + n, b) if i < LICK_STEPS - 1 else (a, len(verts) - 1, b))
            heat = heats[0] + (heats[1] - heats[0]) * s ** 0.85 - (0.0 if j == n // 2 - 1 else 1.3)
            kinds.append(max(k_ for k_, band in enumerate(BANDS) if heat >= band[0]))
    obj = k.mesh_object(name, verts, faces)
    for m in mats:
        obj.data.materials.append(m)
    for poly, kind in zip(obj.data.polygons, kinds):
        poly.material_index = kind
    if sum(p.normal.z for p in obj.data.polygons) < 0:
        obj.data.flip_normals()
    return zf.prune(k.smooth(obj, 80))


def build_whole():
    """The blast whole: (Blast, [bed, flames ...])."""
    bl = Blast()
    mats = kit.materials("plasmastorm_fire", BANDS)
    parts = [zf.prune(build_bed("plasmastorm_bed", bl, mats))]
    for row, (count, start, end, half, lift, heats) in enumerate(LICKS):
        for i in range(count):
            phi = 2 * math.pi * (i + 0.5 * row + 0.22 * jitter(i, row)) / count
            size = 1.0 + 0.22 * jitter(i, row + 7)
            parts.append(build_lick("plasmastorm_lick%d_%d" % (row, i), bl, mats, phi, start,
                                    end + 0.06 * jitter(i, row + 11), half * size, lift * size, heats))
    return bl, parts


def centre_of(box):
    return (box[0] + box[1]) / 2, (box[2] + box[3]) / 2


def pieces(whole):
    """The blast in its three shapes' pieces, each part cut along the shapes' edges and moved onto its shape's middle:
    {shape: [objects]}."""
    out = {}
    for shape, box in PIECES:
        cx, cy = centre_of(box)
        parts = []
        for obj in whole:
            xs, ys = [v.co.x for v in obj.data.vertices], [v.co.y for v in obj.data.vertices]
            if max(ys) <= box[2] or min(ys) >= box[3]:
                continue
            piece = zf.cut_open(obj, (min(xs) - 1.0, max(xs) + 1.0, box[2] if shape != 24 else -99.0,
                                      box[3] if shape != 22 else 99.0))  # (across, and at the egg's ends, uncut)
            if piece is not None:
                piece.name = "%s_o%d" % (obj.name, shape)
                piece.data.transform(Matrix.Translation((-cx, -cy, 0.0)))
                parts.append(piece)
        out[shape] = parts
    return out


def cfg_lines(height):
    """The models.cfg lines: [model lines], [shot lines]."""
    models, shots = [], []
    what = {22: "the blast's top (one blast in three)", 23: "its middle", 24: "its bottom"}
    for shape, box in PIECES:
        name = "shot_plasmastorm_%d" % shape
        models.append("model %-20s shots/%s.glb origin" % (name, name))
        if shape == 23 and GLOW is not None:
            size, strength, colour = GLOW
            glow = "glow=%d:%.2f:%d" % (size, strength, colour)
        else:
            glow = "glow=1:0"
        shots.append("shot options %d %-20s height=%.2f %-30s # %s" % (shape, name, -(height + TOP_UNDER), glow,
                                                                        what[shape]))
    return models, shots


def build():
    options = k.args()
    only = set(options["only"].split(",")) if "only" in options else None
    outdir = options.get("outdir", kit.OUTDIR)
    sheets = options.get("check")
    k.reset()
    bl, whole = build_whole()
    whole = triangulate(whole)
    bpy.context.view_layer.update()
    height = max(v.co.z for o in whole for v in o.data.vertices)
    print("== the blast whole: middle %.2f %.2f, %d flames, %d triangles, height %.2f" % (
        *bl.middle, len(whole) - 1, mk.triangles(whole), height))
    if "cfg" in options:
        models, shots = cfg_lines(height)
        with open(options["cfg"], "a") as out:
            out.write("\n".join(models + shots) + "\n")
    if sheets:
        mask = [[bool(np.isfinite(v)) for v in row] for row in bl.S]
        mk.compare("the blast whole (option shapes 22 23 24)", mk.coverage(whole, 65, 75, centre=(1.5, -13.5)), mask)
    if "preview" in options:
        # (copies moved onto the egg's middle for the views: moving the whole there and back would change its points'
        # last bits, and the GLBs must be the same with or without --preview)
        bpy.context.scene.view_settings.view_transform = "Standard"
        copies = []
        for o in whole:
            c = o.copy()
            c.data = o.data.copy()
            bpy.context.scene.collection.objects.link(c)
            c.data.transform(Matrix.Translation((-1.5, 13.5, 0.0)))
            copies.append(c)
        view(options["preview"] + "plasmastorm_whole", copies, size=(65, 75))
        for c in copies:
            mesh = c.data
            bpy.data.objects.remove(c)
            bpy.data.meshes.remove(mesh)
    cut = pieces(whole)
    for o in whole + [o for parts in cut.values() for o in parts]:
        o.hide_render = True
    for shape, parts in cut.items():
        name = "shot_plasmastorm_%d" % shape
        if only is not None and name not in only:
            continue
        for o in parts:
            o.hide_render = False
        bpy.context.scene.view_settings.view_transform = "Standard"
        bpy.context.view_layer.update()
        mk.report(name, parts, os.path.join(outdir, name + ".glb"))
        if "preview" in options and "pieces" in options:
            view(options["preview"] + name, parts, size=(65, 28))
        for o in parts:
            o.hide_render = True


if __name__ == "__main__":
    build()
