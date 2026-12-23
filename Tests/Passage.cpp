#include "../Source/SunkenUE/DiveScene.h"
#include <algorithm>
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>
using namespace Dive;
#define CHECK(v) do{if(!(v)){std::printf("FAIL line %d: %s\n",__LINE__,#v);return 1;}}while(false)
struct Face {V a,b,c;};
static std::vector<Face> meshes[Count];
static V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static bool blocks(const Face& f,V origin,V ray){
 V ab=f.b-f.a,ac=f.c-f.a,h=cross(ray,ac),s=origin-f.a;
 float det=ab.dot(h);
 if(std::abs(det)<1e-6f)return false;
 float u=s.dot(h)/det;
 if(u<0||u>1)return false;
 V q=cross(s,ab);
 float v=ray.dot(q)/det,t=ac.dot(q)/det;
 return v>=0&&u+v<=1&&t>.0001f&&t<.9999f;
}
static int rays=0,blocked=0;
static void sight(const Game& g,V from,V to){
 ++rays;
 auto ray=[&](Piece p){
  for(const Face& f:meshes[p.shape]){
   if(!blocks(f,from-p.pos,to-from))continue;
   if(++blocked<=5)std::printf("%s at %.1fs: %.1f %.1f %.1f -> %.1f %.1f %.1f\n",
    names[p.shape],g.voyage,from.x,from.y,from.z,to.x,to.y,to.z);
   break;
  }
 };
 scene(g,[&](Piece p){ray(p);dressRoute(g,p,ray);});
}
int main(){
 // Cast against exported scenery in local space. Do not do this per frame in the game.
 for(auto shape:{Outbound,Inbound,Skiff,Temple,Court,Harbour,LostCity,DeepRift,KingsReach,ChartRoom,Jetty,ReefArc,CitySpurs}){
  std::ifstream file(std::string("Content/Spire/")+names[shape]+".spm",std::ios::binary);
  CHECK(file.good());
  float v[27];
  while(file.read((char*)v,sizeof v)){
   Face f{{v[0],v[1],-v[2]},{v[9],v[10],-v[11]},{v[18],v[19],-v[20]}};
   if(std::min({f.a.x,f.b.x,f.c.x})>7.2f||std::max({f.a.x,f.b.x,f.c.x})< -7.2f||
      std::min({f.a.y,f.b.y,f.c.y})>6.5f||std::max({f.a.y,f.b.y,f.c.y})<.12f)continue;
   meshes[shape].push_back(f);
  }
 }
 Game g;g.sector(1,0);g.home();
 Input w;w.forward=1;
 for(int i=0;i<480;i++){
  g.step(w);CHECK(g.ground&&g.p.y==0&&g.room==0);
 }
 CHECK(g.needsPad()&&g.revives==0&&g.p.z<g.baseZ()+Game::lip);
 for(int i=0;i<2;i++){
  g.p=g.plate();g.velocity={};g.immune=999;
  for(int j=0;j<950;j++)g.step({});
  CHECK(g.pad==i);
  g.p.x=0;const float held=g.progress;
  for(int j=0;j<60;j++)g.step({});
  CHECK(g.progress==held);
  g.p=g.plate();
  for(int j=0;j<16;j++)g.step({});
  CHECK(g.pad==i+1);
 }
 g.p.x=0;
 for(int i=0;i<300;i++){g.step(w);CHECK(g.ground&&g.revives==0);}
 CHECK(g.sailing());
 for(int room:{0,2})for(int checkpoint:{0,4}){
  g.sector(1,room);g.checkpoint=checkpoint;g.spawn();
  for(int n=checkpoint;n<= (checkpoint==4?4:3);n++){
   auto target=g.tile(n);
   for(float x:{-1.f,0.f,1.f}){
    V eye=target.center+V{x*(room==0?7.f:target.w*.45f),1.65f,0};
    for(auto e:g.guards)if(e.life)sight(g,eye,e.p);
   }
  }
 }
 g.sector(1,1);
 for(int tick=0;tick<=280;tick++){
  g.clock=90.f+tick*.25f;g.voyage=tick*.25f;g.spawn();
  // Sample the hunter on the downward strike and its return across all ferry segments.
  g.p={0,0,g.shipOrigin()+6.f};
  for(auto& e:g.guards)if(e.role==Role::Hunter)e.discharge=g.clock-(tick%12)*.117f;
  g.enemies(1.f/120);
  for(float x:{-7.1f,-5.f,0.f,5.f,7.1f})for(float z:{.1f,6.f,12.5f}){
   V eye{x,1.65f,g.shipOrigin()+z};
   for(auto e:g.guards)if(e.life)sight(g,eye,e.p);
  }
 }
 for(float x:{-1.9f,0.f,1.9f})for(float h:{.15f,.85f,1.65f})
  sight(g,{x,h,g.shipOrigin()-2},{x,h,g.shipOrigin()+3});
 std::printf("Walk, pause, recharge, boarding. %d sampled lines, %d obstructed.\n",rays,blocked);
 CHECK(!blocked);
}
