/*
 * FSR 3's motion (the Quality page's Upscaler FSR 3): how far each of the level scene's instances moved in the world
 * since the last present, so the upscaler finds where each surface was a frame ago. The camera stands still while
 * nearly everything under it scrolls, each layer at its own speed, so without it the ground would smear.
 *
 * Each instance writer says how its instance moves, once it is written (an instance that says nothing stands still):
 * - motion_key: by what it is (an object's key, a star's seed): its translation (or a point of it, motion_key_point)
 *   now less where the instance with that key was at the last present. A key new this present, or one that jumped
 *   further than MOTION_JUMP (it came round, as the deep stars do), stands still. Be The Bullet Hell v2's
 *   settle_motions (scene.rs), MOTION_JUMP and all.
 * - motion_shift: by how far the game moved it (a particle by its speed, what lies on a map with the map): where it was
 *   is its place now less that, under the last present's alignment (aligned()), so the camera's shake and the planes'
 *   alignment come in too. motion_shift_world for what is placed in the world, not aligned.
 * Where the maps are (motion_begin): each background set's map corner (b3d_screen_point) as drawn this present, and the
 * explosions' drift (explodeMove), against the last present's.
 *
 * A present that doesn't follow the last one (a new level, another scene type between them, a long gap) starts the
 * history again (motion_reset_due): everything stands still for it and FSR 3 forgets what it accumulated.
 * TYR3D_MOTION_LOG=1 prints a few instances' motions now and then.
 */

#include "render_gpu_internal.h"

#include <math.h>
#include <string.h>

// (World units, game pixels: the fastest shots move about 12 a tick; a deep star coming round, a level's map
// starting over, much further.)
#define MOTION_JUMP 48.0f
// Game ticks between two presents beyond which they don't follow each other (a pause, a loading screen).
#define MOTION_GAP 6.0f

enum { KIND_NONE, KIND_KEY, KIND_POINT, KIND_DIRECT };

static Uint32 stamp = 1;  // per present: an instance's entry is this present's when its stamp is
static Uint32 entry_stamp[MAX_INSTANCES];
static Uint8 entry_kind[MAX_INSTANCES];
static Uint64 entry_key[MAX_INSTANCES];
static float entry_value[MAX_INSTANCES][3];  // a point (KIND_POINT), or the motion (KIND_DIRECT)
static float motions[MAX_INSTANCES * 4];

// The keys' places at the last present and this one: open addressing, a power of two over twice the instances.
#define TABLE_BITS 16
#define TABLE_SIZE (1u << TABLE_BITS)
typedef struct
{
	Uint64 key;  // 0: empty
	float p[3];
	Uint32 generation;
} MotionSlot;
static MotionSlot tables[2][TABLE_SIZE];
static int last_table = 0;
static Uint32 table_generation[2] = { 1, 1 };

// The last present's alignment and the game's time then.
static Alignment last_align;
static bool have_last = false;
static double last_time = 0;
static Uint32 last_posts = 0;
static unsigned int last_generation = 0;
// Each map set's corner (and the explosions', index 0) as drawn, now and at the last present; their shift between.
static float corner[B3D_SETS + 1][2], last_corner[B3D_SETS + 1][2];
static bool corner_known[B3D_SETS + 1], last_corner_known[B3D_SETS + 1];
static float set_shift[B3D_SETS + 1][2];
static double explosion_drift = 0;
static Uint32 drift_frame = 0;
static float drift_speed = 0;
static bool reset_due = true;
float motion_ticks = 0;

Uint32 scene_post_count = 0;

static Uint32 slot_of(Uint64 key)
{
	key ^= key >> 33;
	key *= 0xff51afd7ed558ccdULL;
	key ^= key >> 33;
	return (Uint32)key & (TABLE_SIZE - 1);
}

static const float *find_last(Uint64 key)
{
	const MotionSlot *table = tables[last_table];
	for (Uint32 i = slot_of(key), n = 0; n < TABLE_SIZE; i = (i + 1) & (TABLE_SIZE - 1), ++n)
	{
		if (table[i].generation != table_generation[last_table] || table[i].key == 0)
			return NULL;
		if (table[i].key == key)
			return table[i].p;
	}
	return NULL;
}

static void store(Uint64 key, const float p[3])
{
	const int t = 1 - last_table;
	MotionSlot *table = tables[t];
	for (Uint32 i = slot_of(key), n = 0; n < TABLE_SIZE; i = (i + 1) & (TABLE_SIZE - 1), ++n)
		if (table[i].generation != table_generation[t] || table[i].key == 0 || table[i].key == key)
		{
			table[i].key = key;
			table[i].generation = table_generation[t];
			memcpy(table[i].p, p, sizeof(table[i].p));
			return;
		}
}

bool motion_reset_due(void)
{
	return reset_due;
}

void motion_begin(const L3DFrame *frame)
{
	++stamp;
	// This present follows the last one when nothing else was presented between them and little game time passed.
	const double now = (double)l3d_frame_number + ahead;
	const double ticks = now - last_time;
	reset_due = !have_last || scene_post_count != last_posts || ticks < 0 || ticks > MOTION_GAP ||
	            b3d_map_generation != last_generation;
	motion_ticks = reset_due ? 0.0f : (float)ticks;
	have_last = false;  // (until motion_finish: a present given up before it doesn't follow)
	last_time = now;
	last_generation = b3d_map_generation;

	// The explosions drift down with explodeMove: so far, up to this present.
	if (drift_frame != l3d_frame_number)
	{
		explosion_drift += (double)drift_speed * (double)(l3d_frame_number - drift_frame);
		drift_frame = l3d_frame_number;
		drift_speed = explodeMove;
	}
	memcpy(last_corner, corner, sizeof(corner));
	memcpy(last_corner_known, corner_known, sizeof(corner_known));
	memset(corner_known, 0, sizeof(corner_known));
	corner[0][0] = 0;
	corner[0][1] = (float)fmod(explosion_drift, 65536.0) + explodeMove * ahead;
	corner_known[0] = true;
	for (int i = 0; i < frame->background_count; ++i)
	{
		const L3DBackground *b = &frame->backgrounds[i];
		float x, y;
		if (b->set < 1 || b->set > B3D_SETS || corner_known[b->set] || !b3d_screen_point(b, 0.0f, 0.0f, &x, &y))
			continue;
		corner[b->set][0] = x;
		corner[b->set][1] = y + background_speed[b->set & 3] * ahead;
		corner_known[b->set] = true;
	}
	for (int s = 0; s <= B3D_SETS; ++s)
	{
		set_shift[s][0] = set_shift[s][1] = 0;
		if (reset_due || !corner_known[s] || !last_corner_known[s])
			continue;
		const float dx = corner[s][0] - last_corner[s][0], dz = corner[s][1] - last_corner[s][1];
		if (dx * dx + dz * dz < MOTION_JUMP * MOTION_JUMP)
			set_shift[s][0] = dx, set_shift[s][1] = dz;
	}
	if (reset_due)
		++table_generation[last_table];  // (nothing to find)
	++table_generation[1 - last_table];  // this present's table starts empty
}

static int index_of(const float *instance)
{
	const ptrdiff_t i = (instance - instances) / 24;
	return i >= 0 && i < MAX_INSTANCES ? (int)i : -1;
}

static void mark(int i, Uint8 kind)
{
	entry_stamp[i] = stamp;
	entry_kind[i] = kind;
}

void motion_key(const float *instance, Uint32 site, Uint32 id)
{
	const int i = index_of(instance);
	if (i < 0)
		return;
	mark(i, KIND_KEY);
	entry_key[i] = ((Uint64)site << 32 | id) + 1;
}

void motion_key_point(const float *instance, Uint32 site, Uint32 id, const float point[3])
{
	const int i = index_of(instance);
	if (i < 0)
		return;
	mark(i, KIND_POINT);
	entry_key[i] = ((Uint64)site << 32 | id) + 1;
	memcpy(entry_value[i], point, sizeof(entry_value[i]));
}

void motion_direct(const float *instance, const float motion[3])
{
	const int i = index_of(instance);
	if (i < 0)
		return;
	mark(i, KIND_DIRECT);
	memcpy(entry_value[i], motion, sizeof(entry_value[i]));
}

// The translation of the game transform moved back by (dx, dy, dz), under the last present's alignment.
static void was_aligned(const Mat4 *transform, float dx, float dy, float dz, float out[3])
{
	const float x = transform->m[12] - dx, height = transform->m[13] - dy, z = transform->m[14] - dz;
	const float k = last_align.on ? (last_align.cy - height) / (last_align.cy - last_align.reference) : 1.0f;
	out[0] = last_align.cx + (x - last_align.cx) * k;
	out[1] = height;
	out[2] = last_align.cz + (z - last_align.cz) * k;
}

void motion_shift_from(const float *instance, const float now[3], const Mat4 *transform, float dx, float dy, float dz)
{
	if (reset_due)
		return;
	float was[3];
	was_aligned(transform, dx, dy, dz, was);
	const float motion[3] = { now[0] - was[0], now[1] - was[1], now[2] - was[2] };
	motion_direct(instance, motion);
}

void motion_shift(const float *instance, const Mat4 *transform, float dx, float dy, float dz)
{
	motion_shift_from(instance, &instance[12], transform, dx, dy, dz);
}

void motion_shift_set(const float *instance, const Mat4 *transform, int set)
{
	if (set >= 0 && set <= B3D_SETS)
		motion_shift(instance, transform, set_shift[set][0], 0, set_shift[set][1]);
}

void motion_shift_world(const float *instance, float dx, float dy, float dz)
{
	const float motion[3] = { dx, dy, dz };
	if (!reset_due)
		motion_direct(instance, motion);
}

void motion_set_shift(int set, float *dx, float *dz)
{
	*dx = set >= 0 && set <= B3D_SETS ? set_shift[set][0] : 0;
	*dz = set >= 0 && set <= B3D_SETS ? set_shift[set][1] : 0;
}

const float *motion_finish(int instance_count)
{
	static int log = -1;
	if (log < 0)
		log = SDL_getenv("TYR3D_MOTION_LOG") != NULL;
	int moving = 0, keyed = 0, found = 0;
	for (int i = 0; i < instance_count; ++i)
	{
		float *m = &motions[i * 4];
		m[0] = m[1] = m[2] = m[3] = 0;
		if (entry_stamp[i] != stamp)
			continue;
		switch (entry_kind[i])
		{
		case KIND_KEY:
		case KIND_POINT:
		{
			const float *p = entry_kind[i] == KIND_KEY ? &instances[i * 24 + 12] : entry_value[i];
			store(entry_key[i], p);
			++keyed;
			const float *was = reset_due ? NULL : find_last(entry_key[i]);
			if (was == NULL)
				break;
			++found;
			const float d[3] = { p[0] - was[0], p[1] - was[1], p[2] - was[2] };
			if (d[0] * d[0] + d[1] * d[1] + d[2] * d[2] < MOTION_JUMP * MOTION_JUMP)
				memcpy(m, d, sizeof(d));
			break;
		}
		case KIND_DIRECT:
			memcpy(m, entry_value[i], 3 * sizeof(float));
			break;
		}
		moving += m[0] != 0 || m[1] != 0 || m[2] != 0;
	}
	last_table = 1 - last_table;
	last_align = align;
	have_last = true;
	last_posts = scene_post_count;  // (called after the present's scene_post)
	if (log && l3d_frame_number % 35 == 0 && ahead == 0)
		printf("motion: %d instances, %d moving, %d keyed (%d seen before)%s; ground shift %.2f %.2f, ticks %.2f\n",
		       instance_count, moving, keyed, found, reset_due ? ", reset" : "", set_shift[1][0], set_shift[1][1], motion_ticks);
	return motions;
}
