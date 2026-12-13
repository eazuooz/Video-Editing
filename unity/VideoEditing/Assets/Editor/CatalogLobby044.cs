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

// 044. Track queues, rating gaps and changes under controlled match conditions.
public class CatalogLobby044 {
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
  public int view,tick,id,x0,y0,x1,y1,local;
 }
 static V origin,right,up,look;
 static float scale;
 static List<string> trace;
 static string Num(float x)=>x.ToString("F5",System.Globalization.CultureInfo.InvariantCulture);
 static void Mark(V v){
  trace.Add(Num(540+scale*V.Dot(v-origin,right)));
  trace.Add(Num(540-scale*V.Dot(v-origin,up)));
 }
 static void Camera(float pitch,float yaw,float size,V focus){
  Quaternion q=Quaternion.Euler(pitch,yaw,0);
  right=q*X;up=q*Y;look=q*Z;origin=focus;scale=1080/size;
  float h=size*.5f;
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-h,h,-h,h,1,1800));
  GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(focus-700*look,q,V.one).inverse;
  GL.Begin(GL.TRIANGLES);
 }
 const int sky=0x76c5eb,grass=0x33645e,shadow=0x23465a,bark=0x593e36,sand=0xe4ba7b;

 static readonly int[] clay=new int[32*8];
 static string Surface(string path){
  var source=AssetDatabase.LoadAssetAtPath<Material>(path);
  var tex=source.GetTexture("_BaseMap");
  if(tex==null)throw new Exception("Missing clay surface");
  var old=RenderTexture.active;
  var dst=RenderTexture.GetTemporary(32,8,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  Graphics.Blit(tex,dst);
  RenderTexture.active=dst;
  var small=new Texture2D(32,8,TextureFormat.RGB24,false,true);
  small.ReadPixels(new Rect(0,0,32,8),0,0);
  var sampled=small.GetPixels32();
  for(int i=0;i<clay.Length;i++)clay[i]=sampled[i].g;
  RenderTexture.active=old;RenderTexture.ReleaseTemporary(dst);
  O.DestroyImmediate(small);
  return source.name+" "+tex.name+" "+tex.width+" "+clay.Min()+" "+clay.Max();
 }
 static int Mix(int a,int b,float w){
  w=Clamp01(w);
  return (RoundToInt(Lerp(a>>16,b>>16,w))<<16)|(RoundToInt(Lerp((a>>8)&255,(b>>8)&255,w))<<8)|RoundToInt(Lerp(a&255,b&255,w));
 }
 const int paint=0x506780,road=0x384864,cyan=0x21bed8,orange=0xff7a37,plum=0xb28cfe;
 static void Car(float x,float z,int color,float k=1,float motion=0,bool side=false){
  Func<float,float,float,V> v=(u,h,d)=>side?P(x+k*d,h*k,z-k*u):P(x+k*u,h*k,z+k*d);
  Action<float,float,float,float,float,float,int> block=(u,h,d,w,b,l,c)=>{
    V p=v(u,h,d);Box(p.x,p.y,p.z,(side?l:w)*k,b*k,(side?w:l)*k,c);
  };
  Shadow(x+.12f*k,z-.12f*k,(side?1.64f:1.03f)*k,(side?1.03f:1.64f)*k,ink,.053f);
  block(0,.21f,-.1f,1.38f,.2f,2.3f,ink);
  block(0,.39f,-.25f,1.24f,.34f,1.87f,color);
  block(0,.53f,.79f,.56f,.15f,1.24f,color);
  block(0,.679f,.81f,.17f,.031f,1.2f,cream);
  block(0,.27f,1.36f,1.74f,.16f,.25f,white);
  block(0,.4f,-1.21f,.72f,.63f,.14f,ink);
  block(0,1,-1.2f,1.94f,.14f,.32f,color);
  block(0,1.15f,-1.2f,1.18f,.03f,.14f,cream);
  block(0,.37f,-1.26f,.4f,.14f,.12f,0xff4c3b);
  block(0,.7f,-.22f,.76f,.19f,.92f,ink);
  Ball(v(0,.94f,-.21f),.32f*k,white);
  block(0,.92f,-.009f,.58f,.2f,.21f,0x132c43);
  block(0,1.04f,-.003f,.42f,.04f,.21f,cyan);
  foreach(int j in new[]{-1,1}){
    block(.64f*j,.51f,-.35f,.22f,.24f,.84f,cream);
    block(.83f*j,.53f,.15f,.16f,.23f,.18f,color);
    foreach(int t in new[]{-1,1}){
      float d=t*.85f;
      Tube(v(.63f*j,.4f,d),v(1.02f*j,.4f,d),k*.35f,k*.35f,0x162035);
      Tube(v(1.025f*j,.4f,d),v(1.06f*j,.4f,d),k*.19f,k*.19f,cream);
      float roll=motion*6;
      Tube(v(.69f*j,.4f+.354f*Cos(roll),d+.354f*Sin(roll)),v(.96f*j,.4f+.354f*Cos(roll),d+.354f*Sin(roll)),.026f*k,.026f*k,paint);
    }
  }
 }
 static void Track(bool lengthwise){
  Box(0,-.48f,0,22,.47f,26,0x388779);
  Box(0,-.28f,0,14.08f,.28f,26,road);
  for(int x=0;x<32;x++)for(int j=0;j<8;j++){
    float k=clay[j*32+x]/255f;
    Box(-6.78f+x*.4375f,0,-10.5f+j*3,.438f,.007f,3.02f,Mix(road,0x617795,k*.48f));
  }
  foreach(int sign in new[]{-1,1}){
    for(int j=-10;j<=10;j++){
      Box(sign*7.03f,0,j,.32f,.12f,.99f,j%2==0?red:cream);
      Box(sign*6.74f,.02f,j,.09f,.02f,1,white);
      if(j%3==0){
        float d=sign*7.72f;
        Shadow(d,j-.16f,.5f,.6f,0x185454,.01f);
        Tube(P(d,0,j),P(d,1.14f,j),.52f,.08f,0x1d7d67,8);
        Tube(P(d,.64f,j),P(d,1.64f,j),.42f,.025f,0x43c195,8);
      }
    }
    Box(7.33f*sign,.1f,0,.11f,.16f,25,ink);
  }
  if(lengthwise)for(int lane=-1;lane<=1;lane++)
    for(int j=-8;j<=8;j++)Box(lane*3.4f,.018f,j*1.42f,.084f,.012f,.82f,0x91a0b3);
 }
 static void Checks(float z){
  for(int k=-16;k<16;k++)for(int j=0;j<2;j++)
    Box((k+.5f)*.42f,.021f,z+.4f*j,.42f,.02f,.4f,(k+j)%2==0?cream:ink);
 }
 static void Gate(float x,float z,float open){
  var p=P(x+1.24f,.75f,z);
  Box(p.x,0,z,.26f,1.13f,.34f,ink);
  Ball(p+Y*.54f,.22f,open>.55f?mint:red);
  var axis=(Y*Sin(open*1.46f)-X*Cos(open*1.46f))*.365f;
  for(int m=0;m<7;m++)Tube(p+m*axis,p+(m+1)*axis,.117f,.117f,m%2==0?white:(open>.55f?mint:red),8);
 }
 static void Lamp(float x,float z,int count){
  Box(x,.02f,z,2.65f,.34f,.92f,ink);
  for(int j=0;j<3;j++)Ball(P(x-.75f+j*.75f,.44f,z),.28f,count==3?mint:j<count?red:paint);
 }
 static void Rail(float x0,float x1,float z,float w,int c){
  Box((x0+x1)*.5f,.032f,z,Max(.01f,Abs(x1-x0)),.018f,w,c);
 }
 static void Draw(Shot s){
  trace.AddRange(new[]{s.id.ToString(),s.tick.ToString(),s.x0.ToString(),s.y0.ToString(),s.x1.ToString(),s.y1.ToString()});
  Camera(54,0,16.2f,V.zero);
  int i=s.id;
  float a=s.x0*.0001f,b=s.y0*.0001f,c=s.x1*.0001f,d=s.y1*.0001f,t=s.local*.0001f;
  Track(s.view<=2||s.view>=6);
  int[] team={gold,cyan,plum,orange};
  if(s.view<3){
   Checks(3.12f);
   for(int j=0;j<3;j++)Car(-5.1f+3.4f*j,b,i<=3?(j<2?cyan:orange):team[j],1,b);
   if(i>=4)Gate(5.1f,-.93f,0);
   if(i!=9&&i!=10)Car(c,d,i<=3?orange:i<=8?red:orange,1,d);
   if(i==6||i==7)for(int j=0;j<4;j++){
    float h=(j+1)*.41f;
    Box(1.7f+.4f*j,.08f,-3.95f+h*.5f,.29f,.28f,h,(i==6?t:1-t)>.24f*j?red:mint);
   }
   Lamp(0,5.55f,i<=3?3:2);
  }
  if(s.view==3){
   for(int j=-2;j<3;j++)Rail(-5.45f,5.45f,j*2, .055f,paint);
   for(int k=0;k<=4;k++)Box(-4.6f+k*2.3f,.01f,0,.06f,.018f,8.2f,paint);
   Rail(-5.45f,5.45f,-4,.12f,cream);
   Box(-4.6f,.026f,0,.13f,.04f,8.2f,cream);
   V prev=P(-4.6f,.13f,3);
   for(int j=1;j<=64;j++){
    float gap=400f*j/64;
    V p=P(-4.6f+gap*.023f,.13f,-4+14/(1+Pow(10,gap/400)));
    Tube(prev,p,.087f,.087f,p.x<=c+.01f?gold:mint,8);prev=p;
   }
   Box(c,.07f,(d-4)/2,.066f,.048f,d+4,gold);
   Car(c,d,gold,.76f,c,true);
   if(i==16)for(int j=0;j<2;j++)Box(.55f+1.92f*j,.1f,3,1.48f,.35f,j==0?1.5f:.75f,j==0?mint:cream);
  }
  if(s.view==4){
   for(int j=0;j<3;j++){
    float z=3.95f-3.95f*j;
    int when=j==0?22:23+j;
    float x=i<when?a:i==when?c:a+(j==0?2.1f:j==1?-2.1f:-6.3f);
    Rail(-5.85f,5.85f,z,2.56f,ink);
    for(int k=-3;k<=1;k++)Box(a+k*2.1f,.069f,z,.064f,.03f,2.54f,k==0?cream:paint);
    int color=j==0?mint:j==1?gold:red;
    Box((x+a)/2,.09f,z,Max(.03f,Abs(x-a)),.03f,.53f,color);
    Car(x,z,i>=when?color:0x839aba,.64f,x,true);
   }
  }
  if(s.view==5){
   for(int j=0;j<2;j++){
    float x=j==0?a:c,z=j==0?b:d;
    float w=Lerp(1,j==0?3.62f:1.05f,i<30?0:i==30?t:1);
    Rail(-6.54f,6.54f,z,3.15f,ink);
    Rail(x-w,x+w,z,2.27f,j==0?0x96602c:teal);
    foreach(int side in new[]{-1,1})Box(x+w*side,.05f,z,.11f,.09f,2.36f,j==0?gold:mint);
    Box(0,.055f,z,.06f,.05f,3.2f,white);
    Car(x,z,j==0?gold:mint,.83f,x,true);
   }
  }
  if(s.view==6){
   Checks(4.3f);
   Rail(a-1.39f,c+1.39f,b,3.65f,teal);
   Car(a,b,cyan,.94f,b);Car(c,d,cyan,.94f,d);
   if(i==37)Ball(P(c,1.92f,d+1),.38f,gold);
   if(i==39){
    float z=-4+5.6f*t;
    Rail(-c-1.39f,-a+1.39f,z,3.65f,0x99523e);
    Car(-a,z,orange,.94f,z);Car(-c,z,orange,.94f,z);
   }
  }
  if(s.view==7){
   for(int j=0;j<2;j++){
    float z=j==0?3.36f:-3.36f;
    int when=j==0?41:43;
    float done=i==46||i<when?0:i>when?1:t;
    Checks(z+2.37f);
    for(int k=0;k<3;k++)Car(-5.1f+3.4f*k,z+(i==46?0:1.15f*done),team[k],.72f,done);
    Gate(5.1f,z-.32f,Min(1,done*4));
    if(i!=46)Car(5.1f,j==0?b:d,j==0&&i>=41?mint:orange,.72f,done*3);
   }
  }
  Mark(P(a,.82f,b));Mark(P(c,.82f,d));
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG044_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG044_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/lobby044-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  string[] inputs=File.ReadAllLines(path+".txt");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  string surface=Surface(inputs.Single());
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",new[]{surface});
  var room=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  room.Create();
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,view,id,tick,x0,y0,x1,y1,ax,ay,bx,by");
   foreach(string row in File.ReadLines(path+".jsonl")){
    Shot s=JsonUtility.FromJson<Shot>(row);
    trace=new List<string>{n.ToString(),s.view.ToString()};
    RenderTexture.active=room;GL.sRGBWrite=false;GL.Clear(true,true,Tint(sky));
    GL.PushMatrix();
    if(!mat.SetPass(0))throw new Exception("Shader pass");
    Draw(s);GL.PopMatrix();
    read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
    File.WriteAllBytes(path+$"/{n:D5}.png",read.EncodeToPNG());
    log.WriteLine(string.Join(",",trace));n++;
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;room.Release();
  foreach(O o in new O[]{mat,read,room})O.DestroyImmediate(o);
  File.WriteAllText(path+"/done.txt",Application.unityVersion+" "+n);
 }
}
