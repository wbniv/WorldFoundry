// Shared GLSL / Metal fragment code. The caller supplies linear RGB and
// a model-space pigment coordinate, independent of the display-space grain.
// The including backend defines WC2, WC3, WC4, WC_DX and WC_DY just before this file
// (vec* and dFdx/dFdy, or float* and dfdx/dfdy), so neither backend's binary carries
// the other's branch; this file undefines them at its end.
R"WC(

float wcHash(WC2 p) {
    WC3 q = fract(p.xyx * WC3(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

// Hash all four corners of an XY slice together. Blending adjacent
// slices keeps the texture continuous around roots, hats and branches.
float wcSlice(float seed, WC2 t) {
    WC4 q = fract((seed + WC4(0.0, 1.0, 157.0, 158.0)) * 0.1031);
    q *= q + 33.33;
    q = fract(q * (q + q));
    return mix(mix(q.x,q.y,t.x), mix(q.z,q.w,t.x), t.y);
}

float wcPigment(WC3 p) {
    WC3 footprint = fwidth(p);
    float size = max(footprint.x, max(footprint.y, footprint.z));
    WC3 i = floor(p), t = fract(p);
    t = t * t * (3.0 - 2.0 * t);
    float seed = dot(i, WC3(1.0, 157.0, 113.0));
    float layer = mix(wcSlice(seed,t.xy), wcSlice(seed + 113.0,t.xy), t.z);
    return (layer - 0.5) * (1.0 - smoothstep(0.4, 1.35, size));
}

WC3 watercolor(WC3 light, WC3 localPos, WC3 eye, WC2 pixel, WC4 controls) {
    float pool = wcPigment(localPos * 0.48);
    float tide = wcPigment(localPos * 2.1 + pool * 0.85);
    float grain = wcPigment(localPos * 14.0);
    float variation = controls.y * (0.58 * pool + 0.39 * tide + 0.23 * grain);

    // A broken dry edge on grazing faces. No sampling across silhouettes.
    WC3 n = cross(WC_DX(eye), WC_DY(eye));
    float facing = abs(dot(n,eye)) / sqrt(max(1.0e-24, dot(n,n) * dot(eye,eye)));
    float edge = (1.0 - smoothstep(0.04, 0.38, facing)) * (0.56 + tide) * controls.z;
    float tooth = controls.w * (wcHash(floor(pixel)) - 0.5);
    WC3 paper = WC3(1.0, 0.965, 0.88) * (1.0 + 0.075 * tooth);

    // Thin pigment reveals paper, while denser pools retain the local hue.
    // Keep overbright light for the normal exposure and bloom resolve.
    WC3 base = clamp(light, 0.0, 1.0);
    float luma = dot(base, WC3(0.213, 0.715, 0.072));
    WC3 hue = max(WC3(0.0), base + (base - luma) * 0.24);
    float value = sqrt(luma);
    float reveal = clamp(value * (0.22 - variation), 0.0, 0.42);
    WC3 pigment = hue * (1.15 - 0.16 * value - variation);
    WC3 paint = paper * mix(pigment, WC3(1.0), reveal);
    paint *= 1.0 - edge * 0.52;
    paint += max(light - 1.0, WC3(0.0));
    return mix(light, paint, controls.x);
}
#undef WC2
#undef WC3
#undef WC4
#undef WC_DX
#undef WC_DY
)WC"
