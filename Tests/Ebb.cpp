#include "../Source/SunkenUE/DiveScene.h"
#include <cstdio>
#include <initializer_list>
using namespace Dive;
#define EXPECT(x) do{if(!(x)){std::printf("FAIL line %d %s\n",__LINE__,#x);return 1;}}while(false)
int main(){
 Game g;g.clock=5;g.ammo=18;
 g.equip(1);EXPECT(g.ammo==8&&g.capacity()==8&&g.field()>76);
 g.shoot();EXPECT(g.ammo==8);
 auto clean=[](Game& m){for(auto& u:m.guards)u={};};
 clean(g);g.clock+=.23f;
 g.guards[0]={g.eye()+V{0,0,9},100,15,true};
 g.guards[1]={g.eye()+V{3,0,9},100,15,true};
 g.guards[2]={g.eye()+V{5,0,9},100,15,true};
 g.shoot();EXPECT(g.ammo==7&&g.guards[0].life==61&&g.guards[1].life==75&&g.guards[2].life==100);
 g.equip(2);EXPECT(g.capacity()==12&&g.field()<60);
 g.clock+=.57f;g.guards[0].role=Role::Shield;g.shoot();EXPECT(g.guards[0].life==26&&g.flux==6);
 g.equip(0);EXPECT(g.ammo==18);g.equip(1);EXPECT(g.ammo==7);g.equip(2);EXPECT(g.ammo==11);
 g.ammo=0;g.equip(0);g.equip(2);EXPECT(g.load>g.clock);
 g.clock+=1.3f;g.step({});EXPECT(g.ammo==12&&!g.load);
 Input act;act.ward=true;g.shield=26;g.bolts[0].until=99;g.powers(act);
 EXPECT(g.shield==61&&g.immune>g.clock&&g.bolts[0].until==0);
 g.damage(999);g.powers(act);EXPECT(g.shield==61);
 act={};act.grenade=true;g.powers(act);const float expire=g.detonate;
 g.clock+=.21f;g.powers(act);EXPECT(g.detonate==expire);
 g.clock+=.2f;g.powers(act);EXPECT(!g.detonate&&g.kills>=1&&g.guards[1].life==7);
 act={};act.surge=true;g.flux=100;g.yaw=3.14f;g.powers(act);EXPECT(g.flux==100);
 g.yaw=0;g.powers(act);EXPECT(g.flux==0&&g.arcCount==2&&!g.left()&&g.surges==1&&g.bestChain==3);
 Game combo;clean(combo);combo.clock=4;combo.grenadeReady=9;
 combo.guards[0]={combo.eye()+combo.front()*5,100,4.6f,true};
 combo.shoot();EXPECT(combo.criticals==1&&std::abs(combo.grenadeReady-8.6f)<.001f);
 bool seen[17]={};bool good=true;
 abilities(g,0,[&](Piece e){if(e.id<0||e.id>16||seen[e.id])good=false;else seen[e.id]=true;});
 EXPECT(good&&seen[7]&&seen[8]);
 g.startBoss();g.finishEntry();g.flux=100;g.powers(act);EXPECT(g.boss==2400&&g.flux==100);
 g.nodeHP[5]=1;g.crystal(5,3);EXPECT(!g.nodeHP[5]&&!g.bare());
 g.crystal(6,100);EXPECT(g.bare());g.boss=1811;g.powers(act);
 EXPECT(g.boss==1800&&g.phase==1&&g.flux==0);
 g.phase=3;g.boss=600;g.fragments=11;clean(g);
 g.guards[0]={g.eye()+g.front()*14,80,50,true};g.flux=100;g.powers(act);
 EXPECT(g.fragments==12&&g.bare()&&!g.left()&&g.boss==600);
 Game king;king.startBoss();king.finishEntry();
 for(int i=0;i<2400;i++){
  king.clock+=1.f/120;king.sweep=(i%480<230)?king.clock+(230-i%480)*.008f:0;
  Piece palm{},handle{};int swords=0;
  scene(king,[&](Piece v){if(v.id==137)palm=v;if(v.shape==Willbreaker){handle=v;swords++;}});
  const V expected=Joint{palm.pos}.child({},palm.rotation).point({0,-.66f*Game::titan,-.12f*Game::titan});
  EXPECT(swords==1&&(expected-handle.pos).len()<.001f);
 }
 std::puts("PASS 3 receivers, splash, guard bypass, cooldowns, shield, super, 12th meteor, phase cap, 2400 sword anchors.");
}
