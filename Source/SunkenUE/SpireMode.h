#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/HUD.h"
#include "Chronicle.h"
#include "Requiem.h"
#include "Helm.h"
#include "LegionRig.h"
#include "SpireMode.generated.h"

class UCameraComponent;
class UExponentialHeightFogComponent;
class UAudioComponent;
class USoundAttenuation;
class USoundWaveProcedural;
class UProceduralMeshComponent;
class UMaterialInterface;
class UPointLightComponent;
class UMaterialInstanceDynamic;

UCLASS()
class ASpireMode : public AGameModeBase {
 GENERATED_BODY()
public:
 ASpireMode();
};
UCLASS()
class ASpireHUD : public AHUD {
 GENERATED_BODY()
public:
 virtual void DrawHUD() override;
};
UCLASS()
class ASpirePawn : public APawn {
 GENERATED_BODY()
public:
 ASpirePawn();
 virtual void BeginPlay() override;
 virtual void Tick(float Seconds) override;
 Dive::Game Run;
 Dive::Chronicle Story;
 bool Menu=true,PausedRun=false;
 float Sensitivity=1.5f,Rate=60.f;
 float Focus()const{return Dive::Game::ease01(Zoom);}
 bool ShowRate=false,Reading=false,FieldGuide=false,Showcase=false,ArmoryTour=false,LegionTour=false;
 int32 Logs=0,Unlocked=0,Collected=0;
 bool GalleryFrame=false;
 Dive::Helm Deck;
private:
 static constexpr int32 GunBase=Dive::requiemEnd,ArmsBase=GunBase+28,NumbersBase=ArmsBase+8,LegionBase=NumbersBase+20,PartCount=LegionBase+Dive::legionStride*6;
 int32 LastThroneShot=-1;
 UPROPERTY() TObjectPtr<UCameraComponent> View;
 UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Parts;
 UPROPERTY() TObjectPtr<UMaterialInterface> Paint;
 UPROPERTY() TObjectPtr<UMaterialInterface> Stone;
 UPROPERTY() TObjectPtr<UMaterialInterface> Abbey;
 UPROPERTY() TObjectPtr<UMaterialInterface> Veil;
 void SubmitScenery(Dive::Piece P,bool* Seen,const Dive::Game& Actor);
 UPROPERTY() TObjectPtr<UMaterialInterface> Regalia;
 UPROPERTY() TObjectPtr<UMaterialInterface> Umbra;
 UPROPERTY() TObjectPtr<UMaterialInterface> Boss;
 TArray<TArray<uint8>> AmbientVisibility;
 TArray<TArray<uint8>> BossUVs;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Sea;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> SounderSkin;
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Apparition;
 UPROPERTY() TObjectPtr<UMaterialInterface> Falls;
 UPROPERTY() TObjectPtr<UExponentialHeightFogComponent> Mist;
 float LastDark=-1,LastSun=-1;
 Dive::Piece Water(const Dive::Game* Crossing,float Dawn=0.f);
 UPROPERTY() TObjectPtr<UMaterialInterface> Horizon;
 UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Pulses;
 TArray<bool> FlashFlags;
 float MenuTime=0;
 TArray<int32> Colors;
 TArray<TArray<uint8>> Streams;
 float YawLag=0,PitchLag=0;
 float Remainder=0,Zoom=0,Stride=0,Weight=0;
 Dive::Input Buffered;
 int32 TestInput=0;
 int32 CheckFrame=-1,CheckResult=0,SkipTiming=0,NextShot=-1;
 double LastTime=0;
 TArray<Dive::Game> Reel;
 TArray<float> Intervals;
 bool CursorActive=false,WaitForRelease=false;
 float LastPointerX=-1,LastPointerY=-1;
 Dive::Preferences LivePrefs()const;
 void ApplyPrefs(const Dive::Preferences& Choice);
 void SaveControls()const;
 int32 Navigate(APlayerController* PC);
 void StartCheck();
 void AdvanceCheck();
 void Present();
 void PresentStory();
 void DressThrone(const Dive::Game& G,bool* Visible);
 void StartStory(Dive::Chronicle::Scene Chapter);
 void StopScore();
 UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Daybreak;
 TWeakObjectPtr<UAudioComponent> StoryVoice;
 void Place(Dive::Piece Piece);
 UPROPERTY() TObjectPtr<USoundWaveProcedural> Music;
 TWeakObjectPtr<UAudioComponent> Bed;
 TMap<TWeakObjectPtr<UAudioComponent>,float> Stops;
 TArray<TArray<uint8>> Samples;
 int32 Track=-1;
 float AudioClock=0;
 UPROPERTY() TObjectPtr<UMaterialInterface> Motes;
 UPROPERTY() TObjectPtr<UProceduralMeshComponent> Dust;
 UPROPERTY() TObjectPtr<UProceduralMeshComponent> Silk;
 UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps;
 TArray<FVector> DustPoints,ClothPoints,ClothNormals;
 TArray<FLinearColor> DustColors;
 void PrepareAtmosphere();
 void DrawAtmosphere(const Dive::Game& G,const FVector& Cam,const FRotator& Rot);
 void DressAtlas(const Dive::Game& G);
 void PrepareAudio();
 void MixAudio(float Dt);
 void Cue(int32 Index,float Gain=1.f,const Dive::V* Source=nullptr,float Pitch=1.f);
 void GameSounds(const Dive::Game& Before);
 UPROPERTY() TObjectPtr<USoundAttenuation> Spatial;
 UPROPERTY() TObjectPtr<USoundWaveProcedural> Rhythm;
 UPROPERTY() TObjectPtr<USoundWaveProcedural> Motor;
 TWeakObjectPtr<UAudioComponent> Drums,EngineBed;
 float StepDistance=0,Intensity=0,RestoreAt=0;
 int32 Foot=0;
};
