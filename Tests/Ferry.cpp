#include "../Source/SunkenUE/DiveScene.h"
#include <cstdio>
#include <cmath>
using namespace Dive;
#define CHECK(v) do{if(!(v)){std::printf("FAIL %d %s\n",__LINE__,#v);return 1;}}while(false)
static V relative(const Game& g,Shape shape){
 V out{999,999,999};
 scene(g,[&](Piece p){if(p.shape==shape)out=p.pos-g.eye();});
 return out;
}
int main(){
 Game f;
 f.sector(1,0);f.pad=2;f.checkpoint=4;
 f.p={1.4f,.22f,-34.53f};f.yaw=.24f;f.pitch=-.23f;
 f.velocity={.5f,2.f,7.6f};f.ground=false;
 const V entry=relative(f,Skiff);
 Input forward;forward.forward=1;
 f.step(forward);
 CHECK(f.sailing()&&f.yaw==.24f&&f.pitch==-.23f&&f.velocity.z>7&&f.velocity.y>1.75f);
 CHECK((relative(f,Skiff)-entry).len()<.075f);
 float last=0,open=0;
 int region=0;
 for(int i=0;i<=8400;i++){
  f.voyage=i/120.f;
  const float distance=f.shipDistance(),delta=distance-last;
  CHECK(delta>=0&&delta<.054f);
  if(i==1||i==8400)CHECK(delta<.0001f);
  const Voyage trip{distance};
  CHECK(trip.region()==region||trip.region()==region+1);
  CHECK(trip.opening()>=open&&trip.opening()<=1);
  if(distance>=Voyage::gate-25)CHECK(trip.opening()==1);
  if(distance>=371)CHECK(trip.ghost()==0);
  if(distance>=255)CHECK(trip.whale().y<-16);
  if(std::abs(distance-224)<.05f)CHECK(trip.whale().y>3&&std::abs(trip.whale().x)<.1f);
  CHECK((trip.whale()-Voyage{last}.whale()).len()<.11f);
  open=trip.opening();region=trip.region();
  last=distance;
 }
 CHECK(last==420&&region==3&&open==1);
 f.home();f.round=2;f.nextHazard=12;f.curtain=0;
 for(auto& e:f.guards)e={};
 f.pad=2;
 for(int i=0;i<180;i++)f.step({});
 CHECK(f.sailing()&&!f.rampTime);
 f.pad=3;f.p={6,0,f.baseZ()+12.6f};
 for(int i=0;i<155;i++)f.step(forward);
 CHECK(f.moored()&&f.p.z<=f.baseZ()+12.6f);
 for(int i=0;i<600;i++)f.step({});
 CHECK(f.moored()&&f.shield==100);
 f.p={.5f,0,f.baseZ()+Game::gangwayEnd-.03f};f.velocity={0,0,7.8f};
 f.yaw=.1f;f.pitch=-.3f;
 V ramp=relative(f,Skiff),pier=relative(f,Inbound),tower=relative(f,Temple);
 CHECK(pier.len()<50);
 f.step(forward);
 CHECK(f.room==2&&f.stage==1&&f.ground&&f.velocity.z>7.6f&&f.pitch==-.3f&&f.yaw==.1f);
 CHECK((relative(f,Skiff)-ramp).len()<.069f);
 CHECK((relative(f,Inbound)-pier).len()<.069f);
 CHECK((relative(f,Temple)-tower).len()<.069f);
 CHECK(!f.revives);
 std::puts("PASS entry, launch speed, braking, lock, ramp edges, wait, landing, shore continuity.");
}
