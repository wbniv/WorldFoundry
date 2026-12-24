// Desktop GL only. Count samples passing depth, stencil and shader discard.
// This deliberately waits on each draw. Never use this run for timing.
#define GL_GLEXT_PROTOTYPES
#define _GNU_SOURCE
#include <GL/glx.h>
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>

enum Bucket { Simple, LocalStatic, LocalStream, Buckets };
static GLuint query;
static GLint fixtures;
static unsigned static_draws[9], static_samples[9], stream_samples[9], uploads;

void glUniform1i(GLint loc, GLint value) {
    PFNGLUNIFORM1IPROC next = dlsym(RTLD_NEXT, "glUniform1i");
    if (loc >= 0) {
        GLint program;
        glGetIntegerv(GL_CURRENT_PROGRAM, &program);
        if (program && glGetUniformLocation(program, "u_count") == loc) ++uploads;
    }
    next(loc, value);
}
static unsigned draws[Buckets], samples[Buckets], blended[Buckets];

static int start_draw(GLenum mode, int indexed) {
    if (mode != GL_TRIANGLES) return -1;
    GLint program, viewport[4];
    glGetIntegerv(GL_CURRENT_PROGRAM, &program);
    glGetIntegerv(GL_VIEWPORT, viewport);
    if (!program || viewport[2] != 800 || viewport[3] != 450 ||
        glGetUniformLocation(program, "u_effect") < 0) return -1;
    int local = glGetUniformLocation(program, "u_fixtureMin") >= 0;
    if (local) {
        GLint loc = glGetUniformLocation(program, "u_count");
        if (loc < 0) abort();
        glGetUniformiv(program, loc, &fixtures);
        if (fixtures < 0 || fixtures > 8) abort();
    }
    if (!query) glGenQueries(1, &query);
    glBeginQuery(GL_SAMPLES_PASSED, query);
    return local ? (indexed ? LocalStatic : LocalStream) : Simple;
}

#ifdef TRACE_RECEIVERS
// Read local coordinates from the indexed draw.
// Match them against exported mesh vertices offline, without changing materials.
static void receiver(GLsizei n, GLenum type, const void *data, GLuint passed) {
    GLint buffer, stride, attr, old;
    void *base;
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &buffer);
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_STRIDE, &stride);
    glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_TYPE, &attr);
    glGetVertexAttribPointerv(0, GL_VERTEX_ATTRIB_ARRAY_POINTER, &base);
    glGetIntegerv(GL_ARRAY_BUFFER_BINDING, &old);
    if (!buffer || attr != GL_FLOAT || (type != GL_UNSIGNED_INT && type != GL_UNSIGNED_SHORT))
        abort();
    glBindBuffer(GL_ARRAY_BUFFER, buffer);
    fprintf(stderr, "RECEIVER %d %u %d", fixtures, passed, n);
    for (int k = 0; k < 12; ++k) {
        size_t i = (size_t)k * n / 12;
        GLuint index = 0;
        GLfloat xyz[3];
        size_t size = type == GL_UNSIGNED_INT ? 4 : 2;
        glGetBufferSubData(GL_ELEMENT_ARRAY_BUFFER, (GLintptr)data + i * size, size, &index);
        glGetBufferSubData(GL_ARRAY_BUFFER, (GLintptr)base + stride * index, sizeof xyz, xyz);
        fprintf(stderr, " %.9g %.9g %.9g", xyz[0], xyz[1], xyz[2]);
    }
    fprintf(stderr, "\n");
    glBindBuffer(GL_ARRAY_BUFFER, old);
    if (glGetError() != GL_NO_ERROR) abort();
}
#endif

static GLuint end_draw(int bucket) {
    if (bucket < 0) return 0;
    GLuint count;
    glEndQuery(GL_SAMPLES_PASSED);
    glGetQueryObjectuiv(query, GL_QUERY_RESULT, &count);
    if (glGetError() != GL_NO_ERROR) abort();
    if (bucket == LocalStatic) {
        ++static_draws[fixtures];
        static_samples[fixtures] += count;
    }
    if (bucket == LocalStream) stream_samples[fixtures] += count;
    ++draws[bucket];
    samples[bucket] += count;
    if (glIsEnabled(GL_BLEND)) blended[bucket] += count;
    return count;
}

void glDrawElements(GLenum mode, GLsizei count, GLenum type, const void *data) {
    void (*draw)(GLenum, GLsizei, GLenum, const void *) = dlsym(RTLD_NEXT, "glDrawElements");
    int bucket = start_draw(mode, 1);
    draw(mode, count, type, data);
    GLuint passed = end_draw(bucket);
#ifdef TRACE_RECEIVERS
#ifndef MIN_FIXTURES
#define MIN_FIXTURES 4
#endif
    if (bucket == LocalStatic && fixtures >= MIN_FIXTURES && passed)
        receiver(count, type, data, passed);
#else
    (void)passed;
#endif
}

void glDrawArrays(GLenum mode, GLint first, GLsizei count) {
    void (*draw)(GLenum, GLint, GLsizei) = dlsym(RTLD_NEXT, "glDrawArrays");
    int bucket = start_draw(mode, 0);
    draw(mode, first, count);
    end_draw(bucket);
}

void glBlitFramebuffer(GLint x0, GLint y0, GLint x1, GLint y1,
                       GLint dx0, GLint dy0, GLint dx1, GLint dy1,
                       GLbitfield mask, GLenum filter) {
    PFNGLBLITFRAMEBUFFERPROC blit = dlsym(RTLD_NEXT, "glBlitFramebuffer");
    GLint source, destination;
    glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &source);
    glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING, &destination);
    if (source && !destination && x0 == 0 && y0 == 0 && x1 == 1920 && y1 == 1080
        && (mask & GL_COLOR_BUFFER_BIT)) {
        fprintf(stderr, "FIXTURES %u", uploads);
        uploads = 0;
        for (int i = 0; i <= 8; ++i) {
            fprintf(stderr, " %u %u %u", static_draws[i], static_samples[i], stream_samples[i]);
            static_draws[i] = static_samples[i] = stream_samples[i] = 0;
        }
        fprintf(stderr, "\nCOVERAGE");
        for (int i = 0; i < Buckets; ++i) {
            fprintf(stderr, " %u %u %u", draws[i], samples[i], blended[i]);
            draws[i] = samples[i] = blended[i] = 0;
        }
        fprintf(stderr, "\n");
    }
    blit(x0, y0, x1, y1, dx0, dy0, dx1, dy1, mask, filter);
}
