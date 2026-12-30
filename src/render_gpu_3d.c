/*
 * Tyrian3D: the 3D view (rgpu_present_3d and its kin): matrices, the camera, layer alignment, the
 * layers' atlas and colours, the HUD and the texts over the view, the models' batches and the
 * volumetric sprites. Part of the renderer, see render_gpu_internal.h.
 */
#include "render_gpu_internal.h"

/* --- 3D ------------------------------------------------------------------------------------ */

// Stand-ins for a painting that has no model yet (L3D_STANDIN_PLACEHOLDER): the enemy's own model, this
// much of its height and this bright.
#define STANDIN_SLUMP 0.45f
#define STANDIN_SHADE 0.35f

// What an up-facing surface shows of its albedo in the models' light (tools/blender/tyrkit.py
// calibrates materials with the same value).
#define MODEL_UP_FACING_LIGHT 1.16f

Mat4 mat4_identity(void)
{
	Mat4 r = { { 0 } };
	r.m[0] = r.m[5] = r.m[10] = r.m[15] = 1;
	return r;
}

Mat4 mat4_translation(float x, float y, float z)
{
	Mat4 r = mat4_identity();
	r.m[12] = x;
	r.m[13] = y;
	r.m[14] = z;
	return r;
}

Mat4 mat4_scaling(float s)
{
	Mat4 r = mat4_identity();
	r.m[0] = r.m[5] = r.m[10] = s;
	return r;
}

// Right-handed rotations about the X, Y and Z axes (degrees).
Mat4 mat4_rotation(int axis, float degrees)
{
	const float a = degrees * (float)M_PI / 180.0f, c = cosf(a), s = sinf(a);
	Mat4 r = mat4_identity();
	const int i = (axis + 1) % 3, j = (axis + 2) % 3;
	r.m[i * 4 + i] = c;
	r.m[i * 4 + j] = s;
	r.m[j * 4 + i] = -s;
	r.m[j * 4 + j] = c;
	return r;
}

Mat4 mat4_mul(const Mat4 *a, const Mat4 *b);

Mat4 mat4_chain(int count, const Mat4 *matrices)
{
	Mat4 r = matrices[0];
	for (int i = 1; i < count; ++i)
		r = mat4_mul(&r, &matrices[i]);
	return r;
}

Mat4 mat4_mul(const Mat4 *a, const Mat4 *b)
{
	Mat4 r;
	for (int c = 0; c < 4; ++c)
		for (int row = 0; row < 4; ++row)
		{
			float sum = 0;
			for (int k = 0; k < 4; ++k)
				sum += a->m[k * 4 + row] * b->m[c * 4 + k];
			r.m[c * 4 + row] = sum;
		}
	return r;
}

// The view ray's slopes (along the camera's right and up) through a window position in NDC.
void ndc_slopes(const Camera3D *camera, const float ndc[2], float slope[2])
{
	if (camera->sideways)
	{
		// Window x = ndc_scale[0] * view y + ndc_offset[0]; window y = -ndc_scale[1] * view x + ...
		slope[0] = (camera->ndc_offset[1] - ndc[1]) / camera->ndc_scale[1] * camera->tan_half[0];
		slope[1] = (ndc[0] - camera->ndc_offset[0]) / camera->ndc_scale[0] * camera->tan_half[1];
		return;
	}
	for (int i = 0; i < 2; ++i)
		slope[i] = (ndc[i] - camera->ndc_offset[i]) / camera->ndc_scale[i] * camera->tan_half[i];
}

/*
 * World space: X = game x, Y = height above the ground, Z = game y (towards the bottom of the
 * screen). The camera looks towards -Z and down by the tilt angle (rolled half round upside down: fit_camera).
 *
 * The camera is fitted so that the playfield's bottom edge, at the player's height, spans the
 * playfield viewport exactly; the perspective then reveals extra world towards the top.
 * The projection is shifted so that the fitted view lands on the playfield's rectangle within
 * the window, letting the scene continue under the HUD and into any letterbox area.
 */
// Seen from behind the ship (l3d_chase, event 205): the camera's tilt from straight down, how far behind the
// playfield's bottom edge the window's bottom shows the ground (the ship whole at the bottom of where it goes), and
// how far up the level the background maps are drawn then (it looks far ahead).
#define CHASE_TILT 64.0f
#define CHASE_BEHIND 32.0f

// upside_down shows the playfield top for bottom, as the game flips it on upside-down levels: the view rolled half round
// about where it looks, so its picture is the usual one upside down, the ship near at the top, what comes far off at
// the bottom, and left and right are turned too (the controls with them: controls_move). (Mirrored top for bottom,
// the view looked up through the ground and everything was lit from behind; turned half round, seen from beyond the
// playfield's top looking down it the other way, what came was near and big at the bottom, the ship far and small at
// the top, and the planets, their poles up the usual view, showed a pole.) sideways turns it clockwise into the
// rectangle (which is then as tall as the playfield is wide), so the level scrolls from left to right.
Camera3D fit_camera(float reference_height, float viewport_aspect, const float ndc_rect[4], bool upside_down,
                           bool sideways, bool chase)
{
	// (Seen from the side, from straight above: the level scrolls across the window evenly, its craft seen from
	// above as in the other levels; tilted, the window's right ran off far away and the craft lay in profile. From
	// behind the ship, low: CHASE_TILT.)
	const float tilt = sideways ? 0.0f : chase ? CHASE_TILT : rgpu_camera.tilt_degrees;
	const float theta = tilt * (float)M_PI / 180.0f;
	const float t = tanf(rgpu_camera.fov_degrees * (float)M_PI / 360.0f);
	const float c = cosf(theta), s = sinf(theta);

	const bool turned = upside_down && !sideways;
	const float forward[3] = { 0, -c, -s };
	const float up[3] = { 0, s, -c };

	// Camera-space depth and height of the bottom edge's centre (the playfield's: wide or the
	// original's, l3d_field_x/w).
	const float half_width = l3d_field_w() / 2.0f;
	const float depth = half_width / (t * viewport_aspect);
	const float height = -t * depth;

	const float bottom[3] = { l3d_field_x() + half_width, reference_height,
	                          chase ? L3D_PLAYFIELD_H + CHASE_BEHIND
	                          : L3D_PLAYFIELD_H + (sideways ? l3d_side_shift : 0.0f) };  // (from the side: a boss mid-window)
	Camera3D camera;
	for (int i = 0; i < 3; ++i)
		camera.position[i] = bottom[i] - (height * up[i] + depth * forward[i]);
	// (Rolled, the bottom edge spans the rectangle's top.)
	const float roll = turned ? -1.0f : 1.0f;
	const float right[3] = { roll, 0, 0 };
	for (int i = 0; i < 3; ++i)
		camera.up[i] = roll * up[i];
	memcpy(camera.right, right, sizeof(right));

	Mat4 view = { { 0 } };
	for (int i = 0; i < 3; ++i)
	{
		view.m[i * 4 + 0] = right[i];
		view.m[i * 4 + 1] = camera.up[i];
		view.m[i * 4 + 2] = forward[i];
	}
	float dot_r = 0, dot_u = 0, dot_f = 0;
	for (int i = 0; i < 3; ++i)
	{
		dot_r += right[i] * camera.position[i];
		dot_u += camera.up[i] * camera.position[i];
		dot_f += forward[i] * camera.position[i];
	}
	view.m[12] = -dot_r;
	view.m[13] = -dot_u;
	view.m[14] = -dot_f;
	view.m[15] = 1;

	const float near_plane = 1.0f, far_plane = 10000.0f;
	Mat4 projection = { { 0 } };
	projection.m[0] = 1.0f / (t * viewport_aspect);
	projection.m[5] = 1.0f / t;
	projection.m[10] = far_plane / (far_plane - near_plane);
	projection.m[11] = 1.0f;
	projection.m[14] = -near_plane * far_plane / (far_plane - near_plane);

	// Map NDC [-1, 1] onto the playfield's rectangle within the window:
	// x' = sx * x + ox * w (the clip-space w is multiplied by column 3).
	const float sx = (ndc_rect[2] - ndc_rect[0]) / 2, ox = (ndc_rect[0] + ndc_rect[2]) / 2;
	const float sy = (ndc_rect[3] - ndc_rect[1]) / 2, oy = (ndc_rect[1] + ndc_rect[3]) / 2;
	Mat4 post = { { 0 } };
	if (sideways)
	{
		post.m[4] = sx;   // window x from the view's y
		post.m[1] = -sy;  // window y from the view's x
	}
	else
	{
		post.m[0] = sx;
		post.m[5] = sy;
	}
	post.m[10] = 1;
	post.m[12] = ox;
	post.m[13] = oy;
	post.m[15] = 1;

	Mat4 projected = mat4_mul(&projection, &view);
	camera.view_projection = mat4_mul(&post, &projected);

	memcpy(camera.forward, forward, sizeof(forward));
	camera.ndc_scale[0] = sx;
	camera.ndc_scale[1] = sy;
	camera.ndc_offset[0] = ox;
	camera.ndc_offset[1] = oy;
	camera.tan_half[0] = t * viewport_aspect;
	camera.tan_half[1] = t;
	camera.sideways = sideways;
	return camera;
}

/*
 * What the game plays in is its playfield only (264 x 184, and l3d_field_ahead above it: shots,
 * hits, enemies are there); the view shows the world around it too. Around the playfield as the
 * window shows it (its corners on the player's plane, the same on every layer as the layers are
 * aligned), the view is darkened, a soft edge first, so what can be played is what is bright:
 * what is outside it (enemies coming, leaving) shows dimmed. Black quads put first among the
 * HUD's, under its gauges and texts; not over the classic panel (clip_x, the panel's left edge).
 */
#define OUTSIDE_SHADE 0.5f    // opacity of the black outside the playfield
#define OUTSIDE_EDGE 0.15f    // the soft edge's width, of the window's height (wide: with 0.65 over 0.022 of it,
                              // uniform ground (sea, ice, snow) read as a lit table top over a dark void)

static int shade_quads(HudQuad *out, int max, float (*pts)[3], int n, float clip_x)
{
	// Clipped to x <= clip_x (Sutherland-Hodgman, opacity along), then a fan of triangles.
	float clipped[8][3];
	int m = 0;
	for (int i = 0; i < n && m < 7; ++i)
	{
		const float *a = pts[i], *b = pts[(i + 1) % n];
		const bool ina = a[0] <= clip_x, inb = b[0] <= clip_x;
		if (ina)
			memcpy(clipped[m++], a, sizeof(clipped[0]));
		if (ina != inb && m < 8)
		{
			const float t = (clip_x - a[0]) / (b[0] - a[0]);
			for (int k = 0; k < 3; ++k)
				clipped[m][k] = a[k] + (b[k] - a[k]) * t;
			++m;
		}
	}
	int count = 0;
	for (int i = 1; i + 1 < m && count < max; ++i)
	{
		const float *v[4] = { clipped[0], clipped[i], clipped[i + 1], clipped[i + 1] };
		HudQuad *q = &out[count++];
		*q = (HudQuad){ .poly = true };
		for (int k = 0; k < 4; ++k)
		{
			q->px[k] = v[k][0];
			q->py[k] = v[k][1];
			q->pa[k] = v[k][2];
		}
	}
	return count;
}

void add_outside_shade(const Camera3D *camera, float reference, float clip_x, float window_w, float window_h)
{
	const float top = (float)-l3d_field_ahead, x0 = (float)l3d_field_x(), x1 = (float)(l3d_field_x() + l3d_field_w());
	const float bottom = (float)(L3D_PLAYFIELD_H + l3d_field_behind());
	const float game[4][2] = { { x0, top }, { x1, top }, { x1, bottom }, { x0, bottom } };
	float p[4][2], centre[2] = { 0, 0 };
	for (int i = 0; i < 4; ++i)
	{
		const float *m = camera->view_projection.m;
		const float v[4] = { game[i][0], reference, game[i][1], 1 };
		float clip[4];
		for (int r = 0; r < 4; ++r)
			clip[r] = m[r] * v[0] + m[4 + r] * v[1] + m[8 + r] * v[2] + m[12 + r] * v[3];
		if (clip[3] <= 1e-6f)
			return;
		p[i][0] = (clip[0] / clip[3] + 1) / 2 * window_w;
		p[i][1] = (1 - clip[1] / clip[3]) / 2 * window_h;
		centre[0] += p[i][0] / 4;
		centre[1] += p[i][1] / 4;
	}
	// Each edge's outward normal.
	float normal[4][2];
	for (int i = 0; i < 4; ++i)
	{
		const float *a = p[i], *b = p[(i + 1) % 4];
		float nx = b[1] - a[1], ny = a[0] - b[0];
		const float len = SDL_max(sqrtf(nx * nx + ny * ny), 1e-3f);
		nx /= len, ny /= len;
		if ((a[0] - centre[0]) * nx + (a[1] - centre[1]) * ny < 0)
			nx = -nx, ny = -ny;
		normal[i][0] = nx;
		normal[i][1] = ny;
	}
	const float soft = OUTSIDE_EDGE * window_h, far = 4.0f * (window_w + window_h), a = OUTSIDE_SHADE;
	HudQuad made[64];
	int count = 0;
	for (int i = 0; i < 4; ++i)
	{
		const float *pa = p[i], *pb = p[(i + 1) % 4], *n = normal[i], *np = normal[(i + 3) % 4];
		float band[4][3] = { { pa[0], pa[1], 0 }, { pb[0], pb[1], 0 },
		                     { pb[0] + soft * n[0], pb[1] + soft * n[1], a }, { pa[0] + soft * n[0], pa[1] + soft * n[1], a } };
		float solid[4][3] = { { band[3][0], band[3][1], a }, { band[2][0], band[2][1], a },
		                      { pb[0] + far * n[0], pb[1] + far * n[1], a }, { pa[0] + far * n[0], pa[1] + far * n[1], a } };
		// The corner at pa, between the edge before's extrusion and this one's.
		float corner_soft[3][3] = { { pa[0], pa[1], 0 }, { pa[0] + soft * np[0], pa[1] + soft * np[1], a },
		                            { pa[0] + soft * n[0], pa[1] + soft * n[1], a } };
		float corner[4][3] = { { pa[0] + soft * np[0], pa[1] + soft * np[1], a }, { pa[0] + far * np[0], pa[1] + far * np[1], a },
		                       { pa[0] + far * n[0], pa[1] + far * n[1], a }, { pa[0] + soft * n[0], pa[1] + soft * n[1], a } };
		count += shade_quads(made + count, (int)COUNTOF(made) - count, band, 4, clip_x);
		count += shade_quads(made + count, (int)COUNTOF(made) - count, solid, 4, clip_x);
		count += shade_quads(made + count, (int)COUNTOF(made) - count, corner_soft, 3, clip_x);
		count += shade_quads(made + count, (int)COUNTOF(made) - count, corner, 4, clip_x);
	}
	if (count <= 0 || !hud_quads_room(count))
		return;
	memmove(hud_quads + count, hud_quads, sizeof(hud_quads[0]) * (size_t)hud_quad_count);
	memcpy(hud_quads, made, sizeof(made[0]) * (size_t)count);
	hud_quad_count += count;
	if (hud_under > 0)
		hud_under += count;  // (with the HUD's, under a menu)
}

ShownView shown_view;

Alignment align;

void set_alignment(const Camera3D *camera, float reference_height)
{
	static int parallax = -1;
	if (parallax < 0)
		parallax = SDL_getenv("TYR3D_LAYER_PARALLAX") != NULL && SDL_atoi(SDL_getenv("TYR3D_LAYER_PARALLAX")) != 0;
	align.on = !parallax;
	align.cx = camera->position[0];
	align.cy = camera->position[1];
	align.cz = camera->position[2];
	align.reference = reference_height;
}

// How much larger the plane at the given height is drawn.
float align_scale(float height)
{
	return align.on ? (align.cy - height) / (align.cy - align.reference) : 1.0f;
}

// The transform of something standing on the plane at its translation's height, aligned.
Mat4 aligned(const Mat4 *transform)
{
	const float height = transform->m[13];
	const float k = align_scale(height);
	if (k == 1.0f)
		return *transform;
	Mat4 a = mat4_identity();
	a.m[0] = a.m[5] = a.m[10] = k;
	a.m[12] = align.cx * (1 - k);
	a.m[13] = height * (1 - k);
	a.m[14] = align.cz * (1 - k);
	return mat4_mul(&a, transform);
}

// How an object leans (ObjectLean), applied to it as placed in the world (aligned): turned about its pivot
// so that its base lies along the ground's slope (its yaw stays), then each point moved along the camera's
// ray through the pivot by as much as the lean raised it, so that it is seen where the game draws it, as
// alignment keeps what stands higher (to first order; what stands up from it leans with it).
static Mat4 lean_matrix(float sx, float sz, float x, float y, float height)
{
	const float k = align_scale(height);
	const float px = align.cx + (x - align.cx) * k, py = height, pz = align.cz + (y - align.cz) * k;
	const float length = sqrtf(sx * sx + 1 + sz * sz);
	const float nx = -sx / length, ny = 1 / length, nz = -sz / length;  // (the ground's normal)
	const float f = 1 / (1 + ny);
	// The turn taking up to the normal, about the axis across both (column-major: m[column * 4 + row]).
	Mat4 r = mat4_identity();
	r.m[0] = ny + f * nz * nz;
	r.m[1] = -nx;
	r.m[2] = -f * nx * nz;
	r.m[4] = nx;
	r.m[5] = ny;
	r.m[6] = nz;
	r.m[8] = -f * nx * nz;
	r.m[9] = -nz;
	r.m[10] = ny + f * nx * nx;
	r.m[12] = px - (r.m[0] * px + r.m[4] * py + r.m[8] * pz);
	r.m[13] = py - (r.m[1] * px + r.m[5] * py + r.m[9] * pz);
	r.m[14] = pz - (r.m[2] * px + r.m[6] * py + r.m[10] * pz);
	// Raised by sx (x - px) + sz (z - pz): that much along the ray towards the camera.
	const float d = SDL_max(align.cy - py, 1.0f);
	const float dx = align.on ? -(px - align.cx) / d : 0.0f, dz = align.on ? -(pz - align.cz) / d : 0.0f;
	Mat4 c = mat4_identity();
	c.m[0] = 1 + dx * sx;
	c.m[8] = dx * sz;
	c.m[12] = -dx * (sx * px + sz * pz);
	c.m[2] = dz * sx;
	c.m[10] = 1 + dz * sz;
	c.m[14] = -dz * (sx * px + sz * pz);
	return mat4_mul(&c, &r);
}

// The part of the horizontal plane at the given height that the window shows, in world
// coordinates, as far as the given z.
void plane_footprint_world(const Camera3D *camera, float height, float far_z, float rect[4])
{
	rect[0] = rect[1] = INFINITY;
	rect[2] = rect[3] = -INFINITY;
	for (int corner = 0; corner < 4; ++corner)
	{
		const float ndc[2] = { (corner & 1) ? 1.0f : -1.0f, (corner & 2) ? 1.0f : -1.0f };
		float slope[2], ray[3];
		ndc_slopes(camera, ndc, slope);
		for (int i = 0; i < 3; ++i)
			ray[i] = camera->forward[i] + camera->right[i] * slope[0] + camera->up[i] * slope[1];

		// Where the ray meets the plane; rays that miss it reach the furthest drawn row.
		float s;
		if (ray[1] < -1e-6f)
			s = (height - camera->position[1]) / ray[1];
		else if (ray[2] < -1e-6f)
			s = (far_z - camera->position[2]) / ray[2];
		else
			continue;
		const float x = camera->position[0] + ray[0] * s;
		const float z = SDL_max(camera->position[2] + ray[2] * s, far_z);
		rect[0] = SDL_min(rect[0], x);
		rect[1] = SDL_min(rect[1], z);
		rect[2] = SDL_max(rect[2], x);
		rect[3] = SDL_max(rect[3], z);
	}
}

// How steeply the window's slantest ray comes down: the sine of its angle with the ground (at least 0.2). What stands
// up off a plane shows up to its height over this beyond where the plane leaves the window.
float plane_grazing(const Camera3D *camera)
{
	float least = 1.0f;
	for (int corner = 0; corner < 4; ++corner)
	{
		const float ndc[2] = { (corner & 1) ? 1.0f : -1.0f, (corner & 2) ? 1.0f : -1.0f };
		float slope[2], ray[3];
		ndc_slopes(camera, ndc, slope);
		for (int i = 0; i < 3; ++i)
			ray[i] = camera->forward[i] + camera->right[i] * slope[0] + camera->up[i] * slope[1];
		least = SDL_min(least, -ray[1] / sqrtf(ray[0] * ray[0] + ray[1] * ray[1] + ray[2] * ray[2]));
	}
	return SDL_max(least, 0.2f);
}

// The part of the horizontal plane at the given height that the window shows (the playfield
// and everything around it), as a rectangle {x0, z0, x1, z1} in game screen coordinates.
void plane_footprint(const Camera3D *camera, float height, float rect[4])
{
	const float k = align_scale(height);
	plane_footprint_world(camera, height, align.cz + (-BACKGROUND_AHEAD - align.cz) * k, rect);
	if (k == 1.0f || rect[0] > rect[2])
		return;
	rect[0] = align.cx + (rect[0] - align.cx) / k;
	rect[2] = align.cx + (rect[2] - align.cx) / k;
	rect[1] = align.cz + (rect[1] - align.cz) / k;
	rect[3] = align.cz + (rect[3] - align.cz) / k;
}

// Palette colours with JE_filterScreen's hue and brightness (-99: none) applied as a palette-index remap,
// from the given palette (rgb_palette's packing).
void filter_colors(int hue, int brightness, const Uint32 palette[256], Uint32 colors[256])
{
	Uint8 remap[256];
	for (int i = 0; i < 256; ++i)
	{
		int index = i;
		if (hue != -99)
			index = (hue << 4) | (index & 0x0f);
		if (brightness != -99)
		{
			const int value = (index & 0x0f) + brightness;
			index = (index & 0xf0) | (value < 0 || value >= 0x1f ? 0 : (value >= 0x0f ? 0x0f : value));
		}
		remap[i] = (Uint8)index;
	}

	for (int i = 0; i < 256; ++i)
		colors[i] = palette[remap[i]];
}

// The palette as the frame shows it (the level's filters), from the given palette.
static void frame_colors_of(const L3DFrame *frame, const Uint32 palette[256], Uint32 colors[256])
{
	filter_colors(frame->filter_hue, frame->filter_brightness, palette, colors);
}

// The colours' brightness against others', in linear light.
double linear_ratio(const Uint32 colors[256], const Uint32 against[256])
{
	double now = 0, full = 0;
	for (int i = 1; i < 256; ++i)
	{
		const Uint8 *a = (const Uint8 *)&colors[i], *b = (const Uint8 *)&against[i];
		for (int k = 0; k < 3; ++k)
		{
			now += srgb_to_linear(a[k]);
			full += srgb_to_linear(b[k]);
		}
	}
	return full > 0 ? now / full : 1.0;
}

void frame_colors(const L3DFrame *frame, Uint32 colors[256])
{
	frame_colors_of(frame, rgb_palette, colors);
}

/*
 * During a palette fade (palette_fading) the map's tiles, terrain and clouds keep the colours of
 * the palette at full brightness and are dimmed by tile_fade instead: colouring them anew at every
 * step of the fade takes long with HD tiles. The game steps every colour by a share of its
 * distance, so the palette is (nearly) a uniform part of the full one.
 */
float tile_fade = 1.0f;  // (declared above, for set_glints)
/*
 * And under the game's brightness filter (the Flare special's flicker, stepping every tick; a level coming up from
 * dark) the tiles, terrain and plants keep the frame's colours without it and are dimmed by tile_filter_dim instead
 * (brightened: tile_filter_light): coloured anew at every step, they showed at their own size all through it (the user: the
 * Flare shows the old textures).
 */
float tile_filter_dim = 1.0f;
float tile_filter_light = 0.0f;  // and what a brightening one adds to them, in linear light (BRAINIAC's white flashes)

bool uniform_fade(float *fade)
{
	if (!palette_fading)
		return false;
	double now = 0, full = 0;
	for (int i = 0; i < 256; ++i)
	{
		const Uint8 *a = (const Uint8 *)&rgb_palette[i], *b = (const Uint8 *)&palette_fade_full[i];
		now += a[0] + a[1] + a[2];
		full += b[0] + b[1] + b[2];
	}
	if (full <= 0)
		return false;
	const float f = (float)(now / full);
	if (f > 1.02f)
		return false;
	for (int i = 0; i < 256; ++i)
	{
		const Uint8 *a = (const Uint8 *)&rgb_palette[i], *b = (const Uint8 *)&palette_fade_full[i];
		for (int k = 0; k < 3; ++k)
			if (fabsf(a[k] - f * b[k]) > 12.0f)
				return false;  // (a fade between two palettes)
	}
	*fade = SDL_min(f, 1.0f);
	return true;
}

// The clouds by the game's darkening filter too (their colours are the full palette's).
void dim_by_filter(BTBHGPUSceneGeometryBatch *b)
{
	if (filter_dim >= 1.0f)
		return;
	const Uint8 k = (Uint8)lroundf(255.0f * SDL_clamp(filter_dim, 0.0f, 1.0f));
	b->albedo_red = (Uint8)(b->albedo_red * k / 255);
	b->albedo_green = (Uint8)(b->albedo_green * k / 255);
	b->albedo_blue = (Uint8)(b->albedo_blue * k / 255);
}

void dim_by_fade(BTBHGPUSceneGeometryBatch *b)
{
	if (tile_fade >= 1.0f)
		return;
	// (the factor applies to linear colour; the palette's are sRGB)
	const Uint8 k = (Uint8)lroundf(255.0f * powf(SDL_max(tile_fade, 0.0f), 2.2f));
	b->albedo_red = (Uint8)(b->albedo_red * k / 255);
	b->albedo_green = (Uint8)(b->albedo_green * k / 255);
	b->albedo_blue = (Uint8)(b->albedo_blue * k / 255);
}

// The map's tiles, terrain and plants: by the palette's fade and the brightness filter (tile_filter_dim).
void dim_tiles(BTBHGPUSceneGeometryBatch *b)
{
	dim_by_fade(b);
	if (tile_filter_light > 0.0f && b->emission_texture == NULL)
	{
		const Uint8 light = (Uint8)lroundf(255.0f * SDL_min(tile_filter_light, 1.0f));
		b->emission_red = SDL_max(b->emission_red, light);
		b->emission_green = SDL_max(b->emission_green, light);
		b->emission_blue = SDL_max(b->emission_blue, light);
		b->emission_alpha = 255;
		b->emission_energy = SDL_max(b->emission_energy, 1.0f);
	}
	if (tile_filter_dim >= 1.0f)
		return;
	const Uint8 k = (Uint8)lroundf(255.0f * SDL_max(tile_filter_dim, 0.0f));
	b->albedo_red = (Uint8)(b->albedo_red * k / 255);
	b->albedo_green = (Uint8)(b->albedo_green * k / 255);
	b->albedo_blue = (Uint8)(b->albedo_blue * k / 255);
}

// A background drawn as its tiles while they have HD versions (b3d_hd_scale): the tiles show it all,
// in the playfield too, rather than the game's picture of it at its own size covering them there.
// Not one the game's filters changed after it was drawn: the waver of lava, water and ice
// (effect_count) and the screen's darkening (modified) are only in its picture. (The game's plain
// blur, blur_filter, doesn't count: the tiles show those backgrounds sharp, as the terrain does
// the ground.)
static bool hd_tile_background(const L3DFrame *frame, const L3DBackground *background, bool composed)
{
	return b3d_hd_scale() > 1 && !composed && background->effect_count == 0 &&
	       !frame->layers[background->layer].modified;
}

// Converts the layers to colour, one atlas slot each. Layers drawn over background map tiles
// (native) keep only the playfield, where the game drew them; the tiles show everything else (and
// all of it for backgrounds whose HD tiles show, hd_tile_background).
const B3DTerrain *frame_terrains[B3D_SETS + 1];
const L3DBackground *lift_ground = NULL;  // this frame's ground when it is terrain (present_3d)
const B3DTerrain *lift_terrain = NULL;    // and its terrain
float object_lifts[L3D_MAX_OBJECTS];  // how high the frame's objects stand on the ground (compute_object_lifts)
float object_bases[L3D_MAX_OBJECTS];  // and the heights their layers put them at (layer_base)
float object_squash[L3D_MAX_OBJECTS];  // how much of its own height each has (slot_lifts; 1 all)
ObjectLean object_leans[L3D_MAX_OBJECTS];
float object_shown[L3D_MAX_OBJECTS];  // how much of each is shown: 0 hidden in a solid (hide_in_solids), 1 all
bool object_covered[L3D_MAX_OBJECTS];  // whether it is partly under a solid: its shadow would lie on the rock over it

// A piece standing `offset` higher than its object's plane at the translation height `height` is that
// piece placed on the plane and moved along the camera's rays (scaled about the camera by this), so its
// object's lean turns it with the others before: they still meet on screen (lean_matrix keeps rays only
// about its pivot).
static float lean_offset_scale(float height, float offset)
{
	return align.on ? (align.cy - height) / SDL_max(align.cy - (height - offset), 1.0f) : 1.0f;
}

// How much its lean raises what leans at the world point p (its base there, over its pivot's height), for
// an object at the translation height `height`.
float lean_rise(const ObjectLean *lean, float height, const float p[3])
{
	const float k = align_scale(lean->height), m = lean_offset_scale(height, lean->offset);
	const float x = align.cx + (p[0] - align.cx) / m, z = align.cz + (p[2] - align.cz) / m;
	return m * (lean->sx * (x - (align.cx + (lean->x - align.cx) * k)) + lean->sz * (z - (align.cz + (lean->y - align.cz) * k)));
}

// An object's instance as placed at game coordinates on its plane (aligned), leaning as the frame's ground
// has it.
static Mat4 object_world(int o, const Mat4 *transform)
{
	Mat4 world = aligned(transform);
	const ObjectLean *lean = &object_leans[o];
	if (lean->sx != 0 || lean->sz != 0)
	{
		Mat4 turn = lean_matrix(lean->sx, lean->sz, lean->x, lean->y, lean->height);
		const float m = lean_offset_scale(transform->m[13], lean->offset);
		if (m != 1.0f)
		{
			// (turned as placed on its object's plane: scaled back to it about the camera, turned, scaled up)
			Mat4 down = mat4_identity(), up = mat4_identity();
			down.m[0] = down.m[5] = down.m[10] = 1 / m;
			up.m[0] = up.m[5] = up.m[10] = m;
			for (int a = 0; a < 3; ++a)
			{
				const float c = a == 0 ? align.cx : a == 1 ? align.cy : align.cz;
				down.m[12 + a] = c * (1 - 1 / m);
				up.m[12 + a] = c * (1 - m);
			}
			const Mat4 chain[] = { up, turn, down };
			turn = mat4_chain((int)COUNTOF(chain), chain);
		}
		world = mat4_mul(&turn, &world);
	}
	return world;
}

// The ground is terrain over the game's stars with no holes for them to show through (its map has
// no black space: MINERS): they don't show at all.
bool stars_covered(void)
{
	return frame_terrains[1] != NULL && frame_terrains[1]->holes && frame_terrains[1]->hole_count == 0;
}

// A background the game runs only its ice filter over (ICE EXIT's ice and floating crystals): its tiles in the
// filter's colours (composed, or remapped: b3d_tile_remap) show in the playfield as round it. Its capture there also
// has the filter's blur with the frame before, which left the crystals in the playfield's rectangle dark and smeared
// against their clean tiles round it, the classic HUD's score smeared into them.
static bool iced_background(const L3DBackground *background)
{
	if (background->effect_count == 0)
		return false;
	for (int e = 0; e < background->effect_count; ++e)
		if (background->effects[e] != L3D_EFFECT_ICE)
			return false;
	return true;
}

// Whether none of the background's capture is drawn, the background being shown otherwise: as water, relief,
// terrain, HD tiles or composed under the ice filter (build_layer_atlas; composed: b3d_composed_backgrounds's for it).
bool capture_hidden(const L3DFrame *frame, const L3DBackground *background, bool composed, bool relief)
{
	return water_overlay(background) || (relief && background->set == 1) || terrain_background(frame, background) ||
	       (b3d_terrain_ground && background->blend && !cloud_background(background, composed)) ||
	       hd_tile_background(frame, background, composed) || iced_background(background) ||
	       // (nothing but the game's stars, darkened by its filter: add_star_batch draws them all)
	       (background->effect_count > 0 && !composed && frame->space && b3d_map_empty(background->set));
}

void build_layer_atlas(const L3DFrame *frame, const Uint32 colors[256], const bool *native,
                              const bool *composed_layer, int *slot_of_layer, int *slot_count)
{
	// The world ends at the edges of the layers; fade towards the black clear colour there so the
	// tilted camera doesn't show a hard border.
	static Uint8 edge_fade[L3D_ROWS][L3D_WIDTH];
	static bool edge_fade_ready = false;
	if (!edge_fade_ready)
	{
		const int fade = 20;
		for (int y = 0; y < L3D_ROWS; ++y)
			for (int x = 0; x < L3D_WIDTH; ++x)
			{
				const int edge = SDL_min(SDL_min(x, L3D_WIDTH - 1 - x), y);
				const float f = edge >= fade ? 1.0f : (float)edge / fade;
				edge_fade[y][x] = (Uint8)(255.0f * f * f * (3 - 2 * f));
			}
		edge_fade_ready = true;
	}

	// In space (the game's starfield is on) colour 0 of the stars' layer is empty space, where the
	// game draws its stars: it lets the deep starfield through (add_deep_star_batch).
	const bool space = frame->space && settings3d.effects && frame->filter_hue == -99 &&
	                   frame->filter_brightness == -99;

	int slots = 0;
	for (int l = 0; l < frame->layer_count; ++l)
	{
		const L3DLayer *layer = &frame->layers[l];
		if (layer->type == L3D_OVERLAY || layer->type == L3D_HUD)
		{
			slot_of_layer[l] = -1;
			continue;
		}
		const bool empty_zero = space && l == frame->star_layer;
		slot_of_layer[l] = slots;
		Uint32 *dst = atlas_rgba + slots * ATLAS_SLOT_H * L3D_WIDTH;
		if (native[l])
		{
			// A filtered (composed) background outside the playfield only approximates the game's
			// filters, so the playfield's edge fades into it, dithered, rather than showing a seam.
			static const Uint8 bayer[4][4] = { { 0, 8, 2, 10 }, { 12, 4, 14, 6 }, { 3, 11, 1, 9 }, { 15, 7, 13, 5 } };
			const int feather = composed_layer[l] ? 10 : 0;
			memset(dst, 0, L3D_WIDTH * L3D_ROWS * sizeof(Uint32));
			// Pixels of cloud tiles: the clouds are puffs (add_cloud_batches).
			static Uint8 cloud_mask[L3D_WIDTH * L3D_ROWS];
			bool clouds = false;
			{
				bool composed[L3D_MAX_BACKGROUNDS];
				b3d_composed_backgrounds(frame, composed);
				const bool relief = relief_frame(frame, composed);
				for (int i = 0; i < frame->background_count; ++i)
					if (frame->backgrounds[i].layer == l && capture_hidden(frame, &frame->backgrounds[i], composed[i], relief))
					{
						memset(cloud_mask, 1, sizeof(cloud_mask));  // none of it is drawn
						clouds = true;
					}
					else if (frame->backgrounds[i].layer == l && cloud_background(&frame->backgrounds[i], composed[i]))
					{
						if (!clouds)
							memset(cloud_mask, 0, sizeof(cloud_mask));
						clouds = true;
						b3d_cloud_mask(&frame->backgrounds[i], cloud_mask);
					}
			}
			const int field_x0 = l3d_field_x(), field_x1 = l3d_field_x() + l3d_field_w();
			for (int y = L3D_OVERSCAN; y < L3D_OVERSCAN + L3D_PLAYFIELD_H; ++y)
				for (int x = field_x0; x < field_x1; ++x)
				{
					const int i = y * L3D_WIDTH + x;
					if (!layer->cover[i] || (empty_zero && layer->index[i] == 0) || (clouds && cloud_mask[i]))
						continue;
					if (feather > 0)
					{
						const int edge = SDL_min(SDL_min(x - field_x0, field_x1 - 1 - x), y - L3D_OVERSCAN);
						if (edge < feather && bayer[y & 3][x & 3] * feather >= edge * 16)
							continue;
					}
					dst[i] = colors[layer->index[i]];
				}
			// Water: the pixels of the layer's backgrounds' water tiles (b3d_water_mask).
			static Uint8 water_tiles[L3D_WIDTH * L3D_ROWS];
			memset(water_tiles, 0, sizeof(water_tiles));
			for (int i = 0; i < frame->background_count; ++i)
				if (frame->backgrounds[i].layer == l)
					b3d_water_mask(&frame->backgrounds[i], water_tiles);
			Uint32 *water = layer_water_rgba + (slots) * ATLAS_SLOT_H * L3D_WIDTH;
			static const Uint8 water_on[4] = { 0, 0, 255, 255 };
			Uint32 water_value;
			memcpy(&water_value, water_on, 4);
			for (int i = 0; i < L3D_WIDTH * L3D_ROWS; ++i)
				water[i] = dst[i] != 0 && water_tiles[i] ? water_value : 0;
			++slots;
			continue;
		}
		const Uint8 *fade = &edge_fade[0][0];
		for (int i = 0; i < L3D_WIDTH * L3D_ROWS; ++i)
		{
			if (!layer->cover[i] || (empty_zero && layer->index[i] == 0))
			{
				dst[i] = 0;
				continue;
			}
			Uint32 color = colors[layer->index[i]];
			if (fade[i] != 255)
			{
				Uint8 *c = (Uint8 *)&color;
				c[0] = (Uint8)(c[0] * fade[i] / 255);
				c[1] = (Uint8)(c[1] * fade[i] / 255);
				c[2] = (Uint8)(c[2] * fade[i] / 255);
			}
			dst[i] = color;
		}
		Uint32 *water = layer_water_rgba + slots * ATLAS_SLOT_H * L3D_WIDTH;
		for (int i = 0; i < L3D_WIDTH * L3D_ROWS; ++i)
			water[i] = background_layer(layer->type) && layer->cover[i] ? water_mask(colors[layer->index[i]]) : 0;
		++slots;
	}
	*slot_count = slots;
}

// HUD with a transparent playfield, plus the overlay layers drawn into the playfield.
/*
 * The 3D view's layout of the window: the HUD panel (the original screen's right column) at the
 * window's right edge, as tall as the window, and the playfield as large as fits in the rest,
 * centred in it; the bar below the playfield is left out (its messages are shown in the
 * playfield, see build_hud). The scene fills the window around and under all of it.
 */
#define PANEL_X L3D_PLAYFIELD_W  // the panel's column of the screen

// The modern HUD: a few gauges over the scene instead of the panel (two players: a panel each).
static bool modern_hud(void)
{
	return settings3d.hud_modern;
}

bool rgpu_modern_hud(void)
{
	return modern_hud();
}

Layout3D layout_3d(float window_w, float window_h, const SDL_Rect *dst)
{
	Layout3D layout = { .split = true };
	if (modern_hud())
	{
		// The playfield as large as the window holds it, centred; no panel.
		const float scale = SDL_min(window_h / L3D_PLAYFIELD_H, window_w / l3d_field_w());
		layout.playfield[2] = l3d_field_w() * scale;
		layout.playfield[3] = L3D_PLAYFIELD_H * scale;
		layout.playfield[0] = (window_w - layout.playfield[2]) / 2;
		layout.playfield[1] = (window_h - layout.playfield[3]) / 2;
		return layout;
	}
	if (!layout.split)
	{
		layout.playfield[0] = dst->x;
		layout.playfield[1] = dst->y;
		layout.playfield[2] = dst->w * (float)L3D_PLAYFIELD_W / SCREEN_W;
		layout.playfield[3] = dst->h * (float)L3D_PLAYFIELD_H / SCREEN_H;
		return layout;
	}

	const float panel_w = (SCREEN_W - PANEL_X) * window_h / SCREEN_H;
	layout.panel[0] = window_w - panel_w;
	layout.panel[1] = 0;
	layout.panel[2] = panel_w;
	layout.panel[3] = window_h;

	const float room = window_w - panel_w;
	const float scale = SDL_min(window_h / L3D_PLAYFIELD_H, room / l3d_field_w());
	layout.playfield[2] = l3d_field_w() * scale;
	layout.playfield[3] = L3D_PLAYFIELD_H * scale;
	layout.playfield[0] = (room - layout.playfield[2]) / 2;
	layout.playfield[1] = (window_h - layout.playfield[3]) / 2;
	return layout;
}

int layout_quads(const Layout3D *layout, const SDL_Rect *dst, CanvasQuad quads[MAX_CANVAS_QUADS])
{
	if (!layout->split)
	{
		quads[0] = whole_screen_quad(dst);
		return 1;
	}
	const float *p = layout->panel, *f = layout->playfield;
	// The screen's playfield part (the overlay: game x 24-287) where those columns are in the
	// playfield shown (wider on the wide playfield).
	const float k = f[2] / l3d_field_w();
	const float ox = f[0] + (L3D_PLAYFIELD_X - l3d_field_x()) * k, ow = L3D_PLAYFIELD_W * k;
	if (p[2] <= 0)
	{
		quads[0] = (CanvasQuad){ ox, f[1], ow, f[3], 0, 0, L3D_PLAYFIELD_W, L3D_PLAYFIELD_H };
		return 1;
	}
	quads[0] = (CanvasQuad){ p[0], p[1], p[2], p[3], PANEL_X, 0, SCREEN_W - PANEL_X, SCREEN_H, .panel = true };
	quads[1] = (CanvasQuad){ ox, f[1], ow, f[3], 0, 0, L3D_PLAYFIELD_W, L3D_PLAYFIELD_H };
	return 2;
}

// In-game messages (JE_drawTextWindow) are written over the bar below the playfield, which the
// split layout leaves out. While one shows, it is drawn again, as the game draws it, near the
// bottom of the playfield, with a shadow.
#define MESSAGE_Y 189
#define MESSAGE_H 10
#define MESSAGE_AT (modern_hud() ? L3D_PLAYFIELD_H - 34 : L3D_PLAYFIELD_H - 22)  // above the modern HUD's gauges

static void add_message(void)
{
	if (textErase == 0 || text_window_message[0] == '\0')
		return;

	static SDL_Surface *text = NULL;
	if (text == NULL && (text = SDL_CreateSurface(SCREEN_W, SCREEN_H, SDL_PIXELFORMAT_INDEX8)) == NULL)
		return;
	SDL_FillSurfaceRect(text, NULL, 0xff);  // the text's colours are greys, 0x00-0x0f
	JE_outText(text, 20, MESSAGE_Y + 1, text_window_message, 0, 4);

	const Uint32 shadow = pack_rgba(0, 0, 0);
	for (int pass = 0; pass < 2; ++pass)
		for (int y = 0; y < MESSAGE_H; ++y)
			for (int x = 0; x < L3D_PLAYFIELD_W - 1; ++x)
			{
				const Uint8 index = ((const Uint8 *)text->pixels)[(MESSAGE_Y + y) * text->pitch + x];
				if (index == 0xff)
					continue;
				if (pass == 0)
					screen_rgba[(MESSAGE_AT + y + 1) * SCREEN_W + x + 1] = shadow;
				else
					screen_rgba[(MESSAGE_AT + y) * SCREEN_W + x] = rgb_palette[index];
			}
}

#define MENU_SHADE 0.45f  // what's left of the scene's light under each box it darkens

// What the menu changed of the playfield: drawn over the scene; what it darkened darkens it.
static void add_menu(const SDL_Surface *screen)
{
	const Uint8 *pixels = screen_without_texts(screen);
	static Uint8 level[L3D_PLAYFIELD_W * L3D_PLAYFIELD_H];
	memset(level, 0, sizeof(level));
	for (int i = 0; i < menu.shade_count; ++i)
	{
		const int *r = menu.shades[i];
		for (int y = SDL_max(r[1], 0); y <= SDL_min(r[3], L3D_PLAYFIELD_H - 1); ++y)
			for (int x = SDL_max(r[0], 0); x <= SDL_min(r[2], L3D_PLAYFIELD_W - 1); ++x)
				++level[y * L3D_PLAYFIELD_W + x];
	}
	Uint32 shade[8];
	for (int k = 0; k < 8; ++k)
	{
		const Uint8 rgba[4] = { 0, 0, 0, (Uint8)(255 * (1 - powf(MENU_SHADE, (float)k))) };
		memcpy(&shade[k], rgba, sizeof(rgba));
	}
	for (int y = 0; y < L3D_PLAYFIELD_H; ++y)
		for (int x = 0; x < L3D_PLAYFIELD_W; ++x)
		{
			const Uint8 now = pixels[y * SCREEN_W + x];
			const int k = SDL_min(level[y * L3D_PLAYFIELD_W + x], 7);
			Uint8 expected = menu.backdrop[y * SCREEN_W + x];
			for (int i = 0; i < k; ++i)
				expected = ((expected & 0x0f) >> 1) | (expected & 0xf0);
			Uint32 *out = &screen_rgba[y * SCREEN_W + x];
			if (now == expected)
			{
				if (k > 0)
					*out = shade[k];
			}
			else if ((now & 0xf0) == (expected & 0xf0) && (now & 0x0f) < (expected & 0x0f))
			{
				// Darkened in its own hue (text shadows): darkens the scene as much.
				const Uint8 rgba[4] = { 0, 0, 0, (Uint8)(255 * (1 - ((now & 0x0f) + 1.0f) / ((expected & 0x0f) + 1.0f))) };
				memcpy(out, rgba, sizeof(rgba));
			}
			else
				*out = rgb_palette[now];
		}
	screen_text_quads(menu.map[0], menu.map[1], menu.map[2], menu.map[3], L3D_PLAYFIELD_W, L3D_PLAYFIELD_H);
}

void build_hud(const SDL_Surface *hud, const L3DFrame *frame, bool split)
{
	convert_screen(hud, screen_rgba);
	for (int y = 0; y < L3D_PLAYFIELD_H; ++y)
		memset(screen_rgba + y * SCREEN_W, 0, L3D_PLAYFIELD_W * sizeof(Uint32));
	// The game's texts on the playfield are drawn in Oxanium (playfield_text_quads): their pixels
	// stay out of the overlay.
	static Uint8 text_pixels[L3D_PLAYFIELD_W * L3D_PLAYFIELD_H];
	memset(text_pixels, 0, sizeof(text_pixels));
	frame_text_count = fonts_enabled() ? text_records_frame(frame_texts, (int)COUNTOF(frame_texts)) : 0;
	for (int i = 0; i < frame_text_count; ++i)
	{
		const TextRecord *r = frame_texts[i];
		for (int y = 0; y < r->h; ++y)
			for (int x = 0; x < r->w; ++x)
			{
				const int px = r->x + x - L3D_PLAYFIELD_X, py = r->y + y;
				if (px >= 0 && px < L3D_PLAYFIELD_W && py >= 0 && py < L3D_PLAYFIELD_H &&
				    r->after[y * r->w + x] != r->before[y * r->w + x])
					text_pixels[py * L3D_PLAYFIELD_W + px] = 1;
			}
	}
	if (split && !fonts_enabled())
		add_message();

	for (int l = 0; l < frame->layer_count; ++l)
	{
		const L3DLayer *layer = &frame->layers[l];
		// (The game's own displays only without the modern HUD, which shows them its way.)
		if (layer->type != L3D_OVERLAY && (layer->type != L3D_HUD || modern_hud()))
			continue;
		for (int y = 0; y < L3D_PLAYFIELD_H; ++y)
		{
			const int row = y + L3D_OVERSCAN;
			if (row < layer->min_y || row >= layer->max_y)
				continue;
			for (int x = 0; x < L3D_PLAYFIELD_W; ++x)
			{
				const int i = row * L3D_WIDTH + x + L3D_PLAYFIELD_X;
				if (layer->cover[i] && !text_pixels[y * L3D_PLAYFIELD_W + x])
					screen_rgba[y * SCREEN_W + x] = rgb_palette[layer->index[i]];
			}
		}
	}
	if (menu.on && !menu.modern)
		add_menu(hud);
}

/*
 * The HUD panel at four times the screen's resolution: the game's own drawing of it, magnified
 * with Scale2x twice (each pixel becomes four, rounding diagonal edges and keeping straight ones
 * and the colours as they are), and shown smoothly scaled. Made again only when the panel changes.
 */
static void scale2x(const Uint32 *src, int w, int h, Uint32 *dst)
{
	for (int y = 0; y < h; ++y)
		for (int x = 0; x < w; ++x)
		{
			const Uint32 p = src[y * w + x];
			const Uint32 a = y > 0 ? src[(y - 1) * w + x] : p;      // above
			const Uint32 b = x < w - 1 ? src[y * w + x + 1] : p;    // right
			const Uint32 c = x > 0 ? src[y * w + x - 1] : p;        // left
			const Uint32 d = y < h - 1 ? src[(y + 1) * w + x] : p;  // below
			Uint32 *out = dst + (2 * y) * (2 * w) + 2 * x;
			out[0] = c == a && c != d && a != b ? a : p;
			out[1] = a == b && a != c && b != d ? b : p;
			out[2 * w] = d == c && d != b && c != a ? c : p;
			out[2 * w + 1] = b == d && b != a && d != c ? d : p;
		}
}

/*
 * With an upscaled picture of the panel (data/hd/hud_1p.png or hud_2p.png, see
 * TYRIAN3D.md "HD resources"), the panel's unchanging parts come from it: the magnified panel keeps only
 * what differs from the game's own picture of it (gauges, icons, text) and goes over it.
 */
static int panel_art_picture = 0;          // which picture it shows (3 or 6), 0 if none
static Uint8 panel_picture[SCREEN_W * SCREEN_H];

static void load_panel_art(int picture)
{
	if (panel_art_picture == picture)
		return;
	panel_art_picture = picture;
	panel_art = NULL;  // a texture made before stays with the window

	char dir[1024], path[1200];
	snprintf(path, sizeof(path), "%s/%s.png",
	         tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir)),
	         picture == 6 ? "hud_2p" : "hud_1p");
	if (!SDL_GetPathInfo(path, NULL))
		return;
	BTBHGPUTextureReport report;
	panel_art = btbh_gpu_window_texture_load_ex(window, path, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR,
	                                            BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, &report);
	if (panel_art == NULL)
		return;
	SDL_Surface *surface = SDL_CreateSurface(SCREEN_W, SCREEN_H, SDL_PIXELFORMAT_INDEX8);
	if (surface == NULL)
	{
		panel_art = NULL;
		return;
	}
	JE_loadPic(surface, (JE_byte)picture, false);
	for (int y = 0; y < SCREEN_H; ++y)
		memcpy(panel_picture + y * SCREEN_W, (const Uint8 *)surface->pixels + y * surface->pitch, SCREEN_W);
	SDL_DestroySurface(surface);
	printf("hud: the panel's picture from %s\n", path);
}

void hud_panel_hd(const SDL_Surface *hud)
{
	enum { W = SCREEN_W - L3D_PLAYFIELD_W, H = SCREEN_H };
	static Uint32 panel[W * H], twice[W * 2 * H * 2], hd[PANEL_HD_W * PANEL_HD_H];
	static Uint32 last_hash = 0;
	static bool made = false;

	load_panel_art(twoPlayerMode ? 6 : 3);

	Uint32 hash = panel_art != NULL ? 1u : 2u;
	for (int y = 0; y < H; ++y)
		for (int x = 0; x < W; ++x)
		{
			Uint32 c = screen_rgba[y * SCREEN_W + L3D_PLAYFIELD_W + x];
			// Over the upscaled picture: only what the game drew over its own picture, and the
			// green labels and their boxes (FRONT GUN, SHIELD...), which upscalers smear.
			const Uint8 *rgb = (const Uint8 *)&c;
			const bool label = rgb[1] > rgb[0] + 12 && rgb[1] > rgb[2] + 12;
			if (panel_art != NULL && !label &&
			    ((const Uint8 *)hud->pixels)[y * hud->pitch + L3D_PLAYFIELD_W + x] ==
			    panel_picture[y * SCREEN_W + L3D_PLAYFIELD_W + x])
				c = 0;
			panel[y * W + x] = c;
			hash = (hash ^ c) * 16777619u;
		}
	if (made && hash == last_hash)
		return;
	scale2x(panel, W, H, twice);
	scale2x(twice, W * 2, H * 2, hd);
	btbh_gpu_texture_update_rgba8(panel_texture, (const uint8_t *)hd, 0, 0, PANEL_HD_W, PANEL_HD_H);
	last_hash = hash;
	made = true;
}

/*
 * The modern HUD (settings3d.hud_modern): instead of the panel beside the playfield, a few slim
 * gauges over the scene, from the game's state. Bottom left: shield, armor and the generator's
 * power; bottom right: the guns' power levels and the sidekicks' ammunition; at the top, the
 * level's name as it starts. Sizes in u, the window's height over 200 (a pixel of the original
 * screen). Text in the game's fonts, magnified as the panel is (Scale2x twice) and tinted.
 */
static void hud_quad(float x, float y, float w, float h, const float left[4], const float right[4])
{
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	*q = (HudQuad){ x, y, w, h, 0, 0, 1, 1 };
	memcpy(q->left, left, sizeof(q->left));
	memcpy(q->right, right != NULL ? right : left, sizeof(q->right));
}

/*
 * Text in Oxanium (assets/fonts, OFL), for the HUD and the game's own texts over the 3D view: the
 * game's three fonts as three weights (large: bold, normal: semibold, tiny: medium), drawn from the
 * fork's glyph atlases at any size. Sizes by cap height (the height of a capital letter).
 *
 * Texts are laid out with each font's metrics at one size (text_sizes), and their glyphs drawn from
 * rasters of the font at sizes a sixth of an octave apart (text_raster), each made the first time a
 * text needs it: the smallest at or above the size the text shows at in the window's pixels, so
 * glyphs are shrunk by less than a step, at whole pixels of the window (a single raster for all
 * sizes, without mipmaps, shrank small text 4-5 times, roughly, and magnified big text, softly).
 */
enum { TEXT_LARGE, TEXT_NORMAL, TEXT_TINY, TEXT_FONTS };
#define TEXT_GLYPHS 95  // ASCII 32-126
#define TEXT_RASTER_OCTAVE 6    // raster sizes a sixth of an octave apart (12 %) ...
#define TEXT_RASTER_FIRST -18  // ... from 1/8 of the layout size ...
#define TEXT_RASTER_LAST 8     // ... to 2.5 times
#define TEXT_RASTERS (TEXT_RASTER_LAST - TEXT_RASTER_FIRST + 1)

static const char *const text_files[TEXT_FONTS] = { "Oxanium-Bold.ttf", "Oxanium-SemiBold.ttf", "Oxanium-Medium.ttf" };
static const uint32_t text_sizes[TEXT_FONTS] = { 72, 60, 52 };  // the layout's (pixel heights)
static BTBHGPUFontGlyph text_glyphs[TEXT_FONTS][TEXT_GLYPHS];   // the layout's metrics
static float text_cap[TEXT_FONTS];  // cap height in the layout's pixels
static bool text_loaded = false, text_ok = false;

typedef struct
{
	bool tried;
	BTBHGPUFont *font;
	float scale;  // its pixels per layout pixel
	Uint32 used;  // text_frames when text was last drawn from it
	BTBHGPUFontGlyph glyphs[TEXT_GLYPHS];
} TextRaster;
static TextRaster text_rasters[TEXT_FONTS][TEXT_RASTERS];
#define TEXT_RASTER_IDLE 600  // frames a raster isn't drawn from before it may go

// Rasters no text has been drawn from for a while (sizes the window no longer shows: it was resized)
// go when another is made, so they don't pile up. (Not the layout's: the fallback.)
static void forget_idle_text_rasters(void)
{
	for (int f = 0; f < TEXT_FONTS; ++f)
		for (int i = 0; i < TEXT_RASTERS; ++i)
		{
			TextRaster *r = &text_rasters[f][i];
			if (r->font != NULL && i != -TEXT_RASTER_FIRST && text_frames - r->used > TEXT_RASTER_IDLE)
			{
				btbh_gpu_font_destroy(r->font);
				r->font = NULL;
				r->tried = false;
			}
		}
}

// A font's raster `step` steps from its layout size (loaded the first time; NULL if it can't be).
static TextRaster *text_raster(int font, int step)
{
	TextRaster *r = &text_rasters[font][step - TEXT_RASTER_FIRST];
	if (r->tried)
		return r->font != NULL ? r : NULL;
	forget_idle_text_rasters();
	r->tried = true;
	const uint32_t size = (uint32_t)SDL_max(lroundf(text_sizes[font] * exp2f(step / (float)TEXT_RASTER_OCTAVE)), 4L);
	uint32_t codepoints[TEXT_GLYPHS];
	for (int i = 0; i < TEXT_GLYPHS; ++i)
		codepoints[i] = 32u + (uint32_t)i;
	char dir[1024], path[1200];
	tyr3d_resource_dir("TYR3D_FONT_DIR", TYR3D_FONT_DIR, "fonts", dir, sizeof(dir));
	snprintf(path, sizeof(path), "%s/%s", dir, text_files[font]);
	BTBHGPUFontReport report;
	r->font = btbh_gpu_window_font_load(window, path, size, codepoints, TEXT_GLYPHS, &report);
	if (r->font == NULL)
	{
		fprintf(stderr, "warning: font %s at %u px: %s\n", path, size, report.message);
		return NULL;
	}
	for (int i = 0; i < TEXT_GLYPHS; ++i)
		btbh_gpu_font_glyph(r->font, codepoints[i], &r->glyphs[i]);
	r->scale = (float)size / text_sizes[font];
	printf("text: %s at %u px (atlas %u x %u)\n", text_files[font], size, report.atlas_width, report.atlas_height);
	return r;
}

static bool load_text_fonts(void)
{
	if (text_loaded)
		return text_ok;
	text_loaded = true;
	for (int f = 0; f < TEXT_FONTS; ++f)
	{
		const TextRaster *layout = text_raster(f, 0);
		if (layout == NULL)
			return false;
		memcpy(text_glyphs[f], layout->glyphs, sizeof(text_glyphs[f]));
		const BTBHGPUFontGlyph *h = &text_glyphs[f]['H' - 32];
		text_cap[f] = h->height > 0 ? h->height : text_sizes[f] * 0.7f;
	}
	text_ok = true;
	return true;
}

static const BTBHGPUFontGlyph *text_glyph(int font, char c)
{
	const int i = (unsigned char)c - 32;
	return i >= 0 && i < TEXT_GLYPHS ? &text_glyphs[font][i] : NULL;
}

// A position in points at the nearest of the window's pixels.
float snap_to_pixel(float points)
{
	return roundf(points * text_density) / text_density;
}

// The raster to draw a font's glyphs from when a layout pixel is `scale` points.
static const TextRaster *text_raster_for(int font, float scale)
{
	const float pixels = scale * text_density;  // window pixels per layout pixel
	int step = pixels > 0 ? (int)ceilf(TEXT_RASTER_OCTAVE * log2f(pixels) - 0.08f) : 0;  // (1 % over one: that one)
	step = SDL_clamp(step, TEXT_RASTER_FIRST, TEXT_RASTER_LAST);
	TextRaster *r = text_raster(font, step);
	if (r == NULL)
		r = text_raster(font, 0);
	r->used = text_frames;
	return r;
}

// A string's width at a cap height ('~' toggles the game's highlight and takes no room).
static float text_width(int font, const char *s, float cap)
{
	if (!load_text_fonts())
		return 0;
	float width = 0;
	for (; *s != '\0'; ++s)
	{
		const BTBHGPUFontGlyph *g = *s == '~' ? NULL : text_glyph(font, *s);
		if (g != NULL)
			width += g->advance;
	}
	return width * cap / text_cap[font];
}

// A string with its top (of capitals) at y; a shadow beneath it if shadow > 0 (its offset).
// Text shaded from top (the capitals' tops) to bottom (the baseline and below), as the game's fonts
// are drawn.
static void text_quads_graded(int font, const char *s, float x, float y, float cap, const float top[4],
                              const float bottom[4], float shadow)
{
	if (!load_text_fonts())
		return;
	const float scale = cap / text_cap[font];
	// Laid out in the layout's metrics, drawn from the raster for the size it shows at.
	const TextRaster *raster = text_raster_for(font, scale);
	BTBHGPUTexture *atlas = btbh_gpu_font_atlas(raster->font);
	const float points = scale / raster->scale;  // per raster pixel
	for (int pass = shadow > 0 ? 0 : 1; pass < 2; ++pass)
	{
		const float shade[4] = { 0, 0, 0, 0.7f * top[3] };
		const float d = pass == 0 ? shadow : 0;
		float pen = x;
		const float baseline = y + cap;
		for (const char *p = s; *p != '\0'; ++p)
		{
			const BTBHGPUFontGlyph *g = *p == '~' ? NULL : text_glyph(font, *p);
			if (g == NULL)
				continue;
			const BTBHGPUFontGlyph *drawn = &raster->glyphs[g - text_glyphs[font]];
			if (*p != ' ' && drawn->width > 0 && drawn->height > 0)  // (a space's glyph is blank)
			{
				HudQuad *q = hud_quad_add();
				if (q == NULL)
					return;
				// (At whole pixels, so the raster's pixels fall on the window's rather than across two.)
				*q = (HudQuad){ snap_to_pixel(pen + drawn->offset_x * points + d),
				                snap_to_pixel(baseline + drawn->offset_y * points + d), drawn->width * points,
				                drawn->height * points, drawn->u0, drawn->v0, drawn->u1, drawn->v1, .texture = atlas,
				                .graded = true };
				const float t0 = SDL_clamp((q->y - d - y) / cap, 0.0f, 1.0f);
				const float t1 = SDL_clamp((q->y - d + q->h - y) / cap, 0.0f, 1.0f);
				for (int k = 0; k < 4; ++k)
				{
					q->left[k] = pass == 0 ? shade[k] : top[k] + (bottom[k] - top[k]) * t0;
					q->below[k] = pass == 0 ? shade[k] : top[k] + (bottom[k] - top[k]) * t1;
				}
				memcpy(q->right, q->left, sizeof(q->right));
			}
			pen += g->advance * scale;
		}
	}
}

static void text_quads(int font, const char *s, float x, float y, float cap, const float color[4], float shadow)
{
	text_quads_graded(font, s, x, y, cap, color, color, shadow);
}

bool rgpu_ui_text_ready(void)
{
	return load_text_fonts();
}

float rgpu_ui_text_width(int font, const char *s, float cap)
{
	return text_width(SDL_clamp(font, 0, TEXT_FONTS - 1), s, cap);
}

void rgpu_ui_text(int font, const char *s, float x, float y, float cap, const float top[4], const float bottom[4], float shadow)
{
	text_quads_graded(SDL_clamp(font, 0, TEXT_FONTS - 1), s, x, y, cap, top, bottom, shadow);
}

/*
 * The game's own texts over the 3D view (menus, messages, the store) in Oxanium: those a screen still
 * shows (text_record.h) are taken back off a copy of it (their pixels as before each was drawn,
 * newest first), and drawn again as text. TYR3D_FONTS=0: the game's pixel fonts.
 */
#define SCREEN_TEXTS 256

static Uint8 untexted[SCREEN_W * SCREEN_H];
static const TextRecord *screen_texts[SCREEN_TEXTS];
static int screen_text_count = 0;

bool fonts_enabled(void)
{
	static int on = -1;
	if (on < 0)
		on = SDL_getenv("TYR3D_FONTS") == NULL || SDL_atoi(SDL_getenv("TYR3D_FONTS")) != 0;
	return on && l3d_enabled && load_text_fonts();
}

const Uint8 *screen_without_texts(const SDL_Surface *screen)
{
	if (fonts_enabled())
		screen_text_count = text_records_on(screen, screen_texts, SCREEN_TEXTS, untexted);
	else
	{
		screen_text_count = 0;
		for (int y = 0; y < SCREEN_H; ++y)
			memcpy(untexted + y * SCREEN_W, (const Uint8 *)screen->pixels + y * screen->pitch, SCREEN_W);
	}
	return untexted;
}

// The kept texts as text, a screen pixel (x, y) at window (ox + x * kx, oy + y * ky); only those
// within the first clip_w x clip_h of the screen.
static void text_record_quads(const TextRecord *const *texts, int count, int x_offset, float ox, float oy, float kx, float ky,
                              int clip_w, int clip_h)
{
	static const int fonts[3] = { TEXT_LARGE, TEXT_NORMAL, TEXT_TINY };
	for (int i = 0; i < count; ++i)
	{
		const TextRecord *r = texts[i];
		const int text_x = r->text_x - x_offset;
		if (r->shadow_only || text_x < 0 || r->text_y < 0 || text_x + r->text_w > clip_w + 2 ||
		    r->text_y + r->text_h > clip_h + 2 || r->text_h <= 0)
			continue;
		// Its colours, as the game shades its glyphs: of the pixels it drew (not the shadow's), the
		// colour most of them have (the glyphs' body), the brightest (their top edge) and the darkest
		// (their lower edges). Drawn from the body lit by the highlight at the top to the body
		// darkened at the bottom.
		int count[256] = { 0 };
		float brightest = 0;
		for (int k = 0; k < r->w * r->h; ++k)
			if (r->after[k] != r->before[k])
			{
				++count[r->after[k]];
				const Uint8 *c = (const Uint8 *)&rgb_palette[r->after[k]];
				brightest = SDL_max(brightest, 0.299f * c[0] + 0.587f * c[1] + 0.114f * c[2]);
			}
		int total = 0, body = -1, light = -1, dark = -1;
		float light_lum = -1, dark_lum = 1e9f;
		for (int index = 0; index < 256; ++index)
		{
			const Uint8 *c = (const Uint8 *)&rgb_palette[index];
			const float lum = 0.299f * c[0] + 0.587f * c[1] + 0.114f * c[2];
			if (count[index] == 0 || lum < brightest * 0.35f)
				continue;  // (the shadow)
			total += count[index];
			if (body < 0 || count[index] > count[body])
				body = index;
		}
		if (body < 0)
			continue;
		for (int index = 0; index < 256; ++index)
		{
			const Uint8 *c = (const Uint8 *)&rgb_palette[index];
			const float lum = 0.299f * c[0] + 0.587f * c[1] + 0.114f * c[2];
			if (count[index] * 25 < total || lum < brightest * 0.35f)
				continue;  // (a few stray pixels)
			if (lum > light_lum)
				light_lum = lum, light = index;
			if (lum < dark_lum)
				dark_lum = lum, dark = index;
		}
		const Uint8 *cb = (const Uint8 *)&rgb_palette[body], *cl = (const Uint8 *)&rgb_palette[light],
		            *cd = (const Uint8 *)&rgb_palette[dark];
		float top[4] = { 0, 0, 0, 1 }, bottom[4] = { 0, 0, 0, 1 };
		for (int j = 0; j < 3; ++j)
		{
			top[j] = (cb[j] + 0.6f * (cl[j] - cb[j])) / 255.0f;
			bottom[j] = (cb[j] + 0.35f * (cd[j] - cb[j])) / 255.0f;
		}
		char text[sizeof(r->text)];
		int t = 0;
		for (const char *c = r->text; *c != '\0' && t < (int)sizeof(text) - 1; ++c)
			if (*c != '~')
				text[t++] = *c;
		text[t] = '\0';
		const int font = fonts[SDL_clamp(r->font, 0, 2)];
		// One size per font (the game's glyphs' height), smaller where it would run past the
		// game's text (menus place things after it).
		static const float caps[3] = { 10.5f, 7.6f, 5.2f };  // screen pixels
		float cap = SDL_min(caps[SDL_clamp(r->font, 0, 2)], r->text_h * 0.95f) * ky;
		const float width = text_width(font, text, cap);
		if (width > r->text_w * kx * 1.08f)
			cap *= r->text_w * kx * 1.08f / width;
		// The game's capitals' tops and ours alike (descenders make some texts taller).
		const float game_cap = caps[SDL_clamp(r->font, 0, 2)] * ky;
		const float ours = text_width(font, text, cap);
		const float x = r->align == 1 ? ox + (text_x + r->text_w * 0.5f) * kx - ours * 0.5f
		              : r->align == 2 ? ox + (text_x + r->text_w) * kx - ours : ox + text_x * kx;
		text_quads_graded(font, text, x, oy + r->text_y * ky + (game_cap - cap) * 0.5f, cap, top, bottom, cap * 0.09f);
	}
}

void screen_text_quads(float ox, float oy, float kx, float ky, int clip_w, int clip_h)
{
	text_record_quads(screen_texts, screen_text_count, 0, ox, oy, kx, ky, clip_w, clip_h);
}

static void fade_under_ship(int first, float x0, float y0, float x1, float y1, float ship_x, float ship_y, float reach,
                            float *shown);

// The texts the game drew on the playfield in the frame shown (the overlay: score, lives...), and
// its message, in Oxanium where the playfield is in the window.
void playfield_text_quads(const Layout3D *layout)
{
	if (!fonts_enabled())
		return;
	const float kx = layout->playfield[2] / l3d_field_w(), ky = layout->playfield[3] / L3D_PLAYFIELD_H;
	// The ship flies under them (the cash at the bottom left): each fades when it is near.
	float ship_x = -1e9f, ship_y = -1e9f;
	if (!menu.on)
		rgpu_playfield_to_window(player[0].x + 7.0f, player[0].y + 7.0f, &ship_x, &ship_y);
	static struct { int x, y; float shown; } fades[8];  // by where the text is
	static int next_fade = 0;
	for (int i = 0; i < frame_text_count; ++i)
	{
		const TextRecord *r = frame_texts[i];
		if (r->hud && modern_hud())
			continue;  // (the modern HUD shows the game's displays its own way)
		const int first = hud_quad_count;
		text_record_quads(&frame_texts[i], 1, l3d_field_x(), layout->playfield[0], layout->playfield[1], kx, ky,
		                  l3d_field_w(), L3D_PLAYFIELD_H);
		if (first == hud_quad_count)
			continue;
		int f = 0;
		while (f < (int)COUNTOF(fades) && (fades[f].x != r->text_x || fades[f].y != r->text_y || fades[f].shown <= 0))
			++f;
		if (f == (int)COUNTOF(fades))
		{
			f = next_fade;
			next_fade = (next_fade + 1) % (int)COUNTOF(fades);
			fades[f].x = r->text_x;
			fades[f].y = r->text_y;
			fades[f].shown = 1;
		}
		// (the text's box grown by half the ship's sprite, 24 x 28, so any part of the ship counts)
		const float x0 = layout->playfield[0] + (r->text_x - l3d_field_x()) * kx, y0 = layout->playfield[1] + r->text_y * ky;
		fade_under_ship(first, x0 - 12 * kx, y0 - 14 * ky, x0 + (r->text_w + 12) * kx, y0 + (r->text_h + 14) * ky, ship_x,
		                ship_y, 8 * ky, &fades[f].shown);
	}
	if (layout->split && textErase > 0 && text_window_message[0] != '\0' && !menu.on && !modern_hud())
	{
		const float color[4] = { 0.86f, 0.86f, 0.9f, 1.0f };
		const float cap = 5.4f * ky;
		text_quads(TEXT_TINY, text_window_message, layout->playfield[0] + 20 * kx,
		           layout->playfield[1] + (MESSAGE_AT + 1) * ky, cap, color, cap * 0.09f);
	}
}

bool rgpu_values_written(void)
{
	return fonts_enabled();
}

// The values of items picked up (L3DFrame.values): written where their sprites would be, in the steady view
// (shown_view), centred, rising a little and fading as their time runs out (between ticks too).
void value_text_quads(const L3DFrame *frame, const Layout3D *layout)
{
	if (frame->value_count == 0 || menu.on || !fonts_enabled())
		return;
	const float ky = layout->playfield[3] / L3D_PLAYFIELD_H, cap = 7.5f * ky;
	for (int i = 0; i < frame->value_count; ++i)
	{
		const L3DValue *v = &frame->values[i];
		char s[16];
		if (v->value >= 1000 && v->value % 1000 == 0)
			snprintf(s, sizeof(s), "%dk", v->value / 1000);
		else if (v->value >= 1000 && v->value % 100 == 0)
			snprintf(s, sizeof(s), "%d.%dk", v->value / 1000, v->value % 1000 / 100);
		else
			snprintf(s, sizeof(s), "%d", v->value);
		const float age = SDL_min(v->age + ahead * v->step, 1.0f);
		float wx, wy;
		if (!rgpu_playfield_to_window(v->x + 6, v->y + 7 - age * 8, &wx, &wy))
			continue;
		const float alpha = SDL_clamp((1 - age) / 0.35f, 0.0f, 1.0f);
		const float top[4] = { 1.0f, 0.94f, 0.62f, alpha }, bottom[4] = { 0.98f, 0.62f, 0.16f, alpha };
		text_quads_graded(TEXT_LARGE, s, wx - text_width(TEXT_LARGE, s, cap) / 2, wy - cap / 2, cap, top, bottom, cap * 0.14f);
	}
}

// Quads from first on fade when the ship is under them (within reach of their box), eased in *shown.
static void fade_under_ship(int first, float x0, float y0, float x1, float y1, float ship_x, float ship_y, float reach,
                            float *shown)
{
	const float dx = SDL_max(SDL_max(x0 - ship_x, ship_x - x1), 0.0f);
	const float dy = SDL_max(SDL_max(y0 - ship_y, ship_y - y1), 0.0f);
	const float distance = sqrtf(dx * dx + dy * dy);
	const float target = distance < reach ? 0.3f + 0.7f * distance / reach : 1.0f;
	*shown += (target - *shown) * 0.2f;
	for (int i = first; i < hud_quad_count; ++i)
	{
		hud_quads[i].left[3] *= *shown;
		hud_quads[i].right[3] *= *shown;
		hud_quads[i].below[3] *= *shown;
	}
}

/*
 * Twin-stick's aim lines (mainint.h twin_stick_aim_lines): while the pointer aims the turret, a line
 * across the playfield and one down it through the pointer, brass on a dark edge, fading towards the
 * playfield's edges, apart round the crosshair; under the HUD.
 */
static void aim_line_quads(const Layout3D *layout)
{
	float px, py;
	mouse_pointer_window(&px, &py);  // (where it is, the keys pressed since too)
	const float x0 = layout->playfield[0], y0 = layout->playfield[1];
	const float x1 = x0 + layout->playfield[2], y1 = y0 + layout->playfield[3];
	if (menu.on || !twin_stick_aim_lines() || px < x0 || px > x1 || py < y0 || py > y1)
		return;
	const float pixel = 1.0f / text_density, gap = ui_pointer_points() * 0.6f + 6 * pixel;
	for (int pass = 0; pass < 2; ++pass)
	{
		// The dark edge, then the brass line over it.
		const float t = (pass == 0 ? 5.0f : 2.5f) * pixel;
		const float near[4] = { pass == 0 ? 0.0f : 0.98f, pass == 0 ? 0.0f : 0.82f, pass == 0 ? 0.0f : 0.46f, pass == 0 ? 0.4f : 0.75f };
		const float far[4] = { near[0], near[1], near[2], near[3] * 0.3f };
		if (px - gap > x0)
			hud_quad(x0, py - t / 2, px - gap - x0, t, far, near);
		if (px + gap < x1)
			hud_quad(px + gap, py - t / 2, x1 - px - gap, t, near, far);
		for (int k = 0; k < 2; ++k)
		{
			const float top = k == 0 ? y0 : py + gap, bottom = k == 0 ? py - gap : y1;
			HudQuad *q = bottom > top ? hud_quad_add() : NULL;
			if (q == NULL)
				continue;
			*q = (HudQuad){ px - t / 2, top, t, bottom - top, 0, 0, 1, 1 };
			memcpy(q->left, k == 0 ? far : near, sizeof(q->left));
			memcpy(q->right, k == 0 ? far : near, sizeof(q->right));
			q->graded = true;
			memcpy(q->below, k == 0 ? near : far, sizeof(q->below));
		}
	}
}

/*
 * The modern HUD (settings3d.hud_modern): instead of the panel beside the playfield, gauges and the
 * game's displays over the scene from the game's state, in the 16:9 area round the playfield (ui.c
 * ui_build_hud). Under a menu the game shows over the level, it is drawn under the menu's boxes.
 */
void build_modern_hud(float window_w, float window_h, const Layout3D *layout)
{
	hud_quad_count = 0;
	aim_line_quads(layout);  // (Tyrian3D twin-stick, with either HUD)
	if (!modern_hud() || l3d_no_hud)
		return;
	const UIView view = { .w = window_w, .h = window_h, .pixel = 1.0f / text_density,
	                      .playfield = { layout->playfield[0], layout->playfield[1], layout->playfield[2], layout->playfield[3] },
	                      .menu_over = menu.on };
	ui_build_hud(&view);
	if (menu.on)
		hud_under = hud_quad_count;
}

// The FPS counter (the Quality page's, settings3d.show_fps): the frames shown in the last half second at the top left,
// and the slowest one's time, in the 3D view.
void fps_quads(float window_w, float window_h)
{
	static Uint64 since = 0, slowest = 0, last = 0;
	static int frames = 0;
	static char line[48] = "";
	const Uint64 now = SDL_GetTicksNS();
	if (last != 0)
		slowest = SDL_max(slowest, now - last);
	last = now;
	++frames;
	if (since == 0)
		since = now;
	if (now - since >= 500000000u)
	{
		SDL_snprintf(line, sizeof(line), "%.0f fps  %.1f ms", frames * 1e9 / (double)(now - since), slowest / 1e6);
		since = now;
		frames = 0;
		slowest = 0;
	}
	if (!settings3d.show_fps || line[0] == 0)
		return;
	const float u = window_h / 200.0f, cap = 3.2f * u;
	const float w = text_width(TEXT_TINY, line, cap);
	const float backing[4] = { 0, 0, 0, 0.45f }, color[4] = { 0.75f, 1.0f, 0.6f, 1 };
	hud_quad(1.5f * u, 1.5f * u, w + 4 * u, 6.0f * u, backing, NULL);
	text_quads(TEXT_TINY, line, 3.5f * u, 2.8f * u, cap, color, 0.3f * u);
}

// The debug flight's line at the top: the level, its time, the speed; the keys under it.
void debug_status_quads(float window_w, float window_h)
{
	const char *status = debug_flight_status();
	if (status[0] == '\0')
		return;
	const float u = window_h / 200.0f, cap = 3.6f * u;
	const char *keys = debug_flight_keys(), *loadout = debug_flight_loadout();
	const float width = SDL_max(text_width(TEXT_TINY, status, cap),
	                            SDL_max(text_width(TEXT_TINY, keys, cap * 0.8f), text_width(TEXT_TINY, loadout, cap * 0.8f)));
	const float backing[4] = { 0, 0, 0, 0.45f };
	hud_quad((window_w - width) / 2 - 3 * u, 1.5f * u, width + 6 * u, (keys[0] != '\0' ? 18 : 6.5f) * u, backing, NULL);  // (the debug keys': one line)
	const float color[4] = { 1.0f, 0.86f, 0.45f, 1 }, dim[4] = { 0.8f, 0.82f, 0.88f, 0.85f };
	text_quads(TEXT_TINY, status, (window_w - text_width(TEXT_TINY, status, cap)) / 2, 3 * u, cap, color, 0.3f * u);
	text_quads(TEXT_TINY, keys, (window_w - text_width(TEXT_TINY, keys, cap * 0.8f)) / 2, 9 * u, cap * 0.8f, dim, 0.3f * u);
	text_quads(TEXT_TINY, loadout, (window_w - text_width(TEXT_TINY, loadout, cap * 0.8f)) / 2, 14 * u, cap * 0.8f, dim,
	           0.3f * u);
}

/*
 * TYR3D_PROFILE=gpu: the GPU's time for each 3D frame, from its submission to its completion, the frames
 * before it waited for first so that none overlaps it (which slows the game down a little); rgpu_present_3d
 * prints the median and the mean every 300 frames.
 */
static double gpu_frame_ms[1024];
static int gpu_frame_count = 0;

bool gpu_profile(void)
{
	static int on = -1;
	if (on < 0)
	{
		on = SDL_getenv("TYR3D_PROFILE") != NULL && SDL_strcasecmp(SDL_getenv("TYR3D_PROFILE"), "gpu") == 0;
		if (on)
			btbh_gpu_window_set_frame_telemetry_enabled(window, 1);
	}
	return on;
}

DevPerfFrame perf_frame;  // (TYR3D_PERF_LOG: present_3d fills in the renderer's part)

static void timed_present_3d(const SDL_Surface *hud, const L3DFrame *frame, const SDL_Rect *dst)
{
	if (!gpu_profile())
	{
		present_3d(hud, frame, dst);
		return;
	}
	BTBHGPUFrameTelemetrySample samples[16];
	(void)btbh_gpu_window_finish_frame_telemetry(window, samples, 16);  // (the GPU idle before this frame)
	present_3d(hud, frame, dst);
	const Uint32 n = btbh_gpu_window_finish_frame_telemetry(window, samples, 16);
	Uint32 last = 0;
	for (Uint32 i = 1; i < n; ++i)
		if (samples[i].frame_serial > samples[last].frame_serial)
			last = i;
	if (n > 0 && gpu_frame_count < (int)COUNTOF(gpu_frame_ms))
		gpu_frame_ms[gpu_frame_count++] = samples[last].fence_completion_milliseconds;
	if (n > 0)
		perf_frame.gpu_ms = samples[last].fence_completion_milliseconds;
}

static void gpu_profiled_present_3d(const SDL_Surface *hud, const L3DFrame *frame, const SDL_Rect *dst)
{
	if (!dev_perf_on())
	{
		timed_present_3d(hud, frame, dst);
		return;
	}
	const Uint64 start = SDL_GetTicksNS();
	perf_frame = (DevPerfFrame){ .ahead = ahead, .gpu_ms = -1 };
	timed_present_3d(hud, frame, dst);
	perf_frame.present_ms = (SDL_GetTicksNS() - start) / 1e6;
	dev_perf_frame(&perf_frame);
}

bool rgpu_tick_first = false;

void rgpu_present_3d_ahead(const SDL_Surface *hud, const L3DFrame *frame, const SDL_Rect *dst, float ticks)
{
	ahead = ticks;
	gpu_profiled_present_3d(hud, frame, dst);
	ahead = 0;
}

bool rgpu_window_to_playfield(float wx, float wy, float *x, float *y)
{
	if (!shown_view.valid)
		return false;
	const Camera3D *camera = &shown_view.camera;
	const float ndc[2] = { wx / shown_view.window_w * 2 - 1, 1 - wy / shown_view.window_h * 2 };
	float slope[2], ray[3];
	ndc_slopes(camera, ndc, slope);
	for (int i = 0; i < 3; ++i)
		ray[i] = camera->forward[i] + camera->right[i] * slope[0] + camera->up[i] * slope[1];
	if (ray[1] > -1e-6f)
		return false;  // above the horizon
	const float s = (shown_view.reference - camera->position[1]) / ray[1];
	*x = camera->position[0] + ray[0] * s;
	*y = camera->position[2] + ray[2] * s;
	return true;
}

bool rgpu_playfield_to_window(float x, float y, float *wx, float *wy)
{
	if (!shown_view.valid)
		return false;
	const float *m = shown_view.camera.view_projection.m;
	const float p[4] = { x, shown_view.reference, y, 1 };
	float clip[4];
	for (int r = 0; r < 4; ++r)
		clip[r] = m[r] * p[0] + m[4 + r] * p[1] + m[8 + r] * p[2] + m[12 + r] * p[3];
	if (clip[3] <= 1e-6f)
		return false;
	*wx = (clip[0] / clip[3] + 1) / 2 * shown_view.window_w;
	*wy = (1 - clip[1] / clip[3]) / 2 * shown_view.window_h;
	return true;
}

bool rgpu_playfield_shows(float x, float y)
{
	float wx, wy;
	return rgpu_playfield_to_window(x, y, &wx, &wy) && wx >= 0 && wy >= 0 && wx <= shown_view.window_w && wy <= shown_view.window_h;
}

int rgpu_rows_ahead(int most)
{
	if (!shown_view.valid)
		return 0;
	// Where the window's edge (clip coordinate = edge * w) crosses the plane, along z.
	const float *m = shown_view.camera.view_projection.m;
	const bool side = shown_view.camera.sideways;
	const int r = side ? 0 : 1;
	const float edge = !side && shown_view.camera.right[0] < 0 ? -1.0f : 1.0f;  // (upside down: the window's bottom)
	const float x = l3d_field_x() + l3d_field_w() / 2.0f, y = shown_view.reference;
	const float at = m[r] * x + m[4 + r] * y + m[12 + r] - edge * (m[3] * x + m[7] * y + m[15]);
	const float per = m[8 + r] - edge * m[11];
	if (fabsf(per) < 1e-6f)
		return most;
	const float z = -at / per;
	const float w = m[3] * x + m[7] * y + m[11] * z + m[15];
	if (w <= 1e-3f || z < -(float)most)  // (past the horizon)
		return most;
	return (int)ceilf(SDL_max(-z, 0.0f));
}

void rgpu_present_3d_menu(const SDL_Surface *screen, const Uint8 *backdrop, const int (*shades)[4], int shade_count,
                          const float fade[4], const L3DFrame *frame, const SDL_Rect *dst, SDL_Rect *screen_rect, bool modern)
{
	menu.on = true;
	menu.modern = modern;
	menu.backdrop = backdrop;
	menu.shades = shades;
	menu.shade_count = shade_count;
	memcpy(canvas_fade, fade, sizeof(canvas_fade));
	ahead = 0;
	present_3d(screen, frame, dst);
	menu.on = false;
	menu.modern = false;
	canvas_fade[3] = 0;

	// The screen's pixels where the playfield's part of them shows.
	int w = 0, h = 0;
	SDL_GetWindowSize(btbh_gpu_window_sdl_window(window), &w, &h);
	const Layout3D layout = layout_3d((float)w, (float)h, dst);
	if (!layout.split)
	{
		*screen_rect = *dst;
		return;
	}
	// (Where the menu's boxes and texts are shown: the screen's playfield columns at game x 24 and on,
	// as the original's, whatever part of the wide playfield the 2D view showed; see layout_quads.)
	const float k = layout.playfield[2] / l3d_field_w();
	screen_rect->x = (int)(layout.playfield[0] + (L3D_PLAYFIELD_X - l3d_field_x()) * k);
	screen_rect->y = (int)layout.playfield[1];
	screen_rect->w = (int)(k * SCREEN_W + 0.5f);
	screen_rect->h = (int)(layout.playfield[3] * SCREEN_H / L3D_PLAYFIELD_H + 0.5f);
}

float rgpu_playfield_scale(void)
{
	int w = 0, h = 0;
	SDL_GetWindowSize(btbh_gpu_window_sdl_window(window), &w, &h);
	const SDL_Rect none = { 0, 0, 0, 0 };
	const Layout3D layout = layout_3d((float)w, (float)h, &none);
	const float scale = layout.playfield[2] / l3d_field_w();
	return scale > 0 ? scale : 1;
}

Uint64 profile_rows_ticks = 0;  // (TYR3D_PROFILE: time making terrain rows)
int profile_rows = 0;
Uint64 profile_lift_ticks = 0;  // (and finding where objects stand: setup_stand, compute_object_lifts)

int compare_doubles(const void *a, const void *b)
{
	const double x = *(const double *)a, y = *(const double *)b;
	return x < y ? -1 : x > y;
}

void rgpu_present_3d(const SDL_Surface *hud, const L3DFrame *frame, const SDL_Rect *dst)
{
	static Uint64 total_ticks = 0, most_ticks = 0;
	static int frames = 0;
	const Uint64 start = SDL_GetPerformanceCounter();

	gpu_profiled_present_3d(hud, frame, dst);

	const Uint64 spent = SDL_GetPerformanceCounter() - start;
	total_ticks += spent;
	most_ticks = SDL_max(most_ticks, spent);
	if (++frames == 300)
	{
		if (SDL_getenv("TYR3D_PROFILE") != NULL)
			printf("3d present: %.2f ms/frame, at most %.2f (%d layers); terrain rows: %d, %.2f ms/frame; lifts %.3f ms/frame\n",
			       (double)total_ticks * 1000.0 / SDL_GetPerformanceFrequency() / frames,
			       (double)most_ticks * 1000.0 / SDL_GetPerformanceFrequency(), frame->layer_count, profile_rows,
			       (double)profile_rows_ticks * 1000.0 / SDL_GetPerformanceFrequency() / frames,
			       (double)profile_lift_ticks * 1000.0 / SDL_GetPerformanceFrequency() / frames);
		if (gpu_profile() && gpu_frame_count > 0)
		{
			double sum = 0;
			for (int i = 0; i < gpu_frame_count; ++i)
				sum += gpu_frame_ms[i];
			qsort(gpu_frame_ms, (size_t)gpu_frame_count, sizeof(gpu_frame_ms[0]), compare_doubles);
			printf("3d gpu: median %.3f ms/frame, mean %.3f, at most %.3f (%d frames)\n", gpu_frame_ms[gpu_frame_count / 2],
			       sum / gpu_frame_count, gpu_frame_ms[gpu_frame_count - 1], gpu_frame_count);
		}
		gpu_frame_count = 0;
		profile_rows = 0;
		profile_rows_ticks = 0;
		profile_lift_ticks = 0;
		total_ticks = most_ticks = 0;
		frames = 0;
	}
}

// Drops loaded models when models.cfg was reloaded (indices may now mean other models).
void sync_model_cache(void)
{
	static unsigned int generation = 0;
	if (generation == m3d_generation)
		return;
	generation = m3d_generation;
	for (int i = 0; i < M3D_MAX_MODELS; ++i)
	{
		if (loaded_models[i].gpu != NULL)
			btbh_gpu_model_destroy(loaded_models[i].gpu);
		if (loaded_models[i].text != NULL)
			btbh_gpu_custom_mesh_destroy(loaded_models[i].text);
	}
	memset(loaded_models, 0, sizeof(loaded_models));
}

/*
 * Flat plates. A smooth flat face mirrors the sun over its whole area at one angle of view, and the view's angle
 * changes across the screen: a boss's flat gold plates, a block's deck and its window panes stood white-hot in a halo
 * of bloom at one place on screen and as they should a little further on (the critic's boards of 2026-12-19: the tusk
 * boss's plates, roughness 0.26 to 0.34, the window block's deck, 0.4). A rounded surface only glints there. So a
 * material with FLAT_AREA (model units squared: game pixels) of faces in one plane's direction (within FLAT_ANGLE)
 * is no smoother than keeps the sun's mirror image in the surface's own colour (flat_roughness): the GGX peak is
 * 1 / (pi * roughness^4), times the reflectance at normal incidence.
 */
#define FLAT_AREA 24.0f
#define FLAT_COS 0.9976f   // (4 degrees: a sphere of radius 20 has 6 units squared within it, a plate all of itself)
#define FLAT_GLARE 1.5f    // the sun's strength over how bright its image may be: more, rougher plates (TYR3D_FLAT_GLARE; 0: none)
#define FLAT_ROUGH_MAX 0.7f

static void find_flat_plates(const cgltf_data *data, LoadedModel *loaded)
{
	enum { DIRECTIONS = 24 };
	static struct
	{
		float normal[DIRECTIONS][3], area[DIRECTIONS];
		int count;
	} of[COUNTOF(loaded->flat)];
	memset(of, 0, sizeof(of));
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
			const size_t slot = primitive->material != NULL ? (size_t)(primitive->material - data->materials) + 1 : 0;
			if (primitive->type != cgltf_primitive_type_triangles || position == NULL || slot == 0 || slot >= COUNTOF(of) ||
			    loaded->flat[slot])
				continue;
			const cgltf_size count = primitive->indices != NULL ? primitive->indices->count : position->count;
			for (cgltf_size i = 0; i + 2 < count && !loaded->flat[slot]; i += 3)
			{
				float v[3][3];
				for (int c = 0; c < 3; ++c)
				{
					float in[3] = { 0, 0, 0 };
					cgltf_accessor_read_float(position, primitive->indices != NULL ? cgltf_accessor_read_index(primitive->indices, i + c)
					                                                               : i + c, in, 3);
					for (int k = 0; k < 3; ++k)
						v[c][k] = world[k] * in[0] + world[4 + k] * in[1] + world[8 + k] * in[2] + world[12 + k];
				}
				const float e1[3] = { v[1][0] - v[0][0], v[1][1] - v[0][1], v[1][2] - v[0][2] };
				const float e2[3] = { v[2][0] - v[0][0], v[2][1] - v[0][1], v[2][2] - v[0][2] };
				float normal[3] = { e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0] };
				const float twice = sqrtf(normal[0] * normal[0] + normal[1] * normal[1] + normal[2] * normal[2]);
				if (twice < 1e-6f)
					continue;
				for (int k = 0; k < 3; ++k)
					normal[k] /= twice;
				int d = 0;
				while (d < of[slot].count && normal[0] * of[slot].normal[d][0] + normal[1] * of[slot].normal[d][1] +
				                             normal[2] * of[slot].normal[d][2] < FLAT_COS)
					++d;
				if (d == DIRECTIONS)
					continue;  // (a surface of that many directions is no plate; what is left of it is not counted)
				if (d == of[slot].count)
				{
					memcpy(of[slot].normal[d], normal, sizeof(normal));
					++of[slot].count;
				}
				of[slot].area[d] += twice / 2;
				loaded->flat[slot] = of[slot].area[d] >= FLAT_AREA;
			}
		}
	}
}

// A flat plate's roughness (see find_flat_plates): at least what keeps the sun's image on it from burning out.
static float flat_roughness(const BTBHGPUSceneGeometryBatch *b)
{
	static float glare = -1;
	if (glare < 0)
		glare = SDL_getenv("TYR3D_FLAT_GLARE") != NULL ? (float)SDL_atof(SDL_getenv("TYR3D_FLAT_GLARE")) : FLAT_GLARE;
	if (glare <= 0)
		return b->roughness;
	const float albedo = SDL_max(srgb_to_linear(b->albedo_red), SDL_max(srgb_to_linear(b->albedo_green), srgb_to_linear(b->albedo_blue)));
	const float reflectance = 0.04f * (1 - b->metalness) + albedo * b->metalness;
	return SDL_max(b->roughness, SDL_min(powf(reflectance * glare, 0.25f), FLAT_ROUGH_MAX));
}

// Palette materials are named "<name>@<palette index>" (tyrkit.material(palette=...)): the game
// colours them with the palette, as it does their sprites, so they follow the level's palette,
// its fades and filters. The renderer's material slot 0 is its default material, so glTF
// material i is slot i + 1.
static void read_palette_materials(const char *path, LoadedModel *loaded)
{
	for (size_t m = 0; m < COUNTOF(loaded->palette_index); ++m)
	{
		loaded->palette_index[m] = -1;
		loaded->water[m] = false;
		loaded->flat[m] = false;
	}

	cgltf_options options;
	memset(&options, 0, sizeof(options));
	cgltf_data *data = NULL;
	if (cgltf_parse_file(&options, path, &data) != cgltf_result_success)
		return;
	// (A model with more loses the rest's palette colours, and the renderer may not draw their parts: an eye turret
	// of 20 materials came without its housing and lens, 2026-12-19.)
	if (data->materials_count + 1 > COUNTOF(loaded->palette_index))
		fprintf(stderr, "warning: %s has %d materials, more than the %d a model may have\n", path, (int)data->materials_count,
		        (int)COUNTOF(loaded->palette_index) - 1);
	for (cgltf_size i = 0; i < data->materials_count && i + 1 < COUNTOF(loaded->palette_index); ++i)
	{
		const char *name = data->materials[i].name;
		const char *at = name != NULL ? SDL_strrchr(name, '@') : NULL;
		if (at != NULL && SDL_isdigit((unsigned char)at[1]))
		{
			loaded->palette_index[i + 1] = SDL_clamp(SDL_atoi(at + 1), 0, 255);
			loaded->water[i + 1] = at - name >= 5 && SDL_strncmp(at - 5, "water", 5) == 0;
		}
	}
	if (cgltf_load_buffers(&options, data, path) == cgltf_result_success)
		find_flat_plates(data, loaded);
	cgltf_free(data);
}

// A water material's shade that is the procedural water (set_glints) the rivers round it are, their colour, waves
// and glints: its darker ones (a waterfall's curtain, TORM's and BONUS's: it looked a glassy grey-blue between rivers
// of dark water); its light ones (the strands of light running down it, the foam) keep their own colours over it.
static bool water_shade(const Uint8 rgb[3])
{
	return 0.299f * rgb[0] + 0.587f * rgb[1] + 0.114f * rgb[2] < 128.0f;
}

Uint8 palette_albedo(Uint8 value)
{
	return (Uint8)SDL_min(255.0f, srgb_to_linear(value) / MODEL_UP_FACING_LIGHT * 255.0f + 0.5f);
}

// A palette material glows as its surface is coloured: its GLB's emission colour (linear) was baked from the levels'
// palette (the in-game panel picture's, as tools/blender/tyrkit.py's level_palette), so the frame's colour of its
// index (the level's own palette, a fade, a sprite filter) carries it as far as it lies from that palette's colour.
static Uint8 palette_emission(Uint8 emission, Uint8 now, Uint8 then)
{
	return (Uint8)SDL_min(255.0f, emission * (srgb_to_linear(now) + 0.002f) / (srgb_to_linear(then) + 0.002f) + 0.5f);
}

void palette_emission_of(BTBHGPUSceneGeometryBatch *b, const Uint8 now[3], int index)
{
	const SDL_Color then = palettes[pcxpal[3 - 1]][index];
	b->emission_red = palette_emission(b->emission_red, now[0], then.r);
	b->emission_green = palette_emission(b->emission_green, now[1], then.g);
	b->emission_blue = palette_emission(b->emission_blue, now[2], then.b);
}

LoadedModel *get_model(int index)
{
	LoadedModel *loaded = &loaded_models[index];
	if (!loaded->load_attempted)
	{
		loaded->load_attempted = true;
		const M3DModel *model = &m3d_models[index];
		if (model->text != 0 && strcmp(model->path + SDL_max((int)strlen(model->path) - 5, 0), "/none") == 0)
			return NULL;  // (words alone: written_model)
		BTBHGPUModelReport report;
		loaded->gpu = btbh_gpu_window_model_load(window, model->path, &report);
		if (loaded->gpu == NULL)
		{
			fprintf(stderr, "warning: failed to load model %s: %s\n", model->path, report.message);
			return loaded;
		}
		loaded->center[0] = (report.minimum_x + report.maximum_x) / 2;
		loaded->center[1] = (report.minimum_y + report.maximum_y) / 2;
		loaded->center[2] = (report.minimum_z + report.maximum_z) / 2;
		loaded->half[0] = (report.maximum_x - report.minimum_x) / 2;
		loaded->half[1] = (report.maximum_y - report.minimum_y) / 2;
		loaded->half[2] = (report.maximum_z - report.minimum_z) / 2;
		loaded->footprint = SDL_max(report.maximum_x - report.minimum_x, report.maximum_z - report.minimum_z);
		loaded->material_count = SDL_min(report.material_count, (uint32_t)COUNTOF(loaded->materials));
		if (report.material_count > loaded->material_count)
			fprintf(stderr, "warning: model %s has %u materials, only the first %u are drawn\n", model->path,
			        report.material_count, loaded->material_count);
		for (uint32_t m = 0; m < loaded->material_count; ++m)
			btbh_gpu_model_material_info(loaded->gpu, m, &loaded->materials[m]);
		read_palette_materials(model->path, loaded);
		printf("model %s: %u meshes, %u materials, footprint %.2f\n", model->name, report.mesh_count,
		       report.material_count, loaded->footprint);
	}
	return loaded->gpu != NULL ? loaded : NULL;
}

void rgpu_preload_model(int model)
{
	if (window == NULL || model < 0 || model >= m3d_model_count)
		return;
	sync_model_cache();
	(void)get_model(model);
}

int rgpu_models_loaded(void)
{
	int n = 0;
	for (int i = 0; i < m3d_model_count; ++i)
		n += loaded_models[i].gpu != NULL;
	return n;
}

// Where an object is drawn in a frame shown `ahead` of its tick: moved on by its velocity, or,
// the ship the mouse moves directly, where the mouse has moved it so far.
float object_x(const L3DObject *object)
{
	return object->x + (object->pointer ? l3d_pointer_lead[0] : object->vx * ahead);
}

float object_y(const L3DObject *object)
{
	return object->y + (object->pointer ? l3d_pointer_lead[1] : object->vy * ahead);
}

// An instance at world coordinates.
void write_instance_world(float *instance, const Mat4 *transform, float brightness)
{
	memcpy(instance, transform->m, 16 * sizeof(float));
	instance[16] = instance[17] = instance[18] = brightness;
	instance[19] = 1;
	instance[20] = instance[21] = instance[22] = instance[23] = 0;
}

// An instance at game coordinates on its plane (aligned, see align).
void write_instance(float *instance, const Mat4 *transform, float brightness)
{
	const Mat4 world = aligned(transform);
	write_instance_world(instance, &world, brightness);
}

void init_batch(BTBHGPUSceneGeometryBatch *b)
{
	memset(b, 0, sizeof(*b));
	b->material_slot = -1;
	b->albedo_red = b->albedo_green = b->albedo_blue = b->albedo_alpha = 255;
	b->uv_scale_x = b->uv_scale_y = 1.0f;
	b->normal_scale = 1;
	b->occlusion = 1;
	b->roughness = 1;
	b->cull_mode = BTBH_GPU_SCENE_CULL_NONE;
	b->depth_compare = BTBH_GPU_SCENE_DEPTH_LESS_EQUAL;
	b->stencil_compare = BTBH_GPU_SCENE_DEPTH_ALWAYS;
	b->stencil_pass = BTBH_GPU_SCENE_STENCIL_REPLACE;
	b->stencil_mask = 0xff;
	b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_DISABLED;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ALPHA;
}

float instances[MAX_INSTANCES * 24];
BTBHGPUSceneGeometryBatch batches[MAX_BATCHES];
// Batches of a shot's glowing materials (add_object_batches): they cast no shadow (glowing bolts drew dark bars
// on the sea, 1:29). Cleared as each frame's objects are made.
bool glowing_shot_batch[MAX_BATCHES];
// Batches of objects not yet half shown as they fade in (or out): they cast no shadow yet, as the shadow can't fade
// (one coming into sight put its whole shadow down at once).
bool faint_object_batch[MAX_BATCHES];

Mat4 clip_transforms[L3D_MAX_OBJECTS];
Mat4 clip_worlds[L3D_MAX_OBJECTS];  // (and as placed in the world: aligned, leaning)
bool clip_drawn[L3D_MAX_OBJECTS];
ClipSurface clip_surfaces[L3D_MAX_BACKGROUNDS];
int clip_surface_count = 0;

bool clip_log_on(void)
{
	static int on = -1;
	if (on < 0)
		on = SDL_getenv("TYR3D_LOG_CLIP") != NULL;
	return on != 0;
}

// Appends instances and batches for the frame's model objects, grouped by model. colors are the
// frame's palette colours, for palette materials.

// How opaque an object fading in is at its step (L3DObject.appear).
static float appear_alpha(Uint8 step)
{
	return (float)step / (L3D_APPEAR_STEPS + 1);
}

// How much of an object is shown, in steps (object_shown): 0 none, SHOWN_STEPS all.
#define SHOWN_STEPS 8

static int shown_step(int o)
{
	return (int)(object_shown[o] * SHOWN_STEPS + 0.5f);
}

// A model object's transform at the given height (its translation's), on its plane before aligned():
// where it is drawn, turned, scaled and centred (add_object_batches; what would sink is raised,
// after this).
Mat4 object_transform(const L3DObject *object, const LoadedModel *loaded, float height)
{
	const M3DModel *model = &m3d_models[object->model];
	const float scale = (model->size > 0 && loaded->footprint > 0 ? model->size / loaded->footprint : 1.0f) *
	                    (object->scale > 0 ? object->scale : 1.0f);
	const Mat4 chain[] = {
		mat4_translation(object_x(object), height, object_y(object)),
		mat4_rotation(1, -object->yaw),
		mat4_rotation(2, -object->roll),
		mat4_rotation(1, model->yaw),
		mat4_rotation(0, model->pitch),
		mat4_rotation(2, model->roll),
		mat4_scaling(scale),
		// Models authored in game pixels keep their origin (the sprite's centre) on the
		// screen; others are centred on their bounds. Both are centred in height.
		mat4_translation(model->size > 0 ? -loaded->center[0] : 0.0f, model->keep_origin ? 0.0f : -loaded->center[1],
		                 model->size > 0 ? -loaded->center[2] : 0.0f),
	};
	return mat4_chain((int)COUNTOF(chain), chain);
}

// Flame models (M3DModel.flame): TYR3D_FLAME=<share> (0 off) tunes how much of their glowing materials is added.
#define FLAME_ADD 0.25f  // (0.6 burned into a white block; 0.15 thin)
#define FLAME_COVER 0.3f  // of what is behind them (0: a fireball over white clouds was a pale spot, the orange lost)

static float flame_add(void)
{
	static float add = -1.0f;
	if (add < 0.0f)
		add = SDL_getenv("TYR3D_FLAME") != NULL ? SDL_clamp((float)SDL_atof(SDL_getenv("TYR3D_FLAME")), 0.0f, 1.0f) : FLAME_ADD;
	return add;
}

static bool flame_models(void)
{
	return flame_add() > 0.0f;
}

// The player's ship's rim and own light (add_object_batches): the rim's strength at the silhouette, and the share of
// its colours it shows with no light on it.
#define SHIP_RIM 0.55f
#define SHIP_OWN_LIGHT 0.09f
#define SHIP_RIM_DARK 0.9f  // in the levels lit by its lamp alone, which shines ahead of it (ASSASSIN: a shadow in the dark)
#define SHIP_OWN_LIGHT_DARK 0.4f

// Outlines (add_outlines), drawn as copies of the model behind it. The player's ship: a thin cool light with a soft dark
// edge outside it, whatever it flies over (its bronze was lost over SAVARA's islands and THE CORE's rock: the rim light
// alone is in the ship's own colours). The enemies' shots: a soft dark edge, so an orange one is found over lava too.
// Widths in pixels of a 1080-line window. TYR3D_OUTLINES=<light>,<edge>,<shots' edge> sets them (0,0,0: none).
#define SHIP_LINE_LIGHT 1.5f
#define SHIP_LINE_EDGE 2.2f
#define SHIP_BACK 9.0f  // how far behind it, along the view, its copies lie: past its own thickness
#define SHOT_EDGE 3.0f
#define SHOT_EDGE_COVER 95
#define SHOT_BACK 6.0f

typedef struct
{
	const LoadedModel *model;
	Mat4 world;
	DrawGroup group;
	Uint32 key;
} CopiedModel;
#define MAX_COPIED SHOTS_COPIED
static CopiedModel copied_ships[2], copied_shots[SHOTS_COPIED];
static int copied_ship_count = 0, copied_shot_count = 0;

#define FROZEN_FILTER 0x09
#define FROZEN_GLOW 0.45f  // how much of white shines from what is frozen: the rest is its own shading

// Quads of a model's words (M3DModel.text) in the plane of the screen, in model units: its corners' positions, its
// texture's corners and its colours.
typedef struct
{
	float position[3];
	float normal[3];
	float uv[2];
	float tangent[4];
	float color[4];
	float joints[4];
	float weights[4];
} WordVertex;
#define WORD_QUADS 256
static WordVertex word_vertices[WORD_QUADS * 4];
static uint32_t word_indices[WORD_QUADS * 6];

static void word_quad(int *count, const float at[4][2], float height, const float uv[4], const float shade[4][4])
{
	if (*count == WORD_QUADS)
		return;
	const uint32_t v = (uint32_t)*count * 4;
	for (int i = 0; i < 4; ++i)
	{
		WordVertex *w = &word_vertices[v + i];
		*w = (WordVertex){ { at[i][0], height, at[i][1] }, { 0, 1, 0 }, { uv[i == 1 || i == 2 ? 2 : 0], uv[i >= 2 ? 3 : 1] },
		                   { 1, 0, 0, 1 } };
		memcpy(w->color, shade[i], sizeof(w->color));
	}
	const uint32_t corners[6] = { v, v + 1, v + 2, v, v + 2, v + 3 };
	memcpy(&word_indices[*count * 6], corners, sizeof(corners));
	++*count;
}

// A model's words as a mesh, from the font's raster for the size they show at (`points`: the window's points to a game
// pixel): made again when that is another.
static void write_model_text(LoadedModel *loaded, const M3DText *text, float points)
{
	if (!load_text_fonts())
		return;
	float cap = 1;
	for (int i = 0; i < text->count; ++i)
		cap = SDL_max(cap, text->pieces[i].word[0] != '\0' ? text->pieces[i].size : 0);
	const TextRaster *raster = text_raster_for(TEXT_LARGE, cap * points / text_cap[TEXT_LARGE]);
	BTBHGPUTexture *atlas = btbh_gpu_font_atlas(raster->font);
	if (loaded->text != NULL && loaded->text_atlas == atlas)
		return;
	float top[3], bottom[3];
	for (int k = 0; k < 3; ++k)
	{
		top[k] = srgb_to_linear(text->top[k]);
		bottom[k] = srgb_to_linear(text->bottom[k]);
	}
	const BTBHGPUFontGlyph *stem = &raster->glyphs['I' - 32];  // (its middle is solid: the lines' texture)
	const float su = (stem->u0 + stem->u1) / 2, sv = (stem->v0 + stem->v1) / 2;
	int quads = 0;
	for (int pass = 0; pass < 5; ++pass)  // a dark outline (the words four times, a little off each way), then the words
	{
		// (At the height of the model's middle: beside it, as the slanted camera sees it.)
		const bool outline = pass < 4;
		const float height = loaded->center[1] + 0.5f + 0.05f * pass;
		for (int i = 0; i < text->count; ++i)
		{
			const M3DTextPiece *p = &text->pieces[i];
			const float off = outline ? (p->word[0] != '\0' ? p->size * 0.09f : p->size * 0.4f) : 0.0f;
			const float dx = (pass & 1) ? off : -off, dy = (pass & 2) ? off : -off;
			float shade[4][4];
			for (int c = 0; c < 4; ++c)
				for (int k = 0; k < 4; ++k)
					shade[c][k] = k == 3 ? (outline ? 0.6f : 1.0f) : outline ? 0.0f : c < 2 ? top[k] : bottom[k];
			if (p->word[0] == '\0')
			{
				const float along_x = p->x1 - p->x, along_y = p->y1 - p->y;
				const float length = SDL_max(sqrtf(along_x * along_x + along_y * along_y), 0.01f);
				const float ax = along_x / length * p->size / 2, ay = along_y / length * p->size / 2;  // (its ends square)
				const float x0 = p->x - ax + dx, y0 = p->y - ay + dy, x1 = p->x1 + ax + dx, y1 = p->y1 + ay + dy;
				const float at[4][2] = { { x0 + ay, y0 - ax }, { x1 + ay, y1 - ax }, { x1 - ay, y1 + ax }, { x0 - ay, y0 + ax } };
				word_quad(&quads, at, height, (const float[4]){ su, sv, su, sv }, shade);
				continue;
			}
			const float scale = p->size / text_cap[TEXT_LARGE], drawn_scale = scale / raster->scale;
			float pen = p->x - text_width(TEXT_LARGE, p->word, p->size) / 2 + dx;
			const float feet = p->y + p->size / 2 + dy;
			for (const char *c = p->word; *c != '\0'; ++c)
			{
				const BTBHGPUFontGlyph *g = text_glyph(TEXT_LARGE, *c);
				if (g == NULL)
					continue;
				const BTBHGPUFontGlyph *drawn = &raster->glyphs[g - text_glyphs[TEXT_LARGE]];
				if (*c != ' ' && drawn->width > 0 && drawn->height > 0)
				{
					const float x0 = pen + drawn->offset_x * drawn_scale, y0 = feet + drawn->offset_y * drawn_scale;
					const float x1 = x0 + drawn->width * drawn_scale, y1 = y0 + drawn->height * drawn_scale;
					const float at[4][2] = { { x0, y0 }, { x1, y0 }, { x1, y1 }, { x0, y1 } };
					word_quad(&quads, at, height, (const float[4]){ drawn->u0, drawn->v0, drawn->u1, drawn->v1 }, shade);
				}
				pen += g->advance * scale;
			}
		}
	}
	if (loaded->text != NULL)
		btbh_gpu_custom_mesh_destroy(loaded->text);
	loaded->text = NULL;
	loaded->text_atlas = atlas;
	if (quads == 0)
		return;
	BTBHGPUCustomMeshReport report;
	loaded->text = btbh_gpu_window_custom_mesh_create(window, word_vertices, quads * 4 * sizeof(WordVertex), quads * 4,
	                                                  word_indices, quads * 6, &report);
	if (loaded->text == NULL)
		fprintf(stderr, "warning: no mesh of a model's words: %s\n", report.message);
}

// A model to draw, or one that is words alone (its file "none").
static LoadedModel *drawn_model(int index)
{
	LoadedModel *loaded = get_model(index);
	return loaded != NULL ? loaded : m3d_models[index].text != 0 ? &loaded_models[index] : NULL;
}

// (ground: what stands on the ground under solids alone, DRAW_UNDER_SOLIDS, called first; then the rest)
void add_object_batches(const L3DFrame *frame, const Uint32 colors[256], bool ground, int *instance_count,
                               int *batch_count)
{
	static int boxes = -1;  // (TYR3D_LOG_OBJECTS: rgpu_object_box)
	if (boxes < 0)
		boxes = SDL_getenv("TYR3D_LOG_OBJECTS") != NULL;
	const bool clip_log = clip_log_on() || boxes;
	if (ground)
	{
		sync_model_cache();
		memset(glowing_shot_batch, 0, sizeof(glowing_shot_batch));
		memset(faint_object_batch, 0, sizeof(faint_object_batch));
		copied_ship_count = copied_shot_count = 0;
		if (clip_log)
			memset(clip_drawn, 0, sizeof(clip_drawn));
	}

	for (int model_index = 0; model_index < m3d_model_count; ++model_index)
	{
		// Objects of the model in each state (sprite filter, ghost, fading in) share batches.
		bool done[L3D_MAX_OBJECTS] = { false };
		for (int f = 0; f < frame->object_count; ++f)
		{
			const L3DObject *state = &frame->objects[f];
			const DrawGroup group = draw_group(state->layer, state->phase);
			if (done[f] || state->model != model_index || (group == DRAW_UNDER_SOLIDS) != ground)
				continue;

			const int first_instance = *instance_count;
			LoadedModel *loaded = drawn_model(model_index);
			for (int o = f; o < frame->object_count; ++o)
			{
				const L3DObject *object = &frame->objects[o];
				if (done[o] || object->model != model_index || object->filter != state->filter || object->ghost != state->ghost ||
				    object->appear != state->appear || shown_step(o) != shown_step(f) ||
				    object_covered[o] != object_covered[f] || player_ship(object) != player_ship(state) ||
				    draw_group(object->layer, object->phase) != group)
					continue;
				done[o] = true;
				if (loaded == NULL || *instance_count >= MAX_INSTANCES || shown_step(o) == 0)
					continue;

				const M3DModel *model = &m3d_models[model_index];
				const float height = object_bases[o] + object->height + object_lifts[o];
				Mat4 transform = object_transform(object, loaded, height);
				if (object->standin == L3D_STANDIN_PLACEHOLDER)  // (a wreck's place, until it has a model)
					for (int k = 1; k < 12; k += 4)
						transform.m[k] *= STANDIN_SLUMP;
				if (object_squash[o] != 1.0f)
				{
					for (int k = 1; k < 12; k += 4)
						transform.m[k] *= object_squash[o];
					transform.m[13] = height + (transform.m[13] - height) * object_squash[o];
				}
				// Nothing sinks into the ground: models centred on their layer's height (items on
				// the ground enemies' layer) are lifted by what their turned bounds reach below it
				// (the ground under them: as high above it as they would stand above a flat ground).
				const float reach = fabsf(transform.m[1]) * loaded->half[0] + fabsf(transform.m[5]) * loaded->half[1] +
				                    fabsf(transform.m[9]) * loaded->half[2];
				if (!model->keep_origin && height - reach < 0.3f + object_lifts[o])
					transform.m[13] += 0.3f + object_lifts[o] - (height - reach);
				const Mat4 world = object_world(o, &transform);
				write_instance_world(instances + *instance_count * 24, &world,
				                     object->standin == L3D_STANDIN_PLACEHOLDER ? STANDIN_SHADE : 1.0f);
				if (object->key != 0)  // (FSR 3's motion: its model's centre's)
				{
					const float *c = loaded->center, *m = world.m;
					const float centre[3] = { m[0] * c[0] + m[4] * c[1] + m[8] * c[2] + m[12],
					                          m[1] * c[0] + m[5] * c[1] + m[9] * c[2] + m[13],
					                          m[2] * c[0] + m[6] * c[1] + m[10] * c[2] + m[14] };
					motion_key_point(instances + *instance_count * 24, MOTION_OBJECT, object->key, centre);
				}
				++*instance_count;
				if (loaded->gpu != NULL && !object->ghost && object->appear == 0 && shown_step(o) == SHOWN_STEPS)
				{
					if (player_ship(object) && copied_ship_count < (int)COUNTOF(copied_ships))
						copied_ships[copied_ship_count++] = (CopiedModel){ loaded, world, group, object->key };
					else if (object->key >> 16 == L3D_KEY_ENEMY_SHOT >> 16 && copied_shot_count < SHOTS_COPIED)
						copied_shots[copied_shot_count++] = (CopiedModel){ loaded, world, group, object->key };
				}
				if (clip_log)  // (where it is drawn)
				{
					clip_transforms[o] = transform;
					clip_worlds[o] = world;
					clip_drawn[o] = true;
				}
			}

			const int count = *instance_count - first_instance;
			if (count == 0 || loaded == NULL)
				continue;

			// How opaque the words on it are (as it fades below).
			const float written = (state->ghost ? 0.5f : 1.0f) * (state->appear != 0 ? appear_alpha(state->appear) : 1.0f) *
			                      shown_step(f) / SHOWN_STEPS;
			if (m3d_models[model_index].text != 0 && *batch_count < MAX_BATCHES)
			{
				float x0, y0, x1, y1;
				const bool seen = rgpu_playfield_to_window(state->x, state->y, &x0, &y0) &&
				                  rgpu_playfield_to_window(state->x + 10, state->y, &x1, &y1);
				write_model_text(loaded, &m3d_texts[m3d_models[model_index].text - 1], seen ? SDL_max(fabsf(x1 - x0) / 10, 1.0f) : 4);
				if (loaded->text != NULL)
				{
					BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
					init_batch(b);
					b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
					b->custom_mesh = loaded->text;
					set_draw_group(b, group);
					b->first_instance = first_instance;
					b->instance_count = count;
					b->albedo_texture = loaded->text_atlas;
					b->albedo_alpha = (Uint8)(255 * written);
					b->unlit_enabled = 1;
					b->transparency_enabled = 1;
					glowing_shot_batch[b - batches] = true;  // (no shadow)
				}
			}
			if (loaded->gpu == NULL)
				continue;

			const uint32_t material_count = loaded->material_count > 0 ? loaded->material_count : 1;
			for (uint32_t m = 0; m < material_count && *batch_count < MAX_BATCHES; ++m)
			{
				BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
				init_batch(b);
				b->kind = BTBH_GPU_SCENE_GEOMETRY_MODEL;
				b->model = loaded->gpu;
				set_draw_group(b, group);
				b->first_instance = first_instance;
				b->instance_count = count;
				if (loaded->material_count > 0)
				{
					const BTBHGPUModelMaterialInfo *info = &loaded->materials[m];
					b->material_slot = (int32_t)m;
					b->albedo_texture = info->albedo_texture;
					b->albedo_red = info->albedo_red;
					b->albedo_green = info->albedo_green;
					b->albedo_blue = info->albedo_blue;
					b->albedo_alpha = info->albedo_alpha;
					b->normal_texture = info->normal_texture;
					b->orm_texture = info->orm_texture;
					b->normal_scale = info->normal_scale;
					b->occlusion = info->occlusion;
					b->roughness = info->roughness;
					b->metalness = info->metalness;
					b->emission_texture = info->emission_texture;
					b->emission_red = info->emission_red;
					b->emission_green = info->emission_green;
					b->emission_blue = info->emission_blue;
					b->emission_alpha = info->emission_alpha;
					b->emission_energy = info->emission_energy;
					if (loaded->palette_index[m] >= 0)
					{
						// Palette materials take the sprite filter as the sprite does: index = filter | shade.
						// (The lava's averages and rounds down: a shade darker.)
						const int shade = loaded->palette_index[m] & 0x0f;
						const int index = state->filter == L3D_LAVA_FILTER ? (state->filter & 0xf0) | SDL_max(shade - 1, 0)
						                  : state->filter != 0             ? state->filter | shade
						                                                   : loaded->palette_index[m];
						const Uint8 *c = (const Uint8 *)&colors[index];
						b->albedo_red = palette_albedo(c[0]);
						b->albedo_green = palette_albedo(c[1]);
						b->albedo_blue = palette_albedo(c[2]);
						palette_emission_of(b, c, loaded->palette_index[m]);
						if (loaded->water[m] && water_shade(c) && settings3d.effects)
						{
							b->unlit_enabled = 1;  // (as the ground's water: the procedural water lights itself)
							b->emission_red = b->emission_green = b->emission_blue = 0;
							set_glints(b, white_texture);
							b->surface_parameters1[3] = 0.6f;  // (the curtain's own shading: its gaps darker)
						}
					}
				}
				// Frozen by the Ice Beam (tyrian2.c's filter): white, as the sprite's brightest greys, whatever the light and the
				// material. That it is white says it can't fire.
				if (state->filter == FROZEN_FILTER && b->emission_texture == NULL)
				{
					b->emission_red = 214;
					b->emission_green = 224;
					b->emission_blue = 236;
					b->emission_energy = FROZEN_GLOW;
				}
				if (b->albedo_alpha < 255)  // see-through materials (glass)
					b->transparency_enabled = 1;
				else if (m < COUNTOF(loaded->flat) && loaded->flat[m])
					b->roughness = flat_roughness(b);
				// The player's ship reads against whatever is under it, in whatever light: a rim in its own colours, a
				// little lighter, and a faint light of its own (the QA report of 2026-12-19: in ICESECRET's and
				// Camanis's shadows it lost its gold and its outline, where the 2D ship stays as bright as anywhere).
				if (player_ship(state) && !state->ghost && !b->transparency_enabled && settings3d.effects)
				{
					b->surface_variant = BTBH_GPU_SCENE_SURFACE_RIM;
					b->surface_parameters0[0] = 0.12f + 0.88f * srgb_to_linear(b->albedo_red);
					b->surface_parameters0[1] = 0.12f + 0.88f * srgb_to_linear(b->albedo_green);
					b->surface_parameters0[2] = 0.12f + 0.88f * srgb_to_linear(b->albedo_blue);
					const bool dark = starShowVGASpecialCode == 2 && processorType >= 2 && dark_lighting();
					b->surface_parameters0[3] = dark ? SHIP_RIM_DARK : SHIP_RIM;
					b->surface_parameters1[0] = dark ? SHIP_OWN_LIGHT_DARK : SHIP_OWN_LIGHT;
				}
				glowing_shot_batch[b - batches] =
					SDL_strncmp(m3d_models[model_index].name, "shot_", 5) == 0 &&
					(b->emission_texture != NULL || b->emission_red + b->emission_green + b->emission_blue > 0) &&
					b->emission_energy > 0.0f;
				// A flame model's glowing materials (FLAME_ADD of them) added to what is behind, FLAME_COVER of it covered:
				// fire as glowing gas rather than opaque lumps (TYR3D_FLAME=0: as the others).
				if (m3d_models[model_index].flame && flame_models() &&
				    (b->emission_texture != NULL || b->emission_red + b->emission_green + b->emission_blue > 0))
				{
					b->transparency_enabled = 1;
					b->blend_mode = BTBH_GPU_SCENE_BLEND_PREMULTIPLIED_ALPHA;
					b->albedo_red = (Uint8)(b->albedo_red * flame_add());
					b->albedo_green = (Uint8)(b->albedo_green * flame_add());
					b->albedo_blue = (Uint8)(b->albedo_blue * flame_add());
					b->emission_energy *= flame_add();
					b->albedo_alpha = (Uint8)(b->albedo_alpha * FLAME_COVER);
				}
				if (state->ghost)
				{
					b->transparency_enabled = 1;
					b->albedo_alpha = (Uint8)(b->albedo_alpha / 2);
				}
				// Fading (in, out, a ghost): only the faces towards the camera, or the model's far side and insides
				// show through it (1:21's launcher fading in read as a glass box).
				if (state->ghost || state->appear != 0 || shown_step(f) < SHOWN_STEPS)
					b->cull_mode = BTBH_GPU_SCENE_CULL_BACK;
				if (state->appear != 0)
				{
					b->transparency_enabled = 1;
					b->albedo_alpha = (Uint8)(b->albedo_alpha * appear_alpha(state->appear));
					b->emission_energy *= appear_alpha(state->appear);
				}
				if (shown_step(f) < SHOWN_STEPS)
				{
					const float shown = (float)shown_step(f) / SHOWN_STEPS;
					b->transparency_enabled = 1;
					b->albedo_alpha = (Uint8)(b->albedo_alpha * shown);
					b->emission_energy *= shown;
				}
				faint_object_batch[b - batches] = (state->appear != 0 && appear_alpha(state->appear) < 0.5f) ||
				                                  shown_step(f) < SHOWN_STEPS / 2 || object_covered[f];
			}
		}
	}
}

// Where an object of the frame drawn last is in the window, as shares of it: left, top, right, bottom (TYR3D_LOG_OBJECTS).
bool rgpu_object_box(int o, float box[4])
{
	if (o < 0 || o >= l3d_frame.object_count || !clip_drawn[o] || !shown_view.valid)
		return false;
	const LoadedModel *loaded = drawn_model(l3d_frame.objects[o].model);
	if (loaded == NULL)
		return false;
	const Mat4 to_clip = mat4_mul(&shown_view.camera.view_projection, &clip_worlds[o]);
	box[0] = box[1] = 1e9f;
	box[2] = box[3] = -1e9f;
	for (int c = 0; c < 8; ++c)
	{
		const float p[3] = { loaded->center[0] + ((c & 1) ? 1 : -1) * loaded->half[0],
		                     loaded->center[1] + ((c & 2) ? 1 : -1) * loaded->half[1],
		                     loaded->center[2] + ((c & 4) ? 1 : -1) * loaded->half[2] };
		const float *m = to_clip.m;
		const float w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15];
		if (w <= 0)
			return false;
		const float x = 0.5f + 0.5f * (m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w;
		const float y = 0.5f - 0.5f * (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w;
		box[0] = SDL_min(box[0], x);
		box[1] = SDL_min(box[1], y);
		box[2] = SDL_max(box[2], x);
		box[3] = SDL_max(box[3], y);
	}
	return true;
}

// Copies of the listed models round each in one colour, behind it: each moved a little its own way across the view, from
// inner to outer pixels of a 1080-line window off (the odd ones all the way, the even ones half: seen through, they thin
// out over the width), and all of them back along it, so that the model covers them but for what stands out past its
// silhouette. A batch for each model and draw group. Drawn with the see-through things, before the smoke and the fire.
static void add_copies(const CopiedModel *list, int count, const Camera3D *camera, float wide, int copies, float inner, float outer,
                       float behind, const Uint8 rgba[4], Uint32 pass, int *instance_count, int *batch_count)
{
	bool done[MAX_COPIED] = { false };
	const float nx = fabsf(camera->ndc_scale[0]) * wide, ny = fabsf(camera->ndc_scale[1]);
	for (int f = 0; f < count; ++f)
	{
		if (done[f] || *batch_count >= MAX_BATCHES)
			continue;
		const int first = *instance_count;
		for (int n = f; n < count; ++n)
		{
			const CopiedModel *item = &list[n];
			if (done[n] || item->model != list[f].model || item->group != list[f].group)
				continue;
			done[n] = true;
			const float *c = item->model->center, *m = item->world.m;
			float distance = 0;
			for (int i = 0; i < 3; ++i)
				distance += (m[i] * c[0] + m[4 + i] * c[1] + m[8 + i] * c[2] + m[12 + i] - camera->position[i]) * camera->forward[i];
			if (distance <= 1.0f || *instance_count + copies > MAX_INSTANCES)
				continue;
			// (World units a 1080th of the window's height covers there, across the view and up it.)
			const float pixel = 2.0f * distance / 1080.0f, back = 1.0f + behind / distance;
			const float across = pixel * camera->tan_half[0] / (camera->sideways ? ny : nx);
			const float up = pixel * camera->tan_half[1] / (camera->sideways ? nx : ny);
			for (int k = 0; k < copies; ++k)
			{
				const float width = inner + (outer - inner) * ((k & 1) ? 1.0f : 0.5f), angle = 2.0f * (float)M_PI * k / copies;
				const float dx = cosf(angle) * width * across, dy = sinf(angle) * width * up;
				Mat4 world = item->world;
				for (int i = 0; i < 3; ++i)
				{
					// (Back along the view: larger about the camera, so its picture stays as large.)
					world.m[12 + i] += camera->right[i] * dx + camera->up[i] * dy;
					world.m[12 + i] = camera->position[i] + (world.m[12 + i] - camera->position[i]) * back;
					for (int a = 0; a < 3; ++a)
						world.m[a * 4 + i] *= back;
				}
				float *instance = instances + *instance_count * 24;
				write_instance_world(instance, &world, 1.0f);
				const float *w = world.m;
				const float centre[3] = { w[0] * c[0] + w[4] * c[1] + w[8] * c[2] + w[12],
				                          w[1] * c[0] + w[5] * c[1] + w[9] * c[2] + w[13],
				                          w[2] * c[0] + w[6] * c[1] + w[10] * c[2] + w[14] };
				motion_key_point(instance, MOTION_COPY, item->key << 8 | pass << 5 | (Uint32)k, centre);
				++*instance_count;
			}
		}
		if (*instance_count == first)
			continue;
		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_MODEL;
		b->model = list[f].model->gpu;
		set_draw_group(b, list[f].group);
		b->first_instance = first;
		b->instance_count = *instance_count - first;
		b->albedo_texture = white_texture;
		b->albedo_red = rgba[0];
		b->albedo_green = rgba[1];
		b->albedo_blue = rgba[2];
		b->albedo_alpha = rgba[3];
		b->unlit_enabled = 1;
		b->transparency_enabled = 1;
		b->cull_mode = BTBH_GPU_SCENE_CULL_BACK;
	}
}

// What must be found at a glance, over any ground: the player's ship, and the shots that hurt it.
void add_outlines(const Camera3D *camera, float window_w, float window_h, int *instance_count, int *batch_count)
{
	static float light = -1.0f, edge = SHIP_LINE_EDGE, shot = SHOT_EDGE;
	if (light < 0.0f)
	{
		light = SHIP_LINE_LIGHT;
		if (SDL_getenv("TYR3D_OUTLINES") != NULL)
			(void)sscanf(SDL_getenv("TYR3D_OUTLINES"), "%f,%f,%f", &light, &edge, &shot);
		light = SDL_clamp(light, 0.0f, 20.0f);
	}
	const float wide = window_w / window_h;
	static const Uint8 shot_edge[4] = { 0, 0, 0, SHOT_EDGE_COVER }, ship_edge[4] = { 0, 0, 0, 70 };
	static const Uint8 ship_light[2][4] = { { 135, 200, 255, 105 }, { 255, 205, 110, 105 } };  // (the second player's: gold)
	if (shot > 0.0f)
		add_copies(copied_shots, copied_shot_count, camera, wide, SHOT_COPIES, 0, shot, SHOT_BACK, shot_edge, 0, instance_count, batch_count);
	for (int s = 0; s < copied_ship_count && light > 0.0f; ++s)
	{
		const CopiedModel *ship = &copied_ships[s];
		if (edge > 0.0f)
			add_copies(ship, 1, camera, wide, SHIP_EDGE_COPIES, light, light + edge, SHIP_BACK, ship_edge, 1, instance_count, batch_count);
		// (Even all round: both rings of it at its width.)
		add_copies(ship, 1, camera, wide, SHIP_LIGHT_COPIES, light, light, SHIP_BACK, ship_light[ship->key == L3D_KEY_PLAYER + 4], 2,
		           instance_count, batch_count);
	}
}

/* --- Volumetric sprites -------------------------------------------------------------------- */

#define MAX_VOLUME_SHEETS 12

static VolumeSheet volume_sheets[MAX_VOLUME_SHEETS];
static unsigned int volume_generation = 0;

// The GPU objects are owned by the window and released with it.
void forget_volume_sheets(void)
{
	memset(volume_sheets, 0, sizeof(volume_sheets));
}

static void release_volume_sheet(VolumeSheet *entry)
{
	for (int s = 0; s < V3D_STYLE_COUNT; ++s)
		for (int l = 0; l < 2; ++l)
			for (int o = 0; o < 16; ++o)
				for (int i = 0; i <= SHEET_SPRITES; ++i)
					if (entry->meshes[s][l][o][i] != NULL)
						btbh_gpu_custom_mesh_destroy(entry->meshes[s][l][o][i]);
	if (entry->texture != NULL)
		btbh_gpu_texture_destroy(entry->texture);
	for (size_t f = 0; f < COUNTOF(entry->filtered); ++f)
		if (entry->filtered[f].texture != NULL)
			btbh_gpu_texture_destroy(entry->filtered[f].texture);
	memset(entry, 0, sizeof(*entry));
}

// The sheet's texture with a sprite filter applied, as blit_sprite2_filter colours it.
BTBHGPUTexture *filtered_volume_texture(VolumeSheet *entry, const Uint32 colors[256], Uint32 colors_hash, Uint8 filter)
{
	if (filter == 0)
		return entry->texture;
	size_t slot = 0;
	for (size_t f = 0; f < COUNTOF(entry->filtered); ++f)
	{
		if (entry->filtered[f].filter == filter && entry->filtered[f].texture != NULL)
		{
			slot = f;
			if (entry->filtered[f].colors_hash == colors_hash)
				return entry->filtered[f].texture;
			break;
		}
		if (entry->filtered[f].filter == 0)
			slot = f;
	}
	static Uint32 rgba[V3D_ATLAS_W * V3D_ATLAS_H];
	for (int i = 0; i < V3D_ATLAS_W * V3D_ATLAS_H; ++i)
		rgba[i] = entry->cover[i] ? colors[(filter & 0xf0) | (entry->indices[i] & 0x0f)] : 0;
	if (entry->filtered[slot].texture == NULL)
	{
		BTBHGPUTextureReport report;
		entry->filtered[slot].texture = btbh_gpu_window_texture_create_rgba8_ex(window, (const uint8_t *)rgba, V3D_ATLAS_W,
			V3D_ATLAS_H, 0, BTBH_GPU_TEXTURE_FILTER_NEAREST, BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, &report);
		if (entry->filtered[slot].texture == NULL)
			return entry->texture;
	}
	else
	{
		btbh_gpu_texture_update_rgba8(entry->filtered[slot].texture, (const uint8_t *)rgba, 0, 0, V3D_ATLAS_W, V3D_ATLAS_H);
	}
	entry->filtered[slot].filter = filter;
	entry->filtered[slot].colors_hash = colors_hash;
	return entry->filtered[slot].texture;
}

Uint32 hash_colors(const Uint32 colors[256])
{
	Uint32 hash = 2166136261u;
	const Uint8 *bytes = (const Uint8 *)colors;
	for (int i = 0; i < 256 * 4; ++i)
		hash = (hash ^ bytes[i]) * 16777619u;
	return hash;
}

VolumeSheet *get_volume_sheet(const Sprite2_array *sheet, const Uint32 colors[256], Uint32 colors_hash)
{
	// Sheets are reloaded between levels; drop everything decoded from old data.
	if (volume_generation != sprite2_generation)
	{
		for (int i = 0; i < MAX_VOLUME_SHEETS; ++i)
			if (volume_sheets[i].data != NULL)
				release_volume_sheet(&volume_sheets[i]);
		volume_generation = sprite2_generation;
	}
	if (sheet == NULL || sheet->data == NULL)
		return NULL;

	VolumeSheet *entry = NULL;
	for (int i = 0; i < MAX_VOLUME_SHEETS && entry == NULL; ++i)
		if (volume_sheets[i].data == sheet->data)
			entry = &volume_sheets[i];
	if (entry == NULL)
	{
		for (int i = 0; i < MAX_VOLUME_SHEETS && entry == NULL; ++i)
			if (volume_sheets[i].data == NULL)
				entry = &volume_sheets[i];
		if (entry == NULL)
		{
			entry = &volume_sheets[0];
			release_volume_sheet(entry);
		}
		entry->data = sheet->data;
		v3d_decode_sheet(sheet, entry->indices, entry->cover);
	}

	if (entry->texture == NULL || entry->colors_hash != colors_hash)
	{
		static Uint32 rgba[V3D_ATLAS_W * V3D_ATLAS_H];
		for (int i = 0; i < V3D_ATLAS_W * V3D_ATLAS_H; ++i)
			rgba[i] = entry->cover[i] ? colors[entry->indices[i]] : 0;
		if (entry->texture == NULL)
		{
			BTBHGPUTextureReport report;
			entry->texture = btbh_gpu_window_texture_create_rgba8_ex(window, (const uint8_t *)rgba, V3D_ATLAS_W, V3D_ATLAS_H, 0,
				BTBH_GPU_TEXTURE_FILTER_NEAREST, BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, &report);
			if (entry->texture == NULL)
				fprintf(stderr, "warning: volumetric sprite texture: %s\n", report.message);
		}
		else
		{
			btbh_gpu_texture_update_rgba8(entry->texture, (const uint8_t *)rgba, 0, 0, V3D_ATLAS_W, V3D_ATLAS_H);
		}
		entry->colors_hash = colors_hash;
	}
	return entry->texture != NULL ? entry : NULL;
}

BTBHGPUCustomMesh *get_volume_mesh(VolumeSheet *entry, unsigned int sprite, bool large, int style, Uint8 open)
{
	if (sprite == 0 || sprite > SHEET_SPRITES || style < 0 || style >= V3D_STYLE_COUNT)
		return NULL;
	open &= 15;
	BTBHGPUCustomMesh **mesh = &entry->meshes[style][large][open][sprite];
	if (!entry->mesh_built[style][large][open][sprite])
	{
		entry->mesh_built[style][large][open][sprite] = true;
		static V3DVertex vertices[V3D_MAX_VERTICES];
		static Uint32 indices[V3D_MAX_INDICES];
		int vertex_count = 0;
		const float length = sqrtf(sun_direction[0] * sun_direction[0] + sun_direction[1] * sun_direction[1] +
		                           sun_direction[2] * sun_direction[2]);
		const float light[3] = { -sun_direction[0] / length, -sun_direction[1] / length, -sun_direction[2] / length };
		const int index_count = v3d_build_mesh(entry->indices, entry->cover, sprite, large, (V3DStyle)style, open,
		                                       light, vertices, &vertex_count, indices);
		if (index_count > 0)
		{
			BTBHGPUCustomMeshReport report;
			*mesh = btbh_gpu_window_custom_mesh_create(window, vertices,
				(uint32_t)(vertex_count * sizeof(V3DVertex)), (uint32_t)vertex_count, indices, (uint32_t)index_count, &report);
			if (*mesh == NULL)
				fprintf(stderr, "warning: volumetric sprite mesh: %s\n", report.message);
		}
	}
	return *mesh;
}

/*
 * HD volumes: sheets upscaled 4x (tools/hd_sheets.py, in TYR3D_UPSCALE_DIR/sheets) give the volumes
 * a smooth outline and the upscale's detail (v3d_build_hd_mesh). Their pictures are in the levels'
 * palette: the frame's palette (fades) tints them; filtered sprites and sprites the upscale lacks
 * keep the original pixels. TYR3D_HD=0 turns them off.
 */
#define MAX_HD_SHEETS 24

static HDSheet *hd_sheets[MAX_HD_SHEETS];
static int hd_sheet_count = 0;

static bool hd_enabled(void)
{
	static int enabled = -1;
	if (enabled < 0)
		enabled = SDL_getenv("TYR3D_HD") == NULL || SDL_atoi(SDL_getenv("TYR3D_HD")) != 0;
	return enabled != 0;
}

HDSheet *get_hd_sheet(const Sprite2_array *sheet)
{
	const char *name = v3d_sheet_name(sheet);
	if (name == NULL || !hd_enabled())
		return NULL;
	for (int i = 0; i < hd_sheet_count; ++i)
		if (strcmp(hd_sheets[i]->name, name) == 0)
			return hd_sheets[i]->texture != NULL ? hd_sheets[i] : NULL;
	if (hd_sheet_count == MAX_HD_SHEETS)
		return NULL;
	HDSheet *hd = calloc(1, sizeof(HDSheet));
	if (hd == NULL)
		return NULL;
	hd_sheets[hd_sheet_count++] = hd;
	SDL_strlcpy(hd->name, name, sizeof(hd->name));
	memset(hd->has, -1, sizeof(hd->has));

	char dir[1024], path[1200];
	snprintf(path, sizeof(path), "%s/sheets/%s.hd",
	         tyr3d_resource_dir("TYR3D_UPSCALE_DIR", TYR3D_UPSCALE_DIR, "upscale", dir, sizeof(dir)), name);
	FILE *f = fopen(path, "rb");
	if (f == NULL)
		return NULL;
	Uint8 header[12];
	Uint8 *packed = NULL;
	long packed_size = 0;
	if (fread(header, 1, sizeof(header), f) == sizeof(header) && memcmp(header, "TYHD", 4) == 0)
	{
		fseek(f, 0, SEEK_END);
		packed_size = ftell(f) - (long)sizeof(header);
		fseek(f, (long)sizeof(header), SEEK_SET);
		packed = packed_size > 0 ? malloc((size_t)packed_size) : NULL;
		if (packed != NULL && fread(packed, 1, (size_t)packed_size, f) != (size_t)packed_size)
		{
			free(packed);
			packed = NULL;
		}
	}
	fclose(f);
	if (packed == NULL)
		return NULL;
	Uint32 size_values[2];
	memcpy(size_values, header + 4, sizeof(size_values));
	hd->w = (int)SDL_Swap32LE(size_values[0]);
	hd->h = (int)SDL_Swap32LE(size_values[1]);
	uLongf size = (uLongf)hd->w * (uLongf)hd->h * 4;
	hd->rgba = malloc(size);
	if (hd->rgba == NULL || uncompress(hd->rgba, &size, packed, (uLong)packed_size) != Z_OK || size != (uLongf)hd->w * hd->h * 4)
	{
		free(packed);
		free(hd->rgba);
		hd->rgba = NULL;
		return NULL;
	}
	free(packed);
	BTBHGPUTextureReport report;
	hd->texture = btbh_gpu_window_texture_create_rgba8_ex(window, hd->rgba, (uint32_t)hd->w, (uint32_t)hd->h, 1,
		BTBH_GPU_TEXTURE_FILTER_LINEAR, BTBH_GPU_TEXTURE_WRAP_CLAMP, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, &report);
	if (hd->texture == NULL)
		fprintf(stderr, "warning: HD sheet %s: %s\n", name, report.message);
	else
		printf("hd: %s (%d x %d)\n", path, hd->w, hd->h);
	return hd->texture != NULL ? hd : NULL;
}

// The GPU objects go with the window; the pictures stay.
void forget_hd_sheets(void)
{
	for (int i = 0; i < hd_sheet_count; ++i)
	{
		free(hd_sheets[i]->rgba);
		free(hd_sheets[i]);
	}
	hd_sheet_count = 0;
}

BTBHGPUCustomMesh *get_hd_mesh(HDSheet *hd, unsigned int sprite, bool large, int style, Uint8 open)
{
	if (sprite == 0 || sprite > SHEET_SPRITES || style < 0 || style >= V3D_STYLE_COUNT)
		return NULL;
	if (hd->has[sprite][large] < 0)
		hd->has[sprite][large] = (Sint8)v3d_hd_has_sprite(hd->rgba, hd->w, hd->h, sprite, large);
	if (!hd->has[sprite][large])
		return NULL;
	open &= 15;
	BTBHGPUCustomMesh **mesh = &hd->meshes[style][large][open][sprite];
	if (!hd->mesh_built[style][large][open][sprite])
	{
		hd->mesh_built[style][large][open][sprite] = true;
		static V3DVertex vertices[V3D_HD_MAX_VERTICES];
		static Uint32 indices[V3D_HD_MAX_INDICES];
		int vertex_count = 0;
		const float length = sqrtf(sun_direction[0] * sun_direction[0] + sun_direction[1] * sun_direction[1] +
		                           sun_direction[2] * sun_direction[2]);
		const float light[3] = { -sun_direction[0] / length, -sun_direction[1] / length, -sun_direction[2] / length };
		const int index_count = v3d_build_hd_mesh(hd->rgba, hd->w, hd->h, sprite, large, (V3DStyle)style, open, light,
		                                          vertices, &vertex_count, indices);
		if (index_count > 0)
		{
			BTBHGPUCustomMeshReport report;
			*mesh = btbh_gpu_window_custom_mesh_create(window, vertices, (uint32_t)(vertex_count * sizeof(V3DVertex)),
			                                           (uint32_t)vertex_count, indices, (uint32_t)index_count, &report);
			if (*mesh == NULL)
				fprintf(stderr, "warning: HD volume mesh: %s\n", report.message);
		}
	}
	return *mesh;
}

// How the frame's palette differs from the levels' palette the HD pictures are in, per channel
// (fades to black or white), as a tint.
void hd_tint(const Uint32 colors[256], float tint[3])
{
	const SDL_Color *reference = palettes[pcxpal[3 - 1]];
	float now[3] = { 0, 0, 0 }, then[3] = { 0, 0, 0 };
	for (int i = 0; i < 256; ++i)
	{
		const Uint8 *c = (const Uint8 *)&colors[i];
		now[0] += c[0];
		now[1] += c[1];
		now[2] += c[2];
		then[0] += reference[i].r;
		then[1] += reference[i].g;
		then[2] += reference[i].b;
	}
	for (int k = 0; k < 3; ++k)
		tint[k] = SDL_clamp((now[k] + 1) / (then[k] + 1), 0.0f, 2.0f);
}

void add_volume_batches(const L3DFrame *frame, bool ground, int *instance_count, int *batch_count)
{
	Uint32 colors[256];
	frame_colors(frame, colors);
	const Uint32 colors_hash = hash_colors(colors);
	float tint[3];
	hd_tint(colors, tint);

	bool done[L3D_MAX_OBJECTS] = { false };
	for (int o = 0; o < frame->object_count; ++o)
	{
		const L3DObject *first = &frame->objects[o];
		const DrawGroup group = draw_group(first->layer, first->phase);
		if (done[o] || first->model != L3D_VOLUME || (group == DRAW_UNDER_SOLIDS) != ground)
			continue;

		VolumeSheet *entry = get_volume_sheet(first->sheet, colors, colors_hash);
		BTBHGPUCustomMesh *mesh = NULL;
		HDSheet *hd = first->filter == 0 ? get_hd_sheet(first->sheet) : NULL;
		if (hd != NULL)
			mesh = get_hd_mesh(hd, first->sprite, first->large, first->style, first->open_sides);
		if (mesh == NULL)
		{
			hd = NULL;
			mesh = entry != NULL ? get_volume_mesh(entry, first->sprite, first->large, first->style, first->open_sides) : NULL;
		}

		// All objects showing the same sprite in the same state share one batch.
		const int first_instance = *instance_count;
		for (int p = o; p < frame->object_count; ++p)
		{
			const L3DObject *object = &frame->objects[p];
			if (done[p] || object->model != L3D_VOLUME || object->sheet != first->sheet ||
			    object->sprite != first->sprite || object->large != first->large || object->style != first->style ||
			    object->filter != first->filter || object->ghost != first->ghost || object->open_sides != first->open_sides ||
			    object->appear != first->appear || shown_step(p) != shown_step(o) ||
			    draw_group(object->layer, object->phase) != group)
				continue;
			done[p] = true;
			if (mesh == NULL || *instance_count >= MAX_INSTANCES || shown_step(p) == 0)
				continue;

			const float height = object_bases[p] + object->height + object_lifts[p];
			const Mat4 chain[] = {
				mat4_translation(object_x(object), height, object_y(object)),
				mat4_rotation(1, -object->yaw),
				mat4_rotation(2, -object->roll),
			};
			const Mat4 transform = mat4_chain((int)COUNTOF(chain), chain);
			float *instance = instances + *instance_count * 24;
			const Mat4 world = object_world(p, &transform);
			write_instance_world(instance, &world, 1.0f);
			if (object->key != 0)
				motion_key(instance, MOTION_VOLUME, object->key);
			if (hd != NULL)
				memcpy(instance + 16, tint, sizeof(tint));
			++*instance_count;
		}

		const int count = *instance_count - first_instance;
		if (count == 0 || *batch_count >= MAX_BATCHES)
			continue;

		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = mesh;
		set_draw_group(b, group);
		b->first_instance = first_instance;
		b->instance_count = count;
		b->albedo_texture = hd != NULL ? hd->texture : filtered_volume_texture(entry, colors, colors_hash, first->filter);
		b->unlit_enabled = 1;  // shaded by the mesh's vertex colours (v3d_build_mesh)
		b->alpha_cutoff = hd != NULL ? 0.1f : 0.5f;  // HD: the mesh has the outline
		if (first->ghost)
		{
			b->transparency_enabled = 1;
			b->albedo_alpha = 128;
			b->alpha_cutoff = 0.2f;
		}
		if (first->appear != 0)
		{
			b->transparency_enabled = 1;
			b->albedo_alpha = (Uint8)(b->albedo_alpha * appear_alpha(first->appear));
			b->alpha_cutoff = 0.05f;
		}
		if (shown_step(o) < SHOWN_STEPS)
		{
			b->transparency_enabled = 1;
			b->albedo_alpha = (Uint8)(b->albedo_alpha * shown_step(o) / SHOWN_STEPS);
			b->alpha_cutoff = 0.05f;
		}
	}
}

