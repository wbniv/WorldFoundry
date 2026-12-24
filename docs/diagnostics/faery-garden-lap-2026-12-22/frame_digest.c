// Read the full capture framebuffer before X11 can crop or scale the image.
#define GL_GLEXT_PROTOTYPES
#define _GNU_SOURCE
#include <GL/glx.h>
#include <dlfcn.h>
#include <openssl/sha.h>
#include <stdio.h>
#include <stdlib.h>

#ifdef COUNT_LIGHT_PROGRAMS
#include <string.h>
static unsigned simple_draws, simple_indices;
static GLuint simple_shaders[16], simple_programs[16], current;
static unsigned shaders, programs;

void glShaderSource(GLuint id, GLsizei count, const GLchar *const *source, const GLint *length) {
    PFNGLSHADERSOURCEPROC next = dlsym(RTLD_NEXT, "glShaderSource");
    for (int i = 0; i < count; ++i) {
#ifdef COUNT_INTERPOLATED
        const char key[] = "#define WF_INTERPOLATED 1";
#else
        const char key[] = "#define WF_SKIP_LOCAL 1";
#endif
        size_t size = length && length[i] >= 0 ? (size_t)length[i] : strlen(source[i]);
        if (memmem(source[i], size, key, sizeof(key) - 1)) {
            if (shaders == 16) abort();
            simple_shaders[shaders++] = id;
            break;
        }
    }
    next(id, count, source, length);
}

void glAttachShader(GLuint program, GLuint shader) {
    PFNGLATTACHSHADERPROC next = dlsym(RTLD_NEXT, "glAttachShader");
    for (unsigned i = 0; i < shaders; ++i) {
        if (simple_shaders[i] == shader) {
            if (programs == 16) abort();
            simple_programs[programs++] = program;
            break;
        }
    }
    next(program, shader);
}

void glUseProgram(GLuint program) {
    PFNGLUSEPROGRAMPROC next = dlsym(RTLD_NEXT, "glUseProgram");
    current = 0;
    for (unsigned i = 0; i < programs; ++i)
        if (simple_programs[i] == program) current = program;
    next(program);
}
#endif

static unsigned draws, indices;

void glDrawElements(GLenum mode, GLsizei count, GLenum type, const void *data) {
    void (*draw)(GLenum, GLsizei, GLenum, const void *) = dlsym(RTLD_NEXT, "glDrawElements");
    if (mode == GL_TRIANGLES && count > 0) {
#ifdef COUNT_LIGHT_PROGRAMS
        if (current) { ++simple_draws; simple_indices += count; }
#endif
        ++draws;
        indices += count;
    }
    draw(mode, count, type, data);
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
        static unsigned char rgb[1920 * 1080 * 3];
        unsigned char digest[SHA256_DIGEST_LENGTH];
        glReadPixels(0, 0, 1920, 1080, GL_RGB, GL_UNSIGNED_BYTE, rgb);
        if (glGetError() != GL_NO_ERROR) abort();
        SHA256(rgb, sizeof rgb, digest);
        // Optional diagnostic replay. Key each readback by the original
        // digest so a short replay must reproduce the exact sampled view.
        const char *dir = getenv("WF_CAPTURE_RGB_DIR");
        if (dir && *dir) {
            char hash[SHA256_DIGEST_LENGTH * 2 + 1], path[4096];
            for (int i = 0; i < SHA256_DIGEST_LENGTH; ++i)
                sprintf(hash + 2*i, "%02x", digest[i]);
            int n = snprintf(path, sizeof path, "%s/%s.rgb", dir, hash);
            if (n < 0 || (size_t)n >= sizeof path) abort();
            FILE *file = fopen(path, "wb");
            if (!file || fwrite(rgb, sizeof rgb, 1, file) != 1 || fclose(file)) abort();
        }
        fprintf(stderr, "IMAGE ");
        for (int i = 0; i < SHA256_DIGEST_LENGTH; i++) fprintf(stderr, "%02x", digest[i]);
        fprintf(stderr, " %u %u\n", draws, indices);
#ifdef COUNT_LIGHT_PROGRAMS
        fprintf(stderr, "SKIP %u %u\n", simple_draws, simple_indices);
        simple_draws = simple_indices = 0;
#endif
        draws = indices = 0;
    }
    blit(x0, y0, x1, y1, dx0, dy0, dx1, dy1, mask, filter);
}
