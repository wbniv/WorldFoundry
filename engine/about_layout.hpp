#pragma once
#include <algorithm>
#include <string>
#include <vector>

namespace wfabout {
struct Copy { const char *title, *description, *credit, *change, *techniques; };
inline const Copy* lookup(const std::string& title) {
    static const Copy cards[] = {
#include "../wflevels/about_copy.inc"
    };
    for (const auto& card : cards) if (title == card.title) return &card;
    return nullptr;
}

enum class Style { Title, Body, Heading };
struct Span { int row; float x; Style style; std::string text; };
struct Layout {
    std::vector<Span> spans;
    int rows = 0;
};

// Measure using each form's own fonts. The description continues on the
// title's last line whenever the next word fits. Wrap only at spaces.
template<class Measure>
Layout layout(const Copy& copy, float width, Measure measure) {
    Layout result;
    int row = 0;
    float x = 0;
    auto append = [&](Style style, const std::string& text) {
        size_t begin = 0;
        while (begin < text.size()) {
            size_t end = text.find(' ', begin);
            if (end == std::string::npos) end = text.size();
            std::string word = text.substr(begin, end - begin);
            begin = end + 1;
            if (word.empty()) continue;
            float gap = x ? measure(style, " ") : 0;
            float w = measure(style, word);
            if (x && x + gap + w > width) { ++row; x = gap = 0; }
            if (x && result.spans.back().style == style)
                result.spans.back().text += " " + word;
            else result.spans.push_back({row, x + gap, style, word});
            x += gap + w;
        }
    };
    append(Style::Title, copy.title);
    append(Style::Body, copy.description);
    auto section = [&](const char* heading, const char* body) {
        ++row; x = 0;
        append(Style::Heading, heading);
        ++row; x = 0;
        append(Style::Body, body);
    };
    if (*copy.credit) section(copy.credit, copy.change);
    section("Featured techniques", copy.techniques);
    result.rows = row + 1;
    return result;
}
} // namespace wfabout
