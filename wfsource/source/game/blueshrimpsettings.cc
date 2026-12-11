#include <oas/blueshrimpsettings.ht>
#include "blueshrimpsettings.hp"
BlueShrimpSettings::BlueShrimpSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind BlueShrimpSettings::kind() const { return Actor::BlueShrimpSettings_KIND; }
void BlueShrimpSettings::update() {}
bool BlueShrimpSettings::CanRender() const { return false; }
bool BlueShrimpSettings::CanUpdate() const { return false; }
Actor* OadBlueShrimpSettings(const SObjectStartupData* data) { return new (*data->memory) BlueShrimpSettings(data); }
