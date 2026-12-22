"""Run the shipping bloom pass in a small GLX window, including resize and occlusion."""

import os
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "wfsource/source"
GL = SOURCE / "gfx/glpipeline"


def test_auto_scene_resolution(tmp_path):
    source = tmp_path / "resolution.cc"
    source.write_text(
        r"""
#include <gfx/glpipeline/scene_resolution.hp>
#include <cassert>
int main() {
    auto check = [](const char* device, int w, int h, int divisor, int x, int y) {
        auto s = wf_scene::resolution(w, h, divisor, device);
        assert(s.width == x && s.height == y);
    };
    for (auto device : {"boreal", "sabrina"}) {
        check(device,1920,1080,0,800,450);
        check(device,3840,2160,0,800,450);
        check(device,640,360,0,640,360);
        check(device,1920,1080,1,1920,1080);
        check(device,1920,1080,2,960,540);
        check(device,3840,2160,3,1280,720);
    }
    check("another-tv",1920,1080,0,640,360);
    check("",3840,2160,0,1280,720);
    check(nullptr,1920,1080,0,1920,1080);
}
"""
    )
    exe = tmp_path / "resolution"
    subprocess.run(["c++", "-std=c++17", "-I", SOURCE, source, "-o", exe], check=True)
    subprocess.run([exe], check=True)


@pytest.mark.skipif(not os.environ.get("DISPLAY"), reason="requires X11")
def test_scene_lighting(tmp_path):
    backend = (GL / "backend_modern.cc").read_text()
    helpers = backend[
        backend.index("static GLuint TryCompileShader") : backend.index(
            "static GLuint CompileShader"
        )
    ]
    source = tmp_path / "lighting.cc"
    source.write_text(
        r"""
#define GL_GLEXT_PROTOTYPES
#include <game/runtime_profile.hp>
#include <game/scene_size_profile.hp>
#include <gfx/glpipeline/scene_resolution.hp>
#include <GL/gl.h>
#include <GL/glx.h>
#include <gfx/renderer_backend.hp>
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
static const char* kShaderHeader = "#version 330 core\n";
"""
        + helpers
        + r"""
#include <gfx/glpipeline/lighting_timers.inc>
#include <gfx/glpipeline/scene_lighting.inc>
int main() {
    Display* d=XOpenDisplay(nullptr);
    assert(d);
    int attrs[]={GLX_RGBA,GLX_DOUBLEBUFFER,GLX_RED_SIZE,8,None};
    auto* v=glXChooseVisual(d,DefaultScreen(d),attrs);
    assert(v);
    Window root=RootWindow(d,v->screen);
    XSetWindowAttributes a={};
    a.colormap=XCreateColormap(d,root,v->visual,AllocNone);
    Window w=XCreateWindow(d,root,0,0,160,96,0,v->depth,InputOutput,v->visual,CWColormap,&a);
    XMapWindow(d,w); XSync(d,False);
    auto ctx=glXCreateContext(d,v,nullptr,True);
    assert(ctx && glXMakeCurrent(d,w,ctx));
    SceneLighting post;
    RBLighting fx;
    fx.levels=3; fx.threshold=.15; fx.knee=.5; fx.radius=.75;
    auto red=[](int x){
        unsigned char pixel[4]={};
        glReadPixels(x,48,1,1,GL_RGBA,GL_UNSIGNED_BYTE,pixel);
        return int(pixel[0]);
    };
    auto draw=[&](float gain,bool hidden,int width){
        glViewport(0,0,width,96);
        fx.intensity=gain;
        post.begin(fx);
        assert(post.active && post.w==width);
        glEnable(GL_SCISSOR_TEST);
        glScissor(72,40,16,16);
        float warm[]={1,.3f,.08f,1};
        float black[]={0,0,0,1};
        glClearBufferfv(GL_COLOR,0,warm);
        glClearBufferfv(GL_COLOR,1,warm);
        if(hidden) {
            glClearBufferfv(GL_COLOR,0,black);
            glClearBufferfv(GL_COLOR,1,black);
        }
        glDisable(GL_SCISSOR_TEST);
        post.resolve();
        assert(!post.active && glGetError()==GL_NO_ERROR);
        assert(red(80) >= (hidden ? 0 : 235));
        return red(91);
    };
    assert(draw(0,false,160)==0);
    int halo=draw(1,false,160);
    assert(halo>10 && red(120)<halo);
    assert(draw(1,true,160)==0 && red(80)==0);
    assert(draw(1,false,128)>10);
    fx.divisor=2;
    glViewport(0,0,128,96);
    post.begin(fx);
    assert(post.w==64 && post.h==48);
    post.resolve();
    GLint vp[4]; glGetIntegerv(GL_VIEWPORT,vp);
    assert(vp[2]==128 && vp[3]==96);
    // The compact path reuses the emission texture. Guard the display
    // viewport, its unscaled borders and the independent read binding.
    fx.compactComposite=true;
    glViewport(8,0,128,96);
    glClearColor(0,0,0,1);
    glClear(GL_COLOR_BUFFER_BIT);
    post.begin(fx);
    assert(post.canScale && post.composite);
    float blue[]={0,0,.4f,1};
    glClearBufferfv(GL_COLOR,0,blue);
    float redSource[]={1,0,0,1};
    glClearBufferfv(GL_COLOR,1,redSource);
    post.resolve();
    GLint read,drawTarget;
    glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING,&read);
    glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING,&drawTarget);
    glGetIntegerv(GL_VIEWPORT,vp);
    assert(read==0 && drawTarget==0 && vp[0]==8 && vp[2]==128);
    assert(red(6)==0 && red(8)>120 && red(135)>120 && red(137)==0);
    assert(glGetError()==GL_NO_ERROR);
    // The emission debug view must read its original texture.
    fx.debug=1;
    post.begin(fx);
    assert(!post.canScale);
    glClearBufferfv(GL_COLOR,1,redSource);
    post.resolve();
    assert(red(90)>235 && glGetError()==GL_NO_ERROR);
    post.release();
    assert(!post.composite);
    assert(!post.surface && !post.color && !post.emission);
}
"""
    )
    exe = tmp_path / "study"
    subprocess.run(
        ["c++", "-std=c++17", "-I", SOURCE, source, "-lGL", "-lX11", "-o", exe],
        check=True,
    )
    subprocess.run([exe], check=True, timeout=30, cwd=tmp_path)


@pytest.mark.parametrize("wet", [False, True])
def test_webgl_lighting_restore(wet):
    import re
    import shutil
    from test_style_shader_compile import _shader

    playwright = pytest.importorskip("playwright.sync_api")
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        pytest.skip("Chrome or Chromium required")
    backend = (GL / "backend_modern.cc").read_text()
    header = _shader(
        "kShaderHeader", backend.split("#else\nstatic const char* kShaderHeader", 1)[0]
    )
    programs = [
        [
            header + "#define WF_SCENE 1\n#define WF_WATERCOLOR 1\n" + _shader(stage, backend)
            for stage in ("kVS", "kFS")
        ],
        [
            header + src
            for src in re.findall(
                r'R"\((.*?)\)"', (GL / "scene_lighting.inc").read_text(), re.S
            )
        ],
    ]
    if wet:
        programs[0] = [src.replace("#define WF_SCENE 1", "#define WF_SCENE 1\n#define WF_STYLE 1")
                       for src in programs[0]]
    with playwright.sync_playwright() as runner:
        browser = runner.chromium.launch(
            executable_path=chrome,
            args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
        )
        result = browser.new_page().evaluate(
            """async programs=>{
          const c=document.createElement('canvas');
          c.width=c.height=32;
          const g=c.getContext('webgl2');
          function program([vs,fs]){
            const p=g.createProgram();
            for(const [type,source] of [[g.VERTEX_SHADER,vs],[g.FRAGMENT_SHADER,fs]]){
              const shader=g.createShader(type);
              g.shaderSource(shader,source);
              g.compileShader(shader);
              if(!g.getShaderParameter(shader,g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(shader));
              g.attachShader(p,shader);
            }
            g.linkProgram(p);
            if(!g.getProgramParameter(p,g.LINK_STATUS)) throw Error(g.getProgramInfoLog(p));
            return p;
          }
          function run(){
            const [scene,post]=programs.map(program);
            const f=g.createFramebuffer();
            g.bindFramebuffer(g.FRAMEBUFFER,f);
            const textures=[];
            for(let i=0;i<2;i++){
              const tex=g.createTexture();
              textures.push(tex);
              g.bindTexture(g.TEXTURE_2D,tex);
              g.texStorage2D(g.TEXTURE_2D,1,g.RGBA8,32,32);
              g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);
              g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0+i,g.TEXTURE_2D,tex,0);
            }
            g.drawBuffers([g.COLOR_ATTACHMENT0,g.COLOR_ATTACHMENT1]);
            g.bindTexture(g.TEXTURE_2D,null);
            g.useProgram(scene);
            const loc=n=>g.getUniformLocation(scene,'u_'+n);
            for(const name of ['mvp','mv','view','eye_to_world'])
              g.uniformMatrix4fv(loc(name),false,[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
            const a=g.createBuffer();
            g.bindBuffer(g.ARRAY_BUFFER,a);
            g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),g.STATIC_DRAW);
            g.vertexAttribPointer(0,3,g.FLOAT,false,0,0);
            g.enableVertexAttribArray(0);
            g.vertexAttrib4f(1,.8,.4,.1,1);
            g.vertexAttrib1f(4,1);
            g.enable(g.SCISSOR_TEST);
            g.scissor(12,12,8,8);
            // Identical samples after a disable, including after lost context.
            function sampleWash(strength) {
              g.uniform4f(loc('watercolor'),strength,.7,.6,.45);
              g.drawArrays(g.TRIANGLES,0,3);
              const bytes=new Uint8Array(4);
              g.readPixels(16,16,1,1,g.RGBA,g.UNSIGNED_BYTE,bytes);
              return Array.from(bytes);
            }
            const before=sampleWash(0), painted=sampleWash(1), after=sampleWash(0);
            if(before.join()!==after.join() || painted.join()===before.join() ||
                painted[3]!==before[3]) throw Error('wash, alpha or reset mismatch');
            if(loc('water_flags')!==null){
              // Wet scene pipeline, including after context restoration.
              g.uniform1i(loc('fog'),1);
              g.uniform1f(loc('fog_end'),10);
              g.uniform1i(loc('water_flags'),3);
              g.uniform3f(loc('absorb'),10,0,0);
              const wet=sampleWash(0);
              if(wet[0]>=before[0] || wet[1]!==before[1] || wet[3]!==before[3])
                throw Error('water transmission or alpha mismatch');
              g.uniform3f(loc('absorb'),0,0,0);
              if(sampleWash(0).join()!==before.join()) throw Error('clear mismatch');
              g.vertexAttrib3f(3,0,0,1);
              g.uniform1i(loc('lighting'),2);
              g.uniform3f(loc('light_dir[0]'),.8,0,.6);
              g.uniform3f(loc('light_color[0]'),1,1,1);
              g.uniform1i(loc('toon_bands'),3);
              const banded=sampleWash(0);
              g.uniform1i(loc('toon_bands'),0);
              const smooth=sampleWash(0);
              if(banded[0]>=smooth[0] || banded[3]!==smooth[3])
                throw Error('cel response or alpha mismatch');
              g.uniform1i(loc('lighting'),0);
            }
            g.uniform4f(loc('effect'),1,0,0,0);
            g.drawArrays(g.TRIANGLES,0,3);
            g.disable(g.SCISSOR_TEST);
            g.bindFramebuffer(g.FRAMEBUFFER,null);
            g.useProgram(post);
            g.bindTexture(g.TEXTURE_2D,textures[1]);
            g.uniform4f(g.getUniformLocation(post,'filterParams'),.1,.05,.75,0);
            g.drawArrays(g.TRIANGLES,0,3);
            function red(x){
              const pixel=new Uint8Array(4);
              g.readPixels(x,16,1,1,g.RGBA,g.UNSIGNED_BYTE,pixel);
              return pixel[0];
            }
            const profile=[red(16),red(20),red(26)];
            if(g.getError()) throw Error("scene or filter pass failed");
            return profile;
          }
          const first=run(), ext=g.getExtension("WEBGL_lose_context");
          await new Promise((resolve,reject)=>{
            const timer=setTimeout(()=>reject(Error("WebGL restore timeout")),30000);
            c.addEventListener("webglcontextlost",e=>{e.preventDefault();setTimeout(()=>ext.restoreContext(),50);});
            c.addEventListener("webglcontextrestored",()=>{clearTimeout(timer);resolve();});
            ext.loseContext();
          });
          return [first,run()];
        }""",
            programs,
        )
        browser.close()
    assert result[0] == result[1]
    core, fringe, gap = result[0]
    assert core > fringe > gap == 0
