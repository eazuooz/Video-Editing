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

// Exposed faces, a contour from two tangents and a cross-block edit.
public class CatalogVoxel033 {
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
 static void Overhead(float pitch,float yaw,float width,V focus){
  Quaternion q=Quaternion.Euler(pitch,yaw,0);
  float h=width/2;
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-h,h,-h,h,1,160));
  GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(focus-60*(q*Z),q,V.one).inverse;
 }
 [Serializable] public class Shot {
  public int id,view;
  public float t;
 }
 [Serializable] class Panel {
  public string scene;
  public int[] cell,axis;
  public float[] xyz;
  public bool highlight;
  public V C=>P(cell[0],cell[1],cell[2]);
  public V N=>P(axis[0],axis[1],axis[2]);
  public V Corner(int j)=>P(xyz[j*3],xyz[j*3+1],xyz[j*3+2]);
 }
 static Dictionary<string,Panel[]> library;
 static V[] crate,ring;
 static int[] indices;
 static int faces,changed;
 static string state;
 static float A(float x)=>SmoothStep(0,1,Clamp01(x));
 static V Half=V.one*.5f;
 const int wood=0xda8852,sand=0xf2ad61,sea=0x248994,sky=0x5081cc;
 static void Load(string file,string coords){
  var asset=AssetDatabase.LoadAssetAtPath<GameObject>(file);
  var part=asset.GetComponentsInChildren<MeshFilter>(true).OrderByDescending(f=>f.sharedMesh.vertexCount).First();
  Mesh m=part.sharedMesh;
  crate=m.vertices.Select(v=>part.transform.TransformPoint(v)).ToArray();
  indices=m.triangles;
  Bounds box=new Bounds(crate[0],V.zero);
  foreach(V p in crate)box.Encapsulate(p);
  if(Min(box.size.x,Min(box.size.y,box.size.z))<.001f)throw new Exception("Missing scale model");
  for(int i=0;i<crate.Length;i++)crate[i]=V.Scale(crate[i]-box.center,P(1/box.size.x,1/box.size.y,1/box.size.z));
  library=File.ReadLines(coords).Select(line=>JsonUtility.FromJson<Panel>(line)).GroupBy(p=>p.scene).ToDictionary(g=>g.Key,g=>g.ToArray());
  ring=library["curve"].Select(r=>P(r.xyz[0],r.xyz[1])).ToArray();
 }
 static void Reference(V origin,float size){
  for(int j=0;j<indices.Length;j+=3){
   V a=crate[indices[j]],b=crate[indices[j+1]],c=crate[indices[j+2]];
   V n=V.Cross(b-a,c-a).normalized;
   Tri(origin+size*a,origin+size*b,origin+size*c,0xc08d5b,.72f+.33f*n.y-.24f*n.z);
  }
 }
 // On each exposed quad the narrow bevel and inset share an edge. Contact faces are absent.
 static void Tile(V a,V b,V c,V d,V n,int color,float bevel=.031f){
  float k=.78f+.24f*n.y-.12f*n.x+.1f*Abs(n.z);
  V m=(a+c)/2;
  V In(V v)=>V.Lerp(v,m,bevel)+n*.009f;
  V u=In(a),v2=In(b),w=In(c),z=In(d);
  Quad(a,b,v2,u,color,.47f*k);Quad(b,c,w,v2,color,.63f*k);
  Quad(c,d,z,w,color,.41f*k);Quad(d,a,u,z,color,.69f*k);
  Quad(u,v2,w,z,color,k);
 }
 static void Surface(string shape, V origin, Func<Panel,int> color, Func<Panel,V> shift=null){
  state=shape;
  foreach(Panel f in library[shape]){
   V offset=(shift==null?V.zero:shift(f))-origin;
   Tile(f.Corner(0)+offset,f.Corner(1)+offset,f.Corner(2)+offset,f.Corner(3)+offset,f.N,color(f));
   faces++;
   if(f.highlight)changed++;
  }
 }
 static void Highlight(V target,float length){
  V a=target+Y*length;
  Tube(a+Y*.48f,a+Y*.23f,.041f,.041f,white);
  Tube(a+Y*.23f,a,.118f,0,white);
 }
 static void Stack(int i,float t){
  V center=V.one*1.5f;
  if(i<=4){
   state="plane";
   for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
    V a=P(x-.5f,y-.5f,0);
    Tile(a,a+Y,a+Y+X,a+X,-Z,x==0&&y==0?gold:y==1?mint:y==-1?wood:sky);
    faces++;
   }
   Highlight(-Z*.2f,.17f+.17f*Cos(2*PI*t));
  }else if(i==5){
   state="layers";
   // The nine columns grow into three real, separate slices before they meet.
   float h=Max(.001f,A(t*1.8f)),gap=.64f*Sin(PI*t);
   for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=0;z<3;z++){
    float mid=(z-1)*(h+gap);
    Box(x,y-.49f,mid,.981f,.98f,.982f*h,x==0&&y==0&&z==0?gold:y==1?mint:y==-1?wood:z==0?sky:sea);
    faces+=6;
   }
  }else{
   bool cut=i==8&&t>=.5f;
   Surface(cut?"hollow":"stack",center,f=>f.highlight?(cut?0x38e3d2:gold):f.cell[1]==2?mint:f.cell[1]==0?wood:sky);
   if(!cut)Highlight(P(0,0,-1.62f),.18f+.12f*Cos(2*PI*t));
  }
 }
 static void Pair(int i,float t){
  float g=i==11?t:i==12?1:i==13?1-t:0;
  if(g==0){
   Surface("pair",P(1,.5f,.5f),f=>f.cell[0]==0?sand:wood);
  }else{
   Surface("separated",P(1.5f,.5f,.5f),f=>f.axis[0]!=0&&f.axis[0]==1-f.cell[0]?red:f.cell[0]==0?sand:wood,
    f=>X*((f.cell[0]-1)*(.34f*g-.5f*(1-g))));
  }
  // A divider separates the scale example from the two blocks being counted.
  float yaw=i==11?-34*t:i==12?-34+68*t:i==13?34-62*t:-28;
  Quaternion q=Quaternion.Euler(20,yaw,0);
  V label=P(0,-.45f);
  V At(float x,float y)=>label+q*P(x,y,0);
  Reference(At(-1.51f,-1.59f),.48f);
  Tube(At(-1.95f,-1.01f),At(1.95f,-1.01f),.014f,.014f,navy);
 }
 static void Stroke(V a,V b,float z,float radius,int color)=>Tube(a+Z*z,b+Z*z,radius,radius,color,8);
 static void Round(int i,float t){
  state="slice";
  float r=1.1f;
  V past=r*X;
  for(int j=1;j<=96;j++){
   float a=2*PI*j/96;
   V p=r*(X*Cos(a)+Y*Sin(a));
   if(i<=22){
    Tri(.23f*Z,.23f*Z+past,.23f*Z+p,0x215968);
    Stroke(past,p,0,.014f,mint);
   }
   past=p;
  }
  if(i==16){
   for(int j=-2;j<=2;j++)for(int k=-2;k<=2;k++){
    if(j*j+k*k<=6&&t<.65f)Box(j*.4f,k*.4f-.19f,-.16f,.38f,.38f,.22f,sky);
   }
  }
  if(i>=17&&i<=22){
   float l=i==17?2*t:2;
   for(int j=-2;j<=2;j++){
    Stroke(P(j,-l),P(j,l),.12f,.011f,0x688eb2);Stroke(P(-l,j),P(l,j),.12f,.011f,0x688eb2);
    if(i<18)continue;
    for(int k=-2;k<=2;k++){
     if(i>=19&&j>=1&&j<=2&&k>=0&&k<=1)continue;
     V v=P(j,k);bool outside=v.magnitude>r;
     Stroke(v-X*.091f,v+X*.091f,-.05f,.027f,outside?gold:white);
     if(outside)Stroke(v-Y*.091f,v+Y*.091f,-.05f,.027f,gold);
    }
   }
   if(i>=19){
    V a=X,b=2*X,c=b+Y,d=X+Y;
    foreach(var line in new[]{(a,b),(b,c),(c,d),(d,a)})Stroke(line.Item1,line.Item2,-.03f,.014f,white);
    foreach(V v in new[]{a,b,c,d}){
     bool outside=v!=a;V u=v+.096f*(2*(v-P(1.5f,.5f)));
     Stroke(u-X*.046f,u+X*.046f,-.06f,.013f,outside?gold:white);
     if(outside)Stroke(u-Y*.046f,u+Y*.046f,-.06f,.013f,gold);
    }
    foreach(V hit in new[]{r*X,P(1,Sqrt(r*r-1))}){
     Ball(hit-Z*.091f,.037f,gold);
     if(i>=20){
      V tangent=P(-hit.y,hit.x).normalized*.55f*(i==20?t:1);
      Stroke(hit-tangent,hit+tangent,-.055f,.016f,red);
      Stroke(hit,hit-hit.normalized*.29f,-.042f,.012f,0x8bddfc);
     }
    }
    if(i>=21)Ball(ring[6]-Z*.12f,i==21?.056f*t:.056f,white);
   }
  }
  if(i>=22){
   float thickness=i<=22?0:i==23?.47f*t:.47f;
   float blend=i<24?0:i==24?t:1;
   for(int j=0;j<12;j++){
    if(i==22&&j>FloorToInt(12*t))continue;
    V a=ring[(j+6)%12],b=ring[(j+7)%12];
    if(i>=23){
     V off=Z*thickness;
     Color32 mixed=Color.Lerp(Tint(wood),Tint(0x7b98bf),blend*(.5f+.44f*a.x));
     int c=mixed.r*65536+mixed.g*256+mixed.b;
     Tri(-off,a-off,b-off,c);Quad(a-off,b-off,b+off,a+off,c,.66f);
     Tri(off,a+off,b+off,c,.76f);
     faces+=3;
    }
    V p=a-Z*(thickness+.14f),q=b-Z*(thickness+.14f);
    Stroke(p,q,0,.017f,gold);Ball(p,.04f,white);
   }
  }
 }
 static void Bundle(int i,float t){
  if(i<=29){
   state="bundles";
   for(int j=0;j<2;j++){
    V center=P(j==0?-8.08f:8.08f,0,0);
    Box(center.x,-8,0,16,16,16,j==0?(i==28?navy:sky):sea);
    for(int m=-8;m<=8;m++){
     float w=m%4==0?.075f:.031f;int c=m%4==0?white:navy;
     Stroke(center+P(m,-8),center+P(m,8),-8.08f,w,c);
     Stroke(center+P(-8,m),center+P(8,m),-8.08f,w,c);
     Stroke(center+P(m,8,-8),center+P(m,8,8),.04f,w,c);
     Stroke(center+P(-8,8,m),center+P(8,8,m),.04f,w,c);
    }
   }
   int col=i==28?2:0;
   Box(col+.59f,-6,-8.12f,1,1,.18f,gold);
   Highlight(P(col+.59f,-5,-8.54f),.3f);
   return;
  }
  bool cut=i>30||i==30&&t>=.5f;
  Surface(cut?"rightGone":"leftRight",P(16,2.5f,2.5f),f=>f.cell[0]==16?gold:f.highlight?mint:sky);
  for(int j=0;j<2;j++){
   Box(j==0?-1:1,-.91f,0,1.96f,.17f,1.95f,i<32?(j==0?blue:sea):mint);
  }
  for(int j=0;j<6;j++)Stroke(P(0,-.72f+j*.29f),P(0,-.53f+j*.29f),-.53f,.02f,white);
 }
 static void Notch(int i,float t){
  bool cut=i>=38||i==37&&t>=.5f;
  float gap=i==33?.78f*t:i==34?.78f:i==35?.78f*(1-t):0;
  if(gap>0){
   state="loose";
   for(int x=0;x<2;x++)for(int y=0;y<2;y++)for(int z=0;z<2;z++){
    V p=(P(x,y,z)-Half)*(gap+1);
    Box(p.x,p.y-.5f,p.z,1,1,1,(x+y+z)%2==0?wood:sand);
    faces+=6;
   }
  }else Surface(cut?"seven":"eight",V.one,f=>f.highlight&&i>=36?(cut?0x44ffe4:red):(f.cell.Sum()%2==0?wood:sand));
 }
 static void Draw(Shot s){
  int i=s.id;float t=A((s.t-.06f)/.88f);
  faces=changed=0;state="";
  Begin(main);
  switch(s.view){
   case 1:{
    float angle=i<5?0:i==5?t:1;
    Overhead(21*angle,-29*angle,4.9f+2.2f*angle,V.zero);break;
   }
   case 2:Overhead(20,i==11?-34*t:i==12?-34+68*t:i==13?34-62*t:-28,5.35f,P(0,-.45f));break;
   case 3:{
    float focus=i<19?0:i==19?t:i<=21?1:i==22?1-t:0;
    float rot=i<23?0:i==23?t:1;
    Overhead(12*rot,-31*rot,3.7f-1.74f*focus,P(1.41f,.47f)*focus);break;
   }
   case 4:if(i<=29)Overhead(15,-17,44,V.zero);else Overhead(22,-32,5.55f,P(0,-.12f,0));break;
   case 5:{
    float az=i==33?-20-48*t:i==34?-68-61*t:i==35?-129-6*t:i==39?-135-180*t:-135;
    Overhead(i==39?35-70*t:35,az,i<=35?6.6f:5.15f,V.zero);break;
   }
  }
  if(!mat.SetPass(0))throw new Exception("Vertex colour pass");
  GL.Begin(GL.TRIANGLES);
  switch(s.view){
   case 1:Stack(i,t);break;
   case 2:Pair(i,t);break;
   case 3:Round(i,t);break;
   case 4:Bundle(i,t);break;
   case 5:Notch(i,t);break;
  }
  GL.End();
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG033_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG033_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))
   throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/voxel033-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  string[] entries=File.ReadAllLines(path+".txt");
  Load(entries[0],entries[1]);
  var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/Grass032.shader");
  if(!shader||!shader.isSupported||ShaderUtil.ShaderHasError(shader))throw new Exception("Colour shader unavailable");
  mat=new Material(shader);
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",new[]{
   $"scale model {crate.Length} vertices {indices.Length/3} triangles",
   $"contour {ring.Length} vertices",
   string.Join(",",library.Select(pair=>pair.Key+"="+pair.Value.Length))
  });
  main=Target(1080);
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,id,view,t,state,faces,emphasized");
   foreach(string text in File.ReadLines(path+".jsonl")){
    Shot s=JsonUtility.FromJson<Shot>(text);
    GL.PushMatrix();Draw(s);GL.PopMatrix();
    RenderTexture.active=main;
    read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
    File.WriteAllBytes(path+$"/{n:D5}.png",read.EncodeToPNG());
    log.WriteLine(string.Join(",",n,s.id,s.view,Num(s.t),state,faces,changed));
    n++;
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;
  main.Release();
  foreach(var o in new O[]{main,read,mat})O.DestroyImmediate(o);
  File.WriteAllText(path+"/done.txt",Application.unityVersion+" "+n);
 }
}
