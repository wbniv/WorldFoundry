// Portable tree recipe and six-pose generator for the maple study and pond.
// Local coordinates in metres. No dependence on an engine or Blender context.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>

namespace maple {
constexpr float tau = 6.28318530718f;
constexpr float ages[] = {0,10,30,60,90,120};
struct Recipe {
    uint16_t seed = 42;
    int forkCm = 99, bend = 100, spread = 100;
    int flare = 100, roots = 100, elevation = 0, asymmetry = 100, twigs = 0;
    int density = 100;
    bool trim = false;
    bool valid() const {
        return forkCm>=75 && forkCm<=150 && bend>=0 && bend<=125 &&
            spread>=80 && spread<=120 && flare>=75 && flare<=125 &&
            roots>=75 && roots<=125 && elevation>=-20 && elevation<=20 &&
            asymmetry>=0 && asymmetry<=150 && (!twigs || (twigs>=3 && twigs<=5)) &&
            (density==100 || density==75 || density==50);
    }
};
struct Point {
    float x=0,y=0,z=0;
    Point operator+(Point b) const { return {x+b.x,y+b.y,z+b.z}; }
    Point operator-(Point b) const { return {x-b.x,y-b.y,z-b.z}; }
    Point operator*(float s) const { return {x*s,y*s,z*s}; }
    float dot(Point b) const { return x*b.x+y*b.y+z*b.z; }
    Point normalized() const { return *this*(1/std::sqrt(std::max(1e-12f,dot(*this)))); }
    Point cross(Point b) const { return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x}; }
};
constexpr Point up{0,0,1};
inline Point radial(float a) { return {std::cos(a),std::sin(a),0}; }
inline float ramp(float x) { return std::clamp(x,0.f,1.f); }
using Path = std::array<Point,6>;
struct Vertex {
    Path pose;
    Point wind, color;
    float u,v;
};
struct Face { int a,b,c; };
struct Mesh {
    std::vector<Vertex> vertices;
    std::vector<Face> faces;
    int size() const { return int(vertices.size()); }
    void add(const Path& p,Point color,float u=0,float v=0) {
        auto q=p.back();
        float h=q.z*.25f;
        vertices.push_back({p, Point{.053f,.014f,-.008f}*(h*h*(1+.22f*q.x)),color,u,v});
    }
    void quad(int a,int b,int c,int d) {
        faces.push_back({a,b,c}); faces.push_back({a,c,d});
    }
    void join(int sides) {
        int a=size()-2*sides;
        for(int k=0;k<sides;k++){
            int i=a+k,j=a+(k+1)%sides;
            quad(i,j,j+sides,i+sides);
        }
    }
};
// Independent integer streams keyed by branch path. Changing the number of
// children on one fork must never perturb its neighbours.
inline uint32_t mix(uint32_t x) {
    x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; return x^(x>>16);
}
struct Random {
    uint32_t state;
    float between(float lo,float hi) {
        return lo+(hi-lo)*float(mix(state++)>>8)/16777216.f;
    }
};
struct Node {
    Path end;
    int parent;
    float birth;
};
struct Tree {
    enum {Wood,Pairs,Tips,Fill};
    std::array<Mesh,4> mesh;
    std::vector<Node> nodes;
    unsigned forks=0, twigs=0;
    size_t storage() const {
        size_t n=nodes.capacity()*sizeof(Node);
        for(auto& m:mesh)n+=m.vertices.capacity()*sizeof(Vertex)+m.faces.capacity()*sizeof(Face);
        return n;
    }
};

namespace detail {
constexpr Point bark{.58f,.455f,.363f};
struct Station {float x,y,z,r;};
constexpr Station stations[] = {
 {0,0,0,.318f},{-.016f,.008f,.105f,.254f},{-.092f,.043f,.265f,.198f},
 {-.149f,.108f,.46f,.171f},{-.088f,.124f,.64f,.166f},{.09f,.066f,.80f,.169f},
 {.285f,-.047f,.99f,.187f},{.446f,-.092f,1.21f,.147f},{.438f,-.041f,1.395f,.154f},
 {.26f,.088f,1.61f,.113f},{-.047f,.199f,1.79f,.119f},{-.226f,.16f,2.01f,.092f},
 {-.195f,.035f,2.235f,.094f},{.04f,.09f,2.59f,.075f},{.11f,.06f,2.99f,.059f},
 {.36f,.18f,3.38f,.041f},{.25f,.26f,3.75f,.014f}
};
inline void trunk(Tree& tree,const Recipe& r) {
    auto& wood=tree.mesh[Tree::Wood];
    Random rng{mix(r.seed)};
    const float lean=r.seed==42?0:rng.between(-.35f,.35f);
    const float twist=r.seed==42?0:rng.between(-.28f,.28f);
    const float fork=r.forkCm*.01f;
    constexpr float heights[]={.435f,1.17f,2.64f,3.75f,3.75f,3.75f};
    Point centre[17];
    float radius[17];
    for(int i=0;i<17;i++) {
        auto s=stations[i];
        float t=ramp((s.z-.265f)/3.485f);
        float z=s.z<=.99f?s.z*fork/.99f:fork+(s.z-.99f)*(3.75f-fork)/2.76f;
        centre[i]={(s.x+t*lean+twist*std::sin(t*tau))*r.bend*.01f,
                   (s.y+twist*(1-std::cos(t*tau)))*r.bend*.01f,z};
        radius[i]=s.r*(1+(r.flare*.01f-1)*ramp(1-s.z*2));
    }
    // Two rings per station interval. Even rings are exact limb sockets.
    for(int i=0;i<=32;i++) {
        int a=i/2,b=std::min(16,a+1);
        auto mid=(centre[a]+centre[b])*.5f;
        auto p=i%2?mid+(mid*2-centre[std::max(0,a-1)]-centre[std::min(16,b+1)])*.0625f:centre[a];
        float rad=i%2?(radius[a]+radius[b])*.5f:radius[a];
        Path line;
        for(int j=0;j<6;j++) {
            float bend=.29f+.71f*std::pow(ramp(ages[j]/60),.74f);
            auto q=p;
            if(q.z>heights[j]) {
                int h=1;
                while(h<16 && centre[h].z<heights[j])++h;
                auto delta=centre[h]-centre[h-1];
                q=centre[h-1]+delta*((heights[j]-centre[h-1].z)/delta.z);
            }
            line[j]={q.x*bend,q.y*bend,q.z};
        }
        if(!(i%2))tree.nodes.push_back({line,a-1,0});
        for(int k=0;k<9;k++) {
            float angle=tau*k/9;
            Point n=radial(angle);
            if(!i)n.z=-.10f;
            float ridge=.091f*std::cos(4*angle-2.8f*p.z)+.057f*std::sin(7*angle+2.3f*p.z);
            float relief=ridge+.21f*std::exp(-p.z/.15f)+.18f*std::exp(-48*(p.z-fork)*(p.z-fork));
            Path v;
            for(int j=0;j<6;j++) {
                float age=ages[j]/120, mature=std::pow(age,.64f);
                float grow=i==32 && ages[j]>=60?1:ramp((heights[j]-p.z)/.21f);
                v[j]=line[j]+n*(rad*grow*(.072f+.928f*mature)*(1+mature*relief));
            }
            wood.add(v,bark*(.73f-.15f*n.x-.16f*n.y+ridge));
        }
        if(i)wood.join(9);
    }
    constexpr float reach[]={.71f,.50f,.59f,.79f,.61f,.51f,.75f,.48f};
    for(int i=0;i<8;i++) {
        Point out=radial(i*tau/8+rng.between(-.19f,.19f)),side=up.cross(out);
        for(int q=0;q<=3;q++) {
            float t=q/3.f;
            for(int k=0;k<5;k++) {
                float angle=k*tau/5;
                Point v=out*(.08f*(1-t)+reach[i]*r.roots*.01f*t)
                    +side*(.11f*(1-t)*std::cos(angle)+.065f*std::sin(4*t))
                    +up*(.215f*(1-t)*(1-t)-.041f*t+.105f*(1-t)*std::sin(angle));
                Path points;
                for(int j=0;j<6;j++)points[j]=v*(.09f+.91f*std::pow(ages[j]/120,.62f));
                wood.add(points,bark*(.6f+.28f*std::sin(angle)));
            }
            if(q)wood.join(5);
        }
    }
}

inline int limb(Tree& tree,int parent,Point delta,float birth,float radius,int sides) {
    Path start=tree.nodes[parent].end, end;
    for(int j=0;j<6;j++)end[j]=start[j]+delta*ramp((ages[j]-birth)/18);
    auto& wood=tree.mesh[Tree::Wood];
    auto x=delta.cross(up).normalized(), y=delta.normalized().cross(x);
    for(int ring=0;ring<2;ring++) {
        for(int i=0;i<sides;i++) {
            float a=tau*i/sides;
            Point n=x*std::cos(a)+y*std::sin(a);
            Path path;
            for(int j=0;j<6;j++) {
                float w=radius*(ring?.75f:1)*ramp((ages[j]-birth)/18)*(.3f+.7f*ages[j]/120);
                path[j]=(ring?end:start)[j]+n*w;
            }
            wood.add(path,bark*(.7f+.22f*n.z-.15f*n.x-.16f*n.y));
        }
        if(ring)wood.join(sides);
    }
    tree.nodes.push_back({end,parent,birth});
    return int(tree.nodes.size())-1;
}

inline void pair(Mesh& leaves,const Path& at,float angle,float birth) {
    for(int side=0;side<2;side++) {
        auto d=radial(angle+side*tau*.5f), cross=up.cross(d);
        int first=leaves.size();
        Path hub;
        for(int j=0;j<6;j++)hub[j]=at[j]+(d+up*.28f)*(.035f*ramp((ages[j]-birth)/24));
        for(int i=0;i<4;i++) {
            Path path;
            for(int j=0;j<6;j++)path[j]=(i<2?at:hub)[j]+cross*((i%2?1:-1)*.0014f*ramp((ages[j]-birth)/24));
            leaves.add(path,{.62f,.76f,.54f});
        }
        leaves.quad(first,first+1,first+3,first+2);
        leaves.add(hub,{.45f,.62f,.4f});
        for(int k=-7;k<=7;k++) {
            float a=k*.282f,len=.09f*(.65f-.008f*k*k)*(k%2?.39f:1);
            Path p;
            for(int j=0;j<6;j++) {
                float f=ramp((ages[j]-birth)/32);
                p[j]=hub[j]+(d*std::cos(a)+cross*(std::sin(a)*(.25f+.75f*f))+up*(.4f-f*.55f))*(len*f);
            }
            leaves.add(p,{.85f,.92f,.7f});
            if(k>-7)leaves.faces.push_back({first+4,first+11+k,first+12+k});
        }
    }
}

struct Shoot { Path root; float angle,birth,slope; };
inline void cards(Mesh& mesh,const std::vector<Shoot>& shoots,const Recipe& r) {
    const int count=int(shoots.size()),keep=(count*r.density+50)/100;
    std::vector<unsigned char> selected(count,keep==count);
    if(keep<count) {
        // Reserve the outermost card corners, then fill the widest gaps.
        std::vector<Point> centres,halfWidths;
        std::vector<float> distances(count,1e6f);
        std::vector<int> order;
        for(auto& s:shoots) {
            auto d=radial(s.angle);
            centres.push_back(s.root[5]+(d*.78f+up*s.slope).normalized()*.225f);
            halfWidths.push_back(up.cross(d)*.225f);
        }
        for(int k=0;k<24;k++)for(int slope=-2;slope<=2;slope++) {
            auto axis=radial(tau*k/24)+up*float(slope);
            int best=0;
            float extent=-1e6f;
            for(int i=0;i<count;i++) {
                auto& s=shoots[i];
                auto tip=centres[i]*2-s.root[5];
                auto width=std::abs(halfWidths[i].dot(axis));
                float span=std::max(s.root[5].dot(axis),tip.dot(axis))+width;
                if(span>extent){best=i;extent=span;}
            }
            if(!selected[best] && int(order.size())<keep){selected[best]=1;order.push_back(best);}
        }
        for(int i=0;i<keep;i++) {
            int best=0;
            for(int j=0;j<count;j++) {
                auto dif=centres[order[i]]-centres[j];
                distances[j]=selected[j]?-1:std::min(distances[j],dif.dot(dif));
                if(distances[j]>distances[best])best=j;
            }
            if(int(order.size())==i+1 && i+1<keep){selected[best]=1;order.push_back(best);}
        }
    }
    for(int i=0;i<count;i++)if(selected[i]) {
        const auto& s=shoots[i];
        Point dir=radial(s.angle),axis=(dir*.78f+up*s.slope).normalized(),span=up.cross(dir);
        int start=mesh.size();
        for(int k=0;k<4;k++) {
            float u=k==1||k==2?1:0,v=k<2?0:1;
            if(r.trim) {
                if(!v)u=k==0?30.f/256:226.f/256;
                else v=236.f/256;
            }
            Path p;
            for(int j=0;j<6;j++) {
                float f=ramp((ages[j]-s.birth)/25);
                p[j]=s.root[j]+(axis*v+span*((u-.5f)*f))*(.45f*f);
            }
            float b=.91f+.09f*std::sin(s.angle*11);
            mesh.add(p,{b,b,.92f*b},u,1-v);
        }
        mesh.quad(start,start+1,start+2,start+3);
    }
}
} // namespace detail

inline bool generate(Tree& tree,const Recipe& r) {
    if(!r.valid())return false;
    tree.nodes.clear();tree.forks=tree.twigs=0;
    tree.nodes.reserve(600);
    constexpr int capacity[]={3500,560,1760,1760};
    for(int i=0;i<4;i++) {
        auto& m=tree.mesh[i];
        m.vertices.clear();m.faces.clear();
        m.vertices.reserve(capacity[i]);m.faces.reserve(capacity[i]*2);
    }
    detail::trunk(tree,r);
    auto& wood=tree.mesh[Tree::Wood];
    auto& pairs=tree.mesh[Tree::Pairs];
    for(int i=0;i<3;i++)detail::pair(pairs,tree.nodes[3].end,i*2.4f,-24+i*4);
    std::vector<detail::Shoot> tips,fill;
    tips.reserve(440);fill.reserve(440);
    struct Bough {int socket;float angle,reach,rise;};
    constexpr Bough limbs[]={{6,3.32f,2.12f,.76f},{6,-.36f,1.65f,1.08f},{10,1.72f,1.54f,.68f},
        {12,-1.85f,1.51f,.57f},{12,2.7f,1.80f,.67f},{13,.5f,1.77f,.52f},{13,-.71f,1.45f,.64f},
        {14,2.01f,1.23f,.57f},{14,3.63f,1.45f,.51f},{15,-.63f,.87f,.32f},{16,1.2f,.61f,.14f}};
    for(int i=0;i<11;i++) {
        auto b=limbs[i];
        uint32_t base=mix((uint32_t(r.seed)<<16)|unsigned(i));
        Random form{base};
        float angle=b.angle+(r.seed==42?0:form.between(-.42f,.42f));
        float asym=r.seed==42?0:form.between(-.15f,.09f);
        float reach=b.reach*r.spread*.01f*(1+asym*r.asymmetry*.01f);
        int stem=b.socket;
        for(int j=0;j<4;j++) {
            Random segment{mix(base+100+j)};
            float heading=angle+segment.between(-.23f,.23f);
            constexpr float rise[]={.52f,.36f,.24f,-.12f};
            float birth=i*4+2+j*5;
            float lift=b.rise*rise[j]+std::sin(r.elevation*tau/360)*reach*.25f;
            auto delta=radial(heading)*(reach*.25f)+up*lift;
            // Keep both views within the same local envelope, independent of heading.
            auto p=tree.nodes[stem].end.back()+delta;
            float length=std::sqrt(p.x*p.x+p.y*p.y);
            if(length>2.52f){p.x*=2.52f/length;p.y*=2.52f/length;}
            p.z=std::clamp(p.z,.8f,4.02f);
            stem=detail::limb(tree,stem,p-tree.nodes[stem].end.back(),birth,.076f-.016f*j,4);
            if(!j)detail::pair(pairs,tree.nodes[stem].end,heading,birth);
            for(int side=0;side<2;side++) {
                uint32_t key=mix(base+200+2*j+side);
                Random fork{key};
                if(r.seed!=42 && j>0 && key%9==0)continue;
                float d=heading+(side?1:-1)*fork.between(.57f,1.35f);
                float span=fork.between(.24f,.49f),height=fork.between(.06f,.28f);
                int parent=detail::limb(tree,stem,radial(d)*span+up*height,birth+4,.021f,3);
                ++tree.forks;
                int n=r.twigs?r.twigs:(r.seed==42?5:3+int(mix(key)%3));
                for(int k=0;k<n;k++) {
                    Random twig{mix(key+20+k)};
                    float dir=d+(k-2)*.71f, t=birth+9+k*2;
                    float distance=twig.between(.18f,.39f),dz=twig.between(-.13f,.24f);
                    auto step=radial(dir)*distance+up*dz;
                    auto root=tree.nodes[parent].end;
                    Path end=root;
                    for(int part=0;part<4;part++) {
                        for(int a=0;a<6;a++)end[a]=end[a]+step*(.25f*ramp((ages[a]-t-2*part)/14));
                        if(part==0||part==3)(part?tips:fill).push_back({end,dir+part*.85f-.9f,t+part*2,(part+k)%2?.67f:-.56f});
                    }
                    tree.nodes.push_back({end,parent,t});
                    ++tree.twigs;
                    int first=wood.size();
                    for(int sign:{-1,1}) {
                        Path path;
                        for(int a=0;a<6;a++)path[a]=root[a]+up*(sign*.025f*distance*ramp((ages[a]-t)/14));
                        wood.add(path,{.39f,.25f,.16f});
                    }
                    wood.add(end,{.54f,.32f,.18f});
                    wood.faces.push_back({first,first+1,first+2});
                }
            }
        }
    }
    detail::cards(tree.mesh[Tree::Tips],tips,r);
    detail::cards(tree.mesh[Tree::Fill],fill,r);
    return true;
}
inline Point blend(const Vertex& v,const float* weights) {
    Point p=v.pose[5]+v.wind*weights[5];
    for(int i=0;i<5;i++)if(weights[i]!=0)p=p+(v.pose[i]-v.pose[5])*weights[i];
    return p;
}
} // namespace maple
