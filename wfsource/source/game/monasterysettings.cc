#include <oas/monasterysettings.ht>
#include "monasterysettings.hp"
MonasterySettings::MonasterySettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind MonasterySettings::kind() const { return Actor::MonasterySettings_KIND; }
void MonasterySettings::update() {}
bool MonasterySettings::CanRender() const { return false; }
bool MonasterySettings::CanUpdate() const { return false; }
Actor* OadMonasterySettings(const SObjectStartupData* data) { return new (*data->memory) MonasterySettings(data); }
