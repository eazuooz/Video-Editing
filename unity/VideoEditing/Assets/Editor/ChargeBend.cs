using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V = UnityEngine.Vector3;

namespace Yamyam.Concepts {
public static class ChargeBend {
    // Compare a premature release with one at the exit. The second run
    // changes only the strength of the boost on the two training sleds.
    const float Radius=3.30f, Half=1.22f;
    const int Enter=58, Exit=183;
    static readonly V pivot=new(.37f,-.87f);
    static V Corner(float a,float width=0) => pivot+Ray(180-a,Radius+width);
    static void Lane(V basePos,float w,float offset,int color){
        Color tint=C(color);
        V prev=basePos+Corner(0,offset);
        Segment(prev+V.down*5,prev,w,tint);
        for(int i=1;i<=60;i++){
            V next=basePos+Corner(i*1.5f,offset);
            Segment(prev,next,w,tint);
            prev=next;
        }
        Segment(prev,prev+V.right*5,w,tint);
    }
    static void Track(V o) {
        Lane(o,Half*2+.12f,0,0x253952);
        for(int s=-1;s<=1;s+=2){
            Lane(o,.085f,s*Half,0x92a7b7);
            for(int i=0;i<18;i++){
                V a=o+Corner(i*5,s*(Half-.11f));
                V b=o+Corner(i*5+5,s*(Half-.11f));
                Segment(a,b,.16f,i%2==0?C(0xff8552):C(0xfceace));
            }
        }
        Color mark=C(0x72869c);
        for(int i=0;i<9;i++)Segment(o+Corner(i*10),o+Corner(i*10+4),.048f,mark);
        for(int j=0;j<8;j++){
            Segment(o+Corner(0)+V.down*j*.63f,o+Corner(0)+V.down*(j*.63f+.33f),.05f,mark);
            Segment(o+Corner(90)+V.right*j*.63f,o+Corner(90)+V.right*(j*.63f+.33f),.05f,mark);
        }
        for(int j=0;j<3;j++) {
            V v=o+Corner(90)+V.right*(1.83f+j*.64f);
            for(int s=-1;s<=1;s+=2)Segment(v+V.up*s*.64f,v+V.right*.3f,.11f,C(0x408998));
        }
        for(int j=0;j<6;j++) {
            V b=o+Corner(0,Half+0.33f)+V.down*(j*.65f+.27f);
            Segment(b,b+V.down*.3f,.12f,C(0xffbf67));
        }
    }
    struct Sample {
        public V pos;
        public float heading, charge;
        public bool hit, boosting;
    }
    static Sample Motion(int f,int release,float boost) {
        var a=new Sample();
        float ratio=Clamp01((Min(release,f)-Enter)/(float)(Exit-Enter));
        float turn=90*ratio;
        a.pos=Corner(turn)-V.up*Max(0,Enter-f)*.071f;
        a.heading=90-turn-19*Sin(PI*ratio);
        a.charge=f<release?ratio:0;
        if(f>=release) {
            float d=(f-release)/60f;
            float distance=d*2.02f+boost*ratio*(d-.16f*(1-Exp(-d/.16f)));
            V forward=Ray(90-turn,1);
            float stop=(Corner(90,Half-.61f).y-a.pos.y)/Max(.001f,forward.y);
            a.pos+=forward*Min(stop,distance);
            a.hit=distance>=stop;
            a.boosting=!a.hit;
            a.heading=90-turn-19*Sin(PI*ratio)*Max(0,1-d*5);
        }
        return a;
    }
    static void Sled(V p,float angle,bool boosted,Color accent){
        V f=Ray(angle,1),s=Ray(angle+90,1);
        Disc(p+new V(.05f,-.18f),.87f,.65f,C(0x010914,.9f),C(0x010914,0));
        for(int i=-1;i<=1;i+=2) {
            V b=p+s*.32f*i;
            Tri(b+f*.20f,b-f*.6f+s*.15f*i,b-f*.46f-s*.24f*i,accent);
            if(boosted)Tri(b-f*.47f+s*.09f,b-f*.47f-s*.09f,b-f*1.22f,C(0x97ffe3));
        }
        Tri(p+f*.79f,p-f*.50f+s*.39f,p-f*.50f-s*.39f,C(0xfef7d4));
        Tri(p+f*.46f,p-f*.38f+s*.27f,p-f*.38f-s*.27f,accent);
        Disc(p-f*.07f,.198f,.198f,C(0x8de9fb),C(0x15384d));
        Disc(p-f*.02f+s*.04f,.075f,.075f,C(0xffffff),C(0xa3e6ff));
    }
    static void Pose(int experiment,int f) {
        Area(-10,-6,10,6,C(0x111d31),C(0x09141f));
        for(int side=0;side<2;side++) {
            V origin=new V(side==0?-4.8f:4.8f,0);
            int release=experiment==0 && side==0?112:Exit;
            float boost=experiment==1 && side==0 ? .07f : 1.18f;
            Track(origin);
            Color accent=C(side==0?0xf39e4f:0x15d9af);
            Sample now=Motion(f,release,boost);
            for(int j=Max(0,f-56);j<f;j+=2){
                V a=origin+Motion(j,release,boost).pos;
                V b=origin+Motion(Min(f,j+2),release,boost).pos;
                if((b-a).sqrMagnitude>.00001f)Segment(a,b,.09f,accent);
            }
            if(now.hit) {
                V p=origin+now.pos;
                for(int j=0;j<5;j++)Segment(p+Ray(25+j*33,.71f),p+Ray(25+j*33,.96f),.09f,C(0xffba46));
            }
            Sled(origin+now.pos,now.heading,now.boosting,accent);
            Area(origin.x-.84f,-2.92f,origin.x+3.74f,-2.62f,C(0x36485c),C(0x26374b));
            if(now.charge>0)Area(origin.x-.84f,-2.92f,origin.x-.84f+4.58f*now.charge,-2.62f,accent,accent);
            meta.WriteLine(FormattableString.Invariant($"{experiment},{f},{side},{release},{boost},{now.pos.x},{now.pos.y},{now.heading},{now.charge},{now.hit}"));
        }
        Segment(new V(0,-5.4f),new V(0,5.4f),.048f,C(0x0f1922));
    }
    public static void Record(){
        Capture("N06",Environment.GetEnvironmentVariable("YAM_BEND_TAKE"),"corner.mp4",
            new[]{"release","boost"},"take,frame,side,release,boost,x,y,heading,charge,hit",Pose,new[]{25,58,103,112,146,162,182,197,215,238});
    }
}
}
