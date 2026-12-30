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
// Places and distances need full precision. What only ends as a brightness does with half (mediump), which a phone or TV
// GPU works out about twice as fast; a desktop one ignores the word.
mediump float lampLight[WF_LAMPS];      // how much of each lamp reaches this pixel; highlights use it too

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
uniform vec4 u_blockShape[WF_BLOCKERS]; // the radius; for a ring or disc see shadeRing
uniform float u_blockThick[WF_BLOCKERS]; // half length
// Half the width of a shadow's edge at the blocker, `t` of the way to the lamp: the lamp as wide as it looks from there.
// Never quite sharp, so it does not crawl.
#define shadeEdge(t, size) (0.008 + (size) * (t))
// The part of the lamp that a flat ring or disc leaves in view. The line to the lamp is inside its slab from `enter` to
// `leave`, and there runs from one distance off the axis to the other. A line that crosses at a slant sweeps the lamp over
// more of the ring, so a ring nearly edge-on hides only a thin part. For a ball of a lamp the curve of smoothstep is
// exactly the share beyond an edge, so the two shares add up. `near` keeps a surface from shading itself.
// Distances off the axis stay squared: near an edge at R, r - R is r * r / 2R - R / 2, which needs no square root. `shape`
// holds R / 2 and 1 / 2R for the outer edge, then for the inner one.
mediump float shadeRing(vec3 a, vec4 lamp, vec4 shape, float thick, float size, float near) {
    vec3 d = lamp.xyz - a * lamp.w;
    float slant = 1.0 / (abs(d.z) < 1e-5 ? 1e-5 : d.z), middle = -a.z * slant, span = thick * abs(slant);
    float enter = max(middle - span, near), leave = min(middle + span, lamp.w > 0.0 ? 1.0 : 1e4);
    if (leave <= enter) return 1.0;
    vec2 p = a.xy + d.xy * enter, q = a.xy + d.xy * leave;
    float r0 = dot(p, p), r1 = dot(q, q), out0 = 2.0 * dot(d.xy, p) * slant * shape.y;
    float sharp = 0.5 / shadeEdge(enter, size * sqrt(1.0 + out0 * out0));
    mediump vec2 part = clamp(0.5 + sharp * vec2(min(r0, r1) * shape.y - shape.x, shape.z - max(r0, r1) * shape.w), 0.0, 1.0);
    part *= part * (3.0 - 2.0 * part);
    return min(1.0, part.x + part.y);       // past the outer edge, and through the hole
}
mediump float shadeBall(vec3 a, vec4 lamp, vec4 shape, float thick, float size, float near) {
    vec3 d = lamp.xyz - a * lamp.w;
    float t = min(-dot(a, d) / dot(d, d), lamp.w > 0.0 ? 1.0 : 1e4);
    if (t <= near) return 1.0;
    float edge = shadeEdge(t, size);
    return smoothstep(-edge, edge, length(a + d * t) - shape.x);
}
// Nearest points of the line to the lamp and the capsule's axis, then the line's again for a capsule that ends short.
mediump float shadeCapsule(vec3 a, vec4 lamp, vec4 shape, float thick, float size, float near) {
    vec3 d = lamp.xyz - a * lamp.w;
    float dd = dot(d, d), ad = dot(a, d);
    float z = clamp((dd * a.z - ad * d.z) / max(dd - d.z * d.z, 1e-6 * dd), -thick, thick);
    float t = min((z * d.z - ad) / dd, lamp.w > 0.0 ? 1.0 : 1e4);
    if (t <= near) return 1.0;
    float edge = shadeEdge(t, size);
    return smoothstep(-edge, edge, length(a + d * t - vec3(0.0, 0.0, z)) - shape.x);
}
#define WF_BLOCK(shade, j) shade(blocked(j), u_blockLamp[i * WF_BLOCKERS + j], u_blockShape[j], u_blockThick[j], u_lampFall[i].w, 0.02 * unit)
#endif

// The lamps' matte light, to be multiplied by the bare surface colour. Fills in lampLight.
mediump vec3 lampDiffuse(vec3 N, int bands) {
    mediump vec3 sum = vec3(0.0);
    for (int i = 0; i < WF_LAMPS; ++i) {
        vec3 to = u_lampPlace[i].xyz - v_lampEye * u_lampPlace[i].w;
        float d2 = dot(to, to), unit = inversesqrt(d2);
        mediump float facing = dot(N, to) * unit;
        float fade = max(0.0, 1.0 - d2 * u_lampFall[i].y);
        mediump float light = u_lampFall[i].x * fade * fade / (d2 + u_lampFall[i].z);
#ifdef WF_LAMP_CONE
        light *= smoothstep(u_lampCone[i].w, mix(u_lampCone[i].w, 1.0, 0.35), -dot(to, u_lampCone[i].xyz) * unit);
#endif
#ifdef WF_BLOCKERS
#if defined(WF_IMPASTO) || defined(WF_METL_RELIEF)
        const mediump float turned = -0.5;      // raised paint or a bevel can face a lamp that its surface does not
#else
        const mediump float turned = 0.0;
#endif
        if (facing > turned && light > 0.001 && u_lampFall[i].w >= 0.0) light *= WF_SHADE;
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
