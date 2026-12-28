// FX07. Orbit the same two-triangle image, then inspect it from above.
using System;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V=UnityEngine.Vector3;
using Q=UnityEngine.Quaternion;
using System.Collections.Generic;

namespace Yamyam.Effects {
public static class BoardStudy {
    static readonly string[] Modes={"Fixed","Facing","Frame","Hoop","Frozen","Glow",
        "Streaks","FullTilt","AxialTilt","RigidSign","TurnSign","Triangle","FollowSign","Burst","PoleSign"};
    static readonly V Center=new V(0,2.45f,0);
    static readonly Dictionary<int,Material> pigments=new Dictionary<int,Material>();
    static Transform card,rim;
    static Transform[] smoke,streak;
    static Material sphere,wire,map,fire,edges;
    const int Iron=0x293858, Mint=0x78dec4, Sun=0xffc661;

    static Transform Piece(V p,V size,int rgb,PrimitiveType shape=PrimitiveType.Cube) {
        var obj=GameObject.CreatePrimitive(shape);
        obj.transform.position=p;
        obj.transform.localScale=size;
        if(!pigments.TryGetValue(rgb,out var m)){
            bool glow=rgb==Sun||rgb==Mint||rgb==0xfff2ae;
            m=new Material(Shader.Find("Universal Render Pipeline/"+(glow?"Unlit":"Lit")));
            m.SetColor("_BaseColor",C(rgb).gamma);
            if(!glow)m.SetFloat("_Smoothness",.12f);
            pigments[rgb]=m;
        }
        obj.GetComponent<Renderer>().sharedMaterial=m;
        return obj.transform;
    }
    static Transform Barrel(V p,float d,float h,int rgb)=>Piece(p,new V(d,h*.5f,d),rgb,PrimitiveType.Cylinder);
    static Transform Rod(V a,V b,float d,int col){
        var o=Barrel((a+b)*.5f,d,(a-b).magnitude,col);
        o.up=(b-a).normalized;return o;
    }
    static void Deck(){
        cam.orthographic=true;cam.nearClipPlane=11;cam.orthographicSize=3.83f;cam.backgroundColor=C(0xffd9ae).gamma;
        RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=C(0x8a98c0).gamma;
        var key=new GameObject("Warm side key").AddComponent<Light>();
        key.type=LightType.Directional;key.transform.rotation=Q.Euler(42,141,0);
        key.color=new Color(1,.85f,.68f);key.intensity=1.45f;
        var fill=new GameObject("Water fill").AddComponent<Light>();
        fill.type=LightType.Directional;fill.transform.rotation=Q.Euler(23,-54,0);
        fill.color=new Color(.58f,.83f,1);fill.intensity=1.15f;
        Piece(new V(0,-.94f,0),new V(90,.22f,90),0x297b91);
        for(int i=0;i<98;i++){
            float a=i*2.4f,d=6.2f+Repeat(i*3.28f,18);
            Piece(new V(d*Cos(a),-.818f,d*Sin(a)),new V(.26f+.54f*(1+Cos(i)),.012f,.083f),i%5==0?Sun:0x69babb);
        }
        for(int i=0;i<30;i++){
            float a=i*PI/15;
            var p=new V(18*Cos(a),-3+Cos(i*1.3f),18*Sin(a));
            var o=Piece(p,new V(6,7,5),i%2==0?0x7e8eaa:0x647d92);
            o.rotation=Q.Euler(13+i,23*i,28+i);
            if(i%3==0)for(int j=-1;j<2;j++)
                Piece(new V(p.x+j*1.25f,3.3f+Cos(i)+.22f*Cos(j*PI),p.z),new V(2.8f,1.1f+.43f*Cos(j*PI),1),0xfff2ae,PrimitiveType.Sphere);
        }
        Barrel(V.down*.42f,10.6f,.8f,Iron);
        for(int i=-10;i<=10;i++){
            float z=i*.48f;
            Piece(new V(0,.01f,z),new V(2*Sqrt(26-z*z),.07f,.456f),i%3==0?0xa0634b:0xc67c50);
        }
        for(int i=0;i<48;i++){
            V p=Q.Euler(0,7.5f*i,0)*new V(5.13f,.044f,0);
            var o=Piece(p,new V(.31f,.16f,.68f),Iron);
            o.rotation=Q.Euler(0,7.5f*i,0);
            if(i%4==0){
                Barrel(p,.29f,1.02f,0x435075);
                Barrel(p+V.up*.55f,.32f,.09f,Sun);
                Barrel(p+V.up*.68f,.16f,.22f,Mint);
            }
        }
        Barrel(V.up*.16f,3.74f,.32f,Iron);
        Barrel(V.up*.32f,3.65f,.036f,Mint);
        Barrel(V.up*.36f,3.59f,.055f,0x536388);
        Barrel(V.up*.41f,2.99f,.09f,Iron);
        rim=new GameObject("Rigid brass gimbal").transform;
        rim.position=Center;
        V End(int j)=>Center+new V(Cos(j*PI/24)*1.86f,Sin(j*PI/24)*1.86f,0);
        for(int j=0;j<48;j++)Rod(End(j),End(j+1),.106f,0xffaf40).SetParent(rim,true);
        foreach(int sign in new[]{-1,1}){
            var p=Center+V.right*(1.86f*sign);
            Piece(p,V.one*.37f,Iron,PrimitiveType.Sphere).SetParent(rim,true);
            Barrel(p+V.up*.1f,.25f,.11f,Sun).SetParent(rim,true);
        }
    }
    static Color Paint(int key,float x,float y){
        float d=Sqrt(x*x+y*y);
        if(key==1||key==4||key==5){
            float edge=Max(Abs(x),Abs(y));
            if(key==4 && edge>.938f)return edge>.984f?C(0x132541):C(0xa1ffe4);
            if(edge>.963f)return C(Mint);
            if(key==5&&Abs(x+y)<.027f)return C(Sun);
            if(key==4){
                return C(0x132541,.24f);
            }
            if(d>1)return C(0x17355d,.28f);
        }
        if(key==3){
            float angle=Atan2(y,x);
            float flame=.83f+.072f*Cos(angle*6)+.035f*Sin(angle*9);
            float r=d/flame;
            var tint=Color.Lerp(C(0xfffbc3),C(0xff983c),SmoothStep(0,1,(r-.24f)*2));
            return Color.Lerp(tint,C(0xf45328,0),SmoothStep(0,1,(r-.65f)*3.4f));
        }
        if(d>1)return Color.clear;
        if(key==2){
            if(d>.95f)return C(0x3c2945);
            if(d>.85f)return C(0xffc76a);
            float s=.58f*(1-Abs(x)/.54f);
            if(Abs(y-.11f)<s)return C(x*y>0?0xfafbd7:Mint);
            if(y<-.55f&&y>-.64f&&Abs(x)<.29f)return C(0xffd788);
            return C(0x174463);
        }
        float z=Sqrt(Max(0,1-d*d)),lit=Clamp01(-.36f*x+.77f*y+.48f*z);
        float spot=Pow(Max(0,-.32f*x+.4f*y+.8588f*z),64);
        var c=Color.Lerp(C(0x142343),C(0x37b6be),lit*lit);
        c=Color.Lerp(c,C(0xc1faff),SmoothStep(0,1,(.46f-z)*2.2f));
        c=Color.Lerp(c,C(0xffffff),Clamp01(1.85f*spot));
        if(key==5&&d>.9f)return C(0x257799);
        return c;
    }
    static Material CardMaterial(int key){
        const int r=512;
        var mapTex=new Texture2D(r,r,TextureFormat.RGBA32,true){wrapMode=TextureWrapMode.Clamp};
        var data=new Color32[r*r];
        for(int y=0;y<r;y++)for(int x=0;x<r;x++)data[y*r+x]=Paint(key,(x+.5f)*2/r-1,(y+.5f)*2/r-1).gamma;
        mapTex.SetPixels32(data);
        mapTex.Apply(true,true);
        var m=new Material(Shader.Find("Universal Render Pipeline/Unlit"));
        m.SetTexture("_BaseMap",mapTex);
        m.SetFloat("_Cull",0);m.SetFloat("_Surface",1);
        m.SetFloat("_ZWrite",0);m.SetFloat("_SrcBlend",(int)BlendMode.SrcAlpha);m.SetFloat("_DstBlend",(int)BlendMode.OneMinusSrcAlpha);
        m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
        m.SetOverrideTag("RenderType","Transparent");m.renderQueue=3000;
        return m;
    }
    static Material triangles;
    static Transform Panel(Material m,float extent){
        var g=GameObject.CreatePrimitive(PrimitiveType.Quad);
        if(g.GetComponent<MeshFilter>().sharedMesh.triangles.Length!=6)throw new Exception("Expected two triangles");
        g.GetComponent<Renderer>().sharedMaterial=m;
        g.transform.position=Center;
        g.transform.localScale=new V(extent,extent,1);
        return g.transform;
    }
    static void Build(){
        Deck();
        sphere=CardMaterial(0);wire=CardMaterial(1);map=CardMaterial(2);fire=CardMaterial(3);
        edges=CardMaterial(4);triangles=CardMaterial(5);
        card=Panel(sphere,3.12f);
        smoke=new Transform[9];streak=new Transform[27];
        for(int j=0;j<smoke.Length;j++)smoke[j]=Panel(fire,2);
        for(int j=0;j<streak.Length;j++)streak[j]=Piece(Center,V.one, j%2==0?Sun:0xfff2ae);
    }
    static void Blast(int take,int i,Q view){
        int clock=take==13?i:50;
        float age=Clamp01((clock-18)/107f);
        bool lit=clock>=18&&clock<125;
        for(int j=0;j<smoke.Length;j++){
            var t=smoke[j];
            t.gameObject.SetActive(lit);
            float a=j*2*PI/8;
            float d=j==8?0:2.95f*Sqrt(age);
            t.position=Center+new V(d*Cos(a),d*Sin(a)*.82f+d*.27f,d*Sin(3*a+.48f)*.86f);
            t.rotation=take==4?Q.identity:view;
            float size=(j==8?5.22f:2.77f)*Pow(1-age,.86f);
            t.localScale=new V(size,size,1);
            t.GetComponent<Renderer>().sharedMaterial=take==4?edges:fire;
        }
        for(int j=0;j<streak.Length;j++){
            var t=streak[j];
            t.gameObject.SetActive(lit&&(take==6||take==13));
            V dir=new V(Cos(j*2.4f),Sin(j*2.4f),.65f*Sin(j*1.62f)).normalized;
            t.position=Center+dir*(3.92f+1.41f*Cos(j))*Sqrt(age)+V.down*2.2f*age*age;
            t.up=dir;
            t.localScale=new V(.047f,(1-age)*(.39f+.36f*Abs(Cos(j*4))),.047f);
        }
    }
    static void Pose(int k,int f){
        if(card==null)Build();
        float u=SmoothStep(0,1,(f-18)/188f);
        bool particles=k==4||k==5||k==6||k==13;
        bool tilt=k==7||k==8||k==12||k==14;
        bool fixedPlane=k==0||k==4||k==9||k==11;
        bool sign=k==9||k==10||k==12||k==14;
        if(k==11)u*=.43f;
        float yaw=tilt?26:k==13?0:90*u;
        float pitch=tilt?80*u:k==11?0:9;
        Q look=Q.Euler(pitch,yaw,0);
        cam.transform.SetPositionAndRotation(Center-look*V.forward*22,look);
        card.gameObject.SetActive(!particles);
        rim.gameObject.SetActive(k==3);
        var follow=(k==8||k==14)?Q.Euler(0,yaw,0):look;
        card.rotation=fixedPlane?Q.identity:follow;
        card.GetComponent<Renderer>().sharedMaterial=k==2?wire:k==11?triangles:sign?map:sphere;
        if(particles)Blast(k,f,look);
        else{
            foreach(var t in smoke)t.gameObject.SetActive(false);
            foreach(var t in streak)t.gameObject.SetActive(false);
        }
        Vector3 Point(V v)=>cam.WorldToScreenPoint(card.TransformPoint(v));
        var dx=Point(V.right*.5f)-Point(V.left*.5f);
        var dy=Point(V.up*.5f)-Point(V.down*.5f);
        float area=Abs(dx.x*dy.y-dx.y*dy.x);
        float normal=Abs(V.Dot(cam.transform.forward,card.forward));
        if(!particles&&Abs(area/Max(1,3.12f*3.12f*540*540/(3.83f*3.83f))-normal)>.002f)
            throw new Exception("check projected size");
        meta.WriteLine(FormattableString.Invariant($"{k},{Modes[k]},{f},{yaw:F3},{pitch:F3},{dx.magnitude:F3},{dy.magnitude:F3},{area:F1},{normal:F5}"));
    }
    public static void Record(){
        Capture("H07",Environment.GetEnvironmentVariable("YAM_BOARD_TAKE"),"boards.mp4",Modes,
            "k,mode,f,yaw,pitch,width,height,area,facing",Pose,new[]{0,27,48,60,76,95,112,126,140,161,185,206,239});
    }
}
}
