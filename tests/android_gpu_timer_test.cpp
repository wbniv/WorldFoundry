// Exercise the Android query ring on Linux without a GL context.
#include <EGL/egl.h>
#include <GLES3/gl3.h>
#include <GLES2/gl2ext.h>
#include <cassert>
#include <cstring>

static bool supported, ready, invalid, active;
static GLuint nextId, reads;

void glGetIntegerv(GLenum key, GLint* value) {
    assert(key == GL_NUM_EXTENSIONS || key == GL_GPU_DISJOINT_EXT);
    *value = key == GL_NUM_EXTENSIONS ? supported : invalid;
    if (key == GL_GPU_DISJOINT_EXT) invalid = false;
}
const GLubyte* glGetStringi(GLenum, GLuint) {
    return reinterpret_cast<const GLubyte*>("GL_EXT_disjoint_timer_query");
}
void glGenQueries(GLsizei n, GLuint* id) { while (n--) *id++ = ++nextId; }
void glBeginQuery(GLenum, GLuint) { assert(!active); active = true; }
void glEndQuery(GLenum) { assert(active); active = false; }
void glGetQueryObjectuiv(GLuint, GLenum key, GLuint* value) {
    assert(key == GL_QUERY_RESULT_AVAILABLE);
    *value = ready;
}
static void getBits(GLenum, GLenum, GLint* value) { *value = 64; }
static void getResult(GLuint, GLenum, GLuint64* value) {
    assert(ready);
    ++reads;
    *value = 100;
}
__eglMustCastToProperFunctionPointerType eglGetProcAddress(const char* name) {
    if (!std::strcmp(name, "glGetQueryivEXT"))
        return reinterpret_cast<__eglMustCastToProperFunctionPointerType>(getBits);
    assert(!std::strcmp(name, "glGetQueryObjectui64vEXT"));
    return reinterpret_cast<__eglMustCastToProperFunctionPointerType>(getResult);
}

#include <gfx/gl/android_gpu_timer.hp>
#define __ANDROID__ 1
#include <gfx/glpipeline/lighting_timers.inc>
#undef __ANDROID__

static void frame() { gpuTimer.begin(); gpuTimer.end(); assert(!active); }

int main() {
    frame();
    assert(!gpuTimer.checked);
    wf_profile::enable();
    frame();
    assert(gpuTimer.checked && !nextId && !gpuTimer.issued);
    gpuTimer = AndroidGpuTimer{};
    supported = true;
    for (int i = 0; i < 9; ++i) frame();
    assert(!reads && gpuTimer.issued == 8 && gpuTimer.skipped == 1);
    ready = invalid = true;
    frame();
    assert(!gpuTimer.samples && gpuTimer.disjoint == 1);
    invalid = false;
    frame();
    assert(gpuTimer.samples == 1 && gpuTimer.sum == 100);
    ready = false;
    invalid = true;
    frame();
    invalid = false;
    ready = true;
    frame();
    assert(gpuTimer.samples == 2 && gpuTimer.sum == 200);
    wf_profile::state().last += std::chrono::seconds(5);
    frame();
    assert(!gpuTimer.samples && !gpuTimer.sum && gpuTimer.issued == 1);

    // Match Display::RenderBegin -> Level::RenderScene -> Display::RenderEnd.
    // The GL stubs reject both overlapping begins and unmatched ends.
    gpuTimer = AndroidGpuTimer{};
    wf_profile::state().render = wf_profile::RenderProfiler{};
    wf_profile::enableRender();
    auto& render = wf_profile::state().render;
    LightingTimers lighting;
    reads = 0;
    for (int i = 0; i < 15; ++i) {
        gpuTimer.begin();
        render.start(0);
        assert(render.gpu == (i % 5 == 2));
        assert(active != render.gpu);
        lighting.begin();
        assert(active);
        lighting.blur();
        lighting.composite();
        lighting.finish();
        render.finish(1, 1);
        gpuTimer.end();
        assert(!active);
    }
    assert(gpuTimer.issued == 12 && gpuTimer.samples == 11);
    assert(render.window.gpuFrames == 3 && reads == 11 + 2 * LightingTimers::PassCount);

    // GL clears the flag on read. Each owner must learn of either reset.
    invalid = true;
    frame();
    assert(!invalid && gpuTimer.disjoint == 1);
    assert(lighting.disjoint());
    for (const auto& slot : lighting.slots) assert(!slot.start);
    invalid = true;
    assert(lighting.disjoint() && !invalid);
    frame();
    assert(gpuTimer.disjoint == 2);
}
