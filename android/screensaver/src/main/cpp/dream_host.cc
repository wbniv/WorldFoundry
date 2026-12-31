#include <android/asset_manager_jni.h>
#include <android/native_window_jni.h>
#include <jni.h>
#include <android/log.h>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <sys/system_properties.h>
#include <mutex>
#include <string>
#include <thread>
#include <unistd.h>
#include <vector>

#include <hal/hal.h>
#include <hal/_input.h>
#include <hal/android/key_map.h>
#include <hal/android/touch_controls.h>
// Legacy color.hpi reached through level.hp still uses register.
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wregister"
#include <game/level.hp>
#pragma clang diagnostic pop
#include <game/level_menu.h>
#include <game/level_rotation.h>
#include <game/loading_events.h>
#include <game/bitmap_presenter.hp>   // ReaderOpen: a story card narrows the controller
#include <game/runtime_property_touch.h>
#include <hal/phonepad/phonepad_overlay.h>
#include <pigsys/pigsys.hp>
#include <runtime_properties.hpp>
#include <runtime_property_host.hpp>

#include "level_gestures.h"
#include "menu_key_latch.h"
#include "clock_menu_touch.h"
#include "touch_bridge.h"
#include "planted_bridge.h"

extern "C" bool WFAndroidEglInit(ANativeWindow* window);
extern "C" void WFAndroidEglTerm();
extern "C" void WFAndroidSetSurfaceSize(int width, int height);
extern "C" void WFAndroidSetHudEnabled(int enabled);
extern "C" void WFAndroidSetBundleAsset(const char* name);   // hal/android/asset_accessor_aasset.cc

namespace {
std::atomic<bool> closing{false};
struct LoadingBridge { JNIEnv* env; jobject player; jmethodID start, progress, finish, cancel, failed; std::uint64_t generation=0; bool presented=false; };
void clearLoadingException(JNIEnv* env) {
    if (env->ExceptionCheck()) { env->ExceptionDescribe(); env->ExceptionClear(); }
}
void loadingStarted(void* p, int level, std::uint64_t generation) {
    auto* b = static_cast<LoadingBridge*>(p);
    b->generation = generation;
    b->presented = false;
    __android_log_print(ANDROID_LOG_INFO, "wf_dream", "loading: start level=%d generation=%llu", level, static_cast<unsigned long long>(generation));
    b->env->CallVoidMethod(b->player, b->start, jint(level), jlong(generation));
    clearLoadingException(b->env);
}
void loadingProgress(void* p, std::uint64_t generation, WFLoadingStage stage, std::uint64_t done, std::uint64_t total) {
    auto* b = static_cast<LoadingBridge*>(p);
    if ((stage != WFLoadingStage::Actors && stage != WFLoadingStage::FirstFrame)
            || done == 0 || done >= total
            || (stage == WFLoadingStage::FirstFrame &&
                (done == 200 || done == 250 || done == 900)))
        __android_log_print(ANDROID_LOG_INFO, "wf_dream", "loading: progress generation=%llu stage=%d done=%llu total=%llu", static_cast<unsigned long long>(generation), int(stage), static_cast<unsigned long long>(done), static_cast<unsigned long long>(total));
    b->env->CallVoidMethod(b->player, b->progress, jlong(generation), jint(stage), jlong(done), jlong(total));
    clearLoadingException(b->env);
}
void loadingPresented(void* p, std::uint64_t generation) {
    auto* b = static_cast<LoadingBridge*>(p);
    b->presented = true;
    __android_log_print(ANDROID_LOG_INFO, "wf_dream", "loading: presented generation=%llu", static_cast<unsigned long long>(generation));
    b->env->CallVoidMethod(b->player, b->finish, jlong(generation));
    clearLoadingException(b->env);
}
void loadingCancelled(void* p, std::uint64_t generation) {
    auto* b = static_cast<LoadingBridge*>(p);
    b->env->CallVoidMethod(b->player, b->cancel, jlong(generation));
    clearLoadingException(b->env);
}
void loadingStartupFailed(JNIEnv* env, jobject player) {
    jclass type = env->GetObjectClass(player);
    jmethodID failed = env->GetMethodID(type, "loadingFailed", "(J)V");
    env->DeleteLocalRef(type);
    if (failed && !env->ExceptionCheck()) env->CallVoidMethod(player, failed, jlong(-1));
    if (env->ExceptionCheck()) env->ExceptionClear();
}
struct RotationBridge {
    JNIEnv* env;
    jobject controller;
    jmethodID next;
    jmethodID loaded;
};

int rotationNext(void* context) {
    if (closing.load()) return -1;
    auto* bridge = static_cast<RotationBridge*>(context);
    jint next = bridge->env->CallIntMethod(bridge->controller, bridge->next);
    if (bridge->env->ExceptionCheck()) {
        bridge->env->ExceptionDescribe();
        bridge->env->ExceptionClear();
        return -1;
    }
    return int(next);
}

bool rotationLoaded(void* context, int index) {
    if (closing.load()) return false;
    auto* bridge = static_cast<RotationBridge*>(context);
    const jboolean saved = bridge->env->CallBooleanMethod(bridge->controller, bridge->loaded, jint(index));
    if (bridge->env->ExceptionCheck()) {
        bridge->env->ExceptionDescribe();
        bridge->env->ExceptionClear();
        return false;
    }
    return saved == JNI_TRUE;
}

std::atomic<bool> windowReady{false};
AAssetManager* assets = nullptr;
ANativeWindow* activeWindow = nullptr;
int surfaceWidth = 0;
int surfaceHeight = 0;

// Optional per-flavor override of one VRAM size: the flavor's assets/wf_args.txt, one `--vram-...=N` per line
// (the aquarium app's file format). Only the clocks flavor ships one: Cuckoo Village packs its textures into a
// 2048 x 1024 page, which the default 1024 x 1024 slot rejects (FatalError: LoadTexture ... does not fit its
// VRAM slot). Every other flavor has no file and keeps the defaults below. Returns true and fills `out` when
// the file has a line starting with `prefix`.
bool vramOverride(const char* prefix, char* out, size_t capacity) {
    if (!assets) return false;
    AAsset* file = AAssetManager_open(assets, "wf_args.txt", AASSET_MODE_BUFFER);
    if (!file) return false;
    const std::string text(static_cast<const char*>(AAsset_getBuffer(file)), size_t(AAsset_getLength(file)));
    AAsset_close(file);
    const std::string want(prefix);
    bool found = false;
    for (size_t pos = 0; pos < text.size();) {
        size_t end = text.find('\n', pos);
        if (end == std::string::npos) end = text.size();
        std::string line = text.substr(pos, end - pos);
        while (!line.empty() && (line.back() == '\r' || line.back() == ' ')) line.pop_back();
        if (line.compare(0, want.size(), want) == 0 && line.size() < capacity) {
            std::snprintf(out, capacity, "%s", line.c_str());
            found = true;
        }
        pos = end + 1;
    }
    return found;
}


// The number of levels in the APK's cd.iff: its TOC less SHEL, the trailing UIFT and a MENU
// (cdpack's layout: SHEL, the levels, [MENU], UIFT). -1 when the asset or its TOC is unreadable.
int bundleLevelCount(AAssetManager* manager) {
    AAsset* asset = AAssetManager_open(manager, "cd.iff", AASSET_MODE_RANDOM);
    if (!asset) return -1;
    std::vector<uint8_t> sector(2048);           // DiskFileCD::_SECTOR_SIZE: the TOC sector
    const int got = AAsset_read(asset, sector.data(), sector.size());
    AAsset_close(asset);
    std::vector<levelmenu::TocEntry> toc;
    if (got <= 0 || !levelmenu::ParseToc(sector.data(), size_t(got), &toc)) return -1;
    size_t n = toc.size();
    if (n > 0 && toc[n - 1].tag == levelmenu::Tag("UIFT")) --n;
    if (n > 0 && toc[n - 1].tag == levelmenu::Tag("MENU")) --n;
    if (n < 2 || toc.front().tag != levelmenu::Tag("SHEL")) return -1;
    return int(n) - 1;
}

// The launcher menu (docs/plans/2026-11-21-one-aquarium-app.md). TankPlayer.MENU as the level runs
// the playable menu bundle (assets/menu-cd.iff, the Aquarium app's aquarium-menu-cd.iff) with no
// positional level, so its shell asks the player, and keeps the engine's menu drawer. Every other
// level index uses cd.iff and a positional level; only an interactive launcher retains the settings overlay.
constexpr int kMenuLevel = -1;      // TankPlayer.MENU: "show the engine's menu", from either app
constexpr const char* kMenuBundleAsset = "menu-cd.iff";
std::atomic<bool> menuMode{false};
// A direct launcher level can take input without becoming the chooser or a Dream.
std::atomic<bool> remoteInputMode{false};
// Remote keys from AquariumActivity (UI thread), applied on the game thread in WFAndroidPumpEvents.
// Held keys plus a latch of presses not yet read, so a tap shorter than one frame (a Chromecast HD
// frame can be 200 ms) still reaches the menu (docs/plans/2026-11-21-menu-key-latch.md).
MenuKeyLatch menuKeys;
TouchBridge touchBridge;   // the on-screen controller on a phone; its buttons go through menuKeys
ClockMenuTouch clockMenuTouch;
std::atomic<bool> phoneTouch{false};
GamepadStick gamepadStick; // a hardware gamepad's analog stick and hat, through menuKeys
// Camera gestures on a touchscreen (docs/plans/2026-12-03-advent-camera.md, C4): a drag or a pinch inside a level that asks for them
// (the Advent app) becomes the spare joystick bits the level's director reads. Game thread only.
LevelGestures levelGestures;
std::atomic<bool> levelGesturesOn{false};
uint32_t gestureHeld = 0;
static void applyGestures(uint32_t mask) {
    if (const uint32_t pressed = mask & ~gestureHeld) menuKeys.keyDown(pressed);
    if (const uint32_t released = gestureHeld & ~mask) menuKeys.keyUp(released);
    gestureHeld = mask;
}
static void releaseGestures() {
    levelGestures.reset();
    applyGestures(0);
}

// Touch events from the UI thread, handled on the game thread: the engine's settings form and the controller both
// change game state, and the engine is single-threaded. One record is one MotionEvent.
struct TouchRecord {
    int action = 0, actionIndex = 0;
    float viewWidth = 0, viewHeight = 0;
    std::vector<androidtouch::Point> points;
};
std::mutex touchQueueMutex;
std::vector<TouchRecord> touchQueue;
constexpr size_t kTouchQueueMax = 256;
bool menuSelectorWasVisible = false;   // game thread only
std::atomic<bool> backPending{false};
std::atomic<bool> leaveRequested{false};

// Back on the game thread: close an open form first, return from a chooser level to the menu,
// or leave when a direct level or the chooser itself is showing.
void applyMenuBack() {
    if (wfprops::host().modal) {
        wfprops::host().back();
    } else if (!menuMode.load()) {
        // A direct launcher level has no chooser to return to.
        leaveRequested.store(true);
        closing.store(true);
    } else if (levelmenu::SelectorVisible()) {
        __android_log_write(ANDROID_LOG_INFO, "wf_dream", "Back on the menu: leaving the app");
        leaveRequested.store(true);
        closing.store(true);
    } else if (levelmenu::MenuRunning()) {
        __android_log_write(ANDROID_LOG_INFO, "wf_dream", "Back in a tank: returning to the menu");
        levelmenu::RequestReturn();
    }
}

// Planted Tank parameters (planted_bridge.h). Unconfigured, and so inert, for the Aquarium and
// Seahorse flavors, which never call nativeConfigure.
planted_bridge::Bridge plantedBridge;

// The engine's launch-override table, as the bridge sees it.
struct LaunchOverrideSink final : planted_bridge::OverrideSink {
    void set(const std::string& schema, const std::string& key, const std::string& value) override {
        wfprops::launchOverrides().set(schema, key, value);
    }
    void erase(const std::string& schema, const std::string& key) override {
        wfprops::launchOverrides().erase(schema, key);
    }
    uint64_t applications() const override { return wfprops::launchOverrides().applications(); }
};
LaunchOverrideSink launchOverrideSink;

void logLine(FILE* file, const std::string& line) {
    if (file) {
        std::fwrite(line.data(), 1, line.size(), file);
        std::fputc('\n', file);
        std::fflush(file);
    }
    __android_log_write(ANDROID_LOG_INFO, "wf_dream", line.c_str());
}

void bridgeEngineLog(const char* path) {
    int fds[2];
    if (pipe(fds) != 0) return;
    int fileFd = path ? open(path, O_WRONLY | O_CREAT | O_APPEND, 0644) : -1;
    dup2(fds[1], STDOUT_FILENO);
    dup2(fds[1], STDERR_FILENO);
    close(fds[1]);
    std::setvbuf(stdout, nullptr, _IOLBF, 0);
    std::setvbuf(stderr, nullptr, _IOLBF, 0);
    std::thread([readFd = fds[0], fileFd]() {
        FILE* file = fileFd >= 0 ? fdopen(fileFd, "a") : nullptr;
        std::string line;
        char buffer[1024];
        for (ssize_t size; (size = read(readFd, buffer, sizeof(buffer))) > 0;) {
            for (ssize_t i = 0; i < size; ++i) {
                if (buffer[i] == '\n') {
                    logLine(file, line);
                    line.clear();
                } else if (line.size() < 2048) {
                    line.push_back(buffer[i]);
                }
            }
        }
        if (!line.empty()) logLine(file, line);
        if (file) std::fclose(file);
        close(readFd);
    }).detach();
}
}

extern "C" AAssetManager* WFAndroidGetAssetManager() { return assets; }
extern "C" int WFAndroidHasWindow() { return windowReady.load() ? 1 : 0; }
extern "C" int WFAndroidCloseRequested() { return closing.load() ? 1 : 0; }
extern "C" void WFAndroidRequestClose() { closing.store(true); }
// Runs on the game thread once per frame. A Dream is passive: the engine's overlay (the planted
// tank's seed strip, its settings panel, the level menu) must never draw. The engine draws all of
// it through levelmenu::Drawer(), which Display installs once at start-up, so clear it every frame
// rather than editing the engine. Without a drawer the level menu starts level 0 (game.cc).
// The menu is the one exception: it keeps the drawer and takes the remote's keys.

// Tapping a row of the tank menu (the standalone host's gMenuTouchPointer logic): a down on a row remembers the finger,
// the matching up within 24 pixels chooses the row. Game thread only. Returns true when the event is the menu's.
static bool menuRowTouch(const TouchRecord& e, float fx, float fy) {
    static int pointer = -1;
    static float downX = 0, downY = 0;
    if (!levelmenu::SelectorVisible() || wfprops::host().modal) {
        clockMenuTouch.cancel(menuKeys);
        pointer = -1;
        return false;
    }
    const int w = int(e.viewWidth * fx + .5f), h = int(e.viewHeight * fy + .5f);
    if (phoneTouch.load()) {
        if (e.action == TouchBridge::kActionCancel) {
            clockMenuTouch.cancel(menuKeys);
        } else if (e.action == TouchBridge::kActionMove) {
            for (const auto& p : e.points) clockMenuTouch.move(p.id, p.y * fy, menuKeys);
        } else if (e.actionIndex >= 0 && size_t(e.actionIndex) < e.points.size()) {
            const auto& p = e.points[size_t(e.actionIndex)];
            const float x = p.x * fx, y = p.y * fy;
            const int row = levelmenu::TouchRowAt(x, y, w, h);
            if (e.action == TouchBridge::kActionDown || e.action == TouchBridge::kActionPointerDown)
                clockMenuTouch.down(p.id, x, y, row, 100.f * std::min(float(w) / 1920.f, float(h) / 1080.f));
            else {
                const int chosen = clockMenuTouch.up(p.id, x, y, row, menuKeys);
                if (chosen >= 0) {
                    levelmenu::QueueTouchRow(chosen);
                    // The menu consumes the row before this frame's button press.
                    // Confirm it in the same frame so any row starts with one tap.
                    menuKeys.keyDown(wftouch::A);
                    menuKeys.keyUp(wftouch::A);
                }
            }
        }
        return true;
    }
    if (e.action == TouchBridge::kActionCancel) {
        const bool mine = pointer >= 0;
        pointer = -1;
        return mine;
    }
    if (e.action == TouchBridge::kActionMove) return pointer >= 0;
    if (e.actionIndex < 0 || size_t(e.actionIndex) >= e.points.size()) return false;
    const auto& p = e.points[size_t(e.actionIndex)];
    const float x = p.x * fx, y = p.y * fy;
    if (e.action == TouchBridge::kActionDown || e.action == TouchBridge::kActionPointerDown) {
        if (pointer < 0 && levelmenu::TouchRowAt(x, y, w, h) >= 0) {
            pointer = p.id;
            downX = x;
            downY = y;
            return true;
        }
        return false;
    }
    if (p.id != pointer) return false;
    pointer = -1;
    if (std::fabs(x - downX) < 24 && std::fabs(y - downY) < 24) {
        const int row = levelmenu::TouchRowAt(x, y, w, h);
        if (row >= 0) levelmenu::QueueTouchRow(row);
    }
    return true;
}

// The settings form first (its entry button at the top right, and the form itself), then the controller, exactly
// as the NativeActivity host orders them (hal/android/native_app_entry.cc); a touch the form takes lets go of every
// controller button. Game thread only.
static void pumpTouch(int surfaceW, int surfaceH) {
    touchBridge.setReading(bitmaptext::ReaderOpen());
    std::vector<TouchRecord> events;
    {
        std::lock_guard<std::mutex> lock(touchQueueMutex);
        events.swap(touchQueue);
    }
    for (const TouchRecord& e : events) {
        if (e.viewWidth <= 0 || e.viewHeight <= 0 || surfaceW <= 0 || surfaceH <= 0) continue;
        const float fx = float(surfaceW) / e.viewWidth, fy = float(surfaceH) / e.viewHeight;
        bool settingsTouch = false;
        using Phase = propertyui::TouchPhase;
        if (e.action == TouchBridge::kActionCancel) {
            settingsTouch = propertyui::touchEvent(Phase::Cancel, -1, 0, 0, surfaceW, surfaceH);
        } else if (e.action == TouchBridge::kActionMove) {
            for (const auto& p : e.points)
                settingsTouch = propertyui::touchEvent(Phase::Move, p.id, p.x * fx, p.y * fy, surfaceW, surfaceH) || settingsTouch;
        } else if (e.actionIndex >= 0 && size_t(e.actionIndex) < e.points.size()) {
            const auto& p = e.points[size_t(e.actionIndex)];
            const bool down = e.action == TouchBridge::kActionDown || e.action == TouchBridge::kActionPointerDown;
            settingsTouch = propertyui::touchEvent(down ? Phase::Down : Phase::Up, p.id, p.x * fx, p.y * fy, surfaceW, surfaceH);
        }
        if (!settingsTouch && menuRowTouch(e, fx, fy)) {
            touchBridge.release(menuKeys);
            releaseGestures();
            continue;
        }
        if (settingsTouch) {
            clockMenuTouch.cancel(menuKeys);
            touchBridge.release(menuKeys);
            releaseGestures();
        } else if (!phoneTouch.load()) {
            touchBridge.event(e.action, e.actionIndex, e.points.data(), e.points.size(), e.viewWidth, e.viewHeight, menuKeys);
        } else if (levelGesturesOn.load()) {
            applyGestures(levelGestures.event(e.action, e.actionIndex, e.points.data(), e.points.size()));
        }
    }
    // The gesture anchors close on the fingers once a frame, so the camera stops a moment after a finger does.
    static auto last = std::chrono::steady_clock::now();
    const auto now = std::chrono::steady_clock::now();
    const float seconds = std::min(0.25f, std::chrono::duration<float>(now - last).count());
    last = now;
    if (levelGesturesOn.load() && phoneTouch.load()) applyGestures(levelGestures.tick(seconds));
}

extern "C" int WFMaximumSurfaceHeight();   // engine (game/global_settings.cc): the level's cap on rows, 0 for none

// A level that asks for fewer rows than the display (the hidden global setting "Maximum surface height": the lava lamp
// draws a 4K TV at 1080) gets a smaller buffer the compositor scales up, as SurfaceHolder.setFixedSize would; the
// size before the cap comes back when a level without one runs. docs/plans/2026-11-26-lava-lamp.md.
static int cappedFromWidth = 0, cappedFromHeight = 0, appliedCap = 0;
static void applySurfaceCap(ANativeWindow* window) {
    const int cap = WFMaximumSurfaceHeight();
    if (cap == appliedCap) return;
    const int width = ANativeWindow_getWidth(window), height = ANativeWindow_getHeight(window);
    if (cap > 0) {
        if (appliedCap == 0) { cappedFromWidth = width; cappedFromHeight = height; }
        if (cappedFromHeight <= cap) { appliedCap = cap; return; }    // the display is no taller than the cap
        const int w = (cappedFromWidth * cap + cappedFromHeight / 2) / cappedFromHeight;
        ANativeWindow_setBuffersGeometry(window, w, cap, 0);
        __android_log_print(ANDROID_LOG_INFO, "wf_dream", "surface capped: %dx%d -> %dx%d", cappedFromWidth, cappedFromHeight, w, cap);
    } else {
        ANativeWindow_setBuffersGeometry(window, cappedFromWidth, cappedFromHeight, 0);
        __android_log_print(ANDROID_LOG_INFO, "wf_dream", "surface cap released: %dx%d", cappedFromWidth, cappedFromHeight);
    }
    appliedCap = cap;
}

// Only ChoirActivity, in the dedicated choir flavor/process, enables this input.
namespace {
std::mutex choirLock;
std::atomic<bool> choirActive{false};
float choirBands[8]{};
// Optional: ten ranges of the left channel, then ten of the right (Signal Cathedral's walls).
float choirWalls[20]{};
bool choirHasWalls = false;
int choirSequence = 0;
float choirReport[10]{};
bool choirReduced = false;
std::chrono::steady_clock::time_point choirReceived;

void pumpChoir() {
    if (!choirActive.load() || !theLevel) return;
    std::lock_guard<std::mutex> lock(choirLock);
    const bool fresh = std::chrono::steady_clock::now() - choirReceived < std::chrono::milliseconds(300);
    auto& boxes = theLevel->GetMailboxes();
    if (choirSequence) {
        // Read the previous Director tick before publishing the next input.
        for (int i = 0; i < 8; ++i) choirReport[i] = boxes.ReadMailbox(330+i).AsFloat();
        choirReport[8] = boxes.ReadMailbox(610).AsFloat();
        choirReport[9] = boxes.ReadMailbox(320).AsFloat();
        boxes.WriteMailbox(609, Scalar(float(choirSequence)));
    }
    for (int i = 0; i < 8; ++i)
        boxes.WriteMailbox(600+i, Scalar(fresh ? choirBands[i] : 0.f));
    boxes.WriteMailbox(608, choirReduced ? Scalar::one : Scalar::zero);
    if (choirHasWalls) {
        for (int i = 0; i < 20; ++i)
            boxes.WriteMailbox(620+i, Scalar(fresh ? choirWalls[i] : 0.f));
        boxes.WriteMailbox(640, Scalar::one);
    }
}
}

extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_ChoirActivity_nativeBands(JNIEnv* env, jclass, jfloatArray values, jfloatArray walls, jboolean reduced, jint sequence) {
    if (!values || env->GetArrayLength(values) != 8) return;
    jfloat input[8];
    env->GetFloatArrayRegion(values, 0, 8, input);
    const bool hasWalls = walls && env->GetArrayLength(walls) == 20;
    jfloat wallInput[20]{};
    if (hasWalls) env->GetFloatArrayRegion(walls, 0, 20, wallInput);
    if (env->ExceptionCheck()) return;
    const auto unit = [](float v) { return std::isfinite(v) ? std::max(0.f, std::min(1.f, v)) : 0.f; };
    std::lock_guard<std::mutex> lock(choirLock);
    for (int i = 0; i < 8; ++i) choirBands[i] = unit(input[i]);
    for (int i = 0; i < 20; ++i) choirWalls[i] = unit(wallInput[i]);
    choirHasWalls = hasWalls;
    choirReceived = std::chrono::steady_clock::now();
    choirSequence = sequence;
    choirReduced = reduced == JNI_TRUE;
    choirActive.store(true);
}

extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_ChoirActivity_nativeReport(JNIEnv* env, jclass, jfloatArray report) {
    if (!report || env->GetArrayLength(report) != 10) return;
    std::lock_guard<std::mutex> lock(choirLock);
    env->SetFloatArrayRegion(report, 0, 10, choirReport);
}

extern "C" void WFAndroidPumpEvents() {
    pumpChoir();
    if (activeWindow) {
        applySurfaceCap(activeWindow);
        const int width = ANativeWindow_getWidth(activeWindow);
        const int height = ANativeWindow_getHeight(activeWindow);
        if (width > 0 && height > 0 && (width != surfaceWidth || height != surfaceHeight)) {
            WFAndroidSetSurfaceSize(width, height);
            __android_log_print(ANDROID_LOG_INFO, "wf_dream", "surface resized: %dx%d", width, height);
            surfaceWidth = width;
            surfaceHeight = height;
        }
    }
    if (menuMode.load()) {            // the launcher menu, in either app: it keeps the drawer and takes the remote
        // A tank starting from the menu, or the menu coming back, drops presses not yet read.
        const bool selectorVisible = levelmenu::SelectorVisible();
        if (selectorVisible != menuSelectorWasVisible) {
            menuSelectorWasVisible = selectorVisible;
            clockMenuTouch.cancel(menuKeys);
            menuKeys.clearLatch();
        }
        pumpTouch(surfaceWidth, surfaceHeight);
        HALInjectJoystickButtons(menuKeys.takeFrame() | clockMenuTouch.tick());
        if (backPending.exchange(false)) applyMenuBack();
    } else if (remoteInputMode.load()) {
        HALInjectJoystickButtons(menuKeys.takeFrame());
        if (backPending.exchange(false)) applyMenuBack();
    } else if (levelmenu::Drawer()) {
        levelmenu::SetDrawer(nullptr);
    }
    plantedBridge.pump(launchOverrideSink);
}
// Keep the settings entry on touchscreen phones while hiding the game controls.
// The Dream and the TV draw no touch overlay.
extern "C" void WFAndroidTouchLayout(int w, int h, androidtouch::Layout* layout,
                                       uint32_t* held, float* x, float* y) {
    if (!menuMode.load()) {
        *layout = androidtouch::Layout{};
        *held = 0;
        *x = *y = 0;
        return;
    }
    touchBridge.layout(w, h, layout, held, x, y);
    if (phoneTouch.load()) {
        layout->stick = false;
        layout->shown = 0;
        *held = 0;
        *x = *y = 0;
    }
}
extern "C" int WFAndroidPhoneOverlayRects(int, int, const PhonepadRect** rects,
                                            int* changed, const bitmaptext::Quad** glyphs,
                                            int* glyphCount) {
    *rects = nullptr;
    *changed = 0;
    *glyphs = nullptr;
    *glyphCount = 0;
    return 0;
}

extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativePrepare(JNIEnv*, jclass) {
    closing.store(false);
    leaveRequested.store(false);
    backPending.store(false);
    menuKeys.clear();
    touchBridge.reset();
    clockMenuTouch.cancel(menuKeys);
    levelGestures.reset();
    gestureHeld = 0;
    gamepadStick.reset();
    plantedBridge.reset();
}

// A remote key while an interactive launcher runs (UI thread). Returns true when the engine uses the key,
// so the activity consumes it; any other key keeps its system meaning.
extern "C" JNIEXPORT jboolean JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeKey(JNIEnv*, jclass, jint keyCode, jboolean down) {
    const uint32_t mask = WFAndroidMapKeyCode(keyCode);
    if (!mask || !remoteInputMode.load()) return JNI_FALSE;
    if (down) menuKeys.keyDown(mask);
    else menuKeys.keyUp(mask);
    return JNI_TRUE;
}

// A hardware gamepad's stick and hat (UI thread): past half deflection a direction, through the key latch.
extern "C" JNIEXPORT jboolean JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeStick(JNIEnv*, jclass, jfloat x, jfloat y, jfloat hatX, jfloat hatY) {
    if (!remoteInputMode.load()) return JNI_FALSE;
    gamepadStick.update(x, y, hatX, hatY, menuKeys);
    return JNI_TRUE;
}

// Enable touch on phones (not TVs) and set the density scale once per player.
extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeTouchConfigure(JNIEnv*, jclass, jboolean enabled, jfloat density) {
    touchBridge.configure(enabled == JNI_TRUE, density);
    levelGestures.configure(density);
    phoneTouch.store(enabled == JNI_TRUE);
}

// The Advent app asks for the camera gestures (a drag turns, a pinch dollies); every other flavor leaves touch to the menu.
extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeLevelGestures(JNIEnv*, jclass, jboolean on) {
    levelGesturesOn.store(on == JNI_TRUE);
}

// One touch event on the surface view (UI thread): queued for the game thread, which gives it to the settings form
// and chooser. Returns true when this device takes touches here.
extern "C" JNIEXPORT jboolean JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeTouch(JNIEnv* env, jclass, jint action, jint actionIndex,
                                                          jint viewWidth, jint viewHeight, jintArray ids,
                                                          jfloatArray xs, jfloatArray ys) {
    if (!touchBridge.enabled() || !menuMode.load()) return JNI_FALSE;
    const jsize count = env->GetArrayLength(ids);
    const size_t n = static_cast<size_t>(count);
    std::vector<jint> id(n);
    std::vector<jfloat> x(n), y(n);
    env->GetIntArrayRegion(ids, 0, count, id.data());
    env->GetFloatArrayRegion(xs, 0, count, x.data());
    env->GetFloatArrayRegion(ys, 0, count, y.data());
    TouchRecord record;
    record.action = action;
    record.actionIndex = actionIndex;
    record.viewWidth = float(viewWidth);
    record.viewHeight = float(viewHeight);
    record.points.resize(n);
    for (size_t i = 0; i < n; ++i) record.points[i] = {x[i], y[i], id[i]};
    std::lock_guard<std::mutex> lock(touchQueueMutex);
    if (touchQueue.size() >= kTouchQueueMax) touchQueue.erase(touchQueue.begin());
    touchQueue.push_back(std::move(record));
    return JNI_TRUE;
}

// Back released while the launcher menu runs (UI thread); applied on the game thread.
extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeBack(JNIEnv*, jclass) {
    if (remoteInputMode.load()) backPending.store(true);
}

// Called on the player thread before nativeRun, Planted flavor only, with PlantedConfig.toLine().
// One engine launch override, schema + OAD field key + value: the engine validates it against the
// field and applies it when the level's registry loads. Level-agnostic (LevelSettings sends them);
// the Planted bridge is a separate, Planted-specific path and is not involved.
static std::string toStdString(JNIEnv* env, jstring text) {
    std::string out;
    if (!text) return out;
    const char* chars = env->GetStringUTFChars(text, nullptr);
    if (chars) {
        out = chars;
        env->ReleaseStringUTFChars(text, chars);
    }
    return out;
}

extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeLaunchOverride(
        JNIEnv* env, jclass, jstring schema, jstring key, jstring value) {
    launchOverrideSink.set(toStdString(env, schema), toStdString(env, key), toStdString(env, value));
}

extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeConfigure(JNIEnv* env, jclass, jstring line) {
    std::string text;
    if (line) {
        const char* chars = env->GetStringUTFChars(line, nullptr);
        if (chars) {
            text = chars;
            env->ReleaseStringUTFChars(line, chars);
        }
    }
    plantedBridge.configure(text);
}

extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeStop(JNIEnv*, jclass) {
    closing.store(true);
}

// Android's view of this app's memory, once per run, beside the engine's own GL_MAX_TEXTURE_SIZE line
// (VideoMemory): what docs/plans/2026-12-04-single-room-levels-use-perm-vram.md budgets textures against.
// ActivityManager derives getMemoryClass / getLargeMemoryClass / isLowRamDevice from these properties.
static long meminfoKb(const char* key) {
    FILE* f = std::fopen("/proc/meminfo", "r");
    if (!f) return -1;
    char line[128];
    long kb = -1;
    const size_t n = std::strlen(key);
    while (std::fgets(line, sizeof line, f))
        if (std::strncmp(line, key, n) == 0 && line[n] == ':') { kb = std::strtol(line + n + 1, nullptr, 10); break; }
    std::fclose(f);
    return kb;
}

static void logMemoryFacts() {
    char growth[PROP_VALUE_MAX] = {}, heap[PROP_VALUE_MAX] = {}, lowRam[PROP_VALUE_MAX] = {};
    __system_property_get("dalvik.vm.heapgrowthlimit", growth);
    __system_property_get("dalvik.vm.heapsize", heap);
    __system_property_get("ro.config.low_ram", lowRam);
    __android_log_print(ANDROID_LOG_INFO, "wf_dream",
                        "memory: memory class (dalvik.vm.heapgrowthlimit) %s, large %s, isLowRamDevice (ro.config.low_ram) %s, "
                        "MemTotal %ld kB, MemAvailable %ld kB",
                        growth, heap, *lowRam ? lowRam : "false", meminfoKb("MemTotal"), meminfoKb("MemAvailable"));
}

extern "C" JNIEXPORT void JNICALL
Java_org_worldfoundry_screensaver_TankPlayer_nativeRun(
        JNIEnv* env, jclass, jobject manager, jobject surface, jint level, jstring logPath, jobject rotation, jobject player,
        jboolean remoteInput) {
    // The index bound is the bundle's own length (it was the Aquarium's hard-coded 10). An index
    // outside it is the caller's error: say so and start nothing, never another level.
    AAssetManager* bundleAssets = AAssetManager_fromJava(env, manager);
    const int levels = bundleLevelCount(bundleAssets);
    if (levels <= 0 || level < kMenuLevel || level >= levels) {
        __android_log_print(ANDROID_LOG_ERROR, "wf_dream",
                            "level %d rejected: cd.iff holds %d levels (-1 shows the menu)", int(level), levels);
        loadingStartupFailed(env, player);
        return;
    }
    const bool menu = level == kMenuLevel;
    // The Aquarium app ships the playable menu as a second bundle; the Clocks app's chooser is inside cd.iff.
    // Only an APK that carries menu-cd.iff takes the second-bundle path.
    AAsset* menuAsset = menu ? AAssetManager_open(bundleAssets, kMenuBundleAsset, AASSET_MODE_UNKNOWN) : nullptr;
    const bool secondBundle = menuAsset != nullptr;
    if (menuAsset) AAsset_close(menuAsset);
    if (logPath) {
        const char* path = env->GetStringUTFChars(logPath, nullptr);
        if (path) {
            bridgeEngineLog(path);
            env->ReleaseStringUTFChars(logPath, path);
        }
    }
    if (menu) {
        std::fprintf(stderr, "\n=== wf_dream start the menu (%s) of %d ===\n", secondBundle ? kMenuBundleAsset : "cd.iff", levels);
        __android_log_print(ANDROID_LOG_INFO, "wf_dream", "start the menu (%s)", secondBundle ? kMenuBundleAsset : "cd.iff");
    } else {
        std::fprintf(stderr, "\n=== wf_dream start level %d of %d ===\n", int(level), levels);
        __android_log_print(ANDROID_LOG_INFO, "wf_dream", "start level %d", int(level));
    }
    logMemoryFacts();
    ANativeWindow* window = ANativeWindow_fromSurface(env, surface);
    if (!window) { loadingStartupFailed(env, player); return; }
    assets = AAssetManager_fromJava(env, manager);
    // The HUD here is only the on-screen controller: on for the menu and its tanks on a phone, off for the Dream and the TV.
    WFAndroidSetHudEnabled(menu && touchBridge.enabled() ? 1 : 0);
    // The engine's own touch settings form (an entry button at the top right, then the form) goes with the controller.
    propertyui::touchConfigure(menu && touchBridge.enabled(), touchBridge.density());
    propertyui::touchReset();
    { std::lock_guard<std::mutex> lock(touchQueueMutex); touchQueue.clear(); }
    // Set before HALStart opens the bundle, and on every run: one process may hold both modes.
    WFAndroidSetBundleAsset(secondBundle ? kMenuBundleAsset : nullptr);
    // The menu starts with no key held or latched; the game thread is not running yet.
    menuKeys.clear();
    menuSelectorWasVisible = false;
    menuMode.store(menu);
    remoteInputMode.store(menu || remoteInput == JNI_TRUE);
    if (WFAndroidEglInit(window)) {
        activeWindow = window;
        appliedCap = 0;                // a new window starts at its own size: apply the level's cap again
        surfaceWidth = ANativeWindow_getWidth(window);
        surfaceHeight = ANativeWindow_getHeight(window);
        windowReady.store(true);
        // The positional argument selects the same TOC index as the package's LevelCatalog;
        // The menu leaves it out (argv ends one early), so the bundle's shell-menu.fth asks the player.
        char arg0[] = "wf_dream";
        // Decimal, not one ASCII digit: index 10 (Sea Stars) as '0' + 10 is ':', which atoi()
        // reads as 0, so the Dream played the Clownfish tank. The engine parses it with atoi.
        char arg1[12];
        std::snprintf(arg1, sizeof arg1, "%d", int(level));
        char slotWidth[] = "--vram-slot-width=1024";
        char slotHeight[] = "--vram-slot-height=1024";
        // Page-size ceilings, not allocations: each level uses its actual page size.
        // 8192 is cast1's largest tested power-of-two edge; art sizes have their own
        // memory budget. Room-slot defaults remain unchanged for levels without VRPG.
        char permWidth[] = "--vram-perm-width=8192";
        char permHeight[] = "--vram-perm-height=8192";
        char vramWidth[] = "--vram-width=8192";
        char vramHeight[] = "--vram-height=8192";
        // No --no-fps: Show framerate defaults to On (2026-12-04), so a level's own setting decides,
        // and a saved "0" for a level is how it is turned off on the TV.
        char* argv[] = {arg0, slotWidth, slotHeight, permWidth, permHeight, vramWidth, vramHeight, arg1, nullptr, nullptr, nullptr, nullptr};
        int argc = menu ? 7 : 8;
        argv[argc] = nullptr;
        // The flavor's own VRAM sizes, if it ships a wf_args.txt (argv[1..6] are slot, perm and page width/height).
        char overrides[6][48];
        const char* const prefixes[6] = {"--vram-slot-width=", "--vram-slot-height=", "--vram-perm-width=",
                                         "--vram-perm-height=", "--vram-width=", "--vram-height="};
        for (int i = 0; i < 6; ++i) {
            if (vramOverride(prefixes[i], overrides[i], sizeof overrides[i])) {
                argv[1 + i] = overrides[i];
                __android_log_print(ANDROID_LOG_INFO, "wf_dream", "vram override: %s", overrides[i]);
            }
        }
        // A `--frame-profile` line in wf_args.txt turns on the engine's CPU frame profile (frame-profile: lines on
        // stderr, so in wf.log, every 5 s): the seahorse benchmark's method of measuring a variant APK whose only
        // change is its assets. No shipped flavor's file has the line. It goes before the level, which stays last.
        // docs/plans/2026-11-22-cuckoo-village-candle-flicker.md, verification step 0.
        // The detailed profile includes the ordinary one. Keep a single
        // argument slot even if both options appear in a diagnostic APK.
        char basicProfile[] = "--frame-profile";
        char renderProfile[] = "--render-profile";
        char pacingProfile[] = "--pacing-profile";
        char uncappedProfile[] = "--profile-uncapped";
        char frameProfileLine[48];
        char* frameProfile = vramOverride(renderProfile, frameProfileLine, sizeof frameProfileLine)
            ? renderProfile : basicProfile;
        if (vramOverride(pacingProfile, frameProfileLine, sizeof frameProfileLine))
            frameProfile = pacingProfile;
        if (vramOverride(uncappedProfile, frameProfileLine, sizeof frameProfileLine))
            frameProfile = uncappedProfile;
        if (vramOverride(frameProfile, frameProfileLine, sizeof frameProfileLine)) {
            for (int i = argc; i > 1; --i) argv[i] = argv[i - 1];
            argv[1] = frameProfile;
            argv[++argc] = nullptr;
            __android_log_print(ANDROID_LOG_INFO, "wf_dream", "wf_args.txt: %s", frameProfile);
        }
        char sceneSize[384];
        if (vramOverride("--scene-size=", sceneSize, sizeof sceneSize)) {
            for (int i = argc; i > 1; --i) argv[i] = argv[i - 1];
            argv[1] = sceneSize;
            argv[++argc] = nullptr;
        }
        // A probe pack's `--open-form=Sheet`: the settings form without a button press (engine: main.cc).
        char openForm[64];
        if (vramOverride("--open-form", openForm, sizeof openForm)) {
            for (int i = argc; i > 1; --i) argv[i] = argv[i - 1];
            argv[1] = openForm;
            argv[++argc] = nullptr;
        }
        __argc = argc;
        __argv = argv;
        // Tank 0's overrides: the engine applies them when the level registry loads.
        plantedBridge.startFirstTank(launchOverrideSink);
        RotationBridge bridge{env, rotation, nullptr, nullptr};
        WFLevelRotationHooks hooks{&bridge, levels, 0, rotationNext, rotationLoaded};
        bool rotationReady = !rotation;
        if (rotation) {
            jclass type = env->GetObjectClass(rotation);
            bridge.next = env->GetMethodID(type, "nextLevel", "()I");
            bridge.loaded = env->GetMethodID(type, "levelLoaded", "(I)Z");
            jmethodID interval = env->GetMethodID(type, "intervalSeconds", "()I");
            env->DeleteLocalRef(type);
            if (bridge.next && bridge.loaded && interval && !env->ExceptionCheck()) {
                hooks.intervalSeconds = int(env->CallIntMethod(rotation, interval));
                rotationReady = !env->ExceptionCheck() && hooks.intervalSeconds > 0;
                if (rotationReady) WFSetLevelRotationHooks(&hooks);
            }
            if (env->ExceptionCheck()) env->ExceptionClear();
        }
        jclass playerClass = env->GetObjectClass(player);
        LoadingBridge loading{env, player, env->GetMethodID(playerClass, "loadingStarted", "(IJ)V"),
            env->GetMethodID(playerClass, "loadingProgress", "(JIJJ)V"),
            env->GetMethodID(playerClass, "loadingFinished", "(J)V"),
            env->GetMethodID(playerClass, "loadingCancelled", "(J)V"),
            env->GetMethodID(playerClass, "loadingFailed", "(J)V")};
        // All callbacks stay on the synchronous HALStart thread.
        struct PickerBridge { JNIEnv* env; jobject player; jmethodID draw; };
        PickerBridge picker{env, player, nullptr};
        auto& ui = levelmenu::presentation();
        if (menu) {
            auto schemas = env->GetMethodID(playerClass, "entrySchemas", "()[Ljava/lang/String;");
            auto restore = env->GetMethodID(playerClass, "pickerCursor", "()I");
            picker.draw = env->GetMethodID(playerClass, "pickerChanged", "(IIZ)V");
            auto keys = static_cast<jobjectArray>(env->CallObjectMethod(player, schemas));
            if (keys) {
                const int n = env->GetArrayLength(keys);
                for (int i = 0; i < n; ++i) {
                    auto key = static_cast<jstring>(env->GetObjectArrayElement(keys, i));
                    ui.schemas.push_back(toStdString(env, key));
                    env->DeleteLocalRef(key);
                }
                env->DeleteLocalRef(keys);
            }
            ui.restore = env->CallIntMethod(player, restore);
            if (ui.restore >= 0) {
                ui.context = &picker;
                ui.draw = [](void* context, int cursor, int first, bool settings) {
                    auto& b = *static_cast<PickerBridge*>(context);
                    b.env->CallVoidMethod(b.player, b.draw, jint(cursor), jint(first), jboolean(settings));
                };
            }
        }
        env->DeleteLocalRef(playerClass);
        bool loadingReady = loading.start && loading.progress && loading.finish && loading.cancel && loading.failed && !env->ExceptionCheck();
        if (env->ExceptionCheck()) env->ExceptionClear();
        WFLoadingHooks loadHooks{&loading, loadingStarted, loadingProgress, loadingPresented, loadingCancelled};
        if (loadingReady) wfloading::setHooks(&loadHooks);
        if (rotationReady && loadingReady) HALStart(argc, argv, HAL_MAX_TASKS, HAL_MAX_MESSAGES, HAL_MAX_PORTS);
        else __android_log_print(ANDROID_LOG_ERROR, "wf_dream", "rotation initialization failed");
        if (!closing.load() && !leaveRequested.load() &&
                (!rotationReady || !loadingReady || (loading.generation && !loading.presented))) {
            if (loadingReady) env->CallVoidMethod(player, loading.failed, jlong(loading.generation ? loading.generation : -1));
            else loadingStartupFailed(env, player);
            if (env->ExceptionCheck()) env->ExceptionClear();
        }
        ui = {};
        if (loadingReady) wfloading::setHooks(nullptr);
        WFSetLevelRotationHooks(nullptr);
        std::fprintf(stderr, "wf_dream: HALStart returned%s\n", leaveRequested.load() ? " (Back on the menu)" : "");
        windowReady.store(false);
        activeWindow = nullptr;
        WFAndroidEglTerm();
    } else if (!closing.load()) loadingStartupFailed(env, player);
    menuMode.store(false);
    remoteInputMode.store(false);
    menuKeys.clear();
    assets = nullptr;
    ANativeWindow_release(window);
}
