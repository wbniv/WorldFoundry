#include "oad_fixture.hpp"
#include "oad_field_location.h"
#include "runtime_oad_adapter.hpp"
#include "runtime_properties.hpp"
#include "runtime_property_form.hpp"
#include <cassert>
#include <cmath>
#include <cstring>
#include <fstream>
#include <iterator>

// Slider steps (docs/plans/2026-12-03-slider-up-down-steps.md): the rule's properties 1 to 7,
// floorDiv/ceilDiv below zero, and a stepped field read through the real wf_attr_oad_visit and
// runtime_oad_adapter from the Field types OAD with steps written into union bytes 201..208.
namespace steps {
constexpr size_t kHeader=80,kEntry=1491,kSteps=925;
struct Patch{const char* key;int32_t minimum,maximum,def,up,down;};
std::vector<uint8_t> read(const char* path){std::ifstream in(path,std::ios::binary);return {std::istreambuf_iterator<char>(in),{}};}
size_t entry(const std::vector<uint8_t>& oad,const char* key){
    for(size_t i=0;kHeader+(i+1)*kEntry<=oad.size();++i)if(!std::strcmp(reinterpret_cast<const char*>(oad.data()+kHeader+i*kEntry+1),key))return i;
    assert(false);return 0;
}
// A Field types object built from the OAD trimmed to its Numbers sheet, each patch written into
// the descriptor (min, max, def at entry bytes 65..76, steps at 925..932) as oas2oad would.
wfprops::Object build(std::vector<uint8_t> full,uint32_t actor,const std::vector<Patch>& patches){
    for(const auto& p:patches){uint8_t* e=full.data()+kHeader+entry(full,p.key)*kEntry;
        std::memcpy(e+65,&p.minimum,4);std::memcpy(e+69,&p.maximum,4);std::memcpy(e+73,&p.def,4);
        std::memcpy(e+kSteps,&p.up,4);std::memcpy(e+kSteps+4,&p.down,4);}
    const size_t sheet=entry(full,"Numbers"),first=entry(full,"int-number");
    WfOadFieldLocation location{};assert(wf_attr_oad_field_location(full.data(),full.size(),first,0,&location)==0&&location.common_pointer==-1);
    std::vector<uint8_t> trimmed(full.begin(),full.begin()+kHeader);trimmed.insert(trimmed.end(),full.begin()+kHeader+sheet*kEntry,full.end());
    std::vector<uint8_t> payload;std::string error;
    assert(wfprops::buildOadDefaults(trimmed.data(),trimmed.size(),location.offset,65536,payload,error));
    std::vector<uint8_t> common(1024);wfprops::Object object;
    assert(wfprops::buildOadObject(actor,"FieldTypes","Steps",trimmed.data(),trimmed.size(),uint32_t(sheet),location.offset,
                                   payload.data(),payload.size(),common.data(),common.size(),object,error,true));
    return object;
}
const wfprops::Field& field(const wfprops::Object& o,const char* key){for(const auto& f:o.fields)if(f.key==key)return f;assert(false);return o.fields[0];}
void focus(wfprops::Form& form,const char* key){
    for(size_t s=0;s<form.sections.size();++s)for(size_t r=0;r<form.sections[s].size();++r)
        if(form.edit.object()->fields[form.sections[s][r]].key==key){form.section=s;form.row=r;form.rail=false;return;}
    assert(false);
}
void repeat(wfprops::Registry& registry);
long long raw(const std::string& shown){return std::llround(std::strtod(shown.c_str(),nullptr)*65536);}
void run(const char* oadPath){
    using wfprops::floorDiv;using wfprops::ceilDiv;using wfprops::stepRaw;
    assert(floorDiv(-1,5)==-1&&floorDiv(-5,5)==-1&&floorDiv(-6,5)==-2&&floorDiv(6,5)==1&&floorDiv(0,5)==0);
    assert(ceilDiv(-1,5)==0&&ceilDiv(-5,5)==-1&&ceilDiv(-6,5)==-1&&ceilDiv(6,5)==2&&ceilDiv(0,5)==0);
    // 1: no steps (0 or 1) is exactly v +/- 1, clamped, whatever the default.
    for(long long def:{0LL,7LL,-3LL})for(long long v=-10;v<=10;++v)for(long long s:{0LL,1LL}){
        assert(stepRaw(v,def,-10,10,s,s,+1)==std::min(10LL,v+1));assert(stepRaw(v,def,-10,10,s,s,-1)==std::max(-10LL,v-1));}
    // 2: Right never lowers and Left never raises; at an end stop nothing changes.
    for(long long def=0;def<=12;++def)for(long long up=1;up<=5;++up)for(long long down=0;down<=5;++down)for(long long v=0;v<=12;++v){
        assert(stepRaw(v,def,0,12,up,down,+1)>=v&&stepRaw(v,def,0,12,up,down,-1)<=v);
        assert(stepRaw(v,def,0,12,up,down,+1)>v||v==12);assert(stepRaw(v,def,0,12,up,down,-1)<v||v==0);}
    // stepDown 0 follows stepUp (D2).
    assert(stepRaw(108,108,0,500,5,0,-1)==103);

    const auto oad=read(oadPath);
    auto unpatched=build(oad,40,{});
    // int-slider-stepped is compiled with stepUp=>5,stepDown=>2 (field_types.py); every other field has none.
    for(const auto& f:unpatched.fields)assert(f.key=="int-slider-stepped"?f.stepUp==5&&f.stepDown==2&&f.defaultValue==7:f.stepUp==1&&f.stepDown==1);
    auto object=build(oad,41,{{"int-slider",0,500,108,5,5},{"float-slider",0,65536,42598,8192,0},{"enum-slider",0,3,1,2,0}});
    // Read through wf_attr_oad_visit and the adapter: resolved steps and the default.
    {const auto& w=field(object,"int-slider");assert(w.stepUp==5&&w.stepDown==5&&w.defaultValue==108&&w.maximum==500);}
    {const auto& w=field(object,"float-slider");assert(w.stepUp==8192&&w.stepDown==8192&&w.defaultValue==42598);}
    {const auto& w=field(object,"enum-slider");assert(w.kind==2&&w.stepUp==2&&w.stepDown==2&&w.defaultValue==1);}
    {const auto& w=field(object,"int-number");assert(w.stepUp==1&&w.stepDown==1);}
    assert(wfprops::stepHint(field(object,"int-slider"))=="Left: \u22125   Right: +5");
    assert(wfprops::stepHint(field(object,"float-slider"))=="Left: \u22120.125   Right: +0.125");
    assert(wfprops::stepHint(field(unpatched,"int-slider")).empty()&&wfprops::stepHint(field(object,"int-number")).empty());
    {auto f=field(object,"int-slider");f.stepDown=2;assert(wfprops::stepHint(f)=="Left: \u22122   Right: +5");}

    wfprops::Registry registry;std::string error;
    assert(registry.add(std::move(unpatched),error)&&registry.add(std::move(object),error));
    wfprops::Form form;
    // 1 again, through the form: an unstepped slider moves by exactly 1.
    assert(form.begin(registry,40));focus(form,"int-slider");
    assert(form.value()=="65");form.change(+1);assert(form.value()=="66");form.change(-1);form.change(-1);assert(form.value()=="64");
    // The compiled stepped field: 7, 12, 17 on Right and 17, 15 on Left (verification step 5's sequence).
    focus(form,"int-slider-stepped");assert(form.value()=="7");
    form.change(+1);assert(form.value()=="12");form.change(+1);assert(form.value()=="17");form.change(-1);assert(form.value()=="15");
    assert(wfprops::stepHint(*form.field())=="Left: \u22122   Right: +5");
    form.edit.cancel();
    assert(form.begin(registry,41));focus(form,"int-slider");const uint32_t wheels=form.field()->id;
    // 3: the default is on both lattices; Right walks 108, 113, ... and the key path is the same.
    assert(form.value()=="108");form.input(0);form.input(1u<<13);assert(form.value()=="113");form.input(0);form.input(1u<<14);assert(form.value()=="108");
    // 4: max is an end stop: 498 then 500, then nothing; and back down 498, 493 ... 113, 108.
    form.edit.set(wheels,"493");form.change(+1);assert(form.value()=="498");form.change(+1);assert(form.value()=="500");form.change(+1);assert(form.value()=="500");
    form.change(-1);assert(form.value()=="498");form.change(-1);assert(form.value()=="493");
    {int presses=0;while(form.value()!="108"){form.change(-1);++presses;assert(presses<100);}assert(presses==77);}
    // ... and min: 108 down to 3 then 0; the first press up from 0 lands on 3.
    {int presses=0;while(form.value()!="0"){form.change(-1);++presses;assert(presses<100);}assert(presses==22);}
    form.change(-1);assert(form.value()=="0");form.change(+1);assert(form.value()=="3");
    // 5: off the lattice (a touch, a saved setting or an override set it): 111 goes up to 113, down to 108.
    form.edit.set(wheels,"111");form.change(+1);assert(form.value()=="113");
    form.edit.set(wheels,"111");form.change(-1);assert(form.value()=="108");
    // 6: FIXED32 steps are raw 16.16 units: 8192 is 0.125.
    focus(form,"float-slider");assert(raw(form.value())==42598);
    form.change(+1);assert(raw(form.value())==42598+8192);form.change(-1);assert(raw(form.value())==42598);
    form.change(-1);assert(raw(form.value())==42598-8192);
    for(int i=0;i<8;++i)form.change(+1);assert(raw(form.value())==65536);
    // 7: on a labelled slider (Growth: Paused|1x|2x|4x) the steps count labels.
    focus(form,"enum-slider");assert(form.value()=="1");form.change(+1);assert(form.value()=="3");form.change(+1);assert(form.value()=="3");
    form.change(-1);assert(form.value()=="1");form.change(-1);assert(form.value()=="0");form.change(+1);assert(form.value()=="1");
    form.edit.cancel();
    repeat(registry);
}
// Hold to repeat (docs/plans/2026-12-03-form-hold-to-repeat.md), with explicit times.
void repeat(wfprops::Registry& registry){
    const uint32_t up=1u<<11,down=1u<<12,right=1u<<13,left=1u<<14;
    wfprops::Form form;
    auto open=[&](const char* key,uint32_t opening=0){form.edit.cancel();assert(form.begin(registry,40,opening));focus(form,key);};
    auto hold=[&](uint32_t buttons,uint64_t from,uint64_t to,uint64_t frame){for(uint64_t t=from;t<=to;t+=frame)form.input(buttons,t);};
    // A tap acts once.
    open("int-slider");assert(form.value()=="65");form.input(right,0);form.input(0,50);form.input(0,600);assert(form.value()=="66");
    // Right held, inputs every 50 ms from 0 to 1000 inclusive: the press and repeats at 400, 500 ... 1000.
    open("int-slider");hold(right,0,1000,50);assert(form.value()=="73");
    // Released at 1000 ms: 7 acts.
    open("int-slider");hold(right,0,950,50);form.input(0,1000);assert(form.value()=="72");
    // Every 50 ms once held 2 s: 1 press + 17 repeats to 2000 + 10 more to 2500, with 10 ms frames.
    open("int-slider");form.edit.set(form.field()->id,"0");hold(right,0,2500,10);assert(form.value()=="28");
    // The stepped fixture: 7 + 8 acts of 5 in 1 s (hold-to-repeat verification step 3's sequence).
    open("int-slider-stepped");hold(right,0,1000,50);assert(form.value()=="47");
    // Holding Left at a slider's minimum never sets rail.
    open("int-slider");form.edit.set(form.field()->id,"1");hold(left,0,3000,16);assert(form.value()=="0"&&!form.rail&&!form.list);
    // ... nor on a choice row whose Left on the first value goes to the sections: only a press does.
    open("enum-radio");form.edit.set(form.field()->id,"1");hold(left,0,3000,16);assert(form.value()=="0"&&!form.rail);
    form.input(0,3100);form.input(left,3200);assert(form.rail);
    // Left held in the sections stays there.
    hold(left,3200,5000,16);assert(form.rail);
    // Holding Down stops at the last row of the section.
    open("int-number");{const size_t s=form.section;hold(down,0,6000,16);assert(form.section==s&&form.row==form.sections[s].size()-1&&!form.rail);}
    // A second direction restarts the timing: Left at 300 acts at once, then repeats from 700.
    open("int-slider");hold(right,0,250,50);assert(form.value()=="66");
    form.input(left,300);assert(form.value()=="65");form.input(left,650);assert(form.value()=="65");form.input(left,700);assert(form.value()=="64");
    // Pressing a second direction while the first is held makes it the repeating one.
    open("int-slider");hold(right,0,450,50);assert(form.value()=="67");form.input(right|left,500);assert(form.value()=="66");
    hold(right|left,550,850,50);assert(form.value()=="66");form.input(right|left,900);assert(form.value()=="65");
    // Buttons held when the form opened never repeat.
    open("int-slider",right);hold(right,0,3000,16);assert(form.value()=="65");
    // input(buttons) never repeats.
    open("int-slider");for(int i=0;i<100;++i)form.input(right);assert(form.value()=="66");
    // Frames 200 ms apart: one repeat per frame (0, 400, 600, 800, 1000), no burst.
    open("int-slider");hold(right,0,1000,200);assert(form.value()=="70");
    // After a 1.4 s stall, one repeat, and the next is one interval later.
    open("int-slider");form.input(right,0);form.input(right,1400);assert(form.value()=="67");
    form.input(right,1450);assert(form.value()=="67");form.input(right,1500);assert(form.value()=="68");
    // Up/Down repeat in an open list and stop at its end (Placement: 3 options, A opens the list).
    open("enum-long");form.input(1,0);assert(form.list);form.input(0,10);
    hold(down,100,4000,16);assert(form.list&&form.listIndex==2);form.input(0,4100);
    // A Left that was held before the list opened never closes it by repeating; a press does.
    form.input(left,4200);assert(!form.list);
    form.edit.set(form.field()->id,"1");form.input(left,5000);assert(form.value()=="0"&&!form.rail);
    // 5100 is also when Left's next repeat is due: the A press wins the frame.
    form.input(left|1,5100);assert(form.list);hold(left,5200,8000,16);assert(form.list&&!form.rail);
    form.input(0,8100);form.input(left,8200);assert(!form.list);
    form.edit.cancel();
}
}

int main(int argc,char** argv){
    assert(argc==3);steps::run(argv[2]);
    fixture::Actor plant(argv[1]);
    wfprops::Registry r;
    std::string error;
    for (auto actor : {1u,2u})
        assert(r.add(plant.make(actor,"PlantedTankSettings","Plant"),error));
    auto* a=r.object(1);
    auto* b=r.object(2);
    const auto seed=fixture::id(*a,"Seed"), water=fixture::id(*a,"Water type"), speed=fixture::id(*a,"Growth speed");
    wfprops::Field digits;
    digits.kind=3; digits.rule=1; digits.maxLength=10;
    assert(!wfprops::validate(digits,"4294967295") && wfprops::validate(digits,"4294967296"));
    wfprops::Edit edit;
    assert(edit.begin(r,1) && edit.set(seed,"2147483647"));
    assert(fixture::read(*a,"Seed")=="0" && edit.commit());
    assert(fixture::read(*a,"Seed")=="2147483647" && fixture::read(*b,"Seed")=="0");
    assert(edit.begin(r,1) && edit.set(seed,"2147483648") && !edit.commit() && edit.open);
    assert(fixture::read(*a,"Seed")=="2147483647"); edit.cancel();
    assert(edit.begin(r,1) && edit.set(water,"1") && r.set(1,speed,"4",error) && !edit.commit());
    assert(fixture::read(*a,"Water type")=="0");
    assert(edit.begin(r,2)); r.remove(2); assert(!edit.commit());
    wfprops::Object malformed;
    assert(!wfprops::buildOadObject(3,"Bad","Bad",plant.descriptor.data(),15,plant.first,plant.offset,
        plant.payload.data(),plant.payload.size(),plant.common.data(),plant.common.size(),malformed,error));
    assert(r.object(1)==a);
    assert(wfprops::decode("A%3AB%25",error)&&error=="A:B%");assert(!wfprops::decode("%xy",error));
    wfprops::Form form;assert(form.begin(r,1,1));
    assert(form.sections.size()>=3 && form.titles[0]=="Plant growth" && form.titles[1]=="Seahorses");
    assert(form.sections[0].size()==7 && form.sections[1].size()==2);
    assert(a->fields[form.sections[1][0]].id==fixture::id(*a,"Seahorses"));
    assert(a->fields[form.sections[1][1]].key=="Greeting");
    {const auto& pairs=a->fields[form.sections[1][0]];assert(pairs.key=="Seahorses"&&pairs.kind==2&&pairs.choices=="None|1 pair|2 pairs|3 pairs|4 pairs|5 pairs|6 pairs"&&pairs.minimum==0&&pairs.maximum==6);}
    {const auto& greeting=a->fields[form.sections[1][1]];assert(greeting.key=="Greeting"&&greeting.kind==2&&greeting.show==8&&greeting.choices=="False|True");}
    for(const auto& f:a->fields)if(f.kind==5||f.kind==6||f.kind==7)assert(f.id==0);
    // A section containing only sliders must still allow access to other
    // sections without changing the selected slider's value.
    {
        auto& first=a->fields[form.sections[0][0]];const auto saved=first;
        first.kind=2;first.show=2;first.minimum=0;first.maximum=4;first.choices="0|1|2|3|4";
        wfprops::Form sliders;assert(sliders.begin(r,1,0));assert(sliders.edit.set(first.id,"2"));
        sliders.input(1u<<13);assert(sliders.value()=="3"&&!sliders.rail);
        sliders.input(0);sliders.input(1u<<14);assert(sliders.value()=="2"&&!sliders.rail);
        sliders.input(0);sliders.input(1u<<12);assert(sliders.row==1&&!sliders.rail);
        sliders.input(0);sliders.input(1u<<11);assert(sliders.row==0&&!sliders.rail);
        sliders.input(0);sliders.input(1u<<11);assert(sliders.rail&&sliders.value()=="2");
        sliders.input(0);sliders.input(1u<<12);assert(sliders.section==1&&sliders.rail);
        sliders.input(0);sliders.input(1u<<13);assert(!sliders.rail&&sliders.section==1);
        sliders.input(0,100);sliders.input(1u<<12,200);assert(sliders.row==1);
        sliders.input(0,300);sliders.input(1u<<11,400);assert(sliders.row==0&&!sliders.rail);
        sliders.input(1u<<11,800);assert(!sliders.rail);
        sliders.input(0,900);sliders.input(1u<<11,1000);assert(sliders.rail);
        sliders.edit.cancel();first=saved;
    }
    form.input(1);form.input(1);assert(!form.drawer);assert(form.value()=="2147483647");
    form.input(0);assert(!form.drawer);
    form.input(1);assert(form.drawer);form.input(0);form.input(1);
    assert(form.value()=="1");assert(!form.back());assert(!form.drawer);
    form.input(0);form.input(1u<<12);assert(form.field()->id==water);
    assert(!form.adjust);form.input(0);form.input(1u<<13);assert(form.value()=="1"&&!form.rail);
    form.input(1u<<13);assert(form.value()=="1");
    form.input(0);form.input(1u<<14);assert(form.value()=="0"&&!form.rail);
    form.input(0);form.input(1u<<14);assert(form.value()=="0"&&form.rail);
    form.input(0);form.input(1u<<13);assert(!form.rail);
    form.input(0);form.input(1u<<12);assert(form.field()->id==speed);
    form.input(0);form.input(1u<<13);assert(form.value()=="5"&&!form.adjust);
    auto session=std::to_string(form.edit.session);
    form.command("r:"+session+":set:"+std::to_string(seed)+":1234567890");assert(form.edit.draft[seed]=="1234567890");
    form.command("r:0:set:"+std::to_string(seed)+":2");assert(form.edit.draft[seed]=="1234567890");
    assert(form.back());assert(form.edit.commit());assert(fixture::read(*a,"Seed")=="1234567890");
}
