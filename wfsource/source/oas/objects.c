/*============================================================================*/
/* objects.c: created from objects.s, DO NOT MODIFY */
/*============================================================================*/











extern "C" {
#include "oas/oad.h"
}

/*============================================================================*/
/* note this routine may return NULL, if it does, it means there is no object to add (probably a template object) */

Actor*
ConstructOadObject(int32 type, const SObjectStartupData* startData)
{
	Actor* object = NULL;
	switch(type)
	 {



        	case Actor::ActBox_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadActBox(startData); 
			break;
        	case Actor::Generator_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadGenerator(startData); 
			break;
        	case Actor::Target_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadTarget(startData); 
			break;
        	case Actor::Room_KIND:
			object = NULL; 
			break;
        	case Actor::StatPlat_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadStatPlat(startData); 
			break;
        	case Actor::Enemy_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadEnemy(startData); 
			break;
        	case Actor::Platform_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadPlatform(startData); 
			break;
        	case Actor::Missile_KIND:
			object = NULL; 
			break;
        	case Actor::Explode_KIND:
			object = NULL; 
			break;
		case Actor::Spike_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadSpike(startData); 
			break;
        	case Actor::Matte_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMatte(startData); 
			break;
        	case Actor::Destroyer_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadDestroyer(startData); 
			break;
        	case Actor::Camera_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadCamera(startData); 
			break;
        	case Actor::Shadow_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadShadow(startData); 
			break;
        	case Actor::LevelObj_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadLevelObj(startData); 
			break;
        	case Actor::CamShot_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadCamShot(startData); 
			break;
        	case Actor::ActBoxOR_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadActBoxOR(startData); 
			break;
        	case Actor::Warp_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadWarp(startData); 
			break;
        	case Actor::Tool_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadTool(startData); 
			break;
        	case Actor::Director_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadDirector(startData); 
			break;
        	case Actor::Shield_KIND:
			object = NULL; 
			break;
        	case Actor::Player_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadPlayer(startData); 
			break;
		case Actor::Light_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadLight(startData); 
			break;
		case Actor::Disabled_KIND:
			object = NULL; 
			break;
		case Actor::Alias_KIND:
			object = NULL; 
			break;
		case Actor::Gold_KIND:
			object = NULL; 
			break;

        	case Actor::File_KIND:
			object = NULL; 
			break;
        	case Actor::Dir_KIND:
			object = NULL; 
			break;

        	case Actor::PlantedTankSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadPlantedTankSettings(startData); 
			break;
        	case Actor::JellyfishSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadJellyfishSettings(startData); 
			break;
        	case Actor::ReefSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadReefSettings(startData); 
			break;
        	case Actor::RuntimeDiagnostics_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadRuntimeDiagnostics(startData); 
			break;
        	case Actor::FieldTypes_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadFieldTypes(startData); 
			break;
        	case Actor::LevelRenderSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadLevelRenderSettings(startData); 
			break;
        	case Actor::SeaStarsSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadSeaStarsSettings(startData); 
			break;
        	case Actor::TideHarbourSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadTideHarbourSettings(startData); 
			break;
        	case Actor::CuckooVillageSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadCuckooVillageSettings(startData); 
			break;
        	case Actor::LevelSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadLevelSettings(startData); 
			break;
        	case Actor::DiscusSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadDiscusSettings(startData); 
			break;
        	case Actor::AnamorphicShardsSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadAnamorphicShardsSettings(startData); 
			break;
        	case Actor::GlobeSunRingSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadGlobeSunRingSettings(startData); 
			break;
        	case Actor::TrainLoopsSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadTrainLoopsSettings(startData); 
			break;
        	case Actor::HourTreeSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadHourTreeSettings(startData); 
			break;
        	case Actor::BambooPondSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadBambooPondSettings(startData); 
			break;
        	case Actor::TourbillonSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadTourbillonSettings(startData); 
			break;
        	case Actor::MetronomeForestSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMetronomeForestSettings(startData); 
			break;
        	case Actor::LavaLampSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadLavaLampSettings(startData); 
			break;
        	case Actor::LighthouseSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadLighthouseSettings(startData); 
			break;
        	case Actor::MoonLanternSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMoonLanternSettings(startData); 
			break;
        	case Actor::MirrorHazeSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMirrorHazeSettings(startData); 
			break;
        	case Actor::CorollaGaugeSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadCorollaGaugeSettings(startData); 
			break;
        	case Actor::DutchCuckooVillageSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadDutchCuckooVillageSettings(startData); 
			break;
        	case Actor::BalconySettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadBalconySettings(startData); 
			break;
        	case Actor::LanternBridgeSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadLanternBridgeSettings(startData); 
			break;
        	case Actor::MonasterySettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMonasterySettings(startData); 
			break;
        	case Actor::AdventSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadAdventSettings(startData); 
			break;
        	case Actor::IcelandVillageSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadIcelandVillageSettings(startData); 
			break;
        	case Actor::ClownfishSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadClownfishSettings(startData); 
			break;
        	case Actor::BlueShrimpSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadBlueShrimpSettings(startData); 
			break;
        	case Actor::BettaSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadBettaSettings(startData); 
			break;
        	case Actor::LionfishSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadLionfishSettings(startData); 
			break;
        	case Actor::ArowanaSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadArowanaSettings(startData); 
			break;
        	case Actor::TigerBarbsSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadTigerBarbsSettings(startData); 
			break;
        	case Actor::MinuteMachineSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMinuteMachineSettings(startData); 
			break;
        	case Actor::BaselineSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadBaselineSettings(startData); 
			break;
        	case Actor::MidnightPaintersSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMidnightPaintersSettings(startData); 
			break;
        	case Actor::MondriaanSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMondriaanSettings(startData); 
			break;
        	case Actor::ShackletonSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadShackletonSettings(startData); 
			break;
        	case Actor::WindOrchardSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadWindOrchardSettings(startData); 
			break;
        	case Actor::CrabSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadCrabSettings(startData); 
			break;
        	case Actor::BruegelSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadBruegelSettings(startData); 
			break;
        	case Actor::FaerySettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadFaerySettings(startData); 
			break;
        	case Actor::BeechSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadBeechSettings(startData); 
			break;
        	case Actor::WaldenDucksSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadWaldenDucksSettings(startData); 
			break;
        	case Actor::WaldenSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadWaldenSettings(startData); 
			break;
        	case Actor::MapleSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMapleSettings(startData); 
			break;
        	case Actor::CondoSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadCondoSettings(startData); 
			break;
        	case Actor::CrabTanksSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadCrabTanksSettings(startData); 
			break;
        	case Actor::MexicanVillageSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadMexicanVillageSettings(startData); 
			break;
        	case Actor::RagdollPileSettings_KIND:
			if(!(startData->objectData->oadFlags & (1<<OADFLAG_TEMPLATE_OBJECT))) 
				object = OadRagdollPileSettings(startData); 
			break;




        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
               
        
        
        
        
        
        
        
	
	
	
	
	
        




		default:

			DBSTREAM1( cerror << "object " << type << " doesn't exist" << std::endl; )
			assert(0);					// attempted to construct object not in list
			break;
	 };
	return(object);
}







/*============================================================================*/
/* note this routine will construct template objects (or even non-template objects) */

Actor*
ConstructTemplateObject(int32 type, const SObjectStartupData* startData)
{
	Actor* object = NULL;
	assert( ValidPtr( startData ) );
	startData->objectData->oadFlags |= 1<<OADFLAG_TEMPLATE_OBJECT;
	((SObjectStartupData *)startData)->roomNum = -1;

	switch(type)
	 {



        	case Actor::ActBox_KIND:
			object = OadActBox(startData); 
			break;
        	case Actor::Generator_KIND:
			object = OadGenerator(startData); 
			break;
        	case Actor::Target_KIND:
			object = OadTarget(startData); 
			break;
        	case Actor::Room_KIND:
			object = NULL; 
			break;
        	case Actor::StatPlat_KIND:
			object = OadStatPlat(startData); 
			break;
        	case Actor::Enemy_KIND:
			object = OadEnemy(startData); 
			break;
        	case Actor::Platform_KIND:
			object = OadPlatform(startData); 
			break;
        	case Actor::Missile_KIND:
			object = OadMissile(startData); 
			break;
        	case Actor::Explode_KIND:
			object = OadExplode(startData); 
			break;
		case Actor::Spike_KIND:
			object = OadSpike(startData); 
			break;
        	case Actor::Matte_KIND:
			object = OadMatte(startData); 
			break;
        	case Actor::Destroyer_KIND:
			object = OadDestroyer(startData); 
			break;
        	case Actor::Camera_KIND:
			object = OadCamera(startData); 
			break;
        	case Actor::Shadow_KIND:
			object = OadShadow(startData); 
			break;
        	case Actor::LevelObj_KIND:
			object = OadLevelObj(startData); 
			break;
        	case Actor::CamShot_KIND:
			object = OadCamShot(startData); 
			break;
        	case Actor::ActBoxOR_KIND:
			object = OadActBoxOR(startData); 
			break;
        	case Actor::Warp_KIND:
			object = OadWarp(startData); 
			break;
        	case Actor::Tool_KIND:
			object = OadTool(startData); 
			break;
        	case Actor::Director_KIND:
			object = OadDirector(startData); 
			break;
        	case Actor::Shield_KIND:
			object = OadShield(startData); 
			break;
        	case Actor::Player_KIND:
			object = OadPlayer(startData); 
			break;
		case Actor::Light_KIND:
			object = OadLight(startData); 
			break;
		case Actor::Disabled_KIND:
			object = NULL; 
			break;
		case Actor::Alias_KIND:
			object = NULL; 
			break;
		case Actor::Gold_KIND:
			object = OadGold(startData); 
			break;

        	case Actor::File_KIND:
			object = OadFile(startData); 
			break;
        	case Actor::Dir_KIND:
			object = OadDir(startData); 
			break;

        	case Actor::PlantedTankSettings_KIND:
			object = OadPlantedTankSettings(startData); 
			break;
        	case Actor::JellyfishSettings_KIND:
			object = OadJellyfishSettings(startData); 
			break;
        	case Actor::ReefSettings_KIND:
			object = OadReefSettings(startData); 
			break;
        	case Actor::RuntimeDiagnostics_KIND:
			object = OadRuntimeDiagnostics(startData); 
			break;
        	case Actor::FieldTypes_KIND:
			object = OadFieldTypes(startData); 
			break;
        	case Actor::LevelRenderSettings_KIND:
			object = OadLevelRenderSettings(startData); 
			break;
        	case Actor::SeaStarsSettings_KIND:
			object = OadSeaStarsSettings(startData); 
			break;
        	case Actor::TideHarbourSettings_KIND:
			object = OadTideHarbourSettings(startData); 
			break;
        	case Actor::CuckooVillageSettings_KIND:
			object = OadCuckooVillageSettings(startData); 
			break;
        	case Actor::LevelSettings_KIND:
			object = OadLevelSettings(startData); 
			break;
        	case Actor::DiscusSettings_KIND:
			object = OadDiscusSettings(startData); 
			break;
        	case Actor::AnamorphicShardsSettings_KIND:
			object = OadAnamorphicShardsSettings(startData); 
			break;
        	case Actor::GlobeSunRingSettings_KIND:
			object = OadGlobeSunRingSettings(startData); 
			break;
        	case Actor::TrainLoopsSettings_KIND:
			object = OadTrainLoopsSettings(startData); 
			break;
        	case Actor::HourTreeSettings_KIND:
			object = OadHourTreeSettings(startData); 
			break;
        	case Actor::BambooPondSettings_KIND:
			object = OadBambooPondSettings(startData); 
			break;
        	case Actor::TourbillonSettings_KIND:
			object = OadTourbillonSettings(startData); 
			break;
        	case Actor::MetronomeForestSettings_KIND:
			object = OadMetronomeForestSettings(startData); 
			break;
        	case Actor::LavaLampSettings_KIND:
			object = OadLavaLampSettings(startData); 
			break;
        	case Actor::LighthouseSettings_KIND:
			object = OadLighthouseSettings(startData); 
			break;
        	case Actor::MoonLanternSettings_KIND:
			object = OadMoonLanternSettings(startData); 
			break;
        	case Actor::MirrorHazeSettings_KIND:
			object = OadMirrorHazeSettings(startData); 
			break;
        	case Actor::CorollaGaugeSettings_KIND:
			object = OadCorollaGaugeSettings(startData); 
			break;
        	case Actor::DutchCuckooVillageSettings_KIND:
			object = OadDutchCuckooVillageSettings(startData); 
			break;
        	case Actor::BalconySettings_KIND:
			object = OadBalconySettings(startData); 
			break;
        	case Actor::LanternBridgeSettings_KIND:
			object = OadLanternBridgeSettings(startData); 
			break;
        	case Actor::MonasterySettings_KIND:
			object = OadMonasterySettings(startData); 
			break;
        	case Actor::AdventSettings_KIND:
			object = OadAdventSettings(startData); 
			break;
        	case Actor::IcelandVillageSettings_KIND:
			object = OadIcelandVillageSettings(startData); 
			break;
        	case Actor::ClownfishSettings_KIND:
			object = OadClownfishSettings(startData); 
			break;
        	case Actor::BlueShrimpSettings_KIND:
			object = OadBlueShrimpSettings(startData); 
			break;
        	case Actor::BettaSettings_KIND:
			object = OadBettaSettings(startData); 
			break;
        	case Actor::LionfishSettings_KIND:
			object = OadLionfishSettings(startData); 
			break;
        	case Actor::ArowanaSettings_KIND:
			object = OadArowanaSettings(startData); 
			break;
        	case Actor::TigerBarbsSettings_KIND:
			object = OadTigerBarbsSettings(startData); 
			break;
        	case Actor::MinuteMachineSettings_KIND:
			object = OadMinuteMachineSettings(startData); 
			break;
        	case Actor::BaselineSettings_KIND:
			object = OadBaselineSettings(startData); 
			break;
        	case Actor::MidnightPaintersSettings_KIND:
			object = OadMidnightPaintersSettings(startData); 
			break;
        	case Actor::MondriaanSettings_KIND:
			object = OadMondriaanSettings(startData); 
			break;
        	case Actor::ShackletonSettings_KIND:
			object = OadShackletonSettings(startData); 
			break;
        	case Actor::WindOrchardSettings_KIND:
			object = OadWindOrchardSettings(startData); 
			break;
        	case Actor::CrabSettings_KIND:
			object = OadCrabSettings(startData); 
			break;
        	case Actor::BruegelSettings_KIND:
			object = OadBruegelSettings(startData); 
			break;
        	case Actor::FaerySettings_KIND:
			object = OadFaerySettings(startData); 
			break;
        	case Actor::BeechSettings_KIND:
			object = OadBeechSettings(startData); 
			break;
        	case Actor::WaldenDucksSettings_KIND:
			object = OadWaldenDucksSettings(startData); 
			break;
        	case Actor::WaldenSettings_KIND:
			object = OadWaldenSettings(startData); 
			break;
        	case Actor::MapleSettings_KIND:
			object = OadMapleSettings(startData); 
			break;
        	case Actor::CondoSettings_KIND:
			object = OadCondoSettings(startData); 
			break;
        	case Actor::CrabTanksSettings_KIND:
			object = OadCrabTanksSettings(startData); 
			break;
        	case Actor::MexicanVillageSettings_KIND:
			object = OadMexicanVillageSettings(startData); 
			break;
        	case Actor::RagdollPileSettings_KIND:
			object = OadRagdollPileSettings(startData); 
			break;




        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
        
               
        
        
        
        
        
        
        
	
	
	
	
	
        




		default:
			DBSTREAM1( cerror << "object " << type << " doesn't exist"; )
			assert(0);					// attempted to construct object not in list
			break;
	 };
	return(object);
}

/*============================================================================*/

