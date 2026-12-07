#include <game/loading_catalog.h>
#include <cassert>
int main() {
    const std::string one = "# comment\ntitle clocks\n level\tmonastery_village-standalone.iff | Cloudgate Gompa\n";
    assert(wfloading::levelId(one, 0) == "monastery_village");
    assert(wfloading::levelId(one, -1) == "monastery_village");
    assert(wfloading::levelId(one, 1).empty());
    const std::string two = one + "level minute_machine-standalone.iff | Minute Machine\n";
    assert(wfloading::levelId(two, 1) == "minute_machine");
    assert(wfloading::levelId(two, -1).empty());
    assert(wfloading::levelId("level ../bad-standalone.iff | bad\n", 0).empty());
    assert(wfloading::levelId("level bad-standalone.iff\n", 0).empty());
}
