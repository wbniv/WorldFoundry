#include <oas/lanternbridgesettings.ht>
#include "lanternbridgesettings.hp"
LanternBridgeSettings::LanternBridgeSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind LanternBridgeSettings::kind() const { return Actor::LanternBridgeSettings_KIND; }
void LanternBridgeSettings::update() {}
bool LanternBridgeSettings::CanRender() const { return false; }
bool LanternBridgeSettings::CanUpdate() const { return false; }
Actor* OadLanternBridgeSettings(const SObjectStartupData* data) { return new (*data->memory) LanternBridgeSettings(data); }
