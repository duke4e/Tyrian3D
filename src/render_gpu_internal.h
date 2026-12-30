/*
 * Tyrian3D: what the GPU renderer's files share (render_gpu*.c): the types, limits, state and helpers that
 * more than one of them uses. Not for the rest of the game, which goes through render_gpu.h.
 *
 * The renderer's files:
 *   render_gpu.c          the device, window, shaders and shared textures (rgpu_init, rgpu_shutdown), the
 *                         helpers the presentation paths share (frames, the canvas, the blurred scene) and the
 *                         2D presentation (rgpu_present_2d)
 *   render_gpu_ui.c       the UI's drawing (ui.c): its quads, images, sprites and the pictures drawn anew
 *   render_gpu_3d.c       the 3D view: matrices, camera, layer alignment, the layer atlas, the HUD and texts,
 *                         the models (add_object_batches), the volumetric sprites, rgpu_present_3d
 *   render_gpu_clouds.c   the clouds over backgrounds 2 and 3
 *   render_gpu_terrain.c  the ground as terrain: relief, terrain rows, what stands on it, solids
 *   render_gpu_maps.c     the background maps: tile atlas, terrain textures, plants, clipping, stars, planets
 *   render_gpu_env.c      the environment: sky light, particles, lights, shadows, post (present_3d)
 *   render_gpu_scenes.c   the scenes of the menus and modes: the store's ship, the jukebox, Destruct, the
 *                         rail levels, the modern UI's screens, the items' icons
 *
 * Each declaration here is defined once, in the file named above the part it is in.
 */
#ifndef RENDER_GPU_INTERNAL_H
#define RENDER_GPU_INTERNAL_H

#include "render_gpu.h"

#include "background3d.h"
#include "backgrnd.h"
#include "config.h"
#include "debugmode.h"
#include "destruct3d.h"
#include "devtools.h"
#include "jukebox3d.h"
#include "font.h"
#include "fonthand.h"
#include "keyboard.h"
#include "mainint.h"
#include "mouse.h"
#include "player.h"
#include "model_icons.h"
#include "models3d.h"
#include "palette.h"
#include "pcxmast.h"
#include "particles3d.h"
#include "rail.h"
#include "picload.h"
#include "file.h"
#include "paths3d.h"
#include "rogue.h"
#include "settings3d.h"
#include "sprite.h"
#include "text_record.h"
#include "ui.h"
#include "varz.h"
#include "volume3d.h"

#include <btbh_gpu/btbh_gpu.h>

#include "cgltf.h"
#include "pcxmast.h"

#include <zlib.h>

#include <limits.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* --- render_gpu.c ----------------------------------------------------------------------------- */

#define SCREEN_W 320
#define SCREEN_H 200

// Each layer gets a slot in one atlas texture; the padding rows keep nearest sampling at the
// slot edges from picking up the neighbouring layer.
#define ATLAS_SLOT_H (L3D_ROWS + 8)
#define ATLAS_H (ATLAS_SLOT_H * L3D_MAX_LAYERS)
// Background tiles sit this far below their layer, so that the captured layer, which is exact
// inside the playfield (filters and all), is drawn over them.
#define TILE_BELOW_LAYER 0.05f

// Background map tiles and starfield pixels drawn per frame, at most.
#define MAX_TILES 6144
#define MAX_STARS 4096
#define DEEP_STARS 720  // the deep starfield's stars, all layers (add_deep_star_batch)
#define NEBULA_PATCHES 6  // the nebula's patches deep under the stars (add_nebula_batch)
#define WEATHER_FLAKES 350  // the weather's flakes or embers (add_weather_batch: WEATHER_BANDS * WEATHER_PER_BAND)
#define MAX_CLOUD_PUFFS 4096  // the clouds' puffs (add_cloud_puffs)
#define MAX_PLANTS 12000      // plants drawn per frame (vegetation)
extern float sun_direction[3];
extern BTBHGPUWindow *window;
extern BTBHGPUShaderFormat shader_format;
extern BTBHGPUTexture *screen_texture;
// The HUD panel in the 3D view, four times the screen's resolution (hud_panel_hd).
#define PANEL_HD_SCALE 4
#define PANEL_HD_W ((SCREEN_W - L3D_PLAYFIELD_W) * PANEL_HD_SCALE)
#define PANEL_HD_H (SCREEN_H * PANEL_HD_SCALE)
extern BTBHGPUTexture *panel_texture;
extern BTBHGPUTexture *panel_art;
extern BTBHGPUTexture *layer_atlas;
extern BTBHGPUTexture *tile_atlas;
extern BTBHGPUTexture *white_texture;
extern BTBHGPUTexture *particle_texture;
extern BTBHGPUTexture *fire_texture;
// The explosions' puffs from their first moment to their last, PUFF_STAGES pictures in PUFF_COLUMNS columns: fire and smoke.
#define PUFF_STAGES 16
#define PUFF_COLUMNS 4
extern BTBHGPUTexture *burning_texture, *smoking_texture;
extern BTBHGPUTexture *ring_texture;
extern BTBHGPUTexture *star_texture;
extern BTBHGPUTexture *nebula_texture;
extern BTBHGPUTexture *leaf_texture;
extern BTBHGPUTexture *gull_texture;
extern BTBHGPUTexture *world_textures[J3D_TEXTURES];
extern BTBHGPUCustomMesh *world_meshes[2];
extern BTBHGPUTexture *world_ring_texture;
extern BTBHGPUCustomMesh *billboard_mesh;
// Filtered backgrounds composed on the CPU (background3d.h): a square slot per background.
#define COMPOSED_SIZE 1024
extern BTBHGPUTexture *composed_texture;
extern BTBHGPUCustomMesh *quad_mesh;
extern BTBHGPUCustomMesh *fade_meshes[2];

typedef struct
{
	BTBHGPUModel *gpu;
	bool load_attempted;
	uint32_t material_count;
	BTBHGPUModelMaterialInfo materials[16];
	int palette_index[16];  // per material: the palette index that colours it, or -1
	bool water[16];         // per material: water ("<name>water@<index>"), see water_shade
	bool flat[16];          // per material: it has a flat plate (FLAT_AREA of faces in one plane's direction), see flat_roughness
	float center[3];
	float half[3];    // half the size of its bounds, model units
	float footprint;  // larger of width and depth, model units
	BTBHGPUCustomMesh *text;      // what is written on it (M3DModel.text), as quads of text_atlas
	BTBHGPUTexture *text_atlas;
} LoadedModel;
extern LoadedModel loaded_models[M3D_MAX_MODELS];

typedef struct VolumeSheet VolumeSheet;
extern Uint32 screen_rgba[SCREEN_W * SCREEN_H];

// Darkness over the whole window on spotlight levels (see build_spotlight).
#define SPOT_W 320
#define SPOT_H 200
extern BTBHGPUTexture *spot_texture;
extern BTBHGPUTexture *showcase_texture;

// The modern HUD's quads (build_modern_hud), drawn over the screen's: coloured, or from the HUD's
// text texture (white text, tinted).
typedef struct
{
	float x, y, w, h;
	float u0, v0, u1, v1;
	float left[4], right[4];  // colours at the left and right edges
	BTBHGPUTexture *texture;  // NULL: plain colour
	bool graded;              // the bottom edge in below (left and right are then its top's)
	float below[4];
	bool poly;                // any four corners (px, py) in black of opacities pa (no texture)
	float px[4], py[4], pa[4];
	bool free;                // any four corners as given (the UI's shapes, ui.c), from the texture or not
	BTBHGPUCanvasVertex corner[4];
	bool picture;             // from the screen's picture, sharp where it is magnified (rgpu_ui_picture)
	bool premultiplied;       // the texture's colours are multiplied by its alpha (and so are the quad's: the items'
	                          // icons from their models, rgpu_ui_model_icon)
} HudQuad;
extern HudQuad *hud_quads;
extern int hud_quad_count, hud_quad_room;
extern int hud_under;
bool hud_quads_room(int n);
HudQuad *hud_quad_add(void);
extern Uint32 atlas_rgba[L3D_WIDTH * ATLAS_H];
extern BTBHGPUTexture *layer_water;
extern BTBHGPUTexture *tile_water;
extern BTBHGPUTexture *composed_water;
#define CLOUD_TEXELS 512   // canvas size in texels
#define CLOUD_FINE 2       // the texture's texels a canvas texel, each way
#define MAX_CLOUD_CANVASES 2
extern BTBHGPUTexture *cloud_texture;
extern BTBHGPUTexture *puff_texture;
extern Uint32 layer_water_rgba[L3D_WIDTH * ATLAS_H];
extern float glint_time;
extern float ahead;
extern float background_speed[4];
extern float bloom_parameters[4];
Uint32 water_mask(Uint32 color);
bool background_layer(L3DLayerType type);

// Backgrounds' surfaces with the Effects setting: the sun's glints on water (where mask says), and
// a gentle relief from the pixels' brightness that the explosions' lights bring out (a negative
// normal scale, see the fork's shader).
#define BACKGROUND_RELIEF 3.0f
extern float water_rgb[3];
extern float tile_fade;
extern float filter_dim;
void set_glints(BTBHGPUSceneGeometryBatch *b, BTBHGPUTexture *mask);

// The tile atlas has pages coloured with different palettes: the frame's colours, and those
// colours as recoloured by a level's filters (water, lava, ice).
#define TILE_PAGES 4
extern Uint8 void_index;
extern bool tile_indices_valid;
extern int hd_scale;
extern BTBHGPUTexture *tile_atlas_hd;
extern unsigned int hd_generation;
extern int hd_budget;
extern int colors_stable;
#define HD_ROWS_PER_FRAME 2             // (a row takes a millisecond or two, a page a few)
typedef struct
{
	bool valid;
	unsigned int generation;  // b3d_map_generation it was coloured for
	Uint32 colors_hash;
	bool ground_zero;         // colour 0 of background 1 is drawn (a filter recolours it)
	unsigned int used;        // frame it was last used in
	bool hd;                  // tile_atlas_hd's page holds it too
} TilePage;
extern TilePage tile_pages[TILE_PAGES];
extern Uint8 *readback_rgba;
extern size_t readback_capacity;

enum
{
	SH_MODEL_VERT,
	SH_ANIMATED_MODEL_VERT,
	SH_SHADOW_FAST_VERT,
	SH_SHADOW_FAST_FRAG,
	SH_SHADOW_VERT,
	SH_ANIMATED_SHADOW_VERT,
	SH_SHADOW_FRAG,
	SH_MODEL_FRAG,
	SH_MODEL_UNSHADOWED_FRAG,
	SH_POST_VERT,
	SH_POST_FRAG,
	SH_CANVAS_VERT,
	SH_CANVAS_FRAG,
	SH_CANVAS_TEXTURED_FRAG,
	SH_COUNT
};
extern char shader_paths[SH_COUNT][1200];
BTBHGPUTexture *create_texture_filtered(int width, int height, BTBHGPUTextureColorSpace color_space, BTBHGPUTextureFilter filter);
BTBHGPUTexture *create_texture(int width, int height, BTBHGPUTextureColorSpace color_space);
BTBHGPUTextureFilter map_filter(void);
float tile_inset(void);
void bleed_into_clear(Uint32 *rgba, int width, int first_row, int rows);
float nebula_fbm(float x, float y, int period, Uint32 seed);
extern float text_density;
extern Uint32 text_frames;
bool begin_frame(BTBHGPUWindowReport *report);
void convert_pixels(const Uint8 *pixels, Uint32 *dst);
void convert_screen(const SDL_Surface *screen, Uint32 *dst);

// A menu or message shown over the 3D view's last frame (rgpu_present_3d_menu), while it presents.
typedef struct
{
	bool on;
	const Uint8 *backdrop;    // the screen as it was when the frame showed (SCREEN_W x SCREEN_H)
	const int (*shades)[4];   // the boxes the menu darkened: x1, y1, x2, y2 (JE_barShade's)
	int shade_count;
	float map[4];             // where the playfield is in the window: x, y, and window pixels per screen pixel
	bool modern;              // the screen published over the level, in the modern UI's style (ui.h), instead
} MenuOverlay;
extern MenuOverlay menu;
extern int hd_picture;
extern int hd_picture_before;
// The picture sliding over the screen (rgpu_picture_slide) and the earlier one, each with its top left corner on the
// screen, and whether the screen shows them this frame.
typedef struct
{
	int picture, x, y;
	bool shown;
} SlidePicture;
extern SlidePicture slide[2];
extern int hd_face;
extern bool hd_frame_shown;
extern const TextRecord *frame_texts[32];
extern int frame_text_count;
extern float canvas_fade[4];

// A rectangle of the screen texture (in screen pixels) drawn to a rectangle of the window.
typedef struct
{
	float x, y, w, h;
	float source_x, source_y, source_w, source_h;
	bool panel;  // from the high-resolution HUD panel (its source rectangle in screen pixels)
	bool sharp;  // the whole screen magnified in whole steps first, then smoothly to its size (sharp_steps)
} CanvasQuad;
CanvasQuad whole_screen_quad(const SDL_Rect *dst);

#define MAX_CANVAS_QUADS 4
extern BTBHGPUTexture *sharp_target;
extern int sharp_w, sharp_h;
extern float picture_magnification;

/*
 * The 3D scene blurred for the frosted glass of the screens over a level (the in-game options, help,
 * the level's end): the scene as composited is copied (scene_capture, after it is drawn), then made
 * smaller in halves into SCENE_BLUR_STEPS targets in passes of the canvas; the last, an eighth of the
 * window's size or so, is what the glass shows. Made again only when the scene does (scene_blur_key).
 */
#define SCENE_BLUR_STEPS 4
extern BTBHGPUTexture *scene_blur[SCENE_BLUR_STEPS];
extern BTBHGPUTexture *scene_capture;
extern bool scene_blur_valid;
extern Uint64 scene_blur_key;
bool scene_blur_targets(float w, float h);
void present_canvas(const CanvasQuad *quads, int quad_count, bool spotlight, bool clear, const BTBHGPUWindowReport *frame);
extern BTBHGPUTexture *blur_texture;
extern bool blur_ready;
extern float cover_map[4];
extern BTBHGPUTexture *frost_texture;
extern bool blur_ready_once;
void make_blur(const Uint32 *rgba, float window_w, float window_h);
void frost_quad(const float x[4], const float y[4], const float (*tint)[4]);
void colour_quad(const float x[4], const float y[4], const float (*rgba)[4]);
void add_surround(const SDL_Rect *dst, float window_w, float window_h);
void add_backdrop(float window_w, float window_h, const float *hole);

/* --- render_gpu_ui.c -------------------------------------------------------------------------- */

void forget_ui_textures(void);
int match_hd_picture(const Uint8 *picture, Uint32 *rgba);
void hd_picture_fade(int best);
bool match_hd_slide(const Uint8 *picture, Uint32 *rgba);
void add_hd_picture(float sx, float sy, float sw, float sh, float x, float y, float w, float h, float alpha);
void add_hd_slide(const SDL_Rect *dst);
void find_hd_logos(const Uint8 *picture, Uint32 *rgba);
void add_hd_logos(const SDL_Rect *dst);
void find_hd_face(const Uint8 *picture, Uint32 *rgba);
void add_hd_face(float sx, float sy, float sw, float sh, float x, float y, float w, float h, float alpha);

/* --- render_gpu_3d.c -------------------------------------------------------------------------- */

typedef struct { float m[16]; } Mat4;  // column-major
Mat4 mat4_identity(void);
Mat4 mat4_translation(float x, float y, float z);
Mat4 mat4_scaling(float s);
Mat4 mat4_rotation(int axis, float degrees);
Mat4 mat4_chain(int count, const Mat4 *matrices);
Mat4 mat4_mul(const Mat4 *a, const Mat4 *b);

typedef struct
{
	Mat4 view_projection;
	float position[3];
	float right[3];
	float up[3];
	float forward[3];
	// A window position in NDC maps to the view ray with slopes (along right and up)
	// (ndc - ndc_offset) / ndc_scale * tan_half (ndc_slopes).
	float ndc_scale[2], ndc_offset[2];
	float tan_half[2];
	bool sideways;  // the view turned clockwise: its up is the window's right
} Camera3D;
void ndc_slopes(const Camera3D *camera, const float ndc[2], float slope[2]);
#define CHASE_AHEAD 2400.0f
Camera3D fit_camera(float reference_height, float viewport_aspect, const float ndc_rect[4], bool upside_down, bool sideways, bool chase);

// How far up the level the background maps are drawn (game pixels above the screen's top edge),
// and the distance over which they fade out before that.
// (Seen from the side, the window shows further ahead.)
#define BACKGROUND_AHEAD (l3d_sideways ? 1100.0f : l3d_chase ? CHASE_AHEAD : 640.0f)
#define BACKGROUND_FADE 160.0f
void add_outside_shade(const Camera3D *camera, float reference, float clip_x, float window_w, float window_h);

// The view last shown, for mapping the mouse pointer onto the player's plane.
typedef struct
{
	bool valid;
	Camera3D camera;
	float reference;           // the player's plane's height
	float window_w, window_h;  // window points
} ShownView;
extern ShownView shown_view;

/*
 * Layer alignment. The game draws every layer in the same screen coordinates, but in the view the
 * layers are planes at different heights, and with perspective the same position would be seen
 * at different places on different layers: a turret's shots and its explosion away from the
 * turret, a ground enemy's shadow off its sprite. So each plane is scaled about the point below
 * the camera by its distance from the camera relative to the player's plane: a position on any
 * layer is seen where the same position on the player's plane is, as in the game. Objects scale
 * with the plane they stand on, so they keep their sprites' size; depth still decides what is in
 * front, and light and shadows are 3D. TYR3D_LAYER_PARALLAX=1 shows the planes unscaled.
 */
typedef struct
{
	bool on;
	float cx, cy, cz;  // the camera's position
	float reference;   // the player's plane's height
} Alignment;
extern Alignment align;
void set_alignment(const Camera3D *camera, float reference_height);
float align_scale(float height);
Mat4 aligned(const Mat4 *transform);
void plane_footprint_world(const Camera3D *camera, float height, float far_z, float rect[4]);
float plane_grazing(const Camera3D *camera);
void plane_footprint(const Camera3D *camera, float height, float rect[4]);
void filter_colors(int hue, int brightness, const Uint32 palette[256], Uint32 colors[256]);
double linear_ratio(const Uint32 colors[256], const Uint32 against[256]);
void frame_colors(const L3DFrame *frame, Uint32 colors[256]);
extern float tile_filter_dim;
extern float tile_filter_light;
bool uniform_fade(float *fade);
void dim_by_filter(BTBHGPUSceneGeometryBatch *b);
void dim_by_fade(BTBHGPUSceneGeometryBatch *b);
void dim_tiles(BTBHGPUSceneGeometryBatch *b);
extern const B3DTerrain *frame_terrains[B3D_SETS + 1];
extern const L3DBackground *lift_ground;
extern const B3DTerrain *lift_terrain;
extern float object_lifts[L3D_MAX_OBJECTS];
extern float object_bases[L3D_MAX_OBJECTS];
extern float object_squash[L3D_MAX_OBJECTS];
// How the frame's objects lean with the ground under them (compute_object_lifts, lean_matrix): the slope
// of the ground as drawn under them (world rise per world unit across x and z; 0, 0: upright), the point
// they lean about (game position as drawn, and its height before alignment), and how much higher than
// its object's plane through that point a piece stands (world; lean_group).
typedef struct
{
	float sx, sz;
	float x, y, height;
	float offset;
} ObjectLean;
extern ObjectLean object_leans[L3D_MAX_OBJECTS];
extern float object_shown[L3D_MAX_OBJECTS];
extern bool object_covered[L3D_MAX_OBJECTS];
float lean_rise(const ObjectLean *lean, float height, const float p[3]);
bool stars_covered(void);
bool capture_hidden(const L3DFrame *frame, const L3DBackground *background, bool composed, bool relief);
void build_layer_atlas(const L3DFrame *frame, const Uint32 colors[256], const bool *native, const bool *composed_layer, int *slot_of_layer, int *slot_count);

typedef struct
{
	bool split;        // panel and playfield placed separately (else the whole screen at dst)
	float playfield[4];  // x, y, w, h in logical window pixels
	float panel[4];
} Layout3D;
Layout3D layout_3d(float window_w, float window_h, const SDL_Rect *dst);
int layout_quads(const Layout3D *layout, const SDL_Rect *dst, CanvasQuad quads[MAX_CANVAS_QUADS]);
void build_hud(const SDL_Surface *hud, const L3DFrame *frame, bool split);
void hud_panel_hd(const SDL_Surface *hud);
float snap_to_pixel(float points);
bool fonts_enabled(void);
const Uint8 *screen_without_texts(const SDL_Surface *screen);
void screen_text_quads(float ox, float oy, float kx, float ky, int clip_w, int clip_h);
void playfield_text_quads(const Layout3D *layout);
void value_text_quads(const L3DFrame *frame, const Layout3D *layout);
void build_modern_hud(float window_w, float window_h, const Layout3D *layout);
void debug_status_quads(float window_w, float window_h);
void fps_quads(float window_w, float window_h);
bool gpu_profile(void);
extern Uint64 profile_rows_ticks;
extern int profile_rows;
extern Uint64 profile_lift_ticks;
int compare_doubles(const void *a, const void *b);
void sync_model_cache(void);
Uint8 palette_albedo(Uint8 value);
void palette_emission_of(BTBHGPUSceneGeometryBatch *b, const Uint8 now[3], int index);
LoadedModel *get_model(int index);
// A player's ship (its model, or one of the two halves of a ship drawn as volumes).
static inline bool player_ship(const L3DObject *object)
{
	return object->key >= L3D_KEY_PLAYER && object->key < L3D_KEY_SIDEKICK;
}
float object_x(const L3DObject *object);
float object_y(const L3DObject *object);
void write_instance_world(float *instance, const Mat4 *transform, float brightness);
void write_instance(float *instance, const Mat4 *transform, float brightness);
void init_batch(BTBHGPUSceneGeometryBatch *b);

// FSR 3's motion of the level scene's instances (render_gpu_motion.c): each writer says how its instance (written
// already) moved since the last present; one that says nothing stands still.
extern Uint32 scene_post_count;  // (scene_post's calls: another scene presented between two level presents)
extern float motion_ticks;       // game ticks since the last present (0 when it doesn't follow it)
void motion_begin(const L3DFrame *frame);
bool motion_reset_due(void);
void motion_key(const float *instance, Uint32 site, Uint32 id);
void motion_key_point(const float *instance, Uint32 site, Uint32 id, const float point[3]);
void motion_direct(const float *instance, const float motion[3]);
void motion_shift(const float *instance, const Mat4 *transform, float dx, float dy, float dz);
// (As motion_shift for an instance whose translation isn't its aligned transform's: `now` is that.)
void motion_shift_from(const float *instance, const float now[3], const Mat4 *transform, float dx, float dy, float dz);
void motion_shift_set(const float *instance, const Mat4 *transform, int set);
void motion_shift_world(const float *instance, float dx, float dy, float dz);
void motion_set_shift(int set, float *dx, float *dz);
const float *motion_finish(int instance_count);
// motion_key's sites (a key is its site and an id of its own).
enum
{
	MOTION_OBJECT = 1, MOTION_VOLUME, MOTION_PLANE_PLANT, MOTION_DEEP_STAR, MOTION_NEBULA, MOTION_WEATHER, MOTION_PLANET,
	MOTION_METEOR, MOTION_BIRD, MOTION_STAR, MOTION_COPY
};

// The outlines' copies (render_gpu_3d.c add_outlines): round a ship, its dark edge's and its light line's; round a shot.
#define SHIP_EDGE_COPIES 12
#define SHIP_LIGHT_COPIES 8
#define SHOT_COPIES 8
#define SHOTS_COPIED 64
#define OUTLINE_COPIES (2 * (SHIP_EDGE_COPIES + SHIP_LIGHT_COPIES) + SHOTS_COPIED * SHOT_COPIES)
#define MAX_INSTANCES (L3D_MAX_LAYERS + L3D_MAX_OBJECTS + MAX_TILES + MAX_STARS + L3D_MAX_BACKGROUNDS + P3D_MAX_PARTICLES + \
                       L3D_MAX_GLOWS + DEEP_STARS + NEBULA_PATCHES + 2 + WEATHER_FLAKES + 32 + 64 + MAX_PLANTS + MAX_CLOUD_PUFFS + OUTLINE_COPIES)
// Background tiles: per background, a batch for each of its cells mirrored or not and fading
// either way or not at all (B3D_ATLAS_CELLS covers the cells of all three backgrounds).
// Terrain: rows of the three backgrounds' maps drawn at most.
#define MAX_TERRAIN_ROW_DRAWS 192
#define MAX_BATCHES (L3D_MAX_LAYERS + M3D_MAX_MODELS * 4 + L3D_MAX_OBJECTS + B3D_ATLAS_CELLS * 12 + 1 + L3D_MAX_BACKGROUNDS + P3D_KIND_COUNT + 2 * PUFF_STAGES + 1 + 1 + MAX_TERRAIN_ROW_DRAWS * 4 + 20 + 4 + SHOTS_COPIED)
extern float instances[MAX_INSTANCES * 24];
extern BTBHGPUSceneGeometryBatch batches[MAX_BATCHES];
extern bool glowing_shot_batch[MAX_BATCHES];
extern bool faint_object_batch[MAX_BATCHES];

// TYR3D_LOG_CLIP (log_clipping): what the frame draws where, kept only while the switch is on. Each
// model object's transform as add_object_batches draws it (before aligned()), and each background
// as add_background_batches draws it: as terrain (the ground's, or a solid) or flat.
typedef struct
{
	const L3DBackground *background;
	const B3DTerrain *terrain;  // NULL: drawn flat
	float height;               // its plane's height (its tiles' and its terrain rows')
	float hole_depth;           // how far its terrain's walls go down where it has nothing
	float shift;                // how far it has scrolled on since the tick (game pixels)
	bool clouds;                // its cloud tiles are clouds (add_cloud_batches), not on its plane
} ClipSurface;
extern Mat4 clip_transforms[L3D_MAX_OBJECTS];
extern Mat4 clip_worlds[L3D_MAX_OBJECTS];
extern bool clip_drawn[L3D_MAX_OBJECTS];
extern ClipSurface clip_surfaces[L3D_MAX_BACKGROUNDS];
extern int clip_surface_count;
bool clip_log_on(void);
Mat4 object_transform(const L3DObject *object, const LoadedModel *loaded, float height);
void add_object_batches(const L3DFrame *frame, const Uint32 colors[256], bool ground, int *instance_count, int *batch_count);
void add_outlines(const Camera3D *camera, float window_w, float window_h, int *instance_count, int *batch_count);
#define SHEET_SPRITES (V3D_COLUMNS * V3D_ROWS)

struct VolumeSheet
{
	const Uint8 *data;  // sheet data this entry was decoded from; NULL = free slot
	Uint8 indices[V3D_ATLAS_W * V3D_ATLAS_H];
	Uint8 cover[V3D_ATLAS_W * V3D_ATLAS_H];
	BTBHGPUTexture *texture;
	Uint32 colors_hash;  // palette the texture was coloured with
	struct
	{
		Uint8 filter;  // 0 = free
		Uint32 colors_hash;
		BTBHGPUTexture *texture;
	} filtered[4];  // the sheet with a sprite filter applied (index = filter | shade)
	// [style][large][open sides][sprite index]
	BTBHGPUCustomMesh *meshes[V3D_STYLE_COUNT][2][16][SHEET_SPRITES + 1];
	bool mesh_built[V3D_STYLE_COUNT][2][16][SHEET_SPRITES + 1];
};
void forget_volume_sheets(void);
BTBHGPUTexture *filtered_volume_texture(VolumeSheet *entry, const Uint32 colors[256], Uint32 colors_hash, Uint8 filter);
Uint32 hash_colors(const Uint32 colors[256]);
VolumeSheet *get_volume_sheet(const Sprite2_array *sheet, const Uint32 colors[256], Uint32 colors_hash);
BTBHGPUCustomMesh *get_volume_mesh(VolumeSheet *entry, unsigned int sprite, bool large, int style, Uint8 open);

typedef struct
{
	char name[16];
	bool tried;
	Uint8 *rgba;
	int w, h;
	BTBHGPUTexture *texture;
	Sint8 has[SHEET_SPRITES + 1][2];  // -1 unknown, 0 no, 1 yes; by sprite and large
	BTBHGPUCustomMesh *meshes[V3D_STYLE_COUNT][2][16][SHEET_SPRITES + 1];
	bool mesh_built[V3D_STYLE_COUNT][2][16][SHEET_SPRITES + 1];
} HDSheet;
HDSheet *get_hd_sheet(const Sprite2_array *sheet);
void forget_hd_sheets(void);
BTBHGPUCustomMesh *get_hd_mesh(HDSheet *hd, unsigned int sprite, bool large, int style, Uint8 open);
void hd_tint(const Uint32 colors[256], float tint[3]);
void add_volume_batches(const L3DFrame *frame, bool ground, int *instance_count, int *batch_count);

/* --- render_gpu_clouds.c ---------------------------------------------------------------------- */

extern int cloud_tile_count;
extern Uint32 cloud_page_colors[4][256];
extern float cloud_ground_top;
extern int cloud_solid_count;
bool clouds_enabled(void);
float cloud_noise(float x, float z, float cell, Uint32 seed);
bool dark_lighting(void);  // the spotlight levels lit by the ship's lamp alone (render_gpu_env.c)
extern const L3DFrame *cloud_frame;
bool low_background(const L3DBackground *background);
bool water_overlay(const L3DBackground *background);
bool cloud_background(const L3DBackground *background, bool composed);
float cloud_base(const float *heights, int layer);
float over_clouds(int set, float base);
void collect_cloud_tiles(const L3DBackground *background, const float view[4], float drop);
void add_cloud_batches(const float *heights, const Camera3D *camera, bool new_frame, int *instance_count, int *batch_count);
void note_cloud_ground(const L3DFrame *frame, const L3DBackground *background, float height, bool solid, bool relief);

/* --- render_gpu_terrain.c --------------------------------------------------------------------- */

float relief_height(void);
const L3DBackground *covering_ground(const L3DFrame *frame);
bool ground_covered(const L3DFrame *frame);
bool relief_frame(const L3DFrame *frame, const bool *composed);
void log_ground(const L3DFrame *frame, const bool *composed);
BTBHGPUCustomMesh *relief_mesh(int cell);

// How far the layers above the ground's enemies move up, so that raised ground stays under the air
// (render_gpu_terrain.c, Terrain).
#define TERRAIN_HEADROOM 36.0f
#define TERRAIN_ROWS_CACHED 192
// How far the ground's walls go down where it has holes (black space).
#define TERRAIN_HOLE_DEPTH 21.0f
// Map rows a terrain texture holds (terrain_ring), more than are ever drawn at once; fewer with HD
// tiles (the texture is b3d_hd_scale() times larger each way).
#define TERRAIN_RING_ROWS 80
int terrain_ring_rows(void);

typedef struct
{
	int set, map_row;
	float hole_depth;
	float cover_depth;        // a solid's: how far down its cover's walls go
	bool ice;                 // under the ice filter: terrain_ice
	unsigned int generation;  // b3d_map_generation + 1, or 0 for a free slot
	Uint32 used;
	BTBHGPUCustomMesh *mesh;
	BTBHGPUCustomMesh *lid;    // a solid's: its top alone
	BTBHGPUCustomMesh *cover;  // a solid's: its top and its walls down to the ground's plane
} TerrainRowMesh;
extern TerrainRowMesh terrain_rows[TERRAIN_ROWS_CACHED];
extern bool terrain_ice[B3D_SETS + 1];  // the solids the ice filter colours this frame
extern bool terrain_batch[MAX_BATCHES];
bool terrain_background(const L3DFrame *frame, const L3DBackground *background);
float solid_top(int set);
float solid_height(const L3DFrame *frame, const L3DBackground *background, float height);
float terrain_hole_depth(bool solid, float height);
float terrain_lift(float x, float y);

typedef struct
{
	bool on;                          // set up for the frame (setup_stand)
	const L3DBackground *background;  // the ground: its terrain's background, else background 1 (flat); NULL: none
	const B3DTerrain *terrain;        // its terrain, or NULL: flat
	float height, k;                  // its plane (its rows' and tiles') and align_scale there
	float plane;                      // background 1's plane, which the lifts are reckoned from
	float rise;                       // the ground's plane above it (a background 2 covering the ground)
	float shift;                      // how far the ground has scrolled on since the tick (game pixels)
	const L3DBackground *low;         // a flat background 2 drawn under the ground enemies, or NULL
	float low_k, low_rise, low_shift; // its align_scale, its plane above background 1's, its scroll
	Uint32 stamp;                     // (the frame's anchors, stand_anchor)
} StandGround;
extern StandGround stand;
bool ground_water_at(float x, float y);
void setup_stand(const L3DFrame *frame, const bool *composed, const float *heights);
float stand_lift(float x, float y, float base, const float footprint[4]);
float stand_ground_at(float x, float z);
float layer_base(const L3DFrame *frame, const float *heights, L3DLayerType layer, int phase);
void compute_object_lifts(const L3DFrame *frame, const float *heights);
void hide_in_solids(const L3DFrame *frame);
float solid_cover_depth(float height);
const TerrainRowMesh *terrain_row_mesh(const B3DTerrain *t, int set, int map_row, float hole_depth, float cover_depth);
// The draw groups of what stands and flies (render_gpu_terrain.c, Draw groups), each drawn under the solids the game
// draws over it, whatever their depths.
typedef enum
{
	DRAW_UNDER_SOLIDS,       // on the ground, under every solid
	DRAW_UNDER_OVER_SOLIDS,  // in the air, under the solids the game draws over the player
	DRAW_OPEN                // by depth alone
} DrawGroup;
DrawGroup draw_group(L3DLayerType layer, int phase);
void set_draw_group(BTBHGPUSceneGeometryBatch *b, DrawGroup group);
void not_on_solids(BTBHGPUSceneGeometryBatch *b);
bool over_solid(const L3DFrame *frame, const L3DBackground *background);
// The stencil values of the solids' covers, and of the tops of those the game draws over the player (over_solid), marked
// again once what stands on the ground is drawn (the renderer's pipelines don't tell stencil masks apart, so a value
// each rather than a bit).
#define SOLID_STENCIL 1
#define OVER_SOLID_STENCIL 2
void add_over_solid_marks(int *instance_count, int *batch_count);
bool moves_over_ground(const L3DObject *object);

// A solid's row where it is drawn, for finding what of the ground it covers.
typedef struct
{
	const B3DTerrain *t;
	float x, z;      // the row as drawn on its plane
	float inv_k;     // 1 / how much larger its plane is drawn (align_scale)
	float z0, z1;    // the world's z it covers
	int map_row, per_y;
} SolidPlace;
extern SolidPlace solid_places[192];
extern int solid_place_count;
void note_solid_place(SolidPlace *p, const B3DTerrain *t, float x, float z, float height, int map_row);
bool under_solid(float wx, float wz);

/* --- render_gpu_maps.c ------------------------------------------------------------------------ */

void prepare_tile_atlas(void);
void add_composed_batches(const L3DFrame *frame, const bool *composed, const Camera3D *camera, const float *heights, const Uint32 colors[256], bool new_frame, int *instance_count, int *batch_count);

typedef struct
{
	unsigned int generation;  // b3d_map_generation + 1 the meshes were made for
	int tint;                 // and the tint they took (make_plant_meshes)
	BTBHGPUCustomMesh *meshes[B3D_PLANT_KINDS];
	BTBHGPUCustomMesh *far_meshes[2][B3D_PLANT_KINDS];  // the palms and trees simpler, for far off (the rail's: present_rail)
} PlantMeshes;
extern PlantMeshes plant_meshes;
void forget_terrain(void);
void make_plant_meshes(const B3DVegetation *veg, int tint_hue, int tint_brightness, const Uint32 colors[256]);
void add_background_batches(const L3DFrame *frame, const bool *composed, const Camera3D *camera, const float *heights, const Uint32 colors[256], int *instance_count, int *batch_count);
void log_clipping(const L3DFrame *frame);
float srgb_to_linear(Uint8 value);
extern float planet_centre[3], planet_radius;
Uint32 hash32(Uint32 x);
float hash_unit(Uint32 x);
float smooth_noise(float t, Uint32 seed);
void add_deep_star_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights, const Uint32 colors[256], int *instance_count, int *batch_count);
void add_nebula_batch(const L3DFrame *frame, const Uint32 colors[256], const Camera3D *camera, const float *heights, int *instance_count, int *batch_count);
void add_weather_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights, int *instance_count, int *batch_count);
void add_planet_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights, int *instance_count, int *batch_count);
void add_meteor_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights, int *instance_count, int *batch_count);
void add_bird_batch(const L3DFrame *frame, const Camera3D *camera, const float *heights, int *instance_count, int *batch_count);
void add_star_batch(const L3DFrame *frame, const bool *composed, const Camera3D *camera, const float *heights, const Uint32 colors[256], int *instance_count, int *batch_count);

/* --- render_gpu_env.c ------------------------------------------------------------------------- */

void set_environment(BTBHGPUSceneLighting *lighting);

// The scene's point lights: the explosions' (particles3d.h) and the glows of shots and other
// lit things (their sprites' colour, a little above them, reaching the ground), the most
// important of them (energy times reach) up to the fork's limit, placed as everything else on
// their plane (aligned). Shots light the ground and the models they pass, with the ground's
// relief (see set_glints).
#define GLOW_LIGHT_ENERGY 2.4f   // per unit of the glow's strength
#define GLOW_LIGHT_LOW 0.35f     // the light at this fraction of the glow's height (under it: it lights the
                                 // ground, not the shot's own model, seen from above)
#define GLOW_LIGHT_REACH 2.6f    // the light reaches this many glow diameters beyond the ground below it

typedef struct
{
	float position[3], radius, color[3], energy;
} PointLight;
int merge_point_lights(BTBHGPUSceneLighting *lighting, const PointLight *candidates, const float *importance, int candidate_count);
bool shadows_enabled(void);
void scene_lighting(BTBHGPUSceneLighting *lighting, const Camera3D *camera, bool shadows, bool level);
void bloom_exposed(BTBHGPUScenePost *post);
void scene_post(BTBHGPUScenePost *post, const BTBHGPUWindowReport *window_frame, Uint32 *render_w, Uint32 *render_h);
void scene_ssao(BTBHGPUScenePost *post, float unit);
void flag_prepass(int count);  // (the first `count` batches)
void present_3d(const SDL_Surface *hud, const L3DFrame *frame, const SDL_Rect *dst);

/* --- render_gpu_scenes.c ---------------------------------------------------------------------- */

void forget_jukebox_scene(void);
BTBHGPUCustomMesh *jukebox_mesh(J3DShape shape);
void forget_destruct_scene(void);
void forget_rail_scene(void);
void forget_model_icons(void);

/* --- render_gpu_volumes.c, and the clouds' medium (render_gpu_clouds.c) ------------------------- */

bool volumes_enabled(void);
bool set_volumes(const L3DFrame *frame, const Camera3D *camera, const float *heights);
float craft_under(const L3DFrame *frame, float x, float y, float radius);
void clear_volumes(void);
int cloud_fog_fields(BTBHGPUSceneVolumeField fields[MAX_CLOUD_CANVASES]);
void forget_cloud_fog(void);

extern DevPerfFrame perf_frame;  // (render_gpu_3d.c)

#endif
