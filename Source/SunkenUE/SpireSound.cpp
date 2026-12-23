#include "SpireMode.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundWaveProcedural.h"
#include "Sound/SoundAttenuation.h"

namespace {
enum Layer { StoneStep=21,LightStep,MetalStep,Land,Hostile,Depart,Hum,Dock,Deep,Crack,Recharge,Channel,Drum,CoreTone,PortBed,CityBed,RiftBed,GateBed,Keel,Whale,Lock,Waterfall,Submerge,Requiem,Breech,Unseat,Latch,Reserve,AsterReport,CrucibleReport,LumenReport,Invert,Prime,Servo,Gaunt,Clang,SeverAir,WarnSteel };
}

void ASpirePawn::PrepareAudio(){
 const TCHAR* Tracks[]={TEXT("Descent"),TEXT("Pulse"),TEXT("Sync"),TEXT("Hurt"),TEXT("Sever"),
  TEXT("Release"),TEXT("Lift"),TEXT("Dash"),TEXT("Alarm"),TEXT("Breaker"),TEXT("Contact"),TEXT("Shatter"),TEXT("Reject"),TEXT("Arrival"),TEXT("Resonance"),TEXT("Quake"),TEXT("Rollcall"),TEXT("Lifeboat"),TEXT("Coronation"),TEXT("Home"),TEXT("Names"),
  TEXT("Marble"),TEXT("GlassWalk"),TEXT("Hull"),TEXT("Land"),TEXT("Sentinel"),TEXT("Launch"),
  TEXT("Turbine"),TEXT("Mooring"),TEXT("Depth"),TEXT("Fracture"),TEXT("Restore"),TEXT("Infuse"),TEXT("Tension"),TEXT("CoreBell"),TEXT("PortBed"),TEXT("CityBed"),TEXT("RiftBed"),TEXT("GateBed"),
  TEXT("Keel"),TEXT("Whale"),TEXT("Lock"),TEXT("Waterfall"),TEXT("Submerge"),TEXT("Requiem"),TEXT("Breech"),TEXT("Unseat"),TEXT("Latch"),TEXT("Reserve"),TEXT("AsterReport"),TEXT("CrucibleReport"),TEXT("LumenReport"),TEXT("Invert"),TEXT("Prime"),TEXT("Servo"),TEXT("Gaunt"),TEXT("Clang"),TEXT("SeverAir"),TEXT("WarnSteel")};
 Spatial=NewObject<USoundAttenuation>(this);
 auto& Att=Spatial->Attenuation;
 Att.bSpatialize=true;Att.bAttenuate=true;
 Att.AttenuationShapeExtents=FVector(520,0,0);Att.FalloffDistance=3900;
 for(const TCHAR* Name:Tracks){
  auto& Data=Samples.AddDefaulted_GetRef();
  if(!FFileHelper::LoadFileToArray(Data,*(FPaths::ProjectContentDir()/TEXT("Spire")/(FString(Name)+TEXT(".pcm"))))||Data.IsEmpty()||Data.Num()%2){
   Data.Reset();
   UE_LOG(LogTemp,Error,TEXT("Invalid audio: %s"),Name);
  }
 }
}
void ASpirePawn::Cue(int32 Index,float Gain,const Dive::V* Source,float Pitch){
 const auto& PCM=Samples[Index];
 if(PCM.IsEmpty())return;
 const bool Loop=Index==0||Index==9||Index==Drum||Index==Hum||(Index>=PortBed&&Index<=GateBed);
 auto* Wave=NewObject<USoundWaveProcedural>(this);
 Wave->SetSampleRate(24000);
 Wave->NumChannels=1;
 Wave->bLooping=false;
 Wave->Duration=Loop?10000.f:PCM.Num()/48000.f;
 Wave->QueueAudio(PCM.GetData(),PCM.Num());
 const float Volume=Gain*(Loop?.39f:Index==13?.87f:.72f);
 auto* Sound=Source?UGameplayStatics::SpawnSoundAtLocation(this,Wave,FVector(Source->z,Source->x,Source->y)*100.,
  FRotator::ZeroRotator,Volume,Pitch,0.f,Spatial):UGameplayStatics::SpawnSound2D(this,Wave,Volume,Pitch);
 if(!Sound)return;
 if((Index>=16&&Index<=20)||Index==Requiem)StoryVoice=Sound;
 if(Index==Hum){Motor=Wave;EngineBed=Sound;return;}
 if(Index==Drum){Rhythm=Wave;Drums=Sound;return;}
 if(Loop){
  Music=Wave;
  Bed=Sound;
 }else{
  if(Index!=13&&Index<16)Sound->AdjustVolume(Wave->Duration,.03f);
  Stops.Add(Sound,AudioClock+Wave->Duration/Pitch+.07f);
 }
}
void ASpirePawn::MixAudio(float Dt){
 if(Menu&&PausedRun&&(Story.filming()||!Run.alive()))return;
 AudioClock+=Dt;
 for(auto It=Stops.CreateIterator();It;++It){
  if(It.Value()<=AudioClock||!It.Key().IsValid()){
   if(auto* Playing=It.Key().Get())Playing->Stop();
   It.RemoveCurrent();
  }
 }
 const bool Active=!Menu&&!Reading&&Run.alive()&&Story.id==Dive::Chronicle::Free;
 const bool OnRoute=Run.sailing()&&(!Menu||PausedRun);
 const int32 Desired=Story.id!=Dive::Chronicle::Free||(!Menu&&!Run.alive())?-1:
  OnRoute?PortBed+Dive::Voyage{Run.shipDistance()}.region():!Menu&&Run.stage==2?9:0;
 if(Track!=Desired){
  if(Bed.IsValid())Bed->FadeOut(.8f,0.f);
  Music=nullptr;Bed.Reset();
  Track=Desired;
  if(Drums.IsValid())Drums->FadeOut(.42f,0);
  Rhythm=nullptr;Drums.Reset();Intensity=0;
  if(Track>=0){
   Cue(Track);Cue(Drum,.003f);
   if(OnRoute&&Bed.IsValid())Bed->FadeIn(1.22f,.39f);
  }
 }
 auto Fill=[this](USoundWaveProcedural* Wave,int32 Id){
  if(Wave&&Wave->GetAvailableAudioByteCount()<96000){
   const auto& PCM=Samples[Id];Wave->QueueAudio(PCM.GetData(),PCM.Num());
  }
 };
 Fill(Music,Track);Fill(Rhythm,Drum);
 const bool Hot=Run.clock-Run.lastHit<2.3f||Run.injury>Run.clock-.95f||Run.curtain>0;
 const float Wanted=Active?(Run.stage==2?.23f+Run.phase*.064f+(Hot?.23f:0):Hot?.62f:Run.left()?.15f:0.f):0.f;
 Intensity=FMath::FInterpTo(Intensity,Wanted,Dt,Intensity<Wanted?3.2f:1.1f);
 if(Drums.IsValid())Drums->SetVolumeMultiplier(.001f+Intensity);
 if(Active&&Run.sailing()&&Run.voyage<70){
  if(!Motor)Cue(Hum,.05f);
  const float Speed=Dive::Game::ease01(FMath::Min(Run.voyage,70-Run.voyage)*.25f);
  if(EngineBed.IsValid()){
   EngineBed->SetVolumeMultiplier(.063f+.43f*Speed);
   EngineBed->SetPitchMultiplier(.68f+.42f*Speed);
  }
  Fill(Motor,Hum);
 }else if(Motor){
  if(EngineBed.IsValid())EngineBed->FadeOut(.34f,0);
  Motor=nullptr;EngineBed.Reset();
 }
}

// Multiple simulation events can share one render frame.
void ASpirePawn::GameSounds(const Dive::Game& Old){
 const bool Board=Run.sailing()&&!Old.sailing();
 const bool Berth=Run.sailing()&&Run.rampTime>0&&Old.rampTime==0;
 if(Board)Cue(Depart);
 if(Run.sailing()&&Old.sailing()){
  auto Passed=[&](float M){return Old.shipDistance()<M&&Run.shipDistance()>=M;};
  if(Passed(68)||Passed(151))Cue(Waterfall,.61f);
  if(Passed(103))Cue(Keel,.87f);
  if(Passed(194))Cue(Whale,.94f);
  if(Passed(238))Cue(Submerge,.78f);
  if(Passed(322))Cue(Lock,.84f);
 }
 if(Berth)Cue(Dock);
 if(Run.enemyVoice!=Old.enemyVoice)Cue(Hostile,.71f,&Run.discharge);
 for(int I=0;I<6;I++){
  const auto& E=Run.guards[I];
  if(E.body.active&&E.life){
   const auto& Prior=Old.guards[I].body;
   if(E.body.lastStep>Old.clock&&(E.p-Run.p).len()<11.f)
    Cue(Gaunt,.41f,&E.p,E.role==Dive::Role::Shield?.84f:1.15f);
   if(E.body.lift>=.63f&&Prior.lift<.63f)Cue(Clang,.61f,&E.p);
   if(E.body.armed&&!Prior.armed)Cue(WarnSteel,.82f,&E.p);
   if(E.body.slash>Old.clock)Cue(SeverAir,.94f,&E.p);
  }
  if(E.fracture>Old.clock&&E.fracture<=Run.clock)Cue(Crack,.76f,&E.breakOrigin,1.19f);
  if(E.life&&E.flank&&Run.threatSide(I)&&Old.guards[I].next-Old.clock>.93f&&E.next-Run.clock<=.93f)
   Cue(Hostile,.38f,&E.p,1.52f);
  if(E.fall>Run.clock&&Old.guards[I].life&&!E.life&&!Old.storm()){
   if(E.role==Dive::Role::Hunter)Cue(Breech,.61f,&E.p,.68f);
   if(E.role==Dive::Role::Shield)Cue(Land,.87f,&E.p,.68f);
   if(E.role==Dive::Role::Weaver)Cue(CoreTone,.81f,&E.p,.75f);
  }
 }
 if(Run.swapped>Old.swapped)Cue(Latch,.68f,nullptr,1.08f);
 if(Run.wardAt>Old.wardAt)Cue(Channel,.77f,nullptr,1.23f);
 if(Run.grenadeReady>Old.grenadeReady&&Run.detonate>0)Cue(Unseat,.95f,nullptr,.83f);
 if(Run.burstAt>Old.burstAt)Cue(Deep,.79f,nullptr,1.43f);
 if(Run.arcAt>Old.arcAt){Cue(Crack,.83f,nullptr,.69f);Cue(CoreTone,.8f);}
 if(Run.flux==100&&Old.flux<100)Cue(CoreTone,.65f,nullptr,1.48f);
 if(Run.roundsFired>Old.roundsFired){
  const float Pitch=.979f+.008f*((Run.roundsFired*7)%6);
  Cue(AsterReport+Run.weapon,Run.weapon==1?.96f:.83f,nullptr,Pitch);
  Cue(Breech,Run.weapon==1?.57f:.44f,nullptr,Pitch*(Run.weapon==1?.74f:1.f));
  const int32 Threshold=Run.capacity()/6;
  if(Run.ammo>0&&Run.ammo<=Threshold)Cue(Reserve,.36f,nullptr,.99f+(Threshold-Run.ammo)*.044f);
 }
 if(Run.lookAt>Old.lookAt)Cue(Servo,.61f);
 if(Run.load&&Run.load==Old.load){
  const float RateFactor=Run.weapon==1?.77f:Run.weapon==2?1.28f:1.f;
  if(Old.reloadPhase()<.205f&&Run.reloadPhase()>=.205f)Cue(Unseat,.85f,nullptr,RateFactor);
  if(Old.reloadPhase()<.405f&&Run.reloadPhase()>=.405f)Cue(Invert,.69f,nullptr,RateFactor);
  if(Old.reloadPhase()<.79f&&Run.reloadPhase()>=.79f)Cue(Latch,.97f,nullptr,RateFactor);
  if(!Run.ammo&&Old.reloadPhase()<.872f&&Run.reloadPhase()>=.872f)Cue(Prime,.78f,nullptr,RateFactor);
 }
 if(Run.hit!=Old.hit){
  Cue(Run.blast==3?12:Run.blast==2?11:10,Run.blast==1?.6f:.84f);
  if(Run.weakHit>Old.weakHit)Cue(CoreTone,.36f,nullptr,1.38f);
  if(Run.deflect>Old.deflect)Cue(12,.32f,nullptr,1.23f);
  if(Run.kills>Old.kills&&Run.chain>1)Cue(2,.42f,nullptr,1.f+.067f*FMath::Min(Run.chain,6));
  if(Run.bare()&&Run.lastHit!=Old.lastHit)Cue(CoreTone,.65f);
 }
 if(Run.injury!=Old.injury)Cue(3);
 if(Run.broken!=Old.broken)Cue(Crack);
 if(Run.repair>Old.clock&&Run.repair<=Run.clock&&AudioClock>=RestoreAt){
  Cue(Recharge,.65f);RestoreAt=AudioClock+1.35f;
 }
 if(Run.stage==2&&(Old.phase!=Run.phase||Old.lastSlam!=Run.lastSlam||(Old.wave<=0&&Run.wave>0)))Cue(Deep,.87f);
 if(Run.load>0&&!Old.load)Cue(Channel);
 if(Run.landing!=Old.landing){Cue(Land,Run.force);StepDistance=0;}
 if(Run.ground&&Old.ground&&Run.dash<=0&&Run.room==Old.room&&Run.stage==Old.stage){
  const float Dist=(Run.p-Old.p).len();
  if(Dist<1.2f&&Run.velocity.len()>.6f)StepDistance+=Dist;
  if(StepDistance>2.52f){
   StepDistance-=2.52f;
   const int Surface=Run.sailing()?MetalStep:Run.stage==1&&Run.crossed()&&Run.p.z>Run.baseZ()+24.45f?LightStep:StoneStep;
   Cue(Surface,.61f,nullptr,++Foot%2?1.036f:.946f);
  }
 }
 if(Run.stage==2){
  if(Old.alive()&&!Run.alive())Cue(Requiem,1.13f);
  if(Run.lastSlam>Old.lastSlam)Cue(Land,.84f,nullptr,.56f);
  if(Run.lastSweep>Old.lastSweep)Cue(Keel,.68f,nullptr,1.37f);
  if(Run.precisionReady()&&!Old.precisionReady())Cue(CoreTone,.59f,nullptr,1.47f);
  if(Run.evades>Old.evades)Cue(2,.84f,nullptr,1.24f);
  if(Run.phase>Old.phase)Cue(Crack,.87f,nullptr,.71f);
  if(Run.pulseAt>0&&Old.pulseAt<=0)Cue(Channel,.96f,nullptr,.74f);
  if(Run.pulseAt>0&&Run.pulseAt-Old.clock>.53f&&Run.pulseAt-Run.clock<=.53f)Cue(CoreTone,.82f,nullptr,1.21f);
  if(Run.lastPulse>Old.lastPulse)Cue(Deep,.92f,nullptr,.83f);
 }
 switch(Run.sound){
  case 0:case 1:case 3:case 5:case 10:case 11:case 12:break;
  case 6:if(!Board&&!Berth)Cue(6);break;
  default:Cue(Run.sound);break;
 }
 Run.sound=0;
}
