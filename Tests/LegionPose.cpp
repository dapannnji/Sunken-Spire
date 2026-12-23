// Run from SunkenUE before rebuilding the Blender motion library.
#include "../Source/SunkenUE/LegionDrill.h"
#include <fstream>
using namespace Dive;
int main(){
 std::ofstream out("Tools/LegionPoses.csv");
 out.precision(9);
 for(int shot=0;shot<2;++shot)for(int frame=0;frame<100;++frame){
  const Game g=drill(shot,frame);
  legion(g,0,[&](const Piece& p){
   if(p.id>=17)return;
   const Joint j=Joint{p.pos}.child({},p.rotation);
   out<<shot<<','<<frame<<','<<p.id<<','<<p.scale.x;
   for(V v:{p.pos-g.p,j.side,j.front,j.up})out<<','<<v.x<<','<<v.z<<','<<v.y;
   out<<'\n';
  });
 }
 out.flush();
 return out?0:1;
}
