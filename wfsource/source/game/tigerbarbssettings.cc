#include <oas/tigerbarbssettings.ht>
#include "tigerbarbssettings.hp"
TigerBarbsSettings::TigerBarbsSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind TigerBarbsSettings::kind() const { return Actor::TigerBarbsSettings_KIND; }
void TigerBarbsSettings::update() {}
bool TigerBarbsSettings::CanRender() const { return false; }
bool TigerBarbsSettings::CanUpdate() const { return false; }
Actor* OadTigerBarbsSettings(const SObjectStartupData* data) { return new (*data->memory) TigerBarbsSettings(data); }
