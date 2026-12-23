#include "../Source/SunkenUE/DivePlayback.h"
#include <cstdio>
using namespace Dive;
#define CHECK(x) do{if(!(x)){std::printf("FAIL %d: %s\n",__LINE__,#x);return 1;}}while(false)
static Piece part(const Game& g,int n){
 Piece out{-1,Box,{},{},{},Original};
 scene(g,[&](Piece p){if(p.id==n)out=p;});
 return out;
}
static Game target(Role type,int health,float next){
 Game g;g.clock=4;g.round=2;
 for(auto& e:g.guards)e={};
 auto& e=g.guards[0];
 e={g.eye()+V{0,.36f,5.3f},health,next,true};
 e.capacity=110;e.role=type;
 g.pitch=.068f;g.shoot();return g;
}
int main(){
 Game g;
 CHECK(g.left()==3&&!g.guards[0].flank);
 g.clock=4;g.round=2;g.spawn();
 CHECK(g.left()==5&&g.guards[0].flank==-1&&g.guards[3].flank==1);
 for(int i=0;i<285;i++){g.clock+=1.f/120;g.enemies(1.f/120);}
 CHECK(g.guards[0].p.x<-5&&g.guards[3].p.x>5&&g.threatSide(0)==-1);
 CHECK(g.guards[2].p.z>g.guards[1].p.z);
 g.yaw=-1.4f;CHECK(g.threatSide(0)==0);
 for(int i=0;i<3;i++){
  g.sector(1,i);
  for(auto& e:g.guards)CHECK(!e.flank&&e.attackLine.len()==0);
 }
 Game h=target(Role::Hunter,108,4.37f);
 auto& hunter=h.guards[0];
 float delayed=hunter.next;
 CHECK(hunter.delay>.25f&&delayed>4.62f);
 h.clock+=.14f;h.shoot();
 CHECK(hunter.next==delayed&&h.weakHit==h.clock);
 h.clock=delayed;h.enemies(1.f/120);
 CHECK(hunter.delay==0&&hunter.discharge==delayed);
 Game s=target(Role::Shield,58,6.2f);auto& plate=s.guards[0];
 CHECK(plate.life==53&&plate.stripped()&&!s.braced(0));
 s.clock+=.316f;
 CHECK(part(s,22).id==22&&part(s,23).id==23&&(part(s,22).pos-part(s,23).pos).len()>2.9f);
 s.guards[1]={plate.p+V{3,0,0},110,7,true};
 s.guards[1].role=Role::Weaver;s.mend(1);
 CHECK(plate.life==72&&plate.stripped()&&!s.braced(0));
 s.clock+=.5f;s.shoot();
 CHECK(plate.life==61&&part(s,22).id==-1&&part(s,23).id==-1);
 Game a=target(Role::Hunter,5,6.2f),b=target(Role::Shield,5,6.2f),c=target(Role::Weaver,5,6.2f);
 a.clock=b.clock=c.clock=4.29f;
 CHECK(part(a,21).rotation.z<-2&&part(b,21).pos.y<1.3f&&part(c,128).shape==Ring);
 CHECK(a.kills==1&&b.kills==1&&c.kills==1);
 a.clock=b.clock=c.clock=4.8f;
 CHECK(part(a,21).id<0&&part(b,21).id<0&&part(c,128).id<0);
 int flanks=0,broken=0,interrupted=0;bool valid=true;
 int result=playback([&](const Game& f){
  for(int i=0;i<6;i++){
   const auto& e=f.guards[i];if(!e.life)continue;
   if(e.flank&&f.stage==1)valid=false;
   if(!std::isfinite(e.p.len()))valid=false;
   if(e.flank&&(!f.stage?(std::abs(e.p.x)>9.21f||std::abs(e.p.z-f.center())>9.01f):
    (std::abs(e.p.x)>24.01f||e.p.z<46.99f||e.p.z>83.01f)))valid=false;
   if(f.threatSide(i))flanks++;
   if(e.stripped())broken++;
   if(e.delay)interrupted++;
  }
 });
 CHECK(!result&&valid&&flanks&&broken&&interrupted);
 std::printf("PASS paired flank, ferry exclusions, charge interruption, plate loss after repair, 3 defeat poses. Frames %d / %d / %d\n",flanks,broken,interrupted);
}
