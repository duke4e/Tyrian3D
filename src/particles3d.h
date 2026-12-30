/*
 * Tyrian3D: particle effects for the 3D view (plan M7).
 *
 * The game's explosions keep their sprites; in the 3D view each also throws out particles: a
 * flash, sparks, smoke and debris (chunks thrown up from the ground, shards of craft blown apart in the air)
 * that tumbles and falls back, and on the ground a burnt mark that stays a few seconds. The particles
 * live in game screen coordinates with a height above the ground, drift with the explosions
 * (explodeMove) and are drawn as camera-facing quads by the renderer. They only show; they use
 * their own random numbers, so the game plays exactly the same.
 */
#ifndef PARTICLES3D_H
#define PARTICLES3D_H

#include "opentyr.h"

typedef enum
{
	P3D_SCORCH, // drawn blended (first), lying on the ground: the burnt mark a ground explosion leaves
	P3D_SMOKE,  // drawn blended, billowing
	P3D_GLOW,   // drawn additively: flashes, sparks, embers (soft dots, drawn out along their way as they fly)
	P3D_FIRE,   // drawn blended: billowing fire (noisy puffs)
	P3D_RING,   // drawn additively: how far a Nova or a field reaches
	P3D_DEBRIS, // drawn as lit chunks, tumbling while they fly (render_gpu.c add_debris_batch)
	P3D_KIND_COUNT
} P3DKind;

typedef struct
{
	float x, y, height;      // game screen coordinates; height above the ground
	float vx, vy, vheight;   // per frame
	float size, grow;        // diameter in game pixels, and its change per frame
	float age, life;         // frames
	float gravity, drag;     // height speed lost per frame; fraction of speed kept per frame
	Uint8 color[4];          // at birth (RGBA)
	Uint8 end_color[4];      // at death
	Uint8 kind;              // P3DKind
	bool air;                // born in the air (above l3d_terrain_headroom's room), not on the ground
	float turn, spin;        // P3D_DEBRIS: how far it has tumbled, and how fast while it flies (radians a frame)
	bool flash;              // P3D_GLOW: an explosion's flash, not a spark
	bool screen;             // stays where it is on the screen (round the ship), not scrolling with the ground
} P3DParticle;

#define P3D_MAX_PARTICLES 4096

extern P3DParticle p3d_particles[P3D_MAX_PARTICLES];
extern int p3d_particle_count;

// The light of an explosion's flash, which lights up what is around it for a few frames.
typedef struct
{
	float x, y, height;  // game screen coordinates; height above the ground
	float radius;        // game pixels
	float energy;        // at its brightest
	float age, life;     // frames
	Uint8 color[3];
	bool air;
} P3DLight;

#define P3D_MAX_LIGHTS 64

extern P3DLight p3d_lights[P3D_MAX_LIGHTS];
extern int p3d_light_count;

// A light's brightness `ahead` frames after its current age (0 once it is over).
float p3d_light_energy(const P3DLight *light, float ahead);

// The fire and smoke of a big explosion as one lit volume (the 3D view's, render_gpu_volumes.c): made from its flash's
// light once that is whole (the quarters of a large explosion merged into it), it burns and then smokes on long after.
typedef struct
{
	float x, y, height;  // game screen coordinates; height above the ground
	float radius;        // its light's (game pixels)
	float age, life;     // frames
	Uint32 seed;         // its noise's place
	bool air;
} P3DPlume;

#define P3D_MAX_PLUMES 48

extern P3DPlume p3d_plumes[P3D_MAX_PLUMES];
extern int p3d_plume_count;

// Called by JE_setupExplosion: x, y are the explosion sprite's top left corner, type its
// explosion type (see explosion_data). True if the particles stand for the explosion's sprite
// (explosions, hits, smoke): the 3D view then leaves the sprite out.
bool p3d_explosion(int x, int y, int type);

// A trail behind what flies (x, y its centre, dx, dy how far it moved this frame), at that height above the
// ground; called every frame it flies. Smoke: a missile's puff and its motor's spark; vapour: a jet's two
// thin white contrails from its wingtips (span: their distance apart) and its engine's glow.
typedef enum
{
	P3D_TRAIL_SMOKE,
	P3D_TRAIL_VAPOUR,
} P3DTrail;
void p3d_trail(float x, float y, float dx, float dy, float height, P3DTrail kind, float span);

// An item picked up (x, y where): a ring of light widening round it and glints flying out, at that height.
void p3d_pickup(float x, float y, float height);

// Smoke rising from something damaged (x, y its centre, at that height above the ground; scale its size,
// strength 1 just damaged down to 0): called every frame it shows, a puff now and then, an ember now and then.
void p3d_smoulder(float x, float y, float height, float scale, float strength);

// The player's ship blown apart (x, y its centre, at that height): a shock wave, sparks, and pieces of its hull
// flung out tumbling, falling to the ground (the game's own explosions burst round it, its fire and light).
void p3d_ship_destroyed(float x, float y, float height);

// Tyrian3D's Nova (special stype 19, varz.c): its shock racing out from the ship to `reach` (game pixels) in `life`
// frames, round the ship on the screen: a white-violet ring, a flash at its heart and sparks thrown out with it.
void p3d_nova(float x, float y, float height, float reach, int life);

// The frosty blast of the Banana Blast Rear's and the Banana Bomb's bombs and of the Misc. Option Weapons' third (weapon
// 87, option shape 33): a cold ring, cloud and splinters, reach pixels out.
void p3d_frost_blast(float x, float y, float height, float reach);

// The force fields of enemies that push or pull the ship (their "weapons" 251, 253-255), shown as
// they act: a repulsor's rings and sparks racing out, a magnet's sparks flowing in, a short range
// magnet's sparks streaming sideways. pulse: a ring with it (callers space them out).
typedef enum
{
	P3D_FIELD_REPULSE,
	P3D_FIELD_ATTRACT,
	P3D_FIELD_RIGHT,
	P3D_FIELD_LEFT,
} P3DField;
void p3d_field(float x, float y, float height, P3DField field, float reach, bool pulse);

// How much the view shakes now (0 none, 1 the most): big explosions near the ship, hits, the ship blown apart.
// It only shows (the 3D view's projection moves, nothing else); it dies down by itself.
extern float p3d_shake;
void p3d_add_shake(float amount);

// Advances the particles by one game frame; drift is how far explosions move down the screen in
// it (explodeMove).
void p3d_update(int drift);

// Removes all particles (a new level, the 2D view).
void p3d_clear(void);

#endif /* PARTICLES3D_H */
