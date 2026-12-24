// GPU elapsed queries for the scene framebuffer, blur chain and final
// composite. Only touch GL on GPU probe frames, never wait for a result.
// Included by backend_modern.cc inside its anonymous namespace.
struct LightingTimers {
#if defined(__EMSCRIPTEN__)
    bool reported = false;
    void begin() {
        if (wf_profile::state().render.gpu && !reported) {
            std::fprintf(stderr, "render-gpu: unavailable (WebGL)\n");
            reported = true;
        }
    }
    void blur() {}
    void composite() {}
    void finish() {}
    void release() {}
#else
#ifdef __ANDROID__
    static constexpr GLenum target = GL_TIME_ELAPSED_EXT;
    unsigned seenDisjoint = 0;
    PFNGLGETQUERYOBJECTUI64VEXTPROC read64 = nullptr;
    PFNGLGETQUERYIVEXTPROC queryInfo = nullptr;
#else
    static constexpr GLenum target = GL_TIME_ELAPSED;
#endif
    enum Pass { Scene, Blur, Composite, PassCount };
    struct Slot {
        GLuint ids[PassCount]{};
        long long start = 0;
        bool filtered = false;
    };
    Slot slots[3]{};
    int current = -1;
    bool checked = false, supported = false;

    bool available() {
        GLint bits = 0;
#ifdef __ANDROID__
        GLint count = 0;
        glGetIntegerv(GL_NUM_EXTENSIONS, &count);
        bool ext = false;
        for (GLint i = 0; i < count; ++i) {
            const auto* name = glGetStringi(GL_EXTENSIONS, i);
            if (name && !std::strcmp(reinterpret_cast<const char*>(name), "GL_EXT_disjoint_timer_query"))
                ext = true;
        }
        if (!ext) return false;
        read64 = reinterpret_cast<PFNGLGETQUERYOBJECTUI64VEXTPROC>(
            eglGetProcAddress("glGetQueryObjectui64vEXT"));
        queryInfo = reinterpret_cast<PFNGLGETQUERYIVEXTPROC>(eglGetProcAddress("glGetQueryivEXT"));
        if (!read64 || !queryInfo) return false;
        queryInfo(target, GL_QUERY_COUNTER_BITS_EXT, &bits);
#else
        glGetQueryiv(target, GL_QUERY_COUNTER_BITS, &bits);
#endif
        return bits >= 32;
    }

    bool disjoint() {
#ifdef __ANDROID__
        GLint invalid = 0;
        glGetIntegerv(GL_GPU_DISJOINT_EXT, &invalid);
        if (wf_profile::state().render.gpuDisjoint(invalid != 0, seenDisjoint)) {
            for (auto& slot : slots) slot.start = 0;
            std::fprintf(stderr, "render-gpu: discarded disjoint samples\n");
            return true;
        }
#endif
        return false;
    }

    void poll(Slot& slot) {
        if (!slot.start) return;
        GLuint64 times[PassCount]{};
        for (int i = 0; i < PassCount; ++i) {
            if (i == Blur && !slot.filtered) continue;
            GLuint ready = 0;
            glGetQueryObjectuiv(slot.ids[i], GL_QUERY_RESULT_AVAILABLE, &ready);
            if (!ready) return;
#ifdef __ANDROID__
            read64(slot.ids[i], GL_QUERY_RESULT, &times[i]);
#else
            glGetQueryObjectui64v(slot.ids[i], GL_QUERY_RESULT, &times[i]);
#endif
        }
        if (disjoint()) return;
        if (times[Scene] && times[Composite] && (!slot.filtered || times[Blur]))
            std::fprintf(stderr, "render-gpu: start-ns=%lld scene-ns=%llu bloom-ns=%llu composite-ns=%llu\n",
                         slot.start, (unsigned long long)times[Scene],
                         (unsigned long long)times[Blur], (unsigned long long)times[Composite]);
        else
            std::fprintf(stderr, "render-gpu: discarded zero duration\n");
        slot.start = 0;
    }

    void begin() {
        if (!wf_profile::state().render.gpu) return;
        if (!checked) {
            checked = true;
            supported = available();
            std::fprintf(stderr, "render-gpu: %s\n", supported ? "elapsed queries enabled" : "unavailable (timer query)");
        }
        if (!supported || disjoint()) return;
        for (auto& slot : slots) poll(slot);
        for (int i = 0; i < 3; ++i) {
            Slot& slot = slots[i];
            if (slot.start) continue;
            if (!slot.ids[0]) glGenQueries(PassCount, slot.ids);
            slot.start = std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::steady_clock::now().time_since_epoch()).count();
            slot.filtered = false;
            current = i;
            glBeginQuery(target, slot.ids[Scene]);
            return;
        }
        std::fprintf(stderr, "render-gpu: skipped (all queries pending)\n");
    }

    void blur() {
        if (current < 0) return;
        glEndQuery(target);
        slots[current].filtered = true;
        glBeginQuery(target, slots[current].ids[Blur]);
    }
    void composite() {
        if (current < 0) return;
        glEndQuery(target);
        glBeginQuery(target, slots[current].ids[Composite]);
    }
    void finish() {
        if (current < 0) return;
        glEndQuery(target);
        current = -1;
    }
    void release() {
        finish();
        for (auto& slot : slots) {
            if (slot.ids[0]) glDeleteQueries(PassCount, slot.ids);
            slot = Slot{};
        }
    }
#endif
};
