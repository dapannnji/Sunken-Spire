// Main, paused and debrief views share a compass and a common left margin.
if(A->Menu||Scene.id==Film::Report){
 const auto& Deck=A->Deck;
 const bool Report=!A->Menu;
 const bool Options=!Report&&Deck.options;
 const bool Paused=A->Menu&&A->PausedRun;
 const Dive::Helm::Layout Layout(W,H,Options);
 const float Left=Layout.left;
 const float T=Report?G.dead:Deck.time;
 const FLinearColor Brass(.72f,.46f,.21f,.57f),Rule(.31f,.61f,.67f,.33f);
 const FLinearColor Muted(.54f,.72f,.77f);
 auto Type=[&](const FString& Copy,float X,float Y,float Size,FLinearColor Tint,float Align=0){
  Label(Copy,X/W,Y/H,Size,Tint,Align);
 };
 auto Line=[&](float X,float Y,float Width,FLinearColor C,float Thickness=1){
  DrawRect(C,X,Y,Width,FMath::Max(1.f,U*Thickness));
 };
 auto Star=[&](float X,float Y,float R,FLinearColor C){
  for(int J=0;J<8;J++){
   const float Angle=J*.78539816f;
   const float Len=R*(J%2?.46f:J%4?.77f:1.f);
   DrawLine(X,Y,X+Len*FMath::Sin(Angle),Y+Len*FMath::Cos(Angle),C,1.7f*U);
  }
  Gem(X/W,Y/H,R*.56f/U,C);
 };
 const float Extent=Options?.79f:Report?.82f:.66f;
 if(Paused)DrawRect(FLinearColor(.001f,.004f,.012f,.5f),0,0,W,H);
 for(int I=0;I<96;I++){
  const float F=I/96.f;
  const float L=FMath::RoundToFloat(F*Extent*W),R=FMath::RoundToFloat((I+1)*Extent*W/96.f);
  DrawRect(FLinearColor(.002f,.008f,.021f,.976f*(1-F*F*F)),L,0,R-L,H);
 }
 const float Base=.071f*H;
 Star(Left+15*U,Base+15*U,18*U,Gold);
 Type(Report?TEXT("D I V E    /    0 3     +     归 航"):Options?TEXT("S Y S T E M    /    系 统"):Paused?TEXT("P A U S E    /    已 暂 停"):TEXT("A T L A S    /    第 七 深 度"),Left+51*U,Base+1*U,19,Gold);
 Line(Left,Base+51*U,Options?596*U:Report?666*U:448*U,Brass);
 if(!Report&&!Paused){
  const float CX=W*.868f,CY=H*.115f;
  for(int I=0;I<48;I++){
   const float Angle=I*.13089969f+T*.065f;
   const float DX=FMath::Sin(Angle)*U,DY=FMath::Cos(Angle)*U;
   const float Radius=I%12==0?36.f:I%4==0?43.f:48.f;
   DrawLine(CX+Radius*DX,CY+Radius*DY,CX+52*DX,CY+52*DY,I%4?Rule:Gold,U*1.4f);
  }
  Star(CX,CY,23*U,Paper);
 }
 if(Report){
  Type(Scene.practice?TEXT("中枢演练完成"):TEXT("守望结束"),Left,.168f*H,50,Paper);
  Type(Found==3?TEXT("归航名册    /    第 319 号    阿特拉斯"):TEXT("第 319 号信标已回收"),Left,.265f*H,27,Gold);
  Type(Found==3?TEXT("副官手记    /    我等了很久，终于可以把他的名字写回去了。"):
      Scene.practice?TEXT("从序章出发，寻找舰长留下的三份记录。"):TEXT("读齐三个区域的档案，就能补全归航名册。"),Left,.337f*H,21,Muted);
  const float Top=H*.446f;
  DrawRect(FLinearColor(.004f,.024f,.048f,.81f),Left,Top,666*U,132*U);
  Line(Left,Top,666*U,Rule);
  const TCHAR* Fields[]={TEXT("行动用时"),TEXT("击破"),TEXT("精准闪避"),TEXT("复活")};
  const FString Values[]={FString::Printf(TEXT("%02d:%02d"),int(G.dead)/60,int(G.dead)%60),FString::FromInt(G.kills),
     FString::FromInt(G.evades),FString::FromInt(G.revives)};
  for(int I=0;I<4;I++){
   float X=Left+U*(I?196+(I-1)*158:24);
   if(I)DrawRect(Rule,X-19*U,Top+24*U,U,83*U);
   Type(Fields[I],X,Top+20*U,19,Muted);
   Type(Values[I],X,Top+57*U,36,I==2?Cyan:Paper);
  }
  Type(FString::Printf(TEXT("星环档案     %d / 3"),Found),Left,H*.658f,22,Gold);
  const TCHAR* Places[]={TEXT("气闸"),TEXT("断桥"),TEXT("王座")};
  for(int I=0;I<3;I++){
   float X=Left+(241+I*145)*U;
   const bool Has=(A->Logs&(1<<I))!=0;
   Gem(X/W,.674f,11,Has?Cyan:Muted);
   if(Has)Star(X,H*.674f,6*U,Cyan);
   Type(Places[I],X+23*U,H*.658f,21,Has?Paper:Muted);
  }
  Type(FString::Printf(TEXT("弱点命中   %d         最高连杀   %d         天弧释放   %d"),G.criticals,G.bestChain,G.surges),Left,H*.741f,21,Cyan);
  Line(Left,H*.814f,666*U,Brass);
  Type(TEXT("ENTER    返回主菜单                 Q    退出"),Left,H*.85f,22,Paper);
  return;
 }
 if(Options){
  const auto& V=Deck.draft;
  const TCHAR* Quality[]={TEXT("关闭"),TEXT("低"),TEXT("中"),TEXT("高"),TEXT("极高")};
  const TCHAR* Fields[]={TEXT("渲染比例"),TEXT("阴影质量"),TEXT("帧率上限"),TEXT("垂直同步"),TEXT("鼠标灵敏度"),TEXT("显示帧率")};
  const FString Values[]={FString::Printf(TEXT("%d %%"),V.scale),FString(Quality[V.shadow]),V.cap?FString::Printf(TEXT("%d FPS"),V.cap):FString(TEXT("不限制")),
    FString(V.sync?TEXT("开"):TEXT("关")),FString::Printf(TEXT("%.1f"),V.sense*.1f),FString(V.rate?TEXT("开"):TEXT("关"))};
  const TCHAR* Hints[]={TEXT("降低场景渲染分辨率可减轻显卡负担，界面保持清晰。"),TEXT("阴影越细致，显卡负担越高。"),
   TEXT("限制帧率有助于降低功耗与发热。"),TEXT("与显示器刷新同步可减少画面撕裂。"),
   TEXT("游戏中也可以按 [ 或 ] 微调转向速度。"),TEXT("游戏中也可以按 F 切换帧率显示。")};
  Type(TEXT("画面与操作"),Left,.147f*H,38,Paper);
  for(int I=0;I<6;I++){
   const float Y=Layout.top+I*62*U;
   const bool On=I==Deck.row;
   DrawRect(On?FLinearColor(.014f,.125f,.157f,.95f):Ink,Left,Y,596*U,56*U);
   if(On)DrawRect(Cyan,Left,Y,3*U,56*U);
   Type(Fields[I],Left+22*U,Y+11*U,23,On?Paper:Muted);
   Type(Values[I],Left+445*U,Y+11*U,23,On?Cyan:Paper,.5f);
   for(float S:{-1.f,1.f})for(float B:{-1.f,1.f}){
    float X=Left+(445+S*119)*U;
    DrawLine(X,Y+28*U,X-S*7*U,Y+(28+B*8)*U,On?Gold:Muted,2*U);
   }
  }
  Type(Hints[Deck.row],Left,Layout.top+388*U,19,Muted);
  const float Bottom=Layout.top+456*U;
  const TCHAR* Buttons[]={TEXT("R    恢复默认"),TEXT("ESC    取消"),TEXT("ENTER    保存")};
  for(int I=0;I<3;I++){
   const float X=Left+I*200*U;
   DrawRect(I==2?FLinearColor(.02f,.21f,.25f,.95f):Ink,X,Bottom,196*U,55*U);
   Type(Buttons[I],X+98*U,Bottom+13*U,21,I==2?Paper:Gold,.5f);
  }
  Type(TEXT("上下选择     /     左右调整     /     保存后生效"),Left,.872f*H,19,Muted);
  return;
 }
 if(!Paused){
  // Each contour is drawn in a 100 by 100 cell. Keep fine stems at small sizes.
  auto Glyph=[&](int Index,std::initializer_list<FVector2D> Points,float Weight=4.f){
   const FVector2D Origin(Left+Index*108*U,H*.163);
   const FVector2D* It=Points.begin();
   FVector2D Last=Origin+(*It)*(.82f*U);
   for(++It;It!=Points.end();++It){
    FVector2D B=Origin+(*It)*(.82f*U);
    DrawLine(float(Last.X),float(Last.Y),float(B.X),float(B.Y),Paper,Weight*U);
    Last=B;
   }
  };
  for(int I=0;I<2;++I){
   Glyph(I,{{7,9},{23,21}},4.8f);
   Glyph(I,{{3,36},{19,47}},4.8f);
   Glyph(I,{{6,90},{23,60}},5.4f);
  }
  Glyph(0,{{55,4},{62,16}});
  Glyph(0,{{32,18},{32,36}});
  Glyph(0,{{32,22},{93,22},{86,35}},3);
  Glyph(0,{{25,94},{41,79},{46,64},{46,45},{73,45},{73,89},{93,89},{95,74}});
  Glyph(1,{{30,40},{44,28},{44,9},{75,9},{75,34},{96,34}});
  Glyph(1,{{33,49},{86,49},{74,68},{57,81},{26,94}},3.6f);
  Glyph(1,{{40,50},{52,69},{67,81},{95,94}},4.6f);
  Glyph(2,{{17,45},{17,7},{83,7},{83,45}});
  Glyph(2,{{17,24},{83,24}},2.5f);
  Glyph(2,{{17,41},{83,41}},3);
  Glyph(2,{{24,49},{17,60},{6,72}});
  Glyph(2,{{18,59},{90,59}},3);
  Glyph(2,{{20,75},{84,75}},3);
  Glyph(2,{{51,46},{51,92}},5);
  Glyph(2,{{4,92},{96,92}},3.5f);
  Glyph(3,{{4,14},{37,14}},3);
  Glyph(3,{{20,14},{20,78}},4.8f);
  Glyph(3,{{5,46},{36,46}},3);
  Glyph(3,{{2,85},{39,70}});
  Glyph(3,{{42,12},{96,12}},3.5f);
  Glyph(3,{{77,12},{66,32},{53,49},{37,62}});
  Glyph(3,{{66,34},{66,96}},5);
  Glyph(3,{{76,43},{96,65}},4.5f);

  Type(TEXT("T H E    S U N K E N    S P I R E"),Left,H*.29f,21,Gold);
 }else{
  Type(TEXT("暂停下潜"),Left,H*.178f,50,Paper);
  Type(FString::Printf(TEXT("第 %02d 区     /     %02d:%02d     /     击破  %d"),G.stage+1,int(G.clock)/60,int(G.clock)%60,G.kills),Left,H*.281f,22,Gold);
 }
 const FString Subtitle=Paused?FString(TEXT("本次战斗已暂停。")):!G.alive()?
   FString::Printf(TEXT("上次行动   %02d:%02d    /    星环档案   %d / 3"),int(G.dead)/60,int(G.dead)%60,Found):
   FString(TEXT("下潜至第七深度，追踪最后一条求救信号。"));
 Type(Subtitle,Left,H*.376f,22,Muted);
 const TCHAR* Choices[]={Paused?TEXT("继续下潜"):G.alive()?TEXT("开始下潜"):TEXT("重新出发"),TEXT("巨像演练"),TEXT("画面与操作"),TEXT("退出游戏")};
 const TCHAR* Keys[]={TEXT("ENTER"),TEXT("B"),TEXT("O"),TEXT("Q")};
 for(int I=0;I<4;I++){
  const float Y=Layout.top+I*69*U;
  const bool On=Deck.item==I;
  DrawRect(On?FLinearColor(.027f,.146f,.183f,.93f):FLinearColor(.005f,.018f,.035f,.62f),Left,Y,448*U,63*U);
  Line(Left,Y+62*U,448*U,On?Cyan:Rule);
  if(On){
   DrawRect(Cyan,Left,Y,4*U,63*U);
   Star(Left+34*U,Y+31*U,(12+2*FMath::Sin(3*T))*U,Gold);
  }else Gem((Left+34*U)/W,(Y+31*U)/H,7,Muted);
  Type(Choices[I],Left+65*U,Y+13*U,26,On?Paper:Muted);
  Type(Keys[I],Left+420*U,Y+17*U,20,On?Cyan:Muted,1);
 }
 if(!Paused&&A->Unlocked)Type(A->Unlocked==2?TEXT("L    从第三章起点继续"):TEXT("L    从第二章起点继续"),Left,H*.79f,20,Cyan);
 if(Paused&&Deck.item==1)Type(TEXT("进入演练将重新开始第三关。"),Left,H*.79f,19,Gold);
 Type(TEXT("WASD   移动     空格   跳跃     Shift   冲刺     T   回到平台"),Left,H*.856f,18,Paper);
 Type(TEXT("1 / 2 / 3   换枪     G / C / X   技能     H   作战手册     Esc   暂停"),Left,H*.898f,18,Muted);
 Type(TEXT("0.32    /    深渊军团"),W*.953f,H*.91f,18,Gold,1);
 return;
}
