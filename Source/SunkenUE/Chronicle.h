#pragma once
#include "DiveScene.h"
namespace Dive {
struct Chronicle {
 enum Scene {Free,Signal,Evacuation,Threshold,Dawn,Report};
 Scene id=Free;
 float time=0;
 bool practice=false;
 int chapter=0;
 void start(Scene s){id=s;time=0;}
 float length()const{
  switch(id){
   case Signal:return 11.f;
   case Evacuation:return 11.f;
   case Threshold:return 20.f;
   case Dawn:return 13.f;
   default:return 0;
  }
 }
 bool filming()const{return id!=Free&&id!=Report;}
 void advance(float dt,bool skip){
  if(!filming())return;
  time+=dt;
  if(skip||time>=length())start(id==Dawn?Report:Free);
 }
 Scene transition(const Game& g){
  if(id!=Free)return Free;
  if(!g.alive()&&g.clock-g.dead>=Game::finaleLength)return Dawn;
  if(g.stage>chapter){
   chapter=g.stage;
   if(!practice)return g.stage==1?Evacuation:Threshold;
  }
  return Free;
 }
 float u()const{return filming()?limit(time/length(),0,1):1;}
 static float ease(float x){x=limit(x,0,1);return x*x*(3-2*x);}
 float sunlight()const{return id==Report?1:id==Dawn?ease((time-1.6f)/6.4f):0;}
 const char* title()const{
  switch(id){
   case Signal:return "序章    /    最后一次点名";
   case Evacuation:return "黑匣子    /    三百年前";
   case Threshold:return "第七深度    /    深渊王座";
   case Dawn:return "终章    /    归航";
   default:return "";
  }
 }
 const char* caption(bool all)const{
  switch(id){
   case Signal:
    if(time<3.6f)return "领航员    /    那艘船已经失踪三百年了。今天，它又在点名。";
    if(time<7.1f)return "旧日通讯    /    ……第三百一十九号。听到请回答。";
    return "领航员    /    信号来自塔底。打开三道气闸，找到没能回家的人。";
   case Evacuation:
    if(time<3.5f)return "副官    /    三百一十八人已登船。舰长，我们还在等你。";
    if(time<7.1f)return "阿特拉斯    /    走！那东西正沿着桥，跟在你们后面。";
    return "副官    /    是舰长炸断了桥。他把自己留在了另一边。";
   case Threshold:
    if(time<3.f)return "领航员    /    闸门锁死了。";
    if(time<6.f)return "旧日通讯    /    打开裂口……接我回家……";
    if(time<9.f)return "阿特拉斯    /    别信那个声音。";
    if(time<13.f)return "阿特拉斯    /    它学会了用我的声音求救。";
    if(time<17.f)return "阿特拉斯    /    斩断锁链。别让它越过王座。";
    return "阿  特  拉  斯      /      初  代  守  望  者";
   case Dawn:
    if(time<4.f)return "领航员    /    裂口闭合了。第三百一十九号，收到请回答。";
    if(time<8.5f)return "阿特拉斯    /    到。";
    return all?"副官的留言    /    舰长，舷灯一直为你亮着。":"领航员    /    收到，舰长。我们带你的信标回家。";
   default:return "";
  }
 }
 struct Shot{V eye,look,beacon,ark;float lens=68,size=0,bank=0;};
 Shot frame()const{
  const float f=ease(u()),t=time;
  Shot s{};
  if(id==Report){
   // Keep the departing ship in the clear area to the right of the manifest.
   s.eye={0,5,60};s.look={-10,41,99};
   s.ark={2.4f,17,76};s.bank=-.12f;s.size=1.32f;
   s.beacon=s.ark+V{0,0,-1.43f};
  }else if(id==Signal){
   const float call=sin(3.14159f*u());
   s.eye={-2.3f+2.3f*f+1.85f*call,2.3f-.65f*f-.55f*call,-140.f-1.5f*f+2.4f*call};
   s.beacon={0,2.f+.15f*sin(t*1.8f)+1.1f*f,-136.f+10.f*f};
   s.look=s.beacon+V{.5f*(1-f),.44f*f,0};s.lens=49+38*f;
  }else if(id==Evacuation){
   float flight=ease((t-1.5f)/9.5f);
   const float shock=ease((t-7.08f)/.64f)*(1-ease((t-7.72f)/2.9f));
   s.eye={-3.f+3*f,3.4f+1.2f*f+.87f*shock,-72.f+6.5f*f-1.8f*shock};
   s.ark={2.f+3*sin(4*flight),5.9f+15.f*flight,-59.f+42.f*flight};
   s.beacon=s.ark+V{0,0,-1.74f};s.size=1.72f;s.bank=-.23f*sin(7*flight);
   s.look=s.ark+V{0,-1.2f-17.f*ease((t-7.1f)/3.9f),0};s.lens=66+11*f;
  }else if(id==Threshold){
   if(t<3){
    float q=ease(t/3);
    s.eye={-8+9*q,5-2*q,63+5*q};s.look={0,12,37};s.lens=72-9*q;
   }else if(t<6){
    float q=ease((t-3)/3);
    s.eye={-21+11*q,9-7*q,50};s.look={8,32-21*q,108};s.lens=101-23*q;
   }else if(t<9){
    float q=ease((t-6)/3);
    s.eye={-4+7*q,3.1f,77+3*q};s.look={0,5+5*q,104};s.lens=66-24*q;
   }else if(t<11.9f){
    float q=ease((t-9)/2.9f);
    s.eye={-10-6*q,10.5f-4*q,73+2*q};s.look={-20+2*q,3.8f+1.86f*q,90};s.lens=65+14*q;
   }else if(t<15.3f){
    float q=ease((t-11.9f)/3.4f);
    s.eye={13-11*q,1.4f,67-15*q};s.look={0,13+19*q,102};s.lens=82+13*q;
   }else if(t<17.86f){
    // Follow the rising right arm before pulling wide on the full silhouette.
    const float q=ease((t-15.3f)/2.56f);
    s.eye={10+9*q,3+6*q,57-8*q};s.look={12+18*q,22+12*q,91};s.lens=73-8*q;
   }else{
    float q=ease((t-17.86f)/.64f),r=ease((t-18.5f)/1.5f);
    s.eye={0,6-4.35f*r,42-2*q+10*r};s.look={0,36-15*r,103};s.lens=101+12*q-8*r;
   }
   s.beacon={0,10,103};
  }else{
   const float lift=ease((t-.65f)/6.1f),fly=ease((t-6.75f)/6.25f);
   s.eye={-2.4f+3.2f*f+2.4f*sin(u()*3.14159f),2.f+3*f,54+6*f+3.6f*lift*(1-fly)};
   s.ark={-12+13*lift+9*fly,9+3*lift+34*fly,73+8*lift+37*fly};
   s.beacon=V{0,1.75f+.12f*sin(t),61}*(1-lift)+(s.ark+V{0,0,-1.43f})*lift;
   s.size=1.42f;s.bank=.17f*sin(.52f*t);
   s.look=s.beacon+V{0,1.f+10*fly,0};s.lens=58+18*f;
  }
  return s;
 }
};
}
