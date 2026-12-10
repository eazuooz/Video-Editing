using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
#if UNITY_EDITOR
using UnityEditor;
#endif
namespace Yamyam.DesignSpecificsV2 {
// DS02-only revision. Other episode captures retain their original implementation.
// Motion is simulated without a hidden position clamp; only the named rule differs.
public sealed class Ds02RevisedStage : DsLessonStage {
    const float Dt=1f/60f;
    readonly List<GameObject> actors=new List<GameObject>(), props=new List<GameObject>(), roots=new List<GameObject>(), guides=new List<GameObject>();
    readonly List<Text> values=new List<Text>();
    readonly List<Image> strips=new List<Image>();
    readonly List<BoxCollider> hurt=new List<BoxCollider>(), hit=new List<BoxCollider>();
    readonly Dictionary<string,AnimationClip> native=new Dictionary<string,AnimationClip>();
    readonly Dictionary<GameObject,Vector3> modelOrigins=new Dictionary<GameObject,Vector3>();
    readonly Dictionary<GameObject,float> soleOffsets=new Dictionary<GameObject,float>();
    readonly Dictionary<GameObject,Transform[]> feet=new Dictionary<GameObject,Transform[]>();
    int cut;
    Text status;
    [Serializable] public sealed class Sample {
        public string episode,cut,mechanism;
        public int frame;
        public float time;
        public string[] states;
        public Vector3[] positions;
        public float[] velocities,parameters,rawInputs,responseInputs;
        public int[] contacts;
        public bool[] overlaps;
        public Vector2[] rendererViewportMin,rendererViewportMax;
        public bool[] rendererWithinFrame;
        public string note="Our Unity implementation; values are not measured retail-game internals.";
    }
    Sample sample=new Sample();
    public override string TelemetryJson(){return JsonUtility.ToJson(sample);}
    static Vector3 V(float x,float y=0,float z=0){return new Vector3(x,y,z);}
    void Put(GameObject line,params Vector3[] points){var r=line.GetComponent<LineRenderer>();r.positionCount=points.Length;r.SetPositions(points);}

    Text Readout(string s,float x,float y=780,float w=800){var a=Label(s,x,y>=700?810:y,32,White,w,84);values.Add(a);return a;}

    void Footer(string s){status=Label(s,960,885,34,White,1740,55);}

    GameObject Container(string n,Vector3 pos){var o=new GameObject(n);o.transform.SetParent(transform,false);o.transform.position=pos;o.layer=29;return o;}

    BoxCollider ColliderAt(GameObject parent,string n,Vector3 local,Vector3 size){var p=new GameObject(n);p.transform.SetParent(parent.transform,false);p.transform.localPosition=local;p.layer=29;var c=p.AddComponent<BoxCollider>();c.size=size;c.isTrigger=true;return c;}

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

    void TravelPose(GameObject actor,float distance,float speed){
        if(Mathf.Abs(speed)<.03f){OnePose(actor,"Idle_A",.5f);return;}
        var name=Mathf.Abs(speed)>3?"Runing_A":"Walk_A";var clip=Clip(ActorClipPath(name));
        // Distance, rather than elapsed wall time, drives the foot cycle.
        var stride=name=="Runing_A"?2.4f:1.2f;
        Pose(actor,name,Mathf.Repeat(Mathf.Abs(distance)/stride,1)*Mathf.Max(Dt,clip.length-Dt));
    }

    void Begin(int count,string mechanism,float t){sample=new Sample{episode=slug,cut=cutId,mechanism=mechanism,frame=Mathf.RoundToInt(t*60),time=t,positions=new Vector3[count],states=new string[count],velocities=new float[count],parameters=new float[count],contacts=new int[count],overlaps=new bool[count]};}

    void PairLabels(string left,string right){Label(left,480,205,40,Teal,820,65);Label(right,1440,205,40,Yellow,820,65);}

    void CalibrateFeet(){
        foreach(var actor in actors){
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

    void BuildMovement(){
        Title(cut==3?"같은 입력 시간 · 다른 이동 거리":cut==5?"입력을 놓은 뒤의 정지 위치":cut==8?"시뮬레이션과 화면 갱신":cut==11||cut==12?"스틱 데드존과 실제 이동":"입력 → 움직임 → 확인");
        PairLabels(cut==3?"같은 입력 · 1.8 m/s":cut==5||cut==13?"입력 해제 → 바로 정지":cut==8?"60Hz로 표시":cut==11?"중립 흔들림도 이동":cut==12?"작은 데드존":cut==9?"처음과 같은 길이로 입력":"입력 직후 반응",cut==3?"같은 입력 · 3.2 m/s":cut==5||cut==13?"입력 해제 → 천천히 감속":cut==8?"15Hz로 표시":cut==11?"데드존 안은 정지":cut==12?"큰 데드존":cut==9?"결과를 보고 일찍 해제":"잠시 뒤 반응");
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
            if(cut==11||cut==12){rawInput=s<2?.035f*Mathf.Sin(s*13):s<5?(s-2)/3:s<6?1:0;input=rawInput;float dead=side==0?(cut==11?0:.08f):(cut==11?.15f:.45f);input=Mathf.Abs(input)<=dead?0:Mathf.Sign(input)*(Mathf.Abs(input)-dead)/(1-dead);}
            if(cut==2||cut==7)input=s>=1.5f+(side==1?.3f:0)&&s<3.3f+(side==1?.3f:0)?1:0;
            if(cut==9){if(f==360){m.x=0;m.distance=0;}input=s>=1.5f&&s<3.3f?1:s>=6&&s<(side==0?7.8f:7.25f)?1:0;rawInput=input;}
            float target=input*max;
            if(cut==5||cut==13)m.v=Mathf.MoveTowards(m.v,target,(input==0?(side==0?100:2.5f):100)*Dt);else m.v=target;
            float dx=m.v*Dt;m.x+=dx;m.distance+=Mathf.Abs(dx);m.input=input;m.rawInput=rawInput;if(Mathf.Abs(dx)>.001f&&m.firstResponse<0)m.firstResponse=s;
            if(m.x>7f)throw new InvalidOperationException("DS02 movement exceeded its reviewed camera envelope.");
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
            if(cut==8&&i==1){displayTime=Mathf.Floor(t*15)/15f;}
            var shown=MotionAt(displayTime,i);actors[i].transform.position=roots[i].transform.position+V(-2.4f+shown.x);
            TravelPose(actors[i],shown.distance,shown.v);float x=roots[i].transform.position.x;
            bool delayed=cut==2||cut==7;float inputShown=delayed?live.rawInput:live.input;
            Put(guides[i],V(x,3.1f),V(x+inputShown*1.3f,3.1f));
            strips[i].color=Mathf.Abs(inputShown)>.001f?Teal:Grey;
            values[i].text="이동 "+shown.x.ToString("0.00")+" m · 속도 "+shown.v.ToString("0.00")+" m/s\n"+(cut==8?"표시 시각 "+displayTime.ToString("0.00"):cut==11||cut==12?"통과 입력 "+live.input.ToString("0.00"):"입력 "+(Mathf.Abs(live.input)>.001f?"ON":"OFF"));
            sample.positions[i]=actors[i].transform.position;sample.velocities[i]=live.v;sample.parameters[i]=shown.input;sample.states[i]=Mathf.Abs(live.input)>.001f?"input-active":live.v>.01f?"braking":"stopped";
            sample.rawInputs[i]=live.rawInput;sample.responseInputs[i]=live.input;
            if(delayed)values[i].text="이동 "+shown.x.ToString("0.00")+" m · 속도 "+shown.v.ToString("0.00")+" m/s\n입력 "+(live.rawInput>.5f?"ON":"OFF")+(live.rawInput>.5f&&live.input<.5f?" · 움직임 대기":live.rawInput<.5f&&live.input>.5f?" · 해제 반영 대기":" · 반응 확인");
            hit[i].transform.position=actors[i].transform.position+V(0,1.2f);Vector3 direction;float depth;sample.overlaps[i]=Physics.ComputePenetration(hit[i],hit[i].transform.position,hit[i].transform.rotation,hurt[i],hurt[i].transform.position,hurt[i].transform.rotation,out direction,out depth);
            if(cut==9)values[i].text+=(sample.overlaps[i]?" · 목표 접촉":" · 목표 앞 거리 확인");
        }
    }
    void OnePose(GameObject actor,string name,float time){var clip=Clip(ActorClipPath(name));Pose(actor,name,Mathf.Clamp(time,0,Mathf.Max(0,clip.length-Dt)));}
    public override void Build(){
        if(slug!="DS02"||!int.TryParse(cutId,out cut))throw new InvalidOperationException("DS02-only stage: "+slug+"/"+cutId);
        camera.transform.position=V(0,5.5f,-17);camera.transform.LookAt(V(0,2.1f));camera.orthographicSize=5.6f;
        BuildMovement();FlushPoses();CalibrateFeet();GroundFeet();
    }
    public override void Apply(float seconds){ApplyMovement(Mathf.Max(0,seconds));FlushPoses();GroundFeet();RecordFraming();}
    void RecordFraming(){
        sample.rendererViewportMin=new Vector2[actors.Count];sample.rendererViewportMax=new Vector2[actors.Count];sample.rendererWithinFrame=new bool[actors.Count];
        for(int i=0;i<actors.Count;i++){
            var low=new Vector2(float.PositiveInfinity,float.PositiveInfinity);var high=new Vector2(float.NegativeInfinity,float.NegativeInfinity);bool inFront=true;
            foreach(var renderer in actors[i].GetComponentsInChildren<Renderer>(false)){
                if(!renderer.enabled)continue;var b=renderer.bounds;
                for(int j=0;j<8;j++){
                    var p=camera.WorldToViewportPoint(b.center+Vector3.Scale(b.extents,V((j&1)==0?-1:1,(j&2)==0?-1:1,(j&4)==0?-1:1)));
                    low=Vector2.Min(low,new Vector2(p.x,p.y));high=Vector2.Max(high,new Vector2(p.x,p.y));inFront &= p.z>0;
                }
            }
            sample.rendererViewportMin[i]=low;sample.rendererViewportMax[i]=high;
            sample.rendererWithinFrame[i]=inFront&&low.x>=0&&low.y>=0&&high.x<=1&&high.y<=1;
        }
    }

}
}
