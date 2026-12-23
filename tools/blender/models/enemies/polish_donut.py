"""The blue eyeball of EYESPY, NOSE DRIP, DELI RUIN, GLACIER and INVADERS (sheet 5 sprite 127, 2x2: 24 x 28 pixels; sky
and top layers). models.cfg: sprite 5 127 donut yaw=0, frame 5 129 donut_129, frame 5 131 donut_131 (the models keep the
names they had while the sprite was taken for a ring).

2026-12-23, the view critic's finding (EYESPY, the game's 2D picture beside its 3D one: "blue eyeballs are smooth blue
rings with a black hole, like doughnuts"): made again as what it is. It is the same eye as 5 79 (green_eye) and 5 270
(face_eye), in blue (ramp 3): a glossy ball with a near-black outline and a white glare at its upper left, and below its
middle a big iris that looks down the screen at the player and up at the camera, in a groove dark along its upper rim and
lit along its lower right, with lighter flecks round a black pupil and a glint at the pupil's upper left. Until then it was
a lopsided torus with a wrinkled throat (2026-10-18), and before that later_episodes.py's plain one.

The animation (127, 129 x3, 131 x3, 129 x3, 127 x2) squeezes the eyeball back and forth: wide (127: 23 x 19 pixels), round
(129: 21 x 21), tall (131: 19 x 23), the iris and pupil squeezed with it. One model a frame, the three alike but for the
ball's radii.

The model: polish_green_eye.py's eyeball (its painted_eye, its groove, cornea, fibres and flecks) with other shades. It
doesn't turn (yaw=0: the squeezed shapes belong to the screen's axes, so it can't aim), so what the sprite's light does is
painted here: the glare, the sclera's shades falling off to the lower right, the glint, the groove's dark upper and light
lower right wall. All of it glows a little in its own shade, or the side turned from the game's sun reads black.

Origin at the sprite's centre (pixel 12, 14); the ball's middle at (0.5, 1.5); +Y up the sprite, +Z towards the camera.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <enemy_5.png or the directory of the exported
sheets> (the silhouette of each frame), --preview <prefix>.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import polish_green_eye as eye  # noqa: E402
import tyrkit as k  # noqa: E402
from polish_balls import triangles  # noqa: E402
from polish_sphere_nozzle import smoothstep  # noqa: E402

CENTRE = Vector((0.5, 1.5, 0.0))
FRAMES = [("donut", 127, (11.2, 9.3, 9.3)), ("donut_129", 129, (10.3, 10.3, 9.6)), ("donut_131", 131, (9.3, 11.2, 9.3))]

LOOK_TILT = -27.0                      # degrees from straight up at the camera, down the screen
PUPIL, FLECKS, IRIS = 12.0, 17.0, 32.0  # degrees from the look
GROOVE = (32.0, 40.0)
GROOVE_DEPTH, CORNEA_BULGE, PUPIL_SINK = 0.075, 0.03, 0.012  # in units of the radius
FIBRES, FIBRE_WIDTH, FIBRE_WOBBLE, FIBRE_LOBES = 19, 0.36, 0.9, 3
FLECK_WAVE, FLECK_LOBES = 1.6, 9
LIGHT = Vector((-0.44, 0.46, 0.77)).normalized()  # where the sprite's glare is
SHADES = (0.30, 0.62, 0.82, 0.925, 0.962)         # the sclera's borders (the normal along LIGHT), dark to glare
OUTLINE_Z = 0.17                                  # the dark outline: the normal's z below it
GLINT = (Vector((-0.20, -0.12, 0.97)).normalized(), 6.0)  # the glint on the cornea: its direction, degrees

LOOKS = {  # shade of ramp 3, glow, roughness
    "outline": (0x1, 0.0, 0.45), "sclera0": (0x7, 0.22, 0.32), "sclera1": (0x9, 0.26, 0.25), "sclera2": (0xa, 0.32, 0.22),
    "sclera3": (0xb, 0.4, 0.2), "sclera4": (0xc, 0.45, 0.2), "glare": (0xe, 0.7, 0.2), "rim_dark": (0x2, 0.0, 0.35),
    "rim_light": (0x9, 0.35, 0.25), "iris": (0x4, 0.25, 0.12), "fibre": (0x6, 0.3, 0.12), "flecks": (0x7, 0.32, 0.12),
    "pupil": (0x0, 0.0, 0.06), "glint": (0xd, 0.6, 0.15),
}


def materials():
    pal = k.level_palette()
    mats = {}
    for key, (shade, glow, rough) in LOOKS.items():
        index = 0x30 + shade
        more = dict(emission=pal[index], emission_strength=glow) if glow else {}
        mats[key] = k.material(f"beye_{key}", palette=index, metallic=0.0, roughness=rough, **more)
    return mats


def eyeball(name, radii):
    eye.LOOK_TILT = LOOK_TILT
    shape = eye.Eye(CENTRE, radii)
    mean = sum(radii) / 3

    def rim(p, n):
        return n.z

    def lit(p, n):
        return n.dot(LIGHT)

    def round_look(p, n):
        return eye.from_look(shape.last)[0]

    def groove_side(p, n):
        """Above 0 on the groove's lower right wall."""
        look, across, along = eye.look_frame()
        d = shape.last - look * shape.last.dot(look)
        side = d.normalized().dot(Vector((0.62, -0.78, 0.0))) if d.length > 1e-6 else 0.0
        return side - 0.35 if GROOVE[0] < eye.from_look(shape.last)[0] < GROOVE[1] else -1.0

    def fibres(p, n):
        a, phi = eye.from_look(shape.last)
        if not PUPIL < a < IRIS:
            return -1.0
        wave = math.cos(FIBRES * phi + FIBRE_WOBBLE * math.sin(FIBRE_LOBES * phi) + 0.06 * (a - FLECKS))
        return wave - math.cos(math.pi * FIBRE_WIDTH)

    def flecks(p, n):
        a, phi = eye.from_look(shape.last)
        return a - FLECK_WAVE * math.cos(FLECK_LOBES * phi + 1.1 * math.sin(2 * phi + 0.5))

    def glint(p, n):
        return math.degrees(math.acos(max(-1.0, min(1.0, shape.last.dot(GLINT[0])))))

    def displace(d, p, n):
        a, _ = eye.from_look(d)
        bulge = CORNEA_BULGE * (1 - smoothstep(IRIS - 9.0, IRIS, a))
        sink = PUPIL_SINK * (1 - smoothstep(PUPIL - 2.0, PUPIL + 1.0, a))
        mid, half = sum(GROOVE) / 2, (GROOVE[1] - GROOVE[0]) / 2
        return mean * (bulge - sink - GROOVE_DEPTH * max(0.0, 1 - ((a - mid) / half) ** 2))

    paint = [
        (lit, SHADES, ("sclera0", "sclera1", "sclera2", "sclera3", "sclera4", "glare")),
        (rim, (OUTLINE_Z,), ("outline", None)),
        (round_look, (IRIS, GROOVE[1]), ("iris", "rim_dark", None)),
        (groove_side, (0.0,), (None, "rim_light")),
        (fibres, (0.0,), (None, "fibre")),
        (flecks, (FLECKS,), ("flecks", None)),
        (round_look, (PUPIL,), ("pupil", None)),
        (glint, (GLINT[1],), ("glint", None)),
    ]
    eye.painted_eye(name, shape, paint, materials(), displace, lambda d: PUPIL - 1.0 < eye.from_look(d)[0] < IRIS + 0.5)


def bounds():
    vs = [obj.matrix_world @ v.co for obj in bpy.context.scene.objects if obj.type == "MESH" for v in obj.data.vertices]
    return [(min(v[i] for v in vs), max(v[i] for v in vs)) for i in range(3)]


def build():
    options = k.args()
    outdir = options.get("outdir", os.path.join(HERE, "..", "..", "..", "..", "assets", "models", "enemies"))
    for name, sprite, radii in FRAMES:
        k.reset()
        eyeball(name, radii)
        used = {m.name for obj in bpy.context.scene.objects if obj.type == "MESH" for m in obj.data.materials}
        (x0, x1), (y0, y1), (z0, z1) = bounds()
        print("== %s (5 %d): %d triangles, %d materials, x %.2f to %.2f, y %.2f to %.2f, z %.2f to %.2f" % (
            name, sprite, triangles(), len(used), x0, x1, y0, y1, z0, z1))
        bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
        path = os.path.join(outdir, name + ".glb")
        k.export(path)
        print("%s: %d bytes" % (path, os.path.getsize(path)))
        if "check" in options:  # the sheet, or the directory of the exported sheets
            sheet = options["check"]
            k.check_silhouette(os.path.join(sheet, "enemy_5.png") if os.path.isdir(sheet) else sheet, sprite)
        if "preview" in options:
            k.preview(options["preview"] + name)


if __name__ == "__main__":
    build()
