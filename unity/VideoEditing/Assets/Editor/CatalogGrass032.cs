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

// A grass patch, two blades, wind, cutout cards and a measured submission comparison.
public class CatalogGrass032 {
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

 static string Num(float x)=>x.ToString("F5",System.Globalization.CultureInfo.InvariantCulture);

 static readonly Quaternion flat=Quaternion.identity;
 const int shadow=0x293552;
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
  public int id,view,stage,cards,count,group;
  public float t,zoom,grow,angle,shift,pin;
 }
 static Mesh plant;
 static Texture2D cutout;
 static Material bladeMat,clumpMat;
 static int retained, submits, meshCount;
 static float root,tip,width;

 static Mesh ReadPlant(string source){
  // Keep the imported clump geometry. Fit its actual world axes, not the FBX file axes.
  var model=AssetDatabase.LoadAssetAtPath<GameObject>(source);
  var input=model.GetComponentsInChildren<MeshFilter>(true).OrderByDescending(f=>f.sharedMesh.vertexCount).First();
  Mesh asset=input.sharedMesh;
  var pts=asset.vertices.Select(p=>input.transform.TransformPoint(p)).ToArray();
  Bounds bounds=new Bounds(pts[0],V.zero);
  foreach(var p in pts)bounds.Encapsulate(p);
  var d=bounds.size;
  if(Min(d.x,d.y)<.00001f)throw new Exception("Flat or empty grass asset");
  var offset=P(bounds.center.x,bounds.min.y,bounds.center.z);
  float scale=.5f/pts.Max(v=>new Vector2(v.x-offset.x,v.z-offset.z).magnitude);
  Color32[] colors=new Color32[pts.Length];
  for(int i=0;i<pts.Length;i++){
   V v=pts[i]-offset;
   float k=v.y/d.y;
   pts[i]=P(v.x*scale,k*.85f,v.z*scale);
   float light=Clamp01(.4f+pts[i].x);
   colors[i]=Color.Lerp(Tint(0x196150),Tint(light>.69f?0xffdb73:0xb6ee61),k);
  }
  var m=new Mesh{name="Catalog single grass clump",vertices=pts,triangles=asset.triangles,colors32=colors};
  m.RecalculateBounds();return m;
 }
 static V[] localGrass;
 static Color32[] shades;
 static int[] faces;
 static void Tuft(V garden,float diameter,float planted,float rot){
  var q=Quaternion.AngleAxis(rot,Y);
  foreach(int idx in faces){
   V v=localGrass[idx]*diameter;v.y*=planted;
   GL.Color(shades[idx]);
   GL.Vertex(garden+q*v);
  }
 }
 static void Stroke(V a,V b,int c,float r=.024f){
  Tube(a,b,r,r,c,8);
 }
 static void Ring(V p,float radius,int color,float thick){
  V a=p+X*radius;
  for(int i=1;i<=36;i++){
   float angle=i*PI/18;V b=p+radius*(Cos(angle)*X+Sin(angle)*Z);
   Stroke(a,b,color,thick);a=b;
  }
 }
 static void Lens(){
  Box(0,.06f,-.47f,1.04f,.72f,.87f,blue);
  Tube(P(0,.46f,-.18f),P(0,.46f,.19f),.25f,.42f,white);
  Tube(P(-.32f,.42f,-.55f),P(-.68f,.42f,-.55f),.21f,.31f,blue);
  Tube(P(0,.46f,.19f),P(0,.46f,.23f),.3f,.3f,ink);
 }
 static void Plot(Shot s){
  // The teaching camera is at (0,1,0). The audience can see its limits from above.
  Box(0,-.63f,8.9f,17.25f,.58f,18.8f,0x305357);
  for(int j=0;j<6;j++)for(int i=0;i<8;i++){
   float x=2*i-7,z=j*3+2;
   Box(x,-.09f,z,1.97f,.07f,2.97f,(j+i)%2==0?0x345c50:0x2b574d);
  }
  Lens();
  bool wedge=s.id>=5;
  if(wedge){
   for(int dir=-1;dir<2;dir+=2)Stroke(P(0,.03f,0),P(dir*8.45f,.03f,8.45f),0x6deaff,.069f);
   Stroke(P(0,.035f,0),P(0,.035f,1.55f),white,.052f);
   Tube(P(0,.035f,1.48f),P(0,.035f,2.04f),.22f,0,white);
  }
  if(s.id>=6){
   for(int k=0;k<16;k++)Stroke(P(k-7.95f,.08f,15),P(k-7.21f,.08f,15),gold,.069f);
  }
  if(s.id>=7){
   float amount=s.id==7?SmoothStep(0,1,Min(1,s.t/.42f)):1;
   if(amount>0){
    Tri(P(0,.047f,0),P(-5.25f,.047f,15),P(5.25f,.047f,15),0x253346);
    for(int side=-1;side<2;side+=2)
     Stroke(P(side*1.4f,.09f,4),P(side*5.25f,.09f,15),0xff9275,.061f);
    Box(0,0,4,2.8f,2*amount,.19f,0xe96847);
    Box(0,2*amount,4,2.8f,.08f,.21f,0xffb372);
   }
  }
  if(s.grow==0)return;
  for(int j=0;j<6;j++)for(int i=0;i<8;i++){
   float x=2*i-7,z=3*j+2;
   float nearest=z-.25f;
   int omit=Abs(x)-.25f>z+.25f?1:nearest>15?2:nearest>4&&4*(Abs(x)+.25f)<1.4f*nearest?3:4;
   V basePt=P(x,.10f,z);
   bool cut=omit<=s.stage;
   int code=omit==1?0x61d4ff:omit==2?gold:0xf48c7b;
   if(cut){
    Shadow(x,z,.49f,.49f,0x1a3040,.095f);
    if(s.id==4+omit){
     Stroke(basePt+(X+Z)*.28f,basePt-(X+Z)*.28f,code,.066f);
     Stroke(basePt+(X-Z)*.28f,basePt-(X-Z)*.28f,code,.066f);
    }
    continue;
   }
   retained++;
   Shadow(x,z,.59f,.59f,0x102f31,.093f);
   Shadow(x,z,.49f,.49f,0x47705d,.095f);
   if(omit==s.id-4&&omit<4)Ring(basePt,.59f,code,.052f);
   if(s.id==8 && x==3 && z==8)Ring(basePt,.77f+Sin(2*PI*s.t)*.07f,gold,.09f);
   // The mesh fits its 0.5 m box. A larger base and markers are diagram aids.
   Tuft(basePt,.50f,s.grow,x*40+z*13);
   // In the close view fill each root circle with shoots, contained in the half-metre box.
   if(s.zoom<.55f&&s.grow>0){
    for(int m=0;m<27;m++){
     float phase=m*2.4f+x*3+z*7;
     float len=s.grow*(.28f+.06f*Cos(phase*4));
     V side=P(Cos(phase),0,Sin(phase));
     V start=basePt+side*.081f;
     V mid=start+side*.045f*s.grow+Y*len*.61f;
     V end=start+side*.155f*s.grow+Y*len;
     V edge=V.Cross(side,Y)*.038f;
     int blade=m%5==0?0xe8b653:0x97d949;
     Quad(start-edge,start+edge,mid+edge*.7f,mid-edge*.7f,blade,.67f);
     Tri(mid-edge*.7f,mid+edge*.7f,end,blade);
    }
   }
   if(s.zoom>.4f){
    Tube(basePt+Y*.07f,basePt+Y*.69f,.066f,.066f,0xc7f380,7);
    Ball(basePt+Y*.72f,.245f,0xbbef64);
   }
  }
 }
 // Triangulated blade. Preserve both endpoints and vary only the number of sections.
 static void SegmentBlade(Shot s,int pairs,float place,float weight,int hue,bool showWire){
  float k=1-.901f*s.zoom;
  V Vtx(int index){
   float y=index/2/(float)pairs;
   float side=index%2==0?-1:1;
   float dx=.059f*(1-y*y)*side+s.shift*Lerp(1,y*y,weight);
   return P(k*(place+dx),k*(y-.5f),.03f*Sin(y*PI)*k);
  }
  int n=2*pairs;
  V offset=-Z*.016f;
  for(int j=0;j<n-1;j++){
   V a=Vtx(j),b=Vtx(j+1),c=Vtx(j+2);
   bool highlight=s.id==13&&s.grow<1&&j==FloorToInt(s.grow*(n-1));
   Tri(a,b,c,highlight?0xfffaac:hue,(.72f+.33f*j/n)*(j%2==0?.95f:1.12f));
   if(showWire){
    Stroke(a+offset,b+offset,ink,.0039f);Stroke(a+offset,c+offset,ink,.0039f);
    Stroke(b+offset,c+offset,ink,.0039f);
   }
  }
  if(showWire)for(int j=0;j<=n;j++)Ball(Vtx(j)+offset*2,.0105f,cream);
  root=Vtx(0).x+.059f*k-place*k;
  tip=Vtx(n).x-place*k;
 }
 static void Detail(Shot s){
  float k=1-.901f*s.zoom;
  bool wire=s.id<=15;
  if(s.view==2){
   width=k;
   // Pull back to the same angular field. Leave the two test blades in a central opening.
   if(s.zoom>.1f){
    for(int row=0;row<7;row++){
     float shift=Sin(row*1.7f)*.05f;
     for(int q=-5;q<=5;q++){
      if(row==3&&Abs(q)<=1)continue;
      float x=.131f*q+shift,y=.136f*(row-3)-.04f;
      if(Max(Abs(x),Abs(y))>.67f*s.zoom)continue;
      float scale=(.7f+.25f*Cos(q+row))*Min(1,(s.zoom-.1f)*1.5f);
      Shadow(x,.61f,.055f,.026f,0x26644c,y);
      for(int j=-3;j<=3;j++){
       V anchor=P(x+j*.009f,y,.60f);
       V mid=anchor+scale*P(j*.003f,.051f);
       V end=mid+scale*P(.018f+j*.004f,.058f);
       Quad(anchor-X*.005f,anchor+X*.005f,mid+X*.004f,mid-X*.004f,0x367c61);
       Tri(mid-X*.004f,mid+X*.004f,end,(row+q)%3==0?0x819961:0x479975);
      }
     }
    }
   }
   for(int i=0;i<2;i++){
    if(i==1 && s.id==13)continue;
    float x=i==0?-.43f:.24f;
    Box(x*k,-.545f*k,0,.43f*k,.042f*k,.23f*k,0x43655e);
    SegmentBlade(s,i==0?6:2,x,1,i==0?0x8de560:0xfbc650,wire);
   }
  }else{
   Box(0,-.6f,0,1.51f,.095f,.32f,0x305c51);
   Box(0,-.523f,0,.15f,.028f,.41f,gold);
   Stroke(P(0,-.62f,-.2f),P(0,-.508f,-.2f),gold,.009f);
   for(int i=-2;i<=2;i++)if(i!=0)
    SegmentBlade(s,6,i*.235f,s.pin,0x307774,false);
   SegmentBlade(s,6,0,s.pin,s.pin==0?0xffca55:0xb4f35f,true);
  }
 }
 static Texture2D PaintedGrass(){
  // One transparent swatch, twenty-four swept strokes, no game textures.
  const int size=512;
  Texture2D t=new Texture2D(size,size,TextureFormat.RGBA32,true,true);
  var px=new Color32[size*size];
  var rng=new System.Random(328);
  for(int j=0;j<24;j++){
   float start=85+((j*11)%24)*14.7f;
   float lean=(start-255)*.34f+((float)rng.NextDouble()-.5f)*66;
   float h=205+(float)rng.NextDouble()*263;
   for(int py=0;py<h;py++){
    float y=py/h;
    float center=start+lean*y*y+Sin(y*2.8f+j*.42f)*9;
    float r=11.2f*(1-y*y)+.15f;
    for(int x=Max(0,CeilToInt(center-r));x<=Min(size-1,center+r);x++){
     Color tint=Color.Lerp(Tint(0x1c6b53),Tint(j%4==0?0xffbe46:0xacea55),Pow(y,.78f));
     if(x<center)tint*=.78f;
     tint.a=1;
     px[size*py+x]=tint;
    }
   }
  }
  t.SetPixels32(px);t.wrapMode=TextureWrapMode.Clamp;t.Apply();return t;
 }
 static void Card(Shot s,int index,bool border){
  float a=(s.angle+60*index)*Deg2Rad;
  V side=.54f*(X*Cos(a)+Z*Sin(a)),low=-Y*.43f,high=Y*.52f+X*s.shift;
  V p0=low-side,p1=low+side,p2=high+side,p3=high-side;
  if(border){
   int color=index==0?0xffba4a:index==1?0x6bddfa:0xf08f96;
   Stroke(p0,p1,color,.006f);Stroke(p1,p2,color,.006f);
   Stroke(p2,p3,color,.006f);Stroke(p3,p0,color,.006f);
  }else{
   GL.Color(Color.white);
   float span=s.id==23?0:s.id==24?SmoothStep(0,1,Min(1,s.t*1.35f)):1;
   V b=V.Lerp(p0,p1,span),c=V.Lerp(p3,p2,span);
   GL.TexCoord2(0,0);GL.Vertex(p0);GL.TexCoord2(span,0);GL.Vertex(b);GL.TexCoord2(span,1);GL.Vertex(c);
   GL.TexCoord2(0,0);GL.Vertex(p0);GL.TexCoord2(span,1);GL.Vertex(c);GL.TexCoord2(0,1);GL.Vertex(p3);
  }
 }
 static void Cards(Shot s){
  Shadow(0,0,.646f,.646f,0x234740,-.439f);
  Ring(-Y*.442f,.652f,0x55a29c,.01f);
  if(s.id==23){
   for(int i=0;i<24;i++){
    float pos=(i-11.5f)*.033f;
    V anchor=P(pos,-.43f,-.15f);
    V bend=P(pos*.85f,-.04f+Sin(i)*.066f,-.15f);
    V top=P(pos*1.2f+.022f*Sin(i),.28f+Sin(2.2f*i)*.145f,-.15f);
    Quad(anchor-X*.014f,anchor+X*.014f,bend+X*.01f,bend-X*.01f,0x4b995c);
    Tri(bend-X*.01f,bend+X*.01f,top,i%4==0?0xfac04b:0xace965);
   }
  }
  if(s.id==25){
   float x=.4f*Sin(PI*2*s.t);
   Ball(P(x,-.146f,.14f),.103f,0xffad40);
  }
  if(s.id!=28&&s.id!=29)
   for(int i=0;i<s.cards;i++)Card(s,i,true);
  GL.End();
  if(!bladeMat.SetPass(0))throw new Exception("Cutout material");
  GL.Begin(GL.TRIANGLES);
  for(int i=0;i<s.cards;i++)Card(s,i,false);
 }
 static Matrix4x4[] positions;
 static void PlotInstances(Shot s){
  positions=new Matrix4x4[s.count];
  Box(0,-.32f,0,7.5f,.28f,6.65f,0x28514f);
  for(int i=0;i<20;i++){
   float z=(i/5-1.5f)*1.44f;
   float x=(i%5-2)*1.4f;
   Shadow(x,z,.58f,.58f,0x133d39,0);
   Shadow(x,z,.505f,.505f,i>=s.count?0x295950:0x45664a,.005f);
   if(i<s.count)
    positions[i]=Matrix4x4.TRS(P(x,.01f,z),Quaternion.identity,V.one*1.17f);
  }
 }
 static void Execute(Shot s){
  if(s.count==0)return;
  var cb=new UnityEngine.Rendering.CommandBuffer{name="Compare identical clumps"};
  try{
   cb.SetRenderTarget(main);
   // SetViewProjectionMatrices applies the platform projection internally.
   cb.ClearRenderTarget(true,false,Color.clear);
   cb.SetViewProjectionMatrices(GL.modelview,Matrix4x4.Ortho(-4.54f,4.54f,-4.54f,4.54f,1f,160f));
   if(s.group==0){
    foreach(var pos in positions){cb.DrawMesh(plant,pos,clumpMat,0,1);submits++;}
   }else{
    cb.DrawMeshInstanced(plant,0,clumpMat,1,positions,s.count);
    submits++;
   }
   Graphics.ExecuteCommandBuffer(cb);
   meshCount=positions.Length;
  }finally{cb.Release();}
 }
 static void Draw(Shot s){
  retained=submits=meshCount=0;root=tip=width=0;
  Begin(main);
  switch(s.view){
   case 1:
    Overhead(24+53*s.zoom,0,3.56f+19.01f*s.zoom,V.Lerp(P(.99f,.3f,2.38f),P(0,.34f,8.85f),s.zoom));break;
   case 2:case 3:Overhead(3.5f,0,1.57f,P(0,-.019f,0));break;
   case 4:Overhead(8+56*s.zoom,0,1.67f,P(0,-.03f,0));break;
   case 5:Overhead(49,0,9.08f,P(0,.38f,0));break;
   default:throw new Exception("Unknown study");
  }
  if(!mat.SetPass(0))throw new Exception("Grass pass");
  GL.Begin(GL.TRIANGLES);
  switch(s.view){
   case 1:Plot(s);break;
   case 2:case 3:Detail(s);break;
   case 4:Cards(s);break;
   case 5:PlotInstances(s);break;
  }
  GL.End();
  if(s.view==5)Execute(s);
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG032_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG032_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))
   throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/grass032-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  plant=ReadPlant(File.ReadAllLines(path+".txt")[0]);
  localGrass=plant.vertices;faces=plant.triangles;shades=plant.colors32;
  var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/Grass032.shader");
  if(!shader||!shader.isSupported||ShaderUtil.ShaderHasError(shader)||!SystemInfo.supportsInstancing)
   throw new Exception("Instancing unavailable");
  mat=new Material(shader);bladeMat=new Material(shader);cutout=PaintedGrass();bladeMat.mainTexture=cutout;
  clumpMat=new Material(shader){enableInstancing=true};
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",new[]{
   $"plant {localGrass.Length} vertices {faces.Length/3} triangles",
   $"Instancing {SystemInfo.supportsInstancing} material {clumpMat.enableInstancing}",
   "camera 0,1,0 horizontal half-angle 45; depth 15; wall z4 x+-1.4 height 2",
   "24 strokes per alpha texture, 2 triangles per card"
  });
  main=Target(1080);
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,id,view,t,retained,height,root,tip,cards,angle,shift,positions,requests");
   foreach(string text in File.ReadLines(path+".jsonl")){
    Shot s=JsonUtility.FromJson<Shot>(text);
    GL.PushMatrix();Draw(s);GL.PopMatrix();
    RenderTexture.active=main;
    read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
    File.WriteAllBytes(path+$"/{n:D5}.png",read.EncodeToPNG());
    log.WriteLine(string.Join(",",n,s.id,s.view,Num(s.t),retained,Num(width),Num(root),Num(tip),s.cards,Num(s.angle),Num(s.shift),meshCount,submits));
    n++;
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;
  main.Release();
  foreach(var o in new O[]{main,read,mat,bladeMat,cutout,plant,clumpMat})O.DestroyImmediate(o);
  File.WriteAllText(path+"/done.txt",Application.unityVersion+" "+n);
 }
}
