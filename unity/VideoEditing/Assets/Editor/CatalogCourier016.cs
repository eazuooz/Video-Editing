using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using O=UnityEngine.Object;
using UnityEngine.Rendering;
// Hat fittings. Original courier geometry with animated head, curls, ears and parcel room.
public class CatalogCourier016 {
 const string area="D:/YamyamProduction/shorts-dev-catalog/v1/work/";
 const string meshRoot="Assets/ThirdParty/YamyamAssetLibrary/002-analog-memory-80s-90s-crt-vhs-rooms-godot-unity-blend/EmaceArt/it`s 80`s/Models/EAThe80_Prop_Cap_01a.fbx";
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
 static V P(float x,float y,float z)=>new V(x,y,z);
 // Use the project's highest detail FBX. Determine the brim direction using the tall part of the cap.
 static V[] hat;static int[] triangles;
 static int capFront;static string meshName;
 static void ImportCap(){
  var actor=AssetDatabase.LoadAssetAtPath<GameObject>(meshRoot);
  Mesh m=null;
  foreach(var mf in actor.GetComponentsInChildren<MeshFilter>(true)){
   var candidate=mf.sharedMesh;
   if((mf.name+" "+candidate.name).Contains("LOD0")){
    if(m!=null)throw new Exception("LOD0 identity");
    m=candidate;
   }
  }
  if(m==null)throw new Exception("Missing cap LOD0");
  meshName=m.name;hat=m.vertices;triangles=m.triangles;
  V lo=m.bounds.min,hi=m.bounds.max,extent=m.bounds.size;
  if(hat.Length<151||triangles.Length<300||Abs(extent.z/extent.x-1.432f)>.035f||Abs(extent.y/extent.x-.506f)>.024f)throw new Exception("Unexpected hat axes");
  // Compare the upper mass to the brim. The longer overhang has to face the viewer (negative z).
  float center=(hi.z+lo.z)*.5f,upperMin=hi.z,upperMax=lo.z;
  foreach(V v in hat)if(v.y>lo.y+extent.y*.77f){upperMin=Min(upperMin,v.z);upperMax=Max(upperMax,v.z);}
  float crown=(upperMin+upperMax)*.5f;
  if(Abs(center-crown)<.1f*extent.z)throw new Exception("Ambiguous brim");
  capFront=center>crown?-1:1;
  for(int i=0;i<hat.Length;i++){
   V v=hat[i];
   hat[i]=new V((v.x-m.bounds.center.x)/extent.x*1.88f,1.06f+(v.y-hi.y)/extent.y*1.13711f,capFront*(v.z-crown)/extent.x*1.88f);
   V mapped=hat[i];
   float overhang=Max(0,-mapped.z-.795f);
   hat[i]=mapped+P(0,overhang*.125f,overhang*.505f);
  }
 }
 static readonly V light=new V(-.35f,.83f,-.43f).normalized;
 static void Tri(V a,V b,V c,int color,float brightness){
  GL.Color(C(color,brightness));GL.Vertex(a);GL.Vertex(b);GL.Vertex(c);
 }
 static void Cap(V m){
  for(int i=0;i<triangles.Length;i+=3){
   V a=hat[triangles[i]],b=hat[triangles[i+1]],c=hat[triangles[i+2]];
   V n=V.Cross(b-a,c-a).normalized;
   if(V.Dot(n,(a+b+c)/3-U*.49f)<0)n=-n;
   int color=(a.z+b.z+c.z)/3<-.82f?0x12898c:0x30cabd;
   Tri(m+a,m+b,m+c,color,.78f+.33f*V.Dot(n,light));
  }
  Ball(m+U*1.071f,.105f,.056f,.105f,gold);
  // The mail insignia follows the same local head rotation as the hat.
  V badge=m+P(0,.63f,-.848f);
  Ball(badge,.202f,.177f,.046f,ink);
  Box(badge+P(0,-.069f,-.05f),.26f,.15f,.027f,gold);
  for(int s=-1;s<=1;s+=2)Rod(badge+P(.115f*s,.073f,-.071f),badge+P(0,-.014f,-.071f),.019f,wood);
 }
 static V[,] unit;
 static void Setup(){
  unit=new V[9,15];
  for(int j=0;j<=8;j++)for(int k=0;k<=14;k++){
   float p=(j/8f-.5f)*PI;
   unit[j,k]=U*Sin(p)+Circ(k*PI/7)*Cos(p);
  }
 }
 static void Ball(V m,float w,float h,float dep,int col){
  V scale=P(w,h,dep);
  for(int j=0;j<8;j++){
   V a=unit[j,0],b=unit[j+1,0];
   for(int k=1;k<=14;k++){
    V c=unit[j+1,k],d=unit[j,k];
    float l=V.Dot((a+b+c+d).normalized,light);
    Q(m+V.Scale(a,scale),m+V.Scale(b,scale),m+V.Scale(c,scale),m+V.Scale(d,scale),col,l>.35f?1.04f:l>-.15f?.92f:.72f);
    b=c;a=d;
   }
  }
 }
 static int hair=0x73374a,curl=0xd76140,tip=0xff9964,skin=0xffca97;
 static void Hair(bool curly,float crown,bool sides,bool fringe,bool breach){
  // The brim is y=.34. The top and side hair have independent anchors.
  if(sides){
   for(int j=0;j<11;j++){
    float u=PI*(j-5)*.129f;
    V m=P(.67f*Sin(u),.052f+.06f*Sin(j*4),.632f*Cos(u));
    if(curly){
     Ball(m,.206f,.289f,.199f,j%2==0 ? curl:0xb04b40);
     Ball(m+P(.03f,-.23f,.03f),.185f,.204f,.182f,hair);
    }else Ball(m-U*.14f,.135f,.485f,.139f,j%2==0 ? 0x70487b:0x492b56);
   }
   for(int s=-1;s<=1;s+=2){
    V m=P(.604f*s,.086f,-.364f);
    if(curly){
     Ball(m,.185f,.245f,.15f,curl);Ball(m-U*.208f,.113f,.153f,.145f,0xae4244);
     Ball(m+P(0,.048f,-.127f),.058f,.04f,.04f,tip);
    }else Ball(m-U*.165f,.099f,.431f,.115f,0x593163);
   }
  }
  if(fringe){
   for(int k=-3;k<=3;k++){
    float x=k*.174f;
    Ball(P(x,.241f-.031f*Cos(k*3),-.647f+.16f*Abs(k/3f)),.139f,.173f,.112f,k%2==0 ? 0x863552:hair);
   }
   return;
  }
  if(crown==0)return;
  V q=P(0,.34f,0);float width=.52f+.48f*crown;
  void Strand(float x,float y,float z,float w,float ht,float depth,int c){
   Ball(q+P(x*width,(y-.34f)*crown,z*width),w*width,ht*crown,depth*width,c);
  }
  if(curly){
   Strand(0,.544f,0,.718f,.409f,.70f,hair);
   for(int k=0;k<12;k++){
    V m=Circ(k*PI/6);
    Strand(.556f*m.x,.542f+.025f*Sin(5*k),.52f*m.z,.247f,.24f,.235f,k%2==0?curl:0xb04b40);
   }
   for(int k=-1;k<=1;k++)Strand(.293f*k,breach ? .768f:.95f-.09f*Abs(k),.027f,.308f,breach ? .219f:.30f,.362f,curl);
   if(breach){
    Strand(.021f,.707f,.89f,.302f,.258f,.31f,0xf07145);
    Strand(-.066f,.805f,1.036f,.172f,.145f,.173f,tip);
   }
  }else{
   Strand(0,.528f,0,.79f,.6f,.76f,0x482950);
   for(int j=-4;j<=4;j++)Strand(j*.142f,.535f,.24f*Abs(j/4f)-.622f,.151f,.315f,.12f,j%2==0 ? 0x70487b:0x583368);
  }
 }
 static void Head(bool ears,bool isCurly,bool cap,float lift,float crown,bool sides,bool fringe,float sec,bool breach){
  Ball(P(0,-.03f,0),.698f,.760f,.646f,skin);
  float blink=1-.935f*Exp(-Pow((Repeat(sec+1.2f,3.77f)-.15f)*18,2));
  for(int s=-1;s<=1;s+=2){
   V e=P(.682f*s,-.132f,-.073f);
   Ball(e,.161f,.224f,.108f,skin);
   Ball(e-F*.093f,.079f,.121f,.034f,0xe28c69);
   if(ears){
    // Tall ears emerge from the sides and curve into the crown volume.
    for(int j=0;j<9;j++){
     float q=j/8f;
     V inner=e+P(-s*(.04f*q+.15f*q*q),1.61f*q,.17f*q);
     Ball(inner,.155f-.081f*q,.279f,.153f,skin);
     Ball(inner-F*.135f,.077f-.026f*q,.166f,.051f,0xf69183);
    }
   }
   V eyePos=P(.258f*s,-.102f,-.59f);
   Ball(eyePos,.086f,.118f*blink,.055f,ink);
   Ball(eyePos+P(.025f,.053f*blink,-.046f),.025f,.03f*blink,.02f,white);
   Ball(P(.276f*s,.09f,-.592f),.095f,.028f,.046f,hair);
   Ball(P(.397f*s,-.254f,-.491f),.103f,.044f,.04f,0xf39879);
   Rod(P(0,-.417f,-.572f),P(.119f*s,-.378f,-.582f),.03f,hair);
  }
  Ball(P(0,-.243f,-.61f),.089f,.07f,.086f,0xf19d6e);
  Hair(isCurly,crown,sides,fringe,breach);
  if(cap)Cap(U*lift*(breach ? .90f:.972f));
 }
 static void Torso(float sec){
  Ball(P(0,-1.571f,.01f),.79f,.747f,.52f,0x2a638b);
  Ball(P(0,-.811f,0),.267f,.349f,.251f,0xe4a16d);
  for(int s=-1;s<=1;s+=2){
   V a=P(.646f*s,-1.284f,0);
   Ball(a,.232f,.29f,.323f,blue);
   Rod(a,P((.85f+.075f*Sin(sec*2.45f))*s,-1.871f,-.18f),.38f,blue);
   Rod(P(.12f*s,-1.001f,-.23f),P(.406f*s,-1.196f,-.424f),.108f,cream);
  }
  Ball(P(0,-.941f,-.039f),.502f,.149f,.403f,gold);
  Rod(P(.532f,-1.096f,-.38f),P(-.577f,-1.973f,-.566f),.139f,wood);
  Box(P(-.316f,-1.503f,-.504f),.319f,.208f,.045f,cream);
  for(int s=-1;s<=1;s+=2)Rod(P(-.316f+.141f*s,-1.313f,-.542f),P(-.316f,-1.423f,-.542f),.025f,red);
 }
 static void Actor(V center,float yaw,float sec,float nod,int i,string[] row,int start){
  int bit(int j)=>int.Parse(row[start+j]);
  float val(int j)=>float.Parse(row[start+j],System.Globalization.CultureInfo.InvariantCulture);
  bool testCap=i>=3&&i<=9;
  GL.PushMatrix(); GL.MultMatrix(Matrix4x4.TRS(center,Quaternion.Euler(0,yaw*.52f,0),V.one));
  GL.Begin(GL.TRIANGLES);Torso(sec);GL.End();GL.PopMatrix();
  GL.PushMatrix();GL.MultMatrix(Matrix4x4.TRS(center,Quaternion.Euler(nod,yaw,1.25f*Sin(sec*1.7f)),V.one));
  GL.Begin(GL.TRIANGLES);
  Head(bit(5)==1,bit(4)==1,bit(0)==1,val(1),val(2),bit(3)==1,bit(6)==1,sec,testCap);
  GL.End();GL.PopMatrix();
 }
 static void Display(int i,float t,float sec,string[] row){
  var ci=System.Globalization.CultureInfo.InvariantCulture;
  float pair=float.Parse(row[5],ci);
  float near=5.58f+pair*2.04f+(i==3?1.33f*E(1-t*1.65f):0);
  // A lower view initially hides the rear curl. The second camera looks slightly down onto the crown.
  float height=i>=18 ? .515f:i<8?-.44f:.02f;
  Cam(P(0,height,-near),P(0,i==3 ? .265f*E(1-t*1.65f)-.075f:(i<7 ? .04f:-.075f),0),42);
  Box(P(0,-5,3),11,12,.15f,0x162c43);
  for(int s=-1;s<=1;s+=2){
   Box(P(s*1.86f,-3.9f,2.62f),3.602f,8,.16f,s==-1?0x2d4761:0x2f5267);
   for(int k=0;k<5;k++)Box(P(s*2,-2.5f+k*1.32f,2.51f),3.636f,.028f,.02f,0x3e6175);
   // A locker wall and parcel shelves in a sorting room.
   for(int k=-1;k<=1;k++){
    float y=k*1.32f-.82f;
    Box(P(2.875f*s,y,2.276f),.945f,.872f,.4f,0x684c55);
    Box(P(2.875f*s,y,2.039f),.165f,.88f,.07f,0xb28668);
    Box(P(2.875f*s,y+.284f,1.997f),.43f,.222f,.04f,0xe3d4ac);
    Box(P(2.875f*s,y+.386f,1.947f),.312f,.039f,.02f,0x664449);
   }
  }
  Box(P(0,-4.24f,-.944f),9,2.545f,1.168f,0x19405a);
  Box(P(0,-1.73f,-.944f),9,.122f,1.168f,0xc38a63);
  if(i==7){
   int choices=int.Parse(row[6]);
   Box(P(0,-1.858f,-1.57f),2.77f,1.139f,.038f,0x102138);
   for(int j=0;j<600;j++){
    int x=j/20,y=j%20;
    Box(P((x-14.5f)*.0865f,-.832f-y*.0496f,-1.614f),.073f,.038f,.018f,j<choices?(x%5==0?gold:teal):0x364960);
   }
  }
  float bob=.031f*Sin(sec*2.813f);
  GL.End();
  Actor(P(-pair*1.387f,bob,0),float.Parse(row[7],ci),sec,Sin(sec*2)*2.2f,i,row,8);
  if(pair>.001f)Actor(P(1.387f+(1-pair)*3.67f,bob,0),float.Parse(row[15],ci),sec,Sin(sec*2)*2.2f,i,row,16);
 }
 public static void Run(){
  bool full=Environment.GetEnvironmentVariable("CATALOG016_FILM")=="1";
  string prefix=area+(full?"film016":"pilot016");
  string key=File.ReadAllText(prefix+".id").Trim();
  if(!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Bad job");
  string folder=prefix+"-"+key+"/";
  if(Directory.Exists(folder))throw new Exception("Existing capture");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  Setup();ImportCap();
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var old=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(folder);
  var room=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
  room.Create();
  var read=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  int count=0;
  using(var log=new StreamWriter(folder+"trace.csv")){
   File.WriteAllText(folder+"mesh.txt",meshName+"\n"+hat.Length+"\n"+triangles.Length+"\n"+capFront+"\n");
   log.WriteLine("frame,cue,local,time,fraction,pair,choices,turnL,capL,liftL,crownL,sidesL,curlyL,earsL,fringeL,turnR,capR,liftR,crownR,sidesR,curlyR,earsR,fringeR");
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
