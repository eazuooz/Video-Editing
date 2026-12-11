using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.Playables;
using UnityEngine.Animations;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
#if UNITY_EDITOR
using UnityEditor;
#endif

namespace Yamyam.DesignSpecificsV2 {
// Actual, deterministic teaching simulations. Retail-game internal values are
// never inferred here. The native animation assets remain unchanged.
public sealed class Ds0106Stage : DsLessonStage {
    const float Dt=1f/60f;
    const string Knight="Assets/ThirdParty/KayKitAdventurers/Knight.fbx";
    const string Plane=Library+"061-army-pack-cute-series/Generated/Prefabs/Plane_1_A_cadd127b472c.prefab";
    readonly List<GameObject> actors=new List<GameObject>();
    readonly List<GameObject> props=new List<GameObject>();
    readonly List<Text> values=new List<Text>();
    readonly List<GameObject> guides=new List<GameObject>();
    readonly Dictionary<string,AnimationClip> native=new Dictionary<string,AnimationClip>();
    readonly List<PlayableGraph> graphs=new List<PlayableGraph>();
    readonly List<AnimationMixerPlayable> mixers=new List<AnimationMixerPlayable>();
    readonly List<AnimationClipPlayable[]> mixerClips=new List<AnimationClipPlayable[]>();
    readonly List<Camera> views=new List<Camera>();
    readonly List<RenderTexture> targets=new List<RenderTexture>();
    readonly List<BoxCollider> hurt=new List<BoxCollider>();
    readonly List<BoxCollider> hit=new List<BoxCollider>();
    readonly List<GameObject> roots=new List<GameObject>();
    readonly List<GameObject> bullets=new List<GameObject>();
    readonly List<GameObject> bursts=new List<GameObject>();
    readonly List<Image> strips=new List<Image>();
    readonly List<GameObject> extras=new List<GameObject>();
    readonly Dictionary<GameObject,Vector3> modelOrigins=new Dictionary<GameObject,Vector3>();
    readonly Dictionary<GameObject,float> soleOffsets=new Dictionary<GameObject,float>();
    readonly Dictionary<GameObject,Transform[]> feet=new Dictionary<GameObject,Transform[]>();
    readonly List<Transform[]> doorLeaves=new List<Transform[]>();
    readonly List<Quaternion[]> doorClosed=new List<Quaternion[]>();
    readonly List<Vector3> receiverBases=new List<Vector3>();
    readonly List<Vector3> hurtCenters=new List<Vector3>();
    readonly List<Vector3> strikePoints=new List<Vector3>();
    readonly List<Image> sessionTimeline=new List<Image>();
    readonly List<Image> jumpStateCells=new List<Image>();
    readonly List<Image> jumpStickCells=new List<Image>();
    readonly List<Image> jumpAttackCells=new List<Image>();
    readonly List<Text> jumpInputLabels=new List<Text>();
    readonly List<GameObject> jumpDirectionGuides=new List<GameObject>();
    readonly List<Text> jumpDirectionLabels=new List<Text>();
    readonly List<GameObject> followupHitMarkers=new List<GameObject>();
    readonly List<GameObject> bladeTrails=new List<GameObject>();
    readonly List<Vector3[]> bladeLocalPaths=new List<Vector3[]>();
    readonly List<GameObject> cameraGuides=new List<GameObject>();
    readonly List<Image[]> followupProjection=new List<Image[]>();
    readonly List<Image[]> aircraftCenterProjection=new List<Image[]>();
    int trackedBladeVertex=-1;
    Text replayLeft,replayRight;
    GameObject cameraMarker;
    GameObject nextObstacle;
    float nativeContact=.6f;
    string selectedPunchHand="Hand.R";
    Text status,clock;
    int episode,cut;
    bool sword;
    Vector3 cameraOrigin;
    [Serializable] public sealed class Sample {
        public string episode,cut,mechanism;
        public int frame;
        public float time;
        public string[] states;
        public Vector3[] positions;
        public float[] velocities,parameters;
        public int[] contacts;
        public bool[] overlaps;
        public float nativeContactTime;
        public string nativePunchHand;
        public Vector3[] nativeStrikePoints;
        public float[] rawInputs,responseInputs;
        public bool[] obstacleVisible;
        public Vector2[] shakeAmplitudes;
        public int trackedBladeVertex=-1;
        public Vector3 aircraftBoundsCenter;
        public Vector2[] aircraftCenterViewports;
        public string note="Our Unity implementation; values are not measured retail-game internals.";
    }
    Sample sample=new Sample();
    public override string TelemetryJson(){return JsonUtility.ToJson(sample);}
    static Vector3 V(float x,float y=0,float z=0){return new Vector3(x,y,z);}
    static float Ease(float t,float a,float b){return Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,t));}
    void Put(GameObject line,params Vector3[] points){var r=line.GetComponent<LineRenderer>();r.positionCount=points.Length;r.SetPositions(points);}
    void PutArrow(GameObject line,Vector3 start,Vector3 end){
        var delta=end-start;line.SetActive(delta.magnitude>.025f);if(!line.activeSelf)return;
        var direction=delta.normalized;var side=Vector3.Cross(direction,Vector3.forward).normalized;
        float head=Mathf.Min(.23f,delta.magnitude*.42f);
        Put(line,start,end,end-direction*head+side*head*.55f,end,end-direction*head-side*head*.55f);
    }
    void PlaceWorldLabel(Text label,Vector3 position){var point=camera.WorldToViewportPoint(position);label.rectTransform.anchoredPosition=new Vector2((point.x-.5f)*1920,(point.y-.5f)*1080);}
    Text Readout(string s,float x,float y=780,float w=800){var a=Label(s,x,y>=700?810:y,32,White,w,84);values.Add(a);return a;}
    void Footer(string s){status=Label(s,960,885,34,White,1740,55);}
    GameObject Container(string n,Vector3 pos){var o=new GameObject(n);o.transform.SetParent(transform,false);o.transform.position=pos;o.layer=29;return o;}
    void Adopt(GameObject o,GameObject parent){o.transform.SetParent(parent.transform,true);}
    BoxCollider ColliderAt(GameObject parent,string n,Vector3 local,Vector3 size){var p=new GameObject(n);p.transform.SetParent(parent.transform,false);p.transform.localPosition=local;p.layer=29;var c=p.AddComponent<BoxCollider>();c.size=size;c.isTrigger=true;return c;}
    void Frame(string n,Vector3 center,Vector3 size,Color color){guides.Add(Line(n,new[]{center+V(-size.x/2,-size.y/2),center+V(size.x/2,-size.y/2),center+V(size.x/2,size.y/2),center+V(-size.x/2,size.y/2),center+V(-size.x/2,-size.y/2)},color,.045f));}
    AnimationClip Clip(string path,string name=null){
        var key=path+"::"+name;if(native.TryGetValue(key,out var clip))return clip;
        #if UNITY_EDITOR
        var all=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().Where(c=>!c.name.StartsWith("__preview__")).ToArray();
        clip=name==null?(all.Length==1?all[0]:null):all.FirstOrDefault(c=>c.name==name);
        if(!clip)throw new InvalidOperationException("Native clip selection failed: "+key+" available="+string.Join(",",all.Select(c=>c.name)));
        native[key]=clip;if(!usedAnimationPaths.Contains(path))usedAnimationPaths.Add(path);return clip;
        #else
        throw new InvalidOperationException("This editable teaching capture requires its Unity Editor assets.");
        #endif
    }
    string ActorClipPath(string name){return Library+"011-cartoon-city-massive-pack-characters-unity-godot-fbx/Characters Full/Unity FBX/Animations/"+name+".fbx";}
    void OnePose(GameObject actor,string name,float time,bool kay=false){
        var path=kay?Knight:ActorClipPath(name);var clip=Clip(path,kay?name:null);
        var at=Mathf.Clamp(time,0,Mathf.Max(0,clip.length-Dt));
        if(kay)PoseAt(actor,path,name,at);else Pose(actor,name,at);
    }
    void TravelPose(GameObject actor,float distance,float speed){
        if(Mathf.Abs(speed)<.03f){OnePose(actor,"Idle_A",.5f);return;}
        var name=Mathf.Abs(speed)>3?"Runing_A":"Walk_A";var clip=Clip(ActorClipPath(name));
        // Distance, rather than elapsed wall time, drives the foot cycle.
        var stride=name=="Runing_A"?2.4f:1.2f;
        Pose(actor,name,Mathf.Repeat(Mathf.Abs(distance)/stride,1)*Mathf.Max(Dt,clip.length-Dt));
    }
    void JumpPose(GameObject actor,float flight,float y,float vy,bool landed,float landingAge=0){
        if(flight<0){OnePose(actor,"Idle_A",.5f);return;}
        if(flight<.12f){OnePose(actor,"Jump_A_Start",flight*2);return;}
        if(landed){var landing=Clip(ActorClipPath("Jump_A_Landing"));if(landingAge>=landing.length)OnePose(actor,"Idle_A",.4f);else OnePose(actor,"Jump_A_Landing",landingAge);return;}
        var clip=Clip(ActorClipPath("Jump_A_InAir"));OnePose(actor,"Jump_A_InAir",Mathf.Clamp01(.5f-vy/24f)*(clip.length-Dt));
    }
    void Begin(int count,string mechanism,float t){sample=new Sample{episode=slug,cut=cutId,mechanism=mechanism,frame=Mathf.RoundToInt(t*60),time=t,positions=new Vector3[count],states=new string[count],velocities=new float[count],parameters=new float[count],contacts=new int[count],overlaps=new bool[count]};}
    void PairLabels(string left,string right){Label(left,480,205,40,Teal,820,65);Label(right,1440,205,40,Yellow,820,65);}
    public override void Build(){
        #if UNITY_EDITOR
        EditorApplication.quitting-=ReleaseGraphs;
        EditorApplication.quitting+=ReleaseGraphs;
        #endif
        if(!int.TryParse(slug.Substring(2),out episode)||!int.TryParse(cutId,out cut))throw new InvalidOperationException("Unknown DS01-06 cut "+slug+"/"+cutId);
        camera.transform.position=V(0,5.5f,-17);camera.transform.LookAt(V(0,2.1f,0));camera.orthographicSize=5.2f;cameraOrigin=camera.transform.position;
        clock=Label("",960,156,30,Grey,1500,45);
        if(episode==1&&cut!=3)BuildShip();
        else if(episode==1||episode==4)BuildCombat();
        else if(episode==2)BuildMovement();
        else if(episode==3)BuildJump();
        else if(episode==5)BuildCamera();
        else if(episode==6)BuildWaiting();
        else throw new InvalidOperationException("Unimplemented episode "+slug);
        FlushPoses();if(feet.Count==0)CalibrateFeet();GroundFeet();
    }
    public override void Apply(float seconds){
        var t=Mathf.Max(0,seconds);clock.text="";
        if(episode==1&&cut!=3)ApplyShip(t);
        else if(episode==1||episode==4)ApplyCombat(t);
        else if(episode==2)ApplyMovement(t);
        else if(episode==3)ApplyJump(t);
        else if(episode==5)ApplyCamera(t);
        else if(episode==6)ApplyWaiting(t);
        FlushPoses();GroundFeet();
    }
    public override void RefreshEmbeddedViews(){
        foreach(var view in views)if(view&&view.targetTexture)RenderPipeline.SubmitRenderRequest(view,new UniversalRenderPipeline.SingleCameraRequest{destination=view.targetTexture});
    }
    void CalibrateFeet(){
        foreach(var actor in actors.Concat(extras)){
            if(actor.transform.childCount==0)continue;var model=actor.transform.GetChild(0);
            var foot=model.GetComponentsInChildren<Transform>(true).Where(b=>b.name.Equals("Foot.L",StringComparison.OrdinalIgnoreCase)||b.name.Equals("Foot.R",StringComparison.OrdinalIgnoreCase)||b.name.Equals("Toes.L",StringComparison.OrdinalIgnoreCase)||b.name.Equals("Toes.R",StringComparison.OrdinalIgnoreCase)||b.name.Equals("foot.l",StringComparison.OrdinalIgnoreCase)||b.name.Equals("foot.r",StringComparison.OrdinalIgnoreCase)).ToArray();
            if(foot.Length==0)continue;feet[actor]=foot;modelOrigins[actor]=model.localPosition;
            float lowest=float.PositiveInfinity;
            foreach(var skin in model.GetComponentsInChildren<SkinnedMeshRenderer>(true)){
                if(!skin.gameObject.activeInHierarchy||skin.name.IndexOf("Sword",StringComparison.OrdinalIgnoreCase)>=0||skin.name.IndexOf("Shield",StringComparison.OrdinalIgnoreCase)>=0)continue;
                var mesh=new Mesh();skin.BakeMesh(mesh,true);var b=mesh.bounds;for(int j=0;j<8;j++){var q=b.center+Vector3.Scale(b.extents,V((j&1)==0?-1:1,(j&2)==0?-1:1,(j&4)==0?-1:1));lowest=Mathf.Min(lowest,skin.transform.TransformPoint(q).y);}DestroyImmediate(mesh);
            }
            float bottom=foot.Min(f=>f.position.y);soleOffsets[actor]=float.IsInfinity(lowest)?.06f:Mathf.Clamp(bottom-lowest,0,.3f);
        }
    }
    void GroundFeet(){foreach(var pair in feet){var actor=pair.Key;if(!actor.activeInHierarchy)continue;var model=actor.transform.GetChild(0);model.localPosition=modelOrigins[actor];float sole=pair.Value.Min(f=>f.position.y)-soleOffsets[actor];model.position+=Vector3.up*(actor.transform.position.y-sole);}}
    void SelectKnightWeapon(GameObject actor,bool armed){foreach(var r in actor.GetComponentsInChildren<Renderer>(true)){bool weapon=r.name.IndexOf("Sword",StringComparison.OrdinalIgnoreCase)>=0||r.name.IndexOf("Shield",StringComparison.OrdinalIgnoreCase)>=0;if(weapon)r.gameObject.SetActive(armed&&r.name=="1H_Sword");}}
    // DS01: identical physical collision, separate presentation clocks.
    void BuildShip(){
        Title(cut==8?"피격 위치와 주변 지형":cut==10?"접촉한 순간을 남기기":cut==11?"화면만 흔들기":cut==12?"멈춘 뒤 천천히 진행하기":"같은 충돌 · 효과만 다르게");
        int n=cut==9||cut==14?4:2;
        camera.transform.position=V(0,5,-18);camera.transform.LookAt(V(0,2.7f));
        for(int i=0;i<n;i++){
            var center=n==4?V((i%2==0?-4.4f:4.4f),(i<2?3.4f:0),0):V(i==0?-4.4f:4.4f,1.4f,0);
            var root=Container("Independent collision world "+i,center);roots.Add(root);
            var plane=AssetAt(Plane,center+V(-1.3f,.35f,0),n==4?1.65f:2f,-90);Adopt(plane,root);actors.Add(plane);
            var rr=plane.GetComponentsInChildren<Renderer>();var bounds=rr[0].bounds;foreach(var renderer in rr)bounds.Encapsulate(renderer.bounds);
            float hitY=bounds.center.y-center.y;
            var bullet=Sphere("Incoming projectile "+i,center+V(3.3f,hitY,0),.35f,Red);Adopt(bullet,root);bullets.Add(bullet);
            hurt.Add(ColliderAt(root,"Fixed airplane hurtbox "+i,root.transform.InverseTransformPoint(bounds.center),V(bounds.size.x*.8f,bounds.size.y*.5f,Mathf.Max(.8f,bounds.size.z))));
            hit.Add(ColliderAt(root,"Projectile collision "+i,V(3.3f,hitY,0),Vector3.one*.35f));
            var burst=Sphere("Explosion from true contact "+i,center+V(-.57f,1.1f,0),.01f,Yellow);Adopt(burst,root);bursts.Add(burst);
            for(int j=0;j<5;j++){var rock=Asset("barrel",center+V(-3.4f+j*1.55f,-.2f,1.1f),.5f,0);Adopt(rock,root);props.Add(rock);}
            var x=n==4?(i%2==0?480:1440):(i==0?480:1440);var y=n==4?(i<2?250:565):265;
            string[] names={"기본","정지","정지 + 흔들림","정지 + 흔들림 + 느린 진행"};
            string left=cut==8?"배경까지 사라짐":cut==10?"정지 없음":cut==11?"접촉 정지만":"정지 + 흔들림";
            string right=cut==8?"주변 지형 유지":cut==10?"접촉에서 0.22초 정지":cut==11?"정지 + 감쇠 흔들림":"그 뒤에 느린 진행 추가";
            Label(n==4?names[i]:i==0?left:right,x,y,34,i==0?Teal:Yellow,800,60);
            Readout("",x,n==4?(i<2?475:782):760);
        }
        Footer("같은 탄 · 같은 속도 · 같은 접촉 위치와 시각");
    }
    void ApplyShip(float t){
        Begin(actors.Count,"collision-presentation-separation",t);
        for(int i=0;i<actors.Count;i++){
            int effect=actors.Count==4?i:cut==8?0:cut==10?i:cut==11?i+1:i+2;
            float edge=hurt[i].transform.localPosition.x+hurt[i].size.x*.5f+hit[i].size.x*.5f-.01f;
            float contact=1.5f+(3.3f-edge)/2f,hold=effect>0?.22f:0,slow=effect==3?.35f:1;
            float after=t-contact;float worldAfter=Mathf.Max(0,after-hold);
            if(effect==3)worldAfter=worldAfter<1.5f?worldAfter*slow:.525f+worldAfter-1.5f;
            var anchor=roots[i].transform.position; // Restore before applying view shake.
            var canonical=actors.Count==4?V((i%2==0?-4.4f:4.4f),(i<2?3.4f:0),0):V(i==0?-4.4f:4.4f,1.4f,0);
            roots[i].transform.position=canonical;
            float bx=3.3f-Mathf.Clamp(t-1.5f,0,contact-1.5f)*2;float hitY=hurt[i].transform.localPosition.y;
            hit[i].transform.localPosition=V(bx,hitY,0);
            bullets[i].transform.localPosition=V(bx,hitY,0);
            Vector3 dir;float penetration;
            bool touching=Physics.ComputePenetration(hit[i],hit[i].transform.position,hit[i].transform.rotation,hurt[i],hurt[i].transform.position,hurt[i].transform.rotation,out dir,out penetration);
            bool collided=t>=contact-Dt&&touching;
            bool resumed=worldAfter>=1.3f;
            actors[i].SetActive(!collided||after<hold||resumed);bullets[i].SetActive(!collided||after<hold);
            bursts[i].SetActive(collided&&after>=hold&&worldAfter<1.3f);
            float radius=Mathf.Max(.01f,worldAfter*2);bursts[i].transform.localScale=Vector3.one*radius;
            // Renderers move as one view group; collision boxes deliberately stay
            // at canonical transforms, so effect cannot change the next hit.
            float shake=effect>=2&&after>=0&&after<.55f?.19f*Mathf.Exp(-7*after)*Mathf.Sin(after*85):0;
            actors[i].transform.localPosition=V((resumed?-2.7f+Mathf.Min(1.4f,(worldAfter-1.3f)*1.6f):-1.3f)+shake,.35f,0);
            bullets[i].transform.localPosition+=V(shake);
            bursts[i].transform.localPosition=V(edge+shake,hitY,0);
            for(int j=0;j<5;j++){var rock=props[i*5+j];rock.transform.localPosition=V(-3.4f+j*1.55f+shake,-.2f,1.1f);rock.SetActive(!(cut==8&&i==0&&collided));}
            sample.positions[i]=hurt[i].transform.position;sample.contacts[i]=collided?Mathf.RoundToInt(contact*60):-1;sample.overlaps[i]=touching;sample.parameters[i]=hold;
            sample.states[i]=t<contact?"approach":after<hold?"contact-hold":worldAfter<1.3f?"explosion":"resume";
            values[i].text=sample.states[i]=="contact-hold"?"접촉 정지":sample.states[i]=="explosion"?(slow<1?"폭발 진행 0.35×":"폭발 진행 1×"):sample.states[i]=="resume"?"결과 확인 → 다음 상태":"탄이 접근합니다";
        }
    }
    // Shared combat scene: native poses and independent collider / visual roots.
    void BuildCombat(){
        sword=episode==1||cut==13||cut==14||cut==15||cut==16;
        Title(episode==1?"같은 베기 · 접촉 정지만 다르게":"히트 스톱 · "+CombatTitle());
        int n=cut==14&&episode==4?4:2;
        for(int i=0;i<n;i++){
            float x=n==4?(i%2==0?-4.4f:4.4f):i==0?-4.4f:4.4f;
            var root=Container("Combat trial "+i,V(x,n==4&&i<2?3.3f:0));roots.Add(root);
            GameObject a,b;
            if(sword){a=AssetAt(Knight,V(x-1.25f),n==4?2f:3.15f,90);b=AssetAt(Knight,V(x+1.05f),n==4?2f:3.15f,-90);SelectKnightWeapon(a,true);SelectKnightWeapon(b,false);OnePose(a,"Idle",.5f,true);OnePose(b,"Idle",.5f,true);}
            else {a=Actor("Attacker "+i,V(x-1.25f),false,3.1f,0);b=Actor("Receiver "+i,V(x+1.05f),true,3.1f,180);}
            Adopt(a,root);Adopt(b,root);a.transform.position+=V(0,root.transform.position.y);b.transform.position+=V(0,root.transform.position.y);actors.Add(a);actors.Add(b);
            hurt.Add(ColliderAt(root,"Hurtbox "+i,V(1.05f,1.15f,0),V(.95f,2.3f,.7f)));
            hit.Add(ColliderAt(root,"Hitbox "+i,V(.35f,1.35f,0),V(.8f,.55f,.7f)));
            guides.Add(Line("Hurtbox boundary "+i,new[]{V(x+.575f,.05f,-.45f),V(x+1.525f,.05f,-.45f),V(x+1.525f,2.35f,-.45f),V(x+.575f,2.35f,-.45f),V(x+.575f,.05f,-.45f)},Green,.035f));
            if(n==2)Readout("",i==0?480:1440,770);else Readout("",i%2==0?480:1440,i<2?480:790,760);
        }
        if(n==2){string left="같은 폭으로 흔들림",right="맞은 쪽이 더 크게";
            if(episode==1){left="정지 없음";right="접촉에서 짧게 정지";}
            else if(cut==5||cut==6){left="허트박스도 함께 흔들림";right="그림만 흔들림";}
            else if(cut==7){left="지상 · 좌우 흔들림";right="공중 · 상하 흔들림 추가";}
            else if(cut==9||cut==10){left="끝까지 같은 폭";right="점점 줄어드는 폭";}
            else if(cut==11||cut==12){left="같은 피해 · 짧은 정지";right="같은 피해 · 긴 정지";}
            else if(cut==13){left="피격 자세로 즉시 전환";right="중간 자세를 거쳐 전환";}
            else if(cut==15||cut==16){left="공격자도 완전히 정지";right="공격자만 조금 더 진행";}
            else if(cut==17){left="짧은 정지로 이어지는 타격";right="긴 정지로 이어지는 타격";}
            else if(cut==18){left="가까운 카메라";right="먼 카메라";}PairLabels(left,right);}
        Footer("접촉한 자세를 보고, 그다음 다시 움직이는 순간까지 따라가세요");
        CalibrateStrike();
        if(episode==4&&(cut==5||cut==6))for(int i=0;i<n;i++){
            var marker=Box("Second attack collision volume "+i,roots[i].transform.position+strikePoints[i],hit[i].size,Yellow);followupHitMarkers.Add(marker);
            followupProjection.Add(new[]{RectUI(0,0,1,1,Yellow),RectUI(0,0,1,1,Yellow),RectUI(0,0,1,1,Yellow),RectUI(0,0,1,1,Yellow)});
        }
        if(episode==4&&cut==16){
            var clip=Clip(Knight,"1H_Melee_Attack_Slice_Horizontal");var path=new List<Vector3>();
            OnePose(actors[0],"1H_Melee_Attack_Slice_Horizontal",nativeContact,true);FlushPoses();GroundFeet();TrackedBladePoint(actors[0],true);
            for(int f=0;f<=Mathf.FloorToInt((clip.length-Dt)*60);f++){
                OnePose(actors[0],"1H_Melee_Attack_Slice_Horizontal",f*Dt,true);FlushPoses();GroundFeet();path.Add(roots[0].transform.InverseTransformPoint(TrackedBladePoint(actors[0])));
            }
            for(int i=0;i<n;i++){
                bladeLocalPaths.Add(path.ToArray());var line=Line("Measured native sword tip trajectory "+i,new[]{V(0),V(0)},Yellow,.055f);
                var lr=line.GetComponent<LineRenderer>();lr.numCornerVertices=4;lr.numCapVertices=4;bladeTrails.Add(line);
            }
            OnePose(actors[0],"Idle",.2f,true);FlushPoses();GroundFeet();
        }
        if(sword&&(cut==13||cut==14)&&episode==4)SetupReactionMixers();
        if(episode==4&&cut==14){replayLeft=Label("피격 자세로 즉시 전환",480,205,40,Teal,820,65);replayRight=Label("3프레임을 거쳐 연결",1440,205,40,Yellow,820,65);replayLeft.gameObject.SetActive(false);replayRight.gameObject.SetActive(false);}
        if(episode==4&&cut==18)SetupCombatViews();
        if(episode==4&&cut==17){
            for(int i=0;i<2;i++)for(int j=0;j<2;j++){
                var e=Actor("Queued opponent "+i+" "+j,roots[i].transform.position+V(2.4f+j*.85f,0,1.5f+j*.3f),true,2.4f,180);extras.Add(e);
            }
        }
    }
    string CombatTitle(){switch(cut){case 3:return "공격자와 피격자의 반응 폭";case 5:case 6:return "그림과 허트박스";case 7:return "지상과 공중";case 9:case 10:return "감쇠와 재개";case 11:case 12:return "피해량과 정지 배율";case 13:case 14:return "피격 자세 연결";case 15:case 16:return "칼이 조금 더 진행하는 시간";case 17:return "연속 전투의 리듬";case 18:return "월드 거리와 화면 크기";default:return "흔들림 · 판정 · 시간";}}
    Vector3 TrackedBladePoint(GameObject actor,bool select=false){
        var renderer=actor.GetComponentsInChildren<Renderer>(true).First(r=>r.gameObject.activeInHierarchy&&r.name=="1H_Sword");
        Mesh mesh;bool temporary=false;if(renderer is SkinnedMeshRenderer skin){mesh=new Mesh();skin.BakeMesh(mesh,true);temporary=true;}else mesh=renderer.GetComponent<MeshFilter>().sharedMesh;
        var vertices=mesh.vertices;
        if(select){float reach=float.NegativeInfinity;for(int v=0;v<vertices.Length;v++){float x=renderer.transform.TransformPoint(vertices[v]).x;if(x>reach){reach=x;trackedBladeVertex=v;}}}
        if(trackedBladeVertex<0||trackedBladeVertex>=vertices.Length)throw new InvalidOperationException("Stable native sword vertex is unavailable.");
        var point=renderer.transform.TransformPoint(vertices[trackedBladeVertex]);if(temporary)DestroyImmediate(mesh);return point;
    }
    void ProjectAttackBounds(int index,Vector3 center,Vector3 size,Color color,bool visible){
        var edges=followupProjection[index];foreach(var e in edges){e.gameObject.SetActive(visible);e.color=color;}if(!visible)return;
        Vector2 min=new Vector2(float.PositiveInfinity,float.PositiveInfinity),max=new Vector2(float.NegativeInfinity,float.NegativeInfinity);
        for(int x=-1;x<=1;x+=2)for(int y=-1;y<=1;y+=2)for(int z=-1;z<=1;z+=2){var p=camera.WorldToViewportPoint(center+Vector3.Scale(size*.5f,V(x,y,z)));var pixel=new Vector2(p.x*1920-960,p.y*1080-540);min=Vector2.Min(min,pixel);max=Vector2.Max(max,pixel);}
        var mid=(min+max)*.5f;float width=Mathf.Max(1,max.x-min.x),height=Mathf.Max(1,max.y-min.y),stroke=5;
        for(int j=0;j<4;j++){edges[j].rectTransform.anchoredPosition=j<2?new Vector2(mid.x,j==0?min.y:max.y):new Vector2(j==2?min.x:max.x,mid.y);edges[j].rectTransform.sizeDelta=j<2?new Vector2(width,stroke):new Vector2(stroke,height);}
    }
    Vector3 StrikeTip(GameObject actor){
        if(!sword){var hand=actor.GetComponentsInChildren<Transform>(true).FirstOrDefault(b=>b.name==selectedPunchHand);if(!hand)throw new InvalidOperationException("Native punch requires "+selectedPunchHand);return hand.position;}
        var renderer=actor.GetComponentsInChildren<Renderer>(true).FirstOrDefault(r=>r.gameObject.activeInHierarchy&&r.name=="1H_Sword");
        if(!renderer)throw new InvalidOperationException("Visible native sword renderer is required for contact measurement.");
        Mesh mesh;bool temporary=false;
        if(renderer is SkinnedMeshRenderer skin){mesh=new Mesh();skin.BakeMesh(mesh,true);temporary=true;}else mesh=renderer.GetComponent<MeshFilter>().sharedMesh;
        Vector3 furthest=V(float.NegativeInfinity);foreach(var vertex in mesh.vertices){var world=renderer.transform.TransformPoint(vertex);if(world.x>furthest.x)furthest=world;}
        if(temporary)DestroyImmediate(mesh);return furthest;
    }
    List<Vector3> BodySlice(GameObject actor,float height){
        var intersections=new List<Vector3>();float minY=float.PositiveInfinity,maxY=float.NegativeInfinity;
        foreach(var renderer in actor.GetComponentsInChildren<Renderer>(true)){
            if(!renderer.gameObject.activeInHierarchy||renderer.name.IndexOf("Sword",StringComparison.OrdinalIgnoreCase)>=0||renderer.name.IndexOf("Shield",StringComparison.OrdinalIgnoreCase)>=0)continue;
            Mesh mesh;bool temporary=false;
            // useScale=true compensates the source renderer scale in the bake;
            // TransformPoint below then applies that scale exactly once.
            if(renderer is SkinnedMeshRenderer skin){mesh=new Mesh();skin.BakeMesh(mesh,true);temporary=true;}else {var filter=renderer.GetComponent<MeshFilter>();if(!filter)continue;mesh=filter.sharedMesh;}
            var vertices=mesh.vertices.Select(v=>renderer.transform.TransformPoint(v)).ToArray();
            foreach(var vertex in vertices){minY=Mathf.Min(minY,vertex.y);maxY=Mathf.Max(maxY,vertex.y);}
            // Low-poly faces may cross the hand height without containing any
            // vertex near it. Intersect triangle edges with that exact plane.
            var triangles=mesh.triangles;
            for(int j=0;j<triangles.Length;j+=3)for(int edge=0;edge<3;edge++){
                var a=vertices[triangles[j+edge]];var b=vertices[triangles[j+(edge+1)%3]];
                if(Mathf.Abs(a.y-height)<.0001f)intersections.Add(a);
                if((a.y-height)*(b.y-height)<0)intersections.Add(Vector3.Lerp(a,b,(height-a.y)/(b.y-a.y)));
            }
            if(temporary)DestroyImmediate(mesh);
        }
        if(intersections.Count==0)throw new InvalidOperationException("No receiver mesh at strike plane "+height+"; mesh Y="+minY+".."+maxY+"; cut="+slug+"/"+cutId);
        return intersections;
    }
    void CalibrateStrike(){
        // Read the actual native weapon/hand geometry at 60 Hz. Both trials use
        // the same peak reach frame; no arbitrary collider-only contact time.
        FlushPoses();CalibrateFeet();GroundFeet();
        string name=sword?"1H_Melee_Attack_Slice_Horizontal":"FightM_Punch_A";
        var clip=Clip(sword?Knight:ActorClipPath(name),sword?name:null);
        float best=float.NegativeInfinity;var actor=actors[0];
        for(int f=6;f<=Mathf.FloorToInt((clip.length-.05f)*60);f++){
            OnePose(actor,name,f*Dt,sword);FlushPoses();GroundFeet();
            if(sword){var tip=StrikeTip(actor);if(tip.x>best){best=tip.x;nativeContact=f*Dt;}}
            else foreach(var hand in actor.GetComponentsInChildren<Transform>(true).Where(b=>b.name=="Hand.R"||b.name=="Hand.L")){
                if(hand.position.x>best){best=hand.position.x;nativeContact=f*Dt;selectedPunchHand=hand.name;}
            }
        }
        for(int i=0;i<actors.Count/2;i++){
            var a=actors[i*2];var b=actors[i*2+1];OnePose(a,name,nativeContact,sword);FlushPoses();GroundFeet();var tip=StrikeTip(a);var local=roots[i].transform.InverseTransformPoint(tip);
            // Measure the receiver mesh in the contact pose, rather than assume
            // the import holder is at the torso center (the source FBX includes
            // off-center weapon variants). Match X/Y/Z, not just screen X.
            OnePose(b,sword?"Hit_A":"FightM_Hit_A",.18f,sword);FlushPoses();GroundFeet();
            var slice=BodySlice(b,tip.y);
            float minX=slice.Min(v=>v.x),maxX=slice.Max(v=>v.x),minZ=slice.Min(v=>v.z),maxZ=slice.Max(v=>v.z);
            var shift=V(tip.x-minX-.07f,0,tip.z-(minZ+maxZ)*.5f);b.transform.position+=shift;
            receiverBases.Add(b.transform.position-roots[i].transform.position);strikePoints.Add(local);
            var center=roots[i].transform.InverseTransformPoint(V((minX+maxX)*.5f,tip.y,(minZ+maxZ)*.5f)+shift);
            hurtCenters.Add(center);hurt[i].size=V(maxX-minX,sword?1.6f:2.1f,Mathf.Max(.4f,maxZ-minZ));hurt[i].transform.localPosition=center;
            hit[i].size=Vector3.one*.18f;hit[i].transform.localPosition=local;
            OnePose(a,sword?"Idle":"FightM_Idle",.2f,sword);OnePose(b,sword?"Idle":"FightM_Idle",.2f,sword);
        }
        FlushPoses();
    }
    void SetupReactionMixers(){
        for(int i=0;i<actors.Count/2;i++){
            var holder=actors[i*2+1];var model=holder.transform.GetChild(0).gameObject;
            var animator=model.GetComponent<Animator>();if(!animator)animator=model.AddComponent<Animator>();animator.enabled=true;animator.applyRootMotion=false;
            var graph=PlayableGraph.Create("Native reaction blend "+i);graph.SetTimeUpdateMode(DirectorUpdateMode.Manual);
            var mixer=AnimationMixerPlayable.Create(graph,2);var c0=AnimationClipPlayable.Create(graph,Clip(Knight,"Idle"));var c1=AnimationClipPlayable.Create(graph,Clip(Knight,"Hit_A"));
            graph.Connect(c0,0,mixer,0);graph.Connect(c1,0,mixer,1);var output=AnimationPlayableOutput.Create(graph,"Blended native pose",animator);output.SetSourcePlayable(mixer);graph.Play();
            graphs.Add(graph);mixers.Add(mixer);mixerClips.Add(new[]{c0,c1});
        }
    }
    void ApplyCombat(float t){
        int n=actors.Count/2;Begin(n,"native-combat-hitstop",t);float impact=1.5f+nativeContact;
        bool phaseReplay=episode==4&&cut==14&&t>=7&&t<9;
        if(episode==4&&cut==14){
            replayLeft.gameObject.SetActive(phaseReplay);replayRight.gameObject.SetActive(phaseReplay);
            camera.orthographicSize=phaseReplay?4.2f:5.2f;
            for(int j=0;j<n;j++){
                roots[j].SetActive(!phaseReplay||j<2);values[j].gameObject.SetActive(!phaseReplay||j<2);
                roots[j].transform.position=V(j%2==0?-4.4f:4.4f,phaseReplay?.3f:j<2?3.3f:0);
                values[j].rectTransform.anchoredPosition=new Vector2((j%2==0?480:1440)-960,540-(phaseReplay?810:j<2?480:810));
            }
            status.text=phaseReplay?"같은 공격 · 왼쪽은 즉시 전환, 오른쪽은 중간 자세를 거쳐 연결":"준비 → 접촉 → 중간 반응 → 피격 자세를 차례로 확인하세요";
        }
        sample.shakeAmplitudes=new Vector2[n];
        sample.nativeContactTime=nativeContact;sample.nativeStrikePoints=strikePoints.ToArray();sample.nativePunchHand=sword?"sword vertices":selectedPunchHand;
        for(int i=0;i<n;i++){
            float local=t;bool compensation=cut==18&&t>=6;
            if(compensation)local=t-6;
            float hold=episode==1?(i==0?0:.24f):cut==11||cut==12?(i==0?.12f:.32f):cut==17?(i==0?.12f:.45f):.24f;
            int exchange=0;
            if(cut==17){float cycle=1.45f+hold;exchange=Mathf.Clamp(Mathf.FloorToInt(Mathf.Max(0,t-1.5f)/cycle),0,2);local=t-exchange*cycle;}
            float after=local-impact;
            float activeTime=Mathf.Max(0,local-1.5f);if(after>=0)activeTime=nativeContact+Mathf.Max(0,after-hold);
            bool frozen=after>=0&&after<hold;
            float attackClock=activeTime;if((cut==15||cut==16)&&i==1&&frozen)attackClock=nativeContact+after*.15f;
            var attacker=actors[i*2];var receiver=actors[i*2+1];
            var basePos=roots[i].transform.position;
            float amp=episode==1?0:((cut==3||cut==20)&&i==1)?.25f:.10f;
            if(cut==18&&i==1&&compensation)amp*=14f/8f;
            float envelope=(cut==9||cut==10)?(i==0?1:Mathf.Max(0,1-after/hold)):Mathf.Exp(-5*Mathf.Max(0,after));
            float shake=frozen?amp*envelope*Mathf.Sin(after*100):0;
            float airborne=cut==7&&i==1?1.2f:0;
            float shakeY=cut==7&&i==1?shake*.6f:0;
            float attackerShake=episode==4&&(cut==3||cut==20)&&frozen?.10f*envelope*Mathf.Sin(after*100):0;
            attacker.transform.position=basePos+V(-1.25f+attackerShake,airborne,0);
            receiver.transform.position=basePos+receiverBases[i]+V(shake,airborne+shakeY,0);
            sample.shakeAmplitudes[i]=new Vector2(episode==4&&(cut==3||cut==20)?.10f:0,amp);
            string attackName=sword?"1H_Melee_Attack_Slice_Horizontal":"FightM_Punch_A";
            if(local<1.5f)OnePose(attacker,sword?"Idle":"FightM_Idle",.2f,sword);else OnePose(attacker,attackName,attackClock,sword);
            if(local<impact)OnePose(receiver,sword?"Idle":"FightM_Idle",.2f,sword);else OnePose(receiver,sword?"Hit_A":"FightM_Hit_A",.18f+Mathf.Max(0,after-hold),sword);
            float colliderShift=(cut==5||cut==6)&&i==0?shake*4:0;
            hurt[i].transform.localPosition=hurtCenters[i]+V(colliderShift,airborne);
            hit[i].transform.localPosition=strikePoints[i]+V(0,airborne);
            Vector3 direction;float depth;bool overlaps=Physics.ComputePenetration(hit[i],hit[i].transform.position,hit[i].transform.rotation,hurt[i],hurt[i].transform.position,hurt[i].transform.rotation,out direction,out depth);
            // Replay the deterministic first active query at the collision-root
            // positions, independent of subsequent renderer shake. Count once.
            bool initialHit=Physics.ComputePenetration(hit[i],basePos+strikePoints[i]+V(0,airborne),hit[i].transform.rotation,hurt[i],basePos+hurtCenters[i]+V(0,airborne),hurt[i].transform.rotation,out direction,out depth);
            bool secondHit=false;
            if(cut==5||cut==6){float at=.08f;float move=i==0?4*.10f*Mathf.Exp(-5*at)*Mathf.Sin(at*100):0;secondHit=Physics.ComputePenetration(hit[i],basePos+strikePoints[i],hit[i].transform.rotation,hurt[i],basePos+hurtCenters[i]+V(move),hurt[i].transform.rotation,out direction,out depth);}
            if(followupHitMarkers.Count>0){
                var marker=followupHitMarkers[i];marker.SetActive(after>=0&&after<=.19f);
                marker.transform.position=basePos+strikePoints[i]+V(Mathf.Lerp(-1.4f,0,Mathf.Clamp01(after/.08f)));
                Tint(marker,after<.08f?Yellow:secondHit?Green:Red);
                ProjectAttackBounds(i,marker.transform.position,hit[i].size,after<.08f?Yellow:secondHit?Green:Red,after>=0&&after<=1.4f);
                status.text="테두리: 다음 공격 영역의 화면 투영 · 초록: 적중 · 빨강: 빗나감";
            }
            sample.positions[i]=receiver.transform.position;sample.overlaps[i]=overlaps;sample.contacts[i]=local>=impact&&initialHit?exchange+1:exchange;if(local>=impact+.08f&&secondHit)sample.contacts[i]++;sample.parameters[i]=hold;sample.states[i]=local<1.5f?"idle":local<impact?"anticipation":frozen?"hitstop":"follow-through";
            var hc=hurt[i].transform.position;var hs=hurt[i].size*.5f;Put(guides[i],hc+V(-hs.x,-hs.y,-.45f),hc+V(hs.x,-hs.y,-.45f),hc+V(hs.x,hs.y,-.45f),hc+V(-hs.x,hs.y,-.45f),hc+V(-hs.x,-hs.y,-.45f));
            guides[i].SetActive(cut==5||cut==6||cut==16||cut==20);
            values[i].text=(local<impact?"접촉 전":frozen?"정지 "+hold.ToString("0.00")+"초":"후속 동작")+"\n"+(cut==11||cut==12?"피해량 10 · 배율 "+(hold/.15f).ToString("0.0"):cut==5||cut==6?(local<impact+.08f?"다음 공격이 같은 자리로 접근":"다음 공격: "+(secondHit?"적중":"빗나감")):cut==15||cut==16?"공격자 속도 "+(frozen?(i==0?"0":"0.15"):"1"):cut==17?"교환 "+Mathf.Min(3,exchange+1)+" / 3":"접촉 → 반응 → 다시 움직임");
            if(cut==17)for(int j=0;j<2;j++){var other=extras[i*2+j];other.SetActive(j>=exchange);OnePose(other,"FightM_Idle",.25f);}
            if(cut==14&&episode==4){float[] at={Mathf.Max(0,nativeContact-.15f),nativeContact,nativeContact+.025f,nativeContact+.1f};OnePose(attacker,attackName,!phaseReplay?at[i]:Mathf.Max(0,t-7),true);OnePose(receiver,"Hit_A",!phaseReplay?.18f+Mathf.Max(0,at[i]-nativeContact):.18f+Mathf.Max(0,t-7-nativeContact),true);values[i].text=phaseReplay?(i==0?"같은 시각에 피격 자세로 전환":"같은 시각부터 3프레임 동안 연결"):new[]{"준비","접촉","중간 반응","피격 자세"}[i];sample.states[i]=phaseReplay?(i==0?"reaction-replay-instant":"reaction-replay-interpolated"):new[]{"phase-anticipation","phase-contact","phase-intermediate","phase-hit"}[i];}
            if(bladeTrails.Count>0){
                sample.trackedBladeVertex=trackedBladeVertex;
                var cached=bladeLocalPaths[i];int end=Mathf.Clamp(Mathf.FloorToInt(attackClock*60),0,cached.Length-1);var points=new List<Vector3>();
                for(int f=0;f<=end;f++)points.Add(basePos+cached[f]+V(0,0,-.08f));if(points.Count<2)points.Add(points[0]);
                Put(bladeTrails[i],points.ToArray());bladeTrails[i].SetActive(local>=1.5f);
                values[i].text+=" · 적중 처리 "+sample.contacts[i]+"회";
                status.text="노랑: 실제 칼끝 경로 · 초록: 피격 판정 · 같은 공격은 한 번만 처리";
            }
        }
        if(graphs.Count>0){
            // Remove the queued default receiver pose before mixing by flushing
            // once; the graph then writes only the selected native receiver rig.
            FlushPoses();
            for(int i=0;i<graphs.Count;i++){
                float r=cut==14?(!phaseReplay?new[]{-.1f,0,.025f,.1f}[i]:t-7-nativeContact):t-impact;
                bool instant=i==0&&(cut==13||cut==14&&phaseReplay);
                float weight=instant?(r>=0?1:0):Mathf.Clamp01(r/(3*Dt));
                mixerClips[i][0].SetTime(.2);mixerClips[i][1].SetTime(Mathf.Clamp(.18f+Mathf.Max(0,r),0,Clip(Knight,"Hit_A").length-Dt));
                mixers[i].SetInputWeight(0,1-weight);mixers[i].SetInputWeight(1,weight);graphs[i].Evaluate(0);
            }
        }
        if(cut==18){FlushPoses();for(int i=0;i<views.Count;i++){var at=actors[i*2+1].transform.position+V(0,1.2f);var a=views[i].WorldToScreenPoint(at);var b=views[i].WorldToScreenPoint(at+V(.1f));values[i].text="카메라 거리 "+(i==0?"8":"14")+" m\n0.1 m의 화면 폭 "+Mathf.Abs(b.x-a.x).ToString("0.0")+" px";}status.text=t<6?"같은 월드 진폭을 가까이 / 멀리서 관찰":"두 번째 비교 · 먼 쪽의 시각 진폭만 보정";}
    }
    void SetupCombatViews(){
        foreach(var light in GetComponentsInChildren<Light>())light.cullingMask|=(1<<27)|(1<<28);
        for(int i=0;i<2;i++){
            var floor=Box("Combat viewing floor "+i,roots[i].transform.position+V(0,-.1f),V(7,.15f,5),Hex("1B2428"));Adopt(floor,roots[i]);
            foreach(var tr in roots[i].GetComponentsInChildren<Transform>(true))tr.gameObject.layer=27+i;
            var o=new GameObject("Distance camera "+i);o.transform.SetParent(transform,false);var c=o.AddComponent<Camera>();c.enabled=false;c.cullingMask=1<<(27+i);c.clearFlags=CameraClearFlags.SolidColor;c.backgroundColor=Color.black;c.orthographic=false;c.fieldOfView=40;c.nearClipPlane=.1f;c.farClipPlane=50;
            var target=roots[i].transform.position+V(0,1.3f);c.transform.position=target+V(0,1,i==0?-8:-14);c.transform.LookAt(target);
            var rt=new RenderTexture(860,540,24){antiAliasing=2};rt.Create();c.targetTexture=rt;views.Add(c);targets.Add(rt);AddCameraPanel(rt,i);
        }
    }
    void AddCameraPanel(RenderTexture rt,int i){var panel=new GameObject("Actual camera output "+i,typeof(RectTransform));panel.transform.SetParent(canvas.transform,false);panel.layer=29;var rect=panel.GetComponent<RectTransform>();rect.anchorMin=rect.anchorMax=new Vector2(.5f,.5f);rect.anchoredPosition=V(i==0?-465:465,30);rect.sizeDelta=new Vector2(860,540);var raw=panel.AddComponent<RawImage>();raw.texture=rt;raw.raycastTarget=false;}
    void BuildMovement(){
        Title(cut==3?"같은 입력 시간 · 다른 이동 거리":cut==5?"입력을 놓은 뒤의 정지 위치":cut==8?"시뮬레이션과 화면 갱신":cut==11||cut==12?"스틱 데드존과 실제 이동":"입력 → 움직임 → 확인");
        PairLabels(cut==3?"같은 입력 · 1.8 m/s":cut==5||cut==13?"입력 해제 → 바로 정지":cut==8?"매 프레임 표시":cut==11?"중립 흔들림도 이동":cut==12?"작은 데드존":cut==9?"처음과 같은 길이로 입력":"입력 직후 반응",cut==3?"같은 입력 · 3.2 m/s":cut==5||cut==13?"입력 해제 → 천천히 감속":cut==8?"드문 / 불규칙한 표시":cut==11?"데드존 안은 정지":cut==12?"큰 데드존":cut==9?"결과를 보고 일찍 해제":"잠시 뒤 반응");
        for(int i=0;i<2;i++){
            float x=i==0?-4.4f:4.4f;roots.Add(Container("Movement lane "+i,V(x)));
            var actor=Actor("Moving actor "+i,V(x-2.4f),false,3.1f,0);actors.Add(actor);
            for(int j=0;j<7;j++)Line("Distance tick "+i+" "+j,new[]{V(x-3+j,0,-.4f),V(x-3+j,0,.4f)},Grey,.025f);
            Readout("",i==0?480:1440,760);
            strips.Add(RectUI(i==0?480:1440,300,650,10,Grey));
            guides.Add(Line("Input direction "+i,new[]{V(x,3.1f,0),V(x,3.1f,0)},Teal,.065f));
            props.Add(Asset("barrel",V(x+2.5f,0,1),.8f));
            hurt.Add(ColliderAt(roots[i],"Movement target "+i,V(2.1f,.8f,0),V(.6f,1.6f,.8f)));
            hit.Add(ColliderAt(roots[i],"Moving body "+i,V(-2.4f,1.2f,0),V(.7f,2.4f,.7f)));
        }
        Footer("입력은 같게 두고, 이름 붙인 규칙만 바꿉니다");
    }
    struct Motion {public float x,v,input,rawInput,distance,firstResponse;}
    Motion MotionAt(float t,int side){
        var m=new Motion{firstResponse=-1};float max=cut==3?(side==0?1.8f:3.2f):2.5f;
        for(int f=0;f<=Mathf.FloorToInt(Mathf.Max(0,t)/Dt);f++){
            float s=f*Dt;float input=s>=1.5f&&s<3.3f?1:0;float rawInput=input;
            if(cut==11||cut==12){input=s<2?.035f*Mathf.Sin(s*13):s<5?(s-2)/3:s<6?1:0;float dead=side==0?(cut==11?0:.08f):(cut==11?.15f:.45f);input=Mathf.Abs(input)<=dead?0:Mathf.Sign(input)*(Mathf.Abs(input)-dead)/(1-dead);}
            if(cut==2||cut==7)input=s>=1.5f+(side==1?.3f:0)&&s<3.3f+(side==1?.3f:0)?1:0;
            if(cut==9){if(f==360){m.x=0;m.distance=0;}input=s>=1.5f&&s<3.3f?1:s>=6&&s<(side==0?7.8f:7.25f)?1:0;}
            float target=input*max;
            if(cut==5||cut==13)m.v=Mathf.MoveTowards(m.v,target,(input==0?(side==0?100:2.5f):100)*Dt);else m.v=target;
            float dx=m.v*Dt;m.x+=dx;m.distance+=Mathf.Abs(dx);m.input=input;m.rawInput=rawInput;if(Mathf.Abs(dx)>.001f&&m.firstResponse<0)m.firstResponse=s;
            if(m.x>5.5f){m.x=5.5f;m.v=0;}
        }
        return m;
    }
    void ApplyMovement(float t){
        Begin(2,"input-movement-feedback",t);
        sample.rawInputs=new float[2];sample.responseInputs=new float[2];
        if(cut==13)status.text="입력 기준 → 움직임과 멈춤 → 결과를 확인하는 피드백";
        if(cut==9)status.text=t<6?"첫 이동에서 목표 앞 거리와 멈추는 위치를 확인":"두 번째 이동 · 오른쪽은 결과를 보고 조금 일찍 손을 뗍니다";
        for(int i=0;i<2;i++){
            var live=MotionAt(t,i);float displayTime=t;
            if(cut==8&&i==1){displayTime=t<5?Mathf.Floor(t*15)/15f:Mathf.Floor(t*6)/6f;}
            var shown=MotionAt(displayTime,i);actors[i].transform.position=roots[i].transform.position+V(-2.4f+shown.x);
            TravelPose(actors[i],shown.distance,shown.v);float x=roots[i].transform.position.x;
            bool delayed=cut==2||cut==7;float inputShown=delayed?live.rawInput:live.input;
            Put(guides[i],V(x,3.1f),V(x+inputShown*1.3f,3.1f));
            strips[i].color=Mathf.Abs(inputShown)>.001f?Teal:Grey;
            values[i].text="이동 "+shown.x.ToString("0.00")+" m · 속도 "+shown.v.ToString("0.00")+" m/s\n"+(cut==8?"표시 시각 "+displayTime.ToString("0.00"):cut==11||cut==12?"통과 입력 "+live.input.ToString("0.00"):"입력 "+(Mathf.Abs(live.input)>.001f?"ON":"OFF"));
            sample.positions[i]=actors[i].transform.position;sample.velocities[i]=live.v;sample.parameters[i]=shown.input;sample.states[i]=Mathf.Abs(live.input)>.001f?"input-active":live.v>.01f?"braking":"stopped";
            sample.rawInputs[i]=delayed?live.rawInput:live.input;sample.responseInputs[i]=live.input;
            if(delayed)values[i].text="이동 "+shown.x.ToString("0.00")+" m · 속도 "+shown.v.ToString("0.00")+" m/s\n입력 "+(live.rawInput>.5f?"ON":"OFF")+(live.rawInput>.5f&&live.input<.5f?" · 움직임 대기":live.rawInput<.5f&&live.input>.5f?" · 해제 반영 대기":" · 반응 확인");
            hit[i].transform.position=actors[i].transform.position+V(0,1.2f);Vector3 direction;float depth;sample.overlaps[i]=Physics.ComputePenetration(hit[i],hit[i].transform.position,hit[i].transform.rotation,hurt[i],hurt[i].transform.position,hurt[i].transform.rotation,out direction,out depth);
            if(cut==9)values[i].text+=(sample.overlaps[i]?" · 목표 접촉":" · 목표 앞 거리 확인");
        }
    }
    // DS03: kinematic capsule stepping, not a pre-drawn parabolic animation.
    struct JumpState {public float x,y,vx,vy,apex,flight,landedAt;public bool grounded,ceiling,hit;public string state;}
    JumpState JumpAt(float t,int side){
        var s=new JumpState{grounded=true,state="grounded",landedAt=-1};float launch=1.5f;int launches=0;
        for(int f=0;f<=Mathf.FloorToInt(t/Dt);f++){
            float now=f*Dt;if(now<launch)continue;
            if(s.grounded&&(launches==0||(cut==18&&launches==1&&now>=3.8f))){launch=now;launches++;s.grounded=false;s.vy=(cut==16||cut==17)?(side==0?7.2f:10.5f):7.2f;s.vx=cut==6?(side==0?1.3f:2.6f):cut==11||cut==12?1.8f:0;s.state="ascent";}
            if(s.grounded)continue;s.flight=now-launch;
            float g=12f;if(cut==8&&side==1&&s.vy<0)g=24;if(cut==13&&side==1&&s.vy<0)g=30;
            if((cut==16||cut==17)&&side==1&&s.flight<.16f)g=34.8f;
            if(cut==9&&s.flight>=(side==0?.1f:.4f)&&s.vy>2.1f)s.vy=2.1f;
            if(cut==11&&side==1&&s.flight>.35f)s.vx=Mathf.MoveTowards(s.vx,-1.8f,12*Dt);
            s.vy-=g*Dt;s.y+=s.vy*Dt;s.x+=s.vx*Dt;s.apex=Mathf.Max(s.apex,s.y);s.state=s.vy>0?"ascent":"descent";
            if(cut==18&&s.y>1.1f){s.y=1.1f;s.vy=0;s.ceiling=true;s.state="ceiling-contact";}
            if(s.y<=0){s.y=0;s.vy=0;s.grounded=true;s.landedAt=now;s.state="landed";}
        }
        return s;
    }
    void BuildJump(){
        Title(cut==3||cut==4?"위치와 속도를 한 단계씩 확인":cut==15||cut==14?"지상 → 준비 → 공중":cut==17?"같은 높이 · 출발 직후의 차이":"점프의 어느 구간이 달라질까요?");
        // Keep mathematical marks attached to the same articulated character.
        string left="위로 움직이는 위치",right="위쪽 속도의 변화";
        if(cut==5){left="60번 표시";right="30번 표시 · 같은 계산";}
        else if(cut==6){left="가로 속도 1.3 m/s";right="가로 속도 2.6 m/s";}
        else if(cut==8){left="같은 중력으로 상승·하강";right="내려올 때 더 강한 중력";}
        else if(cut==9){left="짧게 누르기";right="길게 누르기";}
        else if(cut==11){left="공중에서 방향 고정";right="공중에서 방향 수정";}
        else if(cut==12){left="이동은 뒤로";right="공격은 앞쪽으로";}
        else if(cut==13){left="같은 높이 · 보통 하강";right="같은 높이 · 빠른 하강";}
        else if(cut==14||cut==15){left="바로 공중으로 전환";right="지상 준비 시간이 있음";}
        else if(cut==16||cut==17){left="보통 초기 상승";right="초반에 높이를 먼저 확보";}PairLabels(left,right);
        for(int i=0;i<2;i++){
            float x=i==0?-4.4f:4.4f;roots.Add(Container("Jump world "+i,V(x)));
            actors.Add(Actor("Jumping actor "+i,V(x-1),false,2.65f,0));
            guides.Add(Line("Velocity vector "+i,new[]{V(x,2.8f),V(x,2.8f)},Yellow,.07f));
            guides.Add(Line("Observed trajectory "+i,new[]{V(x-1,0),V(x-1,0)},Teal,.035f));
            Readout("",i==0?480:1440,780);
            hit.Add(ColliderAt(roots[i],"Hazard "+i,V(0,.25f,0),V(.8f,.5f,.6f)));
            hurt.Add(ColliderAt(roots[i],"Actor capsule approximation "+i,V(-1,1,0),V(.65f,2,.55f)));
            props.Add(Box("Ground line "+i,V(x,-.02f,0),V(7,.06f,1),Grey));
            bullets.Add(Sphere("Low hazard "+i,V(x-3,.25f,0),.45f,Red));bullets[i].SetActive(cut==17);
            if(cut==18)Box("Collision ceiling "+i,V(x,3.85f,0),V(6,.2f,1),Grey);
            if(cut==12){
                jumpDirectionGuides.Add(Line("Body motion arrow "+i,new[]{V(x),V(x)},Teal,.065f));
                jumpDirectionGuides.Add(Line("Projectile motion arrow "+i,new[]{V(x),V(x)},Yellow,.065f));
                jumpDirectionLabels.Add(Label("몸: 뒤로",0,0,28,Teal,230,40));
                jumpDirectionLabels.Add(Label("발사체: 앞으로 →",i==0?670:1630,267,28,Yellow,270,40));
            }
            if(cut==14||cut==15){
                float cx=i==0?480:1440;
                Label("입력 전: 지상  →  아래 표는 입력 처리 직후 상태",cx,244,23,Grey,830,30);
                Label("상태",cx-350,307,25,Grey,100,32);
                Label("스틱",cx-350,345,25,Grey,100,32);
                Label("공격 버튼",cx-350,383,23,Grey,120,32);
                for(int j=0;j<4;j++){
                    float px=cx-225+j*150;
                    jumpStateCells.Add(RectUI(px,307,144,32,Hex("283334")));
                    Label(j+"프레임",px,276,25,Grey,145,30);
                    Label(j>=2?(i==1?"지상 공격":"공중 공격"):i==1?"준비":"공중",px,307,25,White,145,32);
                    jumpStickCells.Add(RectUI(px,345,144,32,Hex("172323")));
                    Label(j==0?"↑ 입력":"—",px,345,25,White,145,32);
                    jumpAttackCells.Add(RectUI(px,383,144,32,Hex("172323")));
                    Label(j==2?"누름":"—",px,383,25,White,145,32);
                }
                jumpInputLabels.Add(Label("같은 스틱 입력과 같은 공격 버튼 입력",cx,422,25,White,830,34));
            }
        }
        Footer(cut==14||cut==15?"같은 입력 → 입력 처리 시점의 상태 → 선택되는 공격":"떠오르는 순간 → 가장 높은 지점 → 다시 발이 닿는 순간");
    }
    void ApplyJump(float t){
        Begin(2,"fixed-step-jump-controller",t);
        if(cut==14||cut==15)clock.text="같은 입력 순서 · 입력 직후 3프레임을 펼쳐 보기";
        if(cut==19)status.text="속도와 가속도 · 공중 조작 · 입력 준비 — 목적에 맞게 조절";
        for(int i=0;i<2;i++){
            var s=JumpAt(cut==5&&i==1?Mathf.Floor(t*30)/30:t,i);float x=roots[i].transform.position.x;
            if(cut==3||cut==4){
                int step=Mathf.Clamp(Mathf.FloorToInt((t-1.5f)/.6f)+(cut==4?5:0),cut==4?5:0,cut==3?5:11);float units=0,peakUnits=0,v=5;
                for(int j=0;j<step;j++){units+=v;peakUnits=Mathf.Max(peakUnits,units);v-=1;}s.y=Mathf.Max(0,units*.18f);s.apex=peakUnits*.18f;s.vy=v;s.flight=t-1.5f;s.state=v>0?"ascent":v==0?"apex":"descent";s.grounded=step==11;if(cut==4)s.landedAt=5.1f;if(s.grounded){s.vy=0;s.state="landed";}
            }
            if(cut==14||cut==15){
                float eventTime=t-2;bool attack=eventTime+0.00001f>=2*Dt;bool groundWindow=i==1&&eventTime+0.00001f<3*Dt;
                float flight=eventTime-(i==1?3*Dt:0);
                s.y=eventTime<0||groundWindow||attack&&i==1?0:Mathf.Max(0,3f*flight-3f*flight*flight);
                s.vy=s.y>0?3f-6f*flight:0;s.grounded=s.y<=0;
                s.state=eventTime<0?"grounded":attack?(i==1?"ground-attack-selected":"aerial-attack-selected"):groundWindow?"jump-preparation":"airborne";
                float attackAge=Mathf.Max(0,eventTime-2*Dt);
                if(attack&&attackAge>=Clip(ActorClipPath("FightM_Punch_A")).length)OnePose(actors[i],"Idle_A",.4f);
                else OnePose(actors[i],attack?"FightM_Punch_A":eventTime>=0?"Jump_A_Start":"Idle_A",attack?attackAge:Mathf.Max(0,eventTime));
                int shownFrame=Mathf.FloorToInt(eventTime*60+.001f);
                for(int j=0;j<4;j++){
                    jumpStateCells[i*4+j].color=j>shownFrame?Hex("283334"):j>=2?(i==1?Hex("24503A"):Hex("24635C")):i==1?Hex("685728"):Hex("24635C");
                    jumpStickCells[i*4+j].color=j==0&&shownFrame>=0?Hex("24635C"):Hex("172323");
                    jumpAttackCells[i*4+j].color=j==2&&shownFrame>=2?Hex("685728"):Hex("172323");
                }
                jumpInputLabels[i].text=attack?"같은 공격 입력 → "+(i==1?"지상 공격 선택":"공중 공격 선택"):eventTime>=0?"↑ 스틱 입력  →  2프레임 뒤 공격 입력":"↑ 스틱 입력: 0프레임  →  공격 입력: 2프레임";
            }else JumpPose(actors[i],cut==4?Mathf.Max(.12f,s.flight):t<1.5f?-1:s.flight,s.y,s.vy,s.grounded,Mathf.Max(0,t-s.landedAt));
            actors[i].transform.position=V(x-1+s.x,s.y);
            if(cut==12){
                actors[i].transform.rotation=Quaternion.Euler(0,0,0);actors[i].transform.position=V(x+1-s.x,s.y);
                bullets[i].SetActive(t>=1.85f&&t<3.1f);bullets[i].transform.position=actors[i].transform.position+V(Mathf.Max(0,t-1.85f)*3.2f,1.3f,0);
            }
            var p=actors[i].transform.position;
            if(cut==12){
                guides[i*2].SetActive(false);
                var previous=JumpAt(Mathf.Max(0,t-Dt),i);float bodySpeed=-(s.x-previous.x)/Dt;
                var bodyStart=p+V(0,.28f,-.55f);var bodyEnd=bodyStart+V(bodySpeed*.65f);
                PutArrow(jumpDirectionGuides[i*2],bodyStart,bodyEnd);
                var projectileStart=bullets[i].transform.position+V(0,.45f,-.55f);
                PutArrow(jumpDirectionGuides[i*2+1],projectileStart,projectileStart+V((bodySpeed+3.2f)*.65f));
                jumpDirectionGuides[i*2+1].SetActive(bullets[i].activeSelf);
                jumpDirectionLabels[i*2].gameObject.SetActive(jumpDirectionGuides[i*2].activeSelf);
                jumpDirectionLabels[i*2+1].gameObject.SetActive(bullets[i].activeSelf);
                PlaceWorldLabel(jumpDirectionLabels[i*2],(bodyStart+bodyEnd)*.5f+V(0,-.38f));
            }else if(cut==14||cut==15)guides[i*2].SetActive(false);
            else PutArrow(guides[i*2],p+V(1.15f,1.1f,-.4f),p+V(1.15f,1.1f+s.vy*.12f,-.4f));
            var trail=new List<Vector3>();for(float a=0;a<=Mathf.Min(t,4);a+=.05f){var q=JumpAt(a,i);trail.Add(V(cut==12?x+1-q.x:x-1+q.x,q.y,-.3f));}if(trail.Count<2)trail.Add(trail[0]);Put(guides[i*2+1],trail.ToArray());
            guides[i*2+1].SetActive(cut!=3&&cut!=4&&cut!=14&&cut!=15);
            hurt[i].transform.position=p+V(0,1);hit[i].transform.position=V(x-3+Mathf.Clamp(t-1.5f,0,.35f)*16.6667f,.6f);if(cut!=12)bullets[i].transform.position=hit[i].transform.position;
            Vector3 normal;float depth;bool overlap=Physics.ComputePenetration(hit[i],hit[i].transform.position,hit[i].transform.rotation,hurt[i],hurt[i].transform.position,hurt[i].transform.rotation,out normal,out depth);
            values[i].text="높이 "+s.y.ToString("0.00")+" · 세로 속도 "+s.vy.ToString("0.00")+"\n"+(cut==17?"실제 판정 겹침 "+(overlap?"있음":"없음"):cut==14||cut==15?s.state:"최고 높이 "+s.apex.ToString("0.00"));
            if(cut==14||cut==15)values[i].text=attackStateKorean(s.state)+"\n"+(i==0?"준비 시간 없이 바로 공중 판정":"지상 준비 중 입력을 먼저 구분");
            sample.positions[i]=p;sample.velocities[i]=s.vy;sample.states[i]=s.state;sample.overlaps[i]=overlap;
        }
    }
    static string attackStateKorean(string state){switch(state){case "grounded":return "지상에서 입력 대기";case "jump-preparation":return "점프 준비 · 지상 입력 구분";case "airborne":return "공중 상태로 전환";case "ground-attack-selected":return "선택 결과: 지상 공격";case "aerial-attack-selected":return "선택 결과: 공중 공격";default:return state;}}
    // DS05: one simulated world and two genuine cameras; no false pan of a PNG.
    void BuildCamera(){
        foreach(var light in GetComponentsInChildren<Light>())light.cullingMask|=(1<<27)|(1<<28);
        Title("같은 동작 · 카메라 기준만 변경");PairLabels(cut==2?"플레이어 시점":cut==11?"캐릭터를 가운데에":cut==10?"차체에 밀착한 중심":cut==6||cut==7?"기체 위치를 즉시 추종":"캐릭터 높이까지 추종",cut==2?"카메라와 중심점":cut==11?"바라보는 곳을 앞쪽으로":cut==10?"차체 움직임을 남긴 중심":cut==5?"범위를 넘을 때만 추종":cut==6||cut==7?"회피 움직임을 남겨 추종":"땅의 높이를 잠시 유지");
        bool flying=cut==6||cut==7;bool car=cut==10;
        actors.Add(flying?AssetAt(Plane,V(0,1),1.8f,-90):car?Asset("car",V(0),2f):Actor("Shared camera subject",V(0),false,3f,0));
        if(cut==11){nextObstacle=Asset("barrel",V(9,0,.4f),1.9f);props.Add(nextObstacle);}
        else for(int j=0;j<11;j++){props.Add(Asset("barrel",V((j-5)*2,0,2.5f),1.2f));}
        props.Add(Box("Visible floor",V(0,-.1f,car?8:0),V(36,.15f,car?30:9),Hex("1B2428")));
        if(car){
            for(int side=0;side<2;side++){
                var edge=new List<Vector3>();for(float z=-3;z<=17;z+=.25f)edge.Add(V(Mathf.Sin(Mathf.Max(0,z/1.4f)*.4f)*4+(side==0?-2:2),.015f,z));
                props.Add(Line("Visible course boundary "+side,edge.ToArray(),side==0?Teal:Yellow,.095f));
            }
        }
        bullets.Add(Sphere("Incoming hazard",V(0,1.3f,-2),flying?.5f:.3f,Red));bullets[0].SetActive(flying);
        if(flying){
            cameraGuides.Add(Line("Actual projectile path",new[]{V(0),V(0)},Yellow,.065f));
            foreach(var line in cameraGuides)line.layer=28;
        }
        foreach(var o in actors.Concat(props).Concat(bullets))foreach(var tr in o.GetComponentsInChildren<Transform>(true))tr.gameObject.layer=28;
        if(cut==2){
            guides.Add(Line("Actual viewing ray",new[]{V(0),V(0)},Yellow,.065f));guides.Add(Line("Pivot cross horizontal",new[]{V(0),V(0)},Teal,.07f));guides.Add(Line("Pivot cross vertical",new[]{V(0),V(0)},Teal,.07f));foreach(var line in guides)line.layer=27;
            cameraMarker=Container("Actual camera position marker",V(0));
            var cameraBody=Box("Camera body marker",V(0),V(.85f,.55f,.5f),Yellow);Adopt(cameraBody,cameraMarker);
            var lens=Box("Camera lens marker",V(0,0,.4f),V(.35f,.35f,.45f),White);Adopt(lens,cameraMarker);
            foreach(var tr in cameraMarker.GetComponentsInChildren<Transform>(true))tr.gameObject.layer=27;
        }
        for(int i=0;i<2;i++){
            var obj=new GameObject("Actual observer camera "+i);obj.transform.SetParent(transform,false);var view=obj.AddComponent<Camera>();view.enabled=false;view.cullingMask=1<<28;view.clearFlags=CameraClearFlags.SolidColor;view.backgroundColor=Color.black;view.orthographic=!car;view.orthographicSize=3.35f;view.fieldOfView=50;view.nearClipPlane=.1f;view.farClipPlane=100;
            var rt=new RenderTexture(860,540,24){name="DS05 same-world view "+i,antiAliasing=2};rt.Create();view.targetTexture=rt;targets.Add(rt);views.Add(view);
            if(cut==2&&i==1)view.cullingMask|=1<<27;
            AddCameraPanel(rt,i);
            if(cut==2&&i==0){RectUI(495,510,34,3,Teal);RectUI(495,510,3,34,Teal);}
            if(flying)aircraftCenterProjection.Add(new[]{RectUI(0,0,36,4,Teal),RectUI(0,0,4,36,Teal)});
            Readout("",i==0?480:1440,780);
        }
        Footer("몸만 보지 말고, 땅과 몸 사이의 거리를 함께 보세요");
    }
    void ApplyCamera(float t){
        Begin(2,"same-world-two-cameras",t);float a=Mathf.Max(0,t-1.5f);var jump=JumpAt(t,0);Vector3 pos=V(Mathf.Min(6,a*1.25f),jump.y);
        if(cut==11)sample.obstacleVisible=new bool[2];
        if(cut==6||cut==7)pos=V(a<.6f?0:a<1.2f?Ease(a,.6f,1.2f)*2.5f:2.5f,1);
        if(cut==10)pos=V(Mathf.Sin(Mathf.Min(a,5)*.4f)*4,0,Mathf.Min(a,5)*1.4f);
        if(cut==11)pos=V(Mathf.Min(a,5)*1.5f);
        actors[0].transform.position=pos;
        if(cut!=6&&cut!=7&&cut!=10){if(cut==11)TravelPose(actors[0],pos.x,a<5?1.5f:0);else JumpPose(actors[0],t-1.5f,jump.y,jump.vy,jump.grounded,Mathf.Max(0,t-jump.landedAt));}
        FlushPoses();bullets[0].transform.position=V(0,1.3f,-5+Mathf.Min(a,3)*3.4f);
        Vector3 aircraftCenter=pos;
        if(cameraGuides.Count>0){
            sample.aircraftCenterViewports=new Vector2[2];
            Put(cameraGuides[0],V(0,1.3f,-5),bullets[0].transform.position);
            var renderers=actors[0].GetComponentsInChildren<Renderer>();var aircraftBounds=renderers[0].bounds;foreach(var renderer in renderers.Skip(1))aircraftBounds.Encapsulate(renderer.bounds);
            aircraftCenter=aircraftBounds.center;sample.aircraftBoundsCenter=aircraftCenter;
            status.text="청록 십자: 기체 중심 · 노란 선: 같은 탄의 실제 이동 경로";
        }
        for(int i=0;i<2;i++){
            bool flying=cut==6||cut==7;
            Vector3 target=pos+V(0,1.5f);if(i==1){if(!flying)target.y=cut==5?1.5f+Mathf.Max(0,pos.y-.65f):1.5f;if(flying)target.x=pos.x*Mathf.Lerp(.3f,1,Ease(a,1.2f,2.8f));if(cut==11)target.x+=2;if(cut==10)target.x*=.65f;}
            views[i].transform.position=target+(cut==10?V(0,3.5f,-7):flying?V(0,6,-7):V(0,1,-9));views[i].transform.LookAt(target);
            if(cut==2){
                target=pos+V(0,1.5f);
                if(i==0){views[i].transform.position=target+Quaternion.Euler(0,Mathf.Min(a,5)*12,0)*V(0,1,-9);views[i].transform.LookAt(target);}
                else {
                    var middle=(views[0].transform.position+target)*.5f;views[i].orthographicSize=5.1f;views[i].transform.position=middle+V(12,10,-12);views[i].transform.LookAt(middle);
                    cameraMarker.transform.SetPositionAndRotation(views[0].transform.position,views[0].transform.rotation);
                    Put(guides[0],views[0].transform.position,target);Put(guides[1],target+V(-.3f),target+V(.3f));Put(guides[2],target+V(0,-.3f),target+V(0,.3f));
                }
            }
            if(flying){
                var centerView=views[i].WorldToViewportPoint(aircraftCenter);sample.aircraftCenterViewports[i]=new Vector2(centerView.x,centerView.y);
                var panelPoint=new Vector2((i==0?-465:465)+(centerView.x-.5f)*860,30+(centerView.y-.5f)*540);
                foreach(var mark in aircraftCenterProjection[i]){mark.rectTransform.anchoredPosition=panelPoint;mark.gameObject.SetActive(centerView.z>0&&centerView.x>=0&&centerView.x<=1&&centerView.y>=0&&centerView.y<=1);}
            }
            var screen=views[i].WorldToViewportPoint(pos+V(0,1));values[i].text=cut==2?(i==0?"카메라가 돌아도 인물은 화면 안에":"시선이 향하는 기준점"):cut==11?(i==0?"몸 앞에 남은 공간을 보세요":"다음 장애물이 먼저 보입니다"):(i==0?"몸을 화면 중심에 고정":"몸과 배경의 상대 움직임을 보세요");
            sample.positions[i]=target;sample.parameters[i]=screen.y;sample.states[i]=i==0?"full-follow":"information-preserving-follow";
            if(cut==11){var obstacleScreen=views[i].WorldToViewportPoint(nextObstacle.transform.position+V(0,.9f));bool visible=obstacleScreen.z>0&&obstacleScreen.x>=0&&obstacleScreen.x<=1&&obstacleScreen.y>=0&&obstacleScreen.y<=1;sample.obstacleVisible[i]=visible;sample.parameters[i]=obstacleScreen.x;values[i].text=visible?"장애물 중심: 화면 안":"장애물 중심: 화면 밖";}
        }
        if(cut==10)status.text="차체 위치와 양쪽 코스 경계를 함께 비교하세요";
        if(cut==11)status.text="같은 장애물 · 같은 이동 · 바라보는 위치만 앞으로 옮깁니다";
    }
    // DS06: simulated readiness, reveal and input gates in a playable room.
    void BuildWaiting(){
        bool calm=cut==2||cut==3;
        Title(calm?"같은 시간 · 탐색과 기다림":cut==8?"잠깐 멈춰도 다음 목표는 전달됩니다":"문이 열린 뒤, 언제 다시 움직일 수 있을까요?");
        PairLabels(calm?"천천히 탐색할 수 있음":cut==8?"같은 멈춤 · 새 정보 없음":"문이 열려도 계속 기다림",calm?"다음 안내까지 조작 대기":cut==8?"같은 멈춤 · 다음 목표 확인":"문을 본 뒤 바로 다음 행동");
        for(int i=0;i<2;i++){
            float x=i==0?-4.4f:4.4f;roots.Add(Container("Room simulation "+i,V(x)));
            actors.Add(Actor("Room explorer "+i,V(x-2.2f),false,2.6f,0));
            var door=Asset("door",V(x+.7f,0,1.2f),cut==11||cut==12?3.0f:3.3f);props.Add(door);
            var chest=Asset("chest",V(x+.7f,0,2.6f),.95f,180);props.Add(chest);
            var item=Asset("crystal",V(x+.7f,1.2f,2.6f),.75f);props.Add(item);
            var leaves=new[]{door.GetComponentsInChildren<Transform>(true).FirstOrDefault(q=>q.name=="Door_L"),door.GetComponentsInChildren<Transform>(true).FirstOrDefault(q=>q.name=="Door_R")};
            if(leaves.Any(q=>q==null))throw new InvalidOperationException("Owned dungeon door must expose Door_L and Door_R; do not use a static closed-door substitute.");
            doorLeaves.Add(leaves);doorClosed.Add(leaves.Select(q=>q.localRotation).ToArray());
            Readout("",i==0?480:1440,760);
            for(int j=0;j<3;j++){strips.Add(RectUI(i==0?560:1520,285+j*35,430,12,Grey));Label(new[]{"준비","연출","입력 허용"}[j],i==0?245:1205,285+j*35,28,Grey,180,35);}
            if(cut==11||cut==12){for(int k=0;k<42;k++)sessionTimeline.Add(RectUI((i==0?345:1305)+(k+.5f)*(430f/42),394,430f/42-1,15,Grey));Label("한 판의 진행",i==0?245:1205,394,24,Grey,180,32);}
        }
        Footer("문 너머를 보여 주는 시간은 살리고, 다음 행동 앞의 공백을 비교하세요");
    }
    void ApplyWaiting(float t){
        Begin(2,"room-input-information-state-machine",t);
        if(cut==11||cut==12)clock.text="전환 "+(Mathf.Min(2,Mathf.FloorToInt(t/7))+1)+" / 3 · 아래 시간선에 조작 / 정보 / 공백이 쌓입니다";
        if(cut==14)status.text="필요한 긴장과 정보는 남기고, 다음 선택을 늦추는 공백만 줄이세요";
        for(int i=0;i<2;i++){
            float revealAt=4,readyAt=3,inputAt=i==0?8:5;bool calm=cut==2||cut==3;bool session=cut==11||cut==12;
            if(cut==8){inputAt=7;revealAt=3.8f;}if(cut==10){revealAt=4;inputAt=i==0?8:5.5f;}
            float local=t;if(session){int room=Mathf.Min(2,Mathf.FloorToInt(t/7));local=t-room*7;inputAt=i==0?6.5f:5;}
            bool inputAllowed=local<2||local>=inputAt;bool dataReady=local>=readyAt;bool informationVisible=local>=revealAt;
            if(calm){inputAllowed=i==0;informationVisible=i==0&&local>=3;}
            if(cut==8)informationVisible=i==1&&local>=revealAt;
            var position=roots[i].transform.position+V(-2.2f,0,-.4f);float travel=Mathf.Min(1.3f,local*.65f);if(local>=inputAt)travel+=Mathf.Min(2,(local-inputAt)*.8f);
            if(calm)travel=i==0?Mathf.Min(3.4f,local*.35f):0;
            float travelSpeed=calm?(i==0&&local<3.4f/.35f?.35f:0):local<2?.65f:local>=inputAt&&local<inputAt+2/.8f?.8f:0;
            actors[i].transform.position=position+V(travel);actors[i].transform.rotation=Quaternion.identity;TravelPose(actors[i],travel,travelSpeed);
            if(!inputAllowed)OnePose(actors[i],"LookingAround",Mathf.Max(0,local-2));
            float opened=95*Ease(local,2,revealAt);for(int j=0;j<2;j++)doorLeaves[i][j].localRotation=doorClosed[i][j]*Quaternion.Euler(0,j==0?-opened:opened,0);
            props[i*3+2].SetActive(informationVisible);props[i*3+2].transform.position=roots[i].transform.position+V(.7f,1.2f+Ease(local,revealAt,revealAt+1)*.25f,2.6f);
            if(cut==8)props[i*3+1].SetActive(i==1&&informationVisible);
            strips[i*3].color=dataReady?Green:Grey;strips[i*3+1].color=local>=2&&local<revealAt+1?Yellow:Grey;strips[i*3+2].color=inputAllowed?Teal:local>=revealAt+1?Red:Grey;
            if(session){for(int k=0;k<42;k++){float time=(k+.5f)*.5f,roomTime=time%7;bool allowed=roomTime<2||roomTime>=inputAt;bool showing=roomTime>=2&&roomTime<revealAt+1;sessionTimeline[i*42+k].color=time>t?new Color(.22f,.24f,.25f):allowed?Teal:showing?Yellow:Red;}}
            values[i].text=inputAllowed?"다시 움직일 수 있습니다":local<revealAt+1?"문 너머를 확인합니다":"문이 열렸지만 입력은 대기 중";
            if(calm){values[i].text=i==0?"방향과 목적지를 고르며 탐색":"새로운 선택 없이 대기";status.text="속도가 느린 것과, 할 일 없이 기다리는 것은 다릅니다";}
            if(cut==8){values[i].text=inputAllowed?"같은 시각에 조작을 재개합니다":informationVisible?"쉬는 동안 다음 목표를 확인":"같은 시간 동안 새 정보 없이 대기";status.text="조작을 멈춘 시간은 같게 · 다음 목표가 전달되는지 비교하세요";}
            sample.positions[i]=actors[i].transform.position;sample.parameters[i]=inputAt;sample.states[i]=inputAllowed?"input-enabled":informationVisible?"revealed-input-gated":dataReady?"ready-revealing":"preparing";
        }
    }
    void ReleaseGraphs(){foreach(var graph in graphs)if(graph.IsValid())graph.Destroy();graphs.Clear();mixers.Clear();mixerClips.Clear();}
    void OnDestroy(){
        #if UNITY_EDITOR
        EditorApplication.quitting-=ReleaseGraphs;
        #endif
        ReleaseGraphs();foreach(var view in views)if(view)view.targetTexture=null;
        foreach(var rt in targets)if(rt){rt.Release();DestroyImmediate(rt);}targets.Clear();
    }
}
}
