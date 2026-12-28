using System;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V = UnityEngine.Vector3;

namespace Yamyam.Concepts {
public static class CupStudy {
    // One lathe profile. Only the number of slices changes between cups.
    static readonly (float radius, float y)[] profile = {
        (1.62f,-3.22f),(1.62f,-2.92f),(1.30f,-2.78f),(1.20f,-2.34f),
        (.76f,-2.22f),(.39f,-1.97f),(.28f,-1.36f),(.32f,-.84f),
        (1.20f,-.54f),(1.88f,.27f),(2.23f,1.62f),(2.22f,2.14f),
        (2.32f,2.24f),(2.32f,2.44f),(2.11f,2.44f),(2.11f,2.10f),
        (1.96f,1.65f),(1.50f,.6f),(.62f,.13f),(0,.13f)
    };
    static readonly V key = new V(-.56f,.76f,-.61f).normalized;
    static readonly V half = (key+V.back).normalized;
    static Color Finish(V normal,int band) {
        var body = band==2 ? C(0x357776) : band==0||band==4||band==10 ? C(0xb56322) : C(0xffbf5d);
        float lit = Max(0,V.Dot(key,normal));
        float reflection = Pow(Max(0,V.Dot(half,normal)),21);
        var col = body*(.21f+.79f*lit)+C(0xfff7cd)*reflection;
        col.a=1;
        return col;
    }
    static void Cup(float x,int count,float rotation,float tilt,bool lines) {
        var origin = new V(x,.42f,0);
        var orbit = Quaternion.Euler(-tilt,0,0)*Quaternion.Euler(0,rotation,0);
        V Vertex(int i,int slice){
            var (r,y)=profile[i];
            float a = slice*2*PI/count;
            return origin+orbit*new V(Cos(a)*r,y,Sin(a)*r);
        }
        // The stem sits behind the bowl. The outer wall hides the far inside edge.
        for(int band=0;band<profile.Length-1;band++){
            const int neck=7, inside=14;
            int interiorCount=profile.Length-1-inside;
            int i=band<neck ? band : band<neck+interiorCount
                ? profile.Length-2-(band-neck) : band-interiorCount;
            for(int j=0;j<count;j++){
                V a=Vertex(i,j),b=Vertex(i+1,j),c=Vertex(i+1,j+1),d=Vertex(i,j+1);
                V normal=V.Cross(b-a,d-a).normalized;
                if(normal.z>=0)continue;
                var paint = Finish(normal,i);
                Quad(a,b,c,d,paint,paint);
                if(lines){
                    Color edge=C(0x432a21);
                    Segment(a,b,.021f,edge);
                    Segment(a,d,.021f,edge);
                    Segment(d,b,.014f,edge);
                }
            }
        }
    }
    static void Pose(int k,int f){
        Area(-10,-6,10,6,C(0x162633),C(0x0c1723));
        for(int j=-9;j<=9;j++)Segment(new V(j,-5),new V(j,-3.7f),.009f,C(0x35515f));
        Segment(new V(-9,-3.7f),new V(9,-3.7f),.018f,C(0x416273));
        Segment(new V(0,-4.8f),new V(0,4.8f),.028f,C(0x35515f));
        float phase = f*2*PI/240f;
        float tilt = k==1?57f+24f*Cos(phase):13;
        float heading=15+360f*f/240;
        for(int side=0;side<2;side++){
            float x=side==0?-4.8f:4.8f;
            Disc(new V(x,-3.36f),2.41f,.55f,C(0x030910,.95f),C(0x030910,0));
            Cup(x,side==0?3:12,heading,tilt,k==2);
        }
        meta.WriteLine(FormattableString.Invariant($"{k},{f},{heading},{tilt},3,12"));
    }
    public static void Record(){
        Capture("N05",Environment.GetEnvironmentVariable("YAM_CUP_TAKE"),"cups.mp4",
            new[]{"faces","rim","wire"},"take,frame,heading,tilt,left,right",Pose,new[]{0,30,60,88,120,180,239});
    }
}
}
