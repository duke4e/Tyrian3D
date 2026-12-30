/*
 * Tyrian3D: particle effects for the 3D view. See particles3d.h.
 */
#include "particles3d.h"
#include "settings3d.h"
#include "joystick.h"
#include "layer3d.h"
#include "player.h"

#include <math.h>
#include <string.h>

P3DParticle p3d_particles[P3D_MAX_PARTICLES];
int p3d_particle_count = 0;

// The particles' own random numbers (xorshift32), apart from the game's.
static Uint32 random_state = 0x9e3779b9u;

static float random_unit(void)
{
	random_state ^= random_state << 13;
	random_state ^= random_state >> 17;
	random_state ^= random_state << 5;
	return (random_state >> 8) / 16777216.0f;
}

static float random_range(float low, float high)
{
	return low + (high - low) * random_unit();
}

// How many frames later than now what is spawned appears (a large explosion's quarters, p3d_explosion).
static float spawn_delay = 0;

static P3DParticle *spawn(P3DKind kind, float x, float y, float height)
{
	if (p3d_particle_count == P3D_MAX_PARTICLES)
		return NULL;
	P3DParticle *p = &p3d_particles[p3d_particle_count++];
	memset(p, 0, sizeof(*p));
	p->kind = (Uint8)kind;
	p->x = x;
	p->y = y;
	p->height = height;
	p->air = height >= 20;
	p->drag = 1.0f;
	p->age = -spawn_delay;
	return p;
}

static void set_colors(P3DParticle *p, Uint8 r, Uint8 g, Uint8 b, Uint8 a, Uint8 r2, Uint8 g2, Uint8 b2, Uint8 a2)
{
	const Uint8 start[4] = { r, g, b, a }, end[4] = { r2, g2, b2, a2 };
	memcpy(p->color, start, 4);
	memcpy(p->end_color, end, 4);
}

// How much of a new flash's or ring's light is left beside the others burning where it is (they are drawn additively: a
// chain of blasts burned the whole place white).
static float beside_others(P3DKind kind, float x, float y, float size)
{
	float burning = 0;
	for (int i = 0; i < p3d_particle_count; ++i)
	{
		const P3DParticle *o = &p3d_particles[i];
		if (o->kind == kind && (kind != P3D_GLOW || o->flash) &&
		    fabsf(o->x - x) < (o->size + size) / 2 && fabsf(o->y - y) < (o->size + size) / 2)
			burning += SDL_min(1.0f, o->size / size) * (1 - SDL_clamp(o->age / o->life, 0.0f, 1.0f));
	}
	return 1 / (1 + burning);
}

// A bright flash that swells and fades.
static void flash(float x, float y, float height, float size, float life)
{
	const float left = beside_others(P3D_GLOW, x, y, size);
	P3DParticle *p = spawn(P3D_GLOW, x, y, height);
	if (p == NULL)
		return;
	p->flash = true;
	p->size = size;
	p->grow = size * 0.05f;
	p->life = life;
	set_colors(p, 255, 210, 120, (Uint8)(220 * left), 255, 90, 10, 0);
}

// Sparks thrown out in every direction, slowing down, cooling from yellow to red. They start up to `scatter` along their
// way, so they aren't the rays of a star in their first frames; (lean_x, lean_y): what each goes besides.
static void sparks(float x, float y, float height, int count, float speed, float scatter, float lean_x, float lean_y)
{
	for (int i = 0; i < count; ++i)
	{
		P3DParticle *p = spawn(P3D_GLOW, x, y, height);
		if (p == NULL)
			return;
		const float angle = random_range(0, 2 * (float)M_PI), s = random_range(0.4f, 1.0f) * speed;
		const float start = random_range(0, scatter);
		p->x += cosf(angle) * start;
		p->y += sinf(angle) * start;
		p->vx = cosf(angle) * s + lean_x;
		p->vy = sinf(angle) * s + lean_y;
		p->vheight = random_range(-0.3f, 1.0f) * s;
		p->gravity = 0.06f;
		p->drag = 0.9f;
		p->size = random_range(1.6f, 3.0f);
		p->life = random_range(8, 16);
		set_colors(p, 255, 240, 150, 255, 230, 60, 0, 0);
	}
}

// A wisp of white smoke that drifts up and thins out soon: the game's smoke behind missiles, many in a row.
static void wisp(float x, float y, float height)
{
	for (int i = 0; i < 2; ++i)
	{
		P3DParticle *p = spawn(P3D_SMOKE, x + random_range(-1.5f, 1.5f), y + random_range(-1.5f, 1.5f), height);
		if (p == NULL)
			return;
		p->vx = random_range(-0.1f, 0.1f);
		p->vy = random_range(-0.15f, 0.05f);
		p->vheight = random_range(0.15f, 0.3f);
		p->drag = 0.97f;
		p->size = random_range(5.0f, 7.0f);
		p->grow = 0.22f;
		p->age = -random_range(0, 2);
		p->life = random_range(18, 28);
		set_colors(p, 215, 215, 215, 84, 120, 120, 120, 0);
	}
}

// Dark chunks thrown up from the ground that tumble and fall back, and lie there a moment.
static void debris(float x, float y, float height, int count)
{
	for (int i = 0; i < count; ++i)
	{
		P3DParticle *p = spawn(P3D_DEBRIS, x, y, height);
		if (p == NULL)
			return;
		const float angle = random_range(0, 2 * (float)M_PI), s = random_range(0.3f, 1.3f);
		p->vx = cosf(angle) * s;
		p->vy = sinf(angle) * s;
		p->vheight = random_range(1.5f, 3.5f);
		p->gravity = 0.22f;
		p->drag = 0.97f;
		p->size = random_range(1.4f, 2.8f);  // (2-3.6: brown cubes all round a large explosion)
		p->life = random_range(40, 60);
		p->turn = random_range(0, 2 * (float)M_PI);
		p->spin = random_range(-0.35f, 0.35f);
		const Uint8 shade = (Uint8)random_range(46, 78);
		set_colors(p, shade, (Uint8)(shade * 0.82f), (Uint8)(shade * 0.66f), 255, shade, (Uint8)(shade * 0.82f), (Uint8)(shade * 0.66f), 255);
	}
}

// The burnt mark a ground explosion leaves, which stays a few seconds and fades.
static void scorch(float x, float y, float size)
{
	P3DParticle *p = spawn(P3D_SCORCH, x + random_range(-2, 2), y + random_range(-2, 2), 0);
	if (p == NULL)
		return;
	p->size = size * random_range(0.85f, 1.15f);
	p->age -= 4;  // (under the fireball, once it has burst)
	p->life = random_range(220, 280);
	set_colors(p, 14, 10, 7, 255, 14, 10, 7, 0);
}

// Shards of a craft blown apart in the air: bits of grey plating that tumble down to the ground.
static void shards(float x, float y, float height, int count)
{
	for (int i = 0; i < count; ++i)
	{
		P3DParticle *p = spawn(P3D_DEBRIS, x, y, height);
		if (p == NULL)
			return;
		const float angle = random_range(0, 2 * (float)M_PI), s = random_range(0.4f, 1.6f);
		p->vx = cosf(angle) * s;
		p->vy = sinf(angle) * s;
		p->vheight = random_range(-0.5f, 1.5f);
		p->gravity = 0.1f;
		p->drag = 0.96f;
		p->size = random_range(1.5f, 2.9f);
		p->life = random_range(50, 75);
		p->turn = random_range(0, 2 * (float)M_PI);
		p->spin = random_range(-0.45f, 0.45f);
		const Uint8 shade = (Uint8)random_range(90, 140);
		set_colors(p, shade, shade, (Uint8)(shade * 1.05f), 255, shade, shade, (Uint8)(shade * 1.05f), 255);
	}
}

P3DLight p3d_lights[P3D_MAX_LIGHTS];
int p3d_light_count = 0;
P3DPlume p3d_plumes[P3D_MAX_PLUMES];
int p3d_plume_count = 0;
#define PLUME_RADIUS 50.0f  // the lights of large explosions (56, 60; hits' 30) leave plumes
#define PLUME_LIFE 80.0f    // frames

// A flash's light; flashes close together in the same frame (the quarters of a large explosion)
// make one brighter, larger light.
static void light(float x, float y, float height, float radius, float energy, float life)
{
	for (int i = 0; i < p3d_light_count; ++i)
	{
		P3DLight *l = &p3d_lights[i];
		if (l->age == 0 && fabsf(l->x - x) < 16 && fabsf(l->y - y) < 16)
		{
			l->x = (l->x + x) / 2;
			l->y = (l->y + y) / 2;
			l->radius = SDL_min(l->radius * 1.15f, 64.0f);
			l->energy = SDL_min(l->energy + energy * 0.35f, 9.0f);
			l->life = SDL_max(l->life, life);
			return;
		}
	}
	if (p3d_light_count == P3D_MAX_LIGHTS)
		return;
	P3DLight *l = &p3d_lights[p3d_light_count++];
	*l = (P3DLight){ x, y, height, radius, energy, 0, life, { 255, 150, 60 }, height >= 20 };
}

float p3d_light_energy(const P3DLight *l, float ahead)
{
	const float t = (l->age + ahead) / l->life;
	return t >= 1 ? 0 : l->energy * (1 - t) * (1 - 0.5f * t);
}

// Billowing fire: noisy puffs that swell, rise a little and cool from white-hot to dark red. A large explosion's fire
// stays within about 1.5 times its sprites (24 x 28), its shock ring within 2: both were 2 to 3 times as wide and lay
// over the enemies beside it (the critic of both views, 2026-12-23).
static void fireball(float x, float y, float height, int count, float size, float life, float spread)
{
	for (int i = 0; i < count; ++i)
	{
		P3DParticle *p = spawn(P3D_FIRE, x + random_range(-spread, spread), y + random_range(-spread, spread), height);
		if (p == NULL)
			return;
		const float angle = random_range(0, 2 * (float)M_PI), s = random_range(0.1f, 0.5f) * size / 10;
		p->vx = cosf(angle) * s;
		p->vy = sinf(angle) * s;
		p->vheight = random_range(0.15f, 0.5f);
		p->drag = 0.92f;
		p->size = size * random_range(0.55f, 0.9f);
		p->grow = size * random_range(0.015f, 0.035f);
		p->age -= random_range(0, 3);
		p->life = life * random_range(0.75f, 1.2f);
		// A fireball has a body and a heart: the last puff, drawn over the others, thin, at the middle, pale yellow
		// and soon gone; the puffs before it darker the earlier they are, burning out to a dark red. (All of one
		// orange, a big blast was a flat orange cloud with no middle: the critics on six episodes, 2026-12-19.)
		const bool heart = count > 1 && i == count - 1;
		if (heart)
		{
			p->x = x + random_range(-spread, spread) * 0.3f;
			p->y = y + random_range(-spread, spread) * 0.3f;
			p->vx *= 0.3f;
			p->vy *= 0.3f;
			p->size = size * 0.85f;
			p->grow = size * 0.03f;
			p->life = life * 0.6f;
		}
		p->height = SDL_max(p->height, p->size * 0.5f);  // a puff facing the camera, not cut by the ground
		const float heat = heart ? 1.0f : count > 1 ? 0.5f + 0.35f * i / (count - 1) + random_range(-0.05f, 0.05f) : 0.85f;
		if (heart)
			set_colors(p, 255, 222, 120, 110, 255, 150, 40, 0);
		else
			set_colors(p, 255, (Uint8)(190 * heat), (Uint8)(90 * heat), 170, (Uint8)(60 + 80 * heat), 18, 4, 0);
	}
}

// Embers: small glowing bits thrown up that fall back, cooling.
static void embers(float x, float y, float height, int count, float speed)
{
	for (int i = 0; i < count; ++i)
	{
		P3DParticle *p = spawn(P3D_GLOW, x, y, height);
		if (p == NULL)
			return;
		const float angle = random_range(0, 2 * (float)M_PI), s = random_range(0.3f, 1.0f) * speed;
		p->vx = cosf(angle) * s;
		p->vy = sinf(angle) * s;
		p->vheight = random_range(0.8f, 2.2f);
		p->gravity = 0.12f;
		p->drag = 0.96f;
		p->size = random_range(1.0f, 1.8f);
		p->life = random_range(20, 36);
		set_colors(p, 255, 200, 90, 255, 200, 40, 0, 0);
	}
}

// What a big blast drives before it, out to `reach`: on the ground its dust, rolling out low; in the air sparks, longer
// and faster than the others. (Until 2026-12-30 a glowing ring: a drawn circle, over every big blast, that stood for a
// shock wave and hid what flew there. A ring is left where it shows how far a thing reaches: the Nova's, the fields'.)
static void blast_front(float x, float y, float height, float reach, bool ground)
{
	const int count = ground ? 9 : 10;
	const float turn = random_range(0, 2 * (float)M_PI);
	for (int i = 0; i < count; ++i)
	{
		const float angle = turn + (i + random_range(-0.3f, 0.3f)) * 2 * (float)M_PI / count;
		P3DParticle *p = spawn(ground ? P3D_SMOKE : P3D_GLOW, x + cosf(angle) * reach * 0.2f, y + sinf(angle) * reach * 0.2f, height);
		if (p == NULL)
			return;
		p->drag = 0.86f;  // (it goes 1 / (1 - drag) of its first step in all)
		const float s = reach * 0.8f * (1 - p->drag) * random_range(0.7f, 1.1f);
		p->vx = cosf(angle) * s;
		p->vy = sinf(angle) * s;
		if (ground)
		{
			p->vheight = random_range(0.02f, 0.08f);
			p->size = reach * random_range(0.22f, 0.34f);
			p->grow = reach * 0.014f;
			p->life = random_range(16, 24);
			p->height = SDL_max(p->height, p->size * 0.4f);
			const Uint8 grey = (Uint8)random_range(120, 150);
			set_colors(p, grey, (Uint8)(grey * 0.92f), (Uint8)(grey * 0.8f), 80, grey, (Uint8)(grey * 0.94f), (Uint8)(grey * 0.86f), 0);
		}
		else
		{
			p->vheight = random_range(-0.4f, 0.4f);
			p->size = random_range(1.6f, 2.4f);
			p->life = random_range(9, 14);
			set_colors(p, 255, 225, 160, 255, 255, 90, 20, 0);
		}
	}
}

void p3d_smoulder(float x, float y, float height, float scale, float strength)
{
	if (strength <= 0 || random_range(0, 1) > 0.2f + 0.45f * strength)
		return;
	const float spread = 3.0f * scale;
	P3DParticle *p = spawn(P3D_SMOKE, x + random_range(-spread, spread), y + random_range(-spread, spread), height);
	if (p != NULL)
	{
		p->vx = random_range(-0.06f, 0.06f);
		p->vy = random_range(-0.1f, 0.02f);
		p->vheight = random_range(0.25f, 0.45f);
		p->drag = 0.985f;
		p->size = random_range(3.5f, 5.0f) * scale;
		p->grow = 0.14f * scale;
		p->life = random_range(36, 54);
		const Uint8 grey = (Uint8)random_range(70, 100);
		set_colors(p, grey, grey, grey, (Uint8)(130 + 90 * strength), (Uint8)(grey + 30), (Uint8)(grey + 30),
		           (Uint8)(grey + 30), 0);
	}
	if (random_range(0, 1) < 0.25f * strength)
	{
		P3DParticle *e = spawn(P3D_GLOW, x + random_range(-spread, spread), y + random_range(-spread, spread), height);
		if (e == NULL)
			return;
		e->vx = random_range(-0.15f, 0.15f);
		e->vy = random_range(-0.15f, 0.15f);
		e->vheight = random_range(0.4f, 0.8f);
		e->drag = 0.96f;
		e->size = random_range(1.4f, 2.2f);
		e->life = random_range(14, 24);
		set_colors(e, 255, 170, 60, 255, 200, 50, 10, 0);
	}
}

void p3d_pickup(float x, float y, float height)
{
	// Pale gold, unlike the explosions' fire: a glint and its sparks.
	P3DParticle *glow = spawn(P3D_GLOW, x, y, height);
	if (glow != NULL)
	{
		glow->screen = true;
		glow->size = 14;
		glow->grow = -0.9f;
		glow->life = 8;
		set_colors(glow, 255, 245, 210, 170, 255, 210, 120, 0);
	}
	for (int i = 0; i < 10; ++i)
	{
		P3DParticle *p = spawn(P3D_GLOW, x, y, height);
		if (p == NULL)
			return;
		p->screen = true;
		const float angle = (i + random_range(0, 0.6f)) * 2 * (float)M_PI / 10, s = random_range(1.4f, 2.2f);
		p->vx = cosf(angle) * s;
		p->vy = sinf(angle) * s;
		p->vheight = random_range(0.0f, 0.8f);
		p->drag = 0.86f;
		p->size = random_range(1.6f, 2.4f);
		p->life = random_range(12, 18);
		set_colors(p, 255, 250, 220, 255, 255, 200, 90, 0);
	}
}

void p3d_nova(float x, float y, float height, float reach, int life)
{
	// White-violet, a shock rather than fire.
	P3DParticle *ring = spawn(P3D_RING, x, y, height);  // (how far it reaches by now)
	if (ring == NULL)
		return;
	ring->screen = true;
	ring->size = 8;
	ring->grow = (2 * reach - 8) / life;
	ring->life = (float)life;
	set_colors(ring, 255, 245, 255, 255, 170, 110, 255, 0);
	P3DParticle *flash = spawn(P3D_GLOW, x, y, height);
	if (flash != NULL)
	{
		flash->screen = true;
		flash->size = 40;
		flash->grow = -2.5f;
		flash->life = 14;
		set_colors(flash, 255, 250, 255, 255, 190, 140, 255, 0);
	}
	for (int i = 0; i < 28; ++i)
	{
		P3DParticle *p = spawn(P3D_GLOW, x, y, height);
		if (p == NULL)
			return;
		p->screen = true;
		const float angle = (i + random_range(0, 0.8f)) * 2 * (float)M_PI / 28, s = reach / life * random_range(0.8f, 1.1f);
		p->vx = cosf(angle) * s;
		p->vy = sinf(angle) * s;
		p->vheight = random_range(0.0f, 1.0f);
		p->size = random_range(2.0f, 3.2f);
		p->life = (float)life * random_range(0.8f, 1.0f);
		set_colors(p, 255, 240, 255, 255, 160, 120, 255, 0);
	}
	p3d_add_shake(0.35f);
}

void p3d_frost_blast(float x, float y, float height, float reach)
{
	P3DParticle *flash = spawn(P3D_GLOW, x, y, height);
	if (flash != NULL)
	{
		flash->size = reach * 1.5f;
		flash->grow = -reach * 0.1f;
		flash->life = 9;
		set_colors(flash, 220, 250, 255, 190, 70, 160, 210, 0);
	}
	// (a cold cloud, puffs rolling out to its edge, and splinters flying past it)
	for (int i = 0; i < 16; ++i)
	{
		const bool puff = i < 7;
		P3DParticle *p = spawn(puff ? P3D_SMOKE : P3D_GLOW, x, y, height);
		if (p == NULL)
			return;
		const float angle = random_range(0, 2 * (float)M_PI);
		const float s = reach * (puff ? random_range(0.03f, 0.11f) : random_range(0.10f, 0.17f));
		p->vx = cosf(angle) * s;
		p->vy = sinf(angle) * s;
		p->vheight = random_range(0.0f, 0.6f);
		p->drag = 0.88f;
		p->size = puff ? reach * random_range(0.55f, 0.85f) : random_range(1.6f, 2.6f);
		p->grow = puff ? 0.7f : 0.0f;
		p->life = puff ? random_range(12, 19) : random_range(12, 20);
		if (puff)
			set_colors(p, 190, 235, 245, 150, 60, 120, 150, 0);
		else
			set_colors(p, 230, 250, 255, 255, 90, 180, 230, 0);
	}
}

void p3d_field(float x, float y, float height, P3DField field, float reach, bool pulse)
{
	// Cold blue-white light, unlike the explosions' fire.
	if (pulse && (field == P3D_FIELD_REPULSE || field == P3D_FIELD_ATTRACT))
	{
		// (One faint ring a pulse: two bright ones every 14 frames, from several fields, covered the screen in
		// overlapping blue rings, 1:19, 3:6. Nor as wide as its whole reach, 180 pixels: BONUS's globes, 2026-12-23.)
		const float wide = SDL_min(2 * reach, 110.0f);
		for (int k = 0; k < 1; ++k)
		{
			P3DParticle *p = spawn(P3D_RING, x, y, height);
			if (p == NULL)
				return;
			const float life = 20;
			if (field == P3D_FIELD_REPULSE)
			{
				p->size = 8;
				p->grow = (wide - 8) / life;
			}
			else
			{
				p->size = wide;
				p->grow = -(wide - 8) / life;
			}
			p->age = -6.0f * k;
			p->life = life;
			set_colors(p, 150, 220, 255, 55, 40, 90, 255, 0);
		}
	}
	const int count = pulse ? 10 : 2;
	for (int i = 0; i < count; ++i)
	{
		const float angle = random_range(0, 2 * (float)M_PI);
		float px = x, py = y, vx, vy;
		switch (field)
		{
		case P3D_FIELD_REPULSE:
			vx = cosf(angle) * random_range(2.5f, 4.0f);
			vy = sinf(angle) * random_range(2.5f, 4.0f);
			break;
		case P3D_FIELD_ATTRACT:
		{
			// From the edge of its reach, inwards.
			const float r = reach * random_range(0.6f, 1.0f), s = random_range(2.5f, 4.0f);
			px += cosf(angle) * r;
			py += sinf(angle) * r;
			vx = -cosf(angle) * s;
			vy = -sinf(angle) * s;
			break;
		}
		default:
		{
			const float side = field == P3D_FIELD_RIGHT ? 1.0f : -1.0f;
			px += random_range(-6, 6);
			py += random_range(-reach, reach);
			vx = side * random_range(3.0f, 5.0f);
			vy = random_range(-0.2f, 0.2f);
			break;
		}
		}
		P3DParticle *p = spawn(P3D_GLOW, px, py, height);
		if (p == NULL)
			return;
		p->vx = vx;
		p->vy = vy;
		p->drag = 0.97f;
		p->size = random_range(1.4f, 2.4f);
		p->life = field == P3D_FIELD_ATTRACT ? reach * 0.8f / 3.2f : random_range(12, 18);
		set_colors(p, 180, 230, 255, 230, 60, 120, 255, 0);
	}
}

// A plume of dark smoke rising after the fire.
static void plume(float x, float y, float height, int count, float size, Uint8 grey)
{
	for (int i = 0; i < count; ++i)
	{
		P3DParticle *p = spawn(P3D_SMOKE, x + random_range(-4, 4), y + random_range(-4, 4), height);
		if (p == NULL)
			return;
		p->vx = random_range(-0.1f, 0.1f);
		p->vy = random_range(-0.15f, 0.05f);
		p->vheight = random_range(0.35f, 0.7f);
		p->drag = 0.985f;
		p->size = size * random_range(0.5f, 0.8f);
		p->grow = size * 0.024f;
		p->age -= random_range(4, 12);  // after the fire
		p->life = random_range(30, 46);  // (longer and thicker it hid the enemies that stood in it: DELI CORE's tanks)
		p->height = SDL_max(p->height, p->size * 0.5f);
		set_colors(p, grey, grey, grey, 90, grey / 2, grey / 2, grey / 2, 0);
	}
}

void p3d_trail(float x, float y, float dx, float dy, float height, P3DTrail kind, float span)
{
	const float speed = sqrtf(dx * dx + dy * dy);
	if (speed < 0.5f)
		return;
	if (kind == P3D_TRAIL_VAPOUR)
	{
		// From the wingtips, a little behind them, lingering and spreading; the engine glowing between. Puffs
		// every pixel along the way it came this frame, so the trails are lines, not beads. (Every pixel and a
		// half, of 1.7-2.2, they were rows of dots with gaps, "dotted guide lines": the critics on SAVARA V and
		// SAVARA II, 2026-12-19. A puff's pale middle is half its size.)
		const float ux = dx / speed, uy = dy / speed;
		const int steps = SDL_min(10, (int)ceilf(speed / 1.0f));
		for (int k = 0; k < steps; ++k)
		{
			const float back = 3.0f + speed * k / steps;
			for (int side = -1; side <= 1; side += 2)
			{
				P3DParticle *p = spawn(P3D_SMOKE, x - ux * back - uy * span / 2 * side, y - uy * back + ux * span / 2 * side, height);
				if (p == NULL)
					return;
				p->vx = random_range(-0.03f, 0.03f);
				p->vy = random_range(-0.03f, 0.03f);
				p->drag = 0.9f;
				// (Thin and short: 2.6-3.2 growing 0.1 for 18-24 frames made two thick white worms behind every jet.)
				p->size = random_range(2.3f, 2.6f);
				p->grow = 0.05f;
				p->life = random_range(10, 13) - k * 0.3f;
				set_colors(p, 235, 240, 245, 26, 235, 240, 245, 0);
			}
		}
		P3DParticle *glow = spawn(P3D_GLOW, x - ux * 6.0f, y - uy * 6.0f, height);
		if (glow != NULL)
		{
			glow->size = random_range(4.0f, 5.5f);
			glow->life = 2;
			set_colors(glow, 255, 170, 80, 200, 255, 110, 40, 0);
		}
		return;
	}
	// Behind its motor, a little off its line, drifting slowly as it thins out: puffs every two pixels along the way
	// it came this frame, thin and soon gone, so the trail is a wisp, not a row of thick beads that crosses the
	// screen (one puff a frame of 2.2-3 growing 0.22 for 16-24 frames: grey worms over every space level's shots).
	const float bx = x - dx / speed * 5.0f, by = y - dy / speed * 5.0f;
	const int steps = SDL_clamp((int)ceilf(speed / 2.0f), 1, 4);
	for (int k = 0; k < steps; ++k)
	{
		const float back = speed * k / steps;
		P3DParticle *p = spawn(P3D_SMOKE, bx - dx / speed * back + random_range(-0.4f, 0.4f),
		                       by - dy / speed * back + random_range(-0.4f, 0.4f), height);
		if (p == NULL)
			break;
		p->vx = -dx * 0.03f + random_range(-0.06f, 0.06f);
		p->vy = -dy * 0.03f + random_range(-0.06f, 0.06f);
		p->vheight = random_range(0.0f, 0.05f);
		p->drag = 0.94f;
		p->size = random_range(1.6f, 2.2f);
		p->grow = 0.14f;
		p->life = random_range(11, 16) - k * 0.4f;
		const Uint8 grey = (Uint8)random_range(150, 190);
		set_colors(p, grey, grey, grey, 60, grey, grey, grey, 0);
	}
	P3DParticle *spark = spawn(P3D_GLOW, bx + dx / speed * 1.5f, by + dy / speed * 1.5f, height);
	if (spark != NULL)
	{
		spark->size = random_range(3.5f, 5.0f);
		spark->life = 2;
		set_colors(spark, 255, 190, 90, 255, 255, 110, 30, 0);
	}
}

void p3d_ship_destroyed(float x, float y, float height)
{
	// (The game's own explosions burst round it for a second: its fire and light.)
	p3d_add_shake(1.0f);
	blast_front(x, y, height, 65, false);
	sparks(x, y, height, 20, 4.0f, 5, 0, 0);
	// Pieces of the hull: bronze plates and dark machinery, flung out, tumbling down to the ground.
	for (int i = 0; i < 16; ++i)
	{
		P3DParticle *d = spawn(P3D_DEBRIS, x, y, height);
		if (d == NULL)
			return;
		const float angle = random_range(0, 2 * (float)M_PI), s = random_range(2.0f, 4.0f);
		d->vx = cosf(angle) * s;
		d->vy = sinf(angle) * s;
		d->vheight = random_range(-0.2f, 1.6f);
		d->gravity = 0.1f;
		d->drag = 0.975f;
		d->size = random_range(3.0f, 5.5f);
		d->life = random_range(70, 100);
		d->turn = random_range(0, 2 * (float)M_PI);
		d->spin = random_range(-0.5f, 0.5f);
		if (i % 3 == 0)
		{
			const Uint8 shade = (Uint8)random_range(40, 60);
			set_colors(d, shade, shade, (Uint8)(shade + 4), 255, shade, shade, (Uint8)(shade + 4), 255);
		}
		else
		{
			const Uint8 shade = (Uint8)random_range(150, 200);
			set_colors(d, shade, (Uint8)(shade * 0.78f), (Uint8)(shade * 0.5f), 255, shade, (Uint8)(shade * 0.78f),
			           (Uint8)(shade * 0.5f), 255);
		}
	}
}

// A big explosion shakes the view the more the nearer it is to the ship (none beyond 110 pixels).
static void shake_near(float x, float y)
{
	const float dx = x - (player[0].x + 7), dy = y - (player[0].y + 7);
	const float d = sqrtf(dx * dx + dy * dy);
	if (d < 110)
		p3d_add_shake(0.45f * (1 - d / 110));
}

// Whether another large explosion went off in this frame close by: a big enemy, whose parts go together.
static bool large_beside(float x, float y)
{
	for (int i = 0; i < p3d_light_count; ++i)
		if (p3d_lights[i].age == 0 && p3d_lights[i].radius >= PLUME_RADIUS &&
		    fabsf(p3d_lights[i].x - x) < 48 && fabsf(p3d_lights[i].y - y) < 48)
			return true;
	return false;
}

#define QUARTER_SCATTER 9.0f

static bool explosion_effects(int x, int y, int type, float delay)
{
	// The explosion sprite's centre (they are 12x14).
	const float cx = x + 6.0f, cy = y + 7.0f;
	const float air = 30.0f + (l3d_enemies_over ? L3D_OVER_PLAYER : 0.0f);
	// A large explosion is four of the game's, and a big enemy's several of those, all in one frame and in rows: drawn
	// so it was a grid of equal stars, then of equal puffs. So a quarter burns a little beside its place, those beside
	// the last some frames after it, its sparks go away from the middle of the four, and of several explosions side by
	// side only the first starts at once (p3d_explosion's delay; their lights all do).
	const bool ground = type >= 2 && type <= 5, large = ground || (type >= 7 && type <= 10);
	const int quarter = ground ? type - 2 : type - 7;  // (left above, left below, right above, right below)
	const float side_x = quarter < 2 ? -1.0f : 1.0f, side_y = quarter % 2 == 0 ? -1.0f : 1.0f;
	const float px = cx + (large ? random_range(-3, 3) : 0), py = cy + (large ? random_range(-3, 3) : 0);
	const float out_x = side_x * 0.7f, out_y = side_y * 0.7f;
	spawn_delay = delay + (large && quarter < 3 ? random_range(0, 3) : 0);
	switch (type)
	{
	case 0: case 1: case 11: case 12: case 13:  // hits
		flash(cx, cy, air, 10, 5);
		fireball(cx, cy, air, 3, 8, 14, 2);
		sparks(cx, cy, air, 6, 2.4f, 2, 0, 0);
		light(cx, cy, 24, 30, 2.5f, 6);
		return true;
	case 2: case 3: case 4: case 5:  // a quarter of a large explosion on the ground
		// (One flash at the middle of the four: a flash each burned into a white rounded square.)
		if (type == 5)
			flash(cx - 6, cy - 7, 10, 34, 8);
		fireball(px, py, 8, 6, 18, 28, 4);
		sparks(px, py, 8, 6, 2.6f, QUARTER_SCATTER, out_x, out_y);
		embers(px, py, 6, 5, 1.5f);
		debris(px, py, 6, 5);
		plume(px, py, 8, 2, 16, 40);
		if (type == 5)  // once, at the middle of the four
		{
			shake_near(cx - 6, cy - 7);
			blast_front(cx - 6, cy - 7, 2, 34, true);
			scorch(cx - 6, cy - 7, 36);
		}
		light(cx, cy, 12, 56, 5.5f, 12);
		return true;
	case 6:  // white smoke (the game's missiles leave it every few frames: a wisp each, or they drew thick grey worms)
		wisp(cx, cy, air);
		return true;
	case 7: case 8: case 9: case 10:  // a quarter of a large explosion in the air
		if (type == 10)
			flash(cx - 6, cy - 7, air, 34, 8);
		fireball(px, py, air, 6, 17, 24, 4);
		sparks(px, py, air, 9, 2.9f, QUARTER_SCATTER, out_x, out_y);
		embers(px, py, air, 4, 1.7f);
		plume(px, py, air, 1, 14, 60);
		shards(px, py, air, 2);
		if (type == 10)
		{
			shake_near(cx - 6, cy - 7);
			blast_front(cx - 6, cy - 7, air, 34, false);
		}
		light(cx, cy, 24, 60, 5.5f, 12);
		return true;
	case 14: case 15: case 16: case 17: case 18: case 19: case 20: case 21: case 22:
		// The player's shield: the 3D view shows its own round the ship (l3d_shield_glow), with Effects.
		return settings3d.effects;
	default:  // coin values, weapons' own hits: their sprites
		return false;
	}
}

bool p3d_explosion(int x, int y, int type)
{
	static float delay = 0;  // (the four quarters', from the first one on)
	if (type == 2 || type == 7)
		delay = large_beside(x + 12.0f, y + 14.0f) ? random_range(1, 5) : 0;
	const bool shown = explosion_effects(x, y, type, (type >= 2 && type <= 5) || (type >= 7 && type <= 10) ? delay : 0);
	spawn_delay = 0;
	return shown;
}

float p3d_shake = 0;

void p3d_add_shake(float amount)
{
	// (a gamepad's vibration with it, the Controller page's strength, whether the view shakes or not)
	joystick_rumble(SDL_min(1.0f, amount * 1.6f), (Uint32)(120 + 380 * SDL_min(1.0f, amount)));
	if (settings3d.shake)
		p3d_shake = SDL_min(1.0f, p3d_shake + amount);
}

void p3d_update(int drift)
{
	p3d_shake *= 0.84f;
	if (p3d_shake < 0.01f)
		p3d_shake = 0;
	// (TYR3D_SHAKE=2: as hard as it goes all the time, to see whether anything moves otherwise than the picture)
	static int always = -1;
	if (always < 0)
		always = SDL_getenv("TYR3D_SHAKE") != NULL && SDL_atoi(SDL_getenv("TYR3D_SHAKE")) == 2;
	if (always)
		p3d_shake = 1;

	for (int i = 0; i < p3d_plume_count; )
	{
		P3DPlume *p = &p3d_plumes[i];
		if (++p->age >= p->life)
		{
			*p = p3d_plumes[--p3d_plume_count];
			continue;
		}
		p->y += drift;
		++i;
	}

	for (int i = 0; i < p3d_light_count; )
	{
		P3DLight *l = &p3d_lights[i];
		// A big explosion's light, whole now (its quarters merged into it this frame): its plume.
		if (l->age == 0 && l->radius >= PLUME_RADIUS && p3d_plume_count < P3D_MAX_PLUMES)
		{
			static Uint32 plumes_made = 0;
			p3d_plumes[p3d_plume_count++] = (P3DPlume){ l->x, l->y, l->height, l->radius, 0, PLUME_LIFE,
			                                            ++plumes_made * 2654435761u, l->air };
		}
		if (++l->age >= l->life)
		{
			*l = p3d_lights[--p3d_light_count];
			continue;
		}
		l->y += drift;
		++i;
	}

	for (int i = 0; i < p3d_particle_count; )
	{
		P3DParticle *p = &p3d_particles[i];
		if (++p->age >= p->life)
		{
			*p = p3d_particles[--p3d_particle_count];
			continue;
		}
		if (p->age > 0)
		{
			p->x += p->vx;
			p->y += p->vy + (p->screen ? 0 : drift);
			p->height += p->vheight;
			p->vx *= p->drag;
			p->vy *= p->drag;
			p->vheight = p->vheight * p->drag - p->gravity;
			if (p->height > 0)
				p->turn += p->spin;  // (debris tumbles while it flies)
			if (p->height < 0)  // on the ground
			{
				p->height = 0;
				p->vx = p->vy = p->vheight = 0;
			}
			p->size += p->grow;
		}
		++i;
	}
}

void p3d_clear(void)
{
	p3d_particle_count = 0;
	p3d_light_count = 0;
	p3d_plume_count = 0;
}
