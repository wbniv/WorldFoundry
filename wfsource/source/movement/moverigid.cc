//============================================================================
// moverigid.cc — see moverigid.hp. The body is created in Actor::Actor, and
// JoltWorldStep has already run when predictPosition is called.
//============================================================================

#define _MOVERIGID_CC
#include "moverigid.hp"
#include "movementmanager.hp"
#include <physics/physical.hp>

RigidHandler theRigidHandler;

void
RigidHandler::predictPosition(MovementManager& /*movementManager*/, MovementObject& movementObject,
                              const Clock& /*clock*/, const BaseObjectList& /*baseObjectList*/)
{
    movementObject.GetWritablePhysicalAttributes().JoltSyncFromRigid();
}
