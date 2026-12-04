// Touch gestures that steer a level's camera on a touchscreen phone or tablet: a one-finger drag turns it round the
// scene, a two-finger spread or pinch dollies it in or out. They become four spare joystick bits (EJ_BUTTONB_E..H), so
// the level's director reads them from the same raw-buttons mailbox as the TV remote's keys; the Advent 24 Buildings
// director treats them like held D-pad keys that start at once (wflevels/advent_24_buildings/layout.py BTN_TURN_L ...).
// Pure C++ (no Android or engine types beyond hal/touch_controls.h), so tests/level_gestures_test.cpp builds it on the
// host (`task test-level-gestures`). docs/plans/2026-12-03-advent-camera.md, phase C4.
//
// Game thread only: events come from the touch queue, tick() once per frame.
//
// The camera steers at a fixed rate while a bit is set, so the gesture is a floating stick, not a position: each finger
// has an anchor that trails it. The bit is set while the finger is further than the dead zone from its anchor, and the
// anchor catches up with time constant kTau, so the camera stops a moment after the finger does. The scene follows the
// finger: dragging right sets kTurnL (the eye moves left, the scene moves right), spreading sets kIn.
#pragma once

#include <cmath>
#include <cstddef>
#include <cstdint>
#include <vector>

#include <hal/touch_controls.h>

class LevelGestures {
public:
    // EJ_BUTTONB_E, F, G, H (wfsource/source/hal/sjoystic.h).
    static constexpr uint32_t kTurnL = 1u << 4, kTurnR = 1u << 5, kIn = 1u << 6, kOut = 1u << 7;
    static constexpr uint32_t kAll = kTurnL | kTurnR | kIn | kOut;
    // android.view.MotionEvent action codes.
    static constexpr int kActionDown = 0, kActionUp = 1, kActionMove = 2, kActionCancel = 3, kActionPointerDown = 5,
                         kActionPointerUp = 6;
    static constexpr float kDeadDrag = 3.0f, kDeadPinch = 4.0f;   // dp from the anchor before a bit is set
    static constexpr float kMaxLag = 40.0f;                        // dp the anchor may trail by: reversing answers at once
    static constexpr float kTau = 0.12f;                           // seconds for the anchor to close on a still finger

    // Before a run: the display's density scale (pixels per dp).
    void configure(float density) { density_ = density > 0 ? density : 1.0f; }

    // One touch event; `points` are the view's pixels, all pointers down. Returns the steering bits now.
    uint32_t event(int action, int actionIndex, const wftouch::Point* points, size_t count) {
        if (action == kActionCancel || action == kActionUp) {
            fingers_.clear();
        } else {
            if (action == kActionDown || action == kActionPointerDown) {
                if (actionIndex >= 0 && size_t(actionIndex) < count) addFinger(points[actionIndex]);
            } else if (action == kActionPointerUp) {
                if (actionIndex >= 0 && size_t(actionIndex) < count) dropFinger(points[actionIndex].id);
            }
            for (size_t i = 0; i < count; i++)   // every event carries every pointer's position
                if (Finger* f = find(points[i].id)) { f->x = points[i].x; f->y = points[i].y; }
        }
        clamp();
        return mask();
    }

    // Once per frame: the anchors close on the fingers. Returns the steering bits now.
    uint32_t tick(float seconds) {
        const float k = 1.0f - std::exp(-(seconds > 0 ? seconds : 0.0f) / kTau);
        for (Finger& f : fingers_) f.ax += (f.x - f.ax) * k;
        padd_ += (pinchDistance() - padd_) * k;
        clamp();
        return mask();
    }

    uint32_t mask() const {
        const float dp = density_;
        if (fingers_.size() == 1) {
            const float dx = (fingers_[0].x - fingers_[0].ax) / dp;
            return dx > kDeadDrag ? kTurnL : dx < -kDeadDrag ? kTurnR : 0;
        }
        if (fingers_.size() >= 2) {
            const float dd = (pinchDistance() - padd_) / dp;
            return dd > kDeadPinch ? kIn : dd < -kDeadPinch ? kOut : 0;
        }
        return 0;
    }

    size_t fingers() const { return fingers_.size(); }
    void reset() { fingers_.clear(); }

private:
    struct Finger { int id; float x, y, ax; };

    Finger* find(int id) {
        for (Finger& f : fingers_) if (f.id == id) return &f;
        return nullptr;
    }
    void addFinger(const wftouch::Point& p) {
        if (find(p.id)) return;
        fingers_.push_back({p.id, p.x, p.y, p.x});
        reanchor();
    }
    void dropFinger(int id) {
        for (size_t i = 0; i < fingers_.size(); i++)
            if (fingers_[i].id == id) { fingers_.erase(fingers_.begin() + long(i)); break; }
        reanchor();
    }
    // The number of fingers changed: every gesture restarts from where the fingers are, so nothing jumps.
    void reanchor() {
        for (Finger& f : fingers_) f.ax = f.x;
        padd_ = pinchDistance();
    }
    float pinchDistance() const {
        if (fingers_.size() < 2) return 0.0f;
        return std::hypot(fingers_[0].x - fingers_[1].x, fingers_[0].y - fingers_[1].y);
    }
    void clamp() {
        const float lag = kMaxLag * density_;
        for (Finger& f : fingers_) {
            if (f.x - f.ax > lag) f.ax = f.x - lag;
            if (f.ax - f.x > lag) f.ax = f.x + lag;
        }
        const float d = pinchDistance();
        if (d - padd_ > lag) padd_ = d - lag;
        if (padd_ - d > lag) padd_ = d + lag;
    }

    std::vector<Finger> fingers_;
    float padd_ = 0.0f;       // the pinch distance anchor
    float density_ = 1.0f;
};
