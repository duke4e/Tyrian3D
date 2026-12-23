/*
 * Tyrian3D: lit volumes in the 3D view (the renderer's RFC 0019, btbh 0.27): the clouds of backgrounds 2 and 3 as a
 * medium the sun lights and the models shadow (render_gpu_clouds.c, cloud_fog_fields), and the fire and smoke of big
 * explosions (p3d_plumes). Part of the renderer, see render_gpu_internal.h.
 *
 * The Quality page's Fog picks their quality (medium by default; TYR3D_VOLUMES=off|analytic|low|medium|high for a run);
 * they show with Effects. A frame
 * with nothing to draw costs nothing (the renderer runs none of their passes).
 */
#include "render_gpu_internal.h"
#include "particles3d.h"

static BTBHGPUSceneVolumeQuality volumes_quality(void)
{
	static int quality = -2;
	if (quality == -2)
	{
		const char *value = SDL_getenv("TYR3D_VOLUMES");
		quality = value == NULL ? -1 : SDL_strcasecmp(value, "medium") == 0 ? BTBH_GPU_SCENE_VOLUME_QUALITY_MEDIUM
		        : SDL_strcasecmp(value, "off") == 0 || strcmp(value, "0") == 0 ? BTBH_GPU_SCENE_VOLUME_QUALITY_OFF
		        : SDL_strcasecmp(value, "analytic") == 0 ? BTBH_GPU_SCENE_VOLUME_QUALITY_ANALYTIC
		        : SDL_strcasecmp(value, "low") == 0 ? BTBH_GPU_SCENE_VOLUME_QUALITY_LOW
		        : SDL_strcasecmp(value, "high") == 0 ? BTBH_GPU_SCENE_VOLUME_QUALITY_HIGH
		                                             : BTBH_GPU_SCENE_VOLUME_QUALITY_MEDIUM;
	}
	// (the Quality page's Fog: off, low, medium, high)
	static const BTBHGPUSceneVolumeQuality fog[4] = { BTBH_GPU_SCENE_VOLUME_QUALITY_OFF, BTBH_GPU_SCENE_VOLUME_QUALITY_LOW,
	                                                  BTBH_GPU_SCENE_VOLUME_QUALITY_MEDIUM, BTBH_GPU_SCENE_VOLUME_QUALITY_HIGH };
	const BTBHGPUSceneVolumeQuality chosen = quality >= 0 ? (BTBHGPUSceneVolumeQuality)quality : fog[SDL_clamp(settings3d.fog, 0, 3)];
	return settings3d.effects ? chosen : BTBH_GPU_SCENE_VOLUME_QUALITY_OFF;
}

bool volumes_enabled(void)
{
	return volumes_quality() != BTBH_GPU_SCENE_VOLUME_QUALITY_OFF;
}

// The view depth (along the camera's forward) where the window's corners meet the plane at `height`: the nearest
// and the farthest (a corner whose ray misses the plane: `beyond`).
static void plane_depths(const Camera3D *camera, float height, float beyond, float *nearest, float *farthest)
{
	static const float corners[4][2] = { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } };
	*nearest = 1e9f;
	*farthest = 0;
	for (int i = 0; i < 4; ++i)
	{
		float slope[2];
		ndc_slopes(camera, corners[i], slope);
		// The ray forward + right * slope[0] + up * slope[1]: a step of 1 along it is 1 of view depth.
		const float ray_y = camera->forward[1] + camera->right[1] * slope[0] + camera->up[1] * slope[1];
		const float drop = camera->position[1] - height;
		const float depth = ray_y < -1e-4f && drop > 0 ? drop / -ray_y : beyond;
		*nearest = SDL_min(*nearest, SDL_min(depth, beyond));
		*farthest = SDL_max(*farthest, SDL_min(depth, beyond));
	}
}

// A big explosion's plume: its fire (emission) for its first frames, then smoke, swelling and rising, thinning out.
#define PLUME_FIRE_FRAMES 9.0f     // the fire's glow falls to 1/e in so many frames
#define PLUME_DENSITY 0.065f       // at its thickest
#define PLUME_SMOKE_FRAMES 10.0f   // the smoke thickens over so many frames
#define PLUME_RISE 14.0f           // world units over its life
#define PLUME_OVER_CRAFT 0.25f     // of its density over an enemy, a shot or the ship
#define PLUME_IN_SPACE 0.45f       // and in open space (it stood there as pale blobs where the 2D view has nothing)
#define VOLUME_LOCAL_LIGHTS 0.25f  // the share of the point lights the volumes take
#define VOLUME_SKY 1.4f            // and of the sky
static bool plume_volume(const L3DFrame *frame, const P3DPlume *p, BTBHGPUSceneVolume *v)
{
	const float f = p->age + ahead, t = f / p->life;
	if (t >= 1)
		return false;
	const float own = p->height * rgpu_camera.height_scale;
	const float y = p->y + explodeMove * ahead;
	// (One from the ground rises over the ground's steps as its smoke thickens: a cliff's edge cut it in straight lines.)
	const float in = SDL_min(1.0f, f / PLUME_SMOKE_FRAMES), thick = in * in * (3 - 2 * in);
	const float lift = p->air ? l3d_terrain_headroom : SDL_max(stand_lift(p->x, y, own, NULL), l3d_terrain_headroom * thick);
	const float height = own + lift + PLUME_RISE * sqrtf(t);
	const float k = align_scale(height);
	const float fire = expf(-f / PLUME_FIRE_FRAMES);
	// (Its core: a fifth of its light's reach, growing to a half; flatter than tall at first.)
	const float r = p->radius * (0.2f + 0.3f * sqrtf(t)) * k;
	memset(v, 0, sizeof(*v));
	v->center[0] = align.on ? align.cx + (p->x - align.cx) * k : p->x;
	v->center[1] = height;
	v->center[2] = align.on ? align.cz + (y - align.cz) * k : y;
	// Drawn out a little as it drifts, each its own way (its seed): not a ball.
	const float turn = (float)(p->seed >> 8 & 255) * (2.0f * (float)M_PI / 256.0f), stretch = 1.0f + 0.35f * sqrtf(t);
	v->axis_x[0] = r * stretch * cosf(turn);
	v->axis_x[2] = r * stretch * sinf(turn);
	v->axis_y[1] = r * (0.7f + 0.3f * t);
	v->axis_z[0] = -r / stretch * sinf(turn);
	v->axis_z[2] = r / stretch * cosf(turn);
	v->shape = BTBH_GPU_SCENE_VOLUME_GAUSSIAN;
	// The sun and the sky only: a new flash's light (strong enough for the ground round it) would burn the smoke of the
	// explosions before it white under the fire's particles; its own glow is its emission.
	v->flags = BTBH_GPU_SCENE_VOLUME_NO_LOCAL_LIGHTS;
	// Growing as the fireball (its particles, drawn over it) burns out, thinning slowly as it spreads: a glow inside
	// it while it is young (the particles' additive fire over a bright medium would burn white).
	v->density = PLUME_DENSITY * thick * (1 - t) * (1 - t);
	// (Thin over what still flies or stands under it, as the smoke's puffs are: add_particle_batches.)
	v->density *= (1 - (1 - PLUME_OVER_CRAFT) * craft_under(frame, p->x, y, r)) * (frame->space ? PLUME_IN_SPACE : 1.0f);
	// Grey smoke, darker from the ground (soot), barely warm (brown read as mud over water).
	const float grey = p->air ? 0.42f : 0.34f;
	v->albedo[0] = grey;
	v->albedo[1] = grey * 0.98f;
	v->albedo[2] = grey * 0.96f;
	v->phase_g = 0.25f;
	v->emission[0] = 0.75f * fire;
	v->emission[1] = 0.28f * fire;
	v->emission[2] = 0.06f * fire;
	v->emission_falloff = 0.85f;
	v->noise_strength = 0.95f;  // (wisps, not balls: cells a fifth of its size)
	v->noise_frequency = 5.0f / SDL_max(r, 1.0f);
	// Churning upward, each plume its own.
	v->noise_offset[0] = (float)(p->seed & 1023) * 0.37f;
	v->noise_offset[1] = (float)(p->seed >> 10 & 1023) * 0.37f - f * 0.03f;
	v->noise_offset[2] = (float)(p->seed >> 20 & 1023) * 0.37f;
	return v->density > 1e-4f;
}

bool set_volumes(const L3DFrame *frame, const Camera3D *camera, const float *heights)
{
	const int layer_count = frame->layer_count;
	const BTBHGPUSceneVolumeQuality quality = volumes_quality();
	if (quality == BTBH_GPU_SCENE_VOLUME_QUALITY_OFF)
		return false;
	static BTBHGPUSceneVolumes volumes;
	static BTBHGPUSceneVolume locals[BTBH_GPU_SCENE_MAX_VOLUMES];
	memset(&volumes, 0, sizeof(volumes));
	volumes.quality = (Uint8)quality;
	cloud_fog_fields(volumes.fields);
	int count = 0;
	for (int i = 0; i < p3d_plume_count && count < (int)BTBH_GPU_SCENE_MAX_VOLUMES; ++i)
		count += plume_volume(frame, &p3d_plumes[i], &locals[count]);
	volumes.volume_count = (uint32_t)count;
	volumes.volumes = locals;

	// The grid's slices from the highest that flies (and the plumes over it) down to the ground the window sees.
	const float top = (layer_count > 0 ? heights[layer_count - 1] : 0) + 60.0f;
	float near_top, far_top, near_ground, far_ground;
	plane_depths(camera, top, 4000.0f, &near_top, &far_top);
	plane_depths(camera, heights[0] - 20.0f, 4000.0f, &near_ground, &far_ground);
	volumes.near_distance = SDL_max(1.0f, near_top * 0.9f);
	volumes.far_distance = SDL_max(volumes.near_distance + 10.0f, far_ground);
	volumes.slice_curve = 0.3f;
	// The explosions' lights, strong enough to light the ground round them, would burn a medium round them white.
	volumes.local_light_scale = VOLUME_LOCAL_LIGHTS;
	// More of the sky's light: the clouds in the shadow of a cliff or a craft stay pale, as the slices over them.
	volumes.sky_scale = VOLUME_SKY;
	// No history in a scripted capture (TYR3D_DUMP_DIR), so its pictures don't depend on the frames before; with
	// TYR3D_VOLUMES_HISTORY=1 it keeps it, as play does (to see the god rays settle in captures).
	if (SDL_getenv("TYR3D_DUMP_DIR") != NULL && SDL_getenv("TYR3D_VOLUMES_HISTORY") == NULL)
		volumes.flags |= BTBH_GPU_SCENE_VOLUMES_NO_TEMPORAL;

	BTBHGPUSceneReport report;
	if (btbh_gpu_window_scene_set_volumes(window, &volumes, &report) != BTBH_GPU_OK)
	{
		static bool said = false;
		if (!said)
			fprintf(stderr, "warning: volumes refused: %s\n", report.message);
		said = true;
		return false;
	}
	return true;
}

// After the level's present: the other scenes (the jukebox, Destruct, the rail) draw none.
void clear_volumes(void)
{
	BTBHGPUSceneReport report;
	btbh_gpu_window_scene_set_volumes(window, NULL, &report);
	if (SDL_getenv("TYR3D_LOG_VOLUMES") != NULL && ahead == 0 && l3d_frame_number % 60 == 0)
	{
		BTBHGPUSceneVolumeReport r;
		if (btbh_gpu_window_scene_volume_report(window, &r) == BTBH_GPU_OK)
			printf("volumes: quality %u (fallback %u) grid %ux%ux%u, %u drawn %u culled, %.2f ms cpu, %d plumes\n", r.quality,
			       r.fallback_reason, r.grid_width, r.grid_height, r.grid_depth, r.volumes_drawn, r.volumes_culled,
			       r.cpu_encode_milliseconds, p3d_plume_count);
	}
}
