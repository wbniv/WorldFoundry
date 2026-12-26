// Lamps in a place on the real GL backend, against the light worked out here for each pixel
// (docs/plans/2026-12-25-engine-lighting.md, step 1).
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
    // Close to `want` at every pixel.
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
    put(lamp.place, {.4f, .3f, 1.2f}); put(lamp.axis, {0, 0, -1}); lamp.power = .9f; lamp.limit = 1.5f; lamp.reach = 3;
    scene = "a lamp whose colour is black"; check(draw(one, down, 0) == std::vector<float>(N * N, 0), "it lit something");
    check(linked() == 0, "a lamp program was linked without a lit lamp");

    auto plain = [&](V p) { return expected(p, lamp, down); };
    scene = "a lamp"; compare(draw(one, down), plain, .01f, .004f); check(linked() == 1, "not one program");
    scene = "its reach"; lamp.reach = 1.5f; compare(draw(one, down), plain, .01f, .004f); lamp.reach = 3;
    scene = "its beam"; lamp.cone = .5f; put(lamp.axis, unit({-.3f, 0, -1})); compare(draw(one, down), plain, .015f, .004f);
    check(linked() == 2, "a beam has its own program"); lamp.cone = 0;
    scene = "after the lamp has gone"; check(draw({}, down) == sun, "the sun's picture changed"); check(linked() == 2, "it linked a program");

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
    }
    scene = "GL"; check(glGetError() == GL_NO_ERROR, "an error was raised");
    if (failures) { std::fflush(stderr); std::ifstream in(path); std::string line; while (std::getline(in, line)) std::puts(line.c_str()); }
    unlink(path);
    std::puts(failures ? "FAILED" : "ok");
    return failures != 0;
}
