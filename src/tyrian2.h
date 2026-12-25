/* 
 * OpenTyrian: A modern cross-platform port of Tyrian
 * Copyright (C) 2007-2009  The OpenTyrian Development Team
 *
 * This program is free software; you can redistribute it and/or
 * modify it under the terms of the GNU General Public License
 * as published by the Free Software Foundation; either version 2
 * of the License, or (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program; if not, write to the Free Software
 * Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
 */
#ifndef TYRIAN2_H
#define TYRIAN2_H

#include "opentyr.h"

#include "varz.h"
#include "helptext.h"

void intro_logos(void);

typedef struct
{
	Uint8 link_num;
	Uint8 armor;
	Uint8 color;
}
boss_bar_t;

extern boss_bar_t boss_bar[2];

extern char tempStr[31];
extern JE_byte itemAvail[10][10], itemAvailMax[10];
// Tyrian3D's own events, past the original's (tools/content/EVENTS.md; the level tools count 201's and 66's spans with
// tools/lib/events.py).
enum
{
	SIDE_VIEW_EVENT = 200,   // the level seen from the side (d1 1) or from above again (0)
	GBC_OBJECT = 201,        // episode 7: the next d1 events make one enemy (its pieces)
	GBC_LOOK = 202,          // episode 7: a part of the next enemy's look (gbc_look)
	GBC_FIGHT = 203,         // episode 7: the next enemy's toughness and fire as the GBC's (gbc_fight)
	GBC_BOSS = 204,          // episode 7: its boss comes, with its song
	BEHIND_VIEW_EVENT = 205, // the level seen from behind the ship (d1 1) or from above again (0)
	TOUGH_EVENT = 206,       // link d4's enemies d1 times as tough (tough_damage); d4 0: every link as it was
	CLEAR_JUMP_EVENT = 207,  // a jump to d1 once the screen is clear (clear_jump); 0: none
	CHECKPOINT_EVENT = 208,  // a checkpoint at its clock
	MARK_EVENT = 209,        // nothing (before a jump's target: a jump made outside the events runs it again)
	SHEETS_EVENT = 210,      // enemy sprite sheets 5-8 (d1-d4), as event 5 loads the first four
	GBC_ANCHOR = 211,        // episode 7: the enemies the next d1 events make anchored to the ground (gbc_anchored)
	GBC_BODY = 212,          // episode 7: link d1's enemies one body (gbc_body)
	GBC_FIRE = 213,          // how much the level's enemies fire (gbc_arm; episodes 6 and 7)
	GBC_LAUNCH = 214,        // episode 7: what link d4's enemies launch and how often (gbc_launch)
};
int level_checkpoint_clocks(int *clocks, int most);  // Tyrian3D: the level's own checkpoints' clocks (event 208)
int level_boss_clocks(int *from, int *to, int most);  // Tyrian3D: from just before each boss comes to the clock its bar goes up
bool boss_bar_up(void);  // Tyrian3D: a boss is being fought (its bar is up)
int level_last_event_clock(void);  // Tyrian3D: the clock of the level's last event  // (the 10th list, Tyrian3D: the specials, ITEM_LIST_SPECIAL)

void JE_createNewEventEnemy(JE_byte enemytypeofs, JE_word enemyoffset, Sint16 uniqueShapeTableI);

void JE_doNetwork(void);

uint JE_makeEnemy(struct JE_SingleEnemyType *enemy, Uint16 eDatI, Sint16 uniqueShapeTableI);

void JE_eventJump(JE_word jump);

void JE_whoa(void);

Sint16 JE_newEnemy(int enemyOffset, Uint16 eDatI, Sint16 uniqueShapeTableI);
void JE_drawEnemy(int enemyOffset);
void JE_starShowVGA(void);

void JE_main(void);
void JE_loadMap(void);
// Tyrian3D: the data cube the store after this level shows as its n-th (1-based: the n-th found since the last store),
// by its list (the "]?" command) in the episode's sections from the next level's (nextLevel) on, up to the next level
// they load; 0 if there is none.
int upcoming_cube(int n);
#ifdef WITH_NETWORK
void networkStartScreen(void);
#endif
bool titleScreen(void);
bool newGame(void);
bool newSuperArcadeGame(unsigned int i);
bool newSuperTyrianGame(void);
void JE_readTextSync(void);
void JE_displayText(void);

bool JE_searchFor(JE_byte PLType, JE_byte* out_index);
bool gbc_piece_link(int link);
bool gbc_takes_along(int link, unsigned int dying, unsigned int other);
int gbc_pool_hit(unsigned int i, int damage);
int tough_damage(unsigned int i, int damage);
bool boss_bar_enemy_x(int *x);
bool gbc_pool_takes(unsigned int dying, unsigned int other);
void JE_eventSystem(void);

void draw_boss_bar(void);

#endif /* TYRIAN2_H */
