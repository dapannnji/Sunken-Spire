#include "SpireMode.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include <initializer_list>

#include "Briefing.h"
static FString Radio(int Index){return FString(UTF8_TO_TCHAR(Dive::transmission(Index)));}
void ASpireHUD::DrawHUD(){
 Super::DrawHUD();
 auto* A=Cast<ASpirePawn>(GetOwningPawn());
 if(!A||!Canvas||!GEngine||A->Showcase||A->GalleryFrame)return;
 const auto& G=A->Run;
 const float W=float(Canvas->SizeX),H=float(Canvas->SizeY),U=FMath::Min(W/1600.f,H/900.f);
 if(U<=0)return;
 UFont* Face=GEngine->GetLargeFont();
 float RefW=0,RefH=0;
 GetTextSize(TEXT("M"),RefW,RefH,Face,1.f);
 FLinearColor Gold(1.f,.67f,.29f),Cyan(.27f,.94f,1.f),Paper(.94f,.97f,1.f),Ink(.003f,.009f,.024f,.8f);
 auto Label=[&](const FString& S,float X,float Y,float Size,FLinearColor Color,float Anchor=0.f){
  float TW=0,TH=0;
  const float Scale=Size*U/FMath::Max(RefH,1.f);
  if(Anchor!=0)GetTextSize(S,TW,TH,Face,Scale);
  const float L=W*X-TW*Anchor,T=H*Y;
  DrawText(S,FLinearColor(0,0,0,.78f*Color.A),L+U,T+1.7f*U,Face,Scale);
  DrawText(S,Color,L,T,Face,Scale);
 };
 auto Bar=[&](float X,float Y,float Width,float Height,float Ratio,FLinearColor Fill){
  DrawRect(Ink,X*W,Y*H,Width*W,Height*U);
  DrawRect(Fill,X*W,Y*H,Width*W*FMath::Clamp(Ratio,0.f,1.f),Height*U);
 };
 auto Gem=[&](float X,float Y,float R,FLinearColor Color){
  X*=W;Y*=H;R*=U;
  for(float Side:{-1.f,1.f}){
   DrawLine(X,Y-R,X+Side*R*.74f,Y,Color,2*U);
   DrawLine(X,Y+R,X+Side*R*.74f,Y,Color,2*U);
  }
 };
 const int32 Found=(A->Logs&1)+((A->Logs>>1)&1)+((A->Logs>>2)&1);
 using Film=Dive::Chronicle;
 const Film& Scene=A->Story;
 if(!A->Menu&&Scene.filming()){
  FLinearColor Night(.002f,.006f,.016f,.96f);
  DrawRect(Night,0,0,W,.1f*H);DrawRect(Night,0,.852f*H,W,.148f*H);
  const float Fade=FMath::Max(0.f,1.f-FMath::Min(Scene.time,Scene.length()-Scene.time)*2.55f);
  if(Fade>0)DrawRect(FLinearColor(.002f,.006f,.013f,Fade),0,0,W,H);
  Gem(.049f,.051f,13,Gold);
  Label(UTF8_TO_TCHAR(Scene.title()),.072f,.035f,23,Gold);
  Label(TEXT("空格   跳过"),.95f,.036f,21,Paper,1);
  Label(UTF8_TO_TCHAR(Scene.caption(Found==3)),.5f,.901f,28,Paper,.5f);
  if(Scene.id==Film::Threshold&&Scene.time>17.1f){
   float Reveal=Film::ease((Scene.time-17.1f)/1.52f);
   DrawRect(Ink,.275f*W,.804f*H,.45f*W,7*U);
   DrawRect(Gold,.275f*W,.804f*H,.45f*W*Reveal,4*U);
   Label(TEXT("III     /     锁链尚存"),.5f,.756f,20,Gold,.5f);
  }
  if(Scene.id==Film::Evacuation){
   Label(TEXT("撤离艇    /    第 318 人已登船"),.054f,.148f,21,Cyan);
   if(Scene.time>7.08f){
    float Pulse=FMath::Max(0.f,1-(Scene.time-7.08f)*2.4f);
    DrawRect(FLinearColor(1.f,.76f,.4f,.76f*Pulse),0,.10f*H,W,.752f*H);
   }
  }
  if(Scene.id==Film::Signal&&Scene.time>3&&Scene.time<7.2f){
   for(int J=0;J<55;J++){
    float Ht=(2+16*FMath::Abs(FMath::Sin(Scene.time*5+J*.23f)*FMath::Sin(J*1.67f+Scene.time*7)))*U;
    DrawRect(Cyan,.5f*W+(J-27)*6*U,.77f*H-Ht,2*U,Ht*2);
   }
  }
  DrawRect(Gold,0,.852f*H,W*Scene.u(),2*U);
  return;
 }
 #include "SpireDeck.inl"
 if(A->FieldGuide){
  DrawRect(FLinearColor(.001f,.006f,.018f,.91f),0,0,W,H);
  Label(TEXT("作战手册"),.138f,.118f,48,Paper);
  Label(TEXT("H    /    ESC    返回战斗"),.854f,.149f,22,Cyan,1);
  Bar(.14f,.217f,.714f,2,1,Gold);
  Label(TEXT("当前任务"),.14f,.25f,22,Gold);
  Label(UTF8_TO_TCHAR(Dive::mission(G)),.27f,.245f,29,Paper);
  const TCHAR* Tips=G.storm()?TEXT("追踪拖着金色尾迹的坠星。击碎 12 枚后，立刻转火胸口。"):
   G.bare()?TEXT("把准星放在胸口，按 X 引爆满格能量。预警出现时准备闪避。"):
   G.stage==2?TEXT("先解除封印。上方出现蓝色提示时按左 Shift，精准闪避可补弹并为天弧充能。"):
   G.sailing()?TEXT("横向移动通过光幕缺口，击碎航道锁。靠岸后等舷梯放下。"):
   G.stage==1?(G.room==2?TEXT("预判桥墩的移动，跳跃后冲刺。按 T 可返回最近的平台。"):TEXT("在青色环中各停留 8 秒，离开不会清零。沿光桥从船尾中央登船。")):
   G.gate?TEXT("穿过金色菱形标记所在的大门。"):G.room==0?TEXT("击退三波守卫后，在 12 秒内分别射中两枚蓝色水晶。"):
   G.room==1?TEXT("按顺序穿过青色印记，清理追兵。"):TEXT("沿红线先击破两架供能护卫，解除守门者装甲。");
  Label(Tips,.14f,.319f,24,Cyan);
  const TCHAR* Titles[]={TEXT("1     子午星环"),TEXT("2     舷炮"),TEXT("3     长针"),TEXT("G     潮雷"),TEXT("C     回潮"),TEXT("X     天弧")};
  const TCHAR* Lines[]={TEXT("40 发   /   自动射击，压制持续涌入的敌人"),TEXT("8 发   /   命中敌人后溅射，适合密集编队"),TEXT("12 发   /   高倍率瞄准，穿透守卫正面减伤"),
    TEXT("9 秒   /   磁吸雷延时引爆，命中弱点缩短冷却"),TEXT("14 秒   /   恢复 35 点护盾，清除飞弹并短暂无敌"),TEXT("命中蓄能，满格后轰击前方敌群或裸露星核")};
  for(int I=0;I<6;I++){
   const float L=I>=3?.516f:.14f,Y0=.426f+(I%3)*.123f;
   Label(Titles[I],L,Y0,26,I==G.weapon?Gold:Cyan);
   Label(Lines[I],L,Y0+.047f,20,Paper);
  }
  Bar(.14f,.826f,.714f,1,1,Gold);
  Label(TEXT("滚轮   切枪     V   检视     R   充能     空格   跳跃     Shift   冲刺     T   返回平台     E   档案     Esc   暂停"),.14f,.854f,21,Paper);
  return;
 }
 if(A->Reading){
  static const TCHAR* Dates[]={TEXT("第 014 天    /    工程日志"),TEXT("第 108 天    /    副官记录"),TEXT("第 402 天    /    未发送")};
  static const TCHAR* Pages[][3]={
   {TEXT("我把外围水晶的方向调转了。"),TEXT("副官问我，到底想把什么关在里面。"),TEXT("我没回答。")},
   {TEXT("引爆信号来自桥的另一端。"),TEXT("我看见他亲手按下开关，站在断口朝我们挥手。"),TEXT("全舰三百一十九人，归航三百一十八人。")},
   {TEXT("他们每天都在点名。我的名字已经听不清了。"),TEXT("我把自己的声音留在信标里了。"),TEXT("请斩断锁链。把我的信标带回家。")}
  };
  DrawRect(FLinearColor(.002f,.005f,.014f,.85f),0,0,W,H);
  Label(FString::Printf(TEXT("星环档案      /      已读取  %d  ·  3"),Found),.206f,.195f,21,Cyan);
  Label(Dates[G.stage],.204f,.269f,44,Gold);
  Bar(.205f,.36f,.59f,2,1,Gold);
  for(int I=0;I<3;++I)Label(Pages[G.stage][I],.206f,.428f+I*.075f,28,Paper);
  Label(TEXT("E    收起记录并继续"),.206f,.747f,22,Cyan);
  return;
 }
 if(G.rising()){
  DrawRect(Ink,0,0,W,H*.085f);DrawRect(Ink,0,H*.86f,W,H*.14f);
  Label(TEXT("第七深度    /    深渊王座"),.05f,.028f,21,Gold);
  Label(TEXT("空格    跳过"),.95f,.028f,19,Paper,1);
  if(G.age()>2.9f)Label(TEXT("阿  特  拉  斯      /      初  代  守  望  者"),.5f,.884f,31,Gold,.5f);
  Label(Radio(4),.5f,.945f,20,Paper,.5f);
  return;
 }
 if(!G.alive()){
  DrawRect(Ink,0,0,W,.12f*H);DrawRect(Ink,0,.85f*H,W,H*.15f);
  Label(TEXT("空格   跳过"),.951f,.041f,21,Paper,1);
  if(G.ending()<4.28f)Label(Radio(8),.5f,.884f,30,Gold,.5f);
  if(G.ending()>8.3f)Label(Found==3?TEXT("三份档案已拼合      /      舰长的信标仍在闪烁"):TEXT("深渊信号中止      /      发现归航信标"),.5f,.045f,22,Cyan,.5f);
  return;
 }
 // Damage is accumulated per target, then drifts away from the aim point.
 for(const auto& N:G.numbers){
  const float Age=G.clock-N.last;
  if(N.total<=0||Age<0||Age>.68f)continue;
  const FVector Point=Project(FVector(N.point.z,N.point.x,N.point.y)*100.);
  if(Point.Z<=0||Point.X<0||Point.X>W)continue;
  const float Fade=1-Dive::Game::ease01((Age-.34f)/.34f);
  const float Punch=1-Dive::Game::ease01(Age/.16f);
  const float Side=Point.X>.72f*W?-1.f:1.f;
  const float NX=float(Point.X)/W+Side*(N.core?.091f:.052f);
  const float NY=float(Point.Y)/H-(N.weak?.118f:.068f)-.061f*Age;
  if(NY<.135f||NY>.76f)continue;
  FLinearColor Tint=N.core||N.weak?Gold:N.finished?Cyan:Paper;Tint.A=Fade;
  const FString Text=N.core?FString::Printf(TEXT("星核  %d"),N.total):N.weak?FString::Printf(TEXT("弱点  %d"),N.total):FString::FromInt(N.total);
  const float FontSize=(N.core||N.weak?27.f:24.f)+4*Punch;
  const float Scale=FontSize*U/FMath::Max(RefH,1.f);
  float TW=0,TH=0;
  GetTextSize(Text,TW,TH,Face,Scale);
  const float L=NX*W-TW*.5f,Top=NY*H;
  if(N.core||N.weak){
   DrawRect(FLinearColor(.003f,.011f,.024f,.83f*Fade),L-10*U,Top-4*U,TW+20*U,TH+8*U);
   DrawRect(Tint,L-10*U,Top-4*U,2*U,TH+8*U);
  }else{
   const FLinearColor Shade(.001f,.006f,.013f,Fade*.83f);
   for(float D:{-1.f,1.f}){
    DrawText(Text,Shade,L+D*U*1.6f,Top,Face,Scale);
    DrawText(Text,Shade,L,Top+D*U*1.6f,Face,Scale);
   }
  }
  DrawText(Text,Tint,L,Top,Face,Scale);
 }
 const float CrackAge=G.clock-G.broken,RepairAge=G.clock-G.repair;
 if(CrackAge<.58f){
  const float Life=1-CrackAge/.58f;
  for(float S:{-1.f,1.f})for(int32 I=0;I<7;I++){
   const float Edge=(S<0?0.f:W)-S*W*CrackAge*.105f;
   const float Y0=H*(.14f+.12f*I);
   const FLinearColor C(1,.21f,.06f,Life*.79f);
   DrawLine(Edge,Y0,Edge-S*41*U,Y0+28*U,C,2*U);
   DrawLine(Edge-S*41*U,Y0+28*U,Edge-S*32*U,Y0+54*U,C,2*U);
  }
  Label(TEXT("护盾破裂"),.5f,.661f,24,FLinearColor(1,.4f,.21f,Life),.5f);
 }
 if(RepairAge>=0&&RepairAge<.84f){
  const float Glow=1-RepairAge/.84f;
  for(float S:{-1.f,1.f})DrawRect(FLinearColor(.19f,.82f,1,Glow*.4f),S<0?0:W-4*U,0,4*U,H);
 }
 if(G.injury>G.clock){
  for(int32 I=0;I<12;I++){
   float Alpha=(G.injury-G.clock)*(.8f-.065f*I);
   FLinearColor Red(1,.03f,.005f,Alpha);
   DrawRect(Red,I*6*U,0,6*U,H);DrawRect(Red,W-(I+1)*6*U,0,6*U,H);
  }
 }
 FString Area=G.stage==0?FString::Printf(TEXT("01    /    气闸    %d / 3"),G.room+1):
  G.stage==1?FString::Printf(TEXT("02    /    断桥    %d / 3"),G.room+1):FString(TEXT("03    /    沉没中枢"));
 if(G.sailing()){
  const TCHAR* Regions[]={TEXT("沉没港口"),TEXT("水下遗城"),TEXT("深渊裂谷"),TEXT("王座入口")};
  Area=FString(TEXT("02    /    "))+Regions[Dive::Voyage{G.shipDistance()}.region()];
 }
 if(G.stage==0&&G.room==2)Area=TEXT("01    /    破城者");
 if(G.stage==2)Area=TEXT("03    /    深渊王座");
 FString Obj(UTF8_TO_TCHAR(Dive::mission(G)));
 if(G.needsPad())Obj+=FString::Printf(TEXT("   %d / %d"),G.pad+1,G.padCount());
 else if(G.stage==0&&G.room==0&&G.round<3)Obj+=FString::Printf(TEXT("   第 %d / 3 波"),G.round+1);
 else if(G.relay())Obj+=FString::Printf(TEXT("   %d / 3"),G.order);
 else if(G.chase()&&!G.left())Obj+=FString::Printf(TEXT("   %d / 4"),G.seals);
 else if(G.storm())Obj+=FString::Printf(TEXT("   %d / 12"),G.fragments);
 else if(G.sailing()&&G.round==2&&!G.ready())Obj+=FString::Printf(TEXT("   %d / 3"),G.pad);
 const FLinearColor Slate(.002f,.009f,.023f,.82f),Muted(.63f,.79f,.81f);
 const float Margin=.031f*W,Upper=.044f*H;
 auto TextAt=[&](const FString& Copy,float L,float Top,float Size,FLinearColor Hue,float Anchor=0){
  Label(Copy,L/W,Top/H,Size,Hue,Anchor);
 };
 auto Panel=[&](float L,float Top,float Width,float Height,FLinearColor Edge){
  DrawRect(Slate,L,Top,Width,Height);
  DrawRect(Edge,L,Top,3*U,Height);
  DrawRect(Edge,L,Top,19*U,1.4f*U);
  DrawRect(Edge,L+Width-19*U,Top+Height-1.4f*U,19*U,1.4f*U);
 };
 const float RightEdge=W-Margin;
 Panel(Margin,Upper,360*U,91*U,Gold);
 Gem((Margin+26*U)/W,(Upper+25*U)/H,9,Gold);
 TextAt(Area,Margin+46*U,Upper+10*U,19,Gold);
 TextAt(Obj,Margin+18*U,Upper+41*U,25,Paper);
 const bool Unread=!(A->Logs&(1<<G.stage));
 const float StatX=RightEdge-229*U;
 Panel(StatX,Upper,229*U,Unread?86*U:48*U,Cyan);
 TextAt(FString::Printf(TEXT("%02d:%02d    /    击破  %d"),int(G.clock)/60,int(G.clock)%60,G.kills),RightEdge-14*U,Upper+10*U,20,Paper,1);
 if(Unread)TextAt(TEXT("E    读取档案"),RightEdge-14*U,Upper+46*U,19,Gold,1);
 if(A->ShowRate){
  const float Y0=Upper+(Unread?92:54)*U;
  DrawRect(Slate,RightEdge-112*U,Y0,112*U,36*U);
  TextAt(FString::Printf(TEXT("%.0f FPS"),A->Rate),RightEdge-10*U,Y0+4*U,19,Cyan,1);
 }
 float Remaining=0,Range=0;
 Dive::V Waypoint{};
 const float PassageBearing=G.guide(&Range,&Waypoint);
 const bool Route=G.gate||G.hasGoal()||G.moored()||(G.stage==1&&!G.sailing()&&!G.carrier());
 const bool Target=G.revealing()||(G.sailing()&&G.round==2&&!G.ready()&&!G.curtain)||
  G.storm()||(G.stage==2&&!G.rising()&&!G.bare()&&(G.phase==0||G.phase==2));
 if((Route||Target)&&Range>1.3f&&FMath::Abs(PassageBearing)<1.f&&A->Focus()<.55f){
  const FVector Pin=Project(FVector(Waypoint.z,Waypoint.x,Waypoint.y)*100.);
  const float Y0=Pin.Y-(Route?42:64)*U;
  if(Pin.X>Margin&&Pin.X<RightEdge&&Y0>H*.265f&&Y0<H*.76f&&Pin.Z>0){
   const FLinearColor Tint=Route?Gold:Cyan;
   Gem(Pin.X/W,Y0/H,11,Tint);
   DrawRect(Slate,Pin.X-48*U,Y0-43*U,96*U,27*U);
   TextAt(FString::Printf(TEXT("%.0f m"),Range),Pin.X,Y0-42*U,18,Tint,.5f);
  }
 }
 if(G.revealing()){
  const float TimeLeft=FMath::Max(G.timer[0],G.timer[1])-G.clock;
  const FString Tip=TimeLeft>0?FString::Printf(TEXT("射击另一颗水晶     %.1f s"),TimeLeft):FString(TEXT("左键    /    12 秒内射中两颗水晶"));
  DrawRect(Ink,W*.5f-206*U,H*.09f,412*U,45*U);
  TextAt(Tip,W*.5f,H*.09f+6*U,23,TimeLeft>0?Gold:Cyan,.5f);
  if(TimeLeft>0)DrawRect(Gold,W*.5f-206*U,H*.09f+45*U,412*U*TimeLeft/12.f,3*U);
 }
 if(G.stage==1&&G.room==0){
  const bool Holding=G.onPad();
  const auto Hue=Holding?Gold:Cyan;
  FString Hint;
  if(G.ready())Hint=TEXT("光桥已接通    /    从船尾中央登船");
  else if(!G.needsPad())Hint=TEXT("沿金线直走    /    在两处圆环各停留 8 秒");
  else if(Holding)Hint=FString::Printf(TEXT("留在圈内    %d / %d      还需 %.1f 秒"),G.pad+1,G.padCount(),G.padTime()-G.progress);
  else {
   const TCHAR* Dir=FMath::Abs(PassageBearing)>2.35f?TEXT("转身"):PassageBearing<-.32f?TEXT("<  向左"):PassageBearing>.32f?TEXT("向右 >  "):TEXT("向前");
   Hint=G.progress>0?FString::Printf(TEXT("已暂停    %s  回到圈内    还需 %.1f 秒"),Dir,G.padTime()-G.progress):
      FString::Printf(TEXT("%s    进入青色圆环    停留 8 秒"),Dir);
  }
  DrawRect(Ink,.3f*W,.079f*H,.4f*W,.064f*H);
  Label(Hint,.5f,.09f,26,Hue,.5f);
  if(G.needsPad())Bar(.3f,.143f,.4f,5,G.progress/G.padTime(),Hue);
 }else if(G.sailing()){
  Bar(.042f,.16f,.16f,6,G.shipDistance()/420.f,Cyan);
  Label(FString::Printf(TEXT("%.0f m   /   420 m"),G.shipDistance()),.042f,.18f,21,Paper);
  if(G.curtain>0){
   DrawRect(Ink,W*.33f,H*.17f,W*.34f,H*.06f);
   Label(G.sheltered()?TEXT("安全航道"):G.p.x<G.safeX?TEXT("向右移动    >"):TEXT("<    向左移动"),.5f,.181f,28,G.sheltered()?Cyan:Gold,.5f);
  }
 }
 else if(G.stage==2&&G.bare())Remaining=G.exposed-G.clock;
 else if(!(G.stage==0&&G.gate)){
  int32 Slot=0;
  for(int32 I=0;I<9;I++)if(G.usable(I)){
   bool Lit=G.timer[I]>G.clock;
   Gem(.05f+.024f*Slot++,.177f,12,Lit?Gold:Cyan);
   if(Lit&&(Remaining==0||Remaining>G.timer[I]-G.clock))Remaining=G.timer[I]-G.clock;
  }
 }
 if(Remaining>0)Label(FString::Printf(TEXT("%.1f s"),Remaining),.142f,.161f,24,Gold);
 if(G.stage==2){
  const bool Open=G.bare()&&!G.pulseAt;
  const FLinearColor Tone=G.pulseAt?FLinearColor(1,.32f,.12f):Open?Cyan:Gold;
  const float BossLeft=W*.5f-264*U;
  DrawRect(Slate,BossLeft,Upper,528*U,83*U);
  const TCHAR* PhaseNames[]={TEXT("双臂封印"),TEXT("追猎印记"),TEXT("旋转星阵"),TEXT("星核决战")};
  const TCHAR* State=G.pulseAt?TEXT("过载"):Open?TEXT("星核暴露"):G.storm()?TEXT("坠星"):PhaseNames[G.phase];
  TextAt(TEXT("阿 特 拉 斯"),BossLeft+18*U,Upper+8*U,23,Paper);
  TextAt(FString::Printf(TEXT("%02d    /    %s"),G.phase+1,State),BossLeft+510*U,Upper+10*U,20,Tone,1);
  for(int I=0;I<4;I++){
   const float Offset=BossLeft+(18+124*I)*U;
   const float Portion=FMath::Clamp(float(G.boss)/G.link-I,0.f,1.f);
   const bool Live=I==3-G.phase;
   DrawRect(FLinearColor(.073f,.104f,.132f),Offset,Upper+52*U,118*U,9*U);
   if(Portion>0)DrawRect(Live?Tone:FLinearColor(.54f,.37f,.185f),Offset,Upper+52*U,118*U*Portion,9*U);
   if(Live)DrawRect(Tone,Offset,Upper+66*U,118*U,U);
   if(I>0)Gem((Offset-3*U)/W,(Upper+56*U)/H,4,I<=3-G.phase?Paper:Muted);
  }
  if(G.pulseAt>0){
   const float Left=G.pulseAt-G.clock;
   DrawRect(Ink,W*.336f,H*.172f,W*.328f,H*.066f);
   Label(Left<.53f?FString(TEXT("现在跳跃    /    空格")):FString::Printf(TEXT("星核过载    /    准备跳跃    %.1f"),Left),
     .5f,.182f,28,Left<.53f?Cyan:Gold,.5f);
   Bar(.336f,.238f,.328f,6,G.charge(),Left<.53f?Cyan:Gold);
  }else if(G.incomingAt()>0){
   const bool Palm=G.warning>0,Inside=G.threatened(),Ready=G.precisionReady();
   const float Total=Palm?G.palmWind:G.sweepWind,Left=G.incomingAt()-G.clock;
   const bool Armed=G.evadeTarget==G.incomingAt();
   const int Key=Inside?G.exitKey():0;
   const TCHAR* Exit[]={TEXT("D  右移"),TEXT("A  左移"),TEXT("W  前进"),TEXT("S  后退")};
   const FLinearColor Hue=Ready||Armed||!Inside?Cyan:Gold;
   const TCHAR* Name=Palm?TEXT("巨掌"):TEXT("横扫");
   const FString Hint=Armed?FString(TEXT("闪避中")):Ready?FString(TEXT("左 Shift     精准闪避")):
     FString::Printf(TEXT("%s    /    %s     %.1f s"),Name,Inside?Exit[Key]:TEXT("已脱离"),Left);
   const float Width=432*U,L=(W-Width)*.5f,Top=.169f*H;
   DrawRect(Ink,L,Top,Width,53*U);
   Label(Hint,.5f,.169f+8*U/H,26,Hue,.5f);
   const float Tick=Width*(1-G.evadeWindow/Total);
   DrawRect(FLinearColor(.012f,.03f,.054f,.94f),L,Top+53*U,Width,5*U);
   if(Inside&&G.cd<=0)DrawRect(FLinearColor(.08f,.56f,.67f),L+Tick,Top+53*U,Width-Tick,5*U);
   DrawRect(Hue,L,Top+53*U,Width*(1-Left/Total),5*U);
   if(Inside&&G.cd<=0)DrawRect(Paper,L+Tick-U,Top+50*U,2*U,11*U);
   // Aim remains unobstructed. The paired chevrons close in during the dodge window.
   if(Inside&&!Armed){
    for(float Sign:{-1.f,1.f}){
     if(!Ready&&((Key==1||Key==2)?Sign>0:Sign<0))continue;
     const float DX=(Key<2||Ready)?Sign:0,DY=DX==0?Sign:0;
     const float R=Ready?48+32*Left/G.evadeWindow:75;
     for(float B:{-1.f,1.f}){
      const float TipX=W*.5f+DX*R*U,TipY=H*.5f+DY*R*U;
      const float EndX=TipX+U*(DX*(Ready?9:-9)+DY*B*9);
      const float EndY=TipY+U*(DY*(Ready?9:-9)+DX*B*9);
      DrawLine(TipX,TipY,EndX,EndY,Ink,6*U);
      DrawLine(TipX,TipY,EndX,EndY,Hue,3*U);
     }
    }
   }
  }else if(G.clock-G.lastEvade<1.03f){
   const float Age=G.clock-G.lastEvade;
   const float Fade=1-Dive::Game::ease01((Age-.65f)/.38f);
   DrawRect(FLinearColor(.003f,.038f,.052f,.87f*Fade),W*.5f-216*U,.169f*H,432*U,53*U);
   Label(TEXT("精准闪避    /    满弹匣    天弧 +25"),.5f,.169f+9*U/H,25,FLinearColor(.27f,.94f,1,Fade),.5f);
   for(float Side:{-1.f,1.f})for(float B:{-1.f,1.f}){
    const float D=U*(28+60*Dive::Game::ease01(Age/.48f));
    DrawLine(W*.5f+Side*D,H*.5f+B*D,W*.5f+Side*(D+12*U),H*.5f+B*(D+12*U),
     FLinearColor(.27f,.94f,1,FMath::Max(0.f,1-Age*2)),3*U);
   }
  }else if(G.clock-G.lastPulse<.78f&&G.clearedPulse){
   Label(TEXT("避开脉冲    /    护盾恢复"),.5f,.191f,23,Cyan,.5f);
  }
  if(G.jumpAlert()&&G.pulseAt<=0){
   const float Top=G.incomingAt()>0||G.clock-G.lastEvade<1.03f?.169f*H+67*U:.169f*H;
   DrawRect(Ink,W*.5f-165*U,Top,330*U,47*U);
   Label(TEXT("冲击波    /    空格跳跃"),.5f,(Top+8*U)/H,23,Gold,.5f);
  }
 }
 if(FMath::Abs(PassageBearing)>1.f&&Range>1.f){
  const float S=PassageBearing>0?1.f:-1.f;
  const float Tip=W*.5f+S*(W*.5f-Margin);
  const float Y0=.53f*H;
  DrawRect(Slate,S>0?Tip-102*U:Tip,Y0-21*U,102*U,42*U);
  for(float B:{-1.f,1.f})DrawLine(Tip-21*U*S,Y0+B*10*U,Tip-11*U*S,Y0,Gold,2.5f*U);
  TextAt(FString::Printf(TEXT("%.0f m"),Range),Tip-S*60*U,Y0-13*U,19,Paper,.5f);
 }
 if(G.shock>G.clock&&G.stage==2&&G.clock-G.lastEvade>.32f){
  DrawRect(FLinearColor(1,.29f,.075f,FMath::Min(.18f,(G.shock-G.clock)*.4f)),0,0,W,H);
 }
 const TCHAR* PassageLine=nullptr;
 if(G.sailing()&&G.curtain<=0){
  const float M=G.shipDistance();
  if(M>=77&&M<106)PassageLine=TEXT("领航员   /   船首还亮着三盏灯。那是远征队的求救信号。");
  if(M>=201&&M<233)PassageLine=TEXT("领航员   /   听见了吗？它在回应那些灯。");
  if(M>=339&&M<366)PassageLine=TEXT("领航员   /   门后有东西在看着我们。");
 }
 if(G.subtitle>G.clock||PassageLine){
  DrawRect(FLinearColor(.002f,.008f,.021f,.66f),.24f*W,.788f*H,.52f*W,.055f*H);
  Label(G.subtitle>G.clock?Radio(G.line):FString(PassageLine),.5f,.8f,25,Gold,.5f);
 }
 const float Base=H*.954f-96*U;
 const FLinearColor GuardTone=G.shield<=25?FLinearColor(1,.27f,.12f):Cyan;
 Panel(Margin,Base,323*U,96*U,GuardTone);
 const float ShieldX=Margin+17*U;
 TextAt(TEXT("护盾"),ShieldX,Base+12*U,19,Muted);
 TextAt(FString::Printf(TEXT("%03d"),G.shield),ShieldX+59*U,Base+4*U,31,GuardTone);
 TextAt(G.cd>0?FString::Printf(TEXT("冲刺   %.1f s"),G.cd):FString(TEXT("冲刺就绪")),Margin+305*U,Base+14*U,18,Gold,1);
 for(int I=0;I<5;I++){
  const float L=ShieldX+I*58*U;
  const float Portion=FMath::Clamp(G.shield*.05f-I,0.f,1.f);
  DrawRect(FLinearColor(.042f,.091f,.115f),L,Base+54*U,54*U,9*U);
  if(Portion>0)DrawRect(GuardTone,L,Base+54*U,54*U*Portion,9*U);
 }
 DrawRect(FLinearColor(.14f,.106f,.062f),ShieldX,Base+76*U,286*U,4*U);
 DrawRect(Gold,ShieldX,Base+76*U,286*U*(1-G.cd*.25f),4*U);
 if(RepairAge>=0&&RepairAge<.59f){
  const float Beacon=ShieldX+286*U*(G.shield*.01f)*Dive::Game::ease01(RepairAge/.59f);
  DrawRect(Paper,Beacon,Base+50*U,2*U,17*U);
 }
 const float Dock=H*.954f-58*U;
 const float Timers[]={G.grenadeReady-G.clock,G.wardReady-G.clock,0};
 const TCHAR* Names[]={TEXT("G   潮雷"),TEXT("C   回潮"),TEXT("X   天弧")};
 for(int I=0;I<3;I++){
  const float L=W*.5f+(I-1)*175*U-83*U;
  const float Ratio=I==2?G.flux*.01f:1-FMath::Clamp(Timers[I]/(I==0?9.f:14.f),0.f,1.f);
  const FLinearColor Tint=Ratio<.999f?Muted:I==2?Gold:Cyan;
  Panel(L,Dock,166*U,58*U,Tint);
  TextAt(Names[I],L+12*U,Dock+11*U,21,Tint);
  const FString Value=I==1&&G.clock-G.wardAt<1.15f?FString(TEXT("守护")):Ratio>=.999f?FString(TEXT("就绪")):
   I==2?FString::Printf(TEXT("%d%%"),G.flux):FString::Printf(TEXT("%.1f"),Timers[I]);
  TextAt(Value,L+153*U,Dock+13*U,18,Paper,1);
  DrawRect(I==2?Gold:Cyan,L+11*U,Dock+46*U,144*U*Ratio,3*U);
 }
 if(G.clock-G.denied<1.3f)Label(TEXT("对准敌人或裸露的星核"),.5f,.564f,22,Gold,.5f);
 if(G.clock-G.wardAt<1.15f){
  for(float Side:{0.f,1.f})DrawRect(Cyan,Side*(W-4*U),H*.23f,4*U,H*.54f);
 }
 TextAt(TEXT("H   作战手册      V   检视"),Margin+10*U,Base-32*U,19,Paper);
 const bool Low=!G.load&&G.ammo<=G.capacity()/6;
 const float LeftAmmo=RightEdge-262*U;
 const auto AmmoTone=Low?Gold:Cyan;
 Panel(LeftAmmo,Base,262*U,96*U,AmmoTone);
 TextAt(Low?TEXT("R   充能"):G.load?TEXT("充能中"):G.weapon==1?TEXT("2   舷炮"):G.weapon==2?TEXT("3   长针"):TEXT("1   子午星环"),LeftAmmo+17*U,Base+19*U,19,Low?Gold:Muted);
 const FString Rounds=G.load?FString::Printf(TEXT("%d%%"),int(G.reloadPhase()*100)):FString::Printf(TEXT("%02d"),G.ammo);
 TextAt(Rounds,RightEdge-(G.load?17:72)*U,Base+6*U,36,Low?Gold:Paper,1);
 if(!G.load)TextAt(FString::Printf(TEXT("/ %d"),G.capacity()),RightEdge-16*U,Base+21*U,19,Muted,1);
 const float Load=G.load?G.reloadPhase():float(G.ammo)/G.capacity();
 for(int I=0;I<8;I++){
  const float Offset=LeftAmmo+(17+29*I)*U;
  const float Portion=FMath::Clamp(Load*8-I,0.f,1.f);
  DrawRect(FLinearColor(.047f,.091f,.107f),Offset,Base+66*U,25*U,10*U);
  if(Portion>0)DrawRect(AmmoTone,Offset,Base+66*U,25*U*Portion,10*U);
 }
 const float X=W*.5f,Y=H*.5f,K=U*(7+FMath::Max(G.recoil(),0.f)*5.4f+FMath::Min(G.velocity.len()*.39f,4.f));
 const float Focus=A->Focus();
 // At most one warning per edge. A turn towards the attacker clears it immediately.
 float Windup[2]={};
 for(int I=0;I<6;I++){
  const int Side=G.threatSide(I);
  if(!Side)continue;
  float& Fill=Windup[Side>0?1:0];
  Fill=FMath::Max(Fill,1.f-(G.guards[I].next-G.clock)/.93f);
 }
 for(int J=0;J<2;J++)if(Windup[J]>0){
  const float S=J?1.f:-1.f,Edge=J?W-26*U:26*U,Top=.396f*H;
  const float Origin=J?Edge-143*U:Edge;
  const FLinearColor Warning=Windup[J]>.72f?FLinearColor(1,.27f,.09f):Gold;
  DrawRect(Ink,Origin,Top,143*U,46*U);
  for(int B:{-1,1})DrawLine(Edge-S*21*U,Top+(23+B*9)*U,Edge-S*12*U,Top+23*U,Warning,3*U);
  Label(J?TEXT("右侧来袭"):TEXT("左侧来袭"),(Edge-S*81*U)/W,(Top+9*U)/H,20,Warning,.5f);
  const float Width=143*U*Windup[J];
  DrawRect(Warning,J?Origin:Edge+143*U-Width,Top+46*U,Width,3*U);
 }
 if(G.clock-G.danger<.67f){
  const float Angle=FMath::Atan2(G.incoming.x,G.incoming.z)-G.yaw;
  const float Fade=1-Dive::Game::ease01((G.clock-G.danger-.15f)/.52f);
  for(int32 I=-7;I<7;I++){
   float A0=Angle+I*.047f,A1=A0+.047f;
   float R=107*U;
   DrawLine(X+R*FMath::Sin(A0),Y-R*FMath::Cos(A0),X+R*FMath::Sin(A1),Y-R*FMath::Cos(A1),
     FLinearColor(1,.18f,.035f,Fade),U*(7-.69f*FMath::Abs(I)));
  }
 }
 if(G.chain>1&&G.clock-G.lastKill<1.46f){
  float Glow=1-Dive::Game::ease01((G.clock-G.lastKill-.89f)/.57f);
  DrawRect(FLinearColor(.003f,.015f,.025f,.78f*Glow),W*.44f,H*.604f,W*.12f,H*.045f);
  Label(FString::Printf(TEXT("连杀   × %d"),G.chain),.5f,.61f,24,FLinearColor(1,.75f,.31f,Glow),.5f);
 }
 int32 SwordIndex=-1;
 for(int32 I=0;I<6;I++){
  const auto& Unit=G.guards[I];
  if(Unit.life&&Unit.body.active&&Unit.body.armed){SwordIndex=I;break;}
 }
 if(SwordIndex>=0){
  const auto& Unit=G.guards[SwordIndex];
  const auto Delta=Dive::Game::floorVec(Unit.p-G.p);
  const auto Forward2D=Dive::V{Dive::sin(G.yaw),0,Dive::cos(G.yaw)};
  const auto Side2D=Dive::V{Forward2D.z,0,-Forward2D.x};
  const bool Danger=Delta.len()<=G.strikeReach&&Delta.unit().dot(Dive::Game::facing(Unit.body.bearing))<-.64f&&G.p.y<1.16f;
  const float Left=FMath::Max(0.f,Unit.next-G.clock);
  const TCHAR* Direction=Delta.unit().dot(Forward2D)>.76f?TEXT("前方"):Delta.unit().dot(Forward2D)<-.76f?TEXT("身后"):
    Delta.dot(Side2D)>0?TEXT("右侧"):TEXT("左侧");
  const auto Warning=Danger?FLinearColor(1,.42f,.14f):Cyan;
  const FString Prompt=Danger?FString::Printf(TEXT("%s挥斩    /    横移或命中金环    %.1f"),Direction,Left):FString(TEXT("已脱离挥斩范围"));
  DrawRect(Ink,W*.5f-211*U,.682f*H,422*U,46*U);
  TextAt(Prompt,W*.5f,.682f*H+7*U,22,Warning,.5f);
  DrawRect(Warning,W*.5f-211*U,.682f*H+46*U,422*U*FMath::Clamp(1-Left/G.windup(SwordIndex),0.f,1.f),3*U);
 }
 if(SwordIndex<0&&!G.storm()&&G.alive()&&!G.rising()){
  float Best=100.f;const TCHAR* Hint=nullptr;
  for(int32 I=0;I<6;I++){
   const auto& E=G.guards[I];if(!E.awake||!E.life)continue;
   const Dive::V D=E.p-G.eye();const float Depth=D.dot(G.front());
   if(Depth<=0||Depth>=Best||(D-G.front()*Depth).len()>1.15f)continue;
   Best=Depth;
   if(E.body.active){
    Hint=G.clock-E.stumble<.36f?TEXT("失衡    /    继续射击"):
      E.stripped()?TEXT("盾卫    /    已破盾，集中火力"):
      G.braced(I)?TEXT("盾卫    /    瞄准头部或按 3 穿盾"):
      E.role==Dive::Role::Shield?TEXT("盾卫    /    趁落盾时攻击"):TEXT("刀兵    /    抬刀时射击金环");
    continue;
   }
   Hint=E.stripped()?TEXT("圣盾守卫    /    已破甲，集中火力"):
        G.clock-E.stumble<.36f?TEXT("弱点命中    /    开火延迟"):
        E.role==Dive::Role::Shield?(G.braced(I)?(G.weapon==2?TEXT("长针    /    可穿透蓝盾"):TEXT("蓝盾减伤    /    按 3 换长针")):TEXT("圣盾守卫    /    射击金环中心")):
        E.role==Dive::Role::Hunter?TEXT("猎杀者    /    侧移躲避俯冲"):
        E.role==Dive::Role::Weaver?TEXT("织光者    /    优先击破，阻止修复"):
        G.vulnerable(I)&&!G.stage&&!G.room?TEXT("瞄准金环中心，命中弱点"):nullptr;
  }
  if(Hint){
   DrawRect(Ink,.353f*W,.693f*H,.294f*W,.045f*H);
   Label(Hint,.5f,.699f,21,Paper,.5f);
  }
 }
 if(Focus>.01f&&G.weapon==2){
  const FLinearColor Glass(.36f,.96f,1.f,Focus*.83f);
  for(int I=1;I<=4;I++){
   const float Size=(I%2?4.f:7.f)*U;
   const float Height=Y+(16+I*13)*U;
   DrawLine(X-Size,Height,X+Size,Height,Glass,U);
  }
  for(float Side:{-1.f,1.f}){
   DrawLine(X+Side*38*U,Y,X+Side*83*U,Y,Glass,U);
   DrawLine(X+Side*64*U,Y-5*U,X+Side*64*U,Y+5*U,Glass,U);
  }
 }
 if(Focus>.01f){
  const FLinearColor Shade(.002f,.008f,.018f,Focus*.86f);
  DrawRect(Shade,X-2.6f*U,Y-2.6f*U,5.2f*U,5.2f*U);
  for(float S:{-1.f,1.f}){
   const FLinearColor Tick(.25f,.96f,1,Focus);
   DrawLine(X+S*14*U,Y,X+S*27*U,Y,Shade,3*U);
   DrawLine(X+S*14*U,Y,X+S*27*U,Y,Tick,1.25f*U);
   DrawLine(X+S*4*U,Y+10*U,X,Y+6*U,Tick,1.4f*U);
  }
 }
 DrawRect(FMath::Lerp(Paper,Gold,Focus),X-1.5f*U,Y-1.5f*U,3*U,3*U);
 for(float Side:{-1.f,1.f}){
  if(Focus<1.f)DrawLine(X+Side*K,Y,X+Side*(K+6*U),Y,FLinearColor(Cyan.R,Cyan.G,Cyan.B,1-Focus),2*U);
  if(G.hit>G.clock)for(float B:{-1.f,1.f}){
   float D=U*(6+42*(G.hit-G.clock));
   DrawLine(X+Side*D,Y+B*D,X+Side*(D+U*(G.blast==2?16:8)),Y+B*(D+U*(G.blast==2?16:8)),G.blast==3?FLinearColor(1,.08f,.03f):G.blast==2||G.clock-G.weakHit<.12f?Gold:G.clock-G.deflect<.12f?Cyan:Paper,3*U);
  }
  if(G.burst>G.clock&&G.blast==2)DrawRect(Gold,X+Side*30*U,Y-1.5f*U,8*U,3*U);
  if(Side>0&&G.burst>G.clock&&G.blast==3)Label(TEXT("护盾阻挡"),.5f,.55f,21,Gold,.5f);
 }
}
