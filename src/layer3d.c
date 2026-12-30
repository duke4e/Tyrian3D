/*
 * Tyrian3D: depth-layer capture of the 2D game screen. See layer3d.h.
 */
#include "layer3d.h"

#include "backgrnd.h"
#include "background3d.h"
#include "debugmode.h"
#include "devtools.h"

#include "models3d.h"
#include "particles3d.h"
#include "settings3d.h"
#include "volume3d.h"

#include "sprite.h"
#include "video.h"

#include <assert.h>
#include <math.h>
#include <string.h>

bool l3d_enabled = false;
bool l3d_sideways = false;
bool l3d_chase = false;
int l3d_side_decor = 0;
Uint32 l3d_level_frame = 0;
int l3d_field_ahead = 0;
int l3d_shot_ahead = 0;
float l3d_side_shift = 0;
bool l3d_field_wide = false;
int l3d_view_x = L3D_PLAYFIELD_X;
bool l3d_capturing = false;
bool l3d_no_hud = false;
static bool frame_ready = false;

L3DFrame l3d_frame;
Uint32 l3d_frame_number = 0;
Uint32 l3d_frames_begun = 0;

typedef enum
{
	PHASE_NONE,
	PHASE_FULL,
	PHASE_DRAW,
	PHASE_MODIFY,
} PhaseKind;

static PhaseKind phase_kind = PHASE_NONE;
static bool phase_blur = false;  // the modify phase is the game's blur (l3d_modify_blur)
static L3DLayerType phase_type;
static Uint8 phase_number = 0;   // draw phases begun in the frame so far (L3DObject.phase)

static Uint8 snapshot[L3D_WIDTH * L3D_ROWS];
static Uint8 owner[L3D_WIDTH * L3D_ROWS];  // topmost layer per pixel, 0xff for none

_Static_assert(L3D_OVERSCAN == SCREEN_OVERSCAN_MAX, "layer rows must cover the screen overscan");

// First row of the current drawing surface, including its overscan rows.
static const Uint8 *surface_rows(const SDL_Surface *surface)
{
	assert(surface_has_overscan(surface));
	return (const Uint8 *)surface->pixels - L3D_OVERSCAN * surface->pitch;
}

static const struct
{
	const char *name;
	float height;
} layer_info[L3D_LAYER_TYPE_COUNT] = {
	[L3D_GROUND]       = { "ground",       0.0f },
	[L3D_BG2_LOW]      = { "bg2-low",      2.0f },  // under the ground enemies, as the game draws it
	[L3D_GROUND_ENEMY] = { "ground-enemy", 4.0f },
	[L3D_BG2]          = { "bg2",         12.0f },
	[L3D_SKY_ENEMY]    = { "sky-enemy",   22.0f },
	[L3D_BG3]          = { "bg3",         32.0f },
	[L3D_TOP_ENEMY]    = { "top-enemy",   38.0f },
	[L3D_PLAYER]       = { "player",      44.0f },
	[L3D_EXPLOSION]    = { "explosion",   46.0f },
	[L3D_BG2_OVER]     = { "bg2-over",    52.0f },
	[L3D_BG3_OVER]     = { "bg3-over",    56.0f },
	// (under the sky enemies, as the game draws it then: between background 2 and them)
	[L3D_BG3_LOW]      = { "bg3-low",     13.0f },
	[L3D_OVERLAY]      = { "overlay",      0.0f },
	[L3D_HUD]          = { "hud",          0.0f },
};

float l3d_terrain_headroom = 0;
bool l3d_enemies_over = false;

float l3d_layer_height(L3DLayerType type)
{
	// Above the ground and its enemies, room for the terrain's raised ground (render_gpu.c); background 2
	// drawn under the ground enemies stays with the ground.
	const bool above = type != L3D_GROUND && type != L3D_BG2_LOW && type != L3D_GROUND_ENEMY && type != L3D_OVERLAY &&
	                   type != L3D_HUD;
	return layer_info[type].height + (above ? l3d_terrain_headroom : 0.0f);
}

const char *l3d_layer_name(L3DLayerType type)
{
	return layer_info[type].name;
}

// The surface the current phase began on (VGAScreen then: the game's screen, or VGAScreen2 while
// smoothies draw), for ending a frame a menu interrupts (menus switch VGAScreen; l3d_frame_end_early).
static const SDL_Surface *phase_surface = NULL;
static bool ending_early = false;

static void take_snapshot(void)
{
	const SDL_Surface *surface = VGAScreen;
	phase_surface = surface;
	const Uint8 *rows = surface_rows(surface);
	for (int y = 0; y < L3D_ROWS; ++y)
		memcpy(snapshot + y * L3D_WIDTH, rows + y * surface->pitch, L3D_WIDTH);
}

static L3DLayer *new_layer(L3DLayerType type)
{
	L3DFrame *frame = &l3d_frame;

	// Consecutive phases of the same type share a layer.
	if (frame->layer_count > 0 && frame->layers[frame->layer_count - 1].type == type)
		return &frame->layers[frame->layer_count - 1];

	// Out of layers: fold into the topmost one, which keeps the draw order intact.
	if (frame->layer_count == L3D_MAX_LAYERS)
		return &frame->layers[L3D_MAX_LAYERS - 1];

	L3DLayer *layer = &frame->layers[frame->layer_count++];
	layer->type = type;
	memset(layer->cover, 0, sizeof(layer->cover));
	layer->min_y = L3D_ROWS;
	layer->max_y = 0;
	layer->modified = false;
	return layer;
}

static void end_phase(void)
{
	const SDL_Surface *surface = ending_early && phase_surface != NULL ? phase_surface : VGAScreen;
	assert(surface->w == L3D_WIDTH && surface->h == L3D_HEIGHT);
	const Uint8 *rows = surface_rows(surface);

	switch (phase_kind)
	{
	case PHASE_NONE:
		break;

	case PHASE_FULL:
	{
		L3DLayer *layer = new_layer(phase_type);
		const Uint8 layer_id = (Uint8)(layer - l3d_frame.layers);
		for (int y = 0; y < L3D_ROWS; ++y)
			memcpy(layer->index + y * L3D_WIDTH, rows + y * surface->pitch, L3D_WIDTH);
		memset(layer->cover, 1, sizeof(layer->cover));
		memset(owner, layer_id, sizeof(owner));
		layer->min_y = 0;
		layer->max_y = L3D_ROWS;
		break;
	}

	case PHASE_DRAW:
	case PHASE_MODIFY:
	{
		L3DLayer *layer = NULL;
		Uint8 layer_id = 0xff;

		for (int y = 0; y < L3D_ROWS; ++y)
		{
			const Uint8 *row = rows + y * surface->pitch;
			const Uint8 *old_row = snapshot + y * L3D_WIDTH;

			if (memcmp(row, old_row, L3D_WIDTH) == 0)
				continue;

			for (int x = 0; x < L3D_WIDTH; ++x)
			{
				if (row[x] == old_row[x])
					continue;

				const int i = y * L3D_WIDTH + x;

				if (phase_kind == PHASE_DRAW)
				{
					if (layer == NULL)
					{
						layer = new_layer(phase_type);
						layer_id = (Uint8)(layer - l3d_frame.layers);
					}
					layer->index[i] = row[x];
					layer->cover[i] = 1;
					owner[i] = layer_id;
					if (y < layer->min_y)
						layer->min_y = y;
					if (y + 1 > layer->max_y)
						layer->max_y = y + 1;
				}
				else if (owner[i] != 0xff)
				{
					l3d_frame.layers[owner[i]].index[i] = row[x];
					if (!phase_blur)
						l3d_frame.layers[owner[i]].modified = true;
				}
			}
		}
		break;
	}
	}
}

// The displays' sprites held back from the playfield's phases (l3d_hud_sprite).
#define HUD_SPRITES 8
typedef struct
{
	int x, y;
	const void *sheet;
	unsigned int sprite;
	bool large;
} HudSprite;
static HudSprite hud_sprites[HUD_SPRITES];
static int hud_sprite_count = 0;

void l3d_hud_sprite(SDL_Surface *surface, int x, int y, const void *sheet, unsigned int sprite, bool large)
{
	if (!l3d_capturing)
	{
		if (large)
			blit_sprite2x2(surface, x, y, *(const Sprite2_array *)sheet, sprite);
		else
			blit_sprite2(surface, x, y, *(const Sprite2_array *)sheet, sprite);
		return;
	}
	if (hud_sprite_count < HUD_SPRITES)
		hud_sprites[hud_sprite_count++] = (HudSprite){ x, y, sheet, sprite, large };
}

void l3d_hud_sprites_draw(SDL_Surface *surface)
{
	for (int i = 0; i < hud_sprite_count; ++i)
	{
		if (hud_sprites[i].large)
			blit_sprite2x2(surface, hud_sprites[i].x, hud_sprites[i].y, *(const Sprite2_array *)hud_sprites[i].sheet, hud_sprites[i].sprite);
		else
			blit_sprite2(surface, hud_sprites[i].x, hud_sprites[i].y, *(const Sprite2_array *)hud_sprites[i].sheet, hud_sprites[i].sprite);
	}
	hud_sprite_count = 0;
}

void l3d_frame_begin(L3DLayerType first_type)
{
	frame_ready = false;
	++l3d_frames_begun;
	if (!l3d_enabled || debug_flight_replaying() || dev_flat_tick() || dev_unseen_tick())
		return;

	++l3d_frame_number;
	l3d_frame.layer_count = 0;
	l3d_frame.object_count = 0;
	l3d_frame.background_count = 0;
	l3d_frame.star_count = 0;
	l3d_frame.space = l3d_frame.hollow = false;
	l3d_frame.glow_count = 0;
	l3d_frame.value_count = 0;
	l3d_frame.filter_hue = -99;
	l3d_frame.filter_brightness = -99;
	l3d_frame.player_phase = 0;
	memset(owner, 0xff, sizeof(owner));

	l3d_capturing = true;
	hud_sprite_count = 0;
	phase_surface = VGAScreen;
	phase_kind = PHASE_FULL;
	phase_type = first_type;
	phase_blur = false;
	phase_number = 0;
}

void l3d_phase(L3DLayerType type)
{
	if (!l3d_capturing)
		return;

	end_phase();
	take_snapshot();
	phase_kind = PHASE_DRAW;
	phase_type = type;
	phase_blur = false;
	++phase_number;
	if (type == L3D_PLAYER && l3d_frame.player_phase == 0)
		l3d_frame.player_phase = phase_number;
}

void l3d_modify(void)
{
	if (!l3d_capturing)
		return;

	end_phase();
	take_snapshot();
	phase_kind = PHASE_MODIFY;
	phase_blur = false;
}

void l3d_modify_blur(void)
{
	if (!l3d_capturing)
		return;

	l3d_modify();
	phase_blur = true;
}

void l3d_frame_end_early(void)
{
	ending_early = true;
	l3d_frame_end();
	ending_early = false;
}

/*
 * Seen from the side, rocks line the window's top and bottom edges (the level's left and right
 * edges), half outside, turned on their side with everything else (render_gpu.c), moving by the
 * way the map does, a little slower than it (the user, 2026-12-23: they went the other way, to the
 * right): the level's floor and ceiling. Placed by hashes of their slot along the level, so the
 * same rocks come by whatever the frame rate.
 */
#define DECOR_SPACING 34.0f  // game pixels between rocks along an edge
#define DECOR_PACE 0.7f      // of the map's speed

static const char *const decor_sets[][6] = {
	{ NULL },
	// (Whole rocks: the crags are tiles of a bigger asteroid, cut straight where the next one goes on, and lay along the
	// edges like flat grey boards until 2026-12-23.)
	{ "asteroid_lumpy", "rock_a", "rock_b", "rock_c", "asteroid_lumpy", "rock_a" },
	{ "rock_a", "rock_b", "rock_c", "rock_b", "asteroid_lumpy", "rock_c" },
};

static Uint32 decor_hash(Uint32 x)
{
	x ^= x >> 16;
	x *= 0x7feb352dU;
	x ^= x >> 15;
	x *= 0x846ca68bU;
	x ^= x >> 16;
	return x;
}

static void add_side_decor(void)
{
	static float scroll = 0;
	static Uint32 scrolled = 0;
	if (scrolled != l3d_frame_number)
	{
		scrolled = l3d_frame_number;
		scroll += DECOR_PACE * backMove;
	}
	if (!l3d_sideways || l3d_side_decor <= 0 || l3d_side_decor >= (int)(sizeof(decor_sets) / sizeof(decor_sets[0])))
		return;
	int models[6];
	for (int i = 0; i < 6; ++i)
		models[i] = m3d_find_model(decor_sets[l3d_side_decor][i]);

	// From a little behind the playfield's bottom to far ahead of its top.
	const int first = (int)floorf((scroll - 120.0f) / DECOR_SPACING), last = (int)ceilf((scroll + 1000.0f) / DECOR_SPACING);
	for (int edge = 0; edge < 2; ++edge)
		for (int slot = first; slot <= last; ++slot)
		{
			const Uint32 h = decor_hash((Uint32)slot * 2u + (Uint32)edge + 0x9e37u);
			const int model = models[h % 6];
			if (model < 0 || (h >> 8) % 5 == 0)
				continue;  // (gaps now and then)
			const float y = -(slot * DECOR_SPACING + (float)((h >> 12) % 17)) + scroll + L3D_PLAYFIELD_H;
			// Mostly outside: the ship keeps 16 pixels from the playfield's edges.
			const float scale = 1.3f + (float)((h >> 16) % 100) / 100.0f;
			const float poke = (float)((h >> 20) % 8);  // how far towards the playfield
			const float x = edge == 0 ? l3d_field_x() + poke - 16.0f : l3d_field_x() + l3d_field_w() - poke + 16.0f;
			if (l3d_frame.object_count == L3D_MAX_OBJECTS)
				return;
			L3DObject *object = &l3d_frame.objects[l3d_frame.object_count++];
			memset(object, 0, sizeof(*object));
			object->model = model;
			object->x = x;
			object->y = y;
			object->layer = L3D_GROUND_ENEMY;
			object->yaw = (float)((h >> 4) % 360);
			object->roll = edge == 0 ? 180.0f : 0.0f;  // (standing on the edge, into the window)
			object->scale = scale;
			object->vy = DECOR_PACE * backMove;
		}
}

// Whether the frame is in open space (L3DFrame space): only presentation (the 3D view's deep space
// under background 1's empty pixels), the game's own stars stay as they are.
static void note_space(void)
{
	static Uint32 stars_level = UINT32_MAX;  // l3d_level_frame of the level the starfield was last on in
	static bool was_space = false;  // the frame before (a field about half covered doesn't flicker in and out of space)
	l3d_frame.space = l3d_frame.star_count > 0;
	if (l3d_frame.space)
	{
		stars_level = l3d_level_frame;
		was_space = true;
		return;
	}
	const bool held = was_space;
	was_space = false;
	const bool starless = stars_level != l3d_level_frame;
	for (int b = 0; b < l3d_frame.background_count; ++b)
	{
		if (l3d_frame.backgrounds[b].set != 1)
			continue;
		const L3DLayer *layer = &l3d_frame.layers[l3d_frame.backgrounds[b].layer];
		int empty = 0, all = 0;
		for (int y = L3D_OVERSCAN; y < L3D_OVERSCAN + L3D_PLAYFIELD_H; y += 2)
			for (int x = l3d_field_x(); x < l3d_field_x() + l3d_field_w(); x += 2)
			{
				const int i = y * L3D_WIDTH + x;
				++all;
				empty += !layer->cover[i] || layer->index[i] == 0;
			}
		if (starless ? empty * 20 > all : empty * 2 > all || (held && empty * 5 > all))
		{
			l3d_frame.hollow = starless;
			l3d_frame.space = was_space = !starless;
			l3d_frame.star_layer = l3d_frame.backgrounds[b].layer;
		}
		return;
	}
}

void l3d_frame_end(void)
{
	if (!l3d_capturing)
		return;

	note_space();
	add_side_decor();
	end_phase();
	phase_kind = PHASE_NONE;
	l3d_capturing = false;
	frame_ready = true;
	dev_log_sprites_frame();  // (TYR3D_LOG_SPRITES)
}

bool l3d_take_frame(void)
{
	const bool ready = frame_ready;
	frame_ready = false;
	return ready;
}

L3DLayerType l3d_current_layer(void)
{
	return phase_type;
}

bool l3d_add_object(int model, float x, float y, float height, float yaw, float roll, Uint8 filter)
{
	if (!l3d_capturing)
		return false;
	if (l3d_frame.object_count == L3D_MAX_OBJECTS)
		return true;  // drop it rather than mixing a sprite into the frame

	L3DObject *object = &l3d_frame.objects[l3d_frame.object_count++];
	memset(object, 0, sizeof(*object));
	object->model = model;
	object->x = x;
	object->y = y;
	object->layer = phase_type;
	object->height = height;
	object->yaw = yaw;
	object->roll = roll;
	object->filter = filter;
	object->phase = phase_number;
	return true;
}

void l3d_ghost_last_object(void)
{
	if (l3d_capturing && l3d_frame.object_count > 0)
		l3d_frame.objects[l3d_frame.object_count - 1].ghost = true;
}

void l3d_appear_last_object(float shown)
{
	if (l3d_capturing && l3d_frame.object_count > 0 && shown < 1.0f)
		l3d_frame.objects[l3d_frame.object_count - 1].appear =
			(Uint8)SDL_clamp((int)(shown * (L3D_APPEAR_STEPS + 1)) + 1, 1, L3D_APPEAR_STEPS);
}

// Where keyed objects were in the frames they were last seen in (open addressing by key).
#define MOTION_SLOTS 2048
#define MOTION_MAX_STEP 24.0f  // game pixels a frame; more is a jump

static struct
{
	Uint32 key;    // 0 = free
	Uint32 frame;  // l3d_frame_number when seen
	float x, y;
	Uint32 first;  // l3d_frame_number since when it has been seen every frame
	Uint32 steady; // since when it has been seen every frame without a jump (l3d_key_steady)
	bool popped;   // first seen inside the playfield, not coming into it (l3d_key_shown)
} motion[MOTION_SLOTS];

// Whether a point (game screen coordinates) is where the 3D view shows the playfield: across it, and
// down from the top of its part above the screen (l3d_field_ahead).
static bool in_sight(float x, float y)
{
	const float left = l3d_field_wide ? 0.0f : (float)L3D_PLAYFIELD_X;
	const float right = l3d_field_wide ? (float)L3D_WIDTH : (float)(L3D_PLAYFIELD_X + L3D_PLAYFIELD_W);
	return x > left - 6 && x < right + 6 && y > -l3d_field_ahead - 10 && y < L3D_PLAYFIELD_H + 10;
}

static bool last_key_new = false;

static int key_slot(Uint32 key)
{
	Uint32 slot = (key * 2654435761u) % MOTION_SLOTS;
	for (int probe = 0; probe < 16; ++probe, slot = (slot + 1) % MOTION_SLOTS)
		if (motion[slot].key == key)
			return (int)slot;
	return -1;
}

void l3d_key_last_object(Uint32 key, float *vx, float *vy)
{
	last_key_new = false;
	float dx = 0, dy = 0;
	if (l3d_capturing && l3d_frame.object_count > 0 && key != 0)
	{
		L3DObject *object = &l3d_frame.objects[l3d_frame.object_count - 1];
		// Its own slot, wherever it is, before a free one: one that another key left nearer its place since took it for
		// new, so it stood still for a frame and faded in again in the middle of the screen.
		int slot = key_slot(key);
		Uint32 place = (key * 2654435761u) % MOTION_SLOTS;
		for (int probe = 0; probe < 16 && slot < 0; ++probe, place = (place + 1) % MOTION_SLOTS)
			if (motion[place].key == 0 || motion[place].frame + 2 < l3d_frame_number)
				slot = (int)place;
		if (slot >= 0)
		{
			last_key_new = !(motion[slot].key == key && motion[slot].frame + 1 == l3d_frame_number);
			if (last_key_new)
			{
				motion[slot].first = motion[slot].steady = l3d_frame_number;
				motion[slot].popped = in_sight(object->x, object->y);
			}
			else
			{
				dx = object->x - motion[slot].x;
				dy = object->y - motion[slot].y;
				if (fabsf(dx) > MOTION_MAX_STEP || fabsf(dy) > MOTION_MAX_STEP)
				{
					dx = dy = 0;
					motion[slot].steady = l3d_frame_number;
				}
			}
			motion[slot].key = key;
			motion[slot].frame = l3d_frame_number;
			motion[slot].x = object->x;
			motion[slot].y = object->y;
		}
		object->vx = dx;
		object->vy = dy;
		object->key = key;
	}
	if (vx != NULL)
		*vx = dx;
	if (vy != NULL)
		*vy = dy;
}

float l3d_pointer_lead[2];

void l3d_open_last_object(Uint8 sides)
{
	if (l3d_capturing && l3d_frame.object_count > 0)
		l3d_frame.objects[l3d_frame.object_count - 1].open_sides = sides;
}

void l3d_layer_last_object(L3DLayerType type)
{
	if (l3d_capturing && l3d_frame.object_count > 0)
		l3d_frame.objects[l3d_frame.object_count - 1].layer = type;
}

void l3d_enemy_last_object(char sheet, unsigned int first_sprite)
{
	if (l3d_capturing && l3d_frame.object_count > 0)
	{
		l3d_frame.objects[l3d_frame.object_count - 1].enemy_sheet = sheet;
		l3d_frame.objects[l3d_frame.object_count - 1].enemy_sprite = (Uint16)first_sprite;
	}
}

void l3d_group_last_object(Uint32 group, Uint8 link)
{
	if (l3d_capturing && l3d_frame.object_count > 0)
	{
		l3d_frame.objects[l3d_frame.object_count - 1].group = group;
		l3d_frame.objects[l3d_frame.object_count - 1].group_link = link;
	}
}

void l3d_standin_last_object(Uint8 mode)
{
	if (l3d_capturing && l3d_frame.object_count > 0)
		l3d_frame.objects[l3d_frame.object_count - 1].standin = mode;
}

void l3d_pointer_last_object(void)
{
	if (l3d_capturing && l3d_frame.object_count > 0)
		l3d_frame.objects[l3d_frame.object_count - 1].pointer = true;
}

void l3d_new_object_velocity(float vx, float vy, float *out_vx, float *out_vy)
{
	L3DObject *object = l3d_capturing && l3d_frame.object_count > 0 ? &l3d_frame.objects[l3d_frame.object_count - 1] : NULL;
	if (object != NULL && last_key_new)
	{
		object->vx = vx;
		object->vy = vy;
	}
	if (out_vx != NULL)
		*out_vx = object != NULL ? object->vx : 0;
	if (out_vy != NULL)
		*out_vy = object != NULL ? object->vy : 0;
}

bool l3d_key_position(Uint32 key, float *x, float *y)
{
	Uint32 slot = (key * 2654435761u) % MOTION_SLOTS;
	for (int probe = 0; probe < 16; ++probe, slot = (slot + 1) % MOTION_SLOTS)
		if (motion[slot].key == key)
		{
			*x = motion[slot].x;
			*y = motion[slot].y;
			return true;
		}
	return false;
}

float l3d_key_shown(Uint32 key)
{
	const int slot = key_slot(key);
	if (slot < 0 || !motion[slot].popped || l3d_frame_number - motion[slot].first >= L3D_APPEAR_FRAMES)
		return 1.0f;
	return (float)(l3d_frame_number - motion[slot].first + 1) / (L3D_APPEAR_FRAMES + 1);
}

float l3d_key_shown_if_drawn(Uint32 key)
{
	return key_slot(key) < 0 ? -1.0f : l3d_key_shown(key);
}

void l3d_key_continue(Uint32 key, Uint32 from)
{
	const int slot = key_slot(key), from_slot = key_slot(from);
	if (slot < 0 || from_slot < 0 || motion[slot].first != l3d_frame_number || motion[slot].frame != l3d_frame_number ||
	    motion[from_slot].frame + 1 < l3d_frame_number)
		return;
	motion[slot].first = motion[from_slot].first;
	motion[slot].popped = motion[from_slot].popped;
}

Uint32 l3d_key_steady(Uint32 key)
{
	const int slot = key_slot(key);
	return slot < 0 ? 0 : motion[slot].steady;
}

bool l3d_key_seen(Uint32 key)
{
	Uint32 slot = (key * 2654435761u) % MOTION_SLOTS;
	for (int probe = 0; probe < 16; ++probe, slot = (slot + 1) % MOTION_SLOTS)
		if (motion[slot].key == key)
			return motion[slot].frame + 1 >= l3d_frame_number;
	return false;
}

#define FROST_BLAST_SHAPE 33  // (weapon 87's, which lasts 4 ticks: fresh is its first drawn)

bool l3d_add_option_shot(unsigned int shape, int x, int y, float step_x, float step_y, Uint32 key, bool fresh)
{
	// Its model on the shape's middle (blit_sprite_blend draws it from its top left at x, y), moving between ticks as
	// a shot does (l3d_add_shot), its glow the line's (glow=) or none.
	if (!l3d_capturing || !m3d_enabled || !sprite_exists(OPTION_SHAPES, shape))
		return false;
	M3DAppearance look = { 0 };
	if (!m3d_option_shot_appearance(shape, &look))
	{
		if (shape != FROST_BLAST_SHAPE)
			return false;
		// (a burst of light and cold, not a thing: drawn flat it was a pixelled teal disc)
		const float w = get_sprite_width(OPTION_SHAPES, shape), h = get_sprite_height(OPTION_SHAPES, shape);
		if (fresh)
			p3d_frost_blast(x + w / 2, y + h / 2, l3d_layer_height(L3D_PLAYER) - l3d_terrain_headroom, SDL_max(w, h) / 2);
		return true;
	}
	const float cx = x + get_sprite_width(OPTION_SHAPES, shape) / 2.0f, cy = y + get_sprite_height(OPTION_SHAPES, shape) / 2.0f;
	const int index = l3d_frame.object_count;
	if (!l3d_add_object(look.model, cx + look.at_dx, cy + look.at_dy, look.height, look.yaw, 0.0f, 0))
		return false;
	if (l3d_frame.object_count > index)  // (not dropped)
		l3d_frame.objects[index].scale = look.scale;
	const bool jump = fabsf(step_x) > MOTION_MAX_STEP || fabsf(step_y) > MOTION_MAX_STEP;
	float vx, vy;
	l3d_key_last_object(key, NULL, NULL);
	l3d_new_object_velocity(jump ? 0.0f : step_x, jump ? 0.0f : step_y, &vx, &vy);
	if (look.glow_size > 0)
	{
		if (look.glow_has_rgb)
			l3d_add_rgb_glow(cx + look.glow_dx, cy + look.glow_dy, look.glow_size, look.glow_strength, look.glow_rgb, vx, vy);
		else if (look.glow_color != 0)
			l3d_add_color_glow(cx + look.glow_dx, cy + look.glow_dy, look.glow_size, look.glow_strength, look.glow_color, vx, vy);
	}
	return true;
}

#define MAX_DEPARTED 96  // shots flying on past the top of the screen (l3d_shot_departed)
#define L3D_KEY_DEPARTED 0x60000u

bool l3d_add_shot(const void *sheet, unsigned int sprite, int x, int y, float step_x, float step_y, bool at_gun, Uint32 key)
{
	if (!l3d_capturing || !m3d_enabled)
		return false;
	// A model of its own (models.cfg "shot" lines), or the sprite with volume.
	M3DAppearance look = { 0 };
	float yaw = 0.0f;
	if (m3d_shot_appearance(sheet == &spriteSheet12, sprite, &look))
	{
		yaw = look.yaw + (look.spin != 0 ? fmodf(look.spin * l3d_frame_number + (float)(key & 63) * 47.0f, 360.0f) : 0.0f);
		const int index = l3d_frame.object_count;
		if (!l3d_add_object(look.model, x + 6.0f + look.at_dx, y + 7.0f + look.at_dy, look.height, yaw, 0.0f, 0))
			return false;
		if (l3d_frame.object_count > index)  // (not dropped)
			l3d_frame.objects[index].scale = look.scale;
	}
	else if (!l3d_add_volume(sheet, sprite, false, V3D_STYLE_FLAT, x + 6.0f, y + 7.0f, 0.0f, 0.0f, 0.0f, 0))
		return false;
	// It moves on as it moved since the last frame; in the frame it is first seen in, by its own step (else a new
	// shot stands still until the next tick, and a Laser's beam opens a gap above the ship between ticks).
	const bool jump = fabsf(step_x) > MOTION_MAX_STEP || fabsf(step_y) > MOTION_MAX_STEP;
	float vx, vy;
	l3d_key_last_object(key, NULL, NULL);
	l3d_new_object_velocity(jump ? 0.0f : step_x, jump ? 0.0f : step_y, &vx, &vy);
	// A beam's segment (beam; beams run up or down the screen): in the frame it is fired, a copy of it stays where it
	// was fired (moving only sideways, with the gun), so that between ticks the beam, moving on, still reaches the gun.
	if (look.beam && at_gun && last_key_new && key - L3D_KEY_DEPARTED >= MAX_DEPARTED)
	{
		const int index = l3d_frame.object_count;
		if (l3d_add_object(look.model, x + 6.0f + look.at_dx, y + 7.0f + look.at_dy, look.height, yaw, 0.0f, 0) &&
		    l3d_frame.object_count > index)
		{
			l3d_frame.objects[index].scale = look.scale;
			l3d_frame.objects[index].vx = vx;
		}
	}
	// Its glow: the shot line's (glow=, for a model that glows on its own), else the sprite's brightest colour.
	if (look.glow_size != 0)
	{
		const float size = look.glow_size < 0 ? -look.glow_size * 12.0f : look.glow_size;
		if (look.glow_has_rgb)
			l3d_add_rgb_glow(x + 6.0f + look.glow_dx, y + 7.0f + look.glow_dy, size, look.glow_strength, look.glow_rgb, vx, vy);
		else
			l3d_add_color_glow(x + 6.0f + look.glow_dx, y + 7.0f + look.glow_dy, size, look.glow_strength,
			                   look.glow_color != 0 ? look.glow_color : l3d_sprite_glow_color(sheet, sprite, false), vx, vy);
	}
	else
	{
		l3d_add_glow(sheet, sprite, x, y);
		l3d_last_glow_velocity(vx, vy);
	}
	// Missiles leave smoke (with Effects; at the shots' height, the particles adding the terrain's room).
	if (look.trail && settings3d.effects && (vx != 0 || vy != 0))
		p3d_trail(x + 6.0f, y + 7.0f, vx, vy, l3d_layer_height(L3D_PLAYER) - l3d_terrain_headroom, P3D_TRAIL_SMOKE, 0);
	return true;
}

#define DEPARTED_FAR (-280)  // game pixels: where they are gone for good
#define DEPARTED_ASIDE 240   // (and beside the screen; below it, 200)

static struct
{
	const void *sheet;
	Uint16 sprite;
	float x, y, vx, vy;
	bool live;
} departed[MAX_DEPARTED];

void l3d_shot_departed(const void *sheet, unsigned int sprite, int x, int y, int vx, int vy)
{
	if (!l3d_enabled || (vy >= 0 && vx == 0))
		return;
	for (int i = 0; i < MAX_DEPARTED; ++i)
		if (!departed[i].live)
		{
			departed[i].sheet = sheet;
			departed[i].sprite = (Uint16)sprite;
			departed[i].x = (float)x;
			departed[i].y = (float)y;
			departed[i].vx = (float)vx;
			departed[i].vy = (float)vy;
			departed[i].live = true;
			return;
		}
}

void l3d_draw_departed_shots(void)
{
	for (int i = 0; i < MAX_DEPARTED; ++i)
	{
		if (!departed[i].live)
			continue;
		departed[i].x += departed[i].vx;
		departed[i].y += departed[i].vy;
		if (departed[i].y < DEPARTED_FAR || departed[i].y > 200 || departed[i].x < -DEPARTED_ASIDE ||
		    departed[i].x > L3D_WIDTH + DEPARTED_ASIDE || !l3d_capturing)
		{
			departed[i].live = false;
			continue;
		}
		// As it was drawn on the screen: its model (a missile flies on as one, its smoke behind it), or its sprite with
		// volume (models off: the volume, as ever).
		if (m3d_enabled)
		{
			l3d_add_shot(departed[i].sheet, departed[i].sprite, (int)departed[i].x, (int)departed[i].y, departed[i].vx,
			             departed[i].vy, false, L3D_KEY_DEPARTED + (Uint32)i);
			continue;
		}
		if (l3d_add_volume(departed[i].sheet, departed[i].sprite, false, V3D_STYLE_FLAT, departed[i].x + 6.0f,
		                   departed[i].y + 7.0f, 0.0f, 0.0f, 0.0f, 0))
		{
			l3d_key_last_object(L3D_KEY_DEPARTED + (Uint32)i, NULL, NULL);
			l3d_add_glow(departed[i].sheet, departed[i].sprite, (int)departed[i].x, (int)departed[i].y);
			l3d_last_glow_velocity(departed[i].vx, departed[i].vy);
		}
	}
}

void l3d_clear_departed_shots(void)
{
	memset(departed, 0, sizeof(departed));
}

void l3d_last_glow_velocity(float vx, float vy)
{
	if (l3d_capturing && l3d_frame.glow_count > 0)
	{
		l3d_frame.glows[l3d_frame.glow_count - 1].vx = vx;
		l3d_frame.glows[l3d_frame.glow_count - 1].vy = vy;
	}
}

void l3d_last_glow_light(float share)
{
	if (l3d_capturing && l3d_frame.glow_count > 0)
		l3d_frame.glows[l3d_frame.glow_count - 1].light = share;
}

void l3d_last_glow_lift(float lift)
{
	if (l3d_capturing && l3d_frame.glow_count > 0)
		l3d_frame.glows[l3d_frame.glow_count - 1].lift = lift;
}

void l3d_pointer_last_glow(void)
{
	if (l3d_capturing && l3d_frame.glow_count > 0)
		l3d_frame.glows[l3d_frame.glow_count - 1].pointer = true;
}

bool l3d_add_volume(const void *sheet, unsigned int sprite, bool large, int style, float x, float y, float height,
                    float yaw, float roll, Uint8 filter)
{
	if (!l3d_add_object(L3D_VOLUME, x, y, height, yaw, roll, filter))
		return false;
	if (l3d_frame.object_count > 0)
	{
		L3DObject *object = &l3d_frame.objects[l3d_frame.object_count - 1];
		if (object->model == L3D_VOLUME)
		{
			object->sheet = sheet;
			object->sprite = (Uint16)sprite;
			object->large = large;
			object->style = (Uint8)style;
		}
	}
	return true;
}

void l3d_add_background(int set, Uint8 **top_row, Uint8 **position, Uint8 **wrap, Uint8 **wrap_to,
                        int x, int top_y, bool blend)
{
	if (!l3d_capturing || l3d_frame.background_count == L3D_MAX_BACKGROUNDS)
		return;

	L3DBackground *background = &l3d_frame.backgrounds[l3d_frame.background_count++];
	// The phase's layer exists from here on, even if the background changes no pixel on screen.
	background->layer = (int)(new_layer(phase_type) - l3d_frame.layers);
	background->set = (Uint8)set;
	background->blend = blend;
	background->top_row = b3d_map_entry(set, top_row);
	background->position = b3d_map_entry(set, position);
	background->wrap = b3d_map_entry(set, wrap);
	background->wrap_to = b3d_map_entry(set, wrap_to);
	background->x = x;
	background->top_y = top_y;
	background->effect_count = 0;
	background->phase = phase_number;
}

void l3d_add_star(Uint16 position, Uint8 color, bool bright)
{
	if (!l3d_capturing || l3d_frame.star_count == L3D_MAX_STARS)
		return;

	if (l3d_frame.star_count == 0)
		l3d_frame.star_layer = (int)(new_layer(phase_type) - l3d_frame.layers);
	L3DStar *star = &l3d_frame.stars[l3d_frame.star_count++];
	star->position = position;
	star->color = color;
	star->bright = bright;
}

void l3d_add_value(float x, float y, int value, float age, float step)
{
	if (!l3d_capturing || l3d_frame.value_count == L3D_MAX_VALUES)
		return;
	l3d_frame.values[l3d_frame.value_count++] = (L3DValue){ x, y, value, age, step };
}

// What the 3D view needs to know of a sprite's colours, cached per sheet and sprite.
typedef struct
{
	Uint8 glow;  // palette index of the brightest pixel (by the shade within its ramp, then
	             // coloured over grey), or 0
	Uint8 ramp;  // ramp of the main colour
} SpriteColors;

static SpriteColors sprite_colors(const Sprite2_array *sheet, unsigned int sprite, bool large)
{
	enum { SHEETS = 6, SPRITES = 1024 };
	static const void *cached_sheet[SHEETS];
	static const Uint8 *cached_data[SHEETS];
	static SpriteColors cached_colors[SHEETS][2][SPRITES];
	static bool cached[SHEETS][2][SPRITES];
	static SDL_Surface *scratch = NULL;

	const SpriteColors none = { 0, 0 };
	int slot = -1;
	for (int i = 0; i < SHEETS; ++i)
		if (cached_sheet[i] == sheet && cached_data[i] == sheet->data)
			slot = i;
	if (slot < 0)
	{
		static int next = 0;
		slot = next;
		next = (next + 1) % SHEETS;
		cached_sheet[slot] = sheet;
		cached_data[slot] = sheet->data;
		memset(cached[slot], 0, sizeof(cached[slot]));
	}
	if (sprite >= SPRITES)
		return none;
	if (cached[slot][large][sprite])
		return cached_colors[slot][large][sprite];

	if (scratch == NULL)
		scratch = SDL_CreateSurface(48, 48, SDL_PIXELFORMAT_INDEX8);
	SpriteColors result = none;
	if (scratch != NULL)
	{
		SDL_FillSurfaceRect(scratch, NULL, 0);
		(large ? blit_sprite2x2 : blit_sprite2)(scratch, 8, 8, *sheet, sprite);
		int best_score = -1;
		unsigned int ramp_use[16] = { 0 };
		for (int y = 0; y < scratch->h; ++y)
			for (int x = 0; x < scratch->w; ++x)
			{
				const Uint8 index = ((const Uint8 *)scratch->pixels)[y * scratch->pitch + x];
				if (index == 0)
					continue;
				const int score = (index & 0x0f) * 16 + (index >> 4 != 0);  // a bright shade, coloured if possible
				if (score > best_score)
				{
					best_score = score;
					result.glow = index;
				}
				if ((index & 0x0f) >= 3)
					++ramp_use[index >> 4];
			}
		for (int r = 1; r < 16; ++r)
			if (ramp_use[r] > ramp_use[result.ramp])
				result.ramp = (Uint8)r;
	}
	cached[slot][large][sprite] = true;
	cached_colors[slot][large][sprite] = result;
	return result;
}

static void add_glow(float x, float y, float size, float strength, Uint8 color)
{
	if (!l3d_capturing || l3d_frame.glow_count == L3D_MAX_GLOWS || color == 0)
		return;
	L3DGlow *glow = &l3d_frame.glows[l3d_frame.glow_count++];
	glow->x = x;
	glow->y = y;
	glow->vx = glow->vy = 0;
	glow->size = size;
	glow->strength = strength;
	glow->layer = (Uint8)phase_type;
	glow->phase = phase_number;
	glow->color = color;
	glow->has_rgb = false;
	glow->pointer = false;
	glow->light = 1.0f;
	glow->lift = 0.0f;
}

#define SHIELD_FRAMES 12

static Uint32 shield_hit_at[2] = { 0, 0 };  // l3d_frame_number + 1 of the last hit, 0 none

void l3d_shield_hit(int player_index)
{
	if (player_index >= 0 && player_index < 2)
		shield_hit_at[player_index] = l3d_frame_number + 1;
	p3d_add_shake(0.3f);
}

float l3d_shield_glow(int player_index)
{
	if (player_index < 0 || player_index >= 2 || shield_hit_at[player_index] == 0)
		return 0;
	const Uint32 since = l3d_frame_number + 1 - shield_hit_at[player_index];
	return since >= SHIELD_FRAMES ? 0.0f : 1.0f - (float)since / SHIELD_FRAMES;
}

bool l3d_add_rgb_glow(float x, float y, float size, float strength, const Uint8 rgb[3], float vx, float vy)
{
	if (!l3d_add_color_glow(x, y, size, strength, 255, vx, vy))
		return false;
	L3DGlow *glow = &l3d_frame.glows[l3d_frame.glow_count - 1];
	glow->has_rgb = true;
	memcpy(glow->rgb, rgb, 3);
	return true;
}

bool l3d_add_color_glow(float x, float y, float size, float strength, Uint8 color, float vx, float vy)
{
	if (!l3d_capturing || l3d_frame.glow_count == L3D_MAX_GLOWS || color == 0)
		return false;
	add_glow(x, y, size, strength, color);
	l3d_last_glow_velocity(vx, vy);
	return true;
}

void l3d_light_column(float x, float half_width)
{
	// Glows close enough to run together, at the phase's height, the ground lit under them; at most 24 of them.
	if (!l3d_capturing || half_width <= 0)
		return;
	static const Uint8 light[3] = { 255, 248, 232 };
	const float top = -(float)l3d_field_ahead, bottom = (float)L3D_PLAYFIELD_H;
	const float size = 2.0f * half_width + 6.0f;
	const float step = SDL_max((bottom - top) / 24.0f, size * 0.35f);
	for (float y = top + step / 2; y < bottom; y += step)
		l3d_add_rgb_glow(x, y, size, 0.16f, light, 0, 0);
}

void l3d_add_glow(const void *sheet, unsigned int sprite, int x, int y)
{
	if (l3d_capturing)
		add_glow(x + 6.0f, y + 7.0f, 13.0f, 0.7f, sprite_colors(sheet, sprite, false).glow);
}

void l3d_add_sprite_glow(const void *sheet, unsigned int sprite, bool large, float x, float y, float size,
                         float strength)
{
	// A light shade of the main colour: the brightest pixel is often a white highlight.
	if (l3d_capturing)
		add_glow(x, y, size, strength, (Uint8)(sprite_colors(sheet, sprite, large).ramp << 4 | 11));
}

Uint8 l3d_sprite_ramp(const void *sheet, unsigned int sprite, bool large)
{
	return sprite_colors(sheet, sprite, large).ramp;
}

Uint8 l3d_sprite_glow_color(const void *sheet, unsigned int sprite, bool large)
{
	return sprite_colors(sheet, sprite, large).glow;
}

void l3d_add_effect(L3DEffect effect, int param)
{
	if (!l3d_capturing)
		return;

	for (int i = 0; i < l3d_frame.background_count; ++i)
	{
		L3DBackground *background = &l3d_frame.backgrounds[i];
		if (background->effect_count == L3D_MAX_EFFECTS)
			continue;
		background->effects[background->effect_count] = (Uint8)effect;
		background->effect_params[background->effect_count] = (Uint8)param;
		++background->effect_count;
	}
	// What the game has drawn by now it recolours too: the ice turns the ground's enemies its own blue (ICE EXIT's balls
	// and berry rings lay glossy black on the white field), the lava red (LAVA II's rock gates stood tan in it).
	if (effect == L3D_EFFECT_ICE || effect == L3D_EFFECT_LAVA)
		for (int i = 0; i < l3d_frame.object_count; ++i)
			if (l3d_frame.objects[i].enemy_sheet != 0)
				l3d_frame.objects[i].filter = effect == L3D_EFFECT_ICE ? L3D_ICE_FILTER : L3D_LAVA_FILTER;
}

void l3d_set_filter(int hue, int brightness)
{
	l3d_frame.filter_hue = hue;
	l3d_frame.filter_brightness = brightness;
}
