// The engine's table of global settings (wfsource/source/game/global_settings.cc): which field does what, and the
// difference between a level loading and a player applying a change. Built and run by `task test-global-settings`
// in wf-linux-test:local with plain g++: no renderer, no engine. docs/plans/2026-11-22-global-level-settings.md.
#undef NDEBUG  // the checks below carry side effects
#include <cassert>
#include <cstdio>
#include <string>

#include <game/global_settings.hp>

namespace fpscounter { bool enabled = false; }   // the overlay's flag; the real one is in fps_overlay.cc

namespace {
int checks = 0;
#define CHECK(x) do { assert(x); ++checks; } while (0)

// A holder with one stored field, as a level's settings object presents it after loading.
wfprops::Object holder(uint32_t actor, const std::string& key, const std::string& value, uint8_t kind = 0) {
    wfprops::Object object;
    object.actor = actor;
    object.schema = "TestSettings";
    wfprops::Field field;
    field.id = 130;
    field.kind = kind;
    field.key = field.label = key;
    object.fields.push_back(field);
    object.values[130] = value;
    return object;
}

bool add(wfprops::Registry& registry, wfprops::Object object) {
    std::string error;
    return registry.add(std::move(object), error);
}
}  // namespace

int main() {
    // Framing is opt-in. Edits are local to the current level.
    {
        wfprops::Registry registry;
        CHECK(add(registry, holder(4, "Screen drift", "3")));
        wfglobals::applyAtLoad(registry);
        const auto moving = wfglobals::screenDrift().at(37);
        CHECK(moving.active() && moving.x != 0 && moving.y != 0);
        wfglobals::applyChanged(holder(4, "Drift speed", "200"));
        CHECK(wfglobals::screenDrift().at(18.5).x == moving.x);
        wfglobals::applyChanged(holder(4, "Drift amount", "0"));
        CHECK(!wfglobals::screenDrift().at(37).active());
        wfprops::Registry next;
        wfglobals::applyAtLoad(next);
        CHECK(!wfglobals::screenDrift().at(37).active());
        CHECK(wfglobals::screenDrift().amount == 80 && wfglobals::screenDrift().speed == 100);
    }
    for (int mode = 0; mode < 4; ++mode) {
        wfview::DriftSettings settings{mode, 100, 100};
        for (int t = 0; t < 3600; ++t) {
            const auto frame = settings.at(t);
            CHECK(frame.scale >= 1 && frame.scale <= 1.15101f);
            CHECK(2 * std::abs(frame.x) <= frame.scale - 1);
            CHECK(2 * std::abs(frame.y) <= frame.scale - 1);
            if (!(mode & 1)) CHECK(frame.x == 0 && frame.y == 0);
            if (!(mode & 2)) CHECK(frame.scale == settings.at(0).scale);
        }
        const auto frame = settings.at(42);
        float p[16] = {};
        p[0] = 1; p[5] = 2; p[10] = -1.01f; p[11] = -1; p[14] = -2.02f;
        frame.apply(p);
        CHECK(p[10] == -1.01f && p[11] == -1 && p[14] == -2.02f);
        // Two points on the same eye ray must still meet at the same pixel.
        for (float d : {1.005f, 3.35f}) {
            CHECK(std::abs((p[0]*d*.2f - p[8]*d)/d - (.2f*frame.scale + 2*frame.x)) < 1e-6f);
            CHECK(std::abs((p[5]*d*.2f - p[9]*d)/d - (.4f*frame.scale - 2*frame.y)) < 1e-6f);
        }
    }
    // A renderer sheet can live on any holder. Its live controls are independent
    // and a subsequent level without the sheet does not opt into shared storage.
    {
        wfprops::Registry registry;
        CHECK(add(registry, holder(4, "Frustum culling", "1")));
        CHECK(add(registry, holder(5, "Static batching", "0")));
        CHECK(add(registry, holder(6, "Skip unreachable lights", "1")));
        wfglobals::applyAtLoad(registry);
        CHECK(wfglobals::meshSettings().skipUnreachable);
        wfglobals::applyChanged(holder(6, "Skip unreachable lights", "0"));
        CHECK(!wfglobals::meshSettings().skipUnreachable);
        wfglobals::applyChanged(holder(6, "Skip unreachable lights", "1"));
        CHECK(wfglobals::meshSettings().hasBatchControl);
        CHECK(wfglobals::meshSettings().cull && !wfglobals::meshSettings().batch);
        wfglobals::applyChanged(holder(5, "Static batching", "1"));
        CHECK(wfglobals::meshSettings().cull && wfglobals::meshSettings().batch);
        wfglobals::applyChanged(holder(4, "Frustum culling", "0"));
        CHECK(!wfglobals::meshSettings().cull && wfglobals::meshSettings().batch);
        wfprops::Registry next;
        wfglobals::applyAtLoad(next);
        CHECK(!wfglobals::meshSettings().hasBatchControl);
        CHECK(!wfglobals::meshSettings().skipUnreachable);
        CHECK(!wfglobals::meshSettings().cull && !wfglobals::meshSettings().batch);
    }
    // A new level defaults to filtered sampling; a saved off value and a live
    // edit must take effect, and a subsequent level resets the policy.
    {
        wfprops::Registry registry;
        wfglobals::applyAtLoad(registry);
        CHECK(wfglobals::mipmappingEnabled());
        CHECK(add(registry, holder(4, "Mipmapping", "0")));
        wfglobals::applyAtLoad(registry);
        CHECK(!wfglobals::mipmappingEnabled());
        wfglobals::applyChanged(holder(4, "Mipmapping", "1"));
        CHECK(wfglobals::mipmappingEnabled());
        wfglobals::applyChanged(holder(4, "Mipmapping", "0"));
        CHECK(!wfglobals::mipmappingEnabled());
        wfprops::Registry multiple;
        CHECK(add(multiple, holder(4, "Mipmapping", "0")));
        CHECK(add(multiple, holder(5, "Mipmapping", "1")));
        wfglobals::applyAtLoad(multiple);
        CHECK(!wfglobals::mipmappingEnabled());
        wfprops::Registry nextLevel;
        wfglobals::applyAtLoad(nextLevel);
        CHECK(wfglobals::mipmappingEnabled());
    }
    // A level loads with the setting ticked: the overlay comes on.
    {
        fpscounter::enabled = false;
        wfprops::Registry registry;
        CHECK(add(registry, holder(5, "Show framerate", "1")));
        wfglobals::applyAtLoad(registry);
        CHECK(fpscounter::enabled);
    }
    // A saved off value must also take effect at load, including in a Dream started without the in-level form.
    {
        fpscounter::enabled = true;
        wfprops::Registry registry;
        CHECK(add(registry, holder(5, "Show framerate", "0")));
        wfglobals::applyAtLoad(registry);
        CHECK(!fpscounter::enabled);
    }
    // A level with no holder changes nothing.
    {
        fpscounter::enabled = true;
        wfprops::Registry registry;
        wfglobals::applyAtLoad(registry);
        CHECK(fpscounter::enabled);
        fpscounter::enabled = false;
        wfglobals::applyAtLoad(registry);
        CHECK(!fpscounter::enabled);
    }
    // The player applies a change: exactly what the form says, on or off.
    {
        fpscounter::enabled = false;
        wfglobals::applyChanged(holder(5, "Show framerate", "1"));
        CHECK(fpscounter::enabled);
        wfglobals::applyChanged(holder(5, "Show framerate", "0"));
        CHECK(!fpscounter::enabled);
    }
    // Starting another level applies that level's saved value rather than retaining the previous overlay state.
    {
        fpscounter::enabled = false;
        wfprops::Registry registry;
        CHECK(add(registry, holder(5, "Show framerate", "1")));
        wfglobals::applyAtLoad(registry);
        CHECK(fpscounter::enabled);
        wfprops::Registry next;
        CHECK(add(next, holder(5, "Show framerate", "0")));
        wfglobals::applyAtLoad(next);
        CHECK(!fpscounter::enabled);
    }
    // Two holders that disagree at load: any ticked one turns it on.
    {
        fpscounter::enabled = false;
        wfprops::Registry registry;
        CHECK(add(registry, holder(5, "Show framerate", "0")));
        CHECK(add(registry, holder(6, "Show framerate", "1")));
        wfglobals::applyAtLoad(registry);
        CHECK(fpscounter::enabled);
    }
    // A field with another key, or one that is not stored (a button, a label), is not the global setting.
    {
        fpscounter::enabled = false;
        wfglobals::applyChanged(holder(5, "Something else", "1"));
        CHECK(!fpscounter::enabled);
        wfglobals::applyChanged(holder(5, "Show framerate", "1", 9));   // kind 9: an action, not a stored value
        CHECK(!fpscounter::enabled);
    }
    // A holder whose value is missing (never read) does nothing and does not crash.
    {
        fpscounter::enabled = true;
        wfprops::Object object = holder(5, "Show framerate", "0");
        object.values.clear();
        wfglobals::applyChanged(object);
        CHECK(fpscounter::enabled);
    }
    std::printf("global_settings: %d checks passed\n", checks);
    return 0;
}
