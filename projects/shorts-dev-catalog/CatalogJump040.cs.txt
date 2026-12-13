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

// 040. Two runners, one ruler, one changed input.
public class CatalogJump040 {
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
 [Serializable] public class Dot { public int x,y; }
 [Serializable] public class Shot {
  public int view,tick,id,x0,y0,x1,y1,speed0,speed1,phase0,phase1,mode0,mode1;
  public Dot[] dots0,dots1;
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

 static Walker actor;
 static readonly Quaternion flat=Quaternion.identity;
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
   V[] a=Pose(1,0),b=Pose(1,14);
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
  public void Show(V foot,V direction,float size,float phase,int mode,bool second){
   V[] pose=Pose(mode,RoundToInt(phase*60)%60);
   Quaternion rot=Quaternion.LookRotation(direction,Y);
   V Point(int i)=>foot+rot*(pose[indices[i]]*size);

   for(int i=0;i<indices.Length;i+=3){
    V a=Point(i),b=Point(i+1),c=Point(i+2);
    float h=(a.y-foot.y)/size;
    int color=h>.92f?ink:h>.77f?0xffdab0:h>.43f?(second?0x29dce7:0xff7041):h>.08f?0x213451:white;
    V normal=V.Cross(b-a,c-a).normalized;
    Tri(a,b,c,color,.82f+.25f*normal.y-.15f*normal.z);
   }
  }
 }
 static void Lane(Shot s,int row) {
  bool lower=row==1,ground=s.view==2;
  float h=lower?942:432;
  float z=(540-h)/(scale*Sin(13*Deg2Rad));
  float offset=ground?1.24f:0;
  float x=offset+(lower?s.x1:s.x0)*.0001f,y=(lower?s.y1:s.y0)*.0001f;
  int color=lower?0x4edbf7:0xff9650;
  int mode=lower?s.mode1:s.mode0,phase=lower?s.phase1:s.phase0;
  Dot[] dots=lower?s.dots1:s.dots0;
  // Split by depth. Both runners use the same units and orthographic scale.
  Box(2.1f,-.39f,z,7.8f,.338f,1.04f,0x233859);
  for(int j=-3;j<=11;j++){
   Box(j*.5f+.25f,-.19f,z,.486f,.18f,1,0x495e82);
   Box(j*.5f,-.005f,z-.38f,.018f,.014f,.21f,cream);
   Box(j*.5f,-.132f,z-.53f,.016f,.115f,.028f,0x99a8b8);
  }
  if(!ground){
   Box(3.75f,-.23f,z,1,.229f,1.07f,0x139774);
   Box(3.75f,.001f,z,1,.008f,1.09f,0x43d68b);
   for(int j=0;j<5;j++)Box(3.33f+j*.2f,-.167f,z-.542f,.08f,.112f,.019f,mint);
  }
  for(int j=0;j<13;j++) {
   float px=-1.2f+j*.56f;
   Box(px,-.26f,z+1.54f,.325f,.47f+.035f*(j%4),.24f,0x294767);
   Box(px,.2f+.035f*(j%4),z+1.54f,.334f,.035f,.27f,0x5674a4);
  }
  Box(offset,.001f,z,.06f,.01f,1.04f,gold);
  Box(offset,-.31f,z-.54f,.06f,.32f,.04f,gold);
  if(s.view==3)for(int j=0;j<17;j++){
    float px=-.3f+j*.35f;
    Tube(P(px,1,z),P(px+.21f,1,z),.013f,.013f,0xffdc94,8);
  }
  Shadow(x,z,.30f,.22f,0x142541,.014f);
  foreach(Dot d in dots){
   var at=P(offset+d.x*.0001f,d.y*.0001f+.04f,z-.12f);
   Ball(at,.047f,color);
  }
  V foot=P(x,y+.018f,z);
  actor.Show(foot,Z,.79f,phase/60f,mode,lower);
  var point=foot-Z*.40f;
  point.y+=.40f*Tan(13*Deg2Rad);
  Ball(point,.075f,ink);Ball(point-Z*.053f,.061f,gold);
  Mark(foot);
 }
 static void Draw(Shot s){
  trace.AddRange(new[]{s.id.ToString(),s.tick.ToString(),s.x0.ToString(),s.y0.ToString(),s.x1.ToString(),s.y1.ToString()});
  Camera(13,0,6.96f,P(2.14f,0,0));
  Lane(s,0);Lane(s,1);
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG040_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG040_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/jump040-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  string[] inputs=File.ReadAllLines(path+".txt");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  actor=new Walker(inputs);
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",new[]{actor.info});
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
