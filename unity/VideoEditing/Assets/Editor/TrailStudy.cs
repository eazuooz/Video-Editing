using System;
using UnityEngine;
using V=UnityEngine.Vector3;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;

namespace Yamyam.Effects {
public static class TrailStudy {
    enum Study {Bare,Blue,Nodes,Coarse,Smooth,Edge,Tilt,Stamp,Hold,Tip,Mass,Blow,Dual,Signal,Ember,Beam,Grid}
    static readonly V pin=new V(0,-1.08f,0);
    const float Length=4.42f,Base=1.28f;
    const int Start=67,End=82,Flash=75;
    static Quaternion tilt;
    static V Point(float degrees,float radius)=>pin+tilt*Ray(degrees,radius);
    static float Angle(float frame){
        float t=InverseLerp(Start,End,frame);
        return Lerp(168,-22,t*t*(3-2*t));
    }
    static void Band(float a,float b,float lo,float hi,Color inner,Color outer){
        Quad(Point(a,hi),Point(b,hi),Point(b,lo),Point(a,lo),outer,inner);
    }
    static void Dot(V at,float r,int col)=>Disc(at,r,r,C(col),C(col));
    static void Backdrop(){
        Area(-10,-6,10,6,C(0x0c1427),C(0x20374b));
        Disc(pin,8.5f,7,C(0x456273,.67f),C(0x1e3e58,0));
        for(int i=-8;i<=8;i++){
            float x=i*1.56f;
            Area(x-.63f,-2.68f,x+.63f,5.5f,C(0x000415,.18f),C(0x153352,.06f));
            Area(x-.04f,-2.68f,x+.04f,5.5f,C(0x537291,.2f),C(0x476e81,.18f));
        }
        for(int i=0;i<96;i++){
            float a=i*3.75f;
            Segment(pin+Ray(a,4.82f),pin+Ray(a,i%4==0?5.04f:4.90f),i%4==0?.031f:.017f,C(0x85d0d2,.36f));
        }
        Ring(pin,4.7f,.012f,C(0x5891ad,.6f));
        Area(-10,-6,10,-2.69f,C(0x203445),C(0x091327));
        for(int i=-12;i<=12;i++)Segment(new V(.73f*i,-2.69f),new V(1.9f*i,-5.44f),.024f,C(0xb1edf6,.09f));
        foreach(float y in new[]{-2.7f,-2.96f,-3.36f,-4.15f,-5.35f})Area(-10,y,10,y+.022f,C(0x7696ac,.29f),C(0x7696ac,.29f));
        Disc(new V(0,-3.8f),3.1f,.44f,C(0x070f1a),C(0x070f1a,0));
        for(int i=-1;i<=1;i+=2){
            var foot=new V(i*1.28f,-3.68f);
            Segment(pin,foot,.46f,C(0x0c1926));
            Segment(pin,foot,.31f,C(0x54697b));
            Segment(pin,foot,.14f,C(0x273949));
            Area(foot.x-.41f,-3.85f,foot.x+.41f,-3.62f,C(0x526981),C(0x132433));
            Area(foot.x-.23f,-3.76f,foot.x+.23f,-3.69f,C(0xffb451),C(0xd07729));
        }
        Dot(pin,.71f,0x08161f);Dot(pin,.62f,0x7b8b9b);Dot(pin,.54f,0x243f51);
        Ring(pin,.46f,.028f,C(0xf8b84c));
    }
    static void Blade(float a){
        var along=tilt*Ray(a,1);
        var across=tilt*Ray(a+90,1);
        V P(float d,float w)=>pin+d*along+w*across;
        group=2;
        Segment(P(-.62f,0),P(1.1f,0),.26f,C(0x111e2b));
        for(int j=0;j<9;j++)Segment(P(.3f+.085f*j,0),P(.35f+.085f*j,0),.206f,C(0xaa6232));
        Quad(P(.96f,.52f),P(1.14f,.42f),P(1.14f,-.42f),P(.96f,-.52f),C(0xffdc81),C(0xb36d36));
        V tip=P(Length,0);
        foreach(int side in new[]{1,-1}){
            var col=C(side>0?0xf6ffff:0x76a3be);
            Quad(P(1.14f,0),tip,P(Length-.56f,.138f*side),P(1.14f,.22f*side),col,col);
            Segment(P(1.14f,.22f*side),P(Length-.56f,.138f*side),.023f,C(0xeaffff));
        }
        Segment(P(1.31f,0),P(3.93f,0),.04f,C(0x234c7d));
        Dot(pin,.34f,0x14212f);Dot(pin,.238f,0xefaa42);Dot(pin,.16f,0x3f494c);
        Dot(pin,.08f,0xffde84);
    }
    // Re-evaluate the same continuous swing between ticks, rather than splitting straight chords.
    static void Ribbon(Study kind,int f){
        int history=kind==Study.Blow?4:11;
        if(kind==Study.Bare || f<=Start || f>=End+history)return;
        group=1;
        float step=kind==Study.Coarse?4:.25f;
        for(float age=0;age<history;age+=step){
            float a=Angle(f-age),b=Angle(f-Min(age+step,history));
            if(Abs(a-b)<.0001f)continue;
            float strength=kind==Study.Beam?1:1-age/history;
            float tip=Length,root=Base;
            int body=0x309aff,rim=0x91ebff;
            switch(kind){
                case Study.Tip:
                    body=0x144478;rim=0xffcc3a;break;
                case Study.Mass:
                    tip+=.18f*Sin(19*a);root+=.38f*Cos(12*a);
                    body=0xe56a26;rim=0xffdf88;break;
                case Study.Blow:
                    root=2.6f+Sin(17*a)*.58f;body=0xd7b4fb;rim=0xffedbd;break;
                case Study.Signal:
                    body=0x6512b7;rim=0xff80fe;break;
                case Study.Ember:
                    body=0xe94512;rim=0xffce63;break;
                case Study.Beam:
                    body=0x00cfac;rim=0x95fff1;break;
            }
            if(kind==Study.Dual){
                Band(a,b,root,2.96f,C(0xe9560a,.18f*strength),C(0xffbb53,strength));
                Band(a,b,2.96f,tip,C(0x1e6cfa,.48f*strength),C(0x46ccff,strength));
            }else{
                Band(a,b,root,tip,C(body,.028f*strength),C(body,.86f*strength));
            }
            float w=kind==Study.Tip?.85f:kind==Study.Mass?.43f:.148f;
            int accent=kind==Study.Tip?0xffb622:rim;
            Band(a,b,tip-w,tip,C(accent,.04f*strength),C(accent,strength));
            Band(a,b,tip-.033f,tip,C(accent,.78f*strength),C(0xffffff,strength));
            if(kind==Study.Signal){
                int j=FloorToInt((180-a)/8);
                for(int i=0;i<4;i++){
                    float d=2.1f+.48f*i;
                    if((j+i*2)%5<3)Band(a,b,d,d+.048f,C(0xff9fff,strength),C(0xacfefe,strength));
                }
            }
            if(kind==Study.Ember){
                float heat=Abs(Sin(a*4.31f))*.59f+.21f;
                Tri(Point(a,tip-.14f),Point(b,tip),Point(b+8,tip+heat),C(0xff7b1e,strength*.85f));
                Disc(Point(b+18,tip+heat*1.44f),.079f,.115f,C(0xffeb88,strength),C(0xff5216,.26f*strength));
            }
            if(kind==Study.Mass || kind==Study.Blow)
                Tri(Point(a,root),Point(b,root+.83f),Point(b+9,root+.088f),C(rim,strength*.59f));
        }
        if(kind!=Study.Nodes&&kind!=Study.Grid)return;
        group=2;
        for(int i=Max(Start,f-history);i<=Min(f,End);i++){
            float a=Angle(i);
            Segment(Point(a,Base),Point(a,Length),.026f,C(0xb7edff,.72f));
            if(kind==Study.Grid && i<Min(f,End))
                Segment(Point(a,Base),Point(Angle(i+1),Length),.026f,C(0xffd264,.98f));
            foreach(float d in new[]{Base,Length}){
                Dot(Point(a,d),.088f,0x262f43);Dot(Point(a,d),.057f,0xffe681);
            }
        }
    }
    // One camera-facing silhouette in local XY. It has no dependence on past blade transforms.
    static void Stamp(){
        group=1;
        for(int i=0;i<95;i++){
            float a=-22+2*i;
            float Fat(float t)=>Pow(Max(0,1-t*t),1.6f);
            float thick=2.84f*Fat(i/95f);
            Band(a,a+2,Length-thick,Length,C(0x9af5ff,0),C(0x3dcffe));
            Band(a,a+2,Length-.19f*thick,Length,C(0xadffff,0),C(0xffffff));
        }
    }
    static void Pose(int k,int f){
        var kind=(Study)k;
        bool instant=kind==Study.Stamp||kind==Study.Hold;
        int exposure=kind==Study.Hold?12:1;
        bool visible=instant ? f>=Flash&&f<Flash+exposure :
            kind!=Study.Bare&&f>Start&&f<End+(kind==Study.Blow?4:11);
        float pitch=kind==Study.Edge?88:kind==Study.Tilt?56:0;
        tilt=Quaternion.AngleAxis(pitch,V.right);
        Backdrop();
        float a=instant?(f<Flash?168:-22):Angle(f);
        if(instant){if(visible)Stamp();}
        else Ribbon(kind,f);
        Blade(a);
        var tip=cam.WorldToScreenPoint(Point(a,Length));
        float span=Length*100*Cos(Deg2Rad*pitch);
        meta.WriteLine(FormattableString.Invariant($"{k},{kind},{f},{a:F2},{pitch},{tip.x:F2},{tip.y:F2},{span:F2},{(visible?1:0)}"));
    }
    public static void Record(){
        Capture("H08",Environment.GetEnvironmentVariable("YAM_TRAIL_TAKE"),"trails.mp4",
            Enum.GetNames(typeof(Study)),"k,mode,f,angle,pitch,x,y,span,visible",Pose,
            new[]{0,67,69,71,73,74,75,76,77,79,80,82,85,86,87,90,93,239});
    }
}
}
