# Tyrian3D

A 2.5D/3D port of [OpenTyrian2000](https://github.com/KScl/opentyrian2000). The original game
logic runs unchanged. Only the presentation changes: the playfield is drawn under a tilted
perspective camera, and selected sprites are replaced by 3D models.

Rendering uses the BTBH renderer (`external/btbh-renderer`, 0.27.0 with one later fix, branch `tyrian3d/0.27.0-water-glints`), which runs on
SDL3's SDL_GPU: Metal on macOS, Vulkan on Windows and Linux.

## Build (macOS)

```bash
brew install sdl3 assimp cmake
git submodule update --init external/btbh-renderer
```

Shaders are compiled with SDL_shadercross, which is built once from the renderer's submodule:

```bash
cmake -S external/btbh-renderer/external/SDL_shadercross -B build/shadercross -DCMAKE_BUILD_TYPE=Release -DSDLSHADERCROSS_DXC=ON -DSDLSHADERCROSS_VENDORED=ON -DSDLSHADERCROSS_SHARED=OFF -DSDLSHADERCROSS_STATIC=ON -DSDLSHADERCROSS_SPIRVCROSS_SHARED=OFF -DSDLSHADERCROSS_CLI=ON -DSDLSHADERCROSS_CLI_STATIC=OFF -DSDLSHADERCROSS_INSTALL=OFF -DSDLSHADERCROSS_TESTS=OFF -DSPIRV_SKIP_TESTS=ON
```

```bash
cmake --build build/shadercross --target shadercross -j 6
```

Then build the game:

```bash
cmake -S . -B build/game && cmake --build build/game -j 10
```

The game needs the freeware Tyrian 2000 data in `data/tyrian2000`: `tools/fetch_data.sh` downloads it
(and Camanis 2, and with `gbc` the GBC ROM) from the archive of the old Tyrian fan site's downloads page,
https://jkdf2.net/JKBot/JKArchive/JKDF2/JKDF2/Websites/Tyrian/downloads.html, and checks each file.
Everything else the game shows (the HD art, the voices, the remastered sound effects, the default
SoundFont, episode 7's levels) is in the repository.

On a fresh clone `tools/bootstrap.sh` does all of the above: the submodule, shadercross, the data and
the game. `tools/bootstrap.sh --devtools` also brings what the offline tools start from (the ESRGAN
models, the ground logs, the HD tiles' saved upscales, the voices' render cache: `tools/fetch_devtools.sh`,
from the repository's `devtools` release) and sets up their Python (`tools/setup_tools_venv.sh`).

```bash
build/game/tyrian3d
```

To make an app bundle (`build/package/Tyrian3D.app`, with its shaders, models, map sides and
libraries inside):

```bash
tools/package_macos.sh
```

The app looks for the game data in `~/Library/Application Support/Tyrian3D/data` or in a folder
named `data` beside the app (or `open Tyrian3D.app --args -t <folder>`). If it finds none, it asks
for the folder and remembers it (`~/Library/Application Support/Tyrian3D/data_dir.txt`).

## Controls

The original controls are unchanged. These are added:

| Key | Action |
| --- | --- |
| F3 | Switch between the 3D view and the original 2D view |
| F4 | Switch 3D appearances (models, volumetric sprites) on or off; off shows the flat sprites |
| F5 | Reload `assets/models/models.cfg` |
| Page Up / Page Down | Camera tilt |
| Home / End | Field of view |
| Insert / Delete | Height spread between layers |

The camera keys work only while the 3D view is on screen.

The setup menu has a **Quality** page (Be The Bullet Hell v2's graphics options; `[tyrian3d]` `render_scale`, `upscaler`,
`anti_aliasing`, `sharpen`, `glow`, `fog`): Render Resolution (Auto, the default: the window's pixels up to 1440 lines,
two thirds of them above that, half from 2880, and the window's points on a high-density display; or 100, 85, 75, 67, 58,
50 %), Upscaler (FSR 1, the default, edge-adaptive and sharpened; FSR 3, temporal, in the levels' 3D view (the
other 3D screens take FSR 1); or Lanczos), Anti-Aliasing (Off, FXAA, SMAA, SMAA High, the default; FSR 3: temporal, at any resolution and the upscaler where the
scene is scaled up, the level's own present only, the other scenes SMAA High; at 4K and full resolution it took twice
SMAA High's GPU time, 12.1 against 6.4 ms, and grains the pixel art a little), Sharpening (contrast-adaptive, where the upscaler
doesn't sharpen: on by default), Glow (the radiance cascades: Auto, the default, low up to 1440 lines and off above,
where it costs most; Off, Low, High) and Fog (the lit volumes: Off, Low, Medium, the default, High). At 4K on the
owner's PC a frame took 8-12 ms of GPU at full resolution, 4.6-6.2 ms at Auto with FSR 1, and 3.6-3.7 ms with Glow off
(2026-12-07); on 1:3 at Auto (2560x1440 for 3840x2160) FSR 1 took 3.5-3.8 ms, FSR 3 5.4-5.7 ms.

The level's frames follow the display, not the game's ticks (`video.c` `wait_tick_paced`, 2026-12-25). A frame is due every
refresh and shows the last tick moved on by the time since, so the maps, shots and enemies go on evenly; a tick runs between
two frames, and one whose work would hold a frame up waits for that frame. Until then each tick showed as it was made and
another frame followed only where a whole refresh still fitted before the next: at the fastest game speed (a tick of 20.6 ms)
none did, so the user's Steam Machine showed 48.6 frames a second on its 60 Hz TV with the GPU half idle ("zna biti ispod 60
fps"), and at the normal speed frames came 16.7 and 11.9 ms apart in turn. Where the GPU can't follow, a frame
between ticks shows only where it fits before the next, a tick half a tick late goes unseen, and the game keeps its speed
(tried again after 2 to 60 s). Dumps, videos, `TYR3D_TURBO` and debug flights still show each
tick once, as made. In the same work: the opaque surfaces' depth is drawn first (`flag_prepass`, the renderer's depth
prepass), so a pixel is shaded once (HARVEST 9.7 to 7.1 ms of the Steam Machine's GPU, the picture the same), and STARFALL's
trees are simpler far off and left out beside the view (fourteen million triangles a frame to 2.3). The models of a level's
enemies, of what they launch, leave and turn into, and of its shots are loaded before it starts (`tyrian2.c`
`preload_level_models`, some 0.2 s): each loaded in the frame that first showed it cost that frame, 25 ms.

STARFALL has a loop of its own (`rail.c`, 70 ticks a second) and drew each tick, so a 60 Hz TV skipped every seventh and all
that moved fluttered. Since 2026-12-30 it too makes a frame for each refresh (`video_wait_refresh`), part of the way from the
tick before the last to the last (`build_view`), a tick's time (14 ms) behind the flight. (A gamepad's bomb button is
read as held, not as pressed: the press was lost when the loop saw it between two ticks.)

FSR 3 accumulates the frames, so it must know where each surface was a frame ago: the camera stands still while each map
scrolls at its own speed, so every instance of the level's scene says how far it moved in the world since the last
present (`render_gpu_motion.c`). What lies on a map (the layers drawn from it, its tiles, terrain rows and plants, the
composed backgrounds, the clouds) moves as the map's corner did (`b3d_screen_point` and the scroll between ticks),
the explosions' layer with explodeMove, particles, debris and glows by their speed, under the last present's alignment;
objects (by their key, at their model's centre), the game's stars, the deep stars, nebulae, planet, meteors, weather and
birds by what they are, their place now less their place then (none for a key new to the present or one that jumped over
48 game pixels, as Be The Bullet Hell v2's `settle_motions`). The history starts again (`temporal_reset`) on a new map,
after another scene was presented, or after 6 ticks between presents. `TYR3D_MOTION=0` gives FSR 3 no motion (the
ground smears: what it is for); `TYR3D_MOTION_LOG=1` prints the motions' count and the upscaler that ran every 35
ticks.

The setup menu has a **Controller** page (`joystick.c`; `[tyrian3d]` `pad_*`): a controller SDL knows as a gamepad
(Xbox, PlayStation, Switch, Steam Input's pad on a Steam Machine or Deck) is read by its standard buttons, whatever its
driver numbers them. In the menus A confirms, B goes back, LB and RB turn the pages (Settings' tabs), Start confirms, X is
the store's `/` (the rear gun's mode) and Y its F1 (help); the d-pad and the left stick move, repeating while held, and
the key hints show A, B and LB/RB. In a level:
- the six actions are on the page's buttons (Fire A, Change Fire Y, the sidekicks LB and RB, Menu Back, Pause Start by
  default): A (or a click) on one, then the button, binds it (a button another action has swaps with it);
- the left stick sets the ship's speed directly (`mainint.c` `pad_move`; the original fed every input through its
  momentum, so the stick ramped up over a fifth of a second, slid on when let go and was all but on or off): past a
  round dead zone (Stick Dead Zone, 20 %), on a curve (Stick Response: Curve, fine control near the middle, or Linear),
  full at 90 % of its travel, at most the Stick Speed (Slow 4, Normal 5 as the keys, Fast 6 the default, Very Fast 8
  pixels a game tick), the same along diagonals, stopping where it is let go; the d-pad at full speed; Stick Movement:
  Digital moves as the keys do instead;
- Vibration (Off, Low, Medium, High) shakes the pad with the view's shake at big blasts near the ship, hits and the
  ship's end.
A controller plugged in or out while the game runs is taken or let go within a second; Reset to Defaults puts the page
back. Other joysticks keep the original's assignments (the store's Joystick screen).

The **Keyboard** page binds the eight keys (up, down, left, right, fire, change fire, the sidekicks: `[keyboard]`) the
same way: Enter (or a click) on one, then the key (a key another action has swaps with it; Esc cancels; F11 and P stay
the gamma's and pause's), and Reset to Defaults (the arrows, Space, Enter, Ctrl, Alt).

The Quality page's **FPS Counter** shows the frames per second and the slowest frame's time of the last half second at
the top left of the 3D view (`show_fps`; `TYR3D_SHOW_FPS=1` for a run).

The setup menu has a **3D** page: the view (3D or the original 2D screen), objects (3D or flat
sprites), shadows, ambient occlusion (soft shading where things meet and in the hollows), effects (explosion particles, glowing shots, the ship's engine flame, deep space, weather), screen shake (the view shaking at big blasts near the ship and at hits, also in Destruct; the whole picture moves as one: what is strewn about by where the view is, SAVARA's birds, the weather, the nebula, meteors and deep stars, goes by the steady view, or it jumped about), a camera preset (Standard,
Steep, Overhead), the mouse, Autofire (Off, the default; On: what fires with the held fire button, the guns, the
sidekicks and with Specials on Auto the special weapon, fires by itself; Smart: the same, but while the shield isn't full
the guns fire only with the energy its recharging leaves, `mainint.c` `autofire_shot`: with a weak generator held fire
keeps the shield from ever recharging, Smart fills it from half in about 4 s with nearly half the shots, and with a
strong one, in Arcade and with two players it holds nothing back; the fire button fires as ever, the ships' twiddle
codes work; `autofire` in `[tyrian3d]`; not in network games and demos), Sidekicks (how the sidekicks that charge up and never run out, the Zica
SuperCharger's kind, fire: Charged, the default, by themselves while the main fire is held, each time
they are fully charged; Rapid, as fast as they can, uncharged; Hold, only on their own key, as in the
original; `sidekick_fire` in `[tyrian3d]`; network games and demos play as the original; the trailing ones, the
companion ships, the Mint-O-Ship and the Tropical Cherry Companion, fly after the ship to their places behind it either
side rather than along its last positions, which zigzagged after the mouse: `mainint.c` `companion_chase`), Specials (Auto, the default: while
fire is held the special weapon, the Flare's kind, fires again whenever it is ready; Click: a press each, as the original;
`special_auto`), and the HUD: Modern (the playfield fills the window; in a 16:9 area
round it, so on ultrawide it stays near the action: shield, armor and power at the bottom right, the
guns' power and the sidekicks' ammunition at the top right, the score with the lives, super bombs
and special weapon (lit while it is ready) at the bottom left, the boss bar and the level timer at the top, all from the
game's state (the game's own drawing of them is left out), each fading to a third while the ship or
dense enemy fire is under it; the level's name as it starts, the game's messages in a pill at the
bottom, "game over" on a plate; under a menu the game shows over the level; two players have a
panel each at the bottom corners: the score, shield and armor, the gun each fires and its power,
player 2's sidekick level and charge (its pips over the ship too), lives and super bombs) or Classic
(the original panel beside the playfield). The **Graphics** page adds the menus:
Modern (the new UI over the 3D view, below) or Classic (the original screens), Screens: Fill (the
game's other 320x200 screens fill the window, cut at its top and bottom in a window wider than 8:5 or at its
sides in a narrower one; on ultrawide its 16:9 middle, a blurred, dimmed copy beyond) or Integer (as Scaling
Mode says, black bars), and the UI Scale (75-150 %). With the modern menus the settings' pages are tabs
across the top of one panel (Graphics, 3D, Sound, Extras: the jukebox and the debug flight; Tab, Shift+Tab,
Page Up/Down or a click switch them, Esc and Done leave the settings). They are kept in the `[tyrian3d]` section of `opentyrian.cfg`; F3 and F4
change the first two as well. In a level, Escape's options are Return to Game, **Graphics**, the two
volumes, the music (SoundFont or AdLib) and its SoundFont, the game speed, the mouse and Quit Level; Graphics is a page
of the 3D page's settings with the menus, screens, UI scale and the original's detail level, each
changed with Left/Right, Enter or a click and taking effect at once, with the modern menus at the
playfield's left and the 3D view bright beside them, so what each change does shows behind it
(`ingame_options_3d` in `mainint.c`; turning the view to 2D and back there shows the 3D view again).

**The modern UI** (Menus: Modern, the 3D view): the title screen, setup and its pages and pickers,
the new game's choices (players, episode, difficulty, timed battle), the store between levels and the
screens over a level, in dark glass panels with brass rims, in Oxanium, at any window size, in a 16:9
area (`src/ui.c`). The store: the ship as a large 3D model on a lit pad at the left (the weapon
simulator in its place for the weapons, the generator and the sidekicks, with the weapon's power,
its costs and the generator's output under it), the page at the right: the parts to upgrade as tabs,
their choices as cards with an icon (the item's own 3D model where it has one, rendered in a three-quarter view
and lit as the pad's ship: the ships, the guns and generators as the pad's mounts, the sidekicks, the specials' power-ups, the
data cube; the shields keep their pictures), short stats against the best on offer (a long list keeps them: its cards
scroll rather than shrink past them, `ui.c` `shop_cards`), the cost or that the
ship has it, the credits and what is left after the change chosen, a note when a purchase is made;
ship specs round the ship; options, load and save, the keyboard, joystick and mouse, the next
level's map, the data cubes and their texts, and the store's questions (quit, save) as dialogs.
Lists scroll. Two players: both ships side by side, what each has under them (the ship, the score,
the gun and its power, lives, the input device). The Super Arcade and Super Tyrian: the mode, the
ship's name, its main and special weapons (the original's help boxes there). Over a level (the scene
blurred under the glass): the options, the help (F1), the level's results, game over. (One menu in a level, however it is
opened: Escape, P, the pad's Start or Back, or the game's own Options all show the main menu's settings with their tabs,
`opentyr.c` `settings_menu`, with Resume and Quit Level at the top, while the level stands still; the same key or button
closes it. The original's in-game options page and the Paused plate are gone; the user, 2026-12-23: "da nemamo duple
option, a ovi in games su polovicni".) And the other screens: the high scores
(the boards as tabs, medals, the difficulty played; the name of a new high score typed in a
question with its score), the story texts between levels (reflowed in Oxanium in a glass panel over
their picture, revealed as the original writes them; a warning's panel and the window's edges pulse
red; an episode's end shows its score and the hint), title cards (the next episode, the Super
Arcade's ship and the code to type), load game (the players' pages as tabs), the instructions (the
topics, the pages of help with their titles), the jukebox (the songs as a list, the one playing
large with its controls, the sound effects, over visuals that play with the music: V or the Look
button switches between the Orrery and the Warp, Space hides the panel), the credits rolling in a column, and the rogue run's
screens (its menu with the profile, the unlocks, the act's map with its nodes named and the next
ringed, the cards and the merchants as large cards with their tiers, the messages as cards). The
mouse works on the panels (hover, click, the wheel moves through the items, the pages and the cards
and scrolls a data cube's text), the keys and the joystick as ever; when the joystick was used
last, the key hints show its pad and buttons. The store's next-level map is the UI's own (`ui.c` `shop_map`, from what `game_menu.c` publishes of
`JE_updateNavScreen`'s planets, routes and grid): deep space, a faint brass grid scrolling at half the planets' pace,
the routes' dots (the selected route lit as far as it has come), the planets as 3D spheres turning (below), a pulsing brass ring round the
selected destination and a faint one where the ship is. In the store one click chooses (the original's first
click only selects; `shop_one_click`), but a part's choices, where the first click tries one on the
ship ("BUY" over its cost) and the next buys it, the volumes, the map's planets and the saved games.
Upgrade Ship lists the ship's parts as rows, as the original does (Up and Down go through them; each shows
what the ship has there and its icon, the part's name above it); a part's page is its choices alone, its
name the title. The pointer is a smooth one sized in window points, as Graphics → **Pointer Size** says
(Small 24, Medium 30, Large 36, the default, Huge 44, times the UI Scale; `pointer_size` in `[tyrian3d]`); a level's
crosshair keeps the small size.
The original screens stay for Menus: Classic and the 2D view.

**Playfield** (3D page and the in-game 3D options, from the next level): **Wide** (the default in
3D) plays in all the 3D view shows: the whole width the game draws (game x 0-319 instead of
24-287, the maps held still instead of the horizontal parallax, so the maps' edge columns and
what stands on them can be played) and 64 pixels above the screen, where enemies are made ahead of
their time (as far up as they fly down meanwhile, so from where the original makes them on they
fly as there; those that don't come down start at the playfield's top). The 2D view then shows
the 264 pixels round the ship. **Original** is the game 1:1 (`l3d_field_wide`, `TYR3D_PLAYFIELD`).

On the wide playfield what shows can be hit and what is fired reaches the window's end, whatever the camera (2026-12-23, the
user: "oruzja ne idu do kraja ekrana", "neki protivnici to ne primaju"). The shots fly, and hit, as far up as the window
shows the playfield (`l3d_shot_ahead`, from `rgpu_rows_ahead` each tick: 28 rows above the screen with the Standard camera,
some 90 with Steep, half a window ahead from the side; kept in a debug flight's recording); one that slows down on its way
up (the Vulcan Cannon's) keeps its last pace past the original's top instead of falling back, and one whose time is up just
there (the Ice Beam) flies on. An enemy the 3D view shows coming before the game makes it (`draw_coming_enemies`) is made by
the first shot that meets it, where it shows, with all that is right for its clock (`make_coming`); it doesn't act until its
time. Enemies made early take spare slots only (`enemy_spares`, 100 more), so none finds its layer full for that. One made that far
up is let be above the game's own limit (`in_enemy_limits`) until it has come down past it (`made_early`): for a day the upper
pieces of every tall boss and building were taken off as soon as they were made (the user, 2026-12-24: "dosta bosseva na hoard
levelima nemaju cijeli model"), and with them the one part of IXMUCANE that can be hurt; and event 41, which clears the
screen, leaves the ones a shot has met on their way (TORM's boss was gone before its fight). The ground's
shadows are made up to what Steep shows (`SHADOW_REACH_UP`): they popped in along a line. `tools/reach.py` tests both: every
enemy of every level, from the tick its middle shows, and every weapon there is.
Items drift in to where the ship picks them up (within 8 pixels of where it goes, rather than the edges of what
shows, x 1-307, out of its reach), and down into reach from above it; and once a level only waits for the screen to
clear (event 36), an item standing still drifts down past the ship and away (REEF's cube from a courier held its end
for 40 seconds), whatever the playfield (not in network games or demos). A boss gone to wrecks takes its bar down
(they kept it up at their last hit's armour), and a mouse or pad button already held as a story text comes counts
only once let go (firing as the warp orb was picked up skipped VAULT's text at once).
On upside-down levels (LAVA RUN, EYESPY, episode 6's flips) the 3D view is rolled half round, the usual picture
upside down (the ship near at the top), and turns the controls' left and right with it (`render_gpu.c`
`fit_camera`, `mainint.c` `view_turned`); mirrored top for bottom as the game draws it, the view looked up through
the ground and everything but the models was lit from behind, and seen from beyond the playfield's top looking down
it the other way, what came was near and big, the ship far and small, and a planet showed its pole.
What lies outside the playfield shows darkened, dimmed enemies coming or leaving included. The enemies still to come
are shown coming before the game makes them (`tyrian2.c` `draw_coming_enemies`), not those an event 66 skips on the
difficulty played (2026-10-29: shown, episode 7's Normal and Hard enemies came down on Easy and vanished where they'd
have been made, ASTEROID's asteroids and SAVARA's planes; `TYR3D_LOG_SPAWNS` prints where each is first shown), nor those
made in sight (2026-12-23: FLEET's and SPACE ATK's stood on the screen as ghosts before they were there).

## Debug flight

Setup → **Debug Flight...** lists every level of the episodes; Enter flies it from its start (the
following levels follow, shops skipped) without losing lives. A line at the top shows the level,
its time and tick, and the speed. While flying:

| Key | Action |
|---|---|
| `-` / `=` | Slower / faster (1/4×, 1/2×, 1×, 2×, 4×, 8×) |
| Backspace | Back 5 seconds (the level restarts and the input so far is played back, quickly and unseen) |
| `` ` `` | Pause / resume (the camera keys work while paused) |
| `.` | One tick on, while paused |
| F12 | Snapshot to `export/feedback/<LEVEL>_e<episode>s<section>_t<tick>_<time>.png` |
| `[` / `]` | Front weapon: the previous / next weapon port (the new ones too) |
| `9` / `0` | Rear weapon: the previous / next weapon port |
| `;` / `'` | Both weapons' power down / up (1-11) |
| `7` / `8` | The next left / right sidekick |

A loadout change also changes the level's start, so a rewind keeps it.

The tick in a snapshot's name finds the moment again: `TYR3D_START=<episode>:<section> TYR3D_DEBUG=1
TYR3D_DEBUG_SEEK=<tick>` starts a debug flight there.

**Debug keys.** Off unless Setup → **Debug Keys: On** turns them on (since 2026-12-03, the project review; on by
default from 2026-11-05, the user looking for them in a loaded game). Setup shows Debug Flight and Debug Keys only behind
the developer's switch: `TYR3D_DEV=1`, or while the keys are on (so they can be turned off). `[tyrian3d] debug_keys`;
`TYR3D_DEBUG_KEYS=1` for a run either way. A game they helped (F9 turned invincibility on, or the speed changed), and a
debug flight, gets no high score and finds no secrets (`debugmode.c` `debug_assisted`). They give any game but network games and demos two of the debug flight's tools: F9 makes
the ship invincible or not, `-` / `=` slow the game down and speed it up (the same six speeds). Each change shows
as a message ("Invincible", "Speed 2x"), and in the 3D view a line at the top says what is on ("INVINCIBLE 2x")
until it is all off again. They work in the rail levels too. The invincibility is recorded with the input, so a
checkpoint's replay has it where it was; after the replay it is as F9 last left it (`debugmode.c` `debug_keys_tick`).

## New content

**Checkpoints.** In a one-player full game every level with a boss, and the long levels (their events going on past clock 4500: the middle; past
9000: the thirds; or where the level's events 208 put them: episode 6's HOARD levels, one at every fight but the
first), and just before every boss (`tyrian2.c` `level_boss_clocks`: 60 clock before the first of its
pieces is made, not within ten seconds of another checkpoint, nor in the middle of another boss's fight: a bar up less
than `BOSS_ARRIVES` ticks is a boss made ahead of its time, still on its way down; those in the middle of a level not
while a boss is fought either; the user, 2026-12-23), have checkpoints: "Checkpoint" shows as one is passed, and the ship lost after it plays the level
again from its start unseen and unwaited, its recorded input played back (the debug flight's recording: the level
launched as its script launched it, without the shop and texts, `tyrian2.c` `launch_again`), to there, so the ship
is where it was with what it had, a moment unhurt, and plays on (`debugmode.c` `checkpoint_restart`). Not in network
games, demos, timed battles, rogue runs, arcade or two-player play. The replay is silent: its samples are dropped and a
song it asks for starts once it is over (`loudness.c` `audio_hold`; until 2026-11-05 the level's start turned the
samples back up, and all the replay's sounds came at once as a loud burst, a debug flight's rewind too). Its armor and
shield, the settings the guns fire by (Autofire, Sidekick Fire, Specials) and the moment unhurt after a checkpoint are
recorded with the input, the ship can't die in the replay and is after it as it was at the checkpoint; a level that is
over before the replay is there starts anew. (Until 2026-12-24 that moment wasn't recorded: a hit it had kept off was
taken in the replay after the next death, the ship died in it, and the level played back again without end, "0 hp".)
A replay longer than a third of a second shows "Back to the checkpoint" and how far it is; it can't be paused.

New items live in the item data's free slots, so the original ones stay as they are: weapons
819-999, weapon ports 48-60, sidekicks 33-37, specials 49-54, and a generator after its six, 7. `assets/content/items.cfg` lists them
(the format is in `src/content.h`); the game reads it each time it loads the item data
(`content_apply` at the end of `JE_loadItemDat`). `tools/content/make_items.py` writes the file by
rules from the original data (`tools/content/tyrdata.py` reads it), so the rules change, not the file.

| Port / sidekick | Made from | Its 11 levels |
|---|---|---|
| 48 Phoenix Cannon | the Phoenix Device's fireballs | 1-3 fireballs in a fan; a hit bursts into a small blast, then an eight-way burst, at 10-11 the Phoenix's own fireworks |
| 49 Wobble Cannon | the Wobbley's blobs | pairs weaving side to side, 1-3 pairs, damage 1-4 |
| 50 Micro-Missile Swarm | the Mini-Missile | 1-5 tubes, 1-5 missiles a trigger, faster |
| 51 Zica Flamer | the Zica Flamethrower | flames passing through enemies, reaching further, burning harder |
| 52 8-Way Burst (rear) | the 8-Way MicroBomb | bombs in 2-8 directions |
| 53 Mine Layer (rear) | the Post-It Mine | sticky mines drifting slowly ahead, more often, in pairs from 3, threes from 7 |
| 33 Laser Option | Laser power 6 | gun pod |
| 34 Sonic Option | Sonic Wave power 5 | twin pods |
| 35 Lightning Option | Lightning Cannon power 5 | rotary pod |
| 36 Banana Option | Banana Blast power 5 | gun pod |
| 37 Guided Option | Guided Bombs power 4 | orbiting satellite |
| generator 7 Keeper Core | (new) | 100 a tick, twice the Gravitron Pulse-Wave, for 65000: the strongest guns draw up to 70 (the Lightning Cannon) and a rear gun more. Episode 6 sells it from DEEP ICE on, episode 7 from its ninth level on; its model `store_generator_new_1` (`au_generators.py`) |
| special 49 Nova | (new: stype 19, `varz.c` `nova`) | a shock racing out from the ship (8 pixels a frame for 22 frames) that wipes out the enemy shots it reaches and hits every enemy it reaches once with weapon 885 (a still blast of 40) made on it; ready again 140 frames on; the 3D view draws it as white-violet rings, a flash and sparks (`particles3d.c` `p3d_nova`) |

Every power of a new gun is stronger than the one before it, and each deals about what the originals' guns do at that
power (`tools/critic_code.py bench`: some 10 a second at 1, 23 at 6, 28-95 at 11); the sidekicks cost the originals'
430-600 credits for each point of damage a second. Until 2026-12-21 several powers were the one before again, the
Phoenix Cannon's 7th was weaker than its 6th, the Zica Flamer's first three did no damage, and the Laser Option, one of the
strongest sidekicks, cost 9000 (now 30000).

The blast of weapon 87 (option shape 33: the Banana Blast Rear's and the Banana Bomb's bombs, the Miscellaneous Option
Weapons' third) is an effect in 3D, a cold cloud and splinters (`particles3d.c` `p3d_frost_blast`); it was the
sprite, a flat pixelled teal disc.

**Overclock** (`player.h` `weapon_power_max`): in episode 6 and the rogue run, for one player, the guns' power goes on
past 11 to 15 (the store's upgrade arrows, power-ups, the rogue run's upgrades; the costs go on as before: to 12-15, 78, 91, 105 and 120
times the gun's price). Powers 12-15 shoot as 11 does, each step 25 % harder (so through more: a
shot goes on with what an enemy's armour leaves of it) and 10 % quicker to fire again (`shots.c`
`player_shot_overclock`); the HUD and the store show 15 pips there. The original game stays at 11. A game that goes
on from episode 6 (Camanis 2, then episode 7) keeps it (`mainint.c` `overclock_kept`, in its saves the slot's second
high score `OVERCLOCK_SAVE`, as `CAMANIS_SAVE`; an episode 7 save from before, its guns past 11, loads with it too;
until 2026-11-05 episode 7 held them at 11 again, the user: "ne bi smjeli više to igraču zabraniti, jer smo to unlockali").

No shop sells them yet (that comes with the new episode and the rogue mode); the debug flight's
loadout keys and `TYR3D_WEAPONS` / `TYR3D_SIDEKICKS` fly them. The new sidekicks look as the ones they copy, in 3D too
(`models.cfg` `sidekick 33`-`37`: the Single Shot's, Dual Shot's, Vulcan Shot's, Single Shot's and Satellite Marlo's
models; until 2026-10-29 the Beno's disc of the original's empty slots).

## Rogue mode

Start New Game → **Rogue Run**. A run is three acts of the episodes' own levels (episodes 1, 2-3
and 4-5), each a map with branches: two or three nodes a row, three rows, then a boss. After every
level you take one of three cards: a weapon (front or rear, its power kept), a power level, a
sidekick, a shield or generator (better ones only), a ship, a special weapon, an extra life or
credits; cards are common, rare or epic, rarer later in the run and after harder levels. Elite
nodes fly a level one difficulty higher for a bounty and better cards; merchants sell cards for
credits; the acts are Normal, Hard and Impossible. Dying without an extra life ends the run (an
extra life flies the level again, as it began). Purple orbs are experience in a run (in the full game they slowly power the front gun up). They drop
as in arcade mode: the arcade's drops (event 45 marks enemy groups to leave one when they die) all
leave an orb in a run, its weapons and items being the cards. Every experience level (10, 15,
20... orbs) is an extra card after the level; the HUD shows it as XP. Orbs, the XP bar and the
sidekicks' ammunition are Tyrian purple (#66023c). Runs
earn cores (one a level, two more a boss,
three for winning), which buy unlocks between runs: the new weapons and sidekicks, special weapons,
ships no shop sells, more credits, an extra life or a warmer gun at the start, a fourth card.

The acts, their levels, the items and the unlocks are `assets/content/rogue.cfg` (written by
`tools/content/make_rogue.py` from the game's data; format in `src/rogue.h`). The profile (cores,
unlocks, runs) is `tyrian3d_rogue.cfg` beside `opentyrian.cfg`. A run skips the episode scripts'
shops, story texts and pictures, and never writes the player's save slots.

## Twin-stick

Start New Game → **1 Player Twin-Stick**: one player alone with the two players' linked ship (in a
two-player game the ships join into one when they meet: player 1 flies it, player 2 turns and fires
the Dragonwing's gun). It is a two-player arcade game (the Silver Ship with the Dragonwing behind it,
power-ups instead of the shop, the two-player Game Menu between levels) whose two players are one:

* **Keyboard and mouse**: the arrows (or WASD, unless the keys are bound to something else) fly the
  ship; the mouse aims the turret, which turns to the pointer (a brass crosshair, with a line across
  and one down the playfield through it, fading to its edges, to find it in a busy screen: drawn by
  the 3D view, `aim_line_quads` in `render_gpu.c`; the ship doesn't follow the mouse, whatever the
  mouse setting); the left button, or the fire key, fires the front
  gun and the turret together; the other buttons and keys do what the settings say (the sidekicks,
  super bombs, the rear gun's mode).
* **Controller**: the left stick (or the pad) flies, the right stick aims (let go, the turret keeps
  its way), the right trigger or the fire button fires both guns, the left trigger fires the
  sidekicks. The sticks are read through SDL's gamepad API, so any controller SDL knows as a gamepad
  has them; the buttons are the joystick settings' as ever.
* Whichever was moved last aims: the mouse or the right stick.
* The ship and the turret are always linked (the sidekick buttons don't part them); the turret is
  never hit on its own (only the ship's hits count), armor pick-ups go whole to the ship, and the
  turret goes and comes back with the ship: its lives are the ship's (the front gun's
  power, as in arcade play); the rear power-ups power the turret, the sidekicks are the turret's, as
  player 2's are. The difficulty is as chosen (two players' is a step harder).
* The modern HUD is one player's: the score (both guns' together), lives, super bombs and special
  weapon at the bottom left, shield and armor at the bottom right, the front gun, the turret, its
  charge (the two players' charge gun, which the turret fires) and the sidekicks' ammunition at the
  top right. The store's Game Menu shows the ship and the turret side by side with the score and
  each one's gun, and Fly and Aim in place of the two players' input devices. Pick-up messages are
  one player's. The classic HUD keeps the original's two-player panel.
* A twin-stick game is saved as a two-player game whose input devices are both "any" (0), which is
  how a save, and the arcade's continue after game over, know it again (`twinStickMode`,
  `twin_stick()` in `player.h`; `JE_playerMovement` in `mainint.c`).

## Episode 6

Episode 6, "The Grey Books" (plan: `docs/plans/2026-10-09-epizoda-6.md`), is written in the game's
own formats by `tools/content/episode6/build.py` into `assets/content/episode6` (`tyrian6.lvl`,
`levels6.dat`, `cubetxt6.dat`), at build time when the game's data is there: it is made from that
data, so it isn't in the repository. The game finds those files in the content directory
(`dir_fopen`), lists the episode in the episode menu and plays it like the others; a full game goes on to it after episode 5
(`last_episode()`). At its end the game asks where next (`menus.c` `episode6EndSelect`, one player, with the GBC levels
and Camanis 2 there): the bonus level Camanis 2 and then episode 7 (`custom_then_gbc`), or episode 1 again. Camanis 2
on its way to episode 7 can be saved in its shop, unlike other custom episodes: the save is marked in its slot's
unused second high score (`config.c` `CAMANIS_SAVE`), listed as episode 6's, and loads as Camanis 2 going on to
episode 7.

Its levels are generated anew, the original levels only their inspiration
(`tools/content/episode6/generate.py`, run with a Python that has numpy and PIL): the maps from
the tiles of originals of the same look, by a plan of the level's design (`mapsynth.py`: each
tile follows its neighbours as the originals have them, row by row, nothing copied). The looks are the originals'
least used ones (of their maps grouped by the tiles they show, SAVARA's sea has five levels, the asteroids' nine,
DELIANI's three): DIG SITE has SURFACE's desert, REEF CORAL's reef, GREY MOON ASSASSIN's grey rock and ice (without
the brown ground its level starts on, `map_rows`), VAULT BRAINIAC's halls, ROOST GYGES' hive (its walls on layer 3
along a winding channel, `channel`) and CRUSTGATE SIDE EXIT's glowing crust and crags; their ground enemies are those
of the same originals, and their weather, water and gulls go with the look (`assets/models/terrain.cfg`). The events
from the originals' waves placed anew along a difficulty curve, stationary ground enemies on tiles
that suit them, a boss at the end (bosses fought in stages taken whole, their stages' links and jumps with them:
GRAVITRON's DREAD-NOT, DEEP ICE's ASSASSIN; once it is dead, its wrecks are sent down off the screen and its bar
taken down, so the level ends as the screen clears; `compose.py`, `waves.py`; the event rules in
`tools/content/EVENTS.md`, `tools/content/tyrevents.py` prints any level's events). As many enemies as the
episodes before have by then (the originals' median, whole levels, is 28, 38, 41, 34 and 44 enemies per 1000 clock
for episodes 1-5; episode 6's waves are paced for 38 at its first level up to 52 at its last, by their enemies that
can be shot, generate.py `ORDER`, `waves_target`; 37-55 up to the boss after it, from 12-27), at most 9 kinds of
waves a level (they come round again: other episodes' enemies bring their weapons into the item data, whose slots
for them are few, `enemydata.py`) and 3 waves of scenery (SURFACE's rock arches, completed by `waves.arch_parts`).
A boss gets escorts (`compose.escorts`): waves of its own level from round its fight (else the level's own small
ones) every 420 clock while it is fought, six at most, each skipped once it is gone (its last links set flag 10 as
they die, 60; a 61 before each wave's spawns); and none of its parts stands unshootable longer than 350 clock unless
a stage of its pattern comes first (`shorter_invulnerable`: BRAINIAC's brain waited 1000). The originals' cubes made
as enemies (TYRIAN X's boss's) are coins: the episode's cubes are its own. The originals' gimmicks are mixed in per
level (`gimmicks` in the designs, `compose.py`): a boss of another level in the middle (the map
stops, its pattern loops until it is gone: events 2, 53, 54, 70; then its wrecks go down off the screen and its bar
goes), rushes (all layers faster) along the map's most open stretches (`map_gimmicks`: even rows, the fewest
ground enemies; the event clock follows layer 1, so the map's rows give their times),
ambushes from behind with their warning, dark stretches with the ship's spotlight (over the map's darkest stretch:
DEEP ICE's crevasse; or while something is fought: THE CORE's mid-level boss, DELI RUIN's siege, the power cut) and
the screen upside down (effects 6 and 9; turned by a boss, as EYESPY's, after a "Danger" message, and back when it
dies: ROOST's final boss, CRUSTGATE's MINERS), a siege (the map stops, waves come round until the level timer,
67, runs out). `generate.py --events <level>` makes a level's events again on its map, its ground enemies kept
(its terrain is levelled under them). Only three levels have a message before them (VAULT's arrival, MIGRATION, THE CORE), each over the
planet picture (`]P 005[`, as the originals' are). Secrets: in most levels a courier crosses the top of the screen
fast; shot down, it leaves a data cube (shown in the next shop after the stage's own, `]+` and
`]?`), and in GREY MOON a warp orb to the secret bonus level VAULT (`$$`: dying costs nothing).
After THE CORE comes INVADERS, a Space Invaders mini-game in rounds (`minigames.py`) as ALE is
at the end of episode 1, flown as the originals' mini-games are with the Atomic RailGun alone (script `]k[`: the
ship's own weapons, sidekicks and special back before the next shop or level, `tyrian2.c` `kit_restore`); then the last ones: STARFALL, the Collector's fleet chased low over Tyrian's farmland
(HARVEST's own maps, so its terrain and plants; `original_maps`), flown on the rail as Star Fox 64 flies (below; script
`]r[`, its 2D level's events unused); and THE HOARD, HOARD II and HOARD III (`make_hoard`), over open space, the
Collector's hoard: every boss of the game one after another (`HOARD_BOSSES`: the originals' levels with one, the same
boss once, 29 and BRAINIAC last), each with its whole encounter as its level has it (`compose.encounter`,
`fight_template`: from a little before its warning to its level's end, its stages, shields, escorts and scripted
enemies, its own map stops and jumps, and of the ground's layers what goes its own way, `waves.moves_itself`: BRAINIAC's
ring, GYGES' worms, GEM WAR's shields; what is a piece of something taken, the legs of SURFACE's rock gates; and the guns
beside the boss where the map stops for it, `guns_beside`: ASTEROID2's domes, AST ROCK's row; and how its layers of enemies
go together, `FIGHT_LAYERS`; not what the map only carries past, its other settings or end. GYGES' shoulders and tusks are
its level's map, so its head and neck come alone; `tools/bosses.py` flies each fight and sets it beside the boss's own level),
its boss five
times as tough (Tyrian3D event 206), each fight over once its boss is gone (where its level ended when the screen was
clear, event 207: a jump once it is clear), the next one's sheets loaded at once; a mechanic with every other one
(lights out, upside down, from behind the ship, from the side); episodes 1-2's bosses in THE HOARD, episode 3's and
4's first in HOARD II, the rest in HOARD III (three levels: an event's clock it jumps to is a signed 16-bit number,
so a level's events end by 32767, and the encounters take some 84000; the game's table holds 5000 events,
`EVENT_MAXIMUM`, the original's 2500); the sheets change for each
fight (event 5: `build.py` checks each enemy against the sheets loaded where it is made), and the weapons of the
bosses' enemies that find no slot in the item data are episode 5's most like them (`enemydata.nearest_weapon`). ROOST's first courier carries the Nova (special 49: the pickup
of episode 5's 1296 worth 32149, `courier_events` "special:49", slower than the cube couriers). Its shops sell specials too: a shop's 10th list (` Spec` in its `]I` block,
`story.SPECIALS`: the Repulsor and the Attractor first, the Flare, the fields and zones, the Nova and the Dragon
Lightning last) makes the special an 8th part of the ship in the store, "Done" after it (`game_menu.c`
`shop_has_specials`; the specials have no cost of their own: `mainint.c` `special_shop_cost`). MIGRATION and GRAVITRON are seen from the side (Tyrian3D event 200): the
game runs as ever, the 3D view is turned a quarter so the level scrolls from left to right (the
controls turned with it), seen from straight above so the level crosses the window evenly and its
craft show from above as in the other levels (the menus over the level keep it turned), over open
space with the stars in depth and rocks along the window's top and bottom edges, going by with the background, at 0.7 of
its pace (`layer3d.c` `DECOR_PACE`; until 2026-12-24 they went against it)
(`layer3d.c` `add_side_decor`); their playfield reaches 250 pixels further ahead (event 200's d3:
enemies are made there, shots and the ship go there), at least 340 (`tyrian2.c` `SIDE_AHEAD`) so
enemies are made past the window's right edge, not in the middle of it, and those shown coming are shown from there
(`COMING_FAR`: until 2026-12-24 they faded in at five sixths of its width); the sidekicks mounted in front follow the
ship there too (they stopped at the screen's top, a third of the way across), and the planet in the deep turns with
the view, its poles up the window as in the other levels. While a boss's bar shows, the view eases back as far as
puts the boss in the window's middle (at most 140 pixels; the game stops one near the screen's top, a quarter of
the way across), the ship kept in view and the playfield going on below the screen's bottom as far, so the ship
reaches the window's left edge and shots and enemies live there (`l3d_side_shift`, `l3d_ship_top`,
`l3d_field_behind`; the ship stopped a quarter of the way in). The
generated
levels (`levels/*.json`: our maps and events, and references to the original waves and bosses)
are in the repository; `build.py` expands them with the game's data at build time and brings the
enemies of episodes 1-3 they use into episode 6's item data (`enemydata.py`). Map pictures go to
`export/episode6`.

## Episode 7: Tyrian GBC

The levels of Tyrian 2000 for the Game Boy Color (World Tree Games, 2000; never sold, freeware since
2007) as an episode of the PC game, flown with its ships, weapons and enemies (plan:
`docs/plans/2026-10-25-gbc-epizoda.md`). It is made from the GBC ROM, which is not in the repository
(`tools/fetch_data.sh gbc` puts it in `data/gbc/Tyrian.gb`); the levels rebuilt from it are
(`data/gbc/episode7`, `data/gbc/shop.json`), the rest the tools take from it stays out. The tools in
`tools/gbc` (run with the tools' Python, which has numpy, scipy and PIL) read it:

* `extract.py` runs the ROM in the tools' own GBC emulator (`gbemu.c`, a shared library driven from
  Python by `gb.py`: CPU, MBC1, PPU, CGB banks and palettes, HDMA, logs of ROM reads, VRAM and sound
  register writes) through the menus into each of its 24 levels (the level dispatcher, bank 7
  `$4fea`, reads the level from `$d92f`), and writes each level's map (11 blocks of 16x16 a row,
  read upwards from the pointer the level's init routine sets at `$c449`), tiles, palettes, sprites
  and a gallery of what it shows to `data/gbc/levels`; `songs.py` and `apu.py` render its 25 songs
  (played by the ROM's own driver, ticked alone, `$1a5f`) to `data/gbc/music`, for `report.py`'s page only: episode 7
  plays the PC's music (the user, 2026-12-24; from 2026-10-29 it played the ROM's songs, their loops cut and as MIDI,
  the last commit with that player and its tools is `866e66e4`). A level has the song of the PC level of its name, or
  where the PC has none, of the one it is a version of (`episode.py` `song_level`: a spec's `song`, else its `pc`), and its
  boss the one that level changes to for its own fight (its last event 35), the level's faded out 100 clock before (event
  34); where the PC level plays on through its fight, so does ours (`boss_events`; event 204, which also marks where the
  boss comes, for its checkpoint, has the song in d2); `report.py` writes
  the overview the user chose this episode from (`data/gbc/report/index.html`).
* `episode.py` makes each GBC level a PC level of the original level it is a version of (TYRIAN,
  ASTEROID1, SAVARA IV, TORM, STARGATE, CAMANIS, FLEET, BRAINIAC, LAVA EXIT...: the GBC artists drew
  their own, smaller tiles of the same looks, so the tiles are matched by material, not by pixels;
  its enemies are the PC sprites made small). The GBC map is scaled 1.5x (its 176 pixels are the 264
  the PC playfield shows) and cut into the PC tiles' quarters; each quarter's material (the tile
  set's main colours, k-means of the used tiles weighted by how much of the originals they cover, so a
  rare tile can't make a material of its own: CAMANIS's dashed plate took its cobbled plateaus; the GBC
  lightness range moved to the tile set's, the GBC grain blurred) picks a
  tile with those quarters among the originals' ground tiles and their shores' corners and edges (used
  twice or more: they never stand beside themselves, and without them every island was cut off square;
  not the objects standing on the ground, nor
  the tiles `make_cleanground.py` learns as objects' tiles, `learn_object_tiles`: it erases every copy
  of those with a stand-in on it, and GBC DELIANI's pod tile as fill gave 2364; cached in
  `data/gbc/cache/object_tiles.json` while the ground log and `cleanground.json` stay as they were): the
  map is the choice that misses the plan least (a quarter off costs 1, the rarer tiles a little) and
  pairs its tiles as the originals pair them or as their edges join (a pair beside or above each other
  that no original has costs up to 4 by its edge's mismatch: the step in colour across it beyond the
  steps just inside the tiles, 20 Lab costing the most; two grasses join, grass beside the sea doesn't),
  found over the whole map (min-sum belief propagation, 60 rounds) and bettered row by row (Viterbi along
  a row, given the rows below and above it) over a few passes (row by row alone can't change two rows
  together, which a shore needs, and gave the plan up for strips); the log counts the pairs left that no
  original has and those of them badly joined (over 12; 2026-10-29: 175 in the GBC maps' rows, from 3078).
  Remade 2026-11-05 (the user: SAVARA II's stray tiles at the right, DESERT's cut island and stump, TORM's
  joins and dark tufts in the grass, ASTEROID2 too blocky, ICE EXIT's crystals cut): SAVARA II, DESERT, JUNGLE,
  JUNGLE II, ASTEROID2 and ICE EXIT take `edges` (the playfield's columns past the GBC map's sides planned as
  its nearest column inside, not its edge's pixels repeated: SAVARA II's frame grey gave a column of wall),
  `whole` (a pair no original has with a tile that never stands beside itself, a piece of something, costs
  3 pair costs: DESERT's stumps came out of the halves of two, the cliffs of pieces of others) and the rarer
  joins dear (`rare`: JUNGLE's, JUNGLE II's and DESERT's as SAVARA's, ASTEROID2's 12 at 1.0: its platforms
  now end in rocky rims, not cut off straight); pairs no original has in their maps' rows: SAVARA II 247 → 27,
  DESERT 31 → 8, JUNGLE 252 → 101, JUNGLE II 151 → 39, ASTEROID2 143 → 66, ICE EXIT 49 → 39. A spec's `exclude`
  leaves tiles out by number. Only layer 1 was spliced into the committed levels (`make_level` would remake their
  events too), then their terrain made again on the new maps (`tools/content/gbc/terrain.py`): DESERT's darker
  sand (`#715d47`) is ground (raised 4, it stood in square islands), ICE EXIT's light ice channel lies 12 below
  its cobbles (the original's ICE EXIT has no heights, rolling only: the GBC's canyon was flat). TUNNEL's red balls and its boss
  roll over its rocks (background 3) since 2026-12-22: they are sky enemies, the rocks drawn under them (event 42;
  `BOSS_FLY` in `tools/content/gbc/build.py`), as the GBC's sprites are always over its map. What such an enemy launches or
  leaves goes with the map as it does, if it has no movement of its own (`left_with_map` in `src/tyrian2.c`, episode 7 only:
  the balls' pieces stood still on the screen). The old maps'
  sides are still in `assets/sides` (small, unused) till `tools/precompute_sides.sh` is run again.
  Space levels are the original's
  blank tile with the stars. Backgrounds 2 and 3 (the GBC has one map) are made anew from the original's
  where it has more on them than one tile's filler or a sign at the start (`upper_layers`; SAVARA takes
  SAVARA V's clouds): TYRIAN's clouds and rock outcrops, SAVARA V's clouds, CAMANIS's and ICE EXIT's ice,
  FLEET's passing ships, BRAINIAC's, NOSE DRIP's and DELIANI's decks, LAVA's rock islands; episode 6's
  synthesiser learns the stretch each fills, as full as the original's (the empty tile weighed until it is
  within a sixth; one that runs into a dead end is made again from another seed, and what it can't continue,
  BRAINIAC's background 3, is the original's as it is, as are FLEET's ships of many tiles: `as_they_are`), its top 12 rows left
  empty (one that runs out repeats its top rows). They scroll at the pace each keeps longest against layer 1
  in its original (TYRIAN 2x and 3x, ICE EXIT 1x, FLEET's ships 5x),
  at most as fast as their 592 rows last until the boss (event 2's d2 and d3 from the GBC script's speed);
  episode 7's explosions drift with layer 1 as they did, not with background 2 as the PC's (`tyrian2.c`
  events 2 and 30). The levels, in the GBC game's Full Game order (found by flying it
  through in the emulator) with its five Arcade-only levels after one of their look, go to
  `data/gbc/episode7` as episode 6's level JSON, with `preview/` pictures (the GBC map beside the
  PC one).
* `enemies.py` flies each GBC level in the emulator on Hard (so every enemy type shows; the ship kept
  alive and never firing, so every enemy lives out its path) and logs its script as it runs; for every spawn it draws the new enemy's
  sprites and gives each GBC enemy type the PC enemy whose sprite looks most like it (silhouette and
  shading against the PC atlases in `upscale/in`, 4-part enemies as 48x56 blocks, at the 1.5x scale;
  the enemies of the original level first; of a type's frames only those of about its main one's
  size and shape, as the frames can catch a neighbour), into `data/gbc/enemies` (`Lnn.json`, and
  `Lnn_matches.png`: each type beside its candidates). The PC enemies made of several are candidates
  too (`composites()`): the original levels spawn their parts together, each at its offset (the long
  rockets, the face with arms, the robots of four, the green bombers, the desert bunkers); a group of
  one enemy (a row of fighters) is not one, and a chain with a run of the same part (a rocket's
  body) also comes with that run of one and of two, as the GBC versions are shorter.
  `enemy_overrides.json` holds the corrections by eye (`"L23:29": [episode, enemy]`,
  `[episode, enemy, 4]` for an event 12 block, `[episode, [[enemy, dx, dy], ...]]` for a composite,
  or `null` to leave the type out; checked over all 24 levels on 2026-10-25); their sprite sheets are
  loaded before the other types' (after the boss's). `review.py` draws the sheets for that check:
  `Lnn_review.png` (one row per look of the level's types, most spawned first: the GBC sprite, the
  PC enemy the level uses, the six best candidates with the sheets each needs, green if loaded;
  composites' parts in `Lnn_review.txt`) and `Lnn_pool.png` (every enemy of the originals the level
  condenses).
  A level loads up to 8 sprite sheets (`episode.py` `BANKS`; until 2026-11-06 the PC's 4, so a new pick could
  push a sheet out and change other types' enemies): event 5 the first four as the PC's, Tyrian3D's event 210 the
  other four (`tyrian2.c` `SHEETS_EVENT`, `enemySpriteSheets[8]`). `retype.py` carries a change to the overrides
  into the committed levels without making them again (`episode.py` no longer makes their events exactly: the
  matcher's candidates changed since, and boss.py and edits by hand worked them over): it translates the level's
  script again with the new PC enemies (`episode.enemies(banks_given=, types_given=)`), and puts each record of a
  changed type in place of the committed level's enemy for it (its fight 203, object 201, spawns and its link's
  speeds), found at the record's time on its link and paired by hit points (a record the committed level left out
  as a piece of another has none); in a GBC boss's stretch, numbered otherwise, on a link no record there has. A type
  now null loses its enemies; the difficulty skips count the new events; the level's sheets get those the new
  enemies need; it names what it can't place and spawns on sheets the level doesn't load. On 2026-11-06 the user's
  review of the mapping (an interactive page of every type, marked wrong or right, with proposals picked by eye)
  went in this way: 76 types over 19 levels (round 1's proposals judged right, the user's own picks, the GBC grass
  tiles of DESERT left out, TYRIAN's walker in two types: its top 1:6+7 and its lower half 1:8+9, DELICORE's
  white fighters the dart along its path 4:41), DELICORE's blue U fliers' sheet loaded at last (4:202 was on sheet
  31, not loaded: they were never drawn); three boss stretches' leftovers swapped by hand (FLEET 3:724 to 5:1071,
  DELI CORE 3:259 to 4:40, JUNGLE 2:760 to 2:814). Round 3 (2026-11-07: new emulator pictures of the open types and a
  picker over the PC sheets, as sprites or models) went in the same way: 13 levels; DELICORE's purple crystals the
  purple gem pickup 1:399; DESERT's tank its sledge 4:206+207 on the block type 09 and its turret 4:205 on 10;
  AST.BONUS's silo drawn by 04 only (05 left out); LAVA II's stone figure its top 4:251 on 24 and its foot 4:252 on 25
  (K289 whole on 1e, which comes alone); the sprites no PC enemy has as episode 7's own enemies of a PC sheet's look
  (below); TYRIAN's blue craft MARKERS' torpedo pair back to back on its middle piece 29 (its pods left out); the
  TYRIAN boss's claw pieces 21 and 23 the TYRIAN X boss's lower claws 1:56+57+61+62 and 1:59+60+64+65
  (`boss_looks.json`, and the committed level's LOOK events by hand). Picks for GBC boss pieces that the whole PC body
  already draws (DESERT 16, OASIS 2f, SAVARA II 1c and 21) were left as they are.
  On 2026-12-23 every type was judged once more, on its own frames in the emulator (the user: "za gbc bi dobro bilo još
  jednom prosuditi da li smo odabrali dobre protivnike"; `recheck.py`, its verdicts in `recheck_verdicts.jsonl`): 158 of
  them have a better PC enemy. The 81 the tools had picked are changed (four looks of GBC sheets new in `new_enemies.json`,
  SPACE ATK's grey ship halves), and so are the 71 the user had picked and the 6 tied to them, on the user's word of the
  same day: TYRIAN's purple ship whole with its opening arms (its three places by hand), JUNGLE's small green pod
  TORM's pod J 131 and TUNNEL's stalactite IXMUCANE's 3:106 over 3:107 as it hangs (`look_j131`, `look_8_85`, `look_8_123`).
  JUNGLE II's enemies keep off links 101 to 120, the boss's own: a building and four fliers on them put the boss's bar up
  from the level's start. The levels laid 1:1 on their maps have another clock than the script's (`dictionary.py` `stretch`: 7/6 as long up
  to where the map was stretched, later by a fixed step after it; ground spawns `SHIFT` earlier): `retype.py` `on_its_map`
  follows it, without which it found hardly any of their records.
  The user's hand check of round 3 (2026-11-07: a page of the GBC screens beside the game's for the open types, the
  departures from the picks, the own enemies and every level's boss) changed the bosses: seven GBC bosses drawn as
  their PC boss's parts looked wrong in pieces (SAVARA II, DESERT, JUNGLE, CAMANIS, FLEET, DELIANI, TUNNEL), so those
  levels get that PC boss whole, as its original has it (`episode.py` LEVELS `gbc_boss=False`: placed at the GBC
  boss's time, `build.py` `boss_fight` making the fight and the end); the levels whose GBC game has no boss
  (BUBBLES, AST.BONUS, DELICORE, FINALE) lose the original's boss they were given (`no_boss=True`: the level
  ends 600 ticks after its last enemy, FINALE's GBC script being 450 ticks long). `reboss.py` carries those flags into
  the committed levels without making them again (the GBC boss's stretch goes, from its start on; the boss song, the
  end and the sheets follow). LAVA I's 2f is the score's figures (left out); LAVA II's stone figure is 25's K289 whole
  again (24 left out). Round 4 (the same page, variants to pick): a placed boss is its original's whole body, also
  what the original makes with it at the same ticks on other links (`build.py` `boss_template`: SAVARA's sides,
  SURFACE's rock arches round its rock machine, IXMUCANE's rock cover, FLEET's and APPROACH's pieces) and its custom
  enemies (events 49-52 on its links: TORM's green shell round its four pieces), where its bar's links alone left them
  out; SPACE ATK gets APPROACH's boss whole too; JUNGLE II's GBC boss is TORM's beetle (its LOOK events by hand: the six
  head pieces its body's sprites, the two segments and the tail tip H 230/232, 192/194, 155); JUNGLE's big flier 1e is
  TORM's green tower whole (J 13, 15 over 51, 53) and JUNGLE II's 19 its top; the turret legs (JUNGLE 0e, JUNGLE II
  02) TORM's stone tripod J 1 over its legs J 39; LAVA II's rocks IXMUCANE's wall piece with lava between its ends
  (8: 169, 163, 161, each 2x2); SPACE ATK's crystals 2:794 in yellow, episode 7's own enemy on sheet W: its sprite the
  lilac one with its palette indices moved (`sheet.py`'s `recolor`, from the extracted sheets; without renders
  `sheet.py` keeps the sprites W has) and its model `shard_yellow` (`tools/glb_palette_remap.py`). Round 5 (the user's
  screenshots of TORM and IXMUCANE): LAVA II's rocks are IXMUCANE's whole wall as IXMUCANE builds it (ep 3: 115, 109,
  112, 109, 118 over 116, 110, 113, 110, 119: rock, lava slot, rock, slot, rock); the stone plant's stalk and legs
  under it (J 39, which no PC enemy shows, its jungle drawn round it: an HD volume of a green block) have a model,
  `stone_plant_stalk` (`polish_stone_plant.py`); the terrain of the levels whose boss changed made again with the new
  bosses' places (`tools/content/gbc/terrain.py`: TUNNEL's IXMUCANE stood in raised ground, z-fighting; DESERT's and
  JUNGLE's changed too). terrain.py carries the settings over again and so lost two set by hand, TUNNEL's background 3
  `slivers` and DESERT's darker sand as ground: those were put back and the terrain built from them
  (`make_terrain.py build`). Round 7 (the atlas, a page of every level's maps, 3D screens, enemy types and boss, showed
  the user the last wrong ones): JUNGLE's and JUNGLE II's green fliers TORM's tower top (J 13+15), JUNGLE II's turret
  its top 04 the stone tripod J 1 and its legs 03 J 39, ASTEROID's 07 1:459, TYRIAN's 04 the whole walker (1:6+7 over
  1:8+9), SPACE's 13 the green flier of 0b (x5e 167), DELIANI's 03 1:514, TUNNEL's 08 3:106, LAVA II's other rocks
  IXMUCANE's wall too, OASIS's and FINALE's blue crystals a big blue gem pickup worth 2500 (episode 7's own on sheet W:
  the big purple gem Q 115 in the blues, `sheet.py`'s recolor reading Q from the extracted `coins.png`); SAVARA II's 1c
  and 21, GBC boss pieces no longer made, null. The user's notes on the maps are in
  `docs/plans/2026-11-07-epizoda7-karte-brief.md`.
  Maps 1:1 (2026-11-07): `episode.py`'s autotile has an aligned mode (spec `aligned`: a PC cell one GBC block, the GBC
  map's 11 columns in the PC's 2..12, a PC row a GBC row, so the map 28/24 times as long as at 1.5x) and its pair costs
  are a function of their own (`pair_costs`). `tools/gbc/dictionary.py` lays a level's layer 1 block for block from a
  dictionary (`tools/gbc/dictionaries.json`, GBC block -> PC tile; the proposal the aligned autotile's choices at each
  block, made one tile per block where blocks meet as the originals pair tiles; the user's picks on a page over it), the
  columns past the GBC map's sides made again down each (Viterbi over the ground tiles); `dictionary.py apply` splices it
  into the committed level and, the first time (`aligned` in the level), stretches its clock: x 7/6 up to the GBC map's
  top (or a placed boss's start), shifted after it (the boss keeps its pace), the jumps (54, 70) with it, ground spawns
  9 px left with the columns, backgrounds 2 and 3 no faster than their maps last. AST.BONUS (the proposal) and LAVA II
  (five lava river tiles picked) are laid so; a spec's `tiles` (GBC DELIANI: PC DELIANI's, with its backgrounds) gives a
  map another original's tile set. LAVA II's boss isn't beaten by the autopilot in most runs, the committed level's too.
  The QA of the level videos (2026-12-19): episode 7 has 100 enemy slots more than the PC's 100, spare ones for
  whichever layer has its 25 taken (`varz.h` `ENEMY_SLOTS`, `enemy_slots()`; `tyrian2.c` `free_enemy_slot`,
  `layer_of_slot`; the other episodes keep the PC's): its GBC enemies are several PC ones each, and those past the 25
  were never made (LAVA I's gunships and LAVA II's rocks full of holes); `TYR3D_LOG_SLOTS=1` names any still lost (none
  in the 24 levels). What comes in one tick takes slots one after another (`event_enemy_slot`, 2026-12-23), as the events
  have it: a later one is drawn over an earlier one, and with a hole in the row TUNNEL's boss machine showed through its
  rock. A placed boss's pieces aren't anchored to the ground (`build.py` `anchor`: FLEET's hull rode off
  the bottom), a boss's piece past the screen's limits stays while another is within them (`gbc_body_keeps`: SAVARA's
  came back from its dive without its nose), and SPACE's mines drift (`FLOATING`: where the map stops they piled up at
  its top). SAVARA's boss lays the PC boss's homing mines (1:511; the aim speed in an enemy's launch type is no
  enemy's number: `enemydata.py` `aimed`), LAVA II's rocks are one platform each (`one_rock.py`), and TUNNEL's clouds
  thin out over the enemies and the ship under them (`render_gpu_clouds.c` `thin_clouds_over_enemies`: the GBC has none).
* `script.py` turns a GBC script into PC events: the GBC game's script is a port of the PC event
  system with its own numbers (trigger positions in scrolled pixels; records of command, a, b, c,
  group): enemies (03/04, on Hard or Normal only 21-24, blocks 28+) become sky or ground spawns of
  their PC enemies (ground when the originals make that enemy on the ground) with a link per GBC
  group, the group speed (13) event 19, its zig-zag (14: every |c| frames the speed steps by 1,
  turning at the third byte, as the PC's) events 20 and 27, its acceleration (16) event 20, turn
  speeds (15) event 27, a group's new group (0b) event 39, the scroll (02) event 2, the difficulty
  skip (00) event 66. A GBC frame is 0.375 PC ticks and a speed unit 2 PC px a tick (a GBC pixel is
  1.5 PC pixels, its scroll of a pixel every 4 frames the PC's 1 px a tick). A GBC enemy moves as the
  ROM moves it (the spawn `$2ca8`, the mover `$20b8`, command 13 at `$289c`): from its type's start speed
  (the type table's bytes 3 and 4, half pixels a frame; 99 steers it towards the ship), and with the map
  (a pixel each time it scrolls) only when command 03 or an even block command made it (04, odd blocks and
  the Hard and Normal ones, 21-24, whose flag `$26f3` works out as 4 minus the command,
  stay where they are on the screen but for their own speed: about a third of the scripts' spawns); 13 with 99 steers
  that way towards the ship, without it steering stops. So each spawn gets its start speed's y as its own
  (the spawn event's speed, which makes up for the PC enemy's: per enemy, which the 3D view's look ahead
  and forecasts take), its x, the PC enemy's steps and steering undone and the steering towards the ship
  by its link as it is made (a group's older enemies that a 13 sent elsewhere change with it: 64 of the
  4,660 spawns); sky ones the map carries the scroll as fixedmovey (again at each new scroll speed, for links
  made in the last 900 ticks), the others none; ground ones (the ground scrolls them) the GBC doesn't carry
  get the scroll taken off their speeds (the spawn's and their 13s'). A spawn's y is the GBC enemy's struct
  y, a byte (`gbc_y`): 0 just above the screen, 144 the playfield's bottom (the status bar's top line), from 208
  on above the screen (-48 to -1); one below the playfield that moves down (by its start speed, or with the map)
  wraps round, the byte running over, to above the screen, where it comes in from the top. Its PC place is the top
  spawn's, its top at -28 + 1.5 y; past what a top spawn's d5 reaches (127, low on the screen) it is made from the
  screen's bottom, events 18 (sky) and 17 (ground), at the same place (190 + d5) but no lower than 190, below
  which the game takes an enemy off at once (an enemy of several parts lifted whole), a 4-part one as its four
  parts apart in one object (the game holds a part to its first one by their places once the bottom event has set
  its y: `tyrian2.c` events 17, 18 and 23 call `gbc_find_head` again) (until 2026-11-07 every y from 128 was read as above the screen and the low ones were made at
  the top spawn's lowest: 261 enemies in 10 levels, among them SPACE's green fliers and SPACE ATK's crystals rising
  from the bottom, which never showed; `retype.py --respawn` made them anew in the committed levels, each keeping
  its PC enemy and its other events; in the GBC bosses' stretches, translated otherwise without `boss_rom.py`'s
  `rom.json`, 25 of DELI CORE's and one of ICE EXIT's weren't found or paired for sure and stay as they were). The level's type
  table's place comes from its init (`enemies.py --tables`, into `Lnn.json`). `moves.py` checks it: it flies the GBC
  level (the ship parked as `boss_rom.py` parks it) following each enemy from its spawn, reads the PC
  level's from `TYR3D_LOG_MOVES`, and sets each spawn's speeds over its first 15 ticks side by side
  (2026-10-27, TYRIAN, ASTEROID, OASIS, SPACE ATK, DELICORE: 284 of the 293 spawns it could pair move
  within a pixel a tick of the GBC's; the rest the steering towards the ship, whose GBC step, a speed
  unit every 10 frames with no top speed, the PC's 55 only comes near, and a zig-zag's first steps).
  Where the GBC scrolls a pixel every 3 frames the PC map's whole pixel a tick is a quarter slower,
  so carried enemies drift that much slower too. Backgrounds 2 and 3 (empty) scroll with
  layer 1 (at the usual 2x and 3x they run out of map at clock 8274 and 5516, which these levels
  pass). The GBC boss is the script's last stretch (`boss.py`, below); the four levels with none in the GBC
  game (DELICORE, AST.BONUS, BUBBLES, FINALE) get the original level's boss (or a related level's),
  placed as episode 6 places them, with all its sprite sheets, and an event 11 ends the level if it is never
  destroyed (as the originals have one near 8100; after the boss block's last event where that runs longer); once
  its bars' links are empty (event 70s) the level ends at once, also with a boss that doesn't count as on screen
  (AST.BONUS's tank, drawn damaged from the start, whose level waited for that 11 once it was shot down).
  What the GBC script does past its map's top is pressed into the time before the boss (at most clock 7000).
  Every GBC type is a PC enemy: the best candidate on the level's
  sheets (4-part ones as event 12 blocks, a composite's parts each spawned at its offset, centred on
  the GBC enemy, in its link). A GBC block record is the pieces of one big enemy (seen in the GBC
  game: two columns one robot, a bunker, SAVARA's airship of eight, a stalactite of three; never a
  formation): one PC enemy, centred on its pieces. The GBC game also builds a big ship of several
  types side by side in one group, and each type's look was found for the whole of it: a spawn whose
  place lies inside the sprite of another of the same moment and group is left out (`pieces`, its
  type PIECE), so the ship isn't made two or three times on top of itself (LAVA II's rocks, DELI's
  ships, OASIS's bunkers). `episode.py` names the spawns it leaves out (types never seen
  in the flight, or with no candidate on the level's sheets) and the pieces merged.
* The boss fight of the levels without a GBC boss (`build.py` `boss_fight`, which places the boss itself): the boss is the original
  level's (or a related one's), its block taken from the spawns of its last boss bar's links (from 400
  before the bar: those links make ordinary enemies all through some levels, DELIANI's, LAVA EXIT's,
  and the block ran on for thousands of ticks), with the moves of a layer's or all enemies over it
  (BRAINIAC's hold its brain against the scroll), links of its own (31-40 for the originals' low
  ones: the GBC script's are 1-30) and the original's scroll over it (the blocks leave scroll events
  out; in a GBC level the map still ran there, so bosses flew through the screen and their "end when
  clear", 36, ended the level). Where the original stops its map over the boss, so does the level
  (TORM's boss holds its place against the scroll till then); a boss that holds its place itself (its
  own speed up the screen while the map runs: IXMUCANE's, SAVARA IV's) keeps the original's scroll;
  any other stops the map once its body is on screen (its highest piece's top at y 24, from its
  pieces' spawns and speeds) and its drifting pieces stop (19 by link). Forced events (53) keep the
  clock running for its script; the level ends when it is gone (36, added where its block has none;
  and once its bars' links are empty, checked every 12 ticks with event 70, every enemy taken off, as the
  GBC's levels end once their boss is gone: an end when clear waited for the rest too, and BUBBLES's bubble
  machines on the stopped map never stopped blowing, so a boss killed at once left the level running for
  ever, 2026-10-29), or at its event 11, 2400 to 6000 ticks of fight later (an unkillable boss: as long as its block, the
  final one's phases); the block's map restarts (4, 83) are left out. All 24 bosses checked by eye.
* WARP (STARGATE's look, black, its stars off) is open space with the stars on, as the GBC level is.
* The other game modes (Arcade, two players, timed battle, Super Arcade) find their pickups as the PC
  levels give them, through drop events (33, and 45 for the arcade modes only: what the enemies of a
  link leave when shot down: purple balls, value 30000, power up the guns in Arcade and are cash in the
  full game; 30000 + N and 31000 + N the front and rear guns; 533/534 the front and rear guns' power-ups,
  in Arcade at times a random special): the GBC game has none of its own (its script has no such
  command), so `episode.py` (`with_drops`) gives each level its original's drops in their order and at
  their pace, and as many: a drop reaches every enemy of its link that came in the 120 ticks before it
  (SAVARA V's waves of 17 planes leave 17 purple balls each), so it goes to as many GBC groups as that
  takes, those that come nearest the same share of the way to the boss, after the enemy of the group that
  makes up the number (2026-10-29, the user: the GBC levels' pickups are poor, Arcade above all: given to
  one GBC enemy each, the levels had 419 purple balls where their originals have 1100; now 972, the guns,
  power-ups and specials as the originals'; the rest where a level has too few enemies, WARP's 131). Not
  to the pieces of a GBC boss (links 101 and up) nor to enemies that can't be shot down; JUNGLE II, whose
  boss loop is the whole level, over its groups in the loop. A boss block found at its original's start
  (CAMANIS, LAVA EXIT) doesn't count as where it ends (every drop after it went to the last groups). The
  first level of its pool with drops where the original has none (DESERTRUN); not the originals' data
  cubes (the GBC story's are the episode's) nor their warp orbs (value 10000 + a section: the originals'
  secret levels). Episode 7 is in those modes' episode menus as in the full game's. Checked with
  `TYR3D_MODE=arcade`, `two`, `timed:1` and `super:1` on TYRIAN, JUNGLE and DELI CORE. In episode 7 a gun's
  power-up that finds nothing to power up in its port (no gun there, or one at full power) powers up the
  other port's (`mainint.c` `power_up_port`; the user lost them to the cash prize: the GBC's one list of
  guns often leaves the rear port empty, and the two pills look alike).
* A boss that passes by in its original (its map going on once it is gone: ASTEROID2's tank) stops once
  it is in and fights; one whose pieces are drawn damaged from the start (dani < 0) doesn't count as on
  screen, so it gets no end when clear (its level ends at its 11).
* In the 3D view (`tyrian2.c` `gbc_faces_its_way`) episode 7's sky enemies keep their models' heading
  (down the screen, as the GBC's sprites always face, whichever way they fly) and lean towards where
  they go sideways, at most 40 degrees, easing into it (`gbc_lean_now`; until 2026-10-28 they turned
  round to their way at once, and on the ROM's paths, which go sideways and back up the screen, many
  faced the wrong way); not the pieces of an object of several sprites (models drawn at their origin,
  or other sprites made with it at its side; a boss's pieces even apart), turning items, nor what stands
  on the ground.
* Episode 7 at the GBC's pace (`tyrian2.c` `GBC_PACE`, `nortsong.c` `setTickDelay`): its translation
  makes a GBC frame 0.375 ticks (the GBC map's pixel every 4 frames the PC's pixel a tick), and the GBC
  shows 59.73 frames a second, so its levels' ticks last 8/3 of a GBC frame, 44.6 ms, where the PC's
  Normal is 28.75 (its Slower 43): map, enemies, shots and script as fast as on the GBC; at the PC's
  pace they all went 1.55 times as fast (the user: some enemies too fast and abrupt, the bosses too).
  That played too slow beside the PC episodes (the user, 2026-10-29), so the ticks last 1.25 times the
  PC's (35.9 ms), about halfway. The player's ship and shots go by the same ticks. Menus and the shop keep the PC's pace.
* Episode 7's enemies die alone, as the GBC's do (`gbc_takes_along`): a GBC group is one link, and the
  PC kills a link's enemies together, so shooting one took its group's others with it (they seemed to
  vanish by themselves). Only the pieces of one GBC enemy go together: a composite's parts (the events
  after an event 201, Tyrian3D's, which names how many: `script.py` `OBJECT`) and an event 12's four
  (`gbc_object`, tagged as an event makes them), and whole: when one of them is shot down or turns to its wreck, so do
  all of its picture, their link and damage level or not, with the pieces made with it that stand next to it and show
  another sprite (JUNGLE's walls of three, DELICORE's machines, made by events of their own), and theirs in turn
  (`gbc_mark_picture`; the 3D models lost a piece at a time, as tiles). They also go as one (`gbc_hold_pieces`): a
  piece made after another of its picture keeps where it was made from that first one (`gbc_head`), put there at each
  tick's start with its speeds (each piece had its own from `moves.py` and steered for itself: JUNGLE's guns of two came
  apart), and in the 3D view the pieces fade in together (one taking its forecast's place showed whole while the other,
  made in sight, faded in: half a gun, the user: "protivnici u 2 dijela").
* Episode 7's enemies whole in the 3D view (models.cfg `gbc` lines, `models3d.c` `m3d_gbc_whole`, `tyrian2.c`
  `draw_gbc_whole`; the user, 2026-11-05: "svi protivnici trebali biti u 1 komadu"): where a GBC enemy's PC look is a
  piece of an object it draws the whole object (its parts' sprites or a model by name, placed from its centre), or
  nothing where another piece's line draws it; "alone" lines only where no enemy near it shows another of the parts
  (the levels that make the whole object), and their forecasts wait till the enemy is made, the others' forecasts
  look as the enemy will. Hits stay the sprite's. Found by a sweep of all 24 levels (`TYR3D_LOG_OBJECTS`, the models
  built to be cut, `origin`, drawn with none of their object's others near): ASTEROID's claw orb was its bottom left
  quarter and its small rocks pieces of the huge crag (now the sky's knobbly rock), SPACE's grey ships the fire gate's
  left housing and flap, each facing the same way (now the left housing and its mirror, a ball), SAVARA II's long
  ships their middle, DESERT's lamp blocks and capsules a half and a sixth, JUNGLE's pincers a half, JUNGLE II's grey
  walkers the green spike's knob lying in the grass (now the level's red-visored robot) and its rocks the waterfall's
  corner beside an asteroid's quarter (now the asteroid), ASTEROID2's shot red blocks the originals' half-block
  wreck in stripes (now the broken block), SPACE ATK's cannons the barrel, DELIANI's red machines a piece of the core
  machine. SPACE's green rings, the asteroid levels' dome lying flat, were squashed by the camera's slant: the dome
  tilted to face it (`dome_green_facing`). Still pieces (fewer, or their objects' layout unsure): FLEET's pincer
  hooks, DELICORE's and DELI CORE's towers and cannon wrecks, TUNNEL's tongue, LAVA I's and II's pods and comets, ICE
  EXIT's stalk caps, AST.BONUS's pump domes, SPACE ATK's and FINALE's anchors.
* DESERT's boss (the user: "glavni izgleda nedovršeno"): three of SURFACE's rock machines, each a GBC group of four
  pieces drawing the machine's six parts by the nearest piece; the side groups' lower pieces, the claws, drop away
  from their upper ones during the fight (the GBC's claws reach down with their lightning), so their machines came
  apart, half an outcrop each, 64 pixels between. In the committed level (`07_L02.json`, events 202: the GBC boss's
  data to make it again isn't there) the side groups' upper pieces draw the whole machine and their lower pieces
  SURFACE's spiked hands, reaching in towards the middle one (laid out as SURFACE's events lay them).
* JUNGLE II's map had seven stand-ins of the red-visored robot (`f1b2fff7a34d63e0.std`, placeholders: robots that
  stood still where the ground was logged), so each left a corpse when shot (the user: "ostavljaju leš"); the
  robot's sheet isn't the map's tiles', none is painted there: taken out.
* JUNGLE's field guns (2026-12-22): three stood with a second barrel floating beside them, which did their firing, and
  one was only a breech and a barrel side by side: the GBC gun's two halves laid each as a TORM part. In the committed
  level (`08_L04.json`) each is TORM's gun of four parts as one object, firing at the GBC gun's pace (event 203's 66).
* Easy's empty stretches (2026-12-21, the user: "postoje dijelovi gdje uopce nema protivnika po 20-30 sekundi, nije
  izazovna"; `tools/pacing.py`): LAVA I stood empty for 50 s, CAMANIS 64, DELIANI 26, episode 6's CRUSTGATE 89 (the
  originals' median is 3 s, their worst tenth 10). A level waited for enemies that hung above a map standing still, or for
  a pickup nobody took: a level of episodes 6 and 7 and a custom one now ends once nothing that can be shot is still to
  come and the screen has stood empty for 100 ticks, 250 with a pickup on it (`tyrian2.c` `quiet_end`; what is there with armour
  255 and gets its armour later, event 25, counts as still to come: Camanis 2 ended before its boss's fight until 2026-12-25). Episode 6's thin
  stretches got waves of the originals (`tools/content/fill.py`), those for a boss's fight only ones that move by
  themselves (`compose.py` `moves_itself`); episode 7's are the GBC's own (below).
* Episode 6, the game's climax, is harder than the originals, and harder towards its end (2026-12-24; the user: "naša nova
  epizoda bi trebala još više protivnika i izazova, to je sam vrhunac igre, gdje treba biti najteže"; the new episode is
  this one, with our own content). More waves (`fill.py --climb`: enemies at once, from the first level to the last;
  `--surge --most 26 34`, its strong moments), and what their shots do: more shots hardly hurt more, as they fly past, so a
  `"fire"` has a `sting` too (event 213's d6, percent more, to 127). Now (`pacing.py report`, medians; the originals' in
  brackets) 257 damage a minute on Normal (188), 185 on Easy (161); COLLECTOR and GRAVITRON, 859 and 530, were as hard before.
* Episode 7 is to be as the GBC game (2026-12-24, the user: "GBC epizoda bi trebala biti što vjernija GBC igri"). For three
  days it had been measured against episodes 1-5 and then made harder than they are, with waves of the originals in its
  gaps, guns for enemies that never fire, tougher bosses and warnings: all of that is out again. What stands in the place
  of it is what the GBC does and the conversion lacked, found by flying both side by side (`tools/gbc/versus.py`):
  - what stands on the map comes and goes where the GBC's does, on maps whose rows are more than the GBC's too, and what
    flies moves by the GBC's frames where its map runs faster than a PC map can (`script.py` `Courses`, `rises`);
  - machines that launch enemies do (`tools/gbc/launches.json`: which PC enemy each launches; a gun from 20 up in a type's
    table or a 0e launches the type 20 less; event 214, `tyrian2.c` `gbc_launch`): 11 kinds in 9 levels, JUNGLE's to DELI
    CORE's crabs, fired plain shots instead, or nothing;
  - a block's pieces have their own types: its hit points are all of theirs, its guns whichever of them have one (`Piece`);
  - no more than ten enemy shots are in the air, the GBC's ten (`gbc_shots_full`: more never leave the guns);
  - FLEET's ship at its start, which opens its claws and lets orbs out, was missing; CAMANIS's and DELIANI's bosses came up
    to a quarter of a minute late (`build.py` `LATE`); LAVA I has its boss, the fire that circles while thirty figures count
    down and flies off after them, drawn as CORE's great fire (`boss.py`, one pass without a loop; event 67's d5, the ticks a
    figure stands: `level_timer_unit`);
  - but a hit costs what a PC shot's does (`build.py` `STING`; for a day 180 percent, as the GBC's take a third of a new
    ship: "Nekoliko udaraca metaka za redom nas odmah ubije", the user, 2026-12-25; one took 4-5 in the middle and up to 13,
    the originals' 1-3, and up to 15 came in a second). One takes 4 at most, on every difficulty, and after one that hurt the ship the
    next ones do nothing for 9 ticks, a third of a second (`tyrian2.c` `GBC_SHOT_MOST`, `GBC_MERCY`).
  How it stands (`versus.md`, Normal, medians, GBC and here): 5.5 and 5.2 enemies at once, 1.4 and 1.9 shots in the air
  (2.6 and more before), 144 and 144 seconds, the longest empty stretch 2 and 4 s; of the time the GBC's enemies
  are on the screen ours stand in the same place 83 percent (`tools/gbc/coverage.py`; 20 of the 24 levels 90 to
  100; DESERT, ICE EXIT, AST.BONUS and JUNGLE II 57 to 82: turrets that slide over the ground there stand on it here, as
  the user wished, and one PC look stands for several pieces). DELIANI's 12 empty seconds before its
  boss are the GBC's. A minute costs 108 damage on Normal (the originals 188), as the PC's ship is the faster one.
* A fill's wave takes a link others had: an enemy of theirs still about got its events, and with event 20 or 24 the pictures of another
  enemy, past the end of its own (DELI RUIN crashed, 2026-12-24). One that hasn't those pictures keeps its own now, and none is drawn
  past the end of its sheet (`tyrian2.c` `blit_enemy`).
* Cliffs that stood as walls (2026-12-23): where a map's surfaces are told apart by their colour, a cliff's painted wall or lit
  rim had a height of its own, a crest round the island or a trench behind it (CAMANIS in episodes 3 and 7, SAVARA V, SAVARA II,
  HARVEST; UNDERDELI's and DELI CORE's panels without their frames), and the dithered edge between two grounds a low wall (both
  TYRIANs). The wall takes the height beside it now, and `"thin"` in `tools/terrain/levels.json` drops raised strips narrower
  than so many pixels (`make_terrain.py`). A pit's dark wall was a trench of its own, deeper than its floor (WINDY: `"pits"`),
  and ASTCITY's blocks, one grey with their streets, had only their lit rims raised, as fences: `"blocks"` raises what lies
  between a lit rim and a dark one. DELIANI's walls between platforms were roads sunk into them. `"least"` drops raised
  spots smaller than so many pixels (TYRIAN's dark spots stood in the sand as pillars), `"foot"` the ledge the shadow under
  a cliff made (CAMANIS), and `"least_void"` makes black patches smaller than so many pixels dimples instead of holes into space
  (GREY MOON's shadows between its rocks).
* Ground that rose beside a cliff (2026-12-23). The level pad under a standing enemy reaches towards the camera, and off the
  edge of what the enemy stands on it raised the floor below to the same height: a smear of sand in front of DESERTRUN's
  building with its hatches, humps round DELIANI's towers. A pad ends at the cliff's edge now, and under what hangs over
  its far side (`make_terrain.py` `CLIFF`, `OVERHANG`; 20 maps). DESERTRUN's arches had their painted feet raised under the
  model, a dark blob on its right leg: flat (`"tiles"`).
* Painted heights that lay flat (2026-12-24; the user, on GLACIER with the Steep camera: "the lower layer is flat, so it
  looks odd because of the 3D perspective"). Every map of every level looked at again for what it paints as standing up or
  dug in. GLACIER and DEEP ICE had gentle hills only: their plateaus stand 24 high now, and a painted cliff's face is the
  slope between top and floor, not a step in its middle (`"slope"`, `"surfaces"`; the CAMANIS levels too, whose shelves were
  such steps, and ICE EXIT of episode 7). Maps of one colour whose shapes only the tiles' bevels tell got them from the
  bevels (`"relief"`, `tools/terrain/relief.json`: the asteroid cities' plinths and pyramids, the ASTEROIDs' ridges, TORM's
  cliffs). What stands by itself, `"mounds"`: SAVARA's forts and towers (only their edges had been raised), the walkways of
  BOTANY and JUNGLE over their sunken water, CORE's and THE CORE's lava pools dug in, TYRIAN's forest above its meadow (it
  lay lower), and over space the hulls, pipes and rocks rounded, their tops left at 0: a background 2 under the ground's
  enemies lies only 2 higher, and GRYPHON's pipes went under raised platforms. `"domes"`: BUBBLES' balls, EYESPY's eyes.
  REEF's coral stands over its blue floor. INVADERS, which had no terrain at all, has COLLECTOR's. Episode 7's DELI CORE,
  DELICORE, TUNNEL, LAVA I and II, DELIANI had roads laid for enemies that fly, which melted their walls
  (`"roads": false`). Pipes and rails of the upper backgrounds over space stay flat pictures: as solids their walls hung
  down like curtains.
* STARFALL's woods (2026-12-24; the user: "drveca su flat"). HARVEST's background 3 has a terrain of its own, its clumps as
  high as their trees (`"woods"`), and trees on every bright top, big enough for the rail's low camera.
* Terrain of older side columns (2026-12-23). GRYPHON's, LAVA I's and TUNNEL's assets had been made for the generated columns
  before the last, so past the level's edge cliffs stood where the picture had none. `make_terrain.py stale all` finds such.
* Episode 6's bosses are whole (2026-12-23). A boss of an original was taken with the enemies of its own links only, but what an
  event of the same tick brings beside it is part of what the player sees: the other half of IXMUCANE's rocks, SAVARA's and
  TYRIAN's wings, FLEET's side guns. `waves.py` `companions` finds them, `compose.py` brings them along and sends them away when
  the boss is dead. ROOST's boss, a ground enemy, was hidden under its map's arches: `"top": true` on a boss makes it a top enemy.
  CRUSTGATE's mid-level boss (MINERS' machine) lay the same way under the map's rocks until 2026-12-24 (the user: "Nismo takve
  stvari vec rijesili?"): the setting had counted for a level's last boss only, now for a `"midboss"` too. `tools/reach.py`
  measures it for every boss of every level: how much of its pieces the maps drawn over them hide (`tyrian2.c` `boss_cover_probe`).
* Episode 7's 2D view beside its 3D one (2026-12-23, `tools/two_views.py`; the user: "side by side usporedba svih levela u 2d
  i 3d modu"). What a model shows whole the 2D view had in halves: a boss's look (event 202) and the pieces `models.cfg` names
  on its `gbc` lines are drawn whole now (`tyrian2.c` `blit_gbc_object`), TYRIAN's blue craft is made of the whole sprites, and
  the stone arches of OASIS and DESERT have their feet back on the map, for the 2D view only: the 3D view has a copy of map 1
  of its own (`background3d.c` `ground_map`, `clear_arch_feet`; `b3d_map_entry` carries the game's places over to it).
  A `gbc` line holds for every level: SPACE's for a half head it no longer has made SPACE ATK's left orb whole, where the user
  wants the outer half (2026-12-23, gone). Mended with it: LAVA II's quarters of arches, DELICORE's crabs with a claw apart, AST.BONUS's rocks joined by corners,
  JUNGLE's cut-off ponds, two of ASTEROID2's blocks on one place.
* Fills that brought a square of their own map along (HOLES's bunker in its brown rock among SPACE ATK's stars, GYGES's
  growths on its grey wall over DESERT's sand, JUNGLE II's leaves and ICE EXIT's ice) are others now: `fill.py` `map_borne`
  leaves out an enemy whose sprite fills all its four tiles, and `--vary` replaces those there were.
* Episode 6's REEF, ROOST and VAULT were as mild (2026-12-21): the waves they are made of hardly fire (REEF none). A `"fire"`
  in their level files arms their enemies with episode 5's plain aimed shot (event 213 with the gun in d4, `arm_quiet`;
  `episode6/build.py` `PLAIN_GUN`), and ROOST and VAULT have more waves.
* Six of episode 6's bosses went off the screen alive (2026-12-21; `pacing.py report` says so now of a boss that goes without
  being shot down, `TYR3D_LOG_BOSS` prints where its pieces are). `compose.py` had left out what kept them there in their
  originals: DIG SITE's TYRIAN X moved by events for every enemy at once, COLLECTOR's BRAINIAC held as the map stops
  (`boss_stays`), VAULT's tank, its map stop waiting for bunkers the level hasn't; DELI RUIN's FLEET (and ICE EXIT, GEM WAR)
  going round its moves (54) until it falls (`waves.py` `boss`; a jump past such a loop needs an event between, as a jump does
  the event before its target too); GREY MOON's TORM on a clock twice as fast (`boss_speeds`). And from episode 6 on a level
  with event 36 waits for a boss that swings off the screen (CRUSTGATE's, `boss_stands`).
* A GBC turret of two halves side by side was drawn as two whole bunkers into one another (OASIS: 26 of them); the episode's
  build makes one of them, with both halves' armour (`build.py` `anchor`, `halves`).
* Episode 7's enemies are as tough as the GBC's and fire as often (`tyrian2.c` `gbc_fight`, event 203,
  Tyrian3D's, before the event that makes one: `script.py` `FIGHT`, `boss.py` for a boss's pieces): the PC
  enemy drawn for a GBC one is often far tougher (a big ship for a small GBC enemy, a wall that can't be shot
  for one that can: DELICORE's) and fires far more (BUBBLES' bubbles a stream a tick, where the GBC's never
  fire). Its hit points are the GBC type's (Normal: the type table's byte 1), on the GBC's difficulty scale
  (Easy half, Hard 1.5x), shared among an object's PC parts by their armour; it fires one gun, as a GBC
  enemy has (`gbc_fire`: the first of its PC guns that fires by itself, or its first), at the type's pace
  (bytes 5 and 6), none where it has none, and a group given a gun (command 0e) gets an event 31 (d6 1: the
  same, its launches as they are). Its enemies' shots hurt the same on every difficulty, as the PC's do (the GBC's a
  gun's damage + the difficulty - 1, `$054d`: one more on Hard until 2026-12-25). Where a level still
  costs the ship well over its PC original, its enemies fire less often (`episode.py` `FIRE_PACE`: SAVARA's
  boss aims 6-point shots every 2 ticks from two pieces, 4 times slower; JUNGLE, DESERT, AST.BONUS, SPACE
  ATK). Measured with `TYR3D_LOG_BALANCE` (each level and its original on Easy in Arcade, the autopilot
  firing in god mode: damage at the ship a 1000 ticks, which enemy dealt it, by shot or collision). (2026-10-29,
  the user: Easy is quite hard; take the ratios of the PC originals the GBC levels were made from.)
* `story.py` flies the GBC Full Game through (each level ended at once) and logs the story texts
  (plain ASCII in the ROM: `/` a new line, `|` a new page) and the speaker names it reads, in order,
  into `data/gbc/story.json`: Transon's greeting and Trent's escape before the first shop, one text
  after each level (News, Javi, Reid, Vykromod, the captain...), the ending.
* `tools/content/gbc/build.py` (standard library; run by the build when `data/gbc/episode7` is
  there; when the item data has no free gun slot left for a brought-in enemy, its gun is episode
  5's of that number) makes the story the episode's data cubes (each shop holds what the GBC game tells after the
  level before it; the GBC capitals in sentence case, the names marked; the speaker's PC portrait:
  Transon, Reid, Vykromod, the captain, the news...) and the GBC ending its ending, expands the bosses (episode 6's `compose.expand`) and brings the enemies into the episode's
  item data (`enemydata.py`) and writes `assets/content/episode7`: `tyrian7.lvl`, `levels7.dat` (a shop before every level:
  the GBC shop's offer before that level, the planet map pointing at the original level's planet, never the planet
  map's "Skip It" (21, a way past a level in the originals: TUNNEL's shop had it for its next level's name), where the
  last level was when the map has none; the original level's song) and `cubetxt7.dat`. Its shops sell no specials (no
  ` Spec` line): until 2026-11-05 the store showed the last shop's count of them, all but the ship's empty.
* `context.py` flies each GBC level in the emulator (as `enemies.py` does) and saves the GBC screen where each enemy
  type first stands whole on it, boxed, and a second look a second later (`data/gbc/context/Lnn_typeXX.png`, `_b.png`):
  what a type is by its surroundings, for checking how the GBC types were mapped to PC enemies (2026-11-05: 315 of the
  332 types; the rest never stand whole on the screen). Since 2026-11-06 the box is the enemy's own sprites (its
  struct's two OAM slots, bytes 0x12 and 0x13, kept only where they draw at its place: a slot not yet drawn can hold
  the ship's; a block record's pieces together), where it boxed the cluster of touching sprites, neighbours and all;
  a record's enemy is the struct of its group nearest where it spawns, waited for a few frames (the table is compacted
  and a struct can come after its record), where it took the structs added that frame; one never whole on the screen
  gets its most shown look at the edge; and `_frames.png` holds the type's own looks as they showed, most often first.
  `--types=21,2b` takes only those. The mapping review's round 3 (2026-11-06) showed these for the types still open.
* `shop.py` reads what the GBC shop offers before each level of the Full Game into `data/gbc/shop.json`:
  its Items menu has six lists (Ship, Weapon, Engine, Shield, SideA, SideB), each showing the items
  unlocked by name from the ROM's tables of 8-character names; the game is flown through as `story.py`
  flies it and at every shop each list is opened (and scrolled) and the names it reads (the ROM's read
  flags) are its offer. The offers change from shop to shop (before SAVARA: Talon and Storm; Pulse,
  Multi and Scatter; the Std and Micro engines; the Low and Hard shields...). `build.py` (`gbc_shop`)
  puts them in an original's shop block as the PC's items: ships by name (Micros the Stalker, Phoenx the
  Phoenix), the one GBC weapon slot as the front gun (the nearest front gun by name and look: Scatter the
  Mega Pulse, Sonic the Sonic Impulse, Rail the Widget Beam, L.Ball the RetroBall, Arrow the Missile
  Launcher...), the engines as generators, the shields by strength, the sidekicks on both sides (the PC
  has no shield, repair, magnet or cold sidekick: the nearest in use), and after them that original
  block's own of each kind, at most 6 a list (`SHOP_MAX`; the GBC's lists are as short as the PC's, 3 to 5,
  but draw from the same few each time, and the user found the offer thin and much the same: the original's
  at that point of the episode brings the PC's progression); the rear guns and armour stay the
  originals' shops' (from episode 1's first to episode 4's, spread over the episode). The Arcade-only
  levels and FINALE take the offer before them.
* `bosses.py`: each level is flown from its script's end and the boss's look taken (the largest cluster of
  sprites on screen, `data/gbc/bosses/Lnn_boss.png`, with the screens) beside the PC bosses' bodies (every
  original level's). They are mostly the PC's made small, often another level's: TYRIAN's is ASSASSIN's,
  ASTEROID's and OASIS's ASTEROID2's tank, SPACE's ICE EXIT's claws, SAVARA's SAVARA V's airship, SAVARA
  II's SAVARA's red fortress, ASTEROID2's ASTEROID1's dome, ICE EXIT's and DELI CORE's DREAD-NOT's skull,
  DELIANI's DELIANI's claw ship (`episode.py` LEVELS boss=, picked by eye; JUNGLE's and JUNGLE II's TORM,
  CAMANIS's, FLEET's, TUNNEL's IXMUCANE, LAVA II's CORE and DESERT's SURFACE are their originals').
* The GBC bosses' behaviour (`boss_rom.py`, `boss.py`; the user: translate their movement and attacks from
  the ROM as faithfully as possible). A GBC boss is no code of its own: it is enemies of the level's type
  table spawned by the script and steered by it as the other enemies are, the script's last stretch run as a
  loop. Its interpreter (bank 0 `$2741`-`$2828`, the per-enemy update `$1160`-`$12e3`, the fire routine `$054d`,
  the spawn `$2ca8`) gives the commands: 02's third byte stops the map while the clock runs on (from the boss
  on); 06 sets the clock back (the loop: the records from its position run again); 05 (end, ., ., group) ends
  the level once no enemy of the group is left (255: none at all), every enemy taken off first (`$2b79`,
  `$0a9d`); 0e (gun, frames, filter, group) sets a group's gun and how often it fires (ff: those whose gun is
  the filter); 0a a group's hit points; 1d its speed and fire interval; 13 with 99 steers towards the ship (a
  step every 10 frames). The level's tables (pointers set by its init): types at `$c453`, 10 bytes (hit points
  for Normal, Easy half, Hard 1.5x, 255 can't be hurt, 0 dies at the first hit; start speed, 99 towards the
  ship; gun; interval; sprite tile), guns at `$c451`, 7 bytes from gun 1 (sprite, damage plus the difficulty
  minus 1, 99 when the next gun fires with it, speed in pixels a frame or 99 aimed at 3 pixels a frame along x
  and y together, where from); guns 20 and up launch an enemy of type gun - 20. At most 10 enemy shots fly
  at once and 17 enemies live (its tables at `$c37f`, `$c192`; WARP's and ASTEROID2's bosses launch at the
  17, OASIS's tank fires a shot a frame into the 10): in episode 7 a GBC boss's piece fires only while fewer
  than 10 enemy shots fly, and a launch waits for fewer than 17 enemies (`tyrian2.c` `gbc_shots_full`,
  `gbc_enemies_full`; WARP's orbs filled the screen). GBC enemies move on the screen by their own speeds (half pixels a frame), and with the map only those
  command 03 or an even block command makes (`$2ca8`'s flag, `$20b8`); they leave when off it (x from -36 to
  190, y from -36 to 160). `boss_rom.py` reads all that for each level whose
  script ends in a loop (19 of them) into `data/gbc/bosses/rom.json`: the stretch, the loop, the end, the
  boss's groups (the one its end waits for and those spawned with it, or right after it: TYRIAN's claws,
  DESERT's turrets, JUNGLE II's body after its head), their types and guns, and a flight from the boss on
  (Normal, the ship kept in a corner, never firing: each group's place every 4 frames, the shots fired, the
  loops; the enemies the pieces launch, matched to PC enemies by look as `enemies.py` does).
  `boss.py` makes the stretch PC events (`script.Translator`, the main script's) and what only the boss does:
  each piece one PC enemy of its own (a block's 16-px pieces each; episode 7's record, `build.py`
  `boss_enemy`) at the GBC piece's place, drawn as the PC boss's part nearest that place in its body (both
  boxes 0-1; `boss_overrides.json` by eye, `boss_review.py` draws `Lnn_pieces.png` to check); in the 3D view
  (since 2026-10-28) a group of 4 pieces or more draws the PC boss's whole body instead, centred on the group,
  each part drawn by the piece nearest it (`boss.py` `wholes`, events 202 right before the piece's spawn,
  `tyrian2.c` `gbc_look`: a piece a part left gaps, TYRIAN showed 9 of ASSASSIN's 12, and a piece of a cut
  body flying apart looked like a broken one), a piece with none drawing nothing while its group's others
  draw theirs; smaller groups (TYRIAN's claws, SAVARA II's side pods, FLEET's hanging plates) as
  `boss_looks.json` has them, by eye (parts of the PC boss that look whole on their own; WARP's bubbles, for
  which ASSASSIN is too big, STARGATE's big orb); in the sky
  (the PC parts that stand on the ground in their originals too; one drawn damaged from the start, dani < 0,
  loses that flag, which in the PC keeps it from firing: ASTEROID2's tank, ASTEROID's and OASIS's boss, was
  silent), drifting with the map as the GBC's does,
  with the GBC piece's hit
  points as its armour (1:1: the PC's and the GBC's first guns do 2 a shot), its start speed, its guns
  (each GBC gun with the ones chained to it one PC weapon, `build.py` `gbc_weapon`: the shots' speeds 4x, at
  most 18 px a tick, faster ones would pass by the ship between ticks; aimed ones at the PC's aim 9; the
  same damage; from where the GBC's come), what it launches, the PC part's worth; 0e and 1d's interval event
  31 (a link's three guns' frequencies: a group's three most used guns), 0a event 25, homing event 55, 02's
  stop the map stopped (2), forced events (53) and every enemy's drift stopped (19), the loop event 54 back
  to its first event (when it starts before the map stops, a copy of it after the first time, timed as the
  stopped map's; its clock from the last record before it at the rate then, as the stopped map's rate can
  change after the stop: DELIANI's loop ran its speed record again each time round and drifted off the
  screen; the jump after whatever else falls on its tick: a speed rounded onto it was lost, ICE EXIT's boss
  went 104 px a loop), the end event 70 every 6 ticks (a jump to the end once the group's link is empty; 255: the
  boss's links) where every enemy is taken off (41) and the level ends (11). The clock: a position 1.5 ticks
  while the map moves, (b + 1) x 0.375 after a 02 that stops it (a step every b + 1 frames). A group's
  pieces share a link of 101-120: in the PC an enemy shot down or rammed takes every enemy of its link with
  it, the GBC's pieces go one by one, each with its own hit points, so in episode 7 a piece on those links
  goes alone (`tyrian2.c` `gbc_piece_link`, also in `mainint.c`'s ramming; nor does it turn the others
  damaged); the link still moves them all and the end waits for it. They are one body, though, as a PC boss is
  (the user, 2026-10-29: each piece had a whole PC boss's hit points, and every one had to go): the GBC hit
  points of those that can be shot go into one pool as they are made, the pool their sum over the root of
  their number (TYRIAN's nine of 50-100, 780: 260), every hit on a piece, shot or rammed, comes off it, and
  when it is gone all the pieces die together, the unshootable ones too; the boss bar shows it
  (`tyrian2.c` `gbc_pool_join`, `gbc_pool_hit`, `gbc_pool_takes`, `draw_boss_bar`). Pieces that can't be hurt in the group
  the end waits for (CAMANIS's middle one: the GBC level can never end) get a link of their own that does
  what the group does, the end not waiting for them. A group's speeds are the GBC's own (`gbc_speeds`, as its
  mover changes them, `$2109`: every |c| frames a step of a unit, the counter starting at |c|, a negative c's
  at |c| - 1, the turn at a bound that isn't 0, speeds bytes that wrap; checked frame by frame against the
  emulator), each change an event 19 at its time: the PC's own steps (20) are half a unit at whole ticks, and
  the zig-zags came out off (SAVARA's boss went 104 px a loop). The PC's whole ticks and the GBC's half pixels
  (odd speeds move a pixel on alternate frames) still part the ways a little, and a loop repeats that
  (TYRIAN's boss rose 18 px a loop, out of the screen): each group's way over its first pass and over a loop
  is simulated as the engine moves enemies (its clock at the map's speed, a tick a tick when forced) and
  made the GBC's (the flight's, frame by frame: each loop's way) by a nudge while its speed is steady
  (`corrections`). So each boss goes as the GBC's does, the GBC's own slow drifts too (DESERT's right turret
  rises 16 GBC px a loop, TUNNEL's boss sinks 6-7). Groups steered towards the ship, or whose steps go on
  through the loops (ASTEROID's, OASIS's, WARP's, DELIANI's zig-zags between bounds), keep the PC's own steps
  (20, 27); but where the loop runs again from before their spawn (JUNGLE II's: the whole level) they keep the
  GBC's, carried on through the replay, its records steering them as the GBC's do (the PC's steps, without
  the GBC's bounds, took the boss off the screen in seconds): after about 560 ticks its boss flies off and
  the GBC's level ends (the flight: 71 frames into the replay), so the replay is cut 100 ticks after that,
  where the level ends. The other enemies of the boss's stretch (its waves) are made as the main script makes
  them (at their types' start speeds, with the map only those 03 or an even block command makes). The levels
  with no GBC boss keep
  the original's (`boss_fight`, above). The free weapon numbers are few (enemies name their guns by a byte),
  so the GBC guns are made first and the same gun of two levels is one weapon, and a brought-in enemy's gun
  it never fires (frequency 0) stays episode 5's of its number unless an event 31 of its level may turn it
  on.

Its 3D view's assets are made as episode 6's (`tools/content/gbc/terrain.py`, with the game built):
each level's maps are exported and their side columns written, the export marked episode 7 (several
GBC levels have an original's name, and `make_cleanground.py` takes their maps, like episode 6's, as
not teaching the tilesets), each ground map gets its original's terrain settings in
`tools/terrain/levels.json` (marked `"episode": 7`) with its surfaces' heights carried over by colour
(the original map's classes, each one's mean colour with its height, as make_terrain.py's
`"materials"`), then the ground enemies are logged and the clean ground, terrain and vegetation are
built into `assets/terrain`; backgrounds 2 and 3 get their original's settings (solids where its are:
TYRIAN's rocks, BRAINIAC's decks, NOSE DRIP's rock, LAVA's islands). Maps an original has too (open space
of one tile) stay the original's.
`tools/levels.py` lists episode 7's sections.

The game finds those files in the content directory as it finds episode 6's (`src/file.c`) and lists
"Episode 7: Tyrian GBC" in the episode menu when they are there. It is played on its own: a full
game doesn't go on to it after episode 6 (`last_episode`), and its end goes back to the title screen
without a high score (the save file's tables are episodes 1-6's). Its level file has 49 entries (24
levels and the item data): the table of a level file's entries holds 100 now (`lvllib.h`; it held
42, and a longer file overran it). A background whose pointer runs past its map's top (a long level
at the layer's speed) draws nothing there (`backgrnd.c`) rather than reading outside the map. `TYR3D_START=7:<section>` starts
one of its levels (the levels are the even sections, 2-48). Stages 1-5 of the plan: the maps, shops,
songs, enemies, bosses, story and the 3D terrain, and the enemies checked by eye; the GBC's own bosses'
behaviour translated from the ROM (2026-10-27).

The GBC's big ships are mostly the PC's made smaller: SAVARA II's red bomber is SAVARA's of seven parts
(1:302-308), the DELI levels' red claws DELIANI's claw ship of twelve (1:400-411; the GBC makes it of two
types side by side, the second left out), both given by the overrides as composites; a composite is
centred on the GBC enemy (its sprite, or a block's pieces: script.py `sizes`). What no PC level has is
episode 7's own (`tools/content/gbc/new_enemies.json`): so far ASTEROID2's derrick, a mining rig on four
legs with a wrecking ball hanging from its beam (`["gbc", "derrick"]` in the overrides). Its model is
built like the PC enemies' (`tools/blender/models/enemies/gbc_derrick.py`: whole, leaned back as the
levels' tall ground objects, cut into the four pieces of a 4-part ground enemy) and its sprites are
drawn from it: the model's top view (`--sprite`) in the levels' palette, cut into the 2x2 sprites
(`tools/content/gbc/sheet.py`, PIL) of a sheet of its own, W (`newshw.shp`, with `sheet_w.png` to look
at; the game's compressed sprite format, checked against the game's sheets both ways), which the
build copies into `assets/content/episode7`. The game takes it as the 37th sheet (`shapeFile`,
`lvlmast.c`; `src/file.c` finds it in episode 7's content); the enemy's records are its base's (its
guns, its explosion) with those sprites, its armour and value (`build.py` `new_enemy`).
Since 2026-11-07 an own enemy can also be a look of a PC sheet that no PC enemy has (`"sheet"` with its
sprite, `"big"` for a 2x2 one: the mapping review's round 3 picked such sprites, e.g. JUNGLE's J 39, LAVA
II's rocks 8:163, MARKERS' blue torpedoes V 235 and 237): its base's record standing still (the level's events
move it; the translation undoes no own enemy's steps), drawn from that sheet, which the level loads, and in
the 3D view by that sprite's model if `models.cfg` has one (else its HD volume); `["gbc", [[name, dx, dy],
...]]` is a composite of them. The levels number the own enemies as the file lists them (1 the derrick), so new
ones go at its end.

## Custom episodes

Episodes the community made in the game's own formats play beside the game's, without replacing
any of its files (`src/episodes.h`). Each is a folder of `data/custom` (`TYR3D_CUSTOM_DIR`; for the
app, `custom` in the game data's folder) holding the episode's files under the names they have for
the episode N they were made as: `levels<N>.dat` (the script: shops, levels, texts) and
`tyrian<N>.lvl` (the maps, their events and, for episodes 4 and up, the item data with the enemies),
optionally `cubetxt<N>.dat`, in small letters or capitals; `name.txt` (one line) is the name the
menus show, else the folder's. Start New Game's episode menu lists them after the game's episodes
("Custom: <name>"; not in a network game), and so does the debug flight. One is played as episode N
with every file of its folder standing in for the data's of that name (`dir_fopen`; the shapes,
music and pictures it doesn't have are the game's). It isn't saved (Save Game in its shop does
nothing: a save would load as the original episode N; but Camanis 2 after episode 6), has no high score (the board would be
episode N's) and its end (`]Q`) goes back to the title screen. `TYR3D_START=<folder>:<section>`
starts one in a test run, and `tools/levels.py` lists their sections that way, so the tools that go
through every level (`each_level.sh`, `ground_log.sh`, `review.sh`) take them too.

**Camanis 2** (`data/custom/camanis2`, from `LEVELS4.DAT` and `TYRIAN4.LVL` made for episode 4 by
Kenneth Frank Henderson Jr., 2005; `tools/fetch_data.sh camanis2`): a shop (`Camanis 2 Buy/Sell`), one level, the end. The level is on CAMANIS's ice tileset
(`shapesw.dat`, a third of its ground rows are CAMANIS's) with backgrounds 2 and 3 empty; its item
data is episode 4's with 190 enemies changed, most of them episode 1-3 enemies (CAMANIS's and
IXMUCANE's) copied into episode 4's slots, and a boss that is
hit only from clock 8300 (armour 254) and whose death (event 57) ends the level: CAMANIS's (links 250-254, sheet `b`),
which goes with the ship from the level's start with only its bottom row there, the four rows above it made one by one
just over the screen's top as it comes lower (clock 2000, 4000, 6000, 8000). The 3D view sees past that edge, so the
rows still to come are shown in their places from the start, and are made there on the wide playfield too, not 64 px
higher as other enemies made standing up there (`tyrian2.c` `draw_camanis2_rows`, `camanis2_row`). Its 3D view: the
missing HD tiles of tileset W (`tools/tiles_hd.py --add`: shapes 248-250, 259, 260, 270), terrain
`3bf11c7517b5e2ad` (the rocky snow plateaus +18 as CAMANIS's, the rest `~` over the ice at 0),
clean ground and stand-ins (all 11 looks have CAMANIS's wreck models), its side columns. Of the 63
enemy looks it shows, one has no model and shows with volume: the ground gun turret that opens the
level (enemy 267, sheet `2` sprites 41, 131, 43, 93 turning; no original level has it).

## Destruct

Tyrian's secret minigame (`src/destruct.c`): an artillery duel of two armies (tanks, nuke and dirt
launchers, magnets, lasers, jumpers, helicopters, satellites) on a field of dirt that every shot digs
into, in five battles (5-Card War, Traditional, Heli Assault, Heli Defense, Outgunned; Custom from
`[destruct custom]` in `opentyrian.cfg`). Its logic is the original's (there is no wind).

It is reached as in the original: **DESTRUCT** typed at the title screen. Once it has been played
(`discovered` in `opentyrian.cfg`'s `[destruct]`), the title's menu offers it too, between Setup and
Demo (`destruct_discovered`, `titleScreen`).

With the modern UI its screens are panels over its field (`UI_SCREEN_DESTRUCT`, `UIDestruct` in
`ui.h`, published by `destruct.c` as it draws them): the intro as a card, the battles as a list with
what each side has (the mouse picks one), the help (F1) as both sides' keys as configured, the pause.
The keys: the left side X/Shift fire, C/V angle, A/Z power, Space/Ctrl weapon, Alt next unit; the
right side Enter/Insert, Left/Right, Up/Down, PgUp/PgDn, \ or Num 5; F10 and F11 hand the left and
the right side to the computer or back, Backspace makes a new field, P pauses, Esc goes back to the
battles. Test runs reach it with `TYR3D_TEST_KEYS=60:Space,4000:TypeDESTRUCT,3000:Space,2500:Return`
(the intro's logos skipped, the code typed, the intro passed, the first battle); F11 then hands the
right side to the computer, so the battle plays itself.

In the 3D view (with the modern UI) the battle is a diorama (`src/destruct3d.c`, drawn by
`present_destruct` in `render_gpu.c` while Destruct's screen is published): the field is the cut face
of a ridge seen a little from above, the game's plane (where the units stand and the shots fly) 4
pixels behind the face. The game's 320x200 picture of dirt stays the truth: the ridge is a density
field over its columns, rows and 14 slices 2 pixels apart, made into meshes by surface nets in chunks
of 16 columns, each made again when the dirt under it changes. Where the game digs dirt away the face
is dug back into the ridge in a bowl as deep as the hole is wide (each dug pixel's distance to the
dirt left, smoothed), so the explosions' holes are craters; the field's pixels on fire (the
explosions' 241-255) glow in the game's plane, and each explosion lights what is round it. The faces
show the earth in layers, darker down and back in the bowls, what faces up dry topsoil. Behind the
ridge the land falls away (the faster, the higher the ridge stands there) to rolling hills fading into
the dark; beside the field it goes on from its edges; a starry sky with faint nebulae and a red planet
lit by the sun. The units and the walls are models (`tools/blender/models/destruct/destruct.py`,
`assets/models/destruct`, models.cfg's `destruct_*` lines): for each side in its colours (the left
brass, the right green) a tank, a nuke launcher, a dirt launcher, a magnet, a laser, a jumper, a
helicopter and a satellite, a quarter larger than the game's sprites about their feet, the right side's
mirrored to face the left; their barrel, rail, tube or emitter (a model of its own) turned by the
unit's angle, a helicopter's rotor turning and the helicopter facing the way it flies, its nose dipping
as it speeds up; the walls blocks of blue stone. (A unit without a model shows as the game's sprite
with volume.) The crosshairs are gold rings. The effects (`destruct3d.c`, its own random numbers, never
the game's): an explosion flashes, burns in billowing fire, throws sparks, smoke that rises and, in the
dirt, clods that fall and stay where they land; a large one sends a shock wave and shakes the camera; a
dirt shot's burst throws clods and dust; each shot leaves a trail (sparks, a lasers' blue streak, the
big shells' smoke, dust) and a flash and a puff at the muzzle as it leaves; a magnet pushing sends
blue rings from its poles; a unit badly damaged smokes, one destroyed smokes where it stood for five
seconds; the field's pixels on fire spread a little over their neighbours, embers rather than squares. The modern HUD: each side's panel at the top (who plays it, its points, the unit chosen and how
many stand, the weapon with its icon, the barrel's angle on a dial, the power and the armor), the
battle and the score between them, the round's winner, the keys at the bottom. The camera fits the
field to the window's width and height (on wide windows the land beside it shows). `TYR3D_PROFILE=1`
prints the frames a second and what a frame and the ridge's meshes take.

A wall placed at the field's right edge (x 309 or more) made the original read and write past its
320 columns of heights, into the screen pointer after them, and the next field's terrain was drawn
from there: a crash. Placement now stops at the field's last column (`JE_placementPosition`).

## Environment variables

| Variable | Meaning |
| --- | --- |
| `TYR3D_2D=1` | Start in the original 2D view |
| `TYR3D_NO_MODELS=1` | Start with flat sprites (as after F4) |
| `TYR3D_MODEL_CONFIG` | Appearance file in `assets/models` (default `models.cfg`; `models_kenney.cfg` has the PoC 2 models) |
| `TYR3D_TILT`, `TYR3D_FOV`, `TYR3D_HEIGHT_SCALE` | Initial camera (defaults 20, 30, 1) |
| `TYR3D_PLANET=<n>` | Which planet deep space shows (0-8: gas giant, rust, violet, with rings, green, arid, moon, ice, ember), whatever the level |
| `TYR3D_GPU_BACKEND=vulkan` | Use Vulkan instead of Metal (macOS needs MoltenVK) |
| `TYR3D_DEMO_IDLE_MS` | Title-screen idle time before the demo starts (default 30000) |
| `TYR3D_DUMP_DIR`, `TYR3D_DUMP_EVERY`, `TYR3D_EXIT_AFTER`, `TYR3D_DUMP_LAYERS` | Frame dumps for automated checks (see `tools/capture_run.sh`) |
| `TYR3D_LOG_ENEMIES=1` | Print each enemy type on screen with its sprite sheet and index, for `models.cfg` (and, with frame dumps, which dump is which 3D frame) |
| `TYR3D_PROFILE=1` | Print the cost of 3D presentation, and of presenting the game's other screens (menus, the store, the screens over a level); `TYR3D_PROFILE=gpu` also the GPU's time for each 3D frame (`3d gpu:` median, mean and most of the last 300, from its submission to its completion, each frame waited for first, which slows the game a little) and for each frame the modern UI draws (`ui gpu:`: the store with its pad's or simulator's scene, Destruct, the jukebox, the menus). `TYR3D_PROFILE=cpu`: what each part of presenting a level's frame takes the main thread, the mean and the most of 300 frames. For A/B costs: a debug flight paused on one frame (`TYR3D_DEBUG=1 TYR3D_DEBUG_SEEK=<tick>`, `` TYR3D_TEST_KEYS=90:` ``) presents the same scene again and again |
| `TYR3D_PERF_LOG=<file>`, `TYR3D_LOG_FILE=<file>` | A line for each frame shown (the tick, the level's clock, the time since the last frame, what presenting it took and of that the canvas with its wait for the window, the renderer's encoding, the GPU with `TYR3D_PROFILE=gpu`, batches, instances, draws); what the game prints, to a file. `tools/perf.py` reads both |
| `tyrian3d_dev.env` | A file of `NAME=value` lines in the folder the game runs in, read as it starts: these switches where the environment can't be set (a game Steam starts on the Steam Machine) |
| `TYR3D_START=<episode>:<section>` | Start a game at a level section, skipping the menus (see `tools/levels.py`); `<custom episode folder>:<section>` starts a custom episode's |
| `TYR3D_AUTOPILOT=1`, `TYR3D_GODMODE=1` | The ship weaves and fires by itself; the player takes no damage (`TYR3D_GODMODE_UNTIL=<clock>`: until the level's clock is there, to test a checkpoint) (`TYR3D_AUTOPILOT=nofire`: it never fires, so enemies live to be looked at; `park`: held in the bottom left corner, never firing, as `tools/gbc/boss_rom.py` flies the GBC's bosses, out of the way of what sweeps the screen; `aim`: under the boss bar's enemy while there is one, so a test runs through episode 6's HOARD fights). With `TYR3D_START` the autopilot steers in place of constant play's drift and held buttons (until 2026-10-25 the drift cancelled its steering and held the ship at the left edge, x 23, and fired with `nofire` too: ground logs, reviews and sweeps made with the autopilot before then flew there, so `tools/terrain/ground_log.sh` may log more after) |
| `TYR3D_SEED=<n>` | With `TYR3D_START`: the game's random seed (default 1; runs with the autopilot repeat frame for frame) |
| `TYR3D_MUSIC=midi\|opl` | The music through the SoundFont as MIDI, or on the emulated AdLib chip (default: the setting, Sound → Music). The player's chip writes become MIDI as they come (`music_midi.c`): a note while its channel's key is on, its loudness from the chip's total level, key scale level and envelope (the decay to the sustain level and, with a decaying envelope, on to silence while the key is held: a note that fades out on the chip ends there); instruments whose MIDI program is 128 and up are drums, the General MIDI drum note (program - 128) on the drum channel (Loudness's MIDI drums: hi-hats, snares, bass drums, cymbals) |
| `TYR3D_DEBUG_MIDI=1` | Print each MIDI note as it starts with the chip's registers for it (level, envelope) |
| `TYR3D_JUKEBOX=<song>` | Open the jukebox at once (no intro, no title screen), playing that song (1-41) first; for its visuals' test runs |
| `TYR3D_CREDITS=1` | Roll the credits at once (no intro), then the title screen; for their test runs |
| `TYR3D_JUKEBOX_LOOK=<n>` | The jukebox's visuals' look for the run: 0 Orrery, 1 Warp (default: the setting, V in the jukebox) |
| `TYR3D_LOG_MUSICVIZ=1` | Print what the jukebox's visuals measure of the music every half second: loudness, lows, mids, highs, onsets, beats, each chip channel's note (+ sounding, level, pitch, notes started, d a drum), the drums' hits, the spectrum |
| `TYR3D_VOICES=0\|1` | The data cubes and story texts read aloud, off or on, for the run (default: the setting, Sound → Voices) |
| `TYR3D_VOICES_DIR=<dir>` | Where the voices are: `manifest.txt`, `e<episode>/<cube>.wav`, `story/e<episode>_<n>.wav` (default `data/voices`; see Voices) |
| `TYR3D_DEBUG_VOICES=1` | Print each voice event: the manifest read, a voice played (its file, length and load time), stopped or ended, a text without a voice or whose text differs from its voice's |
| `TYR3D_SOUNDFONT=<file>` | Another SoundFont for the music (for the run; the menus' SoundFont choice, Sound → SoundFont or the in-game options, picks among the `.sf2` files in `data/soundfonts`, kept as `soundfont` in `[tyrian3d]`) |
| `TYR3D_RECORD_AUDIO=<file>` | Write the game's sound output as raw 16-bit mono samples at 44.1 kHz |
| `TYR3D_EXPORT_SFX=<dir>` | Write the sound effects and voices as WAV files (`<number>_<title>.wav`, 11025 Hz) |
| `TYR3D_ORIGINAL_SFX=1` | Ignore replacement sounds in the data's `sfx` directory |
| `TYR3D_CONTENT_DIR=<dir>` | Where `items.cfg` and `rogue.cfg` are (default `assets/content`) |
| `TYR3D_CUSTOM_DIR=<dir>` | Where the custom episodes' folders are (default `data/custom`; see Custom episodes) |
| `TYR3D_ROGUE=<seed>`, `TYR3D_ROGUE=menu` | A rogue run at once with that seed, or the rogue screen; the profile isn't saved |
| `TYR3D_ROGUE_AUTO=1` | In a rogue run the screens choose by themselves (whole runs with the autopilot) |
| `TYR3D_ROGUE_UNLOCKS=all` | Every unlock for that run |
| `TYR3D_LEVEL_TICKS=<n>`, `TYR3D_LEVEL_DIE=<n>` | End every level as cleared after n ticks, or destroy the ship after n ticks (`<n>,<n>`: at each of them, but in the moment unhurt after a checkpoint; for testing what follows: its checkpoint, after a key, `TYR3D_TEST_KEYS`; on the rail at tick n of the flight) |
| `TYR3D_NO_MOUSE=1` | The mouse isn't read (runs with `TYR3D_TEST_PAD`, whose window the pointer would steer) |
| `TYR3D_DUMP_KEYS=1` | With `TYR3D_DUMP_DIR`: dump the first frame shown after the game has taken each test key (its key, button, wheel or pointer event) instead of every n-th (menus) |
| `TYR3D_UPSCALE_DIR=<dir>` | Where the HD resources are: `tiles/*.hdt`, `sheets/*.hd`, `hud_1p.png`, `hud_2p.png`, `pictures/pic_NN.png` (default `data/hd`) |
| `TYR3D_MODE=<mode>` | With `TYR3D_START`: `arcade`, `two` (two players), `twin` (twin-stick), `galaga` (the secret level's mode), `timed:<1-2>` (timed battle; start at section 1) or `super:<1-9>` (Super Arcade) instead of a full game |
| `TYR3D_TEST_PAD=1` | A virtual gamepad ("Tyrian3D test pad", which SDL takes in background windows too) that `TYR3D_TEST_KEYS`' Pad keys drive: `PadLX<v>`, `PadLY<v>`, `PadRX<v>`, `PadRY<v>` put a stick's axis at v (-1..1, right and down positive) and leave it there, `PadLT<v>`, `PadRT<v>` a trigger (0..1), `PadA`, `PadB`, `PadX`, `PadY`, `PadBack`, `PadStart`, `PadLB`, `PadRB` press a button (`*<ms>` holds it) |
| `TYR3D_SHIP=<1-18>` | With `TYR3D_START`: the player's ship, numbered as in the shop |
| `TYR3D_PLAYFIELD=wide` or `original` | The playfield for the run (as the setting) |
| `TYR3D_SIDEWAYS=<1-3>` | Every level seen from the side (as episode 6's side-scrolling levels; 2 and 3 add asteroids or crags along the edges) |
| `TYR3D_EP6_END=camanis` | With `TYR3D_START`: at episode 6's end, on to Camanis 2 and episode 7 (a test run asks nothing; without it, episode 1) |
| `TYR3D_CHASE=1` | Every level seen from behind the ship (as Tyrian3D event 205 shows a level: the camera low behind the playfield's bottom edge, `CHASE_TILT` degrees from straight down, looking up it) |
| `TYR3D_DIFFICULTY=<n>` | With `TYR3D_START`: the difficulty (1 easy, 2 normal, the default, 3 hard, 4 impossible ...; `config.h`); episode 1's TYRIAN and SAVARA have maps of their own from Hard on |
| `TYR3D_SHOP=1` | With `TYR3D_START`: the store between levels isn't skipped (start at the section before a level to see it) |
| `TYR3D_CUBES=1` | Every store holds all the data cubes its script lists, as if they were picked up (to test the reader and its voices) |
| `TYR3D_SECRETS=0\|1` | Record the secrets found, or not, whatever the run (by default a dev run, a demo, a rogue run or a custom episode records none; see Secrets). Use with its own `XDG_CONFIG_HOME` |
| `TYR3D_TEST_KEYS=<frame>:<key>[,<ms>:<key>...]` | Press a key (an SDL scancode name: `P`, `Escape`, `Return`, `Down`...; `MouseLeft`, `MouseRight`, `MouseMiddle`; `<key>*<ms>` holds it (a modifier, `Left Shift`, `Left Ctrl`..., in SDL's modifier state too, so `Left Shift*3000,400:G` is Shift+G); `MouseTo<x>x<y>` moves the game's pointer to that window point, where the mouse buttons then click, without moving the system's; `WheelUp`, `WheelDown` turn the mouse wheel a notch; `Joy<key>` presses the key as the joystick's, as its menu input does, so the key hints show the joystick's; `Type<text>` types the text, as a name or a code at the title) when that frame shows, then each next one so many milliseconds after the one before; any length |
| `TYR3D_DUMP_2D=1` | With `TYR3D_SHOTS`: beside each dumped frame the game's own 2D picture of the same tick, `frame_<n>_2d.bmp` (`tools/two_views.py`) |
| `TYR3D_DUMP_FROM=<frame>` | With `TYR3D_DUMP_DIR`: dump from that frame on |
| `TYR3D_SHOTS=<frame>,<frame>...` | With `TYR3D_DUMP_DIR`: dump only those frames of the level (up to 64) and leave after the last; the level runs unseen but for the 90 ticks before each, so one run gives all of a level's pictures (`tools/shot.py`) |
| `TYR3D_DEBUG=pick` | The debug flight's level list first, instead of the intro and title screen |
| `TYR3D_SHOT_CLOCKS=<clock>,<clock>...` | As `TYR3D_SHOTS`, the moments given by the level's clock, rising; a line `shot: tick <n> for clock <c>` tells each one's frame |
| `TYR3D_DEBUG=1`, `TYR3D_DEBUG_SEEK=<tick>` | With `TYR3D_START`: a debug flight (see above), starting that many ticks in |
| `TYR3D_DEBUG_KEYS=1` | The debug keys (F9 invincible, `-` / `=` speed) on for the run even if Setup → Debug Keys is off (see above) |
| `TYR3D_DEV=1` | The developer's switch: Setup shows Debug Flight and Debug Keys |
| `TYR3D_FONTS=0` | The game's texts in its pixel fonts, not in Oxanium, over the 3D view |
| `TYR3D_ERASE=0` | The maps' clean ground is left out: the objects, wrecks and palms painted into the map stay in the ground under their models, and no stand-ins are drawn |
| `TYR3D_RAIL_FROM=<tick>` | A level flown on the rail starts at that tick of its flight (70 a second), the waves before it skipped (the boss at 7980, the checkpoint at 3920) |
| `TYR3D_RAIL_DUMP=<dir>` | A level flown on the rail (`rail.c`): each chunk of its ground's texture as it is made, `chunk_<k>.bmp` |
| `TYR3D_LOG_OBJECTS=1` | With frame dumps, print every 3D object of each dumped frame: its model, its look (sheet and sprite), where on the screen, its layer, the events that made it (time and link), whether it is a stand-in, its key and its box in the picture (thousandths of the window). With a number over 1 also every so many of the ticks a level runs unseen (`TYR3D_SHOTS`, with `TYR3D_TURBO=32`: a level in under a minute), to find when it shows a model |
| `TYR3D_LOG_STANDINS=1` | Every 30th frame, print the stand-ins shown on the screen (their look, placeholder or own model, where on the screen and on the map, as the `.std` has it, and the nearest enemy) and how many are covered by their enemies (with frame dumps, `dump:` lines say which 3D frame a dump is) |
| `TYR3D_DARK_LIGHTING=0` | Spotlight levels show the game's lit cone as an overlay, instead of being dark and lit by the ship's lamp |
| `TYR3D_RC=off\|low\|high` | The radiance cascades: light of what glows spreads over the playfield (default low, with Effects) |
| `TYR3D_VOLUMES=off\|analytic\|low\|medium\|high` | The lit volumes (the renderer's, since 0.27 here; default medium, with Effects): the clouds of backgrounds 2 and 3 as fog the sun lights and the models shadow, shaped by their canvases, and the fire and smoke of big explosions, which glow and then smoke on for about two seconds (`render_gpu_volumes.c`) |
| `TYR3D_LOG_VOLUMES=1` | Print what the volumes drew now and then (quality, grid, volumes drawn, CPU) |
| `TYR3D_VOLUMES_HISTORY=1` | With frame dumps, the volumes keep their history (the sun's light through them settling over frames) as in play; without it each dumped run's volumes start afresh every frame, so its pictures repeat |
| `TYR3D_RC_INTENSITY=<0-2>` | How much light they add (default 1) |
| `TYR3D_LOG_RC=1` | Print the radiance cascades' state now and then |
| `TYR3D_GLOW_LIGHTS=0` | Shots and other glows don't light their surroundings (the game's hit sparks never do: `L3DGlow.light`; where many are close together each is drawn dimmer, `varz.c` `superpixel_share`) |
| `TYR3D_LIGHT_CEILING=<luminance>` | The point lights' ceiling (default 1.0, 0 none): the light the explosions and glows add to a surface eases out towards the room it has left under this luminance (at least a fifth of it), so dark ground still flashes bright while pale ice or snow under a stream of shots doesn't burn white (`BTBHGPUSceneLighting.point_light_ceiling`) |
| `TYR3D_FLAME=<share>` | How much of a flame model's glowing materials is added to what is behind it, which they cover in part (`FLAME_COVER`: added alone, a fireball over white clouds was a pale spot) (`models.cfg` `model ... flame`; default 0.25, 0 draws them opaque as other models) |
| `TYR3D_POINT_LIGHTS=<n>` | At most n point lights in a frame (default 12, 0-32): the explosions' and the glows' lights, the most important first, lights close together merged into one (`render_gpu.c` `add_explosion_lights`); every lit pixel adds up every light, so their number is the cost |
| `TYR3D_LOG_LIGHTS=1` | Print the point lights of each frame |
| `TYR3D_LOG_BOSS=1` | Print the boss bar's armor each time it changes, and where the boss's pieces are |
| `TYR3D_LOG_EVENTS=1` | Print each of the level's events as the clock reaches it (its number, time, type and data) |
| `TYR3D_LOG_JUMPS=1` | Print the level clock's jumps (loops, timers, mid-level bosses), scroll speed changes, warp orbs and data cubes picked up |
| `TYR3D_TEST_EXPLOSION=<x>,<y>,<every>` | A large explosion at this screen point every so many frames, to look at the particles. (A chain of blasts stays fire, not a white patch over the floor: the fire covers what is behind it rather than adds to it, flashes and rings are dimmer beside others, `particles3d.c` `beside_others`, and lights close together give no more than `BLAST_LIGHT_MAX` in all) |
| `TYR3D_TEST_PICKUP=<every>` | An item's pickup flash at the ship every so many frames, and a coin's value over it (250 and 1k in turn), to look at them |
| `TYR3D_TEST_WARP=<frame>` | The level ends at that frame as its last event ends it (the ship warping away) |
| `TYR3D_TEST_WRECK=<every>` | The player's ship's wreck flung apart (with a large explosion) mid-screen every so many frames |
| `TYR3D_WEAPONS=<front>,<rear>[,<power>]` | With `TYR3D_START`: the weapons, ids as in the shop's weapon ports, and their power (1-11) |
| `TYR3D_SIDEKICKS=<left>,<right>` | With `TYR3D_START`: the sidekicks, numbered as in the shop (the catalogue lists them) |
| `TYR3D_SPECIAL=<n>`, `TYR3D_BOMBS=<n>`, `TYR3D_ARMOR=<n>` | With `TYR3D_START`: a special weapon (its id in the item data), super bombs at each level's start (0-10), the ship's armor at each level's start (1-28; under 6 the low-armor warning) |
| `TYR3D_WINDOWED=1` | Run in a window in the corner of the screen without taking the focus, and keep playing without it (`tools/capture_run.sh` sets it) |
| `TYR3D_EXPORT_MUSIC=<dir>` | Export every song as a MIDI file (with the General MIDI instruments the composer set for MIDI devices, the drums on the drum channel), and the instruments they use (`instruments.json`, with each one's raw MIDI bytes: program, dum1, dum2) |
| `TYR3D_EXTRACT=<dir>` | Export the sprite sheets and the enemy catalogue (see `tools/catalog_html.py`) |
| `TYR3D_EXPORT_PICTURES=<dir>` | Export the game's pictures as PNGs, each in its palette, to be drawn anew: the 14 full-screen pictures of `tyrian.pic` (menus, title, HUD panels, logos, story pictures), `tshp2.pcx`, the data cubes' faces and the ending's animation frame by frame; `README.txt` in it says where each shows (e.g. `export/legacy`) |
| `TYR3D_BACKGROUNDS=<digits>` | Draw tiles only for these background maps, e.g. `13` (for checking; default all) |
| `TYR3D_HD_TILES=0` | Leave out the HD tiles (`data/hd/tiles`, `tools/tiles_hd.py`): the maps' tiles at their size |
| `TYR3D_DEBUG_TILES=1` | Tint the map tiles by background: background 2 magenta, background 3 cyan (for checking which map a tile belongs to) |
| `TYR3D_LIGHTING=<sun>,<sky>` | Override the models' light: the sun's energy and the share of the sky's light (for tuning; defaults 4, 0.3) |
| `TYR3D_SHADOWS=0`, `TYR3D_EFFECTS=0` | No shadows, no particles and glows (override the 3D settings) |
| `TYR3D_SHADOW_SOFTNESS=<n>` | The sun's apparent size for the shadows' penumbrae (default 1; 0 sharp, only the hardware's 2x2 filtering; for tuning) |
| `TYR3D_SSAO=0\|1` | The ambient occlusion off or on for the run (default: the setting, 3D → Ambient Occlusion, `ssao` in `[tyrian3d]`) |
| `TYR3D_OUTLINES=<light>,<edge>,<shots>` | How wide the light line and the dark edge round the ship and the dark edge round the enemies' shots are, in pixels of a 1080-line window (default 1.5,2.2,3; 0,0,0: none) |
| `TYR3D_GRADE=0\|1` | 0: a glaring ground's colours as they are in the palette (default: calmed, `grade_ground`); 1: also prints how strong each map's colours are |
| `TYR3D_SHAKE=0\|1\|2` | The view's shaking off or on for the run, or 2: as hard as it goes all the time (default: the setting, 3D → Screen Shake, `shake` in `[tyrian3d]`) |
| `TYR3D_SSAO_TUNE=<radius>,<intensity>,<power>,<bias>` | Tune the ambient occlusion (defaults 14, 3.5, 1, 0.05; the radius and the bias in game pixels: how far round a point it looks for what hides it, how far over a surface a point must stand to count) |
| `TYR3D_SSAO_DEBUG=1\|2` | 1: the scene shows the ambient occlusion alone, in grey (the see-through surfaces still drawn over it); 2: every other scene is drawn without it, to see before and after in one run (Destruct and the jukebox don't repeat frame for frame) |
| `TYR3D_LOG_SIDES=1` | Print how many rows of each map were cut at its edge and go on mirrored (`close_edges`) |
| `TYR3D_SIDES=mirror` | Continue the background maps beyond their sides mirrored, as before the generated columns |
| `TYR3D_WINDOW_SIZE=<w>x<h>` | With `TYR3D_WINDOWED`: the window's size, for checking other aspect ratios |
| `TYR3D_GLINTS=<scale>,<strength>,<sharpness>,<tilt>` | Tune the sun's glints on water (defaults 1, 0.5, 140, 3) |
| `TYR3D_SMOOTH=0` | Show each of the game's frames once, as it renders them (no frames between ticks); `2`: with frames between them as until 2026-12-25 |
| `TYR3D_PREPASS=0` | Without the depth prepass of the opaque surfaces, to compare |
| `TYR3D_AHEAD_STEPS=<n>` | With dumps: n frames for each tick, evenly between it and the next, whatever the time, to check that nothing jumps (in STARFALL too, between it and the one before) |
| `TYR3D_DUMP_AHEAD=1` | Frame dumps include the frames shown between ticks |
| `TYR3D_SOFTWARE_POINTER=1` | Draw the mouse pointer into the screen as the original does, instead of the system pointer |
| `TYR3D_HUD=modern\|classic` | The HUD over the playfield, or the original panel beside it |
| `TYR3D_MENUS=modern\|classic` | The menus in the modern UI's style, or the original screens (as Graphics > Menus) |
| `TYR3D_SCREENS=fill\|integer` | With the modern UI: the old 320x200 screens fill the window (cut to its shape; on ultrawide its 16:9 middle over a blurred copy), or as Scaling Mode says |
| `TYR3D_UI_SCALE=<percent>` | The modern UI's and the HUD's size (50-200; the setting has 75-150) |
| `TYR3D_UI_GALLERY=1` | The title screen shows the modern UI's widgets (tabs, item cards, pickers, bars, keys) instead of its menu, to judge the style by |
| `TYR3D_MODEL_ICONS=0` | The modern UI's item icons as the sprites' pictures (the HD upscales), as before 2026-10-29, instead of the renders of the items' models (`assets/models/icons`), to compare (with `TYR3D_PROFILE` each render's texture prints as it is made: `model icon: <model> at <n> pixels, its texture made in <ms> ms`, what it took the main thread) |
| `TYR3D_RENDER_ICONS=<dir>` | Once the modern store shows the ship, render the icon of every model an item's icon shows into `<dir>/<model>.png` (`render_gpu.c` `rgpu_render_icons`; `assets/models/icons` is what the UI reads; see Models), printing every item and what its icon shows (`icons: <ship\|gun\|shield\|generator\|sidekick\|special\|data cube> <id> <name>: <model or "its sprite">`), then `icons: <model>: <w>x<h> of a <n> square, written` for each render and how many |
| `TYR3D_AUTOFIRE=off\|on\|smart` | Autofire for the run (default: the setting, 3D → Autofire); with `TYR3D_AUTOPILOT=nofire` the guns' own fire is Autofire's alone |
| `TYR3D_SPECIAL_AUTO=0\|1` | The special weapon a press each, or again whenever it is ready while fire is held, for the run (default: the setting, 3D → Specials) |
| `TYR3D_SIDEKICK_FIRE=hold\|charged\|rapid` | How the charging sidekicks with endless ammo fire for the run (default: the setting, 3D → Sidekicks) |
| `TYR3D_MOUSE=direct\|original` | The ship goes where the (hidden) pointer is, which moves as on the desktop (default), or the original's mouse control (a speed, with momentum) |
| `TYR3D_RENDER_SCALE=<0.25..1>` | Render the 3D scene at this scale of the window's pixels, over the Quality page's Render Resolution |
| `TYR3D_UPSCALE=fsr1\|fsr3\|lanczos` | The upscaler, over the Quality page's |
| `TYR3D_TILES_ONLY=1` | Leave out the background layers the game drew, so only the map's tiles show the backgrounds (to compare them) |
| `TYR3D_LAYER_PARALLAX=1` | Show the layers' planes unscaled (positions on different layers no longer line up as in the game) |
| `TYR3D_LOG_SPAWNS=1` | Print each enemy an event makes, and whether the 3D view showed it coming; and where the 3D view first shows an event's enemy coming (`coming:` lines: one shown and never made vanishes where it would have been) |
| `TYR3D_LOG_SPRITES=1` | Print what the 3D view draws from sprites (an HD volume from the 4x sheets, the sprite's own volume, a flat shot, or the flat sprite) rather than as a model, to find what still lacks a model (`devtools.c` `dev_log_sprites_frame`, every captured frame; the store's weapon simulator too): each look once, as it is first drawn so, `sprites: look <kind> sheet <sheet> sprite <frame> first <first sprite> <1x1\|2x2> <volume\|flat\|sprite> layer <layer> at <x>,<y> episode <n> level <name> clock <tick> -> <a model of the same thing, or "no model">` (kinds by the objects' keys: enemy, item (coins and power-ups sheets), coming (shown before it is made), shot, enemyshot, departed (flown off the screen's top), player, sidekick, store; sheets as `models.cfg` names them; `sprite`: an enemy in sight that left no 3D object three frames running; blank sprites left out; the model near: its own sprite or shot line, which the path that drew it went without, or a sprite or frame line of another frame of its animation), and for each level as it ends and for the run, how many objects were drawn either way (`sprites: level <episode>:<name>: ...`, `sprites: run total: ...`). Shots without a model are flat volumes, as the levels draw them; since 2026-10-30 every shot sprite the game draws has a model (`models.cfg`'s shot lines), so a shot in this log is a new or a missed one. It also reports the game's own drawing over the playfield, the overlay layer the 3D view shows flat at the screen's size (texts, bars, brightened bands): `sprites: overlay <pixels> px at <x0>,<y0>-<x1>,<y1> episode <n> level <name> clock <tick> frame <presented frame>` at most once a second while it shows, and `overlay in <n> frames` in the level's and the run's totals (a sweep of the 83 levels of episodes 1-6 on 2026-10-30: none) |
| `TYR3D_LOG_MOVES=1` | Print every enemy each tick (clock, slot, enemy, place, speed and what carries it, steering, link): `tools/gbc/moves.py` sets episode 7's paths against the GBC's |
| `TYR3D_LOG_BALANCE=1` | Print what a level costs and gives the player, a `balance: <what> <value> clock <tick>` line each (`devtools.c` `dev_balance`): an enemy that comes (`spawn`, its type), one killed or rammed (`kill`, `rammed`: its slot), an enemy shot fired (`shot`), the damage that hits the ship (`damage`, in god mode too; right after what dealt it: `hit`, an enemy shot, or `bump`, a collision, the enemy's type), an item an enemy leaves (`drop`, or `droplost` with no free slot for it: its value) and one picked up (`pickup`), what each of the player's shots takes off an enemy (`dealt`), to set a level against another (episode 7's against their originals); and every few ticks a `pace: tick <n> clock <n> foes <n> walls <n> items <n> shots <n> boss <0/1> kinds <n> sky <n> ground <n> top <n> armor <n> moved <n> movers <n> behind <n> near <n> cells <n> shotspeed <n> shotsnear <n> scroll <n>` line, what stands on the screen, how it moves and how near it comes (`tools/pacing.py`, `tools/parameters.py`); `cash` as the player's money changes |
| `TYR3D_LOG_SLOTS=1` | Print each enemy an event couldn't make because its layer's slots were all taken |
| `TYR3D_AA=<0..3>` | Anti-aliasing over the Quality page's: 0 off, 1 SMAA low, 2 SMAA high, 3 FXAA |
| `TYR3D_LOG_CLOUDS=1` | Print which tiles of backgrounds 2 and 3 are shown as cloud puffs, and each cloud canvas's height and the ground under it |
| `TYR3D_TERRAIN=0` | Leave out the terrain from assets (the ground flat or with per-tile relief, backgrounds 2 and 3 flat) |
| `TYR3D_VEGETATION=0` | Leave out the vegetation (palms, trees and grass from `assets/terrain/<map>.veg`) |
| `TYR3D_VIEWER_FIRST=<n>` | Model viewer (`TYR3D_VIEWER=enemies`): start at the n-th sprite rule of `models.cfg` |
| `TYR3D_LOG_CRASH=1` | On a crash, print the call stack (Windows, `crashlog.c`; needs the exe's .pdb beside it) |
| `TYR3D_GENERATOR=<n>` | With `TYR3D_START`: the generator, its id as in the shop (1-7) |
| `TYR3D_PROBE_HITS=1`, `old` | Try every enemy from the tick its middle shows in the window with a shot that does nothing until it is hit, and print a `reach:` line for each (`old`: as before coming enemies could be hit), and each second of a boss's bar how much of the boss the maps drawn over it hide (`cover:`) and how much of the time a shot from below could hurt it (`open:`), and each enemy taken off above the screen while still coming down (`lost:`); for `tools/reach.py` and `tools/bosses.py` |
| `TYR3D_HOLD_FIRE=<clock>` | The autopilot fires no more from that clock of the level (a boss reached, then only looked at) |
| `TYR3D_JUMP=<clock>` | With `TYR3D_START`: the level goes on from that clock (for a level of fights of their own, the HOARDs: `tools/bosses.py`) |
| `TYR3D_PROBE_SHOTS=<k>/<n>` | Fire every weapon there is once in a level emptied of enemies (the k-th of n parts of them) and print how far up its topmost shot came (`shots:`); for `tools/reach.py weapons` |
| `TYR3D_VIEWER_COUNT=<n>` | Model viewer: at most n pairs a page (16 stand clear of one another), each with its sprite rule's number under it and without the HUD; the viewer prints what stands where (`viewer: <i> rule <r> sheet <c> sprite <n> model <name> at <x> <y> cell <w> <h>`) and where the next page starts (`viewer: next <rule>`), for `tools/critic.py`. An enemy is shown at one animation frame with that frame's own model, and its rule's glow where and in the colour the game draws it |
| `TYR3D_HD=0` | Leave out the HD volumes (the generated models from the 4x upscaled sheets) |
| `TYR3D_FILTER=0` | Show the maps' tiles and the layers as sharp pixels instead of smoothly filtered |
| `TYR3D_DEBUG_TERRAIN=1` | Print each frame which backgrounds can be terrain and why not (blended, filtered, composed) |
| `TYR3D_LOG_GROUND_MODE=1` | Print how the ground is drawn whenever that changes: as terrain (its map, heights and holes), in relief by tiles, or flat and why (stars, a filter) |
| `TYR3D_TURBO=<factor>` | Run the game that many times faster, showing only every so many ticks (for collecting data over whole levels) |
| `TYR3D_SKIP_TO=<tick>` | The level runs unseen until that tick of it, then shows every tick (whatever `TYR3D_TURBO` says): a moment late in a level in seconds. The unseen ticks count as frames, so the dumps' and `TYR3D_EXIT_AFTER`'s numbers stay those of the whole run |
| `TYR3D_LOG_GROUND=1` | Print where ground enemies stand or move on the background maps (`ground:` lines: also their sheet and first sprite, where on the screen, the 3D frame, and the object each is a piece of) and what their models cover round them (`groundmodel:`), for `tools/terrain/make_terrain.py` (`tools/terrain/ground_log.sh`); the top enemies riding background 3 as `riding:` lines on its map (for `make_cleanground.py`'s upper maps: `cleanground.json` `upper_maps`, whose `.std` stand-ins the game draws among the top enemies) |
| `TYR3D_LOG_CLIP=1` | Every 10th frame, print each enemy model that raised ground or a background hides in part, or that shows where the game hides it, by more than 2 pixels: its model's triangles as drawn, rasterized as the camera sees them, each point that shows checked on its way to the camera (`render_gpu.c` `log_clipping`): `clip: <kind> frame <3D frame> layer <layer> sheet <sheet> sprite <first sprite> model <name> at <x>,<y> depth <pixels> of <its height> area <percent> inside <percent> screen <x>,<y>` (depth in the model's game pixels; area: the share of what shows of the model affected that deep; inside: of that, where the model is in the terrain or solid rather than behind raised ground in front of it; screen: its middle in the window, 0-1, and with frame dumps `dump:` lines say which 3D frame a dump is). Kinds: `terrain` (the ground's terrain), `bg2-solid`, `bg3-solid` (backgrounds 2 and 3 as solids, but not over what their draw group puts under them), `ground` (background 1 drawn flat), `bg2-plane`, `bg3-plane` (backgrounds 2 and 3 drawn flat hiding a model the game draws over them), `bg2-over`, `bg3-over` (a model showing above one of them where the game draws it over the enemy), `float` (a ground enemy on raised or covered ground: its lowest points seen stand higher above the ground drawn under them than they would above a flat ground; leaning, its lowest points above its leaning base, the lean counted in its lift, and what moves over the ground higher where it clears a ridge; depth is how much higher, area the share of those points, and a `gap <pixels>` at the end how far above the ground the worst one is). With frame dumps every dumped frame is checked too. Sheet and sprite as in `models.cfg`'s `sprite` lines; `TYR3D_LOG_CLIP=2` adds where the deepest point is, the lift the model got, the ground drawn under its middle, the terrain stored at its position and its lean (degrees across x and z) |
| `TYR3D_RELIEF=<height>` | Per-tile relief of the ground where a map has no terrain asset (default 8, 0 off) |
| `TYR3D_DEBUG_WATER=1` | Tint the procedural water red (to see where it is) |
| `TYR3D_EXPLOSION_LIGHTS=0` | Leave out the explosions' lights |
| `TYR3D_TEST_LIGHT=<x>,<y>,<height>,<radius>,<energy>` | Add a point light at a game position (to check the lighting) |
| `TYR3D_BLOOM=<intensity>,<threshold>,<knee>,<radius>` | Tune the bloom (defaults 0.35, 1.25, 0.2, 1.2; intensity 0 turns it off) |
| `TYR3D_SUN=<x>,<y>,<z>` | Override the direction the sun's light travels (for tuning; default 0.6,-1,0.6: from the top left of the screen) |
| `TYR3D_VIEWER=ships` | Model viewer: each ship's 3D look beside its sprite (see `src/viewer.h`), with `TYR3D_VIEWER_YAW`, `_ROLL`, `_SPIN`; `sidekicks` shows the sidekicks |

## How it works

- **SDL3 port.** OpenTyrian2000 was moved from SDL2 to SDL3, which SDL_GPU requires.
- **Layer capture** (`src/layer3d.c`). The main loop marks where each draw phase starts:
  background 1, ground enemies, background 2, sky enemies, background 3, player and shots,
  explosions, and so on. At the end of each phase the screen is diffed against a snapshot, and
  the pixels that changed become that phase's layer. Each layer is captured before later phases
  cover it, so it is complete. Filter effects (water, blur, darkening) write their changes back
  into the layer that owns each pixel. The level's colour filter is applied per layer, as a
  palette remap.
- **Levels flown on the rail** (`src/rail.c`, `rail.h`; the script's `]r[` before a level's `]L` line; episode 6's
  STARFALL: `story.py` `rail`, `build.py`). A game of its own in 3D, as Star Fox 64 flies, with no 2D view: the level
  is loaded as ever (its maps, their HD tiles, terrain and plants), then flown instead of played. The ship goes on a
  rail into the window, low over the ground seen from behind it, the camera following it softly and leaning into the
  rail's turns; it moves across the window and up and down (the keys, a joystick, the mouse: moving it moves where the
  ship goes, as far as the mouse moves, the ship flying there at its own pace without going past), fires twin lasers along
  its nose (their power the front gun's, 1-11, raised by blue capsules; one laser below 3, blue from 6), and with a
  rear gun homing missiles as well; the sidekick keys brake and boost (the boost gauge), the mode key drops a bomb (two,
  three with a special: everything near ahead goes), a double tap left or right rolls it (shots glance off). Fire held
  past `CHARGE_TICKS` (the lasers going on) glows at the nose and the reticle locks on the enemy (or the boss) it passes
  over, ringed red; let go, the charge goes as a ball of green light homing at it and bursting on the first thing it
  meets, hurting all within `BLAST` (several down at once: a hit more for each past the first). The
  ground: background 1's map with its generated columns and, PLATEAU higher where it has tiles, background 3's (HARVEST's
  meadows over its machinery, mirrored from its own columns), each with its terrain's relief, built in chunks along the
  flight (40 rows, its HD tiles at two texels a pixel, mipmapped) a few rows a tick; the maps go on mirrored end to
  end as long as the flight goes, and beside it. Its plants are the 3D view's (nearest first, grass only near), shaded
  as the 3D view's terrain is (unlit, the sun baked into its vertices), soft shadows under what flies; haze walls across
  the flight, the horizon's colour, veil the far ground into a sky wall's gradient, thicker and thicker with the
  distance (light near, all but hiding by the time the ground's sides, `RAIL_GROUND_X`, and its far end come in view),
  and beyond the ground's sides a floor of the haze's colour goes on, so the map's edges don't show. The level is a list of waves by the flight's tick (70 a
  second, whatever the display's pace; `WAVES`): fighters in Vs at the ship, across ahead of it, up from behind it and
  round, standing ahead strafing, diving from high; turrets and domes in the meadows; mines; rings that restore the
  shield and the armor, capsules, bombs, cash, some left by a formation's last fighter (a whole formation down: +500).
  Two sets of steel arches stand across the rail (`ARCH_SETS`; the model `rail_arch`, `tools/modelkit/make_rail_arch.py`),
  one after another and each a little to one side: through one, +100; through every one of a set, +1000 and a bomb;
  into one's stone, hurt and thrown off. Then the boss, SAVARA's big red jet built from its seven pieces as SAVARA's events place them: up from behind over the
  ship, round at it, firing fans, launching fighters, and at half its armor charging. The HUD (`ui.c`
  `build_rail_hud`): score and hits, shield, armor, boost, the lasers' power, bombs, the boss's armor, a line in the
  middle; Esc, P or the pad's Start opens the options, as in every level (until 2026-12-24 its own pause had no way back). Halfway (`CHECKPOINT_TICK`) and before the boss a checkpoint: a ship
  lost after it flies on from there, whole, the enemies gone, the cash and the rest as they were there; low on armor,
  a warning and smoke from the ship. It ends as the level would: through, the cash it earned the player's with 25 a hit,
  its enemies' share the results'; lost before the checkpoint, as a ship lost in a level. Plan and what is left
  (radio voices, other stretches): `docs/plans/2026-11-04-starfox.md`.
- **Background maps** (`src/background3d.c`). The game draws only the background tiles that fit
  on its screen; the tilted camera sees much more. So the 3D view draws the three background maps
  itself, as tiles on each background's plane, for the whole area the camera sees (up to 640
  pixels ahead, then fading out). Each time the game draws a background its scroll state is
  recorded, so the tiles line up with the game's own drawing, and scrolling further up follows
  the map's wrap points. Beside the map, 16 columns on each side are generated from the map's
  own tiles by wave function collapse (`src/wfc.c`): which tile may stand next to which is
  learned from the map, and the columns next to it must fit its edge. Which of the fitting tiles
  each cell gets follows a guide, so that the map's large features go on beyond its edge rather
  than stop there: the map mirrored at the edge, sheared along the slant of what meets the edge
  (a river or a cliff that leaves the map at a slant goes on straight instead of turning back),
  warped by smooth noise the more the further out (no mirror image), each tile weighed by how
  often the map uses it and how much it looks like the guide's tile there (colours averaged over
  4 x 4 pixel blocks, mirrored where the guide is). So water stays water and land land, shores
  and plateaus close beyond the edge, and the map's rare pieces (pipes, buildings) turn up only
  where the edge leaves no other choice. The columns are solved in bands of 24 rows, each a few
  rows further than it keeps so that the next goes on from it, and the solver undoes choices that
  lead to a contradiction, so no band breaks off from the one above or from the map (until
  2026-11-04, `SIDE_CACHE_VERSION` 5, the tiles were weighed by their use alone: grid-like crests,
  water and islands stopping short at the edge, bands cut off straight). They are made ahead of
  time for every level (`tools/precompute_sides.sh`, into `assets/sides`); a map without them
  gets them when it loads, kept in `tyrian3d-sides` in the user's directory. Where nothing in the map can follow its
  edge, or the map's own outermost column is empty beside a piece that goes on, the piece ended in a wall straight as a
  ruler; there it goes on mirrored as far as its outline closes, and what was generated in its way goes, as do pieces cut so themselves (`close_edges`,
  at every load, not in the kept files; `TYR3D_LOG_SIDES=1` counts the rows). Further out the
  map continues mirrored; everything beyond the map slowly darkens. `TYR3D_SIDES=mirror`
  mirrors only, for comparison. The terrain covers the generated columns too, so new sides want
  the terrain, clean ground and vegetation made again (`make_terrain.py`'s classes are frozen
  in `tools/terrain/centroids.json`, so the heights stay with their surfaces).
  Inside the playfield the captured layer is drawn over the tiles. Backgrounds that the game
  filters (lava, water, ice) cannot be tiles, since the filters blur and waver across tile edges:
  they are composed on the CPU for the area the camera sees and run through the game's own
  filter code, with the waver aligned to the game's screen.
- **Deep space** (`render_gpu.c` `add_deep_star_batch`, `add_nebula_batch`). While the game's starfield
  is on, more stars lie in layers far below the ground and scroll with the game's stars, the deeper
  ones slower; deeper still, a few patches of faint glowing gas (a nebula in two hues of the level's
  own) drift by, and deepest a planet (`add_planet_batch`: one of nine, a gas giant in three colours or with
  rings, a green world, an arid one, a cratered moon, a cracked ice world, a black one whose cracks glow; its axis
  along the screen, turning slowly, sunlit with its shading baked into its mesh, a halo of atmosphere round it)
  drifts by, both by the level's map, name and episode (`space_seed`; `TYR3D_PLANET` picks one), at a tenth of the
  stars' pace, coming round again after a long while; now and then a shooting star streaks across deep space
  (`add_meteor_batch`: a bright head and a fading tail, under a second, at uneven times). No shadow falls so deep, and smoke there thins out pale
  (dark, it showed as soot over the nebula and the planet). Both show through what background 1 leaves empty, and only
  with the Effects setting. A map that shows nothing (no tile, or only tiles of colour 0) is neither
  drawn as tiles nor makes the backgrounds under it composed, even if the game blends it (episode 6's
  GRAVITRON: its empty, blended background 2 had background 1 composed, opaque, hiding the deep space).
- **Weather** (`render_gpu.c` `add_weather_batch`; `assets/models/terrain.cfg` "weather <snow|embers|pollen|sand|leaves|bubbles> <level>").
  Over the ice planets (CAMANIS, ICE EXIT, ICESECRET, DEEP ICE, GLACIER, Camanis 2) snow falls and drifts
  down the screen at every depth between the ground and the camera, so the air itself shows depth; over the
  lava (LAVA RUN, LAVA EXIT, CORE, THE CORE, CRUSTGATE, MINERS, the GBC's LAVA I and II) embers rise from
  the ground, flickering and fading as they climb; over the meadows and jungles (TORM, BOTANY A and B,
  the GBC's JUNGLE and JUNGLE II) pollen floats low and glints; over the deserts (DESERTRUN, SURFACE, DIG SITE, the GBC's
  DESERT and OASIS) sand blows in pale streaks low over the ground; over WINDY autumn leaves are blown along,
  fluttering; in CORAL and REEF (under the sea: CORAL's eels and submarines; their floor is the painted one, not water, the user
  2026-12-23) bubbles rise from the floor, wobbling; in open space (the starfield on) faint dust streams by
  at every depth as the ship flies on. Five bands of heights, each spread over what the camera sees there;
  Effects only.
- **Gulls** (`render_gpu.c` `add_bird_batch`; `assets/models/terrain.cfg` "birds <level>"): over the sea levels
  (SAVARA) a few flocks of gulls fly in a loose V each, their own heading and height,
  beating their wings and gliding by turns, their shadows on the water; Effects only.
- **Overscan.** Sprites can be seen above the original top edge, so in 3D mode the game also draws
  enemies into 64 extra rows above the screen. A shot the game drops as it leaves the screen's top flies on in the 3D
  view (`layer3d.c` `l3d_shot_departed`) as it was drawn: its model, a missile with its smoke, or its sprite's volume
  (2026-10-29; until then always the sprite's volume, so a missile turned flat at the screen's top edge).
- **Rendering** (`src/render_gpu.c`). Layers become textured planes at increasing heights, each
  scaled about the point below the camera so that a position on any layer is seen where the game
  draws it (a turret's shots and explosion stay on the turret); objects scale with their plane. What
  stands on the ground stands on it as drawn (`render_gpu.c` `stand_lift`: the terrain's relief under it in
  the world, on the edge of its footprint the camera sees), and on terrain leans with it, by pitch and roll
  of at most 12 degrees, following it smoothly as the map scrolls (`compute_object_lifts`, `lean_matrix`;
  what leans is moved along the camera's rays so it is still seen where the game draws it): a thing alone
  by the plane of the ground under its footprint, where that ground is one; the pieces of one enemy, made
  together by the level's events, on one plane, leaning as best fits the ground under them, at their lifts'
  mean but none deeper in the ground than half its height. What moves over the ground (`moves_over_ground`:
  TORM's scarabs) crosses ridges and cliffs that would cut through it, so it stands higher by as much as clears them,
  rising quickly as it comes to them and settling slowly past them (`ground_over`, `clear_toward`).
- **Draw groups** (`render_gpu_terrain.c`, "Draw groups"; since 2026-12-21). Most of the order in which the game draws
  its maps and enemies comes from the heights they stand at, but not round solids (backgrounds 2 and 3 as rock), which
  scroll at their own speed over the ground's terrain (TYRIAN's stone platforms three times as fast) and over enemies
  taller than they are. So everything belongs to a group (`draw_group`), each drawn wholly under the next, and by depth
  within itself: 1 the ground, its plants and what stands on it; 2 the solids, the tops of background 3's over those of
  background 2's, their walls by depth; 3 what flies. Where the game draws a solid over what flies (`over_solid`: over the
  player, and background 3 in its usual place, after the sky enemies), what it draws before it passes under its top, as in 2D:
  until 2026-12-23 sky enemies flew in full view over TYRIAN's and SAVARA's platforms, looking like targets where the 2D view
  covers them. What the map paints of a wreck or a gun an enemy stands on goes with its map (`draw_standins`: DELICORE's floors
  cover the wrecks under them).
- **Order among what flies.** Enemies of one layer that overlap are drawn in the 2D view's order, a later one over an earlier
  one (`slot_lifts`: lifted over it, `SLOT_LIFT_MOST` pixels at most; LAVA II's comets fell behind the walls they fly in front
  of), and what the game draws before the player stays under the ship (JUNGLE's boss swallowed the ship and its shots).
  Over space the ground's enemies fly too (`over_nothing`: BONUS's needles went through the domes they fly over), and one that
  moves over the ground is lifted over what stands in its way in the same order (`ground_mover`: SAWBLADES's saws cut into the
  domes, a ball was hidden in the machine that threw it).
  The stencil keeps them apart: the solids' covers (their tops, and their walls down to the ground's plane) are drawn
  first, the topmost first, and mark their pixels, where nothing of the groups under them is drawn (`set_draw_group`,
  `add_solid_covers`, `add_over_solid_marks`). An enemy wholly under a solid isn't drawn at all (`hide_in_solids`), nor
  are the plants there (`not_on_solids`, `under_solid`); a ground thing the game draws over a solid stands on it (`solids_under`:
  ROOST's arches, what is on DELICORE's floors and BONUS's decks: a background 2 drawn under the ground enemies is a solid
  too, `solid_height`; so is one over a flat map that is no terrain, cloud or water: TIME WAR's pillars). The solids are whole: until 2026-12-22 they were cut away round everything the ground enemies'
  models cover and along their tracks (`"clear": true` in `levels.json` still does it), which with the groups only left holes.
  The ice filter leaves a solid a solid (`b3d_filtered`: ICE EXIT's crystals); lava's and water's waver draw it flat.
  To put something in another group, change `draw_group`. The walls of the solids go on down into the
  ground as drawn (a wall, of a solid or a hole, is textured with its surface's pattern from a little way in, as deep as half
  its height, not its edge stretched down: `TERRAIN_WALL_INSET`). A solid under the ice filter lets light through: its walls
  are never darker than `ICE_DARKEST` (ICE EXIT's crystals had black rims), and what the filter lies over takes its hue: the
  enemies drawn before it (`L3D_ICE_FILTER`), and under any filter the ground's plants (`make_plant_meshes`). Beside a hole
  the row's texture goes on as the nearest ground's colour (`hole_fill`, `HOLE_FILL` pixels; the mesh ends where the hole
  begins): the walls took clear pixels from there and were cut through, BONUS's flying rocks and BOTANY's sea walls.
- **Layers over flat backgrounds and the camera.** The enemies of a layer the game draws after
  a background stand above that background's plane (`layer_base`; background 3 drawn under the sky enemies
  is the layer `bg3-low`, below them), and where that background is clouds above their puffs too (`render_gpu_clouds.c`
  `over_clouds`). A background 2 drawn under the ground's enemies can be clouds as well (SAVARA's big ones were taken for
  the sea's foam and not drawn, until 2026-12-23): they thin over the enemies the game draws on them. A solid a tile wide
  parts the clouds round it (`CLOUD_SMALL_SOLID_BLUR`: HOLES's pillars were swallowed). The camera is fitted so the playfield's bottom edge, at the player's height, fills the original
  playfield width; the projection is shifted onto the playfield's rectangle in the window, and
  the scene continues into the rest of the window. The HUD panel stands at the window's right
  edge, as tall as the window, and the playfield is as large as fits beside it (on 16:9 it fills
  the window's height); messages from the bar below the playfield are shown as text in the
  playfield. Two-player games have the same layout. The HUD and in-playfield text are drawn flat
  on top; the HUD panel at four times its resolution (Scale2x twice). If the panel's picture
  has been upscaled (`data/hd/hud_1p.png`, `hud_2p.png`, see HD resources below), that
  picture is drawn, and only the pixels the game changed on it (gauges, text) come from the game.
- **The modern UI** (`src/ui.c`). Sizes are virtual units, 1080 to the window's height times the
  UI scale, with a smallest size for text in the window's pixels; everything is placed in a 16:9
  safe area (the window, at most 16:9 wide, centred). Panels are octagons (cut corners) drawn as quads
  with a pixel-wide soft edge, the blurred picture under them as frosted glass; text from Oxanium's
  rasters; all of it through the overlay's quads (`rgpu_ui_*`), as the HUD. A menu keeps drawing the
  original screen and publishes what it shows (`ui_menu_publish`: items, selection, an open picker,
  where the original takes the mouse on each); while the screen still shows that (98 % of its pixels),
  `rgpu_present_ui` draws the screen's picture (its texts taken off) and the menu in the new style.
  The pointer's window position on a widget is handed to the menu as a point of the original's item
  (`mapWindowPointToScreen`), so the menu's own code takes the mouse as ever; the wheel is Up and
  Down. The old screens' fill: the screen magnified in whole steps into a target, then drawn smoothly
  (`sharp_steps`), the window round it a blurred copy (80x50, made again only when the picture
  changes). The game's displays on the playfield (score, lives, bombs, special, boss bar, timer) are
  a layer of their own (`L3D_HUD`), left out under the modern HUD.
  The store publishes what it shows each time it shows (`shop_publish` in `game_menu.c`: its menu, the
  parts' choices with costs, icons and stats, the weapon's power, the credits, where the original takes
  the mouse on each) and the 3D view draws its own layout over the picture blurred, with the ship's
  models or the weapon simulator's (its ship and shots over deep space of its own: stars drifting by in three
  layers and a faint nebula, `make_sim_space`, the pane a little larger than the original's box so the ship's
  model shows whole) drawn by the
  scene into the layout's pane (`rgpu_present_ui`). The items' icons are renders of each item's own 3D model where it has
  one (2026-10-29, the user: items were drawn from upscaled sprites while a model of them exists; `ui.h`
  `UIItem.icon_model`, from `game_menu.c` `shop_item_model`: the ship's model, a gun's or the generator's mount as the pad
  shows it (the new content's guns, ports 48-53, the sidekick whose picture they show: the Phoenix Cannon the Phoenix
  Device, ...), a sidekick's; `special_item_model`: a special's power-up; the data cube's pick-up; `ui.c` `build_card`: a
  title card's ship by its sprite): `assets/models/icons/<model>.png`, rendered by the game from the models
  (`TYR3D_RENDER_ICONS`, see Models), drawn by `render_gpu.c` `rgpu_ui_model_icon` at the size its well has in the window's
  pixels (resized from the 512-pixel render on a thread of their own, `model_icons.c`, Mitchell-Netravali; the texture made
  as it is ready, in a frame or two, and faded in), so they are sharp at every UI scale; colours multiplied by the alpha,
  so glass and glows lie over the well. The shields, the MegaMissile sidekick (blank sprites), the specials without a
  power-up model (all but Repulsor, Pearl Wind, Soul of Zinglon, Attractor, Ice Beam and Flare) and items without a
  render keep their pictures (`hd_icon`; `TYR3D_RENDER_ICONS` lists every item and what it shows). The
  scene draws one pass a frame (the pad's), so the icons are pictures, not live models; the item chosen turns on the pad.
  The simulator looks as a level does (2026-10-29, the user: the
  store's preview still used many old visuals; `video.c` `video_sim_*`, `render_gpu.c` `add_showcase_volumes`,
  `add_showcase_glows`, `add_showcase_particles`, `add_showcase_lights`): the shots without a model are their
  sprites with volume, flat, from the 4x sheets (they were the screen's pixels laid over the pane, cut at the
  original's box), every shot glows in its sprite's brightest colour and the strongest light the ship (point
  lights), the missiles leave their smoke (the particles are the simulator's while it shows), the ship's engines
  glow and flame, and its sidekicks show where the simulator fires their shots from (the original draws none),
  with their glows; its logic and what it fires are the original's (no targets: it has none). The ship's scene
  shows the ship's own model whatever is chosen, the one that flies (`video.c` `player_ship_model`; until 2026-12-23 the few
  ships the original had a large picture of stood in for all: the Nort Ship showed another; the user), the sidekicks' glows
  and the model's engines, and in the modern store,
  on the shields' page, the shield round the ship as a level shows it, as strong as the shield (`video.c`
  `showcase_glows`: the original's arc over its illustration, which the modern store's pad hasn't; the classic store
  keeps the arc). The classic store in the 3D view draws the same simulator over its box's picture. Screens that
  animate on their own while shown (ship
  specs, a level's end) are published with `hold` and shown so until released. The screens over a level
  are drawn over the 3D scene (`rgpu_present_3d_menu` with `modern`); their glass shows the scene copied
  once it is drawn and made smaller in halves by the canvas (`scene_blur`), again only when the scene
  changes. The HUD's panels fade by what is under them: the ship's box and the enemies' shots in the
  window (`hud_fade`); two players: both ships.
  The other screens publish the same way, each with its own data in `UIMenu`: the high scores
  (`UIScores`, `JE_highScoreScreen`, `JE_highScoreCheck`), story texts (`UIStory`: `JE_displayText`
  publishes before each frame `JE_outCharGlow` shows, with how far the original has revealed the text,
  over the picture as it was before the text, `story_begin`; the text is laid out again in paragraphs,
  each character keeping its place in the original's lines, so it shows as far as the original's),
  title cards (`UICard`, `card_publish`), load (`UIPaging` for the players' pages), the jukebox
  (`UIJukebox`, published every frame over its visuals: below), the instructions, the credits (`UICredits`:
  the lines where the original draws them) and the rogue run (`UIRogue`). Where the original takes no
  mouse (the high scores' and load's tabs, the jukebox's buttons and songs, the name question's
  buttons), the widgets are the UI's own: the pointer on one maps to the screen's point of nothing,
  and the screen's code takes a click on it with `ui_take_press` (modern only). The wheel moves
  Up/Down or Left/Right as the screen says (`UIMenu.wheel`). A screen that is over calls
  `ui_screen_done`, so the next screen can't match its picture. The key hints show the joystick's pad
  and buttons when the last key came from the joystick (`push_key` counts its keys:
  `joystick_last_input`).
- **The jukebox's visuals** (`src/musicviz.c`, `src/jukebox3d.c`). With the modern menus the jukebox shows a
  3D scene that plays with the music under its panel, instead of the original's starfield (Classic menus
  keep the original). The music is measured where it is made (`musicviz.h`): the audio callback hands over
  the mixed output (as heard: the music and the sound effects) into a ring, and after each of the player's
  updates the chip's state (`adlib_registers`): each channel's key, pitch, instrument (its General MIDI
  program, 128 and up a drum), the notes it has started (`lds_channel_notes`) and how loud it sounds (its
  operators' levels, key scaling and envelope, `midi_chip_channel_db`, then its release) — both kinds of
  music, the chip and MIDI through the SoundFont, play from the same chip writes. Nothing waits for a lock
  in the audio thread (a ring with an atomic count, a spinlock for two numbers). Each frame the main thread
  reads them where the output is heard now (about 2048 samples behind the newest, on by the clock since the
  last buffer): 2048-sample Hann windows every 512 samples, FFT, 48 bands from 30 Hz to 16 kHz (+4.5 dB an
  octave above 1 kHz), against a reference that follows the music's loudest of late (up in 0.35 s, down in
  14 s; the bands 46 dB below it to it, to the power 1.45), quick to rise and slower to fall, with falling peaks; onsets as the spectrum's rise (the lows
  twice); beats from the song's own kick and snare notes, else from the onsets. Silent test runs
  (SDL's dummy audio driver) measure the same.
  The scene (`jukebox3d_frame`) is boxes, bars, spheres, glows, rings and models that `render_gpu.c`
  draws over the whole window (`present_jukebox_scene`), bloom and all, the panel's glass showing it
  blurred (made again each frame); its middle higher while the panel shows (Space hides it). Between the
  jukebox's ticks it is shown again at the display's rate (`video_wait_tick_ui`). Two looks, V or the
  panel's Look button (kept as `jukebox_look` in `[tyrian3d]`):
  - **Orrery**: a planet (a gas giant made at start) with a crown of 72 bars of lit metal on a ring round
    it, the lows tall at the back, the highs in front, both sides the same, their tops glowing with the
    bars' heat and their peaks floating above them; the chip's nine channels as moons orbiting it in their
    colours, higher with higher notes, lit while their notes sound and flashing as each starts, leaving
    trails and lighting the planet and the bars (point lights); the kick (or a beat) a ring of sparks
    running out from the bars (at most every 0.3 s), the snare sparks from the bars' tops, the toms a ripple
    round the ring, the cymbals a flare behind the planet, the hi-hats the stars; faint nebulae behind; the
    camera sways slowly and comes nearer on the beats.
  - **Warp**: one of the game's ships (a fighter for each song, the USP Talon first) flies towards
    the camera, seen from above at a slant, drawing the spectrum behind it as rings of a tunnel (20 a
    second and on every drum, the lows at the top; the quiet in the tunnel's colour, which goes round teal,
    blue, violet, magenta and amber with the mids, the loud in the bars' heat) and the channels' notes as
    lanes of light along it, round the tunnel by their pitch (an octave a third of the way round), as long
    as each sounds (a piano roll); the drums flash and thicken the rings and shake the camera, the cymbals
    light them all, the stars streak past faster with the music's loudness and its lows.
- **Clean ground and stand-ins** (`tools/terrain/make_cleanground.py`, `src/tyrian2.c` `draw_standins`).
  The maps paint under many ground enemies what is left of them once destroyed (a crater, a burnt housing,
  a broken pyramid), or the object itself, or its base; in 2D the sprite covers it while the enemy lives, in
  3D it showed under and round the model. Offline, each ground map's painted art at the places where ground
  enemies stand (and its copies where none stands), and the desert maps' painted palms, are erased and
  filled with the map's own ground round them (`assets/terrain/<map>.era`: pixels taken from the map at an
  offset, so the palette effects and the HD tiles fill them too; `erase_painted_enemies` applies them as
  the terrain's rows are made). Only where something 3D takes the place: landscape the game animates
  (waterfalls), the rock arches and paintings without a model stay. A tile the maps also use as floor counts as an
  object's painting only under its enemy, where `cleanground.json`'s `own_tiles` names it (DELIANI's broken hatches
  under the glass hatches: two hatches showed until 2026-12-22); `object_tiles` names tiles that are an object's wherever
  they lie (IXMUCANE's broken glass domes side by side, which looked like landscape going on; some of the domes' pieces
  never appear, the enemy slots being full, and their painting goes too). Where the painting is the floor an object stands on,
  it stays whole and the object's wreck stands on it (`floor_maps`: TYRIAN's purple pads and eye on background 3, whose
  purple floor with its cracked pads was cobbles in the 3D view until 2026-12-22). What is only a few cracks in the floor
  stays painted without a stand-in (`keep`: under SOH JIN's and TYRIAN's red blocks; until 2026-12-22 smooth brown
  cubes stood on those 235 places). Where the original shows the painting
  (before the enemy comes, once it is destroyed, where none ever stands), the 3D view shows its model, a
  stand-in (`assets/terrain/<map>.std`): the look the game leaves when the enemy is destroyed, the object's
  own model where the map paints the object as it is (or, where the map paints it in other colours, models.cfg's
  `standin <sheet> <sprite> <model>`; `tools/glb_palette_remap.py` makes such colour variants), its wreck model (models.cfg `wreck <sheet> <sprite>
  <model>`: the painting as a model, drawn with the enemy type's options; `none`: nothing), or until it has one the enemy's
  model slumped and darkened (`render_gpu.c` `STANDIN_SLUMP`, `STANDIN_SHADE`). A stand-in is drawn while no ground
  enemy of its looks (the enemy itself, its damaged and dead looks, what it turns into) stands on its place;
  it is only drawn, the game knows nothing of it. A wreck's pieces stand together on the terrain as an object's
  pieces do (at their lifts' mean), unless the ground under them steps by more than 6 pixels (a slot on the edge
  of SAVARA V's sea rocks): then each stands on its own (`render_gpu.c` `STANDIN_STEP`). The terrain and the vegetation are made on the clean
  ground, so grass grows round the turrets and the palms stand on bare sand; the plants are kept off the
  models' footprints, and in the game cleared only under the enemies that move.
- **Looks from the QA reports and the critic (2026-12-19).** A wall's foot is a smooth line (`render_gpu_terrain.c`
  `terrain_foot_offset`): the samples at the foot of a chasm's wall, a cliff or a coast (a hole's sample beside the
  surface, or one with a neighbour `FOOT_STEP` higher) move along the slope of how much stands over them to where a
  straight wall would put them, a sample and a half at most, so the wall's underside is not the samples' stairs
  (MINES and MINEMAZE against the bright planet). A palm's crown is two tiers of fronds with real normals, a light
  midrib and leaflets, a dark heart and nuts (`render_gpu_maps.c` `palm_frond`); it read as a flat green star. The
  player's ship has a rim light and a little light of its own (`render_gpu_3d.c` `SHIP_RIM`, `SHIP_OWN_LIGHT`; the
  renderer's rim surface, with Effects), so it is not lost in a cliff's shadow (ICESECRET). The procedural water
  takes the hue of the game's water filter (`render_gpu_env.c`): SAVARA IV's sea is the brown channel the game
  makes of it at its boss. A model's flat plates don't mirror the sun into white (`render_gpu_3d.c`
  `find_flat_plates`, `flat_roughness`): a material with 24 square units of faces in one plane's direction is
  drawn no smoother than keeps the sun's image on it in its own colour (0.7 at most; rounded surfaces keep their
  glints). The tusk boss's gold plates and the window block's deck stood white-hot in a halo at one place on
  screen. `TYR3D_FLAT_GLARE=<n>` sets how strict it is (1.5; 0: off). A tree's or bush's crown has leaves
  (`render_gpu_maps.c` `tree_leaf`: pointed blades standing out of its four lobes, lighter towards the top and at
  their tips, the lobes dark inside); they were bare green balls beside grass drawn leaf by leaf (BOTANY, TORM,
  BONUS). Space dust is short streaks along its way, no higher than the ships fly and fainter the higher: as round
  dots up to the camera it read in a still picture as stars drawn in front of the rock (the pale blue soft dots
  round a fight are the game's own hit sparks). A model with more than 15 materials is named at load
  (`read_palette_materials`): the rest lose their palette colours and may not be drawn. Looked at and left: the
  opaque white cloud of TYRIAN and ASSASSIN's smoke sheets (the 2D game's own), and the bright gaps in the dark
  side of MINEMAZE's rock (real gaps between the fangs of its rim; filling the height map's specks and necks did not
  close them). `TYR3D_FOOT=0` puts the walls' feet back on their samples, to compare. TORM's river is level
  again: the terrain tool had laid roads for its boats along the river's middle (ramps, and square pits where
  something stands), so the water there was strips of the painted tiles with thin walls standing in it;
  `tools/terrain/levels.json` has `"roads": false` for it now, and its terrain was patched in the map's own
  columns with what a build without roads gives (a whole rebuild no longer matches the committed terrain
  beside the map: the exported side columns have changed since). The player's ship shows through fire and
  smoke (`render_gpu_env.c` `SHIP_COVER`, `over_ship`; `find_covered_enemies`, `ENEMY_SMOKE`, `ENEMY_FIRE` for the enemies and shots, which a blast hid too): the puffs that lie over a ship cover it half at most
  together, each thinned by how much of it lies over the ship; a boss's chain of blasts stood over the ship as a
  wall of orange. A cluster of shots lights a place together little more than one does (`GLOW_LIGHT_MAX`,
  as `BLAST_LIGHT_MAX` for blasts; `TYR3D_GLOW_LIGHT_MAX=<n>` to compare): four yellow shots side by side turned
  grey stone khaki and the sea green. The shield's glow lies under the ship (`mainint.c` `SHIELD_LIFT`,
  `l3d_last_glow_lift`: a glow is a sheet at its layer's height plus that): at the ship's own height the sheet
  cut through the model, the nose and the edges under the blue and the rest not, which read as a second, pale
  ship under the ship. Episode 6's TYRIAN boss has its core again (THE HOARD's first fight, DIG SITE's boss,
  TYRIAN X's): the core is worth 1 in the originals, a data cube when it is shot, and `compose.py` `place` put a
  coin in its place as it does for a cube made as a pickup, which left the boss a hole in its middle and without
  the core's shots; a shootable enemy worth 1 now stays, worth `CORE_VALUE` credits (`enemydata.py` `custom`,
  `build.py` `level_entries`). A fireball has a heart (`particles3d.c` `p3d_fireball`: its last puff, thin, pale
  yellow, at the middle and soon gone) and a body that is darker the earlier the puff and burns out dark red: all
  of one orange, a big blast was a flat cloud with no middle. A jet's vapour trails are thin lines (`p3d_trail`
  `P3D_TRAIL_VAPOUR`: a puff every pixel of its way, 2.3-2.6 across): every pixel and a half, smaller, they were
  rows of dots (SAVARA V, SAVARA II).
- **What must be found stands out, and nothing else shines (2026-12-30).** The player's ship has a thin cool line round it with a
  soft dark edge outside (the second player's gold), and the enemies' shots a soft dark edge (`render_gpu_3d.c` `add_outlines`:
  copies of the model in one colour, moved round it and back along the view, so the model covers all but the rim; no pass of
  its own). The bronze ship was lost over brown rock and the orange shots over lava. `TYR3D_OUTLINES` sets the widths. A ground
  in glaring colours is calmed (`render_gpu_maps.c` `grade_ground`): as the mean strength of its lowest map's colours is over
  `GRADE_CALM`, its shades go darker and greyer while its lights stay, so THE CORE, CORE and LAVA RUN are a dark crust with
  its cracks aglow, not a scarlet sheet; the grass of BONUS and WINDY changes a little, most levels not at all. The clouds have
  light and shade over their whole heaps (`render_gpu_clouds.c` `cloud_heap_light`), not at their edges alone: TYRIAN's was a
  white sheet, the brightest thing on the screen. Sparks are streaks along their way (`render_gpu_env.c` `SPARK_STREAK`)
  and the lava's embers short thin threads, not round dots the size and colour of a shot. A ring stands only where it shows how
  far a thing reaches (the Nova, the gravity fields); big blasts roll dust out over the ground or throw longer sparks
  (`particles3d.c` `blast_front`), and the pickups' and the frost blast's rings are gone. A black void without stars
  (`L3DFrame` `hollow`: BUBBLES, STARGATE, SAWBLADES) has a faint mist far below in its ground's own colour. DREAD-NOT has its
  deep space, its nebula and its planet: the level's filter over an empty map laid a black sheet over them
  (`background3d.c` `b3d_composed_backgrounds`), and stars it leaves all but black aren't drawn (`STAR_FAINTEST`). The sparks
  and flashes over the ship thin out as the fire over it does (`render_gpu_env.c` `SHIP_GLOW`).
  How much things stand out is measured by `tools/readability.py`.
- **Blasts and skies in finer detail (2026-12-30).** A puff of fire or smoke goes through sixteen pictures of itself as it ages
  (`render_gpu.c` `create_stages_texture`, `render_gpu_env.c` `puff_stage`: a batch for each stage), burning away from its thin
  places inward: a hot heart, then red shreds, where one soft picture only faded. A large explosion, which the game makes of
  many small ones on a grid at the same tick, is no longer that grid in 3D: its parts start a few ticks apart, a little off
  their places, and their sparks fly away from its middle (`particles3d.c` `large_beside`, `spawn_delay`; its random numbers are
  its own, so the game plays the same). The stars are round lights, most near white, some blue or warm, the brightest with thin
  rays (`star_light`, `star_batch`), not the game's pixels and crosses of one blue. The planets (`jukebox3d.c`) have weather in
  streaks and eddies, curling bands, craters; their pictures are made in the background from the game's start
  (`jukebox3d_make_planets`), as the green one took a fifth of a second. The gas giants are dimmer: the player's orange shots
  were hard to see over their amber bands. Levels over empty space had one sky between them (SOH JIN, DREAD-NOT, GEM WAR);
  each has its own now. STARFALL's sky has a broken layer of clouds (`render_gpu_scenes.c` `add_rail_clouds`).
  Its fire and smoke go through the same sixteen pictures, and its fire covers what is behind it: added to the bright sky it
  was a white ball.
- **The sun on the water (2026-12-31).** The procedural water's highlights lay on its chop's three waves, which cross in a
  regular lattice, so SAVARA's sea had rows and columns of pale blocks. They lie on seven waves of their own now, bent by the
  swell (`btbh_glint_chop` in the renderer's `production_model.frag.hlsl`; the fix of its 0.51.2, taken alone on 0.27.0).
- **Both views side by side (2026-12-23).** Every level's two views were judged at the same ticks (`tools/two_views.py`,
  `.claude/agents/view-critic.md`), and what 3D showed otherwise was mended. Blasts are near their size in 2D (`particles3d.c`:
  fire, shock rings and plumes stood over twice the sprites' place, and hid enemies). Enemies the game freezes (the Ice Beam) are
  white (`render_gpu_3d.c` `FROZEN_FILTER`), and the ship keeps its light in the dark levels (`SHIP_OWN_LIGHT_DARK`,
  `SHIP_RIM_DARK`). Clouds stay under the enemies the game draws over them, and don't thin over one hidden below another
  (`render_gpu_clouds.c` `puff_under_ships`, `enemy_above`), and lie over the palms (`CLOUD_OVER_PLANTS`). A turret whose eight
  frames are headings turns as its frame says, not as it moves (`yaw=compass` in `models.cfg`). SAVARA's jungle, dark teal
  between its leaves, no longer counts as sea (`background3d.c` `water_class`). Then, level by level:
  - *What flies over the player.* On the levels whose events 29 and 73 say so, top and sky enemies fly over the ship in 2D;
    in 3D they do too now (`render_gpu_terrain.c` `layer_base`, `layer3d.h` `L3D_OVER_PLAYER`), their blasts with them.
  - *One enemy's pieces.* A later sprite of an enemy covers an earlier one in 2D: `slot_lifts` stacks their models so (NOSE
    DRIP's tongue hung before the nose, TIME WAR's lightning lay over its stations), all of them on one floor (`rooms`).
    What another enemy launches, not an event, flies up from it (UNDERDELI's darts lay inside the crabs).
    What it launches flies over all of it, not between its pieces, and its pieces rise and come down together
    (`launched_among`, `move_together`): SAVARA's airship in episode 7 stood in steps wherever one of its rings touched it.
  - *What stands under it.* An enemy stands on the highest of what the game draws it over: the ground's relief, a solid, or a
    flat background 2 or 3 (`ground_under`, `flats_under`: HARVEST's grass is background 3 and cut its globes to their caps).
    Where there is no room for a stack of models between that and the ship, they are flattened, `SQUASH_MOST` at most, and lie
    half over one another (`fit_stacks`). A ground enemy drawn mostly over another is mounted on it (`mounted_lift`: the red
    dome of AST. CITY's tank was buried in its hull). What is partly under a solid casts no shadow on it (`object_covered`:
    FRUIT's dark stains).
  - *Filters.* The lava filter makes its ground a shade darker and what stands under it red (`L3D_LAVA_FILTER`), the
    ice filter its own blue; a filter that brightens lights the tiles (BRAINIAC's white flash), and what is past the map's
    edge has the filtered colour of black (`void_index`), not black.
  - *Red gates and bosses in 2D only* are the flash of a hit, one tick long: not a fault. The 2D picture is the tick after
    the 3D one, so a shot or a bolt just fired can be in it alone too.
- **The critic's rounds on the models (2026-12-19).** `tools/critic.py` put every look's model beside its sprite and
  every level at three frames; six critics (`.claude/agents/visual-critic.md`) wrote 186 findings (18 of the worst
  kind), and fixers (`.claude/agents/model-fixer.md`), a batch of models each, mended them in the models' scripts,
  each checked on a board and in its level. What changed, by kind:
  - *The ships.* All twelve are built from plates, panels, seams, intakes and nozzles on their sprites' outlines
    (`tools/blender/models/ships/plating_kit.py`, which refuses more than 15 materials; `talon.py` holds what
    `dragonwing.py`, `phoenix.py` and `stalker.py` share); the store's icons (`assets/models/icons`) are rendered from
    them again, with the sidekicks'.
  - *Relief pieces* (the brick bulbs, the rock machine, NOSE DRIP's face, the brain, IXMUCANE's boss and its cover, the dreadnought's cannons, the craters and domes, the station's
    capsule, CAMANIS's boss): their outlines are the sprite's contour, smooth (`polish_gyges_wall.py` `Contour`,
    `Plate(outline=...)`, opt-in), not the pixels' stairs. GYGES' wall creatures and pincers and the spike
    hands were reliefs too; since 2026-12-22 they are sculpted bodies (`flesh_sculpt.py`).
  - *The object alone.* A model never holds a piece of the map's ground (grass, bricks, paving, rock round it), also
    where its sprite shows it: it never matches the game's tile (the user, 2026-12-22). Test: the map paints the same
    where no enemy stands, or it goes on past the sprite's edge.
  - *Colour and finish.* A dark saturated colour on a glossy dielectric shows brown or grey under the game's light:
    such bands are metal that glows in its own colour (the lava bubble, the molten crystal, the cities, the capsule's
    channels). Painted highlights beside the sun's own glint are gone from the balls and GYGES's orbs
    (`polish_balls.py` `PAINTED_GLARE`; their rules have `yaw=0`, without which a sprite line turns its model half
    round and the highlight sat on the wrong side). Glossy half-metal greys that burnt out white are matt (the claw
    block, the lens pods, the fleet's hatches, the steel needle).
  - *Fire.* The wall of fire and the fire crescent are drawn opaque (no `flame` on their models: as glowing gas the
    wall was a see-through slab), white-hot with a yellow web and a red rim, as the sprite; a `glow=` on a ring's
    line fills the ring's hole with its halo, so the pulse ring and the beetle ring have none.
  - *New looks.* Episode 7's big blue gem (sheet W 11) is the crystal model; the banded ingot (`$ 129`) is
    `ingot_banded`; `cell_sphere_ice` and `ball_grey` are their sprites' own colours, which `color=sprite` cannot
    give (a grey ramp reads as "no filter").
  - *Seen in levels.* The rock arch carries its feet (it ended in a ruler-straight cut over the ground; DESERTRUN's
    terrain is still raised for its old footprint, dark bits at its feet); the asteroids and the molten rocks no
    longer show the same figure at the same turn (`spin=` puts each at its own); the enemy's green orb and pale
    pearl stand out from grass and ice by a dark ring and their halo's strength.
  - *Left.* What is the terrain's (cliff sides as streaks, built floors warped like cloth, flat domes of AST. CITY,
    stepped shelf edges), the pipes of BRAINIAC (map tiles under invisible blockers), IXMUCANE's two dark stepped
    shapes in smoke (not shadows, not the indirect light: not found), and the engine glow at one fixed place for
    every ship. `export/critic/report.md` (not in git) has every finding.
- **Appearances** (`src/models3d.c`, `assets/models/models.cfg`). Each enemy type and player
  ship is shown as a model, as its sprite with generated volume, or as the flat sprite. For the
  first two the game records a 3D object instead of drawing the sprite; objects are depth-tested
  against the layers and lit by a sun and ambient light.
- **Shadows** (`render_gpu.c` `shadow_view_projection`; the renderer's `production_model.frag.hlsl`
  `primary_directional_visibility`). The sun's shadow map is an orthographic view along its light over what the
  window shows of the ground and of what stands over it (12 below the ground to 110 game pixels above it, no
  further than 160 game pixels above the playfield and 120 beside and below it; beyond that nothing is shadowed),
  fitted in the light's own plane with the world's x across it: about 4.7 million square texels in the region's
  shape (2560x1792 with the Standard and Steep cameras, 2816x1792 overhead; Destruct keeps 2048x2048), up to 1.5
  times as fine as the square map round the view's bounding circle before. Its texel's size is quantized and its
  corner lies on whole texels, from the steady view (not the shaking one), so the shadows' edges keep their place.
  Soft shadows (percentage-closer soft shadows): five gathered depths round each point find how far above it its
  blockers stand (only those whose penumbra can reach it count, so terrain bumps and grass don't make it pay for
  a filter), the penumbra widens by 0.035 world units for each unit of that (`TYR3D_SHADOW_SOFTNESS` scales it):
  a turret's shadow is sharp at its foot, a ship's on the ground about 3 units soft; it is filtered by 4 to 32
  comparison taps (each a hardware 2x2 filter) against the receiver's own plane (from its face, so slopes take no
  acne and the old blocky self-shadowing of the terrain's relief is gone). See-through layers (clouds, weather:
  `unlit_enabled` 3) take four plain taps, lit models look the shadow up only where the sun reaches them. On a
  busy level the GPU spends about 0.1-0.4 ms a frame more than with the old 3x3 filter (TORM's grass the most).
- **Ambient occlusion** (`render_gpu.c` `scene_ssao`; the renderer's `production_ssao.frag.hlsl`,
  `production_ssao_denoise.frag.hlsl`, `production_ssao_resolve.frag.hlsl`; 2026-10-29, the user: SSAO could make the
  game prettier still, depth above all). The 3D setting Ambient Occlusion (on by default): where things meet and in the
  hollows the light is shaded softly (under what stands on the ground, at the foot of walls and cliffs, in the
  canyons and the terrain's dips, in the models' own creases), worked out from the opaque surfaces' depth and normals
  once they are drawn (and the radiance cascades composed) and laid over them before the see-through ones, so clouds,
  weather, smoke, glows and particles keep their light. At half the render resolution: four directions round each
  point, turned by a 4x4 pattern, four steps along each out to 14 game pixels; each step that stands higher over the
  surface's plane than those before raises the horizon (HBAO), counting less with its distance, and only what stands
  within the radius counts, so the ship and the flying enemies leave no halo on the ground far below them. A
  depth-aware 5x5 pass evens the pattern out (each pixel takes all 16 of its turns once, so the shading keeps still as
  the map scrolls and the view shakes), and a depth-aware upsample from the four texels round each pixel lays it over
  the scene where it darkens (most of the screen is left alone). It darkens all of a surface's light but its glow, the
  pixel art's too (the renderer's contact mode; exp(-3.5 times the occlusion), so deep corners don't go black). How
  each surface takes part is its batch's `ssao_mode`, which the model shader writes as the length of its normal: the
  terrain, the solids, tiles in relief, palms and trees, models, volumetric sprites and debris take it and cast it;
  the backgrounds' flat planes and flat tiles take it but cast none (planes 2 to 12 pixels apart, they would darken
  what lies round each other's edges: background 2's flat pieces over the ground); the grass takes it only (its blades
  darkened all of it in a grain); the sprites' layers, the stars, deep space, clouds, weather, gulls, particles and glows
  neither, and procedural water never takes it. The store's box and pane have it too (their floor takes it, the
  simulator's deep space not; the radius in the box's pixels), as do the jukebox and Destruct; the icons' renders
  (`TYR3D_RENDER_ICONS`) don't. On a busy level the GPU spends about
  0.1-0.35 ms a frame more (paused scenes at 1920x1080: TORM's grass +0.34, TYRIAN's canyons +0.29, ASSASSIN +0.29,
  SAVARA's boss +0.15, DELIANI +0.09, deep space +0.03); the store's pad +0.27, the jukebox +0.29, Destruct +0.15.
  Without the radiance cascades (Effects off, the store, the jukebox, Destruct) the scene then also writes its normals
  and emission for it (the ambient targets, which only the cascades read, stay in tile memory).
- **Volumetric sprites** (`src/volume3d.c`). The default appearance: a sprite's silhouette is
  inflated into a rounded relief and textured with the sprite's own pixels. The sun's shading is
  baked into the mesh, scaled so that faces pointing up keep exactly the sprite's colours: every
  object has volume while it keeps its original look. Ground objects, whose sprites include the
  ground around them, stay nearly flat.

## Models

Models are built in Blender by Python scripts in `tools/blender/models`, using the kit in
`tools/blender/tyrkit.py`, and exported to `assets/models` as glTF binaries:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P tools/blender/models/ships/talon.py -- --preview /tmp/talon
```

`--preview` also renders a top view framed like the sprite and a three-quarter view. Conventions:
1 unit = 1 game pixel, the nose up the screen (+Y in Blender), the origin at the sprite's centre.
Materials take the colour an up-facing surface should show in the game, so sprite colours can be
used directly. Better, `tyrkit.material(palette=<index>)` takes a palette index: the game then
colours the material from the current palette, as it does the sprites, so models follow the
level's palette, fades and filters (such materials are named `<name>@<index>`). Those named
`<name>water@<index>` are water: with Effects their darker shades are the procedural water the ground's rivers and
seas are (its colour, waves and glints, a little of their own shading through: `render_gpu.c` `water_shade`), their
light ones keep their colours over it (the waterfall's curtain of TORM and BONUS: its light strands and foam over the
rivers' own water, where it was a glassy grey-blue between them).
`tools/blender/sprite_profile.py` lists a sprite's silhouette and palette indices, from sheets
exported by `TYR3D_EXTRACT` (in the levels' palette, `tools/blender/palette_levels.txt`). The
export reverses the triangles' winding (`tools/blender/glb_winding.py`):
BTBH takes clockwise triangles as the front of static models, glTF counter-clockwise; models
from elsewhere need the same treatment once.

Where a sprite is or has writing it stays writing (2026-12-21, the user: text is better left as text than modelled):
the WARNING signs of FLEET and SOH JIN and the words on the BOMB and HOT DOG pick-ups are the game's font (Oxanium) with a
dark outline, drawn in the scene at their enemy's place, height and draw group, so that what flies over them covers them
(`models.cfg` `text` lines: words and lines in game pixels, two colours; `render_gpu_3d.c` `write_model_text` makes a
mesh of the glyphs from the raster for the size they show at). A model whose file is `none` is its text alone.

Items (coins, gems, crystals, data cubes, armour, power-ups) are grey models that take the colour
of the sprite's current frame (`color=sprite` in `models.cfg`), so one model serves every colour
and follows animations that cycle colours; see the options at the top of `models.cfg`.

The model viewer shows the models in the game's view and light beside their sprites:

```bash
tools/capture_run.sh /tmp/viewer 30 30 TYR3D_VIEWER=ships
```

(or run the game with `TYR3D_VIEWER=ships` and look; `TYR3D_VIEWER_ROLL=90` shows the side.)

The modern UI's item icons are renders of the models (`assets/models/icons/<model>.png`, 512 pixels, straight alpha;
see the store in How it works): every model an item's icon shows (the ships, the guns' and generators' mounts, the
sidekicks, the specials' power-ups, the data cube in its first frame's ramp; `game_menu.c` `shop_icon_models`), in one
three-quarter view (turned 30 degrees clockwise, its front tilted 35 degrees up towards a camera looking straight down at
it, as the pad's), lit as the store's pad (the sun from the upper left, the sky, its own shadows, the bloom), rendered by
the game twice into the window, over black and over grey (the difference is the alpha, glass and all), framed by what
shows of it with the same margin round its longer side, and resized from three to four times its size (`render_gpu.c`
`rgpu_render_icons`). Made again when a model changes (the store in the store's palette; a window of 1600x900 points at
2x gives a 1800-pixel square, about 15 s for all):

```bash
TYR3D_START=1:4 TYR3D_SHOP=1 TYR3D_WINDOWED=1 TYR3D_WINDOW_SIZE=1600x900 TYR3D_RENDER_ICONS=assets/models/icons TYR3D_EXIT_AFTER=300 build/game/tyrian3d
```

## HD resources

The 3D view's HD pictures are made from the game's data and are in the repository; the
game loads them from `data/hd` (beside `data/tyrian2000`; `TYR3D_UPSCALE_DIR` overrides it): `tiles/<tileset>.hdt`
(the background tiles at 4x), `sheets/<sheet>.hd` (the sprite sheets at 4x, for the HD volumes) and `hud_1p.png`,
`hud_2p.png` (the HUD panel). Without them the game draws the original pixels. The HD tiles and terrain rows are
coloured with the frame's colours a few a frame once those have held for two frames, the rows at the tiles' size
meanwhile; under the game's brightness filter (the Flare special's flicker, stepping every tick; a level coming up
from dark) they keep the colours without it and are dimmed instead (`render_gpu.c` `tile_filter_dim`, not brightened),
and when the colours change a row keeps its HD colouring till it is coloured anew (2026-10-29, the user: the Flare
showed the old textures, the tiles at their own size all through it). `pictures/pic_NN.png` and
`pictures/tshp2.png` are the game's full-screen pictures drawn anew (by hand or an image generator, from
`TYR3D_EXPORT_PICTURES`' pictures, in the same frame at any size; `tools/hd_pictures.py <dir>` puts them there, a
picture with alpha laid on black): where the screen shows one of them much as the game loaded it (45 % of its own,
not black, pixels or more: the logos as the game starts, the title, the menus' backgrounds, a story's picture), in
the modern UI or the old screens, the new picture shows under the screen, which keeps only what the game drew over
its picture (the title's logo, texts), and fades with the palette, to black or white (the median over the picture's
colours, so that colours the screen animates don't count) (`render_gpu.c` `match_hd_picture`;
`TYR3D_DEBUG_PICTURES=1` prints the matches and fades). The user's reconstructions are in `data/hd/pictures`
(not the HUD panels and the old screens' pictures, which the modern UI draws itself, nor the ending's animation).
`pictures/logo_tyrian.png` and `pictures/logo_2000.png` are the title's logo and its 2000(tm) drawn anew (from the
export's `logo_tyrian.png` and `logo_2000.png`, in the same frame at any size, with alpha): over the title's picture,
where the screen shows the logo's sprite (also while it flies in), the new logo shows in its box and the sprite's
pixels are taken off (`render_gpu.c` `find_hd_logos`); a fully clear `logo_2000.png` takes the 2000(tm) away.
`pictures/face_NN.png` are the data cubes' faces drawn anew (the user's, from the export's `face_NN.png`, any size,
clear round the figure): `tools/hd_pictures.py` fits each into the store's portrait window (the export's
`face_frame.png`: the frame, its window clear), as large as it takes to cover it, cut to its shape with a soft edge,
over the whole portrait at 6x; where the store's screen shows a face as it draws it, its pixels give way to the
window's colour and the new face shows over the portrait, fading with its palette (`render_gpu.c` `find_hd_face`; in
the modern UI and the old store with the 3D view; only the face shown is loaded). `pictures/portrait_frame.png` is the
portrait's frame round them drawn anew (the export's `face_frame.png` through `tools/upscale_sprites.py` with
4x-BigFArt-Detail, cut to the portrait by `tools/hd_pictures.py --frame-hd <the upscale>`): drawn over the frame, under
the face, where the store's screen shows it (`find_hd_frame`). `planets/planet3d_<first sprite>.png` are the map's turning planets as 3D spheres (`tools/planets3d.py`: each
planet's surface put together from its 15 frames of a turn, the meridian each frame faces a slice of it, its painted
light evened out and its poles faded into the colour round them, rendered anew lit from the upper left with its
night side, a rim and halo of air, in 48 frames); wherever the UI shows a turning planet's frame (the store's map,
the rogue run's map) its sphere turns instead, one turn in 40 seconds, crossfaded frame to frame (`render_gpu.c`
`planet3d_quad`; the asteroid fields and the unknown "?" stay sprites). `pictures/face_none.png` is what the window shows for a
cube without a face (a message, a guide): a hologram of a data cube in amber (`tools/make_empty_face.py` writes it into
`export/legacy`, `tools/hd_pictures.py` fits it as the faces), shown where the frame shows round an empty window. `icons/` holds the modern UI's icons drawn anew (`shop_`, `ship_`,
`shipt_`, `ship_s_`, `special_`, `option_`, `planet_<sprite>.png`): the export's `icons/` (the store's items as its cards
show them, the ships, the HUD's small ship and bomb, the specials, the data cube icons, the planets of its map, each in
its screen's palette) through `tools/upscale_sprites.py` with 4x-BigFArt-Detail; where one is there
the UI draws it instead of the sprite's pixels (`render_gpu.c` `hd_icon`: the store's cards and its map's planets, and
the rogue run's map, its planets drawn anew over the map's in their own palette's colours; an item with a 3D model of its own
shows a render of the model instead, `assets/models/icons`, see Models). `upscale/` is only the work folder
(atlases to upscale, the upscaled atlases, pictures to look at) and can be deleted; `export/maps` (`tools/export_maps.sh`)
is the HD tiles' input. To make everything again (the upscales take 3-4 hours on the GPU):

```bash
tools/setup_tools_venv.sh
PY=~/Library/Caches/Tyrian3D/tools-venv/bin/python
MODEL=~/Library/Caches/Tyrian3D/esrgan/4x-Fatality.pth
DETAIL=~/Library/Caches/Tyrian3D/esrgan/4x-BigFArt-Detail.pth
$PY tools/tiles_hd.py $DETAIL --tilesets z,y,x,w --work upscale/out/tiles_bigfart
$PY tools/tiles_hd.py $MODEL --tilesets ')'
TYR3D_EXTRACT=export/extract build/game/tyrian3d
$PY tools/make_atlases.py export/extract upscale/in
$PY tools/upscale_sprites.py $MODEL upscale/in upscale/out
$PY tools/hd_sheets.py
```

The sprites, the HUD panels and the lava's tiles (x29) are upscaled with 4x-Fatality by twittman (OpenModelDB, CC BY-NC-SA
4.0); the other tilesets' tiles (z: asteroids, TYRIAN, DELI; y: SAVARA; x: TORM and the jungles; w: the ice) since
2026-10-26 with 4x-BigFArt-Detail by DinJerr (OpenModelDB, CC BY-NC 4.0): sharper stones, grids and ice (the user
chose Fatality for the lava after a comparison in the game on 2026-10-18; the comparison of the others is in item 58 of
`TYRIAN3D_HANDOFF.md`). The Fatality tiles of z, y, x and w are kept in `data/hd/tiles_fatality` (`cp
data/hd/tiles_fatality/*.hdt data/hd/tiles/` goes back). BigFArt-Detail is not in OpenModelDB's own storage: its
author's public OneDrive folder holds it as `4x_BigFArt_Detail_300000_G.pth` (SHA-256
0f8007e6a5ee9b08567c1219def8c13fc2b902f1cfc5f4d6fa17103b69c06002, 66 958 607 bytes; OneDrive's anonymous API: a
token from `https://api-badgerp.svc.ms/v1.0/token` with app id 5cbed6ac-a083-4e14-b191-b4ba07653de2, then the share
`https://1drv.ms/u/s!Aip-EMByJHY23if0ac150Sj2qnbp?e=qLp7SP` encoded as `u!<base64url>` under
`https://api.onedrive.com/v1.0/shares/.../driveitem/children` with `Authorization: Badger <token>`; ask the user
before downloading).

## Tools

| Tool | What it does |
| --- | --- |
| `tools/capture_run.sh` | Runs the game in a background window, silent (`TYR3D_AUDIO=1` keeps the sound), and dumps frames (see the environment variables) |
| `tools/sweep.sh`, `tools/levels.py` | Plays every level for a while and makes a contact sheet per level; `levels.py` lists the level sections (`TYR3D_START`'s), the custom episodes' too |
| `tools/review.sh` | Visual review: plays each level briefly (or the given episodes or `episode:section`s) in a background window and keeps a few frames per level as PNGs; the big BMP dumps are deleted right away |
| `tools/blender/render_models.py`, `tools/model_sheet.py` | Renders `.glb` models in one Blender run (`--list` of files; several runs may go in parallel, each with its own work file since 2026-11-06), then contact sheets of the enemy models beside their 4x sprites (with a `TYR3D_EXTRACT` catalogue: ordered by how often they appear, by episode; needs PIL) |
| `tools/catalog_html.py` | Browsable page of the `TYR3D_EXTRACT` catalogue |
| `tools/make_atlases.py` | PNG atlases of the sprites by group (ships, sidekicks, enemies by episode, items), for upscaling and as references |
| `tools/anim_semantics.py` | Sorts the enemies' animations into rotations, rolls, cycles and changes of shape, for models that move as the sprites do (needs numpy, e.g. Blender's Python) |
| `tools/package_macos.sh` | Builds the macOS app bundle |
| `tools/release_windows.py` | The Windows release for others: `release_windows.py v1.0.0` builds `build/release` (CMake `TYR3D_PORTABLE`: the game looks for its files beside itself only and holds no path of this computer), packs it as `package_windows.py` does but without what the player downloads (Tyrian 2000, Camanis 2: "Get Tyrian 2000.cmd", `tools/release`, which checks each file as `fetch_data.sh` does), adds Microsoft's C runtime, the libraries' licenses and a README, looks that nothing of this computer is in it, and zips it to `build/release-package` with its SHA-256. Then: test the zip unpacked elsewhere, `git tag`, `gh release create <tag> <zip> --latest --notes-file ...`, and the size, version and SHA-256 on the page (branch `gh-pages`, plain files, no build) |
| `tools/package_windows.py` | The player's build (`build/game`) as one folder that runs anywhere, another PC or a Steam Machine under Proton: the exe and its DLLs with the shaders, models, sides, terrain, fonts, content, HD resources (`upscale`), SoundFont, voices and the game's data (`data`) beside it, where the game looks when this PC's build paths are not there (`build/package/windows`; `--no-data`, `--no-hd`, `--no-voices`) |
| `tools/deploy_machine.py` | Sends that folder to a SteamOS device on this network (Steam Machine, Steam Deck) and puts it in its Steam library as "Devkit Game: Tyrian3D", run under Proton: Be The Bullet Hell v2's deploy for this game (the SteamOS Devkit Client's protocol, rsync, ssh and key; the device paired once for both). The host is remembered in `build/machine/machine.json`; `--run` starts it, `--fetch PATH` reads a file from the device; the game's settings and saves in its folder there are never deleted |
| `tools/voices/export_cubes.py`, `tools/voices/generate.py`, `tools/voices/say_placeholders.py` | The data cubes and story texts read aloud (see Voices): the script from the game's data, the ElevenLabs render, placeholder voices from macOS `say` |
| `tools/upscale_sfx.py` | Upscales the sound effects and voices with AudioSR into the data's `sfx` directory (run with AudioSR's Python) |
| `tools/hd_sheets.py` | Puts the upscaled atlases back together as 4x sprite sheets (`data/hd/sheets/<sheet>.hd`) for the HD volumes, and copies the upscaled HUD panels to `data/hd` |
| `tools/sprite_reference.py` | An enemy type's reference picture for modelling: every animation frame from the 4x upscales, beside the original |
| `tools/terrain/make_terrain.py` | Terrain for the background maps: `classify` sorts an exported ground map's pixels into surfaces (a review image in `export/terrain`), `build` writes `assets/terrain/<map>.ter` from the settings in `tools/terrain/levels.json` (class heights, painted cliffs as slopes, bevelled tiles, forts, pools and domes from `tools/terrain/relief.json`, chasms where space is black, backgrounds 2 and 3 as solids, or with `"ground": true` a background 2 that covers the whole ground under its enemies as the ground itself; level pads under what stands and gentle roads along what moves, as far as the terrain drawn under them reaches, so their models stand flat) and a relief image to review (with the enemies' tracks), `sheets` puts the reliefs on contact sheets, `freeze` keeps the maps' classes as they are found now in `tools/terrain/centroids.json` (k-means on the map with its generated columns: new columns would number them otherwise), which `classify` and `build` then use, `stale` names the assets that `build` would write otherwise now, after new side columns or settings, and writes nothing (needs numpy, scipy, PIL) |
| `tools/fix_macho_tls.py` | Makes pip's scipy load on macOS 27 (its modules' zero-fill thread-local sections carry a file offset the new dyld refuses): clears the offsets and signs the modules again. The terrain tools' Python is a venv in `~/Library/Caches/Tyrian3D/tools-venv` (numpy, scipy, Pillow from pip, then this over its `site-packages`) |
| `tools/terrain/make_cleanground.py` | Clean ground (replaces `make_erasures.py`): for the ground maps, the art painted under and round the ground enemies (wrecks, housings, stumps, the objects themselves, their copies where none stands) and the painted palms, erased and filled with the map's own ground round them, where a model takes its place, into `assets/terrain/<map>.era`; the stand-ins shown there while no enemy covers the place into `assets/terrain/<map>.std`; review pictures `export/terrain/<map>_clean.png` and `export/terrain/standins.txt` (what stands in for each look). Overrides (paintings that stay, stand-in looks, maps left alone) in `tools/terrain/cleanground.json`. Run it before `make_terrain.py build` and `make_vegetation.py`, which take the clean ground. Episode 6's and the custom episodes' maps are cleaned with what the game's own maps teach about their tilesets, not teaching them |
| `tools/terrain/footprints.py` | What the ground enemies' models cover of the ground seen from above (their triangles as the renderer turns and scales them), for the clean ground and the vegetation's keep-out; `check` compares them with the renderer's `groundmodel:` boxes |
| `tools/terrain/make_vegetation.py` | Vegetation for the ground maps, on the clean ground: palms (where the maps paint them on desert maps, `"palms": true`), trees (textured green areas) and grass (smooth green areas), off the footprints of the models that stand on the map (ground enemies and stand-ins), into `assets/terrain/<map>.veg`; also for a background 2 or 3 map whose entry has `"vegetation": true`, where that is the level's grass (HARVEST's background 3: its meadows and woods over the machinery), only where it has something, drawn on its plane and cleared round the enemies riding it |
| `tools/terrain/ground_log.sh` | Plays every level fast with the autopilot and collects where the ground enemies stand and move, and what their models cover, into `export/terrain/ground.txt` (the terrain keeps them on the ground) | (episode 1's SAVARA has a map of its own from Hard on: log, export and build it with `TYR3D_START=1:10 TYR3D_DIFFICULTY=3`)
| `tools/polish_progress.py` | How far the models' polish is: the share of the catalogue's enemy appearances (`TYR3D_EXTRACT`'s `catalog.json`, weighted by count) whose model was last written with a `polish_*.py` script, for the enemies, launched enemies and drops, blank looks (invisible markers) left out; and the most seen looks still missing (run with the tools' Python) |
| `tools/sweep.sh` | Plays every section of the episodes with the autopilot, one run after another, and reports each run's level, whether it ran to the end and its warnings |
| `tools/tiles_hd.py` | HD background tiles that still tile: whole exported maps (`tools/export_maps.sh`) through an ESRGAN model, every tile the per-pixel median of its upscales among its real neighbours, quantized to the palette ramps it uses (palette effects keep working); writes `data/hd/tiles/<tileset>.hdt`, which the game loads with the maps (atlas and terrain at 4x), and its pictures to look at and kept medians to `upscale/out/tiles`. `--requantize` writes them again from the kept medians; `--add` makes only the shapes the kept medians lack (maps exported since, a custom episode's) and keeps the rest. Tiles are per tileset and shape, so generated maps get them too |
| `tools/upscale_sprites.py` | Upscales the sprite atlases 4x with an ESRGAN model (`.pth`, e.g. from OpenModelDB), with alpha (run with a Python that has torch) |
| `tools/setup_tools_venv.sh` | Makes the tools' Python (numpy, scipy, Pillow, torch: `~/Library/Caches/Tyrian3D/tools-venv`) and fetches the ESRGAN model 4x-Fatality (`~/Library/Caches/Tyrian3D/esrgan`); downloads ~180 MB |
| `tools/precompute_sides.sh` | Generates the columns beside every level's background maps into `assets/sides`, all of them anew in place of what is there (`TYR3D_GAME_DIR`: the game's folder to run, as for `each_level.sh`; default `build/game`) |
| `tools/content/make_items.py` | Writes `assets/content/items.cfg`, the new weapons and sidekicks, by rules from the original data (see New content) |
| `tools/content/make_rogue.py` | Writes `assets/content/rogue.cfg`: the rogue mode's acts (levels, bosses found by their boss bars), the items its cards offer (the shops' lists, tiered by price) and its unlocks |
| `tools/content/episode6/build.py`, `tools/content/tyrformat.py` | Episode 6 in the game's formats (the encrypted script and data cubes, the level file with the episode's item data); run at build time |
| `tools/gbc/extract.py`, `songs.py`, `report.py`, `episode.py` | The GBC Tyrian ROM (`data/gbc/Tyrian.gb`, the user's) read in the tools' GBC emulator (`gbemu.c`, `gb.py`; `disasm.py` disassembles): its levels, music and an overview to `data/gbc`, and its levels as PC levels for episode 7 (see Episode 7) |
| `tools/content/gbc/build.py` | Episode 7 in the game's formats from `data/gbc/episode7`; run at build time when those are there |
| `tools/gbc/rebuild.py` | Episode 7's levels made again from the ROM without losing the work on them: each level's generated base in `data/gbc/episode7/base` (`episode.py` `make_level`, its map laid by `dictionary.py apply` and `upper_apply`), and `again` carries what was done on a level since (its fix tools' and hand edits: `rebuild.py diff <gbc level>` shows them) over to a new base by a three-way merge (`git merge-file`, a line a map row and event); `check` makes the bases again and says whether they are as committed (since 2026-12-03, the project review) |
| `tools/gbc/one_rock.py` | LAVA II's rocks, which the GBC puts together from several small pieces, one PC platform each instead of one a piece (run on the committed level 2026-12-18) |
| `tools/lib/events.py`, `tools/lib/jsonio.py` | What the tools that edit a level's events share: `remap` (events added, dropped or replaced, the difficulty skips 66 and objects 201 counting what their events are now; until 2026-12-03 seven tools had their own copies), and JSON written UTF-8, LF, atomically and laid out a line a map row and event so diffs read; `python -m unittest discover -s tools/lib` tests them |
| `tools/reach.py` | Whether everything can be hit from the moment it shows: `enemies [<episode> \| <episode:section> ...] [--tilt 35] [--jobs 3]` flies the levels and lists the enemies hit later than 3 ticks after they show, with why, the bosses the maps drawn over them hide, those without a checkpoint before them or with nothing to hurt for 30 s, and the enemies taken off above the screen before they came; `weapons` fires all 241 and lists those whose shots end short of the window's end. A fault ends it with 1; `tools/check.py --full` runs a few levels and the weapons |
| `tools/check.py` | The project's checks, here and before every push (no outside service): the tools' Python, `tools/lib`'s tests, the models (none over the 15 materials the game's loader keeps, every file `models.cfg` names there), the build of `build/dev`, short runs of the game (2D and 3D, episodes 1 and 7) with a picture of each against the last good one (`build/check/good`; `--accept` takes new ones); `--full` more runs and episode 7's bases (`rebuild.py check`); `--install-hook` runs it before each `git push`; `--tree build/old` builds and runs another tree (pictures of an older build to compare with). Runs pass `-x`: in December the game asks about Christmas first. `--menus` also the screens between the levels, one at a time, driven by keys (Settings' Extras with and without `TYR3D_DEV`, the UI gallery, the rogue screen): their keys keep to the clock, so run them on a quiet computer |
| `tools/bosses.py` | Episode 6's HOARD fights (30) one by one, each from its checkpoint (`TYR3D_JUMP`): `fly [<fight> ...] [--jobs 3]` with the autopilot, whether and when each is won and how long nothing of the boss could be hurt; `look [<fight> ...] [--at 300,700]` a board of each beside the boss's own level, 2D and 3D, at the same moments (`TYR3D_SHOT_CLOCKS`), into `export/critic/bosses` |
| `tools/shot.py` | A level's pictures at given frames in one run of the game (`TYR3D_SHOTS`; the autopilot plays, the ship can't die): `python tools/shot.py <out dir> <episode:section> <frame>[,<frame>...] [--2d] [--fps 60] [--objects] [VAR=value ...]`. `--fps 60` takes frame numbers of a 60 fps video (episode 7's QA videos), `--objects` writes beside each picture the models in it and where (`TYR3D_LOG_OBJECTS`) |
| `tools/two_views.py`, `.claude/agents/view-critic.md` | The 2D and the 3D view side by side, the same ticks of every level: `run [<episode:section> ...] [--count 12] [--frames a,b,c] [--again]` takes the pictures in one run a level (`TYR3D_DUMP_2D`), measures where they differ and makes boards (`export/views/boards`); `worst` lists the frames that differ most; `report` gathers what the critic (the agent's brief) wrote down |
| `tools/parameters.py` | Some 75 numbers of every level of episodes 1-5 (its course, who comes, how they fight and fly, what they pay, its map, how it plays when flown: `pacing.py`'s samples) and where the new levels lie among them: `[<episode or episode:section> ...] [--difficulty 2] [--all]` writes `export/critic/parameters_d<n>.md` |
| `tools/gbc/versus.py` | The GBC game against episode 7 in numbers, both flown alike (never firing, out of the way; and weaving by Fitts's law, firing): `gbc` flies the ROM in the emulator, `pc` the game, `report` writes `export/gbc/versus.md`, `views` sets the same places of each level side by side: the GBC's screen, the 2D and the 3D view (`export/gbc/versus/sheets`) |
| `tools/gbc/coverage.py` | how much of what the GBC shows, when and where, episode 7 shows too: both games flown, each GBC enemy's way beside ours (`gbc`, `pc`, `report -v`) |
| `tools/gbc/recheck.py` | Whether each GBC type has the right PC enemy, judged on its own frames in the emulator: `looks`, `boards` for whoever judges, `misses` and `apply` for what `recheck_verdicts.jsonl` says (the user's own picks apart: they change on the user's word only); then `retype.py` |
| `tools/gbc/messages.py` | Episode 7's messages with their voices ("Large mass detected ahead!") where the original episodes give them: before a boss, a surge and what comes from behind; run again after a level's enemies change |
| `tools/perf.py` | How fast a level runs, here or on the Steam Machine (`--machine`: beside the player's game, in a folder and library entry of its own, `--remove` takes them away): `python tools/perf.py [--machine] <episode:section>[@<tick>] ... [--ticks N]` for the frames a second, how late they come and what the CPU takes; `--cost` for the GPU's time by part; `--sweep` for whole levels, their dearest stretch. A level counts as fast enough at 60.0 with the worst second over 59.5; `--turbo` sweeps read up to 40 % too high (the GPU's clocks fall between frames) |
| `tools/readability.py` | How far the enemies' shots, the enemies and the ship stand out from the ground they are over, in every level: `run [<episode> \| <episode:section> ...] [--count 6] [--jobs 3] [--tree build/dev] [--out export/readability]` flies the levels (Steep camera, `TYR3D_LOG_OBJECTS`' boxes) and measures the distance in colour (OKLab), `report` lists the levels by their share of faint shots, `board --what shot\|enemy\|ship` cuts out the faintest |
| `tools/pacing.py` | How a level plays, measured: `run [<episode> \| <episode:section> ...] [--difficulty 1,2,3] [--jobs] [--tree] [--out]` lets the autopilot fly each level fast and samples what stands on the screen (`TYR3D_LOG_BALANCE`'s `pace:` lines); `report` sets the levels beside the median and the worst tenth of episodes 1-5's (longest stretch with nothing to shoot, voids, idle time, foes at once, kills, shots in the air, damage taken, the boss's time; crashes and levels that never end) and lists what falls out, the worst first; `gaps` says where a level's empty stretches are, in ticks and clock. `export/critic/pacing/d<difficulty>`. All of episodes 6 and 7 take about a minute with 7 jobs |
| `tools/critic_code.py` | The new content's data beside the originals': `levels [6 7 camanis2]` finds faults in the events (a sheet not loaded, an enemy without a record, links that nothing has, jumps past the end, spawns far off the sides, shots that kill at a hit) and compares the levels' make-up; `items` the new guns' and sidekicks' damage a second, energy and price at every power; `bench [--new]` what each gun really deals in a level, at powers 1, 6 and 11. `export/critic/code/*.md` |
| `tools/content/fill.py` | Fills the empty stretches `pacing.py` found in episodes 6 and 7 with waves of the original levels (placements `kind: wave, fill: true` in the levels' files), so that about 3.5-5 enemies are up: `[6 \| 7 \| <episode:section> ...] [--target] [--samples] [--clear] [--dry]`; `--surge` gathers them into one to three strong moments a level, as the originals have (15 to 25 foes at once), instead of an even drizzle; `--climb a b` and `--most a b` have the foes wanted, and those of a strong moment, rise from the episode's first level to its last; build the episodes after it |
| `tools/critic.py`, `.claude/agents/visual-critic.md`, `.claude/agents/model-fixer.md` | The look's review: `critic.py models` makes boards of every enemy look, its model beside its sprite in the game's view and light, 16 a page with the sprite rule's number under each (`export/critic/models`, with the ships and sidekicks; `critic.py ships` those two pages alone); `critic.py levels` a few moments of every level (`export/critic/levels`). The visual-critic agent judges a batch of boards against a rubric (models: silhouette, colour, finish, material, reading; levels: of a piece, reading, terrain, effects, repetition) and writes findings as JSON lines to `export/critic/findings`; `critic.py report` puts them together, the worst first. The model-fixer agent takes findings, changes the models' Blender scripts, exports them and checks a board of the rules it changed (`critic.py models --first <rule> --last <rule> --out export/critic/fixes/<batch>`). First run, 2026-12-19: 1147 looks and 333 level pictures |
| `tools/model_critic.py`, `.claude/agents/model-critic.md` | Every model rated: `measure` (how flat each `.glb` is as the camera sees it, how often the levels show it), `boards` (32 a board: from above, tilted 55 degrees, its sprite; what the viewer doesn't show whole by Blender; about 15 minutes), then `model-critic` agents mark the boards (`export/ratings/marks/*.jsonl`; form, detail, finish, likeness, overall, and what to do), `report` puts the families in the order they are worth the work (`export/ratings/report.md`, `report.html`) |
| `tools/terrain_critic.py`, `.claude/agents/terrain-critic.md` | The 3D terrain checked: `layers` (every map's rows against its `.ter`: what has no terrain, which layers are flat; no game runs), `run` (one run a level: the game's own 2D layers beside the 3D view of the same moments, and what the 3D lacks; about a minute a level), `place` (a piece of a map beside its heights), then a `terrain-critic` agent writes the faults with cause and fix (`export/terrain/findings.jsonl`) and `report` ranks them (`export/terrain/report.md`). First pass 2026-12-22: 47 faults of 10 causes |
| `tools/build_tree.bat` | Builds the game in a second tree (`build/dev` by default) with `build_windows.bat`'s flags, the installed vcpkg libraries as they are, for work while `build/game` runs |
| `tools/terrain/levels_hand.json` | Terrain settings set by hand for episode 7's maps (DESERT's `#715d47`, SAVARA's `#6d5229`, and what was changed on 2026-12-24), which `tools/content/gbc/terrain.py` puts over what it carries from the originals, last |
| `tools/content/gbc/sheet.py` | Episode 7's own enemies' sprites (sheet W, `newshw.shp`) from their models' top views (needs PIL) |
| `tools/content/tyrdata.py` | Reads the game's item data (weapons, ports, sidekicks, ships, enemies...) for the content tools |
| `tools/blender/` | The model pipeline (see Models) |

## The ending in 3D

With the modern UI and the 3D view the game's ending animation (`tyrend.anm`, played by the episode script's `]A`
at the end of episode 3's last level) is a 3D scene of its own instead (`animlib.c` `play_ending_3d`,
`jukebox3d.c` `jukebox3d_ending_frame`, drawn as the jukebox's scenes are: `UI_SCREEN_ENDING`): nine seconds, as the
original: out of black, a green planet up to the left (its own texture: green continents in teal seas, ice caps, swirls of
cloud; jukebox3d.c terran_texture, the jukebox's gas giant the other J3DTexture), turning slowly, a freighter (a long plated hull with ribs, a bridge and two
rows of lit portholes) sweeping past close by from the top right, then the player's own ship (its model) flying in
from the right, the camera closing in behind it, its engines flaring as it leaves into the distance for a red star
that flashes white, and back to black. A key or a click skips it. Classic menus and the 2D view play the original
animation.

## Secrets

The title menu's **Secrets** (where the instructions were; `src/secrets.c`) lists the game's secrets in four kinds,
as tabs with how many of each are found: the levels only a warp orb or a hidden condition leads to (episodes 1-4
and 6: BUBBLES, HOLES, SOH JIN, ASTEROID?, MINEMAZE, WINDY and ALE; GEM WAR, MARKERS, MISTAKES; AST. CITY,
SAWBLADES and the hard-only TYRIAN X, SAVARA Y, New Deli; episode 4's WINDY, DESERTRUN, ICESECRET, SIDE EXIT,
?TUNNEL?, TIME WAR, SQUADRON; episode 6's VAULT), the codes typed at the title (the nine Super Arcade ships,
DESTRUCT, ENGAGE: locked ones as a question mark per letter), the data cubes read in each episode (of how many its
`cubetxt` file holds), and the others (the hidden difficulties Impossible, Suicide and Lord of Game, episode 4's
shop that sells the Stalker 21.126). A found one shows its name, a locked one "???"; the selected one's line says
where to look. Modern UI: a panel over the menus' picture (tabs, rows with FOUND or LOCKED, a click on a tab or a
row); classic: the original screen's fonts. Left/Right change the kind, Up/Down the row, Esc goes back.

The game reveals them as it plays (`tyrian2.c`: a secret level's `]L` line read, the shop's `]I` in its section,
a code accepted at the title; `menus.c`: a difficulty shown; `game_menu.c` `load_cubes`: the store's cubes), and
each is kept at once in the user directory's `tyrian3d_secrets.cfg` (`found <id>` lines: `level <episode>
<section>`, `code <n>`, `cube <episode> <n>`, `difficulty <n>`, `shop <episode> <section>`). Nothing is recorded
in a demo, a rogue run, a custom episode or a dev run (`TYR3D_START`, `TYR3D_TEST_KEYS`, `TYR3D_AUTOPILOT`,
`TYR3D_ROGUE`, `TYR3D_MODE`, `TYR3D_DUMP_DIR`, `TYR3D_EXIT_AFTER`), unless `TYR3D_SECRETS=1`. Destruct counts as
found once it has been discovered (`[destruct] discovered`).

## Voices

The data cubes and the story texts between levels are read aloud (`src/voiceover.c`): when the store's
data cube reader opens a cube, or a story text, a warning or an episode's end with its secret hint shows
(classic or modern menus), its voice plays over the music and the sounds, which are ducked by about 6 dB (200 ms
ramps, `loudness.c`), and a story's stops when the text closes (a 30 ms fade); the text stays as the subtitles.
A cube's voice plays on when its reader closes, until the store closes: the store's data cube player (the
modern UI's bar under the ship: previous, play or pause, next, the cube playing and how far; P plays or
pauses, `[` and `]` go to the previous or next cube, wrapping round) plays the store's cubes while you
shop, and a cube opened in the reader plays from its start; the Data list marks the cube playing ("PLAYING",
"PAUSED"). Sound →
**Voices** in Setup is its volume (Left/Right), a part of the Sound Volume, and on/off (Enter), kept as `voices` and
`voice_volume` in `[tyrian3d]` (at the volumes the game comes with a voice is as loud as the music, about -22 dB RMS:
`VOICE_GAIN`; until 2026-12-23 it ignored the Sound Volume and stood 10 dB over the store's music); "No voices installed" when there are none. With Sound → **Cube Autoplay** (on by default,
`cube_autoplay`) a data cube picked up in a level is read aloud there and then, once the game's "Data acquired" has
been said: the cube the store after the level shows in its place, found by the store's list (`]?`) in the episode's
sections ahead (`upcoming_cube`; not in network games or demos); and the store reads its cubes aloud one after
another as it opens, each once a visit, passing over those already read in the level; a cube opened in the reader
plays at once, and when a voice ends while a reader is open the autoplay stops there.

The voices go in `data/voices` (in the repository, without the render cache and the previews; `TYR3D_VOICES_DIR`): `e<episode>/<cube>.wav` (the cube's
number in its episode's `cubetxt` file), `story/e<episode>_<n>.wav` and `manifest.txt`, which lists each
with the hash of the text it reads (32-bit FNV-1a over the cube's text lines or the story's
`levelWarningText` lines); the game plays a voice only over its own text, so an edited cube (episode 6's
are generated) or a custom episode's cubes stay silent. Any WAV SDL reads works; the render writes IMA
ADPCM, 24 kHz mono, -18 LUFS (`tools/package_macos.sh` copies them into the app when they are there).

Rendering them (ElevenLabs, the user's own subscription, a paid plan for voice design; the key is
read only from `ELEVENLABS_API_KEY`, the gitignored `.env.local` that `npx @elevenlabs/cli@latest
onboard connect --env-path .env.local` writes, or `~/.config/tyrian3d/elevenlabs_key`, and goes only
into the request header):

1. `python3 tools/voices/export_cubes.py` writes the script `data/voices/script.json` and the
   proofreading copy `script.html` from the game's data: 170 cubes (`E:N`; 190 with the Game Boy
   Color episode 7, `--episode7`), the 96 story texts and
   hints (`E:101`... in the order of the episode's script, the end's secret hints `E:201`...), split
   by speaker. `tools/voices/cast.json` has the speakers (28 designed voices; minor parts borrow one,
   `voice_of`), which cubes and stories each reads (`cube_rules`, by the same ids) and the voice
   prompts; `pronunciation.json` the names' readings.
2. `python3 tools/voices/generate.py estimate` (no network): characters, minutes, credits and the plan
   (about 134,000 characters, 140-163 minutes). `status` shows the account's credits.
3. `generate.py design [--speaker K]` makes three previews per voice in `data/voices/previews/`;
   `adopt K N` makes the one chosen the speaker's voice (its `voice_id` in `cast.json`).
4. `generate.py generate [--only E:N,...] [--jobs 4]` renders what is not in the render cache
   (`data/voices/cache`, keyed by text, voice and settings: a changed line renders again alone) and
   builds the WAVs and the manifest; `--retake E:N[:S]` renders a cube or segment again;
   `generate.py build` rebuilds from the cache without the network.

Rendered 2026-10-25 with `eleven_v4` (about 0.44 credits a character; about 69,000 credits with the voice
design): all 170 cubes and the 96 story texts and hints, about 140 minutes, 100 MB of WAVs, with the
render cache (about 400 MB) beside them in `data/voices`. The voices chosen are in `cast.json` (`voice_id`,
`adopted_preview`); the account's 30 custom voices hold the 28 and the user's own. The Game Boy Color
episode's 20 cubes (episode 7, from `assets/content/episode7`;
local corrections such as 7:11's "your're" in `data/voices/overrides.json`) were rendered 2026-10-26 with the
same voices (3,180 credits), its story text and end hints on the same day (207 credits; the 8 hints are 3 texts
repeated, and a voice is found by its text, so 3 were rendered).
another take of a cube is `generate.py generate --retake E:N`, a speaker's tempo its `settings.speed`
and `generate.py build --only ...` (from the cache, free).

The woman who speaks in the levels ("Danger.", "Data acquired.", "Good luck.": the game's sounds 32-40) is the
original's, upscaled as the other sounds are (`tools/upscale_sfx.py`); a new voice for her was tried for two days and
taken out again (the user, 2026-12-23).

`tools/voices/say_placeholders.py --out DIR --only 1:1,1:101 --stories` makes placeholder voices with
macOS's `say` (no account), to try the playback with `TYR3D_VOICES_DIR=DIR`.

## Roadmap

1. ~~PoC 1: the original sprites in 3D.~~
2. ~~PoC 2: placeholder CC0 models (Kenney Space Kit) for enemies and the player.~~
3. ~~Volumetric sprites for every enemy and player ship; per-enemy appearance rules with yaw modes.~~
4. ~~Background maps drawn for everything the 3D camera sees.~~
5. Next steps (see `docs/plans/2026-10-07-tyrian3d-plan.md`):
   - ~~Shadows from models onto the ground layer.~~
   - Models for shots and power-ups; explosions as particles (started: `src/particles3d.c` adds a
     flash, sparks, smoke and debris to every explosion).
   - ~~Upside-down levels (`starShowVGASpecialCode` 1) and spotlight levels (2) in 3D.~~
   - Custom models matching the original sprites, and higher-resolution background tiles.

## Credits

See `LICENSES.md` for the licenses (the macOS app has them in `Contents/Resources/licenses`).

- Tyrian: Eclipse Software / Jason Emery (freeware data).
- OpenTyrian / OpenTyrian2000: the OpenTyrian team and Kaito Sinclaire (GPL-2.0).
- Placeholder models: Kenney Space Kit, CC0 (`assets/models/kenney-space-kit/License.txt`).
- Music synth: TinySoundFont by Bernhard Schelling, MIT (`external/tinysoundfont/LICENSE`).
- SoundFont: GeneralUser GS by S. Christian Collins, free to use (in the repository with its license,
  `data/soundfonts`; the game also plays through any other `.sf2` put there).
- Sound effect upscaling: AudioSR by Haohe Liu et al. (run locally; the results are in `data/tyrian2000/sfx`).
- Voices of the data cubes and story texts: ElevenLabs text to speech (rendered with the user's own
  subscription by `tools/voices/generate.py`; in `data/voices`).
