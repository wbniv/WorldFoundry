#pragma once
#include "../engine/runtime_oad_adapter.hpp"
#include <cassert>
#include <fstream>
#include <iterator>
#include <memory>
#include <stdexcept>

namespace fixture {
using namespace wfprops;

inline uint32_t id(const Object& obj, const std::string& key) {
    for (const auto& field : obj.fields)
        if (field.stored() && field.key == key) return field.id;
    throw std::runtime_error("Missing field " + key);
}

inline std::string read(const Object& obj, const std::string& key) {
    std::string value;
    assert(obj.readValue(id(obj, key), value));
    return value;
}

struct Actor {
    std::vector<uint8_t> descriptor, common, payload;
    uint32_t first, offset;

    explicit Actor(const std::string& dir) {
        auto bytes = [&](const char* file) {
            std::ifstream input(dir + "/" + file, std::ios::binary);
            assert(input);
            return std::vector<uint8_t>(std::istreambuf_iterator<char>(input), {});
        };
        descriptor = bytes("descriptor.oad");
        common = bytes("common");
        payload = bytes("payload");
        std::ifstream layout(dir + "/layout");
        assert(layout >> first >> offset);
    }

    Object make(uint32_t actor, const std::string& schema, const std::string& title) const {
        // Each instance owns its writes, even across removal and recreation.
        struct Storage {
            std::vector<uint8_t> data;
            std::vector<CommonPage> pages;
            std::map<uint32_t, Field> fields;
        };
        auto storage = std::make_shared<Storage>();
        storage->data = payload;
        Object obj;
        std::string error;
        if (!buildOadObject(actor, schema, title, descriptor.data(), descriptor.size(), first, offset,
                            payload.data(), payload.size(), common.data(), common.size(), obj, error))
            throw std::runtime_error(error);
        for (const auto& f : obj.fields) if (f.stored()) storage->fields.emplace(f.id, f);
        obj.read = [this, storage](uint32_t key, std::string& value) {
            return readOadField(storage->fields.at(key), storage->data.data(), storage->data.size(),
                                common.data(), common.size(), storage->pages, value);
        };
        obj.apply = [this, storage](const auto& values, std::string& reason) {
            return applyOadObject(descriptor.data(), descriptor.size(), first, offset,
                                  storage->data.data(), storage->data.size(), common.data(),
                                  common.size(), storage->pages, values, reason);
        };
        return obj;
    }
};
}
