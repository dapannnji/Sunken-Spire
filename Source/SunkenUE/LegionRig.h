#pragma once
#include "DiveScene.h"
namespace Dive {
inline V cross3(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
struct LimbChain {Joint upper,lower;V end;};
// Equal-length two-bone IK. Bind axis is -Y. Project the bend pole into
// the plane perpendicular to the desired wrist/ankle direction.
inline LimbChain solveLimb(V root,V target,V pole,V side,float length){
 V delta=target-root;
 if(delta.len()<.0001f)delta={0,-.01f,0};
 const V axis=delta.unit();
 const float half=limit(delta.len()*.5f,.002f,length-.00005f);
 V bend=pole-axis*pole.dot(axis);
 if(bend.len()<.001f)bend=cross3(axis,std::abs(axis.x)<.91f?V{1,0,0}:V{0,0,1});
 const V joint=root+axis*half+bend.unit()*sqrt(length*length-half*half);
 const V end=root+axis*(2*half);
 auto align=[&](V from,V to){
  V up=(from-to).unit(),forward=cross3(side,up);
  if(forward.len()<.001f)forward=cross3(V{0,0,1},up);
  forward=forward.unit();
  return Joint{from,cross3(up,forward),up,forward};
 };
 return {align(root,joint),align(joint,end),end};
}
constexpr int legionStride=21;
template<class Sink> void legion(const Game& g,int start,Sink emit){
 const float t=g.clock;
 for(int i=0;i<6;i++){
  const auto& e=g.guards[i];const auto& b=e.body;
  if(!b.active||(!e.awake&&e.fall<=t))continue;
  const int slot=start+legionStride*i;
  const bool heavy=e.role==Role::Shield;
  const float death=e.life?0:limit(1-(e.fall-t)/.65f,0,1);
  const float fade=1-Game::ease01((death-.65f)/.35f);
  if(fade<.001f)continue;
  const float run=limit(b.velocity.len()*.244f,0,1);
  const float cycle=(b.nextFoot?1.f:-1.f)*cos(3.141593f*b.u)*run;
  const float sway=.023f*sin(t*3.1f+i);
  const float prep=b.armed?Game::ease01((t-b.warningAt)/g.windup(i)):0;
  const float time=t-b.slash;
  const float cut=(b.armed?Game::ease01(1-(e.next-t)/.18f):1-Game::ease01((time-.083f)/.48f));
  const float wind=prep*(1-cut);
  const float lurch=Game::ease01(death*1.4f);
  const float hit=limit((e.hurt-t)*8,0,1);
  const float recoil=sin(hit*3.141593f)*.085f+.195f*sin(limit((t-e.stumble)/.4f,0,1)*3.141593f);
  const V side=Game::lateral(b.bearing),front=Game::facing(b.bearing);
  const V org=Game::floorVec(e.p);
  Joint root{org,side,{0,1,0},front*(-1)};
  const float lift=Game::ease01(b.lift);
  const V hips=root.point({cycle*.043f,.999f-.052f*run-.046f*std::abs(cycle)-.11f*wind-.59f*lurch,-.138f*cut});
  Joint waist{hips,root.side,root.up,root.front};
  Joint spine=waist.child({},{-.19f*run+.18f*wind-.31f*cut+recoil-.98f*lurch,
    -.15f*cycle-.42f*wind+.47f*cut,.08f*cycle+.24f*lurch});
  const Joint chest=spine.child({0,.46f+sway*.4f,0},{});
  auto add=[&](int id,Shape mesh,Joint bone,float scale=1.f,Tint hue=Original){
   emit(Piece{slot+id,mesh,org+(bone.p-org)*fade,one*(scale*fade),bone.angles(),hue});
  };
  add(0,LegGirdle,waist.child({},{0,.17f*cycle,0}));
  add(1,heavy?PhalanxHull:RacerHull,chest,heavy?1.065f:1.f,hit>.52f?Frost:Original);
  add(2,heavy?PhalanxHelm:RacerHelm,chest.child({0,.477f,-.034f},
    {.075f+run*.16f+.088f*recoil,.12f*cycle+.32f*wind-.39f*cut,-.06f*cycle}));
  for(int j=0;j<2;j++){
   const int leg=3+j*3,arm=9+j*4;
   const float s=j?1.f:-1.f;
   const V ankle=b.sole[j]+V{0,.157f,0};
   const auto foot=solveLimb(waist.point({s*.158f,0,0}),ankle,
     front+side*(s*.32f),side,.54f);
   add(leg,Cuisse,foot.upper);add(leg+1,Greave,foot.lower);
   add(leg+2,Sabaton,Joint{foot.end,side,{0,1,0},root.front}.child({},{-b.sole[j].y*1.8f,s*.072f,0}));
   const Joint shoulder=chest.child({s*(heavy?.424f:.381f),.119f,0},{});
   const V swing={s*.14f,-.56f+.078f*run,-.233f+s*cycle*.287f};
   V goal=swing;
   if(j&&heavy&&!e.stripped())goal=swing*(1-lift)+V{-.339f,-.119f,-.566f}*lift;
   if(!j)goal=swing*(1-wind-cut)+V{-.264f,.527f,.14f}*wind+V{.201f,-.094f,-.739f}*cut;
   const auto hand=solveLimb(shoulder.p,shoulder.point(goal),
     side*(s*.69f)+root.front*.65f+V{0,-.45f,0},side,.40f);
   add(arm,Rerebrace,hand.upper);add(arm+1,Cestus,hand.lower);
   add(arm+2,Mantlet,shoulder.child({},{0,.31f*s,-.19f*s}),heavy?1.21f:.91f);
   const Joint fist{hand.end,side,{0,1,0},root.front};
   if(!j)add(arm+3,Falx,fist.child({},{1.16f+.19f*cycle-1.91f*wind+.42f*cut,.23f*wind,
      .57f+.34f*wind-.77f*cut}));
   else if(!heavy)add(arm+3,DuelKnife,fist.child({},{1.12f-.21f*cycle,0,-.53f}));
   else if(!e.stripped())add(arm+3,Targe,fist.child({0,0,-.12f},{-.14f*(1-lift),.99f*(1-lift),-.2f*(1-lift)}));
   else if(t-e.fracture<.54f){
    const float a=(t-e.fracture)/.54f;
    Joint broken{e.breakOrigin,side,{0,1,0},root.front};
    add(arm+3,Targe,broken.child({.08f+1.54f*a,.72f*a-2.1f*a*a,-.56f},{a*4,a*2,a*3}),1-.94f*a);
   }
  }
  if(!e.life)continue;
  if(b.armed){
   add(17,ShieldWake,root.child({0,.058f,0},{}),1,Red);
   add(18,Ring,root.child({0,1.46f,-.41f},{0,0,t*4}),.33f+.056f*(1-prep),Amber);
  }
  const float ratio=float(e.life)/(e.capacity>0?e.capacity:e.life);
  const float yaw=std::atan2(g.p.x-e.p.x,e.p.z-g.p.z);
  emit(Piece{slot+19,Box,org+V{0,2.53f,0},{1.25f*ratio,.056f,.04f},{0,yaw,0},g.braced(i)?Ice:b.armed?Amber:Red});
 }
}
// Independent rotating cowl with role-specific lens housings, aligned to each airborne chassis.
inline Piece cowl(Piece p,int start,float t){
 if(p.id<21||p.id>41||(p.id-21)%4)return {-1,Box,{},{},{},Original};
 switch(p.shape){
  case Harrier:p.shape=HunterArray;break;
  case Cantor:p.shape=SpindleArray;break;
  case Drone:p.shape=ScoutArray;break;
  case Bastion:case Marshal:p.shape=TowerArray;break;
  default:return {-1,Box,{},{},{},Original};
 }
 p.id=start+legionStride*((p.id-21)/4)+20;
 p.rotation.z+=.15f*sin(t*2.4f+p.id)+(p.shape==SpindleArray?t*1.16f:0.f);
 p.tint=Original;return p;
}
}
