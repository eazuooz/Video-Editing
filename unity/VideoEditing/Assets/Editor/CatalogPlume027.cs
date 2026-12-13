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

// World-space smoke cards, a flood fill and a ray integration experiment.
public class CatalogPlume027 {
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
  public float yaw,gap,depth,light,t;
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

 static Prop fire;
 static readonly Quaternion flat=Quaternion.identity;
 const int wood=0x88482a, floor=0x42645e, ember=0xff6631, sky=0x122943;
 static float observedWidth,visibleWindow;
 static int rightCells;
 static void Camera(float pitch,float yaw,float size,V focus){
  Quaternion q=Quaternion.Euler(pitch,yaw,0);
  right=q*X;up=q*Y;look=q*Z;origin=focus;scale=1080/size;
  float h=size*.5f;
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-h,h,-h,h,1,1800));
  GL.modelview=Matrix4x4.Scale(P(1,1,-1))*Matrix4x4.TRS(focus-700*look,q,V.one).inverse;
  GL.Begin(GL.TRIANGLES);
 }
 static void Fire(float phase){
  Shadow(0,0,38,27,0x243b39,.4f);
  fire.Show(Y*7,P(58,13,47),flat,0x936850,0xc6996a);
  for(int j=0;j<6;j++){
   V a=P(Cos(j*PI/3),0,Sin(j*PI/3));
   Tube(23*a+Y*5,11*a+Y*14,4,4,wood);
   Tube(9*a+Y*9,a*7+Y*(27+6*Sin(phase+3*j)),8,0,ember,7);
  }
  Tube(Y*12,Y*(33+4*Sin(phase)),11,0,0xffba35);
  Tube(P(0,12,-10),P(2,25,-12),6,0,0xffeb92);
 }
 static void Border(V center,V u,V v,float thickness,int col){
  for(int j=-1;j<=1;j+=2){
   Tube(center+u*j-v,center+u*j+v,thickness,thickness,col,8);
   Tube(center+v*j-u,center+v*j+u,thickness,thickness,col,8);
  }
 }
 // Vertex alpha is computed on one coplanar mesh, whose normal follows the view only in the second pass.
 static void Card(V pivot,V u,float phase,float rise,int col){
  V halfW=u*48,halfH=Y*(54*rise);
  V center=pivot+halfH;
  Border(center,halfW,halfH,.85f,col);
  const int n=56;
  for(int j=0;j<n;j++)for(int i=0;i<n;i++){
   float h=(j+.5f)/n,x=(i+.5f)*2/n-1;
   float w=.7f*Sin(phase*.4f-6*h)*h;
   float noise=Mathf.PerlinNoise(4+x*3,8+h*3-phase*.22f);
   float radius=.13f+.55f*h+noise*.24f;
   float opacity=Clamp01(2.8f*(radius-Abs(x-w*.42f)))*(.44f+.78f*noise)*Clamp01((1-h)*6)*Clamp01(h*12);
   if(opacity<.01f)continue;
   Color32 color=Tint(0xffecd0,.73f+.33f*noise);
   color.a=(byte)(232*Clamp01(opacity));GL.Color(color);
   V a=center+halfW*(2f*i/n-1)+halfH*(2f*j/n-1),b=a+halfW*(2f/n),d=a+halfH*(2f/n),c=b+d-a;
   GL.Vertex(a);GL.Vertex(b);GL.Vertex(c);GL.Vertex(a);GL.Vertex(c);GL.Vertex(d);
  }
 }
 static void Camp(Shot s){
  Camera(11,s.yaw,224,Y*77);
  Box(0,-9,0,420,8,420,0x214353);
  Tube(P(0,-8),V.zero,95,95,floor,40);
  for(int i=0;i<27;i++){
   float a=i*2*PI/27;
   V p=P(Cos(a),0,Sin(a))*86;
   Tube(p,p+Y*.3f,1.25f,1.25f,cream,6);
  }
  for(int i=0;i<9;i++){
   float r=i*PI/16;
   V p=P(Sin(r),0,Cos(r))*109;
   Tube(p-Y*4,p+Y*47,4,4,wood);
   for(int k=0;k<3;k++)Tube(p+Y*(15+18*k),p+Y*(65+18*k+(i%3)*6),22-3*k,0,
    k==2?0x5d9983:(k==1?0x327a6e:0x1b5051),8);
  }
  for(int i=0;i<4;i++)Box(-59+i*38,1,80,36,27,8,0x996543);
  Box(-2,28,80,153,4,12,0xc48755);
  float phase=(s.id-3+s.t)*3;
  Fire(phase);
  V axis=s.id>=7?right:X;
  observedWidth=Abs(V.Dot(axis,right));
  Card(Y*31,axis,phase,s.id==3?.08f+.92f*s.t:1,s.id>=7?mint:gold);
  Mark(Y*85+axis*48);Mark(Y*85-axis*48);
  GL.End();
 }
 static void Icon(V p,V dir,int col){
  V side=V.Cross(Y,dir);
  Tube(p+Y*2,p+dir*16+Y*2,6,11,col,4);
  Tube(p-Y,p+Y*9,11,11,col,6);
 }
 static void Views(Shot s){
  Camera(87,0,245,P(0,0,0));
  V mid=-Z*19;
  Box(0,-8,-19,206,5,120,0x213c56);
  for(int j=0;j<2;j++){
   float side=j==0?-1:1;
   V p=mid+P(side*68,0,-68),dir=(mid-p).normalized,axis=V.Cross(Y,dir);
   int col=j==0?gold:mint;
   Icon(p,dir,col);
   for(int k=-1;k<=1;k+=2)Tube(p+Y*4,mid+axis*k*47+Y*4,.62f,.62f,col);
   Tube(mid-axis*47+Y*(7+j),mid+axis*47+Y*(7+j),2.3f,2.3f,col);
   Mark(p);
  }
  if(s.id==12&&s.gap>0){
   Box(33,1,2,5,19*s.gap,73,red);
   Ball(P(33,20*s.gap,14),6*s.gap+.01f,heelRed);
  }
  Ball(mid+Y*10,6,cream);
  GL.End();
  for(int j=0;j<2;j++){
   float yaw=j==0?45:-45;
   Quaternion q=Quaternion.Euler(0,yaw,0);
   Camera(0,yaw,420,q*P(j==0?102:-102,-27));
   int col=j==0?gold:mint;
   V u=s.id<11?X: right;
   Tube(P(0,0),Y*40,19,0,ember);
   Card(Y*34,u,s.t*3,1,col);
   GL.End();
  }
 }
 static void Partition(Shot s){
  Camera(56,16,266,P(0,8));
  const float side=21;
  rightCells=0;
  for(int z=-4;z<=4;z++)for(int x=-4;x<=4;x++){
   float u=x*side,v=z*side;
   Box(u,-5,v,20,5,20,((x+z)&1)==0?0x355873:0x284764);
   if(x==0 && (z!=0||s.gap<1)){
    Box(u,0,v,19,26*(z==0?1-s.gap:1),20,z==0?gold:0xb05a46);continue;
   }
   int d=x<0?Abs(x+3)+Abs(z):x+3+Abs(z);
   float reach=x>=0?(s.id<=16?0:Clamp01(s.depth-7-(d-3)*.75f)):Clamp01(1+s.depth-d);
   if(reach>0){
    if(x>0)rightCells++;
    float height=s.id==18?Lerp(3,Max(2,26-2*d),s.t):3;
    Box(u,0,v,18,reach*height,18,x==0?gold:(d<4?0x88f6e1:(d<7?0x49c3c6:0x4288b3)));
   }
   if(z==0&&x>=-3&&x<=3&&reach>=.99f){
    Tube(P(u,29,v),P(u,31,v),4,4,x==3?gold:white);
    if(x>-3)Tube(P(u-side,30,v),P(u,30,v),1.5f,1.5f,cream);
   }
  }
  Mark(P(0,11));Mark(P(63,30));
  GL.End();
 }

 // A top view and an orthographic integral through the same three depth layers.
 // Each layer has unit optical length in this teaching model. The view rotates around y.
 static void Mist(Shot s){
  Camera(0,0,220,V.zero);
  float delta=s.id==29?SmoothStep(0,1,s.t):0;
  float ang=s.yaw*Deg2Rad,ca=Cos(ang),sa=Sin(ang);
  V look2=P(sa,ca),side=P(ca,-sa);
  V center=P(0,51);
  for(int k=-1;k<=1;k++)for(int j=-3;j<=3;j++){
   float gap=Clamp01(1-Abs(j-delta))*s.gap;
   float occupied=Clamp01(s.depth-Abs(k)*2+(k<0?1:0));
   V p=center+P(25*j,25*k);
   Box(p.x,p.y-11,0,23,22,1,gap>.55f||occupied<.5f?0x294058:0x87a2b4);
  }
  Box(0,93,-2,154,5,2,cream);
  if(s.id==22||s.id==23||s.id==24){
   float beam=s.id==22?s.t:1;
   Tube(P(-94,51,-3),P(-94+94*beam,51,-3),2,2,gold);
   Ball(P(-96,51,-3),7,gold);
  }
  V cam=center-look2*57-Z*6;
  float travel=s.id==19?0:s.id==20?s.t:1;
  V tip=cam+look2*Min(99,99*travel);
  Tube(cam,tip,1.65f,1.65f,mint);
  Ball(tip,3,mint);
  Tube(cam-look2*5,cam+look2*8,5,8,white,6);
  Mark(cam);Mark(tip);
  float tr=Exp(-.35f*s.depth);
  visibleWindow=tr+.45f*s.light*(1-tr);
  // Evaluate density in world coordinates. At a 45 degree angle the
  // centre ray traverses x=-1,0,1 instead of the same column three times.
  const int w=184,h=78;
  for(int i=0;i<w;i++){
   float u=(i+.5f-w*.5f)/23;
   float[] layers=new float[3];
   for(int k=-1;k<=1;k++){
    float x=u/ca+k*sa/ca;
    float empty=Clamp01((.63f-Abs(x-delta))*6)*s.gap;
    layers[k+1]=Clamp01(s.depth-2*Abs(k)+(k<0?1:0))*(1-empty);
   }
   for(int j=0;j<h;j++){
    float y=(j+.5f-h*.5f)/23;
    float ray=0;
    for(int k=-1;k<=1;k++){
     float x=u/ca+k*sa/ca;
     float cloud=Clamp01((3.7f-Abs(x))*.92f)*Clamp01((1.62f-Abs(y))*.98f);
     float noise=PerlinNoise(2+x*.88f+k*.31f,3+y*1.07f+k*.57f);
     ray+=.35f*layers[k+1]*cloud*(.42f+1.16f*noise);
    }
    float attenuation=Exp(-ray);
    float fx=u/ca+1.8f*sa/ca;
    float frameX=Abs(fx);
    Color back=(Color)Tint(0xf2ce87);
    if(y<.25f*Cos(fx*2)-.32f)back=Tint(0xeb8c49);
    if(frameX>3.48f||Abs(y)>1.52f)back=Tint(0x3b5263);
    if(Abs(frameX-2.0f)<.105f||Abs(y-.94f)<.084f||Abs(frameX-3.59f)<.11f)back=Tint(0x483538);
    if(y<-.88f&&frameX>1)back=Tint(0x395454);
    // Alternating slats behind the mist keep contrast visible as the view changes.
    if(Abs(fx)<3.43f&&y<.7f&&y>-.78f){
     if(Cos(fx*PI*4)<-.4f)back=Tint(0x18172d);
     else if(Abs(y)<.46f)back=Tint(0xffe495);
    }
    Color color=back*attenuation+new Color(.69f,.67f,.62f)*(s.light*(1-attenuation));
    color.a=1;GL.Color(color);
    V a=P(i-w/2,-98+j,-10),b=a+X,d=a+Y,c=b+Y;
    GL.Vertex(a);GL.Vertex(b);GL.Vertex(c);GL.Vertex(a);GL.Vertex(c);GL.Vertex(d);
   }
  }
  GL.End();
 }
 static void Draw(Shot s){
  observedWidth=visibleWindow=-1;rightCells=-1;
  if(s.view==0)Camp(s);
  else if(s.view==1)Views(s);
  else if(s.view==2)Partition(s);
  else Mist(s);
  trace.InsertRange(3,new[]{Num(s.yaw),Num(s.gap),Num(s.depth),Num(s.light),Num(s.t),
    Num(observedWidth),Num(visibleWindow),rightCells.ToString()});
 }
 public static void Run(){
  string key=Environment.GetEnvironmentVariable("CATALOG027_KEY"),mode=Environment.GetEnvironmentVariable("CATALOG027_STAGE");
  if(!(mode=="pilot"||mode=="full")||!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Unknown job");
  string path="D:/YamyamProduction/shorts-dev-catalog/v1/work/plume027-"+key;
  if(Directory.Exists(path))throw new IOException("Existing capture");
  string[] inputs=File.ReadAllLines(path+".txt");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  fire=new Prop(inputs[0]);
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(path);
  File.WriteAllLines(path+"/geometry.txt",new[]{fire.info});
  var room=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  room.Create();
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int n=0;
  using(var log=new StreamWriter(path+"/trace.csv")){
   log.WriteLine("frame,id,view,yaw,gap,depth,light,t,width,window,rightCells,markX,markY,otherX,otherY");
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
