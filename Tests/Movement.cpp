#include "../Source/SunkenUE/DiveScene.h"
#include <cstdio>
#include <cmath>

#define REQUIRE(expr) do{if(!(expr)){std::printf("FAIL %d %s\n",__LINE__,#expr);return 1;}}while(0)

static void advance(Dive::Game& g,int frames,Dive::Input key={}){
 for(int i=0;i<frames;i++){g.step(key);key.dash=key.jump=key.recall=key.load=false;}
}

int main(){
 using namespace Dive;
 Game a,b;
 Input w;w.forward=1;
 Input d=w;d.side=1;
 advance(a,100,w);advance(b,100,d);
 REQUIRE(std::abs((a.p-Game{}.p).len()-(b.p-Game{}.p).len())<.01f);
 advance(a,400,w);
 REQUIRE(a.p.z<=a.center()+10.81f&&a.stage==0);
 Game jump;Input j;j.jump=true;
 advance(jump,4,j);REQUIRE(!jump.ground);
 advance(jump,76);REQUIRE(!jump.ground);
 advance(jump,10,j);REQUIRE(jump.velocity.y>7.f);
 // Test coyote time at the narrow landing after disembarking.
 Game edge;edge.sector(1,2);edge.p={3.63f,0,edge.baseZ()+.6f};edge.velocity.x=1.6f;
 advance(edge,10,w);REQUIRE(!edge.ground);
 advance(edge,1,j);REQUIRE(edge.velocity.y>8);
 Game dash;
 Input burst;burst.dash=true;
 advance(dash,18,burst);REQUIRE(dash.p.z-Game{}.p.z>2.75f);
 dash.damage(50);REQUIRE(dash.shield==100);
 advance(dash,24,burst);dash.damage(50);REQUIRE(dash.shield==50);
 dash.damage(50);REQUIRE(dash.shield==50);
 Game gap;gap.sector(1,0);gap.checkpoint=4;
 gap.home();gap.p=gap.plate();advance(gap,300);
 REQUIRE(gap.progress>2.45f&&gap.bridgeLength()>1.5f);
 float last=gap.bridgeLength();gap.p={0,0,gap.baseZ()+22};
 advance(gap,100);REQUIRE(gap.bridgeLength()==last);
 gap.p.y=-4.1f;advance(gap,1);REQUIRE(gap.p.z==gap.tile(4).center.z&&gap.bridgeLength()==last);
 gap.p={0,0,gap.baseZ()+40.1f};advance(gap,100);
 REQUIRE(gap.room==0&&gap.checkpoint==4&&gap.p.z==gap.tile(4).center.z);
 gap.p=gap.plate();advance(gap,1200);REQUIRE(gap.pad==1&&!gap.crossed());
 gap.p=gap.plate();advance(gap,1480);REQUIRE(gap.crossed());
 Input t;t.recall=true;advance(gap,1,t);REQUIRE(gap.p.z==gap.tile(4).center.z);
 advance(gap,300,w);REQUIRE(gap.stage==1&&gap.room==1);
 Game run;run.sector(0,1);run.home();
 for(int i=0;i<3;i++){run.p=run.goal();run.step({});}
 REQUIRE(run.order==3&&!run.gate);
 Game ship;ship.sector(1,1);
 advance(ship,980);REQUIRE(ship.curtain>0&&ship.sailing());
 ship.p.x=ship.safeX;REQUIRE(ship.sheltered());
 Game duel;duel.startBoss();
 REQUIRE(duel.rising()&&!duel.needsPad());
 advance(duel,650);REQUIRE(!duel.rising()&&!duel.bare());
 duel.crystal(7);REQUIRE(!duel.bare());
 for(int i=0;i<24;i++){duel.crystal(5);duel.crystal(6);}
 REQUIRE(duel.bare());
 for(int i=0;i<54;i++)duel.strike();
 REQUIRE(duel.phase==0&&duel.boss==Game::maxBoss-54*11);
 duel.strike();
 REQUIRE(duel.phase==1&&duel.boss==Game::maxBoss-Game::link);
 duel.ammo=1;duel.damage(150);REQUIRE(duel.ammo==40&&duel.shield==100&&duel.phase==1&&!duel.bare());
 Game skip;skip.startBoss();skip.step(j);
 REQUIRE(!skip.rising()&&!skip.needsPad());
 Game autocharge;Input fire;fire.fire=true;
 REQUIRE(autocharge.ammo==40);
 advance(autocharge,624,fire);REQUIRE(autocharge.ammo==1&&!autocharge.load);
 advance(autocharge,1,fire);REQUIRE(autocharge.ammo==0&&autocharge.load>0);
 advance(autocharge,150);REQUIRE(autocharge.ammo==40&&autocharge.load==0);
 Input reload;reload.load=true;autocharge.step(reload);REQUIRE(!autocharge.load);
 autocharge.step(fire);REQUIRE(autocharge.ammo==39);
 autocharge.step(reload);REQUIRE(autocharge.load>0);
 advance(autocharge,150);REQUIRE(autocharge.ammo==40&&!autocharge.load);
 Game target;V aim=target.guards[0].p-target.eye();
 target.yaw=std::atan2(aim.x,aim.z);target.pitch=std::asin(aim.y/aim.len());
 for(int i=0;i<9;i++){target.nextShot=0;target.shoot();}
 REQUIRE(target.guards[0].life==11&&target.kills==0);
 target.nextShot=0;target.shoot();REQUIRE(!target.guards[0].life&&target.kills==1);
 unsigned seed=541;int maxVisible=0;
 for(int iteration=0;iteration<6;iteration++){
  Game g;if(iteration%3==1)g.startBoss();if(iteration%3==2){g.sector(1,iteration==2?1:2);g.home();}
  for(int step=0;step<18000;step++){
   seed=seed*1664525u+1013904223u;
   g.yaw+=.019f*float(int(seed&3)-1);
   g.step({float(int((seed>>2)%3)-1),1,(seed&127)==0,(seed>>25)==0,bool(seed&8)});
   REQUIRE(std::isfinite(g.p.len())&&g.shield>0&&g.ammo>=0&&g.ammo<=Game::magazine);
   if(step%3==0){
    bool seen[144]={};int visible=0;bool ok=true;
    scene(g,[&](Piece s){
     if(s.id<0||s.id>=144||seen[s.id]||s.shape>=Count||!std::isfinite(s.pos.len())){ok=false;return;}
     seen[s.id]=true;visible++;
    });
    REQUIRE(ok);
    if(visible>maxVisible)maxVisible=visible;
   }
  }
 }
 std::printf("PASS movement, jump timing, dash, recall, checkpoints, charge, phase locks, 108000 ticks. Peak scene pieces %d\n",maxVisible);
}
