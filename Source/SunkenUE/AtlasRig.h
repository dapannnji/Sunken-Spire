#pragma once
#include "DiveSim.h"
namespace Dive {
// X right, Y up, Z down the causeway. Local joints use the same rotation order as Place.
struct Joint {
 V p,side{1,0,0},up{0,1,0},front{0,0,1};
 V rotate(V a)const{return side*a.x+up*a.y+front*a.z;}
 V point(V a)const{return p+rotate(a);}
 Joint child(V anchor,V angles)const{
  float a=cos(angles.x),b=sin(angles.x),c=cos(angles.y),d=sin(angles.y),e=cos(angles.z),f=sin(angles.z);
  return {point(anchor),rotate({c*e+d*b*f,a*f,d*e-c*b*f}),
   rotate({d*b*e-c*f,a*e,-d*f-c*b*e}),rotate({-d*a,b,c*a})};
 }
 V angles()const{
  return {std::atan2(front.y,sqrt(front.x*front.x+front.z*front.z)),std::atan2(-front.x,front.z),std::atan2(side.y,up.y)};
 }
};
struct ArmPose {
 Joint upper,lower,palm,base,tips;
};
inline ArmPose solveArm(V shoulder,float s,float k,float pitch,float roll,float curl,
                        float lift,float sweep,float release,float clock,float brace=0){
 const Joint root{shoulder};
 const float delay=sin(clock*1.38f+s);
 const float grip=limit(.19f+.12f*delay+.72f*lift+.52f*sweep-.38f*release,0,1);
 ArmPose a;
 a.upper=root.child({},{pitch,0,roll});
 // Offset the forearm against the upper arm, retaining some momentum in the wrist.
 // Counter-rotate at the elbow before pitching. Otherwise the raised upper arm
 // swings the forearm sideways and largely cancels the wind-up.
 const auto swivel=a.upper.child({0,-1.83f*k,0},{0,0,-roll});
 a.lower=swivel.child({},{curl-pitch,-s*(.12f+.10f*sweep)*(1-brace),s*(.17f+.06f*delay)*(1-brace)});
 a.palm=a.lower.child({0,-1.48f*k,0},{(-.06f-.18f*lift+.18f*release)*(1-brace)+(-1.18f-curl)*brace,s*(.12f*delay-.23f*sweep),s*.14f*delay});
 a.base=a.palm.child({0,-.62f*k,0},{.17f+.62f*grip+.42f*brace,0,s*.055f});
 a.tips=a.base.child({0,-.432f*k,0},{.19f+1.15f*grip,0,0});
 return a;
}
// Linear blend skinning between adjacent links. The shoulder is pinned, the hem trails the turn.
struct Sash {
 static constexpr int links=6;
 Joint bones[links+1];
 static constexpr float step=4.85f;
 Sash(V shoulder,float s,float t,float force){
  bones[0]=Joint{shoulder}.child({},{.16f,0,s*(.36f+.14f*force)});
  for(int i=1;i<=links;i++){
   float wave=sin(1.42f*t-i*.71f+s*.51f);
   bones[i]=bones[i-1].child({0,-step,0},{.055f*wave+.028f*force,.065f*s*wave,s*(.072f*wave+.022f*force)});
  }
 }
 V skin(float u,float along)const{
  float f=limit(along*links,0,links);
  int b=int(f);if(b==links)b--;
  float mix=f-b;
  float r=(1-.19f*along)*(u*4.45f);
  float z=.39f*cos(u*9.42f+.61f*along)+.96f*u*u;
  V a=bones[b].point({r,-mix*step,z});
  V c=bones[b+1].point({r,(1-mix)*step,z});
  return a*(1-mix)+c*mix;
 }
};
}

