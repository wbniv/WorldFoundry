#include <oas/mondriaansettings.ht>
#include "mondriaansettings.hp"
MondriaanSettings::MondriaanSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind MondriaanSettings::kind() const { return Actor::MondriaanSettings_KIND; }
void MondriaanSettings::update() {}
bool MondriaanSettings::CanRender() const { return false; }
bool MondriaanSettings::CanUpdate() const { return false; }
Actor* OadMondriaanSettings(const SObjectStartupData* data) { return new (*data->memory) MondriaanSettings(data); }
