// Exercise packed-model lifetime and copy-on-write without needing a GL context.
#include "deformer_test.h"

static void Require(bool condition, const char* message)
{
    if (!condition) {
        std::fprintf(stderr, "static model sharing: %s\n", message);
        std::exit(1);
    }
}

int main(int argc, char** argv)
{
    if (argc != 2) return 2;
    const std::string root = argv[1];
    std::vector<char> scratch(4 << 20), heap(32 << 20);
    _HALScratchLmalloc = new LMalloc(scratch.data(), scratch.size() MEMORY_NAMED(COMMA "share-scratch"));
    LMalloc arena(heap.data(), heap.size() MEMORY_NAMED(COMMA "share-heap"));
    TestCallbacks callbacks;
    auto bytes = ReadFile(root + "/wflevels/aquarium/clownfish_body.iff");
    // Add a packed normal per vertex to the fixture. The second actor
    // loads from the shared slot without reading the NORM chunk itself.
    {
        binistream raw(bytes.data(), bytes.size());
        RenderObject3D fixture(arena, raw, 1, callbacks);
        const unsigned count = fixture.GetVertexCount();
        auto put = [&](size_t offset, unsigned value) {
            for (unsigned i = 0; i < 4; ++i) bytes[offset+i] = char(value >> (8*i));
        };
        const size_t end = bytes.size();
        bytes.resize(end + 8 + 4*count);
        put(4, unsigned(bytes.size()-8));
        put(end, IFFTAG('N','O','R','M'));
        put(end+4, count*4);
        for (unsigned i = 0; i < count; ++i) put(end+8+i*4, 511u << 20);
    }
    std::weak_ptr<SharedStaticModel> slot;
    {
        binistream a(bytes.data(), bytes.size()), b(bytes.data(), bytes.size());
        RenderObject3D first(arena, a, 1, callbacks, &slot);
        RenderObject3D second(arena, b, 1, callbacks, &slot);
        Require(b.tellg() == a.tellg(), "cache hit consumed the wrong byte count");
        Require(slot.use_count() == 2, "expected two owners of a decoded model");
        Require(&first.GetMaterial(0) == &second.GetMaterial(0), "material was duplicated");
        second.SetPhong(1);
        Require(second.InstanceShader(second.GetMaterial(0)).phong, "cache hit lost normals");
        Require(!first.InstanceShader(first.GetMaterial(0)).phong, "shading mode leaked");
        first.receiveLocal = false;
        Require(second.receiveLocal, "lighting flags leaked");
        const float original = second.GetMaterial(0).GetOpacity();
        first.SetMaterialOpacity(0, original);
        Require(slot.use_count() == 2, "no-op detached");
        first.SetMaterialOpacity(0, original > .5f ? .25f : .75f);
        Require(slot.use_count() == 1 && second.GetMaterial(0).GetOpacity() == original &&
                first.GetMaterial(0).GetOpacity() != original, "opacity edit leaked");

        binistream c(bytes.data(), bytes.size());
        RenderObject3D third(arena, c, 1, callbacks, &slot);
        Require(&third.GetMaterial(0) == &second.GetMaterial(0), "original owner was required");
        auto* vertices = third.GetWrittableVertexList();
        auto* faces = third.GetWritableFaceList();
        Require(slot.use_count() == 1, "writable request kept shared ownership");
        Require(vertices != second.GetWrittableVertexList() && faces != second.GetWritableFaceList(),
                "writable arrays alias another actor");
        Require(slot.expired(), "sole writer left mutated model in cache");
    }
    {
        binistream a(bytes.data(), bytes.size());
        RenderObject3D reloaded(arena, a, 1, callbacks, &slot);
        Require(slot.use_count() == 1, "reload failed");
    }
    Require(slot.expired(), "unload retained model");
    auto blob = ReadFile(root + "/wflevels/lava_lamp/blob.iff");
    binistream input(blob.data(), blob.size());
    RenderObject3D morph(arena, input, 2, callbacks, &slot);
    Require(morph.GetMorph() && slot.expired(), "morph data was cached");
    return 0;
}
