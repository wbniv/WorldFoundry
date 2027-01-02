// Convert authoring data with the pinned Jolt version, outside the game.
#include <Jolt/Jolt.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/StreamWrapper.h>
#include <Jolt/ObjectStream/ObjectStreamIn.h>
#include <Jolt/Physics/PhysicsScene.h>
#include <Jolt/Physics/Ragdoll/Ragdoll.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Skeleton/SkeletalAnimation.h>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string_view>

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

int main(int argc, char **argv)
{
    if (argc != 4) {
        std::cerr << "usage: wf_jolt_assets rig|animation|scene source destination\n";
        return 2;
    }
    RegisterDefaultAllocator();
    Factory::sInstance = new Factory;
    RegisterTypes();
    const std::string_view kind(argv[1]);
    const bool ok = (kind == "rig" && convert<RagdollSettings>(argv[2], argv[3]))
                 || (kind == "animation" && convert<SkeletalAnimation>(argv[2], argv[3]))
                 || (kind == "scene" && convert<PhysicsScene>(argv[2], argv[3]));
    UnregisterTypes();
    delete Factory::sInstance;
    Factory::sInstance = nullptr;
    if (!ok)
        std::cerr << "Could not convert " << argv[2] << " as " << kind << " to " << argv[3] << '\n';
    return ok ? 0 : 1;
}
