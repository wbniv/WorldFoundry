// Loaded objects written by pose_model.py, or the full Blender ray via --ray.
#include "deformer_test.h"
#include <renderassets/pose_deform.h>

namespace {
using Status = DeformStatus;
using Kind = DeformKind;
using Channels = std::vector<float>;
#define CHECK(condition) do { if (!(condition)) { \
    std::fprintf(stderr, "pose_deform:%d: %s\n", __LINE__, #condition); std::exit(1); } } while (0)

std::vector<uint32_t> State(RenderActor3D& actor)
{
    std::vector<uint32_t> bytes;
    Capture(actor, bytes, true);
    return bytes;
}

void CheckPosition(const Vertex3D& vertex, float x, float y, float z)
{
    CHECK(std::abs(vertex.position.X().AsFloat() - x) < 1e-5f);
    CHECK(std::abs(vertex.position.Y().AsFloat() - y) < 1e-5f);
    CHECK(std::abs(vertex.position.Z().AsFloat() - z) < 1e-5f);
}

void Exercise(RenderActor3D& actor, Memory& memory, bool ray, bool morph, bool skin, bool wave)
{
    const auto& object = *actor.GetRenderObject();
    const auto* pose = object.GetPose();
    CHECK(pose && pose->morph == morph && !pose->wave.empty() == wave);
    CHECK(pose->joints.size() == (ray ? 5 : skin ? 2 : 0));
    Channels rest;
    if (morph) rest = {0,0,0,0,0,0,1,1,1,1};
    const size_t joint = rest.size();
    if (skin) rest.resize(joint + 3*pose->joints.size());
    if (wave) rest.insert(rest.end(), {0, 0});
    CHECK(int(rest.size()) == pose->Channels());
    auto submit = [&](const Channels& c) { return actor.Deform(Kind::Pose, c.data(), int(c.size())); };
    CHECK(actor.Deform(Kind::Morph, rest.data(), int(rest.size())) == Status::OtherKindBound);
    CHECK(actor.Deform(Kind::Pose, rest.data(), int(rest.size())-1) == Status::BadInput);
    const auto bind = State(actor);
    Channels channels = rest;
    if (morph) { channels[0] = 1; channels[6] = .5f; }
    if (ray) {
        channels[14] = .07f;
        channels[17] = .04f;
        channels[20] = -.07f;
        channels[23] = -.04f;
    } else if (skin) {
        channels[joint+1] = .25f;
        channels[joint+3] = .25f;
    }
    if (wave) { channels[channels.size()-2] = .5f; channels.back() = 1; }
    CHECK(submit(channels) == Status::Ok);
    const auto posed = State(actor);
    CHECK(bind != posed);
    float error = 0;
    CHECK(CheckNormals(actor, error) > 0 && error <= NormalTolerance);
    if (!ray) {
        const auto* vertices = const_cast<RenderObject3D&>(object).GetWrittableVertexList();
        // (2,0,0) + morph Z, then child about (1,0,0), then parent Y, then wave Z.
        const float lift = morph ? 1.f : 0.f;
        CheckPosition(vertices[0], skin ? lift : 2.f, skin ? 1.f : 0.f,
                      (skin ? -1.f : lift) + (wave ? .5f : 0.f));
        CheckPosition(vertices[1], skin ? 0.f : 2.f, 1.f, skin ? -4.f/3.f : 0.f);
        CheckPosition(vertices[2], 0, 0, 0);
        CHECK(vertices[0].color.Red() == (morph ? 64 : 128));
    }
    // Invalid and repeated calls leave the published pose untouched.
    Channels bad = channels;
    bad[0] = std::numeric_limits<float>::quiet_NaN();
    CHECK(submit(bad) == Status::NotFinite);
    if (wave || morph) {
        bad = channels;
        bad[wave ? bad.size()-1 : 0] = 2;
        CHECK(submit(bad) == Status::BadInput);
    }
    CHECK(State(actor) == posed);
    CHECK(submit(channels) == Status::Ok && State(actor) == posed);
    // Copy a posed object. Binding a new controller must still use the original rest pose.
    RenderObject3D copy(memory, object);
    CHECK(copy.GetPose() == pose);
    auto controller = MakeDeformer(Kind::Pose);
    DeformTarget target{copy.GetWrittableVertexList(), copy.GetVertexCount(), copy, 0, nullptr};
    CHECK(controller->Bind(target, rest.data(), int(rest.size())) == Status::Ok);
    CHECK(controller->Pose(target, rest.data(), int(rest.size())) == Status::Ok);
    for (int i = 0; i < target.count; ++i)
        CheckPosition(target.vertices[i], pose->rest[3*i], pose->rest[3*i+1], pose->rest[3*i+2]);
    CHECK(State(actor) == posed);
    CHECK(CheckNormals(actor, error) > 0 && error <= NormalTolerance);
    CHECK(submit(rest) == Status::Ok && State(actor) == bind);
    CHECK(submit(channels) == Status::Ok && State(actor) == posed);
    // A ragdoll hands over solved joints instead: the same two quarter turns.
    const wf_render::JointTransform solved[2] = {{{{0,0,-1}, {0,1,0}, {1,0,0}}, {0,0,0}},
                                                 {{{0,1,0}, {0,0,1}, {1,0,0}}, {0,-1,-1}}};
    if (ray || morph || wave || !skin) {
        CHECK(actor.DeformJoints(solved, 2) == Status::NoMetadata);
        return;
    }
    const auto check = [&] {
        const auto* vertices = const_cast<RenderObject3D&>(object).GetWrittableVertexList();
        CheckPosition(vertices[0], 0, 1, -1);
        CheckPosition(vertices[1], 0, 1, -4.f/3.f);
    };
    CHECK(submit(rest) == Status::Ok && actor.DeformJoints(solved, 1) == Status::NoMetadata);
    CHECK(State(actor) == bind && actor.DeformJoints(solved, 2) == Status::Ok);
    check();
    CHECK(actor.DeformJoints(solved, 2) == Status::Ok);
    check();
    CHECK(CheckNormals(actor, error) > 0 && error <= NormalTolerance);
    CHECK(submit(rest) == Status::Ok && State(actor) == bind);      // either way back to rest
}
} // namespace

int main(int argc, char** argv)
{
    CHECK(argc > 2);
    static std::vector<char> scratch(4 << 20), heap(32 << 20);
    _HALScratchLmalloc = new LMalloc(scratch.data(), scratch.size() MEMORY_NAMED(COMMA "pose-scratch"));
    LMalloc memory(heap.data(), heap.size() MEMORY_NAMED(COMMA "pose-heap"));
    TestCallbacks callbacks;
    const bool ray = !std::strcmp(argv[1], "--ray");
    for (int i = ray ? 2 : 1; i < argc; ++i) {
        std::vector<char> bytes = ReadFile(argv[i]);
        binistream input(bytes.data(), int32(bytes.size()));
        RenderActor3D actor(memory, input, 0, callbacks);
        const std::string path(argv[i]);
        const auto name = path.substr(path.find_last_of("/\\") + 1);
        if (ray || name == "all") Exercise(actor, memory, ray, true, true, true);
        else if (name == "joint" || name == "wave" || name == "joint-wave" ||
                 name == "morph-joint" || name == "morph-wave")
            Exercise(actor, memory, false, name.find("morph") != std::string::npos,
                     name.find("joint") != std::string::npos, name.find("wave") != std::string::npos);
        else {
            CHECK(!actor.GetRenderObject()->GetPose() && !actor.GetRenderObject()->GetMorph());
            CHECK(actor.Deform(Kind::Pose, nullptr, 0) == Status::NoMetadata);
        }
        std::printf("ok %s\n", name.c_str());
    }
}
