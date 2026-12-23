#include "../Source/SunkenUE/Chronicle.h"
#include "../Source/SunkenUE/DivePlayback.h"
#include <cstdio>
#include <cstring>
#include <initializer_list>
using namespace Dive;
#define OK(v) do{if(!(v)){std::printf("Failed at %d: %s\n",__LINE__,#v);return 1;}}while(false)
int main(){
 using Film=Chronicle;
 for(bool skip:{false,true}){
  Film track;
  track.start(Film::Signal);
  int last=0;
  bool valid=true;
  float elapsed=0;
  auto show=[&](){
   if(int(track.id)!=last+1)valid=false;
   ++last;
   float previous=0;
   while(track.filming()){
    const auto shot=track.frame();
    if(!std::isfinite(shot.eye.len()+shot.look.len()+shot.ark.len()+shot.beacon.len())||
       (shot.look-shot.eye).len()<1||track.sunlight()<previous||!*track.caption(true)||!*track.caption(false))valid=false;
    if(track.id==Film::Dawn&&track.time>9&&!std::strcmp(track.caption(true),track.caption(false)))valid=false;
    previous=track.sunlight();
    elapsed+=skip?0.f:.05f;
    track.advance(.05f,skip);
   }
  };
  show();
  Game finalGame;
  int code=playback([&](const Game& game){
   finalGame=game;
   auto cue=track.transition(game);
   if(cue!=Film::Free){track.start(cue);show();}
  });
  OK(!code&&valid&&last==4&&track.id==Film::Report&&track.sunlight()==1);
  const auto end=track.frame();
  OK(end.look.y>end.eye.y&&end.ark.y>end.eye.y&&end.ark.z>end.eye.z&&end.size>0);
  OK(skip?elapsed==0:std::abs(elapsed-55.f)<.21f);
  std::printf("PASS skip=%d, cuts=%d, story %.2fs, active %.2fs\n",int(skip),last,elapsed,finalGame.dead);
 }
 Film practice;practice.practice=true;practice.chapter=2;
 Game boss;boss.startBoss();
 OK(practice.transition(boss)==Film::Free&&boss.rising());
 boss.boss=0;boss.dead=10;boss.clock=14.5f;
 OK(practice.transition(boss)==Film::Free);
 boss.skipFinale();
 OK(practice.transition(boss)==Film::Dawn);
 return 0;
}