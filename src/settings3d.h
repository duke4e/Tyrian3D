/*
 * Tyrian3D: the player's 3D settings (plan M4.3), set in the setup menu ("3D...") and kept in
 * the [tyrian3d] section of opentyrian.cfg. Environment variables (TYR3D_2D, TYR3D_NO_MODELS,
 * TYR3D_SHADOWS, TYR3D_SSAO, TYR3D_SHAKE, TYR3D_TILT, TYR3D_VOICES, ...) override them for a run.
 */
#ifndef SETTINGS3D_H
#define SETTINGS3D_H

#include "opentyr.h"

#include "config_file.h"

typedef struct
{
	bool view_3d;   // the 3D view (else the original 2D screen); F3 toggles it
	bool models;    // models and generated volume (else flat sprites); F4 toggles it
	bool shadows;
	bool ssao;      // screen-space ambient occlusion: contact darkening under what stands, in hollows (render_gpu.c)
	bool effects;   // particles and the glow of shots
	bool shake;     // the view shakes at big blasts near the ship and at hits (p3d_shake; Destruct's too)
	int camera;     // a camera preset (settings3d_camera_name)
	bool music_midi;  // the music through a SoundFont as MIDI (else the emulated OPL chip)
	bool mouse_direct;  // the mouse moves the ship as far as it moves (else as in the original)
	int autofire;       // the guns fire by themselves (settings3d_autofire_name); not in network games and demos
	int sidekick_fire;  // sidekicks with charge stages and endless ammo, with the main fire (settings3d_sidekick_fire_name)
	bool special_auto;  // the special weapon (the Flare's kind) fires again whenever it's ready while fire is held (else a
	                    // press each, as the original); not in network games and demos
	bool hud_modern;    // a few gauges over the scene (else the original panel beside it)
	bool playfield_wide;  // the 3D view's wide playfield (l3d_field_wide), from the next level on
	bool menus_modern;    // the menus in the new style over the 3D view (ui.h), else the original screens
	bool screens_fill;    // with them, the old 320x200 screens fill the window's height (else as Scaling Mode says)
	int ui_scale;         // the size of the menus and the HUD, per cent (settings3d_ui_scale_*)
	char soundfont[64];   // the SoundFont the music plays through, by name (music_midi_use; "" the default)
	bool voices;          // the data cubes and story texts read aloud (voiceover.h)
	int voice_volume;     // their volume, 0-255 (as the music's and the samples')
	bool cube_autoplay;   // the store reads its data cubes aloud one after another as it opens (voiceover.h)
	int pointer_size;     // the modern pointer's size, window points (settings3d_pointer_*)
	char jukebox_look[16];  // the jukebox's visuals' look, by name (jukebox3d.h; "" the first)
	bool debug_keys;        // keys for trying levels out in any game: invincible, slower, faster (debugmode.h); off unless turned on
	// The Quality page (render_gpu_env.c scene_post; Be The Bullet Hell v2's graphics options):
	int render_scale;   // the 3D scene's resolution, per cent of the window's pixels (0: Auto, settings3d_render_scale_*)
	int upscaler;       // how it is scaled up to the window (S3D_UPSCALE_*)
	int anti_aliasing;  // S3D_AA_*
	bool sharpen;       // contrast-adaptive sharpening at full resolution (FSR 1 sharpens by itself)
	int glow;           // the radiance cascades' light from what glows: 0 off, 1 low, 2 high, 3 Auto (low up to 1440 lines)
	int fog;            // the lit volumes (clouds' fog, smoke): 0 off, 1 low, 2 medium, 3 high
	bool show_fps;      // the frames per second at the top left of the 3D view (render_gpu_3d.c fps_quads)
	// The Controller page (joystick.c: a controller SDL knows as a gamepad, by its standard buttons):
	int pad_button[6];  // the button of each action (fire, change fire, left sidekick, right sidekick, menu, pause): S3D_PAD_*
	int pad_deadzone;   // the left stick's dead zone, per cent of its travel
	int pad_rumble;     // vibration: 0 off, 1 low, 2 medium, 3 high
	bool pad_analog;    // the left stick moves the ship as far as it's pushed (else full speed each way, as the d-pad)
	int pad_speed;      // the stick's top speed (mainint.c pad_move): 0 slow, 1 normal (the keys'), 2 fast, 3 very fast
	bool pad_curve;     // the stick's speed on a curve (fine control near the middle), else as far as it's pushed
} Settings3D;

// A gamepad's buttons as the Controller page names them (joystick.c reads them; the triggers count as pressed past half).
enum { S3D_PAD_A, S3D_PAD_B, S3D_PAD_X, S3D_PAD_Y, S3D_PAD_LB, S3D_PAD_RB, S3D_PAD_LT, S3D_PAD_RT, S3D_PAD_L3, S3D_PAD_R3,
       S3D_PAD_BACK, S3D_PAD_START, S3D_PAD_NONE, S3D_PAD_COUNT };
const char *settings3d_pad_button_name(int button);
const char *settings3d_rumble_name(int rumble);
const char *settings3d_pad_speed_name(int speed);
float settings3d_pad_speed_pixels(int speed);  // pixels a game tick
int settings3d_deadzone_count(void);
int settings3d_deadzone_value(int i);
int settings3d_deadzone_index(int percent);

// (FSR 3 needs every moving instance's motion first: not offered yet.)
enum { S3D_UPSCALE_FSR1, S3D_UPSCALE_FSR3, S3D_UPSCALE_LANCZOS, S3D_UPSCALE_COUNT };  // (saved by name)
// (FSR 3: temporal, at any resolution, as v2's; the upscaler too where the scene is scaled up)
enum { S3D_AA_OFF, S3D_AA_FXAA, S3D_AA_SMAA, S3D_AA_SMAA_HIGH, S3D_AA_FSR3, S3D_AA_COUNT };
const char *settings3d_upscaler_name(int upscaler);
const char *settings3d_aa_name(int aa);
const char *settings3d_glow_name(int glow);
const char *settings3d_fog_name(int fog);
// The render scale's choices: count, the i-th (per cent, 0 Auto), its name, and which one a value is.
int settings3d_render_scale_count(void);
int settings3d_render_scale_value(int i);
const char *settings3d_render_scale_name(int i, char *buffer, size_t size);
int settings3d_render_scale_index(int percent);

extern Settings3D settings3d;

int settings3d_camera_count(void);
const char *settings3d_camera_name(int preset);

// The guns firing without the fire button: never (S3D_AUTOFIRE_OFF, as the original), all the time (S3D_AUTOFIRE_ON), or
// all the time while the shield is full and, while it isn't, only with the energy its recharging leaves
// (S3D_AUTOFIRE_SMART; mainint.c autofire_shot). The fire button fires as ever with each.
enum { S3D_AUTOFIRE_OFF, S3D_AUTOFIRE_ON, S3D_AUTOFIRE_SMART, S3D_AUTOFIRE_COUNT };
const char *settings3d_autofire_name(int mode);

// How the sidekicks that charge up (Tyrian 2000's charge stages: the Zica Supercharger's) and have endless ammo fire:
// only on their own key, as the original has it (S3D_SIDEKICK_HOLD), or by themselves while the main fire is held, at
// full charge (S3D_SIDEKICK_CHARGED) or as fast as they can, uncharged (S3D_SIDEKICK_RAPID). (The others fire with the
// main fire anyway, and those with ammo only on their key.)
enum { S3D_SIDEKICK_HOLD, S3D_SIDEKICK_CHARGED, S3D_SIDEKICK_RAPID, S3D_SIDEKICK_FIRE_COUNT };
const char *settings3d_sidekick_fire_name(int mode);

// The UI scale's choices (per cent): count, the i-th, and which one a value is (nearest).
int settings3d_ui_scale_count(void);
int settings3d_ui_scale_value(int i);
int settings3d_ui_scale_index(int percent);

// The pointer size's choices (window points): count, the i-th, its name, and which one a value is (nearest).
int settings3d_pointer_count(void);
int settings3d_pointer_value(int i);
const char *settings3d_pointer_name(int i);
int settings3d_pointer_index(int points);

// Reads the settings from their section (NULL: defaults), then the environment's overrides.
void settings3d_load(const ConfigSection *section);
void settings3d_save(ConfigSection *section);

// Makes the settings take effect (view, models, camera, music).
void settings3d_apply(void);

typedef enum { S3D_VIEW, S3D_MODELS, S3D_SHADOWS, S3D_EFFECTS, S3D_CAMERA, S3D_MUSIC, S3D_MOUSE, S3D_HUD, S3D_PLAYFIELD, S3D_MENUS,
               S3D_SCREENS, S3D_UI_SCALE, S3D_SOUNDFONT, S3D_VOICES, S3D_JUKEBOX, S3D_POINTER, S3D_SSAO, S3D_SHAKE,
               S3D_AUTOFIRE, S3D_SIDEKICK_FIRE, S3D_SPECIAL_AUTO, S3D_DEBUG_KEYS, S3D_QUALITY, S3D_CONTROLLER } Settings3DField;

// To be called when the player changed a setting (menu, F3, F4): it is saved as it is, whatever
// the environment overrode.
void settings3d_changed(Settings3DField field);

#endif /* SETTINGS3D_H */
