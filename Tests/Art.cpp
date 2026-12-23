#include "../Source/SunkenUE/DiveScene.h"
#include <algorithm>
#include <cstdio>
#include <fstream>
#include <string>

#define VERIFY(v) do{if(!(v)){std::printf("Error at line %d: %s\n",__LINE__,#v);return 1;}}while(false)
using namespace Dive;
static Piece piece(const Game& g,int id){
 Piece part={-1,Box,{},{},{},Original};
 scene(g,[&](Piece p){if(p.id==id)part=p;});
 return part;
}
int main(){
 int total=0,plates=0;
 for(int index=0;index<Count;index++){
  std::ifstream f(std::string("Content/Spire/")+names[index]+".spm",std::ios::binary);
  VERIFY(f.good());
  int count=0;
  float span=0,reach=0;
  int channelVertices=0;
  int floorSamples=0;
  const bool hall=index==Court||index==RelayVault||index==SunVault;
  const int room=index==Court?0:index==RelayVault?1:2;
  float v[27];
  while(f.read((char*)v,sizeof v)){
   for(float x:v)VERIFY(std::isfinite(x));
   for(int i=0;i<27;i+=9){
    float n=V{v[i+3],v[i+4],v[i+5]}.len();
    VERIFY(n>.97f&&n<1.03f);
    if(hall){
     float h=v[i+1],along=-v[i+2]+134.5f-24.f*room;
     if(std::abs(v[i])<10.9f&&std::abs(along)<11.8f){
      VERIFY(h<.15f||h>2.95f);
      if(std::abs(h)<.001f&&v[i+4]>.96f)floorSamples++;
     }
    }
    if(relief(index)){
     const float side=std::abs(v[i]),alt=v[i+1],along=-v[i+2];
     if(index<=EmberHall)VERIFY(side>10.9f||alt<.15f||alt>5.9f);
     if(index==Jetty)VERIFY(side>=7.25f||alt<.15f);
     if(index==ReefArc||index==CitySpurs)VERIFY(side>9.f);
     if(index==Sanctum)VERIFY(side>26.6f||along>115.f||alt<.16f);
    }
    if(index==Skiff&&-v[i+2]>11&&std::abs(v[i])<4)VERIFY(v[i+1]<.25f);
    if(index>=Harbour&&index<=KingsReach)
     VERIFY(std::abs(v[i])>=9||v[i+1]<=-3||v[i+1]>=7);
    if(index==Sounder)VERIFY(std::abs(v[i+2])<21&&std::abs(v[i+1])<15);
    if(index==FloodDoor||index==Omen||index==Cascade)VERIFY(std::abs(v[i+2])<5);
    if(index==LightVeil)VERIFY(v[i+6]>=0&&v[i+6]<=1&&v[i+7]>=0&&v[i+7]<=1);
    if(index==Tide){
     VERIFY(v[i+4]>.99f&&std::abs(v[i+1])<.001f);
     span=std::max(span,std::abs(v[i]));
     reach=std::max(reach,std::abs(v[i+2]));
     if(std::abs(v[i])<15&&std::abs(v[i+2])<40)++channelVertices;
    }
   }
   count++;
  }
  VERIFY(f.eof()&&!f.gcount()&&count>0);
  if(regalia(index)||weathered(index)){
   std::ifstream ao(std::string("Content/Spire/")+names[index]+".ao",std::ios::binary);
   VERIFY(ao.good());
   int lo=255,hi=0;
   for(int j=0;j<3*count;j++){
    const int vtx=ao.get();
    VERIFY(vtx>=0);
    lo=std::min(lo,vtx);hi=std::max(hi,vtx);
   }
   VERIFY(ao.get()==EOF&&hi>160&&hi-lo>48);
  }
  if(hall){
   VERIFY(count<65000&&floorSamples>650);
   std::printf("Hall %d, %d triangles, %d level paving samples.\n",room+1,count,floorSamples);
  }
  if(index==LightVeil)VERIFY(count>0&&count<=32);
  if(index==Heart)VERIFY(count>=3000&&count<=5000);
  if(index==Sky)VERIFY(count<10000);
  if(index==Tide){
   // Cover the approach, arena and five trench sections without a dense horizon grid.
   VERIFY(span>120&&reach>172&&channelVertices>7000&&count<25000);
   std::printf("Water %.0f x %.0f m, %d channel vertices, %d triangles.\n",2*span,2*reach,channelVertices,count);
  }
  if(index>=TideHelm)plates+=count*(index>=ConchGuard?2:1);
  total+=count;
 }
 VERIFY(plates>0&&plates<90000);
 std::printf("Regent armor %d visible triangles including mirrored parts.\n",plates);
 Game g;
 VERIFY(piece(g,21).shape==Drone&&piece(g,128).shape==Iris);
 const auto idle=piece(g,22).rotation.z;
 g.guards[0].next=g.clock+.01f;
 VERIFY(std::abs(piece(g,22).rotation.z-idle)>.5f);
 g.sector(0,2);
 VERIFY(piece(g,21).shape==Marshal);
 g.startBoss();g.clock=6;
 VERIFY(piece(g,62).shape==Heart&&piece(g,127).shape==Orrery);
 // The pitch alone folds at 90 degrees. Compare normalized elbow-to-wrist vectors.
 auto forearm=[](const Game& frame){return (piece(frame,136).pos-piece(frame,125).pos).unit();};
 const V fore=forearm(g);
 const float wrist=piece(g,136).pos.y;
 g.mark={-5,0,51};g.warning=g.clock+.1f;
 float arc=std::acos(limit(fore.dot(forearm(g)),-1,1));
 std::printf("Forearm arc %.3f radians, wrist lift %.3f m\n",arc,piece(g,136).pos.y-wrist);
 VERIFY(arc>.75f&&piece(g,136).pos.y>wrist);
 for(int j=0;j<150;++j){
  g.clock=6+j*.03f;
  for(int i=0;i<2;i++){
   const auto arm=piece(g,60+i),hand=piece(g,125+i);
   const auto palm=piece(g,136+i),base=piece(g,138+i),tip=piece(g,140+i);
   VERIFY(palm.shape==Palm&&base.shape==Digits&&tip.shape==Claws);
   auto checkBone=[](Piece parent,Piece child,float offset){
    Joint basis=Joint{parent.pos}.child({},parent.rotation);
    return (basis.point({0,-offset*Game::titan,0})-child.pos).len()<.001f;
   };
   VERIFY(checkBone(arm,hand,1.83f)&&checkBone(hand,palm,1.48f));
   VERIFY(checkBone(palm,base,.62f)&&checkBone(base,tip,.432f));
   Sash cloth(arm.pos,i?1.f:-1.f,g.clock,sin(g.clock));
   VERIFY((cloth.skin(0,0)-arm.pos).len()<.6f);
   for(int y=0;y<26;y++){
    V a=cloth.skin(.6f,float(y)/26),b=cloth.skin(.6f,float(y+1)/26);
    VERIFY((b-a).len()>.85f&&(b-a).len()<1.36f);
   }
   VERIFY(hand.shape==Gauntlet&&std::abs((arm.pos-hand.pos).len()/Game::titan-1.83f)<.001f);
  }
  // The frontal body surface stays behind the centre of the exposed gem.
  VERIFY(piece(g,57).pos.z-piece(g,62).pos.z>Game::titan*.9f);
 }
 std::printf("PASS %d meshes, %d source triangles, wing charge, helm variants and 1200 joint connections and 7800 fabric spans.\n",int(Count),total);
}
