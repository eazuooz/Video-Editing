using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V = UnityEngine.Vector3;

namespace Yamyam.Specials {
// Each pair runs for four seconds at sixty frames per second.
public static class TwinCouriers {
    static readonly Color sky=C(0x172841), deep=C(0x0a1826), grid=C(0x32516b);
    static readonly Color mint=C(0x60dfc8), gold=C(0xffcc63), coral=C(0xff8274), snow=C(0xfffaea);
    static readonly string[] names={"lift","delivery","refill","scroll","sight"};

    static void Read(int test,int frame,int side,float a,float b) {
        meta.WriteLine(FormattableString.Invariant($"{test},{frame},{side},{a:F5},{b:F5}"));
    }

    static void Courier(V p,Color paint,int frame,bool upgraded=false) {
        float tail=.72f+.07f*Sin(frame*.45f);
        Tri(p+new V(-.32f,.13f),p+new V(-tail,0),p+new V(-.32f,-.13f),gold);
        Tri(p+new V(-.37f,.48f),p+new V(.28f,0),p+new V(-.37f,-.48f),paint);
        Disc(p,.55f,.19f,snow,paint);
        Disc(p+new V(.16f,.11f),.16f,.12f,sky,deep);
        if(upgraded)Ring(p,.71f,.066f,gold);
    }

    static void Light(V p,Color color) {
        Disc(p,.83f,.83f,C(0xffffd8,.25f),C(0xffca56,0));
        Ring(p,.39f,.061f,color);
        Disc(p,.21f,.21f,snow,color);
    }

    static void Lift(float x,int i,int side) {
        float p=SmoothStep(0,1,InverseLerp(60,132,i));
        float y=(side==0?1:-1)*2.23f*p;
        V ship=new V(x-1.63f,y);
        Area(x-3.87f,-3,x-3.58f,3,grid,grid);
        Disc(new V(x-3.72f,p*2.23f),.33f,.33f,gold,gold);
        for(int a=0;a<6;a++) {
            float dx=Repeat(2.9f*a-i/26f,16f);
            V pos=new V(x-2.85f+dx*.448f,2.23f);
            Disc(pos,.043f,.043f,grid,grid);
        }
        float tx=x+3.5f-i/36f;
        if(i<=185 || side!=0) Light(new V(tx,2.23f),gold);
        Courier(ship,mint,i,side==0 && i>185);
        Read(0,i,side,y,tx-x);
    }

    static void Delivery(float x,int i,int side) {
        // Same item and same crossing. Only the receiving vehicle changes.
        float step=SmoothStep(0,1,InverseLerp(32,120,i));
        float move=SmoothStep(0,1,InverseLerp(120,209,i));
        float drift=(step-move)*1.64f;
        float up=2-(side==0?drift:0);
        float down=-2+(side==1?drift:0);
        float px=x-1.3f;
        if(i<120)Light(new V(x+3.7f-i/24f,0),gold);
        Courier(new V(px,up),snow,i,side==0 && i>=120);
        Courier(new V(px,down),mint,i,side==1 && i>=120);
        Read(1,i,side,up,down);
    }

    static void Refill(float x,int i,int side) {
        // Cap the simultaneous projectiles at two. Travel time frees the next slot.
        float length=side==0?6:2;
        int flight=RoundToInt(length*15);
        float goal=x+3.28f;
        int hits=0,flying=0;
        Segment(new V(goal,-2.2f),new V(goal,2.2f),.19f,coral);
        Courier(new V(goal-length-.55f,0),mint,i);
        for(int j=0;j<2;j++) {
            int elapsed=i-j*15;
            if(elapsed<0)continue;
            hits+=elapsed/flight;
            int age=elapsed%flight;
            float pos=goal-length+age/15f;
            if(elapsed>=flight && age<7)Ring(new V(goal,0),.25f+age*.075f,.065f,gold);
            Disc(new V(pos,0),.115f,.115f,snow,gold);
            flying++;
        }
        for(int j=0;j<hits;j++) {
            float px=x-3.45f+(j%8)*.94f, y=3.8f-(j/8)*.69f;
            Area(px-.24f,y-.18f,px+.24f,y+.18f,gold,gold);
        }
        Read(2,i,side,hits,flying);
    }

    static void Scroll(float x,int i,int side) {
        float gate=side==0?3:1;
        float lead=-2.5f+Min(6.6f,i/29f);
        float scroll=Max(0,lead-gate);
        for(int j=0;j<7;j++) {
            float px=x-4+j*1.65f-scroll;
            if(Abs(px-x)<4.26f) {
                Area(px-.26f,-4.1f,px+.26f,-3.8f,grid,mint);
                Area(px-.26f,3.8f,px+.26f,4.1f,grid,mint);
            }
        }
        for(int j=-6;j<=6;j++)Segment(new V(x+gate,j*.58f),new V(x+gate,j*.58f+.22f),.046f,gold);
        Courier(new V(x+lead-scroll,1),snow,i);
        Courier(new V(x-2.84f+Min(4,i/52f)-scroll,-1),mint,i);
        Read(3,i,side,lead-scroll,scroll);
    }

    static void Sight(float x,int i,int side) {
        // The warning beacon stays in the same position. Switch only the foreground fill.
        V center=new V(x,.58f);
        float shift=SmoothStep(0,2.28f,InverseLerp(118,171,i));
        float pulse=Clamp01(1-Abs(i-91f)/30f);
        Color lamp=i>=61 && i<=120?gold:coral;
        Area(x-3.31f,-2.6f,x+3.31f,2.7f,deep,grid);
        for(int d=-1;d<=1;d+=2) {
            V mark=center+new V(d*.54f,.21f);
            Disc(mark,.23f+.23f*pulse,.23f+.23f*pulse,lamp,lamp);
        }
        V cover=center+new V(shift,0);
        if(side==0) Disc(cover,1.34f,1.34f,sky,sky);
        Ring(cover,1.34f,.1f,mint);
        for(int j=0;j<4;j++) {
            float a=j*PI/2;
            V ray=new V(Cos(a),Sin(a));
            Segment(cover+ray*1.14f,cover+ray*1.52f,.083f,mint);
        }
        Read(4,i,side,shift,pulse);
    }

    static void Pose(int test,int frame) {
        Area(-10,-6,10,6,sky,deep);
        for(int side=0;side<2;side++) {
            float x=side==0?-4.8f:4.8f;
            for(int j=0;j<60;j++) {
                float u=Repeat(j*17.09f-frame*.018f,9.26f);
                float y=4.64f*Sin(j*43.34f);
                Disc(new V(x-4.63f+u,y),.023f,.023f,grid,grid);
            }
            switch(test) {
                case 0:Lift(x,frame,side);break;
                case 1:Delivery(x,frame,side);break;
                case 2:Refill(x,frame,side);break;
                case 3:Scroll(x,frame,side);break;
                case 4:Sight(x,frame,side);break;
            }
        }
        Segment(new V(0,-5.4f),new V(0,5.4f),.046f,grid);
    }
    public static void Record() {
        Capture("S03",Environment.GetEnvironmentVariable("YAM_ARCADE_TAKE"),"couriers.mp4",
            names,"test,frame,lane,a,b",Pose,new[]{0,30,60,90,105,119,120,132,165,185,204,239});
    }
}
}
