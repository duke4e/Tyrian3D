/*
 * Tyrian3D: GPU presentation through the BTBH renderer. See render_gpu.h.
 *
 * The renderer is split over render_gpu*.c, which share render_gpu_internal.h (the list of files is
 * there). This one holds the device, the window and the shared textures, meshes and shaders
 * (rgpu_init, rgpu_shutdown), the helpers every presentation path uses (frames, the canvas, the
 * blurred scene) and the 2D presentation (rgpu_present_2d, the frosted glass of the screens).
 */
#include "render_gpu_internal.h"

// Direction the sun's light travels: from above and the top left of the screen, as the sprites
// are lit. TYR3D_SUN=<x>,<y>,<z> overrides it, for tuning.
float sun_direction[3] = { 0.6f, -1.0f, 0.6f };

RGPUCamera rgpu_camera = {
	.tilt_degrees = 20.0f,
	.fov_degrees = 30.0f,
	.height_scale = 1.0f,
};

static BTBHGPUDevice *device = NULL;
BTBHGPUWindow *window = NULL;
BTBHGPUShaderFormat shader_format;

BTBHGPUTexture *screen_texture = NULL;  // 2D screen / HUD overlay, 320x200
BTBHGPUTexture *panel_texture = NULL;
BTBHGPUTexture *panel_art = NULL;  // an upscaled picture of the panel, or NULL (hud_panel_hd)
BTBHGPUTexture *layer_atlas = NULL;     // 3D layers, 320 x ATLAS_H
BTBHGPUTexture *tile_atlas = NULL;      // background map tiles (background3d.h)
BTBHGPUTexture *white_texture = NULL;   // 1x1, for flat-coloured quads
BTBHGPUTexture *particle_texture = NULL;  // a soft round dot
BTBHGPUTexture *fire_texture = NULL;      // a billowing puff (Destruct's and the rail's fire and smoke, scorch marks)
BTBHGPUTexture *burning_texture = NULL, *smoking_texture = NULL;  // the explosions' puffs, stage by stage
BTBHGPUTexture *ring_texture = NULL;      // a soft ring (shock waves)
BTBHGPUTexture *star_texture = NULL;      // a star of space: a round light with fine rays
BTBHGPUTexture *nebula_texture = NULL;    // a patch of nebula (add_nebula_batch)
BTBHGPUTexture *leaf_texture = NULL;      // a leaf (add_weather_batch's leaves)
BTBHGPUTexture *gull_texture = NULL;      // a gull seen from above (add_bird_batch)
BTBHGPUTexture *world_textures[J3D_TEXTURES];  // the distant planets' surfaces, wrapping round (add_planet_batch)
BTBHGPUCustomMesh *world_meshes[2] = { NULL, NULL };  // (standing up, and leaning as the one with the rings does)
BTBHGPUTexture *world_ring_texture = NULL;
BTBHGPUCustomMesh *billboard_mesh = NULL;  // unit quad in the XY plane, centred
BTBHGPUTexture *composed_texture = NULL;
BTBHGPUCustomMesh *quad_mesh = NULL;    // unit quad in the XZ plane
// The unit quad darkening by B3D_BEYOND_FADE towards its left or right edge.
BTBHGPUCustomMesh *fade_meshes[2] = { NULL, NULL };

LoadedModel loaded_models[M3D_MAX_MODELS];

Uint32 screen_rgba[SCREEN_W * SCREEN_H];

BTBHGPUTexture *spot_texture = NULL;
BTBHGPUTexture *showcase_texture = NULL;  // the store's picture under its ship (rgpu_present_showcase)

// As many as a frame needs (a help page's letters take two each, the letter and its shadow): the
// room grows when a frame needs more and is kept, so frames don't allocate once the busiest has shown.
#define HUD_QUADS_FIRST 2048
HudQuad *hud_quads = NULL;
int hud_quad_count = 0, hud_quad_room = 0;
// The first so many are drawn under the screen's quads rather than over them (the HUD's gauges under a
// menu the game shows over the level).
int hud_under = 0;

// Room for n more quads after hud_quad_count (false without the memory for them).
bool hud_quads_room(int n)
{
	if (hud_quad_count + n <= hud_quad_room)
		return true;
	int room = SDL_max(hud_quad_room, HUD_QUADS_FIRST);
	while (room < hud_quad_count + n)
		room *= 2;
	HudQuad *grown = SDL_realloc(hud_quads, sizeof(*grown) * (size_t)room);
	if (grown == NULL)
		return false;
	hud_quads = grown;
	hud_quad_room = room;
	return true;
}

// A new quad after the others (NULL without the memory for it).
HudQuad *hud_quad_add(void)
{
	return hud_quads_room(1) ? &hud_quads[hud_quad_count++] : NULL;
}
Uint32 atlas_rgba[L3D_WIDTH * ATLAS_H];

// Water glints (the renderer's GLINTS surface): masks of the water in the layers and the tiles,
// in the blue channel, laid out as layer_atlas and tile_atlas.
BTBHGPUTexture *layer_water = NULL;
BTBHGPUTexture *tile_water = NULL;
BTBHGPUTexture *composed_water = NULL;
BTBHGPUTexture *cloud_texture = NULL;  // CLOUD_TEXELS x CLOUD_TEXELS * MAX_CLOUD_CANVASES, CLOUD_FINE times that
BTBHGPUTexture *puff_texture = NULL;   // a cumulus puff (create_puff_texture)
Uint32 layer_water_rgba[L3D_WIDTH * ATLAS_H];
float glint_time = 0;  // seconds of game time, for the waves

// Frames shown between the game's ticks (rgpu_present_3d_ahead) show the last captured frame moved
// on by `ahead` ticks: backgrounds scroll on, objects and particles keep their velocity.
float ahead = 0;
float background_speed[4];  // by map set 1-3: game pixels a tick down the screen

// Wave scale, strength, sharpness and tilt; TYR3D_GLINTS=<scale>,<strength>,<sharpness>,<tilt>
// overrides them, for tuning.
static float glint_parameters[4] = { 1.0f, 0.5f, 140.0f, 3.0f };

// Bloom (M7): light from what the scene shows brighter than white (shots' glows, explosions,
// emissive parts, highlights), spread around it. The palette's colours never get past white, so
// the ground, sprites and HUD don't bloom. Intensity, threshold (at exposure 1: it is in exposed
// units), soft knee (of the threshold) and scatter; TYR3D_BLOOM=<intensity>,<threshold>,<knee>,<scatter>
// overrides them (intensity 0: none).
// (0.5, 1.0, 0.1 until 2026-10-30: an explosion over pale ice bloomed white over the ship. 0.35, 1.25,
// knee 0.2, radius 1.2 until btbh-renderer 0.2.0, whose bloom blends its mip levels where the old one
// added all six: about 6.4 times the intensity for the same look.)
float bloom_parameters[4] = { 2.25f, 1.25f, 0.16f, 0.75f };

// Whether a colour is water: blue to cyan and fairly bright (Tyrian's water and ice).
static bool water_color(Uint32 color)
{
	const Uint8 *c = (const Uint8 *)&color;
	const int r = c[0], g = c[1], b = c[2];
	const int max = SDL_max(r, SDL_max(g, b)), min = SDL_min(r, SDL_min(g, b));
	if (max < 90 || max - min < max / 4 || b < r)
		return false;
	// Hue in degrees, for blue-dominant colours: from cyan (180) to blue (240).
	const float hue = max == b ? 240.0f - 60.0f * (g - r) / (float)(max - min) : 180.0f - 60.0f * (b - r) / (float)(max - min);
	return hue >= 175.0f && hue <= 235.0f;
}

Uint32 water_mask(Uint32 color)
{
	const Uint8 rgba[4] = { 0, 0, water_color(color) ? 255 : 0, 255 };
	Uint32 mask;
	memcpy(&mask, rgba, 4);
	return mask;
}

// Layers of background maps (where water is), as opposed to sprites and text.
bool background_layer(L3DLayerType type)
{
	return type == L3D_GROUND || type == L3D_BG2_LOW || type == L3D_BG2 || type == L3D_BG3 ||
	       type == L3D_BG2_OVER || type == L3D_BG3_OVER || type == L3D_BG3_LOW;
}

// The level's water colour (linear), for the procedural water.
float water_rgb[3] = { 0.02f, 0.06f, 0.12f };
float filter_dim = 1.0f;  // (and the game's darkening filter, for the water and the clouds: tile_filter_dim the tiles')

void set_glints(BTBHGPUSceneGeometryBatch *b, BTBHGPUTexture *mask)
{
	if (!settings3d.effects)
		return;
	b->normal_scale = -BACKGROUND_RELIEF;
	// Water (where mask says) is procedural water: waves, the sky, the sun's highlights, foam.
	b->surface_variant = BTBH_GPU_SCENE_SURFACE_PIXEL_WATER;
	b->orm_texture = mask;
	b->surface_time = glint_time;
	b->surface_parameters0[0] = 1.0f;    // wave scale
	// (The water's colour and the sun's highlights fade with the palette and the game's darkening filter as the
	// tiles do: a level starting comes up from dark by the filter, and its water showed at full brightness over
	// dark tiles.)
	const float fade = powf(SDL_clamp(tile_fade, 0.0f, 1.0f), 2.2f) * filter_dim;
	b->surface_parameters0[1] = (SDL_getenv("TYR3D_WATER_SUN") != NULL ? (float)SDL_atof(SDL_getenv("TYR3D_WATER_SUN")) : 1.0f) * fade;  // highlights
	b->surface_parameters0[2] = 900.0f;  // their sharpness
	for (int k = 0; k < 3; ++k)
		b->surface_parameters1[k] = water_rgb[k] * fade;
	b->surface_parameters1[3] = 0.3f;    // how much of the tiles' own waves show
	if (SDL_getenv("TYR3D_DEBUG_WATER") != NULL)  // the water red, to see where it is
	{
		b->surface_parameters1[0] = 1.0f;
		b->surface_parameters1[1] = 0.0f;
		b->surface_parameters1[2] = 0.0f;
	}
}

bool tile_indices_valid = false;
/*
 * HD tiles (b3d_hd_scale): a second atlas texture, hd_scale times larger and laid out the same (its
 * cells, borders and pages scaled), so the tiles' texture coordinates hold for both. Colouring HD
 * pages and terrain rows takes long, so while the frame's colours keep changing (fades, the flare's
 * flicker) the tiles show at their own size, and the HD ones are coloured once the colours have held
 * for a moment, a few a frame (hd_budget).
 */
int hd_scale = 1;  // the scale tile_atlas_hd has (1: there is none)
BTBHGPUTexture *tile_atlas_hd = NULL;
unsigned int hd_generation = 0;  // b3d_map_generation + 1 of hd_indices
int hd_budget = 0;               // HD terrain rows still to colour this frame (an atlas page takes all)
int colors_stable = 0;           // frames the frame's colours have held
TilePage tile_pages[TILE_PAGES];

Uint8 *readback_rgba = NULL;
size_t readback_capacity = 0;

static char shader_dir[1024];

static const char *const shader_names[SH_COUNT] = {
	[SH_MODEL_VERT]            = "production_model.vert",
	[SH_ANIMATED_MODEL_VERT]   = "production_animated_model.vert",
	[SH_SHADOW_FAST_VERT]      = "production_shadow_fast.vert",
	[SH_SHADOW_FAST_FRAG]      = "production_shadow_fast.frag",
	[SH_SHADOW_VERT]           = "production_shadow.vert",
	[SH_ANIMATED_SHADOW_VERT]  = "production_animated_shadow.vert",
	[SH_SHADOW_FRAG]           = "production_shadow.frag",
	[SH_MODEL_FRAG]            = "production_model.frag",
	[SH_MODEL_UNSHADOWED_FRAG] = "production_model_unshadowed.frag",
	[SH_POST_VERT]             = "production_post.vert",
	[SH_POST_FRAG]             = "production_post.frag",
	[SH_CANVAS_VERT]           = "production_canvas.vert",
	[SH_CANVAS_FRAG]           = "production_canvas.frag",
	[SH_CANVAS_TEXTURED_FRAG]  = "production_canvas_textured.frag",
};

char shader_paths[SH_COUNT][1200];

static void die(const char *what, const char *message)
{
	fprintf(stderr, "error: %s: %s\n", what, message);
	exit(EXIT_FAILURE);
}

BTBHGPUTexture *create_texture_filtered(int width, int height, BTBHGPUTextureColorSpace color_space,
                                               BTBHGPUTextureFilter filter)
{
	Uint32 *zeroes = calloc((size_t)width * height, sizeof(Uint32));
	if (zeroes == NULL)
		die("failed to create GPU texture", "out of memory");
	BTBHGPUTextureReport report;
	BTBHGPUTexture *texture = btbh_gpu_window_texture_create_rgba8_ex(
		window, (const uint8_t *)zeroes, width, height, 0,
		filter, BTBH_GPU_TEXTURE_WRAP_CLAMP, color_space, &report);
	free(zeroes);
	if (texture == NULL)
		die("failed to create GPU texture", report.message);
	return texture;
}

BTBHGPUTexture *create_texture(int width, int height, BTBHGPUTextureColorSpace color_space)
{
	return create_texture_filtered(width, height, color_space, BTBH_GPU_TEXTURE_FILTER_NEAREST);
}

// The maps' tiles and the layers smoothly filtered (TYR3D_FILTER=0: as pixels).
BTBHGPUTextureFilter map_filter(void)
{
	const char *value = SDL_getenv("TYR3D_FILTER");
	return value != NULL && SDL_atoi(value) == 0 ? BTBH_GPU_TEXTURE_FILTER_NEAREST : BTBH_GPU_TEXTURE_FILTER_LINEAR;
}

// Filtered, a tile's texture is sampled from its first pixel's centre to its last's (half a pixel in
// from its cell's edges), so the cell's border, which repeats the tile's edge rather than going on
// into the tile beside it in the map, never shows as a seam.
float tile_inset(void)
{
	return map_filter() == BTBH_GPU_TEXTURE_FILTER_LINEAR ? 0.5f : 0.0f;
}

// Gives clear pixels the colour of an opaque neighbour (still clear), so filtering doesn't darken
// the edges of what is drawn towards the clear pixels' black.
void bleed_into_clear(Uint32 *rgba, int width, int first_row, int rows)
{
	static Uint32 *copy = NULL;
	static size_t capacity = 0;
	const size_t size = (size_t)width * (size_t)rows;
	if (capacity < size)
	{
		free(copy);
		copy = malloc(size * sizeof(Uint32));
		capacity = copy != NULL ? size : 0;
		if (copy == NULL)
			return;
	}
	Uint32 *const area = rgba + (size_t)first_row * width;
	memcpy(copy, area, size * sizeof(Uint32));
	for (int y = 0; y < rows; ++y)
		for (int x = 0; x < width; ++x)
		{
			Uint32 *p = &area[(size_t)y * width + x];
			if ((*p >> 24) != 0)
				continue;
			const Uint32 *c = &copy[(size_t)y * width + x];
			const Uint32 n = x > 0 && (c[-1] >> 24) != 0 ? c[-1]
			               : x + 1 < width && (c[1] >> 24) != 0 ? c[1]
			               : y > 0 && (c[-width] >> 24) != 0 ? c[-width]
			               : y + 1 < rows && (c[width] >> 24) != 0 ? c[width] : 0;
			*p = n & 0x00ffffff;
		}
}

static BTBHGPUCustomMesh *create_quad_mesh(float left_brightness, float right_brightness)
{
	typedef struct
	{
		float position[3];
		float normal[3];
		float uv[2];
		float tangent[4];
		float color[4];
		float joints[4];
		float weights[4];
	} Vertex;

	const float l = left_brightness, r = right_brightness;
	const Vertex vertices[4] = {
		{ { 0, 0, 0 }, { 0, 1, 0 }, { 0, 0 }, { 1, 0, 0, 1 }, { l, l, l, 1 }, { 0 }, { 0 } },
		{ { 1, 0, 0 }, { 0, 1, 0 }, { 1, 0 }, { 1, 0, 0, 1 }, { r, r, r, 1 }, { 0 }, { 0 } },
		{ { 1, 0, 1 }, { 0, 1, 0 }, { 1, 1 }, { 1, 0, 0, 1 }, { r, r, r, 1 }, { 0 }, { 0 } },
		{ { 0, 0, 1 }, { 0, 1, 0 }, { 0, 1 }, { 1, 0, 0, 1 }, { l, l, l, 1 }, { 0 }, { 0 } },
	};
	const uint32_t indices[6] = { 0, 1, 2, 0, 2, 3 };

	BTBHGPUCustomMeshReport report;
	BTBHGPUCustomMesh *mesh = btbh_gpu_window_custom_mesh_create(window, vertices, sizeof(vertices), 4, indices, 6, &report);
	if (mesh == NULL)
		die("failed to create quad mesh", report.message);
	return mesh;
}

// The unit quad in the XY plane centred on the origin, for camera-facing billboards.
static BTBHGPUCustomMesh *create_billboard_mesh(void)
{
	typedef struct
	{
		float position[3];
		float normal[3];
		float uv[2];
		float tangent[4];
		float color[4];
		float joints[4];
		float weights[4];
	} Vertex;

	const Vertex vertices[4] = {
		{ { -0.5f, -0.5f, 0 }, { 0, 0, 1 }, { 0, 1 }, { 1, 0, 0, 1 }, { 1, 1, 1, 1 }, { 0 }, { 0 } },
		{ { 0.5f, -0.5f, 0 }, { 0, 0, 1 }, { 1, 1 }, { 1, 0, 0, 1 }, { 1, 1, 1, 1 }, { 0 }, { 0 } },
		{ { 0.5f, 0.5f, 0 }, { 0, 0, 1 }, { 1, 0 }, { 1, 0, 0, 1 }, { 1, 1, 1, 1 }, { 0 }, { 0 } },
		{ { -0.5f, 0.5f, 0 }, { 0, 0, 1 }, { 0, 0 }, { 1, 0, 0, 1 }, { 1, 1, 1, 1 }, { 0 }, { 0 } },
	};
	const uint32_t indices[6] = { 0, 1, 2, 0, 2, 3 };
	BTBHGPUCustomMeshReport report;
	BTBHGPUCustomMesh *mesh = btbh_gpu_window_custom_mesh_create(window, vertices, sizeof(vertices), 4, indices, 6, &report);
	if (mesh == NULL)
		die("failed to create billboard mesh", report.message);
	return mesh;
}

// White, with an alpha that falls off smoothly from the middle: particles take their colour from
// their instances.
static BTBHGPUTexture *create_particle_texture(void)
{
	enum { SIZE = 64 };
	static Uint32 pixels[SIZE * SIZE];
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			const float dx = (x + 0.5f) / SIZE * 2 - 1, dy = (y + 0.5f) / SIZE * 2 - 1;
			const float d = SDL_min(1.0f, sqrtf(dx * dx + dy * dy));
			const float a = (1 - d) * (1 - d) * (1 + 2 * d);  // smooth falloff to 0 at the edge
			const Uint8 rgba[4] = { 255, 255, 255, (Uint8)(255 * a) };
			memcpy(&pixels[y * SIZE + x], rgba, 4);
		}
	BTBHGPUTexture *texture = create_texture_filtered(SIZE, SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, SIZE, SIZE);
	return texture;
}

// A cumulus puff: a cluster of round lobes, lit from the top left towards the viewer (puffs face
// the camera), brighter on top, greyer underneath, with soft wispy edges. Instances colour it, and
// turn, flip and stretch it, so that the puffs differ.
#define PUFF_VARIANTS 1

static BTBHGPUTexture *create_puff_texture(void)
{
	enum { CELL = 128, SIZE = CELL };
	static Uint32 pixels[SIZE * SIZE];
	static const float light[3] = { -0.5f, -0.62f, 0.6f };  // towards the light: left, up the texture, out
	for (int v = 0; v < PUFF_VARIANTS; ++v)
	{
		// Lobes: a big one in the middle, smaller ones round it and above (cumulus heap up).
		float lobes[5][3];
		Uint32 seed = 0x9e3779b9u * (Uint32)(v + 1);
		int count = 0;
		lobes[count][0] = 0.0f;
		lobes[count][1] = 0.08f;
		lobes[count][2] = 0.52f;
		++count;
		for (; count < 5; ++count)
		{
			seed = seed * 1664525u + 1013904223u;
			const float a = (seed >> 8) / 16777216.0f * 6.2831853f;
			seed = seed * 1664525u + 1013904223u;
			const float r = 0.25f + 0.15f * ((seed >> 8) / 16777216.0f);
			lobes[count][0] = cosf(a) * (0.62f - r);
			lobes[count][1] = SDL_min(sinf(a) * (0.55f - r) - 0.08f, 0.2f);  // fewer below: a flatter base
			lobes[count][2] = r;
		}
		const int ox = (v % 2) * CELL, oy = (v / 2) * CELL;
		for (int y = 0; y < CELL; ++y)
			for (int x = 0; x < CELL; ++x)
			{
				const float px = (x + 0.5f) / CELL * 2 - 1, py = (y + 0.5f) / CELL * 2 - 1;
				// The lobe nearest the viewer here gives the surface.
				float top = -1, n[3] = { 0, 0, 1 }, edge = 0;
				for (int k = 0; k < count; ++k)
				{
					const float dx = px - lobes[k][0], dy = py - lobes[k][1], r = lobes[k][2];
					const float d2 = dx * dx + dy * dy;
					edge = SDL_max(edge, 1.0f - sqrtf(d2) / r);
					if (d2 >= r * r)
						continue;
					const float h = sqrtf(r * r - d2) + 0.3f * (1 - k / (float)count);
					if (h > top)
					{
						top = h;
						const float hz = sqrtf(r * r - d2);
						n[0] = dx / r;
						n[1] = dy / r;
						n[2] = hz / r;
					}
				}
				float alpha = SDL_clamp(edge / 0.6f, 0.0f, 1.0f);
				alpha = alpha * alpha * (3 - 2 * alpha);
				// Wisps: the edges broken up by a little noise.
				const float wisp = cloud_noise((float)x + v * 211.0f, (float)y, 9.0f, 7) * 0.6f +
				                   cloud_noise((float)x + v * 211.0f, (float)y, 4.0f, 8) * 0.4f;
				alpha *= SDL_clamp(0.55f + 0.9f * wisp - (1 - alpha) * 0.4f, 0.0f, 1.0f);
				const float lambert = SDL_max(0.0f, n[0] * light[0] + n[1] * light[1] + n[2] * light[2]);
				const float base = 0.86f + 0.14f * (1 - (py + 1) / 2);  // greyer towards the bottom
				const float shade = SDL_clamp((0.7f + 0.33f * lambert) * base, 0.0f, 1.0f);
				const Uint8 rgba[4] = { (Uint8)(255 * shade), (Uint8)(255 * shade), (Uint8)(255 * SDL_min(1.0f, shade * 1.03f)),
				                        (Uint8)(255 * alpha) };
				memcpy(&pixels[(oy + y) * SIZE + ox + x], rgba, 4);
			}
	}
	BTBHGPUTexture *texture = create_texture_filtered(SIZE, SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, SIZE, SIZE);
	return texture;
}

// A billowing puff: lumps of noise inside a soft round edge, brighter towards the middle (fire is
// hotter inside). White; instances colour it.
static BTBHGPUTexture *create_fire_texture(void)
{
	enum { SIZE = 128 };
	static Uint32 pixels[SIZE * SIZE];
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			const float dx = (x + 0.5f) / SIZE * 2 - 1, dy = (y + 0.5f) / SIZE * 2 - 1;
			const float noise = 0.5f * cloud_noise((float)x, (float)y, 22.0f, 31) + 0.3f * cloud_noise((float)x, (float)y, 11.0f, 32) +
			                    0.2f * cloud_noise((float)x, (float)y, 5.0f, 33);
			const float d = sqrtf(dx * dx + dy * dy) * (0.8f + 0.45f * noise);
			const float edge = SDL_clamp(1.0f - d, 0.0f, 1.0f);
			const float a = edge * edge * (3 - 2 * edge) * (0.55f + 0.45f * noise);
			const float v = 0.75f + 0.25f * edge;
			const Uint8 rgba[4] = { (Uint8)(255 * v), (Uint8)(255 * v), (Uint8)(255 * v), (Uint8)(255 * SDL_clamp(a, 0.0f, 1.0f)) };
			memcpy(&pixels[y * SIZE + x], rgba, 4);
		}
	BTBHGPUTexture *texture = create_texture_filtered(SIZE, SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, SIZE, SIZE);
	return texture;
}

// A puff from its first moment to its last, PUFF_STAGES pictures: round and whole, then torn into shreds from its rim
// and its thin places inwards, till a few wisps are left. Fire has its heat in it: pale yellow where it is thick, orange,
// dark red where it is about to go. White-hot is 1; the instances colour it. (One picture that only grew faint was an
// orange fog with straight sides where the quarters of a blast met, and a pink haze at its end.)
static BTBHGPUTexture *create_stages_texture(bool fire)
{
	enum { CELL = 128, W = CELL * PUFF_COLUMNS, H = CELL * (PUFF_STAGES / PUFF_COLUMNS) };
	static Uint32 pixels[W * H];
	static float body[CELL * CELL], rim[CELL * CELL];
	for (int y = 0; y < CELL; ++y)
		for (int x = 0; x < CELL; ++x)
		{
			const float dx = (x + 0.5f) / CELL * 2 - 1, dy = (y + 0.5f) / CELL * 2 - 1, d = sqrtf(dx * dx + dy * dy);
			// Round lumps: noise folded at its middle has soft tops and sharp creases between them.
			float lumps = 0, total = 0;
			for (int o = 0; o < 4; ++o)
			{
				// (each finer one turned against the last, so the noise's own grid doesn't show)
				const float cell = 34.0f / (1 << o), amount = 1.0f / (1 << o), turn = 0.7f * o;
				const float u = 400 + x * cosf(turn) - y * sinf(turn), v = 400 + x * sinf(turn) + y * cosf(turn);
				lumps += amount * (1 - fabsf(2 * cloud_noise(u, v, cell, 41u + o) - 1));
				total += amount;
			}
			lumps = SDL_clamp((lumps / total - 0.3f) / 0.65f, 0.0f, 1.0f);
			const float window_ = SDL_clamp((1 - d) / 0.25f, 0.0f, 1.0f);
			body[y * CELL + x] = (1 - d * d) * (fire ? 0.62f : 0.8f) + (lumps - 0.45f) * (fire ? 0.95f : 0.42f);
			rim[y * CELL + x] = window_ * window_ * (3 - 2 * window_);
		}
	for (int stage = 0; stage < PUFF_STAGES; ++stage)
	{
		const float t = stage / (float)(PUFF_STAGES - 1);
		// (smoke thins out rather than tears)
		const float gone = fire ? 0.02f + 0.86f * t : 0.02f + 0.5f * t, soft = fire ? 0.4f - 0.2f * t : 0.6f;
		const int ox = stage % PUFF_COLUMNS * CELL, oy = stage / PUFF_COLUMNS * CELL;
		for (int i = 0; i < CELL * CELL; ++i)
		{
			const float left = body[i] - gone;
			float a = SDL_clamp(left / soft, 0.0f, 1.0f);
			a = a * a * (3 - 2 * a) * rim[i];
			const float heat = SDL_clamp(left / 0.62f, 0.0f, 1.0f);
			float rgb[3];
			if (fire)
			{
				rgb[0] = 0.42f + 0.58f * SDL_min(1.0f, heat * 1.8f);
				rgb[1] = 0.12f + 0.88f * powf(heat, 1.15f);
				rgb[2] = 0.05f + 0.95f * heat * heat;
			}
			else
				rgb[0] = rgb[1] = rgb[2] = 0.58f + 0.42f * heat;
			const Uint8 rgba[4] = { (Uint8)(255 * rgb[0]), (Uint8)(255 * rgb[1]), (Uint8)(255 * rgb[2]), (Uint8)(255 * a) };
			memcpy(&pixels[(oy + i / CELL) * W + ox + i % CELL], rgba, 4);
		}
	}
	BTBHGPUTexture *texture = create_texture_filtered(W, H, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, W, H);
	return texture;
}

// A soft ring, brightest at 85% of the radius.
static BTBHGPUTexture *create_ring_texture(void)
{
	enum { SIZE = 128 };
	static Uint32 pixels[SIZE * SIZE];
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			const float dx = (x + 0.5f) / SIZE * 2 - 1, dy = (y + 0.5f) / SIZE * 2 - 1;
			const float d = sqrtf(dx * dx + dy * dy);
			const float t = (d - 0.85f) / (d < 0.85f ? 0.25f : 0.12f);
			const float a = d > 1.0f ? 0.0f : expf(-t * t * 3.0f);
			const Uint8 rgba[4] = { 255, 255, 255, (Uint8)(255 * a) };
			memcpy(&pixels[y * SIZE + x], rgba, 4);
		}
	BTBHGPUTexture *texture = create_texture_filtered(SIZE, SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, SIZE, SIZE);
	return texture;
}

// A star: a small round light with a faint glow round it and four thin rays (in a small star too fine to see).
static BTBHGPUTexture *create_star_texture(void)
{
	enum { SIZE = 128 };
	static Uint32 pixels[SIZE * SIZE];
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			const float dx = (x + 0.5f) / SIZE * 2 - 1, dy = (y + 0.5f) / SIZE * 2 - 1;
			const float d = sqrtf(dx * dx + dy * dy), edge = SDL_max(0.0f, 1 - d);
			const float core = expf(-d * d / (0.13f * 0.13f)), glow = 0.14f * edge * edge * edge * edge;
			const float rays = 0.5f * (expf(-dx * dx / (0.022f * 0.022f)) + expf(-dy * dy / (0.022f * 0.022f))) * edge * edge * edge;
			const Uint8 rgba[4] = { 255, 255, 255, (Uint8)(255 * SDL_min(1.0f, core + glow + rays)) };
			memcpy(&pixels[y * SIZE + x], rgba, 4);
		}
	BTBHGPUTexture *texture = create_texture_filtered(SIZE, SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, SIZE, SIZE);
	return texture;
}

// Value noise for the nebula (its own hash: the renderer's comes later), wrapping every `period` cells.
static float nebula_noise(float x, float y, int period, Uint32 seed)
{
	const int xi = (int)floorf(x), yi = (int)floorf(y);
	const float fx = x - xi, fy = y - yi;
	const float ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
	float c[4];
	for (int k = 0; k < 4; ++k)
	{
		Uint32 h = (Uint32)((((xi + (k & 1)) % period + period) % period) * 7919 + (((yi + (k >> 1)) % period + period) % period) * 104729) ^ seed;
		h ^= h >> 16;
		h *= 0x7feb352du;
		h ^= h >> 15;
		h *= 0x846ca68bu;
		h ^= h >> 16;
		c[k] = (h >> 8) / 16777216.0f;
	}
	const float top = c[0] + (c[1] - c[0]) * ux, bottom = c[2] + (c[3] - c[2]) * ux;
	return top + (bottom - top) * uy;
}

float nebula_fbm(float x, float y, int period, Uint32 seed)
{
	float sum = 0, amp = 1, total = 0;
	for (int o = 0, f = 1; o < 5; ++o, f *= 2)
	{
		sum += nebula_noise(x * f, y * f, period * f, seed + (Uint32)o) * amp;
		total += amp;
		amp *= 0.5f;
	}
	return sum / total;
}

// A patch of nebula: wispy gas with brighter filaments, fading out towards a ragged edge (white: the
// instances colour it; alpha its density).
static BTBHGPUTexture *create_nebula_texture(void)
{
	enum { SIZE = 256 };
	static Uint32 pixels[SIZE * SIZE];
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			const float u = (x + 0.5f) / SIZE, v = (y + 0.5f) / SIZE;
			const float gas = nebula_fbm(u * 4, v * 4, 4, 11u);
			const float ridge = 1 - fabsf(2 * nebula_fbm(u * 3 + gas, v * 3 - gas, 3, 23u) - 1);
			const float density = 0.65f * gas + 0.35f * ridge * ridge * ridge;
			const float dx = u * 2 - 1, dy = v * 2 - 1;
			const float r = sqrtf(dx * dx + dy * dy) * (0.8f + 0.4f * nebula_fbm(u * 3, v * 3, 3, 37u));
			const float edge = 1 - SDL_clamp((r - 0.35f) / 0.6f, 0.0f, 1.0f);
			const float a = SDL_clamp((density - 0.3f) / 0.45f, 0.0f, 1.0f) * edge * edge * (3 - 2 * edge);
			const Uint8 rgba[4] = { 255, 255, 255, (Uint8)(255 * a) };
			memcpy(&pixels[y * SIZE + x], rgba, 4);
		}
	BTBHGPUTexture *texture = create_texture_filtered(SIZE, SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, SIZE, SIZE);
	return texture;
}

// A leaf (white: the instances colour it): pointed at both ends, along the texture's x, a darker midrib and
// veins, a soft edge.
static BTBHGPUTexture *create_leaf_texture(void)
{
	enum { SIZE = 64 };
	static Uint32 pixels[SIZE * SIZE];
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			const float u = (x + 0.5f) / SIZE * 2 - 1, v = (y + 0.5f) / SIZE * 2 - 1;
			// Its half-width along it: widest a little behind the middle, a point at each end.
			const float half = 0.42f * sinf((float)M_PI * SDL_clamp((u + 1) / 2, 0.0f, 1.0f)) * (1.0f - 0.25f * u);
			const float inside = half - fabsf(v);
			const float a = SDL_clamp(inside / 0.06f, 0.0f, 1.0f) * (fabsf(u) < 0.98f);
			const float rib = fabsf(v) < 0.035f ? 0.7f : 1.0f;
			const float vein = fabsf(fmodf(u * 4.0f + fabsf(v) * 3.0f + 8.0f, 1.0f) - 0.5f) < 0.06f ? 0.85f : 1.0f;
			const Uint8 shade = (Uint8)(255 * rib * vein);
			const Uint8 rgba[4] = { shade, shade, shade, (Uint8)(255 * a) };
			memcpy(&pixels[y * SIZE + x], rgba, 4);
		}
	BTBHGPUTexture *texture = create_texture_filtered(SIZE, SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, SIZE, SIZE);
	return texture;
}

// A gull seen from above (white: the instances colour it), its wings spread along the texture's x, its head up
// the texture (towards -y): swept-back wings narrowing to dark tips, its body, head and tail across them.
static BTBHGPUTexture *create_gull_texture(void)
{
	enum { W = 64, H = 32 };
	static Uint32 pixels[W * H];
	for (int y = 0; y < H; ++y)
		for (int x = 0; x < W; ++x)
		{
			const float u = (x + 0.5f) / W * 2 - 1, v = (y + 0.5f) / H * 2 - 1;  // u across, v down the texture
			// Its wings: the leading edge swept back towards the tips, more so past the wrist; narrowing out.
			const float au = fabsf(u);
			const float edge = -0.35f + 0.25f * au + (au > 0.5f ? 0.5f * (au - 0.5f) : 0.0f);
			const float chord = 0.7f * (1 - au * 0.7f);
			const float wing = SDL_min(v - edge, edge + chord - v) / 0.5f;  // (v's units are half as many pixels)
			// Its body, head and tail along v.
			const float body = 1 - sqrtf((u / 0.09f) * (u / 0.09f) + (v / 0.85f) * (v / 0.85f));
			const float inside = SDL_max(wing * 0.25f, body * 0.06f) * (au < 0.97f);
			const float a = SDL_clamp(inside / 0.03f, 0.0f, 1.0f);
			const Uint8 shade = (Uint8)(255 * (au > 0.8f ? 0.5f : 1.0f));  // (dark wingtips)
			const Uint8 rgba[4] = { shade, shade, shade, (Uint8)(255 * a) };
			memcpy(&pixels[y * W + x], rgba, 4);
		}
	BTBHGPUTexture *texture = create_texture_filtered(W, H, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(texture, (const uint8_t *)pixels, 0, 0, W, H);
	return texture;
}

static void init_shader_paths(BTBHGPUBackendRequest backend)
{
	tyr3d_resource_dir("TYR3D_SHADER_DIR", TYR3D_SHADER_DIR, "shaders", shader_dir, sizeof(shader_dir));

	const char *ext = backend == BTBH_GPU_BACKEND_METAL ? "metallib" : "spv";
	for (int i = 0; i < SH_COUNT; ++i)
		snprintf(shader_paths[i], sizeof(shader_paths[i]), "%s/%s.%s", shader_dir, shader_names[i], ext);
}

void rgpu_apply_camera_overrides(void)
{
	const char *value;
	if ((value = SDL_getenv("TYR3D_TILT")) != NULL)
		rgpu_camera.tilt_degrees = (float)SDL_atof(value);
	if ((value = SDL_getenv("TYR3D_FOV")) != NULL)
		rgpu_camera.fov_degrees = (float)SDL_atof(value);
	if ((value = SDL_getenv("TYR3D_HEIGHT_SCALE")) != NULL)
		rgpu_camera.height_scale = (float)SDL_atof(value);
	if ((value = SDL_getenv("TYR3D_SUN")) != NULL)
		sscanf(value, "%f,%f,%f", &sun_direction[0], &sun_direction[1], &sun_direction[2]);
	if ((value = SDL_getenv("TYR3D_GLINTS")) != NULL)
		sscanf(value, "%f,%f,%f,%f", &glint_parameters[0], &glint_parameters[1], &glint_parameters[2], &glint_parameters[3]);
	if ((value = SDL_getenv("TYR3D_BLOOM")) != NULL)
		sscanf(value, "%f,%f,%f,%f", &bloom_parameters[0], &bloom_parameters[1], &bloom_parameters[2], &bloom_parameters[3]);
}

SDL_Window *rgpu_init(const char *title, int width, int height)
{
	BTBHGPUBackendRequest backend;
#ifdef __APPLE__
	backend = BTBH_GPU_BACKEND_METAL;
#else
	backend = BTBH_GPU_BACKEND_VULKAN;
#endif
	const char *requested = SDL_getenv("TYR3D_GPU_BACKEND");
	if (requested != NULL)
		backend = SDL_strcasecmp(requested, "vulkan") == 0 ? BTBH_GPU_BACKEND_VULKAN : BTBH_GPU_BACKEND_METAL;

	BTBHGPUDeviceDescriptor device_desc = { 0 };
	device_desc.backend = backend;
	device_desc.required_features = BTBH_GPU_PHASE2_REQUIRED_FEATURES;
	BTBHGPUDeviceReport device_report;
	device = btbh_gpu_device_create(&device_desc, &device_report);
	if (device == NULL)
		die("failed to create GPU device", device_report.message);

	BTBHGPUWindowDescriptor window_desc = { 0 };
	window_desc.title = title;
	window_desc.width = width;
	window_desc.height = height;
	window_desc.hidden = 1;
	window_desc.high_pixel_density = 1;
	BTBHGPUWindowReport window_report;
	window = btbh_gpu_window_create(&window_desc, &window_report);
	if (window == NULL)
		die("failed to create window", window_report.message);
	if (btbh_gpu_window_claim(device, window, &window_report) != BTBH_GPU_OK)
		die("failed to claim window for GPU", window_report.message);

	printf("GPU backend: %s (%s)\n", device_report.capabilities.driver_name,
	       backend == BTBH_GPU_BACKEND_METAL ? "metal" : "vulkan");

	shader_format = btbh_gpu_backend_shader_format(backend);
	init_shader_paths(backend);
	rgpu_apply_camera_overrides();

	screen_texture = create_texture(SCREEN_W, SCREEN_H, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR);
	panel_texture = create_texture_filtered(PANEL_HD_W, PANEL_HD_H, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR,
	                                        BTBH_GPU_TEXTURE_FILTER_LINEAR);
	spot_texture = create_texture_filtered(SPOT_W, SPOT_H, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	showcase_texture = create_texture(SCREEN_W, SCREEN_H, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB);
	layer_atlas = create_texture_filtered(L3D_WIDTH, ATLAS_H, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, map_filter());
	layer_water = create_texture(L3D_WIDTH, ATLAS_H, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR);
	tile_atlas = create_texture_filtered(B3D_ATLAS_W, B3D_ATLAS_H * TILE_PAGES, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, map_filter());
	tile_water = create_texture(B3D_ATLAS_W, B3D_ATLAS_H * TILE_PAGES, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR);
	white_texture = create_texture(1, 1, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB);
	composed_texture = create_texture(COMPOSED_SIZE, COMPOSED_SIZE * L3D_MAX_BACKGROUNDS, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB);
	composed_water = create_texture(COMPOSED_SIZE, COMPOSED_SIZE * L3D_MAX_BACKGROUNDS, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR);
	puff_texture = create_puff_texture();
	cloud_texture = create_texture_filtered(CLOUD_TEXELS * CLOUD_FINE, CLOUD_TEXELS * CLOUD_FINE * MAX_CLOUD_CANVASES,
	                                        BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	const Uint32 white = 0xffffffff;
	btbh_gpu_texture_update_rgba8(white_texture, (const uint8_t *)&white, 0, 0, 1, 1);
	quad_mesh = create_quad_mesh(1, 1);
	billboard_mesh = create_billboard_mesh();
	particle_texture = create_particle_texture();
	fire_texture = create_fire_texture();
	burning_texture = create_stages_texture(true);
	smoking_texture = create_stages_texture(false);
	ring_texture = create_ring_texture();
	star_texture = create_star_texture();
	nebula_texture = create_nebula_texture();
	jukebox3d_make_planets();
	leaf_texture = create_leaf_texture();
	gull_texture = create_gull_texture();
	fade_meshes[0] = create_quad_mesh(B3D_BEYOND_FADE, 1);
	fade_meshes[1] = create_quad_mesh(1, B3D_BEYOND_FADE);

	SDL_Window *sdl_window = btbh_gpu_window_sdl_window(window);
	SDL_SetWindowResizable(sdl_window, true);
	SDL_SetWindowMinimumSize(sdl_window, SCREEN_W, SCREEN_H);
	return sdl_window;
}

void rgpu_shutdown(void)
{
	memset(loaded_models, 0, sizeof(loaded_models));  // owned by the window
	forget_volume_sheets();
	forget_hd_sheets();
	forget_terrain();

	if (window != NULL)
		btbh_gpu_window_destroy(window);  // releases every resource the window owns
	window = NULL;
	screen_texture = NULL;
	panel_texture = NULL;
	panel_art = NULL;
	layer_atlas = NULL;
	layer_water = NULL;
	tile_water = NULL;
	composed_water = NULL;
	tile_atlas = NULL;
	white_texture = NULL;
	particle_texture = NULL;
	fire_texture = NULL;
	burning_texture = smoking_texture = NULL;
	ring_texture = NULL;
	star_texture = NULL;
	nebula_texture = NULL;
	leaf_texture = NULL;
	gull_texture = NULL;
	memset(world_textures, 0, sizeof(world_textures));
	memset(world_meshes, 0, sizeof(world_meshes));
	world_ring_texture = NULL;
	puff_texture = NULL;
	billboard_mesh = NULL;
	composed_texture = NULL;
	cloud_texture = NULL;
	tile_indices_valid = false;
	memset(tile_pages, 0, sizeof(tile_pages));
	hd_scale = 1;
	tile_atlas_hd = NULL;
	hd_generation = 0;
	quad_mesh = NULL;
	fade_meshes[0] = fade_meshes[1] = NULL;
	forget_ui_textures();
	forget_jukebox_scene();
	forget_destruct_scene();
	forget_rail_scene();
	forget_cloud_fog();

	if (device != NULL)
		btbh_gpu_device_destroy(device);
	device = NULL;

	free(readback_rgba);
	readback_rgba = NULL;
	readback_capacity = 0;
}

/* --- Helpers ------------------------------------------------------------------------------- */

float text_density = 1;  // the window's pixels per point in the frame being made (text_raster_for)
Uint32 text_frames = 0;  // frames begun, for the text rasters' use (forget_idle_text_rasters)

bool begin_frame(BTBHGPUWindowReport *report)
{
	BTBHGPUPlatformSnapshot snapshot;
	if (btbh_gpu_window_begin_frame(window, report, &snapshot) != BTBH_GPU_OK)
		return false;
	if (report->logical_height > 0)
		text_density = (float)report->drawable_height / report->logical_height;
	++text_frames;
	return report->drawable_width > 0 && report->drawable_height > 0 && !report->minimized;
}

void convert_pixels(const Uint8 *pixels, Uint32 *dst)
{
	for (int i = 0; i < SCREEN_W * SCREEN_H; ++i)
		dst[i] = rgb_palette[pixels[i]];
}

void convert_screen(const SDL_Surface *screen, Uint32 *dst)
{
	for (int y = 0; y < SCREEN_H; ++y)
	{
		const Uint8 *row = (const Uint8 *)screen->pixels + y * screen->pitch;
		for (int x = 0; x < SCREEN_W; ++x)
			dst[y * SCREEN_W + x] = rgb_palette[row[x]];
	}
}

MenuOverlay menu;

// Pictures drawn anew (data/hd/pictures, rgpu_ui_picture's section).
int hd_picture_before = 0;  // the one rgpu_present_2d showed last (a slide's earlier picture)
SlidePicture slide[2];  // the earlier picture, the sliding one
const TextRecord *frame_texts[32];
int frame_text_count;

// A colour over the whole window (straight alpha), drawn last: a menu's or the store's fade.
float canvas_fade[4];

CanvasQuad whole_screen_quad(const SDL_Rect *dst)
{
	return (CanvasQuad){ (float)dst->x, (float)dst->y, (float)dst->w, (float)dst->h, 0, 0, SCREEN_W, SCREEN_H };
}

// texture_w/h: the size of the texture the quad's source rectangle is in.
static void push_quad(BTBHGPUCanvasVertex *v, const CanvasQuad *q, float texture_w, float texture_h)
{
	const float x = q->x, y = q->y, w = q->w, h = q->h;
	const float u0 = q->source_x / texture_w, u1 = (q->source_x + q->source_w) / texture_w;
	const float v0 = q->source_y / texture_h, v1 = (q->source_y + q->source_h) / texture_h;
	const BTBHGPUCanvasVertex corners[4] = {
		{ x,     y,     u0, v0, 1, 1, 1, 1 },
		{ x + w, y,     u1, v0, 1, 1, 1, 1 },
		{ x + w, y + h, u1, v1, 1, 1, 1, 1 },
		{ x,     y + h, u0, v1, 1, 1, 1, 1 },
	};
	v[0] = corners[0];
	v[1] = corners[1];
	v[2] = corners[2];
	v[3] = corners[0];
	v[4] = corners[2];
	v[5] = corners[3];
}

/*
 * The whole screen shown at a size that isn't a whole number of window pixels per screen pixel (the
 * modern UI's screens fill the window's height): magnified in whole steps with sharp pixels into a
 * target first, then drawn from it smoothly at its size, so the pixels stay sharp and even ("sharp
 * bilinear") instead of a nearest scale's uneven rows and columns.
 */
BTBHGPUTexture *sharp_target = NULL;
int sharp_w = 0, sharp_h = 0;
// The largest magnification of the screen's picture asked for this frame (window pixels per screen
// pixel, rgpu_ui_picture), for its sharp copy (present_canvas).
float picture_magnification = 0;

// The whole steps for a screen h points tall, or 0 when its size is a whole step anyway.
static int sharp_steps(float h)
{
	const float pixels = h * text_density / SCREEN_H;
	const int k = (int)floorf(pixels + 1e-3f);
	return k < 1 || pixels - k < 1e-3f ? 0 : k;
}

static BTBHGPUTexture *sharp_texture(int k)
{
	if (sharp_target != NULL && sharp_w == SCREEN_W * k && sharp_h == SCREEN_H * k)
		return sharp_target;
	if (sharp_target != NULL)
		btbh_gpu_texture_destroy(sharp_target);
	BTBHGPUTextureReport report;
	sharp_target = btbh_gpu_window_render_target_create(window, (uint32_t)(SCREEN_W * k), (uint32_t)(SCREEN_H * k),
	                                                    BTBH_GPU_TEXTURE_FILTER_LINEAR, &report);
	sharp_w = sharp_target != NULL ? SCREEN_W * k : 0;
	sharp_h = sharp_target != NULL ? SCREEN_H * k : 0;
	return sharp_target;
}

BTBHGPUTexture *scene_blur[SCENE_BLUR_STEPS];
static int scene_blur_w[SCENE_BLUR_STEPS], scene_blur_h[SCENE_BLUR_STEPS];
BTBHGPUTexture *scene_capture = NULL;  // this frame's copy of the scene, when the blur is made again
bool scene_blur_valid = false;
Uint64 scene_blur_key = 0;

// The targets for a window w x h (points), made when its size changes; false if they can't be.
bool scene_blur_targets(float w, float h)
{
	int tw = (int)(w / 2), th = (int)(h / 2);
	if (scene_blur[0] != NULL && scene_blur_w[0] == SDL_max(tw, 1) && scene_blur_h[0] == SDL_max(th, 1))
		return true;
	for (int i = 0; i < SCENE_BLUR_STEPS; ++i)
	{
		if (scene_blur[i] != NULL)
			btbh_gpu_texture_destroy(scene_blur[i]);
		scene_blur[i] = NULL;
	}
	scene_blur_valid = false;
	for (int i = 0; i < SCENE_BLUR_STEPS; ++i)
	{
		tw = SDL_max(tw, 1);
		th = SDL_max(th, 1);
		BTBHGPUTextureReport report;
		scene_blur[i] = btbh_gpu_window_render_target_create(window, (uint32_t)tw, (uint32_t)th, BTBH_GPU_TEXTURE_FILTER_LINEAR, &report);
		if (scene_blur[i] == NULL)
			return false;
		scene_blur_w[i] = tw;
		scene_blur_h[i] = th;
		tw /= 2;
		th /= 2;
	}
	return true;
}

// The HUD's quads first to last as batches (one per run of quads from the same texture).
static void hud_batches(int first, int last, BTBHGPUCanvasVertex *vertices, uint32_t *vertex_count,
                        BTBHGPUCanvasBatch *batches, int *batch_count)
{
	for (int i = first; i < last; ++i)
	{
		const HudQuad *q = &hud_quads[i];
		BTBHGPUCanvasVertex corners[4] = {
			{ q->x,        q->y,        q->u0, q->v0, q->left[0], q->left[1], q->left[2], q->left[3] },
			{ q->x + q->w, q->y,        q->u1, q->v0, q->right[0], q->right[1], q->right[2], q->right[3] },
			{ q->x + q->w, q->y + q->h, q->u1, q->v1, q->right[0], q->right[1], q->right[2], q->right[3] },
			{ q->x,        q->y + q->h, q->u0, q->v1, q->left[0], q->left[1], q->left[2], q->left[3] },
		};
		if (q->graded)
			for (int k = 2; k < 4; ++k)
			{
				corners[k].red = q->below[0];
				corners[k].green = q->below[1];
				corners[k].blue = q->below[2];
				corners[k].alpha = q->below[3];
			}
		if (q->poly)
			for (int k = 0; k < 4; ++k)
				corners[k] = (BTBHGPUCanvasVertex){ q->px[k], q->py[k], 0, 0, 0, 0, 0, q->pa[k] };
		if (q->free)
			memcpy(corners, q->corner, sizeof(corners));
		BTBHGPUCanvasVertex *v = vertices + *vertex_count;
		v[0] = corners[0];
		v[1] = corners[1];
		v[2] = corners[2];
		v[3] = corners[0];
		v[4] = corners[2];
		v[5] = corners[3];
		if (i > first && hud_quads[i - 1].texture == q->texture && hud_quads[i - 1].premultiplied == q->premultiplied)
			batches[*batch_count - 1].vertex_count += 6;
		else
		{
			BTBHGPUCanvasBatch *b = &batches[(*batch_count)++];
			b->first_vertex = *vertex_count;
			b->vertex_count = 6;
			b->texture = q->texture;
			b->blend_mode = q->premultiplied ? BTBH_GPU_CANVAS_BLEND_PREMULTIPLIED_ALPHA : BTBH_GPU_CANVAS_BLEND_ALPHA;
		}
		*vertex_count += 6;
	}
}

// Draws parts of the screen texture over the window and presents. Composites a pending 3D scene
// first. A spotlight overlay (spot_texture over the whole window) goes under the screen's parts.
void present_canvas(const CanvasQuad *quads, int quad_count, bool spotlight, bool clear,
                           const BTBHGPUWindowReport *frame)
{
	// Six vertices and at most a batch for each quad: the sharp screen's step, the spotlight, the
	// screen's (a panel's two: its picture and the panel), the HUD's, the fade. Grown as a frame needs
	// more, and kept.
	static BTBHGPUCanvasVertex *vertices = NULL;
	static BTBHGPUCanvasBatch *batches_2d = NULL;
	static int room = 0;
	const int fixed = 3 + 2 * MAX_CANVAS_QUADS + SCENE_BLUR_STEPS;
	if (fixed + hud_quad_count > room)
	{
		const int grown = SDL_max(fixed + hud_quad_count, SDL_max(2 * room, fixed + HUD_QUADS_FIRST));
		BTBHGPUCanvasVertex *v = SDL_realloc(vertices, sizeof(*v) * 6 * (size_t)grown);
		if (v != NULL)
			vertices = v;
		BTBHGPUCanvasBatch *b = SDL_realloc(batches_2d, sizeof(*b) * (size_t)grown);
		if (b != NULL)
			batches_2d = b;
		if (v != NULL && b != NULL)
			room = grown;
		else if (room < fixed)
		{
			hud_quad_count = 0;
			return;
		}
		else
			hud_quad_count = room - fixed;  // (no memory for more: the last of them go)
	}
	memset(batches_2d, 0, sizeof(*batches_2d) * (size_t)(fixed + hud_quad_count));
	int batch_count_2d = 0;
	uint32_t vertex_count = 0;
	hud_under = SDL_min(hud_under, hud_quad_count);

	// The 3D scene made smaller in halves, blurred, for frosted glass over it (scene_blur): passes of
	// their own, first.
	const int blur_passes = scene_capture != NULL ? SCENE_BLUR_STEPS : 0;
	for (int i = 0; i < blur_passes; ++i)
	{
		const CanvasQuad whole = { 0, 0, (float)scene_blur_w[i], (float)scene_blur_h[i], 0, 0, 1, 1 };
		push_quad(vertices + vertex_count, &whole, 1, 1);
		BTBHGPUCanvasBatch *b = &batches_2d[batch_count_2d++];
		b->first_vertex = vertex_count;
		b->vertex_count = 6;
		b->texture = i == 0 ? scene_capture : scene_blur[i - 1];
		b->blend_mode = BTBH_GPU_CANVAS_BLEND_PREMULTIPLIED_ALPHA;  // (onto opaque black: the colour as it is, opaque)
		vertex_count += 6;
	}

	// The sharp screen's whole steps, into its target (a pass of its own, first): for the whole screen
	// shown at a size between whole steps, or parts of its picture (rgpu_ui_picture) magnified so.
	quad_count = SDL_min(quad_count, MAX_CANVAS_QUADS);
	BTBHGPUTexture *sharp = NULL;
	int sharp_k = 0;
	for (int i = 0; i < quad_count && sharp_k == 0; ++i)
		sharp_k = quads[i].sharp && !quads[i].panel ? sharp_steps(quads[i].h) : 0;
	if (sharp_k == 0 && picture_magnification >= 2)
	{
		const int k = (int)floorf(picture_magnification + 1e-3f);
		if (picture_magnification - k > 1e-3f)
			sharp_k = SDL_min(k, 8);
	}
	if (sharp_k > 0 && (sharp = sharp_texture(sharp_k)) != NULL)
	{
		const CanvasQuad whole = { 0, 0, (float)sharp_w, (float)sharp_h, 0, 0, SCREEN_W, SCREEN_H };
		push_quad(vertices + vertex_count, &whole, SCREEN_W, SCREEN_H);
		BTBHGPUCanvasBatch *b = &batches_2d[batch_count_2d++];
		b->first_vertex = vertex_count;
		b->vertex_count = 6;
		b->texture = screen_texture;
		b->blend_mode = BTBH_GPU_CANVAS_BLEND_ALPHA;
		vertex_count += 6;
	}
	const int prepass = sharp != NULL ? 1 : 0;
	// The picture's parts from its sharp copy.
	if (sharp != NULL)
		for (int i = 0; i < hud_quad_count; ++i)
			if (hud_quads[i].picture)
				hud_quads[i].texture = sharp;
	picture_magnification = 0;

	if (spotlight)
	{
		const CanvasQuad whole = { 0, 0, (float)frame->logical_width, (float)frame->logical_height, 0, 0, SPOT_W, SPOT_H };
		push_quad(vertices + vertex_count, &whole, SPOT_W, SPOT_H);
		BTBHGPUCanvasBatch *b = &batches_2d[batch_count_2d++];
		b->first_vertex = vertex_count;
		b->vertex_count = 6;
		b->texture = spot_texture;
		b->blend_mode = BTBH_GPU_CANVAS_BLEND_ALPHA;
		vertex_count += 6;
	}

	// The HUD's quads that go under the screen's.
	hud_batches(0, hud_under, vertices, &vertex_count, batches_2d, &batch_count_2d);

	for (int i = 0; i < quad_count; ++i)
	{
		BTBHGPUCanvasBatch *batch = &batches_2d[batch_count_2d++];
		batch->first_vertex = vertex_count;
		batch->vertex_count = 6;
		batch->blend_mode = BTBH_GPU_CANVAS_BLEND_ALPHA;
		if (quads[i].sharp && sharp != NULL)
		{
			// (The target holds the screen with its alpha multiplied in.)
			CanvasQuad q = quads[i];
			q.source_x = q.source_y = 0;
			q.source_w = q.source_h = 1;
			push_quad(vertices + vertex_count, &q, 1, 1);
			batch->texture = sharp;
			batch->blend_mode = BTBH_GPU_CANVAS_BLEND_PREMULTIPLIED_ALPHA;
		}
		else if (quads[i].panel)
		{
			// The upscaled picture of the panel under it (its size whatever the upscale's).
			if (panel_art != NULL)
			{
				const CanvasQuad art = { quads[i].x, quads[i].y, quads[i].w, quads[i].h, 0, 0, 1, 1 };
				push_quad(vertices + vertex_count, &art, 1, 1);
				batch->texture = panel_art;
				vertex_count += 6;
				batch = &batches_2d[batch_count_2d++];
				batch->first_vertex = vertex_count;
				batch->vertex_count = 6;
				batch->blend_mode = BTBH_GPU_CANVAS_BLEND_ALPHA;
			}
			// The panel texture holds the screen from the panel's column on, scaled up.
			CanvasQuad q = quads[i];
			q.source_x = (q.source_x - L3D_PLAYFIELD_W) * PANEL_HD_SCALE;
			q.source_y *= PANEL_HD_SCALE;
			q.source_w *= PANEL_HD_SCALE;
			q.source_h *= PANEL_HD_SCALE;
			push_quad(vertices + vertex_count, &q, PANEL_HD_W, PANEL_HD_H);
			batch->texture = panel_texture;
		}
		else
		{
			push_quad(vertices + vertex_count, &quads[i], SCREEN_W, SCREEN_H);
			batch->texture = screen_texture;
		}
		vertex_count += 6;
	}

	// The modern HUD (and the UI's quads), in batches of quads with the same texture.
	hud_batches(hud_under, hud_quad_count, vertices, &vertex_count, batches_2d, &batch_count_2d);

	// A fade (the palette's) over everything.
	if (canvas_fade[3] > 0)
	{
		const CanvasQuad whole = { 0, 0, (float)frame->logical_width, (float)frame->logical_height, 0, 0, 1, 1 };
		push_quad(vertices + vertex_count, &whole, 1, 1);
		for (int i = 0; i < 6; ++i)
		{
			BTBHGPUCanvasVertex *v = &vertices[vertex_count + i];
			v->red = canvas_fade[0];
			v->green = canvas_fade[1];
			v->blue = canvas_fade[2];
			v->alpha = canvas_fade[3];
		}
		BTBHGPUCanvasBatch *b = &batches_2d[batch_count_2d++];
		b->first_vertex = vertex_count;
		b->vertex_count = 6;
		b->texture = NULL;
		b->blend_mode = BTBH_GPU_CANVAS_BLEND_ALPHA;
		vertex_count += 6;
	}

	BTBHGPUCanvasPass passes[2 + SCENE_BLUR_STEPS];
	memset(passes, 0, sizeof(passes));
	int pass_count = 0;
	for (int i = 0; i < blur_passes; ++i)
	{
		passes[pass_count].first_batch = (uint32_t)i;
		passes[pass_count].batch_count = 1;
		passes[pass_count].target = scene_blur[i];
		passes[pass_count].clear_enabled = 1;
		passes[pass_count].clear_alpha = 255;
		++pass_count;
	}
	if (prepass)
	{
		passes[pass_count].first_batch = (uint32_t)blur_passes;
		passes[pass_count].batch_count = 1;
		passes[pass_count].target = sharp;
		passes[pass_count].clear_enabled = 1;
		passes[pass_count].clear_alpha = 0;
		++pass_count;
	}
	BTBHGPUCanvasPass *screen_pass = &passes[pass_count++];
	screen_pass->first_batch = (uint32_t)(blur_passes + prepass);
	screen_pass->batch_count = (uint32_t)(batch_count_2d - blur_passes - prepass);
	screen_pass->target = NULL;
	screen_pass->clear_enabled = clear;
	screen_pass->clear_alpha = 255;

	// Frames shown between ticks don't count as the game's frames (dumps, TYR3D_EXIT_AFTER).
	static int dump_ahead = -1;  // TYR3D_DUMP_AHEAD=1: they do, to check them
	if (dump_ahead < 0)
		dump_ahead = SDL_getenv("TYR3D_DUMP_AHEAD") != NULL;
	const bool tick_frame = ahead == 0 || dump_ahead || rgpu_tick_first;
	const bool capture = tick_frame && dev_capture_next_frame();
	if (capture)
		btbh_gpu_window_request_presented_frame_readback(window);

	hud_quad_count = 0;  // made again for each 3D frame
	hud_under = 0;

	BTBHGPUCanvasReport report;
	const Uint64 canvas_start = SDL_GetTicksNS();
	if (btbh_gpu_window_canvas_present(window,
	        shader_paths[SH_CANVAS_VERT], shader_paths[SH_CANVAS_FRAG], shader_paths[SH_CANVAS_TEXTURED_FRAG],
	        shader_format, vertices, vertex_count, batches_2d, (uint32_t)batch_count_2d, passes, (uint32_t)pass_count,
	        &report) != BTBH_GPU_OK)
	{
		fprintf(stderr, "warning: canvas present failed: %s\n", report.message);
	}
	perf_frame.acquire_ms = (SDL_GetTicksNS() - canvas_start) / 1e6;
	if (scene_capture != NULL)
	{
		// (Released once the GPU is done with it.)
		btbh_gpu_texture_destroy(scene_capture);
		scene_capture = NULL;
		scene_blur_valid = true;
	}

	if (capture)
	{
		const size_t needed = (size_t)frame->drawable_width * frame->drawable_height * 4;
		if (needed > readback_capacity)
		{
			free(readback_rgba);
			readback_rgba = malloc(needed);
			readback_capacity = readback_rgba != NULL ? needed : 0;
		}
		BTBHGPUCanvasReport readback_report;
		if (readback_rgba != NULL &&
		    btbh_gpu_window_readback_presented_frame(window, readback_rgba, (uint32_t)readback_capacity, &readback_report) == BTBH_GPU_OK)
		{
			dev_on_frame_presented(readback_rgba, readback_report.drawable_width, readback_report.drawable_height,
			                       readback_report.drawable_width * 4);
			return;
		}
	}
	if (tick_frame)
		dev_on_frame_presented(NULL, 0, 0, 0);
}

/* --- 2D ------------------------------------------------------------------------------------ */

/*
 * The modern UI's screens (ui.h): the screen's picture blurred, a quarter of its size and softened,
 * for the window round the picture (instead of black bars) and the frosted glass under the UI's
 * panels. It is mapped over the window as the picture would cover it (cover_map).
 */
#define BLUR_W 80
#define BLUR_H 50
#define BLUR_RADIUS 2  // of each of the three box blurs (about a Gaussian), blurred pixels
BTBHGPUTexture *blur_texture = NULL;
bool blur_ready = false;  // made for the frame being drawn
float cover_map[4];       // where the blurred picture lies: x, y, w, h (points)
BTBHGPUTexture *frost_texture = NULL;  // what frosted glass shows: blur_texture, or the 3D scene's (scene_blur)
bool blur_ready_once = false;  // blur_texture holds a blurred picture (forget_ui_textures)

// A box blur of a line of RGB triplets (n of them, stride apart, in triplets) with the edges held.
static void blur_line(Uint32 *v, int n, int stride, Uint32 *line)
{
	for (int i = 0; i < n; ++i)
		for (int k = 0; k < 3; ++k)
			line[i * 3 + k] = v[i * stride * 3 + k];
	Uint32 sum[3] = { 0, 0, 0 };
	for (int i = -BLUR_RADIUS; i <= BLUR_RADIUS; ++i)
	{
		const int j = SDL_clamp(i, 0, n - 1);
		for (int k = 0; k < 3; ++k)
			sum[k] += line[j * 3 + k];
	}
	for (int i = 0; i < n; ++i)
	{
		const int in = SDL_min(i + BLUR_RADIUS + 1, n - 1) * 3, out = SDL_max(i - BLUR_RADIUS, 0) * 3;
		for (int k = 0; k < 3; ++k)
		{
			v[i * stride * 3 + k] = sum[k] / (2 * BLUR_RADIUS + 1);
			sum[k] += line[in + k] - line[out + k];
		}
	}
}

// The picture (SCREEN_W x SCREEN_H, RGBA) blurred into blur_texture: a quarter of its size, softened.
// Not made again while the picture stays as it was (a sparse hash); when only its content changes, at
// most every 50 ms (a screen that animates: about every third frame; it's soft and dimmed, the lag
// doesn't show); when the palette changes (fades), at once.
void make_blur(const Uint32 *rgba, float window_w, float window_h)
{
	const Uint64 start = SDL_GetPerformanceCounter();
	if (blur_texture == NULL)
		blur_texture = create_texture_filtered(BLUR_W, BLUR_H, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	static Uint32 c[BLUR_W * BLUR_H * 3];
	static Uint32 line[(BLUR_W > BLUR_H ? BLUR_W : BLUR_H) * 3];
	static Uint32 out[BLUR_W * BLUR_H];
	static Uint32 last_picture = 0, last_palette = 0;
	static Uint64 made_at = 0;
	Uint32 picture = 2166136261u, palette = 2166136261u;
	for (int i = 0; i < SCREEN_W * SCREEN_H; i += 7)
		picture = (picture ^ rgba[i]) * 16777619u;
	for (int i = 0; i < 256; ++i)
		palette = (palette ^ rgb_palette[i]) * 16777619u;
	const Uint64 now = SDL_GetTicks();
	const bool due = !blur_ready_once || palette != last_palette || (picture != last_picture && now - made_at >= 50);
	if (due)
	{
		// (Transparent pixels are black.)
		for (int y = 0; y < BLUR_H; ++y)
			for (int x = 0; x < BLUR_W; ++x)
			{
				Uint32 sum[3] = { 0, 0, 0 };
				for (int dy = 0; dy < 4; ++dy)
				{
					const Uint8 *p = (const Uint8 *)&rgba[(4 * y + dy) * SCREEN_W + 4 * x];
					sum[0] += (Uint32)p[0] + p[4] + p[8] + p[12];
					sum[1] += (Uint32)p[1] + p[5] + p[9] + p[13];
					sum[2] += (Uint32)p[2] + p[6] + p[10] + p[14];
				}
				Uint32 *o = &c[(y * BLUR_W + x) * 3];
				o[0] = sum[0] / 16;
				o[1] = sum[1] / 16;
				o[2] = sum[2] / 16;
			}
		for (int pass = 0; pass < 3; ++pass)
		{
			for (int y = 0; y < BLUR_H; ++y)
				blur_line(&c[y * BLUR_W * 3], BLUR_W, 1, line);
			for (int x = 0; x < BLUR_W; ++x)
				blur_line(&c[x * 3], BLUR_H, BLUR_W, line);
		}
		for (int i = 0; i < BLUR_W * BLUR_H; ++i)
			out[i] = pack_rgba((Uint8)SDL_min(c[i * 3], 255u), (Uint8)SDL_min(c[i * 3 + 1], 255u), (Uint8)SDL_min(c[i * 3 + 2], 255u));
		btbh_gpu_texture_update_rgba8(blur_texture, (const uint8_t *)out, 0, 0, BLUR_W, BLUR_H);
		last_picture = picture;
		last_palette = palette;
		made_at = now;
		blur_ready_once = true;
	}
	const float s = SDL_max(window_w / SCREEN_W, window_h / SCREEN_H);
	cover_map[0] = (window_w - SCREEN_W * s) / 2;
	cover_map[1] = (window_h - SCREEN_H * s) / 2;
	cover_map[2] = SCREEN_W * s;
	cover_map[3] = SCREEN_H * s;
	frost_texture = blur_texture;
	blur_ready = true;
	static Uint64 spent = 0;
	static int made = 0;
	spent += SDL_GetPerformanceCounter() - start;
	if (++made == 120)
	{
		if (SDL_getenv("TYR3D_PROFILE") != NULL)
			printf("blur: %.3f ms a frame\n", (double)spent * 1000.0 / SDL_GetPerformanceFrequency() / made);
		spent = 0;
		made = 0;
	}
}

// A quad from the blurred picture where it lies under it, a colour each corner (times the picture).
void frost_quad(const float x[4], const float y[4], const float (*tint)[4])
{
	if (!blur_ready || frost_texture == NULL)
		return;
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	*q = (HudQuad){ .free = true, .texture = frost_texture };
	for (int k = 0; k < 4; ++k)
		q->corner[k] = (BTBHGPUCanvasVertex){ x[k], y[k], (x[k] - cover_map[0]) / cover_map[2], (y[k] - cover_map[1]) / cover_map[3],
		                                      tint[k][0], tint[k][1], tint[k][2], tint[k][3] };
}

void colour_quad(const float x[4], const float y[4], const float (*rgba)[4])
{
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	*q = (HudQuad){ .free = true };
	for (int k = 0; k < 4; ++k)
		q->corner[k] = (BTBHGPUCanvasVertex){ x[k], y[k], 0, 0, rgba[k][0], rgba[k][1], rgba[k][2], rgba[k][3] };
}

/*
 * Round a screen filling the window's height (ui_fill_screens): the blurred picture in the rest of the
 * window, dimmed, darker towards the window's edges, and a soft shadow round the picture.
 */
#define SURROUND_LIGHT 0.42f  // the blurred picture's brightness beside the picture
#define SURROUND_EDGE 0.2f    // and at the window's edges
#define SURROUND_SHADOW 0.032f  // the picture's shadow on it, of the window's height

void add_surround(const SDL_Rect *dst, float window_w, float window_h)
{
	const float x0 = (float)dst->x, y0 = (float)dst->y, x1 = (float)(dst->x + dst->w), y1 = (float)(dst->y + dst->h);
	const float light[4] = { SURROUND_LIGHT, SURROUND_LIGHT * 0.96f, SURROUND_LIGHT * 0.92f, 1 };
	const float edge[4] = { SURROUND_EDGE, SURROUND_EDGE * 0.96f, SURROUND_EDGE * 0.92f, 1 };
	if (x0 > 0.5f)  // left and right
	{
		const float lx[4] = { 0, x0, x0, 0 }, ly[4] = { 0, 0, window_h, window_h };
		const float lt[4][4] = { { edge[0], edge[1], edge[2], 1 }, { light[0], light[1], light[2], 1 },
		                         { light[0], light[1], light[2], 1 }, { edge[0], edge[1], edge[2], 1 } };
		frost_quad(lx, ly, lt);
		const float rx[4] = { x1, window_w, window_w, x1 }, ry[4] = { 0, 0, window_h, window_h };
		const float rt[4][4] = { { light[0], light[1], light[2], 1 }, { edge[0], edge[1], edge[2], 1 },
		                         { edge[0], edge[1], edge[2], 1 }, { light[0], light[1], light[2], 1 } };
		frost_quad(rx, ry, rt);
	}
	if (y0 > 0.5f)  // above and below
	{
		const float tx[4] = { x0, x1, x1, x0 }, ty[4] = { 0, 0, y0, y0 };
		const float tt[4][4] = { { edge[0], edge[1], edge[2], 1 }, { edge[0], edge[1], edge[2], 1 },
		                         { light[0], light[1], light[2], 1 }, { light[0], light[1], light[2], 1 } };
		frost_quad(tx, ty, tt);
		const float bx[4] = { x0, x1, x1, x0 }, by[4] = { y1, y1, window_h, window_h };
		const float bt[4][4] = { { light[0], light[1], light[2], 1 }, { light[0], light[1], light[2], 1 },
		                         { edge[0], edge[1], edge[2], 1 }, { edge[0], edge[1], edge[2], 1 } };
		frost_quad(bx, by, bt);
	}
	// The picture's shadow: a band along each edge with the blurred picture beyond it.
	const float d = SURROUND_SHADOW * window_h;
	const float dark[4] = { 0, 0, 0, 0.6f }, clear[4] = { 0, 0, 0, 0 };
	if (x0 > 0.5f)
	{
		const float lx[4] = { x0 - d, x0, x0, x0 - d }, ly[4] = { y0, y0, y1, y1 };
		const float lc[4][4] = { { clear[0], clear[1], clear[2], clear[3] }, { dark[0], dark[1], dark[2], dark[3] },
		                         { dark[0], dark[1], dark[2], dark[3] }, { clear[0], clear[1], clear[2], clear[3] } };
		colour_quad(lx, ly, lc);
		const float rx[4] = { x1, x1 + d, x1 + d, x1 }, ry[4] = { y0, y0, y1, y1 };
		const float rc[4][4] = { { dark[0], dark[1], dark[2], dark[3] }, { clear[0], clear[1], clear[2], clear[3] },
		                         { clear[0], clear[1], clear[2], clear[3] }, { dark[0], dark[1], dark[2], dark[3] } };
		colour_quad(rx, ry, rc);
	}
	if (y0 > 0.5f)
	{
		const float tx[4] = { x0, x1, x1, x0 }, ty[4] = { y0 - d, y0 - d, y0, y0 };
		const float tc[4][4] = { { clear[0], clear[1], clear[2], clear[3] }, { clear[0], clear[1], clear[2], clear[3] },
		                         { dark[0], dark[1], dark[2], dark[3] }, { dark[0], dark[1], dark[2], dark[3] } };
		colour_quad(tx, ty, tc);
		const float bx[4] = { x0, x1, x1, x0 }, by[4] = { y1, y1, y1 + d, y1 + d };
		const float bc[4][4] = { { dark[0], dark[1], dark[2], dark[3] }, { dark[0], dark[1], dark[2], dark[3] },
		                         { clear[0], clear[1], clear[2], clear[3] }, { clear[0], clear[1], clear[2], clear[3] } };
		colour_quad(bx, by, bc);
	}
}

/*
 * The window behind a screen laid out over the whole of it (the store): the picture blurred over it,
 * dimmed, darker towards the window's edges; hole (points: x, y, w, h), if any, left for a 3D scene.
 */
#define BACKDROP_LIGHT 0.40f
#define BACKDROP_EDGE 0.18f

void add_backdrop(float window_w, float window_h, const float *hole)
{
	if (!blur_ready)
		return;
	// Rows: above the hole, beside it (left and right), below it; each darker towards the window's top
	// and bottom, and its sides.
	const float hx0 = hole != NULL ? hole[0] : window_w / 2, hx1 = hole != NULL ? hole[0] + hole[2] : window_w / 2;
	const float hy0 = hole != NULL ? hole[1] : window_h / 2, hy1 = hole != NULL ? hole[1] + hole[3] : window_h / 2;
	const float xs[4] = { 0, hx0, hx1, window_w }, ys[4] = { 0, hy0, hy1, window_h };
	for (int r = 0; r < 3; ++r)
		for (int c = 0; c < 3; ++c)
		{
			if (r == 1 && c == 1 && hole != NULL)
				continue;
			if (xs[c + 1] - xs[c] < 0.5f || ys[r + 1] - ys[r] < 0.5f)
				continue;
			const float x[4] = { xs[c], xs[c + 1], xs[c + 1], xs[c] }, y[4] = { ys[r], ys[r], ys[r + 1], ys[r + 1] };
			float tint[4][4];
			for (int k = 0; k < 4; ++k)
			{
				// Lighter in the middle of the window, darker at its edges.
				const float u = SDL_fabsf(x[k] / window_w - 0.5f) * 2, v = SDL_fabsf(y[k] / window_h - 0.5f) * 2;
				const float e = SDL_clamp(SDL_max(u, v * 1.15f), 0.0f, 1.0f);
				const float l = BACKDROP_LIGHT + (BACKDROP_EDGE - BACKDROP_LIGHT) * e * e;
				tint[k][0] = l;
				tint[k][1] = l * 0.95f;
				tint[k][2] = l * 0.9f;
				tint[k][3] = 1;
			}
			frost_quad(x, y, tint);
		}
}

void rgpu_present_blank(void)
{
	BTBHGPUWindowReport frame;
	if (!begin_frame(&frame))
		return;
	hud_quad_count = 0;
	canvas_fade[3] = 0;
	present_canvas(NULL, 0, false, true, &frame);
}

void rgpu_present_2d(const SDL_Surface *screen, const SDL_Rect *dst)
{
	BTBHGPUWindowReport frame;
	if (!begin_frame(&frame))
		return;

	// With the 3D view on, the game's screens (menus, the store) show their texts in Oxanium.
	hud_quad_count = 0;
	blur_ready = false;
	const bool whole = screen->w == SCREEN_W && screen->h >= SCREEN_H;
	const Uint8 *pixels = NULL;
	if (l3d_enabled && whole)
	{
		pixels = screen_without_texts(screen);
		convert_pixels(pixels, screen_rgba);
	}
	else
		convert_screen(screen, screen_rgba);

	CanvasQuad quad = whole_screen_quad(dst);
	if (whole && ui_fill_screens())
	{
		// Filling the window's height: sharp, over its blurred copy.
		make_blur(screen_rgba, (float)frame.logical_width, (float)frame.logical_height);
		add_surround(dst, (float)frame.logical_width, (float)frame.logical_height);
		quad.sharp = true;
	}
	// A picture drawn anew (the logos as the game starts, the title before its menu): under the screen,
	// which keeps only what the game drew over it.
	// (While a picture slides over the screen, it and the earlier one where they are: rgpu_picture_slide.)
	if (slide[1].picture != 0)
	{
		if (pixels != NULL && match_hd_slide(pixels, screen_rgba))
		{
			add_hd_slide(dst);
			hud_under = hud_quad_count;
		}
	}
	else
	{
		hd_picture = pixels != NULL ? match_hd_picture(pixels, screen_rgba) : 0;
		hd_picture_before = hd_picture;
	}
	if (hd_picture != 0)
	{
		find_hd_logos(pixels, screen_rgba);
		add_hd_picture(0, 0, SCREEN_W, SCREEN_H, (float)dst->x, (float)dst->y, (float)dst->w, (float)dst->h, 1);
		add_hd_logos(dst);
		hud_under = hud_quad_count;
	}
	// (A data cube's face drawn anew, and the texts in Oxanium, over the screen: after the quads under it.)
	if (pixels != NULL)
	{
		find_hd_face(pixels, screen_rgba);
		add_hd_face(0, 0, SCREEN_W, SCREEN_H, (float)dst->x, (float)dst->y, (float)dst->w, (float)dst->h, 1);
		screen_text_quads(dst->x, dst->y, dst->w / (float)SCREEN_W, dst->h / (float)SCREEN_H, SCREEN_W, SCREEN_H);
	}
	btbh_gpu_texture_update_rgba8(screen_texture, (const uint8_t *)screen_rgba, 0, 0, SCREEN_W, SCREEN_H);
	present_canvas(&quad, 1, false, true, &frame);
	blur_ready = false;
	hd_picture = 0;
	hd_face = -1;
	hd_frame_shown = false;
}

