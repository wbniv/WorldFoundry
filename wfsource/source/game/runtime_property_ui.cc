#include "runtime_property_ui.h"
#include "runtime_property_controls.h"
#include <algorithm>
#include <cstdlib>
#include <cmath>
#include <hal/remote_back_arrow.h>
#include "../../../engine/about_card.h"
#include "../../../engine/about_layout.hpp"
namespace propertyui {
namespace { const bool registeredInput=[](){inputHandler()=&input;return true;}(); }
namespace { bool desktopDragging=false; }
bool desktopPointer(int phase,float px,float py,int width,int height){
 auto& host=wfprops::host();host.checkOwner();
 if(!host.modal||width<=0||height<=0){desktopDragging=false;return false;}
 if(phase==3){desktopDragging=false;return true;}
 float x=px*1920.f/width,y=py*1080.f/height;
 auto& f=host.form;
 if(f.artwork){if(phase==0)f.back();return true;}
 if(phase==4||phase==5){if(!host.picker&&!f.drawer){uint32_t key=phase==4?(1u<<11):(1u<<12);input(f,0);input(f,key);input(f,0);}return true;}
 auto slider=[&](){const auto* field=f.field();if(!field||field->readonly||field->show!=2||field->kind>2)return;
  double fraction=std::max(0.f,std::min(1.f,(x-630.f)/1000.f));
  double scale=field->kind==1&&field->scale?field->scale:1.;
  double v=(field->minimum+(field->maximum-field->minimum)*fraction)/scale;
  f.edit.set(field->id,field->kind==1?std::to_string(v):std::to_string(int(std::lround(v))));};
 if(phase==1){if(desktopDragging)slider();return true;}
 if(phase==2){if(desktopDragging)slider();desktopDragging=false;return true;}
 if(phase!=0)return true;
 if(y>=810&&y<=900&&x>=1200&&x<=1710){host.back();return true;}
 if(host.picker){
  if(host.pick==wfprops::PickMode::Scene){if(host.pickHover(x,y))host.pickOk();return true;}
  if(host.pick==wfprops::PickMode::Group){if(x>=630&&x<1290&&y>=386){size_t row=size_t((y-386)/72);if(row<host.group.size()){host.groupSelected=row;host.pickOk();}}return true;}
  if(x>=225&&x<1680&&y>=240){size_t first=host.selected>5?host.selected-5:0;size_t row=first+size_t((y-240)/85);if(row<=host.owners.size()){host.selected=row;host.pickOk();}}return true;
 }
 if(f.drawer){const auto* field=f.field();if(!colour(field))return true;auto& ui=controls(f);int focus=-1;
  if(ui.page==0){for(int k=0;k<16;++k){float sx=645+(k%4)*130,sy=290+(k/4)*100;if(x>=sx&&x<sx+80&&y>=sy&&y<sy+80)focus=k;}
   int n=int(recentColours().size());for(int k=0;k<n;++k){float sx=760+k*65;if(x>=sx&&x<sx+44&&y>=690&&y<734)focus=16+k;}
   if(y>=760&&y<818){if(x>=630&&x<910)focus=16+n;else if(x>=940&&x<1220)focus=17+n;else if(x>=1250&&x<1530)focus=18+n;}
  }else if(ui.page==1){if(x>=640&&x<1024&&y>=290&&y<674){ui.hue=(x-640)*360/384;ui.saturation=1-(y-290)/384;ui.preview=hsv(ui.hue,ui.saturation,ui.value);return true;}
   if(x>=645&&x<=1026&&y>=700&&y<770){ui.value=std::max(0.f,std::min(1.f,(x-645)/381));ui.preview=hsv(ui.hue,ui.saturation,ui.value);return true;}
   if(x>=1100&&x<1610){if(y>=565&&y<625)focus=2;else if(y>=640&&y<700)focus=3;else if(y>=715&&y<775)focus=4;}
  }else if(x>=630&&x<1160){if(y>=300&&y<680)focus=int((y-300)/95);else if(y>=700&&y<765)focus=4;}
  if(focus>=0){ui.focus=focus;input(f,0);input(f,1);input(f,0);}return true;}
 if(f.list){const auto* field=f.field();if(!field)return true;
  for(const auto& r:drawnRows())if(r.option>=0&&(r.control=="list-option"||r.control=="list-option-numbered")){if(x>=r.x0&&x<r.x1&&y>=r.y0&&y<r.y1){f.edit.set(field->id,std::to_string(field->minimum+r.option));f.list=false;break;}}return true;}
 if(x>=225&&x<555&&y>=240){size_t start=f.section>5?f.section-5:0;int index=int((y-240)/85);if(index>=0&&index<6&&std::fmod(y-240,85.f)<68&&start+index<f.sections.size()){f.aboutFirst=0;f.section=start+index;f.row=0;f.rail=false;}return true;}
 if(f.section>=f.sections.size())return true;
 for(const auto& r:drawnRows())if(x>=r.x0&&x<r.x1&&y>=r.y0&&y<r.y1&&r.control!="spacer"){
  auto* obj=f.edit.object();if(!obj)return true;const auto& rows=f.sections[f.section];for(size_t i=0;i<rows.size();++i)if(obj->fields[rows[i]].id==r.field){f.row=i;f.rail=false;break;}
  const auto* field=f.field();if(!field)return true;if(wfprops::presentation(*field)==wfprops::Control::About){f.artwork=wfabout::active().present();return true;}if(field->readonly)return true;
  if(field->show==2&&field->kind<=2){desktopDragging=true;slider();return true;}
  auto type=wfprops::presentation(*field);
  if(field->kind==4){f.edit.set(field->id,f.value()=="1"?"0":"1");return true;}
  if(type==wfprops::Control::Chips){std::vector<std::string> labels;size_t start=0;while(start<=field->choices.size()){auto end=field->choices.find('|',start);labels.push_back(field->choices.substr(start,end==std::string::npos?end:end-start));if(end==std::string::npos)break;start=end+1;}size_t longest=0;for(const auto& s:labels)longest=std::max(longest,s.size());int cols=std::max(1,std::min(int(labels.size()),int(1040/std::max(140.f,float(longest)*16+44))));int selected=std::atoi(f.value().c_str())-field->minimum;int firstRow=std::max(0,selected/cols-2);int col=int((x-620)/(1040.f/cols));int row=int((y-(r.y0+45))/48);int index=(firstRow+row)*cols+col;if(x>=620&&col>=0&&col<cols&&row>=0&&index<int(labels.size()))f.edit.set(field->id,std::to_string(field->minimum+index));return true;}
  if(type==wfprops::Control::Segments){std::vector<std::string> labels;size_t start=0;while(start<=field->choices.size()){auto end=field->choices.find('|',start);labels.push_back(field->choices.substr(start,end==std::string::npos?end:end-start));if(end==std::string::npos)break;start=end+1;}float right=1660;for(size_t k=labels.size();k-->0;){float w=textWidth(2.5f,labels[k])+44;float left=right-w;if(x>=left&&x<right){f.edit.set(field->id,std::to_string(field->minimum+int(k)));break;}right=left-10;}return true;}
  if(field->kind==9){if(f.action)f.action(field->key);return true;}
  if(wfprops::choiceList(type)){f.list=true;f.listIndex=size_t(std::max(0,std::atoi(f.value().c_str())-field->minimum));return true;}
  if(type==wfprops::Control::Number||type==wfprops::Control::NumberWithBounds||type==wfprops::Control::Colour||type==wfprops::Control::Text||type==wfprops::Control::Digits||type==wfprops::Control::Multiline||type==wfprops::Control::Path){input(f,0);input(f,1);input(f,0);return true;}
  return true;
 }
 return true;
}
// Title SemiBold 46 for the old x4 headings, Regular 36 for rows (x3, x3.4) and
// Regular 28 for hints, help, slider and section labels (x2 to x2.7).
wfui::Variant variantFor(float scale){return scale>=3.5f?wfui::Title:scale>=2.9f?wfui::Body:wfui::Small;}
float textWidth(float scale,const std::string& text){return wfui::Width(variantFor(scale),text);}
void drawText(std::vector<bitmaptext::Quad>* glyphs,float sx,float sy,float x,float y,float scale,const std::string& text,uint32_t color,wfui::Variant variant){
 if(!glyphs)return;
 // Positions follow the canvas's own (possibly non-uniform) scale; glyphs keep their shape at the smaller one.
 wfui::Transform t;t.s=std::min(sx,sy);t.ox=x*sx;t.oy=(y+3.5f*scale)*sy;
 wfui::Text(*glyphs,0,0,variant==wfui::VariantCount?variantFor(scale):variant,color,text,wfui::Middle,wfui::Left,t);
}
void build(wfprops::Form& editor,bool phone,int w,int h,std::vector<PhonepadRect>& out,std::vector<bitmaptext::Quad>* glyphs,FormLayers* layers){
 float sx=w/1920.f,sy=h/1080.f;drawnRows().clear();
 // `back` paints a background, `rect` a mark on it (a slider's knob, a tick). Without layers they are the same.
 std::vector<PhonepadRect>* marks=layers?&layers->marks:&out;std::vector<PhonepadRect>* backs=layers?&layers->backgrounds:&out;
 if(layers)glyphs=&layers->words;
 auto front=[&](bool on){if(!layers)return;marks=on?&layers->front:&layers->marks;backs=on?&layers->front:&layers->backgrounds;glyphs=on?&layers->frontWords:&layers->words;};
 auto rect=[&](float x,float y,float width,float height,uint32_t color){marks->push_back({x*sx,y*sy,(x+width)*sx,(y+height)*sy,color});};
 auto back=[&](float x,float y,float width,float height,uint32_t color){backs->push_back({x*sx,y*sy,(x+width)*sx,(y+height)*sy,color});};
 auto text=[&](float x,float y,float scale,const std::string& str,uint32_t color=0xf1f2e4ffu){drawText(glyphs,sx,sy,x,y,scale,str,color);};
 if(editor.artwork&&wfabout::active().present()){
  out.push_back({0,0,float(w),float(h),0x061014ffu});
  return;
 }
 back(0,0,1920,1080,0x061014ffu);back(180,110,1560,820,0x142d25ffu);
 syncText(editor,phone);auto& f=editor;auto* object=f.edit.object();if(!object)return;text(225,150,4,object->title);
 struct ArrowPainter {decltype(rect)& draw;void Rect(float x0,float y0,float x1,float y1,uint32_t c){draw(x0,y0,x1-x0,y1-y0,c);}} painter{rect};
 auto item=[&](bool focused,float x,float y,float width,float height,const std::string& label,bool ghost=false){back(x,y,width,height,focused?0x497b51ffu:ghost?0x1c302affu:0x233e31ffu);// One-line rows centre their label (mockup 2); taller rows (slider, options) keep it at the top.
  const float middle=height<=80?y+height*.5f:y+28.5f;
  if(ghost){const uint32_t c=0x9eb1a7ffu;rect(x+14,middle-3,20,15,c);rect(x+17,middle-12,3,10,c);rect(x+28,middle-12,3,10,c);rect(x+20,middle-15,8,3,c);}
  text(x+(ghost?46:18),middle-3.5f*3,3,label.substr(0,size_t((width-(ghost?28:0))/19)),ghost?0x9eb1a7ffu:0xf1f2e4ffu);};
 if(phone){text(225,350,4,"Edit properties on your connected phone");}
 else {
  size_t sectionStart=f.section>5?f.section-5:0;
  for(size_t i=sectionStart;i<f.titles.size()&&i<sectionStart+6;++i){const float y=240+(i-sectionStart)*85;front(f.rail&&i==f.section);item(f.rail&&i==f.section,225,y,330,68,f.titles[i]);front(false);
   // The page whose rows are on the right keeps a mark while the focus is on a row: a lighter card with a bar at its left edge (Will, 2026-12-16).
   if(!f.rail&&i==f.section&&f.titles.size()>1){back(225,y,330,68,0x35563fffu);rect(225,y,8,68,0xefce83ffu);}
  }
  if(f.section<f.sections.size()){
   const auto& rows=f.sections[f.section];
   auto options=[](const wfprops::Field& field){std::vector<std::string> labels;size_t start=0;while(start<=field.choices.size()){auto end=field.choices.find('|',start);labels.push_back(field.choices.substr(start,end==std::string::npos?end:end-start));if(end==std::string::npos)break;start=end+1;}return labels;};
   auto columns=[&](const wfprops::Field& field){size_t longest=0;auto labels=options(field);for(const auto& label:labels)longest=std::max(longest,label.size());return std::max(1,std::min(int(labels.size()),int(1040/std::max(140.f,float(longest)*16+44))));};
   auto category=[&](size_t i){std::string group;for(size_t k=0;k<rows[i];++k){const auto& marker=object->fields[k];if(marker.kind==6)group=marker.label;else if(marker.kind==5||marker.kind==7)group.clear();}return group;};
   auto groupHeight=[&](size_t i){return !category(i).empty()&&(i==0||category(i)!=category(i-1))?30.f:0.f;};
   auto choiceText=[&](const wfprops::Field& field,const std::string& raw){auto labels=options(field);int index=std::atoi(raw.c_str())-field.minimum;return index>=0&&size_t(index)<labels.size()?labels[size_t(index)]:std::string();};
   // A choice box is 560 wide; its value wraps onto a second line when it is wider.
   const float boxX=1100,boxW=560;
   auto boxLines=[&](const wfprops::Field& field){auto v=f.edit.draft.find(field.id);return wrapTwo(choiceText(field,v==f.edit.draft.end()?"":v->second),boxW-90,[&](const std::string& t){return textWidth(3,t);});};
   auto height=[&](size_t i){const auto& field=object->fields[rows[i]];const auto control=wfprops::presentation(field);float base=85.f;
    if(control==wfprops::Control::About)base=515.f;
    else if(control==wfprops::Control::Slider||control==wfprops::Control::SteppedSlider)base=128.f;
    else if(control==wfprops::Control::Chips)base=62.f+48.f*std::min(3,int((options(field).size()+columns(field)-1)/columns(field)));
    else if(wfprops::choiceList(control)&&boxLines(field).size()>1)base=118.f;
    return base+groupHeight(i);};
   size_t first=std::min(f.row,rows.empty()?size_t(0):rows.size()-1);float used=rows.empty()?0:height(first);while(first>0&&used+height(first-1)<=515){used+=height(--first);}
   float y=240;
   for(size_t i=first;i<rows.size();++i){const auto& field=object->fields[rows[i]];float rowHeight=height(i);if(y+rowHeight>765)break;if(field.kind==10){drawnRows().push_back({field.id,"spacer",600,y,1680,y+rowHeight-12,0});y+=rowHeight;continue;}
    float heading=groupHeight(i);if(heading>0){text(605,y+2,2.5f,category(i),0xcbd4baffu);y+=heading;rowHeight-=heading;}
    auto v=f.edit.draft.find(field.id);std::string value=v==f.edit.draft.end()?"":v->second;const std::string raw=value;
    const auto control=wfprops::presentation(field);const bool focusedRow=!f.rail&&i==f.row;front(focusedRow);
    if(field.kind==2)value=choiceText(field,raw);
    if(field.kind==4)value=value=="1"?"On":"Off";
    std::replace(value.begin(),value.end(),'\n',' ');std::replace(value.begin(),value.end(),'\r',' ');
    if(colour(&field))value=hex(rgb(value));
    bool radio=control==wfprops::Control::Chips;
    // New controls draw their value themselves; the row carries the label only.
    const bool own=wfprops::choiceList(control)||control==wfprops::Control::Segments||control==wfprops::Control::Switch||control==wfprops::Control::Path||control==wfprops::Control::About;
    // Glyphs draw after every rectangle, so the open list cannot cover row text: while it is
    // open, rows show only their label, short enough to end left of the list.
    const bool underList=f.list;
    std::string rowText=field.kind==9||radio||own?field.label:field.label+": "+value;
    if(underList)rowText=rowText.substr(0,20);
    // The About card is information, not a locked setting: no padlock (Will, 2026-12-12: "a padlock???").
    const bool isCard=control==wfprops::Control::About;
    if(isCard){
     back(600,y,1080,rowHeight-12,0x233e31ffu);
     if(focusedRow)rect(600,y,6,rowHeight-12,0xffdf96ffu);
    }else item(focusedRow,600,y,1080,rowHeight-12,rowText,field.readonly);
    DrawnRow drawn{field.id,wfprops::controlName(control),600,y,1680,y+rowHeight-12,1};
    const uint32_t ink=field.readonly&&!isCard?0x9eb1a7ffu:0xf1f2e4ffu,boxFill=0x102621ffu,edge=0x5d7d66ffu;
    auto frame=[&](float x,float yy,float width,float h){back(x,yy,width,h,edge);back(x+2,yy+2,width-4,h-4,boxFill);};
    if(underList){}
    else if(control==wfprops::Control::About){
     const auto& card=wfabout::active();
     if(card.present()){
      const auto* copy=wfabout::lookup(card.name);
      const int cols=128,rowsN=72;
      const float cell=2.4f,ox=1344,oy=y+24;
      rect(ox-3,oy-3,cols*cell+6,rowsN*cell+6,edge);
      for(const auto& run:wfabout::runs(card,cols,rowsN))
       rect(ox+run.col*cell,oy+run.row*cell,run.length*cell,cell,(run.rgb<<8)|255u);
      text(ox,oy+194,2.5f,"Version "+card.version,ink);
      text(ox,oy+240,2.5f,"OK   View artwork",ink);
      if(copy){
       using Style=wfabout::Style;
       auto font=[](Style style){return style==Style::Title?wfui::Title:wfui::Small;};
       const auto layout=wfabout::layout(*copy,692,[&](Style style,const std::string& word){
        return wfui::Width(font(style),word);
       });
       constexpr int visibleLines=13;
       f.aboutLast=std::max(0,layout.rows-visibleLines);
       f.aboutFirst=std::min(f.aboutFirst,f.aboutLast);
       for(const auto& span:layout.spans){
        int line=span.row-f.aboutFirst;
        if(line<0||line>=visibleLines)continue;
        drawText(glyphs,sx,sy,624+span.x,y+32+line*36,2.5f,span.text,
                 span.style==Style::Heading?0xffdf96ffu:ink,font(span.style));
       }
       if(f.aboutLast){
        text(ox,oy+304,2.5f,"Up / Down to scroll",ink);
        const float track=442.f,thumb=track*visibleLines/layout.rows;
        rect(1320,y+30,4,track,0x19382dffu);
        rect(1320,y+30+(track-thumb)*f.aboutFirst/f.aboutLast,4,thumb,0xffdf96ffu);
       }
      }else text(624,y+30,3,card.name,ink);
     }else text(624,y+30,3,"This level carries no About card",ink);
    }
    else if(wfprops::choiceList(control)){
     auto lines=boxLines(field);const float top=y+10,h=rowHeight-32;frame(boxX,top,boxW,h);float tx=boxX+16;
     if(control==wfprops::Control::NumberedChoiceList){const std::string id=std::to_string(std::atoi(raw.c_str()));const float iw=textWidth(2.5f,id)+18;
      rect(tx,top+h*.5f-17,iw,34,0xe4efd9ffu);text(tx+9,top+h*.5f-3.5f*2.5f,2.5f,id,0x132b26ffu);tx+=iw+12;}
     for(size_t k=0;k<lines.size();++k)text(tx,top+h*.5f-3.5f*3+(float(k)-(lines.size()-1)*.5f)*38,3,lines[k],ink);
     // The down-arrow: a small triangle of rectangles.
     for(int k=0;k<7;++k)rect(boxX+boxW-40+k*1.5f,top+h*.5f-5+k*1.5f,20-k*3.f,1.6f,0xe4efd9ffu);
     drawn.lines=int(lines.size());
    }else if(control==wfprops::Control::Segments){
     auto labels=options(field);int selected=std::atoi(raw.c_str())-field.minimum;float x=1660;
     for(size_t k=labels.size();k-->0;){const float w=textWidth(2.5f,labels[k])+44;x-=w;(int(k)==selected?marks:backs)->push_back({x*sx,(y+14)*sy,(x+w)*sx,(y+rowHeight-26)*sy,int(k)==selected?0xe4efd9ffu:0x19382dffu});
      text(x+22,y+14+(rowHeight-40)*.5f-3.5f*2.5f,2.5f,labels[k],int(k)==selected?0x132b26ffu:ink);x-=10;}
    }else if(control==wfprops::Control::Switch){
     const bool on=raw=="1";const float tx=1520,ty=y+(rowHeight-12)*.5f-17;
     rect(tx,ty,76,34,on?0x68aa72ffu:0x5d6b63ffu);rect(on?tx+46:tx+4,ty+4,26,26,0xf4f6eeffu);text(tx+92,ty+17-3.5f*3,3,on?"On":"Off",ink);
    }else if(control==wfprops::Control::Path){
     const float top=y+10,h=rowHeight-32,bx=1040,bw=620;frame(bx,top,bw,h);
     // A file mark: a page with a folded corner.
     rect(bx+16,top+h*.5f-14,18,28,0xcbd4baffu);rect(bx+28,top+h*.5f-14,6,7,boxFill);
     const auto slash=value.rfind('/');const std::string folder=slash==std::string::npos?"":value.substr(0,slash+1),name=value.substr(folder.size());
     text(bx+48,top+h*.5f-3.5f*3,3,folder,0x9eb1a7ffu);text(bx+48+textWidth(3,folder),top+h*.5f-3.5f*3,3,name,ink);
    }else if(control==wfprops::Control::NumberWithBounds){
     const std::string bounds=std::to_string(field.minimum)+" \xe2\x80\x93 "+std::to_string(field.maximum);text(1660-textWidth(2.5f,bounds),y+(rowHeight-12)*.5f-3.5f*2.5f,2.5f,bounds,0xcbd4baffu);
    }
    drawnRows().push_back(drawn);
    if(colour(&field)&&!underList)rect(1570,y+16,70,40,(rgb(v==f.edit.draft.end()?"0":v->second)<<8)|255u);
    if(radio&&!underList){auto labels=options(field);int cols=columns(field);int selected=std::atoi(v==f.edit.draft.end()?"0":v->second.c_str())-field.minimum;int firstOptionRow=std::max(0,selected/cols-2);float cell=1040.f/cols;
     for(size_t k=size_t(firstOptionRow*cols);k<labels.size()&&k<size_t((firstOptionRow+3)*cols);++k){float x=620+(k%cols)*cell,oy=y+62+(int(k)/cols-firstOptionRow)*48;if(int(k)==selected)rect(x,oy-17,cell-12,36,0xe4efd9ffu);else back(x,oy-17,cell-12,36,0x19382dffu);text(x+12,oy-11,2.5f,labels[k].substr(0,size_t((cell-35)/16)),int(k)==selected?0x132b26ffu:0xe4efd9ffu);}
    }
    if(field.show==2&&field.kind<=2&&!underList){double scale=field.kind==1&&field.scale?field.scale:1;double low=field.minimum/scale,high=field.maximum/scale;double current=std::strtod(v==f.edit.draft.end()?"0":v->second.c_str(),nullptr);float fraction=high>low?float(std::max(0.0,std::min(1.0,(current-low)/(high-low)))):0;
     const float left=630,width=1000,cy=y+62;rect(left,cy-2,width,4,0x8aab8affu);rect(left,cy-2,width*fraction,4,0xe4efd9ffu);
     auto labels=field.kind==2?options(field):std::vector<std::string>{};if(labels.size()>1&&labels.size()<=9){for(size_t k=0;k<labels.size();++k){float x=left+width*k/(labels.size()-1);rect(x-1,cy-6,2,12,0xe4efd9ffu);float labelWidth=labels[k].size()*15.f;text(std::max(left,std::min(left+width-labelWidth,x-labelWidth/2)),y+91,2.5f,labels[k]);}}
     else {const std::string lowLabel=field.kind==1?std::to_string(low):std::to_string(field.minimum);
      const std::string highLabel=field.kind==1?std::to_string(high):std::to_string(field.maximum);
      text(left,y+91,2.5f,lowLabel);text(left+width-textWidth(2.5f,highLabel),y+91,2.5f,highLabel);}
     rect(left+width*fraction-7,cy-12,14,24,field.readonly?0x8aab8affu:0xefce83ffu);
    }
    y+=rowHeight;
   }
   front(false);
   // The row counter sits right-aligned above the rows: at 775 it overlapped the help line's
   // Regular 28 on Cast1 (docs/diagnostics/ui-font/cast1/director-counter-overlap.png).
   // An open choice list sits over the rows: up to six options around the highlight, each
   // wrapped to two lines when wider than the list, with its id for a numbered list.
   if(f.list){const auto* field=f.field();front(true);
    if(field&&wfprops::choiceList(wfprops::presentation(*field))){
     auto labels=options(*field);const bool numbered=wfprops::presentation(*field)==wfprops::Control::NumberedChoiceList;
     const float lx=1000,lw=660;auto selectedRaw=f.edit.draft.find(field->id);const int selected=std::atoi(selectedRaw==f.edit.draft.end()?"0":selectedRaw->second.c_str())-field->minimum;
     size_t firstOption=f.listIndex>2?f.listIndex-2:0;if(labels.size()>6)firstOption=std::min(firstOption,labels.size()-6);else firstOption=0;
     std::vector<std::vector<std::string>> wrapped;float total=70;
     // Up to six options, and never past the footer at 830: the window stops early when
     // options wrap, and starts later when the highlight would fall below it.
     auto window=[&](size_t start){wrapped.clear();total=70;
      for(size_t k=start;k<labels.size()&&k<start+6;++k){auto lines=wrapTwo(labels[k],lw-(numbered?150:90),[&](const std::string& t){return textWidth(3,t);});
       const float add=lines.size()>1?92:58;if(!wrapped.empty()&&total+add>580)break;wrapped.push_back(lines);total+=add;}};
     window(firstOption);
     while(f.listIndex>=firstOption+wrapped.size()&&firstOption<f.listIndex)window(++firstOption);
     const float ly=240;rect(lx-3,ly-3,lw+6,total+6,0xe4efd9ffu);rect(lx,ly,lw,total,0x0d1f1affu);
     text(lx+20,ly+30-3.5f*2.7f,2.7f,field->label,0xcbd4baffu);float oy=ly+58;
     for(size_t k=0;k<wrapped.size();++k){const size_t index=firstOption+k;const float oh=wrapped[k].size()>1?84:50;
      rect(lx+12,oy,lw-24,oh,index==f.listIndex?0x497b51ffu:0x19382dffu);float tx=lx+28;
      if(numbered){const std::string id=std::to_string(field->minimum+int(index));const float iw=textWidth(2.5f,id)+18;rect(tx,oy+oh*.5f-17,iw,34,0xe4efd9ffu);text(tx+9,oy+oh*.5f-3.5f*2.5f,2.5f,id,0x132b26ffu);tx+=iw+14;}
      for(size_t line=0;line<wrapped[k].size();++line)text(tx,oy+oh*.5f-3.5f*3+(float(line)-(wrapped[k].size()-1)*.5f)*36,3,wrapped[k][line]);
      if(int(index)==selected)rect(lx+lw-46,oy+oh*.5f-7,14,14,0xefce83ffu);
      drawnRows().push_back({field->id,numbered?"list-option-numbered":"list-option",lx+12,oy,lx+lw-12,oy+oh,int(wrapped[k].size()),int(index)});
      oy+=oh+8;}
    }
    front(false);
   }
   if(rows.size()>6){const std::string count=std::to_string(f.row+1)+" / "+std::to_string(rows.size());text(1680-textWidth(2.5f,count),215-3.5f*2.5f,2.5f,count,0xcbd4baffu);}
  }
  if(f.drawer){const auto* field=f.field();auto& ui=controls(f);front(true);
   if(colour(field)){rect(600,205,1080,625,0x102621ffu);text(630,235,3,field->label);
    auto outline=[&](float x,float y,float width,float height,uint32_t color){rect(x-4,y-4,width+8,4,color);rect(x-4,y+height,width+8,4,color);rect(x-4,y,4,height,color);rect(x+width,y,4,height,color);};
    auto swatch=[&](float x,float y,float size,uint32_t packed,bool focus){rect(x,y,size,size,(packed<<8)|255u);if(packed==ui.preview){rect(x+8,y+8,24,24,0x102621ffu);text(x+13,y+13,2,"X");}if(focus)outline(x,y,size,size,0xffffffffu);};
    text(1220,290,2.5f,"Original / Preview");rect(1220,325,170,90,(ui.original<<8)|255u);rect(1400,325,170,90,(ui.preview<<8)|255u);text(1220,450,3,hex(ui.preview));
    text(1220,500,2.2f,"RGB "+std::to_string((ui.preview>>16)&255)+" / "+std::to_string((ui.preview>>8)&255)+" / "+std::to_string(ui.preview&255));
    if(ui.page==0){for(int i=0;i<16;++i)swatch(645+(i%4)*130,290+(i/4)*100,80,palette()[i],ui.focus==i);
     text(645,703,2.3f,"Recent");int n=int(recentColours().size());for(int i=0;i<n;++i)swatch(760+i*65,690,44,recentColours()[i],ui.focus==16+i);
     int actions=16+n;item(ui.focus==actions,630,760,280,58,"Custom");item(ui.focus==actions+1,940,760,280,58,"Use colour");item(ui.focus==actions+2,1250,760,280,58,"Cancel");
    }else if(ui.page==1){
     // Bounded 24x24 grid uses the existing solid-rectangle overlay; no renderer API change.
     static double spectrumValue=-1;static std::array<uint32_t,576> spectrum;
     if(spectrumValue!=ui.value){spectrumValue=ui.value;for(int y=0;y<24;++y)for(int x=0;x<24;++x)spectrum[y*24+x]=(hsv(x*360./24,1-y/23.,ui.value)<<8)|255u;}
     for(int y=0;y<24;++y)for(int x=0;x<24;++x)rect(640+x*16,290+y*16,16,16,spectrum[y*24+x]);
     if(ui.focus==0)outline(640,290,384,384,ui.planeAdjust?0xefce83ffu:0xffffffffu);
     float px=640+ui.hue/360*384,py=290+(1-ui.saturation)*384;rect(px-8,py-8,16,16,0x000000ffu);rect(px-5,py-5,10,10,0xffffffffu);
     item(ui.focus==1,630,700,420,70,"Value: "+std::to_string(int(std::round(ui.value*100)))+"%");for(int x=0;x<72;++x)rect(645+x*5.3f,745,5.4f,16,(hsv(ui.hue,ui.saturation,x/71.)<<8)|255u);rect(645+ui.value*381-3,740,6,26,0xffffffffu);
     item(ui.focus==2,1100,565,510,60,"RGB / Hex details");item(ui.focus==3,1100,640,510,60,"Use colour");item(ui.focus==4,1100,715,510,60,"Palette");
     text(650,791,2,"H "+std::to_string(int(std::round(ui.hue)))+" / S "+std::to_string(int(std::round(ui.saturation*100)))+"% / V "+std::to_string(int(std::round(ui.value*100)))+"%");
    }else {const char* names[]={"Red","Green","Blue","Hex"};for(int i=0;i<4;++i)item(ui.focus==i,630,300+i*95,530, 70,names[i]+std::string(": ")+(i==3?hex(ui.preview):std::to_string((ui.preview>>((2-i)*8))&255)));item(ui.focus==4,630,700,530,65,"Custom colour");}
    if(ui.nativeOpen){rect(620,270,1030,500,0x102621ffu);text(655,330,3,"Editing with the system keyboard");}
   }else {rect(600,205,1080,300,0x102621ffu);text(630,235,3,field?field->label:"");text(630,330,3,"Editing with the system keyboard");}
   front(false);
  }
 }
 const auto* focused=f.field();
 if(!phone&&!f.drawer&&!f.rail&&focused&&!(focused->help.empty()&&focused->lock.empty())){
   std::string help=wfprops::presentation(*focused)==wfprops::Control::About?"":focused->lock.empty()?focused->help:focused->lock;front(true);std::replace(help.begin(),help.end(),'\n',' ');
   // Wrap at words; reserve two lines above the persistent Apply/Cancel footer.
   for(int line=0;line<2&&!help.empty();++line){size_t length=std::min(size_t(84),help.size());if(length<help.size()){auto split=help.rfind(' ',length);if(split!=std::string::npos&&split>0)length=split;}if(layers)rect(590,786+line*22,textWidth(2,help.substr(0,length))+20,line?22:26,0x142d25ffu);text(600,791+line*22,2,help.substr(0,length),0xb6c7baffu);help.erase(0,length);while(!help.empty()&&help[0]==' ')help.erase(0,1);}
   front(false);
 }
 const auto focusedControl=focused?wfprops::presentation(*focused):wfprops::Control::Structure;
 const auto rule=focused?wfprops::keys(*focused):wfprops::Keys{};
 bool direct=!f.rail&&focused&&!focused->readonly&&rule.leftRightChange;
 const std::string steps=direct?wfprops::stepHint(*focused):std::string();
 const bool listRow=!f.rail&&focused&&!focused->readonly&&rule.aOpensList;
 text(225,840,2.7f,f.edit.error.empty()?(f.list?"Up / down: choose   A: select   Back: close":listRow?(rule.leftRightChange?"Left / right: change   A: open list":"Arrows: select   A: open list   Left: sections"):f.drawer?(colour(focused)?(controls(f).planeAdjust?"Arrows: hue / saturation   A: finish":controls(f).page==1?"Up / down: select   Left / right: value":"Arrows: select   A: choose"):"Use the system text editor"):direct?(f.row==0&&f.sections.size()>1?"Up: sections   Down: next   ":"Up / down: select   ")+(steps.empty()?std::string("Left / right: change"):steps):focused&&focused->readonly?(wfprops::presentation(*focused)==wfprops::Control::About?"Arrows select   Left: sections":"Read only: arrows select   Left: sections"):"Arrows: select   A: edit"):f.edit.error,0xffdd99ffu);
 remoteui::BackArrowMiddle(painter,1260,840+3.5f*2.7f,variantFor(2.7f),0xf1f2e4ffu);text(1310,840,2.7f,f.list?"Close list":f.drawer?(colour(focused)?(controls(f).planeAdjust?"Finish adjustment":"Cancel colour"):"Close editor"):"Apply / close");
}
}
