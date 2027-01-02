#include "../../../engine/runtime_options.hpp"
#include <iff/chunksectors.hp>
#include "../../../engine/indexed_palette.h"
#include "../../../engine/about_card.h"
#include "../../../engine/runtime_property_host.hpp"
#include "../../../engine/room_render_settings.hpp"
#include "../../../engine/runtime_diagnostics.hpp"
#include "../../../engine/runtime_editable_list.hpp"
#include "../../../engine/runtime_oad_adapter.hpp"
#include "../../../engine/runtime_edit_all.hpp"
#include "../../../engine/runtime_diagnostics_form.hpp"
#include "runtime_profile.hp"
#include "wallclock.hp"
#include "loading_events.h"
#include "bitmap_presenter.hp"
#include <algorithm>
#include <oas/light.ht>
#include <cstdio>
#include <map>
#include <set>
#include <string>
#include <vector>
#if defined(WF_RUNTIME_EDIT_ALL)
#include <cctype>
#include <cstring>
#include <fstream>
#include <iterator>
#endif
#if defined(__ANDROID__)
#include <android/log.h>
#include <memory/lmalloc.hp>
#endif
//==============================================================================
// level.cc:
// Copyright ( c ) 1994,1995,1996,1997,1998,1999,2000,2001,2002,2003 World Foundry Group.  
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
// Description: you name it, it's in here!
//==============================================================================

//#define USE_TEST_CAMERA

#define _LEVEL_CC

#include <anim/path.hp>
#include "sim_constants.hp"   // kMaxSimDeltaSeconds
#include <movement/movement.hp>
#include <room/room.hp>
#include <gfx/static_mesh.hp>
#include <gfx/renderer_backend.hp>
#include <gfx/authored_view.hp>
#include <gfx/display.hp>
#include <physics/collision.hp>
#ifdef PHYSICS_ENGINE_JOLT
#include <physics/jolt/jolt_backend.hp>
#endif
#include <room/rooms.hp>
#include <room/actrooms.hp>
#include <room/actroit.hp>
#include <asset/assets.hp>
#include <asset/assslot.hp>

#include <hal/hal.h>
#include <hal/halconv.h>
#include <math/euler.hp>
#include <math/angle.hp>
#include <gfx/material.hp>
#include <gfx/rendmatt.hp>
#include <cpplib/libstrm.hp>
#include <cpplib/algo.hp>
#include <math/vector3.hp>
#include <oas/levelobj.ht>
#include "levelobj_fields.hp"
#include <oas/matte.ht>
#include <audio/device.hp>

//-----------------------------------------------------------------------------

#include "level.hp"
#include "level_rotation.h"
#include "metal_settings.hp"
#include "lighting_settings.hp"
#include "actor.hp"
#include "camera.hp"
#include "levelobj.hp"
#include "game.hp"
#include "gamestrm.hp"
#include "global_settings.hp"

#include "debug_server.hp"

//==============================================================================
// objects.inc contains a list of includes to include all .hp files for game objects

#include "oas/objects.inc"
#include <oas/beechsettings.ht>
#include <oas/faerysettings.ht>
#include <oas/levelrendersettings.ht>

//==============================================================================
// this is where the case statment built by the oad conversion process is included

#ifdef WF_OBJECT_FACTORY_FILTERED
#include "objects_filtered.c"   // generated/: only the kinds of one level set (WF_LEVEL_SET_KINDS)
#else
#include "oas/objects.c"
#endif

namespace {
const char* const kOadObjectNames[] = {
#include <oas/objects.names>
};
static_assert(sizeof(kOadObjectNames) / sizeof(kOadObjectNames[0]) == Actor::MAX_OBJECT_TYPES,
              "object type names must match objects.e");
}

//==============================================================================
// Externs
//=============================================================================

extern Scalar FakeFrameRate;

#if defined(JOYSTICK_RECORDER)
extern bool bJoyPlayback;	  			// Set true to enable joystick playback
extern std::ifstream* joystickInputFile;		// File for joystick playback data
#endif

//==============================================================================
// Globals
//==============================================================================

bool gDoomStick = false;
bool gBungeeCam = false;

//[unused]int framenum = 0;

// If set to a nonzero value, break when wallClock reaches WALL_CLOCK_BREAKPOINT_VALUE
Scalar WALL_CLOCK_BREAKPOINT_VALUE = Scalar::zero;

//==============================================================================
// Functions
//==============================================================================

#if SW_DBSTREAM

std::ostream& operator <<( std::ostream& s, const Level& level )
{
	return level._print( s );
}

std::ostream&
Level::_print( std::ostream& s ) const
{
    s << "Level: " << std::endl;
	for (int i=0; i<_actors.Size(); ++i )
	{
		if ( _actors[ i ] )
		{
         assert(IsActor(_actors[i]));
         Actor* actor = static_cast<Actor*>(_actors[i]);
			actor->printDetailed( s );
			s << std::endl;
		}
	}
	s << "Mailboxes: " << _mailboxes << std::endl;
	return s;
}

#endif // SW_DBSTREAM

//==============================================================================
// class Level
//==============================================================================

//==============================================================================
// Level constructor, this initializes a level
// we are going to rename this to World soon

void
Level::initLevelOad()
{
	// Find "LevelObj" object
	_levelOad = NULL;
	_levelOadSize = 0;
	assert( ValidPtr( _levelData ) );
	assert( _levelData->objectCount);
	for ( int index = 0; index < _levelData->objectCount; ++index )
	{
		int32 * objArray = ( int32 * )( (char * )_levelData + ( _levelData->objectsOffset ));
		_ObjectOnDisk * objdata = ( _ObjectOnDisk * )( (( char * )_levelData ) + objArray[index] );
		if ( objdata->type == Actor::LevelObj_KIND )
		{
			if ( _levelOad )
				DBSTREAM1( cwarn << "Warning: Multiple LevelObj objects in level, using first" << std::endl; )
			else
			{
				_levelOad = ( _LevelObj * )( objdata + 1 );
				// Payload length bounds reads of fields appended to the
				// Level Object later (game/levelobj_fields.hp).
				_levelOadSize = objdata->OADSize;
			}
		}
	}
	if ( !_levelOad )
		DBSTREAM1( cwarn << "Warning: No LevelObject object in level (using defaults)" << std::endl; )
	// One-time load report under --frame-profile: which Level Object layout
	// this level carries and the level-owned renderer setting it selects.
	if ( wf_profile::enabled() )
		fprintf( stderr, "level-object: payload-bytes=%d prewarm-no-palette-program=%d\n",
		         int(_levelOadSize), PrewarmNoPaletteProgram() ? 1 : 0 );
}

//==============================================================================

void
Level::StartRigidBodies()
{
	if ( _hasRigidBodies )
		return;
	_hasRigidBodies = true;
#ifdef PHYSICS_ENGINE_JOLT
	// Actors built later call SupportRigidBodies themselves.
	for ( int index = 0; index < _actors.Size(); ++index )
		if ( BaseObject* object = _actors[index] )
			if ( IsActor(object) )
				static_cast<Actor*>(object)->SupportRigidBodies(object->kind());
#endif
}

//==============================================================================

void
Level::SetBackgroundColor(const Color& color)
{
	AssertMsg( !_hasBackgroundColor, "a level holds at most one Color matte" );
	_hasBackgroundColor = true;
	_backgroundColor = color;
}

//==============================================================================

void
Level::AddMeshMatte(Actor* matte)
{
	assert(ValidPtr(matte));
	const Scalar distance = matte->GetMeshBlockPtr()->GetDistance();
	auto at = _meshMattes.begin();
	while(at != _meshMattes.end() && (*at)->GetMeshBlockPtr()->GetDistance() >= distance)
		++at;						// after every matte as far or farther: equal Distances keep level order
	_meshMattes.insert(at, matte);
}

bool
Level::IsMeshMatte(const Actor* actor) const
{
	return actor->kind() == Actor::Matte_KIND && actor->GetMeshBlockPtr()->MatteType == MATTE_TYPE_MESH;
}

//==============================================================================
// The matte pass: every visible Mesh matte, farthest first, moved to the
// camera's position for its draw (so only the camera's turn and tilt show), with
// depth testing and writing off. Called inside the first room's render bracket,
// after its lights, before any world actor. Each matte's translucent faces are
// drawn at once, in order, never sorted against the world.

void
Level::RenderMeshMattes()
{
	if(_meshMattes.empty())
		return;
	RendererBackend& backend = RendererBackendGet();
	const Vector3 eye = _camera->GetRenderCamera().GetPosition()[3];
	if (_paintedSky) {
        // The director derives all three inputs from the effective time of day.
        backend.SetPaintedSky(_mailboxes.ReadMailbox(573).AsFloat(),
                              _mailboxes.ReadMailbox(574).AsFloat(),
                              _mailboxes.ReadMailbox(575).AsFloat());
    }
    backend.SetMattePass(true);
	for(Actor* matte : _meshMattes)
	{
		if(!matte->isVisible())
			continue;
		PhysicalAttributes& attributes = matte->GetWritablePhysicalAttributes();
		const Vector3 authored = attributes.Position();
		attributes.SetPosition(eye);
		_camera->Render(*matte, LevelClock());
		attributes.SetPosition(authored);
		wf_profile::count(wf_profile::MatteDraws);
	}
	backend.SetMattePass(false);
}

//==============================================================================

bool
Level::PrewarmNoPaletteProgram() const
{
	return LevelObjPrewarmNoPaletteProgram( _levelOad, _levelOadSize );
}

//==============================================================================

void
Level::initModels()
{
	// setup the 3D object table
	assert( ValidPtr( _levelData ) );
//	_modelData = ( _ModelOnDisk * )( (char * )_levelData + ( _levelData->modelsOffset ));
//	_modelData = NULL;	// Velocity is being weened off of filenames...
}

//==============================================================================

void
Level::constructObject( SObjectStartupData& startupData, int index )
{
	_ObjectOnDisk* objdata = startupData.objectData;
	assert( ValidPtr( objdata ));

	DBSTREAM2( cdebug << "Constructing object of type " << objdata->type << "..."; )
	AssertMsg( objdata->type, "Invalid object type %d" );
	assert( ValidPtr( &startupData ));
	assert( _actors[ index ] == NULL );
	startupData.idxActor = index;
	Actor * pCreatedActor = ConstructOadObject( objdata->type, &startupData );
	DBSTREAM2( cflow << "after Constructor " << std::endl; )
	//printf("creating actor index %d at addres %p\n",index,pCreatedActor);
//	if(index == 31)
//		printf("creating actor #31\n");
	_actors[ index ] = pCreatedActor;                             // this will null or set this entry
	if ( pCreatedActor )
	{
//	DBSTREAM2( cdebug << *pCreatedActor << std::endl; )
		assert( !_templateObjects[ index ] );

		if (pCreatedActor->kind()==Actor::Light_KIND && static_cast<Light*>(pCreatedActor)->Type()==POINT_LIGHT) {
            if (std::find(_pointLights.begin(),_pointLights.end(),index)==_pointLights.end())
                _pointLights.push_back(index);
            _hasSceneLighting=true;
        }
        if ( pCreatedActor->kind() == Actor::Player_KIND )
		{
			// only allow one main character for the level
			DBSTREAM2( cdebug << " constructing main character" << std::endl; )
			//[multiplayer]AssertMsg( mainCharacter() == NULL, "More than one Main Character placed in level ( only 1 allowed )" );
			setMainCharacter( pCreatedActor );
			updateMainCharacter();
		}
		else if ( pCreatedActor->kind() == Actor::CamShot_KIND )
		{
			// Bootstrap camera when scripting is disabled: write the first CamShot's
			// object index to EMAILBOX_CAMSHOT so DelayCameraHandler transitions
			// instead of asserting after 5 frames.
			if ( GetMailboxes().ReadMailbox( EMAILBOX_CAMSHOT ) == Scalar(0,0) )
				GetMailboxes().WriteMailbox( EMAILBOX_CAMSHOT, Scalar( index, 0 ) );
		}
		else if ( pCreatedActor->kind() == Actor::Camera_KIND )
		{
			// only allow one camera for the level
			DBSTREAM2( cdebug << " constructing camera" << std::endl; )
			AssertMsg( _camera == NULL, "Multiple cameras found in level ( only 1 allowed )" );
			_camera = ( Camera * ) pCreatedActor;
			}
		else if ( pCreatedActor->kind() == Actor::Director_KIND )
		{
			// only allow one Director for the level
			DBSTREAM2( cdebug << " constructing director" << std::endl; )
			AssertMsg( _director == NULL, "Multiple Directors found in level ( only 1 allowed )" );
			_director = ( Director * ) pCreatedActor;
		}
		else
		{
			DBSTREAM2( cdebug << " ordinary object" << std::endl; )
		}
	}
	else if ( objdata->type == Actor::LevelObj_KIND )
	{
		DBSTREAM2( cdebug << " constructing level object" << std::endl; )
	}
	else
	{
		DBSTREAM2( cdebug << " object is templated " << std::endl; )
	}
}

//==============================================================================

void
Level::ConstructStartupData( SObjectStartupData& startupData, _ObjectOnDisk* objdata, int index )
{
	if ( objdata->pathIndex != PATH_NULL )
	{
// 	assert( 0 <= objdata->pathIndex && objdata->pathIndex < _numPaths );

		int32 * pathArray = ( int32 * )( (char * )_levelData + ( _levelData->pathsOffset ));
		int index = objdata->pathIndex;

		_PathOnDisk * pathData = ( _PathOnDisk * )( (( char * )_levelData ) + pathArray[index] );
//		_PathOnDiskEntry * entryArray = ( _PathOnDiskEntry * )( pathData + 1 );

//		startupData.pathData = entryArray;
		startupData.path = pathData;
	}
	else
		startupData.path = NULL;

	startupData.objectData = objdata;
	startupData.commonBlock = _commonBlock;
	startupData.idxCreator = 0;
	startupData.roomNum = ObjectIsInWhichRoom( index, _levelData );
	startupData.memory = _memory;
    startupData.currentTime = LevelClock();
    startupData.messagePortMemPool = _game.MessagePortMemPool();
    startupData.mailboxes = &_mailboxes;

    //assert(ValidPtr(((char*)_levelData)  + _levelData->channelsOffset ));
    //startupData.channelArray = (int32*) ((char*)_levelData)  + _levelData->channelsOffset );
    //assert(ValidPtr(startupData.channelArray));

    startupData.levelOnDisk = &GetLevelData();

//	_joystickOutputFile = new (HALLmalloc) ofstream("test.txt");			// Used to output a joystick record file
}

//==============================================================================

Scalar
Level::EvalScript( const void* script, int objectIndex, int language )
{
	ValidatePtr(script);
   Scalar data = _interpreter->RunScript(script,objectIndex,language);
	return data;
}


//==============================================================================

PRoomObjectListCheckFunc checkList[5] = 
{
   static_cast<PRoomObjectListCheckFunc>(&Actor::CanCollide),
   static_cast<PRoomObjectListCheckFunc>(&Actor::CanRender),
   static_cast<PRoomObjectListCheckFunc>(&Actor::CanUpdate),
   static_cast<PRoomObjectListCheckFunc>(&Actor::IsLight),
   static_cast<PRoomObjectListCheckFunc>(&Actor::IsActivationBox)
};

//==============================================================================

WorldFoundryMailboxesManager::WorldFoundryMailboxesManager(BaseObjectList& objects, Mailboxes& mailboxes) :
 _objects(objects),
 _mailboxes(mailboxes)
{

}

WorldFoundryMailboxesManager::~WorldFoundryMailboxesManager()
{

}


Mailboxes& 
WorldFoundryMailboxesManager::LookupMailboxes(int objectIndex)
{
    DBSTREAM5(cmailbox << "wfmbm: index = " << objectIndex << std::endl; )
    if(objectIndex)
    {
        BaseObject* obj = _objects[objectIndex];
        assert(ValidPtr(obj));
        return obj->GetMailboxes();
    }
    return _mailboxes;
}

//==============================================================================
// E3 phase 0 measurement: one-time static report of what the level draws and how
// its objects are spread over the Rooms. Printed to stderr once, at the end of
// loading, and only under --frame-profile; nothing runs per frame. Mesh data
// exists only for objects whose room is active at that moment (the asset slots
// of other rooms are not loaded), so the mesh-stats cover the rooms bound at
// load; room-stats list every room regardless.

namespace {

struct MeshAssetStats
{
	int vertices, faces, instances, firstActor;
};

void
ReportLevelLoadStats(const LevelRooms& levelRooms)
{
	if(!wf_profile::enabled())
		return;

	const int kBytesPerBakedVertex = 76;		// ModernRendererBackend::Vert, 19 floats
	std::set<const Actor*> seen;
	std::map<int32,MeshAssetStats> meshes;		// keyed by mesh asset id
	long instances = 0, procedural = 0, proceduralFaces = 0, unbound = 0;
	long totalFaces = 0, totalVertices = 0;

	for(int roomIndex = 0; roomIndex < levelRooms.NumberOfRooms(); ++roomIndex)
	{
		BaseObjectIteratorWrapper iter = levelRooms.GetRoom(roomIndex).ListIter(ROOM_OBJECT_LIST_RENDER);
		while(!iter.Empty())
		{
			const Actor* actor = static_cast<const Actor*>(&(*iter));
			++iter;
			if(!seen.insert(actor).second)
				continue;						// an actor can be listed in several rooms
			const RenderActor* renderActor = actor->PeekRenderActor();
			if(!renderActor)
			{
				++unbound;
				continue;
			}
			const RenderObject3D* object = renderActor->GetRenderObject();
			if(!object)
				continue;
			const int faces = object->GetFaceCount(), vertices = object->GetVertexCount();
			++instances;
			totalFaces += faces;
			totalVertices += vertices;
			const int modelType = actor->GetMeshBlockPtr()->ModelType;
			if(modelType == MODEL_TYPE_MESH || modelType == MODEL_TYPE_SCARECROW)
			{
				MeshAssetStats& m = meshes[actor->GetMeshName()];
				if(m.instances == 0)
				{
					m.vertices = vertices;
					m.faces = faces;
					m.firstActor = actor->GetActorIndex();
				}
				++m.instances;
			}
			else
			{
				++procedural;						// box: its vertices are built per instance
				proceduralFaces += faces;
			}
		}
	}

	long uniqueFaces = 0, uniqueVertices = 0;
	std::vector<std::pair<int32,MeshAssetStats> > bySize(meshes.begin(), meshes.end());
	for(size_t i = 0; i < bySize.size(); ++i)
	{
		uniqueFaces += bySize[i].second.faces;
		uniqueVertices += bySize[i].second.vertices;
	}
	std::stable_sort(bySize.begin(), bySize.end(),
		[](const std::pair<int32,MeshAssetStats>& a, const std::pair<int32,MeshAssetStats>& b) { return a.second.faces > b.second.faces; });

	fprintf(stderr,"mesh-stats: render-objects=%ld asset-mesh-objects=%ld procedural-objects=%ld unbound-render-actors=%ld rooms=%d\n",
		instances, instances - procedural, procedural, unbound, levelRooms.NumberOfRooms());
	fprintf(stderr,"mesh-stats: unique-meshes=%zu (by mesh asset id; every object loads its own copy of the data)\n", meshes.size());
	fprintf(stderr,"mesh-stats: total-faces=%ld total-vertices=%ld (all render objects, procedural included: %ld faces)\n",
		totalFaces, totalVertices, proceduralFaces);
	fprintf(stderr,"mesh-stats: unique-faces=%ld unique-vertices=%ld (asset meshes counted once)\n", uniqueFaces, uniqueVertices);
	fprintf(stderr,"mesh-stats: baked-bytes-all-objects=%ld baked-bytes-unique-meshes=%ld (faces x 3 unshared vertices x %d B)\n",
		totalFaces * 3 * kBytesPerBakedVertex, uniqueFaces * 3 * kBytesPerBakedVertex, kBytesPerBakedVertex);
	for(size_t i = 0; i < bySize.size() && i < 10; ++i)
		fprintf(stderr,"mesh-stats: top%zu mesh-id=0x%08x faces=%d vertices=%d instances=%d first-object=%d\n",
			i + 1, unsigned(bySize[i].first), bySize[i].second.faces, bySize[i].second.vertices,
			bySize[i].second.instances, bySize[i].second.firstActor);

	// objects per room: one line per Room. total = distinct objects in any list;
	// bound-meshes / bound-faces = the render objects loaded for it right now.
	for(int roomIndex = 0; roomIndex < levelRooms.NumberOfRooms(); ++roomIndex)
	{
		const Room& room = levelRooms.GetRoom(roomIndex);
		static const char* const listNames[] = {"collide","render","update","light","activation"};
		static const int listIds[] = {ROOM_OBJECT_LIST_COLLIDE, ROOM_OBJECT_LIST_RENDER, ROOM_OBJECT_LIST_UPDATE, ROOM_OBJECT_LIST_LIGHT, ROOM_OBJECT_LIST_ACTIVATION_BOX};
		std::set<const BaseObject*> distinct;
		int counts[5] = {0,0,0,0,0};
		int boundMeshes = 0;
		long boundFaces = 0;
		for(int list = 0; list < 5; ++list)
		{
			BaseObjectIteratorWrapper iter = room.ListIter(listIds[list]);
			while(!iter.Empty())
			{
				++counts[list];
				distinct.insert(&(*iter));
				if(listIds[list] == ROOM_OBJECT_LIST_RENDER)
				{
					const RenderActor* renderActor = static_cast<const Actor*>(&(*iter))->PeekRenderActor();
					const RenderObject3D* object = renderActor ? renderActor->GetRenderObject() : NULL;
					if(object)
					{
						++boundMeshes;
						boundFaces += object->GetFaceCount();
					}
				}
				++iter;
			}
		}
		std::string adjacent;
		for(int a = 1; a < MAX_ACTIVE_ROOMS; ++a)		// [0] is the room itself
			if(const Room* adj = room.GetAdjacentRoom(a))
				adjacent += (adjacent.empty() ? "" : ",") + std::to_string(adj->GetRoomIndex());
		fprintf(stderr,"room-stats: room=%d total=%zu", room.GetRoomIndex(), distinct.size());
		for(int list = 0; list < 5; ++list)
			fprintf(stderr," %s=%d", listNames[list], counts[list]);
		fprintf(stderr," bound-meshes=%d bound-faces=%ld adjacent=%s\n", boundMeshes, boundFaces, adjacent.empty() ? "-" : adjacent.c_str());
	}
}

}	// namespace

//==============================================================================

Level::Level
(
	WFGame& game
	,_DiskFile* diskFile
	,ViewPort& viewPort
    ,VideoMemory& videoMemory
    ,Mailboxes* parentMailboxes
)
  :
	_game( game ),
	_viewPort( viewPort ),
	_theLevelRooms( NULL ),
	_theActiveRooms( NULL ),
	_levelFile( diskFile ),
	_hardwareInput1( NULL ),
	_hardwareInput2( NULL ),
	_hardwareInput3( NULL ),
	_hardwareInput4( NULL ),
#if defined(JOYSTICK_RECORDER)
	_joystickPlaybackInput( NULL ),
	_joystickOutputFile( NULL ),
#endif
	_done( false ),
	_director( NULL ),
	_camera( NULL ),
	_mainCharacter( NULL ),
	_idealMainCharacter( NULL ),
	_numToBeRemovedObjects( 0 ),
	_camShotMailBox( 0 ),
    _scratchMailboxes(EMAILBOX_SCRATCH_START,EMAILBOX_SCRATCH_MAX-EMAILBOX_SCRATCH_START,parentMailboxes),
    _mailboxes(*this, &_scratchMailboxes),
    _mailboxesManager(this->_actors,_mailboxes)
{
	DBSTREAM1( cflow << "Level::Level:" << std::endl; )

#if SW_DBSTREAM
	// Update Actor::Print's cached level number for its levels.txt lookup.
	// Replaces the prior theGame->GetLevelNum() lookup (theGame removed in
	// Phase 0b WFGame de-globaling, 2026-05-18).
	Actor::SetPrintLevelNum( _game.GetLevelNum() );
#endif

#if 0                   // kts used to check levelcon.h sizes
    std::cout << "sizeof(_CollisionRectOnDisk) = " << sizeof(_CollisionRectOnDisk) << std::endl;
    std::cout << "sizeof(wf_euler) = " << sizeof(wf_euler) << std::endl;
    std::cout << "sizeof(_ObjectOnDisk) = " << sizeof(_ObjectOnDisk) << std::endl;
    std::cout << "sizeof(_RoomOnDiskEntry) = " << sizeof(_RoomOnDiskEntry) << std::endl;
    std::cout << "sizeof(_RoomOnDisk) = " << sizeof(_RoomOnDisk) << std::endl;
    std::cout << "sizeof(_PathOnDisk) = " << sizeof(_PathOnDisk) << std::endl;
    std::cout << "sizeof(_ChannelOnDiskEntry) = " << sizeof(_ChannelOnDiskEntry) << std::endl;
    std::cout << "sizeof(_ChannelOnDisk) = " << sizeof(_ChannelOnDisk) << std::endl;
    std::cout << "sizeof(_LevelOnDisk) = " << sizeof(_LevelOnDisk) << std::endl;
    std::cout << "LINEAR_COMPRESSION = " << LINEAR_COMPRESSION << std::endl;
    std::cout << "CONSTANT_COMPRESSION = " << CONSTANT_COMPRESSION << std::endl;
    std::cout << "RLE_COMPRESSION = " << RLE_COMPRESSION << std::endl;
    std::cout << "AMBIENT_LIGHT = " << AMBIENT_LIGHT << std::endl;
    std::cout << "DIRECTIONAL_LIGHT = " << DIRECTIONAL_LIGHT << std::endl;
    std::cout << "LEVEL_VERSION = " << LEVEL_VERSION << std::endl;

    std::cout << "offsetof(wf_euler.a) = " << offsetof(wf_euler,a) << std::endl;
    std::cout << "offsetof(wf_euler.b) = " << offsetof(wf_euler,b) << std::endl;
    std::cout << "offsetof(wf_euler.c) = " << offsetof(wf_euler,c) << std::endl;
    std::cout << "offsetof(wf_euler.order) = " << offsetof(wf_euler,order) << std::endl;

    std::cout << "offsetof(_ObjectOnDisk.type     ) = " << offsetof(_ObjectOnDisk,type     ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.x        ) = " << offsetof(_ObjectOnDisk,x        ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.y        ) = " << offsetof(_ObjectOnDisk,y        ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.z        ) = " << offsetof(_ObjectOnDisk,z        ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.x_scale  ) = " << offsetof(_ObjectOnDisk,x_scale  ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.y_scale  ) = " << offsetof(_ObjectOnDisk,y_scale  ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.z_scale  ) = " << offsetof(_ObjectOnDisk,z_scale  ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.rotation ) = " << offsetof(_ObjectOnDisk,rotation ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.coarse   ) = " << offsetof(_ObjectOnDisk,coarse   ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.oadFlags ) = " << offsetof(_ObjectOnDisk,oadFlags ) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.pathIndex) = " << offsetof(_ObjectOnDisk,pathIndex) << std::endl;
    std::cout << "offsetof(_ObjectOnDisk.OADSize  ) = " << offsetof(_ObjectOnDisk,OADSize  ) << std::endl;
#endif

	assert( ValidPtr( diskFile ) );
	theLevel = this;

#if defined(JOYSTICK_RECORDER)
	_joystickOutputFile = new (HALLmalloc) std::ofstream("joystick.out");
#endif

	// load the RAM configuration
	char memoryConfigurationBytes[ DiskFileCD::_SECTOR_SIZE ];
	struct levelMemoryConfiguration* plmc = (struct levelMemoryConfiguration*)memoryConfigurationBytes;
	assert( ValidPtr( plmc ) );

	assert( ValidPtr( _levelFile ) );
	// kts assumes diskFile is seeked to begining of the level iff chunk on disk
	// so this seek is done in game
    const int32 propertyRamStart = _levelFile->FilePos();
	_levelFile->ReadBytes( memoryConfigurationBytes, DiskFileCD::_SECTOR_SIZE );
    const uint32 ramSize = plmc->cbRamChunk;
    wfprops::activeRegistry()=&_runtimeProperties;
    wfprops::host().bind(&_runtimeProperties);
    // Resolve the four live percentages on load and edits. Other cameras
    // keep their authored treatment without needing a settings holder.
    auto applyWatercolor = [this](const wfprops::Object& object) {
        if (!_camera) return;
        // Bind the shared OAS sheet by key. Offsets vary between settings actors.
        const char* keys[] = {"Wash", "Granulation", "Edge pigment", "Paper tooth"};
        float values[4] = {};
        unsigned present = 0;
        for (const auto& field : object.fields) {
            if (!field.stored() || field.group != "Watercolor") continue;
            for (unsigned i = 0; i < 4; ++i) {
                if (field.key != keys[i]) continue;
                const auto* value = object.get(field.id);
                if (!value || field.width != 4 || field.scale != 0 ||
                    field.minimum != 0 || field.maximum != 100 || (present & (1u << i))) return;
                values[i] = .01f * std::clamp(std::atoi(value->c_str()), 0, 100);
                present |= 1u << i;
            }
        }
        if (present == 15)
            _camera->GetRenderCamera().SetWatercolor({values[0], values[1], values[2], values[3]});
    };
    // Keep the Temple's optional stained-glass shaft in a script-visible mailbox.
    // The OAS field is editable; its value changes only after the form commits.
    auto applyStainedGlassLight=[this](const wfprops::Object& settings){
        const std::string* value=nullptr;
        for(const auto& field:settings.fields) if(field.stored()&&field.key=="Stained glass light") { value=settings.get(field.id);break; }
        _mailboxes.WriteMailbox(621,Scalar(value&&*value=="1"?1:0,0));
    };
    // Pick in 3D: where the chooser's objects are, read only while it is open.
    wfprops::host().world.camera=[](wfpick::Camera& camera){return RendererBackendGet().CameraMatrices(camera.view,camera.proj);};
    wfprops::host().world.locate=[this](uint32_t actor,wfpick::Candidate& candidate){
        if(actor==0||int(actor)>=GetMaxObjectIndex())return false;
        BaseObject* object=GetObject(int(actor));if(!object||!IsActor(object))return false;
        const Actor* a=static_cast<const Actor*>(object);const PhysicalAttributes& physical=a->GetPhysicalAttributes();
        const Vector3& p=physical.Position();candidate.position={p.X().AsFloat(),p.Y().AsFloat(),p.Z().AsFloat()};
        // Meshless objects (settings holders) show a gear at their position.
        candidate.bounded=a->GetMeshName()!=0;
        if(candidate.bounded){const Vector3 lo=physical.Min(),hi=physical.Max();
            candidate.lo={lo.X().AsFloat(),lo.Y().AsFloat(),lo.Z().AsFloat()};candidate.hi={hi.X().AsFloat(),hi.Y().AsFloat(),hi.Z().AsFloat()};}
        return true;};
	assert( plmc->tagRam == IFFTAG('R','A','M','\0') );
	assert( plmc->tagObjects == IFFTAG('O','B','J','D') );
	assert( plmc->tagPerm == IFFTAG('P','E','R','M') );
	assert( plmc->tagRoom == IFFTAG('R','O','O','M') );
	assert( plmc->tagFlags == IFFTAG('F','L','A','G') );

	gDoomStick = plmc->doomStickFlag;
	gBungeeCam = plmc->bungeeCamFlag;

	// Optional 'SLOT' RAM field: how many active room-asset slots to allocate.
	// Absent → DEFAULT_ACTIVE_ROOM_SLOTS (3, "normal streaming"). Levels needing
	// more declare it (moon 'SLOT' 9 for its chunk ring; filesys 'SLOT' 1).
	int numActiveRoomSlots = (plmc->tagSlots == IFFTAG('S','L','O','T'))
	                         ? (int)plmc->numActiveRoomSlots : DEFAULT_ACTIVE_ROOM_SLOTS;
	if (numActiveRoomSlots < 1)                  numActiveRoomSlots = 1;
	if (numActiveRoomSlots > MAX_ACTIVE_ROOMS)   numActiveRoomSlots = MAX_ACTIVE_ROOMS;
	// The largest room page, beside SLOT: the cook appends 'VRPG' width height to
	// RAM. 0x0 = the rooms are cooked into the perm page. Absent (older levels) =
	// the --vram-slot size.
	int roomPageWidth = VideoMemory::VRAMTransientWidth, roomPageHeight = VideoMemory::VRAMTransientHeight;
	for (unsigned off = 44; off + 12 <= ramSize + 8 && off + 12 <= 2048; off += 4) {
		uint32 field[3]; std::memcpy(field, memoryConfigurationBytes + off, 12);
		if (field[0] == IFFTAG('V','R','P','G')) { roomPageWidth = int(field[1]); roomPageHeight = int(field[2]); break; }
	}

//	_memory = new (HALLmalloc) DMalloc(HALLmalloc,340000,MEMORY_NAMED("Level DMalloc"));
	Memory* newMemory = new (HALLmalloc) DMalloc(HALLmalloc,plmc->cbObjectsDRam,MEMORY_NAMED("Level DMalloc"));
	assert( ValidPtr( newMemory ) );
	_memory.Set(newMemory,&HALLmalloc);
    // A level may carry indexed palette tables after its ordinary assets.
    // The sector-aligned locator is in RAM; the payload is immutable and its
    // selected table is copied into the shared runtime selection.
    wfshader::Metal() = {};
    wfpalette::active().reset();
    bool indexedPaletteLoaded = false;
    for (unsigned off = 44; off + 12 <= ramSize + 8 && off + 12 <= 2048; off += 4) {
        uint32 locator[3]; std::memcpy(locator, memoryConfigurationBytes + off, 12);
        if (locator[0] != IFFTAG('I','P','L','T')) continue;
        if (indexedPaletteLoaded || locator[1] < 2048 || locator[1] % 2048 ||
            locator[2] < 16 || locator[2] > 256 * wfpalette::kTableBytes + 4096 ||
            locator[2] % 2048 || locator[1] > uint32(INT32_MAX - propertyRamStart) - locator[2]) {
            std::fprintf(stderr, "INDEXED_PALETTE invalid locator\n"); std::abort();
        }
        std::vector<std::uint8_t> bundle(locator[2]);
        const int32 resume = _levelFile->FilePos();
        _levelFile->SeekRandom(propertyRamStart + locator[1]);
        _levelFile->ReadBytes(bundle.data(), locator[2]);
        _levelFile->SeekRandom(resume);
        uint32 payload = 0; std::memcpy(&payload, bundle.data() + 4, 4);
        if (std::memcmp(bundle.data(), "IPLT", 4) || payload > locator[2] - 8 ||
            !wfpalette::active().load(bundle.data() + 8, payload)) {
            std::fprintf(stderr, "INDEXED_PALETTE invalid payload\n"); std::abort();
        }
        indexedPaletteLoaded = true;
    }
    // The About card of the level's settings (name, version, picture): an 'ABUT' chunk beside the
    // palettes, found the same way (scripts/about_art.py; plan 2026-12-12-gompa-about-sheet).
    // A damaged card is not worth stopping a level for: the About sheet shows without it.
    wfabout::reset();
    for (unsigned off = 44; off + 12 <= ramSize + 8 && off + 12 <= 2048; off += 4) {
        uint32 locator[3]; std::memcpy(locator, memoryConfigurationBytes + off, 12);
        if (locator[0] != IFFTAG('A','B','U','T')) continue;
        if (locator[1] < 2048 || locator[1] % 2048 || locator[2] < 2048 || locator[2] > 13 * 1024 * 1024 ||
            locator[2] % 2048 || locator[1] > uint32(INT32_MAX - propertyRamStart) - locator[2]) {
            std::fprintf(stderr, "ABOUT_CARD invalid locator\n"); break;
        }
        std::vector<std::uint8_t> bundle(locator[2]);
        const int32 resume = _levelFile->FilePos();
        _levelFile->SeekRandom(propertyRamStart + locator[1]);
        _levelFile->ReadBytes(bundle.data(), locator[2]);
        _levelFile->SeekRandom(resume);
        uint32 payload = 0; std::memcpy(&payload, bundle.data() + 4, 4);
        if (std::memcmp(bundle.data(), "ABUT", 4) || payload > locator[2] - 8 ||
            !wfabout::load(bundle.data() + 8, payload)) {
            std::fprintf(stderr, "ABOUT_CARD invalid payload\n");
        }
        break;
    }
    // Optional pre-rendered glyph catalog in RAM padding. The locator is not
    // part of actor/LVL structures.
    for(unsigned off=44;off+12<=ramSize+8&&off+12<=2048;off+=4){
        uint32 locator[3];std::memcpy(locator,memoryConfigurationBytes+off,12);
        if(locator[0]!=IFFTAG('D','L','O','G'))continue;
        if(_bitmapPresenter||locator[1]<2048||locator[1]%2048||locator[2]<8||locator[2]>16*1024*1024||locator[2]%2048||locator[1]>uint32(INT32_MAX-propertyRamStart)-locator[2]){
            std::fprintf(stderr,"BITMAP_TEXT invalid DLOG locator\n");std::abort();
        }
        _bitmapBundle=_memory->Allocate(locator[2] ASSERTIONS(COMMA __FILE__ COMMA __LINE__));
        const int32 resume=_levelFile->FilePos();_levelFile->SeekRandom(propertyRamStart+locator[1]);
        _levelFile->ReadBytes(_bitmapBundle,locator[2]);_levelFile->SeekRandom(resume);
        uint32 payload=0;std::memcpy(&payload,(char*)_bitmapBundle+4,4);
        if(std::memcmp(_bitmapBundle,"DLOG",4)||payload>locator[2]-8){std::fprintf(stderr,"BITMAP_TEXT invalid DLOG payload\n");std::abort();}
        _bitmapPresenter=new (*_memory) bitmaptext::Presenter;
        const char* error=NULL;
        if(!_bitmapPresenter->Load((char*)_bitmapBundle+8,payload,error)){std::fprintf(stderr,"BITMAP_TEXT load failed: %s\n",error);std::abort();}
    }


	int index;


	// loading screen

	DBSTREAM1( cflow << "Level::Level: setting up joysticks " << std::endl; )

#if defined(JOYSTICK_RECORDER)
	if (bJoyPlayback)
	{
		_joystickPlaybackInput = new (HALLmalloc) InputScript();
 		_hardwareInput1 = new (HALLmalloc) QInputDigital(_joystickPlaybackInput,HALLmalloc);
	}
	else
#endif	// JOYSTICK_RECORDER
		_hardwareInput1 = new (HALLmalloc) QInputDigital( new (HALLmalloc) InputJoystick(EJW_JOYSTICK1), HALLmalloc );

	assert( ValidPtr( _hardwareInput1 ) );

	_hardwareInput2 = new (HALLmalloc)QInputDigital( new (HALLmalloc)InputJoystick(EJW_JOYSTICK2), HALLmalloc );
	assert( ValidPtr( _hardwareInput2 ) );

	DBSTREAM1( cflow <<"Level::Level: loading level data" << std::endl; )
	assert(ValidPtr(_levelFile));

	_theLevelRooms = new (HALLmalloc) LevelRooms;
	assert(ValidPtr(_theLevelRooms));

   _roomCallbacks = new LevelRoomCallbacks(this);
   assert(ValidPtr(_roomCallbacks));

   _assetCallbackRoom = new AssetCallbackRoom(GetLevelRooms());
   assert(ValidPtr(_assetCallbackRoom));

	_theAssetManager = new (HALLmalloc) AssetManager( plmc->cbPerm, plmc->cbRoom, numActiveRoomSlots, roomPageWidth, roomPageHeight, videoMemory, *_levelFile, *_memory, *_assetCallbackRoom );
	ValidatePtr(_theAssetManager);
	LoadLevelData( );
	assert( ValidPtr( _levelData ) );
	printf("Level::Level: leveldata= %p, object count  = %ld\n",_levelData,_levelData->objectCount);
	DBSTREAM1( cprogress << "_levelData->versionNum = " << _levelData->versionNum << " and LEVEL_VERSION = " << LEVEL_VERSION << std::endl; )
	AssertMsg( _levelData->versionNum == LEVEL_VERSION, "Level version number doesn't match--probably need to rebuild level files" );

	assert( ValidPtr( (void*)( (char*)_levelData + ( _levelData->commonDataOffset )) ) );
	assert( _levelData->commonDataLength >= 0 );
   _commonBlock = new (HALLmalloc) CommonBlock((void*)( (char*)_levelData + ( _levelData->commonDataOffset )),_levelData->commonDataLength);
   _commonBlock->Validate();

   DBSTREAM1( cprogress << "theLevel = " << theLevel << ", commonBlock = " << *_commonBlock << std::endl; )

	DBSTREAM1( cprogress << "Level Loaded: Object Count: " << _levelData->objectCount <<
		", Path Count " << 	_levelData->pathCount <<
		", Channel Count: " << _levelData->channelCount <<
		", Room Count " << _levelData->roomCount <<
		", Common Data size " << _levelData->commonDataLength << std::endl; )

	initLevelOad();
	const void* editableCommon = (char*)_levelData + _levelData->commonDataOffset;
	const size_t editableCommonSize = size_t(_levelData->commonDataLength);
	if (!wfedit::editableIndices(editableCommon, editableCommonSize,
	                             LevelObjEditableObjectsOffset(_levelOad, _levelOadSize),
	                             size_t(_levelData->objectCount), _editableIndices) ||
	    !wfedit::editableLabels(editableCommon, editableCommonSize,
	                            LevelObjEditableObjectLabelsOffset(_levelOad, _levelOadSize),
	                            _editableIndices.size(), _editableLabels) ||
	    !wfedit::editableTypes(editableCommon, editableCommonSize,
	                           LevelObjEditableTypeDescriptorsOffset(_levelOad, _levelOadSize),
	                           _editableTypes) ||
	    (!_editableIndices.empty() && _editableTypes.empty())) {
		std::fprintf(stderr, "Invalid editable object data in level\n");
		std::abort();
	}
	int32* objArray = ( int32* )( (char* )_levelData + ( _levelData->objectsOffset ));
#if defined(WF_RUNTIME_EDIT_ALL)
	const bool editAll = wfprops::editAllEnabled();
	if (editAll) {
		_debugOads.reserve(size_t(_levelData->objectCount));
		std::vector<bool> listed(size_t(_levelData->objectCount), false);
		for (uint32_t actor : _editableIndices) listed[actor] = true;
		std::set<int> loadedTypes;
		for (int actor = 1; actor < _levelData->objectCount; ++actor) {
			const auto* data = reinterpret_cast<const _ObjectOnDisk*>((const char*)_levelData + objArray[actor]);
			const int type = data->type;
			if (type <= 0 || type >= Actor::MAX_OBJECT_TYPES) continue;
			if (!loadedTypes.count(type)) {
				std::string name = kOadObjectNames[type];
				std::transform(name.begin(), name.end(), name.begin(), [](unsigned char c) { return char(std::tolower(c)); });
				std::ifstream input("wfsource/source/oas/" + name + ".oad", std::ios::binary);
				if (!input) { std::fprintf(stderr, "edit-all: missing %s.oad\n", name.c_str()); continue; }
				std::vector<uint8_t> bytes((std::istreambuf_iterator<char>(input)), {});
				if (bytes.size() < 80 || (bytes.size() - 80) % 1491 || bytes.size() > 16 * 1024 * 1024) {
					std::fprintf(stderr, "edit-all: invalid %s.oad\n", name.c_str()); continue;
				}
				_debugOads.push_back(std::move(bytes));
				const auto& saved = _debugOads.back();
				wfedit::EditableType descriptor{type, 0, 0, saved.data(), saved.size()};
				auto existing = std::find_if(_editableTypes.begin(), _editableTypes.end(),
				                             [type](const wfedit::EditableType& v) { return v.type == type; });
				if (existing == _editableTypes.end()) _editableTypes.push_back(descriptor); else *existing = descriptor;
				loadedTypes.insert(type);
			}
			if (!listed[actor] && loadedTypes.count(type)) {
				const auto descriptor = std::find_if(_editableTypes.begin(), _editableTypes.end(),
				                                     [type](const wfedit::EditableType& v) { return v.type == type; });
				const char* display = reinterpret_cast<const char*>(descriptor->oad + 8);
				const void* end = std::memchr(display, 0, 68);
				const std::string title(display, end ? static_cast<const char*>(end) - display : 68);
				_editableIndices.push_back(uint32_t(actor));
				_editableLabels.push_back(title + " " + std::to_string(actor));
			}
		}
	}
#else
	const bool editAll = false;
#endif
	std::vector<bool> editableObject(size_t(_levelData->objectCount), false);
	for (uint32_t actor : _editableIndices) editableObject[actor] = true;
	_editableObjectData.resize(size_t(_levelData->objectCount));
	_editableCommonPages.resize(size_t(_levelData->objectCount));
	_editableCommonBlocks = new CommonBlock*[size_t(_levelData->objectCount)]();
	initModels();
	wfloading::progress(WFLoadingStage::LevelData, 1, 1);
	wfloading::progress(WFLoadingStage::PermanentAssets, 0, 1);
	_theAssetManager->LoadPermanents();
	wfloading::progress(WFLoadingStage::PermanentAssets, 1, 1);

	DBSTREAM1( cflow << "Level::Level: read in objects" << std::endl; )
	DBSTREAM1( cprogress << "Reading objects" << std::endl; )

	int32 numTempObjects = _levelOad ? _levelOad->NumberOfTemporaryObjects : 0;
	DBSTREAM3( cnull << "Number of temp objects = " << numTempObjects << std::endl; )
   RequireActorIndices(_levelData->objectCount, numTempObjects);
   _actors.SetMax(_levelData->objectCount + numTempObjects);
	// kts clear array
	for( int actIndex=0; actIndex<_levelData->objectCount + numTempObjects; ++actIndex )
		_actors[actIndex] = NULL;

	_templateObjects = new (HALLmalloc)( SObjectStartupData * [_levelData->objectCount] );            // array of template object pointers, in levelcon order
	assert( ValidPtr( _templateObjects ) );

	objArray[0] = 0;

	for ( index = 0; index < _levelData->objectCount; ++index )
		_templateObjects[index] = NULL;                                         // kts be sure to null all non-used entries
	_numTemplateObjects = _levelData->objectCount;

	// Find and collect all template objects
	const std::uint64_t actorTotal = _levelData->objectCount > 1
		? std::uint64_t(_levelData->objectCount - 1) : 1;
	wfloading::progress(WFLoadingStage::Actors, 0, actorTotal);
	for ( index = 1; index < _levelData->objectCount; ++index )
	{
		DBSTREAM2( cdebug << "New Actor: index " << index << ", Level data = " << ( void * )_levelData << ", objArray[" << index << "] = " << objArray[index] << std::endl; )
		_ObjectOnDisk * objdata = ( _ObjectOnDisk * )( (( char * )_levelData ) + objArray[index] );

		_Actor* _oadData = (_Actor*)( objdata + 1 );
		assert( ValidPtr( _oadData ) );

		if ( _oadData->TemplateObject )
		{
			// if object is templated and not constructed upon startup, add to list
			// of OAD's to hold onto to be used when objects of this type come into existence
			DBSTREAM2( cdebug << " object is templated " << std::endl; )
			SObjectStartupData* elem = new (HALLmalloc) ( SObjectStartupData );
			assert( ValidPtr( elem ) );
			ConstructStartupData( *elem, objdata, index );
			elem->idxActor = 0;			// Currently unassigned

			int objectDataSize = sizeof( _ObjectOnDisk ) + objdata->OADSize;
			assert( objectDataSize > 0 );
			elem->objectData = ( _ObjectOnDisk * ) new (HALLmalloc)( char[objectDataSize] );
			assert( ValidPtr( elem->objectData ) );
			memcpy( elem->objectData, objdata, objectDataSize );

         elem->levelOnDisk = &GetLevelData();
         //assert(ValidPtr(((char*)_levelData)  + _levelData->channelsOffset ));
         //elem->channelArray = (int32*) ((char*)_levelData)  + _levelData->channelsOffset );
         //assert(ValidPtr(elem->channelArray));

			_templateObjects[index] = elem;
		}
	}

#ifdef PHYSICS_ENGINE_JOLT
	// Make the physics world big enough for everything this level can have moving
	// at once. Any spawned actor may be a copy of any rigid template.
	{
		unsigned moving = 0, largestTemplate = 0;
		for ( index = 1; index < _levelData->objectCount; ++index )
		{
			_ObjectOnDisk* objdata = ( _ObjectOnDisk* )( (( char * )_levelData ) + objArray[index] );
			const _Actor* oad = (const _Actor*)( objdata + 1 );
			const _Movement* movement = (const _Movement*)_commonBlock->GetBlockPtr( oad->moveblocPageOffset );
			const unsigned parts = movement->Mobility == MOBILITY_RAGDOLL ? kJoltRagdollMaxParts
				: movement->Mobility == MOBILITY_RIGID_BOX || movement->Mobility == MOBILITY_RIGID_BALL ? 1 : 0;
			if ( oad->TemplateObject )
				largestTemplate = std::max( largestTemplate, parts );
			else
				moving += parts;
		}
		moving += largestTemplate * unsigned( numTempObjects );
		JoltSizeWorld( moving, unsigned( _levelData->objectCount + numTempObjects ) );
	}
#endif

	for ( index = 1; index < _levelData->objectCount; ++index )
	{
		DBSTREAM1( cflow <<"Level::Level: reading object #" << index << std::endl; )
		DBSTREAM2( cdebug << "New Actor: index " << index << ", Level data = " << ( void * )_levelData << ", objArray[" << index << "] = " << objArray[index] << std::endl; )
		_ObjectOnDisk * objdata = ( _ObjectOnDisk * )( (( char * )_levelData ) + objArray[index] );

		SObjectStartupData startupData;
		if (editableObject[size_t(index)]) {
			if (objdata->OADSize < 0) {
				std::fprintf(stderr, "Invalid OAD size for editable object %d\n", index);
				std::abort();
			}
			auto& copy = _editableObjectData[size_t(index)];
			auto& pages = _editableCommonPages[size_t(index)];
			auto& commonBlock = _editableCommonBlocks[size_t(index)];
			commonBlock = new CommonBlock(editableCommon, int(editableCommonSize));
			commonBlock->SetOverrides(&pages);
			copy.resize(sizeof(_ObjectOnDisk) + size_t(objdata->OADSize));
			std::memcpy(copy.data(), objdata, copy.size());
			objdata = reinterpret_cast<_ObjectOnDisk*>(copy.data());
			if (editAll && objdata->type == Actor::LevelObj_KIND) _levelOad = reinterpret_cast<_LevelObj*>(objdata + 1);
			auto type = std::find_if(_editableTypes.begin(), _editableTypes.end(),
			                         [objdata](const wfedit::EditableType& value) { return value.type == objdata->type; });
			if (type == _editableTypes.end() || objdata->type <= 0 || objdata->type >= Actor::MAX_OBJECT_TYPES) {
				std::fprintf(stderr, "Missing editable descriptors for actor %d\n", index);
				std::abort();
			}
			const size_t listIndex = size_t(std::find(_editableIndices.begin(), _editableIndices.end(), uint32_t(index)) - _editableIndices.begin());
			const wfedit::EditableType descriptor = *type;
			wfprops::Object model; std::string error;
			uint8_t* payload = copy.data() + sizeof(_ObjectOnDisk);
			const size_t payloadSize = copy.size() - sizeof(_ObjectOnDisk);
			const auto* common = static_cast<const uint8_t*>(editableCommon);
			if (!wfprops::buildOadObject(index, kOadObjectNames[objdata->type], _editableLabels[listIndex],
			                             descriptor.oad, descriptor.oadLength, descriptor.first,
			                             descriptor.payloadOffset, payload, payloadSize, common,
			                             editableCommonSize, model, error, editAll, editAll)) {
				std::fprintf(stderr, "Invalid editable actor %d: %s\n", index, error.c_str()); std::abort();
			}
			// Global-only holders have no authored About field. Add a display
			// row only when the level supplied artwork, without changing OAD data.
			if (model.schema == "LevelSettings" && wfabout::active().present()) {
				wfprops::Field sheet;
				sheet.kind = 5;
				sheet.label = "About";
				model.fields.push_back(sheet);
				wfprops::Field card;
				card.kind = 11;
				card.readonly = 1;
				card.label = "About";
				for (const auto& field : model.fields) card.id = std::max(card.id, field.id + 1);
				model.fields.push_back(card);
			}
			model.apply = [descriptor, payload, payloadSize, common, editableCommonSize, pagesPtr = &pages, editAll]
			    (const std::map<uint32_t, std::string>& values, std::string& reason) {
				return wfprops::applyOadObject(descriptor.oad, descriptor.oadLength, descriptor.first,
				                               descriptor.payloadOffset, payload, payloadSize,
				                               common, editableCommonSize, *pagesPtr, values, reason, editAll);
			};
			std::map<uint32_t, wfprops::Field> oadFields;
			for (const auto& field : model.fields) if (field.stored()) oadFields.emplace(field.id, field);
			model.read = [payload, payloadSize, common, editableCommonSize, pagesPtr = &pages, fields = std::move(oadFields)]
			    (uint32_t id, std::string& value) {
				auto field = fields.find(id);
				return field != fields.end() && wfprops::readOadField(field->second, payload, payloadSize,
				                                                       common, editableCommonSize, *pagesPtr, value);
			};
			model.changed = [this, index, applyStainedGlassLight, applyWatercolor](const std::vector<uint32_t>& changed) {
				if (_actors[index] && IsActor(_actors[index]))
					static_cast<Actor*>(_actors[index])->OnPropertiesChanged(changed.data(), changed.size());
				const auto* object = _runtimeProperties.object(index);
				if (object && object->schema == "LevelRenderSettings") applyStainedGlassLight(*object);
				if (object) applyWatercolor(*object);
				if (object && _camera) wfmetal::apply(*object, _camera->GetRenderCamera());
				if (auto* rows = _runtimeProperties.object(index)) wflighting::refreshLocks(*rows);
                if (object) _lightingControls.refresh(*object, changed);
                if (object) wfglobals::applyChanged(*object);   // the settings every level offers
			};
			if (objdata->type == Actor::RuntimeDiagnostics_KIND) {
				const std::map<std::string, std::string> memory = {
					{"memory_object_heap_bytes", std::to_string(plmc->cbObjectsDRam)},
					{"memory_permanent_asset_bytes", std::to_string(plmc->cbPerm)},
					{"memory_room_asset_bytes", std::to_string(plmc->cbRoom)},
					{"memory_active_room_slots", std::to_string(numActiveRoomSlots)},
					{"memory_doom_stick", std::to_string(plmc->doomStickFlag)},
					{"memory_bungee_camera", std::to_string(plmc->bungeeCamFlag)}};
				model = wfoptions::diagnosticsForm(index, _editableLabels[listIndex], memory);
			}
			for (const auto& rejected : wfprops::launchOverrides().applyObject(model))
				std::fprintf(stderr, "PROPERTIES launch-override rejected: %s\n", rejected.c_str());
			if (!_runtimeProperties.add(std::move(model), error)) {
				std::fprintf(stderr, "Could not register editable actor %d: %s\n", index, error.c_str()); std::abort();
			}
            const auto& registered = *_runtimeProperties.object(index);
            bool validLighting = true;
            switch (objdata->type) {
                case Actor::BeechSettings_KIND:
                    validLighting = _lightingControls.bind<_BeechSettings>(registered, error, wf_profile::enabled());
                    break;
                case Actor::FaerySettings_KIND:
                    validLighting = _lightingControls.bind<_FaerySettings>(registered, error);
                    break;
                case Actor::LevelRenderSettings_KIND:
                    validLighting = _lightingControls.bind<_LevelRenderSettings>(registered, error);
                    break;
            }
            if (!validLighting) {
                std::fprintf(stderr, "%s\n", error.c_str());
                std::abort();
            }
			if (wf_profile::enabled())
				std::fprintf(stderr, "editable-object: actor=%d type=%s label=%s\n",
				             index, kOadObjectNames[objdata->type], _editableLabels[listIndex].c_str());
		}
		ConstructStartupData( startupData, objdata, index );
		if (_editableCommonBlocks[size_t(index)])
			startupData.commonBlock = _editableCommonBlocks[size_t(index)];

		constructObject( startupData, index );
		// Keep JNI/UI posts bounded even for levels with thousands of actors.
		if (index == _levelData->objectCount - 1 ||
		    std::uint64_t(index) % std::max<std::uint64_t>(1, actorTotal / 50) == 0)
			wfloading::progress(WFLoadingStage::Actors, index, actorTotal);

		DBSTREAM2( cdebug << "Level::Level: Done" << std::endl; )
	}
	if (_levelData->objectCount <= 1)
		wfloading::progress(WFLoadingStage::Actors, 1, 1);
	for(const std::string& rejected:wfprops::launchOverrides().apply(_runtimeProperties))
		std::fprintf(stderr,"PROPERTIES launch-override rejected: %s\n",rejected.c_str());
	std::string renderSettingError;
	_renderCurrentRoomOnly = wfprops::currentRoomOnly(_runtimeProperties, renderSettingError);
	if (!renderSettingError.empty()) std::fprintf(stderr, "ROOM-RENDER setting invalid: %s; using all-active\n", renderSettingError.c_str());
	std::fprintf(stderr, "ROOM-RENDER scope=%s source=%s\n", _renderCurrentRoomOnly ? "current-only" : "all-active",
	             _runtimeProperties.schema("LevelRenderSettings") ? "actor" : "default");
	bool authoredFound=false, maximumFound=false;std::string viewError;wfview::Settings view;
	view.authoredAspect=wfprops::aspectSetting(_runtimeProperties,"Authored aspect",authoredFound,viewError);
	view.maximumAspect=wfprops::aspectSetting(_runtimeProperties,"Maximum aspect",maximumFound,viewError);
	if(!viewError.empty())std::fprintf(stderr,"VIEW setting invalid: %s\n",viewError.c_str());
	wfview::levelSettings()=view;const auto& overrides=wfview::argumentOverrides();
	wfview::source()=(overrides.authoredAspect>=0.0f||overrides.maximumAspect>=0.0f)?"argument":(authoredFound||maximumFound)?"level":"default";
	if(const auto* settings=_runtimeProperties.schema("LevelRenderSettings"))applyStainedGlassLight(*settings);
	if (_lightingControls.provider)
        _lightingControls.refresh(*_runtimeProperties.object(_lightingControls.provider));
    for (auto id : _runtimeProperties.editableObjects())
        if (auto* holder = _runtimeProperties.object(id)) {
            applyWatercolor(*holder);
            wflighting::refreshLocks(*holder);
            if (_camera) wfmetal::apply(*holder, _camera->GetRenderCamera());
            for (const auto& field : holder->fields)
                if (field.group == "Planar reflection" && field.key == "Reflection quality")
                    _hasPlanar = true;
        }
    _hasPaintControls = _runtimeProperties.schema("MidnightPaintersSettings") != nullptr;
    _hasHemisphereFill = _runtimeProperties.schema("MondriaanSettings") != nullptr;
    if (_hasPaintControls) {
        _paintedSky = RendererBackendGet().SupportsPaintedSky();
        _mailboxes.WriteMailbox(576, Scalar(_paintedSky ? 1 : 0, 0));
    }
    wfglobals::applyAtLoad(_runtimeProperties);   // Show framerate and the other global settings
	wfoptions::registerRuntimeOptions(_runtimeProperties);

	if ( !_camera )
		DBSTREAM1( cwarn << "Warning: No camera in level" << std::endl; )

	wfloading::progress(WFLoadingStage::Finalize, 0, 3);
	_theLevelRooms->InitRooms(_levelData->roomCount,_levelData,checkList, _actors, _roomCallbacks,GetMemory(),GetLevelOAD());
	_theActiveRooms = new (HALLmalloc) ActiveRooms(HALLmalloc,*_theAssetManager,*_theLevelRooms);
   assert(ValidPtr(_theActiveRooms));
	_theActiveRooms->Construct(_levelData->roomCount);
	wfloading::progress(WFLoadingStage::Finalize, 1, 3);
//	DBSTREAM1( cstats << "midi header = " << _levelOad->MidiMusicVabHeader << std::endl; )

	DBSTREAM1( cprogress << "Done loading level data" << std::endl; )
	if ( !mainCharacter() )
		DBSTREAM1( cwarn << "Warning: No player (main character) in level" << std::endl; )

	DBSTREAM1( cprogress << "Doing reset" << std::endl; )
	reset();

   // call reset on all actors after Level::reset() so that temp objects (tools, shadows)
   // are created AFTER reset() clears the temp-object slots and sets up the active rooms
   for(int roomIndex=0;roomIndex<_theLevelRooms->NumberOfRooms();++roomIndex)     // kts: there should be a Room iterator
   {
      const Room& room = _theLevelRooms->GetRoom( roomIndex );
      BaseObjectIteratorWrapper iter = room.ListIter(ROOM_OBJECT_LIST_UPDATE);

      while(!iter.Empty())
      {
         assert(IsActor(&(*iter)));
         Actor* actor = static_cast<Actor*>(&(*iter));
         actor->reset();
         ++iter;
      }
   }
	wfloading::progress(WFLoadingStage::Finalize, 2, 3);

	DBSTREAM1( cprogress << "common block stuff" << std::endl; )
	DBSTREAM1( cflow << "Level::level: common block stuff" << std::endl; )
	if ( _levelOad )
	{
		_LevelObj* pActorData = _levelOad;

		int commonDataOffset = pActorData->commonPageOffset;
		assert( (commonDataOffset & 3) == 0 );
		_Common* commonPage = (_Common*)_commonBlock->GetBlockPtr(commonDataOffset);
		assert( ValidPtr( commonPage ) );

		if ( commonPage->Script != -1 )
		{	// Run the script for the level object [if any] after all objects are constructed and only once
			const void* pScript = _commonBlock->GetBlockPtr(commonPage->Script);
         // commonPage->Script is the per-level startup script (not the
         // game-wide SHEL shell). Keep language=0 (Lua) — works on desktop;
         // on Android the ScriptRouter silently no-ops missing engines so
         // the level boots without it.
         EvalScript(pScript,0,0);
		}
	}

   _interpreter = ScriptInterpreterFactory(_mailboxesManager,*_memory);
   assert(ValidPtr(_interpreter));

	DBSTREAM1( cprogress << "Done Loading Level" << std::endl; )
	DBSTREAM1( casset << *_theAssetManager << std::endl; )
#if defined(__ANDROID__)
	const LMalloc& permMemory = static_cast<const LMalloc&>(
		_theAssetManager->GetAssetSlot(AssetManager::PERM_SLOT_INDEX).GetSlotMemory());
	const size_t permTotal = permMemory.BytesTotal();
	const size_t permFree = permMemory.BytesFree();
	__android_log_print(ANDROID_LOG_INFO, "wf_dream",
		"PERM_POOL used_bytes=%zu total_bytes=%zu free_bytes=%zu",
		permTotal - permFree, permTotal, permFree);
#endif
#ifdef PHYSICS_ENGINE_JOLT
	// All StatPlat static bodies are now registered. Build the broadphase tree
	// so CharacterVirtual queries can find them.
	JoltStartLevel();
#endif
	ReportLevelLoadStats(*_theLevelRooms);
	wfloading::progress(WFLoadingStage::Finalize, 3, 3);
}

//==============================================================================
// Level destructor: this shuts down a level

Level::~Level()
{
    if (_hasSceneLighting || _lightingControls.provider) RendererBackendGet().ReleaseLighting();
    wfpalette::active().reset();
    if(_bitmapPresenter){_bitmapPresenter->~Presenter();_memory->Free(_bitmapPresenter);_bitmapPresenter=NULL;}
    if(_bitmapBundle){_memory->Free(_bitmapBundle);_bitmapBundle=NULL;}

    if(wfprops::host().registry()==&_runtimeProperties){wfprops::host().bind(nullptr);wfprops::host().world={};
        wfprops::host().consumer("LevelRenderSettings",{});wfprops::host().consumer("RuntimeDiagnostics",{});}
    if(wfprops::activeRegistry()==&_runtimeProperties)wfprops::activeRegistry()=nullptr;
	// HALLmalloc is a stack/bump allocator — Free must happen in strict
	// reverse-allocation order or lmalloc.cc:308 asserts. The construction
	// order in Level::Level (and its callees) is, on HALLmalloc:
	//
	//   1. _hardwareInput1, _hardwareInput2                  (level.cc:451–459)
	//   2. _theLevelRooms (outer LevelRooms object)          (level.cc:465)
	//   3. _theAssetManager                                  (level.cc:474)
	//   4. _levelOnDiskMemory                                (LoadLevelData,
	//                                                         level.cc:1334,
	//                                                         called from :476)
	//   5. _commonBlock                                      (level.cc:484)
	//   6. _templateObjects array                            (level.cc:510)
	//   7. per-template-object SObjectStartupData + objectData
	//      (loop, level.cc:533, 540; for each templated actor)
	//   8. _roomSlotMap, _rooms                              (InitRooms,
	//                                                         rooms.cc:69, 77,
	//                                                         called from :570)
	//   9. _theActiveRooms                                   (level.cc:571)
	//
	// So Free order must be 9 → 1 (with the per-actor loop iterating in
	// reverse). Also note: ~LevelRooms() frees both rooms.cc:69 and :77
	// (#8 above), so we must call ~LevelRooms's body BEFORE freeing #6 and
	// #7, but defer the outer Free of _theLevelRooms itself (the #2 alloc)
	// until just before #1 — that means splitting MEMORY_DELETE into the
	// destructor call and the matching Free.
#if defined( DESIGNER_CHEATS ) && defined( WRITER )
	saveTextureBuffer( "textures.tga" );
#endif

#if defined(JOYSTICK_RECORDER)
	MEMORY_DELETE(HALLmalloc, _joystickOutputFile, std::ofstream );
#endif

	// #9 — _theActiveRooms (last HAL allocation, first Free).
	ValidatePtr(_theActiveRooms);
	MEMORY_DELETE(HALLmalloc,_theActiveRooms,ActiveRooms);

	// #8 — ~LevelRooms()'s body frees _rooms then _roomSlotMap. Call it
	// manually so the outer LevelRooms object (#2) can stay live until
	// after #6, #7 and #5 are freed.
	ValidatePtr(_theLevelRooms);
	_theLevelRooms->~LevelRooms();

	// #7 — per-template-object data, iterated in REVERSE alloc order. The
	// alloc loop ran index = 1 … _levelData->objectCount-1 and allocated
	// SObjectStartupData (#7a) before objectData (#7b) within each index,
	// so within an index Free objectData first (most recent) then
	// SObjectStartupData.
	DBSTREAM1( cprogress << "~Level:: deleting template objects" << std::endl; )
	for ( int idxActor = _numTemplateObjects - 1; idxActor >= 0; --idxActor )
	{
		if ( _templateObjects[idxActor] != 0 )
		{
			HALLmalloc.Free(_templateObjects[idxActor]->objectData);
			HALLmalloc.Free(_templateObjects[idxActor]);
		}
	}

	// #6 — _templateObjects array itself.
	assert( ValidPtr( _templateObjects ) );
	HALLmalloc.Free(_templateObjects, sizeof(SObjectStartupData*) * _levelData->objectCount);

	// Actors are allocated from the per-level _memory pool (DMalloc child),
	// not HALLmalloc, so their teardown is HAL-neutral. Doing it here
	// (after #6, before #5) preserves the historical order — actor dtors
	// expect the active/level rooms internals to have been torn down first
	// and the per-template HAL data to be gone. It does NOT touch HALLmalloc.
	DBSTREAM1( cprogress << "~Level:: deleting actors" << std::endl; )
	for ( int actorIndex = 0; actorIndex < _actors.Size(); ++actorIndex )
	{
		if ( _actors[actorIndex] != NULL )
		{
			DBSTREAM4( cprogress << "  Deleting actor of type " << _actors[actorIndex]->kind() << std::endl; )
			MEMORY_DELETE((*_memory),_actors[actorIndex],Actor);
		}
	}
	for (int index = 0; index < _levelData->objectCount; ++index) delete _editableCommonBlocks[index];
	delete[] _editableCommonBlocks;
	_editableCommonBlocks = nullptr;

	// Shut down the scripting VMs while their mailboxes and script data are
	// still alive, before releasing the per-level allocator that owns them.
	MEMORY_DELETE((*_memory), _interpreter, ScriptInterpreter);

	// #5 — _actors._items was allocated from HALLmalloc at level.cc:505,
	// BETWEEN _commonBlock (alloc'd before) and _templateObjects array
	// (alloc'd after). Free it here so HALLmalloc stays LIFO-disciplined.
	// The dangling _actors[i] pointers were just MEMORY_DELETEd above, but
	// Clear() only calls Free on the _items array storage (BaseObject* has
	// no destructor), so the dangling pointers are not dereferenced.
	// The implicit ~Array() at end of ~Level becomes a no-op (Clear() nulls
	// _items).
	_actors.Clear();

	DBSTREAM1( cprogress << "~Level:: deleting mailboxes" << std::endl; )
	//assert( ValidPtr( _scratchMailboxes ) );

   // kts kludge since _actors doesn't get destructed yet, but it allocated its memory at this stage in the constructor
   // so this just resets the LMalloc pointer
   // HALLmalloc.Free(((char*)(_scratchMailboxes)+sizeof(Scalar)*(_numScratchMailboxes+EMAILBOX_SCRATCH_SYSTEM_MAX-EMAILBOX_SCRATCH_SYSTEM_START)));
	//HALLmalloc.Free(_scratchMailboxes,sizeof(Scalar)*(_numScratchMailboxes+EMAILBOX_SCRATCH_SYSTEM_MAX-EMAILBOX_SCRATCH_SYSTEM_START));

	// #5 — _commonBlock.
	MEMORY_DELETE(HALLmalloc,_commonBlock,CommonBlock);

	// #4 — _levelOnDiskMemory (allocated inside LoadLevelData, BEFORE
	// _commonBlock — see line 1334 invoked from line 476).
	DBSTREAM1( cprogress << "~Level:: deleting leveldata" << std::endl; )
	HALLmalloc.Free(_levelOnDiskMemory);

	// #3 — _theAssetManager.
	MEMORY_DELETE(HALLmalloc,_theAssetManager,AssetManager);

	// #2 — _theLevelRooms outer object. Dtor body already ran above; just
	// Free the storage now that everything allocated after it has been
	// freed.
	HALLmalloc.Free(_theLevelRooms);

	// #1 — _hardwareInput2 then _hardwareInput1 (alloc'd in that order at
	// level.cc:455/459, so reverse-Free).
	MEMORY_DELETE(HALLmalloc,_hardwareInput2,QInputDigital);
	MEMORY_DELETE(HALLmalloc,_hardwareInput1,QInputDigital);

	// Member-init-time HAL allocs (these happen BEFORE the body):
	//   K+3: _scratchMailboxes._localMailboxes._items   (Level member init)
	//   K+4: _mailboxes._localMailboxes._items          (Level member init)
	//   K+5/6: _memory's DMalloc outer + inner          (body, line 436)
	// must be Freed in reverse: _memory's DMalloc first (most recent), then
	// _mailboxes, then _scratchMailboxes. Implicit member-dtor order is wrong
	// (reverse declaration: _mailboxes first, then _scratchMailboxes, then
	// _memory) — that frees _items before DMalloc, violating LIFO. So
	// explicitly tear down _memory here while the body still has control.
	// ~PointerContainer<Memory> is NULL-guarded so the implicit dtor that
	// fires after this body returns is a no-op. Then _mailboxes' implicit
	// ~Array frees its _items (LIFO-correct now), then _scratchMailboxes'
	// implicit ~Array frees its _items.
	_memory.Delete();
#if defined(JOYSTICK_RECORDER)
	if (bJoyPlayback)
		MEMORY_DELETE(HALLmalloc,_joystickPlaybackInput,InputScript);
#endif

   delete _roomCallbacks;
   delete _assetCallbackRoom;

	theLevel = NULL;
	DBSTREAM1( cprogress << "~Level:: finished" << std::endl; )
}

//==============================================================================
// This routine loops through all of the actors and runs their update code

class ActorStartFrame
{
public:
	inline void operator() (BaseObject& bo)
	{
      assert(IsActor(&bo));
      Actor* actor = static_cast<Actor*>(&bo);
		actor->StartFrame();
	}
};

//==============================================================================
// this updates all of the actors in a level, this should run once per frame
// this is where most of the work of the game loop is done

void
Level::update(Scalar deltaTime)
{
    wf_profile::begin_frame();
    wf_profile::count(0,_levelData->objectCount-1);
    wf_profile::Scope updateProfile(wf_profile::Update);
	Validate();
	DBSTREAM2( cflow <<"Level::update:" << std::endl; )

	DBSTREAM2( cflow <<"Level::update: reading clock" << std::endl; )
	// Fake clock updates, make game think the frame rate is a fixed value

//	deltaTime = _MAX( deltaTime, SCALAR_CONSTANT(0.1) );
	if ( deltaTime > kMaxSimDeltaSeconds )  // never drop logical frame rate below 10 hz
		deltaTime = kMaxSimDeltaSeconds;

#pragma message( __FILE__ ": replace with bool( FakeFrameRate ):: need bool() operator in Scalar" )
	Scalar newtime = levelClock() + ( FakeFrameRate.AsBool() ? FakeFrameRate : deltaTime );

#if 0	//kts crude frame rate printing
	static int counter=0;
	if(!(counter % 100))
		std::cout << "delta time = " << (Scalar::one / deltaTime).WholePart() << std::endl;
	++counter;
#endif

#if defined(JOYSTICK_RECORDER)
// If we're playing back a joystick file, use its values to drive the clock and input
 if ( bJoyPlayback && joystickInputFile->good())
 {
 	int32 theButtons;
 	char joystickBuffer[80];
 	ASSERTIONS( Vector3 cthugPos = mainCharacter()->GetPhysicalAttributes().Position(); )
 	joystickInputFile->getline(joystickBuffer, 79, '\n');
   if(joystickInputFile->eof())
   {
      DBSTREAM1( cerror << "---ran out of joystick input---" << std::endl; )
      sys_exit(1);
   }
#if defined(SCALAR_TYPE_FIXED)
 	int32 xPos, yPos, zPos;
 	int numScanned = sscanf(joystickBuffer, "%lx %lx %lx %lx %lx", (int32*)&newtime, &theButtons, &xPos, &yPos, &zPos);
   AssertMsg(numScanned == 5, "problem scanning joystick input file, line = " << joystickBuffer);
 	AssertMsg( cthugPos.X().AsLong() == xPos, "Something changed since this joystick file was recorded!, cthugPos.X = " << std::hex << cthugPos.X().AsLong() << ", stored X=" << std::hex << xPos );
 	AssertMsg( cthugPos.Y().AsLong() == yPos, "Something changed since this joystick file was recorded!, cthugPos.Y = " << std::hex << cthugPos.Y().AsLong() << ", stored Y=" << std::hex << yPos );
 	AssertMsg( cthugPos.Z().AsLong() == zPos, "Something changed since this joystick file was recorded!, cthugPos.Z = " << std::hex << cthugPos.Z().AsLong() << ", stored Z=" << std::hex << zPos );
 	_joystickPlaybackInput->setButtons(theButtons);
#elif defined(SCALAR_TYPE_FLOAT) || defined(SCALAR_TYPE_DOUBLE)
   FLOAT_TYPE temptime;
 	FLOAT_TYPE xPos, yPos, zPos;
#if defined(SCALAR_TYPE_DOUBLE)
 	int numScanned = sscanf(joystickBuffer, "%lf %lx %lf %lf %lf", &temptime, &theButtons, &xPos, &yPos, &zPos);
#else
 	int numScanned = sscanf(joystickBuffer, "%f %lx %f %f %f", &temptime, &theButtons, &xPos, &yPos, &zPos);
#endif
   newtime = Scalar(temptime);
   AssertMsg(numScanned == 5, "problem scanning joystick input file, line = " << joystickBuffer);
 	AssertMsg( cthugPos.X() == xPos, "Something changed since this joystick file was recorded!, cthugPos.X = " << cthugPos.X() << ", stored X=" << xPos );
 	AssertMsg( cthugPos.Y() == yPos, "Something changed since this joystick file was recorded!, cthugPos.Y = " << cthugPos.Y() << ", stored Y=" << yPos );
 	AssertMsg( cthugPos.Z() == zPos, "Something changed since this joystick file was recorded!, cthugPos.Z = " << cthugPos.Z() << ", stored Z=" << zPos );
 	_joystickPlaybackInput->setButtons(theButtons);

#else
#error SCALAR TYPE not defined
#endif

 }
#endif

	DBSTREAM2( cflow <<"Level::update: done reading clock" << std::endl; )

	// If _nWallClock is zero, this is the first frame of the game, and we must do some tap dancing to
	// deal the the discontinuity in _deltaClock values.
	levelClock.Tick( newtime );

	// The date and time of day, sampled once so the five WALL_* mailboxes always agree.
	{
		const wf::WallTime wall = wf::TheWallClock().sample();
		_wallDay = wall.day;
		_wallUtcOffset = wall.utcOffsetMinutes;
		_wallHour = wall.hour;
		_wallMinute = wall.minute;
		_wallSecond = wall.second;
	}

	DBSTREAM2( cflow << "_nWallClock = " << levelClock() << std::endl; )

	DBSTREAM2( cflow << "reading joysticks" << std::endl; )
	if(_hardwareInput1)							// update all hardware input readers
		_hardwareInput1->update();
	if(_hardwareInput2)
		_hardwareInput2->update();
	if(_hardwareInput3)
		_hardwareInput3->update();
	if(_hardwareInput4)
		_hardwareInput4->update();
	wfdiag::Route("game", "hardware-sampled-at-level-update");

#if defined(JOYSTICK_RECORDER)
	DBSTREAM2( cflow << "dumping joystick recorder data" << std::endl; )
	// dump timestamps and joystick bits to the log file
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');


// kts clearly we need serialization functions, then these sorts of ifdefs can go away
#if defined(SCALAR_TYPE_FIXED)
	*_joystickOutputFile << std::hex << levelClock().AsLong() << " ";
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');
	*_joystickOutputFile << (long)(_hardwareInput1->arePressed()) << " ";
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');
	*_joystickOutputFile << mainCharacter()->GetPhysicalAttributes().Position().X().AsLong() << " ";
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');
	*_joystickOutputFile << mainCharacter()->GetPhysicalAttributes().Position().Y().AsLong() << " ";
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');
	*_joystickOutputFile << mainCharacter()->GetPhysicalAttributes().Position().Z().AsLong() << std::endl;
#elif defined(SCALAR_TYPE_FLOAT) || defined(SCALAR_TYPE_DOUBLE)
	*_joystickOutputFile << levelClock() << " ";
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');
	*_joystickOutputFile << (long)(_hardwareInput1->arePressed()) << " ";
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');
	*_joystickOutputFile << mainCharacter()->GetPhysicalAttributes().Position().X()<< " ";
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');
	*_joystickOutputFile << mainCharacter()->GetPhysicalAttributes().Position().Y()<< " ";
	_joystickOutputFile->width(8);
	_joystickOutputFile->fill('0');
	*_joystickOutputFile << mainCharacter()->GetPhysicalAttributes().Position().Z()<< std::endl;
#else
#error SCALAR TYPE not defined
#endif

#endif


#if DO_DEBUGGING_INFO
	// If WALL_CLOCK_BREAKPOINT_VALUE is set using the debugger, break here
	// when that time value is reached.
	if ( (WALL_CLOCK_BREAKPOINT_VALUE != Scalar::zero) && (WALL_CLOCK_BREAKPOINT_VALUE <= levelClock()) )
	{
		breakpoint();
		WALL_CLOCK_BREAKPOINT_VALUE = Scalar::zero;	// don't trigger again next frame
	}
#endif
	updateMainCharacter();

	// make sure any pending room request gets fulfilled
	assert( ValidPtr( _theActiveRooms ) );
	_theActiveRooms->WaitRoomLoad( false );
	finishPositionWrites();
	finishWatchTeleport();

	DBSTREAM2( cflow << "Level::update: updating current room selection" << std::endl; )
	if ( _camera && _camera->GetWatchObject() )
		_theActiveRooms->UpdateRoom(_camera->GetWatchObject());

	DBSTREAM1( ccollision << std::endl << "*** FRAME BOUNDARY ***	Wall clock = " << levelClock() << std::dec << std::endl << std::endl; )

	DBSTREAM2( cflow << "Level::StartFrame:" << std::endl; )
	Validate();
	{ wf_profile::Scope actorsProfile(wf_profile::Actors);
	for_each(GetActiveRooms().GetObjectIter(ROOM_OBJECT_LIST_UPDATE),ActorStartFrame());
	DBSTREAM2( cflow << "Level::StartFrame: done" << std::endl; )

	Validate();
#ifdef PHYSICS_ENGINE_JOLT
	// Advance the Jolt simulation before WF movement prediction so that Jolt
	// gravity and collision response are folded into the starting pose each frame.
	{ wf_profile::Scope physicsProfile(wf_profile::Physics);
	JoltWorldStep(LevelClock().Delta().AsFloat(), !FakeFrameRate.AsBool()); }
#endif
    PredictPosition(GetActiveRooms().GetObjectIter(ROOM_OBJECT_LIST_UPDATE), LevelClock());
	DBSTREAM2( cflow << "Level::update: detecting collisions" << std::endl; )
	Validate();
	ValidatePtr(_theActiveRooms);
 	_theActiveRooms->DetectCollision(levelClock);
	Validate();
	DBSTREAM3 (cflow << "Level::UpdateActors:" << std::endl; )
    UpdatePhysics(GetActiveRooms().GetObjectIter(ROOM_OBJECT_LIST_UPDATE), LevelClock());
    }

	DBSTREAM2( cflow << "Level::update: room contents" << std::endl; )
	Validate();
	finishPositionWrites();
	finishWatchTeleport();
	updateRoomContents();
	// FIX - manually update director until we get priorities working in updates
	// right now it is not a renderAndUpdate object
	if ( _director )
	{
		DBSTREAM2( cflow << "Level::update: update director" << std::endl; )
		wf_profile::Scope directorProfile(wf_profile::Director);
		_director->predictPosition(LevelClock());
		_director->update();
	}
	finishPositionWrites();
	finishWatchTeleport();

	DBSTREAM2( cflow << "Level::update: remove pending objects" << std::endl; )
	// execute pending deletetions
	removePendingObjects();

	DBSTREAM2( cflow << "Level::update: update sound" << std::endl; )
	updateSound();

	DBSTREAM2( cflow << "Level::update: done" << std::endl; )
	Validate();
}

//==============================================================================

void
Level::updateSound()
{
	if (!gSoundDevice || !_camera) return;

	const Vector3& pos = _camera->cameraPos.position;
	const Vector3& fwd = _camera->cameraPos.direction;
	const Vector3& up  = _camera->cameraPos.up;

	gSoundDevice->tick(
		pos.X().AsFloat(), pos.Y().AsFloat(), pos.Z().AsFloat(),
		fwd.X().AsFloat(), fwd.Y().AsFloat(), fwd.Z().AsFloat(),
		up.X().AsFloat(),  up.Y().AsFloat(),  up.Z().AsFloat()
	);
}

//==============================================================================
// check for objects which have moved out of the rooms they are in
// if so, move to the new containing room
// PERF - only check for objects which moved

// kts put in Room class

void
Level::updateRoomContents()
{
	DBSTREAM2( cflow << "Level::updateRoomContents:" << std::endl; )
	Validate();
	ValidatePtr(_theActiveRooms);
	ActiveRoomsIter roomIter(_theActiveRooms->GetMutableIter());

	while(!roomIter.Empty())
	{
		(*roomIter).UpdateRoomContents(ROOM_OBJECT_LIST_UPDATE,GetMutableLevelRooms());
		++roomIter;
	}

	Validate();
	DBSTREAM2(cflow << "Level::updateRoomContents: done" << std::endl; )
}

//==============================================================================
// this removes ( but does not necessarily delete ) all of the objects which
// flagged themselves for removal this frame
// ( this should go away - KTS )

void
Level::removePendingObjects()
{
	Validate();
	for ( int toBeRemObjIndex = 0; toBeRemObjIndex < _numToBeRemovedObjects; ++toBeRemObjIndex )
	{
		int32 idxActor = _toBeRemovedObjects[toBeRemObjIndex];
		AssertMsg( idxActor > 0, "Tried to remove pending object #" << idxActor << std::endl );
		DBSTREAM2( clevel << " Removing actor #" << idxActor << " from _toBeRemovedObjects[" << toBeRemObjIndex << "]" << std::endl; )

      BaseObject* bo = GetObject(idxActor);
      assert(ValidPtr(bo));
      assert(IsActor(bo));
      Actor* actor = static_cast<Actor*>(bo);
		actor->spawnPoof();
		DBSTREAM2( clevel << " removeactor " << idxActor << " from room" << std::endl; )
		ValidatePtr(_theLevelRooms);
		_theLevelRooms->RemoveObjectFromRoom( idxActor );

//		bool isTemp = idxActor >= _numActors;
//		DBSTREAM2( clevel << " delete if temp" << std::endl; )

		// delete the Actor
		DBSTREAM2( clevel << " deleting " << actor << std::endl; )
		MEMORY_DELETE( *_memory, actor, Actor );
		//DELETE_CLASS( actor );

		// remove from _actors[] array
		assert( idxActor > 0 );
		assert( ValidPtr( _actors[ idxActor ] ) );
		_actors[ idxActor ] = NULL;
        _runtimeProperties.remove(idxActor);

		// remove from remove list
		DBSTREAM2( clevel << " nulling entry " << actor << std::endl; )
		_toBeRemovedObjects[toBeRemObjIndex] = 0;
	}
	_numToBeRemovedObjects = 0;
	Validate();
}

//==============================================================================

#if defined(USE_TEST_CAMERA)

#pragma message ("KTS: test code: remove this function")
static void
AdjustCameraParameters(Vector3& position,Euler& rotation)
{
	u_long	padd = PadRead(1);

	padd >>= 16;
	if (padd & PADRup)
		rotation.SetA(rotation.GetA() + Angle(Angle::Degree(SCALAR_CONSTANT(1))));
	if (padd & PADRdown)
		rotation.SetA(rotation.GetA() - Angle(Angle::Degree(SCALAR_CONSTANT(1))));
	if (padd & PADRleft)
		rotation.SetB(rotation.GetB() - Angle(Angle::Degree(SCALAR_CONSTANT(1))));
	if (padd & PADRright)
		rotation.SetB(rotation.GetB() + Angle(Angle::Degree(SCALAR_CONSTANT(1))));
	if (padd & PADR1)
		rotation.SetC(rotation.GetC() - Angle(Angle::Degree(SCALAR_CONSTANT(1))));
	if (padd & PADR2)
		rotation.SetC(rotation.GetC() + Angle(Angle::Degree(SCALAR_CONSTANT(1))));

	if (padd & PADLup)
		position.SetY(position.Y() + SCALAR_CONSTANT(0.5));
	if (padd & PADLdown)
		position.SetY(position.Y() - SCALAR_CONSTANT(0.5));
	if (padd & PADLleft)
		position.SetX(position.X() - SCALAR_CONSTANT(0.5));
	if (padd & PADLright)
		position.SetX(position.X() + SCALAR_CONSTANT(0.5));

	if (padd & PADL1)
		position.SetZ(position.Z() - SCALAR_CONSTANT(0.5));
	if (padd & PADL2)
		position.SetZ(position.Z() + SCALAR_CONSTANT(0.5));

	cscreen << "camera position:" << std::endl << position << std::endl;
	cscreen << "camera rotation:" << std::endl << rotation << std::endl;
}
#endif

//==============================================================================
// this routine loops through all of the actors, adding them to brender's render
// list for this frame, and then tells brender to render it

// Settings are read on load and on edits. Any settings holder may include
// scenelighting.inc. A point or an emitter works with no settings actor.
void Level::BeginSceneLighting()
{
    RBLighting fx = _lightingControls.defaults;
    const auto meshes = wfglobals::meshSettings();
    fx.skipUnreachable = meshes.skipUnreachable;
    fx.interpolateOnly = meshes.interpolateOnly;
    fx.filterFixtures = meshes.filterFixtures;
    auto& pacing = wf_profile::pacing();
    if (pacing.active && meshes.compareLightVisibility) {
        fx.skipUnreachable = (_mailboxes.ReadMailbox(EMAILBOX_WALL_SECOND).WholePart() / 15) % 2;
        pacing.lights.mode = int(fx.skipUnreachable);
    }
    fx.power *= _sceneEmission;
    fx.phase = _mailboxes.ReadMailbox(EMAILBOX_WALL_SECOND).AsFloat()*3.14159265f;
    auto actorAt = [this](int id) -> Actor* {
        if (id <= 0 || id >= GetMaxObjectIndex()) return nullptr;
        auto* p = _actors[id];
        return p && IsActor(p) ? static_cast<Actor*>(p) : nullptr;
    };
    bool primary = false;
    for (int id : _pointLights) {
        auto* actor = actorAt(id);
        if (!actor || actor->kind()!=Actor::Light_KIND) continue;
        auto* source = static_cast<Light*>(actor);
        if (source->Type()!=POINT_LIGHT) continue;
        const auto& spec = source->Settings();
        const bool main = spec.Primarylight || spec.Lightblocker > 0;
        const float effectivePower = source->EffectivePower();
        if (!main && effectivePower <= 0) continue;
        if ((main && primary) || (!main && fx.fixtureCount >= 8)) {
            if (!_reportedLightOverflow)
                std::fprintf(stderr,"Lighting capacity exceeded at actor %d (one primary and eight fixtures)\n",id);
            _reportedLightOverflow = true;
            continue;
        }
        Vector3 pos = source->currentPos();
        if (spec.Lightparent > 0) {
            auto* parent = actorAt(spec.Lightparent);
            if (!parent) continue;
            pos = Vector3(spec.GetlightX(),spec.GetlightY(),spec.GetlightZ()) *
                  parent->GetPhysicalAttributes().Matrix();
        }
        float* lamp = main ? fx.light : fx.fixtures[fx.fixtureCount];
        float* tint = main ? fx.localTint : fx.fixtureTint[fx.fixtureCount];
        for (int j=0;j<3;++j) lamp[j]=pos[j].AsFloat();
        lamp[3]=effectivePower;
        tint[0]=source->Tint().Red()/255.f;
        tint[1]=source->Tint().Green()/255.f;
        tint[2]=source->Tint().Blue()/255.f;
        tint[3]=std::max(.0001f,source->range*source->range);
        if (!main) { ++fx.fixtureCount; continue; }
        primary = true;
        if (source->shadow && spec.Lightblocker > 0) {
            if (auto* box = actorAt(spec.Lightblocker)) {
                const auto& physical=box->GetPhysicalAttributes();
                for (int j=0;j<3;++j) {
                    fx.blockerMin[j]=physical.Min()[j].AsFloat();
                    fx.blockerMax[j]=physical.Max()[j].AsFloat();
                }
                fx.shadow=true;
            }
        }
    }
    RendererBackendGet().BeginLighting(fx);
}

void
Level::RenderScene()
{
    // Restore texture levels before any renderer batches can bind the page.
    _theAssetManager->RestoreMipLevels();
    // Reset to authored strengths when the next level has no live controls.
    RendererBackendGet().SetHemisphereFill(_hasHemisphereFill ? _mailboxes.ReadMailbox(579).AsFloat() : 0.f);
    RendererBackendGet().SetSurfaceRelief(_hasPaintControls ? _mailboxes.ReadMailbox(578).AsFloat() : 1.f);
    wf_profile::beginRender();
    // Select this view before choosing targets. RenderBegin supplies the
    // final eye transform after camera placement, before geometry submission.
    RendererBackendGet().SetStyleShading(_camera->GetRenderCamera().StyleShading());
    const bool lighting = HasSceneLighting();
    if (lighting) {
        wf_profile::RenderScope lighting(wf_profile::Part::Lighting);
        BeginSceneLighting();
    }
    // A disabled or failed offscreen pass must clear before drawing the scene.
    auto& window = wf_profile::pacing().window;
    if (window.pending && !window.claimed) window.clear();
    if(_bitmapPresenter)_bitmapPresenter->BeginLabels();
	DBSTREAM1( cdebug << "Level::RenderScene" << std::endl; )
	Validate();
	_theActiveRooms->Validate();

	_viewPort.Validate();
	_viewPort.Clear();
	_theActiveRooms->Validate();
	_viewPort.Validate();

#if defined(USE_TEST_CAMERA)
	cscreen << "--- using test camera ---" << std::endl;
	static RenderCamera testCamera(_viewPort);
	static Vector3 cameraPosition(SCALAR_CONSTANT(-7.5),SCALAR_CONSTANT(20),SCALAR_CONSTANT(0.5));
	static Euler cameraRotation(Angle::Degree(SCALAR_CONSTANT(270)),Angle::Degree(SCALAR_CONSTANT(180)),0);

	// animate positions
	AdjustCameraParameters(cameraPosition,cameraRotation);

	Matrix34 camRot(Euler::zero-cameraRotation,Vector3::zero);
	Matrix34 camPos(Vector3::zero-cameraPosition);

	Matrix34 camMat = camPos * camRot;
	testCamera.SetPosition(camMat);
#endif

	_theActiveRooms->Validate();
	ActiveRoomsIterConst roomIter(_theActiveRooms->GetIter());
	const Room* currentRenderRoom = _theActiveRooms->GetActiveRoom(0);
	const bool firstFrame = wfloading::state().active && wfloading::state().ready;
	std::uint64_t renderTotal = 0, renderDone = 0;
	if (firstFrame) {
		ActiveRoomsIterConst countRooms(_theActiveRooms->GetIter());
		while (!countRooms.Empty()) {
			if (!_renderCurrentRoomOnly || &(*countRooms) == currentRenderRoom) {
				BaseObjectIteratorWrapper actors = (*countRooms).ListIter(ROOM_OBJECT_LIST_RENDER);
				while (!actors.Empty()) { ++renderTotal; ++actors; }
			}
			++countRooms;
		}
	}
	bool mattesDrawn = false;
	while(!roomIter.Empty())
	{
		if (_renderCurrentRoomOnly && &(*roomIter) != currentRenderRoom) {
			++roomIter;
			continue;
		}
		DBSTREAM3( cdebug << "----- room " << *roomIter << " -----" << std::endl; )
				// in case there are none in this room
		_camera->GetRenderCamera().SetAmbientColor( Color::black );
		_camera->GetRenderCamera().SetDirectionalLight(0,Vector3::unitX,Color48(PS_SCALAR_CONSTANT12(  0),PS_SCALAR_CONSTANT12(  0),PS_SCALAR_CONSTANT12(  0)));
		_camera->GetRenderCamera().SetDirectionalLight(1,Vector3::unitX,Color48(PS_SCALAR_CONSTANT12(  0),PS_SCALAR_CONSTANT12(  0),PS_SCALAR_CONSTANT12(  0)));
		_camera->GetRenderCamera().SetDirectionalLight(2,Vector3::unitX,Color48(PS_SCALAR_CONSTANT12(  0),PS_SCALAR_CONSTANT12(  0),PS_SCALAR_CONSTANT12(  0)));
//		_camera->GetRenderCamera().SetFog(Color(0,0,0),SCALAR_CONSTANT(10),SCALAR_CONSTANT(30));

		Validate();
		const Room * cur_room = &(*roomIter);
		ValidatePtr( cur_room );
		cur_room->Validate();

		// kts set up lights for this room
      BaseObjectIteratorWrapper lightIter = cur_room->ListIter(ROOM_OBJECT_LIST_LIGHT);

		int directionalLightIndex = 0;
		int ambientLightIndex = 0;
		const Light* lampActors[RB_MAX_LIGHTS];
		int lampSlots[RB_MAX_LIGHTS], lampCount = 0;
		RBLamps lamps;
		auto parentOf = [this](const Light& light) -> const Actor* {
			const int id = light.Settings().Lightparent;
			return id > 0 && id < GetMaxObjectIndex() ? static_cast<const Actor*>(_actors[id]) : nullptr;
		};
		while(!lightIter.Empty())
		{
         BaseObject& bo = *lightIter;
			assert(IsActor(&bo));
	  		const Actor* actor = static_cast<Actor*>(&bo);
			assert(actor->kind() == Actor::Light_KIND);
			const Light* light = (const Light*)actor;

			DBSTREAM3( cdebug << "light actor " << actor->GetActorIndex()
				<< " type " << light->Type()
				<< " (DIRECTIONAL=" << int(DIRECTIONAL_LIGHT)
				<< " AMBIENT=" << int(AMBIENT_LIGHT) << ")" << std::endl; )

			if(light->Type() == POINT_LIGHT) { ++lightIter; continue; }
			if(light->Type() == BLOCKER_LIGHT)
			{
				AssertMsg(lamps.blockers < RB_MAX_BLOCKERS, "a room takes 4 shadow blockers");
				if (lamps.blockers < RB_MAX_BLOCKERS)
					light->Blocker(lamps.blocker[lamps.blockers++], parentOf(*light));
			}
			else if(light->Type() == LAMP_LIGHT)
			{
				assert(directionalLightIndex < 3);
				light->Set(*_camera,directionalLightIndex,parentOf(*light));
				lampActors[lampCount] = light;
				lampSlots[lampCount++] = directionalLightIndex++;
			}
			else if(light->Type() == DIRECTIONAL_LIGHT)
			{
				// RenderCamera::MAX_LIGHTS — a level may author up to 3
				// Directional Lights per room plus 1 Ambient.
				assert(directionalLightIndex < 3);
				light->Set(*_camera,directionalLightIndex);
				++directionalLightIndex;
			}
			else
			{
				assert(light->Type() == AMBIENT_LIGHT);
				assert(ambientLightIndex < 1);
				light->Set(*_camera,-1);
				++ambientLightIndex;
			}
			++lightIter;
		}

		// After the loop: whether a lamp has shadows depends on every blocker in the room.
		for (int i = 0; i < lampCount; ++i) {
			RBLamp& lamp = lamps.lamp[lamps.lamps];
			lamp.slot = lampSlots[i];
			if (lampActors[i]->Lamp(lamp, parentOf(*lampActors[i]), lamps.blockers > 0)) ++lamps.lamps;
		}
		_camera->GetRenderCamera().SetLamps(lamps);

#if SW_DBSTREAM
		if(directionalLightIndex == 0 && ambientLightIndex == 0)
			std::cerr << "room " << *roomIter << " has no lights, gonna be hard to see!" << std::endl;
#endif

		_camera->RenderBegin();
        // Shared script interface. Only opted-in levels reserve these cells.
        auto& renderer = RendererBackendGet();
        enum PlanarRole { Source=1, Receiver, Proxy, Mask, Fallback };
        const int quality = _hasPlanar ? _mailboxes.ReadMailbox(800).WholePart() : 0;
        auto role = [&](Actor* a) {
            int cell = 810 + a->GetActorIndex();
            return cell <= EMAILBOX_GLOBAL_USER_MAX ? _mailboxes.ReadMailbox(cell).WholePart() : 0;
        };
        const float coverage = _hasPlanar ? _mailboxes.ReadMailbox(805).AsFloat() : 0.f;
        const bool mask = coverage>0 && renderer.SupportsPlanarMask();
        bool live = false;
        if (quality >= 2 && quality <= 4) {
            float plane[4];
            for (int i=0; i<4; ++i) plane[i] = _mailboxes.ReadMailbox(801+i).AsFloat();
            bool visibleReceiver=false;
            auto surfaces = cur_room->ListIter(ROOM_OBJECT_LIST_RENDER);
            while (!surfaces.Empty()) {
                Actor* a=static_cast<Actor*>(&*surfaces);
                if (a && role(a)==Receiver && a->isVisible() && !IsMeshMatte(a)) {
                    visibleReceiver=true;
                    break;
                }
                ++surfaces;
            }
            live = visibleReceiver && renderer.BeginPlanar(1 << (4-quality), plane);
            if (visibleReceiver && !live) {
                static bool reported=false;
                if (!reported) std::fprintf(stderr,"Planar reflection unavailable in this pass, using authored proxies\n");
                reported=true;
            }
            if (live) {
                auto copies = cur_room->ListIter(ROOM_OBJECT_LIST_RENDER);
                while (!copies.Empty()) {
                    Actor* a = static_cast<Actor*>(&*copies);
                    if (a && role(a)==Source && a->isVisible() && !IsMeshMatte(a))
                        _camera->Render(*a,LevelClock());
                    ++copies;
                }
                renderer.EndPlanar();
            }
        }
		// Mirrors choose what to draw as they go, and a bitmap label takes its actor's place, so neither is drawn ahead.
		if (!_hasPlanar && !_bitmapPresenter && renderer.BeginDepthFirst()) {
			for (auto ahead = cur_room->ListIter(ROOM_OBJECT_LIST_RENDER); !ahead.Empty(); ++ahead) {
				Actor* const actor = static_cast<Actor*>(&*ahead);
				if (actor && actor->isVisible() && !IsMeshMatte(actor)) _camera->Render(*actor, LevelClock());
			}
			renderer.EndDepthFirst();
		}
		BaseObjectIteratorWrapper poIter = cur_room->ListIter(ROOM_OBJECT_LIST_RENDER);
		while( !poIter.Empty() )
		{
			assert(IsActor(&(*poIter)));
	  		Actor* const actor = static_cast<Actor*>(&(*poIter));

			if ( actor && actor->isVisible() && !IsMeshMatte(actor) )
			{
                wf_profile::RenderScope renderActor(wf_profile::Part::Actor);
                wf_profile::count(1);
                bool bitmapLabel=false;
                if(_bitmapPresenter){
                    int width=0,height=0;Display::GetActive()->GetSurfaceSize(width,height);
                    const Vector3& p=actor->GetPhysicalAttributes().Position();
                    bitmapLabel=_bitmapPresenter->CaptureLabel(actor->GetActorIndex(),p.X().AsFloat(),p.Y().AsFloat(),p.Z().AsFloat()+0.2f,width,height);
                }

#if defined(USE_TEST_CAMERA)
				if(!bitmapLabel) actor->GetRenderActor().Render(testCamera,*actor);
#else
				if (!bitmapLabel) {
                    const int layer = _hasPlanar ? role(actor) : 0;
                    const bool receiver = live && layer == Receiver;
                    if (receiver) renderer.PlanarReceiver(true);
                    if (mask && layer == Mask) renderer.PlanarMask(coverage);
                    if (!(live && layer == Proxy) && !(layer == Mask && !mask) && !(layer == Fallback && mask))
                        _camera->Render(*actor,LevelClock());
                    if (mask && layer == Mask) renderer.PlanarMask(-1);
                    if (receiver) renderer.PlanarReceiver(false);
                }
#endif
			}
			if (firstFrame && renderTotal) {
				++renderDone;
				if (renderDone == renderTotal ||
				    renderDone % std::max<std::uint64_t>(1, renderTotal / 30) == 0)
					wfloading::progress(WFLoadingStage::FirstFrame,
					    250 + 650 * renderDone / renderTotal, 1000);
			}
			++poIter;
	 	}
		if(!mattesDrawn)
		{
			mattesDrawn = true;
			RenderMeshMattes();			// the sky: after the first room's solid faces, where they left the screen empty, and under its
		}								// translucent ones, which RenderEnd draws. Later rooms draw over it: it writes no depth.
		_camera->RenderEnd();
		++roomIter;
	}
    _viewPort.Render();
    if (lighting) RendererBackendGet().ResolveLighting();
    StaticMeshSampleGauges();		// E3 byte gauges, inside the profiled frame
	wf_profile::endRender();
	wf_profile::end_frame();
	Validate();
}

//==============================================================================
// this is supposed to reset the level to its initial state

void Level::RenderBitmapText(int width,int height)
{
    Validate();if(_bitmapPresenter)_bitmapPresenter->Draw(GetMailboxes(),width,height);Validate();
}

void
Level::NotifyPositionWrite(const PhysicalObject& object)
{
	if (object.GetMovementBlockPtr()->MovesBetweenRooms)
		_movingPositionWritten = true;
	if (_camera && _camera->GetWatchObject() == &object)
		_positionWrittenWatch = &object;
}

void
Level::finishPositionWrites()
{
	if (!_movingPositionWritten || !_theActiveRooms)
		return;
	_movingPositionWritten = false;
	// Defer until outside actor iteration and after all script axis writes.
	// Inactive source rooms must participate in membership repair, but their
	// actors must not otherwise start running scripts or physics.
	_theLevelRooms->UpdateMovingObjects();
	_theActiveRooms->BindUnboundMovingObjects();
}

void
Level::finishWatchTeleport()
{
	if (!_positionWrittenWatch || !_camera || !_theActiveRooms)
		return;
	const PhysicalObject* watch = _camera->GetWatchObject();
	const PhysicalObject* written = _positionWrittenWatch;
	_positionWrittenWatch = NULL;
	if (!watch || watch != written || _theActiveRooms->GetActiveRoom(0)->CheckCollision(*watch))
		return;
	// Match UpdateRoom's all-room search; leave outside-room policy unchanged.
	for (int room = 0; room < _theLevelRooms->NumberOfRooms(); ++room)
	{
		if (_theLevelRooms->GetRoom(room).CheckCollision(*watch))
		{
			_camera->SnapToShot();
			// Migrate both actors while the departing rooms still have assets
			// and are still visited. Only then replace the active room set.
			updateRoomContents();
			_theActiveRooms->UpdateRoom(watch);
			return;
		}
	}
}

void
Level::reset( )
{
	DBSTREAM1( cflow << "Level::reset()" << std::endl; )

	int i;
	_numToBeRemovedObjects = 0;
	if ( NULL != _camera )
		_camera->reset();

	//initMailboxes();

	DBSTREAM1( cflow << "Level::reset(): temp objects" << std::endl; )
   // temp objects go immediatly after the level objects in the array, so to iterate the temp objects start at objectCount
	for ( i = _levelData->objectCount; i < _actors.Size(); ++i )
	{
		if ( _actors[i] != NULL )
			MEMORY_DELETE( *_memory, _actors[i], Actor );
		_actors[i] =NULL;
        _runtimeProperties.remove(i);
	}

	DBSTREAM1( cflow << "Level::reset(): initActiveRoom" << std::endl; )
	// load the rooms where the main character is
	PhysicalObject* main_char = mainCharacter();
	assert( ValidPtr( main_char ) );

   int32 roomIndex = ObjectIsInWhichRoom( GetObjectIndex(main_char),  _levelData );
	_theActiveRooms->InitActiveRoom( roomIndex, GetLevelRooms() );


	// Comented this out, because the clock code needs to be able to deal with the discontinuity in wall clock values at startup
	levelClock.reset();
	DBSTREAM1( cflow << "Level::reset() done" << std::endl; )
}

//==============================================================================

#pragma message ("KTS: remove this in release")

//==============================================================================

int
Level::GetObjectIndex( const BaseObject* object )
{
	assert( ValidPtr( object ) );
	for( int objectIndex=1;objectIndex<_actors.Size();++objectIndex )
	{
		if( object == GetObject( objectIndex ))
			return objectIndex;
	}
	return 0;
}

//==============================================================================
// this adds a temporary actor to the level, and places it into the correct room

void
Level::AddObject( BaseObject* object, const Vector3& posStartAt )
{
	assert(ValidPtr(object));
	AssertMsg( GetObjectIndex( object ) == 0, "Attempting to AddObject() twice on same object : " << object );

	bool added = false;
	// add to temporary object list
	int idxTempObject;
	for ( idxTempObject = _levelData->objectCount; idxTempObject < _actors.Size(); ++idxTempObject )
	{
		if ( !_actors[idxTempObject] )
		{
			_actors[idxTempObject] = object;
         assert(IsActor(object));
         Actor* actor = static_cast<Actor*>(object);
			actor->SetActorIndex( idxTempObject );
			added = true;
         assert(idxTempObject == GetObjectIndex( object ));
         assert(actor->GetActorIndex() > 0);
         assert(actor->GetActorIndex() == idxTempObject);
         // FIX - should we really be setting these things here?
         // there may be a better place to set the actor's initial position.
         actor->setCurrentPos( posStartAt );
         PhysicalAttributes& physAttrib = actor->GetWritablePhysicalAttributes();
         physAttrib.SetPredictedPosition( posStartAt );

         // Object spawned mid-frame: PredictPosition + Update passes for
         // this frame have already started (or completed) for pre-existing
         // actors. If the UpdatePhysics for_each iterator picks up the
         // newly-added object, Actor::update would assert
         // HasRunPredictPosition() == true (actor.cc:869). Mark both
         // per-frame flags so the new actor is skipped this frame;
         // DoneWithPhysics clears them for the next frame, when normal
         // pipeline kicks in.
         physAttrib.HasRunPredictPosition(true);
         physAttrib.HasRunUpdate(true);

         ValidatePtr(_theLevelRooms);
         _theLevelRooms->AddObjectToRoom( idxTempObject );
         DBSTREAM2( clevel << "AddObject: added object #" << idxTempObject << std::endl;)
			break;
		}
	}

	AssertMsg( added,"Too many temporary objects - out of allocated space\n" );
}

//==============================================================================
//  mark this as an object which wishes to be removed at the end of the frame
void
Level::SetPendingRemove( const BaseObject* object )
{
	assert( ValidPtr( object ) );
	// As in LevelRooms::AddObjectToRoom: statplats can't be removed mid-game, but
	// in the EDITOR a statplat dragged out of every room reaches here via the
	// room-reassignment path. Allow it (it just vanishes from the live preview;
	// the Doc still holds it, so save+reload restores it) rather than aborting.
	extern bool gEditorMode;   // game/main.cc — set true under --editor
	if ( !gEditorMode )
		AssertMsg( object->kind() != BaseObject::StatPlat_KIND, "Cannot remove a statplat" );

   if ( object == (PhysicalObject*)camera() )
   {
      DBSTREAM1( cwarn << "refusing to remove camera object!!" << std::endl; )
      return;
   }

   assert(IsActor(object));
   const Actor* actor = static_cast<const Actor*>(object);

	int32 idxActor = actor->GetActorIndex();
	assert(idxActor > 0);
	assert(idxActor == GetObjectIndex(actor));

	DBSTREAM2( clevel << "SetPendingRemove: actor = " << *actor << std::endl; )
	bool found = false;
	// Bound derived from the array itself (never a hardcoded literal): the add is
	// `arr[count] = x; count++`, so `count < N` safely fills 0..N-1 then asserts.
	assert( _numToBeRemovedObjects < ARRAY_COUNT(_toBeRemovedObjects) );

	// check if already set to be removed
	for ( int i = 0; i < _numToBeRemovedObjects; ++i )
	{
		if ( _toBeRemovedObjects[i] == idxActor )
		{
			DBSTREAM2( clevel << " already placed Actor " << idxActor << " into _toBeRemovedObjects[" << i << "]" << std::endl; )
			found = true;
			break;
		}
	}
	if ( !found )
	{
		DBSTREAM2( clevel << " Placing Actor " << GetObjectIndex( actor ) << " into _toBeRemovedObjects[" << _numToBeRemovedObjects << "]" << std::endl; )
		_toBeRemovedObjects[_numToBeRemovedObjects] = idxActor;
		++_numToBeRemovedObjects;
	}
}

//==============================================================================
// Level::loadLevelData: retreive level data from storage device into memory
//==============================================================================

void
Level::LoadLevelData()
{
	DBSTREAM1( cflow <<"Level::loadLevelData:" << std::endl; )
	ValidatePtr(_theAssetManager);
	DBSTREAM2( cflow <<"Level::loadLevelData:reading toc from position " << _levelFile->FilePos() << std::endl; )
	_theAssetManager->LoadTOC(*_levelFile,_levelFile->FilePos());
	DBSTREAM2( cflow <<"Level::loadLevelData:done reading toc" << std::endl; )

	const DiskTOC::TOCEntry& asmaptocEntry = _theAssetManager->GetTOCEntry(AssetManager::TOC_ASMAP_INDEX);
   DBSTREAM2(clevel << "Level::loadLevelData: TOCEntry for assets: offset: " << asmaptocEntry._offsetInDiskFile << ", size = " << asmaptocEntry._size << std::endl;)
	_levelFile->SeekForward(asmaptocEntry._offsetInDiskFile);
   DBSTREAM2(clevel << "asmaptoc: seek to " << asmaptocEntry._offsetInDiskFile << std::endl; )
	// now read asset map into memory

	const int MAX_ASMP_SIZE = DiskFileCD::_SECTOR_SIZE * 16;  // 16 sectors = 32 KB; was bumped to 64 on 2026-05-10 for the qbert 1344-actor pyramid, reverted 2026-05-10 after Phase 1 cube consolidation dropped ASS chunk count to 18
	char* mapMem = new ( HALScratchLmalloc ) char[MAX_ASMP_SIZE];
	assert(ValidPtr(mapMem));
	DBSTREAM2( cflow <<"Level::loadLevelData:reading map" << std::endl; )
	_levelFile->ReadBytes(mapMem,DiskFileCD::_SECTOR_SIZE);
	int mapStreamSize;
	{
//		binistream mapStream((void*)mapMem,DiskFileCD::_SECTOR_SIZE);

//		IFFChunkIter mapChunkIter(mapStream);
		mapStreamSize = *((int32*) (mapMem+4));   // IFF chunk-size is 32-bit; was `long*` which is 8 bytes on 64-bit Linux
		mapStreamSize = chunkSectorBytes(mapStreamSize, DiskFileCD::_SECTOR_SIZE);
		AssertMsg( mapStreamSize <= MAX_ASMP_SIZE, "ASMP chunk exceeds MAX_ASMP_SIZE; bump cap at level.cc:1296 or shrink chunk" );
		if(mapStreamSize > DiskFileCD::_SECTOR_SIZE)
		{			                        // need to read more sectors
			_levelFile->SeekForward((asmaptocEntry._offsetInDiskFile)+DiskFileCD::_SECTOR_SIZE);
			_levelFile->ReadBytes(mapMem+DiskFileCD::_SECTOR_SIZE,mapStreamSize-DiskFileCD::_SECTOR_SIZE);
		}
	}
	DBSTREAM2( cflow <<"Level::loadLevelData:done reading map" << std::endl; )

	binistream mapStream((void*)mapMem,mapStreamSize);

   _theAssetManager->ReadAssetMap(mapStream);
	HALScratchLmalloc.Free(mapMem,MAX_ASMP_SIZE);

	const DiskTOC::TOCEntry& tocEntry = _theAssetManager->GetTOCEntry(AssetManager::TOC_LEVEL_INDEX);
	_levelFile->SeekForward(tocEntry._offsetInDiskFile);
   DBSTREAM2(clevel << "tocentry: seek to " << tocEntry._offsetInDiskFile << std::endl; )
	_levelOnDiskMemory = new (HALLmalloc)  char[tocEntry._size];
	assert( ValidPtr( _levelOnDiskMemory ) );
	assert(tocEntry._size % DiskFileCD::_SECTOR_SIZE == 0);
	_levelFile->ReadBytes( _levelOnDiskMemory, tocEntry._size);

	struct LVLCHUNKHDR
	{
		int32 lvlTag;
		int32 lvlSize;
	};

	ASSERTIONS( LVLCHUNKHDR& lvlhdr = *((LVLCHUNKHDR*)_levelOnDiskMemory); )
	assert(lvlhdr.lvlTag == IFFTAG('L','V','L','\0'));
	// ok, now get the offset of every chunk left in the file

//	_theAssetManager->LoadTOC(*_levelFile,roomCount);
	_levelData = ( _LevelOnDisk * )(((char*)_levelOnDiskMemory)+sizeof(LVLCHUNKHDR));

	ASSERTIONS( int roomCount = _levelData->roomCount; )
	RangeCheckExclusive(0,roomCount,200);		// 200 is arbitrary
	DBSTREAM1( cflow <<"Level::loadLevelData:done" << std::endl; )
}

//==============================================================================

void
Level::WriteSystemMailbox( int boxnum, Scalar value )
{
    RangeCheck(EMAILBOX_GLOBAL_SYSTEM_START,boxnum,EMAILBOX_GLOBAL_SYSTEM_MAX);

	DBSTREAM2( cmailbox << "setting mailbox " << boxnum << " to " << value << std::endl; )

    // KTS wire up system registers here
    switch(boxnum)
    {
        case EMAILBOX_END_OF_LEVEL:				// 0= not done, 1 = done
        {
            if ( value.AsBool() )
            {
                _done = true;
                break;
            }
        }

        case EMAILBOX_CAMSHOT:
            _camShotMailBox = value.WholePart();
            break;

        case EMAILBOX_CAMROLL:
            _camRollMailBox = value.WholePart();
            break;

        case EMAILBOX_DISPLAY_HEIGHT:
            wfglobals::limitSurfaceHeight(value.WholePart());
            break;
        case EMAILBOX_SCENE_EMISSION:
            _sceneEmission=std::clamp(value.AsFloat(),0.f,16.f);
            break;
        case EMAILBOX_FOG_NEAR:
        case EMAILBOX_FOG_FAR:
        {
            // A level moves the camera's fog distances (the colour stays the Camera object's); the Advent level's Depth haze checkbox.
            ValidatePtr( _camera );
            RenderCamera& render = _camera->GetRenderCamera();
            const Scalar nearDistance = ( boxnum == EMAILBOX_FOG_NEAR ) ? value : render.FogNear();
            const Scalar farDistance  = ( boxnum == EMAILBOX_FOG_FAR  ) ? value : render.FogFar();
            // No near < far check here: a level writes the two in turn, so the first write can pass through an order the second corrects
            // before anything is drawn.
            render.SetFog( render.FogColor(), nearDistance, farDistance );
            break;
        }

        default:
            AssertMsg( 0, "Attempted to write to mailbox " << boxnum );			// invalid system mailbox
            break;
    }
    return;
}

//==============================================================================

void
Level::SetDisplaySize( int width, int height )
{
	_displayTracker.update( width, height );	// effective settings: the level's own, overridden by the arguments
}

//==============================================================================

Scalar
Level::ReadSystemMailbox( int boxnum ) const
{
    RangeCheck(EMAILBOX_GLOBAL_SYSTEM_START,boxnum,EMAILBOX_GLOBAL_SYSTEM_MAX);

    switch(boxnum)
    {
        case EMAILBOX_ROTATION_SECONDS:
            return Scalar(WFLevelRotationSeconds(), 0);
        case EMAILBOX_ROTATION_ELAPSED:
            return Scalar::FromFloat(static_cast<float>(WFLevelRotationElapsed()));
        case EMAILBOX_END_OF_LEVEL:
            return Scalar( _done ? 1 : 0, 0 );

        case EMAILBOX_CAMSHOT:
            return Scalar( _camShotMailBox, 0 );

//			case EMAILBOX_STUPID_PF_CAMSHOT:
//				return(_stupidPFCamShotMailBox);

        case EMAILBOX_CAMROLL:
            return Scalar( _camRollMailBox, 0 );

        case EMAILBOX_SCENE_EMISSION: return Scalar::FromFloat(_sceneEmission);
        case EMAILBOX_FOG_NEAR:
            ValidatePtr( _camera );
            return _camera->GetRenderCamera().FogNear();

        case EMAILBOX_FOG_FAR:
            ValidatePtr( _camera );
            return _camera->GetRenderCamera().FogFar();

        case EMAILBOX_TIME:
            return levelClock();

        case EMAILBOX_WALL_HOUR:
            return Scalar::FromFloat( static_cast<float>( _wallHour ) );

        case EMAILBOX_WALL_MINUTE:
            return Scalar::FromFloat( static_cast<float>( _wallMinute ) );

        case EMAILBOX_WALL_SECOND:
            return Scalar::FromFloat( _wallSecond );

        case EMAILBOX_WALL_DAY:
            return Scalar::FromFloat( static_cast<float>( _wallDay ) );

        case EMAILBOX_WALL_UTC_OFFSET:
            return Scalar::FromFloat( static_cast<float>( _wallUtcOffset ) );

        // The display's shape, written at level start and on a size change (display_mailboxes.hp).
        case EMAILBOX_DISPLAY_ASPECT:      return Scalar::FromFloat( _displayTracker.state().aspect );
        case EMAILBOX_DISPLAY_VFOV:        return Scalar::FromFloat( _displayTracker.state().verticalFov );
        case EMAILBOX_DISPLAY_WIDTH:       return Scalar::FromFloat( static_cast<float>( _displayTracker.state().width ) );
        case EMAILBOX_DISPLAY_HEIGHT:      return Scalar::FromFloat( static_cast<float>( _displayTracker.state().height ) );
        case EMAILBOX_DISPLAY_VIEW_X:      return Scalar::FromFloat( static_cast<float>( _displayTracker.state().viewX ) );
        case EMAILBOX_DISPLAY_VIEW_Y:      return Scalar::FromFloat( static_cast<float>( _displayTracker.state().viewY ) );
        case EMAILBOX_DISPLAY_VIEW_WIDTH:  return Scalar::FromFloat( static_cast<float>( _displayTracker.state().viewWidth ) );
        case EMAILBOX_DISPLAY_VIEW_HEIGHT: return Scalar::FromFloat( static_cast<float>( _displayTracker.state().viewHeight ) );

        case EMAILBOX_DELTA_TIME:
            return LevelClock().Delta();

        case EMAILBOX_FRAMERATE:
            return _game.DiagnosticFrameRate();

    case EMAILBOX_HARDWARE_JOYSTICK1:
    case EMAILBOX_HARDWARE_JOYSTICK1_RAW:
    case EMAILBOX_HARDWARE_JOYSTICK1_RAW_JUSTPRESSED:
    case EMAILBOX_HARDWARE_JOYSTICK2:
    case EMAILBOX_HARDWARE_JOYSTICK2_RAW:
    case EMAILBOX_HARDWARE_JOYSTICK2_RAW_JUSTPRESSED:
    case EMAILBOX_HARDWARE_JOYSTICK3:
    case EMAILBOX_HARDWARE_JOYSTICK3_RAW:
    case EMAILBOX_HARDWARE_JOYSTICK3_RAW_JUSTPRESSED:
    case EMAILBOX_HARDWARE_JOYSTICK4:
    case EMAILBOX_HARDWARE_JOYSTICK4_RAW:
    case EMAILBOX_HARDWARE_JOYSTICK4_RAW_JUSTPRESSED:
    {
        if (_inputMasked) return Scalar::zero;
        int32_t _ov;
        if (DebugServer_GetInputOverride(boxnum, &_ov))
            return Scalar(_ov, 0);
        QInputDigital* hi = nullptr;
        switch (boxnum) {
            case EMAILBOX_HARDWARE_JOYSTICK1:
            case EMAILBOX_HARDWARE_JOYSTICK1_RAW:
            case EMAILBOX_HARDWARE_JOYSTICK1_RAW_JUSTPRESSED: hi = _hardwareInput1; break;
            case EMAILBOX_HARDWARE_JOYSTICK2:
            case EMAILBOX_HARDWARE_JOYSTICK2_RAW:
            case EMAILBOX_HARDWARE_JOYSTICK2_RAW_JUSTPRESSED: hi = _hardwareInput2; break;
            case EMAILBOX_HARDWARE_JOYSTICK3:
            case EMAILBOX_HARDWARE_JOYSTICK3_RAW:
            case EMAILBOX_HARDWARE_JOYSTICK3_RAW_JUSTPRESSED: hi = _hardwareInput3; break;
            case EMAILBOX_HARDWARE_JOYSTICK4:
            case EMAILBOX_HARDWARE_JOYSTICK4_RAW:
            case EMAILBOX_HARDWARE_JOYSTICK4_RAW_JUSTPRESSED: hi = _hardwareInput4; break;
        }
        assert( ValidPtr( hi ) );
        switch (boxnum) {
            case EMAILBOX_HARDWARE_JOYSTICK1:
            case EMAILBOX_HARDWARE_JOYSTICK2:
            case EMAILBOX_HARDWARE_JOYSTICK3:
            case EMAILBOX_HARDWARE_JOYSTICK4:                 return Scalar( hi->arePressed(), 0 );
            case EMAILBOX_HARDWARE_JOYSTICK1_RAW:
            case EMAILBOX_HARDWARE_JOYSTICK2_RAW:
            case EMAILBOX_HARDWARE_JOYSTICK3_RAW:
            case EMAILBOX_HARDWARE_JOYSTICK4_RAW:             return Scalar( hi->arePressedRaw(), 0 );
            default:                                          return Scalar( hi->justPressedRaw(), 0 );
        }
    }

    default:
        if ( boxnum < EMAILBOX_GLOBAL_SYSTEM_MAX )
            AssertMsg( 0, *this << ":GetMailboxes().ReadMailbox(): Write-only global system mailbox " << boxnum << std::endl );
        else
            AssertMsg( 0, *this << ":GetMailboxes().ReadMailbox(): Unknown global system mailbox " << boxnum << std::endl );
        return Scalar::zero;
    }

    assert(0);
	return(Scalar::zero);
}

//=============================================================================

static INLINE _Common*
ObjectGetOADCommon( const SObjectStartupData* startupData )
{
	assert( ValidPtr( startupData ) );
	assert( ValidPtr( startupData->objectData ) );

	int32* pOADData = ObjectGetOAD( startupData );
	assert( ValidPtr( pOADData ) );

	_Actor* pActorData = (_Actor*)pOADData;
	assert( ValidPtr( pActorData ) );
   return (_Common*)startupData->commonBlock->GetBlockPtr(pActorData->commonPageOffset);
}

//============================================================================
//	This function is a wrapper for ConstructTemplateObject() (in oas/objects.c), which does
//	a collision check before constructing a template object.  If the constructed object
//	will appear inside of another object, its "Poof" object is constructed instead.
//	(If the Poof object also collides with something, *its* poof object is constructed,
//	etc, until something is constructed which won't receive a COLLISION message.)
//	If we hit the end of the "Poof chain" first, return NULL.

// automatically generated by the oas process
Actor* ConstructTemplateObject( int32 type, const SObjectStartupData* startData );


typedef int32 collisionInteraction;
extern collisionInteraction collisionInteractionTable[Actor::MAX_OBJECT_TYPES][Actor::MAX_OBJECT_TYPES];

//-----------------------------------------------------------------------------

Actor*
SafelyConstructTemplateObject(int32 objectToGenerate,
							  int32 parentObjectIndex,
							  Vector3& startPos,
							  Vector3& startVel
                       )
{
	DBSTREAM1( cflow << "Level::SafelyConstructTemplateObject()" << std::endl; )
	assert(objectToGenerate > 0);
	assert(parentObjectIndex > 0);
	SObjectStartupData* startupData = (SObjectStartupData*)theLevel->FindTemplateObjectData(objectToGenerate);
	assert( ValidPtr( startupData ) );

#pragma message ("KTS " __FILE__ ": kludge, should check what mass will be or something")
	if(startupData->objectData->type != Actor::Explode_KIND)
	{
		// Construct a ColSpace for the new object and check collisions
#if 1
        Vector3 vect1( Scalar::FromFixed32( startupData->objectData->coarse.minX ), 
                       Scalar::FromFixed32( startupData->objectData->coarse.minY ), 
                       Scalar::FromFixed32( startupData->objectData->coarse.minZ )  
                      );

        Vector3 vect2( Scalar::FromFixed32( startupData->objectData->coarse.maxX ),
                       Scalar::FromFixed32( startupData->objectData->coarse.maxY ),
                       Scalar::FromFixed32( startupData->objectData->coarse.maxZ ) 
                     );
		ColSpace templateColSpace( ColBox( 
                                           vect1,
                                           vect2
                                         )
                                 );
#else
// kts 8/4/99 for some reason gcc 2.95 doesn't like this, investigate why
		ColSpace templateColSpace( ColBox( Vector3( Scalar::FromFixed32( startupData->objectData->coarse.minX ),
								 					Scalar::FromFixed32( startupData->objectData->coarse.minY ),
													Scalar::FromFixed32( startupData->objectData->coarse.minZ ) 
                                                  ),
								           Vector3( Scalar::FromFixed32( startupData->objectData->coarse.maxX ),
													Scalar::FromFixed32( startupData->objectData->coarse.maxY ),
													Scalar::FromFixed32( startupData->objectData->coarse.maxZ ) 
                                                  ) 
                                         ) 
                                 );
#endif

		templateColSpace.Expand( startVel * theLevel->LevelClock().Delta());

      Room* containingRoom = theLevel->GetLevelRooms().FindContainingRoom(templateColSpace, startPos);
      if(containingRoom)
      {
         BaseObjectIteratorWrapper colIter = containingRoom->ListIter(ROOM_OBJECT_LIST_COLLIDE);

         while ( !colIter.Empty() )
         {
            assert(IsPhysicalObject(&(*colIter)));
            PhysicalObject* colObject = static_cast<PhysicalObject*>(&(*colIter));

            if ( collisionInteractionTable[startupData->objectData->type][colObject->kind()] )
            {
               if ( templateColSpace.CheckCollision(startPos, colObject->GetPhysicalAttributes().GetColSpace(), colObject->GetPhysicalAttributes().Position()) )
               {
                  DBSTREAM3(
                     cdebug << "Can't spawn that object, something's in the way." << std::endl;
                     cdebug << "Template ColBox:" << std::endl;
                     cdebug << "Min (" << templateColSpace.Min(startPos) << ")" << std::endl;
                     cdebug << "Max (" << templateColSpace.Max(startPos) << ")" << std::endl;
                     cdebug << "Colliding Actor: " << *colObject << std::endl << colObject->GetPhysicalAttributes() << std::endl;
                     cdebug << "  Kind = " << colObject->kind() << std::endl;
                  )
                  _Common* commonData = ObjectGetOADCommon( startupData );
                  if (commonData->Poof != -1)
                  {
   //						SObjectStartupData* poofStartupData = (SObjectStartupData*)theLevel->FindTemplateObjectData(commonData->Poof);
                     return (SafelyConstructTemplateObject( commonData->Poof, parentObjectIndex, startPos, startVel));
                  }
                  else
                     return (Actor*)NULL;
               }
            }
            ++colIter;
         }
      }
      else
      {
         AssertMsg(containingRoom,"trying to spawn an object outside of all rooms");
         return (Actor*)NULL;
      }

	}
	startupData->idxCreator = parentObjectIndex;
	startupData->currentTime = theLevel->LevelClock();   // stamp actual spawn time so actor constructors see current clock
	Actor* retVal = ConstructTemplateObject( startupData->objectData->type, startupData );
	assert(ValidPtr(retVal));
	startupData->idxCreator = 0;				// kts insure no one else uses it
	DBSTREAM1( cflow << "Level::SafelyConstructTemplateObject():done" << std::endl; )
	return retVal;
}

//-----------------------------------------------------------------------------

bool
Level::HasTemplate(int idx) const
{
    if (idx <= 0) return false;
    if (idx >= _numTemplateObjects) return false;
    return _templateObjects[idx] != nullptr;
}

//-----------------------------------------------------------------------------

Actor*
Level::ConstructTemplateObject(int32 templateObjectIndex, int32 parentObjectIndex, Vector3 position, Vector3 velocity)  // = index of template object to construct
{
	Actor* createdObject = SafelyConstructTemplateObject(templateObjectIndex, parentObjectIndex, position, velocity);
	if(createdObject)
	{
      DBSTREAM1(clevel << "object " << *createdObject << " created" << std::endl; )
		assert(ValidPtr(createdObject));

		createdObject->setCurrentPos(position);
		createdObject->setSpeed(velocity);
        _runtimeProperties.clone(templateObjectIndex,createdObject->GetActorIndex());

		// kts now bind geometry
#pragma message ("KTS " __FILE__ ": need to make a dynamic memory allocator for temporary objects")
		createdObject->BindAssets(GetAssetManager().GetAssetSlot(VideoMemory::PERMANENT_SLOT).GetSlotMemory());
	}
	return createdObject;
}

//==============================================================================

BaseObject*
Level::GetObject( int idxObject ) const
{
	RangeCheck(0,idxObject,_actors.Size());

   if(_actors[idxObject])
   {
      BaseObject* po = _actors[idxObject];
      assert(ValidPtr(po));
      return po;
   }
   else
      return NULL;
}

//==============================================================================

AssetCallbackRoom::AssetCallbackRoom(const LevelRooms& rooms) 
: _rooms(rooms)
{
   
}

int
AssetCallbackRoom::GetSlotIndex(int roomIndex)
{
	return _rooms.GetSlotIndex(roomIndex);
}

//==============================================================================

LevelRoomCallbacks::LevelRoomCallbacks(Level* level)
{
   assert(ValidPtr(level));
   _level = level;
   Validate();
}

LevelRoomCallbacks::~LevelRoomCallbacks()
{
   Validate();
}

void 
LevelRoomCallbacks::SetPendingRemove( const BaseObject* object )
{
   Validate();
   assert(ValidPtr(object));
   object->Validate();
   _level->SetPendingRemove(object);
}


void 
LevelRoomCallbacks::_Validate() const
{
   assert(ValidPtr(_level));
}

//==============================================================================

int32
ObjectIsInWhichRoom( int32 idxObject, const _LevelOnDisk* _levelData )
{
	int nRoom = -1;

	assert(idxObject > 0);
	assert( ValidPtr( _levelData ) );

	// FIX - this is inefficient!!!  Fix level converter to output objects in room order.
	int32 * roomArray = ( int32 * )( (char * )_levelData + ( _levelData->roomsOffset ));
	assert( ValidPtr( roomArray ) );

	for( int roomnum = 0; roomnum < _levelData->roomCount; ++roomnum )
		{
		_RoomOnDisk * roomData = ( _RoomOnDisk * )( (( char * )_levelData ) + roomArray[roomnum] );
		assert( ValidPtr( roomData ) );

		// check objects in the room
		_RoomOnDiskEntry * entryArray = ( _RoomOnDiskEntry * )( (char * )roomData + sizeof( _RoomOnDisk ));
		assert( ValidPtr( entryArray ) );
		for( int entry = 0; entry < roomData->count; ++entry )
			{
			if ( entryArray[entry].object == idxObject )
				{
				nRoom = roomnum;
				break;
				}
			}
		}
	return nRoom;
}

//==============================================================================

void Level::RefreshHardwareInput(){if(_hardwareInput1)_hardwareInput1->update();if(_hardwareInput2)_hardwareInput2->update();if(_hardwareInput3)_hardwareInput3->update();if(_hardwareInput4)_hardwareInput4->update();}
