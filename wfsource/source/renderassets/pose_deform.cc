#include <renderassets/pose_deform.h>

#include <cmath>
#include <cstring>
#include <utility>

namespace wf_render {
namespace {

using Point = PosePoint;
Point Add(Point a, Point b) { return {a[0]+b[0], a[1]+b[1], a[2]+b[2]}; }
Point Scale(Point a, float s) { return {a[0]*s, a[1]*s, a[2]*s}; }
float Dot(Point a, Point b) { return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; }
Point Cross(Point a, Point b) {
    return {a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]};
}
constexpr float Tau = 6.28318530718f;

// Rotations expressed in mesh space about each joint's bind pivot. Composing
// parent * local yields the pose times inverse bind without a per-vertex inverse.
struct Transform : JointTransform {
    Point Rotate(Point p) const {
        return Add(Add(Scale(columns[0], p[0]), Scale(columns[1], p[1])), Scale(columns[2], p[2]));
    }
    Point Apply(Point p) const { return Add(Rotate(p), translation); }
};

Transform ComputeJoint(const PoseJoint& bone, const float* turns, const Transform* parents)
{
    Transform result;
    for (int i = 0; i < 3; ++i) {
        if (turns[i] == 0) continue;
        const float angle = Tau * std::remainder(turns[i], 1.f);
        const float c = std::cos(angle), s = std::sin(angle);
        const Point axis = bone.axes[i];
        for (Point& v : result.columns)
            v = Add(Add(Scale(v, c), Scale(Cross(axis, v), s)), Scale(axis, (1-c)*Dot(axis, v)));
    }
    result.translation = Add(bone.pivot, Scale(result.Rotate(bone.pivot), -1));
    if (bone.parent >= 0) {
        const auto& parent = parents[bone.parent];
        for (Point& v : result.columns) v = parent.Rotate(v);
        result.translation = parent.Apply(result.translation);
    }
    return result;
}

int32_t Read(const uint8_t*& p) {
    int32_t value;
    std::memcpy(&value, p, 4);
    p += 4;
    return value;
}
Point ReadPoint(const uint8_t*& p) {
    return {Read(p)/65536.f, Read(p)/65536.f, Read(p)/65536.f};
}

} // namespace

bool ParsePose(const uint8_t* p, size_t size, int vertexCount, bool hasMorph,
               PoseData& out, const char*& reason)
{
    auto fail = [&](const char* why) { reason = why; return false; };
    if (!p || size < 16 || Read(p) != 1) return fail("expected POSE v1");
    const int n = Read(p), count = Read(p), flags = Read(p);
    if (n <= 0 || n > MorphMaxVertices || n != vertexCount) return fail("wrong vertex count");
    if (count < 0 || count > PoseMaxJoints) return fail("invalid joint count");
    const bool wave = flags & 2;
    if ((flags & ~3) || bool(flags & 1) != hasMorph || (!count && !wave))
        return fail("inconsistent stages");
    if (size != size_t(16 + 52*count + (count ? 8*n : 0) + (wave ? 16*n : 0)))
        return fail("payload size mismatch");

    PoseData data;
    data.morph = hasMorph;
    data.joints.resize(count);
    for (int j = 0; j < count; ++j) {
        auto& joint = data.joints[j];
        joint.parent = Read(p);
        if (joint.parent < -1 || joint.parent >= j) return fail("parent must precede child");
        joint.pivot = ReadPoint(p);
        auto& a = joint.axes;
        for (Point& axis : a) {
            axis = ReadPoint(p);
            const float length = std::sqrt(Dot(axis, axis));
            if (std::abs(length-1) > .0001f) return fail("invalid bind axis");
            axis = Scale(axis, 1/length);
        }
        if (std::abs(Dot(a[0],a[1])) > .0001f || std::abs(Dot(a[0],a[2])) > .0001f ||
            std::abs(Dot(a[1],a[2])) > .0001f || Dot(Cross(a[0],a[1]),a[2]) < 0)
            return fail("invalid bind orientation");
    }
    if (count) {
        data.skin.resize(n);
        for (auto& b : data.skin) {
            int sum = 0;
            for (int k = 0; k < 4; ++k) {
                if (p[k] >= count) return fail("joint index out of range");
                b.joints[k] = p[k];
                sum += b.weights[k] = p[4+k];
            }
            if (sum != 255) return fail("skin weights must sum to 255");
            p += 8;
        }
    }
    if (wave) {
        data.wave.resize(n);
        for (auto& w : data.wave) {
            w.displacement = ReadPoint(p);
            const float delay = Tau * std::remainder(Read(p)/65536.f, 1.f);
            w.sine = std::sin(delay);
            w.cosine = std::cos(delay);
        }
    }
    out = std::move(data);
    reason = "";
    return true;
}

bool PoseData::Accepts(const float* c, int count) const
{
    if (!c || count != Channels()) return false;
    for (int i = 0; i < count; ++i) if (!std::isfinite(c[i])) return false;
    if (morph) {
        for (int i = 0; i < MorphMaxTargets; ++i) if (std::abs(c[i]) > 1) return false;
        for (int i = 6; i < 9; ++i) if (c[i] < 0 || c[i] > 1) return false;
        if (c[9] < 0 || c[9] > 8) return false;
    }
    return wave.empty() || std::abs(c[count-1]) <= 1;
}

bool PoseEvaluator::Bind(const PoseData& data, const MorphData* morph)
{
    const size_t n = data.rest.size()/3;
    if (!n || data.rest.size() != 3*n || data.morph != bool(morph) ||
        (!data.wave.empty() && data.wave.size() != n) ||
        data.joints.size() > PoseMaxJoints || data.skin.size() != (data.joints.empty() ? 0 : n))
        return false;
    if (morph && (data.colours.size() != 3*n ||
        !_morph.Bind(*morph, data.rest.data(), data.colours.data(), int(n)))) return false;
    _positions.resize(n);
    _data = &data;
    return true;
}

static Point Skin(const PoseBinding& b, const Transform* joints, Point p)
{
    Point v = p;
    // Blend displacements so the zero pose preserves rest bits.
    for (int k = 0; k < 4; ++k) {
        if (!b.weights[k]) continue;
        const Point posed = joints[b.joints[k]].Apply(p);
        v = Add(v, Scale(Add(posed, Scale(p, -1)), b.weights[k]/255.f));
    }
    return v;
}

bool PoseEvaluator::EvaluateJoints(const JointTransform* joints, int count)
{
    if (!_data || !joints || !count || count != int(_data->joints.size()) || _data->morph || !_data->wave.empty())
        return false;
    Transform transforms[PoseMaxJoints];
    for (int j = 0; j < count; ++j) static_cast<JointTransform&>(transforms[j]) = joints[j];
    for (size_t i = 0; i < _positions.size(); ++i) {
        const float* p = &_data->rest[3*i];
        _positions[i] = Skin(_data->skin[i], transforms, {p[0], p[1], p[2]});
    }
    return true;
}

bool PoseEvaluator::Evaluate(const float* c, int count)
{
    if (!_data || !_data->Accepts(c, count)) return false;
    const auto& d = *_data;
    const auto* source = &d.rest;
    if (d.morph) {
        _morph.Evaluate(c);
        source = &_morph.Positions();
        c += MorphChannels;
    }
    Transform transforms[PoseMaxJoints];
    for (size_t j = 0; j < d.joints.size(); ++j, c += 3)
        transforms[j] = ComputeJoint(d.joints[j], c, transforms);

    // sin(phase - delay) uses just one sine/cosine pair per actor and frame.
    float sine = 0, cosine = 0;
    if (!d.wave.empty()) {
        const float phase = Tau * std::remainder(c[0], 1.f);
        sine = c[1] * std::sin(phase);
        cosine = c[1] * std::cos(phase);
    }
    for (size_t i = 0; i < _positions.size(); ++i) {
        const Point p = {(*source)[3*i], (*source)[3*i+1], (*source)[3*i+2]};
        Point v = p;
        if (!d.skin.empty()) v = Skin(d.skin[i], transforms, p);
        if (!d.wave.empty()) {
            const auto& w = d.wave[i];
            v = Add(v, Scale(w.displacement, sine*w.cosine - cosine*w.sine));
        }
        _positions[i] = v;
    }
    return true;
}

} // namespace wf_render
