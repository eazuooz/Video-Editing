using UnityEngine;
using UnityEngine.UI;
namespace Yamyam.DesignSpecificsV2 {
// Technical preflight only, never classified as a finished explanation cut.
public class DsProbeStage : DsLessonStage {
 GameObject walker,knight; Text state;
 const string Knight="Assets/ThirdParty/KayKitAdventurers/Knight.fbx";
 public override void Build(){
  Title("Unity 네이티브 애니메이션 · 촬영 점검");
  walker=Actor("Imported walking character",new Vector3(-4,0,0),false,3.4f,90);
  knight=AssetAt(Knight,new Vector3(4,0,0),3.4f,-90);
  Label("보유 캐릭터 · 실제 Walk_A",480,230,38,Teal,850);
  Label("KayKit · 실제 공격 클립",1440,230,38,Yellow,850);
  state=Label("",960,840,36,White,1600);
 }
 public override void Apply(float t){
  walker.transform.position=new Vector3(-5+Mathf.Min(t,4)*.65f,0,0);
  Pose(walker,"Walk_A",t);
  PoseAt(knight,Knight,"1H_Melee_Attack_Slice_Horizontal",t);
  state.text="기술 점검 — 실제 게임 설명 장면 검수는 별도 진행";
 }
 public override string TelemetryJson(){return "{\"probeOnly\":true,\"walkerX\":"+walker.transform.position.x.ToString("F4",System.Globalization.CultureInfo.InvariantCulture)+"}";}
}
}
