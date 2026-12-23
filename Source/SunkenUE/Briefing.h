#pragma once
#include "DiveSim.h"
namespace Dive {
inline const char* mission(const Game& g){
 if(g.stage==0){
  if(g.gate)return "穿过大门";
  if(g.room==0)return g.revealing()?"射击两颗水晶":"清除守卫";
  if(g.room==1)return g.relay()?"穿过青色印记":"清除追兵";
  return g.armored(0)?"击破红线两端的护卫":"击破重型守门者";
 }
 if(g.sailing()){
  if(g.moored())return "从船头中央走下舷梯";
  if(g.rampTime>0)return "已靠岸，正在放下舷梯";
  if(g.voyage<2.5f)return "登船完成，驶向对岸";
  if(g.round==2&&!g.ready())return "射击蓝色航道锁";
  if(g.left())return "清除拦截机";
  return "穿过光幕缺口";
 }
 if(g.needsPad())return g.onPad()?"在圈内停留":"踏入青色圆环";
 if(g.stage==1&&g.room==0&&g.crossed())return "从船尾中央登船";
 if(g.stage==1)return g.crossed()?"沿光桥前进":g.carrier()?"清空桥头守卫":g.room==2?"跳上移动桥墩":"沿金线走到桥头";
 if(g.pulseAt>0)return "起跳躲避星核脉冲";
 if(g.bare())return "攻击胸前星核";
 if(g.storm())return "抬头射击坠星";
 if(g.phase==0)return "击碎双臂封印";
 if(g.phase==1)return g.left()?"击破封印守卫":"穿过青色印记";
 return "击碎旋转星阵";
}
inline const char* transmission(int index){
 static const char* dialogue[]={
 "","领航员    /    气闸在反向运转。按 E 可以查看舰长日志。",
 "气闸已开启，沿着金线前进。","领航员    /    沿金线直走，在两个圆环内各停留 8 秒。",
 "阿特拉斯    /    打碎封印，斩断三条锁链。趁我还认得你。","阿特拉斯    /    星核连着裂口。快，向我开火！",
 "星核已暴露。","阿特拉斯    /    三百年了……终于有人听见了。",
 "阿特拉斯    /    这里终于安静了。你还在吗？","已返回安全平台。",
 "回路已连接。","锁链断裂。击败守卫，穿过场地上的青色印记。",
 "中继大厅    /    穿过三枚青色印记，清除追兵。","内闸    /    先摧毁向守门者输送能量的两架护卫。",
 "领航员    /    这是当年的撤离艇。看好光幕上的缺口。","站进青色圆环，停留 8 秒。离开后进度保留。",
 "共鸣已解锁，寻找带光环的水晶。","第一环已充满，移到右侧圆环再停留 8 秒。",
 "桥墩在移动。预判落点，抵达桥头后清除守卫。",
 "航道锁已击破，寻找下一枚。","阿特拉斯    /    它在夺回我的身体！摧毁旋转星阵！",
 "印记已回收。","回路已通，清除余下的追兵。",
 "星核收拢了，重新破解剩余封印。","击败桥头守卫，恢复最后一截光桥。",
 "领航员    /    第二队拦截机，注意光幕！","前方出现封锁。击破青色航道锁，清除拦截机。",
 "领航员    /    星冠崩解了！拦截十二枚坠星！",
 "领航员    /    已经靠岸。沿着船头的金线走，前面是移动桥墩。"};
 return dialogue[index];
}
}
