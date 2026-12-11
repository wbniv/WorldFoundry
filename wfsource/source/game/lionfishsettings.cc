#include <oas/lionfishsettings.ht>
#include "lionfishsettings.hp"
LionfishSettings::LionfishSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind LionfishSettings::kind() const { return Actor::LionfishSettings_KIND; }
void LionfishSettings::update() {}
bool LionfishSettings::CanRender() const { return false; }
bool LionfishSettings::CanUpdate() const { return false; }
Actor* OadLionfishSettings(const SObjectStartupData* data) { return new (*data->memory) LionfishSettings(data); }
