#pragma once
#include <algorithm>
#include <cmath>

namespace wfshader {
// Shared by GL, GLES, WebGL and Metal. Keep the time palette out of shader code.
struct PaintedSky {
    float hour = 0, relief = 0, stars = 0, middleBlue[3] = {};

    void update(float inputHour, float inputRelief, float inputStars)
    {
        hour = std::clamp(inputHour,0.f,24.f);
        relief = std::clamp(inputRelief,0.f,1.f);
        stars = std::clamp(inputStars,0.f,1.f);
        // Interpolate once per frame in linear light, including the midnight seam.
        struct Key { float h; int rgb[3]; };
        static constexpr Key keys[] = {
            {0,{20,38,91}}, {5,{20,38,91}}, {5.5,{37,62,128}},
            {6.25,{100,154,198}}, {12,{67,143,202}}, {17.5,{56,107,171}},
            {18.1,{48,73,134}}, {18.5,{32,55,110}}, {19,{20,38,91}}, {24,{20,38,91}}
        };
        const Key* b = keys+1;
        while (b->h < hour) ++b;
        const Key& a = *(b-1);
        float t = (hour-a.h)/(b->h-a.h);
        t = t*t*(3.f-2.f*t);
        for (int i=0; i<3; ++i) {
            float x = std::pow(a.rgb[i]/255.f,2.2f);
            float y = std::pow(b->rgb[i]/255.f,2.2f);
            middleBlue[i] = std::pow(x+(y-x)*t,1.f/2.2f);
        }
    }
};
}
