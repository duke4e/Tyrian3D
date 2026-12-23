"""FLEET's lamp gun (sheet K sprite 278, 2x2: enemy 706 of episode 3, FLEET, sky and top layers; one frame, not animated)
and CAMANIS' two white sparks (K 124 and K 125, 1x1: enemies 1002 and 1001 of episode 3, CAMANIS' random enemies,
falling at 2 and 3 pixels a tick, armour 0), polished (2026-10-22, round 36; they replace wave3_o_machines.py's
k_lampgun() and wave3_o.py's spark_dot() and spark_glint()). models.cfg: model k_lampgun enemies/k_lampgun.glb,
sprite k 278 k_lampgun yaw=0 glow=12:0.22:125:0.5:-7.5 (the lamp); model spark_dot enemies/spark_dot.glb, model
spark_glint enemies/spark_glint.glb, sprite k 124 spark_dot yaw=0 glow=10:0.35, sprite k 125 spark_glint yaw=0 (no
glow= since 2026-12-22, see below).

THE LAMP GUN: the sprite is two others' pixels put together (as K 281, the turret, is): its rows 0-13 are the
pincer machine's crossbar (the whole's rows 28-41 of K 153 above K 191, its lamp lit as in frame 193) upside down,
its outline drawn dark red (0x70) instead of black: the lamp in its housing, the knuckles, two short legs pointing up
the screen (columns 1-3 and 21-23 of rows 0-10), the stubs of the machine's arms and neck where it meets the block
(row 13); its rows 14-27 are FLEET's claw block's block (K 283's rows 0-13, polish_k_clawblock.py) upside down, but
for its middle and its flanges: a salmon bracket where the claw block has its window (columns 9-15 of rows 15-26: a
bar across at rows 16-17, two bars down from it to the roof's tip, a grey spine between them, dark red gaps), tan
window frames where it has its flanges (columns 2-4 and 19-21 of rows 15-18 and 20-23, grey panes), the two small
dark blue lamps by the roof (columns 4 and 19 of row 24). Enemy 706's launch type is 710 (K 171, FLEET's small
fireball, polish_fleet_fireball.py), its launch frequency 0 until FLEET's event 31 gives it one: from the clock 1672
on it lets fall strings of them.
Built from its families' parts: polish_pincer_boss.crossbar() (its 193 lamp; without its knuckles and legs since
2026-12-19, see below) mirrored up the screen (y -> 14 - y); polish_k_clawblock's roof and its block's prism (here
without the window: polish_k_clawblock.block() cuts one) mirrored across y = 0; the bracket and the window frames
bevelled prisms on its top. Its underside at z -0.6 (the game centres sky and top enemies in height).

THE SPARKS (K 124, K 125): a white bead (columns 4-7 of rows 5-8: white-hot in its middle, light grey round it) and a
four-pointed glint (columns 4-8 of rows 4-8: a white core, short points up, down and to the sides, pale grey round
them): a glowing ball, lit a little lighter towards the sun; a glowing core with four tapering points (lofted diamonds)
on a pale glowing bead (the sprite's dim octagon round them). Their sprites are 1x1 (12 x 14), the origin their middle (pixel edge 6, 7).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up; the lamp gun's origin its sprite's
centre (pixel 12, 14): column c's left edge x = c - 12, row r's top edge y = 14 - r.

Replaces wave3_o_machines.py's k_lampgun() and wave3_o.py (the sparks: all it built), with polish_pincer_boss.py
replacing the rest of wave3_o_machines.py: delete wave3_o.py, wave3_o_machines.py and wave3_o_art.py (read only by
them), and take wave3_o_kit.py's "import wave3_o_art as art" and its build helpers (K, model, whole, run, char_rows,
at) out (wave3_q_kit and wave3_u_kit use only its cutting, mirroring, joining and budget helpers).

2026-12-19, the visual critic's finding on rule 414 (export/critic/findings/models_0387.jsonl; the board
export/critic/fixes/fire/models/page_0411.png): "The two prongs beside the lamp are short, fat, rounded pods with a
peg on top; the sprite's are tall thin blades that flare outward to points well above the lamp, edged in dark red. The
body is dark matt charcoal ...; the sprite's is light steel with white ribs down its middle. The red bracket is a frame
round a grey rod; the sprite's is two red legs." The pincer machine's knuckles, legs and feet are taken out of the
crossbar here (polish_pincer_boss.py itself is unchanged) and prongs() builds the sprite's own: a thin ridged blade
from the foot (row 11) to a point at the sprite's top edge (columns 1-2 and 22-23), the short arm from its foot to the
lamp's housing (rows 8-9), the spur beside it (column 4 of rows 5-7), all on a low dark red plinth a pixel wider than
they are: the sprite's dark red outline. ribs() adds the block's white ribs (columns 7 and 17 of rows 15-24, broken at
row 21, a paler step inside each, a darker channel outside). bracket(): no bar across: two legs, each two pixels wide at
its head (rows 16-17) and one below, on a near black field (the sprite's 0x70 round them), the spine between them
thinner, lower and mid grey. 15 materials (kpin_rib, the ribs' and the blades' lit facets', is the fifteenth: none
left, so the plinth is the lamp's darkest red, 0x72, not the sprite's 0x70).

2026-12-22, the model critic's marks on spark_glint (5.1: a small grey ball; then 4: "a grey hard-edged halo disc behind a
ragged star"): the disc was the halo of its models.cfg line (glow=10:0.35: a dot this faint shows its edge), so the line
has none now; the star is a small round core (GLINT_R) and four clean thin rays, longer up and down (GLINT_RAYS). The
core is brighter than white (spark_hot 2.0), so the game's bloom puts a soft light round it that fades to nothing; being
white, it cannot burn out to another colour. k_lampgun and spark_dot are unchanged.

2026-12-23, the critic of the views (CAMANIS: "bright steel round a red lamp in 2D, brown-grey round a yellow one in 3D"):
the block's three greys are a shade lighter, hardly metallic and carry a little light of their own; the lamp's bands glow
half as strongly, so they keep their reds and orange, and its models.cfg glow= is red.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes against
enemy_K.png), --preview <prefix>, --only <model,...>.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_k_clawblock as clawblock  # noqa: E402
import polish_k_pod as kp  # noqa: E402
from polish_k_pod import triangulate, mirror_y  # noqa: E402
import polish_pincer_boss as pb  # noqa: E402

# --- The lamp gun ---------------------------------------------------------------------------------------------------
FOOT_Y = 0.6                      # the legs end here in the machine's frame (the sprite's top edge once turned)
# The prongs (K 278's frame; the left one, the right one mirrored about the machine's axis and cut at the sprite's
# edge). The blade's sections (y, x0, x1, the ridge's x, the shoulders' height, the ridge's) and its tip; the arm from
# its foot to the lamp's housing (x0, x1, y0, y1, top); the spur beside it (x0, x1, y0, y1, its top at y0 and at y1);
# the web between blade and spur (x0, x1, y0, y1, top); the dark red plinth under them all (its plan, its top).
BLADE = [(2.6, -11.0, -9.0, -10.0, 1.0, 1.6), (3.6, -11.0, -9.0, -10.0, 1.9, 2.8), (6.0, -11.0, -9.0, -10.0, 2.1, 3.0),
         (10.8, -11.0, -9.0, -10.0, 1.7, 2.5), (12.4, -10.2, -9.0, -9.6, 1.4, 2.0), (13.6, -9.85, -9.15, -9.5, 1.0, 1.3)]
BLADE_TIP = (-9.5, 13.95, 0.6)
PRONG_ARM = (-9.2, -5.4, 3.9, 6.1, 2.6)
PRONG_SPUR = (-8.0, -7.0, 5.8, 9.0, 2.3, 1.3)
PRONG_WEB = (-9.2, -7.8, 5.8, 8.8, 0.9)
PRONG_EDGE = [(-11.6, 1.7), (-7.3, 1.7), (-7.3, 5.5), (-5.2, 5.5), (-5.2, 7.7), (-6.4, 7.7), (-6.4, 9.6),
              (-8.4, 9.6), (-8.4, 13.98), (-10.5, 13.98), (-10.5, 12.3), (-11.6, 11.6)]
EDGE_Z = 0.35
EDGE_RED = 0x72                   # (the lamp's darkest band, lighter than the sprite's 0x70: the plinth's margin is
#                                   narrower than the sprite's pixel instead; no material left for a 0x70)
# The salmon bracket (K 278's frame): the legs' heads (x ranges, y0, y1: rows 16-17), the legs down from them (x
# ranges) to y, the grey spine between them, the dark field under them (x0, x1, y0, y1: the sprite's 0x70 round the
# legs, here the housing's near black); how proud of the block's top the legs, the spine and the field are; the legs'
# tops are the lighter salmon above LEG_LIGHT.
BRACKET_HEADS = ([(-2.0, 0.0), (1.0, 3.0)], -4.0, -1.9)
BRACKET_LEGS = [(-2.0, -1.0), (2.0, 3.0)]
BRACKET_Y = (-13.2, -1.9)
SPINE = (0.12, 0.88, -13.0, -5.0)
FIELD = (-3.0, 4.0, -12.6, -1.0)
BRACKET_UP, SPINE_UP, FIELD_UP = 0.5, 0.22, 0.06
LEG_LIGHT = -7.2
# The block's ribs (the left ones; mirrored about the machine's axis): the white rib, the paler step inside it, the
# darker channel outside it (x0, x1, how proud of the block's top); the stretches they run along (y0, y1: rows 15-20
# and 22-24).
RIB, RIB_STEP, RIB_CHANNEL = (-5.0, -4.0, 0.5), (-4.0, -3.15, 0.22), (-6.0, -5.0, 0.04)
RIB_RUNS = [(-6.95, -1.0), (-10.9, -8.0)]
# The tan window frames (the left ones; mirrored): x0, x1, y0, y1; their panes inset.
WINDOWS = [(-10.0, -7.0, -5.0, -1.0), (-10.0, -7.0, -10.0, -6.0)]
PANE_IN = 0.8
LAMPS = [(-7.5, -10.35), (7.5, -10.35)]   # the dark blue lamps by the roof (columns 4 and 19 of row 24)


def lampgun_materials():
    m = pb.materials()
    glow = k.level_palette()

    def pale(name, index, roughness=0.42):
        return k.material(name, palette=index, metallic=0.12, roughness=roughness, emission=glow[index],
                          emission_strength=0.12)
    m["hi"], m["slot"] = m["light"], m["dark"]           # (at most 15 materials: the crossbar's shades merged)

    def mat(name, index, metallic=0.5, roughness=0.34):
        return k.material(name, palette=index, metallic=metallic, roughness=roughness)
    m.update({
        "slot_floor": mat("kpin_slot_floor", 0x06), "lamp": mat("kpin_bluelamp", 0x31, 0.2, 0.15),
        "tan": mat("kpin_tan", 0x1b, 0.45, 0.34), "tan_light": mat("kpin_tan_light", 0x1d, 0.45, 0.3),
        "salmon": mat("kpin_salmon", 0x46, 0.35, 0.32),
        "salmon_light": mat("kpin_salmon_light", 0x4a, 0.35, 0.3),
        # the block's white ribs and the blades' lit facets: barely a metal, so they show their palette colour (the
        # family's bright steel, metallic 0.55, shows a 0x0d as a mid grey from above)
        "rib": mat("kpin_rib", 0x0e, 0.15, 0.4),
        # the machine's light steel (2026-12-23): the pincer boss's shades, but hardly metallic and with some of their own
        # light, as metal mirrors the game's dark sky
        "grey": pale("kpin_grey", 0x0a), "side": pale("kpin_side", 0x07, 0.5), "light": pale("kpin_light", 0x0d),
    })
    m["hi"] = m["light"]
    # The lamp redder: its yellow and white only at its very middle (they burn out to a yellow ball)
    for index in range(0x70, 0x80):
        m[("core", index)] = k.material(f"kpin_red_{index:x}", palette=index, metallic=0.0, roughness=0.3,
                                        emission=glow[index], emission_strength=0.5 + 0.05 * (index - 0x70))
    return m


def block(m):
    """polish_k_clawblock's block without its window, its roof, the blue lamps; turned across y = 0 (K 278's rows
    14-27)."""
    x0, x1, y0, y1, r, top, bev = clawblock.BLOCK
    body = mk.prism("lg_block", clawblock.rect(x0, x1, y0, y1, r, 64), 0.0, top, m["grey"])
    mk.bevel(body, bev, 3, 30)
    mk.shade(body, 35)
    mk.paint(body, lambda c, n: m["light"] if (0.3 < n.z < 0.8 and n.y > 0.3) else m["side"] if n.z < 0.3 else None)
    before = set(mk.meshes())
    clawblock.roof(m)
    roof = [o for o in mk.meshes() if o not in before]
    parts = [body] + roof
    for i, (x, y) in enumerate(LAMPS):
        lamp = mk.dome(f"lg_bluelamp{i}", (x, -y), (0.6, 0.45, 0.35), top - 0.1, m["lamp"], 16, 4)  # (turned below)
        k.smooth(lamp, 60)
        parts.append(lamp)
    for obj in parts:
        mk.apply(obj)
    mirror_y(parts)
    return parts


def strip(a, b, y0, y1):
    """A plan from y0 up to y1 with corners where the roof's facet begins (so the top follows it)."""
    ya = -clawblock.ROOF[0][1]
    ys = [y0] + [y for y in (ya - 0.05, ya + 0.05) if y0 < y < y1] + [y1]
    return [(a, y) for y in ys] + [(b, y) for y in reversed(ys)]


def on_roof(name, plan, up, mat):
    """A plan standing up proud of the block's top and of the roof behind it."""
    return mk.wedge(name, list(reversed(plan)), 0.0, lambda x, y: roof_top(y) + up, mat,
                    bottom=lambda x, y: roof_top(y) - 0.6)


def bracket(m):
    """The salmon bracket on the block's top: two legs down to the roof's tip, each wider at its head, on a dark
    field; the grey spine between them."""
    parts = []
    heads, hy0, hy1 = BRACKET_HEADS
    for i, ((a, b), (ha, hb)) in enumerate(zip(BRACKET_LEGS, heads)):
        leg = on_roof(f"lg_bracket_leg{i}", strip(a, b, BRACKET_Y[0], hy0 + 0.3), BRACKET_UP, m["salmon"])
        head = mk.box(f"lg_bracket_head{i}", ha, hb, hy0, hy1, roof_top(hy0) - 0.6, roof_top(hy0) + BRACKET_UP,
                      m["salmon"])
        parts += [leg, head]
    a, b, c0, c1 = SPINE
    spine = on_roof("lg_spine", strip(a, b, c0, c1), SPINE_UP, m["grey"])
    parts.append(spine)
    for obj in parts:
        mk.bevel(obj, 0.2, 2, 30)
        mk.shade(obj, 35)
    for obj in parts[:-1]:
        mk.paint(obj, lambda c, n: m["salmon_light"] if (n.z > 0.8 and c.y > LEG_LIGHT) else None)
    x0, x1, y0, y1 = FIELD
    field = on_roof("lg_bracket_field", strip(x0, x1, y0, y1), FIELD_UP, m["dark"])
    parts.append(field)
    return parts


def ribs(m):
    """The block's white ribs either side of the bracket: a bevelled rib, a paler step inside it, a darker channel
    outside it, in two stretches."""
    parts = []
    for side in (-1, 1):
        def X(x):
            return x if side < 0 else 2 * pb.AXIS - x
        for i, (y0, y1) in enumerate(RIB_RUNS):
            for key, (a, b, up), mat in (("rib", RIB, m["rib"]), ("step", RIB_STEP, m["light"]),
                                         ("channel", RIB_CHANNEL, m["side"])):
                xa, xb = sorted((X(a), X(b)))
                obj = on_roof(f"lg_{key}{side}{i}", strip(xa, xb, y0, y1), up, mat)
                if key != "channel":
                    mk.bevel(obj, 0.18, 2, 30)
                    mk.shade(obj, 35)
                parts.append(obj)
    return parts


def prongs(m):
    """The two prongs beside the lamp: a thin ridged blade up to a point at the sprite's top edge (its inner facet the
    lighter), the arm from its foot to the lamp's housing, the spur beside it, the dark web between them, on a dark red
    plinth a pixel wider (the sprite's outline)."""
    parts = []
    for side in (-1, 1):
        def X(x):
            return x if side < 0 else 2 * pb.AXIS - x
        rings = [[Vector((X(x0), y, pb.BAR_Z[0])), Vector((X(x0), y, zs)), Vector((X(xr), y, zr)),
                  Vector((X(x1), y, zs)), Vector((X(x1), y, pb.BAR_Z[0]))] for y, x0, x1, xr, zs, zr in BLADE]
        tx, ty, tz = BLADE_TIP
        blade = k.loft(f"lg_blade{side}", rings, m["light"], end_point=(X(tx), ty, tz))
        k.smooth(blade, 30)
        mk.paint(blade, lambda c, n, side=side: m["side"] if n.z < 0.3 else m["rib"] if n.x * side < 0 else None)
        x0, x1, y0, y1, top = PRONG_ARM
        xa, xb = sorted((X(x0), X(x1)))
        arm = mk.box(f"lg_prong_arm{side}", xa, xb, y0, y1, pb.BAR_Z[0], top, m["grey"])
        x0, x1, y0, y1, top0, top1 = PRONG_SPUR
        xa, xb = sorted((X(x0), X(x1)))
        spur = mk.wedge(f"lg_prong_spur{side}", [(xa, y0), (xb, y0), (xb, y1), (xa, y1)], pb.BAR_Z[0],
                        lambda x, y: top0 + (top1 - top0) * (y - y0) / (y1 - y0), m["grey"])
        for obj in (arm, spur):
            mk.bevel(obj, 0.25, 2, 30)
            mk.shade(obj, 35)
            mk.paint(obj, lambda c, n: m["light"] if n.z > 0.8 else m["side"] if n.z < 0.3 else None)
        x0, x1, y0, y1, top = PRONG_WEB
        xa, xb = sorted((X(x0), X(x1)))
        web = mk.box(f"lg_prong_web{side}", xa, xb, y0, y1, pb.BAR_Z[0], top, m["side"])
        # the plinth: the right one ends just inside the sprite's edge (the sprite has no outline there)
        plan = [(min(X(x), 11.95), y) for x, y in PRONG_EDGE]
        if side > 0:
            plan.reverse()
        edge = mk.prism(f"lg_prong_edge{side}", plan, pb.BAR_Z[0], EDGE_Z, m[("core", EDGE_RED)])
        parts += [blade, arm, spur, web, edge]
    return parts


def roof_top(y):
    """The block's top along the bracket (K 278's frame): flat over the block, then down the roof's back facet."""
    z0, z1 = clawblock.ROOF_Z
    top = clawblock.BLOCK[5]
    ya, yb = -clawblock.ROOF[0][1], -clawblock.ROOF[2][1]       # the roof's front (y -10) and back (y -13.75)
    if y >= ya:
        return top
    return z0 + (z1 - z0) * (y - ya) / (yb - ya)


def windows(m):
    """The tan window frames where the claw block has its flanges: bevelled frames, grey panes."""
    top = clawblock.BLOCK[5]
    parts = []
    for sign in (1, -1):
        for i, (x0, x1, y0, y1) in enumerate(WINDOWS):
            xa, xb = sorted((x0 if sign < 0 else -x1, x1 if sign < 0 else -x0))   # (the block's axis is x = 0)
            frame = mk.box(f"lg_window{sign}{i}", xa, xb, y0, y1, top - 0.5, top + 0.5, m["tan"])
            mk.bevel(frame, 0.25, 2, 30)
            mk.shade(frame, 35)
            mk.paint(frame, lambda c, n: m["tan_light"] if n.z > 0.8 else None)
            pane = mk.box(f"lg_pane{sign}{i}", xa + PANE_IN, xb - PANE_IN, y0 + PANE_IN, y1 - PANE_IN, top,
                          top + 0.6, m["grey"])
            parts += [frame, pane]
    return parts


def lampgun(m):
    made = pb.crossbar(m, lit=True, prefix="lg_bar", foot_y=FOOT_Y, knee=False)
    bar = []
    for obj in made:
        # the pincer machine's knuckles, legs and feet are not this sprite's: prongs() builds its blades
        if obj.name.startswith(("lg_bar_knuckle", "lg_bar_leg", "lg_bar_foot")):
            mesh = obj.data
            bpy.data.objects.remove(obj)
            bpy.data.meshes.remove(mesh)
        else:
            bar.append(obj)
    mirror_y(bar)
    mk.transform(bar, Matrix.Translation((0.0, 14.0, 0.0)))
    parts = bar + prongs(m) + block(m) + bracket(m) + ribs(m) + windows(m)
    for obj in parts:
        mk.apply(obj)
    return parts


# --- The sparks -----------------------------------------------------------------------------------------------------
DOT = ((0.0, 0.0, 1.6), 1.75)                    # the bead: centre, radius
# The glint: its core's centre and radius; its rays (direction, how far they reach) and their section.
GLINT, GLINT_R = (0.5, 0.5, 1.6), 1.4
GLINT_RAYS = [((0, 1, 0), 3.7), ((0, -1, 0), 3.7), ((1, 0, 0), 2.8), ((-1, 0, 0), 2.8)]
GLINT_SECTION = [(0.0, 0.4), (0.3, 0.24), (0.7, 0.12)]      # (share of the way from inside the core to the point, half width)


def spark_materials():
    glow = k.level_palette()

    def lit(name, index, strength, alpha=None):
        extra = {} if alpha is None else {"alpha": alpha}
        return k.material(name, palette=index, metallic=0.0, roughness=0.25, emission=glow[index],
                          emission_strength=strength, **extra)
    return {"white": lit("spark_white", 0x0f, 0.62), "pale": lit("spark_pale", 0x0b, 0.45),
            "grey": lit("spark_grey", 0x08, 0.32), "hot": lit("spark_hot", 0x0f, 2.0), "beam": lit("spark_beam", 0x0f, 1.0)}


def spark_dot(m):
    (cx, cy, cz), r = DOT
    ball = k.ellipsoid("spark_dot", (cx, cy, cz), (r, r, r), m["pale"], 24, 12)
    from polish_orb_red import band_split
    band_split(ball, [Vector((v.co.x - cx, v.co.y - cy, v.co.z - cz)).normalized().dot(Vector((-0.35, 0.35, 1.0))
                                                                                       .normalized())
                      for v in ball.data.vertices], [(-9.0, m["grey"]), (0.15, m["pale"]), (0.6, m["white"])])
    k.smooth(ball, 80)
    return [ball]


def spark_glint(m):
    """A small round white-hot core and four clean thin rays, longer up and down. Its light is the game's own bloom round
    a core brighter than white: soft, with no edge (no glow= on its line)."""
    core = k.ellipsoid("glint_core", GLINT, (GLINT_R,) * 3, m["hot"], 16, 8)
    k.smooth(core, 80)
    parts = [core]
    centre = Vector(GLINT)
    for i, (d, reach) in enumerate(GLINT_RAYS):
        d = Vector(d)
        u, v = Vector((d.y, d.x, 0.0)), Vector((0.0, 0.0, 1.0))
        foot = GLINT_R * 0.7
        rings = [[centre + d * (foot + (reach - foot) * t) + (u * math.cos(math.pi * j / 3) + v * math.sin(math.pi * j / 3)) * w
                  for j in range(6)] for t, w in GLINT_SECTION]
        ray = k.loft(f"glint_ray{i}", rings, m["beam"], cap_start=False, end_point=centre + d * reach)
        k.recalc_normals(ray)
        parts.append(k.smooth(ray, 60))
    return parts


# --- Main -----------------------------------------------------------------------------------------------------------
MODELS = [("k_lampgun", 278, True), ("spark_dot", 124, False), ("spark_glint", 125, False)]


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    sheet = None
    if "check" in options:
        sheets = options["check"]
        sheet = os.path.join(sheets, "enemy_K.png") if os.path.isdir(sheets) else sheets
    for name, sprite, large in MODELS:
        if only and name not in only:
            continue
        k.reset()
        if name == "k_lampgun":
            parts = lampgun(lampgun_materials())
        elif name == "spark_dot":
            parts = spark_dot(spark_materials())
        else:
            parts = spark_glint(spark_materials())
        triangulate(parts)
        bpy.context.view_layer.update()
        bpy.context.scene.view_settings.view_transform = "Standard"
        w, h = (24, 28) if large else (12, 14)
        if sheet:
            mk.compare("%s (K %d)" % (name, sprite), mk.coverage(parts, w, h), k.sprite_mask(sheet, sprite, large))
        obj = pb.fw.join(parts, name)
        obj.data.name = name
        mk.report(name, [obj], os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, [obj], size=(w, h), scale=16 if large else 24)


if __name__ == "__main__":
    build()
