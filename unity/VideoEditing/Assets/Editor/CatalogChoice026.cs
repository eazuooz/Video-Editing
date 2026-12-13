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

// All scenes use one orthographic tabletop. Three imported project meshes
// are measured in model space before being placed on the common layout.
public class CatalogChoice026 {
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
  public float key,roll,opening,choose,t;
 }
 static V origin,right,up,look;
 static float scale;
 static void Camera(Shot s){
  float size=s.view==1?224:216;Quaternion q=Quaternion.Euler(s.view==3?47:(s.view==1?17:10),0,0);
  right=q*X;up=q*Y;look=q*Z;origin=P(0,0);scale=1080/size;
  float h=size*.5f;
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
    if(path.EndsWith("Coin.fbx")){
     if(v.y<Min(v.x,v.z))p=P(p.x,p.z,-p.y);
     else if(v.x<v.z)p=P(p.z,p.y,-p.x);
    }else if(v.x<v.z)p=P(p.z,p.y,-p.x);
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
 static Prop door,chest,coin;
 static readonly Quaternion flat=Quaternion.identity;
 const int aqua=0x35cfc4,purple=0x6650aa,orange=0xf4884d,night=0x122945,ply=0xb47241;
 static float Ease(float t,float start=0,float end=1){
  float u=Clamp01((t-start)/(end-start));return u*u*(3-2*u);
 }
 static void Ring(V center,float radius,float w,int color){
  V a=center+radius*X;
  for(int j=1;j<=24;j++){
   float t=j*PI/12;V b=center+radius*(X*Cos(t)+Y*Sin(t));
   Tube(a,b,w,w,color,8);a=b;
  }
 }
 static void Key(V p,float scale){
  V stem=p-12*scale*Y;
  Ring(p+10*scale*Y,7*scale,2.65f*scale,gold);
  Tube(stem,p+4*scale*Y,2*scale,2*scale,gold);
  for(int i=0;i<2;i++)Box(stem.x+2*scale,stem.y+i*4.7f*scale,stem.z,7*scale,2.8f*scale,4*scale,gold);
 }
 static void Dice(V center,float width,int face,Quaternion rot){
  float r=width*.5f;
  void Side(V n,V x,V y,int count){
   V c=center+rot*n*r,a=rot*x*r,b=rot*y*r;
   float lit=.87f+.14f*(rot*n).y-.09f*(rot*n).x;
   Quad(c-a-b,c+a-b,c+a+b,c-a+b,0xb1ccdd,lit);
   c+=rot*n*.04f;a*=.95f;b*=.95f;
   Quad(c-a-b,c+a-b,c+a+b,c-a+b,n==-Z?white:0x8296af,lit+.08f);
   void Dot(float i,float j){
    V p=c+.55f*(a*i+b*j);
    Tube(p,p+rot*n*.19f,.155f*r,.155f*r,n==-Z?(count==1?red:night):0x465672,16);
   }
   if(count%2==1)Dot(0,0);
   if(count>=2){Dot(-1,1);Dot(1,-1);}
   if(count>=4){Dot(1,1);Dot(-1,-1);}
   if(count==6){Dot(-1,0);Dot(1,0);}
  }
  int top=face==1||face==6?2:1,side=face==2||face==5?3:2;
  if(face==6||face==1)side=3;
  Side(-Z,X,Y,face);Side(Z,X,Y,7-face);
  Side(Y,X,Z,top);Side(-Y,X,Z,7-top);
  Side(X,Z,Y,side);Side(-X,Z,Y,7-side);
 }
 static void Gate(Shot s,int sign){
  float x=sign*50;
  int c=sign==1?aqua:orange;
  float angle=sign>0?s.opening*100:0;
  Box(x,-37,53,84,122,6,night);
  Box(x,-35,26,72,4,60,0x56738c);
  Box(x,-34,49,58,94,3,0x20334a);
  foreach(int edge in new[]{-1,1}){
   Box(x+edge*34,-34,1,10,100,13,0x3d5675);
   for(int j=0;j<5;j++)Box(x+edge*34,-34+j*20,0,12,19,16,0x7392ad);
  }
  Box(x,64,0,84,9,16,c);
  Box(x,60,0,72,4,15,night);
  chest.Show(P(x,-14,25),P(42,33,29),flat,gold,0xaf542b);
  if(angle>60)coin.Show(P(x,16+3*Sin(s.t*PI),30),P(21,21,4),Quaternion.Euler(0,-12,0),gold,0xffdd68);
  Quaternion q=Quaternion.Euler(0,-angle,0);
  V hinge=P(x+28,12,0),p=hinge+q*P(-28,0);
  door.Show(p,P(56,93,7),q,sign==1?0x217c83:0xa64d39,sign==1?0x144658:0x783544);
  for(int j=-2;j<=2;j++){
   V a=p+q*P(j*10,-41,-3.8f);
   Tube(a,a+q*(79*Y),.55f,.55f,sign>0?0x256364:0x63363a,6);
  }
  foreach(int h in new[]{-29,29}){
   V a=p+q*P(-24,h,-4.2f);
   Tube(a,a+q*(48*X),2,2,sign>0?0x48a09a:0xbf6a4e,7);
   foreach(int edge in new[]{-1,1})Ball(p+q*P(edge*19,h,-6),1.8f,0xffcb73);
  }
  Ball(p+q*P(-19,1,-5),3.5f,gold);
  if(angle>60){
   Box(x,-13,9,40,3,2,0xf1b653);
   Box(x,-16,6,8,10,4,0xffdf7a);
  }
  // Key slots stay fixed to the frame, even when the door swings.
  Shadow(x,-50,24,17,night,-34);
  Box(x,-34,-49,33,23,20,0x284667);
  Box(x,-12,-49,38,4,23,c);
  Box(x,-8,-49,12,.4f,6,night);
 }
 static void Doors(Shot s){
  Box(0,-47,75,600,300,4,0x436884);
  Box(0,-41,-60,560,6,380,0x254561);
  for(int i=-6;i<=6;i++)for(int j=-4;j<=1;j++)
   Box(i*36,-36.1f,j*43,35.5f,1.1f,42.5f,(i+j)%2==0?0x345870:0x3b5e78);
  Gate(s,-1);Gate(s,1);
  float u=Abs(s.key),h=Sin(u*PI)*32;
  V p=P(50*s.key,17-16*u+h,-48);
  if(s.id==13)p+=Y*Sin(s.t*PI*4)*1.25f;
  Key(p,1.15f);
  if(s.key!=0&&u==1)Ring(p+Y*11-Z*6,15,1.45f,s.key>0?mint:(s.roll==1?red:gold));
  V die=P(0,-14,-149);
  Shadow(0,-149,34,27,night,-34.5f);
  if(s.roll>0){
   float t=s.roll,bounce=Abs(Sin(t*PI*2))*(1-t)*32;
   Quaternion q=Quaternion.Euler((1-t)*360,(1-t)*270-12,0);
   float support=21*(Abs((q*X).y)+Abs((q*Y).y)+Abs((q*Z).y));
   V spot=die+P((t-1)*22,bounce+support-21,0);
   Dice(spot,42,4,q);
  }else{
   Box(0,-35,-149,44,42,44,0x153351);
   Box(0,4,-149,48,5,47,gold);
  }
  Mark(p+11*Y);Mark(die);
 }
 static void Board(){
  Box(0,-180,52,520,360,12,0x294766);
  Box(0,-91,40,198,168,9,0x1c3550);
  Box(0,-93,35,190,5,37,ply);
  Box(0,67,35,190,5,37,ply);
 }
 static void Tally(Shot s){
  Board();
  for(int col=0;col<2;col++){
   float x=col==0?-46:46;
   int hue=col==0?orange:aqua;
   bool on=col==0?s.choose>=1:s.choose>=2;
   Box(x,-77,28,81,129,9,on?0x325b66:0x263e57);
   Box(x,52,27,81,6,14,hue);
   for(int idx=0;idx<3;idx++){
    int p=1+idx*2+col;
    float y=23-idx*39;
    float a=Ease(s.choose-col,idx*.25f,.5f+idx*.25f);
    Box(x,y-16,19,72,32,12,0x162942);
    Dice(P(x-15,y,-1),27,p,Quaternion.Euler(0,-11,0));
    if(a>.01f)Key(P(x+20,y-2+20*(1-a),-12),a*.7f);
    else if(s.id==17&&col==1){
     Tube(P(x+14,y-7,-4),P(x+27,y+6,-4),1.9f,1.9f,red);
     Tube(P(x+14,y+6,-4),P(x+27,y-7,-4),1.9f,1.9f,red);
    }
   }
  }
  Mark(P(-46,50,0));Mark(P(46,50,0));
 }
 // Seven segments on wood tiles. These are our own markers rather than screenshots.
 static void Number(float x,float y,float z,int n,float scale,int color){
  int[] seg={63,6,91,79,102,109,125,7,127,111};
  float[] px={0,1,1,0,-1,-1,0},py={2,1,-1,-2,-1,1,0};
  for(int j=0;j<7;j++){
   if((seg[n]&(1<<j))==0)continue;
   bool horiz=px[j]==0;
   float h=(horiz ? .57f:2.17f)*scale,w=(horiz?2.45f:.57f)*scale;
   Box(x+px[j]*scale,y+py[j]*scale-h/2,z,w,h,.6f,color);
  }
 }
 static void Tile(float x,float y,float z,int rank,bool focus,bool selected){
  int rim=focus?gold:(selected?mint:0x92b4ce);
  Box(x,y-18,z,22,36,6,rim);
  Box(x,y-15.8f,z-3,19,31.6f,1,focus?0xffda77:cream);
  if(rank==10){
   Box(x-5.5f,y-7,z-4,2,14,.6f,night);Number(x+2,y,z-4,0,3.2f,night);
  }else Number(x,y,z-4,rank,4.6f,night);
 }
 static void Tiles(Shot s){
  Board();
  bool intro=s.id<=4;
  float draw=s.id==24?1-Ease(s.t,.55f,1):(s.id<=25?0:1);
  float drop=s.id==24?Ease(draw,.05f,.49f):(s.id==25?Ease(s.t,.35f,.85f):1);
  bool alt=s.id==4&&s.t>=.5f;
  int[] ranks=intro?(alt?new[]{9,9,8,7,5,4,3,2}:new[]{9,9,8,5,5,3,3,2}):new[]{10,9,9,8,8,4,2,2};
  int[] targets=intro?(alt?new[]{0,1}:new[]{3,4,5,6}):new[]{3,4,6,7};
  float selected=s.id==4?(alt?Ease(s.t,.54f,.9f):1-Ease(s.t,.08f,.46f)):s.choose;
  float rise=Ease(selected,0,.62f),slide=Ease(selected,.43f,1);
  Box(0,-54,12,198,6,39,0x986245);
  for(int j=0;j<8;j++){
   int order=Array.IndexOf(targets,j);
   float x=(j-3.5f)*24,y=-26,z=0;
   bool discard=!intro&&(j==0||j==5);
   if(discard&&drop==1)continue;
   if(discard){
    y+=drop*70;z-=drop*18;
   }
   if(!intro){
    float[] slots={0,0,1,2,3,0,5,7};
    if(!discard)x=Lerp(x,(slots[j]-3.5f)*24,Ease(drop,.74f,1));
   }
   if(order>=0){
    int final=intro?order:(order==3?4:order);
    int total=intro?targets.Length:5;
    x=Lerp(x,(final-(total-1)*.5f)*27,slide);
    y+=rise*54;z-=Sin(PI*selected)*28;
   }
   Tile(x,y,z,ranks[j],false,order>=0&&selected>.2f);
  }
  if(s.id==24)draw=Ease(draw,.5f,.95f);
  if(!intro&&draw>0){
   Tile(12,50-76*draw,0,5,false,false);
   Tile(Lerp(60,27,slide),50-76*draw+54*rise,-28*Sin(PI*s.choose),2,true,true);
  }
  Mark(P(60-33*slide,50-76*draw+54*rise,-28*Sin(PI*s.choose)));
  Mark(P(-11,28,0));
 }
 static void Paths(Shot s){
  Box(0,-14,0,340,8,400,0x203d58);
  for(int j=0;j<2;j++){
   float x=j==0?-46:46;
   for(int k=0;k<3;k++){
    float z=(k-1)*72;
    Box(x,-6,z,75,6,69,k==1?0x416e83:0x345874);
    Box(x-37,-1,z,2,3,68,0x6c8da2);Box(x+37,-1,z,2,3,68,0x6c8da2);
   }
   for(int k=0;k<10;k++)for(int n=0;n<2;n++)
    Box(x-33.75f+k*7.5f,.1f,-25+n*6,7.5f,.2f,6,(k+n)%2==0?white:ink);
   float steps=j==0?s.choose:2*s.roll;
   float zPos=-72+72*steps;
   float leap=Abs(Sin(steps*PI))*11;
   Shadow(x,zPos,18,15,night,.5f);
   Tube(P(x,1,zPos),P(x,6,zPos),18,16,j==0?mint:orange,26);
   coin.Show(P(x,20+leap,zPos),P(30,30,6),Quaternion.Euler(30,0,0),0xf0a02b,0xffcf46);
   Mark(P(x,20+leap,zPos));
  }
 }
 static void Draw(Shot s){
  Camera(s);
  trace.AddRange(new[]{Num(s.key),Num(s.roll),Num(s.opening),Num(s.choose),Num(s.t)});
  if(s.view==1)Doors(s);
  else if(s.view==0)Tiles(s);
  else if(s.view==2)Tally(s);
  else if(s.view==3)Paths(s);
  else throw new Exception("Unknown view");
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG026_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG026_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/choice026-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  string[] inputs=File.ReadAllLines(path+".txt");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  door=new Prop(inputs[0]);chest=new Prop(inputs[1]);coin=new Prop(inputs[2]);
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",new[]{door.info,chest.info,coin.info});
  var room=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  room.Create();
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,id,view,key,roll,opening,choose,t,markX,markY,otherX,otherY");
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
  File.WriteAllText(path+"/done.txt",Application.unityVersion+" "+n);
 }
}
