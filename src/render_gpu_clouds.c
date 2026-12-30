/*
 * Tyrian3D: the clouds of backgrounds 2 and 3 in the 3D view, as soft canvases and puffs. Part of the
 * renderer, see render_gpu_internal.h.
 */
#include "render_gpu_internal.h"

/* --- Clouds --------------------------------------------------------------------------------------- */

#define CLOUD_SCALE 3      // game pixels per texel

/*
 * Cloud tiles (b3d_tile_is_cloud) of backgrounds 2 and 3 are soft clouds: add_background_batches
 * leaves them out of the tiles it draws, and collect_cloud_tiles takes them from the map over the view
 * and a margin round it (as far as their soft edges, puffs and shadows reach into the view), so that
 * clouds are whole before they come into view. For each background they are drawn into a canvas,
 * blurred into soft edges and shaded by their thickness from the light's side, worked out every
 * CLOUD_SCALE game pixels on a lattice fixed to the map (each texel is made of the same pixels of the
 * map every time the canvas is made again), then put into the texture at CLOUD_FINE times that, the
 * edges' ramps smooth (build_cloud_canvas). The canvas is drawn as two translucent slices at the
 * background's height (some depth in perspective), and once more, dark and faint, where the sun casts
 * its shadow, over the highest ground drawn under it (on the plane, raised ground would hide it).
 * Puffs heaped on the canvas give the clouds volume. The clouds stay above the ground drawn under them,
 * and solids that the game draws over the clouds but the 3D view below them clear the clouds where they
 * stand (note_cloud_ground).
 */
typedef struct
{
	Uint8 set, tile;
	bool flipped, blended;  // blended: the game mixes these clouds half with what is below
	int layer;
	float x, z;
	const Uint32 *colors;
	int map_row, map_column;  // where in the map (the puffs' places are fixed to it)
} CloudTile;

#define MAX_CLOUD_TILES 2048
static CloudTile cloud_tiles[MAX_CLOUD_TILES];
int cloud_tile_count = 0;
Uint32 cloud_page_colors[4][256];  // by set: the colours its tiles are drawn in
// By set: the view its clouds were collected for and what they were collected over (game pixels at
// the tick: the view and the margins), how far the sun moves their shadow, and where its map's first
// column and row are on the screen (the canvas's lattice and its noise go with the map).
static float cloud_view[4][4], cloud_rect[4][4], cloud_shift[4][2], cloud_origin[4][2];

// Room round the view whose clouds are made too (game pixels): their soft edges, wander and puffs
// reach this far into it, their shadows as far again from the side the sun shines from. What is seen
// of them is worked out a little further than the view (CLOUD_SEEN; their shadows' too): puffs reach
// that far into it.
#define CLOUD_MARGIN 60.0f
#define CLOUD_SEEN 30.0f
// How far above the highest ground drawn under them the clouds float at least (their lower slice and
// puffs reach 1.5 below their height).
#define CLOUD_CLEARANCE 4.0f
#define CLOUD_OVER_PLANTS 10.0f
// Texels (CLOUD_SCALE game pixels) the clearing round a solid drawn over the clouds is blurred by, twice.
#define CLOUD_SOLID_BLUR 5
#define CLOUD_SMALL_SOLID_BLUR 2  // over the solids themselves (HOLES's pillar of one tile vanished in the wide blur)
// The canvas's coarse fields (its noise, the depth inside its clouds, their colours) are worked out
// every CLOUD_COARSE texels: the lattice the canvas is fixed to the map by.
#define CLOUD_COARSE 4

static struct
{
	bool used, blended;
	int set, layer;
	float x0, z0;  // game pixels, the canvas's top left
	int w, h;      // texels (CLOUD_SCALE game pixels; CLOUD_FINE times as many in the texture)
	float base;    // the height its clouds float at (cloud_base)
	// A tile of the map the canvas was made with, and where it was then and is now (the canvas is
	// remade every other tick; between, it moves with the map).
	int ref_row, ref_column;
	float ref_x, ref_z, dx, dz;
} cloud_canvases[MAX_CLOUD_CANVASES];

// Puffs: the clouds' volume, heaped on their canvases (cloud_puffs, made with each canvas).
typedef struct
{
	float x, z;        // game pixels, where the canvas was made
	float rise;        // above the clouds' height
	float radius;      // game pixels
	float color[3];    // linear
	float alpha;
	Uint8 variant, canvas;  // variant: how the puff is turned and mirrored
} CloudPuff;

static CloudPuff cloud_puffs[MAX_CLOUD_PUFFS];
static int cloud_puff_count = 0;

// What the frame draws under its clouds (note_cloud_ground): the top of the highest ground (the
// ground's terrain or relief, solids; world height), and the solids (backgrounds 2 and 3 as terrain,
// below what flies), which the game may draw over clouds that the 3D view draws above them.
typedef struct
{
	const L3DBackground *background;
	float top;
} CloudSolid;

float cloud_ground_top = -1e9f;
static CloudSolid cloud_solids[L3D_MAX_BACKGROUNDS];
int cloud_solid_count = 0;

bool clouds_enabled(void)
{
	return m3d_enabled;
}

// Smooth value noise, 0-1, with a lattice of `cell` pixels.
float cloud_noise(float x, float z, float cell, Uint32 seed)
{
	const float fx = x / cell, fz = z / cell;
	const int ix = (int)floorf(fx), iz = (int)floorf(fz);
	float tx = fx - ix, tz = fz - iz;
	tx = tx * tx * (3 - 2 * tx);
	tz = tz * tz * (3 - 2 * tz);
	float corner[4];
	for (int k = 0; k < 4; ++k)
	{
		Uint32 h = (Uint32)(ix + (k & 1)) * 73856093u ^ (Uint32)(iz + (k >> 1)) * 19349663u ^ seed * 83492791u;
		h ^= h >> 13;
		h *= 0x5bd1e995u;
		h ^= h >> 15;
		corner[k] = (h & 0xffffu) / 65535.0f;
	}
	const float top = corner[0] + (corner[1] - corner[0]) * tx, bottom = corner[2] + (corner[3] - corner[2]) * tx;
	return top + (bottom - top) * tz;
}

// Billowing detail: a few octaves of noise.
static float cloud_billows(float x, float z)
{
	return 0.5f * cloud_noise(x, z, 26.0f, 1) + 0.3f * cloud_noise(x, z, 11.0f, 2) + 0.2f * cloud_noise(x, z, 5.0f, 3);
}

// The clouds' noise fields over a canvas (x0, z0: its top left on the map), worked out every
// CLOUD_COARSE texels and filled in between (the noise is smooth at that scale; per texel it would
// cost a frame's time); with `live` (by CLOUD_COARSE x CLOUD_COARSE texels, `qw` across), only there.
enum { CLOUD_WARP_X, CLOUD_WARP_Z, CLOUD_ERODE, CLOUD_BILLOW };

// The cover's edges wander by two octaves of noise (40 and 16 game pixels; CLOUD_WARP_FINE of the finer), up to
// CLOUD_WARP_REACH game pixels each way in all, and are eaten away by CLOUD_ERODE_DEPTH of the erosion noise: with one
// octave, half as far and 0.7, the tiles' straight runs stayed straight, and the clouds read as felt cut-outs.
#define CLOUD_WARP_REACH 72.0f
#define CLOUD_WARP_FINE 0.35f
#define CLOUD_ERODE_DEPTH 0.9f
#define CLOUD_OPACITY 0.6f  // (0.7 hid the shots and enemies under them)

static float cloud_field_at(int which, float x, float z)
{
	switch (which)
	{
	case CLOUD_WARP_X: return (1 - CLOUD_WARP_FINE) * cloud_noise(x, z, 40.0f, 13) + CLOUD_WARP_FINE * cloud_noise(x, z, 16.0f, 15);
	case CLOUD_WARP_Z: return (1 - CLOUD_WARP_FINE) * cloud_noise(x, z, 40.0f, 14) + CLOUD_WARP_FINE * cloud_noise(x, z, 16.0f, 16);
	case CLOUD_ERODE:  return 0.6f * cloud_noise(x, z, 34.0f, 11) + 0.4f * cloud_noise(x, z, 15.0f, 12);
	default:           return cloud_billows(x, z);
	}
}

static void cloud_field(float *out, int w, int h, float x0, float z0, int which, const Uint8 *live, int qw)
{
	enum { MAX_COARSE = CLOUD_TEXELS / CLOUD_COARSE + 2 };
	static float coarse[MAX_COARSE * MAX_COARSE], row[MAX_COARSE];
	const int gw = w / CLOUD_COARSE + 2, gh = h / CLOUD_COARSE + 2;
	for (int gy = 0; gy < gh; ++gy)
		for (int gx = 0; gx < gw; ++gx)
			coarse[gy * gw + gx] = cloud_field_at(which, x0 + (gx * CLOUD_COARSE + 0.5f) * CLOUD_SCALE,
			                                      z0 + (gy * CLOUD_COARSE + 0.5f) * CLOUD_SCALE);
	for (int y = 0; y < h; ++y)
	{
		// (between the lattice's rows, then along the row a lattice step at a time)
		const float ty = (y % CLOUD_COARSE) * (1.0f / CLOUD_COARSE);
		const float *top = &coarse[y / CLOUD_COARSE * gw], *bottom = top + gw;
		for (int g = 0; g < gw; ++g)
			row[g] = top[g] + (bottom[g] - top[g]) * ty;
		float *o = &out[y * w];
		const Uint8 *live_row = live != NULL ? &live[y / CLOUD_COARSE * qw] : NULL;
		for (int x = 0, g = 0; x < w; x += CLOUD_COARSE, ++g)
		{
			if (live_row != NULL && !live_row[g])
				continue;
			const float step = (row[g + 1] - row[g]) * (1.0f / CLOUD_COARSE);
			const int end = x + CLOUD_COARSE < w ? x + CLOUD_COARSE : w;
			float value = row[g];
			for (int k = x; k < end; ++k, value += step)
				o[k] = value;
		}
	}
}

// A background whose cloud tiles are clouds: above the ground's objects. Those the game blends low, under the
// ground's enemies (BG2_LOW: SAVARA's, SAVARA Y's), are clouds too, thin over the enemies drawn after them
// (thin_clouds_over_enemies); light tiles there that aren't clouds are foam (water_overlay).
const L3DFrame *cloud_frame = NULL;

bool low_background(const L3DBackground *background)
{
	return cloud_frame != NULL && cloud_frame->layers[background->layer].type == L3D_BG2_LOW;
}

// A low blended background over water that becomes procedural water, without clouds (foam and sun glare on the
// waves): the water draws its own, so this one isn't drawn at all. (Until 2026-12-23 SAVARA's big white clouds
// were taken for foam and left out.)
bool water_overlay(const L3DBackground *background)
{
	Uint8 rgb[3];
	return settings3d.effects && clouds_enabled() && background->blend && low_background(background) &&
	       !b3d_set_has_clouds(background->set) && b3d_water_color(1, rgb);
}

bool cloud_background(const L3DBackground *background, bool composed)
{
	return clouds_enabled() && background->set >= 2 && background->effect_count == 0 && !composed &&
	       b3d_set_has_clouds(background->set);
}

static void box_blur(float *values, float *scratch, int w, int h, int radius)
{
	for (int y = 0; y < h; ++y)  // rows
	{
		float sum = 0;
		for (int x = -radius; x <= radius; ++x)
			sum += values[y * w + SDL_clamp(x, 0, w - 1)];
		for (int x = 0; x < w; ++x)
		{
			scratch[y * w + x] = sum / (2 * radius + 1);
			sum += values[y * w + SDL_min(x + radius + 1, w - 1)] - values[y * w + SDL_max(x - radius, 0)];
		}
	}
	// Columns, a row at a time (in memory order): a running sum per column.
	static float sums[CLOUD_TEXELS];
	memset(sums, 0, sizeof(float) * (size_t)w);
	for (int y = -radius; y <= radius; ++y)
	{
		const float *row = &scratch[SDL_clamp(y, 0, h - 1) * w];
		for (int x = 0; x < w; ++x)
			sums[x] += row[x];
	}
	const float scale = 1.0f / (2 * radius + 1);
	for (int y = 0; y < h; ++y)
	{
		float *out = &values[y * w];
		const float *add = &scratch[SDL_min(y + radius + 1, h - 1) * w], *sub = &scratch[SDL_max(y - radius, 0) * w];
		for (int x = 0; x < w; ++x)
		{
			out[x] = sums[x] * scale;
			sums[x] += add[x] - sub[x];
		}
	}
}

// Where the clouds of a layer float: at its height, but above the ground drawn under them.
float cloud_base(const float *heights, int layer)
{
	return SDL_max(heights[layer], cloud_ground_top + CLOUD_CLEARANCE);
}

// How far the sun's light moves a cloud's shadow from under it (game pixels across and down the
// screen), for a cloud `drop` above the ground.
static void cloud_shadow_shift(float drop, float shift[2])
{
	const float down = SDL_max(-sun_direction[1], 0.05f);
	shift[0] = sun_direction[0] * drop / down;
	shift[1] = sun_direction[2] * drop / down;
}

// Takes a background's cloud tiles from its map, over the view (game pixels at the tick) and the
// margins round it, for its canvas; `drop`: how high its clouds are above the ground their shadows
// fall on.
void collect_cloud_tiles(const L3DBackground *background, const float view[4], float drop)
{
	static B3DTile found[MAX_CLOUD_TILES * 2];
	const int set = background->set & 3;
	float shift[2];
	cloud_shadow_shift(drop, shift);
	memcpy(cloud_view[set], view, sizeof(cloud_view[set]));
	memcpy(cloud_shift[set], shift, sizeof(cloud_shift[set]));
	float *rect = cloud_rect[set];
	rect[0] = view[0] - CLOUD_MARGIN - SDL_max(shift[0], 0.0f);
	rect[1] = view[1] - CLOUD_MARGIN - SDL_max(shift[1], 0.0f);
	rect[2] = view[2] + CLOUD_MARGIN + SDL_max(-shift[0], 0.0f);
	rect[3] = view[3] + CLOUD_MARGIN + SDL_max(-shift[1], 0.0f);
	const int count = b3d_collect_tiles(background, false, rect[0], rect[1], rect[2], rect[3], found, (int)COUNTOF(found));
	for (int t = 0; t < count; ++t)
	{
		const B3DTile *tile = &found[t];
		if (t == 0)
		{
			// (From the rows the game drew, which follow each other in the map.)
			cloud_origin[set][0] = tile->x - tile->map_column * B3D_TILE_W;
			cloud_origin[set][1] = tile->z - tile->map_row * B3D_TILE_H;
		}
		const int index = tile->cell % B3D_TILES_PER_SET;
		if (tile->cell >= B3D_CELLS || tile->cell / B3D_TILES_PER_SET + 1 != background->set ||
		    !b3d_tile_is_cloud(background->set, index) || cloud_tile_count == MAX_CLOUD_TILES)
			continue;
		cloud_tiles[cloud_tile_count++] = (CloudTile){
			(Uint8)background->set, (Uint8)index, tile->flipped, background->blend, background->layer,
			tile->x, tile->z, cloud_page_colors[background->set], tile->map_row, tile->map_column };
	}
}

// Puts a tile's pixels at the texels' middles onto a canvas of w x h texels (the tile's top left
// `left`, `top` game pixels from the canvas's): 1 into `cover` where it has a pixel; with `tint`,
// their colours and how many into its sums by CLOUD_COARSE x CLOUD_COARSE texels (`qw` across), and
// their brightness into `light`.
static void cloud_point_raster(const Uint8 *data, bool flipped, int left, int top, int w, int h, float *cover,
                               float *const tint[4], float *light, const Uint32 *colors, int qw)
{
	enum { MID = CLOUD_SCALE / 2 };  // (the pixel at a texel's middle)
	const int x_first = SDL_max(0, (int)ceilf((left - MID) / (float)CLOUD_SCALE));
	const int x_last = SDL_min(w - 1, (int)floorf((left + B3D_TILE_W - 1 - MID) / (float)CLOUD_SCALE));
	const int y_first = SDL_max(0, (int)ceilf((top - MID) / (float)CLOUD_SCALE));
	const int y_last = SDL_min(h - 1, (int)floorf((top + B3D_TILE_H - 1 - MID) / (float)CLOUD_SCALE));
	for (int ty = y_first; ty <= y_last; ++ty)
	{
		const Uint8 *row = &data[(ty * CLOUD_SCALE + MID - top) * B3D_TILE_W];
		float *out = &cover[ty * w], *bright = light != NULL ? &light[ty * w] : NULL;
		const int q_row = ty / CLOUD_COARSE * qw;
		for (int tx = x_first; tx <= x_last; ++tx)
		{
			const int px = tx * CLOUD_SCALE + MID - left;
			const Uint8 value = row[flipped ? B3D_TILE_W - 1 - px : px];
			if (value == 0)
				continue;
			out[tx] = 1.0f;
			if (tint != NULL)
			{
				const Uint8 *rgb = (const Uint8 *)&colors[value];
				const int q = q_row + tx / CLOUD_COARSE;
				tint[0][q] += rgb[0];
				tint[1][q] += rgb[1];
				tint[2][q] += rgb[2];
				tint[3][q] += 1;
				bright[tx] = 0.299f * rgb[0] + 0.587f * rgb[1] + 0.114f * rgb[2];
			}
		}
	}
}

// Marks (0-1, blurred) where on a canvas the solids stand that the game draws over the clouds of
// `layer` while the 3D view draws them lower than the clouds (at `base`): the clouds clear there, as
// the game shows those solids over them. False when there is none.
static bool cloud_solid_mask(int layer, float base, float x0, float z0, int w, int h, float *mask, float *scratch)
{
	static B3DTile tiles[MAX_CLOUD_TILES * 2];
	bool any = false;
	for (int s = 0; s < cloud_solid_count; ++s)
	{
		const CloudSolid *solid = &cloud_solids[s];
		if (solid->background->layer <= layer || solid->top > base - 1.5f)
			continue;
		if (!any)
			memset(mask, 0, sizeof(float) * (size_t)(w * h));
		any = true;
		const int count = b3d_collect_tiles(solid->background, false, x0, z0, x0 + w * CLOUD_SCALE, z0 + h * CLOUD_SCALE,
		                                    tiles, (int)COUNTOF(tiles));
		for (int t = 0; t < count; ++t)
		{
			const B3DTile *tile = &tiles[t];
			const Uint8 *data = tile->cell < B3D_CELLS
			                        ? b3d_tile_pixels(tile->cell / B3D_TILES_PER_SET + 1, tile->cell % B3D_TILES_PER_SET)
			                        : NULL;
			if (data != NULL)
				cloud_point_raster(data, tile->flipped, (int)lroundf(tile->x - x0), (int)lroundf(tile->z - z0), w, h, mask,
				                   NULL, NULL, NULL, 0);
		}
	}
	// (blurred wide: the clouds thin out towards the solids rather than stop at their outlines, cut to their shape; the
	// user, 2026-11-11: "oblaci se urezuju u teren")
	if (any)
	{
		static float narrow[CLOUD_TEXELS * CLOUD_TEXELS];
		memcpy(narrow, mask, sizeof(float) * (size_t)(w * h));
		box_blur(narrow, scratch, w, h, CLOUD_SMALL_SOLID_BLUR);
		box_blur(mask, scratch, w, h, CLOUD_SOLID_BLUR);
		box_blur(mask, scratch, w, h, CLOUD_SOLID_BLUR);
		for (int i = 0; i < w * h; ++i)
			mask[i] = SDL_max(mask[i], narrow[i]);
	}
	return any;
}

// Episode 7's clouds (TUNNEL's) come with the PC maps its levels are made from, over enemies that the GBC game always
// shows: they thin out (to CLOUD_HAZE) over the enemies and the ship under them, within HAZE_CORE game pixels of each
// one's centre, whole again at HAZE_REACH.
#define CLOUD_HAZE 0.2f
#define HAZE_CORE 11.0f
#define HAZE_REACH 26.0f

// Whether an enemy the game draws over a background of draw phase `phase` lies over this one.
static bool enemy_above(const L3DObject *o, int phase)
{
	for (int n = 0; n < l3d_frame.object_count; ++n)
	{
		const L3DObject *top = &l3d_frame.objects[n];
		if (top != o && top->enemy_sheet != 0 && top->standin == 0 && top->phase > phase && fabsf(top->x - o->x) < 14 &&
		    fabsf(top->y - o->y) < 16)
			return true;
	}
	return false;
}

// Clouds the game draws under the ground's enemies float over them here: those thin out over the enemies on the
// ground drawn after them (`low`).
static void thin_clouds_over_enemies(int set, bool low, float x0, float z0, int w, int h, float *cover)
{
	int phase = -1;
	for (int b = 0; b < l3d_frame.background_count; ++b)
		if (l3d_frame.backgrounds[b].set == set)
			phase = l3d_frame.backgrounds[b].phase;
	for (int n = 0; n < l3d_frame.object_count; ++n)
	{
		const L3DObject *o = &l3d_frame.objects[n];
		if (o->standin != 0 || (o->enemy_sheet == 0 && !player_ship(o)))
			continue;
		if (low ? o->phase < phase || o->layer != L3D_GROUND_ENEMY : o->phase >= phase)
			continue;
		if (!low && enemy_above(o, phase))
			continue;  // (hidden in the 2D view too: SAVARA's jets under a ring ship lay on top of it)
		const float cx = (o->x - x0) / CLOUD_SCALE - 0.5f, cz = (o->y - z0) / CLOUD_SCALE - 0.5f, reach = HAZE_REACH / CLOUD_SCALE;
		for (int y = SDL_max(0, (int)(cz - reach)); y <= SDL_min(h - 1, (int)(cz + reach) + 1); ++y)
			for (int x = SDL_max(0, (int)(cx - reach)); x <= SDL_min(w - 1, (int)(cx + reach) + 1); ++x)
			{
				const float d = sqrtf((x - cx) * (x - cx) + (y - cz) * (y - cz)) * CLOUD_SCALE;
				const float k = SDL_clamp((d - HAZE_CORE) / (HAZE_REACH - HAZE_CORE), 0.0f, 1.0f);
				const float most = CLOUD_HAZE + (1 - CLOUD_HAZE) * k * k * (3 - 2 * k);
				cover[y * w + x] = SDL_min(cover[y * w + x], most);
			}
	}
}

// A canvas row upsampled across into the texture's CLOUD_FINE (2) texels a texel: the alpha's ramp
// (field 0) through a quadratic B-spline (weights 0.28125, 0.6875, 0.03125 for the texture texel a
// quarter of a texel left of the middle, mirrored right of it: smooth, so that magnified no texel's
// edge shows), the colours (fields 1-3) linearly. A row that isn't `live` is clear.
_Static_assert(CLOUD_FINE == 2, "cloud_upsample_row makes two texture texels of a canvas texel");

static void cloud_upsample_row(float *const fields[4], int w, int y, bool live, float out[4][CLOUD_TEXELS * CLOUD_FINE])
{
	if (!live)  // (far from the clouds: clear)
	{
		memset(out[0], 0, sizeof(float) * (size_t)(w * CLOUD_FINE));
		return;
	}
	for (int k = 0; k < 4; ++k)
	{
		const float *f = fields[k] + y * w;
		float *o = out[k];
		const float a = k == 0 ? 0.28125f : 0.25f, b = k == 0 ? 0.6875f : 0.75f, c = k == 0 ? 0.03125f : 0.0f;
		float left = f[0], mid = f[0];
		for (int x = 0; x < w; ++x)
		{
			const float right = f[x + 1 < w ? x + 1 : x];
			o[2 * x] = a * left + b * mid + c * right;
			o[2 * x + 1] = c * left + b * mid + a * right;
			left = mid;
			mid = right;
		}
	}
}

// Draws one background's cloud tiles into canvas `c` (on the game's ticks); `base`: where its clouds
// float (cloud_base).
/*
 * The clouds' medium (the renderer's lit volumes, render_gpu_volumes.c): each canvas's clouds are also a field of
 * fog in a slab round their height, shaped by their alpha averaged over CLOUD_FOG_STEP texels (CLOUD_FOG_STEP *
 * CLOUD_SCALE game pixels a texel of its texture: the fog is soft), which the sun lights and the models' shadows
 * fall through, and explosions light from inside. The slices and puffs stay, drawn over it.
 */
#define CLOUD_FOG_STEP 2
#define CLOUD_FOG_TEXELS (CLOUD_TEXELS / CLOUD_FOG_STEP)
#define CLOUD_FOG_BELOW 4.0f     // world units under the clouds' height the slab starts
#define CLOUD_FOG_ABOVE 2.0f     // and above it, full
#define CLOUD_FOG_SOFT_TOP 5.0f  // fading out above that
#define CLOUD_FOG_DENSITY 0.10f  // a unit of height, where the clouds are whole (the slab: about half the light through)
#define CLOUD_FOG_SLICES 0.8f    // the slices' opacity with the medium under them
static BTBHGPUTexture *cloud_fog_textures[MAX_CLOUD_CANVASES];
static bool cloud_fog_ready[MAX_CLOUD_CANVASES];

static void cloud_fog_write(int c, const float *alpha, int w, int h)
{
	cloud_fog_ready[c] = false;
	if (!volumes_enabled())
		return;
	if (cloud_fog_textures[c] == NULL)
		cloud_fog_textures[c] = create_texture_filtered(CLOUD_FOG_TEXELS, CLOUD_FOG_TEXELS, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR,
		                                                BTBH_GPU_TEXTURE_FILTER_LINEAR);
	static Uint32 rgba[CLOUD_FOG_TEXELS * CLOUD_FOG_TEXELS];
	memset(rgba, 0, sizeof(rgba));
	for (int fy = 0; fy * CLOUD_FOG_STEP < h; ++fy)
		for (int fx = 0; fx * CLOUD_FOG_STEP < w; ++fx)
		{
			float sum = 0;
			int n = 0;
			for (int y = fy * CLOUD_FOG_STEP; y < SDL_min(h, (fy + 1) * CLOUD_FOG_STEP); ++y)
				for (int x = fx * CLOUD_FOG_STEP; x < SDL_min(w, (fx + 1) * CLOUD_FOG_STEP); ++x, ++n)
					sum += alpha[y * w + x];
			// (as the slices take their ramp: smoothed, so the fog ends where they do, not a halo beyond them over the
			// ground and the solids)
			const float t = SDL_clamp(sum / SDL_max(n, 1), 0.0f, 1.0f), a = t * t * (3 - 2 * t);
			rgba[fy * CLOUD_FOG_TEXELS + fx] = (Uint32)(a * 255.0f + 0.5f) | 0xff000000u;  // (r: the field's channel 0)
		}
	btbh_gpu_texture_update_rgba8(cloud_fog_textures[c], (const uint8_t *)rgba, 0, 0, CLOUD_FOG_TEXELS, CLOUD_FOG_TEXELS);
	cloud_fog_ready[c] = true;
}

int cloud_fog_fields(BTBHGPUSceneVolumeField fields[MAX_CLOUD_CANVASES])
{
	int n = 0;
	for (int c = 0; c < MAX_CLOUD_CANVASES; ++c)
	{
		if (!cloud_canvases[c].used || !cloud_fog_ready[c] || cloud_fog_textures[c] == NULL)
			continue;
		// Where the canvas is now (it moves with its map between the ticks it is made on), at the clouds' height.
		const float speed = background_speed[cloud_canvases[c].set & 3] * ahead;
		const float span = (float)(CLOUD_FOG_TEXELS * CLOUD_FOG_STEP * CLOUD_SCALE);
		const float gx = cloud_canvases[c].x0 + cloud_canvases[c].dx, gz = cloud_canvases[c].z0 + cloud_canvases[c].dz + speed;
		const float base = cloud_canvases[c].base, k = align_scale(base);
		const float wx = align.on ? align.cx + (gx - align.cx) * k : gx, wz = align.on ? align.cz + (gz - align.cz) * k : gz;
		BTBHGPUSceneVolumeField *f = &fields[n++];
		memset(f, 0, sizeof(*f));
		f->texture = cloud_fog_textures[c];
		f->world_rect[0] = wx;
		f->world_rect[1] = wz;
		f->world_rect[2] = wx + span * k;
		f->world_rect[3] = wz + span * k;
		// A slab from under the lower slice up to the upper one, its top soft: the puffs rise out of it.
		f->bottom = base - CLOUD_FOG_BELOW;
		f->top = base + CLOUD_FOG_ABOVE;
		f->top_softness = CLOUD_FOG_SOFT_TOP;
		f->profile_exponent = 0.7f;
		f->density = cloud_canvases[c].blended ? CLOUD_FOG_DENSITY * 0.5f : CLOUD_FOG_DENSITY;
		f->albedo[0] = 0.92f;
		f->albedo[1] = 0.93f;
		f->albedo[2] = 0.96f;
		f->phase_g = 0.35f;  // (brighter looking towards the sun: a silver lining)
		f->light_scale_256 = 384;  // (as bright as the slices over it: lit grey, it dimmed them)
		// Churning slowly, drifting with the wind.
		f->noise_strength = 0.5f;
		f->noise_frequency = 1.0f / 16.0f;
		f->noise_offset[0] = glint_time * 0.25f;
		f->noise_offset[1] = glint_time * 0.05f;
		f->noise_offset[2] = glint_time * 0.1f;
		f->channel = 0;
		f->flags = BTBH_GPU_SCENE_VOLUME_FIELD_BY_HEIGHT;  // (as thick seen at the screen's top as at its bottom)
	}
	return n;
}

void forget_cloud_fog(void)
{
	for (int c = 0; c < MAX_CLOUD_CANVASES; ++c)
	{
		cloud_fog_textures[c] = NULL;  // (freed with the window)
		cloud_fog_ready[c] = false;
	}
}

// The light on a cloud's heaps, over a wider reach than its edges' (from the upper left): how high it stands is how far in
// from its edge it is (`wide`) and its billows. (Without it a big cloud was one white sheet, the brightest thing on
// TYRIAN's screen, with the ship and the shots pale on it: 2026-12-30.)
#define CLOUD_HEAP_REACH 7  // texels to each side
static float cloud_heap_light(const float *wide, const float *billow, int w, int h, int x, int y)
{
	const int left = x >= CLOUD_HEAP_REACH ? x - CLOUD_HEAP_REACH : 0, right = x + CLOUD_HEAP_REACH < w ? x + CLOUD_HEAP_REACH : w - 1;
	const int top = y >= CLOUD_HEAP_REACH ? y - CLOUD_HEAP_REACH : 0, bottom = y + CLOUD_HEAP_REACH < h ? y + CLOUD_HEAP_REACH : h - 1;
	const int a = top * w + left, b = bottom * w + right;
	const float rise = SDL_min(1.0f, wide[b]) - SDL_min(1.0f, wide[a]) + 0.9f * (billow[b] - billow[a]);
	const float light = 0.86f + 0.42f * rise;
	return light < 0.6f ? 0.6f : light > 1.06f ? 1.06f : light;
}

static void build_cloud_canvas(int c, int set, int layer, bool blended, float base)
{
	enum { N = CLOUD_TEXELS * CLOUD_TEXELS, Q = CLOUD_COARSE, QS = CLOUD_TEXELS / CLOUD_COARSE + 1, FW = CLOUD_TEXELS * CLOUD_FINE };
	static float cover[N], scratch[N], wide[N], field_a[N], field_b[N], solid[N], ramp[N], red[N], green[N], blue[N];
	static float light[N], local[N];
	static float small[QS * QS], small_scratch[QS * QS], tint_sums[4][QS * QS];
	static Uint8 live[QS * QS], nearby[QS * QS];
	static float up[3][4][FW];
	static Uint32 rgba[N * CLOUD_FINE * CLOUD_FINE];

	// What the canvas covers: its tiles and room for their soft edges round them, as far as the clouds
	// were collected (beyond, they don't reach into the view).
	float x0 = 1e9f, z0 = 1e9f, x1 = -1e9f, z1 = -1e9f;
	int ref = -1;
	for (int t = 0; t < cloud_tile_count; ++t)
		if (cloud_tiles[t].set == set)
		{
			if (ref < 0)
				ref = t;
			x0 = SDL_min(x0, cloud_tiles[t].x);
			z0 = SDL_min(z0, cloud_tiles[t].z);
			x1 = SDL_max(x1, cloud_tiles[t].x + B3D_TILE_W);
			z1 = SDL_max(z1, cloud_tiles[t].z + B3D_TILE_H);
		}
	const float *rect = cloud_rect[set & 3];
	const float margin = 40;  // room for the soft edges and their wander (game pixels)
	x0 = SDL_max(x0 - margin, rect[0]);
	z0 = SDL_max(z0 - margin, rect[1]);
	x1 = SDL_min(x1 + margin, rect[2]);
	z1 = SDL_min(z1 + margin, rect[3]);
	const float size = CLOUD_TEXELS * CLOUD_SCALE - CLOUD_SCALE * CLOUD_COARSE;  // (room to snap to the lattice)
	if (x1 - x0 > size)
	{
		const float centre = l3d_field_x() + l3d_field_w() / 2.0f;
		x0 = SDL_max(x0, centre - size / 2);
		x1 = x0 + size;
	}
	if (z1 - z0 > size)
		z0 = z1 - size;  // keep the near part
	// On the lattice fixed to the map.
	const float lattice = CLOUD_SCALE * CLOUD_COARSE, ox = cloud_origin[set & 3][0], oz = cloud_origin[set & 3][1];
	x0 = ox + floorf((x0 - ox) / lattice) * lattice;
	z0 = oz + floorf((z0 - oz) / lattice) * lattice;
	const int w = SDL_min(CLOUD_TEXELS, (int)ceilf((x1 - x0) / CLOUD_SCALE));
	const int h = SDL_min(CLOUD_TEXELS, (int)ceilf((z1 - z0) / CLOUD_SCALE));
	cloud_canvases[c].set = set;
	cloud_canvases[c].layer = layer;
	cloud_canvases[c].used = ref >= 0 && w > 0 && h > 0;
	if (!cloud_canvases[c].used)
		return;
	cloud_canvases[c].blended = blended;
	cloud_canvases[c].x0 = x0;
	cloud_canvases[c].z0 = z0;
	cloud_canvases[c].w = w;
	cloud_canvases[c].h = h;
	cloud_canvases[c].base = base;
	cloud_canvases[c].dx = cloud_canvases[c].dz = 0;
	cloud_canvases[c].ref_row = cloud_tiles[ref].map_row;
	cloud_canvases[c].ref_column = cloud_tiles[ref].map_column;
	cloud_canvases[c].ref_x = cloud_tiles[ref].x;
	cloud_canvases[c].ref_z = cloud_tiles[ref].z;
	const float map_x0 = x0 - ox, map_z0 = z0 - oz;  // the canvas's top left on the map

	// The tiles' pixels at the texels' middles, their colours by CLOUD_COARSE x CLOUD_COARSE texels.
	const int qw = (w + Q - 1) / Q, qh = (h + Q - 1) / Q;
	float *const tint[4] = { tint_sums[0], tint_sums[1], tint_sums[2], tint_sums[3] };
	memset(cover, 0, sizeof(float) * (size_t)(w * h));
	memset(light, 0, sizeof(float) * (size_t)(w * h));
	for (int k = 0; k < 4; ++k)
		memset(tint[k], 0, sizeof(float) * (size_t)(qw * qh));
	for (int t = 0; t < cloud_tile_count; ++t)
	{
		const CloudTile *tile = &cloud_tiles[t];
		const Uint8 *data = tile->set == set ? b3d_tile_pixels(tile->set, tile->tile) : NULL;
		if (data != NULL)
			cloud_point_raster(data, tile->flipped, (int)lroundf(tile->x - x0), (int)lroundf(tile->z - z0), w, h, cover, tint,
			                   light, tile->colors, qw);
	}
	// The tiles' own light and shade, lightly softened: how bright they are round each texel, and how
	// much of it they cover.
	memcpy(local, cover, sizeof(float) * (size_t)(w * h));
	box_blur(local, scratch, w, h, 1);
	box_blur(light, scratch, w, h, 1);
	for (int i = 0; i < w * h; ++i)
		light[i] = local[i] > 0.2f ? light[i] / local[i] : 0.0f;
	// Soft edges: the cover blurred (about a gaussian).
	box_blur(cover, scratch, w, h, 2);
	box_blur(cover, scratch, w, h, 2);
	// How deep inside the cloud: its cover blurred widely (at a quarter of the resolution: it is wide
	// and smooth); the clouds' colours, as widely (with the cover's edges eaten away and wandering
	// below, the tiles' own colours at a texel need not be the cloud's there).
	for (int qy = 0; qy < qh; ++qy)
		for (int qx = 0; qx < qw; ++qx)
		{
			const int y_end = SDL_min(qy * Q + Q, h), x_end = SDL_min(qx * Q + Q, w);
			float sum = 0;
			for (int y = qy * Q; y < y_end; ++y)
				for (int x = qx * Q; x < x_end; ++x)
					sum += cover[y * w + x];
			small[qy * qw + qx] = sum / ((y_end - qy * Q) * (x_end - qx * Q));
		}
	// What is worked out: blocks of CLOUD_COARSE x CLOUD_COARSE texels as near a cloud as its edges'
	// wander and shading reach (4 blocks), where they can be seen (the view, and where their shadows
	// fall in it, a little beyond: CLOUD_SEEN); the rest of the canvas stays clear.
	memset(nearby, 0, (size_t)(qw * qh));
	for (int qy = 0; qy < qh; ++qy)
		for (int qx = 0; qx < qw; ++qx)
			if (small[qy * qw + qx] > 1e-4f)
				memset(&nearby[qy * qw + SDL_max(qx - 4, 0)], 1, (size_t)(SDL_min(qx + 4, qw - 1) - SDL_max(qx - 4, 0) + 1));
	for (int qy = 0; qy < qh; ++qy)
		for (int qx = 0; qx < qw; ++qx)
		{
			Uint8 any = 0;
			for (int k = SDL_max(qy - 4, 0); k <= SDL_min(qy + 4, qh - 1) && !any; ++k)
				any = nearby[k * qw + qx];
			live[qy * qw + qx] = any;
		}
	{
		const float *view = cloud_view[set & 3], *shift = cloud_shift[set & 3];
		const float seen[4] = { SDL_min(view[0], view[0] - shift[0]) - CLOUD_SEEN, SDL_min(view[1], view[1] - shift[1]) - CLOUD_SEEN,
		                        SDL_max(view[2], view[2] - shift[0]) + CLOUD_SEEN, SDL_max(view[3], view[3] - shift[1]) + CLOUD_SEEN };
		const float block = CLOUD_SCALE * Q;
		for (int qy = 0; qy < qh; ++qy)
			for (int qx = 0; qx < qw; ++qx)
				if (x0 + (qx + 1) * block < seen[0] || x0 + qx * block > seen[2] || z0 + (qy + 1) * block < seen[1] ||
				    z0 + qy * block > seen[3])
					live[qy * qw + qx] = 0;
	}
	for (int pass = 0; pass < 3; ++pass)
	{
		box_blur(small, small_scratch, qw, qh, 1);
		for (int k = 0; k < 4; ++k)
			box_blur(tint[k], small_scratch, qw, qh, 1);
	}
	{
		double all[4] = { 0, 0, 0, 0 };  // (where no tile is near: the canvas's colour)
		for (int q = 0; q < qw * qh; ++q)
			for (int k = 0; k < 4; ++k)
				all[k] += tint[k][q];
		for (int q = 0; q < qw * qh; ++q)
		{
			const float n = tint[3][q];
			for (int k = 0; k < 3; ++k)
				tint[k][q] = n > 0.02f ? tint[k][q] / n : all[3] > 0 ? (float)(all[k] / all[3]) : 255.0f;
		}
	}
	{
		// (bilinearly: between rows first, then along them, the columns' weights worked out once)
		static int column[CLOUD_TEXELS];
		static float across[CLOUD_TEXELS], between[QS];
		for (int x = 0; x < w; ++x)
		{
			float fx = (x + 0.5f) / Q - 0.5f;
			fx = fx < 0 ? 0 : fx > qw - 1 ? (float)(qw - 1) : fx;
			column[x] = SDL_min((int)fx, qw - 2 > 0 ? qw - 2 : 0);
			across[x] = qw > 1 ? fx - column[x] : 0.0f;
		}
		const float *const quarter[4] = { small, tint[0], tint[1], tint[2] };
		float *const full[4] = { wide, red, green, blue };
		for (int y = 0; y < h; ++y)
		{
			const Uint8 *live_row = &live[y / Q * qw];
			float fy = (y + 0.5f) / Q - 0.5f;
			fy = fy < 0 ? 0 : fy > qh - 1 ? (float)(qh - 1) : fy;
			const int y0 = (int)fy, y1 = SDL_min(y0 + 1, qh - 1);
			const float ty = fy - y0;
			for (int k = 0; k < 4; ++k)
			{
				const float *a = quarter[k] + y0 * qw, *b = quarter[k] + y1 * qw;
				for (int g = 0; g < qw; ++g)
					between[g] = a[g] + (b[g] - a[g]) * ty;
				between[qw] = between[qw - 1];
				float *o = full[k] + y * w;
				for (int x = 0; x < w; ++x)
					if (live_row[x / Q])
					{
						const float *v = &between[column[x]];
						o[x] = v[0] + (v[1] - v[0]) * across[x];
					}
			}
		}
	}
	// The tiles' own light and shade as a factor on the clouds' colour, where the tiles are (`light`).
	for (int y = 0; y < h; ++y)
	{
		const Uint8 *live_row = &live[y / Q * qw];
		for (int x = 0; x < w; ++x)
		{
			const int i = y * w + x;
			if (!live_row[x / Q])
				continue;
			float inside = (local[i] - 0.35f) * 2.0f, factor = 1;
			if (inside > 0)
			{
				inside = inside < 1 ? inside * inside * (3 - 2 * inside) : 1;
				const float own = 0.299f * red[i] + 0.587f * green[i] + 0.114f * blue[i];
				float ratio = light[i] / (own > 1 ? own : 1);
				ratio = ratio < 0.6f ? 0.6f : ratio > 1.4f ? 1.4f : ratio;
				factor = 1 + (ratio - 1) * inside;
			}
			light[i] = factor;
		}
	}
	// The edges wander too: the cover is looked up a little way off, by noise (up to 12 texels), between
	// texels (looked up at the nearest, its edges would step); the tiles' light and shade with it.
	memcpy(scratch, cover, sizeof(float) * (size_t)(w * h));
	memset(cover, 0, sizeof(float) * (size_t)(w * h));
	cloud_field(field_a, w, h, map_x0, map_z0, CLOUD_WARP_X, live, qw);
	cloud_field(field_b, w, h, map_x0, map_z0, CLOUD_WARP_Z, live, qw);
	const float reach = CLOUD_WARP_REACH / CLOUD_SCALE, right = (float)(w - 1), bottom_row = (float)(h - 1);
	for (int y = 0; y < h; ++y)
	{
		const float *warp_x = &field_a[y * w], *warp_z = &field_b[y * w];
		const Uint8 *live_row = &live[y / Q * qw];
		float *out = &cover[y * w];
		for (int x = 0; x < w; ++x)
		{
			if (!live_row[x / Q])
				continue;
			float sx = x + (warp_x[x] - 0.5f) * reach, sz = y + (warp_z[x] - 0.5f) * reach;
			sx = sx < 0 ? 0 : sx > right ? right : sx;
			sz = sz < 0 ? 0 : sz > bottom_row ? bottom_row : sz;
			const int ix = (int)sx, iz = (int)sz;
			const int ix1 = ix + 1 < w ? ix + 1 : ix, iz1 = iz + 1 < h ? iz + 1 : iz;
			const float fx = sx - ix, fz = sz - iz;
			const int a = iz * w + ix, b = iz * w + ix1, d = iz1 * w + ix, e = iz1 * w + ix1;
			const float wa = (1 - fx) * (1 - fz), wb = fx * (1 - fz), wd = (1 - fx) * fz, we = fx * fz;
			out[x] = scratch[a] * wa + scratch[b] * wb + scratch[d] * wd + scratch[e] * we;
			ramp[y * w + x] = light[a] * wa + light[b] * wb + light[d] * wd + light[e] * we;
		}
	}
	// The edges (where it is low) are eaten away by large noise, so that clouds don't keep the tiles'
	// straight borders. Nothing at the canvas's edges (where a cloud the canvas cuts off would end in a
	// line), and the clouds fade out towards the furthest drawn row as the tiles do.
	cloud_field(field_a, w, h, map_x0, map_z0, CLOUD_ERODE, live, qw);
	cloud_field(field_b, w, h, map_x0 + glint_time * 3.0f, map_z0, CLOUD_BILLOW, live, qw);
	for (int y = 0; y < h; ++y)
	{
		float far = (BACKGROUND_AHEAD + z0 + (y + 0.5f) * CLOUD_SCALE) * (1.0f / BACKGROUND_FADE);
		far = far < 0 ? 0 : far > 1 ? 1 : far;
		const float edge_y = SDL_min(y, h - 1 - y) * (1.0f / 6);  // (6 texels in from the edges)
		float *out = &cover[y * w];
		const float *erode = &field_a[y * w], *deep = &wide[y * w];
		const Uint8 *live_row = &live[y / Q * qw];
		for (int x = 0; x < w; ++x)
		{
			if (!live_row[x / Q])
				continue;
			const float c0 = out[x], outer = deep[x] < 1 ? 1 - deep[x] : 0, thin = c0 * 3 < 1 ? c0 * 3 : 1;
			const float thick = c0 - CLOUD_ERODE_DEPTH * erode[x] * outer * thin;
			float edge = SDL_min(x, w - 1 - x) * (1.0f / 6);
			edge = edge < edge_y ? edge : edge_y;
			out[x] = thick <= 0 ? 0 : thick * (edge < 1 ? edge : 1) * far;
		}
	}
	// Clear where solids stand that the game draws over these clouds (a little round them too).
	const bool cleared = cloud_solid_mask(layer, base, x0, z0, w, h, solid, scratch);
	if (cleared)
		for (int i = 0; i < w * h; ++i)
		{
			const float k = SDL_clamp((solid[i] - 0.05f) / 0.55f, 0.0f, 1.0f);
			cover[i] *= 1 - k * k * (3 - 2 * k);
		}
	const bool low = cloud_frame != NULL && cloud_frame->layers[layer].type == L3D_BG2_LOW;
	if (low || episodeNum == EPISODE_GBC)
		thin_clouds_over_enemies(set, low, x0, z0, w, h, cover);

	// Puffs where the cloud is thick, at places fixed to the map: a few per tile, jittered, heaped
	// highest in the middle of the cloud (`wide`), small and sparse at its edges; those that can reach
	// into the view.
	const float *view = cloud_view[set & 3];
	for (int t = 0; t < cloud_tile_count; ++t)
	{
		const CloudTile *tile = &cloud_tiles[t];
		if (tile->set != set || tile->x + B3D_TILE_W < view[0] - CLOUD_SEEN || tile->x > view[2] + CLOUD_SEEN ||
		    tile->z + B3D_TILE_H < view[1] - CLOUD_SEEN || tile->z > view[3] + CLOUD_SEEN)
			continue;
		for (int k = 0; k < 4 && cloud_puff_count < MAX_CLOUD_PUFFS; ++k)
		{
			Uint32 hash = (Uint32)tile->map_row * 73856093u ^ (Uint32)tile->map_column * 19349663u ^ (Uint32)(k + 1) * 83492791u ^
			              (Uint32)set * 2654435761u;
			hash ^= hash >> 13;
			hash *= 0x5bd1e995u;
			hash ^= hash >> 15;
			const float jx = (hash & 0xff) / 255.0f, jz = (hash >> 8 & 0xff) / 255.0f, jr = (hash >> 16 & 0xff) / 255.0f;
			const float px = tile->x + ((k % 2) + jx) * (B3D_TILE_W / 2.0f), pz = tile->z + ((k / 2) + jz) * (B3D_TILE_H / 2.0f);
			const int tx = (int)((px - x0) / CLOUD_SCALE), tz = (int)((pz - z0) / CLOUD_SCALE);
			if (tx < 0 || tx >= w || tz < 0 || tz >= h)
				continue;
			const int i = tz * w + tx;
			const float thickness = cover[i], heap = SDL_min(1.0f, wide[i]);
			// Ragged edges: where the cloud thins, only some places get a puff.
			const float edge_noise = cloud_noise(px - ox, pz - oz, 19.0f, 5);
			if (thickness < 0.35f + 0.35f * edge_noise * (1 - heap))
				continue;
			CloudPuff *puff = &cloud_puffs[cloud_puff_count++];
			puff->x = px;
			puff->z = pz;
			puff->rise = 1.0f + 15.0f * heap * heap + 2.5f * jr;
			puff->radius = 5.0f + 11.0f * heap + 3.0f * jr;
			for (int ch = 0; ch < 3; ++ch)
			{
				const float value = ch == 0 ? red[i] : ch == 1 ? green[i] : blue[i];
				puff->color[ch] = srgb_to_linear((Uint8)SDL_clamp(value + (255.0f - value) * 0.45f, 0.0f, 255.0f));
			}
			const float heap_light = cloud_heap_light(wide, field_b, w, h, tx, tz);
			puff->alpha = SDL_clamp((thickness - 0.35f) * 2.0f, 0.0f, 1.0f) * (0.55f + 0.45f * heap) * (blended ? 0.5f : 0.7f);
			// Lower puffs a little greyer: the clouds' undersides.
			for (int ch = 0; ch < 3; ++ch)
				puff->color[ch] *= (0.82f + 0.18f * SDL_min(1.0f, puff->rise / 12.0f)) * heap_light * heap_light;  // (in linear light)
			puff->variant = (Uint8)(hash >> 24 & 15);
			puff->canvas = (Uint8)c;
		}
	}

	// Each texel's alpha ramp (into `scratch`) and colour: the clouds' colour, with the tiles' own light
	// and shade (`ramp`). Billows: thicker and thinner patches that drift slowly with the wind, fixed to
	// the map. Lit from the upper left: brighter where the cloud thins towards the light, darker on the
	// far side; thin parts let more of the ground through.
	memset(scratch, 0, sizeof(float) * (size_t)(w * h));
	for (int y = 0; y < h; ++y)
	{
		const float *towards_row = &cover[(y >= 3 ? y - 3 : 0) * w], *away_row = &cover[(y + 3 < h ? y + 3 : h - 1) * w];
		const Uint8 *live_row = &live[y / Q * qw];
		for (int x = 0; x < w; ++x)
		{
			if (!live_row[x / Q])
				continue;
			const int i = y * w + x;
			float r = red[i] * ramp[i], g = green[i] * ramp[i], b = blue[i] * ramp[i];
			const float thickness = cover[i], billow = field_b[i];
			const float towards = towards_row[x >= 3 ? x - 3 : 0], away = away_row[x + 3 < w ? x + 3 : w - 1];
			float light = 1.0f + 1.8f * (away - towards);
			light = light < 0.68f ? 0.68f : light > 1.25f ? 1.25f : light;
			const float heap_light = cloud_heap_light(wide, field_b, w, h, x, y);
			const float shade = light * (0.8f + 0.4f * billow) * heap_light;
			float t = (thickness * (0.55f + 0.9f * billow) - 0.06f) * (1 / 0.55f);
			scratch[i] = t < 0 ? 0 : t > 1 ? 1 : t;
			// Clouds whiter than the tiles.
			r = (r + (255.0f - r) * 0.3f) * shade;
			g = (g + (255.0f - g) * 0.3f) * shade;
			b = (b + (255.0f - b) * 0.3f) * shade;
			red[i] = r < 255 ? r : 255;
			green[i] = g < 255 ? g : 255;
			blue[i] = b < 255 ? b : 255;
		}
	}
	// (The alpha ramp, kept for the clouds' medium: cloud_fog_write.)
	static float cloud_fog_alpha[N];
	memcpy(cloud_fog_alpha, scratch, sizeof(float) * (size_t)(w * h));
	// Into the texture at CLOUD_FINE times the resolution (cloud_upsample_row across, the same down).
	const int fw = w * CLOUD_FINE, fh = h * CLOUD_FINE;
	float *const fields[4] = { scratch, red, green, blue };
	static Uint8 row_live[QS];
	for (int qy = 0; qy < qh; ++qy)
		row_live[qy] = memchr(&live[qy * qw], 1, (size_t)qw) != NULL;
	for (int y = 0; y < h && y < 2; ++y)
		cloud_upsample_row(fields, w, y, row_live[y / Q], up[y]);
	for (int y = 0; y < h; ++y)
	{
		if (y >= 1 && y + 1 < h)
			cloud_upsample_row(fields, w, y + 1, row_live[(y + 1) / Q], up[(y + 1) % 3]);
		float(*above)[FW] = up[SDL_max(y - 1, 0) % 3], (*mid)[FW] = up[y % 3], (*below)[FW] = up[SDL_min(y + 1, h - 1) % 3];
		const float *ta = above[0], *tm = mid[0], *tb = below[0];
		const float *ra = above[1], *rm = mid[1], *rb = below[1], *ga = above[2], *gm = mid[2], *gb = below[2];
		const float *ba = above[3], *bm = mid[3], *bb = below[3];
		Uint32 *upper_row = &rgba[(size_t)(2 * y) * fw];
		memset(upper_row, 0, sizeof(Uint32) * (size_t)(2 * fw));
		const Uint8 *live_row = &live[y / Q * qw];
		for (int qx = 0; qx < qw; ++qx)
		{
			if (!live_row[qx])
				continue;
			const int x_end = SDL_min((qx + 1) * Q * CLOUD_FINE, fw);
			for (int x = qx * Q * CLOUD_FINE; x < x_end; ++x)
			{
				Uint8 *upper = (Uint8 *)&upper_row[x], *lower = (Uint8 *)&upper_row[fw + x];
				// (alpha: the ramp smoothed, at most 0.85)
				float t = 0.28125f * ta[x] + 0.6875f * tm[x] + 0.03125f * tb[x];
				upper[3] = (Uint8)(t * t * (3 - 2 * t) * (0.85f * 255.0f) + 0.5f);
				t = 0.03125f * ta[x] + 0.6875f * tm[x] + 0.28125f * tb[x];
				lower[3] = (Uint8)(t * t * (3 - 2 * t) * (0.85f * 255.0f) + 0.5f);
				upper[0] = (Uint8)(0.25f * ra[x] + 0.75f * rm[x] + 0.5f);
				lower[0] = (Uint8)(0.75f * rm[x] + 0.25f * rb[x] + 0.5f);
				upper[1] = (Uint8)(0.25f * ga[x] + 0.75f * gm[x] + 0.5f);
				lower[1] = (Uint8)(0.75f * gm[x] + 0.25f * gb[x] + 0.5f);
				upper[2] = (Uint8)(0.25f * ba[x] + 0.75f * bm[x] + 0.5f);
				lower[2] = (Uint8)(0.75f * bm[x] + 0.25f * bb[x] + 0.5f);
			}
		}
	}
	btbh_gpu_texture_update_rgba8(cloud_texture, (const uint8_t *)rgba, 0, c * CLOUD_TEXELS * CLOUD_FINE, fw, fh);
	// A clear texel beyond the canvas's right and bottom edges, so filtering there fades out.
	static Uint32 clear[CLOUD_TEXELS * CLOUD_FINE + 1];
	if (fw < CLOUD_TEXELS * CLOUD_FINE)
		btbh_gpu_texture_update_rgba8(cloud_texture, (const uint8_t *)clear, fw, c * CLOUD_TEXELS * CLOUD_FINE, 1,
		                              SDL_min(fh + 1, CLOUD_TEXELS * CLOUD_FINE));
	if (fh < CLOUD_TEXELS * CLOUD_FINE)
		btbh_gpu_texture_update_rgba8(cloud_texture, (const uint8_t *)clear, 0, c * CLOUD_TEXELS * CLOUD_FINE + fh,
		                              SDL_min(fw + 1, CLOUD_TEXELS * CLOUD_FINE), 1);
	cloud_fog_write(c, cloud_fog_alpha, w, h);
	if (SDL_getenv("TYR3D_LOG_CLOUDS") != NULL)
		printf("clouds: canvas %d set %d layer %d at %.0f,%.0f, %dx%d texels, height %.1f over ground %.1f%s (frame %u)\n", c,
		       set, layer, x0, z0, w, h, base, cloud_ground_top, cleared ? ", solids over it" : "", l3d_frame_number);
}
static void add_cloud_quad(int c, float height, float x_shift, float z_shift, float shade, float alpha, int *instance_count,
                           int *batch_count)
{
	if (*instance_count >= MAX_INSTANCES || *batch_count >= MAX_BATCHES)
		return;
	const float speed = background_speed[cloud_canvases[c].set & 3] * ahead;
	Mat4 transform = mat4_identity();
	transform.m[0] = (float)(cloud_canvases[c].w * CLOUD_SCALE);
	transform.m[10] = (float)(cloud_canvases[c].h * CLOUD_SCALE);
	transform.m[12] = cloud_canvases[c].x0 + cloud_canvases[c].dx + x_shift;
	transform.m[13] = height;
	transform.m[14] = cloud_canvases[c].z0 + cloud_canvases[c].dz + z_shift + speed;
	float *instance = instances + *instance_count * 24;
	write_instance(instance, &transform, shade);
	motion_shift_set(instance, &transform, cloud_canvases[c].set);
	instance[19] = alpha;

	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = quad_mesh;
	b->first_instance = (*instance_count)++;
	b->instance_count = 1;
	b->albedo_texture = cloud_texture;
	dim_by_fade(b);
	dim_by_filter(b);
	b->uv_scale_x = (float)cloud_canvases[c].w / CLOUD_TEXELS;
	b->uv_scale_y = (float)cloud_canvases[c].h / (CLOUD_TEXELS * MAX_CLOUD_CANVASES);
	b->uv_offset_y = (float)c / MAX_CLOUD_CANVASES;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ALPHA;
}

// The puffs, farthest first (they are blended), as billboards facing the camera.
// The puffs near the player's ship lie under it where the game draws it over the clouds: they reach above its height, and
// covered its nose like glass (SAVARA II). Under the enemies the game draws over them too: SAVARA's ring ships were a
// ghost in the cloud (the critic of both views, 2026-12-23).
#define PUFF_UNDER_SHIP 5.0f   // this much under its height
#define PUFF_UNDER_ENEMY 12.0f // (a puff is as high as wide)
#define PUFF_SHIP_REACH 18.0f  // whole again this far from it

static float puff_under_ships(const CloudPuff *puff, float x, float y, float z)
{
	const __typeof__(cloud_canvases[0]) *canvas = &cloud_canvases[puff->canvas];
	int phase = -1;
	for (int b = 0; b < l3d_frame.background_count; ++b)
		if (l3d_frame.backgrounds[b].set == cloud_canvases[puff->canvas].set)
			phase = l3d_frame.backgrounds[b].phase;
	float under;
	for (int n = 0; n < l3d_frame.object_count; ++n)
	{
		const L3DObject *o = &l3d_frame.objects[n];
		const bool enemy = o->enemy_sheet != 0 && o->standin == 0;
		if ((!enemy && !player_ship(o)) || o->phase <= phase)
			continue;
		const float dx = o->x - x, dz = o->y - z;
		if (enemy)
			under = SDL_max(canvas->base + 1.0f, over_clouds(canvas->set, l3d_layer_height(o->layer) * rgpu_camera.height_scale) -
			                                         PUFF_UNDER_ENEMY * rgpu_camera.height_scale);
		else
			under = (l3d_layer_height(L3D_PLAYER) - PUFF_UNDER_SHIP) * rgpu_camera.height_scale;
		if (y <= under)
			continue;
		const float near = SDL_clamp((puff->radius + 2 * PUFF_SHIP_REACH - sqrtf(dx * dx + dz * dz)) / PUFF_SHIP_REACH, 0.0f, 1.0f);
		y -= (y - under) * near * near * (3 - 2 * near);
	}
	return y;
}

static void add_cloud_puffs(const Camera3D *camera, int *instance_count, int *batch_count)
{
	if (cloud_puff_count == 0 || *batch_count >= MAX_BATCHES)
		return;
	static float depth[MAX_CLOUD_PUFFS];
	static int order[MAX_CLOUD_PUFFS];
	static float position[MAX_CLOUD_PUFFS][3];
	for (int i = 0; i < cloud_puff_count; ++i)
	{
		const CloudPuff *puff = &cloud_puffs[i];
		const float speed = background_speed[cloud_canvases[puff->canvas].set & 3] * ahead;
		// Drifting a little with the wind, bobbing slowly.
		position[i][0] = puff->x + cloud_canvases[puff->canvas].dx + sinf(glint_time * 0.4f + puff->z * 0.05f) * 1.2f;
		position[i][1] = cloud_canvases[puff->canvas].base + puff->rise;
		position[i][2] = puff->z + cloud_canvases[puff->canvas].dz + speed;
		position[i][1] = puff_under_ships(puff, position[i][0], position[i][1], position[i][2]);
		const float d[3] = { position[i][0] - camera->position[0], position[i][1] - camera->position[1],
		                     position[i][2] - camera->position[2] };
		depth[i] = d[0] * camera->forward[0] + d[1] * camera->forward[1] + d[2] * camera->forward[2];
		order[i] = i;
	}
	// Farthest first (insertion sort: they are made in about that order, compare_cloud_puffs).
	for (int i = 1; i < cloud_puff_count; ++i)
	{
		const int o = order[i];
		int j = i - 1;
		while (j >= 0 && depth[order[j]] < depth[o])
		{
			order[j + 1] = order[j];
			--j;
		}
		order[j + 1] = o;
	}
	const int first = *instance_count;
	for (int n = 0; n < cloud_puff_count && *instance_count < MAX_INSTANCES; ++n)
	{
		const CloudPuff *puff = &cloud_puffs[order[n]];
		// Turned a little, mirrored or not, wider than tall.
		const float angle = ((puff->variant & 7) - 3.5f) * 0.09f;
		const float sx = puff->radius * 2.3f * ((puff->variant & 8) ? -1.0f : 1.0f), sy = puff->radius * 1.8f;
		Mat4 transform = mat4_identity();
		transform.m[0] = sx * cosf(angle);
		transform.m[1] = sx * sinf(angle);
		transform.m[4] = -sy * sinf(angle);
		transform.m[5] = sy * cosf(angle);
		transform.m[10] = puff->radius * 2;
		transform.m[12] = position[order[n]][0];
		transform.m[13] = position[order[n]][1];
		transform.m[14] = position[order[n]][2];
		float *instance = instances + *instance_count * 24;
		write_instance(instance, &transform, 1.0f);
		motion_shift_set(instance, &transform, cloud_canvases[puff->canvas].set);
		instance[16] = puff->color[0];
		instance[17] = puff->color[1];
		instance[18] = puff->color[2];
		instance[19] = puff->alpha;
		++*instance_count;
	}
	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = billboard_mesh;
	b->first_instance = first;
	b->instance_count = *instance_count - first;
	b->albedo_texture = puff_texture;
	dim_by_fade(b);
	dim_by_filter(b);
	b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ALPHA;
}

// How high the puffs of a background's clouds reach, for what the game draws over them (layer_base): `base`, the height it
// has otherwise, raised to that over CLOUD_LIFT_TICKS as clouds come into view, or the puffs buried it (TYRIAN's
// fighters). Never as high as the player.
#define CLOUD_PUFF_TOP 22.0f
#define CLOUD_LIFT_TICKS 20
static float cloud_top[4], cloud_lift[4];  // by set

float over_clouds(int set, float base)
{
	const float top = SDL_min(cloud_top[set & 3], (l3d_layer_height(L3D_PLAYER) - 2.0f) * rgpu_camera.height_scale);
	return top > base ? base + (top - base) * cloud_lift[set & 3] : base;
}

static void ease_cloud_lift(void)
{
	bool used[4] = { false };
	for (int c = 0; c < MAX_CLOUD_CANVASES; ++c)
		if (cloud_canvases[c].used)
		{
			used[cloud_canvases[c].set & 3] = true;
			cloud_top[cloud_canvases[c].set & 3] = cloud_canvases[c].base + CLOUD_PUFF_TOP;
		}
	for (int set = 0; set < 4; ++set)
		cloud_lift[set] = SDL_clamp(cloud_lift[set] + (used[set] ? 1.0f : -1.0f) / CLOUD_LIFT_TICKS, 0.0f, 1.0f);
}

// The puffs by how far up the screen they are: about the order of their depth.
static int compare_cloud_puffs(const void *a, const void *b)
{
	const float za = ((const CloudPuff *)a)->z, zb = ((const CloudPuff *)b)->z;
	return za < zb ? -1 : za > zb;
}

void add_cloud_batches(const float *heights, const Camera3D *camera, bool new_frame, int *instance_count,
                              int *batch_count)
{
	// On every other tick the canvases of the tick before move with their maps instead of being
	// made again (it takes milliseconds), unless a canvas's map tile is gone or its background changed.
	static unsigned int cloud_ticks = 0;
	bool rebuild = new_frame && (++cloud_ticks & 1) == 0;
	if (new_frame && !rebuild)
	{
		bool seen[4] = { false };
		for (int t = 0; t < cloud_tile_count; ++t)
			seen[cloud_tiles[t].set & 3] = true;
		for (int c = 0; c < MAX_CLOUD_CANVASES && !rebuild; ++c)
		{
			if (!cloud_canvases[c].used)
				continue;
			bool found = false;
			for (int t = 0; t < cloud_tile_count && !found; ++t)
				if (cloud_tiles[t].set == cloud_canvases[c].set && cloud_tiles[t].map_row == cloud_canvases[c].ref_row &&
				    cloud_tiles[t].map_column == cloud_canvases[c].ref_column && cloud_tiles[t].layer == cloud_canvases[c].layer)
				{
					found = true;
					cloud_canvases[c].dx = cloud_tiles[t].x - cloud_canvases[c].ref_x;
					cloud_canvases[c].dz = cloud_tiles[t].z - cloud_canvases[c].ref_z;
				}
			rebuild = !found;
			seen[cloud_canvases[c].set & 3] = false;
		}
		for (int set = 0; set < 4; ++set)
			rebuild |= seen[set];  // a background with clouds and no canvas
	}
	if (rebuild)
	{
		cloud_puff_count = 0;
		for (int c = 0; c < MAX_CLOUD_CANVASES; ++c)
			cloud_canvases[c].used = false;
		int canvases = 0;
		for (int t = 0; t < cloud_tile_count && canvases < MAX_CLOUD_CANVASES; ++t)
		{
			bool done = false;
			for (int c = 0; c < canvases; ++c)
				done |= cloud_canvases[c].set == cloud_tiles[t].set;
			if (!done)
			{
				const Uint64 start = SDL_GetTicksNS();
				build_cloud_canvas(canvases, cloud_tiles[t].set, cloud_tiles[t].layer, cloud_tiles[t].blended,
				                   cloud_base(heights, cloud_tiles[t].layer));
				if (SDL_getenv("TYR3D_PROFILE") != NULL)
				{
					static Uint64 total = 0;
					static int count = 0;
					total += SDL_GetTicksNS() - start;
					if (++count % 175 == 0)
						printf("clouds: a canvas takes %.2f ms\n", total / 175 / 1e6);
					if (count % 175 == 0)
						total = 0;
				}
				++canvases;
			}
		}
		qsort(cloud_puffs, (size_t)cloud_puff_count, sizeof(cloud_puffs[0]), compare_cloud_puffs);
	}
	if (new_frame)
		ease_cloud_lift();

	for (int c = 0; c < MAX_CLOUD_CANVASES; ++c)
	{
		if (!cloud_canvases[c].used)
			continue;
		// Where the clouds float: above the ground drawn under them.
		const float height = cloud_base(heights, cloud_canvases[c].layer);
		cloud_canvases[c].base = height;
		// The shadow, where the sun's light through the cloud lands on the ground (as from clouds floating
		// higher than their layer), drawn over the highest ground under it: on the plane, raised ground
		// would hide it.
		const float ground = heights[0] + 0.15f;
		float shift[2];
		cloud_shadow_shift(height - ground + 30.0f, shift);
		add_cloud_quad(c, SDL_max(ground, SDL_min(cloud_ground_top + 0.5f, height - 3.0f)), shift[0], shift[1], 0.0f,
		               cloud_canvases[c].blended ? 0.22f : 0.3f, instance_count, batch_count);
		// The cloud: two slices, a little apart, for some depth; clouds the game blends with what is
		// below let about half of it through.
		const float opacity = (cloud_canvases[c].blended ? 0.36f : CLOUD_OPACITY) * (cloud_fog_ready[c] ? CLOUD_FOG_SLICES : 1.0f);
		add_cloud_quad(c, height - 1.5f, 0, 0, 0.94f, opacity, instance_count, batch_count);
		add_cloud_quad(c, height + 1.5f, 0, 0, 1.0f, opacity, instance_count, batch_count);
	}
	// Their volume: puffs heaped on them.
	add_cloud_puffs(camera, instance_count, batch_count);
}

// Notes what the frame draws of a background under the clouds (add_background_batches): its plane at
// `height` as terrain (its relief drawn align_scale times as high about the plane), in relief by tiles,
// or flat; and whether it is a solid. The ground, background 2 drawn with it and the solids are under
// the clouds (the clouds stay above them, their shadows over them).
void note_cloud_ground(const L3DFrame *frame, const L3DBackground *background, float height, bool solid, bool relief)
{
	float top = height;
	if (terrain_background(frame, background))
		top += SDL_max(frame_terrains[background->set]->highest, 0) * align_scale(height);
	else if (relief)
		top += relief_height() * align_scale(height);
	// (Low clouds, under the ground's enemies, lie over its palms too: SAVARA Y's tops stood through them.)
	const B3DVegetation *plants = background->set == 1 ? b3d_vegetation() : NULL;
	if (plants != NULL && plants->set == 1)
		for (int i = 0; i < frame->background_count; ++i)
			if (frame->layers[frame->backgrounds[i].layer].type == L3D_BG2_LOW && b3d_set_has_clouds(frame->backgrounds[i].set))
			{
				top += CLOUD_OVER_PLANTS * align_scale(height);
				break;
			}
	if (background->set == 1 || solid || frame->layers[background->layer].type == L3D_BG2_LOW)
		cloud_ground_top = SDL_max(cloud_ground_top, top);
	if (solid && cloud_solid_count < (int)COUNTOF(cloud_solids))
		cloud_solids[cloud_solid_count++] = (CloudSolid){ background, top };
}

