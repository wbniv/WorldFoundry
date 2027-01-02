// jolt_ragdoll.cc — read RAGD v1. The layout is in jolt_ragdoll.hp.

#ifdef PHYSICS_ENGINE_JOLT

#include <physics/jolt/jolt_ragdoll.hp>

#include <cmath>
#include <cstring>

#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wunused-parameter"
#pragma GCC diagnostic ignored "-Wmissing-field-initializers"
#include <Jolt/Physics/Collision/GroupFilterTable.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/CapsuleShape.h>
#include <Jolt/Physics/Collision/Shape/SphereShape.h>
#include <Jolt/Physics/Collision/Shape/StaticCompoundShape.h>
#include <Jolt/Physics/Collision/Shape/TaperedCapsuleShape.h>
#include <Jolt/Physics/Constraints/SwingTwistConstraint.h>
#pragma GCC diagnostic pop

JPH_SUPPRESS_WARNINGS

namespace {

constexpr uint32_t kMaxParts = 30;      // the POSE joint limit
constexpr uint32_t kMaxPoses = 64;
constexpr uint32_t kMaxShapes = 16;

struct Reader
{
    const uint8_t* at;
    const uint8_t* end;
    bool ok = true;

    template<class T> T Get()
    {
        T value{};
        if (size_t(end - at) < sizeof(T)) { ok = false; return value; }
        std::memcpy(&value, at, sizeof(T));
        at += sizeof(T);
        return value;
    }
    uint32_t Count() { return Get<uint32_t>(); }
    float Number()
    {
        const float v = Get<float>();
        if (!std::isfinite(v)) { ok = false; return 0.0f; }
        return v;
    }
    JPH::Vec3 Point() { const float x = Number(), y = Number(); return JPH::Vec3(x, y, Number()); }
    JPH::Vec3 Axis()
    {
        const JPH::Vec3 v = Point();
        if (!v.IsNormalized(1.0e-3f)) { ok = false; return JPH::Vec3::sAxisX(); }
        return v.Normalized();
    }
    JPH::Quat Turn()
    {
        const float x = Number(), y = Number(), z = Number();
        const JPH::Quat q(x, y, z, Number());
        if (!q.IsNormalized(1.0e-3f)) { ok = false; return JPH::Quat::sIdentity(); }
        return q.Normalized();
    }
};

const JPH::ShapeSettings* ReadShape(Reader& in, uint32_t kind)
{
    const JPH::Vec3 size = in.Point();
    if (!in.ok) return nullptr;
    if (kind == 0 && size.ReduceMin() > 0.0f)
        return new JPH::BoxShapeSettings(size, std::min(JPH::cDefaultConvexRadius, 0.1f * size.ReduceMin()));
    if (kind != 1 || size.GetX() < 0.0f || size.GetY() <= 0.0f || size.GetZ() <= 0.0f) return nullptr;
    const float half = size.GetX(), top = size.GetY(), bottom = size.GetZ();
    if (top == bottom && half == 0.0f)
        return new JPH::SphereShapeSettings(top);
    if (top == bottom)
        return new JPH::CapsuleShapeSettings(half, top);
    return new JPH::TaperedCapsuleShapeSettings(half, top, bottom);
}

} // namespace

std::shared_ptr<const RagdollRig> ParseRagdoll(const uint8_t* bytes, size_t size, JPH::ObjectLayer layer,
                                               const char*& reason)
{
    auto fail = [&](const char* why) { reason = why; return nullptr; };
    Reader in{bytes, bytes + size};
    if (in.Count() != 1) return fail("expected RAGD v1");
    const uint32_t count = in.Count(), poses = in.Count();
    if (in.Count() != 0 || count < 1 || count > kMaxParts || poses > kMaxPoses) return fail("rig has a wrong part or pose count");

    auto rig = std::make_shared<RagdollRig>();
    JPH::Ref<JPH::RagdollSettings> settings = new JPH::RagdollSettings;
    JPH::Ref<JPH::Skeleton> skeleton = new JPH::Skeleton;
    JPH::Ref<JPH::GroupFilterTable> filter = new JPH::GroupFilterTable(count);
    std::vector<JPH::Vec3> pivots(count);
    settings->mParts.resize(count);
    for (uint32_t i = 0; i < count; ++i)
    {
        const int parent = in.Get<int32_t>();
        if (!in.ok || parent >= int(i) || (parent < 0) != (i == 0) || parent < -1)
            return fail("rig needs one root and every parent before its child");
        skeleton->AddJoint("", parent);
        JPH::RagdollSettings::Part& part = settings->mParts[i];
        pivots[i] = in.Point();
        const float mass = in.Number();
        const uint32_t apart = in.Count(), shapes = in.Count();
        if (!in.ok || !(mass > 0.0f)) return fail("every rig part needs a mass");
        if (shapes < 1 || shapes > kMaxShapes) return fail("every rig part needs 1 to 16 shapes");
        for (uint32_t other = 0; other < i; ++other)
            if (apart >> other & 1) filter->DisableCollision(other, i);

        JPH::Ref<JPH::SwingTwistConstraintSettings> joint = new JPH::SwingTwistConstraintSettings;
        joint->mPosition1 = joint->mPosition2 = JPH::RVec3(pivots[i]);
        if (parent >= 0)
        {
            joint->mTwistAxis1 = in.Axis();
            joint->mPlaneAxis1 = in.Axis();
            joint->mTwistAxis2 = in.Axis();
            joint->mPlaneAxis2 = in.Axis();
            if (!in.ok || std::abs(joint->mTwistAxis1.Dot(joint->mPlaneAxis1)) > 1.0e-3f
                || std::abs(joint->mTwistAxis2.Dot(joint->mPlaneAxis2)) > 1.0e-3f)
                return fail("rig joint axes must be perpendicular unit vectors");
        }
        else
            in.at += std::min<size_t>(12 * sizeof(float), in.end - in.at);
        joint->mNormalHalfConeAngle = in.Number();
        joint->mPlaneHalfConeAngle  = in.Number();
        joint->mTwistMinAngle       = in.Number();
        joint->mTwistMaxAngle       = in.Number();
        joint->mMaxFrictionTorque   = in.Number();
        JPH::MotorSettings motor;
        motor.mSpringSettings.mFrequency = in.Number();
        motor.mSpringSettings.mDamping   = in.Number();
        motor.SetTorqueLimit(in.Number());
        if (!in.ok || joint->mNormalHalfConeAngle < 0 || joint->mNormalHalfConeAngle > JPH::JPH_PI
            || joint->mPlaneHalfConeAngle < 0 || joint->mPlaneHalfConeAngle > JPH::JPH_PI
            || joint->mTwistMinAngle < -JPH::JPH_PI || joint->mTwistMinAngle > joint->mTwistMaxAngle
            || joint->mTwistMaxAngle > JPH::JPH_PI || joint->mMaxFrictionTorque < 0 || !motor.IsValid())
            return fail("rig joint limits or motor are out of range");
        joint->mSwingMotorSettings = joint->mTwistMotorSettings = motor;
        if (parent >= 0) part.mToParent = joint;

        JPH::Ref<JPH::StaticCompoundShapeSettings> body = new JPH::StaticCompoundShapeSettings;
        for (uint32_t s = 0; s < shapes; ++s)
        {
            const uint32_t kind = in.Count();
            const JPH::Vec3 at = in.Point();
            const JPH::Quat turn = in.Turn();
            const JPH::ShapeSettings* shape = in.ok ? ReadShape(in, kind) : nullptr;
            if (!shape) return fail("rig shape is not a box or capsule with a size");
            body->AddShape(at, turn, shape);
        }
        const auto made = body->Create();
        if (made.HasError()) return fail("Jolt refused a rig shape");
        part.SetShape(made.Get());
        part.mMotionType  = JPH::EMotionType::Dynamic;
        part.mObjectLayer = layer;
        part.mCollisionGroup = JPH::CollisionGroup(filter, 0, i);
        part.mOverrideMassProperties = JPH::EOverrideMassProperties::CalculateInertia;
        part.mMassPropertiesOverride.mMass = mass;
        // Thin limbs of a falling figure can cross the ground within one step.
        part.mMotionQuality = JPH::EMotionQuality::LinearCast;
    }
    for (uint32_t p = 0; p < poses; ++p)
    {
        std::vector<JPH::Mat44> pose(count);
        for (uint32_t i = 0; i < count; ++i)
        {
            const JPH::Quat turn = in.Turn();
            const int parent = skeleton->GetJoint(int(i)).mParentJointIndex;
            if (parent < 0)
            {
                if (!turn.IsClose(JPH::Quat::sIdentity(), 1.0e-6f)) return fail("a pose cannot turn the root: turn the actor");
                pose[i] = JPH::Mat44::sIdentity();
                continue;
            }
            // Turn about the pivot, where the parent has carried it.
            const JPH::Mat44 rotation = JPH::Mat44::sRotation(turn);
            pose[i] = rotation.PostTranslated(pose[parent] * pivots[i] - rotation * pivots[i]);
        }
        rig->poses.push_back(std::move(pose));
    }
    if (!in.ok || in.at != in.end) return fail("rig chunk has a wrong size");

    settings->mSkeleton = skeleton;
    if (!settings->Stabilize()) return fail("Jolt could not stabilize the rig");
    settings->CalculateConstraintPriorities();
    settings->CalculateBodyIndexToConstraintIndex();
    settings->CalculateConstraintIndexToBodyIdxPair();
    rig->settings = settings;
    reason = "";
    return rig;
}

#endif // PHYSICS_ENGINE_JOLT
