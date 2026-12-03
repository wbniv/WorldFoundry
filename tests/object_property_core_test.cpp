#include "fixture_registry.hpp"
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
}
}

int main(int argc,char** argv){
    assert(argc==3);steps::run(argv[2]);std::ifstream in(argv[1],std::ios::binary);
    std::vector<uint8_t> data((std::istreambuf_iterator<char>(in)),{});
    wfprops::Registry r;std::string error;assert(testfixture::load(r,data.data(),data.size(),error));
    auto* a=r.object(1);auto* b=r.object(2);assert(a&&b);
    wfprops::Edit edit;assert(edit.begin(r,1));assert(edit.set(1,"4294967295"));
    assert(*a->get(1)=="0");assert(edit.commit());assert(*a->get(1)=="4294967295"&&*b->get(1)=="0");
    assert(edit.begin(r,1));assert(edit.set(1,"4294967296"));assert(!edit.commit());assert(edit.open);
    assert(*a->get(1)=="4294967295");edit.cancel();
    assert(edit.begin(r,1));assert(edit.set(2,"1"));assert(r.set(1,3,"4",error));assert(!edit.commit());
    assert(*a->get(2)=="0");
    assert(edit.begin(r,2));r.remove(2);assert(!edit.commit());
    auto bad=data;bad.resize(15);assert(!testfixture::load(r,bad.data(),bad.size(),error));assert(r.object(1));
    assert(wfprops::decode("A%3AB%25",error)&&error=="A:B%");assert(!wfprops::decode("%xy",error));
    wfprops::Form form;assert(form.begin(r,1,1));
    // Two authored sheets (Phase 3). Headers carry id 0, so no row can alias a field.
    assert(form.sections.size()==2&&form.titles.size()==2);
    assert(form.titles[0]=="Plant growth"&&form.titles[1]=="Seahorses");
    auto ids=[&](size_t s){std::vector<uint32_t> out;for(size_t i:form.sections[s])out.push_back(a->fields[i].id);return out;};
    assert((ids(0)==std::vector<uint32_t>{1,2,3,4,5,6,7}));
    assert((ids(1)==std::vector<uint32_t>{8,9,100,101,102})); // Seahorses, Greeting, then the form actions
    {const auto& pairs=a->fields[form.sections[1][0]];assert(pairs.key=="Seahorses"&&pairs.kind==2&&pairs.choices=="None|1 pair|2 pairs|3 pairs|4 pairs|5 pairs|6 pairs"&&pairs.minimum==0&&pairs.maximum==6);}
    {const auto& greeting=a->fields[form.sections[1][1]];assert(greeting.key=="Greeting"&&greeting.kind==2&&greeting.show==8&&greeting.choices=="False|True");}
    for(const auto& f:a->fields)if(f.kind==5||f.kind==6||f.kind==7)assert(f.id==0);
    form.input(1);form.input(1);assert(!form.drawer);assert(form.value()=="4294967295");
    form.input(0);assert(!form.drawer);
    form.input(1);assert(form.drawer);form.input(0);form.input(1);
    assert(form.value()=="1");assert(!form.back());assert(!form.drawer);
    form.input(0);form.input(1u<<12);assert(form.field()->id==2);
    assert(!form.adjust);form.input(0);form.input(1u<<13);assert(form.value()=="1"&&!form.rail);
    form.input(1u<<13);assert(form.value()=="1");
    form.input(0);form.input(1u<<14);assert(form.value()=="0"&&!form.rail);
    form.input(0);form.input(1u<<14);assert(form.value()=="0"&&form.rail);
    form.input(0);form.input(1u<<13);assert(!form.rail);
    form.input(0);form.input(1u<<12);assert(form.field()->id==3);
    form.input(0);form.input(1u<<13);assert(form.value()=="5"&&!form.adjust);
    auto session=std::to_string(form.edit.session);
    form.command("r:"+session+":set:1:1234567890");assert(form.edit.draft[1]=="1234567890");
    form.command("r:0:set:1:2");assert(form.edit.draft[1]=="1234567890");
    assert(form.back());assert(form.edit.commit());assert(*a->get(1)=="1234567890");
}
