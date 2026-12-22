#pragma once
#include <string>
#include <vector>
#include <cstdint>

namespace levelmenu {
// Only schemas with an entry editor can open before a level exists. Registration
// happens in the owning module. Do not construct or bind a form while browsing.
struct EntryEditor {
    const char* schema;
    void (*open)(uint32_t);
    bool (*finish)(); // consume an explicit apply-and-start request
    EntryEditor* next;
    static EntryEditor*& head() { static EntryEditor* first = nullptr; return first; }
    EntryEditor(const char* name, void (*begin)(uint32_t), bool (*end)())
        : schema(name), open(begin), finish(end), next(head()) { head() = this; }
    static EntryEditor* find(const std::string& schema) {
        for (auto* e = head(); e; e = e->next)
            if (schema == e->schema) return e;
        return nullptr;
    }
};
}
