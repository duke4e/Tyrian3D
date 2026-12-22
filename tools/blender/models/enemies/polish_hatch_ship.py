"""The grey shield-shaped ship of the asteroid levels (sheet S sprite 93, 2x2: 24 x 28 pixels; ASTEROID?'s enemy 459
of episode 1, sky; MINEMAZE's enemy 590 of episode 1, sky and ground; GAUNTLET's of episode 3, AST ROCK's and
ASTEROIDS' of episode 5, sky; its animation 93 131 131 131 93, played when it fires: the hatch opens on a red eye
and shuts again), polished (2026-10-21; it replaces wave2_g.py's hatch_ship(), a hull inflated from the sprite's
outline with tubes laid on for its frame and ribs, which showed the hatch open all the time). models.cfg:
sprite s 93 hatch_ship yaw=0 (the hatch shut, as the ship is when it doesn't fire); model hatch_ship_131
enemies/hatch_ship_131.glb and frame s 131 hatch_ship_131 (the hatch open on the eye; no other enemy shows sheet S's
93 or 131). Only two sprites: no frame between shut and open to model.

S 131 is S 93's pixels but in the hatch (columns 10-13 of rows 9-12, the eye) and the shades round it (the hood's rim,
rows 8-13, the shoulder ridges, columns 7 and 16, and the keel's top, rows 16-17), one to two shades lighter: the
eye's light (and two pixels of the top rim, columns 10-11 of row 3, a shade darker). No other sprite is these pixels
mirrored or in other ramps.

As the sprites and their 4x upscales draw it (symmetric about the sprite's middle, x = 0): a shield of grey armour
(ramp 0) in a near-black outline, its top edge straight (row 2) with an ear at each corner (columns 3-4 and 19-20 of
row 1), its sides straight (columns 2 and 21) down to row 15 with a notch at row 14, then tapering on the diagonal
to the keel's width (columns 8-15 of rows 21-23) and to a point (row 27). Its upper half is a tray: a raised rim
along the top edge (row 3, lit) and down the sides (columns 3-4 and 19-20, the left lit, the right in shadow) round
a recessed panel (05); in the middle of the panel a hood (columns 9-14 of rows 7-13), its brow lit (row 8), round a
socket, the hatch (columns 10-13 of rows 9-11): dark when it is shut (93), a red eye glowing orange in its middle
when open (131); two prongs reach up the screen from the brow (columns 10 and 13 of rows 5-7). A red light burns on
each ear (columns 4-5 and 18-19 of rows 2-3). Below the panel two shoulder plates angle out to the notches (columns
3-7 of rows 12-18, a lit ridge down their inner edges at columns 7 and 16), and down the middle runs the keel
(columns 9-14 of rows 13-26, lit down its left), a blue glass canopy set into it (columns 10-13 of rows 19-24).

Built as a CAD modeller would (polish_machine_kit): the hull a prism of its plan (the outline's steps cut through
their middles), the tray's panel and the lower hull cut down into it with an exact boolean (the rim is what is
left), its edges bevelled, the lower hull beside the keel as dark (03) as the sprites draw it; the hood a bevelled
block, its top sloping down to its lower edge, the socket cut into it; the prongs and the shoulder plates (wedges
sloping out from their ridges) laid on and bevelled; the keel lofted down the screen (a rounded crest on a foot sunk
into the deck, its top end rounded off to the gap under the hood, lowering to the tip); the canopy a dark blue block
set into it; the lights red glass domes on the ears. The hatch shut: two dark lids meeting across the socket (93); open: the lids
drawn back into the hood and the eye, a red glass ball, its heat in bands of the sprite's shades
(polish_orb_red.band_split), glowing well under 1 (the game's bloom adds to it), its light baked into the hood's
and the keel's shades a shade lighter, as the sprite draws it. Both frames have the same shapes but the hatch, and
the same bounds. A flying ship: flat underneath (the camera never sees its belly), 4.8 pixels high, centred in
height by the game (on MINEMAZE's ground layer it hovers).

Edged and shaded (2026-12-19, the critic's finding on rule 191: "tray, wings and hood are large flat faces of one grey
each, and the keel is glossy black with a bright blue oval; the sprite is mid-grey throughout, tray and wings shaded
and edged in lighter grey, its canopy a dark blue block"). Nothing moved; the shapes are the same but the canopy:
- The rim's rounded edges are painted: round the panel lighter than its top (0b), along the outside darker (05), as
  the sprite's rim is two pixels wide, 05 outside and 08-09 inside. The panel is 07 for 05: recessed, it read 44 on
  the critic's board where the sprite's is 69.
- The shoulder plates' tops are 05 (they catch the light: 06 read lighter than the sprite's), their rounded edges
  light (the ridge along the inner edge, the sprite's lit columns 7 and 16), their walls dark.
- The hood is 0c (0d open) for 0a (0b): it read 89 where the sprite's brow is 114; beside the socket it is a shade
  darker and under it darker again (rows 8, 9-11 and 12 of the sprite).
- The keel is matt (metallic 0.25, roughness 0.5 for 0.55 and 0.3): its rounded crest mirrored the dark sky and read
  black. Its shades are as they were (07, 08 open).
- The canopy was a glass ball glowing 0.3 in a light blue (a bright blue oval); it is a bevelled block now (CANOPY:
  columns 10-13 of rows 19-24, its lower corners cut as the sprite's last row is two pixels), dark blue (93, glowing
  0.15), matt (its top is a small flat face), standing 0.45 over the keel's crest and following it down.
The prongs take the edges' material (0b for 09): 14 materials with the hatch open, 11 shut.

2026-12-22, the model critic's mark (4.9: a flat relief of its sprite, the parts at one height): the ship has a boat's
heights now. Its hull is one solid (hull(), polish_ring_machine.relief): the tray's rim a crest falling away outwards to a
low edge, the panel sunk between, the lower hull a crown rising to the keel. On it cooling ribs, the hood as the highest
mass with a deep socket, two round barrels out of its brow, the shoulder plates as slanting wings, the keel falling to its
tip, a dome of dark blue glass in a frame with a bar over it, the red lamps as domes on pylons. So that parts at such
heights stay where the sprite draws them, they are moved along the camera's sight (polish_fleet_walker.shear_to_camera)
about PIVOT_Z.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; origin at the
sprite's centre (pixel 12, 14): column c's left edge is x = c - 12, row r's top edge y = 14 - r.

Replaces wave2_g.py's hatch_ship() (its "S 93: the hatch ship" section's @model("hatch_ship", "S", 93) registration
and hatch_ship(), and the hatch_ship lines of its docstring; NOT rounded_rect(), which deli_tower_tl() uses too) and
wave2_g_art.py's S93 and S131 (nothing else reads them): remove them so that they don't overwrite these models.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each frame's silhouette
against enemy_S.png), --preview <prefix>, --only <name,...>.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402
from polish_orb_red import band_split  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402
from polish_ring_machine import relief, round_edge  # noqa: E402
from polish_fleet_walker import shear_to_camera, TAN_T  # noqa: E402

# The hull's plan, its right half from the tip up (the left half is its mirror image): the outline's steps cut
# through their middles; the notch at row 14; the ear at the top corner (columns 19-20 of row 1).
HALF_PLAN = [(0.0, -13.95), (1.15, -13.75), (3.8, -10.3), (3.95, -7.35), (4.55, -6.95), (9.65, -1.85), (10.0, -1.3),
             (9.35, -0.5), (10.0, 0.3), (10.0, 11.45), (9.6, 12.35), (8.85, 12.95), (7.15, 12.95), (6.7, 12.05)]
# Heights (2026-12-22: a boat's, see the docstring): the hull's edge all round; the tray's rim, its crest RIM_CREST wide
# along the panel, sloping out and down from there to the edge; the panel's floor and how wide the wall down to it is;
# the lower hull's crown, rising from the edge over CROWN_OVER pixels.
EDGE_Z, RIM_TOP, RIM_CREST, DECK, WALL = 1.5, 5.0, 0.7, 2.9, 0.75
CROWN_Z, CROWN_OVER = 3.4, 5.5
EDGE_BEVEL = 0.22
PIVOT_Z = 2.6                   # the height the camera sees where it stands (sheared: see build_frame())
# The tray's panel inside the rim (x half-width, its top edge, corner radius); where the rim runs out (y from, to).
PANEL = (6.85, 10.55, 1.3)
RIM_ENDS = (-1.5, 1.0)
LOWER_Y = -0.15                 # below this the deck is the lower hull's, darker
# The cooling ribs on the panel either side of the hood: x from the middle (from, to), their rows' y, half their
# thickness, how high they stand.
RIBS = (3.95, 6.2, (3.7, 5.2, 6.7, 8.2), 0.34, 0.75)
# The hood: plan (x0, x1, y0, y1, corner radius), top, bevel; the socket (x0, x1, y0, y1, radius) and its floor.
HOOD = (-3.1, 3.1, 0.1, 6.85, 1.5)
HOOD_TOP, HOOD_SLOPE, HOOD_BEVEL = 7.3, 0.22, 0.9     # its top falls by HOOD_SLOPE a pixel from the brow down
SOCKET = (-2.05, 2.05, 1.55, 5.35, 1.0)
SOCKET_FLOOR = 5.0
# The prongs, two short barrels out of the brow (x of their middles; radius; from y to y; their axis' height).
PRONGS = [-1.5, 1.5]
PRONG_R, PRONG_Y, PRONG_Z = 0.72, (5.6, 9.35), 5.5
# The shoulder plates (the left one; mirrored): plan, the ridge's height and the outer tip's.
PLATE = [(-3.6, 2.85), (-9.4, -0.5), (-4.15, -4.0)]
PLATE_RIDGE, PLATE_TIP = 5.5, 2.3
# The keel (columns 9-14 of rows 15-26, a dark gap at row 14 between it and the hood): its half-width down the screen
# ((y, half-width), from its rounded top end to the tip), its top there and at the tip.
KEEL_WIDTH = [(-0.75, 0.9), (-0.95, 1.9), (-1.35, 2.6), (-2.1, 3.0), (-8.9, 3.05), (-10.2, 2.75), (-11.4, 2.1),
              (-12.4, 1.45), (-13.15, 0.8), (-13.4, 0.2)]
KEEL_TOP, KEEL_TIP_TOP = 6.3, 2.7
# The canopy (columns 10-13 of rows 19-24): a glass dome over a rounded rectangle, set into the keel's falling crest:
# its middle (y), radii (across, along, up), how square its plan is, how deep its foot is sunk, its lean (degrees).
CANOPY_Y, CANOPY_R, CANOPY_POWER, CANOPY_SINK, CANOPY_LEAN = -7.95, (1.95, 3.0, 1.75), 4.5, 0.25, 24.0
# The red lights on the ears: centre (x, y), radius, height.
LAMPS = [(-7.55, 11.55), (7.55, 11.55)]
LAMP_R, LAMP_H, PYLON = 1.0, 1.1, (1.45, 1.2, 5.2)   # (the pylon's radii below and above, its top)
# The eye (131): centre, radii; its heat: the hottest point (x, y) and the bands (lowest heat, index, glow).
EYE = ((0.0, 3.45, SOCKET_FLOOR + 0.35), (1.95, 1.8, 1.45))
EYE_HOT = (0.1, 3.6)
EYE_BANDS = [(-9.0, 0x73, None), (0.35, 0x75, 0.45), (0.62, 0x77, 0.6), (0.84, 0x7a, 0.75)]
# (the outer band, None, is the lights' red glass)
# The lids (93): their top, the seam between them (y), its width.
LID_TOP, LID_SEAM, LID_GAP = 5.7, 3.45, 0.3

# The frames: model, sprite, hatch open, the hood's and the keel's shades.
FRAMES = [("hatch_ship", 93, False, 0x0c, 0x07), ("hatch_ship_131", 131, True, 0x0d, 0x08)]


def plan():
    """The hull's whole plan, counter-clockwise: the right half up from the tip, the left half (its mirror image)
    down to it."""
    return HALF_PLAN + [(-x, y) for x, y in reversed(HALF_PLAN[1:])]


def rrect(x0, x1, y0, y1, r, segments=40):
    ring = mk.rounded_rect_ring(((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) / 2, (y1 - y0) / 2, r, 0.0, segments)
    return [(p.x, p.y) for p in ring]


def materials(frame):
    glow = k.level_palette()
    _, _, open_, hood, keel = frame

    def mat(name, index, metallic=0.55, roughness=0.34):
        return k.material(name, palette=index, metallic=metallic, roughness=roughness)

    def lit(name, index, strength, roughness=0.2, emission_index=None):
        return k.material(name, palette=index, metallic=0.0, roughness=roughness,
                          emission=glow[index if emission_index is None else emission_index],
                          emission_strength=strength)
    m = {
        "deck": mat("hatch_deck", 0x07),
        "rim": mat("hatch_rim", 0x09, roughness=0.36),
        "side": mat("hatch_side", 0x06, metallic=0.4, roughness=0.45),   # (matt: the game's light reads greys dark)
        "seam": mat("hatch_seam", 0x02, roughness=0.5),
        "hood": mat(f"hatch_hood_{hood:x}", hood, roughness=0.28),
        "edge": mat("hatch_edge", 0x0b, roughness=0.36),   # the prongs, and the rim's and the plates' rounded edges
        "plate": mat("hatch_plate", 0x0a, metallic=0.35, roughness=0.42),
        "keel": mat(f"hatch_keel_{keel:x}", keel + 2, metallic=0.25, roughness=0.5),   # matt: glossy, its crest read black
        "socket": mat("hatch_socket", 0x01, metallic=0.3, roughness=0.6),
        "lamp": lit("hatch_lamp", 0x73, 0.35, 0.2, 0x75),
        "canopy": lit("hatch_canopy", 0x92, 0.12, 0.14, 0x93),   # dark blue glass, lighter on the sprite's lit side
        "canopy_lit": lit("hatch_canopy_lit", 0x95, 0.22, 0.14, 0x95),
    }
    if open_:
        for _, index, strength in EYE_BANDS:
            m[("eye", index)] = m["lamp"] if strength is None else lit(f"hatch_eye_{index:x}", index, strength)
    else:
        m["lid"] = mat("hatch_lid", 0x02, metallic=0.6, roughness=0.3)
    return m


# --- The hull -------------------------------------------------------------------------------------------------------

def hull(m):
    """The hull: a solid over its plan (polish_ring_machine.relief): round the tray's panel a rim, its crest beside the
    panel, falling away outwards to the hull's low edge; below the tray the lower hull, a crown rising from the edge to
    the keel. Nothing of it stands up straight but the panel's walls and the edge itself."""
    hw, top, r = PANEL

    def panel(x, y):
        """How far outside the panel (it runs on below the tray)."""
        return mk.rounded_rect_distance(x, y - (top - 10.0), hw, 10.0, r)

    def height(x, y, d):
        crown = EDGE_Z + (CROWN_Z - EDGE_Z) * round_edge(d, CROWN_OVER)
        p = panel(x, y)
        if p < 0.0:
            tray = DECK + (RIM_TOP - DECK) * mk.smoothstep(-WALL, 0.0, p)
        else:
            t = max(0.0, p - RIM_CREST) / max(p + d - RIM_CREST, 1e-3)
            tray = EDGE_Z + 0.5 + (RIM_TOP - EDGE_Z - 0.5) * (1.0 - t ** 1.5)
        return crown + (tray - crown) * mk.smoothstep(RIM_ENDS[0], RIM_ENDS[1], y)

    def upper(field):
        return lambda x, y, d: field(x, y) if y > -1.6 else -9.0
    mats = {"top": m["deck"], "side": m["side"]}
    body = relief("hull", [plan()], height, mats, side="side", bottom=0.0, spacing=1.2, smooth_angle=42.0, band=0.8,
                  borders=[(upper(panel), -WALL), (upper(panel), 0.0), (upper(panel), RIM_CREST),
                           (lambda x, y, d: d, 0.75), (lambda x, y, d: d, 1.6), (lambda x, y, d: y, LOWER_Y)])
    # (the lines along the edge: without them its slope's triangles, up and down in turn, shone as a row of scallops)

    def pick(c, n):
        p = panel(c.x, c.y)
        if n.z < 0.1:
            return m["side"]
        if c.y < LOWER_Y:
            return m["seam"] if n.z < 0.3 else m["side"] if p > 0 or n.x > 0.12 else m["plate"]
        if p > RIM_CREST:
            return m["plate"]
        if p > -0.02:
            return m["edge"]
        return m["deck"] if p < -WALL else m["side"]
    mk.paint(body, pick)
    return body


def ribs(m):
    """Cooling ribs on the panel either side of the hood."""
    x0, x1, rows, half, up = RIBS
    out = []
    for side in (-1, 1):
        for i, y in enumerate(rows):
            a, b = sorted((side * x0, side * x1))
            rib = mk.box(f"rib{side}{i}", a, b, y - half, y + half, DECK - 0.2, DECK + up, m["rim"])
            mk.bevel(rib, 0.2, 1, 30)
            out.append(mk.shade(rib, 40))
    return out


def half_rrect(x0, x1, y0, y1, r, keep_below, cut, segments=10):
    """The part of a rounded rectangle below (keep_below) or above y = cut, counter-clockwise (cut between its
    straight sides)."""
    out = []
    if keep_below:
        corners = [(x0 + r, y0 + r, 180.0), (x1 - r, y0 + r, 270.0)]
        out.append((x0, cut))
    else:
        corners = [(x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, 90.0)]
        out.append((x1, cut))
    for cx, cy, a0 in corners:
        for i in range(segments + 1):
            a = math.radians(a0 + 90.0 * i / segments)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    out.append((x1, cut) if keep_below else (x0, cut))
    return out


# --- The hood, the socket and what is in it -------------------------------------------------------------------------

def hood(m):
    x0, x1, y0, y1, r = HOOD
    body = mk.wedge("hood", rrect(x0, x1, y0, y1, r), DECK - 0.5, lambda x, y: HOOD_TOP - HOOD_SLOPE * (y1 - y),
                    m["hood"])
    mk.bevel(body, HOOD_BEVEL, 2, 30)
    sx0, sx1, sy0, sy1, sr = SOCKET
    mk.boolean(body, mk.prism("socket_cut", rrect(sx0, sx1, sy0, sy1, sr), SOCKET_FLOOR, 20.0, m["socket"]),
               "DIFFERENCE")
    mk.cleanup(body)
    mk.bevel(body, EDGE_BEVEL, 2, 40)
    # Its top cut across above and below the socket, to shade it in three greys as the sprite does: the brow in the
    # hood's own, the sides beside the socket darker, the lower edge darker again (rows 8, 9-11 and 12).
    brow, foot = sy1 + 0.45, sy0 - 0.45
    bm = bmesh.new()
    bm.from_mesh(body.data)
    for y in (brow, foot):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=(0.0, y, 0.0),
                               plane_no=(0.0, 1.0, 0.0))
    bm.to_mesh(body.data)
    bm.free()
    mk.shade(body, 35)

    def pick(c, n):
        inside = mk.rounded_rect_distance(c.x - (sx0 + sx1) / 2, c.y - (sy0 + sy1) / 2, (sx1 - sx0) / 2,
                                          (sy1 - sy0) / 2, sr) < 0.12
        if inside and c.z < HOOD_TOP - 0.35:
            return m["socket"]
        if c.y < brow:
            return m["edge"] if c.y > foot else m["rim"]
        return None
    mk.paint(body, pick)
    parts = [body]
    for i, x in enumerate(PRONGS):
        (y0, y1), z = PRONG_Y, PRONG_Z
        barrel = mk.tube(f"prong{i}", [(x, y0, z), (x, y1 - 0.2, z), (x, y1, z)], PRONG_R, m["edge"], 12,
                         radii=[PRONG_R, PRONG_R, PRONG_R * 0.75])
        k.smooth(barrel, 45)
        bore = mk.tube(f"bore{i}", [(x, y1 - 0.3, z), (x, y1 + 0.03, z)], PRONG_R * 0.5, m["socket"], 8)
        parts += [barrel, bore]
    return parts


def lids(m):
    """The hatch shut: two dark lids meeting across the socket (a seam between them), a little domed."""
    sx0, sx1, sy0, sy1, sr = SOCKET
    grow = 0.25  # the lids reach a little into the hood's walls round the socket
    out = []
    for i, (below, cut) in enumerate(((True, LID_SEAM - LID_GAP / 2), (False, LID_SEAM + LID_GAP / 2))):
        outline = half_rrect(sx0 - grow, sx1 + grow, sy0 - grow, sy1 + grow, sr + grow, below, cut)
        lid = mk.wedge(f"lid{i}", outline, SOCKET_FLOOR - 0.2,
                       lambda x, y: LID_TOP - 0.18 * abs(y - LID_SEAM) - 0.08 * x * x, m["lid"])
        mk.bevel(lid, 0.16, 2, 40)
        mk.shade(lid, 40)
        out.append(lid)
    return out


def eye(m):
    """The hatch open: a red glass ball in the socket, its heat in bands round its hot middle."""
    (cx, cy, cz), radii = EYE
    ball = mk.ball("eye", (cx, cy, cz), radii, m[("eye", EYE_BANDS[0][1])], 24, 10)
    hx, hy = EYE_HOT

    def heat(p):
        d = math.hypot((p.x - hx) / radii[0], (p.y - hy) / radii[1])
        up = max(0.0, (p.z - cz) / radii[2])
        return (1.0 - d) * 0.75 + up * 0.25
    band_split(ball, [heat(v.co) for v in ball.data.vertices], [(lo, m[("eye", index)]) for lo, index, _ in EYE_BANDS])
    k.smooth(ball, 80)
    return [ball]


# --- The shoulders, the keel, the canopy and the lights -------------------------------------------------------------

def plate_top(x, y, side):
    """The shoulder plate's top: RIDGE along its inner edge, falling to PLATE_TIP at the outer tip."""
    (ax, ay), (bx, by), _ = PLATE
    t = (abs(x) - abs(ax)) / (abs(bx) - abs(ax))
    return PLATE_RIDGE + (PLATE_TIP - PLATE_RIDGE) * max(0.0, min(1.0, t))


def shoulders(m):
    out = []
    for side in (-1, 1):
        outline = [(side * -x if side > 0 else x, y) for x, y in PLATE]
        if side > 0:
            outline = outline[::-1]
        plate = mk.wedge(f"plate{side}", outline, DECK - 0.5, lambda x, y, s=side: plate_top(x, y, s), m["plate"])
        mk.bevel(plate, 0.45, 2, 25)
        mk.shade(plate, 35)
        # Its top in the plate's grey, its rounded edges lighter (the ridge along its inner edge most of all, the
        # highest), its walls dark.
        slope = math.cos(math.atan2(PLATE_RIDGE - PLATE_TIP, abs(PLATE[1][0]) - abs(PLATE[0][0])))
        mk.paint(plate, lambda c, n: None if n.z > slope - 0.02 and n.x * side > 0.2 else m["edge"] if n.z > 0.3
                 else m["side"])
        out.append(plate)
    return out


def keel_width(y):
    pts = KEEL_WIDTH
    if y >= pts[0][0]:
        return pts[0][1]
    for (ya, wa), (yb, wb) in zip(pts, pts[1:]):
        if yb <= y <= ya:
            return wa + (wb - wa) * (ya - y) / (ya - yb)
    return pts[-1][1]


def keel(m):
    """The keel: lofted down the screen, its cross-section a rounded crest on a flat foot sunk into the deck, its
    top lowering towards the tip; the canopy a dark blue block set into it, its top following the crest."""
    base = DECK - 0.9
    rings = []
    y = KEEL_WIDTH[0][0]
    while y > KEEL_WIDTH[-1][0] - 1e-6:
        top = KEEL_TOP + (KEEL_TIP_TOP - KEEL_TOP) * mk.smoothstep(-4.0, -13.4, y)
        end = mk.smoothstep(KEEL_WIDTH[0][0], KEEL_WIDTH[3][0], y)  # its top end rounded down to the gap
        rings.append(k.ring(y, keel_width(y), (top - base) * (0.55 + 0.45 * math.sqrt(end)), 18, z=base,
                            bottom=0.12, power=2.6))
        y -= 0.5
    body = k.loft("keel", rings, m["keel"])
    k.smooth(body, 50)
    # The canopy: a dome of glass leaning with the crest, a light frame round its foot.
    rx, ry, rz = CANOPY_R
    crest = KEEL_TOP + (KEEL_TIP_TOP - KEEL_TOP) * mk.smoothstep(-4.0, -13.4, CANOPY_Y)
    canopy = mk.dome("canopy", (0.0, 0.0), (rx, ry, rz), 0.0, m["canopy"], 24, 6, power=CANOPY_POWER)
    frame = mk.tube("canopy_frame", [(rx * 1.04 * u, ry * 1.03 * v, 0.28) for u, v in
                                     (mk.superellipse_point(2 * math.pi * j / 24, CANOPY_POWER) for j in range(25))],
                    0.34, m["rim"], 6, cap=False)
    k.smooth(frame, 60)
    mk.paint(canopy, lambda c, n: m["canopy_lit"] if c.x > 0.45 * rx else None)
    hoops = []                  # (a bar over the glass, following it)
    for i, v in enumerate((0.3,)):
        path = [(rx * 1.02 * math.copysign(abs(math.cos(a)) ** (2 / CANOPY_POWER), math.cos(a)), ry * v,
                 rz * 1.02 * abs(math.sin(a)) ** (2 / CANOPY_POWER)) for a in (math.pi * j / 12 for j in range(13))]
        hoops.append(k.smooth(mk.tube(f"canopy_hoop{i}", path, 0.26, m["rim"], 6), 60))
    place = (Matrix.Translation((0.0, CANOPY_Y, crest - CANOPY_SINK)) @
             Matrix.Rotation(math.radians(CANOPY_LEAN), 4, "X"))
    for obj in [canopy, frame] + hoops:
        obj.data.transform(place)
    return [body, canopy, frame] + hoops


def lamps(m):
    """The red lights: glass domes on short pylons at the back corners."""
    out = []
    low, high, z = PYLON
    for i, (x, y) in enumerate(LAMPS):
        pylon = mk.lathe(f"pylon{i}", [(low, EDGE_Z), (low, z - 1.2), (high, z - 0.25), (high - 0.2, z)], (x, y), m["rim"], 16)
        out.append(k.smooth(pylon, 40))
        out.append(mk.dome(f"lamp{i}", (x, y), (LAMP_R, LAMP_R, LAMP_H), z - 0.1, m["lamp"], 16, 5))
    return out


# --- Build ----------------------------------------------------------------------------------------------------------

def build_frame(frame, options):
    name, sprite, open_, _, _ = frame
    k.reset()
    m = materials(frame)
    parts = [hull(m)] + ribs(m) + hood(m) + shoulders(m) + keel(m) + lamps(m) + (eye(m) if open_ else lids(m))
    for obj in parts:
        mk.apply(obj)
    shear_to_camera(parts)      # (the camera, 20 degrees from straight above, sees every part where the sprite has it)
    mk.transform(parts, Matrix.Translation((0.0, PIVOT_Z * TAN_T, 0.0)))
    parts = triangulate(parts)
    bpy.context.view_layer.update()
    if "check" in options:
        sheet = os.path.join(options["check"], "enemy_S.png")
        mk.compare("%s (S %d)" % (name, sprite), mk.coverage(parts, 24, 28), k.sprite_mask(sheet, sprite))
    bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
    mk.report(name, parts, os.path.join(mk.outdir(options), name + ".glb"))
    if "preview" in options:
        mk.preview(options["preview"] + name, parts, distance=0.6)


def build():
    options = k.args()
    only = options["only"].split(",") if "only" in options else [f[0] for f in FRAMES]
    for frame in FRAMES:
        if frame[0] in only:
            build_frame(frame, options)


if __name__ == "__main__":
    build()
