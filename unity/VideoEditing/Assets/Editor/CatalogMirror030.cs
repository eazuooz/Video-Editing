using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using O=UnityEngine.Object;

// A room, its virtual copy, mirror camera, view-relative lights, probes and screen traces.
public class CatalogMirror030 {
 const int ink=0x172740,navy=0x314870,blue=0x3677dc,red=0xe85450,heelRed=0xc43753,
           cream=0xffedca,gold=0xffbc41,white=0xfffafa,mint=0x49e0c0,teal=0x21798a;
 static readonly V X=V.right,Y=V.up,Z=V.forward;
 static V P(float x,float y,float z=0)=>new V(x,y,z);
 static Color32 Tint(int rgb,float k=1)=>new Color32((byte)Clamp((rgb>>16)*k,0,255),
   (byte)Clamp(((rgb>>8)&255)*k,0,255),(byte)Clamp((rgb&255)*k,0,255),255);
 static void Tri(V a,V b,V c,int color,float value=1){
  GL.Color(Tint(color,value));GL.Vertex(a);GL.Vertex(b);GL.Vertex(c);
 }
 static void Quad(V a,V b,V c,V d,int color,float value=1){
  Tri(a,b,c,color,value);Tri(a,c,d,color,value);
 }
 static void Box(float x,float y,float z,float w,float h,float d,int c){
  V p=P(x-w/2,y,z-d/2),a=X*w,b=Y*h,t=Z*d;
  Quad(p,p+a,p+a+b,p+b,c);Quad(p+t,p+a+t,p+a+b+t,p+b+t,c,.72f);
  Quad(p+b,p+a+b,p+a+b+t,p+b+t,c,1.16f);Quad(p,p+t,p+t+b,p+b,c,.86f);
  Quad(p+a,p+a+t,p+a+b+t,p+a+b,c,.78f);Quad(p,p+a,p+a+t,p+t,c,.63f);
 }
 static void Tube(V a,V b,float r,float q,int c,int count=14){
  V axis=(b-a).normalized;
  if(axis.sqrMagnitude<.1f)return;
  V u=V.Cross(Abs(axis.z)>.93f?Y:Z,axis).normalized,v=V.Cross(axis,u);
  V prev=u;
  for(int i=1;i<=count;i++){
   float k=2*PI*i/count;V p=Cos(k)*u+Sin(k)*v;
   float lit=.88f-.2f*p.x+.12f*p.y-.06f*p.z;
   Quad(a+r*prev,a+r*p,b+q*p,b+q*prev,c,lit);
   Tri(a,a+r*prev,a+r*p,c,.82f);Tri(b,b+q*prev,b+q*p,c,1.04f);prev=p;
  }
 }
 static void Ball(V c,float r,int color){
  for(int i=-3;i<3;i++){
   float a=i*PI/6,b=(i+1)*PI/6;
   Tube(c+Y*Sin(a)*r,c+Y*Sin(b)*r,Cos(a)*r,Cos(b)*r,color,12);
  }
 }
 static void Shadow(float x,float z,float w,float d,int color,float y){
  V ctr=P(x,y,z),a=X*w;
  for(int j=1;j<=32;j++){
   float k=j*PI/16;V b=X*Cos(k)*w+Z*Sin(k)*d;
   Tri(ctr,ctr+a,ctr+b,color);a=b;
  }
 }
 [Serializable] public class Shot {
  public int id,view,mode;
  public float t,x,z,step,turn,eye,alpha,prev,oldStep;
 }
 static string Num(float x)=>x.ToString("F5",System.Globalization.CultureInfo.InvariantCulture);
 static Walker actor;
 static readonly Quaternion flat=Quaternion.identity;
 const int shadow=0x293552;
 static Material mat;
 static RenderTexture main,aux,full,small,last;
 static RenderTexture[] faces=new RenderTexture[6];
 static Cubemap cube;
 static RenderTexture Target(int size){
  var r=new RenderTexture(size,size,24,RenderTextureFormat.ARGBHalf,RenderTextureReadWrite.Linear);
  r.filterMode=FilterMode.Point;r.wrapMode=TextureWrapMode.Clamp;r.Create();return r;
 }
 static void Begin(RenderTexture dest,int bg=0x13253d){
  RenderTexture.active=dest;GL.sRGBWrite=false;
  Color c=Tint(bg);c.a=0;
  GL.Clear(true,true,c);
 }
 static void Pass(int mode,Texture tx=null){
  mat.SetFloat("_Mode",mode);
  if(tx!=null)mat.SetTexture("_Image",tx);
  if(!mat.SetPass(0))throw new Exception("Pass unavailable");
 }
 static void Front(bool reflected=false,float eye=0,float near=.05f,bool water=false){
  GL.LoadProjectionMatrix(Matrix4x4.Perspective(water?90:60,1,near,40));
  GL.modelview=Matrix4x4.Scale(P(1,1,reflected?-1:1))*Matrix4x4.Translate(-P(eye,1.05f,reflected?-4:4));
  mat.SetFloat("_EyeX",eye);mat.SetFloat("_Focal",water ? .5f : .8660254f);
 }
 static void Overhead(float pitch,float yaw,float width,V focus){
  Quaternion q=Quaternion.Euler(pitch,yaw,0);
  float h=width/2;
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-h,h,-h,h,1,160));
  GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(focus-60*(q*Z),q,V.one).inverse;
 }
 static void Panel(RenderTexture img,float x,float y,float w,float h,float u=.5f,float v=.5f,float zoom=1){
  GL.LoadOrtho();
  mat.SetVector("_Crop",new Vector4(u-zoom/2,v-zoom/2,zoom,zoom));
  Pass(2,img);GL.Begin(GL.QUADS);
  void Point(float a,float b){GL.TexCoord2(a,b);GL.Vertex3(x+w*a,y+h*b,.5f);}
  Point(0,0);Point(1,0);Point(1,1);Point(0,1);GL.End();
 }
 sealed class Walker{
  GameObject host;
  SkinnedMeshRenderer skin;
  Mesh bake=new Mesh();
  int[] indices;
  AnimationClip[] anim;
  Dictionary<int,V[]> poses=new Dictionary<int,V[]>();
  public string info;
  public Walker(string[] files){
   host=O.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(files[0]));
   host.transform.SetPositionAndRotation(V.zero,flat);
   skin=host.GetComponentsInChildren<SkinnedMeshRenderer>(true).Single();
   skin.updateWhenOffscreen=true;
   anim=files.Skip(1).Select(f=>AssetDatabase.LoadAllAssetsAtPath(f).OfType<AnimationClip>()
     .First(c=>!c.name.StartsWith("__preview__"))).ToArray();
   V[] a=Pose(0,0),b=Pose(0,14);
   float delta=0;
   for(int i=0;i<a.Length;i++)delta=Max(delta,V.Distance(a[i],b[i]));
   if(delta<.02f)throw new Exception("Runner has no gait");
   info=host.name+" "+a.Length+" "+Num(delta)+" "+string.Join(" ",anim.Select(k=>k.name));
  }
  V[] Pose(int action,int step){
   int key=action*60+step;
   if(poses.TryGetValue(key,out var cached))return cached;
   var clip=anim[action];
   clip.SampleAnimation(host,clip.length*step/60f);
   skin.BakeMesh(bake);
   var a=bake.vertices;
   for(int i=0;i<a.Length;i++)a[i]=skin.transform.TransformPoint(a[i]);
   var bounds=new Bounds(a[0],V.zero);
   foreach(var v in a)bounds.Encapsulate(v);
   var bottom=P(bounds.center.x,bounds.min.y,bounds.center.z);
   for(int i=0;i<a.Length;i++)a[i]=(a[i]-bottom)/bounds.size.y;
   indices=bake.triangles;
   poses.Add(key,a);return a;
  }
  public void Show(V foot,V direction,float size,float phase,int mode){
   V[] pose=Pose(mode,RoundToInt(phase*60)%60);
   Quaternion rot=Quaternion.LookRotation(direction,Y)*Quaternion.Euler(0,-90,0);
   V Point(int i)=>foot+rot*(pose[indices[i]]*size);
   Shadow(foot.x,foot.z,size*.36f,size*.22f,shadow,foot.y+.023f);
   for(int i=0;i<indices.Length;i+=3){
    V a=Point(i),b=Point(i+1),c=Point(i+2);
    float h=(a.y-foot.y)/size;
    int color=h>.92f?ink:h>.77f?0xffdab0:h>.43f?0x11aaa9:h>.08f?0x213451:white;
    V normal=V.Cross(b-a,c-a).normalized;
    Tri(a,b,c,color,.82f+.25f*normal.y-.15f*normal.z);
   }
  }
 }
 static void Person(Shot s,bool old=false){
  float phase=old?s.oldStep:s.step;
  float x=old?s.prev:s.x;
  V f=P(x,0,s.z),dir=Quaternion.Euler(0,s.turn,0)*X;
  actor.Show(f,dir,1.78f,phase,0);
  // Pivot with the torso. The two side panels have the same diagonal white tape.
  V b=f+Y*(1.08f+.024f*Cos(4*PI*phase))-dir*.27f;
  V a=dir*.18f,c=V.Cross(dir,Y)*.228f,d=Y*.274f;
  for(int sign=-1;sign<=1;sign+=2){
   V o=b+c*sign;
   Quad(o-a-d,o+a-d,o+a+d,o-a+d,0xf12747);
   V t=o+c*.01f*sign;
   Quad(t-a*.82f-d*.76f,t+a*.85f+d*.34f,t+a*.85f+d*.48f,t-a*.82f-d*.62f,white);
   Tube(o+a*.7f+d*.82f,f+dir*.16f+c*sign+Y*1.27f,.031f,.036f,0x742440);
   Tube(f+dir*.16f+c*sign+Y*1.27f,o+a+d*(-.5f),.035f,.031f,0x742440);
  }
  Quad(b-a-c-d,b-a+c-d,b-a+c+d,b-a-c+d,0xcd173d);
  Quad(b+a-c-d,b+a+c-d,b+a+c+d,b+a-c+d,0xc22245);
  Quad(b-a-c+d,b+a-c+d,b+a+c+d,b-a+c+d,0xff6971);
  Quad(b-a-c-d,b+a-c-d,b+a+c-d,b-a+c-d,0x9c2348);
  Tube(b-a-c*.92f+d*.66f,b-a+c*.92f+d*.66f,.023f,.023f,cream);
 }
 static void Pot(float x,float z,float h){
  V o=P(x,0,z);
  Tube(o,o+Y*.55f*h,.18f*h,.235f*h,0xf2b85d);
  for(int i=0;i<7;i++){
   V a=(X*Cos(i*2.4f)+Z*Sin(i*2.4f))*.25f*h;
   V b=o+Y*h*(.9f+i*.10f);
   Tube(o+Y*.37f*h,b+a,.05f,.13f,i%2==0?mint:0x3eb592);
   Tube(b+a,b+a*1.45f+Y*.20f,.13f,0,0x67dfaa);
  }
 }
 static void Studio(bool top=false,bool ceiling=false){
  for(int i=-4;i<4;i++)for(int j=0;j<(top?4:6);j++)
   Box(i+.5f,-.10f,j+.5f,.994f,.097f,.994f, ((i+j)&1)==0?0x536688:0x495c80);
  float wall=top?.35f:3.9f;
  Box(0,0,top?4.08f:5.93f,8,wall,.14f,0x586293);
  foreach(int k in new int[]{-1,1}){
   Box(4*k,0,2.95f,.10f,wall,5.9f,0x355d7d);
   Box(3.0f*k,0,0,2,wall,.1f,0x144257);
  }
  if(ceiling){
   Box(0,3.7f,3,8,.1f,6,0x8fcce1);
   Box(0,3.6f,3,1.2f,.08f,4,cream);
   Box(0,0,-2.31f,4,4,.06f,0x29546b);
   Box(0,0,-2.19f,1.2f,2.38f,.09f,0xd78250);
   Box(.37f,.95f,-2.08f,.14f,.16f,.09f,gold);
   Box(0,-.22f,-1.2f,8,.20f,2.48f,0x526a84);
  }
  if(!top){
   for(int i=-5;i<=5;i++)Box(.65f*i,.12f,5.78f,.025f,3.54f,.08f,0x6e87b1);
   Box(0,.03f,5.71f,7.92f,.13f,.12f,ink);
   Box(-.95f,.16f,5.31f,2.4f,.58f,.85f,0xb67a49);
   Box(-.95f,.69f,5.31f,2.5f,.07f,.88f,0xffcf94);
   for(int j=0;j<3;j++)Box(-1.79f+j*.84f,.26f,4.87f,.69f,.32f,.03f,0xe59756);
   Box(.32f,1.18f,5.67f,1.74f,1.38f,.1f,ink);
   Box(.32f,1.24f,5.58f,1.62f,1.26f,.08f,0x87cee2);
   Ball(P(.62f,2.12f,5.52f),.225f,0xffe389);
   Tri(P(-.47f,1.24f,5.4f),P(.32f,2.06f,5.4f),P(1.12f,1.24f,5.4f),0x298180);
   Box(1.55f,.01f,3.66f,.50f,2.63f,.60f,0x17746e);
   for(int i=0;i<6;i++)Box(1.55f,.13f+.41f*i,3.329f,.50f,.08f,.06f,0x70dfc9);
   for(int k=-1;k<=1;k+=2){
    Tube(P(2.42f*k,3.65f,4.4f),P(2.42f*k,2.1f,4.4f),.025f,.025f,ink);
    Ball(P(2.42f*k,2.17f,4.4f),.22f,0xffe7a1);
   }
  }
  Pot(-1.75f,3.18f,1.04f);
  Pot(2.89f,1.86f,.79f);
  Pot(-2.87f,1.2f,.67f);
 }
 static void Frame(){
  Box(0,0,0,4.22f,.13f,.16f,gold);
  Box(0,2.72f,0,4.22f,.10f,.16f,gold);
  foreach(int k in new[]{1,-1})Box(k*2.05f,0,0,.1f,2.78f,.16f,gold);
 }
 static void Glass(int kind,Texture tx=null){
  Pass(kind,tx);GL.Begin(GL.TRIANGLES);
  if(kind==6)Quad(P(-4,0,.02f),P(4,0,.02f),P(4,0,3.94f),P(-4,0,3.94f),white);
  else Quad(P(-2,.12f),P(2,.12f),P(2,2.72f),P(-2,2.72f),white);
  GL.End();
 }
 static void Room(Shot s,bool human=true,bool old=false){
  Studio();if(human)Person(s,old);
 }
 static void Reflect(Shot s,RenderTexture image,bool old=false,bool testBox=false,bool clip=true,bool human=true){
  Begin(image);Front(true,s.eye,clip?4.001f:.05f);
  Pass(0);GL.Begin(GL.TRIANGLES);Room(s,human,old);
  if(testBox){
   Box(0,.65f,-.96f,.88f,.86f,.65f,0xe04392);
   Box(0,1.01f,-.97f,.89f,.12f,.69f,0xffdf82);
  }
  GL.End();
 }
 static void Walk(Shot s){
  bool duplicate=s.view==1,photo=s.view==8,ssr=s.view==9,wet=s.mode==6;
  if(ssr){
   Begin(aux);Front(false,0,.05f,wet);Pass(0);GL.Begin(GL.TRIANGLES);
   if(!wet)Studio();
   Person(s);GL.End();
  }else if(!duplicate&&!photo)Reflect(s,aux);
  Begin(main);Front(false,s.eye,.05f,wet);Pass(0);GL.Begin(GL.TRIANGLES);
  if(wet){
   Box(0,-.22f,-.1f,8,.20f,8,0x18465f);
   Box(0,0,0,10,3,.06f,0x376687);
   Pot(-1.68f,0,1);Pot(1.72f,0,.83f);
   Box(0,-.05f,s.z,2.6f,.065f,.78f,0xca9258);
   Person(s);
  }else{
   Room(s);Frame();
   if(duplicate){
    GL.End();GL.PushMatrix();
    GL.modelview=GL.modelview*Matrix4x4.Scale(P(1,1,-1));
    GL.Begin(GL.TRIANGLES);Room(s);GL.End();GL.PopMatrix();return;
   }
  }
  GL.End();
  if(photo)Glass(3);
  else if(ssr)Glass(wet?6:5,aux);
  else Glass(1,aux);
 }
 static void Cam(float z,int c){
  float side=Sign(z);
  Box(0,.45f,z,.66f,.46f,.4f,c);
  Tube(P(0,.67f,z),P(0,.67f,z-.41f*side),.12f,.24f,ink);
  Tube(P(0,.67f,z-.41f*side),P(0,.67f,z-.43f*side),.18f,.18f,cream);
  for(int j=-1;j<=1;j++)Tube(P(0,.54f,z),P(.24f*j,0,z+(j==0?.24f:-.12f)),.04f,.04f,c);
  for(int i=0;i<4;i++){
   V a=P(-.61f,.16f,(i+.5f)*side);
   Box(a.x,.1f,a.z,.035f,.10f,.92f,c);
   Tube(a-Z*.44f,a-Z*.44f+X*.16f,.025f,.025f,c);
   Tube(a+Z*.44f,a+Z*.44f+X*.16f,.025f,.025f,c);
  }
 }
 static void Overview(Shot s){
  Begin(main);Overhead(61,166+14*(s.id==7?s.alpha:1),9.74f,P(0,.61f,0));
  // Preserve screen right as we cut from the front to the overhead camera.
  GL.modelview=Matrix4x4.Scale(P(-1,1,1))*GL.modelview;
  Pass(0);GL.Begin(GL.TRIANGLES);
  Studio(true);Person(s);Frame();
  if(s.view==2){
   GL.End();GL.PushMatrix();GL.modelview=GL.modelview*Matrix4x4.Scale(P(1,1,-1));
   GL.Begin(GL.TRIANGLES);Studio(true);Person(s);GL.End();GL.PopMatrix();
  }else{
   Cam(4,gold);
   if(s.id>=13){
    Cam(-4,mint);
    float x=s.x-.27f,z=s.z,k=x*4/(4+z);
    V pos=P(k,1.06f,0),bag=P(x,1.06f,z);
    Tube(P(0,.70f,-4),pos,.031f,.031f,mint);
    Tube(pos,bag,.031f,.031f,mint);
    Ball(pos,.085f,cream);
    Tube(pos,P(0,.70f,4),.027f,.027f,gold);
   }
   GL.End();
  }
 }
 static void Lights(Shot s){
  Begin(main);Overhead(90,0,7.48f,P(0,0,1.75f));
  GL.modelview=Matrix4x4.Scale(P(1,-1,1))*GL.modelview;
  Pass(0);GL.Begin(GL.TRIANGLES);
  Box(0,-.25f,1.75f,7.4f,.24f,7.4f,0x192c48);
  Box(0,0,0,4,.07f,.09f,gold);
  float W(float z)=>s.mode==0?(4-z)*Tan(PI/6):(4+z)*.5f;
  int hit=s.mode==0?3:2;
  for(int j=0;j<2;j++)for(int i=0;i<4;i++){
   float a=j*1.5f+.25f,b=a+1.5f,u=i*.5f-1;
   V p=P(u*W(a),.01f,a),q=P((u+.5f)*W(a),.01f,a),r=P((u+.5f)*W(b),.01f,b),h=P(u*W(b),.01f,b);
   bool match=j==1&&i==hit&&s.id>=20;
   Quad(p,q,r,h,match?0x995724:0x254a6b);
   void Side(V c,V d)=>Tube(c+Y*.04f,d+Y*.04f,.012f,.012f,match?cream:0x91ccec);
   Side(p,q);Side(q,r);Side(r,h);Side(h,p);
   if(j==1){
    V center=(r+h)*.5f+Z*.18f;
    for(int k=0;k<=i;k++)Ball(center+X*((k-i*.5f)*.072f),.027f,match?gold:white);
   }
  }
  void Lamp(float x,float z,float r,int c){
   V o=P(x,.16f,z);Ball(o,.106f,c);
   for(int k=0;k<48;k++){
    V Radius(int j)=>P(Cos(j*PI/24)*r,0,Sin(j*PI/24)*r);
    Tube(o+Radius(k),o+Radius(k+1),.014f,.014f,c,5);
   }
  }
  Lamp(-.82f,1.35f,.34f,mint);Lamp(.66f,2.58f,.2f,gold);Lamp(1.74f,2.22f,.31f,0xea88ff);
  if(s.mode==0){Box(0,.15f,4,.62f,.37f,.36f,gold);Tube(P(0,.35f,4),P(0,.35f,3.67f),.10f,.17f,0xffe497);}
  else for(int k=-1;k<=1;k++){
   Tube(P(k*1.42f,.1f,-1.16f),P(k*2,.1f,0),.024f,.024f,mint);
  }
  GL.End();
 }
 static void Compare(Shot s){
  if(s.id<=26){
   Reflect(s,full);Reflect(s,small);
   float u=.5f+(s.x-.27f)*.8660254f/6;
   Begin(main);
   Panel(full,.018f,.259f,.473f,.473f,u,.51f,.108f);
   Panel(small,.51f,.259f,.473f,.473f,u,.51f,.108f);
  }else if(s.id<29){
   Reflect(s,full);Reflect(s,last,true);
   Begin(main);
   Panel(full,.018f,.259f,.473f,.473f,.55f,.51f,.215f);
   Panel(last,.51f,.259f,.473f,.473f,.55f,.51f,.215f);
  }else{
   Reflect(s,full,false,true,false);Reflect(s,last,false,true,true);
   Begin(main);
   Panel(full,.018f,.259f,.473f,.473f,.5f,.51f,.65f);
   Panel(last,.51f,.259f,.473f,.473f,.5f,.51f,.65f);
  }
 }
 static void Cube(){
  cube=new Cubemap(384,TextureFormat.RGBAHalf,false);
  var read=new Texture2D(384,384,TextureFormat.RGBAHalf,false,true);
  V[] forward={X,-X,Y,-Y,Z,-Z}, up={Y,Y,-Z,Z,Y,Y};
  for(int i=0;i<6;i++){
   faces[i]=Target(384);Begin(faces[i]);
   GL.LoadProjectionMatrix(Matrix4x4.Perspective(90,1,.025f,16));
   GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(P(0,1.05f,.1f),Quaternion.LookRotation(forward[i],up[i]),V.one).inverse;
   Pass(0);GL.Begin(GL.TRIANGLES);Studio(false,true);GL.End();
   read.ReadPixels(new Rect(0,0,384,384),0,0,false);
   var pixels=read.GetPixels();
   for(int j=0;j<192;j++)for(int k=0;k<384;k++){
    int a=j*384+k,b=(383-j)*384+k;
    Color tmp=pixels[a];pixels[a]=pixels[b];pixels[b]=tmp;
   }
   cube.SetPixels(pixels,(CubemapFace)i);
  }
  cube.Apply(false);O.DestroyImmediate(read);
  mat.SetTexture("_Room",cube);
 }
 static void Photos(Shot s){
  Begin(main);
  for(int i=0;i<6;i++)if(i<=s.mode){
   Panel(faces[i],.023f+(i%3)*.32f,.507f-(i/3)*.32f,.308f,.308f);
  }
 }
 static void Knob(Shot s){
  Begin(main);Front(false,s.eye);Pass(0);
  GL.Begin(GL.TRIANGLES);
  Box(0,-2,.2f,7,7,1,0x9b5a3e);
  for(int i=-5;i<=5;i++)Box(i*.36f,-1,.71f,.012f,5,.03f,0x70383a);
  Box(0,-.37f,.81f,1.34f,2.83f,.3f,ink);
  Box(0,-.31f,1,.99f,2.74f,.1f,0xd09846);
  Tube(P(0,1.05f,1),P(0,1.05f,2.25f),.39f,.23f,cream);
  GL.End();
  Pass(4);GL.Begin(GL.TRIANGLES);
  V Pt(int j,int k){
   float a=j*PI/64,b=k*PI/64;
   return P(0,1.05f,2.4f)+P(Cos(a)*Cos(b),Sin(a),Cos(a)*Sin(b))*.51f;
  }
  for(int i=-32;i<32;i++)for(int k=0;k<128;k++)
   Quad(Pt(i,k),Pt(i+1,k),Pt(i+1,k+1),Pt(i,k+1),white);
  GL.End();
 }
 static void Draw(Shot s){
  mat.SetFloat("_Fade",s.id==42?s.alpha:0);
  mat.SetFloat("_Reveal",s.id==37?s.alpha:1);
  if(s.view==2||s.view==3)Overview(s);
  else if(s.view==4)Lights(s);
  else if(s.view==5)Compare(s);
  else if(s.view==6)Photos(s);
  else if(s.view==7)Knob(s);
  else if(s.id==35){
   Reflect(s,aux,false,false,true,false);
   Begin(full);Front(false,s.eye);Pass(0);GL.Begin(GL.TRIANGLES);Studio();Frame();GL.End();Glass(3);
   Begin(main);
   Panel(aux,.018f,.259f,.473f,.473f,.5f,.53f,.48f);
   Panel(full,.51f,.259f,.473f,.473f,.5f,.53f,.48f);
  }
  else if(s.id==41||s.id==42){
   // Two actual renders, same pose: outside the front view, still inside the reflected view.
   Reflect(s,full);
   Begin(aux);Front();Pass(0);GL.Begin(GL.TRIANGLES);Room(s);GL.End();
   Begin(last);Front();Glass(5,aux);
   Begin(main);
   Panel(full,.018f,.259f,.473f,.473f,.73f,.5f,.386f);
   Panel(last,.51f,.259f,.473f,.473f,.73f,.5f,.386f);
  }
  else Walk(s);
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG030_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG030_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/mirror030-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  string[] inputs=File.ReadAllLines(path+".txt");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  actor=new Walker(inputs);
  mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/Mirror030.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",new[]{actor.info,"eye=4 halfWidth=2 FOV=60 distance=linear-m in alpha","D4 512 256 oldStep=previous-frame","D5 6 x 384","D6 1080 color+depth"});
  main=Target(1080);aux=Target(1080);full=Target(512);small=Target(256);last=Target(512);
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  GL.PushMatrix();Cube();GL.PopMatrix();
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,id,view,mode,t,x,z,step,prev,oldStep,eye,alpha,turn");
   foreach(string row in File.ReadLines(path+".jsonl")){
    Shot s=JsonUtility.FromJson<Shot>(row);
    GL.PushMatrix();Draw(s);GL.PopMatrix();
    if(RenderTexture.active!=main)throw new Exception("Wrong surface");
    read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
    File.WriteAllBytes(path+$"/{n:D5}.png",read.EncodeToPNG());
    string[] coords={Num(s.t),Num(s.x),Num(s.z),Num(s.step),Num(s.prev),Num(s.oldStep),Num(s.eye),Num(s.alpha),Num(s.turn)};
    log.WriteLine($"{n},{s.id},{s.view},{s.mode},"+string.Join(",",coords));n++;
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;
  foreach(var t in faces.Concat(new[]{main,aux,full,small,last})){t.Release();O.DestroyImmediate(t);}
  foreach(O o in new O[]{mat,read,cube})O.DestroyImmediate(o);
  File.WriteAllText(path+"/done.txt",Application.unityVersion+" "+n);
 }
}
