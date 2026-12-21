#include <oas/crabsettings.ht>
#include "crabsettings.hp"
CrabSettings::CrabSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind CrabSettings::kind() const { return Actor::CrabSettings_KIND; }
void CrabSettings::update() {}
bool CrabSettings::CanRender() const { return false; }
bool CrabSettings::CanUpdate() const { return false; }
Actor* OadCrabSettings(const SObjectStartupData* data) { return new (*data->memory) CrabSettings(data); }
