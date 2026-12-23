#include "../Source/SunkenUE/Chronicle.h"
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <initializer_list>
using namespace Dive;
#define CHECK(v) do{if(!(v)){std::printf("FAIL at %d t=%.2f %s\n",__LINE__,t,#v);return 1;}}while(false)
int main(){
 float t=0;
 Chronicle track;
 track.start(Chronicle::Threshold);
 CHECK(track.length()==20);
 float speed=0,prev=0;
 V wrist[2]{};

 for(int i=0;i<=2400;i++){
  t=i/120.f;track.time=t;
  auto shot=track.frame();
  CHECK((shot.look-shot.eye).len()>10&&shot.lens>=40&&shot.lens<=115);
  Game g;g.startBoss();
  g.clock=t*.2705f;g.prologue=t;
  CHECK(g.rise()>=prev&&g.rise()<=1.0001f);
  prev=g.rise();
  bool finite=true;
  V pos[144]{};
  bool seen[144]{};
  bool mounted[203]{};
  int shells=0;
  scene(g,[&](Piece part){
   if(part.id>=144||part.id<0||seen[part.id]){finite=false;return;}
   seen[part.id]=true;
   Piece anchor=part;
   if(part.shape==Fan){anchor.shape=Quill;anchor.id=part.id-99+172;}
   Piece shell=attire(anchor);
   if(shell.id>=0){
    if(shell.id>=203||mounted[shell.id]||shell.shape<TideHelm||shell.shape>=Count||
       (shell.pos-anchor.pos).len()>.0001f||(shell.rotation-anchor.rotation).len()>.0001f||
       std::abs(shell.scale.len()-anchor.scale.len())>.0001f)finite=false;
    else mounted[shell.id]=true;
    if(shell.shape==ConchGuard&&((shell.scale.x<0)!=(anchor.id==60)))finite=false;
    shells++;
   }
   if(part.id==59&&part.shape!=MoonComb)finite=false;
   pos[part.id]=part.pos;
   if(!std::isfinite(part.pos.len()+part.rotation.len()+part.scale.len()))finite=false;
  });
  CHECK(finite&&seen[0]&&seen[57]&&seen[58]&&seen[99]&&seen[100]);
  CHECK(shells==12&&mounted[171]);
  for(int id=192;id<=202;id++)CHECK(mounted[id]);
  if(t<=16.38f)CHECK(!seen[1]);
  if(t>=17)CHECK(seen[1]);
  for(int j=0;j<2;++j){
   CHECK(std::abs((pos[60+j]-pos[125+j]).len()-1.83f*Game::titan)<.001f);
   if(i)speed=std::max(speed,(pos[136+j]-wrist[j]).len()*120);
   wrist[j]=pos[136+j];
   if(t>9.5f&&t<11.21f)CHECK((wrist[j]-V{j?20.f:-20.f,4.1f,92}).len()<.016f);
  }

 }
 CHECK(speed<125);
 for(float base:{0.f,167.98f}){
  Game live;live.clock=base;live.startBoss();
  auto before=live.boss;
  live.finishEntry();
  CHECK(!live.rising()&&live.phase==0&&live.boss==before&&live.nextWave-live.clock>1.5f);
  CHECK(live.pitch==.35f&&live.yaw==0&&live.ground);
  CHECK(live.usable(5)&&live.usable(6));
 }
 std::printf("PASS 2401 film poses, 28812 armor attachments, both hand anchors, moving camera, hand-off and skip. Peak wrist speed %.1f m/s.\n",speed);
}
