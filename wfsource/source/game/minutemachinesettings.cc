#include <oas/minutemachinesettings.ht>
#include "minutemachinesettings.hp"
MinuteMachineSettings::MinuteMachineSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind MinuteMachineSettings::kind() const { return Actor::MinuteMachineSettings_KIND; }
void MinuteMachineSettings::update() {}
bool MinuteMachineSettings::CanRender() const { return false; }
bool MinuteMachineSettings::CanUpdate() const { return false; }
Actor* OadMinuteMachineSettings(const SObjectStartupData* data) { return new (*data->memory) MinuteMachineSettings(data); }
