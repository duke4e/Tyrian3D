#!/usr/bin/env python3
"""Vegetation for the 3D view's ground: where a ground map (exported with TYR3D_EXPORT_MAPS) has
palms, trees and grass, found by their colour, stored as an asset (assets/terrain/<map>.veg) that
the game draws as models on the terrain (palms and trees standing, grass as blades in the wind).

- Palms: small green patches on other ground (desert maps; "palms": true in levels.json).
- Trees: large green areas of strong texture (canopies): a tree on each bright top (palms with
  "forest": "palm" in levels.json, for palm jungles).
- Grass: large smooth green areas: clumps of blades every few pixels.
Plants grow on the clean ground (the map with its clean-up applied, assets/terrain/<map>.era from
make_cleanground.py: the objects' painted art erased), palms where the map paints them (they take the painted
palms' place). They are kept off the models' real footprints where ground enemies stand (export/terrain/ground.txt;
footprints.py: grass off the models' low parts, palms and trees off all of them) and where stand-ins stand
(assets/terrain/<map>.std); the game clears the plants under the ones that move as they pass. Nothing over holes.
"vegetation": false in a map's levels.json entry turns it off; "vegetation": true in a background 2 or 3 map's entry
gives that background plants instead, where it is the level's grass (HARVEST's background 3: meadows and woods over
the machinery of background 1), only where it has something (not over its clear pixels); the game draws them on its plane.
"woods" (make_terrain.py): trees on every bright top of its painted clumps, big enough that a clump is a wood from
STARFALL's low camera too, none elsewhere (2026-12-24: the clumps are smaller than the texture test's window, so they
had a few small trees and showed as painted bumps).

usage: <python with numpy, scipy and PIL> tools/terrain/make_vegetation.py <map hash>... | all

The asset: "TYVG", version, count, side columns; the kinds' colours (palm leaves and trunk, tree
leaves and highlights, grass base and tips: 6 x RGB); then, zlib-compressed and in order of y, a
record per plant: x, y (uint16, map pixels with the generated columns), kind (0 palm, 1 tree,
2 grass), size (eighths of a pixel), turn (1/256 of a full turn), shade (128 = as is).
"""
import json
import os
import struct
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_terrain as mt  # noqa: E402
import footprints as fpr  # noqa: E402

PALM, TREE, GRASS = 0, 1, 2
BIG_REGION = 1500      # pixels: a green area this large is a forest or a meadow
FOREST_TEXTURE = 0.09  # local brightness spread above which a green area is a forest


def peaks(field, mask, distance):
    """Local maxima of a field inside a mask, about `distance` apart (ties broken by a little
    noise, so flat areas don't give a peak per pixel)."""
    rng = np.random.default_rng(7)
    field = np.where(mask, field + rng.random(field.shape, np.float32) * 1e-4, -1)
    top = ndimage.maximum_filter(field, size=2 * distance + 1)
    ys, xs = np.nonzero((field == top) & mask)
    return list(zip(xs.tolist(), ys.tolist()))


def pond_mask(rgb):
    """The water of a map's few ponds (none on a map that is blue all over: TIME WAR's ground)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    water = (b > r * 1.15) & (b >= g) & (b > 0.12)
    return water if water.mean() < 0.05 else np.zeros_like(water)


def green_regions(rgb):
    """Green areas: (green, big ones (forests, meadows), small ones (palms))."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    green = (g > r * 1.12) & (g > b * 1.05) & (g > 0.12)
    green = ndimage.binary_closing(green, np.ones((3, 3), bool))
    labels, n = ndimage.label(green)
    sizes = ndimage.sum(green, labels, range(1, n + 1)) if n else np.zeros(0)
    big = np.isin(labels, 1 + np.nonzero(sizes >= BIG_REGION)[0])
    small = np.isin(labels, 1 + np.nonzero((sizes >= 12) & (sizes < BIG_REGION))[0])
    return green, big, small


def keep_off(name, shape):
    """Where no plants grow: the footprints of the models of what stands on the map (the ground log's
    standing enemies and the stand-ins), all of each (palms, trees) and its low part (grass), a pixel round;
    a sprite's size for what has no model."""
    full = np.zeros(shape, bool)
    low = np.zeros(shape, bool)
    places = []
    for t in mt.ground_tracks(name):
        if t.standing and t.look is not None:
            places.append((chr(t.look[0]).lower(), t.look[1], float(t.x.mean()), float(t.y.mean()), t.size))
    path = os.path.join(mt.OUT, f"{name}.std")
    if os.path.exists(path):
        for line in open(path):
            if line.startswith("#"):
                continue
            p = line.split()
            code, sprite = (int(v) for v in p[2].split(":"))
            places.append((chr(code).lower(), sprite, float(p[0]), float(p[1]), 24 if p[3] == "1" else 12))
    plain = []
    for letter, sprite, x, y, size in places:
        fp = fpr.footprint(letter, sprite)
        if fp is None:
            plain.append((x, y, size))
            continue
        fpr.stamp(full, fp, x, y, "full", 2)
        fpr.stamp(low, fp, x, y, "low", 1)
    full |= mt.footprint(shape, plain, 5)
    low |= mt.footprint(shape, plain, 2)
    return full, low


def detect(name, rgb, s, painted=None, clear=None):
    """The plants: palms on the map as painted (painted, if given: the map as exported), trees and grass on
    rgb (the clean ground); none where clear is (a background 2's or 3's clear pixels)."""
    green, big, small = green_regions(rgb)
    if painted is not None:
        small = green_regions(painted)[2]
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    mean = ndimage.uniform_filter(lum, 9)
    spread = np.sqrt(np.maximum(ndimage.uniform_filter(lum * lum, 9) - mean * mean, 0))
    texture = ndimage.uniform_filter(spread, 25)

    # Not on what stands on the map, nor over space. (Where enemies pass, the game clears the plants
    # under them as they go.)
    keep_clear, keep_low = keep_off(name, lum.shape)
    if clear is not None:
        clear = ndimage.binary_dilation(clear, np.ones((5, 5), bool))
        keep_clear |= clear
        keep_low |= clear
    if s.get("void") == "hole":
        keep_clear |= mt.void_mask(rgb)
        keep_low |= mt.void_mask(rgb)

    rng = np.random.default_rng(int(name[:8], 16))
    plants = []
    colours = np.zeros((6, 3), np.float32)

    if s.get("palms"):  # (the plants on a pond's rim are the pond's: DESERTRUN)
        labels, _ = ndimage.label(small)
        rim = np.unique(labels[ndimage.binary_dilation(pond_mask(rgb if painted is None else painted), iterations=2)])
        small = small & ~np.isin(labels, rim[rim > 0])
    if s.get("palms") and small.any():
        soft = ndimage.gaussian_filter(small.astype(np.float32), 3.0)
        for x, y in peaks(soft, small & ~keep_clear, 7):
            plants.append((x, y, PALM, 7.0 + rng.random() * 2.0, rng.random(), 0.85 + rng.random() * 0.3))
        colours[0] = (painted if painted is not None else rgb)[small].mean(0)
        colours[1] = np.array([0.42, 0.30, 0.18]) * (0.6 + 0.8 * lum[~green].mean())

    forest = big & (texture > FOREST_TEXTURE)
    clumps = np.zeros_like(forest)
    if "woods" in s:  # (clumps of trees on a meadow, too small for the texture over 25 pixels to tell)
        clumps = mt.woods(rgb, s)
        inside = clumps & ~keep_clear
        for x, y in peaks(ndimage.gaussian_filter(lum, 2.0), inside, 7):
            plants.append((x, y, TREE, 8.0 + rng.random() * 4.0, rng.random(), 0.8 + rng.random() * 0.4))
        if inside.any():
            colours[2] = np.percentile(rgb[clumps], 60, axis=0)  # (their dark gaps left out)
            colours[3] = np.percentile(rgb[clumps], 95, axis=0)
        # (no other trees among them, nor grass under their edge)
        clumps = ndimage.binary_dilation(clumps, np.ones((9, 9), bool))
        forest &= False
    meadow = big & ~forest & ~clumps
    if forest.any():
        tops = ndimage.gaussian_filter(lum, 2.0)
        inside = ndimage.binary_erosion(forest, np.ones((5, 5), bool)) & ~keep_clear
        if s.get("forest") == "palm":
            # A palm jungle (SAVARA's): palms on the canopy's bright tops.
            for x, y in peaks(tops, inside, 6):
                plants.append((x, y, PALM, 6.0 + rng.random() * 2.5, rng.random(), 0.8 + rng.random() * 0.4))
            if not colours[0].any():
                colours[0] = np.percentile(rgb[forest], 70, axis=0)
                colours[1] = np.array([0.42, 0.30, 0.18]) * (0.6 + 0.8 * lum[~green].mean())
        else:
            for x, y in peaks(tops, inside, 5):
                plants.append((x, y, TREE, 4.5 + rng.random() * 2.5, rng.random(), 0.8 + rng.random() * 0.4))
            colours[2] = rgb[forest].mean(0)
            colours[3] = np.percentile(rgb[forest], 90, axis=0)
    if meadow.any():
        inside = ndimage.binary_erosion(meadow, np.ones((3, 3), bool)) & ~keep_low
        step = s.get("grass_step", 5)
        ys, xs = np.mgrid[0:lum.shape[0]:step, 0:lum.shape[1]:step]
        jx = xs + rng.integers(0, step, xs.shape)
        jy = ys + rng.integers(0, step, ys.shape)
        jx, jy = np.clip(jx, 0, lum.shape[1] - 1), np.clip(jy, 0, lum.shape[0] - 1)
        chosen = inside[jy, jx]
        average = max(float(lum[meadow].mean()), 0.05)
        for x, y in zip(jx[chosen].tolist(), jy[chosen].tolist()):
            plants.append((x, y, GRASS, 4.5 + rng.random() * 2.5, rng.random(), 0.75 + 0.5 * lum[y, x] / average))
        colours[4] = rgb[meadow].mean(0) * 0.8
        colours[5] = np.minimum(rgb[meadow].mean(0) * 1.6 + 0.04, 1.0)
    return plants, colours, (forest, meadow, small)


def cmd_build(name):
    info, painted, opaque = mt.load_map(name)
    s = mt.settings(name)
    path = os.path.join(mt.OUT, f"{name}.veg")
    if s.get("vegetation") is False or (info["background"] != 1 and s.get("vegetation") is not True):
        if os.path.exists(path):
            os.remove(path)
        return
    rgb = mt.cleaned(name, painted)
    plants, colours, (forest, meadow, small) = detect(name, rgb, s, painted, None if info["background"] == 1 else ~opaque)
    if not plants:
        if os.path.exists(path):
            os.remove(path)
        print(f"{name} ({info.get('level', '?').strip()}): no vegetation")
        return
    plants.sort(key=lambda p: p[1])
    records = b"".join(struct.pack("<HHBBBB", int(x), int(y), kind, min(255, int(size * 8)), int(turn * 255) & 255,
                                   min(255, int(shade * 128))) for x, y, kind, size, turn, shade in plants)
    header = struct.pack("<4sIII", b"TYVG", 1, len(plants), info["side_columns"])
    header += bytes(int(min(max(c, 0), 1) * 255) for c in colours.reshape(-1))
    with open(path, "wb") as f:
        f.write(header + zlib.compress(records, 9))
    # A review picture: the level's start with the plants marked.
    top = max(rgb.shape[0] - 1400, 0)
    image = Image.fromarray((rgb[top:] * 255).astype(np.uint8))
    draw = ImageDraw.Draw(image)
    marks = {PALM: (255, 0, 255), TREE: (255, 255, 0), GRASS: (0, 255, 255)}
    for x, y, kind, size, _, _ in plants:
        if y >= top:
            r = size if kind != GRASS else 0.7
            draw.ellipse((x - r, y - top - r, x + r, y - top + r), outline=marks[kind])
    image.save(os.path.join(mt.REVIEW, f"{name}_vegetation.png"))
    counts = [sum(1 for p in plants if p[2] == k) for k in (PALM, TREE, GRASS)]
    print(f"{name} ({info.get('level', '?').strip()}): {counts[0]} palms, {counts[1]} trees, {counts[2]} grass clumps")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    names = sys.argv[1:]
    if names == ["all"]:
        names = sorted(json.load(open(mt.LEVELS)).keys())
    mt.read_ground_log(names)  # (the log in one pass for all of them)
    for name in names:
        cmd_build(name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
