// POSE v1. One submission composes bind-space MRPH, joint skinning and
// a model-space travelling wave. See docs/plans/2026-12-21-unified-animation.md.
#ifndef WF_POSE_DEFORM_H
#define WF_POSE_DEFORM_H

#include <array>
#include <cstddef>
#include <cstdint>
#include <vector>
#include <renderassets/morph_deform.h>

namespace wf_render {

constexpr int PoseMaxJoints = 30;
constexpr int PoseMaxBytes = 16 + 52 * PoseMaxJoints + 24 * MorphMaxVertices;
constexpr int PoseMaxChannels = MorphChannels + 3 * PoseMaxJoints + 2;
using PosePoint = std::array<float, 3>;

// Where a joint has carried the mesh: rotation columns, then translation, in
// mesh space. Identity leaves a vertex at bind.
struct JointTransform {
    PosePoint columns[3] = {{1,0,0}, {0,1,0}, {0,0,1}};
    PosePoint translation = {};
};
struct PoseJoint {
    int parent; // -1 or an earlier joint
    PosePoint pivot;
    PosePoint axes[3]; // orthonormal bind axes in mesh coordinates
};
struct PoseBinding {
    uint8_t joints[4], weights[4]; // normalized to 255
};
struct PoseWave {
    PosePoint displacement;
    float sine, cosine; // precomputed phase delay
};
struct PoseData {
    std::vector<PoseJoint> joints;
    std::vector<PoseBinding> skin;
    std::vector<PoseWave> wave;
    // Immutable across poses, including copies of an already posed object.
    std::vector<float> rest;
    std::vector<uint8_t> colours;
    bool morph = false;
    bool Accepts(const float* channels, int count) const;
    int Channels() const {
        return (morph ? MorphChannels : 0) + 3 * int(joints.size()) + (wave.empty() ? 0 : 2);
    }
};

bool ParsePose(const uint8_t* bytes, size_t size, int vertexCount, bool hasMorph,
               PoseData& out, const char*& reason);

class PoseEvaluator {
public:
    bool Bind(const PoseData&, const MorphData*);
    // Channels, in order when present: MRPH, local XYZ turns per joint,
    // then wave phase in turns and amplitude. No allocation after Bind.
    bool Evaluate(const float* channels, int count);
    // The same skinning from solved joints (a ragdoll). Needs a mesh that has
    // joints and no other stage.
    bool EvaluateJoints(const JointTransform* joints, int count);
    const std::vector<PosePoint>& Positions() const { return _positions; }
    const std::vector<uint8_t>& Colours() const { return _morph.Colours(); }
private:
    const PoseData* _data = nullptr;
    MorphEvaluator _morph;
    std::vector<PosePoint> _positions;
};

} // namespace wf_render
#endif
