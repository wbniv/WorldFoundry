// gl-vram-probe: how much texture memory a device lets the World Foundry engine use.
// Plan: docs/plans/2026-12-04-single-room-levels-use-perm-vram.md, "Maximum VRAM we can request, per device".
//
// It is test-only and lives in the WF Native Tests app (its own package, org.worldfoundry.nativetests), so the
// shipped Clocks and Aquarium apps are never replaced to run it. It prints, in this order:
//
//   gl: vendor/renderer/version, GL_MAX_TEXTURE_SIZE, GL_MAX_RENDERBUFFER_SIZE (an EGL pbuffer context, ES 3)
//   memory: ActivityManager getMemoryClass / getLargeMemoryClass / isLowRamDevice (JNI), the system properties
//           they are derived from, and MemTotal / MemAvailable from /proc/meminfo
//   nocopy: 2048 x 2048 RGBA8 pages kept as the engine keeps them since the CPU copy was freed
//           (docs/plans/2026-12-04-free-texture-cpu-copy.md): no copy, each filled through one reused
//           256 KiB strip; after each, glGetError, PSS and MemAvailable; then deleted again
//   keep:   (2026-12-12, docs/plans/2026-12-12-cast1-largest-perm-page.md) one perm page at a time, each size
//           of the plan (2048 x 4096 up to 8192 x 8192, then 16383 x 8192 within GL_MAX_TEXTURE_SIZE) in the
//           engine's two page formats (GL_RGBA8, and GL_RGB5_A1 for COMPACT_BINARY_ALPHA), filled through a
//           reused strip as PixelMap::Load does, sampled, then held for kHoldSeconds with MemAvailable read each
//           second; skipped once a page would leave MemAvailable under kFloorKb, stopped at the first GL error
//   stack:  32 MiB pages (4096 x 4096 GL_RGB5_A1) kept one after another until a GL error, MemAvailable
//           under kFloorKb, or 16 pages: how much texture memory one process can hold at once
//   page:   2048 x 2048 RGBA8 pages kept one after another, each with a 16 MiB CPU copy as the engine's
//           PixelMap keeps, filled from that copy, sampled, finished; after each, glGetError and PSS
//   timing: (at the end) one 2048 x 2048 page uploaded through 256 KiB strips against one whole upload, into an
//           existing texture (a room change) and into a new one (the restore after a context loss); median of 5
//   single: (after the pages are freed) one square RGBA8 texture per edge, 1024 up to GL_MAX_TEXTURE_SIZE, each created, filled, sampled
//           by a draw, finished, checked with glGetError and deleted again
//
// The page loop stops at the first GL error (GL_OUT_OF_MEMORY is the one it is looking for), when PSS reaches
// 60 % of the memory class, or after 16 pages, and prints `result: pages=N stop=<why> ceiling_mib=N*32`.
// Every line is flushed at once, so a log cut short by the app's death still holds the last page that worked.
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES3/gl3.h>
#include <jni.h>
#include <sys/system_properties.h>

#include <algorithm>
#include <cstdarg>
#include <ctime>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

JavaVM* wf_nt_vm = nullptr;                           // set by android_main (main.cc)
jobject wf_nt_activity = nullptr;                     // the NativeActivity, a global reference

namespace {

constexpr int kPageEdge = 2048;
constexpr int kMaxPages = 16;
constexpr int kNoCopyPages = 4;   // as many as the copy pass kept on cast1 (2026-12-04): enough for the slope
constexpr double kPssShare = 0.60;
constexpr size_t kPageBytes = size_t(kPageEdge) * kPageEdge * 4;
constexpr long kFloorKb = 256 * 1024;   // keep/stack never take MemAvailable below this: the rest of the TV lives there
constexpr int kHoldSeconds = 5;
constexpr int kStackPages = 16;

void line(const char* format, ...) __attribute__((format(printf, 1, 2)));
void line(const char* format, ...)
{
    va_list args;
    va_start(args, format);
    std::vprintf(format, args);
    va_end(args);
    std::fputc('\n', stdout);
    std::fflush(stdout);
}

std::string property(const char* name)
{
    char value[PROP_VALUE_MAX] = {};
    __system_property_get(name, value);
    return value;
}

// A "Key:   1234 kB" field of a /proc file, in kB; -1 when it is missing.
long proc_kb(const char* path, const char* key)
{
    FILE* f = std::fopen(path, "r");
    if (!f) return -1;
    char buffer[256];
    long kb = -1;
    const size_t n = std::strlen(key);
    while (std::fgets(buffer, sizeof buffer, f))
        if (std::strncmp(buffer, key, n) == 0 && buffer[n] == ':') {
            kb = std::strtol(buffer + n + 1, nullptr, 10);
            break;
        }
    std::fclose(f);
    return kb;
}

long pss_kb() { return proc_kb("/proc/self/smaps_rollup", "Pss"); }
long rss_kb() { return proc_kb("/proc/self/smaps_rollup", "Rss"); }
long avail_kb() { return proc_kb("/proc/meminfo", "MemAvailable"); }

const char* gl_error_name(GLenum e)
{
    switch (e) {
        case GL_NO_ERROR: return "GL_NO_ERROR";
        case GL_INVALID_ENUM: return "GL_INVALID_ENUM";
        case GL_INVALID_VALUE: return "GL_INVALID_VALUE";
        case GL_INVALID_OPERATION: return "GL_INVALID_OPERATION";
        case GL_OUT_OF_MEMORY: return "GL_OUT_OF_MEMORY";
        case GL_INVALID_FRAMEBUFFER_OPERATION: return "GL_INVALID_FRAMEBUFFER_OPERATION";
        default: return "GL_?";
    }
}

// Every error queued since the last call; the first one is what counts.
GLenum gl_errors()
{
    GLenum first = GL_NO_ERROR;
    for (GLenum e; (e = glGetError()) != GL_NO_ERROR;)
        if (first == GL_NO_ERROR) first = e;
    return first;
}

struct Memory {
    int memory_class = -1, large_memory_class = -1, low_ram = -1;
};

// ActivityManager's own answers, through JNI on this worker thread.
Memory activity_manager()
{
    Memory m;
    if (!wf_nt_vm || !wf_nt_activity) return m;
    JNIEnv* env = nullptr;
    if (wf_nt_vm->AttachCurrentThread(&env, nullptr) != JNI_OK || !env) return m;
    jclass context = env->GetObjectClass(wf_nt_activity);
    jmethodID service = env->GetMethodID(context, "getSystemService", "(Ljava/lang/String;)Ljava/lang/Object;");
    jstring name = env->NewStringUTF("activity");
    jobject am = service ? env->CallObjectMethod(wf_nt_activity, service, name) : nullptr;
    if (am && !env->ExceptionCheck()) {
        jclass cls = env->GetObjectClass(am);
        jmethodID mc = env->GetMethodID(cls, "getMemoryClass", "()I");
        jmethodID lmc = env->GetMethodID(cls, "getLargeMemoryClass", "()I");
        jmethodID low = env->GetMethodID(cls, "isLowRamDevice", "()Z");
        if (mc) m.memory_class = env->CallIntMethod(am, mc);
        if (lmc) m.large_memory_class = env->CallIntMethod(am, lmc);
        if (low) m.low_ram = env->CallBooleanMethod(am, low) ? 1 : 0;
    }
    if (env->ExceptionCheck()) {
        env->ExceptionDescribe();
        env->ExceptionClear();
    }
    wf_nt_vm->DetachCurrentThread();
    return m;
}

// A program that samples one texture onto a small triangle, so the driver has to make the texture resident.
GLuint sampler_program()
{
    const char* vs = "attribute vec2 p; varying vec2 uv; void main(){ uv = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }";
    const char* fs = "precision mediump float; varying vec2 uv; uniform sampler2D t; void main(){ gl_FragColor = texture2D(t, uv); }";
    auto shader = [](GLenum kind, const char* text) {
        GLuint s = glCreateShader(kind);
        glShaderSource(s, 1, &text, nullptr);
        glCompileShader(s);
        return s;
    };
    GLuint p = glCreateProgram();
    glAttachShader(p, shader(GL_VERTEX_SHADER, vs));
    glAttachShader(p, shader(GL_FRAGMENT_SHADER, fs));
    glBindAttribLocation(p, 0, "p");
    glLinkProgram(p);
    GLint ok = 0;
    glGetProgramiv(p, GL_LINK_STATUS, &ok);
    return ok ? p : 0;
}

void sample(GLuint program, GLuint texture)
{
    static const GLfloat tri[] = {-1.f, -1.f, 1.f, -1.f, 0.f, 1.f};
    glUseProgram(program);
    glBindTexture(GL_TEXTURE_2D, texture);
    glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 0, tri);
    glEnableVertexAttribArray(0);
    glDrawArrays(GL_TRIANGLES, 0, 3);
    glFinish();
}

// One edge x edge RGBA8 texture: storage first, then every row filled from `rows` (a strip of
// strip_rows rows, reused, or the whole CPU copy when strip_rows == edge). `allocation` gets the
// glTexImage2D error; the fill is skipped when that failed.
GLuint texture(int edge, const uint8_t* rows, int strip_rows, GLenum& allocation)
{
    GLuint t = 0;
    glGenTextures(1, &t);
    glBindTexture(GL_TEXTURE_2D, t);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, edge, edge, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
    allocation = gl_errors();
    if (allocation != GL_NO_ERROR) return t;
    for (int y = 0; y < edge; y += strip_rows) {
        const int h = strip_rows < edge - y ? strip_rows : edge - y;
        const uint8_t* src = strip_rows == edge ? rows + size_t(y) * edge * 4 : rows;
        glTexSubImage2D(GL_TEXTURE_2D, 0, 0, y, edge, h, GL_RGBA, GL_UNSIGNED_BYTE, src);
    }
    return t;
}

// One w x h page in `internal` (GL_RGBA8 or GL_RGB5_A1), filled as the engine fills a slot: RGBA8 bytes
// through a reused strip of about 256 KiB, the driver converting to the internal format.
GLuint page_texture(int w, int h, GLenum internal, const uint8_t* strip, int strip_rows, GLenum& allocation)
{
    GLuint t = 0;
    glGenTextures(1, &t);
    glBindTexture(GL_TEXTURE_2D, t);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
    glTexImage2D(GL_TEXTURE_2D, 0, GLint(internal), w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
    allocation = gl_errors();
    if (allocation != GL_NO_ERROR) return t;
    for (int y = 0; y < h; y += strip_rows)
        glTexSubImage2D(GL_TEXTURE_2D, 0, 0, y, w, std::min(strip_rows, h - y), GL_RGBA, GL_UNSIGNED_BYTE, strip);
    return t;
}

const char* format_name(GLenum internal) { return internal == GL_RGB5_A1 ? "RGB5_A1" : "RGBA8"; }
size_t bytes_per_texel(GLenum internal) { return internal == GL_RGB5_A1 ? 2 : 4; }

void sleep_ms(long ms)
{
    timespec t{ms / 1000, (ms % 1000) * 1000000L};
    nanosleep(&t, nullptr);
}

}  // namespace

int wf_nt_gl_vram_probe()
{
    // ---- memory facts first: they set the PSS cap, and they matter even if GL fails
    const Memory am = activity_manager();
    line("memory: getMemoryClass=%d MB getLargeMemoryClass=%d MB isLowRamDevice=%d", am.memory_class,
         am.large_memory_class, am.low_ram);
    line("memory: dalvik.vm.heapgrowthlimit=%s dalvik.vm.heapsize=%s ro.config.low_ram=%s ro.product.model=%s",
         property("dalvik.vm.heapgrowthlimit").c_str(), property("dalvik.vm.heapsize").c_str(),
         property("ro.config.low_ram").c_str(), property("ro.product.model").c_str());
    line("memory: MemTotal=%ld kB MemAvailable=%ld kB", proc_kb("/proc/meminfo", "MemTotal"), avail_kb());

    // ---- an ES 3 context on a pbuffer: no window needed, the activity keeps painting its own
    EGLDisplay display = eglGetDisplay(EGL_DEFAULT_DISPLAY);
    if (display == EGL_NO_DISPLAY || !eglInitialize(display, nullptr, nullptr)) {
        line("gl: eglInitialize failed 0x%x", eglGetError());
        return 2;
    }
    const EGLint config_attrs[] = {EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT_KHR, EGL_SURFACE_TYPE, EGL_PBUFFER_BIT,
                                   EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_ALPHA_SIZE, 8, EGL_NONE};
    EGLConfig config;
    EGLint configs = 0;
    if (!eglChooseConfig(display, config_attrs, &config, 1, &configs) || configs < 1) {
        line("gl: no ES 3 pbuffer config (0x%x)", eglGetError());
        return 2;
    }
    const EGLint surface_attrs[] = {EGL_WIDTH, 64, EGL_HEIGHT, 64, EGL_NONE};
    EGLSurface surface = eglCreatePbufferSurface(display, config, surface_attrs);
    const EGLint context_attrs[] = {EGL_CONTEXT_CLIENT_VERSION, 3, EGL_NONE};
    EGLContext context = eglCreateContext(display, config, EGL_NO_CONTEXT, context_attrs);
    if (surface == EGL_NO_SURFACE || context == EGL_NO_CONTEXT || !eglMakeCurrent(display, surface, surface, context)) {
        line("gl: pbuffer context failed 0x%x", eglGetError());
        return 2;
    }
    GLint max_texture = 0, max_renderbuffer = 0;
    glGetIntegerv(GL_MAX_TEXTURE_SIZE, &max_texture);
    glGetIntegerv(GL_MAX_RENDERBUFFER_SIZE, &max_renderbuffer);
    line("gl: vendor=%s renderer=%s version=%s", glGetString(GL_VENDOR), glGetString(GL_RENDERER), glGetString(GL_VERSION));
    line("gl: GL_MAX_TEXTURE_SIZE=%d GL_MAX_RENDERBUFFER_SIZE=%d", int(max_texture), int(max_renderbuffer));
    const GLuint program = sampler_program();
    if (!program) {
        line("gl: the sampler program did not link");
        return 2;
    }
    gl_errors();

    // ---- first, in a fresh process: 2048 x 2048 pages with no CPU copy, as PixelMap::Load now fills a slot
    {
        const int strip_rows = int((256 * 1024) / (kPageEdge * 4));
        std::vector<uint8_t> strip(size_t(strip_rows) * kPageEdge * 4);
        const long pss0 = pss_kb(), avail0 = avail_kb();
        line("nocopy: edge=%d mib_each=%zu (GPU only) strip_rows=%d baseline_pss_kb=%ld avail_kb=%ld", kPageEdge,
             kPageBytes >> 20, strip_rows, pss0, avail0);
        std::vector<GLuint> kept;
        long avail = avail0;
        for (int n = 1; n <= kNoCopyPages && max_texture >= kPageEdge; ++n) {
            std::memset(strip.data(), 0x40 + n, strip.size());
            GLenum e = GL_NO_ERROR;
            GLuint t = texture(kPageEdge, strip.data(), strip_rows, e);
            if (e == GL_NO_ERROR) {
                sample(program, t);
                e = gl_errors();
            }
            const long pss = pss_kb();
            avail = avail_kb();
            line("nocopy: n=%d error=%s pss_kb=%ld (+%ld) avail_kb=%ld (-%ld)", n, gl_error_name(e), pss, pss - pss0,
                 avail, avail0 - avail);
            kept.push_back(t);
            if (e != GL_NO_ERROR) break;
        }
        line("nocopy: pages=%zu avail_kib_per_page=%ld", kept.size(), kept.empty() ? 0 : (avail0 - avail) / long(kept.size()));
        glDeleteTextures(GLsizei(kept.size()), kept.data());
        glFinish();
    }

    // ---- keep: one perm page per size and format, held; the sizes a one-room level's cook can ask for
    {
        struct Size { int w, h; };
        const Size sizes[] = {{2048, 4096}, {3072, 3072}, {4096, 2048}, {4096, 4096}, {8192, 4096}, {8192, 8192},
                              {16383, 8192}};
        const GLenum formats[] = {GL_RGB5_A1, GL_RGBA8};
        const int strip_w = max_texture > 0 ? max_texture : 1;
        const int strip_rows = std::max(1, int((256 * 1024) / (size_t(strip_w) * 4)));
        std::vector<uint8_t> strip(size_t(strip_rows) * strip_w * 4, 0x6c);
        int largest_w = 0, largest_h = 0;
        bool stopped = false;
        for (const Size& s : sizes) {
            if (stopped) break;
            if (s.w > max_texture || s.h > max_texture) {
                line("keep: %dx%d skipped: over GL_MAX_TEXTURE_SIZE=%d", s.w, s.h, int(max_texture));
                continue;
            }
            for (GLenum f : formats) {
                const size_t bytes = size_t(s.w) * s.h * bytes_per_texel(f);
                const long pss0 = pss_kb(), avail0 = avail_kb();
                if (avail0 - long(bytes >> 10) < kFloorKb) {
                    line("keep: %dx%d %s mib=%zu skipped: avail_kb=%ld would fall under the floor %ld", s.w, s.h,
                         format_name(f), bytes >> 20, avail0, kFloorKb);
                    continue;
                }
                GLenum e = GL_NO_ERROR;
                GLuint t = page_texture(s.w, s.h, f, strip.data(), strip_rows, e);
                if (e == GL_NO_ERROR) {
                    sample(program, t);
                    e = gl_errors();
                }
                const long avail1 = avail_kb();
                long avail_min = avail1;
                for (int i = 0; i < kHoldSeconds && e == GL_NO_ERROR; ++i) {
                    sleep_ms(1000);
                    sample(program, t);   // still resident and sampled, as a running level keeps it
                    e = gl_errors();
                    avail_min = std::min(avail_min, avail_kb());
                }
                line("keep: %dx%d %s mib=%zu error=%s pss_kb=%ld (+%ld) avail_kb=%ld->%ld (-%ld) held_s=%d avail_min_kb=%ld",
                     s.w, s.h, format_name(f), bytes >> 20, gl_error_name(e), pss_kb(), pss_kb() - pss0, avail0, avail1,
                     avail0 - avail1, kHoldSeconds, avail_min);
                glDeleteTextures(1, &t);
                glFinish();
                if (e != GL_NO_ERROR) {
                    stopped = true;
                    break;
                }
                if (f == GL_RGBA8) { largest_w = s.w; largest_h = s.h; }
            }
        }
        line("keep: largest_rgba8=%dx%d stop=%s avail_kb=%ld", largest_w, largest_h, stopped ? "gl-error" : "sizes-done",
             avail_kb());
    }

    // ---- stack: 32 MiB pages kept one after another, to the floor: what one process can hold at once
    {
        const int edge = 4096;
        const int strip_rows = int((256 * 1024) / (size_t(edge) * 4));
        std::vector<uint8_t> strip(size_t(strip_rows) * edge * 4, 0x33);
        const size_t bytes = size_t(edge) * edge * 2;
        const long avail0 = avail_kb();
        std::vector<GLuint> kept;
        const char* stop = "16-pages";
        if (max_texture < edge) stop = "over-GL_MAX_TEXTURE_SIZE";
        while (max_texture >= edge && int(kept.size()) < kStackPages) {
            if (avail_kb() - long(bytes >> 10) < kFloorKb) {
                stop = "floor";
                break;
            }
            GLenum e = GL_NO_ERROR;
            GLuint t = page_texture(edge, edge, GL_RGB5_A1, strip.data(), strip_rows, e);
            if (e == GL_NO_ERROR) {
                sample(program, t);
                e = gl_errors();
            }
            kept.push_back(t);
            line("stack: n=%zu %dx%d RGB5_A1 error=%s avail_kb=%ld (-%ld)", kept.size(), edge, edge, gl_error_name(e),
                 avail_kb(), avail0 - avail_kb());
            if (e != GL_NO_ERROR) {
                stop = gl_error_name(e);
                break;
            }
        }
        const size_t good = std::strncmp(stop, "GL_", 3) == 0 ? kept.size() - 1 : kept.size();
        line("stack: pages=%zu held_mib=%zu stop=%s avail_start_kb=%ld floor_kb=%ld", good, good * (bytes >> 20), stop,
             avail0, kFloorKb);
        glDeleteTextures(GLsizei(kept.size()), kept.data());
        glFinish();
    }

    // ---- 2048 x 2048 pages kept, each with its CPU copy
    const long base_pss = pss_kb();
    const long cap_kb = am.memory_class > 0 ? long(am.memory_class * 1024 * kPssShare) : -1;
    line("page: edge=%d mib_each=%zu (GPU) + %zu (CPU copy) baseline_pss_kb=%ld pss_cap_kb=%ld (%.0f %% of the memory class)",
         kPageEdge, kPageBytes >> 20, kPageBytes >> 20, base_pss, cap_kb, kPssShare * 100);
    std::vector<GLuint> pages;
    std::vector<uint8_t*> copies;
    const char* stop = "16-pages";
    if (max_texture < kPageEdge) stop = "page-over-GL_MAX_TEXTURE_SIZE";
    while (max_texture >= kPageEdge && int(pages.size()) < kMaxPages) {
        uint8_t* copy = static_cast<uint8_t*>(std::malloc(kPageBytes));
        if (!copy) {
            line("page: n=%zu malloc of the CPU copy failed", pages.size() + 1);
            stop = "malloc";
            break;
        }
        std::memset(copy, int(0x40 + pages.size()), kPageBytes);
        GLenum e = GL_NO_ERROR;
        GLuint t = texture(kPageEdge, copy, kPageEdge, e);
        if (e == GL_NO_ERROR) {
            sample(program, t);
            e = gl_errors();
        }
        const long pss = pss_kb();
        line("page: n=%zu error=%s pss_kb=%ld (+%ld) rss_kb=%ld avail_kb=%ld", pages.size() + 1, gl_error_name(e), pss,
             pss - base_pss, rss_kb(), avail_kb());
        pages.push_back(t);
        copies.push_back(copy);
        if (e != GL_NO_ERROR) {
            stop = e == GL_OUT_OF_MEMORY ? "GL_OUT_OF_MEMORY" : gl_error_name(e);
            break;
        }
        if (cap_kb > 0 && pss >= cap_kb) {
            stop = "pss-cap";
            break;
        }
    }
    // The page that hit an error does not count; the one that crossed the PSS cap did upload, and counts.
    const size_t good = std::strncmp(stop, "GL_", 3) == 0 ? pages.size() - 1 : pages.size();
    line("result: max_texture=%d pages=%zu stop=%s ceiling_mib=%zu memory_class=%d low_ram=%d",
         int(max_texture), good, stop, good * (2 * kPageBytes >> 20), am.memory_class, am.low_ram);

    glDeleteTextures(GLsizei(pages.size()), pages.data());
    for (uint8_t* c : copies) std::free(c);
    glFinish();

    // ---- the largest single page, after the pages are freed so a too-large edge cannot cost the page
    // count: each edge alone, filled through a reused 64-row strip, then deleted
    std::vector<uint8_t> strip(size_t(64) * (max_texture > 0 ? max_texture : 1) * 4, 0x80);
    int largest = 0;
    for (int edge = 1024; edge <= max_texture; edge *= 2) {
        const long before = pss_kb();
        GLenum e = GL_NO_ERROR;
        GLuint t = texture(edge, strip.data(), 64, e);
        if (e == GL_NO_ERROR) {
            sample(program, t);
            e = gl_errors();
        }
        const long during = pss_kb();
        glDeleteTextures(1, &t);
        glFinish();
        line("single: edge=%d mib=%zu error=%s pss_kb=%ld->%ld avail_kb=%ld", edge, size_t(edge) * edge * 4 >> 20,
             gl_error_name(e), before, during, avail_kb());
        if (e != GL_NO_ERROR) break;
        largest = edge;
    }
    line("single: largest=%d", largest);

    // ---- upload timing: does the engine's 256 KiB strip upload (PixelMap::Load with no CPU copy) cost more than
    // one whole-page upload? Each measurement ends with a sampled draw and glFinish, so the upload has landed.
    if (max_texture >= kPageEdge) {
        const int strip_rows = int((256 * 1024) / (kPageEdge * 4));
        std::vector<uint8_t> page(kPageBytes, 0x5a), strip(size_t(strip_rows) * kPageEdge * 4, 0xa5);
        auto now = [] { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; };
        auto median = [](std::vector<double> v) { std::sort(v.begin(), v.end()); return v[v.size() / 2]; };
        auto strips = [&](GLuint t) {
            glBindTexture(GL_TEXTURE_2D, t);
            for (int y = 0; y < kPageEdge; y += strip_rows)
                glTexSubImage2D(GL_TEXTURE_2D, 0, 0, y, kPageEdge, strip_rows, GL_RGBA, GL_UNSIGNED_BYTE, strip.data());
        };
        auto created = [&](const void* pixels) {   // what CreateTexture does: storage, with or without the pixels
            GLuint t = 0;
            glGenTextures(1, &t);
            glBindTexture(GL_TEXTURE_2D, t);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, kPageEdge, kPageEdge, 0, GL_RGBA, GL_UNSIGNED_BYTE, pixels);
            return t;
        };
        std::vector<double> load_strips, load_whole, restore_strips, restore_whole;
        GLuint slot = created(page.data());
        sample(program, slot);
        for (int i = 0; i < 5; ++i) {
            double t0 = now();
            strips(slot);
            sample(program, slot);
            load_strips.push_back(now() - t0);
            t0 = now();
            glBindTexture(GL_TEXTURE_2D, slot);
            glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, kPageEdge, kPageEdge, GL_RGBA, GL_UNSIGNED_BYTE, page.data());
            sample(program, slot);
            load_whole.push_back(now() - t0);
            t0 = now();
            GLuint a = created(nullptr);
            strips(a);
            sample(program, a);
            restore_strips.push_back(now() - t0);
            glDeleteTextures(1, &a);
            t0 = now();
            GLuint b = created(page.data());
            sample(program, b);
            restore_whole.push_back(now() - t0);
            glDeleteTextures(1, &b);
        }
        glDeleteTextures(1, &slot);
        line("timing: page=%dx%d strip_rows=%d strips=%d error=%s load_strips_ms=%.2f load_whole_ms=%.2f "
             "restore_strips_ms=%.2f restore_whole_ms=%.2f (median of 5; a sampled draw and glFinish included)",
             kPageEdge, kPageEdge, strip_rows, kPageEdge / strip_rows, gl_error_name(gl_errors()), median(load_strips),
             median(load_whole), median(restore_strips), median(restore_whole));
        line("timing: samples load_strips=%.1f,%.1f,%.1f,%.1f,%.1f load_whole=%.1f,%.1f,%.1f,%.1f,%.1f", load_strips[0],
             load_strips[1], load_strips[2], load_strips[3], load_strips[4], load_whole[0], load_whole[1], load_whole[2],
             load_whole[3], load_whole[4]);
    }

    eglMakeCurrent(display, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
    eglDestroyContext(display, context);
    eglDestroySurface(display, surface);
    eglTerminate(display);
    return 0;
}
