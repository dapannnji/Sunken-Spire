#pragma once
#include "DiveScene.h"
#define SPIRE_TEST(test) do{if(!(test)){SPIRE_PRINT("fail %d at %.2fs stage=%d room=%d pad=%d p=%.2f %.2f %.2f hp=%d kills=%d deaths=%d\n",__LINE__,g.clock,g.stage,g.room,g.pad,g.p.x,g.p.y,g.p.z,g.boss,g.kills,g.revives);return __LINE__;} }while(0)
#ifndef SPIRE_PRINT
#define SPIRE_PRINT(...) ((void)0)
#endif
namespace Dive {
template<class Observer> int playback(Observer render,int missEvery=0){
 Game g;
 int frames=0,shots=0;
 auto tick=[&](V dest,int target=-1,bool jump=false){
  Input key;key.jump=jump;
  V d=dest-g.p;d.y=0;
  V look=d;
  if(target>=0){
   V aim=target==9?g.heart():target<9?g.stone(target):g.guards[target-10].p;
   look=aim-g.eye();key.fire=true;
  }
  if(look.len()>.001f){
   g.yaw=std::atan2(look.x,look.z);
   g.pitch=std::asin(limit(look.y/look.len(),-1,1));
  }
  V move=d*(1.f/limit(d.len(),.75f,1000.f));
  key.forward=move.x*sin(g.yaw)+move.z*cos(g.yaw);
  key.side=move.x*cos(g.yaw)-move.z*sin(g.yaw);
  // Optional accuracy test only. Movement and enemy timing stay identical.
  if(missEvery>0&&key.fire&&g.ammo&&!g.load&&g.clock+1.f/120>=g.nextShot&&++shots%missEvery==0)
   g.pitch=-1.54f;
  int old=g.revives;g.step(key);
  if(g.revives>old){SPIRE_PRINT("respawn at %.1f, stage=%d room=%d\n",g.clock,g.stage,g.room);}
  if(++frames%6==0)render(g);
 };
 auto enemy=[&](){
  int id=-1;float best=1000;
  for(int i=0;i<6;i++)if(g.guards[i].life>0&&!g.armored(i)){
   float dist=(g.guards[i].p-g.eye()).len();
   if(dist<best){best=dist;id=i+10;}
  }
  return id;
 };
 auto crystal=[&](){for(int i=0;i<9;i++)if(g.usable(i)&&g.timer[i]<=g.clock)return i;return -1;};
 auto travel=[&](V dest,int count,bool jump=false){
  for(int i=0;i<count;++i){
   V d=dest-g.p;d.y=0;
   if(d.len()<.23f&&g.ground)break;
   tick(dest,-1,jump&&i==0);
  }
 };
 for(int r=0;r<3;++r){
  SPIRE_TEST(g.stage==0&&g.room==r);
  float c=g.center();
  for(int n=0;n<14000&&!g.gate;n++){
   V dest=g.relay()?g.goal():V{r==2?5.5f*sin(g.clock):0.f,0,c-3};
   int id=g.revealing()?crystal():enemy();
   tick(dest,id);
  }
  SPIRE_TEST(g.gate);
  SPIRE_PRINT("gate %d %.2f s kills=%d\n",r+1,g.clock,g.kills);
  travel({0,0,c+12.9f},490);
 }
 for(int r=0;r<3;++r){
  SPIRE_TEST(g.stage==1&&g.room==r);
  if(r==1){
   for(int n=0;n<24000&&g.sailing();++n){
    int id=crystal();
    const float goalZ=g.moored()?Game::gangwayEnd+.9f:5.f;
    tick({g.curtain?g.safeX:0.f,0,g.baseZ()+goalZ},id>=0?id:enemy());
   }
   SPIRE_TEST(!g.sailing());
   travel(g.tile(0).center,90);
   SPIRE_PRINT("voyage %.2f s kills=%d\n",g.clock,g.kills);
   continue;
  }
  for(int i=1;i<=4;++i){
   for(int n=0;n<155;++n){
    tick(g.tile(i).center,-1,r==2&&n==0);
    if(g.checkpoint==i&&g.ground&&(g.p-g.tile(i).center).len()<.3f)break;
   }
   SPIRE_TEST(g.checkpoint==i);
  }
  V end={0,0,g.baseZ()+40.9f};
  for(int n=0;n<6000&&!g.crossed();++n){
   int id=crystal();
   tick(g.needsPad()?g.plate():g.tile(4).center,id>=0?id:enemy());
  }
  SPIRE_TEST(g.crossed());
  SPIRE_PRINT("bridge %d %.2f s kills=%d\n",r+1,g.clock,g.kills);
  travel({0,0,g.baseZ()+22.8f},150);
  travel(end,450);
 }
 SPIRE_TEST(g.stage==2);
 for(int n=0;n<40000&&g.alive();++n){
  int phase=g.phase;
  int id=g.rising()?-1:g.bare()?9:(g.chase()||g.storm())?enemy():crystal();
  V dest=g.chase()&&!g.left()?g.goal():V{0,0,51};
  if((!g.chase()||g.left())&&g.warning>0)dest={g.mark.x>0?-10.f:10.f,0,52};
  if((!g.chase()||g.left())&&g.sweep>0)dest.x=g.sweepX>0?-10.f:10.f;
  V r=g.p-V{0,0,87};r.y=0;
    const bool discharge=g.pulseAt>0&&g.pulseAt-g.clock<.39f;
  tick(dest,id,g.ground&&(discharge||(g.wave>0&&r.len()-g.wave>0&&r.len()-g.wave<3.4f)));
  if(phase!=g.phase){SPIRE_PRINT("link %d %.2f s health %d\n",g.phase,g.clock,g.boss);}
 }
 SPIRE_TEST(!g.alive()&&g.phase==3);
 if(missEvery==0&&g.dead<=300)SPIRE_PRINT("Pacing warning: direct aim under five minutes.\n");
 if(missEvery==8)SPIRE_TEST(g.dead>300);
 SPIRE_PRINT("FINISH %.2f s, kills=%d, recalls=%d, ticks=%d\n",g.clock,g.kills,g.revives,frames);
 for(int i=0;i<int(Game::finaleLength*120)+12;i++)tick(g.p);
 render(g);
 return 0;
}
}
#undef SPIRE_PRINT
#undef SPIRE_TEST
