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

// One bicycle timeline observed by two orthographic cameras with equal fields of view.
public class CatalogRide035 {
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
 [Serializable] public class Shot {
  public int view,tick,speed;
  public float bike,upper,lower,width;
 }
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
  public void At(V center,float width,float height,float depth,int color,bool bicycle=false){
   bool rotate=size.z>size.x;
   var q=Quaternion.Euler(0,(rotate?90:0)+(bicycle?180:0),0);
   var scale=P(width/(rotate?size.z:size.x),height/size.y,depth/(rotate?size.x:size.z));
   var m=Matrix4x4.TRS(center,Quaternion.identity,scale)*Matrix4x4.Rotate(q);
   foreach(var f in facets){
    var a=m.MultiplyPoint3x4(f.a);var b=m.MultiplyPoint3x4(f.b);var c=m.MultiplyPoint3x4(f.c);
    int shade=color;
    Tri(a,b,c,shade,f.light);
   }
  }
 }
 static Model[] models;
 static void Wheel(float x,float angle){
  V p=P(x,.34f,-.07f);
  for(int i=0;i<12;i++){
   float a=angle+i*PI/6;
   V r=X*Cos(a)+Y*Sin(a);
   Tube(p,p+.30f*r,.012f,.012f,i==0?gold:0xdaedf1,5);
   if(i==0)Ball(p+.235f*r,.057f,red);
  }
  Tube(p-Z*.04f,p+Z*.04f,.066f,.066f,navy,12);
 }
 static void Cyclist(float x){
  const int skin=0xffcf98,shirt=0xce2149;
  float a=-x/.36f;
  models[1].At(P(x,0,0),2,1.42f,.58f,0x142e49,true);
  Wheel(x-.64f,a);Wheel(x+.64f,a);
  float sway=.025f*Sin(a);
  V hip=P(x-.27f,1.11f+sway,-.015f),neck=hip+P(.435f,.508f);
  Tube(P(x-.25f,.50f),hip,.044f,.044f,ink);
  Tube(hip-Y*.11f-X*.18f,hip-Y*.11f+X*.14f,.062f,.062f,ink);
  Tube(P(x+.60f,.59f),P(x+.51f,1.32f),.045f,.038f,navy);
  Tube(P(x+.51f,1.32f,-.21f),P(x+.51f,1.32f,.21f),.043f,.043f,navy);
  for(int k=-1;k<=1;k+=2){
   float z=k*.14f;
   V foot=P(x+.18f*k*Cos(a*.42f),.42f+.18f*k*Sin(a*.42f),z);
   V start=hip+Z*(z+.015f);
   V reach=foot-start;
   V knee=(start+foot)*.5f+P(-reach.y,reach.x).normalized*Sqrt(Max(.0001f,.48f*.48f-reach.sqrMagnitude/4));
   Tube(P(x,.42f,z),foot,.026f,.026f,ink);
   Tube(hip,knee,.127f,.085f,navy);
   Tube(knee,foot,.078f,.058f,0x2e4568);
   Tube(foot-X*.08f,foot+X*.16f,.061f,.068f,white);
   V hand=P(x+.51f,1.32f,z);
   V elbow=neck+P(.098f,-.261f,z);
   Tube(neck,elbow,.119f,.08f,shirt);Tube(elbow,hand,.07f,.048f,skin);
   Ball(hand,.069f,ink);
  }
  Tube(hip,neck,.177f,.21f,shirt);Ball(hip,.17f,navy);
  Tube(hip+P(-.11f,.2f),neck+P(-.19f,-.01f),.14f,.16f,0x254980);
  V head=neck+P(.12f,.24f);
  Ball(head,.20f,skin);Ball(head+P(-.03f,.10f),.216f,red);
  Box(head.x+.09f,head.y+.035f,0,.41f,.063f,.44f,white);
  Ball(head+P(.116f,-.035f,-.164f),.037f,ink);
  Tube(head+P(-.16f,.035f),head+P(-.37f,-.1f+sway),.105f,.065f,navy);
 }
 static void Cone(float left){
  Box(left+.42f,.015f,1.1f,.84f,.12f,.82f,0xff6414);
  models[0].At(P(left+.42f,.12f,1.1f),.81f,1.32f,.81f,0xff6512);
  Tube(P(left+.42f,.57f,1.1f),P(left+.42f,.76f,1.1f),.28f,.236f,white,18);
 }
 static void Landscape(Shot s,float cam){
  bool room=s.view==3,end=s.view==4;
  float right=end?24:50;
  Box((right-30)/2,-1,0,right+30,1,7,0x406486);
  Box((right-30)/2,-.015f,-2.6f,right+30,.03f,.11f,0xa0d9e8);
  if(room){
   Box(1.5f,0,3.1f,45,5,.2f,0x527a9f);
   Box(34,0,3.1f,20,5,.2f,0x236963);
   for(int i=8;i<35;i+=2){
    if(i==24)continue;
    models[2].At(P(i,0,2.86f),1.93f,3.8f,.25f,i<24?0x729ec0:0x47c2a6);
    Box(i,2.55f,2.62f,1.17f,.16f,.12f,i<24?0xaad6ee:0xffeea8);
   }
   Box(23.88f,0,1.83f,.24f,3.45f,.31f,ink);
   Box(23.88f,0,1.59f,.24f,3.45f,.13f,gold);
   Box(23.88f,3.27f,0,.24f,.21f,4.1f,gold);
   Box(23.88f,.014f,0,.24f,.017f,4.2f,gold);
   for(int j=0;j<3;j++){
    V p=P(25.56f+j*.84f,1.50f,1.72f);
    Tube(p,p+P(-.31f,.35f),.085f,.085f,gold);Tube(p,p+P(-.31f,-.35f),.085f,.085f,gold);
   }
  }else{
   for(int i=FloorToInt(cam)-10;i<=cam+9;i++){
    if(i%4==0){
     float h=2.55f+.77f*Sin(i*8.2f);
     Tube(P(i,-1,6),P(i,h,6),3,.02f,0x5992ac,6);
    }
    if(i%3==0&&(!end||i<24)){
     float h=1.26f+.69f*Sin(i*1.7f+.6f);
     Tube(P(i,0,3.1f),P(i,h,3.1f),.095f,.075f,0x315d72,8);
     Tube(P(i,h*.4f,3.1f),P(i,h+.55f,3.1f),.57f,.017f,i%2==0?0x218f8c:0x39abaa,9);
    }
   }
   if(!end)Box(cam,0,2.42f,13,.3f,.18f,0x829fb4);
   if(s.view==1)Cone(18);
   if(end){
    Box(34,-2.5f,1,20,1.73f,13,0x4faccc);
    for(int i=25;i<34;i+=2)Box(i,-.759f,1.8f*Sin(i*3.7f),.95f,.03f,.12f,0xaeecfa);
    Cone(14.58f);Cone(20.58f);
    for(int k=-1;k<=1;k++)Box(23.85f,0,k*1.8f,.26f,2.1f,.23f,navy);
    for(int k=0;k<2;k++){
     Box(23.82f,.62f+.81f*k,0,.33f,.28f,4.08f,gold);
     for(int j=-2;j<=2;j++)Box(23.82f,.62f+.81f*k,j*.79f,.35f,.29f,.29f,ink);
    }
   }
  }
  for(int i=FloorToInt(cam-6);i<=cam+6&&i<right;i++){
   Box(i,.004f,-1.59f,.054f,.014f,i%3==0?.86f:.42f,i%3==0?gold:0xe0eff5);
   Box(i+.49f,.004f,-.56f,.42f,.008f,.083f,0x82a7c2);
  }
  Box(s.bike,.004f,.19f,1.98f,.012f,.39f,0x294663);
  Cyclist(s.bike);
 }
 static void Panel(Shot s,float cx,int y){
  GL.Viewport(new Rect(0,y,1080,540));
  Quaternion q=Quaternion.Euler(15,0,0);
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-6,6,-3,3,1,160));
  GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(P(cx,.91f,0)-60*(q*Z),q,V.one).inverse;
  if(!mat.SetPass(0))throw new Exception("No colour pass");
  GL.Begin(GL.TRIANGLES);Landscape(s,cx);GL.End();
 }
 static void Draw(Shot s){
  if(s.width!=12||s.view<1||s.view>4)throw new InvalidDataException("Bad input");
  Begin(main,0xb6e1ee);
  Panel(s,s.upper,540);Panel(s,s.lower,0);
  GL.Viewport(new Rect(0,0,1080,1080));
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG035_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG035_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))
   throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/ride035-"+key;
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
   log.WriteLine("frame,view,tick,speed,bike,upper,lower,width");
   foreach(string text in File.ReadLines(path+".jsonl")){
    Shot s=JsonUtility.FromJson<Shot>(text);
    GL.PushMatrix();Draw(s);GL.PopMatrix();
    RenderTexture.active=main;
    read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
    File.WriteAllBytes(path+$"/{n:D5}.png",read.EncodeToPNG());
    log.WriteLine(string.Join(",",n,s.view,s.tick,s.speed,Num(s.bike),Num(s.upper),Num(s.lower),Num(s.width)));
    n++;
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;
  main.Release();
  foreach(var o in new O[]{main,read,mat})O.DestroyImmediate(o);
  File.WriteAllText(path+"/done.txt",Application.unityVersion+" "+n);
 }
}
