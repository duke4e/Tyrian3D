/*
 * Tyrian3D: the ground as terrain in the 3D view: the tiles' relief, the terrain's rows as meshes,
 * what stands on the ground and leans with it, and the solids over it. Part of the renderer, see
 * render_gpu_internal.h.
 */
#include "render_gpu_internal.h"

/* --- Terrain relief --------------------------------------------------------------------------- */

/*
 * The ground as terrain (polish): background 1's tiles are heightfields instead of flat quads,
 * their height from the pixels' brightness (light ground high, dark crevices low), shaded by the
 * sun into their vertex colours (faces up keep the pixels' colours) and with skirts down to the
 * tile's base where neighbours don't meet. The tiles then show everything of background 1, inside
 * the playfield too (its captured layer isn't drawn). Water stays flat (procedural water); levels
 * with filters, the starfield or other specials keep the flat ground. TYR3D_RELIEF=<height> sets
 * the relief's height (0 off).
 */
#define RELIEF_GRID_W B3D_TILE_W  // vertices per tile row, minus one
#define RELIEF_GRID_H B3D_TILE_H

static BTBHGPUCustomMesh *relief_meshes[B3D_CELLS];
static bool relief_built[B3D_CELLS];
static unsigned int relief_generation = ~0u;

float relief_height(void)
{
	static float height = -1;
	if (height < 0)
		height = SDL_getenv("TYR3D_RELIEF") != NULL ? (float)SDL_atof(SDL_getenv("TYR3D_RELIEF")) : 8.0f;
	return height;
}

// Whether a frame's ground is shown as terrain: background 1 not composed (filters), no starfield.
// Background 2 drawn under the ground enemies and opaque all over (APPROACH's sea, ICESECRET's ice)
// hides the ground: the ground stays flat under it (no terrain, no relief), and its enemies stand on
// background 2, which is the ground then (its own terrain, where its map has one: ICESECRET).
const L3DBackground *covering_ground(const L3DFrame *frame)
{
	for (int i = 0; i < frame->background_count; ++i)
		if (frame->backgrounds[i].set >= 2 && !frame->backgrounds[i].blend &&
		    frame->layers[frame->backgrounds[i].layer].type == L3D_BG2_LOW && b3d_map_opaque(frame->backgrounds[i].set))
			return &frame->backgrounds[i];
	return NULL;
}

bool ground_covered(const L3DFrame *frame)
{
	return covering_ground(frame) != NULL;
}

bool relief_frame(const L3DFrame *frame, const bool *composed)
{
	if (!m3d_enabled || relief_height() <= 0 || frame->space || ground_covered(frame))
		return false;
	for (int i = 0; i < frame->background_count; ++i)
		if (frame->backgrounds[i].set == 1)
			return !composed[i] && frame->backgrounds[i].effect_count == 0;
	return false;
}

// TYR3D_LOG_GROUND_MODE: how the ground is drawn whenever that changes: as terrain (its map and heights),
// in relief by tiles, or flat and why.
void log_ground(const L3DFrame *frame, const bool *composed)
{
	static char last[192];
	char now[192];
	int g = -1;
	for (int i = 0; i < frame->background_count; ++i)
		if (frame->backgrounds[i].set == 1)
			g = i;
	const unsigned long long map = g >= 0 ? (unsigned long long)b3d_map_hash(1) : 0;
	const B3DTerrain *t = g >= 0 ? b3d_terrain(1) : NULL;
	const L3DBackground *cover = covering_ground(frame);
	if (cover != NULL && cover == lift_ground)
		SDL_snprintf(now, sizeof(now), "terrain %016llx of background %d %d..%d", (unsigned long long)b3d_map_hash(cover->set),
		             cover->set, lift_terrain->lowest, lift_terrain->highest);
	else if (g < 0)
		SDL_snprintf(now, sizeof(now), "none");
	else if (frame_terrains[1] != NULL)
		SDL_snprintf(now, sizeof(now), "terrain %016llx %d..%d%s", map, t->lowest, t->highest, t->hole_count > 0 ? " holes" : "");
	else if (relief_frame(frame, composed))
		SDL_snprintf(now, sizeof(now), "relief %016llx%s", map, t != NULL ? " (terrain not drawn)" : "");
	else
	{
		char terrain[64] = "";
		if (t != NULL)
			SDL_snprintf(terrain, sizeof(terrain), "; terrain %d..%d%s", t->lowest, t->highest, t->holes ? " v2" : " v1");
		SDL_snprintf(now, sizeof(now), "flat %016llx (%s%s)", map,
		             frame->star_count > 0 ? "stars" : composed[g] ? "composed" : frame->backgrounds[g].effect_count > 0 ? "filter" :
		             !m3d_enabled ? "models off" : "relief off", terrain);
	}
	if (SDL_strcmp(now, last) != 0)
	{
		printf("ground mode: %s (3D frame %u)\n", now, l3d_frame_number);
		SDL_strlcpy(last, now, sizeof(last));
	}
}

BTBHGPUCustomMesh *relief_mesh(int cell)
{
	if (relief_generation != b3d_map_generation)
	{
		for (int c = 0; c < B3D_CELLS; ++c)
		{
			if (relief_meshes[c] != NULL)
				btbh_gpu_custom_mesh_destroy(relief_meshes[c]);
			relief_meshes[c] = NULL;
			relief_built[c] = false;
		}
		relief_generation = b3d_map_generation;
	}
	if (cell < 0 || cell >= B3D_CELLS)
		return NULL;
	if (relief_built[cell])
		return relief_meshes[cell];
	relief_built[cell] = true;

	const int set = cell / B3D_TILES_PER_SET + 1, tile = cell % B3D_TILES_PER_SET;
	const Uint8 *data = b3d_tile_pixels(set, tile);
	if (data == NULL || b3d_tile_is_water(set, tile))
		return NULL;
	// Tiles with holes (space showing through) stay flat: their edges would be jagged cliffs.
	for (int i = 0; i < B3D_TILE_W * B3D_TILE_H; ++i)
		if (data[i] == 0)
			return NULL;

	// Brightness, softened, per pixel; heights at the pixels' corners.
	enum { W = B3D_TILE_W, H = B3D_TILE_H };
	static float lum[W * H], soft[W * H], corner[(W + 1) * (H + 1)];
	for (int i = 0; i < W * H; ++i)
	{
		const Uint8 *c = (const Uint8 *)&rgb_palette[data[i]];
		lum[i] = data[i] == 0 ? 0.0f : (0.299f * c[0] + 0.587f * c[1] + 0.114f * c[2]) / 255.0f;
	}
	for (int y = 0; y < H; ++y)
		for (int x = 0; x < W; ++x)
		{
			float sum = 0, weight = 0;
			for (int dy = -1; dy <= 1; ++dy)
				for (int dx = -1; dx <= 1; ++dx)
				{
					const int sx = SDL_clamp(x + dx, 0, W - 1), sy = SDL_clamp(y + dy, 0, H - 1);
					const float w = (dx == 0 && dy == 0) ? 4.0f : (dx == 0 || dy == 0) ? 2.0f : 1.0f;
					sum += lum[sy * W + sx] * w;
					weight += w;
				}
			soft[y * W + x] = sum / weight;
		}
	const float scale = relief_height();
	for (int y = 0; y <= H; ++y)
		for (int x = 0; x <= W; ++x)
		{
			float sum = 0;
			int n = 0;
			for (int dy = -1; dy <= 0; ++dy)
				for (int dx = -1; dx <= 0; ++dx)
				{
					const int sx = x + dx, sy = y + dy;
					if (sx >= 0 && sx < W && sy >= 0 && sy < H)
					{
						sum += soft[sy * W + sx];
						++n;
					}
				}
			// Carved down from the ground's plane, so what stands on the ground stays on top.
			corner[y * (W + 1) + x] = scale * ((n > 0 ? sum / n : 0.0f) - 1.0f);
		}

	const float length = sqrtf(sun_direction[0] * sun_direction[0] + sun_direction[1] * sun_direction[1] +
	                           sun_direction[2] * sun_direction[2]);
	const float light[3] = { -sun_direction[0] / length, -sun_direction[1] / length, -sun_direction[2] / length };
	const float up = SDL_max(light[1], 0.0f);
	#define RELIEF_FILL 0.5f

	// The grid (unit square in x and z; heights in game pixels), then skirts along the four sides.
	static V3DVertex vertices[(W + 1) * (H + 1) + 4 * 2 * (W + H + 2)];
	static Uint32 indices[W * H * 6 + 4 * 6 * (W + H)];
	int vc = 0, ic = 0;
	for (int y = 0; y <= H; ++y)
		for (int x = 0; x <= W; ++x)
		{
			const float hl = corner[y * (W + 1) + SDL_max(x - 1, 0)], hr = corner[y * (W + 1) + SDL_min(x + 1, W)];
			const float hu = corner[SDL_max(y - 1, 0) * (W + 1) + x], hd = corner[SDL_min(y + 1, H) * (W + 1) + x];
			float n[3] = { -(hr - hl) / (float)(SDL_min(x + 1, W) - SDL_max(x - 1, 0)), 1.0f,
			               -(hd - hu) / (float)(SDL_min(y + 1, H) - SDL_max(y - 1, 0)) };
			const float nl = sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
			for (int k = 0; k < 3; ++k)
				n[k] /= nl;
			const float lambert = n[0] * light[0] + n[1] * light[1] + n[2] * light[2];
			const float shade = (RELIEF_FILL + (1 - RELIEF_FILL) * SDL_max(lambert, 0.0f)) / (RELIEF_FILL + (1 - RELIEF_FILL) * up);
			V3DVertex *v = &vertices[vc++];
			memset(v, 0, sizeof(*v));
			v->position[0] = (float)x / W;
			v->position[1] = corner[y * (W + 1) + x];
			v->position[2] = (float)y / H;
			memcpy(v->normal, n, sizeof(n));
			v->uv[0] = (float)x / W;
			v->uv[1] = (float)y / H;
			v->tangent[0] = 1;
			v->tangent[3] = 1;
			v->color[0] = v->color[1] = v->color[2] = shade;
			v->color[3] = 1;
		}
	for (int y = 0; y < H; ++y)
		for (int x = 0; x < W; ++x)
		{
			const Uint32 a = y * (W + 1) + x, b = a + 1, c = a + W + 2, d = a + W + 1;
			indices[ic++] = a;
			indices[ic++] = b;
			indices[ic++] = c;
			indices[ic++] = a;
			indices[ic++] = c;
			indices[ic++] = d;
		}
	// Skirts: each side's edge down to the base, a little darker.
	for (int side = 0; side < 4; ++side)
	{
		const int count = side % 2 == 0 ? W : H;
		const Uint32 base = (Uint32)vc;
		for (int i = 0; i <= count; ++i)
		{
			int x, y;
			switch (side)
			{
			case 0:  x = i;     y = 0;     break;  // top
			case 1:  x = W;     y = i;     break;  // right
			case 2:  x = W - i; y = H;     break;  // bottom
			default: x = 0;     y = H - i; break;  // left
			}
			for (int level = 0; level < 2; ++level)
			{
				V3DVertex *v = &vertices[vc++];
				*v = vertices[y * (W + 1) + x];
				if (level == 1)
					v->position[1] = -scale;
				v->color[0] = v->color[1] = v->color[2] = vertices[y * (W + 1) + x].color[0] * 0.7f;
			}
		}
		for (int i = 0; i < count; ++i)
		{
			const Uint32 top0 = base + i * 2, bottom0 = top0 + 1, top1 = top0 + 2, bottom1 = top0 + 3;
			indices[ic++] = top0;
			indices[ic++] = bottom0;
			indices[ic++] = top1;
			indices[ic++] = top1;
			indices[ic++] = bottom0;
			indices[ic++] = bottom1;
		}
	}
	#undef RELIEF_FILL

	BTBHGPUCustomMeshReport report;
	relief_meshes[cell] = btbh_gpu_window_custom_mesh_create(window, vertices, (uint32_t)(vc * sizeof(V3DVertex)),
	                                                         (uint32_t)vc, indices, (uint32_t)ic, &report);
	if (relief_meshes[cell] == NULL)
		fprintf(stderr, "warning: terrain mesh: %s\n", report.message);
	return relief_meshes[cell];
}

/* --- Terrain ------------------------------------------------------------------------------------ */

/*
 * Terrain from assets (b3d_terrain): the ground map's rows as meshes on the precomputed heights,
 * a vertex every sample (2 game pixels), each tile textured with its atlas cell (water keeps the
 * procedural water), shaded by the sun and the terrain's hollows into the vertex colours, and
 * casting shadows. The layers above the ground's enemies move up by TERRAIN_HEADROOM, so raised
 * ground stays under the air.
 */

// Samples in from a surface's edge that its walls take their colours from, at least; a deeper wall takes them from
// further in (a texture pixel for each two of its depth, as far as the tile goes), so it shows the surface's
// pattern rather than its edge stretched down into streaks (TUNNEL's solids).
#define TERRAIN_WALL_INSET 3
#define ICE_DARKEST 0.8f  // light comes through a solid of ice (ICE EXIT's crystals: their walls stood black round them)
#define TERRAIN_RING_ROWS_HD 40

int terrain_ring_rows(void)
{
	return b3d_hd_scale() > 1 ? TERRAIN_RING_ROWS_HD : TERRAIN_RING_ROWS;
}

TerrainRowMesh terrain_rows[TERRAIN_ROWS_CACHED];
bool terrain_ice[B3D_SETS + 1];
static Uint32 terrain_clock = 0;
bool terrain_batch[MAX_BATCHES];  // batches of terrain (they cast shadows)

bool terrain_background(const L3DFrame *frame, const L3DBackground *background)
{
	// Backgrounds 2 and 3 are solids; solid, they aren't blended. Background 2 covering the ground is the
	// ground: its terrain is the ground's (covering_ground). One drawn under the ground's enemies is a solid
	// too: they stand on it where it is under them (solids_under: DELICORE's floors, BONUS's decks).
	(void)frame;
	return background->set >= 1 && background->set <= B3D_SETS && frame_terrains[background->set] != NULL;
}

// Solids stand below what flies (sky enemies and above) so nothing flies through them: background 3's
// a little below the sky enemies (in the game it is drawn over them, or over the player), background
// 2's lower still.
#define SOLID_BELOW_AIR 6.0f
#define SOLID_BG2_BELOW_BG3 12.0f
#define SOLID_OVER_FLAT 1.0f  // over a flat map under it (solid_height)

// How high solids stand, as a share of the room below what flies (the user found them too deep at
// full height).
#define SOLID_EXTRUDE 0.4f

float solid_top(int set)
{
	const float top = l3d_layer_height(L3D_SKY_ENEMY) * rgpu_camera.height_scale - SOLID_BELOW_AIR;
	return SOLID_EXTRUDE * (set == 3 ? top : top - SOLID_BG2_BELOW_BG3);
}

// The height a background is drawn at as a solid, its layer being at `height`: never above what flies; one under the
// ground's enemies, whose layer lies on the ground, as high as the others; one over a flat map (no
// solid, clouds or water: TIME WAR's pillars over its background 2) just above that map, so that what the
// game draws over it (the pillars' guns) still stands over its top, not in it as at its own layer's height.
float solid_height(const L3DFrame *frame, const L3DBackground *background, float height)
{
	const float top = solid_top(background->set);
	for (int i = 0; i < frame->background_count; ++i)
	{
		const L3DBackground *b = &frame->backgrounds[i];
		if (b->set > 1 && b->layer < background->layer && !terrain_background(frame, b) &&
		    !b3d_map_empty(b->set) && !b3d_set_has_clouds(b->set) && !water_overlay(b))
			return SDL_min(height, SDL_max(top, (l3d_layer_height(frame->layers[b->layer].type) + SOLID_OVER_FLAT) *
			                                    rgpu_camera.height_scale));
	}
	return frame->layers[background->layer].type == L3D_BG2_LOW ? top : SDL_min(height, top);
}

// How far a terrain's walls go down where it has holes, drawn at the given height: in the ground,
// chasms; in backgrounds 2 and 3 (solid), the walls of their solids go down to below the ground.
float terrain_hole_depth(bool solid, float height)
{
	return solid ? height * 1.5f + 8.0f : TERRAIN_HOLE_DEPTH;
}

// How far below its plane a solid drawn at the given height reaches the ground's plane (whole game pixels, so that
// its rows' meshes are kept while the camera moves a little).
float solid_cover_depth(float height)
{
	const float ground = stand.on ? stand.height : 0.0f;
	return SDL_max(floorf((height - ground) / align_scale(height)), 1.0f);
}

// The ground's terrain as stored at a game position (0 over a hole or off the map), not as drawn (what
// the lift was before stand_lift; TYR3D_LOG_CLIP=2 prints it beside the lift).
float terrain_lift(float x, float y)
{
	const B3DTerrain *t = lift_terrain;
	int mx, my;
	if (t == NULL || lift_ground == NULL || !b3d_map_point(lift_ground, x, y, &mx, &my))
		return 0.0f;
	const float fx = mx / (float)t->sample, fy = my / (float)t->sample;
	const int sx = (int)floorf(fx), sy = (int)floorf(fy);
	float h[4];
	for (int k = 0; k < 4; ++k)
	{
		const int ix = SDL_clamp(sx + (k & 1), 0, t->width - 1), iy = SDL_clamp(sy + (k >> 1), 0, t->height - 1);
		const Sint8 value = t->heights[iy * t->width + ix];
		h[k] = t->holes && value == B3D_TERRAIN_HOLE ? 0.0f : value;
	}
	const float ax = fx - sx, ay = fy - sy;
	return (h[0] * (1 - ax) + h[1] * ax) * (1 - ay) + (h[2] * (1 - ax) + h[3] * ax) * ay;
}

/*
 * What stands on the ground (its enemies, explosions and lights) stands on the ground as
 * it is drawn. The ground's terrain rows are drawn aligned on their plane (aligned(): k times as large
 * about the point below the camera, so the relief is drawn k times as high, about 1.23), and an object
 * is aligned at its own height, a little less enlarged: the world point under it is the drawn ground of
 * a game position nearer the point below the camera than its own (on a 28 pixel plateau some 10 % of
 * the way there: up to 30 pixels at the screen's top). An object's lift is how far above background 1's
 * plane the ground is drawn under it (0 on a flat ground), found in a few steps (the point under it moves
 * with the lift): it stands as high above what is drawn under it as it would above a flat ground. Game
 * positions stay as they are.
 *
 * The ground: the ground's terrain (background 1's, or that of a background 2 covering the ground),
 * else background 1 flat; a flat background 2 drawn under the ground enemies (the game draws them over
 * it) lifts what stands where it has a pixel onto its plane (APPROACH's sea, 2 pixels up).
 */
#define STAND_STEPS 3
// On a slope a thing stands on the ground drawn under the edge of its footprint that the camera sees, but
// at most this much relief (game pixels) above or below the ground under its middle (by a cliff).
#define STAND_FOOTPRINT_RISE 4.0f

typedef struct
{
	const L3DBackground *background;
	bool valid;
	float x, z;       // a tile's top-left corner, game screen coordinates at the tick
	int row, column;  // its place in the map (map_row, map_column)
} MapAnchor;

StandGround stand;

// The tile of a background under the game point x, y as drawn (scrolled on by shift since the tick):
// its rows and columns go on from it for points nearby. Kept for each row of tiles for the frame.
static bool stand_anchor(const L3DBackground *b, float shift, float x, float y, MapAnchor *anchor)
{
	enum { CACHED = 32 };
	static struct
	{
		Uint32 stamp;
		const L3DBackground *background;
		int row;
		MapAnchor anchor;
	} cache[CACHED];
	const float gy = y - shift;
	const int row = (int)floorf((gy - b->top_y) / B3D_TILE_H);
	const int slot = row & (CACHED - 1);
	if (cache[slot].stamp == stand.stamp && cache[slot].background == b && cache[slot].row == row)
	{
		*anchor = cache[slot].anchor;
		return anchor->valid;
	}
	B3DTile tiles[32];
	const int count = b3d_collect_tiles(b, true, x, gy, x, gy, tiles, (int)COUNTOF(tiles));
	anchor->background = b;
	anchor->valid = false;
	for (int i = 0; i < count && !anchor->valid; ++i)
		if (gy >= tiles[i].z && gy < tiles[i].z + B3D_TILE_H)
		{
			anchor->valid = true;
			anchor->x = tiles[i].x;
			anchor->z = tiles[i].z;
			anchor->row = tiles[i].map_row;
			anchor->column = tiles[i].map_column;
		}
	cache[slot].stamp = stand.stamp;
	cache[slot].background = b;
	cache[slot].row = row;
	cache[slot].anchor = *anchor;
	return anchor->valid;
}

// The ground's relief (its terrain's own height; over holes, and beyond its columns, its plane) at the
// game point x, y of its plane as drawn, by a tile near it: between the samples as its rows' triangles
// have it (build_terrain_row). Off its rows (before the level's start, past its end) nothing is drawn:
// false.
static bool stand_relief_at(const MapAnchor *a, float x, float y, float *relief)
{
	const B3DTerrain *t = stand.terrain;
	*relief = 0.0f;
	if (t == NULL || !a->valid)
		return false;
	const int per_x = B3D_TILE_W / t->sample;
	const float mx = a->column * B3D_TILE_W + (x - a->x), my = a->row * B3D_TILE_H + (y - stand.shift - a->z);
	const float fx = mx / t->sample + (float)(t->side_columns * per_x), fy = my / t->sample;
	if (!(fy >= 0 && fy < (float)(t->height - 1)))
		return false;
	if (!(fx >= 0 && fx < (float)((t->width - 1) / per_x * per_x)))
		return true;  // (flat tiles beyond its columns)
	const int sx = (int)fx, sy = (int)fy;
	const float ax = fx - sx, ay = fy - sy;
	float h[4];  // the cell's corners a (sx, sy), b (sx + 1, sy), d (sx, sy + 1), e (sx + 1, sy + 1)
	for (int c = 0; c < 4; ++c)
	{
		const Sint8 value = t->heights[(sy + (c >> 1)) * t->width + sx + (c & 1)];
		h[c] = t->holes && value == B3D_TERRAIN_HOLE ? 0.0f : (float)value;
	}
	// (its triangles a b e and a e d)
	*relief = ax >= ay ? h[0] + ax * (h[1] - h[0]) + ay * (h[3] - h[1]) : h[0] + ay * (h[2] - h[0]) + ax * (h[3] - h[2]);
	return true;
}

static float stand_relief(const MapAnchor *a, float x, float y)
{
	float relief;
	stand_relief_at(a, x, y, &relief);
	return relief;
}

// Whether the ground (the frame's, stand) is water at the game point x, y as drawn: its tile's pixel there
// is one of the level's water (b3d_water_pixel).
bool ground_water_at(float x, float y)
{
	MapAnchor a;
	if (!stand.on || stand.background == NULL || !stand_anchor(stand.background, stand.shift, x, y, &a))
		return false;
	const float mx = a.column * B3D_TILE_W + (x - a.x), my = a.row * B3D_TILE_H + (y - stand.shift - a.z);
	const int column = (int)floorf(mx / B3D_TILE_W), row = (int)floorf(my / B3D_TILE_H);
	bool flipped;
	const int cell = b3d_map_cell(stand.background->set, row, column, &flipped);
	if (cell < 0 || cell >= B3D_CELLS)
		return false;
	const int set = cell / B3D_TILES_PER_SET + 1, tile = cell % B3D_TILES_PER_SET;
	const Uint8 *pixels = b3d_tile_pixels(set, tile);
	if (pixels == NULL)
		return false;
	const int px = SDL_clamp((int)floorf(mx - column * B3D_TILE_W), 0, B3D_TILE_W - 1);
	const int py = SDL_clamp((int)floorf(my - row * B3D_TILE_H), 0, B3D_TILE_H - 1);
	return b3d_water_pixel(set, tile, pixels[py * B3D_TILE_W + (flipped ? B3D_TILE_W - 1 - px : px)]);
}

// Whether a flat background has a pixel at the game point x, y of its plane as drawn (scrolled on by
// shift since the tick), by a tile near it.
static bool plane_has_pixel(const MapAnchor *a, float shift, float x, float y)
{
	if (!a->valid)
		return false;
	const float mx = a->column * B3D_TILE_W + (x - a->x), my = a->row * B3D_TILE_H + (y - shift - a->z);
	const int column = (int)floorf(mx / B3D_TILE_W), row = (int)floorf(my / B3D_TILE_H);
	bool flipped;
	const int cell = b3d_map_cell(a->background->set, row, column, &flipped);
	if (cell < 0 || cell >= B3D_CELLS)
		return false;
	const Uint8 *pixels = b3d_tile_pixels(cell / B3D_TILES_PER_SET + 1, cell % B3D_TILES_PER_SET);
	if (pixels == NULL)
		return false;
	const int px = SDL_clamp((int)floorf(mx - column * B3D_TILE_W), 0, B3D_TILE_W - 1);
	const int py = SDL_clamp((int)floorf(my - row * B3D_TILE_H), 0, B3D_TILE_H - 1);
	return pixels[py * B3D_TILE_W + (flipped ? B3D_TILE_W - 1 - px : px)] != 0;
}

// Backgrounds 2 and 3 drawn flat in the frame, neither solids nor blended over what is under them (flats_under).
static struct
{
	const L3DBackground *background;
	float height, k, shift;  // its plane, align_scale there, its scroll since the tick
} flats[L3D_MAX_BACKGROUNDS];
static int flat_count = 0;

// The frame's ground for standing on (present_3d, once heights and the camera are known).
void setup_stand(const L3DFrame *frame, const bool *composed, const float *heights)
{
	const Uint32 stamp = stand.stamp + 1;
	memset(&stand, 0, sizeof(stand));
	stand.stamp = stamp;
	stand.on = true;
	const L3DBackground *ground = NULL;
	for (int i = 0; i < frame->background_count; ++i)
		if (frame->backgrounds[i].set == 1)
			ground = &frame->backgrounds[i];
	stand.plane = ground != NULL ? heights[ground->layer] - TILE_BELOW_LAYER : -TILE_BELOW_LAYER;
	stand.background = lift_ground != NULL ? lift_ground : ground;
	stand.terrain = lift_ground != NULL ? lift_terrain : NULL;
	stand.height = lift_ground != NULL ? heights[lift_ground->layer] - TILE_BELOW_LAYER : stand.plane;
	stand.k = align_scale(stand.height);
	stand.rise = stand.height - stand.plane;
	stand.shift = stand.background != NULL ? background_speed[stand.background->set & 3] * ahead : 0.0f;
	flat_count = 0;
	for (int i = 0; i < frame->background_count; ++i)
	{
		const L3DBackground *b = &frame->backgrounds[i];
		if (b == lift_ground || b->set < 2 || b->blend || terrain_background(frame, b))
			continue;
		const float height = heights[b->layer] - TILE_BELOW_LAYER - (composed[i] ? 0.1f : 0.0f);
		flats[flat_count].background = b;
		flats[flat_count].height = height;
		flats[flat_count].k = align_scale(height);
		flats[flat_count++].shift = background_speed[b->set & 3] * ahead;
		if (frame->layers[b->layer].type != L3D_BG2_LOW)
			continue;
		stand.low = b;
		stand.low_k = align_scale(height);
		stand.low_rise = height - stand.plane;
		stand.low_shift = background_speed[b->set & 3] * ahead;
	}
}

// How far above background 1's plane the ground is drawn under a thing standing at the game point x, y
// (as drawn) when it stands at `base + lift` (it is aligned there, which places the world point under
// it): the ground's under the edge of its footprint the camera sees (stand_lift), or a flat background
// 2 drawn under the ground enemies where it has a pixel under it.
typedef struct
{
	MapAnchor ground, low;
	bool on_ground, on_low;
	float x, y, base;
	const float *footprint;  // {x0, y0, x1, y1} round x, y (game pixels as drawn), or NULL for a point
	const float *slope;      // how it leans: its base rises this much (world) a game pixel of its footprint
	                         // across x and z (ObjectLean's slope times align_scale); NULL: upright
} StandQuery;

// The edge of a footprint that faces the camera (towards the point below it), from the game point of the
// ground's plane under its middle: its samples are (i, j) on the footprint's 3 x 3 grid, n = 0..2.
static void stand_front(float mx, float my, int n, int *i, int *j)
{
	const float dx = align.cx - mx, dz = align.cz - my;
	const bool rows = fabsf(dz) >= fabsf(dx);
	*i = rows ? n : dx > 0 ? 2 : 0;
	*j = rows ? (dz > 0 ? 2 : 0) : n;
}

static float stand_under(const StandQuery *q, float lift)
{
	static const float point[4] = { 0, 0, 0, 0 };
	const float *f = q->footprint != NULL ? q->footprint : point;
	const int samples = q->footprint != NULL ? 3 : 1;
	const float kb = align_scale(q->base + lift);
	float under = stand.rise;
	if (q->on_ground)
	{
		// The game points of the ground's plane under it: its own, a little nearer the point below
		// the camera.
		const float r = kb / stand.k;
		const float gx = align.cx + (q->x - align.cx) * r, gy = align.cz + (q->y - align.cz) * r;
		const float mx = gx + (f[0] + f[2]) / 2 * r, my = gy + (f[1] + f[3]) / 2 * r;
		// (Leaning, its base at a point of its footprint is that much higher than at its position: the
		// ground there counts that much lower, in its relief's units.)
		const float tx = q->slope != NULL ? q->slope[0] / stand.k : 0.0f;
		const float tz = q->slope != NULL ? q->slope[1] / stand.k : 0.0f;
		const float middle = stand_relief(&q->ground, mx, my) - tx * (f[0] + f[2]) / 2 - tz * (f[1] + f[3]) / 2;
		// On a slope, on the ground under the edge of its footprint that faces the camera (towards the
		// point below the camera; its three samples' mean): no gap shows under that edge, nor ground over
		// it; its far side floats or sinks behind it.
		float front = middle;
		if (samples > 1)
		{
			float sum = 0;
			int counted = 0;  // (not where nothing is drawn)
			for (int n = 0; n < 3; ++n)
			{
				int i, j;
				stand_front(mx, my, n, &i, &j);
				const float u = f[0] + (f[2] - f[0]) * i / 2, v = f[1] + (f[3] - f[1]) * j / 2;
				float relief;
				if (stand_relief_at(&q->ground, gx + u * r, gy + v * r, &relief))
				{
					sum += relief - tx * u - tz * v;
					++counted;
				}
			}
			if (counted > 0)
				front = sum / counted;
		}
		under += stand.k * SDL_clamp(front, middle - STAND_FOOTPRINT_RISE, middle + STAND_FOOTPRINT_RISE);
	}
	if (q->on_low)
	{
		const float r = kb / stand.low_k;
		const float gx = align.cx + (q->x - align.cx) * r, gy = align.cz + (q->y - align.cz) * r;
		bool over = false;
		for (int j = 0; j < samples && !over; ++j)
			for (int i = 0; i < samples && !over; ++i)
			{
				const float u = samples > 1 ? (f[0] + (f[2] - f[0]) * i / 2) : 0.0f;
				const float v = samples > 1 ? (f[1] + (f[3] - f[1]) * j / 2) : 0.0f;
				over = plane_has_pixel(&q->low, stand.low_shift, gx + u * r, gy + v * r);
			}
		if (over)
			under = SDL_max(under, stand.low_rise);
	}
	return under;
}

// What stand_lift asks about a thing (StandQuery): false if neither the ground's terrain nor a flat background 2
// drawn under the ground enemies is under it.
static bool stand_query(float x, float y, float base, const float footprint[4], const float slope[2], StandQuery *q)
{
	q->on_ground = stand.terrain != NULL && stand_anchor(stand.background, stand.shift, x, y, &q->ground);
	q->on_low = stand.low != NULL && stand_anchor(stand.low, stand.low_shift, x, y, &q->low);
	q->x = x;
	q->y = y;
	q->base = base;
	q->footprint = footprint;
	q->slope = slope;
	return q->on_ground || q->on_low;
}

// The ground drawn under a thing's footprint (its 3 x 3 grid: corners, edges' middles and middle) when it
// stands at base + lift: how far above background 1's plane (world), at the points (u, v: game pixels as
// drawn round its position) where the ground's terrain is drawn. Returns how many there are.
static int stand_samples(const StandQuery *q, float lift, float *h, float *u, float *v)
{
	if (!q->on_ground || q->footprint == NULL)
		return 0;
	const float *f = q->footprint;
	const float kb = align_scale(q->base + lift), r = kb / stand.k;
	const float gx = align.cx + (q->x - align.cx) * r, gy = align.cz + (q->y - align.cz) * r;
	const float rl = q->on_low ? kb / stand.low_k : 0.0f;
	const float lx = align.cx + (q->x - align.cx) * rl, ly = align.cz + (q->y - align.cz) * rl;
	int count = 0;
	for (int j = 0; j < 3; ++j)
		for (int i = 0; i < 3; ++i)
		{
			const float su = f[0] + (f[2] - f[0]) * i / 2, sv = f[1] + (f[3] - f[1]) * j / 2;
			float relief;
			if (!stand_relief_at(&q->ground, gx + su * r, gy + sv * r, &relief))
				continue;
			h[count] = stand.rise + stand.k * relief;
			// (a flat background 2 drawn under the ground enemies covers the terrain where it has a pixel)
			if (q->on_low && plane_has_pixel(&q->low, stand.low_shift, lx + su * rl, ly + sv * rl))
				h[count] = SDL_max(h[count], stand.low_rise);
			u[count] = su;
			v[count] = sv;
			++count;
		}
	return count;
}

// How high a thing standing at the game point x, y (as drawn) stands on the ground: how far above
// background 1's plane the ground is drawn under it, when its height before the lift is `base` (where
// its translation is). footprint: what it covers round x, y (game pixels as drawn, relative: x0, y0, x1,
// y1), or NULL for a point; leaning (StandQuery.slope, stand_lift_query), its base along the slope. Where
// it stands depends on how high it stands (the point under it moves with its height), so a few steps find
// where the two agree; by the far edge of raised ground they may never agree (placed at the plateau's
// height the point under it is past the edge, placed lower it is not): then the lowest height at which the
// ground drawn under it is no higher than its base (it hugs the cliff rather than sink into it).
#define STAND_SEARCH 6       // halvings of the search between the last two steps
#define STAND_TOLERANCE 0.05f

static float stand_lift_query(const StandQuery *query);

float stand_lift(float x, float y, float base, const float footprint[4])
{
	if (!stand.on || stand.background == NULL)
		return 0.0f;
	StandQuery q;
	if (!stand_query(x, y, base, footprint, NULL, &q))
		return stand.rise;
	return stand_lift_query(&q);
}

static float stand_lift_query(const StandQuery *query)
{
	const StandQuery q = *query;
	const float x = q.x, y = q.y;
	// (first guess: the ground drawn at its own game position)
	float lift = stand.rise + (q.on_ground ? stand.k * stand_relief(&q.ground, x, y) : 0.0f);
	float next = lift;
	for (int step = 0; step < STAND_STEPS; ++step)
	{
		next = stand_under(&q, lift);
		if (fabsf(next - lift) < STAND_TOLERANCE)
			return next;
		if (step + 1 < STAND_STEPS)
			lift = next;
	}
	float low = SDL_min(lift, next), high = SDL_max(lift, next);
	if (stand_under(&q, low) <= low + STAND_TOLERANCE)
		return low;
	if (stand_under(&q, high) > high + STAND_TOLERANCE)
		return high;
	for (int n = 0; n < STAND_SEARCH; ++n)
	{
		const float middle = (low + high) / 2;
		if (stand_under(&q, middle) > middle + STAND_TOLERANCE)
			low = middle;
		else
			high = middle;
	}
	return high;
}

// How far above background 1's plane the ground is drawn under a world point (x, z): the ground's
// lift there (TYR3D_LOG_CLIP's float).
float stand_ground_at(float x, float z)
{
	if (!stand.on || stand.background == NULL)
		return 0.0f;
	float under = stand.rise;
	MapAnchor a;
	if (stand.terrain != NULL)
	{
		const float gx = align.cx + (x - align.cx) / stand.k, gy = align.cz + (z - align.cz) / stand.k;
		if (stand_anchor(stand.background, stand.shift, gx, gy, &a))
			under += stand.k * stand_relief(&a, gx, gy);
	}
	if (stand.low != NULL)
	{
		const float gx = align.cx + (x - align.cx) / stand.low_k, gy = align.cz + (z - align.cz) / stand.low_k;
		if (stand_anchor(stand.low, stand.low_shift, gx, gy, &a) && plane_has_pixel(&a, stand.low_shift, gx, gy))
			under = SDL_max(under, stand.low_rise);
	}
	return under;
}

// The height a layer puts what is drawn in it at (an object, a glow): l3d_layer_height; but what
// flies, drawn after a flat background that the 3D view puts higher (background 3 drawn under the
// player or over it before the sky or top enemies are: events 21 and 29, 73), stands above that
// background as far as it stands above the one under it in the usual order (background 2 for the sky
// enemies, background 3 for the top enemies), not under its plane. phase: the draw phase it was
// recorded in (L3DObject.phase).
float layer_base(const L3DFrame *frame, const float *heights, L3DLayerType layer, int phase)
{
	const float hs = rgpu_camera.height_scale;
	float base = l3d_layer_height(layer) * hs;
	// (Enemies drawn after the player: over the ship and the shots.)
	if ((layer == L3D_SKY_ENEMY || layer == L3D_TOP_ENEMY) && frame->player_phase > 0 && phase > frame->player_phase)
		base = (l3d_layer_height(L3D_PLAYER) + L3D_OVER_PLAYER) * hs;
	const L3DLayerType under = layer == L3D_SKY_ENEMY ? L3D_BG2 : layer == L3D_TOP_ENEMY ? L3D_BG3 : L3D_OVERLAY;
	if (under == L3D_OVERLAY)
		return base;
	const float over = (l3d_layer_height(layer) - l3d_layer_height(under)) * hs;
	for (int i = 0; i < frame->background_count; ++i)
	{
		const L3DBackground *b = &frame->backgrounds[i];
		if (b->phase < phase && b->set > 1)
			base = over_clouds(b->set, base);
		// (Solids stand low, below what flies.)
		if (b->phase >= phase || l3d_layer_height(frame->layers[b->layer].type) <= l3d_layer_height(layer) ||
		    (b->set > 1 && terrain_background(frame, b) && b != lift_ground))
			continue;
		base = SDL_max(base, heights[b->layer] + over);
	}
	return base;
}

// What an object covers of the ground round its position (game pixels as drawn, relative: x0, y0, x1,
// y1) and how high it is (footprint[4], before alignment): a model's bounds as it is turned and scaled,
// a volumetric sprite's sprite (nearly flat). False: nothing known.
static bool object_extent(const L3DObject *object, float footprint[6]);

static bool object_footprint(const L3DObject *object, float footprint[5])
{
	float extent[6];
	if (!object_extent(object, extent))
		return false;
	for (int i = 0; i < 4; ++i)
		footprint[i] = extent[i];
	footprint[4] = extent[5] - extent[4];
	return true;
}

// The same, and from what height to what ([4], [5], round where it is drawn).
static bool object_extent(const L3DObject *object, float footprint[6])
{
	if (object->model == L3D_VOLUME)
	{
		const float w = object->large ? 12.0f : 6.0f, h = object->large ? 14.0f : 7.0f;
		footprint[0] = -w;
		footprint[1] = -h;
		footprint[2] = w;
		footprint[3] = h;
		footprint[4] = 0.0f;
		footprint[5] = 2.0f;
		return true;
	}
	const LoadedModel *loaded = object->model >= 0 && object->model < m3d_model_count ? get_model(object->model) : NULL;
	if (loaded == NULL)
		return false;
	const Mat4 t = object_transform(object, loaded, 0.0f);
	footprint[0] = footprint[1] = INFINITY;
	footprint[2] = footprint[3] = -INFINITY;
	float y0 = INFINITY, y1 = -INFINITY;
	for (int c = 0; c < 8; ++c)
	{
		const float p[3] = { loaded->center[0] + ((c & 1) ? loaded->half[0] : -loaded->half[0]),
		                     loaded->center[1] + ((c & 2) ? loaded->half[1] : -loaded->half[1]),
		                     loaded->center[2] + ((c & 4) ? loaded->half[2] : -loaded->half[2]) };
		const float x = t.m[0] * p[0] + t.m[4] * p[1] + t.m[8] * p[2] + t.m[12] - object_x(object);
		const float y = t.m[1] * p[0] + t.m[5] * p[1] + t.m[9] * p[2];
		const float z = t.m[2] * p[0] + t.m[6] * p[1] + t.m[10] * p[2] + t.m[14] - object_y(object);
		footprint[0] = SDL_min(footprint[0], x);
		footprint[1] = SDL_min(footprint[1], z);
		footprint[2] = SDL_max(footprint[2], x);
		footprint[3] = SDL_max(footprint[3], z);
		y0 = SDL_min(y0, y);
		y1 = SDL_max(y1, y);
	}
	footprint[4] = y0;
	footprint[5] = y1;
	return true;
}

// Pieces with one link made this many ticks apart at most are one object (a row of 28 pixels every 28
// ticks at a pixel a tick, longer on slow maps).
#define PIECES_LINK_TICKS 100
#define STANDIN_STEP 6.0f      // a wreck's stand-ins whose own ground differs more than this (pixels) stand apart

// A piece of one object: a ground enemy whose model is drawn at its own origin, side by side with the
// others' on the sprites' grid (L3DObject.group: which object).
static bool lifted_piece(const L3DObject *object)
{
	return object->layer == L3D_GROUND_ENEMY && object->group != 0 && object->model >= 0 &&
	       object->model < m3d_model_count && m3d_models[object->model].keep_origin;
}

// Tyrian3D dev (TYR3D_LOG_GROUND): what the models of ground enemies cover round their positions, for
// tools/terrain/make_terrain.py (the game's "ground:" lines name each enemy's sheet and first sprite):
// "groundmodel: <sheet> <first sprite> <model> <x0> <y0> <x1> <y1> <height> <bottom> <top>", for each
// sheet and sprite the union of what its models have covered so far (object_footprint: game pixels as
// drawn, round the position; the height, and how high its bottom and top are over the ground's plane
// before it is lifted, before alignment), printed whenever it grows.
static bool ground_model_log_on(void)
{
	static int on = -1;
	if (on < 0)
		on = SDL_getenv("TYR3D_LOG_GROUND") != NULL;
	return on != 0;
}

static void log_ground_model(const L3DObject *object, float base, const float footprint[5])
{
	if (!ground_model_log_on() || object->enemy_sheet == 0 || object->standin != 0 || object->model < 0 ||
	    object->model >= m3d_model_count)
		return;
	const LoadedModel *loaded = get_model(object->model);
	if (loaded == NULL)
		return;
	const Mat4 t = object_transform(object, loaded, 0.0f);
	float bottom = INFINITY, top = -INFINITY;
	for (int c = 0; c < 8; ++c)
	{
		const float p[3] = { loaded->center[0] + ((c & 1) ? loaded->half[0] : -loaded->half[0]),
		                     loaded->center[1] + ((c & 2) ? loaded->half[1] : -loaded->half[1]),
		                     loaded->center[2] + ((c & 4) ? loaded->half[2] : -loaded->half[2]) };
		const float y = t.m[1] * p[0] + t.m[5] * p[1] + t.m[9] * p[2] + base;
		bottom = SDL_min(bottom, y);
		top = SDL_max(top, y);
	}
	static struct
	{
		Uint32 key;
		float box[7];
	} seen[2048];
	static int seen_count = 0;
	const Uint32 key = ((Uint32)(Uint8)object->enemy_sheet << 16) | object->enemy_sprite;
	int k = 0;
	while (k < seen_count && seen[k].key != key)
		++k;
	if (k == seen_count)
	{
		if (seen_count == (int)SDL_arraysize(seen))
			return;
		seen[k].key = key;
		seen[k].box[0] = seen[k].box[1] = INFINITY;
		seen[k].box[2] = seen[k].box[3] = -INFINITY;
		seen[k].box[4] = 0.0f;
		seen[k].box[5] = INFINITY;
		seen[k].box[6] = -INFINITY;
		++seen_count;
	}
	float *box = seen[k].box;
	const float slack = 0.25f;
	if (footprint[0] >= box[0] - slack && footprint[1] >= box[1] - slack && footprint[2] <= box[2] + slack &&
	    footprint[3] <= box[3] + slack && footprint[4] <= box[4] + slack && bottom >= box[5] - slack && top <= box[6] + slack)
		return;
	box[0] = SDL_min(box[0], footprint[0]);
	box[1] = SDL_min(box[1], footprint[1]);
	box[2] = SDL_max(box[2], footprint[2]);
	box[3] = SDL_max(box[3], footprint[3]);
	box[4] = SDL_max(box[4], footprint[4]);
	box[5] = SDL_min(box[5], bottom);
	box[6] = SDL_max(box[6], top);
	printf("groundmodel: %u %u %s %.1f %.1f %.1f %.1f %.1f %.1f %.1f\n", (unsigned int)(Uint8)object->enemy_sheet,
	       (unsigned int)object->enemy_sprite, m3d_models[object->model].name, box[0], box[1], box[2], box[3], box[4], box[5],
	       box[6]);
}

static int lift_group_root(int *group, int o)
{
	while (group[o] != o)
		o = group[o] = group[group[o]];
	return o;
}

/* --- The frame's solids ---------------------------------------------------------------------- */

// Backgrounds 2 and 3 drawn as solids in the frame (setup_solids).
static struct
{
	const L3DBackground *background;
	const B3DTerrain *terrain;
	float height, k, shift;  // its plane, align_scale there, its scroll since the tick
	bool over;               // the game draws it over what flies (over_solid)
} solids[L3D_MAX_BACKGROUNDS];
static int solid_count = 0;
// The draw phases of the first and of the first the game draws over what flies, -1 if there is none.
static int solid_phase = -1, over_solid_phase = -1;

// Whether a solid is drawn over what flies by the game: over the player, or background 3 in its usual place, over the
// sky's enemies (DELIANI's machine under the purple pipe stood on top of it until 2026-12-22).
bool over_solid(const L3DFrame *frame, const L3DBackground *background)
{
	const L3DLayerType type = frame->layers[background->layer].type;
	return background->set >= 2 && (type == L3D_BG2_OVER || type == L3D_BG3_OVER || type == L3D_BG3) &&
	       terrain_background(frame, background);
}

static void setup_solids(const L3DFrame *frame, const float *heights)
{
	solid_count = 0;
	solid_phase = over_solid_phase = -1;
	for (int i = 0; i < frame->background_count; ++i)
	{
		const L3DBackground *b = &frame->backgrounds[i];
		if (b->set < 2 || !terrain_background(frame, b) || b == lift_ground)
			continue;
		const bool over = over_solid(frame, b);
		if (solid_phase < 0 || b->phase < solid_phase)
			solid_phase = b->phase;
		if (over && (over_solid_phase < 0 || b->phase < over_solid_phase))
			over_solid_phase = b->phase;
		solids[solid_count].background = b;
		solids[solid_count].terrain = frame_terrains[b->set];
		solids[solid_count].height = solid_height(frame, b, heights[b->layer] - TILE_BELOW_LAYER);
		solids[solid_count].k = align_scale(solids[solid_count].height);
		solids[solid_count].shift = background_speed[b->set & 3] * ahead;
		solids[solid_count++].over = over;
	}
}

// Whether a solid has rock at the game point x, y of its plane as drawn, by a tile near it, and how high (its own relief).
static bool solid_rock_at(int solid, float x, float y, float *relief)
{
	const B3DTerrain *t = solids[solid].terrain;
	const float shift = solids[solid].shift;
	MapAnchor a;
	if (!stand_anchor(solids[solid].background, shift, x, y, &a) || !a.valid)
		return false;
	const int per_x = B3D_TILE_W / t->sample;
	const float mx = a.column * B3D_TILE_W + (x - a.x), my = a.row * B3D_TILE_H + (y - shift - a.z);
	const int sx = (int)floorf(mx / t->sample + 0.5f) + t->side_columns * per_x, sy = (int)floorf(my / t->sample + 0.5f);
	if (sy < 0 || sy >= t->height || sx < 0 || sx >= t->width)
		return false;
	const Sint8 value = t->heights[sy * t->width + sx];
	*relief = value;
	return !(t->holes && value == B3D_TERRAIN_HOLE);
}

// How much of a footprint round x, y (game pixels as drawn; its 3 x 3 grid) of what stands at `height` a solid has rock
// under or over, 0 to 9, and how high its top reaches there (world; none: -INFINITY).
static int solid_at_footprint(int solid, float x, float y, float height, const float footprint[4], float *top)
{
	// The game points of the solid's plane under or over it as drawn: a little nearer or further from the point below
	// the camera, by the planes' heights.
	const float r = align_scale(height) / solids[solid].k;
	int count = 0;
	*top = -INFINITY;
	for (int j = 0; j < 3; ++j)
		for (int i = 0; i < 3; ++i)
		{
			const float gx = align.cx + (x + footprint[0] + (footprint[2] - footprint[0]) * i / 2 - align.cx) * r;
			const float gy = align.cz + (y + footprint[1] + (footprint[3] - footprint[1]) * j / 2 - align.cz) * r;
			float relief;
			if (!solid_rock_at(solid, gx, gy, &relief))
				continue;
			*top = SDL_max(*top, solids[solid].height + solids[solid].k * relief);
			++count;
		}
	return count;
}

// How far above background 1's plane the solids stand under a thing on the ground that the game draws over them (ROOST's
// arches, among the top enemies over background 3's rock): it stands on them. None there: -INFINITY.
static float solids_under(const L3DObject *object, int o, const float footprint[4])
{
	float under = -INFINITY;
	for (int s = 0; s < solid_count; ++s)
	{
		float top;
		if (solids[s].background->phase < object->phase &&
		    solid_at_footprint(s, object_x(object), object_y(object), object_bases[o] + object->height + object_lifts[o],
		                       footprint, &top) > 0)
			under = SDL_max(under, top - stand.plane);
	}
	return under;
}

/*
 * Leaning with the ground. On terrain, what stands on the ground leans with the ground drawn under it, by
 * pitch and roll (its yaw stays), at most LEAN_MOST degrees:
 * - a thing alone by the plane that fits the ground under its footprint best (its 3 x 3 grid, least
 *   squares), where that ground is a plane rather than a step (LEAN_STEP_*), still standing on the edge of
 *   its footprint that faces the camera (stand_lift, leaning);
 * - the pieces of one object (a boss, an ore tug and its load) all on one plane, so that they stay one as
 *   the game draws them: the lean that fits the ground under their edges facing the camera best (near the
 *   plane of the ground under all of them), and at its height their lifts' mean, but no piece deeper in the
 *   ground under it anywhere than half its height (lean_group, lean_pieces). (Each piece standing on its own
 *   ground would still meet the others on screen, each being aligned at its own height, but their light and
 *   shadows show the steps between them, and their edges crack.)
 * The lean follows the ground smoothly (LEAN_TICKS of the game's time), so nothing jitters as the map
 * scrolls under it. Where it leans about stays where the game puts it, and what leans is moved along the
 * camera's ray by what the lean raised it, so it is seen where the game draws it (lean_matrix). Game
 * positions stay as they are; a flat ground gives no lean.
 *
 * What moves over the ground (moves_over_ground) crosses ridges and cliffs, whose raised ground cut through it: it
 * stands higher by as much as clears all the ground under it (ground_over, PIECE_SINK_MOVING), rising quickly as it
 * comes to them (CLEAR_RISE_TICKS) and settling slowly past them (CLEAR_FALL_TICKS). What stands still may stand in
 * raised ground beside it: a launcher in its pit, the feet of an arch. What the game draws over a solid stands on it
 * where there is one under it (solids_under).
 */
#define LEAN_MOST 12.0f       // degrees
#define LEAN_TICKS 4.0f       // the time it takes to follow the ground (its time constant, game ticks)
#define LEAN_FORGET 30.0      // ticks an object not drawn keeps its lean
#define LEAN_STEP_FROM 1.5f   // a thing alone leans less where the ground under it is further than this from a
#define LEAN_STEP_ALL 3.0f    // plane (root mean square, game pixels of relief), not at all from this on
#define PIECE_SINK 0.5f       // the share of its height a piece may stand in the ground under it anywhere
#define PIECE_SINK_MOVING 0.08f  // and one of an object that moves over the ground
#define CLEAR_FOOTPRINT 0.85f    // the share of a footprint kept clear of the ground (a model's corners are mostly empty)
#define CLEAR_RISE_TICKS 1.5f
#define CLEAR_FALL_TICKS 6.0f
#define LEAN_PRIOR 50.0f      // what leaning otherwise than the ground's plane costs, per piece and slope squared
                              // (against the world pixels the pieces float or sink)
#define LEAN_STAY 10.0f       // and otherwise than it leant before (so that it doesn't swap between two)

// The lean each object had when it was last drawn, by its key (L3DObject.key; every piece of an object
// keeps the object's).
#define LEAN_STATES 2048
static struct
{
	Uint32 key;   // 0: free
	double time;  // when: l3d_frame_number + ahead
	float sx, sz;
	float clear;  // how much higher it stood to clear the ground it moves over
} lean_states[LEAN_STATES];

static double lean_now(void)
{
	return (double)l3d_frame_number + ahead;
}

static bool lean_fresh(double time)
{
	const double now = lean_now();
	return time >= now - LEAN_FORGET && time <= now;
}

static int lean_slot(Uint32 key, bool make)
{
	Uint32 slot = (key * 2654435761u) % LEAN_STATES;
	int free_slot = -1;
	for (int probe = 0; probe < 16; ++probe, slot = (slot + 1) % LEAN_STATES)
	{
		if (lean_states[slot].key == key)
			return (int)slot;
		if (free_slot < 0 && (lean_states[slot].key == 0 || !lean_fresh(lean_states[slot].time)))
			free_slot = (int)slot;
	}
	if (!make || free_slot < 0)
		return -1;
	lean_states[free_slot].key = key;
	lean_states[free_slot].time = -1e30;
	return free_slot;
}

// The lean an object had (any of its pieces' keys), how much higher it stood, and how many ticks ago; false if none.
static bool lean_recall(const Uint32 *keys, int count, float lean[2], float *clear, double *ago)
{
	for (int i = 0; i < count; ++i)
	{
		const int slot = keys[i] != 0 ? lean_slot(keys[i], false) : -1;
		if (slot < 0 || !lean_fresh(lean_states[slot].time))
			continue;
		lean[0] = lean_states[slot].sx;
		lean[1] = lean_states[slot].sz;
		*clear = lean_states[slot].clear;
		*ago = lean_now() - lean_states[slot].time;
		return true;
	}
	return false;
}

static void lean_remember(const Uint32 *keys, int count, const float lean[2], float clear)
{
	for (int i = 0; i < count; ++i)
	{
		const int slot = keys[i] != 0 ? lean_slot(keys[i], true) : -1;
		if (slot < 0)
			continue;
		lean_states[slot].time = lean_now();
		lean_states[slot].sx = lean[0];
		lean_states[slot].sz = lean[1];
		lean_states[slot].clear = clear;
	}
}

// How much higher a moving thing stands now, from what it was towards what the ground under it asks for.
static float clear_toward(bool had, float was, double ago, float target)
{
	if (!had)
		return target;
	return was + (1.0f - expf(-(float)ago / (target > was ? CLEAR_RISE_TICKS : CLEAR_FALL_TICKS))) * (target - was);
}

// From the lean it had towards the one the ground gives, smoothly in the game's time.
static void lean_toward(bool had, const float was[2], double ago, const float target[2], float out[2])
{
	const float a = had ? 1.0f - expf(-(float)ago / LEAN_TICKS) : 1.0f;
	for (int i = 0; i < 2; ++i)
		out[i] = had ? was[i] + a * (target[i] - was[i]) : target[i];
}

static void lean_limit(float lean[2])
{
	const float most = tanf(LEAN_MOST * (float)M_PI / 180.0f);
	const float length = sqrtf(lean[0] * lean[0] + lean[1] * lean[1]);
	if (length > most)
	{
		lean[0] *= most / length;
		lean[1] *= most / length;
	}
}

// The plane h = a + b (u - mu) + c (v - mv) through points by least squares (mu, mv their mean):
// out = { mu, mv, a, b, c, how far the points are from it (root mean square) }; false if they don't span one.
static bool fit_plane(const float *h, const float *u, const float *v, int count, float out[6])
{
	if (count < 3)
		return false;
	float mu = 0, mv = 0, mh = 0;
	for (int i = 0; i < count; ++i)
	{
		mu += u[i];
		mv += v[i];
		mh += h[i];
	}
	mu /= count;
	mv /= count;
	mh /= count;
	float suu = 0, suv = 0, svv = 0, suh = 0, svh = 0;
	for (int i = 0; i < count; ++i)
	{
		const float du = u[i] - mu, dv = v[i] - mv, dh = h[i] - mh;
		suu += du * du;
		suv += du * dv;
		svv += dv * dv;
		suh += du * dh;
		svh += dv * dh;
	}
	const float det = suu * svv - suv * suv;
	if (!(det > 1e-3f * SDL_max(suu * svv, 1e-6f)))
		return false;
	out[0] = mu;
	out[1] = mv;
	out[2] = mh;
	out[3] = (suh * svv - svh * suv) / det;
	out[4] = (svh * suu - suh * suv) / det;
	float off = 0;
	for (int i = 0; i < count; ++i)
	{
		const float e = h[i] - mh - out[3] * (u[i] - mu) - out[4] * (v[i] - mv);
		off += e * e;
	}
	out[5] = sqrtf(off / count);
	return true;
}

// How far the ground under a thing's footprint stands above its base (q->slope: leaning) when it stands at base + lift.
static float ground_over(const StandQuery *q, float lift)
{
	StandQuery inner = *q;
	float box[4], h[9], u[9], v[9], over = 0;
	for (int c = 0; c < 4; ++c)
	{
		const float middle = (q->footprint[c & 1] + q->footprint[(c & 1) + 2]) / 2;
		box[c] = middle + (q->footprint[c] - middle) * CLEAR_FOOTPRINT;
	}
	inner.footprint = box;
	for (int step = 0; step < 2; ++step)  // (the ground under it moves a little with its height)
	{
		const int count = stand_samples(&inner, lift + over, h, u, v);
		float most = 0;
		for (int i = 0; i < count; ++i)
			most = SDL_max(most, h[i] - q->slope[0] * u[i] - q->slope[1] * v[i] - lift);
		over = most;
	}
	return over;
}

// A thing alone on the terrain: its lean (by the plane under its footprint) and its lift with it.
static void lean_alone(const L3DObject *object, int o, const float *footprint)
{
	const float base = object_bases[o] + object->height;
	StandQuery q;
	if (!stand_query(object_x(object), object_y(object), base, footprint, NULL, &q) || !q.on_ground)
		return;
	float was[2] = { 0, 0 }, clear = 0;
	double ago = 0;
	const bool had = lean_recall(&object->key, 1, was, &clear, &ago);
	float lift = object_lifts[o], k = align_scale(base + lift);
	float slope[2] = { was[0] * k, was[1] * k };
	q.slope = slope;
	if (had && (was[0] != 0 || was[1] != 0))
		lift = stand_lift_query(&q);
	// The ground under it there: where it is a slope, not a step (by a cliff it stands as upright things do).
	float h[9], u[9], v[9], plane[6], target[2] = { 0, 0 };
	k = align_scale(base + lift);
	if (fit_plane(h, u, v, stand_samples(&q, lift, h, u, v), plane))
	{
		const float plain = SDL_clamp((LEAN_STEP_ALL - plane[5] / stand.k) / (LEAN_STEP_ALL - LEAN_STEP_FROM), 0.0f, 1.0f);
		target[0] = plain * plane[3] / k;
		target[1] = plain * plane[4] / k;
		lean_limit(target);
	}
	float lean[2];
	lean_toward(had, was, ago, target, lean);
	if (had ? fabsf(lean[0] - was[0]) + fabsf(lean[1] - was[1]) > 1e-4f : lean[0] != 0 || lean[1] != 0)
	{
		slope[0] = lean[0] * k;
		slope[1] = lean[1] * k;
		lift = stand_lift_query(&q);
	}
	const float over = SDL_max(moves_over_ground(object) ? ground_over(&q, lift) : 0.0f,
	                           solids_under(object, o, footprint) - lift);
	clear = clear_toward(had, clear, ago, over);
	lean_remember(&object->key, 1, lean, clear);
	lift += clear;
	object_lifts[o] = lift;
	object_leans[o] = (ObjectLean){ lean[0], lean[1], object_x(object), object_y(object), base + lift, 0.0f };
}

// A piece of an object leaning together (lean_group).
typedef struct
{
	int object;
	float x, y;          // its position (game, as drawn)
	float base;          // its height before its lift
	float lift;          // what it would stand at alone, upright: the ground under its edge facing the camera
	float fx, fy;        // that edge's middle, from its position (game pixels as drawn)
	int first, samples;  // the ground under it (lean_group's h, u, v)
	float sink;          // how deep in the ground under it it may stand anywhere (world)
} LeanPiece;

// Where the pieces of an object stand leaning by `lean` (world rise per world unit) about (x0, y0) (k:
// align_scale there): all on one plane, its height at (x0, y0) in *height: their lifts' mean, but no piece
// deeper in the ground under it than it may (PIECE_SINK of its height); returns what it costs: how far the
// pieces stand from their own ground in all (world pixels), and leaning otherwise than `prior` (the plane of
// the ground under them) or than `was` (the lean before; NULL: none).
static float lean_pieces(const LeanPiece *pieces, int count, float x0, float y0, float k, const float lean[2],
                         const float prior[2], const float *was, const float *h, const float *u, const float *v,
                         float *height)
{
	static float own[L3D_MAX_OBJECTS];
	float mean = 0, least = -INFINITY;
	for (int i = 0; i < count; ++i)
	{
		const LeanPiece *p = &pieces[i];
		own[i] = p->lift - k * (lean[0] * (p->x + p->fx - x0) + lean[1] * (p->y + p->fy - y0));
		mean += own[i];
		for (int s = p->first; s < p->first + p->samples; ++s)
			least = SDL_max(least, h[s] - k * (lean[0] * (u[s] - x0) + lean[1] * (v[s] - y0)) - p->sink);
	}
	*height = SDL_max(mean / count, least);
	float wrong = 0;  // (floating and sinking)
	for (int i = 0; i < count; ++i)
		wrong += fabsf(*height - own[i]);
	const float dx = lean[0] - prior[0], dz = lean[1] - prior[1];
	const float sx = was != NULL ? lean[0] - was[0] : 0.0f, sz = was != NULL ? lean[1] - was[1] : 0.0f;
	return wrong + count * (LEAN_PRIOR * (dx * dx + dz * dz) + LEAN_STAY * (sx * sx + sz * sz));
}

// The pieces of one object on the terrain (members: their objects; footprints by object): one plane, one
// lean, so that they stay one as the game draws them.
static void lean_group(const L3DFrame *frame, const int *members, int count, float (*footprints)[5])
{
	static LeanPiece pieces[L3D_MAX_OBJECTS];
	static Uint32 keys[L3D_MAX_OBJECTS];
	static float h[L3D_MAX_OBJECTS * 9], u[L3D_MAX_OBJECTS * 9], v[L3D_MAX_OBJECTS * 9];
	int samples = 0;
	float x0 = 0, y0 = 0, base0 = 0, lift0 = 0;
	for (int i = 0; i < count; ++i)
	{
		const int o = members[i];
		const L3DObject *object = &frame->objects[o];
		const float *f = footprints[o];
		LeanPiece *p = &pieces[i];
		p->object = o;
		p->x = object_x(object);
		p->y = object_y(object);
		p->base = object_bases[o] + object->height;
		p->lift = object_lifts[o];
		int fi[3], fj[3];
		for (int n = 0; n < 3; ++n)
			stand_front(p->x + (f[0] + f[2]) / 2, p->y + (f[1] + f[3]) / 2, n, &fi[n], &fj[n]);
		p->fx = f[0] + (f[2] - f[0]) * (fi[0] + fi[1] + fi[2]) / 6.0f;
		p->fy = f[1] + (f[3] - f[1]) * (fj[0] + fj[1] + fj[2]) / 6.0f;
		keys[i] = object->key;
		x0 += p->x;
		y0 += p->y;
		base0 += p->base;
		lift0 += p->lift;
		// The ground under it, for the plane under them all and how deep it stands.
		StandQuery q;
		p->first = samples;
		p->samples = 0;
		p->sink = PIECE_SINK * f[4] * align_scale(p->base + p->lift);
		if (stand_query(p->x, p->y, p->base, f, NULL, &q))
		{
			const int n = stand_samples(&q, p->lift, h + samples, u + samples, v + samples);
			for (int s = samples; s < samples + n; ++s)
			{
				u[s] += p->x;
				v[s] += p->y;
			}
			samples += n;
			p->samples = n;
		}
	}
	x0 /= count;
	y0 /= count;
	base0 /= count;
	lift0 /= count;
	const float k = align_scale(base0 + lift0);

	// The plane of the ground under them, and the lean near it that fits their own ground best.
	float plane[6], prior[2] = { 0, 0 };
	if (fit_plane(h, u, v, samples, plane))
	{
		prior[0] = plane[3] / k;
		prior[1] = plane[4] / k;
		lean_limit(prior);
	}
	float was[2] = { 0, 0 }, clear = 0;
	double ago = 0;
	const bool had = lean_recall(keys, count, was, &clear, &ago);
	const float *stay = had ? was : NULL;
	float best[2] = { prior[0], prior[1] }, height;
	float best_cost = lean_pieces(pieces, count, x0, y0, k, best, prior, stay, h, u, v, &height);
	const float most = tanf(LEAN_MOST * (float)M_PI / 180.0f);
	const float starts[2][2] = { { 0, 0 }, { was[0], was[1] } };
	for (int c = 0; c < 2; ++c)
	{
		const float cost = lean_pieces(pieces, count, x0, y0, k, starts[c], prior, stay, h, u, v, &height);
		if (cost < best_cost)
		{
			best_cost = cost;
			best[0] = starts[c][0];
			best[1] = starts[c][1];
		}
	}
	// A grid over the leans allowed, then finer round the best.
	float centre[2] = { 0, 0 }, step = most / 3;
	for (int round = 0; round < 4; ++round)
	{
		const int reach = round == 0 ? 3 : 1;
		for (int b = -reach; b <= reach; ++b)
			for (int a = -reach; a <= reach; ++a)
			{
				float lean[2] = { centre[0] + a * step, centre[1] + b * step };
				if (lean[0] * lean[0] + lean[1] * lean[1] > most * most * 1.0001f)
					continue;
				const float cost = lean_pieces(pieces, count, x0, y0, k, lean, prior, stay, h, u, v, &height);
				if (cost < best_cost)
				{
					best_cost = cost;
					best[0] = lean[0];
					best[1] = lean[1];
				}
			}
		centre[0] = best[0];
		centre[1] = best[1];
		step /= 2;
	}
	float lean[2];
	lean_toward(had, was, ago, best, lean);
	lean_pieces(pieces, count, x0, y0, k, lean, prior, NULL, h, u, v, &height);
	bool moving = false;
	float on_solids = -INFINITY;
	for (int i = 0; i < count; ++i)
	{
		const int o = members[i];
		moving |= moves_over_ground(&frame->objects[o]);
		on_solids = SDL_max(on_solids, solids_under(&frame->objects[o], o, footprints[o]));
		pieces[i].sink *= PIECE_SINK_MOVING / PIECE_SINK;
	}
	float over = height;
	if (moving)
		lean_pieces(pieces, count, x0, y0, k, lean, prior, NULL, h, u, v, &over);
	over = SDL_max(over, on_solids);
	clear = clear_toward(had, clear, ago, over - height);
	lean_remember(keys, count, lean, clear);
	height += clear;
	for (int i = 0; i < count; ++i)
	{
		const int o = pieces[i].object;
		object_lifts[o] = height;
		object_leans[o] = (ObjectLean){ lean[0], lean[1], x0, y0, base0 + height, pieces[i].base - base0 };
	}
}

// The heights the frame's objects' layers put them at (layer_base), and how high those on the ground
// stand on it (stand_lift). The pieces of one object (L3DObject.group, group_link: made by the level's
// events at one time, or with one link not long apart; side by side on the sprites' grid, moving alike:
// MINERS's ore tug and its load, eight enemies; CAMANIS's boss, made row by row) stand together, so that
// they don't come apart where the ground under them changes height: on one plane, their lifts' mean, but no
// piece sunk more than half its height (by its edge, part of it overhangs rather than be buried); on
// terrain the plane leans with the ground (lean_group). Pieces of different objects never join, however
// near and alike (TYRIAN's walkers did, into one chain lifted at its middle). On terrain things alone lean
// with the ground too (lean_alone).
static void stand_lifts(const L3DFrame *frame, const float *heights);
static void slot_lifts(const L3DFrame *frame);

void compute_object_lifts(const L3DFrame *frame, const float *heights)
{
	stand_lifts(frame, heights);
	slot_lifts(frame);
}

// Of two enemies in the air on one layer that overlap, the game shows the one drawn later (the higher slot) in front.
// Here they fly at one height, and the taller model cut through the other (LAVA II's comets behind the rock gates, the
// claw ships under SPACE ATK's flames: 2026-12-22): the later one flies as much higher as clears the earlier one,
// rising as they come to overlap. (Aligned, a thing's height doesn't move it on the screen.) Not the pieces of one enemy.
// And what the game draws before the player flies low enough for its top to stay under the ship and the shots (JUNGLE's
// boss, 17 pixels high on the top enemies' layer, had the ship inside its shell), with what it stands over.
#define SLOT_LIFT_MOST 45.0f  // no more than this altogether (several over one another)
#define SLOT_LIFT_OVER 5.0f   // pixels of overlap at which it is all there
#define SLOT_UNDER_PLAYER 3.5f  // the ship's lower half and a little
#define SLOT_OVER_GROUND 1.0f   // what others push down stays this much over the ground under it
#define SQUASH_MOST 0.4f        // the least of its own height an enemy keeps where it doesn't fit

// Two objects are pieces of one enemy, drawn on one layer: they keep the order the game draws them in.
static bool one_enemy(const L3DObject *a, const L3DObject *b)
{
	return a->layer == b->layer && a->phase == b->phase &&
	       ((a->group != 0 && a->group == b->group) || (a->group_link != 0 && a->group_link == b->group_link));
}

// How high the flat upper maps the game draws an object over lie under a point of it at `height` (HARVEST's grass and
// trees are background 3, under its globes); none there: -INFINITY.
static float flats_under(const L3DObject *object, float x, float y, float height)
{
	float under = -INFINITY;
	for (int f = 0; f < flat_count; ++f)
	{
		if (flats[f].background->phase >= object->phase || flats[f].height <= under)
			continue;
		const float r = align_scale(height) / flats[f].k;
		const float gx = align.cx + (x - align.cx) * r, gy = align.cz + (y - align.cz) * r;
		MapAnchor a;
		if (stand_anchor(flats[f].background, flats[f].shift, gx, gy, &a) && plane_has_pixel(&a, flats[f].shift, gx, gy))
			under = flats[f].height;
	}
	return under;
}

// How high the ground (its terrain, what stands on background 1), the solids and the flat maps the game draws it over
// reach under an object, by its extent on the screen.
static float ground_under(const L3DObject *object, int o, const float at[6])
{
	float top = stand.on ? stand.rise : 0.0f;
	for (int i = 0; i < 9; ++i)
	{
		const float x = at[0] + (at[2] - at[0]) * (i % 3) / 2, y = at[1] + (at[3] - at[1]) * (i / 3) / 2;
		top = SDL_max(top, stand_ground_at(x, y));
		top = SDL_max(top, flats_under(object, x, y, at[4]) - stand.plane);
	}
	const float footprint[4] = { at[0] - object_x(object), at[1] - object_y(object), at[2] - object_x(object), at[3] - object_y(object) };
	return stand.plane + SDL_max(top, solids_under(object, o, footprint));
}

// Whether nothing of the ground is drawn under a game point: no background 1, or a hole of its terrain (space).
static bool over_nothing(float x, float y)
{
	const B3DTerrain *t = stand.terrain;
	if (!stand.on || stand.background == NULL)
		return true;
	MapAnchor a;
	if (t == NULL || !t->holes || !stand_anchor(stand.background, stand.shift, x, y, &a))
		return false;
	const float mx = a.column * B3D_TILE_W + (x - a.x), my = a.row * B3D_TILE_H + (y - stand.shift - a.z);
	const int sx = (int)lroundf(mx / t->sample) + t->side_columns * (B3D_TILE_W / t->sample), sy = (int)lroundf(my / t->sample);
	return sx >= 0 && sy >= 0 && sx < t->width && sy < t->height && t->heights[sy * t->width + sx] == B3D_TERRAIN_HOLE;
}

// (What the game draws with the ground's enemies flies too where there is no ground: BONUS's needles went through the
// domes of the eye turrets they fly over.)
static bool flying_enemy(const L3DObject *o)
{
	return o->enemy_sheet != 0 && (o->layer == L3D_SKY_ENEMY || o->layer == L3D_TOP_ENEMY ||
	                               (o->layer == L3D_GROUND_ENEMY && o->standin == 0 && over_nothing(object_x(o), object_y(o))));
}

// An enemy of the ground that moves over it, not with it: IXMUCANE's balls lay buried in the pods they roll over,
// SAWBLADES's saws in the glass domes, MACES's chests under the anchors they swing over. What stands is left on its ground.
// (group 0: made by another enemy, not by an event; UNDERDELI's darts lay inside the crabs that launch them.)
static bool ground_mover(const L3DObject *o)
{
	return o->enemy_sheet != 0 && o->layer == L3D_GROUND_ENEMY && o->standin == 0 &&
	       (o->group == 0 || fabsf(o->vx) > 0.1f || fabsf(o->vy - background_speed[1]) > 0.1f);
}

// How far a ground enemy is raised where the game draws it mostly over another one drawn before it: it is mounted there
// (the red dome on AST. CITY's tank, an enemy of its own, was buried in the tank's hull), its top clear
// of the other's by MOUNTED_CLEAR of its height. (Two made together are two by their links.)
#define MOUNTED_SHARE 0.5f
#define MOUNTED_CLEAR 0.4f

static float mounted_lift(const L3DFrame *frame, const int *flying, float (*extents)[6], int count, const L3DObject *a, const float at[6])
{
	const float area = SDL_max((at[2] - at[0]) * (at[3] - at[1]), 1.0f);
	float covered = 0, top = -INFINITY;
	for (int i = 0; i < count; ++i)
	{
		const L3DObject *b = &frame->objects[flying[i]];
		const float *under = extents[i];
		const float across = SDL_min(at[2], under[2]) - SDL_max(at[0], under[0]);
		const float along = SDL_min(at[3], under[3]) - SDL_max(at[1], under[1]);
		if (across <= 0 || along <= 0 || b->layer != a->layer || b->phase != a->phase ||
		    (a->group == b->group && a->group_link == b->group_link))
			continue;
		covered += across * along;
		top = SDL_max(top, under[5]);
	}
	return covered < MOUNTED_SHARE * area ? 0.0f : SDL_max(top + MOUNTED_CLEAR * (at[5] - at[4]) - at[5], 0.0f);
}

static void fit_stacks(const L3DFrame *frame, const int *flying, const bool *stays, float (*extents)[6], int count, int player_phase,
                       float ceiling);

// Whether what an enemy launched (the i-th of flying) is drawn among the pieces of the enemy `piece` is of, after some and
// before it: it flies over them all. The pieces after it rose over it, away from the others: SAVARA's airship in episode 7
// opened in steps round each ring it fires (2026-12-23).
static bool launched_among(const L3DFrame *frame, const int *flying, int i, const L3DObject *piece)
{
	if (frame->objects[flying[i]].group != 0)
		return false;
	for (int k = 0; k < i; ++k)
		if (one_enemy(piece, &frame->objects[flying[k]]))
			return true;
	return false;
}

// How many pixels two extents overlap on the screen, the lesser way (0 or less: not at all).
static float extents_overlap(const float *a, const float *b)
{
	return SDL_min(SDL_min(a[2], b[2]) - SDL_max(a[0], b[0]), SDL_min(a[3], b[3]) - SDL_max(a[1], b[1]));
}

// Whether two of flying (i drawn before j) are pieces of one enemy that rise and come down together: unless the game draws
// another thing between them that touches the one to be moved (`moved`, i or j). By its own share each, SAVARA's airship
// stood in steps wherever a ring lay over some of its pieces (2026-12-23).
static bool move_together(const L3DFrame *frame, const int *flying, const bool *stays, float (*extents)[6], int i, int j, int moved)
{
	const L3DObject *a = &frame->objects[flying[i]];
	if (stays[i] || stays[j] || !one_enemy(a, &frame->objects[flying[j]]))
		return false;
	for (int k = i + 1; k < j; ++k)
	{
		const L3DObject *b = &frame->objects[flying[k]];
		if (b->layer == a->layer && b->phase == a->phase && b->group != 0 && !one_enemy(a, b) &&
		    extents_overlap(extents[k], extents[moved]) > 0)
			return false;
	}
	return true;
}

static void slot_lifts(const L3DFrame *frame)
{
	static bool stays[L3D_MAX_OBJECTS];
	static int flying[L3D_MAX_OBJECTS];
	static float extents[L3D_MAX_OBJECTS][6], lifts[L3D_MAX_OBJECTS];
	const float ceiling = l3d_layer_height(L3D_PLAYER) * rgpu_camera.height_scale - SLOT_UNDER_PLAYER;
	int count = 0;
	for (int o = 0; o < frame->object_count; ++o)
	{
		const L3DObject *a = &frame->objects[o];
		const bool flies = flying_enemy(a);
		if (!flies && (a->layer != L3D_GROUND_ENEMY || a->enemy_sheet == 0 || a->standin != 0))
			continue;
		if (!object_extent(a, extents[count]))
			continue;
		stays[count] = !flies;
		float *at = extents[count];
		at[0] += object_x(a);
		at[2] += object_x(a);
		at[1] += object_y(a);
		at[3] += object_y(a);
		const float base = object_bases[o] + a->height + object_lifts[o];
		at[4] += base;
		at[5] += base;
		float lift = 0.0f;
		for (int i = 0; i < count && (flies || ground_mover(a)); ++i)
		{
			const L3DObject *b = &frame->objects[flying[i]];
			const float *under = extents[i];
			const float over = extents_overlap(at, under);
			// (A piece drawn later is lifted at least as far as those of its enemy before it.)
			if (flies && one_enemy(a, b))
				lift = SDL_max(lift, lifts[i]);
			if (over <= 0 || a->layer != b->layer || a->phase != b->phase || (a->group != 0 && a->group == b->group) ||
			    (a->group_link != 0 && a->group_link == b->group_link) || launched_among(frame, flying, i, a))
				continue;
			lift = SDL_max(lift, (under[5] + 0.5f - at[4]) * SDL_min(1.0f, over / SLOT_LIFT_OVER));
		}
		if (!flies)
			lift = SDL_max(lift, mounted_lift(frame, flying, extents, count, a, at));
		lift = SDL_min(lift, SLOT_LIFT_MOST);
		if (!flies)
			lift = SDL_clamp(lift, 0.0f, SDL_max(ceiling - at[5], 0.0f));
		object_lifts[o] += lift;
		at[4] += lift;
		at[5] += lift;
		lifts[count] = lift;
		flying[count++] = o;
		for (int i = 0; i < count - 1 && flies && lift > 0; ++i)  // (its enemy's earlier pieces with it)
			if (lifts[i] < lift && move_together(frame, flying, stays, extents, i, count - 1, i))
			{
				object_lifts[flying[i]] += lift - lifts[i];
				extents[i][4] += lift - lifts[i];
				extents[i][5] += lift - lifts[i];
				lifts[i] = lift;
			}
	}
	// (What is launched, over all of its enemy's pieces.)
	for (int i = 0; i < count; ++i)
	{
		if (stays[i] || frame->objects[flying[i]].group != 0)
			continue;
		float *at = extents[i], lift = 0.0f;
		for (int j = 0; j < count; ++j)
		{
			const float *under = extents[j];
			const float over = extents_overlap(at, under);
			const L3DObject *a = &frame->objects[flying[i]], *b = &frame->objects[flying[j]];
			if (j != i && over > 0 && a->layer == b->layer && a->phase == b->phase && launched_among(frame, flying, i, b))
				lift = SDL_max(lift, (under[5] + 0.5f - at[4]) * SDL_min(1.0f, over / SLOT_LIFT_OVER));
		}
		lift = SDL_min(lift, SDL_max(SLOT_LIFT_MOST - lifts[i], 0.0f));
		object_lifts[flying[i]] += lift;
		at[4] += lift;
		at[5] += lift;
		lifts[i] += lift;
	}

	int player_phase = -1;
	for (int o = 0; o < frame->object_count && player_phase < 0; ++o)
		if (player_ship(&frame->objects[o]))
			player_phase = frame->objects[o].phase;
	if (player_phase < 0)
		return;
	static float rooms[L3D_MAX_OBJECTS];  // how far each can come down, its top under the ship first
	for (int i = 0; i < count; ++i)
		rooms[i] = stays[i] ? 0.0f
		                    : extents[i][4] - (ground_under(&frame->objects[flying[i]], flying[i], extents[i]) + SLOT_OVER_GROUND);
	for (int i = count - 1; i >= 0; --i)
	{
		const L3DObject *a = &frame->objects[flying[i]];
		float *at = extents[i];
		lifts[i] = 0.0f;  // (how far it came down)
		if (a->phase >= player_phase || stays[i])
			continue;
		float drop = at[5] - ceiling;
		// (What lies under others goes no further down than the ground lets all of it: HARVEST's glass globes, 25 pixels
		// high, went into the trees. Where they don't fit one over the other they cut into one another.)
		float room = INFINITY;
		for (int j = 0; j < count; ++j)
			if (j == i || (one_enemy(a, &frame->objects[flying[j]]) && !stays[j]))
				room = SDL_min(room, rooms[j]);
		room = SDL_max(room, 0.0f);
		for (int j = i + 1; j < count; ++j)
		{
			const L3DObject *b = &frame->objects[flying[j]];
			const float *over_it = extents[j];
			const float over = extents_overlap(at, over_it);
			if (over > 0 && a->layer == b->layer && a->phase == b->phase && (a->group == 0 || a->group != b->group) &&
			    (a->group_link == 0 || a->group_link != b->group_link) && !launched_among(frame, flying, i, b))
				drop = SDL_max(drop, SDL_min((at[5] + 0.5f - over_it[4]) * SDL_min(1.0f, over / SLOT_LIFT_OVER), room));
			// (A piece drawn earlier comes down at least as far as those of its enemy after it: each by its own height,
			// NOSE DRIP's tongue came through the nose.)
			else if (one_enemy(a, b) && !stays[j])
				drop = SDL_max(drop, lifts[j]);
		}
		if (drop <= 0)
			continue;
		lifts[i] = drop;
		object_lifts[flying[i]] -= drop;
		at[4] -= drop;
		at[5] -= drop;
		for (int j = i + 1; j < count; ++j)  // (its enemy's later pieces with it)
			if (lifts[j] < drop && move_together(frame, flying, stays, extents, i, j, j))
			{
				object_lifts[flying[j]] -= drop - lifts[j];
				extents[j][4] -= drop - lifts[j];
				extents[j][5] -= drop - lifts[j];
				lifts[j] = drop;
			}
	}

	fit_stacks(frame, flying, stays, extents, count, player_phase, ceiling);
}

// What went into the ground so, or into a solid the game draws it over: too tall for the room between it and the ship
// (HARVEST's three glass globes, each 25 pixels high, over its trees, which leave 20: caps of them in the leaves). Such
// an enemy is flatter instead, its foot on the ground: from above that hardly shows. Where several lie over one another,
// each stands half its height over the next, so that its rim, half way up, is over the other's top. The pieces of one
// enemy as one.
static void fit_stacks(const L3DFrame *frame, const int *flying, const bool *stays, float (*extents)[6], int count, int player_phase,
                       float ceiling)
{
	static int member[L3D_MAX_OBJECTS];  // the enemy each piece is of, by its first piece; -1 none that this is for
	static struct
	{
		float bottom, top, foot, over, under;  // over, under: how many lie over and under it
		bool sunk;
	} enemies[L3D_MAX_OBJECTS];
	bool any = false;
	for (int i = 0; i < count; ++i)
	{
		const L3DObject *a = &frame->objects[flying[i]];
		member[i] = -1;
		if (stays[i] || a->phase >= player_phase)
			continue;
		for (int j = 0; j < i && member[i] < 0; ++j)
			if (member[j] == j && one_enemy(a, &frame->objects[flying[j]]))
				member[i] = j;
		if (member[i] < 0)
		{
			member[i] = i;
			enemies[i].bottom = INFINITY;
			enemies[i].top = enemies[i].foot = -INFINITY;
			enemies[i].over = enemies[i].under = 0;
		}
		const int e = member[i];
		enemies[e].bottom = SDL_min(enemies[e].bottom, extents[i][4]);
		enemies[e].top = SDL_max(enemies[e].top, extents[i][5]);
		enemies[e].foot = SDL_max(enemies[e].foot, ground_under(a, flying[i], extents[i]) + SLOT_OVER_GROUND);
		any |= enemies[e].sunk = enemies[e].bottom < enemies[e].foot;
	}
	if (!any)
		return;
	// (How many lie over each, the last drawn first; then under each, the first drawn first.)
	for (int pass = 0; pass < 2; ++pass)
		for (int k = 0; k < count; ++k)
		{
			const int i = pass == 0 ? count - 1 - k : k;
			for (int j = pass == 0 ? i + 1 : 0; j < (pass == 0 ? count : i) && member[i] >= 0; ++j)
			{
				if (member[j] < 0 || member[j] == member[i] || frame->objects[flying[i]].layer != frame->objects[flying[j]].layer)
					continue;
				const float *at = extents[i], *other = extents[j];
				const float lap = extents_overlap(at, other);
				if (lap <= 0)
					continue;
				const float share = SDL_min(1.0f, lap / SLOT_LIFT_OVER);
				if (pass == 0)
					enemies[member[i]].over = SDL_max(enemies[member[i]].over, enemies[member[j]].over + share);
				else
					enemies[member[i]].under = SDL_max(enemies[member[i]].under, enemies[member[j]].under + share);
				// (One of a stack sunk: all of it fitted.)
				if (enemies[member[i]].sunk || enemies[member[j]].sunk)
					enemies[member[i]].sunk = enemies[member[j]].sunk = true;
			}
		}
	for (int i = 0; i < count; ++i)
	{
		if (member[i] < 0 || !enemies[member[i]].sunk)
			continue;
		const int e = member[i], o = flying[i];
		const float high = SDL_max(enemies[e].top - enemies[e].bottom, 0.01f), room = ceiling - enemies[e].foot;
		const float levels = 1 + (enemies[e].over + enemies[e].under) / 2;
		const float squash = SDL_clamp(room / levels / high, SQUASH_MOST, 1.0f);
		const float bottom = enemies[e].over + enemies[e].under == 0
		                     ? enemies[e].foot
		                     : SDL_max(ceiling - (1 + enemies[e].over / 2) * high * squash, enemies[e].foot);
		const float height = object_bases[o] + frame->objects[o].height + object_lifts[o];
		object_squash[o] = squash;
		object_lifts[o] += bottom + (height - enemies[e].bottom) * squash - height;
	}
}

static void stand_lifts(const L3DFrame *frame, const float *heights)
{
	static int group[L3D_MAX_OBJECTS], pieces[L3D_MAX_OBJECTS];
	static float piece_heights[L3D_MAX_OBJECTS];
	static float footprints[L3D_MAX_OBJECTS][5];
	static bool covers[L3D_MAX_OBJECTS];
	int piece_count = 0;
	setup_solids(frame, heights);
	const bool leaning = stand.on && stand.terrain != NULL;
	for (int o = 0; o < frame->object_count; ++o)
	{
		const L3DObject *object = &frame->objects[o];
		group[o] = o;
		// (A stand-in lies where the map has it, whenever it is drawn.)
		object_bases[o] = layer_base(frame, heights, object->layer,
		                             object->standin != 0 ? SDL_min(object->phase, frame->player_phase) : object->phase);
		object_lifts[o] = 0.0f;
		object_squash[o] = 1.0f;
		object_leans[o] = (ObjectLean){ 0 };
		covers[o] = false;
		if (object->layer != L3D_GROUND_ENEMY || !stand.on || stand.background == NULL)
			continue;
		float *footprint = footprints[o];
		if (stand.terrain == NULL && stand.low == NULL)
		{
			object_lifts[o] = stand.rise;  // (a flat ground)
			if (ground_model_log_on() && object_footprint(object, footprint))
				log_ground_model(object, object_bases[o] + object->height, footprint);
			continue;
		}
		covers[o] = object_footprint(object, footprint);
		if (covers[o])
			log_ground_model(object, object_bases[o] + object->height, footprint);
		else
			memset(footprint, 0, sizeof(footprints[o]));
		piece_heights[o] = covers[o] ? footprint[4] * align_scale(object_bases[o] + object->height) : 0.0f;
		object_lifts[o] = stand_lift(object_x(object), object_y(object), object_bases[o] + object->height,
		                             covers[o] ? footprint : NULL);
		if (lifted_piece(object))
			pieces[piece_count++] = o;
	}
	// Neighbours on the 24 x 28 grid (a few pixels' slack: events shift some pieces) moving alike, made
	// at one time, or with one link not long apart (a boss made row by row as the map scrolls).
	for (int i = 0; i < piece_count; ++i)
		for (int j = i + 1; j < piece_count; ++j)
		{
			const L3DObject *a = &frame->objects[pieces[i]], *b = &frame->objects[pieces[j]];
			const bool together = a->group == b->group ||
			                      (a->group_link != 0 && a->group_link == b->group_link &&
			                       abs((int)a->group - (int)b->group) <= PIECES_LINK_TICKS);
			if (together && fabsf(a->x - b->x) <= 28.0f && fabsf(a->y - b->y) <= 32.0f && fabsf(a->vx - b->vx) < 0.01f &&
			    fabsf(a->vy - b->vy) < 0.01f)
				group[lift_group_root(group, pieces[j])] = lift_group_root(group, pieces[i]);
		}
	// A wreck's stand-ins (the pieces lying where the game paints them) over a step in the ground, the edge of a
	// pillar or a cliff: each piece on its own ground, not all at their mean, which floated the ones off the
	// step (SAVARA V's airship in its slot on a rock in the sea, up to 16 pixels over the water).
	{
		static float lo[L3D_MAX_OBJECTS], hi[L3D_MAX_OBJECTS];
		static bool all_standins[L3D_MAX_OBJECTS];
		for (int i = 0; i < piece_count; ++i)
		{
			lo[pieces[i]] = INFINITY;
			hi[pieces[i]] = -INFINITY;
			all_standins[pieces[i]] = true;
		}
		for (int i = 0; i < piece_count; ++i)
		{
			const int root = lift_group_root(group, pieces[i]);
			lo[root] = SDL_min(lo[root], object_lifts[pieces[i]]);
			hi[root] = SDL_max(hi[root], object_lifts[pieces[i]]);
			all_standins[root] &= frame->objects[pieces[i]].standin != 0;
		}
		static bool apart[L3D_MAX_OBJECTS];
		for (int i = 0; i < piece_count; ++i)
		{
			const int root = lift_group_root(group, pieces[i]);
			apart[pieces[i]] = all_standins[root] && hi[root] - lo[root] > STANDIN_STEP;
		}
		for (int i = 0; i < piece_count; ++i)
			if (apart[pieces[i]])
				group[pieces[i]] = pieces[i];
	}
	static int n[L3D_MAX_OBJECTS];
	for (int i = 0; i < piece_count; ++i)
		n[pieces[i]] = 0;
	for (int i = 0; i < piece_count; ++i)
		++n[lift_group_root(group, pieces[i])];
	if (leaning)
	{
		// Each object of pieces together; each thing alone by itself.
		static int members[L3D_MAX_OBJECTS];
		for (int i = 0; i < piece_count; ++i)
		{
			const int root = lift_group_root(group, pieces[i]);
			if (root != pieces[i] && n[root] > 1)
				continue;
			int count = 0;
			for (int j = 0; j < piece_count; ++j)
				if (lift_group_root(group, pieces[j]) == root)
					members[count++] = pieces[j];
			if (count > 1)
				lean_group(frame, members, count, footprints);
		}
		for (int o = 0; o < frame->object_count; ++o)
		{
			const L3DObject *object = &frame->objects[o];
			if (object->layer == L3D_GROUND_ENEMY && covers[o] && (!lifted_piece(object) || n[lift_group_root(group, o)] < 2))
				lean_alone(object, o, footprints[o]);
		}
		return;
	}
	static float sum[L3D_MAX_OBJECTS], least[L3D_MAX_OBJECTS];
	for (int i = 0; i < piece_count; ++i)
	{
		least[pieces[i]] = -INFINITY;
		sum[pieces[i]] = 0;
	}
	for (int i = 0; i < piece_count; ++i)
	{
		const int root = lift_group_root(group, pieces[i]);
		least[root] = SDL_max(least[root], object_lifts[pieces[i]] - piece_heights[pieces[i]] / 2);
		sum[root] += object_lifts[pieces[i]];
	}
	for (int i = 0; i < piece_count; ++i)
	{
		const int root = lift_group_root(group, pieces[i]);
		object_lifts[pieces[i]] = SDL_max(sum[root] / n[root], least[root]);
	}
}

/*
 * Draw groups. The game draws its maps and enemies one over another; here most of that order comes from the heights
 * they stand at. Not where a map is a solid (backgrounds 2 and 3 as rock with a top and walls): it scrolls at its own
 * speed over ground that rises as high as its top or higher and over enemies taller than it, so hills cut into its
 * walls and enemies stood up through its top (TYRIAN's platforms, ROOST's arches). The groups, from the bottom, each
 * drawn wholly under the next whatever their depths, and by depth within itself:
 *   1  the ground, its plants and what stands on it (DRAW_UNDER_SOLIDS)
 *   2  the solids: their tops in the game's order (background 3's over background 2's), their walls by depth, ending
 *      at the top of the rock they stand on
 *   3  what flies (DRAW_OPEN), well above them all (solid_top)
 * and where the game draws a solid over what flies (over_solid: background 3 over the sky's enemies; TYRIAN's rocks from
 * its platforms with the spikes on, event 21, over the player), what it draws before it passes under its top
 * (DRAW_UNDER_OVER_SOLIDS).
 * The stencil keeps them apart: the solids' covers (their tops, and their walls down to the ground's plane) are drawn
 * first, the topmost first, and mark their pixels; nothing of the groups under them is drawn there (set_draw_group,
 * add_background_batches). Below the ground's plane the walls go on by depth, down into sunken ground.
 *
 * What is wholly under a solid isn't drawn at all, so its shadow doesn't lie on the rock (hide_in_solids); what is
 * partly under one casts none (FRUIT's balls beside the wall put a dark stain on top of it).
 */

// The group of what the game draws in this phase, on this layer.
DrawGroup draw_group(L3DLayerType layer, int phase)
{
	const bool on_ground = layer == L3D_GROUND_ENEMY || layer == L3D_GROUND || layer == L3D_BG2_LOW;
	if (on_ground && phase < solid_phase)
		return DRAW_UNDER_SOLIDS;
	return phase < over_solid_phase ? DRAW_UNDER_OVER_SOLIDS : DRAW_OPEN;
}

#define COVERED_LEAST 3  // of its footprint's nine points (solid_at_footprint) under a solid: its shadow would lie on it

void hide_in_solids(const L3DFrame *frame)
{
	for (int o = 0; o < frame->object_count; ++o)
	{
		const L3DObject *object = &frame->objects[o];
		const DrawGroup group = draw_group(object->layer, object->phase);
		float footprint[5], top;
		object_shown[o] = 1.0f;
		object_covered[o] = false;
		if (group == DRAW_OPEN || !object_footprint(object, footprint))
			continue;
		const float height = object_bases[o] + object->height + object_lifts[o];
		for (int s = 0; s < solid_count; ++s)
			// (cut at the rock's edge until all of it is under)
			if (solids[s].background->phase > object->phase && (group == DRAW_UNDER_SOLIDS || solids[s].over))
			{
				const int under = solid_at_footprint(s, object_x(object), object_y(object), height, footprint, &top);
				if (under == 9)
					object_shown[o] = 0.0f;
				object_covered[o] |= under >= COVERED_LEAST;
			}
	}
}

static bool terrain_hole(const B3DTerrain *t, int sx, int sy)
{
	sx = SDL_clamp(sx, 0, t->width - 1);
	sy = SDL_clamp(sy, 0, t->height - 1);
	return t->holes && t->heights[sy * t->width + sx] == B3D_TERRAIN_HOLE;
}

static float terrain_height(const B3DTerrain *t, int sx, int sy, float hole_depth)
{
	sx = SDL_clamp(sx, 0, t->width - 1);
	sy = SDL_clamp(sy, 0, t->height - 1);
	const Sint8 h = t->heights[sy * t->width + sx];
	return t->holes && h == B3D_TERRAIN_HOLE ? -hole_depth : (float)h;
}

// How much of what is round a sample stands above a level (0..1; holes never do): a soft bell over FOOT_REACH samples
// each way.
#define FOOT_REACH 3
#define FOOT_STEP 6.0f  // a sample's neighbour this much higher (game pixels) is a wall over it, not a slope
static float foot_weight[2 * FOOT_REACH + 1], foot_level = -1;  // (the bell; the share at a foot beside a straight wall)

static float terrain_share_above(const B3DTerrain *t, int sx, int sy, float level)
{
	if (foot_level < 0)
	{
		float sum = 0, beyond = 0;
		for (int i = -FOOT_REACH; i <= FOOT_REACH; ++i)
		{
			sum += foot_weight[i + FOOT_REACH] = expf(-(float)(i * i) / (2 * 1.5f * 1.5f));
			if (i >= 1)
				beyond += foot_weight[i + FOOT_REACH];
		}
		for (int i = 0; i <= 2 * FOOT_REACH; ++i)
			foot_weight[i] /= sum;
		foot_level = beyond / sum;
	}
	float share = 0;
	for (int j = -FOOT_REACH; j <= FOOT_REACH; ++j)
		for (int i = -FOOT_REACH; i <= FOOT_REACH; ++i)
			if (!terrain_hole(t, sx + i, sy + j) && terrain_height(t, sx + i, sy + j, 0) > level)
				share += foot_weight[i + FOOT_REACH] * foot_weight[j + FOOT_REACH];
	return share;
}

// Where the foot of a wall stands, off its sample's place in the grid (game pixels): on the smooth line through its
// neighbours, where the share of what stands over it is what it is beside a straight wall. A foot is a hole's sample
// beside the surface (a chasm's wall, a floating rock's underside) or a sample with a neighbour FOOT_STEP higher (a
// cliff, a coast). So a wall's foot is a line with round corners, not the samples' stairs and square corners under a
// rounded lip (the QA report of 2026-12-19: MINES and MINEMAZE against the bright planet, SAVARA II's coast on its
// water). The same for the same sample in every tile and row, so their meshes still meet.
static void terrain_foot_offset(const B3DTerrain *t, int sx, int sy, float *dx, float *dz)
{
	*dx = *dz = 0;
	static int on = -1;  // (TYR3D_FOOT=0: the feet where their samples are, to compare)
	if (on < 0)
		on = SDL_getenv("TYR3D_FOOT") == NULL || SDL_atoi(SDL_getenv("TYR3D_FOOT")) != 0;
	if (!on)
		return;
	float level = -1000;  // (a hole's sample: all that isn't a hole stands over it)
	if (!terrain_hole(t, sx, sy))
	{
		const float h = terrain_height(t, sx, sy, 0);
		bool wall = false;
		for (int k = 0; k < 8 && !wall; ++k)
		{
			static const int nx[8] = { 1, -1, 0, 0, 1, -1, 1, -1 }, ny[8] = { 0, 0, 1, -1, 1, 1, -1, -1 };
			wall = !terrain_hole(t, sx + nx[k], sy + ny[k]) && terrain_height(t, sx + nx[k], sy + ny[k], 0) >= h + FOOT_STEP;
		}
		if (!wall)
			return;
		level = h + FOOT_STEP / 2;
	}
	const float gx = (terrain_share_above(t, sx + 1, sy, level) - terrain_share_above(t, sx - 1, sy, level)) / 2;
	const float gz = (terrain_share_above(t, sx, sy + 1, level) - terrain_share_above(t, sx, sy - 1, level)) / 2;
	const float g2 = gx * gx + gz * gz;
	if (g2 < 1e-5f)
		return;
	// Along the share's slope to where it is the level's (in samples), no further than a sample and a half.
	const float along = (foot_level - terrain_share_above(t, sx, sy, level)) / g2;
	float x = along * gx, z = along * gz;
	const float far = sqrtf(x * x + z * z);
	if (far > 1.5f)
	{
		x *= 1.5f / far;
		z *= 1.5f / far;
	}
	*dx = x * t->sample;
	*dz = z * t->sample;
}

// Adds what of a triangle stands above `bottom` to a list of triangles (its corners there new vertices): up to two.
static int triangle_above(V3DVertex *vertices, int *vertex_count, const Uint32 corners[3], float bottom, Uint32 *out)
{
	Uint32 kept[4];
	int count = 0;
	for (int c = 0; c < 3; ++c)
	{
		const Uint32 from = corners[c], to = corners[(c + 1) % 3];
		const float a = vertices[from].position[1] - bottom, b = vertices[to].position[1] - bottom;
		if (a >= 0)
			kept[count++] = from;
		if ((a >= 0) == (b >= 0))
			continue;
		// Where the side crosses it: everything of a vertex is floats, taken part of the way.
		enum { FLOATS = sizeof(V3DVertex) / sizeof(float) };
		const float t = a / (a - b);
		const float *p = (const float *)&vertices[from], *q = (const float *)&vertices[to];
		float *cut = (float *)&vertices[*vertex_count];
		for (int i = 0; i < FLOATS; ++i)
			cut[i] = p[i] + (q[i] - p[i]) * t;
		kept[count++] = (Uint32)(*vertex_count)++;
	}
	int n = 0;
	for (int c = 2; c < count; ++c)
	{
		out[n++] = kept[0];
		out[n++] = kept[c - 1];
		out[n++] = kept[c];
	}
	return n;
}

static BTBHGPUCustomMesh *terrain_mesh_of(const V3DVertex *vertices, int vertex_count, const Uint32 *indices, int index_count)
{
	if (index_count == 0)
		return NULL;
	BTBHGPUCustomMeshReport report;
	BTBHGPUCustomMesh *mesh = btbh_gpu_window_custom_mesh_create(window, vertices, (uint32_t)(vertex_count * sizeof(V3DVertex)),
	                                                             (uint32_t)vertex_count, indices, (uint32_t)index_count, &report);
	if (mesh == NULL)
		fprintf(stderr, "warning: terrain row mesh: %s\n", report.message);
	return mesh;
}

// A terrain row's meshes: the row, and for a solid (backgrounds 2 and 3) also its lid and its cover, down to
// row->cover_depth.
static void build_terrain_row(const B3DTerrain *t, TerrainRowMesh *row)
{
	const int set = row->set, map_row = row->map_row;
	const float hole_depth = row->hole_depth;
	const bool solid = set > 1;
	const int ring_rows = terrain_ring_rows();
	const int per_x = B3D_TILE_W / t->sample, per_y = B3D_TILE_H / t->sample;  // samples a tile
	const int columns = (t->width - 1) / per_x;
	const int vertices_per_tile = (per_x + 1) * (per_y + 1);
	const int max_triangles = columns * per_x * per_y * 2;
	const int max_vertices = columns * vertices_per_tile + max_triangles * 2;  // (and the cover's cut corners)
	static V3DVertex *vertices = NULL;
	static Uint32 *indices = NULL, *lid_indices = NULL, *cover_indices = NULL;
	static int capacity = 0;
	if (capacity < max_vertices)
	{
		free(vertices);
		free(indices);
		free(lid_indices);
		free(cover_indices);
		vertices = malloc(sizeof(V3DVertex) * (size_t)max_vertices);
		indices = malloc(sizeof(Uint32) * (size_t)max_triangles * 3);
		lid_indices = malloc(sizeof(Uint32) * (size_t)max_triangles * 3);
		cover_indices = malloc(sizeof(Uint32) * (size_t)max_triangles * 6);
		capacity = vertices != NULL && indices != NULL && lid_indices != NULL && cover_indices != NULL ? max_vertices : 0;
		if (capacity == 0)
			return;
	}

	const float length = sqrtf(sun_direction[0] * sun_direction[0] + sun_direction[1] * sun_direction[1] +
	                           sun_direction[2] * sun_direction[2]);
	const float light[3] = { -sun_direction[0] / length, -sun_direction[1] / length, -sun_direction[2] / length };
	const float up = SDL_max(light[1], 0.0f);
	const int wall_inset = SDL_clamp((int)(hole_depth / (2.0f * t->sample)), TERRAIN_WALL_INSET, SDL_max(per_x, per_y));
	int vc = 0, ic = 0;
	for (int c = 0; c < columns; ++c)
	{
		bool flipped;
		if (b3d_map_cell(set, map_row, c - t->side_columns, &flipped) < 0)
			continue;
		const Uint32 base = (Uint32)vc;
		bool any_surface = false;
		for (int j = 0; j <= per_y; ++j)
			for (int i = 0; i <= per_x; ++i)
			{
				const int sx = c * per_x + i, sy = map_row * per_y + j;
				const float h = terrain_height(t, sx, sy, hole_depth);
				float n[3] = { -(terrain_height(t, sx + 1, sy, hole_depth) - terrain_height(t, sx - 1, sy, hole_depth)) /
				                   (2.0f * t->sample),
				               1.0f,
				               -(terrain_height(t, sx, sy + 1, hole_depth) - terrain_height(t, sx, sy - 1, hole_depth)) /
				                   (2.0f * t->sample) };
				const float nl = sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
				for (int k = 0; k < 3; ++k)
					n[k] /= nl;
				// Hollows darker: how far the ground round about stands above this point.
				float around = 0;
				for (int k = 0; k < 8; ++k)
				{
					static const int dx[8] = { 4, -4, 0, 0, 3, -3, 3, -3 }, dy[8] = { 0, 0, 4, -4, 3, 3, -3, -3 };
					around += terrain_height(t, sx + dx[k], sy + dy[k], hole_depth);
				}
				const float hollow = SDL_clamp((around / 8 - h) / 24.0f, 0.0f, 0.4f);
				const float lambert = n[0] * light[0] + n[1] * light[1] + n[2] * light[2];
				// Deeper is darker: walls fade into the depths.
				const float deep = h < 0 ? SDL_max(1.0f + h / 70.0f, 0.3f) : 1.0f;
				float shade = (0.42f + 0.58f * SDL_max(lambert, 0.0f)) / (0.42f + 0.58f * up) * (1.0f - hollow) * deep;
				if (row->ice)
					shade = SDL_max(shade, ICE_DARKEST);
				// A hole's corner, at the foot of a wall, takes the colour of the surface a little way in
				// from its edge, past the edge's dark outline, so the wall shows the surface's own colours
				// down to its foot. (Beyond this tile too, in the ring's rows beside it: a surface that ends
				// at the tile's edge left its feet in the next one with a clear texel, a tear in the wall.)
				int pi = i, pj = j;
				const bool hole = terrain_hole(t, sx, sy);
				any_surface |= !hole;
				for (int k = 0; hole && k < 8; ++k)
				{
					static const int dx[8] = { 1, -1, 0, 0, 1, -1, 1, -1 }, dy[8] = { 0, 0, 1, -1, 1, 1, -1, -1 };
					int step = 0;
					for (int n = 1; n <= wall_inset; ++n)
					{
						const int ni = i + dx[k] * n, nj = j + dy[k] * n;
						const int mx = sx + dx[k] * n, my = sy + dy[k] * n;
						if (mx < 0 || mx >= t->width || my < 0 || my >= t->height || terrain_hole(t, mx, my))
							break;
						step = n;
					}
					if (step > 0)
					{
						pi = i + dx[k] * step;
						pj = j + dy[k] * step;
						break;
					}
				}
				V3DVertex *v = &vertices[vc++];
				memset(v, 0, sizeof(*v));
				v->position[0] = (float)(c * B3D_TILE_W + i * t->sample);
				v->position[1] = h;
				v->position[2] = (float)(j * t->sample);
				{
					float dx, dz;
					terrain_foot_offset(t, sx, sy, &dx, &dz);
					v->position[0] += dx;
					v->position[2] += dz;
				}
				memcpy(v->normal, n, sizeof(n));
				const float px = (float)(pi * t->sample), py = (float)(pj * t->sample);
				// In the map's texture (terrain_ring): the row's slot, the tile's place in it. A whole texture further on (it
				// repeats): the water's mask filters half a texel back from the first slot's top edge, and the shader's
				// remainder of a negative texel isn't defined in Vulkan (it took another row's: a hairline of water across
				// sand and stone, or of the dark tiles across the sea, where the ring comes round).
				v->uv[0] = 1 + (c * B3D_TILE_W + px) / (float)((t->width - 1) * t->sample);
				v->uv[1] = 1 + ((map_row % ring_rows) * B3D_TILE_H + py) / (float)(ring_rows * B3D_TILE_H);
				v->tangent[0] = 1;
				v->tangent[3] = 1;
				v->color[0] = v->color[1] = v->color[2] = shade;
				v->color[3] = 1;
			}
		if (!any_surface)
		{
			vc = (int)base;  // all holes: nothing of this tile
			continue;
		}
		for (int j = 0; j < per_y; ++j)
			for (int i = 0; i < per_x; ++i)
			{
				const Uint32 a = base + j * (per_x + 1) + i, b = a + 1, d = a + per_x + 1, e = d + 1;
				const int sx = c * per_x + i, sy = map_row * per_y + j;
				const bool ha = terrain_hole(t, sx, sy), hb = terrain_hole(t, sx + 1, sy);
				const bool hd = terrain_hole(t, sx, sy + 1), he = terrain_hole(t, sx + 1, sy + 1);
				if (!(ha && hb && he))
				{
					indices[ic++] = a;
					indices[ic++] = b;
					indices[ic++] = e;
				}
				if (!(ha && he && hd))
				{
					indices[ic++] = a;
					indices[ic++] = e;
					indices[ic++] = d;
				}
			}
	}
	row->mesh = terrain_mesh_of(vertices, vc, indices, ic);
	if (!solid || row->mesh == NULL)
		return;
	int lc = 0, cc = 0;
	const int surface_vertices = vc;
	for (int i = 0; i < ic; i += 3)
	{
		// (The top: no corner in a hole.)
		if (vertices[indices[i]].position[1] > -hole_depth && vertices[indices[i + 1]].position[1] > -hole_depth &&
		    vertices[indices[i + 2]].position[1] > -hole_depth)
			for (int c = 0; c < 3; ++c)
				lid_indices[lc++] = indices[i + c];
		cc += triangle_above(vertices, &vc, &indices[i], -row->cover_depth, cover_indices + cc);
	}
	row->lid = terrain_mesh_of(vertices, surface_vertices, lid_indices, lc);
	row->cover = terrain_mesh_of(vertices, vc, cover_indices, cc);
}

// A terrain row's meshes (NULL without any).
const TerrainRowMesh *terrain_row_mesh(const B3DTerrain *t, int set, int map_row, float hole_depth, float cover_depth)
{
	const bool ice = terrain_ice[set];
	++terrain_clock;
	int slot = 0;
	for (int i = 0; i < TERRAIN_ROWS_CACHED; ++i)
	{
		if (terrain_rows[i].generation == b3d_map_generation + 1 && terrain_rows[i].set == set &&
		    terrain_rows[i].map_row == map_row && terrain_rows[i].hole_depth == hole_depth &&
		    terrain_rows[i].cover_depth == cover_depth && terrain_rows[i].ice == ice)
		{
			terrain_rows[i].used = terrain_clock;
			return terrain_rows[i].mesh != NULL ? &terrain_rows[i] : NULL;
		}
		const bool stale = terrain_rows[i].generation != b3d_map_generation + 1;
		const bool slot_stale = terrain_rows[slot].generation != b3d_map_generation + 1;
		if ((stale && !slot_stale) || (stale == slot_stale && terrain_rows[i].used < terrain_rows[slot].used))
			slot = i;
	}
	TerrainRowMesh *row = &terrain_rows[slot];
	if (row->mesh != NULL)
		btbh_gpu_custom_mesh_destroy(row->mesh);
	if (row->lid != NULL)
		btbh_gpu_custom_mesh_destroy(row->lid);
	if (row->cover != NULL)
		btbh_gpu_custom_mesh_destroy(row->cover);
	*row = (TerrainRowMesh){ .set = set, .map_row = map_row, .hole_depth = hole_depth, .cover_depth = cover_depth, .ice = ice,
	                         .generation = b3d_map_generation + 1, .used = terrain_clock };
	build_terrain_row(t, row);
	return row->mesh != NULL ? row : NULL;
}

/* --- Solids over the ground (add_background_batches) ---------------------------------------- */

// A batch not drawn where a solid's cover has been (the ground, its plants and what stands on it).
void not_on_solids(BTBHGPUSceneGeometryBatch *b)
{
	b->stencil_reference = SOLID_STENCIL;
	b->stencil_compare = BTBH_GPU_SCENE_DEPTH_NOT_EQUAL;
	b->stencil_pass = BTBH_GPU_SCENE_STENCIL_KEEP;
}

// A batch of a draw group: not drawn where the solids over the group have been.
void set_draw_group(BTBHGPUSceneGeometryBatch *b, DrawGroup group)
{
	if (group == DRAW_OPEN)
		return;
	not_on_solids(b);
	if (group == DRAW_UNDER_OVER_SOLIDS)
		b->stencil_reference = OVER_SOLID_STENCIL;
}

SolidPlace solid_places[192];
int solid_place_count = 0;

void note_solid_place(SolidPlace *p, const B3DTerrain *t, float x, float z, float height, int map_row)
{
	const float k = align_scale(height);
	p->t = t;
	p->x = x;
	p->z = z;
	p->inv_k = 1.0f / k;
	p->z0 = align.cz + (z - align.cz) * k;
	p->z1 = align.cz + (z + B3D_TILE_H - align.cz) * k;
	p->map_row = map_row;
	p->per_y = B3D_TILE_H / t->sample;
}

// Whether a world point lies under a solid's top now.
bool under_solid(float wx, float wz)
{
	for (int i = 0; i < solid_place_count; ++i)
	{
		const SolidPlace *p = &solid_places[i];
		if (wz < p->z0 || wz > p->z1)
			continue;
		const float gx = align.cx + (wx - align.cx) * p->inv_k - p->x, gz = align.cz + (wz - align.cz) * p->inv_k - p->z;
		const int sx = (int)lroundf(gx / p->t->sample), j = (int)lroundf(gz / p->t->sample);
		const int sy = p->map_row * p->per_y + j;
		if (sx < 0 || sx >= p->t->width || j < 0 || j > p->per_y || sy < 0 || sy >= p->t->height)
			continue;
		if (!(p->t->holes && p->t->heights[sy * p->t->width + sx] == B3D_TERRAIN_HOLE))
			return true;
	}
	return false;
}

