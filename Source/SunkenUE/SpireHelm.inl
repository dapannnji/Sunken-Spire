// Settings are staged independently of the active simulation. Only Apply commits the draft.
Dive::Preferences ASpirePawn::LivePrefs()const{
 Dive::Preferences Values;
 if(auto* Settings=UGameUserSettings::GetGameUserSettings()){
  float Norm,Percent,Minimum,Maximum;
  Settings->GetResolutionScaleInformationEx(Norm,Percent,Minimum,Maximum);
  Values.scale=FMath::Clamp(FMath::RoundToInt(Percent),60,100);
  Values.shadow=FMath::Clamp(Settings->GetShadowQuality(),0,4);
  Values.cap=FMath::Max(0,FMath::RoundToInt(Settings->GetFrameRateLimit()));
  Values.sync=Settings->IsVSyncEnabled();
 }
 Values.sense=FMath::Clamp(FMath::RoundToInt(Sensitivity*10),2,40);
 Values.rate=ShowRate;
 return Values;
}
void ASpirePawn::SaveControls()const{
 if(CheckFrame>=0||!GConfig)return;
 GConfig->SetFloat(TEXT("Spire.Controls"),TEXT("Sensitivity"),Sensitivity,GGameUserSettingsIni);
 GConfig->SetBool(TEXT("Spire.Controls"),TEXT("ShowRate"),ShowRate,GGameUserSettingsIni);
 GConfig->Flush(false,GGameUserSettingsIni);
}
void ASpirePawn::ApplyPrefs(const Dive::Preferences& Choice){
 if(auto* Settings=UGameUserSettings::GetGameUserSettings()){
  Settings->SetResolutionScaleValueEx(float(Choice.scale));
  Settings->SetShadowQuality(Choice.shadow);
  Settings->SetFrameRateLimit(float(Choice.cap));
  Settings->SetVSyncEnabled(Choice.sync);
  Settings->ApplyNonResolutionSettings();
  if(CheckFrame<0)Settings->SaveSettings();
 }
 Sensitivity=Choice.sense*.1f;ShowRate=Choice.rate;SaveControls();
}
int32 ASpirePawn::Navigate(APlayerController* PC){
 auto Press=[&](FKey Key){return PC->WasInputKeyJustPressed(Key);};
 const bool Click=CheckFrame<0&&Press(EKeys::LeftMouseButton);
 float PX=0,PY=0;
 int32 Hover=-1;
 bool Moved=false;
 int32 VX=0,VY=0;PC->GetViewportSize(VX,VY);
 const Dive::Helm::Layout Layout(float(VX),float(VY),Deck.options);
 if(CheckFrame<0&&PC->GetMousePosition(PX,PY)){
  Hover=Layout.hit(PX,PY,Deck.options);
  Moved=LastPointerX>=0&&(LastPointerX!=PX||LastPointerY!=PY);
  LastPointerX=PX;LastPointerY=PY;
 }
 if(Press(EKeys::Up)||Press(EKeys::W))Deck.move(-1);
 if(Press(EKeys::Down)||Press(EKeys::S))Deck.move(1);
 if(Deck.options){
  if((Moved||Click)&&Hover>=0&&Hover<6)Deck.row=Hover;
  if(Press(EKeys::Escape)||(Click&&Hover==7)){Deck.back();return -1;}
  if(Press(EKeys::Enter)||(Click&&Hover==8)){
   ApplyPrefs(Deck.draft);Deck.back();return -1;
  }
  if(Press(EKeys::R)||(Click&&Hover==6))Deck.draft={};
  if(Press(EKeys::Left)||Press(EKeys::A))Deck.draft.change(Deck.row,-1);
  if(Press(EKeys::Right)||Press(EKeys::D))Deck.draft.change(Deck.row,1);
  if(Click&&Hover>=0&&Hover<6&&PX>Layout.left+300*Layout.u)
   Deck.draft.change(Deck.row,PX<Layout.left+445*Layout.u?-1:1);
  return -1;
 }
 if((Moved||Click)&&Hover>=0)Deck.item=Hover;
 const int32 Action=Press(EKeys::O)?2:Press(EKeys::B)?1:Press(EKeys::Q)?3:
    Press(EKeys::Enter)?Deck.item:Click?Hover:-1;
 if(Action==2){Deck.open(LivePrefs());return -1;}
 if(Action>=0){Deck.back();WaitForRelease=Click;}
 return Action;
}
