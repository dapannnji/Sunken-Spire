#include "../Source/SunkenUE/DiveScene.h"
#include <cstdio>
#include <cmath>
using namespace Dive;
#define TEST(ok) do{if(!(ok)){std::printf("FAIL line %d %s\n",__LINE__,#ok);return 1;}}while(false)
int main(){
 for(int w=0;w<3;w++){
  Game g;g.equip(w);g.clock=1;
  Input k;k.inspect=true;g.step(k);
  k={};for(int t=0;t<60;t++)g.step(k);
  TEST(g.inspectAmount()>.99f);
  k.tap=k.fire=true;g.step(k);TEST(g.roundsFired==1&&g.inspectAmount()==0);
  TEST(g.recoil()>.98f&&g.ammo==g.capacity()-1);
  k={};float mx=0;
  while(g.nextShot-g.clock>.05f){
   g.step(k);mx=std::fmax(mx,g.boltCycle());
   TEST(std::isfinite(g.recoil())&&g.recoil()<1.7f&&g.recoil()>-.25f);
  }
  TEST(mx>.98f);k.tap=k.fire=true;g.step(k);k={};
  TEST(g.roundsFired==1);
  for(int t=0;t<80;t++)g.step(k);
  TEST(g.roundsFired==2&&g.recoil()==0&&g.boltCycle()==0);
  k.load=true;g.step(k);k={};TEST(g.load>g.clock);
  int ticks=0;
  while(g.load&&ticks<153){
   auto pose=g.pose();
   if(pose.draw>.001f)TEST(pose.reach>.9999f);
   TEST(pose.turn>=0&&pose.turn<=1);
   ticks++;g.step(k);
  }
  TEST(ticks>=143&&ticks<=145&&g.ammo==g.capacity());
  g.ammo=1;g.shoot();TEST(!g.ammo&&g.load>g.clock);
  const float prior=g.lensFov();
  k.slot=(w+1)%3+1;g.step(k);k={};TEST(std::abs(g.lensFov()-prior)<.01f);
  g.clock+=.22f;TEST(std::abs(g.lensFov()-g.field())<.01f);
  TEST(!g.load&&g.weapon!=w&&g.rounds[w]==0);
  k.slot=w+1;g.step(k);k={};
  TEST(g.load>g.clock&&!g.ammo);
  for(int t=0;t<155;t++)g.step(k);
  TEST(!g.load&&g.capacity()==g.ammo);
  g.aim=1;k.inspect=true;g.step(k);TEST(g.inspectAmount()==0);
 }
 std::puts("PASS three viewmodels, tap buffering, recoil settling, inspect cancel, 1.2 s charge, dry swap and resume");
}
