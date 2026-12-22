#include <oas/reefsettings.ht>
#include "reefsettings.hp"
#include "underwater.hp"
ReefSettings::ReefSettings(const SObjectStartupData* data) : Actor(data) {
    const int bytes = data->objectData->OADSize;
    _hasWater = bytes >= 0 && size_t(bytes) >= sizeof(_ReefSettings);
    if (!_hasWater) fprintf(stderr, "Missing underwater settings in ReefSettings, rebuild level\n");
}
Actor::EActorKind ReefSettings::kind() const { return Actor::ReefSettings_KIND; }
void ReefSettings::update() { if (!_waterReady) OnPropertiesChanged(nullptr, 0); }
bool ReefSettings::CanRender() const { return false; }
bool ReefSettings::CanUpdate() const { return true; }
void ReefSettings::OnPropertiesChanged(const std::uint32_t*, size_t) {
    _waterReady = !_hasWater || ApplyUnderwater(*static_cast<const _ReefSettings*>(_oadData));
}
Actor* OadReefSettings(const SObjectStartupData* data) { return new (*data->memory) ReefSettings(data); }
