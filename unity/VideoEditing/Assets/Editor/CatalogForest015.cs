using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using O=UnityEngine.Object;
using UnityEngine.Rendering;
// Parallax lab. Model distances are illustrative. Crowns are meshes from the project library.
public class CatalogForest015 {
 const string area="D:/YamyamProduction/shorts-dev-catalog/v1/work/";
 const string meshRoot="Assets/ThirdParty/YamyamAssetLibrary/005-natureforge-stylized-woodland-forest-pack/EmaceArt/Low Poly Nature Project - Forest Meadows/Meshes/";
 const int ink=0x152241,dusk=0x334967,blue=0x3781ca,teal=0x51edd0,sea=0x1d8999,leaf=0x88cf66,pine=0x207762,cream=0xffeaba,white=0xfffaff,gold=0xffc74d,red=0xff604d,pink=0xfc72aa,wood=0xb96348,plum=0x6e4699,ice=0x8addec;
 static V U=V.up,F=V.forward,R=V.right,zero=V.zero,eye;

 static float E(float v)=>SmoothStep(0,1,v);
 static float T(float v)=>.5f-.5f*Cos(v*PI*2);
 static float H(int k)=>Mathf.Repeat(Sin(k*38.732f)*13232.53f,1);
 static Color32 C(int c,float light=1,byte a=255)=>new Color32((byte)Min(255,(c>>16)*light),(byte)Min(255,((c>>8)&255)*light),(byte)Min(255,(c&255)*light),a);
 static void Cam(V pos,V focus,float fov=38){
  eye=pos;GL.LoadProjectionMatrix(Matrix4x4.Perspective(fov,1,.06f,150));
  GL.modelview=Matrix4x4.Scale(new V(1,1,-1))*Matrix4x4.TRS(eye,Quaternion.LookRotation(focus-pos),V.one).inverse;
  GL.Begin(GL.TRIANGLES);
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
 struct Imported {
  public V[] xyz; public int[] ix;
  public Imported(string path){
   var root=AssetDatabase.LoadAssetAtPath<GameObject>(meshRoot+path);
   var m=root.GetComponentInChildren<MeshFilter>(true).sharedMesh;
   if(m==null || m.vertexCount<3)throw new InvalidDataException(path);
   xyz=m.vertices;ix=m.triangles;
   V d=m.bounds.size;
   for(int i=0;i<xyz.Length;i++){
    V a=xyz[i]-m.bounds.center;
    xyz[i]=new V(a.x/Max(.0001f,d.x),a.y/Max(.0001f,d.y),a.z/Max(.0001f,d.z));
   }
  }
  public void Draw(V center,V scale,int color){
   for(int i=0;i<ix.Length;i+=3){
    V a=V.Scale(xyz[ix[i]],scale),b=V.Scale(xyz[ix[i+1]],scale),c=V.Scale(xyz[ix[i+2]],scale);
    GL.Color(C(color,.73f+Abs(V.Dot(V.Cross(b-a,c-a).normalized,new V(.38f,.82f,-.4f)))*.4f));
    GL.Vertex(center+a);GL.Vertex(center+b);GL.Vertex(center+c);
   }
  }
 }
 static Imported[] crowns;
 static V P(float x,float y,float z)=>new V(x,y,z);
 static int Mix(int x,int y,float n){
  Color32 k=Color.Lerp(C(x),C(y),n);return (k.r<<16)+(k.g<<8)+k.b;
 }
 static void Disc(V at,float w,float h,int color,byte opacity=255,int count=24){
  V pt=at+R*w;
  for(int j=1;j<=count;j++){
   float t=PI*2*j/count;V end=at+R*w*Cos(t)+U*h*Sin(t);
   Q(at,pt,end,at,color,1,opacity);pt=end;
  }
 }
 static void Plane(float x,float y,float z,float w,float h,int c,byte opacity=255) {
  V a=P(x-w*.5f,y-h*.5f,z);
  Q(a,a+R*w,a+R*w+U*h,a+U*h,c,1,opacity);
 }
 static void Veil(float x,float y,float z,float w,float h,int c,byte alpha){
  for(int i=12;i>=1;i--) Disc(P(x,y,z-.001f*(12-i)),w*i/12,h*i/12,c,alpha);
 }
 static void Sky(){
  for(int j=0;j<96;j++)Plane(0,5-j*.11f,12,65,.118f,Mix(0x67bfd6,0xffe8ad,j/63f));
  Disc(P(2.44f,2.85f,10),.84f,.84f,0xfff9cd);
  Veil(2.44f,2.85f,9.9f,2.14f,2.14f,0xffeb98,15);
 }
 static void Trees(float x,float z,float floor,float ht,int color,int k,float shade=1){
  V basePt=P(x,floor,z);
  Cone(basePt,.058f*ht,.019f*ht,ht*.84f,color);
  for(int i=-1;i<=1;i+=2){
   V m=basePt+P(i*.18f,.67f+H(k+i)*.08f,0)*ht;
   Rod(basePt+U*ht*(.32f+H(k)*.15f),m,.045f*ht,color);
   crowns[(i+1+Math.Abs(k))%3].Draw(m,new V(.46f,.32f,.23f)*ht,Mix(color,0x38b575,.31f*shade));
  }
  crowns[Math.Abs(k)%3].Draw(basePt+U*ht*.88f,new V(.53f,.48f,.3f)*ht,Mix(color,0xdadc56,.48f*shade));
 }
 static void Hills(float shift,float z,float bottom){
  for(int i=-5;i<=7;i++){
   float x=i*3.44f+shift+1,y=2.4f+H(i+24)*.84f;
   V a=P(x-3,bottom,z),b=P(x,y,z),c=P(x+3,bottom,z),d=P(x+.47f,bottom,z-.1f);
   Q(a,b,d,a,0x87adc2);Q(c,b,d,c,0x6189a9);
   Q(V.Lerp(a,b,.76f),b,V.Lerp(c,b,.76f),b-U*.68f-F*.01f,cream);
  }
 }
 static float near,mid,far,cloud,split,angle,occluder,actor,ground,haze,ray,lamp,dust;
 static void Camera(float yaw,float scale=5){
  Quaternion q=Quaternion.Euler(0,yaw,0);
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-scale,scale,-scale,scale,.1f,80));
  GL.modelview=Matrix4x4.Scale(new V(1,1,-1))*Matrix4x4.TRS(q*P(0,0,-25),q,V.one).inverse;
  GL.Begin(GL.TRIANGLES);
 }
 static void Travel(int i,float t,float sec){
  float advance=0;
  if(i==3)advance=1.25f*t;
  if(i==4||i==5)advance=i==4?.56f*t:.56f+.44f*t;
  if(i==6){angle=56*E(t*4)*(1-E((t-.84f)/.16f));split=E((t-.28f)/.33f);advance=1-E((t-.2f)/.15f);}
  if(i>=7){split=1;advance=i==7?E((t-.04f)/.89f):1+(i-8)*.79f+t*.79f;}
  bool river=i>=10;
  if(river)advance=i==10?t*.73f:.73f+t*1.7f;
  near=-4*advance;mid=near*((i==3||i>=7)?.4f:1);far=near*((i==3||i>=7)?.1f:1);cloud=near*.035f;
  Camera(angle,5+angle*.018f);Sky();
  float z=.045f+split*3;
  if(river){
   for(int j=-5;j<6;j++){
    V a=P(j*4+cloud,3.85f+H(j)*.47f,5);
    Disc(a,1.35f,.14f,cream);Disc(a+U*.16f,.73f,.28f,cream);Disc(a-R*.53f,.55f,.32f,cream);
   }
   Hills(far,z,-1.2f);
   Plane(0,-2.86f,z-.25f,30,4.8f,0x4287ac);
   for(int j=-3;j<5;j++){
    float x=j*4.5f+mid;
    Disc(P(x,-.72f,.55f),1.93f,.46f,0x226773);
    for(int l=-1;l<2;l++)Trees(x+l*.76f,0,-.51f,1+H(j*4+l)*.89f,0x205965,j+l);
   }
   for(int n=0;n<150;n++){
    float x=Repeat(near+23*H(113+n),18)-9;
    float y=-1.14f-H(n+13)*4;
    Disc(P(x,y,-3),.05f+H(n+23)*.47f,.012f+H(n)*.033f,n%5==0?cream:0x6ed5df);
   }
   GL.End();return;
  }
  GL.End();
  if(i==6 && angle>11){
   // Hold one cross-section still and pull its cards apart along the depth axis.
   for(int layer=0;layer<3;layer++){
    GL.PushMatrix();
    GL.MultMatrix(Matrix4x4.TRS(F*(.04f+4.36f*split)*(1-layer),Quaternion.identity,P(1,1,.02f+split*.21f)));
    GL.Begin(GL.TRIANGLES);
    int col=new[]{0xffca58,0x6dffcd,0xf65036}[layer];
    if(layer==0){
     Plane(0,0,.3f,5.6f,6.82f,0xa0d5ee);
     Q(P(-2.7f,-3.22f,0),P(0,2.93f,0),P(.37f,-3.22f,0),P(-2.7f,-3.22f,0),0x82a6c2);
     Q(P(2.7f,-3.22f,0),P(0,2.93f,0),P(.37f,-3.22f,-.05f),P(2.7f,-3.22f,0),0x456396);
    }
    if(layer==1){
     for(int j=-1;j<2;j++)Trees(j*1.56f,0,-1.6f,2.75f+H(j+9)*.69f,0x175b63,j);
     Plane(0,-2.42f,.25f,5.49f,1.7f,0x225566);
    }
    if(layer==2){
     Box(P(0,-2.43f,0),.25f,4.72f,.2f,0x542946);
     Box(P(0,1.79f,0),2.26f,.17f,.22f,0x542946);
     for(int a=-1;a<2;a++) Box(P(.91f*a,1.87f,0),.17f,.35f,.2f,0xf5944b);
     Plane(0,-2.83f,0,5.6f,.86f,0x203450);
    }
    for(int j=-1;j<=1;j+=2){
     Plane(0,j*3.4f,-.56f,5.65f,.135f,col);
     Plane(2.8f*j,0,-.56f,.19f,6.8f,col);
    }
    GL.End();GL.PopMatrix();
   }
   return;
  }
  // On the side view the three cards expand out of a single print.
  for(int layer=0;layer<3;layer++){
   GL.PushMatrix();
   GL.MultMatrix(Matrix4x4.TRS(F*z*(1-layer),Quaternion.identity,P(1,1,.025f+split*.52f)));
   GL.Begin(GL.TRIANGLES);
   if(layer==0)Hills(far,0,-3.5f);
   if(layer==1){
    Plane(0,-2.75f,1,27,3.4f,0x25606b);
    for(int j=-9;j<10;j++)Trees(2.11f*j+mid+.5f,0,-1.19f,1.89f+H(j+9)*1.24f,0x175b63,j);
   }
   if(layer==2){
    Plane(0,-3.76f,0,27,2.88f,0x203450);
    Plane(0,-2.36f,-.001f,27,.15f,0x84bb61);
    for(int j=-4;j<=6;j++){
     float x=2+j*4.62f+near;
     Box(P(x,-2.4f,0),.19f,4.46f,.11f,0x4e2c43);
     Box(P(x,1.51f,0),1.28f,.14f,.18f,0x4e2c43);
     for(int a=-1;a<=1;a++)Box(P(x+a*.48f,1.65f,0),.11f,.27f,.09f,0xf5944b);
     for(int m=0;m<18;m++){
      float u=m/18f,v=(m+1)/18f;
      Rod(P(x+u*4.62f,2*u*(u-1)+1.91f,0),P(x+v*4.62f,2*v*(v-1)+1.91f,0),.031f,0x282842);
     }
     for(int a=0;a<3;a++) Plane(x,-.52f+a*.15f,-.16f,.22f,.072f,gold);
    }
   }
   GL.End();GL.PopMatrix();
  }
  GL.Begin(GL.TRIANGLES);
  if(i==3){
   Plane(0,-3.04f,-4,12,1.05f,ink);
   Plane(0,-2.5f,-4,12,.13f,cream);
   for(int j=-1;j<2;j++) Plane(4.36f*j,0,-4,.23f,7.8f,ink);
   Plane(0,3.9f,-4,12,.36f,ink);
  }
  GL.End();
 }
 static void Walker(V at,float sec,float run,float leap){
  float cycle=sec*10,step=Sin(cycle)*run,up=.035f*run*Abs(Cos(cycle))+.018f*Sin(sec*4);
  V waist=at+U*(.56f+up),chest=waist+U*.37f+R*(.025f+.092f*run);
  for(int j=-1;j<=1;j+=2){
   int c=j==1?0x253455:0x3c5373;
   V hip=waist+F*j*.12f;
   float kneeLift=Max(0,Cos(cycle)*j)*run;
   V foot=at+P(step*.31f*j+.075f*j+leap*j*.2f,.091f+.23f*kneeLift+leap*(.23f+.09f*j),.12f*j);
   V knee=(hip+foot)*.5f+R*(.09f+kneeLift*.13f+leap*.14f);
   Rod(hip,knee,.18f,c);Rod(knee,foot,.14f,c);
   Box(foot+P(.05f,-.087f,0),.29f,.139f,.16f,0x593040);
   V shoulder=chest+F*.22f*j;
   V elbow=shoulder+P(-.05f-.18f*step*j,-.23f+.16f*leap,0);
   V wrist=elbow+P(.12f-.12f*step*j,-.15f+.16f*run+leap*.28f,0);
   Rod(shoulder,elbow,.18f,0xff772b);Rod(elbow,wrist,.15f,gold);Dot(wrist,.087f,cream);
  }
  Cone(waist-U*.04f,.295f,.21f,.48f,0xff8036);
  Box(waist+P(-.28f,.07f,0),.26f,.39f,.38f,0xac442d);
  V head=chest+P(.07f,.32f,0);
  Dot(head,.32f,0xe74d30);Dot(head+P(.1f,-.05f,-.09f),.244f,cream);
  Dot(head+P(.19f,0,-.338f),.044f,ink);
  Cone(head+U*.18f,.38f,.27f,.18f,gold);
  Dot(head+U*.38f,.1f,red);Box(chest-F*.02f,.58f,.1f,.49f,red);
  Rod(chest-R*.21f,chest+P(-.72f,-.22f+.18f*run+.09f*Sin(sec*7),0),.105f,red);
 }
 static void Grove(int i,float t,float sec){
  if(i>=24)sec=5.34f;
  Camera(0);
  haze=i==14?E((t-.18f)/.67f):1;
  float progress=i==16?t*.39f:i==17?.39f+t*.61f:i==18?1:0;
  float jump=i==18?Clamp01((t-.18f)/.6f):0;
  float leap=4*jump*(1-jump);
  actor=-2.75f+1.65f*progress+3.56f*jump;
  if(i>=20)actor=-1.44f;
  ground=-1.82f+jump*.42f+leap*1.67f;
  ray=i==20?E((t-.19f)/.53f):i>20?1:0;
  lamp=i==21?E((t-.47f)*3.9f):i>21?1:0;
  float fog=i==21?E(t*3):i>21?1:0;
  dust=i==22?E((t-.12f)/.33f):i>22?1:0;
  int sky=Mix(0xbce5da,0x648f99,ray);
  Plane(0,0,11,13,13,sky);
  for(int j=0;j<12;j++){
   float x=(j-5.5f)*1.21f+.44f*H(51+j);
   Trees(x,7+H(j),-3,6.19f+H(j+9)*2.44f,Mix(j%2==0?0x25414e:0x162b46,sky,haze*.73f),j,1-haze*.76f);
  }
  if(haze>0)Plane(0,0,5,13,13,sky,(byte)(haze*92));
  for(int j=-3;j<=3;j++){
   float xx=j*2.3f+H(44+j);
   Trees(xx,3.6f,-2.61f,4.52f+H(35+j)*3.72f,Mix(0x19455b,sky,.24f),j+4,.62f);
  }
  for(int j=-9;j<=9;j++)Disc(P(.63f*j,-1.76f,2.41f),.98f,.5f+H(j)*.69f,0x23666a);
  if(fog>0)for(int j=0;j<6;j++)
   Veil(4*Sin(j+sec*.27f),-.7f+H(j)*1.83f,2.2f-j*.07f,5,.68f,0xc0f5d8,(byte)(fog*11));
  for(int j=-1;j<=1;j+=2)Trees(j*4.55f,1.15f,-2.72f,8.33f,0x102b40,j+9,.43f);
  if(ray>0){
   for(int j=0;j<3;j++){
    float x=-1.76f+j*1.49f,w=j==0?.84f:.36f;
    V p=P(x,-2.1f,.73f),b=p+P(2.31f,7.5f,0);
    for(int k=12;k>0;k--){
     V r=R*(k*w/12f);
     Q(p-r,p+r,b+r*.53f,b-r*.53f,0xfff9b3,1,(byte)(ray*17));
    }
   }
  }
  for(int j=0;j<2;j++){
   float x=j==0?-3.27f:3.41f,y=j==0?-1.82f:-1.4f;
   Box(P(x,-5.2f,0),6.3f,y+5.12f,1,0x19354d);
   Box(P(x,y-.14f,0),6.3f,.14f,1.02f,0x6bb778);
   for(int k=0;k<52;k++){
    float u=x-3.06f+6.12f*H(k+104*j);
    Dot(P(u,y-.3f-H(91+k)*2,-.53f),.065f+H(k)*.21f,k%2==0?0x234561:0x122840);
    if(k%2==0)Rod(P(u,y-.05f,-.5f),P(u+.055f,y+.131f*H(34+k),-.51f),.033f,leaf);
   }
  }
  if(ray>0)Disc(P(-1.76f,-1.8f,-.84f),.97f,.111f,0xffec84,(byte)(ray*240));
  if(i==18) Disc(P(2.46f,-1.4f,-.84f),.72f,.071f,0xffed75);
  Disc(P(actor,ground-1.67f*leap,-.8f),.41f-.21f*leap,.052f,0x142331,185);
  Walker(P(actor,ground,-1.27f),sec,i==16?E(t*6):i==17?1:i==18?1-E((t-.78f)*6):0,leap);
  if(i>=20){
   V l=P(1.27f,-.25f,-1.1f);
   Rod(l-U*1.15f,l+U*.21f,.125f,0x563d3c);
   Box(l-U*.23f,.39f,.52f,.38f,Mix(0x642833,0xffec8d,lamp));
   Cone(l+U*.28f,.35f,.07f,.3f,0x403046);
   if(lamp>0){
    Veil(l.x,l.y,-1.6f,.99f,.99f,gold,(byte)(24*lamp));
    Disc(l-F*.6f,.085f,.16f,0xfffee0,(byte)(255*lamp));
   }
  }
  if(dust>0)for(int j=0;j<84;j++){
   float h=Repeat(H(j+31)*3.8f+sec*(.25f+.22f*H(j)),3.8f);
   bool ember=j<22;
   float x=ember?1.27f+Sin(sec*2+j)*h*.28f:-1.31f+h*.31f+.98f*Sin(j+sec*.51f);
   V a=P(x,h+(ember?.15f:-.56f),-1.91f);
   float r=(.013f+.024f*H(j))*dust;
   Disc(a,r,r*(ember?1.78f:1),ember?0xff9a38:0xffffbe,(byte)(250*Clamp01(3.8f-h)),8);
  }
  for(int j=-8;j<9;j++)crowns[2].Draw(P(.76f*j,4.83f+H(j)*.79f,-2.32f),P(2.18f,1.98f,1),0x143e44);
  occluder=5.4f-10.25f*progress;
  if(i>=16&&i<=18){
   V tip=P(occluder,-1.18f,-3);
   Rod(tip+P(1.78f,6.62f,0),tip,.42f,0x101b36);
   Rod(tip+P(.39f,1.72f,0),tip+P(-.87f,.96f,0),.174f,0x101b36);
   crowns[0].Draw(tip+P(-.87f,1.02f,0),P(1.21f,.89f,.92f),0x101b36);
   crowns[1].Draw(tip,P(.85f,.59f,.76f),0x101b36);
  }
  GL.End();
 }
 static void Map(Texture2D im,int cue,float t){
  Color32[] tab=new Color32[256];
  for(int k=0;k<256;k++){
   int gray=k*0x010101,amber=Mix(0x120e3b,0xffc343,k/255f),aqua=Mix(0x001838,0x7af4ff,k/255f);
   int col=cue==24?gray:cue==25?Mix(gray,amber,E(t*1.6f)):cue==26?amber:Mix(amber,aqua,E(t*2));
   tab[k]=C(col);
  }
  Color32[] pix=im.GetPixels32();
  for(int j=0;j<pix.Length;j++){Color32 a=pix[j];pix[j]=tab[(54*a.r+183*a.g+19*a.b)>>8];}
  im.SetPixels32(pix);
 }
 public static void Run(){
  bool full=Environment.GetEnvironmentVariable("CATALOG015_FILM")=="1";
  string prefix=area+(full?"film015":"pilot015");
  string key=File.ReadAllText(prefix+".id").Trim();
  if(!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Bad job");
  string folder=prefix+"-"+key+"/";
  if(Directory.Exists(folder))throw new Exception("Existing capture");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  crowns=new Imported[3];
  for(int j=0;j<3;j++)crowns[j]=new Imported($"EA01_Env_TreeCrown_0{j+1}.fbx");
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(folder);
  var room=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  room.Create();
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int count=0;
  using(var log=new StreamWriter(folder+"trace.csv")){
   log.WriteLine("frame,cue,local,time,fraction,near,mid,far,cloud,split,yaw,actor,ground,branch,haze,ray,lamp,dust");
   var ci=System.Globalization.CultureInfo.InvariantCulture;
   foreach(string line in File.ReadLines(prefix+"-"+key+".csv")){
    string[] row=line.Split(',');
    int frame=int.Parse(row[0]),i=int.Parse(row[1]);
    float sec=float.Parse(row[3],ci),t=float.Parse(row[4],ci);
    RenderTexture.active=room;GL.sRGBWrite=false;GL.Clear(true,true,C(0x161534));
    GL.PushMatrix();
    if(!mat.SetPass(0))throw new Exception("Material not supported");
    near=mid=far=cloud=angle=split=occluder=actor=ground=haze=ray=lamp=dust=0;
    if(i<=11)Travel(i,t,sec);else Grove(i,t,sec);
    GL.PopMatrix();
    read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
    if(i>=24)Map(read,i,t);
    if(full)File.WriteAllBytes(folder+$"{frame:D6}.jpg",read.EncodeToJPG(96));
    else File.WriteAllBytes(folder+$"{frame:D4}.png",read.EncodeToPNG());
    log.WriteLine(line+FormattableString.Invariant($",{near:F5},{mid:F5},{far:F5},{cloud:F5},{split:F5},{angle:F5},{actor:F5},{ground:F5},{occluder:F5},{haze:F5},{ray:F5},{lamp:F5},{dust:F5}"));
    count++;
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;room.Release();
  foreach(O o in new O[]{mat,read,room})O.DestroyImmediate(o);
  File.WriteAllText(folder+"done.txt",Application.unityVersion+" "+count+" frames");
 }
}
