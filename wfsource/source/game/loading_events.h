#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>

// Ordered load stages. Keep the values in sync with the Android LoadingProgress
// model; callbacks run on the engine/render thread and hosts must marshal UI work.
enum class WFLoadingStage : int {
    LevelData = 0, PermanentAssets = 1, Actors = 2, Finalize = 3,
    Prewarm = 4, FirstFrame = 5
};
struct WFLoadingHooks {
    void* context;
    void (*started)(void*, int, std::uint64_t);
    void (*progress)(void*, std::uint64_t, WFLoadingStage, std::uint64_t, std::uint64_t);
    void (*presented)(void*, std::uint64_t);
    void (*cancelled)(void*, std::uint64_t);
};
namespace wfloading {
struct State { WFLoadingHooks hooks{}; std::uint64_t generation=0; bool active=false, ready=false, rendered=false; };
inline State& state() { static State s; return s; }
inline void cancel() { auto& s=state(); if (s.active && s.hooks.cancelled) s.hooks.cancelled(s.hooks.context,s.generation); s.active=s.ready=s.rendered=false; }
inline void setHooks(const WFLoadingHooks* hooks) { cancel(); state().hooks=hooks ? *hooks : WFLoadingHooks{}; }
inline void begin(int level) { cancel(); auto& s=state(); ++s.generation; s.active=true; if(std::getenv("WF_LOADING_TRACE")) std::fprintf(stderr,"loading-trace: start level=%d generation=%llu\n",level,(unsigned long long)s.generation); if(s.hooks.started) s.hooks.started(s.hooks.context,level,s.generation); }
inline void progress(WFLoadingStage stage,std::uint64_t done,std::uint64_t total) { auto& s=state(); if(s.active && s.hooks.progress) s.hooks.progress(s.hooks.context,s.generation,stage,done,total); }
inline void ready() { if(state().active) state().ready=true; }
inline void rendered() { auto& s=state(); if(s.active && s.ready) s.rendered=true; }
inline void swapped(bool success) { auto& s=state(); if(!s.active || !s.rendered) return; s.rendered=false; if(success) { s.active=false; if(std::getenv("WF_LOADING_TRACE")) std::fprintf(stderr,"loading-trace: presented generation=%llu\n",(unsigned long long)s.generation); if(s.hooks.presented) s.hooks.presented(s.hooks.context,s.generation); } }
}
