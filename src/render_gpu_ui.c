/*
 * Tyrian3D: the UI's drawing (ui.c) on the GPU: its quads, frosted glass, images and sprites, and the
 * pictures, slides, logos and faces drawn anew from data/hd (rgpu_ui_*). Part of the renderer, see
 * render_gpu_internal.h.
 */
#include "render_gpu_internal.h"

/* --- The UI's drawing (ui.c) ----------------------------------------------------------------- */

void rgpu_ui_quad(const float x[4], const float y[4], const float rgba[4][4])
{
	colour_quad(x, y, rgba);
}

void rgpu_ui_frost(const float x[4], const float y[4], const float tint[4])
{
	const float t[4][4] = { { tint[0], tint[1], tint[2], tint[3] }, { tint[0], tint[1], tint[2], tint[3] },
	                        { tint[0], tint[1], tint[2], tint[3] }, { tint[0], tint[1], tint[2], tint[3] } };
	frost_quad(x, y, t);
}

bool rgpu_ui_frost_ready(void)
{
	return blur_ready;
}

int rgpu_ui_mark(void)
{
	return hud_quad_count;
}

void rgpu_ui_fade_since(int mark, float alpha)
{
	for (int i = SDL_max(mark, 0); i < hud_quad_count; ++i)
	{
		HudQuad *q = &hud_quads[i];
		for (int k = 0; k < (q->premultiplied ? 3 : 0); ++k)
		{
			q->left[k] *= alpha;
			q->right[k] *= alpha;
		}
		q->left[3] *= alpha;
		q->right[3] *= alpha;
		q->below[3] *= alpha;
		for (int k = 0; k < 4; ++k)
		{
			q->pa[k] *= alpha;
			q->corner[k].alpha *= alpha;
		}
	}
}

// A picture of the UI's own (the pointer, ui_pointer_image) in a rectangle: RGBA (straight alpha), at most
// IMAGE_SIZE square, uploaded again when its key changes.
#define IMAGE_SIZE 128
static BTBHGPUTexture *image_texture = NULL;
static Uint32 image_key = 0;

void rgpu_ui_image(Uint32 key, const Uint32 *rgba, int w, int h, float x, float y, float dw, float dh)
{
	if (w <= 0 || h <= 0 || w > IMAGE_SIZE || h > IMAGE_SIZE)
		return;
	if (image_texture == NULL)
		image_texture = create_texture_filtered(IMAGE_SIZE, IMAGE_SIZE, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR,
		                                        BTBH_GPU_TEXTURE_FILTER_LINEAR);
	if (key != image_key)
	{
		btbh_gpu_texture_update_rgba8(image_texture, (const uint8_t *)rgba, 0, 0, (uint32_t)w, (uint32_t)h);
		image_key = key;
	}
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	*q = (HudQuad){ x, y, dw, dh, 0, 0, (float)w / IMAGE_SIZE, (float)h / IMAGE_SIZE, { 1, 1, 1, 1 }, { 1, 1, 1, 1 },
	                .texture = image_texture };
}

/*
 * Sprites of the game as the UI's icons (the special weapon, lives, bombs, the store's items, data
 * cubes): drawn into slots of a small texture in the current palette, made again when it changes.
 */
#define ICON_SLOT 48
#define ICON_SLOTS 24
static BTBHGPUTexture *icon_texture = NULL;
static struct
{
	const void *sheet;  // a Sprite2_array, or NULL for a sprite table's (table)
	unsigned int table;
	unsigned int sprite;
	bool large;
	Uint32 palette;     // hash of the palette it was drawn in
	Uint32 used;        // text_frames when last drawn
	int w, h;           // its picture's size in the slot (from its top left, ICON_PAD in)
	int x0, y0;
} icon_slots[ICON_SLOTS];

// (The window owns them: they go with it.)
void forget_ui_textures(void)
{
	sharp_target = NULL;
	sharp_w = sharp_h = 0;
	blur_texture = NULL;
	frost_texture = NULL;
	blur_ready_once = false;
	icon_texture = NULL;
	memset(icon_slots, 0, sizeof(icon_slots));
	image_texture = NULL;
	image_key = 0;
	for (int i = 0; i < SCENE_BLUR_STEPS; ++i)
		scene_blur[i] = NULL;
	scene_capture = NULL;
	scene_blur_valid = false;
	forget_model_icons();
}

static Uint32 palette_hash(void)
{
	Uint32 h = 2166136261u;
	for (int i = 0; i < 256; ++i)
		h = (h ^ rgb_palette[i]) * 16777619u;
	return h;
}

// The slot holding a sprite in the current palette (drawn into it if it isn't), or -1.
static int icon_slot(const void *sheet, unsigned int table, unsigned int sprite, bool large)
{
	if (icon_texture == NULL)
		icon_texture = create_texture(ICON_SLOT * ICON_SLOTS, ICON_SLOT, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR);
	static Uint32 hash_frame = 0, hash = 0;
	if (hash_frame != text_frames || hash == 0)
	{
		hash = palette_hash();
		hash_frame = text_frames;
	}
	int slot = -1, oldest = 0;
	for (int i = 0; i < ICON_SLOTS && slot < 0; ++i)
		if (icon_slots[i].sheet == sheet && icon_slots[i].table == table && icon_slots[i].sprite == sprite &&
		    icon_slots[i].large == large && icon_slots[i].w > 0)
			slot = i;
	for (int i = 1; i < ICON_SLOTS; ++i)
		if (icon_slots[i].used < icon_slots[oldest].used)
			oldest = i;
	if (slot < 0 || icon_slots[slot].palette != hash)
	{
		if (slot < 0)
			slot = oldest;
		// (As wide as the screen: the game's sprite drawing steps its rows by the screen's pitch.)
		static SDL_Surface *canvas = NULL;
		if (canvas == NULL && (canvas = SDL_CreateSurface(SCREEN_W, ICON_SLOT + 8, SDL_PIXELFORMAT_INDEX8)) == NULL)
			return -1;
		SDL_FillSurfaceRect(canvas, NULL, 0);
		int x0, y0, w, h;
		if (sheet != NULL)
		{
			x0 = large ? 4 : 10, y0 = large ? 2 : 9, w = large ? 24 : 12, h = large ? 28 : 14;
			if (large)
				blit_sprite2x2(canvas, x0, y0, *(const Sprite2_array *)sheet, sprite);
			else
				blit_sprite2(canvas, x0, y0, *(const Sprite2_array *)sheet, sprite);
		}
		else
		{
			if (!sprite_exists(table, sprite))
				return -1;
			x0 = y0 = 2;
			w = SDL_min((int)get_sprite_width(table, sprite), ICON_SLOT - 4);
			h = SDL_min((int)get_sprite_height(table, sprite), ICON_SLOT - 4);
			blit_sprite(canvas, x0, y0, table, sprite);
		}
		static Uint32 rgba[ICON_SLOT * ICON_SLOT];
		for (int py = 0; py < ICON_SLOT; ++py)
			for (int px = 0; px < ICON_SLOT; ++px)
			{
				const Uint8 index = ((const Uint8 *)canvas->pixels)[py * canvas->pitch + px];
				rgba[py * ICON_SLOT + px] = index == 0 ? 0 : rgb_palette[index];
			}
		btbh_gpu_texture_update_rgba8(icon_texture, (const uint8_t *)rgba, (uint32_t)(slot * ICON_SLOT), 0, ICON_SLOT, ICON_SLOT);
		icon_slots[slot].sheet = sheet;
		icon_slots[slot].table = table;
		icon_slots[slot].sprite = sprite;
		icon_slots[slot].large = large;
		icon_slots[slot].palette = hash;
		icon_slots[slot].x0 = x0;
		icon_slots[slot].y0 = y0;
		icon_slots[slot].w = w;
		icon_slots[slot].h = h;
	}
	icon_slots[slot].used = text_frames;
	return slot;
}

static void icon_quad(int slot, float x, float y, float w, float h, float alpha)
{
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	const float sx = (float)icon_slots[slot].x0, sy = (float)icon_slots[slot].y0;
	const float sw = (float)icon_slots[slot].w, sh = (float)icon_slots[slot].h;
	const float u0 = (slot * ICON_SLOT + sx) / (ICON_SLOT * ICON_SLOTS), u1 = (slot * ICON_SLOT + sx + sw) / (ICON_SLOT * ICON_SLOTS);
	const float v0 = sy / ICON_SLOT, v1 = (sy + sh) / ICON_SLOT;
	*q = (HudQuad){ x, y, w, h, u0, v0, u1, v1, { 1, 1, 1, alpha }, { 1, 1, 1, alpha }, .texture = icon_texture };
}

/*
 * The modern UI's icons drawn anew (data/hd/icons, TYR3D_EXPORT_PICTURES' icons/ through tools/upscale_sprites.py):
 * shop_<sprite>.png for the store's items (shopSpriteSheet's 2x2 sprites, as its cards show them), ship_, shipt_
 * (T2000's), ship_s_ (small), special_, option_ (the data cube icons) and planet_<sprite>.png for the planets of its
 * map (PLANET_SHAPES); where one is there, it is drawn instead of the
 * sprite's pixels, in the same rectangle (each loaded as it is first drawn).
 */
#define HD_ICONS 384
static struct
{
	const void *sheet;
	unsigned int table, sprite;
	bool large;
	BTBHGPUTexture *texture;  // (NULL: none drawn anew)
} hd_icons[HD_ICONS];
static int hd_icon_count = 0;

static BTBHGPUTexture *hd_icon(const void *sheet, unsigned int table, unsigned int sprite, bool large)
{
	// (The kinds TYR3D_EXPORT_PICTURES' icons/ has: the store's items, the ships, the HUD's small ship and bomb,
	// the specials, the data cube icons, the planets.)
	const char *kind = NULL;
	if (sheet == (const void *)&shopSpriteSheet && large)
		kind = "shop";
	else if (sheet == (const void *)&spriteSheet9)
		kind = large ? "ship" : "ship_s";
	else if (sheet == (const void *)&spriteSheetT2000 && large)
		kind = "shipt";
	else if (sheet == (const void *)&spriteSheet10 && large)
		kind = "special";
	else if (sheet == NULL && table == PLANET_SHAPES)
		kind = "planet";
	else if (sheet == NULL && table == OPTION_SHAPES)
		kind = "option";
	if (kind == NULL || window == NULL)
		return NULL;
	for (int i = 0; i < hd_icon_count; ++i)
		if (hd_icons[i].sheet == sheet && hd_icons[i].table == table && hd_icons[i].sprite == sprite && hd_icons[i].large == large)
			return hd_icons[i].texture;
	if (hd_icon_count >= HD_ICONS)
		return NULL;
	char dir[1024], path[1200];
	const char *base = tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir));
	snprintf(path, sizeof(path), "%s/icons/%s_%u.png", base, kind, sprite);
	BTBHGPUTexture *texture = NULL;
	if (SDL_GetPathInfo(path, NULL))
	{
		BTBHGPUTextureReport report;
		texture = btbh_gpu_window_texture_load_ex(window, path, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR, BTBH_GPU_TEXTURE_WRAP_CLAMP,
		                                          BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, &report);
	}
	hd_icons[hd_icon_count].sheet = sheet;
	hd_icons[hd_icon_count].table = table;
	hd_icons[hd_icon_count].sprite = sprite;
	hd_icons[hd_icon_count].large = large;
	hd_icons[hd_icon_count++].texture = texture;
	return texture;
}

static void hd_icon_quad(BTBHGPUTexture *texture, float x, float y, float w, float h, float alpha)
{
	HudQuad *q = hud_quad_add();
	if (q != NULL)
		*q = (HudQuad){ x, y, w, h, 0, 0, 1, 1, { 1, 1, 1, alpha }, { 1, 1, 1, alpha }, .texture = texture };
}

void rgpu_ui_sprite(const void *sheet, unsigned int sprite, bool large, float x, float y, float w, float h, float alpha)
{
	if (sheet == NULL || ((const Sprite2_array *)sheet)->data == NULL)
		return;
	BTBHGPUTexture *hd = hd_icon(sheet, 0, sprite, large);
	if (hd != NULL)
	{
		hd_icon_quad(hd, x, y, w, h, alpha);
		return;
	}
	const int slot = icon_slot(sheet, 0, sprite, large);
	if (slot >= 0)
		icon_quad(slot, x, y, w, h, alpha);
}

/*
 * The map's turning planets as 3D spheres (data/hd/planets/planet3d_<first sprite>.png, tools/planets3d.py: the
 * planet's surface put together from its 15 frames, rendered anew as a lit, turning sphere with its atmosphere, in
 * PLANET3D_FRAMES frames): wherever the UI shows one of a turning planet's frames (the store's map, the rogue run's
 * map), its sphere turns there instead, a turn every PLANET3D_TURN seconds, frame to frame crossfaded.
 */
#define PLANET3D_FRAMES 48
#define PLANET3D_COLUMNS 8
#define PLANET3D_ROWS 6
#define PLANET3D_RADIUS 0.78f  // the disc's radius, of a frame's half
#define PLANET3D_TURN 40.0f

static const int planet3d_first[] = { 3, 19, 35, 51, 67, 83, 99, 115, 131 };
static struct
{
	bool looked;
	BTBHGPUTexture *texture;
} planet3d[SDL_arraysize(planet3d_first)];

static bool planet3d_quad(unsigned int sprite, float x, float y, float w, float h, float alpha)
{
	int g = -1;
	for (int i = 0; i < (int)SDL_arraysize(planet3d_first) && g < 0; ++i)
		if ((int)sprite >= planet3d_first[i] - (i > 0) && (int)sprite <= planet3d_first[i] + 14)  // (16 a planet but the first's)
			g = i;
	if (g < 0 || window == NULL)
		return false;
	if (!planet3d[g].looked)
	{
		planet3d[g].looked = true;
		char dir[1024], path[1200];
		const char *base = tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir));
		snprintf(path, sizeof(path), "%s/planets/planet3d_%d.png", base, planet3d_first[g]);
		if (SDL_GetPathInfo(path, NULL))
		{
			BTBHGPUTextureReport report;
			planet3d[g].texture = btbh_gpu_window_texture_load_ex(window, path, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR,
			                                                      BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, &report);
		}
	}
	if (planet3d[g].texture == NULL)
		return false;
	// The disc as wide as the sprite's (its mean size), the frame round it room for the halo; each planet its own
	// place in the turn.
	const float d = (w + h) / 2 / PLANET3D_RADIUS;
	const float qx = x + w / 2 - d / 2, qy = y + h / 2 - d / 2;
	const float turn = fmodf(SDL_GetTicks() / 1000.0f / PLANET3D_TURN + g * 0.37f, 1.0f) * PLANET3D_FRAMES;
	const int k0 = (int)turn % PLANET3D_FRAMES, k1 = (k0 + 1) % PLANET3D_FRAMES;
	const float f = turn - floorf(turn);
	for (int i = 0; i < 2; ++i)
	{
		const int k = i == 0 ? k0 : k1;
		const float a = i == 0 ? alpha : alpha * f;
		if (a <= 0.001f)
			continue;
		HudQuad *q = hud_quad_add();
		if (q == NULL)
			return true;
		const float u0 = (float)(k % PLANET3D_COLUMNS) / PLANET3D_COLUMNS, v0 = (float)(k / PLANET3D_COLUMNS) / PLANET3D_ROWS;
		*q = (HudQuad){ qx, qy, d, d, u0, v0, u0 + 1.0f / PLANET3D_COLUMNS, v0 + 1.0f / PLANET3D_ROWS, { 1, 1, 1, a }, { 1, 1, 1, a },
		                .texture = planet3d[g].texture };
	}
	return true;
}

void rgpu_ui_table_sprite(unsigned int table, unsigned int sprite, float x, float y, float w, float h, float alpha)
{
	if (table == PLANET_SHAPES && planet3d_quad(sprite, x, y, w, h, alpha))
		return;
	const int slot = icon_slot(NULL, table, sprite, false);
	if (slot < 0)
		return;
	// Fitted in the rectangle at its own aspect.
	const float aspect = (float)icon_slots[slot].w / SDL_max(icon_slots[slot].h, 1);
	float dw = w, dh = w / aspect;
	if (dh > h)
	{
		dh = h;
		dw = h * aspect;
	}
	BTBHGPUTexture *hd = hd_icon(NULL, table, sprite, false);
	if (hd != NULL)
		hd_icon_quad(hd, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, alpha);
	else
		icon_quad(slot, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, alpha);
}

/*
 * Pictures drawn anew (data/hd/pictures/pic_NN.png: tyrian.pic's pictures as TYR3D_EXPORT_PICTURES exports
 * them, drawn again at any size in the same frame, 16:10): where the modern UI shows one of the game's
 * pictures much as the game loaded it (the title, the menus' backgrounds, a story's picture), the new
 * picture shows under the screen's, which keeps only what the game drew on its picture (the logo, texts),
 * in the palette's colours; the new picture fades with the palette.
 */
#define HD_PICTURE_SAME 0.45f  // the share of the picture's own pixels the screen shows as loaded for the new one to show (a story's text covers some)

#define HD_PICTURE_TSHP2 (PCX_NUM + 1)  // tshp2.pcx, a story picture (]P0), after tyrian.pic's

static struct
{
	BTBHGPUTexture *texture;
	Uint8 *original;         // the picture as the game loads it
	SDL_Color palette[256];  // in its palette
	int uses[256];           // how many of its pixels have each colour
} hd_pictures[HD_PICTURE_TSHP2 + 1];

// tshp2.pcx as JE_loadPCX reads it: 320 x 200 run-length pixels after the header, its palette at the end.
static bool load_tshp2(Uint8 *pixels, SDL_Color *palette)
{
	char path[1024];
	snprintf(path, sizeof(path), "%s/tshp2.pcx", data_dir());
	size_t size = 0;
	Uint8 *data = SDL_LoadFile(path, &size);
	if (data == NULL || size < 128 + 769)
	{
		SDL_free(data);
		return false;
	}
	const Uint8 *pal = data + size - 769;
	for (int i = 0; i < 256; ++i)
		palette[i] = pal[0] == 12 ? (SDL_Color){ pal[1 + i * 3], pal[2 + i * 3], pal[3 + i * 3], 255 } : (SDL_Color){ 0, 0, 0, 255 };
	size_t at = 128;
	for (int i = 0; i < SCREEN_W * SCREEN_H && at < size;)
	{
		const Uint8 p = data[at++];
		if ((p & 0xc0) == 0xc0 && at < size)
		{
			const Uint8 v = data[at++];
			for (int k = 0; k < (p & 0x3f) && i < SCREEN_W * SCREEN_H; ++k)
				pixels[i++] = v;
		}
		else
			pixels[i++] = p;
	}
	SDL_free(data);
	return true;
}
int hd_picture = 0;  // the picture shown anew this frame (0: none)
static float hd_picture_brightness = 1;  // how bright the palette is against the picture's own
static float hd_picture_white = 0;       // or how far it has faded to white

static void find_hd_pictures(void)
{
	static bool found = false;
	if (found || window == NULL)
		return;
	found = true;
	char dir[1024], path[1200];
	const char *base = tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir));
	SDL_Surface *surface = NULL;
	for (int n = 1; n <= HD_PICTURE_TSHP2; ++n)
	{
		if (n == HD_PICTURE_TSHP2)
			snprintf(path, sizeof(path), "%s/pictures/tshp2.png", base);
		else
			snprintf(path, sizeof(path), "%s/pictures/pic_%02d.png", base, n);
		if (!SDL_GetPathInfo(path, NULL))
			continue;
		BTBHGPUTextureReport report;
		BTBHGPUTexture *texture = btbh_gpu_window_texture_load_ex(window, path, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR,
		                                                          BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR,
		                                                          &report);
		if (surface == NULL)
			surface = SDL_CreateSurface(SCREEN_W, SCREEN_H, SDL_PIXELFORMAT_INDEX8);
		Uint8 *original = malloc(SCREEN_W * SCREEN_H);
		if (texture == NULL || surface == NULL || original == NULL)
		{
			free(original);
			fprintf(stderr, "warning: picture %s: %s\n", path, texture == NULL ? report.message : "no memory");
			continue;
		}
		if (n == HD_PICTURE_TSHP2)
		{
			if (!load_tshp2(original, hd_pictures[n].palette))
			{
				fprintf(stderr, "warning: picture %s: can't read tshp2.pcx in %s\n", path, data_dir());
				free(original);
				continue;
			}
		}
		else
		{
			// (JE_loadPic sets the game's colors too: kept as they were. Its palette is read when it is matched:
			// this may run before the game has loaded its palettes.)
			Palette kept;
			memcpy(kept, colors, sizeof(kept));
			JE_loadPic(surface, (JE_byte)n, false);
			memcpy(colors, kept, sizeof(kept));
			for (int y = 0; y < SCREEN_H; ++y)
				memcpy(original + y * SCREEN_W, (const Uint8 *)surface->pixels + y * surface->pitch, SCREEN_W);
		}
		hd_pictures[n].texture = texture;
		hd_pictures[n].original = original;
		for (int i = 0; i < SCREEN_W * SCREEN_H; ++i)
			++hd_pictures[n].uses[original[i]];
		printf("picture %d drawn anew: %s\n", n, path);
	}
	if (surface != NULL)
		SDL_DestroySurface(surface);
}

// The median of n values, each counted weight times (empty: none).
static float weighted_median(const float *v, const int *weight, int n, float none)
{
	long total = 0;
	for (int i = 0; i < n; ++i)
		total += weight[i];
	if (total == 0)
		return none;
	// (Few values: a selection by repeated minimum is fast enough.)
	static bool used[256];
	memset(used, 0, sizeof(used));
	long seen = 0;
	for (int k = 0; k < n; ++k)
	{
		int m = -1;
		for (int i = 0; i < n; ++i)
			if (!used[i] && (m < 0 || v[i] < v[m]))
				m = i;
		used[m] = true;
		seen += weight[m];
		if (seen * 2 >= total)
			return v[m];
	}
	return none;
}

// The picture drawn anew that the screen's picture is (0: none) and, if one, the screen's pixels in rgba
// only where the game drew over it (the rest clear).
int match_hd_picture(const Uint8 *picture, Uint32 *rgba)
{
	find_hd_pictures();
	// (Counting the picture's own pixels, not its empty colour 0: a black screen is no picture.)
	int best = 0;
	float best_share = HD_PICTURE_SAME;
	for (int n = 1; n <= HD_PICTURE_TSHP2; ++n)
	{
		if (hd_pictures[n].original == NULL)
			continue;
		int same = 0, own = 0;
		for (int i = 0; i < SCREEN_W * SCREEN_H; ++i)
			if (hd_pictures[n].original[i] != 0)
			{
				++own;
				same += picture[i] == hd_pictures[n].original[i];
			}
		const float share = own > 0 ? same / (float)own : 0.0f;
		if (share > best_share)
		{
			best = n;
			best_share = share;
		}
	}
	if (SDL_getenv("TYR3D_DEBUG_PICTURES") != NULL)
		for (int n = 1; n <= HD_PICTURE_TSHP2; ++n)
			if (hd_pictures[n].original != NULL)
			{
				int same = 0;
				for (int i = 0; i < SCREEN_W * SCREEN_H; ++i)
					same += picture[i] == hd_pictures[n].original[i];
				printf("debug picture %d: same %.3f\n", n, same / (float)(SCREEN_W * SCREEN_H));
			}
	if (best == 0)
		return 0;
	const Uint8 *original = hd_pictures[best].original;
	for (int i = 0; i < SCREEN_W * SCREEN_H; ++i)
		if (picture[i] == original[i])
			rgba[i] = 0;
	hd_picture_fade(best);
	if (SDL_getenv("TYR3D_DEBUG_PICTURES") != NULL)
		printf("debug picture shown %d: share %.3f brightness %.3f white %.3f\n", best, best_share, hd_picture_brightness,
		       hd_picture_white);
	return best;
}

// How far the palette has faded since the picture drawn anew best was loaded in its own (hd_picture_brightness,
// hd_picture_white).
void hd_picture_fade(int best)
{
	// (The palette's fade since the picture was loaded in its own: towards black or white, the median over the
	// colours it has, weighed by their pixels, so that colours the screen animates (the title's) don't count.)
	const SDL_Color *own = best == HD_PICTURE_TSHP2 ? hd_pictures[best].palette : palettes[pcxpal[best - 1]];
	float dark[256], light[256];
	int weight[256], n = 0;
	for (int i = 0; i < 256; ++i)
	{
		const SDL_Color o = own[i];
		const int sum = o.r + o.g + o.b;
		if (hd_pictures[best].uses[i] == 0 || sum < 60 || sum > 3 * 230)
			continue;
		const Uint8 *c = (const Uint8 *)&rgb_palette[i];
		dark[n] = SDL_min((c[0] + c[1] + c[2]) / (float)sum, 1.0f);
		light[n] = SDL_clamp(((c[0] + c[1] + c[2]) - sum) / (float)(3 * 255 - sum), 0.0f, 1.0f);
		weight[n++] = hd_pictures[best].uses[i];
	}
	hd_picture_brightness = weighted_median(dark, weight, n, 1.0f);
	hd_picture_white = weighted_median(light, weight, n, 0.0f);
	if (hd_picture_white < 0.02f)
		hd_picture_white = 0;
}

void rgpu_picture_slide(int picture, int x, int y, int old_x, int old_y)
{
	if (picture != 0 && slide[1].picture == 0)
		slide[0].picture = hd_picture_before;  // (as the slide begins: what the screen showed)
	if (picture <= 0 || picture >= HD_PICTURE_TSHP2)
		picture = slide[0].picture = 0;
	slide[0].x = old_x, slide[0].y = old_y;
	slide[1].picture = picture, slide[1].x = x, slide[1].y = y;
}

// Whether the screen pixel x, y is in the sliding picture's part of the screen (which the earlier one doesn't have).
static bool in_slide(int x, int y)
{
	return slide[1].picture != 0 && x >= slide[1].x && x < slide[1].x + SCREEN_W && y >= slide[1].y && y < slide[1].y + SCREEN_H;
}

// While a picture slides (rgpu_picture_slide): whether the screen shows it or the earlier one where they are (as
// match_hd_picture, each over its part of the screen), and if so the screen's pixels in rgba clear where it shows them.
bool match_hd_slide(const Uint8 *picture, Uint32 *rgba)
{
	find_hd_pictures();
	bool any = false;
	for (int l = 0; l < 2; ++l)
	{
		slide[l].shown = false;
		const int n = slide[l].picture;
		if (n == 0 || hd_pictures[n].original == NULL)
			continue;
		const Uint8 *original = hd_pictures[n].original;
		const int dx = slide[l].x, dy = slide[l].y;
		const int x0 = SDL_max(dx, 0), x1 = SDL_min(dx + SCREEN_W, SCREEN_W);
		const int y0 = SDL_max(dy, 0), y1 = SDL_min(dy + SCREEN_H, SCREEN_H);
		int same = 0, own = 0;
		for (int y = y0; y < y1; ++y)
			for (int x = x0; x < x1; ++x)
			{
				const Uint8 o = original[(y - dy) * SCREEN_W + x - dx];
				if (o != 0 && (l == 1 || !in_slide(x, y)))
				{
					++own;
					same += picture[y * SCREEN_W + x] == o;
				}
			}
		if (SDL_getenv("TYR3D_DEBUG_PICTURES") != NULL)
			printf("debug slide %d: picture %d at %d, %d: same %d of %d\n", l, n, dx, dy, same, own);
		if (own == 0 || same < own * HD_PICTURE_SAME)
			continue;
		for (int y = y0; y < y1; ++y)
			for (int x = x0; x < x1; ++x)
				if ((l == 1 || !in_slide(x, y)) && picture[y * SCREEN_W + x] == original[(y - dy) * SCREEN_W + x - dx])
					rgba[y * SCREEN_W + x] = 0;
		slide[l].shown = any = true;
		hd_picture_fade(n);
	}
	return any;
}

// A part of the picture drawn anew n (screen pixels sx, sy, sw, sh) at x, y, w, h.
static void add_hd_picture_of(int n, float sx, float sy, float sw, float sh, float x, float y, float w, float h, float alpha)
{
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	const float b = hd_picture_brightness;
	*q = (HudQuad){ x, y, w, h, sx / SCREEN_W, sy / SCREEN_H, (sx + sw) / SCREEN_W, (sy + sh) / SCREEN_H, { b, b, b, alpha },
	                { b, b, b, alpha }, .texture = hd_pictures[n].texture };
	if (hd_picture_white > 0 && (q = hud_quad_add()) != NULL)  // (a fade to white over it)
		*q = (HudQuad){ x, y, w, h, 0, 0, 1, 1, { 1, 1, 1, alpha * hd_picture_white }, { 1, 1, 1, alpha * hd_picture_white } };
}

// A part of this frame's picture drawn anew (hd_picture).
void add_hd_picture(float sx, float sy, float sw, float sh, float x, float y, float w, float h, float alpha)
{
	add_hd_picture_of(hd_picture, sx, sy, sw, sh, x, y, w, h, alpha);
}

// The sliding pictures the screen shows (match_hd_slide), where they are on it, the screen at dst: the earlier one,
// then the sliding one over it.
void add_hd_slide(const SDL_Rect *dst)
{
	const float kx = dst->w / (float)SCREEN_W, ky = dst->h / (float)SCREEN_H;
	for (int l = 0; l < 2; ++l)
	{
		if (!slide[l].shown)
			continue;
		const int dx = slide[l].x, dy = slide[l].y;
		const int x0 = SDL_max(dx, 0), x1 = SDL_min(dx + SCREEN_W, SCREEN_W);
		const int y0 = SDL_max(dy, 0), y1 = SDL_min(dy + SCREEN_H, SCREEN_H);
		add_hd_picture_of(slide[l].picture, (float)(x0 - dx), (float)(y0 - dy), (float)(x1 - x0), (float)(y1 - y0), dst->x + x0 * kx,
		                  dst->y + y0 * ky, (x1 - x0) * kx, (y1 - y0) * ky, 1);
	}
}

/*
 * The title's logo drawn anew (data/hd/pictures/logo_tyrian.png and logo_2000.png, from the export's logo_*.png,
 * redrawn in the same frame at any size): over the title's picture (4), where the screen shows the logo's sprite
 * (PLANET_SHAPES 146 at x 11, its 2000(tm) 151 at x 155, at any height: they fly in), the new logo shows in its
 * box, the screen's pixels of the sprite taken off.
 */
#define HD_LOGO_PICTURE 4
#define HD_LOGO_SAME 0.6f   // the share of the sprite's pixels the screen shows for the new logo to show (0.85 missed
                                    // them while they fly in: the 2000(tm) passes over the logo's right side)

static struct
{
	const char *file;
	unsigned int sprite;
	int x;
	BTBHGPUTexture *texture;
	Uint8 *pixels, *mask;  // the sprite as drawn (made when first needed: the shapes load late)
	int w, h;
	bool made;
	int shown_y;  // where it shows this frame, or INT_MIN
} hd_logos[] = { { "logo_tyrian.png", 146, 11 }, { "logo_2000.png", 151, 155 } };

static void load_hd_logos(void)
{
	static bool loaded = false;
	if (loaded || window == NULL)
		return;
	loaded = true;
	char dir[1024], path[1200];
	const char *base = tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir));
	for (size_t l = 0; l < COUNTOF(hd_logos); ++l)
	{
		snprintf(path, sizeof(path), "%s/pictures/%s", base, hd_logos[l].file);
		if (!SDL_GetPathInfo(path, NULL))
			continue;
		BTBHGPUTextureReport report;
		hd_logos[l].texture = btbh_gpu_window_texture_load_ex(window, path, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR, BTBH_GPU_TEXTURE_WRAP_CLAMP,
		                                                      BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, &report);
		if (hd_logos[l].texture != NULL)
			printf("logo drawn anew: %s\n", path);
	}
}

// The sprite's pixels as blit_sprite draws them.
static bool make_logo_sprite(size_t l)
{
	if (hd_logos[l].made)
		return hd_logos[l].pixels != NULL;
	if (!sprite_exists(PLANET_SHAPES, hd_logos[l].sprite))
		return false;  // (not loaded yet: tried again)
	hd_logos[l].made = true;
	const Sprite *sp = sprite(PLANET_SHAPES, hd_logos[l].sprite);
	SDL_Surface *surface = SDL_CreateSurface(SCREEN_W, SCREEN_H, SDL_PIXELFORMAT_INDEX8);
	if (surface == NULL || sp->width > SCREEN_W || sp->height > SCREEN_H)
	{
		SDL_DestroySurface(surface);
		return false;
	}
	SDL_FillSurfaceRect(surface, NULL, 0);
	blit_sprite(surface, 0, 0, PLANET_SHAPES, hd_logos[l].sprite);
	const int w = sp->width, h = sp->height;
	hd_logos[l].pixels = malloc((size_t)w * h);
	hd_logos[l].mask = malloc((size_t)w * h);
	if (hd_logos[l].pixels == NULL || hd_logos[l].mask == NULL)
	{
		SDL_DestroySurface(surface);
		return false;
	}
	for (int y = 0; y < h; ++y)
		for (int x = 0; x < w; ++x)
		{
			const Uint8 v = ((const Uint8 *)surface->pixels)[y * surface->pitch + x];
			hd_logos[l].pixels[y * w + x] = v;
			hd_logos[l].mask[y * w + x] = v != 0;
		}
	hd_logos[l].w = w;
	hd_logos[l].h = h;
	SDL_DestroySurface(surface);
	return true;
}

// Where the screen (picture: its pixels) shows the logos, their pixels taken off rgba.
void find_hd_logos(const Uint8 *picture, Uint32 *rgba)
{
	load_hd_logos();
	for (size_t l = 0; l < COUNTOF(hd_logos); ++l)
	{
		hd_logos[l].shown_y = INT_MIN;
		if (hd_picture != HD_LOGO_PICTURE || hd_logos[l].texture == NULL || !make_logo_sprite(l))
			continue;
		const int w = hd_logos[l].w, h = hd_logos[l].h, x0 = hd_logos[l].x;
		if (x0 < 0 || x0 + w > SCREEN_W)
			continue;
		int best_y = INT_MIN;
		float best = HD_LOGO_SAME;
		for (int y0 = 0; y0 + h <= SCREEN_H; ++y0)
		{
			int same = 0, all = 0;
			for (int y = 0; y < h; y += 3)  // (every third row: enough to find it)
				for (int x = 0; x < w; ++x)
					if (hd_logos[l].mask[y * w + x])
					{
						++all;
						same += picture[(y0 + y) * SCREEN_W + x0 + x] == hd_logos[l].pixels[y * w + x];
					}
			if (all > 0 && same / (float)all > best)
			{
				best = same / (float)all;
				best_y = y0;
			}
		}
		if (best_y == INT_MIN)
			continue;
		hd_logos[l].shown_y = best_y;
		for (int y = 0; y < h; ++y)
			for (int x = 0; x < w; ++x)
				if (hd_logos[l].mask[y * w + x] && picture[(best_y + y) * SCREEN_W + x0 + x] == hd_logos[l].pixels[y * w + x])
					rgba[(best_y + y) * SCREEN_W + x0 + x] = 0;
	}
}

// The logos found, drawn anew in their boxes on the screen shown at dst.
void add_hd_logos(const SDL_Rect *dst)
{
	const float kx = dst->w / (float)SCREEN_W, ky = dst->h / (float)SCREEN_H;
	// (Where the picture is cut at the top to fill a wide window, the logo resting near its top comes down as much
	// as it takes to show whole.)
	float top = (float)INT_MAX;
	for (size_t l = 0; l < COUNTOF(hd_logos); ++l)
		if (hd_logos[l].shown_y != INT_MIN)
			top = SDL_min(top, dst->y + hd_logos[l].shown_y * ky);
	const float down = SDL_max(dst->h * 0.012f - top, 0.0f);
	for (size_t l = 0; l < COUNTOF(hd_logos); ++l)
	{
		if (hd_logos[l].shown_y == INT_MIN)
			continue;
		HudQuad *q = hud_quad_add();
		if (q == NULL)
			return;
		const float b = hd_picture_brightness;
		*q = (HudQuad){ dst->x + hd_logos[l].x * kx, dst->y + hd_logos[l].shown_y * ky + down, hd_logos[l].w * kx, hd_logos[l].h * ky, 0, 0, 1, 1,
		                { b, b, b, 1 }, { b, b, b, 1 }, .texture = hd_logos[l].texture };
	}
}

/*
 * The data cubes' faces drawn anew (data/hd/pictures/face_NN.png, tools/hd_pictures.py: each over the store's
 * portrait, FACE_BOX, clear but for the portrait's window, cut to its shape): where the screen shows a face as the
 * store draws it (FACE_SHAPES centred on FACE_CENTRE: game_menu.c), its pixels give way to the window's colour and
 * the face is drawn over the portrait, as bright as the palette has faded its own colours.
 */
#define FACE_BOX_X 1
#define FACE_BOX_Y 1
#define FACE_BOX_W 145
#define FACE_BOX_H 170
#define FACE_CENTRE_X 77
#define FACE_CENTRE_Y 92
#define FACE_WINDOW_X 76  // a pixel of the window above every face (its colour, the window's)
#define FACE_WINDOW_Y 47
#define HD_FACES 32
#define HD_FACE_SAME 0.9f  // the share of the face's pixels the screen shows for the new one to show
static struct
{
	char path[1200];  // its picture ("": none)
	bool looked;
	BTBHGPUTexture *texture;  // (loaded as it first shows)
	bool loaded;
	bool made;
	Uint8 *pixels;  // the face as blit_sprite draws it (0: clear)
	int w, h;
} hd_faces[HD_FACES + 1];
#define HD_FACE_NONE HD_FACES  // (pictures/face_none.png: what the window shows for a cube without a face)
int hd_face = -1;  // the face drawn anew this frame (-1: none)
static float hd_face_brightness = 1;
// The portrait's frame drawn anew (data/hd/pictures/portrait_frame.png, tools/hd_pictures.py --frame-hd: over the
// whole portrait, clear in its window): where the screen shows the frame as the store draws it (OPTION_SHAPES 20 at
// FACE_BOX's corner), it is drawn over it, under the face.
#define FRAME_SPRITE 20
static struct
{
	char path[1200];
	bool looked, made, loaded;
	BTBHGPUTexture *texture;
	Uint8 *pixels;  // the frame in the portrait's box as blit_sprite draws it (0: clear)
} hd_frame;
bool hd_frame_shown = false;
static float hd_frame_brightness = 1;

// The frame's pixels in the portrait's box (false: not there, or no frame drawn anew).
static bool make_hd_frame(void)
{
	if (!hd_frame.looked)
	{
		hd_frame.looked = true;
		char dir[1024];
		const char *base = tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir));
		snprintf(hd_frame.path, sizeof(hd_frame.path), "%s/pictures/portrait_frame.png", base);
		if (!SDL_GetPathInfo(hd_frame.path, NULL))
			hd_frame.path[0] = '\0';
	}
	if (hd_frame.path[0] == '\0')
		return false;
	if (hd_frame.made)
		return hd_frame.pixels != NULL;
	if (!sprite_exists(OPTION_SHAPES, FRAME_SPRITE))
		return false;  // (not loaded yet: tried again)
	hd_frame.made = true;
	SDL_Surface *surface = SDL_CreateSurface(SCREEN_W, SCREEN_H, SDL_PIXELFORMAT_INDEX8);
	hd_frame.pixels = surface != NULL ? malloc((size_t)FACE_BOX_W * FACE_BOX_H) : NULL;
	if (hd_frame.pixels != NULL)
	{
		SDL_FillSurfaceRect(surface, NULL, 0);
		blit_sprite(surface, FACE_BOX_X, FACE_BOX_Y, OPTION_SHAPES, FRAME_SPRITE);
		for (int y = 0; y < FACE_BOX_H; ++y)
			memcpy(&hd_frame.pixels[y * FACE_BOX_W], (const Uint8 *)surface->pixels + (FACE_BOX_Y + y) * surface->pitch + FACE_BOX_X,
			       FACE_BOX_W);
	}
	SDL_DestroySurface(surface);
	return hd_frame.pixels != NULL;
}

// Whether the screen shows the frame; if so its brightness against the store's palette, its picture loaded.
static void find_hd_frame(const Uint8 *picture)
{
	hd_frame_shown = false;
	if (!make_hd_frame())
		return;
	int same = 0, own = 0;
	int uses[256] = { 0 };
	for (int y = 0; y < FACE_BOX_H; y += 2)
		for (int x = 0; x < FACE_BOX_W; ++x)
		{
			const Uint8 v = hd_frame.pixels[y * FACE_BOX_W + x];
			if (v == 0)
				continue;
			++own;
			++uses[v];
			same += picture[(FACE_BOX_Y + y) * SCREEN_W + FACE_BOX_X + x] == v;
		}
	if (own == 0 || same < own * HD_FACE_SAME)
		return;
	if (!hd_frame.loaded && window != NULL)
	{
		hd_frame.loaded = true;
		BTBHGPUTextureReport report;
		hd_frame.texture = btbh_gpu_window_texture_load_ex(window, hd_frame.path, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR,
		                                                   BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, &report);
		if (hd_frame.texture != NULL)
			printf("portrait frame drawn anew: %s\n", hd_frame.path);
	}
	if (hd_frame.texture == NULL)
		return;
	const SDL_Color *store = palettes[pcxpal[0]];
	float dark[256];
	int weight[256], n = 0;
	for (int i = 1; i < 256; ++i)
	{
		const int sum = store[i].r + store[i].g + store[i].b;
		if (uses[i] == 0 || sum < 60)
			continue;
		const Uint8 *c = (const Uint8 *)&rgb_palette[i];
		dark[n] = SDL_min((c[0] + c[1] + c[2]) / (float)sum, 1.0f);
		weight[n++] = uses[i];
	}
	hd_frame_brightness = weighted_median(dark, weight, n, 1.0f);
	hd_frame_shown = true;
}

// The face's pixels as blit_sprite draws them (false: not there, or no face drawn anew for it).
static bool make_hd_face(int i)
{
	if (!hd_faces[i].looked)
	{
		hd_faces[i].looked = true;
		char dir[1024];
		const char *base = tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir));
		snprintf(hd_faces[i].path, sizeof(hd_faces[i].path), "%s/pictures/face_%02d.png", base, i + 1);
		if (!SDL_GetPathInfo(hd_faces[i].path, NULL))
			hd_faces[i].path[0] = '\0';
	}
	if (hd_faces[i].path[0] == '\0')
		return false;
	if (hd_faces[i].made)
		return hd_faces[i].pixels != NULL;
	if (!sprite_exists(FACE_SHAPES, (unsigned int)i))
		return false;  // (not loaded yet: tried again)
	hd_faces[i].made = true;
	const Sprite *sp = sprite(FACE_SHAPES, (unsigned int)i);
	SDL_Surface *surface = SDL_CreateSurface(SCREEN_W, SCREEN_H, SDL_PIXELFORMAT_INDEX8);
	if (surface == NULL || sp->width > FACE_BOX_W || sp->height > FACE_BOX_H)
	{
		SDL_DestroySurface(surface);
		return false;
	}
	SDL_FillSurfaceRect(surface, NULL, 0);
	blit_sprite(surface, 0, 0, FACE_SHAPES, (unsigned int)i);
	const int w = sp->width, h = sp->height;
	hd_faces[i].pixels = malloc((size_t)w * h);
	if (hd_faces[i].pixels != NULL)
		for (int y = 0; y < h; ++y)
			memcpy(&hd_faces[i].pixels[y * w], (const Uint8 *)surface->pixels + y * surface->pitch, (size_t)w);
	hd_faces[i].w = w;
	hd_faces[i].h = h;
	SDL_DestroySurface(surface);
	return hd_faces[i].pixels != NULL;
}

void find_hd_face(const Uint8 *picture, Uint32 *rgba)
{
	find_hd_frame(picture);
	hd_face = -1;
	const int count = SDL_min((int)sprite_table[FACE_SHAPES].count, HD_FACES);
	for (int i = 0; i < count && hd_face < 0; ++i)
	{
		if (!make_hd_face(i))
			continue;
		const int w = hd_faces[i].w, h = hd_faces[i].h, x0 = FACE_CENTRE_X - w / 2, y0 = FACE_CENTRE_Y - h / 2;
		int same = 0, own = 0;
		for (int y = 0; y < h; y += 2)
			for (int x = 0; x < w; ++x)
				if (hd_faces[i].pixels[y * w + x] != 0)
				{
					++own;
					same += picture[(y0 + y) * SCREEN_W + x0 + x] == hd_faces[i].pixels[y * w + x];
				}
		if (own > 0 && same >= own * HD_FACE_SAME)
			hd_face = i;
	}
	// A data cube without a face (a message, a guide): the frame round an empty window; its picture there.
	if (hd_face < 0 && hd_frame_shown)
	{
		// (The window's glass has a few highlights of its own; a face covers most of it.)
		const Uint8 empty = picture[FACE_WINDOW_Y * SCREEN_W + FACE_WINDOW_X];
		int other = 0, all = 0;
		for (int y = FACE_CENTRE_Y - 40; y <= FACE_CENTRE_Y + 40; y += 2)
			for (int x = FACE_CENTRE_X - 30; x <= FACE_CENTRE_X + 30; ++x, ++all)
				other += picture[y * SCREEN_W + x] != empty;
		const bool clear = other * 8 < all;
		if (clear)
		{
			if (!hd_faces[HD_FACE_NONE].looked)
			{
				hd_faces[HD_FACE_NONE].looked = true;
				char dir[1024];
				const char *base = tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir));
				snprintf(hd_faces[HD_FACE_NONE].path, sizeof(hd_faces[0].path), "%s/pictures/face_none.png", base);
				if (!SDL_GetPathInfo(hd_faces[HD_FACE_NONE].path, NULL))
					hd_faces[HD_FACE_NONE].path[0] = '\0';
			}
			if (hd_faces[HD_FACE_NONE].path[0] != '\0')
				hd_face = HD_FACE_NONE;
		}
	}
	if (hd_face >= 0 && !hd_faces[hd_face].loaded && window != NULL)
	{
		hd_faces[hd_face].loaded = true;
		BTBHGPUTextureReport report;
		hd_faces[hd_face].texture = btbh_gpu_window_texture_load_ex(window, hd_faces[hd_face].path, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR,
		                                                            BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, &report);
		if (hd_faces[hd_face].texture != NULL)
			printf("face drawn anew: %s\n", hd_faces[hd_face].path);
	}
	if (hd_face < 0 || hd_faces[hd_face].texture == NULL)
	{
		hd_face = -1;
		return;
	}
	if (hd_face == HD_FACE_NONE)
	{
		hd_face_brightness = hd_frame_brightness;  // (in the store's palette, as the frame)
		return;
	}
	const int w = hd_faces[hd_face].w, h = hd_faces[hd_face].h, x0 = FACE_CENTRE_X - w / 2, y0 = FACE_CENTRE_Y - h / 2;
	// (Its palette's fade, as a picture's: the median over its colours, weighed by their pixels.)
	const SDL_Color *own = palettes[hd_face < (int)COUNTOF(facepal) ? facepal[hd_face] : 0];
	int uses[256] = { 0 };
	for (int i = 0; i < w * h; ++i)
		++uses[hd_faces[hd_face].pixels[i]];
	float dark[256];
	int weight[256], n = 0;
	for (int i = 1; i < 256; ++i)
	{
		const int sum = own[i].r + own[i].g + own[i].b;
		if (uses[i] == 0 || sum < 60)
			continue;
		const Uint8 *c = (const Uint8 *)&rgb_palette[i];
		dark[n] = SDL_min((c[0] + c[1] + c[2]) / (float)sum, 1.0f);
		weight[n++] = uses[i];
	}
	hd_face_brightness = weighted_median(dark, weight, n, 1.0f);
	const Uint32 window_colour = rgba[FACE_WINDOW_Y * SCREEN_W + FACE_WINDOW_X];
	for (int y = 0; y < h; ++y)
		for (int x = 0; x < w; ++x)
			rgba[(y0 + y) * SCREEN_W + x0 + x] = window_colour;
}

// The face found drawn anew over the portrait, in the part of the screen (sx, sy, sw, sh) drawn at x, y, w, h.
void add_hd_face(float sx, float sy, float sw, float sh, float x, float y, float w, float h, float alpha)
{
	if (sw <= 0 || sh <= 0)
		return;
	const float kx = w / sw, ky = h / sh;
	const float bx = x + (FACE_BOX_X - sx) * kx, by = y + (FACE_BOX_Y - sy) * ky, bw = FACE_BOX_W * kx, bh = FACE_BOX_H * ky;
	// (The frame first, the face in its window over it.)
	if (hd_frame_shown)
	{
		HudQuad *q = hud_quad_add();
		if (q == NULL)
			return;
		const float b = hd_frame_brightness;
		*q = (HudQuad){ bx, by, bw, bh, 0, 0, 1, 1, { b, b, b, alpha }, { b, b, b, alpha }, .texture = hd_frame.texture };
	}
	if (hd_face < 0)
		return;
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	const float b = hd_face_brightness;
	*q = (HudQuad){ bx, by, bw, bh, 0, 0, 1, 1, { b, b, b, alpha }, { b, b, b, alpha }, .texture = hd_faces[hd_face].texture };
}

void rgpu_ui_picture(float sx, float sy, float sw, float sh, float x, float y, float w, float h, float alpha)
{
	if (sw <= 0 || sh <= 0)
		return;
	if (hd_picture != 0)
		add_hd_picture(sx, sy, sw, sh, x, y, w, h, alpha);
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	*q = (HudQuad){ x, y, w, h, sx / SCREEN_W, sy / SCREEN_H, (sx + sw) / SCREEN_W, (sy + sh) / SCREEN_H, { 1, 1, 1, alpha }, { 1, 1, 1, alpha },
	                .texture = screen_texture, .picture = true };
	picture_magnification = SDL_max(picture_magnification, h * text_density / sh);
	// (A face drawn anew over the store's portrait, when the part holds it.)
	if (sx <= FACE_BOX_X && sy <= FACE_BOX_Y && sx + sw >= FACE_BOX_X + FACE_BOX_W && sy + sh >= FACE_BOX_Y + FACE_BOX_H)
		add_hd_face(sx, sy, sw, sh, x, y, w, h, alpha);
}

