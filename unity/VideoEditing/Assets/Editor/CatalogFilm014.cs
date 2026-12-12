using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using O=UnityEngine.Object;
using UnityEngine.Rendering;
// Lantern chamber, original meshes with the project's 034 trim. All measurements use this simulation.
public class CatalogFilm014 {
 const string area="D:/YamyamProduction/shorts-dev-catalog/v1/work/";
 const string meshRoot="Assets/ThirdParty/YamyamAssetLibrary/034-sci-fi-arena-pack-v1-unity-urp/Mech Arena/Meshesh/";
 const int ink=0x152241,dusk=0x334967,blue=0x3781ca,teal=0x51edd0,sea=0x1d8999,leaf=0x88cf66,pine=0x207762,cream=0xffeaba,white=0xfffaff,gold=0xffc74d,red=0xff604d,pink=0xfc72aa,wood=0xb96348,plum=0x6e4699,ice=0x8addec;
 static V U=V.up,F=V.forward,R=V.right,zero=V.zero,eye;

 static float E(float v)=>SmoothStep(0,1,v);
 static float T(float v)=>.5f-.5f*Cos(v*PI*2);
 static float H(int k)=>Mathf.Repeat(Sin(k*38.732f)*13232.53f,1);
 static Color32 C(int c,float light=1,byte a=255)=>new Color32((byte)Min(255,(c>>16)*light),(byte)Min(255,((c>>8)&255)*light),(byte)Min(255,(c&255)*light),a);
 static void Cam(V pos,V focus,float fov=38){
  eye=pos;GL.LoadProjectionMatrix(Matrix4x4.Perspective(fov,1,.06f,150));
  GL.modelview=Matrix4x4.Scale(new V(1,1,-1))*Matrix4x4.TRS(eye,Quaternion.LookRotation(focus-pos),V.one).inverse;
  GL.Begin(GL.TRIANGLES);
 }
 static void Q(V a,V b,V c,V d,int col,float li=1,byte alpha=255){
  GL.Color(C(col,li,alpha));GL.Vertex(a);GL.Vertex(b);GL.Vertex(c);GL.Vertex(c);GL.Vertex(d);GL.Vertex(a);
 }
 static void Brick(V a,V x,V y,V z,int col,byte alpha=255){
  V b=a+x,c=b+z,d=a+z;
  Q(b,c,c+y,b+y,col,.67f,alpha);Q(d,a,a+y,d+y,col,.86f,alpha);
  Q(a,b,b+y,a+y,col,.92f,alpha);Q(c,d,d+y,c+y,col,.71f,alpha);
  Q(a,d,c,b,col,.54f,alpha);Q(a+y,b+y,c+y,d+y,col,1.08f,alpha);
 }
 static void Box(V a,float w,float ht,float d,int col,byte alpha=255){
  Brick(a-new V(w,0,d)*.5f,R*w,U*ht,F*d,col,alpha);
 }
 static void Rod(V a,V b,float thick,int col){
  V v=b-a;V r=V.Cross(v,Abs(v.normalized.y)>.97f?F:U).normalized*thick;
  V z=V.Cross(r,v).normalized*thick;Brick(a-(r+z)/2,r,v,z,col);
 }
 static V Circ(float a)=>new V(Cos(a),0,Sin(a));
 static void Cone(V at,float r1,float r2,float height,int color,int n=9,byte a=255){
  V prev=R;
  for(int j=1;j<=n;j++){
   V b=Circ(PI*2*j/n);V end=at+U*height;
   Q(at+prev*r1,at+b*r1,end+b*r2,end+prev*r2,color,.83f-.16f*b.x-.12f*b.z,a);
   if(r2>0)Q(end,end+b*r2,end+prev*r2,end,color,1.1f,a);
   prev=b;
  }
 }
 static void Dot(V m,float r,int col){Cone(m-U*r,0,r,r,col,8);Cone(m,r,.6f*r,r*.85f,col,8);}
 struct Imported {
  public V[] xyz; public int[] ix;
  public Imported(string path){
   var root=AssetDatabase.LoadAssetAtPath<GameObject>(meshRoot+path);
   var m=root.GetComponentInChildren<MeshFilter>(true).sharedMesh;
   if(m==null || m.vertexCount<3)throw new InvalidDataException(path);
   xyz=m.vertices;ix=m.triangles;
   V d=m.bounds.size;
   for(int i=0;i<xyz.Length;i++){
    V a=xyz[i]-m.bounds.center;
    xyz[i]=new V(a.x/Max(.0001f,d.x),a.y/Max(.0001f,d.y),a.z/Max(.0001f,d.z));
   }
  }
  public void Draw(V center,V scale,int color){
   for(int i=0;i<ix.Length;i+=3){
    V a=V.Scale(xyz[ix[i]],scale),b=V.Scale(xyz[ix[i+1]],scale),c=V.Scale(xyz[ix[i+2]],scale);
    GL.Color(C(color,.73f+Abs(V.Dot(V.Cross(b-a,c-a).normalized,new V(.38f,.82f,-.4f)))*.4f));
    GL.Vertex(center+a);GL.Vertex(center+b);GL.Vertex(center+c);
   }
  }
 }
 static Imported wall,neon;
 static void Room(float time,float approach) {
  Cam(new V(-1.15f*approach,.55f*approach,-6-1.1f*approach),new V(.22f*approach,.12f*approach,0),50);
  // Offset courses, arched skylight, grooved columns, moss and suspended vines.
  for(int j=0;j<13;j++) for(int i=-6;i<=6;i++){
   int k=42*j+i;
   Box(new V(i*1.06f+j%2*.53f,j*.53f-1.4f,3.2f-H(k)*.15f),1.03f,.5f,.58f,H(k+8)>.45f?0x434079:0x353665);
  }
  V sky=new V(-1.54f,1.29f,2.64f);
  for(int i=0;i<36;i++){
   float a=i*PI/18,b=(i+1)*PI/18;
   V m=R*Cos(a)+U*Sin(a),n=R*Cos(b)+U*Sin(b);
   Q(sky,sky+m*1.19f,sky+n*1.19f,sky,0x3780b8,.82f+.2f*Sin(a));
   Rod(sky+m*1.25f,sky+n*1.25f,.17f,i%2==0?0x756ca4:0x5c588a);
   if(i%6==0)Rod(sky-F*.04f,sky+m*1.16f-F*.04f,.072f,ink);
  }
  Dot(sky-F*.09f,.27f,0x84f2fc);
  for(int k=0;k<3;k++){
   float x=k==0?-3.1f:k==1?.08f:3.11f;
   wall.Draw(new V(x,1.6f,1.95f),new V(.68f,5.4f,.8f),0x55547f);
   for(int i=0;i<4;i++)Box(new V(x,i*1.37f-.14f,1.89f),.85f,.18f,1,0x8376a0);
   neon.Draw(new V(x,1.23f,1.36f),new V(.086f,1.88f,.07f),0x87dbe9);
  }
  for(int j=0;j<23;j++){
   V a=new V(j*.32f-3.5f,3.9f,.9f);
   int len=3+(int)(H(j+31)*8)+(j<5||j>18?7:0);
   for(int i=0;i<len;i++){
    V b=a-U*.16f+R*Sin(i*.7f+j)*.04f;Rod(a,b,.024f,pine);
    V c=b+R*.118f*(i%2==0?1:-1)-U*.057f;
    Q(a,c,c-U*.12f,b,i%4==0?0x52b893:0x308179);a=b;
   }
  }
  Box(new V(0,-.57f,1.78f),13,.30f,7,0x322c54);
  for(int i=-9;i<=9;i++)Box(new V(i*.61f,-.28f,1),.592f,.18f,4.6f,i%3==0?0x615881:0x574e74);
  for(int i=0;i<77;i++){
   float x=(1.78f+H(i)*1.8f)*(i%2==0?1:-1);
   V m=new V(x,-.095f,1.1f-H(i+28)*2.55f);
   V tip=m+R*(H(2*i)-.5f)*.44f+U*(.12f+H(5*i)*.63f);
   Rod(m,tip,.075f,i%5==0?0x3bc9ac:0x247f7f);if(i%7==0)Dot(tip,.058f,0xf7929e);
  }
  for(int i=0;i<4;i++)Box(new V((i%2==0?-1:1)*1.34f,-.1f,i/2*.86f-.43f),.22f,.52f,.2f,0x894055);
  Box(new V(0,.28f,0),3.42f,.15f,1.28f,0x864152);
  Box(new V(0,.43f,0),3.55f,.08f,1.33f,0xf38a56);
  for(int i=0;i<3;i++)Box(new V(-.75f,.51f+i*.105f,-.12f),.64f-i*.077f,.095f,.45f,i==1?0xfcbb62:0x39c0ae);
  V basePt=R*.87435f+U*.51f;
  Cone(basePt,.36f,.31f,.15f,0xa65b37,12);Cone(basePt+U*.14f,.25f,.24f,.58f,0xffcb36,12);
  for(int i=0;i<6;i++)Rod(basePt+Circ(i*PI/3)*.263f,basePt+Circ(i*PI/3)*.263f+U*.75f,.036f,0x713642);
  Cone(basePt+U*.70f,.37f,.125f,.19f,0xc56550,12);Dot(basePt+U*.94f,.084f,0xffcb72);
  Dot(basePt+U*.41f-F*.255f,.129f,0xfffcad);
  for(int i=0;i<20;i++){
   float a=2*PI*H(i)+time*.75f;V m=new V(Sin(a)*2.3f,.3f+H(i+67)*2+.10f*Sin(a*5),.5f+Cos(a));
   Dot(m,.012f+.009f*Sin(3*a),i%2==0?ice:cream);
  }
  GL.End();
 }
 static RenderTexture NewRT(int size,int depth){
  var rt=new RenderTexture(size,size,depth,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  rt.filterMode=FilterMode.Point;rt.wrapMode=TextureWrapMode.Clamp;rt.Create();return rt;
 }
 static void VerifyGrid(Material fx,string folder){
  var grid=new Texture2D(16,12,TextureFormat.RGBA32,false,true);
  grid.filterMode=FilterMode.Point;grid.wrapMode=TextureWrapMode.Clamp;
  for(int j=0;j<12;j++)for(int i=0;i<16;i++)grid.SetPixel(i,11-j,new Color32((byte)(i*9),(byte)(j*12),63,255));
  grid.Apply();
  var result=new RenderTexture(16,12,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);result.Create();
  var read=new Texture2D(16,12,TextureFormat.RGBA32,false,true);
  fx.SetFloat("_TestGrid",1);fx.SetFloat("_Amount",1);
  using(var trace=new StreamWriter(folder+"grid.csv")){
   trace.WriteLine("phase,stage,x,y,r,g,b");
   for(int k=0;k<3;k++)for(int s=0;s<=5;s++){
    fx.SetFloat("_Stage",s);fx.SetFloat("_Phase",1.5f*k);GL.sRGBWrite=false;
    Graphics.Blit(grid,result,fx,0);RenderTexture.active=result;
    read.ReadPixels(new Rect(0,0,16,12),0,0,false);
    var pix=read.GetPixels32();
    for(int j=0;j<12;j++)for(int i=0;i<16;i++){
     Color32 p=pix[(11-j)*16+i];trace.WriteLine($"{k},{s},{i},{j},{p.r},{p.g},{p.b}");
    }
   }
  }
  fx.SetFloat("_TestGrid",0);RenderTexture.active=null;result.Release();
  O.DestroyImmediate(grid);O.DestroyImmediate(result);O.DestroyImmediate(read);
 }
 public static void Run(){
  string key=File.ReadAllText(area+"film014.id").Trim();
  if(!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Bad job");
  string folder=area+"film014-"+key+"/";
  if(Directory.Exists(folder))throw new Exception("Existing capture");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  wall=new Imported("WALLS/Wall_1_A.fbx");neon=new Imported("NEONS/Neon_1.fbx");
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var fx=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/CatalogPixel014.shader"));
  if(!fx.shader.isSupported||ShaderUtil.ShaderHasError(fx.shader))throw new Exception("Missing pixel shader");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(folder);VerifyGrid(fx,folder);
  var room=NewRT(1080,24);var screen=NewRT(1080,0);
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int count=0;
  using(var log=new StreamWriter(folder+"trace.csv")){
   log.WriteLine("frame,cue,local,time,stage,amount,approach");
   var culture=System.Globalization.CultureInfo.InvariantCulture;
   foreach(string line in File.ReadLines(area+"film014-"+key+".csv")){
    string[] row=line.Split(',');
    int frame=int.Parse(row[0]),stage=int.Parse(row[4]);
    float sec=float.Parse(row[3],culture),strength=float.Parse(row[5],culture),approach=float.Parse(row[6],culture);
    RenderTexture.active=room;GL.sRGBWrite=false;GL.Clear(true,true,C(0x161534));
    GL.PushMatrix();
    if(!mat.SetPass(0))throw new Exception("Material not supported");
    Room(sec,approach);
    GL.PopMatrix();
    {
     fx.SetFloat("_Stage",stage);fx.SetFloat("_Phase",sec*2.82f);fx.SetFloat("_Amount",strength);
     Graphics.Blit(room,screen,fx,0);
     RenderTexture.active=screen;
     read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
     File.WriteAllBytes(folder+$"{frame:D6}.jpg",read.EncodeToJPG(96));
     log.WriteLine(line);count++;
    }
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;room.Release();screen.Release();
  foreach(O o in new O[]{fx,mat,read,room,screen})O.DestroyImmediate(o);
  File.WriteAllText(folder+"done.txt",Application.unityVersion+" "+count+" frames");
 }
}
