// Offline contract experiment. Compile with c++ -std=c++17 tests/generated_mesh_contract.cc
#include "../wflevels/japanese_maple/runtime_tree.h"
#include "../wfsource/source/game/plant_growth.h"
#include <cassert>
#include <cstdio>
#include <limits>

namespace {
template<class Point> bool finite(Point p) {
    return std::isfinite(p.x) && std::isfinite(p.y) && std::isfinite(p.z);
}

// Inspect views in place. Neither provider has to adopt the other's vertex layout.
template<class Parts, class Position>
bool valid(const Parts& parts, Position position) {
    for (const auto& part : parts) {
        const auto count = part.vertices.size();
        if (!count && part.faces.empty()) continue; // Empty spatial cell, unbind its slot.
        if (!count || count >= 32000 || part.faces.empty() || part.faces.size() >= 32000)
            return false;
        for (const auto& v : part.vertices)
            if (!finite(position(v)) || !std::isfinite(v.u) || !std::isfinite(v.v))
                return false;
        for (const auto& f : part.faces)
            if (size_t(f.a) >= count || size_t(f.b) >= count || size_t(f.c) >= count)
                return false;
    }
    return !parts.empty();
}

template<class Parts, class Position>
void exercise(Parts& parts, Position position) {
    assert(valid(parts, position));
    auto active = std::find_if(parts.rbegin(), parts.rend(), [](const auto& p){ return !p.faces.empty(); });
    assert(active != parts.rend());
    auto& last = *active;
    auto& index = last.faces.back().c;
    auto saved = index;
    index = last.vertices.size();
    assert(!valid(parts, position));
    index = saved;
    auto& u = last.vertices.back().u;
    float previous = u;
    u = std::numeric_limits<float>::quiet_NaN();
    assert(!valid(parts, position));
    u = previous;
    auto n = last.faces.size();
    last.faces.resize(32000);
    assert(!valid(parts, position));
    last.faces.resize(n);
    assert(valid(parts, position));
}
}

int main() {
    for (unsigned seed : {0u, 42u, 43u, 65535u}) {
        maple::Recipe recipe;
        recipe.seed = seed;
        maple::Tree tree;
        if (!maple::generate(tree, recipe)) return 1;
        for (unsigned pose = 0; pose < 6; ++pose)
            exercise(tree.mesh, [pose](const maple::Vertex& v){ return v.pose[pose]; });
        for (bool salt : {false, true}) {
            auto shoots = plantgrowth::colonies(seed, salt);
            auto parts = plantgrowth::meshes(seed, salt, shoots);
            for (float age : {0.f, 60.f, 120.f, 30.f})
                exercise(parts, [age](const plantgrowth::Vertex& v){
                    return plantgrowth::deformed(v, age, .25f);
                });
        }
    }
    std::puts("Passed maple, freshwater and marine geometry checks");
}
