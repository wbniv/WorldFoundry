#pragma once

#include "runtime_properties.hpp"
#include <gfx/renderer_backend.hp>
#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdlib>

// One optional provider per level. Use generated member offsets to resolve the
// actual field IDs once, independent of titles, labels and interleaved controls.
namespace wflighting {
struct Settings {
    RBLighting defaults{};
    uint32_t provider = 0;
    std::string name;
    enum Slot {
        Bloom, Intensity, Radius, Threshold, Softness, Quality, Exposure, Scene,
        Conserve, Bake, Reflection, Emission, Resolution, View, Compact, Cull, Count
    };
    std::array<uint32_t, Count> ids{};

    Settings() {
        defaults.intensity = .35f;
        defaults.radius = .25f;
        defaults.threshold = .15f;
        defaults.knee = .5f;
        defaults.levels = 3;
        defaults.compactComposite = defaults.cullLights = true;
    }

    bool requestsPass() const { return defaults.sceneBloom || defaults.exposure != 1.f; }

    template<class Layout>
    bool bind(const wfprops::Object& object, std::string& error, bool allowProfileViews = false) {
        const auto label = object.title + " (" + object.schema + " #" + std::to_string(object.actor) + ")";
        if (provider) {
            error = "Multiple lighting providers: " + name + " and " + label;
            return false;
        }
        // OAD wire kinds: integer 0, enumeration 2, checkbox 4.
        struct Spec { size_t offset; int kind, low, high; };
        const Spec fields[] = {
            {offsetof(Layout, Bloom),4,0,1},
            {offsetof(Layout, Bloomintensity),0,0,200},
            {offsetof(Layout, Bloomradius),0,0,100},
            {offsetof(Layout, Bloomthreshold),0,0,200},
            {offsetof(Layout, Bloomsoftness),0,0,100},
            {offsetof(Layout, Bloomquality),0,1,4},
            {offsetof(Layout, Exposure),0,0,200},
            {offsetof(Layout, Scenebloom),4,0,1},
            {offsetof(Layout, Conserveenergy),4,0,1},
            {offsetof(Layout, Bakedlight),4,0,1},
            {offsetof(Layout, Reflection),4,0,1},
            {offsetof(Layout, Emission),0,0,200},
            {offsetof(Layout, Sceneresolution),2,0,3},
            {offsetof(Layout, Lightingview),0,0,3},
            {offsetof(Layout, Compactcomposite),4,0,1},
            {offsetof(Layout, Culldistantlights),4,0,1},
        };
        static_assert(sizeof(fields)/sizeof(*fields) == Count);
        for (size_t i=0; i<Count; ++i) {
            const auto& s = fields[i];
            auto f = std::find_if(object.fields.begin(), object.fields.end(), [&](const auto& field) {
                return field.stored() && field.oadCommonPointer < 0 && field.oadOffset == s.offset;
            });
            // The GL diagnostic bundle adds color-only and direct output.
            const bool extendedView = allowProfileViews && i == View &&
                                      f != object.fields.end() && f->maximum == 5;
            if (f == object.fields.end() || f->kind != s.kind || f->width != 4 ||
                f->minimum != s.low || (f->maximum != s.high && !extendedView) || !object.get(f->id)) {
                error = "Invalid lighting field in " + label + " at offset " + std::to_string(s.offset);
                return false;
            }
            ids[i] = f->id;
        }
        provider = object.actor;
        name = label;
        refresh(object);
        return true;
    }

    void refresh(const wfprops::Object& object, const std::vector<uint32_t>& changed = {}) {
        if (!provider || provider != object.actor) return;
        if (!changed.empty() && std::none_of(changed.begin(), changed.end(), [&](uint32_t id) {
            return std::find(ids.begin(), ids.end(), id) != ids.end();
        })) return;
        // The registry validates the entire edit before calling changed().
        auto value = [&](Slot slot) { return std::atoi(object.get(ids[slot])->c_str()); };
        auto percent = [&](Slot slot) { return .01f * value(slot); };
        defaults.intensity = value(Bloom) ? percent(Intensity) : 0.f;
        defaults.radius = percent(Radius);
        defaults.threshold = percent(Threshold);
        defaults.knee = percent(Softness);
        defaults.levels = value(Quality);
        defaults.exposure = percent(Exposure);
        defaults.sceneBloom = value(Scene);
        defaults.conserve = value(Conserve);
        defaults.baked = value(Bake);
        defaults.reflection = value(Reflection);
        defaults.power = percent(Emission);
        defaults.divisor = value(Resolution);
        defaults.debug = value(View);
        defaults.compactComposite = value(Compact);
        defaults.cullLights = value(Cull);
    }
};
}
