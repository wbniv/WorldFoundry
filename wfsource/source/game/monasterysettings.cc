#include <oas/monasterysettings.ht>
#include "monasterysettings.hp"
#include <gfx/renderer_backend.hp>
#include "../../../engine/indexed_palette.h"
#include <cstdio>

// The level's one palette table holds a table per combination of its indexed
// banks: indices 0-127 the yak coat, 128-255 the prayer flags
// (docs/plans/2026-12-03-gompa-yak-coats.md, "Bank layout";
// docs/plans/2026-12-03-prayer-flag-jitter-and-texture.md). Table number =
// coat * flag sets + flag set. The table count is coats x flag sets, so the
// number of flag sets is read from the table.
static constexpr std::size_t kYakCoats = 5;     // monasterysettings.oas "Yak coat"

MonasterySettings::MonasterySettings(const SObjectStartupData* data) : Actor(data) {}
MonasterySettings::~MonasterySettings() { RendererBackendGet().SetMipmappingEnabled(true); }
Actor::EActorKind MonasterySettings::kind() const { return Actor::MonasterySettings_KIND; }
void MonasterySettings::update() {
    const auto* settings = static_cast<const _MonasterySettings*>(_oadData);
    if (settings) RendererBackendGet().SetMipmappingEnabled(settings->Mipmapping != 0);
    auto& palette = wfpalette::active();
    // A level built before the coats has no table and no indexed material; the
    // renderer stops loudly if an indexed material ever draws without one.
    if (settings && settings->Yakcoat >= 0 && palette.count() != 0) {
        const std::size_t flagSets = palette.count() / kYakCoats;
        if (palette.count() % kYakCoats != 0) {
            std::fprintf(stderr, "INDEXED_PALETTE monastery needs %zu yak coats x flag sets, has %zu tables\n",
                         kYakCoats, palette.count());
            std::abort();
        }
        const auto flagSet = static_cast<std::size_t>(settings->Flagcolours >= 0 ? settings->Flagcolours : 0);
        if (flagSet >= flagSets) {
            std::fprintf(stderr, "INDEXED_PALETTE monastery flag colours %zu of %zu sets\n", flagSet, flagSets);
            std::abort();
        }
        const auto selected = static_cast<std::size_t>(settings->Yakcoat) * flagSets + flagSet;
        if (palette.current() != selected && palette.select(selected))
            std::fprintf(stderr, "INDEXED_PALETTE selection=%zu\n", selected);
    }
}
bool MonasterySettings::CanRender() const { return false; }
bool MonasterySettings::CanUpdate() const { return true; }
Actor* OadMonasterySettings(const SObjectStartupData* data) { return new (*data->memory) MonasterySettings(data); }
