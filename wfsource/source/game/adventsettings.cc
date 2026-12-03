#include <oas/adventsettings.ht>
#include "adventsettings.hp"
AdventSettings::AdventSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind AdventSettings::kind() const { return Actor::AdventSettings_KIND; }
void AdventSettings::update() {}
bool AdventSettings::CanRender() const { return false; }
bool AdventSettings::CanUpdate() const { return false; }
Actor* OadAdventSettings(const SObjectStartupData* data) { return new (*data->memory) AdventSettings(data); }
