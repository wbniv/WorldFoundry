#include <oas/clownfishsettings.ht>
#include "clownfishsettings.hp"
ClownfishSettings::ClownfishSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind ClownfishSettings::kind() const { return Actor::ClownfishSettings_KIND; }
void ClownfishSettings::update() {}
bool ClownfishSettings::CanRender() const { return false; }
bool ClownfishSettings::CanUpdate() const { return false; }
Actor* OadClownfishSettings(const SObjectStartupData* data) { return new (*data->memory) ClownfishSettings(data); }
