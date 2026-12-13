// Touch navigation for the Aquarium and Clocks phone choosers, without an on-screen gamepad.
#pragma once

#include <cmath>
#include <cstdint>
#include <hal/touch_controls.h>
#include "menu_key_latch.h"

class ClockMenuTouch {
public:
    void down(int pointer, float x, float y, int row, float rowHeight = 100.f) {
        if (pointer_ >= 0) return;
        pointer_ = pointer;
        x_ = x;
        y_ = y;
        lastY_ = y;
        rowHeight_ = rowHeight > 0 ? rowHeight : 100.f;
        row_ = row;
        dragged_ = false;
    }

    void move(int pointer, float y, MenuKeyLatch& keys) {
        if (pointer != pointer_) return;
        (void)keys;
        if (!dragged_ && std::fabs(y - y_) < rowHeight_ * .32f) return;
        dragged_ = true;
        const float dy = y - lastY_;
        const int steps = int(dy / rowHeight_);
        if (steps) {
            pending_ -= steps;
            lastY_ += steps * rowHeight_;
        }
    }

    int up(int pointer, float x, float y, int row, MenuKeyLatch& keys) {
        if (pointer != pointer_) return -1;
        const int chosen = !dragged_ && row_ >= 0 && row == row_ &&
                           std::fabs(x - x_) < 24.f && std::fabs(y - y_) < 24.f ? row : -1;
        pointer_ = -1;
        row_ = -1;
        dragged_ = false;
        return chosen;
    }

    // A press and a release frame per row: the menu responds to edges, not
    // repeated held frames. Pending steps survive the end of a quick swipe.
    uint32_t tick() {
        if (release_) { release_ = false; return 0; }
        if (!pending_) return 0;
        const bool down = pending_ > 0;
        pending_ += down ? -1 : 1;
        release_ = true;
        return down ? wftouch::Down : wftouch::Up;
    }

    void cancel(MenuKeyLatch& keys) {
        (void)keys;
        pending_ = 0;
        release_ = false;
        pointer_ = -1;
        row_ = -1;
        dragged_ = false;
    }

private:
    int pointer_ = -1;
    int row_ = -1;
    float x_ = 0;
    float y_ = 0;
    bool dragged_ = false;
    float lastY_ = 0, rowHeight_ = 100.f;
    int pending_ = 0;
    bool release_ = false;
};
