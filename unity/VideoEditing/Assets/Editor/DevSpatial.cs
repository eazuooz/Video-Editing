using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using O=UnityEngine.Object;
using UnityEngine.Rendering;
public class DevSpatial {
 [Serializable] public class Shot {public int ep,i,start,count,offset,span,part;}
 [Serializable] public class Job {public Shot[] shots;public bool pilot;public string dest;}
 const string root="D:/YamyamProduction/shorts-dev-twelve/v3/work/";
 const int ink=0x152241,dusk=0x334967,blue=0x3781ca,teal=0x51edd0,sea=0x1d8999,leaf=0x88cf66,pine=0x207762,cream=0xffeaba,white=0xfffaff,gold=0xffc74d,red=0xff604d,pink=0xfc72aa,wood=0xb96348,plum=0x6e4699,ice=0x8addec;
 static V U=V.up,F=V.forward,R=V.right,zero=V.zero,eye;
 static float t,u,p,h,stageDuration; static int ep,s,l;
 static float E(float v)=>SmoothStep(0,1,v);
 static float T(float v)=>.5f-.5f*Cos(v*PI*2);
 static float H(int k)=>Mathf.Repeat(Sin(k*38.732f)*13232.53f,1);
 static Color32 C(int c,float light=1,byte a=255)=>new Color32((byte)Min(255,(c>>16)*light),(byte)Min(255,((c>>8)&255)*light),(byte)Min(255,(c&255)*light),a);
 static void Cam(V pos,V focus,float fov=38){
  eye=pos;GL.LoadProjectionMatrix(Matrix4x4.Perspective(fov,1,.06f,150));
  GL.modelview=Matrix4x4.Scale(new V(1,1,-1))*Matrix4x4.TRS(eye,Quaternion.LookRotation(focus-pos),V.one).inverse;
  GL.Begin(GL.TRIANGLES);
 }
 static void Look(float x,float y,float z,float high=1,float target=0,float depth=0){
  Cam(new V(x+.22f*Sin(t*.88f),y+.12f*Cos(t*.77f),z),new V(target,high,depth));
 }
 static void Q(V a,V b,V c,V d,int col,float li=1,byte alpha=255){
  GL.Color(C(col,li,alpha));GL.Vertex(a);GL.Vertex(b);GL.Vertex(c);GL.Vertex(c);GL.Vertex(d);GL.Vertex(a);
 }
 static void Brick(V a,V x,V y,V z,int col,byte alpha=255){
  V b=a+x,c=b+z,d=a+z;
  Q(b,c,c+y,b+y,col,.67f,alpha);Q(d,a,a+y,d+y,col,.86f,alpha);
  Q(a,b,b+y,a+y,col,.92f,alpha);Q(c,d,d+y,c+y,col,.71f,alpha);
  Q(a,d,c,b,col,.54f,alpha);Q(a+y,b+y,c+y,d+y,col,1.08f,alpha);
 }
 static void Box(V a,float w,float ht,float d,int col,byte alpha=255){
  Brick(a-new V(w,0,d)*.5f,R*w,U*ht,F*d,col,alpha);
 }
 static void Rod(V a,V b,float thick,int col){
  V v=b-a;V r=V.Cross(v,Abs(v.normalized.y)>.97f?F:U).normalized*thick;
  V z=V.Cross(r,v).normalized*thick;Brick(a-(r+z)/2,r,v,z,col);
 }
 static V Circ(float a)=>new V(Cos(a),0,Sin(a));
 static void Cone(V at,float r1,float r2,float height,int color,int n=9,byte a=255){
  V prev=R;
  for(int j=1;j<=n;j++){
   V b=Circ(PI*2*j/n);V end=at+U*height;
   Q(at+prev*r1,at+b*r1,end+b*r2,end+prev*r2,color,.83f-.16f*b.x-.12f*b.z,a);
   if(r2>0)Q(end,end+b*r2,end+prev*r2,end,color,1.1f,a);
   prev=b;
  }
 }
 static void Dot(V m,float r,int col){Cone(m-U*r,0,r,r,col,8);Cone(m,r,.6f*r,r*.85f,col,8);}
 static void Shadow(V m,float r){Cone(m+.012f*U,r,r,.008f,ink,12,88);}
 static void Ring(V m,float r,float w,int col){
  V a=R;for(int j=1;j<=44;j++){V b=Circ(PI*2*j/44);Q(m+a*r,m+b*r,m+b*(r+w),m+a*(r+w),col,1.13f);a=b;}
 }
 static void Flag(V a,int col){
  Rod(a+U*.1f,a+U*1.15f,.07f,col);Dot(a+U*1.22f,.14f,col);
  Ring(a+U*.05f,.3f+.13f*T(t),.055f,col);
 }
 static void Arrow(V a,V b,int col,float r=.09f){
  V dir=(b-a).normalized;V side=V.Cross(dir,F).normalized;if(side.magnitude<.1f)side=R;
  Rod(a,b,r,col);Rod(b,b-3*dir*r+side*2*r,r,col);Rod(b,b-3*dir*r-side*2*r,r,col);
 }
 static void Tile(float w,float d,int col=dusk){
  Box(-U*.49f,w,.48f,d,ink);Box(-U*.17f,w+.05f,.18f,d+.05f,col);
  Box(-U*.34f,w+.02f,.043f,d+.02f,sea);
 }
 static void Tree(V x,float a){
  Shadow(x,a*.46f);Cone(x,.115f*a,.08f*a,a*.91f,wood,7);
  Cone(x+U*.48f*a,.56f*a,.1f*a,.86f*a,pine,7);Cone(x+U*.91f*a,.43f*a,0,.91f*a,leaf,7);
 }
 static void House(V m,float r){
  Box(m,1.33f*r,.97f*r,1.15f*r,cream);Box(m-.59f*F*r,.39f*r,.63f*r,.08f*r,wood);
  for(int j=-1;j<=1;j+=2)Box(m+new V(j*.436f,.36f,-.585f)*r,.24f*r,.35f*r,.09f*r,blue);
  Cone(m+U*.96f*r,1.24f*r,.10f*r,.76f*r,red,8);Box(m+new V(.44f,1,0)*r,.18f*r,.62f*r,.18f*r,wood);
 }
 // The diver and the deckhand share an articulated rig. m is the sole plane.
 static void Actor(V m,float a,float walk=0,float yaw=0,int color=gold,bool bird=false){
  V side=Circ(yaw),back=Circ(yaw+PI/2);
  float swing=walk*Sin(t*9),lift=.044f*Abs(swing);V mid=m+U*(.56f+lift)*a;
  for(int j=-1;j<=1;j+=2){
   V foot=m+(.135f*side*j+back*(j*swing*.23f)+U*(.07f+Max(0,j*Cos(t*9))*.14f*walk))*a;
   Rod(mid+j*.11f*side*a,foot,.148f*a,ink);Box(foot-.05f*U*a,.19f*a,.125f*a,.246f*a,bird?gold:wood);
   Rod(mid+(.27f*U+side*j*.246f)*a,mid+(side*j*.326f-U*.047f-back*(.064f+j*swing*.27f))*a,.132f*a,bird?ink:color);
  }
  Cone(mid-.15f*U*a,.291f*a,.26f*a,.51f*a,bird?ink:color,10);
  V head=mid+.55f*U*a;
  Dot(head,.35f*a,bird?ink:cream);
  if(bird){Dot(mid-.108f*back*a,.246f*a,white);Dot(head-.24f*back*a,.22f*a,white);Dot(head-.439f*back*a-.045f*U*a,.09f*a,gold);}
  else{
   Cone(head+.08f*U*a,.388f*a,.265f*a,.238f*a,color);Cone(head+.046f*U*a,.427f*a,.433f*a,.058f*a,ink);
   Box(mid+.23f*back*a-.082f*U*a,.42f*a,.448f*a,.26f*a,red);
   Cone(mid+.255f*U*a,.318f*a,.318f*a,.096f*a,teal);
  }
  for(int j=-1;j<=1;j+=2)Dot(head+(.13f*j*side-back*(bird?.391f:.313f))*a,.044f*a,ink);
 }
 static void Field(){
  bool close=s<=2,split=s==7;
  if(close)Cam(new V(1.27f,1.51f,-4.56f),new V(0,1.14f,0));else Look(.57f,7.75f,-8.12f,.95f);
  Tile(6.6f,4.8f,pine);
  for(int j=0;j<7;j++)Tree(new V(-3+j,0,2.3f),.6f+.7f*H(j));
  float phase=Repeat(h/(close?3.3f:4.25f),1);
  float x=Lerp(-2.85f,2.85f,phase);if(close)x=Lerp(-.98f,.98f,T(h/4));
  float y=s==5||s==6?1.38f*Sin(PI*Clamp01((x+2)/3.5f)):0;
  for(int j=0;j<(close?1:split?2:1);j++){
   float anchor=split?3.15f*j-1.575f:0;
   float xx=split?x*.45f+anchor:x;
   for(int a=0;a<(close?1:36);a++)for(int b=0;b<(close?1:25);b++){
    int id=a*31+b;
    float gx=close?0:anchor+((a+.4f*H(id))/36-.5f)*(split?3:6.4f);
    float gz=close?-.22f:((b+.7f*H(id+1))/25-.5f)*4.4f;
    float ht=close?1.56f:.36f+.39f*H(id+4);if(s==3)ht*=l==0?.05f:.22f;else if(s==4&&l==0)ht*=.54f;
    float d=(xx-gx)*(split?2:1),r=Abs(gz);
    float force=Clamp01((.78f-r)*2)*Clamp01((d+.56f)*2.3f)*Exp(-Max(0,d-.19f)*1.2f);
    if(split&&j==0){
     // Solve each tip as a damped spring after contact. The right plot samples a shared grid.
     float v=0,f=0;
     for(int step=18;step>=0;step--){float delta=d-step*.079f;
      float goal=Clamp01((.78f-r)*2)*Clamp01(1-Abs(delta)*1.85f);
      v=.65f*v+.155f*(goal-f);f+=v;}
     force=Clamp01(f);
    }
    if(!close&&s>=3&&(!split||j==1)){
      float gu=Round(gx*5)/5,gv=Round(gz*5)/5;
      float dist=(xx-gu)*(split?2:1);
      force=Clamp01((.82f-Abs(gv))*2)*Clamp01((dist+.56f)*2.3f)*Exp(-Max(0,dist-.19f)*1.53f);
    }
    if(close)force=Clamp01(1-Abs(x)*1.7f);
    if(s==6&&1.38f*Sin(PI*Clamp01((gx+2)/3.5f))>ht)force=0;
    if((s==3||s==4||split&&j==1)&&a%2==0&&b%2==0)Box(new V(gx,.026f,gz),split?.16f:.33f,.026f,.32f,force>.16f?red:sea);
    V root=new V(gx,.08f,gz);
    V move=(R*.64f+F*.49f*Sign(gz))*force*ht+R*(.05f*Sin(t*2+gz));
    V c=root+move*.27f+U*ht*(.56f-.21f*force);
    V tip=root+move+U*ht*(1-.66f*force);float w=close?.125f:.051f;
    if(s==3&&l==0)continue;
    Q(root-w*R,root+w*R,c+w*R,c-w*R,force>.24f?red:0x529446);
    Q(c-w*R,c+w*R,tip,tip,force>.24f?gold:(id%4==0?cream:0x9ed368));
    if(close){Dot(tip,.075f,gold);if(s==2&&force>.1f)Arrow(tip+U*.1f,root+U*1.8f,red,.053f);}
   }
   V m=new V(xx,.04f,0);Shadow(m,.42f);Actor(m+y*U,close?1.24f:1.09f,1,1.55f);
   if(close||s==6)for(int i=0;i<8;i++)Ring(m+(y+.2f+i*.21f)*U,.41f,.038f,ice);
   if(s==6&&y>.25f)Rod(m,m+U*y,.053f,gold);
  }
 }
 static void Jump(){
  Look(.32f,3.55f,-9.86f,.96f);
  float a=(Floor(Repeat(h,3.5f)*60))/210f;
  if(s==4){
   Tile(5.5f,3);Actor(new V(-1.58f,0,0),1.4f,1,.78f);
   for(int j=0;j<3;j++){
    float e=Clamp01((a*3.5f-j)*2);
    Box(new V(-.49f+j*1.24f,.49f,0),.98f,.27f+e*.84f,1,e>0?teal:dusk);
    if(e>0)Dot(new V(-.49f+j*1.24f,1.84f,0),.157f,gold);
   }return;
  }
  int n=s==3?1:2;
  for(int j=0;j<n;j++){
   float yy=s==3?.36f:1.52f-j*2.28f;
   for(int i=0;i<2;i++){
    float x=i==0?-1.76f:1.99f;
    Box(new V(x,yy-.53f,0),2.46f,.48f,1.65f,blue);Box(new V(x,yy-.08f,0),2.5f,.12f,1.74f,ice);
   }
   float dx=-2.68f+5.35f*a;float q=Clamp01((a-.43333f)/.325f);
   bool fall=s==3?false:j==0;
   float dy=fall?-2.26f*Pow(Clamp01((a-.40187f)*4.9f),2):.99f*Sin(PI*q);
   if(s==3){dy=1.36f*Pow(Clamp01((.43333f-a)*3),2)+Sin(PI*q)*1.24f;}
   if(fall&&dy<-1.4f){for(int part=-1;part<=1;part+=2)Rod(new V(-.59f,yy+.22f*part,.17f),new V(-.12f,yy-.22f*part,.17f),.084f,red);continue;}
   if(!fall&&a>.4f&&a<.78f)for(int i=0;i<16;i++)Dot(new V(-.36f+1.74f*i/16,yy+.065f+(s==3?1.24f:.99f)*Sin(PI*i/16),.12f),.033f,teal);
   V foot=new V(dx,yy+dy+.06f,0);
   Actor(foot,.68f,1,1.08f,j==0&&s!=3?red:gold);
   if(a>(s==3?.4f:.43333f)&&a<.59f)Ring(foot,.39f,.081f,fall?red:teal);
  }
 }
 static void Comic(){
  float x=(s==1?.83f:1.82f)*Sin(1.58f*h);float z=s==1?Lerp(-7,-3.8f,E(p*1.8f)):-7.2f;
  Cam(new V(s>=6?1.8f:1.16f,2.75f,z),new V(0,1.91f,0));
  Tile(7,3,plum);
  Box(F*.237f,6,.0f+3.85f,.38f,0x512e64);
  for(int j=-1;j<=1;j+=2){Box(R*(j*2.78f),.21f,4,.41f,blue);Box(R*(j*2.55f),.065f,3.87f,.2f,teal);}
  bool smooth=s==4||s==6;
  float e=s==2?0:x;
  for(int a=0;a<36;a++)for(int b=0;b<25;b++){
   V m=new V((a-17.5f)*.146f,.16f+b*.143f,.034f);
   float dist=(m-new V(e,2,.028f)).magnitude;
   float pulse=Clamp01(1.14f-dist*.514f);
   if(smooth){
    Color32 c=Color.Lerp(new Color32(90,52,116,255),new Color32(255,202,119,255),pulse);
    Q(m,m+.147f*R,m+.147f*R+.144f*U,m+.144f*U,(c.r<<16)+(c.g<<8)+c.b);
   }else if(pulse>.035f){
    float r=.088f*pulse;
    for(int j=0;j<9;j++){
     V i=Circ(2*PI*j/9),v=Circ(2*PI*(j+1)/9);
     Q(m,m+new V(i.x,i.z,0)*r,m+new V(v.x,v.z,0)*r,m,cream);
    }
   }else if(s!=1){
    Rod(m-.061f*(U+R),m+.061f*(U+R),.018f,ink);
    if(dist>2.88f)Rod(m-.06f*(U-R),m+.06f*(U-R),.017f,ink);
   }
  }
  V light=new V(x,2,-.34f);Rod(light,new V(x,4.22f,-.34f),.048f,ink);
  Dot(light,.196f,white);Cone(light+U*.048f,.316f,.117f,.276f,red);
  if(s!=1){Box(new V(-1.58f,0,-.83f),.85f,.75f,.66f,wood);Dot(new V(-1.58f,.98f,-.83f),.236f,teal);}
 }
 static void Shelf(V m,byte a){
  for(int j=-1;j<=1;j+=2)Box(m+R*j*1.47f,.15f,2.64f,.43f,wood,a);
  Box(m+F*.21f,2.98f,2.55f,.084f,plum,a);
  for(int k=0;k<4;k++){
   Box(m+U*k*.65f,3.08f,.111f,.51f,wood,a);
   for(int i=0;i<11;i++){
    V tile=m+R*(i-5)*.246f+U*(k*.65f+.112f)-F*.029f;
    float z=H(i+13*k);
    Box(tile,.207f,.28f+.236f*z,.34f,z<.25f?red:z<.5f?ice:z<.75f?blue:cream,a);
   }
  }
  Box(m+2.55f*U,3.12f,.12f,.5f,wood,a);
 }
 static void Wall(){
  float x=.75f*Sin(t*1.23f);
  bool side=s==1&&l<2||s==3&&l==0;
  if(side)Look(7.1f,6.6f,-5.4f,.72f,0,-.08f);
  else if(s==1)Cam(new V(0,1.57f,-.76f),new V(x*.45f,1.12f,1.2f));
  else Look(.31f,2.6f,-6.91f,1.18f,0,-.16f);
  Tile(7,7,sea);Box(F*2.2f,1.75f,.036f,3f,cream);
  V m=new V(x,.06f,1.25f);
  Box(F*3.25f,1.5f,2.6f,.22f,ink);Box(F*3.19f,1.16f,2.4f,.25f,teal);
  Shadow(m,.49f);Actor(m,1.23f,.7f,PI);
  if(side){
   V camera=F*(s==1&&l==1?-.46f:-2.92f)+1.42f*U;
   Box(camera,.64f,.51f,.56f,ink);Dot(camera+U*.27f+.31f*F,.136f,gold);
   Rod(camera+.25f*U,m+.91f*U,.074f,red);
  }
  V center=-F*.99f;
  if(s==2&&l>=1){
   Shelf(center,255);
   // See-through illustration: only the occluded silhouette is projected onto the shelf.
   V pos=new V(x*.69f,.392f,-1.45f);Actor(pos,.88f,.7f,PI,teal);Ring(pos,.36f,.038f,white);
  }else if(s==4&&l>0){
   for(int i=-15;i<=15;i++)for(int j=0;j<26;j++){
    V d=new V(i*.101f,.102f*j,-.998f);float r=Vector2.Distance(new Vector2(x*.69f,1.15f),new Vector2(d.x,d.y));
    if(r>1.006f+(l>=3?(H(i+j*21)-.5f)*.34f:0))Box(d,.102f,.105f,.35f,j%6==0?wood:(i%3==0?blue:plum));
   }
  }else if(s!=3||l<2)Shelf(center,(byte)(s==3&&l==1?39:255));
 }
 static void Maze(){
  Look(.11f,11.23f,-4.5f,.57f);
  Tile(7.4f,5.78f,ink);
  for(int a=-1;a<=1;a+=2){
   Box(new V(0,0,a*2.47f),6.74f,.48f,.18f,blue);
   Box(new V(a*3.26f,0,0),.18f,.48f,4.86f,blue);
   Box(new V(a*1.78f,0,1.26f),1.06f,.39f,.51f,sea);
   Box(new V(a*1.78f,0,-1.26f),1.06f,.39f,.51f,sea);
   Box(new V(a*.43f,0,.22f),.21f,.42f,2.04f,blue);
   if(s==2)Flag(new V(a*2.79f,.02f,2.99f),a==1?red:pink);
  }
  float q=Repeat(h/6.1f,1);float slide=E(q*1.78f);
  float dx=Lerp(-2.75f,2.75f,slide);
  for(int j=0;j<12;j++)if(s!=3||j*.5f-2.75f>dx)Dot(new V(j*.5f-2.75f,.12f,-1.98f),.085f,cream);
  for(int j=0;j<8;j++)Dot(new V(j*.72f-2.5f,.12f,1.94f),.08f,gold);
  Actor(new V(s==3?dx:1.02f,.08f,-1.98f),.64f,1,PI/2);
  for(int i=0;i<2;i++){
   float f=i==0?1:-1;
   float q1=Repeat(h*.35f,1)*4;
   V corner=new V(f*(1.81f+.94f*Clamp(Abs(q1-2)*2-2,-1,1)),.05f,1.26f+.69f*Clamp(2-Abs(q1-1)*2,-1,1));
   float away=s==1?E((p-.28f)*4):s==2?1:1-E((p-.65f)*4);
   V target=new V(s==3?dx-f*.81f:1.02f-f*(.55f+.8f*(1-E(p*3))),.04f,-1.98f);
   V m=V.Lerp(target,corner,away);Shadow(m,.289f);
   Cone(m,.31f,.172f,.47f,i==0?red:pink);Dot(m+.49f*U,.148f,white);
   if(s==2)Rod(m+.53f*U,new V(f*2.79f,1.26f,2.99f),.04f,i==0?red:pink);
  }
  Box(new V(0,.05f,-2.97f),5.5f,.08f,.23f,dusk);
  Box(new V(-2.75f*p,.16f,-2.97f),Max(.02f,5.5f*(1-p)),.08f,.21f,teal);
 }
 static void SaveGame(){
  Look(1.7f,5.85f,-8.33f,.62f);
  Tile(6.42f,4.7f,s<=1||s>=6?pine:dusk);
  float q=Repeat(h*.38f,1);
  if(s==1||s==5||s==7){
   House(new V(-1.94f,0,1.34f),1.36f);
   Tree(new V(2.51f,0,1.56f),1.1f);
   for(int i=0;i<8;i++){
    V m=new V(i%4*.736f-.12f,.04f,i/4*.815f-1.07f);
    Box(m,.684f,.122f,.73f,wood);
    if((i%3==0&&i!=0)||(s==5&&i==0&&l<2&&p>.08f))continue;
    Cone(m+.14f*U,.14f,.22f,.31f,0xff9032);
    Cone(m+.44f*U,.054f,.174f,.256f,leaf,5);
   }
   Actor(new V(-1.34f,.04f,-1.08f),1.14f,.66f,.8f);
  }
  if(s==2||s==3){
   Box(zero,4.67f,.45f,3.79f,cream);Box(.45f*U,4.21f,.122f,3.36f,pine);
   for(int i=0;i<12;i++)Box(new V(i*.302f-1.68f,.45f,-1.75f),.195f,.024f,.33f,gold);
   if(s==2){
    Box(new V(-.855f,.6f,0),1.786f,.32f,2.4f,ink);
    Cone(new V(1,.6f,0),.788f,.788f,.26f,ice,22);
    for(int j=0;j<10;j++)Box(new V(-1.68f+.388f*(j%5),.61f,j/5*2.54f-1.26f),.15f,.122f,.43f,white);
    for(int i=0;i<3;i++)Box(new V(-.84f,.93f,i*.43f-.42f),1.27f,.035f,.184f,i==1?gold:teal);
   }else for(int j=0;j<(l==2?8:1);j++)for(int i=0;i<8;i++){
    bool on=((i+3*j)%3!=0);float a=E(p*2-i*.117f);
    Box(new V(-1.76f+i*.5f,.6f,l==2?j*.4f-1.44f:0),.398f,.14f+(on?.34f*a:0),.32f,on?gold:ink);
   }
  }
  if(s==4||s==5){
   for(int i=0;i<2;i++){
    V m=new V(-1.45f+2.9f*i,.07f,s==4?0:1.19f);
    if(s==5)m=new V(.27f+i*1.44f,.07f,1.15f);
    float r=s==5?.54f:1;
    Box(m,2.6f*r,.48f*r,2.42f*r,ink);
    for(int j=0;j<8;j++){
     float v=i==0?1:s==5?.49f:Clamp01((p-.48f)*2.31f);
     Box(m+new V(-1.006f+j*.284f,.52f,0)*r,.214f*r,.18f*r,1.84f*r,j<8*v?(s==5&&i==1?red:teal):dusk);
    }
    if(s==5&&l>=2&&i==0||s==4&&l>=4&&i==1)Arrow(m+U*1.74f,m+.86f*U,gold);
   }
  }
  if(s==6){
   Box(zero,4.49f,.7f,2.96f,sea);Box(.7f*U,3.78f,.1f,2.19f,ink);
   if(l==0){for(int i=0;i<9;i++)Box(R*.35f*(i-4)+.82f*U,.265f,.07f,1.09f,i<p*15?teal:dusk);}
   else{V mole=new V(0,1.06f+.22f*T(t),0);Dot(mole,.65f,wood);Dot(mole-.58f*F,.227f,pink);for(int j=-1;j<=1;j+=2)Dot(mole-.55f*F+R*j*.264f+U*.131f,.086f,ink);Flag(R*1.34f+.87f*U,gold);}
  }
 }
 static void Boat(){
  Look(.4f,5.7f,-9.81f,.89f);Tile(7.64f,5,sea);
  for(int i=0;i<26;i++){
   V pos=new V(Repeat(H(i)*8-t*.26f,7.35f)-3.68f,.024f+.027f*T(t+i),H(i+16)*4.73f-2.36f);
   Box(pos,.31f,.035f,.063f,ice);
  }
  float q=Repeat(h/4.7f,1),dx=-1.96f+3.92f*q;
  float angle=s==3?q*PI*2:0;
  V d=Circ(angle),z=Circ(angle+PI/2);
  V m=new V(s==3?0:dx,.106f,0);
  Brick(m-1.29f*d-.86f*z,d*2.58f,.29f*U,z*1.72f,wood);
  for(int i=0;i<8;i++)Brick(m-1.34f*d-.91f*z+U*.29f+d*i*.34f,.323f*d,.096f*U,1.82f*z,i==7?red:cream);
  V at=m+.42f*U;V fixedAt=at-dx*R;
  V feet=at+.74f*d;
  if(s==1)feet=fixedAt-1.45f*R-.39f*E((q-.44f)*7)*U;
  if(s==2)feet=at-.35f*R;
  if(s==3&&l==0)feet=at+.74f*R;
  if(s>=4){
   float v=Clamp01((q-.28f)/.54f),dy=Sin(PI*v)*1.79f;
   feet=at+dy*U;
   if(s==4&&q>.28f)feet=fixedAt+R*(-1.96f+3.92f*.28f)+(dy-.43f*E((q-.75f)*10))*U;
   if(s==5)Arrow(feet+1.346f*U,feet+1.346f*U+.86f*R,teal);
  }
  Ring(at,.236f,.037f,pine);Ring(at+d*.74f,.202f,.04f,red);
  Actor(feet,1.04f,.08f,s==3&&l>=2?angle:0,gold,true);
  if(s==2)Arrow(feet+U*.868f-.52f*R,feet-.52f*R,gold);
  if(s==3){Rod(at,at+d*.74f,.087f,sea);Dot(at,.098f,red);}
 }
 static void Doors(){
  bool overhead=s==2&&l<2;
  float width=s==1||overhead?1.05f:2.38f;
  float ht=s==3&&l<2||s<=1?1.91f:3.43f;
  float a=Repeat(h/4.8f,1);
  V pos=new V(.43f,.045f,-2.52f+4.49f*E(a));
  if(width<1.1f)pos.z=Min(pos.z,-.503f);
  if(s<=3){
   if(overhead)Cam(new V(0,9.3f,-2.7f),zero);
   else if(s==3)Cam(new V(.34f,2.33f,pos.z-3.8f),new V(.34f,1.31f,pos.z+.64f),51);
   else Look(1.96f,3.9f,-8.63f,1.6f);
   Tile(6.74f,7.87f,wood);Box(new V(0,0,1.44f),2.88f,.036f,4.9f,leaf);
   for(int j=-1;j<=1;j+=2){
    Box(j*R*(1.72f+width*.25f),3.44f-width*.5f,4.25f,.49f,cream);
    Box(R*j*(width*.5f+.106f),.211f,ht,.62f,red);
    Tree(new V(j*.91f,0,3.07f),1.36f);
   }
   Box(U*ht,width+.48f,4.3f-ht,.62f,wood);Box(U*ht,width+.5f,.18f,.71f,red);
   Shadow(pos,.46f);Actor(pos,1.16f,1,PI);
   if(s==2)for(int k=0;k<8;k++)Ring(pos+(.04f+k*.22f)*U,.45f,.051f,k==0?red:gold);
   return;
  }
  float sz=s==4?1+E((p-.335f)*2.55f):1.64f;
  Cam(new V(3.6f,4.32f,-6.3f),new V(0,.76f,0),s==4?39+23*T(Clamp01(p*1.48f)*.5f):54);
  Tile(4.3f*sz,4.3f*sz,wood);
  for(int j=-1;j<=1;j+=2)Box(R*j*2.13f*sz,.102f,1.65f,4.3f*sz,cream);
  Box(2.12f*sz*F,4.3f*sz,1.62f,.11f,cream);
  if(s==5){
   float e=E(p*1.52f);
   for(int i=0;i<7;i++)Box(new V(0,0,-1.82f+i*.56f),1.04f+2.08f*e,(i+1)*(.38f-.17f*e),.552f,ice);
   Actor(new V(0,(1+Floor(e*6))*(.38f-.17f*e),-1.82f+Floor(e*6)*.56f),1.2f,1,PI);
  }else{
   float r=s==6?2-.81f*E((p-.33f)*2.5f):1;
   V m=new V(-.85f,.036f,.16f);
   Box(m+U*.63f*r,1.24f*r,.17f*r,1.15f*r,blue);
   for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2)Box(m+new V(.485f*i,0,.436f*j)*r,.119f*r,.68f*r,.119f*r,ink);
   Box(m+U*.72f*r+F*.46f*r,1.23f*r,1.02f*r,.22f*r,blue);
   Actor(R*.97f,1.13f,.18f,-.45f);
  }
 }
 static void Keys(){
  Look(.53f,6.61f,-8.46f,.84f);Tile(6.21f,4.65f,pine);
  for(int j=-2;j<=2;j++)Tree(new V(j*1.28f,0,1.94f),.86f);
  bool fast=s==3||s==5||s==9,rest=s==6;
  float a=Repeat(h/4,1),dx=fast?4.36f*a-2.18f:2.53f*a-1.43f;
  if(rest)dx=.4f;
  if(s==8)dx=-1+.33f*Floor(a*6);
  V m=new V(dx,0,.66f);
  Shadow(m,.48f);Actor(m,1.23f,rest?0:fast?1:.45f,1.05f);
  V key=m+R*.44f+.77f*U-.32f*F;
  Ring(key,.162f,.075f,gold);Rod(key+.15f*R,key+.65f*R,.084f,gold);Rod(key+.54f*R,key+.54f*R-.18f*F,.084f,gold);
  Box(new V(0,.012f,-1.37f),5.91f,.34f,1.49f,ink);
  int i=FloorToInt(Repeat(t,1)*(fast?8:4));int n=new int[]{0,2,4,7,6,4,2,1}[i*(fast?1:2)];
  for(int j=0;j<8;j++){
   V k=new V((j-3.5f)*.686f,.34f,-1.37f);
   Box(k,.656f,n==j&&!rest?.07f:.19f,1.33f,n==j&&!rest?(fast?gold:teal):white);
   if(j!=2&&j!=6&&j!=7)Box(k+.33f*R+.28f*F+.18f*U,.281f,.211f,.756f,ink);
  }
 }
 static void Depth(){
  if(s==1||s==3||s==5){
   float y=s==1&&l==1?1.06f:4.95f;
   Cam(new V(2.51f*Sin(t*.9f),y,-7.1f),new V(0,.18f,.4f),48);
   Tile(7,8,pine);
   for(int j=0;j<10;j++)Box(new V(0,0,.766f*j-3.47f),6.68f,.044f,.765f,j%2==1?pine:0x2ca079);
   for(int i=-1;i<=1;i+=2)Box(i*R*2.91f+.04f*U,.067f,.013f,7.44f,white);
   for(int j=0;j<64;j++){
    // Educational low precision buffer, varying subpixel sample location.
    float dist=6+j*.111f+.246f*Sin(2.6f*t+j*.267f);
    float ground=1-.26f/dist,paint=1-.26f/(dist-.0045f);
    bool win=s==5||s==1&&l==1||Round(paint*19832)<Round(ground*19832);
    if(win)Box(new V(0,.043f,j*.111f-3.51f),.236f,.009f,.112f,cream);
   }
   Ring(U*.06f,.99f,.054f,white);
   if(s==5)Arrow(new V(.24f,1.41f,-.46f),new V(.1f,.13f,-.62f),gold);
   return;
  }
  Look(1.64f,6.6f,-7.2f,.54f);
  Tile(6.33f,5.07f);
  Box(new V(0,.11f,-1.93f),.81f,.69f,.56f,ink);Dot(new V(0,.49f,-1.55f),.225f,teal);
  for(int j=0;j<19;j++){
   float f=j/18f;
   float z=-1.26f+(s==4?f:Pow(f,2.5f))*3.38f;
   Box(new V(0,.07f,z),1.66f+(z+1.4f)*.99f,.03f,.036f,j%2==0?gold:ice);
  }
  for(int j=-1;j<=1;j+=2)Box(new V(j*.49f,.14f,1.74f+j*.199f),.69f,.93f+.12f*Sin(t*2),.15f,j==1?teal:red);
  Rod(new V(0,.51f,-1.55f),new V(.49f,1,1.94f),.05f,white);
 }
 static float bend,from;
 static void Village(){
  float move=s==8?4.8f*E(p):0;
  bend=s==1||s==2?0:s==7?.096f*(1-E(p*1.37f)):s==8?.114f*E(p*3):.097f;
  from=-1.4f+move;
  if(s==1||s==7||s==8)Cam(V.Lerp(new V(10.4f,3.97f,1.08f),new V(.04f,2.93f,-6.76f+move),s==1?E(p):s==7?1-E(p):1),new V(0,.58f,1.01f+move),43);
  else if(s==2)Look(1.86f,8.21f,-5.89f,.03f,0,1.63f);
  else if(s==6)Cam(new V(9.8f,2.81f,-1.6f),new V(0,-.65f,1.18f),47);
  else Cam(new V(10.36f,1.65f,1.71f),new V(0,-1.12f,1.71f),46);
  Warp(bend,from);
  // Camera independent world coordinates. The vertex shader bends the surface.
  for(int i=-8;i<34;i++){
   float z=from+i*.299f;
   int lum=Clamp(245-i*10,28,245);
   int col=s==2?lum*0x010101:(i%2==0?leaf:0x7cb86b);
   Box(new V(0,-.34f,z),5.83f,.32f,.303f,col);
   Box(new V(0,-.022f,z),1.51f,.036f,.301f,s==2?col:cream);
  }
  if(s>=3&&s<=5){
   Warp(0,0);
   for(int j=0;j<=s-2;j++){
    V a=new V(1.86f,.12f,from+2*j);V b=a-4*j*j*bend*U;
    Dot(a,.099f,white);Dot(b,.154f,gold);
    if(j>0)Arrow(a,b,red);
    if(j>0)Rod(b,b-2*F+4*bend*(2*j-1)*U,.051f,gold);
   }
  }else Warp(0,0);
  for(int i=0;i<7;i++){
   float z=2*i-1.43f;if(z<move-3.86f)continue;
   float y=s==6&&l==0?0:-bend*Pow(Max(0,z-from),2);
   if(s==2||s>=3&&s<=5)continue;
   V a=new V((i%2==0?1:-1)*1.83f,y,z);
   House(a,.937f);Tree(new V(-a.x,y,z),1.13f+.36f*H(i));
  }
  if(s<3||s>=6)Actor(new V(0,.022f,from),.89f,s==8?1:.12f,PI);
 }
 static void Inventory(){
  bool close=s==2;
  Cam(close?new V(.7f,4.91f,-3.6f):new V(.11f,9.76f,-3.34f),new V(0,.1f,0),41);
  Tile(6.19f,4.77f);
  float q=Repeat(h/3,1);
  if(close){
   for(int i=0;i<3;i++){
    V m=R*(i-1)*1.24f;Box(m,1.12f,.242f,1.5f,sea);
    if(i==0)Dot(m+U*.67f,.356f,gold);
    if(i==1)for(int j=0;j<4;j++)Cone(m+U*(.28f+.172f*j),.312f,.312f,.13f,cream);
    if(i==2)Flag(m+.241f*U,red);
   }return;
  }
  float offset=s==4?.48f*E(p*3)*(1-E((p-.54f)*5)):s==5?E(p*3.6f):0;
  int idx=s==3?FloorToInt(h/1.52f):0;
  for(int j=0;j<(s>=4&&s<=5?6:5);j++)for(int i=0;i<7;i++){
   int row=j;float pos=2-j+offset;
   if(s==5&&j==0&&p>.31f){row=5;pos=-3+E((p-.31f)*3.35f);}
   if(s==5&&j==5&&p>.31f)continue;
   if(pos>=2.68f||pos<=-2.66f)continue;
   int id=(row+idx)*7+i;
   V m=new V((i-3)*.824f,.04f,pos*.81f);
   bool empty=H(id)<.42f&&s==6;
   if(!empty||p<.32f||p>.78f)Box(m,.794f,.174f,.781f,j==0&&s>=4?gold:sea);
   if(empty||s==1&&i+j*7>p*79)continue;
   m+=.221f*U;float e=H(id+41);
   if(e>.78f)Cone(m,.258f,.08f,.53f,leaf);
   else if(e>.54f)Dot(m+U*.246f,.232f,red);
   else if(e>.22f)Box(m,.417f,.468f,.419f,ice);
   else for(int a=0;a<3;a++)Cone(m+U*(.14f*a),.25f,.25f,.118f,cream);
  }
  Box(new V(0,.08f,-2.71f),6.18f,.67f,1.17f,ink);
  Box(new V(0,.07f,2.68f),6.18f,.56f,1.12f,ink);
 }
 static Material mat;
 static void Warp(float k,float z){
  GL.End();mat.SetFloat("_Bend",k);mat.SetFloat("_From",z);mat.SetPass(0);GL.Begin(GL.TRIANGLES);
 }
 static void Draw(){
  switch(ep){case 1:Field();break;case 2:Jump();break;case 3:Comic();break;case 4:Wall();break;case 5:Maze();break;case 6:SaveGame();break;case 7:Boat();break;case 8:Doors();break;case 9:Keys();break;case 10:Depth();break;case 11:Village();break;case 12:Inventory();break;}
 }
 public static void Run(){
  var job=JsonUtility.FromJson<Job>(File.ReadAllText(root+"job.json"));
  var folder=root+job.dest+"/";Directory.CreateDirectory(folder);
  if(File.Exists(folder+"done.txt"))throw new Exception("Completed job exists");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("No world shader");
  var rt=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);rt.antiAliasing=4;rt.Create();
  var tex=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  var prior=RenderTexture.active;bool saved=GL.sRGBWrite;
  int frames=0;
  using(var log=new StreamWriter(folder+"trace.csv")){
   log.WriteLine("episode,stage,part,frame,phase,time,bend");
   foreach(var shot in job.shots){
    ep=shot.ep;s=shot.i;l=shot.part;
    for(int j=job.pilot?shot.count/2:0;j<shot.count;j+=job.pilot?shot.count:1){
     int f=shot.start+j;t=f/60f;u=j/(float)shot.count;p=(shot.offset+j)/(float)shot.span;h=(shot.offset+j)/60f;stageDuration=shot.span/60f;
     var file=folder+ep+"-"+f.ToString("D5")+".jpg";
     RenderTexture.active=rt;GL.sRGBWrite=false;GL.Clear(true,true,C(ep==11?0x92d2ef:0x192c4a));
     GL.PushMatrix();bend=0;mat.SetFloat("_Bend",0);
     if(!mat.SetPass(0))throw new Exception("Missing shader pass");
     Draw();GL.End();GL.PopMatrix();
     tex.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
     File.WriteAllBytes(file,tex.EncodeToJPG(94));
     log.WriteLine(FormattableString.Invariant($"{ep},{s},{l},{f},{p:F6},{t:F6},{bend:F6}"));frames++;}
    log.Flush();}
  }
  GL.sRGBWrite=saved;RenderTexture.active=prior;rt.Release();O.DestroyImmediate(tex);O.DestroyImmediate(rt);O.DestroyImmediate(mat);
  File.WriteAllText(folder+"done.txt",Application.unityVersion+" "+frames+" frames");
 }
}
