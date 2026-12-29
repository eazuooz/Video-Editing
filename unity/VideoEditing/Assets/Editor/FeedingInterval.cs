using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V = UnityEngine.Vector3;

namespace Yamyam.Concepts {
public static class FeedingInterval {
    // Experiment one varies the time spent on each pear. Experiment two
    // varies the rate of the clock while both animals start with a full meal.
    const float Soil=-1.38f;
    const int First=52, Step=44;
    static readonly Color Ink=C(0x192230), Stem=C(0x417156);
    static void Dot(V p,float r,Color paint) => Disc(p,r,r,paint,paint);
    static void Branch(float x){
        V center=new V(x,Soil-.55f);
        Disc(center,4.29f,.62f,C(0xa2c970),C(0x3e8352));
        Segment(center+new V(-4,-.08f),center+new V(4,.03f),.085f,Stem);
        for(int j=-3;j<=3;j++) {
            V stem=center+V.right*j*.86f;
            Segment(stem,stem+new V(.62f,-.4f),.05f,Stem);
            Segment(stem,stem+new V(.42f,.34f),.05f,Stem);
        }
    }
    static void Pet(float x,float lean,int frame){
        float breath=.04f*Sin(frame*.074f);
        V p=new V(x+lean*.17f,Soil+1.03f+breath-.055f*lean);
        Disc(new V(x,Soil-.17f),1.95f,.24f,C(0x142819,.7f),C(0x142819,0));
        for(int j=-1;j<=1;j++){
            V toe=new V(x+j*1.13f,Soil-.17f);
            V knee=toe+new V(-.25f+j*.12f,.47f);
            Segment(p+new V(j*.71f,-.29f),knee,.145f,Ink);
            Segment(knee,toe,.142f,Ink);
            Disc(toe,.17f,.074f,Ink,Ink);
        }
        Disc(p+V.down*.22f,1.58f,.86f,Ink,Ink);
        V head=p+new V(1.16f+.16f*lean,.07f-.51f*lean);
        for(int s=-1;s<=1;s+=2){
            V start=head+new V(.18f*s,.51f);
            V end=start+Ray(79-29*s+Sin(frame*.105f+s)*6-lean*17,.67f);
            Segment(start,end,.084f,Ink);
            Dot(end,.118f,Ink);
        }
        Disc(head,.782f,.768f,C(0x414d55),Ink);
        V eye=head+new V(.34f,.12f);
        if(frame%161<153 && lean<.92f){
            Dot(eye,.207f,C(0xfff4dc));
            Dot(eye+new V(.063f,-.027f),.123f,Ink);
            Dot(eye+new V(.109f,.017f),.048f,Color.white);
        } else {
            Segment(eye+new V(-.18f,-.05f),eye+new V(.13f,-.05f),.073f,Color.white);
        }
        Disc(head+new V(.2f,-.235f),.163f,.08f,C(0xfa9880),C(0xf36f55));
        V shell=p+new V(-.31f,.19f);
        Disc(shell,1.554f,1.238f,Ink,Ink);
        Disc(shell,1.473f,1.17f,C(0xff7652),C(0xbc342a));
        foreach(var s in Spots)Dot(shell+s,.238f,Ink);
        Disc(shell+new V(-.73f,.81f),.36f,.129f,C(0xffe4bb),C(0xffa27e,.1f));
    }
    static readonly V[] Spots={new(-1,-.19f),new(-.23f,.47f),new(.69f,-.14f),new(-.26f,-.68f),new(.68f,.69f)};
    static void Pear(float left,int pieces) {
        if(pieces<=0)return;
        // After each bite the cut edge rests at the mouth.
        float x=left;
        for(int j=0;j<pieces;j++){
            float size=.39f+.12f*j;
            Disc(new V(x+.19f,Soil-.12f),.40f,.11f,C(0x203419,.72f),C(0x203419,0));
            Area(x,Soil-.05f,x+.418f,Soil+size,C(0xfff6c8),C(0xffce75));
            Segment(new V(x,Soil-.06f),new V(x+.422f,Soil-.06f),.135f,C(0x9ec941));
            x+=.42f;
        }
        Tri(new V(x,Soil-.07f),new V(x,Soil+.27f+pieces*.12f),new V(x+.36f,Soil+.03f),C(0xeabd68));
    }
    static int Bites(int side,int f) => f<First ? 0 : side==0?4:Min(4,1+(f-First)/Step);
    static void Pose(int take,int frame){
        Area(-10,-6,10,6,C(0x203c46),C(0x102228));
        for(int side=0;side<2;side++){
            float x=side==0?-4.8f:4.8f;
            Color accent=C(side==0?0xffbf77:0x87ecd1);
            for(int j=0;j<12;j++){
                V a=new V(x+Sin(j*2.5f)*3.5f,Cos(j*3.51f)*3.9f);
                Disc(a,.24f+j*.055f,.24f+j*.055f,C(0xfff0ac,.089f),C(0x71cb94,0));
            }
            Branch(x);
            int eaten=take==0?Bites(side,frame):4;
            int span=take==0?1:side==0?60:30;
            int energy=take==0?eaten:Max(0,4-frame/span);
            int near=Clamp(RoundToInt((frame-First)/(float)Step),0,side==0||take!=0?0:3);
            int delta=frame-First-Step*near;
            float lean=take==1?0:SmoothStep(1,0,Abs(delta)/19f);
            Pear(x+1.105f,4-eaten);
            Pet(x-1.13f,lean,frame);
            if(take==0 && delta>=0 && delta<14){
                float q=delta/14f;
                for(int j=0;j<3;j++)
                    Dot(new V(x+1.07f,Soil+.36f)+Ray(65+j*22,.27f+.73f*q)+V.down*q*q,.082f*(1-q),C(0xffffcd));
            }
            for(int j=0;j<4;j++){
                float a=x-2.68f+j*1.38f;
                Color paint=j<energy?accent:C(0x39545a);
                Area(a,-3.58f,a+1.22f,-3.18f,paint,paint);
            }
            if(take==1){
                V dial=new V(x+2.23f,1.55f);
                Ring(dial,.73f,.079f,energy>0?accent:C(0xff7565));
                Segment(dial,dial+Ray(90-360f*frame/span,.51f),.095f,Color.white);
                Dot(dial,.086f,Color.white);
            }
            meta.WriteLine(FormattableString.Invariant($"{take},{frame},{side},{eaten},{span},{energy},{lean}"));
        }
        Segment(new V(0,-4),new V(0,4),.044f,C(0x62807a));
    }
    public static void Record(){
        Capture("N08",Environment.GetEnvironmentVariable("YAM_FEED_TAKE"),"meal.mp4",
            new[]{"bites","clock"},"take,frame,side,bites,interval,energy,lean",Pose,new[]{16,49,52,66,95,118,120,155,184,225});
    }
}
}
