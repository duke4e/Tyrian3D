"""A ball painted as the shots' sprites paint theirs: lit from one side, in bands that are rings of the mesh round the
light's direction, so that no face is cut (shots_objects.py's RetroBall marbles and steel ball, polish_shot_novelty.py's
gum balls, sidekicks_small.py's Satellite Marlo; 2026-12-22, the critic's finding that these were plain one-coloured
spheres). As polish_shot_protron.pearl, but whole: round underneath too, so that it is a ball from the side as well.

- ball: the ball, bands [(up to this angle from the light in degrees, material)].
- lens: a highlight standing a little proud of it round a direction, in bands of its own.
- crescent: the light thrown back inside its far rim, pointed at both ends.
Coordinates as in tyrkit; the ball's middle is where the caller says, squash its height over its width.
"""
import math

from mathutils import Vector

from sidekick_kit import k


def frame(axis):
    """(axis, side, other): the directions a ball's rings are built in."""
    axis = Vector(axis).normalized()
    side = Vector((0.0, 0.0, 1.0)).cross(axis)
    side = side.normalized() if side.length > 1e-6 else Vector((1.0, 0.0, 0.0))
    return axis, side, axis.cross(side).normalized()


def direction(axes, theta, phi):
    """The direction theta degrees from the axis, phi degrees round it."""
    axis, side, other = axes
    t, p = math.radians(theta), math.radians(phi)
    return math.cos(t) * axis + math.sin(t) * (math.cos(p) * side + math.sin(p) * other)


def painted(name, verts, faces, mats, angle=60.0):
    obj = k.mesh_object(name, verts, faces)
    used = []
    for m in mats:
        if m not in used:
            used.append(m)
            obj.data.materials.append(m)
    for poly, m in zip(obj.data.polygons, mats):
        poly.material_index = used.index(m)
    k.recalc_normals(obj)
    return k.smooth(obj, angle)


def ball(name, centre, radius, axis, bands, squash=0.94, segments=20, step=17.0, relief=None, wind=(0.0, 3, 0.0)):
    """The ball: rings round axis at the bands' borders and every `step` degrees at most between them.
    relief(d) -> how far the surface stands out (pixels) in the direction d. wind: (how far the bands' borders wave,
    degrees; how many times round; how much each is turned against the one before, radians): bands wound into one
    another, as stirred sugar."""
    reach, many, turning = wind
    centre = Vector(centre)
    axes = frame(axis)
    angles, low = [], 0.0
    for high in [b[0] for b in bands]:
        n = max(1, int(math.ceil((high - low) / step - 1e-6)))
        angles += [low + (high - low) * (i + 1) / n for i in range(n)]
        low = high
    angles = [a for a in angles if a < 179.0]

    def point(theta, phi, row=0):
        fade = math.sin(math.radians(min(max(theta - 12.0, 0.0), 90.0)))
        theta = min(theta + reach * fade * math.sin(many * math.radians(phi) + turning * row), 178.0)
        d = direction(axes, theta, phi)
        r = radius + (relief(d) if relief else 0.0)
        return centre + Vector((d.x * r, d.y * r, d.z * r * squash))

    def mat(theta):
        return next(b for b in bands if theta <= b[0] + 1e-6)[1]
    verts, faces, mats = [point(0.0, 0.0)], [], []
    for i, a in enumerate(angles):
        verts += [point(a, (j + 0.5 * (i % 2)) * 360.0 / segments, i) for j in range(segments)]
    verts.append(point(180.0, 0.0))
    for j in range(segments):
        faces.append((0, 1 + j, 1 + (j + 1) % segments))
        mats.append(mat(angles[0] / 2))
    for i in range(len(angles) - 1):
        a, b = 1 + i * segments, 1 + (i + 1) * segments
        for j in range(segments):
            jj = (j + 1) % segments
            m = mat((angles[i] + angles[i + 1]) / 2)
            faces += ([(a + j, b + j, a + jj), (a + jj, b + j, b + jj)] if i % 2 == 0
                      else [(a + j, b + j, b + jj), (a + j, b + jj, a + jj)])
            mats += [m, m]
    last, end = 1 + (len(angles) - 1) * segments, len(verts) - 1
    for j in range(segments):
        faces.append((last + (j + 1) % segments, last + j, end))
        mats.append(mat(179.0))
    return painted(name, verts, faces, mats)


def lens(name, centre, radius, axis, bands, squash=0.94, lift=0.4, segments=14, stretch=1.0):
    """A highlight on the ball: a low cap round axis, bands [(up to this angle, material)], `lift` high in its middle,
    `stretch` times as wide across as up and down."""
    centre = Vector(centre)
    axes = frame(axis)
    edge = bands[-1][0]
    angles, low = [], 0.0
    for high, m in bands:
        angles += [((low + high) / 2, m), (high, m)]
        low = high

    def point(theta, phi, sink=0.0):
        p = math.radians(phi)
        d = direction(axes, theta / math.hypot(math.cos(p) / stretch, math.sin(p)), phi)
        r = radius + 0.14 - sink + lift * (max(0.0, 1.0 - (theta / edge) ** 2)) ** 0.5
        return centre + Vector((d.x * r, d.y * r, d.z * r * squash))
    verts, faces, mats = [point(0.0, 0.0)], [], []
    for a, _ in angles:
        verts += [point(a, j * 360.0 / segments) for j in range(segments)]
    # (its edge goes straight down into the ball: the ball's own facets don't cut it ragged)
    verts += [point(edge, j * 360.0 / segments, 0.5) for j in range(segments)]
    angles.append((edge, bands[-1][1]))
    for j in range(segments):
        faces.append((0, 1 + j, 1 + (j + 1) % segments))
        mats.append(angles[0][1])
    for i in range(len(angles) - 1):
        a, b = 1 + i * segments, 1 + (i + 1) * segments
        for j in range(segments):
            jj = (j + 1) % segments
            faces.append((a + j, b + j, b + jj, a + jj))
            mats.append(angles[i + 1][1])
    obj = painted(name, verts, faces, mats)
    # (an open cap: its faces out from the ball)
    if sum((p.center - centre).dot(p.normal) for p in obj.data.polygons) < 0:
        obj.data.flip_normals()
    return obj


def crescent(name, centre, radius, axis, theta, half, reach, material, squash=0.94, lift=0.1, steps=14, middle=90.0):
    """A sickle of light on the ball theta degrees from the light, on the side away from it (seen from above): `half`
    degrees wide either way in its middle, running to points `reach` degrees round to both sides (middle: 90, or 270 on the light's own
    side)."""
    centre = Vector(centre)
    axes = frame(axis)
    verts, faces = [], []
    for i in range(steps + 1):
        t = 2.0 * i / steps - 1.0
        w = half * math.cos(0.5 * math.pi * t) ** 0.8 if abs(t) < 1.0 else 0.05
        for across, up in ((-1.0, 0.03), (0.0, lift), (1.0, 0.03)):
            d = direction(axes, theta + across * w, middle + reach * t)
            r = radius + up
            verts.append(centre + Vector((d.x * r, d.y * r, d.z * r * squash)))
    for i in range(steps):
        a, b = 3 * i, 3 * i + 3
        faces += [(a, b, b + 1, a + 1), (a + 1, b + 1, b + 2, a + 2)]
    obj = painted(name, verts, faces, [material] * len(faces))
    if sum((p.center - centre).dot(p.normal) for p in obj.data.polygons) < 0:
        obj.data.flip_normals()
    return obj
