#include <game/loading_events.h>
#include <cassert>
#include <vector>
struct Events { std::vector<int> values; };
int main() {
    Events e;
    WFLoadingHooks h{&e,
        [](void* p,int,std::uint64_t) { static_cast<Events*>(p)->values.push_back(1); },
        [](void* p,std::uint64_t,WFLoadingStage stage,std::uint64_t,std::uint64_t) { static_cast<Events*>(p)->values.push_back(10 + int(stage)); },
        [](void* p,std::uint64_t) { static_cast<Events*>(p)->values.push_back(3); },
        [](void* p,std::uint64_t) { static_cast<Events*>(p)->values.push_back(4); }};
    wfloading::setHooks(&h); wfloading::begin(0);
    wfloading::progress(WFLoadingStage::LevelData, 0, 1);
    wfloading::progress(WFLoadingStage::PermanentAssets, 1, 3);
    wfloading::progress(WFLoadingStage::Actors, 4, 8);
    wfloading::progress(WFLoadingStage::FirstFrame, 500, 1000);
    wfloading::rendered(); wfloading::swapped(true); // not ready
    wfloading::ready(); wfloading::rendered(); wfloading::swapped(false);
    wfloading::swapped(true); // failed swap cannot present a stale frame
    assert((e.values == std::vector<int>{1,10,11,12,15}));
    wfloading::rendered(); wfloading::swapped(true); wfloading::cancel();
    wfloading::begin(1); wfloading::begin(2); wfloading::setHooks(nullptr);
    assert((e.values == std::vector<int>{1,10,11,12,15,3,1,4,1,4}));
}
