// Deterministic capture, opt-in only. Does not write player saves or settings.
#include "DivePlayback.h"
#include "LegionDrill.h"
#include "GameFramework/GameUserSettings.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"

void ASpirePawn::StartCheck(){
 // Optional clean capture from the packaged renderer. This bypasses the benchmark.
 if(FParse::Param(FCommandLine::Get(),TEXT("SpireShowcase"))){
  Showcase=true;CheckFrame=0;
  UGameUserSettings::RequestResolutionChange(960,540,EWindowMode::Windowed,false);
  IFileManager::Get().MakeDirectory(*(FPaths::ProjectSavedDir()/TEXT("Showcase")),true);
  if(FParse::Param(FCommandLine::Get(),TEXT("LegionTour"))){
   LegionTour=true;
   for(int32 I=0;I<400;I++)Reel.Add(Dive::drill(I/100,I%100));
   return;
  }
  if(FParse::Param(FCommandLine::Get(),TEXT("ArmoryTour"))){
   ArmoryTour=true;
   for(int32 I=0;I<400;I++){
    const int32 W=FMath::Min(2,I/134),F=I-W*134;
    Dive::Game Sample;Sample.sector(0,W);Sample.home();
    for(auto& Unit:Sample.guards)Unit={};
    Sample.clock=6+I*.05f;Sample.pitch=.078f;Sample.yaw=.13f*Dive::sin(F*.054f);
    Sample.equip(W);Sample.swapped=Sample.clock-F*.05f;
    if(F>=9&&F<47)Sample.lookAt=Sample.clock-(F-9)*.05f;
    Sample.aim=Dive::Game::ease01((F-50)/5.f)*(1-Dive::Game::ease01((F-70)/5.f));
    const int32 Spacing=W==0?3:W==1?12:8;
    for(int32 J=58;J<84;J+=Spacing)if(F>=J){
     const float Now=Sample.clock;
     Sample.clock=Now-(F-J)*.05f-.014f;Sample.shoot();Sample.clock=Now;
    }
    if(F>=88&&F<112)Sample.load=Sample.clock+(112-F)*.05f;
    if(F>=112)Sample.ammo=Sample.capacity();
    Reel.Add(Sample);
   }
   return;
  }
  if(FParse::Param(FCommandLine::Get(),TEXT("RequiemTour"))){
   Dive::Game Sample;Sample.startBoss();Sample.clock=112;Sample.phase=3;
   Sample.fragments=12;Sample.boss=1;Sample.strike();
   for(int32 Frame=0;Frame<240;Frame++){Sample.clock=Sample.dead+Frame*.05f;Reel.Add(Sample);}
   return;
  }
  if(FParse::Param(FCommandLine::Get(),TEXT("ThroneTour"))){
   Dive::Game Sample;Sample.startBoss();
   Story.start(Dive::Chronicle::Threshold);
   for(int32 Frame=0;Frame<400;Frame++)Reel.Add(Sample);
   return;
  }
  if(FParse::Param(FCommandLine::Get(),TEXT("CrossingTour"))){
   constexpr float Cuts[]={14,79,109,144,204,325,356};
   constexpr float Span[]={27,31,27,24,43,22,24};
   for(int32 Frame=0;Frame<298;Frame++){
    const int32 I=FMath::Min(Frame/42,6);
    const float F=(Frame-42*I)/(I==6?45.f:41.f);
    const float M=Cuts[I]+Span[I]*F;
    Dive::Game Sample;Sample.sector(1,1);Sample.home();
    Sample.clock=Sample.voyage=2+M*66/420;
    Sample.p={0,1.11f,Sample.shipOrigin()+11.76f};
    Sample.yaw=I==3?-.57f+.34f*F:I==4?-.28f+.47f*F:.086f*(1-2*F);
    Sample.pitch=I==2?.36f+.53f*F:I==4?.095f-.09f*F:I==3?.26f:I>=5?.253f:.185f+.158f*F;
    for(auto& Guard:Sample.guards)Guard={};
    Reel.Add(Sample);
   }
   return;
  }
  if(FParse::Param(FCommandLine::Get(),TEXT("VaultTour"))){
   for(int32 Frame=0;Frame<149;Frame++){
    const int32 Room=Frame/50;
    const float F=float(Frame%50)/(Room==2?48.f:49.f);
    const float S=Dive::Game::ease01(F);
    Dive::Game Camera;Camera.sector(0,Room);Camera.home();
    Camera.clock=Frame*.05f;
    Camera.p={Room==1?5.2f-4.4f*S:-2.36f+3.36f*S,.25f+.64f*S,Camera.center()-9.8f+4.9f*S};
    Camera.yaw=Room==1?-.68f+.57f*S:.26f-.27f*S;
    Camera.pitch=Room==1?1.02f-.73f*S:.18f+.249f*S;
    for(auto& Guard:Camera.guards)Guard={};
    Reel.Add(Camera);
   }
   return;
  }
  Dive::Game Sample;Sample.startBoss();
  for(int32 Step=1;Step<=1500;++Step){
   Sample.step({});
   if(Step%6==0&&((Step>=180&&Step<=642)||Step>=1080))Reel.Add(Sample);
  }
  return;
 }
 if(!FParse::Param(FCommandLine::Get(),TEXT("SpireCheck")))return;
 CheckFrame=0;
 // Without a requested size, exercise the same display settings as normal play.
 int32 Width=0,Height=0;
 if(FParse::Value(FCommandLine::Get(),TEXT("ResX="),Width)&&
    FParse::Value(FCommandLine::Get(),TEXT("ResY="),Height)&&Width>0&&Height>0){
  UGameUserSettings::RequestResolutionChange(Width,Height,EWindowMode::Windowed,false);
 }
 CheckResult=Dive::playback([this](const Dive::Game& Frame){Reel.Add(Frame);});
 for(const auto& Data:Streams)if(Data.IsEmpty())CheckResult=-1;
 for(const auto& Audio:Samples)if(Audio.IsEmpty())CheckResult=-5;
 for(int32 Id=0;Id<Dive::Count;Id++)if((Dive::regalia(Id)||Dive::weathered(Id))&&AmbientVisibility[Id].Num()*36!=Streams[Id].Num())CheckResult=-16;
 if(!SounderSkin||!Apparition||!Falls||!Mist||!Abbey||!Veil||!Regalia||!Umbra||!Stone||!Sea||!Paint||!Horizon||!Daybreak||Samples.Num()!=59||!Spatial||!Motes||Lamps.Num()!=4)CheckResult=-2;
 if(Reel.IsEmpty())CheckResult=-3;
 IFileManager::Get().MakeDirectory(*(FPaths::ProjectSavedDir()/TEXT("SpireCheck")),true);
}

void ASpirePawn::AdvanceCheck(){
 const FString OutDir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("SpireCheck"));
 const double Now=FPlatformTime::Seconds();
 const int32 N=CheckFrame++-90;
 if(Showcase){
  if(N>=0&&N<Reel.Num()){
   Menu=false;Run=Reel[N];if(ArmoryTour)Zoom=Run.aim;if(Story.id==Dive::Chronicle::Threshold)Story.time=N*.05f;else if(Run.stage==2){Run.pitch=.36f;Run.yaw=.034f*Dive::sin(Run.age());}
   Present();
   const auto FrameName=FString::Printf(TEXT("atlas-%03d.png"),N);
   FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Showcase")/FrameName),false,false);
  }
  if(N==Reel.Num()+12)FPlatformMisc::RequestExit(false);
  return;
 }
 if(N>0&&N<Reel.Num()&&SkipTiming==0)Intervals.Add(float((Now-LastTime)*1000));
 LastTime=Now;
 if(SkipTiming>0)--SkipTiming;
 auto Shot=[&](const TCHAR* Name){
  FScreenshotRequest::RequestScreenshot(OutDir/(FString(Name)+TEXT(".png")),false,false);
  SkipTiming=4;
 };
 if(N==-12)Shot(TEXT("01-menu"));
 if(N>=0&&N<Reel.Num()){
  const int32 Previous=Run.stage;
  const bool Alive=Run.alive();
  Menu=false;
  Run=Reel[N];
  if(N==181||N==193||N==204||N==215){
   const int32 Room=N==193?1:N==204?2:0;
   Run.sector(0,Room);Run.home();Run.subtitle=0;
   Run.p.z=Run.center()-(N==215?3.5f:9.7f);
   Run.yaw=N==215?.45f:0.f;Run.pitch=N==215?1.11f:N==193?.346f:.256f;
   Run.load=Run.burst=Run.beam=Run.flash=0;Zoom=0;
   for(auto& Guard:Run.guards)Guard={};
   Present();
   const int32 Id=Room?147+Room:134;
   if(!Parts[Id]||!Parts[Id]->IsVisible()||Parts[Id]->GetMaterial(0)!=Abbey.Get()||
      !Parts[150+Room]||!Parts[150+Room]->IsVisible())CheckResult=-19;
   Shot(N==181?TEXT("40-watchers"):N==193?TEXT("41-garden"):N==204?TEXT("42-sun"):TEXT("43-oculus"));
   return;
  }
  if(N>0&&Run.sailing()){
   constexpr float Marks[]={19,82,110,151,225,345,366};
   const TCHAR* Files[]={TEXT("44-port"),TEXT("45-wreck"),TEXT("46-keel"),TEXT("47-cascade"),TEXT("48-sounder"),TEXT("49-omen"),TEXT("50-gate")};
   for(int I=0;I<7;I++)if(Run.shipDistance()>=Marks[I]&&Reel[N-1].shipDistance()<Marks[I]){
    Run.p={0,0,Run.shipOrigin()+11.36f};Run.yaw=I==3?-.62f:0.f;
    Run.pitch=I==2?.72f:I==4?.081f:I==5?.26f:.23f;Zoom=0;
    Run.flash=Run.load=Run.burst=Run.beam=0;
    Present();
    const int Id=I==0?118:I==3?166:I==4?122:I==5?170:I==6?168:119;
    if(!Parts[Id]||!Parts[Id]->IsVisible())CheckResult=-20;
    Shot(Files[I]);return;
   }
  }
  if(N==130){Run.yaw=.31f;Run.pitch=-.21f;}
  const bool WakeShot=N>0&&Run.sailing()&&Run.voyage>=26&&Reel[N-1].voyage<26;
  if(WakeShot){Run.p={7.95f,1.52f,Run.shipOrigin()+8.5f};Run.ground=false;Run.yaw=2.22f;Run.pitch=-.74f;}
  const bool CourtShot=N>0&&Run.stage==2&&Run.age()>=7.25f&&Reel[N-1].age()<7.25f;
  if(CourtShot){Run.p={-12,0,51};Run.yaw=.24f;Run.pitch=.23f;}
  const bool Portrait=N==149||N==161;
  if(Portrait){
   const bool Heavy=N==161;
   Run.sector(0,Heavy?2:0);Run.home();Run.ammo=Run.magazine;Run.subtitle=0;
   for(auto& Guard:Run.guards)Guard={};
   auto& Model=Run.guards[0];
   Model.awake=true;Model.life=8;Model.next=Run.clock+1.32f;
   Model.p=Run.p+Dive::V{0,Heavy?3.26f:2.1f,Heavy?6.41f:2.68f};
   Run.yaw=0;Run.pitch=Heavy?.234f:.14f;
   Run.flash=Run.beam=Run.burst=Run.load=0;
  }
  const bool MaskShot=N>0&&Run.stage==2&&Run.age()>=8.75f&&Reel[N-1].age()<8.75f;
  if(MaskShot){
   Run.p={3,0,72};Run.pitch=.88f;Run.yaw=-.145f;Zoom=0;
   Run.flash=Run.beam=Run.burst=Run.load=0;
  }
  // Exercise the real first-person transforms while running and during recoil.
  Zoom=(N>=34&&N<87&&!Run.load)?1.f:0.f;
  if(N==99||N==105||N==112||N==119){
   Run.pitch=.018f;Run.yaw=0;Run.load=0;Run.flash=0;Run.beam=0;Run.burst=0;
   if(N==99)Run.load=Run.clock+.6f;
   if(N==105)Run.cd=3.91f;
   if(N==112)Run.broken=Run.clock-.12f;
   if(N==119)Run.repair=Run.clock-.28f;
  }
  if(N==31||N==51){Run.pitch=.018f;Run.yaw=0;Run.load=0;Run.flash=0;Run.beam=0;Run.burst=0;}
  if(N==62){Run.velocity.y=6;Run.flash=Run.clock+.092f;Zoom=1;Run.load=0;}
  Present();
  if(Run.alive()&&!Run.rising()&&(!Parts[144]||!Parts[144]->IsVisible()))CheckResult=-13;
  if(N==99){
   if(!Parts[145]||!Parts[146]||!Parts[145]->IsVisible())CheckResult=-14;
   Shot(TEXT("28-infusion"));
  }
  if(!Parts[147]||!Parts[147]->IsVisible()||Parts[147]->GetMaterial(0)!=Sea.Get())CheckResult=-15;
  if(Portrait){
   if(!Parts[21]||!Parts[21]->IsVisible()||!Pulses[21])CheckResult=-17;
   Shot(N==149?TEXT("37-scout"):TEXT("38-marshal"));
   return; // Synthetic poses must not also trigger an ammo-based capture.
  }
  if(MaskShot){
   if(!Parts[58]||Parts[58]->GetMaterial(0)!=Boss.Get()||!Parts[62]||Parts[62]->GetMaterial(0)!=Umbra.Get())CheckResult=-18;
   Shot(TEXT("39-mask"));
  }
  if(N==130)Shot(TEXT("34-tile"));
  if(WakeShot)Shot(TEXT("35-wake"));
  if(CourtShot)Shot(TEXT("36-sanctuary"));
  if(N==105)Shot(TEXT("29-dash"));
  if(N==112)Shot(TEXT("30-fracture"));
  if(N==119)Shot(TEXT("31-repair"));
  if(N==31)Shot(TEXT("22-relic"));
  if(N==51)Shot(TEXT("23-focus"));
  if(N==62)Shot(TEXT("24-focus-motion"));
  if(N>0){
   const auto& Old=Reel[N-1];
   if(Run.stage==2&&Run.phase==1&&Run.stagger-Run.clock<=.56f&&Old.stagger-Old.clock>.56f)Shot(TEXT("32-resonance"));
   if(N>4&&Run.stage==0&&Reel[N-4].kills==1&&Reel[N-5].kills==0)Shot(TEXT("33-break"));
   if(Run.stage==2&&Run.age()>=4.75f&&Old.age()<4.75f)Shot(TEXT("08-rise"));
   if(Run.stage==2&&Run.age()>=3.05f&&Old.age()<3.05f)Shot(TEXT("09-emerge"));
   if(Run.bare()&&Run.phase==0&&Old.boss==Run.maxBoss-7*Run.shotPower&&Run.boss<Old.boss)Shot(TEXT("07-core"));
   if(Run.stage==1&&Run.room==0&&Run.p.z>=-44.5f&&Old.p.z< -44.5f)Shot(TEXT("25-board"));
   if(Run.sailing()&&Run.rampTime>=.68f&&Old.rampTime<.68f)Shot(TEXT("26-berth"));
   if(Run.sailing()&&Run.moored()&&Run.p.z>=-24.5f&&Old.p.z< -24.5f)Shot(TEXT("27-gangway"));
   if(Run.sailing()&&Run.voyage>=9.f&&Old.voyage<9.f)Shot(TEXT("10-ferry"));
   if(Run.storm()&&Run.fragments==4&&Old.fragments!=4)Shot(TEXT("11-storm"));
   if(Run.stage==0&&Run.room==2&&Run.ammo==Run.magazine-6&&Old.ammo!=Run.ammo)Shot(TEXT("12-warden"));
   if(Run.stage==2&&Run.phase==2&&Run.nodeHP[5]==8&&Old.nodeHP[5]!=8)Shot(TEXT("13-orbit"));
  }
  if(Run.stage==2&&(ClothPoints.Num()!=1026||!Silk->IsVisible()||!Parts[140]||!Parts[141]))CheckResult=-9;
  if(DustPoints.Num()!=1024||!Dust->IsVisible())CheckResult=-10;
  if(N==20){
   for(int32 Id:{0,134,135}){
    if(!Parts[Id]||!Parts[Id]->GetComponentTransform().Equals(FTransform::Identity,.001))CheckResult=-8;
   }
   Shot(TEXT("02-airlock"));
  }
  if(Run.stage!=Previous)NextShot=N+(Run.stage==2?117:10);
  if(N>0&&Run.stage==1&&Run.room==0&&Run.pad==0&&Run.progress>=5.f&&Reel[N-1].progress<5.f)Shot(TEXT("06-bridge"));
  if(Alive&&Run.alive()&&N==NextShot)Shot(Run.stage==1?TEXT("03-span"):TEXT("04-atlas"));
  if(Alive&&!Run.alive())NextShot=N+40;
  if(!Run.alive()&&N==NextShot)Shot(TEXT("05-finale"));
 }
 if(N>=Reel.Num()&&N<Reel.Num()+8){
  using Film=Dive::Chronicle;
  const int32 I=N-Reel.Num();
  const Film::Scene Chapters[]={Film::Signal,Film::Evacuation,Film::Evacuation,Film::Threshold,Film::Dawn,Film::Dawn,Film::Report,Film::Report};
  const float Times[]={4.8f,2.5f,7.8f,5.4f,2.f,10.8f,0,0};
  const TCHAR* Files[]={TEXT("14-signal"),TEXT("15-ark"),TEXT("16-fall"),TEXT("17-echo"),TEXT("18-reply"),TEXT("19-dawn"),TEXT("20-return"),TEXT("21-logbook")};
  Story.start(Chapters[I]);Story.time=Times[I];Logs=I==7?7:0;
  Present();
  const int32 Anchor=Story.id==Film::Threshold?171:143;
  if(!Parts[Anchor]||!Parts[Anchor]->IsVisible()||Parts[70]->IsVisible())CheckResult=-11;
  if(Story.id==Film::Threshold){
   for(int32 Id:{192,193,194,195,196,201,202})if(!Parts[Id]||!Parts[Id]->IsVisible())CheckResult=-36;
  }
  Shot(Files[I]);
 }
 if(N>=Reel.Num()+8&&N<Reel.Num()+15){
  const int32 I=N-Reel.Num()-8;
  const float Moments[]={1.32f,4.66f,7.88f,9.86f,13.58f,17.52f,19.71f};
  const TCHAR* Frames[]={TEXT("51-doors"),TEXT("52-eclipse"),TEXT("53-eyes"),TEXT("54-grip"),TEXT("55-ascent"),TEXT("56-wings"),TEXT("57-throne")};
  Run=Dive::Game{};Run.startBoss();Story.start(Dive::Chronicle::Threshold);Story.time=Moments[I];
  Present();
  for(int32 Key:{0,58,171,172,173,174,175,176,177,178,179})if(!Parts[Key]||!Parts[Key]->IsVisible())CheckResult=-21;
  if(Parts[70]->IsVisible()||Parts[1]->IsVisible()!=(I>=5))CheckResult=-22;
  Shot(Frames[I]);
  for(int32 Key=192;Key<=202;Key++){
   if(!Parts[Key]||!Parts[Key]->IsVisible()||Parts[Key]->GetMaterial(0)!=Regalia.Get())CheckResult=-24;
  }
  if(Parts[171]->GetMaterial(0)!=Regalia.Get()||Parts[59]->GetMaterial(0)!=Regalia.Get())CheckResult=-25;
  if(I>=5&&(!Parts[191]||!Parts[191]->IsVisible()))CheckResult=-23;
 }
 if(N>=Reel.Num()+15&&N<Reel.Num()+19){
  const int32 I=N-Reel.Num()-15;
  const TCHAR* Frames[]={TEXT("58-pads"),TEXT("59-resume"),TEXT("60-stern"),TEXT("61-piers")};
  Story.start(Dive::Chronicle::Free);
  Run=Dive::Game{};Run.sector(1,I==3?2:0);
  Run.checkpoint=I==3?0:4;Run.home();Run.pitch=-.28f;
  if(I==0)Run.p.z-=3.15f;
  if(I==1){Run.pad=1;Run.progress=3.2f;Run.p.x=-2.5f;Run.yaw=1.07f;}
  if(I==2){Run.pad=2;Run.p.z=Run.shipOrigin()-3.6f;}
  if(I==3)Run.pitch=-.23f;
  Run.spawn();Present();Shot(Frames[I]);
 }
 // Let previous occlusion queries and dynamic mesh changes settle after each camera cut.
 constexpr int32 Hold=8;
 const int32 Cut=N-Reel.Num()-19;
 if(Cut>=0&&Cut<6*Hold){
  const int32 I=Cut/Hold;
  const TCHAR* Frames[]={TEXT("62-hunter"),TEXT("63-shield"),TEXT("64-weaver"),TEXT("65-weak"),TEXT("66-break"),TEXT("67-mend")};
  Run=Dive::Game{};Run.clock=4;Run.subtitle=0;Zoom=0;
  for(auto& E:Run.guards)E={};
  auto& Unit=Run.guards[0];Unit={Run.eye()+Dive::V{0,0,I>=3?5.1f:2.85f},110,5.8f,true};
  Unit.capacity=110;
  Unit.role=I==1||I==3?Dive::Role::Shield:I==2||I==5?Dive::Role::Weaver:Dive::Role::Hunter;
  if(I==3||I==4){
   Unit.next=Run.clock+.43f;
   if(I==4){Unit.life=10;Run.kills=Run.chain=2;Run.lastKill=3.1f;}
   Run.shoot();Run.clock+=I==3?.024f:.23f;
  }
  if(I==5){
   Unit.p.x=-1.93f;auto& Ally=Run.guards[1];Ally=Unit;Ally.role=Dive::Role::Hunter;
   Ally.p.x=1.8f;Ally.p.y+=.48f;Ally.life=39;Run.mend(0);
   Run.damage(10,{1,0,1});
  }
  Present();
  if(Cut%Hold==Hold-1)Shot(Frames[I]);
  if(I==3&&(!Parts[Dive::effectEnd]||!Parts[Dive::effectEnd]->IsVisible()||!Run.numbers[0].weak))CheckResult=-26;
  if(I==4){
   // The kill number selects one of three independent debris groups.
   if(Run.kills!=3||Run.chain!=3)CheckResult=-27;
   for(int32 J=0;J<8;J++){
    const int32 Fragment=215+8*((Run.kills-1)%3)+J;
    if(!Parts[Fragment]||!Parts[Fragment]->IsVisible())CheckResult=-27;
   }
  }
  if(I==5)for(int32 K:{21,22,23,25,26,27,129,209}){
   if(!Parts[K]||!Parts[K]->IsVisible()||Parts[K]->GetComponentScale().GetAbsMin()<.001)CheckResult=-28;
  }
 }
 const int32 ArtCut=Cut-6*Hold;
 if(ArtCut>=0&&ArtCut<7*Hold){
  const int32 I=ArtCut/Hold;
  const TCHAR* Frames[]={TEXT("68-chart"),TEXT("69-orchard"),TEXT("70-eclipse"),TEXT("71-jetty"),TEXT("72-reef"),TEXT("73-spires"),TEXT("74-nave")};
  Run=Dive::Game{};GalleryFrame=true;Zoom=0;
  Run.clock=17.f;Run.subtitle=0;
  if(I<3){
   Run.sector(0,I);Run.p={1.7f,0,Run.center()-7.4f};Run.yaw=.88f;Run.pitch=.265f;
  }else if(I<6){
   Run.sector(1,I==3?0:1);
   if(I==3){Run.p={-2,0,-69};Run.yaw=-.32f;Run.pitch=.065f;}
   else{
    Run.voyage=I==4?26.f:44.5f;
    Run.p={-1,0,Run.shipOrigin()+11.4f};Run.yaw=I==4?-.86f:.92f;Run.pitch=.22f;
   }
  }else{
   Run.startBoss();Run.clock+=9;Run.p={-14,0,51};Run.yaw=.22f;Run.pitch=.205f;
  }
  for(auto& E:Run.guards)E={};
  Present();
  const int32 Slot=Dive::reliefStart+I;
  if(!Parts[Slot]||!Parts[Slot]->IsVisible()||Parts[Slot]->GetMaterial(0)!=Abbey.Get())CheckResult=-29;
  if(ArtCut%Hold==Hold-1)Shot(Frames[I]);
 }
 const int32 Battle=ArtCut-7*Hold;
 if(Battle>=0&&Battle<9*Hold){
  const int32 I=Battle/Hold;
  const TCHAR* Frames[]={TEXT("75-palm"),TEXT("76-slam"),TEXT("77-tower"),TEXT("78-shell"),TEXT("79-pulse"),TEXT("80-brace"),TEXT("81-shatter"),TEXT("82-crown"),TEXT("83-sink")};
  GalleryFrame=I!=4;Run=Dive::Game{};Run.startBoss();Run.clock=112;
  Run.p={-6,0,51};Run.pitch=.23f;Run.yaw=.10f;Run.subtitle=0;
  if(I<2){
   Run.p={-8,0,52};Run.mark={.74f,.09f,61};Run.yaw=.74f;Run.pitch=I==0?.33f:.043f;
   if(I==0)Run.warning=Run.clock+.115f;else Run.lastSlam=Run.clock-.11f;
  }else if(I<4){
   Run.phase=I-1;Run.rupture[I-2]=Run.clock-(I==2?1.26f:.81f);
   Run.stagger=Run.rupture[I-2]+1;
   Run.p={I==2?-14.f:11.f,0,52};Run.yaw=I==2?-.385f:.24f;Run.pitch=.33f;
  }else{
   Run.phase=3;Run.fragments=12;Run.boss=I==4?393:1;
   if(I==4){Run.overcharge();Run.clock+=1.41f;Run.pitch=.37f;}
   else{Run.strike();const float Times[]={2.85f,4.46f,5.91f,8.4f};Run.clock+=Times[I-5];}
  }
  Present();
  auto Shown=[&](int32 Id){return Parts[Id]&&Parts[Id]->IsVisible();};
  if(I<2&&(!Shown(Dive::courtFX+30)||!Shown(Dive::courtFX+34)))CheckResult=-30;
  if(I==1&&!Shown(Dive::courtFX+36))CheckResult=-31;
  if(I==3&&(Shown(193)||!Shown(194)))CheckResult=-32;
  if(I==4&&(Shown(192)||!Shown(Dive::courtFX+46)))CheckResult=-33;
  if(I==6&&(!Shown(Dive::courtFX+53)||Shown(62)))CheckResult=-34;
  if(I==8&&(Shown(171)||!Shown(Dive::courtFX+63)))CheckResult=-35;
  if(Battle%Hold==Hold-1)Shot(Frames[I]);
 }
 const int32 Dodge=Battle-9*Hold;
 if(Dodge>=0&&Dodge<4*Hold){
  const int32 I=Dodge/Hold;
  const TCHAR* Frames[]={TEXT("84-crossfire"),TEXT("85-timing"),TEXT("86-counter"),TEXT("87-wake")};
  GalleryFrame=false;Zoom=0;Run=Dive::Game{};Run.startBoss();Run.finishEntry();
  Run.clock=112;Run.phase=1;Run.rupture[0]=104;Run.subtitle=0;
  Run.p={-3,0,59};Run.pitch=I==3?.055f:.34f;Run.yaw=I==3?.41f:.08f;
  Run.nextWave=Run.nextSweep=Run.nextMark=999;Run.ammo=7;Run.shield=62;Run.regen=999;
  if(I==0){
   Run.mark={-2,.09f,59};Run.warning=Run.clock+.87f;Run.wave=24;
   if(!Run.jumpAlert()||Run.exitKey()!=1||Run.precisionReady())CheckResult=-37;
  }else{
   Run.sweepX=I==3?4.f:-3;Run.sweep=Run.clock+.21f;
   if(I==1&&!Run.precisionReady())CheckResult=-38;
   if(I>=2){
    for(int Tick=0;Tick<39;Tick++){
     Dive::Input Keys;Keys.side=I==2?-1.f:0.f;Keys.dash=I==2&&Tick==0;
     Run.step(Keys);
    }
    if(I==2&&(Run.evades!=1||Run.ammo!=40||Run.shield!=74))CheckResult=-39;
    if(I==3&&(Run.evades||Run.shield!=62))CheckResult=-40;
   }
  }
  Present();
  if(I>=2&&(!Parts[Dive::courtFX+53]||!Parts[Dive::courtFX+53]->IsVisible()))CheckResult=-41;
  if(Dodge%Hold==Hold-1)Shot(Frames[I]);
 }
 const int32 Gun=Dodge-4*Hold;
 if(Gun>=0&&Gun<8*Hold){
  const int32 I=Gun/Hold;
  const TCHAR* Frames[]={TEXT("88-meridian"),TEXT("89-cycling"),TEXT("90-azimuth"),TEXT("91-reserve"),
    TEXT("92-release"),TEXT("93-cell"),TEXT("94-latch"),TEXT("95-block")};
  GalleryFrame=false;Zoom=I==2?1.f:0.f;Run=Dive::Game{};
  Run.clock=4;Run.subtitle=0;Run.aim=Zoom;Run.pitch=.048f;
  for(auto& Guard:Run.guards)Guard={};
  if(I==1||I==2||I==3||I==7){
   auto& Unit=Run.guards[0];Unit={Run.eye()+Run.front()*7.4f,110,I==7?7.f:4.8f,true};
   Unit.capacity=110;Unit.role=I==7?Dive::Role::Shield:Dive::Role::Hunter;
   if(I==3)Run.ammo=6;
   Run.shoot();Run.clock+=I==3?.109f:I==7?.071f:.018f;
  }
  if(I>=4&&I<=6){
   Run.ammo=0;Run.load=Run.clock+1.2f*(1-(I==4?.31f:I==5?.51f:.81f));
  }
  Present();
  auto VisibleGun=[&](int32 Id){return Parts[Id]&&Parts[Id]->IsVisible();};
  for(int32 Id:{70,144,145,GunBase,GunBase+1,GunBase+2,GunBase+3})if(!VisibleGun(Id))CheckResult=-42;
  if(I==1||I==2){
   if(!VisibleGun(124)||!VisibleGun(72)||!VisibleGun(GunBase+4)||!VisibleGun(123)||!Run.gildedHit)CheckResult=-43;
  }else if(VisibleGun(124)||VisibleGun(72)||VisibleGun(GunBase+4))CheckResult=-44;
  if(I==5&&(!VisibleGun(146)||Run.pose().draw<.99f))CheckResult=-45;
  if(I==7&&(!Run.platedHit||!VisibleGun(123)))CheckResult=-46;
  if(Gun%Hold==Hold-1)Shot(Frames[I]);
 }
 const int32 Pack=Gun-8*Hold;
 if(Pack>=0&&Pack<8*Hold){
  const int32 I=Pack/Hold;
  const TCHAR* Frames[]={TEXT("96-approach"),TEXT("97-pincer"),TEXT("98-flinch"),TEXT("99-break"),
    TEXT("100-exposed"),TEXT("101-hunter"),TEXT("102-guard"),TEXT("103-weaver")};
  Run=Dive::Game{};Run.clock=4;Run.subtitle=0;Run.round=2;Run.spawn();
  Zoom=0;GalleryFrame=false;
  if(I<=1){
   for(int Step=0;Step<(I?285:142);Step++){Run.clock+=1.f/120;Run.enemies(1.f/120); }
   Run.pitch=.12f;
   if(I==1&&Run.threatSide(0)!=-1)CheckResult=-47;
  }else{
   for(auto& Unit:Run.guards)Unit={};
   auto& Unit=Run.guards[0];
   Unit={Run.eye()+Dive::V{0,.36f,5.3f},I>=5?5:I==2?108:58,I==2?4.37f:6.2f,true};
   Unit.capacity=110;Unit.role=I==2||I==5?Dive::Role::Hunter:I==7?Dive::Role::Weaver:Dive::Role::Shield;
   Run.pitch=.068f;Run.shoot();
   const float Times[]={0,0,.097f,.316f,.82f,.226f,.31f,.29f};
   Run.clock+=Times[I];Run.pitch=.082f;
   if(I==2&&Unit.delay<=0)CheckResult=-48;
   if((I==3||I==4)&&(!Unit.stripped()||Run.braced(0)))CheckResult=-49;
   if(I>=5&&!Run.kills)CheckResult=-50;
  }
  Present();
  if(I==3||I==4){
   for(int Id:{22,23})if(!Parts[Id]||Parts[Id]->IsVisible()!=(I==3))CheckResult=-51;
  }
  if(I==7&&(!Parts[128]||!Parts[128]->IsVisible()))CheckResult=-52;
  if(Pack%Hold==Hold-1)Shot(Frames[I]);
 }
 const int32 UIFrame=Pack-8*Hold;
 if(UIFrame>=0&&UIFrame<5*Hold){
  const int32 I=UIFrame/Hold;
  const TCHAR* Frames[]={TEXT("104-options"),TEXT("105-pause"),TEXT("106-mission"),TEXT("107-atlas"),TEXT("108-charge")};
  Story.start(Dive::Chronicle::Free);GalleryFrame=false;Zoom=0;Deck.back();
  Menu=I==0;PausedRun=false;Logs=0;Run=Dive::Game{};Run.clock=6;Run.subtitle=0;
  if(I==0){Deck.open(LivePrefs());Deck.row=1;Deck.time=5;MenuTime=5;}
  if(I==1||I==2){Run.sector(1,0);Run.checkpoint=4;Run.home();Run.p=Run.plate();Run.progress=3.4f;Run.pitch=-.14f;Run.subtitle=0;}
  if(I==3||I==4){
   Run.startBoss();Run.finishEntry();Run.clock=47;Run.phase=2;Run.boss=928;Run.exposed=Run.clock+8;
   Run.p={-4,0,53};Run.pitch=.33f;Run.ammo=4;Run.shield=19;Run.cd=1.76f;
   if(I==4)Run.load=Run.clock+.43f;
  }
  Present();
  if(I==1){Menu=true;PausedRun=true;}
  if(UIFrame%Hold==Hold-1)Shot(Frames[I]);
 }
 const int32 EbbFrame=UIFrame-5*Hold;
 if(EbbFrame>=0&&EbbFrame<14*Hold){
  const int32 I=EbbFrame/Hold;
  const TCHAR* Frames[]={TEXT("109-broadside"),TEXT("110-needle"),TEXT("111-cannon-sight"),TEXT("112-scope"),
   TEXT("113-journal"),TEXT("114-synchronise"),TEXT("115-ward"),TEXT("116-magnet"),TEXT("117-surge"),
   TEXT("118-meteor"),TEXT("119-grip"),TEXT("120-beacon"),TEXT("121-bridge"),TEXT("122-throne")};
  Run=Dive::Game{};Run.clock=6;Run.subtitle=0;
  Story.start(Dive::Chronicle::Free);Menu=PausedRun=GalleryFrame=false;FieldGuide=I==4;
  Zoom=I==2||I==3?1.f:0;Run.aim=Zoom;Run.pitch=.045f;
  if(I<4){Run.equip(1+I%2);Run.clock+=1;Run.flux=62;}
  if(I==5){for(auto& E:Run.guards)E={};Run.round=3;Run.timer[1]=Run.clock+7;Run.p.x=-5;Run.p.z+=9;Run.pitch=.22f;Run.yaw=-.27f;}
  if(I>=6&&I<=8){
   for(auto& E:Run.guards)E={};
   for(int J=0;J<3;J++)Run.guards[J]={Run.eye()+Dive::V{(J-1)*2.7f,.35f,8.f+J},94,10,true};
   Dive::Input Use;Use.ward=I==6;Use.grenade=I==7;Use.surge=I==8;
   Run.shield=43;Run.flux=100;Run.powers(Use);
   if(I==7){Run.clock+=.39f;Run.powers({});}
   Run.clock+=.112f;
  }
  if(I==9||I==10||I==13){
   Run.startBoss();Run.finishEntry();Run.clock=24;Run.subtitle=0;
   if(I==9){
    Run.phase=3;Run.boss=600;Run.fragments=7;Run.resetNodes();
    for(int J=0;J<3;J++)Run.guards[J]={Run.eye()+Dive::V{(J-1)*3.5f,5.f+J,9.f+J},80,28,true};
    Run.pitch=.53f;Run.equip(2);Run.clock+=.8f;
   }else if(I==10){
    Dive::V Grip{};
    Dive::scene(Run,[&](Dive::Piece P){if(P.id==1)Grip=P.pos;});
    GalleryFrame=true;Run.p=Grip+Dive::V{-4,-6,-13};Run.pitch=.31f;Run.yaw=.30f;
   }else {Run.p={0,0,48};Run.pitch=.36f;GalleryFrame=true;}
  }
  if(I==11||I==12){Story.start(I==11?Dive::Chronicle::Signal:Dive::Chronicle::Evacuation);Story.time=I==11?4.62f:7.91f;}
  Present();
  auto ActiveEbb=[&](int Id){return Parts[Id]&&Parts[Id]->IsVisible();};
  if(I<4&&(!ActiveEbb(GunBase+22+I%2*3)||!ActiveEbb(GunBase+23+I%2*3)))CheckResult=-57;
  if((I==6&&!ActiveEbb(GunBase+11))||(I==7&&!ActiveEbb(GunBase+7))||(I==8&&!ActiveEbb(GunBase+12)))CheckResult=-58;
  if(I==10&&(!ActiveEbb(1)||!ActiveEbb(191)||
    !Parts[1]->GetComponentTransform().Equals(Parts[191]->GetComponentTransform(),.001)))CheckResult=-59;
  if(EbbFrame%Hold==Hold-1)Shot(Frames[I]);
 }
 const int32 RigFrame=UIFrame-19*Hold;
 if(RigFrame>=0&&RigFrame<15*Hold){
  const int32 I=RigFrame/Hold,W=I/5,T=I%5;
  const TCHAR* Files[]={TEXT("123-auto"),TEXT("124-inspect"),TEXT("125-grasp"),TEXT("126-extract"),TEXT("127-fire"),
    TEXT("128-cannon"),TEXT("129-casing"),TEXT("130-dock"),TEXT("131-cassette"),TEXT("132-shot"),
    TEXT("133-rifle"),TEXT("134-lumen"),TEXT("135-unseat"),TEXT("136-key"),TEXT("137-aim")};
  Story.start(Dive::Chronicle::Free);FieldGuide=Menu=PausedRun=GalleryFrame=false;Zoom=0;
  Run=Dive::Game{};Run.clock=5;Run.subtitle=0;Run.pitch=.062f;
  for(auto& Unit:Run.guards)Unit={};
  Run.equip(W);Run.clock+=1;Run.ammo=Run.capacity()-2;
  if(T==1)Run.lookAt=Run.clock-.87f;
  if(T==2||T==3)Run.load=Run.clock+1.2f*(T==2?.76f:.5f);
  if(T==4){Run.aim=Zoom=W==2?1.f:0.f;Run.shoot();Run.clock+=.017f;}
  Present();
  for(int32 Id=ArmsBase;Id<NumbersBase;Id++)if(!Parts[Id]||!Parts[Id]->IsVisible())CheckResult=-61;
  for(int32 Id=NumbersBase;Id<LegionBase;Id++){
   const bool Expected=Id==NumbersBase+Run.ammo/10||Id==NumbersBase+10+Run.ammo%10;
   if(!Parts[Id]||Parts[Id]->IsVisible()!=Expected)CheckResult=-62;
  }
  if(RigFrame%Hold==Hold-1)Shot(Files[I]);
 }
 const int32 PatrolFrame=UIFrame-34*Hold;
 if(PatrolFrame>=0&&PatrolFrame<12*Hold){
  const int32 I=PatrolFrame/Hold;
  const int32 Times[]={20,48,68,22,46,73,20,31,46,62,32,69};
  const TCHAR* Files[]={TEXT("138-run"),TEXT("139-close"),TEXT("140-slash"),TEXT("141-advance"),
   TEXT("142-guard"),TEXT("143-swing"),TEXT("144-block"),TEXT("145-fracture"),TEXT("146-recover"),
   TEXT("147-fall"),TEXT("148-pair"),TEXT("149-evade")};
  Story.start(Dive::Chronicle::Free);FieldGuide=Menu=PausedRun=false;Zoom=0;
  GalleryFrame=I==1||I==4||I==7||I==10;
  Run=Dive::drill(I<3?0:I<6?1:I<10?2:3,Times[I]);Present();
  for(int K=0;K<6;K++){
   const auto& Unit=Run.guards[K];
   if(!Unit.life||!Unit.body.active)continue;
   for(int J=0;J<=15;J++){
    const int Id=LegionBase+K*Dive::legionStride+J;
    if(!Parts[Id]||!Parts[Id]->IsVisible()||Parts[Id]->GetComponentTransform().ContainsNaN())CheckResult=-66;
   }
   if(Parts[21+4*K]&&Parts[21+4*K]->IsVisible())CheckResult=-67;
  }
  if(PatrolFrame%Hold==Hold-1)Shot(Files[I]);
 }
 if(UIFrame==46*Hold){
  FieldGuide=false;
  GalleryFrame=false;Menu=false;PausedRun=false;Deck.back();Run=Reel.Last();Story.start(Dive::Chronicle::Free);
  const auto Original=LivePrefs();
  auto Test=Original;Test.scale=85;Test.shadow=1;Test.cap=120;Test.sense=19;Test.rate=true;
  ApplyPrefs(Test);
  const auto Applied=LivePrefs();
  if(Applied.scale!=85||Applied.shadow!=1||Applied.cap!=120||Applied.sense!=19||!Applied.rate)CheckResult=-56;
  ApplyPrefs(Original);
 }
 if(UIFrame==46*Hold+3){
  float MissTime=0;
  const int AltResult=Dive::playback([&MissTime](const Dive::Game& Frame){MissTime=Frame.dead;},8);
  if(Intervals.IsEmpty()||Run.alive()||Run.kills<32||Run.phase!=3||AltResult||MissTime<=300.f)CheckResult=-4;
  Intervals.Sort();
  int32 Count=Intervals.Num();
  FString Stats=FString::Printf(TEXT("%s code=%d frames=%d guards=%d chains=%d hp=%d finish_s=%.2f direct_over_5min=%d miss_1_in_8_s=%.2f median_ms=%.3f p95_ms=%.3f\n"),
   CheckResult?TEXT("FAIL"):TEXT("PASS"),CheckResult,Count,Run.kills,Run.phase,Run.boss,Run.dead,int(Run.dead>300.f),MissTime,
   Count?Intervals[Count/2]:0.f,Count?Intervals[Count*95/100]:0.f);
  FFileHelper::SaveStringToFile(Stats,*(OutDir/TEXT("result.txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
  FPlatformMisc::RequestExit(false);
 }
}
