// H06. Contact, hit stop and presentation clocks of a clockwork boxing toy.
using System;
using UnityEngine;
using static Yamyam.Effects.EffectStage;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;

namespace Yamyam.Effects {
public static class MarkStudy {
    const int Hit=57, Freeze=12;
    const float Shell=1.34f, Fist=.69f;
    const int Ink=0x172548, Gold=0xffbe44, Rim=0xfff1ad, Aqua=0x7cfbe2;
    static readonly string[] Takes={
        "None","Tap","Heavy","Glow","Contrast","AtCenter","AtSurface",
        "Wave","Spray","Metal","Mask","Behind","Split","RushLong","RushShort",
        "LightOnDark","LightOnDay","RimOnDark","RimOnDay","FreezeBoth","FreezeBody",
        "Flat","Lift","Guard","Miss"};
    static readonly V Rest=new V(2.1f,.05f);
    static void Block(V p,float w,float h,int col){
        Area(p.x-w,p.y-h,p.x+w,p.y+h,C(col),C(col));
    }
    static void Round(V p,float radius,int col){
        Disc(p,radius,radius,C(col),C(col));
    }
    static void Beam(V a,V b,float width,int col){
        Segment(a,b,width,C(col));
    }
    static void Arena(bool bright){
        int wall=bright?0xffeccf:0x243154;
        int edge=bright?0xe8b180:0x32355c;
        Area(-10,-5.5f,10,5.5f,C(wall),C(bright?0xffd2aa:0x111a38));
        for(int i=-4;i<=4;i++){
            var p=new V(i*3.4f,0);
            Block(p,.06f,5.5f,edge);
            for(int j=0;j<3;j++)Block(p+new V(-.54f+j*.5f,4.16f),.16f,.34f,edge);
        }
        for(int k=0;k<2;k++){
            float y=k==0?-1.97f:-2.61f;
            Block(new V(0,y),10,.043f,edge);
            Block(new V(0,y+.06f),10,.02f,wall);
        }
        Area(-10,-5.5f,10,-3,C(0x454a71),C(Ink));
        for(int i=-6;i<=6;i++)
            Beam(new V(1.51f*i,-3),new V(i*2.7f,-5.5f),.043f,0x606287);
        Block(new V(0,-3),10,.077f,Gold);
        Block(new V(0,-4.55f),10,.026f,0x606287);
        for(int i=-6;i<=6;i++)Block(new V(1.43f*i,-3.44f),.21f,.055f,i==0?Gold:0x9592ac);
    }
    static void Machine(V fist,int clock){
        V baseP=new V(-4.05f,-1.65f);
        V pivot=new V(-4.05f,.05f);
        int body=0xd0433d;
        Disc(baseP+V.down*1.93f,2.02f,.23f,C(0x12182f,.9f),C(0x12182f,0));
        Block(baseP+V.down*.81f,1.34f,.61f,Ink);
        Block(baseP+V.down*.71f,1.19f,.41f,0x586777);
        for(int i=-1;i<=1;i++){
            V b=baseP+new V(.81f*i,-1.36f);
            Round(b,.52f,Ink);Round(b,.33f,0x53608b);Round(b,.14f,Gold);
        }
        Block(baseP+V.up*.16f,.87f,1,Ink);
        Block(baseP+V.up*.16f,.73f,.94f,body);
        for(int i=-1;i<=1;i++)Block(baseP+new V(.42f*i,0),.11f,.31f,Ink);
        Beam(pivot+V.up*.93f,pivot+new V(-.32f,1.77f),.13f,Ink);
        Round(pivot+new V(-.32f,1.77f),.28f,Ink);
        Round(pivot+new V(-.32f,1.77f),.16f,Gold);
        Round(pivot,1.39f,Ink);Round(pivot,1.26f,body);
        Ring(pivot,1.16f,.09f,C(0xff925d));
        var dir=(fist-pivot).normalized;
        var cuff=fist-dir*.83f;
        Beam(pivot,fist,1.04f,Ink);Beam(pivot,fist,.78f,0x526586);
        Beam(pivot+V.up*.19f,fist+V.up*.19f,.14f,0x91bada);
        for(int i=1;i<=6;i++){
            var p=V.Lerp(pivot,cuff,i/7f);
            Beam(p-dir*.04f,p+dir*.04f,.88f,Ink);
        }
        Round(pivot,.73f,Ink);Round(pivot,.57f,Gold);
        Beam(pivot-Ray(-clock*2,.36f),pivot+Ray(-clock*2,.36f),.13f,Ink);
        Beam(cuff-dir*.32f,cuff+dir*.38f,1.4f,Ink);
        Beam(cuff-dir*.22f,cuff+dir*.22f,1.21f,Gold);
        Round(fist,Fist,Ink);Round(fist,Fist-.1f,0xf04448);
        Disc(fist+new V(.08f,.26f),.28f,.127f,C(0xffb175),C(0xffb175));
        Round(fist+new V(-.25f,-.39f),.28f,Ink);
        Round(fist+new V(-.25f,-.39f),.19f,body);
    }
    static void Orb(V p,int d,bool guard,bool miss){
        float flatten=1-.06f*Max(0,p.y);
        Disc(new V(p.x,-3.58f),1.61f*flatten,.22f*flatten,C(0x0a1331,.77f),C(0x101c38,0));
        var stem=p+new V(.19f,.82f);
        Beam(stem,stem+V.up*.96f,.095f,Ink);
        Block(stem+V.up*.92f,.75f,.052f,Ink);
        Round(stem+V.up*.93f,.133f,Gold);
        Block(p-V.up*.86f,.76f,.55f,Ink);
        Block(p-V.up*1.36f,.51f,.08f,Aqua);
        Round(p,Shell,Ink);Round(p,Shell-.11f,0x16858b);
        Disc(p+new V(-.06f,.21f),1.1f,.98f,C(0x6ce1c6),C(0x39b2af));
        V eye=p+new V(-.45f,.12f);
        Round(eye,.73f,Ink);
        if(d>=0&&d<35&&!guard&&!miss){
            Beam(eye+new V(.27f,.26f),eye-new V(.22f,.23f),.14f,Gold);
            Beam(eye+new V(-.22f,.26f),eye+new V(.27f,-.23f),.14f,Gold);
        }else{
            Round(eye,.45f,0x225178);Round(eye+new V(-.13f,.03f),.24f,Aqua);
            Round(eye+new V(-.19f,.11f),.10f,0xffffff);
        }
        Round(p+new V(.75f,0),.3f,Ink);Round(p+new V(.75f,0),.17f,Gold);
    }
    static void Star(V p,float r,int col){
        for(int i=0;i<9;i++){
            float a=4+i*40;
            float length=i%3==0?r:r*(.52f+.17f*Sin(34*i));
            Tri(p+Ray(a-23,r*.19f),p+Ray(a,length),p+Ray(a+23,r*.19f),C(col));
        }
        Round(p,.2f*r,col);
    }
    static void Flash(V p,float r,bool rim){
        if(rim)Star(p,r,Ink);
        Star(p,r*.85f,Gold);Star(p,r*.58f,0xffffff);
    }
    static void Burst(V p,int age,bool metal){
        float a=age/23f;
        if(a<0||a>=1)return;
        for(int i=0;i<11;i++){
            var v=Ray(41+i*9.4f,1);
            var q=p+v*(.36f+(.86f+.82f*Abs(Cos(i)))*a*2.6f)-V.up*(1.36f*a*a);
            float d=(1-a)*.132f;
            if(metal){
                Beam(q,q+v*.44f,d*1.43f,Ink); Beam(q,q+v*.41f,d,Gold);
            }else{
                Round(q,d*1.13f,Ink);Round(q,d,Aqua);
            }
        }
    }
    static void Wall(){
        Block(new V(.98f,-.45f),1.85f,2.51f,Ink);
        for(int j=0;j<4;j++){
            float y=-2.26f+1.17f*j;
            Block(new V(.98f,y),1.72f,.53f,0x574663);
            Block(new V(.98f,y+.42f),1.72f,.11f,0x836579);
            Round(new V(.98f,y),.096f,Ink);
        }
    }
    static void Pose(int k,int f){
        bool rapid=k==13||k==14,guard=k==23,miss=k==24;
        int punch=rapid?Clamp((f-Hit+12)/24,0,2):0;
        int d=f-Hit-punch*24;
        int hold=miss?0:rapid?3:Freeze;
        int clock=d-Clamp(d,0,hold);
        int age=k==19?clock:d;
        int life=k==14?8:k==13?36:22;
        V touch=Rest-Shell*V.right;
        V surface=guard?touch-V.right*.47f:touch;
        float end=surface.x-Fist;
        float pull=SmoothStep(0,1,(clock+42f)/21f);
        float strike=SmoothStep(0,1,(clock+(rapid?10:18f))/(rapid?10:18f));
        float retract=SmoothStep(0,1,clock/(rapid?9f:22f));
        float x=Lerp(-1.47f-.58f*pull,end,strike);
        V glove=new V(Lerp(x,rapid?-2.05f:-1.47f,retract),Rest.y);
        float recoil=Max(0,clock);
        float shift=rapid?.28f*Sin(PI*Clamp01(recoil/10f)):1.45f*Sin(PI*Clamp01(recoil/68f));
        V target=Rest+new V(guard||miss?0:shift,miss?2.55f*Sin(PI*Clamp01((d+24)/59f)):0);
        if(k==21||k==22)target=Rest+Ray(k==21?8:24,4.72f*SmoothStep(0,1,recoil/41f));
        float gap=V.Distance(glove,target)-Shell-Fist;
        if(d==0&&!guard&&!miss&&Abs(gap)>.001f)throw new InvalidOperationException("contact");
        if(miss&&gap<0)throw new InvalidOperationException("dodge");
        V mark=k==5?Rest:surface;
        bool active=age>=0&&age<life&&k!=0&&!miss;
        float fade=1-Clamp01((float)age/life);
        float radius=(.93f+.23f*Sin(Min(age,8)*.2f))*Sqrt(fade);
        group=0;
        bool bright=k==16||k==18;
        Arena(bright);
        if(active&&(k==7||k==8||k==9||k==12||k==20||k==19)){
            Ring(surface,1.12f+age*.104f,.24f*fade,C(Ink));
            Ring(surface,1.1f+age*.104f,.14f*fade,C(Gold));
        }
        if(k==11&&active)Flash(mark,1.6f*radius,true);
        if(k>=10&&k<=12)Wall();
        if(k==3&&active){
            group=1;Disc(mark,2.3f*radius,2.3f*radius,C(0xffdb87,.99f),C(0xff9748,0));
        }
        group=2;
        Machine(glove,clock);
        if(k==12&&active)Flash(mark,1.68f*radius,true);
        Orb(target,d,guard,miss);
        if(guard){
            Ring(Rest,1.86f,.12f,C(Aqua));
            Ring(Rest,1.898f,.04f,C(0xffffff));
        }
        if(active&&k!=3&&k!=11&&k!=12){
            if(k==15||k==16)Star(mark,1.6f*radius,0xffffff);
            else if(guard){
                Ring(mark,.44f+.8f*(1-fade),.134f*fade,C(0xffffff));
                Ring(mark,.52f+.8f*(1-fade),.07f*fade,C(Aqua));
            }else{
                float size=k==1?.44f:k==2?1.89f:k==10?5.2f:k==17||k==18?1.6f:1.11f;
                if(k==17||k==18){Star(mark,size*radius,Ink);Star(mark,size*radius*.78f,0xffffff);}
                else Flash(mark,size*radius,true);
            }
        }
        if(k==8||k==9||k==19||k==20||k==12)Burst(surface,age,k!=8);
        if(k==13&&punch>0&&d<12&&d>=-12){
            float r=1.2f*Sqrt(1-(d+24f)/36);
            Flash(surface,r,true);
        }
        if((k==21||k==22)&&d>=0&&d<=hold){
            V v=Ray(k==21?8:24,1);
            Beam(Rest+1.42f*v,Rest+4.28f*v,.096f,Gold);
            Tri(Rest+4.72f*v,Rest+4.11f*v+V.up*.28f,Rest+4.11f*v-V.up*.28f,C(Rim));
        }
        meta.WriteLine(FormattableString.Invariant($"{k},{Takes[k]},{f},{d},{clock},{age},{punch},{glove.x:F4},{target.x:F4},{target.y:F4},{gap:F4},{mark.x:F4},{(active?1:0)}"));
    }
    public static void Record(){
        Capture("H06",Environment.GetEnvironmentVariable("YAM_MARK_TAKE"),"marks.mp4",Takes,
            "k,pattern,f,d,clock,age,punch,gloveX,targetX,targetY,gap,markX,active",Pose,
            new[]{0,40,53,56,57,60,65,69,70,76,80,81,87,95,105,121,171,239});
    }
}
}
