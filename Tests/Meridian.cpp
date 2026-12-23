#include "../Source/SunkenUE/DiveScene.h"
#include <cstdio>
using namespace Dive;
#define TEST(q) do{if(!(q)){std::printf("FAIL %d: %s\n",__LINE__,#q);return 1;}}while(false)
static Game fixture(bool shield){
 Game g;g.clock=4;g.pitch=.048f;
 for(auto& e:g.guards)e={};
 auto& e=g.guards[0];
 e={g.eye()+g.front()*7.4f,110,shield?7.f:4.8f,true};
 e.capacity=110;e.role=shield?Role::Shield:Role::Hunter;
 g.shoot();return g;
}
int main(){
 for(int i=0;i<2;i++){
  Game g=fixture(i!=0);
  TEST(g.ammo==39&&g.roundsFired==1&&g.kick()>.99f);
  TEST(g.gildedHit==(i==0)&&g.platedHit==(i==1));
  TEST(g.guards[0].life==(i?105:94));
  TEST((g.trailEnd-g.impact).len()<.001f);
  g.clock+=.02f;TEST(g.breech()>.99f);
  g.shoot();TEST(g.roundsFired==1);
  V old{};int n=0;
  scene(g,[&](Piece p){if(p.id==123){old=p.rotation;n++;}});
  g.yaw+=1.2f;g.pitch-=.7f;
  scene(g,[&](Piece p){if(p.id==123&&(old-p.rotation).len()<.0001f)n++;});
  TEST(n==2);
  g.clock+=.11f;
  TEST(g.kick()==0&&g.breech()==0);
  g.shoot();TEST(g.roundsFired==2);
 }
 Game g;g.clock=10;g.ammo=1;g.shoot();
 TEST(g.ammo==0&&g.load>0);
 const float end=g.load;
 for(int i=0;i<=144;i++){
  g.clock=end-1.2f+i/120.f;
  auto m=g.pose();
  TEST(m.draw>=0&&m.draw<=1&&m.unlock>=0&&m.unlock<=1);
  if(m.draw>.001f)TEST(m.reach>.999f&&m.unlock>.999f);
  if(i==72)TEST(m.draw>.999f&&m.seal>.999f&&m.spin>.45f&&m.spin<.55f);
  if(i==0||i==144)TEST(m.draw<.001f&&m.reach<.001f&&m.lock<.001f);
 }
 g.clock=end;g.step({});
 TEST(g.ammo==40&&!g.load&&g.pose().unlock==0);
 std::puts("PASS firing, recoil recovery, shot direction, weak/armored impacts and 145 reload poses");
}
