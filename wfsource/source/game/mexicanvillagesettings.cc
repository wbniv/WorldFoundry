#include <oas/mexicanvillagesettings.ht>
#include "mexicanvillagesettings.hp"
MexicanVillageSettings::MexicanVillageSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind MexicanVillageSettings::kind() const { return Actor::MexicanVillageSettings_KIND; }
void MexicanVillageSettings::update() {}
bool MexicanVillageSettings::CanRender() const { return false; }
bool MexicanVillageSettings::CanUpdate() const { return false; }
Actor* OadMexicanVillageSettings(const SObjectStartupData* data) { return new (*data->memory) MexicanVillageSettings(data); }
