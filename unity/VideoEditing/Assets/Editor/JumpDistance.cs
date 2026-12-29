using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V = UnityEngine.Vector3;

namespace Yamyam.Concepts {
public static class JumpDistance {
    const float Left=-5.45f, Cell=2.33f, Radius=.372f;
    const int Launch=36, Duration=120;
    static readonly Color Mist=C(0x365563), Snow=C(0xe3fff6);

    static void Ledge(float x,float end,float y,Color color){
        Area(x,y-.69f,end,y,color*.61f,C(0x142637));
        Area(x,y-.12f,end,y,color,Snow);
        for(float p=x+.17f;p<end-.15f;p+=.32f)
            Segment(new V(p,y-.53f),new V(p+.15f,y-.28f),.048f,C(0x193848));
    }
    static V Ball(float y,int cells,float u,bool solid){
        if(solid)u=Min(1,u);
        return new V(Left+Cell*cells*Min(1,u),y+Radius+2.65f*4*u*(1-u));
    }
    static void Lane(int index,int take,int frame){
        bool dodge=take==1 && index==0;
        float y=index==0?1.21f:-3.99f;
        int cells=take==0?4+index:4;
        Color light=index==0?C(0xffbf75):C(0x83f5d8);
        for(int j=0;j<6;j++){
            float x=Left+j*Cell;
            Segment(new V(x,y),new V(x,y+3.65f),.014f,Mist);
            Disc(new V(x,y),.066f,.066f,Snow,Snow);
        }
        if(dodge)Ledge(-8.91f,8.91f,y,light);
        else {
            Ledge(-8.91f,Left+.27f,y,light);
            Ledge(Left+5*Cell-.26f,8.91f,y,light);
        }
        float u=Max(0,(frame-Launch)/(float)Duration);
        bool landed=dodge||cells>=5;
        V center=Ball(y,cells,u,landed);
        if(dodge){
            float laser=Left+2*Cell-(frame-96)*.152f;
            V p=new V(laser,y+.42f);
            Disc(p,1.24f,.44f,C(0xff672e,.55f),C(0xff4034,0));
            Segment(p+V.left*.74f,p+V.right*.68f,.15f,C(0xff6451));
            Segment(p+V.left*.57f,p+V.right*.49f,.064f,C(0xfff3b0));
        }
        for(int j=0;j<=24 && j<=u*24;j++){
            V point=Ball(y,cells,j/24f,true);
            Disc(point,.052f,.052f,light,light);
        }
        if(landed || center.y>y-.71f) {
            Disc(center,.81f,.81f,light,C(0x375571,0));
            Disc(center,Radius,Radius,Snow,light);
            Ring(center,Radius,.035f,Snow);
        }
        if(u>=1) {
            V hit=new V(Left+Cell*cells,y);
            if(landed){
                Disc(hit,.98f,.15f,light,C(0x102e46,0));
                Ring(hit+V.up*Radius,.49f+.08f*Sin((frame-156)*.05f),.028f,light);
            } else {
                V p=hit+V.up*Radius;
                for(int j=-1;j<=1;j+=2)
                    Segment(p+new V(-.26f,.26f*j),p+new V(.26f,-.26f*j),.086f,C(0xff8679));
            }
        }
        meta.WriteLine(FormattableString.Invariant($"{take},{frame},{index},{cells},{center.x},{center.y-y-Radius},{(landed&&u>=1?1:0)}"));
    }
    static void Pose(int take,int frame){
        Area(-10,-6,10,6,C(0x183545),C(0x0a1d29));
        Segment(new V(-9.4f,.07f),new V(9.4f,.07f),.035f,Mist);
        for(int i=0;i<2;i++)Lane(i,take,frame);
    }
    public static void Record(){
        Capture("N09",Environment.GetEnvironmentVariable("YAM_LEAP_TAKE"),"jump.mp4",
            new[]{"distance","purpose"},"take,frame,lane,cells,x,height,landed",Pose,new[]{4,36,71,96,135,155,156,161,188,221});
    }
}
}
