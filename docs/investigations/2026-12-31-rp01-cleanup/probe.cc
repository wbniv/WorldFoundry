// Input files are unmodified slices of the compiled level, written by probe.py.
#include "runtime_oad_adapter.hpp"
#include <cassert>
#include <fstream>
#include <iostream>
#include <iterator>

static std::vector<uint8_t> bytes(const char* name) {
    std::ifstream stream(name, std::ios::binary);
    assert(stream);
    return {std::istreambuf_iterator<char>(stream), {}};
}

int main(int argc, char** argv) {
    assert(argc == 4);
    const uint32_t actor = std::stoul(argv[1]), first = std::stoul(argv[2]), offset = std::stoul(argv[3]);
    const auto oad = bytes("descriptor"), common = bytes("common");
    auto payload = bytes("payload");
    std::vector<wfprops::CommonPage> pages;
    wfprops::Object object;
    std::string error;
    if (!wfprops::buildOadObject(actor, "FieldTypes", "Probe", oad.data(), oad.size(),
                                 first, offset, payload.data(), payload.size(), common.data(),
                                 common.size(), object, error)) {
        std::cerr << error << '\n';
        return 1;
    }
    const wfprops::Field* slider = nullptr;
    for (const auto& field : object.fields) {
        if (field.stored()) std::cout << field.key << '\n';
        if (field.key == "int-slider-stepped") slider = &field;
    }
    assert(slider && !slider->readonly && slider->stepUp == 5 && slider->stepDown == 2);
    auto draft = object.values;
    assert(draft.at(slider->id) == "7");
    draft[slider->id] = "12";
    if (!wfprops::applyOadObject(oad.data(), oad.size(), first, offset, payload.data(), payload.size(),
                                 common.data(), common.size(), pages, draft, error)) {
        std::cerr << error << '\n';
        return 1;
    }
    std::string value;
    assert(wfprops::readOadField(*slider, payload.data(), payload.size(), common.data(),
                                 common.size(), pages, value) && value == "12");
}
