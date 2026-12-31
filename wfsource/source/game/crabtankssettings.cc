#include <oas/crabtankssettings.ht>
#include "crabtankssettings.hp"
CrabTanksSettings::CrabTanksSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind CrabTanksSettings::kind() const { return Actor::CrabTanksSettings_KIND; }
void CrabTanksSettings::update() {}
bool CrabTanksSettings::CanRender() const { return false; }
bool CrabTanksSettings::CanUpdate() const { return false; }
Actor* OadCrabTanksSettings(const SObjectStartupData* data) { return new (*data->memory) CrabTanksSettings(data); }
