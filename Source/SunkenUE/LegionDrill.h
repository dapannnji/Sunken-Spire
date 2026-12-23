#pragma once
#include "LegionRig.h"
namespace Dive {
// Four five-second shots driven by the same game simulation as the campaign.
inline Game drill(int shot,int frame){
 Game g;g.clock=4;g.subtitle=0;g.immune=100;
 for(auto& e:g.guards)e={};
 auto add=[&](int i,Role type,float side,float distance){
  auto& e=g.guards[i];
  e={g.p+V{side,1.46f,distance},112,g.clock+1,true};e.capacity=112;e.role=type;
  g.deploy(i);
 };
 if(shot==0)add(0,Role::Scout,1.7f,11.24f);
 if(shot==1)add(0,Role::Shield,-.6f,9.04f);
 if(shot==2)add(0,Role::Shield,0,6.2f);
 if(shot==3){add(0,Role::Scout,-3.4f,8.2f);add(1,Role::Shield,1.7f,7.13f);}
 if(shot==2)g.equip(2);
 for(int k=0;k<frame*6;k++){
  g.clock+=1.f/120;
  if(shot==3&&k>=292&&k<402)g.p.x+=.046f;
  g.enemies(1.f/120);
  if(shot==2&&(k==102||k==167||k==254||k==353)){
   const V ray=(g.guards[0].p-g.eye()).unit();
   g.yaw=std::atan2(ray.x,ray.z);g.pitch=std::asin(ray.y);
   g.shoot();
  }
 }
 V view=g.guards[0].p;
 if(shot==3)view=(view+g.guards[1].p)*.5f;
 const V look=view-g.eye();
 g.yaw=std::atan2(look.x,look.z);
 g.pitch=std::asin(limit((look.y-(shot==2?0.f:.23f))/limit(look.len(),.4f,60),-1,1));
 return g;
}
}
