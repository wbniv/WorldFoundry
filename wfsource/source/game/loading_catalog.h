#pragma once
#include <sstream>
#include <string>
#include <vector>

// Resolve only the level filename field; menu labels can contain spaces.
// A standalone -L launch has no TOC index, so it needs exactly one entry.
namespace wfloading {
inline std::string levelId(const std::string& manifest, int index) {
    std::istringstream lines(manifest);
    std::vector<std::string> ids;
    std::string line;
    const std::string suffix = "-standalone.iff";
    while (std::getline(lines, line)) {
        std::istringstream fields(line);
        std::string key, file;
        if (!(fields >> key) || key != "level") continue;
        if (!(fields >> file) || file.size() <= suffix.size() ||
            file.compare(file.size() - suffix.size(), suffix.size(), suffix) != 0 ||
            file.find_first_of("/\\") != std::string::npos) return {};
        std::string rest;
        std::getline(fields, rest);
        if (rest.find('|') == std::string::npos) return {};
        ids.push_back(file.substr(0, file.size() - suffix.size()));
    }
    if (index < 0) { if (ids.size() != 1) return {}; index = 0; }
    return static_cast<std::size_t>(index) < ids.size() ? ids[index] : std::string{};
}
}
