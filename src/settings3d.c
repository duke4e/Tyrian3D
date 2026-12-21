/*
 * Tyrian3D: the player's 3D settings. See settings3d.h.
 */
#include "settings3d.h"

#include "layer3d.h"
#include "models3d.h"
#include "music_midi.h"
#include "render_gpu.h"
#include "video.h"
#include "voiceover.h"

#include <SDL3/SDL.h>

#include <stdio.h>
#include <string.h>

Settings3D settings3d = { .view_3d = true, .models = true, .shadows = true, .ssao = true, .effects = true, .shake = true, .camera = 0, .music_midi = true,
                          .mouse_direct = true, .autofire = S3D_AUTOFIRE_OFF, .sidekick_fire = S3D_SIDEKICK_CHARGED, .special_auto = true, .hud_modern = true,
                          .playfield_wide = true, .menus_modern = true,
                          .screens_fill = true, .ui_scale = 100, .voices = true, .voice_volume = 255,
                          .cube_autoplay = true, .pointer_size = 36, .debug_keys = false,
                          .render_scale = 0, .upscaler = S3D_UPSCALE_FSR1, .anti_aliasing = S3D_AA_SMAA_HIGH, .sharpen = true,
                          .glow = 3, .fog = 2, .show_fps = false,
                          .pad_button = { S3D_PAD_A, S3D_PAD_Y, S3D_PAD_LB, S3D_PAD_RB, S3D_PAD_BACK, S3D_PAD_START },
                          .pad_deadzone = 20, .pad_rumble = 2, .pad_analog = true, .pad_speed = 2, .pad_curve = true };

// The settings as the player chose them, which are saved: the environment's overrides only
// apply to settings3d, for the run.
static Settings3D chosen = { .view_3d = true, .models = true, .shadows = true, .ssao = true, .effects = true, .shake = true, .camera = 0, .music_midi = true,
                             .mouse_direct = true, .autofire = S3D_AUTOFIRE_OFF, .sidekick_fire = S3D_SIDEKICK_CHARGED, .special_auto = true, .hud_modern = true,
                             .playfield_wide = true, .menus_modern = true,
                             .screens_fill = true, .ui_scale = 100, .voices = true, .voice_volume = 255,
                             .cube_autoplay = true, .pointer_size = 36, .debug_keys = false,
                          .render_scale = 0, .upscaler = S3D_UPSCALE_FSR1, .anti_aliasing = S3D_AA_SMAA_HIGH, .sharpen = true,
                          .glow = 3, .fog = 2, .show_fps = false,
                          .pad_button = { S3D_PAD_A, S3D_PAD_Y, S3D_PAD_LB, S3D_PAD_RB, S3D_PAD_BACK, S3D_PAD_START },
                          .pad_deadzone = 20, .pad_rumble = 2, .pad_analog = true, .pad_speed = 2, .pad_curve = true };
static bool overridden_view_3d, overridden_models, overridden_shadows, overridden_ssao, overridden_effects, overridden_shake, overridden_music, overridden_mouse,
            overridden_autofire, overridden_sidekick_fire, overridden_special_auto, overridden_hud,
            overridden_playfield, overridden_menus, overridden_screens, overridden_ui_scale, overridden_voices;

static const int ui_scales[] = { 75, 90, 100, 115, 130, 150 };

// The pointer's sizes (window points; the original arrow is about 24).
static const struct { int points; const char *name; } pointers[] = { { 24, "Small" }, { 30, "Medium" }, { 36, "Large" }, { 44, "Huge" } };

int settings3d_pointer_count(void)
{
	return (int)COUNTOF(pointers);
}

int settings3d_pointer_value(int i)
{
	return pointers[SDL_clamp(i, 0, (int)COUNTOF(pointers) - 1)].points;
}

const char *settings3d_pointer_name(int i)
{
	return pointers[SDL_clamp(i, 0, (int)COUNTOF(pointers) - 1)].name;
}

int settings3d_pointer_index(int points)
{
	int best = 0;
	for (int i = 1; i < (int)COUNTOF(pointers); ++i)
		if (SDL_abs(pointers[i].points - points) < SDL_abs(pointers[best].points - points))
			best = i;
	return best;
}

int settings3d_ui_scale_count(void)
{
	return (int)COUNTOF(ui_scales);
}

int settings3d_ui_scale_value(int i)
{
	return ui_scales[SDL_clamp(i, 0, (int)COUNTOF(ui_scales) - 1)];
}

int settings3d_ui_scale_index(int percent)
{
	int best = 0;
	for (int i = 1; i < (int)COUNTOF(ui_scales); ++i)
		if (SDL_abs(ui_scales[i] - percent) < SDL_abs(ui_scales[best] - percent))
			best = i;
	return best;
}

static const struct
{
	const char *name;
	float tilt, fov;
} cameras[] = {
	{ "Standard", 20.0f, 30.0f },
	{ "Steep",    35.0f, 30.0f },
	{ "Overhead",  0.0f, 30.0f },
};

int settings3d_camera_count(void)
{
	return (int)COUNTOF(cameras);
}

const char *settings3d_camera_name(int preset)
{
	return cameras[SDL_clamp(preset, 0, (int)COUNTOF(cameras) - 1)].name;
}

// The Quality page's choices (saved by name).
static const int render_scales[] = { 0, 100, 85, 75, 67, 58, 50 };

int settings3d_render_scale_count(void)
{
	return (int)COUNTOF(render_scales);
}

int settings3d_render_scale_value(int i)
{
	return render_scales[SDL_clamp(i, 0, (int)COUNTOF(render_scales) - 1)];
}

const char *settings3d_render_scale_name(int i, char *buffer, size_t size)
{
	const int percent = settings3d_render_scale_value(i);
	if (percent == 0)
		return "Auto";
	SDL_snprintf(buffer, size, "%d%%", percent);
	return buffer;
}

int settings3d_render_scale_index(int percent)
{
	int best = 0;
	for (int i = 1; i < (int)COUNTOF(render_scales); ++i)
		if (SDL_abs(render_scales[i] - percent) < SDL_abs(render_scales[best] - percent))
			best = i;
	return best;
}

const char *settings3d_upscaler_name(int upscaler)
{
	static const char *const names[S3D_UPSCALE_COUNT] = { "FSR 1", "FSR 3", "Lanczos" };
	return names[SDL_clamp(upscaler, 0, S3D_UPSCALE_COUNT - 1)];
}

const char *settings3d_aa_name(int aa)
{
	static const char *const names[S3D_AA_COUNT] = { "Off", "FXAA", "SMAA", "SMAA High", "FSR 3" };
	return names[SDL_clamp(aa, 0, S3D_AA_COUNT - 1)];
}

const char *settings3d_glow_name(int glow)
{
	static const char *const names[] = { "Off", "Low", "High", "Auto" };
	return names[SDL_clamp(glow, 0, 3)];
}

const char *settings3d_fog_name(int fog)
{
	static const char *const names[] = { "Off", "Low", "Medium", "High" };
	return names[SDL_clamp(fog, 0, 3)];
}

const char *settings3d_pad_button_name(int button)
{
	static const char *const names[S3D_PAD_COUNT] = { "A", "B", "X", "Y", "LB", "RB", "LT", "RT", "L3", "R3", "Back", "Start", "None" };
	return names[SDL_clamp(button, 0, S3D_PAD_COUNT - 1)];
}

const char *settings3d_rumble_name(int rumble)
{
	static const char *const names[] = { "Off", "Low", "Medium", "High" };
	return names[SDL_clamp(rumble, 0, 3)];
}

const char *settings3d_pad_speed_name(int speed)
{
	static const char *const names[] = { "Slow", "Normal", "Fast", "Very Fast" };
	return names[SDL_clamp(speed, 0, 3)];
}

float settings3d_pad_speed_pixels(int speed)
{
	static const float pixels[] = { 4, 5, 6, 8 };  // (the keys' top is 5, the original stick's 8)
	return pixels[SDL_clamp(speed, 0, 3)];
}

static const int deadzones[] = { 5, 10, 15, 20, 25, 30, 40 };

int settings3d_deadzone_count(void)
{
	return (int)COUNTOF(deadzones);
}

int settings3d_deadzone_value(int i)
{
	return deadzones[SDL_clamp(i, 0, (int)COUNTOF(deadzones) - 1)];
}

int settings3d_deadzone_index(int percent)
{
	int best = 0;
	for (int i = 1; i < (int)COUNTOF(deadzones); ++i)
		if (SDL_abs(deadzones[i] - percent) < SDL_abs(deadzones[best] - percent))
			best = i;
	return best;
}

// (the Controller page's actions, as [tyrian3d] names them)
static const char *const pad_actions[6] = { "pad_fire", "pad_change_fire", "pad_left_sidekick", "pad_right_sidekick", "pad_menu",
                                            "pad_pause" };

static int named(const char *value, const char *(*name)(int), int count, int otherwise)
{
	for (int i = 0; i < count; ++i)
		if (SDL_strcasecmp(value, name(i)) == 0)
			return i;
	return otherwise;
}

const char *settings3d_autofire_name(int mode)
{
	static const char *const names[S3D_AUTOFIRE_COUNT] = { "Off", "On", "Smart" };
	return names[SDL_clamp(mode, 0, S3D_AUTOFIRE_COUNT - 1)];
}

const char *settings3d_sidekick_fire_name(int mode)
{
	static const char *const names[S3D_SIDEKICK_FIRE_COUNT] = { "Hold", "Charged", "Rapid" };
	return names[SDL_clamp(mode, 0, S3D_SIDEKICK_FIRE_COUNT - 1)];
}

void settings3d_load(const ConfigSection *section)
{
	if (section != NULL)
	{
		config_get_bool_option(section, "view_3d", &chosen.view_3d);
		config_get_bool_option(section, "models", &chosen.models);
		config_get_bool_option(section, "shadows", &chosen.shadows);
		config_get_bool_option(section, "ssao", &chosen.ssao);
		config_get_bool_option(section, "effects", &chosen.effects);
		config_get_bool_option(section, "shake", &chosen.shake);
		const char *music;
		if (config_get_string_option(section, "music", &music))
			chosen.music_midi = SDL_strcasecmp(music, "opl") != 0;
		const char *mouse;
		if (config_get_string_option(section, "mouse", &mouse))
			chosen.mouse_direct = SDL_strcasecmp(mouse, "original") != 0;
		config_get_bool_option(section, "special_auto", &chosen.special_auto);
		const char *autofire;
		if (config_get_string_option(section, "autofire", &autofire))
			chosen.autofire = named(autofire, settings3d_autofire_name, S3D_AUTOFIRE_COUNT, chosen.autofire);
		const char *sidekick_fire;
		if (config_get_string_option(section, "sidekick_fire", &sidekick_fire))
			for (int i = 0; i < S3D_SIDEKICK_FIRE_COUNT; ++i)
				if (SDL_strcasecmp(sidekick_fire, settings3d_sidekick_fire_name(i)) == 0)
					chosen.sidekick_fire = i;
		const char *hud;
		if (config_get_string_option(section, "hud", &hud))
			chosen.hud_modern = SDL_strcasecmp(hud, "classic") != 0;
		const char *playfield;
		if (config_get_string_option(section, "playfield", &playfield))
			chosen.playfield_wide = SDL_strcasecmp(playfield, "original") != 0;
		const char *menus;
		if (config_get_string_option(section, "menus", &menus))
			chosen.menus_modern = SDL_strcasecmp(menus, "classic") != 0;
		const char *screens;
		if (config_get_string_option(section, "screens", &screens))
			chosen.screens_fill = SDL_strcasecmp(screens, "integer") != 0;
		const char *ui_scale;
		if (config_get_string_option(section, "ui_scale", &ui_scale))
			chosen.ui_scale = settings3d_ui_scale_value(settings3d_ui_scale_index(SDL_atoi(ui_scale)));
		const char *soundfont;
		if (config_get_string_option(section, "soundfont", &soundfont))
			SDL_strlcpy(chosen.soundfont, soundfont, sizeof(chosen.soundfont));
		config_get_bool_option(section, "voices", &chosen.voices);
		config_get_bool_option(section, "cube_autoplay", &chosen.cube_autoplay);
		config_get_bool_option(section, "debug_keys", &chosen.debug_keys);
		const char *pointer;
		if (config_get_string_option(section, "pointer_size", &pointer))
			chosen.pointer_size = settings3d_pointer_value(settings3d_pointer_index(SDL_atoi(pointer)));
		const char *jukebox_look;
		if (config_get_string_option(section, "jukebox_look", &jukebox_look))
			SDL_strlcpy(chosen.jukebox_look, jukebox_look, sizeof(chosen.jukebox_look));
		const char *voice_volume;
		if (config_get_string_option(section, "voice_volume", &voice_volume))
			chosen.voice_volume = SDL_clamp(SDL_atoi(voice_volume), 0, 255);
		const char *value;
		if (config_get_string_option(section, "render_scale", &value))
			chosen.render_scale = SDL_strcasecmp(value, "auto") == 0 ? 0
			                    : settings3d_render_scale_value(settings3d_render_scale_index(SDL_atoi(value)));
		if (config_get_string_option(section, "upscaler", &value))
			chosen.upscaler = named(value, settings3d_upscaler_name, S3D_UPSCALE_COUNT, chosen.upscaler);
		if (config_get_string_option(section, "anti_aliasing", &value))
			chosen.anti_aliasing = named(value, settings3d_aa_name, S3D_AA_COUNT, chosen.anti_aliasing);
		config_get_bool_option(section, "sharpen", &chosen.sharpen);
		config_get_bool_option(section, "show_fps", &chosen.show_fps);
		if (config_get_string_option(section, "glow", &value))
			chosen.glow = named(value, settings3d_glow_name, 4, chosen.glow);
		if (config_get_string_option(section, "fog", &value))
			chosen.fog = named(value, settings3d_fog_name, 4, chosen.fog);
		for (int a = 0; a < 6; ++a)
			if (config_get_string_option(section, pad_actions[a], &value))
				chosen.pad_button[a] = named(value, settings3d_pad_button_name, S3D_PAD_COUNT, chosen.pad_button[a]);
		if (config_get_string_option(section, "pad_deadzone", &value))
			chosen.pad_deadzone = settings3d_deadzone_value(settings3d_deadzone_index(SDL_atoi(value)));
		if (config_get_string_option(section, "pad_rumble", &value))
			chosen.pad_rumble = named(value, settings3d_rumble_name, 4, chosen.pad_rumble);
		config_get_bool_option(section, "pad_analog", &chosen.pad_analog);
		if (config_get_string_option(section, "pad_speed", &value))
			chosen.pad_speed = named(value, settings3d_pad_speed_name, 4, chosen.pad_speed);
		config_get_bool_option(section, "pad_curve", &chosen.pad_curve);
		const char *camera;
		if (config_get_string_option(section, "camera", &camera))
			for (int i = 0; i < (int)COUNTOF(cameras); ++i)
				if (SDL_strcasecmp(camera, cameras[i].name) == 0)
					chosen.camera = i;
	}
	settings3d = chosen;

	if ((overridden_view_3d = SDL_getenv("TYR3D_2D") != NULL))
		settings3d.view_3d = false;
	if ((overridden_models = SDL_getenv("TYR3D_NO_MODELS") != NULL))
		settings3d.models = false;
	const char *shadows = SDL_getenv("TYR3D_SHADOWS");
	if ((overridden_shadows = shadows != NULL))
		settings3d.shadows = SDL_atoi(shadows) != 0;
	const char *ssao = SDL_getenv("TYR3D_SSAO");  // 0 or 1
	if ((overridden_ssao = ssao != NULL))
		settings3d.ssao = SDL_atoi(ssao) != 0;
	const char *effects = SDL_getenv("TYR3D_EFFECTS");
	if ((overridden_effects = effects != NULL))
		settings3d.effects = SDL_atoi(effects) != 0;
	const char *shake = SDL_getenv("TYR3D_SHAKE");  // 0 or 1
	if ((overridden_shake = shake != NULL))
		settings3d.shake = SDL_atoi(shake) != 0;
	const char *music = SDL_getenv("TYR3D_MUSIC");  // midi or opl
	if ((overridden_music = music != NULL))
		settings3d.music_midi = SDL_strcasecmp(music, "opl") != 0;
	const char *mouse = SDL_getenv("TYR3D_MOUSE");  // direct or original
	if ((overridden_mouse = mouse != NULL))
		settings3d.mouse_direct = SDL_strcasecmp(mouse, "original") != 0;
	const char *special_auto = SDL_getenv("TYR3D_SPECIAL_AUTO");  // 0 or 1
	if ((overridden_special_auto = special_auto != NULL))
		settings3d.special_auto = SDL_atoi(special_auto) != 0;
	const char *autofire = SDL_getenv("TYR3D_AUTOFIRE");  // off, on or smart
	if ((overridden_autofire = autofire != NULL))
		settings3d.autofire = named(autofire, settings3d_autofire_name, S3D_AUTOFIRE_COUNT, settings3d.autofire);
	const char *sidekick_fire = SDL_getenv("TYR3D_SIDEKICK_FIRE");  // hold, charged or rapid
	if ((overridden_sidekick_fire = sidekick_fire != NULL))
		for (int i = 0; i < S3D_SIDEKICK_FIRE_COUNT; ++i)
			if (SDL_strcasecmp(sidekick_fire, settings3d_sidekick_fire_name(i)) == 0)
				settings3d.sidekick_fire = i;
	const char *hud = SDL_getenv("TYR3D_HUD");  // modern or classic
	if ((overridden_hud = hud != NULL))
		settings3d.hud_modern = SDL_strcasecmp(hud, "classic") != 0;
	const char *playfield = SDL_getenv("TYR3D_PLAYFIELD");  // wide or original
	if ((overridden_playfield = playfield != NULL))
		settings3d.playfield_wide = SDL_strcasecmp(playfield, "original") != 0;
	const char *menus = SDL_getenv("TYR3D_MENUS");  // modern or classic
	if ((overridden_menus = menus != NULL))
		settings3d.menus_modern = SDL_strcasecmp(menus, "classic") != 0;
	const char *screens = SDL_getenv("TYR3D_SCREENS");  // fill or integer
	if ((overridden_screens = screens != NULL))
		settings3d.screens_fill = SDL_strcasecmp(screens, "integer") != 0;
	const char *ui_scale = SDL_getenv("TYR3D_UI_SCALE");  // per cent
	if ((overridden_ui_scale = ui_scale != NULL))
		settings3d.ui_scale = SDL_clamp(SDL_atoi(ui_scale), 50, 200);
	if (SDL_getenv("TYR3D_SHOW_FPS") != NULL)  // 0 or 1, for a run
		settings3d.show_fps = SDL_atoi(SDL_getenv("TYR3D_SHOW_FPS")) != 0;
	const char *voices = SDL_getenv("TYR3D_VOICES");  // 0 or 1
	if ((overridden_voices = voices != NULL))
		settings3d.voices = SDL_atoi(voices) != 0;
}

void settings3d_changed(Settings3DField field)
{
	// What the player changed (in the menu, with F3 or F4) is theirs, overridden or not.
	switch (field)
	{
	case S3D_VIEW:
		chosen.view_3d = settings3d.view_3d;
		overridden_view_3d = false;
		break;
	case S3D_MODELS:
		chosen.models = settings3d.models;
		overridden_models = false;
		break;
	case S3D_SHADOWS:
		chosen.shadows = settings3d.shadows;
		overridden_shadows = false;
		break;
	case S3D_SSAO:
		chosen.ssao = settings3d.ssao;
		overridden_ssao = false;
		break;
	case S3D_EFFECTS:
		chosen.effects = settings3d.effects;
		overridden_effects = false;
		break;
	case S3D_SHAKE:
		chosen.shake = settings3d.shake;
		overridden_shake = false;
		break;
	case S3D_CAMERA:
		chosen.camera = settings3d.camera;
		break;
	case S3D_MUSIC:
		chosen.music_midi = settings3d.music_midi;
		overridden_music = false;
		break;
	case S3D_MOUSE:
		chosen.mouse_direct = settings3d.mouse_direct;
		overridden_mouse = false;
		break;
	case S3D_AUTOFIRE:
		chosen.autofire = settings3d.autofire;
		overridden_autofire = false;
		break;
	case S3D_SIDEKICK_FIRE:
		chosen.sidekick_fire = settings3d.sidekick_fire;
		overridden_sidekick_fire = false;
		break;
	case S3D_SPECIAL_AUTO:
		chosen.special_auto = settings3d.special_auto;
		overridden_special_auto = false;
		break;
	case S3D_HUD:
		chosen.hud_modern = settings3d.hud_modern;
		overridden_hud = false;
		break;
	case S3D_PLAYFIELD:
		chosen.playfield_wide = settings3d.playfield_wide;
		overridden_playfield = false;
		break;
	case S3D_MENUS:
		chosen.menus_modern = settings3d.menus_modern;
		overridden_menus = false;
		break;
	case S3D_SCREENS:
		chosen.screens_fill = settings3d.screens_fill;
		overridden_screens = false;
		break;
	case S3D_UI_SCALE:
		chosen.ui_scale = settings3d.ui_scale;
		overridden_ui_scale = false;
		break;
	case S3D_SOUNDFONT:
		SDL_strlcpy(chosen.soundfont, settings3d.soundfont, sizeof(chosen.soundfont));
		break;
	case S3D_VOICES:
		chosen.voices = settings3d.voices;
		chosen.voice_volume = settings3d.voice_volume;
		chosen.cube_autoplay = settings3d.cube_autoplay;
		overridden_voices = false;
		voiceover_settings_changed();
		break;
	case S3D_JUKEBOX:
		SDL_strlcpy(chosen.jukebox_look, settings3d.jukebox_look, sizeof(chosen.jukebox_look));
		break;
	case S3D_POINTER:
		chosen.pointer_size = settings3d.pointer_size;
		break;
	case S3D_DEBUG_KEYS:
		chosen.debug_keys = settings3d.debug_keys;
		break;
	case S3D_QUALITY:
		chosen.render_scale = settings3d.render_scale;
		chosen.upscaler = settings3d.upscaler;
		chosen.anti_aliasing = settings3d.anti_aliasing;
		chosen.sharpen = settings3d.sharpen;
		chosen.glow = settings3d.glow;
		chosen.fog = settings3d.fog;
		chosen.show_fps = settings3d.show_fps;
		break;
	case S3D_CONTROLLER:
		memcpy(chosen.pad_button, settings3d.pad_button, sizeof(chosen.pad_button));
		chosen.pad_deadzone = settings3d.pad_deadzone;
		chosen.pad_rumble = settings3d.pad_rumble;
		chosen.pad_analog = settings3d.pad_analog;
		chosen.pad_speed = settings3d.pad_speed;
		chosen.pad_curve = settings3d.pad_curve;
		break;
	}
}

void settings3d_save(ConfigSection *section)
{
	config_set_bool_option(section, "view_3d", overridden_view_3d ? chosen.view_3d : settings3d.view_3d, NO_YES);
	config_set_bool_option(section, "models", overridden_models ? chosen.models : settings3d.models, NO_YES);
	config_set_bool_option(section, "shadows", overridden_shadows ? chosen.shadows : settings3d.shadows, NO_YES);
	config_set_bool_option(section, "ssao", overridden_ssao ? chosen.ssao : settings3d.ssao, NO_YES);
	config_set_bool_option(section, "effects", overridden_effects ? chosen.effects : settings3d.effects, NO_YES);
	config_set_bool_option(section, "shake", overridden_shake ? chosen.shake : settings3d.shake, NO_YES);
	config_set_string_option(section, "camera", settings3d_camera_name(settings3d.camera));
	config_set_string_option(section, "music", (overridden_music ? chosen.music_midi : settings3d.music_midi) ? "midi" : "opl");
	config_set_string_option(section, "mouse", (overridden_mouse ? chosen.mouse_direct : settings3d.mouse_direct) ? "direct" : "original");
	config_set_bool_option(section, "special_auto", overridden_special_auto ? chosen.special_auto : settings3d.special_auto, NO_YES);
	config_set_string_option(section, "autofire", settings3d_autofire_name(overridden_autofire ? chosen.autofire : settings3d.autofire));
	config_set_string_option(section, "sidekick_fire",
	                         settings3d_sidekick_fire_name(overridden_sidekick_fire ? chosen.sidekick_fire : settings3d.sidekick_fire));
	config_set_string_option(section, "hud", (overridden_hud ? chosen.hud_modern : settings3d.hud_modern) ? "modern" : "classic");
	config_set_string_option(section, "playfield",
	                         (overridden_playfield ? chosen.playfield_wide : settings3d.playfield_wide) ? "wide" : "original");
	config_set_string_option(section, "menus", (overridden_menus ? chosen.menus_modern : settings3d.menus_modern) ? "modern" : "classic");
	config_set_string_option(section, "screens", (overridden_screens ? chosen.screens_fill : settings3d.screens_fill) ? "fill" : "integer");
	char percent[16];
	snprintf(percent, sizeof(percent), "%d", overridden_ui_scale ? chosen.ui_scale : settings3d.ui_scale);
	config_set_string_option(section, "ui_scale", percent);
	config_set_string_option(section, "soundfont", settings3d.soundfont);
	config_set_bool_option(section, "voices", overridden_voices ? chosen.voices : settings3d.voices, NO_YES);
	snprintf(percent, sizeof(percent), "%d", settings3d.voice_volume);
	config_set_string_option(section, "voice_volume", percent);
	config_set_bool_option(section, "cube_autoplay", settings3d.cube_autoplay, NO_YES);
	snprintf(percent, sizeof(percent), "%d", settings3d.pointer_size);
	config_set_string_option(section, "pointer_size", percent);
	config_set_string_option(section, "jukebox_look", settings3d.jukebox_look);
	config_set_bool_option(section, "debug_keys", settings3d.debug_keys, NO_YES);
	char name[16];
	config_set_string_option(section, "render_scale", settings3d_render_scale_name(settings3d_render_scale_index(settings3d.render_scale),
	                                                                              name, sizeof(name)));
	config_set_string_option(section, "upscaler", settings3d_upscaler_name(settings3d.upscaler));
	config_set_string_option(section, "anti_aliasing", settings3d_aa_name(settings3d.anti_aliasing));
	config_set_bool_option(section, "sharpen", settings3d.sharpen, NO_YES);
	config_set_bool_option(section, "show_fps", settings3d.show_fps, NO_YES);
	config_set_string_option(section, "glow", settings3d_glow_name(settings3d.glow));
	config_set_string_option(section, "fog", settings3d_fog_name(settings3d.fog));
	for (int a = 0; a < 6; ++a)
		config_set_string_option(section, pad_actions[a], settings3d_pad_button_name(settings3d.pad_button[a]));
	snprintf(percent, sizeof(percent), "%d", settings3d.pad_deadzone);
	config_set_string_option(section, "pad_deadzone", percent);
	config_set_string_option(section, "pad_rumble", settings3d_rumble_name(settings3d.pad_rumble));
	config_set_bool_option(section, "pad_analog", settings3d.pad_analog, NO_YES);
	config_set_string_option(section, "pad_speed", settings3d_pad_speed_name(settings3d.pad_speed));
	config_set_bool_option(section, "pad_curve", settings3d.pad_curve, NO_YES);
}

void settings3d_apply(void)
{
	video_set_3d_enabled(settings3d.view_3d);
	m3d_enabled = settings3d.models;
	rgpu_camera.tilt_degrees = cameras[settings3d.camera].tilt;
	rgpu_camera.fov_degrees = cameras[settings3d.camera].fov;
	rgpu_apply_camera_overrides();  // TYR3D_TILT and the like
	music_midi_enable(settings3d.music_midi);
	if (music_midi_available())
		music_midi_use(settings3d.soundfont);
}
