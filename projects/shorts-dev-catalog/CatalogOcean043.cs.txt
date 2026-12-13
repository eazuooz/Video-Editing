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

// 043. Wave superposition and lateral offsets in an orthographic teaching tank.
public class CatalogOcean043 {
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
 struct Ripple {
  public float amp,offset,k;
  public V dir;
  public Ripple(float amplitude,float length,float angle,float time){
   amp=amplitude;k=2*PI/length;offset=2*PI*time;
   dir=P(Cos(angle*Deg2Rad),0,Sin(angle*Deg2Rad));
  }
 }
 static List<Ripple> waves=new List<Ripple>(4);
 static float lateral;
 static void SetSea(Shot s){
  float a=s.x0*.0001f,b=s.y0*.0001f,w=s.local*.0001f;
  lateral=s.x1*.0001f;waves.Clear();
  if(s.id<25){
   bool two=s.view==2;
   waves.Add(new Ripple(two?1:w,6,0,a));
   if(two)waves.Add(new Ripple(w,3.8f,0,b));
  }else{
   waves.Add(new Ripple(.64f,4.6f,0,a));
   if(s.id<=32)waves.Add(new Ripple(.48f*w,4.6f,90,b));
   else {
    waves.Add(new Ripple(.48f,4.6f-.81f*w,90-29*w,1.25f*a));
    waves.Add(new Ripple(.27f*w,2.91f,-34,.137f+1.55f*a));
    waves.Add(new Ripple(.17f*w,2.15f,119,.513f+1.91f*a));
   }
  }
 }
 static V Sea(float x,float z){
  V p=P(x,0,z),result=p;
  foreach(var r in waves){
   float angle=V.Dot(r.dir,p)*r.k-r.offset;
   result+=r.amp*(Cos(angle)*Y-lateral*Sin(angle)*r.dir);
  }
  return result;
 }
 static void Lighthouse(){
  V land=P(4.6f,-.3f,9.7f);
  for(int i=0;i<15;i++){
   float t=i*.42f;V c=land+P(Cos(t)*1.3f,0,Sin(t));
   Tube(c-Y*1.2f,c+Y*(1.2f+Cos(4*t)*.4f),1.02f,.51f,Mix(0x354259,0x697187,clay[i]/255f),6);
  }
  V foot=land+Y*1.27f;
  Tube(foot,foot+Y*1.9f,.5f,.3f,cream);
  Tube(foot+.55f*Y,foot+1.05f*Y,.46f,.41f,0xfa4b32);
  Tube(foot+1.87f*Y,foot+2.01f*Y,.48f,.48f,ink);
  Tube(foot+2.01f*Y,foot+2.5f*Y,.28f,.28f,0xffd357);
  Tube(foot+2.5f*Y,foot+2.82f*Y,.45f,0,red);
  for(int j=0;j<3;j++)for(int i=0;i<6;i++){
   V cloud=P(-5+3.4f*j+.45f*i,2.06f+.59f*(j%2),14);
   Ball(cloud,.29f+.24f*Sin(PI*i/6),0xd6f3fd);
  }
 }
 static void Float(V p){
  Tube(p-.22f*Y,p+.14f*Y,.35f,.48f,0xff5b21);
  Tube(p+.14f*Y,p+.29f*Y,.48f,.38f,cream);
  Tube(p+.29f*Y,p+.50f*Y,.38f,.25f,0xff5928);
  Tube(p+.5f*Y,p+.95f*Y,.072f,.065f,ink);
  Ball(p+.98f*Y,.165f,gold);
  Tri(p+.94f*Y,p+.66f*Y,p+.8f*Y+.62f*X,0xff692b);
 }
 static void Draw(Shot s){
  trace.AddRange(new[]{s.id.ToString(),s.tick.ToString(),s.x0.ToString(),s.y0.ToString(),s.x1.ToString(),s.y1.ToString()});
  SetSea(s);
  bool wide=s.id>=25;
  float pitch=s.y1*.0001f,open=Clamp01((pitch-7)/23);
  Camera(pitch,0,wide?16.8f:13.6f,P(0,0,wide?0:3.4f*open));
  if(!wide)Lighthouse();
  const int nx=134;
  int nz=wide?134:46;
  float half=wide?9.8f:7.2f,back=wide?half:Lerp(1.2f,11,open),front=wide?-half:0;
  V[] line=new V[nx+1];
  for(int j=0;j<=nz;j++){
   V prev=V.zero,corner=V.zero;
   float z=Lerp(front,back,j/(float)nz);
   for(int i=0;i<=nx;i++){
    float x=half*(2f*i/nx-1);
    V p=Sea(x,z),near=line[i];
    if(i>0 && j==0){
     V a=P(prev.x,-4.1f,prev.z),b=P(p.x,-4.1f,p.z);
     Quad(a,b,p,prev,Mix(0x0c416a,0x138e9f,.45f+.38f*p.y));
     Quad(a,b,b-Y*4,a-Y*4,0x0a355d);
     Quad(prev,p,p-Y*.1f,prev-Y*.1f,0x88f9ed);
     Quad(prev-.1f*Y,p-.1f*Y,p-.18f*Y,prev-.18f*Y,0x22d7ce);
    }
    if(i>0 && j>0){
     V n=V.Cross(p-near,p-prev).normalized;
     float sun=Clamp01(V.Dot(n,P(-.5f,.74f,-.44f)));
     float bright=Clamp01(.35f+.34f*p.y+.48f*(sun-.4f));
     int col=Mix(s.id==32?0x167e89:0x083566,s.id==32?0x94f6ce:0x1ce3d6,bright);
     float grain=Sin(x*6.2f+Sin(z*5.2f)+p.y*4.3f)+Sin(z*14+x*3);
     if((s.id>=16 && s.id<18)||s.id==40){
      col=Mix(col,0xe4ffff,.27f*Max(0,grain-1.03f));
     }
     if(s.id==40){
      float caustic=Cos(x*3.2f+4*n.x)+Sin(z*4.1f+3.1f*n.z);
      col=Mix(col,0x84edd0,.38f*Clamp01(caustic-.72f));
      float spec=Pow(Clamp01(V.Dot(n,P(-.29f,.89f,-.35f).normalized)),65);
      col=Mix(col,0xfffce1,spec);
     }
     float crest=s.id>=39?.71f:.95f;
     if(wide && p.y>crest){
      float foam=s.id>=39?Clamp01((p.y-crest)*4+grain*.26f):.42f;
      col=Mix(col,s.id>=39?0xf8ffff:0x83fff1,foam);
     }
     Quad(corner,near,p,prev,col);
    }
    corner=near;line[i]=p;prev=p;
   }
  }
  if(s.id<=14)Float(Sea(0,0));
  if(s.id>=19 && s.id<=24){
   for(int j=-12;j<=12;j++)if(j!=0 && j!=4)
    Ball(Sea(.5f*j,0)+.1f*Y-.11f*Z,.078f,cream);
  }
  foreach(float x in new[]{0f,2f}){
   V p=Sea(x,0)+Y*.12f;
   Mark(p);
   if(!wide)p-=Z*(x==0 && s.id<=14?.54f:.13f);
   Ball(p,wide?.18f:.125f,x==0?0xffb820:0xff5e3b);
  }
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG043_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG043_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/ocean043-"+key;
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
