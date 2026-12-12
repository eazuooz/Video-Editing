using System;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using O=UnityEngine.Object;
using UnityEngine.Rendering;
// Instructional cockpit, original meshes with the project's 034 trim. All measurements use this simulation.
public class CatalogFilm013 {
 const string area="D:/YamyamProduction/shorts-dev-catalog/v1/work/";
 const string meshRoot="Assets/ThirdParty/YamyamAssetLibrary/034-sci-fi-arena-pack-v1-unity-urp/Mech Arena/Meshesh/";
 const int ink=0x152241,dusk=0x334967,blue=0x3781ca,teal=0x51edd0,sea=0x1d8999,leaf=0x88cf66,pine=0x207762,cream=0xffeaba,white=0xfffaff,gold=0xffc74d,red=0xff604d,pink=0xfc72aa,wood=0xb96348,plum=0x6e4699,ice=0x8addec;
 static V U=V.up,F=V.forward,R=V.right,zero=V.zero,eye;
 static float t,u,p,h,stageDuration; static int ep,s,l;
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
 static V X,Y;static Quaternion turn;
 static void Panel(V a,float w,float height,int c,byte alpha=255){
  V r=X*w*.5f,v=Y*height*.5f;Q(a-r-v,a+r-v,a+r+v,a-r+v,c,1,alpha);
 }
 static void Stroke(V a,V b,float width,int c){
  V side=V.Cross(b-a,V.Cross(X,Y)).normalized*width*.5f;
  Q(a-side,b-side,b+side,a+side,c);
 }
 static int[] masks={119,36,93,109,46,107,123,37,127,111};
 static void Number(V a,int digit,int c,float size){
  V r=X*size*.25f,v=Y*size*.48f;
  for(int j=0;j<7;j++){
   if((masks[digit]&(1<<j))==0)continue;
   V start,end;
   if(j%3==0){V pt=a+v*(1-j/3);start=pt-r;end=pt+r;}
   else {start=a+(j%3==1?-r:r)+(j<3?v:zero);end=start-v;}
   Stroke(start,end,size*.116f,c);
  }
 }
 static void Meter(V a,float scale,int value,int kind,bool alarm,bool details){
  V z=V.Cross(X,Y)*scale;
  int lit=alarm?0xff694b:(kind==0?teal:ice);
  Panel(a,1.18f*scale,.56f*scale,alarm?lit:0x326282);
  a-=z*.003f;Panel(a,1.15f*scale,.53f*scale,0x102139);
  a-=z*.003f;V left=a+(-.34f*X+.05f*Y)*scale;
  if(kind==0){
   Number(left-X*.05f*scale,0,lit,.232f*scale);
   Number(left+X*.1f*scale-Y*.065f*scale,2,lit,.126f*scale);

  }else if(kind==1){
   Panel(left,.25f*scale,.14f*scale,lit);Panel(left+X*.15f*scale,.05f*scale,.08f*scale,lit);
  }else if(kind==3){
   Stroke(left-X*.12f*scale,left+X*.12f*scale,.036f*scale,lit);
   Stroke(left+Y*.12f*scale,left-Y*.12f*scale,.036f*scale,lit);
   Number(left,0,lit,.17f*scale);
  }else if(kind==4){
   Stroke(left+Y*.12f*scale,left-Y*.12f*scale,.036f*scale,lit);
   Stroke(left-Y*.12f*scale,left+X*.09f*scale,.036f*scale,lit);
   Stroke(left-Y*.12f*scale,left-X*.09f*scale,.036f*scale,lit);
  }else{
   Stroke(left+Y*.11f*scale,left-Y*.11f*scale,.048f*scale,lit);
   Panel(left-Y*.1f*scale,.13f*scale,.08f*scale,lit);
  }
  if(!details)return;
  Number(a+Y*.048f*scale,value/10,white,.26f*scale);
  Number(a+(.21f*X+.048f*Y)*scale,value%10,white,.26f*scale);
  for(int i=0;i<10;i++)Panel(a+(X*(i*.1f-.45f)-Y*.17f)*scale,.077f*scale,.052f*scale,i*10<value?lit:0x324a5e);
  if(alarm){
   V tip=a+(.44f*X+.165f*Y)*scale;
   Stroke(tip,tip-Y*.233f*scale,.034f*scale,gold);
   Stroke(tip,tip+(-X-Y)*.075f*scale,.04f*scale,gold);
   Stroke(tip,tip+(X-Y)*.075f*scale,.04f*scale,gold);
  }
 }
 static void Ocean(float dt,bool busy){
  // Light from the surface above a sloping reef.
  // A radial backdrop covers every view ray during the pan.
  for(int j=0;j<20;j++){
   V a=Circ((j-2)*PI/16)*64f,b=Circ((j-1)*PI/16)*64f;
   for(int i=0;i<140;i++){
    V low=U*(i*.8f-56),hi=low+U*.805f;
    int tint=(int)Lerp(31,178,E((low.y+26)/62));
    Q(a+low,b+low,b+hi,a+hi,0x062952+(tint*3/4)*256+tint*3/4);
   }
  }
  Box(new V(2,-5,14),80,.8f,52,0x115264);
  for(int j=0;j<72;j++){
   float x=H(j+8)*55-19,z=Repeat(2+H(j+67)*27-dt*1.15f,27)+1;
   float hgt=1+H(j+7)*6;
   if(Abs(x)<3)hgt*=.38f;
   V pos=new V(x,-4.35f,z);float radius=.4f+H(j+34)*2;
   Cone(pos,radius,radius*.58f,hgt,j%2==0?0x0c445b:0x226079,7);
   Cone(pos+U*hgt,radius*.59f,radius*.25f,.25f,0x38888f,7);
   for(int k=0;k<3;k++){
    V a=pos+U*(hgt+.05f)+R*(k-1)*.17f;
    V b=a+U*.46f+R*.15f*Sin(t+k+j);
    Rod(a,b,.075f,j%4==1?0xf48768:0x35b6a4);
    Rod(b,b+U*.36f+R*.15f*Sin(1.4f*t+k+j),.05f,j%4==1?0xffae75:0x5adbb4);
   }
  }
  for(int j=0;j<16;j++){
   V a=new V(3.4f-dt*1.5f+H(j+33)*5,-.56f+H(j)*1.34f,5+H(j+45)*3);
   V b=a+R*.36f+F*.09f*Sin(t*12+j);
   V side=V.Cross(U,(b-a).normalized);
   for(int k=0;k<10;k++){
    float ang=k*PI*.2f;
    V n=U*Cos(ang)*.095f+side*Sin(ang)*.06f;
    V nxt=U*Cos(ang+PI*.2f)*.095f+side*Sin(ang+PI*.2f)*.06f;
    V m=V.Lerp(a,b,.37f);
    Q(a,m+n,m+nxt,a,0xffbc48,1+.21f*Cos(ang));
    Q(m+n,b,b,m+nxt,0xf7a343,1+.19f*Cos(ang));
   }
   Dot(a+R*.092f+U*.02f+side*.046f,.018f,ink);
   V fin=b+R*.116f+F*.064f*Cos(t*12+j);
   Q(b,fin+U*.088f,fin-R*.05f,fin-U*.088f,0xffc555);
  }
  for(int j=0;j<(busy?142:20);j++){
   V a=new V(H(j+11)*11-3,Repeat(H(j+80)*6+dt*.64f,6)-3,2.6f+H(j+19)*7);
   Dot(a,.011f+H(j)*.028f,0x92ecfe);
  }
 }
 static V Base=new V(0,-.39f,1.31f);
 static void Cockpit(int scene,int step,int air,bool alert){
  X=R;Y=U;
  wall.Draw(new V(0,-.83f,1.49f),new V(2.7f,.58f,.22f),0x2f5976);
  for(int side=-1;side<=1;side+=2){
   V a=new V(side*.54f,-.64f,1.28f);
   Rod(a,new V(side*1.08f,.76f,1.48f),.091f,ink);
   Rod(a+U*.08f,new V(side*.93f,.58f,1.39f),.029f,ice);
   Box(a-U*.11f,.28f,.27f,.35f,0x42657d);
   Rod(a-U*.06f,a+U*.26f-F*.17f,.096f,ink);
   Rod(a+U*.22f-F*.15f,a+U*.285f-F*.18f,.108f,wood);
   neon.Draw(a+U*.092f-F*.21f,new V(.24f,.045f,.028f),teal);
  }
  bool full=scene==1&&step==0;
  Meter(Base,.555f,air,0,alert,scene!=3||step>0);
  if(full){
   Meter(new V(-.54f,.35f,1.45f),.36f,22,2,false,true);
   Meter(new V(.52f,.35f,1.45f),.36f,85,3,false,true);
   Meter(new V(0,.54f,1.46f),.32f,18,4,false,true);
  }
  if(scene==4||full)Meter(new V(-.46f,-.08f,1.2f),.29f,76,1,false,true);
  if(scene==2&&step==2||full){
   V a=new V(.27f,.08f,1.72f);
   for(int j=0;j<4;j++){
    float theta=j*PI*.5f;Stroke(a+.07f*(R*Cos(theta)+U*Sin(theta)),a+.07f*(-R*Sin(theta)+U*Cos(theta)),.017f,gold);
   }
  }
 }
 public static void Run(){
  string key=File.ReadAllText(area+"film013.id").Trim();
  if(!System.Text.RegularExpressions.Regex.IsMatch(key,"^[a-f0-9]{16}$"))throw new Exception("Bad job");
  string folder=area+"film013-"+key+"/";
  if(Directory.Exists(folder))throw new Exception("Existing capture");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  wall=new Imported("WALLS/Wall_1_A.fbx");neon=new Imported("NEONS/Neon_1.fbx");
  var mat=new Material(AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/DevSpatial.shader"));
  if(!mat.shader.isSupported||ShaderUtil.ShaderHasError(mat.shader))throw new Exception("Shader unavailable");
  var rt=new RenderTexture(1080,1080,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);rt.antiAliasing=4;rt.Create();
  var tex=new Texture2D(1080,1080,TextureFormat.RGB24,false,true);
  var prior=RenderTexture.active;bool saved=GL.sRGBWrite;
  Directory.CreateDirectory(folder);int count=0;
  using(var log=new StreamWriter(folder+"trace.csv")){
   log.WriteLine("frame,cue,local,scene,variant,air,yaw,alarm,bubbles,refill,time,x,y");
   var culture=System.Globalization.CultureInfo.InvariantCulture;
   foreach(string line in File.ReadLines(area+"film013-"+key+".csv")){
    string[] cell=line.Split(',');
    int frame=int.Parse(cell[0]), cue=int.Parse(cell[1]), local=int.Parse(cell[2]);
    int sc=int.Parse(cell[3]), variant=int.Parse(cell[4]), air=int.Parse(cell[5]);
    float yaw=float.Parse(cell[6],culture); bool fixedAlert=cell[7]=="1";
    bool bubbles=cell[8]=="1", refill=cell[9]=="1";
    t=float.Parse(cell[10],culture);
    turn=Quaternion.Euler(0,yaw,0);
    RenderTexture.active=rt;GL.sRGBWrite=false;GL.Clear(true,true,C(0x187594));
    GL.PushMatrix();mat.SetFloat("_Bend",0);
    if(!mat.SetPass(0))throw new Exception("Missing shader pass");
    Cam(zero,turn*F,64);
    Ocean(t,bubbles);
    Cockpit(sc,variant,air,air<20&&(sc==3||sc==5||sc==4));
    if(cue==9){
     // The button on the left lights during refill. The gauge stays in place.
     V anchor=new V(-.54f,-.355f,1.10f);
     float compression=refill?E((local-14)/7f):0;
     int lamp=refill?teal:gold;
     Rod(anchor-F*.032f,anchor-F*(.090f-.026f*compression),.061f,lamp);
     V dot=anchor-F*(.092f-.026f*compression);
     Stroke(dot-R*.038f,dot+R*.038f,.012f,ink);
     Stroke(dot-U*.038f,dot+U*.038f,.012f,ink);
    }
    if(fixedAlert){
     X=turn*R;Y=U;
     Meter(turn*new V(0,.265f,.55f),.164f,air,0,true,true);
    }
    GL.End();GL.PopMatrix();
    tex.ReadPixels(new Rect(0,0,1080,1080),0,0,false);
    string name=$"{frame:D6}.jpg";
    File.WriteAllBytes(folder+name,tex.EncodeToJPG(94));count++;
    V b=Quaternion.Inverse(turn)*Base;float x=540+540*b.x/(Tan(Deg2Rad*32)*b.z),y=540-540*b.y/(Tan(Deg2Rad*32)*b.z);
    log.WriteLine(FormattableString.Invariant($"{line},{x:F2},{y:F2}"));
   }
  }
  GL.sRGBWrite=saved;RenderTexture.active=prior;rt.Release();O.DestroyImmediate(tex);O.DestroyImmediate(rt);O.DestroyImmediate(mat);
  File.WriteAllText(folder+"done.txt",Application.unityVersion+" "+count+" frames");
 }
}
