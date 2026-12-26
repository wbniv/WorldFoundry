R"LAMP(
#ifdef WF_LAMPS
// Lamps in a place (docs/howto/lighting.md, "Lamps in a place"). Everything here is in eye space. A lamp whose place has
// w = 0 is a sun: the place is then the direction to it, one unit long, and every distance comes out as 1.
uniform vec4 u_lampPlace[WF_LAMPS];
uniform vec4 u_lampFall[WF_LAMPS];      // power, 1 / reach squared, softening, size (below 0: no shadows)
uniform vec3 u_lampColor[WF_LAMPS];
#ifdef WF_LAMP_CONE
uniform vec4 u_lampCone[WF_LAMPS];      // the way it shines, and the cosine at the beam's edge
#endif
#ifdef WF_LAMP_STRIP
uniform vec3 u_lampAlong[WF_LAMPS];     // from the middle to one end
#endif
float lampLight[WF_LAMPS];              // how much of each lamp reaches this pixel; highlights use it too

#ifdef WF_BLOCKERS
// This pixel in each blocker's own frame, from the corners unless a wash needs the room (see kVS).
#if !defined(WF_STYLE) && !defined(WF_WATERCOLOR)
in vec3 v_blocked[WF_BLOCKERS];
#define blocked(j) v_blocked[j]
#else
uniform mat4x3 u_blockFrame[WF_BLOCKERS];
#define blocked(j) (u_blockFrame[j] * vec4(v_lampEye, 1.0))
#endif
uniform vec4 u_blockLamp[WF_BLOCKERS * WF_LAMPS];
uniform vec3 u_blockShape[WF_BLOCKERS]; // radius, inner radius, half length
// Half the width of a shadow's edge at the blocker, `t` of the way to the lamp: the lamp as wide as it looks from there.
// Never quite sharp, so it does not crawl.
#define shadeEdge(t, size) (0.008 + (size) * (t))
// The part of the lamp that a flat ring or disc leaves in view. The line to the lamp is inside its slab from `enter` to
// `leave`, and there runs from one distance off the axis to the other. A line that crosses at a slant sweeps the lamp over
// more of the ring, so a ring nearly edge-on hides only a thin part. For a ball of a lamp the curve of smoothstep is
// exactly the share beyond an edge, so the two edges subtract. `near` keeps a surface from shading itself.
float shadeRing(vec3 a, vec4 lamp, vec3 shape, float size, float near) {
    vec3 d = lamp.xyz - a * lamp.w;
    float slant = 1.0 / (abs(d.z) < 1e-5 ? 1e-5 : d.z);
    float t0 = (-shape.z - a.z) * slant, t1 = (shape.z - a.z) * slant;
    float enter = max(min(t0, t1), near), leave = min(max(t0, t1), lamp.w > 0.0 ? 1.0 : 1e4);
    if (leave <= enter) return 1.0;
    vec2 p = a.xy + d.xy * enter;
    float r0 = length(p), r1 = length(a.xy + d.xy * leave), out0 = dot(d.xy, p) * slant / max(r0, 1e-4);
    float edge = shadeEdge(enter, size * sqrt(1.0 + out0 * out0));
    return 1.0 - max(0.0, smoothstep(-edge, edge, max(r0, r1) - shape.y) + smoothstep(-edge, edge, shape.x - min(r0, r1)) - 1.0);
}
float shadeBall(vec3 a, vec4 lamp, vec3 shape, float size, float near) {
    vec3 d = lamp.xyz - a * lamp.w;
    float t = min(-dot(a, d) / dot(d, d), lamp.w > 0.0 ? 1.0 : 1e4);
    if (t <= near) return 1.0;
    float edge = shadeEdge(t, size);
    return smoothstep(-edge, edge, length(a + d * t) - shape.x);
}
// Nearest points of the line to the lamp and the capsule's axis, then the line's again for a capsule that ends short.
float shadeCapsule(vec3 a, vec4 lamp, vec3 shape, float size, float near) {
    vec3 d = lamp.xyz - a * lamp.w;
    float dd = dot(d, d), ad = dot(a, d);
    float z = clamp((dd * a.z - ad * d.z) / max(dd - d.z * d.z, 1e-6 * dd), -shape.z, shape.z);
    float t = min((z * d.z - ad) / dd, lamp.w > 0.0 ? 1.0 : 1e4);
    if (t <= near) return 1.0;
    float edge = shadeEdge(t, size);
    return smoothstep(-edge, edge, length(a + d * t - vec3(0.0, 0.0, z)) - shape.x);
}
#define WF_BLOCK(shade, j) shade(blocked(j), u_blockLamp[i * WF_BLOCKERS + j], u_blockShape[j], u_lampFall[i].w, 0.02 * unit)
#endif

// The lamps' matte light, to be multiplied by the bare surface colour. Fills in lampLight.
vec3 lampDiffuse(vec3 N, int bands) {
    vec3 sum = vec3(0.0);
    for (int i = 0; i < WF_LAMPS; ++i) {
        vec3 to = u_lampPlace[i].xyz - v_lampEye * u_lampPlace[i].w;
        float d2 = dot(to, to), unit = inversesqrt(d2), facing = dot(N, to) * unit;
        float fade = max(0.0, 1.0 - d2 * u_lampFall[i].y);
        float light = u_lampFall[i].x * fade * fade / (d2 + u_lampFall[i].z);
#ifdef WF_LAMP_CONE
        light *= smoothstep(u_lampCone[i].w, mix(u_lampCone[i].w, 1.0, 0.35), -dot(to, u_lampCone[i].xyz) * unit);
#endif
#ifdef WF_BLOCKERS
#ifdef WF_IMPASTO
        const float turned = -0.5;      // raised paint can face a lamp that its wall does not
#else
        const float turned = 0.0;
#endif
        if (facing > turned && u_lampFall[i].w >= 0.0) light *= WF_SHADE;
#endif
        lampLight[i] = light;
        facing = max(facing, 0.0);
#ifdef WF_STYLE
        if (bands != 0) facing = celResponse(facing, float(abs(bands)));
#endif
        sum += u_lampColor[i] * (light * facing);
    }
    return sum;
}
#endif
)LAMP"
