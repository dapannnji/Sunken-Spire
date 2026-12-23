#pragma once
#include "DiveScene.h"
namespace Dive {
// Keep the extra meshes in fixed slots so no particle is allocated on impact.
inline constexpr int courtFX=reliefEnd,requiemEnd=courtFX+64;
inline float smooth(float t,float a,float b){return Game::ease01((t-a)/(b-a));}
struct LastView {V eye,look;float lens,blend;};
inline LastView lastView(const Game& g){
 float t=g.ending(),turn=smooth(t,1.3f,6.6f),wide=smooth(t,3.58f,6.9f);
 float settle=smooth(t,7.4f,11.67f),move=smooth(t,0,1.8f);
 V cam=V{-13,5,62}+V{23,6,5}*turn+V{0,-7,-16}*wide+V{-9,-1,7}*settle;
 V target=V{0,23,105}+V{0,6,0}*smooth(t,1.2f,3.8f)-V{0,25,0}*smooth(t,5.8f,9.4f);
 return {g.eye()*(1-move)+cam*move,target,81.f-15.f*smooth(t,1.7f,3.78f)+23.f*wide-12.f*settle,smooth(t,0,.94f)};
}
// Detach the decorative shell only. The skeletal arm remains connected.
inline Piece peel(const Game& g,Piece p){
 if(p.id<0||g.stage!=2)return p;
 int layer=-1;
 switch(p.id){
  case 193:case 195:layer=0;break;
  case 194:case 196:layer=1;break;
  case 192:case 201:case 202:layer=2;break;
  case 171:layer=3;break;
  default:return p;
 }
 if(layer<3&&g.phase<=layer)return p;
 if(layer==3&&g.alive())return p;
 const float t=layer==3?g.ending()-4.7f:g.clock-g.rupture[layer]-(p.id==195||p.id==196?.19f:0.f);
 if(t<=0)return p;
 if(t>=2.69f){p.id=-1;return p;}
 const float side=p.id==192||p.id==171?1.f:p.pos.x>=0?1.f:-1.f;
 p.pos=p.pos+V{side*(p.id==192?4:10)*t,6.2f*t-13.6f*t*t,-3*t};
 p.rotation=p.rotation+V{1.65f*t,.64f*side*t,side*1.07f*t};
 p.scale=p.scale*(1-.84f*smooth(t,1.46f,2.7f));
 return p;
}
template<class Sink>
void requiem(const Game& g,Sink emit){
 const float t=g.clock;
 auto put=[&](int slot,Shape shape,V at,V scale,V rotation,Tint color=Original){
  emit(Piece{courtFX+slot,shape,at,scale,rotation,color});
 };
 // Fractures travel from the left and right balconies to the last two bells.
 for(int i=0;i<6;i++){
  float s=i%2?1.f:-1.f;
  const int layer=i<4?i%2:2;
  const float age=g.phase>layer?t-g.rupture[layer]-.18f*(i/2):-1;
  V foot={s*(31.4f+3.7f*(i/2)),0,84.f+12*(i/2)};
  put(i,BellPlinth,foot,one,{});
  const float topple=smooth(age,.1f,1.82f);
  if(age<3.55f)put(6+i,BellFinial,foot+V{3.2f*s*topple,6-36*smooth(age,1.19f,3.4f),3*topple},
    one,{.24f*topple,.38f*s*topple,-s*(1.8f*topple+.041f*sin(27*age)*sin(rad*topple))});
  if(age>0&&age<2.6f){
   for(int j=0;j<3;j++){
    float a=age-.18f*j;
    if(a>0)put(12+i*3+j,Riven,foot+V{s*(3+j*1.4f)*a,7+j*3.f+(6-j)*a-10*a*a,(j-1)*5.f*a},
      one*(1.4f-.35f*j),{2*a,j+a,s*a});
   }
  }
 }
 if(g.rising()||g.prologue>=0)return;
 // The palm is a cast at the locked world position. Its underside meets the floor on the damage tick.
 const float hit=g.warning>0?t-g.warning:t-g.lastSlam;
 if(g.alive()&&hit>=-Game::palmWind&&hit<1.24f){
  float form=smooth(hit,-1.59f,-.96f),rebound=smooth(hit,.16f,.73f);
  const float drop=limit(1+hit/.54f,0,1);
  float height=14.3f*(1-drop*drop*drop)+rebound*8.1f;
  float size=form*(1-rebound);
  float side=g.mark.x>0?1.f:-1.f;
  // Never put a solid surface through the first-person camera on a missed dodge.
  V rel=g.p-g.mark;rel.y=0;
  size*=1-(1-smooth(rel.len(),3.6f,5.15f))*(1-smooth(height,2.6f,6.4f));
  V at={g.mark.x,height+.035f,g.mark.z};
  if(size>.004f){
   put(30,Covenant,at,{side*size,size,size},{});
   for(int j=0;j<4;j++){
    float length=j==0?.92f:j==1?1.08f:j==2?1.f:.79f;
    float angle=.63f*(1-smooth(hit,-.78f,-.07f))+.45f*rebound;
    put(31+j,Knuckle,at+V{side*(-1.32f+.88f*j),.69f,-.89f}*size,
       {size,size,size*length},{-angle,side*(j-1.5f)*.091f,0});
   }
   put(35,Ring,at+V{0,2.6f,2.13f}*size,one*(2.15f*size),{rad*.5f,0,0},Amber);
  }
  if(hit>=0){
   float fade=1-smooth(hit,.59f,1.24f);
   put(36,ShockSeal,g.mark,one*fade,{});
   if(hit<.48f)put(37,Ring,g.mark,{1+hit*14,1+hit*14,.32f},{rad*.5f,0,0},Amber);
   for(int i=0;i<8;i++){
    float a=i*2.4f,d=1.29f+hit*(3.1f+.72f*(i%3)),h=(6+i%4)*hit-12*hit*hit;
    if(h>0)put(38+i,Riven,g.mark+V{d*cos(a),h,d*sin(a)},one*(.29f+.13f*(i%3)),{hit*7,a,a+hit*5});
   }
  }
 }
 const V core=g.heart();
 if(g.pulseAt>0){
  const float c=g.charge();
  for(int j=0;j<3;j++)put(46+j,Ring,core+V{0,0,-3.f-j},one*(9.f+(1-c)*(6+j*3.7f)),
    {.22f*sin(t*3+j),.35f*cos(t*3+j),j+t},j==1?Amber:Ice);
  float r=4+35*(1-c);
  put(49,Ring,{0,.1f,65},{r,r,.65f},{rad*.5f,0,0},Amber);
 }
 float elapsed=t-g.lastPulse;
 if(elapsed>=0&&elapsed<.45f){
  for(int j=0;j<3;j++){
   float r=3+elapsed*105+j*4;
   put(50+j,Ring,{0,.21f,65},{r,r,.55f},{rad*.5f,0,0},Ice);
  }
 }
 // Reuse the finale slots while alive. Keep the impact below the camera.
 const float sweepAge=t-g.lastSweep;
 if(g.alive()&&sweepAge>=0&&sweepAge<.57f){
  const float fade=1-smooth(sweepAge,.09f,.57f);
  const float span=Game::sweepHalf*smooth(sweepAge,0,.22f);
  const auto hue=g.lastEvade==g.lastSweep?Ice:Amber;
  for(int j=0;j<2;j++){
   const float s=j?1.f:-1.f;
   put(53+j,Box,{g.sweepX+s*Game::sweepHalf,.12f,65},{.26f*fade,.22f*fade,39},{},hue);
   put(55+j,Box,{g.sweepX+s*span,.13f,65},{.56f*fade,.14f*fade,39},{},hue);
  }
  for(int j=0;j<7;j++){
   float x=g.sweepX+(j%2?1.f:-1.f)*span*.89f;
   put(57+j,Shard,{x,.1f+sin(sweepAge*5.5f)*(.55f+.12f*j),47.f+6*j},
       V{.09f,.55f,.09f}*fade,{sweepAge,.6f*j,cos(2.4f*j)*.48f},hue);
  }
 }
 if(!g.alive()){
  float age=g.ending()-3.89f;
  if(age>0&&age<3.52f)for(int i=0;i<10;i++){
   float a=i*2.39996f;
   float r=(7+2*(i%3))*age+2;
   put(53+i,Shard,core+V{cos(a)*r,sin(a)*r+7*age-6*age*age,-5*age+.24f*i},
      V{.56f,1.87f,.61f}*(1-smooth(age,2,3.52f)),{age*4,a,age*3+a},i%3?Ice:Amber);
  }
  float pool=g.ending()-7.37f;
  if(pool>0&&pool<4.56f)put(63,Ring,{0,-8.85f,107},{5+pool*12,5+pool*12,.51f},{rad*.5f,0,0},Ice);
 }
}
}
