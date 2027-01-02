#include "../../../engine/runtime_diagnostics.hpp"
//=============================================================================
// Actor.cc:
// Copyright ( c ) 1994,1995,1996,1997,1999,2000,2001,2002,2003 World Foundry Group  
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

// ===========================================================================
// Description: Actor is the base classs for game world objects.
// Original Author: Ann Mei Chang
// Completely re-written by: Various
// ===========================================================================
                                                         
#include <pigsys/pigsys.hp>
#include <hal/hal.h>
#include <iff/iffread.hp>
#include <gfx/rendobj3.hp>
#include <gfx/face.hp>
#include <renderassets/pose_deform.h>
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <vector>
#ifdef PHYSICS_ENGINE_JOLT
#include <physics/jolt/jolt_backend.hp>
#endif
#include <particle/emitter.hp>
#include <movement/movement.hp>
#include <mailbox/mailbox.hp>
#include <room/rooms.hp>
#include <oas/movement.h>
#include <cpplib/libstrm.hp>
#include <memory/memory.hp>
#include <anim/animmang.hp>
#include <movement/movefoll.hp>
#ifdef PHYSICS_ENGINE_JOLT
#include <movement/movevehicle.hp>
#include <movement/moverigid.hp>
#include <cstdio>
#endif
#include <movement/movepath.hp>

#include <oas/oad.h>
#include <oas/mesh.ht>
#include <oas/enemy.ht>
#include <oas/spike.ht>
#include <oas/activate.ht>
#include <oas/matte.ht>
                          
#include <audio/sfx_library.hp>
#include "level.hp"
#include "tool.hp"
#include "gamestrm.hp"
#include "shield.hp"
#include "missile.hp"				// kludge for owner field
#include "shadow.hp"
#include "camera.hp"
#include "movecam.hp"
#include "game.hp"
#include "actor.hp"
#include "matte.hp"
#include "callbacks.hp"

//==============================================================================
                   
// kts object collision list, matches kind enumeration
// this is the general collision list, special collisions like activation boxes don't happen here
// get collision table from oas dir

#include <oas/objects.col>
                   
//==============================================================================
                                                                   
class Tool;

const Scalar Actor::INDESTRUCTIBLE_HP = Scalar( SCALAR_CONSTANT(32767) );	// grrr, Scalar::max isn't constructed yet

#include <streams/binstrm.hp>
#include <iff/iffread.hp>



#if defined( SOUND )
#	include <climits>
#endif

// ===========================================================================

static InputNull theNullInput;
static QInputDigital theNullInputDigital( &theNullInput, int(0) );

// (extern bool gCDEnabled removed 2026-05-18 — was unused here; the global
// itself was deleted in main.cc as a dead write-only flag.)

extern PathHandler			thePathHandler;
extern DelayCameraHandler	theDelayCameraHandler;
extern FollowHandler		theFollowHandler;


//==============================================================================

MovementHandlerEntry MovementHandlerArray[] = 
{
   { MOBILITY_ANCHORED,&theNullHandler},
   { MOBILITY_PHYSICS, &theAirHandler},
   { MOBILITY_PATH,    &thePathHandler},
   { MOBILITY_CAMERA,  &theDelayCameraHandler},
   { MOBILITY_FOLLOW,  &theFollowHandler},
#ifdef PHYSICS_ENGINE_JOLT
   { MOBILITY_VEHICLE, &theVehicleHandler},
   { MOBILITY_RIGID_BOX, &theRigidHandler},
   { MOBILITY_RIGID_BALL, &theRigidHandler},
   { MOBILITY_RAGDOLL, &theRigidHandler},
#endif
   { -1,NULL}
};

//============================================================================

void
Actor::Validate() const
{
   // kts write tons more validation here
   assert(ValidPtr(_nonStatPlat));
}

//============================================================================

#if SW_DBSTREAM
#include <pigsys/genfh.hp>

// Set by Level::Level() at level construction time so Actor::Print's
// levels.txt lookup can find the right line without consulting a global
// `theGame` pointer (removed 2026-05-18 as part of Phase 0b WFGame
// de-globaling). Initialised to 0; Level updates per-level.
static int32 g_actorPrintLevelNum = 0;
void
Actor::SetPrintLevelNum( int32 n )
{
	g_actorPrintLevelNum = n;
}

std::ostream&
Actor::Print( std::ostream& s ) const
{
	char szActor[ _MAX_PATH ];
	strcpy( szActor, "unknown" );

#pragma message( __FILE__ ": recode to use genfh.hp macros" )

	static char* actorNames[2000];
	static int actorCount = 0;
	if (!actorNames[0])
	{
		int levelNum = g_actorPrintLevelNum + 1;
		char szLevelsTxt[ _MAX_PATH ];

		extern char szOadDir[];
		sprintf( szLevelsTxt, "%s\\..\\levels.txt", szOadDir );
		FILE* levelList = fopen(szLevelsTxt, "rt");
		if(levelList)
		{
			char szLevelDir[ 256 ];
			// read level name
			while(levelNum--)
				fgets(szLevelDir,sizeof(szLevelDir),levelList);
			assert(strlen(szLevelDir));
			szLevelDir[strlen(szLevelDir)-1] = 0;

			char szObjectsId[ _MAX_PATH ];
			//assert( getenv( "OAD_DIR" ) );
			assert( *szOadDir );
			sprintf( szObjectsId, "%s\\..\\%s\\objects.id", szOadDir, szLevelDir );
			FILE* fp = fopen( szObjectsId, "rt" );
			if ( fp )
			{
				AssertMsg( ValidPtr( fp ), "Unable to open file " << szObjectsId );

				while ( !feof( fp ) )
				{
					char szLine[ 256 ];
					char _szActor[ 64 ];
					int idxActor=0;

					fgets( szLine, sizeof( szLine ), fp );
					if (sscanf( szLine, "( define %s %d )\n", _szActor, &idxActor ) == 2)
					{
						AssertMsg(actorCount == idxActor,"ActorCount = " << actorCount << ", idxActor = " << idxActor);
						actorNames[idxActor] = strdup(_szActor);
						assert(actorNames[idxActor]);
						++actorCount;
					}
				}
				fclose( fp );
			}
		}
	}
	if ( actorNames[ 0 ] && ( GetActorIndex() <= actorCount && actorNames[ GetActorIndex() ] ) )
		strcpy( szActor, actorNames[ GetActorIndex() ] );


	s << "Actor #" << GetActorIndex() << " (" << szActor << ')';
    s << " Mailboxes = [" <<_mailboxes << ']';
	return s;
}


std::ostream&
Actor::printDetailed( std::ostream& s ) const
{
	s << *this;
//	s << " currentPos=" << currentPos();
//	s << " physicalAttributes=" << GetPhysicalAttributes();

	return s;
}

#endif // SW_DBSTREAM

//==============================================================================

#if 0
BaseObject*
Actor::Activated( BaseObjectIteratorWrapper objectIter, const _Activation* actbox, int32* objList ) const
{
   assert(theLevel);

	switch ( actbox->ActivatedBy )
	{
		case 0:
		{	// All Actors
			while ( !objectIter.Empty() )
			{
            PhysicalObject* po;
				assert(IsPhysicalObject(&(*objectIter)));
				po = static_cast<PhysicalObject*>(&(*objectIter));
				//DBSTREAM1( cactor << std::endl << "checking against actor #" << theLevel->GetActorIndex( po ); )
				const PhysicalAttributes& pa = po->GetPhysicalAttributes();

				if ( pa.CheckCollision( GetPhysicalAttributes() ) )
            {
					return po;
            }

				++objectIter;
			}
			break;
		}

		case 1:
		{	// by Actor
			AssertMsg( actbox->ActivatedByActor != -1, *this << " activated non-existant actor" << std::endl );
         BaseObject* colObject = theLevel->GetObject( actbox->ActivatedByActor );
			if ( colObject )
			{
				//AssertMsg( colObject, *this << " activated by actor " << *colObject << " activated non-existant actor" << std::endl );
            assert(IsPhysicalObject(colObject));
            PhysicalObject* po = static_cast<PhysicalObject*>(colObject);
				const PhysicalAttributes& pa = po->GetPhysicalAttributes();
				if ( pa.CheckCollision( GetPhysicalAttributes() ) )
            {
					return colObject;
            }
			}
			break;
		}

		case 2:
		{	// by Class
			DBSTREAM1( cactor << "(ActBox::class) Checking actors with class = " << actbox->ActivatedByClass << std::endl; )

			while ( !objectIter.Empty() )
			{
				assert(IsPhysicalObject(&(*objectIter)));
				PhysicalObject* po = static_cast<PhysicalObject*>(&(*objectIter));
				if ( actbox->ActivatedByClass == po->kind() )
				{
					//DBSTREAM3( cactor << std::endl << "checking against actor #" << theLevel->GetActorIndex( po ); )
					const PhysicalAttributes& pa = po->GetPhysicalAttributes();

					if ( pa.CheckCollision( GetPhysicalAttributes() ) )
               {
                  return po;
               }
				}

			++objectIter;
			}

		break;
        }

		case 3:
        {       // Object List
			(void)objList;
			DBSTREAM1( cerror << "Activation by object list unimplemented" << std::endl; )
			DBSTREAM1( cerror << " invoked by object #" << theLevel->GetObjectIndex( this ) << std::endl; )
			assert( 0 );	// Untested
			DBSTREAM3( cactor << "(ActBox::ObjectList) actors" << std::endl; )
			break;
        }

		default:
			assert( 0 );
		}

	return NULL;
}
#endif
//=============================================================================

void
Actor::_InitScript( const SObjectStartupData* startupData )
{
	DBSTREAM1( cdebug << "Actor::_InitScript" << std::endl; )
	_nonStatPlat->_pScript = NULL;
	if ( GetCommonBlockPtr()->Script != -1 )
	{
		DBSTREAM1( cdebug << "GetCommonBlockPtr()->Script = " << GetCommonBlockPtr()->Script << std::endl; )
      _nonStatPlat->_pScript = startupData->commonBlock->GetBlockPtr(GetCommonBlockPtr()->Script);
		AssertMsg( ValidPtr( _nonStatPlat->_pScript ), "actor = " << *this );
	}
}

//============================================================================

void
Actor::_InitInput( const SObjectStartupData* startupData)
{
	if ( GetCommonBlockPtr()->ScriptControlsInput )
	{
		_nonStatPlat->_inputScript = new (*startupData->memory) InputScript;
		assert( ValidPtr( _nonStatPlat->_inputScript ) );
		_nonStatPlat->_input = new (*startupData->memory) QInputDigital( _nonStatPlat->_inputScript, *startupData->memory );
		assert( ValidPtr( _nonStatPlat->_input ));
	}
	else
	{
		_nonStatPlat->_inputScript = NULL;
		assert( ValidPtr( &theNullInputDigital ) );
		_nonStatPlat->_input = &theNullInputDigital;
		assert( ValidPtr( _nonStatPlat->_input ));
	}
	assert( ValidPtr( _nonStatPlat->_input ) );
}

//============================================================================

void
Actor::_InitShadow()
{
	int32 idxShadow = GetShadowPageBlockPtr()->ShadowObjectTemplate;
	if ( idxShadow > 0 )
	{	// Create shadow
		Shadow* pShadow = (Shadow*)theLevel->ConstructTemplateObject( idxShadow, _idxActor );
		assert( ValidPtr( pShadow ) );
		assert( pShadow->kind() == Shadow_KIND );
		pShadow->SetShadowedObject( _idxActor );
		theLevel->AddObject( pShadow, currentPos() );
	}
}

//============================================================================

void
Actor::_InitTools()
{
	const _Toolset* pToolset = GetToolsetBlockPtr();
	assert( ValidPtr( pToolset ) );
	int* pidxTools = (int*)( &pToolset->ToolA );
	assert( ValidPtr( pidxTools ) );

	if ( _nonStatPlat->_nTools )
	{
		for ( int idxTool=0; idxTool<_MAX_TOOLS; ++idxTool )
		{
			Tool* pTool = NULL;
			if ( pidxTools[ idxTool ] != -1 )
			{
				pTool = (Tool*)theLevel->ConstructTemplateObject( pidxTools[ idxTool ], GetActorIndex() );
				assert( ValidPtr( pTool ) );
	 			assert( pTool->kind() == Tool_KIND );
				pTool->PickedUpBy( GetActorIndex() );
				theLevel->AddObject( pTool, pTool->currentPos() );
			}
			_nonStatPlat->_tool[ idxTool ] = pTool;
		}
	}
}

//============================================================================

// Room memory is only ever freed as a whole, so a spawned actor's mesh stays in
// it after the actor has gone. A bending mesh is private to its actor and large,
// and ragdolls are made to be spawned again and again, so each owns its mesh.
class MeshMemory : public Memory
{
public:
	MeshMemory() : Memory( MEMORY_NAMED( "Ragdoll mesh" ) ) {}
	virtual ~MeshMemory() { Clear(); }
	virtual void* Allocate(size_t size ASSERTIONS( COMMA const char* /*file*/ COMMA int /*line*/) )
	{
		_blocks.push_back( std::malloc( size ) );
		AssertMsg( _blocks.back(), "no memory left for a ragdoll's mesh" );
		return _blocks.back();
	}
	virtual void Free(const void* mem)
	{
		const auto block = std::find( _blocks.begin(), _blocks.end(), mem );
		assert( block != _blocks.end() );
		std::free( *block );
		_blocks.erase( block );
	}
	virtual void Clear()
	{
		for ( void* block : _blocks )
			std::free( block );
		_blocks.clear();
	}
	virtual bool ValidAllocation(void* memory) { return std::find( _blocks.begin(), _blocks.end(), memory ) != _blocks.end(); }
	virtual bool Empty() const { return _blocks.empty(); }
protected:
	IOSTREAMS( virtual std::ostream& _Print(std::ostream& out) const { return out << "MeshMemory: " << _blocks.size() << " blocks"; } )
private:
	std::vector<void*> _blocks;
};

//==============================================================================

void
Actor::BindAssets(Memory& roomMemory)
{
#ifdef PHYSICS_ENGINE_JOLT
	if ( IsRagdoll() && !_meshMemory )
		_meshMemory = new MeshMemory;
#endif
	Memory& memory = _meshMemory ? *_meshMemory : roomMemory;
	assert( ValidPtr( GetMeshBlockPtr() ) );
	switch( GetMeshBlockPtr()->ModelType )
	{
		case MODEL_TYPE_NONE:
#if defined(SHOW_COLLISION_AS_BOXES)
			if(GetMovementBlockPtr()->Mass != Scalar::zero)
			{
				Vector3 min(_physicalAttributes.GetColSpace().Min());
				Vector3 max(_physicalAttributes.GetColSpace().Max());
				_renderActor = new (memory) RenderActor3DBox(memory,min,max);
				_physicalAttributes.SetRotation(Euler::zero);
			}
			else
#endif	                                // SHOW_COLLISION_AS_BOXES
			_renderActor = &NULLRenderActor;
			break;

		case MODEL_TYPE_BOX:
		{
			Vector3 min(_physicalAttributes.GetColSpace().Min());
			Vector3 max(_physicalAttributes.GetColSpace().Max());
			_renderActor = new (memory) RenderActor3DBox(memory,min,max);
			_physicalAttributes.SetRotation(Euler::zero);
			break;
		}

		case MODEL_TYPE_MESH:
		{
#if defined(SHOW_GEOMETRY_AS_BOXES)  || defined(SHOW_COLLISION_AS_BOXES)				// don't show geometry, show boxes instead
			if(GetMovementBlockPtr()->Mass != Scalar::zero)
			{
				Vector3 min(_physicalAttributes.GetColSpace().Min());
				Vector3 max(_physicalAttributes.GetColSpace().Max());
				_renderActor = new (memory) RenderActor3DBox(memory,min,max);
				_physicalAttributes.SetRotation(Euler::zero);
			}
			else
				_renderActor = &NULLRenderActor;
#else
			// load model from disk
            AssertMsg(GetMeshName(), *this);
			packedAssetID assetID( GetMeshName() );
			DBSTREAM3( casset << "lookup up asset stream for asset id " << assetID << std::endl; )
			binistream binis = theLevel->GetAssetManager().GetAssetStream(assetID);
			assert(binis.good());
            auto& assets = theLevel->GetAssetManager();
            _renderActor = new (memory) RenderActor3DAnimates(memory, binis, assetID.ID(),
                GameGfxCallbacks(assets), &assets.StaticModelSlot(assetID.ID()));
			assert(ValidPtr(_renderActor));
#endif				                    // SHOW_GEOMETRY_AS_BOXES
			break;
		}

		case MODEL_TYPE_SCARECROW:
		{
#if 1
			packedAssetID meshName( GetMeshName() );
			DBSTREAM3( casset << "lookup up asset stream for asset id " << meshName << std::endl; )
			binistream binis = theLevel->GetAssetManager().GetAssetStream( meshName);
			assert( binis.good() );
			packedAssetID assetID = GetMeshName();
			Vector3 min(_physicalAttributes.GetColSpace().Min());
			Vector3 max(_physicalAttributes.GetColSpace().Max());
			_renderActor = new (memory) RenderActorScarecrow( memory, binis, assetID.ID(), GameGfxCallbacks(theLevel->GetAssetManager()), min, max );
#else
			_renderActor = new (memory) RenderActorScarecrow( memory );
#endif
			assert( ValidPtr( _renderActor ) );
			break;
		}

		case MODEL_TYPE_LIGHT:
			_renderActor = &NULLRenderActor;
			break;

      case MODEL_TYPE_MATTE:
         if ( GetMeshBlockPtr()->MatteType == MATTE_TYPE_MESH )
         {
            // A Mesh matte is an ordinary mesh; Level::RenderMeshMattes draws it.
            AssertMsg(GetMeshName(), *this << ": a Mesh matte needs a Mesh Name");
            packedAssetID assetID( GetMeshName() );
            binistream binis = theLevel->GetAssetManager().GetAssetStream(assetID);
            assert(binis.good());
            _renderActor = new (memory) RenderActor3DAnimates(memory,binis,assetID.ID(), GameGfxCallbacks(theLevel->GetAssetManager()));
            break;
         }
         {
            packedAssetID tiles( GetMeshBlockPtr()->Tiles);
            assert(tiles.ValidAssetID());
            GameGfxCallbacks ggcb(theLevel->GetAssetManager());
            _renderActor = new (memory) RenderActorMatte( memory, *GetMeshBlockPtr(), tiles.ID(), theLevel->GetAssetManager(), ggcb);
            break;
         }

		case MODEL_TYPE_EMITTER:
		{
			Emitter::EmitterParameters ep;
			ep.nParticles = GetMeshBlockPtr()->nParticles;
			ep.generationType = GetMeshBlockPtr()->generationType;
			ep.period = GetMeshBlockPtr()->Getperiod();
			ep.startDelay = GetMeshBlockPtr()->GettimeDelay();
			ep.yArc = GetMeshBlockPtr()->GetyArc();
			ep.zArc = GetMeshBlockPtr()->GetzArc();
			ep.initialSphereRadius = GetMeshBlockPtr()->GetinitialSphereRadius();
			ep.sphereExpansionRate = GetMeshBlockPtr()->GetsphereExpansionRate();
			ep.position = _physicalAttributes.Position();
			ep.rotation = _physicalAttributes.Rotation();

			Emitter::ParticleParameters pp;
			pp.initialVelocity = GetMeshBlockPtr()->GetinitialVelocity();
			pp.initialRotation = Euler( Angle::Revolution( GetMeshBlockPtr()->GetinitialAngleA() ), Angle::Revolution( GetMeshBlockPtr()->GetinitialAngleB() ), Angle::Revolution( GetMeshBlockPtr()->GetinitialAngleC() ) );
			pp.deltaRotation = Euler( Angle::Revolution( GetMeshBlockPtr()->GetdeltaAngleA() ), Angle::Revolution( GetMeshBlockPtr()->GetdeltaAngleB() ), Angle::Revolution( GetMeshBlockPtr()->GetdeltaAngleC() ) );
			pp.lifeTime = GetMeshBlockPtr()->GetlifeTime();
			pp.initialAlpha = GetMeshBlockPtr()->GetinitialAlpha();
			pp.alphaDecrement = GetMeshBlockPtr()->GetalphaDecrement();
			//pp.templateObject = GetMeshBlockPtr()->

			packedAssetID assetID( GetMeshName() );
			DBSTREAM3( casset << "lookup up asset stream for asset id " << assetID << std::endl; )
			binistream binis = theLevel->GetAssetManager().GetAssetStream( assetID);
			assert( binis.good() );


         GameGfxCallbacks ggcb(theLevel->GetAssetManager());
			pp.templateObject = new ( memory ) RenderObject3D( memory, binis , assetID.ID(), ggcb );
			assert( ValidPtr( pp.templateObject ) );

			//_renderActor = &NULLRenderActor;
			_renderActor = new ( memory ) RenderActorEmitter( memory, *GetMeshBlockPtr(), ep, pp, theLevel->LevelClock() );
			break;
		}

		default:
			assert(0);
	}

	assert(ValidPtr(_renderActor));
	_renderActor->Validate();
	DBSTREAM3(casset << "BindAssets: actor:" << *this << ",now has a renderActor =" << _renderActor << std::endl; )

	// Push the OAS-authored per-actor render scale (_scaleX/Y/Z, read in the ctor)
	// into the freshly-bound RenderActor3D. Previously ONLY the EMAILBOX_X/Y/Z_SCALE
	// mailbox path (below) called SetActorScale, so a load-time Scale field rendered
	// unit-sized while its scaled BOX3 made collision correct — wide shared-unit-box
	// statplats (the SMB tree-tops / platforms / staircases that carry size as Scale
	// instead of baked verts) drew as 1-tile cubes. No-op for identity scale, so
	// pre-scale levels are unchanged. (Axis-aligned boxes only; non-uniform scale on a
	// rotated actor would shear — same caveat as the mailbox path.)
	_renderActor->SetActorScale(Vector3(_scaleX, _scaleY, _scaleZ));
    if (GetMeshBlockPtr()->ModelType == MODEL_TYPE_MESH) {
        if (const auto* mesh = _renderActor->GetRenderObject()) {
            for (int i=0;i<mesh->GetMaterialCount();++i)
                if (mesh->GetMaterial(i).Shader().code == wfshader::EMIS) theLevel->RegisterEmission();
            _renderActor->SetLocalLighting(_emissionScale, _receiveLocal);
            _renderActor->SetPhong(_phong);
        }
    }

#ifdef PHYSICS_ENGINE_JOLT
	// For StatPlat mesh actors and anchored Generator mesh actors: replace the
	// constructor's box-body placeholder with a trimesh body now that the
	// room's asset slot is loaded.
	if ((_nonStatPlat == &_statPlatData ||
	     (kind() == Actor::Generator_KIND && GetMovementBlockPtr()->Mobility == MOBILITY_ANCHORED)) &&
	    GetMeshBlockPtr()->ModelType == MODEL_TYPE_MESH && GetMeshName() != 0)
	{
		packedAssetID meshID(GetMeshName());
		binistream meshBinis = theLevel->GetAssetManager().GetAssetStream(meshID);
		if (meshBinis.good())
		{
			IFFChunkIter meshIter(meshBinis);
			if (meshIter.GetChunkID().ID() == IFFTAG('M','O','D','L'))
			{
				std::vector<JoltMeshVertex> jverts;
				std::vector<JoltMeshFace>   jfaces;
				while (meshIter.BytesLeft() > 0)
				{
					IFFChunkIter* chunk = meshIter.GetChunkIter(HALScratchLmalloc);
					if (chunk->GetChunkID().ID() == IFFTAG('V','R','T','X'))
					{
						int count = chunk->Size() / (int)sizeof(Vertex3DOnDisk);
						for (int i = 0; i < count; ++i)
						{
							Vertex3DOnDisk v;
							chunk->ReadBytes(&v, sizeof(v));
							jverts.push_back({(float)v.x / 65536.0f,
							                  (float)v.y / 65536.0f,
							                  (float)v.z / 65536.0f});
						}
					}
					else if (chunk->GetChunkID().ID() == IFFTAG('F','A','C','E'))
					{
						int count = chunk->Size() / (int)sizeof(_TriFaceOnDisk);
						for (int i = 0; i < count; ++i)
						{
							_TriFaceOnDisk f;
							chunk->ReadBytes(&f, sizeof(f));
							jfaces.push_back({(uint32_t)f.v1Index,
							                  (uint32_t)f.v2Index,
							                  (uint32_t)f.v3Index});
						}
					}
					MEMORY_DELETE(HALScratchLmalloc, chunk, IFFChunkIter);
				}
				if (!jverts.empty() && !jfaces.empty()) {
					_physicalAttributes.JoltMakeStaticMesh(
						jverts.data(), (int)jverts.size(),
						jfaces.data(), (int)jfaces.size());
					JoltBodySetActor(_physicalAttributes.JoltBodyID(), this);
				}
			}
		}
	}
	if (IsRagdoll())
	{
		MakeRagdoll();
		ShowRagdoll();
	}
	if (theLevel->HasRigidBodies())
		SupportRigidBodies(kind());	// the new body needs its surface again
#endif

}

#ifdef PHYSICS_ENGINE_JOLT
//============================================================================
// Bad level data, not a programming error, so it stops every build: assert()
// is compiled out of Release. movecam.cc does the same for camera targets.

static void
RequireBody(bool ok, const Actor& actor, const char* problem)
{
	if ( ok )
		return;
	char message[160];
	snprintf( message, sizeof(message), "Actor %d: %s", int(actor.GetActorIndex()), problem );
	std::fprintf( stderr, "%s\n", message );
	_sys_assert( 0, message, __FILE__, __LINE__ );
}

//============================================================================
// A ragdoll's rig is a RAGD chunk in its mesh, so its bodies wait for the mesh.
// They then live as long as the actor, also while its room is not loaded.

bool
Actor::IsRagdoll() const
{
	return _nonStatPlat != &_statPlatData && GetMovementBlockPtr()->Mobility == MOBILITY_RAGDOLL;
}

void
Actor::MakeRagdoll()
{
	if ( _physicalAttributes.JoltRigidID() != kJoltInvalidBodyID )
		return;
	RequireBody( GetMeshBlockPtr()->ModelType == MODEL_TYPE_MESH && GetMeshName() != 0, *this, "a ragdoll needs a mesh" );
	std::vector<uint8_t> rig;
	if ( !JoltRagdollHasRig( GetMeshName() ) )
	{
		packedAssetID meshID( GetMeshName() );
		binistream mesh = theLevel->GetAssetManager().GetAssetStream( meshID );
		RequireBody( mesh.good(), *this, "a ragdoll needs a mesh" );
		IFFChunkIter model( mesh );
		while ( rig.empty() && model.BytesLeft() > 0 )
		{
			IFFChunkIter* chunk = model.GetChunkIter( HALScratchLmalloc );
			if ( chunk->GetChunkID().ID() == IFFTAG('R','A','G','D') )
			{
				rig.resize( chunk->BytesLeft() );
				if ( !rig.empty() ) chunk->ReadBytes( rig.data(), int(rig.size()) );
			}
			MEMORY_DELETE( HALScratchLmalloc, chunk, IFFChunkIter );
		}
		RequireBody( !rig.empty(), *this, "a ragdoll's mesh needs a rig (RAGD)" );
	}
	const char* problem = _physicalAttributes.JoltMakeRagdoll( GetMeshName(), rig.data(), rig.size(),
		GetMovementBlockPtr()->GetSurfaceFriction().AsFloat(), GetMovementBlockPtr()->GetVerticalElasticity().AsFloat() );
	RequireBody( !problem, *this, problem );
	JoltBodySetActor( _physicalAttributes.JoltRigidID(), this );
	theLevel->StartRigidBodies();
}

void
Actor::ShowRagdoll()
{
	JoltJoint solved[kJoltRagdollMaxParts];
	const int count = JoltRagdollGetJoints( _physicalAttributes.JoltRigidID(), solved );
	if ( !count || !AssetsBound() )
		return;
	wf_render::JointTransform joints[kJoltRagdollMaxParts];
	for ( int i = 0; i < count; ++i )
		for ( int k = 0; k < 3; ++k )
		{
			for ( int axis = 0; axis < 3; ++axis )
				joints[i].columns[axis][k] = solved[i].columns[axis][k];
			joints[i].translation[k] = solved[i].translation[k];
		}
	RequireBody( _renderActor->DeformJoints( joints, count ) == DeformStatus::Ok, *this, "a ragdoll's mesh needs one POSE joint for each rig part" );
}

//============================================================================
// Once a level holds a rigid body, its platforms need bodies of their own to
// push and carry it. Levels without one keep their Jolt world as it was.

void
Actor::SupportRigidBodies(int type)
{
	const int mobility = GetMovementBlockPtr()->Mobility;
	if ( _physicalAttributes.JoltBodyID() == kJoltInvalidBodyID && type == Actor::Platform_KIND &&
	     ( mobility == MOBILITY_ANCHORED || mobility == MOBILITY_PATH ) )
	{
		_physicalAttributes.JoltMakeKinematic();
		RequireBody( _physicalAttributes.JoltBodyID() != kJoltInvalidBodyID, *this, "no room left in the physics world" );
		JoltBodySetActor( _physicalAttributes.JoltBodyID(), this );
	}
	// Elasticity comes from the rigid body alone; Jolt uses the larger of the two.
	JoltBodySetSurface( _physicalAttributes.JoltBodyID(), GetMovementBlockPtr()->GetSurfaceFriction().AsFloat(), 0.0f );
}
#endif

//============================================================================

void
Actor::UnBindAssets()
{
	DBSTREAM3(casset << " UnBindAssets: actor:" << *this << ",has a renderActor =" << _renderActor << std::endl; )
	if(_renderActor && _renderActor != &NULLRenderActor)
		_renderActor->~RenderActor();
	_renderActor = NULL;
	delete _meshMemory;
	_meshMemory = nullptr;
	DBSTREAM3(casset << " UnBindAssets: done" << std::endl; )
}

//==============================================================================
// a few helper functions to make PhysicalAttributes construction from disk data easier

Vector3
OODPosition(const SObjectStartupData* startupData)
{
	const _ObjectOnDisk* objdata = startupData->objectData;
   return Vector3( Scalar::FromFixed32( objdata->x ), Scalar::FromFixed32( objdata->y ), Scalar::FromFixed32( objdata->z ) );
}

Euler
OODRotation(const SObjectStartupData* startupData)
{
	const _ObjectOnDisk* objdata = startupData->objectData;
   return Euler(
      Angle::Revolution(Scalar(0,objdata->rotation.a)),
      Angle::Revolution(Scalar(0,objdata->rotation.b)),
      Angle::Revolution(Scalar(0,objdata->rotation.c))
   );
}

Vector3
OODMin(const SObjectStartupData* startupData)
{
   const struct _CollisionRectOnDisk* cod =  &startupData->objectData->coarse;
   return Vector3( 
      Scalar::FromFixed32( cod->minX ), 
      Scalar::FromFixed32( cod->minY ), 
      Scalar::FromFixed32( cod->minZ ) 
   );
}

Vector3
OODMax(const SObjectStartupData* startupData)
{
   const struct _CollisionRectOnDisk* cod =  &startupData->objectData->coarse;
   return Vector3( 
      Scalar::FromFixed32( cod->maxX ), 
      Scalar::FromFixed32( cod->maxY ), 
      Scalar::FromFixed32( cod->maxZ ) 
   );
}

//==============================================================================

const Actor::NonStatPlatData Actor::_statPlatData(NULL,NULL);

Actor::Actor( const SObjectStartupData* startupData ) : 
   MovementObject( startupData, (void*)( startupData->objectData + 1 ),*startupData->commonBlock,theLevel->LevelClock()),
	_physicalAttributes( 
                           OODPosition(startupData),
                           OODRotation(startupData),
                           OODMin(startupData),
                           OODMax(startupData),
									GetCommonBlockPtr()->GetslopeA(),
									GetCommonBlockPtr()->GetslopeB(),
									GetCommonBlockPtr()->GetslopeC(),
									GetCommonBlockPtr()->GetslopeD()),
    _mailboxes(*this, EMAILBOX_LOCAL_START,GetCommonBlockPtr()->NumberOfLocalMailboxes,startupData->mailboxes)
{
	DBSTREAM3( cactor << "Actor::Actor:" << std::endl; )
    DBSTREAM3( fprintf(stderr, "[Actor] idx=%d class=%d commonOff=%d NumberOfLocalMailboxes=%d\n",
        startupData->idxActor,
        startupData->objectData ? ((int16*)startupData->objectData)[0] : -1,
        (int)((_Actor*)_oadData)->commonPageOffset,
        GetCommonBlockPtr()->NumberOfLocalMailboxes); )
	assert( ValidPtr( startupData ) );
    assert(ValidPtr( startupData->mailboxes));
	assert( ValidPtr( _oadData ) );

	_idxActor = startupData->idxActor;
	wfdiag::ActorCreated(this);

	const _ObjectOnDisk* objdata = startupData->objectData;
	assert( ValidPtr( objdata ) );

	_physicalAttributes.SetPredictedPosition( _physicalAttributes.Position() );
	_physicalAttributes.Validate();

#if DO_TEST_CODE
	// --debug-print-actors: one-shot per-actor line for cross-referencing WF
	// actor indices with bridge {"op":"state","idx":N} events. Off by default;
	// the bridge prints WF actor idx, not Jolt body id / character handle (see
	// docs/level-building.md "Identifier spaces"). Skipping kind() here — it's
	// virtual and unsafe to call from the Actor base constructor (subclass
	// vtable not yet installed); mesh + mobility + pos are enough to ID in
	// practice. Guarded by DO_TEST_CODE so the whole block (and the global)
	// disappear from safe-fast/release/final/console builds — see
	// docs/compile-time-switches.md.
	{
		extern int gDebugPrintActors;
		if (gDebugPrintActors)
		{
			static const char* kMobilityNames[] = {"Anchored","Physics","Path","Camera","Follow","Vehicle","Rigid box","Rigid ball","Ragdoll"};
			int mob = GetMovementBlockPtr()->Mobility;
			const char* mobStr = (mob >= 0 && mob < MOBILITY_MAX) ? kMobilityNames[mob] : "?";
			const char* meshStr = "(none)";
			int32 meshID = GetMeshName();
			if (meshID != 0) {
				const char* nm = theLevel->GetAssetManager().LookupAssetName(packedAssetID(meshID));
				meshStr = nm ? nm : "(unresolved)";
			}
			const Vector3& p = _physicalAttributes.Position();
			std::fprintf(stderr,
				"actor idx=%d mesh=%s mobility=%s pos=(%.2f,%.2f,%.2f)\n",
				_idxActor, meshStr, mobStr,
				p.X().AsFloat(), p.Y().AsFloat(), p.Z().AsFloat());
		}
	}
#endif // DO_TEST_CODE

	_lastVisibility = false;
	_visibility = false;

	_renderActor = NULL;

	// Per-actor non-uniform render scale: read from OAS (existing-but-
	// previously-unread x_scale/y_scale/z_scale fields). Default to 1.0
	// when the OAS value is zero (which is what every level currently
	// authors, since no level has explicitly set these). Mutable per-frame
	// via EMAILBOX_X/Y/Z_SCALE; consumed in RenderActor3D::Render().
	{
		const Scalar oadX = Scalar::FromFixed32(objdata->x_scale);
		const Scalar oadY = Scalar::FromFixed32(objdata->y_scale);
		const Scalar oadZ = Scalar::FromFixed32(objdata->z_scale);
		_scaleX = (oadX == Scalar::zero) ? Scalar::one : oadX;
		_scaleY = (oadY == Scalar::zero) ? Scalar::one : oadY;
		_scaleZ = (oadZ == Scalar::zero) ? Scalar::one : oadZ;
	}

    // Graphics assets may be evicted while this actor and its mailbox values live on.
    const auto* meshDefaults = GetMeshBlockPtr();
    if (meshDefaults->ModelType == MODEL_TYPE_MESH) {
        _emissionScale = meshDefaults->GetEmissionscale().AsFloat();
        _receiveLocal = meshDefaults->Receivelocallight != 0;
    }

	_lastColliderIdx     = 0;
	_lastCollisionNormal = Vector3::zero;

	DBSTREAM3( cactor << "Created new Actor #" << _idxActor );
	DBSTREAM3( cactor << ", Physical Attributes: " << std::endl );
	DBSTREAM3( cactor << _physicalAttributes << std::endl; )

	// non-statplat data
	if ( objdata->type == Actor::StatPlat_KIND )
	{
		_nonStatPlat = const_cast<NonStatPlatData*>( &_statPlatData );

        assert( ValidPtr( GetCommonBlockPtr() ) );
		AssertMsg( GetCommonBlockPtr()->Script == -1, *this << " -- No scripts allowed on StatPlat's" );
		AssertMsg( !GetCommonBlockPtr()->ScriptControlsInput, *this <<" -- No scripts [and therefore no Script Controls Input] on StatPlat's" );
		AssertMsg( GetCommonBlockPtr()->NumberOfLocalMailboxes == 0, *this << " -- No local mailboxes allowed on StatPlat's" );
		AssertMsg( GetMovementBlockPtr()->Mobility == MOBILITY_ANCHORED, *this << " -- StatPlat's must be anchored -- Mobility is " << GetMovementBlockPtr()->Mobility );
#ifdef PHYSICS_ENGINE_JOLT
		// Create a box body as a placeholder; BindAssets() will replace it
		// with a trimesh body for MODEL_TYPE_MESH actors once the room's
		// asset slot is available.
		_physicalAttributes.JoltMakeStatic();
		JoltBodySetActor(_physicalAttributes.JoltBodyID(), this);
#endif
	}
	else
	{
      assert(ValidPtr(GetMovementBlockPtr()));
		_nonStatPlat = new (theLevel->GetMemory()) NonStatPlatData(startupData->messagePortMemPool,GetMovementBlockPtr());
		assert( ValidPtr( _nonStatPlat ) );

      _nonStatPlat->_animManager = NULL;

		_nonStatPlat->_hitPoints = Scalar( GetCommonBlockPtr()->Gethp() );
		_nonStatPlat->_shield = NULL;

		_InitInput( startupData );
		_InitScript( startupData );

#pragma message( __FILE__ ": probably should have movepath handler initializer do this" )
		if ( GetMovementBlockPtr()->Mobility == MOBILITY_PATH )
		{
			DBSTREAM3( cactor << "  Has path data" << std::endl; )
			assert( ValidPtr( _path ) );
			setCurrentPos( _path->Position(theLevel->LevelClock().Current()) );
		}

		_nonStatPlat->_animManager = &AnimationManagerNull::theAnimationManagerNull;

      if( GetMovementBlockPtr()->Mobility == MOBILITY_PHYSICS)
      {
         // kts this is lame, there should be no connection between movement and animation (and it should be possible for a follow or pathed object to animate)
         _nonStatPlat->_animManager = new (theLevel->GetMemory()) AnimationManagerActual;
         assert(ValidPtr(_nonStatPlat->_animManager));
#ifdef PHYSICS_ENGINE_JOLT
         // PHYSICS actors are driven by CharacterVirtual — replaces the kinematic body.
         _physicalAttributes.JoltMakeCharacter();
         JoltCharacterSetActor(_physicalAttributes.JoltCharacterID(), this);
#endif
      }

#ifdef PHYSICS_ENGINE_JOLT
		const int mobility = GetMovementBlockPtr()->Mobility;
		if ( mobility == MOBILITY_RIGID_BOX || mobility == MOBILITY_RIGID_BALL )
		{
			RequireBody( GetMovementBlockPtr()->GetMass() > Scalar::zero, *this, "a rigid body needs a Mass above zero" );
			const Vector3 size = _physicalAttributes.GetColSpace().UnExpMax() - _physicalAttributes.GetColSpace().UnExpMin();
			RequireBody( size.X() > Scalar::zero && size.Y() > Scalar::zero && size.Z() > Scalar::zero, *this, "a rigid body needs a box with a size" );
			_physicalAttributes.JoltMakeRigid( {
				mobility == MOBILITY_RIGID_BALL ? JoltShape::Ball : JoltShape::Box,
				GetMovementBlockPtr()->GetMass().AsFloat(),
				GetMovementBlockPtr()->GetSurfaceFriction().AsFloat(),
				GetMovementBlockPtr()->GetVerticalElasticity().AsFloat() } );
			RequireBody( _physicalAttributes.JoltRigidID() != kJoltInvalidBodyID, *this, "no room left in the physics world" );
			JoltBodySetActor( _physicalAttributes.JoltRigidID(), this );
			theLevel->StartRigidBodies();
		}
#endif

		// setup the tools
		const _Toolset* pToolset = GetToolsetBlockPtr();
		assert( ValidPtr( pToolset ) );
		int* pidxTools = (int*)( &pToolset->ToolA );
		assert( ValidPtr( pidxTools ) );

		_nonStatPlat->_nTools = 0;
		for ( int idxTool=0; idxTool<_MAX_TOOLS; ++idxTool )
		{
			if ( pidxTools[ idxTool ] != -1 )
				++_nonStatPlat->_nTools;
		}

#ifdef PHYSICS_ENGINE_JOLT
		// Anchored Generator actors with a mesh (block-IS-generator pattern) need
		// a static Jolt body so JoltContactDispatch can find them and populate
		// the block's per-actor collision mailboxes. BindAssets() replaces this
		// box placeholder with a trimesh body once the mesh IFF is loaded.
		if (objdata->type == Actor::Generator_KIND &&
		    GetMovementBlockPtr()->Mobility == MOBILITY_ANCHORED &&
		    GetMeshBlockPtr()->ModelType == MODEL_TYPE_MESH)
		{
			_physicalAttributes.JoltMakeStatic();
			JoltBodySetActor(_physicalAttributes.JoltBodyID(), this);
		}
#endif
	}

	AssertMsg( _nonStatPlat->_hitPoints > Scalar::zero, *this << " has an invalid hit point setting of " << _nonStatPlat->_hitPoints );

#ifdef PHYSICS_ENGINE_JOLT
	if ( theLevel->HasRigidBodies() )
		SupportRigidBodies( objdata->type );	// kind() is not callable in a constructor
#endif

   assert( ValidPtr( GetMeshBlockPtr() ) );
   if(
      GetMeshName()
      &&
      (
         GetMeshBlockPtr()->ModelType == MODEL_TYPE_SCARECROW
         || GetMeshBlockPtr()->ModelType == MODEL_TYPE_MESH
      )
   )
   AssertMsg( ( GetMeshBlockPtr()->ModelType == MODEL_TYPE_BOX )
//		|| ( GetMeshBlockPtr()->ModelType == MODEL_TYPE_NONE )
   || ( GetMeshBlockPtr()->ModelType == MODEL_TYPE_SCARECROW )
   || ( GetMeshBlockPtr()->ModelType == MODEL_TYPE_MESH ),
   *this );
	DBSTREAM3( cactor << "Actor::Actor: Done" << std::endl; )
}

//==============================================================================

Actor::~Actor()
{
	wfdiag::ActorDeleted(this);
	DBSTREAM3( cactor << "Actor destructor" << std::endl; )

	DBSTREAM3( cactor << "Actor destructor: unloading assets" << std::endl; )
	UnBindAssets();
	DBSTREAM3( cactor << "Actor destructor: unlinking tools" << std::endl; )

	assert( ValidPtr( _nonStatPlat->_animManager ) );
#pragma message( __FILE__ ": should override delete for this class and move this if in it -- clients can then just use delete _nonStatPlat->_animManager" )
	// delete this Actor's instance of AnimManager, unless it's using the global NullAnimManager
	if ( _nonStatPlat->_animManager != &AnimationManagerNull::theAnimationManagerNull )
	{
		DBSTREAM3( cactor << "Actor " << _idxActor << " destructor: deleting animManager" << std::endl; )
		assert( ValidPtr(_nonStatPlat->_animManager) );
		MEMORY_DELETE( theLevel->GetMemory(), _nonStatPlat->_animManager, AnimationManager);
	}

	// if there is a model attached to the root, make sure to get rid of it
	// (typically this is a VisualBox)

	DBSTREAM3( cactor << "Actor destructor: delete coarse space" << std::endl; )

	DBSTREAM3( cactor << "Actor destructor: Cleaning out MsgPort queue" << std::endl; )
	int16 msgType;
   char msgData[msgDataSize];

	while ( GetMsgPort().GetMsg( msgType, &msgData, msgDataSize ) )
		;

    // The arena returning its backing bytes is not a substitute for these
    // destructors: NonStatPlatData owns movement state and a message port.
    if(_nonStatPlat != &_statPlatData){
        if(_nonStatPlat->_inputScript){
            // QInputDigital owns and destroys its InputScript.
            MEMORY_DELETE(theLevel->GetMemory(),_nonStatPlat->_input,QInputDigital);
            _nonStatPlat->_input=nullptr;
            _nonStatPlat->_inputScript=nullptr;
        }
        MEMORY_DELETE(theLevel->GetMemory(),_nonStatPlat,NonStatPlatData);
        _nonStatPlat=nullptr;
    }
	DBSTREAM3( cactor << "Actor destructor done" << std::endl; )
}

//==============================================================================

void
Actor::predictPosition(const Clock& currentTime)
{
    AssertMsg( _nonStatPlat->_input, *this );
   _nonStatPlat->_movementManager.predictPosition(*this,currentTime,theLevel->GetObjectList());
}

//==============================================================================

bool
Actor::isVisible() const
{
	assert(ValidPtr(GetMeshBlockPtr()));
	return GetMailboxes().ReadMailbox( GetMeshBlockPtr()->VisibilityMailbox ).AsBool();
}

//==============================================================================

void
Actor::update()
{
	DBSTREAM1( cactor << "Actor::update" << std::endl; )
#ifdef PHYSICS_ENGINE_JOLT
	if ( IsRagdoll() )
		ShowRagdoll();
#endif

   assert(GetPhysicalAttributes().HasRunPredictPosition());

#if 0
#if SHADOW
	if ( !_hasGeneratedShadow )
	{	// Initialize shadow if requested
		int32 idShadow = GetShadowPageBlockPtr()->ShadowObjectTemplate;
		if ( idShadow > 0  )
		{	// Create shadow
			Actor* pCreatedActor = theLevel->ConstructTemplateObject(idShadow,_idxActor);
//			const SObjectStartupData* startupData = theLevel->FindTemplateObjectData( idShadow );
//			assert( ValidPtr( startupData ) );
//			Actor* pCreatedActor = ConstructTemplateObject( startupData->objectData->type, startupData );
			assert( pCreatedActor->kind() == Shadow_KIND );
			Shadow* _pShadow = (Shadow*)pCreatedActor;
			assert( ValidPtr( _pShadow ) );
			_pShadow->SetShadowedObject( _idxActor );
			theLevel->AddObject( _pShadow );
			_hasGeneratedShadow = true;
		}
	}
#endif
#endif
    char msgData[msgDataSize];
	while( GetMsgPort().GetMsgByType( MsgPort::DELTA_HEALTH, &msgData,  msgDataSize) )
	{
		AssertMsg( *(int32*)&msgData, "Unexpected delta health of zero in " << *this << std::endl );
		if ( _nonStatPlat->_hitPoints != INDESTRUCTIBLE_HP )
			deltaHealth( Scalar( *(Scalar*)&msgData) );
	}

#pragma message( __FILE__ ": should we do mailboxes and/or messages for sound effects?" )
//	while( GetMsgPort().GetMsgByType( MsgPort::PLAY_SOUND_EFFECT, msgData ) )
//  	{
//		DBSTREAM1( cdebug << "Playing sound # " << msgData << std::endl; )
//	}

//	cerror << "actor::update: ran actor #" << theLevel->GetActorIndex(this) << std::endl;
	_nonStatPlat->_movementManager.update( *this, theLevel->GetObjectList() );

	// kts added 1/3/97 3:06PM
	AssertMsg( ValidPtr(_nonStatPlat->_animManager), "Actor #" << _idxActor << ": _animManager = " << _nonStatPlat->_animManager );
   assert(theLevel);

   BaseObjectIteratorWrapper objectIter = theLevel->GetActiveRooms().GetObjectIter(ROOM_OBJECT_LIST_COLLIDE);
   
   assert(ValidPtr(_nonStatPlat));
	_nonStatPlat->_animManager->UpdateAnimation(_renderActor, *GetInputDevice(),*this,objectIter,_nonStatPlat->_movementManager.GetMovementHandlerData(),theLevel->LevelClock());

	// CamShot doesn't have anim (is this OK?  are there others?)
	assert( ValidPtr( GetMeshBlockPtr() ) );

	if ( _nonStatPlat->_nTools )
	{
		for ( int idxTool=0; idxTool < _MAX_TOOLS; ++idxTool )
		{
         assert( idxTool < _MAX_TOOLS );
			Tool* pTool = _nonStatPlat->_tool[ idxTool ];
			if ( pTool )
			{
				//cactor << "tool " << idxTool << " = " << *pTool << std::endl;
				pTool->trigger( *_nonStatPlat->_input );
			}
		}
	}

	if ( _nonStatPlat->_pScript )
	{
		DBSTREAM3( cactor << " executing script:" << _nonStatPlat->_pScript << std::endl; )
      // ScriptLanguage field removed from common.oad to restore layout compat
      // with pre-existing compiled levels.  Language selection moves to the
      // next Gap 4 iteration (Blender/levcomp-rs-driven path).
      // TEMP: hardcoded to 3 (Forth) for snowgoons Forth smoke test.
      theLevel->EvalScript(_nonStatPlat->_pScript,GetActorIndex(),3);
	}

//#if DEBUG
//	if ( !GetMsgPort().Empty() )
//		cerror << "Message hog is " << pLevel->GetActorIndex( this ) << std::endl;
//#endif
//	assert(GetMsgPort().Empty());
}

//==============================================================================

void
Actor::deltaHealth( Scalar nHealth )
{
	assert( nHealth != Scalar::zero );
	assert( _nonStatPlat->_hitPoints != INDESTRUCTIBLE_HP );
	if ( nHealth < Scalar::zero )
	{
		if ( _nonStatPlat->_shield )
		{
			if ( _nonStatPlat->_shield->isInvulnerable() )
				return;
			else if ( (*_nonStatPlat->_shield)() > 0 )
			{
				--(*_nonStatPlat->_shield);
				return;
			}
		}
	}

	_nonStatPlat->_hitPoints += nHealth;
	if ( _nonStatPlat->_hitPoints > Scalar::zero )
	{	// TO DO: Switch to the "taking damage" movement handler/animation
//		assert( ValidPtr( anim ) );
      assert(ValidPtr(_renderActor));
		_nonStatPlat->_animManager->SetAnimCycle(*_renderActor, AnimationManager::HIT_CHEST_SOFT,theLevel->LevelClock() );
		GetMovementManager().SetStunTime(SCALAR_CONSTANT(2.0),theLevel->LevelClock());				// be stunned for 2 seconds
//			anim->setAnimationCycle(Animation::PUSHED, theLevel->LevelClock().Current());
//			groundData->stunnedUntil = theLevel->getWallClock + GetMovementBlockPtr()->StunDuration;
	}
	else
	{
		assert( nHealth <= Scalar::zero );
		_nonStatPlat->_hitPoints = Scalar::zero;
		die();
	}
}

//==============================================================================

void
Actor::die()
{
	theLevel->GetMailboxes().WriteMailbox( GetCommonBlockPtr()->WriteToMailboxOnDeath, Scalar::one );

	// TO DO: Set to the "die" movement handler/animation
//	assert( ValidPtr( anim ) );
//	anim->SetAnimationCycle( _Animation::EXPLODE_FRONT );
   assert(ValidPtr(_renderActor));
	_nonStatPlat->_animManager->SetAnimCycle( *_renderActor, AnimationManager::EXPLODE_FRONT,theLevel->LevelClock() );
	theLevel->SetPendingRemove( this );
}

//==============================================================================

void
Actor::reset()
{
	_InitShadow();
	_InitTools();
}

//============================================================================

bool
Actor::CanRender() const
{
	assert( ValidPtr( GetMeshBlockPtr() ) );

#if defined(SHOW_COLLISION_AS_BOXES)
	return( 1 );
#else
	return( GetMeshBlockPtr()->ModelType != MODEL_TYPE_NONE );
#endif
}

//==============================================================================

bool
Actor::CanUpdate() const
{
	//return !IsActivationBox();
	return true;
}

//==============================================================================

bool
Actor::CanCollide() const
{
   const _Movement* movementBloc = GetMovementBlockPtr();
   assert(ValidPtr(movementBloc));
   return( collisionTable[kind()] && movementBloc->Mass > Scalar::zero );
}

//==============================================================================

bool
Actor::IsLight() const
{
   return (kind() == BaseObject::Light_KIND);
}

//==============================================================================

bool 
Actor::IsActivationBox() const
{
   return (
      kind() == BaseObject::ActBox_KIND ||
      kind() == BaseObject::ActBoxOR_KIND
      );
}

//==============================================================================

void
Actor::StartFrame()
{
	DBSTREAM5( cflow << "Actor::StartFrame: " << *this << std::endl; )
	DBSTREAM5( cflow << "Actor::StartFrame: UpdateInput" << std::endl; )
	assert(ValidPtr(_nonStatPlat->_input));
	_nonStatPlat->_input->update();	// Moved this here so that both PredictPosition() and Update()
						// agree about isPressed vs. justPressed

	// Clear collision freshness signal at the TOP of the frame. The frame
	// ordering (level.cc Level::update) is:
	//   StartFrame → JoltWorldStep + DetectCollision (Collision() fires here,
	//   sets _lastColliderIdx) → UpdatePhysics (script runs, reads the value).
	// Clearing in Actor::update() (where the original NUM_COLLISIONS stub
	// lived) would wipe the value before the script sees it.
	_lastColliderIdx = 0;
	DBSTREAM5( cflow << "Actor::StartFrame: done" << std::endl; )
}

//==============================================================================
// If the handle exists, true is returned and dest is filled with the location
// of a handle relative to the root of the Actor (currently this is placed at
// the center of the collision box).  Otherwise, false is returned.

bool
Actor::LocalHandleLocation( HandleID id, Vector3& dest ) const
{
	return _renderActor->GetHandle(id, dest);
}

//==============================================================================
// If the handle exists, true is returned and dest is filled with the location
// of a handle in global coordinates (the coordinate frame of the level).
// Otherwise, false is returned.

bool
Actor::GlobalHandleLocation( HandleID id, Vector3& dest ) const
{
	bool bHandleFound;
	if ( bHandleFound = _renderActor->GetHandle(id, dest) )
		dest += currentPos();

	return bHandleFound;
}

//==============================================================================

void
Actor::spawnPoof() const
{
	if ( GetCommonBlockPtr()->Poof != - 1)
	{
		DBSTREAM3(cactor << "Spawning poof "; )

		Actor* createdObject = theLevel->ConstructTemplateObject( GetCommonBlockPtr()->Poof, _idxActor );
		assert( ValidPtr( createdObject ) );

		DBSTREAM3(cactor << "at position " << currentPos() << std::endl; )

//		theLevel->AddObject( createdObject, currentPos() );
		theLevel->AddObject( createdObject, GetPredictedPosition() );
		createdObject->GetWritablePhysicalAttributes().SetRotation(_physicalAttributes.Rotation());
	}
}

//==============================================================================

Scalar
Actor::GetDistanceTo( const Actor *actor ) const
{
	assert( ValidPtr( actor) );

	Vector3 myPos( currentPos() );
	Vector3 hisPos( actor->currentPos() );

	// find ABS deltas
	Scalar maxC( (hisPos.X() - myPos.X()).Abs() );
	Scalar medC( (hisPos.Y() - myPos.Y()).Abs() );
	Scalar minC( (hisPos.Z() - myPos.Z()).Abs() );

	// Sort to find max (med and min need not be sorted)
	if (maxC < medC)
		maxC.Swap(medC);
	if (maxC < minC)
		maxC.Swap(minC);

	// return maxC + 1/4(medC) + 1/4(minC)
	medC += minC;	// combine med and min values (to only divide once)
	return (maxC + ((medC + minC) / SCALAR_CONSTANT(4) ));
#pragma message ("KTS: use the distance function in vector3 instead!")
}

//==============================================================================

int32
Actor::getPower() const
{
	assert(ValidPtr(_nonStatPlat->_shield));
	return( (*_nonStatPlat->_shield)() );
}

//==============================================================================

#undef ERROR
#define ERROR( __msg__ )			{ DBSTREAM1( std::cerr << "ERROR: " << __msg__ << std::endl; ) sys_exit( -1); }
#undef UNIMPLEMENTED
#define UNIMPLEMENTED( __msg__ )	{ DBSTREAM1( std::cerr << "UNIMPLEMENTED: " << __msg__ << std::endl; ) sys_exit( -1 ); }

Scalar
Actor::ReadSystemMailbox( int boxnum ) const
{
  //  cerr << "read [" << boxnum << "]\t";
	assert( boxnum >= 0);
	assert( boxnum < 65536);		    // kts arbitrary

    RangeCheck(EMAILBOX_LOCAL_SYSTEM_START,boxnum,EMAILBOX_LOCAL_SYSTEM_MAX);

    assert( EMAILBOX_LOCAL_SYSTEM_START <= boxnum && boxnum < EMAILBOX_LOCAL_SYSTEM_MAX );
    switch ( boxnum )
    {
        case EMAILBOX_HITPOINTS:
            return _nonStatPlat->_hitPoints;

        case EMAILBOX_GOLD:
            return _nonStatPlat->_gold;

        case EMAILBOX_SHIELD:
            return Scalar( getPower(), 0 );

        case EMAILBOX_ALIVE:
            return Scalar::one;

        case EMAILBOX_ACTOR_INDEX:
            return Scalar( GetActorIndex(), 0 );

        case EMAILBOX_JOYSTICK_ARE_PRESSED:
            return Scalar( _nonStatPlat->_input->arePressed(), 0 );

        case EMAILBOX_JOYSTICK_JUST_PRESSED:
            return Scalar( _nonStatPlat->_input->justPressed(), 0 );

        case EMAILBOX_JOYSTICK_JUST_RELEASED:
            return Scalar( _nonStatPlat->_input->justReleased(), 0 );

        case EMAILBOX_X_POS:
            return currentPos().X();

        case EMAILBOX_Y_POS:
            return currentPos().Y();

        case EMAILBOX_Z_POS:
            return currentPos().Z();

        case EMAILBOX_ROTATION_A:
            return GetPhysicalAttributes().Rotation().GetA().AsRevolution();

        case EMAILBOX_ROTATION_B:
            return GetPhysicalAttributes().Rotation().GetB().AsRevolution();

        case EMAILBOX_ROTATION_C:
            return GetPhysicalAttributes().Rotation().GetC().AsRevolution();

        case EMAILBOX_DELTA_YAW:
        {
            UNIMPLEMENTED( "DELTA_YAW mailbox is write-only!" );
            return Scalar::zero;
        }

        case EMAILBOX_DELTA_PITCH:
        {
            UNIMPLEMENTED( "DELTA_PITCH mailbox is write-only!" );
            return Scalar::zero;
        }

        case EMAILBOX_DELTA_ROLL:
        {
            UNIMPLEMENTED( "DELTA_ROLL mailbox is write-only!" );
            return Scalar::zero;
        }

        case EMAILBOX_PHONG: return Scalar(_phong, 0);
        case EMAILBOX_EMISSION_SCALE: return Scalar::FromFloat(_emissionScale);
        case EMAILBOX_RECEIVE_LOCAL_LIGHT: return Scalar(_receiveLocal ? 1 : 0,0);
        case EMAILBOX_MATERIAL_OPACITY:
            return Scalar::zero; // write-only, as with material-color overrides
        case EMAILBOX_FACE_COLOR_TOP:
        case EMAILBOX_FACE_COLOR_LIT:
        case EMAILBOX_FACE_COLOR_SHADOW:
            // Per-face color overrides are write-only — the renderer reads them
            // through the actor's RenderObject3D, not through ReadMailbox. Return
            // 0 instead of asserting so the debug bridge's set_mailbox handler
            // (which reads old_val before writing for undo support) doesn't trip.
            return Scalar::zero;

        case EMAILBOX_X_SCALE:
            return _scaleX;
        case EMAILBOX_Y_SCALE:
            return _scaleY;
        case EMAILBOX_Z_SCALE:
            return _scaleZ;

        // Per-actor collision data — see Actor::Collision and Actor::Update.
        case EMAILBOX_COLLIDER_IDX:
            return Scalar(_lastColliderIdx, 0);
        case EMAILBOX_COLLISION_NORMAL_X:
            return _lastCollisionNormal.X();
        case EMAILBOX_COLLISION_NORMAL_Y:
            return _lastCollisionNormal.Y();
        case EMAILBOX_COLLISION_NORMAL_Z:
            return _lastCollisionNormal.Z();

        case EMAILBOX_KEYFRAME:
        {
#ifdef PHYSICS_ENGINE_JOLT
            if ( IsRagdoll() )
                return Scalar( int32( JoltRagdollGetPose( _physicalAttributes.JoltRigidID() ) ) );
#endif
            UNIMPLEMENTED( "read keyframe mailbox" );
            return Scalar::zero;
        }

     case EMAILBOX_ROOM:
        assert(0);                          // kts removed 11/4/2002 15:21:20 while removeing Actor's dependency on Rooms, do we even need this?
        return Scalar::zero;
            //return Scalar( GetRoom(), 0 );

        case EMAILBOX_SPEED:
            return GetPhysicalAttributes().LinVelocity().Length();

        case EMAILBOX_XSPEED:
            return GetPhysicalAttributes().LinVelocity().X();

        case EMAILBOX_YSPEED:
            return GetPhysicalAttributes().LinVelocity().Y();

        case EMAILBOX_ZSPEED:
            return GetPhysicalAttributes().LinVelocity().Z();

        case  EMAILBOX_GENERATOR:
        {
            assert( kind() == Actor::Missile_KIND);
            Missile* that = (Missile*)this;
            return Scalar( that->GetOwner(), 0 );
        }

        case EMAILBOX_KIND:
            return Scalar( kind(), 0 );

//			case EMAILBOX_ANIMATION_INDEX:
//				return _animationIndex;
//			case EMAILBOX_ANIMATION_DATA:
//			{
//				ValidatePtr( anim );
//				return long( anim->GetAnimationData( _animationIndex ) );
//				assert(EMAILBOX_ANIMATION_INDEX < 65536);			// kts temp
//				std::cout << "animation index = " << EMAILBOX_ANIMATION_INDEX << std::endl;
//				return long( anim->GetAnimationData( GetMailboxes().ReadMailbox(EMAILBOX_ANIMATION_INDEX) >> 16 ) );
//				return Scalar::zero;
//			}

        // Line-of-sight (vector vs. box collision checking)
        case EMAILBOX_LOS_RESULT:
        {
        assert(0);           // kts 11/4/2002 15:14:26 removing room references, if we want LineOfSight later uncomment this code and deal with the room references
        return Scalar::zero;
#if 0
            Vector3 endpoint2( _nonStatPlat->_localMailboxes[ EMAILBOX_LOS_X - EMAILBOX_LOCAL_USER_START ],
                               _nonStatPlat->_localMailboxes[ EMAILBOX_LOS_Y - EMAILBOX_LOCAL_USER_START ],
                               _nonStatPlat->_localMailboxes[ EMAILBOX_LOS_Z - EMAILBOX_LOCAL_USER_START ]);

            Actor* closestActor = NULL;

            //  Now check all renderable Actors in rooms 0, 1, and 2 for collision with the handle
            Room& theRoom = (Room&)theLevel->GetLevelRooms().GetRoom( GetRoom() );
            BaseObjectIteratorWrapper poIter = theRoom.GetCollisionIter();
            Actor* colActor;

            while ( !poIter.Empty() )
            {

                assert(IsActor(&(*poIter)));
                colActor = static_cast<Actor*>(&(*poIter));
                if ( colActor->CanRender() )
                {
                    const PhysicalAttributes& colAttr = colActor->GetPhysicalAttributes();
                    if ( colAttr.CheckCollision( endpoint2 ) )
                    {
                        // Is this Actor closest to endpoint2?
                        if ( (colActor->currentPos() - endpoint2).Length() < (closestActor->currentPos() - endpoint2).Length() )
                            closestActor = colActor;
                    }
                }
                ++poIter;
            }

            return closestActor ? Scalar( theLevel->GetObjectIndex( closestActor ), 0 ) : Scalar::zero;
#endif
        }

        case EMAILBOX_SOUND:
            return Scalar::zero;

        default:
                AssertMsg( 0, *this << "Actor::ReadSystemnMailbox(): Write-only local system mailbox " << boxnum << std::endl );
            return Scalar::zero;
    }

    assert(0);
    return Scalar::zero;
}

//=============================================================================

void
Actor::WriteSystemMailbox( int boxnum, Scalar value )
{
    RangeCheck(EMAILBOX_LOCAL_SYSTEM_START,boxnum,EMAILBOX_LOCAL_SYSTEM_MAX);

  //  cerr << "write-mailbox[" << boxnum << "]=[" << value << "]\t";
	DBSTREAM2( cmailbox << "local system mailbox " << boxnum << " set to " << value << std::endl; )

    switch ( boxnum )
    {
        case EMAILBOX_HITPOINTS:
            AssertMsg( _nonStatPlat->_hitPoints != INDESTRUCTIBLE_HP, "Attempted to modify hitpoints for " << *this << ", but is set to indestructible" );
            _nonStatPlat->_hitPoints = value;
            break;

        case EMAILBOX_GOLD:
            _nonStatPlat->_gold = value;
            break;

        case EMAILBOX_SHIELD:
            break;

        case EMAILBOX_ALIVE:
            if ( value == Scalar::zero )
                theLevel->SetPendingRemove( this );
            break;

        case EMAILBOX_ACTOR_INDEX:
            ERROR( "Cannot set \"actor index\" mailbox" );
            break;

        case EMAILBOX_JOYSTICK_ARE_PRESSED:
            assert( ValidPtr( _nonStatPlat->_input ) );
            assert( _nonStatPlat->_input != &theNullInputDigital );
            _nonStatPlat->_input->setButtons( joystickButtonsF( value.WholePart() ) );
            break;

        case EMAILBOX_JOYSTICK_JUST_PRESSED:
            ERROR( "Cannot set \"just pressed\" mailbox" );
            break;

        case EMAILBOX_JOYSTICK_JUST_RELEASED:
            ERROR( "Cannot set \"just released\" mailbox" );
            break;

        case EMAILBOX_X_POS:
        {
//					AssertMsg(GetMovementBlockPtr()->Mass == Scalar::zero, " in actor " << *this);			// can only move objects with no mass so we don't fuck up the physics system
            Vector3 tVect = _physicalAttributes.Position();
            tVect.SetX(value);
            _physicalAttributes.SetPosition(tVect);
            _physicalAttributes.SetPredictedPosition(tVect);
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltTeleport();
#endif
            theLevel->NotifyPositionWrite(*this);
            break;
        }
        case EMAILBOX_Y_POS:
        {
//					AssertMsg(GetMovementBlockPtr()->Mass == Scalar::zero, " in actor " << *this);			// can only move objects with no mass so we don't fuck up the physics system
            Vector3 tVect = _physicalAttributes.Position();
            tVect.SetY(value);
            _physicalAttributes.SetPosition(tVect);
            _physicalAttributes.SetPredictedPosition(tVect);
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltTeleport();
#endif
            theLevel->NotifyPositionWrite(*this);
            break;
        }
        case EMAILBOX_Z_POS:
        {
//					AssertMsg(GetMovementBlockPtr()->Mass == Scalar::zero, " in actor " << *this);			// can only move objects with no mass so we don't fuck up the physics system
            Vector3 tVect = _physicalAttributes.Position();
            tVect.SetZ(value);
            _physicalAttributes.SetPosition(tVect);
            _physicalAttributes.SetPredictedPosition(tVect);
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltTeleport();
#endif
            theLevel->NotifyPositionWrite(*this);
            break;
        }
        // Each axis write updates this actor's own rotation at once (revolutions).
        // These writes used to go into one static Euler shared by every actor,
        // applied only on a C write, so a lone A or B write leaked into whichever
        // actor wrote C next and never reached its own actor.
        case EMAILBOX_ROTATION_A:
        {
            Angle rot( Angle::Revolution( value ) );
            DBSTREAM4( cstats << "actor got rotation a of " << rot << std::endl; )
            Euler rotation = _physicalAttributes.Rotation();
            rotation.SetA(rot);
            _physicalAttributes.SetRotation( rotation );
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltPushRotation();
#endif
            break;
        }

        case EMAILBOX_ROTATION_B:
        {
            Angle rot( Angle::Revolution( value ) );
            DBSTREAM4( cstats << "actor got rotation b of " << rot << std::endl; )
            Euler rotation = _physicalAttributes.Rotation();
            rotation.SetB(rot);
            _physicalAttributes.SetRotation( rotation );
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltPushRotation();
#endif
            break;
        }

        case EMAILBOX_ROTATION_C:
        {
            Angle rot( Angle::Revolution( value ) );
            DBSTREAM4( cstats << "actor got rotation c of " << rot << std::endl; )
            Euler rotation = _physicalAttributes.Rotation();
            rotation.SetC(rot);
            _physicalAttributes.SetRotation( rotation );
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltPushRotation();
#endif
            break;
        }

        case EMAILBOX_DELTA_YAW:
        {
            Matrix34 localMatrix(_physicalAttributes.Rotation(), Vector3::zero);
            Vector3 lookUp( Vector3::unitZ * localMatrix );
            _physicalAttributes.RotateAboutAxis( lookUp, Angle::Revolution(value) );
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltPushRotation();
#endif
            break;
        }

        case EMAILBOX_DELTA_PITCH:
        {
            Matrix34 localMatrix(_physicalAttributes.Rotation(), Vector3::zero);
            Vector3 lookLeft( Vector3::unitY * localMatrix );
            _physicalAttributes.RotateAboutAxis( lookLeft, Angle::Revolution(value) );
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltPushRotation();
#endif
            break;
        }

        case EMAILBOX_DELTA_ROLL:
        {
            Matrix34 localMatrix(_physicalAttributes.Rotation(), Vector3::zero);
            Vector3 lookAt( Vector3::unitX * localMatrix );
            _physicalAttributes.RotateAboutAxis( lookAt, Angle::Revolution(value) );
#ifdef PHYSICS_ENGINE_JOLT
            _physicalAttributes.JoltPushRotation();
#endif
            break;
        }

        case EMAILBOX_KEYFRAME:
#ifdef PHYSICS_ENGINE_JOLT
            if ( IsRagdoll() )
            {
                RequireBody( JoltRagdollSetPose( _physicalAttributes.JoltRigidID(), int(std::lround(value.AsFloat())) ), *this, "its rig has no pose with that number" );
                ShowRagdoll();
                break;
            }
#endif
            UNIMPLEMENTED( "set keyframe" );
            break;

        case EMAILBOX_ROOM:
            ERROR( "Cannot set \"room\" mailbox" );
            break;

        case EMAILBOX_CD_TRACK:
        {
            break;
        }

    case EMAILBOX_XSPEED:
       {
          Vector3 linVelocity = _physicalAttributes.LinVelocity();
          linVelocity.SetX(value);
          _physicalAttributes.SetLinVelocity( linVelocity );
#ifdef PHYSICS_ENGINE_JOLT
          _physicalAttributes.JoltPushVelocity();
#endif
       }
            break;

    case EMAILBOX_YSPEED:
       {
          Vector3 linVelocity = _physicalAttributes.LinVelocity();
          linVelocity.SetY(value);
          _physicalAttributes.SetLinVelocity( linVelocity );
#ifdef PHYSICS_ENGINE_JOLT
          _physicalAttributes.JoltPushVelocity();
#endif

       }
            break;

    case EMAILBOX_ZSPEED:
       {
          Vector3 linVelocity = _physicalAttributes.LinVelocity();
          linVelocity.SetZ(value);
          _physicalAttributes.SetLinVelocity( linVelocity );
#ifdef PHYSICS_ENGINE_JOLT
          _physicalAttributes.JoltPushVelocity();
#endif
       }
            break;

    case EMAILBOX_PHONG:
        _phong = value.WholePart() == 2 ? 2 : int(value.AsBool());
        if (_renderActor && _renderActor != &NULLRenderActor)
            _renderActor->SetPhong(_phong);
        break;
    case EMAILBOX_EMISSION_SCALE:
    case EMAILBOX_RECEIVE_LOCAL_LIGHT:
        if (boxnum == EMAILBOX_EMISSION_SCALE) _emissionScale = std::clamp(value.AsFloat(),0.f,16.f);
        else _receiveLocal = value.AsBool();
        if (_renderActor && _renderActor != &NULLRenderActor)
            _renderActor->SetLocalLighting(_emissionScale, _receiveLocal);
        break;
    case EMAILBOX_MATERIAL_OPACITY:
        if (ValidPtr(_renderActor)) _renderActor->SetMaterialOpacity(0, value.AsFloat());
        break;
    case EMAILBOX_FACE_COLOR_TOP:
        case EMAILBOX_FACE_COLOR_LIT:
        case EMAILBOX_FACE_COLOR_SHADOW:
        {
            // Per-face material color override. Value = packed 24-bit RGB
            // (0xRRGGBB). Material index = mailbox enum offset (0/1/2).
            // Re-bakes the actor's RenderObject3D primitives with the new color.
            // No-op for actors without a RenderActor3D (default RenderActor base
            // SetMaterialColor is a no-op).
            // (qbert cube consolidation, 2026-05-10.)
            if (ValidPtr(_renderActor))
            {
                const int idx = boxnum - EMAILBOX_FACE_COLOR_TOP;
                const uint32 packed = (uint32)value.WholePart();
                Color color((uint8)((packed >> 16) & 0xFF),
                            (uint8)((packed >>  8) & 0xFF),
                            (uint8)( packed        & 0xFF));
                _renderActor->SetMaterialColor(idx, color);
            }
            break;
        }

        case EMAILBOX_X_SCALE:
        case EMAILBOX_Y_SCALE:
        case EMAILBOX_Z_SCALE:
        {
            // Per-actor non-uniform render scale. Cached on the Actor and
            // forwarded to RenderActor3D, which applies it in Render() via
            // column-multiply on the world matrix before draw. No-op on
            // actors without a RenderActor3D (default RenderActor base
            // SetActorScale is a no-op).
            // (qbert stretch-and-squash, 2026-05-10.)
            if (boxnum == EMAILBOX_X_SCALE) _scaleX = value;
            else if (boxnum == EMAILBOX_Y_SCALE) _scaleY = value;
            else                                  _scaleZ = value;
            // An unloaded room intentionally has no render actor. Retain the
            // cached scale for BindAssets without diagnosing that normal state.
            if (_renderActor && ValidPtr(_renderActor))
                _renderActor->SetActorScale(Vector3(_scaleX, _scaleY, _scaleZ));
            break;
        }

        case EMAILBOX_COLLIDER_IDX:
            _lastColliderIdx = (int32)value.WholePart();
            break;
        case EMAILBOX_COLLISION_NORMAL_X:
            _lastCollisionNormal.SetX(value);
            break;
        case EMAILBOX_COLLISION_NORMAL_Y:
            _lastCollisionNormal.SetY(value);
            break;
        case EMAILBOX_COLLISION_NORMAL_Z:
            _lastCollisionNormal.SetZ(value);
            break;

        case EMAILBOX_INPUT :
        {
#pragma message( __FILE__ ": can _input be used instead of _inputScript? Then _inputScript wouldn't need to be stored in class Actor" )
            AssertMsg( ValidPtr( _nonStatPlat->_inputScript ),
                *this << " tried to set input with a script, but \"Script Controls Input\" wasn't set" << std::endl );
            _nonStatPlat->_inputScript->setButtons( value.WholePart() );
            break;
        }

//				case EMAILBOX_ANIMATION_INDEX:
//				{
//					_animationIndex = value >> 16;
//					break;
//				}
//				case EMAILBOX_ANIMATION_DATA:
//				{
//					ValidatePtr( anim );
//	//					anim->SetAnimationData( _animationIndex, (void *)value );
//					anim->SetAnimationData( GetMailboxes().ReadMailbox(EMAILBOX_ANIMATION_INDEX) >> 16, (void *)value );
//					break;
//				}

        case EMAILBOX_QUERY_HANDLE:
        {
//                DBSTREAM3(
//                   char id[ 5 ];
//                   *((int32*)id) = value.AsLong();
//                   id[ 4 ] = '\0';
//                   cmailbox << "Query handle: " << id << std::endl;
//                );

            //Vector3 vHandle;
       assert(0);        // kts Uh-oh, with floating point math can no longer assume this will work
            //ASSERTIONS(bool bSuccess = ) GlobalHandleLocation( HandleID(value.AsLong()), vHandle );
            //AssertMsg( bSuccess, "Actor " << *this << ": Can't find handle <" << id << ">" );
            //SetMailbox( EMAILBOX_HANDLE_X, vHandle.X() );
            //SetMailbox( EMAILBOX_HANDLE_Y, vHandle.Y() );
            //SetMailbox( EMAILBOX_HANDLE_Z, vHandle.Z() );
            break;
        }

        case EMAILBOX_SOUND:
            SfxLibrary::Play(static_cast<int>(value.WholePart()));
            break;

        default:
            AssertMsg( 0, *this << ": (set) Unknown local system mailbox " << boxnum << std::endl );
            break;
    }
}

//==============================================================================
// This method can be called from the update() method of any Actor subclass
// that wants to receive special collsions.  It checks to make sure the
// collision is still valid, returning the msgData if still valid or NULL
// (in msgData) if not.  The bool return is true if there were any messages
// waiting, false otherwise.

bool
Actor::GetSpecialCollisionMessage(void * msgData, int32 maxsize)
{
	if ( GetMsgPort().GetMsgByType( MsgPort::SPECIAL_COLLISION, msgData,maxsize) )
	{
		// re-check this collision to make sure it's still valid.
		// msgData holds an Actor* posted by collision.cc as
		// reinterpret_cast<uintptr_t>(&object) — read the pointer FROM the
		// buffer, not (Actor*)msgData (which mis-read the buffer bytes as an
		// Actor). Keep the pointer optimization (06373f5); just interpret it
		// correctly, and invalidate via the pointer-width word, not `long`.
		const PhysicalAttributes& colAttr = reinterpret_cast<Actor*>(*(uintptr_t*)msgData)->GetPhysicalAttributes();
		if ( !(_physicalAttributes.CheckCollision(colAttr)) )
			*(uintptr_t*)msgData = 0;
		return true;
	}
	else
		return false;
}

//==============================================================================
// PhysicalObject interface/overrides


const PhysicalAttributes& 
Actor::GetPhysicalAttributes() const
{
    return _physicalAttributes;
}

PhysicalAttributes& 
Actor::GetWritablePhysicalAttributes()
{
    return _physicalAttributes;
}

MovementManager& 
Actor::GetMovementManager()
{
    return _nonStatPlat->_movementManager;
}

//==============================================================================

void 
Actor::KillSelf()      // cause this object to get deleted from the world
{
   theLevel->SetPendingRemove(this);
}


//==============================================================================

MsgPort& 
Actor::GetMsgPort()
{
   Validate();
   assert(ValidPtr(_nonStatPlat));
   return _nonStatPlat->_msgPort;
}

void
Actor::Collision(PhysicalObject& other, const Vector3& normal)
{
	// Stash collision data on the actor so scripts can read it via mailboxes
	// 3044-3047. PhysicalObject/MovementObject are abstract (neither overrides
	// kind()), so every PhysicalObject reaching here is an Actor and IsActor()
	// is always true today; the else (→ 0) stays as the single update point if
	// a non-Actor PhysicalObject is ever added. See baseobject.hp IsActor doc.
	if (IsActor(&other))
		_lastColliderIdx = static_cast<Actor&>(other).GetActorIndex();
	else
		_lastColliderIdx = 0;
	_lastCollisionNormal = normal;

	if ( normal.Z() < Scalar::zero )
	{
		if (GetMovementManager().GetMovementHandlerData())
      {
         assert(IsMovementObject(&other));
         MovementObject* movementObject = static_cast<MovementObject*>(&other);
			GetMovementManager().GetMovementHandlerData()->supportingObject = movementObject;
      }
	}
}

#ifdef PHYSICS_ENGINE_JOLT
void Actor::JoltStaticCollision(const Vector3& normal)
{
	_lastColliderIdx     = 0;
	_lastCollisionNormal = normal;
}

// Bridge Jolt's CharacterVirtual contacts into Actor::Collision so f4071a3's
// per-actor collision mailboxes (COLLIDER_IDX / COLLISION_NORMAL_*) get
// populated for Jolt-managed actors. Without this, collision.cc:513-520
// skips the legacy event-list path for any actor with a JoltCharacterID,
// leaving those mailboxes stuck at 0 in interactive play. Registered once
// at engine startup; jolt_backend invokes it with the WF-convention normal
// (direction the character pushes the surface), so a bump-from-below
// arrives as normal.Z > 0 — matching what level scripts already write.
static void JoltContactDispatch(void* characterActor, void* otherActor,
                                const Vector3& normal)
{
	Actor* charA = static_cast<Actor*>(characterActor);
	if (!charA) return;
	if (Actor* otherA = static_cast<Actor*>(otherActor))
	{
		charA->Collision(*otherA, normal);
		// Engine change #1 (block-IS-generator + Gold pickup): also notify the
		// struck body so ITS per-actor collision mailboxes (COLLIDER_IDX /
		// COLLISION_NORMAL_*) populate. Otherwise only the Jolt character
		// (Mario) ever learns of the contact, so a `?`-block can't self-detect
		// its bump and a Gold coin can't learn Mario touched it. The normal sign
		// as seen by the struck body is calibrated in the script's hit-from-below
		// gate (see docs/plans/2026-05-19-smb-block-generator-coin.md step 8).
		otherA->Collision(*charA, normal);
	}
	else
		charA->JoltStaticCollision(normal);  // static geometry — no WF Actor; collider idx = 0
}

// Run-once init: registered via a function-static, so the cost is paid on
// first Actor construction and never repeated. Static-initialization order
// across translation units is irrelevant — the callback is only invoked
// after a CharacterVirtual exists, which is after at least one Actor is
// constructed.
static const bool g_joltContactCallbackRegistered = (
	JoltSetContactCallback(&JoltContactDispatch), true);
#endif

//==============================================================================

const QInputDigital*
Actor::GetInputDevice() const
{
   assert(ValidPtr(_nonStatPlat));
    return _nonStatPlat->_input;
}

//==============================================================================

void 
Actor::MovementStateChanged( const MovementObject::EMovementState newState )    // so we can notify the animation system
{
   assert(ValidPtr(_nonStatPlat->_animManager));
   _nonStatPlat->_animManager->SetMovementState(newState);
}

//==============================================================================

Memory& 
Actor::GetMemory() const
{
   return theLevel->GetMemory();
}



Mailboxes& 
Actor::GetMailboxes()
{
    return _mailboxes;
}

const Mailboxes& 
Actor::GetMailboxes() const
{
    return _mailboxes;
}


ActorMailboxes::ActorMailboxes(Actor& actor,int32 mailboxesBase, int32 numberOfLocalMailboxes, Mailboxes* parent) :
// Route _localMailboxes through the per-level _memory pool (DMalloc), not
// the default HALLmalloc. Actors are constructed mid-Level-loading and
// destroyed mid-Level-teardown — their HALLmalloc-backed sub-allocations
// would otherwise be freed out of LIFO order. See mailbox.hp.
MailboxesWithStorage(mailboxesBase, numberOfLocalMailboxes, parent, &actor.GetMemory()),
_actor(actor)
{

}

ActorMailboxes::~ActorMailboxes()
{

}

Scalar 
ActorMailboxes::ReadMailbox(int32 mailbox) const
{
#ifdef WF_RUNTIME_DIAGNOSTICS
    switch(mailbox) {
        case EMAILBOX_HARDWARE_JOYSTICK1: case EMAILBOX_HARDWARE_JOYSTICK1_RAW:
        case EMAILBOX_HARDWARE_JOYSTICK1_RAW_JUSTPRESSED:
        case EMAILBOX_HARDWARE_JOYSTICK2: case EMAILBOX_HARDWARE_JOYSTICK2_RAW:
        case EMAILBOX_HARDWARE_JOYSTICK2_RAW_JUSTPRESSED:
        case EMAILBOX_HARDWARE_JOYSTICK3: case EMAILBOX_HARDWARE_JOYSTICK3_RAW:
        case EMAILBOX_HARDWARE_JOYSTICK3_RAW_JUSTPRESSED:
        case EMAILBOX_HARDWARE_JOYSTICK4: case EMAILBOX_HARDWARE_JOYSTICK4_RAW:
        case EMAILBOX_HARDWARE_JOYSTICK4_RAW_JUSTPRESSED:
        case EMAILBOX_JOYSTICK_ARE_PRESSED: case EMAILBOX_JOYSTICK_JUST_PRESSED:
        case EMAILBOX_JOYSTICK_JUST_RELEASED:
            wfdiag::InputRead(_actor.GetActorIndex(),wfdiag::ActorGeneration(&_actor),mailbox);
            break;
        default: break;
    }
#endif
    if(mailbox >= EMAILBOX_LOCAL_SYSTEM_START && mailbox < EMAILBOX_LOCAL_SYSTEM_MAX)
        return _actor.ReadSystemMailbox(mailbox);
    else
        return MailboxesWithStorage::ReadMailbox(mailbox);
}


void 
ActorMailboxes::WriteMailbox(int32 mailbox, Scalar value)
{
    if(mailbox >= EMAILBOX_LOCAL_SYSTEM_START && mailbox < EMAILBOX_LOCAL_SYSTEM_MAX)
        _actor.WriteSystemMailbox(mailbox,value);
    else
        MailboxesWithStorage::WriteMailbox(mailbox, value);
}

//=============================================================================

#pragma message( "Put assertions in PutMsg() so that no messages are being sent to StatPlat's" )
Actor::NonStatPlatData::NonStatPlatData(SMemPool * memPool, const _Movement* moveBlock) :
	_hitPoints( Actor::INDESTRUCTIBLE_HP ),
	_gold( Scalar::zero ),
	_shield( NULL ),
	_inputScript( NULL ),
	_input( &theNullInputDigital ),
	_pScript( NULL ),
   _movementManager(moveBlock),
	_animManager( &AnimationManagerNull::theAnimationManagerNull ),
   _msgPort(memPool),
	_nTools( 0 )
{
}

//==============================================================================
