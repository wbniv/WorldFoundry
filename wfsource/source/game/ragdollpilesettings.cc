#include <oas/ragdollpilesettings.ht>
#include "ragdollpilesettings.hp"
RagdollPileSettings::RagdollPileSettings(const SObjectStartupData* data) : Actor(data) {}
Actor::EActorKind RagdollPileSettings::kind() const { return Actor::RagdollPileSettings_KIND; }
void RagdollPileSettings::update() {}
bool RagdollPileSettings::CanRender() const { return false; }
bool RagdollPileSettings::CanUpdate() const { return false; }
Actor* OadRagdollPileSettings(const SObjectStartupData* data) { return new (*data->memory) RagdollPileSettings(data); }
