// wfprops::LaunchOverrides (docs/plans/2026-10-21-planted-tank-screensaver.md, Phase 2c).
// Built and run by `task test-launch-overrides` in wf-linux-test:local.
#undef NDEBUG  // the checks below carry side effects
#include "oad_fixture.hpp"
#include <cassert>
#include <cstdio>
#include <thread>
int main(int argc, char** argv){
    assert(argc==2);
    fixture::Actor plant(argv[1]);
    wfprops::Registry r;
    std::string error;
    auto load = [&] {
        r.clear();
        for (auto actor : {1u,2u})
            assert(r.add(plant.make(actor,"PlantedTankSettings","Plant"),error));
        // Different schema with the same key.
        wfprops::Object other;
        other.actor=3; other.schema="OtherSettings";
        wfprops::Field seed;
        seed.id=1; seed.key="Seed"; seed.maximum=2147483647; seed.width=4;
        other.fields.push_back(seed); other.values[seed.id]="0";
        assert(r.add(std::move(other),error));
    };
    load();
    auto value = [&](uint32_t actor, const char* key){return fixture::read(*r.object(actor),key);};
    wfprops::LaunchOverrides o;assert(o.applications()==0);
    // Empty table: nothing changes, nothing reported, still one application.
    assert(o.apply(r).empty());assert(o.applications()==1);
    assert(value(1,"Seed")=="0"&&r.object(1)->revision==0&&r.object(3)->revision==0);
    // Matching objects (both instances of the schema) take the value; the other schema does not.
    o.set("PlantedTankSettings","Seed","123");o.set("PlantedTankSettings","Growth speed","5");
    assert(o.apply(r).empty());assert(o.applications()==2);
    for(uint32_t a:{1u,2u}){assert(value(a,"Seed")=="123"&&value(a,"Growth speed")=="5"&&r.object(a)->revision==2);}
    assert(value(3,"Seed")=="0"&&r.object(3)->revision==0);
    // Re-applying identical values does not bump the revision.
    assert(o.apply(r).empty());assert(r.object(1)->revision==2);
    // A value that fails validation is reported and leaves the old value.
    o.set("PlantedTankSettings","Growth speed","9");
    auto rejected=o.apply(r);assert(rejected.size()==1);
    std::printf("rejected: %s\n",rejected[0].c_str());
    assert(rejected[0]==std::string("PlantedTankSettings.Growth speed=9: ")+wfprops::validationMessage(3));
    assert(value(1,"Growth speed")=="5"&&value(2,"Growth speed")=="5");
    o.set("PlantedTankSettings","Seed","2147483648");rejected=o.apply(r);assert(rejected.size()==2&&value(1,"Seed")=="123");
    o.set("PlantedTankSettings","Seed","123");o.set("PlantedTankSettings","Growth speed","5");
    // Read-only fields accept an override; ordinary edits stay refused.
    o.set("PlantedTankSettings","Initial age","150");assert(o.apply(r).empty());
    assert(value(1,"Initial age")=="150"&&value(2,"Initial age")=="150");assert(!r.set(1,fixture::id(*r.object(1),"Initial age"),"10",error)&&value(1,"Initial age")=="150");
    // A schema the level lacks is skipped silently; an unknown key on a present schema is reported.
    o.set("NoSuchSchema","Seed","1");assert(o.apply(r).empty());
    o.set("PlantedTankSettings","Bogus","1");rejected=o.apply(r);
    assert(rejected.size()==1&&rejected[0]=="PlantedTankSettings.Bogus=1: no such field");
    o.erase("PlantedTankSettings","Bogus");assert(o.apply(r).empty());
    // A fresh registry (the next level) starts from cooked values; apply restores the overrides.
    load();assert(value(1,"Seed")=="0"&&value(1,"Initial age")=="0");
    uint64_t before=o.applications();assert(o.apply(r).empty());assert(o.applications()==before+1);
    for(uint32_t a:{1u,2u}){assert(value(a,"Seed")=="123"&&value(a,"Growth speed")=="5"&&value(a,"Initial age")=="150");}
    // erase removes one override; clear removes all.
    o.erase("PlantedTankSettings","Seed");load();o.apply(r);assert(value(1,"Seed")=="0"&&value(1,"Growth speed")=="5");
    o.clear();load();assert(o.apply(r).empty());assert(value(1,"Growth speed")=="3"&&value(1,"Initial age")=="0"&&r.object(1)->revision==0);
    // The process-wide table is one instance.
    assert(&wfprops::launchOverrides()==&wfprops::launchOverrides());
    // Thread-safety smoke test: two host threads write while the game thread applies.
    {
        wfprops::LaunchOverrides t;uint64_t start=t.applications();
        auto writer=[&t](const char* key,int span){for(int i=0;i<20000;++i){t.set("PlantedTankSettings",key,std::to_string(i%span));if(i%97==0)t.erase("PlantedTankSettings","Bogus");}};
        std::thread a(writer,"Seed",1000),b(writer,"Growth speed",7);
        for(int i=0;i<2000;++i){assert(t.apply(r).empty());}
        a.join();b.join();assert(t.applications()==start+2000);
        t.set("PlantedTankSettings","Seed","42");load();assert(t.apply(r).empty()&&value(2,"Seed")=="42");
    }
    std::printf("launch_overrides_test: PASS\n");
    return 0;
}
