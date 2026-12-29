// Shared GLSL / Metal code. The including backend defines UW2 and UW3 (vec2/vec3 or float2/float3)
// just before this file, so neither backend's binary carries the other's branch.
R"UW(
#ifdef WF_STYLE

// Projection is in world units. The receiver normal controls incidence.
// Attenuate once on the return path, after shading and emission.
float waterWeb(UW3 receiver, UW3 web) {
    if (web.x <= 0.0 || receiver.z <= 0.0) return 0.0;
    UW2 p = receiver.xy * web.y;
    float t = web.z;
    float s = sin(p.x + t) + sin(p.y * 1.31 - t * 0.83)
            + sin((p.x + p.y) * 0.71 + t * 1.13) + sin((p.x - p.y) * 0.87 - t * 0.61);
    return web.x * receiver.z * pow(max(0.0, 1.0 - abs(s) * 0.5), 6.0);
}

bool waterFog(int flags, bool absorbed) {
    return (flags & 4) != 0 || (!absorbed && (flags & 2) == 0);
}

UW3 waterTransmission(int flags, UW3 k, UW3 eye, UW3 vertexT, float fogFactor) {
    UW3 transmission = (flags & 1) != 0 ? exp(-k * length(eye)) : vertexT;
    return waterFog(flags, true) ? transmission * fogFactor : transmission;
}
#endif
)UW"
