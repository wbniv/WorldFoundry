#pragma once
#include "runtime_diagnostics_form.hpp"

inline wfprops::Object diagnostics(uint32_t actor) {
    return wfoptions::diagnosticsForm(actor, "Runtime settings", {
        {"memory_object_heap_bytes","400000"}, {"memory_permanent_asset_bytes","2000000"},
        {"memory_room_asset_bytes","24000000"}, {"memory_active_room_slots","1"},
        {"memory_doom_stick","1"}, {"memory_bungee_camera","1"}});
}
