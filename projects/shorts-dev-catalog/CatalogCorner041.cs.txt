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

// 041. Two runners, one ruler, one changed input.
public class CatalogCorner041 {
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
  public int view,demo,tick,id,x0,y0,x1,y1,phase0,phase1,mode0,mode1,deck,extend,barrier;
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
   V Point(int i)=>foot+rot*(V.Scale(pose[indices[i]],P(.73f,1,.73f))*size);

   for(int i=0;i<indices.Length;i+=3){
    V a=Point(i),b=Point(i+1),c=Point(i+2);
    float h=(a.y-foot.y)/size;
    int color=h>.92f?ink:h>.77f?0xffdab0:h>.43f?(second?0x29dce7:0xff7041):h>.08f?0x213451:white;
    V normal=V.Cross(b-a,c-a).normalized;
    Tri(a,b,c,color,.82f+.25f*normal.y-.15f*normal.z);
   }
  }
 }
 static void Stone(float left,float bottom,float width,float height,float z,int color,int edge){
  if(width<=.01f||height<=.01f)return;
  float top=bottom+height;
  Box(left+width/2,bottom,z,width,height,2.0f,color);
  Box(left+width/2,top-.09f,z,width,.09f,2.04f,edge);
  for(int a=0;a<width-.02f;a++){
   float w=Min(1f,width-a);
   Box(left+a+.5f*w,bottom+.025f,z-1.025f,w-.035f,height-.145f,.04f,((a&1)==1?color:0x446884));
   Box(left+a+.5f*w,top-.21f,z-1.055f,.09f,.075f,.05f,edge);
  }
  Box(left+width/2,bottom,z-1.061f,width,.072f,.04f,edge);
 }
 static void Lane(Shot s,int row) {
  bool lower=row==1;
  int accent=lower?mint:0xff8455;
  float z=(540-(380+520*row))/(scale*Sin(6*Deg2Rad));
  float x=(lower?s.x1:s.x0)*.0001f, y=(lower?s.y1:s.y0)*.0001f;
  V foot=P(x,y,z);
  Mark(foot);
  // Tile grid is registered to the plane through the centre of the player.
  float back=z+3.6f, lineY=-3.6f*Tan(6*Deg2Rad);
  Box(1.5f,lineY-3.2f,back,25,11.85f,.08f,lower?0x173c4a:0x263953);
  for(int j=-8;j<=11;j++)Box(j,lineY-2.9f,back-.1f,.021f,10.5f,.05f,0x3c566e);
  for(int j=-2;j<=7;j++)Box(1.5f,lineY+j,back-.12f,19,.021f,.05f,0x3c566e);
  int rock=0x375b79;
  if(s.demo==1||s.demo==2){
   Stone(-7,-2.65f,17,1,z,rock,0x82aecc);
   float reach=lower?0:s.extend*.0001f;
   Stone(2-reach,4,6+reach,2,z,rock,gold);
   if(lower&&s.barrier>0)Stone(-1,0,1,3*s.barrier*.0001f,z,teal,mint);
  }else if(s.demo==3){
   Stone(-7,-1.25f,17,1.25f,z,rock,0x82aecc);
   Stone(3,0,3,1,z,teal,gold);
   if(!lower&&s.barrier>0)Stone(0,4,2*s.barrier*.0001f,1,z,rock,gold);
  }else if(s.demo==4){
   for(int a=-2;a<6;a++)Stone(-3,a,3,1,z,rock,0x8abcdc);
   Box(-.048f,-2,z-1.09f,.096f,8,.06f,gold);
  }else{
   float deck=s.deck*.0001f;
   for(int i=-1;i<=4;i+=5){
    Box(i,-2.96f,z+.6f,.35f,3.1f,.5f,navy);
    Box(i,-2.96f,z+.3f,.106f,3.1f,.12f,accent);
   }
   Stone(-1.5f,deck-.84f,6,.84f,z,teal,gold);
   for(int i=0;i<3;i++)Box(i+.5f,deck-.58f,z-1.13f,.77f,.21f,.12f,accent);
  }
  if(s.demo!=4){
   float floor=s.demo<=2?-1.65f:s.demo==3?(x>3.0f?1:0):s.deck*.0001f;
   Shadow(x,z,1.15f,.7f,ink,floor+.018f);
  }
  int phase=lower?s.phase1:s.phase0,mode=lower?s.mode1:s.mode0;
  actor.Show(foot,X-.38f*Z,3.86f,phase/60f,mode,lower);
  V marker=foot-1.5f*Z+1.5f*Tan(6*Deg2Rad)*Y;
  Ball(marker,.28f,ink);
  Ball(marker-.18f*Z,.211f,gold);
 }
 static void Draw(Shot s){
  trace.AddRange(new[]{s.id.ToString(),s.tick.ToString(),s.x0.ToString(),s.y0.ToString(),s.x1.ToString(),s.y1.ToString()});
  Camera(6,0,25,P(1.5f,0,0));
  Lane(s,0);Lane(s,1);
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG041_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG041_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/corner041-"+key;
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
