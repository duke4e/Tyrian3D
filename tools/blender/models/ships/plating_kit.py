"""Helpers of the player's ships rebuilt as plated craft (2026-12-19, after the critic's finding that they were bare
smooth capsules, slabs and tubes beside their sprites and beside the enemies): silver.py, storm.py, gencore2.py,
uship.py, nortship.py, petezoomer.py, rumbottle.py and dragon.py (the two joke ships and the dragon stay what they
are, built with the same helpers). Not a model script itself.

A ship is built as the polished enemies are (enemies/polish_machine_kit.py, whose solids, booleans, bevels and checks
these helpers use): hard-edged hulls lofted through cross-sections with chines (hull), flat parts with sloping tops
(plate: wings, fins, pylons, blocks), their edges bevelled and their flat faces kept flat (edge); on them armour:
plates standing a little proud of the body they lie on, cut out of a copy of it pushed out along its normals
(armour), so that they follow its facets exactly and the body shows between them as the sprite's dark panel lines;
dark lines laid into a surface (seam); nozzles, canopies and lamps. Faces take their materials by where they look
(paint_slopes): lighter above, darker at the sides, as the sprites draw them.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen (the nose), +Z towards the camera; the
origin is the centre of the sprite's cell. X(col) and Y(row) take pixel edges: column c of a 24 x 28 cell covers
X(c) .. X(c + 1), row r covers Y(r + 1) .. Y(r); P() turns an outline of (column, row) edges into model units.

The game centres a ship's model in height, rolls it about its nose's line as it banks and looks at it from 20
degrees off straight down: sides and a little of the underside show, so every part is closed underneath. It adds the
engines' glow and flame itself, behind the middle of the sprite's tail (mainint.c: 12 pixels under the centre).

finish() takes the options after "--": --out <file.glb> (default assets/models/ships/<name>.glb), --check <sheets
dir> (the top view's coverage against the sprite's pixels, sheets exported by TYR3D_EXTRACT), --preview <prefix>
(<prefix>_top.png framed like the sprite and <prefix>_3q.png), --stats 1 (the parts' triangles and bounds). It
refuses a model of more than 15 materials: the game's loader keeps no more (render_gpu_internal.h: palette_index[16],
slot 0 unused; parts past the 15th are not drawn or lose their colour, without a warning), and one whose parts reach
more than 40 units from the origin (a bevel wider than a thin part can take throws corners far out).
"""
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
MAX_MATERIALS = 15


# --- Pixels -----------------------------------------------------------------------------------------------------------

def X(col, width=24):
    """The x of a pixel column's left edge."""
    return col - width / 2.0


def Y(row):
    """The y of a pixel row's upper edge."""
    return 14.0 - row


def P(points, width=24, dx=0.0, dy=0.0):
    """An outline given in (column, row) pixel edges, in model units."""
    return [(X(c, width) + dx, Y(r) + dy) for c, r in points]


def ccw(outline):
    area = sum(outline[i][0] * outline[(i + 1) % len(outline)][1] - outline[(i + 1) % len(outline)][0] * outline[i][1]
               for i in range(len(outline)))
    return list(outline) if area > 0 else list(reversed(outline))


def flip(points, axis=0.0):
    """Points mirrored across x = axis, in reverse order (a left half's outline runs on into the right half's)."""
    return [(2 * axis - x, y) for x, y in reversed(points)]


def inset(outline, d):
    """A convex or nearly convex outline moved in by d (its corners along their bisectors)."""
    pts = ccw(outline)
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        m = n1 + n2
        m = m.normalized() if m.length > 1e-6 else n1
        q = p1 + m * (d / max(m.dot(n1), 0.5))
        out.append((q.x, q.y))
    return out


# --- Materials --------------------------------------------------------------------------------------------------------

def pal(name, index, metallic=0.4, roughness=0.3, glow=None, strength=1.0, alpha=None):
    """A palette material (named <name>@<index>: the game colours it from the level's palette). glow: a palette index
    or an (r, g, b) it emits, strength at most about 1.5 (more burns out under the game's bloom)."""
    if isinstance(glow, int):
        glow = k.level_palette()[glow]
    return k.material(name, palette=index, metallic=metallic, roughness=roughness, emission=glow,
                      emission_strength=strength, alpha=alpha)


# --- Bodies -----------------------------------------------------------------------------------------------------------

def hull(name, stations, mat, x=0.0, tail=None, nose=None):
    """A hull lofted along y through hard-edged cross-sections. stations: [(y, [(u, z), ...]), ...] by rising y, each
    the right half's corners from the keel up to the deck (u from the middle line; the left half is its mirror image;
    a first or last corner on the middle line, u = 0, is a keel's or a ridge's edge: then in every station). The
    ends are closed flat, or by fans to tail and nose, (y, z) on the middle line."""
    on_keel = stations[0][1][0][0] == 0
    on_ridge = stations[0][1][-1][0] == 0
    rings = []
    for y, pts in stations:
        right = [Vector((x + u, y, z)) for u, z in pts]
        left = [Vector((x - u, y, z)) for u, z in reversed(pts)]
        if on_ridge:
            left = left[1:]
        if on_keel:
            left = left[:-1]
        rings.append(right + left)
    obj = k.loft(name, rings, mat, start_point=(x, tail[0], tail[1]) if tail else None,
                 end_point=(x, nose[0], nose[1]) if nose else None)
    return obj


def plate(name, outline, z0, z1, mat, top=None, bottom=None):
    """A flat part: the plan `outline` from z0 up to z1, or to top(x, y) (mk.plane: a sloping top) and from
    bottom(x, y)."""
    outline = ccw(outline)
    if top is None and bottom is None:
        return mk.prism(name, outline, z0, z1, mat)
    return mk.wedge(name, outline, z0, top or (lambda x, y: z1), mat, bottom)


def edge(obj, width=0.12, angle=30.0, segments=2, shade=None):
    """Rounds a body's hard edges a little and keeps its flat faces flat: the bright edges the sprites draw."""
    if width > 0:
        mk.bevel(obj, width, segments, angle)
    mk.shade(obj, shade if shade is not None else angle)
    return obj


def paint_slopes(obj, top=None, slope=None, side=None, under=None, limits=(0.82, 0.35, -0.3), where=None):
    """Materials by where a face looks: up (top), up and out (slope), sideways (side), down (under); None keeps the
    face's. where(centre): only the faces it is true for."""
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
        other = copy(obj, obj.name + "_r")
        other.data.transform(Matrix.Translation((2 * axis, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0)))
        other.data.flip_normals()
        out.append(other)
    return out


def armour(body, panels, lift=0.16, floor=None, bevel=0.05, sides=None):
    """Armour plates on a body: each (name, outline, material) is the part of the body's skin over the plan
    `outline`, standing lift proud of it (cut out of a copy of the body pushed out along its normals, above floor: by
    default the middle of the body's height), its cut edges bevelled; sides: a material for the plates' cut walls.
    The body shows between plates set a little apart as dark panel lines. Returns the plates."""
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
        cut = mk.prism(name, ccw(outline), floor, high.z + 2 * lift + 1.0, mat)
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
            mk.bevel(cut, bevel, 2, 50)  # (one segment: Blender 5.2's bevel threw a strip's corners out to infinity)
        mk.shade(cut, 35)
        out.append(cut)
    bpy.data.objects.remove(shell)
    return out


def resample(path, step):
    out = [tuple(path[0])]
    for a, b in zip(path, path[1:]):
        count = max(1, int(math.ceil(math.dist(a, b) / step)))
        out += [tuple(a[i] + (b[i] - a[i]) * j / count for i in range(2)) for j in range(1, count + 1)]
    return out


def seam(name, path, hit, mat, half=0.13, lift=0.04, depth=0.25, step=0.4):
    """A line laid into a surface along a plan path [(x, y), ...] (hit: mk.surface of the bodies under it): a thin
    bar standing lift over the surface, dark for a panel line, light for a rib (then a larger half-width and lift)."""
    pts, ups = [], []
    for x, y in resample(path, step):
        h = hit(x, y)
        if h is not None:
            pts.append(h[0].copy())
            ups.append(h[1].copy())
    if len(pts) < 2:
        print("seam: %s lies on nothing" % name)
        return None
    return k.smooth(mk.bar(name, pts, ups, half, lift, depth, mat, segments=8, power=4.0), 50)


def surface(objects):
    bpy.context.view_layer.update()
    return mk.surface(objects)


# --- Fittings ---------------------------------------------------------------------------------------------------------

def nozzle(name, x, y, z, radius, length, shell, dark, glow=None, squash=1.0, segments=16, flare=1.0, depth=None):
    """An engine nozzle pointing down the screen: its mouth at y, its root length up the screen: a bell with a lip,
    hollow (dark inside), with a glowing disc deep in it. flare: the mouth's radius over the root's."""
    depth = depth if depth is not None else min(length * 0.6, radius * 1.2)
    r1 = radius * flare
    profile = [(y + depth, r1 * 0.5), (y + 0.12, r1 * 0.78), (y, r1 * 0.9), (y + 0.02, r1),
               (y + length * 0.45, r1 * 0.97 + radius * 0.03), (y + length, radius)]
    rings = [k.ring(py, r, r * squash, segments, z=z, x=x) for py, r in profile]
    bell = k.loft(name, rings, shell, start_point=(x, y + depth, z), end_point=(x, y + length, z))
    k.smooth(bell, 40)
    inner = r1 * 0.8

    def pick(c, n):
        return dark if math.hypot(c.x - x, (c.z - z) / squash) < inner and c.y < y + depth + 0.01 else None
    mk.paint(bell, pick)
    out = [bell]
    if glow is not None:
        core = k.ellipsoid(name + "_glow", (x, y + depth * 0.75, z), (r1 * 0.55, depth * 0.3, r1 * 0.55 * squash), glow,
                           segments, 6)
        out.append(k.smooth(core, 60))
    return out


def canopy(name, centre, radii, glass, frame=None, shine=None, rim=0.3, segments=20, rings=10):
    """A canopy: a glass blob with a frame round its foot (a flatter, wider blob of the frame's material) and a
    small light streak at its upper left."""
    cx, cy, cz = centre
    rx, ry, rz = radii
    out = [k.smooth(k.ellipsoid(name, centre, radii, glass, segments, rings), 60)]
    if frame is not None:
        out.append(k.smooth(k.ellipsoid(name + "_frame", (cx, cy, cz), (rx + rim, ry + rim, rz * 0.45), frame, segments,
                                        rings), 60))
    if shine is not None:
        out.append(k.smooth(k.ellipsoid(name + "_shine", (cx - rx * 0.3, cy + ry * 0.3, cz + rz * 0.82),
                                        (rx * 0.3, ry * 0.32, rz * 0.2), shine, 10, 6), 60))
    return out


def cockpit(name, x, y_rear, y_front, half, z, height, glass, frame=None, rim=0.32):
    """A faceted canopy over y_rear .. y_front, half wide either side of x: glass panes rising from a sill at z to a
    narrow flat top, highest ahead of its middle, its ends sloping panes; frame: a chamfered sill plate under it and
    a bar across the glass."""
    length = y_front - y_rear
    rows = [(y_rear + 0.14 * length, 0.62, 0.6), (y_rear + 0.38 * length, 1.0, 0.95),
            (y_rear + 0.66 * length, 1.0, 1.0), (y_front - 0.12 * length, 0.66, 0.55)]
    stations = [(y, [(half * w, z - 0.4), (half * w, z + height * h * 0.3), (half * w * 0.42, z + height * h)])
                for y, w, h in rows]
    glass_obj = hull(name, stations, glass, x=x, tail=(y_rear, z + height * 0.08), nose=(y_front, z + height * 0.08))
    edge(glass_obj, 0.05, angle=25.0)
    out = [glass_obj]
    if frame is not None:
        hw, cut = half + rim, (half + rim) * 0.4
        plan = [(x - hw, y_rear + cut - rim), (x - hw + cut, y_rear - rim), (x + hw - cut, y_rear - rim),
                (x + hw, y_rear + cut - rim), (x + hw, y_front - cut + rim), (x + hw - cut, y_front + rim),
                (x - hw + cut, y_front + rim), (x - hw, y_front - cut + rim)]
        sill = mk.prism(name + "_frame", ccw(plan), z - 0.5, z + 0.2, frame)
        edge(sill, 0.1, segments=1)
        out.append(sill)
        y = y_rear + 0.52 * length  # a frame bar across the glass
        out.append(seam(name + "_bar", [(x - half, y), (x + half, y)], surface([glass_obj]), frame, half=0.11,
                        lift=0.05, step=0.25))
    return out


def lamp(name, centre, radii, mat, segments=12, rings=8):
    return k.smooth(k.ellipsoid(name, centre, radii, mat, segments, rings), 60)


def slot(name, x0, x1, y0, y1, z0, z1, mat):
    """A slot's dark bar: a thin box standing a little proud of a flat face."""
    return mk.box(name, x0, x1, y0, y1, z0, z1, mat)


def rod(name, points, radius, mat, segments=10, radii=None):
    """A round bar along 3D points (a barrel, a strut, a pipe)."""
    return k.smooth(mk.tube(name, points, radius, mat, segments, radii=radii), 50)


def turned(name, profile, mat, x=0.0, z=0.0, squash=1.0, segments=20, angle=40.0):
    """A part turned about a line along y at (x, z): profile [(y, radius), ...] by rising y."""
    return k.smooth(k.lathe(name, profile, mat, segments=segments, axis_x=x, axis_z=z, squash=squash), angle)


# --- Building ---------------------------------------------------------------------------------------------------------

def finish(name, parts, sheet, sprite, size=(24, 28)):
    """Checks, exports and previews a ship (the options in this file's docstring). sprite: its index in the sheet, or
    a list of the halves the game draws side by side."""
    options = k.args()
    parts = [p for p in parts if p is not None]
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
            low, high = mk.bounds([obj])
            print("  %-22s %5d triangles  x %7.2f..%7.2f  y %7.2f..%7.2f  z %6.2f..%6.2f" % (
                obj.name, len(obj.data.polygons), low.x, high.x, low.y, high.y, low.z, high.z))
    if "check" in options:
        mask = k.sprite_mask(os.path.join(options["check"], sheet + ".png"), sprite)
        mk.compare(name, mk.coverage(parts, *size), mask)
    # A bevel wider than a thin part's edges can take throws corners far out: no ship reaches 40 units.
    low, high = mk.bounds(parts)
    if max(abs(v) for v in (*low, *high)) > 40:
        raise RuntimeError("%s reaches from %s to %s: a part is broken" % (name, tuple(low), tuple(high)))
    # The game's loader keeps 15 materials a model (render_gpu_internal.h palette_index[16], slot 0 unused): parts
    # with a material past the 15th are not drawn or lose their palette colour, without a warning.
    names = mk.materials_of(parts)
    if len(names) > MAX_MATERIALS:
        raise RuntimeError("%s has %d materials, the game takes %d: %s" % (name, len(names), MAX_MATERIALS,
                                                                       ", ".join(names)))
    bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
    mk.report(name, parts, options.get("out", os.path.join(ASSETS, name + ".glb")))
    if "preview" in options:
        mk.preview(options["preview"], parts, size=size, distance=1.0 if size[0] <= 24 else 1.7)
