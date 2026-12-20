#include <oas/faerysettings.ht>
#include "faerysettings.hp"
FaerySettings::FaerySettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind FaerySettings::kind() const { return Actor::FaerySettings_KIND; }
void FaerySettings::update() {}
bool FaerySettings::CanRender() const { return false; }
bool FaerySettings::CanUpdate() const { return false; }
Actor* OadFaerySettings(const SObjectStartupData* data) { return new (*data->memory) FaerySettings(data); }
