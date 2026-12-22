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
}
const GLubyte* glGetStringi(GLenum, GLuint) {
    return reinterpret_cast<const GLubyte*>("GL_EXT_disjoint_timer_query");
}
void glGenQueries(GLsizei n, GLuint* id) { assert(n == 1); *id = ++nextId; }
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
}
