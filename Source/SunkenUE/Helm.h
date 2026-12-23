#pragma once
namespace Dive {
struct Preferences {
 int scale=100,shadow=3,cap=0,sense=15;
 bool sync=false,rate=false;
 static constexpr int limits[]={0,60,90,120,144,165,240};
 static int bound(int n,int lo,int hi){return n<lo?lo:n>hi?hi:n;}
 void change(int row,int dir){
  switch(row){
   case 0:scale=bound(scale+dir*5,60,100);break;
   case 1:shadow=bound(shadow+dir,0,4);break;
   case 2:{
    int n=0;
    while(n<6&&limits[n]<cap)++n;
    cap=limits[(n+7+dir)%7];break;
   }
   case 3:sync=!sync;break;
   case 4:sense=bound(sense+dir,2,40);break;
   case 5:rate=!rate;break;
  }
 }
};
struct Helm {
 Preferences draft;
 bool options=false;
 int item=0,row=0;
 float time=0;
 void move(int step){
  if(options)row=(row+6+step)%6;
  else item=(item+4+step)%4;
 }
 void open(Preferences live){draft=live;options=true;row=0;}
 void back(){options=false;item=0;row=0;}
 // Shared pixel geometry for the canvas and pointer, including letterboxed aspect ratios.
 struct Layout {
  float left,top,u;
  Layout(float w,float h,bool panel):left(w*.071f),top(h*(panel?.238f:.466f)),u(w/1600.f<h/900.f?w/1600.f:h/900.f){}
  int hit(float x,float y,bool panel)const{
   if(u<=0)return -1;
   x=(x-left)/u;y=(y-top)/u;
   if(x<0||y<0)return -1;
   if(panel&&y>=456&&y<511&&x<596)return x<205?6:x<401?7:8;
   int stride=panel?62:69;
   int idx=int(y/stride);
   return x<(panel?596:448)&&idx<(panel?6:4)&&y-idx*stride<stride-6?idx:-1;
  }
 };
};
}
