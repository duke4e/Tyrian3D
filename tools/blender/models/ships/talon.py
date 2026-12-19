"""USP Talon and USP Fang, the ship every new game starts with (ships 1 and 9; sprite 233 of the ships sheet, 24 x 28
pixels, its banking frames 229-237).

As the sprite draws it (columns and rows of its cell; symmetric about the line between columns 11 and 12, x 0; lit
from the right, so its left half is the shaded one): a bronze teardrop (ramp 1). A pointed nose cone (rows 2-8) with
a light streak down its middle; a dark visor (columns 10-13 of rows 10-11, a glint in it) under a light brow (row 9);
behind it the hull steps out into two shoulders sloping down to the sides (rows 12-17), and from row 18 two engine
pods bulge out of them, the widest part (rows 19-21, columns 3-20), their tops the brightest plates (rows 18-19); a
dark groove between each pod and the fuselage (columns 9 and 14 of rows 18-21). Down the middle a raised spine
(columns 11-12), light from the visor to row 17, then in segments: dark gaps at rows 18, 20 and 22, light blocks at
19, 21 and 23-25. The tail is cut off blunt (row 25: columns 7-16, row 26: columns 9-14).

Built (2026-12-19, the critic's finding: the player's ships were bare smooth primitives with next to no plating
beside their sprites and beside the enemies; the Talon was one smooth lobed surface with tubes in its creases, 15672
triangles) as the polished enemies are: the fuselage, the two shoulder-and-pod bodies and the spine are bodies of
their own lofted through cross-sections (boxier towards the pods, a peaked nose), which meet in the sprite's grooves;
each pod rises out of its shoulder in a step (row 18) with a dark intake slot in it. On them armour plates standing
a little proud (cut out of a copy of the body pushed out along its normals, their edges bevelled): one on each
shoulder, two on each pod, the body showing between them as dark panel lines; dark seams round the nose cone (rows
5 and 8.6), behind the visor (the collar, row 12), across the flanks and along the pods' grooves. The spine is a
round-topped bar with the sprite's three gaps cut into it. The visor is a dark glass blister, squarish in plan, with
a small glint, in a light frame. At the tail a bell nozzle under the spine's end, where the game draws the engines'
glow and flame (mainint.c: 12 pixels under the sprite's centre), and a smaller one at each pod's end, hollow and
dark with a faint glow inside. Palette materials of ramp 1: lighter above, darker at the sides and underneath, as
the sprite shades its parts. Every body is closed underneath (the ship banks and the camera looks 20 degrees off
straight down). 7656 triangles, 12 materials (the game takes at most 15 a model).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen (the nose), +Z towards the camera; origin
at the sprite's centre (pixel 12, 14). Tables are in sprite rows, a row's middle being y = 13.5 - row; the game
centres the model in height.

The helpers in this file (Curve, section, chined, block, edge, armour, seam, nozzle, blister, finish ...) are also
dragonwing.py's, phoenix.py's and stalker.py's, which import them; they build on enemies/polish_machine_kit.py.

Options after "--": --out <file.glb> (default assets/models/ships/talon.glb), --check <sheets dir> (the top view's
coverage against the sprite's pixels; sheets exported by TYR3D_EXTRACT), --preview <prefix> (<prefix>_top.png framed
like the sprite, <prefix>_3q.png), --stats 1 (the parts' triangles).

Earlier: a pear-shaped hull of one surface whose cross-sections were the union of fuselage, pods and spine (2026-10-18:
a raised spine with three light bands, a glossy black canopy, nozzles at the pods' rear).
"""
import bisect
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "enemies"))
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402

ASSETS = os.path.join(HERE, "..", "..", "..", "..", "assets", "models", "ships")


# --- Numbers --------------------------------------------------------------------------------------------------------

class Curve:
    """Smooth curves through table rows (t, value, ...) that never overshoot them (monotone cubics): Curve(rows)(t)
    is the values at t (a single value: itself). Outside the table the end rows hold."""

    def __init__(self, rows):
        rows = sorted(tuple(r) for r in rows)
        self.t = [r[0] for r in rows]
        self.columns = [[r[i] for r in rows] for i in range(1, len(rows[0]))]
        self.slopes = [self._slopes(c) for c in self.columns]

    def _slopes(self, ys):
        xs, n = self.t, len(self.t)
        d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
        m = [d[0]] + [(d[i - 1] + d[i]) / 2 if d[i - 1] * d[i] > 0 else 0.0 for i in range(1, n - 1)] + [d[-1]]
        for i in range(n - 1):
            if d[i] == 0:
                m[i] = m[i + 1] = 0.0
                continue
            a, b = m[i] / d[i], m[i + 1] / d[i]
            if a * a + b * b > 9:
                s = 3 / math.sqrt(a * a + b * b)
                m[i], m[i + 1] = s * a * d[i], s * b * d[i]
        return m

    def __call__(self, t):
        xs = self.t
        t = min(max(t, xs[0]), xs[-1])
        i = max(0, min(len(xs) - 2, bisect.bisect_right(xs, t) - 1))
        h = xs[i + 1] - xs[i]
        u = (t - xs[i]) / h
        out = [(2 * u ** 3 - 3 * u ** 2 + 1) * ys[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] +
               (-2 * u ** 3 + 3 * u ** 2) * ys[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1]
               for ys, m in zip(self.columns, self.slopes)]
        return out if len(out) > 1 else out[0]


def ccw(outline):
    """The outline running counter-clockwise seen from above."""
    n = len(outline)
    area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
    return list(outline) if area > 0 else list(reversed(outline))


def flip(points, axis=0.0):
    """Plan points mirrored across x = axis."""
    return [(2 * axis - x, y) for x, y in points]


def walk(path, step):
    """A plan path [(x, y), ...] with points at most step apart (its corners kept)."""
    out = [tuple(path[0])]
    for a, b in zip(path, path[1:]):
        count = max(1, int(math.ceil(math.dist(a, b) / step)))
        out += [(a[0] + (b[0] - a[0]) * j / count, a[1] + (b[1] - a[1]) * j / count) for j in range(1, count + 1)]
    return out


# --- Materials ------------------------------------------------------------------------------------------------------

def pal(name, index, metallic=0.4, roughness=0.3, glow=None, strength=1.0, alpha=None):
    """A palette material (named <name>@<index>: the game colours it from the level's palette). glow: a palette
    index or an (r, g, b) it emits; strength at most about 1.5 (more burns out under the game's bloom)."""
    if isinstance(glow, int):
        glow = k.level_palette()[glow]
    return k.material(name, palette=index, metallic=metallic, roughness=roughness, emission=glow,
                      emission_strength=strength, alpha=alpha)


# --- Bodies ---------------------------------------------------------------------------------------------------------

def section(y, half_width, top, bottom, power=2.0, x=0.0, z=0.0, upper=14, lower=8, under=None):
    """A cross-section at y about (x, z): a superellipse half_width wide, reaching top above and bottom below, of
    `upper` points over its top half and `lower` under it (the underside needs fewer). power 2: an ellipse; more:
    boxier; less: peaked (a ridge on top, chines at the sides); under: the lower half's power."""
    points = []
    for count, start in ((upper, 0.0), (lower, math.pi)):
        for j in range(count):
            a = start + math.pi * j / count
            c, s = math.cos(a), math.sin(a)
            above = start == 0.0
            p = power if above else (under or power)
            points.append(Vector((x + math.copysign(abs(c) ** (2 / p), c) * half_width, y,
                                  z + math.copysign(abs(s) ** (2 / p), s) * (top if above else bottom))))
    return points


def chined(name, stations, mat, x=0.0, tail=None, nose=None):
    """A hard-edged body lofted along y. stations: [(y, [(u, z), ...]), ...] by rising y, each the right half's
    corners from the keel up to the deck (u: how far from the middle line x; the left half is its mirror image; a
    first or last corner with u = 0 lies on the middle line: a keel's or a ridge's edge, then in every station).
    The ends are closed flat, or by fans to tail and nose, (y, z) on the middle line."""
    on_keel = stations[0][1][0][0] == 0
    on_ridge = stations[0][1][-1][0] == 0
    rings = []
    for y, corners in stations:
        right = [Vector((x + u, y, z)) for u, z in corners]
        left = [Vector((x - u, y, z)) for u, z in reversed(corners)]
        rings.append(right + left[1 if on_ridge else 0:len(left) - (1 if on_keel else 0)])
    return k.loft(name, rings, mat, start_point=(x, tail[0], tail[1]) if tail else None,
                  end_point=(x, nose[0], nose[1]) if nose else None)


def block(name, outline, z0, z1, mat, top=None, bottom=None):
    """A flat part: the plan `outline` from z0 up to z1, or from bottom(x, y) to top(x, y) (mk.plane: a slope)."""
    outline = ccw(outline)
    if top is None and bottom is None:
        return mk.prism(name, outline, z0, z1, mat)
    return mk.wedge(name, outline, z0, top or (lambda x, y: z1), mat, bottom)


def edge(obj, width=0.14, angle=30.0, segments=2):
    """Rounds a body's hard edges a little and keeps its flat faces flat: the bright edges the sprites draw."""
    if width > 0:
        mk.bevel(obj, width, segments, angle)
    return mk.shade(obj, angle)


def shade_slopes(obj, top=None, slope=None, side=None, under=None, limits=(0.82, 0.4, -0.25), where=None):
    """Materials by where a face looks: up (top), up and out (slope), sideways (side), down (under); None keeps
    the face's. where(centre): only the faces it is true for."""
    a, b, c = limits

    def pick(centre, normal):
        if where is not None and not where(centre):
            return None
        return top if normal.z > a else slope if normal.z > b else side if normal.z > c else under
    return mk.paint(obj, pick)


def copy(obj, name=None):
    other = obj.copy()
    other.data = obj.data.copy()
    other.name = name or obj.name + "_copy"
    bpy.context.scene.collection.objects.link(other)
    return other


def mirror(objects, axis=0.0):
    """Mirrored copies of parts across x = axis."""
    out = []
    for obj in objects:
        other = copy(obj, obj.name[:-2] + "_l" if obj.name.endswith("_r") else obj.name + "_l")
        other.data.transform(Matrix.Translation((2 * axis, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0)))
        other.data.flip_normals()
        out.append(other)
    return out


def surface(objects):
    """hit(x, y): where a ray straight down first meets the objects, and the normal there (mk.surface)."""
    bpy.context.view_layer.update()
    return mk.surface(objects)


def armour(body, panels, lift=0.16, bevel=0.06, floor=None, sides=None):
    """Armour plates on a body: each (name, outline, material) is the body's skin over the plan `outline`, standing
    lift proud of it: cut out of a copy of the body pushed out along its normals (above floor: by default the middle
    of the body's height), so that it follows the body exactly; its cut edges bevelled, its walls of the material
    sides. Plates set a little apart show the body between them: the sprite's dark panel lines. Returns the plates."""
    bpy.context.view_layer.update()
    shell = copy(body, body.name + "_shell")
    mod = shell.modifiers.new("lift", "DISPLACE")
    mod.direction = "NORMAL"
    mod.strength = lift
    mod.mid_level = 0.0
    mk.apply(shell)
    low, high = mk.bounds([body])
    if floor is None:
        floor = (low.z + high.z) / 2
    out = []
    for name, outline, mat in panels:
        cut = mk.prism(name, ccw(outline), floor, high.z + 2 * abs(lift) + 1.0, mat)
        mk.boolean(cut, shell, "INTERSECT", keep=True)
        if not cut.data.polygons:
            bpy.data.objects.remove(cut)
            print("armour: nothing of %s lies on %s" % (name, body.name))
            continue
        cut.data.materials.clear()
        cut.data.materials.append(mat)
        for poly in cut.data.polygons:
            poly.material_index = 0
        if sides is not None:
            mk.paint(cut, lambda c, n: sides if abs(n.z) < 0.25 else None)
        if bevel > 0:
            mk.bevel(cut, bevel, 1, 50)
        mk.shade(cut, 35)
        out.append(cut)
    bpy.data.objects.remove(shell)
    return out


def seam(name, path, hit, mat, width=0.55, height=0.08, sink=0.02, step=0.4):
    """A panel line on a surface along a plan path [(x, y), ...] (hit: surface() of the bodies under it): a low bead,
    its edges sunk into the surface, its ridge height over it; dark for a panel line, light and higher for a rib."""
    pts = walk(path, step)
    rows = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        t = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        left = Vector((-t.y, t.x)) * (width / 2)
        end = 0.0 if i in (0, len(pts) - 1) else 1.0
        row = []
        for u in (-1, 0, 1):  # right edge, ridge, left edge
            h = hit(p[0] + left.x * u, p[1] + left.y * u)
            if h is None:
                break
            row.append(h[0] + h[1] * (height * end if u == 0 else -sink))
        if len(row) == 3:
            rows.append(row)
        elif len(rows) >= 2:
            break
        else:
            rows = []
    if len(rows) < 2:
        print("seam: %s lies on nothing" % name)
        return None
    vertices = [p for row in rows for p in row]
    faces = []
    for i in range(len(rows) - 1):
        a, b = 3 * i, 3 * i + 3
        faces += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2)]
    return k.smooth(k.mesh_object(name, vertices, faces, mat), 60)


# --- Fittings -------------------------------------------------------------------------------------------------------

def nozzle(name, x, y, z, radius, length, shell, dark, glow=None, squash=1.0, segments=14, depth=None):
    """An engine nozzle pointing down the screen: its mouth at y, its root length up the screen (inside the hull): a
    bell with a lip, hollow and dark inside; glow: a glowing plug in its mouth."""
    depth = depth if depth is not None else min(length * 0.6, radius * 0.9)
    profile = [(y + depth, radius * 0.5), (y + 0.1, radius * 0.76), (y, radius * 0.88), (y + 0.03, radius),
               (y + length * 0.5, radius * 0.96), (y + length, radius * 0.8)]
    rings = [k.ring(py, r, r * squash, segments, z=z, x=x) for py, r in profile]
    bell = k.loft(name, rings, shell, start_point=(x, y + depth, z), end_point=(x, y + length, z))
    k.smooth(bell, 40)
    inner = radius * 0.8
    mk.paint(bell, lambda c, n: dark if math.hypot(c.x - x, (c.z - z) / squash) < inner and c.y < y + depth + 0.01
             else None)
    out = [bell]
    if glow is not None:
        core = k.ellipsoid(name + "_glow", (x, y + depth * 0.6, z),
                           (radius * 0.56, depth * 0.45, radius * 0.56 * squash), glow, segments, 6)
        out.append(k.smooth(core, 60))
    return out


def blister(name, centre, radii, mat, plan=2.0, power=2.0, foot=0.3, segments=20, steps=7):
    """A blister standing on a surface: half an ellipsoid at centre (x, y, z of its foot), radii (rx, ry, height),
    with a straight foot reaching `foot` under it into the surface. plan > 2: squarer in plan (a visor, a hatch);
    power > 2: fuller, with a flatter top."""
    cx, cy, cz = centre
    rx, ry, rz = radii
    profile = [(rx, cz - foot)]
    for i in range(steps + 1):
        t = (math.pi / 2) * i / steps
        profile.append((max(1e-3, rx * math.cos(t) ** (2 / power)), cz + rz * math.sin(t) ** (2 / power)))
    return k.smooth(mk.lathe(name, profile, (cx, cy), mat, segments, squash=(1.0, ry / rx), power=plan), 50)


def lamp(name, centre, radii, mat, segments=12, rings=8):
    return k.smooth(k.ellipsoid(name, centre, radii, mat, segments, rings), 60)


def turned(name, profile, mat, x=0.0, z=0.0, squash=1.0, segments=16, angle=40.0):
    """A part turned about a line along y at (x, z): profile [(y, radius), ...] by rising y."""
    return k.smooth(k.lathe(name, profile, mat, segments=segments, axis_x=x, axis_z=z, squash=squash), angle)


# --- Building -------------------------------------------------------------------------------------------------------

def finish(name, parts, sprite, size=(24, 28), distance=1.0, shift=0.0):
    """Checks, exports and previews a ship (the options in this file's docstring). sprite: its index in the ships
    sheet, or a list of the halves the game draws side by side. shift: the parts are moved this far along x first
    (a ship built about its own middle line, which is not its cell's)."""
    options = k.args()
    parts = [p for p in parts if p is not None]
    if shift:
        mk.transform(parts, Matrix.Translation((shift, 0, 0)))
    for obj in parts:
        mod = obj.modifiers.new("triangulate", "TRIANGULATE")
        mod.quad_method = "BEAUTY"
        mod.ngon_method = "BEAUTY"
        mod.min_vertices = 4
        mod.keep_custom_normals = True
        mk.apply(obj)
    bpy.context.view_layer.update()
    if "stats" in options:
        for obj in parts:
            print("  %-22s %5d triangles" % (obj.name, len(obj.data.polygons)))
    if "check" in options:
        mask = k.sprite_mask(os.path.join(options["check"], "ships.png"), sprite)
        mk.compare(name, mk.coverage(parts, *size), mask)
    bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
    mk.report(name, parts, options.get("out", os.path.join(ASSETS, name + ".glb")))
    if "preview" in options:
        mk.preview(options["preview"], parts, size=size, distance=distance)


# --- The Talon ------------------------------------------------------------------------------------------------------

def row_y(row):
    """The y of the middle of sprite row `row` (rows down the screen, the nose up)."""
    return 13.5 - row


def by_row(rows):
    return Curve([(row_y(r[0]),) + tuple(r[1:]) for r in rows])


# The fuselage by sprite row: half-width, top, bottom (from z 0), the section's power (peaked at the nose).
FUSELAGE = by_row([
    (1.85, 0.3, 0.3, 0.25, 1.75), (2.5, 0.8, 0.62, 0.4, 1.75), (3.5, 1.45, 1.0, 0.62, 1.75),
    (5.0, 2.15, 1.42, 0.9, 1.8), (6.5, 2.7, 1.72, 1.02, 1.85), (8.0, 3.2, 1.98, 1.15, 1.95),
    (9.2, 3.5, 2.12, 1.26, 2.2), (10.5, 3.6, 2.2, 1.35, 2.3), (12.0, 3.55, 2.2, 1.4, 2.3),
    (14.0, 3.3, 2.15, 1.4, 2.3), (17.0, 3.1, 2.1, 1.4, 2.3), (20.5, 3.0, 2.1, 1.4, 2.3),
    (22.5, 2.95, 2.0, 1.3, 2.3), (24.0, 2.7, 1.75, 1.15, 2.3), (25.0, 2.3, 1.45, 1.0, 2.3),
    (25.7, 1.9, 1.2, 0.85, 2.3)])
FUSELAGE_ROWS = (1.85, 2.3, 2.9, 3.6, 4.4, 5.2, 6.0, 6.9, 7.8, 8.6, 9.4, 10.2, 11.0, 11.6, 12.15, 13.0, 14.0, 15.2,
                 16.2, 17.2, 18.2, 19.2, 20.2, 21.2, 22.2, 23.0, 23.8, 24.5, 25.1, 25.7)
NOSE_SEAMS = (5.2, 8.6)     # rings round the nose cone
COLLAR = 12.15              # the line behind the visor, where the hull steps out
FLANK_SEAMS = (15.3,)       # short lines across the fuselage's flanks, between the spine and the shoulders

# The right shoulder and pod by sprite row: centre x, half-width, top, bottom (from POD_Z), the section's power. The
# shoulder (rows 12-17) is low and slopes away; the pod rises out of it in a step at row 18.
POD_Z = 0.3
POD = by_row([
    (11.5, 2.4, 0.45, 0.45, 0.35, 2.0), (12.3, 2.85, 1.6, 0.9, 0.6, 2.0), (13.5, 3.3, 2.3, 1.15, 0.75, 2.0),
    (15.0, 3.9, 2.9, 1.4, 0.95, 2.1), (16.5, 4.45, 3.3, 1.55, 1.1, 2.2), (17.35, 4.75, 3.4, 1.66, 1.2, 2.3),
    (18.1, 5.08, 3.34, 2.5, 1.35, 2.35), (19.0, 5.25, 3.42, 2.72, 1.4, 2.35), (20.5, 5.3, 3.45, 2.75, 1.4, 2.35),
    (22.0, 5.25, 3.05, 2.5, 1.3, 2.3), (23.0, 4.95, 2.5, 2.15, 1.2, 2.3), (24.0, 4.45, 1.95, 1.7, 0.95, 2.3),
    (25.0, 3.75, 1.35, 1.25, 0.7, 2.2), (25.6, 3.35, 1.05, 0.95, 0.55, 2.2)])
POD_ROWS = (11.5, 11.9, 12.3, 12.9, 13.6, 14.4, 15.2, 16.0, 16.7, 17.2, 17.5, 17.8, 18.1, 18.5, 19.1, 19.8, 20.5,
            21.2, 21.9, 22.5, 23.1, 23.7, 24.2, 24.7, 25.2, 25.6)

# The spine by sprite row: half-width, the height of its flat top (z). Its gaps: (first row, last row) of each.
SPINE = by_row([(11.9, 0.5, 2.0), (12.4, 0.75, 2.5), (13.2, 0.9, 2.76), (17.0, 0.92, 2.76), (22.5, 0.92, 2.7),
                (23.5, 0.9, 2.5), (24.5, 0.85, 2.14), (25.2, 0.78, 1.8), (25.75, 0.66, 1.46)])
SPINE_GAPS = ((17.62, 18.38), (19.62, 20.38), (21.62, 22.38))
SPINE_ROWS = (11.9, 12.4, 12.8, 13.2, 14.3, 15.4, 16.5, 17.5, 18.5, 19.0, 19.5, 20.5, 21.0, 21.5, 22.5, 23.0, 23.5,
              24.1, 24.7, 25.2, 25.75)
GAP_DEPTH, GAP_EDGE = 0.26, 0.06

# The armour (the right side's; (row, x) corners): a plate on the shoulder, two on the pod, the intake slot in the
# pod's step.
SHOULDER_PLATE = [(13.0, 3.95), (13.0, 4.5), (14.9, 5.7), (16.8, 6.9), (16.8, 3.95)]
POD_PLATES = ([(18.5, 3.45), (18.5, 6.95), (19.3, 7.6), (20.55, 7.7), (20.55, 3.4)],
              [(21.1, 3.4), (21.1, 7.65), (22.2, 7.3), (23.3, 6.3), (23.3, 3.55)])
INTAKE = [(17.3, 4.1), (17.3, 6.9), (18.05, 7.15), (18.05, 4.0)]

# The visor: its foot's middle (row), radii in plan and its height; the frame round it.
VISOR = (10.45, (1.8, 1.2, 0.6))
VISOR_FRAME = (10.35, (2.4, 1.75, 0.4))
VISOR_SHINE = (-0.75, 10.15, (0.5, 0.28, 0.12))  # x, row, radii: the glint in the glass

# The nozzles: (x, mouth row, z, radius, length).
MAIN_NOZZLE = (0.0, 26.35, 0.25, 1.2, 1.6)
POD_NOZZLE = (3.55, 25.95, 0.5, 0.9, 1.4)


def plan(corners):
    return [(x, row_y(r)) for r, x in corners]


def materials():
    return {
        "hull": pal("talon_hull", 25, 0.4, 0.26),
        "slope": pal("talon_slope", 23, 0.4, 0.3),
        "side": pal("talon_side", 21, 0.35, 0.36),
        "under": pal("talon_under", 19, 0.3, 0.45),
        "plate": pal("talon_plate", 26, 0.42, 0.24),
        "pod": pal("talon_pod", 27, 0.42, 0.22),
        "spine": pal("talon_spine", 28, 0.42, 0.2),
        "seam": pal("talon_seam", 18, 0.2, 0.6),
        "glass": pal("talon_canopy", 16, 0.0, 0.05),
        "shine": pal("talon_shine", 30, 0.0, 0.2, glow=30, strength=0.35),
        "nozzle": pal("talon_nozzle", 20, 0.5, 0.35),
        "glow": k.material("talon_exhaust", (255, 170, 70), roughness=0.4, emission=(255, 140, 40),
                           emission_strength=1.4),
    }


def fuselage(m):
    rings = [section(row_y(r), *FUSELAGE(row_y(r))[:3], power=FUSELAGE(row_y(r))[3], upper=16, lower=8)
             for r in reversed(FUSELAGE_ROWS)]
    obj = k.loft("fuselage", rings, m["hull"], start_point=(0, row_y(26.05), 0.15), end_point=(0, row_y(1.4), 0.1))
    k.smooth(obj, 45)
    shade_slopes(obj, None, m["slope"], m["side"], m["under"])
    mk.paint(obj, lambda c, n: m["seam"] if n.y < -0.75 else None)  # the transom
    return obj


def pod(m):
    rings = []
    for r in reversed(POD_ROWS):
        x, w, top, bottom, power = POD(row_y(r))
        rings.append(section(row_y(r), w, top, bottom, power, x=x, z=POD_Z, upper=14, lower=6, under=2.0))
    x0, x1 = POD(row_y(POD_ROWS[-1]))[0], POD(row_y(POD_ROWS[0]))[0]
    obj = k.loft("pod_r", rings, m["hull"], start_point=(x0, row_y(25.9), POD_Z), end_point=(x1, row_y(11.3), POD_Z))
    k.smooth(obj, 45)
    shade_slopes(obj, None, m["slope"], m["side"], m["under"])
    return obj


def in_gap(row):
    """How deep in one of the spine's gaps a row lies: 1 in it, 0 outside, between over GAP_EDGE."""
    for r0, r1 in SPINE_GAPS:
        if r0 - GAP_EDGE < row < r1 + GAP_EDGE:
            return min(1.0, (row - r0 + GAP_EDGE) / GAP_EDGE, (r1 + GAP_EDGE - row) / GAP_EDGE)
    return 0.0


def spine(m):
    rows = set(SPINE_ROWS)
    for r0, r1 in SPINE_GAPS:
        rows -= {r for r in rows if r0 - GAP_EDGE <= r <= r1 + GAP_EDGE}
        rows |= {r0 - GAP_EDGE, r0, r1, r1 + GAP_EDGE}
    rings = []
    for r in sorted(rows, reverse=True):
        w, top = SPINE(row_y(r))
        top -= GAP_DEPTH * in_gap(r)
        rings.append(section(row_y(r), w, top - 1.2, 0.9, 2.5, z=1.2, upper=8, lower=4))
    obj = k.loft("spine", rings, m["spine"], start_point=(0, row_y(25.95), 1.0), end_point=(0, row_y(11.7), 1.5))
    k.smooth(obj, 40)

    def pick(c, n):
        row = 13.5 - c.y
        if any(r0 - GAP_EDGE < row < r1 + GAP_EDGE for r0, r1 in SPINE_GAPS):
            return m["seam"]
        return m["hull"] if n.z < 0.5 else None
    mk.paint(obj, pick)
    return obj


def crease(top, other, rows, x0=1.2, x1=5.5):
    """The plan path of the groove where two bodies' tops meet (the first x from x0 outwards at which `other`
    stands above `top`), by rows."""
    path = []
    for r in rows:
        y = row_y(r)
        lo = None
        for i in range(87):
            x = x0 + (x1 - x0) * i / 86
            a, b = top(x, y), other(x, y)
            if a is not None and b is not None and b[0].z > a[0].z:
                lo = x
                break
        if lo is not None:
            path.append((lo, y))
    for _ in range(3):  # (the groove steps where the pod rises out of the shoulder: smoothed)
        path = [path[0]] + [((a[0] + 2 * b[0] + c[0]) / 4, b[1]) for a, b, c in zip(path, path[1:], path[2:])] + \
            [path[-1]]
    return path


def build():
    k.reset()
    m = materials()
    body, pod_r, bar = fuselage(m), pod(m), spine(m)
    parts = [body, bar]
    right = [pod_r]

    # The armour: plates on the shoulder and the pod, the dark intake slot in the pod's step.
    right += armour(pod_r, [("shoulder_plate_r", plan(SHOULDER_PLATE), m["plate"])], lift=0.15, sides=m["slope"])
    right += armour(pod_r, [("pod_plate%d_r" % i, plan(p), m["pod"]) for i, p in enumerate(POD_PLATES)], lift=0.17,
                    sides=m["slope"])
    right += armour(pod_r, [("intake_r", plan(INTAKE), m["seam"])], lift=0.05, bevel=0.0)

    # Seams: round the nose cone, the collar behind the visor, across the flanks, along the pods' grooves.
    hit_body, hit_pod = surface([body]), surface([pod_r])
    hit = surface([body, pod_r])
    for i, r in enumerate(NOSE_SEAMS + (COLLAR,)):
        w = FUSELAGE(row_y(r))[0] * 0.985
        parts.append(seam("ring%d" % i, [(-w, row_y(r)), (w, row_y(r))], hit_body, m["seam"], width=0.42, step=0.3))
    for i, r in enumerate(FLANK_SEAMS):
        right.append(seam("flank%d_r" % i, [(0.95, row_y(r)), (2.7, row_y(r))], hit, m["seam"], width=0.45))
    groove = crease(hit_body, hit_pod, [12.8 + 0.4 * i for i in range(31)])
    right.append(seam("groove_r", groove, hit, m["seam"], width=0.6, height=0.1, step=0.5))

    # The visor in its frame.
    row, radii = VISOR_FRAME
    z = hit_body(0.0, row_y(row))[0].z
    parts.append(blister("visor_frame", (0, row_y(row), z - 0.1), radii, m["plate"], plan=2.6, power=2.6, foot=0.5))
    row, radii = VISOR
    parts.append(blister("visor", (0, row_y(row), z + 0.02), radii, m["glass"], plan=3.0, power=2.4, foot=0.4))
    x, row, radii = VISOR_SHINE
    parts.append(lamp("visor_shine", (x, row_y(row), z + 0.02 + VISOR[1][2] * 0.86), radii, m["shine"], 10, 6))

    # The nozzles.
    x, row, z, radius, length = MAIN_NOZZLE
    parts += nozzle("nozzle", x, row_y(row), z, radius, length, m["nozzle"], m["seam"], m["glow"], squash=0.85)
    x, row, z, radius, length = POD_NOZZLE
    right += nozzle("nozzle_r", x, row_y(row), z, radius, length, m["nozzle"], m["seam"], m["glow"])

    parts += right + mirror(right)
    finish("talon", parts, 233)


if __name__ == "__main__":
    build()
