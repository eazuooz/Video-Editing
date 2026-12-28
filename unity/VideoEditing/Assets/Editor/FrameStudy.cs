// FX04. Compare particle timing against the very same imported cast and landing clips.
using System;
using System.Linq;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V=UnityEngine.Vector3;

namespace Yamyam.Effects {
public static class FrameStudy {
    const string Root="Assets/ThirdParty/KayKitAdventurers/";
    static readonly string[] Takes={"CastBody","CastStar","CastTrail","CastFull","LandBody","LandDust","LandFull","LandLate"};
    static GameObject actor;
    static Yamyam.Filming.SampledSkins skins;
    static AnimationClip cast,land;
    static Transform hand,foot;
    static void Set(){
        var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"Knight.fbx");
        var cloth=AssetDatabase.LoadAssetAtPath<Texture2D>(Root+"knight_texture.png");
        if(!prefab || !cloth)throw new FileNotFoundException(Root);
        var clips=AssetDatabase.LoadAllAssetsAtPath(Root+"Knight.fbx").OfType<AnimationClip>().ToArray();
        cast=clips.Single(c=>c.name=="Spellcast_Shoot");
        land=clips.Single(c=>c.name=="Jump_Land");
        actor=UnityEngine.Object.Instantiate(prefab);
        if(actor.TryGetComponent<Animator>(out var anim))anim.enabled=false;
        var parts=actor.GetComponentsInChildren<Transform>(true);
        hand=parts.Single(t=>t.name=="hand.r");
        foot=parts.Single(t=>t.name=="foot.r");
        foreach(var p in parts)if(p.name.Contains("Sword")||p.name.Contains("Shield"))p.gameObject.SetActive(false);
        var material=new Material(Shader.Find("Universal Render Pipeline/Lit"));
        material.SetTexture("_BaseMap",cloth);material.SetFloat("_Smoothness",.26f);
        foreach(var item in actor.GetComponentsInChildren<Renderer>(true))
            item.sharedMaterials=item.sharedMaterials.Select(m=>material).ToArray();
        skins=new Yamyam.Filming.SampledSkins(actor);
        // Sampled skins must keep the import scale. Match the stage to the actor.
        cam.orthographicSize=5.4f/Scale;
        GameObject.Find("Test scene").transform.localScale=V.one/Scale;
        cam.backgroundColor=new Color32(20,29,52,255);
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=new Color(.59f,.67f,.88f);
        RenderSettings.fog=false;RenderSettings.skybox=null;
        var key=new GameObject("Key").AddComponent<Light>();
        key.type=LightType.Directional;key.shadows=LightShadows.None;
        key.transform.rotation=Quaternion.Euler(35,-32,0);
        key.color=new Color(1,.92f,.82f);key.intensity=1.45f;
        RenderSettings.sun=key;
        var rim=new GameObject("Rim").AddComponent<Light>();
        rim.type=LightType.Directional;rim.shadows=LightShadows.None;
        rim.transform.rotation=Quaternion.Euler(18,144,0);
        rim.color=new Color(.42f,.78f,1);rim.intensity=1.75f;
    }
    const float Ground=-3.38f,Scale=3.25f;
    static V Sample(bool spell,int tick) {
        var clip=spell?cast:land;
        clip.SampleAnimation(actor,Clamp(tick/60f,0,clip.length));
        // The pre-landing fall covers the height above the start of the landing clip.
        float h=!spell && tick<0?(-tick)*.152f:0;
        actor.transform.SetPositionAndRotation(new V(spell?-3.3f:0,Ground+h,0)/Scale,Quaternion.Euler(0,spell?119:107,0));
        return (spell?hand:foot).position*Scale;
    }
    static void Glint(V p,float r,Color c) {
        for(int j=0;j<4;j++)Tri(p+Ray(90*j,.94f*r),p+Ray(90*j+45,.24f*r),p+Ray(90*j-45,.24f*r),c);
        Disc(p,.2f*r,.2f*r,c,c);
    }
    static void Spell(int k,int age,V palm,V launch) {
        if(age< -13 || age>38)return;
        group=1;
        if(k==3) {
            float u=Clamp01((age+13)/13f);
            float w=Clamp01(1-age/11f);
            var p=age<0?palm:launch;
            float r=.26f+.71f*u+.042f*Max(0,age);
            Ring(p,r,.061f,C(0x59eaff,Min(1,u*2)*w));
            for(int i=0;i<8;i++)Glint(p+Ray(45*i+age*4,r),.24f*u*w,C(0xf8ebae,u*w));
            Disc(p,r,r,C(0x79dcff,.78f*u*w),C(0x417dff,0));
        }
        if(age<0)return;
        V shot=launch+new V(.318f,.037f)*age;
        if(k>=2){
            float len=Min(age,12)*.318f;
            V end=shot-new V(len,len*.116f);
            for(int j=0;j<2;j++){
                var w=V.up*(j==0?.32f:.115f);
                var col=C(j==0?0x317efe:0x80f5ff);
                Quad(shot+w,shot-w,end,end,col,new Color(col.r,col.g,col.b,0));
            }
            for(int j=0;j<23;j++) {
                float t=(j*6.37f+age*.57f)%14;
                if(t>age)continue;
                V p=shot-new V(.318f,.037f)*t+V.up*.066f*t*Sin(j*3.43f);
                Glint(p,.125f*(1-t/15),C(0xa4eafa));
            }
        }
        Disc(shot,.98f,.98f,C(0x299dff),C(0x3366ff,0));
        Glint(shot,.61f,C(0xfff8cc));
        Disc(shot,.22f,.22f,C(0xffffff),C(0x9fffff));
    }
    static void Land(int k,int age){
        if(age<0||age>=46)return;
        float t=age/45f;
        float u=1-(1-t)*(1-t);
        for(int side=-1;side<=1;side+=2) {
            for(int j=0;j<10;j++){
                float s=(j*17%11)/10f;
                float r=(.2f+.26f*Sin(j*7.1f+2)+.12f)*Sin(PI*Pow(t,.74f));
                V p=new V(side*(.54f+u*(1.9f+s*2.8f)),Ground+.07f+r*.6f+(.18f+s*.64f)*u);
                Disc(p,r*1.44f,r,C(0xf3dbb9,.78f*(1-t)),C(0xc5906b,.19f*(1-t)));
            }
            if(k>=6){
                for(int j=0;j<12;j++){
                    float v=.133f+.102f*Cos(j*17.9f);
                    float y=age*(v-.0062f*age);
                    if(y<0)continue;
                    V p=new V(side*(.73f+age*(.115f+.064f*Sin(j*4.6f))),Ground+y);
                    float a=j*80+age*14;
                    V b=p+Ray(a,.183f),c=p+Ray(a+120,.106f),d=p+Ray(a+218,.144f);
                    Tri(b,c,d,C(0xbe724e));
                    Tri(b,c,p,C(0xffe491));
                }
                if(age<8){
                    float g=1-age/8f;
                    V origin=new V(.54f*side,Ground+.08f);
                    group=1;
                    Tri(origin,origin+new V(2.9f*side,.035f),origin+new V(.5f*side,.37f*g),C(0xfda736,g));
                    group=0;
                }
            }
        }
    }
    static void Pose(int k,int tick){
        if(actor==null)Set();
        bool spell=k<4;
        int step=tick-(spell?24:42);
        int launchTick=13;
        int age=step-(spell?launchTick:12)-(k==7?12:0);
        V launch=Sample(spell,launchTick);
        V palm=Sample(spell,step);
        skins.Refresh();
        Segment(new V(-9.6f,Ground),new V(9.6f,Ground),.021f,C(0x647996,.6f));
        if(k>0 && spell)Spell(k,age,palm,launch);
        if(k>4)Land(k,age);
        meta.WriteLine(FormattableString.Invariant($"{k},{Takes[k]},{tick},{step},{age},{palm.x:F4},{palm.y:F4},{hand.position.x*Scale:F4},{hand.position.y*Scale:F4}"));
    }
    public static void Record(){
        try {
            Capture("H04",Environment.GetEnvironmentVariable("YAM_FRAME_TAKE"),"timing.mp4",Takes,
                "shot,test,frame,step,age,x,y,handX,handY",Pose,
                new[]{24,31,37,40,45,49,52,54,58,67,76,91});
        } finally {skins?.Dispose();skins=null;}
    }
}
}
