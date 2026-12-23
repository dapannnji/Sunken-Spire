#pragma once
#include <cmath>
namespace Dive {
using std::sin; using std::cos; using std::sqrt;
inline float limit(float a,float l,float r){return a<l?l:a>r?r:a;}
struct V {
 float x=0,y=0,z=0;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 float len()const{return sqrt(dot(*this));}
 V unit()const{return *this*(1.f/limit(len(),.0001f,10000));}
};
struct Tile {V center;float w,d;};
inline constexpr Tile platforms[]={
 {{0,0,4},16,20},{{-1.25f,.45f,18},4.5,4.5},{{1.35f,.9f,24},4.5,4.5},
 {{-1.25f,.55f,30},4.5,4.5},{{0,0,36},7,5},{{0,0,55},20,19},{{0,0,42},3.8f,7.2f}
};
inline constexpr V stones[]={{-4.4f,2.8f,10},{4.4f,2.8f,10},{-5,3.5,34},{0,4.1f,44},{5,3.5,34},{-6,3,57},{6,3,57},{-8,6.45f,60},{8,6.45f,60}};
struct Input {float side=0,forward=0;bool jump=false,dash=false,fire=false,load=false,recall=false;int slot=0;bool grenade=false,ward=false,surge=false,inspect=false,tap=false;};
enum class Role { Scout, Hunter, Shield, Weaver };
struct LegState {
 bool active=false,armed=false;
 float bearing=0,lift=0,slash=-10,warningAt=-10,lastStep=-10;
 V velocity{},sole[2]{},from{},to{};
 float u=0,duration=0;
 int nextFoot=0;
};
struct Guard {
 V p;int life;float next;bool awake=false;float hurt=0,fall=0;
 Role role=Role::Scout;int capacity=0,ally=-1;
 float pulse=-10,discharge=-10;V diveFrom{},diveTo{};
 float fracture=-100,stumble=-100,delay=0;
 V hitAxis{},breakOrigin{},breakSide{},attackLine{};
 int flank=0;LegState body{};
 bool stripped()const{return role==Role::Shield&&fracture>=0;}
};
struct Bolt {V p,v;float until=0;};
struct Readout {V point;float last=-5;int slot=-1,total=0;bool core=false,finished=false,weak=false;};
struct Motion {
 float breathe=0,lower=0,touch=0,turn=0,reach=0,seal=0;
 float draw=0,unlock=0,spin=0,lock=0;
};
struct Game {
 V p={0,0,-141.5f},velocity,rush,mark;
 float yaw=0,pitch=0,clock=0,grace=.105f,buffer=0,cd=0,dash=0,immune=0;
 bool ground=true,gate=false,waveHit=false;
 static constexpr float titan=8.32f;
 // Negative outside the staged prologue. Only a render copy has its own film time.
 float prologue=-1.f;
 float beat(float a,float b)const{return prologue<0?1.f:ease01((prologue-a)/(b-a));}
 void finishEntry(){
  clock=arrived+5.41f;velocity={};ground=true;p.y=0;pitch=.35f;yaw=0;
  buffer=dash=cd=0;subtitle=0;sound=0;
 }
 static constexpr int magazine=40;
 // Fixed-point health keeps the 10% bonus exact. Puzzle nodes still count hits.
 static constexpr int hpUnit=10,shotPower=11;
 static constexpr int link=60*hpUnit,maxBoss=4*link;
 float arrived=-50,shock=0,burst=0,beam=0,sweep=0,nextSweep=0,sweepX=0;
 V impact,trailEnd,trailStart,impactAxis;
 bool gildedHit=false,platedHit=false;
 int blast=0,seals=0;
 int fragments=0;
 float nextFall=0;
 bool storm()const{return stage==2&&phase==3&&alive()&&fragments<12;}
 int nodeHP[9]={};

 float voyage=0,curtain=0,safeX=0,aim=0;
 int nextHazard=0;
 bool sailing()const{return stage==1&&room==1;}
 // The ferry stays under the player. Both shores share its moving reference
 // frame until the player walks across the joint at the end of the ramp.
 static constexpr float gangwayEnd=18.5f,deckEdge=12.6f,rebase=40.f-gangwayEnd;
 float rampTime=0;
 static float ease01(float a){a=limit(a,0,1);return a*a*(3-2*a);}
 float ramp()const{return ease01(rampTime/1.25f);}
 bool moored()const{return sailing()&&rampTime>=1.25f;}
 float shipDistance()const{
  // Integrate a smooth four-second acceleration and braking curve.
  auto start=[](float t){float f=t*.25f;return 4.f*f*f*f*(1-.5f*f);};
  const float v=420.f/66.f;
  return voyage<4?v*start(voyage):voyage>66?420.f-v*start(70-voyage):v*(voyage-2);
 }
 float shipOrigin()const{return room==2?baseZ()-gangwayEnd:-34.5f;}
 void stepAshore(){
  // Pure change of coordinates. Preserve look, vertical speed, dash and stride.
  p.z+=rebase;trailStart.z+=rebase;trailEnd.z+=rebase;impact.z+=rebase;
  sector(1,2);
 }
 bool sheltered()const{return std::abs(p.x-safeX)<3.15f;}
 void cruise(float dt){
  if(voyage<70)voyage=limit(voyage+dt,0,70);
  constexpr float triggers[]={8,14,21,26,31,37,41,46,52,57,63,68};
  if(nextHazard<12&&voyage>=triggers[nextHazard]){
   safeX=nextHazard%3==0?5.f:nextHazard%3==1?-5.f:0.f;
   curtain=clock+2.f;nextHazard++;sound=8;
  }
  if(curtain>0&&clock>=curtain){
   if(!sheltered())damage(31);
   curtain=0;shock=clock+.19f;sound=15;
  }
  if(round==0&&!left()&&voyage>12){round=1;spawn();cue(25);}
  if(round==1&&!left()&&voyage>31){round=2;spawn();cue(26);}
  if(round==2&&!left()&&ready()&&voyage>=70&&!curtain&&!moored()){
   if(!rampTime){clear();sound=6;cue(28,3.6f);}
   rampTime=limit(rampTime+dt,0,1.25f);
   if(moored())sound=2;
  }
 }
 float age()const{return clock-arrived;}
 bool rising()const{return stage==2&&age()<5.4f;}
 float rise()const{
  if(prologue>=0)return .534f*beat(3.6f,7.2f)+.466f*beat(10.75f,15.8f);
  float u=limit((age()-.55f)/4.15f,0,1);return u*u*(3-2*u);}
 bool elite(int i)const{return stage==0&&room==2&&i==0;}
 bool armored(int i)const{return elite(i)&&(guards[1].life||guards[2].life);}
 bool chase()const{return stage==2&&phase==1&&!bare()&&seals<4;}
 bool relay()const{return stage==0&&room==1&&!gate&&order<3;}
 bool carrier()const{return stage==1&&room==2&&checkpoint==4&&!ready();}
 bool hasGoal()const{return relay()||chase();}
 V goal()const{
  if(relay())return {order==0?-8.f:order==1?8.f:0.f,0,center()+(order==0?-3.f:order==1?2.f:8.f)};
  constexpr V sites[]={{-19,0,56},{15,0,77},{-17,0,77},{19,0,55}};
  return sites[seals%4];
 }
 int stage=0,room=0,round=0,checkpoint=0,shield=100,ammo=magazine,kills=0,phase=0,boss=maxBoss;
 float timer[9]={},exposed=0,opening=0,load=0,nextShot=0,flash=0,hit=0,injury=0,dead=0;
 float lastSlam=-9,lastSweep=-100;
 static constexpr float evadeWindow=.30f,sweepHalf=5.5f,sweepWind=2.1f;
 float evadeTarget=-1,lastEvade=-100;
 int evades=0;
 float incomingAt()const{return warning>0?warning:sweep;}
 bool threatened()const{return warning>0?insidePalm():sweep>0&&std::abs(p.x-sweepX)<sweepHalf;}
 bool precisionReady()const{
  const float left=incomingAt()-clock;
  return stage==2&&alive()&&!rising()&&cd<=0&&left>=0&&left<=evadeWindow&&threatened();
 }
 // Recommend a reachable exit relative to the player's view, favouring strafing on ties.
 int exitKey()const{
  const V right{cos(yaw),0,-sin(yaw)},ahead{sin(yaw),0,cos(yaw)};
  const V axes[]={right,right*(-1),ahead,ahead*(-1)};
  int best=0;float shortest=1000;
  for(int i=0;i<4;i++){
   const V d=axes[i];float distance;
   if(warning>0){
    V r=p-mark;r.y=0;float along=d.dot(r);
    distance=sqrt(limit(along*along+palmRadius*palmRadius-r.dot(r),0,100))-along;
   }else{
    if(std::abs(d.x)<.001f)continue;
    distance=(sweepX+(d.x>0?sweepHalf:-sweepHalf)-p.x)/d.x;
   }
   // Allow sliding along walls, but discard a direction that stops inside the hazard.
   V end=p+d*(distance+.18f);
   end.x=limit(end.x,-26,26);end.z=limit(end.z,45.6f,84);end.y=mark.y;
   if(warning>0?(end-mark).len()<=palmRadius:std::abs(end.x-sweepX)<=sweepHalf)continue;
   if(distance<shortest-.08f){best=i;shortest=distance;}
  }
  return best;
 }
 void finishAttack(float at,int cost,V source){
  if(evadeTarget==at){
   ++evades;gainFlux(25);lastEvade=clock;ammo=capacity();load=0;heal(12);
  }else if(threatened())damage(cost,source);
  evadeTarget=-1;
 }
 float waveGap()const{
  V r=p-V{0,0,87};r.y=0;return r.len()-wave;
 }
 float waveSpeed()const{return phase==3?17.f:13.f;}
 bool jumpAlert()const{return wave>0&&!waveHit&&waveGap()>=-.65f&&waveGap()<waveSpeed()*.52f+.65f;}
 static constexpr float palmRadius=4.7f,palmWind=1.6f,pulseWind=1.84f,finaleLength=12.f;
 float rupture[3]={-100,-100,-100};
 float pulseAt=0,lastPulse=-100;
 bool clearedPulse=false;
 float ending()const{return alive()?0:limit(clock-dead,0,finaleLength);}
 float fall()const{return ease01((ending()-5.32f)/5.35f);}
 float detonation()const{return ease01((ending()-3.84f)/.47f);}
 float charge()const{return pulseAt>0?limit(1-(pulseAt-clock)/pulseWind,0,1):0;}
 bool insidePalm()const{
  V delta=p-mark;delta.y=0;return delta.dot(delta)<palmRadius*palmRadius;
 }
 void overcharge(){
  warning=wave=sweep=0;
  pulseAt=clock+pulseWind;
  nextWave=pulseAt+1.6f;nextMark=pulseAt+.96f;nextSweep=pulseAt+3;
 }
 void skipFinale(){if(!alive())clock=dead+finaleLength+.01f;}
 float nextWave=0,wave=0,nextMark=0,warning=0,stagger=0;
 float progress=0,nextGroup=0,nextAdd=0,regen=0;
 int pad=0,order=0,revives=0;
 int line=1,sound=0;float subtitle=5;
 Readout numbers[4]={};
 int nextNumber=0;
 float landing=-10,force=0,broken=-10,repair=-10,lastHit=-10;
 V discharge;
 int enemyVoice=0;
 float weakHit=-10,deflect=-10,lastKill=-10,danger=-10;
 V incoming{};int chain=0,roundsFired=0,criticals=0,bestChain=0,surges=0;
 struct Debris {V center{},axis{};float time=-10;};
 Debris shards[3]={};
 float shotAge()const{return flash>0?limit(clock-flash+.1f,0,1):1;}
 float reloadPhase()const{return load?limit(1-(load-clock)/1.2f,0,1):0;}
 // Timed viewmodel response only. The sight and ballistic ray stay on the same axis.
 float lookAt=-10,tapUntil=-10,previousField=76;
 float inspectAmount()const{
  const float t=clock-lookAt;
  return ease01(t/.36f)*(1-ease01((t-1.46f)/.41f));
 }
 float recoil()const{
  const float a=shotAge(),end=weapon==1?.281f:weapon==2?.204f:.126f;
  if(a>=end)return 0;
  const float u=a/end;
  return (weapon==1?1.61f:weapon==2?1.22f:1.f)*
    ((1-ease01((u-.073f)/.62f))-.132f*sin(3.141593f*limit((u-.51f)/.49f,0,1)));
 }
 float boltCycle()const{
  const float a=shotAge();
  if(!weapon)return breech();
  return ease01(a/.024f)*(1-ease01((a-.056f)/(weapon==1?.196f:.114f)));
 }
 float breech()const{
  const float a=shotAge();
  return ease01(a/.019f)*(1-ease01((a-.031f)/.077f));
 }
 float kick()const{
  // Rearward impulse, spring return, then a small forward settle before the next shot.
  if(flash<=0||clock>=flash+.026f)return 0;
  float a=shotAge();
  return (1-ease01((a-.009f)/.078f))-.136f*sin(3.14159265f*limit((a-.061f)/.065f,0,1));
 }
 bool vulnerable(int i)const{
  const auto& e=guards[i];
  if(e.body.active)return e.life&&e.awake&&!armored(i)&&(e.body.armed||clock-e.body.slash<.78f);
  return e.life&&e.awake&&!storm()&&!armored(i)&&e.next>=clock&&e.next-clock<=1.12f+e.delay;
 }
 int threatSide(int i)const{
  const auto& e=guards[i];
  if(!e.flank||!e.life||!e.awake||e.next-clock>.93f||e.next<=clock||storm())return 0;
  V d=e.p-p;d.y=0;
  if(d.dot(V{sin(yaw),0,cos(yaw)})>d.len()*.51f)return 0;
  return d.dot(V{cos(yaw),0,-sin(yaw)})<0?-1:1;
 }
 bool braced(int i)const{
  const auto& e=guards[i];
  if(e.body.active)return e.life&&!e.stripped()&&e.role==Role::Shield&&e.body.lift>.63f&&
    !e.body.armed&&floorVec(p-e.p).unit().dot(facing(e.body.bearing))>.55f;
  return guards[i].role==Role::Shield&&!guards[i].stripped()&&!vulnerable(i)&&guards[i].life>0;
 }
 Role roleFor(int i)const{
  if(elite(i)||(stage==0&&!room&&!round))return Role::Scout;
  if(stage==1)return i==0||i==3?Role::Hunter:i==1?Role::Shield:i==2?Role::Weaver:Role::Scout;
  if(!stage&&!room)return i==0||i==3?Role::Hunter:i==1?Role::Shield:round==2&&i==2?Role::Weaver:Role::Scout;
  if(stage==2&&i==5)return Role::Shield;
  return i==1?Role::Weaver:i==2?Role::Shield:i==0||i==3?Role::Hunter:Role::Scout;
 }
 void record(V point,int slot,int amount,bool finish,bool weak=false){
  if(amount<=0)return;
  lastHit=clock;
  Readout* label=nullptr;
  for(auto& item:numbers)if(item.slot==slot&&item.weak==weak&&!item.finished&&clock-item.last<.29f)label=&item;
  if(!label){label=&numbers[nextNumber++%4];*label={};}
  label->point=point;label->last=clock;label->slot=slot;label->total+=amount;
  label->weak=weak;label->core=slot==9;label->finished=finish;
 }
 Motion pose()const{
  Motion m;
  m.breathe=.75f*sin(clock*1.89f)+.25f*sin(clock*3.78f+.45f);
  const float sprint=4-cd;
  m.lower=ease01(sprint/.067f)*(1-ease01((sprint-.1f)/.22f));
  const float land=limit((clock-landing)/.32f,0,1);
  m.touch=force*sin(land*5.9f)*(1-land)*(1-land);
  if(load){
   float t=reloadPhase();
   m.turn=ease01(t/.26f)*(1-ease01((t-.68f)/.32f));
   m.reach=ease01((t-.025f)/.18f)*(1-ease01((t-.795f)/.185f));
   m.unlock=ease01((t-.09f)/.12f)*(1-ease01((t-.79f)/.12f));
   m.draw=ease01((t-.21f)/.21f)*(1-ease01((t-.58f)/.21f));
   m.spin=ease01((t-.26f)/.48f);
   m.lock=sin(3.14159265f*limit((t-.79f)/.115f,0,1));
   m.seal=ease01((t-.33f)/.12f)*(1-ease01((t-.59f)/.13f));
  }
  return m;
 }
 Guard guards[6]={};Bolt bolts[12]={};
 Game(){spawn();}
 V eye()const{return p+V{0,1.65f,0};}
 V front()const{return {sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch)};}
 V heart()const{return {2.5f*sin(clock*.52f),21.4f+.68f*sin(clock*1.6f)-67.f*(1-rise()),104.f+1.7f*cos(clock*.55f)};}
 bool alive()const{return boss>0;}
 bool bare()const{return stage==2&&!rising()&&!storm()&&(phase==3||exposed>clock);}
 float center()const{return -134.5f+room*24.f;}
 float baseZ()const{return -74.5f+room*40.f;}
 int padCount()const{return room==0?2:room==1?3:1;}
 float padTime()const{return 8.f;}
 bool ready()const{return pad>=padCount();}
 bool crossed()const{return stage==2||(stage==1&&ready());}
 static constexpr float lip=24.5f,span=40.f-lip,bridgeHalf=1.9f;
 float bridgeLength()const{return stage==1?span*limit((pad+progress/padTime())/padCount(),0,1):0;}
 bool revealing()const{return stage==0&&room==0&&round==3&&!gate;}
 bool needsPad()const{return stage==1&&room==0&&checkpoint==4&&!ready();}
 V plate()const{return {pad==0?-2.5f:2.5f,0,baseZ()+22};}
 float radius()const{return 1.95f;}
 bool onPad()const{return needsPad()&&ground&&(plate()-p).len()<radius();}
 float drift(int i,float t)const{return room==2&&i>=1&&i<=3?1.55f*sin(t*1.12f+i*1.8f):0.f;}
 Tile tile(int i)const{
  if(!i)return {{0,0,baseZ()+.9f},7,2.25f};
  Tile a=platforms[i];a.center.z+=baseZ()-14;
  if(room==0){a.center.x=a.center.y=0;a.w=14.8f;}
  if(room==1)a.center.x*=-1;
  if(room==2&&i<4){a.center.x=drift(i,clock);a.w=5.3f;}
  if(i==4)a.w=10;
  return a;
 }
 V stone(int i)const{
  if(stage==0)return {i==0?-6.6f:6.6f,2.9f,center()+7.2f};
  if(stage==1)return {i==1?-4.8f:i==0?4.8f:0.f,i==2?8.5f:5.f,baseZ()+30.f+3*sin(clock+i)};
  if(phase==0)return heart()+V{i==5?-24.f:24.f,-8.f+2.1f*sin(clock*1.25f+i*3),-10.f};
  float a=clock*.56f+(i-5)*1.57079633f;
  return heart()+V{19.f*cos(a),15.f*sin(a),-11.f};
 }
 float nodeSize()const{return stage==2?(phase==0?3.6f:2.45f):sailing()?2.4f:.86f;}
 bool usable(int i)const{
  if(stage==0)return revealing()&&i<2;
  if(stage==1)return sailing()&&round==2&&pad==i&&i<3;
  return alive()&&!bare()&&!rising()&&i>=5&&nodeHP[i]>0;
 }
 void resetNodes(){
  for(int i=5;i<9;i++)nodeHP[i]=phase==0&&i<7?24:phase==2?14:0;
 }
 // Returns a horizontal bearing to an off-screen objective.
 float guide(float* meters=nullptr,V* waypoint=nullptr)const{
  if(meters)*meters=0;
  V bearing;float best=999;
  if(moored())bearing={0,0,baseZ()+(p.z<baseZ()+deckEdge&&std::abs(p.x)>2.25f?deckEdge:gangwayEnd+.9f)};
  else if(sailing()&&curtain)bearing={safeX,0,p.z};
  else if(hasGoal()&&(!chase()||!left()))bearing=goal();
  else if(needsPad()&&!onPad())bearing=plate();
  else if(stage==1&&!sailing()&&!crossed()&&checkpoint<4)bearing=tile(checkpoint+1).center;
  else if(stage==1&&!sailing()&&crossed())bearing={0,0,baseZ()+40};
  else if(stage==0&&gate)bearing={0,0,center()+12};
  else if(bare())bearing=heart();
  else{
   for(int i=0;i<9;++i)if(usable(i)&&timer[i]<=clock){
    float dist=(stone(i)-p).len();
    if(dist<best){bearing=stone(i);best=dist;}
   }
   if(best>998)for(const auto& e:guards)if(e.awake&&e.life){
    float dist=(e.p-p).len();
    if(dist<best){bearing=e.p;best=dist;}
   }
   if(best>998)return 0;
  }
  if(waypoint)*waypoint=bearing;
  V d=bearing-p;if(meters)*meters=d.len();
  float delta=std::atan2(d.x,d.z)-yaw;
  return std::atan2(sin(delta),cos(delta));
 }
 int left()const{int n=0;for(const auto& e:guards)if(e.life>0)n++;return n;}
 void cue(int n,float duration=3){line=n;subtitle=clock+duration;}
 void clear(){for(auto &b:bolts)b.until=0;}
 void resetTargets(){for(float& t:timer)t=0;order=0;}
 void heal(int n){
  int before=shield;shield=shield+n>100?100:shield+n;
  if(shield>before&&(shield==100||n>=12||clock-repair>4))repair=clock;
 }
 V escort(int i)const{
  // Fly inside the open channel between the two rows of rigging.
  return {(i%2?1.f:-1.f)*((i<2?4.25f:1.65f)+.78f*sin(clock*.86f+i)),
          3.6f+.65f*i+.61f*sin(1.42f*clock+i),
          baseZ()+16.f+i*2.f+sin(clock+i)*2+31*(1-ease01(voyage/2.5f))};
 }
 // Fix the approach axis for a whole wave so turning the camera cannot drag the group.
 void formation(){
  if(stage==1||(stage==0&&!room&&!round))return;
  V mid{};
  int count=0;
  for(const auto& e:guards)if(e.life){mid=mid+e.p;++count;}
  if(count<2)return;
  V axis=mid*(1.f/count)-p;axis.y=0;
  axis=axis.len()<1.f?V{0,0,1}:axis.unit();
  const V side{axis.z,0,-axis.x};
  for(auto& e:guards)if(e.life){
   e.attackLine=axis;
   if(e.role==Role::Hunter)e.flank=(e.p-p).dot(side)<0?-1:1;
  }
  // Two hunters always separate, even if both appeared on the same side of the player.
  int first=0;
  for(auto& e:guards)if(e.flank){if(first)e.flank=-first;else first=e.flank;}
 }
 V guardGoal(int i)const{
  const Guard& e=guards[i];
  const V axis=e.attackLine,side{axis.z,0,-axis.x};
  const float reach=stage==2?24.f:8.55f;
  const float nearZ=stage==2?47.f:center()-8.65f,farZ=stage==2?83.f:center()+8.65f;
  V goal=p+axis*6.6f;
  if(e.flank){
   const float d=stage==2?9.f:6.9f;
   goal=p+side*(d*e.flank)+axis*(2.05f+.58f*sin(clock*1.31f+i));
   // Slip along a wall instead of hovering directly over a cornered player.
   V edge{limit(goal.x,-reach,reach),0,limit(goal.z,nearZ,farZ)};
   V dist=edge-p;dist.y=0;
   if(dist.len()<4.3f)goal=goal+axis*3.25f;
  }else if(e.role==Role::Weaver){
   float nearest=1e6f;
   goal=p+axis*9.f+side*(i%2?3.f:-3.f);
   for(const auto& ally:guards)if(ally.life&&ally.role==Role::Shield&&!ally.stripped()){
    V r=ally.p-e.p;
    if(r.dot(r)<nearest){
     nearest=r.dot(r);goal=ally.p+axis*3.25f+side*(i%2?2.85f:-2.85f);
    }
   }
  }else goal=goal+side*(e.stripped()?3.5f*sin(clock*1.3f+i):(stage==2?(i==5?3.15f:-3.15f):0.f)+1.45f*sin(clock*.92f+i));
  return {limit(goal.x,-reach,reach),0,limit(goal.z,nearZ,farZ)};
 }
 void spawn(){
  for(auto& e:guards)e={};
  const int count=stage==0?(room==0?(round==0?3:round==1?4:5):room==1?5:6):
                  stage==1?(room==0?3:room==1?4:5):6;
  for(int i=0;i<count;i++){
   float side=i%2?1.f:-1.f;
   V at=stage==0?V{side*(i<2?5.2f:i<4?8.2f:3.25f),2.3f+i*.55f,center()+(i<2?6.f:i<4?1.f:3.4f)}:
      stage==1?V{side*(i<2?3.3f:i<4?4.55f:1.1f),3.45f+.56f*i,baseZ()+(checkpoint==4?28.f+i*1.75f:10.f+i*2.75f)}:
      V{side*(i<2?8.f:17.f),3.f+i*.94f,69.f+i*2.65f};
   int health=stage==0?11+room*2+(i==count-1?3:0):stage==1?11+room*2:10;
   if(sailing()){
    health=round==0?15:round==1?18:12;
    at=escort(i);
   }
   if(stage==2)health=16;
   if(elite(i)){health=64;at={0,4,center()+6};}
   const Role type=roleFor(i);
   if(type==Role::Hunter)health-=1;
   if(type==Role::Shield)health-=2;
   guards[i]={at,health*hpUnit,clock+(type==Role::Weaver?1.9f:2.7f)+i*.67f,true};
   guards[i].role=type;guards[i].capacity=health*hpUnit;
   if(stage!=1&&!elite(i)&&(type==Role::Shield||(type==Role::Scout&&(round||room||stage||i==2)))){
    deploy(i);
   }
  }
  formation();
  nextAdd=clock+7;
 }
 void home(){
  if(stage==0)p={0,0,center()-7};
  else if(stage==1)p=sailing()?V{0,0,baseZ()+4}:tile(checkpoint).center;
  else p={0,0,50};
  yaw=0;pitch=stage==2?.34f:0;velocity={};ground=true;grace=.105f;buffer=cd=dash=0;
 }
 void sector(int s,int index){
  detonate=0;lookAt=tapUntil=rippleAt=burstAt=arcAt=-10;
  for(auto& d:shards)d={};
  chain=0;danger=lastKill=weakHit=deflect=-10;
  stage=s;room=index;checkpoint=0;gate=false;opening=0;round=0;nextGroup=0;
  pad=0;progress=0;resetTargets();clear();heal(32);
  for(auto& item:numbers)item={};
  if(s==0)cue(index==1?12:13,4);
  if(s==1){cue(index==0?3:index==1?14:18,4);if(index==0)voyage=rampTime=0;if(index==2){voyage=70;rampTime=1.25f;}}
  if(sailing()){nextHazard=0;curtain=voyage=rampTime=0;sound=6;for(int i=0;i<3;i++)nodeHP[i]=15;}
  if(s==2){
   for(auto& e:guards)e={};
   checkpoint=5;arrived=clock;cue(4,5);nextWave=clock+7;nextMark=clock+10;nextSweep=clock+14;
   sound=13;resetNodes();pitch=.35f;yaw=0;
  }else spawn();
 }
 void startBoss(){sector(2,0);home();}
 void damage(int n,V source={}){
  if(immune>clock||cd>3.7f||!alive()||rising())return;
  incoming=source;danger=source.len()>.01f?clock:-10;
  injury=clock+.35f;shield-=n;immune=clock+.62f;regen=clock+4;sound=3;
  if(shield<=0){
   broken=clock;repair=clock+.48f;revives++;shield=100;immune=clock+2;clear();home();ammo=capacity();load=wave=warning=sweep=0;
   if(stage==2){nextWave=clock+4;nextMark=clock+2;nextSweep=clock+7;}
   cue(9,2);
  }
 }
 void unlock(){gate=true;cue(2);clear();heal(22);sound=2;}
 void openCore(){
  exposed=clock+22;wave=warning=sweep=0;clear();cue(phase?6:5);
  nextWave=clock+2.8f;nextMark=clock+1.65f;nextSweep=clock+5;
  sound=4;shock=clock+.32f;
 }
 void feedback(V q,int kind){
  impactAxis=front();gildedHit=weakHit==clock;platedHit=deflect==clock;
  impact=q;burst=clock+.22f;blast=kind;hit=clock+.125f;
  if(kind==2){sound=11;shock=clock+.125f;}
  if(kind==1)sound=10;
  if(kind==3)sound=12;
 }
 void crystal(int i,int power=1){
  if(!usable(i)||timer[i]>clock)return;
  if(stage==2){
   nodeHP[i]=nodeHP[i]>power?nodeHP[i]-power:0;feedback(stone(i),nodeHP[i]?1:2);
   for(int j=5;j<9;j++)if(nodeHP[j]>0)return;
   openCore();return;
  }
  feedback(stone(i),2);
  if(sailing()){
   nodeHP[i]=nodeHP[i]>power?nodeHP[i]-power:0;if(nodeHP[i]>0){feedback(stone(i),1);return;}
   pad++;sound=2;cue(ready()?10:19);return;
  }
  timer[i]=clock+12;sound=2;
  if(timer[0]>clock&&timer[1]>clock)unlock();
 }
 void strike(int power=shotPower){
  if(!alive()||rising())return;
  if(!bare()){feedback(heart(),3);return;}
  const int floorHP=maxBoss-(phase+1)*link;
  const int previous=boss;
  boss=boss-power>floorHP?boss-power:floorHP;
  record(heart(),9,previous-boss,boss==floorHP);
  feedback(heart()+V{0,0,-6},1);gildedHit=true;sound=14;
  if(phase<3&&boss==floorHP){
   rupture[phase]=clock;++phase;stagger=clock+1;exposed=wave=warning=sweep=0;nextWave=clock+2;
   nextMark=clock+1.65f;nextSweep=clock+4;heal(36);sound=4;shock=clock+.48f;cue(phase==3?7:phase==2?20:11,4);
   resetTargets();resetNodes();if(phase==1)spawn();
   if(phase==3){nextFall=clock+.6f;for(auto& e:guards)e={};cue(27,4);}
  }
  if(phase==3&&((previous>400&&boss<=400)||(previous>200&&boss<=200)))overcharge();
  if(boss==0){
   dead=clock;wave=warning=sweep=pulseAt=0;clear();cue(8,7);sound=5;shock=clock+.64f;
   for(auto& e:guards)if(e.life&&e.awake){e.life=0;e.awake=false;e.fall=clock+.65f;}
  }
 }
 void shoot(){
  if(!ammo||load||clock<nextShot||!alive())return;
  lookAt=tapUntil=-10;
  ++roundsFired;--ammo;flash=clock+.1f;nextShot=clock+(weapon==1?.55f:weapon==2?.37f:.126f);sound=1;if(!ammo)load=clock+1.2f;
  const V dir=front();float best=135;int target=-1;
  auto intersect=[&](V pos,float size,int index){
   V d=pos-eye();float depth=d.dot(dir),q=size*size-(d.dot(d)-depth*depth);
   if(q>=0&&depth>0&&depth-sqrt(q)<best){best=depth-sqrt(q);target=index;}
  };
  for(int i=0;i<9;i++)if(usable(i))intersect(stone(i),nodeSize(),i);
  for(int i=0;i<6;i++)if(guards[i].awake&&guards[i].life){
   const auto& e=guards[i];
   if(!e.body.active){intersect(e.p,elite(i)?1.85f:.78f,10+i);continue;}
   intersect(e.p,braced(i)?.64f:.47f,10+i);
   intersect(e.p+V{0,.49f,0},.27f,10+i);
   intersect(e.p-V{0,.46f,0},.36f,10+i);
   for(int leg=0;leg<2;leg++)intersect(e.body.sole[leg]+V{0,.34f,0},.284f,10+i);
  }
  if(stage==2&&!rising())intersect(heart(),titan*.94f,9);
  beam=clock+.053f;const V right{cos(yaw),0,-sin(yaw)};
  const V up{-sin(yaw)*sin(pitch),cos(pitch),-cos(yaw)*sin(pitch)};
  trailStart=eye()+dir*1.06f+right*(.16f*(1-aim))-up*(.155f-.023f*aim);
  trailEnd=eye()+dir*best;
  if(target<0)return;
  if(target<9){if(timer[target]<=clock)gainFlux(weapon?3:1);crystal(target,weapon?3:1);return;}
  if(target==9){if(bare())gainFlux(weapon?3:1);strike(weapon==1?39:weapon==2?35:shotPower);return;}
  if(armored(target-10)){feedback(trailEnd,3);return;}
  const V toward=guards[target-10].p-eye();
  const float offset=(toward-dir*dir.dot(toward)).len();
  const V skull=toward+V{0,.49f,0};
  const bool head=guards[target-10].body.active&&(skull-dir*dir.dot(skull)).len()<.258f;
  const bool weak=head||(vulnerable(target-10)&&offset<(elite(target-10)?.71f:.33f));
  const bool plated=weapon!=2&&!head&&braced(target-10);
  const int power=weapon==2?(weak?64:35):weapon==1?(weak?48:plated?21:39):(weak?16:plated?5:shotPower);
  wound(target,dir,trailEnd,power,weak,plated);
  gainFlux(weak?4:weapon?3:1);
  if(weapon==1){
   rippleAt=clock;ripple=trailEnd;
   splash(ripple,4.2f,25,target-10);
  }
 }
 void wound(int target,V dir,V point,int power,bool weak=false,bool plated=false){
  Guard &e=guards[target-10];
  if(!e.life||!e.awake)return;
  if(armored(target-10)){feedback(point,3);return;}
  const int before=e.life;
  if(weak){weakHit=clock;++criticals;if(grenadeReady>clock)grenadeReady=grenadeReady>clock+.4f?grenadeReady-.4f:clock;}
  if(plated)deflect=clock;
  e.life=e.life>power?e.life-power:0;
  e.hitAxis=dir;
  if(!e.life&&e.role==Role::Shield&&!e.stripped()){
   e.fracture=clock;e.breakOrigin=e.p;e.breakSide=V{dir.z,0,-dir.x}.unit();
  }
  if(e.life&&!storm()){
   bool broke=false;
   if(e.role==Role::Shield&&!e.stripped()&&e.capacity>0&&2*e.life<=e.capacity){
    e.fracture=clock;e.breakOrigin=e.p;e.breakSide=V{dir.z,0,-dir.x}.unit();broke=true;
   }
   if(e.body.active&&e.body.armed&&(weak||broke)){
    e.body.armed=false;e.body.lift=0;e.stumble=clock;e.next=clock+1.22f;e.delay=.26f;
   }
   // One interrupt per attack. Preserve the whole existing precision window.
   if(!elite(target-10)&&(broke||weak)&&e.delay==0){
    e.stumble=clock;e.delay=broke?.39f:.26f;e.next+=e.delay;
   }else if(broke)e.stumble=clock;
  }
  record(e.p,target,before-e.life,!e.life,weak);
  if(!e.life&&storm()&&++fragments==12){
   cue(7,4);heal(40);
   warning=sweep=wave=0;nextMark=clock+4;nextWave=clock+5;nextSweep=clock+6;
   for(auto& shard:guards){shard.life=0;shard.awake=false;shard.fall=clock;}
  }
  e.hurt=clock+.125f;feedback(point,e.life?1:2);
  if(!e.life){
   shards[kills%3]={e.p,dir,clock};
   chain=clock-lastKill<=3.25f?chain+1:1;lastKill=clock;if(chain>bestChain)bestChain=chain;
   e.awake=false;e.fall=stage==2&&phase==3?clock:clock+.65f;++kills;heal(12);sound=11;
  }
 }
 // Each receiver keeps its own magazine. Swapping never skips recovery.
 int weapon=0,rounds[3]={40,8,12},flux=0,arcCount=0;
 float swapped=-10,grenadeReady=0,wardReady=0,wardAt=-10,arcAt=-10,denied=-10;
 float detonate=0,burstAt=-10,rippleAt=-10;
 V launch{},payload{},ripple{},arcStart{},arcEnd[6]{};
 int capacity()const{return weapon==1?8:weapon==2?12:magazine;}
 float field()const{return weapon==2?49.f:weapon==1?87.f:76.f;}
 float lensFov()const{return previousField+(field()-previousField)*ease01((clock-swapped)/.19f);}
 void gainFlux(int amount){flux=flux+amount>100?100:flux+amount;}
 void equip(int index){
  if(index<0||index>2||index==weapon)return;
  previousField=lensFov();rounds[weapon]=ammo;weapon=index;ammo=rounds[weapon];load=ammo?0:clock+1.2f;
  swapped=clock;lookAt=tapUntil=-10;flash=beam=0;
  if(nextShot<clock+.22f)nextShot=clock+.22f;
 }
 void splash(V centerPoint,float radiusM,int power,int except=-1){
  for(int i=0;i<6;i++){
   auto& e=guards[i];
   if(i!=except&&e.life&&e.awake&&(centerPoint-e.p).len()<=radiusM)
    wound(i+10,(e.p-eye()).unit(),e.p,power);
  }
 }
 void powers(Input in){
  if(in.ward&&clock>=wardReady){
   wardReady=clock+14;wardAt=clock;heal(35);clear();
   if(immune<clock+1.15f)immune=clock+1.15f;
  }
  if(in.grenade&&clock>=grenadeReady){
   launch=eye()+V{0,-.28f,0};const V dir=front();
   payload=eye()+dir*22;
   float best=.89f;
   for(int i=0;i<6;i++){
    const auto& e=guards[i];const V delta=e.p-eye();
    const float score=dir.dot(delta.unit());
    if(e.awake&&e.life&&!armored(i)&&score>best&&delta.len()<60){
     best=score;payload=e.p;
    }
   }
   if(best==.89f&&bare()&&dir.dot((heart()-eye()).unit())>.93f)payload=heart();
   if(payload.y<.25f)payload.y=.25f;
   detonate=clock+.38f;grenadeReady=clock+9;
  }
  if(detonate&&clock>=detonate){
   detonate=0;burstAt=clock;splash(payload,5.6f,68);
   if(bare()&&(payload-heart()).len()<7)strike(68);
  }
  if(!in.surge||flux<100||!alive())return;
  arcStart=eye()+V{0,-.36f,0}+front()*.88f;arcCount=0;
  if(bare()&&front().dot((heart()-eye()).unit())>.64f){
   arcEnd[arcCount++]=heart();strike(152);
  }else{
   for(int i=0;i<6;i++){
    const auto& e=guards[i];const V direction=(e.p-eye()).unit();
    if(e.life&&e.awake&&!armored(i)&&direction.dot(front())>.53f){
     arcEnd[arcCount++]=e.p;wound(i+10,direction,e.p,116);
    }
   }
  }
  if(arcCount){arcAt=clock;flux=0;++surges;}else denied=clock;
 }
 void move(Input in,float dt){
  if(in.recall&&stage!=2)home();
  V dir{in.side*cos(yaw)+in.forward*sin(yaw),0,in.forward*cos(yaw)-in.side*sin(yaw)};
  if(dir.len()>1)dir=dir.unit();
  if(in.dash&&cd<=0){
   // Bind to the exact strike. A cancelled attack cannot award a later dodge.
   evadeTarget=precisionReady()?incomingAt():-1;
   cd=4;dash=.15f;rush=dir.len()>.01f?dir:V{sin(yaw),0,cos(yaw)};}
  if(in.jump)buffer=.14f;
  auto jump=[&](){if(grace>0&&buffer>0){velocity.y=8.65f;ground=false;buffer=grace=0;}};
  jump();
  float gain=1-std::exp(-dt*(ground?24.f:dir.len()>0?9.f:2.1f));
  velocity.x+=(dir.x*7.8f-velocity.x)*gain;velocity.z+=(dir.z*7.8f-velocity.z)*gain;
  const float oldZ=p.z;
  p.x+=(dash>0?rush.x*19:velocity.x)*dt;p.z+=(dash>0?rush.z*19:velocity.z)*dt;
  dash-=dt;cd=limit(cd-dt,0,4);
  if(stage==0){
   p.z=limit(p.z,center()-11.8f,center()+(opening>2.4f?12.2f:10.8f));
   p.x=limit(p.x,-10.9f,10.9f);
   if(room==2&&p.z>center()+10)p.x=limit(p.x,-3.15f,3.15f);
   if(p.z>=center()+12){
    if(room<2)sector(0,room+1);else sector(1,0);
   }
  }
  if(sailing()){
   const float z=baseZ();
   const bool onRamp=moored()&&oldZ>z+deckEdge;
   p.x=limit(p.x,onRamp?-2.25f:-7.1f,onRamp?2.25f:7.1f);
   if(moored()&&std::abs(p.x)<=2.25f){
    if(p.z>=z+gangwayEnd)stepAshore();
   }else if(p.z>z+deckEdge)p.z=z+deckEdge;
   if(p.z<z)p.z=z;
  }else if(stage==1){
   if(room==2&&ground&&checkpoint>0&&checkpoint<4)p.x+=drift(checkpoint,clock)-drift(checkpoint,clock-dt);
   if(p.z<baseZ())p.z=baseZ();
   if(room==0){
    p.x=limit(p.x,-7.08f,7.08f);
    const float edge=baseZ()+lip;
    if(oldZ<=edge&&(!ready()||std::abs(p.x)>bridgeHalf+.12f)&&p.z>edge-.22f)p.z=edge-.22f;
   }
   if(p.z>=baseZ()+40&&crossed()&&std::abs(p.x)<=3.6f&&p.y>=-.01f){
    if(room==2)sector(2,0);else sector(1,room+1);
   }
  }
  if(stage==2){p.x=limit(p.x,-26.f,26.f);p.z=limit(p.z,45.6f,84.f);}
  if(stage==0)for(int i=0;i<2;i++){
   V off=p-stone(i);off.y=0;
   if(off.len()<1.03f)p=p+off.unit()*(1.03f-off.len());
  }
  float y=p.y;velocity.y-=23.5f*dt;p.y+=velocity.y*dt;ground=false;
  if(velocity.y<=0){
   if((stage!=1||sailing())&&p.y<=0){p.y=velocity.y=0;ground=true;}
   if(stage==1&&!sailing()){
    if(room==0){
     // One paved surface. The old stepping stones are only respawn markers here.
     const float along=p.z-baseZ();
     if(y>=0&&p.y<=0&&along<=lip){
      ground=true;p.y=velocity.y=0;
      const int reached=along>=18.8f?4:along>=13?3:along>=7?2:along>=2?1:0;
      if(reached>checkpoint){checkpoint=reached;if(reached==4){cue(15,4);spawn();}}
     }
    }else for(int i=0;i<=4;i++){
     auto a=tile(i);V r=p-a.center;
     if(y>=a.center.y&&r.y<=0&&std::abs(r.x)<=a.w*.5f+.15f&&std::abs(r.z)<=a.d*.5f+.15f){
      ground=true;velocity.y=0;p.y=a.center.y;
      if(i>checkpoint&&std::abs(r.z)<a.d*.5f-.14f){checkpoint=i;if(i==4){cue(24);spawn();}}
      break;
     }
    }
    if(ready()&&y>=0&&p.y<=0&&std::abs(p.x)<=bridgeHalf+.12f&&p.z>=baseZ()+lip-.05f&&p.z<=baseZ()+40.1f){
     ground=true;p.y=velocity.y=0;
    }
   }
  }
  grace=ground?.105f:grace-dt;jump();buffer-=dt;
  if(p.y< -4){home();cue(9,1.4f);revives++;}
 }
 void objectives(float dt){
  if(sailing()){cruise(dt);return;}
  if(stage==0&&!gate){
   if(room==0&&round<3&&!left()){
    if(!nextGroup){
     if(++round==3){cue(16);clear();heal(25);}
     else{nextGroup=clock+1.1f;heal(22);}
    }else if(clock>=nextGroup){nextGroup=0;spawn();}
   }
   if(room==1&&order==3&&!left())unlock();
   if(room==2&&!guards[0].life)unlock();
  }
  if(hasGoal()){
   V off=goal()-p;off.y=0;
   if(off.len()<2.75f&&(!chase()||!left())){
    sound=2;heal(15);
    if(relay()){order++;cue(order==3?22:21,1.5f);}
    else{
     seals++;
     if(seals==4)openCore();
     else{cue(21,1.3f);if(seals==2&&!left())spawn();}
    }
   }
  }
  if(onPad()){
   progress+=dt;
   if(progress>=padTime()){
    pad++;progress=0;sound=2;heal(20);
    if(ready()){cue(10);clear();}else cue(17,1.6f);
   }
  }
  if(carrier()&&!left()){pad=1;cue(10);sound=2;clear();}
  if(needsPad()&&!left()&&clock>=nextAdd)spawn();
  if(shield<100&&regen<clock){heal(1);regen=clock+.32f;}
 }
 void mend(int i){
  auto& w=guards[i];int best=-1;float loss=0;
  for(int j=0;j<6;j++){
   const auto& a=guards[j];
   if(i==j||!a.life||!a.awake||a.capacity<=0||elite(j)||(a.p-w.p).len()>16.f)continue;
   float need=1-float(a.life)/a.capacity;
   if(need>loss){best=j;loss=need;}
  }
  if(best<0)return;
  auto& a=guards[best];
  a.life+=a.capacity-a.life>19?19:a.capacity-a.life;
  w.ally=best;w.pulse=clock;
 }
 #include "InfantryAI.inl"
 void enemies(float dt){
  if(storm()&&clock>=nextFall){
   for(int i=0;i<6;i++)if(!guards[i].life&&guards[i].fall<=clock){
    float s=(fragments+left())%2?-1.f:1.f;
    guards[i]={{s*(8+12*std::abs(sin(clock))),19+6*sin(clock),86},8*hpUnit,clock+6,true};
    nextFall=clock+2.75f;break;
   }
  }
  for(int i=0;i<6;i++){
   auto &e=guards[i];
   if(!e.life){e.awake=false;continue;}
   if(stage==1&&!sailing()&&checkpoint<4&&p.z<baseZ()+3)continue;
   if(storm()){
    e.p=e.p+(eye()-e.p)*(dt/limit(e.next-clock,.1f,6));
    if(e.next<=clock){damage(24,e.p-eye());e.life=0;e.awake=false;e.fall=clock+.28f;shock=clock+.18f;}
    continue;
   }
   if(e.body.active){infantry(i,dt);continue;}
   const bool hunter=e.role==Role::Hunter;
   const float age=clock-e.discharge;
   if(sailing())e.p=escort(i);
   else if(stage==1&&hunter&&age<=1.41f)e.p=e.diveFrom;
   if(elite(i)){e.p={3.6f*sin(clock*.85f),3.85f+.7f*sin(clock*1.3f),center()+6.3f};}
   else if(stage!=1){
    V d=p-e.p;d.y=0;V f=d.unit();
    float speed=i%2?2.f:1.28f;
    if(e.attackLine.dot(e.attackLine)>.5f&&e.role!=Role::Scout){
     V approach=guardGoal(i)-e.p;approach.y=0;
     V steer=approach*1.6f;
     for(const auto& other:guards)if(&other!=&e&&other.life){
      V gap=e.p-other.p;gap.y=0;
      if(gap.dot(gap)<6.25f)steer=steer+gap.unit()*((2.5f-gap.len())*3.6f);
     }
     float pace=hunter?4.65f:e.role==Role::Weaver?3.1f:2.42f;
     if(e.next-clock<.54f)pace*=.36f;
     if(clock-e.stumble<.265f)pace=0;
     e.p=e.p+steer.unit()*(limit(steer.len(),0,pace)*dt);
    }else e.p=e.p+(f*limit(d.len()-(i%2?5.8f:8.6f),-1.7f,2.2f)+V{f.z,0,-f.x}*(sin(clock*1.24f+i*4)*speed))*dt;
    e.p.x=limit(e.p.x,stage?-24.f:-9.2f,stage?24.f:9.2f);e.p.z=limit(e.p.z,stage?47.f:center()-9,stage?83.f:center()+9);
    e.p.y=2.1f+.42f*sin(clock*1.9f+i)+.52f*(i%2);
   }
   if(hunter&&age<1.38f){
    const float dive=ease01(age/.49f)*(1-ease01((age-.49f)/.89f));
    if(stage==1){
     e.p.y-=1.25f*dive;
     e.p.z-=limit(e.p.z-p.z-3,0.f,4.2f)*dive;
    }else e.p=e.diveFrom+(e.diveTo-e.diveFrom)*dive;
   }
   if(e.next<=clock){
    e.discharge=clock;e.delay=0;
    if(hunter){
     e.diveFrom=e.p;
     V path=p+V{0,1.45f,0}-e.p;
     e.diveTo=e.p+path.unit()*limit(path.len()-2.6f,0,6);
    }
    if(e.role==Role::Weaver)mend(i);
    for(auto &b:bolts)if(b.until<=clock){b={e.p,(p+V{0,1.16f,0}-e.p).unit()*(hunter?10.6f:stage==1?8.2f:7.4f),clock+3};discharge=e.p;++enemyVoice;break;}
    e.next=clock+(elite(i)?1.05f:stage==1?4.3f:3.5f)+.17f*i;
   }
  }
  for(auto &b:bolts)if(b.until>clock){
   b.p=b.p+b.v*dt;V r=b.p-p;
   if(r.x*r.x+r.z*r.z<.25f&&r.y>-.1f&&r.y<1.9f){b.until=0;damage(stage==2?9:10,b.v*(-1.f));}
  }
 }
 void duel(float dt){
  if(pulseAt>0){
   if(clock>=pulseAt){
    pulseAt=0;lastPulse=clock;shock=clock+.23f;
    clearedPulse=p.y>=.4f||cd>3.7f;
    if(clearedPulse)heal(14);else damage(28);
   }
   return;
  }
  if(exposed&&clock>=exposed){
   exposed=0;resetNodes();if(phase==1)seals=3;
   cue(23,2);
  }
  if(clock>=nextWave){
   wave=.2f;waveHit=false;nextWave=clock+(phase==3?3.65f:6.1f);
   shock=clock+.21f;sound=15;
  }
  if(wave>0){
   wave+=waveSpeed()*dt;
   if(!waveHit&&std::abs(waveGap())<.65f&&p.y<.4f&&cd<3.7f){waveHit=true;damage(22);}
   if(wave>51)wave=0;
  }
  if(clock>=nextMark&&sweep<=0){mark=p;mark.y=.09f;warning=clock+palmWind;nextMark=clock+(phase==3?3.9f:5.7f);}
  if(warning&&clock>=warning){lastSlam=clock;shock=clock+.25f;sound=15;finishAttack(warning,30,mark-p);warning=0;}
  if(phase>=1&&clock>=nextSweep&&warning<=0&&clock-lastSlam>.58f){sweep=clock+sweepWind;sweepX=p.x;nextSweep=clock+(phase>=2?5.9f:8.3f);sound=8;}
  if(sweep&&clock>=sweep){lastSweep=clock;shock=clock+.3f;sound=15;finishAttack(sweep,32,{sweepX-p.x,0,0});sweep=0;}
 }
 void step(Input in,float dt=1.f/120){
  clock+=dt;if(!alive())return;
  if(gate)opening=limit(opening+dt*6,0,8);
  if(rising()){
   if(in.jump){float delta=5.41f-age();arrived-=delta;nextWave-=delta;nextMark-=delta;}
   velocity={};p.y=0;ground=true;return;
  }
  const float fallSpeed=-velocity.y;
  const bool falling=!ground;
  const int previousRevives=revives;
  move(in,dt);
  if(falling&&ground&&fallSpeed>3&&previousRevives==revives&&!in.recall){
   landing=clock;force=limit(fallSpeed/9,.3f,1.25f);
  }
  objectives(dt);enemies(dt);
  if(stage==2)duel(dt);
  if(load&&clock>=load){ammo=capacity();load=0;sound=2;}
  if(in.slot)equip(in.slot-1);
  powers(in);
  if(in.load&&ammo<capacity()&&!load)load=clock+1.2f;
  if(in.inspect&&!load&&aim<.02f&&cd<3.7f&&clock>=nextShot)lookAt=inspectAmount()>.05f?-10:clock;
  if(in.fire||in.dash||load||aim>.02f||in.grenade||in.ward||in.surge)lookAt=-10;
  // Capture only a fresh click in the last 75 ms of recovery, never a held trigger on release.
  if(in.tap&&(!load||load-clock<=.075f)&&nextShot-clock<=.075f)tapUntil=clock+.075f;
  if(in.fire||tapUntil>=clock)shoot();
 }
};
}
