// Desktop-only measurement. Count samples that pass depth for lit scene draws.
// Query results serialize the driver. Never use these runs for timing.
#define _GNU_SOURCE
#define GL_GLEXT_PROTOTYPES
#include <GL/gl.h>
#include <assert.h>
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
static GLint previous[4], clip[4];
static int clipped;
static GLuint query;
static unsigned calls;
static void uniform(GLuint p, const char *name, int length) {
  float values[16] = {0};
  glGetUniformfv(p, glGetUniformLocation(p, name), values);
  for (int i = 0; i < length; ++i)
    fprintf(stderr, " %.9g", values[i]);
}
static int begin(void) {
  GLint p;
  glGetIntegerv(GL_CURRENT_PROGRAM, &p);
  if (!p || glGetUniformLocation(p, "u_effect") < 0)
    return -2;
#ifdef BEECH_COUNT_ONLY
  // Short visual tests only need the draw count. No query or readback.
  return 0;
#endif
  ++calls;
  if (calls == 1 && getenv("BEECH_RECT")) {
    assert(sscanf(getenv("BEECH_RECT"), "%d,%d,%d,%d", clip, clip + 1, clip + 2,
                  clip + 3) == 4);
    clipped = 1;
  }
  if (clipped) {
    assert(!glIsEnabled(GL_SCISSOR_TEST));
    glGetIntegerv(GL_SCISSOR_BOX, previous);
    glEnable(GL_SCISSOR_TEST);
    glScissor(clip[0], clip[1], clip[2], clip[3]);
  }
  if (glGetUniformLocation(p, "u_local") < 0)
    return 0;
  if (calls % 482 == 1) {
    fprintf(stderr, "LAMPS");
    uniform(p, "u_view", 16);
    uniform(p, "u_local", 4);
    uniform(p, "u_localTint", 4);
    uniform(p, "u_fixtures[0]", 4);
    uniform(p, "u_fixtureTint[0]", 4);
    uniform(p, "u_count", 1);
    uniform(p, "u_mv", 16);
    uniform(p, "u_mvp", 16);
    fprintf(stderr, "\n");
  }
  if (calls < 85 * 482)
    return -1;
  if (!query)
    glGenQueries(1, &query);
  glBeginQuery(GL_SAMPLES_PASSED, query);
  return 1;
}
static void finish(int lit, GLsizei n) {
  if (clipped && lit >= -1) {
    glDisable(GL_SCISSOR_TEST);
    glScissor(previous[0], previous[1], previous[2], previous[3]);
  }
  if (lit < 0)
    return;
  GLuint samples = 0;
  if (lit) {
    glEndQuery(GL_SAMPLES_PASSED);
    glGetQueryObjectuiv(query, GL_QUERY_RESULT, &samples);
  }
  fprintf(stderr, "P %d %d %u\n", n, lit, samples);
}
void glDrawElements(GLenum m, GLsizei n, GLenum t, const void *a) {
  static void (*real)(GLenum, GLsizei, GLenum, const void *);
  if (!real)
    real = dlsym(RTLD_NEXT, "glDrawElements");
  int lit = begin();
  real(m, n, t, a);
  finish(lit, n);
}
void glDrawArrays(GLenum m, GLint start, GLsizei n) {
  static void (*real)(GLenum, GLint, GLsizei);
  if (!real)
    real = dlsym(RTLD_NEXT, "glDrawArrays");
  int lit = begin();
  real(m, start, n);
  finish(lit, n);
}
