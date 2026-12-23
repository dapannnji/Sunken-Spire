#include "../Source/SunkenUE/Helm.h"
#include "../Source/SunkenUE/DiveSim.h"
#include <cstdio>
#include <initializer_list>
using namespace Dive;
#define CHECK(x) do{if(!(x)){std::printf("FAIL %d: %s\n",__LINE__,#x);return 1;}}while(false)
int main(){
 Helm ui;
 ui.move(-1);CHECK(ui.item==3);
 ui.move(1);CHECK(ui.item==0);
 Preferences saved;
 ui.open(saved);ui.move(-1);CHECK(ui.row==5);
 ui.draft.change(5,1);ui.draft.change(3,1);ui.draft.change(2,-1);
 CHECK(ui.draft.sync&&ui.draft.rate&&ui.draft.cap==240);
 ui.draft.change(2,1);CHECK(!ui.draft.cap);
 for(int n=0;n<70;n++){
  ui.draft.change(0,-1);ui.draft.change(1,-1);ui.draft.change(4,-1);
 }
 CHECK(ui.draft.scale==60&&ui.draft.shadow==0&&ui.draft.sense==2);
 for(int n=0;n<70;n++){
  ui.draft.change(0,1);ui.draft.change(1,1);ui.draft.change(4,1);
 }
 CHECK(ui.draft.scale==100&&ui.draft.shadow==4&&ui.draft.sense==40);
 ui.back();CHECK(!ui.options&&ui.item==0);
 ui.open(saved);CHECK(ui.draft.shadow==3&&!ui.draft.sync&&!ui.draft.rate);
 struct Screen{float w,h;};
 for(auto screen:{Screen{1280,720},Screen{1920,1080},Screen{2560,1600},Screen{3440,1440},Screen{1024,768}}){
  for(bool panel:{false,true}){
   Helm::Layout box(screen.w,screen.h,panel);
   auto at=[&](float x,float y){return box.hit(box.left+x*box.u,box.top+y*box.u,panel);};
   for(int i=0;i<(panel?6:4);i++){
    int step=panel?62:69;
    CHECK(at(64.f,i*step+25.f)==i&&at(15.f,i*step+step-3.f)==-1);
   }
   CHECK(at(-2,5)==-1&&at(601,54)==-1);
   if(panel){
    CHECK(at(98,480)==6&&at(298,480)==7&&at(498,480)==8);
    CHECK(box.top+511*box.u<screen.h*.87f);
   }
  }
 }
 Game g;g.sector(1,0);g.home();g.checkpoint=4;g.p=g.plate()+V{4,0,-3};
 float meters=0;CHECK(g.guide(&meters)<0&&std::abs(meters-5)<.01f);
 CHECK(g.guide()==g.guide(&meters));
 std::puts("PASS menu navigation, draft cancellation, setting bounds, five display layouts and objective bearing");
}
