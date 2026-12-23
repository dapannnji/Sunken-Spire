#include <cstdio>
#define SPIRE_PRINT(...) std::printf(__VA_ARGS__)
#include "../Source/SunkenUE/DivePlayback.h"
using namespace Dive;
#ifndef SPIRE_VIEW_TEST
int main(){
 std::puts("Direct aim");
 int result=playback([](const Game&){});
 if(!result){
  std::puts("One intentional miss every eight shots");
  result=playback([](const Game&){},8);
 }
 if(result)std::printf("FAIL DivePlayback.h line %d\n",result);
 return result;
}
#endif
