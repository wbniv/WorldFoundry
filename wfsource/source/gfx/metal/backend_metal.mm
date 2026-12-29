//=============================================================================
// gfx/metal/backend_metal.mm: Metal implementation of RendererBackend
// Copyright ( c ) 2026 World Foundry Group
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//=============================================================================
// The Metal sibling of gfx/glpipeline/backend_modern.cc, shared by both Apple
// targets. It lived in hal/ios/ until Phase 2 of
// docs/plans/2026-09-20-macos-metal-renderer.md; it imports only Metal, simd
// and engine headers — no UIKit, no AppKit — so it was never iOS HAL code (D3).
//
// Mirrors backend_modern's CPU-side state + triangle batching; MSL shaders
// inline and runtime-compiled via [MTLDevice newLibraryWithSource:] so the
// build stays Codemagic-native (no .metal file + Xcode build phase).
//
// Phase 2 (macOS) added, on top of the iOS Phase 2B3 skeleton:
//   * the OFFSCREEN path at the bottom of this file (wf_metal::), which owns a
//     device, queue, colour + depth MTLTexture and command buffer, so the
//     engine can render a frame with no window and no drawable. This target is
//     deliberately shaped as the editor's future viewport handshake surface
//     (plan O2), which is why ColorTextureHandle() is part of the interface.
//   * a DEPTH attachment — pipeline depth format, depth texture, and a
//     Less/write-enabled MTLDepthStencilState.
//   * three first-light fixes, all of which were latent in the iOS skeleton and
//     could never have fired there because no encoder was ever set (so Flush()
//     always dropped the batch). See the comments at each site:
//       - Mat4Perspective emitted GL's [-1,1] NDC z; Metal's is [0,1].
//       - vertices went through setVertexBytes, which is capped at 4 KB.
//       - no depth state at all.
//
// Textured triangles are sampled by the MSL fragment function below. Mutable
// atlas regions use the same opaque PixelMap handle as the GL backend.
//=============================================================================

#import <Metal/Metal.h>
#import <simd/simd.h>
#include "../../../../engine/indexed_palette.h"
// CAMetalLayer / CAMetalDrawable for the Phase 4 windowed path. Metal.h does
// NOT pull these in — they are QuartzCore types — which is what broke build
// 6ab051f8b90e9b17b45ad5b1. Present on both Apple targets, and QuartzCore is
// already linked on each.
#import <QuartzCore/CAMetalLayer.h>

#include <gfx/renderer_backend.hp>
#include <gfx/painted_sky.h>
#include <gfx/authored_view.hp>
#include <game/bitmap_text.hp>
#include <game/loading_events.h>
#include <hal/phonepad/phonepad_overlay.h>
#include <gfx/pixelmap.hp>
#include <gfx/metal/metal_offscreen.h>
#include <math/matrix34.hp>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>


// gfx/authored_view.hp. Above the level's maximum aspect only, draw into the
// centred rectangle: the render pass's load action has already cleared the
// whole target to black, so the bars stay black. Below the cap (and with the
// settings at 0, the default) this does nothing and the full-target viewport
// set just before it stands. Metal's origin is top-left, GL's bottom-left; the
// rectangle is full height and centred, so the numbers are the same.
// It also remembers the frame's viewport, for the matte pass to change its depth range.
static MTLViewport sFrameViewport;
static void
ApplyAuthoredViewport(id<MTLRenderCommandEncoder> enc, NSUInteger width, NSUInteger height)
{
    sFrameViewport.originX = 0.0; sFrameViewport.originY = 0.0;
    sFrameViewport.width = (double)width; sFrameViewport.height = (double)height;
    sFrameViewport.znear = 0.0; sFrameViewport.zfar = 1.0;
    const wfview::View view = wfview::current((int)width, (int)height);
    if (!view.pillarbox || !enc) return;
    MTLViewport vp;
    vp.originX = (double)view.x; vp.originY = 0.0;
    vp.width   = (double)view.width; vp.height = (double)view.height;
    vp.znear   = 0.0; vp.zfar = 1.0;
    [enc setViewport:vp];
    sFrameViewport = vp;
    MTLScissorRect r;
    r.x = (NSUInteger)view.x; r.y = 0;
    r.width = (NSUInteger)view.width; r.height = (NSUInteger)view.height;
    [enc setScissorRect:r];
}

namespace
{

// One place for the depth format: the pipeline descriptor, the depth texture
// and the render pass descriptor must all agree or pipeline creation fails at
// runtime with a message that does not name the mismatch.
static constexpr MTLPixelFormat kDepthFormat = MTLPixelFormatDepth32Float;
// The colour every render pass clears to: the level's Color matte, black when it has
// none (RendererBackend::SetClearColor, set by WFGame::LoadLevel).
static MTLClearColor sClearColor = {0.0, 0.0, 0.0, 1.0};

// ---- RBTextureHandle <-> id<MTLTexture> -------------------------------------
// The handle crosses a void* boundary into shared C++ (PixelMap), so ownership
// has to be transferred explicitly. This build is manual retain/release — there
// is no -fobjc-arc anywhere in CMakeLists.txt or codemagic.yaml — but the ARC
// arm is written out so switching it on later fails to compile rather than
// silently leaking or over-releasing every texture.
static inline RBTextureHandle TexToHandle(id<MTLTexture> t)
{
#if __has_feature(objc_arc)
    return (RBTextureHandle)CFBridgingRetain(t);
#else
    return (RBTextureHandle)[t retain];
#endif
}

static inline id<MTLTexture> HandleToTex(RBTextureHandle h)
{
#if __has_feature(objc_arc)
    return (__bridge id<MTLTexture>)h;
#else
    return (id<MTLTexture>)h;
#endif
}

static inline void ReleaseTexHandle(RBTextureHandle h)
{
    if (!h) return;
#if __has_feature(objc_arc)
    CFBridgingRelease(h);
#else
    [(id<MTLTexture>)h release];
#endif
}

static constexpr const char* kMSL = R"MSL(
#include <metal_stdlib>
using namespace metal;
#define UW2 float2
#define UW3 float3
)MSL"
#include "../underwater.inc"
#include "../cel.inc"
R"MSL(
#ifdef WF_WATERCOLOR
#define WC2 float2
#define WC3 float3
#define WC4 float4
#define WC_DX dfdx
#define WC_DY dfdy
)MSL"
#include "../watercolor.inc"
R"MSL(
#endif
struct VertexIn {
    float3 pos    [[attribute(0)]];
    float3 color  [[attribute(1)]];
    float2 uv     [[attribute(2)]];
    float3 normal [[attribute(3)]];
    float opacity [[attribute(4)]];
    float4 palette_dark [[attribute(5)]];
    float3 palette_light [[attribute(6)]];
};

struct VertexOut {
    float4 position  [[position]];
#ifdef WF_WATERCOLOR
    float3 surface;
    float3 eye;
#endif
    float3 color;
    float2 uv;
    float3 lit;
    float  fog_factor;
    float  opacity;
    float4 palette_dark;
    float3 palette_light;
#ifdef WF_SCENE
    float3 sceneEye;
#endif
#ifdef WF_IMPASTO
    float3 paintEye;
    float3 paintNormal;
#endif
#ifdef WF_STYLE
    float3 absorb;
    float3 caustic;
    float3 waterEye;
#endif
};

// Layout must match CPU-side Uniforms struct byte-for-byte.
// Directions use float4 (xyz used) to sidestep MSL's float3[] stride-16
// padding so we don't have to special-case CPU serialization.
struct Uniforms {
    float4x4 mvp;
    float4x4 mv;
    float3   ambient;
    float4   hemisphere;
    int      lighting;
    float4   light_dir[3];
    float4   light_color[3];
    float3   fog_color;
    int      fog;
    float    fog_start;
    float    fog_end;
    int      use_tex;
    int      _pad;
    float4x4 eye_to_world;
    float4   style_absorb;
    float4   wash;
    float4   style_caustic; // strength, frequency, time, toon bands
};

vertex VertexOut wf_vs(VertexIn v                  [[stage_in]],
                       constant Uniforms& u        [[buffer(1)]])
{
    VertexOut o;
    o.position = u.mvp * float4(v.pos, 1.0);
#ifdef WF_WATERCOLOR
    o.surface = v.pos;
    o.eye = (u.mv * float4(v.pos,1.0)).xyz;
#endif
    o.color    = v.color;
    o.uv       = v.uv;
    o.opacity  = v.opacity;
    o.palette_dark = v.palette_dark;
    o.palette_light = v.palette_light;
#ifdef WF_SCENE
    o.sceneEye = (u.mv * float4(v.pos,1.0)).xyz;
#endif

#ifdef WF_PHONG
    if (u.lighting == 2) {
        // Columns of the cofactor matrix give inverse transpose up to determinant.
        float3 a = u.mv[0].xyz, b = u.mv[1].xyz, c = u.mv[2].xyz;
        float3x3 cof = float3x3(cross(b,c), cross(c,a), cross(a,b));
        float3 smoothN = cof * v.normal;
        o.lit = smoothN * rsqrt(max(dot(smoothN,smoothN),1e-12f)) * sign(dot(a, cof[0]));
    } else
#endif
    if (u.lighting != 0) {
        float3 N = normalize((u.mv * float4(v.normal, 0.0)).xyz);
#ifdef WF_IMPASTO
        o.paintEye = (u.mv * float4(v.pos, 1.0)).xyz;
        o.paintNormal = N;
#endif
        float3 lit = u.ambient;
#ifdef WF_STYLE
        if (u.hemisphere.w > 0.0) {
            float sky = 0.5 + 0.5 * dot(N, u.hemisphere.xyz);
            float3 tint = mix(float3(0.82, 0.74, 0.66), float3(1.0, 1.06, 1.14), sky);
            lit *= mix(float3(1.0), tint, u.hemisphere.w);
        }
#endif
        for (int i = 0; i < 3; ++i) {
            lit += u.light_color[i].xyz *
                   max(0.0, dot(N, u.light_dir[i].xyz));
        }
        o.lit = lit;
    } else {
        o.lit = float3(1.0);
    }

    if (u.fog != 0) {
        float eye_dist = -(u.mv * float4(v.pos, 1.0)).z;
        o.fog_factor = clamp((u.fog_end - eye_dist) /
                             (u.fog_end - u.fog_start), 0.0, 1.0);
    } else {
        o.fog_factor = 1.0;
    }
#ifdef WF_STYLE
    float3 eye = (u.mv * float4(v.pos, 1.0)).xyz;
    o.waterEye = eye;
    float3 a = u.mv[0].xyz, b = u.mv[1].xyz, c = u.mv[2].xyz;
    float3x3 normalMatrix = float3x3(cross(b,c),cross(c,a),cross(a,b));
    float3 n = u.lighting == 2 ? o.lit : (normalMatrix * v.normal) * sign(dot(a,normalMatrix[0]));
    float3 world_normal = (u.eye_to_world * float4(n, 0.0)).xyz;
    float normal_length = length(world_normal);
    o.caustic = float3((u.eye_to_world * float4(eye, 1.0)).xy,
                       normal_length > 0.0 ? world_normal.z / normal_length : 0.0);
    o.absorb = float3(1.0);
    if (u.fog != 0 && (int(u.style_absorb.w) & 1) == 0 && any(u.style_absorb.xyz > 0.0))
        o.absorb = exp(-u.style_absorb.xyz * length(eye));
#endif
    return o;
}

#ifdef WF_PAINT
// Three float4s match the host's SIMD buffer at fragment index 2.
struct Paint {
    float4 uv;
    float4 params;
    float4 middleBlue;
};

float2 paintSlope(float3 data)
{
    // The atlas expands each RGB555 component by shifting left three bits.
    return (255.0 * data.xy - 128.0) / 120.0;
}
#endif

#ifdef WF_IMPASTO
float3 impasto(VertexOut v, float3 albedo, constant Uniforms& u, constant Paint& paint,
               texture2d<float> relief, sampler smp)
{
    float2 uv = v.uv * paint.uv.xy + paint.uv.zw;
    float2 size = float2(relief.get_width(), relief.get_height());
    float2 dx = dfdx(uv), dy = dfdy(uv);
    float3 px = dfdx(v.paintEye), py = dfdy(v.paintEye);
    float footprint = max(length(size * dx), length(size * dy));
    float amount = paint.params.x * (1.0 - smoothstep(1.5, 8.0, footprint));
    float det = dx.x * dy.y - dx.y * dy.x;
    if (amount <= 0.0 || abs(det) < 1e-12) return float3(0.0);

    // Preserve mirrored UVs and reject degenerate tangent frames before normalizing.
    float3 N = normalize(v.paintNormal);
    float3 T = (px * dy.y - py * dx.y) * sign(det);
    float3 B = (py * dx.x - px * dy.x) * sign(det);
    T -= N * dot(T, N);
    B -= N * dot(B, N);
    if (min(dot(T,T), dot(B,B)) < 1e-24) return float3(0.0);
    float3 data = relief.sample(smp, uv, gradient2d(dx, dy)).rgb;
    float2 slope = paintSlope(data);
    float3 raised = normalize(N + amount * 1.7 * (normalize(T) * slope.x + normalize(B) * slope.y));
    float3 V = normalize(-v.paintEye);
    float3 delta = float3(0.0);
    for (int i = 0; i < 3; ++i) {
        float3 L = u.light_dir[i].xyz;
        float diffuse = max(0.0, dot(raised, L));
        float3 H = L + V;
        float gloss = max(0.0, dot(raised, H) * rsqrt(max(dot(H,H), 1e-6)));
        float glint = paint.params.y * amount * data.b * diffuse * pow(gloss, mix(96.0, 8.0, paint.params.z));
        delta += u.light_color[i].xyz * (albedo * (diffuse - max(0.0, dot(N, L))) + glint);
    }
    return delta;
}
#endif

#ifdef WF_SKYI
float3 paintedSky(float2 baseUV, float3 pigment, constant Paint& paint,
                  texture2d<float> relief, sampler smp)
{
    float2 uv = baseUV * paint.uv.xy + paint.uv.zw;
    float3 data = relief.sample(smp, uv).rgb;
    float2 pixel = uv * float2(relief.get_width(), relief.get_height());
    float fade = 1.0 - smoothstep(1.5, 6.0, max(length(dfdx(pixel)), length(dfdy(pixel))));
    float a = paint.params.x * 0.26179939;
    float2 light = float2(cos(a), -0.7 + 0.25 * sin(a));
    float raised = dot(paintSlope(data), normalize(light)) * fade * paint.params.y;
    float3 blue = paint.middleBlue.rgb * (0.42 + 1.25 * pigment.r);
    blue += float3(0.63,0.65,0.56) * smoothstep(0.46,1.0,pigment.r);
    blue += float3(-0.02,0.05,0.09) * (pigment.b - pigment.r);
    blue += raised * float3(0.68,0.83,0.95);
    float mask = min(data.b * 255.0 / 248.0, 1.0);
    float3 gold = mix(float3(0.96,0.65,0.16),float3(1.0,0.99,0.78),smoothstep(0.55,1.0,mask));
    return mix(blue, gold, mask * paint.params.z);
}
#endif

#ifdef WF_SCENE
struct SceneParams {
    float4x4 view;
    float4 lamp, effect, bakeUV, water, boxMin, boxMax;
    float4 fixtures[8];
    float4 localTint, fixtureTint[8], receive;
};
struct SceneOut {
    float4 color [[color(0)]];
    float4 source [[color(1)]];
};
float visibility(float3 p, float3 ray, constant SceneParams& fx) {
    if (fx.effect.y == 0.0) return 1.0;
    float3 a=(fx.boxMin.xyz-p)/(ray+0.00001);
    float3 b=(fx.boxMax.xyz-p)/(ray+0.00001);
    float3 lo=min(a,b), hi=max(a,b);
    return max(max(lo.x,lo.y),max(lo.z,0.01)) < min(min(hi.x,hi.y),min(hi.z,1.0)) ? 0.0 : 1.0;
}
fragment SceneOut wf_fs(VertexOut v                [[stage_in]],
                      constant SceneParams& fx     [[buffer(3)]],
                      texture2d<float> bakeMap     [[texture(2)]],
#else
fragment float4 wf_fs(VertexOut v                  [[stage_in]],
#endif
                      constant Uniforms& u         [[buffer(1)]],
                      texture2d<float> tex         [[texture(0)]],
#ifdef WF_PAINT
                      constant Paint& paint        [[buffer(2)]],
                      texture2d<float> relief      [[texture(2)]],
#endif
#ifdef WF_INDEXED_PALETTE
                      texture2d<float> index_palette [[texture(1)]],
#endif
                      sampler          smp         [[sampler(0)]])
{
#ifdef WF_STYLE
    float bands = u.lighting == 2 ? u.style_caustic.w : 0.0;
    float web = u.fog != 0 && u.use_tex != 4 ? waterWeb(v.caustic,u.style_caustic.xyz) : 0.0;
#endif
#ifdef WF_PHONG
    float3 diffuse = v.lit;
    if (u.lighting == 2) {
        float3 N = v.lit * rsqrt(max(dot(v.lit,v.lit),1e-12f));
        float3 lit = u.ambient;
        if (u.hemisphere.w > 0.0) {
            float sky = 0.5 + 0.5 * dot(N, u.hemisphere.xyz);
            float3 tint = mix(float3(0.82, 0.74, 0.66), float3(1.0, 1.06, 1.14), sky);
            lit *= mix(float3(1.0), tint, u.hemisphere.w);
        }
        for (int i = 0; i < 3; ++i) {
            float sun = max(0.0,dot(N,u.light_dir[i].xyz));
#ifdef WF_STYLE
            if (bands != 0.0) {
                if (i == 0 && bands < 0.0) sun += web;
                sun = celResponse(sun,abs(bands));
            }
#endif
            lit += u.light_color[i].xyz * sun;
        }
        diffuse = lit;
    }
#define WF_DIFFUSE diffuse
#else
#define WF_DIFFUSE v.lit
#endif
    // WF_STYLE selects the style program. Without it this text preprocesses to
    // the pre-style shader exactly (tests/test_metal_style_variants.py), like
    // GL's #ifdef WF_STYLE in backend_modern.cc: under fast-math even unused
    // style work in wf_vs moved style-off pixels by 1/255 (reef plan step 14).
#ifdef WF_STYLE
#define WF_LIT style_lit
    float3 style_lit = WF_DIFFUSE;
    if (bands >= 0.0) style_lit += float3(web);
#else
#ifdef WF_PHONG
#define WF_LIT diffuse
#else
#define WF_LIT v.lit
#endif
#endif
    float4 c = float4(v.color * WF_LIT, 1.0);
    // Phase 3: REPLACE-IF-WHITE, character for character the rule in
    // backend_modern.cc's kFS. WF's convention is that a white vertex colour
    // means "this face is textured" and any other colour means "flat coloured,
    // ignore the texture" — so it is a mix() selected by whiteness, NOT a
    // modulate. Modulating (the obvious guess) happens to agree on white faces
    // and silently darkens every coloured-but-textured face.
    if (u.use_tex != 0) {
        float is_white = step(0.99, min(v.color.r, min(v.color.g, v.color.b)));
        float3 sample=tex.sample(smp,v.uv).rgb;
#ifdef WF_SCENE
        if (fx.water.w > 0.0 && (is_white > 0.5 || (u.use_tex & 2) != 0)
            && tex.sample(smp,v.uv).a < 0.5) discard_fragment();
#endif
#ifdef WF_CUTOUT
        float hole_alpha=tex.sample(smp,v.uv).a;
#endif
#ifdef WF_INDEXED_PALETTE
        if (u._pad != 0) {
            float2 dims = float2(tex.get_width(), tex.get_height());
            uint2 p = uint2(clamp(floor(v.uv * dims), float2(0.0), dims - 1.0));
            float3 index_texel = tex.read(p).rgb;
            uint hi = uint(floor(index_texel.r * 255.0 + 0.5)) / 8;
            uint lo = uint(floor(index_texel.g * 255.0 + 0.5)) / 8;
            sample = index_palette.read(uint2(hi * 8 + lo, 0)).rgb;
#ifdef WF_CUTOUT
            hole_alpha = tex.read(p).a;
#endif
        }
#endif
#ifdef WF_CUTOUT
        // backend_modern.cc's u_alpha_cutout rule: in an ALPHA_CUTOUT material a
        // texel under half alpha (a black one, as the textures load) is a hole.
        if ((is_white > 0.5 || (u.use_tex & 2) != 0) && hole_alpha < 0.5) discard_fragment();
#endif
        float3 albedo=v.palette_dark.a>0.5 ? mix(v.palette_dark.xyz,v.palette_light,clamp((sample.r-.08)/.85,0.0,1.0)) : ((u.use_tex & 2)!=0 ? sample*v.color : mix(v.color,sample,is_white));
        c=float4(albedo*WF_LIT,1.0);
#ifdef WF_IMPASTO
        c.rgb += impasto(v, albedo, u, paint, relief, smp) * is_white;
#endif
#ifdef WF_SKYI
        c.rgb = paintedSky(v.uv, sample, paint, relief, smp);
#endif
    }
#ifdef WF_STYLE
    int flags = int(u.style_absorb.w);
    bool underwater = u.fog != 0 && u.use_tex != 4 && any(u.style_absorb.xyz > 0.0);
    bool applyFog = waterFog(flags,underwater);
    float3 transmission = float3(1.0);
    if (underwater) {
        transmission = waterTransmission(flags,u.style_absorb.xyz,v.waterEye,v.absorb,v.fog_factor);
    } else if (u.fog != 0 && applyFog) c.rgb = mix(u.fog_color,c.rgb,v.fog_factor);
#else
    if (u.fog != 0) {
            c.rgb = mix(u.fog_color, c.rgb, v.fog_factor);
    }
#endif
    c.a = u.use_tex == 4 ? v.opacity * tex.sample(smp,v.uv).r : v.opacity;
    if(u.use_tex == 4){c.rgb=v.color;if(c.a==0.0)discard_fragment();}
#ifdef WF_SCENE
    float3x3 inverseView=transpose(float3x3(fx.view[0].xyz,fx.view[1].xyz,fx.view[2].xyz));
    float3 p=inverseView*(v.sceneEye-fx.view[3].xyz);
    float3 ray=fx.lamp.xyz-p;
    float d2=dot(ray,ray);
    // Metal's framebuffer y coordinate increases downwards.
    float3 normal=cross(dfdy(p),dfdx(p));
    float incidence=max(0.0,dot(normal,ray)*rsqrt(max(1e-16,dot(normal,normal)*d2)));
    float power=fx.lamp.w*incidence*visibility(p,ray,fx)*max(0.0,1.0-d2/fx.localTint.w)/(0.65+d2);
    float3 spill=fx.localTint.rgb*power;
    for(int i=0;i<int(fx.water.z);i++) {
        float3 r=fx.fixtures[i].xyz-p;
        float dist=dot(r,r);
        float facing=max(0.0,dot(normal,r)*rsqrt(max(1e-16,dot(normal,normal)*dist)));
        spill+=fx.fixtureTint[i].rgb*fx.fixtures[i].w*facing*max(0.0,1.0-dist/fx.fixtureTint[i].w)/(1.0+dist);
    }
    spill*=fx.receive.x;
    float3 streakColor=float3(0.0);
    if(fx.receive.x>0.0 && fx.water.x>0.0 && fx.lamp.w>0.0) {
        float3 reflected=reflect(normalize(inverseView*v.sceneEye),float3(0,0,1));
        float ripple=sin(18.0*p.y+fx.water.y+sin(p.x*3.7))+0.5*sin(41.0*p.y-fx.water.y);
        float3 delta=normalize(ray)-reflected;
        float streak=exp(-55.0*dot(delta.xy,delta.xy)-3.0*delta.z*delta.z);
        streakColor=float3(1.0,0.39,0.055)*0.22*streak*max(0.0,ripple)*fx.water.x*fx.lamp.w*visibility(p,ray,fx);
    }
    float3 base=c.rgb*c.rgb;
    if(fx.effect.z>0.0) base*=2.0*bakeMap.sample(smp,v.palette_dark.xy*fx.bakeUV.xy+fx.bakeUV.zw).rgb;
    SceneOut result;
    result.source=float4(base*fx.effect.x,c.a);
    c.rgb=base+result.source.rgb+sqrt(base)*spill+streakColor;
    if(fx.effect.w==3.0) c.rgb=spill;
#ifdef WF_WATERCOLOR
    if (u.wash.x > 0.0 && fx.effect.w != 3.0)
        c.rgb = watercolor(c.rgb, v.surface, v.eye, v.position.xy, u.wash);
#endif
#ifdef WF_STYLE
    if (underwater) {
        result.source.rgb *= transmission;
        c.rgb = mix(u.fog_color*u.fog_color,c.rgb,transmission);
    }
#endif
    result.color=c;
    return result;
#else
#ifdef WF_WATERCOLOR
    if (u.wash.x > 0.0)
        c.rgb = sqrt(watercolor(c.rgb*c.rgb, v.surface, v.eye, v.position.xy, u.wash));
#endif
#ifdef WF_STYLE
    if (underwater) c.rgb = sqrt(mix(u.fog_color*u.fog_color,c.rgb*c.rgb,transmission));
#endif
    return c;
#endif
}

#ifdef WF_SCENE
struct ScreenPoint { float4 pos [[position]]; float2 uv; };
vertex ScreenPoint wf_screen(uint i [[vertex_id]]) {
    ScreenPoint v;
    v.uv=float2((i<<1)&2,i&2);
    v.pos=float4(v.uv*float2(2,-2)+float2(-1,1),0,1);
    return v;
}
constexpr sampler bloomSampler(filter::linear,address::clamp_to_edge);
float3 prefilter(texture2d<float> src, float2 uv, float4 params) {
    float3 c=src.sample(bloomSampler,uv).rgb;
    if(params.w!=0.0) return c;
    float peak=max(c.r,max(c.g,c.b));
    float knee=max(0.0001,params.y);
    float x=clamp(peak-params.x+knee,0.0,2.0*knee);
    return c*max(x*x/(4.0*knee),peak-params.x)/max(peak,0.0001);
}
fragment float4 wf_down(ScreenPoint v [[stage_in]], texture2d<float> src [[texture(0)]],
                        constant float4& params [[buffer(0)]]) {
    float2 d=(0.5+params.z)/float2(src.get_width(),src.get_height());
    float2 r=float2(d.x,-d.y);
    return float4((prefilter(src,v.uv+d,params)+prefilter(src,v.uv-d,params)+
                   prefilter(src,v.uv+r,params)+prefilter(src,v.uv-r,params))*0.25,1);
}
fragment float4 wf_combine(ScreenPoint v [[stage_in]], texture2d<float> src [[texture(0)]],
                           texture2d<float> tight [[texture(1)]], texture2d<float> mid [[texture(2)]],
                           texture2d<float> broad [[texture(3)]], texture2d<float> wide [[texture(4)]],
                           constant float4* params [[buffer(0)]]) {
    int count=int(params[0].w);
    int debugView=int(params[1].x);
    float3 halo=count>0 ? tight.sample(bloomSampler,v.uv).rgb : float3(0);
    if(count>1) halo=mix(halo,mid.sample(bloomSampler,v.uv).rgb,0.65);
    if(count>2) halo=mix(halo,broad.sample(bloomSampler,v.uv).rgb,0.55);
    if(count>3) halo=mix(halo,wide.sample(bloomSampler,v.uv).rgb,0.45);
    float3 base=src.sample(bloomSampler,v.uv).rgb;
    float3 rgb=base*(1.0-params[0].z)+halo*params[0].x;
    if(debugView==1 || debugView==3) rgb=base;
    if(debugView==2) rgb=halo;
    rgb*=params[0].y;
    float3 over=max(rgb-0.8,float3(0));
    return float4(sqrt(min(rgb,float3(0.8))+over/(1.0+5.0*over)),1);
}
#endif
)MSL";

struct Vert
{
    float x, y, z;
    float r, g, b;
    float u, v;
    float nx, ny, nz;
    float opacity;
    float paletteDark[4];
    float paletteLight[3];
};

struct Uniforms
{
    simd::float4x4 mvp;
    simd::float4x4 mv;
    simd::float3   ambient;
    simd::float4   hemisphere;
    int32_t        lighting;
    simd::float4   light_dir[3];
    simd::float4   light_color[3];
    simd::float3   fog_color;
    int32_t        fog;
    float          fog_start;
    float          fog_end;
    int32_t        use_tex;
    int32_t        _pad;
    simd::float4x4 eye_to_world;
    simd::float4   style_absorb;
    simd::float4   wash;
    simd::float4   style_caustic;
};

// ---- matrix helpers (column-major, GL/Metal convention) ---------------------

static void Mat4Identity(float m[16])
{
    std::memset(m, 0, sizeof(float) * 16);
    m[0] = m[5] = m[10] = m[15] = 1.0f;
}

// NOTE (Phase 2 first light): this emits METAL's clip convention, z in [0,1],
// not OpenGL's [-1,1]. It previously used the GL form
//     out[10] = (fz+nz)/(nz-fz);  out[14] = 2*fz*nz/(nz-fz);
// which maps the near half of the frustum to negative z. Metal clips anything
// with z < 0, so with a depth buffer cleared to 1 and a Less test, roughly the
// front half of every scene would have been silently discarded. It could not
// have shown up on iOS: no encoder was ever set there, so Flush() dropped every
// batch before a pixel was rasterised. The plan predicted this exact class of
// bug ("NDC Z range [0,1] on Metal vs [-1,1] on GL") — it was real.
static void Mat4Perspective(float fovDegY, float aspect, float nz, float fz,
                            float out[16])
{
    const float f =
        1.0f / std::tan((fovDegY * 0.5f) * (3.14159265358979323846f / 180.0f));
    std::memset(out, 0, sizeof(float) * 16);
    out[0]  = f / aspect;
    out[5]  = f;
    out[10] = fz / (nz - fz);           // Metal: nz -> 0, fz -> 1
    out[11] = -1.0f;
    out[14] = (fz * nz) / (nz - fz);
}

static void Mat4Multiply(const float a[16], const float b[16], float out[16])
{
    float r[16];
    for (int c = 0; c < 4; ++c)
        for (int rr = 0; rr < 4; ++rr)
            r[c*4+rr] = a[0*4+rr]*b[c*4+0] + a[1*4+rr]*b[c*4+1]
                      + a[2*4+rr]*b[c*4+2] + a[3*4+rr]*b[c*4+3];
    std::memcpy(out, r, sizeof(r));
}

static void Matrix34ToFloat16(const Matrix34& matrix, float out[16])
{
    out[0]  = matrix[0][0].AsFloat();
    out[1]  = matrix[0][1].AsFloat();
    out[2]  = matrix[0][2].AsFloat();
    out[3]  = 0.0f;
    out[4]  = matrix[1][0].AsFloat();
    out[5]  = matrix[1][1].AsFloat();
    out[6]  = matrix[1][2].AsFloat();
    out[7]  = 0.0f;
    out[8]  = matrix[2][0].AsFloat();
    out[9]  = matrix[2][1].AsFloat();
    out[10] = matrix[2][2].AsFloat();
    out[11] = 0.0f;
    out[12] = matrix[3][0].AsFloat();
    out[13] = matrix[3][1].AsFloat();
    out[14] = matrix[3][2].AsFloat();
    out[15] = 1.0f;
}

static simd::float4x4 Float16ToSimd(const float m[16])
{
    return simd::float4x4{
        simd::float4{ m[0],  m[1],  m[2],  m[3]  },
        simd::float4{ m[4],  m[5],  m[6],  m[7]  },
        simd::float4{ m[8],  m[9],  m[10], m[11] },
        simd::float4{ m[12], m[13], m[14], m[15] }
    };
}

// ---- the backend ------------------------------------------------------------

class MetalRendererBackend : public RendererBackend
{
public:
    MetalRendererBackend()
    {
        Mat4Identity(_baseProjection);
        Mat4Identity(_proj);
        Mat4Identity(_mv);
        Mat4Identity(_mvp);
        _ambient[0] = _ambient[1] = _ambient[2] = 0.0f;
        for (int i = 0; i < RB_MAX_LIGHTS; ++i)
        {
            _lightDir[i][0] = _lightDir[i][1] = 0.0f;
            _lightDir[i][2] = 1.0f;
            _lightColor[i][0] = _lightColor[i][1] = _lightColor[i][2] = 0.0f;
        }
    }

    void SetProjection(float fovDegY, float aspect,
                       float nearZ, float farZ) override
    {
        Flush();
        Mat4Perspective(fovDegY, aspect, nearZ, farZ, _proj);
        std::memcpy(_baseProjection, _proj, sizeof(_proj));
        _mvpDirty = true;
    }

    void SetScreenDrift(const wfview::DriftFrame& frame) override
    {
        Flush();
        std::memcpy(_proj, _baseProjection, sizeof(_proj));
        if (frame.active()) frame.apply(_proj);
        _mvpDirty = true;
    }

    void SetModelView(const Matrix34& m) override
    {
        Flush();
        Matrix34ToFloat16(m, _mv);
        _mvpDirty = true;
    }

    void ResetModelView() override
    {
        Flush();
        Mat4Identity(_mv);
        _mvpDirty = true;
    }

    void SetAmbient(float r, float g, float b) override
    {
        Flush();
        _ambient[0] = r; _ambient[1] = g; _ambient[2] = b;
    }

    void SetDirLight(int index,
                     float dirX, float dirY, float dirZ,
                     float r, float g, float b) override
    {
        if (index < 0 || index >= RB_MAX_LIGHTS) return;
        Flush();
        const float ex = _mv[0]*dirX + _mv[4]*dirY + _mv[8]*dirZ;
        const float ey = _mv[1]*dirX + _mv[5]*dirY + _mv[9]*dirZ;
        const float ez = _mv[2]*dirX + _mv[6]*dirY + _mv[10]*dirZ;
        const float len = std::sqrt(ex*ex + ey*ey + ez*ez);
        const float inv = (len > 1e-6f) ? (1.0f / len) : 1.0f;
        _lightDir[index][0] = ex * inv;
        _lightDir[index][1] = ey * inv;
        _lightDir[index][2] = ez * inv;
        _lightColor[index][0] = r;
        _lightColor[index][1] = g;
        _lightColor[index][2] = b;
    }

    void SetLightingEnabled(bool enabled) override
    {
        Flush();
        _lightingEnabled = enabled;
    }

    void SetFog(float r, float g, float b,
                float start, float end) override
    {
        Flush();
        _fogColor[0] = r; _fogColor[1] = g; _fogColor[2] = b;
        _fogStart = start; _fogEnd = end;
    }

    void SetTextureModulation(bool enabled) override
    {
        if (_modulateTexture == enabled) return;
        Flush();
        _modulateTexture = enabled;
    }

    void SetTexturePalette(bool e,unsigned dark,unsigned light) override
    {
        // Per-vertex endpoints preserve batching through sorted fish fins.
        _paletteEnabled=e;_paletteDark=dark;_paletteLight=light;
    }
    void SetIndexedPalette(bool enabled) override
    {
        if (_indexedPaletteEnabled != enabled) Flush();
        _indexedPaletteEnabled = enabled;
    }
    bool SupportsPaintedSky() const override
    {
        // A failed SKYI compile must leave the director on its prelit domes.
        return PaintPipeline(true) != nil;
    }
    void SetPaintedSky(float hour, float relief, float stars) override
    {
        Flush();
        _sky.update(hour, relief, stars);
    }
    void SetMaterialShader(const wfshader::Binding& shader) override
    {
        if (shader == _shader) return;
        Flush();
        _shader = shader;
        // METL has no program here yet. Report it once and draw the ordinary surface with the base picture.
        if (shader.code == wfshader::METL) RendererBackend::SetMaterialShader(shader);
    }
    void SetClearColor(float r, float g, float b) override
    {
        sClearColor = MTLClearColorMake(r, g, b, 1.0);
    }
    // The matte pass (Level::RenderMeshMattes): every pixel sits at the far end of the
    // depth range and passes only where nothing solid was drawn; no depth writes.
    void SetMattePass(bool on) override
    {
        if (_mattePass == on) return;
        Flush();
        _mattePass = on;
        if (!_encoder) return;
        MTLViewport vp = sFrameViewport;
        if (on) vp.znear = 1.0;
        [_encoder setViewport:vp];
    }
    bool MattePass() const override { return _mattePass; }
    void SetOpacity(float opacity) override
    {
        if (_opacity == opacity) return;
        if ((_opacity < 1.0f) != (opacity < 1.0f)) Flush();
        _opacity = opacity;
    }

    void SetAlphaCutout(bool enabled) override
    {
        if (_alphaCutout == enabled) return;
        Flush();
        _alphaCutout = enabled;
    }

    void SetFogEnabled(bool enabled) override
    {
        Flush();
        _fogEnabled = enabled;
    }

    void SetStyleShading(const RBStyleShading& style) override
    {
        if (!RBStyleShadingActive(style) && !RBStyleShadingActive(_style) &&
            !style.watercolor.wash && !_style.watercolor.wash) return;
        Flush();
        _style = style;
    }

    void DrawTriangle(const RBVertex& v0,
                      const RBVertex& v1,
                      const RBVertex& v2,
                      float nx, float ny, float nz,
                      const PixelMap* texture,
                      bool cullExempt,
                      bool prelit) override
    {
        // Software backface cull — mirrors backend_modern.cc. Cull from the
        // object-space face normal + model->eye _mv (winding-independent): a face
        // points away when dot(Ne, Pe) > 0 in eye space. DOUBLE_SIDED/matte pass
        // cullExempt=true. ON BY DEFAULT since 2026-09-21; WF_CULL=0 opts OUT —
        // see the long note in backend_modern.cc::DrawTriangle for why, and for
        // the per-level evidence that the flip is a no-op on shipped content.
        // That evidence is GL-only: the sweep behind the flip cannot be run on
        // this path (no macOS host here), so this mirror stays unverified.
        static const bool cullEnabled = []() {
            const char* e = getenv("WF_CULL");
            return !e || atoi(e) != 0;   // default ON; opt out with WF_CULL=0
        }();
        if (cullEnabled && !cullExempt)
        {
            const float nex = _mv[0]*nx + _mv[4]*ny + _mv[8]*nz;
            const float ney = _mv[1]*nx + _mv[5]*ny + _mv[9]*nz;
            const float nez = _mv[2]*nx + _mv[6]*ny + _mv[10]*nz;
            const float cx = (v0.x + v1.x + v2.x) * (1.0f / 3.0f);
            const float cy = (v0.y + v1.y + v2.y) * (1.0f / 3.0f);
            const float cz = (v0.z + v1.z + v2.z) * (1.0f / 3.0f);
            const float pex = _mv[0]*cx + _mv[4]*cy + _mv[8]*cz  + _mv[12];
            const float pey = _mv[1]*cx + _mv[5]*cy + _mv[9]*cz  + _mv[13];
            const float pez = _mv[2]*cx + _mv[6]*cy + _mv[10]*cz + _mv[14];
            if (nex*pex + ney*pey + nez*pez > 0.0f)
                return;
        }

        // Batch key = (texture, prelit) — mirrors backend_modern.cc. A
        // LIGHTING_PRELIT run is drawn with u.lighting cleared, which is
        // per-draw state, so a change breaks the batch like a texture change.
        if ((texture != _curTexture || prelit != _curPrelit) && !_cpu.empty())
            Flush();
        _curTexture = texture;
        _curPrelit  = prelit;

        Vert tri[3];
        Pack(tri[0], v0, nx, ny, nz);
        Pack(tri[1], v1, nx, ny, nz);
        Pack(tri[2], v2, nx, ny, nz);
        _cpu.push_back(tri[0]);
        _cpu.push_back(tri[1]);
        _cpu.push_back(tri[2]);
        ++_trianglesThisFrame;
    }

    void DrawOverlay(const PhonepadRect* rects, int count, int width, int height) override
    {
        if (width <= 0 || height <= 0 || count <= 0) return;
        Flush();
        float projection[16], modelview[16];
        std::memcpy(projection, _proj, sizeof(_proj));
        std::memcpy(modelview, _mv, sizeof(_mv));
        const bool lighting = _lightingEnabled, fog = _fogEnabled;
        const float opacity = _opacity;
        Mat4Identity(_proj);
        Mat4Identity(_mv);
        _mvpDirty = true;
        _lightingEnabled = _fogEnabled = false;
        _overlay = true;
        for (int i = 0; i < count; ++i)
        {
            const PhonepadRect& r = rects[i];
            SetOpacity(float(r.rgba & 255) / 255.0f);
            const float red = float((r.rgba >> 24) & 255) / 255.0f;
            const float green = float((r.rgba >> 16) & 255) / 255.0f;
            const float blue = float((r.rgba >> 8) & 255) / 255.0f;
            const float left = 2.0f * r.x0 / width - 1.0f;
            const float right = 2.0f * r.x1 / width - 1.0f;
            const float top = 1.0f - 2.0f * r.y0 / height;
            const float bottom = 1.0f - 2.0f * r.y1 / height;
            const RBVertex a{left, top, 0, red, green, blue, 0, 0};
            const RBVertex b{right, top, 0, red, green, blue, 0, 0};
            const RBVertex c{right, bottom, 0, red, green, blue, 0, 0};
            const RBVertex d{left, bottom, 0, red, green, blue, 0, 0};
            DrawTriangle(a, b, c, 0, 0, 1, NULL, true, true);
            DrawTriangle(a, c, d, 0, 0, 1, NULL, true, true);
        }
        Flush();
        std::memcpy(_proj, projection, sizeof(_proj));
        std::memcpy(_mv, modelview, sizeof(_mv));
        _mvpDirty = true;
        _lightingEnabled = lighting;
        _fogEnabled = fog;
        _opacity = opacity;
        _overlay = false;
    }

    bool BitmapTextSupported() const override { return true; }
    void CaptureTextView() override { std::memcpy(_textView,_mv,sizeof(_mv)); std::memcpy(_textProj,_proj,sizeof(_proj)); _textCaptured=true; }
    bool CameraMatrices(float* view,float* proj) const override
    { if(!_textCaptured)return false; std::memcpy(view,_textView,sizeof(_textView)); std::memcpy(proj,_textProj,sizeof(_textProj)); return true; }
    bool ProjectTextAnchor(float x,float y,float z,int width,int height,float& px,float& py,float& depth) const override
    {
        float view[4],clip[4];const float point[4]={x,y,z,1};
        for(int r=0;r<4;++r){view[r]=0;for(int c=0;c<4;++c)view[r]+=_textView[c*4+r]*point[c];}
        for(int r=0;r<4;++r){clip[r]=0;for(int c=0;c<4;++c)clip[r]+=_proj[c*4+r]*view[c];}
        if(clip[3]<=0)return false;float nx=clip[0]/clip[3],ny=clip[1]/clip[3];depth=clip[2]/clip[3];
        if(depth<0||depth>1||nx < -1||nx>1||ny < -1||ny>1)return false;
        px=std::floor((nx+1)*width*.5f+.5f);py=std::floor((1-ny)*height*.5f+.5f);return true;
    }
    void DrawGlyphs(const bitmaptext::Quad* quads,int count,int width,int height,RBTextureHandle texture,
                    bool testDepth,float anchorX,float anchorY,float anchorDepth) override
    { DrawBitmap(quads,count,width,height,texture,testDepth,anchorX,anchorY,anchorDepth,false); }
    void DrawImage(const bitmaptext::Quad* quad,int width,int height,RBTextureHandle texture) override
    { DrawBitmap(quad,1,width,height,texture,false,0,0,0,true); }
    void DrawBitmap(const bitmaptext::Quad* quads,int count,int width,int height,RBTextureHandle texture,
                    bool testDepth,float anchorX,float anchorY,float anchorDepth,bool image)
    {
        if(!texture||count<=0||width<=0||height<=0)return;Flush();
        float projection[16],modelview[16];std::memcpy(projection,_proj,sizeof(_proj));std::memcpy(modelview,_mv,sizeof(_mv));
        const bool lighting=_lightingEnabled,fog=_fogEnabled,overlay=_overlay,palette=_paletteEnabled,indexedPalette=_indexedPaletteEnabled;
        const float opacity=_opacity;Mat4Identity(_proj);Mat4Identity(_mv);_mvpDirty=true;
        _lightingEnabled=_fogEnabled=_paletteEnabled=_indexedPaletteEnabled=false;_overlay=!testDepth;_bitmapPass=true;_bitmapImage=image;_bitmapHandle=texture;
        for(int i=0;i<count;++i){const auto& q=quads[i];_opacity=float(q.rgba&255)/255;
            float r=float(q.rgba>>24)/255,g=float((q.rgba>>16)&255)/255,b=float((q.rgba>>8)&255)/255;
            float left=2*(q.x0+anchorX)/width-1,right=2*(q.x1+anchorX)/width-1,top=1-2*(q.y0+anchorY)/height,bottom=1-2*(q.y1+anchorY)/height;
            RBVertex a{left,top,anchorDepth,r,g,b,q.u0,q.v0},v{right,top,anchorDepth,r,g,b,q.u1,q.v0},c{right,bottom,anchorDepth,r,g,b,q.u1,q.v1},d{left,bottom,anchorDepth,r,g,b,q.u0,q.v1};
            DrawTriangle(a,v,c,0,0,1,NULL,true,true);DrawTriangle(a,c,d,0,0,1,NULL,true,true);
            if(i%256==255)Flush();
        }
        Flush();_bitmapPass=false;_bitmapImage=false;_bitmapHandle=NULL;std::memcpy(_proj,projection,sizeof(_proj));std::memcpy(_mv,modelview,sizeof(_mv));
        _mvpDirty=true;_lightingEnabled=lighting;_fogEnabled=fog;_overlay=overlay;_paletteEnabled=palette;_indexedPaletteEnabled=indexedPalette;_opacity=opacity;
    }

    void EndFrame() override
    {
        Flush();
        ++_renderedFrames;
        _trianglesLastFrame = _trianglesThisFrame;
        _trianglesTotal    += _trianglesThisFrame;
        _trianglesThisFrame = 0;
    }

    // Phase 2C: MetalView's CADisplayLink callback calls SetCurrentEncoder
    // with the frame's MTLRenderCommandEncoder before invoking the engine
    // frame loop, then EndEncoding after EndFrame.
    void SetCurrentEncoder(id<MTLRenderCommandEncoder> encoder, id<MTLCommandBuffer> cmd,
                           MTLRenderPassDescriptor* pass)
    {
        _encoder = encoder;
        _frameCommand = cmd;
        _framePass = pass;
    }

    void EndEncoding()
    {
        [_encoder endEncoding];
        _encoder = nil;
        _frameCommand = nil;
        _framePass = nil;
        _sceneActive = false;
    }

    void BeginLighting(const RBLighting& fx) override
    {
        if (!_encoder || !fx.levels || _sceneFailed) return;
        if (!fx.debug && !fx.baked && !fx.intensity && !fx.light[3] && !fx.power &&
            !fx.fixtureCount && fx.exposure == 1.f) return;
        Flush();
        const NSUInteger divisor = std::max(1,std::min(3,fx.divisor));
        const NSUInteger w = std::max<NSUInteger>(1,NSUInteger(sFrameViewport.width)/divisor);
        const NSUInteger h = std::max<NSUInteger>(1,NSUInteger(sFrameViewport.height)/divisor);
        const int levels = std::max(1,std::min(4,fx.levels));
        if (!PrepareScenePipelines() || !PrepareTargets(w,h,levels)) {
            _sceneFailed = true;
            NSLog(@"wf_game: Metal lighting unavailable, using ordinary materials");
            return;
        }
        _fx = fx;
        _originalViewport = sFrameViewport;
        MTLRenderPassDescriptor* rp = [MTLRenderPassDescriptor renderPassDescriptor];
        for (int i=0;i<2;i++) {
            rp.colorAttachments[i].texture = _targets[i];
            rp.colorAttachments[i].loadAction = MTLLoadActionClear;
            rp.colorAttachments[i].clearColor = i ? MTLClearColorMake(0,0,0,0) : sClearColor;
            rp.colorAttachments[i].storeAction = MTLStoreActionStore;
        }
        rp.depthAttachment.texture = _targets[2];
        rp.depthAttachment.loadAction = MTLLoadActionClear;
        rp.depthAttachment.clearDepth = 1;
        rp.depthAttachment.storeAction = MTLStoreActionDontCare;
        [_encoder endEncoding];
        _encoder = [_frameCommand renderCommandEncoderWithDescriptor:rp];
        sFrameViewport = MTLViewport{0,0,double(w),double(h),0,1};
        _sceneActive = true;
    }

    void ResolveLighting() override
    {
        if (!_sceneActive) return;
        Flush();
        [_encoder endEncoding];
        _sceneActive = false;
        sFrameViewport = _originalViewport;
        const int count = (_fx.intensity>0 || _fx.debug==2) ? _levels : 0;
        id<MTLTexture> input = _targets[_fx.sceneBloom ? 0 : 1];
        for (int i=0;i<count;++i) {
            MTLRenderPassDescriptor* rp = [MTLRenderPassDescriptor renderPassDescriptor];
            rp.colorAttachments[0].texture = _targets[3+i];
            rp.colorAttachments[0].loadAction = MTLLoadActionDontCare;
            rp.colorAttachments[0].storeAction = MTLStoreActionStore;
            _encoder = [_frameCommand renderCommandEncoderWithDescriptor:rp];
            [_encoder setRenderPipelineState:_downsample];
            simd::float4 params{_fx.threshold,_fx.knee*_fx.threshold,
                                _fx.radius*(_fx.divisor>1 ? .55f : 1.f),float(i)};
            [_encoder setFragmentBytes:&params length:sizeof(params) atIndex:0];
            [_encoder setFragmentTexture:input atIndex:0];
            [_encoder drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
            [_encoder endEncoding];
            input = _targets[3+i];
        }
        // Keep this encoder live for the native-resolution HUD and the frame owner.
        _encoder = [_frameCommand renderCommandEncoderWithDescriptor:_framePass];
        [_encoder setViewport:sFrameViewport];
        [_encoder setRenderPipelineState:_combine];
        const float weight = _fx.conserve ? std::min(1.f,_fx.intensity) : _fx.intensity;
        const simd::float4 params[] = {{weight,_fx.exposure,_fx.conserve ? weight : 0.f,float(count)},
                                       {float(_fx.debug),0,0,0}};
        [_encoder setFragmentBytes:params length:sizeof(params) atIndex:0];
        [_encoder setFragmentTexture:_targets[_fx.debug==1 ? 1 : 0] atIndex:0];
        for(int i=0;i<4;i++)
            [_encoder setFragmentTexture:_targets[3+std::min(i,_levels-1)] atIndex:1+i];
        [_encoder drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
    }

    void ReleaseLighting() override
    {
        for (auto& target : _targets) {
#if !__has_feature(objc_arc)
            [target release];
#endif
            target = nil;
        }
        _levels = 0;
    }

    // ---- textures (Phase 3, D4/O3) -----------------------------------------
    RBTextureHandle CreateTexture(int width, int height,
                                  RBTextureFormat format,
                                  const void* pixels) override
    {
        if (!EnsureInited() || width <= 0 || height <= 0 || !pixels)
            return NULL;
        // RB_TEX_RGB5 is the SIXTEEN_BIT_VRAM path, which feeds 3 bytes/texel.
        // Metal has no 24-bit format, and this build does not use it, so refuse
        // loudly rather than silently sample garbage if it is ever switched on.
        if (format != RB_TEX_RGBA8 && format != RB_TEX_COVERAGE8 && format != RB_TEX_RGBA5551) {
            NSLog(@"wf_game: MetalBackend: RB_TEX_RGB5 not implemented");
            return NULL;
        }

        MTLTextureDescriptor* td = [MTLTextureDescriptor
            texture2DDescriptorWithPixelFormat:(format==RB_TEX_COVERAGE8?MTLPixelFormatR8Unorm:MTLPixelFormatRGBA8Unorm)
                                         width:(NSUInteger)width
                                        height:(NSUInteger)height
                                     mipmapped:NO];
        td.usage       = MTLTextureUsageShaderRead;
#if TARGET_OS_IOS
        td.storageMode = MTLStorageModeShared;    // iOS has no MTLStorageModeManaged (macOS only)
#else
        td.storageMode = MTLStorageModeManaged;
#endif
        id<MTLTexture> tex = [_device newTextureWithDescriptor:td];
        if (!tex) {
            NSLog(@"wf_game: MetalBackend: texture %dx%d alloc failed", width, height);
            return NULL;
        }
        [tex replaceRegion:MTLRegionMake2D(0, 0, (NSUInteger)width, (NSUInteger)height)
               mipmapLevel:0
                 withBytes:pixels
               bytesPerRow:(NSUInteger)width * (format==RB_TEX_COVERAGE8?1:4)];

        // +1 from `new...`, handed to the caller. PixelMap owns it from here and
        // releases it through DestroyTexture; TexToHandle balances that
        // ownership across the opaque-handle boundary under either ARC or MRR.
        return TexToHandle(tex);
    }

    void DestroyTexture(RBTextureHandle handle) override
    {
        ReleaseTexHandle(handle);
    }

    bool UpdateTextureRGBA8(RBTextureHandle handle, int /*textureHeight*/, int x, int y, int width, int height,
                            const unsigned char* pixels) override
    {
        if (!handle || !pixels || x < 0 || y < 0 || width <= 0 || height <= 0)
            return false;
        id<MTLTexture> texture = HandleToTex(handle);
        if (!texture || texture.pixelFormat != MTLPixelFormatRGBA8Unorm ||
            x + width > (int)texture.width || y + height > (int)texture.height)
            return false;
        [texture replaceRegion:MTLRegionMake2D((NSUInteger)x, (NSUInteger)y,
                                               (NSUInteger)width, (NSUInteger)height)
                   mipmapLevel:0
                      withBytes:pixels
                    bytesPerRow:(NSUInteger)width * 4];
        return true;
    }

    // ---- offscreen support (Phase 2) ---------------------------------------
    // The wf_metal:: free functions below are the public face of this; these
    // are the accessors they need. LazyInitPublic exists so the offscreen path
    // can create the device/queue/pipeline BEFORE any draw call, rather than on
    // the first Flush the way the iOS path did.
    bool EnsureInited()          { LazyInit(); return _inited; }
    id<MTLDevice>       Device() { return _device; }
    id<MTLCommandQueue> Queue()  { return _queue;  }

    unsigned long RenderedFrames()   const { return _renderedFrames; }
    unsigned long TrianglesLast()    const { return _trianglesLastFrame; }
    unsigned long TrianglesRunning() const { return _trianglesTotal; }

private:
    friend struct OffscreenTarget;

    id<MTLCommandBuffer> _frameCommand = nil;
    MTLRenderPassDescriptor* _framePass = nil;
    MTLViewport _originalViewport = {};
    RBLighting _fx;
    bool _sceneActive = false, _sceneFailed = false;
    int _levels = 0;
    id<MTLTexture> _targets[7] = {}; // colour, emission, depth, up to four blur levels
    id<MTLRenderPipelineState> _sceneOpaque = nil, _sceneBlend = nil;
    id<MTLRenderPipelineState> _wetOpaque = nil, _wetBlend = nil;
    id<MTLRenderPipelineState> _downsample = nil, _combine = nil;

    bool PrepareTargets(NSUInteger width, NSUInteger height, int levels)
    {
        if (_levels==levels && _targets[0].width==width && _targets[0].height==height)
            return true;
        ReleaseLighting();
        for (int i=0;i<3+levels;++i) {
            const bool depth = i==2;
            const int shift = std::max(0,i-2);
            MTLTextureDescriptor* td = [MTLTextureDescriptor
                texture2DDescriptorWithPixelFormat:(depth ? kDepthFormat : MTLPixelFormatRGBA16Float)
                width:std::max<NSUInteger>(1,width>>shift) height:std::max<NSUInteger>(1,height>>shift)
                mipmapped:NO];
            td.usage = depth ? MTLTextureUsageRenderTarget : (MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead);
            td.storageMode = MTLStorageModePrivate;
            _targets[i] = [_device newTextureWithDescriptor:td];
            if (!_targets[i]) {
                ReleaseLighting();
                return false;
            }
        }
        _levels = levels;
        return true;
    }

    bool PrepareScenePipelines()
    {
        if (_combine) return true;
        NSError* err = nil;
        MTLCompileOptions* opt = [[MTLCompileOptions alloc] init];
        opt.preprocessorMacros = @{@"WF_SCENE": @1, @"WF_PHONG": @1, @"WF_WATERCOLOR": @1, @"WF_INDEXED_PALETTE": @1};
        id<MTLLibrary> lib = [_device newLibraryWithSource:[NSString stringWithUTF8String:kMSL]
                                                   options:opt error:&err];
        auto make = [&](NSString* vertex, NSString* fragment, bool scene, bool blend, bool combine) {
            MTLRenderPipelineDescriptor* pd = [[MTLRenderPipelineDescriptor alloc] init];
            id<MTLFunction> vs = [lib newFunctionWithName:vertex];
            id<MTLFunction> fs = [lib newFunctionWithName:fragment];
            pd.vertexFunction = vs;
            pd.fragmentFunction = fs;
            if (scene) pd.vertexDescriptor = _vertexDescriptor;
            if (scene || combine) pd.depthAttachmentPixelFormat = kDepthFormat;
            for (int i=0;i<(scene ? 2 : 1);++i) {
                auto attachment = pd.colorAttachments[i];
                attachment.pixelFormat = combine ? MTLPixelFormatBGRA8Unorm : MTLPixelFormatRGBA16Float;
                if (blend) {
                    attachment.blendingEnabled = YES;
                    attachment.sourceRGBBlendFactor = MTLBlendFactorSourceAlpha;
                    attachment.destinationRGBBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
                    attachment.destinationAlphaBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
                }
            }
            id<MTLRenderPipelineState> state = vs && fs
                ? [_device newRenderPipelineStateWithDescriptor:pd error:&err] : nil;
#if !__has_feature(objc_arc)
            [vs release]; [fs release]; [pd release];
#endif
            return state;
        };
        if (lib) _sceneOpaque = make(@"wf_vs",@"wf_fs",true,false,false);
        if (_sceneOpaque) _sceneBlend = make(@"wf_vs",@"wf_fs",true,true,false);
        if (_sceneBlend) _downsample = make(@"wf_screen",@"wf_down",false,false,false);
        if (_downsample) _combine = make(@"wf_screen",@"wf_combine",false,false,true);
        if (_combine) {
#if !__has_feature(objc_arc)
            [lib release];
#endif
            opt.preprocessorMacros = @{@"WF_SCENE": @1, @"WF_STYLE": @1, @"WF_PHONG": @1,
                                       @"WF_WATERCOLOR": @1, @"WF_INDEXED_PALETTE": @1};
            lib = [_device newLibraryWithSource:[NSString stringWithUTF8String:kMSL] options:opt error:&err];
            if (lib) _wetOpaque = make(@"wf_vs",@"wf_fs",true,false,false);
            if (_wetOpaque) _wetBlend = make(@"wf_vs",@"wf_fs",true,true,false);
            if (!_wetBlend) NSLog(@"wf_game: using dry scene lighting, water pipeline failed: %@",err);
        }
#if !__has_feature(objc_arc)
        [lib release]; [opt release];
#endif
        if (!_combine) NSLog(@"wf_game: lighting pipeline failed: %@",err);
        return _combine != nil;
    }

    void BindScene()
    {
        const bool translucent = _bitmapPass || _opacity < 1.f;
        const bool wet = RBStyleShadingActive(_style) && _wetBlend;
        [_encoder setRenderPipelineState:(wet ? (translucent ? _wetBlend : _wetOpaque)
                                               : (translucent ? _sceneBlend : _sceneOpaque))];
        RBTextureHandle map = _fx.baked && _shader.code==wfshader::LMAP && _shader.relief
            ? _shader.relief->GetTextureHandle() : nullptr;
        struct SceneParams {
            simd::float4x4 view;
            simd::float4 lamp, effect, bakeUV, water, boxMin, boxMax, fixtures[8], localTint, fixtureTint[8], receive;
        } params = {};
        params.view = Float16ToSimd(_textView);
        std::memcpy(&params.lamp,_fx.light,sizeof(_fx.light));
        params.effect = simd::float4{_shader.code==wfshader::EMIS ? _shader.strength*_fx.power : 0.f,
                                     _fx.shadow ? 1.f : 0.f,map ? 1.f : 0.f,float(_fx.debug)};
        params.bakeUV = simd::float4{_shader.scaleU,_shader.scaleV,_shader.offsetU,_shader.offsetV};
        params.water = simd::float4{_shader.code==wfshader::WATR ? _fx.reflection : 0.f,
                                    _fx.phase,float(_fx.fixtureCount),_alphaCutout && !_bitmapPass ? 1.f : 0.f};
        std::memcpy(&params.boxMin,_fx.blockerMin,sizeof(_fx.blockerMin));
        std::memcpy(&params.boxMax,_fx.blockerMax,sizeof(_fx.blockerMax));
        std::memcpy(params.fixtures,_fx.fixtures,sizeof(_fx.fixtures));
        std::memcpy(&params.localTint,_fx.localTint,sizeof(_fx.localTint));
        std::memcpy(params.fixtureTint,_fx.fixtureTint,sizeof(_fx.fixtureTint));
        params.receive.x = _shader.receiveLocal ? 1.f : 0.f;
        [_encoder setFragmentBytes:&params length:sizeof(params) atIndex:3];
        [_encoder setFragmentTexture:(map ? HandleToTex(map) : _whiteTexture) atIndex:2];
        if (!_indexedPaletteEnabled) [_encoder setFragmentTexture:_whiteTexture atIndex:1];
    }

    id<MTLDevice>              _device          = nil;
    id<MTLCommandQueue>        _queue           = nil;
    id<MTLRenderPipelineState> _pipeline        = nil;
    id<MTLRenderPipelineState> _blendPipeline = nil;
    // The same pair compiled with WF_STYLE, bound only while style shading is
    // active, so a level with every style field at 0 runs the pre-style program.
    id<MTLRenderPipelineState> _stylePipeline      = nil;
    id<MTLRenderPipelineState> _styleBlendPipeline = nil;
    id<MTLRenderPipelineState> _indexedPipeline = nil;
    id<MTLRenderPipelineState> _indexedBlendPipeline = nil;
    id<MTLRenderPipelineState> _indexedStylePipeline = nil;
    id<MTLRenderPipelineState> _indexedStyleBlendPipeline = nil;
    // ALPHA_CUTOUT materials, compiled with WF_CUTOUT on first use and indexed
    // [indexed palette][style][blend], so every other batch keeps its program.
    id<MTLRenderPipelineState> _cutoutPipelines[2][2][2] = {};
    MTLVertexDescriptor* _vertexDescriptor = nil;
    id<MTLDepthStencilState> _blendDepth = nil;
    id<MTLDepthStencilState> _overlayDepth = nil;
    id<MTLDepthStencilState> _matteDepth = nil;
    bool _overlay = false;
    bool _mattePass = false;
    wfshader::Binding _shader;
    wfshader::PaintedSky _sky;
    mutable id<MTLRenderPipelineState> _paintPipelines[2] = {};
    mutable bool _paintAttempted[2] = {};
    bool _paintReported[2] = {};
    bool _bitmapPass=false, _bitmapImage=false;
    RBTextureHandle _bitmapHandle=NULL;
    float _textView[16]={};
    float _textProj[16]={};
    bool _textCaptured=false;
    id<MTLSamplerState> _glyphSampler=nil;
    float _opacity = 1.0f;
    bool _modulateTexture = false;
    bool _alphaCutout = false;
    bool _paletteEnabled=false; unsigned _paletteDark=0,_paletteLight=0xffffff;
    bool _indexedPaletteEnabled=false;
    RBTextureHandle _indexedPaletteTexture=nullptr;
    std::uint64_t _indexedPaletteRevision=0;
    id<MTLDepthStencilState>   _depthState      = nil;
    id<MTLRenderCommandEncoder> _encoder        = nil;
    id<MTLSamplerState>        _sampler         = nil;
    id<MTLTexture>             _whiteTexture    = nil;
    RBTextureHandle            _boundTexture    = NULL;
    bool                       _inited          = false;

    // Phase 1 measured 1563 triangles/frame against the headless backend; these
    // keep that number comparable now that Metal has replaced it.
    unsigned long _trianglesThisFrame = 0;
    unsigned long _trianglesLastFrame = 0;
    unsigned long _trianglesTotal     = 0;
    unsigned long _renderedFrames     = 0;

    float _proj[16], _baseProjection[16];
    float _mv[16];
    float _mvp[16];
    bool  _mvpDirty  = true;

    bool  _lightingEnabled = false;
    float _ambient[3];
    float _lightDir  [RB_MAX_LIGHTS][3];
    float _lightColor[RB_MAX_LIGHTS][3];

    bool  _fogEnabled = false;
    float _fogColor[3] = { 0.0f, 0.0f, 0.0f };
    float _fogStart = 1.0f;
    float _fogEnd   = 1000.0f;
    RBStyleShading _style = {};

    const PixelMap* _curTexture = nullptr;
    // Whether the triangles pending in _cpu came from a LIGHTING_PRELIT
    // material. Part of the batch key alongside _curTexture.
    bool  _curPrelit = false;
    std::vector<Vert> _cpu;

    void Pack(Vert& dst, const RBVertex& v,
                     float nx, float ny, float nz)
    {
        dst.x = v.x; dst.y = v.y; dst.z = v.z;
        dst.r = v.r; dst.g = v.g; dst.b = v.b;
        dst.u = v.u; dst.v = v.v;
        v.ShadingNormal(nx, ny, nz);
        dst.nx = nx; dst.ny = ny; dst.nz = nz;
        dst.opacity = _opacity;
        for (int i=0;i<3;++i) {
            const int shift=16-8*i;
            dst.paletteDark[i]=float((_paletteDark>>shift)&255)/255.f;
            dst.paletteLight[i]=float((_paletteLight>>shift)&255)/255.f;
        }
        dst.paletteDark[3]=_paletteEnabled ? 1.f : 0.f;
        if (!_paletteEnabled && _sceneActive) {
            dst.paletteDark[0]=float(v.uv2 & 65535)/65535.f;
            dst.paletteDark[1]=float(v.uv2 >> 16)/65535.f;
        }
    }

    void LazyInit()
    {
        if (_inited) return;

        _device = MTLCreateSystemDefaultDevice();
        if (!_device) {
            NSLog(@"wf_game: MetalBackend: MTLCreateSystemDefaultDevice nil");
            return;
        }

        NSError* err = nil;
        NSString* src = [NSString stringWithUTF8String:kMSL];
        id<MTLLibrary> lib = [_device newLibraryWithSource:src
                                                   options:nil
                                                     error:&err];
        if (!lib) {
            NSLog(@"wf_game: MetalBackend shader compile failed: %@", err);
            return;
        }
        MTLCompileOptions* styleOptions = [[MTLCompileOptions alloc] init];
        styleOptions.preprocessorMacros = @{ @"WF_STYLE": @1, @"WF_PHONG": @1, @"WF_WATERCOLOR": @1 };
        id<MTLLibrary> styleLib = [_device newLibraryWithSource:src
                                                        options:styleOptions
                                                          error:&err];
        if (!styleLib) {
            NSLog(@"wf_game: MetalBackend style shader compile failed: %@", err);
            return;
        }
        id<MTLFunction> vs = [lib newFunctionWithName:@"wf_vs"];
        id<MTLFunction> fs = [lib newFunctionWithName:@"wf_fs"];

        MTLVertexDescriptor* vd = [[MTLVertexDescriptor alloc] init];
        _vertexDescriptor = vd;
        // attribute 0: pos (float3)
        vd.attributes[0].format      = MTLVertexFormatFloat3;
        vd.attributes[0].offset      = offsetof(Vert, x);
        vd.attributes[0].bufferIndex = 0;
        // attribute 1: color (float3)
        vd.attributes[1].format      = MTLVertexFormatFloat3;
        vd.attributes[1].offset      = offsetof(Vert, r);
        vd.attributes[1].bufferIndex = 0;
        // attribute 2: uv (float2)
        vd.attributes[2].format      = MTLVertexFormatFloat2;
        vd.attributes[2].offset      = offsetof(Vert, u);
        vd.attributes[2].bufferIndex = 0;
        // attribute 3: normal (float3)
        vd.attributes[3].format      = MTLVertexFormatFloat3;
        vd.attributes[3].offset      = offsetof(Vert, nx);
        vd.attributes[3].bufferIndex = 0;
        vd.attributes[4].format      = MTLVertexFormatFloat;
        vd.attributes[4].offset      = offsetof(Vert, opacity);
        vd.attributes[4].bufferIndex = 0;
        vd.attributes[5].format      = MTLVertexFormatFloat4;
        vd.attributes[5].offset      = offsetof(Vert, paletteDark);
        vd.attributes[5].bufferIndex = 0;
        vd.attributes[6].format      = MTLVertexFormatFloat3;
        vd.attributes[6].offset      = offsetof(Vert, paletteLight);
        vd.attributes[6].bufferIndex = 0;
        vd.layouts[0].stride         = sizeof(Vert);
        vd.layouts[0].stepFunction   = MTLVertexStepFunctionPerVertex;

        MTLRenderPipelineDescriptor* pd =
            [[MTLRenderPipelineDescriptor alloc] init];
        pd.vertexFunction                  = vs;
        pd.fragmentFunction                = fs;
        pd.vertexDescriptor                = vd;
        pd.colorAttachments[0].pixelFormat = MTLPixelFormatBGRA8Unorm;
        // Depth (Phase 2). Must match the depth texture's format and the
        // render pass descriptor, or pipeline creation fails at runtime.
        pd.depthAttachmentPixelFormat      = kDepthFormat;

        _pipeline = [_device newRenderPipelineStateWithDescriptor:pd
                                                            error:&err];
        if (!_pipeline) {
            NSLog(@"wf_game: MetalBackend pipeline create failed: %@", err);
            return;
        }
        pd.vertexFunction   = [styleLib newFunctionWithName:@"wf_vs"];
        pd.fragmentFunction = [styleLib newFunctionWithName:@"wf_fs"];
        _stylePipeline = [_device newRenderPipelineStateWithDescriptor:pd error:&err];
        if (!_stylePipeline) { NSLog(@"wf_game: style pipeline failed: %@", err); return; }
        pd.vertexFunction   = vs;
        pd.fragmentFunction = fs;

        pd.colorAttachments[0].blendingEnabled = YES;
        pd.colorAttachments[0].sourceRGBBlendFactor = MTLBlendFactorSourceAlpha;
        pd.colorAttachments[0].destinationRGBBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
        pd.colorAttachments[0].sourceAlphaBlendFactor = MTLBlendFactorOne;
        pd.colorAttachments[0].destinationAlphaBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
        _blendPipeline = [_device newRenderPipelineStateWithDescriptor:pd error:&err];
        if (!_blendPipeline) { NSLog(@"wf_game: blend pipeline failed: %@", err); return; }
        pd.vertexFunction   = [styleLib newFunctionWithName:@"wf_vs"];
        pd.fragmentFunction = [styleLib newFunctionWithName:@"wf_fs"];
        _styleBlendPipeline = [_device newRenderPipelineStateWithDescriptor:pd error:&err];
        if (!_styleBlendPipeline) { NSLog(@"wf_game: style blend pipeline failed: %@", err); return; }
        // Standard opaque depth test. GL's default is GL_LESS with writes on,
        // so this matches backend_modern.cc rather than inventing a policy.
        MTLDepthStencilDescriptor* dsd = [[MTLDepthStencilDescriptor alloc] init];
        dsd.depthCompareFunction = MTLCompareFunctionLess;
        dsd.depthWriteEnabled    = YES;
        _depthState = [_device newDepthStencilStateWithDescriptor:dsd];
        dsd.depthWriteEnabled = NO;
        _blendDepth = [_device newDepthStencilStateWithDescriptor:dsd];
        dsd.depthCompareFunction = MTLCompareFunctionLessEqual;
        _matteDepth = [_device newDepthStencilStateWithDescriptor:dsd];
        dsd.depthCompareFunction = MTLCompareFunctionAlways;
        _overlayDepth = [_device newDepthStencilStateWithDescriptor:dsd];

        // Repeat + linear, matching the GL backend's GFX_ZBUFFER policy that
        // CreateTexture in backend_modern.cc applies via glTexParameteri.
        MTLSamplerDescriptor* sd = [[MTLSamplerDescriptor alloc] init];
        sd.minFilter    = MTLSamplerMinMagFilterLinear;
        sd.magFilter    = MTLSamplerMinMagFilterLinear;
        sd.sAddressMode = MTLSamplerAddressModeRepeat;
        sd.tAddressMode = MTLSamplerAddressModeRepeat;
        _sampler = [_device newSamplerStateWithDescriptor:sd];
        sd.minFilter=sd.magFilter=MTLSamplerMinMagFilterNearest;
        sd.sAddressMode=sd.tAddressMode=MTLSamplerAddressModeClampToEdge;
        _glyphSampler=[_device newSamplerStateWithDescriptor:sd];

        // 1x1 opaque white, bound whenever a batch has no texture. The
        // fragment function declares texture(0) as a required argument, and
        // Metal's validation layer flags an unbound argument even when the
        // shader guards the sample behind use_tex. Four bytes buys that away.
        MTLTextureDescriptor* wd = [MTLTextureDescriptor
            texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm
                                         width:1 height:1 mipmapped:NO];
        wd.usage       = MTLTextureUsageShaderRead;
#if TARGET_OS_IOS
        wd.storageMode = MTLStorageModeShared;    // iOS has no MTLStorageModeManaged (macOS only)
#else
        wd.storageMode = MTLStorageModeManaged;
#endif
        _whiteTexture  = [_device newTextureWithDescriptor:wd];
        const uint8_t white[4] = { 255, 255, 255, 255 };
        [_whiteTexture replaceRegion:MTLRegionMake2D(0, 0, 1, 1)
                         mipmapLevel:0
                           withBytes:white
                         bytesPerRow:4];

        _queue = [_device newCommandQueue];

        NSLog(@"wf_game: MetalBackend ready (device=%@)", _device.name);
        _inited = true;
    }

    void UpdateMvp()
    {
        if (!_mvpDirty) return;
        Mat4Multiply(_proj, _mv, _mvp);
        _mvpDirty = false;
    }

    void BuildUniforms(Uniforms& u)
    {
        u.mvp = Float16ToSimd(_mvp);
        u.mv  = Float16ToSimd(_mv);
        // The camera view saved for labels also preserves world +Z in eye
        // space across object transforms and translucent replay.
        const float fill = !_curTexture && _shader.code == wfshader::STND ? HemisphereFill() : 0.f;
        u.hemisphere = simd::float4{_textView[8], _textView[9], _textView[10], fill};
        u.ambient  = simd::float3{ _ambient[0], _ambient[1], _ambient[2] };
        // A prelit batch is unlit by definition: its vertex colors are final.
        u.lighting = (_lightingEnabled && !_curPrelit) ? (_shader.phong ? 2 : 1) : 0;
        for (int i = 0; i < RB_MAX_LIGHTS; ++i) {
            u.light_dir[i]   = simd::float4{ _lightDir[i][0],   _lightDir[i][1],   _lightDir[i][2],   0.0f };
            u.light_color[i] = simd::float4{ _lightColor[i][0], _lightColor[i][1], _lightColor[i][2], 0.0f };
        }
        u.fog_color = simd::float3{ _fogColor[0], _fogColor[1], _fogColor[2] };
        u.fog       = _fogEnabled && !_mattePass && !_overlay ? 1 : 0;
        u.fog_start = _fogStart;
        u.fog_end   = _fogEnd;
        u.eye_to_world = Float16ToSimd(_style.eyeToWorld);
        const auto& w = _style.watercolor;
        u.wash = simd::float4{w.strength(_shader.code),w.granulation,w.edge,w.paper};
        u.style_absorb = simd::float4{_style.absorb[0], _style.absorb[1], _style.absorb[2], float(_style.waterFlags)};
        const float cell = _style.causticScale > 0.0f ? _style.causticScale : 1.0f;
        u.style_caustic = simd::float4{_shader.code != wfshader::EMIS && _style.causticScale > 0 ? _style.causticStrength : 0.f, 6.28318530718f / cell,
                                     _style.time, _shader.code == wfshader::CELB ?
                                     float(_style.celAfterWeb ? _style.toonBands : -_style.toonBands) : 0.f};
        // Phase 3: texture on iff this batch has a PixelMap that actually owns a
        // GPU texture. GetTextureHandle() follows the _parent chain, so a
        // sub-pixelmap correctly reports its atlas parent's texture.
        _boundTexture = _curTexture ? _curTexture->GetTextureHandle() : NULL;
        if(_bitmapPass)_boundTexture=_bitmapHandle;
        u.use_tex = _bitmapPass ? (_bitmapImage ? 3 : 4) : (_boundTexture ? (_modulateTexture ? 3 : 1) : 0);
        u._pad        = _indexedPaletteEnabled ? 1 : 0;
    }

    id<MTLRenderPipelineState> PaintPipeline(bool sky) const
    {
        if (!_inited) return nil;
        if (_paintAttempted[sky]) return _paintPipelines[sky];
        _paintAttempted[sky] = true;
        NSError* error = nil;
        NSString* variant = sky ? @"WF_SKYI" : @"WF_IMPASTO";
        MTLCompileOptions* options = [[MTLCompileOptions alloc] init];
        options.preprocessorMacros = @{ @"WF_PAINT": @1, variant: @1 };
        id<MTLLibrary> library = [_device newLibraryWithSource:[NSString stringWithUTF8String:kMSL]
                                                       options:options error:&error];
        if (library) {
            MTLRenderPipelineDescriptor* pd = [[MTLRenderPipelineDescriptor alloc] init];
            id<MTLFunction> vs = [library newFunctionWithName:@"wf_vs"];
            id<MTLFunction> fs = [library newFunctionWithName:@"wf_fs"];
            pd.vertexFunction = vs;
            pd.fragmentFunction = fs;
            pd.vertexDescriptor = _vertexDescriptor;
            pd.colorAttachments[0].pixelFormat = MTLPixelFormatBGRA8Unorm;
            pd.depthAttachmentPixelFormat = kDepthFormat;
            _paintPipelines[sky] = [_device newRenderPipelineStateWithDescriptor:pd error:&error];
#if !__has_feature(objc_arc)
            [vs release];
            [fs release];
            [pd release];
            [library release];
#endif
        }
#if !__has_feature(objc_arc)
        [options release];
#endif
        if (!_paintPipelines[sky]) NSLog(@"wf_game: Metal %@ unavailable: %@", variant, error);
        return _paintPipelines[sky];
    }

    // The loader rejects palette, modulated, blended and cutout paint materials.
    // Recheck draw state here because a runtime override can change it.
    id<MTLRenderPipelineState> BindPaint(const Uniforms& u)
    {
        if (!_shader.relief || _bitmapPass || _overlay || _opacity < 1.f ||
            _alphaCutout || _indexedPaletteEnabled || _paletteEnabled || u.use_tex != 1)
            return nil;
        const bool sky = _shader.code == wfshader::SKYI;
        if (sky) {
            if (!_mattePass || !_curPrelit) return nil;
        } else if (_shader.code != wfshader::IMPA || _shader.strength <= 0 ||
                   _mattePass || !u.lighting || RBStyleShadingActive(_style)) return nil;

        RBTextureHandle map = _shader.relief->GetTextureHandle();
        if (!map) return nil;
        id<MTLRenderPipelineState> pipeline = PaintPipeline(sky);
        if (!pipeline) return nil;
        if (!_paintReported[sky]) {
            std::fprintf(stderr, "Metal material %s bound for draw\n", sky ? "SKYI" : "IMPA");
            _paintReported[sky] = true;
        }
        const simd::float4 paint[3] = {
            {_shader.scaleU, _shader.scaleV, _shader.offsetU, _shader.offsetV},
            sky ? simd::float4{_sky.hour, _sky.relief * _shader.strength, _sky.stars, 0.f}
                : simd::float4{_shader.strength, _shader.gloss, _shader.roughness, 0.f},
            {_sky.middleBlue[0], _sky.middleBlue[1], _sky.middleBlue[2], 0.f}
        };
        [_encoder setFragmentBytes:paint length:sizeof(paint) atIndex:2];
        [_encoder setFragmentTexture:HandleToTex(map) atIndex:2];
        return pipeline;
    }

    bool EnsureIndexedPipelines()
    {
        if (_indexedPipeline) return true;
        NSError* error = nil;
        NSString* source = [NSString stringWithUTF8String:kMSL];
        MTLCompileOptions* indexedOptions = [[MTLCompileOptions alloc] init];
        indexedOptions.preprocessorMacros = @{ @"WF_INDEXED_PALETTE": @1 };
        MTLCompileOptions* styledOptions = [[MTLCompileOptions alloc] init];
        styledOptions.preprocessorMacros = @{ @"WF_INDEXED_PALETTE": @1, @"WF_STYLE": @1, @"WF_PHONG": @1, @"WF_WATERCOLOR": @1 };
        id<MTLLibrary> normal = [_device newLibraryWithSource:source options:indexedOptions error:&error];
        if (!normal) { NSLog(@"wf_game: indexed shader compile failed: %@", error); return false; }
        id<MTLLibrary> styled = [_device newLibraryWithSource:source options:styledOptions error:&error];
        if (!styled) { NSLog(@"wf_game: indexed style shader compile failed: %@", error); return false; }
        MTLRenderPipelineDescriptor* pd = [[MTLRenderPipelineDescriptor alloc] init];
        pd.vertexDescriptor = _vertexDescriptor;
        pd.colorAttachments[0].pixelFormat = MTLPixelFormatBGRA8Unorm;
        pd.depthAttachmentPixelFormat = kDepthFormat;
        pd.vertexFunction = [normal newFunctionWithName:@"wf_vs"];
        pd.fragmentFunction = [normal newFunctionWithName:@"wf_fs"];
        _indexedPipeline = [_device newRenderPipelineStateWithDescriptor:pd error:&error];
        pd.vertexFunction = [styled newFunctionWithName:@"wf_vs"];
        pd.fragmentFunction = [styled newFunctionWithName:@"wf_fs"];
        _indexedStylePipeline = [_device newRenderPipelineStateWithDescriptor:pd error:&error];
        pd.colorAttachments[0].blendingEnabled = YES;
        pd.colorAttachments[0].sourceRGBBlendFactor = MTLBlendFactorSourceAlpha;
        pd.colorAttachments[0].destinationRGBBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
        pd.colorAttachments[0].sourceAlphaBlendFactor = MTLBlendFactorOne;
        pd.colorAttachments[0].destinationAlphaBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
        _indexedStyleBlendPipeline = [_device newRenderPipelineStateWithDescriptor:pd error:&error];
        pd.vertexFunction = [normal newFunctionWithName:@"wf_vs"];
        pd.fragmentFunction = [normal newFunctionWithName:@"wf_fs"];
        _indexedBlendPipeline = [_device newRenderPipelineStateWithDescriptor:pd error:&error];
        if (!_indexedPipeline || !_indexedStylePipeline || !_indexedBlendPipeline || !_indexedStyleBlendPipeline) {
            NSLog(@"wf_game: indexed pipeline creation failed: %@", error);
            return false;
        }
        return true;
    }

    id<MTLRenderPipelineState> CutoutPipeline(bool indexed, bool styled, bool blend)
    {
        id<MTLRenderPipelineState>& pipeline = _cutoutPipelines[indexed][styled][blend];
        if (pipeline) return pipeline;
        NSError* error = nil;
        NSMutableDictionary* macros = [NSMutableDictionary dictionaryWithObject:@1 forKey:@"WF_CUTOUT"];
        if (indexed) macros[@"WF_INDEXED_PALETTE"] = @1;
        if (styled) { macros[@"WF_STYLE"] = @1; macros[@"WF_PHONG"] = @1; macros[@"WF_WATERCOLOR"] = @1; }
        MTLCompileOptions* options = [[MTLCompileOptions alloc] init];
        options.preprocessorMacros = macros;
        id<MTLLibrary> library = [_device newLibraryWithSource:[NSString stringWithUTF8String:kMSL]
                                                       options:options error:&error];
        if (!library) { NSLog(@"wf_game: cutout shader compile failed: %@", error); return nil; }
        MTLRenderPipelineDescriptor* pd = [[MTLRenderPipelineDescriptor alloc] init];
        pd.vertexDescriptor = _vertexDescriptor;
        pd.vertexFunction = [library newFunctionWithName:@"wf_vs"];
        pd.fragmentFunction = [library newFunctionWithName:@"wf_fs"];
        pd.colorAttachments[0].pixelFormat = MTLPixelFormatBGRA8Unorm;
        pd.depthAttachmentPixelFormat = kDepthFormat;
        if (blend) {
            pd.colorAttachments[0].blendingEnabled = YES;
            pd.colorAttachments[0].sourceRGBBlendFactor = MTLBlendFactorSourceAlpha;
            pd.colorAttachments[0].destinationRGBBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
            pd.colorAttachments[0].sourceAlphaBlendFactor = MTLBlendFactorOne;
            pd.colorAttachments[0].destinationAlphaBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
        }
        pipeline = [_device newRenderPipelineStateWithDescriptor:pd error:&error];
        if (!pipeline) NSLog(@"wf_game: cutout pipeline failed: %@", error);
        return pipeline;
    }

    void Flush()
    {
        if (_cpu.empty()) {
            _curTexture = nullptr;
            _curPrelit  = false;
            return;
        }
        if (!_encoder) {
            // No live encoder yet (Phase 2B3 — engine frame loop not wired).
            // Drop the batched triangles; Phase 2C hands the backend an
            // encoder each frame.
            _cpu.clear();
            _curTexture = nullptr;
            _curPrelit  = false;
            return;
        }
        LazyInit();
        if (!_inited) {
            _cpu.clear();
            _curTexture = nullptr;
            _curPrelit  = false;
            return;
        }
        UpdateMvp();

        Uniforms u;
        BuildUniforms(u);

        // Vertices go through an MTLBuffer, NOT setVertexBytes: the latter is
        // capped at 4 KB and one snowgoons frame batches ~1563 triangles
        // (~206 KB), so every flush would be rejected.
        //
        // A FRESH buffer per flush, not a reused one. Flush() runs on every
        // state change — there are ten call sites — and none of those draws
        // execute until waitUntilCompleted at EndFrame. A single buffer bound
        // at offset 0 by all of them means every draw in the frame reads
        // whatever the LAST flush happened to leave there, so only the final
        // batch renders its own geometry. That is exactly what the first
        // textured macOS capture showed: the right triangle count, most of the
        // scene wrong or missing. Metal's encoder retains the buffer until the
        // command buffer completes, so releasing our reference here is safe and
        // the allocations are bounded by the flush count, not the frame rate.
        const size_t bytes = _cpu.size() * sizeof(Vert);
        id<MTLBuffer> vbuf = [_device newBufferWithBytes:_cpu.data()
                                                  length:bytes
                                                 options:MTLResourceStorageModeShared];
        if (!vbuf) {
            NSLog(@"wf_game: MetalBackend vertex buffer alloc failed (%zu bytes)", bytes);
            _cpu.clear();
            _curTexture = nullptr;
            _curPrelit  = false;
            return;
        }

        if (!_sceneActive && _indexedPaletteEnabled && !EnsureIndexedPipelines()) std::abort();
        // SetStyleShading flushes whenever activity changes, so one batch has one program.
        const bool styled = u.lighting == 2 || u.wash.x > 0.f || RBStyleShadingActive(_style) || (u.lighting && u.hemisphere.w > 0.f);
        if (_sceneActive) {
            BindScene();
        } else if (id<MTLRenderPipelineState> paint = BindPaint(u)) {
            [_encoder setRenderPipelineState:paint];
        } else if (_alphaCutout && !_bitmapPass && u.use_tex != 0) {
            id<MTLRenderPipelineState> cutout = CutoutPipeline(_indexedPaletteEnabled, styled, _opacity < 1.0f);
            if (!cutout) std::abort();
            [_encoder setRenderPipelineState:cutout];
        } else if (!_indexedPaletteEnabled) {
            [_encoder setRenderPipelineState:(_bitmapPass||_opacity < 1.0f
                                              ? (styled ? _styleBlendPipeline : _blendPipeline)
                                              : (styled ? _stylePipeline : _pipeline))];
        } else {
            [_encoder setRenderPipelineState:(_bitmapPass||_opacity < 1.0f
                                              ? (styled ? _indexedStyleBlendPipeline : _indexedBlendPipeline)
                                              : (styled ? _indexedStylePipeline : _indexedPipeline))];
        }
        if (_depthState)
            [_encoder setDepthStencilState:(_overlay ? _overlayDepth : _mattePass ? _matteDepth : (_bitmapPass||_opacity < 1.0f ? _blendDepth : _depthState))];
        // One batch = one texture (DrawTriangle flushes on a texture change),
        // so a single bind per flush is correct.
        // Always bind something at texture(0) — see _whiteTexture in LazyInit.
        [_encoder setFragmentTexture:(u.use_tex ? HandleToTex(_boundTexture)
                                                : _whiteTexture)
                             atIndex:0];
        if (_indexedPaletteEnabled) {
            const auto& palette = wfpalette::active();
            const auto* rgb = palette.colors();
            if (!rgb) { std::fprintf(stderr, "INDEXED_PALETTE missing table\n"); std::abort(); }
            if (!_indexedPaletteTexture || _indexedPaletteRevision != palette.revision()) {
                unsigned char rgba[256 * 4];
                for (int i = 0; i < 256; ++i) {
                    rgba[4*i] = rgb[3*i]; rgba[4*i+1] = rgb[3*i+1];
                    rgba[4*i+2] = rgb[3*i+2]; rgba[4*i+3] = 255;
                }
                RBTextureHandle next = CreateTexture(256, 1, RB_TEX_RGBA8, rgba);
                if (!next) { std::fprintf(stderr, "INDEXED_PALETTE texture allocation failed\n"); std::abort(); }
                if (_indexedPaletteTexture) DestroyTexture(_indexedPaletteTexture);
                _indexedPaletteTexture = next;
                _indexedPaletteRevision = palette.revision();
            }
        }
        if (_indexedPaletteEnabled)
            [_encoder setFragmentTexture:HandleToTex(_indexedPaletteTexture) atIndex:1];
        [_encoder setFragmentSamplerState:(_bitmapPass ? _glyphSampler : _sampler) atIndex:0];
        [_encoder setVertexBuffer:vbuf offset:0 atIndex:0];
        [_encoder setVertexBytes:&u
                           length:sizeof(Uniforms)
                          atIndex:1];
        [_encoder setFragmentBytes:&u
                             length:sizeof(Uniforms)
                            atIndex:1];
        [_encoder drawPrimitives:MTLPrimitiveTypeTriangle
                     vertexStart:0
                     vertexCount:_cpu.size()];

#if !__has_feature(objc_arc)
        [vbuf release];   // the encoder holds it until the command buffer ends
#endif
        _cpu.clear();
        _curTexture = nullptr;
        _curPrelit  = false;
    }
};

MetalRendererBackend sMetalBackend;

// ---- offscreen render target (Phase 2) --------------------------------------
//
// Owns the colour + depth attachments and this frame's command buffer. Kept a
// plain struct with a single static instance to match the backend's own shape.
//
// macOS ONLY, deliberately. iOS renders into a CAMetalDrawable and has no need
// for this yet, and the storage modes diverge: MTLStorageModeManaged (and the
// synchronizeResource blit it requires) do not exist on iOS, where all
// resources are already shared. Guarding the whole block is cleaner than
// #ifdef-ing three storage modes, and keeps iOS behaviour byte-identical to
// before the file moved here.
#if defined(WF_TARGET_MACOS)

struct OffscreenTarget
{
    id<MTLTexture>             color   = nil;
    id<MTLTexture>             depth   = nil;
    id<MTLCommandBuffer>       cmd     = nil;
    id<MTLRenderCommandEncoder> enc    = nil;
    int  width   = 0;
    int  height  = 0;
    bool haveFrame = false;

    bool EnsureTextures(int w, int h)
    {
        if (color && width == w && height == h)
            return true;

        id<MTLDevice> dev = sMetalBackend.Device();
        if (!dev) return false;

        MTLTextureDescriptor* cd = [MTLTextureDescriptor
            texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
                                         width:(NSUInteger)w
                                        height:(NSUInteger)h
                                     mipmapped:NO];
        // RenderTarget to draw into; ShaderRead so the editor can sample this
        // same texture in its viewport without a copy (plan O2).
        cd.usage       = MTLTextureUsageRenderTarget | MTLTextureUsageShaderRead;
        cd.storageMode = MTLStorageModeManaged;
        color = [dev newTextureWithDescriptor:cd];

        MTLTextureDescriptor* dd = [MTLTextureDescriptor
            texture2DDescriptorWithPixelFormat:kDepthFormat
                                         width:(NSUInteger)w
                                        height:(NSUInteger)h
                                     mipmapped:NO];
        dd.usage       = MTLTextureUsageRenderTarget;
        dd.storageMode = MTLStorageModePrivate;   // never read back
        depth = [dev newTextureWithDescriptor:dd];

        if (!color || !depth) {
            NSLog(@"wf_game: offscreen target %dx%d creation failed", w, h);
            color = nil; depth = nil;
            return false;
        }
        width = w; height = h;
        NSLog(@"wf_game: offscreen Metal target %dx%d ready", w, h);
        return true;
    }
};

OffscreenTarget sOffscreen;

// ---- windowed (CAMetalLayer) path, Phase 4 ----------------------------------
// Shares the depth attachment and the encoder handoff with the offscreen path;
// only the colour attachment and the present differ.
id<CAMetalDrawable>  sDrawable        = nil;
unsigned long        sPresentedCount  = 0;

#endif  // WF_TARGET_MACOS

}  // namespace

RendererBackend* MetalBackendInstance()
{
    return &sMetalBackend;
}

//=============================================================================
// wf_metal:: — the pure-C++ interface declared in gfx/metal/metal_offscreen.h.
//=============================================================================

#if defined(WF_TARGET_MACOS)

namespace wf_metal
{

bool Available()
{
    return sMetalBackend.EnsureInited();
}

bool BeginFrame(int width, int height)
{
    if (width <= 0 || height <= 0) return false;
    if (!sMetalBackend.EnsureInited()) return false;
    if (!sOffscreen.EnsureTextures(width, height)) return false;

    id<MTLCommandQueue> q = sMetalBackend.Queue();
    if (!q) return false;

    MTLRenderPassDescriptor* rp = [MTLRenderPassDescriptor renderPassDescriptor];
    rp.colorAttachments[0].texture     = sOffscreen.color;
    rp.colorAttachments[0].loadAction  = MTLLoadActionClear;
    rp.colorAttachments[0].storeAction = MTLStoreActionStore;
    // The level's colour, black by default. Never a debug colour such as cornflower
    // blue: one that looks like "something rendered" is how a blank frame gets called a pass.
    rp.colorAttachments[0].clearColor  = sClearColor;

    rp.depthAttachment.texture      = sOffscreen.depth;
    rp.depthAttachment.loadAction   = MTLLoadActionClear;
    rp.depthAttachment.storeAction  = MTLStoreActionDontCare;
    rp.depthAttachment.clearDepth   = 1.0;

    sOffscreen.cmd = [q commandBuffer];
    sOffscreen.enc = [sOffscreen.cmd renderCommandEncoderWithDescriptor:rp];
    if (!sOffscreen.enc) {
        sOffscreen.cmd = nil;
        return false;
    }
    // Written out rather than as a compound literal: (MTLViewport){...} is a C
    // construct that Clang only accepts in C++ as an extension.
    MTLViewport vp;
    vp.originX = 0.0;
    vp.originY = 0.0;
    vp.width   = (double)width;
    vp.height  = (double)height;
    vp.znear   = 0.0;
    vp.zfar    = 1.0;
    [sOffscreen.enc setViewport:vp];
    ApplyAuthoredViewport(sOffscreen.enc, (NSUInteger)width, (NSUInteger)height);

    sMetalBackend.SetCurrentEncoder(sOffscreen.enc, sOffscreen.cmd, rp);
    return true;
}

void EndFrame()
{
    if (!sOffscreen.enc) return;

    sMetalBackend.EndEncoding();

    // Managed storage: the GPU-side copy must be synchronised before the CPU
    // can see it. Without this blit the readback returns the cleared texture on
    // discrete-GPU Macs even though the draw succeeded.
    id<MTLBlitCommandEncoder> blit = [sOffscreen.cmd blitCommandEncoder];
    [blit synchronizeResource:sOffscreen.color];
    [blit endEncoding];

    [sOffscreen.cmd commit];
    [sOffscreen.cmd waitUntilCompleted];

    sOffscreen.enc = nil;
    sOffscreen.cmd = nil;
    sOffscreen.haveFrame = true;
}

bool ReadbackRGBA8(unsigned char* dst, int width, int height)
{
    if (!dst || !sOffscreen.haveFrame) return false;
    // One source for both modes: the windowed path blits its drawable into
    // sOffscreen.color before presenting (see EndFrameToLayer).
    id<MTLTexture> src = sOffscreen.color;
    if (!src) return false;
    if ((NSUInteger)width  != [src width] ||
        (NSUInteger)height != [src height]) return false;

    const size_t rowBytes = (size_t)width * 4;
    std::vector<unsigned char> bgra(rowBytes * (size_t)height);
    [src getBytes:bgra.data()
                   bytesPerRow:rowBytes
                    fromRegion:MTLRegionMake2D(0, 0,
                                               (NSUInteger)width,
                                               (NSUInteger)height)
                   mipmapLevel:0];

    // BGRA -> RGBA. Row order already matches: Metal's texture origin is
    // top-left, which is also stb_image_write's first row, so no vertical flip.
    for (size_t i = 0; i < bgra.size(); i += 4) {
        dst[i + 0] = bgra[i + 2];
        dst[i + 1] = bgra[i + 1];
        dst[i + 2] = bgra[i + 0];
        dst[i + 3] = bgra[i + 3];
    }
    return true;
}

void* ColorTextureHandle()
{
    return (__bridge void*)sOffscreen.color;
}

bool BeginFrameToLayer(void* caMetalLayer, int width, int height)
{
    if (!caMetalLayer || width <= 0 || height <= 0) return false;
    if (!sMetalBackend.EnsureInited()) return false;

    CAMetalLayer* layer = (__bridge CAMetalLayer*)caMetalLayer;
    sDrawable = [layer nextDrawable];
    if (!sDrawable) {
        // Legitimate and transient: the layer hands out a bounded pool and
        // returns nil when they are all in flight. Skipping the frame is
        // correct; asserting would turn a hitch into a crash.
        return false;
    }
#if !__has_feature(objc_arc)
    [sDrawable retain];
#endif

    // Depth must match the drawable's size, so reuse the offscreen target's
    // depth texture and let it resize with the window.
    if (!sOffscreen.EnsureTextures(width, height)) return false;

    id<MTLCommandQueue> q = sMetalBackend.Queue();
    if (!q) return false;

    MTLRenderPassDescriptor* rp = [MTLRenderPassDescriptor renderPassDescriptor];
    rp.colorAttachments[0].texture     = sDrawable.texture;
    rp.colorAttachments[0].loadAction  = MTLLoadActionClear;
    rp.colorAttachments[0].storeAction = MTLStoreActionStore;
    rp.colorAttachments[0].clearColor  = sClearColor;
    rp.depthAttachment.texture      = sOffscreen.depth;
    rp.depthAttachment.loadAction   = MTLLoadActionClear;
    rp.depthAttachment.storeAction  = MTLStoreActionDontCare;
    rp.depthAttachment.clearDepth   = 1.0;

    sOffscreen.cmd = [q commandBuffer];
    sOffscreen.enc = [sOffscreen.cmd renderCommandEncoderWithDescriptor:rp];
    if (!sOffscreen.enc) { sOffscreen.cmd = nil; return false; }

    MTLViewport vp;
    vp.originX = 0.0; vp.originY = 0.0;
    vp.width   = (double)width; vp.height = (double)height;
    vp.znear   = 0.0; vp.zfar = 1.0;
    [sOffscreen.enc setViewport:vp];
    ApplyAuthoredViewport(sOffscreen.enc, (NSUInteger)width, (NSUInteger)height);

    sMetalBackend.SetCurrentEncoder(sOffscreen.enc, sOffscreen.cmd, rp);
    return true;
}

void EndFrameToLayer()
{
    if (!sOffscreen.enc) { wfloading::swapped(false); return; }

    sMetalBackend.EndEncoding();

    // Copy the drawable into the offscreen colour texture so --capture-frame
    // can read it. NOT a direct getBytes on the drawable: a CAMetalLayer
    // drawable's storage mode is the layer's business and may be private, in
    // which case a CPU read is invalid. sOffscreen.color is Managed, is already
    // the drawable's size (EnsureTextures ran in BeginFrameToLayer), and the
    // synchronize below makes it CPU-visible — so one readback path serves both
    // windowed and headless modes.
    if (sOffscreen.color)
    {
        id<MTLBlitCommandEncoder> copy = [sOffscreen.cmd blitCommandEncoder];
        [copy copyFromTexture:sDrawable.texture
                  sourceSlice:0 sourceLevel:0
                 sourceOrigin:MTLOriginMake(0, 0, 0)
                   sourceSize:MTLSizeMake(sOffscreen.width, sOffscreen.height, 1)
                    toTexture:sOffscreen.color
             destinationSlice:0 destinationLevel:0
            destinationOrigin:MTLOriginMake(0, 0, 0)];
        [copy synchronizeResource:sOffscreen.color];
        [copy endEncoding];
    }

    [sOffscreen.cmd presentDrawable:sDrawable];
    [sOffscreen.cmd commit];
    [sOffscreen.cmd waitUntilCompleted];
    // GPU command completion is not physical display scanout confirmation.
    wfloading::swapped(sOffscreen.cmd.status == MTLCommandBufferStatusCompleted);
    ++sPresentedCount;

#if !__has_feature(objc_arc)
    [sDrawable release];
#endif
    sDrawable      = nil;
    sOffscreen.enc = nil;
    sOffscreen.cmd = nil;
    sOffscreen.haveFrame = true;
}

unsigned long PresentedDrawableCount() { return sPresentedCount; }

unsigned long RenderedFrameCount() { return sMetalBackend.RenderedFrames();   }
unsigned long TrianglesLastFrame() { return sMetalBackend.TrianglesLast();    }
unsigned long TrianglesTotal()     { return sMetalBackend.TrianglesRunning(); }

}  // namespace wf_metal

#endif  // WF_TARGET_MACOS

//=============================================================================
// iOS: the CAMetalLayer path (Phase 2C-B). iOS-only, so macOS and Linux
// compile exactly what they did before this block existed.
//
// Same encoder handoff as the macOS windowed path above, minus the
// offscreen/readback machinery (MTLStorageModeManaged does not exist on iOS).
// Called on the ENGINE thread (hal/ios/display_ios.cc RenderBegin/RenderEnd):
// CAMetalLayer -nextDrawable and command-buffer submission are thread-safe,
// so the engine renders and presents directly; the main-thread CADisplayLink
// only paces it (hal/ios/metal_view.mm).
//
// The engine thread is a bare pthread with no run loop and therefore no
// autorelease pool that ever drains. The drawable and command buffer are
// autoreleased, so each frame runs inside its own pool — without it every
// drawable would leak, the layer's pool of three would run dry, and
// -nextDrawable would block for a second and return nil from frame four on.
//=============================================================================

#if defined(WF_TARGET_IOS)

extern "C" void* objc_autoreleasePoolPush(void);
extern "C" void  objc_autoreleasePoolPop(void* pool);

namespace
{
id<MTLTexture>              sIosDepth     = nil;
id<CAMetalDrawable>         sIosDrawable  = nil;
id<MTLCommandBuffer>        sIosCmd       = nil;
id<MTLRenderCommandEncoder> sIosEnc       = nil;
void*                       sIosPool      = nullptr;
unsigned long               sIosPresented = 0;

bool IosEnsureDepth(NSUInteger w, NSUInteger h)
{
    if (sIosDepth && [sIosDepth width] == w && [sIosDepth height] == h)
        return true;
    MTLTextureDescriptor* dd = [MTLTextureDescriptor
        texture2DDescriptorWithPixelFormat:kDepthFormat
                                     width:w height:h mipmapped:NO];
    dd.usage       = MTLTextureUsageRenderTarget;
    dd.storageMode = MTLStorageModePrivate;
#if !__has_feature(objc_arc)
    [sIosDepth release];
#endif
    sIosDepth = [sMetalBackend.Device() newTextureWithDescriptor:dd];
    if (sIosDepth)
        NSLog(@"wf_game: iOS depth target %lux%lu ready",
              (unsigned long)w, (unsigned long)h);
    return sIosDepth != nil;
}

void IosDropFrame()
{
    sIosEnc      = nil;
    sIosCmd      = nil;
    sIosDrawable = nil;
    if (sIosPool) { objc_autoreleasePoolPop(sIosPool); sIosPool = nullptr; }
}
}  // namespace

namespace wf_metal
{

bool Available() { return sMetalBackend.EnsureInited(); }

// width/height are advisory: the drawable's own texture size is authoritative
// (the layer's drawableSize is set on the main thread at layout time).
bool BeginFrameToLayer(void* caMetalLayer, int /*width*/, int /*height*/)
{
    if (!caMetalLayer || sIosEnc) return false;
    if (!sMetalBackend.EnsureInited()) return false;

    sIosPool = objc_autoreleasePoolPush();
    CAMetalLayer* layer = (__bridge CAMetalLayer*)caMetalLayer;
    sIosDrawable = [layer nextDrawable];
    if (!sIosDrawable) { IosDropFrame(); return false; }

    id<MTLTexture> tex = sIosDrawable.texture;
    const NSUInteger w = [tex width], h = [tex height];
    id<MTLCommandQueue> q = sMetalBackend.Queue();
    if (!q || !IosEnsureDepth(w, h)) { IosDropFrame(); return false; }

    MTLRenderPassDescriptor* rp = [MTLRenderPassDescriptor renderPassDescriptor];
    rp.colorAttachments[0].texture     = tex;
    rp.colorAttachments[0].loadAction  = MTLLoadActionClear;
    rp.colorAttachments[0].storeAction = MTLStoreActionStore;
    rp.colorAttachments[0].clearColor  = sClearColor;
    rp.depthAttachment.texture     = sIosDepth;
    rp.depthAttachment.loadAction  = MTLLoadActionClear;
    rp.depthAttachment.storeAction = MTLStoreActionDontCare;
    rp.depthAttachment.clearDepth  = 1.0;

    sIosCmd = [q commandBuffer];
    sIosEnc = [sIosCmd renderCommandEncoderWithDescriptor:rp];
    if (!sIosEnc) { IosDropFrame(); return false; }

    MTLViewport vp;
    vp.originX = 0.0; vp.originY = 0.0;
    vp.width   = (double)w; vp.height = (double)h;
    vp.znear   = 0.0; vp.zfar = 1.0;
    [sIosEnc setViewport:vp];
    ApplyAuthoredViewport(sIosEnc, w, h);

    sMetalBackend.SetCurrentEncoder(sIosEnc, sIosCmd, rp);
    return true;
}

void EndFrameToLayer()
{
    if (!sIosEnc) { wfloading::swapped(false); return; }
    sMetalBackend.EndEncoding();
    [sIosCmd presentDrawable:sIosDrawable];
    [sIosCmd commit];
    // The backend reuses one vertex buffer per frame (see Flush), so the GPU
    // must finish before the next frame's batch overwrites it — same as macOS.
    [sIosCmd waitUntilCompleted];
    wfloading::swapped(sIosCmd.status == MTLCommandBufferStatusCompleted);
    if (++sIosPresented == 1 || sIosPresented % 600 == 0)
        NSLog(@"wf_game: presented=%lu rendered=%lu triangles_last=%lu",
              sIosPresented, sMetalBackend.RenderedFrames(),
              sMetalBackend.TrianglesLast());
    IosDropFrame();
}

unsigned long PresentedDrawableCount() { return sIosPresented; }
unsigned long RenderedFrameCount() { return sMetalBackend.RenderedFrames();   }
unsigned long TrianglesLastFrame() { return sMetalBackend.TrianglesLast();    }
unsigned long TrianglesTotal()     { return sMetalBackend.TrianglesRunning(); }

}  // namespace wf_metal

#endif  // WF_TARGET_IOS
