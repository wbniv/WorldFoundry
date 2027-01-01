#include <gfx/static_mesh.hp>
#include <wf_lifetime.hpp>
#include "../../../engine/runtime_options.hpp"
#include <game/plant_ui.h>
#include <game/entry_settings.h>
#include <game/runtime_property_ui.h>
#include <game/global_settings.hp>
#include <game/loading_events.h>
//==============================================================================
// game.cc: 
// Copyright ( c ) 1994,1995,1996,1997,1998,1999,2001,2002,2003 World Foundry Group  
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

//=============================================================================
// Description: The WFGame class provides the application framework for the game.
//==============================================================================

// if defined, loads meta-script (and all levels) from cd.iff, otherwise, loads level1.iff
#define DO_CD_IFF

//#define DO_PROFILE

#include "level.hp"
#include "game.hp"
#include <hal/lifecycle.h>
#include <unistd.h>
#include <algorithm>
#include <chrono>
#include "runtime_profile.hp"
#if defined(__EMSCRIPTEN__)
#  include <emscripten.h>
#  include <emscripten/html5_webgl.h>
#endif
#include <audio/music.hp>
#include <audio/sfx_library.hp>
#include "rest_api.hp"
#include "debug_server.hp"
#include "../../../engine/runtime_diagnostics.hpp"
#include "editor_hook.h"
#include "wfmut_smoke.hpp"
#include "physics_jolt.hp"
#include "oas/matte.ht"
#include "gamestrm.hp"
#include "camera.hp"
#include "sim_constants.hp"   // kMaxSimDeltaSeconds
#include "oas/matte.ht"
#include "matte.hp"
#include "mailbox.hp"
#include <gfx/vmem.hp>
#include <asset/assets.hp>     // AssetManager::LookupTexture (Moon minimap ground-atlas accessor)
#include <streams/asset.hp>    // packedAssetID
#include <cpplib/libstrm.hp>
#if DESIGNER_CHEATS
#include "hscore.h"
#include <cmath>
#include <cstring>
#endif
#include "level_menu.h"   // the level menu (docs/plans/2026-10-01-level-menu-selector.md)
#include "level_rotation.h"
#include "frame_rate_checks.hp"

namespace {
const WFLevelRotationHooks* rotationHooks = nullptr;
WFLevelRotationClock rotationClock;
}

void WFSetLevelRotationHooks(const WFLevelRotationHooks* hooks) { rotationHooks = hooks; }
int WFLevelRotationSeconds() { return rotationHooks ? rotationHooks->intervalSeconds : 0; }
double WFLevelRotationElapsed() { return rotationHooks ? rotationClock.elapsed() : 0; }



//==============================================================================

Level* theLevel;

// Resident ground-atlas accessor for the Moon position-display minimap.
// terrain_texture.tga fills RM0's texture atlas (Room0.ruv: a single
// 0,0,1024,1024 entry) and each VRAM slot is its own GL texture, so the minimap
// samples the whole resident texture (UV 0..1) — the live ground the player is
// standing on — instead of a separate baked minimap.tga. Returns the atlas
// PixelMap, or nullptr if no level is loaded. Lives here (not display.cc)
// because it needs theLevel/AssetManager, mirroring the wf_moon_* game->display
// global pattern. When chunks later share an atlas (Phase 2+), swap UV 0..1 for
// the texture's RMUV sub-rect (theLevel->GetAssetManager().LookupTexture(...).texture).
// See docs/plans/2026-06-04-moon-overhead-map-and-chunk-texture-streaming.md.
const PixelMap* wf_moon_ground_atlas()
{
	if (!theLevel)
		return nullptr;
	packedAssetID rm0(0, packedAssetID::TGA, 0xFFF);   // RM0 ground-atlas slot; LookupTexture keys on Room()
	LookupTextureStruct lt = theLevel->GetAssetManager().LookupTexture("terrain_texture.tga", rm0.ID());
	return &lt.texturePixelMap;
}

// Simulated actor for the "meta-script" run
//const WFGame::LevelActor WFGame::_ActorLevel;

//==============================================================================

// The message-port pool packs SMsg entries at a pointer-aligned stride (4 on 32-bit ARM): SMsg must not need more (no int64/double).
static_assert( alignof( SMsg ) <= alignof( void* ), "SMsg needs more than pointer alignment: the mem pool stride is pointer-aligned" );

WFGame::WFGame( const int nStartingLevel )
	:
	// Memory pool for allocating MsgPort messages
	_msgPortMemPool( MemPoolConstruct( sizeof( SMsg ), MSGPORTPOOLSIZE, HALLmalloc ) ),
	_overrideLevelNum( nStartingLevel ),
	_desiredLevelNum( 0 ),		// default to first level in TOC; overridden by -l flag or shell script
	_curLevel( nullptr ),
	_gameMailboxes( nullptr ),
	_bContinue( true ),
	_deltaTime( Scalar::zero )
{
	DBSTREAM1( cprogress << "WFGame::WFGame" << std::endl; )
	JoltRuntimeInit();


	assert(ValidPtr(_msgPortMemPool));

	extern int _halWindowXPos;
	extern int _halWindowYPos;
	extern int _halWindowWidth;
	extern int _halWindowHeight;
	_display = new (HALLmalloc) Display(10,_halWindowXPos, _halWindowYPos, _halWindowWidth, _halWindowHeight, HALLmalloc);
	assert(ValidPtr(_display));

	_videoMemory = new (HALLmalloc) VideoMemory(*_display);
    assert(ValidPtr(_videoMemory));

//	_viewPort = new (HALLmalloc) ViewPort( *_display, 3001, Scalar( 320, 0 ), Scalar( 240, 0 ), HALLmalloc, 750 );
	_viewPort = new (HALLmalloc) ViewPort( *_display, 3001, Scalar( 320, 0 ), Scalar( 240, 0 ), HALLmalloc, 2000 );
	assert( ValidPtr( _viewPort ) );
	DBSTREAM3( cprogress << "WFGame::WFGame done" << std::endl; )
#ifdef WF_RUNTIME_DIAGNOSTICS
	extern int gDebugPort;
	DebugServer_Start(gDebugPort);
#endif
#if defined( DO_CD_IFF )
	extern const char* gLevelOverridePath;
	if ( gLevelOverridePath == nullptr )
	{
		DBSTREAM1( std::cout <<"Opening cd.iff" << std::endl; )
		_gameFile = ConstructDiskFile( "cd.iff", HALLmalloc );
		assert( ValidPtr( _gameFile ) );
	}
	else
	{
		_gameFile = nullptr;	// -L<path> mode: opened in RunGameScript instead
	}
#endif
}

//==============================================================================

WFGame::~WFGame()
{
#ifdef WF_RUNTIME_DIAGNOSTICS
	DebugServer_Stop();
#endif
	DBSTREAM1( cprogress << "WFGame::~WFGame" << std::endl; )

	// Hosts (editor, replay driver) must call UnloadLevel before destructing.
	// Standalone RunLevel always does. Tripping this assert means a level
	// was loaded but never unloaded.
	assert(!_curLevel);
	assert(!_gameMailboxes);

#if defined(DO_CD_IFF)
	// LoadTOC allocates after _gameFile. Release it before the older game
	// resources; waiting for the member destructor would violate HAL LIFO.
	_gameTOC.Clear();
	if ( _gameFile != nullptr )
	{
		DBSTREAM1( std::cout <<"closing cd.iff" << std::endl; )
		MEMORY_DELETE(HALLmalloc,_gameFile,_DiskFile);
	}
#endif

//#ifdef DO_PROFILE
//	DBSTREAM1( cprogress << "Shutting down profiling" << std::endl; )
//	DELETE_CLASS( testProfile );
//#endif

	// HALLmalloc allocs in WFGame, time order:
	//   1. _msgPortMemPool obj + buffer (member init line 66, via MemPoolConstruct)
	//   2. _display (body line 84)
	//   3. _videoMemory (line 87)
	//   4. _viewPort (line 91)
	//   5. _gameFile (line 99, freed above)
	// LIFO-reverse Free: _gameFile, _viewPort, _videoMemory, _display, then
	// MemPoolDestruct (which Frees _buffer then memPool obj — both LIFO-
	// correct since _buffer was alloc'd just after the obj).
	StaticMeshReleaseScratch();
	MEMORY_DELETE(HALLmalloc,_viewPort,ViewPort);
	MEMORY_DELETE(HALLmalloc,_videoMemory,VideoMemory);
	MEMORY_DELETE(HALLmalloc,_display,Display);
	MemPoolDestruct( _msgPortMemPool );
	JoltRuntimeShutdown();
	DBSTREAM1( cprogress << "game destructor finished" << std::endl; )
}

//==============================================================================

struct CHUNKHDR
{
	int32 tag;
	int32 size;
};

//-----------------------------------------------------------------------------

// Set by `-L<path>` on the command line. When non-null, RunGameScript opens
// this single level file directly and skips the cd.iff bundle / SHEL meta
// script entirely. The file must be a complete L<N> chunk (8-byte chunk
// header + ALGN + RAM + ...), exactly as it would appear inside cd.iff.
// Seek to SECTOR_SIZE then puts us at the RAM tag, just like the cd.iff
// path. Build with: `iffcomp { 'L0' [ "level.iff" ] }` or pre-pend the
// 8-byte chunk header by hand.
const char* gLevelOverridePath = nullptr;

void
WFGame::RunGameScript()				// runs the whole game, returns when game (really) over (quit to OS)
{
	DBSTREAM2( cflow << "WFGame::RunGameScript" << std::endl; )

	if ( gLevelOverridePath != nullptr )
	{
		DBSTREAM1( cprogress << "Loading single level from path: " << gLevelOverridePath << std::endl; )
		_DiskFile* diskFile = ConstructDiskFile( const_cast<char*>( gLevelOverridePath ), HALLmalloc );
		assert( ValidPtr( diskFile ) );
		// File is a complete L<N> chunk: header + ALGN + RAM + ... — same
		// layout as inside cd.iff. RAM lands at SECTOR_SIZE.
		diskFile->SeekRandom( DiskFileCD::_SECTOR_SIZE );
#if defined(__EMSCRIPTEN__)
		// v2 (plan Phase 7): hand the level to the browser's frame scheduler
		// instead of spinning a blocking while loop. RunLevelWeb does not return
		// — it unwinds the C stack and the browser drives StepFrame from here on,
		// so the diskFile is freed by WebTick on level-done, not here.
		RunLevelWeb( diskFile );
		// unreachable
#else
		RunLevel( diskFile );
		MEMORY_DELETE( HALLmalloc, diskFile, DiskFile );
#endif
		return;
	}

#if defined(DO_CD_IFF)
	assert(ValidPtr(_gameFile));
	_gameFile->SeekRandom(0);
	// read game file header
	_gameTOC.LoadTOC(*_gameFile,_gameFile->FilePos());
	AssertMsg(_gameTOC.GetName() == IFFTAG('G','A','M','E'),"gametoc name = " << (void*)_gameTOC.GetName());
#define GAMEFILE_SCRIPT 0
#define GAMEFILE_LEVELSTART 1
	const DiskTOC::TOCEntry& tocScriptEntry = _gameTOC.GetTOCEntry(GAMEFILE_SCRIPT);
	_gameFile->SeekForward(tocScriptEntry._offsetInDiskFile);
	assert(tocScriptEntry._size % DiskFileCD::_SECTOR_SIZE == 0);
	char* streamBuffer = new (HALScratchLmalloc) char[tocScriptEntry._size];
	_gameFile->ReadBytes( streamBuffer, tocScriptEntry._size);
 	CHUNKHDR& chdr = *((CHUNKHDR*)streamBuffer);
	assert(chdr.tag = IFFTAG('S','H','E','L'));

	char* scriptMemory = new (HALLmalloc) char[chdr.size];
	assert(ValidPtr(scriptMemory));
	memcpy(scriptMemory,streamBuffer+sizeof(CHUNKHDR),chdr.size);
	HALScratchLmalloc.Free(streamBuffer,tocScriptEntry._size);

	const void* _pScript = (const void*)scriptMemory;
	assert( ValidPtr( _pScript ) );
#else
#error need to write a new static script
	const uint8 pMetaScript[] =
	{
		0x06,0x00,0x00,0x00,0x01,0x00,0x2A,0x01,0x03,0x00,0x00,0x00,
	 	0x01,0x00,0x2C,0x01,0x01,0x00,0x37,0x01,0x00,0x00,0x88,0x13,
		0x00,0x00,0x01,0x00,0x53,0x68,0x65,0x6C,0x6C,0x00,0x00,0x00
	}; //            ^ This is the level number
	const void* _pScript = (const void*)pMetaScript;
#endif
	
	char* pScript = (char*)_pScript;
	// Destroy mailbox storage before freeing the older script allocation.
	{
		DBSTREAM2( cflow << "WFGame::RunGameScript:construct MetaScript" << std::endl; )
		assert( ValidPtr( _pScript ) );
		GameMailboxes mailboxes(*this);
		SingleMailboxesManager mailboxesManager(mailboxes);

		for ( ;; )
		{
			DBSTREAM2( cflow << "WFGame::RunGameScript::loop top" << std::endl; )
			// The scripting backends hold process-global VM state. Release the
			// shell interpreter before RunLevel creates its own interpreter, and
			// recreate it for the next shell evaluation. Persistent state lives in
			// GameMailboxes, which stays alive across level transitions.
			ScriptInterpreter* interpreter = ScriptInterpreterFactory(mailboxesManager, HALLmalloc);
			assert(ValidPtr(interpreter));
			interpreter->RunScript(pScript,0,3);  // meta script is always Forth (shell.aib)
			MEMORY_DELETE(HALLmalloc, interpreter, ScriptInterpreter);

			if (rotationHooks && rotationHooks->nextLevel) {
				const int requested = rotationHooks->nextLevel(rotationHooks->context);
#if defined(DO_CD_IFF)
				if (!WFLevelRotationValidIndex(requested, rotationHooks->levelCount, _gameTOC.EntryCount()))
					break;
#else
				if (requested < 0 || requested >= rotationHooks->levelCount) break;
#endif
				_desiredLevelNum = requested;
			} else if(_overrideLevelNum != -1)
				_desiredLevelNum = _overrideLevelNum;

#if defined(DO_CD_IFF)
			// shell-menu.fth (and a return request) write -1: "ask the player".
			// Any negative value counts: a Forth -1 arrives as -2, because the
			// float build's WholePart floors with int(s - 1.0) (math/scalar.hpi).
			// Plain shell.fth never writes one, so other bundles never get here.
			if (_desiredLevelNum < 0)
			{
				_desiredLevelNum = RunLevelMenu();
				if (HALWindowCloseRequested())
					break;
			}
			if (_levelMenuActive)
				levelmenu::Log("level %d starts", int(_desiredLevelNum));
#endif

			assert(_desiredLevelNum >= 0);
			assert(_desiredLevelNum < 9999);
			DBSTREAM3( cprogress << "Loading level " << _desiredLevelNum << std::endl; )
#if defined(DO_CD_IFF)

			const DiskTOC::TOCEntry& tocLevelEntry = _gameTOC.GetTOCEntry(GAMEFILE_LEVELSTART+_desiredLevelNum);
			_gameFile->SeekRandom(tocLevelEntry._offsetInDiskFile+DiskFileCD::_SECTOR_SIZE);
			RunLevel(_gameFile);
#else
			char szLevelName[ _MAX_PATH ];
			sprintf( szLevelName, "level%d.iff", _desiredLevelNum );
			_DiskFile* diskFile = CreateDiskFile(szLevelName, HALLmalloc);
			assert(ValidPtr(diskFile));
			RunLevel(diskFile);
			assert(ValidPtr(diskFile));
			MEMORY_DELETE( HALLmalloc, diskFile,DiskFile);
#endif
			if (HALWindowCloseRequested())
				break;
		}
	}
#if defined(DO_CD_IFF)
	HALLmalloc.Free((void*)pScript);
#endif
}

//==============================================================================


//-----------------------------------------------------------------------------

void
WFGame::LoadLevel(_DiskFile* levelFile)
{
    wfloading::begin(_desiredLevelNum);
    wfloading::progress(WFLoadingStage::LevelData, 0, 1);
#ifdef WF_LIFETIME_DIAGNOSTICS
    _lifetimeGeneration=wflifetime::beginLevel(_desiredLevelNum);
    _lifetimePreviousOwner=wflifetime::exchange(_lifetimeGeneration);
#endif
#ifdef WF_RUNTIME_DIAGNOSTICS
	DebugServer_DiagnosticLevel(_desiredLevelNum);
#endif
    _frameRate.Reset();
    const auto loadStarted = std::chrono::steady_clock::now();
    DBSTREAM3( cprogress << "WFGame::LoadLevel (sizeof level = " << sizeof(Level) << std::endl; )
    assert(!_curLevel);
    assert(!_gameMailboxes);

    _gameMailboxes = new (HALLmalloc) GameMailboxes(*this);
    assert( ValidPtr(_gameMailboxes));
    _curLevel = new (HALLmalloc) Level( *this, levelFile, *_viewPort, *_videoMemory, _gameMailboxes );
	DBSTREAM3( cprogress << "new level at address " << _curLevel << ", sizeof " << sizeof(Level) << std::endl; )
	assert( ValidPtr(_curLevel));
	// The level's Color matte, or black: every frame of this level clears to it,
	// on GL through the display and on Metal through the backend's render passes.
	{
		const Color& bg = _curLevel->BackgroundColor();
		_display->SetBackgroundColor( bg );
		RendererBackendGet().SetClearColor( bg.Red() / 255.0f, bg.Green() / 255.0f, bg.Blue() / 255.0f );
	}
	wfloading::progress(WFLoadingStage::Prewarm, 0, 1);
	// Level-owned opt-in, read from this level's own Level Object: link the
	// no-palette opaque program now, as part of the level transition, rather
	// than on the level's first ordinary opaque batch during play. Without
	// it the program is created only if such a batch is drawn.
	if ( _curLevel->PrewarmNoPaletteProgram() )
		RendererBackendGet().PrepareNoPaletteProgram();
	wfloading::progress(WFLoadingStage::Prewarm, 1, 1);
	// --frame-profile: the level construction (+ prewarm) span on the
	// frame-window clock, for placing program creation in a device trace.
	if ( wf_profile::enabled() )
	{
		const auto ns = [](std::chrono::steady_clock::time_point t) {
			return (long long)std::chrono::duration_cast<std::chrono::nanoseconds>(t.time_since_epoch()).count();
		};
		fprintf( stderr, "level-load: index=%d start-ns=%lld end-ns=%lld prewarm-no-palette-program=%d\n",
		         int(_desiredLevelNum), ns(loadStarted), ns(std::chrono::steady_clock::now()),
		         _curLevel->PrewarmNoPaletteProgram() ? 1 : 0 );
	}
	DBSTREAM3( cprogress << "WFGame::LoadLevel done" << std::endl; )

	// Start per-level music: look for level<N>.mid alongside cd.iff.
	if (gMusicPlayer) {
		char midiName[64];
		if (_desiredLevelNum >= 0)
			snprintf(midiName, sizeof(midiName), "level%d.mid", _desiredLevelNum);
		else
			snprintf(midiName, sizeof(midiName), "music.mid");
		// play() silently ignores missing files
		gMusicPlayer->play(midiName);
	}

	// Load Q*bert SFX. Paths are relative to the process cwd (project root).
	// Silently no-ops on levels where these files don't exist (e.g. snowgoons).
	SfxLibrary::Load(0, "wflevels/qbert_practice/sfx/qbert_hop.wav");
	SfxLibrary::Load(1, "wflevels/qbert_practice/sfx/qbert_land.wav");
	SfxLibrary::Load(2, "wflevels/qbert_practice/sfx/qbert_fall.wav");
	SfxLibrary::Load(3, "wflevels/qbert_practice/sfx/qbert_swear.wav");
	SfxLibrary::Load(4, "wflevels/qbert_practice/sfx/qbert_round_clear.wav");
	SfxLibrary::Load(5, "wflevels/qbert_practice/sfx/qbert_kill.wav");
	SfxLibrary::Load(6, "wflevels/qbert_practice/sfx/qbert_disc.wav");

	_bContinue = true;
	_deltaTime = Scalar::zero;
	DBSTREAM1 ( cprogress << "Entering main game loop\n"; );
	RestApi_Start();
	{
		extern int gDebugPort;
		DebugServer_Start(gDebugPort);
	}
    wfloading::ready();
}

//-----------------------------------------------------------------------------

void
WFGame::UnloadLevel()
{
	wfloading::cancel();
	planted::leave();
	_frameRate.Reset();
	DBSTREAM3( cprogress << "WFGame::UnloadLevel" << std::endl; )
	assert(_curLevel);
	assert(_gameMailboxes);

	RestApi_Stop();
#ifndef WF_RUNTIME_DIAGNOSTICS
	DebugServer_Stop();
#endif
	if (gMusicPlayer) gMusicPlayer->stop();
	SfxLibrary::Clear();

	// Level must be destroyed before _gameMailboxes — the level's
	// _scratchMailboxes holds a parent pointer to it.
	MEMORY_DELETE(HALLmalloc,_curLevel,Level);
	_curLevel = nullptr;
	MEMORY_DELETE(HALLmalloc,_gameMailboxes,GameMailboxes);
	_gameMailboxes = nullptr;
#ifdef WF_LIFETIME_DIAGNOSTICS
    wflifetime::exchange(_lifetimePreviousOwner);
    if(!wflifetime::endLevel(_lifetimeGeneration)) std::abort();
    _lifetimeGeneration=0;
#endif
}

//-----------------------------------------------------------------------------

bool
WFGame::LevelDone() const
{
	// Treat "no level loaded" as done — callers can poll between
	// UnloadLevel and a future LoadLevel without crashing.
	return !_curLevel || _curLevel->done();
}

//-----------------------------------------------------------------------------

void
WFGame::SmokeRunFrameStep(int frames, int cycles)
{
	extern const char* gLevelOverridePath;
	AssertMsg(gLevelOverridePath, "--frame-step-smoke requires -L<level-path>");
	assert(cycles >= 1);

	DBSTREAM1(cprogress << "SmokeRunFrameStep: opening " << gLevelOverridePath
	                    << " (frames=" << frames << " cycles=" << cycles << ")" << std::endl;)
	_DiskFile* df = ConstructDiskFile(const_cast<char*>(gLevelOverridePath), HALLmalloc);
	assert(ValidPtr(df));

	for (int cycle = 0; cycle < cycles; ++cycle) {
		DBSTREAM1(cprogress << "SmokeRunFrameStep: cycle " << (cycle+1) << "/" << cycles << std::endl;)
		// File is a complete L<N> chunk; RAM lands at SECTOR_SIZE
		// (matches RunGameScript's -L path). Re-seek each cycle.
		df->SeekRandom(DiskFileCD::_SECTOR_SIZE);

		LoadLevel(df);
		assert(_curLevel->GetMailboxes().ReadMailbox(EMAILBOX_FRAMERATE) == Scalar::zero);
		DBSTREAM1(cprogress << "SmokeRunFrameStep: LoadLevel done, stepping " << frames << " frames" << std::endl;)

		for (int i = 0; i < frames && !HALWindowCloseRequested() && ContinueRequested(); ++i) {
			// An external host may spend time presenting/doing other work between
			// calls. The raw sample must include that gap even without PageFlip.
			if (gFrameRateChecks && gFrameStepNoSwap && i > 0) usleep(20000);
			Scalar dt;
			FrameResult r = StepFrame(!gFrameStepNoSwap, &dt);
			if (gFrameRateChecks && gFrameStepNoSwap && i > 1) {
				AssertMsg(DiagnosticFrameRate().AsFloat() <= 50.1f, "FPS must include the host's 20 ms gap");
			}
			if (r == FrameResult::Done) {
				DBSTREAM1(cprogress << "SmokeRunFrameStep: level done at frame " << i << std::endl;)
				break;
			}
		}

		UnloadLevel();
		assert(DiagnosticFrameRate() == Scalar::zero);
	}

	MEMORY_DELETE(HALLmalloc, df, _DiskFile);
	DBSTREAM1(cprogress << "SmokeRunFrameStep: complete" << std::endl;)
}

//-----------------------------------------------------------------------------

#if (defined(WF_DEBUG_BRIDGE) && !defined(WF_RUNTIME_DIAGNOSTICS)) || defined(WF_ENABLE_EDITOR)
int
WFGame::RunWfmutSmoke()
{
	extern const char* gLevelOverridePath;
	AssertMsg(gLevelOverridePath, "--wfmut-smoke requires -L<level-path>");

	DBSTREAM1(cprogress << "RunWfmutSmoke: opening " << gLevelOverridePath << std::endl;)
	_DiskFile* df = ConstructDiskFile(const_cast<char*>(gLevelOverridePath), HALLmalloc);
	assert(ValidPtr(df));
	df->SeekRandom(DiskFileCD::_SECTOR_SIZE);

	LoadLevel(df);
	int failures = wfmut::RunSmokeTests(*_curLevel);
	UnloadLevel();

	MEMORY_DELETE(HALLmalloc, df, _DiskFile);
	DBSTREAM1(cprogress << "RunWfmutSmoke: " << failures << " failures" << std::endl;)
	return failures;
}

int
WFGame::RunWfmutThreadTest()
{
	extern const char* gLevelOverridePath;
	AssertMsg(gLevelOverridePath, "--wfmut-thread-test requires -L<level-path>");

	_DiskFile* df = ConstructDiskFile(const_cast<char*>(gLevelOverridePath), HALLmalloc);
	assert(ValidPtr(df));
	df->SeekRandom(DiskFileCD::_SECTOR_SIZE);

	LoadLevel(df);
	// Expected to abort inside the off-thread wfmut call (X5 guard). If it
	// returns, the guard didn't fire (non-assertion build).
	int r = wfmut::RunThreadGuardDeathTest(*_curLevel);
	UnloadLevel();

	MEMORY_DELETE(HALLmalloc, df, _DiskFile);
	return r;
}
#endif // WF_DEBUG_BRIDGE || WF_ENABLE_EDITOR

//-----------------------------------------------------------------------------

#if defined(WF_ENABLE_EDITOR)
namespace {
	EditorBuildCallback   sEditorBuild   = nullptr;
	EditorPresentCallback sEditorPresent = nullptr;
	void*                 sEditorCtx     = nullptr;
}

extern "C" void
SetEditorFrameCallbacks( EditorBuildCallback build, EditorPresentCallback present, void* ctx )
{
	sEditorBuild   = build;
	sEditorPresent = present;
	sEditorCtx     = ctx;
}

void
WFGame::RunEditor()
{
	extern const char* gLevelOverridePath;
	AssertMsg(gLevelOverridePath, "--editor requires -L<level-path>");

	_DiskFile* df = ConstructDiskFile(const_cast<char*>(gLevelOverridePath), HALLmalloc);
	assert(ValidPtr(df));
	df->SeekRandom(DiskFileCD::_SECTOR_SIZE);

	LoadLevel(df);
	DBSTREAM1( cprogress << "RunEditor: level loaded, entering editor loop" << std::endl; )

	// Editor owns cadence + the swap. Each iteration: the editor builds its UI
	// and applies pending edits to the engine (build), THEN StepFrame renders
	// the now-up-to-date scene into the back buffer (do_swap=false), THEN the
	// editor composites its overlay and swaps (present). Build-before-render is
	// what makes a same-frame edit visible the same frame. Loop until build
	// returns false (window closed); a null build makes this a no-op loop body.
	for (;;) {
		Scalar dt;
		if (!sEditorBuild || !sEditorBuild(sEditorCtx))
			break;
		StepFrame(false, &dt);
		if (sEditorPresent)
			sEditorPresent(sEditorCtx);
	}

	UnloadLevel();
	MEMORY_DELETE(HALLmalloc, df, _DiskFile);
	DBSTREAM1( cprogress << "RunEditor: complete" << std::endl; )
}
#endif // WF_ENABLE_EDITOR

//-----------------------------------------------------------------------------

Scalar
WFGame::DiagnosticFrameRate() const
{
	if (HALIsSuspended())
		return Scalar::zero;
	return _frameRate.Read(HALLifecycleGeneration());
}

WFGame::FrameResult
WFGame::StepFrame(bool do_swap, Scalar* out_dt)
{
	assert(_curLevel);
	if (rotationHooks) {
		const auto& settings = wfprops::host();
		rotationClock.tick(std::chrono::steady_clock::now(),
		                   !HALIsSuspended() && !settings.modal && !settings.waitingForRelease());
	}

	// v2 web (plan Phase 7): no per-frame yield here — the browser calls
	// WebTick once per animation frame and the canvas presents when WebTick
	// returns. (v1 yielded via emscripten_sleep(0) under ASYNCIFY; removed with
	// the loop inversion.) Suspend on web is handled by pausing the main loop
	// (emscripten_pause_main_loop in the visibility callback), so the suspended
	// branch below is only reached on Android/Linux.

	if ( HALIsSuspended() )
	{
		_frameRate.Reset();
		// Platform has backgrounded us (Android onPause). Skip render +
		// PageFlip to avoid touching a torn-down GL context; pump platform
		// events so APP_CMD_RESUME actually reaches HALNotifyResume and
		// unsticks us. Linux never enters this branch — HALIsSuspended()
		// is always false there.
		HALPumpSuspendedEvents();
        wfprops::host().suspend();
#ifdef WF_RUNTIME_DIAGNOSTICS
		DebugServer_DiagnosticPump(_curLevel, true);
#endif
		usleep(16000);
		if (out_dt) *out_dt = Scalar::zero;
		return FrameResult::Suspended;
	}

    using wf_profile::Pacing;
    auto& pacing = wf_profile::pacing();
    pacing.begin();
	_frameRate.BeginFrame(FrameRateSampler::Clock::now(), HALLifecycleGeneration());
#ifdef WF_RUNTIME_DIAGNOSTICS
	DebugServer_DiagnosticBegin(false, "game");
#endif
	CheckFrameRateMailbox(*_curLevel, DiagnosticFrameRate(), HALLifecycleGeneration());
	RestApi_DrainQueue();
	DebugServer_DrainQueue(*_curLevel);
	assert(HALScratchLmalloc.Empty());
	// The game debug streams (gamestrm.cc) hit a cross-TU static-init-order issue
	// on web — cframeinfo's streambuf isn't wired when the first write runs, so
	// operator<< calls a null streambuf vtable slot ("null function" wasm trap).
	// This per-frame DBSTREAM1 also violates dbstrm.hp's own "nothing in the game
	// loop" contract for DBSTREAM1, and writes to a null sink (no output), so skip
	// it on web. See docs/plans/2026-06-12-wf-edit-in-the-browser.md.
#if !defined(__EMSCRIPTEN__)
	DBSTREAM1( cframeinfo << char(12) << std::endl << "Frame Info:" << std::endl; )
#endif
	DBSTREAM2( cflow << "Top of WFGame::update" << std::endl; )


#if defined(DESIGNER_CHEATS)
	if ( PIGSUserAborted() )
	{
		DBSTREAM1( cwarn << "Level Aborted" << std::endl; )
		_bContinue = false;
		while(PIGSUserAborted())
			;						// wait for buttons to be released
	}
#endif

	assert( ValidPtr(_curLevel ));
	const bool firstFrame = wfloading::state().active && wfloading::state().ready;
	if (firstFrame) wfloading::progress(WFLoadingStage::FirstFrame, 0, 1000);
	_curLevel->Validate();
	DBSTREAM2( cflow << "WFGame::update: curLevel->Update" << std::endl; )
    int optionsWidth=0,optionsHeight=0;_display->GetSurfaceSize(optionsWidth,optionsHeight);
    wfoptions::surfaceSize(optionsWidth,optionsHeight);
    _curLevel->SetDisplaySize(optionsWidth,optionsHeight);   // the DISPLAY_* mailboxes: written at level start and when the size changes only
	auto& settings=wfprops::host();
    if (auto& start = wfprops::openAtStart(); start.wanted && settings.available()) {
        start.wanted = false;
        const bool opened = settings.open();
        const auto& titles = settings.form.titles;
        const auto sheet = std::find(titles.begin(), titles.end(), start.sheet);
        if (!opened || (!start.sheet.empty() && (settings.picker || sheet == titles.end()))) {
            std::fprintf(stderr, "wf_game: --open-form: this level has no single form with a sheet \"%s\"\n", start.sheet.c_str());
            std::exit(2);
        }
        if (!start.sheet.empty()) settings.form.section = size_t(sheet - titles.begin());
        std::fprintf(stderr, "open-form: %s\n", settings.picker ? "the list of objects" : titles[settings.form.section].c_str());
    }
    // The input below may close settings (or consume its final release).
    // This frame's elapsed time was measured while the modal was still up;
    // start simulation on the next frame instead of charging it to the level.
    // A level sets its camera as it runs: paused before that it would never draw, and Android would wait for
    // its first frame for good.
    const bool hasView = _curLevel->camera() && _curLevel->camera()->ValidView();
    const bool settingsPausedAtFrameStart = hasView && settings.pausesLevel();
    if(settings.ownsInput())_curLevel->RefreshHardwareInput();
    auto buttons=uint32_t(_curLevel->GetMailboxes().ReadMailbox(1909).AsFloat());
    if(settings.gesture(buttons,_deltaTime.AsFloat())&&planted::state().active){auto& mb=_curLevel->GetMailboxes();mb.WriteMailbox(625,Scalar::one-mb.ReadMailbox(625));}
    propertyui::inputHost(buttons);

    pacing.mark(Pacing::UpdateStart);
	if ( !DebugServer_IsPaused() && !settingsPausedAtFrameStart && !(hasView && settings.pausesLevel()) ) {
#ifdef WF_RUNTIME_DIAGNOSTICS
		DebugServer_DiagnosticSimulation();
#endif
		_curLevel->MaskInput(settings.ownsInput());
		_curLevel->update(_deltaTime);
		_curLevel->MaskInput(false);
	}
    pacing.mark(Pacing::UpdateEnd);
    if (pacing.active && _curLevel->HasSceneLighting()) {
        // Only the scratch Beech descriptor has this live field. Its cycle
        // shares the wall-second boundaries used by the measurement script.
        if (auto* settings = _curLevel->Properties().schema("BeechSettings")) {
            for (const auto& field : settings->fields) {
                if (!field.stored()) continue;
                if (field.key == "GPU workload") {
                    if (const auto* value = settings->get(field.id)) {
                        auto& boxes = _curLevel->GetMailboxes();
                        pacing.workload.select(std::atoi(value->c_str()),
                            boxes.ReadMailbox(EMAILBOX_WALL_MINUTE).WholePart() * 60 +
                            boxes.ReadMailbox(EMAILBOX_WALL_SECOND).WholePart());
                    }
                    break;
                }
                if (field.key != "Window clear") continue;
                if (const auto* value = settings->get(field.id)) {
                    const int mode = std::atoi(value->c_str());
                    pacing.window.measure = true;
                    pacing.window.defer = mode == 1 || (mode == 2 &&
                        (_curLevel->GetMailboxes().ReadMailbox(EMAILBOX_WALL_SECOND).WholePart() / 15) % 2);
                }
                break;
            }
        }
    }
	if (firstFrame) wfloading::progress(WFLoadingStage::FirstFrame, 200, 1000);
	RendererBackendGet().SetMipmappingEnabled(wfglobals::mipmappingEnabled());
    auto meshes = wfglobals::meshSettings();
    if (pacing.active && meshes.profileCycle) {
        const int phase = _curLevel->GetMailboxes().ReadMailbox(EMAILBOX_WALL_SECOND).WholePart() / 15;
        meshes.cull = (phase & 1) != 0;
        meshes.batch = (phase & 2) != 0;
    }
    RendererBackendGet().SetStaticOptions(meshes.cull, meshes.batch, meshes.hasBatchControl);
	DBSTREAM2( cflow << "WFGame::update: render scene" << std::endl; )

	bool rendered = false;
	if(_curLevel->camera() && _curLevel->camera()->ValidView())
	{
		_display->RenderBegin();
		if (firstFrame) wfloading::progress(WFLoadingStage::FirstFrame, 250, 1000);
        const auto framing = wfglobals::screenDrift().at(_curLevel->LevelClock().Current().AsFloat());
        if (framing.active()) RendererBackendGet().SetScreenDrift(framing);
        pacing.mark(Pacing::SceneStart);
		_curLevel->RenderScene();
        pacing.mark(Pacing::SceneEnd);
		if (firstFrame) wfloading::progress(WFLoadingStage::FirstFrame, 900, 1000);
		RestApi_RenderBoxes();
        int textWidth=0,textHeight=0;_display->GetSurfaceSize(textWidth,textHeight);
        _curLevel->RenderBitmapText(textWidth,textHeight);
        // Restore even on displays which keep the projection across frames.
        if (framing.active()) RendererBackendGet().SetScreenDrift({});
		if (fpscounter::enabled)
		{
			int w = 0, h = 0;
			_display->GetSurfaceSize(w, h);
			const int count = _fpsOverlay.Build(_curLevel->GetMailboxes().ReadMailbox(EMAILBOX_FRAMERATE), w, h,
                int(w * (framing.scale - 1) * .5f - w * framing.x),
                int(h * (framing.scale - 1) * .5f - h * framing.y));
			RendererBackendGet().DrawOverlay(_fpsOverlay.Rects(), count, w, h);
			wfui::Draw(_fpsOverlay.Glyphs(), w, h);
		}
		wfui::DrawAimDial(textWidth, textHeight);
		// Metal presents in RenderEnd; GL presents later at PageFlip.
		wfloading::rendered();
		if (firstFrame) wfloading::progress(WFLoadingStage::FirstFrame, 1000, 1000);
		_display->RenderEnd();
		rendered = true;
	}
#if DO_ASSERTIONS
	else if(_curLevel->camera())
		AssertMsg(_curLevel->LevelClock().Current() < SCALAR_CONSTANT(10),"No Valid View after 10 seconds");
#endif

	DebugServer_BroadcastState(*_curLevel);
#ifdef WF_RUNTIME_DIAGNOSTICS
	DebugServer_DiagnosticPump(_curLevel);
#endif
	DebugServer_BroadcastPerf(_deltaTime.AsFloat() * 1000.0f,
	                          _curLevel->GetObjectList().Size());
	DebugServer_BroadcastMailboxes(*_curLevel);
	DBSTREAM2( cflow << "WFGame::update: page flip" << std::endl; )
#if DESIGNER_CHEATS
		{
			extern int wf_hud_score, wf_hud_timer, wf_hud_lives, wf_hud_game_over;
			extern int wf_hud_marble_state, wf_hud_marble_falls;
			extern int wf_hud_entering_initials, wf_hud_initials_pos;
			extern char wf_hud_initials[4];
			// Moon Site 01 position-display HUD overlay — see docs/plans/2026-05-31-position-display-hud-overlay-on-the-moon-level-tex.md
			extern int   wf_moon_overlay_enabled;
			extern float wf_moon_player_x_m, wf_moon_player_y_m, wf_moon_player_z_m;
			extern float wf_moon_player_heading_rev;
			// Moon lander launch sequence — see docs/plans/2026-06-02-moon-lander-launch-sequence.md
			extern int   wf_moon_launch_phase;
			extern float wf_moon_launch_t_minus;
			Mailboxes& mb = _curLevel->GetMailboxes();
			wf_hud_score     = mb.ReadMailbox(70).WholePart();
			wf_hud_timer     = mb.ReadMailbox(71).WholePart();
			wf_hud_lives     = mb.ReadMailbox(72).WholePart();
			// Opt-in standalone Marble Madness HUD (0 disables it).
			wf_hud_marble_state = mb.ReadMailbox(1770).WholePart();
			wf_hud_marble_falls = mb.ReadMailbox(1771).WholePart();
			wf_hud_game_over = mb.ReadMailbox(420).WholePart();
			wf_moon_overlay_enabled     = mb.ReadMailbox(1875).WholePart();
			wf_moon_player_x_m          = mb.ReadMailbox(1876).AsFloat();
			wf_moon_player_y_m          = mb.ReadMailbox(1877).AsFloat();
			wf_moon_player_z_m          = mb.ReadMailbox(1878).AsFloat();
			wf_moon_player_heading_rev  = mb.ReadMailbox(1879).AsFloat();
			wf_moon_launch_phase        = mb.ReadMailbox(1881).WholePart();
			wf_moon_launch_t_minus      = mb.ReadMailbox(1882).AsFloat();

			// High-score initials entry — triggered on fresh game-over edge.
			// Joystick bits from mb 1910 (JUSTPRESSED, already edge-detected):
			//   0x0800 UP   → prev letter
			//   0x1000 DOWN → next letter
			//   0x2000 RIGHT → advance / confirm last char
			//   0x4000 LEFT  → back one position
			static int s_prev_game_over = 0;
			static int s_initials_pos = 0;
			static char s_initials[4] = {'A','A','A','\0'};

			// GO_HOLD_TIMER (mb 591): C++ decrements each frame; Forth won't
			// restart while > 0.  GO_BLOCK (mb 590): set 1 while initials entry
			// is live so Forth ignores joystick for restart entirely.
			{
				int hold = mb.ReadMailbox(591).WholePart();
				if (hold > 0)
					mb.WriteMailbox(591, Scalar(hold - 1, 0));
			}

			if (wf_hud_game_over && !s_prev_game_over)
			{
				// Arm 3 s minimum hold regardless of whether score qualifies.
				mb.WriteMailbox(591, Scalar(180, 0));
				HScore_Load();
				if (HScore_IsHigh(wf_hud_score))
				{
					s_initials_pos = 0;
					s_initials[0] = s_initials[1] = s_initials[2] = 'A';
					wf_hud_entering_initials = 1;
					mb.WriteMailbox(590, Scalar(1, 0));  // block Forth restart
				}
			}
			s_prev_game_over = wf_hud_game_over;

			if (wf_hud_entering_initials)
			{
				int joy = mb.ReadMailbox(1910).WholePart();
				if (joy & 0x0800)  // UP: prev letter
					s_initials[s_initials_pos] = (s_initials[s_initials_pos] - 'A' + 25) % 26 + 'A';
				if (joy & 0x1000)  // DOWN: next letter
					s_initials[s_initials_pos] = (s_initials[s_initials_pos] - 'A' + 1) % 26 + 'A';
				if (joy & 0x2000)  // RIGHT: advance / confirm
				{
					if (s_initials_pos < 2)
					{
						++s_initials_pos;
					}
					else
					{
						HScore_Insert(wf_hud_score, mb.ReadMailbox(425).WholePart(), s_initials);
						HScore_Save();
						wf_hud_entering_initials = 0;
						s_initials_pos = 0;
						mb.WriteMailbox(590, Scalar(0, 0));   // unblock Forth restart
						mb.WriteMailbox(591, Scalar(180, 0)); // 3 s to view updated table
					}
				}
				if ((joy & 0x4000) && s_initials_pos > 0)  // LEFT: back
					--s_initials_pos;

				memcpy(wf_hud_initials, s_initials, 4);
				wf_hud_initials_pos = s_initials_pos;
			}
		}
#endif
    pacing.mark(Pacing::FlipStart);
	if (!do_swap)
		_deltaTime = _display->MeasureDelta();
	else if (rendered)
		_deltaTime = _display->PageFlip();
	else
		_deltaTime = _display->SkipFrame();
    pacing.finish(rendered && do_swap);

	if (HALIsSuspended())
		_frameRate.Reset();
	else if (rendered)
		_frameRate.EndFrame(FrameRateSampler::Clock::now(), HALLifecycleGeneration());

	// Host stalls (editor paused on a modal, breakpoint hit, GL hiccup)
	// would otherwise hand the next StepFrame a multi-second deltaTime.
	// PageFlip / MeasureDelta already cap at 1/5 s (200 ms); StepFrame
	// tightens to 100 ms which lines up with Jolt's substep tolerance
	// (project_variable_tick_rate_loadbearing). Standalone wf_game
	// rarely trips this — only on real stalls — so its behaviour is
	// unchanged in practice. Editor-as-host needs the tighter cap to
	// stay simulable across pauses.
	if (_deltaTime > kMaxSimDeltaSeconds)
		_deltaTime = kMaxSimDeltaSeconds;

	DBSTREAM2( cflow << "WFGame::update: done" << std::endl; )

	assert(HALScratchLmalloc.Empty());		// make sure everyone remembered to free their scratch memory

	if (out_dt) *out_dt = _deltaTime;
	if (_curLevel->done()) return FrameResult::Done;
	return rendered ? FrameResult::Rendered : FrameResult::Skipped;
}

//-----------------------------------------------------------------------------

void
WFGame::RunLevel(_DiskFile* levelFile)
{
	LoadLevel(levelFile);
	rotationClock.reset();
	if (rotationHooks && rotationHooks->levelLoaded &&
	    !rotationHooks->levelLoaded(rotationHooks->context, _desiredLevelNum)) {
		UnloadLevel();
		HALRequestClose();
		return;
	}

	while ( !LevelDone() && ContinueRequested() && !HALWindowCloseRequested() )
	{
		StepFrame(true);
		PollLevelMenu();
	}

#pragma message ("KTS: write code to handle lives and restarting same level, etc.")
	DBSTREAM1( std::cout << ", _bContinue = " << _bContinue << ", _curLevel->done() = " << _curLevel->done() << std::endl; )

	UnloadLevel();
}

//==============================================================================
// Level menu (game/level_menu.h; docs/plans/2026-10-01-level-menu-selector.md)

void
WFGame::PollLevelMenu()
{
	levelmenu::ScriptFrame f;
	if (levelmenu::Script().Next(&f))		// wf_game --menu-input=...: back/quit at scripted frames
	{
		if (f.back) levelmenu::RequestReturn();
		if (f.quit) HALRequestClose();
	}
	// Back closes settings in both standalone levels and menu bundles. Consume
	// otherwise-unused standalone requests too, so an old Back cannot close a
	// settings form opened later.
	if (levelmenu::ConsumeReturnRequest())
	{
        if(wfprops::host().modal){wfprops::host().back();return;}
		if (!_levelMenuActive) return;
		levelmenu::Log("back to the menu");
		_desiredLevelNum = levelmenu::kAskPlayer;
		_bContinue = false;
	}
}

//-----------------------------------------------------------------------------

static_assert(levelmenu::kButtonA == EJ_BUTTONF_A && levelmenu::kButtonUp == EJ_BUTTONF_UP
              && levelmenu::kButtonDown == EJ_BUTTONF_DOWN, "level_menu.h's button bits must be the engine's");

int
WFGame::RunLevelMenu()
{
#if defined(DO_CD_IFF)
	using namespace levelmenu;
	assert(ValidPtr(_gameFile));

	// The TOC sector, read again here (DiskTOC keeps no tags), and the MENU chunk.
	std::vector<uint8_t> sector(DiskFileCD::_SECTOR_SIZE);
	_gameFile->SeekRandom(0);
	_gameFile->ReadBytes(sector.data(), int32(sector.size()));
	std::vector<TocEntry> toc;
	TocEntry menuEntry{};
	int levelCount = 0;
	if (!ParseToc(sector.data(), sector.size(), &toc) || !FindMenu(toc, &menuEntry, &levelCount))
	{
		levelmenu::Log("no MENU chunk in cd.iff: starting level 0");
		return 0;
	}
	const size_t sectors = (size_t(menuEntry.size) + DiskFileCD::_SECTOR_SIZE - 1) / DiskFileCD::_SECTOR_SIZE;
	std::vector<uint8_t> chunk(sectors * DiskFileCD::_SECTOR_SIZE);
	_gameFile->SeekRandom(int32(menuEntry.offset));
	_gameFile->ReadBytes(chunk.data(), int32(chunk.size()));
	Bundle bundle;
	std::string err;
	if (!ParseMenu(chunk.data(), menuEntry.size, levelCount, &bundle, &err))
	{
		levelmenu::Log("bad MENU chunk (%s): starting level 0", err.c_str());
		return 0;
	}
	const int autoLevel = AutoPick(bundle);
	if (autoLevel >= 0)
	{
		levelmenu::Log("%zu entr%s, no menu: LEVEL_TO_RUN=%d",
		        bundle.entries.size(), bundle.entries.size() == 1 ? "y" : "ies", autoLevel);
		return autoLevel;
	}
	if (!Drawer())
	{
		levelmenu::Log("no menu drawer on this platform: LEVEL_TO_RUN=%d (%s)",
		        bundle.entries[0].level, bundle.entries[0].name.c_str());
		return bundle.entries[0].level;
	}

	_levelMenuActive = true;
	SetMenuRunning(true);
	SetSelectorVisible(true);
#ifdef WF_RUNTIME_DIAGNOSTICS
	DebugServer_DiagnosticLevel(-1);
#endif
	auto& ui = presentation();
    const bool tv = ui.draw && ui.schemas.size() == bundle.entries.size();
    if (tv && ui.restore >= 0) {
        _levelMenuCursor = ui.restore;
        ui.restore = -1;
    }
    Menu menu(bundle, _levelMenuCursor, PlatformHint(), tv);
    auto editor = [&]() -> EntryEditor* {
        const size_t level = size_t(menu.ChosenLevel());
        return level < ui.schemas.size() ? EntryEditor::find(ui.schemas[level]) : nullptr;
    };
    EntryEditor* editing = nullptr;
    int displayed = -1;
    const auto began = std::chrono::steady_clock::now();
	levelmenu::Log("showing %zu entries (\"%s\"), cursor on %d",
	        bundle.entries.size(), bundle.title.c_str(), menu.Cursor());

#if DESIGNER_CHEATS
	{
		// The arcade HUD (gfx/gl/display.cc PageFlip) draws while any of these is set;
		// they still hold the last level's values when Backspace brought us back here.
		extern int wf_hud_score, wf_hud_timer, wf_hud_lives, wf_hud_game_over;
		extern int wf_hud_marble_state, wf_hud_entering_initials, wf_moon_overlay_enabled;
		wf_hud_score = wf_hud_timer = wf_hud_lives = wf_hud_game_over = 0;
		wf_hud_marble_state = wf_hud_entering_initials = wf_moon_overlay_enabled = 0;
	}
#endif

	IJoystick stick = JoystickNew(EJW_JOYSTICK1);
	std::vector<PhonepadRect> rects;
	std::vector<bitmaptext::Quad> glyphs;
	_display->ResetTime();
	int64_t nowMs = 0;
	int lastCursor = menu.Cursor();
	while (!HALWindowCloseRequested())
	{
		if (HALIsSuspended())			// Android onPause: no surface to draw into (as StepFrame)
		{
			HALPumpSuspendedEvents();
        menu.Resume();
        wfprops::host().suspend();
#ifdef WF_RUNTIME_DIAGNOSTICS
			DebugServer_DiagnosticPump(nullptr, true);
#endif
			usleep(16000);
			continue;
		}
		uint32_t buttons = 0;
		ScriptFrame f;
		if (Script().Next(&f))			// --menu-input: the script drives the menu
		{
			buttons = f.buttons;
			if (f.quit || f.back) HALRequestClose();
		}
		else
			buttons = uint32_t(JoystickGetButtonsF(stick));
		const int touchRow=levelmenu::ConsumeTouchRow();
		if(touchRow>=0)menu.TouchRow(touchRow);
#ifdef WF_RUNTIME_DIAGNOSTICS
        DebugServer_DiagnosticBegin(false, "selector", menu.Cursor());
#endif
        if(ConsumeReturnRequest()){if(wfprops::host().modal)wfprops::host().back();else HALRequestClose();}
        auto& settings = wfprops::host();
        settings.gesture(buttons, 0);
        propertyui::inputHost(buttons);
        if (editing && !settings.modal) {
            const bool launch = editing->finish();
            editing = nullptr;
            settings.bind(nullptr);
            if (launch) menu.Launch();
            else menu.Resume();
        } else if (!settings.modal && !settings.waitingForRelease()) {
            auto* available = editor();
            menu.Update(buttons, nowMs, available != nullptr);
            if (menu.OpenSettings() && available) {
                editing = available;
                editing->open(buttons);
            }
            wfdiag::Consume("selector", menu.WaitingForRelease()?"waiting-for-release":"menu-update", buttons);
        }
        if (tv) {
            const int visible = settings.modal ? -1 : menu.Cursor();
            if (visible != displayed) {
                displayed = visible;
                ui.draw(ui.context, visible, menu.First(), editor() != nullptr);
            }
        }
#ifdef WF_RUNTIME_DIAGNOSTICS
        DebugServer_DiagnosticPump(nullptr);
#endif
		if (menu.Cursor() != lastCursor)
		{
			lastCursor = menu.Cursor();
			levelmenu::Log("cursor on %d (%s)", lastCursor, bundle.entries[size_t(lastCursor)].name.c_str());
		}
		if (menu.Done())
			break;
		int w = 0, h = 0;
		_display->GetSurfaceSize(w, h);
        // The settings screens rebuild every frame; the menu only when it changed, so it
        // must rebuild once they close (they share the rectangle and glyph lists).
        if(wfprops::host().modal){rects.clear();glyphs.clear();propertyui::buildHost(w,h,rects,&glyphs);menu.Invalidate();}
        else if (tv) { rects.clear(); glyphs.clear(); }
        else menu.Build(w, h, &rects, &glyphs);
		_display->RenderBegin();
		Drawer()(rects.data(), int(rects.size()), w, h);
		wfui::DrawAboutArtwork(w, h);
		wfui::Draw(glyphs, w, h);		// the text, over the rectangles (game/ui_font.hp)
		_display->RenderEnd();
        _display->PageFlip(); // also pumps input
        nowMs = std::chrono::duration_cast<std::chrono::milliseconds>(
            std::chrono::steady_clock::now() - began).count();
	}
	JoystickDelete(stick);
	wfprops::host().bind(nullptr);
    if (editing) editing->finish();
    if (tv) ui.draw(ui.context, -1, 0, false);
	SetSelectorVisible(false);
	ConsumeReturnRequest();			// a Backspace pressed while the menu was up is not for the next level
	_levelMenuCursor = menu.Cursor();
	const int level = menu.ChosenLevel();
	levelmenu::Log("LEVEL_TO_RUN=%d (%s)", level, bundle.entries[size_t(menu.Cursor())].name.c_str());
	return level;
#else
	return 0;
#endif
}

//==============================================================================

#if defined(__EMSCRIPTEN__)
//-----------------------------------------------------------------------------
// v2 web main loop (plan Phase 7). One WFGame is live for the page, so a
// file-static back-pointer is enough for the C-ABI emscripten callback to reach
// it. This replaces RunLevel's blocking while loop + per-frame ASYNCIFY yield.

namespace {
	WFGame*    s_webGame      = nullptr;
	_DiskFile* s_webLevelFile = nullptr;
	void WebMainLoopThunk() { assert(s_webGame); s_webGame->WebTick(); }
}

void
WFGame::RunLevelWeb(_DiskFile* levelFile)
{
	s_webGame      = this;
	s_webLevelFile = levelFile;     // kept alive (chunk streaming) until WebTick unloads
	LoadLevel(levelFile);

	// fps=0 → requestAnimationFrame cadence; simulate_infinite_loop=1 throws the
	// Emscripten 'unwind' to escape the C stack and keep the runtime alive with
	// NO ASYNCIFY. This call never returns; the browser now drives WebTick, so
	// the HALStart/PIGSMain teardown after us is intentionally skipped (the page
	// owns process lifetime — same as any emscripten_set_main_loop app).
	emscripten_set_main_loop(WebMainLoopThunk, 0, 1);
}

void
WFGame::WebTick()
{
	// A pending animation frame can run before the contextlost event pauses the loop.
	if (emscripten_is_webgl_context_lost(emscripten_webgl_get_current_context())) return;
	// Same termination predicate as RunLevel's while condition; on the web -L
	// path there is no next level, so we stop (the last frame stays presented).
	if ( LevelDone() || !ContinueRequested() || HALWindowCloseRequested() )
	{
		emscripten_cancel_main_loop();
		UnloadLevel();
		if (s_webLevelFile)
		{
			MEMORY_DELETE(HALLmalloc, s_webLevelFile, DiskFile);
			s_webLevelFile = nullptr;
		}
		return;
	}
	StepFrame(true);                // browser composites the canvas when this returns
}

//-----------------------------------------------------------------------------
// The running level's mailboxes for the page's JavaScript: Module._wf_read_mailbox(1903) is
// the frame rate. docs/howto/embed-a-level-in-a-web-page.md shows them as a variable.
// A number that is no game or level mailbox reads as NaN and writes nothing, as does any
// number before a level is loaded: a page's typing error must not stop the engine.

namespace {
	bool WebMailbox(int box)
	{
		return s_webGame && s_webGame->CurrentLevel()
			&& ((box >= EMAILBOX_GLOBAL_USER_START && box < EMAILBOX_GLOBAL_SYSTEM_MAX)
			 || (box >= EMAILBOX_PERSISTENT_USER_START && box <= EMAILBOX_PERSISTENT_USER_MAX));
	}
}

extern "C" EMSCRIPTEN_KEEPALIVE double wf_read_mailbox(int box)
{
	return WebMailbox(box) ? double(s_webGame->CurrentLevel()->GetMailboxes().ReadMailbox(box).AsFloat()) : NAN;
}

extern "C" EMSCRIPTEN_KEEPALIVE void wf_write_mailbox(int box, double value)
{
	// 0 and 1 are the constants zero and one.
	if (WebMailbox(box) && box > 1)
		s_webGame->CurrentLevel()->GetMailboxes().WriteMailbox(box, Scalar::FromFloat(float(value)));
}
#endif // __EMSCRIPTEN__

#if defined(__EMSCRIPTEN__) && defined(WF_ENABLE_EDITOR)
//-----------------------------------------------------------------------------
// Web editor main loop. The browser owns cadence, so RunEditor's blocking
// for(;;) is inverted into a per-frame callback (same shape as RunLevelWeb).
// build → StepFrame(false) → present is preserved (the zero-latency local-edit
// invariant). engine/wf_edit/main.cc registers the build/present callbacks via
// SetEditorFrameCallbacks before HALStart, exactly as the native editor does.

namespace {
	WFGame*    s_webEditorGame = nullptr;
	_DiskFile* s_webEditorDf   = nullptr;
	void WebEditorLoopThunk() { assert(s_webEditorGame); s_webEditorGame->WebTickEditor(); }
}

void
WFGame::RunEditorWeb()
{
	extern const char* gLevelOverridePath;
	AssertMsg(gLevelOverridePath, "--editor requires -L<level-path>");

	_DiskFile* df = ConstructDiskFile(const_cast<char*>(gLevelOverridePath), HALLmalloc);
	assert(ValidPtr(df));
	df->SeekRandom(DiskFileCD::_SECTOR_SIZE);
	LoadLevel(df);

	s_webEditorGame = this;
	s_webEditorDf   = df;     // kept alive until WebTickEditor unloads

	// Never returns; the browser drives WebTickEditor each animation frame. The
	// HALStart / main() teardown after us is intentionally skipped (the page
	// owns process lifetime) — same as RunLevelWeb.
	emscripten_set_main_loop(WebEditorLoopThunk, 0, 1);
}

void
WFGame::WebTickEditor()
{
	Scalar dt;
	if (!sEditorBuild || !sEditorBuild(sEditorCtx))
	{
		emscripten_cancel_main_loop();
		UnloadLevel();
		if (s_webEditorDf)
		{
			MEMORY_DELETE(HALLmalloc, s_webEditorDf, _DiskFile);
			s_webEditorDf = nullptr;
		}
		return;
	}
	StepFrame(false, &dt);
	if (sEditorPresent)
		sEditorPresent(sEditorCtx);
}
#endif // __EMSCRIPTEN__ && WF_ENABLE_EDITOR

//==============================================================================

Scalar
WFGame::ReadSystemMailbox( int boxnum ) const
{
    RangeCheck(EMAILBOX_PERSISTENT_START,boxnum,EMAILBOX_PERSISTENT_MAX);

	switch(boxnum)
	{
		case EMAILBOX_LEVEL_TO_RUN:
			return Scalar( _desiredLevelNum, 0 );

		default:
			assert(0);
	};

	assert(0);
	return Scalar::zero;
}

//=============================================================================

void
WFGame::WriteSystemMailbox( int boxnum, Scalar value )
{
    RangeCheck(EMAILBOX_PERSISTENT_SYSTEM_START,boxnum,EMAILBOX_PERSISTENT_SYSTEM_MAX);

    switch(boxnum)
    {
        case EMAILBOX_LEVEL_TO_RUN:
            _desiredLevelNum = value.WholePart();
            DBSTREAM1( cscripting << "set desired level to " << _desiredLevelNum << std::endl; )
            break;
        default:
            AssertMsg(0, "WFGame::WriteSystemMailbox( " << boxnum << ", " << value << " )" );
    }
}

//=============================================================================
