// Camera-space rig, centimetres. All sockets use the same receiver transform.
  const int32 Weapon=Run.weapon;
  const int32 Receiver=Weapon?GunBase+22+(Weapon-1)*3:70;
  const int32 Optic=Weapon?Receiver+1:GunBase;
  const int32 Mechanism=Weapon?Receiver+2:GunBase+1;
  const auto Motion=Run.pose();
  const float Aim=Focus(),HipWeight=1-Aim;
  const float Reload=Motion.turn,Inspect=Run.inspectAmount()*HipWeight;
  const float Sweep=Inspect*FMath::Sin(3.88f*(Run.clock-Run.lookAt));
  const float Kick=Run.recoil(),Cycle=Run.boltCycle();
  const float Twist=FMath::Sin(Run.roundsFired*2.39996f);
  const float Rush=(Motion.lower+1.18f*(1-Dive::Game::ease01((Run.clock-Run.swapped)/.22f)))*(1-Reload);
  const float Sway=Motion.breathe*(1-Weight)*.44f;
  const float Touch=Motion.touch*(1-Reload);
  const float Bob=Weight*HipWeight;
  const float Air=FMath::Clamp(Run.velocity.y*.16f,-1.4f,1.4f)*HipWeight;
  const float Dry=Run.load&&!Run.ammo?Motion.lock:0;
  const float Settle=Motion.lock*(Weapon==1?1.54f:1.f);
  const FRotator Rest(1.95f+Kick*4.1f+Cycle*.93f+Reload*3.8f-Air-15*Rush-4*Touch+Sway+PitchLag-2.3f*Settle+Inspect*7,
    -13.6f-Reload*(Weapon==2?24:18)-11*Rush+Twist*.77f*Kick+YawLag-Inspect*39+Sweep*6,
    -Reload*(Weapon==1?21:14)+Kick*(1.23f+.67f*Twist)+Bob*FMath::Sin(Stride)+10*Rush+YawLag*.7f+Inspect*11+Sweep*19);
  const FVector Hip(57-Kick*4.45f-Cycle*1.08f-Settle*1.63f+3*Touch-Reload*3-Inspect*6,
    24.7f+Bob*FMath::Sin(Stride)+Sway+5*Rush-Inspect*15-Reload*6+YawLag*.37f,
    -17.9f+Kick*.87f+Reload*7.3f-Air+Bob*.65f*FMath::Cos(2*Stride)-7*Rush-4*Touch+Sway+Inspect*10.5f-Dry*1.5f);
  const FVector Lens(-14,0,15);
  const FQuat Pose=FQuat::Slerp(Rest.Quaternion(),FRotator(0,0,Kick*.58f).Quaternion(),Aim);
  const FVector Socket=FMath::Lerp(Hip+Rest.RotateVector(Lens*.88),FVector(35-Kick*1.3f,0,0),Aim);
  const FTransform Held(Pose,Socket-Pose.RotateVector(Lens*.88),FVector(.88));
  const FTransform Camera(Rot,Pos);
  // Permanent component IDs avoid rebuilding several thousand triangles on every weapon swap.
  auto Mount=[&](int32 Id,Dive::Shape Shape,const FQuat& Q,const FVector& At,const FVector& Scale,Dive::Tint Tint=Dive::Original){
   if(!Parts[Id]||Colors[Id]!=int32(Tint)+int32(Shape)*16)Submit({Id,Shape,{},Dive::one,{},Tint});
   else{Seen[Id]=true;Parts[Id]->SetVisibility(true);}
   Parts[Id]->SetWorldTransform(FTransform(Q,At,Scale)*Camera);
  };
  const FVector Uniform(.88);
  Mount(Receiver,Dive::Shape(Dive::AsterBody+Weapon),Pose,Held.GetTranslation(),Uniform);
  const float Advance=Dive::Game::ease01(Run.shotAge()/.112f);
  const float Index=30.f*((Run.roundsFired%12)-1.f+Advance)+180.f*Motion.spin;
  Mount(Optic,Weapon==1?Dive::BroadScope:Weapon==2?Dive::NarrowScope:Dive::Azimuth,
    Pose*FRotator(0,0,Weapon?0:Index).Quaternion(),Socket,Uniform);
  const float Pump=Cycle*(Weapon==2?6.5f:3.6f)+Motion.unlock*3.6f+Dry*1.8f;
  const float Feed=Weapon==1?60*(Run.roundsFired-1+Advance)+180*Motion.spin:0.f;
  Mount(Mechanism,Dive::Shape(Dive::AsterSlide+Weapon),Pose*FRotator(0,0,Feed).Quaternion(),
     Held.TransformPosition(FVector(-Pump,0,Weapon==1?0:Motion.unlock*.8f)),Uniform);
  for(int32 I=0;I<2;I++){
   const int32 Digit=I?Run.ammo%10:Run.ammo/10;
   Mount(NumbersBase+10*I+Digit,Dive::Shape(Dive::Dial0+Digit),Pose,
     Held.TransformPosition(FVector(-20.85,I?1.58:-1.58,-.36)),Uniform);
  }
  // The cartridge is a removable, reversible capacitor. The latch opens first;
  // the cell follows a curved path, recharges between the fingers, then seats.
  const float Draw=Motion.draw,Arc=4*Draw*(1-Draw),Reach=Motion.reach;
  const float Swing=Weapon==1?1.f:Weapon==2?-1.f:0.f;
  const FVector Dock=Held.TransformPosition(FVector(5,-10.3,.91));
  const FVector Free(43.5+Swing*4,-9.4-Swing*4.1,-7.2+Motion.seal*2.34+Swing*1.7);
  const FVector Cell=FMath::Lerp(Dock,Free,Draw)+FVector(-3.25,-7.45,-2.54)*Arc;
  const FQuat Face=FQuat::Slerp(Pose,FRotator(12+Swing*23,-23+10*Swing,-14+Swing*27).Quaternion(),Draw);
  const float Spin=Motion.spin*(Weapon==1?360.f:180.f);
  Mount(GunBase+3,Dive::FluxCell,Face*FRotator(0,Spin,0).Quaternion(),Cell,Uniform);
  Mount(GunBase+2,Dive::FluxLock,Pose,Held.TransformPosition(FVector(5,-8.39,.91+Motion.unlock*4.69)),Uniform);
  const FVector Cap=Cell+Face.RotateVector(FVector(0,0,5.61));
  Mount(145,Dive::Ball,Face,Cap,FVector(.013+.007*Motion.seal),Run.ammo<=Run.capacity()/6&&!Run.load?Dive::Amber:Dive::Ice);
  if(Motion.seal>.002f)
   Mount(146,Dive::Ring,Face*FRotator(35,0,Run.clock*120).Quaternion(),Cap,FVector(.037+.026*Motion.seal),Dive::Ice);
  auto Hand=[&](bool Right,const FQuat& Q,const FVector& Center,float Open){
   const FVector HandSize(Right?1.01:1.04);
   const int32 Slot=Right?ArmsBase+3:ArmsBase;
   const double Side=Right?1.:-1.;
   auto Point=[&](FVector V){return Center+Q.RotateVector(V*HandSize);};
   Mount(Right?ArmsBase+7:144,Right?Dive::PilotPalm:Dive::CradlePalm,Q,Center,HandSize);
   auto Hinge=[&](int32 Id,Dive::Shape Shape,FVector Pivot,float Angle){
    const FQuat Bend=Q*FRotator(0,Angle,0).Quaternion();
    Mount(Id,Shape,Bend,Point(Pivot)-Bend.RotateVector(Pivot*HandSize),HandSize);
   };
   Hinge(Slot,Right?Dive::PilotFingers:Dive::CradleFingers,FVector(.4,Side*4.9,0),-Open*42);
   Hinge(Slot+1,Right?Dive::PilotThumb:Dive::CradleThumb,FVector(-3.1,Side*3.86,1.1),Open*31);
   if(Right)Hinge(ArmsBase+6,Dive::PilotTrigger,FVector(.4,4.82,2.83),-13.f*Cycle);
   // A two-ended forearm: cuff locked to the wrist, elbow outside the lower frustum.
   const FVector Wrist=Point(FVector(-5.15,Side*4.54,-.65));
   const FVector Elbow=Wrist+(Right?FVector(-24,16,-24):FVector(-28,-18,-29));
   const FQuat Axis=FRotationMatrix::MakeFromXZ(Wrist-Elbow,Q.GetUpVector()).ToQuat();
   Mount(Slot+2,Dive::Vambrace,Axis,Wrist,FVector(1.12,1.02,1.02));
  };
  const float Uncurl=4*Reach*(1-Reach);
  const FQuat LeftPose=FQuat::Slerp(Pose*FRotator(0,32,0).Quaternion(),Face*FRotator(0,18,0).Quaternion(),Reach);
  const FVector Support=FMath::Lerp(Held.TransformPosition(FVector(25.5,-4.36,-12.6)),Cell,Reach)
     +FVector(-1,-4.6,-3.7)*Uncurl;
  Hand(false,LeftPose,Support,Uncurl);
  Hand(true,Pose,Held.TransformPosition(FVector(-10.64,0,-11.7)),0);
  if(CheckFrame>=0){
   const auto& Sight=Parts[Optic]->GetComponentTransform();
   const FVector Center=Camera.InverseTransformPosition(Sight.GetTranslation());
   const FVector LensWorld=Parts[Receiver]->GetComponentTransform().TransformPosition(Lens);
   if(!Sight.GetTranslation().Equals(LensWorld,.001)||(Aim>=1.f&&(Center.X<30||FMath::Abs(Center.Y)>.001||FMath::Abs(Center.Z)>.001)))CheckResult=-12;
   if(Reach>.9999f&&Draw>.001f&&!Parts[144]->GetComponentLocation().Equals(Parts[GunBase+3]->GetComponentLocation(),.1))CheckResult=-60;
  }
