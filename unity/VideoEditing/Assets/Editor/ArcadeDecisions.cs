using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V = UnityEngine.Vector3;

namespace Yamyam.Specials {
// Original timing experiments. 100 pixels per unit, 60 samples per second.
public static class ArcadeDecisions {
    static readonly Color sky = C(0x14273c), deep = C(0x0c1c2b), grid = C(0x315066);
    static readonly Color mint = C(0x75e7cc), gold = C(0xffcd71), coral = C(0xff8264), snow = C(0xf8f8df);
    static readonly string[] names = { "intercept", "coast", "return", "release", "layers" };

    static void Node(V p,float r,Color c) {
        Disc(p,2*r,2*r,C(0xfee9bb,.24f),C(0x152637,0));
        Disc(p,r,r,snow,c);
        Ring(p,r+.07f,.03f,c);
    }
    static void Arrow(V a,V b,Color c) {
        Segment(a,b,.056f,c);
        V d = (b-a).normalized;
        V n = new V(-d.y,d.x);
        Tri(b,b-d*.32f+n*.16f,b-d*.32f-n*.16f,c);
    }
    static void Read(int k,int i,int side,float a,float b) {
        meta.WriteLine(FormattableString.Invariant($"{k},{i},{side},{a:F5},{b:F5}"));
    }
    static void Grid(float x) {
        for(int i=-4;i<=4;i++) {
            Segment(new V(x+i,-4.7f),new V(x+i,4.7f),.012f,grid);
            Segment(new V(x-4.3f,i),new V(x+4.3f,i),.012f,grid);
        }
    }
    // Equal travel distance to a moving beacon. The right emitter leads by exactly 72 frames.
    static void Intercept(float x,int i,int side) {
        Grid(x);
        float dx = (i-108)/40f;
        float aim = side==0 ? 0 : 1.8f;
        float u = Clamp01((i-108)/72f);
        Color c = side==0 ? gold : mint;
        V p = new V(x+aim,-3+6*u), q = new V(x+dx,3);
        Area(x+aim-.51f,-3.7f,x+aim+.51f,-3.48f,c,grid);
        for(int j=0;j<=16;j++) {
            V r = new V(x+aim,-3+.375f*j);
            Disc(r,.042f,.042f,c,c);
        }
        if(i<=180)Node(p,.15f,snow);
        if(i>=108)Ring(new V(x,3),.44f,.032f,grid);
        if(i>=180) {
            if(side==1) Ring(new V(x+aim,3),.39f+.74f*Clamp01((i-180)/43f),.08f,mint);
            else {
                V mark = new V(x,3);
                for(int dir=-1;dir<=1;dir+=2)
                    Segment(mark+new V(-.28f,-dir*.28f),mark+new V(.28f,dir*.28f),.086f,coral);
            }
        }
        Node(q,.29f,c);
        Read(0,i,side,dx,aim);
    }
    // A turn changes orientation. Acceleration is a separate input.
    static void Coast(float x,int i,int side) {
        Grid(x);
        float t=i/60f,turn=SmoothStep(0,90,InverseLerp(45,90,i));
        V At(float s)=>new V(x-3.3f+1.5f*s,-1.8f+side*.8f*Pow(Max(0,s-1.5f),2));
        V p=At(t), dir=Ray(turn,1);
        for(int j=0;j<i;j+=6)Disc(At(j/60f),.048f,.048f,snow,snow);
        Color c=side==0 ? gold : mint;
        Ring(p,.39f,.07f,c);
        Arrow(p,p+dir*.99f,c);
        if(side==1 && i>=90)Disc(p-dir*.75f,.13f,.39f,snow,coral);
        Read(1,i,side,p.x-x,p.y);
    }
    // Return to a gate before it closes. A longer detour reaches it 56 frames later.
    static void Return(float x,int i,int side) {
        float edge=x-3.25f, far=side==0?6:4, travelled=i/14f;
        for(int j=-1;j<=1;j++) {
            Area(edge-.47f,j*2.8f-.52f,edge+7.1f,j*2.8f+.52f,grid,sky);
            for(int l=1;l<=6;l++)
                Disc(new V(edge+l,j*2.8f),.056f,.056f,snow,snow);
        }
        float d=Max(0,far-Abs(travelled-far));
        bool locked=i>=140;
        Color c=locked?coral:mint;
        Segment(new V(edge,-.89f),new V(edge,.89f),.11f,c);
        Area(edge,4.18f,edge+6.55f,4.4f,grid,grid);
        if(!locked)Area(edge,4.18f,edge+6.55f*(1-i/140f),4.4f,mint,c);
        if(side==0 && locked)d=Max(d,.55f);
        if(side==1 && travelled>=2*far)d=Max(-.69f,2*far-travelled);
        for(int j=1;j<=far;j++)if(travelled>=j)Disc(new V(edge+j,0),.13f,.13f,gold,gold);
        Node(new V(edge+d,0),.26f,side==0 ? gold : snow);
        Read(2,i,side,d,140-i);
    }
    // Horizontal and dropped signals leave from the same origin.
    static void Release(float x,int i,int side) {
        Grid(x);
        float t=Clamp01((i-32)/160f);
        V At(float u)=>new V(x-3+6*u,2-(side==1?5*u*u:0));
        V goal=new V(x+3,side==0?2:-3);
        Ring(goal,.58f,.075f,gold);
        for(int j=0;j<=32*t;j++)Disc(At(j/32f),.045f,.045f,mint,mint);
        Node(At(t),.21f,mint);
        Read(3,i,side,At(t).x-x,At(t).y);
    }
    static void Layers(int i) {
        float t=i/60f;
        Area(-10,-6,10,6,C(0x253756),C(0xf5ae7b));
        Disc(new V(3.3f,2.67f),1.23f,1.23f,C(0xffefa6),C(0xffd88b));
        for(int j=0;j<3;j++) {
            float shift=(j==0?.45f:j==1?1.5f:4f)*t;
            Color c=C(j==0?0x7e718a:j==1?0x42516b:0x172e41);
            if(j<2) {
                for(int m=-5;m<11;m++) {
                    float x=m*3.87f-shift;
                    float y=(j==0?1.4f:-.24f)+1.22f*Sin(m*38.4f);
                    Tri(new V(x-8,-5.5f),new V(x,y),new V(x+8,-5.5f),c);
                }
            } else {
                Area(-10,-6,10,-3.56f,c,deep);
                for(int m=-4;m<11;m++) {
                    float x=m*2.93f-shift;
                    float h=1.86f+.61f*Cos(m*34);
                    Area(x-.076f,-3.7f,x+.076f,-2.6f,c,c);
                    for(int l=0;l<3;l++) {
                        float y=-3.22f+l*h*.31f, w=.88f-.19f*l;
                        Tri(new V(x-w,y),new V(x,y+.77f*h),new V(x+w,y),c);
                    }
                }
            }
            float px=7-shift;
            Segment(new V(px,2.31f-2.73f*j),new V(px,2.93f-2.73f*j),.046f,snow);
            Node(new V(px,2.93f-2.73f*j),.155f,j==2?mint:gold);
            Read(4,i,j,px,shift);
        }
    }
    static void Pose(int k,int i) {
        if(k==4){Layers(i);return;}
        Area(-10,-6,10,6,sky,deep);
        for(int side=0;side<2;side++) {
            float x=side==0?-4.8f:4.8f;
            switch(k) {
                case 0: Intercept(x,i,side);break;
                case 1: Coast(x,i,side);break;
                case 2: Return(x,i,side);break;
                case 3: Release(x,i,side);break;
            }
        }
        Segment(new V(0,-5.4f),new V(0,5.4f),.042f,grid);
    }
    public static void Record() {
        Capture("S01",Environment.GetEnvironmentVariable("YAM_ARCADE_TAKE"),"decisions.mp4",
             names,"test,frame,lane,a,b",Pose,new[]{0,45,90,108,114,139,140,158,180,192,225,239});
    }
}
}
