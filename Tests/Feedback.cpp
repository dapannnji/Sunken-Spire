#include "../Source/SunkenUE/DivePlayback.h"
#include <cstdio>
#include <cmath>
using namespace Dive;
#define OK(x) do { if(!(x)){std::printf("FAIL %d %s\n",__LINE__,#x);return 1;} } while(0)
int main(){
 Game g;
 for(auto& e:g.guards)e={};
 g.guards[0]={g.eye()+V{0,0,10},15,20.f,true};
 g.shoot();
 OK(g.numbers[0].total==11&&!g.numbers[0].finished);
 g.clock=.15f;g.shoot();
 OK(g.numbers[0].total==15&&g.numbers[0].finished&&g.guards[0].fall>g.clock);
 g.clock=.39f;
 V port,star;
 scene(g,[&](Piece p){if(p.id==22)port=p.pos;if(p.id==23)star=p.pos;});
 OK((port-star).len()>2);
 g.shield=17;g.damage(17);OK(g.broken==g.clock&&g.repair>g.clock&&g.shield==100&&g.revives==1);
 g.startBoss();g.clock=12;g.strike();
 OK(g.lastHit<1&&g.blast==3);
 g.openCore();g.boss=Game::link*3+5;g.strike();
 OK(g.phase==1&&g.boss==Game::link*3&&g.numbers[1].core&&g.numbers[1].total==5);
 Game m;
 Input jump;jump.jump=true;m.step(jump);
 for(int j=0;j<94;j++)m.step({});
 OK(m.ground&&m.force>.8f&&m.pose().touch>.03f);
 m.cd=3.9f;OK(m.pose().lower>.99f);
 m.load=m.clock+1.2f;OK(m.pose().turn<.001f);
 m.clock+=.6f;
 OK(m.pose().turn>.99f&&m.pose().reach>.99f&&m.pose().seal>.99f);
 m.clock=m.load;OK(m.pose().reach<.001f&&m.pose().seal<.001f);
 Game e;
 e.guards[0].next=0;e.step({});
 OK(e.enemyVoice==1&&(e.discharge-e.guards[0].p).len()<.001f);
 int labels=0,core=0,landings=0,shots=0;float landing=-10;
 bool valid=true;
 const auto result=playback([&](const Game& f){
  if(f.landing!=landing){landing=f.landing;++landings;}
  shots=f.enemyVoice;
  for(const auto& label:f.numbers)if(f.clock-label.last<.68f){
   ++labels;core+=label.core;
   if(label.total<=0||!std::isfinite(label.point.len()))valid=false;
  }
 });
 OK(result==0&&valid&&labels>0&&core>0&&landings>=8&&shots>0);
 std::printf("PASS damage and phase caps, wings, shield, poses, %d landing events, %d hostile cues, %d active labels (%d core)\n",landings,shots,labels,core);
}
