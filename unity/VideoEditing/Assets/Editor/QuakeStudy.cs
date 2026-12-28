// FX05. A fixed blow against an anvil with 16 versions of the camera track.
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V=UnityEngine.Vector3;

namespace Yamyam.Effects {
public static class QuakeStudy {
    static readonly string[] Takes={"Still","Small","HoldAim","DoubleAim","AimNear","AimFar",
        "Tiny","Medium","Large","Rumble","Back","BackAdjusted","Narrow","NarrowAdjusted","Slide","Reduced"};
    const int Contact=84;
    static readonly V lamp=new V(-3.55f,2.35f,-1.35f), beacon=new V(9.7f,5.98f,16), face=new V(0,1.2f,0);
    static readonly Dictionary<int,Material> paints=new Dictionary<int, Material>();
    static readonly Transform[] flakes=new Transform[38];
    static Transform ram;
    static Light heat;
    static Transform Part(V p,V s,int rgb,float turn=0,PrimitiveType type=PrimitiveType.Cube){
        var obj=GameObject.CreatePrimitive(type);
        var t=obj.transform;
        t.position=p; t.localScale=s; t.rotation=Quaternion.Euler(0,turn,0);
        if(!paints.TryGetValue(rgb,out var m)){
            bool glow=rgb==0xffef92||rgb==0xff8c41||rgb==0xffe9ca;
            m=new Material(Shader.Find("Universal Render Pipeline/"+(glow?"Unlit":"Lit")));
            m.SetColor("_BaseColor",C(rgb).gamma);
            if(!glow)m.SetFloat("_Smoothness",.13f);
            paints[rgb]=m;
        }
        obj.GetComponent<Renderer>().sharedMaterial=m;
        return t;
    }
    static Transform Drum(V p,float d,float h,int rgb)=>Part(p,new V(d,h*.5f,d),rgb,0,PrimitiveType.Cylinder);
    static Light Lamp(V p,float intensity,float range){
        var l=new GameObject("Flame").AddComponent<Light>();
        l.type=LightType.Point; l.range=range; l.color=new Color(1,.52f,.18f);l.intensity=intensity;
        l.transform.position=p;
        return l;
    }
    static void Harbour(){
        cam.orthographic=false;
        cam.backgroundColor=C(0xf3ac96).gamma;
        var sky=GameObject.CreatePrimitive(PrimitiveType.Quad);
        sky.transform.position=new V(0,0,70);
        sky.transform.localScale=new V(160,80,1);
        var gradient=new Texture2D(1,160,TextureFormat.RGB24,false);
        gradient.wrapMode=TextureWrapMode.Clamp;
        for(int i=0;i<160;i++){
            float a=InverseLerp(74,145,i);
            var warm=Color.Lerp(C(0xffdfaa),C(0xffa691),SmoothStep(0,1,2.4f*a));
            gradient.SetPixel(0,i,Color.Lerp(warm,C(0x597dbb),SmoothStep(0,1,(a-.27f)*1.35f)).gamma);
        }
        gradient.Apply();
        var paint=new Material(Shader.Find("Universal Render Pipeline/Unlit"));
        paint.SetTexture("_BaseMap",gradient);
        sky.GetComponent<Renderer>().sharedMaterial=paint;
        RenderSettings.ambientMode=AmbientMode.Flat;
        RenderSettings.ambientLight=C(0x909bbf).gamma;
        var sun=new GameObject("Late afternoon").AddComponent<Light>();
        sun.type=LightType.Directional;sun.transform.rotation=Quaternion.Euler(37,145,0);
        sun.color=new Color(1,.82f,.62f);sun.intensity=1.38f;
        sun.shadows=LightShadows.Soft;sun.shadowStrength=.57f;
        var fill=new GameObject("Cool bounce from the water").AddComponent<Light>();
        fill.type=LightType.Directional;fill.transform.rotation=Quaternion.Euler(26,-27,0);
        fill.color=new Color(.7f,.86f,1);fill.intensity=1.12f;
        Part(new V(0,-.94f,25),new V(180,.2f,46),0x4697aa);
        for(int i=0;i<85;i++){
            float z=4+Repeat(i*2.9181f,21);
            Part(new V(Sin(i*11.71f)*z,-.834f,z),new V(.35f+Abs(Sin(i))*1.45f,.012f,.1f),i%4==0?0xffe396:0x82c2c4);
        }
        for(int i=0;i<36;i++){
            var p=new V(i*2-35,-2.4f,31+Cos(i)*3);
            var rock=Part(p,new V(6,6,6),i%2==0?0x706686:0x877193);
            rock.rotation=Quaternion.Euler(i*9,i*22,40);
            if(i%5==1){
                var center=new V(p.x,10+3*Sin(i*2),35);
                for(int j=-1;j<=1;j++)Part(center+new V(j*1.65f,.37f*Cos(j*2),0),
                    new V(3.8f,.78f+.74f*Cos(j),1),0xffe9ca,0,PrimitiveType.Sphere);
            }
        }
        const int red=0xc64846, cream=0xffe4b4, metal=0x284061;
        for(int i=0;i<12;i++){
            var rock=Part(new V(10+Cos(i*1.91f)*3,-.5f,17+Sin(i)*2),new V(4,2,4),i%2==0?0x595474:0x473f63);
            rock.rotation=Quaternion.Euler(4*i,21*i,24);
        }
        for(int i=0;i<5;i++)Drum(beacon+V.up*(-4.65f+.9f*i),2.23f-i*.16f,.91f,i%2==0?cream:red);
        Drum(beacon-V.up*.58f,2.38f,.23f,metal);
        Drum(beacon,1.28f,1,0xffef92);
        Drum(beacon+V.up*.57f,2,.22f,metal);
        for(int i=0;i<4;i++)Drum(beacon+V.up*(.78f+i*.19f),1.92f-i*.47f,.21f,red);
        for(int i=0;i<6;i++)Drum(beacon+new V(.69f*Cos(i*PI/3),0,.69f*Sin(i*PI/3)),.095f,1.06f,metal);
    }
    static void Forge(){
        const int iron=0x34415c, edge=0x91a1b2, dark=0x212a42, wood=0xa45636, brass=0xf1a93b;
        for(int i=-16;i<=16;i++)Part(new V(i*.7f,-.12f,-4),new V(.688f,.24f,14.8f),i%3==0?0x875044:0x9b5c42);
        for(int i=-5;i<=5;i++){
            Part(new V(i*2.1f,.56f,3.25f),new V(.21f,1.4f,.21f),0x5c3840);
            Part(new V(i*2.1f,1.24f,3.25f),new V(.26f,.09f,.26f),brass);
        }
        Part(new V(0,.91f,3.25f),new V(22,.16f,.15f),wood);
        Part(new V(0,.36f,3.25f),new V(22,.11f,.11f),wood);
        for(int i=0;i<4;i++){
            V p=new V(i==3?4.1f:-4.6f+i*.34f,i==2?1.22f:.42f,i==1?1.6f:2.1f);
            float angle=i*13;
            Part(p,new V(1,.83f,.85f),wood,angle);
            foreach(int side in new[]{-1,1}){
                Part(p+V.up*(side*.34f),new V(1.08f,.11f,.96f),0xc58048,angle);
                Part(p+Quaternion.Euler(0,angle,0)*V.right*(side*.4f),new V(.08f,.85f,.92f),dark,angle);
            }
        }
        Drum(lamp-V.up*1.3f,.15f,2.2f,iron);
        Drum(lamp-V.up*.36f,.69f,.15f,iron);
        Drum(lamp,.44f,.6f,0xffef92);
        for(int i=0;i<4;i++)Drum(lamp+new V(.245f*Cos(i*PI/2+.42f),0,.245f*Sin(i*PI/2+.42f)),.046f,.61f,iron);
        Drum(lamp+V.up*.33f,.73f,.095f,iron);
        Drum(lamp+V.up*.45f,.52f,.17f,brass);
        Drum(lamp+V.up*.6f,.21f,.15f,iron);
        Lamp(lamp+V.back*.4f,2.4f,2.7f);
        Drum(new V(0,.29f,0),1.55f,.58f,wood);
        foreach(float h in new[]{.12f,.47f})Drum(new V(0,h,0),1.59f,.1f,dark);
        Part(new V(0,.65f,0),new V(1.49f,.15f,.92f),iron,14);
        Part(new V(0,.825f,0),new V(1.14f,.3f,.65f),iron,14);
        Part(new V(0,1,0),new V(1.83f,.23f,.85f),iron,14);
        Part(new V(0,1.09f,0),new V(1.85f,.084f,.88f),edge,14);
        Part(new V(0,1.166f,0),new V(1.55f,.068f,.4f),0xff8c41,-8);
        Part(new V(1.34f,1.167f,.19f),new V(1.2f,.065f,.16f),dark,-8);
        heat=Lamp(new V(0,1.43f,-.45f),2,2.5f);
        ram=new GameObject("Hammer head").transform;
        void Bolt(V p,V s,int rgb)=>Part(p,s,rgb,-12).SetParent(ram,true);
        Bolt(new V(0,.5f,0),new V(1.2f,.85f,.87f),iron);
        Bolt(new V(0,.086f,0),new V(1.02f,.172f,.77f),edge);
        Bolt(new V(0,1.02f,0),new V(1.23f,.2f,.93f),dark);
        Bolt(new V(0,.86f,0),new V(1.25f,.13f,.92f),brass);
        Bolt(new V(0,4,0),new V(.43f,6,.43f),edge);
        Bolt(new V(0,1.26f,0),new V(.7f,.3f,.71f),iron);
        for(int i=0;i<4;i++)Bolt(Quaternion.Euler(0,-12,0)*new V((i%2-.5f)*.86f,.32f+i/2*.31f,-.44f),new V(.09f,.09f,.06f),brass);
        for(int i=0;i<flakes.Length;i++)flakes[i]=Part(V.zero,V.one*.05f,i%5<2?0xffef92:0xff8c41);
    }
    static void Strike(int f){
        float a=Clamp01((f-Contact+31f)/31f);
        int d=f-Contact;
        float t=Max(0,d)/60f;
        float bounce=.145f*Abs(Sin(24*t))*Exp(-8*t);
        ram.position=face+V.up*(2.03f*(1-a*a)+bounce+2.03f*SmoothStep(0,1,(d-21)/76f));
        heat.intensity=d<0?2:2+5.5f*Exp(-10*t);
        for(int i=0;i<flakes.Length;i++){
            float u=t-(i%4)/60f;
            V v=new V((i%2==0?1:-1)*(1.4f+4f*Abs(Cos(i*8))),1+4f*Abs(Sin(i*2.8f)),-1+.87f*Sin(i*3f));
            var p=face+new V(Sign(v.x)*.51f,0,-.35f)+u*v-10*u*u*V.up;
            var chip=flakes[i];
            chip.gameObject.SetActive(d>=0 && u>=0 && p.y>.08f && u<.6f);
            chip.position=p;chip.localScale=new V(.033f,.14f,.033f)*(1-u*1.25f);
            chip.rotation=Quaternion.LookRotation(V.forward,v-20*u*V.up);
        }
    }
    static V Kick(int k,int d){
        if(d<0||k==0)return V.zero;
        float t=d/60f;
        if(k==9){
            float weight=SmoothStep(0,1,(108-d)/25f);
            return new V(.009f*Sin(.27f*d),.041f*Cos(.38f*d),0)*weight;
        }
        if(d>65)return V.zero;
        float amp=.095f*Exp(-7.3f*t)*SmoothStep(0,1,(65-d)/9f);
        if(k==7)return new V(.76f*Sin(39*t+.9f),1.3f*Cos(48*t))*amp;
        if(k==8)return new V(-1.28f*Cos(28*t+3*t*t),1.6f*Cos(37*t)+.33f*Sin(61*t))*amp*Exp(1.8f*t);
        if(k==14)return new V(1.1f,0,0)*amp*Cos(40*t);
        if(k==6)amp*=.33f;
        if(k==15)amp*=.15f;
        return V.up*(amp*Cos(54*t));
    }
    static string Project(V p){
        V s=cam.WorldToScreenPoint(p);
        return FormattableString.Invariant($"{s.x:F3},{1080-s.y:F3}");
    }
    static void Pose(int k,int f){
        if(!ram){Harbour();Forge();}
        Strike(f);
        float distance=k==10||k==11?14:9;
        cam.fieldOfView=k==12||k==13?30:40;
        V delta=Kick(k,f-Contact);
        if(k==11)delta*=distance/9;
        if(k==13)delta*=Tan(cam.fieldOfView*.5f*Deg2Rad)/Tan(20*Deg2Rad);
        V start=new V(0,2.18f,-distance);
        V aim=start+V.forward*(k==5?27:distance);
        V eye=start+delta;
        if(k==4||k==5)eye=start;
        if(k==3)aim+=delta;
        if(k!=2)aim+=delta;
        cam.transform.position=eye;cam.transform.LookAt(aim);
        meta.WriteLine(FormattableString.Invariant($"{k},{Takes[k]},{f},{cam.fieldOfView},{eye.x:F6},{eye.y:F6},{eye.z},{aim.x:F6},{aim.y:F6},{aim.z},{Project(lamp)},{Project(face)},{Project(beacon)},{Project(aim)},{ram.position.y:F5}"));
    }
    public static void Record(){
        Capture("H05",Environment.GetEnvironmentVariable("YAM_QUAKE_TAKE"),"quake.mp4",Takes,
            "k,pattern,f,fov,ex,ey,ez,ax,ay,az,lx,ly,x,y,bx,by,tx,ty,hammer",Pose,
            new[]{0,73,83,84,88,96,118,164,210,239});
    }
}
}
