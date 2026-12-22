// Frame-profile regression: the backend draws a frame's last batch in
// EndFrame (RenderEnd), after Level::RenderScene has closed the profile frame.
// That batch's draws and triangles must count in the frame they belong to.
// Each case below is a frame whose only batch is the one EndFrame flushes.
// Run on private Xvfb.
#include <gfx/renderer_backend.hp>
#include <gfx/glpipeline/frustum.hp>
#include <array>
#include <math/matrix34.hp>
#include <game/runtime_profile.hp>
#include <game/scene_size_profile.hp>
#include <GL/gl.h>
#include <GL/glx.h>
#include <X11/Xlib.h>
#include <cstdio>
#include <cstdlib>
#include <cmath>

extern RendererBackend* ModernBackendInstance();
extern void ModernBackendSimulateSurfaceLoss();

static void Require(bool ok, const char* what)
{
    if (!ok) { std::fprintf(stderr, "frame_profile_flush_gl: %s\n", what); std::exit(1); }
}

static RBStaticTriangle Triangle(float left)
{
    RBStaticTriangle t = {};
    t.v[0] = {left, -.8f, 0, 1, 0, 0, 0, 0};
    t.v[1] = {left + .3f, -.8f, 0, 1, 0, 0, 0, 0};
    t.v[2] = {left + .15f, .8f, 0, 1, 0, 0, 0, 0};
    t.nz = 1; t.opacity = 1; t.paletteLight = 0xffffff;
    return t;
}

static unsigned long Total(int counter) { return wf_profile::state().totals[counter]; }

static void StaticVisibility(RendererBackend& backend)
{
    backend.SetStaticOptions(true, false, true);
    backend.SetProjection(90, 1, 1, 20);
    auto translate = [&](float x, float y, float z) {
        backend.SetModelView(Matrix34(Vector3(Scalar::FromFloat(x), Scalar::FromFloat(y), Scalar::FromFloat(z))));
    };
    auto t = Triangle(-.15f);
    wf_frustum::Bounds bounds;
    bounds.build(&t, 1);
    // A quarter turn and unequal scales put the left edge on the right plane.
    float clip[] = {0,.5f,0,0, -2,0,0,0, 0,0,1,0, 2.6f,0,0,1};
    Require(!bounds.outside(clip), "tangent rotated box");
    clip[12] += .01f;
    Require(bounds.outside(clip), "rotated box beyond edge");
    auto invalid = t;
    invalid.v[2].x = std::numeric_limits<float>::quiet_NaN();
    bounds.build(&invalid, 1);
    Require(!bounds.outside(clip), "unknown bounds must stay visible");
    auto a = backend.CreateStaticMesh(&t, 1);
    for (auto& v : t.v) { v.r = 0; v.g = 1; }
    auto b = backend.CreateStaticMesh(&t, 1);
    Require(a && b, "static page creation");
    for (int sign : {-1,1}) {
        translate(3*sign, 0, -2);
        Require(backend.StaticMeshOutside(a), "horizontal plane");
        translate(0, 3*sign, -2);
        Require(backend.StaticMeshOutside(a), "vertical plane");
        translate(2*sign, 0, -2);
        Require(!backend.StaticMeshOutside(a), "box crossing edge");
    }
    translate(0,0,-.5f);
    Require(backend.StaticMeshOutside(a), "near plane");
    translate(0,0,-21);
    Require(backend.StaticMeshOutside(a), "far plane");
    backend.SetStaticOptions(false, false, true);
    Require(!backend.StaticMeshOutside(a), "live culling off");

    std::array<unsigned char,64*64*4> expected{}, actual{};
    const unsigned first = 0;
    for (int pass : {0,1,2}) {
        backend.SetStaticOptions(true, pass == 1, true);
        wf_profile::enableFresh();
        wf_profile::begin_frame();
        glViewport(0,0,64,64);
        glDisable(GL_DEPTH_TEST);
        glClearColor(0,0,0,1);
        glClear(GL_COLOR_BUFFER_BIT);
        translate(-1,0,-2);
        backend.DrawStaticTriangles(a, &first, 1, nullptr, true);
        // Consecutive compatible material runs may reuse the same slot.
        backend.DrawStaticTriangles(a, &first, 1, nullptr, true);
        translate(0,0,-2);
        backend.DrawStaticTriangles(b, &first, 1, nullptr, true);
        // Reusing a slot must submit the old matrices before replacing them.
        translate(1,0,-2);
        backend.DrawStaticTriangles(a, &first, 1, nullptr, true);
        backend.EndFrame();
        wf_profile::end_frame();
        wf_profile::begin_frame();
        Require(Total(wf_profile::Draws) == (pass == 1 ? 2 : 3), "draw grouping or slot reuse");
        glReadPixels(0,0,64,64,GL_RGBA,GL_UNSIGNED_BYTE,actual.data());
        Require(actual[4*(32*64+16)] && actual[4*(32*64+32)+1] && actual[4*(32*64+48)],
                "lost instance or incorrect matrix");
        if (!pass) expected = actual;
        else Require(expected == actual, "static batch changed pixels");
    }
    backend.DestroyStaticMesh(a);
    backend.DestroyStaticMesh(b);
    size_t gpu, cpu;
    backend.StaticMeshBytes(gpu,cpu);
    Require(!gpu && glGetError()==GL_NO_ERROR, "static page cleanup");

    backend.SetStaticOptions(true, true, true);
    auto stale = backend.CreateStaticMesh(&t, 1);
    backend.DrawStaticTriangles(stale, &first, 1, nullptr, true);
    ModernBackendSimulateSurfaceLoss();
    Require(!backend.StaticMeshLive(stale), "lost page still live");
    auto fresh = backend.CreateStaticMesh(&t, 1);
    backend.DestroyStaticMesh(stale);
    backend.StaticMeshBytes(gpu,cpu);
    Require(gpu && backend.StaticMeshLive(fresh), "old handle released new page");
    backend.DestroyStaticMesh(fresh);
    backend.StaticMeshBytes(gpu,cpu);
    Require(!gpu && glGetError()==GL_NO_ERROR, "page cleanup after surface loss");
}

int main()
{
    Display* dpy = XOpenDisplay(nullptr);
    Require(dpy, "XOpenDisplay failed");
    int attributes[] = {GLX_RGBA, GLX_RED_SIZE, 8, GLX_GREEN_SIZE, 8,
                        GLX_BLUE_SIZE, 8, GLX_DEPTH_SIZE, 16, GLX_DOUBLEBUFFER, None};
    XVisualInfo* visual = glXChooseVisual(dpy, DefaultScreen(dpy), attributes);
    Require(visual, "glXChooseVisual failed");
    XSetWindowAttributes attr = {};
    attr.colormap = XCreateColormap(dpy, RootWindow(dpy, visual->screen), visual->visual, AllocNone);
    Window win = XCreateWindow(dpy, RootWindow(dpy, visual->screen), 0, 0, 64, 64, 0,
                              visual->depth, InputOutput, visual->visual, CWColormap, &attr);
    XMapWindow(dpy, win); XSync(dpy, False);
    GLXContext context = glXCreateContext(dpy, visual, nullptr, GL_TRUE);
    Require(context && glXMakeCurrent(dpy, win, context), "GL context setup failed");
    glViewport(0, 0, 64, 64);
    glDisable(GL_DEPTH_TEST); glDisable(GL_DITHER);
    RendererBackend* backend = ModernBackendInstance();
    backend->SetLightingEnabled(false); backend->SetFogEnabled(false);
    wf_profile::enableFresh();

    // Streamed: five triangles under one state form one batch, still queued
    // when the frame closes.
    wf_profile::begin_frame();
    for (int i = 0; i < 5; ++i)
    {
        const RBStaticTriangle t = Triangle(-.9f + .35f * i);
        backend->DrawTriangle(t.v[0], t.v[1], t.v[2], t.nx, t.ny, t.nz, nullptr, true, true);
    }
    wf_profile::end_frame();
    backend->EndFrame();
    wf_profile::begin_frame();
    Require(wf_profile::state().frames.size() == 1, "streamed frame not folded at the next begin_frame");
    Require(Total(wf_profile::Draws) == 1, "streamed final batch's draw not counted in its frame");
    Require(Total(wf_profile::Triangles) == 5, "streamed final batch's triangles not counted in its frame");
    Require(Total(wf_profile::Uploads) == 1, "streamed final batch's upload not counted in its frame");

    // Static: three baked triangles drawn as one indexed batch.
    RBStaticTriangle three[3] = {Triangle(-.9f), Triangle(-.2f), Triangle(.5f)};
    RBStaticMeshHandle mesh = backend->CreateStaticMesh(three, 3);
    Require(mesh, "mesh creation failed");
    const unsigned all[3] = {0, 1, 2};
    backend->DrawStaticTriangles(mesh, all, 3, nullptr, true);
    wf_profile::end_frame();
    backend->EndFrame();
    // Paused: the level renders without updating, so end_frame follows
    // end_frame and folds the frame before it.
    wf_profile::end_frame();
    Require(wf_profile::state().frames.size() == 2, "frame not folded by a following end_frame");
    Require(Total(wf_profile::Triangles) == 5 + 3, "static final batch's triangles not counted in its frame");
    Require(Total(wf_profile::StaticDraws) == 1, "static final batch's draw not counted in its frame");
    Require(wf_profile::state().maxima[wf_profile::Triangles] == 5, "per-frame maximum wrong");
    backend->DestroyStaticMesh(mesh);

    using namespace wf_profile;
    RBLighting lighting;
    lighting.levels = 3;
    lighting.divisor = 1;
    auto& grids = sceneSizes();
    for (const char* invalid : {"", "0x240", "-1x9", "10x", "320x240,", "1x1junk", "2147483648x1"})
        Require(!grids.parse(invalid), "invalid scene size accepted");
    Require(grids.parse("320x240,640x540,801x451"), "scene-size list rejected");
    const auto start = SceneSizes::Clock::now();
    Require(grids.select(1920,1080,start).width == 320, "first resolution");
    Require(grids.select(1920,1080,start+std::chrono::seconds(15)).height == 540, "resolution change");
    Require(grids.select(800,400,start+std::chrono::seconds(30)).height == 400, "viewport cap");
    Require(grids.select(1920,1080,start+std::chrono::seconds(45)).width == 320, "resolution wrap");
    Require(grids.parse("640x540"), "single size rejected");
    glViewport(0,0,1920,1080);
    lighting.intensity=.45f;
    backend->BeginLighting(lighting);
    GLint viewport[4];
    glGetIntegerv(GL_VIEWPORT,viewport);
    Require(viewport[2]==640 && viewport[3]==540, "scene grid size");
    backend->ResolveLighting();
    glGetIntegerv(GL_VIEWPORT,viewport);
    Require(viewport[2]==1920 && viewport[3]==1080, "output viewport changed");
    grids = {};
    backend->ReleaseLighting();
    StaticVisibility(*backend);

    glXMakeCurrent(dpy, None, nullptr);
    glXDestroyContext(dpy, context);
    XDestroyWindow(dpy, win);
    XCloseDisplay(dpy);
    std::puts("frame_profile_flush_gl: ok");
    return 0;
}
