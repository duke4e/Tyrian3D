"""CORAL's rock crumb (sheet T sprite 171, 1x1: a 7 x 8 lump in the 12 x 14 cell; enemies 1220 and 1222 of episode 5,
the ground layer; one frame, not animated), modelled (2026-10-29; until now it had no model and was drawn flat from its
sprite). models.cfg: model coral_crumb enemies/coral_crumb.glb, sprite t 171 coral_crumb yaw=0 spin=3 (it turns slowly
as it flies, as the flying stones do).

What it is: what CORAL's seahorses spit at the player (polish_coral_seahorse.py): enemy 1205 (T 241, swimming in from
the left facing right) and 1221 (T 203, from the right facing left) launch one every 80 game frames once the level's
event 58 (Set enemy launch) gives them their launch type, 1220 (flying right, (4, 0)) and 1222 (flying left,
(-4, 0)), from just in front of the snout, across the sea floor on the seahorses' ground layer; armour 5, worth 10.
Launched enemies are made by their launchers (catalog.json lists none of them; TYR3D_LOG_SPAWNS prints them as
"appear: ... enemy 1220 sprite 171"), from the clock 1016 on. No other enemy shows the sprite; it is no other sprite's
pixels mirrored, turned or in other ramps.

As the sprite draws it (columns 3-9, rows 3-10): a lump of salmon-red stone (ramp 4, 0x43-0x4b), lit at its upper
left (0x4b at column 5 of row 4), lighter facets right of its middle and at its lower left (0x4a at columns 5 and 8 of
row 6, column 4 and 7 of row 9), darker in a crease from its lower left in towards its middle (0x45 and 0x43 in rows
7-9) and a nick at its top right (0x43 at column 7 of row 4); three stray dark pixels at its rim (0x10, 0xa4, 0xf4)
are left out.

2026-12-22 (the model critic's finding: the facets and the black slits "read as a cracked stone", the sprite is a lumpy
coral): a cluster of round knobs grown together (flesh_sculpt.Flesh, KNOBS), a knob where the sprite lights one (columns
5 of rows 4 and 6, 7-8 of row 6, 4 and 7 of row 9) and smaller ones round them, dark in the folds between them, with
small pores (PORES) in their crowns; round underneath too, for it turns as it flies. What follows is how the stone was
built until then.

Built as the flying stones were (polish_flying_stone.py: polish_pebbles' machinery, polish_asteroids.py): one convex
block of stone, its footprint's walls rising steeply from the ground, its top's broad facets leaning towards the light
where the sprite is lit (roof planes), a rounded cap of large facets and a few chips off it; the crease cut in as a
narrow V-shaped groove of darker stone, the nick a finer one, and two small pits (a coral rock's pores, bowls cut
into it); the faces the game's camera sees retriangulated evenly and moved a little by smooth noise (weathered stone,
its facets' edges kept sharp). Flat underneath, about 4 pixels high (the game centres ground enemies' models in height
on their layer, as it does the seahorses that spit them). Colours are the sprite's own palette indices: the stone
0x48, the crease 0x43, the nick and the pits 0x44; a little sheen, as the pebbles. Stone gives no light, but every
material glows faintly in its own colour (GLOW, 0.07): CORAL's water is dark, and the side the slanted camera sees away
from the light would read near black. About 1 500 triangles.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; origin at the
sprite's centre (pixel 6, 7): column c's left edge is x = c - 6, row r's top edge y = 7 - r. The spec gives pixel
corners (column, row) of the 12 x 14 sprite (polish_pebbles.P() moves them into polish_asteroids' picture).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouette against
enemy_T.png), --preview <prefix> (top and 3/4 views).
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import flesh_sculpt as fs  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402

NAME = "coral_crumb"
SPRITE = 171
GLOW = 0.07  # the faint glow of every material, in its own palette colour
SHADES = [0x43, 0x46, 0x48, 0x4a]
FINISH = (0.0, 0.55)              # metallic, roughness: wet coral, no mirror
TRIANGLES = 680                   # before its shades' borders are cut into it (about 1 500 with them)

# The knobs: middle (pixel column and row of the sprite, edges at whole numbers), height, radius.
KNOBS = [(6.5, 7.1, 2.7, 2.5), (5.6, 4.9, 3.7, 1.75), (5.0, 6.9, 4.3, 1.55), (8.1, 6.3, 4.1, 1.85), (4.5, 9.4, 2.9, 1.5),
         (7.3, 9.1, 3.5, 1.65), (7.3, 4.0, 2.7, 1.15), (9.1, 7.9, 2.3, 1.1), (3.7, 8.0, 2.1, 0.95), (6.5, 7.4, 5.0, 1.2),
         (5.9, 9.9, 2.0, 1.15), (8.9, 4.9, 2.1, 0.95)]
# The pores in their crowns: column, row, height, radius.
PORES = [(8.5, 5.7, 5.85, 0.42), (5.2, 4.6, 5.35, 0.36), (4.6, 7.2, 5.75, 0.34), (7.7, 9.0, 5.05, 0.38), (4.2, 9.6, 4.3, 0.3),
         (7.6, 7.1, 5.6, 0.3)]


def crumb():
    f = fs.Flesh()
    for c, r, z, w in KNOBS:
        f.ball((c - 6.0, 7.0 - r, z), (w, w, w), blend=0.45)
    for c, r, z, w in PORES:
        f.dent((c - 6.0, 7.0 - r, z), (w, w, 1.3 * w), blend=0.15)
    return f


def tone(ink, P, N, folds):
    return 7.6 + 6.5 * (folds - 0.62) + 2.0 * (N[:, 2].clip(0.0, 1.0) - 0.6)


def build():
    options = k.args()
    k.reset()
    flesh = crumb()
    surface = flesh.sculpt(TRIANGLES, tone, {"skin": SHADES}, h=0.28)
    pal = k.level_palette()
    mats = {("skin", s): k.material("%s_%x" % (NAME, s), palette=s, metallic=FINISH[0], roughness=FINISH[1],
                                    emission=pal[s], emission_strength=GLOW) for s in SHADES}
    parts = triangulate([flesh.finish(surface, NAME, mats)])
    bpy.context.view_layer.update()
    if "check" in options:
        sheet = os.path.join(options["check"], "enemy_T.png")
        mk.compare("%s (T %d)" % (NAME, SPRITE), mk.coverage(parts, 12, 14), k.sprite_mask(sheet, SPRITE, large=False))
    bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
    mk.report(NAME, parts, os.path.join(mk.outdir(options), NAME + ".glb"))
    if "preview" in options:
        mk.preview(options["preview"] + NAME, parts, size=(12, 14), scale=24, distance=0.45)


if __name__ == "__main__":
    build()
