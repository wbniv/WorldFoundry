#ifndef WF_GAME_LEVEL_ROTATION_H
#define WF_GAME_LEVEL_ROTATION_H

#include <chrono>

// Optional host policy for the native level loop. Registration, callbacks and
// clearing occur on the game thread; pointers are valid only for that run.
// No Android, persistence, random or UI types belong in this interface.
struct WFLevelRotationHooks {
    void* context;
    int levelCount;
    int intervalSeconds;
    int (*nextLevel)(void* context);
    bool (*levelLoaded)(void* context, int index);
};

// The count of bundle levels comes from the host; tocEntries also bounds the
// seek even if the host and bundle disagree. The first TOC entry is the shell.
inline bool WFLevelRotationValidIndex(int index, int levelCount, int tocEntries) {
    return index >= 0 && index < levelCount && tocEntries > 1 && index < tocEntries - 1;
}

class WFLevelRotationClock {
public:
    using Clock = std::chrono::steady_clock;
    void reset() { elapsed_ = 0; running_ = false; }
    void tick(Clock::time_point now, bool active) {
        if (active) {
            if (running_) elapsed_ += std::chrono::duration<double>(now - last_).count();
            running_ = true;
        } else running_ = false;
        last_ = now;
    }
    double elapsed() const { return elapsed_; }
private:
    Clock::time_point last_{};
    double elapsed_ = 0;
    bool running_ = false;
};

// A null pointer disables rotation. The host owns the pointed-to structure.
void WFSetLevelRotationHooks(const WFLevelRotationHooks* hooks);
int WFLevelRotationSeconds();
double WFLevelRotationElapsed();

#endif
