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
#ifndef JOYSTICK_H
#define JOYSTICK_H

#include "opentyr.h"
#include "config_file.h"

#include <SDL3/SDL.h>

typedef enum
{
	NONE,
	AXIS,
	BUTTON,
	HAT
}
Joystick_assignment_types;

typedef struct
{
	Joystick_assignment_types type;
	int num;
	
	// if hat
	bool x_axis; // else y_axis
	
	// if hat or axis
	bool negative_axis; // else positive
}
Joystick_assignment;

typedef struct
{
	SDL_Joystick *handle;
	
	Joystick_assignment assignment[10][2]; // 0-3: directions, 4-9: actions
	
	bool analog;
	int sensitivity, threshold;
	
	signed int x, y;
	int analog_direction[4];
	bool direction[4], direction_pressed[4]; // up, right, down, left  (_pressed, for emulating key presses)
	
	bool confirm, cancel;
	bool action[6], action_pressed[6]; // fire, mode swap, left fire, right fire, menu, pause
	
	Uint32 joystick_delay;
	bool input_pressed;
	
	SDL_Gamepad *gamepad;  // Tyrian3D: the same controller as a gamepad, if SDL knows it as one: then read by its standard
	                       // buttons (the Controller page's, settings3d.h) rather than the assignments
	bool gamepad_tried;
	SDL_JoystickID id;     // Tyrian3D: which device (a controller plugged in or out while the game runs: joystick_refresh)
	unsigned menu_held;    // Tyrian3D: a gamepad's menu buttons held at the last poll (PAD_MENU_* bits)
	unsigned menu_pressed; // Tyrian3D: and those pressed since the poll before (a button held into a menu isn't a press)
	float stick_x, stick_y;  // Tyrian3D: a gamepad's left stick past its dead zone, -1..1 (its d-pad 1), down and right positive
}
Joystick;

extern int joystick_repeat_delay;
extern bool joydown;
extern bool ignore_joystick;
extern int joysticks;
extern Joystick *joystick;

int joystick_axis_reduce(int j, int value);
bool joystick_analog_angle(int j, float *angle);
// Tyrian3D: twin-stick (player.h): a controller SDL knows as a gamepad, its right stick (-1..1 each way,
// down and right positive) and its triggers (0..1). False for other joysticks.
bool joystick_gamepad_sticks(int j, float *right_x, float *right_y, float *left_trigger, float *right_trigger);

void poll_joystick(int j);
void poll_joysticks(void);

void push_key(SDL_Scancode key);
extern bool joystick_level_menu;  // Tyrian3D: the options over a level are open (their Start and Back close them)
void push_joysticks_as_keyboard(void);

// Tyrian3D: the key taken last came from a joystick (push_key), not the keyboard: the modern UI's key
// hints show the joystick's buttons. joystick_keys_pushed: push_key's keys not taken yet (keyboard.c
// counts them off as it takes them; TYR3D_TEST_KEYS' Joy<key> adds one).
extern bool joystick_last_input;
extern int joystick_keys_pushed;
// The button (1-based, as the joystick's settings name them) an action (0 fire ... 5 pause) is on, or 0.
int joystick_action_button(int action);
// Tyrian3D: a gamepad is connected (the key hints name its buttons: A, B, LB/RB).
bool joystick_any_gamepad(void);
// Tyrian3D: vibration on every gamepad, strength 0..1 for ms milliseconds, at the Controller page's strength.
void joystick_rumble(float strength, Uint32 ms);
// Tyrian3D: a gamepad button (S3D_PAD_*) pressed since the last call, or -1 (reset: only take the buttons held now as the
// baseline, so one still held from the press that asked isn't the answer). The Controller page's bindings.
int joystick_take_pad_button(bool reset);
// Tyrian3D: opens the controllers plugged in since the last look and forgets those taken away (at most once a second;
// poll_joysticks calls it).
void joystick_refresh(void);

void init_joysticks(void);
void deinit_joysticks(void);

void reset_joystick_assignments(int j);
bool load_joystick_assignments(Config* config, int j);
bool save_joystick_assignments(Config* config, int j);

void joystick_assignments_to_string(char *buffer, size_t buffer_len, const Joystick_assignment *assignments);

bool detect_joystick_assignment(int j, Joystick_assignment *assignment);
bool joystick_assignment_cmp(const Joystick_assignment *, const Joystick_assignment *);

#endif /* JOYSTICK_H */
