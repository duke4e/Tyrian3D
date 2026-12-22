#!/usr/bin/env python3
"""The arch STARFALL's flight goes through (src/rail.c, arches): assets/models/rail/arch.glb.

A steel gate (2026-12-22, the model critic's finding: the stone arch it was before, two pillars and a ring of plain
sandstone blocks, was one bare bent bar): two half-round lattice ribs, each of an inner and an outer chord, standing
on two lattice legs. Struts and zigzag braces tie each rib's chords, crossbars and diagonals the front rib to the back
one, so it is open through and through and shows its depth as the ship comes at it. On it: a sleeve with yellow and
black warning bands round each leg, a collar where the arch springs, a lamp housing on the crown with a glowing lens
on either face, marker lamps up both faces of the arch, and flared concrete footings with a bolted base plate.

Game pixels, Y up, the opening along Z, the base at y = 0 (drawn at its origin: models.cfg "origin"); the footings go
below the base, into the ground. As large and as wide open as the stone one: rail.c's ARCH_* match: opening INNER wide
either side of the middle, the arch springing at SPRING, its outer edge OUTER; nothing but the footings (4) and the
crown's housing (2) reaches into the opening, as the plinths and the keystone did.

usage: python tools/modelkit/make_rail_arch.py
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from modelkit.gltf import Material, Mesh, write_glb  # noqa: E402

INNER = 60.0   # the opening's half width, and the arch's inner radius
OUTER = 86.0   # the legs' outer face, and the arch's outer radius
SPRING = 64.0  # where the arch springs from the legs
DEPTH = 26.0   # along the flight
BELOW = -40.0  # the footings' foot, in the ground
CHORD = 2.5    # the chords' radius,
STRUT = 1.5    # the struts' and crossbars',
BRACE = 1.1    # and the diagonals'
BAYS = 12      # the arch's bays, between struts (15 degrees each)
OUT = os.path.join(HERE, "..", "..", "assets", "models", "rail", "arch.glb")

# (The flight comes at its shaded side, the sun ahead: light paint, and the bands' yellow lit a little of itself.)
STEEL = Material("gate_steel", (0.66, 0.69, 0.72), metallic=0.1, roughness=0.5)
BRACING = Material("gate_bracing", (0.30, 0.34, 0.39), metallic=0.1, roughness=0.55)
CONCRETE = Material("gate_concrete", (0.52, 0.49, 0.44), roughness=0.92)
YELLOW = Material("gate_yellow", (0.95, 0.60, 0.04), roughness=0.5, emissive=(0.14, 0.085, 0.004))
BLACK = Material("gate_black", (0.035, 0.035, 0.04), roughness=0.55)
LENS = Material("gate_lens", (1.0, 0.72, 0.30), roughness=0.3, emissive=(1.0, 0.62, 0.20))
MARKER = Material("gate_marker", (1.0, 0.20, 0.08), roughness=0.3, emissive=(1.0, 0.16, 0.05))
MESHES = {id(m): Mesh(m, name=m.name) for m in (STEEL, BRACING, CONCRETE, YELLOW, BLACK, LENS, MARKER)}


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(v):
    length = math.sqrt(dot(v, v)) or 1.0
    return (v[0] / length, v[1] / length, v[2] / length)


def face(mat, points, out):
    """A flat convex polygon facing the way of `out`."""
    n = unit(cross(sub(points[1], points[0]), sub(points[2], points[0])))
    if dot(n, out) < 0:
        points, n = points[::-1], (-n[0], -n[1], -n[2])
    mesh = MESHES[id(mat)]
    base = len(mesh.positions)
    mesh.positions += list(points)
    mesh.normals += [n] * len(points)
    for i in range(1, len(points) - 1):
        mesh.indices += [base, base + i, base + i + 1]


def frustum(mat, low, high):
    """A block between two rectangles (x0, x1, z0, z1, y), the low one and the high one."""
    def corners(r):
        x0, x1, z0, z1, y = r
        return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    a, b = corners(low), corners(high)
    middle = tuple(sum(p[k] for p in a + b) / 8 for k in range(3))
    sides = [a, b] + [[a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]] for i in range(4)]
    for s in sides:
        face(mat, s, sub(tuple(sum(p[k] for p in s) / 4 for k in range(3)), middle))


def box(mat, x0, x1, y0, y1, z0, z1, chamfer=0.0):
    """A box; its top edges cut off by `chamfer`."""
    x0, x1 = min(x0, x1), max(x0, x1)
    frustum(mat, (x0, x1, z0, z1, y0), (x0, x1, z0, z1, y1 - chamfer))
    if chamfer:
        frustum(mat, (x0, x1, z0, z1, y1 - chamfer), (x0 + chamfer, x1 - chamfer, z0 + chamfer, z1 - chamfer, y1))


def bar(mat, points, radius, sides=8):
    """A round bar along points, smooth round, open at its ends (they end inside other parts)."""
    mesh = MESHES[id(mat)]
    base = len(mesh.positions)
    last = len(points) - 1
    for i, p in enumerate(points):
        t = unit(sub(points[min(i + 1, last)], points[max(i - 1, 0)]))
        u = unit(cross(t, (0, 0, 1) if abs(t[2]) < 0.9 else (1, 0, 0)))
        v = cross(t, u)
        for j in range(sides):
            c, s = math.cos(2 * math.pi * (j + 0.5) / sides), math.sin(2 * math.pi * (j + 0.5) / sides)
            n = tuple(u[k] * c + v[k] * s for k in range(3))
            mesh.positions.append(tuple(p[k] + n[k] * radius for k in range(3)))
            mesh.normals.append(n)
    for i in range(last):
        for j in range(sides):
            a, b = base + i * sides + j, base + i * sides + (j + 1) % sides
            mesh.indices += [a, a + sides, b, b, a + sides, b + sides]


def drum(mat, centre, radius, z0, z1, sides=16, dome=0.0):
    """A disc-ended drum along z, its end at z1 bulging `dome` further."""
    x, y = centre
    ring = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)) for i in range(sides)]
    way = 1 if z1 > z0 else -1
    steps = [(1.0, z0), (1.0, z1)] + ([(0.8, z1 + way * dome * 0.6), (0.4, z1 + way * dome)] if dome else [])
    for (r0, a), (r1, b) in zip(steps, steps[1:]):
        for (c0, s0), (c1, s1) in zip(ring, ring[1:] + ring[:1]):
            quad = [(x + c0 * radius * r0, y + s0 * radius * r0, a), (x + c1 * radius * r0, y + s1 * radius * r0, a),
                    (x + c1 * radius * r1, y + s1 * radius * r1, b), (x + c0 * radius * r1, y + s0 * radius * r1, b)]
            face(mat, quad, (c0 + c1, s0 + s1, way * (2.0 if b != z1 else 0.0)))
    r, z = steps[-1]
    face(mat, [(x + c * radius * r, y + s * radius * r, z) for c, s in ring], (0, 0, way))


def clip(points, keep):
    """The part of a polygon of (u, v) where keep(u, v) >= 0 (a linear function)."""
    out = []
    for p, q in zip(points, points[1:] + points[:1]):
        a, b = keep(*p), keep(*q)
        if a >= 0:
            out.append(p)
        if (a >= 0) != (b >= 0):
            t = a / (a - b)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def banded(place, out, u0, u1, v0, v1, width, lean):
    """A rectangle of slanting yellow and black bands: place(u, v) puts its points in space."""
    lowest = min(u0 * lean, u1 * lean) + v0
    count = int((v1 - v0 + abs(lean) * (u1 - u0)) / width) + 1
    for i in range(count):
        a, b = lowest + i * width, lowest + (i + 1) * width
        part = clip([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], lambda u, v: v + u * lean - a)
        part = clip(part, lambda u, v: b - v - u * lean) if len(part) > 2 else part
        if len(part) > 2:
            face(BLACK if i % 2 else YELLOW, [place(u, v) for u, v in part], out)


def leg(side):
    """A leg: its footing, its base plate and bolts, its lattice, the banded sleeve and the collar."""
    inside, outside = INNER + CHORD, OUTER - CHORD   # the chords' middles
    z = DEPTH / 2 - CHORD

    def box_at(mat, a, b, y0, y1, half, chamfer=0.0):
        box(mat, side * a, side * b, y0, y1, -half, half, chamfer)

    # The footing: a block in the ground, flared; its top a little over it. The plate on it, six bolts round the edge.
    def rect(a, b, half, y):
        return (min(side * a, side * b), max(side * a, side * b), -half, half, y)
    frustum(CONCRETE, rect(INNER - 4, OUTER + 4, 17, BELOW), rect(INNER - 4, OUTER + 4, 17, 4))
    frustum(CONCRETE, rect(INNER - 4, OUTER + 4, 17, 4), rect(INNER - 1.5, OUTER + 2.0, 15.0, 10))
    box_at(BRACING, INNER - 0.5, OUTER + 1.5, 10, 12.2, 14.5)
    for x in (INNER + 1.6, (INNER + OUTER) / 2, OUTER - 0.4):
        for zz in (-12.6, 12.6):
            box(STEEL, side * (x - 1.5), side * (x + 1.5), 12.2, 14.6, zz - 1.5, zz + 1.5, 0.7)
    # The lattice: four chords, rungs and crossed diagonals on all four faces.
    for x in (inside, outside):
        for zz in (-z, z):
            bar(STEEL, [(side * x, 11.5, zz), (side * x, SPRING, zz)], CHORD)
    levels = [13.5, 37.5, 60.5]
    for y0, y1 in zip(levels, levels[1:]):
        for zz in (-z, z):
            bar(STEEL, [(side * inside, y1, zz), (side * outside, y1, zz)], STRUT)
            bar(BRACING, [(side * inside, y0, zz), (side * outside, y1, zz)], BRACE + 0.2, 6)
            bar(BRACING, [(side * outside, y0, zz), (side * inside, y1, zz)], BRACE + 0.2, 6)
        for x in (inside, outside):
            bar(STEEL, [(side * x, y1, -z), (side * x, y1, z)], STRUT)
            bar(BRACING, [(side * x, y0, -z), (side * x, y1, z)], BRACE, 6)
            bar(BRACING, [(side * x, y0, z), (side * x, y1, -z)], BRACE, 6)
    # The sleeve: a closed box round the leg, its four faces banded, a steel band over and under it.
    a, b, half, y0, y1 = INNER - 0.2, OUTER + 0.2, DEPTH / 2 + 0.2, 28.0, 45.0
    box_at(BRACING, a + 0.4, b - 0.4, y0, y1, half - 0.4)
    for way in (-1, 1):
        banded(lambda u, v, way=way: (side * u, v, way * half), (0, 0, way), a, b, y0, y1, 5.0, 0.9)
        x = b if way > 0 else a
        banded(lambda u, v, x=x: (side * x, v, u), (side * way, 0, 0), -half, half, y0, y1, 5.0, 0.9)
    for y in (y0 - 1.6, y1):
        box_at(STEEL, INNER - 0.6, OUTER + 0.6, y, y + 1.6, DEPTH / 2 + 0.6)
    # The collar the arch springs from.
    box_at(STEEL, INNER - 0.8, OUTER + 1.2, SPRING - 3.5, SPRING + 1.0, DEPTH / 2 + 1.0, 0.8)


def arch():
    """The two ribs, the lattice between their chords and across from one to the other."""
    inside, outside = INNER + CHORD, OUTER - CHORD
    z = DEPTH / 2 - CHORD

    def at(r, k, zz):
        a = math.pi * k / BAYS
        return (-math.cos(a) * r, SPRING + math.sin(a) * r, zz)

    for r in (inside, outside):
        for zz in (-z, z):
            bar(STEEL, [at(r, k / 3, zz) for k in range(3 * BAYS + 1)], CHORD)
    for k in range(1, BAYS):
        for zz in (-z, z):
            bar(STEEL, [at(inside, k, zz), at(outside, k, zz)], STRUT)
        for r in (inside, outside):
            bar(STEEL, [at(r, k, -z), at(r, k, z)], STRUT)
    for k in range(BAYS):
        flip = k % 2 if k < BAYS / 2 else (k + 1) % 2   # (the zigzag mirrored about the crown)
        for zz in (-z, z):
            r0, r1 = (outside, inside) if flip else (inside, outside)
            bar(BRACING, [at(r0, k, zz), at(r1, k + 1, zz)], BRACE + 0.2, 6)
        for r in (inside, outside):
            bar(BRACING, [at(r, k, -z), at(r, k + 1, z)], BRACE, 6)
            bar(BRACING, [at(r, k, z), at(r, k + 1, -z)], BRACE, 6)
    # The marker lamps, on every second strut's middle, on both faces.
    for k in (2, 4, 8, 10):
        for way in (-1, 1):
            x, y, _ = at((inside + outside) / 2, k, 0)
            drum(BRACING, (x, y), 3.4, way * (z - 1), way * (z + 2.2), 12)
            drum(MARKER, (x, y), 2.4, way * (z + 1), way * (z + 2.6), 12, 1.3)


def lamp():
    """The crown's lamp housing: a steel case across the arch, a roof on it, a lens on either face."""
    low, high = SPRING + INNER - 2, SPRING + OUTER + 2
    half = DEPTH / 2 + 2
    box(STEEL, -13, 13, low + 3, high, -half, half, 1.5)
    frustum(STEEL, (-9, 9, -half + 3, half - 3, low), (-13, 13, -half, half, low + 3))
    box(BRACING, -9, 9, high, high + 2, -half + 3, half - 3, 1.0)
    middle = (low + high) / 2 + 1
    for way in (-1, 1):
        drum(BRACING, (0, middle), 10.5, way * (half - 1), way * (half + 2.0), 20)
        drum(LENS, (0, middle), 8.0, way * half, way * (half + 2.4), 20, 2.2)
        for x in (-10.8, 10.8):  # its corner bolts
            for y in (low + 5.2, high - 3.6):
                box(BRACING, x - 1.1, x + 1.1, y - 1.1, y + 1.1, way * half - 0.5, way * half + 0.9)


def main():
    for side in (-1, 1):
        leg(side)
    arch()
    lamp()
    meshes = list(MESHES.values())
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_glb(OUT, meshes)
    points = [p for m in meshes for p in m.positions]
    size = " ".join("%s %.1f..%.1f" % ("xyz"[k], min(p[k] for p in points), max(p[k] for p in points)) for k in range(3))
    print("%s: %d triangles, %d materials, %s" % (os.path.normpath(OUT), sum(len(m.indices) // 3 for m in meshes),
                                                  len(meshes), size))


if __name__ == "__main__":
    main()
