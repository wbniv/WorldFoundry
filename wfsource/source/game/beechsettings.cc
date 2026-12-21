#include <oas/beechsettings.ht>
#include "beechsettings.hp"
BeechSettings::BeechSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind BeechSettings::kind() const { return Actor::BeechSettings_KIND; }
void BeechSettings::update() {}
bool BeechSettings::CanRender() const { return false; }
bool BeechSettings::CanUpdate() const { return false; }
Actor* OadBeechSettings(const SObjectStartupData* data) { return new (*data->memory) BeechSettings(data); }
