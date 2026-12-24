"""Exercise the bounds test independently of the host GL driver."""

from pathlib import Path
import subprocess


def test_visible_lights(tmp_path):
    root = Path(__file__).resolve().parents[1]
    source = tmp_path / "visibility.cc"
    source.write_text(r"""
#include <gfx/glpipeline/light_visibility.hp>
#include <cassert>
#include <random>
struct Lights {
    float light[4]{}, localTint[4]{}, fixtures[8][4]{}, fixtureTint[8][4]{};
    int fixtureCount=0;
};
int main() {
    const float identity[]{1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1};
    float view[16];
    std::copy_n(identity,16,view);
    float mv[]{-1,0,0,0, 0,0,2,0, 0,1,0,0, 0,0,0,1};
    wf_frustum::Bounds floor{{-10,-10,-10},{10,10,10},true};
    wf_frustum::Bounds box{{-.1f,-.1f,-.1f},{.1f,.1f,.1f},true};
    wf_light::Visibility lights;
    Lights fx;
    assert(lights.reaches(floor,mv));
    fx.light[0]=2.f; fx.light[3]=1.f; fx.localTint[3]=.25f;
    lights.capture(fx,view,identity);
    assert(!lights.reaches(floor,mv)); // visible plane, spill entirely outside
    fx.light[0]=1.5f;
    lights.capture(fx,view,identity);
    assert(lights.reaches(floor,mv)); // tangent at right edge
    assert(!lights.reaches(box,mv));
    mv[12]=.9f;
    assert(lights.reaches(box,mv));
    fx.light[3]=0;
    lights.capture(fx,view,identity);
    assert(!lights.reaches(box,mv));
    fx.fixtureCount=8;
    fx.fixtures[7][3]=1; fx.fixtureTint[7][3]=.25f;
    lights.capture(fx,view,identity);
    assert(!lights.reaches(box,mv));
    assert(lights.reaches({},mv)); // missing bounds
    mv[12]=0;
    assert(lights.reaches(box,mv));
    view[0]=0;
    lights.capture(fx,view,identity);
    assert(lights.reaches(floor,mv)); // invalid camera
    assert(lights.mask(box,mv)==wf_light::AllLights);
    // Keep the original fixture slots when zero-power and offscreen boxes
    // are dropped. Multiple transforms of the same mesh share the union.
    {
        Lights sparse;
        sparse.fixtureCount = 8;
        for (int i : {0,1,4,7}) {
            sparse.fixtures[i][3] = 1;
            sparse.fixtureTint[i][3] = .04f;
            sparse.fixtureTint[i][1] = float(i);
        }
        sparse.fixtures[0][0] = 4;
        sparse.fixtures[1][0] = -.5f;
        sparse.fixtures[7][0] = .5f;
        sparse.fixtureTint[4][3] = 1;
        sparse.light[0] = -.5f;
        sparse.light[3] = 1;
        sparse.localTint[3] = .04f;
        lights.capture(sparse,identity,identity);
        assert(lights.count == 4);
        mv[12] = -.5f;
        const unsigned left = lights.mask(box,mv);
        mv[12] = .5f;
        const unsigned right = lights.mask(box,mv);
        assert(left == (wf_light::Primary | 2 | 16));
        assert(right == (16 | 128));
        assert((left | right) == lights.candidates());
        assert(lights.mask({},mv) == wf_light::AllLights);
        wf_light::FixtureList packed(sparse, left | right);
        assert(packed.count == 3);
        assert(packed.positions[0][0] == -.5f && packed.tints[0][1] == 1);
        assert(packed.positions[1][0] == 0 && packed.tints[1][1] == 4);
        assert(packed.positions[2][0] == .5f && packed.tints[2][1] == 7);
        assert(wf_light::FixtureList(sparse, wf_light::Primary).count == 0);
        assert(wf_light::FixtureList(sparse, wf_light::AllLights).count == 8);
        sparse.fixtures[7][3] = 0;
        lights.capture(sparse,identity,identity);
        assert(lights.mask(box,mv) == 16);
        mv[12] = 0;
    }
    // Put a lamp exactly on a visible point after the shader's eye-to-world
    // calculation, including camera rotation, translation and small scale error.
    std::mt19937 gen(121);
    std::uniform_real_distribution<float> sample(-1,1);
    for (int k=0; k<1000; ++k) {
        float a=3.14f*sample(gen), b=3.14f*sample(gen);
        float c=std::cos(a), s=std::sin(a), u=std::cos(b), v=std::sin(b);
        float camera[]{c*u,s*u,v,0, -s,c,0,0, -c*v,-s*v,u*1.0001f,0,
                       10*sample(gen),10*sample(gen),10*sample(gen),1};
        for (int j=0; j<3; ++j) mv[12+j]=sample(gen);
        for (int j=0; j<3; ++j) {
            fx.fixtures[7][j]=0;
            for (int i=0; i<3; ++i)
                fx.fixtures[7][j]+=camera[4*j+i]*(mv[12+i]-camera[12+i]);
        }
        fx.fixtureTint[7][3]=.0001f;
        lights.capture(fx,camera,identity);
        assert(lights.count==1 && lights.reaches(box,mv));
        assert(lights.mask(box,mv) == 128);
        mv[12]+=3;
        assert(!lights.reaches(box,mv));
    }
}
""")
    exe = tmp_path / "visibility"
    subprocess.run(
        [
            "c++",
            "-std=c++17",
            "-Werror",
            "-Wall",
            "-I",
            root / "wfsource/source",
            source,
            "-o",
            exe,
        ],
        check=True,
    )
    subprocess.run([exe], check=True)
