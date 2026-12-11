#include <oas/bettasettings.ht>
#include "bettasettings.hp"
BettaSettings::BettaSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind BettaSettings::kind() const { return Actor::BettaSettings_KIND; }
void BettaSettings::update() {}
bool BettaSettings::CanRender() const { return false; }
bool BettaSettings::CanUpdate() const { return false; }
Actor* OadBettaSettings(const SObjectStartupData* data) { return new (*data->memory) BettaSettings(data); }
