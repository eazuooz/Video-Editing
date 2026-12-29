using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V = UnityEngine.Vector3;

namespace Yamyam.Concepts {
public static class LiftStudy {
    const int Start=25, Again=82;
    const float Deck=-3.79f, Gate=6.35f, Stop=7.35f;
    static float Height(int f,float v,float g,bool boost){
        float t=Max(0,f-Start)/60f;
        float lift=boost?7.1f*Max(0,f-Again)/60f:0;
        // Stop the sample when it reaches the receiver.
        float tMax=(v+(boost ? 7.1f : 0))/g;
        float peak=v*tMax-.5f*g*tMax*tMax+(boost?7.1f*(tMax-(Again-Start)/60f):0);
        if(t>tMax && peak>=Stop)return Stop;
        return Clamp(v*t-.5f*g*t*t+lift,0,Stop);
    }
    static void Tower(float x,Color ink){
        Area(x-2.4f,-4.57f,x+2.4f,4.76f,C(0x18283b),C(0x0d1c2a));
        Color rail=C(0x485769);
        for(int dir=-1;dir<=1;dir+=2) {
            float edge=x+dir*2.4f;
            Segment(new V(edge,Deck),new V(edge,4.76f),.06f,rail);
            for(int j=0;j<=16;j++) {
                float y=Deck+j*.5f;
                Segment(new V(edge,y),new V(edge-dir*(j%2==0?.34f:.15f),y),.048f,rail);
            }
        }
        Area(x-2.4f,Deck-.73f,x+2.4f,Deck-.52f,rail,rail);
        Area(x-1.22f,Deck-.5f,x+1.22f,Deck-.435f,ink,ink);
        float line=Deck+Gate;
        for(int i=0;i<12;i++){
            float left=x-2.37f+.4f*i;
            Segment(new V(left,line),new V(left+.24f,line),.06f,C(0xfade8d));
        }
    }
    static void Capsule(V p,Color ink,int fire,int f){
        if(fire>=0 && fire<25) {
            float power=(1-fire/25f)*Min(1,(p.y-Deck)/.87f);
            V tip=p-V.up*.39f;
            V end=tip-V.up*(1.5f+.15f*Sin(1.3f*f))*power;
            Tri(tip+V.left*.23f,tip+V.right*.23f,end,ink);
            Tri(tip+V.left*.14f,tip+V.right*.14f,V.Lerp(tip,end,.75f),C(0xfff8cf));
            Disc(tip,.96f*power,1.4f*power,C(0xffdd93,.33f),C(0xffdd93,0));
        }
        for(int s=-1;s<=1;s+=2) {
            V a=p+V.right*s*.34f;
            Tri(a+V.up*.23f,a-V.up*.35f,a+new V(s*.34f,-.42f),ink);
        }
        Segment(p-V.up*.29f,p+V.up*.12f,.76f,C(0xecebdc));
        Disc(p+V.up*.13f,.38f,.44f,C(0xf6f6e6),C(0xc7d4da));
        Segment(p+new V(-.37f,-.31f),p+new V(.37f,-.31f),.155f,ink);
        Disc(p+V.up*.13f,.235f,.235f,C(0x405367),C(0x071729));
        Disc(p+new V(-.038f,.184f),.125f,.125f,C(0xe9ffff),C(0x439bbf));
    }
    static void Pose(int take,int f){
        Area(-10,-6,10,6,C(0x0d1c2b),C(0x08121f));
        for(int side=0;side<2;side++) {
            float x=side==0?-3.55f:3.55f;
            Color tint=C(side==0?0xff9e61:0x48e5ce);
            bool boost=take==0 && side==1;
            float g=take==1 && side==1?4:7.6f;
            float speed=take==0?7.7f:6;
            float y=Height(f,speed,g,boost);
            Tower(x,tint);
            for(int j=Start;j<f;j+=9) {
                float h=Height(j,speed,g,boost);
                if(h<=0 || h>=Stop)continue;
                V p=new V(x-1.29f,Deck+h);
                Tri(p+new V(-.09f,.09f),p+new V(-.09f,-.09f),p+new V(.11f,0),tint);
            }
            if(boost && f>=Again){
                float pulse=Height(Again,speed,g,true)+Deck;
                Color marker=C(0xffeb9e);
                Disc(new V(x+1.25f,pulse),.18f,.18f,marker,marker);
                Segment(new V(x+1.25f,pulse),new V(x+1.25f,pulse+.72f),.09f,marker);
                Tri(new V(x+1,pulse+.57f),new V(x+1.50f,pulse+.57f),new V(x+1.25f,pulse+.90f),marker);
            }
            if(y>=Gate)Disc(new V(x,Deck+y),1.56f,1.5f,C(0xffeea7,.6f),C(0xffeea7,0));
            Capsule(new V(x,Deck+y),tint,boost&&f>=Again?f-Again:f-Start,f);
            meta.WriteLine(FormattableString.Invariant($"{take},{f},{side},{g},{speed},{boost},{y},{y>=Gate}"));
        }
    }
    public static void Record(){
        Capture("N07",Environment.GetEnvironmentVariable("YAM_LIFT_TAKE"),"lift.mp4",
            new[]{"boost","gravity"},"take,frame,side,gravity,speed,boost,height,clear",Pose,new[]{15,30,52,82,95,111,121,141,165,220});
    }
}
}
