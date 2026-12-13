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

// 042. Two views of one delayed paddle input.
public class CatalogPaddle042 {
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
 const int sky=0x10273c,grass=0x33645e,shadow=0x23465a,bark=0x593e36,sand=0xe4ba7b;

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
 static float XPos(float x)=>(x-540)/54;
 static float Depth(float py,float height=0)=>(540-py-54*height*Cos(55*Deg2Rad))/(54*Sin(55*Deg2Rad));
 static void Paddle(float px,float py,int tone){
  float x=XPos(px),z=Depth(py,.31f);
  Shadow(x+.085f,z-.13f,.62f,1.76f,0x0d2435,.037f);
  Box(x,.05f,z,.93f,.28f,3.16f,ink);
  Box(x,.33f,z,.9f,.20f,3.11f,tone);
  Box(x,.535f,z,.41f,.027f,2.12f,cream);
  for(int v=-1;v<=1;v+=2)Box(x,.535f,z+1.28f*v,.61f,.03f,.081f,ink);
 }
 static void Lane(Shot s,int row){
  float dy=row*520;
  int color=row==0?0x294666:0x1c4b55;
  float z=Depth(317+dy);
  Box(0,-.64f,z,18.72f,.64f,7.51f,color);
  for(int k=0;k<8;k++)
   for(int j=0;j<32;j++){
    float shade=(clay[k*32+j]-112)/450f;
    float mult=1+shade;
    float left=-9.27f+j*.58f, near=z-3.68f+k*.92f;
    V pt=P(left,.006f,near),u=.583f*X,v=.924f*Z;
    Quad(pt,pt+u,pt+u+v,pt+v,color,mult);
   }
  for(int k=-1;k<=1;k+=2){
   Box(0,0,z+k*3.72f,18.65f,.08f,.09f,0x89abbf);
   Box(9.29f*k,0,z,.07f,.08f,7.51f,0x89abbf);
  }
  for(int j=-5;j<=5;j++)Box(0,.016f,z+j*.63f,.062f,.012f,.34f,0x89abbf);
  for(int k=0;k<6;k++){
   float x=XPos(190+140*k);
   Box(x,.021f,z-3.05f,.06f,.006f,.35f,0x8bbcc4);
   Box(x,.021f,z+3.05f,.06f,.006f,.35f,0x8bbcc4);
  }
  float pos=(row==0?s.x0:s.x1)*.0001f;
  float pad=(row==0?s.y0:s.y1)*.0001f;
  float h=.68f;
  float px=190+140*pos;
  V point=P(XPos(px),h,Depth(255+dy,h));
  Mark(point);
  Paddle(116,378+dy-s.local*.0123f,0x38dfd2);
  Paddle(809,378+dy-pad*123,0xff7153);
  Shadow(point.x+.14f,point.z-.085f,.59f,.53f,0x0f2235,.055f);
  Ball(point,.590f,0xffc546);
  Ball(point+.477f*Y-.26f*X+.057f*Z,.144f,0xfff4c7);
 }
 static void Draw(Shot s){
  trace.AddRange(new[]{s.id.ToString(),s.tick.ToString(),s.x0.ToString(),s.y0.ToString(),s.x1.ToString(),s.y1.ToString()});
  Camera(55,0,20,P(0,0,0));
  Lane(s,0);Lane(s,1);
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG042_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG042_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/paddle042-"+key;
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
