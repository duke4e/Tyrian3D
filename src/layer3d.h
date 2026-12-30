/*
 * Tyrian3D: depth-layer capture of the 2D game screen.
 *
 * The original game composites everything into a single 8-bit 320x200 surface. To show it
 * in 3D we split each frame into layers by draw phase: the main loop marks where each phase
 * (background 1, ground enemies, background 2, ...) begins, and we diff the composite against
 * a snapshot taken at the start of the phase. Pixels that changed belong to that phase's layer.
 * Every layer is captured before later phases cover it, so each one is complete and can be
 * placed at its own height in the 3D scene.
 *
 * Filter phases (water, blur, darkening) modify pixels in place: their changes are written
 * back into whichever layer currently owns each pixel.
 */
#ifndef LAYER3D_H
#define LAYER3D_H

#include "opentyr.h"

#include <SDL3/SDL.h>

#define L3D_WIDTH  320
#define L3D_HEIGHT 200
// Layers also hold the rows above the screen's top edge (see SCREEN_OVERSCAN_MAX in video.h).
// Layer row r is game screen row r - L3D_OVERSCAN.
#define L3D_OVERSCAN 64
#define L3D_ROWS (L3D_HEIGHT + L3D_OVERSCAN)

// Visible playfield inside the game screen.
#define L3D_PLAYFIELD_X 24
#define L3D_PLAYFIELD_W 264
#define L3D_PLAYFIELD_H 184

typedef enum
{
	L3D_GROUND,        // background 1 / starfield
	L3D_BG2_LOW,       // background 2 drawn under ground enemies
	L3D_GROUND_ENEMY,
	L3D_BG2,
	L3D_SKY_ENEMY,
	L3D_BG3,
	L3D_TOP_ENEMY,
	L3D_PLAYER,        // player ships, player shots, enemy shots, particles
	L3D_EXPLOSION,
	L3D_BG2_OVER,      // background 2 drawn over explosions
	L3D_BG3_OVER,      // background 3 drawn over the player
	L3D_BG3_LOW,       // background 3 drawn under the sky enemies (event 42), just above background 2
	L3D_OVERLAY,       // in-playfield text and gauges, shown flat in screen space
	L3D_HUD,           // the game's displays on the playfield (score, lives, bombs, special, boss bar, level
	                   // timer): as the overlay, but the modern HUD shows them its own way instead
	L3D_LAYER_TYPE_COUNT
} L3DLayerType;

#define L3D_MAX_LAYERS 24

typedef struct
{
	L3DLayerType type;
	Uint8 index[L3D_WIDTH * L3D_ROWS];  // palette indices
	Uint8 cover[L3D_WIDTH * L3D_ROWS];  // non-zero where the layer has a pixel
	int min_y, max_y;                   // layer rows that contain pixels (max_y exclusive)
	bool modified;                      // a filter over the screen changed its pixels later (l3d_modify)
} L3DLayer;

// Object kinds besides a model index (>= 0); matches M3D_VOLUME in models3d.h.
#define L3D_VOLUME (-2)   // a volumetric sprite

// A game object shown in 3D instead of as a flat sprite.
typedef struct
{
	int model;            // index into m3d_models, or L3D_VOLUME
	const void *sheet;    // L3D_VOLUME: the Sprite2_array the sprite comes from
	Uint16 sprite;        // L3D_VOLUME: sprite index (1-based)
	bool large;           // L3D_VOLUME: 2x2 sprite
	Uint8 style;          // L3D_VOLUME: V3DStyle
	float x, y;           // centre, in game screen coordinates
	L3DLayerType layer;   // draw phase the object was drawn in
	float height;         // added to the layer's height, game pixels
	float yaw;            // degrees; 0 = nose up the screen
	float roll;           // degrees, positive banks right
	Uint8 filter;         // the sprite filter (blit_sprite2_filter: index = filter | shade), 0 for none
	bool ghost;           // half transparent (the player's ship while invulnerable)
	Uint8 appear;         // fading in, 1 to L3D_APPEAR_STEPS (more opaque each step); 0: shown fully
	float vx, vy;         // how far it moved since the last frame (game pixels), see l3d_key_last_object
	bool pointer;         // moves with the mouse between ticks (l3d_pointer_lead), not by vx, vy
	Uint8 open_sides;     // L3D_VOLUME: sides another part of the same enemy continues (V3D_OPEN_*)
	float scale;          // its model this many times its size (0: 1)
	Uint8 phase;          // the draw phase it was recorded in (L3DBackground.phase)
	char enemy_sheet;     // an enemy's shape file letter (M3D_SHEET_* for coins and power-ups) and the
	Uint16 enemy_sprite;  // first sprite of its animation, as models.cfg names it; 0 for other objects
	Uint32 group;         // the object an enemy is a piece of (l3d_group_last_object): the time of the
	Uint8 group_link;     // events that made it + 1 (0: none) and the link it was made with (0: none)
	Uint32 key;           // which object it is from frame to frame (l3d_key_last_object), 0: not known
	Uint8 standin;        // a stand-in for the map's painting where no enemy covers it (tyrian2.c draw_standins):
	                      // L3D_STANDIN_OWN its look's model as it is, L3D_STANDIN_PLACEHOLDER slumped and darkened
} L3DObject;

#define L3D_STANDIN_OWN 1
#define L3D_STANDIN_PLACEHOLDER 2

#define L3D_MAX_OBJECTS 1024

// Recolouring filters the game applies to what is already on screen. The 3D view repeats their
// colours on the background tiles outside the playfield (background3d.h).
typedef enum
{
	L3D_EFFECT_LAVA,   // lava_filter
	L3D_EFFECT_WATER,  // water_filter; parameter: the water's hue
	L3D_EFFECT_ICE,    // iced_blur_filter
} L3DEffect;

#define L3D_ICE_FILTER 0x80   // the hue the ice filter turns all it has under it
#define L3D_LAVA_FILTER 0x71  // ... and the lava filter (its hue 0x70; the 1 says a shade darker, as it averages)

#define L3D_MAX_EFFECTS 4

// A background map drawn in a phase, with the scroll state it was drawn with. The 3D view uses it
// to draw all of the map the camera sees (background3d.h).
typedef struct
{
	int layer;                // index of the layer it was drawn into
	Uint8 set;                // which background map: 1, 2 or 3 (megaData1/2/3)
	bool blend;               // averaged with what is below (draw_background_2_blend)
	Uint8 **top_row;          // map entry drawn as the first tile of the topmost row
	Uint8 **position;         // the map's scroll position (mapYPos & co.)
	Uint8 **wrap, **wrap_to;  // scrolling up to wrap continues at wrap_to (BKwrap*)
	int x, top_y;             // screen position of the topmost row's first tile
	int effect_count;         // filters applied after it was drawn, in order
	Uint8 effects[L3D_MAX_EFFECTS], effect_params[L3D_MAX_EFFECTS];
	Uint8 phase;              // the draw phase it was drawn in, counted in the frame: objects of earlier
	                          // phases (L3DObject.phase) the game draws under it, of later ones over it
} L3DBackground;

#define L3D_MAX_BACKGROUNDS 4

// A star of the background starfield (update_and_draw_starfield), as the game positions it:
// row * 320 + column in a ring of 65536 pixels.
typedef struct
{
	Uint16 position;
	Uint8 color;  // palette index
	bool bright;  // drawn with four dimmer neighbours
} L3DStar;

#define L3D_MAX_STARS 128

// A glow around a shot or an item (the 3D view draws it as additive light): its centre, size and
// strength, the layer it was drawn in, and the palette index of its colour.
typedef struct
{
	float x, y;
	float size, strength;  // diameter in game pixels; fraction of the colour added at the centre
	float vx, vy;          // how far it moved since the last frame (game pixels)
	Uint8 layer;
	Uint8 phase;           // the draw phase it was recorded in (as L3DObject.phase)
	Uint8 color;
	bool has_rgb;          // the colour is rgb (sRGB), not a palette index
	Uint8 rgb[3];
	bool pointer;          // moves with the mouse between ticks (l3d_pointer_lead), not by vx, vy
	float light;           // how much of its light falls on what is round it (1: all)
	float lift;            // game pixels above its layer's height (0: at it)
} L3DGlow;

#define L3D_MAX_GLOWS 256

// A picked-up item's value (the game shows it as a sprite: the coins' and gems'): where the sprite is (its top left
// corner), the value, how far through its time it is (0 new, 1 gone) and how much further each tick.
typedef struct
{
	float x, y;
	int value;
	float age, step;
} L3DValue;

#define L3D_MAX_VALUES 16

typedef struct
{
	int layer_count;
	L3DLayer layers[L3D_MAX_LAYERS];

	int object_count;
	L3DObject objects[L3D_MAX_OBJECTS];

	int background_count;
	L3DBackground backgrounds[L3D_MAX_BACKGROUNDS];

	int star_count;
	int star_layer;  // layer the starfield was drawn into
	// In open space: the starfield is on, or was on earlier in the level and background 1 (star_layer
	// then) is still mostly empty space (FLEET turns the game's stars off over the stars its map paints).
	bool space;
	// No stars all level, but background 1 (star_layer then) leaves a good part of the playfield empty: a black void
	// (BUBBLES, STARGATE).
	bool hollow;
	L3DStar stars[L3D_MAX_STARS];

	int glow_count;
	L3DGlow glows[L3D_MAX_GLOWS];

	int value_count;
	L3DValue values[L3D_MAX_VALUES];

	// JE_filterScreen parameters, applied when layers are converted to colour.
	int filter_hue;         // -99 for none
	int filter_brightness;  // -99 for none

	int player_phase;  // the draw phase of the player and the shots; 0 for none
} L3DFrame;

// Enemies the game draws after the player (events 29, 73: TIME WAR's stations, over the lightning between them) are over
// the ship and the shots here too: this much over the player's layer, and the blasts in the air as much higher.
#define L3D_OVER_PLAYER 10.0f
extern bool l3d_enemies_over;  // this level draws some so (as of the last frame)

extern bool l3d_enabled;  // the 3D view is active (set by the renderer)
// The level is seen from the side (Tyrian3D event 200, episode 6's side-scrolling levels): the 3D
// view turned a quarter so the level scrolls from left to right, the controls turned with it. The
// game itself runs as ever (2D shows it as it is).
extern bool l3d_sideways;
// The level is seen from behind the ship (Tyrian3D event 205, episode 6's chase level): the 3D view low behind the
// playfield's bottom edge looking up it, so what comes down the screen comes at the ship from ahead. The game runs as
// ever (2D shows it as it is), the controls too (up is ahead).
extern bool l3d_chase;
// Seen from the side, what lines the window's top and bottom edges (event 200's d2): 0 nothing,
// 1 asteroids, 2 crags of the crust.
extern int l3d_side_decor;
// Game pixels the playfield reaches above the screen's top (Tyrian3D event 200's d3 x 10; 0 in
// every original level): enemies are made that far up and live there, shots fly on there, the
// ship may go there. Episode 6's side-scrolling levels, so the playfield fills the view turned on
// its side.
extern int l3d_field_ahead;

// How far above the screen the player's shots fly and hit: the field's part above it, or as far as the window shows
// (rgpu_rows_ahead: the steeper the camera, the further), so that a shot reaches the window's end and what shows there
// can be hit at once. Taken each tick (tyrian2.c), recorded with the input (debugmode.c), 0 on the original playfield.
extern int l3d_shot_ahead;
// Seen from the side (l3d_sideways), how far back the view stands (game pixels): it eases back while a boss's bar
// shows, so the boss, stopped near the screen's top, stands in the window's middle (tyrian2.c; the ship stays in view:
// l3d_ship_top).
extern float l3d_side_shift;
// The highest the ship goes (game y): the playfield's top, or seen from the side the window's edge as the view stands.
static inline int l3d_ship_top(void) { return 10 - l3d_field_ahead + (l3d_sideways ? (int)l3d_side_shift : 0); }
// How far below the screen's bottom the playfield goes on (the ship, the shots, the enemies): seen from the side, as far
// as the view stands back, so the ship reaches the window's near edge (l3d_side_shift) while a boss is fought.
static inline int l3d_field_behind(void) { return l3d_sideways ? (int)l3d_side_shift : 0; }

// The wide playfield (settings3d.playfield_wide in the 3D view, set as a level starts): the game
// plays in the whole width it draws (game x 0-319, the original shows 24-287) with the maps held
// still (no horizontal parallax), so what the 3D view shows is what can be played. The original
// game is as ever without it; the 2D view shows a 264 wide part that follows the ship
// (l3d_view_x).
extern bool l3d_field_wide;
extern int l3d_view_x;  // the 2D view's left edge in game x (24 in the original)
#define L3D_WIDE_LEFT 24   // game pixels the wide playfield adds on the left
#define L3D_WIDE_RIGHT 32  // and on the right

static inline int l3d_field_left(void) { return l3d_field_wide ? L3D_WIDE_LEFT : 0; }
static inline int l3d_field_right(void) { return l3d_field_wide ? L3D_WIDE_RIGHT : 0; }
static inline int l3d_field_x(void) { return L3D_PLAYFIELD_X - l3d_field_left(); }
static inline int l3d_field_w(void) { return L3D_PLAYFIELD_W + l3d_field_left() + l3d_field_right(); }
extern bool l3d_capturing; // inside an in-game frame between begin and end
extern bool l3d_no_hud;    // no modern HUD over the scene (the model viewer: it would cover its models)

extern L3DFrame l3d_frame;

// Frames captured so far: a clock for things that only show (models spinning), apart from the game's.
extern Uint32 l3d_frame_number;
extern Uint32 l3d_level_frame;  // l3d_frame_number when the level began
// The game's frames begun (l3d_frame_begin), in 3D or not.
extern Uint32 l3d_frames_begun;

// Starts capturing a frame if the 3D view is enabled. The first phase is always a fully opaque layer.
void l3d_frame_begin(L3DLayerType first_type);
// Ends the current phase; drawing that follows belongs to a layer of the given type.
void l3d_phase(L3DLayerType type);
// Ends the current phase; drawing that follows modifies existing layers in place.
void l3d_modify(void);
// As l3d_modify, for the game's blur over the screen (blur_filter): the layers it blurs aren't
// marked modified, so the 3D view may show their backgrounds' HD tiles unblurred (as it shows a
// ground of terrain).
void l3d_modify_blur(void);
// Ends the last phase. The frame stays readable until the next l3d_frame_begin.
void l3d_frame_end(void);
// Ends the frame being captured from a menu shown mid-tick (on the surface its phase began on, as
// the menu has switched VGAScreen).
void l3d_frame_end_early(void);
// True once per completed frame; clears the flag.
bool l3d_take_frame(void);

// Layer type of the current draw phase.
L3DLayerType l3d_current_layer(void);

// A sprite of the game's displays that the game draws while drawing the playfield (the special weapon's
// ready light beside its icon, player two's charge over the ship): in a frame being captured it is
// drawn with the displays instead (l3d_hud_sprites_draw, in the L3D_HUD phase), so the 3D view shows it
// flat where the game draws it (the classic HUD) or leaves it to the modern HUD; else drawn now, as ever.
// large: a 2x2 sprite.
void l3d_hud_sprite(SDL_Surface *surface, int x, int y, const void *sheet, unsigned int sprite, bool large);
void l3d_hud_sprites_draw(SDL_Surface *surface);
// Records a model object in the current phase. Returns false if the frame isn't being captured
// (the caller should draw the sprite instead).
bool l3d_add_object(int model, float x, float y, float height, float yaw, float roll, Uint8 filter);
// Makes the object recorded last half transparent, as the game draws the invulnerable player's
// ship (blit_sprite2x2_blend).
void l3d_ghost_last_object(void);
// The object recorded last is fading in, shown that far (0 to 1: from see-through to fully there).
#define L3D_APPEAR_STEPS 4
void l3d_appear_last_object(float shown);

// Gives the object recorded last a key that stays the same from frame to frame (an enemy's slot):
// it then gets the velocity it moved with since the last frame, so the 3D view can move it on in
// the frames it shows between the game's ticks. Jumps (a slot taken by a new enemy) count as no
// motion. Returns the velocity, which a glow belonging to the object can take too.
void l3d_key_last_object(Uint32 key, float *vx, float *vy);
// Whether an object had the key in the last frame (or has it in this one).
bool l3d_key_seen(Uint32 key);
// The frame since when the object keyed so has been seen every frame without a jump: another number
// means another object under the key. 0: never seen.
Uint32 l3d_key_steady(Uint32 key);
// How far the object keyed so is shown, 0 to 1: one first seen inside the playfield rather than
// coming into it (an enemy the game makes in sight) fades in over L3D_APPEAR_FRAMES frames
// (l3d_appear_last_object); others are shown fully.
#define L3D_APPEAR_FRAMES 10
float l3d_key_shown(Uint32 key);
// Tyrian3D: as l3d_key_shown, or -1 if no object with the key has been drawn.
float l3d_key_shown_if_drawn(Uint32 key);
// The object keyed `key`, seen first this frame, fades in on from where the one keyed `from` (seen
// last frame) got to: an enemy taking the place of its forecast.
void l3d_key_continue(Uint32 key, Uint32 from);
// Where the object with the key was last recorded (centre, game pixels); false if never.
bool l3d_key_position(Uint32 key, float *x, float *y);
// For the object keyed last when its key is new (an enemy that has just appeared, which has no
// motion yet to go by): the velocity it will move with (game pixels a tick). Returns it, or the
// measured one.
void l3d_new_object_velocity(float vx, float vy, float *out_vx, float *out_vy);

// The ship the mouse moves directly: in the frames shown between ticks it is drawn where the mouse
// has moved it so far (l3d_pointer_lead, game pixels), rather than moved on by its velocity.
void l3d_pointer_last_object(void);
// The volumetric sprite recorded last continues on these sides (V3D_OPEN_*) in another part of
// the same enemy (the parts of large enemies and bosses join without a seam).
void l3d_open_last_object(Uint8 sides);
// The last object added is drawn at another layer's height (pieces of one object the game draws
// on different layers).
void l3d_layer_last_object(L3DLayerType type);
// The last object added is an enemy of this sheet (the shape file's letter, M3D_SHEET_*) and first
// sprite (L3DObject.enemy_sheet; TYR3D_LOG_CLIP names it so).
void l3d_enemy_last_object(char sheet, unsigned int first_sprite);
// The last object added is a piece of an object (L3DObject.group, group_link): the level's events made it
// at that time (+ 1; 0: not by events) with that link (0: none). Pieces made at one time, or with one
// link a little apart in time (a boss's rows), side by side and moving alike, are one object and stand
// at one height on raised ground (render_gpu.c compute_object_lifts); other pieces never join.
void l3d_group_last_object(Uint32 group, Uint8 link);
// The last object added stands in for what the map painted at its place (L3DObject.standin).
void l3d_standin_last_object(Uint8 mode);
extern float l3d_pointer_lead[2];

// Key ranges (an enemy slot, shot index and the like is added).
#define L3D_KEY_ENEMY      0x10000u
#define L3D_KEY_PLAYER     0x20000u
#define L3D_KEY_SIDEKICK   0x21000u
#define L3D_KEY_SHOT       0x30000u
#define L3D_KEY_ENEMY_SHOT 0x40000u

// A shot's sprite (1x1, drawn at x, y as blit_sprite2 draws it) as a flat volumetric sprite with
// its glow, which moves on between ticks (key: the shot's L3D_KEY_* + index; vx, vy: how far it
// moved this tick, game pixels, for the frame it is first seen in; at_gun: it is fired at the gun
// every tick, so a beam line keeps a copy there: the player's shots that follow the ship, enemies').
// False when the 3D view isn't capturing or shows flat sprites: then draw the sprite as usual.
bool l3d_add_shot(const void *sheet, unsigned int sprite, int x, int y, float vx, float vy, bool at_gun, Uint32 key);
// A big shot drawn from the option shapes (shape `shape`, its top left at x, y, as blit_sprite_blend draws it) as
// its model (models.cfg "shot options" lines); false when it has none: then draw the shape as usual.
bool l3d_add_option_shot(unsigned int shape, int x, int y, float vx, float vy, Uint32 key, bool fresh);

// A shot the game dropped because it left the screen at the top: the 3D view, which sees further,
// lets it fly on (vx, vy: game pixels a tick) until it is far away. l3d_draw_departed_shots adds
// them to the frame (in the player's phase, once a frame).
void l3d_shot_departed(const void *sheet, unsigned int sprite, int x, int y, int vx, int vy);
void l3d_draw_departed_shots(void);
void l3d_clear_departed_shots(void);
// Sets the velocity of the glow recorded last.
void l3d_last_glow_velocity(float vx, float vy);
void l3d_last_glow_light(float share);  // (L3DGlow.light)
void l3d_last_glow_lift(float lift);    // (L3DGlow.lift)
// The glow recorded last belongs to the ship the mouse moves directly (see l3d_pointer_last_object).
void l3d_pointer_last_glow(void);
// Records a glow of a palette colour centred on x, y moving vx, vy a frame (a spark). False when
// the 3D view isn't capturing (or has no room), so the caller draws it as usual.
bool l3d_add_color_glow(float x, float y, float size, float strength, Uint8 color, float vx, float vy);
// The same in a colour of no palette (sRGB).
bool l3d_add_rgb_glow(float x, float y, float size, float strength, const Uint8 rgb[3], float vx, float vy);
// A column of light down the whole playfield the 3D view shows, half_width game pixels either side of x (the Soul
// of Zinglon's, which the game draws by brightening the screen's pixels in a band).
void l3d_light_column(float x, float half_width);
// The player's shield took a hit (player 0 or 1): the 3D view shows the shield round the ship for a moment
// (l3d_shield_glow) instead of the game's shield sprites.
void l3d_shield_hit(int player_index);
// How strongly the shield shows now (1 just hit, fading to 0).
float l3d_shield_glow(int player_index);
// Records a volumetric sprite (sheet is a Sprite2_array *). Same contract as l3d_add_object.
bool l3d_add_volume(const void *sheet, unsigned int sprite, bool large, int style, float x, float y, float height,
                    float yaw, float roll, Uint8 filter);

// Records a background map drawn in the current phase (see L3DBackground).
void l3d_add_background(int set, Uint8 **top_row, Uint8 **position, Uint8 **wrap, Uint8 **wrap_to,
                        int x, int top_y, bool blend);

// Records a star of the background starfield drawn in the current phase.
void l3d_add_star(Uint16 position, Uint8 color, bool bright);
// Records a picked-up item's value, which the 3D view writes instead of the game's sprite (L3DValue).
void l3d_add_value(float x, float y, int value, float age, float step);

// Records a glow around a 1x1 sprite (a shot; sheet is a Sprite2_array *) drawn at x, y in the
// current phase. Its colour is the sprite's brightest.
void l3d_add_glow(const void *sheet, unsigned int sprite, int x, int y);
// Records a glow of the given size and strength centred on x, y, in a light shade of a sprite's
// main colour (large: a 2x2 sprite).
void l3d_add_sprite_glow(const void *sheet, unsigned int sprite, bool large, float x, float y, float size,
                         float strength);

// The palette ramp (index >> 4) of a sprite's main colour: the most used, not counting dark
// outlines (large: a 2x2 sprite).
Uint8 l3d_sprite_ramp(const void *sheet, unsigned int sprite, bool large);
// The palette index a sprite glows in (l3d_add_glow's: its brightest pixel, coloured if it can be), or 0.
Uint8 l3d_sprite_glow_color(const void *sheet, unsigned int sprite, bool large);

// Records a recolouring filter applied to everything drawn so far in the frame.
void l3d_add_effect(L3DEffect effect, int param);

// Records full-screen filter parameters instead of applying them to the composite.
void l3d_set_filter(int hue, int brightness);

// Height of a layer type above the ground plane, in game pixels.
// Added to the heights of the layers above the ground's enemies, to make room for raised terrain.
extern float l3d_terrain_headroom;
float l3d_layer_height(L3DLayerType type);
const char *l3d_layer_name(L3DLayerType type);

#endif /* LAYER3D_H */
