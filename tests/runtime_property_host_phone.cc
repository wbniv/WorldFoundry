#include "oad_fixture.hpp"
#include "runtime_property_host.hpp"
#include <hal/phonepad/phonepad.h>
#include <fstream>
#include <iterator>
#include <sstream>
#include <iostream>
#include <thread>
int main(int argc,char** argv){
 if(argc!=4)return 2;
 fixture::Actor types(argv[1]);
 wfprops::Registry registry;
 std::string error;
 for(auto actor:{11u,22u})
     if(!registry.add(types.make(actor,"FieldTypes","Field types"),error))return 3;
 const auto& owner=*registry.object(11);
 wfprops::Host host;host.bind(&registry);
 phonepad::Config cfg;cfg.bindAddr=0x7f000001u;cfg.port=0;cfg.pin="123456";
 std::ifstream html(argv[2]),layout(argv[3]);std::ostringstream page,json;page<<html.rdbuf();json<<layout.rdbuf();cfg.pageHtml=page.str();cfg.layoutJson=json.str();
 phonepad::Server server;server.SetCommandHandler([&](const std::string& command){host.command(command);});if(!server.Start(cfg))return 4;
 std::cout<<server.Port()<<" "<<fixture::id(owner,"int-number")<<" "
          <<fixture::id(owner,"float-slider")<<" "<<fixture::id(owner,"int-color")<<std::endl;
 long long last=0;
 for(;;){auto now=std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();server.Poll(now);host.phone=server.PhoneConnected();host.checkOwner();if(now-last>=50){server.SendText(host.message());last=now;}std::this_thread::sleep_for(std::chrono::milliseconds(2));}
}
