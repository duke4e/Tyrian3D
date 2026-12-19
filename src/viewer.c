/*
 * Tyrian3D dev tool: a model viewer (see viewer.h).
 */
#include "viewer.h"

#include "episodes.h"
#include "fonthand.h"
#include "keyboard.h"
#include "layer3d.h"
#include "lvllib.h"
#include "lvlmast.h"
#include "models3d.h"
#include "opentyr.h"
#include "palette.h"
#include "pcxmast.h"
#include "sprite.h"
#include "video.h"
#include "volume3d.h"

#include <SDL3/SDL.h>

#include <stdio.h>
#include <string.h>

#define MAX_ENTRIES 48

typedef struct
{
	Sprite2_array *sheet;
	unsigned int sprite;  // as blit_sprite2x2 (large) or blit_sprite2 takes it
	unsigned int right;   // ships drawn in two halves: the right half (sprite is the left), else 0
	bool large;
	M3DAppearance look;
	int frame_count;      // enemies: their animation (frames[0] is sprite)
	unsigned int frames[20];
	int rule;             // enemies: its sprite rule of models.cfg, and its sheet's letter (for tools/critic.py)
	char letter;
} Entry;

static bool seen_before(const Entry *entries, int count, const Sprite2_array *sheet, unsigned int sprite)
{
	for (int i = 0; i < count; ++i)
		if (entries[i].sheet == sheet && entries[i].sprite == sprite)
			return true;
	return false;
}

// Each player ship sprite once, with the appearance of the first ship using it.
static int ship_entries(Entry *entries)
{
	JE_initEpisode(1);  // loads the ships

	int count = 0;
	for (unsigned int id = 1; id <= SHIP_NUM && count < MAX_ENTRIES; ++id)
	{
		const unsigned int graphic = ships[id].shipgraphic;
		if (graphic == 1)  // the Nort Ship, drawn in two halves
		{
			entries[count++] = (Entry){ &spriteSheet9, 220, 222, true, m3d_ship_appearance(id) };
			continue;
		}
		Sprite2_array *sheet = graphic > 500 ? &spriteSheetT2000 : &spriteSheet9;
		const unsigned int sprite = graphic > 500 ? graphic - 500 : graphic;
		if (!seen_before(entries, count, sheet, sprite))
			entries[count++] = (Entry){ sheet, sprite, 0, true, m3d_ship_appearance(id) };
	}
	// The Dragonwing (the second player's ship), also in two halves.
	if (count < MAX_ENTRIES)
		entries[count++] = (Entry){ &spriteSheet9, 13, 51, true, m3d_ship_appearance(M3D_SHIP_DRAGONWING) };
	return count;
}

// The enemy types models.cfg gives a model of their own ("sprite" lines), each with its
// animation as the first episode using it defines it.
static int enemy_entries(Entry *entries, int limit)
{
	static Sprite2_array sheets[8];
	static char sheet_letters[8];
	int sheet_count = 0;

	int count = 0;
	// TYR3D_VIEWER_FIRST=<n>: from the n-th sprite rule on (0 = the first).
	const int first_rule = SDL_getenv("TYR3D_VIEWER_FIRST") != NULL ? SDL_atoi(SDL_getenv("TYR3D_VIEWER_FIRST")) : 0;
	int r;
	for (r = first_rule; r < m3d_sprite_rule_count() && count < limit; ++r)
	{
		char letter;
		unsigned int first;
		M3DAppearance look;
		m3d_sprite_rule(r, &letter, &first, &look);
		if (look.model < 0)
			continue;

		// The enemy type: its size and frames.
		bool found = false;
		Entry e = { .sprite = first, .look = look, .rule = r, .letter = letter };
		for (int episode = 1; episode <= EPISODE_MAX && !found; ++episode)
		{
			if (!episodeAvail[episode - 1])
				continue;
			JE_initEpisode((JE_byte)episode);
			for (int id = 1; id <= ENEMY_NUM && !found; ++id)
			{
				const int bank = enemyDat[id].shapebank;
				const char bank_letter = bank == 21 ? M3D_SHEET_COINS : bank == 26 ? M3D_SHEET_POWERUPS :
				                         bank >= 1 && bank <= (int)COUNTOF(shapeFile) ? (char)SDL_tolower((unsigned char)shapeFile[bank - 1]) : 0;
				if (bank_letter != letter || enemyDat[id].egraphic[0] != first)
					continue;
				found = true;
				e.large = enemyDat[id].esize == 1;
				e.frame_count = SDL_max(1, SDL_min(enemyDat[id].ani, 20));
				for (int k = 0; k < e.frame_count; ++k)
					e.frames[k] = enemyDat[id].egraphic[k] != 0 ? enemyDat[id].egraphic[k] : first;
			}
		}
		if (!found)
			continue;

		// Its shape file, loaded once (the coins and power-ups sheets are always loaded).
		if (letter == M3D_SHEET_COINS || letter == M3D_SHEET_POWERUPS)
		{
			e.sheet = letter == M3D_SHEET_COINS ? &spriteSheet11 : &spriteSheet10;
			entries[count++] = e;
			continue;
		}
		int s = 0;
		while (s < sheet_count && sheet_letters[s] != letter)
			++s;
		if (s == sheet_count)
		{
			if (sheet_count == (int)COUNTOF(sheets))
				continue;
			JE_loadCompShapes(&sheets[s], letter);
			sheet_letters[s] = letter;
			++sheet_count;
		}
		e.sheet = &sheets[s];
		entries[count++] = e;
	}
	// Where the next page starts (tools/critic.py): the rule after the last looked at, -1 after the last of all.
	printf("viewer: next %d\n", r < m3d_sprite_rule_count() ? r : -1);
	return count;
}

// Each sidekick's first frame once (sidekicks of styles 1 and 2 are drawn 2x2 from the power-ups
// sheet, the others 1x1 from the ships sheet, as player_drawSidekicks does).
static int sidekick_entries(Entry *entries)
{
	JE_initEpisode(1);  // loads the sidekicks

	int count = 0;
	for (unsigned int id = 1; id <= OPTION_NUM && count < MAX_ENTRIES; ++id)
	{
		const JE_OptionType *option = &options[id];
		if (option->option == 0 || option->gr[0] == 0)
			continue;
		const bool large = option->tr == 1 || option->tr == 2;
		Sprite2_array *sheet = large ? &spriteSheet10 : &spriteSheet9;
		if (!seen_before(entries, count, sheet, option->gr[0]))
			entries[count++] = (Entry){ sheet, option->gr[0], 0, large, m3d_sidekick_appearance(id) };
	}
	return count;
}

static float env_float(const char *name, float fallback)
{
	const char *value = SDL_getenv(name);
	return value != NULL ? (float)SDL_atof(value) : fallback;
}

// Fills a screen surface including its overscan rows, which the 3D view shows too.
static void fill_with_overscan(SDL_Surface *surface, Uint8 color)
{
	Uint8 *first = (Uint8 *)surface->pixels - SCREEN_OVERSCAN_MAX * surface->pitch;
	memset(first, color, (size_t)surface->pitch * (surface->h + SCREEN_OVERSCAN_MAX));
}

void dev_model_viewer(const char *what)
{
	Entry entries[MAX_ENTRIES];
	int count = 0;
	bool labelled = false;  // each pair with its rule's number under it
	l3d_no_hud = true;
	if (strcmp(what, "ships") == 0)
		count = ship_entries(entries);
	else if (strcmp(what, "sidekicks") == 0)
		count = sidekick_entries(entries);
	else if (strcmp(what, "enemies") == 0)
	{
		// TYR3D_VIEWER_COUNT=<n>: at most so many a page (20 stand clear of one another; the 48 a page holds overlap).
		const char *limit = SDL_getenv("TYR3D_VIEWER_COUNT");
		count = enemy_entries(entries, limit != NULL ? SDL_clamp(SDL_atoi(limit), 1, MAX_ENTRIES) : MAX_ENTRIES);
		labelled = limit != NULL;
	}
	if (count == 0)
	{
		fprintf(stderr, "warning: TYR3D_VIEWER: nothing to show for '%s' (try 'ships', 'sidekicks' or 'enemies')\n", what);
		return;
	}

	// The palette levels are played in (that of the in-game panel picture).
	memcpy(colors, palettes[pcxpal[3 - 1]], sizeof(colors));
	set_palette(colors, 0, 255);

	const float yaw = env_float("TYR3D_VIEWER_YAW", 0);
	const float roll = env_float("TYR3D_VIEWER_ROLL", 0);
	const float spin = env_float("TYR3D_VIEWER_SPIN", 0);
	const Uint8 ground = (Uint8)env_float("TYR3D_VIEWER_GROUND", 0);

	// Pairs of 3D appearance (left) and sprite (right), in rows centred in the playfield.
	bool any_large = false;
	for (int i = 0; i < count; ++i)
		any_large |= entries[i].large;
	const int cell_w = any_large ? 24 : 12, cell_h = any_large ? 28 : 14;
	const int pair_w = 2 * cell_w + 14;
	const int columns = L3D_PLAYFIELD_W / pair_w;
	// Slots in the grid: ships drawn in two halves take two, in one row.
	int slot[MAX_ENTRIES], slots = 0;
	for (int i = 0; i < count; ++i)
	{
		if (entries[i].right != 0 && slots % columns == columns - 1)
			++slots;
		slot[i] = slots;
		slots += entries[i].right != 0 ? 2 : 1;
	}
	const int rows = (slots + columns - 1) / columns;
	const int row_h = SDL_min(cell_h + 12, (L3D_PLAYFIELD_H + 20) / rows);  // tighter when there are many
	const int left = L3D_PLAYFIELD_X + (L3D_PLAYFIELD_W - columns * pair_w) / 2;
	const int top = (L3D_PLAYFIELD_H - rows * row_h) / 2;

	JE_clr256(VGAScreenSeg);  // no panel around the playfield
	for (unsigned int frame = 0; ; ++frame)
	{
		VGAScreen = game_screen;
		l3d_frame_begin(L3D_GROUND);
		fill_with_overscan(game_screen, ground);
		l3d_phase(L3D_PLAYER);

		for (int i = 0; i < count; ++i)
		{
			const Entry *e = &entries[i];
			// Centre of the left cell; sprites are drawn from their top left corner, half a
			// sprite from their centre.
			const int half_w = e->large ? 12 : 6, half_h = e->large ? 14 : 7;
			const int width = e->right != 0 ? 2 * cell_w : cell_w;  // a pair of halves is twice as wide
			const int x = left + (slot[i] % columns) * pair_w + width / 2 + 5;
			const int y = top + (slot[i] / columns) * row_h + cell_h / 2 + 6;
			// Enemies animate as in the game, a frame every few ticks; models turn or roll with it.
			const int k = e->frame_count > 1 ? (int)(frame / 4) % e->frame_count : 0;
			const unsigned int sprite = e->frame_count > 1 ? e->frames[k] : e->sprite;
			float turn = e->look.yaw + yaw + (spin + e->look.spin) * frame;
			if (e->look.yaw_mode == M3D_YAW_FRAMES)
				turn += k * e->look.yaw_step;
			const float model_roll = roll + k * e->look.roll_step;
			// What stands where, for a tool that cuts the picture into labelled cells (tools/critic.py).
			if (frame == 0)
				printf("viewer: %d rule %d sheet %c sprite %u model %s at %d %d cell %d %d\n", i, e->rule,
				       e->letter != 0 ? e->letter : '-', e->sprite,
				       e->look.model >= 0 && e->look.model < m3d_model_count ? m3d_models[e->look.model].name : "-", x, y,
				       pair_w, row_h);
			const Uint8 filter = e->look.recolor ? (Uint8)(l3d_sprite_ramp(e->sheet, sprite, e->large) << 4) : 0;
			// (The rule's glow where and in the colour the game shows it: at the pair's centre in the sprite's colour it
			// was a grey disc under some models and a halo beside others on the critic's boards.)
			if (e->look.model >= 0 && e->look.glow_size != 0)
			{
				const float size = e->look.glow_size < 0 ? -e->look.glow_size * (e->large ? 24 : 12) : e->look.glow_size;
				const float gx = x + e->look.glow_dx, gy = y + e->look.glow_dy;
				if (e->look.glow_has_rgb)
					l3d_add_rgb_glow(gx, gy, size, e->look.glow_strength, e->look.glow_rgb, 0, 0);
				else if (e->look.glow_color != 0)
					l3d_add_color_glow(gx, gy, size, e->look.glow_strength, e->look.glow_color, 0, 0);
				else
					l3d_add_sprite_glow(e->sheet, sprite, e->large, gx, gy, size, e->look.glow_strength);
			}

			// (The frame's own model where models.cfg gives it one, as the game shows it: the base model beside another
			// frame's sprite read as a fault of the model on the critic's boards.)
			if (e->look.model >= 0)
				l3d_add_object(e->letter != 0 ? m3d_frame_model(e->letter, sprite, e->look.model) : e->look.model, x, y,
				               e->look.height, turn, model_roll, filter);
			else if (e->right != 0)
			{
				if (e->look.model != M3D_VOLUME ||
				    !l3d_add_volume(e->sheet, e->sprite, true, V3D_STYLE_RAISED, x - half_w, y, e->look.height, 0, 0, 0) ||
				    !l3d_add_volume(e->sheet, e->right, true, V3D_STYLE_RAISED, x + half_w, y, e->look.height, 0, 0, 0))
				{
					blit_sprite2x2(VGAScreen, x - 2 * half_w, y - half_h, *e->sheet, e->sprite);
					blit_sprite2x2(VGAScreen, x, y - half_h, *e->sheet, e->right);
				}
			}
			else if (e->look.model != M3D_VOLUME ||
			         !l3d_add_volume(e->sheet, sprite, e->large, V3D_STYLE_RAISED, x, y, e->look.height, turn, roll, 0))
				(e->large ? blit_sprite2x2 : blit_sprite2)(VGAScreen, x - half_w, y - half_h, *e->sheet, sprite);

			if (e->right != 0)
			{
				blit_sprite2x2(VGAScreen, x + width + 4 - 2 * half_w, y - half_h, *e->sheet, e->sprite);
				blit_sprite2x2(VGAScreen, x + width + 4, y - half_h, *e->sheet, e->right);
			}
			else
				(e->large ? blit_sprite2x2 : blit_sprite2)(VGAScreen, x + cell_w + 4 - half_w, y - half_h, *e->sheet, sprite);
			if (labelled)
			{
				char label[8];
				snprintf(label, sizeof(label), "%d", e->rule);
				JE_outTextAdjust(VGAScreen, x + cell_w / 2 + 2 - JE_textWidth(label, TINY_FONT) / 2, y + half_h + 1, label, 15, 4,
				                 TINY_FONT, false);
			}
		}

		l3d_frame_end();

		// The 2D view (F3) shows the playfield as drawn, on the left of the screen (as
		// JE_starShowVGA copies it).
		for (int row = 0; row < L3D_PLAYFIELD_H; ++row)
			memcpy((Uint8 *)VGAScreenSeg->pixels + row * VGAScreenSeg->pitch,
			       (const Uint8 *)game_screen->pixels + row * game_screen->pitch + L3D_PLAYFIELD_X, L3D_PLAYFIELD_W);
		VGAScreen = VGAScreenSeg;
		if (l3d_take_frame())
			JE_showVGA3D();
		else
			JE_showVGA();

		service_SDL_events(true);
		if (newkey && lastkey_scan == SDL_SCANCODE_ESCAPE)
			break;
		SDL_Delay(16);
	}
}
