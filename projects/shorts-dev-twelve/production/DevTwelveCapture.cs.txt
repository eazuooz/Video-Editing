using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector2;
using O=UnityEngine.Object;
using UnityEngine.Rendering;

// Analytic, deterministic games. Coordinates in a 1000-unit teaching viewport.
public static class DevTwelveCapture {
 const string root="D:/YamyamProduction/shorts-dev-twelve/v1/work/";
 [Serializable] public class Shot {public int ep,i,start,count;public float t;}
 [Serializable] public class Job {public Shot[] shots;public bool pilot;}
 const int ink=0x101931,blue=0x20345a,teal=0x41ddc3,sea=0x217e94,leaf=0x58bf75,pine=0x1e745e,cream=0xfff2c7,white=0xfffaff,gold=0xffcb50,red=0xfc6269,pink=0xee71ab,wood=0xba6045,plum=0x693965,ice=0x8addec;
 static float u,t,elapsed,duration,x0,y0,s=1,va,vb;
 static int i,ep;
 static Color32 C(int c,int a=255)=>new Color32((byte)(c>>16),(byte)(c>>8),(byte)c,(byte)a);
 static void P(float x,float y){GL.Vertex3(x0+s*x,y0+s*y,0);}
 static void Q(float x,float y,float a,float b,float l,float m,float g,float h,int c,int alpha=255){
 GL.Color(C(c,alpha));P(x,y);P(a,b);P(l,m);P(x,y);P(l,m);P(g,h);}
 static void R(float x,float y,float w,float h,int c,int a=255)=>Q(x,y,x+w,y,x+w,y+h,x,y+h,c,a);
 static void D(float x,float y,float rx,float ry,int c,int a=255,int n=24){
 GL.Color(C(c,a));float h=x+rx,v=y;
 for(int j=1;j<=n;j++){float f=j*2*PI/n;P(x,y);P(h,v);h=x+rx*Cos(f);v=y+ry*Sin(f);P(h,v);}}
 static void L(float x,float y,float a,float b,float w,int c,int al=255){
 V d=new V(b-y,x-a).normalized*(w*.5f);
 Q(x-d.x,y-d.y,a-d.x,b-d.y,a+d.x,b+d.y,x+d.x,y+d.y,c,al);}
 static void Arrow(float x,float y,float a,float b,int col=gold,float w=10){
 V d=new V(a-x,b-y).normalized;L(x,y,a,b,w,col);
 L(a,b,a-3*w*d.x+2*w*d.y,b-3*w*d.y-2*w*d.x,w,col);
 L(a,b,a-3*w*d.x-2*w*d.y,b-3*w*d.y+2*w*d.x,w,col);}
 static void Box(float x,float y,float a,float b,int c,float w=6){
 R(x,y,a,w,c);R(x,y,w,b,c);R(x,y+b-w,a,w,c);R(x+a-w,y,w,b,c);}
 static float F(float x)=>x-Floor(x);
 static float E(float a)=>SmoothStep(0,1,Clamp01(a));
 static float bell(float a)=>Sin(Clamp01(a)*PI);
 static void grad(int a,int b){
 GL.Color(C(a));P(0,0);P(1000,0);GL.Color(C(b));P(1000,1000);GL.Color(C(a));P(0,0);GL.Color(C(b));P(1000,1000);P(0,1000);}
 static void sky(){
 grad(0x294879,0xa5e6ef);D(780,158,91,91,cream);
 for(int j=0;j<6;j++){float x=Repeat(239*j-t*12,1350)-200,y=88+79*(j%3);D(x,y,76,23,white,140);D(x+21,y-15,41,34,white,142);}
 for(int j=0;j<7;j++){float x=j*202-100;Q(x-250,680,x,310+110*Sin(j*4),x+270,680,x+100,750,0x40648a);}
 R(0,630,1000,400,sea);}
 static void star(float x,float y,float r,int c){
 for(int j=0;j<5;j++){float a=j*PI*.4f-PI*.5f;
 L(x,y,x+r*Cos(a),y+r*Sin(a),r*.58f,c);}D(x,y,r*.54f,r*.54f,c);}
 static void carrot(float x,float y,float a=1){
 for(int j=-1;j<=1;j++)L(x,y,x+a*20*j,y-a*(39-10*Abs(j)),10*a,leaf);
 Q(x-24*a,y-5*a,x+24*a,y-5*a,x+2*a,y+54*a,x-3*a,y+54*a,0xff9137);
 L(x-12*a,y+10*a,x+4*a,y+10*a,5*a,cream);}
 // feet are anchored at (x,y). Character types: bunny, penguin, hiker, mouse and guard bird.
 static void actor(float x,float y,float z,int kind=0,float step=1,int dir=1){
 float tx=x0,ty=y0,sc=s;x0+=s*x;y0+=s*y;s*=z;
 float run=Sin(t*15)*step,b=Abs(run)*9,sk=dir*10;
 int body=kind==1?0x283757:kind==2?gold:kind==3?0xa595cc:kind==4?red:white;
 D(0,2,62,12,ink,85);
 if(kind==3){L(-24,-38,-75,-18,8,pink);L(-75,-18,-94,-38+run*13,8,pink);}
 for(int j=-1;j<=1;j+=2){
 float a=j*(21+run*15);L(j*16,-45-b,a,-8-Max(j*run,0)*21,19,ink);
 D(a+dir*4,-9-Max(j*run,0)*21,21,10,kind==1?gold:ink);}
 if(kind==2){R(-59,-95-b,117,58,wood);Box(-59,-95-b,117,58,ink);}
 D(0,-66-b,46,51,ink);D(0,-66-b,41,47,body);
 if(kind==1)D(sk,-56-b,28,34,white);
 for(int j=-1;j<=1;j+=2){
 if(kind==0||kind==3){float h=kind==0?47:29;D(j*27-run*7,-145-b,h*.59f+7,h,ink);D(j*27-run*7,-145-b,h*.59f+2,h-5,body);D(j*27-run*7,-145-b,10,h*.64f,pink);}
 D(j*40,-62-b+run*14*j,13,21,ink);D(j*40,-62-b+run*14*j,10,17,body);}
 D(0,-109-b,53,46,ink);D(0,-109-b,48,41,body);
 if(kind==1||kind==2)D(sk,-102-b,38,32,cream);
 if(kind==2){R(-56,-146-b,112,22,pine);D(-10,-147-b,39,25,teal);}
 for(int j=-1;j<=1;j+=2){D(sk+j*16,-111-b,6,8,ink);D(sk+j*16+1,-114-b,2,2,white);D(sk+j*27,-96-b,6,4,pink);}
 D(sk*2,-96-b,kind==1||kind==4?15:6,6,kind==1||kind==4?gold:ink);
 if(kind==0||kind==2){R(-42,-77-b,84,13,kind==2?red:sea);L(-30,-72-b,-83,-75+run*13-b,13,kind==2?red:sea);}
 if(kind==2&&(ep==8||ep==4&&!(i>=1&&i<=3))){
 D(0,-109-b,49,42,0x7c4835);D(-4,-131-b,51,23,pine);D(-2,-146-b,42,25,teal);
 R(-43,-85-b,86,65,wood);Box(-43,-85-b,86,65,gold,5);R(-26,-66-b,52,9,cream);R(-6,-71-b,12,22,ink);}
 x0=tx;y0=ty;s=sc;}
 static void grass(){
 float x=80+850*u,jump=i>=10&&i<=13?300*bell((u-.19f)/.59f):0;
 if(i>=1&&i<=3){grad(blue,pine);float d=i==1?.05f:i==2?E(u*2):Exp(-u*4)*Cos(u*7);R(0,820,1000,180,0x133e3d);L(460,820,460,230,5,white,100);
 for(int h=0;h<30;h++){float a=h/30f,b=(h+1)/30f;L(460+330*d*a*a,820-a*560+120*d*d*a,460+330*d*b*b,820-b*560+120*d*d*b,52-40*a,teal);}
 D(460,820,24,24,gold);D(460+330*d,260+120*d*d,17,17,cream);
 if(i==2){D(300+330*d,380,175,96,cream);Arrow(530,180,730,180);}
 if(i==3)Arrow(670,154,474,154);va=d;return;}
 grad(0x133c45,0x245846);
 bool map=i>=6&&i!=13;int cols=i==14?44:28;
 for(int row=0;row<20;row++)for(int col=0;col<cols;col++){
 float a=1000f*(col+.5f)/cols,b=57+row*49,age=(x-a)/850,mag=Clamp01(1.65f*Exp(-Max(0,age)*4.5f)*Clamp01((age+.07f)*20)*Clamp01(1-Abs(b-515)/161));
 if(i>=12&&i<=13&&300*bell(((a-80)/850-.19f)/.59f)>80)mag=0;
 float dx=(b>515?1:-1)*mag;if(!map&&mag>.08f)R(a-530f/cols,b-49,1060f/cols,52,0x0b2c31,(int)(250*mag));
 if(map){R(a-480f/cols,b-42,960f/cols,46,sea,110);R(a-480f/cols,b-42,960f/cols,46,gold,(int)(240*mag));
 if(mag>.34f&&col%3==0&&row%2==0)Arrow(a-12,b-30,a+12,b-30+dx*20,cream,4);}
 if(!map||row%2==0)for(int g=-1;g<=1;g++){
 float seed=Sin(row*734+col*35+g*21),h=54+17*seed;
 L(a,b,a+g*13+5*Sin(seed+t*3)+dx*56,b-h*(1-.93f*mag),6+seed*2,mag>.52f?0x16817a:g==0?0xa6dd67:leaf);}
 if(row==12&&col==cols-1)actor(x,555-jump,1.05f);}
 if(i==4||i==5)for(int a=60;a<1000;a+=90)for(int b=110;b<900;b+=125){D(a,b,7,7,gold);Arrow(a,b,a+17,b-33,cream,4);}
 if(jump>15){D(x,552,54,12,ink,110);L(x,550,x,548-jump,4,gold);}
 va=x;vb=jump;}
 static void iceStep(){
 grad(blue,sea);
 bool early=i>=7&&i<=10;float time=Clamp(elapsed-Round(duration*60*.38f)/60,-.49f,.845f);
 if(i==5||i==6||i==9)time=Clamp((u-.38f)*.42f,-.15f,.22f);
 if(i==11&&u>.49f){early=true;time=(u-.71f)*2.6f;}
 for(int j=0;j<2;j++){float y=382+j*490;
 R(0,y+16,1000,90,ink);R(0,y,early?1000:380,48,ice);R(664,y,336,48,ice);
 R(0,y,early?1000:380,11,white);R(664,y,336,11,white);
 float x=380+640*time,dt=time-(early?0:(4f/60));
 bool ok=j==1&&Abs(early?-4:4)<=6;
 if(i==7||i==8)ok=false;float dy=early?(time<0?380*time:0):Max(0,time)*Max(0,time)*1000;
 if(ok&&dt>=0)dy=-176*bell(dt/.59f);
 if(!early&&dt>.59f&&ok)dy=0;
 if(early&&time<-.42f)dy=-159.6f;float press=early?-(4f/60):(4f/60);
 if(j==1)R(380+(early?-64:0),y+20,64,20,teal);
 R(90,y-317,795,8,white,115);
 R(380+640*press-4,y-346,9,55,gold);
 D(x,y-313,14,14,ice);
 D(80,y-313,32,32,Abs(time-press)<.105f?gold:ink);
 if(time>press&&time<press+.18f)Arrow(x,y-235,x,y-162,gold);
 if(dy<90)actor(x,y+dy,.72f,0,1);
 star(765,y-53,24,gold);}
 R(0,480,1000,11,ink);va=time;vb=early?-(4f/60):(4f/60);}
 static void dots(){
 grad(0x211642,0x714c8c);float x=170+660*(.5f-.5f*Cos(u*PI)),sz=i==1||i==2||i==8||i==9?46:24;
 D(x,450,345,345,pink,36);
 if(i==10)for(int j=70;j>0;j--)D(x,450,j*5,j*5,gold,8);
 else for(float a=10;a<1000;a+=sz)for(float b=160;b<788;b+=sz){
 float d=Clamp01(1-new V(a-(i==4||i==5?350:x),b-450).magnitude/405);
 if(d>.04f)D(a,b,sz*.59f*d,sz*.59f*d,gold,255,10);
 else if(i>=8&&i!=10){L(a-12,b+12,a+12,b-12,6,0xa887cc);if(Abs(a-x)>451)L(a-12,b-12,a+12,b+12,5,0xa887cc);}}
 L(x,0,x,90,9,ink);D(x,118,52,47,cream);R(x-48,69,96,37,plum);
 R(0,790,1000,210,ink);for(int j=0;j<14;j++)L(500+j*75-525,790,500+(j-7)*154,1000,3,pink);
 R(0,799,1000,10,teal);actor(x,832,1,2,.5f);R(x-90,830,180,12,red);D(x-59,851,13,13,ice);D(x+59,851,13,13,ice);va=x;}
 static void shelf(float x,float y,float w,float h,int a=255){
 R(x,y,w,h,wood,a);
 for(int j=0;j<5;j++){float by=y+h*(j+.05f)/5;
 R(x+8,by,w-16,h*.164f,ink,a);
 for(int k=0;k<7;k++){float bh=h*(.087f+.055f*Abs(Sin(32*k+13*j+8)));R(x+(k+.5f)*w/8,by+h*.164f-bh,w*.1f,bh,new[]{red,plum,teal,sea,gold}[(k+2*j)%5],a);}}}
 static void library(){
 grad(plum,blue);float x=456+70*Sin(4*u);
 if(i>=1&&i<=3){
 R(0,735,1000,265,wood);actor(220,735,1.5f,2,.15f);shelf(573,248,124,490);
 float px=i==1?840:i==2?840:840-355*E(u*2);
 L(px,439,221,570,9,cream);D(px,439,34,34,gold);L(572,379,572,570,14,red);
 if(i==3)Arrow(790,327,493,327);va=px;return;}
 Q(318,455,682,455,1000,1000,0,1000,0xde9f63);
 for(int j=1;j<10;j++)L(0,460+j*j*6,1000,460+j*j*6,4,wood);
 R(390,221,220,249,teal);R(416,249,168,218,ink);star(500,356,35,gold);
 shelf(-5,105,324,681);shelf(681,105,324,681);
 bool zoom=i==0||i==4;float a=zoom?(i==0?1+4*E(u*2):4.65f):1.5f;
 actor(x,720+210*(a-1)/4,a,2,.7f);
 if(!zoom){
 if(i<=8)shelf(267,141,472,711,i==8?83:255);
 if(i==6){D(x,555,89,84,gold);Box(x-75,605,150,103,gold,15);actor(x,720,1.5f,2,.7f);}
 if(i==7){Arrow(500,938,x,650);Box(267,141,472,711,red);}
 if(i>=9){
 float rad=i==9?110+120*u:247;
 for(int j=0;j<5;j++)for(int k=0;k<23;k++)for(int m=0;m<17;m++){
 float xx=279+k*20,yy=141+j*143+m*8;
 if(new V(xx-x,yy-554).sqrMagnitude<rad*rad)continue;
 R(xx-10,yy,20,10,m<2?wood:k%4==0?blue:k%4==1?plum:k%4==2?wood:sea);}
 for(int j=0;j<84;j++){float d=j*PI/42;D(x+rad*Cos(d),554+rad*Sin(d),4,4,gold);}
 }}va=a;}
 static void maze(){
 grad(ink,blue);for(int j=0;j<11;j++)for(int k=0;k<11;k++)D(100+80*k,100+80*j,3,3,ice,125);
 Box(50,110,900,813,sea,21);
 for(int a=0;a<2;a++)for(int b=0;b<2;b++){
 int x0=179+a*394,y0=232+b*381;R(x0,y0,248,177,sea);Box(x0,y0,248,177,ice);Box(x0+31,y0+29,186,119,blue,39);}
 bool patrol=i>=5&&i<=8&&i!=7;
 float q=u;float timer=1-u;
 if(i==0||i==1||i==10){patrol=u>.46f;q=patrol?(u-.46f)/.54f:u/.46f;timer=1-q;}
 if(i==4)patrol=false;
 float rx=660+60*Sin(PI*q),bx=patrol?Lerp(558,120,Clamp01(q*1.55f)):Lerp(110,558,q),by=patrol?528-350*E((q-.65f)*3):528;
 if(i==6){float a=q*4;bx=a<1?120+a*365:a<2?485:a<3?485-(a-2)*365:120;by=a<1?165:a<2?165+(a-1)*363:a<3?528:528-(a-3)*363;}
 if(i==8)rx=Lerp(712,454,E(u*1.7f));
 float gx=patrol?300:rx,gy=patrol?321:503;
 if(i>=2){D(gx,gy,58,58,gold);D(gx,gy,48,48,ink);for(int j=1;j<10;j++)D(Lerp(bx,gx,j*.1f),Lerp(by,gy,j*.1f),5,5,gold);}
 if(i!=8||rx>507)carrot(477,497,.6f);
 actor(rx,534,.62f,0,.65f,i==8?-1:1);actor(bx,by,.76f,4,1,patrol?-1:1);
 R(67,40,866,28,blue);R(67,40,timer*866,28,patrol?teal:red);
 if(i>=2)Arrow(bx,by-162,bx+(patrol?-95:95),by-162);
 va=bx;vb=rx;}
 static void farm(){
 grad(0x3b6e60,pine);float q=u;bool harvest=i<=1||i>=3&&i<=10;
 if(i==1||i==10)harvest=u<.48f;
 int mask=harvest?0xb6:0xbe;
 for(int j=0;j<8;j++){
 float x=95+210*(j%4),y=110+167*(j/4);
 R(x,y,176,144,wood);Box(x,y,176,144,0x8c4940,10);D(x+88,y+87,54,15,plum);
 if((mask&(1<<j))!=0)carrot(x+88,y+52,1.38f);
 R(103+j*100,490,82,78,(mask&(1<<j))!=0?teal:blue);
 digit((mask>>j)&1,126+j*100,497,1,(mask&(1<<j))!=0?ink:white);}
 if(i==0&&u<.6f)carrot(813,165-110*E(u*3),1.3f);
 R(820,402,137,70,0xe89848);Box(820,402,137,70,wood);if(harvest&&(i!=0||u>=.55f))carrot(883,404,.85f);
 if(i==4)Box(83,477,834,105,gold);
 if(i==2||i==3||i==4){int h=Min(7,(int)(u*8));Box(95+210*(h%4),110+167*(h/4),176,144,gold,8);Box(103+100*h,490,82,78,gold);}
 int slots=i==5||i==6?1:2;
 bool fail=i==0||i==1||i==5||i==6||i>=10;
 int progress=Min(fail?4:8,FloorToInt(11*u));
 if(i>=9||i==6)progress=fail?4:8;
 for(int j=0;j<slots;j++){int n=j==0&&slots==2?8:progress;
 float y=636+j*132;R(100,y,810,100,ink);Box(100,y,810,100,n<8?red:teal,6);
 for(int b=0;b<8;b++)R(126+b*88,y+20,72,60,b<n?(((j==0&&slots==2?0xbe:0xb6)>>b&1)==1?gold:sea):blue);
 if(n==8){L(834,y+51,851,y+69,11,leaf);L(851,y+69,886,y+24,11,leaf);}
 else if(fail&&n==4){L(834,y+24,886,y+76,10,red);L(834,y+76,886,y+24,10,red);}}
 if(i>=11||i==1&&u>.48f){Arrow(62,702,62,318);Box(96,632,818,108,teal);D(62,Lerp(702,318,u),14,14,gold);}
 if(i==0&&u>.63f)R(0,0,1000,1000,ink,156);va=mask;vb=progress;}
 static void digit(int n,float x,float y,float z,int c){
 int m=new[]{63,6,91,79,102,109,125,7,127,111}[n];
 for(int j=0;j<7;j++)if((m&(1<<j))!=0){
 bool h=j==0||j==3||j==6;
 R(x+(j==1||j==2?28:0)*z,y+(j==3?56:j==0||j==1||j==5?0:28)*z,(h?34:6)*z,(h?6:34)*z,c);}}
 static void boat(){
 sky();for(int j=0;j<37;j++){float x=Repeat(j*91-t*51,1120)-80;R(x,665+(j*77)%315,64,5,ice,128);}
 bool turn=i>=6&&i<=8,fly=i>=9;
 float x1=turn?496:307+389*u,y1=647,angle=turn?u*.95f:0;
 float ax=Cos(angle),ay=Sin(angle);
 Q(x1-290*ax,y1-290*ay,x1+290*ax,y1+290*ay,x1+214*ax-51*ay,y1+214*ay+108*ax,x1-240*ax-51*ay,y1-240*ay+108*ax,wood);
 L(x1-298*ax,y1-298*ay,x1+298*ax,y1+298*ay,28,gold);
 D(x1,y1,14,14,ink);
 float px=turn?x1+180*(i==8?ax:1):i<=3?278:x1-40;
 float py=turn?y1+180*(i==8?ay:0):y1;
 if(i<=3)py+=Max(0,x1-575)*1.35f;
 if(fly)py-=254*bell((u-.17f)/.65f);
 if(i>=2){D(x1+(turn?180*ax:-40),y1+(turn?180*ay:0),20,15,teal);if(turn){L(x1,y1,x1+ax*180,y1+ay*180,10,red);L(x1,y1,x1+180,y1,6,cream);}}
 if(i==3)Arrow(px+57,py-89,px+57,py+19,red);
 if(i==4||i==5||fly)Arrow(x1-120,220,x1+125,220);
 actor(px,py-12,1.25f,1,.1f);
 if(i<=3&&px<x1-300){Arrow(px,py+42,px,py+155,red);}
 va=px;vb=py;}
 static void door(){
 bool wide=i>=3;float wd=wide?254:147;
 float x=564,y=833-481*u,top=i>=9?90:280;sky();
 R(0,363,1000,700,0xd69161);Q(431,340,569,340,839,1000,161,1000,cream);
 if(i==5||i==6){
 R(0,0,1000,1000,blue);R(0,481,500-wd,80,wood);R(500+wd,481,500-wd,80,wood);
 L(564,936,564,82,6,teal);D(x,y,103,103,teal);D(x,y,95,95,ink);actor(x,y+50,.74f,2);va=wd;return;}
 star(500,203,56+6*Sin(6*t),gold);D(500,203,27,27,red);
 for(int j=0;j<2;j++){
 float left=j==0?0:500+wd;R(left,0,500-wd,660,wood);
 for(int a=0;a<7;a++)R(left,a*94,500-wd,8,plum);
 R(j==0?460-wd:500+wd,top,40,660-top,0x6c3e41);}
 R(0,0,1000,top,wood);R(0,top-20,1000,20,plum);
 L(564,940,564,331,6,teal);
 float z=1.91f-.48f*u;if(!wide)y=Max(y,675);
 actor(x,y,z,2,1);
 if(!wide&&u>.36f)D(645,624,22,22,red);
 if(i>=8)Arrow(225,345,225,top,cream);
 va=wd;vb=y;}
 static void piano(){
 grad(0x37264d,0xb2676d);D(764,193,105,105,cream);R(0,542,1000,135,wood);
 for(int j=0;j<20;j++)R(j*54,547,5,130,plum);
 bool busy=i==1||i==5||i==8||i==10&&Floor(elapsed)>=Ceil(duration*.5f);
 float x=i==0?120+500*u:busy?650-540*u:615+Sin(t*3)*29;
 actor(x,551,1.08f,3,busy?1:.3f,busy?-1:1);
 float a=busy?x-53:690;
 D(a,480,49,49,0xeb9545);for(int j=0;j<6;j++)D(a+30*Sin(j*71),480+31*Cos(j*21),7,7,plum);
 if(i==9){R(445,338,324,233,wood);Box(445,338,324,233,gold);D(620,516,42,59,ink);}
 int ticks=busy?8:4;
 float p=F(t);int note=FloorToInt((p+.0001f)*ticks)%ticks;int keyIndex=new[]{0,2,4,7,6,4,2,1}[busy?note:note*2];
 for(int j=0;j<8;j++){
 R(83+j*105,722,97,204,j==keyIndex?gold:cream);
 if(j!=2&&j!=6&&j<7)R(154+j*105,722,54,117,ink);}
 R(83,648,840,46,blue);for(int j=0;j<ticks;j++)R(83+j*840/ticks,648,840/ticks-7,46,j==note?gold:teal);
 R(83+835*p,637,6,67,white);va=note;vb=ticks;}
 static void depth(){
 grad(blue,sea);float q=Sin(u*PI*2);
 if(i==1||i>=3&&i<=6||i==8||i==9){
 float x=579+7*q,step=i==9?26:i==8?Lerp(148,26,E(2*u)):148;
 if(i==1){R(50,628,907,135,pine);R(246,581,515,38,cream);Arrow(117,421,117,598);return;}
 for(int j=0;j<3;j++){float y=280+j*213;R(74,y,865,7,ice);
 float gap=j==2?step:j==1?51:23;
 for(int h=-60;h<60;h++){float a=586+h*gap;if(a>83&&a<927)R(a,y-14,5,32,ice);}
 for(int l=0;l<2;l++){float a=x+56*l-25,b=586+Round((a-586)/gap)*gap;
 L(a,y-105+l*38,b,y,7,l==0?gold:white);D(a,y-105+l*38,18,18,l==0?gold:white);D(b,y,11,11,l==0?gold:white);}
 }va=step;return;}
 for(int j=0;j<28;j++){float a=j/28f,b=(j+1)/28f,y=164+830*a*a;
 R(0,y,1000,830*(b*b-a*a)+1,j%2==0?pine:leaf);}
 for(int j=0;j<240;j++){
 float v=j/240f,y=174+800*v;
 float w=30+110*v,x=508+q*(85+55*v);
 float d=1/(1+18*(1-v));
 float stripe=d+(i==10?0:.004f)+.003f*Sin(j*3.28f+q*18),floor=d+.003f*Cos(j*2.78f+q*16);
 float bias=i>=11?.031f:0;
 if(Floor((stripe+bias)*60)>Floor(floor*60)||v>.67f&&i!=10)R(x-w*.5f,y,w,4.5f,cream);}
 if(i==2)Box(395,326,218,201,gold,8);
 if(i==11)Arrow(234,566,394,566);va=q;}
 static void hill(){
 sky();float z=i==0?u*2:-u*1.4f;
 if(i>=1&&i<=8){grad(ink,blue);float baseY=339;
 for(int j=0;j<12;j++)R(94+73*j,93,3,807,blue);
 L(98,baseY,935,baseY,5,ice);
 float factor=i<=3?0:i<=6?E(u*2):1;
 for(int j=0;j<=3;j++){
 float x=158+224*j,y=baseY+(i>=4&&i<=6&&j>i-3?0:(i<=6&&j<i-3?1:factor)*52*j*j);
 if(j>0){D(x,baseY,12,12,ice);if(y>baseY)Arrow(x,baseY,x,y,teal,7);digit(j,x-16,211,1,cream);}
 D(x,y,20,20,gold);if(j>0&&i>=7)L(x-224,baseY+factor*52*(j-1)*(j-1),x,y,11,gold);}
 actor(158,baseY-6,.88f,2,.45f);va=factor;return;}
 float bend=1;
 if(i==0)z=u*3.6f;
 for(int j=120;j>=0;j--){
 float a=j/12f,d=1/(1+.32f*a),y=167+793*d-12*a*a*bend,w=456*d;
 if(y<194)continue;
 R(0,y,1000,28,j%12<6?leaf:0x68c778);R(500-w*.58f,y,1.16f*w,26,0xe8bb81);}
 for(int j=9;j>=1;j--){
 float a=j+z,d=1/(1+.32f*a),y=167+793*d-(i==9?0:12*a*a*bend),x=500+((j%2)*2-1)*520*d;
 if(y>1100)continue;
 float topLimit=194;
 if(y<topLimit){float drop=topLimit-y;if(drop>405*d)continue;y=topLimit;
 if(j%3==0){float l=Max(0,236*d-drop);R(x-154*d,y-l,308*d,l,cream);
 float h=Max(0,394*d-drop-l);Q(x-193*d*Min(1,h/(158*d)),y-l,x,y-h-l,x+193*d*Min(1,h/(158*d)),y-l,x,y-l,red);}
 else {float h=Max(0,370*d-drop);D(x,y-h*.5f,Min(100*d,h),h*.5f,pine);}
 continue;}
 if(j%3==0){R(x-154*d,y-236*d,308*d,236*d,cream);
 Q(x-193*d,y-236*d,x,y-394*d,x+193*d,y-236*d,x,y-236*d,red);
 R(x-45*d,y-133*d,90*d,133*d,wood);R(x+73*d,y-327*d,12*d,154*d,white);R(x+85*d,y-327*d,72*d,43*d,red);}
 else{R(x-18*d,y-210*d,36*d,210*d,wood);D(x,y-227*d,110*d,142*d,pine);D(x-29*d,y-263*d,73*d,88*d,leaf);}}
 actor(500,862,1.12f,2);va=z;}
 static void bag(){
 grad(ink,blue);R(76,116,848,748,0x16203e);
 bool smooth=i>=9;float offset=(i<5?0:i<=6?E(u*1.65f):i<=8?1:2*u);
 for(int j=0;j<8;j++){
 float y=130+(j-offset)*179;
 if(y< -55||y>873)continue;
 for(int k=0;k<5;k++){
 float x=94+164*k;int id=j*5+k,slots=smooth?25:20;
 R(x,y,151,162,blue);Box(x,y,151,162,id%slots==0&&i>=5?gold:sea,id%slots==0?10:4);
 if(i!=3){
 switch((id+id/20)%4){case 0:star(x+74,y+76,46,gold);break;case 1:carrot(x+74,y+67,.87f);break;case 2:D(x+74,y+74,38,38,plum);D(x+66,y+65,25,25,pink);break;default:Q(x+75,y+23,x+115,y+72,x+75,y+122,x+35,y+72,teal);break;}}
 digit(id/10,x+91,y+119,.52f,cream);digit(id%10,x+114,y+119,.52f,cream);}
 }
 R(0,0,1000,128,ink);R(0,846,1000,154,ink);if(i==1||i==2||i==3||i==11){int r=Min(19,(int)(20*u));Box(94+164*(r%5),130+179*(r/5),151,162,teal,7);}
 for(int j=0;j<5;j++)digit(j==0?1:0,365+j*56,28,1,cream);
 if(i==7||i==8)Arrow(39,154,39,767);
 if(i==4){L(167,312,167,364,7,gold);D(167,386,35,35,gold);digit(0,156,365,.65f,ink);}va=offset;vb=smooth?25:20;}
 static void draw(){
 x0=y0=va=vb=0;s=1;
 switch(ep){case 1:grass();break;case 2:iceStep();break;case 3:dots();break;case 4:library();break;case 5:maze();break;case 6:farm();break;case 7:boat();break;case 8:door();break;case 9:piano();break;case 10:depth();break;case 11:hill();break;case 12:bag();break;}}
 public static void Run(){
 var job=JsonUtility.FromJson<Job>(File.ReadAllText(root+"job.json"));
 var folder=root+(job.pilot?"pilot3/":"capture/");Directory.CreateDirectory(folder);
 if(File.Exists(folder+"done.txt"))throw new Exception("Completed job exists");
 EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
 var mat=new Material(Shader.Find("Hidden/Internal-Colored"));
 mat.SetInt("_SrcBlend",(int)BlendMode.SrcAlpha);mat.SetInt("_DstBlend",(int)BlendMode.OneMinusSrcAlpha);
 mat.SetInt("_Cull",(int)CullMode.Off);mat.SetInt("_ZWrite",0);mat.SetInt("_ZTest",(int)CompareFunction.Always);
 var rt=new RenderTexture(1080,1080,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);rt.Create();
 var tex=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
 var prior=RenderTexture.active;bool saved=GL.sRGBWrite;
 int frames=0;
 using(var log=new StreamWriter(folder+"trace.csv")){
 log.WriteLine("episode,cue,frame,phase,time,a,b");
 foreach(var shot in job.shots){
 ep=shot.ep;i=shot.i;
 for(int j=job.pilot?shot.count/2:0;j<shot.count;j+=job.pilot?shot.count:1){
 int f=shot.start+j;t=f/60f;u=j/(float)shot.count;elapsed=j/60f;duration=shot.count/60f;
 RenderTexture.active=rt;GL.sRGBWrite=false;GL.Clear(true,true,Color.black);
 GL.PushMatrix();GL.LoadPixelMatrix(0,1000,1000,0);
 if(!mat.SetPass(0))throw new Exception("Missing shader pass");
 GL.Begin(GL.TRIANGLES);draw();GL.End();GL.PopMatrix();
 tex.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
 File.WriteAllBytes(folder+ep+"-"+f.ToString("D5")+".jpg",tex.EncodeToJPG(95));
 log.WriteLine(FormattableString.Invariant($"{ep},{i},{f},{u:F6},{t:F6},{va:F5},{vb:F5}"));frames++;}
 log.Flush();}
 }
 GL.sRGBWrite=saved;RenderTexture.active=prior;rt.Release();O.DestroyImmediate(tex);O.DestroyImmediate(rt);O.DestroyImmediate(mat);
 File.WriteAllText(folder+"done.txt",Application.unityVersion+" "+frames+" frames");
 }
}
