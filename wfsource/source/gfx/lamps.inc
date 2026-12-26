R"LAMP(
#ifdef WF_LAMPS
// Lamps in a place (docs/howto/lighting.md, "Lamps in a place"). Everything here is in eye space. A lamp whose place has
// w = 0 is a sun: the place is then the direction to it, one unit long, and every distance comes out as 1.
in vec3 v_lampEye, v_lampNormal;
uniform vec4 u_lampPlace[WF_LAMPS];
uniform vec4 u_lampFall[WF_LAMPS];      // power, 1 / reach squared, softening
uniform vec3 u_lampColor[WF_LAMPS];
#ifdef WF_LAMP_CONE
uniform vec4 u_lampCone[WF_LAMPS];      // the way it shines, and the cosine at the beam's edge
#endif
float lampLight[WF_LAMPS];              // how much of each lamp reaches this pixel; highlights use it too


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
