/*
 * Tyrian3D: the 3D view's environment: the sky's light, the spotlight, particles, glows and point
 * lights, shadows, post-processing, and present_3d, which draws the frame. Part of the renderer, see
 * render_gpu_internal.h.
 */
#include "render_gpu_internal.h"

/* --- Environment ------------------------------------------------------------------------------ */

// Layer heights increase in draw order by at least this much, so layers of equal nominal height
// don't fight in the depth buffer (with room for the background tiles just below each layer).
#define LAYER_STEP 0.1f

// The models' light: a strong sun and a dim sky, for contrast like the sprites' shading. Energies
// relative to the sky's irradiance (set_environment); TYR3D_LIGHTING=<sun>,<sky> overrides them.
#define SUN_ENERGY 4.0f
#define SKY_FILL 0.3f

static Uint32 spot_rgba[SPOT_W * SPOT_H];

// What the models are lit by besides the sun, and reflect (BTBH's procedural sky IBL): a light
// sky above, a dark ground below. Neutral, so that the models' colours stay the sprites' colours.
// Linear colours.
static const float sky_top[3] = { 0.52f, 0.52f, 0.54f };
static const float sky_horizon[3] = { 0.46f, 0.46f, 0.46f };
static const float ground_horizon[3] = { 0.26f, 0.24f, 0.22f };
static const float ground_bottom[3] = { 0.14f, 0.13f, 0.12f };

// The sky's radiance in a direction, as the model shader computes it (sample_procedural_sky,
// without the sun's disc; both gradient curves are 1).
static void sky_radiance(const float d[3], float out[3])
{
	const float angle = acosf(SDL_clamp(d[1], -1.0f, 1.0f));
	const float half_pi = (float)M_PI / 2;
	const float t = d[1] >= 0 ? 1 - angle / half_pi : (angle - half_pi) / half_pi;
	for (int c = 0; c < 3; ++c)
		out[c] = d[1] >= 0 ? sky_horizon[c] + (sky_top[c] - sky_horizon[c]) * t
		                   : ground_horizon[c] + (ground_bottom[c] - ground_horizon[c]) * t;
}

// The sky's irradiance in the shader's SH9 basis (evaluate_irradiance_sh): the radiance projected
// onto the basis and convolved with the cosine lobe, divided by pi as the shader multiplies the
// irradiance by the albedo directly.
static void sky_irradiance_sh(float sh[27])
{
	memset(sh, 0, 27 * sizeof(float));
	const int rows = 64, columns = 128;
	const float band[9] = { 1, 2.0f / 3, 2.0f / 3, 2.0f / 3, 0.25f, 0.25f, 0.25f, 0.25f, 0.25f };
	for (int i = 0; i < rows; ++i)
	{
		const float theta = (float)M_PI * (i + 0.5f) / rows;
		const float d_area = (float)(M_PI / rows) * (float)(2 * M_PI / columns) * sinf(theta);
		for (int j = 0; j < columns; ++j)
		{
			const float phi = 2 * (float)M_PI * (j + 0.5f) / columns;
			const float d[3] = { sinf(theta) * cosf(phi), cosf(theta), sinf(theta) * sinf(phi) };
			const float x = d[0], y = d[1], z = d[2];
			const float basis[9] = {
				0.2820948f, 0.48860252f * y, 0.48860252f * z, 0.48860252f * x, 1.0925485f * x * y,
				1.0925485f * y * z, 0.31539157f * (3 * z * z - 1), 1.0925485f * x * z, 0.54627424f * (x * x - y * y),
			};
			float radiance[3];
			sky_radiance(d, radiance);
			for (int k = 0; k < 9; ++k)
				for (int c = 0; c < 3; ++c)
					sh[k * 3 + c] += radiance[c] * basis[k] * d_area * band[k];
		}
	}
}

void set_environment(BTBHGPUSceneLighting *lighting)
{
	static float sh[27];
	static bool sh_ready = false;
	if (!sh_ready)
	{
		sky_irradiance_sh(sh);
		sh_ready = true;
	}
	lighting->ibl_enabled = 1;
	memcpy(lighting->irradiance_sh, sh, sizeof(sh));
	lighting->sky_top_red = sky_top[0];
	lighting->sky_top_green = sky_top[1];
	lighting->sky_top_blue = sky_top[2];
	lighting->sky_horizon_red = sky_horizon[0];
	lighting->sky_horizon_green = sky_horizon[1];
	lighting->sky_horizon_blue = sky_horizon[2];
	lighting->ground_horizon_red = ground_horizon[0];
	lighting->ground_horizon_green = ground_horizon[1];
	lighting->ground_horizon_blue = ground_horizon[2];
	lighting->ground_bottom_red = ground_bottom[0];
	lighting->ground_bottom_green = ground_bottom[1];
	lighting->ground_bottom_blue = ground_bottom[2];
	// Reflections of the sky stay dim: the sprites show highlights from the sun, not a mirrored
	// sky, which would grey dark colours. (The irradiance above is the full sky's.)
	lighting->sky_energy = lighting->ground_energy = 0.3f;
	lighting->sky_horizon_curve = lighting->ground_horizon_curve = 1.0f;
	lighting->sun_curve = 1.0f;  // the sun's disc is off (sun_energy 0): the directional light is the sun
}

/*
 * Spotlight levels (starShowVGASpecialCode 2): the game darkens the playfield outside a cone of
 * light that opens up the screen from the player's ship (JE_starShowVGA): inside it full
 * brightness, then an edge 5 pixels wide, and elsewhere a quarter of each colour's shade. The 3D
 * view darkens the whole window the same way with a black overlay, in playfield pixels.
 */
static void build_spotlight(const Layout3D *layout, float window_w, float window_h)
{
	const float scale = layout->playfield[2] / l3d_field_w();
	const float apex_x = player[0].x + 7.0f - l3d_field_x();  // playfield column and row of the cone's apex
	const float apex_y = player[0].y + 12.0f;
	for (int j = 0; j < SPOT_H; ++j)
	{
		const float row = ((j + 0.5f) * window_h / SPOT_H - layout->playfield[1]) / scale;
		for (int i = 0; i < SPOT_W; ++i)
		{
			const float column = ((i + 0.5f) * window_w / SPOT_W - layout->playfield[0]) / scale;
			const float outside = fabsf(column - apex_x) - (apex_y - row);  // pixels outside the cone
			float brightness = 0.25f;
			if (row <= apex_y && outside < 0)
				brightness = 1.0f;
			else if (row <= apex_y && outside < 5)
				brightness = 0.25f + 0.5f * (5 - outside) / 5;
			const Uint8 rgba[4] = { 0, 0, 0, (Uint8)(255 * (1 - brightness)) };
			memcpy(&spot_rgba[j * SPOT_W + i], rgba, sizeof(rgba));
		}
	}
	btbh_gpu_texture_update_rgba8(spot_texture, (const uint8_t *)spot_rgba, 0, 0, SPOT_W, SPOT_H);
}

// Appends the particles (particles3d.h): glowing ones added to what is behind them, fire, smoke and scorch marks
// blended (a scorch mark on water is foam instead, gone in FOAM_FRAMES).
#define FOAM_FRAMES 70.0f
// The fire covers what is behind it, puff over puff, in its own colour (added up, the 24 puffs of a big explosion burned
// white over a pale floor, and a chain of them hid everything): its brightness at birth and at its end, its cover.
#define FIRE_HEAT 0.9f
#define FIRE_COOL 0.45f
#define FIRE_COVER 0.75f

// The player's ship shows through the fire and smoke over it: all the puffs that lie over it cover it SHIP_COVER at
// most together, each thinned the more of it lies over the ship. A boss's chain of blasts stood over the ship as a
// wall of orange with only its engine's flame showing (the critics on TORM, GEM WAR, HARVEST and four more levels,
// 2026-12-19).
#define SHIP_COVER 0.5f
#define SHIP_CLEAR 14.0f  // game pixels between the ship and a puff's edge at which the puff is clear of it
#define SHIP_GLOW 0.6f  // the most the sparks and flashes over it add, in all

// The sparks' streaks (P3D_GLOW): the speed (pixels a tick, across the view) from which they are drawn out, how many
// ticks' way they are long, and at most so many times their size.
#define SPARK_SLOW 0.25f
#define SPARK_STREAK 2.6f
#define SPARK_LONGEST 3.5f

static float particle_cover(const P3DParticle *p, bool space)
{
	float t = SDL_clamp(p->age / p->life, 0.0f, 1.0f);
	if (p->kind == P3D_FIRE)
		t *= t;
	const float cover = (p->color[3] + (p->end_color[3] - p->color[3]) * t) / 255.0f;
	return cover * (p->kind == P3D_FIRE ? FIRE_COVER : space ? 0.4f : 1.0f);
}

// The enemies, the items and the shots too, each: the smoke over one covers it ENEMY_SMOKE at most, the fire ENEMY_FIRE.
// The smoke of the blasts
// before (the game has none: its explosions are gone in a moment) hid beetles, crystals and rocks that the 2D view
// shows plainly, in seven of episode 7's levels (the 2D and 3D views side by side, 2026-12-22).
#define ENEMY_SMOKE 0.3f
#define ENEMY_FIRE 0.6f
#define ENEMY_CLEAR 10.0f

typedef struct
{
	float x, y;
	float keep[2];  // what is left of the smoke's and the fire's cover over it
} CoveredEnemy;
static CoveredEnemy covered_enemies[L3D_MAX_OBJECTS];
static int covered_enemy_count = 0;

// 1 where the enemy at x, y lies well under the puff of that size at px, py, falling to 0 ENEMY_CLEAR past its edge.
static float over_enemy(float x, float y, float px, float py, float size)
{
	const float dx = px - x, dy = py - y, reach = size / 2 + ENEMY_CLEAR;
	if (fabsf(dx) >= reach || fabsf(dy) >= reach)
		return 0.0f;
	const float u = SDL_clamp((reach - sqrtf(dx * dx + dy * dy)) / ENEMY_CLEAR, 0.0f, 1.0f);
	return u * u * (3 - 2 * u);
}

// (What the player must see: enemies, items and shots; not the ship, over_ship's.)
static bool live_enemy(const L3DObject *o)
{
	return o->standin == 0 && !player_ship(o);
}

// (Once a tick: the particles and the enemies move with the game.)
static void find_covered_enemies(const L3DFrame *frame, bool space)
{
	static Uint32 found_at = 0;
	if (found_at == l3d_frame_number + 1)
		return;
	found_at = l3d_frame_number + 1;
	covered_enemy_count = 0;
	static struct { float x, y, size, cover; int fire; } puffs[P3D_MAX_PARTICLES];
	int puff_count = 0;
	for (int i = 0; i < p3d_particle_count; ++i)
	{
		const P3DParticle *p = &p3d_particles[i];
		if ((p->kind != P3D_FIRE && p->kind != P3D_SMOKE) || p->age < 0)
			continue;
		puffs[puff_count].x = p->x;
		puffs[puff_count].y = p->y;
		puffs[puff_count].size = p->size;
		puffs[puff_count].fire = p->kind == P3D_FIRE;
		puffs[puff_count++].cover = particle_cover(p, space);
	}
	for (int n = 0; n < frame->object_count && puff_count > 0; ++n)
	{
		const L3DObject *o = &frame->objects[n];
		if (!live_enemy(o))
			continue;
		float sum[2] = { 0, 0 };
		for (int i = 0; i < puff_count; ++i)
			sum[puffs[i].fire] += over_enemy(o->x, o->y, puffs[i].x, puffs[i].y, puffs[i].size) * puffs[i].cover;
		if (sum[0] <= ENEMY_SMOKE && sum[1] <= ENEMY_FIRE)
			continue;
		CoveredEnemy *c = &covered_enemies[covered_enemy_count++];
		c->x = o->x;
		c->y = o->y;
		c->keep[0] = sum[0] > ENEMY_SMOKE ? ENEMY_SMOKE / sum[0] : 1.0f;
		c->keep[1] = sum[1] > ENEMY_FIRE ? ENEMY_FIRE / sum[1] : 1.0f;
	}
}

// What is left of a puff's cover for the enemies under it.
static float enemies_keep(const P3DParticle *p)
{
	float keep = 1.0f;
	for (int i = 0; i < covered_enemy_count; ++i)
	{
		const CoveredEnemy *c = &covered_enemies[i];
		const float k = c->keep[p->kind == P3D_FIRE];
		if (k < keep)
			keep = SDL_min(keep, 1 - over_enemy(c->x, c->y, p->x, p->y, p->size) * (1 - k));
	}
	return keep;
}

// How much of a live enemy or of the player's ship lies under smoke of that radius round x, y (0 to 1: the plumes'
// volumes, render_gpu_volumes.c).
float craft_under(const L3DFrame *frame, float x, float y, float radius)
{
	float under = 0.0f;
	for (int n = 0; n < frame->object_count && under < 1.0f; ++n)
		if (live_enemy(&frame->objects[n]))
			under = SDL_max(under, over_enemy(frame->objects[n].x, frame->objects[n].y, x, y, radius * 2));
	for (int ship = 0; ship < (twoPlayerMode ? 2 : 1); ++ship)
		if (player[ship].is_alive)
			under = SDL_max(under, over_enemy(player[ship].x + 7.0f, player[ship].y + 7.0f, x, y, radius * 2));
	return under;
}

static float over_ship(const P3DParticle *p, int ship)
{
	const float dx = p->x - (player[ship].x + 7.0f), dy = p->y - (player[ship].y + 7.0f);
	const float u = SDL_clamp(1 - (sqrtf(dx * dx + dy * dy) - p->size / 2) / SHIP_CLEAR, 0.0f, 1.0f);
	return u * u * (3 - 2 * u);
}

// Which of its pictures a puff of fire or smoke shows now (burning_texture, smoking_texture).
static int puff_stage(const P3DParticle *p, float ahead)
{
	return SDL_clamp((int)((p->age + ahead) / p->life * PUFF_STAGES), 0, PUFF_STAGES - 1);
}

static void add_particle_batches(const L3DFrame *frame, bool space, int *instance_count, int *batch_count)
{
	find_covered_enemies(frame, space);
	// What of the fire's and the smoke's cover is left over each ship.
	// (ship_glow: of its sparks and flashes, which add their light: a heap of them was a white knot with a ship in it)
	float ship_keep[2] = { 1, 1 }, ship_glow[2] = { 1, 1 };
	for (int ship = 0; ship < (twoPlayerMode ? 2 : 1); ++ship)
	{
		if (!player[ship].is_alive)
			continue;
		float sum = 0, glow = 0;
		for (int i = 0; i < p3d_particle_count; ++i)
		{
			const P3DParticle *p = &p3d_particles[i];
			if (p->age < 0)
				continue;
			if (p->kind == P3D_FIRE || p->kind == P3D_SMOKE)
				sum += over_ship(p, ship) * particle_cover(p, space);
			else if (p->kind == P3D_GLOW)
				glow += over_ship(p, ship) * particle_cover(p, false) * SDL_min(1.0f, p->size * p->size / (SHIP_CLEAR * SHIP_CLEAR));
		}
		if (sum > SHIP_COVER)
			ship_keep[ship] = SHIP_COVER / sum;
		if (glow > SHIP_GLOW)
			ship_glow[ship] = SHIP_GLOW / glow;
	}
	for (int kind = 0; kind < P3D_KIND_COUNT && *batch_count < MAX_BATCHES; ++kind)
	{
		if (kind == P3D_DEBRIS)
			continue;  // (lit chunks among the objects: add_debris_batch)
		// (Fire and smoke: a batch for each stage of the puffs' pictures, the ones nearest their end first, under the rest.)
		const bool puffs = kind == P3D_FIRE || kind == P3D_SMOKE;
		for (int stage = puffs ? PUFF_STAGES - 1 : 0; stage >= 0 && *batch_count < MAX_BATCHES; --stage)
		{
			const int first = *instance_count;
			for (int i = 0; i < p3d_particle_count && *instance_count < MAX_INSTANCES; ++i)
			{
				const P3DParticle *p = &p3d_particles[i];
				if (p->kind != kind || p->age < 0 || (puffs && puff_stage(p, ahead) != stage))
					continue;
				float t = SDL_clamp(p->age / p->life, 0.0f, 1.0f);
				if (kind == P3D_FIRE)
					t *= t;  // fire stays hot, then cools quickly
				Mat4 transform = mat4_identity();
				transform.m[0] = transform.m[5] = transform.m[10] = p->size;
				bool foam = false;  // a scorch mark on water: foam spreading where the blast hit it, soon gone
				if (kind == P3D_SCORCH && space)
					continue;  // (nothing to burn: it would hang over deep space)
				if (kind == P3D_SCORCH)
				{
					// Lying on the ground, turned its own way (by its life).
					foam = ground_water_at(p->x, p->y + explodeMove * ahead);
					const float since = (p->age + ahead) / FOAM_FRAMES;
					if (foam && (since >= 1))
						continue;
					const float size = foam ? p->size * (0.7f + 0.7f * sqrtf(SDL_max(0.0f, since))) : p->size;
					// (The quad's x and up along the ground.)
					const float angle = p->life * 2.39996f;
					transform.m[0] = cosf(angle) * size;
					transform.m[2] = sinf(angle) * size;
					transform.m[4] = -sinf(angle) * size;
					transform.m[5] = 0;
					transform.m[6] = cosf(angle) * size;
				}
				else if (kind == P3D_RING)
				{
					// Lying on the ground: the quad's up along the screen's down.
					transform.m[5] = 0;
					transform.m[6] = p->size;
				}
				else if (kind == P3D_GLOW)
				{
					// A spark that flies: a streak along its way across the view, the longer the faster, as thin as it is
					// small. (As round dots they looked like the enemies' shots: the orange specks of a blast among them.)
					const Camera3D *view = &shown_view.camera;
					const float way[3] = { p->vx, p->vheight * rgpu_camera.height_scale, p->vy };
					float along = 0, up = 0;
					for (int c = 0; c < 3; ++c)
					{
						along += way[c] * view->right[c];
						up += way[c] * view->up[c];
					}
					const float speed = sqrtf(along * along + up * up);
					if (!p->flash && speed > SPARK_SLOW)
					{
						const float length = p->size + SDL_min(speed * SPARK_STREAK, p->size * SPARK_LONGEST);
						const float width = p->size * SDL_max(0.55f, 1 - 0.3f * (speed - SPARK_SLOW));
						transform.m[0] = along / speed * length;
						transform.m[1] = up / speed * length;
						transform.m[4] = -up / speed * width;
						transform.m[5] = along / speed * width;
					}
				}
				else
				{
					// Puffs turned each their own way (their life is their own random number), slowly turning.
					const float angle = p->life * 2.39996f + (p->age + ahead) * 0.02f;
					transform.m[0] = cosf(angle) * p->size;
					transform.m[1] = sinf(angle) * p->size;
					transform.m[4] = -sinf(angle) * p->size;
					transform.m[5] = cosf(angle) * p->size;
				}
				const float age = SDL_max(0.0f, SDL_min(ahead, p->age + ahead));  // not before it appears
				transform.m[12] = p->x + p->vx * age;
				transform.m[14] = p->y + (p->vy + (p->screen ? 0 : explodeMove)) * age;
				const float height = SDL_max(0.0f, p->height + p->vheight * age) * rgpu_camera.height_scale;
				transform.m[13] = height + (p->air ? l3d_terrain_headroom : stand_lift(transform.m[12], transform.m[14], height, NULL));
				float *instance = instances + *instance_count * 24;
				write_instance(instance, &transform, 1.0f);
				{
					// (FSR 3's motion: at its speed since the last present, or since it appeared)
					const float since = SDL_min(motion_ticks, SDL_max(0.0f, p->age + ahead));
					motion_shift(instance, &transform, p->vx * since, p->vheight * since * rgpu_camera.height_scale,
					             (p->vy + (p->screen ? 0 : explodeMove)) * since);
				}
				for (int c = 0; c < 3; ++c)
					instance[16 + c] = srgb_to_linear((Uint8)(p->color[c] + (p->end_color[c] - p->color[c]) * t));
				instance[19] = (p->color[3] + (p->end_color[3] - p->color[3]) * t) / 255.0f;
				if (kind == P3D_FIRE)
				{
					const float heat = FIRE_HEAT + (FIRE_COOL - FIRE_HEAT) * t;
					for (int c = 0; c < 3; ++c)
						instance[16 + c] *= heat;
					instance[19] *= FIRE_COVER;
				}
				if (space && kind == P3D_SMOKE)
				{
					// In open space smoke thins out pale and blue-grey (dark, it shows as soot over the nebula and the
					// planet far below).
					static const float pale[3] = { 0.36f, 0.39f, 0.46f };
					for (int c = 0; c < 3; ++c)
						instance[16 + c] = instance[16 + c] * 0.25f + pale[c] * 0.75f;
					instance[19] *= 0.4f;
				}
				if (kind == P3D_FIRE || kind == P3D_SMOKE)
				{
					for (int ship = 0; ship < 2; ++ship)
						if (ship_keep[ship] < 1)
							instance[19] *= 1 - over_ship(p, ship) * (1 - ship_keep[ship]);
					instance[19] *= enemies_keep(p);
				}
				else if (kind == P3D_GLOW)
				{
					for (int ship = 0; ship < 2; ++ship)
						if (ship_glow[ship] < 1)
							instance[19] *= 1 - over_ship(p, ship) * (1 - ship_glow[ship]);
				}
				if (foam)
				{
					// White foam, fading as it spreads; on the water.
					const float since = SDL_clamp((p->age + ahead) / FOAM_FRAMES, 0.0f, 1.0f);
					instance[16] = 0.78f;
					instance[17] = 0.86f;
					instance[18] = 0.9f;
					instance[19] = 0.6f * (1 - since) * (1 - since);
					instance[13] += 0.8f;
				}
				else if (kind == P3D_SCORCH)
				{
					// Burnt in at once, holding, then fading in its last third; just above the ground.
					instance[19] = p->color[3] / 255.0f * SDL_min(1.0f, (1 - t) / 0.35f);
					instance[13] += 0.8f;
				}
				++*instance_count;
			}
			if (*instance_count == first)
				continue;

			BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
			init_batch(b);
			b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
			b->custom_mesh = billboard_mesh;
			b->first_instance = first;
			b->instance_count = *instance_count - first;
			b->albedo_texture = kind == P3D_RING ? ring_texture : kind == P3D_GLOW ? particle_texture :
			                    kind == P3D_FIRE ? burning_texture : kind == P3D_SMOKE ? smoking_texture : fire_texture;
			if (puffs)
			{
				b->uv_scale_x = 1.0f / PUFF_COLUMNS;
				b->uv_scale_y = PUFF_COLUMNS / (float)PUFF_STAGES;
				b->uv_offset_x = stage % PUFF_COLUMNS * b->uv_scale_x;
				b->uv_offset_y = stage / PUFF_COLUMNS * b->uv_scale_y;
			}
			b->billboard_mode = kind == P3D_RING || kind == P3D_SCORCH ? BTBH_GPU_SCENE_BILLBOARD_DISABLED
			                                                           : BTBH_GPU_SCENE_BILLBOARD_FRONT;
			b->unlit_enabled = 1;
			b->transparency_enabled = 1;
			const bool blended = kind == P3D_SMOKE || kind == P3D_SCORCH;
			b->blend_mode = blended || kind == P3D_FIRE ? BTBH_GPU_SCENE_BLEND_ALPHA : BTBH_GPU_SCENE_BLEND_ADDITIVE;
			// Fire and light aren't cut by the ground or the models they burst against (as the game
			// draws explosions over everything); smoke and scorch marks are.
			if (!blended)
				b->depth_compare = BTBH_GPU_SCENE_DEPTH_ALWAYS;
		}
	}
}

// The explosions' debris (P3D_DEBRIS): lit chunks, each its own odd shape, tumbling while they fly,
// casting shadows as the objects do; shrinking away at the end of their life, or gone once down on water.
static void add_debris_batch(int *instance_count, int *batch_count)
{
	if (*batch_count >= MAX_BATCHES)
		return;
	const int first = *instance_count;
	for (int i = 0; i < p3d_particle_count && *instance_count < MAX_INSTANCES; ++i)
	{
		const P3DParticle *p = &p3d_particles[i];
		if (p->kind != P3D_DEBRIS || p->age < 0)
			continue;
		const float t = SDL_clamp(p->age / p->life, 0.0f, 1.0f);
		const float size = p->size * (t > 0.8f ? (1 - t) / 0.2f : 1.0f);
		// Its shape (its life is its own random number): a flake or a lump.
		const float u = p->life * 0.618034f - floorf(p->life * 0.618034f);
		// (Flat and uneven, so they read as shards and flakes rather than cubes.)
		const float sx = size * (0.6f + 0.8f * u), sy = size * (0.18f + 0.3f * (1 - u)), sz = size * (0.55f + 0.5f * (1 - u));
		const float age = SDL_max(0.0f, SDL_min(ahead, p->age + ahead));
		// (Down on water it has sunk.)
		if (p->height + p->vheight * age <= 0 && ground_water_at(p->x + p->vx * age, p->y + (p->vy + explodeMove) * age))
			continue;
		const float a = p->turn + (p->height > 0 ? p->spin * age : 0.0f), b = a * 0.73f + u * 3.0f;
		const float ca = cosf(a), sa = sinf(a), cb = cosf(b), sb = sinf(b);
		// Turned about x by a, then about y by b; scaled along its own axes.
		Mat4 transform = mat4_identity();
		transform.m[0] = cb * sx;
		transform.m[1] = 0;
		transform.m[2] = -sb * sx;
		transform.m[4] = sb * sa * sy;
		transform.m[5] = ca * sy;
		transform.m[6] = cb * sa * sy;
		transform.m[8] = sb * ca * sz;
		transform.m[9] = -sa * sz;
		transform.m[10] = cb * ca * sz;
		transform.m[12] = p->x + p->vx * age;
		transform.m[14] = p->y + (p->vy + explodeMove) * age;
		const float height = SDL_max(0.0f, p->height + p->vheight * age) * rgpu_camera.height_scale + sy / 2;
		transform.m[13] = height + (p->air ? l3d_terrain_headroom : stand_lift(transform.m[12], transform.m[14], height, NULL));
		float *instance = instances + *instance_count * 24;
		write_instance(instance, &transform, 1.0f);
		{
			const float since = SDL_min(motion_ticks, SDL_max(0.0f, p->age + ahead));
			motion_shift(instance, &transform, p->vx * since, p->vheight * since * rgpu_camera.height_scale,
			             (p->vy + explodeMove) * since);
		}
		for (int c = 0; c < 3; ++c)
			instance[16 + c] = srgb_to_linear(p->color[c]);
		++*instance_count;
	}
	if (*instance_count == first)
		return;

	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = jukebox_mesh(J3D_BOX);
	b->first_instance = first;
	b->instance_count = *instance_count - first;
	b->albedo_texture = white_texture;
	b->roughness = 0.7f;
	b->metalness = 0.2f;
}

// Shots and items glow (L3DGlow): additive light around each, in its colour, a little above its
// layer.

static void add_glow_batch(const L3DFrame *frame, const Uint32 colors[256], const float *heights, int *instance_count,
                           int *batch_count)
{
	// Two batches: glows in the air face the camera; glows on the ground (its enemies' layer and below) lie flat on it,
	// a little above it: standing up, the ground cut their lower half off in a straight line (4:45's glowing ground
	// enemies sat in orange boxes). Seen from the slanted camera a flat disc is nearly round. A pair for each draw group.
	for (int kind = 0; kind < (DRAW_OPEN + 1) * 2; ++kind)
	{
		const int flat = kind & 1;
		const DrawGroup group = (DrawGroup)(kind / 2);
		const int first = *instance_count;
		for (int g = 0; g < frame->glow_count && *instance_count < MAX_INSTANCES; ++g)
		{
			const L3DGlow *glow = &frame->glows[g];
			const bool on_ground = glow->layer == L3D_GROUND_ENEMY || glow->layer == L3D_GROUND || glow->layer == L3D_BG2_LOW;
			if (on_ground != (flat == 1) || draw_group((L3DLayerType)glow->layer, glow->phase) != group)
				continue;
			Mat4 transform = mat4_identity();
			transform.m[0] = transform.m[5] = transform.m[10] = glow->size;
			transform.m[12] = glow->x + (glow->pointer ? l3d_pointer_lead[0] : glow->vx * ahead);
			transform.m[14] = glow->y + (glow->pointer ? l3d_pointer_lead[1] : glow->vy * ahead);
			// As high as what glows: its layer's height in the game's order, on the ground as drawn.
			const float base = layer_base(frame, heights, (L3DLayerType)glow->layer, glow->phase) + 0.5f +
			                   glow->lift * rgpu_camera.height_scale;
			transform.m[13] = base + (glow->layer == L3D_GROUND_ENEMY ? stand_lift(transform.m[12], transform.m[14], base, NULL) : 0.0f);
			if (flat)
			{
				// (The quad's corner at its origin: centred.)
				transform.m[5] = 1;
				transform.m[12] -= glow->size / 2;
				transform.m[14] -= glow->size / 2;
				transform.m[13] += 0.1f;
			}
			float *instance = instances + *instance_count * 24;
			write_instance(instance, &transform, 1.0f);
			if (!glow->pointer)
				motion_shift(instance, &transform, glow->vx * motion_ticks, 0, glow->vy * motion_ticks);
			const Uint8 *c = glow->has_rgb ? glow->rgb : (const Uint8 *)&colors[glow->color];
			for (int i = 0; i < 3; ++i)
				instance[16 + i] = srgb_to_linear(c[i]) * glow->strength;
			instance[19] = 1.0f;
			++*instance_count;
		}
		if (*instance_count == first || *batch_count >= MAX_BATCHES)
			continue;

		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = flat ? quad_mesh : billboard_mesh;
		set_draw_group(b, group);
		b->first_instance = first;
		b->instance_count = *instance_count - first;
		b->albedo_texture = particle_texture;
		b->billboard_mode = flat ? BTBH_GPU_SCENE_BILLBOARD_DISABLED : BTBH_GPU_SCENE_BILLBOARD_FRONT;
		b->unlit_enabled = 1;
		b->transparency_enabled = 1;
		b->blend_mode = BTBH_GPU_SCENE_BLEND_ADDITIVE;
	}
}

#define MERGE_REACH 0.45f        // lights nearer than this share of the smaller one's radius merge
#define MERGE_ENERGY_MAX 8.0f    // a merged light's energy at most (a dozen shots in a stream don't burn white)

// The point lights a frame takes from its candidates (importance: each one's), written to lighting; returns how many.
int merge_point_lights(BTBHGPUSceneLighting *lighting, const PointLight *candidates, const float *importance,
                              int candidate_count)
{
	// The most important first, lights close together merged into one (a stream of shots, a ring of them: each pixel
	// adds up every light the scene has, so their number is what costs; 32 lights took half the frame), at most
	// max_lights (TYR3D_POINT_LIGHTS) of them. A light within MERGE_REACH of its radius from one taken already joins
	// it: the energy adds up, position and colour weighted by energy, the radius grows to reach both.
	static int max_lights = -1;
	if (max_lights < 0)
		max_lights = SDL_clamp(SDL_getenv("TYR3D_POINT_LIGHTS") != NULL ? SDL_atoi(SDL_getenv("TYR3D_POINT_LIGHTS")) : 12, 0,
		                       BTBH_GPU_SCENE_POINT_LIGHTS);
	static int order[512];
	candidate_count = SDL_min(candidate_count, 512);
	for (int i = 0; i < candidate_count; ++i)
	{
		int at = i;
		while (at > 0 && importance[order[at - 1]] < importance[i])
		{
			order[at] = order[at - 1];
			--at;
		}
		order[at] = i;
	}
	PointLight merged[BTBH_GPU_SCENE_POINT_LIGHTS];
	int count = 0;
	for (int n = 0; n < candidate_count; ++n)
	{
		const PointLight *l = &candidates[order[n]];
		int into = -1;
		for (int m = 0; m < count && into < 0; ++m)
		{
			const float dx = merged[m].position[0] - l->position[0], dz = merged[m].position[2] - l->position[2];
			const float reach = MERGE_REACH * SDL_min(merged[m].radius, l->radius);
			if (dx * dx + dz * dz < reach * reach && fabsf(merged[m].position[1] - l->position[1]) < reach)
				into = m;
		}
		if (into < 0)
		{
			if (count < max_lights)
				merged[count++] = *l;
			continue;
		}
		PointLight *m = &merged[into];
		const float total = m->energy + l->energy, a = m->energy / total, b = l->energy / total;
		const float dx = l->position[0] - m->position[0], dz = l->position[2] - m->position[2];
		for (int c = 0; c < 3; ++c)
		{
			m->position[c] = m->position[c] * a + l->position[c] * b;
			m->color[c] = m->color[c] * a + l->color[c] * b;
		}
		m->radius = SDL_max(m->radius, l->radius) + 0.5f * sqrtf(dx * dx + dz * dz);
		m->energy = SDL_min(total, MERGE_ENERGY_MAX);
	}
	for (int n = 0; n < count; ++n)
	{
		const PointLight *l = &merged[n];
		float *out = lighting->point_lights[n];
		memcpy(out, l->position, 3 * sizeof(float));
		out[3] = l->radius;
		memcpy(out + 4, l->color, 3 * sizeof(float));
		out[7] = l->energy;
	}
	return count;
}

#define BLAST_LIGHT_MAX 6.0f  // about a big blast's own (particles3d.c light())
#define GLOW_LIGHT_MAX 3.2f   // a third more than one shot's (GLOW_LIGHT_ENERGY); TYR3D_GLOW_LIGHT_MAX=<n> to compare

static void add_explosion_lights(BTBHGPUSceneLighting *lighting, const L3DFrame *frame, const Uint32 colors[256],
                                 bool glow_lights)
{
	enum { MAX_CANDIDATES = 512 };
	static PointLight candidates[MAX_CANDIDATES];
	static float importance[MAX_CANDIDATES];
	int candidate_count = 0;

	for (int i = 0; i < p3d_light_count && candidate_count < MAX_CANDIDATES; ++i)
	{
		const P3DLight *l = &p3d_lights[i];
		float energy = p3d_light_energy(l, ahead);
		if (energy <= 0.02f)
			continue;
		// A chain of blasts lights a place together no more than one does (added up, a pale floor burned white).
		float together = energy;
		for (int j = 0; j < p3d_light_count; ++j)
		{
			const P3DLight *o = &p3d_lights[j];
			const float dx = o->x - l->x, dy = o->y - l->y;
			if (j != i)
				together += p3d_light_energy(o, ahead) * SDL_max(0.0f, 1 - sqrtf(dx * dx + dy * dy) / (o->radius + l->radius));
		}
		energy *= SDL_min(1.0f, BLAST_LIGHT_MAX / together);
		const float y = l->y + explodeMove * ahead;
		const float own = l->height * rgpu_camera.height_scale;
		const float height = own + (l->air ? l3d_terrain_headroom : stand_lift(l->x, y, own, NULL));
		const float k = align_scale(height);
		PointLight *out = &candidates[candidate_count];
		out->position[0] = align.on ? align.cx + (l->x - align.cx) * k : l->x;
		out->position[1] = height;
		out->position[2] = align.on ? align.cz + (y - align.cz) * k : y;
		out->radius = l->radius * k;
		for (int c = 0; c < 3; ++c)
			out->color[c] = l->color[c] / 255.0f;
		out->energy = energy;
		importance[candidate_count++] = energy * l->radius * 4.0f;  // explosions first
	}

	const int glow_first = candidate_count;
	for (int g = 0; glow_lights && g < frame->glow_count && candidate_count < MAX_CANDIDATES; ++g)
	{
		const L3DGlow *glow = &frame->glows[g];
		if (glow->strength * glow->light <= 0.05f || glow->size <= 1.0f)
			continue;
		const float height = l3d_layer_height(glow->layer) * rgpu_camera.height_scale * GLOW_LIGHT_LOW;
		const float k = align_scale(height);
		const float x = glow->x + (glow->pointer ? l3d_pointer_lead[0] : glow->vx * ahead);
		const float y = glow->y + (glow->pointer ? l3d_pointer_lead[1] : glow->vy * ahead);
		PointLight *out = &candidates[candidate_count];
		out->position[0] = align.on ? align.cx + (x - align.cx) * k : x;
		out->position[1] = height;
		out->position[2] = align.on ? align.cz + (y - align.cz) * k : y;
		out->radius = (height + glow->size * GLOW_LIGHT_REACH) * k;
		const Uint8 *c = glow->has_rgb ? glow->rgb : (const Uint8 *)&colors[glow->color];
		// The sprite's colour, saturated a little (a dark red shot still throws red light).
		const float peak = SDL_max(SDL_max(c[0], c[1]), SDL_max(c[2], 1));
		for (int i = 0; i < 3; ++i)
			out->color[i] = c[i] / peak;
		out->energy = glow->strength * glow->light * GLOW_LIGHT_ENERGY;
		importance[candidate_count++] = out->energy * glow->size;
	}
	// A cluster of shots lights a place together little more than one does, as the blasts above: four yellow shots
	// side by side turned grey stone khaki and the sea green (the critic on SURFACE and APPROACH, 2026-12-19).
	{
		static float left[MAX_CANDIDATES];
		static float glow_light_max = 0;
		if (glow_light_max == 0)
		{
			const char *text = SDL_getenv("TYR3D_GLOW_LIGHT_MAX");
			glow_light_max = text != NULL && SDL_atof(text) > 0 ? (float)SDL_atof(text) : GLOW_LIGHT_MAX;
		}
		for (int i = glow_first; i < candidate_count; ++i)
		{
			const PointLight *l = &candidates[i];
			float together = l->energy;
			for (int j = glow_first; j < candidate_count; ++j)
			{
				const PointLight *o = &candidates[j];
				const float dx = o->position[0] - l->position[0], dz = o->position[2] - l->position[2];
				if (j != i)
					together += o->energy * SDL_max(0.0f, 1 - sqrtf(dx * dx + dz * dz) / (o->radius + l->radius));
			}
			left[i] = SDL_min(1.0f, glow_light_max / together);
		}
		for (int i = glow_first; i < candidate_count; ++i)
		{
			candidates[i].energy *= left[i];
			importance[i] *= left[i];
		}
	}

	const int count = merge_point_lights(lighting, candidates, importance, candidate_count);
	lighting->point_light_count = (uint32_t)count;
	if (SDL_getenv("TYR3D_LOG_LIGHTS") != NULL && ahead == 0)
	{
		printf("lights: %d candidates (%d glows in the frame), %d used:", candidate_count, frame->glow_count, count);
		for (int n = 0; n < SDL_min(count, 6); ++n)
		{
			const float *o = lighting->point_lights[n];
			printf(" [%.0f,%.0f,%.0f r%.0f e%.2f]", o[0], o[1], o[2], o[3], o[7]);
		}
		printf("\n");
	}

	// TYR3D_TEST_LIGHT=<x>,<y>,<height>,<radius>,<energy>: one more light, to check the lighting.
	const char *test = SDL_getenv("TYR3D_TEST_LIGHT");
	float t[5];
	if (test != NULL && count < BTBH_GPU_SCENE_POINT_LIGHTS &&
	    sscanf(test, "%f,%f,%f,%f,%f", &t[0], &t[1], &t[2], &t[3], &t[4]) == 5)
	{
		const float k = align_scale(t[2]);
		float *out = lighting->point_lights[count];
		out[0] = align.on ? align.cx + (t[0] - align.cx) * k : t[0];
		out[1] = t[2];
		out[2] = align.on ? align.cz + (t[1] - align.cz) * k : t[1];
		out[3] = t[3] * k;
		out[4] = 1.0f;
		out[5] = 0.6f;
		out[6] = 0.25f;
		out[7] = t[4];
		lighting->point_light_count = (uint32_t)count + 1;
	}
}

bool shadows_enabled(void)
{
	return settings3d.shadows;
}

/*
 * The sun's shadow map: an orthographic view along the sun's light over what the window shows of all that
 * takes shadows (the ground and what stands over it, SHADOW_BOTTOM to SHADOW_TOP high, no further than the
 * reach round the playfield; beyond it nothing is shadowed), fitted to that in the light's own plane, the
 * world's x across the map, its texels square: the map has SHADOW_MAP_TEXELS in the region's shape (sides in
 * steps of SHADOW_MAP_STEP, so it is made anew only when the view itself changes: the camera, the window).
 * Its texel's size is quantized and its corner lies on whole texels, so the shadows' edges keep their place
 * while the view moves (shaking) or the box changes. The penumbrae are the renderer's (soft, wider the
 * further a blocker stands above what it shadows: production_model.frag.hlsl).
 */
#define SHADOW_MAP_TEXELS (3072.0f * 1536.0f)
#define SHADOW_MAP_STEP 256
#define SHADOW_REACH_UP 240.0f    // game pixels above the playfield's top edge (Steep sees the ground to about 196;
                                  // at 160 what came over that line got its shadow all at once)
#define SHADOW_REACH_SIDE 120.0f  // and beside it
#define SHADOW_BOTTOM (-12.0f)    // world units: the lowest that takes shadows (the terrain's hollows)
#define SHADOW_TOP 110.0f         // game pixels: the highest (the top layers and what stands on them)
#define SHADOW_CASTERS 320.0f     // and what casts them, up to this high

// The window's corners seen on the horizontal plane at the given height, clipped to a rectangle {x0, z0,
// x1, z1} (rays that miss the plane reach the rectangle's far edge); the polygon's points (x, z).
static int view_on_plane(const Camera3D *camera, float height, const float rect[4], float out[8][2])
{
	float points[8][2];
	int n = 0;
	static const float corners[4][2] = { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } };
	for (int corner = 0; corner < 4; ++corner)
	{
		float slope[2], ray[3];
		ndc_slopes(camera, corners[corner], slope);
		for (int i = 0; i < 3; ++i)
			ray[i] = camera->forward[i] + camera->right[i] * slope[0] + camera->up[i] * slope[1];
		float s;
		if (ray[1] < -1e-6f && height < camera->position[1])
			s = (height - camera->position[1]) / ray[1];
		else if (ray[2] < -1e-6f)
			s = (rect[1] - camera->position[2]) / ray[2];
		else
			continue;
		points[n][0] = camera->position[0] + ray[0] * s;
		points[n][1] = SDL_max(camera->position[2] + ray[2] * s, rect[1]);
		++n;
	}
	// Clipped to each of the rectangle's edges in turn (Sutherland-Hodgman).
	for (int edge = 0; edge < 4; ++edge)
	{
		const int axis = edge & 1;               // x, z, x, z
		const float limit = rect[edge];
		const float sign = edge < 2 ? 1.0f : -1.0f;  // inside: >= the near edges, <= the far ones
		float kept[8][2];
		int m = 0;
		for (int i = 0; i < n && m < 7; ++i)
		{
			const float *a = points[i], *b = points[(i + 1) % n];
			const bool in_a = (a[axis] - limit) * sign >= 0, in_b = (b[axis] - limit) * sign >= 0;
			if (in_a)
			{
				kept[m][0] = a[0];
				kept[m][1] = a[1];
				++m;
			}
			if (in_a != in_b)
			{
				const float t = (limit - a[axis]) / (b[axis] - a[axis]);
				kept[m][0] = a[0] + (b[0] - a[0]) * t;
				kept[m][1] = a[1] + (b[1] - a[1]) * t;
				++m;
			}
		}
		memcpy(points, kept, sizeof(kept[0]) * (size_t)m);
		n = m;
	}
	memcpy(out, points, sizeof(points[0]) * (size_t)n);
	return n;
}

static void shadow_view_projection(const Camera3D *camera, float out[16], int size[2])
{
	const float length = sqrtf(sun_direction[0] * sun_direction[0] + sun_direction[1] * sun_direction[1] +
	                           sun_direction[2] * sun_direction[2]);
	const float forward[3] = { sun_direction[0] / length, sun_direction[1] / length, sun_direction[2] / length };
	// right: the world's x across the light; up = forward x right (the handedness the culling expects).
	float right[3] = { 1.0f - forward[0] * forward[0], -forward[0] * forward[1], -forward[0] * forward[2] };
	float right_length = sqrtf(right[0] * right[0] + right[1] * right[1] + right[2] * right[2]);
	if (right_length < 1e-3f)
	{
		// (A light along x: the world's z across it instead.)
		right[0] = -forward[2] * forward[0];
		right[1] = -forward[2] * forward[1];
		right[2] = 1.0f - forward[2] * forward[2];
		right_length = sqrtf(right[0] * right[0] + right[1] * right[1] + right[2] * right[2]);
	}
	for (int i = 0; i < 3; ++i)
		right[i] /= right_length;
	const float up[3] = {
		forward[1] * right[2] - forward[2] * right[1],
		forward[2] * right[0] - forward[0] * right[2],
		forward[0] * right[1] - forward[1] * right[0],
	};

	// What takes shadows, in the light's frame: its extent across (u, v) and along the light; what casts them
	// stands further towards the light, up to SHADOW_CASTERS high.
	const float reach[4] = { l3d_field_x() - SHADOW_REACH_SIDE, -SHADOW_REACH_UP, l3d_field_x() + l3d_field_w() + SHADOW_REACH_SIDE,
	                         L3D_PLAYFIELD_H + SHADOW_REACH_SIDE };
	const float heights[2] = { SHADOW_BOTTOM, SHADOW_TOP * rgpu_camera.height_scale };
	const float rise = -forward[1] > 0.05f ? 1.0f / -forward[1] : 20.0f;  // along the light per unit of height
	float lo[2] = { INFINITY, INFINITY }, hi[2] = { -INFINITY, -INFINITY }, nearest = INFINITY, furthest = -INFINITY;
	for (int h = 0; h < 2; ++h)
	{
		float points[8][2];
		const int n = view_on_plane(camera, heights[h], reach, points);
		for (int i = 0; i < n; ++i)
		{
			const float p[3] = { points[i][0], heights[h], points[i][1] };
			const float u = right[0] * p[0] + right[1] * p[1] + right[2] * p[2];
			const float v = up[0] * p[0] + up[1] * p[1] + up[2] * p[2];
			const float d = forward[0] * p[0] + forward[1] * p[1] + forward[2] * p[2];
			lo[0] = SDL_min(lo[0], u);
			hi[0] = SDL_max(hi[0], u);
			lo[1] = SDL_min(lo[1], v);
			hi[1] = SDL_max(hi[1], v);
			nearest = SDL_min(nearest, d - (SHADOW_CASTERS * rgpu_camera.height_scale - heights[h]) * rise);
			furthest = SDL_max(furthest, d);
		}
	}
	if (!(lo[0] < hi[0]) || !(lo[1] < hi[1]))
	{
		// (Nothing of it in view: the reach itself.)
		lo[0] = reach[0], hi[0] = reach[2], lo[1] = reach[1], hi[1] = reach[3];
		nearest = -1000.0f, furthest = 1000.0f;
	}

	// The map in the region's shape (and a margin round it); square texels fitting it, their size quantized; the
	// box's corner on whole texels.
	const float margin = 4.0f;
	const float extent[2] = { hi[0] - lo[0] + 2 * margin, hi[1] - lo[1] + 2 * margin };
	const float aspect = SDL_clamp(extent[0] / extent[1], 0.25f, 4.0f);
	size[0] = SDL_clamp((int)(sqrtf(SHADOW_MAP_TEXELS * aspect) / SHADOW_MAP_STEP + 0.5f), 2, 32) * SHADOW_MAP_STEP;
	size[1] = SDL_clamp((int)(SHADOW_MAP_TEXELS / size[0] / SHADOW_MAP_STEP + 0.5f), 2, 32) * SHADOW_MAP_STEP;
	float texel = SDL_max(extent[0] / size[0], extent[1] / size[1]);
	texel = ceilf(texel * 512.0f) / 512.0f;
	const float u0 = floorf(((lo[0] + hi[0]) / 2 - texel * size[0] / 2) / texel) * texel;
	const float v0 = floorf(((lo[1] + hi[1]) / 2 - texel * size[1] / 2) / texel) * texel;
	const float near_plane = nearest - 8.0f, far_plane = furthest + 8.0f;

	// NDC x = 2 (u - u0) / (W texel) - 1, y likewise, depth = (d - near) / (far - near); column-major.
	const float su = 2.0f / (size[0] * texel), sv = 2.0f / (size[1] * texel), sd = 1.0f / (far_plane - near_plane);
	memset(out, 0, sizeof(float) * 16);
	for (int i = 0; i < 3; ++i)
	{
		out[i * 4 + 0] = right[i] * su;
		out[i * 4 + 1] = up[i] * sv;
		out[i * 4 + 2] = forward[i] * sd;
	}
	out[12] = -u0 * su - 1.0f;
	out[13] = -v0 * sv - 1.0f;
	out[14] = -near_plane * sd;
	out[15] = 1.0f;
}

#define LIGHT_CEILING 1.0f  // the luminance the point lights ease out under (scene_lighting)
// Over ice and lava (the levels with snow or embers, b3d_weather) the scene came out brighter than the game's own
// colours (some 10 % over the 2D view's), and the shots' and glows' lights washed the pale ice out green and white
// and blew the lava's reds out: their exposure and their lights' ceiling are this much lower.
#define CLIMATE_EXPOSURE 0.88f
#define CLIMATE_LIGHT_CEILING 0.7f

static bool bright_climate(void)
{
	const B3DWeather w = b3d_weather();
	return w == B3D_WEATHER_SNOW || w == B3D_WEATHER_EMBERS;
}

// The sun and the sky: models are lit by them; layers and volumetric sprites are unlit. The sun is
// strong against the sky, as in the sprites' own shading: lit from the upper left, with clear
// highlights and shadows.
// level: a level's scene (its own sunlight, by its climate).
void scene_lighting(BTBHGPUSceneLighting *lighting, const Camera3D *camera, bool shadows, bool level)
{
	memset(lighting, 0, sizeof(*lighting));
	lighting->spot_falloff = 1.0f;
	lighting->spot_inner_cutoff = 0.92388f;
	lighting->spot_outer_cutoff = 0.70711f;
	lighting->spot_range = 50.0f;
	lighting->ambient_red = 0.55f;
	lighting->ambient_green = 0.58f;
	lighting->ambient_blue = 0.68f;
	lighting->ambient_energy = 0.6f;
	const float *sun = sun_direction;
	const float sun_length = sqrtf(sun[0] * sun[0] + sun[1] * sun[1] + sun[2] * sun[2]);
	lighting->directional_x = sun[0] / sun_length;
	lighting->directional_y = sun[1] / sun_length;
	lighting->directional_z = sun[2] / sun_length;
	lighting->directional_energy = SUN_ENERGY;
	lighting->directional_red = 1.0f;
	lighting->directional_green = 0.98f;
	lighting->directional_blue = 0.94f;
	// The shots' and explosions' lights ease out under this luminance (TYR3D_LIGHT_CEILING; 0 none): a stream of
	// shots over pale ice or snow lit it white (3:10's ground, 8 % of the screen pure white).
	static float light_ceiling = -1.0f;
	if (light_ceiling < 0.0f)
		light_ceiling = SDL_getenv("TYR3D_LIGHT_CEILING") != NULL ? SDL_max((float)SDL_atof(SDL_getenv("TYR3D_LIGHT_CEILING")), 0.0f)
		                                                          : LIGHT_CEILING;
	lighting->point_light_ceiling = light_ceiling * (level && bright_climate() ? CLIMATE_LIGHT_CEILING : 1.0f);
	// A level's own sunlight, by its climate (b3d_weather): cold over the ice, the lava's glow, desert sun.
	if (level && settings3d.effects)
	{
		static const float climate[][3] = {
			[B3D_WEATHER_SNOW] = { 0.86f, 0.95f, 1.08f },
			[B3D_WEATHER_EMBERS] = { 1.1f, 0.86f, 0.7f },
			[B3D_WEATHER_SAND] = { 1.06f, 0.97f, 0.84f },
		};
		const B3DWeather w = b3d_weather();
		if (w == B3D_WEATHER_SNOW || w == B3D_WEATHER_EMBERS || w == B3D_WEATHER_SAND)
		{
			lighting->directional_red *= climate[w][0];
			lighting->directional_green *= climate[w][1];
			lighting->directional_blue *= climate[w][2];
		}
	}
	set_environment(lighting);
	const char *energies = SDL_getenv("TYR3D_LIGHTING");
	float sky_fill = SKY_FILL;
	if (energies != NULL)
		sscanf(energies, "%f,%f", &lighting->directional_energy, &sky_fill);
	for (int i = 0; i < 27; ++i)
		lighting->irradiance_sh[i] *= sky_fill;
	if (shadows)
	{
		int size[2];
		shadow_view_projection(camera, lighting->directional_shadow_view_projection, size);
		btbh_gpu_window_scene_set_directional_shadow_size(window, (uint32_t)size[0], (uint32_t)size[1]);
		lighting->directional_shadow_enabled = 1;
		// The sun's apparent size, how soft its shadows grow with the height of what casts them (1: the
		// renderer's BTBH_SUN_PENUMBRA; TYR3D_SHADOW_SOFTNESS=<n> for tuning, 0 sharp).
		static float softness = -1;
		if (softness < 0)
			softness = SDL_getenv("TYR3D_SHADOW_SOFTNESS") != NULL ? SDL_max(0.0f, (float)SDL_atof(SDL_getenv("TYR3D_SHADOW_SOFTNESS"))) : 1.0f;
		lighting->directional_shadow_softness = softness;
		lighting->directional_shadow_filter = BTBH_GPU_SCENE_SHADOW_FILTER_SOFT;
	}
}

// The bloom's threshold is in exposed units: a scene that sets its own exposure after scene_post
// keeps the same parts blooming.
void bloom_exposed(BTBHGPUScenePost *post)
{
	post->bloom_threshold *= post->exposure;
}

// The window's height in pixels at the last scene_post (the Glow setting's Auto).
static Uint32 scene_lines = 0;

// FSR 3 was chosen for the last scene_post (the upscaler with the scene scaled up, or the anti-aliasing).
static bool scene_fsr3 = false;

// TYR3D_AA for a run (-1: none), which wins over the page's anti-aliasing, FSR 3 too.
static int aa_choice_override(void)
{
	static int value = -2;
	if (value == -2)
		value = SDL_getenv("TYR3D_AA") != NULL ? SDL_clamp(SDL_atoi(SDL_getenv("TYR3D_AA")), 0, 3) : -1;
	return value;
}

// Tone mapping, bloom, the render scale and anti-aliasing.
void scene_post(BTBHGPUScenePost *post, const BTBHGPUWindowReport *window_frame, Uint32 *render_w, Uint32 *render_h)
{
	memset(post, 0, sizeof(*post));
	++scene_post_count;
	post->tonemap_mode = BTBH_GPU_SCENE_TONEMAP_REINHARD;
	post->tonemap_white = 1.0f;
	post->exposure = 1.0f;
	post->contrast = 1.0f;
	post->saturation = 1.0f;
	post->blur_curve = 1.0f;
	post->focus_half_width = 0.05f;
	post->focus_point_x = 0.5f;
	post->focus_point_y = 0.55f;
	post->focus_direction_x = 1.0f;
	post->highlight_threshold = 0.7f;
	if (settings3d.effects)
	{
		post->bloom_enabled = bloom_parameters[0] > 0;
		post->bloom_intensity = bloom_parameters[0];
		post->bloom_threshold = bloom_parameters[1];  // (times the exposure where a scene changes it: bloom_exposed)
		post->bloom_soft_knee = bloom_parameters[2];
		post->bloom_scatter = bloom_parameters[3];
	}

	// The scene's resolution (the Quality page's Render Resolution; Be The Bullet Hell v2's Auto): Auto renders the
	// window's size in points (on a high-density display, half its pixels each way) up to 1440 lines, two thirds of them
	// above that (4K) and half from 2880 lines, and scales it up to the window; the game's art is 320x200 anyway, and the
	// HUD is drawn at full resolution. TYR3D_RENDER_SCALE=<0.25..1> sets the scale of the window's pixels instead.
	static float scale_override = -1;
	if (scale_override < 0)
	{
		const char *value = SDL_getenv("TYR3D_RENDER_SCALE");
		scale_override = value != NULL ? SDL_clamp((float)SDL_atof(value), 0.25f, 1.0f) : 0;
	}
	scene_lines = window_frame->drawable_height;
	float render_scale = scale_override;
	if (render_scale <= 0 && settings3d.render_scale > 0)
		render_scale = settings3d.render_scale / 100.0f;
	if (render_scale <= 0)
	{
		const Uint32 lines = window_frame->drawable_height;
		render_scale = SDL_min(1.0f, (float)window_frame->logical_width / (float)window_frame->drawable_width);
		render_scale = SDL_min(render_scale, lines >= 2880 ? 0.5f : lines > 1440 ? 2.0f / 3.0f : 1.0f);
	}
	*render_w = SDL_max(1u, (Uint32)(window_frame->drawable_width * render_scale + 0.5f));
	*render_h = SDL_max(1u, (Uint32)(window_frame->drawable_height * render_scale + 0.5f));
	const bool upscaled = *render_w < window_frame->drawable_width || *render_h < window_frame->drawable_height;
	// The upscaler (TYR3D_UPSCALE=fsr1|fsr3|lanczos for a run): FSR 1 (edge-adaptive, then its own sharpening), FSR 3
	// (temporal: the level's present alone, scene_temporal, which knows how everything moves; the other scenes FSR 1) or
	// the renderer's Lanczos; at full resolution nothing to scale.
	static int upscale_override = -2;
	if (upscale_override == -2)
	{
		const char *value = SDL_getenv("TYR3D_UPSCALE");
		upscale_override = value == NULL ? -1
		                 : SDL_strcasecmp(value, "lanczos") == 0 ? S3D_UPSCALE_LANCZOS
		                 : SDL_strcasecmp(value, "fsr3") == 0 ? S3D_UPSCALE_FSR3 : S3D_UPSCALE_FSR1;
	}
	const int upscaler = upscale_override >= 0 ? upscale_override : settings3d.upscaler;
	post->upscale_mode = !upscaled ? BTBH_GPU_SCENE_UPSCALE_LINEAR
	                   : upscaler == S3D_UPSCALE_LANCZOS ? BTBH_GPU_SCENE_UPSCALE_LANCZOS : BTBH_GPU_SCENE_UPSCALE_FSR1;
	// (FSR 3 as the anti-aliasing: temporal at any resolution, full too, and the upscaler where there is one)
	scene_fsr3 = (upscaled && upscaler == S3D_UPSCALE_FSR3) || (settings3d.anti_aliasing == S3D_AA_FSR3 && aa_choice_override() < 0);
	// Anti-aliasing (the Quality page's; TYR3D_AA=0 off, 1 SMAA, 2 SMAA high, 3 FXAA as the renderer numbers them): SMAA
	// high smooths the models' edges, the pixel art keeps its look.
	static int aa_override = -2;
	if (aa_override == -2)
		aa_override = SDL_getenv("TYR3D_AA") != NULL ? SDL_clamp(SDL_atoi(SDL_getenv("TYR3D_AA")), 0, 3) : -1;
	// (off, FXAA, SMAA, SMAA high; FSR 3 the level's own, scene_temporal: SMAA high in the other scenes)
	static const Uint8 renderer_aa[S3D_AA_COUNT] = { 0, 3, 1, 2, 2 };
	post->anti_aliasing = aa_override >= 0 ? (Uint8)aa_override : renderer_aa[SDL_clamp(settings3d.anti_aliasing, 0, S3D_AA_COUNT - 1)];
	// Sharpening (contrast-adaptive) where nothing else sharpens: at full resolution, or after Lanczos.
	if (settings3d.sharpen && (!upscaled || post->upscale_mode == BTBH_GPU_SCENE_UPSCALE_LANCZOS))
	{
		post->cas_enabled = 1;
		post->cas_sharpness = 0.35f;  // (v2's)
	}
}

/*
 * Screen-space ambient occlusion (the 3D setting Ambient Occlusion: [tyrian3d] ssao, TYR3D_SSAO=0/1): contact shading
 * where things meet and in the hollows, worked out by the renderer from the opaque surfaces' depth and normals and laid
 * over them before the see-through ones are drawn (production_ssao*.frag.hlsl), so clouds, smoke and glows keep their
 * light. It darkens all of a surface's light but its glow, the pixel art's too (the contact mode), from what stands within
 * SSAO_RADIUS world units of it (unit: world units per game pixel; a level's 1). How each batch takes part is its
 * ssao_mode: flat layers take it but cast none (they would darken what lies round their edges, planes apart), painted
 * sprites and deep space neither, procedural water never takes it.
 * TYR3D_SSAO_TUNE=<radius>,<intensity>,<power>,<bias> (game pixels) and TYR3D_SSAO_DEBUG=1 (the occlusion alone, grey)
 * for tuning; TYR3D_SSAO_DEBUG=2 leaves it out of every other scene drawn (before and after in one run).
 */
#define SSAO_RADIUS 14.0f
#define SSAO_INTENSITY 3.5f
#define SSAO_POWER 1.0f
#define SSAO_BIAS 0.05f

void scene_ssao(BTBHGPUScenePost *post, float unit)
{
	if (!settings3d.ssao)
		return;
	static float tune[4] = { -1, -1, -1, -1 };
	static int debug = -1;
	if (debug < 0)
	{
		tune[0] = SSAO_RADIUS, tune[1] = SSAO_INTENSITY, tune[2] = SSAO_POWER, tune[3] = SSAO_BIAS;
		if (SDL_getenv("TYR3D_SSAO_TUNE") != NULL)
			sscanf(SDL_getenv("TYR3D_SSAO_TUNE"), "%f,%f,%f,%f", &tune[0], &tune[1], &tune[2], &tune[3]);
		for (int i = 0; i < 4; ++i)
			tune[i] = SDL_max(tune[i], 0.0f);
		debug = SDL_getenv("TYR3D_SSAO_DEBUG") != NULL ? SDL_clamp(SDL_atoi(SDL_getenv("TYR3D_SSAO_DEBUG")), 0, 2) : 0;
	}
	// (TYR3D_SSAO_DEBUG=2: every other scene drawn without it, to compare in one run.)
	static Uint32 scenes = 0;
	if (debug == 2 && (scenes++ & 1) != 0)
		return;
	post->ssao_enabled = 2;  // (the horizon-based occlusion: btbh-renderer 0.2.0)
	post->ssao_contact = 1;
	post->ssao_radius = SDL_max(tune[0] * unit, 0.0001f);
	post->ssao_intensity = SDL_max(tune[1], 0.0001f);
	post->ssao_power = SDL_max(tune[2], 0.0001f);
	post->ssao_bias = SDL_max(tune[3] * unit, 0.0001f);
	post->ssao_debug_view = debug == 1;
}

// The fork's radiance cascades (holographic): light from everything that glows spreads over the
// playfield and bounces off the ground and the models, on top of the scene's own lighting (the
// fork's additive mode; the pixel art takes the light rather than giving it, see present_3d).
// With the Effects setting, at the Quality page's Glow (off, low, high); TYR3D_RC=off|low|high for a run.
static BTBHGPUSceneRadianceCascadesTier radiance_cascades_tier(void)
{
	static int tier = -2;
	if (tier == -2)
	{
		const char *value = SDL_getenv("TYR3D_RC");
		tier = value == NULL ? -1
		     : SDL_strcasecmp(value, "off") == 0 || strcmp(value, "0") == 0 ? BTBH_GPU_SCENE_RC_OFF
		     : SDL_strcasecmp(value, "high") == 0 ? BTBH_GPU_SCENE_RC_HIGH : BTBH_GPU_SCENE_RC_LOW;
	}
	// (Auto: low up to 1440 lines, off above, where it costs most: a 4K frame took 6.2 ms with it, 3.7 without, on the
	// owner's PC at two thirds of the resolution, 2026-12-07)
	static const BTBHGPUSceneRadianceCascadesTier glow[3] = { BTBH_GPU_SCENE_RC_OFF, BTBH_GPU_SCENE_RC_LOW, BTBH_GPU_SCENE_RC_HIGH };
	const int setting = settings3d.glow == 3 ? (scene_lines > 1440 ? 0 : 1) : SDL_clamp(settings3d.glow, 0, 2);
	const BTBHGPUSceneRadianceCascadesTier chosen = tier >= 0 ? (BTBHGPUSceneRadianceCascadesTier)tier : glow[setting];
	return settings3d.effects ? chosen : BTBH_GPU_SCENE_RC_OFF;
}

// The field: square, a power of two (as the holographic cascades need), covering the playfield
// and what the camera sees above it, without occluders.
#define RC_CELLS 128
#define RC_CELL 4.0f  // world units (game pixels)

static void add_radiance_cascades(BTBHGPUScenePost *post)
{
	const BTBHGPUSceneRadianceCascadesTier tier = radiance_cascades_tier();
	if (tier == BTBH_GPU_SCENE_RC_OFF)
		return;
	static float samples[RC_CELLS * RC_CELLS * 2];
	static bool filled = false;
	if (!filled)
	{
		for (int i = 0; i < RC_CELLS * RC_CELLS; ++i)
		{
			samples[i * 2] = 1000000.0f;
			samples[i * 2 + 1] = 0.0f;
		}
		filled = true;
	}
	static float intensity = -1;
	if (intensity < 0)
		intensity = SDL_getenv("TYR3D_RC_INTENSITY") != NULL ? (float)SDL_atof(SDL_getenv("TYR3D_RC_INTENSITY")) : 1.0f;
	BTBHGPUSceneRadianceCascades *rc = &post->radiance_cascades;
	rc->tier = tier;
	rc->backend = BTBH_GPU_SCENE_RC_BACKEND_HOLOGRAPHIC;
	rc->indirect_intensity = SDL_clamp(intensity, 0.0f, 2.0f);
	rc->hero_omni_emitter_index = -1;
	rc->additive = 1;  // the scene's own lighting stays; glows add their light
	rc->occlusion_cascade_count = 1;
	BTBHGPUSceneRadianceCascadesOcclusionCascade *field = &rc->occlusion_cascades[0];
	field->origin_world_x = floorf((l3d_field_x() + l3d_field_w() / 2.0f - RC_CELLS * RC_CELL / 2) / RC_CELL) * RC_CELL;
	field->origin_world_z = floorf((L3D_PLAYFIELD_H / 2.0f - RC_CELLS * RC_CELL / 2) / RC_CELL) * RC_CELL;
	field->cell_size = RC_CELL;
	field->width = RC_CELLS;
	field->height = RC_CELLS;
	field->revision = 1;
	field->samples = samples;
}

// Spotlight levels (the game draws them dark but for a cone ahead of the ship): really dark, lit
// by the ship's lamp (a spot light), explosions and shots; the brightest pixels glow on. With the
// Effects setting; TYR3D_DARK_LIGHTING=0: the game's cone as an overlay instead (build_spotlight).
#define DARK_LEVEL_DARKNESS 0.95f
#define DARK_LEVEL_GLOW 0.7f  // linear luminance

// FSR 3 where it was chosen (scene_post): the level's present alone, with every instance's motion since the last one
// (render_gpu_motion.c), its history started again where that doesn't follow (motion_reset_due).
static void scene_temporal(BTBHGPUScenePost *post, int instance_count)
{
	const float *motions = motion_finish(instance_count);
	static Uint64 last_counter = 0;
	const Uint64 counter = SDL_GetPerformanceCounter();
	const float seconds = last_counter == 0 ? 1.0f / 60 : (float)((double)(counter - last_counter) / SDL_GetPerformanceFrequency());
	last_counter = counter;
	if (!scene_fsr3)
		return;
	post->upscale_mode = BTBH_GPU_SCENE_UPSCALE_FSR3;
	post->anti_aliasing = 0;  // (FSR 3 is the anti-aliasing: the renderer takes no other with it)
	post->cas_enabled = 0;    // (nor sharpening over it: it made the pixel art's stone grainy, 2026-12-08)
	static int moving = -1;  // (TYR3D_MOTION=0: none, everything as if it stood still, to see what they do)
	if (moving < 0)
		moving = SDL_getenv("TYR3D_MOTION") == NULL || SDL_atoi(SDL_getenv("TYR3D_MOTION")) != 0;
	post->temporal_instance_motions = instance_count > 0 && moving ? motions : NULL;
	post->temporal_instance_motion_count = instance_count > 0 && moving ? (uint32_t)instance_count : 0;
	post->temporal_camera_near = 1.0f;  // (fit_camera's planes)
	post->temporal_camera_far = 10000.0f;
	post->temporal_vertical_fov = rgpu_camera.fov_degrees * (float)M_PI / 180.0f;
	post->temporal_frame_seconds = SDL_clamp(seconds, 0.001f, 0.25f);
	post->temporal_reactive_scale = 1.0f;  // (Be The Bullet Hell v2's)
	post->temporal_reset = motion_reset_due();
}

bool dark_lighting(void)
{
	static int on = -1;
	if (on < 0)
		on = SDL_getenv("TYR3D_DARK_LIGHTING") == NULL || SDL_atoi(SDL_getenv("TYR3D_DARK_LIGHTING")) != 0;
	return on && settings3d.effects;
}

// The opaque surfaces' depth is drawn before them (the renderer's depth prepass), so that a pixel is shaded once, where
// it shows: terrain under models, crowns over one another, the inner faces of the models (drawn from both sides).
void flag_prepass(int count)
{
	static int on = -1;  // TYR3D_PREPASS=0: none, to compare
	if (on < 0)
		on = SDL_getenv("TYR3D_PREPASS") == NULL || SDL_atoi(SDL_getenv("TYR3D_PREPASS")) != 0;
	if (!on)
		return;
	for (int i = 0; i < count; ++i)
	{
		BTBHGPUSceneGeometryBatch *b = &batches[i];
		if (b->transparency_enabled || b->blend_mode != BTBH_GPU_SCENE_BLEND_ALPHA || b->alpha_cutoff > 0 ||
		    b->stencil_reference != 0 || b->stencil_compare != BTBH_GPU_SCENE_DEPTH_ALWAYS ||
		    b->animation_library != NULL || b->animation_pose != NULL)
			continue;
		b->depth_compare = BTBH_GPU_SCENE_DEPTH_LESS;
		b->flags2 |= BTBH_GPU_SCENE_BATCH_FLAGS2_DEPTH_PREPASS;
	}
}

void present_3d(const SDL_Surface *hud, const L3DFrame *frame, const SDL_Rect *dst)
{
	BTBHGPUWindowReport window_frame;
	dev_part_done(NULL);
	if (!begin_frame(&window_frame))
		return;

	dev_part_done("window");
	Uint32 colors[256];
	frame_colors(frame, colors);
	// The colours the map's tiles are coloured with (and dimmed by tile_fade and tile_filter_dim).
	Uint32 tile_colors[256];
	tile_fade = 1.0f;
	// The game's darkening filter (a level comes up from dark by it): how much darker its colours are, in linear light.
	filter_dim = 1.0f;
	if (frame->filter_brightness != -99 && frame->filter_brightness < 0)
		filter_dim = (float)SDL_min(linear_ratio(colors, rgb_palette), 1.0);
	// The brightness filter: the tiles in the colours without it, dimmed by it (tile_filter_dim).
	const bool fading = uniform_fade(&tile_fade);
	filter_colors(frame->filter_hue, -99, fading ? palette_fade_full : rgb_palette, tile_colors);
	tile_filter_dim = 1.0f;
	if (frame->filter_brightness != -99)
	{
		Uint32 without[256];
		filter_colors(frame->filter_hue, -99, rgb_palette, without);
		tile_filter_dim = (float)SDL_min(linear_ratio(colors, without), 1.0);
	}
	// (It moves every colour as many shades up its ramp: so much light, whatever the colour.)
	tile_filter_light = frame->filter_brightness != -99 && frame->filter_brightness > 0
	                        ? srgb_to_linear((Uint8)(SDL_min(frame->filter_brightness, 15) * 17))
	                        : 0.0f;
	void_index = 0;
	// The HD tiles are coloured when the colours have held (hd_tile_page, terrain_ring_row).
	static Uint32 last_tile_colors_hash = 0;
	const Uint32 tile_colors_hash = hash_colors(tile_colors);
	colors_stable = tile_colors_hash == last_tile_colors_hash ? SDL_min(colors_stable + 1, 1000) : 0;
	last_tile_colors_hash = tile_colors_hash;
	hd_budget = HD_ROWS_PER_FRAME;

	// A frame the game has just captured, or one of those shown between ticks (rgpu_present_3d_ahead),
	// which reuse what was made of the frame.
	static Uint32 presented_frame = 0;
	const bool new_frame = presented_frame != l3d_frame_number || (ahead == 0 && !menu.on);
	b3d_clouds = clouds_enabled();  // blended backgrounds of clouds aren't composed
	cloud_frame = frame;
	{
		// The backgrounds as terrain where their maps have one. The ground: in its colours (a filter
		// as its colours, without its waver), over stars only where they show through its holes alone
		// (version 2); the backgrounds over it are then their tiles, not composed with it (the blended
		// background 2 in the colours the blend gives it). Backgrounds 2 and 3 over a flat ground: as
		// for the relief, not composed nor filtered.
		frame_terrains[1] = m3d_enabled ? b3d_terrain(1) : NULL;
		if (frame_terrains[1] != NULL && frame->space && !frame_terrains[1]->holes)
			frame_terrains[1] = NULL;
		if (ground_covered(frame))
			frame_terrains[1] = NULL;
		b3d_terrain_ground = frame_terrains[1] != NULL;
		lift_ground = NULL;
		lift_terrain = NULL;
		for (int i = 0; i < frame->background_count && frame_terrains[1] != NULL; ++i)
			if (frame->backgrounds[i].set == 1)
			{
				lift_ground = &frame->backgrounds[i];
				lift_terrain = frame_terrains[1];
			}
		b3d_solids = m3d_enabled;
		bool composed_now[L3D_MAX_BACKGROUNDS];
		b3d_composed_backgrounds(frame, composed_now);
		bool ok[B3D_SETS + 1] = { false, true, m3d_enabled, m3d_enabled };
		for (int i = 0; i < frame->background_count; ++i)
		{
			const int set = frame->backgrounds[i].set;
			if (set >= 2 && set <= B3D_SETS)
			{
				ok[set] = ok[set] && !composed_now[i] && !b3d_filtered(&frame->backgrounds[i]);
				terrain_ice[set] = frame->backgrounds[i].effect_count > 0;  // (b3d_filtered: no other effect leaves it a solid)
			}
		}
		bool any = frame_terrains[1] != NULL;
		for (int set = 2; set <= B3D_SETS; ++set)
		{
			frame_terrains[set] = ok[set] ? b3d_terrain(set) : NULL;
			any |= frame_terrains[set] != NULL;
		}
		// Background 2 covering the ground with a terrain of its own is the ground (ICESECRET's ice).
		const L3DBackground *cover = covering_ground(frame);
		if (cover != NULL && frame_terrains[cover->set] != NULL)
		{
			lift_ground = cover;
			lift_terrain = frame_terrains[cover->set];
		}
		if (SDL_getenv("TYR3D_LOG_GROUND_MODE") != NULL)
			log_ground(frame, composed_now);
		l3d_terrain_headroom = any ? TERRAIN_HEADROOM : 0.0f;
		if (SDL_getenv("TYR3D_DEBUG_TERRAIN") != NULL)
		{
			printf("terrain debug: ok %d %d %d stars %d ->", ok[1], ok[2], ok[3], frame->star_count);
			for (int i = 0; i < frame->background_count; ++i)
				printf(" [set %d blend %d effects %d layer %s composed %d]", frame->backgrounds[i].set, frame->backgrounds[i].blend,
				       frame->backgrounds[i].effect_count, l3d_layer_name(frame->layers[frame->backgrounds[i].layer].type),
				       composed_now[i]);
			printf("\n");
		}
		memset(terrain_batch, 0, sizeof(terrain_batch));
	}
	for (int set = 1; set <= B3D_SETS; ++set)  // the level's water colour, for the procedural water
	{
		Uint8 rgb[3];
		if (b3d_water_color(set, rgb))
		{
			// The game's water filter recolours the water (SAVARA IV's sea a brown channel at its boss): the procedural
			// water in the filter's hue too, at the water's own brightness (the QA report of 2026-12-19: the channel
			// brown in 2D stayed a blue sea in 3D).
			for (int i = 0; i < frame->background_count; ++i)
			{
				const L3DBackground *b = &frame->backgrounds[i];
				if (b->set != set)
					continue;
				for (int e = 0; e < b->effect_count; ++e)
					if (b->effects[e] == L3D_EFFECT_WATER)
					{
						const int level = SDL_max(rgb[0], SDL_max(rgb[1], rgb[2]));
						int best = 0, best_d = 1000;  // the hue's shade as bright as the water
						for (int shade = 0; shade < 16; ++shade)
						{
							const Uint8 *c = (const Uint8 *)&rgb_palette[(b->effect_params[e] & 0xf0) | shade];
							const int d = abs(SDL_max(c[0], SDL_max(c[1], c[2])) - level);
							if (d < best_d)
							{
								best_d = d;
								best = shade;
							}
						}
						memcpy(rgb, &rgb_palette[(b->effect_params[e] & 0xf0) | best], 3);
					}
				break;
			}
			for (int k = 0; k < 3; ++k)
				water_rgb[k] = srgb_to_linear(rgb[k]);
			break;
		}
	}
	presented_frame = l3d_frame_number;
	dev_part_done("begin");

	// Layers that background maps were drawn into get the map's tiles beneath them.
	bool native[L3D_MAX_LAYERS] = { false };
	for (int i = 0; i < frame->background_count; ++i)
		native[frame->backgrounds[i].layer] = true;

	static int slot_of_layer[L3D_MAX_LAYERS];
	static int slot_count = 0;
	static float layer_speed[L3D_MAX_LAYERS];
	if (new_frame)
	{
		bool composed_backgrounds[L3D_MAX_BACKGROUNDS];
		bool composed_layer[L3D_MAX_LAYERS] = { false };
		b3d_composed_backgrounds(frame, composed_backgrounds);
		for (int i = 0; i < frame->background_count; ++i)
			composed_layer[frame->backgrounds[i].layer] |= composed_backgrounds[i];
		build_layer_atlas(frame, colors, native, composed_layer, slot_of_layer, &slot_count);
		if (slot_count > 0)
		{
			// (Each layer's rows with pixels, and the row on either side.)
			if (map_filter() == BTBH_GPU_TEXTURE_FILTER_LINEAR)
				for (int l = 0; l < frame->layer_count; ++l)
				{
					const L3DLayer *layer = &frame->layers[l];
					if (slot_of_layer[l] < 0 || layer->max_y <= layer->min_y)
						continue;
					const int first = SDL_max(layer->min_y - 1, 0), last = SDL_min(layer->max_y + 1, ATLAS_SLOT_H);
					bleed_into_clear(atlas_rgba + (size_t)slot_of_layer[l] * ATLAS_SLOT_H * L3D_WIDTH, L3D_WIDTH, first, last - first);
				}
			btbh_gpu_texture_update_rgba8(layer_atlas, (const uint8_t *)atlas_rgba, 0, 0, L3D_WIDTH, slot_count * ATLAS_SLOT_H);
			btbh_gpu_texture_update_rgba8(layer_water, (const uint8_t *)layer_water_rgba, 0, 0, L3D_WIDTH, slot_count * ATLAS_SLOT_H);
		}
		glint_time += 1.0f / 35.0f;  // about the game's frame rate

		// How fast things move on: the maps at their scroll speeds, explosions drift with them.
		background_speed[0] = 0;
		background_speed[1] = backMove;
		background_speed[2] = backMove2;
		background_speed[3] = backMove3;
		for (int l = 0; l < frame->layer_count; ++l)
			layer_speed[l] = frame->layers[l].type == L3D_EXPLOSION ? explodeMove : 0;
		for (int i = 0; i < frame->background_count; ++i)
			layer_speed[frame->backgrounds[i].layer] = background_speed[frame->backgrounds[i].set & 3];
	}

	dev_part_done("atlas");
	const float logical_w = (float)window_frame.logical_width, logical_h = (float)window_frame.logical_height;
	const Layout3D layout = layout_3d(logical_w, logical_h, dst);
	CanvasQuad quads[MAX_CANVAS_QUADS];
	const int quad_count = layout_quads(&layout, dst, quads);
	build_modern_hud(logical_w, logical_h, &layout);

	if (menu.on)
	{
		// The menu's texts where its boxes are (layout_quads shows the screen's playfield columns at
		// game x 24 and on, the original's place, wherever on the wide playfield the 2D view was).
		menu.map[2] = layout.playfield[2] / l3d_field_w();
		menu.map[0] = layout.playfield[0] + (L3D_PLAYFIELD_X - l3d_field_x()) * menu.map[2];
		menu.map[1] = layout.playfield[1];
		menu.map[3] = layout.playfield[3] / L3D_PLAYFIELD_H;
	}
	if (new_frame || menu.on)
	{
		build_hud(hud, frame, layout.split);
		btbh_gpu_texture_update_rgba8(screen_texture, (const uint8_t *)screen_rgba, 0, 0, SCREEN_W, SCREEN_H);
		hud_panel_hd(hud);
		dev_part_done("hud");
	}
	playfield_text_quads(&layout);
	debug_status_quads(logical_w, logical_h);
	fps_quads(logical_w, logical_h);

	// A screen over the level in the modern UI's style: over the scene, its glass showing the scene
	// blurred (made again only when the scene changes: the game is halted under it).
	bool blur_scene = false;
	if (menu.on && menu.modern)
	{
		const Uint64 key = ((Uint64)l3d_frame_number << 24) ^ ((Uint64)settings3d.shadows << 1) ^ ((Uint64)settings3d.effects << 2) ^
		                   ((Uint64)settings3d.models << 3) ^ ((Uint64)settings3d.camera << 4) ^ ((Uint64)settings3d.ssao << 8) ^
		                   ((Uint64)settings3d.hud_modern << 9) ^ ((Uint64)(int)logical_w << 10) ^ ((Uint64)(int)logical_h << 40);
		if (scene_blur_targets(logical_w, logical_h))
		{
			blur_scene = !scene_blur_valid || key != scene_blur_key;
			scene_blur_key = key;
			frost_texture = scene_blur[SCENE_BLUR_STEPS - 1];
			cover_map[0] = cover_map[1] = 0;
			cover_map[2] = logical_w;
			cover_map[3] = logical_h;
			blur_ready = true;
		}
		const UIView view = { .w = logical_w, .h = logical_h, .pixel = 1.0f / text_density,
		                      .playfield = { layout.playfield[0], layout.playfield[1], layout.playfield[2], layout.playfield[3] },
		                      .menu_over = true };
		ui_build_screen(&view);
		static int software_pointer = -1;
		if (software_pointer < 0)
			software_pointer = SDL_getenv("TYR3D_SOFTWARE_POINTER") != NULL;
		float pointer_x, pointer_y;
		if (software_pointer && mouse_pointer_window(&pointer_x, &pointer_y))
			ui_build_pointer(&view, pointer_x, pointer_y, mouseCursor);
	}

	// Levels with a special view, as JE_starShowVGA shows them.
	const bool upside_down = starShowVGASpecialCode == 1;
	const bool spotlight = starShowVGASpecialCode == 2 && processorType >= 2 && !dark_lighting() && !l3d_sideways;
	if (spotlight && new_frame)
		build_spotlight(&layout, logical_w, logical_h);

	if (slot_count == 0)
	{
		present_canvas(quads, quad_count, spotlight, true, &window_frame);
		blur_ready = false;
		return;
	}

	// Playfield rectangle in NDC (y up) of the whole window. Seen from the side, the view turned
	// a quarter is fitted to the window (beside the panel) from a little way in on the left: the
	// playfield's bottom edge there, as tall as the window, and the window's rest ahead of it (a
	// view as wide as the window, so the far right still looks down onto the level).
	float px0 = layout.playfield[0], px1 = layout.playfield[0] + layout.playfield[2];
	float py0 = layout.playfield[1], py1 = layout.playfield[1] + layout.playfield[3];
	const bool sideways = l3d_sideways;  // (the menus over the level too: it turned back under them)
	if (sideways)
	{
		const float room_w = layout.panel[2] > 0 ? layout.panel[0] : logical_w;
		px0 = room_w * 0.06f;
		px1 = room_w;
		py0 = 0;
		py1 = logical_h;
	}
	const float ndc_rect[4] = {
		px0 / logical_w * 2 - 1,
		1 - py1 / logical_h * 2,
		px1 / logical_w * 2 - 1,
		1 - py0 / logical_h * 2,
	};
	// (The view's own aspect: seen from the side, the rectangle's height is its width.)
	const float viewport_aspect = sideways ? (py1 - py0) / (px1 - px0) : (px1 - px0) / (py1 - py0);

	// Layer heights increase in draw order, so depth agrees with the 2D drawing order.
	float heights[L3D_MAX_LAYERS];
	float reference_height = l3d_layer_height(L3D_PLAYER) * rgpu_camera.height_scale;
	for (int l = 0; l < frame->layer_count; ++l)
	{
		float height = l3d_layer_height(frame->layers[l].type) * rgpu_camera.height_scale;
		if (l > 0 && height < heights[l - 1] + LAYER_STEP)
			height = heights[l - 1] + LAYER_STEP;
		heights[l] = height;
	}

	// The view shakes (p3d_shake, Screen Shake): its picture moves along smooth noise, a new turn every couple
	// of ticks and eased between them (between ticks too), as far as the shake squared; the strongest shakes
	// draw it in a little too, a kick. (The mouse still finds the game's points in the steady view.)
	float shaken[4];
	memcpy(shaken, ndc_rect, sizeof(shaken));
	if (p3d_shake > 0 && settings3d.shake)
	{
		const float t = ((float)l3d_frame_number + ahead) * 0.6f;
		const float amount = p3d_shake * p3d_shake * 0.016f;
		const float sx = smooth_noise(t, 1) * amount, sy = smooth_noise(t, 2) * amount * 0.8f;
		const float kick = p3d_shake * p3d_shake * p3d_shake * 0.02f;
		const float cx = (shaken[0] + shaken[2]) / 2, cy = (shaken[1] + shaken[3]) / 2;
		for (int i = 0; i < 4; i += 2)
		{
			shaken[i] = cx + (shaken[i] - cx) * (1 + kick) + sx;
			shaken[i + 1] = cy + (shaken[i + 1] - cy) * (1 + kick) + sy;
		}
	}
	const Camera3D camera = fit_camera(reference_height, viewport_aspect, shaken, upside_down, sideways, l3d_chase && !sideways);
	set_alignment(&camera, reference_height);
	shown_view = (ShownView){ true, fit_camera(reference_height, viewport_aspect, ndc_rect, upside_down, sideways, l3d_chase && !sideways),
	                          reference_height, logical_w, logical_h };
	value_text_quads(frame, &layout);
	bool composed[L3D_MAX_BACKGROUNDS];
	b3d_composed_backgrounds(frame, composed);
	// What stands on the ground stands on it as drawn, the layers' objects in the game's order
	// (stand_lift, layer_base): with the planes' heights and the camera known.
	const Uint64 lift_start = SDL_GetPerformanceCounter();
	dev_part_done("camera");
	setup_stand(frame, composed, heights);
	compute_object_lifts(frame, heights);
	hide_in_solids(frame);
	profile_lift_ticks += SDL_GetPerformanceCounter() - lift_start;
	dev_part_done("lifts");
	add_outside_shade(&camera, reference_height, layout.panel[2] > 0 ? layout.panel[0] : logical_w, logical_w, logical_h);
	prepare_tile_atlas();

	// FSR 3's motion: how the maps moved since the last present (render_gpu_motion.c). A layer's pixels move with its
	// background's map, the explosions' with their drift (0); the rest stand.
	motion_begin(frame);
	int layer_set[L3D_MAX_LAYERS];
	for (int l = 0; l < frame->layer_count; ++l)
		layer_set[l] = frame->layers[l].type == L3D_EXPLOSION ? 0 : -1;
	for (int i = 0; i < frame->background_count; ++i)
		layer_set[frame->backgrounds[i].layer] = frame->backgrounds[i].set;

	dev_part_done("motion");
	int instance_count = 0;
	int batch_count = 0;
	for (int l = 0; l < frame->layer_count; ++l)
	{
		const int slot = slot_of_layer[l];
		if (slot < 0)
			continue;
		// TYR3D_TILES_ONLY: background layers are left out, so only the map's tiles show them.
		static int tiles_only = -1;
		if (tiles_only < 0)
			tiles_only = SDL_getenv("TYR3D_TILES_ONLY") != NULL;
		if (tiles_only && native[l])
			continue;

		Mat4 transform = mat4_identity();
		transform.m[0] = L3D_WIDTH;
		transform.m[10] = L3D_ROWS;
		transform.m[13] = heights[l];
		transform.m[14] = -L3D_OVERSCAN + layer_speed[l] * ahead;
		write_instance(instances + instance_count * 24, &transform, 1.0f);
		motion_shift_set(instances + instance_count * 24, &transform, layer_set[l]);

		// Layers are opaque with an alpha cutoff, so they and the models occlude each other by depth.
		BTBHGPUSceneGeometryBatch *b = &batches[batch_count++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = quad_mesh;
		b->first_instance = instance_count++;
		b->instance_count = 1;
		b->albedo_texture = layer_atlas;
		b->uv_scale_y = (float)L3D_ROWS / ATLAS_H;
		b->uv_offset_y = (float)(slot * ATLAS_SLOT_H) / ATLAS_H;
		b->unlit_enabled = 1;
		b->alpha_cutoff = 0.5f;
		b->ssao_mode = background_layer(frame->layers[l].type) ? BTBH_GPU_SCENE_SSAO_RECEIVE_ONLY : BTBH_GPU_SCENE_SSAO_NONE;
		if (background_layer(frame->layers[l].type))
			set_glints(b, layer_water);
	}

	add_composed_batches(frame, composed, &camera, heights, colors, new_frame, &instance_count, &batch_count);
	dev_part_done("composed");
	add_background_batches(frame, composed, &camera, heights, tile_colors, &instance_count, &batch_count);
	dev_part_done("backgrounds");
	const int first_star_batch = batch_count;
	add_star_batch(frame, composed, &camera, heights, colors, &instance_count, &batch_count);
	// (Deep space lies far under all that casts shadows: none falls on it.)
	const int first_space_batch = batch_count;
	add_planet_batch(frame, &camera, heights, &instance_count, &batch_count);
	// (What is strewn over the part of its plane the window shows, and comes round again across it, by the steady view:
	// by the shaken one the span changed with every jolt, and the gulls, snow and stars leapt over half the screen, many
	// times as far as the picture shook: the user, 2026-12-23.)
	const Camera3D *steady = &shown_view.camera;
	add_nebula_batch(frame, tile_colors, steady, heights, &instance_count, &batch_count);
	add_meteor_batch(frame, steady, heights, &instance_count, &batch_count);
	add_deep_star_batch(frame, steady, heights, colors, &instance_count, &batch_count);
	const int end_space_batch = batch_count;
	dev_part_done("space");
	add_cloud_batches(heights, &camera, new_frame, &instance_count, &batch_count);
	dev_part_done("clouds");
	add_weather_batch(frame, steady, heights, &instance_count, &batch_count);
	add_bird_batch(frame, steady, heights, &instance_count, &batch_count);
	const int first_object_batch = batch_count;
	dev_part_done("weather");
	// (What stands on the ground first, while the solids' covers are marked as such: Draw groups, render_gpu_terrain.c.)
	add_object_batches(frame, colors, true, &instance_count, &batch_count);
	add_volume_batches(frame, true, &instance_count, &batch_count);
	const int first_mark_batch = batch_count;
	add_over_solid_marks(&instance_count, &batch_count);
	const int end_mark_batch = batch_count;
	add_object_batches(frame, colors, false, &instance_count, &batch_count);
	add_volume_batches(frame, false, &instance_count, &batch_count);
	if (settings3d.effects)
		add_debris_batch(&instance_count, &batch_count);
	log_clipping(frame);  // TYR3D_LOG_CLIP
	dev_part_done("objects");

	// Shadows: objects (models and volumetric sprites) cast the sun's shadow; the unlit surfaces
	// (layers, background tiles, volumetric sprites) darken in it, lit models are shaded by it. The
	// see-through ones (clouds, weather), drawn over one another many times, through the plain filter
	// (unlit_enabled 3): the soft one's search would cost too much there.
	static Uint8 casts_shadow[MAX_BATCHES];
	const bool shadows = shadows_enabled();
	for (int i = 0; i < batch_count; ++i)
	{
		casts_shadow[i] = shadows && (i >= first_object_batch || terrain_batch[i]) &&
		                  !(i >= first_object_batch && (glowing_shot_batch[i] || faint_object_batch[i])) &&
		                  !(i >= first_mark_batch && i < end_mark_batch);
		if (shadows && batches[i].unlit_enabled == 1 && (i < first_space_batch || i >= end_space_batch))
			batches[i].unlit_enabled = batches[i].transparency_enabled ? 3 : 2;
	}

	// Particles last: they neither cast nor receive shadows.
	const int first_particle_batch = batch_count;
	if (settings3d.effects)
	{
		add_outlines(&camera, logical_w, logical_h, &instance_count, &batch_count);
		add_particle_batches(frame, frame->space && !stars_covered(), &instance_count, &batch_count);
		add_glow_batch(frame, colors, heights, &instance_count, &batch_count);
	}
	for (int i = first_particle_batch; i < batch_count; ++i)
		casts_shadow[i] = 0;
	dev_part_done("particles");
	// Dark levels: what the shader's darkness doesn't reach (see-through unlit surfaces: clouds,
	// smoke) darkens as much.
	if (starShowVGASpecialCode == 2 && processorType >= 2 && dark_lighting())
		for (int i = 0; i < first_particle_batch; ++i)
			if (batches[i].unlit_enabled != 0 && batches[i].transparency_enabled)
			{
				const float keep = 1.0f - DARK_LEVEL_DARKNESS * 0.8f;
				batches[i].albedo_red = (Uint8)(batches[i].albedo_red * keep);
				batches[i].albedo_green = (Uint8)(batches[i].albedo_green * keep);
				batches[i].albedo_blue = (Uint8)(batches[i].albedo_blue * keep);
			}
	// With the radiance cascades, the pixel art (unlit) takes their light instead of giving it:
	// the light comes from what glows (particles, glows, emissive parts of models).
	if (radiance_cascades_tier() != BTBH_GPU_SCENE_RC_OFF)
		for (int i = 0; i < first_particle_batch; ++i)
			if (batches[i].unlit_enabled != 0)
				batches[i].rc_receiver = 1;

	// The ambient occlusion: none in the stars and deep space, the clouds, weather and gulls (painted, see-through), the
	// particles and glows.
	for (int i = first_star_batch; i < batch_count; ++i)
		if (i < first_object_batch || i >= first_particle_batch)
			batches[i].ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;

	flag_prepass(batch_count);

	BTBHGPUSceneLighting lighting;
	scene_lighting(&lighting, &shown_view.camera, shadows, true);  // (the steady view: the shadows don't shake)
	// On spotlight levels the ship carries a lamp: a spot light up the screen through the cone the
	// game leaves lit (the darkness itself is the overlay, build_spotlight), lighting the models in it.
	if (starShowVGASpecialCode == 2 && processorType >= 2)
	{
		const float ship_x = player[0].x + 7.0f, ship_y = player[0].y + 7.0f;
		const float height = l3d_layer_height(L3D_PLAYER) * rgpu_camera.height_scale + 6.0f;
		const float k = align_scale(height);
		lighting.spot_position_x = align.on ? align.cx + (ship_x - align.cx) * k : ship_x;
		lighting.spot_position_y = height;
		lighting.spot_position_z = align.on ? align.cz + (ship_y - align.cz) * k : ship_y;
		// Up the screen and a little down, as the cone (slope 1: 45 degrees each side) opens.
		const float dir[3] = { 0.0f, -0.25f, -1.0f };
		const float length = sqrtf(dir[0] * dir[0] + dir[1] * dir[1] + dir[2] * dir[2]);
		lighting.spot_direction_x = dir[0] / length;
		lighting.spot_direction_y = dir[1] / length;
		lighting.spot_direction_z = dir[2] / length;
		lighting.spot_range = 260.0f;
		lighting.spot_energy = 2.5f;
		lighting.spot_red = 1.0f;
		lighting.spot_green = 0.95f;
		lighting.spot_blue = 0.85f;
		lighting.spot_falloff = 1.0f;
		lighting.spot_inner_cutoff = cosf(38.0f * (float)M_PI / 180.0f);
		lighting.spot_outer_cutoff = cosf(46.0f * (float)M_PI / 180.0f);
		if (dark_lighting())
		{
			// The level is dark: the lamp lights it, explosions and shots light their
			// surroundings, the brightest pixels (lava, lamps) glow on; the models keep a little
			// of the sky's light.
			lighting.unlit_darkness = DARK_LEVEL_DARKNESS;
			lighting.unlit_glow_threshold = DARK_LEVEL_GLOW;
			lighting.spot_energy = 2.6f;
			lighting.spot_range = 280.0f;
			lighting.spot_falloff = 1.2f;
			lighting.directional_energy *= 1.0f - DARK_LEVEL_DARKNESS;
			lighting.ambient_energy *= 1.0f - DARK_LEVEL_DARKNESS;
			for (int i = 0; i < 27; ++i)
				lighting.irradiance_sh[i] *= 1.0f - DARK_LEVEL_DARKNESS;
		}
	}

	static int explosion_lights = -1;  // TYR3D_EXPLOSION_LIGHTS=0 leaves them out
	if (explosion_lights < 0)
		explosion_lights = SDL_getenv("TYR3D_EXPLOSION_LIGHTS") == NULL || SDL_atoi(SDL_getenv("TYR3D_EXPLOSION_LIGHTS")) != 0;
	static int glow_lights = -1;  // TYR3D_GLOW_LIGHTS=0: shots and other glows don't light their surroundings
	if (glow_lights < 0)
		glow_lights = SDL_getenv("TYR3D_GLOW_LIGHTS") == NULL || SDL_atoi(SDL_getenv("TYR3D_GLOW_LIGHTS")) != 0;
	if (settings3d.effects && explosion_lights)
		add_explosion_lights(&lighting, frame, colors, glow_lights);

	BTBHGPUScenePost post;
	Uint32 render_w, render_h;
	scene_post(&post, &window_frame, &render_w, &render_h);
	if (bright_climate())
		post.exposure = CLIMATE_EXPOSURE;
	bloom_exposed(&post);
	scene_ssao(&post, 1.0f);
	add_radiance_cascades(&post);
	scene_temporal(&post, instance_count);

	// The clouds' medium and the explosions' plumes (render_gpu_volumes.c), for this present alone.
	const bool volumes = set_volumes(frame, &camera, heights);
	const Uint8 *void_rgb = (const Uint8 *)&colors[void_index];
	dev_part_done("lights");
	BTBHGPUSceneReport scene_report;
	const BTBHGPUResult presented = btbh_gpu_window_scene_present_instances_with_visibility(window,
	        shader_paths[SH_MODEL_VERT], shader_paths[SH_ANIMATED_MODEL_VERT],
	        shader_paths[SH_SHADOW_FAST_VERT], shader_paths[SH_SHADOW_FAST_FRAG],
	        shader_paths[SH_SHADOW_VERT], shader_paths[SH_ANIMATED_SHADOW_VERT], shader_paths[SH_SHADOW_FRAG],
	        shader_paths[SH_MODEL_FRAG], shader_paths[SH_MODEL_UNSHADOWED_FRAG],
	        shader_paths[SH_POST_VERT], shader_paths[SH_POST_FRAG],
	        shader_format, render_w, render_h,
	        camera.view_projection.m, camera.right, camera.up, camera.position,
	        &lighting, &post, instances, instance_count, instance_count, batches, NULL, casts_shadow, batch_count,
	        (Uint8)lroundf(255.0f * srgb_to_linear(void_rgb[0])), (Uint8)lroundf(255.0f * srgb_to_linear(void_rgb[1])),
	        (Uint8)lroundf(255.0f * srgb_to_linear(void_rgb[2])), 255, &scene_report);
	perf_frame.encode_ms = scene_report.cpu_prepare_milliseconds + scene_report.cpu_upload_milliseconds +
	                       scene_report.cpu_shadow_encode_milliseconds + scene_report.cpu_geometry_encode_milliseconds +
	                       scene_report.cpu_post_encode_milliseconds;
	dev_part_done("scene");
	perf_frame.batches = batch_count;
	perf_frame.instances = instance_count;
	perf_frame.draws = scene_report.draw_call_count;
	if (volumes)
		clear_volumes();
	if (presented != BTBH_GPU_OK)
	{
		fprintf(stderr, "warning: scene present failed: %s\n", scene_report.message);
		present_canvas(quads, quad_count, spotlight, true, &window_frame);
		blur_ready = false;
		return;
	}
	if (blur_scene)
	{
		BTBHGPUTextureReport capture_report;
		scene_capture = btbh_gpu_window_capture_pending_scene_texture(window, &capture_report);
		if (scene_capture == NULL)
			scene_blur_valid = false;
	}
	if (SDL_getenv("TYR3D_MOTION_LOG") != NULL && ahead == 0 && l3d_frame_number % 35 == 0)
		printf("upscale: asked %d, ran %d, %ux%u\n", post.upscale_mode, scene_report.upscale_mode, render_w, render_h);
	if (SDL_getenv("TYR3D_LOG_RC") != NULL && ahead == 0 && l3d_frame_number % 100 == 0)
		printf("rc: requested %d active %d backend %d fallback %d, %ux%u\n", scene_report.radiance_cascades.requested_tier,
		       scene_report.radiance_cascades.active_tier, scene_report.radiance_cascades.active_backend,
		       scene_report.radiance_cascades.fallback_reason, scene_report.radiance_cascades.internal_width,
		       scene_report.radiance_cascades.internal_height);

	present_canvas(quads, quad_count, spotlight, false, &window_frame);
	dev_part_done("canvas");
	blur_ready = false;
}

