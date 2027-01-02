// Convert authoring data with the pinned Jolt version, outside the game.
#include <Jolt/Jolt.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/StreamWrapper.h>
#include <Jolt/ObjectStream/ObjectStreamIn.h>
#include <Jolt/Physics/Body/BodyFilter.h>
#include <Jolt/Physics/Collision/CollisionCollectorImpl.h>
#include <Jolt/Physics/Collision/GroupFilterTable.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/CapsuleShape.h>
#include <Jolt/Physics/Collision/Shape/TaperedCapsuleShape.h>
#include <Jolt/Physics/Collision/TransformedShape.h>
#include <Jolt/Physics/Constraints/SwingTwistConstraint.h>
#include <Jolt/Physics/PhysicsScene.h>
#include <Jolt/Physics/Ragdoll/Ragdoll.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Skeleton/SkeletalAnimation.h>
#include <Jolt/Skeleton/SkeletonPose.h>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string_view>
#include <tuple>
#include <vector>

using namespace JPH;

static size_t bake(PhysicsScene &scene, StreamOut &out)
{
    if (!scene.FixInvalidScales())
        return 0;
    scene.SaveBinaryState(out, true, true);
    return scene.GetNumBodies();
}

static size_t bake(RagdollSettings &rig, StreamOut &out)
{
    rig.GetSkeleton()->CalculateParentJointIndices();
    if (!rig.Stabilize())
        return 0;
    rig.CalculateConstraintPriorities();
    rig.SaveBinaryState(out, true, true);
    return rig.mParts.size();
}

static size_t bake(SkeletalAnimation &clip, StreamOut &out)
{
    clip.SaveBinaryState(out);
    return clip.GetAnimatedJoints().size();
}

template<class T>
static bool convert(const char *source, const char *destination)
{
    Ref<T> asset;
    if (!ObjectStreamIn::sReadObject(source, asset) || !asset)
        return false;

    std::stringstream bytes;
    StreamOutWrapper out(bytes);
    const size_t count = bake(*asset, out);
    if (!count || out.IsFailed())
        return false;

    // Check the same binary reader that is available without ObjectStream.
    StreamInWrapper in(bytes);
    auto restored = T::sRestoreFromBinaryState(in);
    if (!restored.IsValid() || in.IsFailed() || bytes.peek() != EOF)
        return false;

    std::ofstream file(destination, std::ios::binary);
    file << bytes.str();
    file.close();
    if (!file)
        return false;
    std::cout << source << "  " << count << " entries, " << bytes.str().size() << " bytes\n";
    return true;
}

// --- Ragdoll JSON for the Blender exporter (wftools/wf_blender/ragdoll_chunk.py).
// Jolt's samples are Y-up and face +Z. World Foundry is Z-up: turn a quarter
// about X, once, here. The root joint becomes the origin.
struct Json {
    std::ostream &out;
    Json &operator<<(const char *text) { out << text; return *this; }
    Json &operator<<(float v) { out << v; return *this; }
    Json &operator<<(Vec3Arg v) { out << '[' << v.GetX() << ", " << v.GetY() << ", " << v.GetZ() << ']'; return *this; }
    Json &operator<<(QuatArg q) { out << '[' << q.GetX() << ", " << q.GetY() << ", " << q.GetZ() << ", " << q.GetW() << ']'; return *this; }
};

static bool figure(const char *source, const char *destination, int poses, char **pose_files)
{
    Ref<RagdollSettings> rig;
    if (!ObjectStreamIn::sReadObject(source, rig) || !rig)
        return false;
    rig->GetSkeleton()->CalculateParentJointIndices();
    const Skeleton &skeleton = *rig->GetSkeleton();
    const auto &parts = rig->mParts;
    const int count = int(parts.size());
    const Quat up = Quat::sRotation(Vec3::sAxisX(), 0.5f * JPH_PI);
    const auto place = [&](Vec3Arg p) { return up * (p - Vec3(parts[0].mPosition)); };
    const auto name = [&](int i) { return skeleton.GetJoint(i).mName.c_str(); };

    std::ofstream file(destination);
    file.precision(9);
    Json json{file};
    json << "{\"parts\": {";
    for (int i = 0; i < count; ++i) {
        const auto &part = parts[i];
        json << (i ? ",\n  \"" : "\n  \"") << name(i) << "\": {\"parent\": ";
        file << skeleton.GetJoint(i).mParentJointIndex;
        json << ", \"at\": " << place(Vec3(part.mPosition)) << ", \"mass\": " << part.GetMassProperties().mMass << ", \"shapes\": [";
        AllHitCollisionCollector<TransformedShapeCollector> leaves;
        part.GetShape()->CollectTransformedShapes(AABox::sBiggest(), Vec3(part.mPosition) + part.mRotation * part.GetShape()->GetCenterOfMass(),
            part.mRotation, Vec3::sOne(), SubShapeIDCreator(), leaves, ShapeFilter());
        for (size_t s = 0; s < leaves.mHits.size(); ++s) {
            const TransformedShape &leaf = leaves.mHits[s];
            Vec3 at(leaf.mShapePositionCOM);
            const Quat turn = leaf.mShapeRotation;
            json << (s ? ", {" : "{");
            if (leaf.mShape->GetSubType() == EShapeSubType::Capsule) {
                const auto *c = static_cast<const CapsuleShape *>(leaf.mShape.GetPtr());
                json << "\"capsule\": " << Vec3(c->GetHalfHeightOfCylinder(), c->GetRadius(), c->GetRadius());
            } else if (leaf.mShape->GetSubType() == EShapeSubType::TaperedCapsule) {
                const auto *c = static_cast<const TaperedCapsuleShape *>(leaf.mShape.GetPtr());
                at -= turn * c->GetCenterOfMass();      // its middle is not its centre of mass
                json << "\"capsule\": " << Vec3(c->GetHalfHeight(), c->GetTopRadius(), c->GetBottomRadius());
            } else if (leaf.mShape->GetSubType() == EShapeSubType::Box) {
                json << "\"box\": " << static_cast<const BoxShape *>(leaf.mShape.GetPtr())->GetHalfExtent();
            } else {
                std::cerr << "Unsupported collider on " << name(i) << '\n';
                return false;
            }
            json << ", \"at\": " << place(at) << ", \"turn\": " << (up * turn).Normalized() << "}";
        }
        json << "], \"touches_not\": [";
        bool first = true;
        for (int j = 0; j < count; ++j)
            if (j != i && !part.mCollisionGroup.CanCollide(parts[j].mCollisionGroup)) {
                json << (first ? "\"" : ", \"") << name(j) << "\"";
                first = false;
            }
        json << "]";
        if (part.mToParent) {
            const auto *j = DynamicCast<SwingTwistConstraintSettings>(part.mToParent.GetPtr());
            if (!j || j->mSpace != EConstraintSpace::WorldSpace
                || !Vec3(j->mPosition1).IsClose(Vec3(part.mPosition), 1.0e-6f) || !Vec3(j->mPosition2).IsClose(Vec3(part.mPosition), 1.0e-6f)) {
                std::cerr << "Unsupported joint on " << name(i) << '\n';
                return false;
            }
            const MotorSettings &m = j->mSwingMotorSettings;
            json << ",\n    \"joint\": {\"twist\": " << up * j->mTwistAxis1 << ", \"plane\": " << up * j->mPlaneAxis1
                 << ", \"own_twist\": " << up * j->mTwistAxis2 << ", \"own_plane\": " << up * j->mPlaneAxis2
                 << ", \"swing\": [" << j->mNormalHalfConeAngle << ", " << j->mPlaneHalfConeAngle
                 << "], \"turn\": [" << j->mTwistMinAngle << ", " << j->mTwistMaxAngle << "], \"friction\": " << j->mMaxFrictionTorque
                 << ", \"motor\": [" << m.mSpringSettings.mFrequency << ", " << m.mSpringSettings.mDamping << ", " << m.mMaxTorqueLimit << "]}";
        }
        json << "}";
    }
    // A pose: each bone's turn away from rest, with the root's own turn taken out.
    std::stringstream roots;
    roots.precision(9);
    Json root_json{roots};
    json << "},\n\"poses\": [";
    for (int p = 0; p < poses; ++p) {
        Ref<SkeletalAnimation> clip;
        if (!ObjectStreamIn::sReadObject(pose_files[p], clip) || !clip)
            return false;
        SkeletonPose pose;
        pose.SetSkeleton(&skeleton);
        clip->Sample(0.0f, pose);
        pose.CalculateJointMatrices();
        const auto turn = [&](int i) {
            return (up * pose.GetJointMatrix(i).GetQuaternion() * parts[i].mRotation.Conjugated() * up.Conjugated()).Normalized();
        };
        const Quat root = turn(0);
        root_json << (p ? ", " : "") << root;
        json << (p ? ",\n  {" : "\n  {");
        std::vector<Vec3> at(count, Vec3::sZero());
        float drift = 0;
        for (int i = 0; i < count; ++i) {
            const int parent = skeleton.GetJoint(i).mParentJointIndex;
            if (i) json << ", ";
            json << "\"" << name(i) << "\": " << (i ? (root.Conjugated() * turn(i)).Normalized() : Quat::sIdentity());
            if (parent < 0) continue;
            at[i] = at[parent] + turn(parent) * up * Vec3(parts[i].mPosition - parts[parent].mPosition);
            drift = std::max(drift, (at[i] - up * (pose.GetJointMatrix(i).GetTranslation() - pose.GetJointMatrix(0).GetTranslation())).Length());
        }
        json << "}";
        std::cout << pose_files[p] << "  bones within " << 1000 * drift << " mm of the source\n";
        if (drift > 0.01f) return false;        // the clip stretches its bones
    }
    json << "],\n\"roots\": [" << roots.str().c_str() << "]}\n";
    file.close();
    return bool(file);
}

// --- Ground JSON: every collision triangle inside a square column around the
// origin, in World Foundry's axes, with shared corners merged. `bodies` holds
// the first triangle of each body.
static bool ground(const char *source, const char *destination, float reach)
{
    Ref<PhysicsScene> scene;
    if (!ObjectStreamIn::sReadObject(source, scene) || !scene || !scene->FixInvalidScales())
        return false;
    std::map<std::tuple<float, float, float>, int> seen;
    std::vector<Vec3> corners;
    std::vector<int> faces, starts;
    const Quat up = Quat::sRotation(Vec3::sAxisX(), 0.5f * JPH_PI);
    for (const BodyCreationSettings &body : scene->GetBodies()) {
        const int start = int(faces.size() / 3);
        AllHitCollisionCollector<TransformedShapeCollector> leaves;
        const Shape *shape = body.GetShape();
        shape->CollectTransformedShapes(AABox::sBiggest(), Vec3(body.mPosition) + body.mRotation * shape->GetCenterOfMass(),
            body.mRotation, Vec3::sOne(), SubShapeIDCreator(), leaves, ShapeFilter());
        for (const TransformedShape &leaf : leaves.mHits) {
            TransformedShape::GetTrianglesContext context;
            leaf.GetTrianglesStart(context, AABox::sBiggest(), RVec3::sZero());
            Float3 batch[3 * 64];
            while (const int count = leaf.GetTrianglesNext(context, 64, batch))
                for (int i = 0; i < count; ++i) {
                    const Vec3 a(batch[3 * i]), b(batch[3 * i + 1]), c(batch[3 * i + 2]);
                    const Vec3 middle = (a + b + c) / 3.0f;
                    if (std::abs(middle.GetX()) > reach || std::abs(middle.GetZ()) > reach)
                        continue;
                    for (const Vec3 &corner : {a, b, c}) {
                        const Vec3 at = up * corner;
                        const auto found = seen.emplace(std::make_tuple(at.GetX(), at.GetY(), at.GetZ()), int(corners.size()));
                        if (found.second) corners.push_back(at);
                        faces.push_back(found.first->second);
                    }
                }
        }
        if (int(faces.size() / 3) > start) starts.push_back(start);
    }
    std::ofstream file(destination);
    Json json{file};
    json << "{\"corners\": [";
    for (size_t i = 0; i < corners.size(); ++i) json << (i ? "," : "") << corners[i];
    json << "],\n\"triangles\": [";
    for (size_t i = 0; i < faces.size(); ++i) { json << (i ? "," : ""); file << faces[i]; }
    json << "],\n\"bodies\": [";
    for (size_t i = 0; i < starts.size(); ++i) { json << (i ? "," : ""); file << starts[i]; }
    json << "]}\n";
    file.close();
    std::cout << source << "  " << faces.size() / 3 << " triangles, " << corners.size() << " corners\n";
    return file && !faces.empty();
}

int main(int argc, char **argv)
{
    const bool is_figure = argc >= 4 && std::string_view(argv[1]) == "figure";
    const bool is_ground = argc == 5 && std::string_view(argv[1]) == "ground";
    if (argc != 4 && !is_figure && !is_ground) {
        std::cerr << "usage: wf_jolt_assets rig|animation|scene source destination\n"
                     "       wf_jolt_assets figure rig.tof destination.json [pose.tof ...]\n"
                     "       wf_jolt_assets ground scene.bof destination.json reach\n";
        return 2;
    }
    RegisterDefaultAllocator();
    Factory::sInstance = new Factory;
    RegisterTypes();
    const std::string_view kind(argv[1]);
    const bool ok = (kind == "rig" && convert<RagdollSettings>(argv[2], argv[3]))
                 || (kind == "animation" && convert<SkeletalAnimation>(argv[2], argv[3]))
                 || (is_figure && figure(argv[2], argv[3], argc - 4, argv + 4))
                 || (is_ground && ground(argv[2], argv[3], std::stof(argv[4])))
                 || (kind == "scene" && convert<PhysicsScene>(argv[2], argv[3]));
    UnregisterTypes();
    delete Factory::sInstance;
    Factory::sInstance = nullptr;
    if (!ok)
        std::cerr << "Could not convert " << argv[2] << " as " << kind << " to " << argv[3] << '\n';
    return ok ? 0 : 1;
}
