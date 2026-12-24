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
#ifndef LVLMAST_H
#define LVLMAST_H

#include "opentyr.h"

#define EVENT_MAXIMUM 5000  // (Tyrian3D: 2500 in the original; episode 6's THE HOARD, every boss of the game, has 4040)

#define WEAP_END1    818
#define WEAP_START2 1000
#define WEAP_NUM    1818

#define PORT_NUM    60
#define ARMOR_NUM   4
#define POWER_FILE_NUM 6  // (in the original's item data)
#define POWER_NUM   7  // (Tyrian3D: 7 is a new one, assets/content/items.cfg)
#define ENGINE_NUM  6
#define OPTION_NUM  37
#define SHIP_NUM    18
#define SHIELD_NUM  11
#define SPECIAL_NUM 54

#define ENEMY_END1    850
#define ENEMY_START2 1001
#define ENEMY_NUM    1850

extern const JE_char shapeFile[37]; /* [1..37]; Tyrian3D: 37 is episode 7's own sheet (newshw.shp, src/file.c) */

#endif /* LVLMAST_H */
