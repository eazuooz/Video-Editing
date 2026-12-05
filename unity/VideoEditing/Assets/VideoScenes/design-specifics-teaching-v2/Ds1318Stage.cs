using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;

namespace Yamyam.DesignSpecificsV2 {
// Executable teaching models, not measurements of any commercial game's internals.
public sealed class Ds1318Stage : DsLessonStage {
 const string BombPath=Library+"077-free-stylized-explosives-aaa/Generated/Prefabs/Bomb1_c927c67cb608.prefab";
 const string SwordPath=Library+"080-free-medieval-weapons-small-low-poly-pack/Generated/Prefabs/Sword_1_A_0b109e96ef50.prefab";
 const string KeyPath=Library+"032-cute-dungeon-megapack/Dungeon Megapack/Prefabs/Other/Key_1_1.prefab";
 readonly Dictionary<string,GameObject> objects=new Dictionary<string,GameObject>();
 readonly Dictionary<string,Text> labels=new Dictionary<string,Text>();
 readonly Dictionary<string,Image> rectangles=new Dictionary<string,Image>();
 readonly List<LineRenderer> traces=new List<LineRenderer>();
 readonly Dictionary<string,Transform[]> doorLeaves=new Dictionary<string,Transform[]>();
 readonly Dictionary<string,Quaternion[]> doorClosed=new Dictionary<string,Quaternion[]>();
 Vector3 cameraStart;Quaternion cameraRotation;Ds1318KeyholeMask keyhole;
 int[] rarePrefix;const int RareTrials=1000000;
 float now;string phase,command,outcome;float[] values=Array.Empty<float>();
 [Serializable] sealed class FrameData {public string episode,cut,phase,command,outcome,model;public float time;public float[] values;public PointData[] objects;}
 [Serializable] sealed class PointData {public string id;public Vector3 position;public Quaternion rotation;public bool active;}
 [Serializable] sealed class SaveData {public bool hasKey,doorOpen,rewardCommitted;public int reward;public uint rngState;}
 struct Rng {public uint state;public Rng(uint seed){state=seed;}public uint Next(){state=unchecked(state*1664525u+1013904223u);return state;}public float Unit(){return (Next()>>8)*(1f/16777216f);}}
 public override string TelemetryJson(){return JsonUtility.ToJson(new FrameData{episode=slug,cut=cutId,time=now,phase=phase,command=command,outcome=outcome,model="independent executable teaching model; not commercial-game measurements",values=values,objects=objects.Select(p=>new PointData{id=p.Key,position=p.Value.transform.position,rotation=p.Value.transform.rotation,active=p.Value.activeSelf}).ToArray()});}
 void Record(string p,string c,string result,params float[] v){phase=p;command=c;outcome=result;values=v;labels["phase"].text=p;}
 GameObject Add(string k,GameObject g){objects[k]=g;return g;}
 GameObject ActorAt(string k,float x,float z=0,bool alt=false){return Add(k,Actor(k,new Vector3(x,0,z),alt,2.6f,x>0?180:0));}
 readonly Dictionary<string,string> additionalAssets=new Dictionary<string,string>{{"coin",Library+"032-cute-dungeon-megapack/Dungeon Megapack/Prefabs/Other/Coin_1.prefab"},{"key",KeyPath},{"floor",Library+"032-cute-dungeon-megapack/Dungeon Megapack/Prefabs/Furniture/Floor_1_1A.prefab"}};
 void FitLongestEdge(GameObject model,float span){var rs=model.GetComponentsInChildren<Renderer>(true);var b=rs[0].bounds;foreach(var r in rs)b.Encapsulate(r.bounds);model.transform.localScale*=span/Mathf.Max(.001f,Mathf.Max(b.size.x,Mathf.Max(b.size.y,b.size.z)));}
 GameObject Prop(string k,string asset,float x,float y,float z,float h=1){var model=Add(k,additionalAssets.TryGetValue(asset,out var path)?AssetAt(path,new Vector3(x,y,z),h):Asset(asset,new Vector3(x,y,z),h));if(asset=="coin"){FitLongestEdge(model,h);model.transform.rotation=Quaternion.Euler(-65,0,0);model.transform.position+=Vector3.up*(h*.5f);}return model;}
 GameObject Extra(string k,string path,Vector3 p,float h){return Add(k,AssetAt(path,p,h));}
 GameObject Cube(string k,Vector3 p,Vector3 size,Color color){return Add(k,Box(k,p,size,color));}
 GameObject Orb(string k,Vector3 p,float size,Color color){return Add(k,Sphere(k,p,size,color));}
 void TextAt(string k,string text,float x,float y,int size=40,Color? color=null,float width=820,float height=70){labels[k]=Label(text,x,y,size,color,width,height);}
 void PairTitles(string a,string b){TextAt("left",a,480,200,42,Teal,840);TextAt("right",b,1440,200,42,Yellow,840);}
 void Divider(){Line("comparison separation",new[]{new Vector3(0,0,-2),new Vector3(0,3.8f,-2)},Grey,.025f);}
 void Status(string a,string b){labels["leftState"].text=a;labels["rightState"].text=b;}
 void Move(string k,Vector3 p){objects[k].transform.position=p;}
 void Visible(string k,bool visible){objects[k].SetActive(visible);}
 void Idle(string k,float t){Pose(objects[k],"Idle_A",t);}
 static float Ease(float x){x=Mathf.Clamp01(x);return x*x*(3-2*x);}
 static float Between(float t,float a,float b){return Mathf.Clamp01((t-a)/(b-a));}
 static bool Hit(Vector3 p,Vector3 target,float radius=.48f){return (p-target).sqrMagnitude<radius*radius;}
 public override void Build(){
  cameraStart=camera.transform.position;cameraRotation=camera.transform.rotation;
  TextAt("phase","",960,280,40,White,1750);TextAt("leftState","",480,820,40,White,870,110);TextAt("rightState","",1440,820,40,White,870,110);
  switch(slug){case "DS13":BuildRandom();break;case "DS14":BuildHandicap();break;case "DS15":BuildBalance();break;case "DS16":BuildPatch();break;case "DS17":BuildTransition();break;case "DS18":BuildOffset();break;default:throw new ArgumentException("Unknown episode: "+slug);}
 }
 public override void Apply(float seconds){now=Mathf.Max(0,seconds);camera.transform.SetPositionAndRotation(cameraStart,cameraRotation);switch(slug){case "DS13":RandomFrame(now);break;case "DS14":HandicapFrame(now);break;case "DS15":BalanceFrame(now);break;case "DS16":PatchFrame(now);break;case "DS17":TransitionFrame(now);break;case "DS18":OffsetFrame(now);break;}}
 void RewardSet(string prefix,Vector3 pos,float height){for(int k=0;k<3;k++)Prop(prefix+k,RewardKey(k),pos.x,pos.y,pos.z,height);}
 void ShowReward(string prefix,int value,bool visible){for(int k=0;k<3;k++)Visible(prefix+k,visible&&k==value);}
 static int Draw(uint seed,int ordinal){var r=new Rng(seed);uint n=0;for(int i=0;i<=ordinal;i++)n=r.Next();return (int)((n>>16)%3);}
 static string RewardKey(int n){return n==0?"potion":n==1?"crystal":"coin";}
 void BuildChoiceTool(string id,bool racket){
  var group=new GameObject(id+(racket?" racket model":" golf-club model"));group.transform.SetParent(transform,false);Layer(group);Add(id,group);
  var shaft=Box("own-authored handle",new Vector3(-4,.85f,0),new Vector3(.1f,1.7f,.1f),Grey);shaft.transform.SetParent(group.transform,true);
  if(racket){var points=new Vector3[49];for(int i=0;i<points.Length;i++){float a=i*2*Mathf.PI/48;points[i]=new Vector3(-4+Mathf.Cos(a)*.55f,2.1f+Mathf.Sin(a)*.7f,0);}var rim=Line("own-authored racket rim",points,Yellow,.08f);rim.transform.SetParent(group.transform,true);for(int j=-2;j<=2;j++){float x=-4+j*.17f;var strand=Line("racket strings",new[]{new Vector3(x,1.55f,0),new Vector3(x,2.65f,0)},Grey,.015f);strand.transform.SetParent(group.transform,true);}}
  else{var head=Box("own-authored club head",new Vector3(-3.73f,.08f,0),new Vector3(.65f,.25f,.24f),Teal);head.transform.SetParent(group.transform,true);}
 }
 void BuildRandom(){
  Divider();
  if(cutId=="03"){
   Title("추첨 뒤에도 대응할 기회가 남아 있는가");PairTitles("곧바로 결과 확정","결과를 보고 회피 입력");ActorAt("a",-4);ActorAt("b",4,0,true);
   Orb("shotA",new Vector3(-4,1.3f,4),.45f,Red);Orb("shotB",new Vector3(4,1.3f,4),.45f,Red);
   Line("danger A",new[]{new Vector3(-4,.03f,-1.3f),new Vector3(-4,.03f,4)},Red);Line("danger B",new[]{new Vector3(4,.03f,-1.3f),new Vector3(4,.03f,4)},Red);
  }else if(cutId=="04"){
   Title("행운에 투자하면 무엇이 달라지는가");PairTitles("기본 보상 경계","재화를 사용한 보상 경계");Prop("chestA","chest",-4,0,1,1.3f);Prop("chestB","chest",4,0,1,1.3f);Prop("cost","coin",4,0,-1,1);
   for(int i=0;i<6;i++){RewardSet("rA"+i+"_",new Vector3(-7+i*.9f,.2f,-1.3f),.65f);RewardSet("rB"+i+"_",new Vector3(1+i*.9f,.2f,-1.3f),.65f);}
   rectangles["probA"]=RectUI(480,375,500,36,Grey);rectangles["probB"]=RectUI(1440,375,500,36,Grey);rectangles["chanceA"]=RectUI(280,375,100,36,Teal);rectangles["chanceB"]=RectUI(1240,375,100,36,Yellow);
  }else if(cutId=="06"){
   Title("입력으로 고르기 · 무작위 후보에서 고르기");PairTitles("입력 → 고정 도구","후보 추첨 → 커서 선택");var pan=Extra("tool0",Library+"007-kitchen-restaurant-megapack-unity-godot-fbx/Generated/Prefabs/Pan_1_A_8d26231e198a.prefab",new Vector3(-4,0,0),2);FitLongestEdge(pan,2.8f);pan.transform.position=new Vector3(-4,1.2f,0);pan.transform.rotation=Quaternion.Euler(-65,0,0);BuildChoiceTool("tool1",false);BuildChoiceTool("tool2",true);
   for(int i=0;i<4;i++)TextAt("row"+i,"",1410,370+i*72,38,White,710,65);rectangles["cursor"]=RectUI(1030,370,18,52,Yellow);Orb("chosenShot",new Vector3(2,1,0),.5f,Teal);TextAt("input","",470,340,44,Yellow,760,48);
  }else if(cutId=="08"){
   Title("같은 시작 상태 · 같은 요청 순서");PairTitles("생성기 A","생성기 B");for(int row=0;row<2;row++)for(int i=0;i<6;i++)RewardSet("seq"+row+"_"+i+"_",new Vector3(-7+row*8+i*.95f,.1f,-.2f),.75f);TextAt("seedA","",480,370,42,Teal);TextAt("seedB","",1440,370,42,Yellow);
  }else if(cutId=="09"){
   Title("보상을 확정한 뒤 저장하기");PairTitles("보상 미저장 · 새 초기값","확정 보상 저장");Prop("chestA","chest",-4,0,1,1.4f);Prop("chestB","chest",4,0,1,1.4f);for(int r=0;r<2;r++)RewardSet("save"+r+"_",new Vector3(r==0?-4:4,.2f,-1.3f),1.2f);TextAt("saveA","",480,395,38,White);TextAt("saveB","",1440,395,38,White);
  }else throw new ArgumentException("Unplanned DS13 cut "+cutId);
 }
 void RandomFrame(float t){
  if(cutId=="03"){
   float u=Mathf.Min(t,18),shotZ=4-1.3f*Mathf.Max(0,u-5),dodge=Ease(Between(u,5.1f,6.6f));Move("a",new Vector3(-4,0,0));Move("b",new Vector3(4+1.7f*dodge,0,0));objects["b"].transform.rotation=Quaternion.identity;bool impactA=false,impactB=false;
   for(float s=5;s<=u;s+=1f/60){float z=4-1.3f*(s-5);impactA|=Hit(new Vector3(-4,1.3f,z),new Vector3(-4,1.3f,0));impactB|=Hit(new Vector3(4,1.3f,z),new Vector3(4+1.7f*Ease(Between(s,5.1f,6.6f)),1.3f,0));}
   Move("shotA",new Vector3(-4,1.3f,shotZ));Move("shotB",new Vector3(4,1.3f,shotZ));Visible("shotA",u>=5&&!impactA&&shotZ>-2);Visible("shotB",u>=5&&!impactB&&shotZ>-2);
   Pose(objects["a"],impactA?"FightM_Hit_A":"Idle_A",impactA?Mathf.Clamp(u-7.7f,0,.3f):u);Pose(objects["b"],dodge>0&&dodge<1?"Walk_A":"Idle_A",u);
   Status(impactA?"대응 입력 없음 → 피격":"같은 추첨 결과",u>7?"옆으로 이동 → 회피":"회피 입력 대기");Record(u<5?"같은 위험을 먼저 보여 줍니다":u<10?"결과 뒤에 회피 입력을 실행합니다":"실제 이동 경로와 피격을 비교합니다","same hazard; A locked; B move +x",impactA&&!impactB?"A hit / B evaded":"pending",shotZ,dodge,impactA?1:0,impactB?1:0);
  }else if(cutId=="04"){
   bool invested=t>=5;float chance=invested?.6f:.2f;rectangles["chanceB"].rectTransform.sizeDelta=new Vector2(500*chance,36);rectangles["chanceB"].rectTransform.anchoredPosition=new Vector2(1190+250*chance-960,540-375);Visible("cost",!invested);
   var r=new Rng(761);int goodA=0,goodB=0,shown=Mathf.Clamp(Mathf.FloorToInt((t-10)/1.6f)+1,0,6);for(int i=0;i<6;i++){float v=r.Unit();bool a=v<.2f,b=v<chance;ShowReward("rA"+i+"_",a?1:0,i<shown);ShowReward("rB"+i+"_",b?1:0,i<shown);if(i<shown){if(a)goodA++;if(b)goodB++;}}
   Status("설명용 확률 20% · 좋은 보상 "+goodA,invested?"재화 1개 사용 · 60% · 좋은 보상 "+goodB:"투자 전 · 20%");Record(t<5?"비용과 바뀌는 확률을 확인합니다":t<10?"행운 투자로 보상 경계를 바꿉니다":"같은 난수 표본을 두 규칙에 적용합니다","spend one coin; threshold only",shown+" real draws",.2f,chance,shown,goodA,goodB);
  }else if(cutId=="06"){
   int direction=Mathf.Clamp((int)(t/2.6f),0,2);for(int i=0;i<3;i++)Visible("tool"+i,i==direction);labels["input"].text=new[]{"↑ 위 입력 → 프라이팬","중립 입력 → 골프채","↓ 아래 입력 → 라켓"}[direction];
   var r=new Rng(t<20?82u:101u);var names=new[]{"직선 탄","회복","빠른 탄","방어","넓은 탄","이동"};int[] choices=new int[4];for(int i=0;i<4;i++){choices[i]=(int)(r.Next()%6);labels["row"+i].text=t>=8?names[choices[i]]:"후보 대기";}int cursor=t<11?0:t<12.5f?2:1;rectangles["cursor"].rectTransform.anchoredPosition=new Vector2(70,540-(370+cursor*72));float speed=choices[cursor]==2?2.5f:1.25f;float shot=Mathf.Clamp01((t-14)*speed/5);Visible("chosenShot",t>=14&&shot<1);Move("chosenShot",new Vector3(1.5f+5*shot,.3f,-1.3f));
   Status("방향을 정하면 도구가 결정",t<14?"네 후보에서 커서로 선택":"선택한 후보 실행");Record(t<8?"입력에 연결된 도구를 확인합니다":t<14?"추첨된 후보를 읽고 고릅니다":"선택 결과가 실제 동작으로 이어집니다","direction map / seeded list / choose index "+cursor,"selected candidate "+choices[cursor],direction,cursor,choices[cursor]);
  }else if(cutId=="08"){
   bool changed=t>=14;uint seedB=changed?124u:123u;float local=changed?t-14:t-4;int shown=Mathf.Clamp((int)(local/1.35f)+1,0,6);for(int row=0;row<2;row++)for(int i=0;i<6;i++)ShowReward("seq"+row+"_"+i+"_",Draw(row==0?123:seedB,i),i<shown);
   labels["seedA"].text="시작 상태 123";labels["seedB"].text="시작 상태 "+seedB;Status("출력: "+string.Join(" · ",Enumerable.Range(0,shown).Select(i=>Draw(123,i).ToString())),"출력: "+string.Join(" · ",Enumerable.Range(0,shown).Select(i=>Draw(seedB,i).ToString())));Record(changed?"한쪽 시작 상태만 바꾸어 다시 요청합니다":"같은 순서로 보상을 하나씩 요청합니다","Next() on two independent RNG states",changed?"different seed":"same seed and request order",123,seedB,shown);
  }else{
   var committed=new SaveData{rewardCommitted=true,reward=Draw(50,0),rngState=50};string saved=JsonUtility.ToJson(committed);var loaded=JsonUtility.FromJson<SaveData>(saved);bool reload=t>=14;int first=committed.reward,a=reload?Draw(162,0):first,b=reload?loaded.reward:first;ShowReward("save0_",a,t>=3);ShowReward("save1_",b,t>=3);
   labels["saveA"].text=t<3?"추첨 전":t<6?"물약 추첨 완료":t<14?"확정 보상 저장 안 함":"불러오기 → 새 초기값 162";labels["saveB"].text=t<3?"추첨 전":t<6?"물약 추첨 완료":t<14?"확정 보상 + 난수 상태 저장":"불러오기 → 확정값 복원";Status(t<3?"보상 요청 대기":"현재 보상: "+new[]{"물약","보석","동전"}[a],t<3?"보상 요청 대기":"현재 보상: "+new[]{"물약","보석","동전"}[b]);Record(t<6?"같은 보상에서 시작합니다":t<14?"저장할 상태를 다르게 정합니다":"불러온 뒤 실제 보상 값을 비교합니다","serialize / deserialize / reroll only unsaved branch",b==first?"committed reward preserved":"invalid",first,a,b,loaded.rngState);
  }
 }
 void BuildHandicap(){
  Divider();
  if(cutId=="02"||cutId=="07"){
   Title(cutId=="02"?"같은 주행에 추격 기회 하나 더하기":"경기 전에 규칙을 읽을 수 있게");PairTitles(cutId=="02"?"기본 주행":"규칙이 숨겨진 로비",cutId=="02"?"뒤차에 일회 부스트":"규칙 확인 뒤 참가");
   for(int row=0;row<2;row++){float x=row*8;Prop("lead"+row,"car",-3.5f+x,0,0,.9f);Prop("rear"+row,"car",-6.8f+x,0,0,.9f);FitLongestEdge(objects["lead"+row],2.1f);FitLongestEdge(objects["rear"+row],2.1f);Prop("item"+row,"crystal",-6.3f+x,.2f,0,.5f);objects["lead"+row].transform.rotation=objects["rear"+row].transform.rotation=Quaternion.Euler(0,270,0);Tint(objects["lead"+row],Teal);Tint(objects["rear"+row],Yellow);}
   TextAt("rulesA","",480,370,40,White);TextAt("rulesB","",1440,370,40,White);
  }else{
   ActorAt("a",-5);ActorAt("b",3,0,cutId!="08");Orb("shotA",new Vector3(-4,1.2f,0),.35f,Teal);Orb("shotB",new Vector3(4,1.2f,0),.35f,Yellow);Prop("item","crystal",0,.1f,0,.8f);
   if(cutId=="04"){Title("캐릭터 능력과 함께 고른 경기 규칙");PairTitles("개별 캐릭터 조건","공통 경기 규칙");}
   else if(cutId=="06"){Title("접근할 시간을 주는 합의");PairTitles("같은 접근 명령","발사 유지 → 합의 후 대기");}
   else if(cutId=="08"){Title("지난 결과 → 다음 경기의 출발 조건");PairTitles("자동 조정 끔","이전 승자에게 시작 피해");objects["a"].transform.rotation=objects["b"].transform.rotation=Quaternion.Euler(0,180,0);for(int row=0;row<2;row++){float x=row==0?-5:3;Line("hit start marker",new[]{new Vector3(x,0,-.8f),new Vector3(x,0,.8f)},Grey,.1f);Add("displacement"+row,Line("actual displacement",new[]{new Vector3(x,.04f,-.75f),new Vector3(x,.04f,-.75f)},row==0?Teal:Yellow,.13f));TextAt("distance"+row,"",row==0?480:1440,370,40,row==0?Teal:Yellow);}}
   else throw new ArgumentException("Unplanned DS14 "+cutId);
  }
 }
 void HandicapFrame(float t){
  if(cutId=="02"||cutId=="07"){
   bool lobby=cutId=="07";float u=Mathf.Clamp(t-(lobby?10:4),0,7);for(int row=0;row<2;row++){bool boost=lobby||row==1;float extra=boost?.6f*Mathf.Clamp(u-2,0,1.5f):0;float lead=-3.5f+u*.17f+row*8,rear=-6.8f+u*.17f+extra+row*8;Move("lead"+row,new Vector3(lead,0,0));Move("rear"+row,new Vector3(rear,0,0));Visible("item"+row,u<1.4f);}
   labels["rulesA"].text=lobby&&t<10?"참가  →  적용 규칙 미표시":"기본 속도 동일";labels["rulesB"].text=lobby&&t<10?"부스트 허용  →  확인하고 참가":"부스트 1회 허용";float gapA=objects["lead0"].transform.position.x-objects["rear0"].transform.position.x,gapB=objects["lead1"].transform.position.x-objects["rear1"].transform.position.x;
   Status("남은 간격 "+gapA.ToString("0.00"),"남은 간격 "+gapB.ToString("0.00"));Record(lobby&&t<10?"참가 전 적용 규칙을 비교합니다":u<2?"같은 출발 간격과 기본 주행":"아이템 명령이 실제 간격을 바꿉니다","race progress / one boost",gapB<gapA?"gap reduced; lead still ahead":"same rules applied",u,gapA,gapB);
  }else if(cutId=="04"){
   float abilityCondition=t>=6?100:0;bool ability=abilityCondition>=100&&t<13,shared=t>=13;float q=Between(t,14,20);bool pickup=shared&&Mathf.Min(Mathf.Abs(-5+4.15f*q),Mathf.Abs(3-2.15f*q))<.9f;Visible("item",shared&&!pickup);Visible("shotA",ability);Visible("shotB",false);Move("shotA",new Vector3(-4+Mathf.Clamp(t-6,0,2)*2,1.2f,0));Move("a",new Vector3(-5+(shared?4.15f*q:0),0,0));Move("b",new Vector3(3-(shared?2.15f*q:0),0,0));
   Pose(objects["a"],ability?"Pistol_Shoot":shared&&q<1?"Walk_A":"FightM_Idle",t);Pose(objects["b"],shared&&q<1?"Walk_A":"FightM_Idle",t);Status(ability?"조건을 만족한 캐릭터만 발동":"개별 능력 조건",shared?pickup?"공통 픽업 규칙 → 접근 후 획득":"양쪽 모두 아이템 접근 가능":"참가자가 고르는 공통 규칙");Record(ability?"특정 캐릭터의 조건이 능력을 켭니다":shared?"공통 규칙은 양쪽에게 적용됩니다":"보정의 적용 범위를 나누어 봅니다","character ability flag / shared pickup rule",pickup?"shared interaction resolved":ability?"one character ability active":"waiting",ability?1:0,shared?1:0,q);
  }else if(cutId=="06"){
   bool agreement=t>=12;float u=Mathf.Min(agreement?t-12:t,7);float x=-5,stun=0;bool hit=false;for(float s=0;s<=u;s+=1f/60){float bullet=3-3*Mathf.Repeat(s,2);if(!agreement&&Mathf.Abs(bullet-x)<.35f){stun=s+.7f;hit=true;}if(s>=1&&s>=stun)x=Mathf.Min(-.35f,x+.8f/60);}
   Move("a",new Vector3(x,0,0));Pose(objects["a"],u<stun?"FightM_Hit_A":x<-.4f&&u>=1?"Runing_A":"Idle_A",u<stun?.25f:u);Pose(objects["b"],agreement?"Idle_A":"Pistol_Shoot",u);Visible("shotA",!agreement);Move("shotA",new Vector3(3-3*Mathf.Repeat(u,2),1.2f,0));Visible("shotB",false);bool picked=Mathf.Abs(x)<.8f;Visible("item",!picked);
   Status(agreement?"발사 명령을 잠시 멈춤":"견제하며 접근을 막음",picked?"접근 → 아이템 획득":"같은 접근 명령");Record(agreement?"발사를 쉬자 실제로 접근할 시간이 생깁니다":"반복 견제 속에서는 접근이 막힙니다",agreement?"hold fire; approach":"fire; approach",picked?"pickup accepted":"pickup pending",x,picked?1:0,hit?1:0);
  }else{
   Visible("item",false);int previousWinner=1;float damage=t>=5&&previousWinner==1?30:0,impact=-1;for(float check=9;check<=t;check+=1f/60){if(Hit(new Vector3(-6+(check-9)*.5f,1.2f,0),new Vector3(-5,1.2f,0))){impact=check;break;}}float age=impact>=0?Mathf.Clamp(t-impact,0,3):0,shiftA=age*.55f,shiftB=age*.55f*(1+damage/100);Visible("shotA",t>=9&&impact<0);Visible("shotB",t>=9&&impact<0);Move("shotA",new Vector3(-6+(t-9)*.5f,1.2f,0));Move("shotB",new Vector3(2+(t-9)*.5f,1.2f,0));Move("a",new Vector3(-5+shiftA,0,0));Move("b",new Vector3(3+shiftB,0,0));Pose(objects["a"],age>0?"FightM_Hit_A":"FightM_Idle",age>0?Mathf.Clamp(age,0,.35f):t);Pose(objects["b"],age>0?"FightM_Hit_A":"FightM_Idle",age>0?Mathf.Clamp(age,0,.35f):t);
   if(t>=20){float walk=Between(t,20,24);Move("a",new Vector3(-5+shiftA-.8f*walk,0,0));Move("b",new Vector3(3+shiftB-.8f*walk,0,0));Pose(objects["a"],walk<1?"Walk_A":"Idle_A",t-20);Pose(objects["b"],walk<1?"Walk_A":"Idle_A",t-20);objects["a"].transform.rotation=Quaternion.Euler(0,180,0);objects["b"].transform.rotation=Quaternion.Euler(0,180,0);}
   for(int row=0;row<2;row++){float start=row==0?-5:3;float shift=(row==0?objects["a"]:objects["b"]).transform.position.x-start;objects["displacement"+row].GetComponent<LineRenderer>().SetPosition(1,new Vector3(start+shift,.04f,-.75f));labels["distance"+row].text=t<5?(row==0?"지난 경기 결과 유지":"지난 경기 승자 기록"):t<9?(row==0?"다음 경기: 피해 0":"다음 경기: 피해 30"):t<20?"밀려난 거리 "+shift.ToString("0.00"):"같은 이동 입력 실행";}
   Status("시작 피해 0 · 같은 타격","이전 승자 · 시작 피해 "+damage+"\n설명용 조정");Record(t<5?"지난 경기 결과를 읽습니다":t<9?"다음 경기의 시작 피해를 갱신합니다":t<20?"같은 타격 뒤 시작선부터 거리를 비교합니다":"출발 조건이 바뀌어도 이동 입력은 그대로입니다","winner record → next round → same impulse","start condition affects knockback",damage,shiftA,shiftB);
  }
 }
 sealed class Duel {public float target=4,targetZ,shotX,shotAge,lockUntil,hp=3,stunUntil,approachAt=-1,lastShot;public bool shot,hit,approachHit;public int shots;}
 static float Sidestep(float s,bool enabled){return enabled?1.1f*Ease(Between(s,1.25f,1.65f))*(1-Ease(Between(s,2.0f,2.4f))):0;}
 Duel SimDuel(float duration,float range,float recovery,bool dodge){
  var d=new Duel();float dt=1f/60;for(float s=0;s<=duration;s+=dt){d.targetZ=Sidestep(s,dodge);if(s>=1&&s>=d.lockUntil&&!d.shot&&d.shots<3&&!d.approachHit){d.shot=true;d.shotX=.55f;d.shotAge=0;d.lockUntil=s+recovery;d.lastShot=s;d.shots++;}if(d.shot){d.shotAge+=dt;d.shotX+=4*dt;if(d.shotAge*4>range)d.shot=false;else if(Hit(new Vector3(d.shotX,1.4f,0),new Vector3(d.target,1.4f,d.targetZ),.3f)){d.hit=true;d.hp-=1;d.stunUntil=s+.7f;d.shot=false;}}if(s>=2.4f&&s>=d.stunUntil){d.target-=1.25f*dt;if(d.target<1.55f){if(!d.approachHit)d.approachAt=s;d.approachHit=true;d.target=1.55f;}}}return d;
 }
 void BuildBalance(){
  camera.transform.LookAt(new Vector3(0,1.4f,0));cameraRotation=camera.transform.rotation;
  Title(cutId=="02"?"모든 특징을 가운데로 모았을 때":cutId=="03"?"빗나간 뒤의 회복 시간이 기회를 만듭니다":"같은 도구 · 서로 다른 도구");PairTitles(cutId=="04"?"같은 거리의 도구":cutId=="03"?"짧은 회복 · 0.3초":"중간 사거리 · 보통 회복",cutId=="04"?"긴 견제와 빠른 접근":cutId=="03"?"긴 회복 · 4.0초":"긴 견제의 특징을 줄이면");Divider();
  for(int row=0;row<2;row++){float x=-6+row*8;ActorAt("shoot"+row,x);ActorAt("target"+row,x+4,0,!(cutId=="04"&&row==0));objects["shoot"+row].transform.rotation=Quaternion.identity;objects["target"+row].transform.rotation=Quaternion.Euler(0,180,0);Orb("bullet"+row,new Vector3(x,1.4f,0),.36f,row==0?Teal:Yellow);Add("range"+row,Line("actual attack range",new[]{new Vector3(x,.05f,0),new Vector3(x+4.8f,.05f,0)},row==0?Teal:Yellow,.08f));rectangles["recovery"+row]=RectUI(row==0?480:1440,320,560,16,Grey);TextAt("recoveryText"+row,"",row==0?480:1440,355,34,White,820,45);}
 }
 void BalanceFrame(float t){
  float local=Mathf.Clamp(t-3,0,8),rA=4.8f,rB=4.8f,recA=.3f,recB=4.0f;
  bool analysis=cutId=="03"&&t>=11;if(analysis)local=t<15?3.2f:t<20?4.4f:5.8f;
  if(cutId=="02"){bool shorten=t>=8,recover=t>=16;local=Mathf.Clamp(t-(recover?16:shorten?8:0),0,7);rA=2.4f;rB=shorten?2.4f:4.8f;recA=1.8f;recB=recover?1.8f:4.0f;}
  if(cutId=="04"){rA=1.2f;rB=4.8f;recA=recB=1;local=Mathf.Clamp(t-3,0,9);}
  var a=SimDuel(local,rA,recA,true);var b=SimDuel(local,rB,recB,true);var list=new[]{a,b};
  for(int row=0;row<2;row++){var d=list[row];float origin=-6+row*8;Move("shoot"+row,new Vector3(origin,0,0));Move("target"+row,new Vector3(origin+d.target,0,d.targetZ));Move("bullet"+row,new Vector3(origin+d.shotX,1.4f,0));Visible("bullet"+row,d.shot);bool evading=local>1.25f&&local<2.4f;Pose(objects["shoot"+row],cutId=="04"&&row==0?"FightM_Punch_A":d.shot?"Pistol_Shoot":"Pistol_Idle",Mathf.Max(0,local-d.lastShot));Pose(objects["target"+row],d.approachHit?"FightM_Punch_A":local<d.stunUntil?"FightM_Hit_A":evading?"Walk_A":local>2.4f?"Runing_A":"FightM_Idle",local<d.stunUntil?.25f:d.approachHit?Mathf.Clamp(local-d.approachAt,0,.25f):local);objects["target"+row].transform.rotation=Quaternion.Euler(0,evading?(local<2?270:90):180,0);objects["range"+row].GetComponent<LineRenderer>().SetPosition(1,new Vector3(origin+(row==0?rA:rB),.05f,0));float remaining=Mathf.Max(0,d.lockUntil-local),fraction=remaining/(row==0?recA:recB);rectangles["recovery"+row].rectTransform.sizeDelta=new Vector2(560*Mathf.Clamp01(fraction),28);rectangles["recovery"+row].color=remaining>0?Red:Green;labels["recoveryText"+row].text=d.approachHit?"접근 성공":local<1?"같은 시각에 첫 공격":remaining>0?"다음 공격까지 "+remaining.ToString("0.0")+"초":"다시 공격 가능";}
  Status((rA<2?"근접":rA<3?"중간 사거리":"긴 견제")+" / 회복 "+recA.ToString("0.0")+"초\n"+(a.approachHit?"접근 성공 "+a.approachAt.ToString("0.00")+"초":a.hit?"재공격 피격 → 접근 지연":"탄의 경로 밖으로 회피"),(rB<2?"근접":rB<3?"중간 사거리":"긴 견제")+" / 회복 "+recB.ToString("0.0")+"초\n"+(b.approachHit?"접근 성공 "+b.approachAt.ToString("0.00")+"초":b.hit?"재공격 피격 → 접근 지연":"탄의 경로 밖으로 회피"));Record(analysis?"설명용 정지 · 같은 시각 "+local.ToString("0.0")+"초 비교":cutId=="02"?(t<8?"긴 사거리와 느린 회복":t<16?"사거리만 줄여 비교합니다":"사거리 비교 뒤 회복만 바꿉니다"):cutId=="03"?"첫 탄의 경로를 피한 뒤 접근합니다":"서로 다른 유효 거리에서 공격을 시도합니다","fire gate / projectile 3D proximity / visible sidestep / approach with hitstun",a.approachHit+" / "+b.approachHit,rA,rB,recA,recB,a.target,b.target,a.shots,b.shots,local,analysis?1:0);
 }
 void RegisterDoor(string key){var all=objects[key].GetComponentsInChildren<Transform>(true);var leaves=new[]{all.FirstOrDefault(q=>q.name=="Door_L"),all.FirstOrDefault(q=>q.name=="Door_R")};if(leaves.Any(q=>q==null))throw new InvalidOperationException("Door_L and Door_R are required for actual door state: "+key);doorLeaves[key]=leaves;doorClosed[key]=leaves.Select(q=>q.localRotation).ToArray();Add(key+"-left-leaf",leaves[0].gameObject);Add(key+"-right-leaf",leaves[1].gameObject);}
 void SetDoorAngle(string key,float angle){for(int side=0;side<2;side++)doorLeaves[key][side].localRotation=doorClosed[key][side]*Quaternion.Euler(0,side==0?-angle:angle,0);}
 void BuildPatch(){
  if(cutId!="07"){camera.transform.LookAt(new Vector3(0,1.8f,0));cameraRotation=camera.transform.rotation;}
  if(cutId=="07"){
   labels["phase"].rectTransform.anchoredPosition=new Vector2(0,540-875);labels["phase"].rectTransform.sizeDelta=new Vector2(1750,48);
   camera.transform.position=new Vector3(0,8,-14);camera.transform.LookAt(new Vector3(0,2.8f,0));camera.orthographicSize=6.5f;cameraStart=camera.transform.position;cameraRotation=camera.transform.rotation;
   Title("기술을 쓰는 동안 수위가 달라졌다면");PairTitles("저장한 출발점으로 복귀","현재 안전 조건을 확인");Divider();for(int row=0;row<2;row++){float x=row==0?-4:4;ActorAt("p"+row,x,0,row==1);Cube("platform"+row,new Vector3(x,1.2f,1.4f),new Vector3(2,.3f,2),Grey);Cube("water"+row,new Vector3(x,-.7f,0),new Vector3(6,.5f,4),Teal);Orb("origin"+row,new Vector3(x,.12f,0),.22f,Yellow);}
  }else{
   Title(cutId=="03"?"열쇠 · 문 · 저장 상태가 함께 작동합니다":cutId=="05"?"고친 빌드에서 이전 경로를 다시 검사합니다":"드문 조건과 실행 규모");PairTitles(cutId=="05"?"열린 상태를 잃는 로드":cutId=="06"?"적은 실행 횟수":"현재 행동",cutId=="05"?"열린 상태도 복원":cutId=="06"?"많은 실행 횟수":"이전 상태까지 기록");for(int row=0;row<2;row++){float x=row==0?-4:4;ActorAt("p"+row,x,-2.6f,false);Prop("frame"+row,"door",x,0,.8f,3.7f);RegisterDoor("frame"+row);Extra("key"+row,KeyPath,new Vector3(x,0,-1.1f),.38f);}
   if(cutId=="06"){rarePrefix=new int[RareTrials+1];var r=new Rng(913);for(int i=1;i<=RareTrials;i++)rarePrefix[i]=rarePrefix[i-1]+(r.Unit()<.001f?1:0);RectUI(480,365,880,70,new Color(.035f,.055f,.045f));RectUI(1440,365,880,70,new Color(.035f,.055f,.045f));TextAt("countA","",480,365,44,Teal);TextAt("countB","",1440,365,44,Yellow);}
  }
 }
 SaveData DoorSequence(float t,bool restoreOpened,out bool allowed){var s=new SaveData();allowed=false;if(t>=6)s.hasKey=true;if(t>=10&&s.hasKey){s.doorOpen=true;s.hasKey=false;}if(t>=17){string payload=JsonUtility.ToJson(s);s=JsonUtility.FromJson<SaveData>(payload);if(!restoreOpened)s.doorOpen=s.hasKey;}if(t>=19)allowed=s.doorOpen;return s;}
 void PatchFrame(float t){
  if(cutId=="07"){
   float launch=Ease(Between(t,4,7)),water=-.45f+1.35f*Ease(Between(t,9,12));bool returning=t>=14;float q=Ease(Between(t,14,18));for(int row=0;row<2;row++){float x=row==0?-4:4;Vector3 airborne=new Vector3(x,3*launch,0),destination=row==0?new Vector3(x,0,0):new Vector3(x,1.35f,1.4f),pos=returning?Vector3.Lerp(airborne,destination,q):airborne;Move("p"+row,pos);Move("water"+row,new Vector3(x,water-.25f,0));bool submerged=returning&&q>.95f&&pos.y<water;Pose(objects["p"+row],t<4?"Idle_A":t<7?"Jump_A_Start":t<14?"Jump_A_InAir":q<1?"Jump_A_InAir":"Jump_A_Landing",t<4?t:t<7?t-4:t<14?t-7:Mathf.Clamp(t-18,0,.4f));if(submerged)Tint(objects["p"+row],Red);}
   bool bad=t>=18&&0<water;Status(bad?"기존 출발점이 물에 잠김":"출발 위치 저장",t>=18?"높은 발판을 확인하고 복귀":"현재 수위와 발판 검사");Record(t<4?"물 아래로 잠기기 전 출발점":t<14?"기술이 진행되는 동안 물이 올라옵니다":"종료 시점의 안전 조건을 다시 확인합니다","store origin / raise water / resolve return",bad?"stored origin submerged; safe destination above water":"in flight",water,q,objects["p0"].transform.position.y,objects["p1"].transform.position.y);
  }else if(cutId=="06"){
   int countA=Mathf.Clamp((int)(Between(t,1,5)*100),0,100),countB=Mathf.Clamp((int)(Between(t,5,12)*RareTrials),0,RareTrials);labels["countA"].text=countA+"회 / 발생 "+rarePrefix[countA];labels["countB"].text=countB.ToString("N0")+"회 / 발생 "+rarePrefix[countB];bool replay=t>=12;for(int row=0;row<2;row++){Idle("p"+row,t);Visible("key"+row,!replay);SetDoorAngle("frame"+row,replay&&row==1?95:0);}Status("설명용 가정 · 발생 확률 1/1000",replay?"제보의 앞선 상태를 복원해 재검사":"같은 확률 · 더 많은 실행");Record(replay?"발견한 사례의 이전 상태를 다시 확인합니다":"같은 확률에서 실제 누적 집계를 계산합니다","fixed seed Bernoulli runner; state illustration",rarePrefix[countB]+" occurrences in toy model",countA,rarePrefix[countA],countB,rarePrefix[countB]);
  }else{
   bool regression=cutId=="05";bool[] pass=new bool[2];for(int row=0;row<2;row++){bool allowed;SaveData s=DoorSequence(t,!regression||row==1,out allowed);pass[row]=allowed;float x=row==0?-4:4;Visible("key"+row,t<6);float approach=Between(t,1,4);Vector3 pos=new Vector3(x,0,-2.6f+1.7f*approach);if(allowed)pos.z=-.9f+2.7f*Between(t,19,23);Move("p"+row,pos);Pose(objects["p"+row],(t>1&&t<4)||(allowed&&t<23)?"Walk_A":"Idle_A",t);objects["p"+row].transform.rotation=Quaternion.Euler(0,allowed&&t>=23?90:270,0);SetDoorAngle("frame"+row,s.doorOpen?95*Ease(Between(t,10,11)):0);}
   Status(t<6?"열쇠 없음 → 문 닫힘":t<10?"열쇠 획득":t<17?"열고 소비 → 열린 상태 저장":t<19?(regression?"불러온 뒤 문이 다시 닫힘":"열린 상태 복원 · 이동 입력 대기"):pass[0]?"불러온 뒤 열린 문 통과":"불러온 뒤 문이 다시 막힘",t<17?"조건과 상태를 함께 기록":t<19?"열린 상태 복원 · 이동 입력 대기":pass[1]?"열린 상태 복원 → 통과":"입력 조건 검사");Record(t<6?"열쇠 없이 열기 요청":t<10?"열쇠를 얻습니다":t<17?"문을 열고 상태를 저장합니다":"같은 상태를 불러와 다시 통과합니다","interact / acquire / open+consume / serialize / load / move",pass[0]+" / "+pass[1],pass[0]?1:0,pass[1]?1:0,t>=17?1:0);
  }
 }
 void BuildTransition(){
  if(cutId=="03"){camera.transform.LookAt(new Vector3(0,1.8f,0));cameraRotation=camera.transform.rotation;}
  Title(cutId=="02"?"전환 효과와 조작 대기는 다릅니다":cutId=="03"?"문이 열리는 동안 다음 방을 준비합니다":cutId=="06"?"같은 두 공간을 빠르게 이어 봅니다":cutId=="07"?"페이드와 와이프":"열쇠 구멍으로 이어지는 전환");
  ActorAt("player",-4);if(cutId=="03"){Prop("door","door",0,0,1,3.7f);RegisterDoor("door");}Prop("roomA","chest",-5,0,2,1.2f);Prop("roomB","chest",5,0,2,1.2f);Tint(objects["roomB"],Teal);Cube("boundary",new Vector3(0,.01f,0),new Vector3(.07f,.04f,6),Yellow);Cube("wallA",new Vector3(-5,1.1f,3),new Vector3(8,2.2f,.15f),Grey);Cube("wallB",new Vector3(5,1.1f,3),new Vector3(8,2.2f,.15f),Teal);
  rectangles["cover"]=RectUI(960,560,1920,680,Color.black);rectangles["cover"].transform.SetAsFirstSibling();rectangles["input"]=RectUI(480,760,500,25,Red);rectangles["effect"]=RectUI(480,720,500,25,Yellow);TextAt("barName","화면",150,715,34,White,180);TextAt("inputName","조작",150,755,34,White,180);
  if(cutId=="08"){var g=new GameObject("Keyhole screen mask",typeof(RectTransform));g.transform.SetParent(canvas.transform,false);g.layer=29;var r=g.GetComponent<RectTransform>();r.anchorMin=r.anchorMax=new Vector2(.5f,.5f);r.sizeDelta=new Vector2(1920,680);r.anchoredPosition=new Vector2(0,-20);keyhole=g.AddComponent<Ds1318KeyholeMask>();keyhole.color=Color.black;keyhole.raycastTarget=false;keyhole.transform.SetAsFirstSibling();}
 }
 void Cover(float alpha,float width=1920){rectangles["cover"].color=new Color(0,0,0,Mathf.Clamp01(alpha));rectangles["cover"].rectTransform.sizeDelta=new Vector2(Mathf.Max(0,width),680);rectangles["cover"].rectTransform.anchoredPosition=new Vector2(-960+width/2,-20);}
 void TransitionFrame(float t){
  bool unlocked=false,effectDone=false;float progress=0;string kind="";Cover(0);
  if(cutId=="02"){
   bool fast=t>=12;float u=fast?t-12:t,fade=fast?.65f:1.8f,hold=fast?.3f:2.8f,inEnd=fade+hold+fade,unlock=inEnd+(fast?.15f:1.5f),alpha=u<fade?u/fade:u<fade+hold?1:1-Between(u,fade+hold,inEnd);Cover(alpha);bool next=u>=fade+hold;Tint(objects["wallA"],next?Teal:Grey);Tint(objects["wallB"],next?Grey:Teal);Visible("roomA",!next);Visible("roomB",next);unlocked=u>=unlock;progress=unlocked?Between(u,unlock,unlock+2):0;Move("player",new Vector3(-4+2*progress,0,0));Pose(objects["player"],unlocked&&progress<1?"Walk_A":"Idle_A",u);effectDone=u>=inEnd;kind=fast?"같은 연결 · 짧아진 대기":unlocked?"전환 뒤 입력 잠금 해제":effectDone?"화면은 완성 · 입력 잠금 유지":"화면 전환 중 · 입력 잠금";values=new[]{u,alpha,unlock,unlocked?1:0};
  }else if(cutId=="03"){
   float approach=Between(t,0,5);bool ready=t>=12;float opening=Ease(Between(t,5,12));SetDoorAngle("door",opening*95);Move("player",new Vector3(0,0,-3+2*approach));objects["player"].transform.rotation=Quaternion.Euler(0,270,0);Pose(objects["player"],t<5?"Walk_A":"Idle_A",t);camera.transform.position=cameraStart+new Vector3(0,0,2*opening);Visible("roomB",ready);Tint(objects["wallB"],ready?Teal:Grey);if(t>=14){unlocked=true;progress=Between(t,14,19);Move("player",new Vector3(0,0,-1+3*progress));Pose(objects["player"],progress<1?"Walk_A":"Idle_A",t-14);}effectDone=opening>=1;kind=ready?"다음 방 준비 완료 → 도착 후 조작":"문 동작과 방 준비가 같은 시간에 진행";values=new[]{opening,ready?1:0,unlocked?1:0};
  }else if(cutId=="06"){
   bool fast=t>=12;float u=fast?t-12:t,duration=fast?2:5;progress=fast?Ease(Between(u,2,2+duration)):Between(u,2,2+duration);camera.transform.position=cameraStart+Vector3.right*(-3+6*progress);unlocked=u>=2+duration;Move("player",new Vector3(-3+6*progress+(unlocked?Mathf.Min(1,u-2-duration):0),0,0));Pose(objects["player"],u<2||u>=3+duration?"Idle_A":"Walk_A",u);effectDone=progress>=1;kind=fast?"같은 도착점 · 짧게 이동한 뒤 정착":"같은 두 지역 · 긴 수평 전환";values=new[]{duration,progress,unlocked?1:0};
  }else if(cutId=="07"){
   bool wipe=t>=12;float u=wipe?t-12:t,p=Between(u,2,8);bool next=p>=.5f;Tint(objects["wallA"],next?Teal:Grey);Tint(objects["wallB"],next?Grey:Teal);Visible("roomA",!next);Visible("roomB",next);float triangle=p<.5f?p*2:(1-p)*2;if(wipe)Cover(1,1920*triangle);else Cover(triangle);unlocked=p>=1;float travel=unlocked?2*Between(u,8,10):0;Move("player",new Vector3(-4+travel,0,0));Pose(objects["player"],unlocked&&travel<2?"Walk_A":"Idle_A",Mathf.Max(0,u-8));effectDone=p>=1;kind=wipe?"이동하는 경계가 화면을 바꿉니다":"화면 전체가 함께 어두워졌다 나타납니다";progress=p;values=new[]{p,wipe?1:0,travel};
  }else{
   Cover(0);float p=Between(t,4,13);bool next=p>=.5f;float open=p<.5f?1-2*p:2*p-1;keyhole.radius=1600*open;keyhole.SetVerticesDirty();keyhole.RebuildNow();Tint(objects["wallA"],next?Teal:Grey);Tint(objects["wallB"],next?Grey:Teal);Visible("roomA",!next);Visible("roomB",next);unlocked=t>=13;Move("player",new Vector3(unlocked?1+2*Between(t,13,17):-4+3*Between(t,0,4),0,0));Pose(objects["player"],t<4||unlocked?"Walk_A":"Idle_A",t);effectDone=t>=13;kind="열쇠 구멍이 닫혔다 열리며 방을 연결합니다";progress=p;values=new[]{p,keyhole.radius,keyhole.ActualVertexCount};
  }
  rectangles["input"].color=unlocked?Green:Red;rectangles["effect"].color=effectDone?Green:Yellow;Status(cutId=="07"?(t<12?"페이드 · 화면 전체 밝기 변화":"와이프 · 경계가 옆으로 이동"):kind,unlocked?"조작 가능 · 이동 명령 실행":"전진 입력 → 잠금 중");Record(kind,"transition state / camera / input gate",unlocked?"movement accepted":"input held",values);
 }
 void BuildOffset(){
  camera.transform.position=new Vector3(0,cutId=="07"?4.6f:4,-14);camera.transform.LookAt(new Vector3(0,cutId=="07"?2.5f:1.9f,0));camera.orthographicSize=cutId=="07"?6:5.2f;cameraStart=camera.transform.position;cameraRotation=camera.transform.rotation;
  Title(cutId=="02"?"기준점은 같은 길 · 그림은 작은 흔들림":cutId=="03"?"여섯 위치를 이어서 움직여 봅니다":cutId=="07"?"축을 옮기면 검 끝의 궤적이 바뀝니다":cutId=="08"?"충돌의 기준과 표현용 회전을 나눕니다":"물체의 중심과 회전 기준을 구분합니다");PairTitles(cutId=="02"||cutId=="03"?"위치 변화 없음":cutId=="07"?"손잡이 끝의 축":"물체 중심의 회전축",cutId=="02"||cutId=="03"?"표시 위치만 변화":cutId=="07"?"몸체 안쪽의 축":"중심에서 옮긴 회전축");Divider();
  TextAt("legend",cutId=="07"?"● 물체 중심     + 회전축     곡선: 검 끝의 궤적":"● 물체 중심     + 회전축     빨간 선: 표면 방향",960,cutId=="07"?320:770,36,White,1800,44);
  for(int row=0;row<2;row++){float x=row==0?-4:4;var root=new GameObject("MotionRoot"+row);root.transform.SetParent(transform,false);root.transform.position=new Vector3(x,2,0);Layer(root);Add("root"+row,root);var pivot=new GameObject("DisplayPivot"+row);pivot.transform.SetParent(root.transform,false);Layer(pivot);Add("pivot"+row,pivot);GameObject model=Extra("model"+row,cutId=="07"?SwordPath:BombPath,new Vector3(x,1,0),2.4f);model.transform.SetParent(pivot.transform,true);model.transform.localPosition=new Vector3(0,-1.2f,0);if(cutId!="07")Tint(model,new Color(.22f,.29f,.32f));Orb("center"+row,new Vector3(x,2,0),.23f,Teal);Add("cross"+row,Line("pivot horizontal",new[]{new Vector3(-.28f,0,0),new Vector3(.28f,0,0)},Yellow,.09f));Add("crossV"+row,Line("pivot vertical",new[]{new Vector3(0,-.28f,0),new Vector3(0,.28f,0)},Yellow,.09f));var trace=Line("model point trajectory",new[]{new Vector3(x,2,0),new Vector3(x,2,0)},row==0?Teal:Yellow,.075f).GetComponent<LineRenderer>();traces.Add(trace);Add("direction"+row,Line("surface direction",new[]{new Vector3(x,2,0),new Vector3(x,2.8f,0)},Red,.11f));Add("collision"+row,Line("root collision circle",Circle(new Vector3(x,2,0),1.2f),Grey,.05f));}
  if(cutId=="07")for(int row=0;row<2;row++){var model=objects["model"+row];var rs=model.GetComponentsInChildren<Renderer>(true);var b=rs[0].bounds;foreach(var r in rs)b.Encapsulate(r.bounds);model.transform.localRotation=Quaternion.Euler(0,b.size.z>b.size.x?90:0,0);var scale=model.transform.localScale;model.transform.localScale=new Vector3(scale.x*1.8f,scale.y,scale.z*1.8f);Visible("direction"+row,false);}
 }
 static Vector3[] Circle(Vector3 c,float r){var p=new Vector3[49];for(int i=0;i<p.Length;i++){float a=i*2*Mathf.PI/48;p[i]=c+new Vector3(Mathf.Cos(a)*r,Mathf.Sin(a)*r,-.08f);}return p;}
 static Vector3 Offset6(float phase,float amp){Vector3[] p={Vector3.up,new Vector3(.866f,.5f,0),new Vector3(.866f,-.5f,0),Vector3.down,new Vector3(-.866f,-.5f,0),new Vector3(-.866f,.5f,0)};return p[((int)Mathf.Floor(phase)%6+6)%6]*amp;}
 static float LandingTime(){return (2.2f+Mathf.Sqrt(2.2f*2.2f+19.6f*.8f))/9.8f;}
 static Vector3 Ballistic(float time){float t=Mathf.Min(time,LandingTime());return new Vector3(-1.2f+1.2f*t,Mathf.Max(1.2f,2+2.2f*t-4.9f*t*t),0);}
 Vector3 Front(Vector3 p){return p-camera.transform.forward*1.8f;}
 void OffsetFrame(float t){
  bool wobble=cutId=="02"||cutId=="03",held=false;float flight=Mathf.Clamp(t-5,0,LandingTime()),settle=1-Ease(Between(flight,.35f,LandingTime())),angle=0;if(cutId=="05"||cutId=="07"){angle=Mathf.Clamp(t-5,0,11)*360/11;held=t>=16;}if(cutId=="06"){if(t<10)angle=360*Mathf.Clamp01(t/10);else if(t<19){angle=Mathf.Floor((t-10)/2.25f)*90;held=true;}else{angle=360*Mathf.Clamp01((t-19)/5);held=t>=24;}}if(cutId=="08"){angle=flight*100*settle;held=t>=5+LandingTime();}
  float amp=cutId=="03"&&t>=23?.65f:.3f,offsetPhase=cutId=="03"?(t<15?Mathf.Max(0,t-3)/2:(t-15)*8):Mathf.Max(0,t-5)*8,travel=cutId=="03"?(t<15?0:Mathf.Clamp(t-15,0,8)*.35f):Mathf.Clamp(t-5,0,10)*.35f;
  for(int row=0;row<2;row++){
   float laneX=(row==0?-1:1)*(cutId=="07"?5.333f:4);Vector3 root=new Vector3(laneX+(wobble?-1.8f+travel:-.45f+.08f*Mathf.Clamp(t-5,0,11)),cutId=="07"?3.4f:2,0);if(cutId=="08")root=new Vector3(laneX,0,0)+Ballistic(flight);objects["root"+row].transform.position=root;var pivot=objects["pivot"+row].transform;Vector3 shift=wobble?Vector3.zero:cutId=="07"?(row==0?new Vector3(0,-1.05f,0):Vector3.zero):(row==0?Vector3.zero:new Vector3(.65f*(cutId=="08"?settle:1),0,0));pivot.localPosition=shift;pivot.localRotation=Quaternion.Euler(0,0,angle);Vector3 local=wobble?(row==0||t<(cutId=="03"?3:5)?Vector3.zero:Offset6(offsetPhase,amp)):-shift;objects["model"+row].transform.localPosition=local+new Vector3(0,-1.2f,0);Vector3 center=pivot.TransformPoint(local);Move("center"+row,Front(center)-camera.transform.forward*.025f);Move("cross"+row,Front(pivot.position));Move("crossV"+row,Front(pivot.position));objects["collision"+row].GetComponent<LineRenderer>().SetPositions(Circle(Front(root),1.2f));Visible("collision"+row,cutId=="08");var direction=objects["direction"+row].GetComponent<LineRenderer>();direction.SetPositions(new[]{Front(center),Front(center+Quaternion.Euler(0,0,angle)*new Vector3(0,.95f,0))});
   float span=wobble?travel:Mathf.Min(angle,360);int count=Mathf.Clamp((int)(span*4)+1,2,200);var pts=new Vector3[count];for(int j=0;j<count;j++){float f=(float)j/(count-1);if(wobble)pts[j]=Front(Vector3.Lerp(root,center,f));else{Vector3 tip=cutId=="07"?new Vector3(0,1.2f,0):Vector3.zero;pts[j]=Front(root+shift+Quaternion.Euler(0,0,angle*f)*(tip-shift));}}traces[row].positionCount=count;traces[row].SetPositions(pts);
  }
  Status(wobble?"같은 이동 경로 · 표시 변화 없음":"같은 진행 · 같은 회전 속도",held?"설명용 정지 · 일치 각도 "+angle.ToString("0")+"°":wobble?"표시 위치만 변경":cutId=="08"&&flight>.35f?"착지 전 표시 자세만 정착":"표시 피벗만 이동");Record(cutId=="03"?(t<15?"위치 "+(Mathf.Clamp((int)offsetPhase,0,5)+1)+"/6 · "+new[]{"위","오른쪽 위","오른쪽 아래","아래","왼쪽 아래","왼쪽 위"}[Mathf.Clamp((int)offsetPhase,0,5)]:t<23?"기준점의 전진에 위치 순환을 더합니다":"진폭만 크게 바꿔 비교합니다"):held?"같은 각도에서 잠깐 멈추어 비교합니다":cutId=="08"?"같은 충돌 궤적 위에 외형만 다르게 표시합니다":wobble?"같은 이동 경로에 표시 위치만 더합니다":"정상 속도로 회전과 궤적을 살펴봅니다","root movement / visual child offset / display pivot rotation",wobble?"root equality; visible offsets differ":"same root path; pivot changes visible orbit",angle,amp,travel,objects["root0"].transform.position.y,objects["root1"].transform.position.y);
 }
}
}
