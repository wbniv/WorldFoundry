// A settings form that stands in the scene while the level runs (tests/test_standing_form.py).
#include <game/lighting_settings.hp>
#include <game/runtime_property_ui.h>
#include <game/runtime_property_touch.h>
#undef NDEBUG
#include <cassert>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iterator>

enum { Movement = 2, Turn, Raise, Depth = 6, Opacity, Runs, Among, Distance, Spread };

static wfprops::Field row(uint32_t id, int kind, int show, const char* group, const char* key, int low, int high, int value, const char* choices = "")
{
    wfprops::Field f;
    f.id = id; f.kind = uint8_t(kind); f.show = uint8_t(show); f.group = group; f.key = f.label = key;
    f.minimum = low; f.maximum = high; f.width = 4; f.defaultValue = value; f.initial = std::to_string(value); f.choices = choices;
    f.help = std::string("About ") + key;
    return f;
}
static wfprops::Field sheet(uint32_t id, const char* name) { auto f = row(id, 5, 0, name, name, 0, 0, 0); return f; }

// The Form sheet is optional: without it this is any other level's settings object.
static void add(wfprops::Registry& registry, bool form)
{
    wfprops::Object o;
    o.actor = 7; o.schema = "Lamp"; o.title = "Lamp"; o.oadBacked = true;
    o.fields = {sheet(1, "Lighting"), row(Movement, 2, 4, "Lighting", "Movement", 0, 4, 0, "Still|Slow circle|Swing|Minute hand|Follow the day"),
                row(Turn, 0, 2, "Lighting", "Turn", -180, 180, 0), row(Raise, 0, 2, "Lighting", "Raise", -90, 90, 0)};
    if (form) {
        o.fields.push_back(sheet(5, "Form"));
        o.fields.push_back(row(Depth, 0, 2, "Form", "Form depth", 0, 100, 50));
        o.fields.push_back(row(Opacity, 0, 2, "Form", "Form opacity", 0, 100, 70));
        o.fields.push_back(row(Runs, 0, 6, "Form", "Form keeps running", 0, 1, 1));
        o.fields.push_back(row(Among, 0, 6, "Form", "Form depth actor", 0, 32767, 9));
        o.fields.push_back(row(Distance, 0, 2, "Lighting", "Lamp distance", 0, 100, 100));
        o.fields.push_back(row(Spread, 0, 2, "Lighting", "Spread", 10, 100, 100));
    }
    for (const auto& f : o.fields) if (f.stored()) o.values[f.id] = f.initial;
    std::string error;
    const bool added = registry.add(std::move(o), error);
    assert(added);
    registry.object(7)->changed = [&registry](const std::vector<uint32_t>&) { wflighting::refreshLocks(*registry.object(7)); };
}

static uint32_t at(const std::vector<const std::vector<PhonepadRect>*>& layers, float x, float y)
{
    uint32_t colour = 0;
    for (const auto* layer : layers) for (const auto& r : *layer) if (x >= r.x0 && x < r.x1 && y >= r.y0 && y < r.y1) colour = r.rgba;
    return colour;
}

int main(int, char** argv)
{
    std::string error;
    std::ifstream file(argv[1], std::ios::binary);
    const std::vector<uint8_t> atlas((std::istreambuf_iterator<char>(file)), {});     // the font keeps a pointer into it
    const char* fontError = nullptr;
    const bool loaded = wfui::Load(atlas.data(), atlas.size(), fontError);
    assert(loaded);
    auto& host = wfprops::host();
    {   // Any other level: solid, in front, pausing, and nothing changes until Apply.
        wfprops::Registry registry; add(registry, false); host.bind(&registry);
        assert(host.open() && !host.live() && host.pausesLevel() && host.ownsInput() && host.place().solid());
        host.form.edit.set(Turn, "40"); propertyui::inputHost(0);
        assert(*registry.object(7)->get(Turn) == "0");
        host.close();
        assert(host.pausesLevel());                     // until the closing press is let go
        host.gesture(0, .1f);
        assert(!host.pausesLevel() && *registry.object(7)->get(Turn) == "0");
        host.bind(nullptr);
    }
    wfprops::Registry registry; add(registry, true); host.bind(&registry);
    auto now = [&](uint32_t id) { return *registry.object(7)->get(id); };
    assert(host.open() && host.live() && !host.pausesLevel() && host.ownsInput());
    assert(std::abs(host.place().depth - .5f) < 1e-6f && std::abs(host.place().opacity - .7f) < 1e-6f && host.place().actor == 9);
    // A change shows at once; closing without Apply takes it back, and Apply keeps it.
    host.form.edit.set(Turn, "40"); propertyui::inputHost(0);
    assert(now(Turn) == "40");
    host.form.edit.set(Turn, "999"); propertyui::inputHost(0);
    assert(now(Turn) == "40");                          // not a valid value: the level keeps the last good one
    host.form.edit.set(Turn, "41"); propertyui::inputHost(0);
    host.close();
    assert(now(Turn) == "0" && !host.pausesLevel() && host.ownsInput());
    host.gesture(0, .1f);
    assert(!host.ownsInput());
    assert(host.open()); host.form.edit.set(Turn, "55"); propertyui::inputHost(0);
    assert(host.apply() && now(Turn) == "55"); host.gesture(0, .1f);
    // While the time aims the lamp, Turn and Raise are locked, and say why. Still frees them, in the form too.
    assert(host.open()); host.form.edit.set(Movement, "3"); propertyui::inputHost(0);
    const auto* turn = registry.object(7)->field(Turn);
    assert(turn->readonly && !turn->lock.empty() && registry.object(7)->field(Raise)->readonly);
    assert(!host.form.edit.set(Turn, "10") && !registry.set(7, Turn, "10", error));
    host.form.edit.set(Movement, "2"); propertyui::inputHost(0);
    assert(!turn->readonly && turn->lock.empty() && host.form.edit.set(Turn, "10"));
    // Taking back a change made before the lock came down still reaches the locked row.
    propertyui::inputHost(0); host.form.edit.set(Movement, "4"); propertyui::inputHost(0);
    assert(now(Turn) == "10" && turn->readonly);
    host.close(); host.gesture(0, .1f);
    assert(now(Turn) == "55" && now(Movement) == "0" && !turn->readonly);
    // At the far end of Distance the lamp is a sun, which has no beam: Spread is locked until it comes nearer.
    const auto* spread = registry.object(7)->field(Spread);
    wflighting::refreshLocks(*registry.object(7));
    assert(spread->readonly && !spread->lock.empty() && registry.set(7, Distance, "99", error) && !spread->readonly);
    assert(registry.set(7, Spread, "40", error) && registry.set(7, Distance, "100", error) && spread->readonly && now(Spread) == "40");
    // A level that goes away under its open form: nothing is written to it.
    assert(host.open()); host.form.edit.set(Turn, "12"); propertyui::inputHost(0);
    host.bind(nullptr);
    assert(now(Turn) == "12"); registry.set(7, Turn, "0", error); host.bind(&registry); host.gesture(0, .1f);

    // The layers put together are the flat form, whatever has the focus, but for the help line's own backing.
    for (int focus = 0; focus < 5; ++focus) {
        assert(host.open());
        propertyui::touchConfigure(true, 1);
        if (focus == 1) host.form.row = 1;
        if (focus == 2) host.form.rail = true;
        if (focus == 3) host.form.list = true;
        if (focus == 4) { host.form.edit.set(Movement, "3"); propertyui::inputHost(0); host.form.row = 1; }
        for (const bool touch : {false, true}) {
            std::vector<PhonepadRect> flat, unused; std::vector<bitmaptext::Quad> text, none; propertyui::FormLayers layers;
            const int w = 960, h = 540;
            if (touch) {
                const bool a = propertyui::buildTouchHost(w, h, flat, &text), b = propertyui::buildTouchHost(w, h, unused, &none, &layers);
                assert(a && b);
            } else {
                propertyui::build(host.form, false, w, h, flat, &text);
                propertyui::build(host.form, false, w, h, unused, &none, &layers);
            }
            assert(unused.empty() && none.empty() && !layers.backgrounds.empty() && !layers.front.empty());
            assert(text.size() == layers.words.size() + layers.frontWords.size());
            size_t differ = 0;
            for (int y = 0; y < h; ++y) for (int x = 0; x < w; ++x) {
                const float px = x + .5f, py = y + .5f;
                differ += at({&flat}, px, py) != at({&layers.backgrounds, &layers.marks, &layers.front}, px, py);
            }
            if (differ) { std::cerr << "focus " << focus << (touch ? " touch" : " TV") << ": " << differ << " pixels\n"; return 1; }
        }
        propertyui::touchConfigure(false, 1);
        host.close(); host.gesture(0, .1f);
    }

    // Depth: the named actor's nearest point at 0, its middle at half, its farthest at 1, seen from the camera.
    host.world.locate = [](uint32_t actor, wfpick::Candidate& c) {
        if (actor != 9) return false;
        c.bounded = true; c.lo = {-1, 8, -1}; c.hi = {1, 12, 1}; return true; };
    wfpick::Camera camera;                              // at the origin, looking along +Y with Z up
    const float view[16] = {1, 0, 0, 0,  0, 0, -1, 0,  0, 1, 0, 0,  0, 0, 0, 1};
    std::copy(view, view + 16, camera.view);
    float d = 0; wfprops::FormPlace place; place.actor = 9;
    for (const auto& want : {std::pair<float, float>{0.f, 8.f}, {.5f, 10.f}, {1.f, 12.f}}) {
        place.depth = want.first; assert(host.placeDistance(place, camera, d) && std::abs(d - want.second) < 1e-4f); }
    place.actor = 8; assert(!host.placeDistance(place, camera, d));
    host.bind(nullptr);
    std::cout << "ok\n";
}
