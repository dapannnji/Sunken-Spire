// Floor combat on the two continuous arenas. Distances are in metres.
 static V floorVec(V v){return {v.x,0,v.z};}
 static V facing(float a){return {sin(a),0,-cos(a)};}
 static V lateral(float a){return {cos(a),0,sin(a)};}
 static float wrapAngle(float a){return std::atan2(sin(a),cos(a));}
 static constexpr float strikeReach=2.64f;
 float windup(int i)const{return guards[i].role==Role::Shield?.84f:.67f;}
 void deploy(int i){
  auto& e=guards[i];auto& b=e.body;
  b.active=true;b.nextFoot=i&1;
  e.p.y=1.46f;
  const V d=floorVec(p-e.p);
  b.bearing=std::atan2(d.x,-d.z);
  for(int j=0;j<2;j++)b.sole[j]=floorVec(e.p)+lateral(b.bearing)*(j?.222f:-.222f);
  e.next=clock+.6f;
 }
 // Move only the swinging foot. Predict the next contact in world space so the
 // planted boot does not slide when changing speed or turning.
 void gait(Guard& e,float dt){
  auto& b=e.body;
  const V side=lateral(b.bearing);
  const float speed=b.velocity.len();
  if(b.duration>0){
   b.u=limit(b.u+dt/b.duration,0,1);
   const float a=ease01(b.u);
   b.sole[b.nextFoot]=b.from*(1-a)+b.to*a;
   b.sole[b.nextFoot].y=(.117f+.088f*limit(speed*.25f,0,1))*sin(3.14159265f*b.u);
   if(b.u>=1){
    b.sole[b.nextFoot]=b.to;b.duration=0;b.u=0;
    b.lastStep=clock;b.nextFoot=1-b.nextFoot;
   }
  }
  if(b.duration==0){
   const float duration=limit(.59f/(speed+.055f),.148f,.31f);
   auto target=[&](int foot){return floorVec(e.p)+side*(foot?.222f:-.222f)+b.velocity*(duration*.98f);};
   if(speed<.24f&&(target(b.nextFoot)-b.sole[b.nextFoot]).len()<.14f)b.nextFoot=1-b.nextFoot;
   if((target(b.nextFoot)-b.sole[b.nextFoot]).len()>.14f){
    b.from=b.sole[b.nextFoot];b.to=target(b.nextFoot);
    b.duration=duration;b.u=0;
   }
  }
 }
 void infantry(int i,float dt){
  auto& e=guards[i];auto& b=e.body;
  const bool heavy=e.role==Role::Shield;
  const V d=floorVec(p-e.p);
  const float dist=d.len();
  const V dir=dist>.001f?d.unit():facing(b.bearing);
  const bool stunned=clock-e.stumble<.36f;
  if(b.armed&&clock>=e.next){
   // Committed attacks do not steer after the cue. Respect height, range,
   // lateral dodges, dash invulnerability and the normal respawn rules.
   b.armed=false;b.slash=clock;e.next=clock+(heavy?1.69f:1.28f);e.delay=0;
   if(!stunned&&p.y<1.16f&&dist<=strikeReach&&dir.dot(facing(b.bearing))>.64f)
    damage(heavy?19:14,e.p-p);
  }
  const float elapsed=clock-b.slash;
  if(!b.armed&&elapsed>.41f&&!stunned){
   const float turn=(heavy?3.04f:5.35f)*dt;
   b.bearing=wrapAngle(b.bearing+limit(wrapAngle(std::atan2(dir.x,-dir.z)-b.bearing),-turn,turn));
   if(clock>=e.next&&dist<2.28f&&dir.dot(facing(b.bearing))>.88f){
    bool free=true;
    for(const auto& other:guards)if(other.life&&other.body.active&&other.body.armed)free=false;
    if(free){b.armed=true;b.warningAt=clock;e.next=clock+windup(i);e.delay=0;}
   }
  }
  const bool guard=heavy&&!e.stripped()&&!b.armed&&elapsed>.99f&&!stunned&&dist<11.8f;
  b.lift=limit(b.lift+dt*(guard?3.9f:-6.5f),0,1);
  V desire{};
  if(!stunned&&!b.armed&&elapsed>.32f){
   const V tangent={-dir.z,0,dir.x};
   const float hand=i%2?1.f:-1.f;
   const bool recover=elapsed<.94f;
   if(recover)desire=dir*(-1.49f)+tangent*(hand*1.27f);
   else if(dist>2.02f){
    const float walk=heavy&&!e.stripped()?1.85f:2.28f;
    const float pace=dist>5.6f?(guard?2.42f:4.12f):walk;
    const float cut=!heavy&&dist>3.5f?hand*.49f:0;
    desire=(dir+tangent*cut).unit()*pace;
   }else if(dist<1.56f)desire=dir*(-2.2f);
   else desire=tangent*(hand*.61f);
   for(auto& other:guards)if(&other!=&e&&other.life&&other.body.active){
    const V gap=floorVec(e.p-other.p);
    if(gap.len()<1.74f)desire=desire+gap.unit()*((1.74f-gap.len())*3.5f);
   }
  }
  const V delta=desire-b.velocity;
  b.velocity=b.velocity+delta.unit()*limit(delta.len(),0,dt*(b.armed||stunned?33.f:17.f));
  const V previous=e.p;
  e.p=e.p+b.velocity*dt;
  V separation=floorVec(e.p-p);
  if(separation.len()<1.09f&&p.y<1.16f)e.p=e.p+(separation.len()>.001f?separation.unit():dir*(-1.f))*(1.09f-separation.len());
  if(stage==0){
   for(int j=0;j<2;j++){
    V gap=floorVec(e.p-stone(j));
    if(gap.len()<1.42f)e.p=e.p+gap.unit()*(1.42f-gap.len());
   }
  }
  e.p.x=limit(e.p.x,stage?-24.f:-9.45f,stage?24.f:9.45f);
  e.p.z=limit(e.p.z,stage?46.3f:center()-10.36f,stage?83.2f:center()+9.1f);
  const V moved=floorVec(e.p-previous);
  if(moved.len()<.00001f)b.velocity={};
  gait(e,dt);
 }
