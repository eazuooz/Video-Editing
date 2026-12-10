using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
#if UNITY_EDITOR
using UnityEditor;
using System.Linq;
#endif

namespace Yamyam.DesignSpecificsV2 {
// These are running explanatory rules, not reconstructions of commercial game code.
// Body animation always comes from the installed 011 native clips. No hand-keyed limbs.
public sealed class Ds0712Stage : DsLessonStage {
 [Serializable] public class Snapshot {
  public string episode,scene,rule,leftState,rightState,changedVariable;
  public float seconds,leftX,rightX,leftY,rightY,leftZ,rightZ,leftClock,rightClock,leftInput,rightInput,leftVerticalVelocity,rightVerticalVelocity,leftNativeRootOffset,rightNativeRootOffset;
  public bool leftGrounded,rightGrounded,leftPassed,rightPassed,leftHit,rightHit;
  public int leftTapCount,rightTapCount;
  public bool leftModifierHeld,rightModifierHeld;
  public float leftDecisionWindowFrames,rightDecisionWindowFrames,attackAfterFlickFrames,routeLength,routeDistance;
  public bool leftInstructionVisible,rightInstructionVisible;
  public bool leftAttackPressed,rightAttackPressed;
  public string demonstrationPhase;
  public string measurementKind="our-implementation";
 }
 Snapshot sample=new Snapshot();
 int episode,scene; float now,progress,actionTime;
 GameObject[] people=new GameObject[2],marks=new GameObject[2],arrows=new GameObject[2];
 Text[] captions=new Text[2],values=new Text[2];
 Text[] helpLabels=new Text[2],offscreenLabels=new Text[2];
 Text status,phase,mapLabel;
 readonly List<GameObject> environment=new List<GameObject>();
 readonly List<Camera> views=new List<Camera>();
 readonly List<RenderTexture> targets=new List<RenderTexture>();
 Image[] fills=new Image[2],stickDots=new Image[2];
 Image modifierButton; Text modifierLabel;
 Image[] attackButtons=new Image[2],attackWindowBacks=new Image[2],attackWindows=new Image[2],attackCursors=new Image[2];
 Text[] attackButtonLabels=new Text[2],attackWindowLabels=new Text[2];
 GameObject[] attackTargets=new GameObject[2];
 GameObject[,] pieces=new GameObject[2,2];
 GameObject[] hazards=new GameObject[2],requestedDirections=new GameObject[2];
 GameObject[] actualDodgeTrails=new GameObject[2];
 GameObject[] peers=new GameObject[2],peerHazards=new GameObject[2];
 Collider[] support=new Collider[2],lowerSupport=new Collider[2];
 Image mapBack,mapMarker,mapTarget; readonly List<Image> mapLines=new List<Image>();
 readonly Dictionary<string,float> clipDurations=new Dictionary<string,float>();
 readonly List<Vector4> mapLineRects=new List<Vector4>();
 GameObject objective,worldCue;
 sealed class NativeMotionAnchor {public Transform model,hips;public Vector3 localPosition;public float idleHipHeight;}
 readonly NativeMotionAnchor[] motionAnchors=new NativeMotionAnchor[2];
 readonly float[] centres={-4.25f,4.25f};
 readonly Vector3[] route={new Vector3(-5,0,-1),new Vector3(-1,0,-1),new Vector3(-1,0,2),new Vector3(4,0,2)};
 const float AttackStudyStart=10f,AttackFlickAt=1.3f,AttackInputDelayFrames=6f,AttackTimelineScale=20f;
 const string Dungeon="Assets/ThirdParty/YamyamAssetLibrary/032-cute-dungeon-megapack/Dungeon Megapack/Prefabs/";
 static float Ramp(float a,float b,float t){return Mathf.Clamp01((t-a)/(b-a));}
 static Vector3 V(float x,float y=0,float z=0){return new Vector3(x,y,z);}
 public override string TelemetryJson(){return JsonUtility.ToJson(sample);}

 public override void Build(){
  if(!int.TryParse(slug.Replace("DS",""),out episode)||!int.TryParse(cutId,out scene))throw new Exception("DS07–12 id required");
  if(episode<7||episode>12)throw new Exception("Wrong stage owner");
  sample.episode=slug;sample.scene=cutId;
  camera.orthographicSize=5.5f;camera.transform.position=V(0,6,-15);camera.transform.LookAt(V(0,1,0));
  status=Label("",960,847,42,White,1680,76);
  phase=Label("",960,183,40,Grey,1650,58);
  switch(episode){case 7:BuildSpeed();break;case 8:BuildLedge();break;case 9:BuildMap();break;case 10:BuildClock();break;case 11:BuildStick();break;case 12:BuildTraining();break;}
  Physics.SyncTransforms();
 }
 void Pair(string left,string right){
  captions[0]=Label(left,480,250,40,Teal,780,76);captions[1]=Label(right,1440,250,40,Yellow,780,76);
  values[0]=Label("",480,758,40,Teal,790,80);values[1]=Label("",1440,758,40,Yellow,790,80);
 }
 void Actors(float ground=0,float start=-2){
  for(int i=0;i<2;i++){
   people[i]=Actor("Same native character "+i,V(centres[i]+start,ground),true,2.45f,0);
   marks[i]=Line("Actual foot-position marker "+i,new[]{V(-.4f,.03f,-.45f),V(.4f,.03f,-.45f)},i==0?Teal:Yellow,.055f);
   arrows[i]=Line("Actual displacement direction "+i,new[]{V(0,.06f,-.65f),V(.7f,.06f,-.65f),V(.5f,.06f,-.8f)},i==0?Teal:Yellow,.05f);
  }
  if(episode==8||episode==12){
   FlushPoses();
   for(int i=0;i<2;i++){
    var model=people[i].transform.GetChild(0);Transform hips=null;
    foreach(var part in model.GetComponentsInChildren<Transform>(true))if(part.name=="Hips"){hips=part;break;}
    if(!hips)throw new Exception("Selected 011 native rig must expose its Hips root for in-place vertical motion extraction");
    motionAnchors[i]=new NativeMotionAnchor{model=model,hips=hips,localPosition=model.localPosition,idleHipHeight=hips.position.y-people[i].transform.position.y};
   }
  }
 }
 void PlaceActor(int i,Vector3 p,string clip,float clipTime){
  var anchor=motionAnchors[i];if(anchor!=null)anchor.model.localPosition=anchor.localPosition;
  people[i].transform.position=p;Pose(people[i],clip,Mathf.Max(0,clipTime));
  if(anchor!=null){
   FlushPoses();float offset=0;
   if(clip.StartsWith("Jump_C_")){
    // The native clip contains an authored vertical root trajectory. The running
    // controller already owns this trajectory, so extract it once at model level.
    // Preserve every native joint rotation and relative limb motion.
    offset=anchor.hips.position.y-p.y-anchor.idleHipHeight;
    anchor.model.position-=Vector3.up*offset;
   }
   if(i==0)sample.leftNativeRootOffset=offset;else sample.rightNativeRootOffset=offset;
  }
  if(marks[i])marks[i].transform.position=p;
  if(arrows[i])arrows[i].transform.position=p;
  if(i==0){sample.leftX=p.x-centres[i];sample.leftY=p.y;sample.leftZ=p.z;}else{sample.rightX=p.x-centres[i];sample.rightY=p.y;sample.rightZ=p.z;}
 }
 float ClipLength(string name){
  if(clipDurations.TryGetValue(name,out var length))return length;
  #if UNITY_EDITOR
  string file=name.StartsWith("Fight_")?name.Replace("Fight_","FightM_"):name;
  string path=Library+"011-cartoon-city-massive-pack-characters-unity-godot-fbx/Characters Full/Unity FBX/Animations/"+file+".fbx";
  var clip=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
  if(!clip)throw new Exception("Native clip missing: "+path);
  length=clip.length;clipDurations[name]=length;return length;
  #else
  throw new Exception("Native clip duration must be resolved in Editor");
  #endif
 }
 float OneShot(string clip,float seconds){return Mathf.Clamp(seconds,0,Mathf.Max(0,ClipLength(clip)-1f/60));}
 void Grid(float x,float width=6){
  for(int n=0;n<=12;n++){
   float xx=x-width*.5f+width*n/12;
   environment.Add(Line("Ground distance tick",new[]{V(xx,.025f,-1.4f),V(xx,.025f,1.4f)},episode==7&&scene==3?Hex("62776A"):Hex("364540"),episode==7&&scene==3?.04f:.025f));
  }
 }
 void BareFloorOff(){var f=transform.Find("Dark stage");if(f)f.gameObject.SetActive(false);}
 void UiRing(float x,float y,float radius,Color color){
  for(int n=0;n<40;n++){
   float a=n*Mathf.PI/20,b=(n+1)*Mathf.PI/20;
   Vector2 p=new Vector2(x+Mathf.Cos(a)*radius,y+Mathf.Sin(a)*radius),q=new Vector2(x+Mathf.Cos(b)*radius,y+Mathf.Sin(b)*radius);
   var line=RectUI((p.x+q.x)*.5f,(p.y+q.y)*.5f,Vector2.Distance(p,q)+1,3,color);
   line.rectTransform.localRotation=Quaternion.Euler(0,0,-Mathf.Atan2(q.y-p.y,q.x-p.x)*Mathf.Rad2Deg);
  }
 }
 Camera CameraView(string title,Vector3 position,Vector3 look,float size,float px,float py,float w,float h){
  var g=new GameObject(title);g.transform.SetParent(transform,false);var c=g.AddComponent<Camera>();
  c.transform.position=position;c.transform.LookAt(look);c.orthographic=true;c.orthographicSize=size;c.aspect=w/h;c.cullingMask=1<<29;c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=Hex("111A16");c.enabled=false;c.nearClipPlane=.1f;c.farClipPlane=100;
  var rt=new RenderTexture(Mathf.RoundToInt(w),Mathf.RoundToInt(h),24,RenderTextureFormat.ARGB32);rt.name=title+" actual camera buffer";rt.Create();c.targetTexture=rt;targets.Add(rt);views.Add(c);
  var u=new GameObject(title+" live view",typeof(RectTransform),typeof(RawImage));u.transform.SetParent(canvas.transform,false);u.layer=29;
  var r=u.GetComponent<RectTransform>();r.anchorMin=r.anchorMax=new Vector2(.5f,.5f);r.sizeDelta=new Vector2(w,h);r.anchoredPosition=new Vector2(px-960,540-py);u.GetComponent<RawImage>().texture=rt;
  // Exclude all overlay UI from the source cameras, while the main camera displays it.
  c.cullingMask=1<<29;
  return c;
 }
 void RenderViews(){
  if(views.Count==0)return;FlushPoses();
  bool was=canvas.enabled;canvas.enabled=false;
  try {foreach(var c in views)RenderPipeline.SubmitRenderRequest(c,new UniversalRenderPipeline.SingleCameraRequest{destination=c.targetTexture});}
  finally {canvas.enabled=was;}
 }
 public override void RefreshEmbeddedViews(){RenderViews();}
 void OnDestroy(){foreach(var t in targets){if(t){t.Release();DestroyImmediate(t);}}}

 void BuildSpeed(){
  string[] titles={"","","Speed (속력) · 같은 시계, 다른 거리","Pixel per Frame (프레임당 픽셀)","같은 이동 · 다른 화면 폭","월드 거리와 화면 거리","Tick (틱) · 상태를 계산하는 시계"};
  Title(scene<titles.Length?titles[scene]:"속력 · 화면 · 몸의 움직임");
  string left="기준",right="한 조건 변경";
  if(scene==2){left="같은 시간 · 느린 이동";right="같은 시간 · 빠른 이동";}
  if(scene==3){left="한 번에 1칸 이동";right="한 번에 2칸 이동";}
  if(scene==4){left="좁은 화면";right="넓은 화면";}
  if(scene==5){left="가까이 보는 카메라";right="멀리 보는 카메라";}
  if(scene==6){left="성긴 화면 갱신";right="촘촘한 화면 갱신";}
  if(scene==9){left="느린 보행 주기";right="이동에 맞춘 보행 주기";}
  if(scene==11||scene==12){left="속력의 기준 · 거리와 시간";right="같은 이동 · 몸의 주기";}
  Pair(left,right);Actors();for(int i=0;i<2;i++)Grid(centres[i]);
  for(int i=0;i<2;i++){
   Line("Start",new[]{V(centres[i]-2,.06f,-1.5f),V(centres[i]-2,.06f,1.5f)},White,.05f);
   Line("Finish",new[]{V(centres[i]+2,.06f,-1.5f),V(centres[i]+2,.06f,1.5f)},Green,.05f);
  }
  if(scene==4||scene==5){
   var backing=RectUI(960,510,1880,620,Color.black);backing.transform.SetAsFirstSibling();
   // Both buffers observe the same actor, not a scaled fake duplicate.
   people[1].SetActive(false);marks[1].SetActive(false);arrows[1].SetActive(false);
   CameraView("same world near",V(centres[0],4,-9),V(centres[0],1.3f,0),scene==4?2.1f:3.2f,480,500,scene==4?520:780,430);
   CameraView("same world far",V(centres[0],4,-9),V(centres[0],1.3f,0),scene==4?2.1f:3.2f,1440,500,780,430);
   if(scene==4){offscreenLabels[0]=Label("",610,500,38,Teal,240,70);offscreenLabels[1]=Label("",1680,500,38,Yellow,240,70);}
   if(scene==5){views[0].orthographic=false;views[1].orthographic=false;views[0].fieldOfView=45;views[1].fieldOfView=45;views[1].transform.position=V(centres[0],7,-16);views[1].transform.LookAt(V(centres[0],1,0));}
  }
 }
 void Speed(){
  float a=actionTime,span=6;
  float p0=Mathf.Min(4,a*.6f),p1=Mathf.Min(4,a*(scene==2?1.05f:.6f));
  if(scene==4){p0=p1=Mathf.Min(5.15f,a*.8f);}
  if(scene==3){p0=Mathf.Min(4,Mathf.Floor(a*2)*.5f);p1=Mathf.Min(4,Mathf.Floor(a*2)*1.0f);}
  if(scene==6){p0=Mathf.Min(4,Mathf.Floor(a*6)/6*.6f);p1=Mathf.Min(4,Mathf.Floor(a*30)/30*.6f);}
  for(int i=0;i<2;i++){
   float d=i==0?p0:p1;float rate=scene==9?(i==0?.45f:1.05f):.75f;
   float stop=scene==4?5.15f:4;
   PlaceActor(i,V(centres[i]-2+d),a>0&&a<9&&d<stop?"Walk_A":"Idle_A",a*rate);
   values[i].text=scene==3?"이동한 격자: "+Mathf.RoundToInt(d/.5f)+"칸":scene==2?(d>=4?"같은 목적지 도착":"같은 시간 동안 이동"):(d>=stop?"이동 완료":"같은 거리를 이동");
  }
  if(scene==4)for(int i=0;i<2;i++){
   Vector3 screen=views[i].WorldToViewportPoint(people[0].transform.position+V(0,1));
   bool outside=screen.x>1||screen.x<0;
   offscreenLabels[i].text=outside?(screen.x>1?"화면 밖 →":"← 화면 밖"):"";
   values[i].text=outside?"같은 이동 · 먼저 화면 밖으로":"같은 이동 · 화면 안에서 보임";
   if(i==0)sample.leftState=outside?"outside-right":"inside";else sample.rightState=outside?"outside-right":"inside";
  }
  sample.leftClock=sample.rightClock=a;sample.changedVariable=scene==2?"speed":scene==3?"distancePerTick":scene==4?"cameraVisibleWidth":scene==5?"cameraDistance":scene==6?"renderSampleInterval":scene==9?"nativeClipRate":"singleFactorRecap";
  phase.text=scene==4?"이동 속력은 그대로 · 화면 폭만 변경":"같은 출발점에서 함께 출발합니다";
  status.text=scene==6?"화면을 더 자주 그려도 도착 위치는 같습니다":scene==9?"발걸음의 주기와 바닥을 지나는 거리를 함께 보세요":scene==4?"좁은 화면의 끝을 먼저 지나갑니다":scene==5?"카메라가 멀어지면 같은 이동도 화면에서는 짧아 보입니다":"출발점과 도착 위치를 함께 비교하세요";
  if(scene==11||scene==12){phase.text="거리의 단위  →  시간의 기준  →  움직임 표현";}
 }

 void BuildLedge(){
  if(scene==10){BuildAutomaticJump();return;}
  BareFloorOff();Title("Ledge Behavior (낭떠러지 행동)");Pair("같은 발판 · 기준 규칙","같은 발판 · 비교 규칙");
  camera.orthographicSize=5.8f;camera.transform.position=scene==9?V(0,8,-17):V(0,1.6f,-17);camera.transform.LookAt(V(0,scene==9?2.3f:1.4f,0));
  Actors(1.4f,-1.9f);
  for(int i=0;i<2;i++){
   var f=Box("Support platform "+i,V(centres[i]-.8f,1.31f),V(5,.18f,scene==9?4.4f:2.8f),Hex("34454B"));support[i]=f.AddComponent<BoxCollider>();
   Line("Exact support edge "+i,new[]{V(centres[i]+1.7f,1.41f,scene==9?-2.2f:-1.4f),V(centres[i]+1.7f,1.41f,scene==9?2.2f:1.4f)},Yellow,.07f);
   var lower=Box("Visible lower floor "+i,V(centres[i]+2,-1.4f),V(3,.2f,3),Hex("243239"));lowerSupport[i]=lower.AddComponent<BoxCollider>();if(scene==9)lower.SetActive(false);
   values[i].rectTransform.anchoredPosition=new Vector2((i==0?390:1350)-960,540-676);
   values[i].rectTransform.sizeDelta=new Vector2(540,65);
   if(scene==9){values[i].rectTransform.anchoredPosition=new Vector2((i==0?480:1440)-960,540-758);values[i].rectTransform.sizeDelta=new Vector2(790,80);}
  }
  if(scene==3){captions[0].text="짧은 공격 · 경계 보호 없음";captions[1].text="짧은 공격 · 경계 보호";}
  if(scene==2){captions[0].text="걷기 · 경계 밖으로 이동";captions[1].text="공격 · 경계 밖으로 이동";}
  if(scene==4){captions[0].text="짧은 이동 · 정지 정책";captions[1].text="위험한 돌진 · 통과 정책";}
  if(scene==5){captions[0].text="같은 전진 · 끝에서 정지";captions[1].text="같은 전진 · 경계 통과";}
  if(scene==13){captions[0].text="짧은 공격 이동 · 통과";captions[1].text="짧은 공격 이동 · 보호";}
  if(scene==6){captions[0].text="가까이서 시작 · 전진 중 접촉";captions[1].text="멀리서 시작 · 마무리 때 접촉";}
  if(scene==7){captions[0].text="빠른 잔여 속력";captions[1].text="느린 잔여 속력";}
  if(scene==8){captions[0].text="잠깐 바깥으로 입력";captions[1].text="같은 방향을 계속 입력";}
  if(scene==9){captions[0].text="입력 전체 차단";captions[1].text="바깥 성분만 제거";for(int i=0;i<2;i++)requestedDirections[i]=Line("Requested diagonal input "+i,new[]{V(0,.09f,-.6f),V(.55f,.09f,-.05f),V(.32f,.09f,-.08f)},Grey,.055f);}
 }
 struct EdgeState {public float x,y,z,v,phase;public bool blocked,grounded,passed,landedLower;}
 EdgeState EdgeSim(int side,float t){
  int command=Mathf.Clamp(Mathf.FloorToInt((now-2)/8),0,2);
  bool shortAction=scene==2||scene==3||scene==13||(scene==12&&command==1);
  float attackTravel=ClipLength("Fight_Punch_A")+.25f;
  var q=new EdgeState{x=scene==6?(side==0?.8f:-2.15f):shortAction?1.0f:scene==8?1.3f:-1.1f,y=1.4f,grounded=true};float vy=0;const float dt=1f/120;
  if(scene==9){
   var platform=support[side].bounds;float edge=platform.max.x-centres[side]-.18f;
   q.x=edge;q.z=-1.5f;q.y=platform.max.y;
   for(float at=0;at<t;at+=dt){
    // Both players request the same outward+tangent vector. Only response differs.
    float nextX=q.x+.7f*dt,nextZ=q.z+.55f*dt;
    if(nextX>edge){nextX=edge;if(side==0)nextZ=q.z;}
    nextZ=Mathf.Clamp(nextZ,platform.min.z+.25f,platform.max.z-.25f);
    q.v=Vector2.Distance(new Vector2(q.x,q.z),new Vector2(nextX,nextZ))/dt;
    q.x=nextX;q.z=nextZ;q.blocked=side==0;q.grounded=q.x+centres[side]>=platform.min.x&&q.x+centres[side]<=platform.max.x&&q.z>=platform.min.z&&q.z<=platform.max.z;
   }
   return q;
  }
  for(float at=0;at<t;at+=dt){
   float speed=scene==7?(side==0?1.5f:.4f):1.05f;float ph=at<3?0:1;
   if(scene==6)speed=ph==0?1.0f:.5f;
   if(shortAction)speed=at<attackTravel?.96f/attackTravel:0;
   if(scene==4&&at>2)speed=Mathf.Max(0,1.05f-(at-2)*.45f);
   if(scene==8)speed=at<.45f||side==1?1.0f:0;
   bool guard=scene==3?side==1:(scene==4||scene==5?side==0:(scene==6?ph==1:(scene==7?speed<.7f:(scene==8?at<2.2f:false))));
   if(scene==12)guard=side==1&&Mathf.Clamp(Mathf.FloorToInt((now-2)/8),0,2)==1;
   if(scene==13)guard=side==1;
   if(q.landedLower&&q.x>=3.1f)speed=0;
   float next=q.x+speed*dt;
   // Foot support is tested against the actual platform BoxCollider bounds.
   var b=support[side].bounds;float safeEdge=b.max.x-centres[side]-.18f;
   bool onUpper=q.y>=b.max.y-.001f&&q.x<=safeEdge+.001f;
   if(onUpper&&guard&&next>=safeEdge-.0001f){next=safeEdge;q.blocked=true;}else q.blocked=false;
   float displacement=next-q.x;
   q.x=next;q.passed=q.x>safeEdge+.02f;q.phase=ph;q.v=speed;
   q.v=displacement/dt;q.grounded=onUpper&&q.x<=safeEdge;
   if(!q.grounded){
    vy-=5f*dt;float nextY=q.y+vy*dt;var low=lowerSupport[side].bounds;
    bool overLower=q.x+centres[side]>=low.min.x&&q.x+centres[side]<=low.max.x;
    if(overLower&&q.y>=low.max.y-.001f&&nextY<=low.max.y){nextY=low.max.y;vy=0;q.grounded=true;q.landedLower=true;}
    q.y=nextY;
   }else{q.y=b.max.y;vy=0;}
  }
  return q;
 }
 void Ledge(){
  if(scene==10){AutomaticJump();return;}
  var q0=EdgeSim(0,actionTime);var q1=EdgeSim(1,actionTime);var qs=new[]{q0,q1};
  for(int i=0;i<2;i++){
   var q=qs[i];float z=q.z;
   string clip=scene==2&&i==0||scene==8||scene==9?"Walk_A":scene==4||scene==5||scene==7?"Runing_A":"Fight_Punch_A";
   if(actionTime<=0)clip="Idle_A";
   if(scene==12){int command=Mathf.Clamp(Mathf.FloorToInt((now-2)/8),0,2);clip=command==0?"Walk_A":command==1?"Fight_Punch_A":"Runing_A";}
   if(!q.grounded)clip="Jump_C_InAir";
   float poseTime=actionTime;
   if(clip=="Fight_Punch_A"){
    poseTime=OneShot(clip,actionTime);
    if(actionTime>ClipLength(clip)+.25f)clip="Idle_A";
   }
   if(scene==6&&q.phase<.5f)clip="Runing_A";
   if(scene==6&&q.phase>=.5f)clip=q.grounded?"Idle_A":"Jump_C_InAir";
   if(q.landedLower)clip=q.v>.01f&&actionTime<9?"Walk_A":"Idle_A";
   if(q.grounded&&q.v<.01f&&clip!="Fight_Punch_A")clip="Idle_A";
   PlaceActor(i,V(centres[i]+q.x,q.y,z),clip,poseTime);
   if(scene==9){var lr=arrows[i].GetComponent<LineRenderer>();lr.SetPositions(new[]{V(0,.06f,-.65f),V(0,.06f,.15f),V(-.12f,.06f,0)});arrows[i].SetActive(q.v>.01f);requestedDirections[i].transform.position=people[i].transform.position;people[i].transform.rotation=Quaternion.Euler(0,-90,0);}
   values[i].text=q.landedLower?"아래 발판에 착지":q.grounded?(q.blocked?"경계에서 정지":q.v>.01f?"발판 위 이동":"발판 위 대기"):"발판 밖 · 낙하";
   if(scene==6)values[i].text=(q.phase<.5f?"전진":"마무리")+" · "+(q.landedLower?"아래 착지":q.blocked?"경계 정지":q.grounded?"이동":"낙하");
   if(scene==9)values[i].text=actionTime<=0?"입력 대기":i==0?"입력 전체 정지":q.v>.01f?"경계를 따라 이동":"경계 이동 완료";
   if(i==0){sample.leftGrounded=q.grounded;sample.leftPassed=q.passed;sample.leftState=values[i].text;}else{sample.rightGrounded=q.grounded;sample.rightPassed=q.passed;sample.rightState=values[i].text;}
  }
  phase.text=scene==2?"걷기와 공격 이동에 같은 낙하 규칙을 적용":scene==6?"시작 거리만 변경 · 같은 기술을 동시에 실행":scene==9?"같은 대각선 입력 · 경계 평행 이동 비교":scene==7?"경계에 닿을 때 남은 속력만 변경":scene==8?"입력 유지 시간만 변경":scene==4?"행동 목적에 맞춰 경계 정책을 선택":scene==5?"전진 동작은 그대로 · 경계 정책만 변경":"공격은 그대로 · 발판 끝의 전진만 비교";
  if(scene==12){string command=new[]{"걷기","짧은 공격","긴 돌진"}[Mathf.Clamp(Mathf.FloorToInt((now-2)/8),0,2)];phase.text="이번 검증 행동: "+command;captions[0].text="모든 이동에 같은 경계 규칙";captions[1].text="짧은 공격의 부수 이동만 보호";}
  status.text=scene==2?"같은 낙하 규칙을 쓰면 두 행동 모두 발판을 벗어납니다":scene==9?"바깥으로 나가는 성분만 막고, 경계 방향 이동은 남깁니다":scene==6?"같은 기술도 어느 단계에서 경계에 닿는지 확인하세요":scene==7?"남은 속력에 따라 멈춤과 통과가 갈립니다":scene==8?"짧은 입력은 멈추고, 계속된 입력은 통과 요청으로 읽습니다":scene==4||scene==5?"멈추는 행동과 통과하는 행동의 의도를 구분하세요":scene==12?"걷기·짧은 공격·긴 돌진을 각각 다시 확인합니다":"공격은 끝까지 이어지고, 전진만 발판 끝에서 멈춥니다";
  sample.changedVariable=scene==6?"startDistance":scene==7?"remainingSpeed":scene==8?"holdDuration":scene==9?"boundaryResponse":"edgePolicy";
  sample.rule="kinematic support test against actual BoxCollider bounds; illustrative thresholds";
 }

 void BuildAutomaticJump(){
  BareFloorOff();Title("가장자리에서 점프를 요청하는 방법");Pair("방향만 입력 · 자동 도약","방향 + 점프 버튼");
  camera.orthographicSize=5.8f;camera.transform.position=V(0,2,-17);camera.transform.LookAt(V(0,1.8f,0));Actors(0,-2.2f);
  for(int i=0;i<2;i++){
   var from=Box("Auto-jump departure "+i,V(centres[i]-1.85f,-.1f),V(2.3f,.2f,2.5f),Hex("34454B"));support[i]=from.AddComponent<BoxCollider>();
   var to=Box("Auto-jump destination "+i,V(centres[i]+1.85f,-.1f),V(2.3f,.2f,2.5f),Hex("34454B"));lowerSupport[i]=to.AddComponent<BoxCollider>();
   float px=i==0?480:1320;
   fills[i]=RectUI(px,325,i==0?350:190,60,Hex("273B33"));helpLabels[i]=Label("방향",px,325,40,White,i==0?330:180,60);
  }
  modifierButton=RectUI(1540,325,190,60,Hex("273B33"));modifierLabel=Label("점프",1540,325,40,White,180,60);
 }
 struct AutoJumpState {public float x,y,vy,jumpClock;public bool jumped,landed,buttonHeld,grounded;}
 AutoJumpState AutomaticJumpSim(int side,float total){
  var q=new AutoJumpState{x=-2.2f,y=0,grounded=true};const float dt=1f/120;float jumpAt=-1;
  var from=support[side].bounds;var to=lowerSupport[side].bounds;
  float edge=from.max.x-centres[side],landingMin=to.min.x-centres[side],landingMax=to.max.x-centres[side];
  for(float t=0;t<total;t+=dt){
   if(q.landed&&q.x>=2.1f)break;
   float next=q.x+(q.jumped&&!q.landed?1.25f:1.05f)*dt;
   // The right condition replays a real button edge at 1.30s. The left
   // condition instead checks forward intent, the actual ledge and reachability.
   bool button=side==1&&t>=1.30f&&t<1.50f;
   bool canReach=landingMin-(edge-.15f)<=1.25f*(2*3.2f/4.5f)&&Mathf.Abs(from.max.y-to.max.y)<.01f;
   bool autoRequest=side==0&&q.grounded&&next>=edge-.15f&&canReach;
   if(!q.jumped&&(autoRequest||button)){q.vy=3.2f;q.jumped=true;q.grounded=false;jumpAt=t;}
   q.buttonHeld=button;
   if(q.jumped&&!q.landed){
    q.jumpClock=t-jumpAt;q.vy-=4.5f*dt;float nextY=q.y+q.vy*dt;
    if(q.vy<=0&&next>=landingMin&&next<=landingMax&&q.y>=to.max.y&&nextY<=to.max.y){nextY=to.max.y;q.vy=0;q.landed=true;q.grounded=true;}
    q.y=nextY;
   }
   q.x=next;
  }
  return q;
 }
 void AutomaticJump(){
  for(int i=0;i<2;i++){
   var q=AutomaticJumpSim(i,actionTime);bool moving=actionTime>0&&!(q.landed&&q.x>=2.1f);
   string clip=q.jumped&&!q.landed?"Jump_C_Full":moving?"Walk_A":"Idle_A";
   float clock=clip=="Jump_C_Full"?OneShot(clip,q.jumpClock/(2*3.2f/4.5f)*ClipLength(clip)):actionTime*.75f;
   PlaceActor(i,V(centres[i]+q.x,q.y),clip,clock);
   fills[i].color=moving?(i==0?Teal:Yellow):Hex("273B33");helpLabels[i].color=moving?Color.black:White;
   helpLabels[i].text=i==0?"방향만 유지":"방향";
   values[i].text=actionTime<=0?"입력 대기":q.landed?"다음 발판에 착지":q.jumped?(i==0?"가장자리에서 자동 도약":"버튼 입력으로 점프"):"발판 끝으로 접근";
   if(i==1){modifierButton.color=q.buttonHeld?Yellow:Hex("273B33");modifierLabel.color=q.buttonHeld?Color.black:White;}
   if(i==0){sample.leftState=values[i].text;sample.leftInput=moving?1:0;sample.leftGrounded=q.grounded;sample.leftPassed=q.landed;sample.leftClock=q.jumpClock;sample.leftVerticalVelocity=q.vy;sample.leftModifierHeld=false;}
   else{sample.rightState=values[i].text;sample.rightInput=moving?1:0;sample.rightGrounded=q.grounded;sample.rightPassed=q.landed;sample.rightClock=q.jumpClock;sample.rightVerticalVelocity=q.vy;sample.rightModifierHeld=q.buttonHeld;}
  }
  phase.text="같은 건너기 · 점프를 시작시키는 입력이 다릅니다";
  status.text="접근 → 이륙 → 착지 · 어느 행동을 게임이 이어 주는지 보세요";
  sample.changedVariable="jumpRequestPolicy";sample.rule="forward-plus-collider-edge-and-reachability versus independent timed button replay; explanatory implementation";
 }

 void BuildMap(){
  BareFloorOff();Title(scene==3?"같은 위치에 겹친 길 · 서로 다른 높이":"Navigation (길 찾기) · 지도와 플레이 화면");
  people[0]=Actor("Navigator",route[0],true,2.0f,90);
  for(int i=0;i<route.Length-1;i++){
   var a=route[i];var b=route[i+1];var d=b-a;
   var f=Box("Walkable corridor",(a+b)*.5f+V(0,-.1f),V(Mathf.Abs(d.x)+1.7f,.2f,Mathf.Abs(d.z)+1.7f),scene==3?Hex("367C77"):Hex("34454B"));f.AddComponent<BoxCollider>();
  }
  objective=Asset("chest",route[3],.85f,180);
  worldCue=Line("World destination cue",new[]{route[3]+V(-.6f,1.7f),route[3]+V(0,1.2f),route[3]+V(.6f,1.7f)},Yellow,.09f);
   if(scene==8||scene==9){
    // The spoken bright entrance is a visible object at the actual route goal.
    // Keep it behind the arrival point, so the character remains in front of it.
    objective.SetActive(false);var goal=route[route.Length-1];
    Box("Entrance left jamb",goal+V(-1.0f,1.5f,.5f),V(.22f,3,.4f),Hex("745A37"));
    Box("Entrance right jamb",goal+V(1.0f,1.5f,.5f),V(.22f,3,.4f),Hex("745A37"));
    Box("Entrance lintel",goal+V(0,3,.5f),V(2.2f,.23f,.4f),Hex("745A37"));
    var opening=Box("Bright destination opening",goal+V(0,1.45f,.62f),V(1.8f,2.8f,.08f),Hex("FFE6A3"));
    opening.GetComponent<Renderer>().sharedMaterial=Mat(Hex("FFF0BF"),true);
    Box("Lit entrance threshold",goal+V(0,.035f,-.1f),V(1.8f,.07f,1.3f),Hex("C5A85E"));
    worldCue.GetComponent<LineRenderer>().SetPositions(new[]{goal+V(-.6f,3.75f),goal+V(0,3.35f),goal+V(.6f,3.75f)});
   }
  if(scene==3){
   var backing=RectUI(960,510,1880,620,Color.black);backing.transform.SetAsFirstSibling();
   Box("Upper bridge",V(0,3,0),V(8,.35f,1.3f),Hex("C5A85E"));
   for(int side=0;side<2;side++)Box("Bridge support",V(side==0?-3.5f:3.5f,1.3f,0),V(.4f,2.6f,.4f),Hex("243239"));
   CameraView("Top view",V(-.4f,14,.5f),V(-.4f,0,.5f),3.5f,480,490,790,440);
   CameraView("Side view",V(-.4f,4,-15),V(-.4f,1.5f,0),3.5f,1440,490,790,440);
   Label("위에서 본 두 길",480,240,40,Teal,780,70);Label("옆에서 본 높이",1440,240,40,Yellow,780,70);
   Label("아래 통로",670,760,38,Teal,300,60);Label("위 통로",1250,760,38,Yellow,300,60);
   RectUI(460,760,60,12,Teal);RectUI(1040,760,60,12,Yellow);
  }else{
   mapBack=RectUI(1470,460,550,355,new Color(.02f,.045f,.035f,.85f));
   for(int i=0;i<route.Length-1;i++){
    var a=MapPoint(route[i]);var b=MapPoint(route[i+1]);var box=new Vector4((a.x+b.x)*.5f,(a.y+b.y)*.5f,Mathf.Abs(a.x-b.x)+14,Mathf.Abs(a.y-b.y)+14);var m=RectUI(box.x,box.y,box.z,box.w,Teal);mapLines.Add(m);mapLineRects.Add(box);
   }
   var end=MapPoint(route[3]);mapTarget=RectUI(end.x,end.y,30,30,Yellow);mapMarker=RectUI(0,0,26,26,White);
   mapLabel=Label("현재 위치",1650,240,40,Teal,500,70);
  }
  if(scene==6)hazards[0]=Sphere("Moving visible threat",V(2,1,2),.65f,Red);
 }
 Vector2 MapPoint(Vector3 p){return new Vector2(1470+p.x*39,470-p.z*46);}
 Vector3 RouteAt(float distance){
  float remain=distance;for(int i=0;i<route.Length-1;i++){float d=Vector3.Distance(route[i],route[i+1]);if(remain<=d)return Vector3.Lerp(route[i],route[i+1],remain/d);remain-=d;}return route[route.Length-1];
 }
 void Map(){
  bool fullMap=scene==4&&(progress>.18f&&progress<.31f||progress>.50f&&progress<.63f);
  float d=actionTime*1.4f;
  if(scene==4){
   d=0;float length=Mathf.Max(10,frames/60f);
   for(float t=2;t<now;t+=1f/60){float pAt=t/length;bool open=pAt>.18f&&pAt<.31f||pAt>.50f&&pAt<.63f;if(!open)d+=.7f/60;}
  }
  float RouteLength(){float result=0;for(int i=0;i<route.Length-1;i++)result+=Vector3.Distance(route[i],route[i+1]);return result;}
   float arrivalDistance=RouteLength();
  Vector3 p=RouteAt(Mathf.Min(arrivalDistance,d));people[0].transform.position=p;
  bool moving=now>2&&!fullMap&&d<arrivalDistance&&(scene==4||actionTime<9);
  float walkingTime=scene==4?d/.7f:actionTime;
  Pose(people[0],moving?"Walk_A":"Idle_A",walkingTime);
  var next=RouteAt(Mathf.Min(arrivalDistance,d+.1f));if((next-p).sqrMagnitude>.0001f){var dir=next-p;people[0].transform.rotation=Quaternion.Euler(0,-Mathf.Atan2(dir.z,dir.x)*Mathf.Rad2Deg,0);}
  worldCue.SetActive(scene==8||scene==9||scene==3);
  if(mapBack){
   bool strong=fullMap||(scene==6&&progress>.42f&&progress<.76f);
   mapBack.color=new Color(.025f,.06f,.045f,strong?.94f:.55f);
   float scale=strong?1.35f:.8f;float mx=strong?960:1650,my=strong?520:365;
   mapLabel.text=strong?"전체 지도":"현재 위치";mapLabel.rectTransform.anchoredPosition=new Vector2(mx-960,540-240);
   mapBack.rectTransform.sizeDelta=new Vector2(550*scale,355*scale);mapBack.rectTransform.anchoredPosition=new Vector2(mx-960,540-my);
   for(int k=0;k<mapLines.Count;k++){var r=mapLineRects[k];mapLines[k].rectTransform.anchoredPosition=new Vector2(mx-960+(r.x-1470)*scale,540-my-(r.y-460)*scale);mapLines[k].rectTransform.sizeDelta=new Vector2(r.z*scale,r.w*scale);}
   var xy=MapPoint(p);mapMarker.rectTransform.anchoredPosition=new Vector2(mx-960+(xy.x-1470)*scale,540-my-(xy.y-460)*scale);
   var end=MapPoint(route[3]);mapTarget.rectTransform.anchoredPosition=new Vector2(mx-960+(end.x-1470)*scale,540-my-(end.y-460)*scale);
   if(scene==6&&hazards[0])hazards[0].transform.position=V(4-Mathf.Clamp(now-10,0,14)*.35f,1,2);
  }
  phase.text=fullMap?"지도를 열면 이동을 잠시 멈춥니다":scene==3?"캐릭터가 위 통로 아래를 지나는 순간을 보세요":"움직인 위치가 지도에도 함께 표시됩니다";
  status.text=scene==3?"평면에서 겹친 두 길은 실제로 서로 다른 높이에 있습니다":scene==6?"통로를 읽는 정보와 바로 앞 위험을 읽는 정보":scene==8?"목적지는 지도와 실제 공간의 같은 위치를 가리킵니다":"본 화면의 위치가 바뀌면 지도 표식도 함께 이동합니다";
  sample.leftX=p.x;sample.leftY=p.y;sample.leftZ=p.z;sample.leftClock=walkingTime;sample.rightX=scene==6?hazards[0].transform.position.x:0;sample.leftState=fullMap?"map-open":moving?"traversal":"arrived";sample.changedVariable=scene==3?"cameraProjection":scene==4?"mapMode":scene==6?"mapProminence":"cueLocation";
   sample.routeLength=arrivalDistance;sample.routeDistance=Mathf.Min(arrivalDistance,d);
 }

 void BuildClock(){
  Title(scene==10?"공통 설정 수정 · 다른 모드까지 재검사":"Game Time (게임의 시간) · 계산과 진행 속력");Pair("계산 횟수가 적을 때","계산 횟수가 많을 때");
  if(scene==6||scene==10){
   Actors();for(int i=0;i<2;i++)Grid(centres[i]);
   for(int i=0;i<2;i++){hazards[i]=Sphere("AI decision projectile "+i,V(centres[i]-1,1),.35f,i==0?Teal:Yellow);fills[i]=RectUI(i==0?480:1440,660,570,28,i==0?Teal:Yellow);}
   if(scene==10)for(int i=0;i<2;i++){
    peers[i]=Actor("Second mode under same policy "+i,V(centres[i]+1.5f,0,0),true,2.0f,0);
    peerHazards[i]=Sphere("Second mode decision projectile "+i,V(centres[i]+1.7f,1),.28f,i==0?Teal:Yellow);
    people[i].transform.localScale=Vector3.one*.82f;
    Label("모드 A        모드 B",i==0?480:1440,315,44,White,720,65);fills[i].gameObject.SetActive(false);
   }
  }else{
   BareFloorOff();
   camera.transform.position=V(0,3,-17);camera.transform.LookAt(V(0,3,0));
   for(int side=0;side<2;side++){
    for(int x=0;x<=6;x++)Line("Puzzle grid column",new[]{V(centres[side]-2+x*.67f,1.6f),V(centres[side]-2+x*.67f,5.2f)},Hex("394B43"),.025f);
    for(int y=0;y<=6;y++)Line("Puzzle grid row",new[]{V(centres[side]-2,1.6f+y*.6f),V(centres[side]+2,1.6f+y*.6f)},Hex("394B43"),.025f);
    for(int n=0;n<2;n++)pieces[side,n]=Sphere("Falling game token "+side+"_"+n,V(centres[side],4.6f+n*.62f),.58f,n==0?Teal:Yellow);
    Box("Puzzle support",V(centres[side],1.4f),V(4.3f,.3f,.9f),Hex("34454B"));
    fills[side]=RectUI(side==0?480:1440,735,540,24,side==0?Teal:Yellow);
    values[side].rectTransform.anchoredPosition=new Vector2((side==0?480:1440)-960,540-790);
   }
  }
  if(scene==12||scene==13){captions[0].text="성긴 화면 표시";captions[1].text="촘촘한 화면 표시";}
  if(scene==7){captions[0].text="같은 저장 · 같은 입력";captions[1].text="처음엔 다른 저장 → 조건 통일";}
  if(scene==10){captions[0].text="공통 설정을 변경";captions[1].text="해당 모드만 변경";}
  if(scene==6){captions[0].text="기준 기기의 상태";captions[1].text="비교 기기의 상태";}
 }
 void Clock(){
  float restartAt=Mathf.Max(10,frames/60f)*.52f;bool retest=scene==7&&now>=restartAt;
  float t=retest?Mathf.Clamp(now-restartAt,0,9):actionTime;
  bool fixedClock=scene==12||scene==13||scene==11;
  for(int i=0;i<2;i++){
   float hz=i==0?30:60;
   int updates=Mathf.FloorToInt(t*hz);
   float gameT=updates*(fixedClock?1/hz:1/30f);
   if(scene==7)gameT=t+(i==1&&!retest?1:0);
   if(scene==6)gameT=t*(i==0?1:1.35f); // Illustrative differing readings, not a diagnosis of historical hardware.
   if(scene==5&&i==1)gameT=t; // Correct fall rate while the coupled timeout below remains wrong.
   float timeoutClock=scene==5&&i==1?t*2:gameT;
   float remaining=Mathf.Clamp01(1-timeoutClock/8);
   fills[i].rectTransform.sizeDelta=new Vector2(540*remaining,24);
   if(people[i]){
    if(scene==6){PlaceActor(i,V(centres[i]-1),"Idle_A",t);hazards[i].SetActive(false);values[i].text="남은 허기 게이지 "+Mathf.RoundToInt(remaining*100)+"%";}
    else{
     float clip=ClipLength("Fight_Punch_A");float cooldown=clip+.6f;float within=Mathf.Repeat(t,cooldown);
     PlaceActor(i,V(centres[i]-1.6f),within<clip?"Fight_Punch_A":"Idle_A",OneShot("Fight_Punch_A",within));
     hazards[i].transform.position=V(centres[i]-1.3f+Mathf.Min(1.2f,within),1.1f);
     float peerCooldown=i==0?cooldown:clip+1.5f;float otherWithin=Mathf.Repeat(t,peerCooldown);
     Pose(peers[i],otherWithin<clip?"Fight_Punch_A":"Idle_A",OneShot("Fight_Punch_A",otherWithin));
     peerHazards[i].transform.position=V(centres[i]+1.7f+Mathf.Min(.7f,otherWithin),1.1f);
     values[i].text="A 결정 "+Mathf.FloorToInt(t/cooldown)+"  ·  B 결정 "+Mathf.FloorToInt(t/peerCooldown);
    }
   }else{
    float x=centres[i]+(t>1&&t<2.2f?.67f:t>=2.2f?1.34f:0);
    float y=Mathf.Max(1.84f,4.6f-gameT*.4f);
    for(int n=0;n<2;n++)pieces[i,n].transform.position=V(x,y+n*.62f);
    values[i].text=(y<1.85f?"바닥 도착":"낙하 중")+" · 시간 "+Mathf.RoundToInt(remaining*100)+"%";
   }
   if(i==0){sample.leftClock=gameT;sample.leftY=pieces[0,0]?pieces[0,0].transform.position.y:remaining;sample.leftState=values[0].text;}else{sample.rightClock=gameT;sample.rightY=pieces[1,0]?pieces[1,0].transform.position.y:remaining;sample.rightState=values[1].text;}
  }
  phase.text=scene==7?(retest?"같은 저장 상태로 다시 시작 · 같은 입력 재생":"첫 시험: 서로 다른 저장 상태에서 시작"):scene==10?"수정할 대상은 A · B의 동작도 함께 확인":"같은 시작 상태  +  같은 입력 기록  +  같은 실제 경과 시간";
  if(scene==7){captions[0].text="기준 저장 · 같은 입력";captions[1].text=retest?"같은 저장 · 같은 입력":"다른 저장 · 같은 입력";}
  status.text=scene==10?"A만 바꾸려던 설정이 B에도 적용되는지 함께 재검사합니다":fixedClock?"표시 횟수가 달라도 게임 상태의 시계는 같습니다":scene==7?"저장 상태부터 맞춘 뒤 차이가 남는지 다시 확인합니다":scene==5?"낙하 하나를 고쳐도 연결된 제한 시간은 어긋날 수 있습니다":"틱마다 같은 양을 더하면 처리 횟수가 게임 진행까지 바꿉니다";
  sample.changedVariable=fixedClock?"renderSamplingRate":scene==7?"initialState":scene==10?"configurationScope":"updateRate";
  sample.rule="deterministic illustrative clock model, not historical hardware telemetry";
  if(scene==6){phase.text="같은 시작 게이지 · 같은 시간이 지난 뒤 비교";status.text="최종 기기에서도 같은 상태가 남는지 확인합니다";sample.rule="synthetic paired state readings; historical discrepancy cause is not modeled or diagnosed";sample.changedVariable="testDeviceStateReading";}
 }

 void BuildStick(){
  if(scene==4){BuildRunRequests();return;}
  Title("Flick Input (플릭 입력) · 방향, 크기, 시간");Pair("기준 입력","같은 종점 · 다른 과정");Actors();if(scene!=7)for(int i=0;i<2;i++)Grid(centres[i]);
  for(int i=0;i<2;i++){
   float x=i==0?480:1440;
   // One input-space circle and point; no unrelated world-space ring near the feet.
   captions[i].rectTransform.anchoredPosition=new Vector2(x-960,540-240);
   if(scene==8&&i==0){
    RectUI(x,325,140,84,Grey);stickDots[i]=RectUI(x,325,128,72,Hex("1B2A20"));helpLabels[0]=Label("해제",x,325,40,White,126,68);
   }else{
    RectUI(x,325,110,4,Grey);RectUI(x,325,4,110,Grey);
    UiRing(x,325,55,i==0?Teal:Yellow);UiRing(x,325,44,Hex("485A50"));
    stickDots[i]=RectUI(x,325,24,24,i==0?Teal:Yellow);
   }
  }
  if(scene==2){captions[0].text="작은 기울기";captions[1].text="큰 기울기";}
  if(scene==3){captions[0].text="천천히 끝까지";captions[1].text="빠르게 끝까지";}
   if(scene==6){captions[0].text="짧은 플릭 판정 구간";captions[1].text="긴 플릭 판정 구간";BuildAttackWindowStudy();}
  if(scene==8){captions[0].text="눌림/해제 · 버튼 입력";captions[1].text="방향과 크기 · 연속 입력";}
  if(scene==5||scene==9){captions[0].text="작은 기울기 · 정밀 이동";captions[1].text="빠른 요청 · 대시";}
  if(scene==7){
   captions[0].text="늦은 요청";captions[1].text="탄이 닿기 전 요청";
   // The same high viewpoint for both conditions separates the projectile's
   // actual z=0 trajectory from the actor's actual positive-z dodge.
   BareFloorOff();camera.orthographicSize=5.8f;camera.transform.position=V(0,15,-8);camera.transform.LookAt(V(0,1.4f,.45f));
   for(int i=0;i<2;i++){
    Box("Dodge observation floor "+i,V(centres[i],-.1f,.55f),V(6,.2f,3.4f),Hex("34454B"));
    Line("Actual projectile trajectory "+i,new[]{V(centres[i]+2,1,0),V(centres[i]-1.15f,1,0)},Red,.055f);
    actualDodgeTrails[i]=Line("Actual accumulated dodge displacement "+i,new[]{V(centres[i],.035f,0),V(centres[i],.035f,0)},i==0?Teal:Yellow,.09f);
    hazards[i]=Sphere("Incoming projectile "+i,V(centres[i]+2,1),.42f,Red);
   }
  }
 }
 struct StickState {public Vector2 input;public float x,z,hitAt;public bool dash,hit;}
 StickState StickSim(int i,float total){
  var q=new StickState();float prev=0;float first=-1;const float dt=1f/120;
  for(float t=0;t<total;t+=dt){
   float rise=scene==3?(i==0?2.0f:.25f):.65f;
   float m=Ramp(.4f,.4f+rise,t);
   if(scene==2)m=t<2?Mathf.Min(.5f,m):Mathf.Lerp(.5f,i==0?.28f:.9f,Ramp(2,3,t));
   if(scene==8)m=i==0?(t>.8f?1:0):Ramp(.4f,2.0f,t);
   if(scene==7)m=Ramp(i==0?2.6f:.65f,i==0?2.9f:.9f,t);
   if(scene==5||scene==9)m=i==0?Ramp(.4f,1.6f,t)*.35f:Ramp(.4f,.65f,t);
   if(prev<=.05f&&m>.05f)first=t;
   if(prev<.8f&&m>=.8f){float window=scene==6?(i==0?.25f:.9f):.6f;q.dash=first>=0&&t-first<window;}
   float angle=scene==2?Mathf.Lerp(-.7f,.7f,Ramp(1,2,t)):0;
   if(scene==2||scene==8||((scene==5||scene==9)&&i==0))q.dash=false;
   q.input=(scene==7?Vector2.up:new Vector2(Mathf.Cos(angle),Mathf.Sin(angle)))*m;
   float velocity=q.dash?1.05f:m*.42f;
   if(scene==7)q.z=Mathf.Min(1.1f,q.z+velocity*dt);else {q.x=Mathf.Min(4.0f,q.x+velocity*Mathf.Cos(angle)*dt);q.z+=velocity*Mathf.Sin(angle)*dt;}
   if(scene==7&&Mathf.Abs(2-t*.9f)<.3f&&q.z<.45f){q.hit=true;q.hitAt=t;}
   prev=m;
  }
  return q;
 }
 void Stick(){
  if(scene==4){RunRequests();return;}
   if(scene==6){
    bool attackStudy=now>=AttackStudyStart;
    SetAttackStudyVisible(attackStudy);
    if(attackStudy){AttackWindowStudy();return;}
    captions[0].text="짧은 플릭 판정 구간";captions[1].text="긴 플릭 판정 구간";
    captions[0].fontSize=captions[1].fontSize=40;
    sample.leftAttackPressed=sample.rightAttackPressed=false;
    sample.demonstrationPhase="generic-movement-window";
    sample.rule="Illustrative movement decision window; not Smash Ultimate stick sensitivity";
   }
  for(int i=0;i<2;i++){
   var q=StickSim(i,actionTime);var pos=V(centres[i]-2+q.x,0,q.z);
   if(scene==7)pos=V(centres[i],0,q.z);
   bool moving=actionTime>0&&actionTime<9&&q.input.magnitude>.01f&&(scene==7?q.z<1.1f:q.x<4);
   PlaceActor(i,pos,moving?(q.dash?"Runing_A":"Walk_A"):"Idle_A",actionTime*(q.dash?1:.7f));
   people[i].transform.rotation=Quaternion.Euler(0,scene==7?-90:-Mathf.Atan2(q.input.y,q.input.x)*Mathf.Rad2Deg,0);arrows[i].transform.rotation=people[i].transform.rotation;
   float px=i==0?480:1440;
   if(scene==8&&i==0){stickDots[i].color=q.input.magnitude>.01f?Teal:Hex("1B2A20");helpLabels[0].text=q.input.magnitude>.01f?"누름":"해제";helpLabels[0].color=q.input.magnitude>.01f?Color.black:White;}
   else stickDots[i].rectTransform.anchoredPosition=new Vector2(px-960+q.input.x*55,540-325+q.input.y*55);
   values[i].text=scene==7?(q.hit?"접촉 발생":q.z>=.45f?(actionTime>2.6f?"회피 성공":"탄의 경로에서 벗어남"):q.input.magnitude>.01f?"회피 이동":"입력 대기"):q.input.magnitude<.01f?"입력 대기":(q.dash?"빠르게 밀기 → 대시":"천천히 밀기 → 걷기");
   if(scene==2)values[i].text=q.input.magnitude<.01f?"중심 · 대기":q.input.magnitude>.6f?"크게 기울여 빠르게 걷기":"작게 기울여 천천히 걷기";
   if(scene==8)values[i].text=i==0?"버튼으로 이동 요청":"기울기로 이동량 조절";
   if(scene==6)values[i].text=q.input.magnitude<.01f?"입력 대기":q.dash?"플릭 판정 → 대시":"일반 판정 → 걷기";
   if(scene==5||scene==9)values[i].text=i==0?"작은 기울기 → 정밀 이동":"빠른 요청 → 대시";
   if(scene!=7&&q.x>=4)values[i].text=q.dash?"대시로 이동 완료":"걷기로 이동 완료";
   else if(scene!=7&&actionTime>=9)values[i].text=q.dash?"대시로 이동한 위치":"걷기로 이동한 위치";
   if(hazards[i]){hazards[i].transform.position=V(centres[i]+2-actionTime*.9f,1,0);hazards[i].SetActive(actionTime<3.5f);}
   if(actualDodgeTrails[i]){actualDodgeTrails[i].SetActive(q.z>.01f);actualDodgeTrails[i].GetComponent<LineRenderer>().SetPositions(new[]{V(centres[i],.035f,0),V(centres[i],.035f,q.z)});}
   if(i==0){sample.leftInput=q.input.magnitude;sample.leftPassed=q.dash;sample.leftHit=q.hit;sample.leftState=values[i].text;}else{sample.rightInput=q.input.magnitude;sample.rightPassed=q.dash;sample.rightHit=q.hit;sample.rightState=values[i].text;}
  }
  phase.text=scene==2?"점을 기울인 방향과 크기에 맞춰 움직입니다":scene==6?"같은 손동작 · 플릭 판정 구간만 변경":scene==7?"같은 탄도 · 회피 입력 시점만 변경":scene==8?"버튼은 누름과 해제 · 스틱은 방향과 크기":scene==5||scene==9?"작은 기울기와 빠른 요청을 서로 구분":"스틱을 끝까지 미는 데 걸린 시간을 비교하세요";
  status.text=scene==2?"방향은 진행 방향에, 기울기 크기는 이동량에 연결됩니다":scene==6?"같은 손동작도 판정 구간에 따라 다른 행동이 나옵니다":scene==7?"탄과 몸의 위치, 입력을 받은 시점을 함께 보세요":scene==8?"필요한 조작의 정밀함에 맞춰 입력 방식을 선택하세요":scene==5||scene==9?"입력의 크기와 변화 시간이 서로 다른 움직임을 만듭니다":"끝 위치가 같아도, 빨리 밀면 다른 행동이 나옵니다";
  sample.changedVariable=scene==2?"inputMagnitude":scene==6?"flickDecisionWindow":scene==7?"flickTime":scene==5?"inputProfile":"inputRiseTime";
 }

  void BuildAttackWindowStudy(){
   for(int i=0;i<2;i++){
    float px=i==0?480:1440;Color color=i==0?Teal:Yellow;
    attackButtons[i]=RectUI(px+180,325,150,72,Hex("273B33"));
    attackButtonLabels[i]=Label("공격",px+180,325,38,White,140,68);
    attackWindowBacks[i]=RectUI(px,699,540,22,Hex("273B33"));
    attackWindows[i]=RectUI(px,699,1,22,color);
    attackCursors[i]=RectUI(px-270,699,5,45,White);
    attackWindowLabels[i]=Label("스매시 공격 인정 구간",px,659,32,color,710,50);
    attackTargets[i]=Box("Attack classification target "+i,V(centres[i]+.75f,1),V(.35f,1.8f,.5f),Hex("485C55"));
   }
   SetAttackStudyVisible(false);
  }
  void SetAttackStudyVisible(bool visible){
   for(int i=0;i<2;i++){
    attackButtons[i].gameObject.SetActive(visible);attackButtonLabels[i].gameObject.SetActive(visible);
    attackWindowBacks[i].gameObject.SetActive(visible);attackWindows[i].gameObject.SetActive(visible);
    attackCursors[i].gameObject.SetActive(visible);attackWindowLabels[i].gameObject.SetActive(visible);attackTargets[i].SetActive(visible);
    marks[i].SetActive(!visible);arrows[i].SetActive(!visible);
   }
  }
  void AttackWindowStudy(){
   // The retail setting changes the attack-after-flick window, not dash speed.
   // Show this as a separate input model with an expanded timeline. The installed
   // native punch clips illustrate the two classifications, not retail animations.
   float t=now-AttackStudyStart;
   float timelineFrame=Mathf.Max(0,(t-AttackFlickAt)*60/AttackTimelineScale);
   float attackAt=AttackFlickAt+AttackInputDelayFrames/60*AttackTimelineScale;
   bool attack=t>=attackAt;float magnitude=Ramp(AttackFlickAt-.15f,AttackFlickAt,t);
   for(int i=0;i<2;i++){
    float px=i==0?480:1440,window=i==0?5:7;Color color=i==0?Teal:Yellow;
    bool smash=AttackInputDelayFrames<=window;
    captions[i].text=i==0?"스틱 민감도 낮음 · 짧은 판정창":"스틱 민감도 높음 · 긴 판정창";
    captions[i].fontSize=34;
    string attackClip=smash?"Fight_Punch_C":"Fight_Punch_A";
    float elapsed=Mathf.Max(0,t-attackAt),clipLength=ClipLength(attackClip);
    bool playing=attack&&elapsed<clipLength;
    PlaceActor(i,V(centres[i]-.65f),playing?attackClip:"Idle_A",playing?OneShot(attackClip,elapsed):0);
    people[i].transform.rotation=Quaternion.identity;
    stickDots[i].rectTransform.anchoredPosition=new Vector2(px-960+magnitude*55,540-325);
    float width=540*window/8;
    attackWindows[i].rectTransform.sizeDelta=new Vector2(width,22);
    attackWindows[i].rectTransform.anchoredPosition=new Vector2(px-960-270+width*.5f,540-699);
    attackWindows[i].color=timelineFrame<=window?color:Hex("48564D");
    attackCursors[i].rectTransform.anchoredPosition=new Vector2(px-960-270+540*Mathf.Clamp01(timelineFrame/8),540-699);
    bool buttonHeld=attack&&elapsed<AttackTimelineScale/60;
    attackButtons[i].color=buttonHeld?color:Hex("273B33");attackButtonLabels[i].color=buttonHeld?Color.black:White;
    values[i].text=attack?(smash?"판정창 안의 공격 → 스매시 공격":"판정창 지난 공격 → 일반 공격"):t<AttackFlickAt?"같은 빠른 기울임을 준비":"같은 시점의 공격 버튼을 기다림";
    Tint(attackTargets[i],attack?(smash?Yellow:Teal):Hex("485C55"));
    if(i==0){sample.leftInput=magnitude;sample.leftClock=timelineFrame;sample.leftAttackPressed=buttonHeld;sample.leftDecisionWindowFrames=window;sample.leftPassed=attack&&smash;sample.leftState=values[i].text;}
    else{sample.rightInput=magnitude;sample.rightClock=timelineFrame;sample.rightAttackPressed=buttonHeld;sample.rightDecisionWindowFrames=window;sample.rightPassed=attack&&smash;sample.rightState=values[i].text;}
   }
   phase.text="빠른 기울임 → 같은 시점에 공격 · 입력 간격 20배 확대";
   status.text="설정이 바꾸는 것은 공격 인정 구간 · 걷기와 대시는 따로 시험합니다";
   sample.attackAfterFlickFrames=AttackInputDelayFrames;sample.demonstrationPhase="attack-after-flick-window";
   sample.changedVariable="attackDecisionWindow";sample.rule="Explanatory forward-smash window model: 5 versus 7 logical frames, same attack at frame 6, input timeline expanded 20x; native clips are illustrative, no retail input recording";
  }

 void BuildRunRequests(){
  Title("달리기를 요청하는 입력");Pair("같은 방향을 두 번","방향 + 전용 버튼");Actors();for(int i=0;i<2;i++)Grid(centres[i]);
  for(int i=0;i<2;i++){
   float px=i==0?480:1320;fills[i]=RectUI(px,325,i==0?350:190,62,Hex("273B33"));
   helpLabels[i]=Label(i==0?"해제":"방향",px,325,40,White,i==0?330:180,60);
  }
  modifierButton=RectUI(1540,325,190,62,Hex("273B33"));modifierLabel=Label("대시",1540,325,40,White,180,60);
 }
 struct RunRequestState {public float x,lastPress;public int taps;public bool directionHeld,modifierHeld,dash;}
 RunRequestState RunRequestSim(int side,float total){
  var q=new RunRequestState{lastPress=-10};const float dt=1f/120;bool previous=false;
  for(float t=0;t<total;t+=dt){
   bool direction=side==0?((t>=.5f&&t<.7f)||t>=1.15f):t>=.5f;
   bool modifier=side==1&&t>=1.15f;
   if(direction&&!previous){q.taps++;if(side==0&&q.taps>=2&&t-q.lastPress<.8f)q.dash=true;q.lastPress=t;}
   if(side==1)q.dash=direction&&modifier;
   q.directionHeld=direction;q.modifierHeld=modifier;
   if(direction)q.x=Mathf.Min(4,q.x+(q.dash?1.05f:.42f)*dt);
   previous=direction;
  }
  return q;
 }
 void RunRequests(){
  for(int i=0;i<2;i++){
   var q=RunRequestSim(i,actionTime);bool moving=q.directionHeld&&q.x<4;
   PlaceActor(i,V(centres[i]-2+q.x),moving?(q.dash?"Runing_A":"Walk_A"):"Idle_A",actionTime*(q.dash?1:.7f));
   fills[i].color=q.directionHeld?(i==0?Teal:Yellow):Hex("273B33");helpLabels[i].color=q.directionHeld?Color.black:White;
   if(i==0)helpLabels[i].text=q.directionHeld?(q.taps==1?"첫 누름":"두 번째 누름"):"해제";
   if(i==1){modifierButton.color=q.modifierHeld?Yellow:Hex("273B33");modifierLabel.color=q.modifierHeld?Color.black:White;}
   values[i].text=q.x>=4?"이동 완료":q.dash?(i==0?"두 번 누르기 → 대시":"방향과 버튼 함께 → 대시"):q.directionHeld?"방향 입력 → 걷기":q.taps>0?"방향을 놓고 다시 누르기":"입력 대기";
   if(i==0){sample.leftState=values[i].text;sample.leftInput=q.directionHeld?1:0;sample.leftTapCount=q.taps;sample.leftModifierHeld=q.modifierHeld;sample.leftPassed=q.dash;}
   else{sample.rightState=values[i].text;sample.rightInput=q.directionHeld?1:0;sample.rightTapCount=q.taps;sample.rightModifierHeld=q.modifierHeld;sample.rightPassed=q.dash;}
  }
  phase.text="입력 순서와 버튼 조합을 비교합니다";status.text="같은 빠른 이동도 서로 다른 입력 약속으로 요청합니다";
  sample.changedVariable="runRequestProtocol";sample.rule="double direction rising edges within an illustrative window versus direction plus modifier; not commercial input telemetry";
 }

 void BuildTraining(){
  BareFloorOff();Title("Tutorial (튜토리얼) · 읽기에서 성공까지");Pair("입력만 확인하는 연습","같은 입력으로 목표를 통과");
  camera.orthographicSize=5.8f;camera.transform.LookAt(V(0,1.6f,0));Actors();
  for(int i=0;i<2;i++){
   var floor=Box("Training floor "+i,V(centres[i],-.1f),V(6,.2f,2.5f),Hex("34454B"));floor.AddComponent<BoxCollider>();
   var obstacle=Box("Actual jump obstacle "+i,V(centres[i]+.7f,.4f),V(1.1f,.8f,2.0f),Hex("485C55"));support[i]=obstacle.AddComponent<BoxCollider>();
   if((scene==4||scene==10)&&i==0){obstacle.SetActive(false);}
   objective=Asset("crystal",V(centres[i]+2.3f,.03f),.7f);
   if((scene==4||scene==10)&&i==0)objective.SetActive(false);
   hazards[i]=Sphere("Success contact region "+i,V(centres[i]+2.3f,.7f),.25f,Green);
   fills[i]=RectUI(i==0?480:1440,721,450,52,Hex("273B33"));
   helpLabels[i]=Label(scene==3&&i==0?"이동 · 점프 · 상호작용":"점프",i==0?480:1440,721,40,White,430,50);
   values[i].rectTransform.anchoredPosition=new Vector2((i==0?480:1440)-960,540-790);
  }
  if(scene==3){captions[0].text="처음에 모두 읽기";captions[1].text="필요한 행동 옆 안내";}
  if(scene==5){captions[0].text="장애물과 멀리 떨어진 안내";captions[1].text="벽 앞에서 읽고 바로 실행";}
  if(scene==6){captions[0].text="먼저 보는 자동 시범";captions[1].text="직접 시도 · 실패 뒤 재시도";}
  if(scene==9){captions[0].text="강제 안내 대기";captions[1].text="필요할 때 안내 · 다시 시도";}
 }
 struct JumpState {public float x,y,vy,jumpClock;public bool jumped,blocked,success,landed;}
 JumpState JumpSim(int side,float total){
  var q=new JumpState{x=-2,y=0};const float dt=1f/120;
  float jumpAt=2.05f;
  if(scene==6&&side==1)jumpAt=.75f;
  if(scene==9&&side==0)jumpAt=5.05f;
  float speed=.8f;
  bool resetDone=false;
  for(float t=0;t<total;t+=dt){
   if(scene==9&&side==0&&t<3)continue;
   if(scene==6&&side==1&&t>=3&&!resetDone){q.x=-2;q.y=0;q.vy=0;q.blocked=false;q.jumped=false;jumpAt=5.05f;resetDone=true;}
   if(!q.jumped&&t>=jumpAt){q.vy=3.6f;q.jumped=true;}
   if(q.jumped)q.jumpClock=t-jumpAt;
   q.vy-=4.2f*dt;float y=Mathf.Max(0,q.y+q.vy*dt);float next=q.x+speed*dt;q.blocked=false;
   if(support[side].gameObject.activeSelf){
    var b=support[side].bounds;float lo=b.min.x-centres[side]-.2f,hi=b.max.x-centres[side]+.2f;
    if(next>=lo&&next<=hi){
     // Sweep the feet through the top plane before checking the side wall.
     // No tolerance band may let the feet sink through and become trapped inside.
     if(q.y>=b.max.y-.0001f&&q.vy<=0&&y<=b.max.y){y=b.max.y;q.vy=0;q.landed=true;}
     else if(y<b.max.y){next=q.x;q.blocked=true;}
    }
   }
   if(y<=0){q.vy=0;if(q.jumped)q.landed=true;}
   q.x=next;q.y=y;q.success=q.x>=2.0f;
   if(q.success)break;
  }
  return q;
 }
 void Training(){
  for(int i=0;i<2;i++){
   var q=JumpSim(i,actionTime);
   string clip=actionTime<=0||q.success||q.blocked?"Idle_A":Mathf.Abs(q.vy)>.01f?(q.jumpClock>1.75f?"Jump_C_InAir":"Jump_C_Full"):"Walk_A";
   float poseTime=clip=="Jump_C_Full"?OneShot(clip,q.jumpClock/1.72f*ClipLength(clip)):actionTime*.7f;
   PlaceActor(i,V(centres[i]+q.x,q.y),clip,poseTime);
   fills[i].color=q.jumped?Hex("3C6D57"):Hex("273B33");
    if(scene==3||scene==5){
     // Event-local timing: lengthening narration must not keep the early manual
     // visible all the way through the obstacle, erasing the demonstrated change.
     bool visible=i==0?now<2.5f:q.x>=-1.1f&&!q.success;
     fills[i].gameObject.SetActive(visible);helpLabels[i].gameObject.SetActive(visible);
     if(i==0)sample.leftInstructionVisible=visible;else sample.rightInstructionVisible=visible;
    }
   if(scene==9){bool visible=i==0?progress<.5f:q.blocked;fills[i].gameObject.SetActive(visible);helpLabels[i].gameObject.SetActive(visible);}
   hazards[i].SetActive(q.success&&!((scene==4||scene==10)&&i==0));
   values[i].text=q.success?"목표 지점 도착":q.blocked?"막힌 이유를 보고 재시도":q.jumped?"입력 → 점프 → 착지":"장애물 앞에서 준비";
   if((scene==4||scene==10)&&i==0)values[i].text=q.jumped?"버튼 입력 확인":"입력 대기";
   if(i==0){sample.leftPassed=q.success;sample.leftGrounded=Mathf.Abs(q.vy)<.001f;sample.leftVerticalVelocity=q.vy;sample.leftState=values[i].text;}else{sample.rightPassed=q.success;sample.rightGrounded=Mathf.Abs(q.vy)<.001f;sample.rightVerticalVelocity=q.vy;sample.rightState=values[i].text;}
  }
  phase.text="읽기  →  직접 행동  →  눈에 보이는 결과";
   status.text=scene==6?"시범을 본 뒤에도 직접 타이밍을 맞출 기회가 필요합니다":scene==9?"실패는 가까이서 다시 · 이미 알면 바로 진행":scene==3||scene==5?"같은 이동과 점프 · 안내가 나오는 시점만 비교합니다":"발판과 목표가 방금 배운 조작을 쓸 이유가 됩니다";
  sample.changedVariable=scene==4||scene==10?"practiceGoal":scene==6?"controlSource":scene==9?"helpPolicy":"instructionTiming";
 }
 public override void Apply(float t){
  now=t;float length=Mathf.Max(10,frames/60f);progress=Mathf.Clamp01(t/length);
  // One normal-speed action with setup and a readable result, never a filler loop.
  actionTime=Mathf.Clamp(t-2,0,9);
  if(episode==8&&scene==12)actionTime=Mathf.Clamp(t-2,0,23.99f)%8;
  sample.seconds=t;
  switch(episode){case 7:Speed();break;case 8:Ledge();break;case 9:Map();break;case 10:Clock();break;case 11:Stick();break;case 12:Training();break;}
 }
}
}
