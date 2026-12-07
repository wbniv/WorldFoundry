#include <game/loading_events.h>
#include <cassert>
#include <vector>
struct Events { std::vector<int> values; };
int main() {
    Events e;
    WFLoadingHooks h{&e,
        [](void* p,int,std::uint64_t) { static_cast<Events*>(p)->values.push_back(1); },
        [](void* p,std::uint64_t,std::uint64_t,std::uint64_t) { static_cast<Events*>(p)->values.push_back(2); },
        [](void* p,std::uint64_t) { static_cast<Events*>(p)->values.push_back(3); },
        [](void* p,std::uint64_t) { static_cast<Events*>(p)->values.push_back(4); }};
    wfloading::setHooks(&h); wfloading::begin(0); wfloading::progress(0,3);
    wfloading::rendered(); wfloading::swapped(true); // not ready
    wfloading::ready(); wfloading::rendered(); wfloading::swapped(false);
    wfloading::swapped(true); // failed swap cannot present a stale frame
    assert((e.values == std::vector<int>{1,2}));
    wfloading::rendered(); wfloading::swapped(true); wfloading::cancel();
    wfloading::begin(1); wfloading::begin(2); wfloading::setHooks(nullptr);
    assert((e.values == std::vector<int>{1,2,3,1,4,1,4}));
}
