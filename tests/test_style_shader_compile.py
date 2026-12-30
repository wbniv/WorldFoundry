"""Compile and link every built-in desktop GL style variant on a real driver."""
import ast
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "wfsource/source/gfx/glpipeline/backend_modern.cc"


def _shader(name, source):
    body = source.split(f"static const char* {name} =", 1)[1].split(";\n\n", 1)[0]
    if '#include "../watercolor.inc"' in body:
        shared = (BACKEND.parent.parent / "watercolor.inc").read_text().split('R"WC(')[1].split(')WC"')[0]
        # Expand the adjacent C++ raw string just as the backend does.
        body = body.replace('#include "../watercolor.inc"', json.dumps(shared))
    shared = (BACKEND.parent.parent / "underwater.inc").read_text().split('R"UW(')[1].split(')UW"')[0]
    body = body.replace('#include "../underwater.inc"', json.dumps(shared))
    cel = (BACKEND.parent.parent / "cel.inc").read_text().split('R"CEL(')[1].split(')CEL"')[0]
    body = body.replace('#include "../cel.inc"', json.dumps(cel))
    lamps = (BACKEND.parent.parent / "lamps.inc").read_text().split('R"LAMP(')[1].split(')LAMP"')[0]
    body = body.replace('#include "../lamps.inc"', json.dumps(lamps))
    # Shader literals occupy their own C++ lines; ignore surrounding comments.
    return "".join(ast.literal_eval(m.group(1)) for line in body.splitlines()
                   if (m := re.match(r'^\s*("(?:[^"\\]|\\.)*")', line)))


def variants(style):
    opaque = "#define WF_OPAQUE 1\n"
    textured = opaque + "#define WF_TEX_MODE 1\n"
    ordinary = textured + "#define WF_NO_PALETTE 1\n"
    wash = "#define WF_WATERCOLOR 1\n"
    if not style:
        for batch in ("", "#define WF_BATCH 1\n"):
            for skip in ("", "#define WF_SKIP_LOCAL 1\n"):
                yield "#define WF_SCENE 1\n#define WF_INTERPOLATED 1\n" + batch + skip
    yield from ("", "#define WF_PLANAR 1\n", "#define WF_SCENE 1\n", wash, wash + "#define WF_SCENE 1\n",
            wash + opaque, wash + textured, wash + ordinary, opaque, textured, ordinary,
            ordinary + "#define WF_IMPASTO 1\n", ordinary + "#define WF_SKYI 1\n")
    # Lamps in a place: each surface that takes one, under every kind of lamp and blocker.
    plain = "#define WF_LAMPS 1\n"
    shades = "shadeRing", "shadeRing", "shadeBall", "shadeCapsule"
    shadows = "#define WF_BLOCKERS 4\n#define WF_SHADE " + " * ".join(f"WF_BLOCK({s}, {j})" for j, s in enumerate(shades)) + "\n"
    every = "#define WF_LAMPS 3\n#define WF_LAMP_CONE 1\n#define WF_LAMP_STRIP 1\n" + shadows
    metal = "#define WF_NO_PALETTE 1\n#define WF_METL 1\n" + textured
    for lamp in (plain, plain + "#define WF_LAMP_CONE 1\n", plain + "#define WF_LAMP_STRIP 1\n", plain + shadows, every):
        for surface in ("", opaque, textured, ordinary, ordinary + "#define WF_IMPASTO 1\n", "#define WF_BATCH 1\n" + opaque,
                        metal, metal + "#define WF_METL_LAMPS 3\n", metal + "#define WF_METL_LAMPS 3\n#define WF_METL_BLINN 1\n",
                        metal + "#define WF_METL_LAMPS 3\n#define WF_METL_RELIEF 1\n",
                        metal + "#define WF_METL_LAMPS 3\n#define WF_METL_RELIEF 1\n#define WF_METL_POOL 1\n"):
            yield from (surface + lamp, wash + surface + lamp)
            if "WF_METL_LAMPS" in surface and not style:
                yield surface + lamp + "#define WF_INTERPOLATED 1\n"
    # METL: cut-out pictures, opaque pictures and plain colours, alone and under the washes.
    for kind in ("#define WF_TEX_MODE 1\n", textured, opaque + "#define WF_TEX_MODE 0\n"):
        metal = "#define WF_NO_PALETTE 1\n#define WF_METL 1\n" + kind
        yield from (metal, wash + metal)
        for lamps in (1, 2, 3):
            lit = metal + f"#define WF_METL_LAMPS {lamps}\n"
            for shape in (lit, lit + "#define WF_METL_BLINN 1\n"):
                yield from (shape + "#define WF_INTERPOLATED 1\n", wash + shape)
                yield shape + "#define WF_METL_POOL 1\n#define WF_INTERPOLATED 1\n"
                if "WF_TEX_MODE 0" not in kind:
                    raised = shape + "#define WF_METL_RELIEF 1\n"
                    yield from (raised + "#define WF_INTERPOLATED 1\n", wash + raised)


@pytest.mark.skipif(not os.environ.get("DISPLAY"), reason="requires an X11 GL context")
def test_builtin_style_variants_compile_and_link(tmp_path):
    source = BACKEND.read_text()
    vertex, fragment = _shader("kVS", source), _shader("kFS", source)
    assert "void main()" in vertex and "void main()" in fragment
    assert "u_absorb" in vertex and "u_toon_bands" in fragment and "u_caustic" in fragment
    runner = tmp_path / "compile.cc"
    runner.write_text(r'''
#define GL_GLEXT_PROTOTYPES 1
#include <GL/gl.h>
#include <GL/glx.h>
#include <X11/Xlib.h>
#include <fstream>
#include <iterator>
#include <iostream>
#include <string>
static GLuint compile(GLenum type, const char* path) {
    std::ifstream in(path); std::string src((std::istreambuf_iterator<char>(in)), {});
    const char* p = src.c_str(); GLuint shader = glCreateShader(type);
    glShaderSource(shader, 1, &p, nullptr); glCompileShader(shader);
    GLint ok=0; glGetShaderiv(shader, GL_COMPILE_STATUS, &ok);
    if (!ok) { char log[8192]={}; glGetShaderInfoLog(shader,sizeof log,nullptr,log); std::cerr << log; return 0; }
    return shader;
}
int main(int argc, char** argv) {
    if (argc != 3 && argc != 4) return 2;
    Display* d = XOpenDisplay(nullptr); if (!d) return 3;
    int attrs[] = {GLX_RGBA, GLX_DOUBLEBUFFER, None};
    XVisualInfo* v = glXChooseVisual(d, DefaultScreen(d), attrs); if (!v) return 4;
    XSetWindowAttributes a = {}; a.colormap = XCreateColormap(d, RootWindow(d,v->screen), v->visual, AllocNone);
    Window w = XCreateWindow(d,RootWindow(d,v->screen),0,0,16,16,0,v->depth,InputOutput,v->visual,CWColormap,&a);
    XMapWindow(d,w); XSync(d,False);
    GLXContext c = glXCreateContext(d,v,nullptr,True); if (!c || !glXMakeCurrent(d,w,c)) return 5;
    GLuint vs=compile(GL_VERTEX_SHADER,argv[1]), fs=compile(GL_FRAGMENT_SHADER,argv[2]);
    if (!vs || !fs) return 6;
    GLuint p=glCreateProgram(); glAttachShader(p,vs); glAttachShader(p,fs); glLinkProgram(p);
    GLint ok=0; glGetProgramiv(p,GL_LINK_STATUS,&ok);
    if (!ok) { char log[8192]={}; glGetProgramInfoLog(p,sizeof log,nullptr,log); std::cerr << log; return 7; }
    if (argc == 4) {
        glUseProgram(p);
        const float identity[] = {1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1};
        for (auto name : {"u_mvp", "u_mv", "u_eye_to_world"})
            glUniformMatrix4fv(glGetUniformLocation(p,name),1,GL_FALSE,identity);
        const float positions[] = {-1,-1,-0.5f, 1,-1,-0.5f, 0,1,-0.5f};
        GLuint vao=0,vbo=0; glGenVertexArrays(1,&vao); glBindVertexArray(vao);
        glGenBuffers(1,&vbo); glBindBuffer(GL_ARRAY_BUFFER,vbo);
        glBufferData(GL_ARRAY_BUFFER,sizeof positions,positions,GL_STATIC_DRAW);
        glEnableVertexAttribArray(0); glVertexAttribPointer(0,3,GL_FLOAT,GL_FALSE,0,nullptr);
        glVertexAttrib4f(1,1,1,1,1); glVertexAttrib3f(3,0,0,1); glVertexAttrib1f(4,1);
        glViewport(0,0,16,16); glDisable(GL_DITHER); glDisable(GL_BLEND); glDisable(GL_DEPTH_TEST);
        glUniform1i(glGetUniformLocation(p,"u_use_tex"),0);
        glUniform1i(glGetUniformLocation(p,"u_fog"),1);
        glUniform1f(glGetUniformLocation(p,"u_fog_start"),0); glUniform1f(glGetUniformLocation(p,"u_fog_end"),10);
        glUniform3f(glGetUniformLocation(p,"u_fog_color"),0,0,0);
        glUniform3f(glGetUniformLocation(p,"u_absorb"),2,0.1f,0);
        glDrawArrays(GL_TRIANGLES,0,3); glFinish(); unsigned char rgba[4];
        glReadPixels(8,8,1,1,GL_RGBA,GL_UNSIGNED_BYTE,rgba);
        // Absorption is evaluated at vertices then interpolated: vertices have
        // differing eye distances, so the centre is not exp(-k * 0.5).
        if (!(rgba[0] >= 70 && rgba[0] <= 74 && rgba[1] >= 237 && rgba[1] <= 241 && rgba[2] > 245)) {
            std::cerr << "absorption pixel " << int(rgba[0]) << ',' << int(rgba[1]) << ',' << int(rgba[2]); return 8;
        }
        // Fine evaluates distance at pixel centre (1/16,1/16,-1/2).
        // White through black haze resolves to 255*sqrt(exp(-k*d)).
        auto waterPixel = [&](int flags, int expected) {
            glUniform1i(glGetUniformLocation(p,"u_water_flags"),flags);
            glDrawArrays(GL_TRIANGLES,0,3);
            glReadPixels(8,8,1,1,GL_RGBA,GL_UNSIGNED_BYTE,rgba);
            return int(rgba[0]) >= expected-2 && int(rgba[0]) <= expected+2;
        };
        if (!waterPixel(1,153)) return 16;
        glUniform1f(glGetUniformLocation(p,"u_fog_end"),0.25f);
        if (!waterPixel(5,0) || !waterPixel(3,153)) return 17;
        glUniform3f(glGetUniformLocation(p,"u_absorb"),0,0,0);
        if (!waterPixel(0,0) || !waterPixel(2,255)) return 18;
        // Keep fog suppressed for the isolated web check below.
        glUniform1i(glGetUniformLocation(p,"u_fog"),0);
        glUniform1i(glGetUniformLocation(p,"u_lighting"),1);
        glUniform3f(glGetUniformLocation(p,"u_ambient"),0.4f,0.4f,0.4f);
        // The same eye-space normal faces sky, wall and ground as the view
        // changes. Half strength interpolates, zero restores the original.
        auto checkFill = [&](float y, float z, float strength, int blue) {
            glUniform4f(glGetUniformLocation(p,"u_hemisphere"),0,y,z,strength);
            glDrawArrays(GL_TRIANGLES,0,3);
            glReadPixels(8,8,1,1,GL_RGBA,GL_UNSIGNED_BYTE,rgba);
            if (int(rgba[2]) < blue-1 || int(rgba[2]) > blue+1) {
                std::cerr << "hemisphere blue " << int(rgba[2]) << " expected " << blue;
                return false;
            }
            return true;
        };
        if (!checkFill(0,1,1,116) || !checkFill(1,0,1,92) || !checkFill(0,-1,1,67)
            || !checkFill(0,-1,0.5f,85) || !checkFill(0,-1,0,102)) return 11;
        glUniform1i(glGetUniformLocation(p,"u_lighting"),0);
        if (!checkFill(0,-1,1,255)) return 12;
        glUniform1i(glGetUniformLocation(p,"u_lighting"),1);
        if (!checkFill(0,1,0,102)) return 13;
        // Opposing X directions cancel near the centre. Only normalizing after
        // interpolation recovers a fully illuminated Z there.
        const float normals[] = {1,0,0, -1,0,0, 0,0,1};
        GLuint nbo=0; glGenBuffers(1,&nbo); glBindBuffer(GL_ARRAY_BUFFER,nbo);
        glBufferData(GL_ARRAY_BUFFER,sizeof normals,normals,GL_STATIC_DRAW);
        glEnableVertexAttribArray(3); glVertexAttribPointer(3,3,GL_FLOAT,GL_FALSE,0,nullptr);
        glUniform1i(glGetUniformLocation(p,"u_lighting"),2);
        glUniform3f(glGetUniformLocation(p,"u_ambient"),0,0,0);
        glUniform3f(glGetUniformLocation(p,"u_light_dir[0]"),0,0,1);
        glUniform3f(glGetUniformLocation(p,"u_light_color[0]"),1,1,1);
        if (!checkFill(0,1,0,253)) return 15;
        glDisableVertexAttribArray(3);
        glVertexAttrib3f(3,1,0,1);
        const float scale[] = {2,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1};
        glUniformMatrix4fv(glGetUniformLocation(p,"u_mv"),1,GL_FALSE,scale);
        if (!checkFill(0,1,0,228)) return 16;
        glUniformMatrix4fv(glGetUniformLocation(p,"u_mv"),1,GL_FALSE,identity);
        glVertexAttrib3f(3,0,0,1);
        glUniform3f(glGetUniformLocation(p,"u_light_color[0]"),0,0,0);
        glUniform3f(glGetUniformLocation(p,"u_ambient"),0.4f,0.4f,0.4f);
        glUniform1i(glGetUniformLocation(p,"u_lighting"),1);
        GLint wash = glGetUniformLocation(p,"u_watercolor");
        if (wash >= 0) {
            glUniform4f(wash, 1, .7f, .6f, .45f);
            glDrawArrays(GL_TRIANGLES,0,3);
            glReadPixels(8,8,1,1,GL_RGBA,GL_UNSIGNED_BYTE,rgba);
            if (rgba[0] <= 110 || rgba[3] != 255) return 14;
            glUniform4f(wash, 0, .7f, .6f, .45f);
            if (!checkFill(0,1,0,102)) return 15;
        }
        // A plain receiver keeps continuous ambient under a cel-enabled view.
        glUniform1i(glGetUniformLocation(p,"u_toon_bands"),3);
        if (!checkFill(0,1,0,102)) return 19;
        glUniform1i(glGetUniformLocation(p,"u_lighting"),2);
        glUniform3f(glGetUniformLocation(p,"u_ambient"),.1f,.1f,.1f);
        glUniform3f(glGetUniformLocation(p,"u_light_color[0]"),.8f,.8f,.8f);
        auto cel = [&](float cosine, int bands, int expected) {
            glUniform1i(glGetUniformLocation(p,"u_toon_bands"),bands);
            glUniform3f(glGetUniformLocation(p,"u_light_dir[0]"),0,0,cosine);
            return checkFill(0,1,0,expected);
        };
        if (!cel(.20f,3,26) || !cel(.30f,3,128) || !cel(.70f,3,128) ||
            !cel(.8f,3,230) || !cel(.2f,1,230) || !cel(.2f,0,66) ||
            !cel(.2f,16,66) || !cel(.5f,2,128)) return 20;
        // At 0.1 incidence a 0.2 web crosses the first three-tone threshold.
        glUniform1i(glGetUniformLocation(p,"u_fog"),1);
        glUniform3f(glGetUniformLocation(p,"u_caustic"),.2f,0,0);
        if (!cel(.1f,-3,128) || !cel(.1f,3,77)) return 21;
        glUniform3f(glGetUniformLocation(p,"u_caustic"),0,0,0);
        glUniform1i(glGetUniformLocation(p,"u_fog"),0);
        glUniform1i(glGetUniformLocation(p,"u_lighting"),1);
        glUniform3f(glGetUniformLocation(p,"u_ambient"),.4f,.4f,.4f);
        glUniform3f(glGetUniformLocation(p,"u_light_color[0]"),0,0,0);
        glUniform1i(glGetUniformLocation(p,"u_toon_bands"),0);
        glUniform1i(glGetUniformLocation(p,"u_fog"),1);
        glUniform3f(glGetUniformLocation(p,"u_caustic"),0.6f,1.0f,0);
        glDrawArrays(GL_TRIANGLES,0,3); glFinish(); glReadPixels(8,8,1,1,GL_RGBA,GL_UNSIGNED_BYTE,rgba);
        if (rgba[0] < 130) { std::cerr << "caustic pixel " << int(rgba[0]); return 10; }
    }
    return 0;
}
''')
    binary = tmp_path / "compile"
    subprocess.run(["c++", "-std=c++17", str(runner), "-lGL", "-lX11", "-o", str(binary)], check=True, timeout=30)
    for style in (False, True):
        for defines in variants(style):
            prefix = "#version 330 core\n" + ("#define WF_STYLE 1\n" if style else "")
            vs, fs = tmp_path / "shader.vert", tmp_path / "shader.frag"
            vs.write_text(prefix + defines + vertex)
            fs.write_text(prefix + defines + fragment)
            cmd = [str(binary), str(vs), str(fs)]
            if style and defines in ("", "#define WF_WATERCOLOR 1\n"):
                cmd.append("pixels")
            subprocess.run(cmd, check=True, timeout=30)


@pytest.mark.skipif(not os.environ.get("DISPLAY"), reason="requires an X11 EGL display")
def test_builtin_style_variants_compile_and_link_gles3(tmp_path):
    source = BACKEND.read_text()
    vertex, fragment = _shader("kVS", source), _shader("kFS", source)
    assert "u_absorb" in vertex and "u_toon_bands" in fragment and "u_caustic" in fragment
    runner = tmp_path / "compile-es.cc"
    runner.write_text(r'''
#include <EGL/egl.h>
#include <GLES3/gl3.h>
#include <fstream>
#include <iterator>
#include <iostream>
#include <string>
static GLuint compile(GLenum type, const char* path) {
    std::ifstream in(path); std::string src((std::istreambuf_iterator<char>(in)), {});
    const char* p=src.c_str(); GLuint shader=glCreateShader(type);
    glShaderSource(shader,1,&p,nullptr); glCompileShader(shader);
    GLint ok=0; glGetShaderiv(shader,GL_COMPILE_STATUS,&ok);
    if(!ok) { char log[8192]={}; glGetShaderInfoLog(shader,sizeof log,nullptr,log); std::cerr << log; return 0; }
    return shader;
}
int main(int argc, char** argv) {
    if(argc!=3) return 2;
    EGLDisplay d=eglGetDisplay(EGL_DEFAULT_DISPLAY); EGLint major,minor;
    if(d==EGL_NO_DISPLAY || !eglInitialize(d,&major,&minor) || !eglBindAPI(EGL_OPENGL_ES_API)) return 3;
    EGLint attrs[]={EGL_SURFACE_TYPE,EGL_PBUFFER_BIT,EGL_RENDERABLE_TYPE,0x40,EGL_RED_SIZE,8,EGL_GREEN_SIZE,8,EGL_BLUE_SIZE,8,EGL_NONE};
    EGLConfig cfg; EGLint count=0; if(!eglChooseConfig(d,attrs,&cfg,1,&count) || count<1) return 4;
    EGLint ca[]={EGL_CONTEXT_CLIENT_VERSION,3,EGL_NONE}; EGLContext c=eglCreateContext(d,cfg,EGL_NO_CONTEXT,ca);
    EGLint pa[]={EGL_WIDTH,16,EGL_HEIGHT,16,EGL_NONE}; EGLSurface s=eglCreatePbufferSurface(d,cfg,pa);
    if(c==EGL_NO_CONTEXT || s==EGL_NO_SURFACE || !eglMakeCurrent(d,s,s,c)) return 5;
    GLuint vs=compile(GL_VERTEX_SHADER,argv[1]), fs=compile(GL_FRAGMENT_SHADER,argv[2]); if(!vs || !fs) return 6;
    GLuint p=glCreateProgram(); glAttachShader(p,vs); glAttachShader(p,fs); glLinkProgram(p);
    GLint ok=0; glGetProgramiv(p,GL_LINK_STATUS,&ok);
    if(!ok) { char log[8192]={}; glGetProgramInfoLog(p,sizeof log,nullptr,log); std::cerr << log; return 7; }
    return 0;
}
''')
    binary = tmp_path / "compile-es"
    subprocess.run(["c++", "-std=c++17", str(runner), "-lEGL", "-lGLESv2", "-o", str(binary)], check=True, timeout=30)
    for style in (False, True):
        for defines in variants(style):
            prefix = "#version 300 es\nprecision highp float;\nprecision highp int;\n" + ("#define WF_STYLE 1\n" if style else "")
            vs, fs = tmp_path / "shader.vert", tmp_path / "shader.frag"
            vs.write_text(prefix + defines + vertex)
            fs.write_text(prefix + defines + fragment)
            subprocess.run([str(binary), str(vs), str(fs)], check=True, timeout=30)
