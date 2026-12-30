/*
 * Tyrian3D: the background maps in the 3D view: the tile atlas and its HD pages, the terrain's
 * textures, plants, clipping, and the starfield, nebula, weather, planets, meteors and birds. Part of
 * the renderer, see render_gpu_internal.h.
 */
#include "render_gpu_internal.h"

/* --- Background maps ----------------------------------------------------------------------- */

static Uint8 tile_indices[B3D_ATLAS_W * B3D_ATLAS_H];
static Uint8 tile_opaque[B3D_ATLAS_W * B3D_ATLAS_H];
static Uint8 tile_ground[B3D_ATLAS_W * B3D_ATLAS_H];
static Uint32 tile_rgba[B3D_ATLAS_W * B3D_ATLAS_H];

static unsigned int tile_indices_generation;  // b3d_map_generation of tile_indices

static Uint8 *hd_indices = NULL, *hd_opaque = NULL, *hd_ground = NULL;
static Uint32 *hd_rgba = NULL;
static size_t hd_capacity = 0;

#define HD_STABLE_FRAMES 2

static unsigned int tile_frame = 0;

// HD textures: three mip levels (down to the tiles' own size, where their cells' borders are a
// pixel wide as in tile_atlas), blended between when filtered.
#define HD_MIP_LEVELS 3
static BTBHGPUTextureFilter hd_filter(void)
{
	return map_filter() == BTBH_GPU_TEXTURE_FILTER_LINEAR ? BTBH_GPU_TEXTURE_FILTER_TRILINEAR : map_filter();
}

// The HD atlas texture at the scale of the maps' HD tiles, and their pixels; before anything of the
// frame uses the texture (it is made again when the scale changes).
void prepare_tile_atlas(void)
{
	const int scale = b3d_hd_scale();
	if (scale != hd_scale && window != NULL)
	{
		if (tile_atlas_hd != NULL)
			btbh_gpu_texture_destroy(tile_atlas_hd);
		tile_atlas_hd = NULL;
		if (scale > 1)
		{
			const int w = B3D_ATLAS_W * scale, h = B3D_ATLAS_H * TILE_PAGES * scale;
			Uint32 *zeroes = calloc((size_t)w * h, sizeof(Uint32));
			BTBHGPUTextureReport report;
			if (zeroes != NULL)
				tile_atlas_hd = btbh_gpu_window_texture_create_rgba8_ex(window, (const uint8_t *)zeroes, w, h, HD_MIP_LEVELS,
					hd_filter(), BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, &report);
			free(zeroes);
			if (tile_atlas_hd == NULL)
				fprintf(stderr, "warning: HD tile atlas: %s\n", zeroes == NULL ? "out of memory" : report.message);
		}
		hd_scale = scale;
		hd_generation = 0;
		for (int p = 0; p < TILE_PAGES; ++p)
			tile_pages[p].hd = false;
	}
	if (hd_scale > 1 && hd_generation != b3d_map_generation + 1)
	{
		const size_t n = (size_t)B3D_ATLAS_W * B3D_ATLAS_H * hd_scale * hd_scale;
		if (hd_capacity < n)
		{
			free(hd_indices);
			free(hd_opaque);
			free(hd_ground);
			free(hd_rgba);
			hd_indices = malloc(n);
			hd_opaque = malloc(n);
			hd_ground = malloc(n);
			hd_rgba = malloc(n * sizeof(Uint32));
			hd_capacity = hd_indices && hd_opaque && hd_ground && hd_rgba ? n : 0;
		}
		if (hd_capacity >= n)
		{
			b3d_build_atlas_hd(hd_indices, hd_opaque, hd_ground);
			hd_generation = b3d_map_generation + 1;
			for (int p = 0; p < TILE_PAGES; ++p)
				tile_pages[p].hd = false;
		}
	}
}

static bool hd_ready(void)
{
	return hd_scale > 1 && tile_atlas_hd != NULL && hd_generation == b3d_map_generation + 1;
}

// Colours tile_atlas_hd's page as the page of tile_atlas is, if the colours have held and the
// frame's budget allows.
static void hd_tile_page(int page, const Uint32 colors[256], bool ground_zero)
{
	if (tile_pages[page].hd || !hd_ready() || colors_stable < HD_STABLE_FRAMES || hd_budget < HD_ROWS_PER_FRAME)
		return;
	hd_budget = 0;
	const int w = B3D_ATLAS_W * hd_scale, h = B3D_ATLAS_H * hd_scale;
	for (size_t i = 0; i < (size_t)w * h; ++i)
		hd_rgba[i] = hd_opaque[i] || (ground_zero && hd_ground[i]) ? colors[hd_indices[i]] : 0;
	bleed_into_clear(hd_rgba, w, 0, h);
	btbh_gpu_texture_update_rgba8(tile_atlas_hd, (const uint8_t *)hd_rgba, 0, (Uint32)(page * h), (Uint32)w, (Uint32)h);
	tile_pages[page].hd = true;
}

// Atlas page coloured with the given colours, reusing one that already is. Returns its index.
static int tile_page(const Uint32 colors[256], bool ground_zero)
{
	if (!tile_indices_valid || tile_indices_generation != b3d_map_generation)
	{
		b3d_build_atlas(tile_indices, tile_opaque, tile_ground);
		tile_indices_valid = true;
		tile_indices_generation = b3d_map_generation;
	}

	const Uint32 hash = hash_colors(colors);
	int page = 0;
	for (int p = 0; p < TILE_PAGES; ++p)
	{
		if (tile_pages[p].valid && tile_pages[p].generation == b3d_map_generation && tile_pages[p].colors_hash == hash &&
		    tile_pages[p].ground_zero == ground_zero)
		{
			tile_pages[p].used = tile_frame;
			hd_tile_page(p, colors, ground_zero);
			return p;
		}
		// Otherwise refill an unused page, or the least recently used one.
		const unsigned int age = tile_pages[p].valid ? tile_frame - tile_pages[p].used : ~0u;
		const unsigned int page_age = tile_pages[page].valid ? tile_frame - tile_pages[page].used : ~0u;
		if (age > page_age)
			page = p;
	}

	for (int i = 0; i < B3D_ATLAS_W * B3D_ATLAS_H; ++i)
		tile_rgba[i] = tile_opaque[i] || (ground_zero && tile_ground[i]) ? colors[tile_indices[i]] : 0;
	bleed_into_clear(tile_rgba, B3D_ATLAS_W, 0, B3D_ATLAS_H);
	btbh_gpu_texture_update_rgba8(tile_atlas, (const uint8_t *)tile_rgba, 0, page * B3D_ATLAS_H, B3D_ATLAS_W, B3D_ATLAS_H);
	// Water: the water pixels of tiles with water (b3d_tile_has_water), with their cells' borders.
	{
		static const Uint8 water_rgba[4] = { 0, 0, 255, 255 };
		Uint32 water;
		memcpy(&water, water_rgba, 4);
		memset(tile_rgba, 0, sizeof(Uint32) * B3D_ATLAS_W * B3D_ATLAS_H);
		for (int set = 1; set <= B3D_SETS; ++set)
			for (int t = 0; t < B3D_TILES_PER_SET; ++t)
			{
				if (!b3d_tile_has_water(set, t))
					continue;
				int ox, oy;
				b3d_cell_origin((set - 1) * B3D_TILES_PER_SET + t, &ox, &oy);
				for (int y = -1; y <= B3D_TILE_H; ++y)
					for (int x = -1; x <= B3D_TILE_W; ++x)
					{
						const int i = (oy + y) * B3D_ATLAS_W + ox + x;
						if (tile_opaque[i] && b3d_water_pixel(set, t, tile_indices[i]))
							tile_rgba[i] = water;
					}
			}
	}
	btbh_gpu_texture_update_rgba8(tile_water, (const uint8_t *)tile_rgba, 0, page * B3D_ATLAS_H, B3D_ATLAS_W, B3D_ATLAS_H);
	tile_pages[page].valid = true;
	tile_pages[page].generation = b3d_map_generation;
	tile_pages[page].colors_hash = hash;
	tile_pages[page].ground_zero = ground_zero;
	tile_pages[page].used = tile_frame;
	tile_pages[page].hd = false;
	hd_tile_page(page, colors, ground_zero);
	return page;
}

Uint8 void_index = 0;  // the colour of the empty space behind the ground's holes (present_3d clears to it)

static bool under_lava(const L3DBackground *background)
{
	for (int e = 0; e < background->effect_count; ++e)
		if (background->effects[e] == L3D_EFFECT_LAVA)
			return true;
	return false;
}

// The lava filter averages each pixel with its neighbours and rounds down, again and again: what it lies over ends a
// shade and a half darker (measured in LAVA RUN and LAVA II: scarlet, where the ground's own shades made it orange).
static void lava_colors(const Uint8 remap[256], const Uint32 colors[256], Uint32 page_colors[256])
{
	for (int c = 0; c < 256; ++c)
	{
		const int hue = remap[c] & 0xf0, shade = remap[c] & 0x0f;
		const Uint8 *a = (const Uint8 *)&colors[hue | SDL_max(shade - 1, 0)], *b = (const Uint8 *)&colors[hue | SDL_max(shade - 2, 0)];
		Uint8 *to = (Uint8 *)&page_colors[c];
		for (int k = 0; k < 4; ++k)
			to[k] = (Uint8)((a[k] + b[k]) / 2);
	}
}

// A ground in glaring colours takes the eye from what flies over it, and what is of its colour is lost there: THE CORE's
// scarlet, twice as strong as the next level's, with orange shots and red rocks over it. Such a level's maps are drawn
// calmer, as the mean strength of its lowest map's colours (OKLab chroma) is over GRADE_CALM: its shades go darker, the
// middle ones most, and a little greyer, while its lights stay as they are - a dark crust with its cracks aglow. (All of
// it as much greyer, THE CORE was a floor of pink brick.) The hues stay, greys stay, and so does every level under it.
// TYR3D_GRADE=0: as they are in the palette; =1 also prints how strong a map is.
#define GRADE_CALM 0.07f
#define GRADE_FULL 0.15f    // the strength from which it is done in full
#define GRADE_GREYER 0.3f   // so much of the shades' colour goes
#define GRADE_DARKER 0.5f  // and so much of their light
#define GRADE_LIGHTS 0.76f  // (OKLab lightness) a light: left alone

static void to_oklab(const Uint8 rgb[3], float lab[3])
{
	const float r = srgb_to_linear(rgb[0]), g = srgb_to_linear(rgb[1]), b = srgb_to_linear(rgb[2]);
	const float l = cbrtf(0.4122214708f * r + 0.5363325363f * g + 0.0514459929f * b);
	const float m = cbrtf(0.2119034982f * r + 0.6806995451f * g + 0.1073969566f * b);
	const float s = cbrtf(0.0883024619f * r + 0.2817188376f * g + 0.6299787005f * b);
	lab[0] = 0.2104542553f * l + 0.7936177850f * m - 0.0040720468f * s;
	lab[1] = 1.9779984951f * l - 2.4285922050f * m + 0.4505937099f * s;
	lab[2] = 0.0259040371f * l + 0.7827717662f * m - 0.8086757660f * s;
}

static Uint8 linear_to_srgb(float x)
{
	x = SDL_clamp(x, 0.0f, 1.0f);
	return (Uint8)lroundf(255.0f * (x <= 0.0031308f ? 12.92f * x : 1.055f * powf(x, 1 / 2.4f) - 0.055f));
}

static void from_oklab(const float lab[3], Uint8 rgb[3])
{
	float l = lab[0] + 0.3963377774f * lab[1] + 0.2158037573f * lab[2];
	float m = lab[0] - 0.1055613458f * lab[1] - 0.0638541728f * lab[2];
	float s = lab[0] - 0.0894841775f * lab[1] - 1.2914855480f * lab[2];
	l = l * l * l;
	m = m * m * m;
	s = s * s * s;
	rgb[0] = linear_to_srgb(4.0767416621f * l - 3.3077115913f * m + 0.2309699292f * s);
	rgb[1] = linear_to_srgb(-1.2684380046f * l + 2.6097574011f * m - 0.3413193965f * s);
	rgb[2] = linear_to_srgb(-0.0041960863f * l - 0.7034186147f * m + 1.7076147010f * s);
}

// How strong the colours of a map are over the level, as it is drawn now.
static float map_chroma(int set, const Uint32 page_colors[256])
{
	const Uint32 *pixels = b3d_map_colors(set);
	double sum = 0, count = 0;
	for (int c = 0; c < 256; ++c)
	{
		if (pixels[c] == 0)
			continue;
		float lab[3];
		to_oklab((const Uint8 *)&page_colors[c], lab);
		sum += sqrtf(lab[1] * lab[1] + lab[2] * lab[2]) * pixels[c];
		count += pixels[c];
	}
	return count > 0 ? (float)(sum / count) : 0.0f;
}

// Calms a map's colours as the lowest map drawn in this frame asks: the first one it is called with (ground_chroma < 0).
static float ground_chroma = -1;
static void grade_ground(int set, Uint32 page_colors[256])
{
	static int on = -1;
	if (on < 0)
		on = SDL_getenv("TYR3D_GRADE") == NULL || SDL_atoi(SDL_getenv("TYR3D_GRADE")) != 0;
	if (!on || set < 1 || set > B3D_SETS)
		return;
	static struct { unsigned int made_for; float own, chroma; Uint32 from[256], to[256]; } made[B3D_SETS];
	const int i = set - 1;
	const bool same = made[i].made_for == b3d_map_generation + 1 && memcmp(made[i].from, page_colors, sizeof(made[i].from)) == 0;
	if (ground_chroma < 0)
		ground_chroma = same && made[i].own >= 0 ? made[i].own : (made[i].own = map_chroma(set, page_colors));
	else
		made[i].own = -1;
	const float chroma = ground_chroma;
	if (SDL_getenv("TYR3D_GRADE") != NULL && !same)
		fprintf(stderr, "grade: map %d, the lowest's chroma %.3f\n", set, chroma);
	if (chroma <= GRADE_CALM)
	{
		made[i].made_for = 0;
		return;
	}
	if (!same || made[i].chroma != chroma)
	{
		const float strength = SDL_min(1.0f, (chroma - GRADE_CALM) / (GRADE_FULL - GRADE_CALM));
		made[i].made_for = b3d_map_generation + 1;
		made[i].chroma = chroma;
		memcpy(made[i].from, page_colors, sizeof(made[i].from));
		for (int c = 0; c < 256; ++c)
		{
			float lab[3];
			to_oklab((const Uint8 *)&page_colors[c], lab);
			// (What is grey keeps its light: only the glaring colours go down.)
			const float own = SDL_min(1.0f, sqrtf(lab[1] * lab[1] + lab[2] * lab[2]) / GRADE_CALM);
			const float k = SDL_min(1.0f, lab[0] / GRADE_LIGHTS), shade = (1 - k * k * k) * own * strength;
			lab[0] *= 1 - GRADE_DARKER * shade;
			lab[1] *= 1 - GRADE_GREYER * shade;
			lab[2] *= 1 - GRADE_GREYER * shade;
			made[i].to[c] = page_colors[c];
			from_oklab(lab, (Uint8 *)&made[i].to[c]);
		}
	}
	memcpy(page_colors, made[i].to, sizeof(made[i].to));
}

static Uint8 composed_index[COMPOSED_SIZE * COMPOSED_SIZE];
static Uint8 composed_owner[COMPOSED_SIZE * COMPOSED_SIZE];
static Uint8 composed_images[L3D_MAX_BACKGROUNDS][COMPOSED_SIZE * COMPOSED_SIZE];
static Uint8 composed_shades[L3D_MAX_BACKGROUNDS][COMPOSED_SIZE * COMPOSED_SIZE];
static Uint32 composed_rgba[COMPOSED_SIZE * COMPOSED_SIZE];

// Appends a textured quad for each background composed on the CPU (the ones the game filters),
// covering the area the camera sees.
void add_composed_batches(const L3DFrame *frame, const bool *composed, const Camera3D *camera,
                                 const float *heights, const Uint32 colors[256], bool new_frame, int *instance_count,
                                 int *batch_count)
{
	int first = -1;
	for (int i = 0; i < frame->background_count && first < 0; ++i)
		if (composed[i])
			first = i;
	if (first < 0)
		return;

	// The lowest composed plane sees the most; the others are drawn over the same area.
	float rect[4];
	plane_footprint(camera, heights[frame->backgrounds[first].layer] - TILE_BELOW_LAYER, rect);
	if (rect[0] > rect[2])
		return;
	int x0 = (int)floorf(rect[0]), z0 = (int)floorf(rect[1]);
	int w = (int)ceilf(rect[2]) - x0 + 1, h = (int)ceilf(rect[3]) - z0 + 1;
	if (w > COMPOSED_SIZE)
	{
		x0 = l3d_field_x() + l3d_field_w() / 2 - COMPOSED_SIZE / 2;
		w = COMPOSED_SIZE;
	}
	if (h > COMPOSED_SIZE)
	{
		z0 += h - COMPOSED_SIZE;  // keep the near part
		h = COMPOSED_SIZE;
	}

	// Frames between ticks reuse the images composed for the frame's tick, moved on.
	static int composed_area[4];
	if (!new_frame)
	{
		x0 = composed_area[0];
		z0 = composed_area[1];
		w = composed_area[2];
		h = composed_area[3];
	}
	else
	{
		composed_area[0] = x0;
		composed_area[1] = z0;
		composed_area[2] = w;
		composed_area[3] = h;
		Uint8 *images[L3D_MAX_BACKGROUNDS], *shades[L3D_MAX_BACKGROUNDS];
		for (int i = 0; i < L3D_MAX_BACKGROUNDS; ++i)
		{
			images[i] = composed_images[i];
			shades[i] = composed_shades[i];
		}
		b3d_compose(frame, composed, x0, z0, w, h, composed_index, composed_owner, images, shades);
	}

	const float texture_h = (float)(COMPOSED_SIZE * L3D_MAX_BACKGROUNDS);
	for (int i = 0; i < frame->background_count; ++i)
	{
		if (!composed[i] || *instance_count >= MAX_INSTANCES || *batch_count >= MAX_BATCHES)
			continue;

		// Pixels on top of the screen show the filtered screen; pixels that a higher background
		// covers keep this background's own drawing in the filters' colours.
		const L3DBackground *background = &frame->backgrounds[i];
		Uint8 remap[256];
		b3d_effect_remap(background, remap);
		const Uint8 *image = composed_images[i], *shade = composed_shades[i];
		for (int p = 0; p < w * h && new_frame; ++p)
		{
			Uint32 color;
			if (composed_owner[p] == i)
				color = colors[composed_index[p]];
			else if (image[p] != 0 || background->set == 1)
				color = colors[remap[image[p]]];
			else
			{
				composed_rgba[p] = 0;
				continue;
			}
			if (shade[p] != 255)
			{
				Uint8 *c = (Uint8 *)&color;
				for (int k = 0; k < 3; ++k)
					c[k] = (Uint8)(c[k] * shade[p] / 255);
			}
			composed_rgba[p] = color;
		}
		if (new_frame)
			btbh_gpu_texture_update_rgba8(composed_texture, (const uint8_t *)composed_rgba, 0, i * COMPOSED_SIZE, w, h);
		const bool glints = settings3d.effects;
		if (glints && new_frame)
		{
			for (int p = 0; p < w * h; ++p)
				composed_rgba[p] = composed_rgba[p] != 0 ? water_mask(composed_rgba[p]) : 0;
			btbh_gpu_texture_update_rgba8(composed_water, (const uint8_t *)composed_rgba, 0, i * COMPOSED_SIZE, w, h);
		}

		Mat4 transform = mat4_identity();
		transform.m[0] = (float)w;
		transform.m[10] = (float)h;
		transform.m[12] = (float)x0;
		transform.m[13] = heights[frame->backgrounds[i].layer] - TILE_BELOW_LAYER;
		transform.m[14] = (float)z0 + background_speed[background->set & 3] * ahead;
		write_instance(instances + *instance_count * 24, &transform, 1.0f);
		motion_shift_set(instances + *instance_count * 24, &transform, background->set);

		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = quad_mesh;
		b->first_instance = (*instance_count)++;
		b->instance_count = 1;
		b->albedo_texture = composed_texture;
		b->uv_scale_x = (float)w / COMPOSED_SIZE;
		b->uv_scale_y = h / texture_h;
		b->uv_offset_y = i * COMPOSED_SIZE / texture_h;
		b->unlit_enabled = 1;
		b->alpha_cutoff = 0.5f;
		b->ssao_mode = BTBH_GPU_SCENE_SSAO_RECEIVE_ONLY;
		if (glints)
			set_glints(b, composed_water);
	}
}

// Appends instances and batches for the background maps: every tile the camera sees on each
// background's plane, grouped into one batch per atlas cell. Composed backgrounds are skipped.
/*
 * Terrain textures: a map itself, as the game shows it, in a ring of rows (a map row in slot
 * map_row % TERRAIN_RING_ROWS), so that filtering carries on across tiles as the map has them (a
 * tile atlas cell's border can only repeat the tile's own edge, which shows as seams). The texture
 * repeats vertically: the last slot's bottom edge filters into the first, which holds the next row.
 * For the ground also where its water is (set_glints).
 */
typedef struct
{
	BTBHGPUTexture *texture, *water;  // the rows at the tiles' size
	BTBHGPUTexture *hd;           // and with the HD tiles (b3d_hd_scale() times larger), or NULL
	int width;                    // pixels at the tiles' size
	int scale;                    // hd's
	int ring_rows;                // terrain_ring_rows()
	int rows[TERRAIN_RING_ROWS];  // the map row each slot holds, or -1
	bool hd_rows[TERRAIN_RING_ROWS];  // hd holds the slot's row
	bool stale[TERRAIN_RING_ROWS], hd_stale[TERRAIN_RING_ROWS];  // in earlier colours than the ring's (texture, hd)
	unsigned int generation;      // b3d_map_generation + 1 that the slots are of
	Uint32 colors_hash;
	bool ground_zero;
} TerrainRing;

static TerrainRing terrain_rings[B3D_SETS + 1];

PlantMeshes plant_meshes;  // (vegetation)

static void forget_plants(void)
{
	memset(&plant_meshes, 0, sizeof(plant_meshes));
}

// The terrain's meshes and textures go with the window.
void forget_terrain(void)
{
	memset(terrain_rings, 0, sizeof(terrain_rings));
	memset(terrain_rows, 0, sizeof(terrain_rows));
	forget_plants();
}

// A background's ring, emptied when its map or colours change.
static TerrainRing *terrain_ring(const B3DTerrain *t, int set, const Uint32 colors[256], bool ground_zero)
{
	TerrainRing *ring = &terrain_rings[set];
	const int width = (t->width - 1) * t->sample;
	const int scale = b3d_hd_scale(), ring_rows = terrain_ring_rows();
	if (ring->texture == NULL || ring->width != width || ring->scale != scale || ring->ring_rows != ring_rows)
	{
		if (ring->texture != NULL)
			btbh_gpu_texture_destroy(ring->texture);
		if (ring->hd != NULL)
			btbh_gpu_texture_destroy(ring->hd);
		if (ring->water != NULL)
			btbh_gpu_texture_destroy(ring->water);
		BTBHGPUTextureReport report;
		const int height = ring_rows * B3D_TILE_H;
		Uint32 *zeroes = calloc((size_t)width * scale * height * scale, sizeof(Uint32));
		ring->texture = zeroes == NULL ? NULL : btbh_gpu_window_texture_create_rgba8_ex(window, (const uint8_t *)zeroes, width,
			height, 0, map_filter(), BTBH_GPU_TEXTURE_WRAP_REPEAT, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, &report);
		ring->hd = zeroes == NULL || scale <= 1 ? NULL : btbh_gpu_window_texture_create_rgba8_ex(window, (const uint8_t *)zeroes,
			width * scale, height * scale, 0, map_filter(), BTBH_GPU_TEXTURE_WRAP_REPEAT, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB,
			&report);  // (no mip levels: they are made again for all of it at every row)
		ring->water = zeroes == NULL || set != 1 ? NULL : btbh_gpu_window_texture_create_rgba8_ex(window, (const uint8_t *)zeroes,
			width, height, 0, BTBH_GPU_TEXTURE_FILTER_NEAREST, BTBH_GPU_TEXTURE_WRAP_REPEAT,
			BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, &report);
		free(zeroes);
		if (ring->texture == NULL)
			fprintf(stderr, "warning: terrain texture: %s\n", report.message);
		ring->width = width;
		ring->scale = scale;
		ring->ring_rows = ring_rows;
		ring->generation = 0;
	}
	const Uint32 hash = hash_colors(colors);
	if (ring->generation != b3d_map_generation + 1)
	{
		for (int i = 0; i < ring->ring_rows; ++i)
		{
			ring->rows[i] = -1;
			ring->hd_rows[i] = false;
		}
		ring->generation = b3d_map_generation + 1;
		ring->colors_hash = hash;
		ring->ground_zero = ground_zero;
	}
	if (ring->colors_hash != hash || ring->ground_zero != ground_zero)
	{
		// (a row's HD one shows in the earlier colours till it is coloured anew, a few a frame: emptied, the rows
		// showed at the tiles' size for a moment whenever a filter's hue came or went, the Flare's at its start and end)
		for (int i = 0; i < ring->ring_rows; ++i)
			ring->stale[i] = ring->hd_stale[i] = true;
		ring->colors_hash = hash;
		ring->ground_zero = ground_zero;
	}
	return ring->texture != NULL ? ring : NULL;
}

// Puts a map row into its slot of the ring, unless it is there already.
// A map pixel's palette index (the exported map's pixels, the generated columns included), or -1
// where it is clear.
static int map_pixel(const B3DTerrain *t, int set, int x, int y)
{
	if (x < 0 || y < 0)
		return -1;
	bool flipped;
	const int cell = b3d_map_cell(set, y / B3D_TILE_H, x / B3D_TILE_W - t->side_columns, &flipped);
	if (cell < 0)
		return -1;
	int ox, oy;
	b3d_cell_origin(cell, &ox, &oy);
	const int tx = x % B3D_TILE_W;
	const int i = (oy + y % B3D_TILE_H) * B3D_ATLAS_W + ox + (flipped ? B3D_TILE_W - 1 - tx : tx);
	return tile_opaque[i] ? tile_indices[i] : -1;
}

// The objects of ground enemies painted into the map's tiles under their models (b3d_erasures):
// replaced in a row of the map's texture by the map's own ground further away.
static void erase_painted_enemies(Uint32 *rgba, int width, const B3DTerrain *t, int set, int map_row,
                                  const Uint32 colors[256])
{
	const B3DErasures *erasures = b3d_erasures(set);
	if (erasures == NULL)
		return;
	const int top = map_row * B3D_TILE_H, bottom = top + B3D_TILE_H;
	for (int i = 0; i < erasures->count; ++i)
	{
		const B3DErasure *e = &erasures->erasures[i];
		if (e->y >= bottom)
			break;  // in order of y
		if (e->y + e->h <= top)
			continue;
		for (int y = SDL_max(e->y, top); y < SDL_min(e->y + e->h, bottom); ++y)
			for (int x = e->x; x < SDL_min(e->x + e->w, width); ++x)
			{
				if (!e->mask[(y - e->y) * e->w + (x - e->x)])
					continue;
				const int index = map_pixel(t, set, x + e->dx, y + e->dy);
				if (index >= 0)
					rgba[(y - top) * width + x] = colors[index];
			}
	}
}

// map_pixel among the HD tiles (hd_indices): x, y in pixels of the HD map.
static int map_pixel_hd(const B3DTerrain *t, int set, int x, int y, int scale)
{
	const int tw = B3D_TILE_W * scale, th = B3D_TILE_H * scale;
	if (x < 0 || y < 0)
		return -1;
	bool flipped;
	const int cell = b3d_map_cell(set, y / th, x / tw - t->side_columns, &flipped);
	if (cell < 0)
		return -1;
	int ox, oy;
	b3d_cell_origin(cell, &ox, &oy);
	const int tx = x % tw;
	const int i = (oy * scale + y % th) * (B3D_ATLAS_W * scale) + ox * scale + (flipped ? tw - 1 - tx : tx);
	return hd_opaque[i] ? hd_indices[i] : -1;
}

// erase_painted_enemies in a row of HD tiles: each erased pixel's block from the same place of the
// tile it is taken from (the erasures move by whole tiles).
static void erase_painted_enemies_hd(Uint32 *rgba, int width, const B3DTerrain *t, int set, int map_row,
                                     const Uint32 colors[256], int scale)
{
	const B3DErasures *erasures = b3d_erasures(set);
	if (erasures == NULL)
		return;
	const int top = map_row * B3D_TILE_H, bottom = top + B3D_TILE_H;
	for (int i = 0; i < erasures->count; ++i)
	{
		const B3DErasure *e = &erasures->erasures[i];
		if (e->y >= bottom)
			break;  // in order of y
		if (e->y + e->h <= top)
			continue;
		for (int y = SDL_max(e->y, top); y < SDL_min(e->y + e->h, bottom); ++y)
			for (int x = e->x; x < SDL_min(e->x + e->w, width / scale); ++x)
			{
				if (!e->mask[(y - e->y) * e->w + (x - e->x)])
					continue;
				for (int sy = 0; sy < scale; ++sy)
					for (int sx = 0; sx < scale; ++sx)
					{
						const int index = map_pixel_hd(t, set, (x + e->dx) * scale + sx, (y + e->dy) * scale + sy, scale);
						if (index >= 0)
							rgba[((y - top) * scale + sy) * width + x * scale + sx] = colors[index];
					}
			}
	}
}

static void terrain_ring_row_made(TerrainRing *ring, const B3DTerrain *t, int set, int map_row, const Uint32 colors[256]);

static void terrain_ring_row_hd(TerrainRing *ring, const B3DTerrain *t, int set, int map_row, const Uint32 colors[256]);

// Puts a map row into its slot of the ring (at the tiles' size), unless it is there already; and
// with the HD tiles when the colours have held and the frame's budget allows.
static void terrain_ring_row(TerrainRing *ring, const B3DTerrain *t, int set, int map_row, const Uint32 colors[256])
{
	const int slot = map_row % ring->ring_rows;
	if (map_row < 0)
		return;
	const Uint64 start = SDL_GetPerformanceCounter();
	if (ring->rows[slot] != map_row || ring->stale[slot])
	{
		if (ring->rows[slot] != map_row)
			ring->hd_rows[slot] = false;
		terrain_ring_row_made(ring, t, set, map_row, colors);
		ring->stale[slot] = false;
		++profile_rows;
	}
	if (ring->hd != NULL && (!ring->hd_rows[slot] || ring->hd_stale[slot]) && hd_ready() &&
	    colors_stable >= HD_STABLE_FRAMES && hd_budget > 0)
	{
		terrain_ring_row_hd(ring, t, set, map_row, colors);
		ring->hd_rows[slot] = true;
		ring->hd_stale[slot] = false;
		--hd_budget;
	}
	profile_rows_ticks += SDL_GetPerformanceCounter() - start;
}

// Whether a row can be drawn with the HD tiles: they hold it and the row below (its bottom edge
// filters into it).
static bool terrain_row_hd(const TerrainRing *ring, int map_row)
{
	if (ring == NULL || ring->hd == NULL)
		return false;
	for (int r = map_row; r <= map_row + 1; ++r)
	{
		const int slot = r % ring->ring_rows;
		if (ring->rows[slot] != r || !ring->hd_rows[slot])
			return false;
	}
	return true;
}

// A filled pixel's colour (hole_fill), darker the further it is from the pixel it has it from (dx, dy): the wall going
// down into the dark. (In one flat colour, BOTANY B's wall of machines ended in a row of pale blue rags.)
static Uint32 fill_shade(Uint32 color, int dx, int dy)
{
	const float shade = SDL_max(0.75f - 0.09f * sqrtf((float)(dx * dx + dy * dy)), 0.2f);
	Uint8 *c = (Uint8 *)&color;
	for (int k = 0; k < 3; ++k)
		c[k] = (Uint8)(c[k] * shade);
	return color;
}

// The near-black pixels the tiles draw where the sea meets walls and piers (the pixel art's shadow and spray at the
// waterline) taken into the water, up to SHORE_PIXELS of them from it: they stood as a ragged fringe of black and
// blue blobs between the procedural water and the walls (SAVARA IV).
#define SHORE_PIXELS 3
#define SHORE_DARK 56  // their channels at most this bright

static void water_over_shore_pixels(Uint32 *water, const Uint32 *rgba, int pitch, int w, int h)
{
	static Uint8 wet[(15 + 2 * 32) * B3D_TILE_W * B3D_TILE_H];
	if ((size_t)pitch * h > sizeof(wet))
		return;
	static const Uint8 wet_rgba[4] = { 0, 0, 255, 255 };
	Uint32 wet_color;
	memcpy(&wet_color, wet_rgba, 4);
	for (int pass = 0; pass < SHORE_PIXELS; ++pass)
	{
		for (int i = 0; i < pitch * h; ++i)
			wet[i] = ((const Uint8 *)&water[i])[2] != 0;
		for (int y = 0; y < h; ++y)
			for (int x = 0; x < w; ++x)
			{
				const int i = y * pitch + x;
				if (wet[i])
					continue;
				const Uint8 *c = (const Uint8 *)&rgba[i];
				if (c[3] == 0 || c[0] > SHORE_DARK || c[1] > SHORE_DARK || c[2] > SHORE_DARK)
					continue;
				if ((x > 0 && wet[i - 1]) || (x + 1 < w && wet[i + 1]) || (y > 0 && wet[i - pitch]) || (y + 1 < h && wet[i + pitch]))
					water[i] = wet_color;
			}
	}
}

// How far below the plane the terrain lies at a pixel of its rows (x from its left generated column on, y the map's;
// 0 over a hole or above the plane).
static float terrain_depth_at(const B3DTerrain *t, int x, int y)
{
	const float fx = (x + 0.5f) / t->sample, fy = (y + 0.5f) / t->sample;
	const int sx = SDL_clamp((int)fx, 0, t->width - 2), sy = SDL_clamp((int)fy, 0, t->height - 2);
	const float ax = SDL_clamp(fx - sx, 0.0f, 1.0f), ay = SDL_clamp(fy - sy, 0.0f, 1.0f);
	float h[4];
	for (int k = 0; k < 4; ++k)
	{
		const Sint8 value = t->heights[(sy + (k >> 1)) * t->width + sx + (k & 1)];
		h[k] = t->holes && value == B3D_TERRAIN_HOLE ? 0.0f : (float)value;
	}
	return -SDL_min((h[0] * (1 - ax) + h[1] * ax) * (1 - ay) + (h[2] * (1 - ax) + h[3] * ax) * ay, 0.0f);
}

// Clear pixels beside a hole of the terrain take the nearest ground's colour, HOLE_FILL pixels at most: the mesh ends
// where the holes begin, and its walls stretch the texture over them, where a clear pixel cut a hole into the wall (the
// planet shone through BONUS's flying rocks). `source`: for each pixel of the map row by a hole the pixel it takes (a
// full one its own: the HD art's edge there is soft), or -1; false when there is nothing to fill.
#define HOLE_FILL 14
#define ROW_PIXELS ((15 + 2 * 32) * B3D_TILE_W * B3D_TILE_H)

static bool hole_fill(const TerrainRing *ring, const B3DTerrain *t, int set, int map_row, int *source)
{
	static int nearest[ROW_PIXELS];
	const int w = ring->width, h = B3D_TILE_H;
	if (!t->holes || w * h > ROW_PIXELS)
		return false;
	bool any = false;
	for (int c = 0; c < w / B3D_TILE_W; ++c)
	{
		bool flipped;
		const int cell = b3d_map_cell(set, map_row, c - t->side_columns, &flipped);
		int ox = 0, oy = 0;
		if (cell >= 0)
			b3d_cell_origin(cell, &ox, &oy);
		for (int y = 0; y < h; ++y)
			for (int x = 0; x < B3D_TILE_W; ++x)
			{
				const int i = (oy + y) * B3D_ATLAS_W + ox + (flipped ? B3D_TILE_W - 1 - x : x), at = y * w + c * B3D_TILE_W + x;
				const bool full = cell >= 0 && (tile_opaque[i] || (ring->ground_zero && tile_ground[i]));
				nearest[at] = full ? at : -1;
				any |= !full;
			}
	}
	if (!any)
		return false;
#define NEARER(to, x, y, dx, dy)                                                                     \
	if ((x) + (dx) >= 0 && (x) + (dx) < w && (y) + (dy) >= 0 && (y) + (dy) < h)                      \
	{                                                                                                \
		const int from = nearest[((y) + (dy)) * w + (x) + (dx)];                                     \
		if (from >= 0)                                                                               \
		{                                                                                            \
			const int fx = from % w - (x), fy = from / w - (y), far = fx * fx + fy * fy;             \
			if (far < best)                                                                          \
			{                                                                                        \
				best = far;                                                                          \
				nearest[to] = from;                                                                  \
			}                                                                                        \
		}                                                                                            \
	}
	for (int pass = 0; pass < 2; ++pass)
		for (int k = 0; k < w * h; ++k)
		{
			const int at = pass == 0 ? k : w * h - 1 - k, x = at % w, y = at / w, d = pass == 0 ? -1 : 1;
			if (nearest[at] == at)
				continue;
			int best = HOLE_FILL * HOLE_FILL + 1;
			if (nearest[at] >= 0)
			{
				const int fx = nearest[at] % w - x, fy = nearest[at] / w - y;
				best = fx * fx + fy * fy;
			}
			NEARER(at, x, y, d, 0)
			NEARER(at, x, y, 0, d)
			NEARER(at, x, y, d, d)
			NEARER(at, x, y, -d, d)
		}
#undef NEARER
	any = false;
	for (int at = 0; at < w * h; ++at)
	{
		source[at] = -1;
		if (nearest[at] < 0)
			continue;
		// (A hole of the terrain within its reach: other clear specks stay as the map has them.)
		const int sx = at % w / t->sample, sy = (map_row * B3D_TILE_H + at / w) / t->sample;
		for (int k = 0; k < 9 && source[at] < 0; ++k)
		{
			const int hx = SDL_clamp(sx + k % 3 - 1, 0, t->width - 1), hy = SDL_clamp(sy + k / 3 - 1, 0, t->height - 1);
			if (t->heights[hy * t->width + hx] == B3D_TERRAIN_HOLE)
				source[at] = nearest[at];
		}
		any |= source[at] >= 0;
	}
	return any;
}

static int hole_sources[ROW_PIXELS];

static void terrain_ring_row_made(TerrainRing *ring, const B3DTerrain *t, int set, int map_row, const Uint32 colors[256])
{
	const int slot = map_row % ring->ring_rows;
	ring->rows[slot] = map_row;
	static Uint32 rgba[(15 + 2 * 32) * B3D_TILE_W * B3D_TILE_H], water[(15 + 2 * 32) * B3D_TILE_W * B3D_TILE_H];
	const int columns = SDL_min(ring->width / B3D_TILE_W, (int)(COUNTOF(rgba) / (B3D_TILE_W * B3D_TILE_H)));
	static const Uint8 water_rgba[4] = { 0, 0, 255, 255 };
	Uint32 water_color;
	memcpy(&water_color, water_rgba, 4);
	const int below = ring->water != NULL ? b3d_water_below(set) : 0;  // (water where the ground lies that deep)
	for (int c = 0; c < columns; ++c)
	{
		bool flipped;
		const int cell = b3d_map_cell(set, map_row, c - t->side_columns, &flipped);
		int ox = 0, oy = 0;
		if (cell >= 0)
			b3d_cell_origin(cell, &ox, &oy);
		const int tile = cell >= 0 ? cell % B3D_TILES_PER_SET : 0;
		const bool water_tile = cell >= 0 && ring->water != NULL && b3d_tile_has_water(set, tile);
		for (int y = 0; y < B3D_TILE_H; ++y)
			for (int x = 0; x < B3D_TILE_W; ++x)
			{
				Uint32 *out = &rgba[y * ring->width + c * B3D_TILE_W + x];
				Uint32 *wet = &water[y * ring->width + c * B3D_TILE_W + x];
				*out = *wet = 0;
				if (cell < 0)
					continue;
				const int i = (oy + y) * B3D_ATLAS_W + ox + (flipped ? B3D_TILE_W - 1 - x : x);
				if (tile_opaque[i] || (ring->ground_zero && tile_ground[i]))
					*out = colors[tile_indices[i]];
				if (below > 0 ? tile_opaque[i] && b3d_blue_pixel(tile_indices[i]) &&
				                terrain_depth_at(t, c * B3D_TILE_W + x, map_row * B3D_TILE_H + y) >= below
				              : water_tile && tile_opaque[i] && b3d_water_pixel(set, tile, tile_indices[i]))
					*wet = water_color;
			}
	}
	if (ring->water != NULL)
		water_over_shore_pixels(water, rgba, ring->width, columns * B3D_TILE_W, B3D_TILE_H);
	erase_painted_enemies(rgba, ring->width, t, set, map_row, colors);
	if (hole_fill(ring, t, set, map_row, hole_sources))
		for (int i = 0; i < ring->width * B3D_TILE_H; ++i)
			if (hole_sources[i] >= 0 && hole_sources[i] != i && ((const Uint8 *)&rgba[i])[3] == 0)
				rgba[i] = fill_shade(rgba[hole_sources[i]], hole_sources[i] % ring->width - i % ring->width,
				                     hole_sources[i] / ring->width - i / ring->width);
	bleed_into_clear(rgba, ring->width, 0, B3D_TILE_H);
	btbh_gpu_texture_update_rgba8(ring->texture, (const uint8_t *)rgba, 0, (Uint32)(slot * B3D_TILE_H), (Uint32)ring->width,
	                              B3D_TILE_H);
	if (ring->water != NULL)
		btbh_gpu_texture_update_rgba8(ring->water, (const uint8_t *)water, 0, (Uint32)(slot * B3D_TILE_H), (Uint32)ring->width,
		                              B3D_TILE_H);
}

// The row with the HD tiles (hd_indices), into hd's slot: as terrain_ring_row_made at the HD scale.
static void terrain_ring_row_hd(TerrainRing *ring, const B3DTerrain *t, int set, int map_row, const Uint32 colors[256])
{
	static Uint32 *hd = NULL;
	static size_t capacity = 0;
	const int scale = ring->scale, slot = map_row % ring->ring_rows;
	const int w = ring->width * scale, h = B3D_TILE_H * scale, tw = B3D_TILE_W * scale;
	if (capacity < (size_t)w * h)
	{
		free(hd);
		hd = malloc((size_t)w * h * sizeof(Uint32));
		capacity = hd != NULL ? (size_t)w * h : 0;
		if (hd == NULL)
			return;
	}
	const int columns = ring->width / B3D_TILE_W;
	for (int c = 0; c < columns; ++c)
	{
		bool flipped;
		const int cell = b3d_map_cell(set, map_row, c - t->side_columns, &flipped);
		int ox = 0, oy = 0;
		if (cell >= 0)
			b3d_cell_origin(cell, &ox, &oy);
		for (int y = 0; y < h; ++y)
		{
			Uint32 *out = &hd[y * w + c * tw];
			if (cell < 0)
			{
				memset(out, 0, (size_t)tw * sizeof(Uint32));
				continue;
			}
			const size_t row = (size_t)(oy * scale + y) * (B3D_ATLAS_W * scale) + (size_t)ox * scale;
			for (int x = 0; x < tw; ++x)
			{
				const size_t i = row + (flipped ? tw - 1 - x : x);
				out[x] = hd_opaque[i] || (ring->ground_zero && hd_ground[i]) ? colors[hd_indices[i]] : 0;
			}
		}
	}
	erase_painted_enemies_hd(hd, w, t, set, map_row, colors, scale);
	if (hole_fill(ring, t, set, map_row, hole_sources))
		for (int y = 0; y < h; ++y)
			for (int x = 0; x < w; ++x)
			{
				const int from = hole_sources[y / scale * ring->width + x / scale];
				Uint32 *to = &hd[y * w + x];
				if (from < 0 || ((const Uint8 *)to)[3] == 255)
					continue;
				if (((const Uint8 *)to)[3] < 128)
				{
					const int row = from / ring->width * scale, column = from % ring->width * scale;
					const Uint32 color = hd[(row + y % scale) * w + column + x % scale];
					*to = fill_shade(((const Uint8 *)&color)[3] >= 128 ? color : hd[(row + scale / 2) * w + column + scale / 2],
					                 from % ring->width - x / scale, from / ring->width - y / scale);
				}
				((Uint8 *)to)[3] = 255;
			}
	bleed_into_clear(hd, w, 0, h);
	btbh_gpu_texture_update_rgba8(ring->hd, (const uint8_t *)hd, 0, (Uint32)(slot * h), (Uint32)w, (Uint32)h);
}

// Whether a ground object has moved over the map since it was first seen (by its key): standing ones
// don't (the vegetation tool keeps the plants off their footprints), objects without a key count as moving.
// A key is a place among the game's enemies, which another one takes over later (l3d_key_steady, L3DObject.group):
// that is a new one.
static bool moves_on_map(Uint32 key, Uint32 group, int mx, int my)
{
	// (MOVED: what stands on the map strays a few pixels where the scroll changes its speed.)
	enum { SLOTS = 1024, FORGET = 600, MOVED = 6 };
	static struct
	{
		Uint32 key, group, since, seen;
		int x, y;
		bool moved;
	} first[SLOTS];
	if (key == 0)
		return true;
	const Uint32 since = l3d_key_steady(key);
	unsigned int at = (key * 2654435761u) % SLOTS;
	for (int probe = 0; probe < 16; ++probe, at = (at + 1) % SLOTS)
	{
		const bool forgotten = first[at].key == 0 || l3d_frame_number - first[at].seen >= FORGET;
		if (first[at].key != key && !forgotten)
			continue;
		if (first[at].key != key || forgotten || first[at].group != group || first[at].since != since)
		{
			first[at].key = key;
			first[at].group = group;
			first[at].since = since;
			first[at].x = mx;
			first[at].y = my;
			first[at].moved = false;
		}
		first[at].seen = l3d_frame_number;
		first[at].moved |= abs(first[at].x - mx) > MOVED || abs(first[at].y - my) > MOVED;
		return first[at].moved;
	}
	return true;
}

// Where a ground enemy is on the ground's map; false for anything else.
static bool ground_enemy_place(const L3DObject *object, int *map_x, int *map_y)
{
	return object->layer == L3D_GROUND_ENEMY && object->standin == 0 && lift_ground != NULL &&
	       b3d_map_point(lift_ground, object->x, object->y, map_x, map_y);
}

// Whether a ground enemy moves over the ground's map, not one standing still on it.
bool moves_over_ground(const L3DObject *object)
{
	int mx, my;
	return ground_enemy_place(object, &mx, &my) && moves_on_map(object->key, object->group, mx, my);
}

/*
 * Vegetation (b3d_vegetation): palms, trees and grass clumps as models on the terrain, made here
 * for each map in its plants' colours (unit size: the plant's size in pixels scales them), shaded
 * by the sun into their vertex colours, swaying in the wind (grass most). They cast shadows.
 */
#define PLANT_VERTICES 4096

typedef struct
{
	V3DVertex *vertices;
	Uint32 *indices;
	int vc, ic;
	float light[3];
} PlantBuilder;

static float plant_shade(const float n[3], const float light[3])
{
	const float lambert = n[0] * light[0] + n[1] * light[1] + n[2] * light[2];
	const float up = SDL_max(light[1], 0.0f);
	return (0.5f + 0.5f * SDL_max(lambert, 0.0f)) / (0.5f + 0.5f * up);
}

static Uint32 plant_vertex(PlantBuilder *b, float x, float y, float z, const float n_in[3], const float rgb[3])
{
	if (b->vc >= PLANT_VERTICES)
		return 0;
	float n[3] = { n_in[0], n_in[1], n_in[2] };
	const float l = sqrtf(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]);
	for (int k = 0; k < 3; ++k)
		n[k] = l > 0 ? n[k] / l : (k == 1);
	V3DVertex *v = &b->vertices[b->vc];
	memset(v, 0, sizeof(*v));
	v->position[0] = x;
	v->position[1] = y;
	v->position[2] = z;
	memcpy(v->normal, n, sizeof(n));
	v->uv[0] = v->uv[1] = 0.5f;
	v->tangent[0] = 1;
	v->tangent[3] = 1;
	// Leaves lit from both sides: the better of the two.
	float back[3] = { -n[0], -n[1], -n[2] };
	const float shade = SDL_max(plant_shade(n, b->light), 0.8f * plant_shade(back, b->light));
	for (int k = 0; k < 3; ++k)
		v->color[k] = rgb[k] * shade;
	v->color[3] = 1;
	return (Uint32)b->vc++;
}

static void plant_triangle(PlantBuilder *b, Uint32 a, Uint32 c, Uint32 d)
{
	b->indices[b->ic++] = a;
	b->indices[b->ic++] = c;
	b->indices[b->ic++] = d;
}

static void linear_rgb(const Uint8 rgb[3], float scale, float out[3])
{
	for (int k = 0; k < 3; ++k)
		out[k] = srgb_to_linear(rgb[k]) * scale;
}

static float plant_random(Uint32 *seed)
{
	*seed = *seed * 1664525u + 1013904223u;
	return (*seed >> 8) / 16777216.0f;
}

// A palm's frond: a strip from the crown's top arching out and drooping, folded along its midrib, which is lighter
// than its blade; the blade cut into leaflets (every other step narrower: a saw's edge seen from above) and shaded
// by its own slope, so the fronds towards the sun and away from it differ.
// (`steps`: at most 9; fewer for one far off, its edge plain, as wide as the saw's middle.)
static void palm_frond(PlantBuilder *b, int steps, const float leaf[3], float cx, float top_y, float a, float length, float rise,
                       float droop, float width0, float tone)
{
	enum { STEPS = 9 };
	const float dx = cosf(a), dz = sinf(a);
	const float side[3] = { -dz, 0, dx };
	Uint32 left[STEPS + 1], mid[STEPS + 1], right[STEPS + 1];
	for (int i = 0; i <= steps; ++i)
	{
		const float t = i / (float)steps;
		const float out = length * t;
		const float y = top_y + rise * sinf(3.14159f * t * 0.7f) - droop * t * t;
		const float slope = (rise * 3.14159f * 0.7f * cosf(3.14159f * t * 0.7f) - 2 * droop * t) / length;
		float width = width0 * sinf(3.14159f * SDL_min(0.08f + t * 1.07f, 1.0f));
		width *= steps < STEPS ? 0.8f : (i & 1) ? 0.6f : 1.0f;
		const float px = cx + dx * out, pz = dz * out;
		const float up[3] = { -dx * slope, 1, -dz * slope };  // (across x along)
		const float n_left[3] = { up[0] + 0.6f * side[0], up[1], up[2] + 0.6f * side[2] };
		const float n_right[3] = { up[0] - 0.6f * side[0], up[1], up[2] - 0.6f * side[2] };
		const float along = tone * (0.8f + 0.35f * t);  // its foot under the fronds above it
		const float rib[3] = { leaf[0] * along * 1.55f, leaf[1] * along * 1.3f, leaf[2] * along * 0.95f };
		const float blade[3] = { leaf[0] * along * 0.72f, leaf[1] * along * 0.78f, leaf[2] * along * 0.78f };
		mid[i] = plant_vertex(b, px, y + 0.04f, pz, up, rib);
		left[i] = plant_vertex(b, px + side[0] * width, y - 0.45f * width, pz + side[2] * width, n_left, blade);
		right[i] = plant_vertex(b, px - side[0] * width, y - 0.45f * width, pz - side[2] * width, n_right, blade);
	}
	for (int i = 0; i < steps; ++i)
	{
		plant_triangle(b, mid[i], left[i], left[i + 1]);
		plant_triangle(b, mid[i], left[i + 1], mid[i + 1]);
		plant_triangle(b, mid[i], mid[i + 1], right[i + 1]);
		plant_triangle(b, mid[i], right[i + 1], right[i]);
	}
}

// A palm: a leaning, tapering trunk with rings; a crown of two tiers of fronds, the lower long, drooping and dark,
// the upper short, upright and light, round a dark heart with its nuts (unit: the crown's radius). Until 2026-12-19
// one tier of flat strips in one green, all facing up: from above "uniformly green stars" (the QA report).
// `far`: 1, 2 simpler and simpler ones, for far off.
static void build_palm(PlantBuilder *b, const B3DVegetation *veg, int far)
{
	float leaf[3], trunk[3], dark[3];
	linear_rgb(veg->colors[0], 1.15f, leaf);
	linear_rgb(veg->colors[1], 1.0f, trunk);
	for (int k = 0; k < 3; ++k)
		dark[k] = trunk[k] * 0.7f;
	enum { SIDES = 6, RINGS = 7 };
	const float top_y = 1.55f, lean = 0.3f;
	const int sides = far != 0 ? 3 : SIDES, rings = far == 0 ? RINGS : far == 1 ? 3 : 2, steps = far == 0 ? 9 : far == 1 ? 4 : 2;
	Uint32 ring[RINGS][SIDES];
	for (int r = 0; r < rings; ++r)
	{
		const float t = r / (float)(rings - 1);
		const float cx = lean * t * t, cy = top_y * t, radius = 0.11f - 0.05f * t;
		for (int s = 0; s < sides; ++s)
		{
			const float a = 6.2831853f * s / sides;
			const float n[3] = { cosf(a), 0, sinf(a) };
			ring[r][s] = plant_vertex(b, cx + radius * cosf(a), cy, radius * sinf(a), n, (r & 1) ? trunk : dark);
		}
	}
	for (int r = 0; r + 1 < rings; ++r)
		for (int s = 0; s < sides; ++s)
		{
			const int s2 = (s + 1) % sides;
			plant_triangle(b, ring[r][s], ring[r + 1][s], ring[r + 1][s2]);
			plant_triangle(b, ring[r][s], ring[r + 1][s2], ring[r][s2]);
		}
	enum { LOWER = 7, UPPER = 6 };
	Uint32 seed = 1234;
	for (int f = 0; f < LOWER; ++f)
	{
		const float a = 6.2831853f * (f + 0.3f * plant_random(&seed)) / LOWER;
		const float length = 1.12f + 0.28f * plant_random(&seed);
		palm_frond(b, steps, leaf, lean, top_y - 0.06f, a, length, 0.2f, 0.7f + 0.3f * plant_random(&seed), 0.2f, 0.8f);
	}
	for (int f = 0; f < UPPER; ++f)
	{
		const float a = 6.2831853f * (f + 0.5f + 0.3f * plant_random(&seed)) / UPPER;
		const float length = 0.68f + 0.24f * plant_random(&seed);
		palm_frond(b, steps, leaf, lean, top_y, a, length, 0.36f, 0.35f + 0.2f * plant_random(&seed), 0.16f, 1.1f);
	}
	if (far != 0)
		return;
	// The heart the fronds grow from, and three nuts under it.
	float heart[3], nut[3];
	for (int k = 0; k < 3; ++k)
	{
		heart[k] = trunk[k] * 0.55f + leaf[k] * 0.25f;
		nut[k] = trunk[k] * 0.45f;
	}
	const float up[3] = { 0, 1, 0 };
	const Uint32 tip = plant_vertex(b, lean, top_y + 0.2f, 0, up, heart);
	Uint32 rim[SIDES];
	for (int s = 0; s < SIDES; ++s)
	{
		const float a = 6.2831853f * s / SIDES;
		const float n[3] = { cosf(a), 0.6f, sinf(a) };
		rim[s] = plant_vertex(b, lean + 0.15f * cosf(a), top_y - 0.02f, 0.15f * sinf(a), n, heart);
	}
	for (int s = 0; s < SIDES; ++s)
		plant_triangle(b, tip, rim[(s + 1) % SIDES], rim[s]);
	for (int c = 0; c < 3; ++c)
	{
		const float a = 6.2831853f * (c + 0.2f) / 3;
		const float x = lean + 0.17f * cosf(a), y = top_y - 0.1f, z = 0.17f * sinf(a), r = 0.085f;
		static const float axes[6][3] = { { 1, 0, 0 }, { -1, 0, 0 }, { 0, 1, 0 }, { 0, -1, 0 }, { 0, 0, 1 }, { 0, 0, -1 } };
		Uint32 v[6];
		for (int k = 0; k < 6; ++k)
			v[k] = plant_vertex(b, x + axes[k][0] * r, y + axes[k][1] * r, z + axes[k][2] * r, axes[k], nut);
		static const int faces[8][3] = { { 2, 0, 4 }, { 2, 4, 1 }, { 2, 1, 5 }, { 2, 5, 0 },
		                                 { 3, 4, 0 }, { 3, 1, 4 }, { 3, 5, 1 }, { 3, 0, 5 } };
		for (int k = 0; k < 8; ++k)
			plant_triangle(b, v[faces[k][0]], v[faces[k][1]], v[faces[k][2]]);
	}
}

// A tree's leaf: a pointed blade from a point of its crown outwards, facing up.
static void tree_leaf(PlantBuilder *b, const float at[3], const float out[3], float length, float width, const float rgb[3],
                      const float tip_rgb[3])
{
	float across[3] = { -out[2], 0, out[0] };
	float l = sqrtf(across[0] * across[0] + across[2] * across[2]);
	if (l < 1e-3f)
	{
		across[0] = 1;
		l = 1;
	}
	across[0] /= l;
	across[2] /= l;
	float n[3] = { out[1] * across[2] - out[2] * across[1], out[2] * across[0] - out[0] * across[2],
	               out[0] * across[1] - out[1] * across[0] };
	const bool turned = n[1] < 0;
	if (turned)
		for (int k = 0; k < 3; ++k)
			n[k] = -n[k];
	float mid[3], tip[3];
	for (int k = 0; k < 3; ++k)
	{
		mid[k] = at[k] + out[k] * length * 0.45f - n[k] * width * 0.25f;  // (folded: its edges lower than its rib)
		tip[k] = at[k] + out[k] * length;
	}
	const Uint32 v0 = plant_vertex(b, at[0], at[1], at[2], n, rgb);
	const Uint32 v1 = plant_vertex(b, mid[0] + across[0] * width, mid[1], mid[2] + across[2] * width, n, rgb);
	const Uint32 v2 = plant_vertex(b, mid[0] - across[0] * width, mid[1], mid[2] - across[2] * width, n, rgb);
	const Uint32 v3 = plant_vertex(b, tip[0], tip[1], tip[2], n, tip_rgb);
	// (The side the normal is on is the front: n is out x across, or its opposite.)
	if (turned)
	{
		plant_triangle(b, v0, v1, v3);
		plant_triangle(b, v0, v3, v2);
	}
	else
	{
		plant_triangle(b, v0, v3, v1);
		plant_triangle(b, v0, v2, v3);
	}
}

// A tree or bush: a crown of four lumpy lobes, dark inside, under leaves standing out of it all over, lighter towards
// the top and at their tips (unit: the main lobe's radius, about). Until 2026-12-19 the lobes alone, nearly smooth:
// "bare green balls" beside grass drawn leaf by leaf (the critic on BOTANY, TORM and BONUS).
// `far`: 1 fewer and larger leaves on plainer lobes, 2 the lobes alone, plainer still, in the colours its leaves give the
// crown, for far off.
static void build_tree(PlantBuilder *b, const B3DVegetation *veg, int far)
{
	float leaf[3], light[3];
	linear_rgb(veg->colors[2], 1.0f, leaf);
	linear_rgb(veg->colors[3], 1.0f, light);
	static const float lobes[4][4] = { { 0, 1.0f, 0, 0.8f }, { 0.45f, 0.85f, 0.2f, 0.52f }, { -0.4f, 0.8f, 0.3f, 0.48f },
	                                   { 0.05f, 0.9f, -0.45f, 0.48f } };
	enum { SEG = 12, BANDS = 7 };
	const int seg = far == 0 ? SEG : far == 1 ? 7 : 5, bands = far == 0 ? BANDS : far == 1 ? 4 : 3;
	for (int l = 0; l < 4; ++l)
	{
		Uint32 grid[BANDS + 1][SEG];
		for (int r = 0; r <= bands; ++r)
		{
			const float phi = 3.14159f * r / bands;  // from the top down
			for (int s = 0; s < seg; ++s)
			{
				const float theta = 6.2831853f * s / seg;
				float n[3] = { sinf(phi) * cosf(theta), cosf(phi), sinf(phi) * sinf(theta) };
				Uint32 seed = (Uint32)(l * 977 + r * 131 + s * 17);
				const float bump = 1.0f + 0.14f * sinf(3 * theta + l * 1.7f) * sinf(2 * phi) + 0.16f * (plant_random(&seed) - 0.5f);
				const float radius = lobes[l][3] * bump * (far == 2 ? 1.18f : 1.0f);  // (as far as the leaves reach)
				// The inside of the crown: in the leaves' shade, a little lighter on top.
				const float up = (n[1] + 1) * 0.5f;
				float rgb[3];
				const float speckle = 0.85f + 0.3f * plant_random(&seed);
				for (int k = 0; k < 3; ++k)
					rgb[k] = far == 2 ? (leaf[k] + (light[k] - leaf[k]) * up * up) * speckle * (0.5f + 0.5f * up * up)
					                  : (leaf[k] + (light[k] - leaf[k]) * up * up * 0.5f) * speckle * (0.4f + 0.3f * up);
				grid[r][s] = plant_vertex(b, lobes[l][0] + n[0] * radius, lobes[l][1] + n[1] * radius * 0.75f,
				                          lobes[l][2] + n[2] * radius, n, rgb);
			}
		}
		for (int r = 0; r < bands; ++r)
			for (int s = 0; s < seg; ++s)
			{
				const int s2 = (s + 1) % seg;
				plant_triangle(b, grid[r][s], grid[r + 1][s2], grid[r + 1][s]);
				plant_triangle(b, grid[r][s], grid[r][s2], grid[r + 1][s2]);
			}
		// Its leaves, on its upper two thirds and round its side.
		Uint32 seed = (Uint32)(l * 7919 + 13);
		const int leaves = far == 2 ? 0 : (l == 0 ? 56 : 30) / (far == 1 ? 3 : 1);
		for (int i = 0; i < leaves; ++i)
		{
			const float phi = 3.14159f * (0.04f + 0.62f * sqrtf(plant_random(&seed)));
			const float theta = 6.2831853f * plant_random(&seed);
			const float n[3] = { sinf(phi) * cosf(theta), cosf(phi), sinf(phi) * sinf(theta) };
			const float at[3] = { lobes[l][0] + n[0] * lobes[l][3] * 0.88f, lobes[l][1] + n[1] * lobes[l][3] * 0.66f,
			                      lobes[l][2] + n[2] * lobes[l][3] * 0.88f };
			float out[3] = { n[0] + 0.5f * (plant_random(&seed) - 0.5f), n[1] * 0.6f + 0.15f + 0.3f * (plant_random(&seed) - 0.5f),
			                 n[2] + 0.5f * (plant_random(&seed) - 0.5f) };
			const float length = sqrtf(out[0] * out[0] + out[1] * out[1] + out[2] * out[2]);
			for (int k = 0; k < 3; ++k)
				out[k] /= length;
			const float size = lobes[l][3] * (0.42f + 0.3f * plant_random(&seed)) * (far == 1 ? 1.35f : 1.0f);
			const float up = (n[1] + 1) * 0.5f;
			const float tone = (0.62f + 0.5f * up * up) * (0.82f + 0.36f * plant_random(&seed));
			float rgb[3], tip_rgb[3];
			for (int k = 0; k < 3; ++k)
			{
				rgb[k] = (leaf[k] + (light[k] - leaf[k]) * up * up) * tone * 0.8f;
				tip_rgb[k] = (leaf[k] + (light[k] - leaf[k]) * SDL_min(up * up + 0.35f, 1.0f)) * tone * 1.25f;
			}
			tree_leaf(b, at, out, size, size * 0.36f, rgb, tip_rgb);
		}
	}
}

// A clump of grass: blades from the ground, leaning out (unit: the blades' height).
static void build_grass(PlantBuilder *b, const B3DVegetation *veg)
{
	float base[3], tip[3];
	linear_rgb(veg->colors[4], 1.0f, base);
	linear_rgb(veg->colors[5], 1.0f, tip);
	Uint32 seed = 99;
	for (int i = 0; i < 7; ++i)
	{
		const float a = 6.2831853f * plant_random(&seed), r = 0.3f * plant_random(&seed);
		const float x = cosf(a) * r, z = sinf(a) * r;
		const float h = 0.6f + 0.4f * plant_random(&seed), lean = 0.25f + 0.3f * plant_random(&seed);
		const float facing = 6.2831853f * plant_random(&seed);
		const float wx = cosf(facing) * 0.09f, wz = sinf(facing) * 0.09f;
		const float n[3] = { -wz, 0.3f, wx };
		const float mid_rgb[3] = { (base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2, (base[2] + tip[2]) / 2 };
		const Uint32 b0 = plant_vertex(b, x - wx, 0, z - wz, n, base);
		const Uint32 b1 = plant_vertex(b, x + wx, 0, z + wz, n, base);
		const Uint32 m0 = plant_vertex(b, x + cosf(a) * lean * 0.4f - wx * 0.7f, h * 0.55f, z + sinf(a) * lean * 0.4f - wz * 0.7f, n, mid_rgb);
		const Uint32 m1 = plant_vertex(b, x + cosf(a) * lean * 0.4f + wx * 0.7f, h * 0.55f, z + sinf(a) * lean * 0.4f + wz * 0.7f, n, mid_rgb);
		const Uint32 t0 = plant_vertex(b, x + cosf(a) * lean, h, z + sinf(a) * lean, n, tip);
		plant_triangle(b, b0, b1, m1);
		plant_triangle(b, b0, m1, m0);
		plant_triangle(b, m0, m1, t0);
	}
}

// The plants in their colours, or tinted as the ground is (tint_hue >= 0: b3d_tint_overlay; TIME WAR's
// palms under its blue): the hue's palette colour at the brightness halfway between theirs and the tint's, or at their
// own (tint_brightness < 0: the level's water filter, SAVARA II's night).
void make_plant_meshes(const B3DVegetation *veg, int tint_hue, int tint_brightness, const Uint32 colors[256])
{
	const int tint = tint_hue < 0 ? -1 : (tint_hue + 1) * 16 + tint_brightness;
	if (plant_meshes.generation == b3d_map_generation + 1 && plant_meshes.tint == tint)
		return;
	plant_meshes.generation = b3d_map_generation + 1;
	plant_meshes.tint = tint;
	B3DVegetation tinted = *veg;
	for (int c = 0; c < B3D_PLANT_KINDS * 2 && tint_hue >= 0; ++c)
	{
		const Uint8 *rgb = veg->colors[c];
		const int brightness = (int)((0.299f * rgb[0] + 0.587f * rgb[1] + 0.114f * rgb[2]) / 255.0f * 15.0f + 0.5f);
		memcpy(tinted.colors[c], &colors[(tint_hue << 4) | (tint_brightness < 0 ? brightness : (brightness + tint_brightness) / 2)], 3);
	}
	veg = &tinted;
	static V3DVertex vertices[PLANT_VERTICES];
	static Uint32 indices[PLANT_VERTICES * 6];
	const float length = sqrtf(sun_direction[0] * sun_direction[0] + sun_direction[1] * sun_direction[1] +
	                           sun_direction[2] * sun_direction[2]);
	for (int k = 0; k < 3 * B3D_PLANT_KINDS; ++k)
	{
		const int kind = k % B3D_PLANT_KINDS, far = k / B3D_PLANT_KINDS;
		BTBHGPUCustomMesh **mesh = far == 0 ? &plant_meshes.meshes[kind] : &plant_meshes.far_meshes[far - 1][kind];
		if (*mesh != NULL)
			btbh_gpu_custom_mesh_destroy(*mesh);
		*mesh = NULL;
		if (far != 0 && kind == B3D_GRASS)
			continue;
		PlantBuilder b = { vertices, indices, 0, 0,
		                   { -sun_direction[0] / length, -sun_direction[1] / length, -sun_direction[2] / length } };
		if (kind == B3D_PALM)
			build_palm(&b, veg, far);
		else if (kind == B3D_TREE)
			build_tree(&b, veg, far);
		else
			build_grass(&b, veg);
		if (b.ic == 0)
			continue;
		BTBHGPUCustomMeshReport report;
		*mesh = btbh_gpu_window_custom_mesh_create(window, vertices, (uint32_t)(b.vc * sizeof(V3DVertex)), (uint32_t)b.vc, indices,
		                                           (uint32_t)b.ic, &report);
		if (*mesh == NULL)
			fprintf(stderr, "warning: plant mesh: %s\n", report.message);
	}
}

static float terrain_height_at(const B3DTerrain *t, float mx, float my)
{
	const float fx = mx / t->sample, fy = my / t->sample;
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

// A background's plants (B3DVegetation.set 2 or 3: HARVEST's woods and meadows on background 3, over its machinery),
// standing on its plane as drawn flat, for the stretch the camera sees, cleared round the enemies on it. The plant
// meshes are made (make_plant_meshes).
static void add_plane_plants(const L3DFrame *frame, const B3DVegetation *veg, const Camera3D *camera, const float *heights,
                             int *instance_count, int *batch_count)
{
	const L3DBackground *background = NULL;
	for (int i = 0; i < frame->background_count; ++i)
		if (frame->backgrounds[i].set == veg->set)
			background = &frame->backgrounds[i];
	float ox, oy;  // where the map's corner is on the screen (the map moves as a whole)
	if (background == NULL || !b3d_screen_point(background, 0.0f, 0.0f, &ox, &oy))
		return;
	// On a solid (one with a terrain: HARVEST's woods stand up from its meadow), at its top as it is drawn.
	const B3DTerrain *solid = terrain_background(frame, background) ? frame_terrains[veg->set] : NULL;
	const float height = solid != NULL ? solid_height(frame, background, heights[background->layer] - TILE_BELOW_LAYER)
	                                   : heights[background->layer];
	float rect[4];
	plane_footprint(camera, height, rect);
	if (rect[0] > rect[2])
		return;

	// Not under the enemies on it (background 3's ride it, among the top enemies): a circle round each.
	enum { MAX_CLEARINGS = 128 };
	float clearings[MAX_CLEARINGS][3];
	int clearing_count = 0;
	const L3DLayerType riders = veg->set == 3 ? L3D_TOP_ENEMY : L3D_GROUND_ENEMY;
	for (int o = 0; o < frame->object_count && clearing_count < MAX_CLEARINGS; ++o)
	{
		const L3DObject *object = &frame->objects[o];
		if (object->layer != riders)
			continue;
		const M3DModel *model = object->model >= 0 && object->model < m3d_model_count ? &m3d_models[object->model] : NULL;
		const float radius = (model != NULL && model->size > 0 ? model->size / 2.0f : 13.0f) + 3.0f;
		clearings[clearing_count][0] = object->x;
		clearings[clearing_count][1] = object->y;
		clearings[clearing_count][2] = radius * radius;
		++clearing_count;
	}

	const int first_row = SDL_max((int)floorf((rect[1] - oy) / B3D_TILE_H) - 1, 0);
	const int last_row = SDL_min((int)floorf((rect[3] - oy) / B3D_TILE_H) + 1, veg->rows - 1);
	for (int kind = 0; kind < B3D_PLANT_KINDS && *batch_count < MAX_BATCHES; ++kind)
	{
		if (plant_meshes.meshes[kind] == NULL)
			continue;
		const int first = *instance_count;
		for (int i = first_row <= last_row ? veg->row_start[first_row] : 0;
		     first_row <= last_row && i < veg->row_start[last_row + 1] && *instance_count < MAX_INSTANCES; ++i)
		{
			const B3DPlant *p = &veg->plants[i];
			const float x = ox + p->x, y = oy + p->y;
			if (p->kind != kind || x < rect[0] - 8 || x > rect[2] + 8)
				continue;
			bool cleared = false;
			for (int c = 0; c < clearing_count && !cleared; ++c)
			{
				const float dx = x - clearings[c][0], dy = y - clearings[c][1];
				cleared = dx * dx + dy * dy < clearings[c][2];
			}
			if (cleared)
				continue;
			const float size = p->size / 8.0f, turn = p->turn / 256.0f * 6.2831853f;
			// The wind, as on the ground (add_background_batches).
			const float wind = sinf(glint_time * 1.6f + p->x * 0.045f + p->y * 0.03f) * 0.6f +
			                   sinf(glint_time * 3.7f + p->x * 0.11f) * 0.25f;
			const float bend = (kind == B3D_GRASS ? 0.35f : kind == B3D_PALM ? 0.05f : 0.015f) * wind;
			const float c = cosf(turn), sn = sinf(turn);
			const Mat4 base = aligned(&(Mat4){ .m = { 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, height, y, 1 } });
			// base only scales (alike on all axes) and moves.
			const float k = base.m[0] * size;
			const float rise = solid != NULL ? base.m[0] * terrain_height_at(solid, p->x, p->y) : 0.0f;
			Mat4 world = { .m = { c * k, 0, -sn * k, 0, bend * k, k, bend * 0.4f * k, 0, sn * k, 0, c * k, 0,
			                      base.m[12], base.m[13] + rise, base.m[14], 1 } };
			if (solid == NULL && solid_place_count > 0 && under_solid(world.m[12], world.m[14]))
				continue;
			write_instance_world(instances + *instance_count * 24, &world, p->shade / 128.0f);
			motion_key(instances + *instance_count * 24, MOTION_PLANE_PLANT, (Uint32)veg->set << 24 | (Uint32)i);
			++*instance_count;
		}
		if (*instance_count == first)
			continue;
		terrain_batch[*batch_count] = true;  // they cast shadows
		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = plant_meshes.meshes[kind];
		b->first_instance = first;
		b->instance_count = (uint32_t)(*instance_count - first);
		b->albedo_texture = white_texture;
		dim_tiles(b);
		b->unlit_enabled = 1;
		b->ssao_mode = kind == B3D_GRASS ? BTBH_GPU_SCENE_SSAO_RECEIVE_ONLY : BTBH_GPU_SCENE_SSAO_FULL;
	}
}

// A terrain's row of tiles to draw.
typedef struct
{
	int set, map_row;
	float x, z, height, hole_depth;
	int page;
	float brightness;
	bool hd;     // with the HD tiles (terrain_row_hd)
	bool solid;  // a solid's (background 2 or 3)
	bool over;   // the game draws it over the player (over_solid)
	Uint8 phase; // the background's draw phase
} TerrainRowDraw;

static TerrainRowDraw terrain_row_draws[MAX_TERRAIN_ROW_DRAWS];  // the frame's
static int terrain_row_count = 0;

static const TerrainRowMesh *row_meshes(const TerrainRowDraw *row)
{
	return terrain_row_mesh(frame_terrains[row->set], row->set, row->map_row, row->hole_depth,
	                        row->solid ? solid_cover_depth(row->height) : 0.0f);
}

// A batch of a terrain row: all of it, or a solid's lid or cover; NULL when there is no room for more.
static BTBHGPUSceneGeometryBatch *add_row_batch(const TerrainRowDraw *row, BTBHGPUCustomMesh *mesh, int *instance_count,
                                                int *batch_count)
{
	if (mesh == NULL || *instance_count >= MAX_INSTANCES || *batch_count >= MAX_BATCHES)
		return NULL;
	const Mat4 transform = mat4_translation(row->x, row->height, row->z);
	write_instance(instances + *instance_count * 24, &transform, row->brightness);
	motion_shift_set(instances + *instance_count * 24, &transform, row->set);
	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = mesh;
	b->first_instance = (*instance_count)++;
	b->instance_count = 1;
	b->albedo_texture = row->hd ? terrain_rings[row->set].hd : terrain_rings[row->set].texture;
	dim_tiles(b);
	b->unlit_enabled = 1;
	b->alpha_cutoff = 0.5f;
	if (terrain_rings[row->set].water != NULL)
		set_glints(b, terrain_rings[row->set].water);
	else if (settings3d.effects)
		b->normal_scale = -BACKGROUND_RELIEF;  // the relief the lights bring out (see set_glints)
	return b;
}

// The covers of one solid, the one drawn in `phase` (only its tops: lids). over: by depth with what
// has been drawn, not only where no cover has been. mark: their pixels are marked (SOLID_STENCIL). again: only where
// they show already.
static void add_solid_cover(int phase, bool lids, bool over, bool mark, bool again, int *instance_count, int *batch_count)
{
	for (int r = 0; r < terrain_row_count; ++r)
	{
		const TerrainRowDraw *row = &terrain_row_draws[r];
		const TerrainRowMesh *meshes = row->solid && row->phase == phase ? row_meshes(row) : NULL;
		BTBHGPUSceneGeometryBatch *b =
			meshes != NULL ? add_row_batch(row, lids ? meshes->lid : meshes->cover, instance_count, batch_count) : NULL;
		if (b == NULL)
			continue;
		if (!over)
			not_on_solids(b);
		if (mark)
			b->stencil_reference = SOLID_STENCIL;
		if (again)
			b->depth_compare = BTBH_GPU_SCENE_DEPTH_EQUAL;
	}
}

// The covers of the frame's solids (Draw groups, render_gpu_terrain.c), their pixels marked (SOLID_STENCIL): the ones
// the game draws last first, each where none has been, and only the tops of those over another: their walls come after,
// by depth, so they end at the top of the rock they stand on. The renderer has no pipeline that tests the stencil and
// writes it, so what is drawn where none has been is drawn once more where it shows, marking.
static void add_solid_covers(int *instance_count, int *batch_count)
{
	int phases[L3D_MAX_BACKGROUNDS], count = 0;  // the last first
	for (int below = 256; count < L3D_MAX_BACKGROUNDS;)
	{
		int phase = -1;
		for (int r = 0; r < terrain_row_count; ++r)
			if (terrain_row_draws[r].solid && terrain_row_draws[r].phase < below)
				phase = SDL_max(phase, terrain_row_draws[r].phase);
		if (phase < 0)
			break;
		phases[count++] = below = phase;
	}
	for (int i = 0; i < count; ++i)
	{
		const bool lids = i < count - 1;
		if (i > 0)
			add_solid_cover(phases[i], lids, false, false, false, instance_count, batch_count);
		add_solid_cover(phases[i], lids, true, true, i > 0, instance_count, batch_count);
	}
	for (int i = 0; i < count - 1; ++i)
		add_solid_cover(phases[i], false, true, true, false, instance_count, batch_count);
}

// The tops of solids the game draws over the player, marked for what flies under them (DRAW_UNDER_OVER_SOLIDS).
void add_over_solid_marks(int *instance_count, int *batch_count)
{
	for (int r = 0; r < terrain_row_count; ++r)
	{
		const TerrainRowDraw *row = &terrain_row_draws[r];
		const TerrainRowMesh *meshes = row->over ? row_meshes(row) : NULL;
		BTBHGPUSceneGeometryBatch *b = meshes != NULL ? add_row_batch(row, meshes->lid, instance_count, batch_count) : NULL;
		if (b != NULL)
			b->stencil_reference = OVER_SOLID_STENCIL;
	}
}

void add_background_batches(const L3DFrame *frame, const bool *composed, const Camera3D *camera,
                                   const float *heights, const Uint32 colors[256], int *instance_count, int *batch_count)
{
	cloud_tile_count = 0;
	cloud_ground_top = -1e9f;
	cloud_solid_count = 0;
	terrain_row_count = 0;
	if (clip_log_on())
		clip_surface_count = 0;
	if (frame->background_count == 0)
		return;
	++tile_frame;
	const bool relief_ground = relief_frame(frame, composed) && frame_terrains[1] == NULL;
	static B3DTile tiles[MAX_TILES];
	static float tile_height[MAX_TILES];
	static int tile_key[MAX_TILES];
	static Uint8 tile_set[MAX_TILES];  // (the map it scrolls with, for FSR 3's motion)
	const int capacity = SDL_min(MAX_TILES, MAX_INSTANCES - *instance_count);
	int tile_count = 0;

	// TYR3D_BACKGROUNDS: which maps get tiles, e.g. "13" for backgrounds 1 and 3 (default all).
	const char *only = SDL_getenv("TYR3D_BACKGROUNDS");

	// A blended background opaque all over tints a ground of terrain instead (b3d_tint_overlay).
	int tint_set = 0, tint_brightness = 0;
	Uint8 tint_hue = 0;
	for (int i = 0; i < frame->background_count && b3d_terrain_ground; ++i)
	{
		const L3DBackground *b = &frame->backgrounds[i];
		if (b->set > 1 && b->blend && !water_overlay(b) && !cloud_background(b, composed[i]) &&
		    b3d_tint_overlay(b->set, &tint_hue, &tint_brightness))
			tint_set = b->set;
	}

	// (A background composed on the CPU keeps the palette's colours, and so do the tiles that go on beyond it.)
	ground_chroma = -1;
	for (int i = 0; i < frame->background_count; ++i)
		if (composed[i])
			ground_chroma = 0;

	for (int i = 0; i < frame->background_count; ++i)
	{
		const L3DBackground *background = &frame->backgrounds[i];
		if (only != NULL && SDL_strchr(only, '0' + background->set) == NULL)
			continue;
		// (An empty map shows nothing; blended, its blank tiles would darken all under it.)
		if (b3d_map_empty(background->set))
			continue;
		if (water_overlay(background) || background->set == tint_set)
			continue;
		// A composed (filtered) background covers only so much; its tiles, in the filters' colours,
		// go on beyond it, a little below so that the composed image wins where it is.
		float height = heights[background->layer] - TILE_BELOW_LAYER - (composed[i] ? 0.1f : 0.0f);
		const bool solid = background->set > 1 && terrain_background(frame, background) && background != lift_ground;
		if (solid)
			height = solid_height(frame, background, height);
		note_cloud_ground(frame, background, height, solid, relief_ground && background->set == 1);  // (the clouds stay above)
		const float shift = background_speed[background->set & 3] * ahead;
		float rect[4];
		plane_footprint(camera, height, rect);
		// Ground of terrain below its plane (sunken ground, chasms) shows further up the level at the
		// window's top edge. Its rows are drawn aligned at the plane's height (aligned(): x, y and z
		// scaled about the plane), so its lowest ground is that much lower in the world.
		// Raised ground likewise shows further down the level at the window's bottom edge (its rows are seen
		// higher up the window than the plane's: without the rows below, the window's bottom showed black, 1:41).
		const B3DTerrain *ground = background == lift_ground ? lift_terrain : NULL;
		const float deepest = ground == NULL ? 0.0f
		                                     : SDL_max(ground->hole_count > 0 ? TERRAIN_HOLE_DEPTH : 0.0f, (float)-ground->lowest);
		const float highest = ground == NULL ? 0.0f : (float)SDL_max(ground->highest, 0);
		for (int side = 0; side < 2; ++side)
		{
			const float by = side == 0 ? -deepest : highest;
			if (by == 0)
				continue;
			const float k = align_scale(height);
			float low[4];
			plane_footprint_world(camera, height + by * k, align.cz + (-BACKGROUND_AHEAD - align.cz) * k, low);
			if (low[0] <= low[2])
			{
				low[0] = align.cx + (low[0] - align.cx) / k;
				low[2] = align.cx + (low[2] - align.cx) / k;
				low[1] = align.cz + (low[1] - align.cz) / k;
				low[3] = align.cz + (low[3] - align.cz) / k;
				if (rect[0] > rect[2])
					memcpy(rect, low, sizeof(low));
				else
					for (int c = 0; c < 4; ++c)
						rect[c] = c < 2 ? SDL_min(rect[c], low[c]) : SDL_max(rect[c], low[c]);
			}
		}
		if (rect[0] > rect[2])
			continue;
		rect[1] -= shift;  // what has scrolled into view
		rect[3] -= shift;
		if (clip_log_on() && clip_surface_count < L3D_MAX_BACKGROUNDS)  // (what is drawn where, for log_clipping)
		{
			const bool terrain = terrain_background(frame, background);
			clip_surfaces[clip_surface_count++] = (ClipSurface){
				background, terrain ? frame_terrains[background->set] : NULL, height, terrain_hole_depth(solid, height), shift,
				cloud_background(background, composed[i]) };
		}

		b3d_tile_is_cloud(background->set, 0);  // classifies the set's tiles (logged with TYR3D_LOG_CLOUDS)
		// Tiles take the colours the game gives them through blending and the level's filters.
		Uint8 remap[256];
		Uint32 page_colors[256];
		if (solid)
			b3d_effect_remap(background, remap);
		else
			b3d_tile_remap(background, remap);
		for (int c = 0; c < 256; ++c)
			page_colors[c] = background->set == 1 && tint_set != 0
			                     ? colors[(tint_hue << 4) | (((remap[c] & 0x0f) + tint_brightness) / 2)]
			                     : colors[remap[c]];
		if (under_lava(background) && !(background->set == 1 && tint_set != 0))
			lava_colors(remap, colors, page_colors);
		grade_ground(background->set, page_colors);
		// The game clears the screen to colour 0 under background 1; a filter that recolours it
		// shows there too (lava, ice), and so does a ground of terrain over stars with no holes for
		// them (no black space, only dark specks: MINERS's lava), black as the empty space it is.
		const bool ground_zero = background->set == 1 && (remap[0] != 0 || stars_covered() || tint_set != 0);
		if (background->set == 1 && remap[0] == 0 && stars_covered() && tint_set == 0)
		{
			static const Uint8 black[4] = { 0, 0, 0, 255 };
			memcpy(&page_colors[0], black, 4);
		}
		// Where the ground's terrain has holes nothing is drawn: the empty space is in colour 0 as the filters make it
		// (BRAINIAC's void: slate under its ice, dark red under its lava).
		if (background->set == 1)
			void_index = tint_set != 0 ? (Uint8)((tint_hue << 4) | (((remap[0] & 0x0f) + tint_brightness) / 2)) : remap[0];
		const int page = tile_page(page_colors, ground_zero);

		const int first = tile_count;
		tile_count += b3d_collect_tiles(background, ground_zero, rect[0], rect[1], rect[2], rect[3],
		                                tiles + tile_count, capacity - tile_count);
		// Cloud tiles are clouds (add_cloud_batches), taken over the view and a margin round it.
		if (cloud_background(background, composed[i]))
		{
			memcpy(cloud_page_colors[background->set], page_colors, sizeof(page_colors));
			int kept = first;
			for (int t = first; t < tile_count; ++t)
			{
				const int tile = tiles[t].cell % B3D_TILES_PER_SET;
				if (tiles[t].cell < B3D_CELLS && tiles[t].cell / B3D_TILES_PER_SET + 1 == background->set &&
				    b3d_tile_is_cloud(background->set, tile))
					continue;
				tiles[kept++] = tiles[t];
			}
			tile_count = kept;
			collect_cloud_tiles(background, rect, cloud_base(heights, background->layer) - (heights[0] + 0.15f) + 30.0f);
		}
		// Terrain: the map's rows are meshes (the tiles beyond its columns stay tiles).
		if (terrain_background(frame, background))
		{
			const B3DTerrain *terrain = frame_terrains[background->set];
			TerrainRing *ring = terrain_ring(terrain, background->set, page_colors, ground_zero);
			const float hole_depth = terrain_hole_depth(solid, height);
			const int columns = (terrain->width - 1) / (B3D_TILE_W / terrain->sample);
			int kept = first;
			for (int t = first; t < tile_count; ++t)
			{
				const int column = tiles[t].map_column + terrain->side_columns;
				if (column < 0 || column >= columns)
				{
					tiles[kept++] = tiles[t];
					continue;
				}
				// (A short loop shows the same row of the map more than once: TIME WAR's pillars.)
				bool seen = false;
				for (int r = 0; r < terrain_row_count && !seen; ++r)
					seen = terrain_row_draws[r].set == background->set && terrain_row_draws[r].map_row == tiles[t].map_row &&
					       fabsf(terrain_row_draws[r].z - (tiles[t].z + shift)) < 0.5f * B3D_TILE_H;
				if (seen || terrain_row_count == (int)COUNTOF(terrain_row_draws))
					continue;
				float brightness = 1.0f;
				const float distance = -(tiles[t].z + shift);
				if (distance > BACKGROUND_AHEAD - BACKGROUND_FADE)
					brightness = SDL_max(0.0f, (BACKGROUND_AHEAD - distance) / BACKGROUND_FADE);
				if (ring == NULL)
					continue;
				// The row and the one below it (that its bottom edge filters into).
				terrain_ring_row(ring, terrain, background->set, tiles[t].map_row, page_colors);
				terrain_ring_row(ring, terrain, background->set, tiles[t].map_row + 1, page_colors);
				terrain_row_draws[terrain_row_count++] = (TerrainRowDraw){
					background->set, tiles[t].map_row, tiles[t].x - column * B3D_TILE_W, tiles[t].z + shift, height, hole_depth,
					page, brightness, terrain_row_hd(ring, tiles[t].map_row), solid,
					solid && over_solid(frame, background), background->phase };
			}
			tile_count = kept;
		}
		for (int t = first; t < tile_count; ++t)
		{
			tiles[t].z += shift;
			tile_height[t] = height;
			tile_set[t] = (Uint8)background->set;
			// Batch key: atlas page and cell, mirrored, fading.
			// Terrain: background 1's tiles, not mirrored, when the frame's ground is terrain.
			const bool relief = relief_ground && background->set == 1 && !tiles[t].flipped &&
			                    tiles[t].cell < B3D_CELLS && relief_mesh(tiles[t].cell) != NULL;
			tile_key[t] = (((page * B3D_ATLAS_CELLS + tiles[t].cell) * 2 + tiles[t].flipped) * 3 + tiles[t].fade + 1) * 2 +
			              relief;
		}
	}

	enum { KEYS = TILE_PAGES * B3D_ATLAS_CELLS * 12 };
	static int key_count[KEYS], key_next[KEYS];
	memset(key_count, 0, sizeof(key_count));
	for (int t = 0; t < tile_count; ++t)
		++key_count[tile_key[t]];
	int next = *instance_count;
	for (int key = 0; key < KEYS; ++key)
	{
		key_next[key] = next;
		next += key_count[key];
	}

	for (int t = 0; t < tile_count; ++t)
	{
		const B3DTile *tile = &tiles[t];

		// Fade out towards the furthest drawn row.
		float brightness = tile->brightness;
		const float ahead = -tile->z;
		if (ahead > BACKGROUND_AHEAD - BACKGROUND_FADE)
			brightness *= SDL_max(0.0f, (BACKGROUND_AHEAD - ahead) / BACKGROUND_FADE);

		Mat4 transform = mat4_identity();
		transform.m[0] = B3D_TILE_W;
		transform.m[10] = B3D_TILE_H;
		transform.m[12] = tile->x;
		transform.m[13] = tile_height[t];
		transform.m[14] = tile->z;
		float *instance = instances + key_next[tile_key[t]]++ * 24;
		write_instance(instance, &transform, brightness);
		motion_shift_set(instance, &transform, tile_set[t]);
		// TYR3D_DEBUG_TILES: flat tiles of backgrounds 2 (magenta) and 3 (cyan) show up.
		static int debug_tiles = -1;
		if (debug_tiles < 0)
			debug_tiles = SDL_getenv("TYR3D_DEBUG_TILES") != NULL;
		if (debug_tiles && tile->cell < B3D_CELLS && tile->cell / B3D_TILES_PER_SET + 1 >= 2)
			instance[tile->cell / B3D_TILES_PER_SET + 1 == 2 ? 17 : 16] = 0;
	}

	const float atlas_h = (float)(B3D_ATLAS_H * TILE_PAGES);
	for (int key = 0; key < KEYS; ++key)
	{
		if (key_count[key] == 0 || *batch_count >= MAX_BATCHES)
			continue;
		const bool relief = (key & 1) != 0;
		const int tile_key_value = key / 2;
		const int fade = tile_key_value % 3 - 1;
		const bool flipped = (tile_key_value / 3 & 1) != 0;
		const int cell = tile_key_value / 6 % B3D_ATLAS_CELLS, page = tile_key_value / 6 / B3D_ATLAS_CELLS;
		int ox, oy;
		b3d_cell_origin(cell, &ox, &oy);
		oy += page * B3D_ATLAS_H;

		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = relief ? relief_mesh(cell) : fade == 0 ? quad_mesh : fade_meshes[fade > 0];
		b->first_instance = key_next[key] - key_count[key];
		b->instance_count = key_count[key];
		const bool hd = tile_pages[page].hd && hd_ready();
		b->albedo_texture = hd ? tile_atlas_hd : tile_atlas;
		dim_tiles(b);
		const float inset = tile_inset() / (hd ? hd_scale : 1);  // (half a pixel of the atlas texture)
		b->uv_scale_x = (flipped ? -1.0f : 1.0f) * (B3D_TILE_W - 2 * inset) / B3D_ATLAS_W;
		b->uv_scale_y = (B3D_TILE_H - 2 * inset) / atlas_h;
		b->uv_offset_x = (ox + (flipped ? B3D_TILE_W - inset : inset)) / B3D_ATLAS_W;
		b->uv_offset_y = (oy + inset) / atlas_h;
		b->unlit_enabled = 1;
		b->alpha_cutoff = 0.5f;
		b->ssao_mode = relief ? BTBH_GPU_SCENE_SSAO_FULL : BTBH_GPU_SCENE_SSAO_RECEIVE_ONLY;
		set_glints(b, tile_water);
	}
	*instance_count = next;

	// The terrain's rows. (Their textures hold terrain_ring_rows() rows: more drawn at once would
	// take turns in the ring's slots every frame.)
	{
		static bool warned = false;
		for (int set = 1; set <= B3D_SETS && !warned; ++set)
		{
			int lo = 1 << 30, hi = -1;
			for (int r = 0; r < terrain_row_count; ++r)
				if (terrain_row_draws[r].set == set)
				{
					lo = SDL_min(lo, terrain_row_draws[r].map_row);
					hi = SDL_max(hi, terrain_row_draws[r].map_row + 1);  // (and the row below it)
				}
			if (hi >= lo && hi - lo + 1 > terrain_ring_rows())
			{
				fprintf(stderr, "warning: terrain: %d rows drawn at once, the ring holds %d\n", hi - lo + 1, terrain_ring_rows());
				warned = true;
			}
		}
	}
	// Solids over the ground (backgrounds 2 and 3 drawn as solids, over the ground's enemies): their covers first, each
	// marking its pixels, then the ground, its plants and what is left of the solids (their walls below the ground's
	// plane, in sunken ground), not drawn there. Plants under solids aren't drawn at all.
	add_solid_covers(instance_count, batch_count);
	solid_place_count = 0;
	bool solids = false;
	for (int r = 0; r < terrain_row_count; ++r)
	{
		const TerrainRowDraw *row = &terrain_row_draws[r];
		solids |= row->solid;
		if (row->solid && solid_place_count < (int)COUNTOF(solid_places))
			note_solid_place(&solid_places[solid_place_count++], frame_terrains[row->set], row->x, row->z, row->height,
			                 row->map_row);
	}
	for (int r = 0; r < terrain_row_count; ++r)
	{
		const TerrainRowDraw *row = &terrain_row_draws[r];
		const TerrainRowMesh *meshes = row_meshes(row);
		BTBHGPUSceneGeometryBatch *b = meshes != NULL ? add_row_batch(row, meshes->mesh, instance_count, batch_count) : NULL;
		if (b == NULL)
			continue;
		terrain_batch[b - batches] = true;
		if (solids)
			not_on_solids(b);
	}

	// The ground's plants, on the rows drawn (or a background's, on its plane: add_plane_plants).
	const B3DVegetation *veg = frame_terrains[1] != NULL || b3d_map_hash(2) != 0 || b3d_map_hash(3) != 0 ? b3d_vegetation() : NULL;
	if (veg == NULL || !m3d_enabled || (veg->set == 1 && frame_terrains[1] == NULL))
		return;
	// (The filters over the ground turn what it paints another hue, its plants too.)
	int plant_hue = tint_set != 0 ? tint_hue : -1, plant_brightness = tint_brightness;
	for (int b = 0; b < frame->background_count && plant_hue < 0; ++b)
		if (frame->backgrounds[b].set == veg->set && frame->backgrounds[b].effect_count > 0)
		{
			Uint8 remap[256];
			b3d_effect_remap(&frame->backgrounds[b], remap);
			if (remap[0x17] != 0x17)
			{
				plant_hue = remap[0x17] >> 4;
				plant_brightness = -1;
			}
		}
	make_plant_meshes(veg, plant_hue, plant_brightness, colors);
	if (veg->set != 1)
	{
		add_plane_plants(frame, veg, camera, heights, instance_count, batch_count);
		return;
	}
	const B3DTerrain *ground = frame_terrains[1];

	// No plants under ground enemies that move over the map, where they are now (the vegetation tool
	// keeps them off the models' footprints where enemies and stand-ins stand still): a circle round each,
	// in the map's pixels; and a smaller one, within its footprint, under those that haven't moved yet (TORM's
	// scarabs stand a while before they go).
	enum { MAX_CLEARINGS = 128 };
	float clearings[MAX_CLEARINGS][3];
	int clearing_count = 0;
	for (int o = 0; o < frame->object_count && clearing_count < MAX_CLEARINGS; ++o)
	{
		const L3DObject *object = &frame->objects[o];
		int mx, my;
		if (!ground_enemy_place(object, &mx, &my))
			continue;
		const M3DModel *model = object->model >= 0 && object->model < m3d_model_count ? &m3d_models[object->model] : NULL;
		const float half = model != NULL && model->size > 0 ? model->size / 2.0f : 13.0f;
		const float radius = moves_over_ground(object) ? half + 3.0f : half * 0.8f;
		clearings[clearing_count][0] = (float)mx;
		clearings[clearing_count][1] = (float)my;
		clearings[clearing_count][2] = radius * radius;
		++clearing_count;
	}

	for (int kind = 0; kind < B3D_PLANT_KINDS && *batch_count < MAX_BATCHES; ++kind)
	{
		if (plant_meshes.meshes[kind] == NULL)
			continue;
		const int first = *instance_count;
		for (int r = 0; r < terrain_row_count; ++r)
		{
			const TerrainRowDraw *row = &terrain_row_draws[r];
			if (row->set != 1 || row->map_row < 0 || row->map_row >= veg->rows)
				continue;
			const Mat4 row_transform = mat4_translation(row->x, row->height, row->z);
			const Mat4 base = aligned(&row_transform);
			float shift[2];  // (they scroll with the ground)
			motion_set_shift(1, &shift[0], &shift[1]);
			for (int i = veg->row_start[row->map_row]; i < veg->row_start[row->map_row + 1] && *instance_count < MAX_INSTANCES; ++i)
			{
				const B3DPlant *p = &veg->plants[i];
				if (p->kind != kind)
					continue;
				bool cleared = false;
				for (int c = 0; c < clearing_count && !cleared; ++c)
				{
					const float dx = p->x - clearings[c][0], dy = p->y - clearings[c][1];
					cleared = dx * dx + dy * dy < clearings[c][2];
				}
				if (cleared)
					continue;
				const float size = p->size / 8.0f, turn = p->turn / 256.0f * 6.2831853f;
				const float x = p->x, z = p->y - row->map_row * (float)B3D_TILE_H;
				const float h = terrain_height_at(ground, p->x, p->y);
				// The wind: gusts rolling over the map, the grass bending most.
				const float wind = sinf(glint_time * 1.6f + p->x * 0.045f + p->y * 0.03f) * 0.6f +
				                   sinf(glint_time * 3.7f + p->x * 0.11f) * 0.25f;
				const float bend = (kind == B3D_GRASS ? 0.35f : kind == B3D_PALM ? 0.05f : 0.015f) * wind;
				Mat4 local = mat4_identity();
				const float c = cosf(turn), s = sinf(turn);
				local.m[0] = c * size;
				local.m[2] = -s * size;
				local.m[8] = s * size;
				local.m[10] = c * size;
				local.m[5] = size;
				local.m[4] = bend * size;          // up bends towards +x...
				local.m[6] = bend * 0.4f * size;   // ...and a little down the screen
				local.m[12] = x;
				local.m[13] = h;
				local.m[14] = z;
				// base only scales (alike on all axes) and moves: base * local, worked out directly.
				Mat4 world;
				for (int k = 0; k < 12; ++k)
					world.m[k] = base.m[0] * local.m[k];
				world.m[12] = base.m[0] * local.m[12] + base.m[12];
				world.m[13] = base.m[0] * local.m[13] + base.m[13];
				world.m[14] = base.m[0] * local.m[14] + base.m[14];
				world.m[15] = 1;
				if (solid_place_count > 0 && under_solid(world.m[12], world.m[14]))
					continue;  // (it would stand up through the solid)
				float *instance = instances + *instance_count * 24;
				write_instance_world(instance, &world, row->brightness * p->shade / 128.0f);
				motion_shift_from(instance, &base.m[12], &row_transform, shift[0], 0, shift[1]);
				++*instance_count;
			}
		}
		if (*instance_count == first)
			continue;
		terrain_batch[*batch_count] = true;  // they cast shadows
		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = plant_meshes.meshes[kind];
		b->first_instance = first;
		b->instance_count = (uint32_t)(*instance_count - first);
		b->albedo_texture = white_texture;
		dim_tiles(b);  // (the plants' colours are the full palette's)
		b->unlit_enabled = 1;
		// (The grass's blades, small and many, would darken it all in a grain: they take the ambient occlusion only.)
		b->ssao_mode = kind == B3D_GRASS ? BTBH_GPU_SCENE_SSAO_RECEIVE_ONLY : BTBH_GPU_SCENE_SSAO_FULL;
		if (solid_place_count > 0)
			not_on_solids(b);
	}
}

/*
 * TYR3D_LOG_CLIP=1 (dev): where raised ground or a background hides part of an enemy's model that
 * should show, or shows part the game hides. In every CLIP_LOG_EVERY of the game's frames, the first
 * shown (as captured, not moved on between ticks), and in every frame dumped: each enemy drawn as a model (not volumes or the
 * side decor) has its model's triangles placed as add_object_batches draws them (lifted, turned,
 * scaled, aligned) and rasterized as the camera sees them (clip_view_model): the points of it that
 * would show with nothing else drawn. Each of those is checked, in world space as the depth test
 * checks it, against what add_background_batches drew (clip_surfaces):
 *   terrain               the ground's terrain (background 1, or a background 2 covering it): the way
 *                         from the point to the camera passes below its surface, so it hides the point
 *   bg2-solid, bg3-solid  backgrounds 2 and 3 as solids: the same
 *   ground                background 1 drawn flat: the point is below it and its pixel hides it
 *   bg2-plane, bg3-plane  backgrounds 2 and 3 drawn flat (not their clouds), the game drawing them under
 *                         the enemy: the point is below the plane and its pixel hides it
 *   bg2-over, bg3-over    the same, the game drawing them over the enemy: the point shows above the
 *                         plane where the plane has a pixel, which in the game covers the enemy
 *   float                 a ground enemy on a ground that isn't flat (terrain, or a background 2 drawn
 *                         under the ground enemies): its lowest points the camera sees (CLIP_FLOAT_BAND
 *                         of the lowest) stand higher above the ground drawn under them than they would
 *                         above a flat ground (its lift against the ground's under them, stand_ground_at);
 *                         area: the share of those points; and its gap: how far above that ground the
 *                         worst of them is
 * (Parts of a model inside the ground that nothing shows, such as its underside, don't count.)
 * A line for each kind that reaches deeper than CLIP_LOG_MIN somewhere: the deepest, in the model's
 * game pixels (how far below the terrain the way to the camera passes, or how far the point is from
 * the plane); the height of its bounds; the share of what shows of the model that is affected that
 * deep, and of that the share where the model is inside a terrain or solid (sunk, rather than hidden
 * by raised ground in front of it); where its middle is in the window (0 to 1 across and down, to find it in a frame dump: the
 * "dump:" lines say which 3D frame a dump shows):
 *   clip: <kind> frame <3D frame> layer <layer> sheet <sheet> sprite <first sprite> model <name>
 *         at <x>,<y> depth <pixels> of <pixels> area <percent> inside <percent> screen <x>,<y> [gap <pixels>]
 * TYR3D_LOG_CLIP=2 also prints where the deepest point of each is:
 *   clip-cell: <kind> point <world x,y,z> (<x>,<z> from the middle, game pixels) of <cells seen>,
 *              <cells affected> deep, base <the model's translation height>, lift <compute_object_lifts'>
 *              (the ground drawn under its middle <stand_ground_at>, the terrain stored at its position
 *              <terrain_lift>)
 */
#define CLIP_LOG_EVERY 10
#define CLIP_LOG_MIN 2.0f
#define CLIP_FLOAT_BAND 1.5f  // the lowest points seen of a model: this far above its lowest (game pixels)
#define CLIP_GRID_MAX 128   // cells across at most (larger models get larger cells)

enum { CLIP_TERRAIN, CLIP_BG2_SOLID, CLIP_BG3_SOLID, CLIP_GROUND, CLIP_BG2_PLANE, CLIP_BG3_PLANE, CLIP_BG2_OVER, CLIP_BG3_OVER,
       CLIP_KINDS };
static const char *const clip_kind_names[CLIP_KINDS] = {
	"terrain", "bg2-solid", "bg3-solid", "ground", "bg2-plane", "bg3-plane", "bg2-over", "bg3-over"
};

// (over: a flat background the game draws over the enemy)
static int clip_kind(const ClipSurface *s, bool over)
{
	const int set = s->background->set;
	if (s->terrain != NULL)
		return set == 1 || s->background == lift_ground ? CLIP_TERRAIN : set == 2 ? CLIP_BG2_SOLID : CLIP_BG3_SOLID;
	if (over)
		return set == 3 ? CLIP_BG3_OVER : CLIP_BG2_OVER;
	return set == 1 ? CLIP_GROUND : set == 2 ? CLIP_BG2_PLANE : CLIP_BG3_PLANE;
}

// A model's triangles on the CPU, read as btbh_gpu_window_model_load reads them: every mesh node's
// triangle primitives at the node's world transform (skinned ones as they are).
typedef struct
{
	bool tried;
	int vertex_count, index_count;
	float *positions;  // x, y, z a vertex, model units
	Uint32 *indices;   // three a triangle
} ClipMesh;

static ClipMesh clip_meshes[M3D_MAX_MODELS];

static const ClipMesh *clip_mesh(int model)
{
	static unsigned int generation = 0;  // m3d_generation + 1 of the meshes read
	if (generation != m3d_generation + 1)
	{
		for (int i = 0; i < M3D_MAX_MODELS; ++i)
		{
			free(clip_meshes[i].positions);
			free(clip_meshes[i].indices);
		}
		memset(clip_meshes, 0, sizeof(clip_meshes));
		generation = m3d_generation + 1;
	}
	ClipMesh *mesh = &clip_meshes[model];
	if (mesh->tried)
		return mesh->index_count > 0 ? mesh : NULL;
	mesh->tried = true;

	cgltf_options options;
	memset(&options, 0, sizeof(options));
	cgltf_data *data = NULL;
	if (cgltf_parse_file(&options, m3d_models[model].path, &data) != cgltf_result_success ||
	    cgltf_load_buffers(&options, data, m3d_models[model].path) != cgltf_result_success)
	{
		cgltf_free(data);
		return NULL;
	}
	// Counted, then read.
	for (int pass = 0; pass < 2; ++pass)
	{
		int vertices = 0, indices = 0;
		for (cgltf_size n = 0; n < data->nodes_count; ++n)
		{
			const cgltf_node *node = &data->nodes[n];
			if (node->mesh == NULL)
				continue;
			float world[16];
			cgltf_node_transform_world(node, world);
			for (cgltf_size p = 0; p < node->mesh->primitives_count; ++p)
			{
				const cgltf_primitive *primitive = &node->mesh->primitives[p];
				const cgltf_accessor *position = NULL;
				for (cgltf_size a = 0; a < primitive->attributes_count; ++a)
					if (primitive->attributes[a].type == cgltf_attribute_type_position)
						position = primitive->attributes[a].data;
				if (primitive->type != cgltf_primitive_type_triangles || position == NULL)
					continue;
				const int count = (int)(primitive->indices != NULL ? primitive->indices->count : position->count);
				if (pass == 1)
				{
					for (cgltf_size v = 0; v < position->count; ++v)
					{
						float in[3] = { 0, 0, 0 };
						cgltf_accessor_read_float(position, v, in, 3);
						float *out = &mesh->positions[(vertices + (int)v) * 3];
						for (int k = 0; k < 3; ++k)
							out[k] = node->skin != NULL ? in[k]
							                            : world[k] * in[0] + world[4 + k] * in[1] + world[8 + k] * in[2] + world[12 + k];
					}
					for (int i = 0; i < count; ++i)
						mesh->indices[indices + i] = (Uint32)vertices +
							(Uint32)(primitive->indices != NULL ? cgltf_accessor_read_index(primitive->indices, (cgltf_size)i) : (cgltf_size)i);
				}
				vertices += (int)position->count;
				indices += count;
			}
		}
		if (pass == 0)
		{
			mesh->positions = malloc(sizeof(float) * 3 * (size_t)SDL_max(vertices, 1));
			mesh->indices = malloc(sizeof(Uint32) * (size_t)SDL_max(indices, 1));
			if (mesh->positions == NULL || mesh->indices == NULL)
				break;
		}
		else
		{
			mesh->vertex_count = vertices;
			mesh->index_count = indices / 3 * 3;
		}
	}
	cgltf_free(data);
	return mesh->index_count > 0 ? mesh : NULL;
}

// A model as drawn, as the camera sees it: rasterized into a grid of the window (window points),
// each cell keeping the nearest of its points there (its depth and world position), as the depth
// test leaves it with nothing else in the scene.
typedef struct
{
	float u0, v0, cell;  // the window position of cell 0's corner, the cells' side
	int w, h;
	float depth[CLIP_GRID_MAX * CLIP_GRID_MAX];      // clip-space w of the nearest point; INFINITY: none
	float point[CLIP_GRID_MAX * CLIP_GRID_MAX][3];   // its world position
} ClipView;

static bool clip_view_model(ClipView *g, const ClipMesh *mesh, const Mat4 *world, const float vp[16], float window_w,
                            float window_h, float cell)
{
	// The vertices placed (world x, y, z) and projected (window u, v and clip-space w).
	static float *placed = NULL;
	static int capacity = 0;
	if (capacity < mesh->vertex_count)
	{
		free(placed);
		placed = malloc(sizeof(float) * 6 * (size_t)mesh->vertex_count);
		capacity = placed != NULL ? mesh->vertex_count : 0;
		if (placed == NULL)
			return false;
	}
	const float *m = world->m;
	float u0 = INFINITY, v0 = INFINITY, u1 = -INFINITY, v1 = -INFINITY;
	for (int i = 0; i < mesh->vertex_count; ++i)
	{
		const float *p = &mesh->positions[i * 3];
		float *out = &placed[i * 6];
		for (int k = 0; k < 3; ++k)
			out[k] = m[k] * p[0] + m[4 + k] * p[1] + m[8 + k] * p[2] + m[12 + k];
		float clip[4];
		for (int r = 0; r < 4; ++r)
			clip[r] = vp[r] * out[0] + vp[4 + r] * out[1] + vp[8 + r] * out[2] + vp[12 + r];
		out[5] = clip[3];
		if (clip[3] <= 0.1f)
			continue;  // (behind the camera)
		out[3] = (clip[0] / clip[3] + 1) / 2 * window_w;
		out[4] = (1 - clip[1] / clip[3]) / 2 * window_h;
		u0 = SDL_min(u0, out[3]);
		u1 = SDL_max(u1, out[3]);
		v0 = SDL_min(v0, out[4]);
		v1 = SDL_max(v1, out[4]);
	}
	// (What the window shows of it.)
	u0 = SDL_max(u0, 0.0f);
	v0 = SDL_max(v0, 0.0f);
	u1 = SDL_min(u1, window_w);
	v1 = SDL_min(v1, window_h);
	if (!(u0 < u1 && v0 < v1))
		return false;
	g->cell = SDL_max(cell, SDL_max(u1 - u0, v1 - v0) / (CLIP_GRID_MAX - 1));
	g->u0 = u0;
	g->v0 = v0;
	g->w = SDL_min((int)((u1 - u0) / g->cell) + 1, CLIP_GRID_MAX);
	g->h = SDL_min((int)((v1 - v0) / g->cell) + 1, CLIP_GRID_MAX);
	for (int c = 0; c < g->w * g->h; ++c)
		g->depth[c] = INFINITY;
	for (int t = 0; t + 2 < mesh->index_count; t += 3)
	{
		const float *a = &placed[mesh->indices[t] * 6], *b = &placed[mesh->indices[t + 1] * 6],
		            *c = &placed[mesh->indices[t + 2] * 6];
		if (a[5] <= 0.1f || b[5] <= 0.1f || c[5] <= 0.1f)
			continue;
		const float area = (b[3] - a[3]) * (c[4] - a[4]) - (c[3] - a[3]) * (b[4] - a[4]);
		if (fabsf(area) < 1e-9f)
			continue;
		const int i0 = SDL_max((int)floorf((SDL_min(a[3], SDL_min(b[3], c[3])) - g->u0) / g->cell), 0);
		const int i1 = SDL_min((int)floorf((SDL_max(a[3], SDL_max(b[3], c[3])) - g->u0) / g->cell), g->w - 1);
		const int j0 = SDL_max((int)floorf((SDL_min(a[4], SDL_min(b[4], c[4])) - g->v0) / g->cell), 0);
		const int j1 = SDL_min((int)floorf((SDL_max(a[4], SDL_max(b[4], c[4])) - g->v0) / g->cell), g->h - 1);
		for (int j = j0; j <= j1; ++j)
			for (int i = i0; i <= i1; ++i)
			{
				const float pu = g->u0 + (i + 0.5f) * g->cell, pv = g->v0 + (j + 0.5f) * g->cell;
				const float lb = ((pu - a[3]) * (c[4] - a[4]) - (c[3] - a[3]) * (pv - a[4])) / area;
				const float lc = ((b[3] - a[3]) * (pv - a[4]) - (pu - a[3]) * (b[4] - a[4])) / area;
				const float la = 1 - lb - lc;
				if (la < -1e-4f || lb < -1e-4f || lc < -1e-4f)
					continue;
				// Perspective-correct: what varies linearly across the window is a quantity over w.
				const float inv = la / a[5] + lb / b[5] + lc / c[5];
				const float w = 1 / inv;
				const int cell_index = j * g->w + i;
				if (w >= g->depth[cell_index])
					continue;
				g->depth[cell_index] = w;
				for (int k = 0; k < 3; ++k)
					g->point[cell_index][k] = (la * a[k] / a[5] + lb * b[k] / b[5] + lc * c[k] / c[5]) * w;
			}
	}
	return true;
}

// Where a surface's map lies under the world point x, z: from the tile there, the map pixel of any
// world point near it (its plane is aligned: k times its size about the point below the camera;
// and has scrolled on by shift). False off its map.
typedef struct
{
	float k;            // the plane's align_scale
	float x, z;         // the tile's top-left corner, game screen coordinates
	int row, column;    // the tile's place in the map (map_row, map_column)
} ClipAnchor;

static bool clip_anchor(const ClipSurface *s, float x, float z, ClipAnchor *anchor)
{
	anchor->k = align_scale(s->height);
	const float gx = align.cx + (x - align.cx) / anchor->k, gy = align.cz + (z - align.cz) / anchor->k - s->shift;
	// (Above the topmost drawn row the tiles come row by row from the one above it up to the
	// point's: the point's is the one containing it.)
	B3DTile tiles[32];
	const int count = b3d_collect_tiles(s->background, true, gx, gy, gx, gy, tiles, (int)COUNTOF(tiles));
	for (int i = 0; i < count; ++i)
		if (gy >= tiles[i].z && gy < tiles[i].z + B3D_TILE_H)
		{
			anchor->x = tiles[i].x;
			anchor->z = tiles[i].z;
			anchor->row = tiles[i].map_row;
			anchor->column = tiles[i].map_column;
			return true;
		}
	return false;
}

// The world height of what a surface draws at the world point x, z (near its anchor); false where
// it draws nothing there (holes all round in its terrain, a clear pixel or a cloud of a flat one, no
// tile). *local: a terrain's own height there.
static bool clip_surface_height(const ClipSurface *s, const ClipAnchor *anchor, float x, float z, float *height,
                                float *local)
{
	const float gx = align.cx + (x - align.cx) / anchor->k, gy = align.cz + (z - align.cz) / anchor->k - s->shift;
	// Map pixels from the map's column 0 and row 0.
	const float mx = anchor->column * B3D_TILE_W + (gx - anchor->x), my = anchor->row * B3D_TILE_H + (gy - anchor->z);
	const int column = (int)floorf(mx / B3D_TILE_W), row = (int)floorf(my / B3D_TILE_H);
	bool flipped;
	const int cell = b3d_map_cell(s->background->set, row, column, &flipped);
	if (cell < 0 || cell >= B3D_CELLS)
		return false;
	if (s->terrain == NULL)
	{
		const int set = cell / B3D_TILES_PER_SET + 1, index = cell % B3D_TILES_PER_SET;
		const Uint8 *pixels = b3d_tile_pixels(set, index);
		if (pixels == NULL || (s->clouds && b3d_tile_is_cloud(set, index)))
			return false;
		const int px = SDL_clamp((int)floorf(mx - column * B3D_TILE_W), 0, B3D_TILE_W - 1);
		const int py = SDL_clamp((int)floorf(my - row * B3D_TILE_H), 0, B3D_TILE_H - 1);
		if (pixels[py * B3D_TILE_W + (flipped ? B3D_TILE_W - 1 - px : px)] == 0)
			return false;
		*height = s->height;
		*local = 0;
		return true;
	}
	// The terrain as its rows' meshes have it (add_background_batches, build_terrain_row): beyond
	// its columns the tiles are flat; holes at their walls' feet.
	const B3DTerrain *t = s->terrain;
	if (column + t->side_columns < 0 || column + t->side_columns >= (t->width - 1) / (B3D_TILE_W / t->sample))
		return false;
	const float fx = (mx + t->side_columns * B3D_TILE_W) / t->sample, fy = my / t->sample;
	const int sx = (int)floorf(fx), sy = (int)floorf(fy);
	float h[4];
	int holes = 0;
	for (int c = 0; c < 4; ++c)
	{
		const int ix = SDL_clamp(sx + (c & 1), 0, t->width - 1), iy = SDL_clamp(sy + (c >> 1), 0, t->height - 1);
		const Sint8 value = t->heights[iy * t->width + ix];
		const bool hole = t->holes && value == B3D_TERRAIN_HOLE;
		holes += hole;
		h[c] = hole ? -s->hole_depth : (float)value;
	}
	if (holes == 4)
		return false;
	const float ax = fx - sx, ay = fy - sy;
	*local = (h[0] * (1 - ax) + h[1] * ax) * (1 - ay) + (h[2] * (1 - ax) + h[3] * ax) * ay;
	*height = s->height + anchor->k * *local;
	return true;
}

// The highest a terrain or solid stands (world, a little over) round a model's bounds (world x0..x1,
// z0..z1) and on the way from them to the camera, `reach` world units towards it: what can hide any of
// the model. Sampled every couple of world units at most CLIP_TOP_SAMPLES each way.
#define CLIP_TOP_SAMPLES 12

static float clip_local_top(const ClipSurface *s, const ClipAnchor *anchor, const float *camera, float x0, float z0,
                            float x1, float z1, float reach)
{
	const float mx = (x0 + x1) / 2, mz = (z0 + z1) / 2;
	const float dx = camera[0] - mx, dz = camera[2] - mz, length = sqrtf(dx * dx + dz * dz);
	if (length > 0)
	{
		const float rx = dx / length * reach, rz = dz / length * reach;
		x0 = SDL_min(x0, x0 + rx);
		x1 = SDL_max(x1, x1 + rx);
		z0 = SDL_min(z0, z0 + rz);
		z1 = SDL_max(z1, z1 + rz);
	}
	const int nx = SDL_clamp((int)ceilf((x1 - x0) / 2.0f), 1, CLIP_TOP_SAMPLES);
	const int nz = SDL_clamp((int)ceilf((z1 - z0) / 2.0f), 1, CLIP_TOP_SAMPLES);
	float top = -INFINITY;
	for (int j = 0; j <= nz; ++j)
		for (int i = 0; i <= nx; ++i)
		{
			float height, local;
			if (clip_surface_height(s, anchor, x0 + (x1 - x0) * i / nx, z0 + (z1 - z0) * j / nz, &height, &local))
				top = SDL_max(top, height);
		}
	// (between the samples: a slope of the terrain's steepest)
	return top + 0.5f * SDL_max(x1 - x0, z1 - z0) / SDL_max(nx, nz) * 2.0f;
}

// A sheet as models.cfg names it (parse_sheet): its letter in lower case, coins, powerups, or x and
// the hex code of a sign.
static const char *clip_sheet_name(char sheet, char name[8])
{
	if (sheet == M3D_SHEET_COINS)
		return "coins";
	if (sheet == M3D_SHEET_POWERUPS)
		return "powerups";
	if (SDL_isalnum((unsigned char)sheet))
		SDL_snprintf(name, 8, "%c", SDL_tolower((unsigned char)sheet));
	else
		SDL_snprintf(name, 8, "x%02x", (unsigned char)sheet);
	return name;
}

void log_clipping(const L3DFrame *frame)
{
	// (and every frame dumped: TYR3D_DUMP_DIR)
	static Uint32 checked = 0;  // the frame last looked at
	if (!clip_log_on() || ahead != 0 || menu.on || !shown_view.valid || l3d_frame_number == checked ||
	    (l3d_frame_number / CLIP_LOG_EVERY == checked / CLIP_LOG_EVERY && !dev_dumping_frame()))
		return;
	checked = l3d_frame_number;
	static int verbose = -1;
	if (verbose < 0)
		verbose = SDL_atoi(SDL_getenv("TYR3D_LOG_CLIP")) >= 2;

	const Camera3D *camera = &shown_view.camera;
	const float *vp = camera->view_projection.m;
	const float window_w = shown_view.window_w, window_h = shown_view.window_h;
	static ClipView view;
	bool printed = false;
	for (int o = 0; o < frame->object_count; ++o)
	{
		const L3DObject *object = &frame->objects[o];
		if (!clip_drawn[o] || object->enemy_sheet == 0 || object->model < 0 || object->model >= m3d_model_count)
			continue;
		const LoadedModel *loaded = &loaded_models[object->model];
		const float *centre = loaded->center, *half = loaded->half;
		const Mat4 world = clip_worlds[o];
		const float k = align_scale(clip_transforms[o].m[13]);  // world units to the model's game pixels

		// The model's bounds as drawn: its middle, how far they reach up and down (world).
		const float middle[3] = {
			world.m[0] * centre[0] + world.m[4] * centre[1] + world.m[8] * centre[2] + world.m[12],
			world.m[1] * centre[0] + world.m[5] * centre[1] + world.m[9] * centre[2] + world.m[13],
			world.m[2] * centre[0] + world.m[6] * centre[1] + world.m[10] * centre[2] + world.m[14],
		};
		const float reach = fabsf(world.m[1]) * half[0] + fabsf(world.m[5]) * half[1] + fabsf(world.m[9]) * half[2];

		// The surfaces that may hide some of it: a terrain whose highest point stands above its
		// bottom, a flat background the game draws under the enemy above its bottom, one it draws over
		// the enemy below its top.
		const ClipSurface *surfaces[L3D_MAX_BACKGROUNDS];
		bool over[L3D_MAX_BACKGROUNDS];
		ClipAnchor anchors[L3D_MAX_BACKGROUNDS];
		float tops[L3D_MAX_BACKGROUNDS];  // a terrain's highest round the model (clip_local_top)
		int count = 0;
		const float half_x = fabsf(world.m[0]) * half[0] + fabsf(world.m[4]) * half[1] + fabsf(world.m[8]) * half[2];
		const float half_z = fabsf(world.m[2]) * half[0] + fabsf(world.m[6]) * half[1] + fabsf(world.m[10]) * half[2];
		for (int s = 0; s < clip_surface_count; ++s)
		{
			const ClipSurface *surface = &clip_surfaces[s];
			// (Under a solid by its draw group: hidden there as the game hides it.)
			if (surface->terrain != NULL && surface->background->phase > object->phase &&
			    draw_group(object->layer, object->phase) != DRAW_OPEN)
				continue;
			const bool drawn_over = surface->terrain == NULL && surface->background->phase > object->phase;
			float top = surface->terrain != NULL
			                ? surface->height + align_scale(surface->height) * SDL_max(surface->terrain->highest, 0)
			                : surface->height;
			const float bottom = middle[1] - reach;
			float room = drawn_over ? middle[1] + reach - top : top - bottom;
			if (room <= CLIP_LOG_MIN * k || !clip_anchor(surface, middle[0], middle[2], &anchors[count]))
				continue;
			if (surface->terrain != NULL)
			{
				// What stands round it and between it and the camera: the way from its lowest point up to
				// the terrain's highest goes about as far across as the camera is away across for its height.
				const float *eye = shown_view.camera.position;
				const float across = sqrtf((eye[0] - middle[0]) * (eye[0] - middle[0]) + (eye[2] - middle[2]) * (eye[2] - middle[2]));
				const float reach_across = (top - bottom) * across / SDL_max(eye[1] - bottom, 1.0f);
				top = clip_local_top(surface, &anchors[count], eye, middle[0] - half_x, middle[2] - half_z, middle[0] + half_x,
				                     middle[2] + half_z, reach_across);
				room = top - bottom;
				if (room <= CLIP_LOG_MIN * k)
					continue;
			}
			surfaces[count] = surface;
			tops[count] = top;
			over[count++] = drawn_over;
		}
		// (Ground enemies on a ground that isn't flat may float.)
		const bool may_float = object->layer == L3D_GROUND_ENEMY && stand.on && stand.background != NULL &&
		                       (stand.terrain != NULL || stand.low != NULL);
		const ClipMesh *mesh = count > 0 || may_float ? clip_mesh(object->model) : NULL;
		// (cells of about two thirds of a game pixel where the playfield's bottom edge is)
		if (mesh == NULL || !clip_view_model(&view, mesh, &world, vp, window_w, window_h, window_w / l3d_field_w() / 1.5f))
			continue;

		// Each point of the model the camera would see, against each surface: hidden by a terrain (the
		// way to the camera passes below its surface) or by a flat background the game draws under the
		// enemy, or shown above one the game draws over it, where it has a pixel. How far (world), and
		// how much of what is seen of the model.
		float deepest[CLIP_KINDS];
		int cells_of[CLIP_KINDS] = { 0 }, inside_of[CLIP_KINDS] = { 0 }, deepest_cell[CLIP_KINDS] = { 0 };
		for (int kind = 0; kind < CLIP_KINDS; ++kind)
			deepest[kind] = -INFINITY;
		int seen = 0;
		for (int c = 0; c < view.w * view.h; ++c)
		{
			if (view.depth[c] == INFINITY)
				continue;
			++seen;
			const float *p = view.point[c];
			float to_camera[3] = { camera->position[0] - p[0], camera->position[1] - p[1], camera->position[2] - p[2] };
			const float length = sqrtf(to_camera[0] * to_camera[0] + to_camera[1] * to_camera[1] + to_camera[2] * to_camera[2]);
			if (length <= 0 || to_camera[1] <= 0)
				continue;
			for (int a = 0; a < 3; ++a)
				to_camera[a] /= length;
			bool counted[CLIP_KINDS] = { false }, inside[CLIP_KINDS] = { false };
			for (int s = 0; s < count; ++s)
			{
				const ClipSurface *surface = surfaces[s];
				const int kind = clip_kind(surface, over[s]);
				float d = -INFINITY, height, local;
				bool in = false;  // the point inside the terrain (below its surface where it is)
				if (surface->terrain != NULL)
				{
					in = clip_surface_height(surface, &anchors[s], p[0], p[2], &height, &local) && height > p[1] + 0.3f;
					// Along the way to the camera, from a little off the point, until above the terrain's top
					// round the model.
					for (float t = 0.3f; p[1] + t * to_camera[1] < tops[s] && t < 80.0f; t += 1.0f)
					{
						const float x = p[0] + t * to_camera[0], y = p[1] + t * to_camera[1], z = p[2] + t * to_camera[2];
						if (clip_surface_height(surface, &anchors[s], x, z, &height, &local))
							d = SDL_max(d, height - y);
					}
				}
				else if (!over[s] ? p[1] < surface->height : p[1] > surface->height)
				{
					// Where the way to the camera crosses the plane (one drawn over the enemy: behind the
					// point, where the game's plane would cover it).
					const float t = (surface->height - p[1]) / to_camera[1];
					if (clip_surface_height(surface, &anchors[s], p[0] + t * to_camera[0], p[2] + t * to_camera[2], &height, &local))
						d = fabsf(surface->height - p[1]);
				}
				if (d <= 0)
					continue;
				if (d > deepest[kind])
				{
					deepest[kind] = d;
					deepest_cell[kind] = c;
				}
				if (d > CLIP_LOG_MIN * k && !counted[kind])
				{
					counted[kind] = true;
					++cells_of[kind];
				}
				if (d > CLIP_LOG_MIN * k && in && !inside[kind])
				{
					inside[kind] = true;
					++inside_of[kind];
				}
			}
		}

		// Floating: the lowest points of it the camera sees (within CLIP_FLOAT_BAND of the lowest), against
		// the ground drawn under each: how much higher above it they stand than they would above a flat
		// ground (its lift, against the ground's there). Leaning (object_leans), its lowest points are those
		// lowest above its leaning base, and its lift at each is what the lean adds there.
		float floats_by = -INFINITY, gap = 0;
		int bottom = 0, floating = 0, floating_cell = 0;
		const ObjectLean *lean = &object_leans[o];
		if (may_float)
		{
			float lowest = INFINITY;
			for (int c = 0; c < view.w * view.h; ++c)
				if (view.depth[c] != INFINITY)
					lowest = SDL_min(lowest, view.point[c][1] - lean_rise(lean, clip_transforms[o].m[13], view.point[c]));
			for (int c = 0; c < view.w * view.h; ++c)
			{
				if (view.depth[c] == INFINITY || view.point[c][1] - lean_rise(lean, clip_transforms[o].m[13], view.point[c]) > lowest + CLIP_FLOAT_BAND * k)
					continue;
				const float under = stand_ground_at(view.point[c][0], view.point[c][2]);
				const float excess = object_lifts[o] + lean_rise(lean, clip_transforms[o].m[13], view.point[c]) - under;
				++bottom;
				if (excess > floats_by)
				{
					floats_by = excess;
					gap = view.point[c][1] - (stand.plane + under);
					floating_cell = c;
				}
				floating += excess > CLIP_LOG_MIN * k;
			}
		}

		// Where its middle is in the window (as rgpu_playfield_to_window finds it).
		float clip[4];
		for (int r = 0; r < 4; ++r)
			clip[r] = vp[r] * middle[0] + vp[4 + r] * middle[1] + vp[8 + r] * middle[2] + vp[12 + r];
		const float w = clip[3] > 1e-6f ? clip[3] : 1e-6f;
		char sheet[8];
		for (int kind = 0; kind <= CLIP_KINDS; ++kind)
		{
			const bool is_float = kind == CLIP_KINDS;  // (after the surfaces' kinds)
			if (is_float ? !(floats_by > CLIP_LOG_MIN * k) : !(deepest[kind] > CLIP_LOG_MIN * k) || cells_of[kind] == 0)
				continue;
			printf("clip: %s frame %u layer %s sheet %s sprite %u model %s at %.0f,%.0f depth %.1f of %.1f area %.1f inside %.0f screen %.3f,%.3f",
			       is_float ? "float" : clip_kind_names[kind], l3d_frame_number, l3d_layer_name(object->layer),
			       clip_sheet_name(object->enemy_sheet, sheet), (unsigned int)object->enemy_sprite,
			       m3d_models[object->model].name, object->x, object->y, (is_float ? floats_by : deepest[kind]) / k, 2 * reach / k,
			       is_float ? 100.0f * floating / SDL_max(bottom, 1) : 100.0f * cells_of[kind] / SDL_max(seen, 1),
			       is_float ? 0.0f : 100.0f * inside_of[kind] / cells_of[kind], (clip[0] / w + 1) / 2, (1 - clip[1] / w) / 2);
			if (is_float)
				printf(" gap %.1f", gap / k);
			printf("\n");
			if (verbose)
			{
				const float *p = view.point[is_float ? floating_cell : deepest_cell[kind]];
				printf("clip-cell: %s point %.2f,%.2f,%.2f (%.1f,%.1f from the middle, game pixels) of %d seen, %d deep, base %.2f, "
				       "lift %.1f (the ground drawn under its middle %.1f, the terrain stored at its position %.1f), lean %.1f,%.1f\n",
				       is_float ? "float" : clip_kind_names[kind], p[0], p[1], p[2], (p[0] - middle[0]) / k, (p[2] - middle[2]) / k,
				       is_float ? bottom : seen, is_float ? floating : cells_of[kind], clip_transforms[o].m[13], object_lifts[o],
				       stand_ground_at(middle[0], middle[2]), terrain_lift(object->x, object->y),
				       atanf(lean->sx) * 180.0f / (float)M_PI, atanf(lean->sz) * 180.0f / (float)M_PI);
			}
			printed = true;
		}
	}
	if (printed)
		fflush(stdout);  // (runs are often ended by killing the game)
}

// The starfield sits below background 1, whose colour 0 lets it through as in the game.
#define STARS_BELOW_LAYER 0.3f

// The game's stars: below the ground; where it is terrain, below its chasms (where it has holes)
// and its lowest ground.
static float stars_below_layer(void)
{
	const B3DTerrain *t = frame_terrains[1];
	if (t == NULL)
		return STARS_BELOW_LAYER;
	return STARS_BELOW_LAYER + SDL_max(t->holes ? TERRAIN_HOLE_DEPTH : 0.0f, (float)-t->lowest) + 4.0f;
}

float srgb_to_linear(Uint8 value)
{
	const float c = value / 255.0f;
	return c <= 0.04045f ? c / 12.92f : powf((c + 0.055f) / 1.055f, 2.4f);
}

// The game's stars this frame (add_star_batch): their instances, which the planet hides (add_planet_batch); the
// planet this frame, if shown, which hides the deep stars made after it (add_deep_star_batch).
static int star_instances_first = 0, star_instances_count = 0;
static bool planet_shown = false;
float planet_centre[3], planet_radius;

// The stars lie over deep space, but the planet far under them is nearer than the stars would be: those
// seen over its disc (the camera's ray through them reaching the sphere) aren't drawn (2:15 and others
// showed the game's pixel crosses and the deep stars on its face).
static void hide_stars_over_planet(const Camera3D *camera, int first, int count)
{
	const float *centre = planet_centre, radius = planet_radius;
	for (int s = 0; s < count && planet_shown; ++s)
	{
		float *instance = instances + (first + s) * 24;
		float d[3], o[3];
		for (int c = 0; c < 3; ++c)
		{
			d[c] = instance[12 + c] - camera->position[c];
			o[c] = centre[c] - camera->position[c];
		}
		const float dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
		const float t = (o[0] * d[0] + o[1] * d[1] + o[2] * d[2]) / SDL_max(dd, 1e-6f);
		if (t <= 1.0f)
			continue;  // (the sphere's middle nearer than the star)
		float miss = 0;
		for (int c = 0; c < 3; ++c)
			miss += (o[c] - t * d[c]) * (o[c] - t * d[c]);
		if (miss < radius * radius)
			for (int c = 0; c < 12; ++c)
				instance[c] = 0;  // (a point: nothing drawn)
	}
}

/*
 * Deep space (M8, procedural stars): while the game's starfield is on, more stars lie in a few
 * layers far below the ground and scroll with the game's stars, so space shows depth as the level
 * moves: the deeper layers creep by slower and look finer. Like the game's stars they show only
 * through what background 1 leaves empty. They only show (the Effects setting).
 */
#define DEEP_STAR_LAYERS 4

static const struct
{
	float depth;       // game pixels below the game's stars
	int count;
	float size;        // game pixels
	float brightness;  // shade of the starfield's palette ramp, 0-1
} deep_star_layers[DEEP_STAR_LAYERS] = {
	{ 40.0f, 110, 0.8f, 0.75f },
	{ 130.0f, 170, 1.0f, 0.6f },
	{ 340.0f, 280, 1.3f, 0.45f },
	// Seen from the side only: near, bright stars ahead of the playfield too (the game's own
	// stars are only on the playfield).
	{ 8.0f, 150, 1.1f, 0.95f },
};

static float deep_star_scroll = 0;  // game pixels the deep stars have moved down the screen

Uint32 hash32(Uint32 x)
{
	x ^= x >> 16;
	x *= 0x7feb352du;
	x ^= x >> 15;
	x *= 0x846ca68bu;
	x ^= x >> 16;
	return x;
}

float hash_unit(Uint32 x)
{
	return (hash32(x) >> 8) / 16777216.0f;
}

// Smooth noise along t, -1 to 1: a new value at each whole t, eased into from the one before; one stream per seed.
float smooth_noise(float t, Uint32 seed)
{
	const float f = floorf(t), u = t - f;
	const Uint32 i = (Uint32)(Sint32)f;
	const float a = hash_unit(i * 2654435761u ^ seed * 0x9e3779b9u) * 2 - 1;
	const float b = hash_unit((i + 1) * 2654435761u ^ seed * 0x9e3779b9u) * 2 - 1;
	return a + (b - a) * u * u * (3 - 2 * u);
}

#define STARFIELD_RAMP 0x90  // the game's stars' palette ramp (STARFIELD_HUE)

// A star's light from its colour in the game (all of one deep blue): as bright, most of them near white, some of them
// bluer, one in six warm.
static void star_light(const Uint8 rgb[3], Uint32 seed, float out[3])
{
	static const float tints[6][3] = { { 0.72f, 0.84f, 1.0f }, { 0.5f, 0.68f, 1.0f }, { 0.86f, 0.92f, 1.0f },
	                                   { 0.42f, 0.6f, 1.0f }, { 1.0f, 0.82f, 0.6f }, { 0.64f, 0.8f, 1.0f } };
	const float *tint = tints[hash32(seed) % 6];
	const float bright = srgb_to_linear(SDL_max(rgb[0], SDL_max(rgb[1], rgb[2])));
	for (int c = 0; c < 3; ++c)
		out[c] = tint[c] * bright;
}

// A batch of stars: round lights facing the camera, added to what is behind them.
static void star_batch(int first, int count, int *batch_count)
{
	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = billboard_mesh;
	b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
	b->first_instance = first;
	b->instance_count = count;
	b->albedo_texture = star_texture;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ADDITIVE;
}

void add_deep_star_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights,
                                const Uint32 colors[256], int *instance_count, int *batch_count)
{
	if (!frame->space || !settings3d.effects || *batch_count >= MAX_BATCHES || stars_covered())
		return;

	// As fast as the game's slowest stars (2 + starfield_speed pixels a frame).
	static Uint32 scrolled_frame = 0;
	if (scrolled_frame != l3d_frame_number)
	{
		scrolled_frame = l3d_frame_number;
		deep_star_scroll += 2.0f + starfield_speed;
	}
	const float scroll = deep_star_scroll + (2.0f + starfield_speed) * ahead;
	const float twinkle_time = (l3d_frame_number + ahead) / 35.0f;

	const int first = *instance_count;
	const float ground = heights[frame->star_layer] - stars_below_layer();
	for (int k = 0; k < DEEP_STAR_LAYERS - (l3d_sideways ? 0 : 1); ++k)
	{
		const float height = ground - deep_star_layers[k].depth * rgpu_camera.height_scale;
		float rect[4];
		plane_footprint_world(camera, height, -BACKGROUND_AHEAD, rect);
		if (rect[0] > rect[2] || rect[1] >= rect[3])
			continue;
		const float w = rect[2] - rect[0], h = rect[3] - rect[1];
		const float size = deep_star_layers[k].size;
		for (int i = 0; i < deep_star_layers[k].count && *instance_count < MAX_INSTANCES; ++i)
		{
			const Uint32 seed = (Uint32)(k * 7919 + i) * 4u;
			const float x = rect[0] + hash_unit(seed) * w;
			const float z = rect[1] + fmodf(hash_unit(seed + 1) * h + scroll, h);
			const float scale = 3.4f * size * (0.6f + 0.8f * hash_unit(seed + 2));  // (its light: a third of the picture)

			Mat4 transform = mat4_identity();
			transform.m[0] = transform.m[5] = transform.m[10] = scale;
			transform.m[12] = x;
			transform.m[13] = height;
			transform.m[14] = z;
			float *instance = instances + *instance_count * 24;
			write_instance_world(instance, &transform, 1.0f);
			motion_key(instance, MOTION_DEEP_STAR, (Uint32)k << 16 | (Uint32)i);

			const float shade = SDL_clamp(deep_star_layers[k].brightness + 0.35f * (hash_unit(seed + 3) - 0.5f), 0.2f, 1.0f);
			const float twinkle = 0.8f + 0.2f * sinf(twinkle_time * (1.5f + 3.0f * hash_unit(seed + 2)) + 6.28f * hash_unit(seed + 3));
			const Uint8 *rgba = (const Uint8 *)&colors[STARFIELD_RAMP | (int)(shade * 15.0f + 0.5f)];
			star_light(rgba, seed, &instance[16]);
			for (int c = 0; c < 3; ++c)
				instance[16 + c] *= twinkle;
			++*instance_count;
		}
	}
	if (*instance_count == first)
		return;
	hide_stars_over_planet(camera, first, *instance_count - first);
	star_batch(first, *instance_count - first, batch_count);
}

/*
 * Deep space's nebula: a few patches of glowing gas far under the deepest stars, in two hues of the
 * level's own (by its background 1 map), drifting by slower still as the stars scroll. Like the stars
 * they show through what background 1 leaves empty, and only with the Effects setting. Faint: the
 * game's shots must read over them. Where the game has a black void with no stars (L3DFrame hollow), the
 * patches alone, fainter, in the ground's own colour, as if it lit a mist far below: it was a black hole.
 */
#define NEBULA_DEPTH 900.0f  // game pixels below the game's stars

// What a level's deep space is made from: its background 1 map, its name and its episode. (By the map alone the levels
// over empty space, whose maps are all the same, had one sky between them: SOH JIN, DREAD-NOT, GEM WAR, episode 7's
// SPACE and FINALE.) A level's sections, which load the map again under the same name, go on under the same sky.
static Uint32 space_seed(void)
{
	const Uint64 map = b3d_map_hash(1);
	Uint32 seed = (Uint32)map ^ (Uint32)(map >> 32) ^ (Uint32)episodeNum * 2654435761u;
	for (const char *c = levelName; *c != '\0'; ++c)
		seed = hash32(seed ^ (Uint8)*c);
	return seed;
}

// The colour of the light a level's ground gives: its colours' mean, the strong and bright ones most, as bright as the
// nebulae's hues.
static void ground_light(const Uint32 colors[256], float light[3])
{
	const Uint32 *pixels = b3d_map_colors(1);
	double sum[3] = { 0, 0, 0 };
	for (int c = 1; c < 256; ++c)
	{
		const Uint8 *rgb = (const Uint8 *)&colors[c];
		const float most = SDL_max(rgb[0], SDL_max(rgb[1], rgb[2])) / 255.0f, least = SDL_min(rgb[0], SDL_min(rgb[1], rgb[2])) / 255.0f;
		for (int k = 0; k < 3; ++k)
			sum[k] += (double)pixels[c] * most * (0.1f + most - least) * srgb_to_linear(rgb[k]);
	}
	const double top = SDL_max(sum[0], SDL_max(sum[1], sum[2]));
	for (int k = 0; k < 3; ++k)
		light[k] = top > 0 ? (float)(0.55 * sum[k] / top) : 0.0f;
}

void add_nebula_batch(const L3DFrame *frame, const Uint32 colors[256], const Camera3D *camera, const float *heights,
                      int *instance_count, int *batch_count)
{
	if (!(frame->space || frame->hollow) || !settings3d.effects || *batch_count >= MAX_BATCHES || stars_covered())
		return;

	static const float hues[][2][3] = {
		{ { 0.16f, 0.26f, 0.85f }, { 0.52f, 0.18f, 0.78f } },  // blue and violet
		{ { 0.08f, 0.50f, 0.62f }, { 0.22f, 0.30f, 0.85f } },  // teal and blue
		{ { 0.78f, 0.24f, 0.30f }, { 0.80f, 0.48f, 0.18f } },  // rose and amber
		{ { 0.20f, 0.60f, 0.38f }, { 0.12f, 0.38f, 0.72f } },  // green and sea blue
		{ { 0.62f, 0.20f, 0.62f }, { 0.20f, 0.42f, 0.86f } },  // magenta and blue
	};
	static unsigned int seeded_for = 0;  // b3d_map_generation + 1
	static Uint32 level = 0;
	if (seeded_for != b3d_map_generation + 1)
	{
		seeded_for = b3d_map_generation + 1;
		level = space_seed();
	}
	const float (*hue)[3] = hues[hash32(level) % SDL_arraysize(hues)];
	float glow[2][3];
	if (frame->hollow)
	{
		ground_light(colors, glow[0]);
		for (int k = 0; k < 3; ++k)
			glow[1][k] = 0.7f * glow[0][k];
		hue = (const float (*)[3])glow;
	}

	const float height = heights[frame->star_layer] - stars_below_layer() - NEBULA_DEPTH * rgpu_camera.height_scale;
	float rect[4];
	// (All the window shows of their plane, as far up as the tilted view reaches it: only as far as the map is drawn,
	// they came round in the window's upper half. From behind the ship it reaches the horizon.)
	plane_footprint_world(camera, height, l3d_chase ? -BACKGROUND_AHEAD : -20000.0f, rect);
	if (rect[0] > rect[2] || rect[1] >= rect[3])
		return;
	const float w = rect[2] - rect[0], h = rect[3] - rect[1];
	static Uint32 scrolled_frame = 0;
	if (frame->hollow && ahead == 0 && scrolled_frame != l3d_frame_number)
	{
		scrolled_frame = l3d_frame_number;
		deep_star_scroll += 2.0f + starfield_speed;
	}
	// (They scroll as the deep stars do; deeper, they seem to drift slower.)
	const float scroll = deep_star_scroll + (2.0f + starfield_speed) * ahead;

	const int first = *instance_count;
	for (int i = 0; i < NEBULA_PATCHES && *instance_count < MAX_INSTANCES; ++i)
	{
		const Uint32 seed = hash32(level + (Uint32)i * 977u);
		const float size = w * (0.35f + 0.45f * hash_unit(seed + 1));
		const float turn = hash_unit(seed + 4) * 6.2832f, stretch = 0.7f + 0.6f * hash_unit(seed + 5);
		const float c = cosf(turn), sn = sinf(turn);
		const float sx = size * stretch, sz = size / stretch;
		// (Each comes round again past the far end, out of sight: the span is the view and the patch, as far as its
		// corners reach along z once it is turned.)
		const float reach = (fabsf(sn) * sx + fabsf(c) * sz) / 2;
		const float span = h + 2 * reach;
		const float cx = rect[0] + hash_unit(seed + 2) * w;
		const float cz = rect[1] - reach + fmodf(hash_unit(seed + 3) * span + scroll, span);

		Mat4 transform = mat4_identity();
		transform.m[0] = c * sx;
		transform.m[2] = -sn * sx;
		transform.m[8] = sn * sz;
		transform.m[10] = c * sz;
		// (The quad's corner at the origin: its middle at cx, cz.)
		transform.m[12] = cx - (transform.m[0] + transform.m[8]) / 2;
		transform.m[13] = height;
		transform.m[14] = cz - (transform.m[2] + transform.m[10]) / 2;
		float *instance = instances + *instance_count * 24;
		write_instance_world(instance, &transform, 1.0f);
		motion_key(instance, MOTION_NEBULA, (Uint32)i);
		const float strength = 0.05f + 0.06f * hash_unit(seed + 6);
		for (int k = 0; k < 3; ++k)
			instance[16 + k] = hue[i & 1][k] * strength;
		++*instance_count;
	}
	if (*instance_count == first)
		return;

	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = quad_mesh;
	b->first_instance = first;
	b->instance_count = *instance_count - first;
	b->albedo_texture = nebula_texture;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ADDITIVE;
}

/*
 * The level's weather (b3d_weather, Effects only): snow falling and drifting over the ice planets, at every
 * depth between the ground and the camera, so the air itself shows depth; embers rising from the lava,
 * flickering and fading as they climb; pollen floating and glinting low over the meadows and jungles; in
 * open space (the starfield on) faint dust streaming by. Each lies in a band of heights, spread over what the camera sees
 * there, and comes round again within it.
 */
#define WEATHER_BANDS 5
#define WEATHER_PER_BAND 70

void add_weather_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights,
                              int *instance_count, int *batch_count)
{
	const B3DWeather weather = b3d_weather();
	// In open space, dust drifting by.
	const bool dust = weather == B3D_WEATHER_NONE && frame->space && !stars_covered();
	if ((weather == B3D_WEATHER_NONE && !dust) || !settings3d.effects || *batch_count >= MAX_BATCHES)
		return;
	float ground = heights[0];
	for (int l = 0; l < frame->layer_count; ++l)
		if (frame->layers[l].type == L3D_GROUND)
			ground = heights[l];
	const bool snow = weather == B3D_WEATHER_SNOW, pollen = weather == B3D_WEATHER_POLLEN;
	const bool sand = weather == B3D_WEATHER_SAND, leaves = weather == B3D_WEATHER_LEAVES;
	const bool bubbles = weather == B3D_WEATHER_BUBBLES;
	// (Snow from high up, below the camera; embers only up from the lava; pollen low; sand lowest. Dust no higher than
	// the ships fly: nearer the camera it is out of focus, each grain a soft pale disc over the rock and the ships.)
	const float top = ground + (snow ? 130.0f : pollen || leaves ? 60.0f : sand ? 26.0f : dust ? 70.0f : 80.0f) * rgpu_camera.height_scale;
	const float band = (top - ground) / WEATHER_BANDS;
	const float t = (l3d_frame_number + ahead) / 35.0f;

	const int first = *instance_count;
	for (int k = 0; k < WEATHER_BANDS; ++k)
	{
		const float low = ground + band * k + 4.0f;
		float rect[4];
		plane_footprint_world(camera, low + band / 2, -BACKGROUND_AHEAD, rect);
		if (rect[0] > rect[2] || rect[1] >= rect[3])
			continue;
		const float w = rect[2] - rect[0], h = rect[3] - rect[1];
		const int count = snow || sand ? WEATHER_PER_BAND : dust || pollen ? WEATHER_PER_BAND / 2 : leaves || bubbles ? WEATHER_PER_BAND / 3
		                : WEATHER_PER_BAND * 2 / 3;
		for (int i = 0; i < count && *instance_count < MAX_INSTANCES; ++i)
		{
			const Uint32 seed = hash32((Uint32)(k * 131 + i) * 2654435761u + (snow ? 17u : dust ? 41u : 29u));
			motion_key(instances + *instance_count * 24, MOTION_WEATHER, (Uint32)k << 16 | (Uint32)i);  // (each way writes it)
			const float r0 = hash_unit(seed), r1 = hash_unit(seed + 1), r2 = hash_unit(seed + 2), r3 = hash_unit(seed + 3);
			if (dust)
			{
				// Still in height, streaming down the screen as the ship flies on; faint, bluish. Each a short streak
				// along its way, the faster the longer: as round dots they read in a still picture as stars drawn in
				// front of the rock and the ships (the critic, 2026-12-19).
				const float x = rect[0] + r0 * w;
				const float z = rect[1] + fmodf(r1 * h + t * (34.0f + 22.0f * r2), h);
				const float size = 0.8f + 0.9f * r3;
				Mat4 transform = mat4_identity();
				transform.m[0] = size * 0.5f;
				transform.m[5] = transform.m[10] = size * (1.9f + 1.3f * r2);
				transform.m[12] = x;
				transform.m[13] = low + band * r3;
				transform.m[14] = z;
				float *instance = instances + *instance_count * 24;
				write_instance_world(instance, &transform, 1.0f);
				const float a = (0.17f + 0.15f * r2) * (1.0f - 0.5f * (k + r3) / WEATHER_BANDS);  // (fainter the higher)
				instance[16] = 0.6f * a;
				instance[17] = 0.68f * a;
				instance[18] = 0.85f * a;
				++*instance_count;
				continue;
			}
			if (bubbles)
			{
				// Rising from the floor, wobbling, swelling a little as they go; drifting with the water.
				const float speed = 6.0f + 6.0f * r2;
				const float through = fmodf(r3 * band * WEATHER_BANDS + t * speed, band * WEATHER_BANDS) / (band * WEATHER_BANDS);
				const float wobble = sinf(t * (2.0f + 2.0f * r1) + r0 * 6.2832f) * 1.5f;
				Mat4 transform = mat4_identity();
				const float size = (1.2f + 1.8f * r1) * (0.8f + 0.4f * through);
				transform.m[0] = transform.m[5] = transform.m[10] = size;
				transform.m[12] = rect[0] + fmodf(r0 * w + wobble + w, w);
				transform.m[13] = ground + 2.0f + band * WEATHER_BANDS * through;
				transform.m[14] = rect[1] + fmodf(r1 * h + t * 1.5f, h);
				float *instance = instances + *instance_count * 24;
				write_instance_world(instance, &transform, 1.0f);
				const float a = 0.5f * sinf(through * 3.14159f);
				instance[16] = 0.7f * a;
				instance[17] = 0.92f * a;
				instance[18] = 1.0f * a;
				++*instance_count;
				continue;
			}
			if (sand || leaves)
			{
				// Blown along by the wind, to the right and a little down the screen: sand in streaks low over the
				// ground, fast; leaves slower, fluttering (their width beating as they turn), bobbing up and down.
				const float speed = sand ? 70.0f + 50.0f * r2 : 22.0f + 16.0f * r2;
				const float x = rect[0] + fmodf(r0 * w + t * speed, w);
				const float z = rect[1] + fmodf(r1 * h + t * speed * 0.18f, h);
				const float bob = leaves ? sinf(t * (1.5f + r3) + r0 * 6.2832f) * band * 0.4f : 0.0f;
				const float size = sand ? 1.4f + 0.8f * r3 : 4.5f + 2.0f * r3;
				const float flutter = leaves ? 0.35f + 0.65f * fabsf(sinf(t * (3.0f + 3.0f * r2) + r1 * 6.2832f)) : 3.5f;
				Mat4 transform = mat4_identity();
				transform.m[0] = size * flutter;
				transform.m[5] = transform.m[10] = size;
				if (leaves)
				{
					// Turned its own way, turning slowly as it goes; fluttering across its width.
					const float angle = r0 * 6.2832f + t * (0.8f + 1.2f * r1) * (i % 2 ? 1 : -1);
					const float ca = cosf(angle), sa = sinf(angle);
					transform.m[0] = ca * size;
					transform.m[1] = sa * size;
					transform.m[4] = -sa * size * flutter;
					transform.m[5] = ca * size * flutter;
				}
				transform.m[12] = x;
				transform.m[13] = low + band * (0.5f + 0.4f * (r3 - 0.5f)) + bob;
				transform.m[14] = z;
				float *instance = instances + *instance_count * 24;
				write_instance_world(instance, &transform, 1.0f);
				// (Blended, not added: pale sand over the ground, autumn leaves over the grass.)
				static const float sand_rgb[3] = { 0.86f, 0.7f, 0.46f };
				static const float leaf_rgb[3][3] = { { 0.78f, 0.56f, 0.1f }, { 0.62f, 0.28f, 0.06f }, { 0.5f, 0.56f, 0.12f } };
				const float *rgb = sand ? sand_rgb : leaf_rgb[i % 3];
				for (int c = 0; c < 3; ++c)
					instance[16 + c] = rgb[c] * (0.8f + 0.4f * r2);
				instance[19] = sand ? 0.45f + 0.25f * r1 : 1.0f;
				++*instance_count;
				continue;
			}
			if (pollen)
			{
				// Floating up and down in its band, wandering slowly; glinting now and then.
				const float x = rect[0] + fmodf(r0 * w + sinf(t * (0.3f + 0.3f * r2) + r1 * 6.2832f) * 8.0f + w, w);
				const float z = rect[1] + fmodf(r1 * h + t * (2.0f + 2.0f * r3), h);
				const float glint = 0.5f + 0.5f * sinf(t * (1.2f + 1.6f * r1) + r3 * 6.2832f);
				Mat4 transform = mat4_identity();
				transform.m[0] = transform.m[5] = transform.m[10] = 1.2f + 0.9f * r2;
				transform.m[12] = x;
				transform.m[13] = low + band * (0.5f + 0.4f * sinf(t * (0.4f + 0.4f * r0) + r2 * 6.2832f));
				transform.m[14] = z;
				float *instance = instances + *instance_count * 24;
				write_instance_world(instance, &transform, 1.0f);
				const float a = (0.15f + 0.5f * glint * glint) * (0.7f + 0.3f * r0);
				instance[16] = 1.0f * a;
				instance[17] = 0.95f * a;
				instance[18] = 0.45f * a;
				++*instance_count;
				continue;
			}
			// Through its band: snow down, embers up; faint at the band's ends, where it comes round.
			const float speed = snow ? 4.0f + 3.0f * r2 : 7.0f + 6.0f * r2;
			const float through = fmodf(r3 * band + t * speed, band) / band;
			const float height = snow ? low + band * (1 - through) : low + band * through;
			const float fade = sinf(through * 3.14159f);
			// Snow drifts down the screen with a little sway; embers waver as they climb.
			const float drift = snow ? t * (9.0f + 5.0f * r1) : t * 2.0f;
			const float sway = sinf(t * (0.6f + 0.8f * r2) + r0 * 6.2832f) * (snow ? 5.0f : 3.0f);
			const float x = rect[0] + fmodf(r0 * w + sway + w, w);
			const float z = rect[1] + fmodf(r1 * h + drift, h);
			const float size = snow ? 1.5f + 1.3f * r2 : 1.0f + 0.7f * r3;

			Mat4 transform = mat4_identity();
			transform.m[0] = transform.m[5] = transform.m[10] = size;
			if (!snow)
			{
				// An ember is a short thread, drawn out up its way and leaning as it wavers. (Round, orange and as large as
				// a shot they were taken for shots, sixty of them over THE CORE's lava: 2026-12-30.)
				const float lean = 0.5f * cosf(t * (0.6f + 0.8f * r2) + r0 * 6.2832f), length = size * (2.4f + 1.4f * r1);
				transform.m[0] = size * 0.6f;
				transform.m[4] = lean * length;
				transform.m[5] = length;
			}
			transform.m[12] = x;
			transform.m[13] = height;
			transform.m[14] = z;
			float *instance = instances + *instance_count * 24;
			write_instance_world(instance, &transform, 1.0f);
			if (snow)
			{
				// (Fainter over the ships: near the camera a flake was a white disc the size of a shot.)
				const float a = (0.6f + 0.35f * r3) * fade * (k > WEATHER_BANDS / 2 ? 0.55f : 1.0f);
				instance[16] = 0.9f * a;
				instance[17] = 0.94f * a;
				instance[18] = 1.0f * a;
			}
			else
			{
				// Bright as they leave the lava, dimmer as they climb; flickering.
				const float flicker = 0.7f + 0.3f * sinf(t * (9.0f + 7.0f * r1) + r0 * 6.2832f);
				const float a = (0.5f + 0.3f * r0) * fade * (1.1f - 0.8f * (float)k / WEATHER_BANDS) * flicker;
				instance[16] = 1.4f * a;
				instance[17] = 0.42f * a;
				instance[18] = 0.07f * a;
			}
			++*instance_count;
		}
	}
	if (*instance_count == first)
		return;

	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = billboard_mesh;
	b->first_instance = first;
	b->instance_count = *instance_count - first;
	b->albedo_texture = leaves ? leaf_texture : bubbles ? ring_texture : particle_texture;
	b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = sand || leaves ? BTBH_GPU_SCENE_BLEND_ALPHA : BTBH_GPU_SCENE_BLEND_ADDITIVE;
}

/*
 * A distant planet under deep space, deeper than the nebula: a sphere with one of the jukebox's planet surfaces
 * (by the level's background 1 map: which surface, its tint, size and place), its axis lying along the screen so its
 * bands run across, turning slowly (its texture wraps round), drifting by far slower than the stars and coming round
 * again after a long while. Lit as the models are lit, from the sun, its shading baked into the mesh's colours (it is
 * unlit, so no shadow of the level falls so deep); a halo of its atmosphere round it. Effects only.
 */
#define WORLD_DEPTH 1700.0f  // game pixels below the game's stars
#define WORLD_TILT 0.35f     // its axis leans this much towards the camera
#define RINGED_TILT -0.15f   // that of a planet with rings: away from it, so its rings lie open under every tilt of the view
#define RINGED_ROLL 0.42f    // and over to the side (radians)
#define RING_INNER 1.28f     // its rings, of its radius
#define RING_OUTER 2.25f

static void world_axes(bool ringed, float x[3], float y[3], float z[3])
{
	// Local y (the poles) up the screen and a little towards the camera, local x along the screen's x.
	const float tilt = ringed ? RINGED_TILT : WORLD_TILT, len = sqrtf(1 + tilt * tilt);
	const float roll = ringed ? RINGED_ROLL : 0, s = sinf(roll), c = cosf(roll);
	x[0] = c, x[1] = 0, x[2] = s;
	y[0] = s / len, y[1] = tilt / len, y[2] = -c / len;
	z[0] = x[1] * y[2] - x[2] * y[1];
	z[1] = x[2] * y[0] - x[0] * y[2];
	z[2] = x[0] * y[1] - x[1] * y[0];
}

// Smooth noise along a line, in [0, 1).
static float bands(float x, Uint32 seed)
{
	const float at = floorf(x), f = x - at;
	return hash_unit(seed + (Uint32)at) + (hash_unit(seed + (Uint32)at + 1) - hash_unit(seed + (Uint32)at)) * f * f * (3 - 2 * f);
}

// The rings, flat round the planet's middle: bands of ice and dust with gaps between, thin where they end, and the
// planet's shadow over them behind it.
static BTBHGPUTexture *create_world_ring_texture(void)
{
	enum { SIZE = 1024 };
	static Uint32 pixels[SIZE * SIZE];
	float ax[3], ay[3], az[3];
	world_axes(true, ax, ay, az);
	float light[3] = { -sun_direction[0], -sun_direction[1], -sun_direction[2] };
	const float ll = sqrtf(light[0] * light[0] + light[1] * light[1] + light[2] * light[2]);
	for (int c = 0; c < 3; ++c)
		light[c] /= ll;
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			const float px = ((x + 0.5f) / SIZE * 2 - 1) * RING_OUTER, pz = ((y + 0.5f) / SIZE * 2 - 1) * RING_OUTER;
			const float r = sqrtf(px * px + pz * pz), t = (r - RING_INNER) / (RING_OUTER - RING_INNER);
			float alpha = 0, shade = 1;
			if (t > 0 && t < 1)
			{
				const float broad = bands(t * 9, 3301u), fine = bands(t * 60, 3302u);
				alpha = 0.12f + 0.75f * broad * (0.55f + 0.45f * fine);
				alpha *= SDL_min(1.0f, t * 9) * SDL_min(1.0f, (1 - t) * 14);
				const float gap = fabsf(t - 0.62f) / 0.028f;  // (one wide gap)
				alpha *= gap < 1 ? 0.08f : SDL_min(1.0f, 0.08f + (gap - 1) * 1.5f);
				shade = 0.62f + 0.5f * bands(t * 23, 3303u);
				// In the planet's shadow: the way to the sun passes through the planet.
				float p[3], along = 0, miss = 0;
				for (int c = 0; c < 3; ++c)
				{
					p[c] = ax[c] * px + az[c] * pz;
					along += p[c] * light[c];
				}
				for (int c = 0; c < 3; ++c)
					miss += (p[c] - along * light[c]) * (p[c] - along * light[c]);
				if (along < 0)
					shade *= 0.24f + 0.76f * SDL_clamp((sqrtf(miss) - 0.82f) / 0.26f, 0.0f, 1.0f);
			}
			const Uint8 rgba[4] = { (Uint8)SDL_min(255.0f, 214 * shade), (Uint8)SDL_min(255.0f, 200 * shade),
			                        (Uint8)SDL_min(255.0f, 176 * shade), (Uint8)(255 * alpha) };
			memcpy(&pixels[y * SIZE + x], rgba, 4);
		}
	BTBHGPUTexture *texture = create_texture_filtered(SIZE, SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, SIZE, SIZE);
	return texture;
}

static BTBHGPUCustomMesh *create_world_mesh(bool ringed)
{
	enum { SLICES = 64, STACKS = 32, VERTICES = (SLICES + 1) * (STACKS + 1) };
	static float vertices[VERTICES * 24];
	static uint32_t indices[SLICES * STACKS * 6];
	float ax[3], ay[3], az[3];
	world_axes(ringed, ax, ay, az);
	float light[3] = { -sun_direction[0], -sun_direction[1], -sun_direction[2] };
	const float ll = sqrtf(light[0] * light[0] + light[1] * light[1] + light[2] * light[2]);
	for (int c = 0; c < 3; ++c)
		light[c] /= ll;
	int v = 0;
	for (int j = 0; j <= STACKS; ++j)
		for (int i = 0; i <= SLICES; ++i, ++v)
		{
			const float lat = (float)M_PI * j / STACKS, lon = 2 * (float)M_PI * i / SLICES;
			const float n[3] = { sinf(lat) * cosf(lon), cosf(lat), sinf(lat) * sinf(lon) };
			float *out = &vertices[v * 24];
			memset(out, 0, 24 * sizeof(float));
			memcpy(out, n, sizeof(n));
			memcpy(out + 3, n, sizeof(n));
			out[6] = (float)i / SLICES;
			out[7] = (float)j / STACKS;
			out[8] = 1, out[11] = 1;
			// Lit by the sun: its normal in the world (as the instance turns it), a soft terminator, a faint night.
			const float wn[3] = { ax[0] * n[0] + ay[0] * n[1] + az[0] * n[2], ax[1] * n[0] + ay[1] * n[1] + az[1] * n[2],
			                      ax[2] * n[0] + ay[2] * n[1] + az[2] * n[2] };
			const float d = wn[0] * light[0] + wn[1] * light[1] + wn[2] * light[2];
			const float t = SDL_clamp((d + 0.15f) / 0.6f, 0.0f, 1.0f);
			const float lit = 0.05f + 0.95f * t * t * (3 - 2 * t);
			out[12] = out[13] = out[14] = lit;
			out[15] = 1;
		}
	int k = 0;
	for (int j = 0; j < STACKS; ++j)
		for (int i = 0; i < SLICES; ++i)
		{
			const uint32_t a = (uint32_t)(j * (SLICES + 1) + i), b = a + 1, c = a + SLICES + 1, d = c + 1;
			indices[k++] = a, indices[k++] = c, indices[k++] = b;
			indices[k++] = b, indices[k++] = c, indices[k++] = d;
		}
	BTBHGPUCustomMeshReport report;
	BTBHGPUCustomMesh *mesh = btbh_gpu_window_custom_mesh_create(window, vertices, sizeof(vertices), VERTICES, indices,
	                                                             (uint32_t)k, &report);
	if (mesh == NULL)
		fprintf(stderr, "warning: planet mesh: %s\n", report.message);
	return mesh;
}

// The rings of the planet, if it has them: a flat sheet through its middle, which the planet itself cuts (it is drawn
// first, and hides the part behind it).
static void add_ring_batch(const Mat4 *planet, int *instance_count, int *batch_count)
{
	if (*batch_count >= MAX_BATCHES || *instance_count >= MAX_INSTANCES)
		return;
	Mat4 transform = *planet;
	for (int c = 0; c < 3; ++c)
	{
		transform.m[c] *= 2 * RING_OUTER;
		transform.m[8 + c] *= 2 * RING_OUTER;
		transform.m[12 + c] -= (transform.m[c] + transform.m[8 + c]) / 2;  // (the quad's corner)
	}
	float *instance = instances + *instance_count * 24;
	write_instance_world(instance, &transform, 1.0f);
	motion_key(instance, MOTION_PLANET, 2);
	for (int c = 0; c < 3; ++c)
		instance[16 + c] = 0.55f;
	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = quad_mesh;
	b->first_instance = (*instance_count)++;
	b->instance_count = 1;
	b->albedo_texture = world_ring_texture;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ALPHA;
	b->cull_mode = BTBH_GPU_SCENE_CULL_NONE;
}

void add_planet_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights,
                             int *instance_count, int *batch_count)
{
	planet_shown = false;
	if (!frame->space || !settings3d.effects || *batch_count + 2 > MAX_BATCHES || stars_covered() ||
	    *instance_count + 2 > MAX_INSTANCES)
		return;

	// The level's planet, and where its drift began (the deep stars' scroll when the level's map came).
	// (The same map again, as a level's sections load it, is the same planet going on where it was.)
	static unsigned int seeded_for = 0;  // b3d_map_generation + 1
	static Uint32 level = 0;
	static float scroll_start = 0;
	if (seeded_for != b3d_map_generation + 1)
	{
		const Uint32 was = level;
		level = hash32(space_seed() ^ 0x5bd1e995u);
		if (level != was || seeded_for == 0)
			scroll_start = deep_star_scroll;
		seeded_for = b3d_map_generation + 1;
	}
	static const struct
	{
		J3DTexture texture;
		float tint[3];
		float air[3];  // its halo's light
		bool ringed;
	} kinds[] = {
		// (The gas giants dimmer than their surface is painted: the player's shots, orange, were lost over amber bands.)
		{ J3D_TEXTURE_GAS_GIANT, { 0.7f, 0.74f, 0.8f }, { 0.077f, 0.121f, 0.187f }, false },
		{ J3D_TEXTURE_GAS_GIANT, { 0.78f, 0.56f, 0.46f }, { 0.12f, 0.08f, 0.07f }, false },  // rust and cream
		{ J3D_TEXTURE_GAS_GIANT, { 0.6f, 0.56f, 0.95f }, { 0.07f, 0.09f, 0.2f }, false },    // violet
		{ J3D_TEXTURE_GAS_GIANT, { 0.72f, 0.7f, 0.66f }, { 0.07f, 0.08f, 0.09f }, true },    // with rings
		{ J3D_TEXTURE_TERRAN, { 1.0f, 1.0f, 1.0f }, { 0.077f, 0.121f, 0.187f }, false },
		{ J3D_TEXTURE_TERRAN, { 1.35f, 0.82f, 0.45f }, { 0.13f, 0.09f, 0.06f }, false },         // an arid world
		{ J3D_TEXTURE_MOON, { 0.85f, 0.85f, 0.9f }, { 0.012f, 0.013f, 0.016f }, false },
		{ J3D_TEXTURE_ICE, { 0.78f, 0.86f, 0.95f }, { 0.06f, 0.1f, 0.15f }, false },
		{ J3D_TEXTURE_EMBER, { 1.35f, 1.25f, 1.2f }, { 0.12f, 0.035f, 0.015f }, false },
	};
	static int forced = -2;  // (TYR3D_PLANET)
	if (forced == -2)
		forced = SDL_getenv("TYR3D_PLANET") != NULL ? SDL_atoi(SDL_getenv("TYR3D_PLANET")) : -1;
	const int kind = (int)((forced >= 0 ? (Uint32)forced : level) % SDL_arraysize(kinds));
	const J3DTexture texture = kinds[kind].texture;
	const bool ringed = kinds[kind].ringed;
	if (world_textures[texture] == NULL)
	{
		int tw, th;
		const Uint32 *pixels = jukebox3d_planet_texture(texture, &tw, &th);
		BTBHGPUTextureReport report;
		world_textures[texture] = btbh_gpu_window_texture_create_rgba8_ex(
			window, (const uint8_t *)pixels, (uint32_t)tw, (uint32_t)th, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR,
			BTBH_GPU_TEXTURE_WRAP_REPEAT, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, &report);
	}
	if (world_meshes[ringed] == NULL)
		world_meshes[ringed] = create_world_mesh(ringed);
	if (ringed && world_ring_texture == NULL)
		world_ring_texture = create_world_ring_texture();
	if (world_textures[texture] == NULL || world_meshes[ringed] == NULL)
		return;

	// Where: in the part of its plane the steady view shows (shown_view, not the shaken camera: the planet doesn't
	// change size and place as the view shakes), as far up as the window shows it (not only as far as the map is
	// drawn: it comes round above the view, not in it).
	const float height = heights[frame->star_layer] - stars_below_layer() - WORLD_DEPTH * rgpu_camera.height_scale;
	float rect[4];
	plane_footprint_world(&shown_view.camera, height, -20000.0f, rect);
	if (rect[0] > rect[2] || rect[1] >= rect[3])
		return;
	const float w = rect[2] - rect[0], h = rect[3] - rect[1];
	const float radius = w * (0.11f + 0.08f * hash_unit(level + 1)) * (ringed ? 0.72f : 1.0f);
	// (Its halo reaches 1.25 radii round it, and standing up off its plane it shows beyond where the plane leaves the
	// window, the further the slanter the view's rays: it comes round once that far out of sight.)
	const float reach = (ringed ? RING_OUTER : 1.25f) * radius / plane_grazing(&shown_view.camera);
	// Down the screen at a tenth of the stars' pace, a long gap before it comes round; first seen up the view.
	const float span = h + 2 * reach + h;
	const float drift = (deep_star_scroll - scroll_start + (2.0f + starfield_speed) * ahead) * 0.1f;
	const float cx = rect[0] + w * (0.2f + 0.6f * hash_unit(level + 2));
	const float cz = rect[1] - reach + fmodf(reach + h * 0.35f + drift, span);
	if (cz - reach > rect[3] || cz + reach < rect[1])
		return;

	float ax[3], ay[3], az[3];
	world_axes(ringed, ax, ay, az);
	if (l3d_sideways)
	{
		// Seen from the side the view is turned a quarter clockwise (the window's up is world -X, its right -Z): the
		// planet turned with it, so its poles stand up the window as in the other levels (its bands ran up and down;
		// its light, baked into the mesh, turns with it too).
		float *axes[3] = { ax, ay, az };
		for (int a = 0; a < 3; ++a)
		{
			const float v[3] = { axes[a][0], axes[a][1], axes[a][2] };
			axes[a][0] = v[2], axes[a][1] = v[1], axes[a][2] = -v[0];
		}
	}
	Mat4 transform = mat4_identity();
	for (int c = 0; c < 3; ++c)
	{
		transform.m[c] = ax[c] * radius;
		transform.m[4 + c] = ay[c] * radius;
		transform.m[8 + c] = az[c] * radius;
	}
	transform.m[12] = cx;
	transform.m[13] = height;
	transform.m[14] = cz;
	planet_shown = true;
	memcpy(planet_centre, &transform.m[12], sizeof(planet_centre));
	planet_radius = radius;
	hide_stars_over_planet(camera, star_instances_first, star_instances_count);
	const int first = *instance_count;
	float *instance = instances + *instance_count * 24;
	write_instance_world(instance, &transform, 1.0f);
	motion_key(instance, MOTION_PLANET, 0);
	for (int c = 0; c < 3; ++c)
		instance[16 + c] = kinds[kind].tint[c];
	++*instance_count;

	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = world_meshes[ringed];
	b->first_instance = first;
	b->instance_count = 1;
	b->albedo_texture = world_textures[texture];
	b->uv_offset_x = fmodf((l3d_frame_number + ahead) * 0.00004f, 1.0f);  // (turning)
	b->unlit_enabled = 1;
	b->cull_mode = BTBH_GPU_SCENE_CULL_BACK;

	// Its atmosphere's halo, in its own light.
	Mat4 halo = mat4_identity();
	halo.m[0] = halo.m[5] = halo.m[10] = radius * 2.5f;
	halo.m[12] = cx;
	halo.m[13] = height;
	halo.m[14] = cz;
	instance = instances + *instance_count * 24;
	write_instance_world(instance, &halo, 1.0f);
	motion_key(instance, MOTION_PLANET, 1);
	for (int c = 0; c < 3; ++c)
		instance[16 + c] = kinds[kind].air[c];
	instance[19] = 1;
	b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = billboard_mesh;
	b->first_instance = (*instance_count)++;
	b->instance_count = 1;
	b->albedo_texture = particle_texture;
	b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ADDITIVE;

	if (ringed)
		add_ring_batch(&transform, instance_count, batch_count);
}

/*
 * Shooting stars in deep space (the starfield on, Effects only): now and then a meteor streaks across the deep
 * space under the stars, a bright head and a tail fading behind it, gone in under a second; when, where and which way
 * by the time, so they come unevenly.
 */
#define METEOR_SLOTS 2       // that many may fly at once
#define METEOR_PERIOD 4.5f   // seconds: each slot's turn comes round
#define METEOR_LIFE 0.7f     // seconds a meteor flies
#define METEOR_DEPTH 500.0f  // game pixels below the game's stars
#define METEOR_GLOWS 64      // along its tail, overlapping (32 smaller ones read as a row of dots)

void add_meteor_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights, int *instance_count,
                             int *batch_count)
{
	if (!frame->space || !settings3d.effects || *batch_count >= MAX_BATCHES || stars_covered())
		return;
	const float height = heights[frame->star_layer] - stars_below_layer() - METEOR_DEPTH * rgpu_camera.height_scale;
	float rect[4];
	plane_footprint_world(camera, height, -BACKGROUND_AHEAD, rect);
	if (rect[0] > rect[2] || rect[1] >= rect[3])
		return;
	const float w = rect[2] - rect[0], h = rect[3] - rect[1];
	const float t = (l3d_frame_number + ahead) / 35.0f;
	const int first = *instance_count;
	for (int m = 0; m < METEOR_SLOTS; ++m)
	{
		const float slot_t = t + m * METEOR_PERIOD * 0.5f;
		const Uint32 turn = (Uint32)floorf(slot_t / METEOR_PERIOD);
		const Uint32 seed = hash32(turn * 2654435761u + (Uint32)m * 97u);
		if (hash_unit(seed) < 0.35f)
			continue;  // (not every turn: they come unevenly)
		// Its start within the period, so they don't keep time.
		const float start = hash_unit(seed + 1) * (METEOR_PERIOD - METEOR_LIFE);
		const float age = (fmodf(slot_t, METEOR_PERIOD) - start) / METEOR_LIFE;
		if (age < 0 || age > 1)
			continue;
		const float angle = (hash_unit(seed + 2) < 0.5f ? 0.35f : (float)M_PI - 0.35f) + (hash_unit(seed + 3) - 0.5f) * 0.8f;
		const float dx = cosf(angle), dz = sinf(angle);
		const float x0 = rect[0] + w * (0.15f + 0.7f * hash_unit(seed + 4)), z0 = rect[1] + h * (0.1f + 0.5f * hash_unit(seed + 5));
		const float travel = w * (0.35f + 0.25f * hash_unit(seed + 6));
		const float hx = x0 + dx * travel * age, hz = z0 + dz * travel * age;
		const float tail = travel * 0.45f * SDL_min(1.0f, age * 3);
		const float fade = SDL_min(1.0f, (1 - age) * 4) * SDL_min(1.0f, age * 8);
		const float spacing = tail / (METEOR_GLOWS - 1);
		for (int g = 0; g < METEOR_GLOWS && *instance_count < MAX_INSTANCES; ++g)
		{
			const float k = (float)g / (METEOR_GLOWS - 1);  // 0 the head, 1 the tail's end
			Mat4 transform = mat4_identity();
			const float dot = 9.0f * (1 - k * 0.75f) * rgpu_camera.height_scale;  // (the tail's glows' own size)
			const float size = g == 0 ? 14.0f * rgpu_camera.height_scale : SDL_max(dot, spacing * 2.5f);
			transform.m[0] = transform.m[5] = transform.m[10] = size;
			transform.m[12] = hx - dx * tail * k;
			transform.m[13] = height;
			transform.m[14] = hz - dz * tail * k;
			float *instance = instances + *instance_count * 24;
			write_instance_world(instance, &transform, 1.0f);
			motion_key(instance, MOTION_METEOR, seed * 32u + (Uint32)g);
			// (Twice as many glows, wider where they'd part: dimmer each, so the tail is about as bright.)
			const float a = fade * (g == 0 ? 1.0f : 0.45f * (1 - k) * (1 - k) * 0.5f * sqrtf(dot / size));
			instance[16] = 0.75f * a;
			instance[17] = 0.85f * a;
			instance[18] = 1.0f * a;
			instance[19] = 1;
			++*instance_count;
		}
	}
	if (*instance_count == first)
		return;
	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = billboard_mesh;
	b->first_instance = first;
	b->instance_count = *instance_count - first;
	b->albedo_texture = particle_texture;
	b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ADDITIVE;
}

/*
 * Gulls over the sea levels (b3d_birds, Effects only): a few flocks, each in a loose V, flying their own heading over
 * the water at a height of their own, wings beating and gliding by turns; they come round again across the view.
 */
#define BIRD_FLOCKS 3
#define BIRDS_PER_FLOCK 5

void add_bird_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights, int *instance_count,
                           int *batch_count)
{
	if (!b3d_birds() || !settings3d.effects || *batch_count >= MAX_BATCHES)
		return;
	float ground = heights[0];
	for (int l = 0; l < frame->layer_count; ++l)
		if (frame->layers[l].type == L3D_GROUND)
			ground = heights[l];
	const float t = (l3d_frame_number + ahead) / 35.0f;
	const int first = *instance_count;
	for (int f = 0; f < BIRD_FLOCKS; ++f)
	{
		const Uint32 seed = hash32((Uint32)f * 7919u + 1234u);
		const float height = ground + (26.0f + 16.0f * hash_unit(seed)) * rgpu_camera.height_scale;
		float rect[4];
		plane_footprint_world(camera, height, -BACKGROUND_AHEAD, rect);
		if (rect[0] > rect[2] || rect[1] >= rect[3])
			continue;
		const float w = rect[2] - rect[0], h = rect[3] - rect[1];
		// Its heading: across the screen, one way or the other, a little up or down it.
		const float heading = (hash_unit(seed + 1) < 0.5f ? 0.0f : (float)M_PI) + (hash_unit(seed + 2) - 0.5f) * 1.2f;
		const float dx = cosf(heading), dz = sinf(heading);
		const float speed = 14.0f + 8.0f * hash_unit(seed + 3);
		// Round again after crossing the view and as much again (the scroll carries them down the screen too).
		const float span_x = w * 2, span_z = h * 2;
		const float cx = rect[0] - w * 0.5f + fmodf(hash_unit(seed + 4) * span_x + dx * speed * t + span_x * 64, span_x);
		const float cz = rect[1] - h * 0.5f + fmodf(hash_unit(seed + 5) * span_z + dz * speed * t + span_z * 64, span_z);
		for (int b = 0; b < BIRDS_PER_FLOCK && *instance_count < MAX_INSTANCES; ++b)
		{
			const Uint32 bs = hash32(seed + (Uint32)b * 31u);
			// A loose V behind the leader.
			const int rank = (b + 1) / 2, side = b % 2 ? 1 : -1;
			const float back = rank * 14.0f + hash_unit(bs) * 4.0f, out = side * rank * 12.0f + (hash_unit(bs + 1) - 0.5f) * 4.0f;
			const float x = cx - dx * back - dz * out, z = cz - dz * back + dx * out;
			// Beating its wings a while, then gliding (the span squeezes as the wings beat).
			const float phase = t * 1.3f + hash_unit(bs + 2) * 6.2832f;
			const float beating = sinf(phase * 0.35f) > -0.2f ? 1.0f : 0.0f;
			const float flap = beating * sinf(phase * 6.0f);
			const float span = 15.0f + 4.0f * hash_unit(bs + 3);
			Mat4 transform = mat4_identity();
			// (The texture's x along the wings, its -y the head: turned to the heading.)
			const float fx = -dz, fz = dx;  // its right
			transform.m[0] = fx * span * (0.75f + 0.25f * flap);
			transform.m[2] = fz * span * (0.75f + 0.25f * flap);
			transform.m[4] = dx * span * 0.5f;
			transform.m[6] = dz * span * 0.5f;
			transform.m[5] = 0;
			transform.m[8] = 0, transform.m[9] = 1, transform.m[10] = 0;
			transform.m[12] = x;
			transform.m[13] = height + flap * 0.6f;
			transform.m[14] = z;
			float *instance = instances + *instance_count * 24;
			write_instance_world(instance, &transform, 1.0f);
			motion_key(instance, MOTION_BIRD, (Uint32)f << 16 | (Uint32)b << 1);
			for (int c = 0; c < 3; ++c)
				instance[16 + c] = 0.82f;
			instance[19] = 1;
			++*instance_count;
			// Its shadow on the water, cast along the sun's light.
			if (*instance_count < MAX_INSTANCES)
			{
				const float drop = (transform.m[13] - ground) / SDL_max(-sun_direction[1], 0.2f);
				transform.m[12] += sun_direction[0] * drop;
				transform.m[13] = ground + 0.5f;
				transform.m[14] += sun_direction[2] * drop;
				instance = instances + *instance_count * 24;
				write_instance_world(instance, &transform, 1.0f);
				motion_key(instance, MOTION_BIRD, (Uint32)f << 16 | (Uint32)b << 1 | 1);
				instance[16] = instance[17] = instance[18] = 0;
				instance[19] = 0.28f;
				++*instance_count;
			}
		}
	}
	if (*instance_count == first)
		return;
	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = billboard_mesh;
	b->first_instance = first;
	b->instance_count = *instance_count - first;
	b->albedo_texture = gull_texture;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ALPHA;
}

// Appends the starfield outside the playfield (inside it, the captured layer has the stars).
// A composed background 1 has the stars in it already.
#define STAR_FAINTEST 72

void add_star_batch(const L3DFrame *frame, const bool *composed, const Camera3D *camera,
                           const float *heights, const Uint32 colors[256], int *instance_count, int *batch_count)
{
	star_instances_count = 0;
	if (frame->star_count == 0 || *batch_count >= MAX_BATCHES || stars_covered())
		return;
	// (Where the star layer's capture is drawn it shows the field's stars; where it isn't, as under HD tiles,
	// these are all of them.)
	const bool relief = relief_frame(frame, composed);
	bool everywhere = false;
	for (int i = 0; i < frame->background_count; ++i)
		if (frame->backgrounds[i].layer == frame->star_layer)
		{
			if (composed[i])
				return;
			everywhere |= capture_hidden(frame, &frame->backgrounds[i], composed[i], relief);
		}

	const float height = heights[frame->star_layer] - stars_below_layer();
	float rect[4];
	plane_footprint(camera, height, rect);
	if (rect[0] > rect[2])
		return;

	static B3DStar stars[MAX_STARS];
	const int count = b3d_collect_stars(frame, rect[0], rect[1], rect[2], rect[3], everywhere, stars,
	                                    SDL_min(MAX_STARS, MAX_INSTANCES - *instance_count));
	if (count == 0)
		return;

	for (int s = 0; s < count; ++s)
	{
		Mat4 transform = mat4_identity();
		// The game's star is a pixel, a bright one a cross of five (id's low bits: which): in 3D one round light in the
		// middle's place, larger the brighter it is, its rays seen in the brightest. (The crosses and squares of one blue
		// were the one thing left of the game's pixels in space.) A star the level's filter leaves all but black isn't
		// drawn (DREAD-NOT).
		const Uint8 *rgba = (const Uint8 *)&colors[stars[s].color];
		const Uint8 most = SDL_max(rgba[0], SDL_max(rgba[1], rgba[2]));
		const float size = (stars[s].id & 7) != 0 || most < STAR_FAINTEST ? 0.0f : 2.6f + 6.0f * srgb_to_linear(most);
		transform.m[0] = transform.m[5] = transform.m[10] = size;
		transform.m[12] = stars[s].x + 0.5f;
		transform.m[13] = height;
		transform.m[14] = stars[s].z + 0.5f;
		float *instance = instances + (*instance_count + s) * 24;
		write_instance(instance, &transform, 1.0f);
		motion_key(instance, MOTION_STAR, stars[s].id);
		star_light(rgba, stars[s].id >> 9, &instance[16]);
	}
	star_batch(*instance_count, count, batch_count);
	star_instances_first = *instance_count;
	star_instances_count = count;
	*instance_count += count;
}

