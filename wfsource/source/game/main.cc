#include <game/plant_settings.h>
#include "../../../engine/runtime_edit_all.hpp"
//==============================================================================
// main.cc:
// Copyright (c) 1994,1995,1996,1997,1999,2000,2001,2002,2003 World Foundry Group  
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//==============================================================================
// This program is free software; you can redistribute it and/or
// modify it under the terms of the GNU General Public License
// Version 2 as published by the Free Software Foundation
//
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with this program; if not, write to the Free Software
// Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.
// or see www.fsf.org

//==============================================================================
// Description: The main entry point of game engine
// Original Author: Ann Mei Chang
//==============================================================================

#define _MAIN_CC

#include <pigsys/pigsys.hp>
#include "game.hp"
#include "version.hp"
#include <hal/lifecycle.h>
#include <gfx/display.hp>
#include <gfx/vmem.hp>
#include <gfx/authored_view.hp>
#include <gfx/static_mesh.hp>

#if defined(__LINUX__) || defined(__ANDROID__)
	char szOadDir[ _MAX_PATH ];
#endif


#include "level.hp"
#include "runtime_profile.hp"
#include <game/scene_size_profile.hp>
#include "wallclock.hp"
#include <cstdlib>


#include <pigsys/pigsys.hp>
#include <cpplib/libstrm.hp>

#include "gamestrm.hp"
#include "level_menu.h"
#include "ui_font.hp"

//==============================================================================

int  gDebugPort = 7777;                 // default-on; --debug-port N overrides, --debug-port 0 disables
char gDebugBind[256] = "127.0.0.1";    // bind address; set by --debug-bind ADDR
extern "C" void WFScriptProfileEnable() __attribute__((weak));   // engine/stubs/scripting_zforth.cc; absent (null) in builds with another Forth or none
int  gFrameStepSmokeCount = 0;          // >0 = run --frame-step-smoke=N path
bool gFrameRateChecks = false;         // runtime mailbox probes, diagnostics only
bool gFrameStepNoSwap = false;         // exercise externally presented frame steps
bool gWfmutSmoke          = false;      // true = run --wfmut-smoke path
bool gMemoryTest          = false;      // true = run --memory-test and exit (no level, no window)
// --capture-frame=N=<path.png>: write backend frame N to a PNG. macOS/Metal
// only today (hal/macos/display_macos.cc renders offscreen); a no-op elsewhere.
// N counts frames that actually reached the backend, not engine steps — the two
// differ whenever the camera has no valid view. See the macOS Metal plan Phase 2.
int         gCaptureFrame = 0;
const char* gCapturePath  = nullptr;
// --windowed: open a real window (macOS Phase 4). Opt-in rather than default so
// the existing headless CI smoke keeps running exactly as it did in Phases 2-3,
// and so a machine with no window-server session is never asked for a window it
// cannot provide. Ignored on platforms whose HAL already owns a window.
// hal/macos/platform_main.cc also sets it when the bundle is launched with no
// arguments (a Finder double-click), which has no other way to ask for one.
bool        gWindowed     = false;
bool gWfmutThreadTest     = false;      // true = run --wfmut-thread-test (X5 death-test)
int  gFrameStepCycles = 1;              // --cycles=N: how many Load/Unload cycles to run
// Always defined: rooms.cc/level.cc reference it unconditionally as a runtime
// guard. Only ever set true under --editor, which is itself WF_ENABLE_EDITOR-gated,
// so in the game build it stays false (guards behave exactly as before the editor work).
bool gEditorMode = false;               // --editor: wf-edit drives the engine via RunEditor
#if DO_TEST_CODE
int  gDebugPrintActors = 0;             // 1 = print idx/mesh/mobility/pos per actor at construction (debug builds only)
#endif

// theGame global removed 2026-05-18 (Phase 0b WFGame de-globaling). WFGame
// is now instantiated in PIGSMain (see below) and passed by reference to Level;
// other engine code that needs WFGame state goes through Level's parent ref.
//
// gSoundEnabled / gCDEnabled also removed 2026-05-18 — write-only globals
// (set by -sound / -cd CLI flags, never read anywhere). The corresponding
// CLI flag handlers below were also dropped. Audio is governed by gMusicPlayer
// (audio/linux/music.cc) and gSoundDevice (audio/linux/device.cc) instead.

#if defined(DESIGNER_CHEATS)
bool bRecordVideo = false;
int  wf_hud_score = 0;
int  wf_hud_timer = 0;
int  wf_hud_lives = 0;
int  wf_hud_marble_state = 0;
int  wf_hud_marble_falls = 0;
int  wf_hud_game_over = 0;
int  wf_hud_entering_initials = 0;
char wf_hud_initials[4] = {'A','A','A','\0'};
int  wf_hud_initials_pos = 0;
// PILOT T:/TH: HUD text. Written by InEngineMailboxHost::Type() in scripting_pilot.cc;
// rendered in DrawHud() (display.cc). Ring of 4 lines; wf_hud_pilot_pending accumulates
// TH: (no-newline) fragments until T: flushes them as a complete line.
char wf_hud_pilot[4][128]  = {};
int  wf_hud_pilot_count    = 0;   // monotonically increasing; slot = count % 4
char wf_hud_pilot_pending[128] = {};
// Moon Site 01 position-display HUD overlay — see docs/plans/2026-05-31-position-display-hud-overlay-on-the-moon-level-tex.md
int   wf_moon_overlay_enabled    = 0;
float wf_moon_player_x_m         = 0.0f;
float wf_moon_player_y_m         = 0.0f;
float wf_moon_player_z_m         = 0.0f;
float wf_moon_player_heading_rev = 0.0f;
// Moon lander launch sequence — see docs/plans/2026-06-02-moon-lander-launch-sequence.md
int   wf_moon_launch_phase       = 0;        // 0=idle, 1=countdown, 2=ignition, 3=ascent
float wf_moon_launch_t_minus     = 0.0f;     // seconds until launch (phase 1) or since ignition (phase ≥ 2)
#endif

bool bPerspectiveCorrection = false;
bool bRenderZs = false;
bool bRenderZb = !bRenderZs;

bool bLinearMalloc = false;

#if defined(DO_PROFILE)
bool bProfileMemLoad = false;
bool bProfileMainLoop = true;
#endif
bool printFrameRate = false;

// Fake value for simulating a constant framerate (for debugging only!)
Scalar FakeFrameRate = SCALAR_CONSTANT(0);				// can't use this in global space ->Scalar::zero;

bool bUsePrepreparedModels = true;	// -Tpsx should change this
bool bShowWindow = true;

#if defined(JOYSTICK_RECORDER)
#pragma message("INCLUDING JOYSTICK RECORDER CODE")
bool bJoyPlayback = false;		// Set true to enable joystick playback
std::ifstream* joystickInputFile;	// istream for joystick data
#endif


const char szRate[] = "rate";

#if SW_DBSTREAM > 0

void
usage( int argc, char* argv[] )
{
   (void) argc;
   (void) argv;
	std::cout << "Usage : " << __GAME__ << " {switches} <level #>" << std::endl;
	std::cout << "Switches:" << std::endl;
	std::cout << "\t--frame-profile\tReport CPU frame sections and counts every five seconds" << std::endl;
    std::cout << "\t--scene-size=WxH[,WxH...]\tProfile a GL scene size or cycle sizes every 15 seconds" << std::endl;
	std::cout << "\t--pacing-profile\tReport frame CPU and wall boundaries including Android EGL swap" << std::endl;
	std::cout << "\t--render-profile\tAlso sample exclusive render CPU and supported GPU lighting passes" << std::endl;
	std::cout << "\t--no-fps\tHide the default bottom-right frame-rate counter" << std::endl;
	std::cout << "\t--static-mesh=0|1\tDraw meshes from static GPU buffers (default 1; env WF_STATIC_MESH)" << std::endl;
	std::cout << "\t--static-mesh-cull=exact|fast\tStatic-mesh back-face test (default exact)" << std::endl;
	std::cout << "\t--static-mesh-check\tStatic-mesh self-check, as WF_STATIC_MESH_CHECK=1 (debug; slow)" << std::endl;
	std::cout << "\t--static-mesh-shared-index=0|1\tShare one static-mesh index buffer (default 1)" << std::endl;
	std::cout << "\t--static-mesh-bake-budget=N\tFaces baked per frame at most (default 4000, 0 = no limit)" << std::endl;
	std::cout << "\t-p<stream initial><stream output>, where:" << std::endl;
	std::cout << "\t\t<stream initial> can be any of:" << std::endl;
	std::cout << "\t\t\tw=warnings (defaults to standard err)" << std::endl;
	std::cout << "\t\t\te=errors (defaults to standard err)" << std::endl;
	std::cout << "\t\t\tf=fatal (defaults to standard err)" << std::endl;
	std::cout << "\t\t\ts=statistics (defaults to null)" << std::endl;
	std::cout << "\t\t\tp=progress (defaults to null)" << std::endl;
	std::cout << "\t\t\td=debugging  (defaults to null)" << std::endl;
	std::cout << "\t\t<stream output> can be any of:" << std::endl;
	std::cout << "\t\t\tn=null, no output is produced" << std::endl;
	std::cout << "\t\t\ts=standard out" << std::endl;
	std::cout << "\t\t\te=standard err" << std::endl;
	std::cout << "\t\t\tm#=monochrome dispay, # = which window" << std::endl;
	std::cout << "\t\t\tf<filename>=output to filename" << std::endl;
	std::cout << "\t-s<stream initial><stream output>, where:" << std::endl;
	std::cout << "\t\t<stream initial> can be any of:" << std::endl;

#define STREAMENTRY(stream,where,initial,helptext) std::cout << "\t\t\t" << initial << "=" << helptext << std::endl;
#define EXTERNSTREAMENTRY(stream,where,initial,helptext) std::cout << "\t\t\t" << initial << "=" << helptext << std::endl;
#include "gamestrm.inc"
#undef STREAMENTRY
#undef EXTERNSTREAMENTRY

	std::cout << "\t\t<stream output> (same as above)" << std::endl;

	std::cout << "\t-l<stream initial><stream output>, where:" << std::endl;
	std::cout << "\t\t<stream initial> can be any of:" << std::endl;
#define STREAMENTRY(stream,where,initial,helptext) std::cout << "\t\t\t" << initial << "=" << helptext << std::endl;
#include <libstrm.inc>
#undef STREAMENTRY
	std::cout << "\t\t<stream output> (same as above)" << std::endl;

    std::cout << "\t-paranoid\tPerform insanely slow error checks" << std::endl;
    std::cout << "\t-record_video\tRecord gameplay to output.mp4 via ffmpeg" << std::endl;
    std::cout << "\t--vram-width N\t\tTotal VRAM box width  (default " << Display::VRAMWidth  << ")" << std::endl;
    std::cout << "\t--vram-height N\t\tTotal VRAM box height (default " << Display::VRAMHeight << ")" << std::endl;
    std::cout << "\t--vram-slot-width N\tTransient texture slot width  (default " << VideoMemory::VRAMTransientWidth  << ")" << std::endl;
    std::cout << "\t--vram-slot-height N\tTransient texture slot height (default " << VideoMemory::VRAMTransientHeight << ")" << std::endl;
    std::cout << "\t--vram-perm-width N\tPermanent texture slot width  (default " << VideoMemory::VRAMPermanentWidth  << ")" << std::endl;
    std::cout << "\t--vram-perm-height N\tPermanent texture slot height (default " << VideoMemory::VRAMPermanentHeight << ")" << std::endl;
    std::cout << "\t-zs\t\tZ-Sorted" << std::endl;
    std::cout << "\t-zb\t\tZ-Buffered" << std::endl;
	std::cout << "\t-nologo\t\tDon't display company logos" << std::endl;
//			std::cout << "\t-framerate\tPrint framerate" << std::endl;
	std::cout << "\t-" << szRate << "N\t\tSimulate a frame rate of N Hz" << std::endl;
	std::cout << "\t-profmemload\tProfile memory usage during load" << std::endl;
	std::cout << "\t-profmainloop\tProfile cpu usage during main game loop" << std::endl;
	std::cout << "\t-lmalloc\tUse linear malloc() instead of C runtime malloc()" << std::endl;
	std::cout << "\t-width=N -height=N\tWindow / recording size in pixels (default 640x480)" << std::endl;
	std::cout << "\t-xpos=N -ypos=N\tWindow position" << std::endl;
	std::cout << "\t-fullscreen\tFullscreen at the screen's size; -window for a window" << std::endl;
	std::cout << "\t-sound\t\tEnable Sound" << std::endl;
	std::cout << "\t-cd\t\tenable CD" << std::endl;
#if defined(JOYSTICK_RECORDER)
	std::cout << "\t-joy<filename>\tPlay back joystick input from <filename>" << std::endl;
#endif
#if DO_DEBUGGING_INFO
	std::cout << "\t-breaktime<time>\tcause debugger break at time <time>" << std::endl;
#endif
	DBSTREAM1( std::cout << "CALLING PIGSExit()" << std::endl; )
	PIGSExit();
}

#endif

//==============================================================================
// command line parsing
// returns index of first argv which doesn't contain a '-' switch

int
ParseCommandLine(int argc, char** argv)
{
    wf_profile::sceneSizes() = {};
	int index;
	for( index=1; index < argc && argv[index] && ((*argv[index] == '-') || (*argv[index] == '/')); ++index)
	{
#if 0
#endif

		DBSTREAM1( std::cout << argv[index] << std::endl; )

		if ( 0 )
			;
		else if ( argv[index][1] == 'L' && argv[index][2] != 0 )
		{
			extern const char* gLevelOverridePath;
			gLevelOverridePath = argv[index] + 2;
			DBSTREAM1( cprogress << "Level override path: " << gLevelOverridePath << std::endl; )
		}
		// Window switches are consumed by the platform layer (ParseWindowSwitches in
		// hal/<platform>/platform_init.cc) before we get here. They must be recognised
		// explicitly, because the single-letter fallbacks below match by first character:
		// "-height=960" used to hit the 'h' (help) branch and exit 1 (2026-09-19).
		else if ( strncmp( argv[index]+1, "width=", 6 ) == 0 || strncmp( argv[index]+1, "height=", 7 ) == 0 ||
		          strncmp( argv[index]+1, "xpos=", 5 ) == 0  || strncmp( argv[index]+1, "ypos=", 5 ) == 0 ||
		          strcmp( argv[index]+1, "window" ) == 0     || strcmp( argv[index]+1, "fullscreen" ) == 0 )
			;
		else if ( strncmp( argv[index]+1, "-debug-port", 11 ) == 0 && argv[index+1] )
		{
			gDebugPort = atoi( argv[index+1] );
			++index;
			DBSTREAM1( cprogress << "Debug bridge port: " << gDebugPort << std::endl; )
		}
		else if ( strncmp( argv[index]+1, "-debug-bind", 11 ) == 0 && argv[index+1] )
		{
			strncpy( gDebugBind, argv[index+1], sizeof(gDebugBind) - 1 );
			gDebugBind[sizeof(gDebugBind)-1] = '\0';
			++index;
			DBSTREAM1( cprogress << "Debug bridge bind: " << gDebugBind << std::endl; )
		}
#if defined(WF_RUNTIME_EDIT_ALL)
        else if ( strcmp(argv[index], "--edit-all")==0 ) {
            wfprops::editAllEnabled() = true;
        }
#endif
        else if ( strncmp(argv[index], "--plant-",8)==0 ) {
            std::fprintf(stderr,"wf_game: removed plant CLI override: %s; author settings on the level's settings actor\n",argv[index]);
            std::exit(2);
        }
        // --property=Schema.Key=Value (repeatable): a launch override, applied each time a level
        // registry loads (wfprops::launchOverrides, engine/runtime_properties.hpp).
        else if ( strncmp(argv[index], "--property=",11)==0 ) {
            const char* spec=argv[index]+11;const char* dot=strchr(spec,'.');const char* eq=dot?strchr(dot+1,'='):nullptr;
            if(!dot||dot==spec||!eq||eq==dot+1) {
                std::fprintf(stderr,"wf_game: malformed %s; expected --property=Schema.Key=Value\n",argv[index]);
                std::exit(2);
            }
            wfprops::launchOverrides().set(std::string(spec,dot),std::string(dot+1,eq),std::string(eq+1));
        }
        // --authored-aspect=N / --maximum-aspect=N: override the level's Authored aspect and
        // Maximum aspect (gfx/authored_view.hp). A test and override path: CI uses it to prove
        // the view on a published level that predates the two settings.
        else if ( wfview::parseArgument(argv[index]) )
            ;
		else if ( strcmp( argv[index]+1, "-no-fps" ) == 0 )
		{
			fpscounter::enabled = false;
		}
        // --open-form[=Sheet]: open the level's settings form, on that sheet, once the level runs. For a frame-rate
        // measurement or a picture on a device whose buttons a test must not press.
        else if (strcmp(argv[index], "--open-form") == 0 || strncmp(argv[index], "--open-form=", 12) == 0)
        {
            const char* sheet = strchr(argv[index], '=');
            wfprops::openAtStart() = {true, sheet ? sheet + 1 : ""};
        }
        else if (strncmp(argv[index], "--scene-size=", 13) == 0)
        {
            if (!wf_profile::sceneSizes().parse(argv[index]+13)) {
                std::fprintf(stderr, "wf_game: expected --scene-size=WxH with 1 to 16 positive size pairs separated by commas\n");
                std::exit(2);
            }
            wf_profile::enable();
        }
		else if ( strcmp( argv[index]+1, "-frame-profile" ) == 0 )
		{
			wf_profile::enable();
		}
		// Android: finished frames replace each other instead of waiting for the screen, so the frame count shows what
		// a frame really costs rather than a whole number of refreshes. For measuring only.
		else if (strcmp(argv[index], "--profile-uncapped") == 0)
		{
			wf_profile::enable();
			wf_profile::uncapped() = true;
		}
		else if (strcmp(argv[index], "--pacing-profile") == 0)
        {
            wf_profile::enable();
            wf_profile::pacing().enabled = true;
        }
        else if (strcmp(argv[index], "--render-profile") == 0)
        {
            wf_profile::enableRender();
        }
		// E3 static mesh buffers (gfx/static_mesh.hp): on by default; =0 streams
		// every mesh through DrawTriangle as before. Wins over WF_STATIC_MESH.
		else if ( strcmp( argv[index], "--static-mesh=0" ) == 0 || strcmp( argv[index], "--static-mesh=1" ) == 0 )
			StaticMeshSetSwitch( argv[index][14] == '1' );
		else if ( strcmp( argv[index], "--static-mesh-cull=exact" ) == 0 || strcmp( argv[index], "--static-mesh-cull=fast" ) == 0 )
			StaticMeshSetFastCull( strcmp( argv[index] + 19, "fast" ) == 0 );
		else if ( strcmp( argv[index], "--static-mesh-check" ) == 0 )
			StaticMeshSetCheck( true );
		else if ( strcmp( argv[index], "--static-mesh-shared-index=0" ) == 0 || strcmp( argv[index], "--static-mesh-shared-index=1" ) == 0 )
			StaticMeshSetSharedIndex( strcmp( argv[index], "--static-mesh-shared-index=1" ) == 0 );
		else if ( strncmp( argv[index], "--static-mesh-bake-budget=", 26 ) == 0 )
			StaticMeshSetBakeBudget( atoi( argv[index] + 26 ) );
		else if ( strcmp( argv[index]+1, "-script-profile" ) == 0 )
		{
			if ( WFScriptProfileEnable ) WFScriptProfileEnable();
			DBSTREAM1( cprogress << "Script profiler on" << std::endl; )
		}
		else if ( strcmp( argv[index]+1, "-frame-rate-checks" ) == 0 )
			gFrameRateChecks = true;
		else if ( strcmp( argv[index]+1, "-frame-step-no-swap" ) == 0 )
			gFrameStepNoSwap = true;
		else if ( strncmp( argv[index]+1, "-frame-step-smoke=", 18 ) == 0 )
		{
			gFrameStepSmokeCount = atoi( argv[index] + 1 + 18 );
			DBSTREAM1( cprogress << "Frame-step API smoke: " << gFrameStepSmokeCount << " frames" << std::endl; )
		}
		else if ( strncmp( argv[index]+1, "-capture-frame=", 15 ) == 0 )
		{
			// --capture-frame=N=<path.png>
			const char* spec = argv[index] + 1 + 15;
			const char* eq   = strchr( spec, '=' );
			if ( eq && eq[1] )
			{
				if ( gCaptureFrame > 0 )
				{
					// gCaptureFrame is a scalar — only one capture per run is
					// supported, so a second flag silently overwrote the first.
					std::cerr << "wf_game: WARNING: --capture-frame given more "
					             "than once; only the last (" << (eq + 1)
					          << ") wins" << std::endl;
				}
				gCaptureFrame = atoi( spec );
				gCapturePath  = eq + 1;
			}
			AssertMsg( gCaptureFrame > 0 && gCapturePath,
			           "--capture-frame wants N=<path.png>, got: " << spec );
			DBSTREAM1( cprogress << "Capture frame " << gCaptureFrame
			                     << " -> " << gCapturePath << std::endl; )
		}
		else if ( strncmp( argv[index]+1, "-menu-input=", 12 ) == 0 )
		{
			// --menu-input=down,down,a,wait:90,back,quit: scripted input for the level
			// menu and back/quit requests in levels (game/level_menu.h, the tests).
			std::string err;
			if ( !levelmenu::Script().Parse( argv[index] + 1 + 12, &err ) )
			{
				std::cerr << "wf_game: " << err << std::endl;
				exit( 1 );
			}
		}
		else if ( strcmp( argv[index]+1, "-windowed" ) == 0 )
		{
			gWindowed = true;
			DBSTREAM1( cprogress << "Windowed mode requested" << std::endl; )
		}
		else if ( strcmp( argv[index]+1, "-memory-test" ) == 0 )
		{
			gMemoryTest = true;
			DBSTREAM1( cprogress << "memory pool-array test enabled" << std::endl; )
		}
		else if ( strcmp( argv[index]+1, "-wfmut-smoke" ) == 0 )
		{
			gWfmutSmoke = true;
			DBSTREAM1( cprogress << "wfmut smoke enabled" << std::endl; )
		}
		else if ( strcmp( argv[index]+1, "-wfmut-thread-test" ) == 0 )
		{
			gWfmutThreadTest = true;
			DBSTREAM1( cprogress << "wfmut cross-thread death-test enabled" << std::endl; )
		}
		else if ( strncmp( argv[index]+1, "-cycles=", 8 ) == 0 )
		{
			gFrameStepCycles = atoi( argv[index] + 1 + 8 );
			AssertMsg(gFrameStepCycles >= 1, "--cycles=N requires N>=1");
			DBSTREAM1( cprogress << "Frame-step API cycles: " << gFrameStepCycles << std::endl; )
		}
#if defined(WF_ENABLE_EDITOR)
		else if ( strcmp( argv[index]+1, "-editor" ) == 0 )
		{
			gEditorMode = true;
			DBSTREAM1( cprogress << "Editor mode (wf-edit drives RunEditor)" << std::endl; )
		}
#endif
#if DO_TEST_CODE
		else if ( strcmp( argv[index]+1, "-debug-print-actors" ) == 0 )
		{
			gDebugPrintActors = 1;
			DBSTREAM1( cprogress << "Debug print actors enabled" << std::endl; )
		}
#endif
		else if ( strncmp( argv[index]+1, (char*)szRate, strlen( szRate ) ) == 0)
		{
		    int value = atoi( argv[index] + strlen( szRate ) + 1 );
			// `-rateN` means "simulate a fixed N Hz clock" (see
			// docs/command-line-switches.md), and it is the only lever that makes
			// a run reproducible: level.cc:821 advances the level clock by
			// FakeFrameRate instead of the wall-clock delta. Until 2026-09-21 the
			// computed rate was immediately overwritten by a hardcoded 0.05, so
			// every -rateN silently meant 20 Hz and `value` was a dead store.
			// Found while building the macOS/Linux matched-frame capture, which
			// depends on this flag doing what it says.
			if ( value > 0 )
				FakeFrameRate = Scalar::one / Scalar(value,0);
			else
				FakeFrameRate = SCALAR_CONSTANT(0.05);   // bare -rate: 20 Hz
			DBSTREAM1( cerror << "Fake clock delta = " << FakeFrameRate << std::endl; )
		}
#if defined(DESIGNER_CHEATS)
        else if ( strcmp( argv[index]+1, "record_video" ) == 0 )
            bRecordVideo = true;
#endif
        // Runtime VRAM overrides — must be applied before Display/VideoMemory
        // is constructed below. See
        // docs/plans/2026-05-30-runtime-vram-cli-overrides.md.
        else if ( strncmp( argv[index]+1, "-vram-width=", 12 ) == 0 )
            Display::VRAMWidth  = atoi( argv[index] + 13 );
        else if ( strncmp( argv[index]+1, "-vram-height=", 13 ) == 0 )
            Display::VRAMHeight = atoi( argv[index] + 14 );
        else if ( strncmp( argv[index]+1, "-vram-slot-width=", 17 ) == 0 )
            VideoMemory::VRAMTransientWidth  = atoi( argv[index] + 18 );
        else if ( strncmp( argv[index]+1, "-vram-slot-height=", 18 ) == 0 )
            VideoMemory::VRAMTransientHeight = atoi( argv[index] + 19 );
        else if ( strncmp( argv[index]+1, "-vram-perm-width=", 17 ) == 0 )
            VideoMemory::VRAMPermanentWidth  = atoi( argv[index] + 18 );
        else if ( strncmp( argv[index]+1, "-vram-perm-height=", 18 ) == 0 )
            VideoMemory::VRAMPermanentHeight = atoi( argv[index] + 19 );
		else if ( strcmp( argv[index]+1, "zb" ) == 0 )
		{
			bRenderZb = true;
			bRenderZs = false;
		}
		else if ( strcmp( argv[index]+1, "zs" ) == 0 )
		{
			bRenderZs = true;
			bRenderZb = false;
		}
#if defined(JOYSTICK_RECORDER)
		else if ( memcmp( argv[index]+1, "joy", 3 ) == 0 )
		{
			AssertMsg( strlen(argv[index]+1) > 3, "The -joy option requires a filename" );
			bJoyPlayback = true;
			joystickInputFile = new (HALLmalloc) std::ifstream(argv[index]+4);
			AssertMsg( joystickInputFile->good(), "Unable to open file <" << argv[index]+4 << "> for joystick input" );
		}
#endif
#if defined(DO_PROFILE)
		else if ( strcmp( argv[index]+1, "profmemload" ) == 0 )
			bProfileMemLoad = true;
		else if ( strcmp( argv[index]+1, "profmainloop" ) == 0 )
			bProfileMainLoop = true;
#endif
#if DO_DEBUGGING_INFO
		else if ( memcmp( argv[index]+1, "breaktime=", 10 ) == 0 )
		{
			AssertMsg( strlen(argv[index]+1) > 10, "The -breaktime= option requires a time" );
			extern Scalar WALL_CLOCK_BREAKPOINT_VALUE;
#if defined(SCALAR_TYPE_FIXED)
         int32 value = atoi( argv[index] + 1 + 10 );
        WALL_CLOCK_BREAKPOINT_VALUE = Scalar::FromFixed32(value);
#elif defined(SCALAR_TYPE_FLOAT) || defined(SCALAR_TYPE_DOUBLE)
         double value;
         sscanf(argv[index] + 1 + 10, "%lf",&value);
         WALL_CLOCK_BREAKPOINT_VALUE = Scalar::FromDouble(value);
#else
#error SCALAR TYPE not defined
#endif

		}
#endif
#if DEBUG > 0
        else if ( strcmp( argv[index]+1, "lmalloc" ) == 0 )
            bLinearMalloc = true;
        // -sound and -cd CLI flags removed 2026-05-18 — they set gSoundEnabled
        // / gCDEnabled which had no readers. Use the audio-specific globals in
        // audio/linux/{music,device}.cc to control audio behaviour instead.
#endif
#if SW_DBSTREAM > 0
		else if ( tolower( *( argv[index]+1 ) ) == 'p' )
			RedirectStandardStream(argv[index]+2);
		else if ( tolower( *( argv[index]+1 ) ) == 's' )
			RedirectGameStream(argv[index]+2);
		else if ( tolower( *( argv[index]+1 ) ) == 'l' )
			RedirectLibraryStream(argv[index]+2);
#endif

// kts: printframerate should be removed from release
#if defined(DESIGNER_CHEATS)
		else if ( strcmp( argv[index]+1, "f" ) == 0 )
		{
			  printFrameRate = true;
			  DBSTREAM1( std::cout << "PrintFrameRate on" << std::endl; )
	 	}
#endif
#if SW_DBSTREAM > 0
		else if ( strcmp( argv[index]+1, "h" ) == 0 || strcmp( argv[index]+1, "help" ) == 0 || strcmp( argv[index]+1, "-help" ) == 0 )
	  	{
			usage( argc, argv );
         sys_exit(1);
  		}
#endif		// SW_DBSTREAM > 0
#if DO_ASSERTIONS
		else
			DBSTREAM1( cerror << "game Error: Unrecognized command line switch \"" <<
				*(argv[index]+1) << "\"" << std::endl );
#endif
	 }

	return(index);
	}






void
PIGSMain( int argc, char* * argv )
{

//	ERR_SET_LOG(3);

	AssertMsg( true & 1, "True must have low bit set [required for bitfield memory optimization]" );


	DBSTREAM1( std::cout << __GAME__ << " v" << (char*)szVersion; )

	DBSTREAM1( std::cout << ", Built:" << (char*)szDate << "," << (char*)szTime << " by " << szBuildUser << std::endl; )
	// WF_WALL_CLOCK=HH:MM:SS[.mmm][@rate]: a malformed value stops the engine here, loudly.
	{
		std::string wallErr;
		if ( !wf::TheWallClock().initFromEnvironment( wallErr ) ) {
			std::fprintf( stderr, "wf_game: %s\n", wallErr.c_str() );
			std::exit( 2 );
		}
	}
	const char* fpsChecks = std::getenv("WF_FRAME_RATE_CHECKS");
	gFrameRateChecks = fpsChecks && std::strcmp(fpsChecks, "1") == 0;
	int commandIndex = ParseCommandLine(argc,argv);

	// --memory-test: pure allocator self-check (memory/pooltest.cc). Runs before
	// any Display/Level/asset work so it stays usable on a headless CI box, and
	// exits with the failure count so ctest sees a red on regression.
	if (gMemoryTest)
	{
#ifdef WF_SELF_TESTS
		extern int TestPoolArrays();
		std::_Exit( TestPoolArrays() );
#else
		// Shipping builds leave the self-tests out (CMake WF_SELF_TESTS=OFF). Say so and
		// fail, so a caller cannot take a test that never ran for one that passed.
		fprintf( stderr, "--memory-test: not in this build (configured with WF_SELF_TESTS=OFF)\n" );
		std::_Exit( 2 );
#endif
	}


#if defined(JOYSTICK_RECORDER)
	// check for conflicting time-related options
	if (FakeFrameRate != Scalar::zero)
		AssertMsg( !bJoyPlayback, "-joy and -rate options can't be used at the same time." );
	if(bJoyPlayback)
		printf("Playing back joystick file\n");
#endif

#pragma message ("kts: should not read level from command line (leave until profiling is done!)")
	int nStartingLevel = -1;
	if (argc-commandIndex > 0)
		nStartingLevel = atoi( argv[ commandIndex ] );
	DBSTREAM1( std::cout << "argc = " << argc << ", commandIndex = " << commandIndex << std::endl; )
	DBSTREAM1( cver << "Level=" << nStartingLevel << std::endl; )

#if 0
#endif

#pragma message( "System streams should be in HAL [framework]" )
#if SW_DBSTREAM > 0
	cerror << "cerror:" << std::endl;
	cwarn << "cwarn:" << std::endl;
	cstats << "cstats:" << std::endl;
	cprogress << "cprogress:" << std::endl;
	cdebug << "cdebug:" << std::endl;

	cflow << "cflow:" << std::endl;
	cmovement << "cmovement:" << std::endl;
	cactor << "cactor:" << std::endl;
	clevel << "clevel:" << std::endl;
	ctool << "ctool:" << std::endl;
	ccamera << "ccamera:" << std::endl;
	cmem << "cmem:" << std::endl;
#endif
#if SW_DBSTREAM > 0
	DBSTREAM1( cver << __GAME__ " Ver " << (char*)szVersion << ", Built:" << (char*)szDate << "," << (char*)szTime << " by " << szBuildUser << std::endl; )
	DBSTREAM1( cver << "DBSTREAMS "; )
#	ifdef DO_PROFILE
	cver << "PROFILE ";
#	endif
#endif

	// The UI font (game/ui_font.hp) before anything can draw a menu or a HUD:
	// a missing or invalid atlas stops here with one "UI_FONT unavailable" line
	// (docs/plans/2026-10-17-settings-editor-font.md, F6). Every platform and
	// host (wf-edit's --editor mode too) comes through PIGSMain.
	extern const char* gLevelOverridePath;
	wfui::LoadOrDie(gLevelOverridePath != nullptr);
	DBSTREAM1( cprogress << "main::constructing the game" << std::endl; )
   WFGame* game = new (HALLmalloc) WFGame( nStartingLevel );
	assert( ValidPtr( game ) );

	int wfmutFailures = 0;
	if (gFrameStepSmokeCount > 0)
	{
		DBSTREAM1( cprogress << "main::frame-step API smoke (" << gFrameStepSmokeCount
		                     << " frames × " << gFrameStepCycles << " cycles)" << std::endl; )
		game->SmokeRunFrameStep( gFrameStepSmokeCount, gFrameStepCycles );
	}
#if (defined(WF_DEBUG_BRIDGE) && !defined(WF_RUNTIME_DIAGNOSTICS)) || defined(WF_ENABLE_EDITOR)
	else if (gWfmutSmoke)
	{
		DBSTREAM1( cprogress << "main::wfmut smoke" << std::endl; )
		wfmutFailures = game->RunWfmutSmoke( );
	}
	else if (gWfmutThreadTest)
	{
		DBSTREAM1( cprogress << "main::wfmut cross-thread death-test" << std::endl; )
		game->RunWfmutThreadTest( );   // expected to abort inside the guard
	}
#endif
#if defined(WF_ENABLE_EDITOR)
	else if (gEditorMode)
	{
#if defined(__EMSCRIPTEN__)
		// Browser: invert the editor loop onto the frame scheduler (does not
		// return; the browser drives WebTickEditor). Mirrors RunLevelWeb above.
		DBSTREAM1( cprogress << "main::editor mode (RunEditorWeb)" << std::endl; )
		game->RunEditorWeb( );
		// unreachable
#else
		DBSTREAM1( cprogress << "main::editor mode (RunEditor)" << std::endl; )
		game->RunEditor( );
#endif
	}
#endif
	else
	{
		if (gWfmutSmoke)
		{
			std::fprintf(stderr,
			    "wf_game: --wfmut-smoke requires WF_DEBUG_BRIDGE or WF_ENABLE_EDITOR build\n");
			std::_Exit(2);
		}
		DBSTREAM1( cprogress << "main::running game script" << std::endl; )
		game->RunGameScript( );
	}

	DBSTREAM1( cprogress << "Game over: shutting down the game" << std::endl; )

	// WFGame destruction needs the GL context + X window alive — Display's
	// destructor calls into mesa's window-close path (XSetInputFocus, etc.)
	// which segfaults if HALCloseWindow ran first. Tear down WFGame, then
	// close the window.
	MEMORY_DELETE(HALLmalloc,game,WFGame);

	HALCloseWindow();

#if defined(JOYSTICK_RECORDER)
	if (bJoyPlayback)
		MEMORY_DELETE( HALLmalloc, joystickInputFile, ifstream );
#endif

	DBSTREAM1( cprogress << "Calling PIGSExit()" << std::endl; )
	if (gWfmutSmoke && wfmutFailures != 0)
	{
		// Smoke wants a non-zero exit code so CI / scripts can detect failure.
		// Skip PIGSExit's normal cleanup-and-return path; std::_Exit avoids
		// running global destructors that the engine isn't designed to tolerate
		// after HALCloseWindow.
		std::_Exit(wfmutFailures);
	}
	PIGSExit();
}

//==============================================================================
