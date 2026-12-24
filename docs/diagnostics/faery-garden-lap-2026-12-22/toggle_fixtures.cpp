// Desktop-only test. Link with --wrap=glBlitFramebuffer and the normal game objects.
// Set the real live property between consecutive frames of the GL image replay.
#include "runtime_properties.hpp"
#include <GL/gl.h>
#include <cstdio>
#include <cstdlib>

extern "C" void __real_glBlitFramebuffer(GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLint,
                                          GLbitfield, GLenum);

extern "C" void __wrap_glBlitFramebuffer(GLint x0, GLint y0, GLint x1, GLint y1,
                                          GLint a, GLint b, GLint c, GLint d,
                                          GLbitfield mask, GLenum filter) {
    GLint src, dst;
    glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &src);
    glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING, &dst);
    __real_glBlitFramebuffer(x0, y0, x1, y1, a, b, c, d, mask, filter);
    if (!src || dst || x0 || y0 || x1 != 1920 || y1 != 1080 || !(mask & GL_COLOR_BUFFER_BIT))
        return;
    auto* registry = wfprops::activeRegistry();
    auto* settings = registry ? registry->schema("FaerySettings") : nullptr;
    if (!settings) std::abort();
    for (const auto& field : settings->fields) {
        if (field.key != "Filter lights per draw") continue;
        const auto* current = settings->get(field.id);
        std::string error;
        if (current && registry->set(settings->actor, field.id, *current == "1" ? "0" : "1", error))
            return;
        std::fprintf(stderr, "Fixture toggle failed: %s\n", error.c_str());
        std::abort();
    }
    std::abort();
}
