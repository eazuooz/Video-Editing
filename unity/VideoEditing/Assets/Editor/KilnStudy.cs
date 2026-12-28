using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V=UnityEngine.Vector3;

namespace Yamyam.Effects {
// Compare density at a fixed physical opening. All test loops run for exactly four seconds.
public static class KilnStudy {
    enum View {Torch,Wide,Tongues,Detail,BladeOne,BladeSync,BladeVar,BladeFast,BladeFine,CoarseRock,FineRock,RockDust}
    static float Rand(int i)=>Repeat(Sin(i*6.741f+5)*1568.72f,1);
    static void Plank(float x,float y,float w,float h,int high,int low){
        Area(x-w/2,y-h/2,x+w/2,y+h/2,C(high),C(low));
    }
    static void SetWall(float light){
        Plank(0,0,20,12,0x0a1c2c,0x110c19);
        for(int j=-4;j<=7;j++)
            for(int i=-5;i<=5;i++){
                float x=i*2.21f+(j%2)*1.105f,y=j*.91f;
                int hue=Rand(j*7+i)>.5f?0x314056:0x283851;
                Plank(x,y,2.18f,.87f,hue,0x1c263d);
                Plank(x,y-.41f,2.1f,.033f,0x162030,0x100e17);
            }
        foreach(float x in new[]{-5.53f,5.53f}){
            Plank(x,.44f,.97f,10,0x284550,0x253548);
            Plank(x,.44f,.71f,10,0x182d40,0x101528);
            Plank(x,3.94f,1.19f,.44f,0x8e7062,0x3c3b43);
            for(int i=0;i<=10;i++)
                Plank(x,-2.57f+i*.6f,i%5==0?.64f:.29f,.035f,0xd8ccaa,0xc9af90);
        }
        Disc(new V(0,-1.87f),6.6f,6.5f,C(0xfa4b1d,light),C(0x843623,0));
        Plank(0,-4.39f,20,2.26f,0x182135,0x1c1d32);
        Disc(new V(0,-3.9f),6,.72f,C(0xff9334,light*.48f),C(0x6c2523,0));
    }
    static void Pot(){
        Quad(new V(-4.4f,-2.6f),new V(4.4f,-2.6f),new V(3.54f,-3.8f),new V(-3.54f,-3.8f),C(0x212438),C(0x0b0f1a));
        for(int i=-4;i<=4;i++){
            float x=i*.79f;
            Segment(new V(x*1.11f,-2.73f),new V(x,-3.72f),.124f,C(0x46546a));
        }
        Plank(0,-2.68f,9.08f,.24f,0xd48f58,0x4e4151);
        Plank(0,-3.8f,7.57f,.22f,0x4d5565,0x101623);
    }
    static void Sword(){
        Quad(new V(-3.36f,-1.2f),new V(4.7f,-1.2f),new V(3.69f,-1.65f),new V(-3.36f,-1.65f),C(0xffde83),C(0xff6841));
        Quad(new V(-3.36f,-1.65f),new V(3.69f,-1.65f),new V(2.92f,-2.11f),new V(-3.36f,-2.11f),C(0x6c719d),C(0x25304e));
        Plank(-4.36f,-1.65f,1.69f,.42f,0xb05648,0x65323a);
        Plank(-3.43f,-1.65f,.27f,1.95f,0xffcb76,0xa35239);
        Plank(-5.19f,-1.65f,.29f,.65f,0xe6ae57,0xa15329);
        Disc(new V(-3.43f,-1.65f),.29f,.29f,C(0xf8cc61),C(0x8f4631));
        for(int i=0;i<5;i++)Segment(new V(-4.99f+.27f*i,-1.41f),new V(-4.87f+.27f*i,-1.89f),.091f,C(0x582239));
    }
    // Tapered strips follow a common phase at the base. The tip lags as each pulse rises.
    static void Flame(float x,float y,float w,float height,float clock,int seed,bool simple){
        float phase=clock+seed*.732f;
        float h=height*(.91f+.068f*Sin(phase)+.022f*Sin(3*phase));
        for(int layer=0;layer<3;layer++){
            V a=default,b=default;
            Color prev=Color.clear;
            for(int j=0;j<=24;j++){
                float q=j/24f;
                float t=q*(1-.247f*layer);
                float wave=phase-t*5;
                float sway=.109f*Sin(wave+.5f)+.067f*Cos(wave*1.93f);
                float offset=sway*t*w*(simple?.86f:1.79f);
                float r=w*(1-.28f*layer)*(1-q)*(.47f+.23f*Sin(q*PI));
                if(!simple)r*=.95f+Sin(7*PI*t-phase)*.12f;
                V center=new V(x+offset,y+t*h);
                var l=center-V.right*r;
                var right=center+V.right*r;
                int col=layer==0?0xf04a22:layer==1?0xff9932:0xfff5a1;
                var now=C(col,(1-Pow(q,4))*(layer==0?.82f:.92f));
                if(j>0)Quad(a,b,right,l,prev,now);
                a=l;b=right;prev=now;
            }
        }
    }
    static void Sparks(float time,int count,bool blade){
        group=1;
        for(int i=1;i<=count;i++){
            float age=Repeat(Rand(i+201)+time*(Rand(i+105)<.5f?4:6),1);
            float r=(.018f+.035f*Rand(i+64))*(1-age*.8f);
            float x=(blade?.51f:0)+(Rand(i)-.5f)*7.25f;
            float h=(blade?4.68f:5.75f)*age;
            V pos=new V(x+(.2f+.23f*age)*Sin(age*7+i),h-(blade?1.24f:2.65f));
            float a=1-age*age;
            Disc(pos,r*4,r*5,C(0xff6127,.68f*a),C(0xff3414,0));
            Segment(pos,pos+new V(.046f*Sin(i+8*age),r*3.62f),r*1.6f,C(0xffed74,a));
        }
    }
    static void Rocks(int n,float time){
        const float g=16f;
        float t=Max(0,time*4-.65f);
        int total=n==0?9:n==1?81:144;
        for(int j=0;j<total;j++){
            int side=j%2==0?1:-1;
            float r=n==0?.52f:n==1?.17f:j<81?.17f:.064f;
            int width=n==0?3:9;
            float x=2.95f*((j%width+.5f)/width-.5f);
            float y=-2.62f+r*1.1f+(j/width%width)*(2.97f/width);
            var initial=new V(x,y);
            float up=3+Rand(j+478)*4.55f;
            float hit=(up+Sqrt(up*up+2*g*(y+2.62f-r)))/g;
            float v=Min(t,hit);
            V pos=initial+new V(side*v*(1.15f+Rand(j)*2.69f),up*v-.5f*g*v*v);
            float angle=45+side*v*(105+Rand(j+14)*288);
            V P(int i)=>pos+Ray(angle+90*i,1.37f*r);
            Quad(P(0),P(1),P(2),P(3),C(0xaca9b2),C(0x636778));
            Tri(P(0),P(1),pos,C(0xe5d3c2));
            if(t>0&&t<.2f)Disc(pos,r*2,r*2,C(0xffbe63,.24f*(1-t/.2f)),C(0xff963d,0));
        }
    }
    static void Pose(int k,int f){
        var kind=(View)k;
        float t=f/240f;
        bool blade=k>=4&&k<9;
        bool rock=k>=9;
        int count=k==0||k==1||k==4?1:k==2?5:k==3?11:k==8?17:7;
        float step=(k==7?7:4)*2*PI*t;
        int sparks=k==3||k==8?78:k==6||k==7?34:0;
        SetWall(rock?.045f:k==0?.1f:.33f+.015f*Sin(step));
        if(rock)Rocks(k-9,t);
        else {
            float width=k==0?.83f:7.25f;
            float high=k==0?1.47f:blade?3.3f:5.7f;
            float y=blade?-1.33f:-2.69f;
            for(int jj=0;jj<count;jj++){
                float x=width*((jj+.5f)/count-.5f)+(blade?.41f:0);
                int seed=k==5?0:jj;
                float h=high*(seed==0?1:.63f+.37f*Rand(seed+50));
                Flame(x,y,width/count*(count==1?1:1.25f),h,step,seed,count==1);
            }
            Sparks(t,sparks,blade);
        }
        group=2;
        if(blade)Sword();else Pot();
        meta.WriteLine(FormattableString.Invariant($"{k},{kind},{f},{(rock?0:count)},{sparks},{(rock?k==9?9:k==10?81:144:0)}"));
    }
    public static void Record(){
        Capture("H09",Environment.GetEnvironmentVariable("YAM_KILN_TAKE"),"kiln.mp4",Enum.GetNames(typeof(View)),
            "k,mode,f,tongues,sparks,stones",Pose,new[]{0,24,39,43,52,68,77,93,111,122,157,176,239});
    }
}
}
