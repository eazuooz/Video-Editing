using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using O=UnityEngine.Object;

// Four independent, deterministic game examples. All distances in scene units.
public static class FourMechanicsCapture {
 const string Root=@"D:/YamyamProduction/shorts-four-mechanics/v1/work/";
 [Serializable] public class Shot { public int ep,i,start,count; public float t; }
 [Serializable] public class Job { public Shot[] shots; public bool pilot; }
 static Dictionary<string,Sprite> sprites=new Dictionary<string,Sprite>();
 static Dictionary<string,SpriteRenderer> actors=new Dictionary<string,SpriteRenderer>();
 static Dictionary<string,GameObject> props=new Dictionary<string,GameObject>();
 static Camera main,other;
 static RenderTexture rt; static Texture2D pixels;
 static StreamWriter log;
 static int frame;
 static Color C(string hex){ColorUtility.TryParseHtmlString("#"+hex,out Color c);return c;}
 static Sprite Asset(string name){
  if(!sprites.TryGetValue(name,out var s)){
   var tex=new Texture2D(2,2,TextureFormat.RGBA32,false);
   tex.LoadImage(File.ReadAllBytes(Root+"sprites/"+name+".png"));tex.filterMode=FilterMode.Point;
   tex.wrapMode=TextureWrapMode.Clamp;
   s=Sprite.Create(tex,new Rect(0,0,tex.width,tex.height),new Vector2(.5f,.5f),tex.width,0,SpriteMeshType.FullRect);
   sprites.Add(name,s);
  }
  return s;
 }
 static SpriteRenderer Draw(string id,string art,float x,float y,float w,int order,float z=0,float height=0,string color="ffffff"){
  if(!actors.TryGetValue(id,out var a)){
   a=new GameObject(id).AddComponent<SpriteRenderer>();actors.Add(id,a);
  }
  a.enabled=true;a.sprite=Asset(art);a.color=C(color);a.sortingOrder=order;
  a.transform.position=new V(x,y,z);a.transform.localScale=new V(w,height==0?Abs(w):height,1);
  a.transform.rotation=Quaternion.identity;return a;
 }
 static void Rect2(string id,float x,float y,float w,float h,string color,int order=25){
  Draw(id,"white",x,y,w,order,0,h,color);
 }
 static void Outline(string id,float x,float y,float w,float h,string color,int order=27){
  Rect2(id+"fill",x,y,w,h,color+"3a",order-1);
  for(int k=-1;k<=1;k+=2){
   Rect2(id+k+"v",x+k*w*.5f,y,.052f,h,color,order);
   Rect2(id+k+"h",x,y+k*h*.5f,w,.052f,color,order);
  }
 }
 static Camera Cam(string id){
  var c=new GameObject(id).AddComponent<Camera>();c.enabled=false;c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=C("102337");
  c.nearClipPlane=.05f;c.farClipPlane=100;c.allowHDR=false;c.allowMSAA=false;return c;
 }
 static void Set(int w,int h){
  if(rt!=null && rt.width==w && rt.height==h)return;
  if(rt!=null){main.targetTexture=null;other.targetTexture=null;RenderTexture.active=null;rt.Release();O.DestroyImmediate(rt);}
  rt=new RenderTexture(w,h,24,RenderTextureFormat.ARGB32);rt.Create();
 }
 static void Snap(Camera cam,int x,int y){
  cam.targetTexture=rt;cam.aspect=(float)rt.width/rt.height;cam.Render();RenderTexture.active=rt;
  pixels.ReadPixels(new Rect(0,0,rt.width,rt.height),x,y,false);RenderTexture.active=null;cam.targetTexture=null;
 }
 static void Ortho(float x=0,float y=0){
  main.transform.position=new V(x,y,-10);main.transform.rotation=Quaternion.identity;main.orthographic=true;main.orthographicSize=5;
 }
 static void Hide(){foreach(var a in actors.Values)a.enabled=false;}
 static void Field(){
  Draw("bg","lake",0,0,10,-40,8);
  Draw("ground","grass",0,-3.67f,10,-4);
 }
 static void Slimes(int i,float t,float u){
  Ortho();Field();
  for(int j=-1;j<2;j++){
   var x=j*2.94f;float bounce=Max(0,Sin(t*3.4f-j*1.7f)),stretch=1+.10f*Sin(t*6.8f-j*3.4f);
   Draw("s"+j,"slime"+(j+1),x,-1.66f+.87f*bounce,2.65f/stretch,3,0,2.65f*stretch);
   Draw("bling"+j,"star",x,1.04f+.13f*Sin(t*4+j),.42f+.12f*Cos(t*6+j),6);
   Rect2("pad"+j,x,-2.74f,1.75f-.55f*bounce,.09f,"0b1b33",0);
  }
  Snap(main,0,0);
 }
 static void Runner(float x,float y,float t,bool run,float angle=0,int dir=1){
  int j=run?(FloorToInt(t*9)%4):4;
  var a=Draw("post","runner"+j,x,y+.70f+(run?.026f*Sin(t*18):0),dir*1.22f,8);
  a.transform.rotation=Quaternion.Euler(0,0,angle);
 }
 static void Roof(float t,float u,int i,int side){
  bool split=side>=0,zone=i>=11;
  float x,y,camX,camY;
  if(zone){
   x=i==13?SmoothStep(0,3.5f,u):1.05f*Sin(t*2.9f);
   camX=Clamp(x-1.5f,0,2);camY=0;y=-1.6f;
   if(i>=14){x=2+1.05f*Sin(t*2.9f);camX=2;}
  }else{
   float f=Repeat(t,2.2f),v=Clamp01((f-.20f)/1.5f);
   y=-.7f+3.45f*4*v*(1-v); x=t*1.9f;
   camX=x;camY=y+.70f;
   if(side!=0){
    camX-=.46f;camY=0;
    float wt=1;
    for(int j=0;j<240;j++){
     float k=Clamp01((Repeat(t-j/60f,2.2f)-.20f)/1.5f);
     camY+=.032f*wt*(3.45f*4*k*(1-k));wt*=.968f;
    }
   }
  }
  Ortho(camX,camY);
  Draw("bg","city",camX,camY,10,-40,9);
  for(int j=-4;j<=4;j++){
   float xx=j*4.18f+(zone?0:Round(x/4.18f)*4.18f);
   Draw("roof"+j,"roof",xx,zone?-2.74f:-1.84f,4.18f,-10);
   Rect2("rod"+j,xx-1.8f,(zone?-.80f:.10f),.067f,1.8f,"373451",-7);
   Rect2("flag"+j,xx-1.47f,(zone?-.06f:.84f),.65f,.36f,"ff6061",-6);
  }
  if(zone){
   for(int j=-1;j<=1;j+=2)for(int l=-8;l<=8;l++)Rect2("edge"+j+"/"+l,camX+1.5f*j,l*.48f,.055f,.29f,"54ffdc",4);
   float keyX=i>=14?2.92f:.92f;
   if(Abs(x-keyX)>.34f)Draw("key","key",keyX,-.83f+.09f*Cos(t*5),.74f,5);
   else Draw("spark","star",keyX,-.02f,.62f,5);
  }else{
   for(int j=-1;j<=1;j+=2){
    Rect2("mid"+j,camX+j*.988f,camY,.45f,.085f,"82ffda");
    Rect2("ym"+j,camX,camY+j*.97f,.07f,.32f,"82ffda");
   }
  }
  Runner(x,y,t,true,0,zone&&i!=13&&Cos(t*2.9f)<0?-1:1);
  log.WriteLine($"{frame},roof{side},{x},{y},{camX},{camY}");
  Snap(main,side==1?540:0,0);
 }
 static void Arena(int i,float t,float u){
  Field();Ortho();
  bool star=i==7||i==8, floor=i>=9&&i<=12,roll=i==13||i==14;
  bool hit=i>=15;
  float q=Repeat(t*.5f,1);
  if(i<=1)q=i==0?Min(.51f,u*.96f):.51f;
  if(i==2||i==3||i==5||i==6)q=.50f+.135f*Cos(u*PI);
  if(i==4||i==15||i==16||i==17)q=u<.4f?u*1.1f:u<.57f?.44f:.44f+(u-.57f)*1.3f;
  float x=-1.0f,ground=-2.68f;
  if(floor&&i==12)x=-1+3.1f*SmoothStep(0,1,Clamp01(u*2.1f));
  if(roll)x=-2.45f+u*4.9f;
  bool inv=roll&&u>.24f&&u<.78f;
  bool active=!floor||i==11&&u>.42f||i==12&&u>.57f;
  float cx=x,cy=ground+.66f;
  float ox=star?x+1.04f:floor?-1:roll?2.45f-4.9f*u:3.7f-q*9.4f;
  float oy=star?cy+.12f+.085f*Sin(t*5):floor?ground+.63f:hit||i==4||roll?cy:cy+.68f;
  float ow=star?.44f:floor?2.08f:.54f,oh=floor?1.3f:star?.44f:.54f;
  float pw=star?1.8f:.66f,ph=.68f;
  bool overlap=new Rect(cx-pw/2,cy-ph/2,pw,ph).Overlaps(new Rect(ox-ow/2,oy-oh/2,ow,oh));
  bool damage=overlap&&active&&!inv&&!star;
  if(!floor)Draw("hazard",star?"star":"orb",ox,oy,star?.78f:1.04f,11);
  else{
   Rect2("warning",-1,ground,2.1f,.16f,active?"ff344b":"ffca43",10);
   for(int j=0;j<7;j++)Draw("bolt"+j,"star",-1.91f+.30f*j,ground+(active?.56f:.17f)+.12f*Cos(j*6+t*12),active?.53f:.18f,12);
  }
  Runner(x,ground,t,roll||floor&&i==12,inv?-720*(u-.24f)/.54f:0);
  if(i!=0&&i!=15){
   if(!inv)Outline("target",cx,cy,pw,ph,"42ffaf");
   if(active)Outline("damage",ox,oy,ow,oh,star?"ffdd49":"ff4e65",30);
  }
  if(damage||star&&overlap)for(int j=0;j<8;j++){
   float a=j*PI/4;Draw("burst"+j,"star",x+Cos(a)*.99f,cy+Sin(a)*.99f,.23f,20);
  }
  for(int j=0;j<3;j++)Rect2("life"+j,-2.67f+j*.51f,.93f,.43f,.16f,j==2&&(damage||hit&&q>.44f)?"502543":"f8566b");
  log.WriteLine($"{frame},touch,{overlap},{inv},{active},{damage}");
  // Move the action into the central band while retaining the complete trajectory.
  Ortho(0,-1.73f);main.orthographicSize=3.23f;Draw("bg","lake",0,-1.73f,6.5f,-40,9);Snap(main,0,0);
 }
 static GameObject Solid(string id,PrimitiveType type,V at,V scale,string col){
  if(!props.TryGetValue(id,out var obj)){
   obj=GameObject.CreatePrimitive(type);obj.name=id;
   var m=new Material(Shader.Find("Universal Render Pipeline/Unlit")??Shader.Find("Unlit/Color"));
   m.color=C(col);obj.GetComponent<Renderer>().sharedMaterial=m;props.Add(id,obj);
  }
  obj.transform.position=at;obj.transform.localScale=scale;return obj;
 }
 static void Bar(string id,V a,V b,float width,string col){
  var go=Solid(id,PrimitiveType.Cube,(a+b)*.5f,new V(width,width,(b-a).magnitude),col);
  go.transform.rotation=Quaternion.LookRotation(b-a);
 }
 static void Woods(int i,float t,float u){
  main.orthographic=false;main.fieldOfView=39;main.backgroundColor=C("24506b");
  V aim=new V(0,1.4f,0);
  float angle=i<=1?t*.82f:.88f*Sin(t*1.24f),up=3.65f+Sin(t*.98f)*.92f;
  if(i>=11)up=7+Sin(t*1.4f)*1.4f;
  V pos=new V(Sin(angle)*7,up,Cos(angle)*7);
  main.transform.position=pos;main.transform.LookAt(aim);
  other.orthographic=true;other.orthographicSize=i<=1?5.7f:4.45f;other.backgroundColor=C("0d1e35");
  other.transform.position=new V(4,15,-12);other.transform.LookAt(new V(0,1.55f,i<=1?0:2.3f));
  Solid("floor",PrimitiveType.Cylinder,new V(0,-.19f,0),new V(29,.18f,29),"23514e");
  for(int j=0;j<65;j++){
   float a=j*2.4f,r=2+Sqrt(j)*1.5f;
   Solid("stone"+j,PrimitiveType.Cylinder,new V(r*Sin(a),-.056f,r*Cos(a)),new V(.3f+j%4*.24f,.06f,.58f),j%2==0?"376d5b":"2b6055");
  }
  int mode=i<=4?2:i<=7?0:i<=12?1:2;
  int count=i==15?33:3;
  for(int j=0;j<count;j++){
   float a=j*2.41f,r=4+Sqrt(j)*1.15f;
   V foot=j<3?new V((j-1)*3.18f,0,0):new V(Sin(a)*r,0,Cos(a)*r);
   float sz=j==1?2.63f:1.77f+j%4*.13f;
   bool air=i>=5&&i<=10;
   if(air){foot.y=.83f+.34f*Sin(t*2+j);sz=1.53f;}
   var face=Draw("face"+j,air?(mode==0?"star":"fly"):"cap",foot.x,foot.y,sz,4,foot.z);
   var dir=mode==0?main.transform.forward:foot-pos;
   if(mode==2)dir.y=0;
   face.transform.rotation=Quaternion.LookRotation(dir,V.up);
   face.transform.position=foot+face.transform.up*sz*.5f;
   if(!air)Solid("shadow"+j,PrimitiveType.Cylinder,foot+V.up*.012f,new V(sz*.55f,.018f,sz*.29f),"142e36");
  }
  foreach(var g in props.Values)if(g.name.StartsWith("guide"))g.SetActive(false);
  Snap(main,0,540);
  for(int j=0;j<3;j++){
   var b=actors["face"+j].transform;
   var pt=b.position;var x=b.right*b.localScale.x*.5f;var y=b.up*b.localScale.y*.5f;
   Bar("guideL"+j,pt-x-y,pt-x+y,.046f,"82ffd8");Bar("guideR"+j,pt+x-y,pt+x+y,.046f,"82ffd8");
   Bar("guideT"+j,pt-x+y,pt+x+y,.046f,"82ffd8");Bar("guideB"+j,pt-x-y,pt+x-y,.046f,"82ffd8");
   Bar("guideN"+j,pt,pt-b.forward*2.36f,.123f,"ffbd4e");
  }
  Solid("guideCam",PrimitiveType.Cube,pos,new V(.74f,.68f,.86f),"ffad55").transform.rotation=main.transform.rotation;
  Bar("guideLens",pos,pos+main.transform.forward*1.26f,.30f,"fff4b4");
  foreach(var g in props.Values)if(g.name.StartsWith("guide"))g.SetActive(true);
  Snap(other,0,0);
  log.WriteLine($"{frame},forest,{mode},{pos.x},{pos.y},{pos.z}");
 }
 public static void Run(){
  var job=JsonUtility.FromJson<Job>(File.ReadAllText(Root+"job.json"));
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  main=Cam("Player");other=Cam("Observer");
  pixels=new Texture2D(1080,1080,TextureFormat.RGB24,false);
  var dst=Root+(job.pilot?"pilot2/":"capture/");Directory.CreateDirectory(dst);
  using(log=new StreamWriter(dst+"trace.csv")){
   int prior=0;
   foreach(var s in job.shots){
    if(prior!=s.ep){foreach(var p in props.Values)O.DestroyImmediate(p);props.Clear();prior=s.ep;}
    for(int n=-1;n<s.count;n++){
     if(job.pilot&&n>=0&&n!=s.count/2)continue;
     frame=n<0?-1:s.start+n;var file=dst+s.ep+"-"+frame.ToString("D5")+".jpg";
     float t=s.t+Max(0,n)/60f,u=(float)Max(0,n)/s.count;
     Hide();Set(s.ep==2&&s.i<=5?540:1080,s.ep==3?540:1080);
     switch(s.ep){
      case 1:Slimes(s.i,t,u);break;
      case 2:if(s.i<=5){Roof(t,u,s.i,0);Hide();Roof(t,u,s.i,1);}else Roof(t,u,s.i,-1);break;
      case 3:Woods(s.i,t,u);break;
      case 4:Arena(s.i,t,u);break;
     }
     pixels.Apply(false,false);if(n>=0)File.WriteAllBytes(file,pixels.EncodeToJPG(96));
    }
    Debug.Log("FourMechanics "+s.ep+" "+s.i);
   }
  }
  File.WriteAllText(dst+"done.txt",Application.unityVersion);
 }
}
