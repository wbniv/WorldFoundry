// Included in backend_modern.cc after the nonfatal shader helpers.
struct SceneLighting
{
    RBLighting settings;
    LightingTimers timers;
    GLuint surface = 0, depth = 0, color = 0, emission = 0, pass = 0, vao = 0;
    // An extra view of the emission texture. Its last reader is the bloom
    // downsample, so the composite can reuse it without another colour buffer.
    GLuint composite = 0;
    bool canScale = false;
    GLuint blur[4] = {}, target[4] = {};
    int w = 0, h = 0, levels = 0;
    GLint viewport[4] = {}, previous = 0;
    bool active = false, failed = false, reduced = false;
    // Only the diagnostic OAD extends the live Lighting view beyond 0..3.
    enum { ColorOnly = 4, Direct = 5 };
    int profileView = -1;
    float lastIntensity = -1.f;
    bool singleOutput = false;

    static GLuint link(const char* vertex, const char* fragment)
    {
        std::string log;
        GLuint v = TryCompileShader(GL_VERTEX_SHADER, vertex, log);
        GLuint f = v ? TryCompileShader(GL_FRAGMENT_SHADER, fragment, log) : 0;
        GLuint p = f ? TryLinkProgram(v, f, log) : 0;
        if (v) glDeleteShader(v);
        if (f) glDeleteShader(f);
        if (!p) std::fprintf(stderr,"Scene lighting shader: %s\n",log.c_str());
        return p;
    }

    void release()
    {
        timers.release();
        glDeleteTextures(4, blur);
        glDeleteFramebuffers(4, target);
        glDeleteTextures(1, &color);
        glDeleteTextures(1, &emission);
        glDeleteRenderbuffers(1, &depth);
        glDeleteFramebuffers(1, &surface);
        glDeleteFramebuffers(1, &composite);
        composite = 0;
        surface = depth = color = emission = 0;
        singleOutput = false;
        for (int i=0; i<4; ++i) blur[i] = target[i] = 0;
        w = h = levels = 0;
    }

    static void attach(GLuint& tex, int x, int y, GLenum slot, bool hdr)
    {
        glGenTextures(1,&tex);
        glBindTexture(GL_TEXTURE_2D,tex);
        glTexImage2D(GL_TEXTURE_2D,0,hdr ? GL_RGBA16F : GL_RGBA8,x,y,0,GL_RGBA,
                     hdr ? GL_HALF_FLOAT : GL_UNSIGNED_BYTE,nullptr);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
        glFramebufferTexture2D(GL_DRAW_FRAMEBUFFER,slot,GL_TEXTURE_2D,tex,0);
    }

    bool allocate(int width, int height, int count, bool hdr)
    {
        release();
        w=width; h=height; levels=count;
        glGenFramebuffers(1,&surface);
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER,surface);
        attach(color,w,h,GL_COLOR_ATTACHMENT0,hdr);
        attach(emission,w,h,GL_COLOR_ATTACHMENT1,hdr);
        glGenRenderbuffers(1,&depth);
        glBindRenderbuffer(GL_RENDERBUFFER,depth);
        glRenderbufferStorage(GL_RENDERBUFFER,GL_DEPTH_COMPONENT24,w,h);
        glFramebufferRenderbuffer(GL_DRAW_FRAMEBUFFER,GL_DEPTH_ATTACHMENT,GL_RENDERBUFFER,depth);
        const GLenum buffers[] = {GL_COLOR_ATTACHMENT0,GL_COLOR_ATTACHMENT1};
        glDrawBuffers(2,buffers);
        if (glCheckFramebufferStatus(GL_DRAW_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE) return false;
        if (reduced) {
            glGenFramebuffers(1,&composite);
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER,composite);
            glFramebufferTexture2D(GL_DRAW_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,emission,0);
            if (glCheckFramebufferStatus(GL_DRAW_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE) {
                glDeleteFramebuffers(1,&composite);
                composite=0;
            }
        }
        glGenFramebuffers(count,target);
        for (int i=0; i<count; ++i) {
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER,target[i]);
            attach(blur[i],std::max(1,w>>(i+1)),std::max(1,h>>(i+1)),GL_COLOR_ATTACHMENT0,hdr);
            if (glCheckFramebufferStatus(GL_DRAW_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE) return false;
        }
        return true;
    }

    void begin(const RBLighting& fx)
    {
        if (failed || !fx.levels) return;
        if (!pass) {
            pass = link(R"(
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.0-1.0,0.0,1.0);
})",R"(
in vec2 uv;
out vec4 result;
uniform sampler2D src, tight, mediumBlur, broad, wide;
uniform vec4 filterParams;
uniform vec3 combine;
uniform int stage, count, debugView;
vec3 sampleSource(vec2 p) {
    vec3 c=texture(src,p).rgb;
    if(stage!=0) return c;
    float peak=max(c.r,max(c.g,c.b));
    float knee=max(0.0001,filterParams.y);
    float x=clamp(peak-filterParams.x+knee,0.0,2.0*knee);
    return c*max(x*x/(4.0*knee),peak-filterParams.x)/max(peak,0.0001);
}
void main(){
    if(stage>=0){
        vec2 d=vec2(0.5+filterParams.z)/vec2(textureSize(src,0));
        result=vec4((sampleSource(uv+d)+sampleSource(uv-d)+
                     sampleSource(uv+vec2(d.x,-d.y))+sampleSource(uv+vec2(-d.x,d.y)))*0.25,1);
        return;
    }
    vec3 halo=count>0 ? texture(tight,uv).rgb : vec3(0);
    if(count>1) halo=mix(halo,texture(mediumBlur,uv).rgb,0.65);
    if(count>2) halo=mix(halo,texture(broad,uv).rgb,0.55);
    if(count>3) halo=mix(halo,texture(wide,uv).rgb,0.45);
    vec3 base=texture(src,uv).rgb;
    vec3 linear=base*(1.0-combine.z)+halo*combine.x;
    if(debugView==1||debugView==3) linear=base;
    if(debugView==2) linear=halo;
    linear*=combine.y;
    // Preserve the low end and compress bright cores into a soft shoulder.
    vec3 over=max(linear-0.8,vec3(0));
    result=vec4(sqrt(min(linear,vec3(0.8))+over/(1.0+5.0*over)),1.0);
})");
            if (!pass) { failed=true; return; }
            glGenVertexArrays(1,&vao);
        }
        glGetIntegerv(GL_VIEWPORT,viewport);
        glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING,&previous);
        if (viewport[2]<=0 || viewport[3]<=0) return;
        settings=fx;
        const int view = wf_profile::enabled() && fx.divisor == 1 ? fx.debug : 0;
        if (wf_profile::enabled() && (profileView != view || settings.intensity != lastIntensity)) {
            std::fprintf(stderr,"lighting-profile: view=%d size=%dx%d bloom=%d\n",
                         view,viewport[2],viewport[3],view < ColorOnly && (fx.intensity > 0 || view == 2));
            lastIntensity = settings.intensity;
        }
        profileView = view;
        if (view == Direct) {
            // Keep the scene shader and lighting. The window has no second
            // output and receives raw linear colour without the resolve.
            glDepthMask(GL_TRUE);
            glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
            active = true;
            return;
        }
        if (view == ColorOnly) settings.intensity = 0;
        int n=std::max(1,std::min(4,fx.levels));
        // Tile-based GPUs pay for every off-screen pixel twice. Keep UI and
        // the final composite at the surface size, and scale the scene only.
        const auto targetSize = wf_scene::resolution(viewport[2], viewport[3], fx.divisor,
                                                      wf_scene::androidDevice());
        int width = targetSize.width;
        int height = targetSize.height;
        auto& grid = wf_profile::sceneSizes();
        if (grid.count) {
            const auto size = grid.select(viewport[2], viewport[3], wf_profile::SceneSizes::Clock::now());
            width = size.width;
            height = size.height;
        }
        const bool compact=width!=viewport[2] || height!=viewport[3];
        // GLES forbids blitting to a multisampled draw framebuffer.
        GLint samples = 0;
        if (compact && fx.compactComposite) glGetIntegerv(GL_SAMPLE_BUFFERS,&samples);
        canScale = compact && fx.compactComposite && !samples && fx.debug==0;
        if (w!=width || h!=height || n!=levels || reduced!=compact) {
            reduced=compact;
            GLint tex,rb;
            glGetIntegerv(GL_TEXTURE_BINDING_2D,&tex);
            glGetIntegerv(GL_RENDERBUFFER_BINDING,&rb);
            if ((compact || !allocate(width,height,n,true)) && !allocate(width,height,n,false)) {
                release();
                failed=true;
                glBindFramebuffer(GL_DRAW_FRAMEBUFFER,previous);
                std::fprintf(stderr,"Lighting targets unavailable, drawing ordinary surfaces\n");
            }
            glBindTexture(GL_TEXTURE_2D,tex);
            glBindRenderbuffer(GL_RENDERBUFFER,rb);
            if (failed) return;
            std::fprintf(stderr,"Scene lighting %dx%d, %d levels\n",w,h,n);
        }
        timers.begin();
        auto& window = wf_profile::pacing().window;
        if (window.pending && !compact && !fx.debug) window.claimed = true;
        else if (window.pending) window.clear();
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER,surface);
        if (singleOutput != (view == ColorOnly)) {
            singleOutput = view == ColorOnly;
            const GLenum outputs[] = {GL_COLOR_ATTACHMENT0, GL_COLOR_ATTACHMENT1};
            glDrawBuffers(singleOutput ? 1 : 2, outputs);
        }
        glViewport(0,0,w,h);
        glDepthMask(GL_TRUE);
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
        const GLfloat zero[4]={};
        if (!singleOutput) glClearBufferfv(GL_COLOR,1,zero);
        active=true;
    }

    void resolve()
    {
        if (!active) return;
        active=false;
        if (profileView == Direct) return;
        wf_profile::RenderScope resolveProfile(wf_profile::Part::Composite);
        bool z=glIsEnabled(GL_DEPTH_TEST), cull=glIsEnabled(GL_CULL_FACE);
        bool blend=glIsEnabled(GL_BLEND), clip=glIsEnabled(GL_SCISSOR_TEST);
        GLint oldVao, oldProg, oldUnit, oldTex[5];
        glGetIntegerv(GL_VERTEX_ARRAY_BINDING,&oldVao);
        glGetIntegerv(GL_CURRENT_PROGRAM,&oldProg);
        glGetIntegerv(GL_ACTIVE_TEXTURE,&oldUnit);
        for(int i=4;i>=0;--i) {
            glActiveTexture(GL_TEXTURE0+i);
            glGetIntegerv(GL_TEXTURE_BINDING_2D,&oldTex[i]);
        }
        glDisable(GL_DEPTH_TEST); glDisable(GL_BLEND); glDisable(GL_CULL_FACE); glDisable(GL_SCISSOR_TEST);
        glUseProgram(pass); glBindVertexArray(vao);
        auto u=[&](const char* name){return glGetUniformLocation(pass,name);};
        glUniform4f(u("filterParams"),settings.threshold,settings.knee*settings.threshold,settings.radius*(reduced ? .55f : 1.f),0);
        glUniform1i(u("src"),0);
        const bool filter=settings.intensity>0 || settings.debug==2;
        if (filter) {
            wf_profile::RenderScope blurProfile(wf_profile::Part::Bloom);
            timers.blur();
            for(int i=0;i<levels;++i) {
                glBindFramebuffer(GL_DRAW_FRAMEBUFFER,target[i]);
                glViewport(0,0,std::max(1,w>>(i+1)),std::max(1,h>>(i+1)));
                glBindTexture(GL_TEXTURE_2D,i ? blur[i-1] : settings.sceneBloom ? color : emission);
                glUniform1i(u("stage"),i);
                glDrawArrays(GL_TRIANGLES,0,3);
            }
        }
        timers.composite();
        auto& window = wf_profile::pacing().window;
        const bool scale = canScale && composite;
        if (scale) {
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER,composite);
            glViewport(0,0,w,h);
        } else {
            GLboolean mask = GL_TRUE;
            if (window.measure) glGetBooleanv(GL_DEPTH_WRITEMASK, &mask);
            window.begin();
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER,previous);
            window.end(wf_profile::Pacing::Window::Bind);
            glViewport(viewport[0],viewport[1],viewport[2],viewport[3]);
            if (window.claimed) {
                if (!mask) glDepthMask(GL_TRUE);
                window.clear();
                if (!mask) glDepthMask(GL_FALSE);
            }
        }
        const char* names[]={"tight","mediumBlur","broad","wide"};
        glBindTexture(GL_TEXTURE_2D,settings.debug==1 ? emission : color);
        for(int i=0;i<4;++i) {
            glActiveTexture(GL_TEXTURE1+i);
            glBindTexture(GL_TEXTURE_2D,blur[std::min(i,levels-1)]);
            glUniform1i(u(names[i]),i+1);
        }
        glUniform1i(u("stage"),-1);
        glUniform1i(u("count"),filter ? levels : 0);
        glUniform1i(u("debugView"),settings.debug);
        float weight=settings.conserve ? std::min(1.f,settings.intensity) : settings.intensity;
        glUniform3f(u("combine"),weight,settings.exposure,settings.conserve ? weight : 0);
        window.begin();
        glDrawArrays(GL_TRIANGLES,0,3);
        window.end(wf_profile::Pacing::Window::Draw);
        if (scale) {
            GLint read;
            glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING,&read);
            glBindFramebuffer(GL_READ_FRAMEBUFFER,composite);
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER,previous);
            glBlitFramebuffer(0,0,w,h,viewport[0],viewport[1],
                              viewport[0]+viewport[2],viewport[1]+viewport[3],
                              GL_COLOR_BUFFER_BIT,GL_LINEAR);
            glBindFramebuffer(GL_READ_FRAMEBUFFER,read);
            glViewport(viewport[0],viewport[1],viewport[2],viewport[3]);
        }
        timers.finish();
        for(int i=0;i<5;++i) {
            glActiveTexture(GL_TEXTURE0+i);
            glBindTexture(GL_TEXTURE_2D,oldTex[i]);
        }
        glActiveTexture(oldUnit);
        glBindVertexArray(oldVao); glUseProgram(oldProg);
        if(z) glEnable(GL_DEPTH_TEST);
        if(cull) glEnable(GL_CULL_FACE);
        if(blend) glEnable(GL_BLEND);
        if(clip) glEnable(GL_SCISSOR_TEST);
    }
};
