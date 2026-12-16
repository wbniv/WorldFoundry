//==============================================================================
// baselinesettings.cc: see baselinesettings.hp.
//==============================================================================
#include <oas/baselinesettings.ht>
#include "baselinesettings.hp"
BaselineSettings::BaselineSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind BaselineSettings::kind() const { return Actor::BaselineSettings_KIND; }
void BaselineSettings::update() {}
bool BaselineSettings::CanRender() const { return false; }
bool BaselineSettings::CanUpdate() const { return false; }
Actor* OadBaselineSettings(const SObjectStartupData* data) { return new (*data->memory) BaselineSettings(data); }
