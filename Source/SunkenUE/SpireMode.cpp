#include "SpireMode.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/LightComponent.h"
#include "Components/SceneComponent.h"
#include "GameFramework/PlayerController.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWaveProcedural.h"
#include "Modules/ModuleManager.h"
#include "Misc/ConfigCacheIni.h"
#include "SpireCheck.inl"
#include "SpireHelm.inl"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, SunkenUE, "SunkenUE");

ASpireMode::ASpireMode(){
 DefaultPawnClass=ASpirePawn::StaticClass();
 HUDClass=ASpireHUD::StaticClass();
}
ASpirePawn::ASpirePawn(){
 PrimaryActorTick.bCanEverTick=true;
 SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Origin")));
 View=CreateDefaultSubobject<UCameraComponent>(TEXT("View"));View->SetupAttachment(RootComponent);
}
static FVector MapPoint(Dive::V P){return FVector(P.z,P.x,P.y)*100.;}
static bool IsBossShape(Dive::Shape S){
 return S==Dive::Warden||S==Dive::Mask||S==Dive::Crown||S==Dive::ArmL||S==Dive::ArmR||
  S==Dive::Gauntlet||S==Dive::Palm||S==Dive::Digits||S==Dive::Claws||S==Dive::Fan||S==Dive::Willbreaker;
}
#include "SpireAtmosphere.inl"
#include "SpireStory.inl"
void ASpirePawn::BeginPlay(){
 Super::BeginPlay();
 Paint=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Astral.M_Astral"));
 Horizon=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Daybreak.M_Daybreak"));
 Daybreak=UMaterialInstanceDynamic::Create(Horizon,this);
 Stone=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_TidalStone.M_TidalStone"));
 Sea=UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Tide.M_Tide")),this);
 Regalia=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Regalia.M_Regalia"));
 Umbra=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Umbra.M_Umbra"));
 AmbientVisibility.SetNum(Dive::Count);
 Abbey=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Abbey.M_Abbey"));
 Veil=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Veil.M_Veil"));
 Boss=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Boss.M_Boss"));
 BossUVs.SetNum(Dive::Count);
 Falls=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Cascade.M_Cascade"));
 SounderSkin=UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Sounder.M_Sounder")),this);
 Apparition=UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Omen.M_Omen")),this);
 if(!Falls||!Apparition||!SounderSkin||!Abbey||!Veil||!Regalia||!Umbra||!Paint||!Horizon||!Stone||!Sea)UE_LOG(LogTemp,Error,TEXT("Run Tools/Bake.py before play."));
 for(int32 Id=0;Id<Dive::Count;Id++){
  TArray<uint8>& Raw=Streams.AddDefaulted_GetRef();
  FString File=FPaths::ProjectContentDir()/TEXT("Spire")/(FString(UTF8_TO_TCHAR(Dive::names[Id]))+TEXT(".spm"));
  if(Dive::regalia(Id)||Dive::weathered(Id)){
   const auto Path=FPaths::ChangeExtension(File,TEXT("ao"));
   if(!FFileHelper::LoadFileToArray(AmbientVisibility[Id],*Path))UE_LOG(LogTemp,Error,TEXT("Missing visibility %s"),*Path);
  }
  if(!FFileHelper::LoadFileToArray(Raw,*File)||Raw.Num()%108!=0){
   UE_LOG(LogTemp,Error,TEXT("Invalid stream %s"),*File);Raw.Reset();
  }
  if(IsBossShape(Dive::Shape(Id))){
   const auto UvPath=FPaths::ChangeExtension(File,TEXT("buv"));
   if(!FFileHelper::LoadFileToArray(BossUVs[Id],*UvPath)||BossUVs[Id].Num()*36!=Raw.Num()*8){
    UE_LOG(LogTemp,Error,TEXT("Invalid boss UV stream %s"),*UvPath);BossUVs[Id].Reset();
   }
  }
 }
 Parts.SetNum(PartCount);Colors.Init(-1,PartCount);Pulses.SetNum(PartCount);FlashFlags.Init(false,PartCount);
 // Warm side key, cold rim light. One shadow caster, no volumetric ray marching.
 for(int32 Side=0;Side<2;Side++){
  auto* Light=GetWorld()->SpawnActor<ADirectionalLight>(FVector::ZeroVector,Side?FRotator(-29,141,0):FRotator(-39,57,0));
  if(Light){
   auto* Comp=Light->GetLightComponent();Comp->SetMobility(EComponentMobility::Movable);
   Comp->SetLightColor(Side?FLinearColor(.27f,.65f,1.f):FLinearColor(1.f,.765f,.535f));
   Comp->SetIntensity(Side?3.35f:4.83f);Comp->SetCastShadows(!Side);
  }
 }
 if(auto* Haze=GetWorld()->SpawnActor<AExponentialHeightFog>()){
  auto* Fog=Haze->GetComponent();Mist=Fog;
  Fog->SetMobility(EComponentMobility::Movable);
  Fog->SetFogInscatteringColor(FLinearColor(.085f,.205f,.265f));
  Fog->SetFogHeightFalloff(.064f);Fog->SetFogDensity(.043f);
  Fog->SetFogMaxOpacity(.48f);Fog->SetStartDistance(1100.f);
  Fog->SetFogCutoffDistance(25500.f);
 }
 auto& Grade=View->PostProcessSettings;
 Grade.bOverride_BloomIntensity=true;Grade.BloomIntensity=.51f;
 Grade.bOverride_BloomThreshold=true;Grade.BloomThreshold=1.15f;
 Grade.bOverride_VignetteIntensity=true;Grade.VignetteIntensity=.31f;
 Grade.bOverride_ColorContrast=true;Grade.ColorContrast=FVector4(1.018,1.017,1.023,1.025);
 Grade.bOverride_ColorGainShadows=true;Grade.ColorGainShadows=FVector4(.91,.968,1.035,1.);
 Grade.bOverride_ColorGainHighlights=true;Grade.ColorGainHighlights=FVector4(1.023,1.,.96,1.);
 Grade.bOverride_MotionBlurAmount=true;Grade.MotionBlurAmount=0;
 if(auto* PC=Cast<APlayerController>(Controller)){
  PC->SetInputMode(FInputModeGameOnly());PC->bShowMouseCursor=false;
 }
 PrepareAtmosphere();
 PrepareAudio();
 // Build the static kit before gameplay. During combat only its transforms change.
 for(int32 KitIndex=0;KitIndex<3;KitIndex++){
  const int32 KitSlot=KitIndex?GunBase+22+(KitIndex-1)*3:70;
  Place({KitSlot,Dive::Shape(Dive::AsterBody+KitIndex),{},Dive::one,{},Dive::Original});
  Place({KitIndex?KitSlot+1:GunBase,KitIndex==1?Dive::BroadScope:KitIndex==2?Dive::NarrowScope:Dive::Azimuth,{},Dive::one,{},Dive::Original});
  Place({KitIndex?KitSlot+2:GunBase+1,Dive::Shape(Dive::AsterSlide+KitIndex),{},Dive::one,{},Dive::Original});
 }
 for(int32 Digit=0;Digit<20;Digit++)Place({NumbersBase+Digit,Dive::Shape(Dive::Dial0+Digit%10),{},Dive::one,{},Dive::Original});
 const Dive::Shape Gloves[]={Dive::CradleFingers,Dive::CradleThumb,Dive::Vambrace,Dive::PilotFingers,Dive::PilotThumb,Dive::Vambrace,Dive::PilotTrigger,Dive::PilotPalm};
 for(int32 K=0;K<8;K++)Place({ArmsBase+K,Gloves[K],{},Dive::one,{},Dive::Original});
 Place({144,Dive::CradlePalm,{},Dive::one,{},Dive::Original});
 Place({GunBase+2,Dive::FluxLock,{},Dive::one,{},Dive::Original});
 Place({GunBase+3,Dive::FluxCell,{},Dive::one,{},Dive::Original});
 StartCheck();
 if(CheckFrame<0&&GConfig){
  GConfig->GetInt(TEXT("Spire.Journey"),TEXT("Chapter"),Unlocked,GGameUserSettingsIni);
  Unlocked=FMath::Clamp(Unlocked,0,2);
  GConfig->GetInt(TEXT("Spire.Journey"),TEXT("Logs"),Collected,GGameUserSettingsIni);
  Collected&=7;
  GConfig->GetFloat(TEXT("Spire.Controls"),TEXT("Sensitivity"),Sensitivity,GGameUserSettingsIni);
  GConfig->GetBool(TEXT("Spire.Controls"),TEXT("ShowRate"),ShowRate,GGameUserSettingsIni);
  Sensitivity=FMath::Clamp(Sensitivity,.2f,4.f);
 }
 Present();
}
void ASpirePawn::SubmitScenery(Dive::Piece P,bool* Seen,const Dive::Game& Actor){
 auto Add=[&](Dive::Piece Part){Seen[Part.id]=true;Place(Part);};
 if(P.shape!=Dive::Court){
  Add(P);
  if(P.id>=21&&P.id<=41){
   const auto Cowl=Dive::cowl(P,LegionBase,Actor.clock);
   if(Cowl.id>=0)Add(Cowl);
  }
  Dive::dressRoute(Actor,P,Add);
  const auto Layer=Dive::peel(Actor,Dive::attire(P));
  if(Layer.id>=0)Add(Layer);
  if(P.shape==Dive::Willbreaker&&P.id==1){
   const float Grip=1-Dive::Game::ease01((Actor.ending()-1.7f)/1.1f);
   if(Grip>.001f)Add({191,Dive::Votive,P.pos,P.scale*Grip,P.rotation,Dive::Original});

  }else if(P.shape==Dive::Fan){
   const float Side=P.scale.x>0?1.f:-1.f;
   const float Fold=Dive::limit(1-P.scale.y/Dive::Game::titan,0,1);
   const Dive::Piece Flight={172+(Side>0?1:0),Dive::Quill,P.pos+Dive::V{0,0,-4.1f},P.scale,
    {P.rotation.x,P.rotation.y,Side*(.12f+Fold*.88f)+P.rotation.z*.36f},Dive::Original};
   Add(Flight);
   const auto Feather=Dive::peel(Actor,Dive::attire(Flight));
   if(Feather.id>=0)Add(Feather);
  }
  // Second and third act: the same temple light that runs through the vaults,
  // carried by the scene pieces so it scrolls with the ship and the shore.
  if(P.shape==Dive::Skiff){
   const Dive::Voyage Path{Run.shipDistance()};
   const Dive::V Root=P.pos-Dive::V{0,0,Path.m};
   if(Path.m<313)for(int32 K=0;K<4;K++){
    const float Side=K%2?1.f:-1.f;
    Add({164+K,Dive::Cascade,Root+Dive::V{Side*14.4f,0,K<2?91.f:173.f},{-Side,1,1},{},Dive::Original});
   }
   if(Path.m>196)for(int32 K=0;K<2;K++){
    const float Side=K?1.f:-1.f;
    Add({168+K,Dive::FloodDoor,Root+Dive::V{Side*17.8f*Path.opening(),0,Dive::Voyage::gate},{Side,1,1},{},Dive::Original});
   }
   if(Path.ghost()>0)
    Add({170,Dive::Omen,Root+Dive::V{0,2*Path.ease(330,360),451},Dive::one,{},Dive::Original});
   if(Path.m<155)Add({153,Dive::LightVeil,Root+Dive::V{0,0,53},{1.5f,1.6f,1.5f},{},Dive::Amber});
   if(Path.m<229)Add({154,Dive::LightVeil,Root+Dive::V{0,0,129},{1.7f,1.4f,2.1f},{},Dive::Ice});
   if(Path.m>237)Add({155,Dive::LightVeil,Root+Dive::V{0,0,392},{1.6f,2.4f,2.1f},{},Dive::Amber});
  }
  else if(P.shape==Dive::Outbound)
   Add({159,Dive::LightVeil,P.pos+Dive::V{0,0,-58},Dive::one,{},Dive::Amber});
  else if(P.shape==Dive::Inbound){
   Add({160,Dive::LightVeil,P.pos+Dive::V{0,0,10},Dive::one,{},Dive::Ice});
   Add({161,Dive::LightVeil,P.pos+Dive::V{0,0,28},Dive::one,{},Dive::Amber});
  }else if(P.shape==Dive::Temple){
   Add({162,Dive::LightVeil,P.pos+Dive::V{0,0,60},Dive::one,{},Dive::Ice});
   Add({163,Dive::LightVeil,P.pos+Dive::V{0,0,95},Dive::one,{},Dive::Amber});
  }
  return;
 }
 const bool InMovie=Story.id!=Dive::Chronicle::Free;
 const bool FirstAct=Run.stage==0&&!InMovie&&(!Menu||PausedRun);
 const bool Signal=Story.id==Dive::Chronicle::Signal;
 const Dive::Shape Halls[]={Dive::Court,Dive::RelayVault,Dive::SunVault};
 for(int32 Room=0;Room<3;++Room){
  // Keep opened doorways continuous in both directions. Ship rebase moves
  // the entire southern shore, including the three vaults, by the same delta.
  if(FirstAct&&Room>Run.room+1)continue;
  const int32 Id=Room?147+Room:134;
  const Dive::Piece HallPiece={Id,Halls[Room],P.pos,Dive::one,{},Dive::Original};
  Add(HallPiece);
  if((FirstAct&&(Room==Run.room||(Room==Run.room+1&&Run.gate)))||(Signal&&Room==0))Dive::dressRoute(Run,HallPiece,Add);
  if(FirstAct||(Signal&&Room==0)){
   const Dive::Tint Hue=Room==1?Dive::Amber:Room==2?Dive::Red:Dive::Ice;
   Add({150+Room,Dive::LightVeil,P.pos+Dive::V{0,0,-134.5f+24*Room},Dive::one,{},Hue});
  }
 }
}
void ASpirePawn::Place(Dive::Piece P){
 // Keep the articulated rig and the cinematic layer IDs stable.
 switch(P.shape){
  case Dive::Fan:P.shape=Dive::SunSail;break;
  case Dive::Quill:P.shape=Dive::LaceWing;break;
  case Dive::Pinion:P.shape=Dive::SilkEdge;break;
  case Dive::MoonComb:P.shape=Dive::SolCrown;break;
  case Dive::ConchGuard:P.shape=Dive::Pauldron;break;
  case Dive::RibMantle:P.shape=Dive::Tabard;break;
  case Dive::TideHelm:P.shape=Dive::CrestGuard;break;
  case Dive::Willbreaker:P.shape=Dive::BeaconBlade;break;
  case Dive::Votive:P.shape=Dive::Clasp;break;
  default:break;
 }
 auto& Component=Parts[P.id];
 if(!Component){
  Component=NewObject<UProceduralMeshComponent>(this);
  Component->SetupAttachment(RootComponent);Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  // The sun projects the silhouette. Keep the smaller articulated arm pieces and FX out of the shadow pass.
  const int32 JointIndex=P.id>=LegionBase?(P.id-LegionBase)%Dive::legionStride:-1;
  const bool InfantryShadow=(JointIndex>=0&&JointIndex<=8)||JointIndex==12||JointIndex==16;
  Component->SetCastShadow(InfantryShadow||P.id==148||P.id==149||P.id==0||P.id==134||P.id==135||P.id==57||P.id==58||P.id==117||P.id==142||P.id==143||(P.id>=118&&P.id<=122)||(P.id>=21&&P.id<=41&&(P.id-21)%4==0));Component->RegisterComponent();
 }
 const bool Body=P.shape==Dive::PhalanxHull||P.shape==Dive::RacerHull||P.shape==Dive::Drone||P.shape==Dive::Marshal||P.shape==Dive::Harrier||P.shape==Dive::Bastion||P.shape==Dive::Cantor;
 const bool Flash=Body&&P.tint==Dive::Frost;
 const auto Tone=Flash?Dive::Original:P.tint;
 if(Colors[P.id]!=int32(Tone)+int32(P.shape)*16){
  Colors[P.id]=int32(Tone)+int32(P.shape)*16;
  const auto& Raw=Streams[int32(P.shape)];
  TArray<FVector> Positions,Normals;TArray<int32> Tri;TArray<FLinearColor> Vertex;
  const FLinearColor Palette[]={FLinearColor::White,{.12f,.96f,1.f},{1.f,.64f,.15f},{1.f,.05f,.02f},{.046f,.05f,.08f},FLinearColor::White};
  const int32 Num=Raw.Num()/36;
  const bool Kit=P.shape>=Dive::AsterBody&&P.shape<=Dive::Dial9;
  const bool Inlay=P.shape>=Dive::TideHelm||(P.shape>=Dive::SunSail&&P.shape<=Dive::Clasp);
  const bool Armor=(P.shape>=Dive::PhalanxHull&&P.shape<=Dive::TowerArray&&P.shape!=Dive::ShieldWake)||Kit||Inlay||Dive::regalia(P.shape);
  const auto& Occlusion=AmbientVisibility[int32(P.shape)];
  Positions.Reserve(Num);Normals.Reserve(Num);Vertex.Reserve(Num);Tri.Reserve(Num);
  TArray<FVector2D> Tex,Finish,HallData;
  TArray<FProcMeshTangent> Tangents;
  Tex.Reserve(Num);Finish.Reserve(Num);Tangents.Reserve(Num);
  const bool SkyMesh=P.shape==Dive::Sky;
  const bool BossTex=Boss&&BossUVs[int32(P.shape)].Num()==Num*8;
  const bool Hall=P.shape==Dive::Court||P.shape==Dive::RelayVault||P.shape==Dive::SunVault;
  const bool Coast=(P.shape>=Dive::Covenant&&P.shape<=Dive::ShockSeal)||Dive::relief(P.shape)||(P.shape>=Dive::Harbour&&P.shape<=Dive::FloodDoor)||(P.shape>=Dive::Basilica&&P.shape<=Dive::Votive);
  const bool Hallwork=Coast||Hall||P.shape==Dive::Temple||P.shape==Dive::Viaduct||P.shape==Dive::Inbound||P.shape==Dive::Outbound||P.shape==Dive::Trench||P.shape==Dive::Skiff;
  if(Hallwork)HallData.Reserve(Num);
  const bool GroundMesh=Coast||P.shape==Dive::Temple||Hall||P.shape==Dive::Viaduct||P.shape==Dive::Inbound||P.shape==Dive::Outbound||P.shape==Dive::Trench||P.shape==Dive::Skiff;
  const bool Large=Inlay||P.shape==Dive::Warden||P.shape==Dive::Mask||P.shape==Dive::Fan||P.shape==Dive::Gauntlet||P.shape==Dive::Palm||P.shape==Dive::Digits||P.shape==Dive::Claws||
     P.shape==Dive::ArmL||P.shape==Dive::ArmR||P.shape==Dive::Crown||P.shape==Dive::Orrery||P.shape==Dive::Willbreaker;
  for(int32 I=0;I+36<=Raw.Num();I+=36){
   float A[9];FMemory::Memcpy(A,Raw.GetData()+I,36);
   const FVector Pt(-A[2],A[0],A[1]),N(-A[5],A[3],A[4]);
   Positions.Add(Pt*100.);
   Normals.Add(N);
   if(BossTex){
    const uint8* Uv=BossUVs[int32(P.shape)].GetData()+(I/36)*8;
    float U,V;FMemory::Memcpy(&U,Uv,4);FMemory::Memcpy(&V,Uv+4,4);
    Tex.Emplace(U,V);
   }else if(P.shape==Dive::LightVeil){
    Tex.Emplace(A[6],A[7]);
   }else if(P.shape==Dive::Sounder){
    Tex.Emplace(Pt.Y,Pt.X);
   }else if(P.shape==Dive::Cascade){
    Tex.Emplace(Pt.X,Pt.Z);
   }else if(P.shape==Dive::Tide){
    Tex.Emplace(Pt.X,Pt.Y);
   }else if(SkyMesh){
    const FVector D=Pt.GetSafeNormal();
    double U=.5+FMath::Atan2(D.Y,D.X)/(2.*UE_DOUBLE_PI);
    if(I%108!=0){
     double First=Tex[Tex.Num()-(I%108)/36].X;
     if(U-First>.5)U-=1;
     if(First-U>.5)U+=1;
    }
    Tex.Emplace(U,.5-FMath::Asin(FMath::Clamp(D.Z,-1.,1.))/UE_DOUBLE_PI);
   }else{
    const FVector Local=P.shape==Dive::Gate?Pt*FVector(.5,24,6):Pt;
    const FVector Abs=N.GetAbs();
    const bool Top=Abs.Z>.65;
    const bool Front=Abs.X>=Abs.Y;
    const double Frequency=GroundMesh||P.shape==Dive::Gate?.28:Large?1.22:(Kit||P.shape==Dive::Emitter||P.shape==Dive::Glove)?4.4:1.08;
    FVector Tangent=(Top||Front)?FVector::RightVector:FVector::ForwardVector;
    const FVector Bitangent=Top?FVector::ForwardVector:FVector::UpVector;
    Tex.Emplace(FVector::DotProduct(Local,Tangent)*Frequency,FVector::DotProduct(Local,Bitangent)*Frequency);
    Tangent=(Tangent-N*FVector::DotProduct(N,Tangent)).GetSafeNormal();
    Tangents.Emplace(Tangent,FVector::DotProduct(FVector::CrossProduct(N,Tangent),Bitangent)<0);
   }
   FLinearColor C=Palette[int32(Tone)]*FLinearColor(A[6]*A[6],A[7]*A[7],A[8]*A[8]);
   if(P.shape==Dive::LightVeil)C=Palette[int32(Tone)];
   const bool Gold=A[6]>.43f&&A[6]>A[7]*1.13f&&A[7]>A[8]*1.16f;
   const bool Bright=A[8]>1.02f&&A[7]>.88f&&A[6]<.76f;
   const bool Lamp=Bright||(A[6]>1.45f&&A[7]<.69f);
   const bool Marker=Tone!=Dive::Original&&Tone!=Dive::Dark;
   const bool Rock=GroundMesh&&!Gold&&!Lamp;
   if(Gold){C.R*=.86f;C.G*=.82f;C.B*=.77f;}
   if(Rock){C.R*=.66f;C.G*=.76f;C.B*=.82f;}
   C.A=P.shape==Dive::Heart?.58f:Marker?.71f:Lamp?.89f:.035f;
   if(BossTex){
    Finish.Emplace(0.,0.);
   }else if(Hallwork){
    const bool Foliage=A[7]>A[8]*1.29f&&A[7]>A[6]*1.42f;
    const bool Tile=Pt.Z<=.001&&N.Z>.65&&A[6]>.3f&&!Gold;
    HallData.Emplace(Pt.Z,Foliage?1.:Tile?.5:0.);
    // Occlusion is baked in local space. The moving ship retains its own shading.
    const float Exposure=Occlusion.Num()==Num?Occlusion[I/36]/255.f:1.f;
    const float Visibility=Lamp?1.f:.31f+.69f*Exposure;
    C.R*=Visibility;C.G*=Visibility;C.B*=Visibility;
    const float Wear=Gold?(1-Exposure)*.24f:0.f;
    Finish.Emplace(Gold?.86f-Wear:Lamp?.03f:Tile?.18f:.095f,
       Gold?.225f+Wear:Tile?.386f:.628f+.073f*(1-Exposure));
   }else if(Armor){
    const bool Porcelain=!Lamp&&!Gold&&A[6]>.71f&&A[7]>.65f;
    const float Ao=Occlusion.Num()==Num?Occlusion[I/36]/255.f:1.f;
    C.A=Lamp?1.f:.815f*Ao;
    Finish.Emplace(Lamp?.03:Gold?.87:Porcelain?.16:.54,Lamp?.29:Gold?.242:Porcelain?.315:.39);
   }else Finish.Emplace(Marker||Lamp?.04:Gold?.78:Rock?.17:.53,Gold?.285:Rock?.64:Marker?.47:.35);
   Vertex.Add(C);Tri.Add(I/36);
  }
  if(BossTex){
   TArray<FVector> Tan,Bit;Tan.SetNumZeroed(Num);Bit.SetNumZeroed(Num);
   for(int32 T=0;T+2<Tri.Num();T+=3){
    const int32 I0=Tri[T],I1=Tri[T+1],I2=Tri[T+2];
    const FVector E1=Positions[I1]-Positions[I0],E2=Positions[I2]-Positions[I0];
    const FVector2D D1=Tex[I1]-Tex[I0],D2=Tex[I2]-Tex[I0];
    const double Det=D1.X*D2.Y-D2.X*D1.Y;
    if(FMath::Abs(Det)<1e-12)continue;
    const double Inv=1./Det;
    const FVector T1=(E1*D2.Y-E2*D1.Y)*Inv,B1=(E2*D1.X-E1*D2.X)*Inv;
    Tan[I0]+=T1;Tan[I1]+=T1;Tan[I2]+=T1;
    Bit[I0]+=B1;Bit[I1]+=B1;Bit[I2]+=B1;
   }
   Tangents.SetNum(Num);
   for(int32 I=0;I<Num;I++){
    const FVector Nn=Normals[I].GetSafeNormal();
    FVector T=(Tan[I]-Nn*FVector::DotProduct(Nn,Tan[I])).GetSafeNormal();
    if(T.IsNearlyZero())T=FVector::CrossProduct(Nn,FVector::UpVector).GetSafeNormal();
    if(T.IsNearlyZero())T=FVector::CrossProduct(Nn,FVector::RightVector).GetSafeNormal();
    Tangents[I]=FProcMeshTangent(T,FVector::DotProduct(FVector::CrossProduct(Nn,T),Bit[I])<0);
   }
  }
  Component->CreateMeshSection_LinearColor(0,Positions,Tri,Normals,Tex,Finish,HallData,TArray<FVector2D>(),Vertex,Tangents,false,false);
  UMaterialInterface* Surface=Paint.Get();
   if(BossTex)Surface=Boss.Get();
  else if(P.shape==Dive::Sounder)Surface=SounderSkin.Get();
  else if(P.shape==Dive::Cascade)Surface=Falls.Get();
  else if(P.shape==Dive::Omen)Surface=Apparition.Get();
  else if(Hallwork)Surface=Abbey.Get();
  else if(P.shape==Dive::LightVeil)Surface=Veil.Get();
  else if(Armor)Surface=Regalia.Get();
  else if(P.shape==Dive::Heart)Surface=Umbra.Get();
  else if(SkyMesh)Surface=Daybreak.Get();
  else if(P.shape==Dive::Tide)Surface=Sea.Get();
  else if(GroundMesh||P.shape==Dive::Gate)Surface=Stone.Get();
  Component->SetMaterial(0,Surface);
  if(Body){
   auto* Instance=Component->CreateDynamicMaterialInstance(0,Surface);
   Pulses[P.id]=Instance;
   FlashFlags[P.id]=false;
  }
 }
 if(Body&&Pulses[P.id]&&FlashFlags[P.id]!=Flash){
  FlashFlags[P.id]=Flash;
  Pulses[P.id]->SetScalarParameterValue(TEXT("Pulse"),Flash?.154f:0.f);
 }
 const FVector S(P.scale.z,P.scale.x,P.scale.y);
 const auto R=P.rotation;
 Component->SetWorldTransform(FTransform(FRotator(R.x*57.29578,-R.y*57.29578,-R.z*57.29578),MapPoint(P.pos),S));
 Component->SetVisibility(true);
}
Dive::Piece ASpirePawn::Water(const Dive::Game* Crossing,float Dawn){
 // The ship stays still in render space. Add the exact travel distance back in the shader.
 const float Distance=Crossing?Crossing->shipDistance():0.f;
 const float Speed=Crossing?Dive::Game::ease01(FMath::Min(Crossing->voyage,70.f-Crossing->voyage)*.25f):0.f;
 const Dive::Voyage Path{Distance};
 const bool Royal=(!Menu&&Run.stage==2&&Story.id!=Dive::Chronicle::Report)||(Menu&&!PausedRun);
 const bool Opening=Story.id==Dive::Chronicle::Threshold;
 const float Curtain=Opening?Dive::Game::ease01((Story.time-2.6f)/2.75f)*(1-Dive::Game::ease01((Story.time-9.4f)/6.4f)):0.f;
 const float LastLight=Royal&&!Opening&&!Run.alive()?Dive::smooth(Run.ending(),4.1f,11.84f):0.f;
 const float Night=Royal?(1-LastLight)*(1-Dawn):0.f;
 const float Dark=Path.darkness()+Night*(.28f+.69f*Curtain);
 const float Sun=Path.sunset()+Night*(Opening?.11f:Run.phase>=3?.81f:Run.phase>=1?.38f:.11f);
 if(Daybreak)Daybreak->SetScalarParameterValue(TEXT("Eclipse"),Night);
 if(SounderSkin)SounderSkin->SetScalarParameterValue(TEXT("Travel"),Distance);
 if(Apparition)Apparition->SetScalarParameterValue(TEXT("Presence"),Path.ghost());
 if(Daybreak){
  Daybreak->SetScalarParameterValue(TEXT("Abyss"),Dark);
  Daybreak->SetScalarParameterValue(TEXT("Embers"),Sun);
 }
 if(LastDark!=Dark||LastSun!=Sun){
  LastDark=Dark;LastSun=Sun;
  if(Mist){
   Mist->SetFogDensity(.043f+Dark*.049f+Sun*.025f);
   Mist->SetFogMaxOpacity(.48f+Dark*.41f+.24f*Sun);
   Mist->SetFogInscatteringColor(FMath::Lerp(FMath::Lerp(FLinearColor(.085f,.205f,.265f),FLinearColor(.012f,.058f,.115f),Dark),FLinearColor(.32f,.148f,.071f),Sun));
  }
  auto& Grade=View->PostProcessSettings;
  Grade.bOverride_ColorGain=true;
  Grade.ColorGain=FVector4(1.-.48*Dark+.061*Sun,1.-.26*Dark-.08*Sun,1.-.076*Dark-.22*Sun,1.);
 }
 if(Sea){
  Sea->SetScalarParameterValue(TEXT("Abyss"),Dark);
  Sea->SetScalarParameterValue(TEXT("Embers"),Sun);
  Sea->SetScalarParameterValue(TEXT("Swimmer"),Path.swim());
  Sea->SetScalarParameterValue(TEXT("Travel"),Distance);
  Sea->SetScalarParameterValue(TEXT("Speed"),Speed);
  Sea->SetScalarParameterValue(TEXT("Dawn"),Dawn);
  Sea->SetScalarParameterValue(TEXT("Channel"),Crossing?1.f:0.f);
 }
 return {147,Dive::Tide,{0,Royal?-9.2f:-2.15f,Crossing?Crossing->shipOrigin():0.f},Dive::one,{},Dive::Original};
}
void ASpirePawn::Present(){
 if(!Menu&&Story.id!=Dive::Chronicle::Free){PresentStory();return;}
 LastThroneShot=-1;
 if(Daybreak)Daybreak->SetScalarParameterValue(TEXT("Dawn"),0.f);
 const bool Intro=Menu&&!PausedRun;
 const auto Final=Dive::lastView(Run);
 const float Blend=Final.blend;
 const auto Eye=Intro?Dive::V{14+1.58f*Dive::sin(MenuTime*.157f),20.5f+.71f*Dive::sin(MenuTime*.28f),55+1.27f*Dive::sin(MenuTime*.192f)}:Final.eye;
 const auto Pos=MapPoint(Eye);
 FRotator Rot=Intro?FRotator(10-.6f*Dive::sin(MenuTime*.28f),-34-1.12f*Dive::sin(MenuTime*.157f),0):FRotator(Run.pitch*57.29578,Run.yaw*57.29578,0);
 if(!Intro&&!Run.alive()){
  FRotator Target=(MapPoint(Final.look)-Pos).Rotation();
  Rot=FQuat::Slerp(Rot.Quaternion(),Target.Quaternion(),Blend).Rotator();
 }
 if(!Intro&&Run.rising())Rot=FRotator(6.f+14.f*Run.rise(),0,0);
 if(!Intro&&Run.alive()){
  const float J=Run.clock-Run.lastEvade<.32f?0.f:FMath::Clamp(Run.shock-Run.clock,0.f,.32f)*(1-Focus());
  Rot.Pitch+=Run.recoil()*.22f*(1-Focus());
  Rot.Pitch+=J*1.45f*FMath::Sin(Run.clock*69.f);
  Rot.Roll+=J*1.16f*FMath::Cos(Run.clock*46.f);
 }
 View->SetWorldLocationAndRotation(Pos,Rot);
  View->SetFieldOfView(LegionTour||(GalleryFrame&&Run.guards[0].body.active)?79.f:Intro?87.f:Run.rising()?83.f+22.f*Run.rise():(105.f-(105.f-Run.lensFov())*Focus())*(1-Blend)+Final.lens*Blend);
 bool Seen[PartCount]={};
 Dive::Game Exhibit;
 const Dive::Game& Model=Intro?Exhibit:Run;
 auto Submit=[&](Dive::Piece P){SubmitScenery(P,Seen,Model);};
 if(Intro){Exhibit.startBoss();Exhibit.arrived=-9;Exhibit.clock=MenuTime;Dive::scene(Exhibit,Submit);DrawAtmosphere(Exhibit,Pos,Rot);}
 else{Dive::scene(Run,Submit);Dive::legion(Run,LegionBase,Submit);Dive::combatFX(Run,Submit);Dive::abilities(Run,GunBase+5,Submit);DrawAtmosphere(Run,Pos,Rot);}
 if(Intro||Run.stage==2)DressThrone(Model,Seen);
 Submit(Water(!Intro&&Run.stage==1?&Run:nullptr));
 Submit({71,Dive::Sky,Eye,Dive::one*2.1f,{},Dive::Original});
 if(!GalleryFrame&&(!Showcase||ArmoryTour)&&!Menu&&Run.alive()&&!Run.rising()){
  #include "ArsenalView.inl"
  const FVector Muzzle=Held.TransformPosition(FVector(Run.weapon==2?85.7:Run.weapon==1?58.3:59.6,0,0));
  if(Run.shotAge()<.057f){
   const float Power=(1-Dive::Game::ease01(Run.shotAge()/.057f))*(1-.69f*Aim);
   const float Roll=Run.roundsFired*137.508f+Run.shotAge()*1580.f;
   Mount(124,Dive::SunJet,Pose*FRotator(0,0,Roll).Quaternion(),Muzzle,FVector(Weapon==2?1.72:.68+.42*Power,Weapon==1?1.73:.98,Weapon==1?1.73:.98)*Power);
   for(int32 I=0;I<3;I++){
    const FQuat Axis=Pose*FRotator(0,0,Roll+I*120).Quaternion();
    Mount(Dive::effectEnd+I,Dive::Shard,Axis,Muzzle+Axis.RotateVector(FVector(5,0,5.6)*Power),
      FVector(.137,.012,.031)*Power,Dive::Ice);
   }
  }
  // Draw only the visible portion of the shot. Gameplay still resolves at trigger time.
  if(Run.beam>Run.clock){
   const FVector Start=Camera.TransformPosition(Muzzle);
   const FVector Delta=MapPoint(Run.trailEnd)-Start;
   const float Length=float(Delta.Size());
   const float Age=Dive::limit(1-(Run.beam-Run.clock)/.053f,0,1);
   if(Length>8&&FVector::DotProduct(Delta,Rot.Vector())>0){
    const auto Along=Delta.Rotation().Quaternion();
    auto Streak=[&](int32 Id,float A,float B,float Width,Dive::Tint Hue){
     Submit({Id,Dive::Box,{},Dive::one,{},Hue});
     Parts[Id]->SetWorldTransform(FTransform(Along,Start+Delta*((A+B)*.5f),FVector((B-A)*Length*.01f,Width,Width)));
    };
    const float Head=.25f+.75f*Dive::Game::ease01(Age/.62f);
    const float Tail=.94f*Dive::Game::ease01(Age);
    Streak(72,Tail,Head,.009f*(1-.8f*Age)*(1-.55f*Aim),Weapon==1?Dive::Amber:Dive::Ice);
    Streak(GunBase+4,FMath::Max(Tail,Head-.115f),Head,.019f*(1-.75f*Age)*(1-.43f*Aim),Dive::Amber);
   }
  }
 }
 for(int32 I=0;I<Parts.Num();I++)if(!Seen[I]&&Parts[I])Parts[I]->SetVisibility(false);
}
void ASpirePawn::Tick(float Dt){
 Super::Tick(Dt);
 Rate=FMath::FInterpTo(Rate,1.f/FMath::Max(Dt,.001f),Dt,4.f);
 MixAudio(Dt);
 auto* PC=Cast<APlayerController>(Controller);
 if(CheckFrame>=0){
  if(Showcase){AdvanceCheck();return;}
  if(!PC){CheckResult=-6;AdvanceCheck();return;}
  const int32 N=TestInput++;
  auto Send=[&](FKey Key,bool Pressed){
   PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,Pressed?IE_Pressed:IE_Released,Pressed?1.f:0.f,false,FPlatformTime::Cycles64()));
  };
  if(N==2||N==3)Send(EKeys::O,N==2);
  if(N==4||N==5)Send(EKeys::Left,N==4);
  if(N==6||N==7)Send(EKeys::Down,N==6);
  if(N==8&&(!Deck.options||Deck.row!=1||Deck.draft.scale!=FMath::Max(60,LivePrefs().scale-5)))CheckResult=-53;
  if(N==9||N==10)Send(EKeys::Escape,N==9);
  if(N==12&&(Deck.options||!Menu||Deck.item))CheckResult=-54;
  if(N==15||N==17)Send(EKeys::Enter,N==15);
  if(N==17||N==18)Send(EKeys::P,N==17);
  if(N==19&&(!Menu||!PausedRun||!Story.filming()))CheckResult=-10;
  if(N==19||N==20)Send(EKeys::Enter,N==19);
  if(N==21&&(Menu||PausedRun||!Story.filming()))CheckResult=-11;
  if(N==21||N==22)Send(EKeys::SpaceBar,N==21);
  if(N==23||N==50){
   Send(EKeys::W,N==23);Send(EKeys::SpaceBar,N==23);Send(EKeys::LeftMouseButton,N==23);
  }
  if(N==48&&(Menu||Run.p.z<=-141.5f||Run.ammo>=Run.magazine||Run.p.y<=0))CheckResult=-7;
  if(N==52||N==54)Send(EKeys::P,N==52);
  if(N==54||N==55)Send(EKeys::O,N==54);
  if(N==56&&!Deck.options)CheckResult=-55;
  if(N==56||N==57)Send(EKeys::Escape,N==56);
  if(N==58&&(!Menu||!PausedRun||Deck.options))CheckResult=-8;
  if(N==60||N==62)Send(EKeys::P,N==60);
  if(N==68&&Menu)CheckResult=-9;
  if(N==69){Run.nextShot=0;Run.load=0;Run.cd=0;}
  if(N==70||N==71)Send(EKeys::V,N==70);
  if(N==77&&Run.lookAt<0)CheckResult=-63;
  if(N==78||N==79)Send(EKeys::Two,N==78);
  if(N==85&&(Run.weapon!=1||Run.lookAt>0))CheckResult=-64;
  if(N==86||N==87)Send(EKeys::Three,N==86);
  if(N==94&&Run.weapon!=2)CheckResult=-65;
  if(N==96){Story={};Run=Dive::Game{};Menu=true;PausedRun=false;Buffered={};Present();}
  if(N>=96){AdvanceCheck();return;}
 }
 if(!PC)return;
 if(CheckFrame<0&&CursorActive!=Menu){
  CursorActive=Menu;PC->bShowMouseCursor=Menu;
  if(Menu){
   PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
   LastPointerX=-1;
  }else PC->SetInputMode(FInputModeGameOnly());
 }
 if(Menu)Deck.time+=FMath::Min(Dt,.05f);
 if(WaitForRelease&&!PC->IsInputKeyDown(EKeys::LeftMouseButton))WaitForRelease=false;
 auto Down=[&](FKey Key){return PC->IsInputKeyDown(Key);};
 auto Press=[&](FKey Key){return PC->WasInputKeyJustPressed(Key);};
 using Film=Dive::Chronicle;
 if(!Menu&&Story.id==Film::Report){
  if(Press(EKeys::Q)){FPlatformMisc::RequestExit(false);return;}
  if(Press(EKeys::Enter)||Press(EKeys::Escape)){
   StopScore();Story={};Menu=true;PausedRun=false;Present();
  }
  return;
 }
 if(!Menu&&Story.filming()){
  if(Press(EKeys::P)||Press(EKeys::Escape)){
   Menu=true;PausedRun=true;
   if(auto* Voice=StoryVoice.Get())Voice->SetPaused(true);
   return;
  }
  Story.advance(FMath::Min(.1f,Dt),Press(EKeys::SpaceBar));
  if(!Story.filming()){
   StopScore();Buffered={};Remainder=0;
   if(Story.id==Film::Report){if(Logs==7)Cue(20);}
   else if(Run.rising()){Run.finishEntry();Cue(15);}
  }
  Present();return;
 }
 if(FieldGuide){
  if(Press(EKeys::H)||Press(EKeys::Escape)||Press(EKeys::Enter)){FieldGuide=false;Buffered={};WaitForRelease=true;}
  return;
 }
 if(!Menu&&!Reading&&Run.alive()&&Press(EKeys::H)){FieldGuide=true;Buffered={};return;}
 if(Reading){
  if(Press(EKeys::E)||Press(EKeys::Escape)||Press(EKeys::Enter)){Reading=false;Buffered={};}
  return;
 }
 if(!Menu&&Run.alive()&&Press(EKeys::E)){Reading=true;Logs|=1<<Run.stage;Buffered={};return;}
 if(Menu&&Deck.options){
  Navigate(PC);
  if(!PausedRun){MenuTime+=FMath::Min(Dt,.05f);Present();}
  return;
 }
 if(Press(EKeys::F))ShowRate=!ShowRate;
 if(Press(EKeys::LeftBracket))Sensitivity=FMath::Max(.2f,Sensitivity-.1f);
 if(Press(EKeys::RightBracket))Sensitivity=FMath::Min(4.f,Sensitivity+.1f);
 if(Press(EKeys::F)||Press(EKeys::LeftBracket)||Press(EKeys::RightBracket))SaveControls();
 if((Press(EKeys::P)||Press(EKeys::Escape))&&(Run.alive()||!Menu||PausedRun)){
  if(!Menu){
   if(auto* Voice=StoryVoice.Get())Voice->SetPaused(true);
   Menu=true;PausedRun=true;Buffered={};return;
  }
  if(PausedRun){
   if(auto* Voice=StoryVoice.Get())Voice->SetPaused(false);
   Menu=false;PausedRun=false;Deck.back();return;
  }
 }
 if(Menu){
  if(!PausedRun&&Unlocked&&Press(EKeys::L)){
   StopScore();Story={};Run=Dive::Game{};Logs=Collected;StepDistance=Stride=Zoom=Weight=YawLag=PitchLag=0;
   Story.chapter=Unlocked;Run.sector(Unlocked,0);Run.home();Menu=false;Deck.back();
   StartStory(Unlocked==1?Film::Evacuation:Film::Threshold);Present();return;
  }
  const int32 Action=Navigate(PC);
  if(Action==3){FPlatformMisc::RequestExit(false);return;}
  if(Action==1||Action==0){
   if(!PausedRun||Action==1){
    StopScore();Story={};Run=Dive::Game{};Logs=0;StepDistance=Stride=Zoom=Weight=YawLag=PitchLag=0;Buffered={};
    if(Action==1){Story.practice=true;Story.chapter=2;Run.startBoss();StartStory(Film::Threshold);}
    else StartStory(Film::Signal);
   }
   if(PausedRun)if(auto* Voice=StoryVoice.Get())Voice->SetPaused(false);
   Menu=false;PausedRun=false;Remainder=0;Buffered={};return;
  }else{if(!PausedRun){MenuTime+=FMath::Min(Dt,.05f);Present();}return;}
 }
 if(Story.filming()){Present();return;}
 const bool FocusHeld=Down(EKeys::RightMouseButton)&&!Run.load&&Run.alive()&&!Run.rising();
 Zoom=FMath::Clamp(Zoom+Dt*(FocusHeld?1.f/.165f:-1.f/.13f),0.f,1.f);
 Run.aim=Focus();
 float X=0,Y=0;PC->GetInputMouseDelta(X,Y);
 if(Run.alive()&&!Run.rising()){
  const float LagDt=FMath::Clamp(Dt,.001f,.06f);
  const float Follow=1.f-FMath::Exp(-LagDt*17.f);
  YawLag+=Follow*(FMath::Clamp(-X*Sensitivity*.0026f/LagDt,-2.8f,2.8f)-YawLag);
  PitchLag+=Follow*(FMath::Clamp(-Y*Sensitivity*.0021f/LagDt,-1.95f,1.95f)-PitchLag);
  Run.yaw+=X*.0018f*Sensitivity*(1-(Run.weapon==2?.59f:Run.weapon==1?.23f:.34f)*Focus());
  Run.pitch=Dive::limit(Run.pitch+Y*.0018f*Sensitivity*(1-(Run.weapon==2?.59f:Run.weapon==1?.23f:.34f)*Focus()),-1.54f,1.54f);
 }
 Buffered.side=float(Down(EKeys::D))-float(Down(EKeys::A));
 Buffered.forward=float(Down(EKeys::W))-float(Down(EKeys::S));
 Buffered.jump|=Press(EKeys::SpaceBar);Buffered.dash|=Press(EKeys::LeftShift);
 Buffered.load|=Press(EKeys::R);Buffered.recall|=Press(EKeys::T);
 if(Press(EKeys::One))Buffered.slot=1;
 if(Press(EKeys::Two))Buffered.slot=2;
 if(Press(EKeys::Three))Buffered.slot=3;
 if(Press(EKeys::MouseScrollUp))Buffered.slot=(Run.weapon+2)%3+1;
 if(Press(EKeys::MouseScrollDown))Buffered.slot=(Run.weapon+1)%3+1;
 Buffered.grenade|=Press(EKeys::G);Buffered.ward|=Press(EKeys::C);Buffered.surge|=Press(EKeys::X);
 Buffered.inspect|=Press(EKeys::V);
 Buffered.tap|=!WaitForRelease&&Press(EKeys::LeftMouseButton);
 Buffered.fire|=!WaitForRelease&&(Press(EKeys::LeftMouseButton)||Down(EKeys::LeftMouseButton));
 const Dive::Game Before=Run;
 const bool WasGrounded=Run.ground;
 const bool WasRising=Run.rising();
 const bool WasLocked=Run.warning>0;
 const bool WasRushing=Run.dash>0;
 Remainder+=FMath::Min(.1f,Dt);
 while(Remainder>=1.f/120){
  Run.step(Buffered);Remainder-=1.f/120;
  Buffered.slot=0;Buffered.tap=Buffered.inspect=false;Buffered.grenade=Buffered.ward=Buffered.surge=false;
  Buffered.jump=Buffered.dash=Buffered.load=Buffered.recall=false;Buffered.fire=!WaitForRelease&&Down(EKeys::LeftMouseButton);
 }
 if(!Before.alive()&&Press(EKeys::SpaceBar))Run.skipFinale();
 if(!Story.practice&&GConfig&&(Run.stage>Unlocked||(Logs&~Collected)!=0)){
  Unlocked=FMath::Max(Unlocked,Run.stage);Collected|=Logs;
  GConfig->SetInt(TEXT("Spire.Journey"),TEXT("Chapter"),Unlocked,GGameUserSettingsIni);
  GConfig->SetInt(TEXT("Spire.Journey"),TEXT("Logs"),Collected,GGameUserSettingsIni);
  GConfig->Flush(false,GGameUserSettingsIni);
 }
 const auto Cut=Story.transition(Run);
 if(Cut!=Film::Free){
  Run.sound=0;StartStory(Cut);Present();return;
 }
 const float Speed=FMath::Sqrt(Run.velocity.x*Run.velocity.x+Run.velocity.z*Run.velocity.z);
 Stride+=FMath::Min(.05f,Dt)*Speed*1.47f;
 Weight=FMath::FInterpTo(Weight,Run.ground?FMath::Min(Speed*.11f,1.f):0.f,Dt,12.f);
 if(Run.dash>0&&!WasRushing)Cue(7);
 else if(WasGrounded&&Run.velocity.y>0)Cue(6);
 if(!WasLocked&&Run.warning>0)Cue(8);
 if(WasRising&&!Run.rising()){Run.pitch=.35f;Run.yaw=0;Cue(15);}
 GameSounds(Before);
 Present();
}
