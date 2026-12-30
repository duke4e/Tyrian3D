/*
 * Tyrian3D: background maps drawn directly in 3D. See background3d.h.
 */
#include "background3d.h"

#include "config.h"
#include "palette.h"
#include "paths3d.h"
#include "pcxmast.h"
#include "varz.h"
#include "wfc.h"

#include <btbh_gpu/btbh_gpu.h>

#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <zlib.h>

unsigned int b3d_map_generation = 0;

typedef struct
{
	Uint8 **map;              // first entry of the map
	int width, rows;
	const Uint8 *first_tile;  // shapes[0].sh
	ptrdiff_t tile_stride;    // distance between consecutive tiles
	int tile_count;
} MapSet;

// Map 1 as the 3D view has it: the game's, but for what the 2D view needs painted and a model shows whole
// (clear_arch_feet). Copied as a level's maps are loaded (b3d_note_tileset).
static Uint8 *ground_map[300][14];

static MapSet map_set(int set)
{
	switch (set)
	{
	case 1:
		return (MapSet){ &ground_map[0][0], 14, 300, megaData1.shapes[0].sh,
		                 sizeof(megaData1.shapes[0]), COUNTOF(megaData1.shapes) };
	case 2:
		return (MapSet){ &megaData2.mainmap[0][0], 14, 600, megaData2.shapes[0].sh,
		                 sizeof(megaData2.shapes[0]), COUNTOF(megaData2.shapes) };
	default:
		return (MapSet){ &megaData3.mainmap[0][0], 15, 600, megaData3.shapes[0].sh,
		                 sizeof(megaData3.shapes[0]), COUNTOF(megaData3.shapes) };
	}
}

_Static_assert(COUNTOF(megaData1.shapes) <= B3D_TILES_PER_SET, "atlas cells per map");

void b3d_build_atlas(Uint8 *indices, Uint8 *opaque, Uint8 *ground)
{
	memset(indices, 0, B3D_ATLAS_W * B3D_ATLAS_H);
	memset(opaque, 0, B3D_ATLAS_W * B3D_ATLAS_H);
	memset(ground, 0, B3D_ATLAS_W * B3D_ATLAS_H);

	// The blank cell: colour 0 everywhere.
	int bx, by;
	b3d_cell_origin(B3D_BLANK_CELL, &bx, &by);
	for (int y = -1; y <= B3D_TILE_H; ++y)
		memset(ground + (by + y) * B3D_ATLAS_W + bx - 1, 1, B3D_CELL_W);

	for (int set = 1; set <= B3D_SETS; ++set)
	{
		const MapSet m = map_set(set);
		for (int k = 0; k < m.tile_count; ++k)
		{
			const Uint8 *tile = m.first_tile + k * m.tile_stride;
			int ox, oy;
			b3d_cell_origin((set - 1) * B3D_TILES_PER_SET + k, &ox, &oy);

			// The tile and a border that repeats its edge pixels.
			for (int y = -1; y <= B3D_TILE_H; ++y)
				for (int x = -1; x <= B3D_TILE_W; ++x)
				{
					const Uint8 index = tile[SDL_clamp(y, 0, B3D_TILE_H - 1) * B3D_TILE_W + SDL_clamp(x, 0, B3D_TILE_W - 1)];
					const int i = (oy + y) * B3D_ATLAS_W + ox + x;
					indices[i] = index;
					opaque[i] = index != 0;
					ground[i] = set == 1;
				}
		}
	}
}

// Average brightness (low nibble of the palette index) of background 1 over the level's map.
static int ground_brightness(void)
{
	static unsigned int generation = 0;
	static int brightness = 8;
	if (generation == b3d_map_generation)
		return brightness;
	generation = b3d_map_generation;

	const MapSet m = map_set(1);
	Uint32 tile_sum[B3D_TILES_PER_SET] = { 0 };
	for (int k = 0; k < m.tile_count; ++k)
		for (int p = 0; p < B3D_TILE_W * B3D_TILE_H; ++p)
			tile_sum[k] += m.first_tile[k * m.tile_stride + p] & 0x0f;

	Uint64 sum = 0, pixels = 0;
	for (int i = 0; i < m.width * m.rows; ++i)
	{
		const Uint8 *data = m.map[i];
		const ptrdiff_t offset = data != NULL ? data - m.first_tile : -1;
		if (offset < 0 || offset % m.tile_stride != 0 || offset / m.tile_stride >= m.tile_count)
			continue;
		sum += tile_sum[offset / m.tile_stride];
		pixels += B3D_TILE_W * B3D_TILE_H;
	}
	if (pixels > 0)
		brightness = (int)((sum + pixels / 2) / pixels);
	return brightness;
}

const Uint32 *b3d_map_colors(int set)
{
	static unsigned int made_for[B3D_SETS];  // b3d_map_generation + 1
	static Uint32 pixels[B3D_SETS][256];
	Uint32 *count = pixels[set - 1];
	if (made_for[set - 1] == b3d_map_generation + 1)
		return count;
	made_for[set - 1] = b3d_map_generation + 1;
	memset(count, 0, sizeof(pixels[0]));

	const MapSet m = map_set(set);
	Uint32 shown[B3D_TILES_PER_SET] = { 0 };
	for (int i = 0; i < m.width * m.rows; ++i)
	{
		const ptrdiff_t offset = m.map[i] != NULL ? m.map[i] - m.first_tile : -1;
		if (offset >= 0 && offset % m.tile_stride == 0 && offset / m.tile_stride < m.tile_count)
			++shown[offset / m.tile_stride];
	}
	for (int k = 0; k < m.tile_count; ++k)
		for (int p = 0; p < B3D_TILE_W * B3D_TILE_H && shown[k] > 0; ++p)
			count[m.first_tile[k * m.tile_stride + p]] += shown[k];
	count[0] = 0;
	return count;
}

static void remap_colors(const L3DBackground *b, bool blend, Uint8 remap[256])
{
	const int below = blend ? ground_brightness() : 0;
	for (int i = 0; i < 256; ++i)
	{
		Uint8 index = (Uint8)i;
		if (blend)
			index = (index & 0xf0) | (((index & 0x0f) + below) / 2);
		for (int e = 0; e < b->effect_count; ++e)
		{
			switch (b->effects[e])
			{
			case L3D_EFFECT_LAVA:
				index = 0x70 | (index & 0x0f);
				break;
			case L3D_EFFECT_WATER:
				if ((index & 0x30) != 0)
					index = b->effect_params[e] | (index & 0x0f);
				break;
			case L3D_EFFECT_ICE:
				index = 0x80 | (index & 0x0f);
				break;
			}
		}
		remap[i] = index;
	}
}

void b3d_tile_remap(const L3DBackground *b, Uint8 remap[256])
{
	remap_colors(b, b->blend, remap);
}

void b3d_effect_remap(const L3DBackground *b, Uint8 remap[256])
{
	remap_colors(b, false, remap);
}

static int floor_div(int a, int b)
{
	return a / b - (a % b != 0 && (a < 0) != (b < 0));
}

// The scroll position one row further up the map, as the game will scroll to it: a looping map
// section continues at its wrap target (otherwise the map simply ends at its top).
static Uint8 **row_above(const L3DBackground *b, Uint8 **position, int width)
{
	position -= width;
	if (b->wrap_to > b->wrap && (intptr_t)position <= (intptr_t)b->wrap)
		position = b->wrap_to;
	return position;
}

/*
 * Beyond its sides the map continues with columns that wave function collapse (wfc.h) generates
 * from the map's own tiles: the tiles' neighbours in the map say which may stand next to which,
 * and the columns next to the map must fit its edge. Which of the tiles that fit a cell is chosen
 * follows a guide: the map mirrored at its edge (as TYR3D_SIDES=mirror shows it), sheared along
 * the slant of what meets the edge and warped by smooth noise the more the further out, so that its
 * large features (water, land, rock, the cliffs and walls across it) go on beyond the edge and close
 * there rather than stop, without the mirror's symmetry or its tiles turned round. Each tile is weighted by how often the map uses it and by how much it looks
 * like the guide's tile there (their colours, averaged in blocks), so common tiles of the right
 * look fill the sides and the map's rare pieces turn up only where the edge leaves no other choice.
 * They are made once per map, the same every time (the seed comes from the map). Further out, and
 * in bands of rows the solver could not fill, the map continues mirrored.
 */
#define SIDE_COLUMNS 16
#define SIDE_BAND_ROWS 24
#define SIDE_MAX_ROWS 600
#define SIDE_MIRROR (-2)  // not generated: mirror the map
#define SIDE_OWN (-1)
#define SIDE_TURNED(kind) (-3 - (kind))  // a tile kind mirrored left to right (and back again)

typedef struct
{
	unsigned int made_for;  // b3d_map_generation + 1, or 0
	Sint16 left[SIDE_MAX_ROWS][SIDE_COLUMNS];   // tile kind (see tile_kind); SIDE_MIRROR; SIDE_TURNED
	Sint16 right[SIDE_MAX_ROWS][SIDE_COLUMNS];
	// (close_edges: what the 3D view shows in place of the map's own outermost columns, empty where they cut a piece of
	// the map; SIDE_OWN: what the map has)
	Sint16 outer[2][SIDE_MAX_ROWS];
} MapSides;

static MapSides map_sides[B3D_SETS];

// A map entry as a tile kind for the solver: the tile's index, or tile_count for an empty entry.
static int tile_kind(const MapSet *m, const Uint8 *data)
{
	const ptrdiff_t offset = data != NULL ? data - m->first_tile : -1;
	if (offset >= 0 && offset % m->tile_stride == 0 && offset / m->tile_stride < m->tile_count)
		return (int)(offset / m->tile_stride);
	return m->tile_count;
}

// A tile's look for the guide: its colours averaged in blocks of 4 x 4 pixels (premultiplied by
// how opaque the block is, which is the fourth value; 0-255).
#define LOOK_W (B3D_TILE_W / 4)
#define LOOK_H (B3D_TILE_H / 4)
#define LOOK_SCALE 300.0f  // the mean squared difference of two looks' blocks that weighs a tile 1/e

typedef float TileLook[LOOK_H][LOOK_W][4];

static void tile_look(int set, const MapSet *m, int kind, bool mirrored, TileLook look)
{
	const SDL_Color *palette = palettes[pcxpal[3 - 1]];  // the levels' palette
	memset(look, 0, sizeof(TileLook));
	for (int y = 0; y < B3D_TILE_H; ++y)
		for (int x = 0; x < B3D_TILE_W; ++x)
		{
			const int tx = mirrored ? B3D_TILE_W - 1 - x : x;
			const Uint8 index = kind < m->tile_count ? m->first_tile[kind * m->tile_stride + y * B3D_TILE_W + tx] : 0;
			if (index == 0 && set != 1)
				continue;  // (colour 0 of backgrounds 2 and 3 is clear)
			float *block = look[y / 4][x / 4];
			block[0] += palette[index].r / 16.0f;
			block[1] += palette[index].g / 16.0f;
			block[2] += palette[index].b / 16.0f;
			block[3] += 255 / 16.0f;
		}
}

// Smooth value noise, about -1 to 1, for warping the guide.
static float lattice_value(Uint32 seed, int x, int y)
{
	Uint32 h = seed ^ ((Uint32)x * 0x27d4eb2du) ^ ((Uint32)y * 0x165667b1u);
	h ^= h >> 15;
	h *= 0x85ebca6bu;
	h ^= h >> 13;
	h *= 0xc2b2ae35u;
	h ^= h >> 16;
	return h / 2147483648.0f - 1.0f;
}

static float smooth_noise(Uint32 seed, float x, float y)
{
	const int x0 = (int)floorf(x), y0 = (int)floorf(y);
	float fx = x - x0, fy = y - y0;
	fx = fx * fx * (3 - 2 * fx);
	fy = fy * fy * (3 - 2 * fy);
	const float top = lattice_value(seed, x0, y0) + (lattice_value(seed, x0 + 1, y0) - lattice_value(seed, x0, y0)) * fx;
	const float bottom = lattice_value(seed, x0, y0 + 1) +
	                     (lattice_value(seed, x0 + 1, y0 + 1) - lattice_value(seed, x0, y0 + 1)) * fx;
	return top + (bottom - top) * fy;
}

typedef struct
{
	const WFCRules *rules;
	const int *grid;        // the map's kinds, row by row
	int width, rows;
	const float *likeness;  // [(map kind * 2 + mirrored) * kinds + kind]: each kind's weight where the guide has that tile
	const float *slope[2];  // per row, the left and the right edge's (see edge_slope)
	Uint32 seed;
} SideGuide;

// How the map's features run where they meet an edge, per row: rows (up the map) per column
// inwards, smoothed. A plain mirror turns a river or a cliff that meets the edge at a slant back
// on itself; the guide is sheared by twice the slope instead, so that it goes on straight.
#define SLOPE_SPAN 4      // rows above and below compared
#define SLOPE_MAX 2       // rows per column
#define SLOPE_SMOOTH 10   // rows above and below averaged

static void edge_slope(const int *grid, int width, int rows, const float (*colour)[4], bool left_side, float *slope)
{
	int *best = malloc(sizeof(int) * rows);
	if (best == NULL)
	{
		memset(slope, 0, sizeof(float) * rows);
		return;
	}
	for (int r = 0; r < rows; ++r)
	{
		// How unlike the edge's column the next three columns are, shifted by each slope.
		float unlike[2 * SLOPE_MAX + 1] = { 0 };
		for (int d = -SLOPE_MAX; d <= SLOPE_MAX; ++d)
			for (int k = 1; k <= 3; ++k)
				for (int t = -SLOPE_SPAN; t <= SLOPE_SPAN; ++t)
				{
					const int r0 = SDL_clamp(r + t, 0, rows - 1), rk = SDL_clamp(r + t - d * k, 0, rows - 1);
					const int c0 = left_side ? 0 : width - 1, ck = left_side ? k : width - 1 - k;
					const float *a = colour[grid[r0 * width + c0]], *b = colour[grid[rk * width + ck]];
					for (int v = 0; v < 4; ++v)
						unlike[d + SLOPE_MAX] += (a[v] - b[v]) * (a[v] - b[v]);
				}
		// A slant only where it fits clearly better than none.
		best[r] = 0;
		for (int d = -SLOPE_MAX; d <= SLOPE_MAX; ++d)
			if (unlike[d + SLOPE_MAX] < 0.6f * unlike[SLOPE_MAX] && unlike[d + SLOPE_MAX] < unlike[best[r] + SLOPE_MAX])
				best[r] = d;
	}
	for (int r = 0; r < rows; ++r)
	{
		float sum = 0;
		for (int t = -SLOPE_SMOOTH; t <= SLOPE_SMOOTH; ++t)
			sum += best[SDL_clamp(r + t, 0, rows - 1)];
		slope[r] = sum / (2 * SLOPE_SMOOTH + 1);
	}
	free(best);
}

// The map's tile that guides a side's cell, `out` columns from the map's edge (0: next to it),
// and whether the guide shows it mirrored.
static int guide_kind(const SideGuide *g, bool left_side, int row, int out, bool *mirrored)
{
	const Uint32 seed = g->seed ^ (left_side ? 0x68e31da4u : 0xb5297a4du);
	const float warp = (float)SDL_min(out, 10);
	const float x = out / 12.0f, y = row / 16.0f;
	const float shear = SDL_clamp(g->slope[left_side ? 0 : 1][row] * (2 * out + 1), -24.0f, 24.0f);
	const int r = SDL_clamp(row - (int)lroundf(shear - warp * 0.7f * smooth_noise(seed, x, y)), 0, g->rows - 1);
	const int o = SDL_max(0, out + (int)lroundf(warp * 0.3f * smooth_noise(seed ^ 0x9e3779b9u, x, y)));
	const int c = left_side ? -1 - o : g->width + o;
	const int period = floor_div(c, g->width);
	*mirrored = (period & 1) != 0;
	int column = c - period * g->width;
	if (*mirrored)
		column = g->width - 1 - column;
	return g->grid[r * g->width + column];
}

#define SIDE_LOOKAHEAD_ROWS 6  // rows a band is solved past its end

// Solves one side in bands of rows, each bound to the map's edge and to the band above it, and
// solved a few rows further than it keeps, so that the band below can go on from it.
// Returns how many bands the solver could not fill.
static int make_side(const SideGuide *g, const int *edge, bool left_side, Uint32 seed, Sint16 (*out)[SIDE_COLUMNS])
{
	const int kinds = g->rules->kinds;
	static float weights[(SIDE_BAND_ROWS + SIDE_LOOKAHEAD_ROWS) * SIDE_COLUMNS * WFC_MAX_KINDS];
	int failed = 0;
	int band[(SIDE_BAND_ROWS + SIDE_LOOKAHEAD_ROWS) * SIDE_COLUMNS];
	int above[SIDE_COLUMNS];
	bool have_above = false;
	for (int r0 = 0; r0 < g->rows; r0 += SIDE_BAND_ROWS)
	{
		const int n = SDL_min(SIDE_BAND_ROWS, g->rows - r0);
		const int solve = SDL_min(SIDE_BAND_ROWS + SIDE_LOOKAHEAD_ROWS, g->rows - r0);
		for (int r = 0; r < solve; ++r)
			for (int c = 0; c < SIDE_COLUMNS; ++c)
			{
				bool mirrored;
				const int guide = guide_kind(g, left_side, r0 + r, left_side ? SIDE_COLUMNS - 1 - c : c, &mirrored);
				memcpy(&weights[(r * SIDE_COLUMNS + c) * kinds], &g->likeness[(guide * 2 + mirrored) * kinds],
				       sizeof(float) * kinds);
			}

		// A few seeds bound to the map's edge and the band above, then a few free of the band above,
		// then a few free of the edge (a seam is less visible than a mirrored band).
		bool solved = false;
		for (int attempt = 0; attempt < 24 && !solved; ++attempt)
		{
			const int *bound_edge = attempt < 16 ? edge + r0 : NULL;
			solved = wfc_solve(g->rules, solve, SIDE_COLUMNS, left_side ? NULL : bound_edge, left_side ? bound_edge : NULL,
			                   have_above && (attempt < 8 || attempt >= 16) ? above : NULL, weights,
			                   seed ^ (Uint32)(r0 * 2654435761u) ^ (Uint32)(attempt * 40503u), band);
		}
		for (int r = 0; r < n; ++r)
			for (int c = 0; c < SIDE_COLUMNS; ++c)
				out[r0 + r][c] = solved ? (Sint16)band[r * SIDE_COLUMNS + c] : SIDE_MIRROR;
		have_above = solved;
		if (solved)
			memcpy(above, band + (n - 1) * SIDE_COLUMNS, sizeof(above));
		else
			++failed;
	}
	return failed;
}

// Sides are kept in files named by a hash of the map and of what shapes the result: first in
// the game's assets (assets/sides, made ahead of time by tools/precompute_sides.sh), then in the
// user's directory, where sides made while playing go. TYR3D_SIDES_WRITE=<dir> writes new ones
// there instead (for precomputing). The files are zlib-compressed rows of Sint16 kinds, each row
// the left side's columns, then the right side's.
#define SIDE_CACHE_VERSION 6

static bool side_file_path(const char *dir, Uint64 hash, char *path, size_t size)
{
	if (dir == NULL)
		return false;
	snprintf(path, size, "%s/%016llx.bin", dir, (unsigned long long)hash);
	return true;
}

static const char *shipped_sides_dir(void)
{
	static char buffer[1024];
	return tyr3d_resource_dir("TYR3D_SIDES_DIR", TYR3D_SIDES_DIR, "sides", buffer, sizeof(buffer));
}

static const char *user_sides_dir(char *buffer, size_t size)
{
	const char *dir = SDL_getenv("TYR3D_SIDES_WRITE");
	if (dir != NULL)
		return dir;
	if (get_user_directory() == NULL)
		return NULL;
	snprintf(buffer, size, "%s/tyrian3d-sides", get_user_directory());
	return buffer;
}

static bool read_sides_file(const char *path, int rows, MapSides *sides)
{
	FILE *f = fopen(path, "rb");
	if (f == NULL)
		return false;
	static Uint8 packed[SIDE_MAX_ROWS * 2 * SIDE_COLUMNS * sizeof(Sint16) + 1024];
	static Sint16 data[SIDE_MAX_ROWS][2][SIDE_COLUMNS];
	const size_t packed_size = fread(packed, 1, sizeof(packed), f);
	fclose(f);
	uLongf size = (uLongf)(rows * sizeof(data[0]));
	if (uncompress((Bytef *)data, &size, packed, (uLong)packed_size) != Z_OK || size != rows * sizeof(data[0]))
		return false;
	for (int r = 0; r < rows; ++r)
	{
		memcpy(sides->left[r], data[r][0], sizeof(data[r][0]));
		memcpy(sides->right[r], data[r][1], sizeof(data[r][1]));
	}
	return true;
}

static bool load_sides(Uint64 hash, int rows, MapSides *sides)
{
	char path[1024], buffer[1024];
	return (side_file_path(shipped_sides_dir(), hash, path, sizeof(path)) && read_sides_file(path, rows, sides)) ||
	       (side_file_path(user_sides_dir(buffer, sizeof(buffer)), hash, path, sizeof(path)) &&
	        read_sides_file(path, rows, sides));
}

static void save_sides(Uint64 hash, int rows, const MapSides *sides)
{
	char path[1024], buffer[1024];
	const char *dir = user_sides_dir(buffer, sizeof(buffer));
	if (!side_file_path(dir, hash, path, sizeof(path)))
		return;
	SDL_CreateDirectory(dir);

	static Sint16 data[SIDE_MAX_ROWS][2][SIDE_COLUMNS];
	static Uint8 packed[SIDE_MAX_ROWS * 2 * SIDE_COLUMNS * sizeof(Sint16) + 1024];
	for (int r = 0; r < rows; ++r)
	{
		memcpy(data[r][0], sides->left[r], sizeof(data[r][0]));
		memcpy(data[r][1], sides->right[r], sizeof(data[r][1]));
	}
	uLongf packed_size = sizeof(packed);
	if (compress2(packed, &packed_size, (const Bytef *)data, (uLong)(rows * sizeof(data[0])), 9) != Z_OK)
		return;
	FILE *f = fopen(path, "wb");
	if (f == NULL)
		return;
	const bool ok = fwrite(packed, 1, packed_size, f) == packed_size;
	if (fclose(f) != 0 || !ok)
		remove(path);
}

static void mirror_sides(MapSides *sides)
{
	for (int r = 0; r < SIDE_MAX_ROWS; ++r)
	{
		sides->outer[0][r] = sides->outer[1][r] = SIDE_OWN;
		for (int c = 0; c < SIDE_COLUMNS; ++c)
			sides->left[r][c] = sides->right[r][c] = SIDE_MIRROR;
	}
}

/*
 * Where the map shows something right up to its edge and the column generated beside it is empty (no tile of the map ever
 * follows the edge's there: the original never showed that side), a rock or a platform ended in a wall straight as a
 * ruler, seen in the wide view (FRUIT's hexagons, GAUNTLET's rock); or the map's own outermost column, which the original
 * hardly showed, is empty beside a piece that goes on (ASTEROID2's base, MINES's rock). There the map's piece goes on
 * mirrored instead, all of what hangs together with it, as far as its outline closes; what was generated in its way is
 * left out, with all that hangs together with that, and so are pieces that end at the map's edge in such a wall
 * themselves. (Applied to the sides as they are kept in files, not kept there.)
 */
#define CUT_PIXELS 8  // of a tile's 28 pixel side, so many showing at the edge with nothing beside them are a cut, unless
                      // the map has the two tiles side by side further in (a straight wall is drawn so)
#define EDGE_CELLS (SIDE_COLUMNS + 1)  // a row's cells going out: the map's outermost column, then the side's

typedef struct
{
	Uint32 left, right;  // which pixels show along each side of the tile
	bool top, bottom;    // whether any does
	bool empty;
} TileRim;

// Whether a pixel of a background's tile shows (background 1's black is space).
static bool tile_pixel_shows(int set, Uint8 value)
{
	return set == 1 ? (value & 0x0f) > 1 : value != 0;
}

static void tile_rim(int set, const MapSet *m, int kind, TileRim *rim)
{
	memset(rim, 0, sizeof(*rim));
	rim->empty = true;
	if (kind < 0 || kind >= m->tile_count)
		return;
	const Uint8 *data = m->first_tile + kind * m->tile_stride;
	for (int y = 0; y < B3D_TILE_H; ++y)
		for (int x = 0; x < B3D_TILE_W; ++x)
			if (tile_pixel_shows(set, data[y * B3D_TILE_W + x]))
			{
				rim->empty = false;
				rim->left |= x == 0 ? 1u << y : 0;
				rim->right |= x == B3D_TILE_W - 1 ? 1u << y : 0;
				rim->top |= y == 0;
				rim->bottom |= y == B3D_TILE_H - 1;
			}
}

typedef struct
{
	const int *grid;
	int width, rows;
	bool left_side;
	const TileRim *rims;             // per kind
	Sint16 (*side)[SIDE_COLUMNS];    // sides->left or right
	Sint16 *outer;                   // sides->outer of this side
	int axis;                        // the mirror stands this many columns in from the map's edge (0 or 1)
	bool (*mirrored)[EDGE_CELLS];    // the map's piece goes on there
} EdgeCloser;

// The map's tile `in` columns in from the edge.
static int edge_kind(const EdgeCloser *e, int row, int in)
{
	return e->grid[row * e->width + (e->left_side ? in : e->width - 1 - in)];
}

static Sint16 *edge_cell(const EdgeCloser *e, int row, int cell)
{
	return cell == 0 ? &e->outer[row] : &e->side[row][e->left_side ? SIDE_COLUMNS - cell : cell - 1];
}

// What stands in a cell, as MapSides has it: the map mirrored on the axis, or what is there now.
static int cell_kind(const EdgeCloser *e, int row, int cell, bool mirrored)
{
	const int now = *edge_cell(e, row, cell);
	if (!mirrored && now == SIDE_OWN)
		return edge_kind(e, row, 0);
	if (!mirrored && now != SIDE_MIRROR)
		return now;
	const int axis = mirrored ? e->axis : 0, wide = e->width - axis;
	const int out = cell - 1 + axis;  // columns out from the axis
	const bool turned = (out / wide & 1) == 0;
	const int kind = edge_kind(e, row, axis + (turned ? out % wide : wide - 1 - out % wide));
	return turned ? SIDE_TURNED(kind) : kind;
}

// Its rim as it is drawn, with left towards the map's middle.
static TileRim cell_rim(const EdgeCloser *e, int row, int cell, bool mirrored)
{
	const int kind = cell_kind(e, row, cell, mirrored);
	const bool turned = kind < SIDE_MIRROR;
	TileRim rim = e->rims[turned ? SIDE_TURNED(kind) : kind];
	if (turned != e->left_side)
	{
		const Uint32 t = rim.left;
		rim.left = rim.right;
		rim.right = t;
	}
	return rim;
}

// Goes from a cell over all that hangs together with it, mirrored or as it is now: cells whose sides both show something
// where they meet. `mark` is set for each.
static void edge_flood(const EdgeCloser *e, int row, int cell, bool mirrored, bool (*mark)[EDGE_CELLS], int *stack)
{
	const int first = e->axis == 0 || !mirrored ? 1 : 0;
	int size = 0;
	if (cell < first || mark[row][cell] || cell_rim(e, row, cell, mirrored).empty)
		return;
	mark[row][cell] = true;
	stack[size++] = row * EDGE_CELLS + cell;
	while (size > 0)
	{
		const int at = stack[--size], r = at / EDGE_CELLS, c = at % EDGE_CELLS;
		const TileRim here = cell_rim(e, r, c, mirrored);
		static const int dr[4] = { 0, 0, -1, 1 }, dc[4] = { -1, 1, 0, 0 };
		for (int k = 0; k < 4; ++k)
		{
			const int nr = r + dr[k], nc = c + dc[k];
			if (nr < 0 || nr >= e->rows || nc < first || nc >= EDGE_CELLS || mark[nr][nc] || e->mirrored[nr][nc])
				continue;
			const TileRim there = cell_rim(e, nr, nc, mirrored);
			if (k == 0 ? !here.left || !there.right : k == 1 ? !here.right || !there.left
			    : k == 2 ? !here.top || !there.bottom : !here.bottom || !there.top)
				continue;
			mark[nr][nc] = true;
			stack[size++] = nr * EDGE_CELLS + nc;
		}
	}
}

// Whether that many pixels along a tile's side are a cut.
static bool cut_pixels(Uint32 bare)
{
	int pixels = 0;
	for (; bare != 0; bare &= bare - 1)
		++pixels;
	return pixels >= CUT_PIXELS;
}

// Whether the map has the two tiles side by side as they stand here, the one nearer its middle first: not at its
// outermost columns, which cut.
static bool side_by_side(const EdgeCloser *e, int inner, int outer)
{
	const int left = e->left_side ? outer : inner, right = e->left_side ? inner : outer;
	for (int r = 0; r < e->rows; ++r)
		for (int c = 2; c + 3 < e->width; ++c)
			if (e->grid[r * e->width + c] == left && e->grid[r * e->width + c + 1] == right)
				return true;
	return false;
}

// Whether the piece of the map beside the axis is cut there by what stands beside it.
static bool edge_cut(const EdgeCloser *e, int row)
{
	const int cell = 1 - e->axis, edge = edge_kind(e, row, e->axis), beside = cell_kind(e, row, cell, false);
	if (e->mirrored[row][cell] || beside < 0 || (e->axis == 1 && !e->rims[beside].empty) ||
	    (e->axis == 0 && *edge_cell(e, row, 0) != SIDE_OWN))
		return false;
	const Uint32 shown = e->left_side ? e->rims[edge].left : e->rims[edge].right;
	return cut_pixels(shown & ~cell_rim(e, row, cell, false).left) && !side_by_side(e, edge, beside);
}

// The other way round: a piece generated beside the map that ends at the map's edge in such a wall goes, where it hangs
// together with nothing of the map's (COLLECTOR's hulls). Returns in how many rows.
static int drop_cut_pieces(const EdgeCloser *e, int blank)
{
	static bool piece[SIDE_MAX_ROWS][EDGE_CELLS];
	static int stack[SIDE_MAX_ROWS * EDGE_CELLS];
	int cut = 0;
	for (int row = 0; row < e->rows; ++row)
	{
		const int beside = cell_kind(e, row, 1, false), edge = cell_kind(e, row, 0, false);
		if (e->mirrored[row][1] || beside < 0 || edge < 0 ||
		    !cut_pixels(cell_rim(e, row, 1, false).left & ~cell_rim(e, row, 0, false).right) || side_by_side(e, edge, beside))
			continue;
		memset(piece, 0, sizeof(piece));
		edge_flood(e, row, 1, false, piece, stack);
		bool joined = false;
		for (int r = 0; r < e->rows && !joined; ++r)
			joined = piece[r][1] && (cell_rim(e, r, 1, false).left & cell_rim(e, r, 0, false).right) != 0;
		if (joined)
			continue;
		for (int r = 0; r < e->rows; ++r)
			for (int c = 1; c < EDGE_CELLS; ++c)
				if (piece[r][c])
					*edge_cell(e, r, c) = (Sint16)blank;
		++cut;
	}
	return cut;
}

// Returns how many rows were cut.
static int close_side(EdgeCloser *e, int blank)
{
	static bool drop[SIDE_MAX_ROWS][EDGE_CELLS], piece[SIDE_MAX_ROWS][EDGE_CELLS];
	static int stack[SIDE_MAX_ROWS * EDGE_CELLS];
	int closed = 0;
	for (int turn = 0; turn < 32; ++turn)
	{
		// The cuts, and the map's pieces that go on there.
		int cut = 0;
		memset(piece, 0, sizeof(piece));
		for (int r = 0; r < e->rows; ++r)
			if (edge_cut(e, r))
			{
				edge_flood(e, r, 1 - e->axis, true, piece, stack);
				++cut;
			}
		if (cut == 0)
			break;
		closed += cut;

		// What was generated there goes, and what hangs together with it or runs into the piece from beside it.
		memset(drop, 0, sizeof(drop));
		for (int r = 0; r < e->rows; ++r)
			for (int c = 0; c < EDGE_CELLS; ++c)
			{
				if (!piece[r][c])
					continue;
				edge_flood(e, r, c, false, drop, stack);
				static const int dr[4] = { 0, 0, -1, 1 }, dc[4] = { -1, 1, 0, 0 };
				for (int k = 0; k < 4; ++k)
				{
					const int nr = r + dr[k], nc = c + dc[k];
					if (nr < 0 || nr >= e->rows || nc < 1 || nc >= EDGE_CELLS || piece[nr][nc] || e->mirrored[nr][nc])
						continue;
					const TileRim there = cell_rim(e, nr, nc, false);
					if (k == 0 ? there.right : k == 1 ? there.left : k == 2 ? there.bottom : there.top)
						edge_flood(e, nr, nc, false, drop, stack);
				}
			}
		for (int r = 0; r < e->rows; ++r)
			for (int c = 0; c < EDGE_CELLS; ++c)
				if (piece[r][c])
				{
					e->mirrored[r][c] = true;
					*edge_cell(e, r, c) = (Sint16)cell_kind(e, r, c, true);
				}
				else if (drop[r][c])
					*edge_cell(e, r, c) = (Sint16)blank;
	}
	return closed;
}

static void close_edges(int set, const MapSet *m, const int *grid, int rows, MapSides *sides)
{
	static TileRim rims[B3D_TILES_PER_SET + 1];
	static bool mirrored[SIDE_MAX_ROWS][EDGE_CELLS];
	int blank = m->tile_count;
	for (int k = m->tile_count; k >= 0; --k)
		tile_rim(set, m, k, &rims[k]);
	if (set == 1)  // (only space, with tiles that show nothing: a ground all over has no outline to close)
	{
		int empty = 0;
		for (int i = 0; i < rows * m->width; ++i)
			if (grid[i] >= m->tile_count || rims[grid[i]].empty)
			{
				blank = grid[i];
				++empty;
			}
		if (empty < rows * m->width / 20)
			return;
	}
	int closed[2] = { 0, 0 }, dropped = 0;
	for (int side = 0; side < 2; ++side)
	{
		memset(mirrored, 0, sizeof(mirrored));
		for (int axis = 1; axis >= 0; --axis)
		{
			EdgeCloser e = { grid, m->width, rows, side == 0, rims, side == 0 ? sides->left : sides->right,
			                 sides->outer[side], axis, mirrored };
			closed[axis] += close_side(&e, blank);
			if (axis == 0)
				dropped += drop_cut_pieces(&e, blank);
		}
	}
	if (closed[0] + closed[1] + dropped > 0 && SDL_getenv("TYR3D_LOG_SIDES") != NULL)
		printf("background %d: rows cut at the map's edge go on mirrored: %d, and %d a column in; pieces cut beside it gone: %d\n",
		       set, closed[0], closed[1], dropped);
}

static void make_sides(int set, const MapSet *m, MapSides *sides)
{
	mirror_sides(sides);
	const char *mode = SDL_getenv("TYR3D_SIDES");  // "mirror": the old way, for comparison
	if (mode != NULL && SDL_strcmp(mode, "mirror") == 0)
		return;

	const int rows = SDL_min(m->rows, SIDE_MAX_ROWS);
	const int kinds = m->tile_count + 1;
	int *grid = malloc(sizeof(int) * rows * m->width);
	int *left_edge = malloc(sizeof(int) * rows), *right_edge = malloc(sizeof(int) * rows);
	WFCRules *rules = malloc(sizeof(WFCRules));
	float *likeness = malloc(sizeof(float) * kinds * 2 * kinds);
	TileLook *looks = malloc(sizeof(TileLook) * kinds * 2);
	float (*colour)[4] = malloc(sizeof(float[4]) * kinds);
	float *slope = malloc(sizeof(float) * rows * 2);
	if (grid != NULL && left_edge != NULL && right_edge != NULL && rules != NULL && likeness != NULL && looks != NULL &&
	    colour != NULL && slope != NULL)
	{
		// FNV-1a of the map and of the settings, for the seed and the cache.
		Uint64 hash = 14695981039346656037ull;
		const int settings[] = { SIDE_CACHE_VERSION, SIDE_COLUMNS, SIDE_BAND_ROWS, m->tile_count, m->width, rows };
		for (size_t i = 0; i < COUNTOF(settings); ++i)
			hash = (hash ^ (Uint64)settings[i]) * 1099511628211ull;
		for (int r = 0; r < rows; ++r)
			for (int c = 0; c < m->width; ++c)
			{
				const int kind = tile_kind(m, m->map[r * m->width + c]);
				grid[r * m->width + c] = kind;
				hash = (hash ^ (Uint64)kind) * 1099511628211ull;
			}

		if (!load_sides(hash, rows, sides))
		{
			const Uint64 start = SDL_GetTicksNS();
			wfc_learn(rules, kinds, grid, rows, m->width);

			// Each kind's weight where the guide has each tile, as it is and mirrored: how often the
			// map uses it, less the more it looks unlike the guide's tile.
			for (int k = 0; k < kinds; ++k)
			{
				tile_look(set, m, k, false, looks[k * 2]);
				tile_look(set, m, k, true, looks[k * 2 + 1]);
				for (int v = 0; v < 4; ++v)
				{
					colour[k][v] = 0;
					for (int y = 0; y < LOOK_H; ++y)
						for (int x = 0; x < LOOK_W; ++x)
							colour[k][v] += looks[k * 2][y][x][v] / (LOOK_W * LOOK_H);
				}
			}
			for (int g = 0; g < kinds * 2; ++g)
				for (int k = 0; k < kinds; ++k)
				{
					float difference = 0;
					for (int y = 0; y < LOOK_H; ++y)
						for (int x = 0; x < LOOK_W; ++x)
							for (int v = 0; v < 4; ++v)
							{
								const float d = looks[k * 2][y][x][v] - looks[g][y][x][v];
								difference += d * d;
							}
					difference /= LOOK_W * LOOK_H;
					likeness[g * kinds + k] = rules->weight[k] * (expf(-difference / LOOK_SCALE) + 1e-4f);
				}

			// The map's edge binds the columns beside it, where a column can follow it (not where
			// a tile there never has a neighbour on that side in the map, or no column of tiles
			// could stand beside the edge's run).
			for (int r = 0; r < rows; ++r)
			{
				left_edge[r] = grid[r * m->width];
				right_edge[r] = grid[r * m->width + m->width - 1];
			}
			const int unbound = wfc_fit_edge(rules, left_edge, rows, false) + wfc_fit_edge(rules, right_edge, rows, true);
			const Uint32 seed = (Uint32)(hash ^ (hash >> 32));
			edge_slope(grid, m->width, rows, (const float(*)[4])colour, true, slope);
			edge_slope(grid, m->width, rows, (const float(*)[4])colour, false, slope + rows);
			const SideGuide guide = { rules, grid, m->width, rows, likeness, { slope, slope + rows }, seed };
			const int failed = make_side(&guide, left_edge, true, seed, sides->left) +
			                   make_side(&guide, right_edge, false, seed ^ 0x9e3779b9u, sides->right);
			printf("background %d: sides generated in %.0f ms (%d of %d bands mirrored, %d rows apart from the edge)\n",
			       set, (SDL_GetTicksNS() - start) / 1e6, failed, 2 * ((rows + SIDE_BAND_ROWS - 1) / SIDE_BAND_ROWS), unbound);
			save_sides(hash, rows, sides);
		}
		close_edges(set, m, grid, rows, sides);
	}
	free(grid);
	free(left_edge);
	free(right_edge);
	free(rules);
	free(likeness);
	free(looks);
	free(colour);
	free(slope);
}

static const MapSides *sides_for(int set, const MapSet *m)
{
	MapSides *sides = &map_sides[set - 1];
	if (sides->made_for != b3d_map_generation + 1)
	{
		sides->made_for = b3d_map_generation + 1;
		make_sides(set, m, sides);
	}
	return sides;
}

void b3d_prepare_sides(void)
{
	for (int set = 1; set <= B3D_SETS; ++set)
	{
		const MapSet m = map_set(set);
		sides_for(set, &m);
	}
}

// The tile kind at a map row and column (columns beyond the map: the generated sides, further
// out the map mirrored), as collect_row places them.
static int map_kind_at(int set, const MapSet *m, int map_row, int c, bool *flipped)
{
	const MapSides *sides = sides_for(set, m);
	int kind = SIDE_MIRROR;
	if (map_row < SIDE_MAX_ROWS)
	{
		if (c < 0 && c >= -SIDE_COLUMNS)
			kind = sides->left[map_row][SIDE_COLUMNS + c];
		else if (c >= m->width && c < m->width + SIDE_COLUMNS)
			kind = sides->right[map_row][c - m->width];
		else if ((c == 0 || c == m->width - 1) && sides->outer[c > 0][map_row] != SIDE_OWN)
			kind = sides->outer[c > 0][map_row];
	}
	*flipped = kind < SIDE_MIRROR;
	if (kind != SIDE_MIRROR)
		return *flipped ? SIDE_TURNED(kind) : kind;
	// The map, continuing mirrored beyond its sides.
	const int period = floor_div(c, m->width);
	*flipped = (period & 1) != 0;
	int column = c - period * m->width;
	if (*flipped)
		column = m->width - 1 - column;
	return tile_kind(m, m->map[map_row * m->width + column]);
}

static int collect_row(const L3DBackground *b, const MapSet *m, bool fill_empty, Uint8 **row_entry, int row,
                       int first_tile, int last_tile, B3DTile *tiles, int count, int capacity)
{
	const intptr_t entry = ((intptr_t)row_entry - (intptr_t)m->map) / (intptr_t)sizeof(Uint8 *);
	if (entry < 0 || entry >= (intptr_t)m->width * m->rows)
		return count;  // past either end of the map

	const int map_row = (int)(entry / m->width);
	const int first_column = (int)(entry % m->width);

	for (int t = first_tile; t <= last_tile && count < capacity; ++t)
	{
		const int c = first_column + t;

		bool flipped;
		const int kind = map_kind_at(b->set, m, map_row, c, &flipped);

		int cell;
		if (kind < m->tile_count)
			cell = (b->set - 1) * B3D_TILES_PER_SET + kind;
		else if (fill_empty)
			cell = B3D_BLANK_CELL;
		else
			continue;

		B3DTile *tile = &tiles[count++];
		tile->cell = (Uint16)cell;
		tile->flipped = flipped;
		tile->map_row = map_row;
		tile->map_column = c;
		tile->x = (float)(b->x + t * B3D_TILE_W);
		tile->z = (float)(b->top_y + row * B3D_TILE_H);
		const int beyond = c < 0 ? -c : c >= m->width ? c - m->width + 1 : 0;
		tile->fade = c < 0 ? -1 : c >= m->width ? 1 : 0;
		tile->brightness = beyond > 1 ? powf(B3D_BEYOND_FADE, (float)(beyond - 1)) : 1.0f;
	}
	return count;
}

int b3d_collect_tiles(const L3DBackground *b, bool fill_empty, float x0, float z0, float x1, float z1,
                      B3DTile *tiles, int capacity)
{
	if (b->set < 1 || b->set > B3D_SETS)
		return 0;
	const MapSet m = map_set(b->set);

	// Rows and tiles relative to the topmost drawn row and its first tile.
	const int first_row = (int)floorf((z0 - b->top_y) / B3D_TILE_H);
	const int last_row = (int)floorf((z1 - b->top_y) / B3D_TILE_H);
	const int first_tile = (int)floorf((x0 - b->x) / B3D_TILE_W);
	const int last_tile = (int)floorf((x1 - b->x) / B3D_TILE_W);

	int count = 0;

	// The drawn rows and those below them follow each other in the map.
	for (int row = SDL_max(first_row, 0); row <= last_row; ++row)
		count = collect_row(b, &m, fill_empty, b->top_row + row * m.width, row, first_tile, last_tile, tiles, count, capacity);

	// Rows above are the ones the map will scroll to.
	const ptrdiff_t column_offset = b->top_row - b->position;
	Uint8 **position = b->position;
	for (int row = -1; row >= first_row; --row)
	{
		position = row_above(b, position, m.width);
		count = collect_row(b, &m, fill_empty, position + column_offset, row, first_tile, last_tile, tiles, count, capacity);
	}
	return count;
}

// Stars are drawn on rows above this one only.
#define STAR_ROWS 177
#define STAR_RING 65536

static int add_star_pixel(float x, float z, Uint8 color, Uint32 id, bool everywhere, B3DStar *stars, int count, int capacity)
{
	const bool in_field = x >= l3d_field_x() && x < l3d_field_x() + l3d_field_w() && z >= 0 && z < L3D_PLAYFIELD_H;
	if ((in_field && !everywhere) || count == capacity)
		return count;
	stars[count].x = x;
	stars[count].z = z;
	stars[count].color = color;
	stars[count].id = id;
	return count + 1;
}

int b3d_collect_stars(const L3DFrame *frame, float x0, float z0, float x1, float z1, bool everywhere,
                      B3DStar *stars, int capacity)
{
	int count = 0;
	const int first_copy = (int)floorf((x0 - 1) / L3D_WIDTH), last_copy = (int)floorf((x1 + 1) / L3D_WIDTH);

	for (int s = 0; s < frame->star_count; ++s)
	{
		const L3DStar *star = &frame->stars[s];
		// The star, and where it was a whole ring ago and before: further up the screen.
		Sint32 position = star->position;
		for (int lap = 0; lap < 16; ++lap, position -= STAR_RING)
		{
			const int row = floor_div(position, L3D_WIDTH), column = position - row * L3D_WIDTH;
			if (row + 1 < z0)
				break;
			if (row >= STAR_ROWS || row - 1 > z1)
				continue;

			for (int copy = first_copy; copy <= last_copy; ++copy)
			{
				const float x = (float)(column + copy * L3D_WIDTH), z = (float)row;
				if (x + 1 < x0 || x - 1 > x1)
					continue;
				const Uint32 id = (((Uint32)s * 16 + (Uint32)lap) * 64 + (Uint32)(copy & 63)) * 8;
				count = add_star_pixel(x, z, star->color, id, everywhere, stars, count, capacity);
				if (star->bright)
				{
					const Uint8 dim = star->color - 4;
					count = add_star_pixel(x - 1, z, dim, id + 1, everywhere, stars, count, capacity);
					count = add_star_pixel(x + 1, z, dim, id + 2, everywhere, stars, count, capacity);
					count = add_star_pixel(x, z - 1, dim, id + 3, everywhere, stars, count, capacity);
					count = add_star_pixel(x, z + 1, dim, id + 4, everywhere, stars, count, capacity);
				}
			}
		}
	}
	return count;
}

/* --- Filtered backgrounds ------------------------------------------------------------------- */

bool b3d_clouds = false;

bool b3d_terrain_ground = false;
bool b3d_solids = false;

// Whether a filter keeps a background from being terrain: lava's and water's waver do; the ice filter only recolours
// it, which terrain's textures take on (remap_colors: ICE EXIT's crystals).
bool b3d_filtered(const L3DBackground *b)
{
	for (int e = 0; e < b->effect_count; ++e)
		if (b->effects[e] != L3D_EFFECT_ICE)
			return true;
	return false;
}

bool b3d_solid_background(const L3DFrame *frame, const L3DBackground *b)
{
	(void)frame;
	return b3d_solids && b->set > 1 && !b3d_filtered(b) && b3d_terrain(b->set) != NULL;
}

// Whether a background's map shows nothing anywhere (no tile, or only tiles of colour 0, which the
// game leaves see-through): drawn, blended or not, it leaves the screen as it was.
bool b3d_map_empty(int set)
{
	static unsigned int made_for[B3D_SETS];  // b3d_map_generation + 1
	static bool empty[B3D_SETS];
	if (set < 1 || set > B3D_SETS)
		return false;
	if (made_for[set - 1] != b3d_map_generation + 1)
	{
		made_for[set - 1] = b3d_map_generation + 1;
		const MapSet m = map_set(set);
		Sint8 clear[B3D_TILES_PER_SET];  // per tile: -1 not looked at yet, 0 has pixels, 1 all colour 0
		SDL_memset(clear, -1, sizeof(clear));
		bool none = true;
		for (int i = 0; i < m.rows * m.width && none; ++i)
		{
			const int kind = tile_kind(&m, m.map[i]);
			if (kind >= m.tile_count)
				continue;
			if (clear[kind] < 0)
			{
				const Uint8 *pixels = m.first_tile + kind * m.tile_stride;
				clear[kind] = 1;
				for (int p = 0; p < B3D_TILE_W * B3D_TILE_H; ++p)
					if (pixels[p] != 0)
					{
						clear[kind] = 0;
						break;
					}
			}
			none = clear[kind] == 1;
		}
		empty[set - 1] = none;
	}
	return empty[set - 1];
}

void b3d_composed_backgrounds(const L3DFrame *frame, bool composed[L3D_MAX_BACKGROUNDS])
{
	// Over a ground of terrain nothing is composed: the backgrounds over it are their tiles.
	if (b3d_terrain_ground)
	{
		for (int i = 0; i < frame->background_count; ++i)
			composed[i] = false;
		return;
	}
	int last = -1;
	bool shows = false;  // whether a map up to here shows anything
	for (int i = 0; i < frame->background_count; ++i)
	{
		const L3DBackground *b = &frame->backgrounds[i];
		shows |= !b3d_map_empty(b->set);
		// A blended background of clouds isn't blended in the 3D view (its clouds are the canvas),
		// nor one that is a solid, nor an empty one (episode 6's GRAVITRON: composed, its space
		// would hide the deep stars).
		const bool blended = b->blend && !(b3d_clouds && b3d_set_has_clouds(b->set)) && !b3d_solid_background(frame, b) &&
		                     !b3d_map_empty(b->set);
		// (A filter over nothing but stars changes nothing: DREAD-NOT, whose deep space was a black sheet.)
		if ((b->effect_count > 0 && (shows || !frame->space)) || blended)
			last = i;
	}
	for (int i = 0; i < frame->background_count; ++i)
		composed[i] = i <= last;
}

// Pixels of a tile in the game's tile data (NULL for the blank cell).
static const Uint8 *cell_pixels(int cell)
{
	if (cell < 0 || cell >= B3D_CELLS)
		return NULL;
	const MapSet m = map_set(cell / B3D_TILES_PER_SET + 1);
	const int k = cell % B3D_TILES_PER_SET;
	return k < m.tile_count ? m.first_tile + k * m.tile_stride : NULL;
}

// The waver of lava_filter and water_filter for a pixel of the game's screen: both step through
// the screen in groups of 8 pixels with a counter w = 320 * row + last column of the group.
static int filter_counter(int x, int z)
{
	return 320 * z + (x | 7);
}

// lava_filter: brightness averaged with the pixels above and below (the one below already
// filtered), all shifted right by a waver, in the lava's hue. The game reads the pixel above from
// the previous frame's screen; the unfiltered pixel stands in for it.
static void filter_lava(Uint8 *dst, const Uint8 *src, int x0, int z0, int w, int h)
{
	for (int y = h - 1; y >= 0; --y)
		for (int x = 0; x < w; ++x)
		{
			const int waver = abs(((filter_counter(x0 + x, z0 + y) >> 9) & 0x0f) - 8) - 1;
			const int xw = SDL_clamp(x + waver, 0, w - 1);
			const Uint8 here = src[y * w + xw] & 0x0f;
			const Uint8 below = y + 1 < h ? dst[(y + 1) * w + xw] & 0x0f : here;
			const Uint8 above = y > 0 ? src[(y - 1) * w + xw] & 0x0f : here;
			dst[y * w + x] = (Uint8)(((here * 2 + below + above) / 4) | 0x70);
		}
}

// water_filter: pixels of the water's hues take its hue, with their brightness averaged with the
// (filtered, wavered) pixel below.
static void filter_water(Uint8 *dst, const Uint8 *src, int x0, int z0, int w, int h, Uint8 hue)
{
	for (int y = h - 1; y >= 0; --y)
		for (int x = 0; x < w; ++x)
		{
			const Uint8 s = src[y * w + x];
			if ((s & 0x30) == 0)
			{
				dst[y * w + x] = s;
				continue;
			}
			const int waver = abs(((filter_counter(x0 + x, z0 + y) >> 10) & 0x07) - 4) - 1;
			const int xw = SDL_clamp(x + waver, 0, w - 1);
			const Uint8 below = y + 1 < h ? dst[(y + 1) * w + xw] : s;
			dst[y * w + x] = (Uint8)((((s & 0x0f) + (below & 0x0f)) / 2) | hue);
		}
}

void b3d_compose(const L3DFrame *frame, const bool composed[L3D_MAX_BACKGROUNDS], int x0, int z0, int w, int h,
                 Uint8 *index, Uint8 *owner, Uint8 *const images[L3D_MAX_BACKGROUNDS],
                 Uint8 *const shades[L3D_MAX_BACKGROUNDS])
{
	const size_t pixels = (size_t)w * h;
	memset(index, 0, pixels);
	memset(owner, 0xff, pixels);

	static B3DTile tiles[4096];
	static B3DStar stars[4096];
	static Uint8 *before = NULL;  // the composite before a filter
	static size_t before_size = 0;
	if (before_size < pixels)
	{
		free(before);
		before = malloc(pixels);
		before_size = before != NULL ? pixels : 0;
		if (before == NULL)
			return;
	}

	for (int i = 0; i < frame->background_count; ++i)
	{
		const L3DBackground *b = &frame->backgrounds[i];
		if (composed[i])
		{
			Uint8 *image = images[i], *shade = shades[i];
			memset(image, 0, pixels);
			memset(shade, 255, pixels);

			// Background 1 clears the screen first: every pixel is its.
			if (b->set == 1)
				memset(owner, i, pixels);

			const int count = b3d_collect_tiles(b, false, (float)x0, (float)z0, (float)(x0 + w - 1),
			                                    (float)(z0 + h - 1), tiles, (int)COUNTOF(tiles));
			for (int t = 0; t < count; ++t)
			{
				const B3DTile *tile = &tiles[t];
				const Uint8 *data = cell_pixels(tile->cell);
				if (data == NULL)
					continue;
				const int tx0 = (int)tile->x - x0, ty0 = (int)tile->z - z0;
				for (int ty = SDL_max(0, -ty0); ty < B3D_TILE_H && ty0 + ty < h; ++ty)
					for (int tx = SDL_max(0, -tx0); tx < B3D_TILE_W && tx0 + tx < w; ++tx)
					{
						const Uint8 value = data[ty * B3D_TILE_W + (tile->flipped ? B3D_TILE_W - 1 - tx : tx)];
						if (value == 0)
							continue;
						const size_t p = (size_t)(ty0 + ty) * w + tx0 + tx;
						index[p] = b->blend ? (Uint8)((value & 0xf0) | (((index[p] & 0x0f) + (value & 0x0f)) / 2)) : value;
						image[p] = index[p];
						owner[p] = (Uint8)i;
						// Darkening beyond the map, across the tile towards the side away from it.
						float s = tile->brightness;
						if (tile->fade != 0)
						{
							const float across = ((tile->fade > 0 ? tx : B3D_TILE_W - 1 - tx) + 0.5f) / B3D_TILE_W;
							s *= 1.0f + (B3D_BEYOND_FADE - 1.0f) * across;
						}
						shade[p] = (Uint8)(255.0f * s);
					}
			}

			// The starfield is drawn into background 1's black.
			if (b->set == 1 && frame->star_count > 0 && frame->star_layer == b->layer)
			{
				const int star_count = b3d_collect_stars(frame, (float)x0, (float)z0, (float)(x0 + w - 1),
				                                         (float)(z0 + h - 1), false, stars, (int)COUNTOF(stars));
				for (int s = 0; s < star_count; ++s)
				{
					const int x = (int)stars[s].x - x0, y = (int)stars[s].z - z0;
					if (x >= 0 && x < w && y >= 0 && y < h && index[(size_t)y * w + x] == 0)
						index[(size_t)y * w + x] = image[(size_t)y * w + x] = stars[s].color;
				}
			}
		}

		// Filters applied between this background and the next: the first entries of this
		// background's list that the next one doesn't have.
		const int later = i + 1 < frame->background_count ? frame->backgrounds[i + 1].effect_count : 0;
		for (int e = 0; e < b->effect_count - later; ++e)
		{
			memcpy(before, index, pixels);
			switch (b->effects[e])
			{
			case L3D_EFFECT_LAVA:
				filter_lava(index, before, x0, z0, w, h);
				break;
			case L3D_EFFECT_WATER:
				filter_water(index, before, x0, z0, w, h, b->effect_params[e]);
				break;
			case L3D_EFFECT_ICE:
				// iced_blur_filter also averages with the previous frame; that blur is left out.
				for (size_t p = 0; p < pixels; ++p)
					index[p] = 0x80 | (index[p] & 0x0f);
				break;
			}
		}
	}
}

static char tileset_letter;
static Uint16 tile_shapes[B3D_SETS][128];

// Episode 7's stone arches (OASIS, DESERT; tools/gbc/episode.py's decor): the maps paint the arch's feet under the
// enemies that are its top, as DESERTRUN's do, but their models are the whole arch: the 3D view's map has sand
// there, or each leg showed twice.
#define ARCH_TILESET ')'
#define ARCH_SAND 1
#define ARCH_COLUMNS 7

static void clear_arch_feet(void)
{
	static const Uint8 feet[] = { 27, 28, 29, 30, 9, 10, 37, 38, 39, 40, 19, 20 };
	const MapSet m = map_set(1);
	Uint8 *sand = NULL;
	for (int k = 0; k < m.tile_count && sand == NULL; ++k)
		if (tile_shapes[0][k] == ARCH_SAND)
			sand = megaData1.shapes[k].sh;
	if (sand == NULL)
		return;
	for (int i = 0; i < (m.rows - 1) * m.width; ++i)
	{
		const int top = tile_kind(&m, m.map[i]), low = tile_kind(&m, m.map[i + m.width]);
		if (top == m.tile_count || low == m.tile_count || tile_shapes[0][top] != 27 || tile_shapes[0][low] != 37)
			continue;
		for (int c = i % m.width; c < SDL_min(m.width, i % m.width + ARCH_COLUMNS); ++c)
			for (int r = 0; r < 2; ++r)
			{
				Uint8 **cell = &m.map[(i / m.width + r) * m.width + c];
				const int kind = tile_kind(&m, *cell);
				for (size_t f = 0; f < COUNTOF(feet) && kind < m.tile_count; ++f)
					if (tile_shapes[0][kind] == feet[f])
					{
						*cell = sand;
						break;
					}
			}
	}
}

Uint8 **b3d_map_entry(int set, Uint8 **entry)
{
	return set == 1 ? &ground_map[0][0] + (entry - &megaData1.mainmap[0][0]) : entry;
}

void b3d_note_tileset(char letter, const Uint16 shape_numbers[3][128])
{
	tileset_letter = letter;
	memcpy(tile_shapes, shape_numbers, sizeof(tile_shapes));
	memcpy(ground_map, megaData1.mainmap, sizeof(ground_map));
	if (episodeNum == EPISODE_GBC && letter == ARCH_TILESET)
		clear_arch_feet();
}

/*
 * HD tiles (tools/tiles_hd.py, data/hd/tiles/<tileset>.hdt): the tileset's tiles upscaled in
 * context and kept in the levels' palette, by shape number, loaded for the tileset of the maps.
 * TYR3D_HD_TILES=0: none.
 */
static struct
{
	char tileset;   // the tileset they are of (0: none looked for yet)
	int scale;      // times the original's size (1: none)
	int count;
	Uint16 *shapes;  // ascending
	Uint8 *pixels;   // count tiles of scale² · B3D_TILE_W · B3D_TILE_H palette indices
} hd_tiles;

static void load_hd_tiles(void)
{
	if (hd_tiles.tileset == tileset_letter)
		return;
	free(hd_tiles.shapes);
	free(hd_tiles.pixels);
	memset(&hd_tiles, 0, sizeof(hd_tiles));
	hd_tiles.tileset = tileset_letter;
	hd_tiles.scale = 1;
	const char *off = SDL_getenv("TYR3D_HD_TILES");
	if (tileset_letter == 0 || (off != NULL && SDL_atoi(off) == 0))
		return;

	const unsigned char letter = (unsigned char)SDL_tolower((unsigned char)tileset_letter);
	char name[8], dir[1024], path[1200];
	if (SDL_isalnum(letter))
		snprintf(name, sizeof(name), "%c", letter);
	else
		snprintf(name, sizeof(name), "x%02x", letter);
	snprintf(path, sizeof(path), "%s/tiles/%s.hdt", tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir,
	         sizeof(dir)), name);
	FILE *f = fopen(path, "rb");
	if (f == NULL)
		return;
	Uint8 header[14];
	Uint8 *packed = NULL, *data = NULL;
	long packed_size = 0;
	bool ok = fread(header, 1, sizeof(header), f) == sizeof(header) && memcmp(header, "TYHT", 4) == 0;
	const int version = header[4] | header[5] << 8, scale = header[6] | header[7] << 8;
	const int tw = header[8] | header[9] << 8, th = header[10] | header[11] << 8, count = header[12] | header[13] << 8;
	ok = ok && version == 1 && scale >= 2 && scale <= 8 && tw == B3D_TILE_W && th == B3D_TILE_H && count > 0;
	if (ok && fseek(f, 0, SEEK_END) == 0 && (packed_size = ftell(f) - (long)sizeof(header)) > 0 &&
	    fseek(f, (long)sizeof(header), SEEK_SET) == 0)
	{
		packed = malloc((size_t)packed_size);
		ok = packed != NULL && fread(packed, 1, (size_t)packed_size, f) == (size_t)packed_size;
	}
	else
		ok = false;
	fclose(f);
	const size_t tile_bytes = (size_t)scale * scale * B3D_TILE_W * B3D_TILE_H;
	uLongf size = (uLongf)(count * (2 + tile_bytes));
	if (ok)
	{
		data = malloc(size);
		ok = data != NULL && uncompress(data, &size, packed, (uLong)packed_size) == Z_OK &&
		     size == (uLongf)(count * (2 + tile_bytes));
	}
	free(packed);
	if (ok)
	{
		hd_tiles.shapes = malloc(count * sizeof(Uint16));
		hd_tiles.pixels = malloc(count * tile_bytes);
		ok = hd_tiles.shapes != NULL && hd_tiles.pixels != NULL;
	}
	if (!ok)
	{
		fprintf(stderr, "warning: HD tiles: can't read %s\n", path);
		free(data);
		free(hd_tiles.shapes);
		free(hd_tiles.pixels);
		hd_tiles.shapes = NULL;
		hd_tiles.pixels = NULL;
		return;
	}
	for (int k = 0; k < count; ++k)
	{
		const Uint8 *entry = data + k * (2 + tile_bytes);
		hd_tiles.shapes[k] = (Uint16)(entry[0] | entry[1] << 8);
		memcpy(hd_tiles.pixels + k * tile_bytes, entry + 2, tile_bytes);
	}
	free(data);
	hd_tiles.count = count;
	hd_tiles.scale = scale;
	printf("tiles: %d HD tiles (%dx) from %s\n", count, scale, path);
}

int b3d_hd_scale(void)
{
	load_hd_tiles();
	return hd_tiles.scale;
}

// A tile's HD pixels, or NULL if it has none.
static const Uint8 *hd_tile(int set, int kind)
{
	const Uint16 shape = tile_shapes[set - 1][kind];
	int lo = 0, hi = hd_tiles.count - 1;
	while (lo <= hi)
	{
		const int mid = (lo + hi) / 2;
		if (hd_tiles.shapes[mid] == shape)
			return hd_tiles.pixels + (size_t)mid * hd_tiles.scale * hd_tiles.scale * B3D_TILE_W * B3D_TILE_H;
		if (hd_tiles.shapes[mid] < shape)
			lo = mid + 1;
		else
			hi = mid - 1;
	}
	return NULL;
}

// Scale2x of palette indices (each pixel becomes four, diagonal edges rounded, colours kept).
static void scale2x_indices(const Uint8 *src, int w, int h, Uint8 *dst)
{
	for (int y = 0; y < h; ++y)
		for (int x = 0; x < w; ++x)
		{
			const Uint8 p = src[y * w + x];
			const Uint8 a = y > 0 ? src[(y - 1) * w + x] : p, b = x < w - 1 ? src[y * w + x + 1] : p;
			const Uint8 c = x > 0 ? src[y * w + x - 1] : p, d = y < h - 1 ? src[(y + 1) * w + x] : p;
			Uint8 *out = dst + (2 * y) * (2 * w) + 2 * x;
			out[0] = c == a && c != d && a != b ? a : p;
			out[1] = a == b && a != c && b != d ? b : p;
			out[2 * w] = d == c && d != b && c != a ? c : p;
			out[2 * w + 1] = b == d && b != a && d != c ? d : p;
		}
}

// A tile without HD pixels enlarged to the HD scale: Scale2x as often as it doubles, the rest
// (an odd scale) by repeating pixels.
static void enlarge_tile(const Uint8 *tile, int scale, Uint8 *out)
{
	static Uint8 a[B3D_TILE_W * B3D_TILE_H * 64], b[B3D_TILE_W * B3D_TILE_H * 64];
	int w = B3D_TILE_W, h = B3D_TILE_H, k = 1;
	memcpy(a, tile, (size_t)w * h);
	while (k * 2 <= scale && scale % (k * 2) == 0 && k * 2 <= 8)
	{
		scale2x_indices(a, w, h, b);
		w *= 2;
		h *= 2;
		k *= 2;
		memcpy(a, b, (size_t)w * h);
	}
	const int rest = scale / k;
	for (int y = 0; y < h * rest; ++y)
		for (int x = 0; x < w * rest; ++x)
			out[y * w * rest + x] = a[(y / rest) * w + x / rest];
}

void b3d_build_atlas_hd(Uint8 *indices, Uint8 *opaque, Uint8 *ground)
{
	const int s = b3d_hd_scale(), w = B3D_ATLAS_W * s, h = B3D_ATLAS_H * s, tw = B3D_TILE_W * s, th = B3D_TILE_H * s;
	memset(indices, 0, (size_t)w * h);
	memset(opaque, 0, (size_t)w * h);
	memset(ground, 0, (size_t)w * h);

	int bx, by;
	b3d_cell_origin(B3D_BLANK_CELL, &bx, &by);
	for (int y = -s; y < th + s; ++y)
		memset(ground + (by * s + y) * w + bx * s - s, 1, (size_t)B3D_CELL_W * s);

	for (int set = 1; set <= B3D_SETS; ++set)
	{
		const MapSet m = map_set(set);
		for (int k = 0; k < m.tile_count; ++k)
		{
			const Uint8 *tile = m.first_tile + k * m.tile_stride;
			const Uint8 *hd = hd_tile(set, k);
			static Uint8 enlarged[B3D_TILE_W * B3D_TILE_H * 64], masked[B3D_TILE_W * B3D_TILE_H * 64];
			if (hd == NULL && s <= 8)
			{
				enlarge_tile(tile, s, enlarged);
				hd = enlarged;
			}
			else if (hd != NULL && s <= 8 && memchr(tile, 0, B3D_TILE_W * B3D_TILE_H) != NULL)
			{
				// Colour 0 (clear) of a tile whose HD pixels lost much of it: the maps it was upscaled
				// from had background 1's colour 0 opaque black (b3d_export_maps), which then showed as
				// black rectangles over the planets and nebulae behind (5:16 STATION, 4:20 EYESPY). Clear
				// where the tile enlarged (Scale2x, rounded) is, if over a quarter of that is opaque.
				enlarge_tile(tile, s, enlarged);
				int clear = 0, lost = 0;
				for (int i = 0; i < tw * th; ++i)
					if (enlarged[i] == 0)
					{
						++clear;
						lost += hd[i] != 0;
					}
				if (lost * 4 > clear)
				{
					for (int i = 0; i < tw * th; ++i)
						masked[i] = enlarged[i] == 0 ? 0 : hd[i];
					hd = masked;
				}
			}
			int ox, oy;
			b3d_cell_origin((set - 1) * B3D_TILES_PER_SET + k, &ox, &oy);
			// The tile (its HD pixels, or its own enlarged) and a border repeating its edge.
			for (int y = -s; y < th + s; ++y)
				for (int x = -s; x < tw + s; ++x)
				{
					const int cy = SDL_clamp(y, 0, th - 1), cx = SDL_clamp(x, 0, tw - 1);
					const Uint8 index = hd != NULL ? hd[cy * tw + cx] : tile[(cy / s) * B3D_TILE_W + cx / s];
					const int i = (oy * s + y) * w + ox * s + x;
					indices[i] = index;
					opaque[i] = index != 0;
					ground[i] = set == 1;
				}
		}
	}
}

#define EXPORT_PART_ROWS 72

Uint64 b3d_map_hash(int set)
{
	// The map named by its tiles' shape numbers.
	const MapSet m = map_set(set);
	Uint64 hash = 14695981039346656037ull;
	hash = (hash ^ (Uint64)(unsigned char)tileset_letter) * 1099511628211ull;
	for (int i = 0; i < m.rows * m.width; ++i)
	{
		const int kind = tile_kind(&m, m.map[i]);
		const int shape = kind < m.tile_count ? tile_shapes[set - 1][kind] : 0;
		hash = (hash ^ (Uint64)shape) * 1099511628211ull;
	}
	return hash;
}

void b3d_export_maps(const char *dir)
{
	SDL_CreateDirectory(dir);
	const SDL_Color *palette = palettes[pcxpal[3 - 1]];  // the levels' palette
	for (int set = 1; set <= B3D_SETS; ++set)
	{
		const MapSet m = map_set(set);

		const Uint64 hash = b3d_map_hash(set);
		char path[1024];
		snprintf(path, sizeof(path), "%s/map_%016llx.json", dir, (unsigned long long)hash);
		FILE *probe = fopen(path, "r");
		if (probe != NULL)
		{
			fclose(probe);
			printf("background %d: map already exported to %s\n", set, path);  // (tools find a level's maps)
			continue;
		}

		// The map with the generated columns beside it (terrain covers them too).
		const int columns = m.width + 2 * SIDE_COLUMNS;
		const int width = columns * B3D_TILE_W;
		static Uint8 rgba[EXPORT_PART_ROWS * B3D_TILE_H * (15 + 2 * SIDE_COLUMNS) * B3D_TILE_W * 4];
		const int parts = (m.rows + EXPORT_PART_ROWS - 1) / EXPORT_PART_ROWS;
		for (int part = 0; part < parts; ++part)
		{
			const int first = part * EXPORT_PART_ROWS, rows = SDL_min(EXPORT_PART_ROWS, m.rows - first);
			memset(rgba, 0, sizeof(rgba));
			for (int r = 0; r < rows; ++r)
				for (int c = -SIDE_COLUMNS; c < m.width + SIDE_COLUMNS; ++c)
				{
					bool flipped;
					const int kind = map_kind_at(set, &m, first + r, c, &flipped);
					if (kind >= m.tile_count)
						continue;
					const Uint8 *data = m.first_tile + kind * m.tile_stride;
					for (int y = 0; y < B3D_TILE_H; ++y)
						for (int x = 0; x < B3D_TILE_W; ++x)
						{
							const Uint8 index = data[y * B3D_TILE_W + (flipped ? B3D_TILE_W - 1 - x : x)];
							Uint8 *out = &rgba[((r * B3D_TILE_H + y) * width + (c + SIDE_COLUMNS) * B3D_TILE_W + x) * 4];
							out[0] = palette[index].r;
							out[1] = palette[index].g;
							out[2] = palette[index].b;
							out[3] = index != 0 || set == 1 ? 255 : 0;  // colour 0 of backgrounds 2 and 3 is clear
						}
				}
			char image[1024];
			snprintf(image, sizeof(image), "%s/map_%016llx_%d.png", dir, (unsigned long long)hash, part + 1);
			btbh_gpu_write_png_rgba8(image, width, rows * B3D_TILE_H, rgba);
		}

		FILE *json = fopen(path, "w");
		if (json == NULL)
			continue;
		fprintf(json, "{\"background\": %d, \"tileset\": \"%c\", \"level\": \"%s\", \"columns\": %d, \"side_columns\": %d, "
		        "\"rows\": %d, \"tile\": [%d, %d],\n",
		        set, SDL_tolower((unsigned char)tileset_letter), levelName, m.width, SIDE_COLUMNS, m.rows, B3D_TILE_W, B3D_TILE_H);
		fprintf(json, " \"parts\": [");
		for (int part = 0; part < parts; ++part)
			fprintf(json, "%s{\"file\": \"map_%016llx_%d.png\", \"first_row\": %d}", part ? ", " : "",
			        (unsigned long long)hash, part + 1, part * EXPORT_PART_ROWS);
		fprintf(json, "],\n \"shapes\": [");
		for (int r = 0; r < m.rows; ++r)
		{
			fprintf(json, "%s\n  [", r ? "," : "");
			for (int c = 0; c < m.width; ++c)
			{
				const int kind = tile_kind(&m, m.map[r * m.width + c]);
				fprintf(json, "%s%d", c ? "," : "", kind < m.tile_count ? tile_shapes[set - 1][kind] : 0);
			}
			fprintf(json, "]");
		}
		fprintf(json, "\n]}\n");
		fclose(json);
		printf("background %d: map written to %s\n", set, path);
	}
}

/*
 * Clouds. Tiles of backgrounds 2 and 3 that are light, soft colours with no dark outline (clouds,
 * mist) are shown as soft clouds above the ground instead of flat tiles (the renderer's cloud
 * canvas); the game blends background 2's clouds with what is below, the 3D view doesn't.
 */
static struct
{
	unsigned int made_for;  // b3d_map_generation + 1, or 0
	bool cloud[B3D_TILES_PER_SET];
} clouds[B3D_SETS];

static float saturation(const Uint8 c[3])
{
	const int hi = SDL_max(c[0], SDL_max(c[1], c[2])), lo = SDL_min(c[0], SDL_min(c[1], c[2]));
	return hi > 0 ? (float)(hi - lo) / hi : 0.0f;
}

static bool classify_cloud(const Uint8 *data)
{
	int opaque = 0, light = 0, dark = 0;
	float sat = 0;
	for (int p = 0; p < B3D_TILE_W * B3D_TILE_H; ++p)
	{
		if (data[p] == 0)
			continue;
		const Uint8 *c = (const Uint8 *)&rgb_palette[data[p]];
		const float lum = (0.299f * c[0] + 0.587f * c[1] + 0.114f * c[2]) / 255.0f;
		++opaque;
		light += lum > 0.5f;
		dark += lum < 0.12f;
		sat += saturation(c);
	}
	// Enough of the tile, mostly light, hardly any outline, soft colours.
	return opaque >= 40 && light * 10 >= opaque * 7 && dark * 25 <= opaque && sat / opaque < 0.45f;
}

bool b3d_map_opaque(int set)
{
	Uint8 hue;
	int brightness;
	return b3d_tint_overlay(set, &hue, &brightness);
}

bool b3d_tint_overlay(int set, Uint8 *hue, int *brightness)
{
	static unsigned int generation[B3D_SETS + 1];
	static bool overlay[B3D_SETS + 1];
	static Uint8 hues[B3D_SETS + 1];
	static int brightnesses[B3D_SETS + 1];
	if (set < 1 || set > B3D_SETS)
		return false;
	if (generation[set] != b3d_map_generation + 1)
	{
		generation[set] = b3d_map_generation + 1;
		const MapSet m = map_set(set);
		Uint32 hue_count[16] = { 0 };
		Uint64 sum = 0, pixels = 0;
		bool opaque = m.width * m.rows > 0;
		for (int i = 0; i < m.width * m.rows && opaque; ++i)
		{
			const Uint8 *data = m.map[i];
			const ptrdiff_t offset = data != NULL ? data - m.first_tile : -1;
			if (offset < 0 || offset % m.tile_stride != 0 || offset / m.tile_stride >= m.tile_count)
			{
				opaque = false;
				break;
			}
			for (int p = 0; p < B3D_TILE_W * B3D_TILE_H && opaque; ++p)
			{
				opaque = data[p] != 0;
				++hue_count[data[p] >> 4];
				sum += data[p] & 0x0f;
			}
			pixels += B3D_TILE_W * B3D_TILE_H;
		}
		overlay[set] = opaque && pixels > 0;
		hues[set] = 0;
		for (int h = 1; h < 16; ++h)
			if (hue_count[h] > hue_count[hues[set]])
				hues[set] = (Uint8)h;
		brightnesses[set] = pixels > 0 ? (int)((sum + pixels / 2) / pixels) : 0;
	}
	*hue = hues[set];
	*brightness = brightnesses[set];
	return overlay[set];
}

bool b3d_tile_is_cloud(int set, int tile)
{
	if (set < 2 || set > B3D_SETS || tile < 0 || tile >= B3D_TILES_PER_SET)
		return false;
	if (clouds[set - 1].made_for != b3d_map_generation + 1)
	{
		// Tiles that clearly are clouds give the clouds' main colour ramp; tiles drawn in good part in
		// it are cloud too (the clouds' shaded parts, their edges).
		const MapSet m = map_set(set);
		int ramp_use[16] = { 0 }, ramp_total = 0;
		for (int t = 0; t < B3D_TILES_PER_SET; ++t)
		{
			const Uint8 *data = m.first_tile + t * m.tile_stride;
			clouds[set - 1].cloud[t] = t < m.tile_count && classify_cloud(data);
			if (!clouds[set - 1].cloud[t])
				continue;
			for (int p = 0; p < B3D_TILE_W * B3D_TILE_H; ++p)
				if (data[p] != 0)
				{
					++ramp_use[data[p] >> 4];
					++ramp_total;
				}
		}
		bool cloud_ramp[16];
		int main_ramp = 0;
		for (int r = 0; r < 16; ++r)
		{
			cloud_ramp[r] = ramp_total > 0 && ramp_use[r] * 33 >= ramp_total;  // 3 % of the clouds' pixels
			if (ramp_use[r] > ramp_use[main_ramp])
				main_ramp = r;
		}
		for (int t = 0; t < m.tile_count && t < B3D_TILES_PER_SET && ramp_total > 0; ++t)
		{
			if (clouds[set - 1].cloud[t])
				continue;
			const Uint8 *data = m.first_tile + t * m.tile_stride;
			int opaque = 0, in_ramps = 0, in_main = 0;
			for (int p = 0; p < B3D_TILE_W * B3D_TILE_H; ++p)
				if (data[p] != 0)
				{
					++opaque;
					in_ramps += cloud_ramp[data[p] >> 4];
					in_main += data[p] >> 4 == main_ramp;
				}
			// The clouds' shaded parts and edges mix in darker ramps (water, shadow): enough of the
			// clouds' main ramp makes a cloud.
			(void)in_ramps;
			clouds[set - 1].cloud[t] = opaque > 0 && in_main * 20 >= opaque * 7;
		}
		clouds[set - 1].made_for = b3d_map_generation + 1;
		if (SDL_getenv("TYR3D_LOG_CLOUDS") != NULL)
		{
			printf("clouds: set %d tiles", set);
			for (int t = 0; t < B3D_TILES_PER_SET; ++t)
				if (clouds[set - 1].cloud[t])
					printf(" %d", t);
			printf("\n");
		}
	}
	return clouds[set - 1].cloud[tile];
}

const Uint8 *b3d_tile_pixels(int set, int tile)
{
	return set >= 1 && set <= B3D_SETS && tile >= 0 && tile < B3D_TILES_PER_SET
		? cell_pixels((set - 1) * B3D_TILES_PER_SET + tile) : NULL;
}

bool b3d_set_has_clouds(int set)
{
	for (int t = 0; t < B3D_TILES_PER_SET; ++t)
		if (b3d_tile_is_cloud(set, t))
			return true;
	return false;
}

void b3d_cloud_mask(const L3DBackground *b, Uint8 *mask)
{
	static B3DTile tiles[512];
	const int count = b3d_collect_tiles(b, false, 0.0f, (float)-L3D_OVERSCAN, (float)(L3D_WIDTH - 1),
	                                    (float)(L3D_ROWS - L3D_OVERSCAN - 1), tiles, (int)COUNTOF(tiles));
	for (int t = 0; t < count; ++t)
	{
		const B3DTile *tile = &tiles[t];
		if (tile->cell / B3D_TILES_PER_SET + 1 != b->set || !b3d_tile_is_cloud(b->set, tile->cell % B3D_TILES_PER_SET))
			continue;
		const Uint8 *data = cell_pixels(tile->cell);
		for (int y = 0; y < B3D_TILE_H; ++y)
		{
			const int row = (int)tile->z + y + L3D_OVERSCAN;
			if (row < 0 || row >= L3D_ROWS)
				continue;
			for (int x = 0; x < B3D_TILE_W; ++x)
			{
				const int column = (int)tile->x + x;
				if (column >= 0 && column < L3D_WIDTH && data[y * B3D_TILE_W + (tile->flipped ? B3D_TILE_W - 1 - x : x)] != 0)
					mask[row * L3D_WIDTH + column] = 1;
			}
		}
	}
}

/*
 * Water (polish): tiles drawn almost only in saturated blue to cyan are water, which the renderer
 * shows as procedural water (the fork's PIXEL_WATER surface).
 */
static struct
{
	unsigned int made_for;  // b3d_map_generation + 1, or 0
	Uint8 water[B3D_TILES_PER_SET];  // WATER_* below
	bool plain;  // only its plainly blue pixels are water (terrain.cfg "plain")
} waters[B3D_SETS];

enum
{
	WATER_NONE,
	WATER_SHORE,  // some water (a shore): its plainly blue pixels are water
	WATER_TILE,   // water in good part: its cool and dark pixels are water too (crests, glare, troughs)
};

static bool water_pixel(Uint8 index)
{
	const Uint8 *c = (const Uint8 *)&rgb_palette[index];
	const int r = c[0], g = c[1], b = c[2];
	const int max = SDL_max(r, SDL_max(g, b)), min = SDL_min(r, SDL_min(g, b));
	if (max < 24 || b < r || (max - min) * 100 < max * 35)
		return false;
	const float hue = max == b ? 240.0f - 60.0f * (g - r) / (float)(max - min) : 180.0f - 60.0f * (b - r) / (float)(max - min);
	return hue >= 170.0f && hue <= 250.0f;
}

// In a water tile: whether a pixel is the water's (blues, the crests' and the sun's glare's pale
// colours, the darkest troughs) rather than land, sand or rock.
static bool water_like(Uint8 index)
{
	if (water_pixel(index))
		return true;
	// Cool colours (the crests', the glare's pale blue-greys) and the darkest troughs, all tinted
	// blue: plain greys are stone (SAVARA's grey fortresses in the sea were water).
	const Uint8 *c = (const Uint8 *)&rgb_palette[index];
	const int brightest = SDL_max(c[0], SDL_max(c[1], c[2]));
	return (c[2] >= c[0] + 6 && c[2] + 8 >= c[1]) || (brightest < 40 && c[2] > c[0]);
}

static int water_class(int set, int tile);

bool b3d_water_pixel(int set, int tile, Uint8 index)
{
	if (index == 0)
		return false;
	const int water = water_class(set, tile);
	if (water == WATER_TILE && !waters[set - 1].plain)
		return water_like(index);
	return water != WATER_NONE && water_pixel(index);
}

/*
 * Which levels have water, and in which background (assets/models/terrain.cfg: "water <set> [plain]
 * <level name or its beginning>"): colours alone can't tell water from blue metal or blue rock.
 * "plain": only the plainly blue pixels are water, also in the tiles that are water in good part (in
 * CORAL the grey-blue rocks painted into the water tiles stay rock).
 */
static struct
{
	char name[16];
	int set;
	bool plain;
	int below;  // terrain.cfg "below <depth>": on its terrain, the water is where the ground lies that deep (b3d_water_below)
} water_sets[64];
static int water_set_count = -1;

// The levels' weather (terrain.cfg "weather <snow|embers|pollen|sand|leaves|bubbles> <level name or its beginning>").
static struct
{
	char name[16];
	B3DWeather weather;
} weathers[64];
static int weather_count = 0;
static char bird_levels[16][16];  // terrain.cfg "birds <level name or its beginning>"
static int bird_level_count = 0;

static void load_terrain_config(void)
{
	water_set_count = 0;
	char dir[1024], path[1200];
	snprintf(path, sizeof(path), "%s/terrain.cfg",
	         tyr3d_resource_dir("TYR3D_MODEL_DIR", TYR3D_MODEL_DIR, "models", dir, sizeof(dir)));
	FILE *f = fopen(path, "r");
	if (f == NULL)
		return;
	char line[256];
	while (fgets(line, sizeof(line), f) != NULL)
	{
		char name[16];
		int set;
		if (sscanf(line, " water %d %15[^\r\n]", &set, name) == 2 && water_set_count < (int)COUNTOF(water_sets))
		{
			const char *rest = name;
			const bool plain = SDL_strncmp(rest, "plain ", 6) == 0;
			if (plain)
				rest += 6;
			int below = 0, skip = 0;
			if (sscanf(rest, "below %d %n", &below, &skip) == 1 && skip > 0)
				rest += skip;
			SDL_strlcpy(water_sets[water_set_count].name, rest, sizeof(water_sets[0].name));
			water_sets[water_set_count].set = set;
			water_sets[water_set_count].plain = plain;
			water_sets[water_set_count].below = SDL_max(below, 0);
			++water_set_count;
		}
		if (sscanf(line, " birds %15[^\r\n]", name) == 1 && bird_level_count < (int)COUNTOF(bird_levels))
			SDL_strlcpy(bird_levels[bird_level_count++], name, sizeof(bird_levels[0]));
		char kind[16];
		if (sscanf(line, " weather %15s %15[^\r\n]", kind, name) == 2 && weather_count < (int)COUNTOF(weathers))
		{
			const B3DWeather weather = SDL_strcmp(kind, "snow") == 0 ? B3D_WEATHER_SNOW
			                         : SDL_strcmp(kind, "embers") == 0 ? B3D_WEATHER_EMBERS
			                         : SDL_strcmp(kind, "pollen") == 0 ? B3D_WEATHER_POLLEN
			                         : SDL_strcmp(kind, "sand") == 0 ? B3D_WEATHER_SAND
			                         : SDL_strcmp(kind, "leaves") == 0 ? B3D_WEATHER_LEAVES
			                         : SDL_strcmp(kind, "bubbles") == 0 ? B3D_WEATHER_BUBBLES : B3D_WEATHER_NONE;
			if (weather != B3D_WEATHER_NONE)
			{
				SDL_strlcpy(weathers[weather_count].name, name, sizeof(weathers[0].name));
				weathers[weather_count++].weather = weather;
			}
		}
	}
	fclose(f);
}

bool b3d_birds(void)
{
	static unsigned int made_for = 0;  // b3d_map_generation + 1
	static bool birds = false;
	if (made_for != b3d_map_generation + 1)
	{
		made_for = b3d_map_generation + 1;
		if (water_set_count < 0)
			load_terrain_config();
		birds = false;
		for (int i = 0; i < bird_level_count && !birds; ++i)
			birds = SDL_strncasecmp(levelName, bird_levels[i], SDL_strlen(bird_levels[i])) == 0;
	}
	return birds;
}

B3DWeather b3d_weather(void)
{
	static unsigned int made_for = 0;  // b3d_map_generation + 1
	static B3DWeather weather = B3D_WEATHER_NONE;
	if (made_for != b3d_map_generation + 1)
	{
		made_for = b3d_map_generation + 1;
		if (water_set_count < 0)
			load_terrain_config();
		weather = B3D_WEATHER_NONE;
		for (int i = 0; i < weather_count && weather == B3D_WEATHER_NONE; ++i)
			if (SDL_strncasecmp(levelName, weathers[i].name, SDL_strlen(weathers[i].name)) == 0)
				weather = weathers[i].weather;
	}
	return weather;
}

static int water_set_of_level(int set)
{
	if (water_set_count < 0)
		load_terrain_config();
	for (int i = 0; i < water_set_count; ++i)
		if (water_sets[i].set == set &&
		    SDL_strncasecmp(levelName, water_sets[i].name, SDL_strlen(water_sets[i].name)) == 0)
			return i;
	return -1;
}

static bool set_has_water(int set, bool *plain)
{
	const int i = water_set_of_level(set);
	*plain = i >= 0 && water_sets[i].plain;
	return i >= 0;
}

bool b3d_blue_pixel(Uint8 index)
{
	const Uint8 *c = (const Uint8 *)&rgb_palette[index];
	return index != 0 && water_pixel(index) && c[2] >= c[1] + 12;  // (blue over green: no teal grass)
}

int b3d_water_below(int set)
{
	const int i = water_set_of_level(set);
	return i >= 0 ? water_sets[i].below : 0;
}

bool b3d_tile_is_water(int set, int tile)
{
	return water_class(set, tile) == WATER_TILE;
}

bool b3d_tile_has_water(int set, int tile)
{
	return water_class(set, tile) != WATER_NONE;
}

static int water_class(int set, int tile)
{
	if (set < 1 || set > B3D_SETS || tile < 0 || tile >= B3D_TILES_PER_SET)
		return WATER_NONE;
	if (waters[set - 1].made_for != b3d_map_generation + 1)
	{
		const MapSet m = map_set(set);
		const bool water_set = set_has_water(set, &waters[set - 1].plain);
		for (int t = 0; t < B3D_TILES_PER_SET; ++t)
		{
			waters[set - 1].water[t] = WATER_NONE;
			if (!water_set || t >= m.tile_count)
				continue;
			const Uint8 *data = m.first_tile + t * m.tile_stride;
			int opaque = 0, water = 0, cool = 0, light = 0, blue = 0, green = 0;
			for (int p = 0; p < B3D_TILE_W * B3D_TILE_H; ++p)
				if (data[p] != 0)
				{
					const Uint8 *c = (const Uint8 *)&rgb_palette[data[p]];
					++opaque;
					water += water_pixel(data[p]);
					cool += water_like(data[p]);
					light += SDL_max(c[0], SDL_max(c[1], c[2]));
					blue += b3d_blue_pixel(data[p]);
					green += c[1] >= c[0] + 8 && c[1] >= c[2] + 8;
				}
			// Tiles with water in good part, or drawn all in the water's cool colours (the sun's
			// glare); shores, with a little of it (their plainly blue pixels only, so the land's
			// shadows stay land). Their water pixels are water (b3d_water_pixel). Clouds are not water,
			// nor, in the plain sets, the dark tiles (CORAL's dark blue cliffs under its shelves).
			if (opaque == 0 || b3d_tile_is_cloud(set, t) || (waters[set - 1].plain && light < opaque * 78))
				continue;
			if (water * 100 >= opaque * 40 || cool * 100 >= opaque * 90)
				waters[set - 1].water[t] = WATER_TILE;
			// (Where there is green, the dark teal is the shade between the leaves: SAVARA's jungle stood in the sea.)
			else if ((green * 100 >= opaque * 12 ? blue : water) * 100 >= opaque * 6)
				waters[set - 1].water[t] = WATER_SHORE;
		}
		waters[set - 1].made_for = b3d_map_generation + 1;
	}
	return waters[set - 1].water[tile];
}

void b3d_water_mask(const L3DBackground *b, Uint8 *mask)
{
	static B3DTile tiles[512];
	const int count = b3d_collect_tiles(b, false, 0.0f, (float)-L3D_OVERSCAN, (float)(L3D_WIDTH - 1),
	                                    (float)(L3D_ROWS - L3D_OVERSCAN - 1), tiles, (int)COUNTOF(tiles));
	for (int t = 0; t < count; ++t)
	{
		const B3DTile *tile = &tiles[t];
		if (tile->cell / B3D_TILES_PER_SET + 1 != b->set || !b3d_tile_has_water(b->set, tile->cell % B3D_TILES_PER_SET))
			continue;
		const Uint8 *data = cell_pixels(tile->cell);
		for (int y = 0; y < B3D_TILE_H; ++y)
		{
			const int row = (int)tile->z + y + L3D_OVERSCAN;
			if (row < 0 || row >= L3D_ROWS)
				continue;
			for (int x = 0; x < B3D_TILE_W; ++x)
			{
				const int column = (int)tile->x + x;
				if (column >= 0 && column < L3D_WIDTH &&
				    b3d_water_pixel(b->set, tile->cell % B3D_TILES_PER_SET,
				                    data[y * B3D_TILE_W + (tile->flipped ? B3D_TILE_W - 1 - x : x)]))
					mask[row * L3D_WIDTH + column] = 1;
			}
		}
	}
}

bool b3d_water_color(int set, Uint8 rgb[3])
{
	const MapSet m = map_set(set);
	double sum[3] = { 0, 0, 0 };
	long count = 0;
	for (int t = 0; t < m.tile_count && t < B3D_TILES_PER_SET; ++t)
	{
		if (!b3d_tile_is_water(set, t))
			continue;
		const Uint8 *data = m.first_tile + t * m.tile_stride;
		for (int p = 0; p < B3D_TILE_W * B3D_TILE_H; ++p)
			if (data[p] != 0 && water_pixel(data[p]))
			{
				const Uint8 *c = (const Uint8 *)&rgb_palette[data[p]];
				for (int k = 0; k < 3; ++k)
					sum[k] += c[k];
				++count;
			}
	}
	if (count == 0)
		return false;
	for (int k = 0; k < 3; ++k)
		rgb[k] = (Uint8)(sum[k] / count);
	return true;
}

bool b3d_map_point(const L3DBackground *b, float x, float y, int *map_x, int *map_y)
{
	B3DTile tile;
	if (b3d_collect_tiles(b, true, x, y, x, y, &tile, 1) == 0 ||
	    tile.map_column < -SIDE_COLUMNS || tile.map_column >= map_set(b->set).width + SIDE_COLUMNS)
		return false;
	*map_x = (tile.map_column + SIDE_COLUMNS) * B3D_TILE_W + (int)floorf(x - tile.x);
	*map_y = tile.map_row * B3D_TILE_H + (int)floorf(y - tile.z);
	return true;
}

bool b3d_screen_point(const L3DBackground *b, float map_x, float map_y, float *x, float *y)
{
	// From a point in the middle of the playfield, whose place in the map is known.
	const int rx = L3D_PLAYFIELD_X + L3D_PLAYFIELD_W / 2, ry = L3D_PLAYFIELD_H / 2;
	int mx, my;
	if (!b3d_map_point(b, (float)rx, (float)ry, &mx, &my))
		return false;
	*x = rx + (map_x - mx);
	*y = ry + (map_y - my);
	return true;
}

int b3d_map_cell(int set, int map_row, int map_column, bool *flipped)
{
	*flipped = false;
	if (set < 1 || set > B3D_SETS)
		return -1;
	const MapSet m = map_set(set);
	if (map_row < 0 || map_row >= m.rows)
		return -1;
	const int kind = map_kind_at(set, &m, map_row, map_column, flipped);
	return kind < m.tile_count ? (set - 1) * B3D_TILES_PER_SET + kind : -1;
}

typedef struct
{
	unsigned int made_for;  // b3d_map_generation + 1, or 0
	B3DTerrain terrain;
	Sint8 *data;
	bool present;
} TerrainState;

static TerrainState terrain_state[B3D_SETS];

const B3DTerrain *b3d_terrain(int set)
{
	static int enabled = -1;
	if (enabled < 0)
		enabled = SDL_getenv("TYR3D_TERRAIN") == NULL || SDL_atoi(SDL_getenv("TYR3D_TERRAIN")) != 0;
	if (!enabled || set < 1 || set > B3D_SETS)
		return NULL;
	TerrainState *state = &terrain_state[set - 1];
	if (state->made_for == b3d_map_generation + 1)
		return state->present ? &state->terrain : NULL;
	state->made_for = b3d_map_generation + 1;
	state->present = false;
	free(state->data);
	state->data = NULL;

	char dir[1024], path[1200];
	snprintf(path, sizeof(path), "%s/%016llx.ter",
	         tyr3d_resource_dir("TYR3D_TERRAIN_DIR", TYR3D_TERRAIN_DIR, "terrain", dir, sizeof(dir)),
	         (unsigned long long)b3d_map_hash(set));
	FILE *f = fopen(path, "rb");
	if (f == NULL)
		return NULL;
	// "TYTR", the version (2: the stars show only through its holes: it has some, or the ground has no
	// black space for them), samples across and down, game pixels between samples, generated columns
	// covered on each side; then the heights, zlib-compressed.
	Uint8 header[24];
	const bool header_read = fread(header, 1, sizeof(header), f) == sizeof(header) && memcmp(header, "TYTR", 4) == 0;
	fseek(f, 0, SEEK_END);
	const long packed_size = ftell(f) - (long)sizeof(header);
	fseek(f, (long)sizeof(header), SEEK_SET);
	Uint8 *packed = header_read && packed_size > 0 ? malloc((size_t)packed_size) : NULL;
	const bool read = packed != NULL && fread(packed, 1, (size_t)packed_size, f) == (size_t)packed_size;
	fclose(f);
	if (!read)
	{
		free(packed);
		return NULL;
	}
	Uint32 values[5];
	memcpy(values, header + 4, sizeof(values));
	B3DTerrain *t = &state->terrain;
	t->holes = SDL_Swap32LE(values[0]) >= 2;
	t->width = (int)SDL_Swap32LE(values[1]);
	t->height = (int)SDL_Swap32LE(values[2]);
	t->sample = (int)SDL_Swap32LE(values[3]);
	t->side_columns = (int)SDL_Swap32LE(values[4]);
	uLongf size = (uLongf)t->width * (uLongf)t->height;
	state->data = malloc(size);
	if (state->data == NULL || uncompress((Bytef *)state->data, &size, packed, (uLong)packed_size) != Z_OK ||
	    size != (uLongf)t->width * (uLongf)t->height)
	{
		free(packed);
		free(state->data);
		state->data = NULL;
		return NULL;
	}
	free(packed);
	t->heights = state->data;
	t->hole_count = t->lowest = t->highest = 0;
	for (uLongf i = 0; i < size; ++i)
		if (t->holes && state->data[i] == B3D_TERRAIN_HOLE)
			++t->hole_count;
		else
		{
			t->lowest = SDL_min(t->lowest, (int)state->data[i]);
			t->highest = SDL_max(t->highest, (int)state->data[i]);
		}
	state->present = true;
	printf("terrain: background %d: %s (%d x %d samples%s)\n", set, path, t->width, t->height, t->holes ? ", holes" : "");
	return t;
}

static struct
{
	unsigned int made_for;  // b3d_map_generation + 1, or 0
	bool present;
	B3DVegetation vegetation;
	B3DPlant *plants;
	int *row_start;
} vegetation_state;

static struct
{
	unsigned int made_for;  // b3d_map_generation + 1, or 0
	bool present;
	B3DErasures erasures;
	B3DErasure *list;
	Uint8 *data;
} erasure_state[B3D_SETS];

const B3DErasures *b3d_erasures(int set)
{
	static int enabled = -1;
	if (enabled < 0)
		enabled = SDL_getenv("TYR3D_ERASE") == NULL || SDL_atoi(SDL_getenv("TYR3D_ERASE")) != 0;
	if (!enabled || set < 1 || set > B3D_SETS)
		return NULL;
	typeof(erasure_state[0]) *state = &erasure_state[set - 1];
	if (state->made_for == b3d_map_generation + 1)
		return state->present ? &state->erasures : NULL;
	state->made_for = b3d_map_generation + 1;
	state->present = false;
	free(state->list);
	free(state->data);
	state->list = NULL;
	state->data = NULL;

	char dir[1024], path[1200];
	snprintf(path, sizeof(path), "%s/%016llx.era",
	         tyr3d_resource_dir("TYR3D_TERRAIN_DIR", TYR3D_TERRAIN_DIR, "terrain", dir, sizeof(dir)),
	         (unsigned long long)b3d_map_hash(set));
	FILE *f = fopen(path, "rb");
	if (f == NULL)
		return NULL;
	Uint8 header[12];
	const bool header_read = fread(header, 1, sizeof(header), f) == sizeof(header) && memcmp(header, "TYER", 4) == 0;
	fseek(f, 0, SEEK_END);
	const long packed_size = ftell(f) - (long)sizeof(header);
	fseek(f, (long)sizeof(header), SEEK_SET);
	Uint8 *packed = header_read && packed_size > 0 ? malloc((size_t)packed_size) : NULL;
	const bool read = packed != NULL && fread(packed, 1, (size_t)packed_size, f) == (size_t)packed_size;
	fclose(f);
	Uint32 count = 0;
	if (read)
		memcpy(&count, header + 8, sizeof(count));
	count = SDL_Swap32LE(count);
	// At most 24 x 28 mask bytes and 10 bytes of fields each.
	uLongf size = (uLongf)count * (10 + 24 * 28);
	state->data = read && count > 0 ? malloc(size) : NULL;
	state->list = state->data != NULL ? malloc(sizeof(B3DErasure) * count) : NULL;
	if (state->list == NULL || uncompress(state->data, &size, packed, (uLong)packed_size) != Z_OK)
	{
		free(packed);
		free(state->list);
		free(state->data);
		state->list = NULL;
		state->data = NULL;
		return NULL;
	}
	free(packed);
	uLongf at = 0;
	int n = 0;
	for (Uint32 i = 0; i < count && at + 10 <= size; ++i)
	{
		const Uint8 *r = state->data + at;
		B3DErasure *e = &state->list[n];
		e->x = (Uint16)(r[0] | r[1] << 8);
		e->y = (Uint16)(r[2] | r[3] << 8);
		e->w = r[4];
		e->h = r[5];
		e->dx = (Sint16)(r[6] | r[7] << 8);
		e->dy = (Sint16)(r[8] | r[9] << 8);
		e->mask = r + 10;
		at += 10 + (uLongf)e->w * e->h;
		if (at > size)
			break;
		++n;
	}
	state->erasures.count = n;
	state->erasures.erasures = state->list;
	state->present = n > 0;
	return state->present ? &state->erasures : NULL;
}

static struct
{
	unsigned int made_for;  // b3d_map_generation + 1, or 0
	bool present;
	B3DStandins standins;
	B3DStandin *list;
} standin_states[B3D_SETS];

const B3DStandins *b3d_standins(int set)
{
	static int enabled = -1;
	if (enabled < 0)
		enabled = SDL_getenv("TYR3D_ERASE") == NULL || SDL_atoi(SDL_getenv("TYR3D_ERASE")) != 0;
	if (!enabled || set < 1 || set > B3D_SETS)
		return NULL;
	typeof(standin_states[0]) *state = &standin_states[set - 1];
	if (state->made_for == b3d_map_generation + 1)
		return state->present ? &state->standins : NULL;
	state->made_for = b3d_map_generation + 1;
	state->present = false;
	free(state->list);
	state->list = NULL;

	char dir[1024], path[1200];
	snprintf(path, sizeof(path), "%s/%016llx.std",
	         tyr3d_resource_dir("TYR3D_TERRAIN_DIR", TYR3D_TERRAIN_DIR, "terrain", dir, sizeof(dir)),
	         (unsigned long long)b3d_map_hash(set));
	FILE *f = fopen(path, "r");
	if (f == NULL)
		return NULL;
	int capacity = 0, count = 0;
	char line[512];
	while (fgets(line, sizeof(line), f) != NULL)
	{
		if (line[0] == '#' || line[0] == '\n')
			continue;
		B3DStandin s;
		memset(&s, 0, sizeof(s));
		int sheet = 0, sprite = 0, large = 0, group = 0, used = 0;
		char mode[16];
		if (sscanf(line, "%f %f %d:%d %d %15s %d%n", &s.x, &s.y, &sheet, &sprite, &large, mode, &group, &used) != 7)
			continue;
		s.sheet = (char)sheet;
		s.sprite = (Uint16)sprite;
		s.large = large != 0;
		s.mode = SDL_strcmp(mode, "placeholder") == 0 ? L3D_STANDIN_PLACEHOLDER : L3D_STANDIN_OWN;
		s.group = (Uint16)group;
		const char *at = line + used;
		int cover_sheet, cover_sprite, n;
		while (s.cover_count < B3D_STANDIN_COVERS && sscanf(at, " %d:%d%n", &cover_sheet, &cover_sprite, &n) == 2)
		{
			s.cover_sheet[s.cover_count] = (char)cover_sheet;
			s.cover_sprite[s.cover_count++] = (Uint16)cover_sprite;
			at += n;
		}
		if (count == capacity)
		{
			capacity = capacity ? capacity * 2 : 64;
			B3DStandin *grown = realloc(state->list, sizeof(B3DStandin) * (size_t)capacity);
			if (grown == NULL)
				break;
			state->list = grown;
		}
		state->list[count++] = s;
	}
	fclose(f);
	state->standins.count = count;
	state->standins.standins = state->list;
	state->present = count > 0;
	if (count > 0)
		printf("standins: %s (%d)\n", path, count);
	return state->present ? &state->standins : NULL;
}

const B3DVegetation *b3d_vegetation(void)
{
	static int enabled = -1;
	if (enabled < 0)
		enabled = SDL_getenv("TYR3D_VEGETATION") == NULL || SDL_atoi(SDL_getenv("TYR3D_VEGETATION")) != 0;
	if (!enabled)
		return NULL;
	if (vegetation_state.made_for == b3d_map_generation + 1)
		return vegetation_state.present ? &vegetation_state.vegetation : NULL;
	vegetation_state.made_for = b3d_map_generation + 1;
	vegetation_state.present = false;
	free(vegetation_state.plants);
	free(vegetation_state.row_start);
	vegetation_state.plants = NULL;
	vegetation_state.row_start = NULL;

	char dir[1024], path[1200];
	FILE *f = NULL;
	int set = 1;
	for (; set <= B3D_SETS && f == NULL; ++set)
	{
		snprintf(path, sizeof(path), "%s/%016llx.veg",
		         tyr3d_resource_dir("TYR3D_TERRAIN_DIR", TYR3D_TERRAIN_DIR, "terrain", dir, sizeof(dir)),
		         (unsigned long long)b3d_map_hash(set));
		f = fopen(path, "rb");
	}
	if (f == NULL)
		return NULL;
	--set;  // (the loop's ++set)
	Uint8 header[16 + B3D_PLANT_KINDS * 2 * 3];
	const bool header_read = fread(header, 1, sizeof(header), f) == sizeof(header) && memcmp(header, "TYVG", 4) == 0;
	fseek(f, 0, SEEK_END);
	const long packed_size = ftell(f) - (long)sizeof(header);
	fseek(f, (long)sizeof(header), SEEK_SET);
	Uint8 *packed = header_read && packed_size > 0 ? malloc((size_t)packed_size) : NULL;
	const bool read = packed != NULL && fread(packed, 1, (size_t)packed_size, f) == (size_t)packed_size;
	fclose(f);
	if (!read)
	{
		free(packed);
		return NULL;
	}
	Uint32 values[3];
	memcpy(values, header + 4, sizeof(values));
	B3DVegetation *v = &vegetation_state.vegetation;
	v->set = set;
	v->count = (int)SDL_Swap32LE(values[1]);
	v->side_columns = (int)SDL_Swap32LE(values[2]);
	memcpy(v->colors, header + 16, sizeof(v->colors));
	enum { RECORD = 8 };
	uLongf size = (uLongf)v->count * RECORD;
	Uint8 *records = malloc(size);
	vegetation_state.plants = malloc(sizeof(B3DPlant) * (size_t)SDL_max(v->count, 1));
	if (records == NULL || vegetation_state.plants == NULL ||
	    uncompress(records, &size, packed, (uLong)packed_size) != Z_OK || size != (uLongf)v->count * RECORD)
	{
		free(packed);
		free(records);
		free(vegetation_state.plants);
		vegetation_state.plants = NULL;
		return NULL;
	}
	free(packed);
	for (int i = 0; i < v->count; ++i)
	{
		const Uint8 *r = records + i * RECORD;
		B3DPlant *p = &vegetation_state.plants[i];
		p->x = (Uint16)(r[0] | r[1] << 8);
		p->y = (Uint16)(r[2] | r[3] << 8);
		p->kind = r[4];
		p->size = r[5];
		p->turn = r[6];
		p->shade = r[7];
	}
	free(records);
	// Where each map row's plants start (they are in order of y).
	const MapSet m = map_set(set);
	v->rows = m.rows;
	vegetation_state.row_start = malloc(sizeof(int) * (size_t)(m.rows + 1));
	if (vegetation_state.row_start == NULL)
		return NULL;
	int i = 0;
	for (int row = 0; row <= m.rows; ++row)
	{
		while (i < v->count && vegetation_state.plants[i].y < row * B3D_TILE_H)
			++i;
		vegetation_state.row_start[row] = i;
	}
	v->plants = vegetation_state.plants;
	v->row_start = vegetation_state.row_start;
	vegetation_state.present = true;
	printf("vegetation: %s (%d plants)\n", path, v->count);
	return v;
}
