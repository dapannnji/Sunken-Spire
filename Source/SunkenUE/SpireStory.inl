// Staged shots have a separate clock. The player's simulation stays frozen.
#include "Components/AudioComponent.h"
void ASpirePawn::StopScore(){
 if(auto* Voice=StoryVoice.Get()){
  if(PausedRun)Voice->Stop();else Voice->FadeOut(.18f,0);
 }
 StoryVoice.Reset();
}
void ASpirePawn::StartStory(Dive::Chronicle::Scene Chapter){
 StopScore();
 Story.start(Chapter);Buffered={};Remainder=0;Zoom=Weight=0;
 if(Chapter!=Dive::Chronicle::Free&&CheckFrame<0)Cue(15+int(Chapter));
}
void ASpirePawn::DressThrone(const Dive::Game& G,bool* Visible){
 auto Add=[&](Dive::Piece P){SubmitScenery(P,Visible,G);};
 using namespace Dive;
 const float T=G.prologue>=0?G.prologue:Menu?MenuTime:G.clock;
 const float TimeOfFall=G.fall();
 if(Story.id==Chronicle::Free||Story.id==Chronicle::Threshold)requiem(G,Add);
 const float GateGap=10.72f*(1-G.beat(.11f,2.69f));
 const float Rotation=G.prologue>=0?(.19f*FMath::Min(T,3.f)+.12f*FMath::Max(0.f,T-15.f)):
  1.17f+(Menu?T:G.age()-5.41f)*(.042f+.011f*G.phase);
 for(int I=0;I<2;I++){
  float S=I?1.f:-1.f;
  Add({174+I,Watcher,{S*56,0,103},{S,1,1},{0,-.42f*S,0},Original});
  Add({176+I,CrownGate,{S*GateGap,0,37},{S,1,1},{},Original});
  Add({178+I,Meridian,{0,89,162+I*2.f},one*((I?.83f:1.f)*(1+.32f*TimeOfFall)),{0,0,S*Rotation},Original});
  Add({180+I,Cascade,{S*40,-.1f,70},{-S*1.4f,1.f,3.3f},{},Original});
  Add({182+I,LightVeil,{S*33,0,72},{1.8f,3.f,2.4f},{},I?Amber:Ice});
  Add({184+I,Cascade,{S*55,21,98},{-S*1.45f,2.93f,2.86f},{},Original});
 }
 Add({186,Shoal,{0,1.52f*sin(T*.37f)-54.f*TimeOfFall,0},one,{0,.028f*sin(T*.31f),0},Original});
 if(G.prologue>=0){
  for(int J=0;J<2;J++){
   const float F=Game::ease01((T-(J?9.48f:9.07f))/1.57f);
   if(F>0&&F<1)Add({187+J,Ring,{J?20.f:-20.f,.23f,91},{3+F*21,3+F*21,.4f*(1-F)},{rad*.5f,0,0},Amber});
  }
  const float Wind=Game::ease01((T-15.93f)/1.62f);
  if(Wind>0&&Wind<1)Add({189,Ring,{0,1.3f,95},{5+Wind*74,5+Wind*74,.77f*(1-Wind)},{rad*.5f,0,0},Ice});
 }
 if(!G.alive()){
  float R=smooth(G.ending(),3.86f,5.73f);
  if(R>0&&R<1)Add({190,Ring,G.heart(),one*(9+48*R),{},Amber});
 }
}
void ASpirePawn::PresentStory(){
 using Film=Dive::Chronicle;
 const auto S=Story.frame();
 const auto Camera=MapPoint(S.eye);
 const auto Facing=(MapPoint(S.look)-Camera).Rotation();
 const float T=Story.time;
 auto Impact=[T](float Time){return T<Time?0.f:Dive::limit(1-(T-Time)*2.55f,0,1);};
 const float Boom=Story.id==Film::Threshold?Impact(2.66f)+Impact(9.07f)+Impact(9.48f)+Impact(16.25f):
  Story.id==Film::Evacuation?Dive::limit(1-FMath::Abs(T-7.12f)*1.5f,0,1):0;
 View->SetWorldLocationAndRotation(Camera,Facing+FRotator(Boom*.41f*Dive::sin(53*T),0,Boom*.85f*Dive::sin(36*T)));
 View->SetFieldOfView(S.lens);
 Daybreak->SetScalarParameterValue(TEXT("Dawn"),Story.sunlight());
 bool Visible[PartCount]={};
 auto Show=[&](Dive::Piece P){SubmitScenery(P,Visible,Run);};
 if(Story.id==Film::Threshold){
  // The previous shot may have looked at the closed gate. Its occlusion history
  // must not hide the face or an articulated hand on the first frame of a cut.
  const int32 ShotIndex=T<3?0:T<6?1:T<9?2:T<11.9f?3:T<15.3f?4:T<17.86f?5:6;
  if(ShotIndex!=LastThroneShot||(!Showcase&&CheckFrame>=0)){
   if(auto* PC=Cast<APlayerController>(Controller))
    if(PC->PlayerCameraManager)PC->PlayerCameraManager->SetGameCameraCutThisFrame();
   LastThroneShot=ShotIndex;
  }
  Dive::Game Actor=Run;
  Actor.prologue=T;
  Actor.clock=Actor.arrived+T*.2705f;
  Actor.phase=0;Actor.boss=Dive::Game::maxBoss;Actor.pulseAt=0;Actor.lastPulse=Actor.lastSlam=-100;
  Actor.stage=2;Actor.p.y=0;Actor.warning=Actor.wave=Actor.sweep=0;
  Actor.burst=Actor.beam=Actor.flash=Actor.stagger=0;
  for(auto& Guard:Actor.guards)Guard={};
  for(auto& Bolt:Actor.bolts)Bolt={};
  Dive::scene(Actor,[&](Dive::Piece P){
   // Throw debris out from the two plinths, behind the hand close-up.
   if(P.id>=104&&P.id<=115&&P.shape==Dive::Shard){
    const int Fragment=P.id-104;
    const float Flight=T-9.07f-.41f*(Fragment%2)-.15f*(Fragment/2);
    if(Flight<=0)return;
    const float Radius=28.f+1.18f*Flight+2.2f*Dive::sin(Fragment*1.73f);
    P.pos={(Fragment%2?1.f:-1.f)*Radius,-2+(7.5f+Fragment*.43f)*Flight-.9f*Flight*Flight,99+4*Dive::sin(Fragment*2.4f)};
    P.scale=P.scale*(.69f*Film::ease(Flight/.33f)*(1-Film::ease((T-17.2f)/2.42f)));
    if(P.scale.x<.015f)return;
   }
   if(P.id==0||P.id==1||P.id>=57)SubmitScenery(P,Visible,Actor);
  });
  DressThrone(Actor,Visible);
  Show(Water(nullptr,0));
  Show({71,Dive::Sky,S.eye,Dive::one*2.1f,{},Dive::Original});
  for(int32 I=0;I<Parts.Num();I++)if(!Visible[I]&&Parts[I])Parts[I]->SetVisibility(false);
  DrawAtmosphere(Actor,Camera,Facing);
  return;
 }
 if(Story.id==Film::Dawn){
  Show({0,Dive::Basilica,{},Dive::one,{},Dive::Original});
  DressThrone(Run,Visible);
 }else for(int Id:{0,134,135})Show({Id,Id==0?Dive::Temple:Id==134?Dive::Court:Dive::Viaduct,{},Dive::one,{},Dive::Original});
 Show(Water(nullptr,Story.sunlight()));
 Show({71,Dive::Sky,S.eye,Dive::one*2.1f,{},Dive::Original});
 if(Story.id==Film::Signal){
  for(int i=0;i<3;i++)Show({i==0?1:14+i,Dive::Gate,{0,2.8f,-122.65f+i*24},{24,6,.5f},{},Dive::Original});
 }
 if(S.size>0)Show({142,Dive::Ark,S.ark,Dive::one*S.size,{.13f,-.11f,S.bank},Dive::Original});
 const float Radius=(Story.id==Film::Evacuation?.34f:Story.id==Film::Threshold?.82f:Story.id==Film::Signal?.48f:.55f);
 const auto Hue=Story.id==Film::Threshold&&T<3.8f?Dive::Red:Story.id==Film::Dawn?Dive::Amber:Dive::Ice;
 if(Story.id==Film::Signal||Story.id==Film::Dawn){
  const float Ping=Story.id==Film::Signal?3.62f:4.02f;
  for(int I=0;I<3;I++){
   const float Age=(T-Ping-I*.47f)/2.25f;
   if(Age>0&&Age<1)Show({GunBase+5+I,Dive::ReliquaryRing,S.beacon,
    Dive::one*(Radius*(1.5f+Age*3.7f)),{.54f*Age,.19f*I,T*(I%2?1.f:-1.f)},I==1?Hue:Dive::Original});
  }
 }
 Show({143,Dive::Heart,S.beacon,Dive::one*Radius,{0,T*1.15f,0},Hue});
 Show({127,Dive::Orrery,S.beacon,Dive::one*(Radius*1.16f),{0,0,-T*.54f},Dive::Original});
 if(Story.id==Film::Evacuation){
  float Split=Film::ease((T-7.08f)/1.76f);
  for(int i=0;i<10;i++){
   const float A=Film::ease((T-7.03f-.074f*i)/1.83f);
   Show({21+i,Dive::Box,{(i%2?.86f:-.86f)*A,1.05f-(6.f+i*.61f)*A,-64+4.f*i},
         {4,.44f,3.96f},{A*1.13f,0,(i%2?.95f:-.95f)*A},Dive::Dark});
  }
  for(int I=0;I<14;I++){
   const float Age=T-7.08f-.064f*I;
   if(Age<0||Age>2.3f)continue;
   const float Side=I%2?1.f:-1.f;
   Show({GunBase+5+I,Dive::Shard,{Side*(1+Age*(1.8f+.11f*I)),1.2f+Age*(6+I*.31f)-5*Age*Age,-59.f+1.8f*I},
    {.14f,.42f,.12f},{4*Age,Age,Side*Age*3},I%3?Dive::Amber:Dive::Dark});
  }
  if(Split>0&&Split<1)Show({31,Dive::Ring,{0,1.55f,-53},Dive::one*(1+19*Split),{1.57f,0,0},Dive::Amber});
 }
 if(Story.id==Film::Threshold||Story.id==Film::Dawn){
  float R=1+22*std::fmod(.33f*T,1.f);
  Show({67,Dive::Ring,{0,.14f,65.5f},{R,R,.55f},{1.57f,0,0},Hue});
 }
 for(int32 I=0;I<Parts.Num();I++)if(!Visible[I]&&Parts[I])Parts[I]->SetVisibility(false);
 Dive::Game Decor=Run;
 Decor.clock=T;Decor.stage=1;Decor.room=0;Decor.burst=0;
 for(auto& E:Decor.guards)E={};
 for(auto& B:Decor.bolts)B={};
 DrawAtmosphere(Decor,Camera,Facing);
}
