"""Flesh: solid creatures sculpted from balls and tapering limbs that grow into one another (2026-12-22, the model
critic's findings on the reliefs of polish_gyges_wall.py and others: flat, blocky, torn along their edges).

A Flesh is a list of shapes in the picture's plane (x, y as the sprite draws them, z up), each joined to those before
it by a smooth union (its `blend`: how far, in pixels, the two run into one another) or cut into them (dent, groove).
mesh() finds its surface on a grid (surface nets: a point in each cell the surface runs through), thins it out
(Blender's collapse decimation) and moves the points back onto the surface, whose slope gives the normals: round from
every side, its flanks curving under, no steps, no walls. paint() colours it in palette shades by a tone (a function
of place, normal and how deep in a fold a point lies: folds()), the borders between two shades cut along the tone's
smooth contour (polish_machine_kit.split_along) and never along the triangles. pieces() cuts it along the sprites'
edges, the same points on both sides, the cuts closed with flesh; its underside is cut at z 0 and left open (never
seen).

ink: a shape may name another ink than the first ("skin"); a point is painted in the ink of the shape it lies nearest
to, the border between them a smooth contour too.

Deterministic: no random numbers. Needs numpy; coordinates as in tyrkit.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import polish_machine_kit as mk


def smin(a, b, blend):
    """The union of two distances, blended over `blend` pixels."""
    if blend <= 1e-6:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / blend, 0.0, 1.0)
    return b + (a - b) * h - blend * h * (1.0 - h)


def spline(points, step=0.8):
    """A Catmull-Rom curve through points of any number of values (x, y, z, r ...), about `step` pixels apart."""
    p = np.array(points, float)
    if len(p) < 3:
        n = max(2, int(math.ceil(np.linalg.norm(p[-1, :3] - p[0, :3]) / step)) + 1)
        t = np.linspace(0.0, 1.0, n)[:, None]
        return p[0] * (1 - t) + p[-1] * t
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        n = max(1, int(math.ceil(np.linalg.norm(c[:3] - b[:3]) / step)))
        for j in range(n):
            t = j / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t +
                              (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-1])
    out = np.array(out)
    out[:, 3] = np.maximum(out[:, 3], 0.05)
    return out


class Ball:
    """An ellipsoid: middle, radii, turned `angle` degrees about z and, before that, `tip` degrees about its own y."""

    def __init__(self, centre, radii, angle=0.0, tip=0.0):
        self.c, self.r = np.array(centre, float), np.array(radii, float)
        a, b = math.radians(angle), math.radians(tip)
        rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
        self.m = rz @ ry
        self.reach = float(self.r.max())

    def __call__(self, P):
        q = (P - self.c) @ self.m
        k0 = np.linalg.norm(q / self.r, axis=-1)
        k1 = np.linalg.norm(q / (self.r * self.r), axis=-1)
        return np.where(k1 > 1e-9, k0 * (k0 - 1.0) / np.maximum(k1, 1e-9), -self.r.min())

    def box(self):
        return self.c - self.reach, self.c + self.reach


class Limb:
    """A tube along a smooth curve: points (x, y, z, radius); flat: its height over its width; rings (every so many
    pixels, how deep, from which share of its length to which): folds round it."""

    def __init__(self, points, flat=1.0, rings=None, step=0.8, closed=False):
        if closed:
            points = list(points) + [points[0]]
        s = spline(points, step)
        self.a, self.b, self.flat = s[:-1], s[1:], flat
        seg = np.linalg.norm(self.b[:, :3] - self.a[:, :3], axis=1)
        self.along = np.concatenate([[0.0], np.cumsum(seg)])
        self.rings = rings

    def __call__(self, P):
        best = np.full(P.shape[:-1], 1e9)
        scale = np.array([1.0, 1.0, 1.0 / self.flat])
        total = self.along[-1]
        for i in range(len(self.a)):
            a, b = self.a[i], self.b[i]
            d = (b[:3] - a[:3]) * scale
            q = (P - a[:3]) * scale
            t = np.clip((q @ d) / max(1e-9, float(d @ d)), 0.0, 1.0)
            r = a[3] + t * (b[3] - a[3])
            if self.rings is not None:
                every, deep, lo, hi = self.rings
                s = self.along[i] + t * (self.along[i + 1] - self.along[i])
                u = s / max(total, 1e-9)
                fade = np.clip((u - lo) / 0.08, 0, 1) * np.clip((hi - u) / 0.08, 0, 1)
                r = r - deep * fade * (0.5 + 0.5 * np.cos(2 * math.pi * s / every)) ** 3
            best = np.minimum(best, np.linalg.norm(q - t[..., None] * d, axis=-1) - r)
        return best

    def box(self):
        p = np.vstack([self.a, self.b])
        r = p[:, 3:4]
        return (p[:, :3] - r).min(0), (p[:, :3] + r).max(0)


class Hull:
    """A block between planes ((nx, ny, nz), a point on it), its edges rounded over `soft` pixels."""

    def __init__(self, planes, soft, box):
        self.n = [np.array(n, float) / np.linalg.norm(n) for n, _ in planes]
        self.o = [float(n @ np.array(p, float)) for n, (_, p) in zip(self.n, planes)]
        self.soft, self.bounds = soft, box

    def __call__(self, P):
        out = P @ self.n[0] - self.o[0]
        for n, o in zip(self.n[1:], self.o[1:]):
            out = -smin(-out, -(P @ n - o), self.soft)
        return out

    def box(self):
        return np.array(self.bounds[0], float), np.array(self.bounds[1], float)


def block(outline, tops, slant=25.0, soft=1.4, bottom=-6.0):
    """A Hull over a convex outline (x, y at z 0, counter-clockwise), its sides leaning in by `slant` degrees, under
    the planes `tops` ((normal), (point))."""
    pts = [np.array(p, float) for p in outline]
    s = math.radians(slant)
    planes = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        d = (b - a) / np.linalg.norm(b - a)
        planes.append(((d[1] * math.cos(s), -d[0] * math.cos(s), math.sin(s)), (a[0], a[1], 0.0)))
    planes += list(tops)
    xy = np.array(pts)
    grow = -bottom * math.tan(s) + 0.5
    high = max(p[2] for _, p in tops) + 3.0
    return Hull(planes, soft, ((*(xy.min(0) - grow), bottom), (*(xy.max(0) + grow), high)))


class Flesh:
    def __init__(self):
        self.shapes = []          # (shape, blend, cut, ink)
        self.ground = 0.0         # where mesh() cut it (None: nowhere)

    def ball(self, centre, radii, angle=0.0, tip=0.0, blend=1.2, ink="skin"):
        self.shapes.append((Ball(centre, radii, angle, tip), blend, False, ink))
        return self

    def limb(self, points, blend=1.0, flat=1.0, rings=None, ink="skin", closed=False):
        self.shapes.append((Limb(points, flat, rings, closed=closed), blend, False, ink))
        return self

    def dent(self, centre, radii, angle=0.0, tip=0.0, blend=0.6):
        self.shapes.append((Ball(centre, radii, angle, tip), blend, True, None))
        return self

    def groove(self, points, blend=0.5, flat=1.0, closed=False):
        self.shapes.append((Limb(points, flat, closed=closed), blend, True, None))
        return self

    def add(self, shape, blend=1.0, ink="skin"):
        """Any shape: a callable distance with a box()."""
        self.shapes.append((shape, blend, False, ink))
        return self

    def height(self, x, y, top=24.0):
        """How high the surface stands at x, y (the highest point there; 0 where there is none)."""
        z = top
        for _ in range(160):
            d = float(self(np.array([[x, y, z]]))[0])
            if d < 0.004 or z < 0:
                break
            z -= max(0.6 * d, 0.004)
        return max(z, 0.0)

    def ridge(self, points, blend=0.8, ink="skin"):
        """A limb laid on the surface as it is so far: points (x, y, how far it stands out, radius)."""
        return self.limb([(x, y, self.height(x, y) + out - w, w) for x, y, out, w in points], blend, ink=ink)

    def crack(self, points, blend=0.5):
        """A groove cut into the surface as it is so far: points (x, y, depth, radius)."""
        return self.groove([(x, y, self.height(x, y) + w - deep, w) for x, y, deep, w in points], blend)

    def __call__(self, P):
        P = np.asarray(P, float)
        out = None
        for shape, blend, cut, _ in self.shapes:
            d = shape(P)
            if out is None:
                out = d
            elif cut:
                out = -smin(-out, d, blend)
            else:
                out = smin(out, d, blend)
        return out

    def coverage(self, w, h, left, top, step=0.6):
        """Which pixels of a w x h picture (its top left corner at left, top) the camera sees the solid in (from straight
        above the picture's plane, as the shear to the camera does): their middles, an array of rows."""
        X, Y = np.meshgrid(left + np.arange(w) + 0.5, top - np.arange(h) - 0.5)
        best = np.full(X.shape, 1e9)
        for z in np.arange(0.1, self.box()[1][2], step):
            best = np.minimum(best, self(np.stack([X, Y, np.full(X.shape, z)], -1)))
        return best < 0.0

    def ink_field(self, P, ink):
        """How much nearer a point lies to the skin of this ink's shapes than to the others' (negative: this ink's). (To
        their skin from inside too: the floor of a dent is what lies bare there.)"""
        P = np.asarray(P, float)
        own, other = np.full(P.shape[:-1], 1e3), np.full(P.shape[:-1], 1e3)
        for shape, _, cut, name in self.shapes:
            if cut:
                continue
            d = np.abs(shape(P))
            if name == ink:
                own = np.minimum(own, d)
            else:
                other = np.minimum(other, d)
        return own - other

    def inks(self):
        return sorted({ink for _, _, cut, ink in self.shapes if not cut})

    def slope(self, P, e=0.04):
        P = np.asarray(P, float)
        g = np.stack([self(P + e * axis) - self(P - e * axis) for axis in np.eye(3)], -1) / (2 * e)
        return g

    def box(self):
        lo = np.min([s.box()[0] for s, _, cut, _ in self.shapes if not cut], 0)
        hi = np.max([s.box()[1] for s, _, cut, _ in self.shapes if not cut], 0)
        return lo - 0.5, hi + 0.5

    def folds(self, P, N, others=(), steps=(0.7, 1.6, 3.0), ground=0.5):
        """0 in the deepest fold, 1 on an open crest: how free the space over a point is (of this flesh, of the other
        solids given and, by the share `ground`, of the ground at z 0)."""
        total = np.zeros(len(P))
        for s in steps:
            Q = P + N * s
            d = self(Q)
            for o in others:
                d = np.minimum(d, o(Q))
            free = np.clip(d / s, 0.0, 1.0)
            if ground > 0 and self.ground is not None:
                free = free * (1.0 - ground + ground * np.clip((Q[:, 2] - self.ground) / s, 0.0, 1.0))
            total += free
        return total / len(steps)

    # --- The surface ---------------------------------------------------------------------------------------------------

    def settle(self, P, rounds=3, reach=0.4):
        """Points moved onto the surface (Newton's steps down the field)."""
        P = P.copy()
        for _ in range(rounds):
            f, g = self(P), self.slope(P)
            move = -(f / np.maximum((g * g).sum(1), 1e-3))[:, None] * g
            far = np.linalg.norm(move, axis=1)
            P += move * np.minimum(1.0, reach / np.maximum(far, 1e-9))[:, None]
        return P

    def nets(self, h=0.5, low=-0.8):
        """The surface over z `low` as vertices and quads."""
        lo, hi = self.box()
        lo[2] = max(lo[2], low)
        n = np.ceil((hi - lo) / h).astype(int) + 1
        axes = [lo[i] + h * np.arange(n[i]) for i in range(3)]
        F = np.empty(n)
        X, Y = np.meshgrid(axes[0], axes[1], indexing="ij")
        for kz, z in enumerate(axes[2]):
            F[:, :, kz] = self(np.stack([X, Y, np.full_like(X, z)], -1))
        inside = F < 0
        corners = [(i, j, m) for i in (0, 1) for j in (0, 1) for m in (0, 1)]
        count = sum(inside[i:n[0] - 1 + i, j:n[1] - 1 + j, m:n[2] - 1 + m].astype(int) for i, j, m in corners)
        cells = np.argwhere((count > 0) & (count < 8))
        index = -np.ones(n - 1, int)
        index[tuple(cells.T)] = np.arange(len(cells))
        total, hits = np.zeros((len(cells), 3)), np.zeros(len(cells))
        for a in corners:
            for axis in range(3):
                if a[axis]:
                    continue
                b = list(a)
                b[axis] = 1
                ca, cb = cells + np.array(a), cells + np.array(b)
                fa, fb = F[tuple(ca.T)], F[tuple(cb.T)]
                cross = (fa < 0) != (fb < 0)
                t = np.where(cross, fa / np.where(cross, fa - fb, 1.0), 0.0)
                p = ca + t[:, None] * (cb - ca)
                total += p * cross[:, None]
                hits += cross
        verts = lo + h * total / hits[:, None]
        quads = []
        for axis in range(3):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            step = np.zeros(3, int)
            step[axis] = 1
            top = n - step
            A = inside[:top[0], :top[1], :top[2]]
            B = inside[step[0]:, step[1]:, step[2]:]
            edges = np.argwhere(A != B)
            ok = (edges[:, u] > 0) & (edges[:, v] > 0) & (edges[:, u] < n[u] - 1) & (edges[:, v] < n[v] - 1)
            edges = edges[ok]
            du, dv = np.zeros(3, int), np.zeros(3, int)
            du[u], dv[v] = 1, 1
            ring = [index[tuple((edges - du - dv).T)], index[tuple((edges - dv).T)], index[tuple(edges.T)],
                    index[tuple((edges - du).T)]]
            q = np.stack(ring, 1)
            out = A[tuple(edges.T)]
            q[~out] = q[~out][:, ::-1]
            quads.append(q)
        return verts, np.vstack(quads)

    def mesh(self, triangles, h=0.5, ground=0.0):
        """The surface as a bmesh of about that many triangles, cut at the ground's height (open below; None: whole)."""
        verts, quads = self.nets(h, -1e9 if ground is None else ground - 0.8)
        verts = self.settle(verts, 2)
        me = bpy.data.meshes.new("flesh")
        me.from_pydata(verts.tolist(), [], quads.tolist())
        me.validate()
        obj = bpy.data.objects.new("flesh", me)
        bpy.context.scene.collection.objects.link(obj)
        have = 2 * len(quads)
        if have > triangles:
            mod = obj.modifiers.new("thin", "DECIMATE")
            mod.ratio = triangles / have
            mk.apply(obj)
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bpy.data.objects.remove(obj, do_unlink=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        self.resettle(bm)
        self.ground = ground
        if ground is not None:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=(0, 0, ground),
                                   plane_no=(0, 0, -1), clear_outer=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        return bm

    def resettle(self, bm):
        bm.verts.ensure_lookup_table()
        P = np.array([v.co for v in bm.verts])
        Q = self.settle(P, 3)
        for v, q in zip(bm.verts, Q):
            v.co = q

    # --- Its colours ---------------------------------------------------------------------------------------------------

    def paint(self, bm, tone, shades, others=()):
        """Cuts the mesh along the borders between its inks and between their shades and returns each face's key
        (ink, palette index): tone(ink, P, N, folds) the shade (0-15) wanted, shades[ink] the palette indices of one ramp
        there are."""
        names = self.inks()
        layer = bm.faces.layers.int.new("ink")

        def points():
            bm.verts.ensure_lookup_table()
            bm.verts.index_update()
            P = np.array([v.co for v in bm.verts])
            g = self.slope(P)
            return P, g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]

        def split(values, threshold, ink=None):
            cut_along(bm, values, threshold, None if ink is None else lambda f: f[layer] == ink)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        # The inks' borders: a face lies on one side of each, told by its corners off the border.
        fields = {name: self.ink_field(points()[0], name) for name in names} if len(names) > 1 else {}
        fields = {name: dict(zip(bm.verts, f.tolist())) for name, f in fields.items()}
        ink_of = {}
        if len(names) > 1:
            for name in names[1:]:
                before = set(bm.verts)
                split(fields[name], 0.0)
                new = [v for v in bm.verts if v not in before]
                if new:
                    P = np.array([v.co for v in new])
                    for other in names:
                        if other != name:
                            fields[other].update(zip(new, self.ink_field(P, other).tolist()))
        for f in bm.faces:
            ink_of[f] = min(names, key=lambda n: sum(fields[n][v] for v in f.verts)) if fields else names[0]
        for f, name in ink_of.items():
            f[layer] = names.index(name)
        # Each ink's shades: the tone at the points, the faces cut along its contours halfway between two shades.
        P, N = points()
        F = self.folds(P, N, others)
        tones = {name: dict(zip(bm.verts, np.asarray(tone(name, P, N, F)).tolist())) for name in names}
        for name in names:
            own = [s & 15 for s in shades[name]]
            for a, b in zip(own, own[1:]):
                before = set(bm.verts)
                split(tones[name], (a + b) / 2.0, names.index(name))
                new = [v for v in bm.verts if v not in before]
                if new and len(names) > 1:
                    Q = np.array([v.co for v in new])
                    g = self.slope(Q)
                    M = g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
                    G = self.folds(Q, M, others)
                    for other in names:
                        if other != name:
                            tones[other].update(zip(new, np.asarray(tone(other, Q, M, G)).tolist()))
        keep = {}
        for f in bm.faces:
            name = names[f[layer]]
            t = sum(tones[name][v] for v in f.verts) / len(f.verts)
            keep[f] = (name, min(shades[name], key=lambda s: abs((s & 15) - t)))
        return keep

    def sculpt(self, triangles, tone, shades, others=(), h=0.5, ground=0.0):
        """The painted surface as plain data (vertices, triangles, each triangle's key (ink, shade)): what finish()
        takes, however often the scene is emptied in between."""
        bm = self.mesh(triangles, h, ground)
        keys = self.paint(bm, tone, shades, others)
        bm.verts.index_update()
        data = ([tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces],
                [keys[f] for f in bm.faces])
        bm.free()
        return data

    def finish(self, data, name, mats, planes=(), cap=None):
        """sculpt()'s surface cut by planes ((x, y, z) on it, outward normal: what lies beyond is taken away), its cuts
        closed with the material `cap`, as an object whose normals are the surface's; None if nothing is left."""
        order = list(mats)
        slot = {key: i for i, key in enumerate(order)}
        work = bmesh.new()
        verts = [work.verts.new(v) for v in data[0]]
        for tri, key in zip(data[1], data[2]):
            if work.faces.get([verts[i] for i in tri]) is None:
                work.faces.new([verts[i] for i in tri]).material_index = slot[key]
        layer = work.faces.layers.int.new("cap")
        for co, no in planes:
            if not work.faces:
                break
            result = bmesh.ops.bisect_plane(work, geom=work.verts[:] + work.edges[:] + work.faces[:], dist=1e-5,
                                            plane_co=co, plane_no=no, clear_outer=True)
            if cap is None:
                continue
            edges = [e for e in result["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and
                     len(e.link_faces) == 1]
            made = close_cut(work, edges, Vector(no))
            for f in made:
                f[layer] = 1
                f.material_index = slot[cap]
        if not work.faces:
            work.free()
            return None
        bmesh.ops.triangulate(work, faces=[f for f in work.faces if len(f.verts) > 3])
        work.normal_update()
        work.verts.index_update()
        work.verts.ensure_lookup_table()
        P = np.array([v.co for v in work.verts])
        g = self.slope(P)
        N = g / np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
        me = bpy.data.meshes.new(name)
        caps = [f[layer] for f in work.faces]
        work.to_mesh(me)
        work.free()
        for key in order:
            me.materials.append(mats[key])
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        normals = []
        for poly, c in zip(me.polygons, caps):
            for li in poly.loop_indices:
                n = poly.normal if c else N[me.loops[li].vertex_index]
                normals.append(tuple(n))
        me.normals_split_custom_set(normals)
        me.update()
        obj = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def cut_along(bm, values, threshold, wanted=None, snap=0.2):
    """Cuts the triangles (those wanted(face) is true of) along the contour where the points' values (a dict) cross
    threshold, as polish_machine_kit.split_along does, but a contour that passes a point by less than `snap` of an edge
    runs through it: no slivers, a third of the triangles."""
    def crossing():
        for e in list(bm.edges):
            a, b = e.verts
            fa, fb = values[a], values[b]
            if (fa - threshold) * (fb - threshold) < 0 and (wanted is None or any(wanted(f) for f in e.link_faces)):
                yield e, a, b, (threshold - fa) / (fb - fa)
    for e, a, b, t in crossing():
        if t < snap and values[a] != threshold:
            values[a] = threshold
        elif t > 1.0 - snap and values[b] != threshold:
            values[b] = threshold
    for e, a, b, t in list(crossing()):
        _, v = bmesh.utils.edge_split(e, a, t)
        values[v] = threshold
    for f in list(bm.faces):
        if wanted is not None and not wanted(f):
            continue
        ends = [v for v in f.verts if values[v] == threshold]
        if len(ends) == 2 and not any(ends[1] in e.verts for e in ends[0].link_edges):
            bmesh.utils.face_split(f, ends[0], ends[1])


def drawn_tone(shade_at, middle, share=0.62, lift=0.0, spread=1.0, floor=None):
    """A tone for sculpt(): the sprite's own shading (shade_at(x, y), blurred) by `share` round `middle`, darker in the
    folds and on the flanks, lighter on the crests; floor: the darkest the sprite's shading may take it."""
    def tone(ink, P, N, folds):
        drawn = np.asarray(shade_at(P[:, 0], P[:, 1]))
        if floor is not None:
            drawn = np.maximum(drawn, floor)
        return (middle + lift + share * (drawn - middle) +
                spread * (4.6 * (folds - 0.72) + 1.6 * (np.clip(N[:, 2], 0, 1) - 0.6)))
    return tone


def close_cut(bm, edges, normal):
    """Closes a cut of an open-bottomed solid: its rim's loose ends (at the ground) joined, the loops filled. Returns
    the new faces, facing along `normal`."""
    if not edges:
        return []
    ends = {}
    for e in edges:
        for v in e.verts:
            ends[v] = ends.get(v, 0) + 1
    loose = sorted([v for v, n in ends.items() if n == 1], key=lambda v: (round(v.co.x, 4), round(v.co.y, 4)))
    extra = []
    for a, b in zip(loose[::2], loose[1::2]):
        e = bm.edges.get((a, b)) or bm.edges.new((a, b))
        extra.append(e)
    before = set(bm.faces)
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges + extra, normal=normal)
    made = [f for f in bm.faces if f not in before]
    for f in made:
        f.normal_update()
        if f.normal.dot(normal) < 0:
            f.normal_flip()
    return made


def box_planes(x0=None, x1=None, y0=None, y1=None):
    """finish()'s planes for a box of the picture's plane (None: open there)."""
    out = []
    if x0 is not None:
        out.append(((x0, 0, 0), (-1, 0, 0)))
    if x1 is not None:
        out.append(((x1, 0, 0), (1, 0, 0)))
    if y0 is not None:
        out.append(((0, y0, 0), (0, -1, 0)))
    if y1 is not None:
        out.append(((0, y1, 0), (0, 1, 0)))
    return out
