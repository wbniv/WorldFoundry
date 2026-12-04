// The level camera gestures, pure logic (android/screensaver/src/main/cpp/level_gestures.h;
// docs/plans/2026-12-03-advent-camera.md phase C4). Built and run by `task test-level-gestures` in
// wf-linux-test:local with plain g++: no Android, no engine.
#undef NDEBUG  // the checks below carry side effects
#include "level_gestures.h"
#include <cassert>
#include <cstdio>

namespace {
int checks = 0;
#define CHECK(x) do { assert(x); ++checks; } while (0)

using LG = LevelGestures;
constexpr float kDensity = 2.0f;        // pixels per dp
constexpr float kFrame = 1.0f / 60.0f;

wftouch::Point at(float x, float y, int id = 0) { return {x, y, id}; }

// A finger down, then dragged `dxDp` over `frames` frames; returns the mask on the last frame.
uint32_t drag(LG& g, float dxDp, int frames, float x0 = 400, float y0 = 300) {
    wftouch::Point p = at(x0, y0);
    g.event(LG::kActionDown, 0, &p, 1);
    uint32_t m = 0;
    for (int i = 1; i <= frames; ++i) {
        p.x = x0 + dxDp * kDensity * float(i) / float(frames);
        g.event(LG::kActionMove, 0, &p, 1);
        m = g.tick(kFrame);
    }
    return m;
}
}  // namespace

int main() {
    // A tap, or a finger resting, steers nothing.
    {
        LG g; g.configure(kDensity);
        wftouch::Point p = at(400, 300);
        CHECK(g.event(LG::kActionDown, 0, &p, 1) == 0);
        for (int i = 0; i < 120; ++i) CHECK(g.tick(kFrame) == 0);
        CHECK(g.event(LG::kActionUp, 0, &p, 1) == 0);
        CHECK(g.fingers() == 0);
    }
    // A wiggle inside the dead zone steers nothing.
    {
        LG g; g.configure(kDensity);
        CHECK(drag(g, 2.0f, 6) == 0);
    }
    // Dragging right sets kTurnL (the scene follows the finger), left sets kTurnR; a vertical drag sets nothing.
    {
        LG g; g.configure(kDensity);
        CHECK(drag(g, 60.0f, 20) == LG::kTurnL);
    }
    {
        LG g; g.configure(kDensity);
        CHECK(drag(g, -60.0f, 20) == LG::kTurnR);
    }
    {
        LG g; g.configure(kDensity);
        wftouch::Point p = at(400, 300);
        g.event(LG::kActionDown, 0, &p, 1);
        for (int i = 0; i < 20; ++i) { p.y += 8; g.event(LG::kActionMove, 0, &p, 1); CHECK(g.tick(kFrame) == 0); }
    }
    // The camera keeps turning while the finger keeps moving, and stops a moment after the finger does.
    {
        LG g; g.configure(kDensity);
        CHECK(drag(g, 90.0f, 30) == LG::kTurnL);
        int frames = 0;
        while (g.tick(kFrame) != 0) { ++frames; CHECK(frames < 120); }
        CHECK(frames >= 5 && frames <= 40);                  // a short coast, not a lock
        for (int i = 0; i < 30; ++i) CHECK(g.tick(kFrame) == 0);
    }
    // Reversing answers at once: the anchor never trails by more than kMaxLag.
    {
        LG g; g.configure(kDensity);
        wftouch::Point p = at(400, 300);
        g.event(LG::kActionDown, 0, &p, 1);
        for (int i = 0; i < 30; ++i) { p.x += 40; g.event(LG::kActionMove, 0, &p, 1); g.tick(kFrame); }
        CHECK(g.mask() == LG::kTurnL);
        int frames = 0;
        uint32_t m = LG::kTurnL;
        while (m != LG::kTurnR && frames < 20) { p.x -= 40; g.event(LG::kActionMove, 0, &p, 1); m = g.tick(kFrame); ++frames; }
        CHECK(m == LG::kTurnR && frames <= 3);
    }
    // Two fingers: spreading sets kIn, pinching sets kOut, and the first finger's drag no longer turns.
    {
        LG g; g.configure(kDensity);
        wftouch::Point pts[2] = {at(300, 300, 0), at(500, 300, 1)};
        g.event(LG::kActionDown, 0, pts, 1);
        g.event(LG::kActionPointerDown, 1, pts, 2);
        CHECK(g.fingers() == 2 && g.mask() == 0);
        uint32_t m = 0;
        for (int i = 0; i < 15; ++i) {
            pts[0].x -= 10; pts[1].x += 10;
            g.event(LG::kActionMove, 0, pts, 2);
            m = g.tick(kFrame);
        }
        CHECK(m == LG::kIn);
        for (int i = 0; i < 90; ++i) m = g.tick(kFrame);
        CHECK(m == 0);                                         // fingers still: it stops
        for (int i = 0; i < 15; ++i) {
            pts[0].x += 10; pts[1].x -= 10;
            g.event(LG::kActionMove, 0, pts, 2);
            m = g.tick(kFrame);
        }
        CHECK(m == LG::kOut);
    }
    // The second finger lifting re-anchors the first: no turn jumps out of the pinch.
    {
        LG g; g.configure(kDensity);
        wftouch::Point pts[2] = {at(300, 300, 0), at(500, 300, 1)};
        g.event(LG::kActionDown, 0, pts, 1);
        g.event(LG::kActionPointerDown, 1, pts, 2);
        for (int i = 0; i < 10; ++i) { pts[0].x -= 10; pts[1].x += 10; g.event(LG::kActionMove, 0, pts, 2); g.tick(kFrame); }
        g.event(LG::kActionPointerUp, 1, pts, 2);
        wftouch::Point one[1] = {pts[0]};
        CHECK(g.event(LG::kActionMove, 0, one, 1) == 0);
        CHECK(g.fingers() == 1 && g.tick(kFrame) == 0);
    }
    // Pointers are tracked by id, not index: the first finger lifting leaves the second as the dragger.
    {
        LG g; g.configure(kDensity);
        wftouch::Point pts[2] = {at(300, 300, 7), at(500, 300, 9)};
        g.event(LG::kActionDown, 0, pts, 1);
        g.event(LG::kActionPointerDown, 1, pts, 2);
        g.event(LG::kActionPointerUp, 0, pts, 2);               // id 7 goes up
        wftouch::Point one = at(500, 300, 9);
        g.event(LG::kActionMove, 0, &one, 1);
        for (int i = 0; i < 15; ++i) { one.x += 12; g.event(LG::kActionMove, 0, &one, 1); g.tick(kFrame); }
        CHECK(g.mask() == LG::kTurnL);
    }
    // Cancel and up let go of everything.
    {
        LG g; g.configure(kDensity);
        drag(g, 80.0f, 20);
        wftouch::Point p = at(0, 0);
        CHECK(g.event(LG::kActionCancel, 0, &p, 1) == 0 && g.fingers() == 0 && g.tick(kFrame) == 0);
    }
    // The steering bits are the spare joystick bits EJ_BUTTONB_E..H (sjoystic.h) and nothing the menu uses.
    CHECK(LG::kTurnL == 0x10 && LG::kTurnR == 0x20 && LG::kIn == 0x40 && LG::kOut == 0x80);
    CHECK((LG::kAll & (wftouch::A | wftouch::Up | wftouch::Down | wftouch::Left | wftouch::Right)) == 0);
    std::printf("level_gestures: %d checks passed\n", checks);
    return 0;
}
