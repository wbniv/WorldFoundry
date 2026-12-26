//============================================================================
// Light.cc:
// Copyright (c) 1997,1999,2000,2002,2003 World Foundry Group.  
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
//
//	Abstract:  Actor subclass Light (directional and ambient lighting)
//	History:
//			Created	6/2/97 16:53 by Phil Torre
//
//	Class Hierarchy:
//			none
//
//	Dependancies:
//
//	Restrictions:
//
//	Example:
//
//============================================================================

#include <algorithm>
#include "actor.hp"
#include "light.hp"
#include "oas/light.ht"		// get oad structure information
#include <mailbox/mailbox.hp>

//============================================================================

Light::Light(const SObjectStartupData* startupData)
	: Actor(startupData)
{
	const _Light* myOAD = getOad();

//	int32 myType = myOAD->lightType;

	// Color values are 16.16 numbers from 0.0 to 1.0
	Scalar myRedValue = myOAD->GetlightRed();
	Scalar myGreenValue = myOAD->GetlightGreen();
	Scalar myBlueValue = myOAD->GetlightBlue();
	_color = Color(		uint((myRedValue   * SCALAR_CONSTANT(255)).WholePart() & 0xff),
						uint((myGreenValue * SCALAR_CONSTANT(255)).WholePart() & 0xff),
						uint((myBlueValue  * SCALAR_CONSTANT(255)).WholePart() & 0xff)
						);

//	Vector3 myVector(myOAD->lightX, myOAD->lightY, myOAD->lightZ);

	if(myOAD->lightType == POINT_LIGHT)
    {
        power = myOAD->GetPointpower().AsFloat();
        powerScale = myOAD->GetPointpowerscale().AsFloat();
        range = myOAD->GetPointrange().AsFloat();
    }
    else if(myOAD->lightType == LAMP_LIGHT)
    {
        power = myOAD->GetLamppower().AsFloat();
        range = myOAD->GetLampreach().AsFloat();
        cone = myOAD->GetLampcone().AsFloat();
        length = myOAD->GetLamplength().AsFloat();
        shadow = myOAD->Lampshadows != 0;
    }
    else if(myOAD->lightType == DIRECTIONAL_LIGHT)
	{
	}
	else
	{
//		assert(0);
	}

#pragma message ("KTS: remove after making actor set these (currently no work if type set to box")
	const _ObjectOnDisk* objdata = startupData->objectData;
   Euler euler( Angle::Revolution( Scalar( 0,objdata->rotation.a )),Angle::Revolution( Scalar( 0,objdata->rotation.b ) ),Angle::Revolution( Scalar( 0,objdata->rotation.c ) ));
//    _physicalAttributes.SetRotationA( Angle::Revolution( Scalar( 0,objdata->rotation.a ) ) ); // Set initial rotation
//    _physicalAttributes.SetRotationB( Angle::Revolution( Scalar( 0,objdata->rotation.b ) ) ); // Set initial rotation
//    _physicalAttributes.SetRotationC( Angle::Revolution( Scalar( 0,objdata->rotation.c ) ) ); // Set initial rotation
    _physicalAttributes.SetRotation( euler );
}

//============================================================================

Actor::EActorKind
Light::kind() const
{
   assert(GetMovementBlockPtr()->MovementClass == Actor::Light_KIND);
	return Actor::Light_KIND;
}

void
Light::initPath( QInputDigital* )
{
//	Actor::initPath(level);
}

//============================================================================

bool
Light::CanRender() const
{
	return true;
}

Matrix34 Light::Frame(const Actor* parent) const
{
    Matrix34 own = GetPhysicalAttributes().Matrix();
    if (!parent) return own;
    const _Light& spec = Settings();
    own[3] = Vector3(spec.GetlightX(), spec.GetlightY(), spec.GetlightZ());
    return own * parent->GetPhysicalAttributes().Matrix();
}

bool Light::Lamp(RBLamp& lamp, const Actor* parent, bool blockers) const
{
    lamp.shadows = shadow && blockers;
    const bool strip = length > 0;
    if (range <= 0 && !lamp.shadows && !strip) return false;       // a sun has no place, so no beam either
    const Matrix34 frame = Frame(parent);
    for (int i = 0; i < 3; ++i) {
        lamp.axis[i] = frame[0][i].AsFloat();
        lamp.along[i] = frame[1][i].AsFloat() * length * .5f;
        lamp.place[i] = frame[3][i].AsFloat();
    }
    lamp.reach = range;
    lamp.power = EffectivePower();
    lamp.limit = Settings().GetLamplimit().AsFloat();
    lamp.size = Settings().GetLampsize().AsFloat();
    lamp.cone = range > 0 ? cone * float(M_PI) / 360.f : 0.f;
    return true;
}

void Light::Blocker(RBBlocker& blocker, const Actor* parent) const
{
    const _Light& spec = Settings();
    const Matrix34 frame = Frame(parent);
    for (int row = 0; row < 4; ++row)
        for (int i = 0; i < 3; ++i) blocker.frame[3*row + i] = frame[row][i].AsFloat();
    blocker.shape = RBBlocker::Shape(spec.Blockershape);
    blocker.radius = spec.GetBlockerradius().AsFloat();
    blocker.inner = spec.GetBlockerinnerradius().AsFloat();
    blocker.length = spec.GetBlockerlength().AsFloat();
}

Scalar Light::ReadSystemMailbox(int mailbox) const
{
    switch (mailbox) {
    case EMAILBOX_POINT_POWER_SCALE: return Scalar::FromFloat(powerScale);
    case EMAILBOX_POINT_POWER: return Scalar::FromFloat(power);
    case EMAILBOX_POINT_RANGE: return Scalar::FromFloat(range);
    case EMAILBOX_POINT_SHADOW: return Scalar(shadow ? 1 : 0,0);
    case EMAILBOX_LAMP_CONE: return Scalar::FromFloat(cone);
    case EMAILBOX_LAMP_LENGTH: return Scalar::FromFloat(length);
    case EMAILBOX_LIGHT_RED: return Scalar::FromFloat(_color.Red() / 255.0f);
    case EMAILBOX_LIGHT_GREEN: return Scalar::FromFloat(_color.Green() / 255.0f);
    case EMAILBOX_LIGHT_BLUE: return Scalar::FromFloat(_color.Blue() / 255.0f);
    default: return Actor::ReadSystemMailbox(mailbox);
    }
}

void Light::WriteSystemMailbox(int mailbox, Scalar value)
{
    if (mailbox == EMAILBOX_POINT_POWER_SCALE) { powerScale = std::clamp(value.AsFloat(), 0.f, 16.f); return; }
    if (mailbox == EMAILBOX_POINT_POWER) { power = std::clamp(value.AsFloat(), 0.f, Type() == LAMP_LIGHT ? 1e6f : 1024.f); return; }
    if (mailbox == EMAILBOX_POINT_RANGE) { range = std::clamp(value.AsFloat(), Type() == LAMP_LIGHT ? 0.f : .01f, 1024.f); return; }
    if (mailbox == EMAILBOX_LAMP_CONE) { cone = std::clamp(value.AsFloat(), 0.f, 180.f); return; }
    if (mailbox == EMAILBOX_LAMP_LENGTH) { length = std::clamp(value.AsFloat(), 0.f, 1024.f); return; }
    if (mailbox == EMAILBOX_POINT_SHADOW) { shadow = value.AsBool(); return; }
    if (mailbox < EMAILBOX_LIGHT_RED || mailbox > EMAILBOX_LIGHT_BLUE) {
        Actor::WriteSystemMailbox(mailbox, value);
        return;
    }
    float channel = value.AsFloat();
    if (channel < 0) channel = 0;
    if (channel > 1) channel = 1;
    const uint8 byte = static_cast<uint8>(channel * 255.0f + 0.5f);
    if (mailbox == EMAILBOX_LIGHT_RED) _color.SetRed(byte);
    else if (mailbox == EMAILBOX_LIGHT_GREEN) _color.SetGreen(byte);
    else _color.SetBlue(byte);
}

//=============================================================================

Actor*
OadLight(const SObjectStartupData* startupData)
{
	return new (*startupData->memory) Light(startupData);
}

//============================================================================

