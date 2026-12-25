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
#include "opentyr.h"

#include "config.h"
#include "debugmode.h"
#include "crashlog.h"
#include "devtools.h"
#include "extract.h"
#include "destruct.h"
#include "editship.h"
#include "episodes.h"
#include "file.h"
#include "font.h"
#include "fonthand.h"
#include "helptext.h"
#include "joystick.h"
#include "layer3d.h"
#include "models3d.h"
#include "jukebox.h"
#include "keyboard.h"
#include "loudness.h"
#include "mainint.h"
#include "mouse.h"
#include "mtrand.h"
#include "music_export.h"
#include "music_midi.h"
#include "network.h"
#include "nortsong.h"
#include "nortvars.h"
#include "opentyrian_version.h"
#include "palette.h"
#include "params.h"
#include "picload.h"
#include "rail.h"
#include "rogue.h"
#include "sprite.h"
#include "text_record.h"
#include "tyrian2.h"
#include "varz.h"
#include "vga256d.h"
#include "video.h"
#include "settings3d.h"
#include "voiceover.h"
#include "ui.h"
#include "video_scale.h"
#include "viewer.h"
#include "xmas.h"

#include <SDL3/SDL.h>

#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

const char *opentyrian_str = "OpenTyrian2000";
const char *opentyrian_version = OPENTYRIAN_VERSION;

static size_t getDisplayPickerItemsCount(void)
{
	int count = 0;
	SDL_free(SDL_GetDisplays(&count));
	return 1 + (size_t)count;
}

static const char *getDisplayPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	if (i == 0)
		return "Window";

	snprintf(buffer, bufferSize, "Display %d", (int)i);
	return buffer;
}

static size_t getScalerPickerItemsCount(void)
{
	return (size_t)scalers_count;
}

static const char *getScalerPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;

	return scalers[i].name;
}

static size_t getScalingModePickerItemsCount(void)
{
	return (size_t)ScalingMode_MAX;
}

static const char *getScalingModePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;

	return scaling_mode_names[i];
}

// Tyrian3D's settings (settings3d.h): pickers of the "3D" menu.
static size_t getTwoItemsCount(void)
{
	return 2;
}

static const char *getViewPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "3D" : "Original 2D";
}

static const char *getModelsPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "3D" : "Flat sprites";
}

static const char *getMusicPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? (music_midi_available() ? "SoundFont" : "SoundFont (none)") : "AdLib";
}

static size_t getSoundFontPickerItemsCount(void)
{
	return (size_t)SDL_max(music_midi_soundfont_count(), 1);
}

static const char *getSoundFontPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return music_midi_soundfont_count() > 0 ? music_midi_soundfont_name((int)i) : "None";
}

// The SoundFont the music plays through, as the picker's item.
static size_t soundfont_index(void)
{
	for (int i = 0; i < music_midi_soundfont_count(); ++i)
		if (SDL_strcasecmp(music_midi_soundfont_name(i), music_midi_soundfont()) == 0)
			return (size_t)i;
	return 0;
}

static const char *getMousePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "Direct" : "Original";
}

static const char *getHudPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "Modern" : "Classic";
}

static const char *getPlayfieldPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "Wide" : "Original";
}

static const char *getMenusPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "Modern" : "Classic";
}

static const char *getScreensPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "Fill" : "Integer";
}

static size_t getUiScalePickerItemsCount(void)
{
	return (size_t)settings3d_ui_scale_count();
}

static const char *getUiScalePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	snprintf(buffer, bufferSize, "%d%%", settings3d_ui_scale_value((int)i));
	return buffer;
}

static size_t getPointerPickerItemsCount(void)
{
	return (size_t)settings3d_pointer_count();
}

static const char *getPointerPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_pointer_name((int)i);
}

static const char *getOnOffPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "On" : "Off";
}

static const char *getSpecialPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "Auto" : "Click";
}

static size_t getAutofirePickerItemsCount(void)
{
	return S3D_AUTOFIRE_COUNT;
}

static const char *getAutofirePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_autofire_name((int)i);
}

static size_t getSidekickFirePickerItemsCount(void)
{
	return S3D_SIDEKICK_FIRE_COUNT;
}

static const char *getSidekickFirePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_sidekick_fire_name((int)i);
}

static size_t getCameraPickerItemsCount(void)
{
	return (size_t)settings3d_camera_count();
}

static const char *getCameraPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_camera_name((int)i);
}

// Tyrian3D: the Quality page's pickers (settings3d.h).
static size_t getRenderScalePickerItemsCount(void)
{
	return (size_t)settings3d_render_scale_count();
}

static const char *getRenderScalePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	return settings3d_render_scale_name((int)i, buffer, bufferSize);
}

static size_t getUpscalerPickerItemsCount(void)
{
	return S3D_UPSCALE_COUNT;
}

static const char *getUpscalerPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_upscaler_name((int)i);
}

static size_t getAaPickerItemsCount(void)
{
	return S3D_AA_COUNT;
}

static const char *getAaPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_aa_name((int)i);
}

static size_t getGlowPickerItemsCount(void)
{
	return 4;
}

static const char *getGlowPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_glow_name((int)i);
}

static size_t getFogPickerItemsCount(void)
{
	return 4;
}

static const char *getFogPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_fog_name((int)i);
}

// Tyrian3D: the Controller page's pickers (settings3d.h, joystick.c).
static size_t getPadButtonPickerItemsCount(void)
{
	return S3D_PAD_COUNT;
}

static const char *getPadButtonPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_pad_button_name((int)i);
}

static size_t getDeadzonePickerItemsCount(void)
{
	return (size_t)settings3d_deadzone_count();
}

static const char *getDeadzonePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	SDL_snprintf(buffer, bufferSize, "%d%%", settings3d_deadzone_value((int)i));
	return buffer;
}

static const char *getStickPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "Analog" : "Digital";
}

static size_t getPadSpeedPickerItemsCount(void)
{
	return 4;
}

static const char *getPadSpeedPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_pad_speed_name((int)i);
}

static const char *getCurvePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return i == 0 ? "Curve" : "Linear";
}

static size_t getRumblePickerItemsCount(void)
{
	return 4;
}

static const char *getRumblePickerItem(size_t i, char *buffer, size_t bufferSize)
{
	(void)buffer, (void)bufferSize;
	return settings3d_rumble_name((int)i);
}

// Tyrian3D: the level's own settings (the Game tab over a level): the original's speeds and detail levels, without their
// highlight marks. (The detail's secret wild level, W on its row, is shown but not in the list, as ever.)
static const char *plain_text(const char *text, char *buffer, size_t bufferSize)
{
	size_t n = 0;
	for (; *text != '\0' && n + 1 < bufferSize; ++text)
		if (*text != '~')
			buffer[n++] = *text;
	while (n > 0 && buffer[n - 1] == ' ')
		--n;
	buffer[n] = '\0';
	return buffer;
}

static size_t getGameSpeedPickerItemsCount(void)
{
	return 5;
}

static const char *getGameSpeedPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	return plain_text(gameSpeedText[MIN(i, 4)], buffer, bufferSize);
}

static size_t getDetailPickerItemsCount(void)
{
	return 4;
}

static const char *getDetailPickerItem(size_t i, char *buffer, size_t bufferSize)
{
	return plain_text(detailLevel[MIN(i, 5)], buffer, bufferSize);
}

static bool settings_menu(bool in_level);

void setupMenu(void)
{
	settings_menu(false);
}

bool levelOptionsMenu(void)
{
	SDL_Surface *const temp_surface = VGAScreen;
	VGAScreen = VGAScreenSeg;  // (side-effect of game_screen)
	joystick_level_menu = true;
	const bool quit = settings_menu(true);
	joystick_level_menu = false;
	VGAScreen = temp_surface;
	return quit;
}

/*
 * The settings: the main menu's, and over a level (in_level) the one menu its Esc, pause key and pad buttons open. Over
 * a level a page of its own comes first ("Game": back to it, its speed and detail, out of it) and what leaves the level
 * for another screen (Extras) is left out; the level stands still behind, bright on the pages whose changes it shows.
 * Until 2026-12-23 a level had a pause plate and a half set of options of its own (the user: one, with the main menu's
 * tabs). True: out of the level.
 */
static bool settings_menu(bool in_level)
{
	typedef enum
	{
		MENU_ITEM_NONE = 0,
		MENU_ITEM_DONE,
		MENU_ITEM_GRAPHICS,
		MENU_ITEM_SOUND,
		MENU_ITEM_JUKEBOX,
		MENU_ITEM_DESTRUCT,
		MENU_ITEM_DISPLAY,
		MENU_ITEM_SCALER,
		MENU_ITEM_SCALING_MODE,
		MENU_ITEM_MUSIC_VOLUME,
		MENU_ITEM_SOUND_VOLUME,
		MENU_ITEM_3D,
		MENU_ITEM_VIEW_3D,
		MENU_ITEM_MODELS,
		MENU_ITEM_SHADOWS,
		MENU_ITEM_EFFECTS,
		MENU_ITEM_CAMERA,
		MENU_ITEM_MUSIC_SYNTH,
		MENU_ITEM_MOUSE,
		MENU_ITEM_HUD,
		MENU_ITEM_PLAYFIELD,
		MENU_ITEM_DEBUG,
		MENU_ITEM_MENUS,
		MENU_ITEM_SCREENS,
		MENU_ITEM_UI_SCALE,
		MENU_ITEM_SOUNDFONT,
		MENU_ITEM_VOICES,  // Tyrian3D: the cubes and story texts read aloud (voiceover.h)
		MENU_ITEM_CUBE_AUTOPLAY,  // Tyrian3D: the store reads its cubes aloud as it opens
		MENU_ITEM_POINTER,  // Tyrian3D: the modern pointer's size
		MENU_ITEM_SSAO,  // Tyrian3D: the 3D view's ambient occlusion (render_gpu.c scene_ssao)
		MENU_ITEM_SHAKE,  // Tyrian3D: the 3D view shaking (p3d_shake)
		MENU_ITEM_AUTOFIRE,       // Tyrian3D: the guns firing by themselves (settings3d.autofire)
		MENU_ITEM_SIDEKICK_FIRE,  // Tyrian3D: charge sidekicks firing with the main fire (settings3d.sidekick_fire)
		MENU_ITEM_SPECIAL_AUTO,   // Tyrian3D: the special weapon firing again while fire is held (settings3d.special_auto)
		MENU_ITEM_DEBUG_KEYS,     // Tyrian3D: keys for trying levels out (settings3d.debug_keys)
		MENU_ITEM_QUALITY,        // Tyrian3D: the Quality page (the original menus' entry to it)
		MENU_ITEM_RENDER_SCALE,   // Tyrian3D: the Quality page's settings (settings3d.h)
		MENU_ITEM_UPSCALER,
		MENU_ITEM_AA,
		MENU_ITEM_SHARPEN,
		MENU_ITEM_GLOW,
		MENU_ITEM_FOG,
		MENU_ITEM_SHOW_FPS,       // Tyrian3D: the FPS counter (settings3d.show_fps)
		MENU_ITEM_CONTROLLER,     // Tyrian3D: the Controller page (the original menus' entry to it)
		MENU_ITEM_PAD_FIRE,       // Tyrian3D: the Controller page's settings, the six actions' buttons in their order
		MENU_ITEM_PAD_CHANGE_FIRE,
		MENU_ITEM_PAD_LEFT_SIDEKICK,
		MENU_ITEM_PAD_RIGHT_SIDEKICK,
		MENU_ITEM_PAD_MENU,
		MENU_ITEM_PAD_PAUSE,
		MENU_ITEM_PAD_DEADZONE,
		MENU_ITEM_PAD_ANALOG,
		MENU_ITEM_PAD_RUMBLE,
		MENU_ITEM_PAD_SPEED,
		MENU_ITEM_PAD_CURVE,
		MENU_ITEM_PAD_RESET,
		MENU_ITEM_KEY_UP,         // Tyrian3D: the Keyboard page, the keys in keySettings' order (KEY_SETTING_*)
		MENU_ITEM_KEY_DOWN,
		MENU_ITEM_KEY_LEFT,
		MENU_ITEM_KEY_RIGHT,
		MENU_ITEM_KEY_FIRE,
		MENU_ITEM_KEY_CHANGE_FIRE,
		MENU_ITEM_KEY_LEFT_SIDEKICK,
		MENU_ITEM_KEY_RIGHT_SIDEKICK,
		MENU_ITEM_KEYS_RESET,
		MENU_ITEM_KEYBOARD,       // Tyrian3D: the Keyboard page (the original menus' entry to it)
		MENU_ITEM_RETURN,         // Tyrian3D: over a level: back to it, its speed and detail, out of it
		MENU_ITEM_GAME_SPEED,
		MENU_ITEM_DETAIL,
		MENU_ITEM_QUIT_LEVEL,
	} MenuItemId;

	typedef enum
	{
		MENU_NONE = 0,
		MENU_SETUP,
		MENU_GRAPHICS,
		MENU_SOUND,
		MENU_3D,
		MENU_EXTRAS,  // Tyrian3D: the modern UI's tabs (setup_tabs): the main page's other items
		MENU_QUALITY,  // Tyrian3D: the 3D view's resolution, upscaling and costly effects
		MENU_CONTROLLER,  // Tyrian3D: a gamepad's buttons, stick and vibration
		MENU_KEYBOARD,    // Tyrian3D: the keys
		MENU_GAME,        // Tyrian3D: over a level: the modern UI's first tab
		MENU_LEVEL,       // Tyrian3D: over a level: the original menus' main page
	} MenuId;

	typedef struct
	{
		MenuItemId id;
		const char *name;
		const char *description;
		size_t (*getPickerItemsCount)(void);
		const char *(*getPickerItem)(size_t i, char *buffer, size_t bufferSize);
	} MenuItem;

	// Tyrian3D: an item's help line (the voices' says when there are none).
#define item_description(item) ((item)->id == MENU_ITEM_VOICES && !voiceover_installed() \
	                                ? "No voices installed: they go in data/voices (tools/voices)." : (item)->description)

	typedef struct
	{
		const char *header;
		MenuItem items[16];
	} Menu;

	static const Menu menus[] = {
		[MENU_SETUP] = {
			.header = "Settings",
			.items = {
				{ MENU_ITEM_GRAPHICS, "Graphics...", "Change the graphics settings." },
				{ MENU_ITEM_3D, "3D...", "Change the 3D settings." },
				{ MENU_ITEM_QUALITY, "Quality...", "The 3D view's resolution and its costly effects." },
				{ MENU_ITEM_CONTROLLER, "Controller...", "A gamepad's buttons, stick and vibration." },
				{ MENU_ITEM_KEYBOARD, "Keyboard...", "The keys that fly and fire." },
				{ MENU_ITEM_SOUND, "Sound...", "Change the sound settings." },
				{ MENU_ITEM_JUKEBOX, "Jukebox", "Listen to the music of Tyrian." },
				{ MENU_ITEM_DEBUG, "Debug Flight...", "Fly through any level without losing lives." },
				{ MENU_ITEM_DEBUG_KEYS, "Debug Keys:", "In any level: F9 invincible, - and = slower and faster.", getTwoItemsCount, getOnOffPickerItem },
				// { MENU_ITEM_DESTRUCT, "Destruct", "Play a bonus mini-game." },
				{ MENU_ITEM_DONE, "Done", "Return to the main menu." },
				{ -1 }
			},
		},
		[MENU_GRAPHICS] = {
			.header = "Graphics",
			.items = {
				{ MENU_ITEM_DISPLAY, "Display:", "Change the display mode.", getDisplayPickerItemsCount, getDisplayPickerItem },
				{ MENU_ITEM_SCALER, "Scaler:", "Change the pixel art scaling algorithm.", getScalerPickerItemsCount, getScalerPickerItem },
				{ MENU_ITEM_SCALING_MODE, "Scaling Mode:", "Change the scaling mode.", getScalingModePickerItemsCount, getScalingModePickerItem },
				{ MENU_ITEM_MENUS, "Menus:", "Menus in the new style over the 3D view, or the original screens.", getTwoItemsCount, getMenusPickerItem },
				{ MENU_ITEM_SCREENS, "Screens:", "The game's other screens fill the window's height, or in whole steps (Scaling Mode).", getTwoItemsCount, getScreensPickerItem },
				{ MENU_ITEM_UI_SCALE, "UI Scale:", "The size of the new menus and the HUD.", getUiScalePickerItemsCount, getUiScalePickerItem },
				{ MENU_ITEM_POINTER, "Pointer Size:", "The size of the mouse pointer.", getPointerPickerItemsCount, getPointerPickerItem },
				{ MENU_ITEM_DONE, "Done", "Return to the previous menu." },
				{ -1 }
			},
		},
		[MENU_3D] = {
			.header = "3D",
			.items = {
				{ MENU_ITEM_VIEW_3D, "View:", "Play in 3D or on the original screen.", getTwoItemsCount, getViewPickerItem },
				{ MENU_ITEM_MODELS, "Objects:", "Ships and enemies in 3D, or flat sprites.", getTwoItemsCount, getModelsPickerItem },
				{ MENU_ITEM_SHADOWS, "Shadows:", "Shadows of ships and enemies.", getTwoItemsCount, getOnOffPickerItem },
				{ MENU_ITEM_SSAO, "Ambient Occlusion:", "Soft shading where things meet and in hollows.", getTwoItemsCount, getOnOffPickerItem },
				{ MENU_ITEM_EFFECTS, "Effects:", "Explosion particles and glowing shots.", getTwoItemsCount, getOnOffPickerItem },
				{ MENU_ITEM_SHAKE, "Screen Shake:", "The view shakes at big blasts and hits.", getTwoItemsCount, getOnOffPickerItem },
				{ MENU_ITEM_CAMERA, "Camera:", "How the 3D camera looks at the playfield.", getCameraPickerItemsCount, getCameraPickerItem },
				{ MENU_ITEM_MOUSE, "Mouse:", "The ship moves as far as the mouse, or as in the original.", getTwoItemsCount, getMousePickerItem },
				{ MENU_ITEM_AUTOFIRE, "Autofire:", "Fires by itself; Smart: less while shields charge.",
				  getAutofirePickerItemsCount, getAutofirePickerItem },
				{ MENU_ITEM_SIDEKICK_FIRE, "Sidekicks:", "Charge sidekicks fire with the main fire: at full charge, rapidly, or on their key.",
				  getSidekickFirePickerItemsCount, getSidekickFirePickerItem },
				{ MENU_ITEM_SPECIAL_AUTO, "Specials:", "The special weapon fires whenever it's ready while fire is held, or a press each.",
				  getTwoItemsCount, getSpecialPickerItem },
				{ MENU_ITEM_HUD, "HUD:", "A few gauges over the playfield, or the original panel.", getTwoItemsCount, getHudPickerItem },
				{ MENU_ITEM_PLAYFIELD, "Playfield:", "Play in all the 3D view shows, or the original's screen.", getTwoItemsCount, getPlayfieldPickerItem },
				{ MENU_ITEM_DONE, "Done", "Return to the previous menu." },
				{ -1 }
			},
		},
		[MENU_QUALITY] = {
			.header = "Quality",
			.items = {
				{ MENU_ITEM_RENDER_SCALE, "Render Resolution:", "The 3D view's resolution: Auto lowers it above 1440 lines (4K), the upscaler makes up the rest.",
				  getRenderScalePickerItemsCount, getRenderScalePickerItem },
				{ MENU_ITEM_UPSCALER, "Upscaler:", "How the 3D view is scaled up to the screen: FSR 1 (sharpened), FSR 3 (temporal: sharper, steadier edges) or Lanczos.",
				  getUpscalerPickerItemsCount, getUpscalerPickerItem },
				{ MENU_ITEM_AA, "Anti-Aliasing:", "Smooth the models' edges: FSR 3 is temporal (steadiest), at any resolution, and upscales too.", getAaPickerItemsCount, getAaPickerItem },
				{ MENU_ITEM_SHARPEN, "Sharpening:", "Sharpen the 3D view where the upscaler doesn't.", getTwoItemsCount, getOnOffPickerItem },
				{ MENU_ITEM_GLOW, "Glow:", "Light from shots, fire and lava spreading over the playfield: Auto turns it off above 1440 lines (4K), where it costs most.",
				  getGlowPickerItemsCount, getGlowPickerItem },
				{ MENU_ITEM_FOG, "Fog:", "The clouds' lit fog and the explosions' smoke.", getFogPickerItemsCount, getFogPickerItem },
				{ MENU_ITEM_SHOW_FPS, "FPS Counter:", "The frames per second at the top left during a level.", getTwoItemsCount, getOnOffPickerItem },
				{ MENU_ITEM_DONE, "Done", "Return to the previous menu." },
				{ -1 }
			},
		},
		[MENU_CONTROLLER] = {
			.header = "Controller",
			.items = {
				{ MENU_ITEM_PAD_FIRE, "Fire:", "Press A (or click) and then the button that fires." },
				{ MENU_ITEM_PAD_CHANGE_FIRE, "Change Fire:", "Press A and then the button that changes the rear gun's mode." },
				{ MENU_ITEM_PAD_LEFT_SIDEKICK, "Left Sidekick:", "Press A and then the button that fires the left sidekick." },
				{ MENU_ITEM_PAD_RIGHT_SIDEKICK, "Right Sidekick:", "Press A and then the button that fires the right sidekick." },
				{ MENU_ITEM_PAD_MENU, "Menu:", "Press A and then the button that opens the menu during a level." },
				{ MENU_ITEM_PAD_PAUSE, "Pause:", "Press A and then the button that pauses the game." },
				{ MENU_ITEM_PAD_SPEED, "Stick Speed:", "How fast the ship goes with the stick pushed all the way.", getPadSpeedPickerItemsCount, getPadSpeedPickerItem },
				{ MENU_ITEM_PAD_CURVE, "Stick Response:", "Curve: fine control near the middle; Linear: as far as it's pushed.", getTwoItemsCount, getCurvePickerItem },
				{ MENU_ITEM_PAD_DEADZONE, "Stick Dead Zone:", "How far the left stick moves before the ship does.", getDeadzonePickerItemsCount, getDeadzonePickerItem },
				{ MENU_ITEM_PAD_ANALOG, "Stick Movement:", "Analog: the stick sets the ship's speed; Digital: full speed each way, as the d-pad.", getTwoItemsCount, getStickPickerItem },
				{ MENU_ITEM_PAD_RUMBLE, "Vibration:", "The gamepad shakes at big blasts and hits.", getRumblePickerItemsCount, getRumblePickerItem },
				{ MENU_ITEM_PAD_RESET, "Reset to Defaults", "The buttons and the stick as they came." },
				{ MENU_ITEM_DONE, "Done", "Return to the previous menu." },
				{ -1 }
			},
		},
		[MENU_KEYBOARD] = {
			.header = "Keyboard",
			.items = {
				{ MENU_ITEM_KEY_UP, "Up:", "Press Enter (or click) and then the key that flies up." },
				{ MENU_ITEM_KEY_DOWN, "Down:", "Press Enter and then the key that flies down." },
				{ MENU_ITEM_KEY_LEFT, "Left:", "Press Enter and then the key that flies left." },
				{ MENU_ITEM_KEY_RIGHT, "Right:", "Press Enter and then the key that flies right." },
				{ MENU_ITEM_KEY_FIRE, "Fire:", "Press Enter and then the key that fires." },
				{ MENU_ITEM_KEY_CHANGE_FIRE, "Change Fire:", "Press Enter and then the key that changes the rear gun's mode." },
				{ MENU_ITEM_KEY_LEFT_SIDEKICK, "Left Sidekick:", "Press Enter and then the key that fires the left sidekick." },
				{ MENU_ITEM_KEY_RIGHT_SIDEKICK, "Right Sidekick:", "Press Enter and then the key that fires the right sidekick." },
				{ MENU_ITEM_KEYS_RESET, "Reset to Defaults", "The keys as they came: the arrows, Space, Enter, Ctrl and Alt." },
				{ MENU_ITEM_DONE, "Done", "Return to the previous menu." },
				{ -1 }
			},
		},
		[MENU_SOUND] = {
			.header = "Sound",
			.items = {
				{ MENU_ITEM_MUSIC_VOLUME, "Music Volume", "Change volume with the left/right arrow keys." },
				{ MENU_ITEM_SOUND_VOLUME, "Sound Volume", "Change volume with the left/right arrow keys." },
				{ MENU_ITEM_VOICES, "Voices", "Cubes and story texts read aloud, their part of the Sound Volume: left/right, Enter on or off." },
				{ MENU_ITEM_CUBE_AUTOPLAY, "Cube Autoplay:", "Data cubes are read aloud as they're picked up, and in the store.", getTwoItemsCount, getOnOffPickerItem },
				{ MENU_ITEM_MUSIC_SYNTH, "Music:", "The music as MIDI through a SoundFont, or on the AdLib chip.", getTwoItemsCount, getMusicPickerItem },
				{ MENU_ITEM_SOUNDFONT, "SoundFont:", "The instruments the music plays on: the SoundFonts in data/soundfonts.", getSoundFontPickerItemsCount, getSoundFontPickerItem },
				{ MENU_ITEM_DONE, "Done", "Return to the previous menu." },
				{ -1 }
			},
		},
#define LEVEL_ITEM_RETURN { MENU_ITEM_RETURN, "Return to Game", "Back to the level, which waits as it was." }
#define LEVEL_ITEM_SPEED { MENU_ITEM_GAME_SPEED, "Game Speed:", "How fast the game goes.", getGameSpeedPickerItemsCount, getGameSpeedPickerItem }
#define LEVEL_ITEM_DETAIL { MENU_ITEM_DETAIL, "Detail Level:", "The original's detail: its water, blur and light effects.", \
	                            getDetailPickerItemsCount, getDetailPickerItem }
#define LEVEL_ITEM_QUIT { MENU_ITEM_QUIT_LEVEL, "Quit Level", "Leave the level." }
		[MENU_GAME] = {
			.header = "Game",
			.items = {
				LEVEL_ITEM_RETURN,
				LEVEL_ITEM_SPEED,
				LEVEL_ITEM_DETAIL,
				LEVEL_ITEM_QUIT,
				{ -1 }
			},
		},
		[MENU_LEVEL] = {
			.header = "Options",
			.items = {
				LEVEL_ITEM_RETURN,
				{ MENU_ITEM_GRAPHICS, "Graphics...", "Change the graphics settings." },
				{ MENU_ITEM_3D, "3D...", "Change the 3D settings." },
				{ MENU_ITEM_QUALITY, "Quality...", "The 3D view's resolution and its costly effects." },
				{ MENU_ITEM_CONTROLLER, "Controller...", "A gamepad's buttons, stick and vibration." },
				{ MENU_ITEM_KEYBOARD, "Keyboard...", "The keys that fly and fire." },
				{ MENU_ITEM_SOUND, "Sound...", "Change the sound settings." },
				LEVEL_ITEM_SPEED,
				LEVEL_ITEM_DETAIL,
				LEVEL_ITEM_QUIT,
				{ -1 }
			},
		},
		[MENU_EXTRAS] = {
			.header = "Extras",
			.items = {
				{ MENU_ITEM_JUKEBOX, "Jukebox", "Listen to the music of Tyrian." },
				{ MENU_ITEM_DEBUG, "Debug Flight", "Fly through any level without losing lives." },
				{ MENU_ITEM_DEBUG_KEYS, "Debug Keys:", "In any level: F9 invincible, - and = slower and faster.", getTwoItemsCount, getOnOffPickerItem },
				{ MENU_ITEM_DONE, "Done", "Return to the main menu." },
				{ -1 }
			},
		},
	};
	// Tyrian3D: with the modern UI the pages are tabs across the top (Tab, Shift+Tab, Page Up/Down or a click
	// switch them; Esc and Done leave the settings); the original's main page is left out, its other items
	// are the Extras tab.
	static const MenuId main_tabs[] = { MENU_GRAPHICS, MENU_3D, MENU_QUALITY, MENU_CONTROLLER, MENU_KEYBOARD, MENU_SOUND, MENU_EXTRAS };
	static const MenuId level_tabs[] = { MENU_GAME, MENU_GRAPHICS, MENU_3D, MENU_QUALITY, MENU_CONTROLLER, MENU_KEYBOARD, MENU_SOUND };
	const MenuId *const setup_tabs = in_level ? level_tabs : main_tabs;
	const size_t setup_tab_count = in_level ? COUNTOF(level_tabs) : COUNTOF(main_tabs);
	const MenuId root = in_level ? MENU_LEVEL : MENU_SETUP;  // (the original menus' main page)

	// Tyrian3D: Debug Flight and Debug Keys only behind the developer's switch (debug_dev_mode: TYR3D_DEV=1, or while
	// the debug keys are on, so they can be turned off), the project review, 2026-12-03.
	Menu shown[COUNTOF(menus)];
	// (The game's speed and detail do nothing to a level flown on the rail.)
	const bool dev = debug_dev_mode(), rail = in_level && rail_active();
	for (size_t m = 0; m < COUNTOF(menus); ++m)
	{
		shown[m] = menus[m];
		size_t n = 0;
		for (size_t i = 0; menus[m].items[i].id != (MenuItemId)-1; ++i)
		{
			const MenuItemId id = menus[m].items[i].id;
			if ((dev || (id != MENU_ITEM_DEBUG && id != MENU_ITEM_DEBUG_KEYS)) &&
			    !(rail && (id == MENU_ITEM_GAME_SPEED || id == MENU_ITEM_DETAIL)))
				shown[m].items[n++] = menus[m].items[i];
		}
		shown[m].items[n].id = (MenuItemId)-1;
	}

	char buffer[100];

	if (shopSpriteSheet.data == NULL)
		JE_loadCompShapes(&shopSpriteSheet, '1');  // need mouse pointer sprites

	bool restart = true;

	MenuId menuParents[COUNTOF(menus)] = { MENU_NONE };
	size_t selectedMenuItemIndexes[COUNTOF(menus)] = { 0 };
	MenuId currentMenu = root;
	bool quit_level = false;
	MenuItemId currentPicker = MENU_ITEM_NONE;
	MenuItemId capturing = MENU_ITEM_NONE;  // Tyrian3D: a binding waiting for its key or button (the Controller and Keyboard pages)
	size_t pickerSelectedIndex = 0;

	const int xCenter = in_level ? 264 / 2 : 320 / 2;  // (over a level, over its playfield)
	const int yMenuHeader = 4;
	const int xMenuItem = in_level ? 14 : 45;
	const int xMenuItemName = xMenuItem;
	const int wMenuItemName = 135;
	const int xMenuItemValue = xMenuItemName + wMenuItemName;
	const int wMenuItemValue = 95;
	const int wMenuItem = wMenuItemName + wMenuItemValue;
	int yMenuItems = 37;
	int dyMenuItems = 21;  // (higher up and closer on the long 3D page)
	const int hMenuItem = 13;

	for (; ; )
	{
		if (restart && in_level)
		{
			// (The level as it stands, its playfield darkened: twice, so the original menus read over it. Its panel is
			// left as it is: by it the 3D view knows the screen as still the level's, video.c backdrop_holds.)
			text_records_forget();
			JE_barShade(VGAScreen, 0, 0, 262, 199);
			JE_barShade(VGAScreen, 0, 0, 262, 199);
			memcpy(VGAScreen2->pixels, VGAScreen->pixels, (size_t)VGAScreen2->pitch * VGAScreen2->h);
		}
		else if (restart)
		{
			JE_loadPic(VGAScreen2, 2, false);
			fill_rectangle_wh(VGAScreen2, 0, 192, 320, 8, 0);
		}

		// Restore background.
		memcpy(VGAScreen->pixels, VGAScreen2->pixels, (size_t)VGAScreen->pitch * VGAScreen->h);

		// Tyrian3D: the pages as tabs (the modern UI), or the original's main page and its sub-pages.
		const bool tabbed = ui_modern();
		if (tabbed && currentMenu == root)
			currentMenu = setup_tabs[0];
		else if (!tabbed && (currentMenu == MENU_EXTRAS || currentMenu == MENU_GAME))
			currentMenu = root;
		for (size_t t = 0; t < setup_tab_count; ++t)
			menuParents[setup_tabs[t]] = tabbed ? MENU_NONE : root;
		int tab_index = -1;
		for (size_t t = 0; t < setup_tab_count; ++t)
			if (setup_tabs[t] == currentMenu)
				tab_index = (int)t;

		const Menu *menu = &shown[currentMenu];
		const bool dense = currentMenu == MENU_3D || currentMenu == MENU_CONTROLLER;
		const bool closer = currentMenu == MENU_KEYBOARD || currentMenu == MENU_LEVEL;
		yMenuItems = dense ? 26 : 37;
		dyMenuItems = currentMenu == MENU_3D ? 11 : dense ? 12 : closer ? 15 : 21;

		// Draw header.
		draw_font_hv_shadow(VGAScreen, xCenter, yMenuHeader, menu->header, large_font, centered, 15, -3, false, 2);

		int yPicker = 0;
		const int dyPickerItem = 15;
		const int dyPickerItemPadding = 2;
		const int hPickerItem = dyPickerItem - dyPickerItemPadding;

		size_t *const selectedMenuItemIndex = &selectedMenuItemIndexes[currentMenu];
		const MenuItem *const menuItems = menu->items;

		// Draw menu items.

		size_t menuItemsCount = 0;
		static char values[16][48];  // Tyrian3D: each item's value as drawn (the modern UI's, ui.h)
		for (size_t i = 0; menuItems[i].id != (MenuItemId)-1; ++i)
		{
			menuItemsCount += 1;
			if (i < COUNTOF(values))
				values[i][0] = '\0';

			const MenuItem *const menuItem = &menuItems[i];

			const int y = yMenuItems + dyMenuItems * i;

			const bool selected = i == *selectedMenuItemIndex;
			const bool disabled = currentPicker != MENU_ITEM_NONE && !selected;

			if (selected)
				yPicker = y;

			const char *const name = menuItem->name;

			draw_font_hv_shadow(VGAScreen, xMenuItemName, y, name, normal_font, left_aligned, 15, -3 + (selected ? 2 : 0) + (disabled ? -4 : 0), false, 2);

			switch (menuItem->id)
			{
			case MENU_ITEM_DISPLAY:;
				const char *value = "Window";
				if (fullscreen_display >= 0)
				{
					snprintf(buffer, sizeof(buffer), "Display %d", fullscreen_display + 1);
					value = buffer;
				}

				draw_font_hv_shadow(VGAScreen, xMenuItemValue, y, value, normal_font, left_aligned, 15, -3 + (selected ? 2 : 0) + (disabled ? -4 : 0), false, 2);
				SDL_strlcpy(values[i], value, sizeof(values[i]));
				break;

			case MENU_ITEM_SCALER:
				draw_font_hv_shadow(VGAScreen, xMenuItemValue, y, scalers[scaler].name, normal_font, left_aligned, 15, -3 + (selected ? 2 : 0) + (disabled ? -4 : 0), false, 2);
				SDL_strlcpy(values[i], scalers[scaler].name, sizeof(values[i]));
				break;

			case MENU_ITEM_SCALING_MODE:
				draw_font_hv_shadow(VGAScreen, xMenuItemValue, y, scaling_mode_names[scaling_mode], normal_font, left_aligned, 15, -3 + (selected ? 2 : 0) + (disabled ? -4 : 0), false, 2);
				SDL_strlcpy(values[i], scaling_mode_names[scaling_mode], sizeof(values[i]));
				break;

			case MENU_ITEM_VIEW_3D:
			case MENU_ITEM_MODELS:
			case MENU_ITEM_SHADOWS:
			case MENU_ITEM_SSAO:
			case MENU_ITEM_SHAKE:
			case MENU_ITEM_EFFECTS:
			case MENU_ITEM_CAMERA:
			case MENU_ITEM_MUSIC_SYNTH:
			case MENU_ITEM_MOUSE:
			case MENU_ITEM_AUTOFIRE:
			case MENU_ITEM_SIDEKICK_FIRE:
			case MENU_ITEM_SPECIAL_AUTO:
			case MENU_ITEM_HUD:
			case MENU_ITEM_PLAYFIELD:
			case MENU_ITEM_MENUS:
			case MENU_ITEM_SCREENS:
			case MENU_ITEM_UI_SCALE:
			case MENU_ITEM_POINTER:
			case MENU_ITEM_CUBE_AUTOPLAY:
			case MENU_ITEM_DEBUG_KEYS:
			case MENU_ITEM_SOUNDFONT:
			case MENU_ITEM_RENDER_SCALE:
			case MENU_ITEM_UPSCALER:
			case MENU_ITEM_AA:
			case MENU_ITEM_SHARPEN:
			case MENU_ITEM_GLOW:
			case MENU_ITEM_FOG:
			case MENU_ITEM_SHOW_FPS:
			case MENU_ITEM_PAD_SPEED:
			case MENU_ITEM_PAD_CURVE:
			case MENU_ITEM_PAD_DEADZONE:
			case MENU_ITEM_PAD_ANALOG:
			case MENU_ITEM_PAD_RUMBLE:
			case MENU_ITEM_GAME_SPEED:
			case MENU_ITEM_DETAIL:
			{
				const size_t choice =
					menuItem->id == MENU_ITEM_GAME_SPEED ? (size_t)(gameSpeed - 1) :
					menuItem->id == MENU_ITEM_DETAIL ? (size_t)(processorType - 1) :
					menuItem->id == MENU_ITEM_PAD_SPEED ? (size_t)settings3d.pad_speed :
					menuItem->id == MENU_ITEM_PAD_CURVE ? !settings3d.pad_curve :
					menuItem->id == MENU_ITEM_PAD_DEADZONE ? (size_t)settings3d_deadzone_index(settings3d.pad_deadzone) :
					menuItem->id == MENU_ITEM_PAD_ANALOG ? !settings3d.pad_analog :
					menuItem->id == MENU_ITEM_PAD_RUMBLE ? (size_t)settings3d.pad_rumble :
					menuItem->id == MENU_ITEM_RENDER_SCALE ? (size_t)settings3d_render_scale_index(settings3d.render_scale) :
					menuItem->id == MENU_ITEM_UPSCALER ? (size_t)settings3d.upscaler :
					menuItem->id == MENU_ITEM_AA ? (size_t)settings3d.anti_aliasing :
					menuItem->id == MENU_ITEM_SHARPEN ? !settings3d.sharpen :
					menuItem->id == MENU_ITEM_GLOW ? (size_t)settings3d.glow :
					menuItem->id == MENU_ITEM_FOG ? (size_t)settings3d.fog :
					menuItem->id == MENU_ITEM_SHOW_FPS ? !settings3d.show_fps :
					menuItem->id == MENU_ITEM_SOUNDFONT ? soundfont_index() :
					menuItem->id == MENU_ITEM_AUTOFIRE ? (size_t)settings3d.autofire :
					menuItem->id == MENU_ITEM_SIDEKICK_FIRE ? (size_t)settings3d.sidekick_fire :
					menuItem->id == MENU_ITEM_SPECIAL_AUTO ? !settings3d.special_auto :
					menuItem->id == MENU_ITEM_MENUS ? !settings3d.menus_modern :
					menuItem->id == MENU_ITEM_SCREENS ? !settings3d.screens_fill :
					menuItem->id == MENU_ITEM_UI_SCALE ? (size_t)settings3d_ui_scale_index(settings3d.ui_scale) :
					menuItem->id == MENU_ITEM_POINTER ? (size_t)settings3d_pointer_index(settings3d.pointer_size) :
					menuItem->id == MENU_ITEM_CUBE_AUTOPLAY ? !settings3d.cube_autoplay :
					menuItem->id == MENU_ITEM_DEBUG_KEYS ? !settings3d.debug_keys :
					menuItem->id == MENU_ITEM_PLAYFIELD ? !settings3d.playfield_wide :
					menuItem->id == MENU_ITEM_HUD ? !settings3d.hud_modern :
					menuItem->id == MENU_ITEM_MUSIC_SYNTH ? !settings3d.music_midi :
					menuItem->id == MENU_ITEM_MOUSE ? !settings3d.mouse_direct :
					menuItem->id == MENU_ITEM_VIEW_3D ? !settings3d.view_3d :
					menuItem->id == MENU_ITEM_MODELS ? !settings3d.models :
					menuItem->id == MENU_ITEM_SHADOWS ? !settings3d.shadows :
					menuItem->id == MENU_ITEM_SSAO ? !settings3d.ssao :
					menuItem->id == MENU_ITEM_SHAKE ? !settings3d.shake :
					menuItem->id == MENU_ITEM_EFFECTS ? !settings3d.effects : (size_t)settings3d.camera;
				const char *value = menuItem->getPickerItem(choice, buffer, sizeof(buffer));
				draw_font_hv_shadow(VGAScreen, xMenuItemValue, y, value, normal_font, left_aligned, 15, -3 + (selected ? 2 : 0) + (disabled ? -4 : 0), false, 2);
				SDL_strlcpy(values[i], value, sizeof(values[i]));
				break;
			}

			case MENU_ITEM_PAD_FIRE:
			case MENU_ITEM_PAD_CHANGE_FIRE:
			case MENU_ITEM_PAD_LEFT_SIDEKICK:
			case MENU_ITEM_PAD_RIGHT_SIDEKICK:
			case MENU_ITEM_PAD_MENU:
			case MENU_ITEM_PAD_PAUSE:
			case MENU_ITEM_KEY_UP:
			case MENU_ITEM_KEY_DOWN:
			case MENU_ITEM_KEY_LEFT:
			case MENU_ITEM_KEY_RIGHT:
			case MENU_ITEM_KEY_FIRE:
			case MENU_ITEM_KEY_CHANGE_FIRE:
			case MENU_ITEM_KEY_LEFT_SIDEKICK:
			case MENU_ITEM_KEY_RIGHT_SIDEKICK:
			{
				// Tyrian3D: a binding (the Controller and Keyboard pages), "..." while it waits for the press
				const bool pad = menuItem->id <= MENU_ITEM_PAD_PAUSE;
				const char *value = capturing == menuItem->id ? (pad ? "Press a button..." : "Press a key...")
				                  : pad ? settings3d_pad_button_name(settings3d.pad_button[menuItem->id - MENU_ITEM_PAD_FIRE])
				                        : SDL_GetScancodeName(keySettings[menuItem->id - MENU_ITEM_KEY_UP]);
				draw_font_hv_shadow(VGAScreen, xMenuItemValue, y, value, normal_font, left_aligned, 15, -3 + (selected ? 2 : 0), false, 2);
				SDL_strlcpy(values[i], value, sizeof(values[i]));
				break;
			}

			case MENU_ITEM_MUSIC_VOLUME:
				JE_barDrawShadow(VGAScreen, xMenuItemValue, y, 1, music_disabled ? 170 : 174, (tyrMusicVolume + 4) / 8, 2, 10);
				JE_rectangle(VGAScreen, xMenuItemValue - 2, y - 2, xMenuItemValue + 96, y + 11, 242);
				break;

			case MENU_ITEM_SOUND_VOLUME:
				JE_barDrawShadow(VGAScreen, xMenuItemValue, y, 1, samples_disabled ? 170 : 174, (fxVolume + 4) / 8, 2, 10);
				JE_rectangle(VGAScreen, xMenuItemValue - 2, y - 2, xMenuItemValue + 96, y + 11, 242);
				break;

			case MENU_ITEM_VOICES:
				JE_barDrawShadow(VGAScreen, xMenuItemValue, y, 1, settings3d.voices && voiceover_installed() ? 174 : 170,
				                 (settings3d.voice_volume + 4) / 8, 2, 10);
				JE_rectangle(VGAScreen, xMenuItemValue - 2, y - 2, xMenuItemValue + 96, y + 11, 242);
				break;

			default:
				break;
			}
		}

		// Draw status text.
		JE_textShade(VGAScreen, xMenuItemName, 190, item_description(&menuItems[*selectedMenuItemIndex]), 15, 4, PART_SHADE);

		// Draw picker box and items.

		if (currentPicker != MENU_ITEM_NONE)
		{
			const MenuItem *selectedMenuItem = &menuItems[*selectedMenuItemIndex];
			const size_t pickerItemsCount = selectedMenuItem->getPickerItemsCount();

			const int hPicker = dyPickerItem * pickerItemsCount - dyPickerItemPadding;
			yPicker = MIN(yPicker, 200 - 10 - (hPicker + 5 + 2));

			JE_rectangle(VGAScreen, xMenuItemValue - 5, yPicker- 3, xMenuItemValue + wMenuItemValue + 5 - 1, yPicker + hPicker + 3 - 1, 248);
			JE_rectangle(VGAScreen, xMenuItemValue - 4, yPicker- 4, xMenuItemValue + wMenuItemValue + 4 - 1, yPicker + hPicker + 4 - 1, 250);
			JE_rectangle(VGAScreen, xMenuItemValue - 3, yPicker- 5, xMenuItemValue + wMenuItemValue + 3 - 1, yPicker + hPicker + 5 - 1, 248);
			fill_rectangle_wh(VGAScreen, xMenuItemValue - 2, yPicker - 2, wMenuItemValue + 2 + 2, hPicker + 2 + 2, 224);

			for (size_t i = 0; i < pickerItemsCount; ++i)
			{
				const int y = yPicker + dyPickerItem * (int)i;

				const bool selected = i == pickerSelectedIndex;

				const char *value = selectedMenuItem->getPickerItem(i, buffer, sizeof buffer);

				draw_font_hv_shadow(VGAScreen, xMenuItemValue, y, value, normal_font, left_aligned, 15, -3 + (selected ? 2 : 0), false, 2);
			}
		}

		// Tyrian3D: the page as it shows, for the modern UI (ui.h): each item where the original takes the
		// mouse on its name and its value (the volumes' bars and the pickers that open from their values;
		// the others' rows act as their names do), the open picker's choices.
		{
			const bool over_rail = in_level && rail_active();  // (its scene behind them, not a level's 3D view)
			UIMenu *ui = ui_menu_begin(in_level && !over_rail ? UI_SCREEN_LEVEL_MENU : UI_SCREEN_SETUP,
			                           tabbed && tab_index >= 0 ? (in_level ? "Options" : "Settings") : menu->header);
			if (currentMenu != root && !(tabbed && tab_index >= 0))
				SDL_strlcpy(ui->crumb, "SETTINGS", sizeof(ui->crumb));
			else if (in_level)
			{
				plain_text(levelName, ui->crumb, sizeof(ui->crumb));
				SDL_strupr(ui->crumb);
			}
			// (The pages whose changes the level behind shows: beside it, and it bright.)
			ui->over_rail = over_rail;
			ui->preview = in_level && !over_rail && (currentMenu == MENU_3D || currentMenu == MENU_QUALITY);
			if (tabbed && tab_index >= 0)
			{
				ui->paging.count = (int)setup_tab_count;
				ui->paging.index = tab_index;
				ui->paging.tabs_click = currentPicker == MENU_ITEM_NONE;
				for (size_t t = 0; t < setup_tab_count; ++t)
				{
					SDL_strlcpy(ui->paging.tab[t], shown[setup_tabs[t]].header, sizeof(ui->paging.tab[t]));
					size_t n = 0;
					while (shown[setup_tabs[t]].items[n].id != (MenuItemId)-1)
						++n;
					ui->rows = SDL_max(ui->rows, (int)n);
				}
			}
			for (size_t i = 0; i < menuItemsCount && i < COUNTOF(values); ++i)
			{
				const MenuItem *menuItem = &menuItems[i];
				const int y = yMenuItems + dyMenuItems * (int)i;
				const bool bar = menuItem->id == MENU_ITEM_MUSIC_VOLUME || menuItem->id == MENU_ITEM_SOUND_VOLUME ||
				                 menuItem->id == MENU_ITEM_VOICES;
				const bool choice = menuItem->getPickerItem != NULL;
				UIItem *item = ui_menu_add(ui, bar ? UI_ITEM_BAR : choice ? UI_ITEM_CHOICE : UI_ITEM_ACTION, menuItem->name,
				                           xMenuItemName, y, wMenuItemName, hMenuItem);
				SDL_strlcpy(item->value, values[i], sizeof(item->value));
				item->capturing = capturing == menuItem->id;
				SDL_strlcpy(item->hint, item_description(menuItem), sizeof(item->hint));
				const bool value_acts = bar || menuItem->id == MENU_ITEM_DISPLAY || menuItem->id == MENU_ITEM_SCALER ||
				                        menuItem->id == MENU_ITEM_SCALING_MODE;
				if (value_acts)
					item->hit_value = (SDL_Rect){ xMenuItemValue, y, wMenuItemValue, hMenuItem };
				if (menuItem->id == MENU_ITEM_VOICES)
				{
					item->bar = settings3d.voice_volume / 255.0f;
					item->muted = !settings3d.voices || !voiceover_installed();
				}
				else if (bar)
				{
					const bool music = menuItem->id == MENU_ITEM_MUSIC_VOLUME;
					item->bar = (music ? tyrMusicVolume : fxVolume) / 255.0f;
					item->muted = music ? music_disabled : samples_disabled;
				}
			}
			ui->selected = (int)*selectedMenuItemIndex;
			if (currentPicker != MENU_ITEM_NONE)
			{
				const MenuItem *selectedMenuItem = &menuItems[*selectedMenuItemIndex];
				const size_t pickerItemsCount = selectedMenuItem->getPickerItemsCount();
				for (size_t i = 0; i < pickerItemsCount && i < UI_PICKER_ITEMS; ++i)
				{
					SDL_strlcpy(ui->picker[i], selectedMenuItem->getPickerItem(i, buffer, sizeof(buffer)), sizeof(ui->picker[i]));
					ui->picker_hit[i] = (SDL_Rect){ xMenuItemValue, yPicker + dyPickerItem * (int)i, wMenuItemValue, hPickerItem };
				}
				ui->picker_count = (int)SDL_min(pickerItemsCount, (size_t)UI_PICKER_ITEMS);
				ui->picker_selected = (int)pickerSelectedIndex;
			}
			ui_menu_publish(ui, VGAScreen, VGAScreen2);
		}

		if (restart)
		{
			mouseCursor = MOUSE_POINTER_NORMAL;

			if (!in_level)
				fade_palette(colors, 10, 0, 255);

			restart = false;
		}

		service_SDL_events(true);

		JE_mouseStart();
		JE_showVGA();
		JE_mouseReplace();

		bool mouseMoved = false;
		int oldFullscreenDisplay = fullscreen_display;
		int captured_button = -1;
		do
		{
			SDL_Delay(16);

			Uint16 oldMouseX = mouse_x;
			Uint16 oldMouseY = mouse_y;

			// (Tyrian3D: a gamepad binding waits for a gamepad's button, not the keys its buttons stand for)
			const bool pad_capture = capturing >= MENU_ITEM_PAD_FIRE && capturing <= MENU_ITEM_PAD_PAUSE;
			if (pad_capture)
				poll_joysticks();
			else
				push_joysticks_as_keyboard();
			service_SDL_events(false);
			if (in_level)
				NETWORK_KEEP_ALIVE();
			if (pad_capture && (captured_button = joystick_take_pad_button(false)) >= 0)
				break;

			mouseMoved = mouse_x != oldMouseX || mouse_y != oldMouseY;
		} while (!(newkey || newmouse || mouseMoved || fullscreen_display != oldFullscreenDisplay));

		// Tyrian3D: a binding's press (or Esc, a click: none).
		if (capturing != MENU_ITEM_NONE)
		{
			if (mouseMoved && !newkey && !newmouse && captured_button < 0)
				continue;  // (the pointer moving: still waiting)
			if (capturing <= MENU_ITEM_PAD_PAUSE)
			{
				const int a = capturing - MENU_ITEM_PAD_FIRE;
				if (captured_button >= 0)
				{
					// (a button another action has: the two swap)
					for (int b = 0; b < 6; ++b)
						if (b != a && settings3d.pad_button[b] == captured_button)
							settings3d.pad_button[b] = settings3d.pad_button[a];
					settings3d.pad_button[a] = captured_button;
					settings3d_changed(S3D_CONTROLLER);
					JE_playSampleNum(S_CLICK);
				}
			}
			else if (newkey && lastkey_scan != SDL_SCANCODE_ESCAPE)
			{
				const int k = capturing - MENU_ITEM_KEY_UP;
				if (lastkey_scan == SDL_SCANCODE_F11 || lastkey_scan == SDL_SCANCODE_P)
					JE_playSampleNum(S_SPRING);  // (the gamma's and pause's: kept, as the original keeps them)
				else
				{
					for (size_t b = 0; b < COUNTOF(keySettings); ++b)
						if ((int)b != k && keySettings[b] == lastkey_scan)
							keySettings[b] = keySettings[k];
					keySettings[k] = lastkey_scan;
					JE_playSampleNum(S_CLICK);
				}
			}
			capturing = MENU_ITEM_NONE;
			captured_button = -1;
			newkey = newmouse = false;
			JE_wipeKey();
			continue;
		}

		// Tyrian3D: a tab clicked (the modern UI's own), or Tab, Shift+Tab, Page Up/Down: another page.
		if (tabbed && tab_index >= 0 && currentPicker == MENU_ITEM_NONE)
		{
			int to = ui_take_press() - UI_ACTION_PAGE;
			const int n = (int)setup_tab_count;
			if (to < 0 || to >= n)
				to = -1;
			if (to < 0 && newkey && (lastkey_scan == SDL_SCANCODE_TAB || lastkey_scan == SDL_SCANCODE_PAGEDOWN ||
			                         lastkey_scan == SDL_SCANCODE_PAGEUP))
			{
				const bool back = lastkey_scan == SDL_SCANCODE_PAGEUP || (SDL_GetModState() & SDL_KMOD_SHIFT) != 0;
				to = (tab_index + (back ? n - 1 : 1)) % n;
				newkey = false;
			}
			if (to >= 0 && to != tab_index)
			{
				JE_playSampleNum(S_CURSOR);
				currentMenu = setup_tabs[to];
				continue;
			}
		}

		if (currentPicker == MENU_ITEM_NONE)
		{
			// Handle menu item interaction.

			bool action = false;

			if (mouseMoved || newmouse)
			{
				// Find menu item name or value that was hovered or clicked.
				if (mouse_x >= xMenuItem && mouse_x < xMenuItem + wMenuItem)
				{
					for (size_t i = 0; i < menuItemsCount; ++i)
					{
						const int yMenuItem = yMenuItems + dyMenuItems * i;
						if (mouse_y >= yMenuItem && mouse_y < yMenuItem + hMenuItem)
						{
							if (*selectedMenuItemIndex != i)
							{
								JE_playSampleNum(S_CURSOR);

								*selectedMenuItemIndex = i;
							}

							if (newmouse && lastmouse_but == SDL_BUTTON_LEFT &&
							    lastmouse_y >= yMenuItem && lastmouse_y < yMenuItem + hMenuItem)
							{
								// Act on menu item via name.
								if (lastmouse_x >= xMenuItemName && lastmouse_x < xMenuItemName + wMenuItemName)
								{
									action = true;
								}

								// Act on menu item via value.
								else if (lastmouse_x >= xMenuItemValue && lastmouse_x < xMenuItemValue + wMenuItemValue)
								{
									switch (menuItems[*selectedMenuItemIndex].id)
									{
									case MENU_ITEM_DISPLAY:
									case MENU_ITEM_SCALER:
									case MENU_ITEM_SCALING_MODE:
									{
										action = true;
										break;
									}
									case MENU_ITEM_MUSIC_VOLUME:
									{
										JE_playSampleNum(S_CURSOR);

										int value = (lastmouse_x - xMenuItemValue) * 255 / (wMenuItemValue - 1);
										tyrMusicVolume = MIN(MAX(0, value), 255);

										set_volume(tyrMusicVolume, fxVolume);
										break;
									}
									case MENU_ITEM_SOUND_VOLUME:
									{
										int value = (lastmouse_x - xMenuItemValue) * 255 / (wMenuItemValue - 1);
										fxVolume = MIN(MAX(0, value), 255);

										set_volume(tyrMusicVolume, fxVolume);

										JE_playSampleNum(S_CURSOR);
										break;
									}
									case MENU_ITEM_VOICES:
									{
										JE_playSampleNum(S_CURSOR);

										int value = (lastmouse_x - xMenuItemValue) * 255 / (wMenuItemValue - 1);
										settings3d.voice_volume = MIN(MAX(0, value), 255);
										settings3d_changed(S3D_VOICES);
										break;
									}
									default:
										break;
									}
								}
							}

							break;
						}
					}
				}
			}

			if (newmouse)
			{
				if (lastmouse_but == SDL_BUTTON_RIGHT)
				{
					JE_playSampleNum(S_SPRING);

					currentMenu = menuParents[currentMenu];
				}
			}
			else if (newkey)
			{
				switch (lastkey_scan)
				{
				case SDL_SCANCODE_UP:
				{
					JE_playSampleNum(S_CURSOR);

					*selectedMenuItemIndex = *selectedMenuItemIndex == 0
						? menuItemsCount - 1
						: *selectedMenuItemIndex - 1;
					break;
				}
				case SDL_SCANCODE_DOWN:
				{
					JE_playSampleNum(S_CURSOR);

					*selectedMenuItemIndex = *selectedMenuItemIndex == menuItemsCount - 1
						? 0
						: *selectedMenuItemIndex + 1;
					break;
				}
				case SDL_SCANCODE_LEFT:
				{
					switch (menuItems[*selectedMenuItemIndex].id)
					{
					case MENU_ITEM_MUSIC_VOLUME:
					{
						JE_playSampleNum(S_CURSOR);

						JE_changeVolume(&tyrMusicVolume, -8, &fxVolume, 0);
						break;
					}
					case MENU_ITEM_SOUND_VOLUME:
					{
						JE_changeVolume(&tyrMusicVolume, 0, &fxVolume, -8);

						JE_playSampleNum(S_CURSOR);
						break;
					}
					case MENU_ITEM_VOICES:
					{
						JE_playSampleNum(S_CURSOR);

						settings3d.voice_volume = MAX(0, settings3d.voice_volume - 8);
						settings3d_changed(S3D_VOICES);
						break;
					}
					default:
						break;
					}
					break;
				}
				case SDL_SCANCODE_RIGHT:
				{
					switch (menuItems[*selectedMenuItemIndex].id)
					{
					case MENU_ITEM_MUSIC_VOLUME:
					{
						JE_playSampleNum(S_CURSOR);

						JE_changeVolume(&tyrMusicVolume, 8, &fxVolume, 0);
						break;
					}
					case MENU_ITEM_SOUND_VOLUME:
					{
						JE_changeVolume(&tyrMusicVolume, 0, &fxVolume, 8);

						JE_playSampleNum(S_CURSOR);
						break;
					}
					case MENU_ITEM_VOICES:
					{
						JE_playSampleNum(S_CURSOR);

						settings3d.voice_volume = MIN(255, settings3d.voice_volume + 8);
						settings3d_changed(S3D_VOICES);
						break;
					}
					default:
						break;
					}
					break;
				}
				case SDL_SCANCODE_SPACE:
				case SDL_SCANCODE_RETURN:
				{
					action = true;
					break;
				}
				case SDL_SCANCODE_ESCAPE:
				{
					JE_playSampleNum(S_SPRING);

					currentMenu = menuParents[currentMenu];
					break;
				}
				case SDL_SCANCODE_P:  // Tyrian3D: the pause key: on with the level
				{
					if (in_level)
					{
						JE_playSampleNum(S_SPRING);

						currentMenu = MENU_NONE;
					}
					break;
				}
				case SDL_SCANCODE_W:  // (the original's secret wild detail)
				{
					if (menuItems[*selectedMenuItemIndex].id == MENU_ITEM_DETAIL)
					{
						processorType = 6;
						JE_initProcessorType();
					}
					break;
				}
				default:
					break;
				}
			}

			if (action)
			{
				const MenuItemId selectedMenuItemId = menuItems[*selectedMenuItemIndex].id;

				switch (selectedMenuItemId)
				{
				case MENU_ITEM_DONE:
				{
					JE_playSampleNum(S_SELECT);

					currentMenu = menuParents[currentMenu];
					break;
				}
				case MENU_ITEM_RETURN:
				{
					JE_playSampleNum(S_SELECT);

					currentMenu = MENU_NONE;
					break;
				}
				case MENU_ITEM_QUIT_LEVEL:
				{
					JE_playSampleNum(S_SELECT);

					quit_level = true;
					currentMenu = MENU_NONE;
					break;
				}
				case MENU_ITEM_DEBUG:
				{
					JE_playSampleNum(S_SELECT);
					fade_black(10);
					if (debug_pick_and_start())
						return false;  // to the title screen, which starts the flight
					restart = true;
					break;
				}
				case MENU_ITEM_GRAPHICS:
				{
					JE_playSampleNum(S_SELECT);

					menuParents[MENU_GRAPHICS] = currentMenu;
					currentMenu = MENU_GRAPHICS;
					selectedMenuItemIndexes[currentMenu] = 0;
					break;
				}
				case MENU_ITEM_3D:
				{
					JE_playSampleNum(S_SELECT);

					menuParents[MENU_3D] = currentMenu;
					currentMenu = MENU_3D;
					break;
				}
				case MENU_ITEM_QUALITY:
				{
					JE_playSampleNum(S_SELECT);

					menuParents[MENU_QUALITY] = currentMenu;
					currentMenu = MENU_QUALITY;
					selectedMenuItemIndexes[currentMenu] = 0;
					break;
				}
				case MENU_ITEM_CONTROLLER:
				{
					JE_playSampleNum(S_SELECT);

					menuParents[MENU_CONTROLLER] = currentMenu;
					currentMenu = MENU_CONTROLLER;
					selectedMenuItemIndexes[currentMenu] = 0;
					break;
				}
				case MENU_ITEM_KEYBOARD:
				{
					JE_playSampleNum(S_SELECT);

					menuParents[MENU_KEYBOARD] = currentMenu;
					currentMenu = MENU_KEYBOARD;
					selectedMenuItemIndexes[currentMenu] = 0;
					break;
				}
				case MENU_ITEM_PAD_FIRE:
				case MENU_ITEM_PAD_CHANGE_FIRE:
				case MENU_ITEM_PAD_LEFT_SIDEKICK:
				case MENU_ITEM_PAD_RIGHT_SIDEKICK:
				case MENU_ITEM_PAD_MENU:
				case MENU_ITEM_PAD_PAUSE:
					JE_playSampleNum(S_CLICK);
					capturing = selectedMenuItemId;
					joystick_take_pad_button(true);  // (the button that chose it, still held, isn't the answer)
					break;
				case MENU_ITEM_KEY_UP:
				case MENU_ITEM_KEY_DOWN:
				case MENU_ITEM_KEY_LEFT:
				case MENU_ITEM_KEY_RIGHT:
				case MENU_ITEM_KEY_FIRE:
				case MENU_ITEM_KEY_CHANGE_FIRE:
				case MENU_ITEM_KEY_LEFT_SIDEKICK:
				case MENU_ITEM_KEY_RIGHT_SIDEKICK:
					JE_playSampleNum(S_CLICK);
					capturing = selectedMenuItemId;
					JE_wipeKey();
					break;
				case MENU_ITEM_PAD_RESET:
				{
					static const int buttons[6] = { S3D_PAD_A, S3D_PAD_Y, S3D_PAD_LB, S3D_PAD_RB, S3D_PAD_BACK, S3D_PAD_START };
					memcpy(settings3d.pad_button, buttons, sizeof(buttons));
					settings3d.pad_deadzone = 20;
					settings3d.pad_analog = true;
					settings3d.pad_speed = 2;
					settings3d.pad_curve = true;
					settings3d.pad_rumble = 2;
					settings3d_changed(S3D_CONTROLLER);
					JE_playSampleNum(S_SELECT);
					break;
				}
				case MENU_ITEM_KEYS_RESET:
					memcpy(keySettings, defaultKeySettings, sizeof(keySettings));
					JE_playSampleNum(S_SELECT);
					break;
				case MENU_ITEM_VIEW_3D:
				case MENU_ITEM_MODELS:
				case MENU_ITEM_SHADOWS:
				case MENU_ITEM_SSAO:
				case MENU_ITEM_SHAKE:
				case MENU_ITEM_EFFECTS:
				case MENU_ITEM_CAMERA:
				case MENU_ITEM_MUSIC_SYNTH:
				case MENU_ITEM_MOUSE:
				case MENU_ITEM_AUTOFIRE:
				case MENU_ITEM_SIDEKICK_FIRE:
				case MENU_ITEM_SPECIAL_AUTO:
				case MENU_ITEM_HUD:
				case MENU_ITEM_PLAYFIELD:
				case MENU_ITEM_MENUS:
				case MENU_ITEM_SCREENS:
				case MENU_ITEM_UI_SCALE:
				case MENU_ITEM_POINTER:
				case MENU_ITEM_CUBE_AUTOPLAY:
				case MENU_ITEM_DEBUG_KEYS:
				case MENU_ITEM_SOUNDFONT:
				case MENU_ITEM_RENDER_SCALE:
				case MENU_ITEM_UPSCALER:
				case MENU_ITEM_AA:
				case MENU_ITEM_SHARPEN:
				case MENU_ITEM_GLOW:
				case MENU_ITEM_FOG:
				case MENU_ITEM_SHOW_FPS:
				case MENU_ITEM_PAD_SPEED:
				case MENU_ITEM_PAD_CURVE:
				case MENU_ITEM_PAD_DEADZONE:
				case MENU_ITEM_PAD_ANALOG:
				case MENU_ITEM_PAD_RUMBLE:
				case MENU_ITEM_GAME_SPEED:
				case MENU_ITEM_DETAIL:
				{
					JE_playSampleNum(S_CLICK);

					currentPicker = selectedMenuItemId;
					pickerSelectedIndex =
						selectedMenuItemId == MENU_ITEM_GAME_SPEED ? (size_t)(gameSpeed - 1) :
						selectedMenuItemId == MENU_ITEM_DETAIL ? (size_t)MIN(processorType - 1, 3) :
						selectedMenuItemId == MENU_ITEM_PAD_SPEED ? (size_t)settings3d.pad_speed :
						selectedMenuItemId == MENU_ITEM_PAD_CURVE ? !settings3d.pad_curve :
						selectedMenuItemId == MENU_ITEM_PAD_DEADZONE ? (size_t)settings3d_deadzone_index(settings3d.pad_deadzone) :
						selectedMenuItemId == MENU_ITEM_PAD_ANALOG ? !settings3d.pad_analog :
						selectedMenuItemId == MENU_ITEM_PAD_RUMBLE ? (size_t)settings3d.pad_rumble :
						selectedMenuItemId == MENU_ITEM_RENDER_SCALE ? (size_t)settings3d_render_scale_index(settings3d.render_scale) :
						selectedMenuItemId == MENU_ITEM_UPSCALER ? (size_t)settings3d.upscaler :
						selectedMenuItemId == MENU_ITEM_AA ? (size_t)settings3d.anti_aliasing :
						selectedMenuItemId == MENU_ITEM_SHARPEN ? !settings3d.sharpen :
						selectedMenuItemId == MENU_ITEM_GLOW ? (size_t)settings3d.glow :
						selectedMenuItemId == MENU_ITEM_FOG ? (size_t)settings3d.fog :
						selectedMenuItemId == MENU_ITEM_SHOW_FPS ? !settings3d.show_fps :
						selectedMenuItemId == MENU_ITEM_SOUNDFONT ? soundfont_index() :
						selectedMenuItemId == MENU_ITEM_AUTOFIRE ? (size_t)settings3d.autofire :
						selectedMenuItemId == MENU_ITEM_SIDEKICK_FIRE ? (size_t)settings3d.sidekick_fire :
						selectedMenuItemId == MENU_ITEM_SPECIAL_AUTO ? !settings3d.special_auto :
						selectedMenuItemId == MENU_ITEM_MENUS ? !settings3d.menus_modern :
						selectedMenuItemId == MENU_ITEM_SCREENS ? !settings3d.screens_fill :
						selectedMenuItemId == MENU_ITEM_UI_SCALE ? (size_t)settings3d_ui_scale_index(settings3d.ui_scale) :
						selectedMenuItemId == MENU_ITEM_POINTER ? (size_t)settings3d_pointer_index(settings3d.pointer_size) :
						selectedMenuItemId == MENU_ITEM_CUBE_AUTOPLAY ? !settings3d.cube_autoplay :
						selectedMenuItemId == MENU_ITEM_DEBUG_KEYS ? !settings3d.debug_keys :
						selectedMenuItemId == MENU_ITEM_PLAYFIELD ? !settings3d.playfield_wide :
						selectedMenuItemId == MENU_ITEM_HUD ? !settings3d.hud_modern :
						selectedMenuItemId == MENU_ITEM_MUSIC_SYNTH ? !settings3d.music_midi :
						selectedMenuItemId == MENU_ITEM_MOUSE ? !settings3d.mouse_direct :
						selectedMenuItemId == MENU_ITEM_VIEW_3D ? !settings3d.view_3d :
						selectedMenuItemId == MENU_ITEM_MODELS ? !settings3d.models :
						selectedMenuItemId == MENU_ITEM_SHADOWS ? !settings3d.shadows :
						selectedMenuItemId == MENU_ITEM_SSAO ? !settings3d.ssao :
						selectedMenuItemId == MENU_ITEM_SHAKE ? !settings3d.shake :
						selectedMenuItemId == MENU_ITEM_EFFECTS ? !settings3d.effects : (size_t)settings3d.camera;
					break;
				}
				case MENU_ITEM_SOUND:
				{
					JE_playSampleNum(S_SELECT);

					menuParents[MENU_SOUND] = currentMenu;
					currentMenu = MENU_SOUND;
					selectedMenuItemIndexes[currentMenu] = 0;
					break;
				}
				case MENU_ITEM_JUKEBOX:
				{
					JE_playSampleNum(S_SELECT);

					fade_black(10);

					jukebox();

					restart = true;
					break;
				}
				case MENU_ITEM_DESTRUCT:
				{
					JE_playSampleNum(S_SELECT);

					fade_black(10);

					JE_destructGame();

					restart = true;
					break;
				}
				case MENU_ITEM_DISPLAY:
				{
					JE_playSampleNum(S_CLICK);

					currentPicker = selectedMenuItemId;
					pickerSelectedIndex = (size_t)(fullscreen_display + 1);
					break;
				}
				case MENU_ITEM_SCALER:
				{
					JE_playSampleNum(S_CLICK);

					currentPicker = selectedMenuItemId;
					pickerSelectedIndex = scaler;
					break;
				}
				case MENU_ITEM_SCALING_MODE:
				{
					JE_playSampleNum(S_CLICK);

					currentPicker = selectedMenuItemId;
					pickerSelectedIndex = scaling_mode;
					break;
				}
				case MENU_ITEM_MUSIC_VOLUME:
				{
					JE_playSampleNum(S_CLICK);

					music_disabled = !music_disabled;
					if (!music_disabled)
						restart_song();
					break;
				}
				case MENU_ITEM_SOUND_VOLUME:
				{
					samples_disabled = !samples_disabled;

					JE_playSampleNum(S_CLICK);
					break;
				}
				case MENU_ITEM_VOICES:
				{
					JE_playSampleNum(S_CLICK);

					settings3d.voices = !settings3d.voices;
					settings3d_changed(S3D_VOICES);
					break;
				}
				default:
					break;
				}
			}

			if (currentMenu == MENU_NONE)
			{
				if (!in_level)
					fade_black(10);
				else
				{
					keysactive[SDL_SCANCODE_ESCAPE] = keysactive[SDL_SCANCODE_P] = false;
					newkey = newmouse = false;
				}

				return quit_level;
			}
		}
		else
		{
			const MenuItem *selectedMenuItem = &menuItems[*selectedMenuItemIndex];

			// Handle picker interaction.

			bool action = false;

			if (mouseMoved || newmouse)
			{
				const size_t pickerItemsCount = selectedMenuItem->getPickerItemsCount();

				// Find picker item that was hovered clicked.
				if (mouse_x >= xMenuItemValue && mouse_x < xMenuItemValue + wMenuItemValue)
				{
					for (size_t i = 0; i < pickerItemsCount; ++i)
					{
						const int yPickerItem = yPicker + dyPickerItem * i;

						if (mouse_y >= yPickerItem && mouse_y < yPickerItem + hPickerItem)
						{
							if (pickerSelectedIndex != i)
							{
								JE_playSampleNum(S_CURSOR);

								pickerSelectedIndex = i;
							}

							// Act on picker item.
							if (newmouse && lastmouse_but == SDL_BUTTON_LEFT &&
							    lastmouse_x >= xMenuItemValue && lastmouse_y < xMenuItemValue + wMenuItemName &&
							    lastmouse_y >= yPickerItem && lastmouse_y < yPickerItem + hPickerItem)
							{
								action = true;
							}
						}
					}
				}
			}

			if (newmouse)
			{
				if (lastmouse_but == SDL_BUTTON_RIGHT)
				{
					JE_playSampleNum(S_SPRING);

					currentPicker = MENU_ITEM_NONE;
				}
			}
			else if (newkey)
			{
				switch (lastkey_scan)
				{
				case SDL_SCANCODE_UP:
				{
					JE_playSampleNum(S_CURSOR);

					const size_t pickerItemsCount = selectedMenuItem->getPickerItemsCount();

					pickerSelectedIndex = pickerSelectedIndex == 0
						? pickerItemsCount - 1
						: pickerSelectedIndex - 1;
					break;
				}
				case SDL_SCANCODE_DOWN:
				{
					JE_playSampleNum(S_CURSOR);

					const size_t pickerItemsCount = selectedMenuItem->getPickerItemsCount();

					pickerSelectedIndex = pickerSelectedIndex == pickerItemsCount - 1
						? 0
						: pickerSelectedIndex + 1;
					break;
				}
				case SDL_SCANCODE_SPACE:
				case SDL_SCANCODE_RETURN:
				{
					action = true;
					break;
				}
				case SDL_SCANCODE_ESCAPE:
				case SDL_SCANCODE_P:  // (Tyrian3D: and the pause key)
				{
					JE_playSampleNum(S_SPRING);

					currentPicker = MENU_ITEM_NONE;
					break;
				}
				default:
					break;
				}
			}

			if (action)
			{
				JE_playSampleNum(S_CLICK);

				switch (selectedMenuItem->id)
				{
				case MENU_ITEM_DISPLAY:
				{
					if ((int)pickerSelectedIndex - 1 != fullscreen_display)
						reinit_fullscreen((int)pickerSelectedIndex - 1);
					break;
				}
				case MENU_ITEM_SCALER:
				{
					if (pickerSelectedIndex != scaler)
					{
						const int oldScaler = scaler;
						if (!init_scaler(pickerSelectedIndex) &&  // try new scaler
							!init_scaler(oldScaler))              // revert on fail
						{
							exit(EXIT_FAILURE);
						}
					}
					break;
				}
				case MENU_ITEM_SCALING_MODE:
				{
					scaling_mode = pickerSelectedIndex;
					break;
				}
				case MENU_ITEM_GAME_SPEED:
					gameSpeed = (JE_byte)(pickerSelectedIndex + 1);
					JE_initProcessorType();
					JE_setNewGameSpeed();
					break;
				case MENU_ITEM_DETAIL:
					processorType = (JE_byte)(pickerSelectedIndex + 1);
					JE_initProcessorType();
					JE_setNewGameSpeed();
					break;
				case MENU_ITEM_VIEW_3D:
					settings3d.view_3d = pickerSelectedIndex == 0;
					settings3d_changed(S3D_VIEW);
					settings3d_apply();
					break;
				case MENU_ITEM_MODELS:
					settings3d.models = pickerSelectedIndex == 0;
					settings3d_changed(S3D_MODELS);
					settings3d_apply();
					break;
				case MENU_ITEM_SHADOWS:
					settings3d.shadows = pickerSelectedIndex == 0;
					settings3d_changed(S3D_SHADOWS);
					break;
				case MENU_ITEM_SSAO:
					settings3d.ssao = pickerSelectedIndex == 0;
					settings3d_changed(S3D_SSAO);
					break;
				case MENU_ITEM_SHAKE:
					settings3d.shake = pickerSelectedIndex == 0;
					settings3d_changed(S3D_SHAKE);
					break;
				case MENU_ITEM_EFFECTS:
					settings3d.effects = pickerSelectedIndex == 0;
					settings3d_changed(S3D_EFFECTS);
					break;
				case MENU_ITEM_CAMERA:
					settings3d.camera = (int)pickerSelectedIndex;
					settings3d_changed(S3D_CAMERA);
					settings3d_apply();
					break;
				case MENU_ITEM_MUSIC_SYNTH:
					settings3d.music_midi = pickerSelectedIndex == 0;
					settings3d_changed(S3D_MUSIC);
					settings3d_apply();
					break;
				case MENU_ITEM_MOUSE:
					settings3d.mouse_direct = pickerSelectedIndex == 0;
					settings3d_changed(S3D_MOUSE);
					break;
				case MENU_ITEM_AUTOFIRE:
					settings3d.autofire = (int)pickerSelectedIndex;
					settings3d_changed(S3D_AUTOFIRE);
					break;
				case MENU_ITEM_SIDEKICK_FIRE:
					settings3d.sidekick_fire = (int)pickerSelectedIndex;
					settings3d_changed(S3D_SIDEKICK_FIRE);
					break;
				case MENU_ITEM_SPECIAL_AUTO:
					settings3d.special_auto = pickerSelectedIndex == 0;
					settings3d_changed(S3D_SPECIAL_AUTO);
					break;
				case MENU_ITEM_HUD:
					settings3d.hud_modern = pickerSelectedIndex == 0;
					settings3d_changed(S3D_HUD);
					break;
				case MENU_ITEM_PLAYFIELD:
					settings3d.playfield_wide = pickerSelectedIndex == 0;
					settings3d_changed(S3D_PLAYFIELD);
					break;
				case MENU_ITEM_MENUS:
					settings3d.menus_modern = pickerSelectedIndex == 0;
					settings3d_changed(S3D_MENUS);
					break;
				case MENU_ITEM_SCREENS:
					settings3d.screens_fill = pickerSelectedIndex == 0;
					settings3d_changed(S3D_SCREENS);
					break;
				case MENU_ITEM_UI_SCALE:
					settings3d.ui_scale = settings3d_ui_scale_value((int)pickerSelectedIndex);
					settings3d_changed(S3D_UI_SCALE);
					break;
				case MENU_ITEM_POINTER:
					settings3d.pointer_size = settings3d_pointer_value((int)pickerSelectedIndex);
					settings3d_changed(S3D_POINTER);
					break;
				case MENU_ITEM_CUBE_AUTOPLAY:
					settings3d.cube_autoplay = pickerSelectedIndex == 0;
					settings3d_changed(S3D_VOICES);
					break;
				case MENU_ITEM_DEBUG_KEYS:
					settings3d.debug_keys = pickerSelectedIndex == 0;
					settings3d_changed(S3D_DEBUG_KEYS);
					break;
				case MENU_ITEM_RENDER_SCALE:
					settings3d.render_scale = settings3d_render_scale_value((int)pickerSelectedIndex);
					settings3d_changed(S3D_QUALITY);
					break;
				case MENU_ITEM_UPSCALER:
					settings3d.upscaler = (int)pickerSelectedIndex;
					settings3d_changed(S3D_QUALITY);
					break;
				case MENU_ITEM_AA:
					settings3d.anti_aliasing = (int)pickerSelectedIndex;
					settings3d_changed(S3D_QUALITY);
					break;
				case MENU_ITEM_SHARPEN:
					settings3d.sharpen = pickerSelectedIndex == 0;
					settings3d_changed(S3D_QUALITY);
					break;
				case MENU_ITEM_GLOW:
					settings3d.glow = (int)pickerSelectedIndex;
					settings3d_changed(S3D_QUALITY);
					break;
				case MENU_ITEM_FOG:
					settings3d.fog = (int)pickerSelectedIndex;
					settings3d_changed(S3D_QUALITY);
					break;
				case MENU_ITEM_SHOW_FPS:
					settings3d.show_fps = pickerSelectedIndex == 0;
					settings3d_changed(S3D_QUALITY);
					break;
				case MENU_ITEM_PAD_SPEED:
					settings3d.pad_speed = (int)pickerSelectedIndex;
					settings3d_changed(S3D_CONTROLLER);
					break;
				case MENU_ITEM_PAD_CURVE:
					settings3d.pad_curve = pickerSelectedIndex == 0;
					settings3d_changed(S3D_CONTROLLER);
					break;
				case MENU_ITEM_PAD_DEADZONE:
					settings3d.pad_deadzone = settings3d_deadzone_value((int)pickerSelectedIndex);
					settings3d_changed(S3D_CONTROLLER);
					break;
				case MENU_ITEM_PAD_ANALOG:
					settings3d.pad_analog = pickerSelectedIndex == 0;
					settings3d_changed(S3D_CONTROLLER);
					break;
				case MENU_ITEM_PAD_RUMBLE:
					settings3d.pad_rumble = (int)pickerSelectedIndex;
					settings3d_changed(S3D_CONTROLLER);
					joystick_rumble(0.6f, 250);  // (a taste of it)
					break;
				case MENU_ITEM_SOUNDFONT:
					if (music_midi_soundfont_count() > 0 && music_midi_use(music_midi_soundfont_name((int)pickerSelectedIndex)))
					{
						SDL_strlcpy(settings3d.soundfont, music_midi_soundfont(), sizeof(settings3d.soundfont));
						settings3d_changed(S3D_SOUNDFONT);
					}
					break;
				default:
					break;
				}

				currentPicker = MENU_ITEM_NONE;
			}
		}
	}
}

int main(int argc, char *argv[])
{
	mt_srand(time(NULL));
	dev_start();  // Tyrian3D dev
	crashlog_init();  // Tyrian3D dev

	printf("\nWelcome to... >> %s %s <<\n\n", opentyrian_str, opentyrian_version);

	printf("Copyright (C) 2022 The OpenTyrian Development Team\n");
	printf("Copyright (C) 2022 Kaito Sinclaire\n\n");

	printf("This program comes with ABSOLUTELY NO WARRANTY.\n");
	printf("This is free software, and you are welcome to redistribute it\n");
	printf("under certain conditions.  See the file COPYING for details.\n\n");

	if (!SDL_Init(0))
	{
		printf("Failed to initialize SDL: %s\n", SDL_GetError());
		return -1;
	}

	m3d_init();

	// Note for this reorganization:
	// Tyrian 2000 requires help text to be loaded before the configuration,
	// because the default high score names are stored in help text

	JE_paramCheck(argc, argv);

	// Tyrian3D: without the game's data, ask where it is.
	if (!data_dir_ask())
	{
		fprintf(stderr, "error: the game's data (Tyrian 2000) wasn't found\n");
		SDL_Quit();
		return 1;
	}

	if (!override_xmas) // arg handler may override
		xmas = xmas_time();

	JE_loadHelpText();
	/*debuginfo("Help text complete");*/

	JE_loadConfiguration();
	settings3d_apply();  // Tyrian3D: the 3D settings just loaded

	JE_scanForEpisodes();

	init_video();
	init_keyboard();
	init_joysticks();
	printf("assuming mouse detected\n"); // SDL can't tell us if there isn't one
	if (SDL_getenv("TYR3D_NO_MOUSE") != NULL)  // Tyrian3D: for runs with a test pad, whose window the pointer would steer
		has_mouse = false;

	if (xmas && (!dir_file_exists(data_dir(), "tyrianc.shp") || !dir_file_exists(data_dir(), "voicesc.snd")))
	{
		xmas = false;

		fprintf(stderr, "warning: Christmas is missing.\n");
	}

	JE_loadPals();
	JE_loadMainShapeTables(xmas ? "tyrianc.shp" : "tyrian.shp");

	if (SDL_getenv("TYR3D_EXTRACT") != NULL)
	{
		dev_extract(SDL_getenv("TYR3D_EXTRACT"));
		JE_tyrianHalt(0);
	}

	if (SDL_getenv("TYR3D_EXPORT_PICTURES") != NULL)
	{
		dev_export_pictures(SDL_getenv("TYR3D_EXPORT_PICTURES"));
		JE_tyrianHalt(0);
	}

	if (SDL_getenv("TYR3D_EXPORT_MUSIC") != NULL)
	{
		dev_export_music(SDL_getenv("TYR3D_EXPORT_MUSIC"));
		JE_tyrianHalt(0);
	}

	if (SDL_getenv("TYR3D_VIEWER") != NULL)
	{
		dev_model_viewer(SDL_getenv("TYR3D_VIEWER"));
		JE_tyrianHalt(0);
	}

	if (xmas && !override_xmas && !xmas_prompt())
	{
		xmas = false;

		free_main_shape_tables();
		JE_loadMainShapeTables("tyrian.shp");
	}

	/* Default Options */
	youAreCheating = false;
	smoothScroll = true;
	loadDestruct = false;

	if (!audio_disabled)
	{
		printf("initializing SDL audio...\n");

		init_audio();

		load_music();

		loadSndFile(xmas);
	}
	else
	{
		printf("audio disabled\n");
	}

	if (record_demo)
		printf("demo recording enabled (input limited to keyboard)\n");

	JE_loadExtraShapes();  /*Editship*/

	if (isNetworkGame)
	{
#ifdef WITH_NETWORK
		if (network_init())
		{
			network_tyrian_halt(3, false);
		}
#else
		fprintf(stderr, "OpenTyrian was compiled without networking support.");
		JE_tyrianHalt(5);
#endif
	}

#ifdef NDEBUG
	if (!isNetworkGame && SDL_getenv("TYR3D_START") == NULL && SDL_getenv("TYR3D_DEBUG") == NULL &&
	    SDL_getenv("TYR3D_ROGUE") == NULL && SDL_getenv("TYR3D_JUKEBOX") == NULL && SDL_getenv("TYR3D_CREDITS") == NULL)
		intro_logos();
#endif

	// Tyrian3D: TYR3D_JUKEBOX=<song>, the jukebox at once (for its visuals' test runs); TYR3D_CREDITS=1, the credits.
	if (SDL_getenv("TYR3D_JUKEBOX") != NULL)
		jukebox();
	if (SDL_getenv("TYR3D_CREDITS") != NULL)
		JE_playCredits();

	for (; ; )
	{
		JE_initPlayerData();
		JE_sortHighScores();

		play_demo = false;
		stopped_demo = false;

		gameLoaded = false;
		jumpSection = false;

#ifdef WITH_NETWORK
		if (isNetworkGame)
		{
			networkStartScreen();
		}
		else
#endif
		{
			debug_flight = false;
			rogue_run = false;
			custom_episode = 0;  // (episodes.h)
			if (dev_start_game())
			{
				// Tyrian3D dev tool: started a game at a requested level.
				debug_flight_from_environment();
			}
			else if (debug_picker_from_environment() && debug_pick_and_start())
			{
				// Tyrian3D: TYR3D_DEBUG=pick, a debug flight picked from the level list.
			}
			else if (rogue_from_environment())
			{
				// Tyrian3D: TYR3D_ROGUE, a rogue run at once.
			}
			else if (!titleScreen())
			{
				// Player quit from title screen.
				break;
			}
		}

		if (loadDestruct)
		{
			JE_destructGame();

			loadDestruct = false;
		}
		else
		{
			JE_main();

			if (trentWin)
			{
				// Player beat SuperTyrian.
				break;
			}
		}
	}

	JE_tyrianHalt(0);

	return 0;
}
