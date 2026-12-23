// Offline loading-art study. Build and run instructions are in the adjoining plan.
#include <png.h>
#include <cstdlib>
#include <string>
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <vector>

using Bytes = std::vector<unsigned char>;
constexpr int window = 4096;

// Eight tokens per flag byte, least significant bit first. A set bit is
// a literal. A match stores distance - 1 in 12 bits and length - 3 in 4.
Bytes encode(const Bytes& src) {
    std::array<int, 65536> head;
    std::array<int, window> prev{};
    head.fill(-1);
    Bytes dst;
    const int n = static_cast<int>(src.size());
    auto hash = [&](int i) {
        return ((src[i] * 251 + src[i+1]) * 251 + src[i+2]) & 65535;
    };
    for (int i = 0; i < n;) {
        const auto flags = dst.size();
        dst.push_back(0);
        for (int bit = 1; bit < 256 && i < n; bit <<= 1) {
            int length = 1, distance = 0;
            const int limit = std::min(18, n-i);
            if (limit >= 3) {
                for (int j = head[hash(i)]; j >= 0 && i-j <= window; j = prev[j % window]) {
                    int k = 0;
                    while (k < limit && src[j+k] == src[i+k]) ++k;
                    if (k >= 3 && k > length) {
                        length = k;
                        distance = i-j;
                        if (k == limit) break;
                    }
                }
            }
            if (length == 1) {
                dst[flags] |= bit;
                dst.push_back(src[i]);
            } else {
                dst.push_back((distance-1) & 255);
                dst.push_back(((distance-1) >> 8) | ((length-3) << 4));
            }
            for (int k = 0; k < length; ++k, ++i) {
                if (n-i < 3) continue;
                auto& h = head[hash(i)];
                prev[i % window] = h;
                h = i;
            }
        }
    }
    return dst;
}

#include "decode.h"

void test(const char* name, const char* format, const Bytes& pixels, unsigned stride = 0) {
    Bytes input = pixels;
    // Vertical byte differences modulo 256. Keep the first row verbatim.
    if (stride)
        for (size_t i = input.size(); i-- > stride;) input[i] -= input[i-stride];
    auto packed = encode(input);
    Bytes output(input.size());
    decode(packed.data(), packed.size(), output.data(), output.size());
    if (stride)
        for (size_t i = stride; i < output.size(); ++i) output[i] += output[i-stride];
    if (output != pixels) throw std::runtime_error("round trip failed");
    if (std::getenv("SAVE_565") && std::string(format).find("rgb565") == 0) {
        auto write = [&](const char* suffix, const Bytes& data) {
            std::ofstream out(std::string(name) + "." + suffix, std::ios::binary);
            out.write(reinterpret_cast<const char*>(data.data()), data.size());
            if (!out) throw std::runtime_error("write failed");
        };
        write(format, packed);
        if (!stride) write("raw", pixels);
    }
    std::cout << name << ',' << format << ',' << pixels.size() << ',' << packed.size() << '\n';
}

int main(int argc, char** argv) {
    if (argc < 2) return 1;
    std::cout << "file,format,input_bytes,lzss_bytes\n";
    for (int i = 1; i < argc; ++i) {
        std::ifstream file(argv[i], std::ios::binary);
        Bytes png(std::istreambuf_iterator<char>(file), {});
        png_image image{};
        image.version = PNG_IMAGE_VERSION;
        if (!png_image_begin_read_from_memory(&image, png.data(), png.size()))
            throw std::runtime_error(image.message);
        image.format = PNG_FORMAT_RGB;
        Bytes rgb(PNG_IMAGE_SIZE(image));
        if (!png_image_finish_read(&image, nullptr, rgb.data(), 0, nullptr))
            throw std::runtime_error(image.message);
        Bytes rgb565;
        rgb565.reserve(rgb.size()/3*2);
        for (size_t j = 0; j < rgb.size(); j += 3) {
            const unsigned pixel = ((rgb[j] >> 3) << 11) | ((rgb[j+1] >> 2) << 5) | (rgb[j+2] >> 3);
            rgb565.push_back(pixel & 255);
            rgb565.push_back(pixel >> 8);
        }
        test(argv[i], "png", png);
        test(argv[i], "rgb888", rgb);
        test(argv[i], "rgb888-up", rgb, image.width*3);
        test(argv[i], "rgb565", rgb565);
        test(argv[i], "rgb565-up", rgb565, image.width*2);
    }
}
