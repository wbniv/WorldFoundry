#include <wf_lifetime.hpp>
// jolt_backend.cc — Jolt Physics world singleton implementation.
//
// Owns the PhysicsSystem, TempAllocator, JobSystem, body registry, and the
// per-frame fixed-substep scheduler.  Compiled only with PHYSICS_ENGINE_JOLT.

#ifdef PHYSICS_ENGINE_JOLT

#include <physics/jolt/jolt_backend.hp>
#include <physics/jolt/jolt_math.hp>
#include <physics/jolt/jolt_ragdoll.hp>
#include <streams/dbstrm.hp>
#include <cpplib/libstrm.hp>

#include <vector>
#include <memory>
#if SW_DBSTREAM
#include <cstdarg>
#include <cstdio>
#endif
#include <cassert>
#include <limits>

// Jolt headers — must be included after the WF headers to avoid redefinition
// issues with standard types pulled in by pigsys.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-parameter"
#pragma GCC diagnostic ignored "-Wmissing-field-initializers"
#include <Jolt/Jolt.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/TempAllocator.h>
#include <Jolt/Core/JobSystemSingleThreaded.h>
#ifndef __EMSCRIPTEN__
#include <Jolt/Core/JobSystemThreadPool.h>
#include <thread>
#endif
#include <chrono>
#include <Jolt/Physics/PhysicsSettings.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/SphereShape.h>
#include <Jolt/Physics/Collision/Shape/MeshShape.h>
#include <Jolt/Physics/Collision/Shape/ConvexHullShape.h>
#include <Jolt/Physics/Collision/Shape/ScaledShape.h>
#include <Jolt/Physics/Collision/Shape/CapsuleShape.h>
#include <Jolt/Physics/Collision/Shape/RotatedTranslatedShape.h>
#include <Jolt/Physics/Body/BodyCreationSettings.h>
#include <Jolt/Physics/Character/CharacterBase.h>
#include <Jolt/Physics/Character/CharacterVirtual.h>
#include <Jolt/Physics/Collision/BroadPhase/BroadPhaseQuery.h>
#include <Jolt/Physics/Constraints/SwingTwistConstraint.h>
#include <Jolt/Physics/Vehicle/VehicleConstraint.h>
#include <Jolt/Physics/Vehicle/VehicleCollisionTester.h>
#include <Jolt/Physics/Vehicle/WheeledVehicleController.h>
#pragma GCC diagnostic pop

JPH_SUPPRESS_WARNINGS

// ---------------------------------------------------------------------------
// Layer setup — mirrors the selftest / physicstest pattern.

namespace WFPhysLayers
{
    static constexpr JPH::ObjectLayer STATIC  = 0;
    static constexpr JPH::ObjectLayer DYNAMIC = 1;
}

namespace WFBPLayers
{
    static constexpr JPH::BroadPhaseLayer NON_MOVING { 0 };
    static constexpr JPH::BroadPhaseLayer MOVING     { 1 };
}

class WFBPLayerInterface final : public JPH::BroadPhaseLayerInterface
{
public:
    WFBPLayerInterface()
    {
        mMap[WFPhysLayers::STATIC]  = WFBPLayers::NON_MOVING;
        mMap[WFPhysLayers::DYNAMIC] = WFBPLayers::MOVING;
    }
    JPH::uint            GetNumBroadPhaseLayers()                      const override { return 2; }
    JPH::BroadPhaseLayer GetBroadPhaseLayer(JPH::ObjectLayer l)        const override { return mMap[l]; }
private:
    JPH::BroadPhaseLayer mMap[2];
};

class WFObjVsBPFilter : public JPH::ObjectVsBroadPhaseLayerFilter
{
public:
    bool ShouldCollide(JPH::ObjectLayer l, JPH::BroadPhaseLayer bl) const override
    {
        if (l == WFPhysLayers::STATIC)  return bl == WFBPLayers::MOVING;
        if (l == WFPhysLayers::DYNAMIC) return true;
        return false;
    }
};

class WFObjPairFilter : public JPH::ObjectLayerPairFilter
{
public:
    bool ShouldCollide(JPH::ObjectLayer a, JPH::ObjectLayer b) const override
    {
        if (a == WFPhysLayers::STATIC)  return b == WFPhysLayers::DYNAMIC;
        if (a == WFPhysLayers::DYNAMIC) return true;
        return false;
    }
};

// ---------------------------------------------------------------------------
// Per-body registry entry — stores the Jolt body ID and cached pose/velocity
// so that accessors don't take Jolt locks on every read.

struct RagdollEntry
{
    uint32_t mesh;
    std::shared_ptr<const RagdollRig> rig;
    JPH::Ref<JPH::Ragdoll> figure;
    int pose = -1;
};

struct BodyEntry
{
    JPH::BodyID joltID;                     // The Jolt-assigned body identifier
    Vector3     posCache = Vector3::zero;   // Refreshed after each JoltWorldStep
    Vector3     velCache = Vector3::zero;
    Euler       rotCache = Euler::zero;
    void*       actor    = nullptr;         // Owning WF Actor; opaque to this layer
    bool        kinematic = false;          // posCache is where WF has it at the end of this frame
    Vector3     posBefore = Vector3::zero;  // Kinematic only: where WF had it a frame ago
    Euler       rotBefore = Euler::zero;
    bool        occupied = false;
    std::unique_ptr<RagdollEntry> ragdoll;  // joltID is then its root part
};

// ---------------------------------------------------------------------------
// Module-level Jolt world state.

static WFBPLayerInterface        gBPLayerInterface;
static WFObjVsBPFilter           gObjVsBPFilter;
static WFObjPairFilter           gObjPairFilter;
static JPH::TempAllocatorImpl*   gTempAllocator = nullptr;
static JPH::JobSystem*          gJobSystem = nullptr;
static JPH::PhysicsSystem*       gPhysicsSystem = nullptr;
static JPH::BodyInterface*       gBodyInterface = nullptr;

static float gAccumulator = 0.0f;
static float gLastDelta   = 0.0f;           // the previous frame's length
static int   gFramesStepped = 0;            // in this level
static constexpr float kFixedStep   = 1.0f / 60.0f;
static constexpr int   kMaxSubsteps = 4;

// Body registry — indexed by the handle returned to callers.
static std::vector<BodyEntry> gBodies;

static const Vector3 kZeroVec = Vector3::zero;

// Jolt body-pool size — passed to PhysicsSystem::Init below. Captured as a
// file-scope constant so the pool-exhaustion log message can reference it
// without re-querying the PhysicsSystem.
static constexpr unsigned int kJoltBodyPoolMax = 1024;
static unsigned int gBodyPool = 0;          // what the current world was made for
static bool gThreaded = false;
static JPH::EPhysicsUpdateError gShortage = JPH::EPhysicsUpdateError::None;    // already reported in this level

// ---------------------------------------------------------------------------
// Internal helpers

static uint32_t AllocEntry()
{
    // Find a free slot.
    for (uint32_t i = 0; i < (uint32_t)gBodies.size(); ++i)
    {
        if (!gBodies[i].occupied)
            return i;
    }
    // Grow the table.
    {wflifetime::Scope tableOwner(wflifetime::Persistent);gBodies.push_back(BodyEntry{});}
    return (uint32_t)(gBodies.size() - 1);
}

static bool ValidHandle(uint32_t handle)
{
    return handle < (uint32_t)gBodies.size() && gBodies[handle].occupied;
}

static JPH::BodyID CreateJoltStaticBox(const Vector3& pos, const Euler& rot,
                                       const Vector3& minPt, const Vector3& maxPt)
{
    // Half-extents from AABB min/max in local space.
    Vector3 half = (maxPt - minPt) * Scalar(0.5f);
    Vector3 ctr  = minPt + half;

    JPH::Vec3 halfExt(
        std::max(0.01f, half.X().AsFloat()),
        std::max(0.01f, half.Y().AsFloat()),
        std::max(0.01f, half.Z().AsFloat())
    );

    // Body position = actor position + local box centre offset.
    // Rotation: WF's ColSpace is world-axis-aligned (ColBox stores world-space
    // min/max, never rotated), so the authored actor rotation must NOT be
    // applied to the Jolt shape — doing so would produce a larger, rotated
    // world AABB that doesn't match WF's collision geometry. Pass identity.
    (void)rot;
    JPH::RVec3 bodyPos = ToJph(pos + ctr);
    JPH::Quat  bodyRot = JPH::Quat::sIdentity();

    JPH::BodyCreationSettings cfg(
        new JPH::BoxShape(halfExt),
        bodyPos, bodyRot, JPH::EMotionType::Static, WFPhysLayers::STATIC
    );

    JPH::BodyID id = gBodyInterface->CreateAndAddBody(cfg, JPH::EActivation::DontActivate);
    DBSTREAM3( ccollision << "jolt: body STATIC pos=("
        << bodyPos.GetX() << "," << bodyPos.GetY() << "," << bodyPos.GetZ()
        << ") half=(" << halfExt.GetX() << "," << halfExt.GetY() << "," << halfExt.GetZ()
        << ") id=" << id.GetIndexAndSequenceNumber() << std::endl; )
    return id;
}

// The one place that fills a registry entry.
static uint32_t Register(JPH::BodyID id, const Vector3& pos, const Euler& rot)
{
    uint32_t handle = AllocEntry();
    BodyEntry& e = gBodies[handle];
    e = BodyEntry{};
    e.joltID   = id;
    e.posCache = pos;
    e.rotCache = rot;
    e.occupied = true;
    wflifetime::acquire(wflifetime::Kind::Object,&gBodies,std::uintptr_t(handle)+1,0,"JoltBody",__FILE__,__LINE__);
    return handle;
}

// A moving body whose Jolt pose is the actor's own origin and rotation.
// The shape carries the offset to the middle of the authored box.
static JPH::BodyID CreateMovingBody(const Vector3& pos, const Euler& rot,
                                    const Vector3& minPt, const Vector3& maxPt,
                                    const JoltRigidConfig* rigid)
{
    const JPH::Vec3 half = JPH::Vec3::sMax(ToJph(maxPt - minPt) * 0.5f, JPH::Vec3::sReplicate(0.01f));
    const JPH::Vec3 centre = (ToJph(minPt) + ToJph(maxPt)) * 0.5f;
    JPH::RefConst<JPH::Shape> shape;
    if (rigid && rigid->shape == JoltShape::Ball)
        shape = new JPH::SphereShape(half.ReduceMax());
    else
        shape = new JPH::BoxShape(half, std::min(JPH::cDefaultConvexRadius, half.ReduceMin()));
    if (!centre.IsNearZero(1.0e-8f))
        shape = new JPH::RotatedTranslatedShape(centre, JPH::Quat::sIdentity(), shape);

    JPH::BodyCreationSettings cfg(shape, JPH::RVec3(ToJph(pos)), ToJph(rot).Normalized(),
        rigid ? JPH::EMotionType::Dynamic : JPH::EMotionType::Kinematic, WFPhysLayers::DYNAMIC);
    if (rigid)
    {
        cfg.mOverrideMassProperties = JPH::EOverrideMassProperties::CalculateInertia;
        cfg.mMassPropertiesOverride.mMass = rigid->mass;
        cfg.mFriction    = rigid->friction;
        cfg.mRestitution = rigid->elasticity;
        // A thrown ball can cross a thin wall within one step.
        if (rigid->shape == JoltShape::Ball)
            cfg.mMotionQuality = JPH::EMotionQuality::LinearCast;
    }
    return gBodyInterface->CreateAndAddBody(cfg, JPH::EActivation::Activate);
}

// ---------------------------------------------------------------------------
// Public API

uint32_t JoltBodyCreateRigid(const Vector3& pos, const Euler& rot,
                             const Vector3& minPt, const Vector3& maxPt,
                             const JoltRigidConfig& config)
{
    if (!gPhysicsSystem) return kJoltInvalidBodyID;
    const JPH::BodyID id = CreateMovingBody(pos, rot, minPt, maxPt, &config);
    return id.IsInvalid() ? kJoltInvalidBodyID : Register(id, pos, rot);
}

uint32_t JoltBodyCreateKinematic(const Vector3& pos, const Euler& rot,
                                 const Vector3& minPt, const Vector3& maxPt)
{
    if (!gPhysicsSystem) return kJoltInvalidBodyID;
    const JPH::BodyID id = CreateMovingBody(pos, rot, minPt, maxPt, nullptr);
    if (id.IsInvalid()) return kJoltInvalidBodyID;
    const uint32_t handle = Register(id, pos, rot);
    gBodies[handle].kinematic = true;
    gBodies[handle].posBefore = pos;
    gBodies[handle].rotBefore = rot;
    return handle;
}

void JoltBodySetSurface(uint32_t handle, float friction, float elasticity)
{
    if (!ValidHandle(handle)) return;
    gBodyInterface->SetFriction(gBodies[handle].joltID, friction);
    gBodyInterface->SetRestitution(gBodies[handle].joltID, elasticity);
}

uint32_t JoltBodyCreateStatic(const Vector3& pos, const Euler& rot,
                               const Vector3& minPt, const Vector3& maxPt)
{
    if (!gPhysicsSystem) return kJoltInvalidBodyID;
    JPH::BodyID id = CreateJoltStaticBox(pos, rot, minPt, maxPt);
    if (id.IsInvalid()) {
        DBSTREAM1( cerror << "jolt: body pool exhausted (max=" << gBodyPool
            << "); returning kJoltInvalidBodyID for JoltBodyCreateStatic" << std::endl; )
        return kJoltInvalidBodyID;
    }
    return Register(id, pos, rot);
}

uint32_t JoltBodyCreateStaticMesh(const Vector3& pos,
                                   const JoltMeshVertex* verts, int vertCount,
                                   const JoltMeshFace*   faces, int faceCount)
{
    if (!gPhysicsSystem) return kJoltInvalidBodyID;

    JPH::Vec3 worldOffset = ToJph(pos);
    DBSTREAM3( ccollision << "jolt: mesh actor_pos=(" << pos.X().AsFloat()
        << "," << pos.Y().AsFloat() << "," << pos.Z().AsFloat() << ")" << std::endl; )

    // Use MeshShape — correctly handles flat and sloped surfaces.
    // Vertices are in actor-local space; body is placed at actor world position.
    // Add both windings so the surface is two-sided (ball can approach from either side).
    DBSTREAM5(
        for (int i = 0; i < vertCount; ++i)
            ccollision << "jolt: mesh v" << i
                << " local=(" << verts[i].x << "," << verts[i].y << "," << verts[i].z
                << ") world=(" << verts[i].x + worldOffset.GetX()
                << "," << verts[i].y + worldOffset.GetY()
                << "," << verts[i].z + worldOffset.GetZ() << ")" << std::endl;
    )

    JPH::TriangleList triangles;
    triangles.reserve((size_t)(faceCount * 2));
    for (int i = 0; i < faceCount; ++i) {
        const JoltMeshVertex& a = verts[faces[i].v0];
        const JoltMeshVertex& b = verts[faces[i].v1];
        const JoltMeshVertex& c = verts[faces[i].v2];
        triangles.push_back(JPH::Triangle(
            JPH::Float3(a.x, a.y, a.z),
            JPH::Float3(b.x, b.y, b.z),
            JPH::Float3(c.x, c.y, c.z)));
        // reverse winding for two-sided collision
        triangles.push_back(JPH::Triangle(
            JPH::Float3(a.x, a.y, a.z),
            JPH::Float3(c.x, c.y, c.z),
            JPH::Float3(b.x, b.y, b.z)));
    }

    JPH::MeshShapeSettings meshSettings(triangles);
    JPH::Shape::ShapeResult result = meshSettings.Create();
    if (result.HasError()) {
        DBSTREAM1( cerror << "jolt: MeshShape error: " << result.GetError().c_str()
            << " — falling back to bbox" << std::endl; )
        return kJoltInvalidBodyID;
    }

    // Body placed at actor world pos; shape uses actor-local vertex coords.
    JPH::BodyCreationSettings cfg(
        result.Get(),
        JPH::RVec3(worldOffset), JPH::Quat::sIdentity(),
        JPH::EMotionType::Static, WFPhysLayers::STATIC);

    JPH::BodyID id = gBodyInterface->CreateAndAddBody(cfg, JPH::EActivation::DontActivate);
    if (id.IsInvalid()) {
        DBSTREAM1( cerror << "jolt: body pool exhausted (max=" << gBodyPool
            << "); returning kJoltInvalidBodyID for JoltBodyCreateStaticMesh" << std::endl; )
        return kJoltInvalidBodyID;
    }
    DBSTREAM3( ccollision << "jolt: body MESH_STATIC verts=" << vertCount
        << " faces=" << faceCount << " id=" << id.GetIndexAndSequenceNumber() << std::endl; )

    return Register(id, pos, Euler(Angle::zero, Angle::zero, Angle::zero));
}

void JoltBodyDestroy(uint32_t handle)
{
    if (!ValidHandle(handle)) return;
    wflifetime::release(wflifetime::Kind::Object,&gBodies,std::uintptr_t(handle)+1);
    BodyEntry& e = gBodies[handle];
    // Belt-and-suspenders: if a registered entry's joltID is invalid (which
    // shouldn't be possible after the per-wrapper IsInvalid checks above),
    // skip the Jolt calls — RemoveBody(invalidID) segfaults inside
    // BodyManager::DestroyBodies. Still free the wrapper-handle slot.
    if (e.joltID.IsInvalid()) {
        e.occupied = false;
        return;
    }
    if (e.ragdoll) {
        e.ragdoll->figure->RemoveFromPhysicsSystem();   // joints first, then bodies
        e.ragdoll.reset();
    } else {
        gBodyInterface->RemoveBody(e.joltID);
        gBodyInterface->DestroyBody(e.joltID);
    }
    e.occupied = false;
}

// ---------------------------------------------------------------------------
// Ragdolls

static JPH::RMat44 RootTransform(const BodyEntry& e)
{
    return gBodyInterface->GetWorldTransform(e.joltID);
}

// Put the figure's root at `root`, keeping the shape given by `shape(part)`.
template<class Shape>
static void PlaceFigure(BodyEntry& e, JPH::RMat44Arg root, JPH::Vec3Arg velocity, Shape shape)
{
    const auto& parts = e.ragdoll->figure->GetBodyIDs();
    for (size_t i = 0; i < parts.size(); ++i)
    {
        const JPH::RMat44 at = root * shape(i);
        gBodyInterface->SetPositionAndRotation(parts[i], at.GetTranslation(), at.GetQuaternion().Normalized(),
                                               JPH::EActivation::Activate);
        gBodyInterface->SetLinearAndAngularVelocity(parts[i], velocity, JPH::Vec3::sZero());
    }
    e.ragdoll->figure->ResetWarmStart();
}

static void TurnFigure(BodyEntry& e, const Euler& rot)
{
    const auto& parts = e.ragdoll->figure->GetBodyIDs();
    const JPH::RMat44 inverse = RootTransform(e).InversedRotationTranslation();
    JPH::RMat44 shape[kJoltRagdollMaxParts];
    for (size_t i = 0; i < parts.size(); ++i)
        shape[i] = inverse * gBodyInterface->GetWorldTransform(parts[i]);
    PlaceFigure(e, JPH::RMat44::sRotationTranslation(ToJph(rot).Normalized(), gBodyInterface->GetPosition(e.joltID)),
                gBodyInterface->GetLinearVelocity(e.joltID), [&](size_t i) { return shape[i]; });
}

static BodyEntry* FindRagdoll(uint32_t handle)
{
    return ValidHandle(handle) && gBodies[handle].ragdoll ? &gBodies[handle] : nullptr;
}

static std::shared_ptr<const RagdollRig> FindRig(uint32_t mesh)
{
    for (const BodyEntry& e : gBodies)
        if (e.occupied && e.ragdoll && e.ragdoll->mesh == mesh) return e.ragdoll->rig;
    return nullptr;
}

bool JoltRagdollHasRig(uint32_t mesh) { return FindRig(mesh) != nullptr; }

uint32_t JoltBodyCreateRagdoll(uint32_t mesh, const uint8_t* bytes, size_t size,
                               const Vector3& pos, const Euler& rot, const Vector3& velocity,
                               float friction, float elasticity, const char*& problem)
{
    problem = "no physics world";
    if (!gPhysicsSystem) return kJoltInvalidBodyID;
    auto entry = std::make_unique<RagdollEntry>();
    entry->mesh = mesh;
    entry->rig = FindRig(mesh);
    if (!entry->rig) entry->rig = ParseRagdoll(bytes, size, WFPhysLayers::DYNAMIC, problem);
    if (!entry->rig) return kJoltInvalidBodyID;
    // Parts of one figure share a collision group; no two figures do.
    static JPH::CollisionGroup::GroupID sGroup = 0;
    entry->figure = entry->rig->settings->CreateRagdoll(++sGroup, 0, gPhysicsSystem);
    problem = "no room left in the physics world";
    if (!entry->figure) return kJoltInvalidBodyID;
    entry->figure->AddToPhysicsSystem(JPH::EActivation::Activate);
    for (JPH::BodyID part : entry->figure->GetBodyIDs())
    {
        gBodyInterface->SetFriction(part, friction);
        gBodyInterface->SetRestitution(part, elasticity);
    }
    const uint32_t handle = Register(entry->figure->GetBodyID(0), pos, rot);
    BodyEntry& e = gBodies[handle];
    e.ragdoll = std::move(entry);
    e.velCache = velocity;
    PlaceFigure(e, JPH::RMat44::sRotationTranslation(ToJph(rot).Normalized(), JPH::RVec3(ToJph(pos))), ToJph(velocity),
                [](size_t) { return JPH::Mat44::sIdentity(); });
    return handle;
}

bool JoltRagdollSetPose(uint32_t handle, int pose)
{
    BodyEntry* e = FindRagdoll(handle);
    if (!e || pose < -1 || pose >= int(e->ragdoll->rig->poses.size())) return false;
    RagdollEntry& doll = *e->ragdoll;
    doll.pose = pose;
    const auto state = pose < 0 ? JPH::EMotorState::Off : JPH::EMotorState::Position;
    const std::vector<JPH::Mat44>* target = pose < 0 ? nullptr : &doll.rig->poses[size_t(pose)];
    const auto& pairs = doll.rig->settings->GetConstraintIndexToBodyIdxPair();
    for (size_t c = 0; c < doll.figure->GetConstraintCount(); ++c)
    {
        auto* joint = static_cast<JPH::SwingTwistConstraint*>(doll.figure->GetConstraint(int(c)));
        joint->SetSwingMotorState(state);
        joint->SetTwistMotorState(state);
        if (target)
            joint->SetTargetOrientationBS(((*target)[size_t(pairs[c].first)].GetQuaternion().Conjugated()
                                           * (*target)[size_t(pairs[c].second)].GetQuaternion()).Normalized());
    }
    if (target)
        PlaceFigure(*e, RootTransform(*e), gBodyInterface->GetLinearVelocity(e->joltID),
                    [&](size_t i) { return (*target)[i]; });
    else
        doll.figure->Activate();
    return true;
}

int JoltRagdollGetPose(uint32_t handle)
{
    const BodyEntry* e = FindRagdoll(handle);
    return e ? e->ragdoll->pose : -1;
}

int JoltRagdollGetJoints(uint32_t handle, JoltJoint (&joints)[kJoltRagdollMaxParts])
{
    const BodyEntry* e = FindRagdoll(handle);
    if (!e) return 0;
    const auto& parts = e->ragdoll->figure->GetBodyIDs();
    const JPH::RMat44 inverse = RootTransform(*e).InversedRotationTranslation();
    for (size_t i = 0; i < parts.size(); ++i)
    {
        const JPH::RMat44 at = inverse * gBodyInterface->GetWorldTransform(parts[i]);
        for (int axis = 0; axis < 4; ++axis)
        {
            const JPH::Vec3 column = axis < 3 ? at.GetColumn3(axis) : JPH::Vec3(at.GetTranslation());
            float* out = axis < 3 ? joints[i].columns[axis] : joints[i].translation;
            for (int k = 0; k < 3; ++k) out[k] = column[k];
        }
    }
    return int(parts.size());
}

const Vector3& JoltBodyGetPosition(uint32_t handle)
{
    if (!ValidHandle(handle)) return kZeroVec;
    return gBodies[handle].posCache;
}

Euler JoltBodyGetRotation(uint32_t handle)
{
    if (!ValidHandle(handle)) return Euler();
    return gBodies[handle].rotCache;
}

const Vector3& JoltBodyGetLinVelocity(uint32_t handle)
{
    if (!ValidHandle(handle)) return kZeroVec;
    return gBodies[handle].velCache;
}

void JoltBodySetPosition(uint32_t handle, const Vector3& pos)
{
    if (!ValidHandle(handle)) return;
    gBodies[handle].posCache = pos;
    if (gBodies[handle].kinematic) return;      // JoltWorldStep moves it
    if (gBodies[handle].ragdoll)
    {
        const JPH::RVec3 move = JPH::RVec3(ToJph(pos)) - gBodyInterface->GetPosition(gBodies[handle].joltID);
        for (JPH::BodyID part : gBodies[handle].ragdoll->figure->GetBodyIDs())
            gBodyInterface->SetPosition(part, gBodyInterface->GetPosition(part) + move, JPH::EActivation::Activate);
        return;
    }
    gBodyInterface->SetPosition(gBodies[handle].joltID,
                                ToJph(pos), JPH::EActivation::Activate);
}

void JoltBodySetRotation(uint32_t handle, const Euler& rot)
{
    if (!ValidHandle(handle)) return;
    const bool kinematic = gBodies[handle].kinematic;
    if (!kinematic && gBodyInterface->GetMotionType(gBodies[handle].joltID) == JPH::EMotionType::Static) return;
    gBodies[handle].rotCache = rot;
    if (kinematic) return;
    if (gBodies[handle].ragdoll) { TurnFigure(gBodies[handle], rot); return; }
    gBodyInterface->SetRotation(gBodies[handle].joltID,
                                ToJph(rot).Normalized(), JPH::EActivation::Activate);
    gBodyInterface->SetAngularVelocity(gBodies[handle].joltID, JPH::Vec3::sZero());
}

void JoltBodySetLinVelocity(uint32_t handle, const Vector3& vel)
{
    if (!ValidHandle(handle) || gBodies[handle].kinematic) return;
    gBodies[handle].velCache = vel;
    if (gBodies[handle].ragdoll)
    {
        for (JPH::BodyID part : gBodies[handle].ragdoll->figure->GetBodyIDs())
            gBodyInterface->SetLinearVelocity(part, ToJph(vel));
        return;
    }
    gBodyInterface->SetLinearVelocity(gBodies[handle].joltID, ToJph(vel));
}

static void UpdateVehicleCaches();   // forward decl — defined after character section

// Jolt drops contacts when a limit is full, so things sink into each other.
static void ReportShortage(JPH::EPhysicsUpdateError error)
{
    const auto fresh = JPH::EPhysicsUpdateError(uint32_t(error) & ~uint32_t(gShortage));
    if (fresh == JPH::EPhysicsUpdateError::None) return;
    gShortage = JPH::EPhysicsUpdateError(uint32_t(gShortage) | uint32_t(error));
    std::fprintf(stderr, "jolt: the physics world (%u bodies) is out of room for contacts (error %u); some are ignored\n",
                 gBodyPool, uint32_t(fresh));
}

void JoltWorldStep(float delta, bool slowMotion)
{
    if (!gPhysicsSystem) return;

    // Scripts and paths move actors after this call, so the travel seen here is the
    // previous frame's. Advance by that frame's length, or a platform's speed would be
    // one frame's distance over another frame's time. The first frame includes loading
    // the level, so it counts once and pairing starts after it.
    const float dt = gFramesStepped < 2 ? delta : gLastDelta;
    gLastDelta = delta;
    ++gFramesStepped;
    gAccumulator += dt;
    // After a stall, drop the time the steps below cannot cover instead of rushing through it.
    if (slowMotion && gAccumulator >= (kMaxSubsteps + 1) * kFixedStep)
        gAccumulator = kMaxSubsteps * kFixedStep + std::fmod(gAccumulator, kFixedStep);
    int nSteps = 0;
    const int due = std::min(kMaxSubsteps, int(gAccumulator / kFixedStep));
    // Physics time ends between the previous frame and this one. Each platform goes
    // where WF had it at that moment. Squeezing a whole frame's travel into whole steps
    // would make its speed jump from frame to frame and shake loose what stands on it.
    const float behind = dt > 0.0f ? std::clamp((gAccumulator - due * kFixedStep) / dt, 0.0f, 1.0f) : 0.0f;
    constexpr float kWarpSpeed = 60.0f;         // a path that jumps back must not bat crates away
    for (BodyEntry& e : gBodies)
    {
        if (!e.occupied || !e.kinematic) continue;
        const JPH::Vec3 now = ToJph(e.posCache), travel = ToJph(e.posBefore) - now;
        const JPH::Quat turned = ToJph(e.rotCache).Normalized();
        const bool warped = travel.LengthSq() > JPH::Square(kWarpSpeed * dt);
        const JPH::RVec3 to(warped ? now : now + travel * behind);
        const JPH::Quat turn = warped || e.rotBefore == e.rotCache ? turned
            : turned.SLERP(ToJph(e.rotBefore).Normalized(), behind).Normalized();
        e.posBefore = e.posCache;
        e.rotBefore = e.rotCache;
        if (!due) continue;
        const JPH::RVec3 from = gBodyInterface->GetPosition(e.joltID);
        const float time = due * kFixedStep;
        if (JPH::Vec3(to - from).LengthSq() > JPH::Square(kWarpSpeed * time))
            gBodyInterface->SetPositionAndRotation(e.joltID, to, turn, JPH::EActivation::Activate);
        else if (gBodyInterface->IsActive(e.joltID) || to != from
                 || !gBodyInterface->GetRotation(e.joltID).IsClose(turn, 1.0e-10f))
            gBodyInterface->MoveKinematic(e.joltID, to, turn, time);
    }
    while (gAccumulator >= kFixedStep && nSteps < kMaxSubsteps)
    {
        const auto start = std::chrono::steady_clock::now();
        ReportShortage(gPhysicsSystem->Update(kFixedStep, 1, gTempAllocator, gJobSystem));
        gAccumulator -= kFixedStep;
        ++nSteps;
        // When one step takes longer than the time it simulates, catching up only
        // makes the next frame later. Drop the backlog: the crowd moves in slow motion.
        if (slowMotion && std::chrono::duration<float>(std::chrono::steady_clock::now() - start).count() > kFixedStep)
            gAccumulator = std::fmod(gAccumulator, kFixedStep);
    }

    // Refresh caches for all registered dynamic bodies.
    for (BodyEntry& e : gBodies)
    {
        if (!e.occupied) continue;
        JPH::EMotionType mt = gBodyInterface->GetMotionType(e.joltID);
        if (mt == JPH::EMotionType::Static || e.kinematic) continue;

        JPH::RVec3 p = gBodyInterface->GetPosition(e.joltID);
        e.posCache = FromJph(JPH::Vec3(p));
        e.velCache = FromJph(gBodyInterface->GetLinearVelocity(e.joltID));
        e.rotCache = FromJph(gBodyInterface->GetRotation(e.joltID));
    }

    // Refresh vehicle position/rotation caches.
    UpdateVehicleCaches();
}

// ---------------------------------------------------------------------------
// CharacterVirtual registry — one entry per MOBILITY_PHYSICS actor.

// Forward decl — defined below; each character owns one listener instance
// so contact callbacks can identify their owning WF Actor without an extra
// reverse-lookup.
class WFCharContactListener;

struct CharEntry
{
    JPH::Ref<JPH::CharacterVirtual> character;
    Vector3 posCache = Vector3::zero;   // actor "feet" position (WF convention)
    Vector3 velCache = Vector3::zero;
    Vector3 ctr      = Vector3::zero;   // colspace centre offset: Jolt pos = actor pos + ctr
    void*   actor    = nullptr;         // Owning WF Actor; opaque to this layer
    std::unique_ptr<WFCharContactListener> listener;
    // Statics that enclose the character at spawn — "zone volume" StatPlats
    // wrapping the play area, not walkable geometry. IgnoreMultipleBodiesFilter
    // is non-copyable (CharEntry goes in a vector), so we hold the list and
    // construct a filter per-update.
    std::vector<JPH::BodyID> excludeBodies;
    bool    occupied = false;
};

static std::vector<CharEntry> gCharacters;

// Character only collides with STATIC world geometry (StatPlat bodies).
class WFCharObjLayerFilter : public JPH::ObjectLayerFilter {
public:
    bool ShouldCollide(JPH::ObjectLayer layer) const override {
        return layer == WFPhysLayers::STATIC;
    }
};
class WFCharBPLayerFilter : public JPH::BroadPhaseLayerFilter {
public:
    bool ShouldCollide(JPH::BroadPhaseLayer layer) const override {
        return layer == WFBPLayers::NON_MOVING;
    }
};
static WFCharObjLayerFilter gCharObjFilter;
static WFCharBPLayerFilter  gCharBPFilter;

// ---------------------------------------------------------------------------
// Contact dispatch — see comment in jolt_backend.hp § "Contact dispatch".
// One callback, set once by the engine at startup; each character's listener
// invokes it on every new/persisting contact so per-actor collision mailboxes
// (f4071a3) can be populated for Jolt-managed actors.

static JoltContactCallback gContactCallback = nullptr;

void JoltSetContactCallback(JoltContactCallback cb) { gContactCallback = cb; }

// Find the Actor* registered against a Jolt body ID. Returns nullptr if the
// body isn't tracked by BodyEntry (e.g. a static created outside gBodies).
static void* FindActorForBodyID(JPH::BodyID id)
{
    for (const BodyEntry& be : gBodies)
        if (be.occupied && be.joltID == id) return be.actor;
    return nullptr;
}

class WFCharContactListener : public JPH::CharacterContactListener
{
public:
    void* characterActor = nullptr;   // CharEntry::actor, cached at registration

    void OnContactAdded(const JPH::CharacterVirtual* /*inCharacter*/,
                        const JPH::BodyID&     inBodyID2,
                        const JPH::SubShapeID& /*inSubShapeID2*/,
                        JPH::RVec3Arg          /*inContactPosition*/,
                        JPH::Vec3Arg           inContactNormal,
                        JPH::CharacterContactSettings& /*ioSettings*/) override
    {
        if (!gContactCallback || !characterActor) return;
        void* otherActor = FindActorForBodyID(inBodyID2);
        // Jolt's listener already passes `-mContactNormal` (CharacterVirtual.cpp:516),
        // which equals `+penetrationAxis` — the direction the character pushes
        // against the contacted body. That's the WF convention: bump-from-below
        // delivers normal.Z > 0, landing-on-top delivers normal.Z < 0 (matching
        // Actor::Collision's existing `normal.Z < 0 → supportingObject` test).
        // No re-negation needed.
        Vector3 wfNormal = FromJph(inContactNormal);
        gContactCallback(characterActor, otherActor, wfNormal);
    }

    // OnContactPersisted is deliberately NOT routed to the dispatcher.
    // Persisted contacts fire every frame the contact is held (standing on
    // the ground, rubbing a wall) — if we called Actor::Collision each time
    // we'd continuously re-set Mario's supportingObject and re-write the
    // COLLIDER_IDX / COLLISION_NORMAL_* mailboxes. That over-writes the
    // ground-state tracking that drives GroundHandler ↔ AirHandler transitions
    // and the per-actor collision mailboxes lose their "fresh contact" signal
    // (Actor::StartFrame clears _lastColliderIdx each frame; we want the
    // mailbox to read non-zero only on the edge, not on every persisted tick).
    //
    // Edge-only semantics — only OnContactAdded routes through the dispatcher.
    // For "still in contact this tick" the script can re-derive from Jolt's
    // ground-state if needed.
};

// Public setters — keep the bridge from jolt_backend back to engine-side
// Actor* pointers so the listener can identify both sides.
void JoltCharacterSetActor(uint32_t handle, void* actor)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied) return;
    gCharacters[handle].actor = actor;
    if (gCharacters[handle].listener)
        gCharacters[handle].listener->characterActor = actor;
}

void JoltBodySetActor(uint32_t handle, void* actor)
{
    if (handle >= (uint32_t)gBodies.size() || !gBodies[handle].occupied) return;
    gBodies[handle].actor = actor;
}

static uint32_t AllocCharEntry()
{
    for (uint32_t i = 0; i < (uint32_t)gCharacters.size(); ++i)
        if (!gCharacters[i].occupied) return i;
    {wflifetime::Scope tableOwner(wflifetime::Persistent);gCharacters.push_back(CharEntry{});}
    return (uint32_t)(gCharacters.size() - 1);
}

uint32_t JoltCharacterCreate(const Vector3& pos, const Euler& rot,
                              const Vector3& minPtIn, const Vector3& maxPtIn)
{
    if (!gPhysicsSystem) return kJoltInvalidBodyID;

    // Belt-and-braces fallback: if the authored ColSpace is still the
    // ColSpace::ColSpace() default (0,0,0)→(1,1,1), substitute a humanoid
    // Physics default. In practice this shouldn't trigger today — wf_blender
    // always exports a Global Bounding Box derived from the visual mesh AABB,
    // which the engine wires into _colSpace via actor.cc:OODMin/OODMax →
    // PhysicalAttributes::Construct → _colSpace.SetBox. Kept as a safety net
    // for hand-authored .lev files. See
    // docs/investigations/2026-05-17-colspace-authoring.md.
    Vector3 minPt = minPtIn;
    Vector3 maxPt = maxPtIn;
    if (minPt == Vector3::zero && maxPt == Vector3::one)
    {
        minPt = Vector3(Scalar(-0.5f), Scalar(-0.5f), Scalar( 0.0f));
        maxPt = Vector3(Scalar( 0.5f), Scalar( 0.5f), Scalar( 1.5f));
        DBSTREAM3( cwarn << "jolt: character using physics-default ColSpace (1.0x1.0x1.5, feet-at-origin)"
            " — per-actor ColSpace authoring not yet wired (TODO)" << std::endl; )
    }

    Vector3 half = (maxPt - minPt) * Scalar(0.5f);
    JPH::Vec3 halfExt(
        std::max(0.01f, half.X().AsFloat()),
        std::max(0.01f, half.Y().AsFloat()),
        std::max(0.01f, half.Z().AsFloat())
    );

    JPH::CharacterVirtualSettings settings;
    settings.mUp             = JPH::Vec3::sAxisZ();          // WF is Z-up
    settings.mMaxSlopeAngle  = JPH::DegreesToRadians(80.0f);

    // Build a Z-up capsule that fills the ColSpace AABB. JPH::CapsuleShape is
    // Y-axis-aligned by default (its cylinder runs along ±Y) — wrap it in a
    // RotatedTranslatedShape that rotates 90° about X so the cylinder runs
    // along ±Z, matching WF's Z-up world. Without this wrap the capsule's
    // height ends up sideways and the character behaves like a sphere of
    // radius=min(halfX,halfY) against the ground (the 2026-05-17 SMB W1-1
    // "Mario sinks to z=-0.67" bug).
    //
    // Total capsule extent (post-rotation) in Z = 2*(halfHeightOfCylinder +
    // radius), so halfHeight = halfZ - radius. If halfZ <= radiusXY (AABB is
    // wider than tall — short rolly actor), degenerate to a sphere of
    // radius=min(halfX,halfY,halfZ) to match the legacy single-radius-sphere
    // behaviour.
    float radiusXY = std::min(halfExt.GetX(), halfExt.GetY());
    if (halfExt.GetZ() > radiusXY)
    {
        float halfHeight = halfExt.GetZ() - radiusXY;
        JPH::Ref<JPH::Shape> capsuleY = new JPH::CapsuleShape(halfHeight, radiusXY);
        // Rotate Y-up capsule about +X by 90° → Z-up capsule.
        JPH::Quat zUp = JPH::Quat::sRotation(JPH::Vec3::sAxisX(), JPH::DegreesToRadians(90.0f));
        settings.mShape = new JPH::RotatedTranslatedShape(JPH::Vec3::sZero(), zUp, capsuleY);
    }
    else
    {
        float radius = std::min({halfExt.GetX(), halfExt.GetY(), halfExt.GetZ()});
        settings.mShape = new JPH::SphereShape(radius);
    }

    // Colspace centre in local space — same offset CreateJoltBodyImpl uses.
    // Jolt character position = actor_feet_pos + ctr.
    Vector3 ctr = minPt + half;
    JPH::RVec3 charPos = ToJph(pos + ctr);

    uint32_t handle = AllocCharEntry();
    CharEntry& e = gCharacters[handle];
    // WF's ColSpace is world-axis-aligned; do not apply the authored actor
    // rotation to the Jolt collision shape (see CreateJoltBodyImpl for the
    // same reasoning). The visual orientation is handled by WF separately.
    (void)rot;
    e.character = new JPH::CharacterVirtual(&settings, charPos, JPH::Quat::sIdentity(),
                                             0, gPhysicsSystem);
    e.posCache  = pos;
    e.velCache  = Vector3::zero;
    e.ctr       = ctr;
    e.occupied  = true;
    wflifetime::acquire(wflifetime::Kind::Object,&gCharacters,std::uintptr_t(handle)+1,0,"JoltCharacter",__FILE__,__LINE__);

    // Wire the per-character contact listener; populates the per-actor
    // collision mailboxes (f4071a3) for this Jolt-managed actor. The Actor*
    // is registered later via JoltCharacterSetActor (we don't have it here).
    e.listener = std::unique_ptr<WFCharContactListener>(new WFCharContactListener());
    e.character->SetListener(e.listener.get());
    DBSTREAM3( ccollision << "jolt: character " << handle << " created at ("
        << pos.X().AsFloat() << ", " << pos.Y().AsFloat() << ", " << pos.Z().AsFloat()
        << ") ctr=(" << ctr.X().AsFloat() << "," << ctr.Y().AsFloat() << "," << ctr.Z().AsFloat()
        << ")" << std::endl; )

    // Exclude "zone volume" StatPlats from this character's collision. WF
    // levels sometimes wrap the play area in a large box StatPlat that's
    // meant as a region marker, not as walkable geometry. Legacy WF's
    // swept-AABB collision resolved these benignly (pre-move overlap +
    // collision event with the real floor), but Jolt's CharacterVirtual
    // penetration recovery would pop the character up and out of the zone,
    // placing them above the real floor.
    //
    // A static that fully encloses the character's spawn AABB can't be a
    // floor or wall for this character — the character is inside the box
    // with clearance on every side. Mark those bodies as ignored for all
    // future character queries; Jolt will then only collide the character
    // with actual floors/walls, and normal penetration recovery + stick-
    // to-floor place the character on the nearest real surface.
    {
        const float charMinX = charPos.GetX() - halfExt.GetX();
        const float charMaxX = charPos.GetX() + halfExt.GetX();
        const float charMinY = charPos.GetY() - halfExt.GetY();
        const float charMaxY = charPos.GetY() + halfExt.GetY();
        const float charMinZ = charPos.GetZ() - halfExt.GetZ();
        const float charMaxZ = charPos.GetZ() + halfExt.GetZ();
        for (const BodyEntry& be : gBodies)
        {
            if (!be.occupied) continue;
            if (gBodyInterface->GetMotionType(be.joltID) != JPH::EMotionType::Static)
                continue;
            JPH::AABox aabb = gBodyInterface->GetTransformedShape(be.joltID).GetWorldSpaceBounds();
            JPH::Vec3 mn = aabb.mMin, mx = aabb.mMax;
            if (mn.GetX() <= charMinX && mx.GetX() >= charMaxX &&
                mn.GetY() <= charMinY && mx.GetY() >= charMaxY &&
                mn.GetZ() <= charMinZ && mx.GetZ() >= charMaxZ)
            {
                {wflifetime::Scope tableOwner(wflifetime::Persistent);e.excludeBodies.push_back(be.joltID);}
                DBSTREAM4( ccollision << "jolt: character " << handle << " ignoring zone body id="
                    << be.joltID.GetIndexAndSequenceNumber() << std::endl; )
            }
        }
    }

    return handle;
}

void JoltCharacterDestroy(uint32_t handle)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied) return;
    wflifetime::release(wflifetime::Kind::Object,&gCharacters,std::uintptr_t(handle)+1);
    gCharacters[handle].character = nullptr;
    gCharacters[handle].listener.reset();
    gCharacters[handle].actor=nullptr;
    gCharacters[handle].excludeBodies.clear();
    gCharacters[handle].occupied  = false;
}

const Vector3& JoltCharacterGetPosition(uint32_t handle)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied) return kZeroVec;
    return gCharacters[handle].posCache;
}

const Vector3& JoltCharacterGetLinVelocity(uint32_t handle)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied) return kZeroVec;
    return gCharacters[handle].velCache;
}

void JoltCharacterSetLinVelocity(uint32_t handle, const Vector3& vel)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied) return;
    CharEntry& e = gCharacters[handle];
    e.velCache = vel;
    e.character->SetLinearVelocity(ToJph(vel));
}

void JoltCharacterSetPosition(uint32_t handle, const Vector3& pos)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied) return;
    CharEntry& e = gCharacters[handle];
    e.posCache = pos;
    e.character->SetPosition(ToJph(pos + e.ctr));
}

void JoltCharacterUpdate(uint32_t handle, float dt)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied) return;
    if (!gPhysicsSystem || !gTempAllocator) return;

    CharEntry& e = gCharacters[handle];

    // WF drives gravity via linVelocity — pass zero to Jolt so it isn't double-counted.
    JPH::Vec3 gravity = JPH::Vec3::sZero();

    JPH::CharacterVirtual::ExtendedUpdateSettings upd;
    // Z-up world: override the Y-up defaults.
    upd.mStickToFloorStepDown = JPH::Vec3(0.0f, 0.0f, -0.5f);
    upd.mWalkStairsStepUp     = JPH::Vec3(0.0f, 0.0f,  0.4f);

    JPH::ShapeFilter shapeFilter;

    JPH::IgnoreMultipleBodiesFilter bodyFilter;
    if (!e.excludeBodies.empty())
    {
        bodyFilter.Reserve((uint)e.excludeBodies.size());
        for (JPH::BodyID id : e.excludeBodies) bodyFilter.IgnoreBody(id);
    }

    e.character->ExtendedUpdate(dt, gravity, upd,
        gCharBPFilter, gCharObjFilter,
        bodyFilter, shapeFilter,
        *gTempAllocator);

    // Refresh caches: convert Jolt centre position back to WF actor feet position.
    JPH::RVec3 p = e.character->GetPosition();
    Vector3 newPos = FromJph(JPH::Vec3(p)) - e.ctr;

    // CharacterVirtual::GetLinearVelocity returns the input velocity we set, not the
    // Jolt-resolved velocity after floor/slope contact.  Use position delta to derive
    // actual velocity when grounded so gravity doesn't accumulate into the floor.
    e.velCache = FromJph(e.character->GetLinearVelocity());
    if (dt > 0.0f && e.character->GetGroundState() == JPH::CharacterBase::EGroundState::OnGround)
    {
        // On the ground, all three axes come from actual displacement.
        float invDt = 1.0f / dt;
        e.velCache.SetX((newPos.X() - e.posCache.X()) * Scalar(invDt));
        e.velCache.SetY((newPos.Y() - e.posCache.Y()) * Scalar(invDt));
        e.velCache.SetZ((newPos.Z() - e.posCache.Z()) * Scalar(invDt));
    }
    else if (dt > 0.0f)
    {
        // Airborne: all three axes from position delta so contacts (wall on
        // X/Y, ceiling/block-underside on +Z) zero out the blocked component
        // instead of letting the character stay welded to the surface with
        // a ghost input velocity. WF-side gravity then accumulates from the
        // actual post-contact state (0 on a fresh contact frame), so the
        // very next frame is already falling.
        float invDt = 1.0f / dt;
        e.velCache.SetX((newPos.X() - e.posCache.X()) * Scalar(invDt));
        e.velCache.SetY((newPos.Y() - e.posCache.Y()) * Scalar(invDt));
        e.velCache.SetZ((newPos.Z() - e.posCache.Z()) * Scalar(invDt));
    }

    e.posCache = newPos;
}

bool JoltCharacterIsOnGround(uint32_t handle)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied) return false;
    return gCharacters[handle].character->GetGroundState() ==
           JPH::CharacterBase::EGroundState::OnGround;
}

Vector3 JoltCharacterGetGroundNormal(uint32_t handle)
{
    if (handle >= (uint32_t)gCharacters.size() || !gCharacters[handle].occupied)
        return Vector3(Scalar::zero, Scalar::zero, Scalar::one);
    JPH::Vec3 n = gCharacters[handle].character->GetGroundNormal();
    if (n.LengthSq() < 1e-6f) return Vector3(Scalar::zero, Scalar::zero, Scalar::one);
    return FromJph(n);
}

// ---------------------------------------------------------------------------
// WheeledVehicleController registry — one entry per MOBILITY_VEHICLE actor.

struct VehicleEntry
{
    JPH::Ref<JPH::VehicleConstraint> constraint;
    JPH::BodyID                      bodyID;
    Vector3 posCache = Vector3::zero;
    Euler   rotCache = Euler::zero;
    bool    occupied = false;
};

static std::vector<VehicleEntry> gVehicles;

static uint32_t AllocVehicleEntry()
{
    for (uint32_t i = 0; i < (uint32_t)gVehicles.size(); ++i)
        if (!gVehicles[i].occupied) return i;
    {wflifetime::Scope tableOwner(wflifetime::Persistent);gVehicles.push_back(VehicleEntry{});}
    return (uint32_t)(gVehicles.size() - 1);
}

uint32_t JoltVehicleCreate(const Vector3& pos, const Euler& rot,
                            const JoltVehicleConfig& cfg)
{
    if (!gPhysicsSystem) return kJoltInvalidBodyID;

    // Chassis rigid body.
    JPH::Vec3 halfExt(cfg.chassis_hx, cfg.chassis_hy, cfg.chassis_hz);
    JPH::BoxShapeSettings boxSettings(halfExt);
    boxSettings.mDensity = cfg.mass_kg / (8.0f * cfg.chassis_hx * cfg.chassis_hy * cfg.chassis_hz);
    JPH::ShapeRefC shape = boxSettings.Create().Get();

    // Raise the body so the wheel rest positions sit at terrain level.
    // The chassis origin is the geometric centre of the box; wheels attach
    // below it. We offset the spawn Z up by the wheel radius + a little.
    float spawnZ = pos.Z().AsFloat() + cfg.chassis_hz + cfg.wheel_radius * 0.5f;
    JPH::RVec3 jphPos(pos.X().AsFloat(), pos.Y().AsFloat(), spawnZ);
    JPH::Quat  jphRot = ToJph(rot);

    JPH::BodyCreationSettings bodySettings(
        shape, jphPos, jphRot,
        JPH::EMotionType::Dynamic,
        (JPH::ObjectLayer)WFPhysLayers::DYNAMIC);
    bodySettings.mGravityFactor      = fabsf(cfg.gravity_z) / 9.81f;
    bodySettings.mLinearDamping      = 0.2f;
    bodySettings.mAngularDamping     = 0.4f;
    bodySettings.mFriction           = 0.6f;

    JPH::Body* body = gBodyInterface->CreateBody(bodySettings);
    if (!body) {
        DBSTREAM1( cerror << "[jolt_vehicle] body create failed" << std::endl; )
        return kJoltInvalidBodyID;
    }
    gBodyInterface->AddBody(body->GetID(), JPH::EActivation::Activate);

    // VehicleConstraint settings.
    JPH::VehicleConstraintSettings vehicle;
    vehicle.mUp      = JPH::Vec3(0,0,1);
    vehicle.mForward = JPH::Vec3(1,0,0);

    // Suspension direction: downward (-Z in WF/Jolt).
    JPH::Vec3 suspDir(0.f, 0.f, -1.f);

    auto* ctrl = new JPH::WheeledVehicleControllerSettings;
    ctrl->mEngine.mMaxTorque  = cfg.max_torque_nm;
    ctrl->mEngine.mMinRPM     = 500.f;
    ctrl->mEngine.mMaxRPM     = 3000.f;
    ctrl->mTransmission.mGearRatios = { 3.0f };       // single forward gear
    ctrl->mTransmission.mReverseGearRatios = { -2.0f };
    ctrl->mTransmission.mMode = JPH::ETransmissionMode::Manual;
    vehicle.mController = ctrl;

    // Add wheels.
    for (int i = 0; i < cfg.num_wheels; ++i)
    {
        const JoltVehicleWheelCfg& wc = cfg.wheels[i];
        JPH::WheelSettingsWV* ws = new JPH::WheelSettingsWV;
        // Wheel attachment point: at the bottom of the chassis box minus clearance.
        ws->mPosition             = JPH::Vec3(wc.x, wc.y, -cfg.chassis_hz + 0.05f);
        ws->mSuspensionDirection  = suspDir;
        ws->mSteeringAxis         = JPH::Vec3(0,0,1);
        ws->mWheelUp              = JPH::Vec3(0,0,1);
        ws->mWheelForward         = JPH::Vec3(1,0,0);
        ws->mSuspensionMinLength  = 0.0f;
        ws->mSuspensionMaxLength  = cfg.wheel_radius * 0.8f;
        ws->mRadius               = cfg.wheel_radius;
        ws->mWidth                = cfg.wheel_half_width * 2.0f;
        ws->mMaxSteerAngle        = wc.steer ? cfg.max_steer_angle_rad : 0.0f;
        ws->mMaxHandBrakeTorque   = wc.steer ? 0.0f : 4000.f;
        vehicle.mWheels.push_back(ws);
    }

    JPH::Ref<JPH::VehicleConstraint> constraint = new JPH::VehicleConstraint(*body, vehicle);

    // Ray-cast collision tester: projects a ray from each wheel attachment point
    // downward to find the road surface. Layer filter: only hit STATIC geometry.
    auto* tester = new JPH::VehicleCollisionTesterRay(
        (JPH::ObjectLayer)WFPhysLayers::STATIC);
    constraint->SetVehicleCollisionTester(tester);

    gPhysicsSystem->AddConstraint(constraint);

    uint32_t handle = AllocVehicleEntry();
    VehicleEntry& e = gVehicles[handle];
    e.constraint = constraint;
    e.bodyID     = body->GetID();
    e.posCache   = Vector3(Scalar(pos.X()), Scalar(pos.Y()), Scalar(pos.Z()));
    e.rotCache   = rot;
    e.occupied   = true;
    wflifetime::acquire(wflifetime::Kind::Object,&gVehicles,std::uintptr_t(handle)+1,0,"JoltVehicle",__FILE__,__LINE__);
    return handle;
}

void JoltVehicleDestroy(uint32_t handle)
{
    if (handle >= (uint32_t)gVehicles.size() || !gVehicles[handle].occupied) return;
    wflifetime::release(wflifetime::Kind::Object,&gVehicles,std::uintptr_t(handle)+1);
    VehicleEntry& e = gVehicles[handle];
    gPhysicsSystem->RemoveConstraint(e.constraint);
    gBodyInterface->RemoveBody(e.bodyID);
    gBodyInterface->DestroyBody(e.bodyID);
    e.constraint = nullptr;
    e.occupied   = false;
}

void JoltVehicleSetInput(uint32_t handle, float forward, float rightward, float brake)
{
    if (handle >= (uint32_t)gVehicles.size() || !gVehicles[handle].occupied) return;
    auto* ctrl = static_cast<JPH::WheeledVehicleController*>(
        gVehicles[handle].constraint->GetController());
    ctrl->SetDriverInput(forward, rightward, brake, 0.0f);
}

const Vector3& JoltVehicleGetPosition(uint32_t handle)
{
    if (handle >= (uint32_t)gVehicles.size() || !gVehicles[handle].occupied)
        return kZeroVec;
    return gVehicles[handle].posCache;
}

Euler JoltVehicleGetRotation(uint32_t handle)
{
    if (handle >= (uint32_t)gVehicles.size() || !gVehicles[handle].occupied)
        return Euler::zero;
    return gVehicles[handle].rotCache;
}

// Cache position/rotation each world step (called inside JoltWorldStep below).
static void UpdateVehicleCaches()
{
    for (VehicleEntry& e : gVehicles)
    {
        if (!e.occupied) continue;
        JPH::RVec3 p = gBodyInterface->GetCenterOfMassPosition(e.bodyID);
        JPH::Quat  q = gBodyInterface->GetRotation(e.bodyID);
        e.posCache = Vector3(Scalar(p.GetX()), Scalar(p.GetY()), Scalar(p.GetZ()));
        // Extract heading (Z-axis rotation) from quaternion → WF Euler C.
        e.rotCache = FromJph(q);
    }
}

// ---------------------------------------------------------------------------
// Init / shutdown — called by JoltRuntimeInit / JoltRuntimeShutdown (physics_jolt.cc)
// These are called from the existing lifecycle in scripting_stub.cc.

#if SW_DBSTREAM
// JPH::Trace hook. A named function rather than a lambda: GCC cannot convert
// a C-variadic lambda to a function pointer.
static void JoltTraceToStream(const char* inFMT, ...)
{
    char buf[512];
    va_list args;
    va_start(args, inFMT);
    std::vsnprintf(buf, sizeof(buf), inFMT, args);
    va_end(args);
    DBSTREAM3( ccollision << "jolt: " << buf << std::endl; )
}
#endif

void JoltStartLevel()
{
    if (!gPhysicsSystem) return;
    gAccumulator = 0.0f;        // the previous level may have left part of a step
    gFramesStepped = 0;
    gPhysicsSystem->OptimizeBroadPhase();
    DBSTREAM1(
        size_t n = 0;
        for (const BodyEntry& e : gBodies)
            if (e.occupied) ++n;
        ccollision << "jolt: level start with " << n << " bodies" << std::endl;
    )
}

static void DeleteWorld()
{
    delete gPhysicsSystem; gPhysicsSystem = nullptr;
    delete gJobSystem;     gJobSystem     = nullptr;
    delete gTempAllocator; gTempAllocator = nullptr;
    gBodyInterface = nullptr;
}

static void MakeWorld(unsigned bodies, bool threaded)
{
    wflifetime::Scope worldOwner(wflifetime::Persistent);
    // 10 MB temp allocator (Jolt's recommended default); 1024 physics bodies;
    // large-enough body pairs / constraints. ContactConstraintManager grows
    // with body count + step substeps; 2 MB was not enough for snowgoons.
    // Bumped to 4096 on 2026-05-10 for qbert 1344-cube fan-out; reverted to
    // 1024 same day after Phase 1 cube consolidation dropped to 28 bodies.
    // A crowd touches itself everywhere. 160 piled figures (3,680 bodies) overran
    // Jolt's own benchmark setting of 16 pairs and 4 contacts per body.
    const unsigned scale = (bodies + kJoltBodyPoolMax - 1) / kJoltBodyPoolMax;
    const bool crowd = scale > 1;
    gTempAllocator = new JPH::TempAllocatorImpl(scale * 10 * 1024 * 1024);
#ifndef __EMSCRIPTEN__
    if (threaded)
        gJobSystem = new JPH::JobSystemThreadPool(JPH::cMaxPhysicsJobs, JPH::cMaxPhysicsBarriers,
                                                  int(std::min(2u, std::max(2u, std::thread::hardware_concurrency()) - 1)));
    else
#endif
        gJobSystem = new JPH::JobSystemSingleThreaded(JPH::cMaxPhysicsJobs);
    gPhysicsSystem = new JPH::PhysicsSystem();
    gPhysicsSystem->Init(bodies, 0, crowd ? bodies * 32 : 4096, crowd ? bodies * 8 : 4096,
                         gBPLayerInterface, gObjVsBPFilter, gObjPairFilter);
    gPhysicsSystem->SetGravity(JPH::Vec3(0.0f, 0.0f, -9.81f));
    gBodyInterface = &gPhysicsSystem->GetBodyInterface();
    gAccumulator   = 0.0f;
    gFramesStepped = 0;
    gBodyPool      = bodies;
    gThreaded      = threaded;
}

void JoltSizeWorld(unsigned moving, unsigned others)
{
    gShortage = JPH::EPhysicsUpdateError::None;
    const unsigned bodies = moving ? std::max(kJoltBodyPoolMax, moving + others) : kJoltBodyPoolMax;
#ifdef __EMSCRIPTEN__
    const bool threaded = false;
#else
    const bool threaded = moving >= kJoltThreadedBodies;
#endif
    if (!gPhysicsSystem) return;
    if (gPhysicsSystem->GetNumBodies())
    {
        std::fprintf(stderr, "jolt: the previous level left %u bodies behind\n", gPhysicsSystem->GetNumBodies());
        std::abort();
    }
    if (bodies == gBodyPool && threaded == gThreaded) return;
    DeleteWorld();
    MakeWorld(bodies, threaded);
    std::fprintf(stderr, "jolt: world for %u bodies, %s\n", bodies, threaded ? "three threads" : "one thread");
}

void JoltBackendInit()
{
    MakeWorld(kJoltBodyPoolMax, false);
    gBodies.clear();
#if SW_DBSTREAM
    // Route Jolt's own trace output onto the collision stream (debug only;
    // Release keeps Jolt's no-op default).
    JPH::Trace = JoltTraceToStream;
#endif
    DBSTREAM1( ccollision << "jolt: backend ready (gravity -Z)" << std::endl; )
}

void JoltBackendShutdown()
{
    // Destroy all registered bodies.
    for (uint32_t handle = 0; handle < (uint32_t)gBodies.size(); ++handle)
        JoltBodyDestroy(handle);
    gBodies.clear();
    gCharacters.clear();
    gVehicles.clear();
    DeleteWorld();
}

#endif // PHYSICS_ENGINE_JOLT
