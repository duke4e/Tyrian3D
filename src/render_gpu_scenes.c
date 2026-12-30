/*
 * Tyrian3D: the 3D scenes besides the levels: the store's ship (rgpu_present_showcase), the jukebox's
 * visuals, Destruct's diorama, the levels flown on the rail, the modern UI's screens (rgpu_present_ui)
 * and the items' icons rendered from their models. Part of the renderer, see render_gpu_internal.h.
 */
#include "render_gpu_internal.h"

/* --- The store's ship ---------------------------------------------------------------------- */

static bool present_destruct(void);

/*
 * A box of the store's screen as a scene (see RGPUShowcase): its picture lies on the ground, seen
 * from straight above as the box shows it, models over it lit by the sun and casting their shadows.
 *
 * World: the box spans the playfield's width on the ground (fit_camera with no tilt fits that
 * width exactly at height 0), its bottom on the playfield's bottom edge.
 */
// The placement of a showcase object (its position and turn, before its model's own): on its
// parent's, if it has one.
static Mat4 showcase_placement(const RGPUShowcaseObject *o, const Mat4 *parent, float x, float z, float k)
{
	const Mat4 chain[] = {
		parent != NULL ? mat4_translation(o->x * k, o->height * k, o->y * k) : mat4_translation(x, o->height * k, z),
		mat4_rotation(1, -o->yaw),
		mat4_rotation(0, o->pitch),
		mat4_rotation(2, -o->roll),
	};
	const Mat4 local = mat4_chain((int)COUNTOF(chain), chain);
	return parent != NULL ? mat4_mul(parent, &local) : local;
}

// A model at a placement: footprint in world units, centred on its bounds; or 0, its own size in
// screen pixels (times k, world units per screen pixel) at its own origin.
static void add_showcase_model(int model_index, const Mat4 *placement, float footprint, float k, const Uint32 colors[256],
                               int *instance_count, int *batch_count)
{
	const LoadedModel *loaded = model_index >= 0 && model_index < m3d_model_count ? get_model(model_index) : NULL;
	if (loaded == NULL || loaded->footprint <= 0 || *batch_count >= MAX_BATCHES || *instance_count >= MAX_INSTANCES)
		return;
	const M3DModel *model = &m3d_models[model_index];
	const bool centred = footprint > 0;
	const float scale = centred ? footprint / loaded->footprint : (model->size > 0 ? model->size / loaded->footprint : 1.0f) * k;
	const Mat4 chain[] = {
		*placement,
		mat4_rotation(1, model->yaw),
		mat4_rotation(0, model->pitch),
		mat4_rotation(2, model->roll),
		mat4_scaling(scale),
		centred ? mat4_translation(-loaded->center[0], -loaded->center[1], -loaded->center[2]) : mat4_identity(),
	};
	const Mat4 transform = mat4_chain((int)COUNTOF(chain), chain);
	const int instance = (*instance_count)++;
	write_instance_world(instances + instance * 24, &transform, 1.0f);

	const uint32_t material_count = loaded->material_count > 0 ? loaded->material_count : 1;
	for (uint32_t m = 0; m < material_count && *batch_count < MAX_BATCHES; ++m)
	{
		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_MODEL;
		b->model = loaded->gpu;
		b->first_instance = instance;
		b->instance_count = 1;
		if (loaded->material_count == 0)
			continue;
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
			const Uint8 *c = (const Uint8 *)&colors[loaded->palette_index[m]];
			b->albedo_red = palette_albedo(c[0]);
			b->albedo_green = palette_albedo(c[1]);
			b->albedo_blue = palette_albedo(c[2]);
			palette_emission_of(b, c, loaded->palette_index[m]);
		}
		if (b->albedo_alpha < 255)
			b->transparency_enabled = 1;
	}
}

/*
 * What a showcase's scene shows besides models, as a level's 3D view shows it (the weapon simulator's shots without a
 * model, their glows and the missiles' smoke; the store's ship's engines and shield): placed by the screen's pixels,
 * world x = ox + px * k, z = oz + py * k, heights times k (k world units per screen pixel).
 */
// The sprites with volume (RGPUShowcaseObject.model M3D_VOLUME) at their placements, as add_volume_batches draws them:
// their HD volumes where the 4x sheets have them, unlit, shaded by the mesh; those showing the same sprite share a batch.
static void add_showcase_volumes(const RGPUShowcase *show, const Mat4 *placements, int count, float k, const Uint32 colors[256],
                                 int *instance_count, int *batch_count)
{
	const Uint32 colors_hash = hash_colors(colors);
	float tint[3];
	hd_tint(colors, tint);
	const Mat4 scaling = mat4_scaling(k);
	static bool done[160];
	count = SDL_min(count, (int)COUNTOF(done));
	memset(done, 0, sizeof(done));
	for (int i = 0; i < count; ++i)
	{
		const RGPUShowcaseObject *o = &show->objects[i];
		if (done[i] || o->model != M3D_VOLUME || o->sheet == NULL || *batch_count >= MAX_BATCHES)
			continue;
		VolumeSheet *entry = get_volume_sheet(o->sheet, colors, colors_hash);
		HDSheet *hd = get_hd_sheet(o->sheet);
		BTBHGPUCustomMesh *mesh = hd != NULL ? get_hd_mesh(hd, o->sprite, o->large, o->style, 0) : NULL;
		if (mesh == NULL)
		{
			hd = NULL;
			mesh = entry != NULL ? get_volume_mesh(entry, o->sprite, o->large, o->style, 0) : NULL;
		}
		const int first = *instance_count;
		for (int j = i; j < count; ++j)
		{
			const RGPUShowcaseObject *p = &show->objects[j];
			if (done[j] || p->model != M3D_VOLUME || p->sheet != o->sheet || p->sprite != o->sprite || p->large != o->large ||
			    p->style != o->style)
				continue;
			done[j] = true;
			if (mesh == NULL || *instance_count >= MAX_INSTANCES)
				continue;
			const Mat4 world = mat4_mul(&placements[j], &scaling);
			float *instance = instances + *instance_count * 24;
			write_instance_world(instance, &world, 1.0f);
			if (hd != NULL)
				memcpy(instance + 16, tint, sizeof(tint));
			++*instance_count;
		}
		if (*instance_count == first)
			continue;
		BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = mesh;
		b->first_instance = first;
		b->instance_count = *instance_count - first;
		b->albedo_texture = hd != NULL ? hd->texture : entry->texture;
		b->unlit_enabled = 1;
		b->alpha_cutoff = hd != NULL ? 0.1f : 0.5f;
	}
}

// The glows (RGPUShowcaseGlow), as add_glow_batch draws a level's: soft dots added to what is behind them, facing the
// camera.
static void add_showcase_glows(const RGPUShowcase *show, float ox, float oz, float k, const Uint32 colors[256],
                               int *instance_count, int *batch_count)
{
	const int first = *instance_count;
	for (int g = 0; g < show->glow_count && *instance_count < MAX_INSTANCES; ++g)
	{
		const RGPUShowcaseGlow *glow = &show->glows[g];
		Mat4 transform = mat4_identity();
		transform.m[0] = transform.m[5] = transform.m[10] = glow->size * k;
		transform.m[12] = ox + glow->x * k;
		transform.m[13] = glow->height * k + 0.5f;
		transform.m[14] = oz + glow->y * k;
		float *instance = instances + *instance_count * 24;
		write_instance_world(instance, &transform, 1.0f);
		const Uint8 *c = glow->color != 0 ? (const Uint8 *)&colors[glow->color] : glow->rgb;
		for (int i = 0; i < 3; ++i)
			instance[16 + i] = srgb_to_linear(c[i]) * glow->strength;
		instance[19] = 1.0f;
		++*instance_count;
	}
	if (*instance_count == first || *batch_count >= MAX_BATCHES)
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

// The particles (particles3d.h) in screen pixels, as add_particle_batches draws a level's in open space: smoke (pale,
// thin) blended, sparks and fire added; turned each its own way.
static void add_showcase_particles(float ox, float oz, float k, int *instance_count, int *batch_count)
{
	for (int kind = 0; kind < P3D_KIND_COUNT && *batch_count < MAX_BATCHES; ++kind)
	{
		if (kind == P3D_DEBRIS || kind == P3D_SCORCH || kind == P3D_RING)
			continue;  // (nothing bursts in the simulator)
		const int first = *instance_count;
		for (int i = 0; i < p3d_particle_count && *instance_count < MAX_INSTANCES; ++i)
		{
			const P3DParticle *p = &p3d_particles[i];
			if (p->kind != kind || p->age < 0)
				continue;
			float t = SDL_clamp(p->age / p->life, 0.0f, 1.0f);
			if (kind == P3D_FIRE)
				t *= t;
			Mat4 transform = mat4_identity();
			const float size = p->size * k;
			transform.m[0] = transform.m[5] = transform.m[10] = size;
			if (kind != P3D_GLOW)
			{
				const float angle = p->life * 2.39996f + p->age * 0.02f;
				transform.m[0] = cosf(angle) * size;
				transform.m[1] = sinf(angle) * size;
				transform.m[4] = -sinf(angle) * size;
				transform.m[5] = cosf(angle) * size;
			}
			transform.m[12] = ox + p->x * k;
			transform.m[13] = SDL_max(0.0f, p->height) * k;
			transform.m[14] = oz + p->y * k;
			float *instance = instances + *instance_count * 24;
			write_instance_world(instance, &transform, 1.0f);
			for (int c = 0; c < 3; ++c)
				instance[16 + c] = srgb_to_linear((Uint8)(p->color[c] + (p->end_color[c] - p->color[c]) * t));
			instance[19] = (p->color[3] + (p->end_color[3] - p->color[3]) * t) / 255.0f;
			if (kind == P3D_SMOKE)
			{
				static const float pale[3] = { 0.36f, 0.39f, 0.46f };
				for (int c = 0; c < 3; ++c)
					instance[16 + c] = instance[16 + c] * 0.25f + pale[c] * 0.75f;
				instance[19] *= 0.4f;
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
		b->albedo_texture = kind == P3D_GLOW ? particle_texture : fire_texture;
		b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
		b->unlit_enabled = 1;
		b->transparency_enabled = 1;
		b->blend_mode = kind == P3D_SMOKE ? BTBH_GPU_SCENE_BLEND_ALPHA : BTBH_GPU_SCENE_BLEND_ADDITIVE;
		if (kind != P3D_SMOKE)
			b->depth_compare = BTBH_GPU_SCENE_DEPTH_ALWAYS;
	}
}

// The strongest glows light what is near them, as a level's shots do (add_explosion_lights; TYR3D_GLOW_LIGHTS=0 none):
// a little above the picture under them, reaching round them.
static void add_showcase_lights(BTBHGPUSceneLighting *lighting, const RGPUShowcase *show, float ox, float oz, float k,
                                const Uint32 colors[256])
{
	static int glow_lights = -1;
	if (glow_lights < 0)
		glow_lights = SDL_getenv("TYR3D_GLOW_LIGHTS") == NULL || SDL_atoi(SDL_getenv("TYR3D_GLOW_LIGHTS")) != 0;
	if (!glow_lights)
		return;
	// Its glows as candidates, merged and chosen as a level's (merge_point_lights).
	static PointLight candidates[512];
	static float importance[512];
	int candidate_count = 0;
	for (int g = 0; g < show->glow_count && candidate_count < 512; ++g)
	{
		const RGPUShowcaseGlow *glow = &show->glows[g];
		if (glow->strength <= 0.05f || glow->size <= 1.0f)
			continue;
		const float height = glow->height * k * GLOW_LIGHT_LOW;
		PointLight *out = &candidates[candidate_count];
		out->position[0] = ox + glow->x * k;
		out->position[1] = height;
		out->position[2] = oz + glow->y * k;
		out->radius = height + glow->size * k * GLOW_LIGHT_REACH;
		const Uint8 *c = glow->color != 0 ? (const Uint8 *)&colors[glow->color] : glow->rgb;
		const float peak = SDL_max(SDL_max(c[0], c[1]), SDL_max(c[2], 1));
		for (int i = 0; i < 3; ++i)
			out->color[i] = c[i] / peak;
		out->energy = glow->strength * GLOW_LIGHT_ENERGY;
		importance[candidate_count++] = glow->strength * glow->size;
	}
	const int count = merge_point_lights(lighting, candidates, importance, candidate_count);
	lighting->point_light_count = (uint32_t)count;
}

void rgpu_present_showcase(const SDL_Surface *screen, const RGPUShowcase *show, const SDL_Rect *dst)
{
	BTBHGPUWindowReport window_frame;
	if (!begin_frame(&window_frame))
		return;

	// The screen over everything but where it still shows the illustration; the box's picture
	// without the ship beneath.
	const SDL_Rect *p = &show->pane;
	static Uint32 picture[SCREEN_W * SCREEN_H];
	const Uint8 *pixels = screen_without_texts(screen);
	convert_pixels(pixels, screen_rgba);
	for (int y = 0; y < p->h; ++y)
		for (int x = 0; x < p->w; ++x)
		{
			const int i = (p->y + y) * SCREEN_W + p->x + x;
			picture[y * p->w + x] = rgb_palette[show->backdrop[i]];
			if (pixels[i] == show->transparent[i])
				screen_rgba[i] = 0;
		}
	btbh_gpu_texture_update_rgba8(screen_texture, (const uint8_t *)screen_rgba, 0, 0, SCREEN_W, SCREEN_H);
	btbh_gpu_texture_update_rgba8(showcase_texture, (const uint8_t *)picture, 0, 0, p->w, p->h);
	CanvasQuad quad = whole_screen_quad(dst);
	memcpy(canvas_fade, show->fade, sizeof(canvas_fade));
	hud_quad_count = 0;
	blur_ready = false;
	if (ui_fill_screens())
	{
		// Filling the window's height over its blurred copy (the box's picture where the scene shows).
		static Uint32 whole[SCREEN_W * SCREEN_H];
		for (int i = 0; i < SCREEN_W * SCREEN_H; ++i)
			whole[i] = (screen_rgba[i] >> 24) != 0 ? screen_rgba[i] : rgb_palette[show->backdrop[i]];
		make_blur(whole, (float)window_frame.logical_width, (float)window_frame.logical_height);
		add_surround(dst, (float)window_frame.logical_width, (float)window_frame.logical_height);
		quad.sharp = true;
	}
	screen_text_quads(dst->x, dst->y, dst->w / (float)SCREEN_W, dst->h / (float)SCREEN_H, SCREEN_W, SCREEN_H);

	// The camera: straight down at the box.
	const float logical_w = (float)window_frame.logical_width, logical_h = (float)window_frame.logical_height;
	const float sx = dst->w / (float)SCREEN_W, sy = dst->h / (float)SCREEN_H;
	const float wx0 = dst->x + p->x * sx, wy0 = dst->y + p->y * sy;
	const float wx1 = wx0 + p->w * sx, wy1 = wy0 + p->h * sy;
	const float ndc_rect[4] = { wx0 / logical_w * 2 - 1, 1 - wy1 / logical_h * 2, wx1 / logical_w * 2 - 1, 1 - wy0 / logical_h * 2 };
	const float tilt = rgpu_camera.tilt_degrees;
	rgpu_camera.tilt_degrees = 0;
	const Camera3D camera = fit_camera(0.0f, (wx1 - wx0) / (wy1 - wy0), ndc_rect, false, false, false);
	rgpu_camera.tilt_degrees = tilt;
	shown_view.valid = false;

	const float k = (float)L3D_PLAYFIELD_W / p->w;  // world units per screen pixel
	const float top = L3D_PLAYFIELD_H - p->h * k;
#define SHOWCASE_X(px) (L3D_PLAYFIELD_X + ((px) - p->x) * k)
#define SHOWCASE_Z(py) (top + ((py) - p->y) * k)

	Uint32 colors[256];
	memcpy(colors, rgb_palette, sizeof(colors));
	sync_model_cache();
	int instance_count = 0, batch_count = 0;

	// The picture on the ground.
	{
		Mat4 transform = mat4_identity();
		transform.m[0] = L3D_PLAYFIELD_W;
		transform.m[10] = p->h * k;
		transform.m[12] = L3D_PLAYFIELD_X;
		transform.m[14] = top;
		write_instance_world(instances + instance_count * 24, &transform, 1.0f);
		BTBHGPUSceneGeometryBatch *b = &batches[batch_count++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = quad_mesh;
		b->first_instance = instance_count++;
		b->instance_count = 1;
		b->albedo_texture = showcase_texture;
		b->uv_scale_x = (float)p->w / SCREEN_W;
		b->uv_scale_y = (float)p->h / SCREEN_H;
		b->unlit_enabled = 1;
		b->ssao_mode = BTBH_GPU_SCENE_SSAO_RECEIVE_ONLY;
	}

	const int first_model_batch = batch_count;
	enum { MAX_SHOWCASE_OBJECTS = 160 };
	static Mat4 placements[MAX_SHOWCASE_OBJECTS];
	for (int i = 0; i < show->object_count && i < MAX_SHOWCASE_OBJECTS; ++i)
	{
		const RGPUShowcaseObject *o = &show->objects[i];
		const Mat4 *parent = o->parent >= 0 && o->parent < i ? &placements[o->parent] : NULL;
		placements[i] = showcase_placement(o, parent, SHOWCASE_X(o->x), SHOWCASE_Z(o->y), k);
		const float scale = o->scale > 0 ? o->scale : 1.0f;
		if (o->model != M3D_VOLUME)
			add_showcase_model(o->model, &placements[i], o->size * k * scale, k * scale, colors, &instance_count, &batch_count);
	}
	add_showcase_volumes(show, placements, SDL_min(show->object_count, MAX_SHOWCASE_OBJECTS), k, colors, &instance_count,
	                     &batch_count);
	const float ox = SHOWCASE_X(0), oz = SHOWCASE_Z(0);
#undef SHOWCASE_X
#undef SHOWCASE_Z

	static Uint8 casts_shadow[MAX_BATCHES];
	const bool shadows = shadows_enabled();
	for (int i = 0; i < batch_count; ++i)
	{
		casts_shadow[i] = shadows && i >= first_model_batch;
		if (shadows && batches[i].unlit_enabled == 1)
			batches[i].unlit_enabled = 2;
	}
	// The glows and particles last, as a level's: they neither cast nor take shadows.
	const int first_light_batch = batch_count;
	if (settings3d.effects)
	{
		if (show->particles)
			add_showcase_particles(ox, oz, k, &instance_count, &batch_count);
		add_showcase_glows(show, ox, oz, k, colors, &instance_count, &batch_count);
	}
	for (int i = first_light_batch; i < batch_count; ++i)
	{
		casts_shadow[i] = 0;
		batches[i].ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
	}

	BTBHGPUSceneLighting lighting;
	scene_lighting(&lighting, &camera, shadows, false);
	if (settings3d.effects)
		add_showcase_lights(&lighting, show, ox, oz, k, colors);
	BTBHGPUScenePost post;
	Uint32 render_w, render_h;
	scene_post(&post, &window_frame, &render_w, &render_h);
	scene_ssao(&post, k);

	BTBHGPUSceneReport scene_report;
	const bool drawn = btbh_gpu_window_scene_present_instances_with_visibility(window,
	        shader_paths[SH_MODEL_VERT], shader_paths[SH_ANIMATED_MODEL_VERT],
	        shader_paths[SH_SHADOW_FAST_VERT], shader_paths[SH_SHADOW_FAST_FRAG],
	        shader_paths[SH_SHADOW_VERT], shader_paths[SH_ANIMATED_SHADOW_VERT], shader_paths[SH_SHADOW_FRAG],
	        shader_paths[SH_MODEL_FRAG], shader_paths[SH_MODEL_UNSHADOWED_FRAG],
	        shader_paths[SH_POST_VERT], shader_paths[SH_POST_FRAG],
	        shader_format, render_w, render_h,
	        camera.view_projection.m, camera.right, camera.up, camera.position,
	        &lighting, &post, instances, instance_count, instance_count, batches, NULL, casts_shadow, batch_count,
	        0, 0, 0, 255, &scene_report) == BTBH_GPU_OK;
	if (!drawn)
		fprintf(stderr, "warning: scene present failed: %s\n", scene_report.message);
	present_canvas(&quad, 1, false, !drawn, &window_frame);
	canvas_fade[3] = 0;
	blur_ready = false;
}

/* --- The jukebox's visuals (jukebox3d.h) -------------------------------------------------- */

static BTBHGPUCustomMesh *jukebox_meshes[J3D_SHAPES];
static BTBHGPUTexture *planet_textures[J3D_TEXTURES];

void forget_jukebox_scene(void)
{
	memset(jukebox_meshes, 0, sizeof(jukebox_meshes));  // (the window's)
	memset(planet_textures, 0, sizeof(planet_textures));
}

BTBHGPUCustomMesh *jukebox_mesh(J3DShape shape)
{
	if (shape == J3D_GLOW || shape == J3D_RING || shape == J3D_DOT)
		return billboard_mesh;
	if (jukebox_meshes[shape] == NULL)
	{
		const float *vertices;
		const Uint32 *indices;
		int vertex_count, index_count;
		jukebox3d_mesh(shape, &vertices, &vertex_count, &indices, &index_count);
		BTBHGPUCustomMeshReport report;
		jukebox_meshes[shape] = btbh_gpu_window_custom_mesh_create(window, vertices, (size_t)vertex_count * 24 * sizeof(float),
		                                                           (uint32_t)vertex_count, indices, (uint32_t)index_count, &report);
		if (jukebox_meshes[shape] == NULL)
			fprintf(stderr, "warning: jukebox mesh: %s\n", report.message);
	}
	return jukebox_meshes[shape];
}

// The order the items are drawn in batches: by shape, look and texture (models each their own).
static int jukebox_key(const J3DItem *it)
{
	return (it->shape * 3 + it->look) * J3D_TEXTURES + (it->textured < J3D_TEXTURES ? it->textured : 0);
}

#define JUKEBOX_SSAO_UNIT 0.15f  // (the jukebox's world units per game pixel, for the ambient occlusion: scene_ssao)

// The jukebox's scene over the whole window, under its panel (whose glass shows it blurred). True if
// it was drawn.
static bool present_jukebox_scene(const BTBHGPUWindowReport *frame)
{
	const float w = (float)frame->logical_width, h = (float)frame->logical_height;
	const UIMenu *published = ui_published();
	const J3DScene *js = ui_published_is(UI_SCREEN_ENDING) ? jukebox3d_ending_frame(w, h)
	                   : jukebox3d_frame(w, h, published != NULL && !published->jukebox.hidden);
	for (int i = 0; i < js->item_count; ++i)
	{
		const int t = js->items[i].textured;
		if (t > J3D_UNTEXTURED && t < J3D_TEXTURES && planet_textures[t] == NULL)
		{
			int tw, th;
			const Uint32 *pixels = jukebox3d_planet_texture((J3DTexture)t, &tw, &th);
			planet_textures[t] = create_texture_filtered(tw, th, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, BTBH_GPU_TEXTURE_FILTER_LINEAR);
			btbh_gpu_texture_update_rgba8(planet_textures[t], (const uint8_t *)pixels, 0, 0, (uint32_t)tw, (uint32_t)th);
		}
	}

	// The items in batches of the same shape, look and texture.
	enum { KEYS = J3D_SHAPES * 3 * J3D_TEXTURES };
	static int order[J3D_MAX_ITEMS];
	int starts[KEYS + 1] = { 0 };
	for (int i = 0; i < js->item_count; ++i)
		++starts[jukebox_key(&js->items[i]) + 1];
	for (int k = 0; k < KEYS; ++k)
		starts[k + 1] += starts[k];
	int fill[KEYS];
	memcpy(fill, starts, sizeof(fill));
	for (int i = 0; i < js->item_count; ++i)
		order[fill[jukebox_key(&js->items[i])]++] = i;

	// (The ships' palette colours as the store shows them.)
	Uint32 colors[256];
	const SDL_Color *store = palettes[pcxpal[0]];
	for (int i = 0; i < 256; ++i)
		colors[i] = pack_rgba(store[i].r, store[i].g, store[i].b);
	sync_model_cache();
	int instance_count = 0, batch_count = 0;
	for (int k = 0; k < KEYS; ++k)
	{
		if (starts[k] == starts[k + 1])
			continue;
		const J3DItem *first = &js->items[order[starts[k]]];
		if (first->shape == J3D_MODEL)
		{
			for (int n = starts[k]; n < starts[k + 1]; ++n)
			{
				const J3DItem *it = &js->items[order[n]];
				Mat4 placement;
				memcpy(placement.m, it->m, sizeof(placement.m));
				add_showcase_model(it->model, &placement, 1.0f, 1.0f, colors, &instance_count, &batch_count);
			}
			continue;
		}
		BTBHGPUCustomMesh *mesh = jukebox_mesh((J3DShape)first->shape);
		if (mesh == NULL || batch_count >= MAX_BATCHES)
			continue;
		const int first_instance = instance_count;
		for (int n = starts[k]; n < starts[k + 1] && instance_count < MAX_INSTANCES; ++n)
		{
			const J3DItem *it = &js->items[order[n]];
			Mat4 m;
			memcpy(m.m, it->m, sizeof(m.m));
			if (it->shape == J3D_RING || it->shape == J3D_DOT)
			{
				// (The quad's y along the shape's z: lying in its XZ plane.)
				for (int c = 0; c < 4; ++c)
				{
					const float t = m.m[4 + c];
					m.m[4 + c] = m.m[8 + c];
					m.m[8 + c] = t;
				}
			}
			float *instance = instances + instance_count * 24;
			write_instance_world(instance, &m, 1.0f);
			memcpy(instance + 16, it->color, 4 * sizeof(float));
			++instance_count;
		}
		BTBHGPUSceneGeometryBatch *b = &batches[batch_count++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = mesh;
		b->first_instance = (uint32_t)first_instance;
		b->instance_count = (uint32_t)(instance_count - first_instance);
		b->roughness = js->roughness;
		b->metalness = js->metalness;
		if (first->textured > J3D_UNTEXTURED && first->textured < J3D_TEXTURES)
			b->albedo_texture = planet_textures[first->textured];
		if (first->look != J3D_LIT)
			b->unlit_enabled = 1;
		if (first->look == J3D_ADDITIVE)
		{
			b->transparency_enabled = 1;
			b->blend_mode = BTBH_GPU_SCENE_BLEND_ADDITIVE;
			b->albedo_texture = first->shape == J3D_RING ? ring_texture : particle_texture;
			if (first->shape == J3D_GLOW)
				b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
		}
	}

	BTBHGPUSceneLighting lighting;
	memset(&lighting, 0, sizeof(lighting));
	lighting.spot_falloff = 1.0f;
	lighting.spot_inner_cutoff = 0.92388f;
	lighting.spot_outer_cutoff = 0.70711f;
	lighting.spot_range = 50.0f;
	lighting.ambient_red = js->ambient[0];
	lighting.ambient_green = js->ambient[1];
	lighting.ambient_blue = js->ambient[2];
	lighting.ambient_energy = js->ambient_energy;
	lighting.directional_x = js->sun[0];
	lighting.directional_y = js->sun[1];
	lighting.directional_z = js->sun[2];
	lighting.directional_energy = js->sun_energy;
	lighting.directional_red = js->sun_color[0];
	lighting.directional_green = js->sun_color[1];
	lighting.directional_blue = js->sun_color[2];
	lighting.point_light_count = (uint32_t)SDL_min(js->light_count, BTBH_GPU_SCENE_POINT_LIGHTS);
	memcpy(lighting.point_lights, js->lights, sizeof(float) * 8 * lighting.point_light_count);

	BTBHGPUScenePost post;
	Uint32 render_w, render_h;
	scene_post(&post, frame, &render_w, &render_h);
	scene_ssao(&post, JUKEBOX_SSAO_UNIT);
	post.bloom_enabled = settings3d.effects && js->bloom > 0;
	post.bloom_intensity = settings3d.effects ? js->bloom : 0;
	post.bloom_threshold = js->bloom_threshold;
	post.bloom_soft_knee = 0.25f / js->bloom_threshold;
	post.bloom_scatter = 0.78f;
	// (Fading in and out as the jukebox's palette does.)
	post.exposure = js->exposure * ui_screen_fade();
	bloom_exposed(&post);

	// The panel's glass: the scene blurred, made again each frame (it moves).
	if (scene_blur_targets(w, h))
	{
		frost_texture = scene_blur[SCENE_BLUR_STEPS - 1];
		cover_map[0] = cover_map[1] = 0;
		cover_map[2] = w;
		cover_map[3] = h;
		blur_ready = true;
	}
	BTBHGPUSceneReport report;
	const bool drawn = btbh_gpu_window_scene_present_instances_with_visibility(window,
	        shader_paths[SH_MODEL_VERT], shader_paths[SH_ANIMATED_MODEL_VERT],
	        shader_paths[SH_SHADOW_FAST_VERT], shader_paths[SH_SHADOW_FAST_FRAG],
	        shader_paths[SH_SHADOW_VERT], shader_paths[SH_ANIMATED_SHADOW_VERT], shader_paths[SH_SHADOW_FRAG],
	        shader_paths[SH_MODEL_FRAG], shader_paths[SH_MODEL_UNSHADOWED_FRAG],
	        shader_paths[SH_POST_VERT], shader_paths[SH_POST_FRAG],
	        shader_format, render_w, render_h,
	        js->view_projection, js->right, js->up, js->position,
	        &lighting, &post, instances, (uint32_t)instance_count, (uint32_t)instance_count, batches, NULL, NULL, (uint32_t)batch_count,
	        0, 0, 1, 255, &report) == BTBH_GPU_OK;  // (linear: a blue-black)
	if (!drawn)
	{
		fprintf(stderr, "warning: jukebox scene failed: %s\n", report.message);
		return false;
	}
	if (blur_ready)
	{
		BTBHGPUTextureReport capture_report;
		scene_capture = btbh_gpu_window_capture_pending_scene_texture(window, &capture_report);
		if (scene_capture == NULL)
			blur_ready = false;
	}
	static int profile = -1;
	if (profile < 0)
		profile = SDL_getenv("TYR3D_PROFILE") != NULL;
	static int frames = 0;
	static Uint64 since = 0;
	if (profile && ++frames % 240 == 0)
	{
		const Uint64 now = SDL_GetTicksNS();
		printf("jukebox: %.1f frames a second, %d items, %d instances, %d batches, %d lights; cpu prepare %.2f ms, encode %.2f ms\n",
		       since != 0 ? 240 * 1e9 / (double)(now - since) : 0.0, js->item_count, instance_count, batch_count, js->light_count,
		       report.cpu_prepare_milliseconds, report.cpu_geometry_encode_milliseconds);
		since = now;
	}
	return true;
}

/* --- Destruct (destruct3d.h) ------------------------------------------------------------------- */

static BTBHGPUCustomMesh *destruct_chunks[D3_CHUNKS];
static unsigned int destruct_chunks_made[D3_CHUNKS];
static BTBHGPUCustomMesh *destruct_land = NULL, *destruct_sphere = NULL;
static unsigned int destruct_land_made = 0;
static BTBHGPUTexture *destruct_sky = NULL, *destruct_planet = NULL, *destruct_glow = NULL;
static unsigned int destruct_glow_made = 0;

void forget_destruct_scene(void)
{
	// (The window's.)
	memset(destruct_chunks, 0, sizeof(destruct_chunks));
	memset(destruct_chunks_made, 0, sizeof(destruct_chunks_made));
	destruct_land = destruct_sphere = NULL;
	destruct_land_made = destruct_glow_made = 0;
	destruct_sky = destruct_planet = destruct_glow = NULL;
}

// A mesh of destruct3d's on the GPU, made again or updated (NULL when it is empty).
static BTBHGPUCustomMesh *destruct_mesh(BTBHGPUCustomMesh *mesh, const D3Mesh *m)
{
	if (m->vertex_count == 0 || m->index_count == 0)
	{
		if (mesh != NULL)
			btbh_gpu_custom_mesh_destroy(mesh);
		return NULL;
	}
	BTBHGPUCustomMeshReport report;
	const uint32_t bytes = (uint32_t)m->vertex_count * 24 * sizeof(float);
	if (mesh != NULL && btbh_gpu_custom_mesh_update(mesh, m->vertices, bytes, m->indices, (uint32_t)m->index_count, &report) == BTBH_GPU_OK)
		return mesh;
	if (mesh != NULL)
		btbh_gpu_custom_mesh_destroy(mesh);
	mesh = btbh_gpu_window_custom_mesh_create(window, m->vertices, bytes, (uint32_t)m->vertex_count, m->indices, (uint32_t)m->index_count,
	                                          &report);
	if (mesh == NULL)
		fprintf(stderr, "warning: destruct mesh: %s\n", report.message);
	return mesh;
}

static BTBHGPUTexture *destruct_texture(const Uint32 *rgba, int w, int h)
{
	BTBHGPUTexture *t = create_texture_filtered(w, h, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	btbh_gpu_texture_update_rgba8(t, (const uint8_t *)rgba, 0, 0, (uint32_t)w, (uint32_t)h);
	return t;
}

// A batch of one mesh, lit, its colours the mesh's.
static BTBHGPUSceneGeometryBatch *destruct_batch(BTBHGPUCustomMesh *mesh, const Mat4 *world, float brightness, int *instance_count,
                                                 int *batch_count)
{
	if (mesh == NULL || *batch_count >= MAX_BATCHES || *instance_count >= MAX_INSTANCES)
		return NULL;
	write_instance_world(instances + *instance_count * 24, world, brightness);
	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = mesh;
	b->first_instance = (uint32_t)(*instance_count)++;
	b->instance_count = 1;
	return b;
}

// The quad mesh (unit, in its XZ plane) over corners a (its uv 0,0), b (1,0) and d (0,1).
static Mat4 destruct_quad(const float a[3], const float b[3], const float d[3])
{
	Mat4 m = mat4_identity();
	for (int i = 0; i < 3; ++i)
	{
		m.m[0 + i] = b[i] - a[i];
		m.m[8 + i] = d[i] - a[i];
		m.m[12 + i] = a[i];
	}
	// (Its y: across it, for its normal.)
	const float *x = &m.m[0], *z = &m.m[8];
	m.m[4] = x[1] * z[2] - x[2] * z[1];
	m.m[5] = x[2] * z[0] - x[0] * z[2];
	m.m[6] = x[0] * z[1] - x[1] * z[0];
	const float length = sqrtf(m.m[4] * m.m[4] + m.m[5] * m.m[5] + m.m[6] * m.m[6]);
	for (int i = 4; i < 7; ++i)
		m.m[i] = length > 0 ? m.m[i] / length : 0;
	return m;
}

// A glow facing the camera (additive): at x, y, z, size across, its colour (linear, may be over 1).
static void destruct_glow_at(float x, float y, float z, float size, const float colour[3], BTBHGPUTexture *texture, int *instance_count)
{
	if (*instance_count >= MAX_INSTANCES)
		return;
	Mat4 m = mat4_identity();
	m.m[0] = m.m[5] = m.m[10] = size;
	m.m[12] = x;
	m.m[13] = y;
	m.m[14] = z;
	float *instance = instances + *instance_count * 24;
	write_instance_world(instance, &m, 1.0f);
	memcpy(instance + 16, colour, 3 * sizeof(float));
	instance[19] = 1;
	(void)texture;
	++*instance_count;
}

static void destruct_glow_batch(int first, int count, BTBHGPUTexture *texture, int *batch_count)
{
	if (count <= 0 || *batch_count >= MAX_BATCHES)
		return;
	BTBHGPUSceneGeometryBatch *b = &batches[(*batch_count)++];
	init_batch(b);
	b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
	b->custom_mesh = billboard_mesh;
	b->first_instance = (uint32_t)first;
	b->instance_count = (uint32_t)count;
	b->albedo_texture = texture;
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ADDITIVE;
	b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
}

// The sun's shadow over the field and the ridge (an orthographic view along the light).
static void destruct_shadow(const float sun[3], float out[16])
{
	const float centre[3] = { D3_W / 2.0f, 100.0f, -30.0f };
	const float radius = 260.0f, depth = 600.0f;
	const float hint[3] = { 0, 0, -1 };
	float right[3] = { hint[1] * sun[2] - hint[2] * sun[1], hint[2] * sun[0] - hint[0] * sun[2], hint[0] * sun[1] - hint[1] * sun[0] };
	const float rl = sqrtf(right[0] * right[0] + right[1] * right[1] + right[2] * right[2]);
	for (int i = 0; i < 3; ++i)
		right[i] /= rl;
	const float up[3] = { sun[1] * right[2] - sun[2] * right[1], sun[2] * right[0] - sun[0] * right[2], sun[0] * right[1] - sun[1] * right[0] };
	float eye[3];
	for (int i = 0; i < 3; ++i)
		eye[i] = centre[i] - sun[i] * depth;
	Mat4 view = mat4_identity();
	float dots[3] = { 0, 0, 0 };
	for (int i = 0; i < 3; ++i)
	{
		view.m[i * 4 + 0] = right[i];
		view.m[i * 4 + 1] = up[i];
		view.m[i * 4 + 2] = sun[i];
		view.m[i * 4 + 3] = 0;
		dots[0] += right[i] * eye[i];
		dots[1] += up[i] * eye[i];
		dots[2] += sun[i] * eye[i];
	}
	view.m[12] = -dots[0];
	view.m[13] = -dots[1];
	view.m[14] = -dots[2];
	view.m[15] = 1;
	Mat4 projection = { { 0 } };
	projection.m[0] = 1.0f / radius;
	projection.m[5] = 1.0f / radius;
	projection.m[10] = 1.0f / (2 * depth);
	projection.m[15] = 1.0f;
	const Mat4 result = mat4_mul(&projection, &view);
	memcpy(out, result.m, sizeof(result.m));
}

// Destruct's scene over the whole window and its screen's panels over it; false if it couldn't be drawn.
static bool present_destruct(void)
{
	BTBHGPUWindowReport frame;
	if (!begin_frame(&frame))
		return true;  // (nothing to show this time)
	const Uint64 started = SDL_GetPerformanceCounter();
	hud_quad_count = 0;
	canvas_fade[3] = 0;
	shown_view.valid = false;
	const float w = (float)frame.logical_width, h = (float)frame.logical_height;
	const D3Tick *tick = destruct3d_state();
	D3Camera camera;
	destruct3d_camera(w / SDL_max(h, 1.0f), &camera);

	// The GPU's copies: the ridge's chunks that changed, the land, the pictures.
	for (int c = 0; c < D3_CHUNKS; ++c)
	{
		D3Mesh m;
		const unsigned int made = destruct3d_chunk(c, &m);
		if (made != destruct_chunks_made[c])
		{
			destruct_chunks[c] = destruct_mesh(destruct_chunks[c], &m);
			destruct_chunks_made[c] = made;
		}
	}
	{
		D3Mesh m;
		const unsigned int made = destruct3d_back(&m);
		if (made != destruct_land_made)
		{
			destruct_land = destruct_mesh(destruct_land, &m);
			destruct_land_made = made;
		}
	}
	float planet_centre[3], planet_radius;
	{
		D3Mesh m;
		destruct3d_planet(&camera, &m, planet_centre, &planet_radius);
		if (destruct_sphere == NULL)
			destruct_sphere = destruct_mesh(NULL, &m);
	}
	if (destruct_sky == NULL)
	{
		int tw, th;
		const Uint32 *rgba = destruct3d_sky(&tw, &th);
		destruct_sky = destruct_texture(rgba, tw, th);
		rgba = destruct3d_planet_texture(&tw, &th);
		destruct_planet = destruct_texture(rgba, tw, th);
		destruct_glow = create_texture_filtered(D3_W, D3_H, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	}
	const Uint32 *glow_rgba;
	bool glowing;
	const Uint64 meshes_made = SDL_GetPerformanceCounter();
	const unsigned int glow_made = destruct3d_glow(&glow_rgba, &glowing);
	if (glow_made != destruct_glow_made)
	{
		btbh_gpu_texture_update_rgba8(destruct_glow, (const uint8_t *)glow_rgba, 0, 0, D3_W, D3_H);
		destruct_glow_made = glow_made;
	}

	int instance_count = 0, batch_count = 0;
	static Uint8 casts_shadow[MAX_BATCHES];
	memset(casts_shadow, 0, sizeof(casts_shadow));
	const bool shadows = shadows_enabled();
	// The sky, far away.
	{
		const Mat4 m = destruct_quad(camera.sky[0], camera.sky[1], camera.sky[3]);
		BTBHGPUSceneGeometryBatch *b = destruct_batch(quad_mesh, &m, 1.0f, &instance_count, &batch_count);
		if (b != NULL)
		{
			b->albedo_texture = destruct_sky;
			b->unlit_enabled = 1;
			b->ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
		}
	}
	// The planet, lit by the sun.
	{
		const Mat4 chain[] = { mat4_translation(planet_centre[0], planet_centre[1], planet_centre[2]), mat4_scaling(planet_radius),
		                       mat4_rotation(0, 18.0f) };
		const Mat4 m = mat4_chain((int)COUNTOF(chain), chain);
		BTBHGPUSceneGeometryBatch *b = destruct_batch(destruct_sphere, &m, 1.0f, &instance_count, &batch_count);
		if (b != NULL)
		{
			b->albedo_texture = destruct_planet;
			b->roughness = 0.95f;
			b->ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
		}
	}
	// The land behind, the ridge.
	{
		const Mat4 m = mat4_identity();
		BTBHGPUSceneGeometryBatch *b = destruct_batch(destruct_land, &m, 1.0f, &instance_count, &batch_count);
		if (b != NULL)
		{
			b->roughness = 0.95f;
		}
		for (int c = 0; c < D3_CHUNKS; ++c)
		{
			b = destruct_batch(destruct_chunks[c], &m, 1.0f, &instance_count, &batch_count);
			if (b != NULL)
			{
				b->roughness = 0.92f;
				casts_shadow[batch_count - 1] = shadows;
			}
		}
	}
	// The units and the walls: their models (tools/blender/models/destruct), facing the other side, the
	// parts that aim turned by the unit's angle, a helicopter's rotor turning; the game's sprites with
	// volume where a model is missing.
	{
		enum { UNIT_KINDS = 8, HELI = 7 };
		static const char *const names[UNIT_KINDS] = { "tank", "nuke", "dirt", "satellite", "magnet", "laser", "jumper", "heli" };
		// The part that aims (or a rotor that turns) and its pivot in the unit's model (game pixels).
		static const struct { const char *name; float x, z; bool sided; } parts[UNIT_KINDS] = {
			{ "tank_barrel", 0.6f, 7.0f, false }, { "nuke_rail", -0.4f, 5.4f, false }, { "dirt_tube", -0.6f, 5.6f, true },
			{ NULL, 0, 0, false }, { NULL, 0, 0, false }, { "laser_head", 0.0f, 10.0f, false }, { NULL, 0, 0, false },
			{ "heli_rotor", 0.4f, 9.9f, false },
		};
		static unsigned int found = ~0u;
		static int unit_models[UNIT_KINDS][2], part_models[UNIT_KINDS][2], wall_model = -1;
		if (found != m3d_generation)
		{
			char name[48];
			for (int t = 0; t < UNIT_KINDS; ++t)
				for (int side = 0; side < 2; ++side)
				{
					snprintf(name, sizeof(name), "destruct_%s_%c", names[t], side == 0 ? 'l' : 'r');
					unit_models[t][side] = m3d_find_model(name);
					part_models[t][side] = -1;
					if (parts[t].name != NULL)
					{
						if (parts[t].sided)
							snprintf(name, sizeof(name), "destruct_%s_%c", parts[t].name, side == 0 ? 'l' : 'r');
						else
							snprintf(name, sizeof(name), "destruct_%s", parts[t].name);
						part_models[t][side] = m3d_find_model(name);
					}
				}
			wall_model = m3d_find_model("destruct_wall");
			found = m3d_generation;
		}
		sync_model_cache();
		const float seconds = SDL_GetTicks() / 1000.0f;
		const Uint32 colors_hash = hash_colors(rgb_palette);
		VolumeSheet *entry = NULL;
		for (int i = 0; i < tick->unit_count + tick->wall_count; ++i)
		{
			const bool wall = i >= tick->unit_count;
			const D3Unit *u = wall ? NULL : &tick->units[i];
			const int model = wall ? wall_model : (u->type >= 0 && u->type < UNIT_KINDS ? unit_models[u->type][u->side] : -1);
			const int first_batch = batch_count;
			if (model >= 0 && wall)
			{
				const D3Wall *w = &tick->walls[i - tick->unit_count];
				const Mat4 m = mat4_translation(w->x + 6.0f, 200.0f - (w->y + 14), -D3_PLANE);
				add_showcase_model(model, &m, 0, 1, rgb_palette, &instance_count, &batch_count);
			}
			else if (model >= 0)
			{
				// (A little larger than the game's sprite, about its foot. A helicopter faces the way it
				// flies and dips its nose as it speeds up.)
				bool facing_right = u->side == 0;
				float tilt = 0;
				if (u->type == HELI)
				{
					if (u->last_move > 2 || u->last_move < -2)
						facing_right = u->last_move > 0;
					tilt = -3.0f * SDL_abs(u->last_move);
				}
				Mat4 mirror = mat4_identity();
				if (!facing_right)
					mirror.m[0] = -1;
				const Mat4 chain[] = { mat4_translation(u->x + 6.0f, 200.0f - u->y, -D3_PLANE), mirror, mat4_rotation(2, tilt), mat4_scaling(1.25f) };
				const Mat4 placement = mat4_chain((int)COUNTOF(chain), chain);
				add_showcase_model(model, &placement, 0, 1, rgb_palette, &instance_count, &batch_count);
				const int part = part_models[u->type][u->side];
				if (part >= 0)
				{
					const Mat4 turn = u->type == HELI ? mat4_rotation(1, seconds * 1440.0f)
					                                  : mat4_rotation(2, u->angle * 180.0f / (float)M_PI);
					const Mat4 part_chain[] = { placement, mat4_translation(parts[u->type].x, parts[u->type].z, 0), turn };
					const Mat4 m = mat4_chain((int)COUNTOF(part_chain), part_chain);
					add_showcase_model(part, &m, 0, 1, rgb_palette, &instance_count, &batch_count);
				}
			}
			else
			{
				if (entry == NULL && (entry = get_volume_sheet(&destructSpriteSheet, rgb_palette, colors_hash)) == NULL)
					continue;
				const float x = wall ? tick->walls[i - tick->unit_count].x : u->x;
				const float top = wall ? tick->walls[i - tick->unit_count].y : u->y - 13;
				const int sprite = wall ? 42 : u->sprite;
				BTBHGPUCustomMesh *mesh = get_volume_mesh(entry, (unsigned int)sprite, false, V3D_STYLE_RAISED, 0);
				const float k = wall ? 1.0f : 1.25f;
				const Mat4 chain[] = { mat4_translation(x + 6, 200 - (top + 14) + 7 * k, -D3_PLANE), mat4_scaling(k), mat4_rotation(0, 90.0f) };
				const Mat4 m = mat4_chain((int)COUNTOF(chain), chain);
				BTBHGPUSceneGeometryBatch *b = destruct_batch(mesh, &m, 1.0f, &instance_count, &batch_count);
				if (b != NULL)
				{
					b->albedo_texture = filtered_volume_texture(entry, rgb_palette, colors_hash, 0);
					b->unlit_enabled = 1;
					b->alpha_cutoff = 0.5f;
				}
			}
			for (int b = first_batch; b < batch_count; ++b)
				casts_shadow[b] = shadows;
		}
	}
	// The field's fire in the game's plane.
	if (glowing)
	{
		const float a[3] = { 0, 200, -D3_PLANE + 1.5f }, b3[3] = { D3_W, 200, -D3_PLANE + 1.5f }, d[3] = { 0, 0, -D3_PLANE + 1.5f };
		const Mat4 m = destruct_quad(a, b3, d);
		BTBHGPUSceneGeometryBatch *b = destruct_batch(quad_mesh, &m, 2.4f, &instance_count, &batch_count);
		if (b != NULL)
		{
			b->albedo_texture = destruct_glow;
			b->unlit_enabled = 1;
			b->transparency_enabled = 1;
			b->blend_mode = BTBH_GPU_SCENE_BLEND_ADDITIVE;
		}
	}
	// The shots, glowing, with their trails; the crosshairs.
	{
		int first = instance_count;
		for (int i = 0; i < tick->shot_count; ++i)
		{
			const D3Shot *s = &tick->shots[i];
			const bool laser = s->type >= 11 && s->type <= 14;  // (the lasers' blue)
			const float hot[3] = { laser ? 0.8f : 4.0f, laser ? 2.2f : 3.0f, laser ? 6.0f : 1.4f };
			for (int k = 0; k < 4; ++k)
			{
				const float f = 1.0f - k * 0.24f;
				const float colour[3] = { hot[0] * f * f, hot[1] * f * f * f, hot[2] * f * f * f };
				destruct_glow_at(s->x - s->xmov * k * 1.4f, 200 - (s->y - s->ymov * k * 1.4f), -D3_PLANE, (k == 0 ? 7.0f : 5.5f) * f,
				                 colour, particle_texture, &instance_count);
			}
		}
		destruct_glow_batch(first, instance_count - first, particle_texture, &batch_count);
		first = instance_count;
		for (int s = 0; s < 2; ++s)
			if (tick->aim[s])
			{
				const float gold[3] = { 1.6f, 1.15f, 0.55f };
				destruct_glow_at(tick->aim_x[s], 200 - tick->aim_y[s], -D3_PLANE + 2, 9.0f, gold, ring_texture, &instance_count);
			}
		destruct_glow_batch(first, instance_count - first, ring_texture, &batch_count);
	}

	// The effects (destruct3d's particles): smoke and clods blended, fire, sparks and shock waves added.
	{
		const D3Particle *particles;
		const int count = destruct3d_particles(&particles);
		for (int kind = 0; kind < D3P_KINDS && batch_count < MAX_BATCHES; ++kind)
		{
			const int first = instance_count;
			for (int i = 0; i < count && instance_count < MAX_INSTANCES; ++i)
			{
				const D3Particle *p = &particles[i];
				if (p->kind != kind)
					continue;
				const float t = SDL_clamp(p->age / SDL_max(p->life, 1.0f), 0.0f, 1.0f);
				Mat4 m = mat4_identity();
				// (Puffs each turned their own way, turning slowly.)
				const float angle = kind == D3P_SMOKE || kind == D3P_FIRE ? p->life * 2.39996f + p->age * 0.03f : 0.0f;
				m.m[0] = cosf(angle) * p->size;
				m.m[1] = sinf(angle) * p->size;
				m.m[4] = -sinf(angle) * p->size;
				m.m[5] = cosf(angle) * p->size;
				m.m[10] = p->size;
				m.m[12] = p->x;
				m.m[13] = p->y;
				m.m[14] = p->z;
				float *instance = instances + instance_count * 24;
				write_instance_world(instance, &m, 1.0f);
				for (int c = 0; c < 4; ++c)
					instance[16 + c] = p->colour[c] + (p->end_colour[c] - p->colour[c]) * t;
				++instance_count;
			}
			if (instance_count == first)
				continue;
			BTBHGPUSceneGeometryBatch *b = &batches[batch_count++];
			init_batch(b);
			b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
			b->custom_mesh = billboard_mesh;
			b->first_instance = (uint32_t)first;
			b->instance_count = (uint32_t)(instance_count - first);
			b->albedo_texture = kind == D3P_SMOKE || kind == D3P_FIRE ? fire_texture : kind == D3P_RING ? ring_texture : particle_texture;
			b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
			b->unlit_enabled = 1;
			b->transparency_enabled = 1;
			b->blend_mode = kind == D3P_SMOKE || kind == D3P_DEBRIS ? BTBH_GPU_SCENE_BLEND_ALPHA : BTBH_GPU_SCENE_BLEND_ADDITIVE;
		}
	}

	BTBHGPUSceneLighting lighting;
	memset(&lighting, 0, sizeof(lighting));
	lighting.spot_falloff = 1.0f;
	lighting.spot_inner_cutoff = 0.92388f;
	lighting.spot_outer_cutoff = 0.70711f;
	lighting.spot_range = 50.0f;
	lighting.ambient_red = 0.55f;
	lighting.ambient_green = 0.56f;
	lighting.ambient_blue = 0.72f;
	lighting.ambient_energy = 0.55f;
	float sun[3] = { 0.5f, -0.78f, -0.45f };
	const float sun_length = sqrtf(sun[0] * sun[0] + sun[1] * sun[1] + sun[2] * sun[2]);
	for (int i = 0; i < 3; ++i)
		sun[i] /= sun_length;
	lighting.directional_x = sun[0];
	lighting.directional_y = sun[1];
	lighting.directional_z = sun[2];
	lighting.directional_energy = 3.6f;
	lighting.directional_red = 1.0f;
	lighting.directional_green = 0.93f;
	lighting.directional_blue = 0.82f;
	set_environment(&lighting);
	for (int i = 0; i < 27; ++i)
		lighting.irradiance_sh[i] *= 0.25f;
	if (shadows)
	{
		btbh_gpu_window_scene_set_directional_shadow_size(window, 2048, 2048);  // (its box is square)
		lighting.directional_shadow_enabled = 1;
		lighting.directional_shadow_softness = 1.0f;
		lighting.directional_shadow_filter = BTBH_GPU_SCENE_SHADOW_FILTER_SOFT;
		destruct_shadow(sun, lighting.directional_shadow_view_projection);
	}
	// The explosions' light.
	for (int i = 0; i < tick->blast_count && lighting.point_light_count < BTBH_GPU_SCENE_POINT_LIGHTS; ++i)
	{
		const D3Blast *e = &tick->blasts[i];
		if (e->type == 2)  // (dirt thrown, no fire)
			continue;
		const float left = 1.0f - e->width / (float)SDL_max(e->max, 1);
		float *l = lighting.point_lights[lighting.point_light_count++];
		l[0] = (float)e->x;
		l[1] = 200.0f - e->y;
		l[2] = -D3_PLANE + 6;
		l[3] = 24.0f + e->max * 2.5f;
		l[4] = 1.0f;
		l[5] = 0.55f;
		l[6] = 0.22f;
		l[7] = 3.0f * left * SDL_min(e->max / 20.0f, 1.5f);
	}

	BTBHGPUScenePost post;
	Uint32 render_w, render_h;
	scene_post(&post, &frame, &render_w, &render_h);
	scene_ssao(&post, 1.0f);
	post.exposure = ui_screen_fade();
	bloom_exposed(&post);

	// The panels' glass: the scene blurred, made again each frame.
	if (scene_blur_targets(w, h))
	{
		frost_texture = scene_blur[SCENE_BLUR_STEPS - 1];
		cover_map[0] = cover_map[1] = 0;
		cover_map[2] = w;
		cover_map[3] = h;
		blur_ready = true;
	}
	BTBHGPUSceneReport report;
	const bool drawn = btbh_gpu_window_scene_present_instances_with_visibility(window,
	        shader_paths[SH_MODEL_VERT], shader_paths[SH_ANIMATED_MODEL_VERT],
	        shader_paths[SH_SHADOW_FAST_VERT], shader_paths[SH_SHADOW_FAST_FRAG],
	        shader_paths[SH_SHADOW_VERT], shader_paths[SH_ANIMATED_SHADOW_VERT], shader_paths[SH_SHADOW_FRAG],
	        shader_paths[SH_MODEL_FRAG], shader_paths[SH_MODEL_UNSHADOWED_FRAG],
	        shader_paths[SH_POST_VERT], shader_paths[SH_POST_FRAG],
	        shader_format, render_w, render_h,
	        camera.view_projection, camera.right, camera.up, camera.position,
	        &lighting, &post, instances, (uint32_t)instance_count, (uint32_t)instance_count, batches, NULL, casts_shadow, (uint32_t)batch_count,
	        2, 2, 5, 255, &report) == BTBH_GPU_OK;
	if (!drawn)
		fprintf(stderr, "warning: destruct scene failed: %s\n", report.message);
	if (drawn && blur_ready)
	{
		BTBHGPUTextureReport capture_report;
		scene_capture = btbh_gpu_window_capture_pending_scene_texture(window, &capture_report);
		if (scene_capture == NULL)
			blur_ready = false;
	}
	else
		blur_ready = false;

	const UIView view = { .w = w, .h = h, .pixel = 1.0f / text_density, .picture = { 0, 0, w, h } };
	ui_build_screen(&view);
	present_canvas(NULL, 0, false, !drawn, &frame);
	blur_ready = false;
	// (TYR3D_PROFILE: frames a second, what a frame takes, of it the ridge's meshes.)
	static int profile = -1;
	if (profile < 0)
		profile = SDL_getenv("TYR3D_PROFILE") != NULL;
	if (profile)
	{
		static int frames = 0;
		static double spent = 0, meshing = 0;
		static Uint64 since = 0;
		const double k = 1000.0 / SDL_GetPerformanceFrequency();
		const Uint64 now = SDL_GetPerformanceCounter();
		spent += (now - started) * k;
		meshing += (meshes_made - started) * k;
		if (++frames == 120)
		{
			printf("destruct: %.1f frames a second, %.2f ms a frame, meshes %.2f ms\n", since != 0 ? 120 * 1000.0 / ((now - since) * k) : 0.0,
			       spent / frames, meshing / frames);
			frames = 0;
			spent = meshing = 0;
			since = now;
		}
	}
	return true;
}

/* --- A level flown on the rail (rail.h) ---------------------------------------------------------- */

// The plants further from the camera than this are drawn simpler, and plainer still beyond the second.
#define RAIL_PLANTS_NEAR 520.0f
#define RAIL_PLANTS_MIDDLE 1100.0f
#define RAIL_SLOTS 8
static struct
{
	int chunk;
	unsigned int generation;
	BTBHGPUCustomMesh *mesh;
	BTBHGPUTexture *texture;
} rail_slots[RAIL_SLOTS];
static BTBHGPUTexture *rail_sky = NULL, *rail_haze = NULL, *rail_clouds = NULL;
static BTBHGPUCustomMesh *rail_cloud_mesh = NULL;

void forget_rail_scene(void)
{
	// (The window's.)
	memset(rail_slots, 0, sizeof(rail_slots));
	rail_sky = rail_haze = rail_clouds = NULL;
	rail_cloud_mesh = NULL;
}

// sRGB to linear, for the instances' colours.
static float rail_linear(float c)
{
	return c <= 0.04045f ? c / 12.92f : powf((c + 0.055f) / 1.055f, 2.4f);
}

/*
 * The rail's clouds: a thin broken layer high over the ground, a sheet that goes along with the camera, its picture
 * (which wraps round) moving under it, thinning out into the haze before the horizon. (The sky was one bare gradient.)
 */
#define RAIL_CLOUD_HEIGHT 640.0f   // over the camera's own height
#define RAIL_CLOUD_PERIOD 3800.0f  // the picture's size
#define RAIL_CLOUD_PACE 0.45f      // of the ground's: they seem that much further off
#define RAIL_CLOUD_FAR 5600.0f     // where the last of them ends

static BTBHGPUTexture *create_rail_clouds(void)
{
	enum { SIZE = 1024 };
	static Uint32 pixels[SIZE * SIZE];
	static float thick[SIZE][SIZE];
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			const float u = (x + 0.5f) / SIZE, v = (y + 0.5f) / SIZE;
			const float ex = nebula_fbm(u * 5, v * 5, 5, 411u) - 0.5f, ey = nebula_fbm(u * 5, v * 5, 5, 431u) - 0.5f;
			const float big = nebula_fbm(u * 5 + ex * 0.9f, v * 5 + ey * 0.9f, 5, 451u);
			const float torn = nebula_fbm(u * 22 + ex * 5, v * 22 + ey * 5, 22, 471u) - 0.5f;
			thick[y][x] = big + torn * 0.24f - 0.5f;
		}
	for (int y = 0; y < SIZE; ++y)
		for (int x = 0; x < SIZE; ++x)
		{
			// Lit from ahead and above: a cloud's far side bright, its thick middle, seen from below, greyer.
			const float t = thick[y][x], towards = thick[(y + SIZE - 14) % SIZE][x];
			const float cover = SDL_clamp(t / 0.16f, 0.0f, 1.0f);
			const float shade = SDL_clamp(1.0f - 0.9f * SDL_max(t - 0.03f, 0.0f) + (t - towards) * 1.1f, 0.76f, 1.0f);
			const Uint8 rgba[4] = { (Uint8)(246 * shade), (Uint8)(249 * shade), (Uint8)SDL_min(255.0f, 255 * (0.12f + 0.88f * shade)),
			                        (Uint8)(255 * 0.86f * cover * cover * (3 - 2 * cover)) };
			memcpy(&pixels[y * SIZE + x], rgba, 4);
		}
	BTBHGPUTextureReport report;
	return btbh_gpu_window_texture_create_rgba8_ex(window, (const uint8_t *)pixels, SIZE, SIZE, 1, BTBH_GPU_TEXTURE_FILTER_LINEAR,
	                                               BTBH_GPU_TEXTURE_WRAP_REPEAT, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, &report);
}

// The sheet round the camera, from a little behind it to where the clouds end, fading out with the distance.
static BTBHGPUCustomMesh *create_rail_cloud_mesh(void)
{
	enum { ACROSS = 24, ALONG = 32, VERTICES = (ACROSS + 1) * (ALONG + 1) };
	static float vertices[VERTICES * 24];
	static uint32_t indices[ACROSS * ALONG * 6];
	memset(vertices, 0, sizeof(vertices));
	for (int j = 0; j <= ALONG; ++j)
		for (int i = 0; i <= ACROSS; ++i)
		{
			const float x = (2.0f * i / ACROSS - 1) * RAIL_CLOUD_FAR, z = 400 - (RAIL_CLOUD_FAR + 400) * j / ALONG;
			float *out = &vertices[(j * (ACROSS + 1) + i) * 24];
			out[0] = x, out[2] = z;
			out[4] = -1;
			out[6] = x / RAIL_CLOUD_PERIOD, out[7] = z / RAIL_CLOUD_PERIOD;
			out[8] = 1, out[11] = 1;
			const float near_by = SDL_clamp((RAIL_CLOUD_FAR - sqrtf(x * x + z * z)) / (RAIL_CLOUD_FAR * 0.75f), 0.0f, 1.0f);
			out[12] = out[13] = out[14] = 1;
			out[15] = near_by * near_by * (3 - 2 * near_by);
		}
	int k = 0;
	for (int j = 0; j < ALONG; ++j)
		for (int i = 0; i < ACROSS; ++i)
		{
			const uint32_t a = (uint32_t)(j * (ACROSS + 1) + i), b = a + 1, c = a + ACROSS + 1, d = c + 1;
			indices[k++] = a, indices[k++] = b, indices[k++] = c;
			indices[k++] = b, indices[k++] = d, indices[k++] = c;
		}
	BTBHGPUCustomMeshReport report;
	return btbh_gpu_window_custom_mesh_create(window, vertices, sizeof(vertices), VERTICES, indices, (uint32_t)k, &report);
}

static void add_rail_clouds(const RailView *v, int *instance_count, int *batch_count)
{
	if (rail_clouds == NULL)
		rail_clouds = create_rail_clouds();
	if (rail_cloud_mesh == NULL)
		rail_cloud_mesh = create_rail_cloud_mesh();
	const Mat4 m = mat4_translation(v->position[0], v->position[1] * 0.5f + RAIL_CLOUD_HEIGHT, v->position[2]);
	BTBHGPUSceneGeometryBatch *b = rail_clouds != NULL ? destruct_batch(rail_cloud_mesh, &m, 1.0f, instance_count, batch_count) : NULL;
	if (b == NULL)
		return;
	b->albedo_texture = rail_clouds;
	b->uv_offset_x = fmodf(v->position[0] * RAIL_CLOUD_PACE / RAIL_CLOUD_PERIOD, 1.0f);
	b->uv_offset_y = fmodf(v->position[2] * RAIL_CLOUD_PACE / RAIL_CLOUD_PERIOD, 1.0f);
	b->unlit_enabled = 1;
	b->transparency_enabled = 1;
	b->blend_mode = BTBH_GPU_SCENE_BLEND_ALPHA;
	b->cull_mode = BTBH_GPU_SCENE_CULL_NONE;
	b->ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
}

// A model at a world point, turned (yaw, pitch, roll: degrees) and scaled: a piece of one object (keep_origin) at its
// own origin, anything else centred on its bounds, its size its game size times the scale.
static void rail_model(const RailObject *o, const Uint32 colors[256], Uint8 *casts, bool shadows, int *instance_count,
                       int *batch_count)
{
	const LoadedModel *loaded = o->model >= 0 && o->model < m3d_model_count ? get_model(o->model) : NULL;
	if (loaded == NULL || loaded->footprint <= 0)
		return;
	const M3DModel *model = &m3d_models[o->model];
	const Mat4 chain[] = { mat4_translation(o->x, o->y, o->z), mat4_rotation(1, o->yaw), mat4_rotation(0, o->pitch),
	                       mat4_rotation(2, o->roll) };
	const Mat4 placement = mat4_chain((int)COUNTOF(chain), chain);
	const int first_instance = *instance_count, first_batch = *batch_count;
	if (model->keep_origin)
		add_showcase_model(o->model, &placement, 0, o->scale, colors, instance_count, batch_count);
	else
		add_showcase_model(o->model, &placement, (model->size > 0 ? model->size : loaded->footprint) * o->scale, 1, colors,
		                   instance_count, batch_count);
	if (o->flash > 0.01f && *instance_count > first_instance)
		for (int k = 0; k < 3; ++k)
			instances[first_instance * 24 + 16 + k] = 1.0f + o->flash * 1.8f;
	for (int b = first_batch; b < *batch_count; ++b)
		casts[b] = shadows && o->shadow;
}

// The rail's scene over the whole window, its HUD over it; false if it couldn't be drawn.
static bool present_rail(void)
{
	BTBHGPUWindowReport frame;
	if (!begin_frame(&frame))
		return true;
	hud_quad_count = 0;
	canvas_fade[3] = 0;
	shown_view.valid = false;
	const float w = (float)frame.logical_width, h = (float)frame.logical_height;
	const RailView *v = rail_view();

	// The camera.
	const float *forward = v->forward, *up = v->up;
	const float right[3] = { forward[1] * up[2] - forward[2] * up[1], forward[2] * up[0] - forward[0] * up[2],
	                         forward[0] * up[1] - forward[1] * up[0] };
	const float aspect = w / SDL_max(h, 1.0f), t = tanf(v->fov_degrees * (float)M_PI / 360.0f);
	Mat4 view = mat4_identity();
	float dots[3] = { 0, 0, 0 };
	for (int i = 0; i < 3; ++i)
	{
		view.m[i * 4 + 0] = right[i];
		view.m[i * 4 + 1] = up[i];
		view.m[i * 4 + 2] = forward[i];
		view.m[i * 4 + 3] = 0;
		dots[0] += right[i] * v->position[i];
		dots[1] += up[i] * v->position[i];
		dots[2] += forward[i] * v->position[i];
	}
	view.m[12] = -dots[0];
	view.m[13] = -dots[1];
	view.m[14] = -dots[2];
	view.m[15] = 1;
	const float near_plane = 2.0f, far_plane = 9000.0f;
	Mat4 projection = { { 0 } };
	projection.m[0] = 1.0f / (t * aspect);
	projection.m[5] = 1.0f / t;
	projection.m[10] = far_plane / (far_plane - near_plane);
	projection.m[11] = 1.0f;
	projection.m[14] = -near_plane * far_plane / (far_plane - near_plane);
	const Mat4 view_projection = mat4_mul(&projection, &view);

	// The pictures: the sky's gradient, the haze's (opaque at its foot, clear at its top).
	if (rail_sky == NULL)
	{
		Uint32 sky[256], haze[64];
		for (int y = 0; y < 256; ++y)
		{
			const float f = SDL_powf(y / 255.0f, 1.6f);
			Uint8 c[4];
			for (int k = 0; k < 3; ++k)
				c[k] = (Uint8)(255 * (v->sky_top[k] + (v->sky_horizon[k] - v->sky_top[k]) * f));
			c[3] = 255;
			memcpy(&sky[y], c, 4);
		}
		for (int y = 0; y < 64; ++y)
		{
			const Uint8 a = (Uint8)(255 * SDL_clamp((y - 6) / 50.0f, 0.0f, 1.0f));
			haze[y] = 0x00ffffffu | (Uint32)a << 24;
		}
		rail_sky = destruct_texture(sky, 1, 256);
		rail_haze = destruct_texture(haze, 1, 64);
	}

	int instance_count = 0, batch_count = 0;
	static Uint8 casts_shadow[MAX_BATCHES];
	memset(casts_shadow, 0, sizeof(casts_shadow));
	const bool shadows = shadows_enabled();
	sync_model_cache();

	// The sky: a wall far ahead, the horizon's colour at its foot.
	{
		const float far_away = 6000.0f;
		const float cx = v->position[0], cz = v->position[2] - far_away;
		const float a[3] = { cx - 24000, 9000, cz }, b3[3] = { cx + 24000, 9000, cz }, d[3] = { cx - 24000, -400, cz };
		const Mat4 m = destruct_quad(a, b3, d);
		BTBHGPUSceneGeometryBatch *b = destruct_batch(quad_mesh, &m, 1.0f, &instance_count, &batch_count);
		if (b != NULL)
		{
			b->albedo_texture = rail_sky;
			b->unlit_enabled = 1;
			b->ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
		}
	}
	add_rail_clouds(v, &instance_count, &batch_count);
	// Beyond the ground's mesh on either side (RAIL_GROUND_X), a floor of the haze's colour, a little below it: what
	// shows past its sides far off is the haze.
	const float haze[3] = { rail_linear(v->haze[0]), rail_linear(v->haze[1]), rail_linear(v->haze[2]) };
	for (int side = -1; side <= 1; side += 2)
	{
		const float x0 = side < 0 ? -RAIL_GROUND_X - 40000 : RAIL_GROUND_X, x1 = side < 0 ? -RAIL_GROUND_X : RAIL_GROUND_X + 40000;
		const float z_far = v->position[2] - 7000, z_near = v->position[2] + 400;
		const float a[3] = { x0, -6, z_far }, b3[3] = { x1, -6, z_far }, d[3] = { x0, -6, z_near };
		const Mat4 m = destruct_quad(a, b3, d);
		BTBHGPUSceneGeometryBatch *b = destruct_batch(quad_mesh, &m, 1.0f, &instance_count, &batch_count);
		if (b == NULL)
			break;
		float *instance = instances + (instance_count - 1) * 24;
		memcpy(instance + 16, haze, sizeof(haze));
		instance[19] = 1;
		b->albedo_texture = white_texture;
		b->unlit_enabled = 1;
		b->ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
	}
	// The ground's chunks in view (their meshes and pictures made again when the rail has made them anew).
	for (int k = v->chunk_first; k <= v->chunk_last; ++k)
	{
		D3Mesh mesh;
		const Uint32 *rgba;
		int tw, th;
		const unsigned int made = rail_ground_chunk(k, &mesh, &rgba, &tw, &th);
		if (made == 0)
			continue;
		int slot = -1;
		for (int s = 0; s < RAIL_SLOTS && slot < 0; ++s)
			if (rail_slots[s].chunk == k && rail_slots[s].generation != 0)
				slot = s;
		if (slot < 0)
		{
			// The slot of a chunk out of view.
			for (int s = 0; s < RAIL_SLOTS && slot < 0; ++s)
				if (rail_slots[s].generation == 0 || rail_slots[s].chunk < v->chunk_first || rail_slots[s].chunk > v->chunk_last)
					slot = s;
			if (slot < 0)
				continue;
			rail_slots[slot].generation = 0;
		}
		if (rail_slots[slot].generation != made)
		{
			rail_slots[slot].mesh = destruct_mesh(rail_slots[slot].mesh, &mesh);
			if (rail_slots[slot].texture != NULL)
				btbh_gpu_texture_destroy(rail_slots[slot].texture);
			BTBHGPUTextureReport report;
			rail_slots[slot].texture = btbh_gpu_window_texture_create_rgba8_ex(window, (const uint8_t *)rgba, (uint32_t)tw, (uint32_t)th, 1,
			                                                                     BTBH_GPU_TEXTURE_FILTER_LINEAR, BTBH_GPU_TEXTURE_WRAP_MIRROR,
			                                                                     BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, &report);
			if (rail_slots[slot].texture == NULL)
				fprintf(stderr, "warning: rail ground texture: %s\n", report.message);
			rail_slots[slot].chunk = k;
			rail_slots[slot].generation = made;
		}
		if (rail_slots[slot].mesh == NULL || rail_slots[slot].texture == NULL)
			continue;
		const Mat4 m = mat4_identity();
		BTBHGPUSceneGeometryBatch *b = destruct_batch(rail_slots[slot].mesh, &m, 1.0f, &instance_count, &batch_count);
		if (b != NULL)
		{
			b->albedo_texture = rail_slots[slot].texture;
			b->unlit_enabled = 1;  // (shaded in its vertices, as the 3D view's terrain)
			casts_shadow[batch_count - 1] = shadows;
		}
	}
	// The shadows of what flies, soft dark patches on the ground.
	for (int i = 0; i < v->shadow_count; ++i)
	{
		const RailShadow *sh = &v->shadows[i];
		const float r = sh->size / 2;
		const float a[3] = { sh->x - r, sh->y, sh->z - r }, b3[3] = { sh->x + r, sh->y, sh->z - r }, d[3] = { sh->x - r, sh->y, sh->z + r };
		const Mat4 m = destruct_quad(a, b3, d);
		BTBHGPUSceneGeometryBatch *b = destruct_batch(quad_mesh, &m, 1.0f, &instance_count, &batch_count);
		if (b == NULL)
			break;
		float *instance = instances + (instance_count - 1) * 24;
		instance[16] = instance[17] = instance[18] = 0;
		instance[19] = sh->alpha;
		b->albedo_texture = particle_texture;
		b->unlit_enabled = 1;
		b->transparency_enabled = 1;
		b->blend_mode = BTBH_GPU_SCENE_BLEND_ALPHA;
		b->ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
	}
	// The plants: the near ones as in every level, further off simpler ones (STARFALL's woods are seven thousand trees:
	// each whole and in the sun's shadow map too, a frame drew fourteen million triangles, 2026-12-25), none beside or
	// behind the view. They cast no shadow: the ground and the plants are drawn unlit and take none, what flies is over
	// them.
	const B3DVegetation *veg = b3d_vegetation();
	if (veg != NULL && v->plant_count > 0)
	{
		enum { NEAR, MIDDLE, FAR_OFF, RANGES };
		static Uint8 group[RAIL_MAX_PLANTS];  // by kind and range: 0xff out of view
		const float wide = t * aspect, side_slope = sqrtf(1 + wide * wide), top_slope = sqrtf(1 + t * t);
		int counts[B3D_PLANT_KINDS * RANGES] = { 0 };
		for (int i = 0; i < v->plant_count; ++i)
		{
			const RailPlant *p = &v->plants[i];
			// (A plant's top is 1.8 of its size over its foot, its crown 1.5 across.)
			const float reach = p->size * 1.9f, d[3] = { p->x - v->position[0], p->y + p->size * 0.9f - v->position[1], p->z - v->position[2] };
			const float depth = d[0] * forward[0] + d[1] * forward[1] + d[2] * forward[2];
			const float across = SDL_fabsf(d[0] * right[0] + d[1] * right[1] + d[2] * right[2]);
			const float over = SDL_fabsf(d[0] * up[0] + d[1] * up[1] + d[2] * up[2]);
			const bool seen = depth > -reach && across < depth * wide + reach * side_slope && over < depth * t + reach * top_slope;
			const int range = p->kind == B3D_GRASS || depth < RAIL_PLANTS_NEAR ? NEAR : depth < RAIL_PLANTS_MIDDLE ? MIDDLE : FAR_OFF;
			group[i] = seen ? (Uint8)(p->kind * RANGES + range) : 0xff;
			if (seen)
				++counts[group[i]];
		}
		make_plant_meshes(veg, -1, 0, rgb_palette);
		for (int g = 0; g < (int)COUNTOF(counts) && batch_count < MAX_BATCHES; ++g)
		{
			const int kind = g / RANGES, range = g % RANGES;
			BTBHGPUCustomMesh *mesh = range == NEAR ? plant_meshes.meshes[kind] : plant_meshes.far_meshes[range - 1][kind];
			if (counts[g] == 0 || mesh == NULL)
				continue;
			const int first = instance_count;
			for (int i = 0; i < v->plant_count && instance_count < MAX_INSTANCES; ++i)
			{
				if (group[i] != g)
					continue;
				const RailPlant *p = &v->plants[i];
				const float turn = p->turn * (float)M_PI / 180.0f, c = cosf(turn), sn = sinf(turn), k = p->size;
				const float wind = sinf(glint_time * 1.6f + p->x * 0.045f + p->z * 0.03f) * 0.6f + sinf(glint_time * 3.7f + p->x * 0.11f) * 0.25f;
				const float bend = (kind == B3D_GRASS ? 0.35f : kind == B3D_PALM ? 0.05f : 0.015f) * wind;
				const Mat4 world = { .m = { c * k, 0, -sn * k, 0, bend * k, k, bend * 0.4f * k, 0, sn * k, 0, c * k, 0, p->x, p->y, p->z, 1 } };
				write_instance_world(instances + instance_count * 24, &world, p->shade);
				++instance_count;
			}
			BTBHGPUSceneGeometryBatch *b = &batches[batch_count++];
			init_batch(b);
			b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
			b->custom_mesh = mesh;
			b->first_instance = (uint32_t)first;
			b->instance_count = (uint32_t)(instance_count - first);
			b->albedo_texture = white_texture;
			b->unlit_enabled = 1;
			b->ssao_mode = kind == B3D_GRASS ? BTBH_GPU_SCENE_SSAO_RECEIVE_ONLY : BTBH_GPU_SCENE_SSAO_FULL;
		}
	}
	// The ship, the enemies, the boss.
	for (int i = 0; i < v->object_count; ++i)
		rail_model(&v->objects[i], rgb_palette, casts_shadow, shadows, &instance_count, &batch_count);
	// The haze: walls across the flight, further and further ahead, each veiling a little more of the ground behind it
	// (their tops clear, so the sky shows over them), thicker and thicker: what lies f of the way from haze_near to
	// haze_far shows through as much as exp(-HAZE_DENSITY f^2) of it (light near, all but hidden by the ground's sides
	// and its far end).
	{
		enum { HAZE_WALLS = 18 };
		const float HAZE_DENSITY = 5.3f;
		for (int i = 0; i < HAZE_WALLS && batch_count < MAX_BATCHES; ++i)
		{
			const float f0 = (float)i / HAZE_WALLS, f1 = (float)(i + 1) / HAZE_WALLS;
			const float alpha = 1.0f - expf(-HAZE_DENSITY * (f1 * f1 - f0 * f0));
			const float d = v->haze_near + (v->haze_far - v->haze_near) * (i + 0.5f) / HAZE_WALLS;
			const float z = v->position[2] - d, half = d * t * aspect * 1.6f + 400;
			const float top = 120 + d * 0.16f;
			const float a[3] = { v->position[0] - half, top, z }, b3[3] = { v->position[0] + half, top, z },
			            dd[3] = { v->position[0] - half, -200, z };
			const Mat4 m = destruct_quad(a, b3, dd);
			BTBHGPUSceneGeometryBatch *b = destruct_batch(quad_mesh, &m, 1.0f, &instance_count, &batch_count);
			if (b == NULL)
				break;
			float *instance = instances + (instance_count - 1) * 24;
			memcpy(instance + 16, haze, sizeof(haze));
			instance[19] = alpha;
			b->albedo_texture = rail_haze;
			b->unlit_enabled = 1;
			b->transparency_enabled = 1;
			b->blend_mode = BTBH_GPU_SCENE_BLEND_ALPHA;
			b->ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
		}
	}
	// The glows: shots, engines, reticles, items.
	for (int kind = 0; kind < RAIL_GLOW_KINDS; ++kind)
	{
		const int first = instance_count;
		for (int i = 0; i < v->glow_count; ++i)
			if (v->glows[i].kind == kind)
				destruct_glow_at(v->glows[i].x, v->glows[i].y, v->glows[i].z, v->glows[i].size, v->glows[i].colour, NULL,
				                 &instance_count);
		destruct_glow_batch(first, instance_count - first, kind == RAIL_GLOW_RING ? ring_texture : particle_texture, &batch_count);
	}
	// The effects: smoke blended, fire, sparks and shock waves added.
	{
		const D3Particle *particles;
		const int count = rail_particles(&particles);
		// (Fire and smoke go through their pictures as they age, a batch for each, the ones nearest their end first; the
		// fire covers what is behind it: added to the bright sky it was a white ball.)
		for (int pass = 0; pass < D3P_KINDS * PUFF_STAGES && batch_count < MAX_BATCHES; ++pass)
		{
			const int kind = pass / PUFF_STAGES, stage = PUFF_STAGES - 1 - pass % PUFF_STAGES;
			const bool puffs = kind == D3P_SMOKE || kind == D3P_FIRE;
			if (!puffs && stage > 0)
				continue;
			const int first = instance_count;
			for (int i = 0; i < count && instance_count < MAX_INSTANCES; ++i)
			{
				const D3Particle *p = &particles[i];
				const float f = SDL_clamp(p->age / SDL_max(p->life, 1.0f), 0.0f, 1.0f);
				if (p->kind != kind || (puffs && SDL_min((int)(f * PUFF_STAGES), PUFF_STAGES - 1) != stage))
					continue;
				const float angle = puffs ? p->life * 2.39996f + p->age * 0.03f : 0.0f;
				Mat4 m = mat4_identity();
				m.m[0] = cosf(angle) * p->size;
				m.m[1] = sinf(angle) * p->size;
				m.m[4] = -sinf(angle) * p->size;
				m.m[5] = cosf(angle) * p->size;
				m.m[10] = p->size;
				m.m[12] = p->x;
				m.m[13] = p->y;
				m.m[14] = p->z;
				float *instance = instances + instance_count * 24;
				write_instance_world(instance, &m, 1.0f);
				for (int c = 0; c < 4; ++c)
					instance[16 + c] = p->colour[c] + (p->end_colour[c] - p->colour[c]) * f;
				++instance_count;
			}
			if (instance_count == first)
				continue;
			BTBHGPUSceneGeometryBatch *b = &batches[batch_count++];
			init_batch(b);
			b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
			b->custom_mesh = billboard_mesh;
			b->first_instance = (uint32_t)first;
			b->instance_count = (uint32_t)(instance_count - first);
			b->albedo_texture = kind == D3P_SMOKE ? smoking_texture : kind == D3P_FIRE ? burning_texture :
			                    kind == D3P_RING ? ring_texture : particle_texture;
			if (puffs)
			{
				b->uv_scale_x = 1.0f / PUFF_COLUMNS;
				b->uv_scale_y = PUFF_COLUMNS / (float)PUFF_STAGES;
				b->uv_offset_x = stage % PUFF_COLUMNS * b->uv_scale_x;
				b->uv_offset_y = stage / PUFF_COLUMNS * b->uv_scale_y;
			}
			b->billboard_mode = BTBH_GPU_SCENE_BILLBOARD_FRONT;
			b->unlit_enabled = 1;
			b->transparency_enabled = 1;
			b->blend_mode = puffs || kind == D3P_DEBRIS ? BTBH_GPU_SCENE_BLEND_ALPHA : BTBH_GPU_SCENE_BLEND_ADDITIVE;
		}
	}

	BTBHGPUSceneLighting lighting;
	memset(&lighting, 0, sizeof(lighting));
	lighting.spot_falloff = 1.0f;
	lighting.spot_inner_cutoff = 0.92388f;
	lighting.spot_outer_cutoff = 0.70711f;
	lighting.spot_range = 50.0f;
	lighting.ambient_red = 0.6f;
	lighting.ambient_green = 0.66f;
	lighting.ambient_blue = 0.8f;
	lighting.ambient_energy = 0.6f;
	float sun[3] = { v->sun[0], v->sun[1], v->sun[2] };
	const float sun_length = sqrtf(sun[0] * sun[0] + sun[1] * sun[1] + sun[2] * sun[2]);
	for (int i = 0; i < 3; ++i)
		sun[i] /= sun_length;
	lighting.directional_x = sun[0];
	lighting.directional_y = sun[1];
	lighting.directional_z = sun[2];
	lighting.directional_energy = 3.4f;
	lighting.directional_red = 1.0f;
	lighting.directional_green = 0.94f;
	lighting.directional_blue = 0.84f;
	set_environment(&lighting);
	for (int i = 0; i < 27; ++i)
		lighting.irradiance_sh[i] *= 0.3f;
	if (shadows)
	{
		// The sun's shadow in a box about the ship.
		btbh_gpu_window_scene_set_directional_shadow_size(window, 2048, 2048);
		lighting.directional_shadow_enabled = 1;
		lighting.directional_shadow_softness = 1.0f;
		lighting.directional_shadow_filter = BTBH_GPU_SCENE_SHADOW_FILTER_SOFT;
		const float radius = 520.0f, depth = 1400.0f;
		const float hint[3] = { 0, 0, -1 };
		float sr[3] = { hint[1] * sun[2] - hint[2] * sun[1], hint[2] * sun[0] - hint[0] * sun[2], hint[0] * sun[1] - hint[1] * sun[0] };
		const float rl = sqrtf(sr[0] * sr[0] + sr[1] * sr[1] + sr[2] * sr[2]);
		for (int i = 0; i < 3; ++i)
			sr[i] /= rl;
		const float su[3] = { sun[1] * sr[2] - sun[2] * sr[1], sun[2] * sr[0] - sun[0] * sr[2], sun[0] * sr[1] - sun[1] * sr[0] };
		Mat4 sv = mat4_identity();
		float sd[3] = { 0, 0, 0 };
		for (int i = 0; i < 3; ++i)
		{
			const float eye = v->shadow_centre[i] - sun[i] * depth;
			sv.m[i * 4 + 0] = sr[i];
			sv.m[i * 4 + 1] = su[i];
			sv.m[i * 4 + 2] = sun[i];
			sv.m[i * 4 + 3] = 0;
			sd[0] += sr[i] * eye;
			sd[1] += su[i] * eye;
			sd[2] += sun[i] * eye;
		}
		sv.m[12] = -sd[0];
		sv.m[13] = -sd[1];
		sv.m[14] = -sd[2];
		sv.m[15] = 1;
		Mat4 sp = { { 0 } };
		sp.m[0] = 1.0f / radius;
		sp.m[5] = 1.0f / radius;
		sp.m[10] = 1.0f / (2 * depth);
		sp.m[15] = 1.0f;
		const Mat4 shadow = mat4_mul(&sp, &sv);
		memcpy(lighting.directional_shadow_view_projection, shadow.m, sizeof(shadow.m));
	}
	for (int i = 0; i < v->light_count && lighting.point_light_count < BTBH_GPU_SCENE_POINT_LIGHTS; ++i)
		memcpy(lighting.point_lights[lighting.point_light_count++], v->lights[i], sizeof(v->lights[i]));

	BTBHGPUScenePost post;
	Uint32 render_w, render_h;
	scene_post(&post, &frame, &render_w, &render_h);
	scene_ssao(&post, 1.0f);
	post.exposure = v->fade;
	bloom_exposed(&post);

	// The panels' glass: the scene blurred, made again each frame.
	if (scene_blur_targets(w, h))
	{
		frost_texture = scene_blur[SCENE_BLUR_STEPS - 1];
		cover_map[0] = cover_map[1] = 0;
		cover_map[2] = w;
		cover_map[3] = h;
		blur_ready = true;
	}
	flag_prepass(batch_count);
	BTBHGPUSceneReport report;
	const bool drawn = btbh_gpu_window_scene_present_instances_with_visibility(window,
	        shader_paths[SH_MODEL_VERT], shader_paths[SH_ANIMATED_MODEL_VERT],
	        shader_paths[SH_SHADOW_FAST_VERT], shader_paths[SH_SHADOW_FAST_FRAG],
	        shader_paths[SH_SHADOW_VERT], shader_paths[SH_ANIMATED_SHADOW_VERT], shader_paths[SH_SHADOW_FRAG],
	        shader_paths[SH_MODEL_FRAG], shader_paths[SH_MODEL_UNSHADOWED_FRAG],
	        shader_paths[SH_POST_VERT], shader_paths[SH_POST_FRAG],
	        shader_format, render_w, render_h,
	        view_projection.m, right, up, v->position,
	        &lighting, &post, instances, (uint32_t)instance_count, (uint32_t)instance_count, batches, NULL, casts_shadow, (uint32_t)batch_count,
	        2, 2, 5, 255, &report) == BTBH_GPU_OK;
	if (!drawn)
		fprintf(stderr, "warning: rail scene failed: %s\n", report.message);
	perf_frame.encode_ms = report.cpu_prepare_milliseconds + report.cpu_upload_milliseconds + report.cpu_shadow_encode_milliseconds +
	                       report.cpu_geometry_encode_milliseconds + report.cpu_post_encode_milliseconds;
	perf_frame.batches = batch_count;
	perf_frame.instances = instance_count;
	perf_frame.draws = report.draw_call_count;
	if (drawn && blur_ready)
	{
		BTBHGPUTextureReport capture_report;
		scene_capture = btbh_gpu_window_capture_pending_scene_texture(window, &capture_report);
		if (scene_capture == NULL)
			blur_ready = false;
	}
	else
		blur_ready = false;

	const UIView ui_view = { .w = w, .h = h, .pixel = 1.0f / text_density, .picture = { 0, 0, w, h } };
	ui_build_screen(&ui_view);
	present_canvas(NULL, 0, false, !drawn, &frame);
	blur_ready = false;
	return true;
}

static bool present_rail_timed(void)
{
	if (!dev_perf_on())
		return present_rail();
	const Uint64 start = SDL_GetTicksNS();
	perf_frame = (DevPerfFrame){ .gpu_ms = -1 };
	const bool shown = present_rail();
	perf_frame.present_ms = (SDL_GetTicksNS() - start) / 1e6;
	if (shown)
		dev_perf_frame(&perf_frame);
	return shown;
}

void rgpu_present_ui_again(void)
{
	ahead = 1;
	rgpu_present_ui(NULL);
	ahead = 0;
}

/* --- The modern UI's screens (ui.h), and their 3D scene (the store's ship) ------------------ */

/*
 * The store's floor under its ship: a dark warm pad lit in its middle, with faint brass rings and a
 * grid, drawn for a box w x h screen pixels (the texture is stretched over it).
 */
#define PAD_TEXELS 256
static BTBHGPUTexture *pad_texture = NULL;

static void make_pad(float w, float h)
{
	static float made_w = 0, made_h = 0;
	if (pad_texture == NULL)
	{
		pad_texture = create_texture_filtered(PAD_TEXELS, PAD_TEXELS, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, BTBH_GPU_TEXTURE_FILTER_LINEAR);
		made_w = made_h = 0;
	}
	if (SDL_fabsf(made_w - w) < 0.5f && SDL_fabsf(made_h - h) < 0.5f)
		return;
	made_w = w;
	made_h = h;
	static Uint32 rgba[PAD_TEXELS * PAD_TEXELS];
	for (int ty = 0; ty < PAD_TEXELS; ++ty)
		for (int tx = 0; tx < PAD_TEXELS; ++tx)
		{
			// The texel's place in the box: screen pixels from its middle.
			const float x = ((tx + 0.5f) / PAD_TEXELS - 0.5f) * w, y = ((ty + 0.5f) / PAD_TEXELS - 0.5f) * h;
			const float r = sqrtf(x * x + y * y) / (h * 0.5f);
			float light = 0.3f + 0.7f * expf(-r * r * 1.5f);
			const float ex = SDL_fabsf(x) / (w * 0.5f), ey = SDL_fabsf(y) / (h * 0.5f);
			light *= 1.0f - 0.5f * SDL_clamp((SDL_max(ex, ey) - 0.65f) / 0.35f, 0.0f, 1.0f);
			float c[3] = { 16 + 44 * light, 11 + 32 * light, 8 + 20 * light };
			// Rings round the middle, a grid every 10 screen pixels fading outwards.
			const float ring = 0.32f * SDL_clamp(1 - SDL_fabsf(r - 0.84f) / 0.014f, 0.0f, 1.0f) +
			                   0.16f * SDL_clamp(1 - SDL_fabsf(r - 0.9f) / 0.008f, 0.0f, 1.0f);
			const float gx = SDL_fabsf(fmodf(x + 1005.0f, 10.0f) - 5.0f), gy = SDL_fabsf(fmodf(y + 1005.0f, 10.0f) - 5.0f);
			const float grid = 0.08f * (SDL_clamp((gx - 4.45f) / 0.55f, 0.0f, 1.0f) + SDL_clamp((gy - 4.45f) / 0.55f, 0.0f, 1.0f)) *
			                   SDL_clamp(1.15f - r, 0.0f, 1.0f);
			const float brass[3] = { 196, 154, 94 };
			const float a = SDL_clamp(ring + grid, 0.0f, 1.0f);
			for (int k = 0; k < 3; ++k)
				c[k] += (brass[k] - c[k]) * a;
			rgba[ty * PAD_TEXELS + tx] = pack_rgba((Uint8)c[0], (Uint8)c[1], (Uint8)c[2]);
		}
	btbh_gpu_texture_update_rgba8(pad_texture, (const uint8_t *)rgba, 0, 0, PAD_TEXELS, PAD_TEXELS);
}

/*
 * A showcase's scene (its objects over a floor) in a rectangle of the window (points), seen from
 * straight above: box is the screen's box it is laid out on (screen pixels, as its objects are
 * placed), the floor a texture over the box (u, v: how much of it). True if it was drawn.
 */
static BTBHGPUTexture *sim_space;

static bool present_scene_pane(const RGPUShowcase *show, const float rect[4], const float box[4], BTBHGPUTexture *floor, float floor_u,
                               float floor_v, const BTBHGPUWindowReport *window_frame)
{
	const bool floor_is_space = floor != NULL && floor == sim_space;
	const float logical_w = (float)window_frame->logical_width, logical_h = (float)window_frame->logical_height;
	const float wx0 = rect[0], wy0 = rect[1], wx1 = rect[0] + rect[2], wy1 = rect[1] + rect[3];
	if (wx1 - wx0 < 1 || wy1 - wy0 < 1 || box[2] <= 0 || box[3] <= 0)
		return false;
	const float ndc_rect[4] = { wx0 / logical_w * 2 - 1, 1 - wy1 / logical_h * 2, wx1 / logical_w * 2 - 1, 1 - wy0 / logical_h * 2 };
	const float tilt = rgpu_camera.tilt_degrees;
	rgpu_camera.tilt_degrees = 0;
	const Camera3D camera = fit_camera(0.0f, (wx1 - wx0) / (wy1 - wy0), ndc_rect, false, false, false);
	rgpu_camera.tilt_degrees = tilt;
	shown_view.valid = false;

	// (The camera fits the playfield's width, as the last level had it.)
	const float fx = (float)l3d_field_x(), fw = (float)l3d_field_w();
	const float k = fw / box[2];  // world units per screen pixel
	const float top = L3D_PLAYFIELD_H - box[3] * k;
#define PANE_X(px) (fx + ((px) - box[0]) * k)
#define PANE_Z(py) (top + ((py) - box[1]) * k)

	Uint32 colors[256];
	memcpy(colors, rgb_palette, sizeof(colors));
	sync_model_cache();
	int instance_count = 0, batch_count = 0;
	{
		Mat4 transform = mat4_identity();
		transform.m[0] = fw;
		transform.m[10] = box[3] * k;
		transform.m[12] = fx;
		transform.m[14] = top;
		write_instance_world(instances + instance_count * 24, &transform, 1.0f);
		BTBHGPUSceneGeometryBatch *b = &batches[batch_count++];
		init_batch(b);
		b->kind = BTBH_GPU_SCENE_GEOMETRY_CUSTOM_MESH;
		b->custom_mesh = quad_mesh;
		b->first_instance = instance_count++;
		b->instance_count = 1;
		b->albedo_texture = floor;
		b->uv_scale_x = floor_u;
		b->uv_scale_y = floor_v;
		b->unlit_enabled = 1;
		b->ssao_mode = floor_is_space ? BTBH_GPU_SCENE_SSAO_NONE : BTBH_GPU_SCENE_SSAO_RECEIVE_ONLY;
	}
	const int first_model_batch = batch_count;
	enum { MAX_PANE_OBJECTS = 160 };
	static Mat4 placements[MAX_PANE_OBJECTS];
	for (int i = 0; i < show->object_count && i < MAX_PANE_OBJECTS; ++i)
	{
		const RGPUShowcaseObject *o = &show->objects[i];
		const Mat4 *parent = o->parent >= 0 && o->parent < i ? &placements[o->parent] : NULL;
		placements[i] = showcase_placement(o, parent, PANE_X(o->x), PANE_Z(o->y), k);
		const float scale = o->scale > 0 ? o->scale : 1.0f;
		if (o->model != M3D_VOLUME)
			add_showcase_model(o->model, &placements[i], o->size * k * scale, k * scale, colors, &instance_count, &batch_count);
	}
	add_showcase_volumes(show, placements, SDL_min(show->object_count, MAX_PANE_OBJECTS), k, colors, &instance_count,
	                     &batch_count);
	const float ox = PANE_X(0), oz = PANE_Z(0);
#undef PANE_X
#undef PANE_Z

	static Uint8 casts_shadow[MAX_BATCHES];
	const bool shadows = shadows_enabled();
	for (int i = 0; i < batch_count; ++i)
	{
		casts_shadow[i] = shadows && i >= first_model_batch;
		// (Space takes no shadow: the simulator's floor is deep space.)
		if (shadows && batches[i].unlit_enabled == 1 && !(i < first_model_batch && floor_is_space))
			batches[i].unlit_enabled = 2;
	}
	// The glows and particles last, as a level's: they neither cast nor take shadows.
	const int first_light_batch = batch_count;
	if (settings3d.effects)
	{
		if (show->particles)
			add_showcase_particles(ox, oz, k, &instance_count, &batch_count);
		add_showcase_glows(show, ox, oz, k, colors, &instance_count, &batch_count);
	}
	for (int i = first_light_batch; i < batch_count; ++i)
	{
		casts_shadow[i] = 0;
		batches[i].ssao_mode = BTBH_GPU_SCENE_SSAO_NONE;
	}
	BTBHGPUSceneLighting lighting;
	scene_lighting(&lighting, &camera, shadows, false);
	if (settings3d.effects)
		add_showcase_lights(&lighting, show, ox, oz, k, colors);
	BTBHGPUScenePost post;
	Uint32 render_w, render_h;
	scene_post(&post, window_frame, &render_w, &render_h);
	scene_ssao(&post, k);
	BTBHGPUSceneReport scene_report;
	const bool drawn = btbh_gpu_window_scene_present_instances_with_visibility(window,
	        shader_paths[SH_MODEL_VERT], shader_paths[SH_ANIMATED_MODEL_VERT],
	        shader_paths[SH_SHADOW_FAST_VERT], shader_paths[SH_SHADOW_FAST_FRAG],
	        shader_paths[SH_SHADOW_VERT], shader_paths[SH_ANIMATED_SHADOW_VERT], shader_paths[SH_SHADOW_FRAG],
	        shader_paths[SH_MODEL_FRAG], shader_paths[SH_MODEL_UNSHADOWED_FRAG],
	        shader_paths[SH_POST_VERT], shader_paths[SH_POST_FRAG],
	        shader_format, render_w, render_h,
	        camera.view_projection.m, camera.right, camera.up, camera.position,
	        &lighting, &post, instances, instance_count, instance_count, batches, NULL, casts_shadow, batch_count,
	        0, 0, 0, 255, &scene_report) == BTBH_GPU_OK;
	if (!drawn)
		fprintf(stderr, "warning: scene present failed: %s\n", scene_report.message);
	return drawn;
}

/*
 * The weapon simulator's space (make_sim_space): a dark navy deep, lighter in the middle, a faint nebula, and stars
 * in three layers drifting down past the ship at their own pace (the far ones small, dim and slow), drawn anew each
 * time it shows (by the time).
 */
#define SIM_SPACE_W 256
#define SIM_SPACE_H 320
static BTBHGPUTexture *sim_space = NULL;  // (declared above present_scene_pane)

static void make_sim_space(float aspect)
{
	static Uint32 pixels[SIM_SPACE_W * SIM_SPACE_H];
	static float base[SIM_SPACE_W * SIM_SPACE_H][3];
	static bool based = false;
	if (sim_space == NULL)
		sim_space = create_texture_filtered(SIM_SPACE_W, SIM_SPACE_H, BTBH_GPU_TEXTURE_COLOR_SPACE_SRGB, BTBH_GPU_TEXTURE_FILTER_LINEAR);
	if (!based)
	{
		based = true;
		for (int y = 0; y < SIM_SPACE_H; ++y)
			for (int x = 0; x < SIM_SPACE_W; ++x)
			{
				const float u = (x + 0.5f) / SIM_SPACE_W, v = (y + 0.5f) / SIM_SPACE_H;
				const float r = sqrtf((u - 0.5f) * (u - 0.5f) + (v - 0.45f) * (v - 0.45f) * 0.6f);
				const float glow = SDL_clamp(1 - r * 1.7f, 0.0f, 1.0f);
				const float gas = nebula_fbm(u * 3, v * 3, 3, 71u);
				const float neb = SDL_clamp((gas - 0.45f) / 0.3f, 0.0f, 1.0f);
				float *c = base[y * SIM_SPACE_W + x];
				c[0] = 6 + 10 * glow + 40 * neb * neb;
				c[1] = 8 + 14 * glow + 18 * neb * neb;
				c[2] = 16 + 26 * glow + 52 * neb * neb;
			}
	}
	static float scratch[SIM_SPACE_W * SIM_SPACE_H][3];
	memcpy(scratch, base, sizeof(scratch));
	const float t = SDL_GetTicks() / 1000.0f;
	// (The texture is stretched over the pane: the stars kept round by the pane's shape.)
	const float squash = SDL_clamp((float)SIM_SPACE_W / SIM_SPACE_H / SDL_max(aspect, 0.1f), 0.5f, 2.0f);
	static const struct { int count; float speed, size, light; } layers[3] = {
		{ 70, 14.0f, 0.7f, 0.45f }, { 40, 32.0f, 1.0f, 0.7f }, { 18, 70.0f, 1.5f, 1.0f },
	};
	for (int l = 0; l < 3; ++l)
		for (int i = 0; i < layers[l].count; ++i)
		{
			const Uint32 seed = hash32((Uint32)(l * 1000 + i) * 2654435761u);
			const float sx = hash_unit(seed) * SIM_SPACE_W;
			const float sy = fmodf(hash_unit(seed + 1) * SIM_SPACE_H + t * layers[l].speed, SIM_SPACE_H);
			const float size = layers[l].size * (0.7f + 0.6f * hash_unit(seed + 2));
			const float light = layers[l].light * (0.6f + 0.4f * hash_unit(seed + 3)) * 255;
			const bool blue = hash_unit(seed + 4) < 0.4f;
			const int rx = (int)ceilf(size * 2 * squash), ry = (int)ceilf(size * 2);
			for (int dy = -ry; dy <= ry; ++dy)
				for (int dx = -rx; dx <= rx; ++dx)
				{
					const int x = (int)sx + dx, y = (int)sy + dy;
					if (x < 0 || x >= SIM_SPACE_W || y < 0 || y >= SIM_SPACE_H)
						continue;
					const float ddx = (x + 0.5f - sx) / squash, ddy = y + 0.5f - sy;
					const float d2 = (ddx * ddx + ddy * ddy) / (size * size);
					const float a = expf(-d2 * 1.6f);
					if (a < 0.01f)
						continue;
					float *c = scratch[y * SIM_SPACE_W + x];
					c[0] += light * a * (blue ? 0.6f : 1.0f);
					c[1] += light * a * (blue ? 0.75f : 0.97f);
					c[2] += light * a;
				}
		}
	for (int i = 0; i < SIM_SPACE_W * SIM_SPACE_H; ++i)
	{
		const Uint8 rgba[4] = { (Uint8)SDL_min(scratch[i][0], 255.0f), (Uint8)SDL_min(scratch[i][1], 255.0f),
		                        (Uint8)SDL_min(scratch[i][2], 255.0f), 255 };
		memcpy(&pixels[i], rgba, 4);
	}
	btbh_gpu_texture_update_rgba8(sim_space, (const uint8_t *)pixels, 0, 0, SIM_SPACE_W, SIM_SPACE_H);
}

// What the screen draws over the weapon simulator's box beside its models (shots without one): the
// box's pixels that differ from its picture under the models, over the scene.
static BTBHGPUTexture *pane_overlay = NULL;

static void add_pane_overlay(const RGPUShowcase *show, const float rect[4], const float box[4])
{
	const int bx = (int)box[0], by = (int)box[1], bw = (int)box[2], bh = (int)box[3];
	if (show->backdrop == NULL || bw <= 0 || bh <= 0 || bw > SCREEN_W || bh > SCREEN_H || bx < 0 || by < 0 || bx + bw > SCREEN_W ||
	    by + bh > SCREEN_H)
		return;
	if (pane_overlay == NULL)
		pane_overlay = create_texture(SCREEN_W, SCREEN_H, BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR);
	static Uint32 rgba[SCREEN_W * SCREEN_H];
	const Uint8 *picture = show->transparent != NULL ? show->transparent : ui_screen_picture();
	bool any = false;
	for (int y = 0; y < bh; ++y)
		for (int x = 0; x < bw; ++x)
		{
			const int i = (by + y) * SCREEN_W + bx + x;
			const bool drawn = picture[i] != show->backdrop[i];
			rgba[y * bw + x] = drawn ? rgb_palette[picture[i]] : 0;
			any |= drawn;
		}
	if (!any)
		return;
	btbh_gpu_texture_update_rgba8(pane_overlay, (const uint8_t *)rgba, 0, 0, (uint32_t)bw, (uint32_t)bh);
	HudQuad *q = hud_quad_add();
	if (q == NULL)
		return;
	*q = (HudQuad){ rect[0], rect[1], rect[2], rect[3], 0, 0, (float)bw / SCREEN_W, (float)bh / SCREEN_H, { 1, 1, 1, 1 }, { 1, 1, 1, 1 },
	                .texture = pane_overlay };
}

static void present_ui(const RGPUShowcase *scene);

/*
 * TYR3D_PROFILE=gpu: as for the 3D frames (gpu_profiled_present_3d), the GPU's time for each frame of the screens the
 * modern UI draws (the store with its pad's or simulator's scene, Destruct, the jukebox, the menus), every 300 frames
 * ("ui gpu:").
 */
void rgpu_present_ui(const RGPUShowcase *scene)
{
	if (!gpu_profile())
	{
		present_ui(scene);
		return;
	}
	static double frame_ms[300];
	static int frame_count = 0;
	BTBHGPUFrameTelemetrySample samples[16];
	(void)btbh_gpu_window_finish_frame_telemetry(window, samples, 16);  // (the GPU idle before this frame)
	present_ui(scene);
	const Uint32 n = btbh_gpu_window_finish_frame_telemetry(window, samples, 16);
	Uint32 last = 0;
	for (Uint32 i = 1; i < n; ++i)
		if (samples[i].frame_serial > samples[last].frame_serial)
			last = i;
	if (n > 0)
		frame_ms[frame_count++] = samples[last].fence_completion_milliseconds;
	if (frame_count == (int)COUNTOF(frame_ms))
	{
		double sum = 0;
		for (int i = 0; i < frame_count; ++i)
			sum += frame_ms[i];
		qsort(frame_ms, (size_t)frame_count, sizeof(frame_ms[0]), compare_doubles);
		printf("ui gpu: median %.3f ms/frame, mean %.3f, at most %.3f (%d frames)\n", frame_ms[frame_count / 2],
		       sum / frame_count, frame_ms[frame_count - 1], frame_count);
		frame_count = 0;
	}
}

static void present_ui(const RGPUShowcase *scene)
{
	// Destruct in 3D (destruct3d.h): its field, its units and shots, its screens over them.
	if (ui_published_is(UI_SCREEN_DESTRUCT) && destruct3d_active() && present_destruct())
		return;
	// A level flown on the rail (rail.h): its scene, its HUD or the options over it.
	if (rail_active() && (ui_published_is(UI_SCREEN_RAIL) || (ui_published() != NULL && ui_published()->over_rail)) && present_rail_timed())
		return;
	BTBHGPUWindowReport frame;
	if (!begin_frame(&frame))
		return;
	hud_quad_count = 0;
	canvas_fade[3] = 0;
	convert_pixels(ui_screen_picture(), screen_rgba);
	const float w = (float)frame.logical_width, h = (float)frame.logical_height;
	SDL_Rect dst;
	ui_fill_rect(frame.logical_width, frame.logical_height, &dst);
	// The jukebox: its visuals under its panel, instead of the original's stars (jukebox3d.h).
	bool drawn = (ui_published_is(UI_SCREEN_JUKEBOX) || ui_published_is(UI_SCREEN_ENDING)) && present_jukebox_scene(&frame);
	const bool jukebox = drawn;
	if (!jukebox)
		make_blur(screen_rgba, w, h);
	// (A picture drawn anew: the screen then only what the game drew over it, after the blur.)
	hd_picture = jukebox ? 0 : match_hd_picture(ui_screen_picture(), screen_rgba);
	if (hd_picture != 0)
		find_hd_logos(ui_screen_picture(), screen_rgba);
	if (!jukebox)
		find_hd_face(ui_screen_picture(), screen_rgba);
	btbh_gpu_texture_update_rgba8(screen_texture, (const uint8_t *)screen_rgba, 0, 0, SCREEN_W, SCREEN_H);
	const UIView view = { .w = w, .h = h, .pixel = 1.0f / text_density,
	                      .picture = { (float)dst.x, (float)dst.y, (float)dst.w, (float)dst.h } };
	const bool whole = ui_screen_whole_picture() && !jukebox;
	float pane[4], box[4];
	const bool with_scene = scene != NULL && !jukebox && ui_scene_pane(&view, pane, box);
	if (whole)
	{
		add_surround(&dst, w, h);
		if (hd_picture != 0)
		{
			add_hd_picture(0, 0, SCREEN_W, SCREEN_H, (float)dst.x, (float)dst.y, (float)dst.w, (float)dst.h, 1);
			add_hd_logos(&dst);
			hud_under = hud_quad_count;  // (under the screen's quad)
		}
		add_hd_face(0, 0, SCREEN_W, SCREEN_H, (float)dst.x, (float)dst.y, (float)dst.w, (float)dst.h, 1);
	}
	else if (!jukebox)
		add_backdrop(w, h, with_scene ? pane : NULL);
	if (with_scene)
	{
		if (ui_screen_scene() == UI_SCENE_SIM && scene->backdrop != NULL)
		{
			// The simulator: its ship and shots over deep space (stars drifting by in layers, a faint nebula,
			// sim_space) rather than its flat picture of stars; the pane shows a little more than its box, most of
			// it below, so the ship's model is whole; what the screen drew over the box (shots without models) over
			// it, where the box is in the pane.
			const float grow = 1.22f;
			const float wide[4] = { box[0] - box[2] * (grow - 1) / 2, box[1] - box[3] * 0.04f, box[2] * grow, box[3] * grow };
			make_sim_space(wide[2] / wide[3]);
			drawn = present_scene_pane(scene, pane, wide, sim_space, 1, 1, &frame);
			if (drawn)
			{
				const float inner[4] = { pane[0] + (box[0] - wide[0]) / wide[2] * pane[2], pane[1] + (box[1] - wide[1]) / wide[3] * pane[3],
				                         box[2] / wide[2] * pane[2], box[3] / wide[3] * pane[3] };
				add_pane_overlay(scene, inner, box);
			}
		}
		else
		{
			make_pad(box[2], box[3]);
			drawn = present_scene_pane(scene, pane, box, pad_texture, 1, 1, &frame);
		}
		if (!drawn)
		{
			// (The pane dark, if the scene couldn't be drawn.)
			const float px[4] = { pane[0], pane[0] + pane[2], pane[0] + pane[2], pane[0] };
			const float py[4] = { pane[1], pane[1], pane[1] + pane[3], pane[1] + pane[3] };
			const float dark[4][4] = { { 0.06f, 0.04f, 0.03f, 1 }, { 0.06f, 0.04f, 0.03f, 1 }, { 0.03f, 0.02f, 0.02f, 1 }, { 0.03f, 0.02f, 0.02f, 1 } };
			colour_quad(px, py, dark);
		}
	}
	ui_build_screen(&view);
	// (TYR3D_SOFTWARE_POINTER: the pointer in the frame, where the system's would be.)
	static int software_pointer = -1;
	if (software_pointer < 0)
		software_pointer = SDL_getenv("TYR3D_SOFTWARE_POINTER") != NULL;
	float pointer_x, pointer_y;
	if (software_pointer && mouse_pointer_window(&pointer_x, &pointer_y))
		ui_build_pointer(&view, pointer_x, pointer_y, mouseCursor);
	CanvasQuad quad = whole_screen_quad(&dst);
	quad.sharp = true;
	present_canvas(whole ? &quad : NULL, whole ? 1 : 0, false, !drawn, &frame);
	blur_ready = false;
	hd_picture = 0;
	hd_face = -1;
	hd_frame_shown = false;
}

/* --- The items' icons rendered from their 3D models (rgpu_ui_model_icon, rgpu_render_icons) ------ */

/*
 * The modern UI draws an item that has a 3D model of its own (ui.c item_icon: the store's cards and rows, the rogue run's
 * cards; build_card: the title cards' ships) as a render of that model: assets/models/icons/<model>.png, made from the
 * models (in git) by TYR3D_RENDER_ICONS (rgpu_render_icons, below), straight alpha. Each is resized to the size it is
 * drawn at in the window's pixels on a thread of its own (model_icons.h: Mitchell-Netravali from the 512-pixel render),
 * so that it is sharp at every UI scale, and drawn on those pixels, its colours multiplied by its alpha; it fades in as
 * it is ready, a frame or two after it is first asked for (the sizes it was drawn at before stand in meanwhile).
 * TYR3D_MODEL_ICONS=0 draws the sprites' pictures instead, as before (to compare).
 */
#define MODEL_ICON_TEXTURES 128
#define MODEL_ICON_FILES 256
#define MODEL_ICON_FADE 140.0f  // milliseconds
static struct
{
	char name[32];            // the model's (models.cfg), "" a free slot
	int size;                 // the window's pixels a side
	BTBHGPUTexture *texture;
	Uint64 used;              // the frame it was last drawn in (text_frames)
	Uint64 ready;             // when it was made (SDL_GetTicks), 0 to show it at once
} model_icons[MODEL_ICON_TEXTURES];
// Which models have a render (looked for once each).
static struct
{
	char name[32];
	bool exists;
} model_icon_files[MODEL_ICON_FILES];
static int model_icon_file_count = 0;

void forget_model_icons(void)
{
	memset(model_icons, 0, sizeof(model_icons));  // (the window's textures)
}

static bool model_icons_on(void)
{
	static int on = -1;
	if (on < 0)
	{
		const char *value = SDL_getenv("TYR3D_MODEL_ICONS");
		on = value == NULL || strcmp(value, "0") != 0;
	}
	return on;
}

// The model's render (its path), if it has one.
static bool model_icon_file(const char *name, char *path, size_t size)
{
	static char dir[1024] = "";
	if (dir[0] == '\0')
	{
		char models[1024];
		snprintf(dir, sizeof(dir), "%s/icons", tyr3d_resource_dir("TYR3D_MODEL_DIR", TYR3D_MODEL_DIR, "models", models, sizeof(models)));
	}
	snprintf(path, size, "%s/%s.png", dir, name);
	for (int i = 0; i < model_icon_file_count; ++i)
		if (strcmp(model_icon_files[i].name, name) == 0)
			return model_icon_files[i].exists;
	const bool exists = SDL_GetPathInfo(path, NULL);
	if (model_icon_file_count < MODEL_ICON_FILES)
	{
		SDL_strlcpy(model_icon_files[model_icon_file_count].name, name, sizeof(model_icon_files[0].name));
		model_icon_files[model_icon_file_count++].exists = exists;
	}
	return exists;
}

static void model_icon_missing(const char *name)
{
	for (int i = 0; i < model_icon_file_count; ++i)
		if (strcmp(model_icon_files[i].name, name) == 0)
			model_icon_files[i].exists = false;
}

// A slot for a new icon: a free one, else the one drawn longest ago (not in this frame), its texture released.
static int model_icon_slot(void)
{
	int oldest = -1;
	for (int i = 0; i < MODEL_ICON_TEXTURES; ++i)
	{
		if (model_icons[i].name[0] == '\0')
			return i;
		if (model_icons[i].used != text_frames && (oldest < 0 || model_icons[i].used < model_icons[oldest].used))
			oldest = i;
	}
	if (oldest >= 0)
	{
		btbh_gpu_texture_destroy(model_icons[oldest].texture);
		memset(&model_icons[oldest], 0, sizeof(model_icons[oldest]));
	}
	return oldest;
}

bool rgpu_ui_model_icon(int model, float x, float y, float w, float h, float alpha)
{
	if (!model_icons_on() || window == NULL || model < 0 || model >= m3d_model_count)
		return false;
	const char *name = m3d_models[model].name;
	char path[1200];
	if (name[0] == '\0' || !model_icon_file(name, path, sizeof(path)))
		return false;
	// The square in the middle of the box, on the window's pixels.
	const float side = SDL_min(w, h);
	const int size = SDL_clamp((int)lroundf(side * text_density), 4, 1024);
	const float points = size / text_density;
	const float qx = snap_to_pixel(x + (w - points) / 2), qy = snap_to_pixel(y + (h - points) / 2);
	int shown = -1, other = -1;
	for (int i = 0; i < MODEL_ICON_TEXTURES; ++i)
		if (model_icons[i].texture != NULL && strcmp(model_icons[i].name, name) == 0)
		{
			if (model_icons[i].size == size)
				shown = i;
			else if (other < 0 || abs(model_icons[i].size - size) < abs(model_icons[other].size - size))
				other = i;
		}
	Uint8 *pixels;
	const Uint64 asked = SDL_GetPerformanceCounter();
	if (shown < 0 && model_icon_take(path, size, &pixels))
	{
		if (pixels == NULL)
		{
			fprintf(stderr, "warning: model icon %s can't be read\n", path);
			model_icon_missing(name);
			return false;
		}
		const int slot = model_icon_slot();
		BTBHGPUTextureReport report;
		BTBHGPUTexture *texture = slot < 0 ? NULL
		                        : btbh_gpu_window_texture_create_rgba8_ex(window, pixels, (uint32_t)size, (uint32_t)size, 0,
		                                                                  BTBH_GPU_TEXTURE_FILTER_LINEAR, BTBH_GPU_TEXTURE_WRAP_CLAMP,
		                                                                  BTBH_GPU_TEXTURE_COLOR_SPACE_LINEAR, &report);
		SDL_free(pixels);
		if (texture != NULL)
		{
			SDL_strlcpy(model_icons[slot].name, name, sizeof(model_icons[slot].name));
			model_icons[slot].size = size;
			model_icons[slot].texture = texture;
			model_icons[slot].ready = other >= 0 ? 0 : SDL_GetTicks();
			shown = slot;
			static int profile = -1;  // (TYR3D_PROFILE: what making its texture took the main thread)
			if (profile < 0)
				profile = SDL_getenv("TYR3D_PROFILE") != NULL;
			if (profile)
				printf("model icon: %s at %d pixels, its texture made in %.3f ms\n", name, size,
				       (SDL_GetPerformanceCounter() - asked) * 1000.0 / SDL_GetPerformanceFrequency());
		}
	}
	const int i = shown >= 0 ? shown : other;
	if (i < 0)
		return true;  // (being made)
	model_icons[i].used = text_frames;
	float a = alpha;
	if (i == shown && model_icons[i].ready != 0)
		a *= SDL_clamp((SDL_GetTicks() - model_icons[i].ready) / MODEL_ICON_FADE, 0.0f, 1.0f);
	HudQuad *q = hud_quad_add();
	if (q != NULL)
		*q = (HudQuad){ qx, qy, points, points, 0, 0, 1, 1, { a, a, a, a }, { a, a, a, a }, .texture = model_icons[i].texture,
		                .premultiplied = true };
	return true;
}

/*
 * TYR3D_RENDER_ICONS=<dir>: the items' icons rendered from their models into <dir>/<model>.png. One three-quarter view for
 * every model: turned ICON_YAW clockwise and its front tilted ICON_TILT up towards a camera that looks straight down, as
 * the store's pad's does, so that it is lit as the pad's ship is (the sun from the upper left, the sky, its own shadows,
 * the bloom). Each is rendered twice into the window's left square, over black and over grey: the difference is its alpha
 * (glass shows through), over black its colours with the light round what glows; then it is framed by what shows of it,
 * its longer side ICON_SIZE less the margins in every icon, and resized from three to four times that (Mitchell-
 * Netravali). The picture: straight alpha, the colours as the canvas blends them (sRGB, rendered over black divided by
 * the alpha, which is at least the brightest colour: the glow round a lamp is light over the well).
 */
#define ICON_SIZE 512
#define ICON_MARGIN 0.06f   // round the model's longer side, of the icon's
#define ICON_YAW 30.0f      // degrees, clockwise
#define ICON_TILT 35.0f     // degrees: the camera 55 degrees above the model's horizon
#define ICON_FOV 20.0f      // degrees across the fitted square: a gentle perspective
#define ICON_RADIUS 50.0f   // the sphere round the model's bounds (world units), its middle that high + 4: in the shadows' reach
#define ICON_GREY 191       // the second background (0.75 in linear light: below the bloom's threshold)

static float icon_linear[256];

// The window's left square (its height) of one of an icon's renders, over a background of grey: RGBA, rows from the top.
static Uint8 *icon_render(const RGPUIcon *icon, const LoadedModel *loaded, Uint8 grey, int *side)
{
	BTBHGPUWindowReport frame;
	if (!begin_frame(&frame))
		return NULL;
	const float W = (float)frame.logical_width, H = (float)frame.logical_height;
	const float fx = (float)l3d_field_x(), fw = (float)l3d_field_w();
	// The square fitted round the sphere: the camera fits the field's width at the sphere's middle into a square that
	// many times larger than the window's left square, around it.
	const float zoom = 0.47f * fw / ICON_RADIUS;
	const float mid = -1 + H / W;
	const float ndc_rect[4] = { mid - zoom * H / W, -zoom, mid + zoom * H / W, zoom };
	const float height = ICON_RADIUS + 4;
	const float tilt = rgpu_camera.tilt_degrees, fov = rgpu_camera.fov_degrees;
	rgpu_camera.tilt_degrees = 0;
	rgpu_camera.fov_degrees = ICON_FOV;
	const Camera3D camera = fit_camera(height, 1.0f, ndc_rect, false, false, false);
	rgpu_camera.tilt_degrees = tilt;
	rgpu_camera.fov_degrees = fov;
	shown_view.valid = false;

	Uint32 palette[256];
	for (int i = 0; i < 256; ++i)
	{
		const int c = icon->ramp >= 0 ? (icon->ramp << 4 | (i & 0x0f)) & 0xff : i;
		palette[i] = pack_rgba(colors[c].r, colors[c].g, colors[c].b);
	}
	const float radius = sqrtf(loaded->half[0] * loaded->half[0] + loaded->half[1] * loaded->half[1] + loaded->half[2] * loaded->half[2]);
	const Mat4 chain[] = { mat4_translation(fx + fw / 2, height, L3D_PLAYFIELD_H - fw / 2), mat4_rotation(0, -ICON_TILT),
	                       mat4_rotation(1, -ICON_YAW) };
	const Mat4 placement = mat4_chain((int)COUNTOF(chain), chain);
	int instance_count = 0, batch_count = 0;
	add_showcase_model(icon->model, &placement, ICON_RADIUS / radius * loaded->footprint, 1.0f, palette, &instance_count, &batch_count);
	static Uint8 casts_shadow[MAX_BATCHES];
	const bool shadows = shadows_enabled();
	for (int i = 0; i < batch_count; ++i)
		casts_shadow[i] = shadows;
	BTBHGPUSceneLighting lighting;
	scene_lighting(&lighting, &camera, shadows, false);
	BTBHGPUScenePost post;
	Uint32 render_w, render_h;
	scene_post(&post, &frame, &render_w, &render_h);
	render_w = frame.drawable_width;  // (the window's own pixels: not scaled up)
	render_h = frame.drawable_height;
	post.upscale_mode = BTBH_GPU_SCENE_UPSCALE_LINEAR;
	post.anti_aliasing = 0;  // (made from three to four times its size; both renders alike)
	BTBHGPUSceneReport scene_report;
	if (batch_count == 0 ||
	    btbh_gpu_window_scene_present_instances_with_visibility(window,
	        shader_paths[SH_MODEL_VERT], shader_paths[SH_ANIMATED_MODEL_VERT],
	        shader_paths[SH_SHADOW_FAST_VERT], shader_paths[SH_SHADOW_FAST_FRAG],
	        shader_paths[SH_SHADOW_VERT], shader_paths[SH_ANIMATED_SHADOW_VERT], shader_paths[SH_SHADOW_FRAG],
	        shader_paths[SH_MODEL_FRAG], shader_paths[SH_MODEL_UNSHADOWED_FRAG],
	        shader_paths[SH_POST_VERT], shader_paths[SH_POST_FRAG],
	        shader_format, render_w, render_h,
	        camera.view_projection.m, camera.right, camera.up, camera.position,
	        &lighting, &post, instances, instance_count, instance_count, batches, NULL, casts_shadow, (uint32_t)batch_count,
	        grey, grey, grey, 255, &scene_report) != BTBH_GPU_OK)
	{
		fprintf(stderr, "warning: icons: %s: the scene failed: %s\n", m3d_models[icon->model].name, batch_count == 0 ? "no model" : scene_report.message);
		present_canvas(NULL, 0, false, true, &frame);
		return NULL;
	}
	btbh_gpu_window_request_presented_frame_readback(window);
	BTBHGPUCanvasPass pass;
	memset(&pass, 0, sizeof(pass));
	BTBHGPUCanvasReport report;
	if (btbh_gpu_window_canvas_present(window, shader_paths[SH_CANVAS_VERT], shader_paths[SH_CANVAS_FRAG],
	                                   shader_paths[SH_CANVAS_TEXTURED_FRAG], shader_format, NULL, 0, NULL, 0, &pass, 1, &report) != BTBH_GPU_OK)
	{
		fprintf(stderr, "warning: icons: canvas present failed: %s\n", report.message);
		return NULL;
	}
	const size_t needed = (size_t)frame.drawable_width * frame.drawable_height * 4;
	if (needed > readback_capacity)
	{
		free(readback_rgba);
		readback_rgba = malloc(needed);
		readback_capacity = readback_rgba != NULL ? needed : 0;
	}
	BTBHGPUCanvasReport readback;
	if (readback_rgba == NULL ||
	    btbh_gpu_window_readback_presented_frame(window, readback_rgba, (uint32_t)readback_capacity, &readback) != BTBH_GPU_OK)
	{
		fprintf(stderr, "warning: icons: no readback\n");
		return NULL;
	}
	const int s = (int)SDL_min(readback.drawable_width, readback.drawable_height);
	Uint8 *square = malloc((size_t)s * s * 4);
	if (square == NULL)
		return NULL;
	for (int y = 0; y < s; ++y)
		memcpy(square + (size_t)y * s * 4, readback_rgba + (size_t)y * readback.drawable_width * 4, (size_t)s * 4);
	*side = s;
	return square;
}

bool rgpu_render_icons(const char *dir, const RGPUIcon *icons, int count)
{
	if (window == NULL)
		return false;
	SDL_CreateDirectory(dir);
	for (int i = 0; i < 256; ++i)
	{
		const float c = i / 255.0f;  // (the post's sRGB, inverted)
		icon_linear[i] = powf((c + 0.055f) / 1.055f, 2.4f);
	}
	icon_linear[0] = 0;
	sync_model_cache();
	int written = 0;
	for (int n = 0; n < count; ++n)
	{
		const RGPUIcon *icon = &icons[n];
		const LoadedModel *loaded = icon->model >= 0 && icon->model < m3d_model_count ? get_model(icon->model) : NULL;
		if (loaded == NULL || loaded->footprint <= 0)
		{
			fprintf(stderr, "warning: icons: model %d isn't there\n", icon->model);
			continue;
		}
		const char *name = m3d_models[icon->model].name;
		int side = 0, side_grey = 0;
		Uint8 *black = icon_render(icon, loaded, 0, &side);
		Uint8 *grey = black != NULL ? icon_render(icon, loaded, ICON_GREY, &side_grey) : NULL;
		float *premultiplied = black != NULL && grey != NULL && side == side_grey ? malloc((size_t)side * side * 4 * sizeof(float)) : NULL;
		float *resized = malloc((size_t)ICON_SIZE * ICON_SIZE * 4 * sizeof(float));
		Uint8 *png = malloc((size_t)ICON_SIZE * ICON_SIZE * 4);
		bool ok = premultiplied != NULL && resized != NULL && png != NULL;
		int x0 = side, y0 = side, x1 = -1, y1 = -1;
		if (ok)
		{
			// The backgrounds: the square's corners.
			float under_black[3] = { 0, 0, 0 }, under_grey[3] = { 0, 0, 0 };
			const int corners[4] = { 0, side - 1, (side - 1) * side, side * side - 1 };
			for (int k = 0; k < 4; ++k)
				for (int c = 0; c < 3; ++c)
				{
					under_black[c] += icon_linear[black[corners[k] * 4 + c]] / 4;
					under_grey[c] += icon_linear[grey[corners[k] * 4 + c]] / 4;
				}
			const float range = (under_grey[0] - under_black[0]) + (under_grey[1] - under_black[1]) + (under_grey[2] - under_black[2]);
			ok = range > 0.5f;
			for (int p = 0; ok && p < side * side; ++p)
			{
				float difference = 0;
				for (int c = 0; c < 3; ++c)
				{
					const float b = icon_linear[black[p * 4 + c]];
					difference += icon_linear[grey[p * 4 + c]] - b;
					premultiplied[p * 4 + c] = SDL_max(b - under_black[c], 0.0f);
				}
				const float a = SDL_clamp(1 - difference / range, 0.0f, 1.0f);
				premultiplied[p * 4 + 3] = a;
				if (a > 0.04f)
				{
					const int x = p % side, y = p / side;
					x0 = SDL_min(x0, x);
					x1 = SDL_max(x1, x);
					y0 = SDL_min(y0, y);
					y1 = SDL_max(y1, y);
				}
			}
			if (!ok)
				fprintf(stderr, "warning: icons: %s: the backgrounds aren't apart (%.3f)\n", name, range);
		}
		if (ok && x1 < 0)
		{
			fprintf(stderr, "warning: icons: %s: nothing shows\n", name);
			ok = false;
		}
		if (ok)
		{
			if (x0 == 0 || y0 == 0 || x1 == side - 1 || y1 == side - 1)
				fprintf(stderr, "warning: icons: %s: cut at the render's edge\n", name);
			// Framed: its longer side ICON_SIZE less the margins, in the middle.
			const double longer = SDL_max(x1 + 1 - x0, y1 + 1 - y0), span = longer / (1 - 2 * ICON_MARGIN);
			const double mx = (x0 + x1 + 1) / 2.0, my = (y0 + y1 + 1) / 2.0;
			ok = model_icon_resample(premultiplied, side, side, mx - span / 2, my - span / 2, mx + span / 2, my + span / 2, resized, ICON_SIZE);
			for (int p = 0; ok && p < ICON_SIZE * ICON_SIZE; ++p)
			{
				float colour[3], brightest = 0;
				for (int c = 0; c < 3; ++c)
				{
					const float v = SDL_clamp(resized[p * 4 + c], 0.0f, 1.0f);
					colour[c] = SDL_max(1.055f * powf(v, 1 / 2.4f) - 0.055f, 0.0f);
					brightest = SDL_max(brightest, colour[c]);
				}
				const float a = SDL_max(SDL_clamp(resized[p * 4 + 3], 0.0f, 1.0f), brightest);
				for (int c = 0; c < 3; ++c)
					png[p * 4 + c] = a > 0 ? (Uint8)lroundf(SDL_min(colour[c] / a, 1.0f) * 255) : 0;
				png[p * 4 + 3] = (Uint8)lroundf(a * 255);
			}
			char path[1200];
			snprintf(path, sizeof(path), "%s/%s.png", dir, name);
			ok = ok && btbh_gpu_write_png_rgba8(path, ICON_SIZE, ICON_SIZE, png) == BTBH_GPU_OK;
			if (ok)
			{
				++written;
				printf("icons: %s: %dx%d of a %d square, written\n", name, x1 + 1 - x0, y1 + 1 - y0, side);
			}
			else
				fprintf(stderr, "warning: icons: %s: not written\n", path);
		}
		free(black);
		free(grey);
		free(premultiplied);
		free(resized);
		free(png);
	}
	printf("icons: %d of %d written into %s\n", written, count, dir);
	return written == count;
}
