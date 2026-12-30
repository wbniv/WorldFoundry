//=============================================================================
// gfx/gl/android_window.cc: Android EGL + ANativeWindow glue
// Copyright ( c ) 2026 World Foundry Group
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//==============================================================================
// Peer of gl/mesa.cc for the Android target. Exports the same surface that
// display.cc expects (OpenMainWindow, InitWindow, XEventLoop,
// SetX11AutoRepeat) plus AndroidSwapBuffers() and an internal
// WFAndroidCreateEglContext(window) used by native_app_entry.cc.
//============================================================================

// Body is compiled only when included by gl/display.cc on the Android build.
// If a build system (e.g. a directory glob) sweeps the directory and compiles
// this TU directly on desktop, skip it: everything it defines is needed only
// inside display.cc's translation unit.
#if defined(__ANDROID__)

#include <EGL/egl.h>
#include <game/pacing_profile.hp>
#include <game/runtime_profile.hp>
#include <GLES3/gl3.h>
#include <android/log.h>
#include <android/native_window.h>

#include <hal/android/wf_android_export.hp>
#include <gfx/gl/egl_recovery.hp>
#include <hal/phonepad/phonepad_overlay.h>
#include <hal/android/touch_controls.h>
#include <game/ui_font.hp>
#include "android_gpu_timer.hp"
#include <game/loading_events.h>
#include <game/runtime_property_touch.h>
#include <algorithm>

extern "C" void WFAndroidTouchLayout(int,int,androidtouch::Layout*,uint32_t*,float*,float*);

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <unistd.h>
#include <vector>
#if defined(WF_RUNTIME_DIAGNOSTICS)
#include <jni.h>
#endif

static_assert(EGL_RECOVERY_CONTEXT_LOST == EGL_CONTEXT_LOST, "egl_recovery.hp spells EGL_CONTEXT_LOST");

namespace
{

EGLDisplay gEglDisplay = EGL_NO_DISPLAY;
EGLSurface gEglSurface = EGL_NO_SURFACE;
EGLContext gEglContext = EGL_NO_CONTEXT;
EGLConfig  gEglConfig  = nullptr;
ANativeWindow* gNativeWindow = nullptr;

// Touch-control HUD overlay — self-contained GL objects live alongside the
// game's modern backend in the shared EGL context. On EGL_CONTEXT_LOST
// (rare, RebuildEglContext below) these are reset to 0 so HudInit
// lazy-recompiles.
GLuint gHudProg    = 0;
GLuint gHudVao     = 0;
GLuint gHudVbo     = 0;
bool   gHudInited  = false;
bool   gHudEnabled = true;

// Phone-controller overlay (hal/phonepad/phonepad_overlay.h): its own VAO/VBO,
// re-uploaded only when the overlay changes, drawn with the HUD's program.
GLuint gPhoneVao   = 0;
GLuint gPhoneVbo   = 0;
GLsizei gPhoneVerts = 0;

// The level menu (game/level_menu.h): the same, for WFAndroidDrawLevelMenu.
GLuint gMenuVao = 0, gMenuVbo = 0;
GLsizei gMenuVerts = 0;
std::vector<PhonepadRect> gMenuLast;
int gMenuW = 0, gMenuH = 0;

#if defined(WF_RUNTIME_DIAGNOSTICS)
// Raised by DropGlContextReceiver (diagnostic APKs only) on the Java main
// thread, taken by AndroidSwapBuffers on the GL thread.
EglDropRequest gDropRequested;
#endif

#define WF_LOG_TAG "wf_game"
#define WFLOG(fmt, ...) __android_log_print(ANDROID_LOG_INFO, WF_LOG_TAG, fmt, ##__VA_ARGS__)
#define WFLOGE(fmt, ...) __android_log_print(ANDROID_LOG_ERROR, WF_LOG_TAG, fmt, ##__VA_ARGS__)

}  // namespace

// Defined in gfx/glpipeline/backend_modern.cc — safety-net for the rare
// EGL_CONTEXT_LOST path (low-memory driver reset). Clears the modern
// backend's GL-object handles and bumps its texture generation, so the next
// draw recompiles and PixelMap, the UI font and the bitmap presenter
// re-create their textures.
extern "C" void WFAndroidNotifySurfaceLost();

namespace
{

bool CreateEglContext()
{
    gpuTimer = AndroidGpuTimer{}; // EGL destroys the old context’s query objects.
    const EGLint contextAttribs[] = {
        EGL_CONTEXT_CLIENT_VERSION, 3,
        EGL_NONE
    };
    gEglContext = eglCreateContext(gEglDisplay, gEglConfig,
                                   EGL_NO_CONTEXT, contextAttribs);
    if (gEglContext == EGL_NO_CONTEXT)
    {
        WFLOGE("eglCreateContext failed: 0x%x", eglGetError());
        return false;
    }
    return true;
}

// The one in-place rebuild, for a driver loss (a swap or eglMakeCurrent
// reporting EGL_CONTEXT_LOST) and a diagnostic build's debug drop alike.
// Called at a frame boundary (AndroidSwapBuffers, right after the swap) or
// from WFAndroidEglInit, never mid-frame. Drops what is left of the
// context, tells the backend every GL name is dead, forgets the overlays'
// names, then creates a new context and makes it current on the surface
// that already exists: no new window is needed. False leaves no context.
bool RebuildEglContext(const char* reason)
{
    WFLOG("EGL_CONTEXT_LOST (%s) — rebuilding", reason);
    eglMakeCurrent(gEglDisplay, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
    if (gEglContext != EGL_NO_CONTEXT)
    {
        eglDestroyContext(gEglDisplay, gEglContext);
        gEglContext = EGL_NO_CONTEXT;
    }
    WFAndroidNotifySurfaceLost();
    gHudInited = false;
    gHudProg   = 0;
    gHudVao    = 0;
    gHudVbo    = 0;
    gPhoneVao   = 0;
    gPhoneVbo   = 0;
    gPhoneVerts = 0;
    gMenuVao    = 0;
    gMenuVbo    = 0;
    gMenuLast.clear();
    if (!CreateEglContext())
        return false;
    if (!eglMakeCurrent(gEglDisplay, gEglSurface, gEglSurface, gEglContext))
    {
        WFLOGE("EGL context rebuild: eglMakeCurrent failed: 0x%x", eglGetError());
        eglDestroyContext(gEglDisplay, gEglContext);
        gEglContext = EGL_NO_CONTEXT;
        return false;
    }
    WFLOG("EGL context rebuilt in place");
    return true;
}

}  // namespace

// Feeds _halWindow{Width,Height} in hal/android/platform.cc once the surface
// dimensions are known.
extern "C" void WFAndroidSetSurfaceSize(int w, int h);
extern int _halWindowWidth;
extern int _halWindowHeight;

// Driven by native_app_entry.cc on APP_CMD_INIT_WINDOW / TERM_WINDOW.
// Returns true when GL context is live and current.
extern "C" bool WFAndroidEglInit(ANativeWindow* window);
extern "C" void WFAndroidEglTerm();

extern "C" WF_ANDROID_EXPORT bool
WFAndroidEglInit(ANativeWindow* window)
{
    if (!window)
    {
        WFLOGE("WFAndroidEglInit: null window");
        return false;
    }
    gNativeWindow = window;

    const EGLint configAttribs[] = {
        EGL_SURFACE_TYPE, EGL_WINDOW_BIT,
        EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT,
        EGL_RED_SIZE,   8,
        EGL_GREEN_SIZE, 8,
        EGL_BLUE_SIZE,  8,
        EGL_DEPTH_SIZE, 16,
        EGL_NONE
    };

    // First-time setup: display + config + context. Preserved across
    // pause/resume so textures and VBOs in the context survive.
    if (gEglDisplay == EGL_NO_DISPLAY)
    {
        gEglDisplay = eglGetDisplay(EGL_DEFAULT_DISPLAY);
        if (gEglDisplay == EGL_NO_DISPLAY)
        {
            WFLOGE("eglGetDisplay failed");
            return false;
        }
        if (!eglInitialize(gEglDisplay, nullptr, nullptr))
        {
            WFLOGE("eglInitialize failed: 0x%x", eglGetError());
            return false;
        }

        EGLint numConfigs = 0;
        if (!eglChooseConfig(gEglDisplay, configAttribs, &gEglConfig, 1, &numConfigs)
            || numConfigs < 1)
        {
            WFLOGE("eglChooseConfig failed: 0x%x", eglGetError());
            return false;
        }
    }

    if (gEglContext == EGL_NO_CONTEXT && !CreateEglContext())
        return false;

    // Per-surface setup: happens every pause/resume cycle.
    EGLint format = 0;
    eglGetConfigAttrib(gEglDisplay, gEglConfig, EGL_NATIVE_VISUAL_ID, &format);
    ANativeWindow_setBuffersGeometry(window, 0, 0, format);

    gEglSurface = eglCreateWindowSurface(gEglDisplay, gEglConfig, window, nullptr);
    if (gEglSurface == EGL_NO_SURFACE)
    {
        WFLOGE("eglCreateWindowSurface failed: 0x%x", eglGetError());
        return false;
    }

    if (!eglMakeCurrent(gEglDisplay, gEglSurface, gEglSurface, gEglContext))
    {
        const EGLint err = eglGetError();
        WFLOGE("eglMakeCurrent failed: 0x%x", err);
        // EGL_CONTEXT_LOST (0x300E): the driver killed our GL objects on
        // the way back in — rare, but must be recovered from. Rebuild on
        // this surface and make the new context current, once, instead of
        // waiting for another APP_CMD_INIT_WINDOW that may never come.
        if (EglRecoveryAfterMakeCurrent(err) != EGL_INIT_REBUILD_AND_RETRY
            || !RebuildEglContext(EglRecoveryReason(EGL_RECOVERY_REBUILD_DRIVER)))
            return false;
    }

    EGLint w = 0, h = 0;
    eglQuerySurface(gEglDisplay, gEglSurface, EGL_WIDTH,  &w);
    eglQuerySurface(gEglDisplay, gEglSurface, EGL_HEIGHT, &h);
    WFAndroidSetSurfaceSize(w, h);
    WFLOG("EGL surface ready: %dx%d (context %s)",
          w, h, gEglContext == EGL_NO_CONTEXT ? "NEW" : "reused");
    return true;
}

extern "C" void WFAndroidEglRefreshSize()
{
    if (gEglDisplay == EGL_NO_DISPLAY || gEglSurface == EGL_NO_SURFACE) return;
    EGLint w = 0, h = 0;
    if (!eglQuerySurface(gEglDisplay, gEglSurface, EGL_WIDTH, &w) ||
        !eglQuerySurface(gEglDisplay, gEglSurface, EGL_HEIGHT, &h) || w <= 0 || h <= 0) return;
    if (w != _halWindowWidth || h != _halWindowHeight) {
        WFAndroidSetSurfaceSize(w, h);
        WFLOG("EGL surface resized: %dx%d", w, h);
    }
}

extern "C" WF_ANDROID_EXPORT void
WFAndroidEglTerm()
{
    // Pause/background path: destroy only the surface. Context survives,
    // so all its textures, shader programs and VBOs survive. When the
    // user switches back, WFAndroidEglInit creates a new surface and
    // eglMakeCurrent's the existing context onto it — no rebuild needed.
    if (gEglDisplay != EGL_NO_DISPLAY && gEglSurface != EGL_NO_SURFACE)
    {
        eglMakeCurrent(gEglDisplay, EGL_NO_SURFACE, EGL_NO_SURFACE, gEglContext);
        eglDestroySurface(gEglDisplay, gEglSurface);
    }
    gEglSurface   = EGL_NO_SURFACE;
    gNativeWindow = nullptr;
}

// ---- API surface that gl/display.cc expects ---------------------------------

void OpenMainWindow(char* /*title*/)
{
    // NativeActivity owns the window — it's been created (or will be) via
    // WFAndroidEglInit. Nothing to do here.
}

bool InitWindow(int /*xPos*/, int /*yPos*/, int /*xSize*/, int /*ySize*/)
{
    return gEglDisplay != EGL_NO_DISPLAY;
}

// Polled on both rendered and skipped steps. native_app_entry.cc sets the
// pumping hook below; if unset, this is a no-op.
extern "C" void WFAndroidPumpEvents();

void XEventLoop()
{
    WFAndroidPumpEvents();
}

void SetX11AutoRepeat(int /*state*/) {}

// ---- Touch-control HUD overlay ---------------------------------------------
// Self-contained GL state (own shader + VBO) so we don't disturb the game's
// modern backend. Drawn at the end of every frame, just before swap. Shows
// semi-transparent rectangles over the (otherwise invisible) hit-test regions
// wired up in hal/android/native_app_entry.cc — keep in sync with those.

extern int _halWindowWidth;
extern int _halWindowHeight;

namespace
{

const char* kHudVS =
    "#version 300 es\n"
    "layout(location=0) in vec2 a_pos;\n"
    "layout(location=1) in vec4 a_color;\n"
    "out vec4 v_color;\n"
    "void main() {\n"
    "    gl_Position = vec4(a_pos, 0.0, 1.0);\n"
    "    v_color = a_color;\n"
    "}\n";

const char* kHudFS =
    "#version 300 es\n"
    "precision highp float;\n"
    "in vec4 v_color;\n"
    "out vec4 frag;\n"
    "void main() { frag = v_color; }\n";

struct HudVert { float x, y, r, g, b, a; };

GLuint CompileHudShader(GLenum type, const char* src)
{
    GLuint s = glCreateShader(type);
    glShaderSource(s, 1, &src, nullptr);
    glCompileShader(s);
    GLint ok = 0;
    glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
    if (!ok)
    {
        char log[1024] = { 0 };
        glGetShaderInfoLog(s, sizeof(log) - 1, nullptr, log);
        WFLOGE("HUD shader compile failed:\n%s", log);
        glDeleteShader(s);
        return 0;
    }
    return s;
}

void HudInit()
{
    if (gHudInited) return;

    GLuint vs = CompileHudShader(GL_VERTEX_SHADER,   kHudVS);
    GLuint fs = CompileHudShader(GL_FRAGMENT_SHADER, kHudFS);
    gHudProg = glCreateProgram();
    glAttachShader(gHudProg, vs);
    glAttachShader(gHudProg, fs);
    glLinkProgram(gHudProg);
    glDeleteShader(vs);
    glDeleteShader(fs);

    glGenVertexArrays(1, &gHudVao);
    glGenBuffers(1, &gHudVbo);
    glBindVertexArray(gHudVao);
    glBindBuffer(GL_ARRAY_BUFFER, gHudVbo);

    const GLsizei stride = sizeof(HudVert);
    glEnableVertexAttribArray(0);
    glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, stride, (void*)offsetof(HudVert, x));
    glEnableVertexAttribArray(1);
    glVertexAttribPointer(1, 4, GL_FLOAT, GL_FALSE, stride, (void*)offsetof(HudVert, r));

    glBindVertexArray(0);
    glBindBuffer(GL_ARRAY_BUFFER, 0);

    gHudInited = true;
}

// Pixel coords (origin top-left, Y down) → NDC (origin center, Y up).
void PushHudRect(std::vector<HudVert>& v,
                 float x0, float y0, float x1, float y1,
                 float w, float h,
                 float r, float g, float b, float a)
{
    const float nx0 = (x0 / w) * 2.0f - 1.0f;
    const float nx1 = (x1 / w) * 2.0f - 1.0f;
    const float ny0 = 1.0f - (y0 / h) * 2.0f;   // top
    const float ny1 = 1.0f - (y1 / h) * 2.0f;   // bottom
    v.push_back({nx0, ny0, r, g, b, a});
    v.push_back({nx1, ny0, r, g, b, a});
    v.push_back({nx1, ny1, r, g, b, a});
    v.push_back({nx0, ny0, r, g, b, a});
    v.push_back({nx1, ny1, r, g, b, a});
    v.push_back({nx0, ny1, r, g, b, a});
}

void PushHudDisc(std::vector<HudVert>& v,float cx,float cy,float radius,
                 float w,float h,float r,float g,float b,float a)
{
    const float nx=cx/w*2-1,ny=1-cy/h*2;
    for(int i=0;i<48;++i) {
        const float angle=i*6.2831853f/48,next=(i+1)*6.2831853f/48;
        v.push_back({nx,ny,r,g,b,a});
        v.push_back({(cx+std::cos(angle)*radius)/w*2-1,1-(cy+std::sin(angle)*radius)/h*2,r,g,b,a});
        v.push_back({(cx+std::cos(next)*radius)/w*2-1,1-(cy+std::sin(next)*radius)/h*2,r,g,b,a});
    }
}

}  // namespace

// native_app_entry.cc calls this after AConfiguration_getUiModeType — suppress
// the HUD on Google TV / Android TV where input is gamepad-only.
extern "C" WF_ANDROID_EXPORT void
WFAndroidSetHudEnabled(int enabled)
{
    gHudEnabled = (enabled != 0);
}

extern "C" void
WFAndroidDrawHUD()
{
    if (!gHudEnabled) return;
    if (wfprops::host().modal) return;
    const int w = _halWindowWidth;
    const int h = _halWindowHeight;
    if (w <= 0 || h <= 0) return;

    HudInit();
    if (gHudProg == 0) return;

    const float fw = float(w);
    const float fh = float(h);

    // Rendering and input use the same density-aware control geometry.
    std::vector<HudVert> verts;
    std::vector<bitmaptext::Quad> glyphs;
    androidtouch::Layout layout;uint32_t held=0;float stickX=0,stickY=0;
    WFAndroidTouchLayout(w,h,&layout,&held,&stickX,&stickY);
    if(!layout.valid)return;
    // A story card hides the stick, B and D (androidtouch::reading); A and C stay, lighter, so
    // the corner of a full page reads through them.
    const bool reading=!layout.stick;
    if(layout.stick) {
        const float radius=androidtouch::stickRadius(layout),cx=(layout.pad.x0+layout.pad.x1)/2,cy=(layout.pad.y0+layout.pad.y1)/2;
        PushHudDisc(verts,cx,cy,radius,fw,fh,.42f,.50f,.62f,.65f);
        PushHudDisc(verts,cx,cy,radius-layout.cell*.03f,fw,fh,.05f,.075f,.125f,.55f);
        const bool moving=(held&(androidtouch::Up|androidtouch::Down|androidtouch::Left|androidtouch::Right))!=0;
        const float knobRadius=layout.cell*.6f,travel=radius-knobRadius;
        PushHudDisc(verts,cx+stickX*travel,cy+stickY*travel,knobRadius,fw,fh,
                    moving?.42f:.22f,moving?.62f:.32f,moving?.85f:.46f,.85f);
    }
    for(int i=4;i<8;++i) {
        const auto& control=layout.controls[i];
        if(!androidtouch::shown(layout,control))continue;
        const auto& r=control.rect;
        const bool action=control.bit<=androidtouch::D;
        const float alpha=(held&control.bit)?0.85f:reading?0.30f:0.55f;
        PushHudRect(verts,r.x0,r.y0,r.x1,r.y1,fw,fh,
                    action?0.20f:0.38f,action?0.28f:0.38f,action?0.43f:0.38f,alpha);
        // The label in the UI font's SemiBold 36 (game/ui_font.hp), centred, its capitals as
        // tall as the old stroke font's (7/16 of the button's width).
        wfui::Transform t;
        t.s=7.0f*(r.x1-r.x0)/16.0f/(0.7f*36.0f);
        t.ox=(r.x0+r.x1)*0.5f;t.oy=(r.y0+r.y1)*0.5f;
        wfui::TextBytes(glyphs,0,0,wfui::BodyBold,reading?0xFFFFFF99u:0xFFFFFFF2u,control.label,std::strlen(control.label),wfui::Middle,wfui::Centre,t);
    }
    if(propertyui::touchEnabled()&&wfprops::host().available()) {
        auto r=propertyui::touchEntryRect(w,h);
        PushHudRect(verts,r.x0,r.y0,r.x1,r.y1,fw,fh,.15f,.32f,.22f,.9f);
        wfui::Transform t;
        const float labelWidth=wfui::Width(wfui::BodyBold,"Settings");
        t.s=std::min((r.y1-r.y0)/58.f,(r.x1-r.x0-20.f)/std::max(1.f,labelWidth));
        t.ox=(r.x0+r.x1)*.5f;t.oy=(r.y0+r.y1)*.5f;
        wfui::Text(glyphs,0,0,wfui::BodyBold,0xffffffffu,"Settings",wfui::Middle,wfui::Centre,t);
    }

    // Save minimal GL state we'll touch.
    GLboolean prevBlend   = glIsEnabled(GL_BLEND);
    GLboolean prevDepth   = glIsEnabled(GL_DEPTH_TEST);
    GLboolean prevCull    = glIsEnabled(GL_CULL_FACE);

    glDisable(GL_DEPTH_TEST);
    glDisable(GL_CULL_FACE);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);

    glUseProgram(gHudProg);
    glBindVertexArray(gHudVao);
    glBindBuffer(GL_ARRAY_BUFFER, gHudVbo);
    glBufferData(GL_ARRAY_BUFFER,
                 GLsizeiptr(verts.size() * sizeof(HudVert)),
                 verts.data(),
                 GL_STREAM_DRAW);
    glDrawArrays(GL_TRIANGLES, 0, GLsizei(verts.size()));

    glBindVertexArray(0);
    glBindBuffer(GL_ARRAY_BUFFER, 0);
    glUseProgram(0);

    if (!prevBlend) glDisable(GL_BLEND);
    if ( prevDepth) glEnable(GL_DEPTH_TEST);
    if ( prevCull)  glEnable(GL_CULL_FACE);
    wfui::Draw(glyphs, w, h);
}

// Defined in hal/android/native_app_entry.cc.
extern "C" int WFAndroidPhoneOverlayRects(int w, int h, const PhonepadRect** rects, int* changed,
                                          const bitmaptext::Quad** glyphs, int* glyphCount);

// The phone-controller panel and toasts (Phase E of docs/plans/2026-09-30-aquarium-chromecast.md),
// drawn over the game like the touch HUD but also on TV, where the HUD is off.
extern "C" void
WFAndroidDrawPhoneOverlay()
{
    const int w = _halWindowWidth;
    const int h = _halWindowHeight;
    if (w <= 0 || h <= 0) return;
    const PhonepadRect* rects = nullptr;
    const bitmaptext::Quad* glyphs = nullptr;
    int changed = 0, glyphCount = 0;
    const int n = WFAndroidPhoneOverlayRects(w, h, &rects, &changed, &glyphs, &glyphCount);
    if (n <= 0) { gPhoneVerts = 0; return; }

    HudInit();
    if (gHudProg == 0) return;
    if (gPhoneVao == 0)
    {
        glGenVertexArrays(1, &gPhoneVao);
        glGenBuffers(1, &gPhoneVbo);
        glBindVertexArray(gPhoneVao);
        glBindBuffer(GL_ARRAY_BUFFER, gPhoneVbo);
        const GLsizei stride = sizeof(HudVert);
        glEnableVertexAttribArray(0);
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, stride, (void*)offsetof(HudVert, x));
        glEnableVertexAttribArray(1);
        glVertexAttribPointer(1, 4, GL_FLOAT, GL_FALSE, stride, (void*)offsetof(HudVert, r));
        glBindVertexArray(0);
        changed = 1;
    }
    if (changed || gPhoneVerts == 0)
    {
        std::vector<HudVert> verts;
        verts.reserve(size_t(n) * 6);
        const float fw = float(w), fh = float(h);
        for (int i = 0; i < n; ++i)
        {
            const PhonepadRect& r = rects[i];
            PushHudRect(verts, r.x0, r.y0, r.x1, r.y1, fw, fh,
                        float((r.rgba >> 24) & 255) / 255.0f, float((r.rgba >> 16) & 255) / 255.0f,
                        float((r.rgba >> 8) & 255) / 255.0f, float(r.rgba & 255) / 255.0f);
        }
        glBindBuffer(GL_ARRAY_BUFFER, gPhoneVbo);
        glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(verts.size() * sizeof(HudVert)), verts.data(), GL_STATIC_DRAW);
        glBindBuffer(GL_ARRAY_BUFFER, 0);
        gPhoneVerts = GLsizei(verts.size());
    }

    GLboolean prevBlend = glIsEnabled(GL_BLEND);
    GLboolean prevDepth = glIsEnabled(GL_DEPTH_TEST);
    GLboolean prevCull  = glIsEnabled(GL_CULL_FACE);
    glDisable(GL_DEPTH_TEST);
    glDisable(GL_CULL_FACE);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glUseProgram(gHudProg);
    glBindVertexArray(gPhoneVao);
    glDrawArrays(GL_TRIANGLES, 0, gPhoneVerts);
    glBindVertexArray(0);
    glUseProgram(0);
    if (!prevBlend) glDisable(GL_BLEND);
    if ( prevDepth) glEnable(GL_DEPTH_TEST);
    if ( prevCull)  glEnable(GL_CULL_FACE);
    wfui::Draw(glyphs, glyphCount, w, h);
}

// The level menu (game/level_menu.h; docs/plans/2026-10-01-level-menu-selector.md):
// called by WFGame::RunLevelMenu between RenderBegin and RenderEnd, with the menu's
// rectangles for the w x h surface. Same HUD program as the phone panel; its own
// VAO/VBO, re-uploaded only when the rectangles change.
extern "C" void
WFAndroidDrawLevelMenu(const PhonepadRect* rects, int n, int w, int h)
{
    if (w <= 0 || h <= 0 || n <= 0) return;
    HudInit();
    if (gHudProg == 0) return;
    bool changed = gMenuVao == 0 || w != gMenuW || h != gMenuH || size_t(n) != gMenuLast.size()
                   || std::memcmp(gMenuLast.data(), rects, size_t(n) * sizeof(PhonepadRect)) != 0;
    if (gMenuVao == 0)
    {
        glGenVertexArrays(1, &gMenuVao);
        glGenBuffers(1, &gMenuVbo);
        glBindVertexArray(gMenuVao);
        glBindBuffer(GL_ARRAY_BUFFER, gMenuVbo);
        const GLsizei stride = sizeof(HudVert);
        glEnableVertexAttribArray(0);
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, stride, (void*)offsetof(HudVert, x));
        glEnableVertexAttribArray(1);
        glVertexAttribPointer(1, 4, GL_FLOAT, GL_FALSE, stride, (void*)offsetof(HudVert, r));
        glBindVertexArray(0);
    }
    if (changed)
    {
        std::vector<HudVert> verts;
        verts.reserve(size_t(n) * 6);
        const float fw = float(w), fh = float(h);
        for (int i = 0; i < n; ++i)
        {
            const PhonepadRect& r = rects[i];
            PushHudRect(verts, r.x0, r.y0, r.x1, r.y1, fw, fh,
                        float((r.rgba >> 24) & 255) / 255.0f, float((r.rgba >> 16) & 255) / 255.0f,
                        float((r.rgba >> 8) & 255) / 255.0f, float(r.rgba & 255) / 255.0f);
        }
        glBindBuffer(GL_ARRAY_BUFFER, gMenuVbo);
        glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(verts.size() * sizeof(HudVert)), verts.data(), GL_STATIC_DRAW);
        glBindBuffer(GL_ARRAY_BUFFER, 0);
        gMenuVerts = GLsizei(verts.size());
        gMenuLast.assign(rects, rects + n);
        gMenuW = w;
        gMenuH = h;
    }
    GLboolean prevBlend = glIsEnabled(GL_BLEND);
    GLboolean prevDepth = glIsEnabled(GL_DEPTH_TEST);
    GLboolean prevCull  = glIsEnabled(GL_CULL_FACE);
    glViewport(0, 0, w, h);
    glDisable(GL_DEPTH_TEST);
    glDisable(GL_CULL_FACE);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glUseProgram(gHudProg);
    glBindVertexArray(gMenuVao);
    glDrawArrays(GL_TRIANGLES, 0, gMenuVerts);
    glBindVertexArray(0);
    glUseProgram(0);
    if (!prevBlend) glDisable(GL_BLEND);
    if ( prevDepth) glEnable(GL_DEPTH_TEST);
    if ( prevCull)  glEnable(GL_CULL_FACE);
}

#if defined(WF_INPUT_PROBE)
// Defined in hal/android/native_app_entry.cc (docs/plans/2026-11-13-android-input-latency.md).
extern "C" int  WFAndroidInputProbeFlash();
extern "C" void WFAndroidInputProbeSwapped();

// While a remote key is held, tint the whole frame magenta: the first swap
// after the key reached the pump shows it, independent of the level's logic,
// so a person or a screen capture can see when the app got the key.
static void DrawInputProbeFlash()
{
    const int w = _halWindowWidth, h = _halWindowHeight;
    if (w <= 0 || h <= 0 || !WFAndroidInputProbeFlash()) return;
    HudInit();
    if (gHudProg == 0) return;
    std::vector<HudVert> verts;
    PushHudRect(verts, 0, 0, float(w), float(h), float(w), float(h), 1.0f, 0.0f, 1.0f, 0.6f);
    GLboolean prevBlend = glIsEnabled(GL_BLEND);
    GLboolean prevDepth = glIsEnabled(GL_DEPTH_TEST);
    GLboolean prevCull  = glIsEnabled(GL_CULL_FACE);
    glViewport(0, 0, w, h);
    glDisable(GL_DEPTH_TEST);
    glDisable(GL_CULL_FACE);
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glUseProgram(gHudProg);
    glBindVertexArray(gHudVao);
    glBindBuffer(GL_ARRAY_BUFFER, gHudVbo);
    glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(verts.size() * sizeof(HudVert)), verts.data(), GL_STREAM_DRAW);
    glDrawArrays(GL_TRIANGLES, 0, GLsizei(verts.size()));
    glBindVertexArray(0);
    glBindBuffer(GL_ARRAY_BUFFER, 0);
    glUseProgram(0);
    if (!prevBlend) glDisable(GL_BLEND);
    if ( prevDepth) glEnable(GL_DEPTH_TEST);
    if ( prevCull)  glEnable(GL_CULL_FACE);
}
#endif

#if defined(WF_RUNTIME_DIAGNOSTICS)
// org.worldfoundry.wf_game.DropGlContextReceiver, which finding-your-way's
// make_diagnostic_variant.py adds to diagnostic APKs, calls this on the Java
// main thread for the broadcast org.worldfoundry.debug.DROP_GL_CONTEXT (the
// chromecast coordinator's STRESS=drop-context). It only raises the flag:
// the drop and the rebuild run on the GL thread at the next frame boundary.
extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_wf_1game_DropGlContextReceiver_nativeDropGlContext(JNIEnv*, jclass)
{
    WFLOG("DROP_GL_CONTEXT received; dropping the context at the next frame boundary");
    gDropRequested.Request();
}
#endif

// The frame boundary: the only place during play where the context is
// checked and rebuilt, so no frame ever draws half into a dead context.
void AndroidSwapBuffers()
{
    if (gEglDisplay == EGL_NO_DISPLAY || gEglSurface == EGL_NO_SURFACE) {
        wfloading::swapped(false);
        return;
    }
    WFAndroidEglRefreshSize();
    WFAndroidDrawHUD();
    WFAndroidDrawPhoneOverlay();
#if defined(WF_INPUT_PROBE)
    DrawInputProbeFlash();
#endif
    wf_profile::pacing().mark(wf_profile::Pacing::SwapStart);
    if (wf_profile::uncapped()) eglSwapInterval(gEglDisplay, 0);
    const bool swapped = eglSwapBuffers(gEglDisplay, gEglSurface) == EGL_TRUE;
    wf_profile::pacing().mark(wf_profile::Pacing::SwapEnd);
    if (!swapped) wf_profile::pacing().active = false;
    wfloading::swapped(swapped);
#if defined(WF_INPUT_PROBE)
    WFAndroidInputProbeSwapped();
#endif
    const EGLint error = swapped ? EGL_SUCCESS : eglGetError();
    bool dropRequested = false;
#if defined(WF_RUNTIME_DIAGNOSTICS)
    dropRequested = gDropRequested.Take();
#endif
    const EEglRecovery action = EglRecoveryAfterSwap(swapped, error, dropRequested);
    if (action == EGL_RECOVERY_NONE)
    {
        // Once per distinct error: a surface going away can fail every
        // swap until APP_CMD_TERM_WINDOW arrives.
        static EGLint lastError = EGL_SUCCESS;
        if (error != lastError && !swapped)
            WFLOGE("eglSwapBuffers failed: 0x%x", error);
        lastError = error;
        return;
    }
    if (action == EGL_RECOVERY_REBUILD_DEBUG_DROP)
    {
        // Destroy the context for real, as a driver loss would leave it,
        // then recover through the same rebuild the driver path uses.
        eglMakeCurrent(gEglDisplay, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
        eglDestroyContext(gEglDisplay, gEglContext);
        gEglContext = EGL_NO_CONTEXT;
    }
    if (!RebuildEglContext(EglRecoveryReason(action)))
    {
        // Nothing can draw without a context, and no window event will
        // bring one back: end the process rather than run on blind.
        WFLOGE("EGL context rebuild failed; exiting");
        std::fflush(nullptr);
        _exit(EXIT_FAILURE);
    }
}

#endif  // __ANDROID__
