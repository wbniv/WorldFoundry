#include <oas/midnightpainterssettings.ht>
#include "midnightpainterssettings.hp"
MidnightPaintersSettings::MidnightPaintersSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind MidnightPaintersSettings::kind() const { return Actor::MidnightPaintersSettings_KIND; }
void MidnightPaintersSettings::update() {}
bool MidnightPaintersSettings::CanRender() const { return false; }
bool MidnightPaintersSettings::CanUpdate() const { return false; }
Actor* OadMidnightPaintersSettings(const SObjectStartupData* data) { return new (*data->memory) MidnightPaintersSettings(data); }
