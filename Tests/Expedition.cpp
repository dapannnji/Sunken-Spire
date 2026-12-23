#include "../Source/SunkenUE/DivePlayback.h"
#include "../Source/SunkenUE/Briefing.h"
#include <cstdio>
#include <cmath>
#define EXPECT(q) do{if(!(q)){std::printf("FAIL at %d %s\n",__LINE__,#q);return 2;}}while(false)
int main(){
 using namespace Dive;
 int phases=0,peak=0,cinema=0,skiff=0,guard=0,streak=0,shots=0,plate=0;
 bool valid=true;Game end;
 const int result=playback([&](const Game& g){
  int total=0;bool ids[144]={};
  scene(g,[&](Piece v){
   total++;
   if(v.id<0||v.id>=144||ids[v.id]||v.id==70||v.id==71||v.id==124||
      int(v.shape)>=int(Count)||!std::isfinite(v.pos.len()+v.scale.len()+v.rotation.len()))
    valid=false;
   else ids[v.id]=true;
  });
  if(total>peak)peak=total;
  if(g.stage==2){phases|=1<<g.phase;if(g.needsPad())valid=false;}
  if(g.rising())cinema++;
  if(g.sailing())skiff++;
  if(g.armored(0))guard++;
  if(g.storm())streak++;
  if(g.burst>g.clock)shots++;
  if(g.onPad())plate++;
  if(!mission(g)[0]||g.line<0||g.line>28)valid=false;
  end=g;
 });
 EXPECT(result==0&&valid);
 EXPECT(!end.alive()&&end.phase==3&&phases==15&&end.revives==0);
 EXPECT(cinema>=100&&skiff>=1400&&guard>0&&streak>100&&shots>0);
 EXPECT(plate>300&&plate<=326);
 Game duel;duel.startBoss();
 EXPECT(duel.rising()&&duel.heart().y<0);
 Input skip;skip.jump=true;duel.step(skip);
 EXPECT(!duel.rising()&&duel.heart().y>20);
 duel.p={40,0,99};duel.step({});EXPECT(duel.p.x==26&&duel.p.z==84);
 duel.phase=2;duel.resetNodes();duel.openCore();duel.clock=duel.exposed;
 duel.step({});EXPECT(!duel.bare()&&duel.usable(8));
 Game e;e.sector(0,2);e.home();e.yaw=0;
 V aim=e.guards[0].p-e.eye();e.pitch=std::asin(aim.y/aim.len());
 e.shoot();EXPECT(e.guards[0].life==64*Game::hpUnit&&e.blast==3);
 std::printf("PASS %d pieces peak, %d hits sampled, %.2fs standing charge, %.2fs flight, %.2fs intro, %.2fs finish, %d revives\n",peak,shots,plate*.05,skiff*.05,cinema*.05,end.dead,end.revives);
}
