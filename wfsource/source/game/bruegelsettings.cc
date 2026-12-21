#include <oas/bruegelsettings.ht>
#include "bruegelsettings.hp"
BruegelSettings::BruegelSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind BruegelSettings::kind() const { return Actor::BruegelSettings_KIND; }
void BruegelSettings::update() {}
bool BruegelSettings::CanRender() const { return false; }
bool BruegelSettings::CanUpdate() const { return false; }
Actor* OadBruegelSettings(const SObjectStartupData* data) { return new (*data->memory) BruegelSettings(data); }
