#pragma once
#include "AtlasRig.h"
namespace Dive {
enum Shape {Temple,Gate,Warden,Mask,ArmL,ArmR,Crown,ChainL,ChainM,ChainR,Emitter,Drone,WingL,WingR,
 Box,Ball,Shard,Ring,Sky,Skiff,Trench,Fan,Gauntlet,Orrery,Marshal,Iris,Heart,Court,Viaduct,Palm,Digits,Claws,Ark,Outbound,Inbound,Glove,Tide,RelayVault,SunVault,LightVeil,Willbreaker,Harbour,LostCity,DeepRift,KingsReach,FloodDoor,Cascade,Sounder,Omen,Basilica,Watcher,Meridian,CrownGate,Reliquary,Quill,Shoal,Votive,ChartRoom,Orchard,EmberHall,Jetty,ReefArc,CitySpurs,Sanctum,Covenant,Knuckle,BellPlinth,BellFinial,Riven,ShockSeal,Azimuth,PortVane,StarVane,Inductor,SunJet,Seaglass,ReliquaryRing,Bolide,SunSail,LaceWing,SilkEdge,SolCrown,Pauldron,Tabard,CrestGuard,BeaconBlade,Clasp,Broadside,Needle,BroadScope,NarrowScope,AsterBody,CrucibleBody,LumenBody,AsterSlide,CrucibleDrum,LumenSlide,CradlePalm,CradleFingers,CradleThumb,PilotPalm,PilotFingers,PilotThumb,PilotTrigger,Vambrace,FluxCell,FluxLock,Dial0,Dial1,Dial2,Dial3,Dial4,Dial5,Dial6,Dial7,Dial8,Dial9,PhalanxHull,RacerHull,PhalanxHelm,RacerHelm,LegGirdle,Cuisse,Greave,Sabaton,Mantlet,Rerebrace,Cestus,Falx,Targe,DuelKnife,ShieldWake,HunterArray,SpindleArray,ScoutArray,TowerArray,Harrier,HarrierL,HarrierR,Bastion,BastionL,BastionR,Cantor,CantorL,CantorR,TideHelm,MoonComb,RibMantle,ConchGuard,DeepBracer,HandSeal,Pinion,GiltDigits,Count};
inline constexpr const char* names[]={"Expedition","Gate","Warden","Mask","Arm0","Arm1","Crown","Chain0","Chain1","Chain2","Emitter","Drone","Wing","WingR","Box","Ball","Shard","Ring","Sky","Skiff","Trench","Fan","Gauntlet","Orrery","Marshal","Iris","Heart","Court","Viaduct","Palm","Digits","Claws","Ark","Outbound","Inbound","Glove","Tide","RelayVault","SunVault","LightVeil","Willbreaker","Harbour","LostCity","DeepRift","KingsReach","FloodDoor","Cascade","Sounder","Omen","Basilica","Watcher","Meridian","CrownGate","Reliquary","Quill","Shoal","Votive","ChartRoom","Orchard","EmberHall","Jetty","ReefArc","CitySpurs","Sanctum","Covenant","Knuckle","BellPlinth","BellFinial","Riven","ShockSeal","Azimuth","PortVane","StarVane","Inductor","SunJet","Seaglass","ReliquaryRing","Bolide","SunSail","LaceWing","SilkEdge","SolCrown","Pauldron","Tabard","CrestGuard","BeaconBlade","Clasp","Broadside","Needle","BroadScope","NarrowScope","AsterBody","CrucibleBody","LumenBody","AsterSlide","CrucibleDrum","LumenSlide","CradlePalm","CradleFingers","CradleThumb","PilotPalm","PilotFingers","PilotThumb","PilotTrigger","Vambrace","FluxCell","FluxLock","Dial0","Dial1","Dial2","Dial3","Dial4","Dial5","Dial6","Dial7","Dial8","Dial9","PhalanxHull","RacerHull","PhalanxHelm","RacerHelm","LegGirdle","Cuisse","Greave","Sabaton","Mantlet","Rerebrace","Cestus","Falx","Targe","DuelKnife","ShieldWake","HunterArray","SpindleArray","ScoutArray","TowerArray","Harrier","HarrierL","HarrierR","Bastion","BastionL","BastionR","Cantor","CantorL","CantorR","TideHelm","MoonComb","RibMantle","ConchGuard","DeepBracer","HandSeal","Pinion","GiltDigits"};
static_assert(sizeof(names)/sizeof(names[0])==Count);
inline bool weathered(int shape){
 switch(shape){
 case Court:case RelayVault:case SunVault:case Outbound:case Inbound:case Skiff:
 case Harbour:case LostCity:case DeepRift:case KingsReach:case Basilica:case Watcher:return true;
 default:return false;
 }
}
inline bool relief(int shape){return shape>=ChartRoom&&shape<=Sanctum;}
inline bool regalia(int shape){
 if(shape>=Harrier&&shape<=CantorR)return true;
 switch(shape){
 case Warden:case Mask:case ArmL:case ArmR:case Crown:case Drone:case WingL:case WingR:
 case Fan:case Gauntlet:case Orrery:case Marshal:case Iris:case Palm:case Digits:case Claws:case Willbreaker:return true;
 default:return false;
 }
}
enum Tint {Original,Ice,Amber,Red,Dark,Frost};
struct Piece {int id;Shape shape;V pos;V scale;V rotation;Tint tint;};
// The mirrored arm meshes have different source handedness. The shell is authored on the right.
inline Piece attire(Piece bone){
 switch(bone.shape){
  case Mask:bone.id=171;bone.shape=TideHelm;break;
  case Warden:bone.id=192;bone.shape=RibMantle;break;
  case ArmL:case ArmR:
   bone.id=193+(bone.shape==ArmR);
   if(bone.shape==ArmL)bone.scale.x=-bone.scale.x;
   bone.shape=ConchGuard;break;
  case Gauntlet:bone.id+=195-125;bone.shape=DeepBracer;break;
  case Palm:bone.id+=197-136;bone.shape=HandSeal;break;
  case Digits:bone.id+=199-138;bone.shape=GiltDigits;break;
  case Quill:bone.id+=201-172;bone.shape=Pinion;break;
  default:bone.id=-1;
 }
 return bone;
}
inline constexpr V one{1,1,1};
// Extra render slots are separate from the compact room/actor layout.
// No particles or per-shot allocations in the simulation.
inline constexpr int effectEnd=239;
inline constexpr int reliefStart=effectEnd+5,reliefEnd=reliefStart+7;
inline int reliefId(Shape kind){return reliefStart+int(kind)-int(ChartRoom);}
template<class Sink>
void dressRoute(const Game& g,const Piece& anchor,Sink emit){
 auto add=[&](Shape kind,V pos){emit(Piece{reliefId(kind),kind,pos,one,{},Original});};
 switch(anchor.shape){
 case Court:add(ChartRoom,anchor.pos+V{0,0,-134.5f});break;
 case RelayVault:add(Orchard,anchor.pos+V{0,0,-110.5f});break;
 case SunVault:add(EmberHall,anchor.pos+V{0,0,-86.5f});break;
 case Outbound:add(Jetty,anchor.pos);break;
 case Skiff:{
  const float distance=g.shipDistance();
  V origin=anchor.pos-V{0,0,distance};
  if(distance<355.f)add(ReefArc,origin);
  if(distance>38.f)add(CitySpurs,origin);
  break;
 }
 case Basilica:add(Sanctum,anchor.pos);break;
 default:break;
 }
}
template<class Sink>
void combatFX(const Game& g,Sink emit){
 const float t=g.clock;
 for(int i=0;i<6;i++){
  const auto& e=g.guards[i];
  if(!e.life||!e.awake||g.storm()||e.body.active)continue;
  const V d=g.eye()-e.p;
  const float yaw=std::atan2(d.x,-d.z);
  const float pitch=std::asin(limit(-d.y/limit(d.len(),.001f,1000),-1,1));
  const float k=g.elite(i)?2.35f:1.f;
  if(e.stripped()&&t-e.fracture<.34f){
   const float u=limit((t-e.fracture)/.34f,0,1);
   emit(Piece{203+i,Ring,e.breakOrigin+d.unit()*.55f,one*(.66f+u*1.24f),{pitch,yaw,t},Amber});
  }else if(g.vulnerable(i)||g.braced(i)){
   const bool shield=g.braced(i);
   float radius=shield?.81f:.34f+.039f*sin(t*17);
   emit(Piece{203+i,Ring,e.p+d.unit()*(k*(shield?.84f:.76f)),one*(k*radius),{pitch,yaw,t},shield?Ice:Amber});
  }
  if(e.ally>=0&&e.ally<6&&t-e.pulse<.7f&&g.guards[e.ally].life){
   V span=g.guards[e.ally].p-e.p;
   float len=limit(span.len(),.01f,70);
   float w=.066f*(1-Game::ease01((t-e.pulse)/.7f));
   emit(Piece{209+i,Box,e.p+span*.5f,{w,w,len},{std::asin(limit(span.y/len,-1,1)),-std::atan2(span.x,span.z),0},Ice});
  }
 }
 for(int j=0;j<3;j++){
  const auto& sh=g.shards[j];float age=t-sh.time;
  if(age<0||age>=.72f)continue;
  float life=1-Game::ease01((age-.29f)/.43f);
  for(int i=0;i<8;i++){
   float a=i*2.4f+j*1.38f;
   V v=V{cos(a)*3.6f,2.3f+sin(a)*3.1f,sin(a*3)*2.45f}+sh.axis*2.25f;
   V pos=sh.center+v*age;pos.y-=9.4f*age*age;
   emit(Piece{215+8*j+i,Shard,pos,V{.078f,.17f+.024f*(i%4),.047f}*life,
      {a+age*11,t*8+a,a-age*15},i%3?Dark:Amber});
  }
 }
}
inline constexpr float rad=3.14159265f;
// All events share the ferry distance, including the zero-speed berth rebase.
struct Voyage {
 float m;
 int region()const{return m<80?0:m<190?1:m<320?2:3;}
 float ease(float a,float b)const{return Game::ease01((m-a)/(b-a));}
 float darkness()const{return ease(161,206)*(1-ease(289,331));}
 float sunset()const{return ease(303,349)*(1-ease(383,420));}
 float opening()const{return ease(322,365);}
 float ghost()const{return ease(330,343)*(1-ease(354,371));}
 float swim()const{return ease(181,215)*(1-ease(232,255));}
 V whale()const{return {(m-224)*1.05f,-17+20.7f*swim(),272};}
 static constexpr float gate=391.f;
};
template<class Sink>
void scene(const Game& g,Sink emit){
 const float t=g.clock;
 auto link=[&](int id,V start,V end,float width,Tint tint){
  V d=end-start;float n=d.len();
  if(n<.01f)return;
  emit(Piece{id,Box,(start+end)*.5f,{width,width,n},{std::asin(limit(d.y/n,-1,1)),-std::atan2(d.x,d.z),0},tint});
 };
 if(g.stage==1){
  // Render the same deck and track on both sides of the room boundaries.
  const float z=g.shipOrigin(),meters=g.shipDistance();
  const float shore=420.f-meters-(g.room==2?0.f:Game::rebase);
  emit(Piece{117,Skiff,{0,0,z},one,{},Original});
  const V origin={0,0,z-meters};
  const Voyage pass{meters};
  if(meters<212)emit(Piece{118,Harbour,origin,one,{},Original});
  if(meters<328)emit(Piece{119,LostCity,origin,one,{},Original});
  if(meters>37)emit(Piece{120,DeepRift,origin,one,{},Original});
  if(meters>161)emit(Piece{121,KingsReach,origin,one,{},Original});
  if(meters>=181&&meters<=255)
   emit(Piece{122,Sounder,origin+pass.whale(),one,{.055f*sin(.12f*meters),0,.15f-.35f*pass.ease(218,242)},Original});
  if(meters<168.f){
   emit(Piece{134,Court,{0,0,-meters},one,{},Original});
   emit(Piece{142,Outbound,{0,0,-meters},one,{},Original});
   // Build from the boat back to shore, keeping the missing link visible.
   const float len=g.room==0?g.bridgeLength():Game::span;
   if(len>.01f){
    const float mid=z-len*.5f-meters;
    emit(Piece{9,Box,{0,-.12f,mid},{2*Game::bridgeHalf,.23f,len},{},Ice});
    for(int i=0;i<2;i++)emit(Piece{16+i,Box,{i?1.82f:-1.82f,.015f,mid},{.1f,.04f,len},{},Amber});
   }
   if(g.room==0&&!g.ready())for(int i=0;i<3;i++)
    emit(Piece{13+i,Box,{0,.26f+i*.36f,z-Game::span-.1f},{4.05f,.052f,.07f},{},Amber});
  }
  if(meters>232.f){
   emit(Piece{143,Inbound,{0,0,shore},one,{},Original});
   emit(Piece{0,Temple,{0,0,shore},one,{},Original});
   for(int i=1;i<=3;i++){
    V q=platforms[i].center;
    q.x=1.55f*sin(t*1.12f+i*1.8f);q.z+=shore-8.5f;
    emit(Piece{79+i,Box,q+V{0,-.35f,0},{5.3f,.7f,4.5f},{},Dark});
    emit(Piece{82+i,Box,q+V{0,-.39f,0},{5.4f,.085f,4.6f},{},Ice});
    emit(Piece{85+i,Box,q+V{0,.03f,1.96f},{4.6f,.055f,.13f},{},Amber});
   }
   if(g.room==2&&g.ready())emit(Piece{11,Box,{0,-.12f,37.75f},{3.8f,.23f,15.5f},{},Ice});
  }
  const float reach=g.ramp()*(Game::gangwayEnd-12.83f);
  if(reach>.01f){
   const float mid=z+12.83f+reach*.5f;
   emit(Piece{113,Box,{0,-.125f,mid},{4.85f,.25f,reach},{},Dark});
   for(int i=0;i<2;i++)
    emit(Piece{114+i,Box,{i?2.27f:-2.27f,.025f,mid},{.13f,.07f,reach},{},Ice});
   emit(Piece{116,Box,{0,.02f,mid},{.12f,.04f,reach},{},Amber});
  }
  if(g.room==0&&g.ready()&&g.p.z<z-1){
   const float glow=Game::ease01((z-g.p.z-1)*.2f);
   emit(Piece{13,Ring,{0,2.f,z+1.8f},one*(1.28f*glow),{0,0,t},Ice});
   emit(Piece{14,Seaglass,{0,2.f+.1f*sin(t*3),z+1.8f},one*(.5f*glow),{0,t,0},Amber});
  }
  if(g.curtain>t){
   float wall=g.p.z+(g.curtain-t)*13;
   for(int j=0;j<2;j++){
    float a=j?g.safeX+3.15f:-16.f;
    float b=j?16.f:g.safeX-3.15f;
    for(int i=0;i<6;i++)emit(Piece{97+6*j+i,Box,{(a+b)*.5f,.4f+.88f*i,wall},{b-a,.12f,.1f},{},Red});
    emit(Piece{109+j,Box,{g.safeX+(j?3.15f:-3.15f),2.6f,wall},{.1f,5.2f,.1f},{},Ice});
    emit(Piece{111+j,Box,{g.safeX+(j?3.15f:-3.15f),.11f,z+6.5f},{.08f,.08f,13},{},Ice});
   }
  }
 }else{
  emit(Piece{0,g.stage==2?Basilica:Temple,{},one,{},Original});
  if(g.stage==0){
   emit(Piece{134,Court,{},one,{},Original});
   emit(Piece{135,Viaduct,{},one,{},Original});
  }
  if(g.stage==0)for(int i=g.room;i<3;i++){
   float y=2.8f+(i==g.room?g.opening:0);
   emit(Piece{i==g.room?1:14+i,Gate,{0,y,-122.65f+i*24},{24,6,.5f},{},Original});
  }
  if(g.stage==2)for(int i=0;i<3;++i)
   emit(Piece{9+i,Box,{0,-.12f,-42.25f+40*i},{3.8f,.23f,15.5f},{},Ice});
  for(int i=1;i<=3;i++)emit(Piece{79+i,Box,{0,platforms[i].center.y-.35f,platforms[i].center.z-8.5f},{5.3f,.7f,4.5f},{},Dark});
 }
 if(g.hasGoal()){
  V v=g.goal();
  Tint c=g.chase()&&g.left()?Red:Ice;
  emit(Piece{2,Ring,v+V{0,.11f,0},one*2.74f,{rad/2,0,0},c});
  emit(Piece{12,Seaglass,v+V{0,1.8f+.2f*sin(3*t),0},{.96f,1.2f,.96f},{0,2*t,0},c==Red?Red:Original});
  emit(Piece{8,Box,v+V{0,6,0},{.08f,11.9f,.08f},{},c});
 }
 if(g.stage==1&&g.room==0&&!g.ready()){
  V point=g.plate()+V{0,.12f,0};
  Tint hue=g.onPad()?Amber:Ice;
  emit(Piece{2,Ring,point,one*g.radius(),{rad/2,0,0},hue});
  float size=limit(.15f+g.progress/g.padTime(),.15f,1.f)*g.radius();
  emit(Piece{12,Ring,point,one*size,{rad/2,0,0},hue});
  if(!g.onPad())emit(Piece{8,Seaglass,point+V{0,1.18f+.13f*sin(t*3),0},{.44f,.58f,.44f},{0,t*1.7f,0},Original});
 }
 for(int i=0;i<9;i++){
  if(!g.usable(i))continue;
  V q=g.stone(i);int id=3+2*i;float size=g.nodeSize();
  Tint hue=g.timer[i]>t?Amber:Ice;
  emit(Piece{id,Seaglass,q,one*size,{0,t,0},hue==Ice?Original:Amber});
  emit(Piece{id+1,ReliquaryRing,q,one*size,{.14f*sin(t),std::atan2(g.p.x-q.x,q.z-g.p.z),-.61f*t},hue==Ice?Original:Amber});
  if(g.stage==2||g.sailing()){
   float health=float(g.nodeHP[i])/(g.sailing()?15:g.phase?14:24);
   emit(Piece{89+i,Box,q+V{0,1.6f*size,0},{size*health*2.4f,.085f*size,.09f*size},{},Amber});
  }
 }
 for(int i=0;i<6;i++){
  const auto& e=g.guards[i];
  if(e.body.active||(!e.awake&&e.fall<=t))continue;
  int n=21+4*i;
  float amount=limit(1-(e.next-t)/1.4f,0,1),fade=e.life?1:limit((e.fall-t)/.65f,0,1);
  float hit=limit((e.hurt-t)*8,0,1);
  const float recoil=sin(hit*rad)*(g.elite(i)?.18f:.39f);
  const float split=1-fade;
  const bool shield=e.role==Role::Shield,hunter=e.role==Role::Hunter,weaver=e.role==Role::Weaver;
  const float recovery=limit((t-e.stumble)/.36f,0,1);
  const float stagger=e.life?sin(rad*sqrt(recovery))*(1-recovery):0;
  const float side=i%2?1.f:-1.f;
  const V aim=e.hitAxis.len()>.1f?e.hitAxis:(e.p-g.p).unit();
  const V drift={aim.z*side,0,-aim.x*side};
  V q=e.p+aim*(recoil+.31f*stagger);
  q.y-=.32f*stagger;
  // Hunter corkscrews away. A disabled shield drops heavily. A weaver folds into its core.
  if(hunter)q=q+drift*(split*2.25f)+aim*(split*1.4f)+V{0,1.23f*split-4.5f*split*split,0};
  else if(shield)q.y-=4.85f*split*split;
  else if(weaver)q.y+=.92f*sin(split*rad)-.46f*split;
  else q.y+=.46f*split-3.6f*split*split;
  float yaw=std::atan2(g.p.x-q.x,q.z-g.p.z);
  float scale=fade*(g.elite(i)?2.35f:1.f);
  if(weaver)scale=1-Game::ease01((split-.22f)/.63f);
  if(weaver&&scale<.001f)continue;
  if(shield)scale=1-Game::ease01((split-.34f)/.66f);
  if(g.storm()){
   emit(Piece{n,Bolide,q,one*scale,{.41f*sin(t+i),yaw+.46f*sin(t*1.7f+i),1.07f*t},e.hurt>t?Frost:Original});
   link(n+1,q,q+(q-g.eye()).unit()*2.8f+V{0,1.7f,0},.15f,Amber);
   emit(Piece{n+2,Ring,q,one*1.04f,{0,yaw,t},Red});
  }else{
   const float seed=1.73f*i;
   const float charge=amount*amount;
   const float fire=limit((e.next-t-(g.elite(i)?1.05f:g.stage==1?4.3f:3.5f)-.17f*i+.28f)/.28f,0,1);
   const float kick=sin(rad*fire);
   const float bank=.19f*sin(t*1.24f+i)+.065f*sin(3*t+seed);
   const float spin=hunter?7.7f:shield?.72f:weaver?-2.6f:g.elite(i)?1.55f:4.3f;
   const float roll=bank*(1-charge)+side*(.61f*recoil+.47f*stagger+split*spin)+.32f*e.flank*(1-charge)*limit((e.next-t)/1.8f,0,1);
   const float pitch=limit((q.y-g.eye().y)/limit((g.eye()-q).len(),1,40),-.35f,.66f)-recoil*(g.elite(i)?1.72f:.63f)-.22f*kick+.07f*sin(t*2+seed)-.44f*stagger+split*(shield?1.67f:hunter?2.27f:0.f);
   V lateral={cos(yaw),0,sin(yaw)};
   V face={sin(yaw),0,-cos(yaw)};
   q=q+V{0,.09f*sin(2.7f*t+seed)-.105f*charge,0}*fade-face*(.19f*kick);
   const Shape hull=shield?Bastion:hunter?Harrier:e.role==Role::Weaver?Cantor:g.elite(i)?Marshal:Drone;
   const float open=Game::ease01((1.32f+e.delay-e.next+t)/.2f);
   const float dive=hunter?Game::ease01((t-e.discharge)/.29f)*(1-Game::ease01((t-e.discharge-.45f)/.65f)):0;
   emit(Piece{n,hull,q,one*scale,{pitch+.24f*dive,yaw,roll},hit>.66f?Frost:Original});
   for(int j=0;j<2;j++){
    float s=j?1.f:-1.f;
    const Shape fin=e.role==Role::Scout?(j?WingR:WingL):Shape(int(hull)+1+j);
    if(e.stripped()){
     const float age=t-e.fracture;
     if(age>=0&&age<.68f){
      const float u=age/.68f;
      const V axis={-e.breakSide.z,0,e.breakSide.x};
      const V anchor=e.breakOrigin+e.breakSide*(s*(.48f+3.45f*age))+axis*(age*1.3f-.31f)
                   +V{0,.1f+(2.8f+.53f*s)*age-10.5f*age*age,0};
      emit(Piece{n+1+j,fin,anchor,one*(1-Game::ease01((u-.55f)/.45f)),
        {age*4.8f,-std::atan2(axis.x,axis.z)+s*age*3.83f,s*(age*6.73f+.14f)},Original});
     }
     continue;
    }
    float flap=.12f*sin(t*3.6f+seed+s*.48f)+.64f*charge+.32f*kick-(g.elite(i)?-.87f:1.1f)*recoil-.4f*split;
    V pivot=q+(lateral*(s*(.49f+.1f*amount))+V{0,.055f+s*.49f*sin(roll),0}-face*(.16f+.25f*kick))*scale;
    if(weaver)pivot=q+(pivot-q)*(1-Game::ease01(split*2.5f));
    else if(hunter)pivot=pivot+(lateral*(s*1.55f)+V{0,1.f+1.5f*s,0}-aim*1.85f)*split;
    else pivot=pivot+(lateral*(s*3.6f)+V{0,2.1f-2.4f*split,s*.91f})*split;
    float hinge=.12f+.19f*flap;
    if(shield){
     pivot=pivot+(lateral*(s*(.47f*open-.31f))+face*(.54f-.39f*open))*fade;
     flap=.07f+.41f*open;
     hinge=-.09f+.33f*open;
    }else if(hunter){
     flap+=.3f*sin(13*t+seed)*(1-charge)-.55f*dive;hinge+=dive*.59f;
    }else if(e.role==Role::Weaver){
     flap=.27f*sin(t*3.3f+seed)+.42f*charge+.4f*kick;
     pivot.y+=.11f*sin(t*3.3f+seed);
    }
    flap-=stagger*.69f;
    if(weaver)flap-=Game::ease01(split*2.4f)*1.78f;
    emit(Piece{n+1+j,fin,pivot,one*(scale*(1+split)),{-.16f+pitch-.3f*kick+split*4,yaw+s*(hinge+split*3),roll-s*flap},Original});
   }
   if(!e.life&&weaver){
    const float k=Game::ease01((split-.19f)/.65f);
    if(k>.001f)emit(Piece{128+i,Ring,q,one*(.24f+2.45f*k),{0,yaw,t},Ice});
   }
   if(e.life){
    V iris=q+(face*cos(pitch)-V{0,sin(pitch),0})*(scale*.63f);
    emit(Piece{128+i,Iris,iris,one*(scale*(.83f+.36f*charge)),{pitch,yaw,t*(i%2?-1.f:1.f)*1.6f+charge*2},Original});
   }
  }
  if(e.life)emit(Piece{n+3,Box,q+V{0,1.2f*scale,0},{(g.elite(i)?.063f:.116f)*e.life/Game::hpUnit,.077f,.058f},{0,yaw,0},amount>.58f?Amber:Red});
 }
 if(g.armored(0)){
  emit(Piece{86,Ring,g.guards[0].p,one*2.22f,{0,0,t},Red});
  for(int i=1;i<=2;i++)if(g.guards[i].life)link(86+i,g.guards[i].p,g.guards[0].p,.06f,Ice);
 }
 for(int i=0;i<12;i++)if(g.bolts[i].until>t)emit(Piece{45+i,Ball,g.bolts[i].p,one*.21f,{},Red});
 // The first-person renderer joins the muzzle to the recorded hit point.
 if(g.burst>t){
  const float a=limit(1-(g.burst-t)/.22f,0,1),dist=(g.eye()-g.impact).len();
  const bool block=g.blast==3||g.platedHit;
  const float size=(g.blast==2?1.21f:block?.69f:g.gildedHit?.82f:.55f)*limit(dist*.086f,.55f,4.5f);
  const Tint c=g.blast==3?Red:g.blast==2||g.gildedHit?Amber:Ice;
  V normal=g.impactAxis*(-1);
  V right=V{-normal.z,0,normal.x}.unit();
  V up={right.z*normal.y,right.x*normal.z-right.z*normal.x,-right.x*normal.y};
  const float drift=a*(1.76f-.76f*a);
  for(int i=0;i<7;i++){
   const float angle=i*2.39996f+g.burst*2.13f;
   const float reach=.76f+.24f*cos(3.71f*i);
   V dir=right*cos(angle)+up*sin(angle)+normal*(block?.15f:.35f+.24f*cos(1.57f*i));
   V at=g.impact+dir*((.13f+drift)*size*reach)-V{0,.38f*a*a*size,0};
   link(73+i,at,at+dir*(size*(1-a)*(.29f+.23f*reach)),(.019f+.036f*(1-a))*size,c);
  }
  if(g.blast==2||block||g.gildedHit){
   const V v=g.impactAxis;
   const float yaw=std::atan2(v.x,v.z),pitch=std::asin(limit(v.y,-1,1));
   const float radius=size*(.17f+drift*(block?1.25f:.86f));
   emit(Piece{123,Ring,g.impact+normal*(size*.14f),{radius,radius,size*.23f},{pitch,-yaw,0},c});
  }
 }
 if(g.stage!=2)return;
 float k=Game::titan;
 const float deploy=g.beat(15.35f,17.41f);
 const float draw=g.beat(16.38f,18.5f);
 const float endFall=Game::ease01((g.ending()-1.7f)/5.f);
 const float fold=1-deploy+.79f*endFall;
 const float flare=g.phase==3?.16f:0.f;
 float collapse=g.fall();
 const V heart=g.heart()+V{0,-86*collapse,-2*g.detonation()+8*collapse};
 float recoil=limit(g.stagger-t,0,1);
 const float recovery=limit((t-g.lastSlam)/.72f,0,1);
 float slam=g.warning?limit(Game::palmWind-(g.warning-t),0,1):1-recovery;
 const float impactArc=sin(3.14159265f*sqrt(recovery))*(1-recovery);
 slam=slam*slam*(3-2*slam);
 float emerge=g.rise();
 const float breath=sin(t*1.23f),release=sin(rad*recoil);
 const float call=g.sweep>t?sin(rad*limit(1-(g.sweep-t)/Game::sweepWind,0,1)):0;
 const float breakWave=g.wave>0?limit(1-g.wave/17,0,1):0;
 const float wake=sin(rad*emerge);
 const float collapseRoll=collapse*collapse;
 const float gasp=g.detonation()*(1-collapse);
 V at=heart+V{0,.1f+.048f*breath,.98f+.32f*release}*k;
 emit(Piece{57,Warden,at,one*k,{-.18f*release+.32f*collapse-.26f*gasp,.04f*sin(t*.74f),.12f*collapseRoll},Original});
 float nod=.12f+.044f*sin(t*1.23f-.4f)+.14f*slam-.28f*release+.52f*(1-emerge)+.57f*collapse+.39f*Game::ease01(g.ending()/3.8f)-.52f*gasp;
 V neck=at+V{0,2.04f+.055f*breath-.16f*slam,-.07f-.31f*slam+.4f*release}*k;
 const float headYaw=-std::atan2(g.p.x,104.f-g.p.z)*.66f+.048f*sin(t*.67f);
 const float headRoll=.055f*sin(t*.84f)+.26f*release;
 emit(Piece{58,Mask,neck,one*k,{nod,headYaw,headRoll},Original});
 const float crown=limit(g.ending()-4.32f,0,4.5f);
 if(crown<4.5f)emit(Piece{59,MoonComb,neck+V{0,.02f,-.08f}*k+V{-5*crown,9*crown-5*crown*crown,-8*crown},
   one*k,{nod+.87f*crown,headYaw-.45f*crown,headRoll+.77f*crown},Original});
 if(g.detonation()<1)emit(Piece{127,Orrery,heart+V{0,0,1.9f},one*(k*(1+.065f*breath+.17f*release)*(1-g.detonation())),{0,0,-.31f*t-.52f*slam},Original});
 for(int i=0;i<2;i++){
  float s=i?1.f:-1.f;
  float strike=slam*slam*(i==int(g.mark.x>0)?1.f:.23f);
  float raise=.73f*strike+.54f*call+.46f*release+.28f*wake-.94f*impactArc*(i==int(g.mark.x>0)?1.f:.18f);
  const float brace=g.beat(7.05f+.41f*i,9.08f+.41f*i)*(1-g.beat(11.2f,13.6f))+
    Game::ease01((g.ending()-.42f-.27f*i)/1.57f)*(1-Game::ease01((g.ending()-4.51f-.34f*i)/1.34f));
  V shoulder=at+V{2.09f*s,.72f+.16f*sin(t*1.23f+s)+.54f*raise,-.41f*raise}*k;
  float roll=s*(.56f+.105f*sin(t*1.42f+s)+raise+.32f*breakWave-.5f*collapse);
  float pitch=-.39f-.24f*strike-.23f*call+.08f*breath+.28f*collapse;
  float curl=-1.08f-.19f*sin(t*1.4f+s-.7f)-.93f*strike-.64f*call+.66f*breakWave+.78f*collapse;
  shoulder.x+=(20*s-shoulder.x)*brace;
  // Two-link reach to the stone hand rests. Preserve arm length through the release.
  const float dz=92-shoulder.z,down=shoulder.y-4.1f;
  const float a=1.83f*k,b=1.48f*k;
  const float distance=limit(sqrt(down*down+dz*dz),a-b+.01f,a+b-.01f);
  const float angle=std::atan2(dz,down);
  const float upper=angle+std::acos(limit((distance*distance+a*a-b*b)/(2*distance*a),-1,1));
  const float lower=angle-std::acos(limit((distance*distance+b*b-a*a)/(2*distance*b),-1,1));
  pitch+=(upper-pitch)*brace;roll*=1-brace;
  curl+=(lower-curl)*brace;
  if(i==1){
   float salute=g.beat(16.25f,18.14f)*(1-g.beat(18.42f,20.f));
   curl-=salute*.94f;roll+=salute*.38f;
  }
  const ArmPose pose=solveArm(shoulder,s,k,pitch,roll,curl+.64f*impactArc*strike,strike,call,release,t,brace);
  V elbow=pose.lower.p;
  emit(Piece{60+i,i?ArmR:ArmL,shoulder,one*k,pose.upper.angles(),Original});
  auto joint=[&](int id,Shape shape,const Joint& j){
   const float closed=i==1&&id>=138?draw*(1-Game::ease01(endFall*4)):0;
   emit(Piece{id+i,shape,j.p,V{s*k,k,k}*(1-.985f*closed),j.angles(),Original});
  };
  joint(125,Gauntlet,pose.lower);
   joint(136,Palm,pose.palm);
   joint(138,Digits,pose.base);
   joint(140,Claws,pose.tips);
   if(i==1&&draw>.001f){
    const V handle=pose.palm.point({0,-.66f*k,-.12f*k});
    emit(Piece{1,Willbreaker,handle+V{6,-55,-8}*(endFall*endFall),one*(k*.78f*draw),
     { .33f+.13f*curl+endFall*1.32f,.14f*breath,-.31f-.72f*call+.61f*(1-draw)+1.4f*endFall+.13f*roll},Original});
   }
   float wing=(.48f+.54f*emerge)*(1-.59f*fold)+flare+.041f*sin(.92f*t+s*.24f)+.15f*release;
   emit(Piece{99+i,Fan,at+V{2.13f*s,1.18f,1.35f}*k,{s*k*wing,k*wing,k},{.09f*breath,.14f*s*sin(t*.67f),s*(-.27f+.95f*fold+.51f*(1-emerge)-.19f*breakWave+.087f*breath-.28f*collapse)},Original});
   if(g.usable(5+i)&&g.phase==0)link(101+i,elbow,g.stone(5+i),.36f,Ice);
 }
 const float beatSize=1+.09f*g.charge()*sin(17*t)+.035f*sin(g.ending()*12)*g.ending();
 if(g.detonation()<1)emit(Piece{62,Heart,heart,one*(k*.94f*beatSize*(1-g.detonation())),{0,t,0},g.phase==3&&!g.storm()?Ice:g.bare()?Amber:Red});
 if(g.alive()&&!g.bare())emit(Piece{63,Ring,heart,one*(k*1.2f),{},Red});
 for(int i=0;i<3;i++)if(g.phase<(i==0?1:i==1?3:2)){
  float s=float(i-1);emit(Piece{64+i,Shape(ChainL+i),at+V{s*2.25f,.9f,.4f}*k,one*k,{0,0,-s*.85f},Original});
 }
 if(g.stagger>t&&g.alive()){
  const float expand=1-limit(g.stagger-t,0,1);
  for(int j=0;j<2;j++){
   const float radius=6+expand*(26+9*j);
   emit(Piece{113+j,Ring,{0,.095f,66},{radius,radius,.27f},{rad/2,0,0},g.phase==1?Amber:Ice});
  }
 }
 if(g.wave>0)emit(Piece{67,Ring,{0,.15f,87},{g.wave,g.wave,1},{rad/2,0,0},Red});
 if(g.warning>0){
  emit(Piece{68,Ring,g.mark,one*Game::palmRadius,{rad/2,0,0},Red});
  emit(Piece{69,Ring,g.mark,one*(limit((g.warning-t)/Game::palmWind,.01f,1)*Game::palmRadius),{rad/2,0,0},Amber});
  link(103,g.mark,at+V{0,2,0}*k,.055f,Red);
 }
 if(g.sweep>0){
  float w=(g.sweep-t)*Game::sweepHalf/Game::sweepWind;
  for(int j=0;j<2;j++){
   float s=j?1.f:-1.f;
   emit(Piece{104+j,Box,{g.sweepX+s*Game::sweepHalf,.14f,65},{.29f,.08f,40},{},Red});
   emit(Piece{106+j,Box,{g.sweepX+s*w,.14f,65},{.15f,.09f,40},{},Amber});
  }
  link(108,{g.sweepX,.2f,85},{g.sweepX,21,85},.36f,Red);
 }
 if(g.rising()&&(g.prologue<0||g.prologue>8.8f)){
  for(int i=0;i<12;i++){
   float a=i*2.4f;
   V q={34*cos(a),-7+emerge*27+8*sin(t+i),88+5*sin(a)};
   emit(Piece{104+i,Shard,q,one*(.7f+.24f*(i%4)),{t+i,2*t,a},i%3==0?Amber:Dark});
  }
 }
}

// Bounded pool: a single projectile, two concentric waves per explosion,
// a shield and up to six branching arcs. Nothing is spawned in the world.
template<class Emit> void abilities(const Game& g,int base,Emit emit){
 const float t=g.clock;
 if(g.detonate>t){
  const float u=limit(1-(g.detonate-t)/.38f,0,1);
  V at=g.launch+(g.payload-g.launch)*u+V{0,6.4f*u*(1-u),0};
  emit(Piece{base,Ball,at,one*.18f,{},Ice});
  emit(Piece{base+1,Ring,at,one*.32f,{t*6,t*10,0},Amber});
 }
 for(int i=0;i<2;i++){
  const float a=(t-(i?g.rippleAt:g.burstAt))/(i?.23f:.43f);
  if(a<0||a>=1)continue;
  const V center=i?g.ripple:g.payload;
  const float radius=(.15f+.85f*sqrt(a))*(i?4.2f:5.6f);
  emit(Piece{base+2+i*2,Ring,center,one*radius,{1.37f,0,t},i?Amber:Ice});
  emit(Piece{base+3+i*2,Ring,center,one*(radius*.73f),{.25f,-g.yaw,t*3},i?Red:Frost});
 }
 const float age=t-g.wardAt;
 if(age>=0&&age<1.15f)
  emit(Piece{base+6,Ring,g.p+V{0,.13f+.16f*sin(age*7),0},one*2.1f,{1.57f,0,t*4},Ice});
 if(t-g.arcAt<.34f){
  float r=1-(t-g.arcAt)/.34f;
  for(int i=0;i<g.arcCount;i++){
   V d=g.arcEnd[i]-g.arcStart;const float n=d.len();
   if(n<.01f)continue;
   emit(Piece{base+7+i,Box,g.arcStart+d*.5f,{.027f*r,.049f*r,n},
    {std::asin(limit(d.y/n,-1,1)),-std::atan2(d.x,d.z),t*13},i%2?Amber:Ice});
  }
  emit(Piece{base+13,Ring,g.arcStart+g.front()*.57f,one*(.33f+.44f*(1-r)),{g.pitch,-g.yaw,t*8},Amber});
 }
}
}
