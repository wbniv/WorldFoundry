#include <oas/condosettings.ht>
#include "condosettings.hp"
CondoSettings::CondoSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind CondoSettings::kind() const { return Actor::CondoSettings_KIND; }
void CondoSettings::update() {}
bool CondoSettings::CanRender() const { return false; }
bool CondoSettings::CanUpdate() const { return false; }
Actor* OadCondoSettings(const SObjectStartupData* data) { return new (*data->memory) CondoSettings(data); }
