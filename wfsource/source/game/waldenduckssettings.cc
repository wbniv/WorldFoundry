#include <oas/waldenduckssettings.ht>
#include "waldenduckssettings.hp"
WaldenDucksSettings::WaldenDucksSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind WaldenDucksSettings::kind() const { return Actor::WaldenDucksSettings_KIND; }
void WaldenDucksSettings::update() {}
bool WaldenDucksSettings::CanRender() const { return false; }
bool WaldenDucksSettings::CanUpdate() const { return false; }
Actor* OadWaldenDucksSettings(const SObjectStartupData* data) { return new (*data->memory) WaldenDucksSettings(data); }
