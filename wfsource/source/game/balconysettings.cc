#include <oas/balconysettings.ht>
#include "balconysettings.hp"
BalconySettings::BalconySettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind BalconySettings::kind() const { return Actor::BalconySettings_KIND; }
void BalconySettings::update() {}
bool BalconySettings::CanRender() const { return false; }
bool BalconySettings::CanUpdate() const { return false; }
Actor* OadBalconySettings(const SObjectStartupData* data) { return new (*data->memory) BalconySettings(data); }
