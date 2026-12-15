// Reads an ABUT payload (stdin: the chunk as scripts/about_art.py wrote it) with engine/about_card.h and prints
// "<name>|<version>|<width>|<height>|<pixel sum>|<runs on a 32x18 grid>|<run length total>".
#include "about_card.h"
#include <cassert>
#include <cstdio>
#include <iterator>
#include <iostream>
#include <vector>

int main(int argc, char** argv) {
    std::vector<std::uint8_t> in((std::istreambuf_iterator<char>(std::cin)), std::istreambuf_iterator<char>());
    assert(in.size() >= 8 && in[0] == 'A' && in[1] == 'B' && in[2] == 'U' && in[3] == 'T');
    const std::uint32_t size = in[4] | (in[5] << 8) | (in[6] << 16) | (std::uint32_t(in[7]) << 24);
    assert(8 + size <= in.size());
    if (argc > 1 && std::string(argv[1]) == "full") {
        wfabout::Card card;
        assert(wfabout::parse(in.data() + 8, size, card));
        std::cout << card.artWidth << " " << card.artHeight << " ";
        std::cout.write(reinterpret_cast<const char*>(card.artwork.data()), card.artwork.size());
        return 0;
    }
    if (argc > 1) {                                            // damaged payloads are refused, the old card kept
        assert(wfabout::load(in.data() + 8, size));
        assert(!wfabout::load(in.data() + 8, size - 1));
        assert(!wfabout::load(in.data() + 8, 5));
        assert(wfabout::active().present());
        wfabout::reset();
        assert(!wfabout::active().present());
        return 0;
    }
    wfabout::Card card;
    if (!wfabout::parse(in.data() + 8, size, card)) { std::puts("invalid"); return 1; }
    unsigned long sum = 0;
    for (auto v : card.rgb) sum += v;
    const auto runs = wfabout::runs(card, 32, 18);
    unsigned long covered = 0;
    for (const auto& r : runs) covered += r.length;
    std::printf("%s|%s|%u|%u|%lu|%zu|%lu\n", card.name.c_str(), card.version.c_str(), card.width, card.height, sum, runs.size(), covered);
    return 0;
}
