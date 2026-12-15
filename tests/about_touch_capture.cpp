// The touch settings form on its About sheet, drawn by the engine's own touch layout (runtime_property_touch.cc)
// from a level's real settings catalog and About card, for docs/plans/2026-12-12-gompa-about-sheet.md.
// The desktop engine never enables the touch form (only the Android hosts call touchConfigure), so this harness
// builds the same draw list the phone draws and dumps it; tests/capture_gompa_about_touch.py turns it into a PNG.
// Usage: about_touch_capture <catalog.rprp> <ui-font.wfga> <ABUT chunk> <width> <height> <density> <out.bin>
// Output (little endian): u32 width, height, rect count, then x0 y0 x1 y1 (f32) rgba (u32) per rect; u32 quad count,
// then x0 y0 x1 y1 u0 v0 u1 v1 (f32) rgba (u32) per glyph quad; u32 atlas width, height, then its coverage bytes.
#include "fixture_registry.hpp"
#include "../engine/about_card.h"
#include <game/runtime_property_touch.h>
#include <game/runtime_property_controls.h>
#include <game/ui_font.hp>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <string>

static std::vector<uint8_t> slurp(const char* path){std::ifstream f(path,std::ios::binary);assert(f);return {std::istreambuf_iterator<char>(f),{}};}
template<class T> static void put(std::ofstream& o,T v){o.write(reinterpret_cast<const char*>(&v),sizeof v);}

int main(int argc,char** argv){
 assert(argc==8);
 static std::vector<uint8_t> atlas=slurp(argv[2]);
 {const char* fontError=nullptr;assert(wfui::Load(atlas.data(),atlas.size(),fontError));}
 const auto catalog=slurp(argv[1]);
 wfprops::Registry registry;std::string error;
 if(!testfixture::load(registry,catalog.data(),catalog.size(),error)){std::fprintf(stderr,"catalog: %s\n",error.c_str());return 1;}
 const auto chunk=slurp(argv[3]);
 assert(chunk.size()>=8&&chunk[0]=='A'&&chunk[1]=='B'&&chunk[2]=='U'&&chunk[3]=='T');
 const uint32_t size=chunk[4]|chunk[5]<<8|chunk[6]<<16|uint32_t(chunk[7])<<24;
 assert(8+size<=chunk.size()&&wfabout::load(chunk.data()+8,size));
 const int w=std::atoi(argv[4]),h=std::atoi(argv[5]);const float density=std::strtof(argv[6],nullptr);
 assert(w>0&&h>0&&density>0);

 auto owners=registry.editableObjects();assert(owners.size()==1);
 auto* object=registry.object(owners.front());assert(object);
 auto& host=wfprops::host();host.bind(&registry);
 host.consumer(object->schema,wfprops::Consumer{{},{},[](const wfprops::Object&,const std::string&){}});
 propertyui::touchConfigure(true,density);
 auto entry=propertyui::touchEntryRect(w,h);const float ex=(entry.x0+entry.x1)/2,ey=(entry.y0+entry.y1)/2;
 assert(propertyui::touchEvent(propertyui::TouchPhase::Down,7,ex,ey,w,h));
 assert(propertyui::touchEvent(propertyui::TouchPhase::Up,7,ex,ey,w,h));
 assert(host.modal&&!host.picker);

 // The About sheet is the last one (about_settings.inc follows global_settings.inc).
 const auto& titles=host.form.titles;assert(!titles.empty()&&titles.back()=="About");
 host.form.section=titles.size()-1;host.form.row=0;
 std::vector<PhonepadRect> rects;std::vector<bitmaptext::Quad> glyphs;
 propertyui::drawnRows().clear();
 assert(propertyui::buildTouchHost(w,h,rects,&glyphs));

 // The About row is drawn as the about control (the picture and the absence of a padlock are for the PNG).
 const propertyui::DrawnRow* about=nullptr;
 for(const auto& row:propertyui::drawnRows())if(row.control=="about")about=&row;
 assert(about);
 std::printf("sections:");for(const auto& t:titles)std::printf(" [%s]",t.c_str());std::printf("\n");
 std::printf("about row: field %u, %zu rects, %zu glyph quads, card %s %s\n",about->field,rects.size(),glyphs.size(),
             wfabout::active().name.c_str(),wfabout::active().version.c_str());

 std::ofstream out(argv[7],std::ios::binary);assert(out);
 put<uint32_t>(out,w);put<uint32_t>(out,h);put<uint32_t>(out,uint32_t(rects.size()));
 for(const auto& r:rects){put(out,r.x0);put(out,r.y0);put(out,r.x1);put(out,r.y1);put(out,r.rgba);}
 put<uint32_t>(out,uint32_t(glyphs.size()));
 for(const auto& q:glyphs){put(out,q.x0);put(out,q.y0);put(out,q.x1);put(out,q.y1);put(out,q.u0);put(out,q.v0);put(out,q.u1);put(out,q.v1);put(out,q.rgba);}
 const auto& font=wfui::Catalog();
 put<uint32_t>(out,uint32_t(font.Width()));put<uint32_t>(out,uint32_t(font.Height()));
 out.write(reinterpret_cast<const char*>(font.Pixels()),std::streamsize(size_t(font.Width())*font.Height()));

 // A real touch on the About row opens the viewer; the close button and Back return to the same row.
 const float d=density*std::max(.72f,std::min(1.f,(h/density)/600.f));
 const float rowX=(about->x0+about->x1)*.5f*d,rowY=(about->y0+about->y1)*.5f*d;
 auto tap=[&](float x,float y){
  assert(propertyui::touchEvent(propertyui::TouchPhase::Down,7,x,y,w,h));
  assert(propertyui::touchEvent(propertyui::TouchPhase::Up,7,x,y,w,h));
 };
 tap(rowX,rowY);assert(host.form.artwork);
 rects.clear();glyphs.clear();assert(propertyui::buildTouchHost(w,h,rects,&glyphs));
 assert(rects.size()<10);  // the original image is a GPU texture, not a rectangle per pixel
 const auto close=propertyui::touchArtworkCloseRect(w,h);
 tap((close.x0+close.x1)*.5f,(close.y0+close.y1)*.5f);assert(!host.form.artwork && host.form.titles[host.form.section]=="About");
 tap(rowX,rowY);assert(host.form.artwork);
 assert(!host.form.back());assert(!host.form.artwork && host.form.titles[host.form.section]=="About");
 std::printf("about viewer: touch open, close, and Back passed\n");
 host.close();propertyui::touchConfigure(false,1);wfabout::reset();
 std::printf("about_touch_capture: ok\n");
 return 0;
}
