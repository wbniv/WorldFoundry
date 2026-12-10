#include <oas/icelandvillagesettings.ht>
#include "icelandvillagesettings.hp"
IcelandVillageSettings::IcelandVillageSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind IcelandVillageSettings::kind() const { return Actor::IcelandVillageSettings_KIND; }
void IcelandVillageSettings::update() {}
bool IcelandVillageSettings::CanRender() const { return false; }
bool IcelandVillageSettings::CanUpdate() const { return false; }
Actor* OadIcelandVillageSettings(const SObjectStartupData* data) { return new (*data->memory) IcelandVillageSettings(data); }
