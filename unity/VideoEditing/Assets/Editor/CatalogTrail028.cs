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

// A detour, two lines of sight, marker spacing and a compressed river map.
public class CatalogTrail028 {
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
  public int id,view;
  public float sec,hill,bend,narrow,shift,stretch,t;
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
  public void Show(V foot,V direction,float size,float phase,int mode){
   V[] pose=Pose(mode,RoundToInt(phase*60)%60);
   Quaternion rot=Quaternion.LookRotation(direction,Y);
   V Point(int i)=>foot+rot*(pose[indices[i]]*size);
   Shadow(foot.x,foot.z,size*.36f,size*.22f,shadow,foot.y-.03f);
   for(int i=0;i<indices.Length;i+=3){
    V a=Point(i),b=Point(i+1),c=Point(i+2);
    float h=(a.y-foot.y)/size;
    int color=h>.92f?ink:h>.77f?0xffdab0:h>.43f?0xff7041:h>.08f?0x213451:white;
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
 static void Land(float z,float depth,bool forest){
  Box(50,-2,z,130,2,depth,grass);
  for(int i=0;i<95;i++){
   float a=Sin(11.37f*i),b=Cos(35.18f*i);
   Shadow(50+59*a,z+(depth/2-3)*b,1.7f+(i%5)*.6f,.9f,i%2==0?0x3a7061:0x2d594f,.02f);
  }
  if(forest){
   for(int i=0;i<15;i++)Fir(-7+8.1f*i,z+depth/2-5-(i*3)%6,7+(i*7)%9);
   foreach(int i in new[]{0,1,4,5,6,7,10,11})Fir(1+i*9,z-depth/2+4+(i*7)%6,7+(i*9)%5);
  }
 }
 static V Route(float distance,float offset,float z){
  float leg=Sqrt(2500+offset*offset);
  float k=Clamp(distance/leg,0,2);
  return P(50*k,0,z+offset*(1-Abs(k-1)));
 }
 static void Road(V a,V b,float w,int color,float y){
  a+=Y*y;b+=Y*y;
  V normal=V.Cross(b-a,Y).normalized*w;
  Quad(a-normal,b-normal,b+normal,a+normal,color);
  Shadow(a.x,a.z,w,w,color,y);
  Shadow(b.x,b.z,w,w,color,y);
 }
 static void Signal(V at,int col){
  Shadow(at.x,at.z,9,6,shadow,.07f);
  tower.Show(at+Y*9.6f,P(11,19,11),flat,cream,0xd86146);
  Tube(at+Y*14,at+Y*15,4,4,red);
  Ball(at+Y*20,2.8f,col);
 }
 static void Hill(float z,float radius,float h){
  if(h<.001f)return;
  V c=P(50,.46f,z);
  Tube(c,c+Y*(h*10),radius,radius,0x665455,56);
  Tube(c+Y*(h*10),c+Y*(h*16),radius,.67f*radius,0x927566,56);
  Tube(c+Y*(h*16),c+Y*(h*20),.67f*radius,.17f*radius,0xbea383,11);
  for(int j=0;j<6;j++){
   V d=c+P(Cos(j*1.047f),0,Sin(j*1.047f))*(radius*.58f);
   Tube(d+Y*(10*h),d+Y*((16+j%3)*h),radius*.4f,radius*.09f,0x9e8370,6);
  }
 }
 static void Track(V a,V m,V b,V foot,float offset,float step){
  foreach(var pair in new[]{new[]{a,m},new[]{m,b}}){
   Road(pair[0],pair[1],3.25f,shadow,.1f);Road(pair[0],pair[1],2.55f,sand,.18f);
  }
  Shadow(a.x,a.z,4,4,cream,.28f);
  if(step<=0)return;
  if(step*5>Sqrt(2500+offset*offset)){
   Road(a,m,1.44f,mint,.32f);Road(m,foot,1.44f,mint,.32f);
  }else Road(a,foot,1.44f,mint,.32f);
 }
 static void Flag(V at,int col){
  at+=Y*.5f-Z*3;
  Tube(at,at+Y*11,.36f,.36f,cream,9);
  Box(at.x+2.7f,9,at.z,5.6f,4.8f,.8f,col);
 }
 static void Trip(Shot s,float z,float radius){
  bool split=s.view==1;
  float offset=37.5f*s.bend;
  float d=5*s.sec;
  V a=P(0,0,z),m=P(50,0,z+offset),b=P(100,0,z);
  V runner=Route(d,offset,z);
  if(s.id==6||s.id==7)for(int j=0;j<=20;j++)Road(a+X*(4.8f*j),a+X*(4.8f*j+2),.48f,cream,.25f);
  Track(a,m,b,runner,offset,s.sec);
  Hill(z,radius,s.hill);
  int beacon=gold;
  if(split){
   V ray=b-runner,c=P(50,0,z)-runner;
   float projection=Clamp(V.Dot(c,ray.normalized),0,ray.magnitude);
   float separation=(c-ray.normalized*projection).magnitude;
   // At s=7 a radius of 14 is tangent. Avoid rounding the ray direction before the comparison.
   double t=s.sec;
   float gap=t<=12.5 ? (float)(150.0*t/System.Math.Sqrt(10000.0-800.0*t+25.0*t*t)-radius) : separation-radius;
   bool visible=gap>0;
   beacon=visible?mint:0xff5449;
   V stop=b;
   if(!visible)stop=runner+ray.normalized*(projection-Sqrt(Max(0,radius*radius-separation*separation)));
   Tube(runner+Y*5,stop+Y*5,.57f,.57f,beacon,9);
   if(!visible)Ball(stop+Y*5,1.9f,beacon);
   trace.Add(Num(gap));Mark(b+Y*20);
  }
  Signal(b,beacon);
  V heading=d<Sqrt(2500+offset*offset)?m-a:b-m;
  if(s.view==2&&s.id>=22){
   Flag(Route(10,offset,z),cream);
   Flag(Route(60-s.shift*30,offset,z),gold);
   Flag(Route(110,offset,z),cream);
  }
  bool moving=s.id==4||s.id==8||s.id==11||s.id==12||s.id==16||s.id==21||s.id==23||s.id==25||s.id==26;
  actor.Show(runner+Y*.62f,heading,split?11:15,s.sec*1.7f,moving?0:2);
  if(!split){Mark(runner);Mark(m);}
 }
 static V River(float a,float k)=>P(50+(a-50)*k,0,12+10*Sin(a*.08f));
 static void Town(Shot s){
  Land(10,96,false);
  if(s.id<30){
   for(int i=0;i<6;i++){
    float x=i*20;
    Shadow(x,11,3,3,mint,.1f);
    if(s.id==28||s.id==29)Flag(P(x,0,20),i%2==0?gold:cream);
   }
   V at=P(s.sec*5,.45f,11);
   if(s.sec>0)Road(P(0,0,11),P(at.x,0,11),.9f,mint,.2f);
   actor.Show(at,X,22,s.sec*1.1f,s.id==29?1:2);
   Mark(at);Mark(P(100,0,11));return;
  }
  float k=s.stretch;
  for(int i=-30;i<132;i++){
   V a=River(i,k),b=River(i+1,k);
   Road(a,b,4.3f,0x70bfdb,.2f);
   Road(a,b,3.5f,0x2b7fab,.3f);
  }
  for(int j=0;j<=20;j++){
   float x=(j-10)*5*k+50;
   foreach(int side in new[]{-1,1}){
    float z=side*22+11+3*Sin(j*2);
    Box(x,0,z,3.7f*k,3+2*(j%3),3.6f,j%3==1?0xab8561:0x829593);
   }
  }
  V a1=River(5,k)+Z*10,a2=River(50,k)-Z*10,a3=River(95,k)+Z*10;
  Road(a1,a2,1.32f,gold,.58f);Road(a2,a3,1.32f,gold,.58f);
  Signal(a1,cream);Signal(a3,cream);Box(a2.x,0,a2.z,9,14,8,0xe2a64c);
  Tube(a2+Y*14,a2+Y*22,6,0,red,4);
  Mark(a1);Mark(a3);
 }
 static void Draw(Shot s){
  Camera(51,0,138,P(50,0,s.view==1?47:15));
  if(s.view==1){
   Trip(s,68,10);Trip(s,0,10+8*s.narrow);
  }else if(s.view==3)Town(s);
  else{
   Land(12,98,true);
   Trip(s,0,17);
  }
  GL.End();
  trace.InsertRange(3,new[]{Num(s.sec),Num(s.bend),Num(s.shift),Num(s.t),Num(s.stretch),Num(60-30*s.shift)});
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG028_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG028_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/trail028-"+key;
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
   log.WriteLine("frame,id,view,sec,bend,shift,t,stretch,marker,top,topX,topY,bottom,bottomX,bottomY");
   foreach(string row in File.ReadLines(path+".jsonl")){
    Shot s=JsonUtility.FromJson<Shot>(row);
    trace=new List<string>{n.ToString(),s.id.ToString(),s.view.ToString()};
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
