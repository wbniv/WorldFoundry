#include <oas/waldensettings.ht>
#include "waldensettings.hp"
WaldenSettings::WaldenSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind WaldenSettings::kind() const { return Actor::WaldenSettings_KIND; }
void WaldenSettings::update() {}
bool WaldenSettings::CanRender() const { return false; }
bool WaldenSettings::CanUpdate() const { return false; }
Actor* OadWaldenSettings(const SObjectStartupData* data) { return new (*data->memory) WaldenSettings(data); }
