// Lamps in a place and their shadow blockers on the real GL backend, against the light worked out here for each pixel
// (docs/plans/2026-12-25-engine-lighting.md, steps 1 and 2). Shadows are checked against rays walked through the solids.
#include <gfx/renderer_backend.hp>
#include <gfx/pixelmap.hp>
#include <math/matrix34.hp>
#define GL_GLEXT_PROTOTYPES 1
#include <GL/gl.h>
#define Display XDisplay
#include <GL/glx.h>
#include <X11/Xlib.h>
#undef Display
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <random>
#include <string>
#include <vector>
#include <unistd.h>

extern RendererBackend* ModernBackendInstance();
struct V { float x, y, z; };
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator*(V a, float s) { return {a.x * s, a.y * s, a.z * s}; }
static float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V unit(V a) { return a * (1 / std::sqrt(dot(a, a))); }
static V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static void put(float* out, V v) { out[0] = v.x; out[1] = v.y; out[2] = v.z; }
static V get(const float* v) { return {v[0], v[1], v[2]}; }

static const char* scene = "";
static int failures = 0;
static void check(bool ok, const char* what) { if (!ok) { ++failures; std::fprintf(stdout, "FAIL %s: %s\n", scene, what); } }

constexpr int N = 64;
static RendererBackend* backend;
static const char* logPath;
static int linked()                                     // lamp programs linked so far
{
    std::fflush(stderr); std::ifstream in(logPath); std::string line; int n = 0;
    while (std::getline(in, line)) n += line.find("Lamp program linked") != std::string::npos;
    return n;
}
// The camera: turned about Z and moved, so a lamp or blocker left in world space would show.
static const float turnBy = .5f; static const V moved = {.2f, -.1f, -.05f};
static V world(int x, int y)
{
    const V eye = V{(x + .5f) / N * 2 - 1, (y + .5f) / N * 2 - 1, moved.z} - moved;
    const float c = std::cos(turnBy), s = std::sin(turnBy);
    return {c * eye.x + s * eye.y, -s * eye.x + c * eye.y, 0};
}
static std::vector<float> draw(const RBLamps& lamps, V sunDirection, float brightness = 1)
{
    glClearColor(0, 0, 0, 1); glClear(GL_COLOR_BUFFER_BIT);
    const float c = std::cos(turnBy), s = std::sin(turnBy);
    auto f = [](float v) { return Scalar::FromFloat(v); };
    backend->SetModelView(Matrix34(Vector3(f(c), f(s), f(0)), Vector3(f(-s), f(c), f(0)), Vector3(f(0), f(0), f(1)),
                                   Vector3(f(moved.x), f(moved.y), f(moved.z))));
    backend->SetAmbient(0, 0, 0);
    for (int i = 0; i < RB_MAX_LIGHTS; ++i) {
        const float on = i == 0 ? brightness : 0;
        backend->SetDirLight(i, sunDirection.x, sunDirection.y, sunDirection.z, on, on, on);
    }
    backend->SetLamps(lamps);
    const RBVertex a{-4, -4, 0, 1, 1, 1, 0, 0}, b{4, -4, 0, 1, 1, 1, 0, 0}, d{4, 4, 0, 1, 1, 1, 0, 0}, e{-4, 4, 0, 1, 1, 1, 0, 0};
    backend->DrawTriangle(a, b, d, 0, 0, 1, nullptr);
    backend->DrawTriangle(a, d, e, 0, 0, 1, nullptr);
    backend->EndFrame();
    std::vector<unsigned char> raw(N * N * 4);
    glReadPixels(0, 0, N, N, GL_RGBA, GL_UNSIGNED_BYTE, raw.data());
    std::vector<float> out(N * N);
    for (int i = 0; i < N * N; ++i) out[i] = raw[4 * i] / 255.f;
    return out;
}

static bool solid(const RBBlocker& b, V p)
{
    const V at = p - get(b.frame + 9);
    const float x = dot(at, get(b.frame)), y = dot(at, get(b.frame + 3)), z = dot(at, get(b.frame + 6)), r = std::hypot(x, y);
    switch (b.shape) {
    case RBBlocker::Ring: return std::abs(z) < b.length / 2 && r < b.radius && r > b.inner;
    case RBBlocker::Disc: return std::abs(z) < b.length / 2 && r < b.radius;
    case RBBlocker::Sphere: return dot(at, at) < b.radius * b.radius;
    default: { const float past = std::max(std::abs(z) - b.length / 2, 0.f); return r * r + past * past < b.radius * b.radius; }
    }
}
// The share of the lamp in view past a blocker: rays to points all through the lamp's ball.
static float seen(const RBBlocker& b, V from, const RBLamp& lamp, V direction)
{
    static std::vector<V> ball;
    if (ball.empty()) { std::mt19937 rng(5); std::uniform_real_distribution<float> u(-1, 1);
        while (ball.size() < 150) { const V v{u(rng), u(rng), u(rng)}; if (dot(v, v) < 1) ball.push_back(v); } }
    int clear = 0;
    for (const V v : ball) {
        const V to = (lamp.reach > 0 ? get(lamp.place) - from : direction * 10) + v * lamp.size;
        bool open = true;
        for (float along = .02f, whole = std::min(std::sqrt(dot(to, to)), 4.f); open && along < whole; along += .012f)
            open = !solid(b, from + unit(to) * along);
        clear += open;
    }
    return float(clear) / ball.size();
}
static float expected(V p, const RBLamp& lamp, V direction)
{
    if (lamp.reach <= 0) return direction.z;
    const V to = get(lamp.place) - p; const float d2 = dot(to, to), d = std::sqrt(d2);
    const float fade = std::max(0.f, 1 - d2 / (lamp.reach * lamp.reach));
    float light = lamp.power * fade * fade / (d2 + lamp.power / lamp.limit) * std::max(0.f, to.z / d);
    if (lamp.cone > 0) {
        const float edge = std::cos(lamp.cone), full = edge + (1 - edge) * .35f;
        const float t = std::clamp((-dot(to, get(lamp.axis)) / d - edge) / (full - edge), 0.f, 1.f);
        light *= t * t * (3 - 2 * t);
    }
    return light;
}

int main()
{
    char path[] = "/tmp/lamps-gl-XXXXXX"; const int fd = mkstemp(path); logPath = path; dup2(fd, 2);
    XDisplay* display = XOpenDisplay(nullptr);
    if (!display) { std::puts("XOpenDisplay failed"); return 1; }
    int attrs[] = {GLX_RGBA, GLX_RED_SIZE, 8, GLX_GREEN_SIZE, 8, GLX_BLUE_SIZE, 8, GLX_DOUBLEBUFFER, None};
    XVisualInfo* visual = glXChooseVisual(display, DefaultScreen(display), attrs);
    XSetWindowAttributes wa{};
    wa.colormap = XCreateColormap(display, RootWindow(display, visual->screen), visual->visual, AllocNone);
    Window window = XCreateWindow(display, RootWindow(display, visual->screen), 0, 0, N, N, 0, visual->depth, InputOutput,
                                  visual->visual, CWColormap, &wa);
    XMapWindow(display, window); XSync(display, False);
    GLXContext context = glXCreateContext(display, visual, nullptr, GL_TRUE);
    if (!context || !glXMakeCurrent(display, window, context)) { std::puts("GL context setup failed"); return 1; }
    glViewport(0, 0, N, N); glDisable(GL_DITHER); glDisable(GL_DEPTH_TEST);
    backend = ModernBackendInstance();
    backend->SetLightingEnabled(true); backend->SetFogEnabled(false); backend->SetOpacity(1); backend->SetAlphaCutout(false);

    const V down = unit({.3f, -.2f, 1});                // toward the light
    // Close to `want` at every pixel; `rough` for shadows, whose soft edges are close but not exact.
    auto compare = [&](const std::vector<float>& got, auto want, float worst, float mean) {
        float sum = 0, most = 0;
        for (int y = 0; y < N; ++y) for (int x = 0; x < N; ++x) {
            const float gap = std::abs(got[y * N + x] - std::min(want(world(x, y)), 1.f)); sum += gap; most = std::max(most, gap); }
        std::printf("%-34s largest difference %.3f, mean %.4f\n", scene, most, sum / (N * N));
        check(most <= worst && sum / (N * N) <= mean, "light differs");
    };
    scene = "a sun, no lamp";
    const auto sun = draw({}, down);
    compare(sun, [&](V) { return down.z; }, .01f, .01f);

    RBLamps one; one.lamps = 1; RBLamp& lamp = one.lamp[0];
    put(lamp.place, {.4f, .3f, 1.2f}); put(lamp.axis, {0, 0, -1}); lamp.power = .9f; lamp.limit = 1.5f; lamp.reach = 3; lamp.size = .1f;
    scene = "a lamp whose colour is black"; check(draw(one, down, 0) == std::vector<float>(N * N, 0), "it lit something");
    check(linked() == 0, "a lamp program was linked without a lit lamp");

    auto plain = [&](V p) { return expected(p, lamp, down); };
    scene = "a lamp"; compare(draw(one, down), plain, .01f, .004f); check(linked() == 1, "not one program");
    scene = "its reach"; lamp.reach = 1.5f; compare(draw(one, down), plain, .01f, .004f); lamp.reach = 3;
    scene = "its beam"; lamp.cone = .5f; put(lamp.axis, unit({-.3f, 0, -1})); compare(draw(one, down), plain, .015f, .004f);
    check(linked() == 2, "a beam has its own program"); lamp.cone = 0;
    scene = "after the lamp has gone"; check(draw({}, down) == sun, "the sun's picture changed"); check(linked() == 2, "it linked a program");

    // Each blocker in turn, upright and tilted, under a near lamp and a sun.
    const char* names[] = {"ring", "disc", "sphere", "capsule"};
    lamp.shadows = true; one.blockers = 1; RBBlocker& b = one.blocker[0];
    static char label[80];
    for (int shape = 0; shape < 4; ++shape) for (const bool far : {false, true}) for (const float tilt : {0.f, .6f, 1.45f}) {
        b.shape = RBBlocker::Shape(shape); b.radius = shape < 2 ? .5f : .2f; b.inner = .3f; b.length = shape == 3 ? .7f : .06f;
        const V z{std::sin(tilt), 0, std::cos(tilt)}, x = unit(cross({0, 1, 0}, z));
        put(b.frame, x); put(b.frame + 3, cross(z, x)); put(b.frame + 6, z); put(b.frame + 9, {.1f, .05f, .55f});
        lamp.reach = far ? 0 : 3; lamp.size = far ? .8f : .1f;
        std::snprintf(label, sizeof(label), "%s, tilt %.2f, %s", names[shape], tilt, far ? "sun" : "lamp"); scene = label;
        const auto got = draw(one, down);
        float most = 0, sum = 0; int dark = 0, wrong = 0, open = 0;
        for (int y = 0; y < N; y += 2) for (int x = 0; x < N; x += 2) {
            const V p = world(x, y); const float light = std::min(expected(p, lamp, down), 1.f), part = seen(b, p, lamp, down);
            const float gap = std::abs(got[y * N + x] / light - part); most = std::max(most, gap); sum += gap;
            // The engine takes a soft edge as straight; at a capsule's round end that alone is off by .15.
            if (part == 0) { ++dark; wrong += got[y * N + x] > .2f * light; }
            if (part == 1) { ++open; wrong += got[y * N + x] < .8f * light; }
        }
        const float mean = sum / (N * N / 4);
        std::printf("%-34s largest difference %.3f, mean %.4f; %d points fully blocked, %d fully clear, %d wrong\n", scene, most, mean, dark, open, wrong);
        check(mean < .02f && wrong == 0 && open > 0, "shadow in the wrong place");
        check(tilt > 1 || dark > 0 || shape == 0, "nothing was in shadow");
    }
    scene = "four blockers at once";
    one.blockers = 4; lamp.reach = 3; lamp.size = .1f;
    const V spots[] = {{-.5f, -.5f, .5f}, {.5f, -.4f, .5f}, {-.4f, .5f, .5f}, {.5f, .5f, .5f}};
    for (int j = 0; j < 4; ++j) { one.blocker[j] = b; one.blocker[j].shape = RBBlocker::Shape(j); one.blocker[j].radius = .25f;
        one.blocker[j].inner = .12f; put(one.blocker[j].frame + 9, spots[j]); }
    const auto got = draw(one, down); float sum = 0;
    for (int y = 0; y < N; y += 2) for (int x = 0; x < N; x += 2) {
        float part = 1; for (const RBBlocker& each : one.blocker) part *= seen(each, world(x, y), lamp, down);
        sum += std::abs(got[y * N + x] - plain(world(x, y)) * part); }
    std::printf("%-34s mean difference %.4f\n", scene, sum / (N * N / 4)); check(sum / (N * N / 4) < .02f, "light differs");
    // Under a style or a wash each pixel finds its own place in a blocker's frame; the shadows must not move.
    // Both are set too weak to show.
    for (const int washes : {1, 2, 3}) {
        scene = washes == 1 ? "four blockers under a style" : washes == 2 ? "four blockers under a wash" : "four blockers under both";
        RBStyleShading style = {}; style.eyeToWorld[0] = style.eyeToWorld[5] = style.eyeToWorld[10] = style.eyeToWorld[15] = 1;
        if (washes & 1) style.waterFlags = RBUnderwater::PixelDistance;
        if (washes & 2) style.watercolor.wash = 1e-6f;
        const int before = linked(); backend->SetStyleShading(style);
        const auto have = draw(one, down); float most = 0;
        for (int i = 0; i < N * N; ++i) most = std::max(most, std::abs(have[i] - got[i]));
        std::printf("%-34s largest difference from none %.4f\n", scene, most);
        check(most < 1.5f / 255 && linked() == before + 1, "the shadows moved, or it is not another program");
    }
    backend->SetStyleShading({});
    // A lamp far off is the sun it stands for, in every material: matte, raised paint and both metal highlights.
    backend->SetProjection(60, 1, 1, 20);
    PixelMap white(PixelMap::MEMORY_VIDEO, 2, 2), relief(PixelMap::MEMORY_VIDEO, 2, 2);
    const unsigned short grey[4] = {0x4210, 0x4210, 0x4210, 0x4210}, glossy[4] = {0x421f, 0x521f, 0x429f, 0x421f};
    white.Load(grey, 2, 2); relief.Load(glossy, 2, 2);
    backend->SetTexturePalette(false, 0, 0); backend->SetTextureModulation(false);
    wfshader::Metal().active = true;
    auto surface = [&](const RBLamps& lamps, const wfshader::Binding& material, bool lit) {
        glClear(GL_COLOR_BUFFER_BIT);
        auto f = [](float v) { return Scalar::FromFloat(v); };
        backend->SetModelView(Matrix34(Vector3(f(.1f), f(-.2f), f(-2))));
        const V to = unit({.15f, .35f, 1});
        for (int i = 0; i < RB_MAX_LIGHTS; ++i) backend->SetDirLight(i, to.x, to.y, to.z, i == 0 && lit, i == 0 && lit, i == 0 && lit);
        backend->SetLamps(lamps);
        backend->SetMaterialShader(material);
        const RBVertex a{-3, -3, 0, 1, 1, 1, 0, 0}, b{3, -3, 0, 1, 1, 1, 1, 0}, d{3, 3, 0, 1, 1, 1, 1, 1}, e{-3, 3, 0, 1, 1, 1, 0, 1};
        backend->DrawTriangle(a, b, d, 0, 0, 1, &white); backend->DrawTriangle(a, d, e, 0, 0, 1, &white);
        backend->SetMaterialShader({}); backend->EndFrame();
        std::vector<unsigned char> raw(N * N * 4); glReadPixels(0, 0, N, N, GL_RGBA, GL_UNSIGNED_BYTE, raw.data());
        std::vector<int> out(N * N); for (int i = 0; i < N * N; ++i) out[i] = raw[4 * i];
        return out;
    };
    struct { const char* name; unsigned code; int light; } const kinds[] = {
        {"far lamp, matte", wfshader::STND, 0}, {"far lamp, impasto", wfshader::IMPA, 0},
        {"far lamp, metal, round", wfshader::METL, 1}, {"far lamp, metal, stretched", wfshader::METL, 2}};
    for (const auto& kind : kinds) {
        scene = kind.name;
        wfshader::Binding m; m.code = kind.code; m.light = kind.light;
        if (kind.code == wfshader::IMPA) m.relief = &relief;
        m.strength = 1; m.gloss = .5f; m.roughness = .6f;
        RBLamps away; away.lamps = 1; RBLamp& l = away.lamp[0];
        put(l.place, unit({.15f, .35f, 1}) * 4000); put(l.axis, {0, 0, -1}); l.power = 1.6e7f; l.limit = 1e6f; l.reach = 1e7f;
        const auto want = surface({}, m, true), have = surface(away, m, true);
        int most = 0; for (int i = 0; i < N * N; ++i) most = std::max(most, std::abs(want[i] - have[i]));
        std::printf("%-34s brightest %d, largest difference from the sun %d of 255\n", scene, *std::max_element(want.begin(), want.end()), most);
        check(most <= 2, "a far lamp is not the sun");
        check(kind.code == wfshader::STND || *std::max_element(want.begin(), want.end()) > 160, "no highlight to compare");
        // A strip lights every pixel at least as much as its own middle does, a strip of no length.
        put(l.along, {0, 1e-3f, 0}); const auto dot = surface(away, m, true);
        put(l.along, {0, 600, 0}); const auto strip = surface(away, m, true);
        int wider = 0, darker = 0, lost = 0, apart = 0;
        for (int i = 0; i < N * N; ++i) {
            wider += strip[i] > dot[i] + 2; darker += strip[i] < dot[i] - 2; lost = std::max(lost, dot[i] - strip[i]);
            apart = std::max(apart, std::abs(dot[i] - have[i]));
        }
        std::printf("%-34s as a strip: %d of %d pixels brighter, %d darker, by at most %d; one of no length differs from the point by %d\n",
                    scene, wider, N * N, darker, lost, apart);
        check(kind.code == wfshader::STND ? wider + darker == 0 : wider > 100, "the strip does not reach the highlight");
        check(lost <= 2, "a strip took light away");
    }
    // Reflections: a pool much wider than the highlight, that only adds light.
    {
        scene = "reflections"; wfshader::Metal().steady = false;
        for (const int light : {1, 2}) {
            wfshader::Binding m; m.code = wfshader::METL; m.light = light; m.strength = 1;
            wfshader::Metal().strength = 0; const auto none = surface({}, m, true);
            wfshader::Metal().strength = 1; const auto spot = surface({}, m, true);
            wfshader::Metal().strength = 0; wfshader::Metal().pool = 1; const auto pool = surface({}, m, true);
            wfshader::Metal().strength = 1; wfshader::Metal().pool = 0;
            int darker = 0, wide = 0, narrow = 0;
            const int top = *std::max_element(pool.begin(), pool.end()), peak = *std::max_element(spot.begin(), spot.end());
            for (int i = 0; i < N * N; ++i) { darker += pool[i] < none[i]; wide += pool[i] - none[i] > (top - none[i]) / 2; narrow += spot[i] - none[i] > (peak - none[i]) / 2; }
            std::printf("reflections, shape %d: %d pixels over half as bright as the pool's middle, %d for the highlight, %d darker\n", light, wide, narrow, darker);
            check(!darker && wide > 2 * narrow && top > none[0] + 20, "no wide pool of light");
        }
    }
    // Relief on metal: a picture that says "tilted" is lit like a surface that is. These corners carry no grain, so theirs is
    // eye y, and w (wflevels/triple_axis_tourbillon/metal.py, along_grain) is u: red is minus the tilt along v, green minus that along u.
    {
        wfshader::Metal().strength = 0; wfshader::Metal().relief = 1; wfshader::Metal().steady = false;
        wfshader::Binding m; m.code = wfshader::METL; m.light = 2; m.strength = 1; m.maps = 4; m.gloss = .5f;     // half a page to the right
        for (const V tilt : {V{0, 0, 1}, V{.4f, 0, 1}, V{0, -.6f, 1}, V{-.5f, .3f, 1}}) for (const bool mirrored : {false, true}) for (const bool near : {false, true}) {
            const auto five = [](float v) { return unsigned(std::lround((128 + 120 * v) / 8)); };
            const unsigned short flat = 0x4210, bump = (unsigned short)(five(-tilt.y) << 10 | five(-tilt.x) << 5 | 31);
            const unsigned short page[8] = {flat, flat, bump, bump, flat, flat, bump, bump};
            PixelMap both(PixelMap::MEMORY_VIDEO, 4, 2); both.Load(page, 4, 2);
            const auto held = [&](unsigned v) { return ((v * 8) - 128.f) / 120; };
            const V n = unit({-held(five(-tilt.x)), (mirrored ? -1 : 1) * -held(five(-tilt.y)), 1});
            glClear(GL_COLOR_BUFFER_BIT);
            auto f = [](float v) { return Scalar::FromFloat(v); };
            backend->SetModelView(Matrix34(Vector3(f(0), f(0), f(-2))));
            const V to = unit({.3f, .5f, 1}); const V at{.8f, .9f, -.6f};
            for (int i = 0; i < RB_MAX_LIGHTS; ++i) backend->SetDirLight(i, to.x, to.y, to.z, i == 0, i == 0, i == 0);
            RBLamps lamps; if (near) { lamps.lamps = 1; RBLamp& l = lamps.lamp[0]; put(l.place, at + V{0, 0, 2}); put(l.axis, {0, 0, -1}); l.power = 1.5f; l.limit = 1.5f; l.reach = 9; }
            const float lo = mirrored ? .7f : .3f, hi = 1 - lo;
            constexpr int cells = 24;            // small faces, as a clock has: directions are blended between corners
            const auto corner = [&](int x, int y) { const float u = float(x) / cells, v = float(y) / cells;
                return RBVertex{3 * (2 * u - 1), 3 * (2 * v - 1), 0, 1, 1, 1, .1f + .1f * u, lo + (hi - lo) * v}; };
            const auto draw = [&] {
            backend->SetMaterialShader(m);
            for (int y = 0; y < cells; ++y) for (int x = 0; x < cells; ++x) {
                backend->DrawTriangle(corner(x, y), corner(x + 1, y), corner(x + 1, y + 1), 0, 0, 1, &both);
                backend->DrawTriangle(corner(x, y), corner(x + 1, y + 1), corner(x, y + 1), 0, 0, 1, &both);
            }
            backend->SetMaterialShader({}); };
            std::vector<unsigned char> raw(N * N * 4), again(N * N * 4);
            backend->SetLamps(lamps); draw(); backend->EndFrame();
            glReadPixels(0, 0, N, N, GL_RGBA, GL_UNSIGNED_BYTE, raw.data());
            // The frame after one with relief lays the depth first, and looks the same.
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); backend->SetLamps(lamps);
            check(backend->BeginDepthFirst(), "relief asks for no depth pass"); draw(); backend->EndDepthFirst(); draw(); backend->EndFrame();
            glReadPixels(0, 0, N, N, GL_RGBA, GL_UNSIGNED_BYTE, again.data());
            check(raw == again, "relief looks different after the depth pass");
            float most = 0, spread = 0; const float edge = 2 * std::tan(30 * 3.14159265f / 180);
            for (int y = 0; y < N; ++y) for (int x = 0; x < N; ++x) {
                const V p{((x + .5f) / N * 2 - 1) * edge, ((y + .5f) / N * 2 - 1) * edge, -2};
                const V way = near ? at - p : to; const float d2 = dot(way, way), fade = 1 - d2 / 81;
                const float light = (near ? 1.5f * fade * fade / (d2 + 1) : 1) * std::max(0.f, dot(n, unit(way)));
                const float want = std::min(light, 1.f) * 128 / 255, have = raw[4 * (y * N + x)] / 255.f;
                most = std::max(most, std::abs(have - want)); spread = std::max(spread, want);
            }
            static char label[90]; std::snprintf(label, sizeof(label), "relief %.1f %.1f, %s, %s", tilt.x, tilt.y, mirrored ? "mirrored" : "as made", near ? "lamp" : "sun"); scene = label;
            std::printf("%-40s brightest %.3f, largest difference %.3f\n", scene, spread, most);
            check(most < (near ? .03f : .012f), "a tilted picture is not lit as a tilted surface");
        }
    }
    scene = "GL"; check(glGetError() == GL_NO_ERROR, "an error was raised");
    if (failures) { std::fflush(stderr); std::ifstream in(path); std::string line; while (std::getline(in, line)) std::puts(line.c_str()); }
    unlink(path);
    std::puts(failures ? "FAILED" : "ok");
    return failures != 0;
}
