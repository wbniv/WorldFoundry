R"CEL(
#ifdef WF_STYLE
// Directional response only. Leave ambient light, albedo and alpha continuous.
// Thresholds are halfway between tones (0.25 and 0.75 for three tones).
float celResponse(float cosine, float bands) {
    float steps = max(1.0, bands - 1.0);
    float x = clamp(cosine, 0.0, 1.0) * steps;
    float halfWidth = clamp(fwidth(x) * 0.5, 0.0001, 0.5);
    float tone = floor(x) + smoothstep(0.5 - halfWidth, 0.5 + halfWidth, x - floor(x));
    return bands == 1.0 ? 1.0 : tone / steps;
}
#endif
)CEL"
