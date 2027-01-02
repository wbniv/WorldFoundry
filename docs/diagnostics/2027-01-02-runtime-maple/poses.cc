// Emit one text fixture for the Blender import check. No runtime file format.
#include "../../../wflevels/japanese_maple/runtime_tree.h"
#include <cstdio>

int main() {
    for (unsigned seed : {42u, 43u, 298u, 65535u}) {
        maple::Recipe r;
        r.seed = seed;
        maple::Tree tree;
        if (!maple::generate(tree, r)) return 1;
        std::printf("%u\n", seed);
        for (auto& mesh : tree.mesh) {
            std::printf("%zu %zu\n", mesh.vertices.size(), mesh.faces.size());
            for (auto& v : mesh.vertices) {
                for (auto p : v.pose) std::printf("%.9g %.9g %.9g ", p.x, p.y, p.z);
                std::printf("%.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g\n",
                            v.color.x, v.color.y, v.color.z, v.u, v.v, v.wind.x, v.wind.y, v.wind.z);
            }
            for (auto f : mesh.faces) std::printf("%d %d %d\n", f.a, f.b, f.c);
        }
    }
}
