#include <oas/arowanasettings.ht>
#include "arowanasettings.hp"
ArowanaSettings::ArowanaSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind ArowanaSettings::kind() const { return Actor::ArowanaSettings_KIND; }
void ArowanaSettings::update() {}
bool ArowanaSettings::CanRender() const { return false; }
bool ArowanaSettings::CanUpdate() const { return false; }
Actor* OadArowanaSettings(const SObjectStartupData* data) { return new (*data->memory) ArowanaSettings(data); }
