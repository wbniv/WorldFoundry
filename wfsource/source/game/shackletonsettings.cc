#include <oas/shackletonsettings.ht>
#include "shackletonsettings.hp"
ShackletonSettings::ShackletonSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind ShackletonSettings::kind() const { return Actor::ShackletonSettings_KIND; }
void ShackletonSettings::update() {}
bool ShackletonSettings::CanRender() const { return false; }
bool ShackletonSettings::CanUpdate() const { return false; }
Actor* OadShackletonSettings(const SObjectStartupData* data) { return new (*data->memory) ShackletonSettings(data); }
