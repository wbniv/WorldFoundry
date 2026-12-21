#include "runtime_property_form.hpp"
#include "about_card.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdlib>
namespace wfprops {
bool Form::begin(Registry& registry,uint32_t actor,uint32_t openingButtons){
    if(!edit.begin(registry,actor))return false;
    aboutFirst=aboutLast=0;
    sections.clear();titles.clear();section=row=0;rail=adjust=drawer=list=artwork=false;listIndex=0;previous=openingButtons;repeatDirection=0;key=0;
    auto* object=edit.object();
    for(size_t i=0;i<object->fields.size();++i){const auto& f=object->fields[i];
        if(f.kind==5){sections.emplace_back();titles.push_back(f.label);}
        else if(f.kind==6||f.kind==7||f.show==6)continue;   // groups, and hidden fields (show 6) the engine reads but no one edits
        else {if(sections.empty()){sections.emplace_back();titles.push_back("Properties");}sections.back().push_back(i);}
    }
    for(size_t i=sections.size();i>0;--i)if(sections[i-1].empty()){sections.erase(sections.begin()+i-1);titles.erase(titles.begin()+i-1);}
    return true;
}
const Field* Form::field() const {auto* o=edit.object();if(!o||section>=sections.size()||row>=sections[section].size())return nullptr;return &o->fields[sections[section][row]];}
std::string Form::value() const {const auto* f=field();if(!f)return {};auto i=edit.draft.find(f->id);return i==edit.draft.end()?"":i->second;}
long long floorDiv(long long a,long long b){long long q=a/b;if(a%b!=0&&((a<0)!=(b<0)))--q;return q;}
long long ceilDiv(long long a,long long b){long long q=a/b;if(a%b!=0&&((a<0)==(b<0)))++q;return q;}
long long stepRaw(long long v,long long def,long long minimum,long long maximum,
                  long long stepUp,long long stepDown,int direction){
    const long long up=stepUp?stepUp:1,down=stepDown?stepDown:up;
    assert(up>0&&down>0);   // oas2oad refuses a negative step
    const long long n=direction>0?def+(floorDiv(v-def,up)+1)*up:def+(ceilDiv(v-def,down)-1)*down;
    return std::max(minimum,std::min(maximum,n));
}
void Form::change(int direction){const auto* f=field();if(!f||f->readonly)return;
    if(f->kind==4){edit.set(f->id,direction>0?"1":"0");return;}
    if(f->kind==2||f->kind==0){long long n=std::strtoll(value().c_str(),nullptr,10);edit.set(f->id,std::to_string(stepRaw(n,f->defaultValue,f->minimum,f->maximum,f->stepUp,f->stepDown,direction)));}
    else if(f->kind==1){
        // FIXED32 steps are raw 16.16 units, like the field's min, max and default: step the raw value.
        const double scale=f->scale?f->scale:1;const long long raw=std::llround(std::strtod(value().c_str(),nullptr)*scale);
        edit.set(f->id,std::to_string(stepRaw(raw,f->defaultValue,f->minimum,f->maximum,f->stepUp,f->stepDown,direction)/scale));}
}
bool Form::back(){if(artwork){artwork=false;return false;}if(list){list=false;return false;}if(drawer){drawer=false;adjust=false;return false;}return true;}
void Form::input(uint32_t buttons){uint32_t edge=buttons&~previous;previous=buttons;repeatDirection=0;act(edge,false);}
void Form::input(uint32_t buttons,uint64_t nowMs){
    const uint32_t directions=(1u<<11)|(1u<<12)|(1u<<13)|(1u<<14);
    const uint32_t edge=buttons&~previous;previous=buttons;
    if(const uint32_t pressed=edge&directions){   // a press acts at once and restarts the timing
        repeatDirection=pressed&(~pressed+1);repeatSince=nowMs;repeatDue=nowMs+kRepeatDelayMs;act(edge,false);return;}
    if(!(buttons&repeatDirection))repeatDirection=0;   // released (or never pressed while the form saw it)
    // A real press (A, Back's bit, anything) wins the frame; the due repeat waits for the next one.
    // Acting on both would let the Left/Right value path return before A is seen.
    if(!repeatDirection||nowMs<repeatDue||edge){act(edge,false);return;}
    const uint64_t interval=nowMs-repeatSince>=kRepeatFastAfterMs?kRepeatFastMs:kRepeatSlowMs;
    // The next repeat is one interval after this one was due; after a slow frame, one interval
    // from now, so a late frame never queues a burst.
    repeatDue=repeatDue+interval>nowMs?repeatDue+interval:nowMs+interval;
    act(edge|repeatDirection,true);
}
void Form::act(uint32_t edge,bool repeat){if(!edit.open||sections.empty())return;
    if(artwork){if((edge&1)&&!repeat)artwork=false;return;}
    const uint32_t up=1u<<11,down=1u<<12,right=1u<<13,left=1u<<14;
    if(drawer){int x=key%3,y=key/3;if(edge&left)x=std::max(0,x-1);if(edge&right)x=std::min(2,x+1);if(edge&up)y=std::max(0,y-1);if(edge&down)y=std::min(4,y+1);key=y*3+x;
        if(edge&1){const auto* f=field();if(!f)return;std::string text=value();if(key<9||key==10||key==12||key==13){if(replaceText){text.clear();replaceText=false;}char c=key<9?'1'+key:key==10?'0':key==12?'-':'.';if(text.size()<f->maxLength)text+=c;edit.set(f->id,text);}else if(key==9){if(!text.empty())text.pop_back();replaceText=false;edit.set(f->id,text);}else if(key==11){replaceText=false;edit.set(f->id,"");}else drawer=false;}
        return;
    }
    if(list){const auto* f=field();
        if(!f||f->readonly||!keys(*f).aOpensList){list=false;return;}
        const size_t count=size_t(std::max(1,f->maximum-f->minimum+1));
        if(edge&up)listIndex=listIndex?listIndex-1:0;
        if(edge&down)listIndex=std::min(count-1,listIndex+1);
        if(edge&1){edit.set(f->id,std::to_string(f->minimum+int(listIndex)));list=false;}
        else if((edge&left)&&!repeat)list=false;
        return;
    }
    const auto* focused=field();
    if(!rail && focused && presentation(*focused)==Control::About){
        if((edge&down) && aboutFirst<aboutLast){++aboutFirst;return;}
        if((edge&up) && aboutFirst>0){--aboutFirst;return;}
    }
    const Keys rule=focused?keys(*focused):Keys{};
    if(!rail&&focused&&!focused->readonly&&(adjust||rule.leftRightChange)&&(edge&(left|right))){
        const bool first=std::strtol(value().c_str(),nullptr,10)<=focused->minimum;
        if(!adjust&&rule.leftOnFirstToRail&&(edge&left)&&first){if(!repeat)rail=true;return;}
        change(edge&right?1:-1);return;}
    // The first row may be a slider, where Left changes its value rather than
    // focusing the section rail. Up at the top provides an escape without
    // changing that value; open lists and editors have already handled Up.
    if((edge&up)&&!rail&&row==0&&sections.size()>1){if(!repeat){adjust=false;rail=true;}return;}
    if(edge&(up|down)){adjust=false;int delta=edge&down?1:-1;if(rail){aboutFirst=0;section=size_t(std::max(0,std::min(int(sections.size())-1,int(section)+delta)));row=0;}else if(section<sections.size()){int next=int(row)+delta;while(next>=0&&next<int(sections[section].size())){auto* o=edit.object();if(o&&o->fields[sections[section][next]].kind!=10)break;next+=delta;}row=size_t(std::max(0,std::min(int(sections[section].size())-1,next)));}}
    if(!repeat){if(edge&left)rail=true;if(edge&right)rail=false;}
    if(!(edge&1))return;if(rail){rail=false;return;}const auto* f=field();if(!f)return;
    if(presentation(*f)==Control::About){artwork=wfabout::active().present();return;}if(f->readonly)return;
    if(f->kind==9){if(action)action(f->key);return;}
    if(f->kind==10)return;
    if(f->kind==4)edit.set(f->id,value()=="1"?"0":"1");
    else if(keys(*f).aOpensList){list=true;listIndex=size_t(std::max(0,std::min(f->maximum-f->minimum,int(std::strtol(value().c_str(),nullptr,10))-f->minimum)));}
    else if(f->kind==2||f->show==2)return;
    else {drawer=true;replaceText=true;key=0;}
}
bool Form::command(const std::string& text){
    if(text.compare(0,2,"r:")!=0)return false;
    size_t first=text.find(':',2),second=first==std::string::npos?first:text.find(':',first+1);
    if(first==std::string::npos)return true;
    auto token=text.substr(2,first-2);if(token!=std::to_string(edit.session)||!edit.open)return true;
    std::string verb=text.substr(first+1,second==std::string::npos?std::string::npos:second-first-1);
    if(verb=="set"&&second!=std::string::npos){size_t third=text.find(':',second+1);if(third==std::string::npos)return true;std::string id=text.substr(second+1,third-second-1),decoded;if(id.empty()||id.find_first_not_of("0123456789")!=std::string::npos||id.size()>5||!decode(text.substr(third+1),decoded))return true;edit.set(uint32_t(std::strtoul(id.c_str(),nullptr,10)),decoded);}
    else if(verb=="action"&&second!=std::string::npos){auto* o=edit.object();std::string id=text.substr(second+1);if(o)for(const auto& f:o->fields)if(f.kind==9&&std::to_string(f.id)==id){if(action)action(f.key);break;}}
    else if(verb=="apply"){if(action)action("apply");}
    else if(verb=="cancel"){if(action)action("cancel");}
    return true;
}
}
