#include <oas/maplesettings.ht>
#include "maplesettings.hp"
MapleSettings::MapleSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind MapleSettings::kind() const { return Actor::MapleSettings_KIND; }
void MapleSettings::update() {}
bool MapleSettings::CanRender() const { return false; }
bool MapleSettings::CanUpdate() const { return false; }
Actor* OadMapleSettings(const SObjectStartupData* data) { return new (*data->memory) MapleSettings(data); }
