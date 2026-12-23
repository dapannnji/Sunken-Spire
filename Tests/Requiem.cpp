#include "../Source/SunkenUE/Requiem.h"
#include "../Source/SunkenUE/DivePlayback.h"
#include "../Source/SunkenUE/Chronicle.h"
#include <cstdio>
#include <cmath>
using namespace Dive;
#define CHECK(q) do{if(!(q)){std::printf("FAIL %d: %s\n",__LINE__,#q);return 1;}}while(false)
static Game arena(){
 Game g;g.startBoss();g.finishEntry();g.clock=10;
 g.nextMark=g.nextSweep=g.nextWave=1000;return g;
}
static Piece sample(const Game& g,int id){
 Piece out{-1,Box,{},{},{},Original};
 requiem(g,[&](Piece p){if(p.id==courtFX+id)out=p;});
 return out;
}
int main(){
 Game g=arena();g.nextMark=g.clock;g.phase=1;g.nextSweep=g.clock;g.step({});
 CHECK(g.warning>0&&!g.sweep&&g.insidePalm());
 V target=g.mark;auto dodge=g;Input right;right.side=1;
 for(int n=0;n<196;n++){
  g.step({});dodge.step(right);
  CHECK((dodge.mark-target).len()<.001f);
 }
 CHECK(g.shield==70&&dodge.shield==100&&!g.warning&&!dodge.warning);
 CHECK(sample(dodge,30).pos.y<.06f&&sample(dodge,36).shape==ShockSeal);
 for(int n=0;n<87;n++)g.step({});
 CHECK(g.shield==70&&g.sweep>0);
 Game pulse=arena();pulse.phase=3;pulse.fragments=12;pulse.boss=404;
 pulse.shield=70;pulse.regen=1000;pulse.strike();
 CHECK(pulse.pulseAt>pulse.clock&&pulse.boss==393&&!pulse.warning&&!pulse.sweep&&!pulse.wave);
 auto jump=pulse;
 for(int i=0;i<230;i++){
  Input key;key.jump=i==176;
  pulse.step({});jump.step(key);
 }
 CHECK(pulse.shield==42&&!pulse.clearedPulse&&jump.shield==84&&jump.clearedPulse);
 CHECK(!pulse.pulseAt&&pulse.lastPulse>11&&sample(pulse,50).shape==Ring);
 pulse.boss=204;pulse.strike();CHECK(pulse.pulseAt>0);
 pulse.boss=1;pulse.strike();CHECK(!pulse.alive()&&!pulse.pulseAt);
 auto before=pulse.dead;
 for(int n=0;n<1441;n++){
  pulse.clock=before+n/120.f;auto v=lastView(pulse);
  CHECK((v.look-v.eye).len()>8&&v.lens>=60&&v.lens<=95);
  CHECK(pulse.dead==before);
  if(n==610)CHECK(pulse.detonation()==1);
 }
 Chronicle story;CHECK(story.transition(pulse)==Chronicle::Dawn);
 bool valid=true;int pulses=0,slams=0,peak=0;float prev=-1;
 int code=playback([&](const Game& f){
  if(f.stage!=2)return;
  if(f.lastPulse>prev){prev=f.lastPulse;pulses++;if(!f.clearedPulse)valid=false;}
  if(f.clock-f.lastSlam>=0&&f.clock-f.lastSlam<.05f)slams++;
  bool taken[requiemEnd]={};int n=0;
  requiem(f,[&](Piece p){
   if(p.id<courtFX||p.id>=requiemEnd||taken[p.id]||!std::isfinite(p.pos.len()+p.scale.len()+p.rotation.len()))valid=false;
   else taken[p.id]=true;
   ++n;
  });
  if(n>peak)peak=n;
  for(int j=0;j<3;j++){
   Piece shell{j==2?192:193+j,RibMantle,{0,0,1},one,{},Original};
   auto id=peel(f,shell).id;
   if((f.phase<=j&&id<0)||(f.phase>j&&f.clock-f.rupture[j]>3&&id>=0))valid=false;
  }
 });
 std::printf("Replay %d pulses, %d slams, %d peak extra pieces\n",pulses,slams,peak);
 CHECK(code==0&&valid&&pulses==2&&slams>2);
 std::puts("PASS locked palm, dodge, pulse, jumps, armor stages, death camera and handoff");
}
