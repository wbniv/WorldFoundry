#include <oas/seastarssettings.ht>
#include "seastarssettings.hp"
#include "underwater.hp"
#include <random>
SeaStarsSettings::SeaStarsSettings(const SObjectStartupData* data) : Actor(data) {
    const int bytes = data->objectData->OADSize;
    _hasWater = bytes >= 0 && size_t(bytes) >= sizeof(_SeaStarsSettings);
    if (!_hasWater) fprintf(stderr, "Missing underwater settings in SeaStarsSettings, rebuild level\n");
}
Actor::EActorKind SeaStarsSettings::kind() const { return Actor::SeaStarsSettings_KIND; }
bool SeaStarsSettings::CanRender() const { return false; }
bool SeaStarsSettings::CanUpdate() const { return true; }

void SeaStarsSettings::update() {
    if (!_entrySeeded) {
        _entrySeeded = true;
        std::random_device entropy;
        GetMailboxes().WriteMailbox(kSeaStarsEntrySeedMailbox, Scalar(float(1 + entropy() % 32767)));
    }
    if (!_waterReady) OnPropertiesChanged(nullptr, 0);
}
void SeaStarsSettings::OnPropertiesChanged(const std::uint32_t*, size_t) {
    _waterReady = !_hasWater || ApplyUnderwater(*static_cast<const _SeaStarsSettings*>(_oadData));
}
Actor* OadSeaStarsSettings(const SObjectStartupData* data) { return new (*data->memory) SeaStarsSettings(data); }
