// One indexed batch for motes, flares and impact particles, one for the skinned stoles.
#include "Components/PointLightComponent.h"
void ASpirePawn::PrepareAtmosphere(){
 Motes=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Art/M_Motes.M_Motes"));
 auto Mesh=[this](UMaterialInterface* Mat){
  auto* C=NewObject<UProceduralMeshComponent>(this);
  C->SetupAttachment(RootComponent);
  C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
  C->SetCastShadow(false);
  C->RegisterComponent();
  C->SetWorldTransform(FTransform::Identity);
  C->SetMaterial(0,Mat);
  return C;
 };
 Dust=Mesh(Motes);Silk=Mesh(Paint);
 for(int i=0;i<4;++i){
  auto* L=NewObject<UPointLightComponent>(this);
  L->SetupAttachment(RootComponent);
  L->SetMobility(EComponentMobility::Movable);
  L->SetCastShadows(false);L->SetUseInverseSquaredFalloff(false);
  L->SetLightFalloffExponent(2.4f);
  L->SetSourceRadius(38.f);
  L->SetIntensity(0.f);L->RegisterComponent();
  Lamps.Add(L);
 }
}
void ASpirePawn::DrawAtmosphere(const Dive::Game& G,const FVector& Cam,const FRotator& Rot){
 using Dive::V;
 const float T=G.clock;
 const bool Throne=G.stage==2;
 const FRotationMatrix Basis(Rot);
 const FVector Right=Basis.GetUnitAxis(EAxis::Y);
 const FVector Up=Basis.GetUnitAxis(EAxis::Z);
 const FVector Forward=Basis.GetUnitAxis(EAxis::X);
 const FLinearColor Amber(1.f,.49f,.118f),Aqua(.145f,.81f,1.f),Ruby(1.f,.091f,.028f);
 const FLinearColor StageHue=G.phase==1?Amber:G.phase==2?FLinearColor(.51f,.34f,1.f):Aqua;
 const float Shift=Throne?Dive::limit(G.stagger-T,0,1):0;
 const FLinearColor Core=G.bare()?(G.phase==3?Aqua:Amber):Ruby;
 auto Lamp=[this](int Index,V Location,FLinearColor Color,float Strength,float Radius){
  auto* L=Lamps[Index].Get();
  if(Strength<.014f){if(L->IsVisible())L->SetVisibility(false);return;}
  L->SetWorldLocation(MapPoint(Location));
  L->SetLightColor(Color,false);
  L->SetIntensity(Strength);
  L->SetAttenuationRadius(Radius*100.f);
  if(!L->IsVisible())L->SetVisibility(true);
 };
 if(!Throne&&Story.id!=Dive::Chronicle::Free){
  const auto Frame=Story.frame();
  float Flash=Story.id==Dive::Chronicle::Evacuation?Dive::limit(1-FMath::Abs(T-7.16f)*1.3f,0,1):0;
  Lamp(0,Frame.beacon+V{0,1,-1},Story.sunlight()>.1f?Amber:Aqua,3.2f,9);
  Lamp(1,{0,4,-53},Amber,22*Flash,22);
 }else if(Throne){
  const float Pulse=1+.15f*Dive::sin(T*3.8f);
  const float ChargePower=G.charge();
  const float FlashPower=1-Dive::smooth(FMath::Abs(G.ending()-4.1f),.04f,.62f);
  Lamp(0,G.heart()+V{0,1,-9.2f},G.alive()?FMath::Lerp(Core,StageHue,Shift):Amber,
    G.alive()?3.1f*Pulse+Shift*14+ChargePower*9:FlashPower*29,20.f+Shift*27+FlashPower*24);
  float Flare=G.warning?Dive::limit(1.72f-(G.warning-T),0,1):Dive::limit(1-(T-G.lastSlam)*2,0,1);
  if(Flare>0)Lamp(1,G.mark+V{0,1.65f,0},Ruby,9.f*Flare,7.9f);
  else Lamp(1,{0,7,68},StageHue,G.phase?1.85f+Shift*7.f:0.f,43.f);
 }else if(G.stage==0){
  const FLinearColor Tint=G.room==0?Aqua:G.room==1?Amber:FLinearColor(1,.19f,.077f);
  const float Tide=Dive::sin(T*.61f);
  const FLinearColor Key=G.room==1?FLinearColor(.26f,.96f,.76f):Aqua;
  Lamp(0,{-6.6f,4.74f,G.center()-1.6f+1.48f*Tide},Key,5.76f+.42f*Dive::sin(T*1.1f),13.65f);
  Lamp(1,{6.3f,6.44f+.49f*Tide,G.center()+4.4f},G.room==0?Amber:Tint,6.51f+.47f*Dive::sin(T*1.36f),14.55f);
 }else{
  float Z=G.baseZ()+(G.sailing()?9.f:21.f);
  float Side=4.1f;
  const float Drift=G.sailing()?G.shipDistance():0.f;
  const float Arc=Dive::sin(.19f*Drift);
  const float Pool=1.f-.46f*Dive::Voyage{Drift}.darkness();
  Lamp(0,{-Side,3.2f,Z+2.1f*Arc},Aqua,Pool*(3.8f+.68f*Arc+.33f*Dive::sin(T*1.72f)),12.f);
  Lamp(1,{Side,3.8f,Z-2.1f*Arc},Amber,Pool*(4.5f-.76f*Arc+.38f*Dive::sin(T*1.27f)),11.f);
 }
 const float Muzzle=Menu||Story.filming()?0.f:Dive::limit((G.flash-T-.04f)*16.7f,0,1);
 Lamp(3,G.eye()+G.front()*1.19f,Amber,Muzzle*Muzzle*1.64f,2.65f);
 const float Hit=Dive::limit((G.burst-T)*4.55f,0,1);
 Lamp(2,G.impact-G.front()*.56f,G.blast==2?Amber:Aqua,Hit*Hit*(G.blast==2?2.85f:1.47f),G.blast==2?4.5f:2.65f);

 constexpr int Slots=256;
 const bool First=DustPoints.IsEmpty();
 if(First){
  DustPoints.SetNumUninitialized(Slots*4);DustColors.SetNumUninitialized(Slots*4);
 }
 int Used=0;
 auto Glow=[&](V Center,float W,float H,FLinearColor Col,float Power,float Angle=0.f){
  if(Used>=Slots||Power<.004f)return;
  FVector P=MapPoint(Center);
  const FVector Delta=P-Cam;
  const double D=FVector::DotProduct(Delta,Forward);
  if(D<105.||D*D<Delta.SizeSquared()*.102)return;
  Power*=FMath::Clamp(float((D-105.)/185.),0.f,1.f);
  const float C=Dive::cos(Angle),S=Dive::sin(Angle);
  const FVector X=(Right*C+Up*S)*(100*W),Y=(Up*C-Right*S)*(100*H);
  const int I=4*Used++;
  DustPoints[I]=P-X-Y;DustPoints[I+1]=P+X-Y;DustPoints[I+2]=P+X+Y;DustPoints[I+3]=P-X+Y;
  Col.A=FMath::Min(Power,1.f);
  for(int J=0;J<4;J++)DustColors[I+J]=Col;
 };
 if(Throne&&!G.alive()){
  const float Time=G.ending();
  const float Blaze=1-Dive::smooth(FMath::Abs(Time-4.14f),.06f,.64f);
  const V Lens=G.heart()+V{0,0,-9};
  Glow(Lens,31,26,Amber,Blaze*.86f);
  Glow(Lens,69,1.6f,Aqua,Blaze*.76f);
  for(int J=0;J<45;J++){
   const float A=J*2.4f;
   const float Travel=Time-3.94f-J*.006f;
   if(Travel>0&&Travel<4.2f){
    float R=(6+J%12)*Travel;
    Glow(Lens+V{R*Dive::sin(A),R*Dive::cos(A)+13*Travel-6*Travel*Travel,-Travel*3},
      .27f,1.73f,J%2?Aqua:Amber,1-Dive::smooth(Travel,1.1f,4.2f),-A);
   }
   const float Spray=Time-7.57f-(J%9)*.138f;
   if(Spray>0&&Spray<2.7f)Glow({(6+Spray*13)*Dive::cos(A),-8+(14+J%7)*Spray-9*Spray*Spray,106+16*Dive::sin(A)},
     .48f,2.93f,Aqua,.47f*(1-Dive::smooth(Spray,1.41f,2.67f)),.2f*Dive::cos(A));
  }
 }
 // Tie the lantern halos to the same pier spacing and rebase as the hull.
 if(Story.id==Dive::Chronicle::Free)for(int Sign:{-1,1}){
  const float Side=float(Sign);

  if(G.stage==0){
   const V Lantern={Side*7.59f,9.5f,G.center()+8.11f};
   if(G.room==0){
    Glow(Lantern,1.94f,1.94f,Aqua,.107f);
    Glow(Lantern,1.64f,.063f,Aqua,.217f);
   }
   const FLinearColor Window=G.room==0?Aqua:G.room==1?Amber:Ruby;
   Glow({Side*11.78f,6.18f,G.center()+3},2.69f,5.78f,Window,.137f);
   Glow({Side*11.78f,6.18f,G.center()-3},2.69f,5.78f,Window,.113f);
   Glow({Side*2.15f,16.4f,G.center()},3.57f,4.1f,Window,.073f);
  }else if(G.stage==1){
   const Dive::Voyage Path{G.shipDistance()};
   const float Base=G.shipOrigin()-Path.m;
   for(int j=0;j<5;j++){
    const V Beacon={Side*(14.38f+2.f*Dive::sin(float(j))),2.17f,Base+13.42f+15*j};
    Glow(Beacon,1.18f,2.46f,Amber,.14f*Dive::Game::ease01((90-Path.m)/18));
   }
   for(float Y:{91.f,173.f}){
    const float Near=Dive::Game::ease01((82-FMath::Abs(Path.m-Y))*.026f);
    Glow({Side*12.05f,-1.59f,Base+Y},7.04f,2.67f,Aqua,.34f*Near);
    for(int j=0;j<10&&Near>0;j++){
     const float U=FMath::Fmod(T*.637f+j*.493f,1.f);
     Glow({Side*(12.31f-U*1.5f),-1.68f+2.28f*U,Base+Y+3.6f*Dive::sin(j*16.1f)},.37f+.69f*U,.47f+.91f*U,Aqua,(1-U)*.27f*Near);
    }
   }
   if(Path.ghost()>0){
    const V EyeLight={Side*5.49f,24.85f+2*Path.ease(330,360),Base+447.1f};
    Glow(EyeLight,7.6f,3.5f,Amber,.68f*Path.ghost(),Side*.19f);
    Glow(EyeLight,11.f,.29f,Amber,.54f*Path.ghost(),Side*.19f);
   }
   if(Path.swim()>0){
    const V Body=Path.whale()+V{0,0,Base};
    for(int k=0;k<10;k++){
     const float F=FMath::Fmod(.55f*T+.457f*k,1.f);
     Glow({Body.x-24.f+k*4.6f,-2.01f+F*1.85f,Body.z+Side*(7.f+F*2.7f)},1.74f,1.24f,Aqua,.16f*(1-F)*Path.swim());
    }
   }
  }else for(int j=0;j<4;j++){
   const V Lantern={Side*26.55f,9.6f+j*3.6f,52.f+j*8.f};
   Glow(Lantern,2.9f,4.1f,Amber,.165f);
   Glow(Lantern+V{0,-4,0},1.21f,7.7f,Amber,.062f);
  }
 }
 // Periodic world-space cells. Wrapping happens in the faded edge, outside the near field.
 V Eye={float(Cam.Y*.01),float(Cam.Z*.01),float(Cam.X*.01)};
 auto Wrap=[](float X,float N){return X-N*std::floor(X/N+.5f);};
 for(int i=0;i<178;++i){
  float S=i*2.39996f;
  float Flow=G.sailing()?-G.shipDistance():0;
  V D={Wrap(26.2f*Dive::sin(S*5.4f)+.37f*T-Eye.x,44.f),
       Wrap(26.f*Dive::cos(S*2.12f)+T*(.32f+.17f*Dive::sin(S))-Eye.y,25.f),
       Wrap(i*17.31f+Flow+.7f*Dive::sin(S+T*.6f)-Eye.z,45.f)};
  float R=.032f+.041f*(1+Dive::sin(7.3f*S));
  const float Fade=Dive::limit((22-D.len())*.25f,0,1)*Dive::limit((12.5f-std::abs(D.y))*.36f,0,1);
  Glow(Eye+D,R,R*(G.sailing()?2.7f:1.42f),i%4?(Throne?StageHue:Aqua):Amber,Fade*(.36f+.24f*Dive::sin(T*1.9f+S)));
 }
 if(!Throne&&Story.id!=Dive::Chronicle::Free){
  const auto Frame=Story.frame();
  const V Lens=Frame.beacon+(Eye-Frame.beacon).unit()*.54f;
  const float Pulse=.19f+.11f*Dive::sin(T*4);
  Glow(Lens,1.2f,1.2f,Story.sunlight()>.1f?Amber:Aqua,Pulse);
  Glow(Lens,2.3f,.047f,Amber,Pulse+.11f);
  if(Story.id==Dive::Chronicle::Evacuation&&T>7.08f){
   float F=T-7.08f;
   for(int j=0;j<41;j++){
    float A=j*2.4f;
    Glow({9*F*Dive::cos(A),2+F*(12+6*Dive::sin(A*4))-5*F*F,-53+9*F*Dive::sin(A)},.16f,.66f,Amber,.86f-.28f*F,A);
   }
  }
 }
 for(int i=0;i<6;i++){
  const auto& E=G.guards[i];if(!E.awake||!E.life)continue;
  if(E.body.active){
   const auto PatrolFace=Dive::Game::facing(E.body.bearing);
   Glow(E.p+PatrolFace*.31f,.29f,.27f,Ruby,E.body.armed?.39f:.087f);
   continue;
  }
  V Toward=(Eye-E.p).unit();float Size=G.elite(i)?2.35f:1;
  const float Charge=Dive::limit(1-(E.next-T)/1.25f,0,1);
  V Lens=E.p+Toward*(G.storm()?.85f:.735f*Size);
  Glow(Lens,Size*.62f,Size*.62f,Ruby,.048f+.18f*Charge);
  Glow(Lens,(.58f+.95f*Charge)*Size,.045f*Size,Amber,.14f+Charge*.31f);
 }
 for(const auto& E:G.guards)if(!E.life&&E.fall>T){
  const float U=1-Dive::limit((E.fall-T)/.65f,0,1);
  for(int j=0;j<16;j++){
   const float Angle=j*2.4f,Speed=1.5f+.35f*(j%7);
   const V Pos=E.p+V{Dive::cos(Angle)*Speed*U,3*U-4.7f*U*U+Dive::sin(Angle)*Speed*U,2*U*Dive::sin(j*3.2f)};
   Glow(Pos,.046f,.21f*(1-U)+.08f,j%3?Amber:Aqua,(1-U)*.84f,Angle+U*3);
  }
 }
 for(const auto& B:G.bolts)if(B.until>T)Glow(B.p+(Eye-B.p).unit()*.23f,.58f,.58f,Ruby,.46f);
 if(Hit>0){
  const float U=1-Hit,Scale=G.blast==2?1.8f:.79f;
  const V Start=G.impact-G.front()*.24f;
  Glow(Start,.91f*Scale,.91f*Scale,G.blast==2?Amber:Aqua,Hit*(G.blast==2?.35f:.17f));
  for(int i=0;i<15;i++){
   float A=2.4f*i,B=1.6f*i;
   const V Drift={Dive::cos(A),Dive::sin(A)+.41f,Dive::cos(B)};
   const V P=Start+Drift*(Scale*U*(1.2f+.71f*Dive::sin(B)))+V{0,-U*U*.74f,0};
   Glow(P,.108f*Scale,.028f*Scale,i%3?Amber:Aqua,Hit*.81f,A);
  }
 }
 if(Throne&&G.alive()){
  if(Shift>0)for(int j=0;j<36;j++){
   const float A=6.283185f*j/36.f,R=7+22*(1-Shift);
   Glow({R*Dive::sin(A),.3f+2*Shift,66+R*Dive::cos(A)},.39f,2.8f*Shift,StageHue,Shift*.83f);
  }
  if(G.prologue>=0){
   const float IntroTime=G.prologue;
   const float Eyes=G.beat(6.02f,6.64f)*(1-G.beat(10.2f,13.4f));
   for(int I=0;I<2;I++){
    const float S=I?1.f:-1.f;
    FVector EyePoint=Parts[58]->GetComponentTransform().TransformPosition(FVector(-97,27*S,16));
    V Location={float(EyePoint.Y*.01),float(EyePoint.Z*.01),float(EyePoint.X*.01)};
    Glow(Location,2.2f,.36f,Amber,.69f*Eyes,S*.28f);
    Glow(Location,1.54f,1.18f,Amber,.28f*Eyes);
    for(int J=0;J<28;J++){
     const float U=(IntroTime-9.07f-I*.41f-J*.006f)/1.65f;
     if(U<=0||U>1)continue;
     float A=J*2.4f;
     V Point={20*S+(4+U*9)*Dive::cos(A),.6f+U*(32+J%5)-37*U*U,91+(4+U*9)*Dive::sin(A)};
     Glow(Point,.14f,.49f,J%2?Amber:Aqua,1-U,A+U);
    }
   }
  }
  if(G.charge()>0){
   for(int J=0;J<22;J++){
    float A=J*2.4f+T*1.3f;
    float R=9+15*(1-G.charge());
    Glow(G.heart()+V{R*Dive::cos(A),R*Dive::sin(A),-5},.24f,2.3f,Amber,.57f,A);
   }
  }
  const V Center=G.heart();
  const V Lens=Center+(Eye-Center).unit()*8.4f;
  // Thin light behind the silhouette, strongest as the crown breaks the horizon.
  const float Crest=Dive::sin(G.rise()*3.14159265f);
  for(int Side:{-1,1}){
   const float S=float(Side);
   const V Back=Center+V{19*S,18,13};
   Glow(Back,29,37,Side<0?Aqua:Amber,.119f+.19f*Crest+.088f*Shift);
   Glow(Back+V{6*S,6,1},4.6f,38.f,Side<0?Aqua:Amber,.062f+.083f*Crest,-S*.29f);
  }
  Glow(Lens,10,10,Core,G.bare()?.038f:.019f);
  Glow(Lens,14,.33f,Core,G.bare()?.18f:.062f);
  float Burst=Dive::limit(G.stagger-T,0,1);
  for(int i=0;i<28;i++){
   float S=i*2.39996f;
   float U=T*(.37f+.16f*Dive::sin(S))+S;
   float R=10+1.4f*Dive::sin(3*U)+Burst*8;
   V P=Center+V{R*Dive::cos(U),R*Dive::sin(U),-2+3*Dive::cos(S)};
   Glow(P,.19f,.63f,i%3?Amber:Core,.58f+.3f*Dive::sin(S+T),U);
  }
  if(G.wave>0)for(int i=1;i<26;i++){
   float A=3.14159f*i/26;
   Glow({G.wave*Dive::cos(A),.25f,87-G.wave*Dive::sin(A)},1.56f,.69f,Ruby,.33f);
  }
 }
 for(int i=Used*4;i<Slots*4;i++){DustPoints[i]=Cam;DustColors[i]=FLinearColor::Transparent;}
 if(First){
  TArray<int32> Idx;TArray<FVector2D> UV;
  for(int I=0;I<Slots*4;I+=4){
   Idx.Append({I,I+1,I+2,I,I+2,I+3});
   UV.Append({FVector2D(0,0),FVector2D(1,0),FVector2D(1,1),FVector2D(0,1)});
  }
  Dust->CreateMeshSection_LinearColor(0,DustPoints,Idx,{},UV,DustColors,{},false,false);
 }else Dust->UpdateMeshSection_LinearColor(0,DustPoints,{},{},DustColors,{},false);
 Silk->SetVisibility(Throne);
 if(Throne)DressAtlas(G);
}
void ASpirePawn::DressAtlas(const Dive::Game& G){
 constexpr int Cols=19,Rows=27;
 const bool First=ClothPoints.IsEmpty();
 TArray<FVector2D> UV,Finish;
 TArray<FLinearColor> Color;
 TArray<int32> Index;
 if(First){ClothPoints.SetNumUninitialized(Cols*Rows*2);ClothNormals.SetNumUninitialized(Cols*Rows*2);}
 const float T=G.clock;
 for(int j=0;j<2;j++){
  const float Side=j?1.f:-1.f;
  const FVector P=Parts[60+j]->GetComponentLocation();
  const Dive::V Shoulder={float(P.Y*.01)+5.3f*Side,float(P.Z*.01)+3.2f,float(P.X*.01)+4.3f};
  const float Force=Dive::limit(G.stagger-T,0,1)+.6f*(1-G.rise())+.44f*Dive::sin(T*.74f+Side);
  const Dive::Sash Fabric(Shoulder,Side,T,Force);
  auto At=[=](int U,int V){return (j*Rows+V)*Cols+U;};
  for(int y=0;y<Rows;y++)for(int x=0;x<Cols;x++){
   const int I=At(x,y);
   float A=float(x)/(Cols-1)*2-1,B=float(y)/(Rows-1);
   const float Along=B*(1-.16f*std::abs(A)-.042f*Dive::cos(6.28f*A));
   auto M=Fabric.skin(A,Along);
   M.z+=B*B*.37f*Dive::sin(2.17f*T-6*B+A*3.4f);
   ClothPoints[I]=MapPoint(M);
   if(!First)continue;
   const int Edge=FMath::Abs(x-9);
   bool Embroidery=Edge==8||y==24||y==2||(Edge+FMath::Abs(y-14)==5);
   FLinearColor C=Embroidery?FLinearColor(.86f,.45f,.107f,.17f):FLinearColor(.29f,.013f,.047f,.07f);
   Color.Add(C);UV.Emplace(A,B*4);Finish.Emplace(Embroidery?.68:.03,Embroidery?.35:.8);
   if(x<Cols-1&&y<Rows-1)Index.Append({I,I+1,I+Cols,I+Cols,I+1,I+Cols+1});
  }
  for(int y=0;y<Rows;y++)for(int x=0;x<Cols;x++){
   const auto H=ClothPoints[At(FMath::Min(x+1,Cols-1),y)]-ClothPoints[At(FMath::Max(x-1,0),y)];
   const auto V=ClothPoints[At(x,FMath::Min(y+1,Rows-1))]-ClothPoints[At(x,FMath::Max(y-1,0))];
   ClothNormals[At(x,y)]=FVector::CrossProduct(H,V).GetSafeNormal();
  }
 }
 if(First)Silk->CreateMeshSection_LinearColor(0,ClothPoints,Index,ClothNormals,UV,Finish,{},{},Color,{},false,false);
 else Silk->UpdateMeshSection_LinearColor(0,ClothPoints,ClothNormals,{},{},{},false);
}

