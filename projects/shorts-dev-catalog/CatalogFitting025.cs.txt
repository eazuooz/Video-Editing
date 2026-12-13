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

// Side view in centimetres. The imported skinned upper body keeps its original
// shoulders and hands. The leg segments are a separate measurable teaching rig.
public class CatalogFitting025 {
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
  public float cx,cy,size,yaw,pitch,heel,lift,shorten,sit,action,phase,step,toe,breath;
 }
 static V origin,right,up,look;
 static float scale;
 static void Camera(Shot s){
  Quaternion q=Quaternion.Euler(s.pitch,-s.yaw,0);
  right=q*X;up=q*Y;look=q*Z;origin=P(s.cx,s.cy);scale=1080/s.size;
  float h=s.size*.5f;
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-h,h,-h,h,1,1800));
  GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(origin-700*look,q,V.one).inverse;
  GL.Begin(GL.TRIANGLES);
 }
 static List<string> trace;
 static string Num(float x)=>x.ToString("F5",System.Globalization.CultureInfo.InvariantCulture);
 static void Mark(V v){
  trace.Add(Num(540+scale*V.Dot(v-origin,right)));
  trace.Add(Num(540-scale*V.Dot(v-origin,up)));
 }
 static Mesh chair;
 static V[] wood;
 static int[] indices;
 static void LoadChair(string path){
  var filter=AssetDatabase.LoadAssetAtPath<GameObject>(path).GetComponentsInChildren<MeshFilter>(true).OrderByDescending(m=>m.sharedMesh.vertexCount).First();
  chair=filter.sharedMesh;indices=chair.triangles;
  wood=chair.vertices.Select(p=>filter.transform.TransformPoint(p)).ToArray();
  if(wood.Length!=390)throw new Exception("Stool changed");
 }
 static void Chair(float seat){
  float top=wood.Max(v=>v.y);
  V Point(V p)=>P(-48+p.x*116,p.y*seat/top,p.z*116);
  Shadow(-48,0,35,30,0xc7946c,.14f);
  for(int i=0;i<indices.Length;i+=3){
   V a=Point(wood[indices[i]]),b=Point(wood[indices[i+1]]),c=Point(wood[indices[i+2]]);
   V n=V.Cross(b-a,c-a).normalized;
   float light=.68f+.35f*Abs(n.y)+.17f*Abs(n.z);
   Tri(a,b,c,Min(a.y,Min(b.y,c.y))>seat*.82f?0xe9793e:0x78432b,light);
  }
 }
 static void Room(Shot s){
  // A quiet fitting room. A cutaway through the floor only appears in the shoe close-up.
  Box(0,-32,180,1000,460,5,0xe8f2ec);
  Box(0,0,174,1000,59,6,0x91c5c8);
  for(int j=-14;j<=14;j++)Box(j*26,0,169,1.4f,58,3,0x70aeb8);
  Box(0,55,168,1000,6,10,0x47808f);
  Box(0,61,168,1000,1.8f,12,cream);
  Box(0,0,169,1000,8,10,0x42718a);
  for(int n=-1;n<=1;n++){
   float x=n*275-145;
   Box(x,99,170,100,126,6,0x85b0bc);
   Box(x,102,165,93,118,5,0xb4dce7);
   Box(x,102,161,5,118,4,white);Box(x,168,161,93,5,4,white);
   Box(x,96,162,108,5,14,white);
  }
  bool section=s.view==1||s.view==6||s.view==7;
  if(section){
   Box(0,-120,0,800,120,1,0x345067);Box(0,-1,0,800,1,2,mint);
   for(int k=-55;k<=55;k++)Box(k*5,-3,0,.25f,1.6f,1,0x678da0);
  }else{
   for(int i=-12;i<12;i++)Box(0,-9,i*18,900,9,18,i%2==0?0xf2d1a3:0xebc897);
   for(int j=-6;j<=6;j++)Box(90*j,-.12f,0,.35f,.14f,390,0xd5ae7e);
   Shadow(s.view==4?0:-12,0,s.view==4?84:61,29,0xe0b488,.09f);
  }
 }
 // Extrude the flexible upper, forefoot sole and narrow heel independently.
 static void Profile(V anchor,float depth,int col,params V[] contour){
  V front=anchor-depth*Z,back=anchor+depth*Z;
  for(int k=0;k<contour.Length;k++){
   V a=contour[k],b=contour[(k+1)%contour.Length];
   Quad(front+a,front+b,back+b,back+a,col,b.x<a.x?1.14f:.71f);
   if(k>0&&k<contour.Length-1){
    Tri(front+contour[0],front+a,front+b,col);
    Tri(back+contour[0],back+a,back+b,col,.83f);
   }
  }
 }
 static void Shoe(V p,float h,bool near,int variant){
  float x=Sqrt(361-h*h),y=-7-h;
  int main=h<.1f?blue:heelRed;
  if(!near)main=h<.1f?0x235590:0x7e2946;
  Profile(p,4.7f,main,P(-5,-6),P(3,-6),P(4,2),P(-5,1));
  Profile(p,4.6f,main,P(-1,-6),P(x-7,y+1.4f),P(x-5,y+5),P(2,1),P(-1,0));
  Profile(p,4.7f,main,P(x-7,y+1),P(x,y+1),P(x-.7f,y+3.2f),P(x-2.3f,y+4.1f),P(x-7,y+5));
  Profile(p,5f,h<.1f?white:ink,P(x-7,y),P(x,y),P(x,y+1.4f),P(x-7,y+1.4f));
  if(h<.1f)Profile(p,5,white,P(-5,-7),P(x-6,-7),P(x-6,-5.6f),P(-5,-5.6f));
  else{
   Profile(p,3.3f,ink,P(-4.5f,y),P(-2.5f,y),P(.8f,-5.7f),P(-4.5f,-5.7f));
   Profile(p,4.8f,ink,P(-5,-7),P(2,-7),P(3,-5.8f),P(-5,-5.8f));
   Profile(p,4.8f,ink,P(1,-7),P(x-6,y),P(x-6,y+1.4f),P(1,-5.8f));
  }
 }
 class Character {
  GameObject host;
  SkinnedMeshRenderer skin;
  readonly Mesh mesh=new Mesh();
  readonly Dictionary<string,Transform> bones=new Dictionary<string,Transform>();
  Vector3[] positions;
  Quaternion[] rotations;
  Transform[] joints;
  int[] tris;
  int[] colors;
  bool[] keep;
  AnimationClip walk;
  const float Unit=.62f;
  V hip0;
  public float Seat;
  public V palm;
  V[] Bake(){
   skin.BakeMesh(mesh);
   var v=mesh.vertices;
   for(int i=0;i<v.Length;i++)v[i]=skin.transform.TransformPoint(v[i]);
   return v;
  }
  public Character(string[] paths){
   host=O.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(paths[0]));
   host.transform.SetPositionAndRotation(V.zero,Quaternion.identity);
   skin=host.GetComponentsInChildren<SkinnedMeshRenderer>(true).Single();
   skin.updateWhenOffscreen=true;
   walk=AssetDatabase.LoadAllAssetsAtPath(paths[1]).OfType<AnimationClip>().First(a=>a.name=="Walk_A");
   joints=host.GetComponentsInChildren<Transform>(true);
   foreach(var joint in joints)bones[joint.name]=joint;
   positions=joints.Select(j=>j.localPosition).ToArray();
   rotations=joints.Select(j=>j.localRotation).ToArray();
   hip0=Hip();
   var atlas=new Texture2D(4,4,TextureFormat.RGBA32,false,true);
   if(!atlas.LoadImage(File.ReadAllBytes(paths[3])))throw new Exception("Atlas");
   V[] v=Bake();tris=mesh.triangles;
   var uv=mesh.uv;var bw=skin.sharedMesh.boneWeights;var rig=skin.bones;
   colors=new int[v.Length];keep=new bool[v.Length];float low=999;
   for(int k=0;k<v.Length;k++){
    Color32 c=atlas.GetPixelBilinear(uv[k].x,uv[k].y);
    colors[k]=(c.r<<16)+(c.g<<8)+c.b;
    string n=rig[bw[k].boneIndex0].name;
    keep[k]=!(n.Contains("Leg.")||n.Contains("Foot.")||n.Contains("Toes."));
    if(n=="Hips")low=Min(low,v[k].y);
   }
   Seat=49+(low-hip0.y)*Unit;
   if(v.Length!=3142||Abs(walk.length-1.033333f)>.001f||Abs(Seat-43.2f)>.5f)throw new Exception("Rig changed");
   O.DestroyImmediate(atlas);
  }
  V Hip()=>(bones["UpperLeg.L"].position+bones["UpperLeg.R"].position)/2;
  void Reset(){
   for(int i=0;i<joints.Length;i++){joints[i].localPosition=positions[i];joints[i].localRotation=rotations[i];}
  }
  V Reach(string side,V target,V pole){
   var shoulder=bones["Arm."+side];var elbow=bones["ForeArm."+side];var end=bones["IteamSlot."+side];
   V o=shoulder.position;float a=(elbow.position-o).magnitude,b=(end.position-elbow.position).magnitude;
   V v=target-o;float d=Clamp(v.magnitude,Abs(a-b)+.01f,a+b-.01f);
   V u=v.normalized;
   float proj=(a*a-b*b+d*d)/(2*d);
   V bend=u*proj+V.ProjectOnPlane(pole,u).normalized*Sqrt(Max(0,a*a-proj*proj));
   shoulder.rotation=Quaternion.FromToRotation(elbow.position-o,bend)*shoulder.rotation;
   elbow.rotation=Quaternion.FromToRotation(end.position-elbow.position,o+d*u-elbow.position)*elbow.rotation;
   return end.position;
  }
  public void Draw(Shot s,V hip,int sign,bool partner){
   Reset();
   bool walking=s.view==5;
   if(walking){
    walk.SampleAnimation(host,Mathf.Repeat(s.phase,1)*walk.length);
    host.transform.SetPositionAndRotation(V.zero,Quaternion.identity);
   }
   V pivot=Hip();
   V local=V.zero;
   if(!walking){
    bones["Head"].Rotate(Z,3*Sin(s.breath*2*PI)-4*s.sit,Space.World);
    float swing=Sin(2*PI*s.breath);
    foreach(string side in new[]{"L","R"}){
     float az=side=="L"?1:-1;
     bool near=az*sign<0;
     V goal=P(9+2*swing+18*s.sit,2+8*s.sit,az*21);
     if(near&&s.view==3)goal=V.Lerp(goal,P(29,15-s.action*s.lift,-17),s.phase);
     if(near&&s.view==4)goal=V.Lerp(goal,P(27.15f,41,az*17),s.phase);
     V k=Reach(side,pivot+goal/Unit,P(-1,-1,az*.24f));
     if(near){
      local=(k-pivot)*Unit;
      // The high-five sensor sits at the forward surface, not the wrist joint.
      if(s.view==4)local.x+=4.85f*s.phase;
     }
    }
   }
   V Map(V v)=>hip+P(sign*v.x,v.y,sign*v.z);
   palm=Map(local);
   V[] vs=Bake();
   for(int k=0;k<vs.Length;k++)vs[k]=Map((vs[k]-pivot)*Unit);
   for(int i=0;i<tris.Length;i+=3){
    int a=tris[i],b=tris[i+1],c=tris[i+2];if(!keep[a]||!keep[b]||!keep[c])continue;
    V n=V.Cross(vs[b]-vs[a],vs[c]-vs[a]).normalized;
    float light=.91f+.19f*n.y-.11f*n.z-.13f*n.x;
    int col=colors[a];
    if(partner&&((col>>16)>185&&((col>>8)&255)>80&&(col&255)<60))col=teal;
    if((col>>16)>180&&((col>>8)&255)<135&&(col&255)>100)col=partner?0x5d427f:navy;
    Tri(vs[a],vs[b],vs[c],col,light);
   }
  }
 }
 static Character actor;
 // In a side cutaway the same marked point along a leg always has the same depth.
 static void Leg(V hip,V knee,V ankle,bool near,bool other,float heel){
  int cloth=other?0x5d427f:(near?navy:ink);
  Tube(hip,knee,5.75f,5.6f,cloth);
  Ball(knee,5.7f,cloth);
  Tube(knee,ankle,5.5f,3.6f,cloth);
  Tube(V.Lerp(ankle,knee,.08f),V.Lerp(ankle,knee,.16f),4.4f,4.5f,near?gold:0xb27843);
  Shoe(ankle,heel,near,0);
 }
 static V Bend(V hip,V ankle,float shin,out float miss){
  V axis=ankle-hip;
  float d=axis.magnitude;
  miss=Max(0,d-44-shin);
  V u=axis.normalized;
  d=Min(44+shin,d);
  float a=(44*44-shin*shin+d*d)/(2*d);
  return hip+u*a+P(-u.y,u.x)*Sqrt(Max(0,44*44-a*a));
 }
 static void Door(){
  Box(49,0,0,9,183,70,0x98583b);
  Box(41,0,0,10,181,57,0xd3935b);
  Box(35,98,-17,2,20,12,0x673f3c);
  Tube(P(36,108,-17),P(29,108,-17),3.1f,3.1f,ink);
  Ball(P(29,108,-17),4.6f,gold);
 }
 static void Person(Shot s,bool partner){
  float h=partner?0:s.heel,shift=partner?0:s.lift;
  float shortBy=partner?0:s.shorten;
  float thigh=s.sit*PI/2;
  int sign=partner?-1:1;
  V hip=P(-44*Sin(thigh),7+shift+42-shortBy+44*Cos(thigh));
  if(s.view==4)hip.x=partner?32:-32;
  if(s.view==5)hip=P(0,89-3*Cos(4*PI*s.phase));
  if(s.view==6)hip.y=91;
  if(s.view==7)hip=P(s.step,91-3*Pow(s.step/15,2));
  if(s.view==8)hip=P(s.step,84);
  actor.Draw(s,hip,sign,partner);
  V nearK=V.zero,nearA=V.zero;
  float miss=0;
  for(int j=1;j>=-1;j-=2){
   bool near=j<0;
   if(!near&&(s.view==1||s.view==6||s.view==7||s.view==8))continue;
   V root=hip+Z*(7.55f*j);
   V ankle=P(s.view==4?hip.x:0,7+shift,root.z);
   V knee=ankle+Y*(42-shortBy);
   if(s.view==5){
    float phase=Mathf.Repeat(s.phase+(near?.5f:0),1);
    float x=phase<.5f?25-100*phase:-25+50*SmoothStep(0,1,2*phase-1);
    float y=phase<.5f?0:14*Sin(PI*(phase*2-1));
    ankle=P(x,7+y,root.z);
    knee=Bend(root,ankle,42,out miss);
    if(miss>.0001f)throw new Exception("Impossible walking pose");
   }
   if(s.view==6||s.view==7||s.view==8){
    ankle.x=(19-Sqrt(361-h*h))*s.toe;
    knee=Bend(root,ankle,42-shortBy,out miss);
    if(miss>0)ankle=V.MoveTowards(ankle,root,miss);
   }
   if(partner){
    // Opposite-facing shoes use the same shoe profile, mirrored around the ankle.
    GL.End();GL.PushMatrix();GL.MultMatrix(Matrix4x4.TRS(P(2*hip.x,0),Quaternion.identity,P(-1,1,1)));GL.Begin(GL.TRIANGLES);
    Leg(root,knee,ankle,near,true,h);
    GL.End();GL.PopMatrix();GL.Begin(GL.TRIANGLES);
   }else Leg(root,knee,ankle,near,false,h);
   if(near){nearA=ankle;nearK=knee;}
  }
  V toe=nearA+P(sign*Sqrt(361-h*h),-7-h);
  if(!partner){
   Mark(hip);Mark(nearK);Mark(nearA);Mark(toe);Mark(actor.palm);
   Mark(P(-44,actor.Seat,-10));Mark(P(29,108,-17));
   Mark(P(19,0,nearA.z));Mark(P(0,0,nearA.z));
   trace.AddRange(new[]{Num(hip.y),Num(nearK.y),Num(nearA.y),Num(toe.x),Num(toe.y),Num(miss),Num(actor.palm.x),Num(actor.palm.y),Num(actor.palm.z)});
  }else Mark(actor.palm);
 }
 static void Draw(Shot s){
  Camera(s);
  Room(s);
  if(s.view==0||s.view==2)Chair(actor.Seat);
  if(s.view==3)Door();
  if(s.view==6||s.view==7||s.view==8)Box(19,-3.3f,-6,.65f,3.3f,13,gold);
  Person(s,false);
  if(s.view==4)Person(s,true);
  else{trace.Add("");trace.Add("");}
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG025_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG025_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/fit025-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  string[] inputs=File.ReadAllLines(path+".txt");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  actor=new Character(inputs);LoadChair(inputs[2]);
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  var room=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  room.Create();
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,id,view,hipX,hipY,kneeX,kneeY,ankleX,ankleY,toeX,toeY,palmX,palmY,seatX,seatY,knobX,knobY,pinX,pinY,groundX,groundY,hip,knee,ankle,forefoot,sole,miss,handX,handY,handZ,otherX,otherY");
   foreach(string row in File.ReadLines(path+".jsonl")){
    Shot s=JsonUtility.FromJson<Shot>(row);
    trace=new List<string>{n.ToString(),s.id.ToString(),s.view.ToString()};
    RenderTexture.active=room;GL.sRGBWrite=false;GL.Clear(true,true,Tint(0xddecf2));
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
  File.WriteAllText(path+"/done.txt",Application.unityVersion+" "+n+" "+Num(actor.Seat));
 }
}
