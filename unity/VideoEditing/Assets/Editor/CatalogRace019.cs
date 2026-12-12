using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using O=UnityEngine.Object;
using UnityEngine.Rendering;
// Timing lab. Front bumper at x, both vehicles on a measured course.
public class CatalogRace019 {
 const string area="D:/YamyamProduction/shorts-dev-catalog/v1/work/";
 const int ink=0x152241,dusk=0x334967,blue=0x3781ca,teal=0x51edd0,sea=0x1d8999,leaf=0x88cf66,pine=0x207762,cream=0xffeaba,white=0xfffaff,gold=0xffc74d,red=0xff604d,pink=0xfc72aa,wood=0xb96348,plum=0x6e4699,ice=0x8addec;
 static V U=V.up,F=V.forward,R=V.right,zero=V.zero;

 static float H(int k)=>Mathf.Repeat(Sin(k*38.732f)*13232.53f,1);
 static Color32 C(int c,float light=1,byte a=255)=>new Color32((byte)Min(255,(c>>16)*light),(byte)Min(255,((c>>8)&255)*light),(byte)Min(255,(c&255)*light),a);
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
 static V P(float x,float y,float z)=>new V(x,y,z);
 static readonly System.Globalization.CultureInfo ci=System.Globalization.CultureInfo.InvariantCulture;
 class Part {
  public V[] v;public V[] moved; public V center; public bool wheel;public int[] tri;public int[] pigment;
 }
 class Car {
  public System.Collections.Generic.List<Part> parts=new System.Collections.Generic.List<Part>();
  public float length,diameter,height,width;
  public int wheelCount=0,vertices=0,faces=0;
  public Car(string model,float size){
   string path="Assets/ThirdParty/YamyamAssetLibrary/009-cars-2-low-poly-cute-unity-godot-project/Low Poly Cars Stylized/3d Models/Car 1/Car_1_MC_"+model+".fbx";
   var obj=AssetDatabase.LoadAssetAtPath<GameObject>(path);
   if(!obj)throw new Exception("Car model unavailable "+model);
   var meshes=obj.GetComponentsInChildren<MeshFilter>(true);
   V ahead=zero,left=zero;
   foreach(var mf in meshes){
    V c=mf.transform.TransformPoint(mf.sharedMesh.bounds.center);
    string n=mf.name;
    if(!n.Contains("Wheel"))continue;
    ahead+=(n.StartsWith("F")?1:-1)*c;
    left+=(n.Substring(1,1)=="L"?1:-1)*c;
    wheelCount++;
   }
   if(wheelCount!=4)throw new Exception("Wheel hierarchy "+model+" "+wheelCount+" "+String.Join(",",Array.ConvertAll(meshes,m=>m.name)));
   V fwd=V.ProjectOnPlane(ahead,U).normalized;
   V side=V.Cross(fwd,U);
   if(fwd.sqrMagnitude<.98f||Abs(V.Dot(side,left.normalized))<.94f)throw new Exception("Car has unexpected axes");
   Bounds ext=new Bounds();bool first=true;
   foreach(var mf in meshes){
    var m=mf.sharedMesh;
    var section=new Part();parts.Add(section);
    section.wheel=mf.name.Contains("Wheel");
    V[] v=m.vertices;
    section.v=v;section.moved=new V[v.Length];
    Bounds bounds=new Bounds();
    for(int j=0;j<v.Length;j++){
     V w=mf.transform.TransformPoint(v[j]);
     v[j]=P(V.Dot(w,fwd),w.y,V.Dot(w,side));
     if(first){ext=new Bounds(v[j],zero);first=false;}else ext.Encapsulate(v[j]);
     if(j==0)bounds=new Bounds(v[j],zero);else bounds.Encapsulate(v[j]);
    }
    section.center=bounds.center;
    if(section.wheel)diameter=bounds.size.y;
    vertices+=v.Length;
    var materials=mf.GetComponent<MeshRenderer>().sharedMaterials;
    var tri=new System.Collections.Generic.List<int>();var cols=new System.Collections.Generic.List<int>();
    for(int j=0;j<m.subMeshCount;j++){
     string name=materials[j]?materials[j].name:"";
     int[] t=m.GetTriangles(j);
     int col=section.wheel?0x202339:name.Contains("Windows")?0x325576:name.Contains("Car")?(model=="A"?0xe84634:0x16bbae):0xb1c5ca;
     tri.AddRange(t);for(int k=0;k<t.Length/3;k++)cols.Add(col);
    }
    section.tri=tri.ToArray();section.pigment=cols.ToArray();faces+=cols.Count;
   }
   float scale=size/ext.size.x;
   length=size;width=ext.size.z*scale;height=ext.size.y*scale;diameter*=scale;
   if(width>size*.92f||diameter<size*.07f||height<size*.15f)throw new Exception("Bad car dimensions "+width+" "+height+" "+diameter);
   V refpt=P(ext.max.x,ext.min.y,ext.center.z);
   foreach(Part a in parts){
    for(int j=0;j<a.v.Length;j++)a.v[j]=(a.v[j]-refpt)*scale;
    a.center=(a.center-refpt)*scale;
   }
  }
  public string Stats()=>String.Join(",",new object[]{vertices,faces,wheelCount,length,width,height,diameter});
  // The supplied position is the foremost point of the car, projected down onto the road.
  public void Draw(V nose,float heading,float odometer,float s=1){
   var turn=Quaternion.AngleAxis(-heading*Rad2Deg,U);
   var spin=Quaternion.AngleAxis(-odometer*2/diameter/s*Rad2Deg,F);
   V axis=turn*R,lat=turn*F;
   V start=nose+U*.009f-axis*(length*.965f*s)-lat*width*.48f*s;
   Q(start,start+axis*length*.94f*s,start+axis*length*.94f*s+lat*width*.92f*s,start+lat*width*.92f*s,0x4a3435,.68f);
   foreach(Part a in parts){
    for(int j=0;j<a.v.Length;j++){
     V v=a.v[j];
     if(a.wheel)v=a.center+spin*(v-a.center);
     a.moved[j]=nose+turn*(v*s);
    }
    for(int j=0;j<a.tri.Length;j+=3){
     V p=a.moved[a.tri[j]],q=a.moved[a.tri[j+1]],r=a.moved[a.tri[j+2]];
     V n=V.Cross(q-p,r-p).normalized;
     float lit=.7f+.45f*V.Dot(n,P(-.36f,.81f,-.46f));
     GL.Color(C(a.pigment[j/3],lit));GL.Vertex(p);GL.Vertex(q);GL.Vertex(r);
    }
    if(a.wheel) {
     V c=nose+turn*(a.center*s);
     float dir=Sign(a.center.z);
     V hub=c+lat*dir*.145f*diameter*s;
     V arrow=turn*(spin*U)*diameter*.206f*s;
     Rod(hub-arrow,hub+arrow,s*.043f,cream);
    }
   }
  }
 }
 static Car A,B;
 static void Road(float z,float w,float h,float start=-16){
  Box(P(start+w/2,-.22f,z),w,.22f,h,0xb56641);
  for(int s=-1;s<=1;s+=2){
   Box(P(start+w/2,.008f,z+(h/2-.1f)*s),w,.024f,.078f,cream);
   for(int i=0;i<w;i++)
    Box(P(start+i+.5f,0,z+(h/2+.09f)*s),.98f,.094f,.215f,(i%2==0)?cream:0xd84b39);
  }
 }
 static void Flag(float x,float z,float h,float sec){
  Rod(P(x,0,z),P(x,h,z),.055f,ink);
  // The cloth moves independently. The finish plane and camera stay fixed.
  V edge(int u,int v) => P(x+.074f*u,h-v*.16f+.005f*u*Sin(sec*4.7f-.68f*u),z+u*.012f*Sin(.72f*u-sec*5));
  for(int u=0;u<12;u++)for(int v=0;v<3;v++)
   Q(edge(u,v),edge(u+1,v),edge(u+1,v+1),edge(u,v+1),(u/2+v)%2==0?white:ink);
 }
 static void Finish(float x,float z,float span){
  Box(P(x,.009f,z),.09f,.006f,span,0xffed89);
  for(int j=0;j<12;j++)Box(P(x+.149f,.012f,z+span*(j-5.5f)/12),.166f,.006f,span/12,j%2==0?ink:white);
 }
 static void Span(float x,float z,float till,int col){
  if(Abs(till-x)>.001f)Box(P((x+till)/2,.048f,z),Abs(till-x),.065f,.107f,col);
  Cone(P(till,.049f,z),.15f,.15f,.114f,col,14);
 }
 static void View(V center,float width,float elev){
  V at=center+P(0,Sin(elev),-Cos(elev))*23;
  GL.LoadProjectionMatrix(Matrix4x4.Ortho(-width/2,width/2,-width/2,width/2,.1f,80));
  GL.modelview=Matrix4x4.Scale(new V(1,1,-1))*Matrix4x4.TRS(at,Quaternion.LookRotation(center-at),V.one).inverse;
  GL.Begin(GL.TRIANGLES);
 }
 static void Ground(float t){
  Box(P(0,-.64f,0),45,.365f,46,0x254b53);
  for(int j=0;j<28;j++){
   float x=(j%14-6.5f)*1.17f,z=(j<14?1:-1)*(6.7f+H(j)*1.25f);
   float r=.25f+.54f*H(j+12);
   Box(P(x,-.36f,z),.22f,.59f,.22f,0x594232);
   Cone(P(x,.09f,z),r,.075f,r*2.54f,j%2==0?0x388470:0x48a881);
  }
 }
 static void Corner(int lane,float p,bool wait,bool pending,float sec){
  V shift=F*lane*2.71f;
  const float length=8.65f;
  V path(float u)=>P(.91f+(u-.5f)*length,0,-1.04f*Cos(PI*u))+shift;
  for(int j=-16;j<40;j++){
   V a=path(j/32f),b=path((j+1)/32f);
   V f=F*1.52f;
   Q(a-f,b-f,b+f,a+f,0xb56641);
   for(int s=-1;s<=1;s+=2)Q(a+s*f,b+s*f,b+s*f*.91f,a+s*f*.91f,(j/2)%2==0?cream:red);
   if(j%3==0)Q(a-F*.034f+U*.007f,b-F*.034f+U*.007f,b+F*.034f+U*.007f,a+F*.034f+U*.007f,cream);
  }
  V at=path(p);
  (lane==1?A:B).Draw(at,Atan2(PI*1.04f*Sin(p*PI),length),p*length,.68f);
  if(wait){
   V beacon=shift+P(-.25f,0,1.42f);
   Cone(beacon,.333f,.333f,.11f,ink);
   Cone(beacon+U*.11f,.26f,.26f,.13f,pending?gold:teal);
   if(pending)Rod(beacon+U*.285f,beacon+U*.285f+Circ(sec*10)*.22f,.052f,ink);
  }
 }
 static void Display(int i,float t,float sec,string[] row){
  int mode=int.Parse(row[5]);float x=float.Parse(row[6],ci),y=float.Parse(row[7],ci),z=float.Parse(row[8],ci);
  View(mode==3?P(-.65f,0,-.18f):zero,mode==3?10.7f:13.55f,mode==3?.97f:1.21f);
  Ground(sec);
  if(mode!=3){Flag(4.76f,4.85f,1.42f,sec);Flag(-5.55f,4.85f,1.42f,sec+.37f);}
  if(mode==3){
   Road(0,32,3.75f);
   Finish(0,0,3.73f);Flag(0,2.08f,1.44f,sec);
   Box(P(1,.02f,-2.66f),4.5f,.018f,.84f,0x11243b);
   for(int a=-1;a<=3;a++)Box(P(a,.043f,-2.66f),.046f,.042f,.82f,a==0?gold:white);
   Span(-1,-2.66f,x,teal);
   Box(P(x,.089f,-1.91f),.048f,.055f,1.44f,gold);
   A.Draw(P(x,0,0),0,x+1);
   Box(P(x,.018f,0),.055f,.038f,2.65f,gold);
  }else if(mode==2){
   Road(1.37f,32,3.42f);
   for(int j=0;j<7;j++){
    float a=j*1.32f-3.3f;
    Box(P(a,.022f,-1.75f),.035f,.035f,3.89f,0x578692);
    Box(P(a,.02f,1.37f),.036f,.032f,3.21f,cream);
   }
   float X(float val)=>val*1.32f-3.3f;
   A.Draw(P(X(x),0,1.37f),0,x*1.32f,.775f);
   Span(X(0),-.89f,X(x),gold);Span(X(0),-2.1f,X(y),teal);
   if(z>=0)Span(X(0),-3.31f,X(z),red);
   Box(P(X(x),.088f,.38f),.055f,.044f,2.62f,gold);
  }else if(mode==4){
   for(int l=-1;l<=1;l+=2){
    float u=l>0?x:y;float at=-3.84f+.142f*u;
    Road(l*2.35f,32,3.72f);
    Finish(4.68f,l*2.35f,3.68f);
    for(int j=0;j<=60;j+=10)Box(P(-3.84f+.142f*j,.021f,l*2.35f),.065f,.021f,3.43f,cream);
    (l>0?A:B).Draw(P(at,0,l*2.35f),0,.142f*u,.63f);
    Span(-3.84f,l*2.35f-1.33f,at,l>0?gold:teal);
   }
  }else{
   Corner(1,x,mode==5,z>0,sec);Corner(-1,y,mode==5,z>0,sec);
  }
  GL.End();
 }
 public static void Run(){
  bool full=Environment.GetEnvironmentVariable("CATALOG019_FILM")=="1";
  string prefix=area+(full?"film019":"pilot019");
  string key=File.ReadAllText(prefix+".id").Trim();
  if(!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Bad job");
  string folder=prefix+"-"+key+"/";
  if(Directory.Exists(folder))throw new Exception("Existing capture");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  A=new Car("A",3.6f);B=new Car("B",3.6f);
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(folder);
  var room=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  room.Create();
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int count=0;
  using(var log=new StreamWriter(folder+"trace.csv")){
   File.WriteAllText(folder+"mesh.txt",A.Stats()+"\n"+B.Stats()+"\n");
   log.WriteLine("frame,cue,local,time,fraction,mode,first,second,extra");
   var ci=System.Globalization.CultureInfo.InvariantCulture;
   foreach(string line in File.ReadLines(prefix+"-"+key+".csv")){
    string[] row=line.Split(',');
    int frame=int.Parse(row[0]),i=int.Parse(row[1]);
    float sec=float.Parse(row[3],ci),t=float.Parse(row[4],ci);
    RenderTexture.active=room;GL.sRGBWrite=false;GL.Clear(true,true,C(0x161534));
    GL.PushMatrix();
    if(!mat.SetPass(0))throw new Exception("Material not supported");
    Display(i,t,sec,row);
    GL.PopMatrix();
    read.ReadPixels(new Rect(0,0,1080,1080),0,0,false);

    if(full)File.WriteAllBytes(folder+$"{frame:D6}.jpg",read.EncodeToJPG(96));
    else File.WriteAllBytes(folder+$"{frame:D4}.png",read.EncodeToPNG());
    log.WriteLine(line);
    count++;
   }
  }
  RenderTexture.active=old;GL.sRGBWrite=saved;room.Release();
  foreach(O o in new O[]{mat,read,room})O.DestroyImmediate(o);
  File.WriteAllText(folder+"done.txt",Application.unityVersion+" "+count+" frames");
 }
}
