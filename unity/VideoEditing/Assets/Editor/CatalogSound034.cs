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

// A listening lab: spectrum, moving source, echoes, occlusion.
public class CatalogSound034 {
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
 static string Num(float x)=>x.ToString("F5",System.Globalization.CultureInfo.InvariantCulture);

 static Material mat;
 static RenderTexture main;
 static RenderTexture Target(int size){
  var r=new RenderTexture(size,size,24,RenderTextureFormat.ARGBHalf,RenderTextureReadWrite.Linear);
  r.filterMode=FilterMode.Point;r.wrapMode=TextureWrapMode.Clamp;r.Create();return r;
 }
 static void Begin(RenderTexture dest,int bg=0x13253d){
  RenderTexture.active=dest;GL.sRGBWrite=false;
  Color c=Tint(bg);c.a=0;
  GL.Clear(true,true,c);
 }
 static void Overhead(float pitch,float yaw,float width,V focus){
  Quaternion q=Quaternion.Euler(pitch,yaw,0);
  float h=width/2;
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-h,h,-h,h,1,160));
  GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(focus-60*(q*Z),q,V.one).inverse;
 }
 [Serializable] public class Shot {
  public int id,view,tone;
  public float t;
 }
 static int tone;
 static float A(float x)=>SmoothStep(0,1,Clamp01(x));
 class Model {
  struct Face { public V a,b,c; public float light; }
  Face[] facets;
  public V size;
  public Model(string path){
   var obj=AssetDatabase.LoadAssetAtPath<GameObject>(path);
   if(!obj)throw new InvalidDataException(path);
   var list=new List<Face>(); var bounds=new Bounds();
   foreach(var part in obj.GetComponentsInChildren<MeshFilter>(true)){
    var mesh=part.sharedMesh;
    V[] pts=mesh.vertices.Select(x=>part.transform.TransformPoint(x)).ToArray();
    int[] triangles=mesh.triangles;
    for(int k=0;k<triangles.Length;k+=3){
     V a=pts[triangles[k]],b=pts[triangles[k+1]],c=pts[triangles[k+2]];
     if(list.Count==0)bounds=new Bounds(a,V.zero);
     bounds.Encapsulate(a);bounds.Encapsulate(b);bounds.Encapsulate(c);
     V n=V.Cross(b-a,c-a).normalized;
     list.Add(new Face{a=a,b=b,c=c,light=.76f+.31f*V.Dot(P(-.4f,1,-.56f).normalized,n)});
    }
   }
   size=bounds.size;
   if(list.Count==0||Min(size.x,Min(size.y,size.z))<.0001f)throw new InvalidDataException("Degenerate model");
   V floor=bounds.center-Y*size.y*.5f;
   for(int j=0;j<list.Count;j++){
    var f=list[j];f.a-=floor;f.b-=floor;f.c-=floor;list[j]=f;
   }
   facets=list.ToArray();
  }
  public string Info()=>facets.Length+" "+size.ToString("F3");
  public void At(V center,float width,float height,float depth,int color,bool vehicle=false){
   bool rotate=size.z>size.x;
   var q=Quaternion.Euler(0,rotate?90:0,0);
   var scale=P(width/(rotate?size.z:size.x),height/size.y,depth/(rotate?size.x:size.z));
   var m=Matrix4x4.TRS(center,Quaternion.identity,scale)*Matrix4x4.Rotate(q);
   foreach(var f in facets){
    var a=m.MultiplyPoint3x4(f.a);var b=m.MultiplyPoint3x4(f.b);var c=m.MultiplyPoint3x4(f.c);
    int shade=color;
    if(vehicle){
     var p=(a+b+c)/3-center;
     if(p.y<height*.37f&&Abs(p.x)>.2f*width)shade=ink;
     if(p.y>height*.57f&&p.y<height*.93f)shade=0x376588;
    }
    Tri(a,b,c,shade,f.light);
   }
  }
 }
 static Model[] models;
 static void Ring(V center,float r,float w,int color,float scale=1){
  V last=center+X*r;
  for(int j=1;j<=56;j++){
   float a=j*(PI/28);
   V p=center+(X*Cos(a)+Z*Sin(a))*r;
   Quad(last,p,center+(p-center)*(1-w/r),center+(last-center)*(1-w/r),color,scale);
   last=p;
  }
 }
 static void Platform(int floor,bool road=false){
  Box(0,-.28f,0,8.8f,.28f,road?4.5f:6.8f,floor);
  if(!road){
   for(int i=-4;i<=4;i++)Box(i,.002f,0,.018f,.003f,6.8f,0x49647d);
   for(int j=-3;j<=3;j++)Box(0,.002f,j,8.8f,.003f,.018f,0x49647d);
  }else{
   for(int i=-4;i<5;i++)Box(i,.01f,-1.15f,.52f,.01f,.07f,cream);
   for(int i=-1;i<=1;i+=2)Box(0,.005f,i*2.06f,8.8f,.01f,.1f,0xd8c58c);
  }
 }
 static void Footfall(Shot s,float advance){
  if(s.tone==0){Boot(advance);return;}
  Boot(.61f*A(-s.t));
  if(s.t>=0&&s.t<.36f){
   Ring(P(-2.5f,.052f,-.6f),.67f+s.t*2.3f,.09f,gold,1-.62f*s.t);
  }
 }
 static void Boot(float height){
  V pos=P(-2.71f,.02f+height,-.6f);
  Box(pos.x-.21f,pos.y+.34f,pos.z,.67f,1.2f,.68f,red);
  Box(pos.x-.21f,pos.y+1.35f,pos.z,.78f,.22f,.78f,0xff8c49);
  Box(pos.x+.23f,pos.y+.13f,pos.z,1.54f,.43f,.78f,0xf27335);
  Box(pos.x+.23f,pos.y,pos.z,1.61f,.15f,.83f,cream);
  for(int i=0;i<3;i++)Box(pos.x+.18f*i+.18f,pos.y+.55f,pos.z,.07f,.045f,.75f,cream);
 }
 // A fixed monitor at the receiving end.
 static void Listener(float lit){
  int c=lit>.05f?mint:blue;
  V m=P(2.81f,.92f,-.6f);
  Tube(m-Y*.9f,m-Y*.75f,.59f,.56f,c);
  Tube(m-Y*.8f,m,.11f,.11f,cream);
  Ball(m+Y*.24f,.42f,0x82dcef);
  V prev=m-X*.63f;
  for(int i=1;i<=16;i++){
   float t=PI*i/16;
   V next=m-.63f*X*Cos(t)+.91f*Y*Sin(t);
   Tube(prev,next,.078f,.078f,white);prev=next;
  }
  for(int i=-1;i<=1;i+=2){
   V center=m+X*(.61f*i);
   Tube(center-.13f*X,center+.13f*X,.31f,.31f,c);
  }
  if(lit>.05f)Ring(P(m.x,.05f,m.z),.62f+lit*.46f,.065f,mint);
 }
 static void Beam(V a,V b,float progress,int tint,float weight=.045f){
  if(progress<=0)return;
  V end=V.Lerp(a,b,progress);
  Tube(a,end,weight,weight,tint);
  Ball(end,weight*2.4f,white);
 }
 static void Bands(Shot s){
  Platform(0x2f4863);
  for(int j=-1;j<=1;j+=2)models[0].At(P(3.67f*j,0,2.4f),.67f,.94f,.67f,0xff942b);
  float t=s.t;
  Footfall(s,s.id==3? .75f*A(t):0);
  Listener(t>.51f?1-A(2*t-1):0);
  if(t<0)return;
  float radius=.32f+t*5.24f;
  for(int k=0;k<3;k++){
   float r=radius-k*.52f;
   if(r<.15f)continue;
   V prev=V.zero;
   for(int j=0;j<=20;j++){
    float a=(j-10)*.052f;
    V p=P(-2.42f,.12f,-.6f)+r*(X*Cos(a)+Z*Sin(a));
    if(j!=0)Tube(prev,p,tone==1? .07f:.042f,tone==1? .07f:.042f,k==1?gold:mint,8);
    prev=p;
   }
  }
 }
 static void Traffic(Shot s){
  Platform(0x344a62,true);
  float t=s.t;
  int dir=tone==4?1:tone==6?-1:0;
  float car=-1.65f+dir*(t-.5f)*1.65f;
  V source=P(car,.075f,.1f);
  // Successive circles stay centred where the car was when it emitted each pulse.
  // Motion is exaggerated and slowed. The real tone calculation uses 28 and 343 m/s.
  float phase=t*5;
  for(int k=FloorToInt(phase)-5;k<=FloorToInt(phase);k++){
   float pos=-1.65f+dir*(k*.2f-.5f)*1.65f;
   float r=(phase-k)*1.13f;
   if(r<.08f)continue;
   V c=P(pos,.07f,.1f);
   V prev=c+r*X;
   for(int j=1;j<=72;j++){
    float a=j*(PI/36);
    V p=c+(X*Cos(a)+Z*Sin(a))*r;
    if(Abs(p.x)<4.4f && Abs(p.z)<2.23f && Abs(prev.x)<4.4f && Abs(prev.z)<2.23f)
     Tube(prev,p,.038f,.038f,dir==0?white:dir>0?mint:gold,6);
    prev=p;
   }
  }
  models[1].At(source,2.65f,1.15f,1.34f,red,true);
  for(int axle=-1;axle<=1;axle+=2){
   V hub=source+X*(axle*.84f)+.255f*Y-.66f*Z;
   Tube(hub,hub-.105f*Z,.277f,.277f,0x101828,20);
   Tube(hub-.116f*Z,hub-.144f*Z,.155f,.155f,cream,18);
   V spoke=P(Cos(t*dir*6),Sin(t*dir*6))*.15f;
   Tube(hub-.159f*Z-spoke,hub-.159f*Z+spoke,.024f,.024f,ink,8);
  }
  Listener(1-Abs(2*(phase-Floor(phase))-1));
  if(dir!=0){
   V tail=P(car-dir*.88f,2.26f,.1f),tip=tail+X*dir*1.78f;
   Tube(tail,tip,.071f,.071f,gold);
   Tube(tip-X*.37f*dir,tip,.21f,.008f,gold);
  }
 }
 static void Hall(Shot s){
  Platform(0x344a62);
  float t=s.t;
  bool open=tone==9;
  bool soft=tone==8;
  int i=s.id;
  if(!open){
   for(int k=-1;k<2;k++)models[2].At(P(2.8f*k,0,3.16f),2.78f,1.57f,.4f,soft?teal:0xa7bddd);
   if(soft)for(int k=-7;k<=7;k++)Box(.54f*k,.12f,2.82f,.43f,1.38f,.26f,k%2==0?mint:teal);
  }
  V a=P(-2.42f,.55f,-.6f),b=P(2.81f,.55f,-.6f),wall=P(.195f,.55f,soft?2.68f:2.95f);
  Footfall(s,i==20? .61f*A(t):0);
  float direct=s.tone==0?(i==22?A(t):1):A(t*12);
  float path=s.tone==0?(i==22?0:i==23?A(t):1):A(t*6);
  float energy=Exp(-(soft?10:3)*t);
  Listener(t<0?0:i==22?(t>=.96f?1:0):open?1-t:energy);
  Beam(a,b,direct,mint);
  if(!open){
   int color=soft?0x947963:gold;
   Beam(a,wall,2*path,color);
   Beam(wall,b,2*path-1,color,soft? .022f:.055f);
   if(path>=.5f)Ball(wall,.16f,color);
   if(i!=22&&i!=23)for(int j=0;j<3;j++){
    float r=2.95f*t-.51f*j;
    if(r>.12f && r<2.5f && energy>.07f)
     Ring(P(2.1f,.06f,-.46f),r,.045f,color,.4f+.6f*energy);
   }
  }
 }
 static void Screen(Shot s){
  Platform(0x344a62);
  bool blocked=tone==10;
  Footfall(s,0);
  Listener(s.t<0?0:blocked? .25f:.84f);
  if(blocked){
   for(int j=-1;j<=1;j++)models[3].At(P(0,0,1.65f*j),.43f,2.1f,1.6f,0xdd743c);
   Box(0,2.1f,0,.57f,.13f,4.98f,cream);
  }
  V a=P(-2.42f,.55f,-.6f),b=P(2.81f,.55f,-.6f);
  Beam(a,blocked?P(-.23f,.55f,-.6f):b,A(s.t*2.2f),blocked?gold:mint);
  if(blocked&&s.t>.38f){
   Ball(P(-.25f,.55f,-.6f),.18f,red);
   for(int i=0;i<6;i++)Box(.5f+.37f*i,.56f,-.6f,.17f,.042f,.06f,0x8cc6d2);
  }
 }
 static void Draw(Shot s){
  tone=s.tone;
  if(tone==0)tone=s.id<=9?(s.id<=5?1:s.id<=7?2:3):
   (s.id==11?5:s.id==12||s.id==14||s.id==15?4:s.id<=17?6:s.id<=26?7:s.id==27?8:s.id==28?9:10);
  Begin(main);
  Overhead(s.view==2?41:46,s.view==4?-24:-9,s.view==4?11.6f:10.5f,P(0,.34f,0));
  if(!mat.SetPass(0))throw new Exception("No colour pass");
  GL.Begin(GL.TRIANGLES);
  switch(s.view){
   case 1:Bands(s);break;
   case 2:Traffic(s);break;
   case 3:Hall(s);break;
   case 4:Screen(s);break;
  }
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG034_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG034_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))
   throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/sound034-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  string[] entries=File.ReadAllLines(path+".txt");
  models=entries.Select(pathName=>new Model(pathName)).ToArray();
  var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/Grass032.shader");
  if(!shader||!shader.isSupported||ShaderUtil.ShaderHasError(shader))throw new Exception("Colour shader unavailable");
  mat=new Material(shader);
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",models.Select(m=>m.Info()));
  main=Target(1080);
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,id,view,t,tone,enclosed");
   foreach(string text in File.ReadLines(path+".jsonl")){
    Shot s=JsonUtility.FromJson<Shot>(text);
    GL.PushMatrix();Draw(s);GL.PopMatrix();
    RenderTexture.active=main;
    read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
    File.WriteAllBytes(path+$"/{n:D5}.png",read.EncodeToPNG());
    log.WriteLine(string.Join(",",n,s.id,s.view,Num(s.t),tone,(tone==7||tone==8||tone==10)?1:0));
    n++;
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;
  main.Release();
  foreach(var o in new O[]{main,read,mat})O.DestroyImmediate(o);
  File.WriteAllText(path+"/done.txt",Application.unityVersion+" "+n);
 }
}
