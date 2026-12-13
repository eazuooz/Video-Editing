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

// 036. Test visual cues before a choice, then reunite both routes on one bridge.
public class CatalogFork036 {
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
  public int view,tick,flag,tree,light,reward,merge;
  public float walk,split,bird;
 }
 static V origin,right,up,look;
 static float scale;
 static List<string> trace;
 static string Num(float x)=>x.ToString("F5",System.Globalization.CultureInfo.InvariantCulture);
 static void Mark(V v){
  trace.Add(Num(540+scale*V.Dot(v-origin,right)));
  trace.Add(Num(540-scale*V.Dot(v-origin,up)));
 }
 sealed class Prop {
  V[] points;
  int[] indices;
  public readonly string info;
  public Prop(string path){
   var root=AssetDatabase.LoadAssetAtPath<GameObject>(path);
   var part=root.GetComponentsInChildren<MeshFilter>(true).OrderByDescending(m=>m.sharedMesh.vertexCount).First();
   var mesh=part.sharedMesh;
   indices=mesh.triangles;
   points=mesh.vertices.Select(part.transform.TransformPoint).ToArray();
   Bounds bounds=new Bounds(points[0],V.zero);
   foreach(V p in points)bounds.Encapsulate(p);
   V v=bounds.size;
   info=part.name+" vertices "+points.Length+" bounds "+v.ToString("F5");
   if(Min(v.x,v.y,v.z)<.00001f)throw new Exception(info);
   for(int i=0;i<points.Length;i++){
    V p=points[i]-bounds.center;
    p=P(p.x/v.x,p.y/v.y,p.z/v.z);
    if(v.x<v.z)p=P(p.z,p.y,-p.x);
    points[i]=p;
   }
  }
  public void Show(V center,V size,Quaternion q,int color,int trim){
   V Pt(int i)=>center+q*V.Scale(points[indices[i]],size);
   for(int j=0;j<indices.Length;j+=3){
    V a=Pt(j),b=Pt(j+1),c=Pt(j+2);
    V n=V.Cross(b-a,c-a).normalized;
    V local=points[indices[j]];
    float k=.74f+.36f*Abs(n.y)+.14f*Abs(n.z)-.1f*n.x;
    bool band=Abs(local.y)>.43f||Abs(local.x)>.435f;
    Tri(a,b,c,band?trim:color,k);
   }
  }
 }

 static void Camera(float pitch,float yaw,float size,V focus){
  Quaternion q=Quaternion.Euler(pitch,yaw,0);
  right=q*X;up=q*Y;look=q*Z;origin=focus;scale=1080/size;
  float h=size*.5f;
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-h,h,-h,h,1,1800));
  GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(focus-700*look,q,V.one).inverse;
  GL.Begin(GL.TRIANGLES);
 }
 const int sky=0x10273c,grass=0x33645e,shadow=0x224345,bark=0x593e36,sand=0xe4ba7b;
 static Prop tower,tree;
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
   host=O.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(files[2]));
   host.transform.SetPositionAndRotation(V.zero,flat);
   skin=host.GetComponentsInChildren<SkinnedMeshRenderer>(true).Single();
   skin.updateWhenOffscreen=true;
   anim=files.Skip(3).Select(f=>AssetDatabase.LoadAllAssetsAtPath(f).OfType<AnimationClip>()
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
  public void Show(V foot,V direction,float size,float phase,int mode,bool second){
   V[] pose=Pose(mode,RoundToInt(phase*60)%60);
   Quaternion rot=Quaternion.LookRotation(direction,Y);
   V Point(int i)=>foot+rot*(pose[indices[i]]*size);
   Shadow(foot.x,foot.z,size*.36f,size*.22f,shadow,foot.y-.03f);
   for(int i=0;i<indices.Length;i+=3){
    V a=Point(i),b=Point(i+1),c=Point(i+2);
    float h=(a.y-foot.y)/size;
    int color=h>.92f?ink:h>.77f?0xffdab0:h>.43f?(second?0x29dce7:0xff7041):h>.08f?0x213451:white;
    V normal=V.Cross(b-a,c-a).normalized;
    Tri(a,b,c,color,.82f+.25f*normal.y-.15f*normal.z);
   }
  }
 }
 static void Fir(float x,float z,float h){
  Shadow(x,z,h*.39f,h*.23f,shadow,.03f);
  Tube(P(x,0,z),P(x,h*.65f,z),h*.055f,h*.04f,bark,6);
  tree.Show(P(x,h*.69f,z),P(.61f*h,.82f*h,.57f*h),flat,0x5ab085,0x469877);
 }
 static void Road(V a,V b,float w,int color,float y){
  a+=Y*y;b+=Y*y;
  V normal=V.Cross(b-a,Y).normalized*w;
  Quad(a-normal,b-normal,b+normal,a+normal,color);
  Shadow(a.x,a.z,w,w,color,y);
  Shadow(b.x,b.z,w,w,color,y);
 }
 static float Branch(float side,float z)=>side*5*Sin(PI*Clamp01(z/16));
 static V Route(float side,float z)=>P(Branch(side,z),0,z);
 static float Smooth(float x)=>SmoothStep(0,1,Clamp01(x));

 static void Grass(Shot s){
  Box(0,-1,6,44,1,27,grass);
  Box(0,-1,24,44,1,6,grass);
  Box(0,-1,20.25f,44,.86f,1.5f,0x42a6bc);
  for(int i=0;i<95;i++){
   float x=17*Sin(i*9.15f),z=6+12*Cos(i*58.1f);
   Shadow(x,z,.2f+(i%7)*.14f,.17f+.07f*(i%6),i%2==0?0x3d7660:0x306154,.012f);
  }
  for(int side=-1;side<=1;side+=2){
   for(int i=0;i<6;i++){
    float x=side*(8.7f+1.45f*Sin(1.59f*i));
    if(s.view==4||(s.view==3&&side==1&&i>0&&i<4))x=side*(11.8f+.65f*Sin(1.59f*i));
    Fir(x,i*3.4f+1.2f,2.2f+(i%3)*.8f);
   }
   for(int i=0;i<15;i++){
    float z=(i*7)%18,x=side*(6.8f+.4f*Sin(i*8));
    Ball(P(x,.18f,z),.14f+.04f*(i%3),i%2==0?cream:mint);
   }
  }
 }
 static void Paths(Shot s){
  Road(P(0,0,-6),V.zero,1.3f,sand,.058f);
  for(int side=-1;side<=1;side+=2){
   int steps=s.view==4 && s.merge==0?32:64;
   for(int i=0;i<steps;i++)
    Road(Route(side,i*.25f),Route(side,(i+1)*.25f),1.14f,sand,.055f);
   if(s.split>0){
    for(int dir=-1;dir<=1;dir+=2){
     V a=Route(side,8),b=a+P(dir*3.3f,0,8)*s.split;
     Road(a,b,.93f,sand,.061f);
     if(s.split>.95f){
      Shadow(b.x,b.z,1.22f,1.22f,ink,.072f);
      Shadow(b.x,b.z,.96f,.96f,gold,.078f);
     }
    }
   }
  }
  if(s.view==4&&s.merge==0)return;
  Road(P(0,0,16),P(0,0,23),1.34f,sand,.062f);
  for(int i=0;i<9;i++)Box(0,.065f,18.84f+i*.35f,3.34f,.075f,.327f,i%2==0?0xc47843:0xe1925d);
  foreach(float x in new[]{-1.55f,1.55f}){
   for(int i=0;i<3;i++)Box(x,.08f,18.8f+1.4f*i,.2f,1.08f,.22f,bark);
   Box(x,.91f,20.2f,.25f,.21f,3.25f,0xecac4e);
  }
 }
 static void Banner(int side,int flag){
  float x=side*5.08f;
  Box(x,.04f,3.6f,.15f,3.65f,.16f,ink);
  int color=side==flag?0xff1c32:0xc1d1ce;
  Box(x+side*1.18f,2.03f,3.6f,2.38f,1.65f,.12f,color);
  Ball(P(x,3.84f,3.6f),.19f,cream);
 }
 static void Beacon(){
  V at=P(0,.06f,24);
  tower.Show(at+Y*3.3f,P(4,6.6f,4),flat,cream,0xde6249);
  Tube(at+Y*5,at+Y*5.45f,1.7f,1.7f,red);
  Ball(at+Y*7,.86f,gold);
 }
 static void Lamp(bool lit){
  V pole=P(-5.32f,0,3.7f);
  if(lit)for(int j=0;j<5;j++)Shadow(-3.4f,3.7f,2.1f-j*.27f,2.4f-j*.35f,
    new[]{0xe7ad58,0xf4bc56,0xffdc6b,0xffed9a,0xfffbd9}[j],.071f+j*.003f);
  Box(pole.x,.02f,pole.z,.24f,2.82f,.24f,ink);
  Tube(pole+Y*2.15f,pole+Y*3.6f,.74f,.85f,lit?0xffe253:0x799699,8);
  Tube(pole+Y*3.58f,pole+Y*4.19f,1,0,ink,8);
  if(lit)Ball(pole+Y*2.98f,.64f,white);
 }
 static V Bird(Shot s){
  float t=s.bird;
  V c=P(.4f-4.73f*t,4.2f+Sin(t*PI)*1.4f,1+6.6f*t);
  float dy=.92f*Sin(t*PI*9);
  Shadow(c.x,c.z,.8f,.42f,0x735443,.092f);
  Tube(c-X*.63f,c+X*.85f,.38f,.14f,white);
  Ball(c-X*.51f+Y*.22f,.38f,cream);
  Ball(c-X*.58f+Y*.31f-Z*.34f,.09f,ink);
  Tube(c-X*.7f+Y*.18f,c-X*1.26f+Y*.16f,.2f,.02f,gold);
  for(int j=-1;j<=1;j+=2){
   V edge=c+P(.24f,dy,j*1.45f);
   Tri(c-X*.42f,c+X*.72f,edge,white);
   Tri(edge,c+X*.72f,edge+P(.6f,.28f,j*.25f),cream);
  }
  return c;
 }
 static void Chest(V c){
  Shadow(c.x,c.z,1.54f,.99f,shadow,.07f);
  Box(c.x,.12f,c.z,2.28f,1.52f,1.57f,0x883c30);
  Box(c.x,1.01f,c.z,2.33f,.28f,1.62f,gold);
  foreach(float u in new[]{-.87f,.87f})Box(c.x+u,.1f,c.z,.23f,1.65f,1.7f,gold);
  Box(c.x,.67f,c.z-.86f,.5f,.63f,.24f,0xffeb70);
  Box(c.x,.84f,c.z-1,.15f,.27f,.1f,ink);
 }
 static void Sentinel(V c,float t){
  Shadow(c.x,c.z,1.65f,1.04f,shadow,.075f);
  for(int j=-1;j<=1;j+=2){
   Box(c.x+j*.62f,.08f,c.z,.78f,1.36f,.86f,navy);
   Box(c.x+j*1.5f,1.03f+j*.24f*Sin(t*7),c.z,.72f,1.85f,1.3f,0x5967ac);
  }
  Box(c.x,1.27f,c.z,2.22f,1.88f,1.4f,0x7453ac);
  Box(c.x,3.15f,c.z,1.6f,1.28f,1.54f,0x8c79cb);
  Box(c.x,3.63f,c.z-.79f,1.23f,.33f,.14f,gold);
 }
 static V Hiker(Shot s,int side){
  float z=s.view==1?Lerp(-4.2f,-.93f,s.walk):s.view==2?Lerp(-3.7f,-.48f,s.walk):
   s.view==3?Lerp(-1,2.9f,s.walk):Lerp(-1.85f,22,s.walk);
  V foot=Route(side,z);
  if(s.view==4)foot.x+=side*.65f;
  foot.y=z>=18.68f&&z<=21.83f?.147f:.082f;
  V direction=Route(side,z+.04f)-Route(side,z-.04f);
  bool idle=s.walk==0||s.walk==1;
  actor.Show(foot,direction,s.view==4?2.88f:3.27f,idle?(s.view==1?0:s.tick/84f):Abs(z+5)/3.1f,idle?2:s.view==4?0:1,s.view==4&&side==1);
  return foot;
 }
 static void Draw(Shot s){
  if(s.view<1||s.view>4)throw new InvalidDataException();
  if(s.view==1)Camera(49,0,19,P(0,0,5.4f));
  if(s.view==2)Camera(23,0,23.5f,P(0,1.85f,12.5f));
  if(s.view==3){
   float reveal=Smooth((s.tick-82)/18f)*Smooth((165-s.tick)/22f);
   Camera(36+44*reveal,0,20.6f,P(0,0,7.4f));
  }
  if(s.view==4){
   float back=Smooth((s.tick-370)/27f);
   Camera(49,0,31.5f-13.5f*back,P(0,.64f,12.45f-7.75f*back));
  }
  Grass(s);Paths(s);
  V target=P(0,7,24),foot=V.zero,other=V.zero;
  if(s.view==1){
   Banner(-1,s.flag);Banner(1,s.flag);
   foot=Hiker(s,-1);
  }else if(s.view==2){
   Beacon();Lamp(s.light==1);
   if(s.tree==1){Fir(0,20.4f,9.6f);tree.Show(P(-.55f,8.04f,20.2f),P(3.4f,3.22f,3.1f),flat,0x5ab085,0x469877);}
   if(s.bird>=0)target=Bird(s);
   foot=Hiker(s,-1);
  }else if(s.view==3){
   Fir(8.02f,7.92f,5.74f);
   // A low hedge fills the gap under the crown. Rotate only during the explanatory peek.
   Box(8.02f,0,7.62f,3.54f,2.86f,1.1f,0x28684e);
   for(int i=-2;i<=2;i++)Ball(P(8.02f+i*.69f,2.56f,7.43f),.83f,0x498667);
   target=s.reward==1?P(8.02f,0,10.02f):P(5.81f,0,3.74f);
   if(s.reward==1||s.reward==2)Chest(target);
   if(s.reward==3)Sentinel(target,s.tick/60f);
   foot=Hiker(s,1);
  }else{
   if(s.merge==1){
    Beacon();
    if(s.tick>=382){
     for(int k=0;k<16;k++)Box(0,.086f,-1.1f+k*.15f,2.25f,.08f+.065f*k,.16f,0xff2037);
     actor.Show(P(0,.082f,Lerp(-4.1f,-1.75f,Smooth((s.tick-392)/28f))),Z,3.27f,s.tick/42f,1,false);
    }
   }
   if(s.tick<405){foot=Hiker(s,-1);other=Hiker(s,1);}
  }
  GL.End();
  trace.AddRange(new[]{Num(s.tick),Num(s.walk),Num(s.split),Num(s.bird),s.flag.ToString(),
    s.tree.ToString(),s.light.ToString(),s.reward.ToString(),s.merge.ToString()});
  Mark(foot);Mark(other);Mark(target);
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG036_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG036_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/fork036-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  string[] inputs=File.ReadAllLines(path+".txt");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  tower=new Prop(inputs[0]);tree=new Prop(inputs[1]);actor=new Walker(inputs);
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",new[]{tower.info,tree.info,actor.info});
  var room=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  room.Create();
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,view,tick,walk,split,bird,flag,tree,light,reward,merge,x,y,x2,y2,tx,ty");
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
