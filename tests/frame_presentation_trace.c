// Observe the real Linux display path without adding test hooks to the engine.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <GL/glx.h>

void glClear(GLbitfield mask)
{
    const GLbitfield scene = GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT;
    if ((mask & scene) == scene)
        fputs("WF_TRACE clear\n", stderr);
    ((typeof(&glClear))dlsym(RTLD_NEXT, "glClear"))(mask);
}

int XPending(Display *display)
{
    fputs("WF_TRACE poll\n", stderr);
    return ((typeof(&XPending))dlsym(RTLD_NEXT, "XPending"))(display);
}

void glXSwapBuffers(Display *display, GLXDrawable drawable)
{
    fputs("WF_TRACE swap\n", stderr);
    ((typeof(&glXSwapBuffers))dlsym(RTLD_NEXT, "glXSwapBuffers"))(display, drawable);
}
