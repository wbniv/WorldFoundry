// CPU-only diagnostic. No simulation of GPU or engine presentation costs.
#include "../wflevels/japanese_maple/runtime_tree.h"
#include <chrono>
#include <cstdio>
#include <set>

namespace {
using namespace maple;
using Clock = std::chrono::steady_clock;
double scanlines(Clock::time_point t) {
    return std::chrono::duration<double>(Clock::now()-t).count()*59.94*1125;
}

bool valid(const Tree& tree) {
    if(tree.nodes.empty() || tree.twigs>440 || tree.forks>88)return false;
    int index=0;
    for(const auto& node:tree.nodes) {
        if(node.parent>=index || (index && node.parent<0))return false;
        if(index && node.birth<tree.nodes[node.parent].birth)return false;
        ++index;
    }
    for(const auto& m:tree.mesh) {
        if(!m.size() || m.size()>=32000 || m.faces.size()>=32000)return false;
        for(auto& f:m.faces)for(int i:{f.a,f.b,f.c})if(i<0 || i>=m.size())return false;
        for(auto& v:m.vertices) {
            if(v.u<0 || v.v<0 || v.u>1 || v.v>1)return false;
            for(auto& p:v.pose) {
                if(!std::isfinite(p.dot(p)) || std::abs(p.x)>4 || std::abs(p.y)>4 ||
                   p.z<-.3f || p.z>5)return false;
            }
        }
    }
    return true;
}

// Compare stable branch paths and quantized sockets across builds.
uint32_t signature(const Tree& t) {
    uint32_t x=0;
    for(auto& n:t.nodes) {
        x=mix(x+uint32_t(n.parent));
        for(auto& p:n.end)for(float v:{p.x,p.y,p.z})x=mix(x+uint32_t(std::lround(v*1000)));
    }
    return x;
}
void report(const char* name,std::vector<double> samples) {
    std::sort(samples.begin(),samples.end());
    std::printf("%s n=%zu median=%.2f p95=%.2f max=%.2f scanlines\n",name,samples.size(),
        samples[samples.size()/2],samples[(samples.size()*95-1)/100],samples.back());
}

volatile float sink;
} // namespace

int wf_nt_maple() {
    std::puts("CPU only, normalized scanlines at 59.94 Hz / 1125 scanlines per refresh");
    Tree active,staging;
    Recipe r;
    auto start=Clock::now();
    if(!generate(active,r))return 1;
    double cold=scanlines(start);
    int size=0;
    for(auto& m:active.mesh)size+=m.size();
    std::printf("first=%.2f scanlines vertices=%d storage=%zu bytes\n",cold,size,active.storage());
    if(!valid(active) || active.twigs!=440 || active.forks!=88)return 2;
    std::set<uint32_t> signatures;
    for(int seed:{0,42,43,298,65535,371,49152}) {
        r.seed=seed;
        if(!generate(staging,r) || !valid(staging))return 3;
        auto sig=signature(staging);
        if(!signatures.insert(sig).second)return 4;
        std::printf("seed=%d forks=%u twigs=%u signature=%08x\n",seed,staging.forks,staging.twigs,sig);
        r.density=50;r.trim=true;
        if(!generate(staging,r)||!valid(staging)||signature(staging)!=sig)return 5;
        r.density=100;r.trim=false;
    }
    for(int i=0;i<128;i++) {
        r={};r.seed=uint16_t(i*509);r.forkCm=i&1?150:75;r.bend=i&2?125:0;
        r.spread=i&4?120:80;r.flare=i&8?125:75;r.roots=i&16?125:75;
        r.elevation=i&32?20:-20;r.asymmetry=i&64?150:0;
        if(!generate(staging,r)||!valid(staging)){std::printf("bad recipe %d\n",i);return 6;}
    }
    std::vector<double> builds[3],edits,poses;
    std::vector<Point> output(size);
    for(int trial=0;trial<60;trial++) {
        for(int n=0;n<3;n++) {
            int mode=(n+trial)%3;
            r={}; r.density=100-25*mode;
            start=Clock::now();
            bool ok=generate(staging,r);
            builds[mode].push_back(scanlines(start));
            if(!ok || !valid(staging) || staging.mesh[Tree::Tips].size()!=1760*r.density/100)return 7;
        }
        r={};r.seed=uint16_t(mix(trial));r.bend=trial*2;
        start=Clock::now();
        bool ok=generate(staging,r);
        edits.push_back(scanlines(start));
        if(!ok || !valid(staging))return 8;
        for(int step=0;step<10;step++) {
            float weights[]={0,0,.5f,.5f,0,std::sin((trial*10+step)*.05f)};
            int i=0;
            start=Clock::now();
            for(auto& m:active.mesh)for(auto& v:m.vertices)output[i++]=blend(v,weights);
            poses.push_back(scanlines(start));
            float sum=0;
            for(auto& p:output)sum+=p.x+p.y+p.z;
            sink=sum;
        }
    }
    report("build100",builds[0]);report("build75",builds[1]);report("build50",builds[2]);
    report("reseed",edits);report("blend",poses);
    return 0;
}
#ifndef __ANDROID__
int main(){return wf_nt_maple();}
#endif
