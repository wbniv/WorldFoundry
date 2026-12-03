#include "game/level_rotation.h"
#include <cassert>

int main() {
    assert(WFLevelRotationValidIndex(0, 2, 4));
    assert(WFLevelRotationValidIndex(1, 2, 4));
    assert(!WFLevelRotationValidIndex(-1, 2, 4));
    assert(!WFLevelRotationValidIndex(2, 2, 4));
    assert(!WFLevelRotationValidIndex(1, 2, 2));
    assert(!WFLevelRotationValidIndex(0, 0, 4));
    WFLevelRotationClock clock;
    using namespace std::chrono;
    const auto start = WFLevelRotationClock::Clock::time_point{};
    clock.tick(start, true);
    clock.tick(start + seconds(60), true);
    assert(clock.elapsed() == 60);
    clock.tick(start + seconds(61), false);
    clock.tick(start + seconds(600), true);
    assert(clock.elapsed() == 60);
    clock.tick(start + seconds(601), true);
    assert(clock.elapsed() == 61);
    clock.reset();
    assert(clock.elapsed() == 0);
}
