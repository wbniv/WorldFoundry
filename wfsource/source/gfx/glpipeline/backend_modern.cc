#include <game/runtime_profile.hp>
#include <game/scene_size_profile.hp>
#include <gfx/glpipeline/scene_resolution.hp>
#include "../../../../engine/indexed_palette.h"
//=============================================================================
// gfx/glpipeline/backend_modern.cc: VBO + shader backend for renderer seam
// Copyright ( c ) 2026 World Foundry Group
// Part of the World Foundry 3D video game engine/production environment
// for more information about World Foundry, see www.worldfoundry.org
//==============================================================================
// VBO + GLSL backend. Accumulates triangles into a host-side buffer, uploads
// + draws on state change (matrix, texture) or at EndFrame. MVP is computed
// CPU-side and passed as a uniform.
//
// Works on desktop OpenGL 3.3+ and Android GLES 3.0; shader preamble is
// conditional on the platform. Only backend as of Phase 0 step 4c(f) —
// the fixed-function legacy path was retired after visual parity.
//============================================================================

// On Linux/Mesa, GL 3.3+ function prototypes are gated behind this macro in
// <GL/glext.h>. Define before any header that might pull in <GL/gl.h>, or
// the prototypes go missing once gl.h's include-guard fires.
#if !defined(__ANDROID__) && !defined(__EMSCRIPTEN__)
#  define GL_GLEXT_PROTOTYPES 1
#endif

#if defined(__ANDROID__) || defined(__EMSCRIPTEN__)
#  include <GLES3/gl3.h>
#else
#  include <GL/gl.h>
#  include <GL/glext.h>
#endif

#ifdef __ANDROID__
#  include <EGL/egl.h>
#  include <GLES2/gl2ext.h>
#endif

#include <gfx/renderer_backend.hp>
#include <gfx/painted_sky.h>
#include <gfx/glpipeline/compact_vertex.hp>
#include <gfx/glpipeline/light_visibility.hp>
#include <game/bitmap_text.hp>
#include <hal/halbase.h>
#include <gfx/static_mesh.hp>
#include <gfx/backface_cull.hp>
#include <hal/phonepad/phonepad_overlay.h>
#include <cstdint>   // uintptr_t for the RBTextureHandle cast
#include <gfx/pixelmap.hp>
#include <math/matrix34.hp>

#include <cmath>
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <list>
#include <map>

#include <wf_lifetime_gl.hpp>

namespace
{

#if defined(__ANDROID__) || defined(__EMSCRIPTEN__)
// GLES 3.0 requires explicit precision on `int` in the fragment shader (there
// is no default), but the vertex shader gets `highp` implicitly. If we set
// int precision in only one stage, the link fails with
// "fragment integer variable foo does not match the vertex variable".
// Declare highp for both float and int so u_fog / u_lighting / u_use_tex
// match across stages. WebGL 2 (Emscripten) is GLSL ES 3.00 — same rules.
static const char* kShaderHeader =
    "#version 300 es\n"
    "precision highp float;\n"
    "precision highp int;\n";
#else
static const char* kShaderHeader = "#version 330 core\n";
#endif

static const char* kVS =
    "layout(location=0) in vec3 a_pos;\n"
    "layout(location=1) in vec4 a_color;\n"
    "layout(location=2) in vec2 a_uv;\n"
    "layout(location=3) in vec3 a_normal;\n"
    "layout(location=4) in float a_opacity;\n"
    "layout(location=5) in vec4 a_palette_dark;\n"
    "layout(location=6) in vec3 a_palette_light;\n"
    "#ifdef WF_SCENE\n"
    "layout(location=7) in vec2 a_uv2;\n"
    "out vec2 v_uv2;\n"
    "out vec3 v_position;\n"
    "#endif\n"
    // OpenGL ES promises 15 varying vectors, and a program that needs more may not link (tests/test_shader_varyings.py).
    // So with lamps the place seen from the eye is passed on once, whoever asks for it.
    "#ifdef WF_LAMPS\n"
    "out vec3 v_lampEye, v_lampNormal;\n"
    "#endif\n"
    // The same depth to the last bit in both passes, or the second would lose pixels to the first (BeginDepthFirst).
    "#if defined(WF_LAMPS) || defined(WF_METL_RELIEF) || defined(WF_METL_POOL) || defined(WF_DEPTH_ONLY)\n"
    "invariant gl_Position;\n"
    "#endif\n"
    "#ifdef WF_WATERCOLOR\n"
    "out vec3 v_surface;\n"
    "#ifndef WF_LAMPS\n"
    "out vec3 v_eye;\n"
    "#endif\n"
    "#endif\n"
    "#ifdef WF_PLANAR\n"
    "uniform vec4 u_plane; out float v_height;\n"
    "#endif\n"
    "out vec3  v_color;\n"
    "out vec2  v_uv;\n"
    "out vec3  v_lit;\n"
    "out float v_fog_factor;\n"
    "out float v_opacity;\n"
    "#ifndef WF_NO_PALETTE\n"
    "out vec4 v_palette_dark;\n"
    "out vec3 v_palette_light;\n"
    "#endif\n"
    "#ifdef WF_IMPASTO\n"
    "out vec3 v_paintNormal;\n"
    "#ifndef WF_LAMPS\n"
    "out vec3 v_paintEye;\n"
    "#endif\n"
    "#endif\n"
    "#ifdef WF_METL_LAMPS\n"
    "layout(location=7) in vec2 a_grain;\n"
    "out vec4 v_glint[WF_METL_LAMPS];\n"
    "uniform vec3 u_metlDir[WF_METL_LAMPS];\n"
    "uniform int u_metlCrossways;\n"
    "#ifdef WF_METL_RELIEF\n"
    "out vec3 v_metlView;\n"
    "#endif\n"
    "#endif\n"
    "#ifdef WF_LAMPS\n"
    "uniform vec4 u_lampPlace[WF_LAMPS];\n"
    // The place in each blocker's frame is cheaper from the corners, but the washes leave no room to pass it on. The
    // same rule is in lamps.inc.
    "#if defined(WF_BLOCKERS) && !defined(WF_STYLE) && !defined(WF_WATERCOLOR)\n"
    "#define WF_BLOCKED_AT_CORNERS 1\n"
    "out vec3 v_blocked[WF_BLOCKERS];\n"
    "uniform mat4x3 u_blockFrame[WF_BLOCKERS];\n"
    "#endif\n"
    "#if defined(WF_LAMP_STRIP) && defined(WF_METL_LAMPS)\n"
    "out vec3 v_grain;\n"
    "#endif\n"
    "#endif\n"
    "#ifdef WF_BATCH\n"
    "uniform mat4 u_projections[16], u_models[16];\n"
    "uniform int u_slotVertices;\n"
    "#else\n"
    "uniform mat4 u_mvp;\n"
    "uniform mat4 u_mv;\n"
    "#endif\n"
    "uniform int  u_lighting;\n"
    "uniform int  u_static_compact;\n"
    "uniform vec3 u_ambient;\n"
    "uniform vec4 u_hemisphere;\n"
    "uniform vec3 u_light_dir[3];\n"
    "uniform vec3 u_light_color[3];\n"
    "uniform int   u_fog;\n"
    "uniform float u_fog_start;\n"
    "uniform float u_fog_end;\n"
    // Style shading (S1-S3) is compiled in only while the camera has a style
    // field on (WF_STYLE). Without it the preprocessed source is the
    // pre-style shader token for token, so a level with every field at zero
    // renders through the same program it always did.
    "#ifdef WF_STYLE\n"
    "out vec3 v_absorb;\n"     // S1: per-channel fog/absorption factor
    "out vec3 v_caustic;\n"    // S2: world x, world y, world normal z
    "uniform mat4 u_eye_to_world;\n"
    "uniform vec3 u_absorb;\n"
    "uniform int u_water_flags;\n"
    "#ifndef WF_LAMPS\n"
    "out vec3 v_water_eye;\n"
    "#endif\n"
    "#endif\n"
    "void main()\n"
    "{\n"
    "#ifdef WF_BATCH\n"
    "    int slot = u_slotVertices == 0 ? 0 : gl_VertexID / u_slotVertices;\n"
    "    mat4 u_mv = u_models[slot], u_mvp = u_projections[slot];\n"
    "#endif\n"
    "#ifdef WF_SCENE\n"
    "    v_uv2=u_static_compact!=0 ? a_uv2 : a_palette_dark.xy;\n"
    "    v_position=(u_mv*vec4(a_pos,1.0)).xyz;\n"
    "#endif\n"
    "#ifdef WF_PLANAR\n"
    "    v_height = dot(u_plane,u_mv*vec4(a_pos,1.0));\n"
    "#endif\n"
    "    gl_Position = u_mvp * vec4(a_pos, 1.0);\n"
    "    v_color = u_static_compact != 0 ? a_color.rgb * (a_color.a < 0.5 ? (255.0 / 256.0) : 1.0) : a_color.rgb;\n"
    "    v_uv = a_uv;\n"
    "#ifdef WF_WATERCOLOR\n"
    "    v_surface = a_pos;\n"
    "#ifndef WF_LAMPS\n"
    "    v_eye = (u_mv * vec4(a_pos, 1.0)).xyz;\n"
    "#endif\n"
    "#endif\n"
    "#ifdef WF_LAMPS\n"
    "    v_lampEye = (u_mv * vec4(a_pos, 1.0)).xyz;\n"
    "#endif\n"
    "    v_opacity = a_opacity;\n"
    "#ifndef WF_NO_PALETTE\n"
    "    v_palette_dark = a_palette_dark;\n"
    "    v_palette_light = a_palette_light;\n"
    "#endif\n"
    "    if (u_lighting != 0) {\n"
    "        vec3 sourceNormal = a_normal;\n"
    "        if (u_static_compact != 0) {\n"
    "            vec2 e = a_normal.xy;\n"
    "            vec3 decoded = vec3(e, 1.0 - abs(e.x) - abs(e.y));\n"
    "            if (decoded.z < 0.0) decoded.xy = (1.0 - abs(decoded.yx)) * sign(decoded.xy);\n"
    "            sourceNormal = normalize(decoded);\n"
    "        }\n"
    "        vec3 N = normalize((u_mv * vec4(sourceNormal, 0.0)).xyz);\n"
    // Everything that runs straight across a triangle is worked out here, so the pixels only divide and compare.
    "#ifdef WF_LAMPS\n"
    "        v_lampNormal = N;\n"
    "#ifdef WF_BLOCKED_AT_CORNERS\n"
    "        for (int i = 0; i < WF_BLOCKERS; ++i) v_blocked[i] = u_blockFrame[i] * vec4(v_lampEye, 1.0);\n"
    "#endif\n"
    "#endif\n"
    "#ifdef WF_IMPASTO\n"
    "#ifndef WF_LAMPS\n"
    "        v_paintEye = (u_mv * vec4(a_pos, 1.0)).xyz;\n"
    "#endif\n"
    "        v_paintNormal = N;\n"
    "#endif\n"
    "#ifdef WF_METL_LAMPS\n"
    "        vec2 grain = u_static_compact != 0 ? a_grain : a_palette_dark.xy;\n"
    "        vec2 fold = grain * 2.0 - 1.0;\n"
    "        vec3 along = vec3(fold, 1.0 - abs(fold.x) - abs(fold.y));\n"
    "        if (along.z < 0.0) along.xy = (1.0 - abs(along.yx)) * vec2(fold.x < 0.0 ? -1.0 : 1.0, fold.y < 0.0 ? -1.0 : 1.0);\n"
    // No grain: any direction will do, since such a surface's highlight is round.
    "        along = grain == vec2(0.0) ? vec3(0.0, 1.0, 0.0) : (u_mv * vec4(along, 0.0)).xyz;\n"
    "        if (u_metlCrossways != 0) along = cross(N, along);\n"
    "        along -= N * dot(N, along);\n"
    "        vec3 T = along * inversesqrt(max(dot(along, along), 1e-12)), B = cross(N, T);\n"
    "        vec3 V = normalize(-(u_mv * vec4(a_pos, 1.0)).xyz);\n"
    "        float seen = dot(N, V) > 0.0 ? 1.0 : 0.0;\n"
    "#ifdef WF_METL_RELIEF\n"
    "        v_metlView = vec3(dot(V, T), dot(V, B), dot(V, N));\n"
    "#endif\n"
    "        for (int i = 0; i < WF_METL_LAMPS; ++i) {\n"
    "#ifdef WF_LAMPS\n"
    "            vec3 L = u_metlDir[i];\n"       // the lamps come first, then the suns
    "            if (i < WF_LAMPS) {\n"
    "                vec4 place = u_lampPlace[min(i, WF_LAMPS - 1)];\n"
    "                L = normalize(place.xyz - v_lampEye * place.w);\n"
    "            }\n"
    "#else\n"
    "#define L u_metlDir[i]\n"
    "#endif\n"
    "            vec3 H = normalize(L + V);\n"
    "            v_glint[i] = vec4(dot(H, T), dot(H, B), dot(H, N), seen * dot(N, L));\n"
    // A strip has no one half vector: its pixels need the way to its middle instead, which runs straight.
    "#ifdef WF_LAMP_STRIP\n"
    "            if (i < WF_LAMPS) {\n"
    "                vec4 place = u_lampPlace[min(i, WF_LAMPS - 1)];\n"
    "                vec3 to = place.xyz - v_lampEye * place.w;\n"
    "                v_glint[i].xyz = vec3(dot(to, T), dot(to, B), dot(to, N));\n"
    "            }\n"
    "#endif\n"
    "        }\n"
    "#ifdef WF_LAMP_STRIP\n"
    "        v_grain = T;\n"
    "#endif\n"
    "#endif\n"
    "#ifndef WF_INTERPOLATED\n"
    "        if (u_lighting == 2) {\n"
    "            vec3 smoothN = transpose(inverse(mat3(u_mv))) * sourceNormal;\n"
    "            v_lit = smoothN * inversesqrt(max(dot(smoothN,smoothN),1e-12));\n"
    "#ifdef WF_LAMPS\n"
    "            v_lampNormal = v_lit;\n"
    "#endif\n"
    "        } else {\n"
    "#endif\n"
    "        vec3 lit = u_ambient;\n"
    "        if (u_hemisphere.w > 0.0) {\n"
    "            float sky = 0.5 + 0.5 * dot(N, u_hemisphere.xyz);\n"
    "            vec3 tint = mix(vec3(0.82, 0.74, 0.66), vec3(1.0, 1.06, 1.14), sky);\n"
    "            lit *= mix(vec3(1.0), tint, u_hemisphere.w);\n"
    "        }\n"
    "        for (int i = 0; i < 3; ++i) {\n"
    "            lit += u_light_color[i] * max(0.0, dot(N, u_light_dir[i]));\n"
    "        }\n"
    "        v_lit = lit;\n"
    "#ifndef WF_INTERPOLATED\n"
    "        }\n"
    "#endif\n"
    "    } else {\n"
    "        v_lit = vec3(1.0);\n"
    "#ifdef WF_LAMPS\n"
    "        v_lampNormal = vec3(0.0);\n"
    "#endif\n"
    "#ifdef WF_METL_LAMPS\n"
    "        for (int i = 0; i < WF_METL_LAMPS; ++i) v_glint[i] = vec4(0.0, 0.0, 1.0, 0.0);\n"
    "#ifdef WF_METL_RELIEF\n"
    "        v_metlView = vec3(0.0, 0.0, -1.0);\n"
    "#endif\n"
    "#endif\n"
    "    }\n"
    "    if (u_fog != 0) {\n"
    "        float eye_dist = -(u_mv * vec4(a_pos, 1.0)).z;\n"
    "        v_fog_factor = clamp((u_fog_end - eye_dist) /\n"
    "                             (u_fog_end - u_fog_start), 0.0, 1.0);\n"
    "    } else {\n"
    "        v_fog_factor = 1.0;\n"
    "    }\n"
    "#ifdef WF_STYLE\n"
    "    vec3 eye = (u_mv * vec4(a_pos, 1.0)).xyz;\n"
    "    vec3 styleNormal = a_normal;\n"
    "    if (u_static_compact != 0) {\n"
    "        vec2 e = a_normal.xy;\n"
    "        vec3 decoded = vec3(e, 1.0 - abs(e.x) - abs(e.y));\n"
    "        if (decoded.z < 0.0) decoded.xy = (1.0 - abs(decoded.yx)) * sign(decoded.xy);\n"
    "        styleNormal = decoded;\n"
    "    }\n"
    "#ifndef WF_LAMPS\n"
    "    v_water_eye = eye;\n"
    "#endif\n"
    "    v_caustic = vec3(0.0);\n"
    "    if (u_fog != 0) {\n"
    "        vec3 n = u_lighting == 2 ? v_lit : transpose(inverse(mat3(u_mv))) * styleNormal;\n"
    "        vec3 worldNormal = mat3(u_eye_to_world) * n;\n"
    "        float normalLength = length(worldNormal);\n"
    "        v_caustic = vec3((u_eye_to_world * vec4(eye, 1.0)).xy,\n"
    "                         normalLength > 0.0 ? worldNormal.z / normalLength : 0.0);\n"
    "    }\n"
    "    v_absorb = vec3(1.0);\n"
    "    if (u_fog != 0 && (u_water_flags & 1) == 0 && any(greaterThan(u_absorb,vec3(0.0))))\n"
    "        v_absorb = exp(-u_absorb * length(eye));\n"
    "#endif\n"
    "}\n";

static const char* kFS =
    "#define UW2 vec2\n"               // the GLSL spellings for the shared files (see underwater.inc)
    "#define UW3 vec3\n"
#include "../underwater.inc"
#include "../cel.inc"
    "#ifdef WF_LAMPS\n"                 // one place seen from the eye for all of them, see kVS
    "in vec3 v_lampEye, v_lampNormal;\n"
    "#define v_eye v_lampEye\n"
    "#define v_paintEye v_lampEye\n"
    "#define v_water_eye v_lampEye\n"
    "#endif\n"
    "#ifdef WF_WATERCOLOR\n"
    "in vec3 v_surface;\n"
    "#ifndef WF_LAMPS\n"
    "in vec3 v_eye;\n"
    "#endif\n"
    "uniform vec4 u_watercolor;\n"
    "#define WC2 vec2\n"
    "#define WC3 vec3\n"
    "#define WC4 vec4\n"
    "#define WC_DX dFdx\n"
    "#define WC_DY dFdy\n"
#include "../watercolor.inc"
    "#endif\n"
    "in vec3  v_color;\n"
    "in vec2  v_uv;\n"
    "in vec3  v_lit;\n"
    "uniform int u_lighting;\n"
    "uniform vec3 u_ambient, u_light_dir[3], u_light_color[3];\n"
    "uniform vec4 u_hemisphere;\n"
    "vec3 diffuseLight(vec3 N, int bands, float web) {\n"
    "        vec3 lit = u_ambient;\n"
    "        if (u_hemisphere.w > 0.0) {\n"
    "            float sky = 0.5 + 0.5 * dot(N, u_hemisphere.xyz);\n"
    "            vec3 tint = mix(vec3(0.82, 0.74, 0.66), vec3(1.0, 1.06, 1.14), sky);\n"
    "            lit *= mix(vec3(1.0), tint, u_hemisphere.w);\n"
    "        }\n"
    "        for (int i = 0; i < 3; ++i) {\n"
    "            float sun = max(0.0, dot(N, u_light_dir[i]));\n"
    "#ifdef WF_STYLE\n"
    "            if (bands != 0) {\n"
    "                if (i == 0 && bands < 0) sun += web;\n"
    "                sun = celResponse(sun,float(abs(bands)));\n"
    "            }\n"
    "#endif\n"
    "            lit += u_light_color[i] * sun;\n"
    "        }\n"
    "    return lit;\n"
    "}\n"
    "in float v_fog_factor;\n"
    "in float v_opacity;\n"
    "#ifndef WF_NO_PALETTE\n"
    "in vec4 v_palette_dark;\n"
    "in vec3 v_palette_light;\n"
    "#endif\n"
    "\n"
    "#ifdef WF_SCENE\n"
    "in vec3 v_position;\n"
    "in vec2 v_uv2;\n"
    "layout(location=0) out vec4 frag;\n"
    "layout(location=1) out vec4 source;\n"
    "uniform vec4 u_fixtureMin;\n"
    "uniform vec3 u_fixtureMax;\n"
    "uniform vec4 u_localTint;\n"
    "uniform vec4 u_fixtureTint[8];\n"
    "uniform float u_receiveLocal;\n"
    "uniform vec4 u_fixtures[8];\n"
    "uniform int u_count;\n"
    "uniform vec2 u_water;\n"
    "uniform vec4 u_local;\n"
    "uniform vec3 u_boxMin, u_boxMax;\n"
    "uniform mat4 u_view;\n"
    "uniform vec4 u_effect;\n"
    "uniform sampler2D u_bake;\n"
    "uniform vec4 u_bakeUV;\n"
    "float visibility(vec3 p,vec3 ray){\n"
    "    if(u_effect.y==0.0) return 1.0;\n"
    "    vec3 a=(u_boxMin-p)/(ray+vec3(0.00001));\n"
    "    vec3 b=(u_boxMax-p)/(ray+vec3(0.00001));\n"
    "    vec3 lo=min(a,b),hi=max(a,b);\n"
    "    return max(max(lo.x,lo.y),max(lo.z,0.01)) < min(min(hi.x,hi.y),min(hi.z,1.0)) ? 0.0 : 1.0;\n"
    "}\n"
    "#else\n"
    "out vec4 frag;\n"
    "#endif\n"
    "uniform sampler2D u_tex;\n"
    "\n"
    "\n"
#include "../lamps.inc"
    "#if defined(WF_SKYI) || defined(WF_IMPASTO)\n"
    "uniform vec3 u_impasto;\n"
    "uniform sampler2D u_relief;\n"
    "uniform vec4 u_reliefUV;\n"
    "vec2 slopes(vec3 data) { return (255.0 * data.xy - 128.0) / 120.0; }\n"
    "#endif\n"
    "#ifdef WF_SKYI\n"
    "uniform vec3 u_middleBlue;\n"
    "vec3 paintedSky(vec3 pigment) {\n"
    "    vec2 uv = v_uv * u_reliefUV.xy + u_reliefUV.zw;\n"
    "    vec3 data = texture(u_relief, uv).rgb;\n"
    "    vec2 pixel = uv * vec2(textureSize(u_relief, 0));\n"
    "    float fade = 1.0 - smoothstep(1.5, 6.0, max(length(dFdx(pixel)),length(dFdy(pixel))));\n"
    "    // Light is anchored in panorama coordinates. The camera never moves the glint.\n"
    "    float a = u_impasto.x * 0.26179939;\n"
    "    vec2 light = vec2(cos(a), -0.7 + 0.25*sin(a));\n"
    "    float raised = dot(slopes(data),normalize(light))*fade*u_impasto.y;\n"
    "    vec3 blue = u_middleBlue * (0.42 + 1.25*pigment.r);\n"
    "    blue += vec3(0.63,0.65,0.56)*smoothstep(0.46,1.0,pigment.r);\n"
    "    blue += vec3(-0.02,0.05,0.09)*(pigment.b-pigment.r);\n"
    "    blue += raised * vec3(0.68,0.83,0.95);\n"
    "    // The B channel is exclusively night paint, including the surrounding rings.\n"
    "    float mask = min(data.b * 255.0/248.0, 1.0);\n"
    "    vec3 gold = mix(vec3(0.96,0.65,0.16),vec3(1.0,0.99,0.78),smoothstep(0.55,1.0,mask));\n"
    "    return mix(blue,gold,mask*u_impasto.z);\n"
    "}\n"
    "#endif\n"
    "#ifdef WF_IMPASTO\n"
    "in vec3 v_paintNormal;\n"
    "#ifndef WF_LAMPS\n"
    "in vec3 v_paintEye;\n"
    "#endif\n"
    "\n"
    "vec3 impasto(vec3 albedo) {\n"
    "    vec2 uv = v_uv * u_reliefUV.xy + u_reliefUV.zw;\n"
    "    vec2 size = vec2(textureSize(u_relief, 0));\n"
    "    vec2 dx = dFdx(uv), dy = dFdy(uv);\n"
    "    vec3 px = dFdx(v_paintEye), py = dFdy(v_paintEye);\n"
    "    float footprint = max(length(size * dx), length(size * dy));\n"
    "    float amount = u_impasto.x * (1.0 - smoothstep(1.5, 8.0, footprint));\n"
    "    float det = dx.x * dy.y - dx.y * dy.x;\n"
    "    if (amount <= 0.0 || abs(det) < 1e-12)\n"
    "        return vec3(0.0);\n"
    "\n"
    "    // Invert the UV Jacobian up to a positive scale, retaining mirrored UVs.\n"
    "    vec3 N = normalize(v_paintNormal);\n"
    "    vec3 T = (px * dy.y - py * dx.y) * sign(det);\n"
    "    vec3 B = (py * dx.x - px * dy.x) * sign(det);\n"
    "    T -= N * dot(T, N);\n"
    "    B -= N * dot(B, N);\n"
    "    if (min(dot(T,T), dot(B,B)) < 1e-24) return vec3(0.0);\n"
    "    vec3 data = textureGrad(u_relief, uv, dx, dy).rgb;\n"
    "    // Linear RGB555 expands by shifting left three bits. 128 is neutral.\n"
    "    vec2 slope = slopes(data);\n"
    "    vec3 raised = normalize(N + amount * 1.7 * (normalize(T) * slope.x + normalize(B) * slope.y));\n"
    "    vec3 V = normalize(-v_paintEye);\n"
    "    vec3 delta = vec3(0.0);\n"
    "    for (int i = 0; i < 3; ++i) {\n"
    "        vec3 L = u_light_dir[i];\n"
    "        float diffuse = max(0.0, dot(raised, L));\n"
    "        vec3 H = L + V;\n"
    "        float gloss = max(0.0, dot(raised, H) * inversesqrt(max(dot(H,H), 1e-6)));\n"
    "        float glint = u_impasto.y * amount * data.b * diffuse * pow(gloss, mix(96.0, 8.0, u_impasto.z));\n"
    "        delta += u_light_color[i] * (albedo * (diffuse - max(0.0, dot(N, L))) + glint);\n"
    "    }\n"
    "#ifdef WF_LAMPS\n"
    "    for (int i = 0; i < WF_LAMPS; ++i) {\n"
    "        vec3 to = u_lampPlace[i].xyz - v_paintEye * u_lampPlace[i].w, L = normalize(to);\n"
    "        float diffuse = max(0.0, dot(raised, L));\n"
    "#ifdef WF_LAMP_STRIP\n"
    // The place along the strip nearest to the line that the paint reflects into the eye.
    "        vec3 R = reflect(-V, raised), along = u_lampAlong[i];\n"
    "        float ahead = dot(R, along);\n"
    "        float s = (dot(R, to) * ahead - dot(to, along)) / max(dot(along, along) - ahead * ahead, 1e-6);\n"
    "        vec3 H = normalize(to + along * clamp(s, -1.0, 1.0)) + V;\n"
    "#else\n"
    "        vec3 H = L + V;\n"
    "#endif\n"
    "        float gloss = max(0.0, dot(raised, H) * inversesqrt(max(dot(H,H), 1e-6)));\n"
    "        float glint = u_impasto.y * amount * data.b * diffuse * pow(gloss, mix(96.0, 8.0, u_impasto.z));\n"
    "        delta += u_lampColor[i] * lampLight[i] * (albedo * (diffuse - max(0.0, dot(N, L))) + glint);\n"
    "    }\n"
    "#endif\n"
    "    return delta;\n"
    "}\n"
    "#endif\n"
    // Metal highlights (docs/howto/shaders.md, "Metal"). The colour below is the ordinary one; this is what is added.
    // The vertex stage has already turned each half vector into the surface's own frame, which changes slowly, so only
    // the lobe is worked out here. All three models are scaled to 1 where the half vector meets the normal, so
    // Highlight strength means the same.
    "#ifdef WF_METL\n"
    "uniform vec2 u_metlPicture;\n"       // where the chosen picture lies from the base one
    "#endif\n"
    "#ifdef WF_METL_LAMPS\n"
    "in mediump vec4 v_glint[WF_METL_LAMPS];\n"   // half vector along the grain, across it and out of the surface; how lit
    "uniform vec3 u_metlLamp[WF_METL_LAMPS];\n"
    "uniform vec4 u_metl;\n"              // strength, squared width along and across the grain, the metal's own colour
    "#ifdef WF_METL_POOL\n"
    "uniform float u_metlPool;\n"
    "#endif\n"
    "uniform vec3 u_metlTexels;\n"        // the page's size, then how far a texel under the pixel widens the highlight
    "#ifdef WF_LAMP_STRIP\n"
    // A strip's half vector for the place along it that answers best: least squares over where the highlight lies,
    // counted in its own widths, so a brushed one is followed across the grain too.
    // The surface's own frame is passed on rather than each strip in it, which would take two vectors a lamp.
    "in mediump vec3 v_grain;\n"
    "mediump vec3 stripHalf(int i, mediump vec3 to, mediump vec3 view, mediump vec2 tight, mediump mat3 frame) {\n"
    "    mediump vec3 along = u_lampAlong[i] * frame;\n"
    "    mediump vec2 off = (to.xy + view.xy * length(to)) * tight;\n"
    "    mediump float s = -dot(off, along.xy) / max(dot(along.xy * tight, along.xy), 1e-4);\n"
    "    return normalize(to + along * clamp(s, -1.0, 1.0)) + view;\n"
    "}\n"
    "#endif\n"
    "#ifdef WF_METL_RELIEF\n"
    // Relief: the picture holds the surface's tilt in the frame the corners already carry (red along the grain, green across
    // it, blue the shine), so no tangent is worked out here. `raised` is that frame tilted: grain, across it, and out.
    "in mediump vec3 v_metlView;\n"
    "uniform vec4 u_metlRelief;\n"
    "mediump mat3 raised = mat3(1.0);\n"
    "mediump float shine = 1.0;\n"
    "void raiseMetal(vec2 du, vec2 dv, mediump vec3 data) {\n"
    // Gone before its texels are smaller than a pixel by much: a cut-out has no mipmaps to calm it.
    "    mediump float amount = u_metlRelief.z * (1.0 - smoothstep(2.25, 36.0, max(dot(du, du), dot(dv, dv))));\n"
    "    mediump vec2 slope = amount * (255.0 * data.xy - 128.0) / 120.0;\n"
    // A picture laid on mirrored runs along the grain the other way.
    "    if (du.x * dv.y > du.y * dv.x) slope.x = -slope.x;\n"
    "    if (u_metlRelief.w > 0.0) slope = vec2(slope.y, -slope.x);\n"
    "    mediump vec3 n = normalize(vec3(slope, 1.0));\n"
    "    mediump float level = inversesqrt(1.0 - n.x * n.x);\n"
    "    raised = mat3(vec3(1.0, 0.0, 0.0) * level - n * (n.x * level), vec3(0.0, n.z, -n.y) * level, n);\n"
    "    shine = mix(1.0, min(data.b * 255.0 / 248.0, 1.0), min(amount, 1.0));\n"
    "}\n"
    "#endif\n"
    "mediump vec3 metalHighlight(mediump vec3 albedo, float widen) {\n"
    "    mediump float along = min(u_metl.y + widen, 1.0), across = max(u_metl.z, along);\n"
    "    mediump vec2 tight = 1.0 / vec2(along, across);\n"
    "    mediump vec3 glint = vec3(0.0);\n"
    "#ifdef WF_METL_POOL\n"
    "    mediump vec3 pool = vec3(0.0);\n"
    "#endif\n"
    "#ifdef WF_LAMP_STRIP\n"
    // Not made whole again between corners: at the hub of a turned disc the grain points every way, and shrinks to nothing.
    "    mediump mat3 frame = mat3(v_grain, cross(v_lampNormal, v_grain), v_lampNormal);\n"
    "#ifdef WF_METL_RELIEF\n"
    "    frame = frame * raised;\n"
    "#endif\n"
    "    mediump vec3 view = normalize(-v_lampEye) * frame;\n"
    "#endif\n"
    "#ifdef WF_METL_RELIEF\n"
    "    mediump vec3 eye = normalize(v_metlView), turned = vec3(0.0);\n"
    "#endif\n"
    "    for (int i = 0; i < WF_METL_LAMPS; ++i) {\n"
    "        mediump vec3 h = v_glint[i].xyz;\n"
    "#ifdef WF_METL_RELIEF\n"
    // How far the tilted surface faces this light. The light's way is the eye's, mirrored in the half vector; the part
    // straight out of the surface comes from the corners as it is, so that no tilt changes nothing.
    "        mediump vec3 way = h * inversesqrt(dot(h, h));\n"
    "#ifdef WF_LAMP_STRIP\n"
    "        if (i >= WF_LAMPS)\n"
    "#endif\n"
    "        way = 2.0 * dot(eye, way) * way - eye;\n"
    "        mediump float facing = v_metlView.z > 0.0 ? max(dot(way.xy, raised[2].xy) + v_glint[i].w * raised[2].z, 0.0) : 0.0;\n"
    "        h = h * raised;\n"
    "#else\n"
    "        mediump float facing = max(v_glint[i].w, 0.0);\n"
    "#endif\n"
    // Interpolated between corners it is no longer a unit vector, so its own length is the measure.
    "        h *= h;\n"
    "#ifdef WF_LAMP_STRIP\n"
    "        if (i < WF_LAMPS) {\n"
    "#ifdef WF_METL_RELIEF\n"
    "            h = stripHalf(min(i, WF_LAMPS - 1), v_glint[i].xyz * raised, view, tight, frame);\n"
    "#else\n"
    "            h = stripHalf(min(i, WF_LAMPS - 1), v_glint[i].xyz, view, tight, frame);\n"
    "#endif\n"
    "            h *= h;\n"
    "        }\n"
    "#endif\n"
    "        mediump float whole = h.x + h.y + h.z;\n"
    "#ifdef WF_METL_BLINN\n"
    "        mediump float shape = pow(h.z / whole, tight.x - 1.0);\n"
    "#else\n"
    "        mediump float shape = whole / (h.x * tight.x + h.y * tight.y + h.z);\n"
    "        shape *= shape;\n"
    "#endif\n"
    "#ifdef WF_LAMPS\n"
    "        mediump float reaches = i < WF_LAMPS ? lampLight[min(i, WF_LAMPS - 1)] : 1.0;\n"
    "        shape *= reaches;\n"
    "#else\n"
    "        const mediump float reaches = 1.0;\n"
    "#endif\n"
    "        glint += u_metlLamp[i] * (facing * shape);\n"
    "#ifdef WF_METL_POOL\n"
    // Reflections: the lamp again, blurred into a wide pool that does not follow the highlight's own size. A mirror keeps
    // a lamp's brightness however slanted it is, so this fades only close to the edge of what the lamp reaches.
    "        mediump float soft = whole / (h.x * 9.0 + h.y * 2.5 + h.z);\n"
    "        pool += u_metlLamp[i] * (min(4.0 * facing, 1.0) * reaches * soft * soft);\n"
    "#endif\n"
    "#ifdef WF_METL_RELIEF\n"
    "        turned += u_metlLamp[i] * (reaches * (facing - max(v_glint[i].w, 0.0)));\n"
    "#endif\n"
    "    }\n"
    "    mediump vec3 hue = albedo / max(max(albedo.r, max(albedo.g, albedo.b)), 0.004);\n"
    "    glint *= u_metl.x * mix(vec3(1.0), hue, u_metl.w);\n"
    "#ifdef WF_METL_POOL\n"
    "    glint += u_metlPool * pool * hue;\n"     // metal colours what it mirrors
    "#endif\n"
    "#ifdef WF_METL_RELIEF\n"
    // The ordinary light in the colour so far fell on the level surface.
    "    return albedo * turned + shine * glint;\n"
    "#else\n"
    "    return glint;\n"
    "#endif\n"
    "}\n"
    "#endif\n"
    "#ifdef WF_PLANAR\n"
    "in float v_height; uniform float u_coverage; uniform sampler2D u_mirror; uniform vec4 u_window;\n"
    "#endif\n"
    "uniform sampler2D u_index_palette;\n"
    "uniform int u_indexed;\n"
    "uniform int u_use_tex;\n"
    "#ifndef WF_TEX_MODE\n"
    "#define WF_TEX_MODE u_use_tex\n"
    "#endif\n"
    "uniform int u_alpha_cutout;\n"
    "uniform int u_fog;\n"
    "uniform vec3 u_fog_color;\n"
    "#ifdef WF_STYLE\n"
    "in vec3 v_absorb;\n"
    "in vec3 v_caustic;\n"
    "#ifndef WF_LAMPS\n"
    "in vec3 v_water_eye;\n"
    "#endif\n"
    "uniform vec3 u_absorb;\n"
    "uniform int u_water_flags;\n"
    "uniform int u_toon_bands;\n"
    "uniform vec3 u_caustic;\n"   // strength, radians per world unit, level time
    "#define WF_LIT style_lit\n"
    "#else\n"
    "#define WF_LIT diffuse\n"
    "#endif\n"
    "void main()\n"
    "{\n"
    "#ifdef WF_DEPTH_ONLY\n"
    "    if (WF_TEX_MODE == 0) { frag = vec4(0.0); return; }\n"
    "#endif\n"
    "#ifdef WF_METL_LAMPS\n"
    // Before any discard: a derivative after one is undefined. Texels under one pixel: a part drawn small gets a wider
    // highlight, which moves smoothly instead of flickering.
    "    vec2 du = dFdx(v_uv) * u_metlTexels.xy, dv = dFdy(v_uv) * u_metlTexels.xy;\n"
    "    float widen = u_metlTexels.z * max(dot(du, du), dot(dv, dv));\n"
    "    vec3 metal = v_color;\n"
    "#ifdef WF_METL_RELIEF\n"
    "    mediump vec3 slopes = texture(u_tex, v_uv + u_metlRelief.xy).rgb;\n"
    "#endif\n"
    "#endif\n"
    "    vec3 N = v_lit * inversesqrt(max(dot(v_lit,v_lit),1e-12));\n"
    "#ifdef WF_STYLE\n"
    "    float web = u_fog != 0 ? waterWeb(v_caustic,u_caustic) : 0.0;\n"
    "    int bands = u_lighting == 2 ? u_toon_bands : 0;\n"
    "    vec3 style_lit = u_lighting == 2 ? diffuseLight(N,bands,web) : v_lit;\n"
    "    if (bands >= 0) style_lit += vec3(web);\n"
    "#elif defined(WF_INTERPOLATED)\n"
    "    vec3 diffuse = v_lit;\n"
    "#else\n"
    "    vec3 diffuse = u_lighting == 2 ? diffuseLight(N,0,0.0) : v_lit;\n"
    "#endif\n"
    // Joins the light before the surface colour does, so a lamp needs no room light to show. A cut-out waits until the
    // holes are gone: what is thrown away needs no light.
    "#ifdef WF_LAMPS\n"
    "    vec3 lampN = v_lampNormal * inversesqrt(max(dot(v_lampNormal,v_lampNormal),1e-12));\n"
    "#ifdef WF_STYLE\n"
    "#define WF_JOIN_LAMPS style_lit += lampDiffuse(lampN, bands)\n"
    "#else\n"
    "#define WF_JOIN_LAMPS diffuse += lampDiffuse(lampN, 0)\n"
    "#endif\n"
    "    if (WF_TEX_MODE == 0) WF_JOIN_LAMPS;\n"
    "#endif\n"
    "    vec4 c = vec4(v_color * WF_LIT, 1.0);\n"
    "    if (WF_TEX_MODE != 0) {\n"
    "        float is_white = step(0.99, min(v_color.r, min(v_color.g, v_color.b)));\n"
    "#ifdef WF_METL\n"
    "        vec4 texel = texture(u_tex, v_uv + u_metlPicture);\n"
    "#else\n"
    "        vec4 texel = texture(u_tex, v_uv);\n"
    "#endif\n"
    "        if (u_indexed != 0) {\n"
    "            ivec2 dims = textureSize(u_tex, 0);\n"
    "            ivec2 p = clamp(ivec2(floor(v_uv * vec2(dims))), ivec2(0), dims - 1);\n"
    "            vec4 index_texel = texelFetch(u_tex, p, 0);\n"
    "            int hi = int(floor(index_texel.r * 255.0 + 0.5)) / 8;\n"
    "            int lo = int(floor(index_texel.g * 255.0 + 0.5)) / 8;\n"
    // The table's colour, with the index texel's own alpha: a zero (black)
    // index texel is a hole for an ALPHA_CUTOUT material, as in a direct one.
    "            texel = vec4(texelFetch(u_index_palette, ivec2(hi * 8 + lo, 0), 0).rgb, index_texel.a);\n"
    "        }\n"
    "#ifndef WF_OPAQUE\n"
    "        if (u_alpha_cutout != 0 && (is_white > 0.5 || (WF_TEX_MODE & 2) != 0) && texel.a < 0.5) discard;\n"
    "#endif\n"
    "#ifdef WF_DEPTH_ONLY\n"
    "        frag = vec4(0.0); return;\n"
    "#endif\n"
    "#ifdef WF_LAMPS\n"
    "        WF_JOIN_LAMPS;\n"
    "#endif\n"
    // WF_NO_PALETTE drops the palette branch for batches whose every vertex
    // has the palette disabled (v_palette_dark.a == 0): the same expression
    // the palette-capable program evaluates for those vertices.
    "#ifdef WF_NO_PALETTE\n"
    "        vec3 albedo = ((WF_TEX_MODE & 2) != 0 ? texel.rgb * v_color : mix(v_color, texel.rgb, is_white));\n"
    "#else\n"
    "        vec3 albedo = v_palette_dark.a > 0.5 ? mix(v_palette_dark.rgb, v_palette_light, clamp((texel.r - 0.08) / 0.85, 0.0, 1.0)) : ((WF_TEX_MODE & 2) != 0 ? texel.rgb * v_color : mix(v_color, texel.rgb, is_white));\n"
    "#endif\n"
    "        c = vec4(albedo * WF_LIT, 1.0);\n"
    "#ifdef WF_SKYI\n"
    "        c = vec4(paintedSky(texel.rgb), 1.0);\n"
    "#endif\n"
    "#ifdef WF_IMPASTO\n"
    "        c.rgb += impasto(albedo) * is_white;\n"
    "#endif\n"
    "#ifdef WF_METL_LAMPS\n"
    "        metal = albedo;\n"
    "#endif\n"
    "    }\n"
    "#ifdef WF_METL_LAMPS\n"
    "#ifdef WF_METL_RELIEF\n"
    "    raiseMetal(du, dv, slopes);\n"         // the sums wait until the holes are gone
    "#endif\n"
    "    c.rgb += metalHighlight(metal, widen);\n"
    "#endif\n"
    "#ifdef WF_STYLE\n"
    "    bool underwater = u_fog != 0 && any(greaterThan(u_absorb, vec3(0.0)));\n"
    "    bool fog = waterFog(u_water_flags,underwater);\n"
    "    if (u_fog != 0 && fog && !underwater) c.rgb = mix(u_fog_color,c.rgb,v_fog_factor);\n"
    "#else\n"
    "    if (u_fog != 0) c.rgb = mix(u_fog_color, c.rgb, v_fog_factor);\n"
    "#endif\n"
    "    c.a = v_opacity;\n"
    "\n"
    "#ifdef WF_SCENE\n"
    "#ifdef WF_SKIP_LOCAL\n"
    "    vec3 spill=vec3(0.0), glowReflection=vec3(0.0);\n"
    "#else\n"
    "    vec3 p=transpose(mat3(u_view))*(v_position-u_view[3].xyz);\n"
    "    vec3 ray=u_local.xyz-p;\n"
    "    float d2=dot(ray,ray);\n"
    "    vec3 normal=cross(dFdx(p),dFdy(p));\n"
    "    bool cull=u_fixtureMin.w>0.0;\n"
    "    float power=0.0;\n"
    "    if(!cull || (d2<u_localTint.w && u_local.w>0.0)){\n"
    "        float incidence=max(0.0,dot(normal,ray)*inversesqrt(max(1e-16,dot(normal,normal)*d2)));\n"
    "        power=u_local.w*incidence*visibility(p,ray)*max(0.0,1.0-d2/u_localTint.w)/(0.65+d2);\n"
    "    }\n"
    "    vec3 spill=u_localTint.rgb*power;\n"
    "    if(!cull || (all(greaterThanEqual(p,u_fixtureMin.xyz)) && all(lessThanEqual(p,u_fixtureMax))))\n"
    "    for(int i=0;i<u_count;i++){\n"
    "        vec3 r=u_fixtures[i].xyz-p;\n"
    "        float dist=dot(r,r);\n"
    "        if(cull && dist>=u_fixtureTint[i].w) continue;\n"
    "        float facing=max(0.0,dot(normal,r)*inversesqrt(max(1e-16,dot(normal,normal)*dist)));\n"
    "        spill+=u_fixtureTint[i].rgb*u_fixtures[i].w*facing*max(0.0,1.0-dist/u_fixtureTint[i].w)/(1.0+dist);\n"
    "    }\n"
    "    spill*=u_receiveLocal;\n"
    "    vec3 glowReflection=vec3(0.0);\n"
    "    if(u_receiveLocal>0.0 && u_water.x>0.0 && u_local.w>0.0){\n"
    "        vec3 eye=-transpose(mat3(u_view))*v_position;\n"
    "        vec3 reflected=reflect(-normalize(eye),vec3(0,0,1));\n"
    "        float ripple=sin(18.0*p.y+u_water.y+sin(p.x*3.7))+0.5*sin(41.0*p.y-u_water.y);\n"
    "        vec3 delta=normalize(ray)-reflected;\n"
    "        float streak=exp(-55.0*dot(delta.xy,delta.xy)-3.0*delta.z*delta.z);\n"
    "        glowReflection=vec3(1.0,0.39,0.055)*0.22*streak*max(0.0,ripple)*u_water.x*u_local.w*visibility(p,ray);\n"
    "    }\n"
    "#endif\n"
    "    vec3 base=c.rgb*c.rgb;\n"
    "    if(u_effect.z>0.0) {\n"
    "        vec3 bake=texture(u_bake,v_uv2*u_bakeUV.xy+u_bakeUV.zw).rgb;\n"
    "        base*=2.0*bake;\n"
    "    }\n"
    "    source=vec4(base*u_effect.x,c.a);\n"
    "    c.rgb=base+source.rgb+sqrt(base)*spill+glowReflection;\n"
    "    if(u_effect.w==3.0) c.rgb=spill;\n"
    "#endif\n"
    "#ifdef WF_WATERCOLOR\n"
    "    if (u_watercolor.x > 0.0) {\n"
    "#ifdef WF_SCENE\n"
    "        if (u_effect.w != 3.0)\n"
    "            c.rgb = watercolor(c.rgb, v_surface, v_eye, gl_FragCoord.xy, u_watercolor);\n"
    "#else\n"
    "        c.rgb = sqrt(watercolor(c.rgb*c.rgb, v_surface, v_eye, gl_FragCoord.xy, u_watercolor));\n"
    "#endif\n"
    "    }\n"
    "#endif\n"
    "#ifdef WF_STYLE\n"
    "    if (underwater) {\n"
    "        vec3 T = waterTransmission(u_water_flags,u_absorb,v_water_eye,v_absorb,v_fog_factor);\n"
    "        vec3 haze = u_fog_color * u_fog_color;\n"
    "#ifdef WF_SCENE\n"
    "        source.rgb *= T;\n"
    "        c.rgb = mix(haze,c.rgb,T);\n"
    "#else\n"
    "        c.rgb = sqrt(mix(haze,c.rgb*c.rgb,T));\n"
    "#endif\n"
    "    }\n"
    "#endif\n"
    "#ifdef WF_PLANAR\n"
    "    if (u_coverage >= 0.0) {\n"
    "        vec2 mask = texture(u_tex,v_uv).rg;\n"
    "        if (mask.r > u_coverage) discard;\n"
    "        c.rgb = v_color * mask.g;\n"
    "    } else if (u_window.z == 0.0 && v_height < 0.0) discard;\n"
    "    if (u_window.z > 0.0) {\n"
    "        vec4 mirror = texture(u_mirror,(gl_FragCoord.xy-u_window.xy)*u_window.zw);\n"
    "        c.rgb=mix(c.rgb,mirror.rgb,0.66*mirror.a);\n"
    "    }\n"
    "#endif\n"
    "    frag=c;\n"
    "}\n";

struct Vert
{
    float x, y, z;
    float r, g, b;
    float u, v;
    float nx, ny, nz;
    float opacity;
    float paletteDark[4]; // RGB endpoints plus enabled flag.
    float paletteLight[3];
};
static_assert(sizeof(Vert) == 76, "legacy streaming vertex must remain 76 bytes");

// ---- matrix helpers (all column-major, GL convention) -----------------------

static void Mat4Identity(float m[16])
{
    std::memset(m, 0, sizeof(float) * 16);
    m[0] = m[5] = m[10] = m[15] = 1.0f;
}

static void Mat4Perspective(float fovDegY, float aspect, float nz, float fz,
                            float out[16])
{
    const float f = 1.0f / std::tan((fovDegY * 0.5f) * (3.14159265358979323846f / 180.0f));
    std::memset(out, 0, sizeof(float) * 16);
    out[0]  = f / aspect;
    out[5]  = f;
    out[10] = (fz + nz) / (nz - fz);
    out[11] = -1.0f;
    out[14] = (2.0f * fz * nz) / (nz - fz);
}

// out = a * b, column-major.
static void Mat4Multiply(const float a[16], const float b[16], float out[16])
{
    float r[16];
    for (int c = 0; c < 4; ++c)
        for (int rr = 0; rr < 4; ++rr)
            r[c*4+rr] = a[0*4+rr]*b[c*4+0] + a[1*4+rr]*b[c*4+1]
                      + a[2*4+rr]*b[c*4+2] + a[3*4+rr]*b[c*4+3];
    std::memcpy(out, r, sizeof(r));
}

// Matrix34 (WF's 3x4) to GL 4x4 column-major is WfMatrix34ToGL in
// gfx/backface_cull.hp, shared with the static-mesh cull so both see the same
// bits.

// The unchanged streaming vertex. Baked meshes use this layout only when a
// source color or normal cannot be represented by the compact layout.
static void PackVert(Vert& dst, const RBVertex& v, float nx, float ny, float nz,
                     float opacity, bool paletteEnabled, unsigned paletteDark, unsigned paletteLight)
{
    dst.x = v.x; dst.y = v.y; dst.z = v.z;
    dst.r = v.r; dst.g = v.g; dst.b = v.b;
    dst.u = v.u; dst.v = v.v;
    v.ShadingNormal(nx, ny, nz);
    dst.nx = nx; dst.ny = ny; dst.nz = nz;
    dst.opacity = opacity;
    for (int i=0;i<3;++i) {
        const int shift=16-8*i;
        dst.paletteDark[i]=float((paletteDark>>shift)&255)/255.f;
        dst.paletteLight[i]=float((paletteLight>>shift)&255)/255.f;
    }
    // LMAP excludes palette modulation. Use two inactive lanes on the
    // streaming path, retaining the existing 76-byte vertex format.
    if (!paletteEnabled) {
        dst.paletteDark[0]=float(v.uv2 & 65535)/65535.f;
        dst.paletteDark[1]=float(v.uv2 >> 16)/65535.f;
    }
    dst.paletteDark[3]=paletteEnabled ? 1.f : 0.f;
}

static void SetupStaticVertexAttribs()
{
    const GLsizei stride=sizeof(wf_compact_vertex::Vertex);
    glEnableVertexAttribArray(0);
    glVertexAttribPointer(0,3,GL_FLOAT,GL_FALSE,stride,(void*)offsetof(wf_compact_vertex::Vertex,x));
    glEnableVertexAttribArray(1);
    glVertexAttribPointer(1,4,GL_UNSIGNED_BYTE,GL_TRUE,stride,(void*)offsetof(wf_compact_vertex::Vertex,r));
    glEnableVertexAttribArray(2);
    glVertexAttribPointer(2,2,GL_FLOAT,GL_FALSE,stride,(void*)offsetof(wf_compact_vertex::Vertex,u));
    glEnableVertexAttribArray(3);
    glVertexAttribPointer(3,2,GL_SHORT,GL_TRUE,stride,(void*)offsetof(wf_compact_vertex::Vertex,ox));
    glDisableVertexAttribArray(4);
    glDisableVertexAttribArray(5);
    glDisableVertexAttribArray(6);
}

// Vertex attribute layout for the streaming VAO and legacy baked meshes.
static void SetupVertexAttribs()
{
    const GLsizei stride = sizeof(Vert);
    glEnableVertexAttribArray(0);
    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride,
                          (void*)offsetof(Vert, x));
    glEnableVertexAttribArray(1);
    glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, stride,
                          (void*)offsetof(Vert, r));
    glEnableVertexAttribArray(2);
    glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, stride,
                          (void*)offsetof(Vert, u));
    glEnableVertexAttribArray(3);
    glVertexAttribPointer(3, 3, GL_FLOAT, GL_FALSE, stride,
                          (void*)offsetof(Vert, nx));
    glEnableVertexAttribArray(4);
    glVertexAttribPointer(4, 1, GL_FLOAT, GL_FALSE, stride,
                          (void*)offsetof(Vert, opacity));

    glEnableVertexAttribArray(5);
    glVertexAttribPointer(5, 4, GL_FLOAT, GL_FALSE, stride,
                          (void*)offsetof(Vert, paletteDark));
    glEnableVertexAttribArray(6);
    glVertexAttribPointer(6, 3, GL_FLOAT, GL_FALSE, stride,
                          (void*)offsetof(Vert, paletteLight));
}

// A page contains up to 16 small meshes of the same layout and size class.
// The slot is implicit in gl_VertexID, including when the exact face test
// leaves holes. 16 pairs of mat4s fit the ES 3 minimum vertex uniform budget.
struct StaticPage {
    static constexpr unsigned slots = 16;
    static constexpr unsigned block = 64, maxTriangles = 512;
    static_assert(maxTriangles % block == 0 && slots * maxTriangles * 3 <= 65536,
                  "page indices must fit in 16 bits");
    GLuint buffer;
    unsigned slotVertices, used;
    bool compact;
    size_t bytes;
};

// A static mesh owns a VBO or one slot within a shared VBO (3 vertices per
// triangle, in the order given to CreateStaticMesh), and a VAO that binds it and an index buffer
// re-filled per draw with the surviving triangles. Normally all mesh VAOs
// share the backend's index buffer; the measurement switch restores per-mesh
// ownership. `generation` is the GL
// context generation it was created in: after an Android surface loss the
// names are dead and the handle only frees its bookkeeping.
struct StaticMeshGL
{
    wf_frustum::Bounds bounds;
    StaticPage* page = nullptr;
    unsigned slot = 0;
    unsigned firstVertex() const { return page ? page->slotVertices * slot : 0; }
    GLuint vao = 0, vbo = 0, ibo = 0;
    unsigned generation = 0;
    int triangles = 0;
    bool index32 = false;       // more than 65536 vertices
    bool sharedIndex = false;  // backend owns ibo; mesh only holds a reference
    bool compact = false;      // unsupported source colors keep the legacy layout
    size_t vboBytes = 0;
    size_t iboBytes = 0;        // largest index upload so far
};

// ---- shader compile helpers -------------------------------------------------

// TryCompileShader / TryLinkProgram: non-aborting variants. Return 0 on
// failure and write the GL log into `log_out`. The aborting wrappers below
// keep the original startup-fatal behavior for LazyInit.
static GLuint TryCompileShader(GLenum type, const char* src, std::string& log_out)
{
    const char* parts[2] = { kShaderHeader, src };
    GLuint s = glCreateShader(type);
    glShaderSource(s, 2, parts, nullptr);
    glCompileShader(s);
    GLint ok = 0;
    glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
    if (!ok)
    {
        char log[2048] = { 0 };
        glGetShaderInfoLog(s, sizeof(log) - 1, nullptr, log);
        log_out = log;
        glDeleteShader(s);
        return 0;
    }
    return s;
}

static GLuint TryLinkProgram(GLuint vs, GLuint fs, std::string& log_out)
{
    GLuint p = glCreateProgram();
    glAttachShader(p, vs);
    glAttachShader(p, fs);
    glLinkProgram(p);
    GLint ok = 0;
    glGetProgramiv(p, GL_LINK_STATUS, &ok);
    if (!ok)
    {
        char log[2048] = { 0 };
        glGetProgramInfoLog(p, sizeof(log) - 1, nullptr, log);
        log_out = log;
        glDeleteProgram(p);
        return 0;
    }
    glDetachShader(p, vs);
    glDetachShader(p, fs);
    return p;
}

static GLuint CompileShader(GLenum type, const char* src)
{
    std::string log;
    GLuint s = TryCompileShader(type, src, log);
    if (!s)
    {
        std::fprintf(stderr, "modern backend: shader compile failed:\n%s\n", log.c_str());
        std::abort();
    }
    return s;
}

static GLuint LinkProgram(GLuint vs, GLuint fs)
{
    std::string log;
    GLuint p = TryLinkProgram(vs, fs, log);
    if (!p)
    {
        std::fprintf(stderr, "modern backend: program link failed:\n%s\n", log.c_str());
        std::abort();
    }
    return p;
}

// ---- the backend ------------------------------------------------------------

#include "lighting_timers.inc"
#include "scene_lighting.inc"

class ModernRendererBackend : public RendererBackend
{
public:
    ModernRendererBackend()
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

    void PlanarCullEye(float* mv) const override {
        if (_reflecting)
            for (int i=0;i<3;++i) mv[12+i] += 2*_plane[i]*_plane[3];
    }

    void PlanarMask(float value) override {
        Flush();
        _coverage=value;
    }
    bool SupportsPlanarMask() override {
        if (_scene.active || _customProgram || _mirrorFailed) return false;
        if (!_mirrorProgram) {
            const std::string defs = "#define WF_PLANAR 1\n";
            _mirrorProgram = SceneLighting::link((defs+kVS).c_str(),(defs+kFS).c_str());
            if (!_mirrorProgram) { _mirrorFailed=true; return false; }
            _mirrorUniforms = FetchUniformLocations(_mirrorProgram);
            _planeLocation=glGetUniformLocation(_mirrorProgram,"u_plane");
            _windowLocation=glGetUniformLocation(_mirrorProgram,"u_window");
            _mirrorLocation=glGetUniformLocation(_mirrorProgram,"u_mirror");
            _coverageLocation=glGetUniformLocation(_mirrorProgram,"u_coverage");
        }
        return true;
    }
    // Lamp-lit solid faces and metal with relief or reflections, depth only (see renderer_backend.hp). Those are known by the frame before. Flush leaves out whatever it cannot place exactly.
    bool BeginDepthFirst() override {
        const bool worthIt = _lamps.count || _dearDrawn;
        _dearDrawn = false;
        if (!worthIt || !_lightingEnabled || _customProgram || _scene.active || _reflecting || _mattePass ||
            _probe != Workload::Disabled) return false;
        Flush();
        _depthFirst = true;
        glColorMask(GL_FALSE,GL_FALSE,GL_FALSE,GL_FALSE);
        return true;
    }
    void EndDepthFirst() override {
        Flush();
        _depthFirst = false;
        glColorMask(GL_TRUE,GL_TRUE,GL_TRUE,GL_TRUE);
        _depthLaid = true;              // until the matte pass or the frame ends
    }
    bool BeginPlanar(int divisor, const float* plane) override {
        if (_scene.active || _customProgram || !_textCaptured || _reflecting) return false;
        const float len = std::sqrt(plane[0]*plane[0]+plane[1]*plane[1]+plane[2]*plane[2]);
        if (!(len > 0.0001f)) return false;
        Flush();
        if (!SupportsPlanarMask()) return false;
        // Transform the plane into eye space. The ordinary model-view still
        // supplies lighting and signed distances. Only projection is mirrored.
        _plane[3] = plane[3]/len;
        for (int i=0;i<3;++i) {
            _plane[i] = (_textView[i]*plane[0]+_textView[4+i]*plane[1]+_textView[8+i]*plane[2])/len;
            _plane[3] -= _plane[i]*_textView[12+i];
        }
        glGetIntegerv(GL_VIEWPORT,_window);
        glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING,&_previousTarget);
        const int w=_window[2]/divisor, h=_window[3]/divisor;
        if (w<1 || h<1) return false;
        if (w!=_mirror.w || h!=_mirror.h) {
            _mirror.release();
            GLint bound, depth;
            glGetIntegerv(GL_TEXTURE_BINDING_2D,&bound);
            glGetIntegerv(GL_RENDERBUFFER_BINDING,&depth);
            glGenFramebuffers(1,&_mirror.surface);
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER,_mirror.surface);
            SceneLighting::attach(_mirror.color,w,h,GL_COLOR_ATTACHMENT0,false);
            glGenRenderbuffers(1,&_mirror.depth);
            glBindRenderbuffer(GL_RENDERBUFFER,_mirror.depth);
            glRenderbufferStorage(GL_RENDERBUFFER,GL_DEPTH_COMPONENT24,w,h);
            glFramebufferRenderbuffer(GL_DRAW_FRAMEBUFFER,GL_DEPTH_ATTACHMENT,GL_RENDERBUFFER,_mirror.depth);
            glBindRenderbuffer(GL_RENDERBUFFER,depth);
            glBindTexture(GL_TEXTURE_2D,bound);
            if (glCheckFramebufferStatus(GL_DRAW_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE) {
                glBindFramebuffer(GL_DRAW_FRAMEBUFFER,_previousTarget);
                _mirror.release();
                return false;
            }
            _mirror.w=w; _mirror.h=h;
            std::fprintf(stderr,"Planar reflection target %d x %d\n",w,h);
        } else glBindFramebuffer(GL_DRAW_FRAMEBUFFER,_mirror.surface);
        glViewport(0,0,w,h);
        _scissored=glIsEnabled(GL_SCISSOR_TEST);
        glDisable(GL_SCISSOR_TEST);
        glGetIntegerv(GL_FRONT_FACE,&_front);
        glFrontFace(_front==GL_CCW ? GL_CW : GL_CCW);
        GLboolean depthWrite;
        glGetBooleanv(GL_DEPTH_WRITEMASK,&depthWrite);
        glDepthMask(GL_TRUE);
        const GLfloat blank[4]={}, farDepth=1;
        glClearBufferfv(GL_COLOR,0,blank);
        glClearBufferfv(GL_DEPTH,0,&farDepth);
        glDepthMask(depthWrite);
        _mirrorUsed=true;
        _reflecting=true;
        _mvpDirty=true;
        return true;
    }
    void EndPlanar() override {
        Flush();
        _reflecting=false;
        _mvpDirty=true;
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER,_previousTarget);
        glViewport(_window[0],_window[1],_window[2],_window[3]);
        glFrontFace(_front);
        if (_scissored) glEnable(GL_SCISSOR_TEST);
    }
    void PlanarReceiver(bool active) override {
        Flush();
        _receiver=active;
    }

    void SetProjection(float fovDegY, float aspect,
                       float nearZ, float farZ) override
    {
        Flush();
        Mat4Perspective(fovDegY, aspect, nearZ, farZ, _proj);
        std::memcpy(_baseProjection, _proj, sizeof(_proj));
        _visibleLights.count = -1;
        _mvpDirty = true;
    }

    void SetScreenDrift(const wfview::DriftFrame& frame) override
    {
        Flush();
        std::memcpy(_proj, _baseProjection, sizeof(_proj));
        if (frame.active()) frame.apply(_proj);
        _visibleLights.count = -1;
        _mvpDirty = true;
    }

    void SetModelView(const Matrix34& m) override
    {
        // A queued page has already captured its own matrices.
        if (!_slots) Flush();
        WfMatrix34ToGL(m, _mv);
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
        _ambient[0] = r;
        _ambient[1] = g;
        _ambient[2] = b;
    }

    void SetDirLight(int index,
                     float dirX, float dirY, float dirZ,
                     float r, float g, float b) override
    {
        if (index < 0 || index >= RB_MAX_LIGHTS) return;
        Flush();
        // Transform world-space direction into eye space using current mv's
        // upper 3x3 (GL fixed-function does this via glLightfv GL_POSITION).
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

    // Into eye space, and into each blocker's frame, once a camera: what is left for a draw is to pick a program.
    void SetLamps(const RBLamps& scene) override
    {
        if (!scene.lamps && !_lamps.count) return;
        Flush();
        _lamps = {};
        auto turn = [this](const float* v, float* out) {
            for (int r = 0; r < 3; ++r) out[r] = _mv[r]*v[0] + _mv[4+r]*v[1] + _mv[8+r]*v[2];
        };
        auto dot = [](const float* a, const float* b) { return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]; };
        bool shaded = false;
        for (int n = 0; n < scene.lamps; ++n) {
            const RBLamp& lamp = scene.lamp[n];
            const float* colour = _lightColor[lamp.slot];
            if (colour[0] <= 0 && colour[1] <= 0 && colour[2] <= 0) continue;       // dark: costs nothing
            const int i = _lamps.count++;
            _lamps.slot[i] = lamp.slot;
            const bool sun = lamp.reach <= 0;
            const float scale = sun ? .1f : 1.f, size = lamp.size * scale;         // a sun is measured ten units away
            turn(lamp.place, _lamps.place[i]);
            for (int r = 0; r < 3; ++r) _lamps.place[i][r] = sun ? _lightDir[lamp.slot][r] : _lamps.place[i][r] + _mv[12+r];
            _lamps.place[i][3] = sun ? 0.f : 1.f;
            const float fall[4] = {sun ? 1.f : lamp.power, sun ? 0.f : 1.f / (lamp.reach * lamp.reach),
                                   sun ? 0.f : lamp.power / lamp.limit, lamp.shadows ? size : -1.f};   // power / (d² + power / limit)
            std::memcpy(_lamps.fall[i], fall, sizeof(fall));
            turn(lamp.axis, _lamps.cone[i]);
            _lamps.cone[i][3] = lamp.cone > 0 ? std::cos(lamp.cone) : -2.f;        // -2: every direction is inside
            turn(lamp.along, _lamps.along[i]);
            for (float& v : _lamps.along[i]) v *= scale;
            _lamps.beam |= lamp.cone > 0;
            _lamps.strip |= dot(lamp.along, lamp.along) > 0;
            shaded |= lamp.shadows;
        }
        if (!_lamps.count || !shaded) return;
        _lamps.blockers = scene.blockers;
        for (int j = 0; j < scene.blockers; ++j) {
            const RBBlocker& b = scene.blocker[j];
            float axis[3][3], centre[3], *m = _lamps.blockFrame[j];
            for (int k = 0; k < 3; ++k) turn(b.frame + 3*k, axis[k]);
            turn(b.frame + 9, centre);
            for (int r = 0; r < 3; ++r) centre[r] += _mv[12+r];
            for (int k = 0; k < 3; ++k) {
                for (int c = 0; c < 3; ++c) m[3*c+k] = axis[k][c];
                m[9+k] = -dot(axis[k], centre);
            }
            for (int i = 0; i < _lamps.count; ++i) {
                float* lamp = _lamps.blockLamp[i*scene.blockers + j];
                for (int k = 0; k < 3; ++k) lamp[k] = dot(axis[k], _lamps.place[i]) + m[9+k] * _lamps.place[i][3];
                lamp[3] = _lamps.place[i][3];
            }
            const bool flat = b.shape == RBBlocker::Ring || b.shape == RBBlocker::Disc;
            const float inner = b.shape == RBBlocker::Ring ? std::max(b.inner, 1e-3f) : -1e3f;         // a disc: no hole
            const float shape[4] = {flat ? b.radius * .5f : b.radius, .5f / b.radius, inner * .5f, .5f / inner};
            std::memcpy(_lamps.blockShape[j], shape, sizeof(shape));
            _lamps.blockThick[j] = b.length * .5f;
            _lamps.shapes[j] = b.shape == RBBlocker::Sphere ? 1 : b.shape == RBBlocker::Capsule ? 2 : 0;
        }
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
        _fogColor[0] = r;
        _fogColor[1] = g;
        _fogColor[2] = b;
        _fogStart = start;
        _fogEnd   = end;
    }

    // Style shading (S1-S3). An inactive record while already inactive is a
    // no-op: no flush, no state, so levels without style draw as before.
    // Switching between active and inactive relinks the built-in programs
    // with or without WF_STYLE; that happens at level load, not per frame.
    void SetStyleShading(const RBStyleShading& style) override
    {
        const bool active = RBStyleShadingActive(style);
        const bool wash = style.watercolor.wash > 0.f;
        const bool changed = wash != (_style.watercolor.wash > 0.f);
        if (!active && !_styleActive && !wash && !changed) return;
        Flush();
        _style = style;
        if (active == _styleActive && !changed) return;
        for (auto& program : _scenePrograms) {
            if (program) glDeleteProgram(program);
            program = 0;
        }
        _sceneProgram = 0;
        _alternates = {};
        _styleActive = active;
        if (_inited && !_customProgram) RelinkBuiltinPrograms();
    }

    void SetTexturePalette(bool e,unsigned dark,unsigned light) override
    {
        // Streaming palette belongs to each vertex, so sorted translucent fish
        // can share a draw call even when palettes alternate in depth order.
        _paletteEnabled=e;_paletteDark=dark;_paletteLight=light;
    }
    void SetIndexedPalette(bool enabled) override
    {
        if (_indexedPaletteEnabled != enabled) Flush();
        _indexedPaletteEnabled = enabled;
    }
    void SetMipmapped(bool enabled) override
    {
        if (_mipmapped == enabled) return;
        Flush();
        _mipmapped = enabled;
    }
    bool SupportsPaintedSky() const override { return true; }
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
    }
    void BeginLighting(const RBLighting& fx) override
    {
        Flush();
        _depthElsewhere = false;
        if (_customProgram || _scene.failed || !fx.levels) return;
        if (!fx.debug && !fx.baked && !fx.intensity && !fx.light[3] && !fx.power &&
            !fx.fixtureCount && fx.exposure == 1.f) return;
        wflifetime::Scope scope(wflifetime::Persistent);
        const auto probe = wf_profile::pacing().workload.mode;
        const unsigned variant = probe == Workload::Overdraw ? 3 :
            probe >= Workload::Minimal ? 2 :
            (probe == Workload::NoLocal || probe == Workload::Unlit) ? 1 :
            (_batchMeshes && probe == Workload::Disabled) ? 4 : 0;
        if (!_sceneProgram || _sceneProgram != _scenePrograms[variant]) {
            if (!_scenePrograms[variant]) {
                std::string defines = WatercolorDefine() + "#define WF_SCENE 1\n";
                if (variant == 4) defines += "#define WF_BATCH 1\n";
                if (variant == 1) defines += "#define WF_SKIP_LOCAL 1\n";
                // Keep both attachments and the full postprocessing chain.
                const char* flat =
                    "in vec3 v_color; in float v_opacity;\n"
                    "layout(location=0) out vec4 frag; layout(location=1) out vec4 source;\n"
                    "void main(){frag=vec4(v_color,v_opacity);source=vec4(0.0);}\n";
                const char* layers =
                    "layout(location=0) out vec4 frag; layout(location=1) out vec4 source;\n"
                    "void main(){frag=vec4(0.0625,0.0625,0.0625,1.0);source=vec4(0.0);}\n";
                const char* fragment = variant == 3 ? layers : variant == 2 ? flat : kFS;
                const std::string style = _styleActive ? defines + "#define WF_STYLE 1\n" : defines;
                _scenePrograms[variant] = SceneLighting::link((style+kVS).c_str(),(style+fragment).c_str());
                if (!_scenePrograms[variant] && _styleActive) {
                    fprintf(stderr, "Scene lighting with water failed, retrying dry scene lighting\n");
                    _scenePrograms[variant] = SceneLighting::link((defines+kVS).c_str(),(defines+fragment).c_str());
                }
                ReportProgram(_scenePrograms[variant], variant);
            }
            _sceneProgram = _scenePrograms[variant];
            if (!_sceneProgram) { _scene.failed=true; return; }
            _sceneUniforms = FetchUniformLocations(_sceneProgram);
            _sceneLoc = SceneUniformLocations(_sceneProgram);
        }
        _visibleLights.count = -1;
        _scene.begin(fx);
        if (!_scene.active) return;
        _depthElsewhere = true;     // the scene and its depths go to a target of their own this frame
        _probe = probe;
        _testLights = fx.skipUnreachable && probe == Workload::Disabled;
        _filterFixtures = fx.filterFixtures && probe == Workload::Disabled;
        if (_probe == Workload::Depth) {
            glGetBooleanv(GL_COLOR_WRITEMASK,_savedColorMask);
            glColorMask(GL_FALSE,GL_FALSE,GL_FALSE,GL_FALSE);
        } else if (_probe == Workload::Discard) {
            _savedDiscard = glIsEnabled(GL_RASTERIZER_DISCARD);
            glEnable(GL_RASTERIZER_DISCARD);
        } else if (_probe == Workload::Overdraw) {
            const GLfloat zero[4]={};
            glClearBufferfv(GL_COLOR,0,zero);
            glGetIntegerv(GL_DEPTH_FUNC,&_savedDepthFunc);
            _savedBlend = glIsEnabled(GL_BLEND);
            glGetBooleanv(GL_DEPTH_WRITEMASK,&_savedZWrite);
            glGetIntegerv(GL_BLEND_SRC_RGB,&_savedBlendFunc[0]);
            glGetIntegerv(GL_BLEND_DST_RGB,&_savedBlendFunc[1]);
            glGetIntegerv(GL_BLEND_SRC_ALPHA,&_savedBlendFunc[2]);
            glGetIntegerv(GL_BLEND_DST_ALPHA,&_savedBlendFunc[3]);
            glDepthFunc(GL_ALWAYS);
        }
        _interpolate = fx.interpolateOnly && !_styleActive && _style.watercolor.wash <= 0.f &&
                       probe == Workload::Disabled;
        // General program is primed below. Each interpolated program is
        // initialized on first use. Nothing is reused across lighting passes.
        _fixtureMasks = {wf_light::fixtureBits(fx.fixtureCount), UnsetMask, UnsetMask};
        GLint prior;
        glGetIntegerv(GL_CURRENT_PROGRAM,&prior);
        glUseProgram(_sceneProgram);
        UploadLights(fx, _sceneLoc);
        glUseProgram(prior);
    }
    void ReleaseLighting() override
    {
        if (_scene.surface) _scene.release();
    }
    void ResolveLighting() override
    {
        Flush();
        if (_probe == Workload::Depth)
            glColorMask(_savedColorMask[0],_savedColorMask[1],_savedColorMask[2],_savedColorMask[3]);
        else if (_probe == Workload::Discard && !_savedDiscard)
            glDisable(GL_RASTERIZER_DISCARD);
        else if (_probe == Workload::Overdraw) {
            glDepthFunc(_savedDepthFunc);
            glDepthMask(_savedZWrite);
            glBlendFuncSeparate(_savedBlendFunc[0],_savedBlendFunc[1],_savedBlendFunc[2],_savedBlendFunc[3]);
            if (_savedBlend) glEnable(GL_BLEND); else glDisable(GL_BLEND);
        }
        _probe = Workload::Disabled;
        _scene.resolve();
    }
    void SetMipmappingEnabled(bool enabled) override
    {
        if (_mipmappingEnabled == enabled) return;
        Flush();
        _mipmappingEnabled = enabled;
    }
    void SetMattePass(bool on) override
    {
        if (_mattePass == on) return;
        Flush();
        _depthLaid = false;
        _mattePass = on;
        // Every matte pixel sits at the far end of the depth range, so it passes only where nothing solid was drawn, and
        // the GPU skips the covered ones (Gompa at Dusk on a Chromecast HD: 21 to 27 fps). No depth writes: see the flush.
        const float nearest = on ? 1.0f : 0.0f;
#if defined(__ANDROID__) || defined(__EMSCRIPTEN__)
        glDepthRangef(nearest, 1.0f);
#else
        glDepthRange(nearest, 1.0);
#endif
        glDepthFunc(on ? GL_LEQUAL : GL_LESS);
    }
    bool MattePass() const override { return _mattePass; }
    void SetOpacity(float opacity) override
    {
        if (_opacity == opacity) return;
        // Different translucent materials can share one sorted batch. Alpha
        // is per vertex; only switching the blend/depth policy needs a flush.
        if ((_opacity < 1.0f) != (opacity < 1.0f)) Flush();
        _opacity = opacity;
    }

    void SetTextureModulation(bool enabled) override
    {
        if (_modulateTexture == enabled) return;
        Flush();
        _modulateTexture = enabled;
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

    void DrawTriangle(const RBVertex& v0,
                      const RBVertex& v1,
                      const RBVertex& v2,
                      float nx, float ny, float nz,
                      const PixelMap* texture,
                      bool cullExempt,
                      bool prelit) override
    {
        wf_profile::count(wf_profile::FacesSubmitted);   // E3 phase 0: before the cull
        // Software backface cull. The renderer never enables GL_CULL_FACE.
        // WF's face normal and Blender's use the same triangle hand. We cull
        // from the per-face normal
        // (the same normal one-sided lighting uses). Work in eye space, where
        // the camera sits at the origin looking down -Z: transform the
        // object-space normal by _mv's upper 3x3 (as SetDirLight does) and the
        // face centre by the full _mv. The view vector from eye to face is just
        // its eye-space position, so a face points away from the camera when
        // dot(Ne, Pe) > 0 — cull it. DOUBLE_SIDED materials and the matte pass
        // cullExempt=true.
        //
        // ON BY DEFAULT since 2026-09-21; WF_CULL=0 opts OUT. 15 of the 20
        // shipped wflevels/*-standalone.iff render frame 20 byte-identical
        // with culling on and off; the other five differ only in 93-167 px of
        // back-face bleed the cull correctly removes (qbert_practice 93,
        // condo_639_640 143, condo_639_640_tour 167, snowgoons 98,
        // snowgoons-blender 97 — silhouettes unchanged, mostly *brighter*
        // after). Per-level numbers: the plan's "Effort 2" table. So the cull
        // is a no-op on correct content and a correctness fix on the rest.
        // Getting here took rewinding the dome and the qbert cubes, making
        // LIGHTING_PRELIT faces genuinely unlit, deduping + relighting
        // marble-madness, and righting mm_practice_blender's ground quad.
        // Keep WF_CULL=0 for A/B-ing a suspect mesh: a face that vanishes when
        // culling is on is wound backwards for the view it is authored for.
        // Guard: tests/test_backface_cull_invariant.py.
        // See docs/plans/2026-06-13-planetarium-dome-view-engine-wide-backface-culling.md
        // and docs/level-design-troubleshooting.md "Mesh face normals & backface culling".
        //
        // The test itself is WfFaceIsBackfacing (gfx/backface_cull.hp), shared
        // with the static-mesh path so both make bit-identical decisions; the
        // WF_CULL switch is WfBackfaceCullEnabled there (default ON; opt out
        // with WF_CULL=0).
        float reflectedEye[16];
        if (_reflecting) {
            std::memcpy(reflectedEye,_mv,sizeof(_mv));
            PlanarCullEye(reflectedEye);
        }
        if (WfBackfaceCullEnabled() && !cullExempt
            && WfFaceIsBackfacing(_reflecting ? reflectedEye : _mv, nx, ny, nz,
                                  v0.x, v0.y, v0.z, v1.x, v1.y, v1.z, v2.x, v2.y, v2.z))
        {
            wf_profile::count(wf_profile::FacesCulled);
            return;   // back-facing — skip
        }

        // Batch key = (texture, prelit, static mesh). A LIGHTING_PRELIT run
        // must be drawn with the lighting uniform off, which is per-draw state,
        // so a change breaks the batch the same way a texture change does.
        // Faces are material-sorted by RenderObject3D::Render, so this costs at
        // most one extra draw call per material run, not one per triangle. A
        // pending static-mesh batch (DrawStaticTriangles) is a different source
        // and breaks the batch too.
        if ((texture != _curTexture || prelit != _curPrelit || _curMesh) && !BatchEmpty())
            Flush();
        _curTexture = texture;
        _curPrelit  = prelit;
        _curMesh    = nullptr;

        Vert tri[3];
        Pack(tri[0], v0, nx, ny, nz);
        Pack(tri[1], v1, nx, ny, nz);
        Pack(tri[2], v2, nx, ny, nz);
        wflifetime::Scope backendCache(wflifetime::Persistent);
        _cpu.push_back(tri[0]);
        _cpu.push_back(tri[1]);
        _cpu.push_back(tri[2]);
        NoteBatchPalette();
    }

    void DrawOverlay(const PhonepadRect* rects, int count, int width, int height) override
    {
        if (width <= 0 || height <= 0 || count <= 0) return;
        Flush();
        LazyInit();     // the context's own state first, so the save below sees it
        float projection[16], modelview[16];
        std::memcpy(projection, _proj, sizeof(_proj));
        std::memcpy(modelview, _mv, sizeof(_mv));
        const bool lighting = _lightingEnabled, fog = _fogEnabled;
        const float opacity = _opacity;
        Mat4Identity(_proj);
        Mat4Identity(_mv);
        _mvpDirty = true;
        _lightingEnabled = _fogEnabled = false;
        GLint viewport[4], program, vao, buffer, srcRGB, dstRGB, srcAlpha, dstAlpha;
        GLboolean depthMask;
        glGetIntegerv(GL_VIEWPORT, viewport);
        glGetIntegerv(GL_CURRENT_PROGRAM, &program);
        glGetIntegerv(GL_VERTEX_ARRAY_BINDING, &vao);
        glGetIntegerv(GL_ARRAY_BUFFER_BINDING, &buffer);
        glGetIntegerv(GL_BLEND_SRC_RGB, &srcRGB);
        glGetIntegerv(GL_BLEND_DST_RGB, &dstRGB);
        glGetIntegerv(GL_BLEND_SRC_ALPHA, &srcAlpha);
        glGetIntegerv(GL_BLEND_DST_ALPHA, &dstAlpha);
        glGetBooleanv(GL_DEPTH_WRITEMASK, &depthMask);
        const GLboolean depth = glIsEnabled(GL_DEPTH_TEST), blend = glIsEnabled(GL_BLEND);
        const GLboolean cull = glIsEnabled(GL_CULL_FACE), scissor = glIsEnabled(GL_SCISSOR_TEST);
        glViewport(0, 0, width, height);
        glDisable(GL_DEPTH_TEST);
        glDisable(GL_CULL_FACE);
        glDisable(GL_SCISSOR_TEST);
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
        glViewport(viewport[0], viewport[1], viewport[2], viewport[3]);
        glUseProgram(program);
        glBindVertexArray(vao);
        glBindBuffer(GL_ARRAY_BUFFER, buffer);
        glDepthMask(depthMask);
        glBlendFuncSeparate(srcRGB, dstRGB, srcAlpha, dstAlpha);
        if (depth) glEnable(GL_DEPTH_TEST);
        if (cull) glEnable(GL_CULL_FACE);
        if (scissor) glEnable(GL_SCISSOR_TEST);
        if (blend) glEnable(GL_BLEND); else glDisable(GL_BLEND);
    }

    bool BitmapTextSupported() const override { return true; }
    unsigned TextureGeneration() const override { return _contextGeneration; }
    void CaptureTextView() override {
        if (_scene.active && (_testLights || _filterFixtures)) {
            Flush();
            _visibleLights.capture(_scene.settings, _mv, _proj);
        }
        std::memcpy(_textView,_mv,sizeof(_mv));
        std::memcpy(_textProj,_proj,sizeof(_proj));
        _textCaptured=true;
    }
    bool CameraMatrices(float* view,float* proj) const override
    { if(!_textCaptured)return false; std::memcpy(view,_textView,sizeof(_textView)); std::memcpy(proj,_textProj,sizeof(_textProj)); return true; }
    bool ProjectTextAnchor(float x,float y,float z,int width,int height,float& px,float& py,float& depth) const override
    {
        float view[4], clip[4]; const float point[4]={x,y,z,1};
        for(int r=0;r<4;++r){view[r]=0;for(int c=0;c<4;++c)view[r]+=_textView[c*4+r]*point[c];}
        for(int r=0;r<4;++r){clip[r]=0;for(int c=0;c<4;++c)clip[r]+=_proj[c*4+r]*view[c];}
        if(clip[3]<=0)return false;
        const float nx=clip[0]/clip[3],ny=clip[1]/clip[3];depth=clip[2]/clip[3];
        if(depth < -1 || depth > 1 || nx < -1 || nx > 1 || ny < -1 || ny > 1)return false;
        px=std::floor((nx+1)*width*0.5f+0.5f);py=std::floor((1-ny)*height*0.5f+0.5f);return true;
    }
    void DrawGlyphs(const bitmaptext::Quad* quads,int count,int width,int height,RBTextureHandle texture,
                    bool testDepth,float anchorX,float anchorY,float anchorDepth) override
    { DrawTexturedQuads(quads,count,width,height,texture,testDepth,anchorX,anchorY,anchorDepth,false); }
    void DrawImage(const bitmaptext::Quad* quad,int width,int height,RBTextureHandle texture) override
    { DrawTexturedQuads(quad,1,width,height,texture,false,0,0,0,true); }
    bool DrawBackdrop(const bitmaptext::Quad* quads,int count,int width,int height,RBTextureHandle white,float depth) override
    {
        if(_depthElsewhere)return false;
        DrawTexturedQuads(quads,count,width,height,white,true,0,0,depth,false,true);
        return true;
    }
    void DrawTexturedQuads(const bitmaptext::Quad* quads,int count,int width,int height,RBTextureHandle texture,
                    bool testDepth,float anchorX,float anchorY,float anchorDepth,bool image,bool writeDepth=false)
    {
        wflifetime::Scope backendCache(wflifetime::Persistent);
        if(!texture||count<=0||width<=0||height<=0)return;
        Flush();
        enum { BATCH_QUADS=256, VERTICES_PER_QUAD=6, FLOATS_PER_VERTEX=9 };
        GLint viewport[4],program,vao,buffer,active,tex,srcRGB,dstRGB,srcAlpha,dstAlpha;
        GLboolean depthMask;glGetIntegerv(GL_VIEWPORT,viewport);glGetIntegerv(GL_CURRENT_PROGRAM,&program);
        glGetIntegerv(GL_VERTEX_ARRAY_BINDING,&vao);glGetIntegerv(GL_ARRAY_BUFFER_BINDING,&buffer);
        glGetIntegerv(GL_ACTIVE_TEXTURE,&active);glActiveTexture(GL_TEXTURE0);glGetIntegerv(GL_TEXTURE_BINDING_2D,&tex);
        glGetIntegerv(GL_BLEND_SRC_RGB,&srcRGB);glGetIntegerv(GL_BLEND_DST_RGB,&dstRGB);
        glGetIntegerv(GL_BLEND_SRC_ALPHA,&srcAlpha);glGetIntegerv(GL_BLEND_DST_ALPHA,&dstAlpha);
        glGetBooleanv(GL_DEPTH_WRITEMASK,&depthMask);
        const bool depth=glIsEnabled(GL_DEPTH_TEST),blend=glIsEnabled(GL_BLEND),cull=glIsEnabled(GL_CULL_FACE),scissor=glIsEnabled(GL_SCISSOR_TEST);
        if(!_glyphProgram){
            const char* vertex="layout(location=0) in vec3 a_pos;\nlayout(location=1) in vec2 a_uv;\nlayout(location=2) in vec4 a_color;\nuniform vec2 u_surface;\nuniform vec3 u_anchor;\nout vec2 v_uv;\nout vec4 v_color;\nvoid main(){vec2 p=a_pos.xy+u_anchor.xy;gl_Position=vec4(2.0*p.x/u_surface.x-1.0,1.0-2.0*p.y/u_surface.y,u_anchor.z,1.0);v_uv=a_uv;v_color=a_color;}\n";
            const char* fragment="in vec2 v_uv;\nin vec4 v_color;\nuniform sampler2D u_tex;\nuniform int u_image;\nout vec4 frag;\nvoid main(){vec4 sampleColor=texture(u_tex,v_uv);if(u_image!=0){frag=sampleColor*v_color;}else{float a=sampleColor.r;if(a==0.0)discard;frag=vec4(v_color.rgb,v_color.a*a);}}\n";
            // A backdrop fills the screen over a drawn scene. Without a discard the GPU can tell early which points are covered.
            const char* plain="in vec4 v_color;\nout vec4 frag;\nvoid main(){frag=v_color;}\n";
            GLuint vs=CompileShader(GL_VERTEX_SHADER,vertex),fs=CompileShader(GL_FRAGMENT_SHADER,fragment),plainFs=CompileShader(GL_FRAGMENT_SHADER,plain);
            _glyphProgram=LinkProgram(vs,fs);_backdropProgram=LinkProgram(vs,plainFs);glDeleteShader(vs);glDeleteShader(fs);glDeleteShader(plainFs);
            glGenVertexArrays(1,&_glyphVao);glGenBuffers(1,&_glyphBuffer);
            glBindVertexArray(_glyphVao);glBindBuffer(GL_ARRAY_BUFFER,_glyphBuffer);
            glBufferData(GL_ARRAY_BUFFER,BATCH_QUADS*VERTICES_PER_QUAD*FLOATS_PER_VERTEX*sizeof(float),NULL,GL_STREAM_DRAW);
            for(int i=0;i<3;++i)glEnableVertexAttribArray(i);
            glVertexAttribPointer(0,3,GL_FLOAT,GL_FALSE,9*sizeof(float),(void*)0);
            glVertexAttribPointer(1,2,GL_FLOAT,GL_FALSE,9*sizeof(float),(void*)(3*sizeof(float)));
            glVertexAttribPointer(2,4,GL_FLOAT,GL_FALSE,9*sizeof(float),(void*)(5*sizeof(float)));
        }
        const GLuint drawProgram=writeDepth?_backdropProgram:_glyphProgram;
        glViewport(0,0,width,height);glUseProgram(drawProgram);glBindVertexArray(_glyphVao);glBindBuffer(GL_ARRAY_BUFFER,_glyphBuffer);
        glUniform2f(glGetUniformLocation(drawProgram,"u_surface"),float(width),float(height));
        glUniform3f(glGetUniformLocation(drawProgram,"u_anchor"),anchorX,anchorY,anchorDepth);
        glUniform1i(glGetUniformLocation(drawProgram,"u_tex"),0);glBindTexture(GL_TEXTURE_2D,(GLuint)(uintptr_t)texture);
        glUniform1i(glGetUniformLocation(drawProgram,"u_image"),image?1:0);
        if(writeDepth&&(quads[0].rgba&255)==255)glDisable(GL_BLEND);else glEnable(GL_BLEND);     // a backdrop has one opacity
        glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA);glDepthMask(writeDepth?GL_TRUE:GL_FALSE);
        if(testDepth)glEnable(GL_DEPTH_TEST);else glDisable(GL_DEPTH_TEST);
        glDisable(GL_CULL_FACE);glDisable(GL_SCISSOR_TEST);
        // Borrow only one batch from the existing frame scratch arena. Uploads
        // consume this span synchronously; no pointer survives the call.
        const size_t scratchBytes=std::min(count,int(BATCH_QUADS))*VERTICES_PER_QUAD*FLOATS_PER_VERTEX*sizeof(float);
        float* vertices=static_cast<float*>(HALScratchLmalloc.Allocate(scratchBytes ASSERTIONS(COMMA __FILE__ COMMA __LINE__)));
        const int corner[VERTICES_PER_QUAD]={0,1,2,0,2,3};
        for(int start=0;start<count;start+=BATCH_QUADS){const int n=std::min(int(BATCH_QUADS),count-start);
            for(int q=0;q<n;++q){const auto& g=quads[start+q];
                for(int v=0;v<VERTICES_PER_QUAD;++v){int c=corner[v];float* p=vertices+(q*VERTICES_PER_QUAD+v)*FLOATS_PER_VERTEX;
                    p[0]=(c==1||c==2)?g.x1:g.x0;p[1]=c>=2?g.y1:g.y0;p[2]=0;
                    p[3]=(c==1||c==2)?g.u1:g.u0;p[4]=c>=2?g.v1:g.v0;
                    p[5]=float(g.rgba>>24)/255;p[6]=float((g.rgba>>16)&255)/255;p[7]=float((g.rgba>>8)&255)/255;p[8]=float(g.rgba&255)/255;
                }
            }
            glBufferSubData(GL_ARRAY_BUFFER,0,n*VERTICES_PER_QUAD*FLOATS_PER_VERTEX*sizeof(float),vertices);glDrawArrays(GL_TRIANGLES,0,n*VERTICES_PER_QUAD);
        }
        HALScratchLmalloc.Free(vertices);
        glBindTexture(GL_TEXTURE_2D,tex);glActiveTexture(active);glUseProgram(program);glBindVertexArray(vao);glBindBuffer(GL_ARRAY_BUFFER,buffer);
        glViewport(viewport[0],viewport[1],viewport[2],viewport[3]);glDepthMask(depthMask);glBlendFuncSeparate(srcRGB,dstRGB,srcAlpha,dstAlpha);
        if(depth)glEnable(GL_DEPTH_TEST);else glDisable(GL_DEPTH_TEST);
        if(blend)glEnable(GL_BLEND);else glDisable(GL_BLEND);
        if(cull)glEnable(GL_CULL_FACE);else glDisable(GL_CULL_FACE);
        if(scissor)glEnable(GL_SCISSOR_TEST);else glDisable(GL_SCISSOR_TEST);
    }

    void EndFrame() override
    {
        Flush();
        if (_mirror.surface && !_mirrorUsed) _mirror.release();
        _mirrorUsed=false;
        _depthLaid = false;
        glDepthFunc(GL_LESS);
        // glClear also honours the depth write mask on the next frame.
        glDepthMask(GL_TRUE);
        glDisable(GL_BLEND);
    }

    // ---- textures (D4/O3) --------------------------------------------------
    // Verbatim relocation of what pixelmap.cc used to do inline, so GL
    // behaviour is unchanged: same internal/external formats, same wrap and
    // filter policy, same GFX_ZBUFFER split. The only difference is that it
    // now lives in the backend that owns the representation.
    RBTextureHandle CreateTexture(int width, int height,
                                  RBTextureFormat format,
                                  const void* pixels) override
    {
        if(format==RB_TEX_COVERAGE8){
            wflifetime::Scope fontAtlas(wflifetime::Persistent);
            GLint binding,alignment;glGetIntegerv(GL_TEXTURE_BINDING_2D,&binding);glGetIntegerv(GL_UNPACK_ALIGNMENT,&alignment);
            GLuint name=0;glGenTextures(1,&name);if(!name)return NULL;
            glBindTexture(GL_TEXTURE_2D,name);glPixelStorei(GL_UNPACK_ALIGNMENT,1);
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
            glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
            glTexImage2D(GL_TEXTURE_2D,0,GL_R8,width,height,0,GL_RED,GL_UNSIGNED_BYTE,pixels);
            glPixelStorei(GL_UNPACK_ALIGNMENT,alignment);glBindTexture(GL_TEXTURE_2D,binding);return (RBTextureHandle)(uintptr_t)name;
        }
        GLuint name = 0;
        glGenTextures(1, &name);
        if (!name)
            return NULL;

        glBindTexture(GL_TEXTURE_2D, name);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT);
#if defined ( GFX_ZBUFFER )
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
        // Global state, and misplaced in a texture upload — but this is where
        // it has always been enabled, so moving it would be a behaviour change
        // smuggled into a refactor. Left as-is, flagged rather than fixed.
        glEnable(GL_DEPTH_TEST);
        glEnable(GL_BLEND);
#else
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
#endif
        // GL_RGB5 is a desktop-GL sized format; GLES 3.0 has no such enum (only
        // GL_RGB565 / GL_RGB5_A1), so the Android build broke on it (728bb808).
        // GL_RGB8 keeps the uploaded bytes exactly, which is what GL_RGB5 stores
        // for data that is already 5 bits per channel.
#if defined(__ANDROID__) || defined(__EMSCRIPTEN__)
        const GLint  rgb5Format = GL_RGB8;
#else
        const GLint  rgb5Format = GL_RGB5;
#endif
        const GLint  internalFormat =
            (format == RB_TEX_RGB5) ? rgb5Format :
            (format == RB_TEX_RGBA5551) ? GL_RGB5_A1 : GL_RGBA;
        const GLenum externalFormat =
            (format == RB_TEX_RGB5) ? GL_RGB  : GL_RGBA;
        glTexImage2D(GL_TEXTURE_2D, 0, internalFormat, width, height,
                     0, externalFormat, GL_UNSIGNED_BYTE, pixels);

        return (RBTextureHandle)(uintptr_t)name;
    }

    void DestroyTexture(RBTextureHandle handle) override
    {
        if (!handle)
            return;
        GLuint name = (GLuint)(uintptr_t)handle;
        glDeleteTextures(1, &name);
    }

    bool UploadTextureMipRGBA8(RBTextureHandle handle, int level, int width, int height,
                               const unsigned char* pixels, RBTextureFormat format) override
    {
        if (!handle || !pixels || level <= 0 || width <= 0 || height <= 0)
            return false;

        Flush();
        GLint binding = 0, alignment = 4;
        glGetIntegerv(GL_TEXTURE_BINDING_2D, &binding);
        glGetIntegerv(GL_UNPACK_ALIGNMENT, &alignment);
        glBindTexture(GL_TEXTURE_2D, (GLuint)(uintptr_t)handle);
        glPixelStorei(GL_UNPACK_ALIGNMENT, 4);
        glTexImage2D(GL_TEXTURE_2D, level, format == RB_TEX_RGBA5551 ? GL_RGB5_A1 : GL_RGBA, width, height, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, pixels);
        const GLenum error = glGetError();
        glPixelStorei(GL_UNPACK_ALIGNMENT, alignment);
        glBindTexture(GL_TEXTURE_2D, (GLuint)binding);
        return error == GL_NO_ERROR;
    }

    bool SetTextureMipFiltering(RBTextureHandle handle, int maxLevel, bool enabled) override
    {
        if (!handle || maxLevel < 0 || (enabled && maxLevel == 0))
            return false;

        Flush();
        GLint binding = 0;
        glGetIntegerv(GL_TEXTURE_BINDING_2D, &binding);
        glBindTexture(GL_TEXTURE_2D, (GLuint)(uintptr_t)handle);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, enabled ? maxLevel : 0);
#if defined(GFX_ZBUFFER)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER,
                        enabled ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR);
#else
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER,
                        enabled ? GL_LINEAR_MIPMAP_LINEAR : GL_NEAREST);
#endif
        const GLenum error = glGetError();
        glBindTexture(GL_TEXTURE_2D, (GLuint)binding);
        return error == GL_NO_ERROR;
    }

    bool UpdateTextureRGBA8(RBTextureHandle handle, int textureHeight, int x, int y, int width, int height,
                            const unsigned char* pixels) override
    {
        if (!handle || !pixels || textureHeight <= 0 || x < 0 || y < 0 || width <= 0 || height <= 0 || y + height > textureHeight)
            return false;
        GLint binding = 0, alignment = 4;
        glGetIntegerv(GL_TEXTURE_BINDING_2D, &binding);
        glGetIntegerv(GL_UNPACK_ALIGNMENT, &alignment);
        glBindTexture(GL_TEXTURE_2D, (GLuint)(uintptr_t)handle);
        glPixelStorei(GL_UNPACK_ALIGNMENT, 4);
        // Match CreateTexture and PixelMap's resident buffer: row y in the
        // CPU atlas is row y in GL. Atlas/export UV conventions are already
        // resolved before upload; flipping only updates moves the fire field.
        glTexSubImage2D(GL_TEXTURE_2D, 0, x, y, width, height,
                        GL_RGBA, GL_UNSIGNED_BYTE, pixels);
        const GLenum error = glGetError();
        glPixelStorei(GL_UNPACK_ALIGNMENT, alignment);
        glBindTexture(GL_TEXTURE_2D, (GLuint)binding);
        return error == GL_NO_ERROR;
    }

    // The bridge can receive a command while the camera is still waiting
    // for its first shot. A current context suffices to initialise GL here.
    bool ReadyForReload(std::string& log)
    {
        if (!_inited && !glGetString(GL_VERSION)) {
            log = "no current GL context";
            return false;
        }
        LazyInit();
        Flush();
        return true;
    }

    // There is one IMPA program for both streamed and compact geometry.
    // The legacy whole-program override remains independent.
    bool ReloadMaterialShader(const std::string& code, const std::string& vert,
                              const std::string& frag, std::string& log) override
    {
#if !defined(__LINUX__) || defined(__ANDROID__) || defined(__EMSCRIPTEN__)
        log = "material reload requires desktop GL";
        return false;
#else
        if (code != "IMPA" || _customProgram) {
            log = "expected IMPA on an initialized desktop GL renderer without a global override";
            return false;
        }
        if (!ReadyForReload(log)) return false;
        if (vert.empty() && frag.empty()) {
            if (_impastoProg) glDeleteProgram(_impastoProg);
            _impastoProg = 0;
            _paintVS.clear();
            _paintFS.clear();
            return true;
        }
        GLuint vs = TryCompileShader(GL_VERTEX_SHADER, vert.c_str(), log);
        if (!vs) { log = "IMPA vertex: " + log; return false; }
        GLuint fs = TryCompileShader(GL_FRAGMENT_SHADER, frag.c_str(), log);
        if (!fs) { glDeleteShader(vs); log = "IMPA fragment: " + log; return false; }
        GLuint program = TryLinkProgram(vs, fs, log);
        glDeleteShader(vs);
        glDeleteShader(fs);
        if (!program) { log = "IMPA link: " + log; return false; }
        // A same-name uniform of the wrong type links successfully but
        // would fail at the first upload. Keep the previous program intact.
        const char* names[] = {"u_mvp", "u_tex", "u_relief", "u_reliefUV", "u_impasto"};
        const GLint types[] = {GL_FLOAT_MAT4, GL_SAMPLER_2D, GL_SAMPLER_2D, GL_FLOAT_VEC4, GL_FLOAT_VEC3};
        GLuint indices[5];
        glGetUniformIndices(program, 5, names, indices);
        for (int i=0; i<5; ++i) {
            GLint type = 0;
            if (indices[i] != GL_INVALID_INDEX)
                glGetActiveUniformsiv(program, 1, &indices[i], GL_UNIFORM_TYPE, &type);
            if (type != types[i] || glGetUniformLocation(program,names[i]) < 0) {
                log = std::string("IMPA missing or incompatible uniform ") + names[i];
                glDeleteProgram(program);
                return false;
            }
        }
        const auto uniforms = FetchUniformLocations(program);
        if (_impastoProg) glDeleteProgram(_impastoProg);
        _impastoProg = program;
        _impastoUniforms = uniforms;
        _paintVS = vert;
        _paintFS = frag;
        return true;
#endif
    }

    // Hot-reload the program from new GLSL. Called from the game thread
    // (which is also the GL thread); safe to call any time DrainQueue runs
    // because it Flush()es first and then atomically swaps _prog. On failure
    // the current program stays live and log_out gets the GL info-log.
    bool ReloadProgram(const char* vert, const char* frag,
                       std::string& log_out) override
    {
        if (!ReadyForReload(log_out)) return false;
        GLuint vs = TryCompileShader(GL_VERTEX_SHADER,   vert, log_out);
        if (!vs) return false;
        GLuint fs = TryCompileShader(GL_FRAGMENT_SHADER, frag, log_out);
        if (!fs) { glDeleteShader(vs); return false; }
        GLuint p = TryLinkProgram(vs, fs, log_out);
        glDeleteShader(vs);
        glDeleteShader(fs);
        if (!p) return false;

        glDeleteProgram(_prog);
        _prog = p;
        // Custom source may intentionally discard or define different uniforms.
        // Never substitute a built-in specialization for a successful reload.
        if (_opaqueProg) glDeleteProgram(_opaqueProg);
        _opaqueProg = 0;
        _depthProg[0] = _depthProg[1] = 0;
        _opaqueUniforms = ProgramUniforms{};
        if (_opaqueTexProg) glDeleteProgram(_opaqueTexProg);
        _opaqueTexProg = 0;
        _opaqueTexUniforms = ProgramUniforms{};
        if (_noPaletteProg) glDeleteProgram(_noPaletteProg);
        _noPaletteProg = 0;
        _noPaletteUniforms = ProgramUniforms{};
        _customProgram = true;
        _uniforms = FetchUniformLocations(_prog);
        return true;
    }

    // Level-load prewarm. Built-in programs only: after a custom reload the
    // no-palette program is never used, so it is not created.
    void PrepareNoPaletteProgram() override
    {
        if (_customProgram) return;
        LazyInit();
        InitNoPaletteProgram("prewarm");
    }

    // Called from the Android EGL glue (RebuildEglContext) when the EGL
    // context is lost. Reset all GL-object handles; the next draw
    // call's LazyInit will recompile the program + recreate VAO/VBO in the
    // new context. Textures follow _contextGeneration (TextureGeneration):
    // PixelMap re-creates its texture from its resident pixel buffer the
    // first time it is bound after the loss, and the UI font and bitmap
    // presenter re-create theirs from their catalogs.
    void OnSurfaceLost()
    {
#ifdef WF_LIFETIME_DIAGNOSTICS
        wflifetime_gl::contextLost();
#endif
        _mirror = SceneLighting{};
        _mirrorProgram=0;
        _mirrorFailed=_mirrorUsed=false;
        _coverage=-1;
        _receiver=_reflecting=false;
        _scene = SceneLighting{};
        _sceneProgram = 0;
        _scenePrograms = {};
        _alternates = {};
        _testLights = _filterFixtures = false;
        _visibleLights.count = -1;
        _pageProgram = 0;
        _pages.clear();
        _slots = _matrixCount = 0;
        _probe = Workload::Disabled;
        _inited      = false;
        _vao         = 0;
        _vbo         = 0;
        _prog        = 0;
        _opaqueProg = 0;
        _depthProg[0] = _depthProg[1] = 0;
        _opaqueTexProg = 0;
        _skyProg = _impastoProg = _noPaletteProg = 0;
        for (auto& metal : _metal) metal = {};
        _lampPrograms.clear();
        _indexedPaletteTexture = 0;
        _indexedPaletteRevision = 0;
        _uniforms = ProgramUniforms{};
        _opaqueUniforms = ProgramUniforms{};
        _opaqueTexUniforms = ProgramUniforms{};
        _noPaletteUniforms = ProgramUniforms{};
        _customProgram = false;
        _cpu.clear();
        _batchPaletteKinds = 0;
        _curTexture  = nullptr;
        // Static meshes: every GL name is dead. Bumping the generation makes
        // StaticMeshLive false for all existing handles, so their owners bake
        // again on next draw (from the resident RenderObject3D data, there is
        // no CPU copy of the packed vertices to re-upload).
        _glyphProgram=_backdropProgram=_glyphVao=_glyphBuffer=0;
        ++_contextGeneration;
        _idx16.clear();
        _idx32.clear();
        _curMesh = nullptr;
        _staticGpuBytes = 0;
        _staticVertexBytes = 0;
        _sharedIbo = 0;
        _sharedIboBytes = 0;
        _sharedMeshCount = 0;
    }

    // ---- static meshes (E3 phase 1) ----------------------------------------

    void SetStaticOptions(bool cull, bool batch, bool share) override
    {
        if (_batchMeshes != batch || _shareMeshes != share) Flush();
        _frustum = cull;
        _batchMeshes = batch;
        _shareMeshes = share;
    }

    bool StaticMeshOutside(RBStaticMeshHandle handle) override
    {
        if (!_frustum || _mattePass || _customProgram || !_paintVS.empty()) return false;
        UpdateMvp();
        return static_cast<const StaticMeshGL*>(handle)->bounds.outside(_mvp);
    }

    bool StaticMeshSupported() const override { return true; }

    RBStaticMeshHandle CreateStaticMesh(const RBStaticTriangle* triangles, int count) override
    {
        if (!triangles || count <= 0) return NULL;
        StaticMeshGL* mesh = new StaticMeshGL;
        mesh->generation = _contextGeneration;
        mesh->triangles  = count;
        mesh->bounds.build(triangles, count);
        mesh->index32    = size_t(count) * 3 > 65536;
        mesh->compact   = CompactDecodable() && wf_compact_vertex::CanPack(triangles, count);
        mesh->vboBytes   = size_t(count) * 3 *
            (mesh->compact ? sizeof(wf_compact_vertex::Vertex) : sizeof(Vert));
        // Append an auxiliary stream only to compact meshes with UV2.
        const size_t uvOffset = mesh->vboBytes;
        bool hasUV2 = false;
        if (mesh->compact) {
            for (int i=0;i<count && !hasUV2;++i)
                for (const auto& v : triangles[i].v) hasUV2 |= v.uv2 != 0;
        }
        if (hasUV2) mesh->vboBytes += size_t(count)*3*sizeof(unsigned);
        mesh->sharedIndex = StaticMeshSharedIndex();
        glGenVertexArrays(1, &mesh->vao);
        // Unusual layouts, large objects and custom shaders keep dedicated buffers.
        if (_shareMeshes && mesh->sharedIndex && !hasUV2 && unsigned(count) <= StaticPage::maxTriangles &&
            !_customProgram && !_styleActive)
            AssignPage(*mesh);
        if (!mesh->page) glGenBuffers(1, &mesh->vbo);
        if (mesh->sharedIndex)
        {
            if (!_sharedIbo) glGenBuffers(1, &_sharedIbo);
            mesh->ibo = _sharedIbo;
        }
        else
            glGenBuffers(1, &mesh->ibo);
        if (!mesh->vao || !mesh->vbo || !mesh->ibo)
        {
            if (mesh->vao) glDeleteVertexArrays(1, &mesh->vao);
            if (mesh->page) FreeSlot(*mesh);
            else if (mesh->vbo) glDeleteBuffers(1, &mesh->vbo);
            if (mesh->sharedIndex)
            {
                if (!_sharedMeshCount && _sharedIbo)
                {
                    glDeleteBuffers(1, &_sharedIbo);
                    _sharedIbo = 0;
                }
            }
            else if (mesh->ibo) glDeleteBuffers(1, &mesh->ibo);
            delete mesh;
            return NULL;
        }
        glBindVertexArray(mesh->vao);
        glBindBuffer(GL_ARRAY_BUFFER, mesh->vbo);
        const size_t firstVertex = mesh->firstVertex();
        if (!mesh->page) glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(mesh->vboBytes), NULL, GL_STATIC_DRAW);
        // Upload in chunks so the transient stays small instead of retaining
        // one whole-mesh vector. Unsupported color/normal inputs use the old
        // 76-byte layout, preserving their exact attributes without crashing.
        enum { kChunk = 256 };
        if (mesh->compact)
        {
            std::vector<wf_compact_vertex::Vertex> chunk(size_t(kChunk) * 3);
            for (int first = 0; first < count; first += kChunk)
            {
                const int n = (count - first < kChunk) ? count - first : kChunk;
                for (int t = 0; t < n; ++t)
                {
                    const RBStaticTriangle& tri = triangles[first + t];
                    for (int k = 0; k < 3; ++k)
                        wf_compact_vertex::Pack(chunk[size_t(t) * 3 + k], tri.v[k],
                                                tri.nx, tri.ny, tri.nz);
                }
                glBufferSubData(GL_ARRAY_BUFFER,
                                GLintptr((firstVertex + size_t(first) * 3) * sizeof(wf_compact_vertex::Vertex)),
                                GLsizeiptr(size_t(n) * 3 * sizeof(wf_compact_vertex::Vertex)),
                                chunk.data());
            }
            SetupStaticVertexAttribs();
            if (hasUV2) {
                std::vector<unsigned> pairs(size_t(kChunk)*3);
                for (int first=0;first<count;first+=kChunk) {
                    const int n=std::min(int(kChunk),count-first);
                    for (int t=0;t<n;++t)
                        for (int j=0;j<3;++j) pairs[3*t+j]=triangles[first+t].v[j].uv2;
                    glBufferSubData(GL_ARRAY_BUFFER,uvOffset+size_t(first)*12,size_t(n)*12,pairs.data());
                }
                glEnableVertexAttribArray(7);
                glVertexAttribPointer(7,2,GL_UNSIGNED_SHORT,GL_TRUE,4,(void*)uvOffset);
            }
        }
        else
        {
            std::vector<Vert> chunk(size_t(kChunk) * 3);
            for (int first = 0; first < count; first += kChunk)
            {
                const int n = (count - first < kChunk) ? count - first : kChunk;
                for (int t = 0; t < n; ++t)
                {
                    const RBStaticTriangle& tri = triangles[first + t];
                    for (int k = 0; k < 3; ++k)
                        PackVert(chunk[size_t(t) * 3 + k], tri.v[k], tri.nx, tri.ny, tri.nz,
                                 tri.opacity, tri.paletteEnabled != 0,
                                 tri.paletteDark, tri.paletteLight);
                }
                glBufferSubData(GL_ARRAY_BUFFER, GLintptr((firstVertex + size_t(first) * 3) * sizeof(Vert)),
                                GLsizeiptr(size_t(n) * 3 * sizeof(Vert)), chunk.data());
            }
            SetupVertexAttribs();
            // The baked per-vertex opacity is not read: the draw supplies the
            // material's current opacity as a constant (glVertexAttrib1f(4)).
            glDisableVertexAttribArray(4);
        }
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, mesh->ibo);   // recorded in the VAO
        glBindVertexArray(0);
        glBindBuffer(GL_ARRAY_BUFFER, 0);
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0);
        if (!mesh->page) {
            _staticGpuBytes += mesh->vboBytes;
            _staticVertexBytes += mesh->vboBytes;
        }
        if (mesh->sharedIndex) ++_sharedMeshCount;
        return mesh;
    }

    void DestroyStaticMesh(RBStaticMeshHandle handle) override
    {
        StaticMeshGL* mesh = static_cast<StaticMeshGL*>(handle);
        if (!mesh) return;
        if (mesh->generation == _contextGeneration)
        {
            if (mesh == _curMesh || (_slots && mesh->page == _curMesh->page)) Flush();
            glDeleteVertexArrays(1, &mesh->vao);
            if (mesh->page) FreeSlot(*mesh);
            else {
                glDeleteBuffers(1, &mesh->vbo);
                _staticGpuBytes -= mesh->vboBytes;
                _staticVertexBytes -= mesh->vboBytes;
            }
            if (mesh->sharedIndex)
            {
                // Other live mesh VAOs still refer to this buffer. Release it
                // only with the last mesh of this context generation.
                if (--_sharedMeshCount == 0)
                {
                    glDeleteBuffers(1, &_sharedIbo);
                    _sharedIbo = 0;
                    _staticGpuBytes -= _sharedIboBytes;
                    _sharedIboBytes = 0;
                }
            }
            else
            {
                glDeleteBuffers(1, &mesh->ibo);
                _staticGpuBytes -= mesh->iboBytes;
            }
        }
        delete mesh;
    }

    void StaticMeshBytes(size_t& gpu, size_t& cpu) const override
    {
        gpu = _staticGpuBytes;
        cpu = _idx16.capacity() * sizeof(uint16_t) + _idx32.capacity() * sizeof(uint32_t);
    }

    // The GPU bytes above split into vertex buffers (sum of the live meshes'
    // VBOs, whose size follows each mesh's layout) and index buffers (the
    // shared buffer's largest upload, or each mesh's own).
    void StaticMeshGpuSplit(size_t& vertex, size_t& index) const override
    {
        vertex = _staticVertexBytes;
        index = _staticGpuBytes - _staticVertexBytes;
    }

    bool StaticMeshLive(RBStaticMeshHandle handle) const override
    {
        const StaticMeshGL* mesh = static_cast<const StaticMeshGL*>(handle);
        // A compact mesh is also stale once a custom reload cannot decode it:
        // its owner discards it (freeing the GL names) and rebakes with the
        // 76-byte layout the custom vertex shader reads.
        return mesh && mesh->generation == _contextGeneration &&
               !(mesh->page && _customProgram) && (!mesh->compact || CompactDecodable());
    }

    void DrawStaticTriangles(RBStaticMeshHandle handle, const unsigned* triangles, int count,
                             const PixelMap* texture, bool prelit) override
    {
        wflifetime::Scope backendCache(wflifetime::Persistent);
        if (count <= 0) return;             // all culled: DrawTriangle would queue nothing
        StaticMeshGL* mesh = static_cast<StaticMeshGL*>(handle);
        // Same batch key as DrawTriangle, with the mesh as part of it.
        // Opacity is a draw-time constant for every static mesh (it is not baked:
        // a fade must not re-bake); the palette is one only for a compact mesh.
        const bool changedConstants = _curMesh &&
            (_batchOpacity != _opacity || (_curMesh->compact &&
             (_batchPaletteEnabled != _paletteEnabled ||
              _batchPaletteDark != _paletteDark || _batchPaletteLight != _paletteLight)));
        const bool eligible = _coverage < 0 && !_receiver && !_reflecting && _batchMeshes && mesh->page && !_mattePass && !_customProgram &&
            !_styleActive && !_alphaCutout && _opacity == 1.f && _shader.code == wfshader::STND &&
            (!_scene.active || _sceneUniforms.slotVertices >= 0);
        // Material runs of one mesh may share a slot. A second instance
        // with a different transform must not overwrite a queued matrix.
        const unsigned bit = 1u << mesh->slot;
        const bool sameSource = _slots
            ? eligible && mesh->page == _curMesh->page &&
              (!(_slots & bit) || !std::memcmp(_models[mesh->slot], _mv, sizeof(_mv)))
            : mesh == _curMesh && !eligible;
        if (!BatchEmpty() && (!sameSource || texture != _curTexture ||
            prelit != _curPrelit || changedConstants)) Flush();
        // Preserve the page batch and its transforms. A newly added mesh
        // may need lights that none of the earlier slots could see.
        if (_scene.active && (_testLights || _filterFixtures)) {
            if (BatchEmpty()) _batchLights = 0;
            if (!eligible || !(_slots & bit)) {
                if (_filterFixtures) {
                    if ((_visibleLights.candidates() & ~_batchLights) != 0)
                        _batchLights |= _visibleLights.mask(mesh->bounds, _mv);
                } else if (!_batchLights) {
                    _batchLights = _visibleLights.reaches(mesh->bounds, _mv);
                }
            }
        }
        if (eligible && !(_slots & bit)) {
            if (_slots) wf_profile::count(wf_profile::BatchedMeshes);
            UpdateMvp();
            _slots |= bit;
            _matrixCount = std::max(_matrixCount, mesh->slot + 1);
            std::memcpy(_models[mesh->slot], _mv, sizeof(_mv));
            std::memcpy(_projections[mesh->slot], _mvp, sizeof(_mvp));
        }
        _curTexture = texture;
        _curPrelit  = prelit;
        _curMesh    = mesh;
        // A static run is one material's faces with one palette flag, baked
        // from the same SetTexturePalette state RenderStatic sets before it
        // (material palette flags are fixed after load). A compact mesh reads
        // that same state at draw time as the batch constants below; a change
        // flushed above, so the batch holds one palette kind and the kind
        // matches what the compact draw supplies.
        NoteBatchPalette();
        _batchOpacity = _opacity;
        _batchPaletteEnabled = _paletteEnabled;
        _batchPaletteDark = _paletteDark;
        _batchPaletteLight = _paletteLight;
        if (mesh->index32)
        {
            for (int i = 0; i < count; ++i)
            {
                const uint32_t base = uint32_t(triangles[i]) * 3;
                _idx32.push_back(base);
                _idx32.push_back(base + 1);
                _idx32.push_back(base + 2);
            }
        }
        else
        {
            const unsigned offset = mesh->firstVertex();
            for (int i = 0; i < count; ++i)
            {
                const uint16_t base = uint16_t(offset + triangles[i] * 3);
                _idx16.push_back(base);
                _idx16.push_back(uint16_t(base + 1));
                _idx16.push_back(uint16_t(base + 2));
            }
        }
    }

private:
    bool   _inited   = false;
    GLuint _vao      = 0;
    GLuint _vbo      = 0;
    GLuint _prog     = 0;
    struct ProgramUniforms
    {
        GLint slotVertices=-1;
        GLint middleBlue=-1, impasto=-1, relief=-1, reliefUV=-1;
        GLint metl=-1, metlPicture=-1, metlTexels=-1, metlLamp=-1, metlDir=-1, metlCrossways=-1, metlRelief=-1, metlPool=-1;
        GLint mvp=-1, mv=-1, tex=-1, useTex=-1, alphaCutout=-1;
        GLint indexed=-1, indexPalette=-1;
        GLint lighting=-1, compact=-1, ambient=-1, hemisphere=-1, watercolor=-1, lightDir=-1, lightColor=-1;
        GLint fog=-1, fogColor=-1, fogStart=-1, fogEnd=-1;
        GLint eyeToWorld=-1, waterFlags=-1, absorb=-1, toonBands=-1, caustic=-1;   // WF_STYLE only
    };
    SceneLighting _mirror;
    ProgramUniforms _mirrorUniforms;
    GLuint _mirrorProgram=0;
    bool _mirrorFailed=false, _mirrorUsed=false;
    float _coverage=-1;
    GLint _planeLocation=-1, _windowLocation=-1, _mirrorLocation=-1, _coverageLocation=-1;
    bool _receiver=false, _reflecting=false, _scissored=false;
    bool _depthFirst=false, _depthLaid=false, _dearDrawn=false;
    GLuint _depthProg[2]={};            // solid faces, and those with holes
    ProgramUniforms _depthUniforms[2];
    GLint _window[4]{}, _previousTarget=0, _front=0;
    float _plane[4]{};
    SceneLighting _scene;
    using Workload = wf_profile::Pacing::Workload;
    Workload::Mode _probe = Workload::Disabled;
    GLboolean _savedColorMask[4]{}, _savedDiscard{};
    GLboolean _savedBlend{}, _savedZWrite{};
    GLint _savedDepthFunc{}, _savedBlendFunc[4]{};
    // 0–5 are the existing scene, profiling and batch programs.
    // 6–7 specialize vertex lighting, 8–9 also omit unreachable local lights.
    std::array<GLuint,10> _scenePrograms{};
    GLuint _sceneProgram = 0;
    ProgramUniforms _sceneUniforms;
    struct SceneLocations {
        GLint view, local, count, fixtures, water, boxMin, boxMax, effect, bakeUV, bake;
        GLint fixtureMin, fixtureMax, localTint, fixtureTint, receiveLocal;
    } _sceneLoc{};
    static SceneLocations SceneUniformLocations(GLuint program) {
        auto loc=[&](const char* name){return glGetUniformLocation(program,name);};
        return {loc("u_view"),loc("u_local"),loc("u_count"),loc("u_fixtures[0]"),loc("u_water"),
                       loc("u_boxMin"),loc("u_boxMax"),loc("u_effect"),loc("u_bakeUV"),loc("u_bake"),
                       loc("u_fixtureMin"),loc("u_fixtureMax"),loc("u_localTint"),loc("u_fixtureTint[0]"),loc("u_receiveLocal")};
    }
    struct SceneAlternate {
        ProgramUniforms uniforms;
        SceneLocations locations{};
        bool attempted = false;
    };
    std::array<SceneAlternate,6> _alternates{};
    wf_light::Visibility _visibleLights;
    bool _testLights = false, _filterFixtures = false;
    unsigned _batchLights = 0;

    // Variant 1 is also the existing NoLocal diagnostic. Variant 5 keeps
    // per-slot transforms for static pages. Never switch off reflections on
    // account of a lamp's radius: the reflection has no distance cutoff.
    bool CanSkipLights() const {
        if (!_shader.receiveLocal) return true;
        if (_shader.code == wfshader::WATR && _scene.settings.reflection > 0.f) return false;
        return _curMesh ? !_batchLights : _visibleLights.count == 0;
    }

    static void ReportProgram(GLuint program, unsigned variant) {
#if defined(__ANDROID__)
        if (program && wf_profile::pacing().lights.mode >= 0) {
            GLint bytes = 0;
            glGetProgramiv(program, GL_PROGRAM_BINARY_LENGTH, &bytes);
            std::fprintf(stderr,"light-program: variant=%u binary-bytes=%d visibility-bytes=%zu\n",
                         variant, bytes, sizeof(_visibleLights)+sizeof(_alternates)+sizeof(GLuint)+2);
        }
#else
        (void)program; (void)variant;
#endif
    }

    bool _interpolate = false;
    // One full scene program and its two interpolated variants. The
    // local-light-free variants have no fixture uniforms to restore.
    static constexpr unsigned UnsetMask = ~0u;
    std::array<unsigned,3> _fixtureMasks{};

    void BindLights(const RBLighting& fx, const SceneLocations& loc, bool alternate) {
        unsigned& previous = _fixtureMasks[alternate ? (_slots ? 2 : 1) : 0];
        const unsigned all = wf_light::fixtureBits(fx.fixtureCount);
        if (previous == UnsetMask) {
            UploadLights(fx, loc);
            previous = all;
        }
        if (!_filterFixtures) return;
        // Streamed draws have no conservative bounds. Restore the complete
        // array when switching back to them after a filtered static draw.
        const unsigned mask = _curMesh ? (_batchLights & all) : all;
        if (mask == previous) return;
        previous = mask;
        const wf_light::FixtureList list(fx, mask);
        glUniform1i(loc.count, list.count);
        if (list.count) {
            glUniform4fv(loc.fixtures, list.count, list.positions[0]);
            glUniform4fv(loc.fixtureTint, list.count, list.tints[0]);
        }
    }

    static void UploadLights(const RBLighting& fx, const SceneLocations& loc) {
        // Bound the union of the authored fixture ranges.
        float lo[3]={}, hi[3]={};
        for (int i=0; i<fx.fixtureCount; ++i) {
            const float r = std::sqrt(fx.fixtureTint[i][3]);
            for (int j=0; j<3; ++j) {
                const float v=fx.fixtures[i][j];
                lo[j]=i ? std::min(lo[j],v-r) : v-r;
                hi[j]=i ? std::max(hi[j],v+r) : v+r;
            }
        }
        glUniform4f(loc.fixtureMin,lo[0],lo[1],lo[2],fx.cullLights ? 1.f : 0.f);
        glUniform3f(loc.fixtureMax,hi[0],hi[1],hi[2]);
        glUniform4fv(loc.local,1,fx.light);
        glUniform4fv(loc.localTint,1,fx.localTint);
        if (fx.fixtureCount) glUniform4fv(loc.fixtureTint,fx.fixtureCount,fx.fixtureTint[0]);
        glUniform1i(loc.count,fx.fixtureCount);
        if (fx.fixtureCount) glUniform4fv(loc.fixtures,fx.fixtureCount,fx.fixtures[0]);
        glUniform3fv(loc.boxMin,1,fx.blockerMin);
        glUniform3fv(loc.boxMax,1,fx.blockerMax);
    }

    // Keep the general program available for Phong and cel materials in mixed scenes.
    // Each pair includes an ordinary and a transform-page program.
    GLuint AlternateShader(bool skip, bool interpolate, const SceneAlternate*& params) {
        const unsigned slot = _slots ? 1 : 0;
        const unsigned index = (interpolate ? (skip ? 4 : 2) : 0) + slot;
        constexpr unsigned variants[] = {1, 5, 6, 7, 8, 9};
        const unsigned variant = variants[index];
        auto& entry = _alternates[index];
        auto& program = _scenePrograms[variant];
        if (!entry.attempted) {
            entry.attempted = true;
            if (!program) {
                wflifetime::Scope scope(wflifetime::Persistent);
                std::string defines = "#define WF_SCENE 1\n";
                if (skip) defines += "#define WF_SKIP_LOCAL 1\n";
                if (slot) defines += "#define WF_BATCH 1\n";
                if (interpolate) defines += "#define WF_INTERPOLATED 1\n";
                program = SceneLighting::link((defines+kVS).c_str(),(defines+kFS).c_str());
                ReportProgram(program,variant);
                if (interpolate && (!program || wf_profile::pacing().active))
                    std::fprintf(stderr,"lighting: interpolated variant=%u linked=%d\n", variant, int(program != 0));
            }
            if (program) {
                entry.uniforms = FetchUniformLocations(program);
                entry.locations = SceneUniformLocations(program);
            }
        }
        if (!program) return _sceneProgram;
        params = &entry;
        return program;
    }
    bool _styleActive = false;
    bool _depthElsewhere = false;
    RBStyleShading _style = {};
    ProgramUniforms _uniforms, _opaqueUniforms, _opaqueTexUniforms, _noPaletteUniforms;
    GLuint _opaqueProg = 0;
    GLuint _opaqueTexProg = 0;
    // Linked on the first wholly ordinary opaque textured batch (or by
    // PrepareNoPaletteProgram when the level opts in); levels whose eligible
    // batches all carry palette geometry never create it.
    GLuint _noPaletteProg = 0;
    GLuint _skyProg = 0;
    ProgramUniforms _skyUniforms;
    wfshader::PaintedSky _sky;
    GLuint _impastoProg = 0;
    ProgramUniforms _impastoUniforms;
    // METL: cut-out pictures, opaque pictures and plain colours; for each, no highlight, or one from 1 to 3 lamps in
    // Blinn-Phong's shape or GGX's (which Brushed stretches). Each is linked when first drawn.
    struct MetalProgram { GLuint program = 0; ProgramUniforms uniforms; };
    enum { kMetalCutout, kMetalTextured, kMetalPlain, kMetalKinds };
    enum { kMetalFlat = kMetalKinds * (1 + 2 * RB_MAX_LIGHTS), kMetalDull = 2 * kMetalFlat };     // the same again with relief, and all with pools
    MetalProgram _metal[2 * kMetalDull];
    static unsigned MetalIndex(bool cutout, bool textured, int lamps, bool blinn, bool relief)
    {
        const int kind = !textured ? kMetalPlain : cutout ? kMetalCutout : kMetalTextured;
        return kind + kMetalKinds * (lamps ? lamps + (blinn ? RB_MAX_LIGHTS : 0) : 0) + (relief && textured && lamps ? kMetalFlat : 0) +
               (wfshader::Metal().pool > 0 && lamps ? kMetalDull : 0);
    }
    std::string MetalDefines(unsigned index) const
    {
        const bool pool = index >= kMetalDull, relief = index % kMetalDull >= kMetalFlat;
        index %= kMetalFlat;
        static const char* const defines[kMetalKinds] = {
            "#define WF_TEX_MODE 1\n", "#define WF_OPAQUE 1\n#define WF_TEX_MODE 1\n",
            "#define WF_OPAQUE 1\n#define WF_TEX_MODE 0\n"};
        const int kind = index % kMetalKinds, shape = index / kMetalKinds;
        const bool blinn = shape > RB_MAX_LIGHTS;
        const int lamps = blinn ? shape - RB_MAX_LIGHTS : shape;
        std::string source = std::string("#define WF_NO_PALETTE 1\n#define WF_METL 1\n") + defines[kind];
        if (lamps) source += "#define WF_METL_LAMPS " + std::to_string(lamps) + "\n";
        if (lamps && blinn) source += "#define WF_METL_BLINN 1\n";
        if (relief) source += "#define WF_METL_RELIEF 1\n";
        if (pool) source += "#define WF_METL_POOL 1\n";
        // Under a highlight the ordinary light comes from the vertices.
        if (lamps && !_styleActive) source += "#define WF_INTERPOLATED 1\n";
        return source;
    }
    const MetalProgram* MetalFor(bool cutout, bool textured, int lamps, bool blinn, bool relief)
    {
        const unsigned index = MetalIndex(cutout, textured, lamps, blinn, relief);
        const int kind = index % kMetalKinds;
        MetalProgram& metal = _metal[index];
        if (!metal.program) {
            metal.program = LinkBuiltinProgram(MetalDefines(index).c_str());
            metal.uniforms = FetchUniformLocations(metal.program);
            std::fprintf(stderr, "Material shader METL linked for draw (%s, %d lamps%s%s%s)\n",
                         kind == kMetalPlain ? "colour" : kind == kMetalCutout ? "cut-out" : "texture",
                         lamps, lamps && blinn ? ", Blinn-Phong" : "", index % kMetalDull >= kMetalFlat ? ", relief" : "", index >= kMetalDull ? ", pools" : "");
        }
        return &metal;
    }
    // Lamps in a place (gfx/lamps.inc): this camera's, ready for the shaders. The lit ones only.
    struct EyeLamps {
        int count = 0, blockers = 0, slot[RB_MAX_LIGHTS] = {}, shapes[RB_MAX_BLOCKERS] = {};
        bool beam = false, strip = false;
        float place[RB_MAX_LIGHTS][4] = {}, fall[RB_MAX_LIGHTS][4] = {}, cone[RB_MAX_LIGHTS][4] = {}, along[RB_MAX_LIGHTS][3] = {};
        float blockFrame[RB_MAX_BLOCKERS][12] = {}, blockShape[RB_MAX_BLOCKERS][4] = {}, blockThick[RB_MAX_BLOCKERS] = {};
        float blockLamp[RB_MAX_LIGHTS * RB_MAX_BLOCKERS][4] = {};
        bool has(int light) const { for (int i = 0; i < count; ++i) if (slot[i] == light) return true; return false; }
    } _lamps;
    struct LampProgram : MetalProgram {
        GLint place = -1, fall = -1, color = -1, cone = -1, along = -1, blockFrame = -1, blockLamp = -1, blockShape = -1, blockThick = -1;
    };
    enum { kLampGeneral, kLampOpaque, kLampTextured, kLampOrdinary, kLampImpasto, kLampPage, kLampMetal };
    // One program for each surface under each kind of lamp, linked when first drawn. Without a lamp there are none.
    std::map<unsigned, LampProgram> _lampPrograms;
    const LampProgram* LampProgramFor(unsigned surface)
    {
        unsigned key = surface, shift = 8;
        auto mark = [&](unsigned value, unsigned bits) { key |= value << shift; shift += bits; };
        mark(_lamps.count, 2);
        mark(_lamps.beam, 1);
        mark(_lamps.strip, 1);
        mark(_lamps.blockers, 3);
        for (int j = 0; j < _lamps.blockers; ++j) mark(_lamps.shapes[j], 2);
        const auto known = _lampPrograms.find(key);
        if (known != _lampPrograms.end()) return &known->second;
        wflifetime::Scope scope(wflifetime::Persistent);
        LampProgram& entry = _lampPrograms[key];
        static const char* const surfaces[] = {"", "#define WF_OPAQUE 1\n", "#define WF_OPAQUE 1\n#define WF_TEX_MODE 1\n",
            "#define WF_OPAQUE 1\n#define WF_TEX_MODE 1\n#define WF_NO_PALETTE 1\n", PaintDefines,
            "#define WF_BATCH 1\n#define WF_OPAQUE 1\n"};
        std::string source = surface < kLampMetal ? surfaces[surface] : MetalDefines(surface - kLampMetal);
        source += "#define WF_LAMPS " + std::to_string(_lamps.count) + "\n";
        if (_lamps.beam) source += "#define WF_LAMP_CONE 1\n";
        if (_lamps.strip) source += "#define WF_LAMP_STRIP 1\n";
        if (_lamps.blockers) {
            static const char* const shades[] = {"shadeRing", "shadeBall", "shadeCapsule"};
            source += "#define WF_BLOCKERS " + std::to_string(_lamps.blockers) + "\n#define WF_SHADE ";
            for (int j = 0; j < _lamps.blockers; ++j)
                source += std::string(j ? " * " : "") + "WF_BLOCK(" + shades[_lamps.shapes[j]] + ", " + std::to_string(j) + ")";
            source += "\n";
        }
        entry.program = LinkBuiltinProgram(source.c_str());
        entry.uniforms = FetchUniformLocations(entry.program);
        auto at = [&](const char* name) { return glGetUniformLocation(entry.program, name); };
        entry.place = at("u_lampPlace");
        entry.fall = at("u_lampFall");
        entry.color = at("u_lampColor");
        entry.cone = at("u_lampCone");
        entry.along = at("u_lampAlong");
        entry.blockFrame = at("u_blockFrame");
        entry.blockLamp = at("u_blockLamp");
        entry.blockShape = at("u_blockShape");
        entry.blockThick = at("u_blockThick");
        std::fprintf(stderr, "Lamp program linked for draw (surface %u, %d lamps%s%s, %d blockers)\n", surface, _lamps.count,
                     _lamps.beam ? ", beam" : "", _lamps.strip ? ", strip" : "", _lamps.blockers);
        return &entry;
    }
    void UploadLamps(const LampProgram& entry)
    {
        float color[RB_MAX_LIGHTS][3];
        for (int i = 0; i < _lamps.count; ++i) std::memcpy(color[i], _lightColor[_lamps.slot[i]], sizeof(color[i]));
        glUniform4fv(entry.place, _lamps.count, _lamps.place[0]);
        glUniform4fv(entry.fall, _lamps.count, _lamps.fall[0]);
        glUniform3fv(entry.color, _lamps.count, color[0]);
        if (_lamps.beam) glUniform4fv(entry.cone, _lamps.count, _lamps.cone[0]);
        if (_lamps.strip) glUniform3fv(entry.along, _lamps.count, _lamps.along[0]);
        if (!_lamps.blockers) return;
        glUniformMatrix4x3fv(entry.blockFrame, _lamps.blockers, GL_FALSE, _lamps.blockFrame[0]);
        glUniform4fv(entry.blockLamp, _lamps.count * _lamps.blockers, _lamps.blockLamp[0]);
        glUniform4fv(entry.blockShape, _lamps.blockers, _lamps.blockShape[0]);
        glUniform1fv(entry.blockThick, _lamps.blockers, _lamps.blockThick);
    }
    wfshader::Binding _shader;
    std::string _paintVS, _paintFS;
    // Highlight slope added for each texel under a pixel (Steady small parts).
    static constexpr float MetalSteady = .03f;
    static constexpr const char* PaintDefines =
        "#define WF_OPAQUE 1\n#define WF_TEX_MODE 1\n#define WF_NO_PALETTE 1\n#define WF_IMPASTO 1\n";
    // Palette kinds of the geometry actually queued in the pending batch: set
    // by surviving streaming triangles and non-empty static submissions only,
    // cleared by Flush. Palette changes do not flush; a mixed batch stays one
    // draw on the palette-capable program.
    enum { kBatchPalette = 1, kBatchOrdinary = 2 };
    unsigned char _batchPaletteKinds = 0;
    bool _customProgram = false;
    bool _indexedPaletteEnabled = false;
    bool _mipmapped = false;
    bool _mipmappingEnabled = true;
    bool _frustum = false, _batchMeshes = false, _shareMeshes = false;
    GLuint _indexedPaletteTexture = 0;
    std::uint64_t _indexedPaletteRevision = 0;
    bool _paletteEnabled=false; unsigned _paletteDark=0,_paletteLight=0xffffff;
    float _opacity = 1.0f;
    float _batchOpacity = 1.0f;
    bool _batchPaletteEnabled = false;
    unsigned _batchPaletteDark = 0, _batchPaletteLight = 0xffffff;

    float _proj[16], _baseProjection[16];
    float _mv[16];
    float _mvp[16];
    bool  _mvpDirty  = true;

    bool  _lightingEnabled = false;
    float _ambient[3];
    float _lightDir  [RB_MAX_LIGHTS][3];
    float _lightColor[RB_MAX_LIGHTS][3];

    bool _alphaCutout = false;
    bool _modulateTexture = false;
    bool _mattePass = false;           // SetMattePass: depth test and writes off
    bool  _fogEnabled = false;
    float _fogColor[3] = { 0.0f, 0.0f, 0.0f };
    float _fogStart = 1.0f;
    float _fogEnd   = 1000.0f;

    const PixelMap* _curTexture = nullptr;
    // Whether the triangles currently pending in _cpu came from a
    // LIGHTING_PRELIT material. Part of the batch key alongside _curTexture.
    bool  _curPrelit = false;
    std::vector<Vert> _cpu;
    std::vector<unsigned char> _rgbaUploadScratch;
    // Static-mesh batch (E3): when _curMesh is set the pending triangles are
    // indices into its VBO (16-bit, or 32-bit for a mesh over 65536 vertices)
    // instead of packed vertices in _cpu. Only one of the two is non-empty.
    StaticMeshGL* _curMesh = nullptr;
    GLuint _pageProgram = 0;
    ProgramUniforms _pageUniforms;
    std::list<StaticPage> _pages;
    unsigned _slots = 0, _matrixCount = 0;
    float _models[StaticPage::slots][16]{}, _projections[StaticPage::slots][16]{};

    void AssignPage(StaticMeshGL& mesh)
    {
        constexpr unsigned block = StaticPage::block;
        const unsigned vertices = ((mesh.triangles + block - 1) / block) * block * 3;
        for (auto& page : _pages) {
            if (page.slotVertices != vertices || page.compact != mesh.compact ||
                page.used == (1u << StaticPage::slots) - 1) continue;
            mesh.page = &page;
            while (page.used & (1u << mesh.slot)) ++mesh.slot;
            page.used |= 1u << mesh.slot;
            mesh.vbo = page.buffer;
            return;
        }
        glGenBuffers(1, &mesh.vbo);
        if (!mesh.vbo) return;
        const size_t bytes = StaticPage::slots * vertices *
            (mesh.compact ? sizeof(wf_compact_vertex::Vertex) : sizeof(Vert));
        glBindBuffer(GL_ARRAY_BUFFER, mesh.vbo);
        glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(bytes), nullptr, GL_STATIC_DRAW);
        _pages.push_front({mesh.vbo, vertices, 1, mesh.compact, bytes});
        mesh.page = &_pages.front();
        _staticVertexBytes += bytes;
        _staticGpuBytes += bytes;
    }

    void FreeSlot(const StaticMeshGL& mesh)
    {
        StaticPage* page = mesh.page;
        page->used &= ~(1u << mesh.slot);
        if (page->used) return;
        glDeleteBuffers(1, &page->buffer);
        _staticVertexBytes -= page->bytes;
        _staticGpuBytes -= page->bytes;
        _pages.remove_if([page](const StaticPage& p) { return &p == page; });
    }
    std::vector<uint16_t> _idx16;
    std::vector<uint32_t> _idx32;
    unsigned _contextGeneration = 1;
    GLuint _glyphProgram=0, _backdropProgram=0, _glyphVao=0, _glyphBuffer=0;
    float _textView[16] = {};
    float _textProj[16] = {};
    bool _textCaptured = false;
    size_t _staticGpuBytes = 0;
    size_t _staticVertexBytes = 0;   // the VBO part of _staticGpuBytes
    GLuint _sharedIbo = 0;
    size_t _sharedIboBytes = 0;  // largest upload, counted once across all VAOs
    unsigned _sharedMeshCount = 0;

    bool BatchEmpty() const { return _cpu.empty() && _idx16.empty() && _idx32.empty(); }
    // Every built-in program links kVS, which decodes compact static meshes
    // under u_static_compact. A custom reload (debug bridge set_shader) does
    // only if its vertex shader declares and uses that uniform; otherwise it
    // reads the 76-byte layout, so no compact mesh may be drawn with it.
    bool CompactDecodable() const { return !_customProgram || _uniforms.compact >= 0; }
    void NoteBatchPalette() { _batchPaletteKinds |= _paletteEnabled ? kBatchPalette : kBatchOrdinary; }

    void Pack(Vert& dst, const RBVertex& v,
                     float nx, float ny, float nz)
    {
        PackVert(dst, v, nx, ny, nz, _opacity, _paletteEnabled, _paletteDark, _paletteLight);
    }

    static ProgramUniforms FetchUniformLocations(GLuint program)
    {
        ProgramUniforms uniforms;
        uniforms.slotVertices = glGetUniformLocation(program, "u_slotVertices");
        const bool page = uniforms.slotVertices >= 0;
        uniforms.mvp = glGetUniformLocation(program, page ? "u_projections[0]" : "u_mvp");
        uniforms.mv = glGetUniformLocation(program, page ? "u_models[0]" : "u_mv");
        uniforms.tex        = glGetUniformLocation(program, "u_tex");
        uniforms.indexed    = glGetUniformLocation(program, "u_indexed");
        uniforms.indexPalette = glGetUniformLocation(program, "u_index_palette");
        uniforms.useTex     = glGetUniformLocation(program, "u_use_tex");
        uniforms.alphaCutout = glGetUniformLocation(program, "u_alpha_cutout");
        uniforms.lighting   = glGetUniformLocation(program, "u_lighting");
        uniforms.compact    = glGetUniformLocation(program, "u_static_compact");
        uniforms.watercolor = glGetUniformLocation(program, "u_watercolor");
        uniforms.hemisphere = glGetUniformLocation(program, "u_hemisphere");
        uniforms.ambient    = glGetUniformLocation(program, "u_ambient");
        uniforms.lightDir   = glGetUniformLocation(program, "u_light_dir");
        uniforms.lightColor = glGetUniformLocation(program, "u_light_color");
        uniforms.fog        = glGetUniformLocation(program, "u_fog");
        uniforms.fogColor   = glGetUniformLocation(program, "u_fog_color");
        uniforms.fogStart   = glGetUniformLocation(program, "u_fog_start");
        uniforms.fogEnd     = glGetUniformLocation(program, "u_fog_end");
        uniforms.eyeToWorld = glGetUniformLocation(program, "u_eye_to_world");
        uniforms.waterFlags = glGetUniformLocation(program, "u_water_flags");
        uniforms.absorb     = glGetUniformLocation(program, "u_absorb");
        uniforms.toonBands  = glGetUniformLocation(program, "u_toon_bands");
        uniforms.caustic    = glGetUniformLocation(program, "u_caustic");
        uniforms.middleBlue = glGetUniformLocation(program, "u_middleBlue");
        uniforms.impasto = glGetUniformLocation(program, "u_impasto");
        uniforms.relief = glGetUniformLocation(program, "u_relief");
        uniforms.reliefUV = glGetUniformLocation(program, "u_reliefUV");
        uniforms.metl = glGetUniformLocation(program, "u_metl");
        uniforms.metlPicture = glGetUniformLocation(program, "u_metlPicture");
        uniforms.metlTexels = glGetUniformLocation(program, "u_metlTexels");
        uniforms.metlLamp = glGetUniformLocation(program, "u_metlLamp");
        uniforms.metlDir = glGetUniformLocation(program, "u_metlDir");
        uniforms.metlCrossways = glGetUniformLocation(program, "u_metlCrossways");
        uniforms.metlRelief = glGetUniformLocation(program, "u_metlRelief");
        uniforms.metlPool = glGetUniformLocation(program, "u_metlPool");
        return uniforms;
    }

    // A built-in program from kVS and kFS, both stages specialised by
    // `defines`. While a style is active both stages also get WF_STYLE.
    GLuint LinkBuiltinProgram(const char* defines)
    {
        const std::string style = WatercolorDefine() + (_styleActive ? "#define WF_STYLE 1\n" : "");
        const std::string vsSource = style + defines + kVS;
        const std::string fsSource = style + defines + kFS;
        GLuint vs = CompileShader(GL_VERTEX_SHADER, vsSource.c_str());
        GLuint fs = CompileShader(GL_FRAGMENT_SHADER, fsSource.c_str());
        GLuint program = LinkProgram(vs, fs);
        glDeleteShader(vs);
        glDeleteShader(fs);
        return program;
    }

    std::string WatercolorDefine() const {
        return _style.watercolor.wash > 0.f ? "#define WF_WATERCOLOR 1\n" : "";
    }

    // The style switched on or off: replace every built-in program. The main
    // program is linked now; the specialisations are linked again on first
    // use, except a prewarmed no-palette program, which is relinked now too.
    void RelinkBuiltinPrograms()
    {
        const bool noPalette = _noPaletteProg != 0;
        glDeleteProgram(_prog);
        if (_opaqueProg) glDeleteProgram(_opaqueProg);
        if (_opaqueTexProg) glDeleteProgram(_opaqueTexProg);
        if (_noPaletteProg) glDeleteProgram(_noPaletteProg);
        if (_skyProg) glDeleteProgram(_skyProg);
        _skyProg = 0;
        for (auto& metal : _metal) {
            if (metal.program) glDeleteProgram(metal.program);
            metal = {};
        }
        for (auto& entry : _lampPrograms) glDeleteProgram(entry.second.program);
        _lampPrograms.clear();
        _opaqueProg = _opaqueTexProg = _noPaletteProg = 0;
        _opaqueUniforms = _opaqueTexUniforms = _noPaletteUniforms = ProgramUniforms{};
        _prog = LinkBuiltinProgram("");
        _uniforms = FetchUniformLocations(_prog);
        if (noPalette) InitNoPaletteProgram("style");
    }

    void LazyInit()
    {
        wflifetime::Scope backendCache(wflifetime::Persistent);
        if (_inited) return;

        GLint varyings = 0;
        glGetIntegerv(GL_MAX_VARYING_VECTORS, &varyings);
        std::fprintf(stderr, "modern backend: %d varying vectors (OpenGL ES promises 15)\n", varyings);

        _prog = LinkBuiltinProgram("");

        _uniforms = FetchUniformLocations(_prog);

        glGenVertexArrays(1, &_vao);
        glGenBuffers(1, &_vbo);
        glBindVertexArray(_vao);
        glBindBuffer(GL_ARRAY_BUFFER, _vbo);

        SetupVertexAttribs();

        glBindVertexArray(0);
        glBindBuffer(GL_ARRAY_BUFFER, 0);

#if defined ( GFX_ZBUFFER )
        // Every draw assumes depth testing, but nothing per frame enables it:
        // at level load it comes from CreateTexture's side effect. A context
        // created after a loss (Android RebuildEglContext) starts with depth
        // testing off, and no level texture is created again before the
        // scene draws, so it rendered in submission order: later geometry
        // painted over nearer objects (the Cast2 drop-context runs). LazyInit
        // runs once per context, before its first draw, so set it here too.
        glEnable(GL_DEPTH_TEST);
#endif

        _inited = true;
    }

    void InitOpaqueProgram()
    {
        if (_opaqueProg) return;
        // Compile out discard entirely; a runtime false branch can still make
        // the executable coverage-changing on tile-based GPUs.
        _opaqueProg = LinkBuiltinProgram("#define WF_OPAQUE 1\n");
        _opaqueUniforms = FetchUniformLocations(_opaqueProg);
    }

    void InitOpaqueTexProgram()
    {
        if (_opaqueTexProg) return;
        // Textured opaque batches with normal modulation always pass
        // u_use_tex=1; specialize that uniform while retaining the color math.
        _opaqueTexProg = LinkBuiltinProgram("#define WF_OPAQUE 1\n#define WF_TEX_MODE 1\n");
        _opaqueTexUniforms = FetchUniformLocations(_opaqueTexProg);
    }

    // The mode-1 opaque program without the palette branch. Creation is a
    // one-time cost per GL context (a cold driver compile measured ~90 ms on
    // Cast1), so --frame-profile logs when and why it happens.
    void InitNoPaletteProgram(const char* reason)
    {
        if (_noPaletteProg) return;
        const bool profiled = wf_profile::enabled();
        const auto started = profiled ? std::chrono::steady_clock::now()
                                      : std::chrono::steady_clock::time_point();
        _noPaletteProg = LinkBuiltinProgram(
            "#define WF_OPAQUE 1\n#define WF_TEX_MODE 1\n#define WF_NO_PALETTE 1\n");
        _noPaletteUniforms = FetchUniformLocations(_noPaletteProg);
        wf_profile::count(wf_profile::NoPalettePrograms);
        if (profiled)
        {
            // Monotonic ns on the frame-window clock, so a device trace can
            // place the creation relative to level loading and presentation.
            // The span covers compile, link and uniform lookup; a driver may
            // defer more work to the first bind or draw.
            const auto ended = std::chrono::steady_clock::now();
            const auto ns = [](std::chrono::steady_clock::time_point t) {
                return (long long)std::chrono::duration_cast<std::chrono::nanoseconds>(t.time_since_epoch()).count();
            };
            std::fprintf(stderr, "no-palette-program: created reason=%s context=%u wall-ms=%.3f start-ns=%lld end-ns=%lld\n",
                         reason, _contextGeneration,
                         std::chrono::duration<double, std::milli>(ended - started).count(),
                         ns(started), ns(ended));
        }
    }

    void UpdateMvp()
    {
        if (!_mvpDirty) return;
        if (_reflecting) {
            float reflected[16];
            for (int c=0;c<16;c+=4) {
                float distance=0;
                for (int i=0;i<4;++i) distance+=_plane[i]*_mv[c+i];
                for (int i=0;i<3;++i) reflected[c+i]=_mv[c+i]-2*distance*_plane[i];
                reflected[c+3]=_mv[c+3];
            }
            Mat4Multiply(_proj, reflected, _mvp);
        } else Mat4Multiply(_proj, _mv, _mvp);
        _mvpDirty = false;
    }

    void Flush()
    {
        if (BatchEmpty())
        {
            _curTexture = nullptr;
            _curPrelit  = false;
            _curMesh    = nullptr;
            _batchPaletteKinds = 0;
            return;
        }
        wf_profile::RenderScope stateProfile(wf_profile::Part::State);
        LazyInit();
        UpdateMvp();

        // A compact static mesh carries no per-vertex opacity or palette; its
        // batch constants (captured at submission) stand in for them. Every
        // built-in program below links kVS, which decodes the compact layout
        // when u_static_compact is set.
        const bool compactDraw = _curMesh && _curMesh->compact;
        const float drawOpacity = _curMesh ? _batchOpacity : _opacity;
        const bool opaque = !_customProgram && drawOpacity >= 1.0f && !_alphaCutout;
        const bool opaqueTex = opaque && _curTexture && !_modulateTexture;
        // Wholly ordinary eligible batches take the no-palette program;
        // palette-only and mixed ones keep the palette-capable program, so a
        // palette change never costs a draw. Modulation, cutout, blending and
        // custom reloads stay on the programs they used before.
        const bool noPalette = opaqueTex && _batchPaletteKinds == kBatchOrdinary;
        const bool requested = _shader.code == wfshader::IMPA && _shader.relief && _shader.strength > 0;
        const bool paint = requested && noPalette && !_styleActive &&
                           !_indexedPaletteEnabled && !_curPrelit && !_mattePass && _lightingEnabled;
        if (requested && !paint) {
            static bool warned = false;
            if (!warned) std::fprintf(stderr,"IMPA unavailable for this backend, style or pass, using STND\n");
            warned = true;
        }
        const bool planar=_reflecting || _receiver || _coverage>=0;
        // The scene pass, mirrors, the matte pass and reloaded shaders draw a lamp as a sun.
        const bool byLamp = _lamps.count && _lightingEnabled && !_curPrelit && !_customProgram && !_scene.active && !planar &&
                            !_mattePass && _probe == Workload::Disabled && !(paint && !_paintVS.empty());
        // Every other pass and state draws a METL slot as the ordinary surface, with its base picture.
        const bool wantsMetal = _shader.code == wfshader::METL;
        const MetalProgram* metal = nullptr;
        const LampProgram* lamp = nullptr;
        int lamps = 0;                              // the lights that are on, for a METL highlight
        float lampDir[RB_MAX_LIGHTS][3], lampColor[RB_MAX_LIGHTS][3];
        for (int n=byLamp ? -_lamps.count : 0; wantsMetal && _shader.light && n<RB_MAX_LIGHTS; ++n) {
            const int i = n < 0 ? _lamps.slot[n + _lamps.count] : n;                // the lamps first, then the suns
            const float* c = _lightColor[i];
            if ((n >= 0 && byLamp && _lamps.has(i)) || (c[0] <= 0 && c[1] <= 0 && c[2] <= 0)) continue;
            std::memcpy(lampDir[lamps],_lightDir[i],sizeof(lampDir[0]));
            std::memcpy(lampColor[lamps++],c,sizeof(lampColor[0]));
        }
        const bool metalPass = wantsMetal && !_customProgram && drawOpacity >= 1.f && !_modulateTexture && !_indexedPaletteEnabled &&
            _batchPaletteKinds == kBatchOrdinary && !_curPrelit && !_mattePass && _lightingEnabled && !_scene.active &&
            !_reflecting && !_receiver && _coverage < 0 && _probe == Workload::Disabled;
        const bool dear = metalPass && lamps && !_slots && (((_shader.maps & 4) && _curTexture) || wfshader::Metal().pool > 0);
        // What the depth pass places, and no other: the real draw then lights exactly the pixels whose depth is already there.
        const bool placed = (byLamp || dear) && drawOpacity >= 1.f && !_slots;
        if (_depthFirst && !placed) { DropBatch(); return; }
        if (dear) _dearDrawn = true;
        // Holes are still cut out there: where two parts cross, a hole can have the very depth that was placed.
        const bool inFront = _depthLaid && placed;
        if (metalPass)
            metal = byLamp && !_slots
                ? lamp = LampProgramFor(kLampMetal + MetalIndex(_alphaCutout, _curTexture != nullptr, lamps, _shader.light == 1, _shader.maps & 4))
                : MetalFor(_alphaCutout, _curTexture != nullptr, lamps, _shader.light == 1, _shader.maps & 4);
        else if (wantsMetal) {
            static bool warned = false;
            if (!warned) std::fprintf(stderr,"METL unavailable for this pass, using STND\n");
            warned = true;
        }
        if (byLamp && !lamp)
            lamp = LampProgramFor(_slots ? kLampPage : paint ? kLampImpasto : noPalette ? kLampOrdinary :
                                  opaqueTex ? kLampTextured : opaque ? kLampOpaque : kLampGeneral);
        const bool sky = _shader.code == wfshader::SKYI && _shader.relief &&
                         SupportsPaintedSky() && _mattePass && opaqueTex && !_indexedPaletteEnabled;
        if (sky) {
            if (!_skyProg) {
                _skyProg = LinkBuiltinProgram("#define WF_OPAQUE 1\n#define WF_TEX_MODE 1\n#define WF_NO_PALETTE 1\n#define WF_SKYI 1\n");
                _skyUniforms = FetchUniformLocations(_skyProg);
                std::fprintf(stderr, "Material shader SKYI linked for draw\n");
            }
        }
        else if (metal || lamp) {}
        else if (paint)
        {
            if (!_impastoProg)
            {
                if (_paintVS.empty()) _impastoProg = LinkBuiltinProgram(PaintDefines);
                else {
                    GLuint vs = CompileShader(GL_VERTEX_SHADER, _paintVS.c_str());
                    GLuint fs = CompileShader(GL_FRAGMENT_SHADER, _paintFS.c_str());
                    _impastoProg = LinkProgram(vs,fs);
                    glDeleteShader(vs);
                    glDeleteShader(fs);
                }
                _impastoUniforms = FetchUniformLocations(_impastoProg);
                std::fprintf(stderr, "Material shader IMPA linked for draw\n");
            }
        }
        else if (noPalette)
        {
            InitNoPaletteProgram("lazy");
            wf_profile::count(wf_profile::NoPaletteDraws);
        }
        else if (opaqueTex)
        {
            InitOpaqueTexProgram();
            if (_batchPaletteKinds == (kBatchPalette | kBatchOrdinary))
                wf_profile::count(wf_profile::MixedPaletteDraws);
        }
        else if (opaque) InitOpaqueProgram();
        if (_slots && !_scene.active && !_pageProgram && !lamp) {
            _pageProgram = LinkBuiltinProgram("#define WF_BATCH 1\n#define WF_OPAQUE 1\n");
            _pageUniforms = FetchUniformLocations(_pageProgram);
        }
        if (_depthFirst && !_depthProg[_alphaCutout]) {
            _depthProg[_alphaCutout] = LinkBuiltinProgram(_alphaCutout ? "#define WF_DEPTH_ONLY 1\n#define WF_METL 1\n"
                                                                       : "#define WF_DEPTH_ONLY 1\n#define WF_OPAQUE 1\n#define WF_TEX_MODE 0\n");
            _depthUniforms[_alphaCutout] = FetchUniformLocations(_depthProg[_alphaCutout]);
        }
        const bool sceneDraw = _scene.active && !planar;
        const SceneAlternate* alternate = nullptr;
        const bool skip = sceneDraw && _testLights && CanSkipLights();
        const bool interpolate = sceneDraw && _interpolate && !_shader.phong;
        const GLuint sceneProgram = skip || interpolate
            ? AlternateShader(skip, interpolate, alternate) : _sceneProgram;
        glUseProgram(_depthFirst ? _depthProg[_alphaCutout] : lamp ? lamp->program : planar ? _mirrorProgram : _scene.active ? sceneProgram : _slots ? _pageProgram : sky ? _skyProg : metal ? metal->program : paint ? _impastoProg : noPalette ? _noPaletteProg : opaqueTex ? _opaqueTexProg : opaque ? _opaqueProg : _prog);
        if (planar) {
            glUniform1f(_coverageLocation,_coverage);
            glUniform4f(_planeLocation,
                _plane[0],_plane[1],_plane[2],_plane[3]);
            glUniform4f(_windowLocation,
                _window[0],_window[1],_receiver ? 1.f/_window[2] : 0.f,_receiver ? 1.f/_window[3] : 0.f);
            glUniform1i(_mirrorLocation,5);
            glActiveTexture(GL_TEXTURE5);
            glBindTexture(GL_TEXTURE_2D,_receiver ? _mirror.color : 0);
            glActiveTexture(GL_TEXTURE0);
        }
        const ProgramUniforms& uniforms = _depthFirst ? _depthUniforms[_alphaCutout] : lamp ? lamp->uniforms : planar ? _mirrorUniforms : alternate ? alternate->uniforms : _scene.active ? _sceneUniforms : _slots ? _pageUniforms : sky ? _skyUniforms : metal ? metal->uniforms : paint ? _impastoUniforms
                                        : noPalette ? _noPaletteUniforms
                                        : opaqueTex ? _opaqueTexUniforms
                                        : opaque ? _opaqueUniforms : _uniforms;
        if (lamp && !_depthFirst) UploadLamps(*lamp);
        if (sceneDraw) {
            const auto& fx = _scene.settings;
            auto& tally = wf_profile::pacing().lights;
            if (tally.mode >= 0) {
                const unsigned faces = (_curMesh ? (_curMesh->index32 ? _idx32.size() : _idx16.size()) : _cpu.size()) / 3;
                ++tally.draws;
                tally.triangles += faces;
                if (alternate && skip) { ++tally.skipped; tally.skippedTriangles += faces; }
            }
            const auto& loc = alternate ? alternate->locations : _sceneLoc;
            if (!(alternate && skip)) BindLights(fx, loc, alternate != nullptr);
            glUniformMatrix4fv(loc.view,1,GL_FALSE,_textView);
            glUniform2f(loc.water,_shader.code==wfshader::WATR ? fx.reflection : 0.f,fx.phase);
            const bool baked=fx.baked && _shader.code==wfshader::LMAP && _shader.relief;
            glUniform1f(loc.receiveLocal,_shader.receiveLocal ? 1.f : 0.f);
            glUniform4f(loc.effect,_shader.code==wfshader::EMIS ? _shader.strength*fx.power : 0.f,
                        fx.shadow ? 1.f : 0.f,baked ? 1.f : 0.f,float(fx.debug));
            if (baked) {
                glUniform4f(loc.bakeUV,_shader.scaleU,_shader.scaleV,_shader.offsetU,_shader.offsetV);
                glActiveTexture(GL_TEXTURE2);
                _shader.relief->SetGLTexture();
                glUniform1i(loc.bake,2);
                glActiveTexture(GL_TEXTURE0);
            }
        } else if (metal) {
            const auto& controls = wfshader::Metal();
            glUniform2f(uniforms.metlPicture, _shader.offsetU, _shader.offsetV);
            if (lamps) {
                // GGX's width is the roughness squared, and the lobe wants the square of that.
                const float width = controls.roughness * controls.roughness;
                const float across = _shader.light == 3 && _shader.grain ? width + (1 - width) * controls.stretch : width;
                glUniform4f(uniforms.metl, controls.strength * _shader.strength, width * width, across * across, controls.tint);
                glUniform3f(uniforms.metlTexels, _curTexture ? float(_curTexture->GetBaseXSize()) : 0.f,
                            _curTexture ? float(_curTexture->GetBaseYSize()) : 0.f, controls.steady ? MetalSteady * MetalSteady : 0.f);
                glUniform3fv(uniforms.metlLamp, lamps, lampColor[0]);
                glUniform3fv(uniforms.metlDir, lamps, lampDir[0]);
                glUniform1i(uniforms.metlCrossways, controls.crossways ? 1 : 0);
                glUniform4f(uniforms.metlRelief, _shader.gloss, _shader.roughness, controls.relief, controls.crossways ? 1.f : 0.f);
                glUniform1f(uniforms.metlPool, .5f * controls.pool * _shader.strength);
            }
        } else if (sky || paint) {
            if (sky) {
                glUniform3fv(uniforms.middleBlue,1,_sky.middleBlue);
                glUniform3f(uniforms.impasto,_sky.hour,_sky.relief*_shader.strength,_sky.stars);
            } else glUniform3f(uniforms.impasto, _shader.strength, _shader.gloss, _shader.roughness);
            glUniform4f(uniforms.reliefUV, _shader.scaleU, _shader.scaleV, _shader.offsetU, _shader.offsetV);
            glActiveTexture(GL_TEXTURE2);
            _shader.relief->SetGLTexture();
            glUniform1i(uniforms.relief, 2);
            glActiveTexture(GL_TEXTURE0);
        }
        if (_probe != Workload::Disabled) {
            auto& workload = wf_profile::pacing().workload;
            ++workload.draws;
            workload.textured += _curTexture != nullptr;
            workload.blended += drawOpacity < 1.f;
            workload.cutouts += _alphaCutout;
            workload.triangles += (_curMesh ? (_curMesh->index32 ? _idx32.size() : _idx16.size()) : _cpu.size()) / 3;
        }
        if (_depthLaid) glDepthFunc(inFront ? GL_EQUAL : GL_LESS);
        if (_probe == Workload::Overdraw) {
            glEnable(GL_BLEND);
            glBlendFunc(GL_ONE, GL_ONE);
            glDepthMask(GL_FALSE);
        } else if (drawOpacity < 1.0f) {
            glEnable(GL_BLEND);
            glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
            if (_probe == Workload::NoBlend) glDisable(GL_BLEND);
            glDepthMask(GL_FALSE);
        } else {
            glDisable(GL_BLEND);
            glDepthMask(_mattePass || inFront ? GL_FALSE : GL_TRUE);	// the matte pass writes no depth
        }
        if (uniforms.slotVertices >= 0)
            glUniform1i(uniforms.slotVertices, _slots ? int(_curMesh->page->slotVertices) : 0);
        glUniformMatrix4fv(uniforms.mvp, _slots ? _matrixCount : 1, GL_FALSE, _slots ? _projections[0] : _mvp);
        glUniformMatrix4fv(uniforms.mv,  _slots ? _matrixCount : 1, GL_FALSE, _slots ? _models[0] : _mv);
        // A prelit batch is unlit by definition: its vertex colors are final.
        const bool lit = _lightingEnabled && !_curPrelit &&
                         _probe != Workload::NoVertex && _probe != Workload::Unlit;
        const bool pixelLit = lit && _shader.phong && !lamps;
        glUniform1i(uniforms.lighting, pixelLit ? 2 : lit ? 1 : 0);
        if (pixelLit) wf_profile::count(wf_profile::PhongDraws);
        glUniform1i(uniforms.compact, compactDraw ? 1 : 0);
        glUniform3fv(uniforms.ambient, 1, _ambient);
        // The camera view saved for labels also preserves world +Z in eye
        // space across object transforms and translucent replay.
        const float fill = !_curTexture && _shader.code == wfshader::STND ? HemisphereFill() : 0.f;
        if (uniforms.watercolor >= 0) {
            const auto& w = _style.watercolor;
            glUniform4f(uniforms.watercolor, w.strength(_shader.SurfaceCode()), w.granulation, w.edge, w.paper);
        }
        glUniform4f(uniforms.hemisphere, _textView[8], _textView[9], _textView[10], fill);
        glUniform3fv(uniforms.lightDir,   RB_MAX_LIGHTS, &_lightDir[0][0]);
        if (lamp) {
            float suns[RB_MAX_LIGHTS][3];                   // a lamp's slot is dark here: its light is added per pixel
            std::memcpy(suns, _lightColor, sizeof(suns));
            for (int i = 0; i < _lamps.count; ++i) std::memset(suns[_lamps.slot[i]], 0, sizeof(suns[0]));
            glUniform3fv(uniforms.lightColor, RB_MAX_LIGHTS, suns[0]);
        } else
            glUniform3fv(uniforms.lightColor, RB_MAX_LIGHTS, &_lightColor[0][0]);
        glUniform1i(uniforms.fog, _fogEnabled && !_mattePass ? 1 : 0);
        glUniform3fv(uniforms.fogColor, 1, _fogColor);
        glUniform1f(uniforms.fogStart, _fogStart);
        glUniform1f(uniforms.fogEnd,   _fogEnd);
        if (_styleActive)
        {
            glUniformMatrix4fv(uniforms.eyeToWorld, 1, GL_FALSE, _style.eyeToWorld);
            glUniform1i(uniforms.waterFlags, _style.waterFlags);
            glUniform3fv(uniforms.absorb, 1, _style.absorb);
            glUniform1i(uniforms.toonBands, _shader.SurfaceCode() == wfshader::CELB ?
                        (_style.celAfterWeb ? _style.toonBands : -_style.toonBands) : 0);
            const float cell = _style.causticScale > 0.0f ? _style.causticScale : 1.0f;
            glUniform3f(uniforms.caustic, _shader.code != wfshader::EMIS && _style.causticScale > 0 ? _style.causticStrength : 0.f,
                        6.28318530718f / cell, _style.time);
        }

        if (_curTexture)
        {
            glUniform1i(uniforms.indexed, _indexedPaletteEnabled ? 1 : 0);
            if (_indexedPaletteEnabled) {
                const auto& palette = wfpalette::active();
                const auto* rgb = palette.colors();
                if (!rgb) { std::fprintf(stderr, "INDEXED_PALETTE missing table\n"); std::abort(); }
                glActiveTexture(GL_TEXTURE1);
                if (!_indexedPaletteTexture) {
                    glGenTextures(1, &_indexedPaletteTexture);
                    _indexedPaletteRevision = 0;
                }
                glBindTexture(GL_TEXTURE_2D, _indexedPaletteTexture);
                if (_indexedPaletteRevision != palette.revision()) {
                    unsigned char rgba[256 * 4];
                    for (int i = 0; i < 256; ++i) {
                        rgba[4*i] = rgb[3*i]; rgba[4*i+1] = rgb[3*i+1];
                        rgba[4*i+2] = rgb[3*i+2]; rgba[4*i+3] = 255;
                    }
                    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
                    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
                    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 256, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, rgba);
                    _indexedPaletteRevision = palette.revision();
                }
                glUniform1i(uniforms.indexPalette, 1);
            }
            glActiveTexture(GL_TEXTURE0);
            _curTexture->SetGLTexture();
            const int mipLevel = _mipmappingEnabled && _mipmapped && !_indexedPaletteEnabled && !_alphaCutout
                ? _curTexture->UploadedMipLevels() : 0;
            if (_curTexture->MipFilterLevel() != mipLevel) {
                glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, mipLevel);
#if defined(GFX_ZBUFFER)
                glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER,
                                mipLevel ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR);
#else
                glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER,
                                mipLevel ? GL_LINEAR_MIPMAP_LINEAR : GL_NEAREST);
#endif
                _curTexture->RecordMipFiltering(mipLevel);
            }
            glUniform1i(uniforms.tex, 0);
            glUniform1i(uniforms.useTex, _probe == Workload::NoTexture ? 0 : _modulateTexture ? 3 : 1);
            glUniform1i(uniforms.alphaCutout, _alphaCutout ? 1 : 0);
        }
        else
        {
            glUniform1i(uniforms.useTex, 0);
        }

        if (_curMesh)
        {
            // Static mesh: the vertices are already on the GPU; upload only
            // the surviving triangles' indices (orphaning the previous ones;
            // WebGL2 has no buffer mapping) and draw them in submission order.
            StaticMeshGL& mesh = *_curMesh;
            const size_t count = mesh.index32 ? _idx32.size() : _idx16.size();
            const size_t bytes = mesh.index32 ? count * sizeof(uint32_t) : count * sizeof(uint16_t);
            glBindVertexArray(mesh.vao);
            glVertexAttrib1f(4, _batchOpacity);     // every static mesh: opacity is not baked
            if (mesh.compact)
            {
                glVertexAttrib4f(5,
                    float((_batchPaletteDark >> 16) & 255) / 255.f,
                    float((_batchPaletteDark >> 8) & 255) / 255.f,
                    float(_batchPaletteDark & 255) / 255.f,
                    _batchPaletteEnabled ? 1.f : 0.f);
                glVertexAttrib3f(6,
                    float((_batchPaletteLight >> 16) & 255) / 255.f,
                    float((_batchPaletteLight >> 8) & 255) / 255.f,
                    float(_batchPaletteLight & 255) / 255.f);
            }
            {
                wf_profile::RenderScope timing(wf_profile::Part::IndexUpload);
                glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(bytes),
                             mesh.index32 ? static_cast<const void*>(_idx32.data())
                                          : static_cast<const void*>(_idx16.data()),
                             GL_STREAM_DRAW);
            }
            // glBufferData orphans the old storage before each draw. Sharing
            // the name does not overwrite indices consumed by earlier draws,
            // including when the next mesh uses a different index width.
            size_t& iboBytes = mesh.sharedIndex ? _sharedIboBytes : mesh.iboBytes;
            if (bytes > iboBytes)
            {
                _staticGpuBytes += bytes - iboBytes;
                iboBytes = bytes;
            }
            wf_profile::count(wf_profile::Draws);
            wf_profile::count(wf_profile::Triangles, count / 3);
            wf_profile::count(wf_profile::StaticDraws);
            wf_profile::count(wf_profile::StaticIndexBytes, bytes);
            {
                wf_profile::RenderScope timing(wf_profile::Part::Draw);
                glDrawElements(GL_TRIANGLES, GLsizei(count),
                               mesh.index32 ? GL_UNSIGNED_INT : GL_UNSIGNED_SHORT, (void*)0);
            }
            _idx16.clear();
            _idx32.clear();
        }
        else
        {
        glBindVertexArray(_vao);
        glBindBuffer(GL_ARRAY_BUFFER, _vbo);
        {
            wf_profile::RenderScope timing(wf_profile::Part::VertexUpload);
            glBufferData(GL_ARRAY_BUFFER,
                         GLsizeiptr(_cpu.size() * sizeof(Vert)),
                         _cpu.data(),
                         GL_STREAM_DRAW);
        }
        wf_profile::count(wf_profile::Uploads);
        wf_profile::count(wf_profile::UploadBytes,_cpu.size() * sizeof(Vert));
        wf_profile::count(2);
        wf_profile::count(3,_cpu.size()/3);
        {
            wf_profile::RenderScope timing(wf_profile::Part::Draw);
            glDrawArrays(GL_TRIANGLES, 0, GLsizei(_cpu.size()));
        }
        }

        glBindVertexArray(0);
        glBindBuffer(GL_ARRAY_BUFFER, 0);
        glUseProgram(0);
        DropBatch();
    }
    void DropBatch()
    {
        _cpu.clear();
        _idx16.clear();
        _idx32.clear();
        _slots = _matrixCount = 0;
        _batchPaletteKinds = 0;
        _curTexture = nullptr;
        _curPrelit  = false;
        _curMesh    = nullptr;
    }
};

ModernRendererBackend sModernBackend;

}  // namespace

RendererBackend* ModernBackendInstance()
{
    return &sModernBackend;
}

// Test hook (WF_STATIC_MESH_TEST=loss:N, via backend_factory.cc): the same
// reset the Android surface-loss path does, on a context that stays alive.
void ModernBackendSimulateSurfaceLoss()
{
    sModernBackend.OnSurfaceLost();
}

#if defined(__EMSCRIPTEN__)
void ModernBackendContextLost()
{
    sModernBackend.OnSurfaceLost();
}
#endif

#if defined(__ANDROID__)
// Called from gfx/gl/android_window.cc's RebuildEglContext when the EGL
// context is lost (a swap or eglMakeCurrent reports EGL_CONTEXT_LOST, or a
// diagnostic build drops it). Resets all GL-object IDs so the first draw
// into the new context triggers LazyInit again instead of trying to use
// stale handles.
extern "C" void
WFAndroidNotifySurfaceLost()
{
    sModernBackend.OnSurfaceLost();
}
#endif

#ifdef WF_LIFETIME_DIAGNOSTICS
// Called only once the platform has actually released its GL context/display.
extern "C" void WFLifetimeGraphicsContextEnded(){wflifetime_gl::contextLost();}
#endif
