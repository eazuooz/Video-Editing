// H03. The burst and the moving witness use the same simulation clock as the contact log.
using System;
using UnityEngine;
using V=UnityEngine.Vector3;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;

namespace Yamyam.Effects {
public static class BlastStudy {
    enum Test { Full, FireOnly, NoFlash, Snow, SnowInk, NoSmoke, Abrupt, NoEmbers,
        HitEarly, CrossLate, Shake, Ground, Isolated, Hazard }
    static readonly string[] names=Enum.GetNames(typeof(Test));
    const int Start=38, LiveFrames=7;
    const float Radius=1.85f, PodRadius=.32f;
    static float Ease(float u)=>SmoothStep(0,1,Clamp01(u));
    static float Unit(int i)=>Repeat(Sin(7.241f*i+11.2f)*1456.72f,1);
    static void Oval(V p,float a,float b,int c,float alpha=1)=>Disc(p,a,b,C(c,alpha),C(c,alpha));
    static void Star(V p,float s,float a) {
        for(int j=0;j<4;j++){
            var tip=Ray(j*90,s*(j%2==0?.68f:1));
            var side=Ray(j*90+90,s*.14f);
            Tri(p-side,p+side,p+tip,C(0xffffdf,a));
        }
    }

    static void Coast(float t, bool snow, bool ground, bool isolated){
        group=0;
        if(isolated){
            Area(-10,-6,10,6,C(0x131e35),C(0x26354a));
            return;
        }
        int sky=snow?0xedfaff:0x171746;
        int dusk=snow?0xfffafa:0xb76a91;
        Area(-10,-3,10,6,C(sky),C(dusk));
        Area(-10,-6,10,-3,C(dusk),C(0x492f63));
        if(!snow)for(int i=0;i<106;i++){
            V at=new V(Unit(i*3)*20-10,5.6f-Unit(i*3+1)*6.5f);
            float size=.012f+Unit(i*3+2)*.029f;
            if(i%10==0)Star(at,.093f,.72f);
            else Oval(at,size,size,0xfefbe3,.72f);
        }
        V moon=new V(6.23f,2.21f);
        Disc(moon,2.78f,2.78f,C(0xffe69a,.44f),C(0xffe69a,0));
        Disc(moon,1.02f,1.02f,C(0xfff4c6),C(0xffc997));
        for(int i=0;i<4;i++){
            var p=moon+Ray(113*i,.44f+.065f*i);
            Oval(p,.13f,.10f,0xd19292,.33f);
        }
        for(int j=0;j<6;j++) {
            var p=new V(-9.2f+j*3.51f+.16f*t,Unit(23+j)*2.3f+.06f);
            var cloud=C(snow?0xfff7f2:0xe797a7,.47f);
            Disc(p,1.96f,.09f,cloud,cloud);
            Disc(p+new V(.81f,.11f),.72f,.072f,cloud,cloud);
        }
        for(int layer=0;layer<3;layer++){
            var low=C(new[]{0x604178,0x372d5e,0x1b2144}[layer]);
            var high=C(new[]{0xbb6a8a,0x73467b,0x403367}[layer]);
            for(int i=-5;i<=5;i++){
                float z=i*2.24f-layer*t*.09f;
                float peak=-1.42f-layer*.73f+1.1f*Unit(14*i+layer)+.017f*z*z;
                var p=new V(z,peak);
                Tri(p,p+new V(-4,-6),p+new V(-.68f,-6),high);
                Tri(p,p+new V(-.68f,-6),p+new V(4,-6),low);
            }
        }
        var sea=C(0x232047);
        Area(-10,-6,10,-3.81f,C(0xad6b93),sea);
        for(int i=0;i<68;i++){
            var p=new V(10-Unit(i+360)*20,-3.9f-Unit(i+55)*1.75f);
            float w=.15f+.43f*Unit(i+260);
            Segment(p,p+new V(w,0),.033f,C(Abs(p.x-6)<1.12f?0xffc17a:0xe388aa,.37f+.19f*Cos(7*t+i)));
        }
        if(ground) {
            group=2;
            for(int i=-8;i<=8;i++){
                float x=i*1.53f;
                Area(x,-6,x+1.54f,-.36f,C(0x2a243f),C(0x151b33));
                Area(x,-.64f,x+1.51f,-.32f,C(0x84677b),C(0x534264));
                Area(x,-.38f,x+1.51f,-.32f,C(0xffbd70),C(0xffbd70));
                Area(x+.12f,-1.01f,x+.65f,-.9f,C(0x85ddd4),C(0x368da4));
            }
        }
    }

    static void Plane(float time,float x,bool ground){
        group=0;
        var p=new V(-5.91f,(ground?1.68f:0)+.21f*Sin((time-Start/(float)Fps)*4));
        var dark=C(0x111a35);
        var metal=C(0xd4faf3);
        V tip=p+new V(1.21f,0);
        float flame=.32f+.19f*Sin(time*37);
        Tri(p+new V(-1,.20f),p+new V(-1,-.20f),p+new V(-1.33f-flame,0),C(0x66e6ee));
        Tri(p+new V(-.74f,0),p+new V(-1.33f,.72f),p+new V(-.99f,.72f),C(0xff7353));
        Tri(p+new V(-.35f,.11f),p+new V(-.64f,.61f),p+new V(.72f,.05f),dark);
        Disc(p+new V(.12f,.11f),.48f,.217f,C(0xedfffa),C(0x47bfdf));
        Tri(tip,p+new V(-1.09f,.17f),p+new V(-.89f,-.33f),dark);
        Tri(tip,p+new V(-1.04f,.13f),p+new V(-.78f,-.128f),metal);
        Tri(p+new V(.25f,-.034f),p+new V(-1.18f,-.69f),p+new V(-.53f,-.014f),C(0xf05f4f));
        Segment(p-new V(.29f,.14f),p-new V(.83f,.44f),.048f,metal);
        if(x>=tip.x&&x<0){
            var travel=new V(x,ground?-.356f*x:0);
            Segment(travel+new V(-.67f,ground?.238f:0),travel,.065f,C(0xff9150));
            Oval(travel,.185f,.092f,0xfffcaf);
        }
        if(x<0){
            var center=new V(.28f,0);
            Oval(center,.36f,.36f,0x331c47);
            Oval(center,.275f,.275f,0xf65c61);
            Ring(center,.232f,.045f,C(0xffd89d));
            for(int j=0;j<3;j++){
                float a=j*120+time*97;
                Segment(center+Ray(a,.33f),center+Ray(a,.55f),.135f,dark);
                Oval(center+Ray(a,.56f),.113f,.113f,0xffbf4c);
            }
        }
    }

    static void Flash(int age,Test pass){
        bool stark=pass==Test.Snow;
        if(age<0||age>=21||pass==Test.NoFlash||pass==Test.FireOnly)return;
        group=1;
        float power=1-Ease(age/18f);
        var p=V.zero;
        Disc(p,3.4f,3.4f,C(0xff9657,power),C(0xff5c34,0));
        float r=.44f+age*.214f;
        var front=C(0xffeeb7,1-Ease(age/21f));
        if(pass==Test.Ground)Segment(new V(-r,-.23f),new V(r,-.23f),.13f,front);
        else Ring(p,r,.108f,front);
        if(age>=7)return;
        group=2;
        for(int j=0;j<16;j++){
            var dir=Ray(j*22.5f+3,1);
            if(pass==Test.Ground&&dir.y<0)continue;
            float length=(j%4==0?4.55f:j%2==0?2.96f:1.95f)*(.56f+.44f*power);
            var side=new V(-dir.y,dir.x)*(.068f+.11f*power);
            if(!stark)Tri(-side*1.8f,side*1.8f,dir*(length+.18f),C(0x301638,power));
            Tri(-side,side,dir*length,C(0xffffff,power));
        }
        Oval(p,.98f*power,.98f*power,0xfffff1,power);
    }

    static void Fire(int age,Test pass) {
        if(age<0||age>47)return;
        bool ground=pass==Test.Ground;
        float radius=Radius*(.18f+.82f*Ease(age/10f))*(1-Ease((age-16)/32f));
        float rise=ground?.64f*radius:0;
        V origin=V.up*(rise+age*.011f);
        group=1;
        Disc(origin,2.1f*radius,2.1f*radius,C(0xff5b17,.9f),C(0xff7d43,0));
        group=2;
        for(int layer=0;layer<3;layer++){
            var edge=C(layer==0?0xc83b28:layer==1?0xff9022:0xffe850);
            var core=C(layer==0?0xff8b30:layer==1?0xffe944:0xfffdc3);
            float size=radius*(1-layer*.238f);
            for(int j=0;j<11;j++){
                float a=j*360f/11+age*1.7f+12f*Unit(j)+layer*15;
                float lobe=size*(.54f+.23f*Unit(j+2));
                V at=origin+Ray(a,lobe);
                float w=size*(.41f+.115f*Sin(.14f*age+j*2.1f));
                if(ground)at.y=Max(w-.28f,at.y);
                Disc(at,w,w,core,edge);
                V tip=origin+Ray(a+.6f*age,lobe+(1.32f+.63f*Unit(7*j+31))*w);
                if(ground)tip.y=Max(-.27f,tip.y);
                Tri(at+Ray(a-90,.66f*w),at+Ray(a+90,.66f*w),tip,edge);
            }
            Disc(origin,size*.73f,size*.75f,core,core);
        }
        if(pass!=Test.FireOnly)for(int j=0;j<30;j++){
            float angle=j*137.507f;
            float u=age/(22+24*Unit(j));
            if(u>1)continue;
            var d=Ray(angle,1);
            if(ground)d.y=Abs(d.y);
            float s=1-Pow(1-u,2);
            V p=d*(2.06f+2.06f*Unit(j+354))*s+V.down*u*u;
            if(ground&&p.y<-.21f)continue;
            Segment(p,p-d*(.34f*(1-u)),.024f+.075f*(1-u),C(j%3==0?0xff7131:0xffec9c));
        }
    }

    static void Smoke(int age,Test pass){
        if(pass==Test.FireOnly||pass==Test.NoSmoke||age<11||age>=99)return;
        if(pass==Test.Abrupt&&age>=42)return;
        bool ground=pass==Test.Ground;
        group=2;
        for(int j=0;j<17;j++){
            float u=(age-11-Unit(j+52)*9)/80f;
            if(u<=0||u>=1)continue;
            float power=Ease(u*5)*(1-Ease((u-.33f)/.67f));
            float r=(.36f+.68f*Unit(32+j))*power;
            V p=Ray(j*137.5f,(.41f+.98f*Unit(j))*(1+u))+
                new V(.7f*u*u,2.42f*u+1.1f*u*u);
            if(ground)p.y=Abs(p.y)+.72f;
            float alpha=1-Ease((u-.3f)/.7f);
            Oval(p,r,r,0x261e38,alpha);
            Disc(p+new V(-.1f,.14f)*r,.84f*r,.8f*r,C(0x39263d,alpha),C(0x503650,alpha));
            if(u<.34f) {
                float w=r*(1-u/.34f);
                Oval(p+V.down*.35f*r,w,.69f*w,0xee5721,alpha);
                Oval(p+V.down*.48f*r,w*.72f,.43f*w,0xffb63c,alpha);
            }
        }
    }
    static void Embers(int age,Test pass){
        if(age<28||age>113||pass==Test.FireOnly||pass==Test.NoEmbers||pass==Test.Abrupt)return;
        group=2;
        for(int j=0;j<28;j++){
            float u=(age-28-j*1.9f)/34;
            if(u<0||u>=1)continue;
            V pos=Ray(13*j+.3f*age,.67f+.96f*Unit(j+87))+V.up*(1.2f*u+.014f*age);
            if(pass==Test.Ground)pos.y=Abs(pos.y)+.28f;
            float size=Sin(u*PI);
            if(j%5==0)Star(pos,.26f*size,.9f);
            else Oval(pos,size*.05f,size*.084f,0xffd160);
        }
    }
    static int firstTouch;
    static void Witness(Test pass,int age,bool live,out float x,out bool inside,out bool touched) {
        bool visible=pass==Test.HitEarly||pass==Test.CrossLate||pass==Test.Hazard;
        x=(pass==Test.HitEarly?3.34f:7.88f)-.275f*age;
        V pos=new V(x,.06f);
        inside=visible && pos.sqrMagnitude<=(Radius+PodRadius)*(Radius+PodRadius);
        touched=live && inside;
        if(touched&&firstTouch<0)firstTouch=age;
        if(!visible||Abs(x)>10.6f)return;
        group=2;
        if(pass==Test.Hazard&&live)Ring(V.zero,Radius,.046f,C(0xff5367));
        if(firstTouch>=0&&age>=firstTouch+2) {
            float elapsed=(age-firstTouch-2)/18f;
            if(elapsed<1)for(int j=0;j<9;j++) {
                var chip=pos+Ray(j*40,elapsed*1.38f);
                Oval(chip,.082f,.082f,0xff9776,1-elapsed);
            }
            return;
        }
        for(int j=0;j<4;j++){
            var dir=Ray(age*3+j*90,1);
            Segment(pos+dir*.3f,pos+dir*.55f,.12f,C(0x083654));
        }
        Oval(pos,.395f,.395f,0x142942);
        Oval(pos,PodRadius,PodRadius,touched?0xff4455:0x35edca);
        Oval(pos,.16f,.16f,0x152145);
        Oval(pos+new V(-.046f,.054f),.071f,.071f,0xe9ffff);
    }

    static void Pose(int k,int i){
        var pass=(Test)k;
        if(i==0)firstTouch=-1;
        int age=i-Start;
        bool live=age>=0&&age<LiveFrames;
        bool isolated=pass==Test.Isolated;
        float t=i/(float)Fps;
        float shake=pass==Test.Shake&&age>=0&&age<18?.29f*Sin(age*.66f)*Exp(-.16f*age):0;
        cam.transform.position=new V(shake,-shake*.58f,-10);
        Coast(t,pass==Test.Snow||pass==Test.SnowInk,pass==Test.Ground,isolated);
        if(!isolated)Plane(t,.162f*age,pass==Test.Ground);
        Fire(age,pass);
        Flash(age,pass);
        Smoke(age,pass);
        Embers(age,pass);
        Witness(pass,age,live,out var x,out var inside,out var touched);
        meta.WriteLine(FormattableString.Invariant($"{k},{pass},{i},{age},{live},{x:F4},{inside},{touched},{shake:F5}"));
    }
    public static void Record(){
        Capture("H03",Environment.GetEnvironmentVariable("YAM_BLAST_TAKE"),"blast.mp4",
            names,"shot,test,frame,age,live,x,inside,touch,shake",Pose,new[]{0,34,39,43,49,61,78,97,122,156});
    }
}
}
