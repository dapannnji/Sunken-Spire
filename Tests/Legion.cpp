#include "../Source/SunkenUE/LegionDrill.h"
#include "../Source/SunkenUE/DivePlayback.h"
#include <cstdio>
#include <cmath>
using namespace Dive;
#define CHECK(q) do{if(!(q)){std::printf("FAIL %d %s\n",__LINE__,#q);return 1;}}while(false)
static void advance(Game& g,int n){while(n--){g.clock+=1.f/120;g.enemies(1.f/120);}}
int main(){
 Game g=drill(1,0);
 auto& e=g.guards[0];
 g.immune=0;advance(g,115);
 CHECK(g.braced(0)&&e.body.lift>.99f);
 const V old=g.p;g.p=e.p+V{0,0,3};CHECK(!g.braced(0));g.p=old;
 const auto sight=(e.p-g.eye()).unit();g.yaw=std::atan2(sight.x,sight.z);g.pitch=std::asin(sight.y);
 g.shoot();CHECK(e.life==107&&g.platedHit);
 g.weapon=2;g.clock+=.14f;g.shoot();CHECK(e.life==72&&!g.platedHit);
 g.clock+=.38f;g.shoot();CHECK(e.stripped()&&!g.braced(0));
 for(int action=0;action<=5;action++){
  Game a=drill(0,0);a.immune=0;auto& u=a.guards[0];
  int tick=0;while(!u.body.armed&&tick++<1000)advance(a,1);
  CHECK(u.body.armed&&a.vulnerable(0));
  const float facing=u.body.bearing;
  if(action==1)a.p=a.p+Game::lateral(facing)*3.5f;
  if(action==2)a.p.y=1.25f;
  if(action==3)a.cd=3.91f;
  if(action==4){
   V look=(u.p-a.eye()).unit();a.yaw=std::atan2(look.x,look.z);a.pitch=std::asin(look.y);
   a.shoot();CHECK(!u.body.armed&&a.weakHit==a.clock);
  }
  if(action==5)a.p=u.p+Game::lateral(facing)*1.8f;
  advance(a,83);
  CHECK(a.shield==(action?100:86));
  if(action!=4){CHECK(u.body.slash>0);CHECK(std::abs(u.body.bearing-facing)<.001f);}
 }
 bool ok=true;int grounded=0,steps=0,guards=0,attacks=0,moving=0,peak=0;
 for(int shot=0;shot<4;shot++){
  for(int f=0;f<100;f++){
   const auto a=drill(shot,f);
   const auto& b=a.guards[0];
   if(f%10==0)std::printf("frame %d distance %.2f armed %d, delta %.2f, hp %d\n",shot*100+f,(a.p-b.p).len(),int(b.body.armed),a.clock-b.body.slash,b.life);
   bool used[6*legionStride]={};
   legion(a,0,[&](Piece v){
    if(v.id<0||v.id>=6*legionStride||used[v.id]||!std::isfinite(v.pos.len()+v.rotation.len())||v.scale.y<=0)ok=false;
    else used[v.id]=true;
   });
   int armed=0;for(const auto& u:a.guards)if(u.life&&u.body.armed)armed++;
   CHECK(armed<=1);
  }
 }
 CHECK(ok);
 int result=playback([&](const Game& a){
  bool seen[6*legionStride]={};int count=0;
  legion(a,0,[&](Piece v){
   if(v.id<0||v.id>=6*legionStride||seen[v.id]||!std::isfinite(v.pos.len()+v.rotation.len()))ok=false;
   else seen[v.id]=true;
   count++;
  });
  peak=count>peak?count:peak;
  for(int i=0;i<6;i++){
   const auto& u=a.guards[i];const auto& b=u.body;
   if(!b.active||!u.life)continue;
   if(!seen[i*legionStride]||a.stage==1||a.storm()||std::abs(u.p.y-1.46f)>.001f)ok=false;
   if(b.sole[0].y>.001f&&b.sole[1].y>.001f)ok=false;
   if(std::abs(b.sole[1-b.nextFoot].y)>.001f)ok=false;
   grounded++;steps+=(a.clock-b.lastStep<.05f);guards+=a.braced(i);attacks+=b.armed;moving+=b.velocity.len()>3;
  }
 });
 CHECK(!result&&ok&&grounded&&steps&&guards&&attacks&&moving);
 std::printf("PASS %d floor samples %d steps %d guards %d warnings %d running frames, peak %d pieces\n",grounded,steps,guards,attacks,moving,peak);
}
