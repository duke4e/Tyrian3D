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
#include "joystick.h"

#include "config.h"
#include "config_file.h"
#include "devtools.h"
#include "file.h"
#include "keyboard.h"
#include "nortsong.h"
#include "opentyr.h"
#include "params.h"
#include "settings3d.h"
#include "varz.h"
#include "video.h"

#include <assert.h>
#include <ctype.h>
#include <string.h>

int joystick_axis_threshold(int j, int value);
int check_assigned(SDL_Joystick *joystick_handle, const Joystick_assignment assignment[2]);

const char *assignment_to_code(const Joystick_assignment *assignment);
void code_to_assignment(Joystick_assignment *assignment, const char *buffer);

int joystick_repeat_delay = 300; // milliseconds, repeat delay for buttons
bool joydown = false;            // any joystick buttons down, updated by poll_joysticks()
bool ignore_joystick = false;

int joysticks = 0;
Joystick *joystick = NULL;

static const int joystick_analog_max = 32767;

// eliminates axis movement below the threshold
int joystick_axis_threshold(int j, int value)
{
	assert(j < joysticks);
	
	bool negative = value < 0;
	if (negative)
		value = -value;
	
	if (value <= joystick[j].threshold * 1000)
		return 0;
	
	value -= joystick[j].threshold * 1000;
	
	return negative ? -value : value;
}

// converts joystick axis to sane Tyrian-usable value (based on sensitivity)
int joystick_axis_reduce(int j, int value)
{
	assert(j < joysticks);
	
	value = joystick_axis_threshold(j, value);
	
	if (value == 0)
		return 0;
	
	return value / (3000 - 200 * joystick[j].sensitivity);
}

// converts analog joystick axes to an angle
// returns false if axes are centered (there is no angle)
bool joystick_analog_angle(int j, float *angle)
{
	assert(j < joysticks);
	
	float x = joystick_axis_threshold(j, joystick[j].x), y = joystick_axis_threshold(j, joystick[j].y);
	
	if (x != 0)
	{
		*angle += atanf(-y / x);
		*angle += (x < 0) ? -M_PI_2 : M_PI_2;
		return true;
	}
	else if (y != 0)
	{
		*angle += y < 0 ? M_PI : 0;
		return true;
	}
	
	return false;
}

static bool gamepads_started = false;

bool joystick_gamepad_sticks(int j, float *right_x, float *right_y, float *left_trigger, float *right_trigger)
{
	assert(j < joysticks);
	
	Joystick *js = &joystick[j];
	if (js->handle == NULL)
		return false;
	
	// (Opened the first time it's asked: the game reads its joysticks as joysticks otherwise.)
	if (!js->gamepad_tried)
	{
		js->gamepad_tried = true;
		if (!gamepads_started && SDL_InitSubSystem(SDL_INIT_GAMEPAD))
		{
			gamepads_started = true;
			SDL_SetGamepadEventsEnabled(false);
		}
		const SDL_JoystickID id = SDL_GetJoystickID(js->handle);
		if (gamepads_started && SDL_IsGamepad(id))
			js->gamepad = SDL_OpenGamepad(id);
		if (js->gamepad != NULL)
			printf("joystick %d is a gamepad: %s\n", j, SDL_GetGamepadName(js->gamepad));
	}
	if (js->gamepad == NULL)
		return false;
	
	*right_x = SDL_GetGamepadAxis(js->gamepad, SDL_GAMEPAD_AXIS_RIGHTX) / (float)joystick_analog_max;
	*right_y = SDL_GetGamepadAxis(js->gamepad, SDL_GAMEPAD_AXIS_RIGHTY) / (float)joystick_analog_max;
	*left_trigger = SDL_GetGamepadAxis(js->gamepad, SDL_GAMEPAD_AXIS_LEFT_TRIGGER) / (float)joystick_analog_max;
	*right_trigger = SDL_GetGamepadAxis(js->gamepad, SDL_GAMEPAD_AXIS_RIGHT_TRIGGER) / (float)joystick_analog_max;
	return true;
}

/* gives back value 0..joystick_analog_max indicating that one of the assigned
 * buttons has been pressed or that one of the assigned axes/hats has been moved
 * in the assigned direction
 */
int check_assigned(SDL_Joystick *joystick_handle, const Joystick_assignment assignment[2])
{
	int result = 0;
	
	for (int i = 0; i < 2; i++)
	{
		int temp = 0;
		
		switch (assignment[i].type)
		{
		case NONE:
			continue;
			
		case AXIS:
			temp = SDL_GetJoystickAxis(joystick_handle, assignment[i].num);
			
			if (assignment[i].negative_axis)
				temp = -temp;
			break;
		
		case BUTTON:
			temp = SDL_GetJoystickButton(joystick_handle, assignment[i].num) == 1 ? joystick_analog_max : 0;
			break;
		
		case HAT:
			temp = SDL_GetJoystickHat(joystick_handle, assignment[i].num);
			
			if (assignment[i].x_axis)
				temp &= SDL_HAT_LEFT | SDL_HAT_RIGHT;
			else
				temp &= SDL_HAT_UP | SDL_HAT_DOWN;
			
			if (assignment[i].negative_axis)
				temp &= SDL_HAT_LEFT | SDL_HAT_UP;
			else
				temp &= SDL_HAT_RIGHT | SDL_HAT_DOWN;
			
			temp = temp ? joystick_analog_max : 0;
			break;
		}
		
		if (temp > result)
			result = temp;
	}
	
	return result;
}

/*
 * Tyrian3D: a controller SDL knows as a gamepad is read by its standard buttons, wherever its driver numbers them: its
 * left stick (a round dead zone, the Controller page's) and d-pad move, the Controller page's buttons are the actions
 * (fire, change fire, the sidekicks, the menu, pause), and in the menus A confirms, B goes back, LB and RB turn the
 * pages (Page Up, Page Down: Settings' tabs), Start confirms, X and Y are the store's / and F1
 * (push_joysticks_as_keyboard). Other joysticks keep the original's assignments.
 */
enum { PAD_MENU_A = 1, PAD_MENU_B = 2, PAD_MENU_LB = 4, PAD_MENU_RB = 8, PAD_MENU_START = 16, PAD_MENU_X = 32, PAD_MENU_Y = 64, PAD_MENU_BACK = 128 };
static const struct { unsigned bit; SDL_GamepadButton button; SDL_Scancode key; } menu_keys[] = {
	{ PAD_MENU_A, SDL_GAMEPAD_BUTTON_SOUTH, SDL_SCANCODE_RETURN },
	{ PAD_MENU_B, SDL_GAMEPAD_BUTTON_EAST, SDL_SCANCODE_ESCAPE },
	{ PAD_MENU_LB, SDL_GAMEPAD_BUTTON_LEFT_SHOULDER, SDL_SCANCODE_PAGEUP },
	{ PAD_MENU_RB, SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER, SDL_SCANCODE_PAGEDOWN },
	{ PAD_MENU_START, SDL_GAMEPAD_BUTTON_START, SDL_SCANCODE_RETURN },
	{ PAD_MENU_X, SDL_GAMEPAD_BUTTON_WEST, SDL_SCANCODE_SLASH },
	{ PAD_MENU_Y, SDL_GAMEPAD_BUTTON_NORTH, SDL_SCANCODE_F1 },
	{ PAD_MENU_BACK, SDL_GAMEPAD_BUTTON_BACK, SDL_SCANCODE_ESCAPE },
};

static bool pad_down(SDL_Gamepad *pad, int button)
{
	static const SDL_GamepadButton buttons[] = {
		[S3D_PAD_A] = SDL_GAMEPAD_BUTTON_SOUTH, [S3D_PAD_B] = SDL_GAMEPAD_BUTTON_EAST, [S3D_PAD_X] = SDL_GAMEPAD_BUTTON_WEST,
		[S3D_PAD_Y] = SDL_GAMEPAD_BUTTON_NORTH, [S3D_PAD_LB] = SDL_GAMEPAD_BUTTON_LEFT_SHOULDER,
		[S3D_PAD_RB] = SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER, [S3D_PAD_L3] = SDL_GAMEPAD_BUTTON_LEFT_STICK,
		[S3D_PAD_R3] = SDL_GAMEPAD_BUTTON_RIGHT_STICK, [S3D_PAD_BACK] = SDL_GAMEPAD_BUTTON_BACK,
		[S3D_PAD_START] = SDL_GAMEPAD_BUTTON_START,
	};
	switch (button)
	{
	case S3D_PAD_LT:
		return SDL_GetGamepadAxis(pad, SDL_GAMEPAD_AXIS_LEFT_TRIGGER) > joystick_analog_max / 2;
	case S3D_PAD_RT:
		return SDL_GetGamepadAxis(pad, SDL_GAMEPAD_AXIS_RIGHT_TRIGGER) > joystick_analog_max / 2;
	case S3D_PAD_NONE:
		return false;
	default:
		return button >= 0 && button < (int)COUNTOF(buttons) && SDL_GetGamepadButton(pad, buttons[button]);
	}
}

static void poll_gamepad(int j)
{
	Joystick *js = &joystick[j];
	SDL_Gamepad *pad = js->gamepad;

	js->input_pressed = false;
	const bool repeat = js->joystick_delay < SDL_GetTicks();

	// The left stick past its round dead zone, scaled so the zone's edge is 0 and full travel 1.
	float x = SDL_GetGamepadAxis(pad, SDL_GAMEPAD_AXIS_LEFTX) / (float)joystick_analog_max;
	float y = SDL_GetGamepadAxis(pad, SDL_GAMEPAD_AXIS_LEFTY) / (float)joystick_analog_max;
	const float dead = SDL_clamp(settings3d.pad_deadzone, 0, 90) / 100.0f, length = sqrtf(x * x + y * y);
	if (length <= dead)
		x = y = 0;
	else
	{
		const float k = SDL_min(1.0f, (length - dead) / (1 - dead)) / length;
		x *= k, y *= k;
	}
	const float stick[4] = { -y, x, y, -x };  // up, right, down, left
	static const SDL_GamepadButton dpad[4] = { SDL_GAMEPAD_BUTTON_DPAD_UP, SDL_GAMEPAD_BUTTON_DPAD_RIGHT,
	                                           SDL_GAMEPAD_BUTTON_DPAD_DOWN, SDL_GAMEPAD_BUTTON_DPAD_LEFT };
	for (int d = 0; d < 4; ++d)
	{
		const bool old = js->direction[d];
		js->analog_direction[d] = SDL_GetGamepadButton(pad, dpad[d]) ? joystick_analog_max
		                        : (int)(SDL_max(stick[d], 0.0f) * joystick_analog_max);
		js->direction[d] = js->analog_direction[d] > joystick_analog_max / 2;
		joydown |= js->direction[d];
		js->direction_pressed[d] = js->direction[d] && (!old || repeat);
		js->input_pressed |= js->direction_pressed[d];
	}
	js->x = -js->analog_direction[3] + js->analog_direction[1];
	js->y = -js->analog_direction[0] + js->analog_direction[2];
	js->analog = settings3d.pad_analog;
	// (for pad_move: the stick as it is, or the d-pad at full)
	js->stick_x = x, js->stick_y = y;
	const float dpad_x = (float)(SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_RIGHT) - SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_LEFT));
	const float dpad_y = (float)(SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_DOWN) - SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_DPAD_UP));
	if (dpad_x != 0 || dpad_y != 0)
	{
		const float n = sqrtf(dpad_x * dpad_x + dpad_y * dpad_y);
		js->stick_x = dpad_x / n, js->stick_y = dpad_y / n;
	}
	js->threshold = 0;  // (the dead zone is applied above)

	for (int a = 0; a < 6; ++a)
	{
		const bool old = js->action[a];
		js->action[a] = pad_down(pad, settings3d.pad_button[a]);
		joydown |= js->action[a];
		js->action_pressed[a] = js->action[a] && (!old || repeat);
		js->input_pressed |= js->action_pressed[a];
	}
	js->confirm = SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_SOUTH);
	js->cancel = SDL_GetGamepadButton(pad, SDL_GAMEPAD_BUTTON_EAST);
	unsigned held = 0;
	for (size_t k = 0; k < COUNTOF(menu_keys); ++k)
		if (SDL_GetGamepadButton(pad, menu_keys[k].button))
			held |= menu_keys[k].bit;
	js->menu_pressed = held & ~js->menu_held;
	js->menu_held = held;

	if (js->input_pressed)
		js->joystick_delay = SDL_GetTicks() + joystick_repeat_delay;
	if (js->input_pressed || js->menu_pressed != 0)
		joystick_last_input = true;  // (the options opened over a level by Start show the pad's buttons at once)
}

// updates joystick state
void poll_joystick(int j)
{
	assert(j < joysticks);
	
	if (joystick[j].handle == NULL)
		return;
	
	SDL_UpdateJoysticks();
	if (joystick[j].gamepad != NULL)
	{
		poll_gamepad(j);
		return;
	}
	
	// indicates that a direction/action was pressed since last poll
	joystick[j].input_pressed = false;
	
	// indicates that an direction/action has been held long enough to fake a repeat press
	bool repeat = joystick[j].joystick_delay < SDL_GetTicks();
	
	// update direction state
	for (uint d = 0; d < COUNTOF(joystick[j].direction); d++)
	{
		bool old = joystick[j].direction[d];
		
		joystick[j].analog_direction[d] = check_assigned(joystick[j].handle, joystick[j].assignment[d]);
		joystick[j].direction[d] = joystick[j].analog_direction[d] > (joystick_analog_max / 2);
		joydown |= joystick[j].direction[d];
		
		joystick[j].direction_pressed[d] = joystick[j].direction[d] && (!old || repeat);
		joystick[j].input_pressed |= joystick[j].direction_pressed[d];
	}
	
	joystick[j].x = -joystick[j].analog_direction[3] + joystick[j].analog_direction[1];
	joystick[j].y = -joystick[j].analog_direction[0] + joystick[j].analog_direction[2];
	
	// update action state
	for (uint d = 0; d < COUNTOF(joystick[j].action); d++)
	{
		bool old = joystick[j].action[d];
		
		joystick[j].action[d] = check_assigned(joystick[j].handle, joystick[j].assignment[d + COUNTOF(joystick[j].direction)]) > (joystick_analog_max / 2);
		joydown |= joystick[j].action[d];
		
		joystick[j].action_pressed[d] = joystick[j].action[d] && (!old || repeat);
		joystick[j].input_pressed |= joystick[j].action_pressed[d];
	}
	
	joystick[j].confirm = joystick[j].action[0] || joystick[j].action[4];
	joystick[j].cancel = joystick[j].action[1] || joystick[j].action[5];
	
	// if new input, reset press-repeat delay
	if (joystick[j].input_pressed)
		joystick[j].joystick_delay = SDL_GetTicks() + joystick_repeat_delay;
}

// updates all joystick states
void poll_joysticks(void)
{
	joydown = false;
	joystick_refresh();
	
	for (int j = 0; j < joysticks; j++)
		poll_joystick(j);
}

bool joystick_last_input = false;  // Tyrian3D (joystick.h)
int joystick_keys_pushed = 0;

bool joystick_any_gamepad(void)
{
	for (int j = 0; j < joysticks; ++j)
		if (joystick[j].handle != NULL && joystick[j].gamepad != NULL)
			return true;
	return false;
}

int joystick_take_pad_button(bool reset)
{
	static unsigned held[16];
	int pressed = -1;
	for (int j = 0; j < joysticks && j < 16; ++j)
	{
		if (joystick[j].handle == NULL || joystick[j].gamepad == NULL)
			continue;
		unsigned now = 0;
		for (int b = 0; b < S3D_PAD_NONE; ++b)
			if (pad_down(joystick[j].gamepad, b))
				now |= 1u << b;
		const unsigned fresh = now & ~held[j];
		held[j] = now;
		if (!reset && pressed < 0 && fresh != 0)
			for (int b = 0; b < S3D_PAD_NONE && pressed < 0; ++b)
				if (fresh & (1u << b))
					pressed = b;
	}
	return pressed;
}

void joystick_rumble(float strength, Uint32 ms)
{
	static const float scale[4] = { 0, 0.35f, 0.7f, 1.0f };
	const float s = SDL_clamp(strength, 0.0f, 1.0f) * scale[SDL_clamp(settings3d.pad_rumble, 0, 3)];
	if (s <= 0)
		return;
	for (int j = 0; j < joysticks; ++j)
		if (joystick[j].handle != NULL && joystick[j].gamepad != NULL)
			SDL_RumbleGamepad(joystick[j].gamepad, (Uint16)(s * 0xffff), (Uint16)(s * 0.6f * 0xffff), ms);
}

int joystick_action_button(int action)
{
	if (joysticks <= 0 || joystick == NULL || action < 0 || action >= 6)
		return 0;
	for (int i = 0; i < 2; ++i)
	{
		const Joystick_assignment *a = &joystick[0].assignment[4 + action][i];
		if (a->type == BUTTON)
			return a->num + 1;
	}
	return 0;
}

// sends SDL KEYDOWN and KEYUP events for a key
void push_key(SDL_Scancode key)
{
	SDL_Event e;

	memset(&e, 0, sizeof(e));

	e.key.scancode = key;

	e.type = SDL_EVENT_KEY_DOWN;
	++joystick_keys_pushed;  // (Tyrian3D: a joystick's, keyboard.c knows it by this)
	SDL_PushEvent(&e);
	
	e.type = SDL_EVENT_KEY_UP;
	SDL_PushEvent(&e);
}

// Tyrian3D: in the options over a level Start and Back, which open them, close them too (the pause key).
bool joystick_level_menu = false;

// helps us be lazy by pretending joysticks are a keyboard (useful for menus)
void push_joysticks_as_keyboard(void)
{
	const SDL_Scancode confirm = SDL_SCANCODE_RETURN, cancel = SDL_SCANCODE_ESCAPE;
	const SDL_Scancode direction[4] = { SDL_SCANCODE_UP, SDL_SCANCODE_RIGHT, SDL_SCANCODE_DOWN, SDL_SCANCODE_LEFT };
	
	poll_joysticks();
	
	for (int j = 0; j < joysticks; j++)
	{
		if (joystick[j].handle != NULL && joystick[j].gamepad != NULL)
		{
			// (a gamepad: its menu buttons as keys when pressed, the d-pad's and stick's directions repeating)
			for (size_t k = 0; k < COUNTOF(menu_keys); ++k)
				if (joystick[j].menu_pressed & menu_keys[k].bit)
					push_key(joystick_level_menu && (menu_keys[k].bit & (PAD_MENU_START | PAD_MENU_BACK)) ? SDL_SCANCODE_P : menu_keys[k].key);
			joystick[j].menu_pressed = 0;
			for (uint d = 0; d < COUNTOF(joystick[j].direction_pressed); d++)
				if (joystick[j].direction_pressed[d])
					push_key(direction[d]);
			continue;
		}
		if (!joystick[j].input_pressed)
			continue;
		
		if (joystick[j].confirm)
			push_key(confirm);
		if (joystick[j].cancel)
			push_key(cancel);
		
		for (uint d = 0; d < COUNTOF(joystick[j].direction_pressed); d++)
		{
			if (joystick[j].direction_pressed[d])
				push_key(direction[d]);
		}
	}
}

// Tyrian3D: opens a controller into slot j (as a joystick, and as a gamepad when SDL knows it as one).
static void open_joystick_slot(int j, SDL_JoystickID id)
{
	memset(&joystick[j], 0, sizeof(*joystick));
	joystick[j].id = id;
	joystick[j].handle = SDL_OpenJoystick(id);
	if (joystick[j].handle == NULL)
		return;
	printf("joystick detected: %s ", SDL_GetJoystickName(joystick[j].handle));
	printf("(%d axes, %d buttons, %d hats)\n",
	       SDL_GetNumJoystickAxes(joystick[j].handle),
	       SDL_GetNumJoystickButtons(joystick[j].handle),
	       SDL_GetNumJoystickHats(joystick[j].handle));
	if (!load_joystick_assignments(&opentyrian_config, j))
		reset_joystick_assignments(j);
	joystick[j].gamepad_tried = true;
	if (gamepads_started && SDL_IsGamepad(id))
		joystick[j].gamepad = SDL_OpenGamepad(id);
	if (joystick[j].gamepad != NULL)
		printf("joystick %d is a gamepad: %s\n", j, SDL_GetGamepadName(joystick[j].gamepad));
}

void joystick_refresh(void)
{
	if (ignore_joystick)
		return;
	static Uint64 last = 0;
	const Uint64 now = SDL_GetTicks();
	if (now - last < 1000)
		return;
	last = now;
	int count = 0;
	SDL_JoystickID *ids = SDL_GetJoysticks(&count);
	if (ids == NULL)
		return;
	// (gone: closed, the slot kept so the players' input devices keep their numbers)
	for (int j = 0; j < joysticks; ++j)
	{
		bool present = false;
		for (int i = 0; i < count; ++i)
			present |= ids[i] == joystick[j].id;
		if (!present && joystick[j].handle != NULL)
		{
			printf("joystick %d unplugged\n", j);
			if (joystick[j].gamepad != NULL)
				SDL_CloseGamepad(joystick[j].gamepad);
			SDL_CloseJoystick(joystick[j].handle);
			joystick[j].handle = NULL;
			joystick[j].gamepad = NULL;
		}
	}
	for (int i = 0; i < count; ++i)
	{
		int slot = -1;
		for (int j = 0; j < joysticks && slot < 0; ++j)
			if (joystick[j].id == ids[i])
				slot = j;
		if (slot >= 0)
			continue;
		// (a new one: into a slot left by one unplugged, else a new slot)
		for (int j = 0; j < joysticks && slot < 0; ++j)
			if (joystick[j].handle == NULL)
				slot = j;
		if (slot < 0)
		{
			Joystick *grown = realloc(joystick, (size_t)(joysticks + 1) * sizeof(*joystick));
			if (grown == NULL)
				break;
			joystick = grown;
			slot = joysticks++;
		}
		open_joystick_slot(slot, ids[i]);
	}
	SDL_free(ids);
}

// initializes SDL joystick system and loads assignments for joysticks found
void init_joysticks(void)
{
	if (ignore_joystick)
		return;
	
	if (!SDL_InitSubSystem(SDL_INIT_JOYSTICK))
	{
		fprintf(stderr, "warning: failed to initialize joystick system: %s\n", SDL_GetError());
		ignore_joystick = true;
		return;
	}
	
	SDL_SetJoystickEventsEnabled(false);
	// Tyrian3D: gamepads by their standard buttons (and their events off too: the game polls).
	if (SDL_InitSubSystem(SDL_INIT_GAMEPAD))
	{
		gamepads_started = true;
		SDL_SetGamepadEventsEnabled(false);
	}
	
	dev_attach_test_pad();  // (Tyrian3D: TYR3D_TEST_PAD)
	
	SDL_JoystickID *joystick_ids = SDL_GetJoysticks(&joysticks);
	if (joystick_ids == NULL)
		joysticks = 0;
	joystick = malloc((joysticks > 0 ? joysticks : 1) * sizeof(*joystick));
	
	for (int j = 0; j < joysticks; j++)
		open_joystick_slot(j, joystick_ids[j]);
	
	SDL_free(joystick_ids);
	
	if (joysticks == 0)
		printf("no joysticks detected\n");
}

// deinitializes SDL joystick system and saves joystick assignments
void deinit_joysticks(void)
{
	if (ignore_joystick)
		return;
	
	for (int j = 0; j < joysticks; j++)
	{
		if (joystick[j].handle != NULL)
		{
			save_joystick_assignments(&opentyrian_config, j);
			if (joystick[j].gamepad != NULL)
				SDL_CloseGamepad(joystick[j].gamepad);
			SDL_CloseJoystick(joystick[j].handle);
		}
	}
	
	free(joystick);
	
	if (gamepads_started)
		SDL_QuitSubSystem(SDL_INIT_GAMEPAD);
	
	SDL_QuitSubSystem(SDL_INIT_JOYSTICK);
}

void reset_joystick_assignments(int j)
{
	assert(j < joysticks);
	
	// defaults: first 2 axes, first hat, first 6 buttons
	for (uint a = 0; a < COUNTOF(joystick[j].assignment); a++)
	{
		// clear assignments
		for (uint i = 0; i < COUNTOF(joystick[j].assignment[a]); i++)
			joystick[j].assignment[a][i].type = NONE;
		
		if (a < 4)
		{
			if (SDL_GetNumJoystickAxes(joystick[j].handle) >= 2)
			{
				joystick[j].assignment[a][0].type = AXIS;
				joystick[j].assignment[a][0].num = (a + 1) % 2;
				joystick[j].assignment[a][0].negative_axis = (a == 0 || a == 3);
			}
			
			if (SDL_GetNumJoystickHats(joystick[j].handle) >= 1)
			{
				joystick[j].assignment[a][1].type = HAT;
				joystick[j].assignment[a][1].num = 0;
				joystick[j].assignment[a][1].x_axis = (a == 1 || a == 3);
				joystick[j].assignment[a][1].negative_axis = (a == 0 || a == 3);
			}
		}
		else
		{
			if (a - 4 < (unsigned)SDL_GetNumJoystickButtons(joystick[j].handle))
			{
				joystick[j].assignment[a][0].type = BUTTON;
				joystick[j].assignment[a][0].num = a - 4;
			}
		}
	}
	
	joystick[j].analog = false;
	joystick[j].sensitivity = 5;
	joystick[j].threshold = 5;
}

static const char* const assignment_names[] =
{
	"up",
	"right",
	"down",
	"left",
	"fire",
	"change fire",
	"left sidekick",
	"right sidekick",
	"menu",
	"pause",
};

bool load_joystick_assignments(Config *config, int j)
{
	ConfigSection *section = config_find_section(config, "joystick", SDL_GetJoystickName(joystick[j].handle));
	if (section == NULL)
		return false;
	
	if (!config_get_bool_option(section, "analog", &joystick[j].analog))
		joystick[j].analog = false;
	
	joystick[j].sensitivity = config_get_or_set_int_option(section, "sensitivity", 5);

	joystick[j].threshold = config_get_or_set_int_option(section, "threshold", 5);
	
	for (size_t a = 0; a < COUNTOF(assignment_names); ++a)
	{
		for (unsigned int i = 0; i < COUNTOF(joystick[j].assignment[a]); ++i)
			joystick[j].assignment[a][i].type = NONE;
		
		ConfigOption *option = config_get_option(section, assignment_names[a]);
		if (option == NULL)
			continue;
		
		foreach_option_i_value(i, value, option)
		{
			if (i >= COUNTOF(joystick[j].assignment[a]))
				break;
			
			code_to_assignment(&joystick[j].assignment[a][i], value);
		}
	}
	
	return true;
}

bool save_joystick_assignments(Config *config, int j)
{
	ConfigSection *section = config_find_or_add_section(config, "joystick", SDL_GetJoystickName(joystick[j].handle));
	if (section == NULL)
		exit(EXIT_FAILURE);  // out of memory
	
	config_set_bool_option(section, "analog", joystick[j].analog, NO_YES);
	
	config_set_int_option(section, "sensitivity", joystick[j].sensitivity);
	
	config_set_int_option(section, "threshold", joystick[j].threshold);
	
	for (size_t a = 0; a < COUNTOF(assignment_names); ++a)
	{
		ConfigOption *option = config_set_option(section, assignment_names[a], NULL);
		if (option == NULL)
			exit(EXIT_FAILURE);  // out of memory
		
		option = config_set_value(option, NULL);
		if (option == NULL)
			exit(EXIT_FAILURE);  // out of memory

		for (size_t i = 0; i < COUNTOF(joystick[j].assignment[a]); ++i)
		{
			if (joystick[j].assignment[a][i].type == NONE)
				continue;
			
			option = config_add_value(option, assignment_to_code(&joystick[j].assignment[a][i]));
			if (option == NULL)
				exit(EXIT_FAILURE);  // out of memory
		}
	}
	
	return true;
}

// fills buffer with comma separated list of assigned joystick functions
void joystick_assignments_to_string(char *buffer, size_t buffer_len, const Joystick_assignment *assignments)
{
	strncpy(buffer, "", buffer_len);
	
	bool comma = false;
	for (uint i = 0; i < COUNTOF(*joystick->assignment); ++i)
	{
		if (assignments[i].type == NONE)
			continue;
		
		size_t len = snprintf(buffer, buffer_len, "%s%s",
		                      comma ? ", " : "",
		                      assignment_to_code(&assignments[i]));
		buffer += len;
		buffer_len -= len;
		
		comma = true;
	}
}

// reverse of assignment_to_code()
void code_to_assignment(Joystick_assignment *assignment, const char *buffer)
{
	memset(assignment, 0, sizeof(*assignment));
	
	char axis = 0, direction = 0;
	
	if (sscanf(buffer, " AX %d%c", &assignment->num, &direction) == 2)
		assignment->type = AXIS;
	else if (sscanf(buffer, " BTN %d", &assignment->num) == 1)
		assignment->type = BUTTON;
	else if (sscanf(buffer, " H %d%c%c", &assignment->num, &axis, &direction) == 3)
		assignment->type = HAT;
	
	if (assignment->num == 0)
		assignment->type = NONE;
	else
		--assignment->num;
	
	assignment->x_axis = (toupper(axis) == 'X');
	assignment->negative_axis = (toupper(direction) == '-');
}

/* gives the short (6 or less characters) identifier for a joystick assignment
 * 
 * two of these per direction/action is all that can fit on the joystick config screen,
 * assuming two digits for the axis/button/hat number
 */
const char *assignment_to_code(const Joystick_assignment *assignment)
{
	static char name[7];
	
	switch (assignment->type)
	{
	case NONE:
		strcpy(name, "");
		break;
		
	case AXIS:
		snprintf(name, sizeof(name), "AX %d%c",
		         assignment->num + 1,
		         assignment->negative_axis ? '-' : '+');
		break;
		
	case BUTTON:
		snprintf(name, sizeof(name), "BTN %d",
		         assignment->num + 1);
		break;
		
	case HAT:
		snprintf(name, sizeof(name), "H %d%c%c",
		         assignment->num + 1,
		         assignment->x_axis ? 'X' : 'Y',
		         assignment->negative_axis ? '-' : '+');
		break;
	}
	
	return name;
}

// captures joystick input for configuring assignments
// returns false if non-joystick input was detected
// TODO: input from joystick other than the one being configured probably should not be ignored
bool detect_joystick_assignment(int j, Joystick_assignment *assignment)
{
	// get initial joystick state to compare against to see if anything was pressed
	
	const int axes = SDL_GetNumJoystickAxes(joystick[j].handle);
	Sint16 *axis = malloc(axes * sizeof(*axis));
	for (int i = 0; i < axes; i++)
		axis[i] = SDL_GetJoystickAxis(joystick[j].handle, i);
	
	const int buttons = SDL_GetNumJoystickButtons(joystick[j].handle);
	Uint8 *button = malloc(buttons * sizeof(*button));
	for (int i = 0; i < buttons; i++)
		button[i] = SDL_GetJoystickButton(joystick[j].handle, i);
	
	const int hats = SDL_GetNumJoystickHats(joystick[j].handle);
	Uint8 *hat = malloc(hats * sizeof(*hat));
	for (int i = 0; i < hats; i++)
		hat[i] = SDL_GetJoystickHat(joystick[j].handle, i);
	
	bool detected = false;
	
	do
	{
		setDelay(1);
		
		SDL_UpdateJoysticks();
		
		for (int i = 0; i < axes; ++i)
		{
			Sint16 temp = SDL_GetJoystickAxis(joystick[j].handle, i);
			
			if (abs(temp - axis[i]) > joystick_analog_max * 2 / 3)
			{
				assignment->type = AXIS;
				assignment->num = i;
				assignment->negative_axis = temp < axis[i];
				detected = true;
				break;
			}
		}
		
		for (int i = 0; i < buttons; ++i)
		{
			Uint8 new_button = SDL_GetJoystickButton(joystick[j].handle, i),
			      changed = button[i] ^ new_button;
			
			if (!changed)
				continue;
			
			if (new_button == 0) // button was released
			{
				button[i] = new_button;
			}
			else                 // button was pressed
			{
				assignment->type = BUTTON;
				assignment->num = i;
				detected = true;
				break;
			}
		}
		
		for (int i = 0; i < hats; ++i)
		{
			Uint8 new_hat = SDL_GetJoystickHat(joystick[j].handle, i),
			      changed = hat[i] ^ new_hat;
			
			if (!changed)
				continue;
			
			if ((new_hat & changed) == SDL_HAT_CENTERED) // hat was centered
			{
				hat[i] = new_hat;
			}
			else
			{
				assignment->type = HAT;
				assignment->num = i;
				assignment->x_axis = changed & (SDL_HAT_LEFT | SDL_HAT_RIGHT);
				assignment->negative_axis = changed & (SDL_HAT_LEFT | SDL_HAT_UP);
				detected = true;
			}
		}
		
		service_SDL_events(true);
		JE_showVGA();
		
		wait_delay();
	} while (!detected && !newkey && !newmouse);
	
	free(axis);
	free(button);
	free(hat);
	
	return detected;
}

// compares relevant parts of joystick assignments for equality
bool joystick_assignment_cmp(const Joystick_assignment *a, const Joystick_assignment *b)
{
	if (a->type == b->type)
	{
		switch (a->type)
		{
		case NONE:
			return true;
		case AXIS:
			return (a->num == b->num) &&
			       (a->negative_axis == b->negative_axis);
		case BUTTON:
			return (a->num == b->num);
		case HAT:
			return (a->num == b->num) &&
			       (a->x_axis == b->x_axis) &&
			       (a->negative_axis == b->negative_axis);
		}
	}
	
	return false;
}
