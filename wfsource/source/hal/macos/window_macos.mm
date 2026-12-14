//=============================================================================
// hal/macos/window_macos.mm: GLFW window + CAMetalLayer host, and the macOS
// half of the HAL window/input seam.
// Copyright ( c ) 2026 World Foundry Group
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//=============================================================================
// Phase 4 of docs/plans/2026-09-20-macos-metal-renderer.md.
//
// D5/O4 chose GLFW over a bespoke ~150-line AppKit host so wf_game and wf_edit
// share one windowing + input path on macOS and gamepad support comes free.
// GLFW's Cocoa backend needed no coaxing against CAMetalLayer, so the escape
// hatch in D5 was not taken.
//
// D2 is preserved: the frame stays synchronous and owned by Display. GLFW is
// asked for a GLFW_NO_API window — it creates no context and drives no draw
// callback — and the engine keeps calling glfwPollEvents once per frame. That
// is the whole reason MTKView was rejected in D5.
//
// FAIL-SOFT THROUGHOUT. A CI runner with no window-server session cannot make
// a window, and that must degrade to the Phase 2-3 offscreen path rather than
// abort: Create() returns false, Exists() stays false, and the headless
// --frame-step-smoke run is bit-for-bit what it was before this file existed.
//=============================================================================

#import <Cocoa/Cocoa.h>
#import <QuartzCore/CAMetalLayer.h>
#include <game/loading_events.h>
#include <game/loading_catalog.h>
#import <Metal/Metal.h>

#define GLFW_INCLUDE_NONE
#define GLFW_EXPOSE_NATIVE_COCOA
#include <GLFW/glfw3.h>
#include <GLFW/glfw3native.h>

#include <pigsys/pigsys.hp>
#include <hal/lifecycle.h>
#include <hal/sjoystic.h>          // joystickButtonsF, EJ_BUTTONF_*
#include <hal/macos/window_macos.h>
#include <game/runtime_property_ui.h>
#include <game/level_menu.h>

#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <unistd.h>

// The joystick-button seam the engine reads. Linux feeds it from
// ProcessXEvents (gfx/gl/mesa.cc:263), Android from native_app_entry.cc:134.
// This file is the macOS feeder.
//
// C++ LINKAGE, not extern "C" — matching the definition macOS actually links
// against, hal/linux/input.cc:68, and the declaration in gfx/gl/mesa.cc:262.
// I first wrote extern "C" here on the assumption that a HAL seam would be C;
// it is not, and the linker caught it. Note the platforms genuinely differ:
// hal/android/input.cc:16 DOES define it extern "C", consistently with
// android/native_app_entry.cc:45 — so neither spelling is universally right,
// and the one to match is whichever input.cc this target links.
// (hal/lifecycle.h, by contrast, really does wrap its HAL functions in
// extern "C" — hence the ones at the bottom of this file.)
//
// joystickButtonsF comes from sjoystic.h rather than a hand-written
// `unsigned int` so the declaration cannot drift from the definition silently.
extern void _HALSetJoystickButtons(joystickButtonsF joystickButtons);

namespace {

GLFWwindow*    g_window     = nullptr;
CAMetalLayer*  g_layer      = nil;
CALayer* g_loadingOverlay = nil;
CALayer* g_loadingProgress = nil;
CALayer* g_loadingFlags[20] = {};
CATextLayer* g_loadingLabel = nil;
std::uint64_t g_loadingGeneration = 0;

NSString* LoadingLevelId(int index)
{
    NSString* path = [[NSBundle mainBundle] pathForResource:@"levels" ofType:@"manifest"];
    NSData* data = path ? [NSData dataWithContentsOfFile:path] : nil;
    if (!data || !data.length) return nil;
    std::string id = wfloading::levelId(std::string((const char*)data.bytes, data.length), index);
    return id.empty() ? nil : [NSString stringWithUTF8String:id.c_str()];
}
void LoadingStart(void*, int index, std::uint64_t generation)
{
    if (!g_layer || generation <= g_loadingGeneration) return;
    [g_loadingOverlay removeFromSuperlayer]; g_loadingGeneration = generation;
    [CATransaction begin]; [CATransaction setDisableActions:YES];
    CALayer* overlay = [CALayer layer]; overlay.frame = g_layer.bounds;
    overlay.autoresizingMask = kCALayerWidthSizable | kCALayerHeightSizable;
    overlay.backgroundColor = [[NSColor colorWithRed:0.055 green:0.09 blue:0.12 alpha:1] CGColor];
    NSString* levelId = LoadingLevelId(index);
    NSString* path = levelId ? [[NSBundle mainBundle] pathForResource:levelId ofType:@"png" inDirectory:@"loading"] : nil;
    NSImage* image = path ? [[NSImage alloc] initWithContentsOfFile:path] : nil;
    if (image) {
        overlay.contents = (__bridge id)[image CGImageForProposedRect:nullptr context:nil hints:nil];
        overlay.contentsGravity = kCAGravityResizeAspect;
#if !__has_feature(objc_arc)
        [image release];
#endif
    }
    CATextLayer* label = [CATextLayer layer];
    label.frame = CGRectMake(24, 48, MAX(1, overlay.bounds.size.width - 48), 28);
    label.autoresizingMask = kCALayerWidthSizable | kCALayerMaxYMargin;
    label.string = [levelId isEqualToString:@"monastery_village"] ? @"CLOUDGATE GOMPA · Loading…" : @"Loading…"; label.fontSize = 18;
    label.foregroundColor = [[NSColor whiteColor] CGColor];
    label.contentsScale = [NSScreen mainScreen].backingScaleFactor;
    [overlay addSublayer:label];
    CALayer* progress = [CALayer layer]; progress.frame = CGRectMake(24, 30, 0, 4);
    progress.backgroundColor = [[NSColor whiteColor] CGColor]; [overlay addSublayer:progress];
    for (auto& flag : g_loadingFlags) flag = nil;
    if ([levelId isEqualToString:@"monastery_village"]) {
        NSArray<NSColor*>* colors = @[[NSColor colorWithRed:.21 green:.44 blue:.65 alpha:1], [NSColor colorWithWhite:.9 alpha:1], [NSColor colorWithRed:.7 green:.22 blue:.17 alpha:1], [NSColor colorWithRed:.24 green:.52 blue:.37 alpha:1], [NSColor colorWithRed:.88 green:.70 blue:.29 alpha:1]];
        CGFloat spacing = MAX(1, overlay.bounds.size.width - 48) / 20;
        for (int i = 0; i < 20; ++i) {
            CALayer* flag = [CALayer layer]; flag.anchorPoint = CGPointMake(.5, 1);
            flag.bounds = CGRectMake(0, 0, MAX(1, spacing - 2), 22);
            flag.position = CGPointMake(24 + spacing * (i + .5), 42);
            flag.backgroundColor = [colors[i % 5] CGColor]; flag.opacity = .3;
            CABasicAnimation* wave = [CABasicAnimation animationWithKeyPath:@"transform.rotation.z"];
            wave.fromValue = @(-.09); wave.toValue = @(.09); wave.duration = 1.2; wave.autoreverses = YES; wave.repeatCount = HUGE_VALF; wave.beginTime = CACurrentMediaTime() + i * .04;
            [flag addAnimation:wave forKey:@"wave"]; [overlay addSublayer:flag]; g_loadingFlags[i] = flag;
        }
    }
    g_loadingOverlay = overlay; g_loadingLabel = label; g_loadingProgress = progress;
    [g_layer addSublayer:overlay]; [CATransaction commit]; [CATransaction flush];
    std::printf("loading-ui: shown generation=%llu art=%s\n", (unsigned long long)generation, image ? "yes" : "no"); std::fflush(stdout);
    // Opt-in CI capture only. Core Animation can composite while this thread waits.
    const char* hold = std::getenv("WF_LOADING_TEST_HOLD_MS");
    long holdMs = hold ? std::strtol(hold, nullptr, 10) : 0;
    if (holdMs > 0 && holdMs <= 5000) usleep((useconds_t)holdMs * 1000);
}
void LoadingProgress(void*, std::uint64_t generation, WFLoadingStage stage, std::uint64_t done, std::uint64_t total)
{
    if (!g_loadingOverlay || generation != g_loadingGeneration) return;
    static const double base[] = {0, .01, .39, .44, .61, .62};
    static const double weight[] = {.01, .38, .05, .17, .01, .37};
    static const char* label[] = {"Reading level", "Loading assets", "Building scene", "Starting scene", "Preparing display", "Drawing first frame"};
    const int index = int(stage);
    if (index < 0 || index >= 6) return;
    const double ratio = total ? double(done) / total : 0.;
    const double fraction = base[index] + weight[index] * (ratio < 1. ? ratio : 1.);
    [CATransaction begin]; [CATransaction setDisableActions:YES];
    g_loadingLabel.string = [NSString stringWithFormat:g_loadingFlags[0] ? @"CLOUDGATE GOMPA · %s…" : @"%s…", label[index]];
    if (g_loadingFlags[0]) {
        for (int i = 0; i < 20; ++i) g_loadingFlags[i].opacity = i < int(20 * fraction) ? 1 : .3;
    } else g_loadingProgress.frame = CGRectMake(24, 30, MAX(0, g_loadingOverlay.bounds.size.width - 48) * fraction, 4);
    [CATransaction commit]; [CATransaction flush];
}
void LoadingEnd(void*, std::uint64_t generation)
{
    if (!g_loadingOverlay || generation != g_loadingGeneration) return;
    [g_loadingOverlay removeFromSuperlayer]; g_loadingOverlay = nil; g_loadingProgress = nil; g_loadingLabel = nil;
    for (auto& flag : g_loadingFlags) flag = nil;
    [CATransaction flush]; std::printf("loading-ui: removed generation=%llu\n", (unsigned long long)generation); std::fflush(stdout);
}
bool           g_inited     = false;
joystickButtonsF g_buttons  = 0;
std::atomic<int> g_closeRequested{0};
// WF_MACOS_KEYLOG=1: print every GLFW key event and focus change on stdout.
// The CI close-paths step (scripts/macos/close-paths-ci.sh) needs to see that
// a key reached this callback, mapped or not (Esc is deliberately unmapped),
// rather than infer it from the player moving.
bool           g_keyLog     = false;

// Same chords as the Linux X11 path (gfx/gl/mesa.cc:288-345) so muscle memory
// and the level-design docs carry over unchanged. Deliberately a mapping
// function rather than a copied switch: one table, obvious to diff.
joystickButtonsF ButtonForKey(int key)
{
    switch (key)
    {
        case GLFW_KEY_LEFT:  case GLFW_KEY_KP_4: case GLFW_KEY_J: return EJ_BUTTONF_LEFT;
        case GLFW_KEY_RIGHT: case GLFW_KEY_KP_6: case GLFW_KEY_L: return EJ_BUTTONF_RIGHT;
        case GLFW_KEY_UP:    case GLFW_KEY_KP_8: case GLFW_KEY_I: return EJ_BUTTONF_UP;
        case GLFW_KEY_DOWN:  case GLFW_KEY_KP_2: case GLFW_KEY_K: return EJ_BUTTONF_DOWN;
        case GLFW_KEY_SPACE: case GLFW_KEY_1:    case GLFW_KEY_KP_0:       return EJ_BUTTONF_A;
        case GLFW_KEY_2:     case GLFW_KEY_KP_DECIMAL:                     return EJ_BUTTONF_B;
        case GLFW_KEY_3:     case GLFW_KEY_KP_ENTER:                       return EJ_BUTTONF_C;
        case GLFW_KEY_4:     case GLFW_KEY_KP_ADD:                         return EJ_BUTTONF_D;
        case GLFW_KEY_5:     case GLFW_KEY_KP_SUBTRACT:                    return EJ_BUTTONF_E;
        case GLFW_KEY_6:     case GLFW_KEY_KP_MULTIPLY:                    return EJ_BUTTONF_F;
        default: return 0;
    }
}

// Escape deliberately does NOT quit (Will, 2026-09-21): a game window should
// close through the window's own close paths -- red button, Cmd-Q, gamepad
// Start -- not a key that is easy to hit mid-play. Esc is simply unmapped here,
// same as any other key ButtonForKey does not know.
void KeyCallback(GLFWwindow*, int key, int scancode, int action, int mods)
{
    if (key == GLFW_KEY_BACKSPACE && action == GLFW_PRESS) { levelmenu::RequestReturn(); return; }
    if (g_keyLog)
    {
        std::printf("macos: key %d scancode %d action %d mods %d\n", key, scancode, action, mods);
        std::fflush(stdout);
    }
    const joystickButtonsF bit = ButtonForKey(key);
    if (!bit) return;
    if      (action == GLFW_PRESS)   g_buttons |=  bit;
    else if (action == GLFW_RELEASE) g_buttons &= ~bit;
    _HALSetJoystickButtons(g_buttons);
}

void FocusCallback(GLFWwindow*, int focused)
{
    if (!focused) propertyui::desktopPointer(3,0,0,1,1);
    if (!g_keyLog) return;
    std::printf("macos: window focus %d (app active %d)\n", focused, [NSApp isActive] ? 1 : 0);
    std::fflush(stdout);
}

void MouseCallback(GLFWwindow* window,int button,int action,int){
    if(button!=GLFW_MOUSE_BUTTON_LEFT)return;
    double x,y;int w,h;glfwGetCursorPos(window,&x,&y);glfwGetWindowSize(window,&w,&h);
    propertyui::desktopPointer(action==GLFW_PRESS?0:2,float(x),float(y),w,h);
}
void CursorCallback(GLFWwindow* window,double x,double y){int w,h;glfwGetWindowSize(window,&w,&h);propertyui::desktopPointer(1,float(x),float(y),w,h);}
void ScrollCallback(GLFWwindow* window,double,double yoffset){if(yoffset==0)return;double x,y;int w,h;glfwGetCursorPos(window,&x,&y);glfwGetWindowSize(window,&w,&h);propertyui::desktopPointer(yoffset>0?4:5,float(x),float(y),w,h);}

void CloseCallback(GLFWwindow*)
{
    g_closeRequested.store(1, std::memory_order_release);
}

// Retina: the layer must be sized in PIXELS and told the backing scale, or the
// drawable is a quarter of the window and everything renders into the
// bottom-left corner. GLFW reports both sizes; the framebuffer one is pixels.
void SyncDrawableSize()
{
    if (!g_window || !g_layer) return;
    int fbw = 0, fbh = 0;
    glfwGetFramebufferSize(g_window, &fbw, &fbh);
    if (fbw <= 0 || fbh <= 0) return;

    NSWindow* nsw = glfwGetCocoaWindow(g_window);
    const CGFloat scale = nsw ? [nsw backingScaleFactor] : 1.0;
    g_layer.contentsScale = scale;
    g_layer.drawableSize  = CGSizeMake(fbw, fbh);
}

void FramebufferSizeCallback(GLFWwindow*, int, int)
{
    SyncDrawableSize();
}

// GLFW gamepad state, polled each frame and OR'd into the keyboard bits. Free
// with GLFW, and the reason D5 preferred it over an AppKit host.
void PollGamepad()
{
    GLFWgamepadstate gs;
    if (!glfwJoystickIsGamepad(GLFW_JOYSTICK_1) ||
        !glfwGetGamepadState(GLFW_JOYSTICK_1, &gs))
        return;

    joystickButtonsF pad = 0;
    const float ax = gs.axes[GLFW_GAMEPAD_AXIS_LEFT_X];
    const float ay = gs.axes[GLFW_GAMEPAD_AXIS_LEFT_Y];
    const float kDead = 0.35f;          // generous: this is a d-pad surrogate
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_DPAD_LEFT]  || ax < -kDead) pad |= EJ_BUTTONF_LEFT;
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_DPAD_RIGHT] || ax >  kDead) pad |= EJ_BUTTONF_RIGHT;
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_DPAD_UP]    || ay < -kDead) pad |= EJ_BUTTONF_UP;
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_DPAD_DOWN]  || ay >  kDead) pad |= EJ_BUTTONF_DOWN;
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_A]) pad |= EJ_BUTTONF_A;
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_B]) pad |= EJ_BUTTONF_B;
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_X]) pad |= EJ_BUTTONF_C;
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_Y]) pad |= EJ_BUTTONF_D;
    if (gs.buttons[GLFW_GAMEPAD_BUTTON_START]) g_closeRequested.store(1, std::memory_order_release);

    _HALSetJoystickButtons(g_buttons | pad);
}

void ErrorCallback(int code, const char* desc)
{
    std::printf("macos: glfw error %d: %s\n", code, desc ? desc : "(null)");
    std::fflush(stdout);
}

}  // namespace

namespace wf_macos_window {
void InstallLoadingHooks() {
    WFLoadingHooks hooks{nullptr, LoadingStart, LoadingProgress, LoadingEnd, LoadingEnd};
    wfloading::setHooks(&hooks);
}
void RemoveLoadingHooks() { wfloading::setHooks(nullptr); }

bool Create(int width, int height, bool fullscreen, const char* title)
{
    if (g_window) return true;

    glfwSetErrorCallback(ErrorCallback);
    if (!g_inited)
    {
        if (!glfwInit())
        {
            // Expected on a build machine with no window-server session. Say so
            // plainly — a silent fallback here would look identical to a
            // working window in the log, which is how a broken visual gate gets
            // called green.
            std::printf("macos: glfwInit failed — no window (headless session?); "
                        "falling back to the offscreen render target\n");
            std::fflush(stdout);
            return false;
        }
        g_inited = true;
    }

    // NO_API: GLFW makes the window and pumps events, but creates no GL/GLES
    // context and owns no frame loop. Display keeps the frame (D2).
    glfwWindowHint(GLFW_CLIENT_API, GLFW_NO_API);
    glfwWindowHint(GLFW_SCALE_TO_MONITOR, GLFW_TRUE);

    GLFWmonitor* monitor = fullscreen ? glfwGetPrimaryMonitor() : nullptr;
    if (monitor)
    {
        // Ask for the display's CURRENT mode, not width x height: with a monitor
        // GLFW switches the display to the nearest mode to the request (the
        // macOS CI runner went 1024x768 -> 800x600 for a 640x480 request and
        // back on exit). This is GLFW's "windowed full screen" recipe, and what
        // SetFullscreen() below already does.
        if (const GLFWvidmode* mode = glfwGetVideoMode(monitor))
        {
            glfwWindowHint(GLFW_RED_BITS,     mode->redBits);
            glfwWindowHint(GLFW_GREEN_BITS,   mode->greenBits);
            glfwWindowHint(GLFW_BLUE_BITS,    mode->blueBits);
            glfwWindowHint(GLFW_REFRESH_RATE, mode->refreshRate);
            width  = mode->width;
            height = mode->height;
        }
    }
    g_window = glfwCreateWindow(width, height,
                                title ? title : "World Foundry",
                                monitor, nullptr);
    if (!g_window)
    {
        std::printf("macos: glfwCreateWindow(%dx%d) failed — "
                    "falling back to the offscreen render target\n", width, height);
        std::fflush(stdout);
        return false;
    }

    // Attach a CAMetalLayer to the content view. This is the whole GLFW/Metal
    // handshake: glfwGetCocoaWindow gives the NSWindow, and the layer replaces
    // the view's default backing layer.
    NSWindow* nsw  = glfwGetCocoaWindow(g_window);
    NSView*   view = [nsw contentView];
    g_layer = [CAMetalLayer layer];
    g_layer.device          = MTLCreateSystemDefaultDevice();
    g_layer.pixelFormat     = MTLPixelFormatBGRA8Unorm;
    g_layer.framebufferOnly = NO;   // NO so --capture-frame can read it back
    // setLayer: BEFORE setWantsLayer: — that order makes the view LAYER-HOSTING
    // (it adopts our CAMetalLayer). The reverse order makes it layer-BACKED:
    // AppKit creates its own layer first and ours becomes a sublayer, which
    // renders but resizes and scales on AppKit's terms, not ours.
    [view setLayer:g_layer];
    [view setWantsLayer:YES];

    SyncDrawableSize();

    glfwSetKeyCallback(g_window, KeyCallback);
    glfwSetMouseButtonCallback(g_window, MouseCallback);
    glfwSetCursorPosCallback(g_window, CursorCallback);
    glfwSetScrollCallback(g_window, ScrollCallback);
    glfwSetWindowFocusCallback(g_window, FocusCallback);
    glfwSetWindowCloseCallback(g_window, CloseCallback);
    glfwSetFramebufferSizeCallback(g_window, FramebufferSizeCallback);

    int fbw = 0, fbh = 0;
    glfwGetFramebufferSize(g_window, &fbw, &fbh);
    std::printf("macos: window %dx%d points, %dx%d pixels (scale %.1f), "
                "CAMetalLayer attached\n",
                width, height, fbw, fbh,
                (double)(nsw ? [nsw backingScaleFactor] : 1.0));
    const char* keyLog = std::getenv("WF_MACOS_KEYLOG");
    g_keyLog = keyLog && std::strcmp(keyLog, "1") == 0;
    if (g_keyLog)
        std::printf("macos: keylog on; window focus %d, key window %d, app active %d\n",
                    glfwGetWindowAttrib(g_window, GLFW_FOCUSED),
                    [nsw isKeyWindow] ? 1 : 0, [NSApp isActive] ? 1 : 0);
    std::fflush(stdout);
    return true;
}

bool  Exists()      { return g_window != nullptr; }
void* MetalLayer()  { return (__bridge void*)g_layer; }

void PollEvents()
{
    if (!g_window) return;
    glfwPollEvents();
    PollGamepad();
    if (glfwWindowShouldClose(g_window))
        g_closeRequested.store(1, std::memory_order_release);
}

void GetDrawableSize(int& width, int& height)
{
    width = height = 0;
    if (!g_window) return;
    glfwGetFramebufferSize(g_window, &width, &height);
}

bool CloseRequested() { return g_closeRequested.load(std::memory_order_acquire) != 0; }

void SetSize(int width, int height)
{
    if (g_window && width > 0 && height > 0)
    {
        glfwSetWindowSize(g_window, width, height);
        SyncDrawableSize();
    }
}

void SetFullscreen(bool fullscreen)
{
    if (!g_window) return;
    if (fullscreen)
    {
        GLFWmonitor* m = glfwGetPrimaryMonitor();
        if (!m) return;
        const GLFWvidmode* mode = glfwGetVideoMode(m);
        if (!mode) return;
        glfwSetWindowMonitor(g_window, m, 0, 0,
                             mode->width, mode->height, mode->refreshRate);
    }
    else
    {
        int w = 0, h = 0;
        glfwGetWindowSize(g_window, &w, &h);
        glfwSetWindowMonitor(g_window, nullptr, 100, 100, w, h, 0);
    }
    SyncDrawableSize();
}

void Destroy()
{
    g_loadingOverlay = nil; g_loadingProgress = nil; g_loadingLabel = nil;
    for (auto& flag : g_loadingFlags) flag = nil;
    if (g_window) { glfwDestroyWindow(g_window); g_window = nullptr; }
    g_layer = nil;
    if (g_inited) { glfwTerminate(); g_inited = false; }
}

}  // namespace wf_macos_window

//=============================================================================
// The HAL seam. These replace the atomics-with-no-window-behind-them that
// hal/macos/window_macos.cc carried through Phases 0-3.
//=============================================================================

extern "C" int
HALWindowCloseRequested(void)
{
    return wf_macos_window::CloseRequested() ? 1 : 0;
}

extern "C" void
HALRequestClose(void)
{
    g_closeRequested.store(1, std::memory_order_release);
}

extern "C" void
HALCloseWindow(void)
{
    wf_macos_window::Destroy();
}
