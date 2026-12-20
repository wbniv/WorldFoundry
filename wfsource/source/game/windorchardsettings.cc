#include <oas/windorchardsettings.ht>
#include "windorchardsettings.hp"
WindOrchardSettings::WindOrchardSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind WindOrchardSettings::kind() const { return Actor::WindOrchardSettings_KIND; }
void WindOrchardSettings::update() {}
bool WindOrchardSettings::CanRender() const { return false; }
bool WindOrchardSettings::CanUpdate() const { return false; }
Actor* OadWindOrchardSettings(const SObjectStartupData* data) { return new (*data->memory) WindOrchardSettings(data); }
