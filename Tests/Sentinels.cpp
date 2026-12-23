#include "../Source/SunkenUE/DivePlayback.h"
#include <cstdio>
#include <cmath>
using namespace Dive;
#define CHECK(x) do{if(!(x)){std::printf("Failure %d: %s\n",__LINE__,#x);return 1;}}while(false)
int main(){
 Game g;
 for(auto& e:g.guards)e={};
 auto& shield=g.guards[0];auto& weaver=g.guards[1];
 shield={g.eye()+V{0,0,10},110,4.f,true};shield.role=Role::Shield;shield.capacity=110;
 CHECK(g.kick()==0&&g.braced(0));
 g.shoot();CHECK(shield.life==105&&g.kick()>.95f&&g.deflect==0);
 g.clock=.129f;CHECK(std::abs(g.kick())<.001f);
 g.clock=3;CHECK(g.vulnerable(0)&&!g.braced(0));g.shoot();
 CHECK(shield.life==89&&g.weakHit==3&&g.numbers[1].weak);
 g.clock+=.14f;g.yaw=.05f;g.shoot();CHECK(shield.life==78);
 weaver={shield.p+V{2,0,0},80,2,true};weaver.role=Role::Weaver;
 g.mend(1);CHECK(shield.life==97&&weaver.ally==0);
 g.mend(1);CHECK(shield.life==110);
 int links=0;combatFX(g,[&](Piece p){if(p.id==210)links++;});CHECK(links==1);
 shield.life=1;g.clock+=.15f;g.shoot();g.mend(1);CHECK(!shield.life&&g.chain==1);
 weaver.p=shield.p;weaver.life=1;g.clock+=.15f;g.shoot();
 CHECK(g.chain==2&&g.ammo==35);
 int chips=0;combatFX(g,[&](Piece p){chips+=p.id>=215;});CHECK(chips==16);
 g.clock+=.75f;combatFX(g,[&](Piece){chips++;});CHECK(chips==16);
 g.sector(1,0);CHECK(g.chain==0);g.home();g.p.z+=5;g.immune=999;
 Guard& hunter=g.guards[0];V spawn=hunter.p;
 hunter.next=g.clock;bool dipped=false;
 for(int i=0;i<400;i++){
  g.step({});dipped|=hunter.p.y<spawn.y-1;
  CHECK(hunter.p.y>=spawn.y-1.26f&&hunter.p.z>g.p.z+2.9f);
 }
 CHECK(dipped&&(hunter.p-spawn).len()<.01f);
 bool valid=true;int seen=0,peak=0;
 int result=playback([&](const Game& f){
  bool slots[effectEnd]={};int n=0;
  combatFX(f,[&](Piece p){
   if(p.id<203||p.id>=effectEnd||slots[p.id]||!std::isfinite(p.pos.len()+p.rotation.len())||p.scale.y<0)valid=false;
   else slots[p.id]=true;
   ++n;
  });
  if(n>peak)peak=n;
  for(auto& e:f.guards)if(e.life>0)seen|=1<<int(e.role);
 });
 CHECK(!result&&valid&&seen==15&&peak>7);
 std::printf("PASS armor, weak point, repair, split, hunter return, chain reset, all roles, peak effects=%d\n",peak);
}
