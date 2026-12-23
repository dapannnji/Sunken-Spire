#include "../Source/SunkenUE/Requiem.h"
#include <cstdio>
#include <initializer_list>
using namespace Dive;
#define CHECK(q) do{if(!(q)){std::printf("FAIL %d: %s\n",__LINE__,#q);return 1;}}while(false)
static Game setup(bool palm,float left){
 Game g;g.startBoss();g.finishEntry();g.clock=112;g.phase=1;
 g.nextWave=g.nextSweep=g.nextMark=g.regen=999;
 g.p={-3,0,59};g.mark=g.p;g.sweepX=g.p.x;
 if(palm)g.warning=g.clock+left;else g.sweep=g.clock+left;
 g.ammo=7;g.shield=62;
 return g;
}
static void advance(Game& g,int count,bool dash=false){
 for(int i=0;i<count;i++){
  Input in;in.dash=dash&&i==0;
  g.step(in);
 }
}
int main(){
 for(int mode=0;mode<2;mode++){
  bool palm=mode!=0;
  auto hit=setup(palm,.21f);CHECK(hit.precisionReady());
  auto locked=hit;locked.cd=1;CHECK(!locked.precisionReady());
  advance(locked,39,true);CHECK(!locked.evades&&locked.shield==(palm?32:30));
  auto safe=hit;safe.p.x=5;CHECK(!safe.precisionReady());
  advance(safe,39,true);CHECK(!safe.evades&&safe.shield==62);
  auto early=setup(palm,.42f);CHECK(!early.precisionReady());
  advance(early,60,true);CHECK(!early.evades&&early.ammo==7);
  auto cancelled=hit;advance(cancelled,1,true);cancelled.overcharge();
  advance(cancelled,43);CHECK(!cancelled.evades&&cancelled.ammo==7);
  auto reload=hit;reload.ammo=0;reload.load=reload.clock+1;reload.shield=98;
  advance(reload,39,true);CHECK(reload.shield==100&&reload.ammo==40&&!reload.load);
  auto reward=hit;advance(reward,39,true);
  CHECK(reward.evades==1&&reward.ammo==40&&reward.shield==74&&reward.cd>3);
  if(!palm){
   int found=0;
   requiem(reward,[&](Piece p){if(p.id>=courtFX+53&&p.id<=courtFX+63&&p.tint==Ice)++found;});
   CHECK(found==11);
  }
  advance(reward,120,true);CHECK(reward.evades==1&&reward.shield==74);
  bool gone=true;
  requiem(reward,[&](Piece p){if(p.id>=courtFX+53)gone=false;});
  CHECK(gone);
  for(int degrees=0;degrees<360;degrees+=5){
   for(float x:{-26.f,0.f,26.f})for(float z:{45.6f,60.f,84.f}){
    auto g=setup(palm,1.5f);g.phase=2;g.p={x,0,z};g.mark=g.p;g.sweepX=x;
    g.yaw=degrees*.01745329252f;
    int key=g.exitKey();Input in;
    in.side=key==0?1.f:key==1?-1.f:0.f;
    in.forward=key==2?1.f:key==3?-1.f:0.f;
    for(int i=0;i<156;i++)g.step(in);
    if(g.threatened()||g.shield!=62)std::printf("palm %d yaw %d from %.2f %.2f key %d to %.2f %.2f hp %d\n",mode,degrees,x,z,key,g.p.x,g.p.z,g.shield);
    CHECK(!g.threatened()&&g.shield==62);
   }
  }
 }
 auto dual=setup(true,.87f);dual.mark.x=-2;dual.yaw=.08f;dual.wave=24;
 CHECK(dual.jumpAlert()&&dual.exitKey()==1&&!dual.precisionReady());
 dual.waveHit=true;CHECK(!dual.jumpAlert());
 std::puts("PASS 1296 arena exits, timing, cooldown, cancellation, reload, reward, wave and sweep FX");
}
