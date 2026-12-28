using System;
using UnityEngine;
using UnityEditor;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V=UnityEngine.Vector3;

namespace Yamyam.Effects {
// Each billboard has one trajectory. A fragment program draws one bubble or a fixed group of four.
public static class TankStudy {
    enum View {Long,Short,Fast,Independent,Cluster,Outlines,AllAtOnce,Delay,Overlap,Spread,Tiny,Wide}
    static Mesh mesh;
    static Material paint;
    static readonly V[] quads=new V[4*48];
    static readonly int[] indices=new int[6*48];
    static int active;
    static float area;

    static void Prepare(){
        var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/Bubbles.shader");
        if(shader==null)throw new Exception("Missing Bubbles.shader");
        if(!shader.isSupported||ShaderUtil.ShaderHasError(shader)){
            foreach(var item in ShaderUtil.GetShaderMessages(shader))
                Debug.LogError($"Bubbles.shader line {item.line} : {item.message}");
            throw new Exception("Check Bubbles.shader");
        }
        var rig=new GameObject("Billboard fountain");
        mesh=new Mesh();
        rig.AddComponent<MeshFilter>().sharedMesh=mesh;
        paint=new Material(shader);
        paint.renderQueue=3001;
        rig.AddComponent<MeshRenderer>().sharedMaterial=paint;
        var uv=new Vector2[quads.Length];
        for(int j=0;j<48;j++){
            int a=4*j,b=6*j;
            uv[a]=new Vector2(-1,-1);uv[a+1]=new Vector2(1,-1);
            uv[a+2]=new Vector2(1,1);uv[a+3]=new Vector2(-1,1);
            indices[b]=a;indices[b+1]=a+2;indices[b+2]=a+1;
            indices[b+3]=a;indices[b+4]=a+3;indices[b+5]=a+2;
        }
        mesh.vertices=quads;mesh.uv=uv;
    }
    static void Card(float x,float y,float r){
        int i=4*active++;
        quads[i]=new V(x-r,y-r);quads[i+1]=new V(x+r,y-r);
        quads[i+2]=new V(x+r,y+r);quads[i+3]=new V(x-r,y+r);
        area+=4*r*r;
    }
    static float Valve(int n)=>-4.05f+2.7f*n;
    static void Tank(){
        group=0;
        Area(-10,-6,10,6,C(0x125370),C(0x07192f));
        for(int j=0;j<8;j++){
            float x=-11+j*3.2f;
            Quad(new V(x,6),new V(x+1.25f,6),new V(x+4,-5),new V(x+1.87f,-5),C(0xbffafa,.07f),C(0x74e8f5,0));
        }
        for(int j=0;j<13;j++) {
            float y=-3.27f+j*.58f;
            Segment(new V(-5.68f,y),new V(5.68f,y),.009f,C(0x82c0d5,.18f));
            foreach(int side in new[]{-1,1})Segment(new V(5.68f*side,y),new V((j%3==0?5.38f:5.53f)*side,y),.044f,C(0xcaf2fb,.65f));
        }
        for(int j=0;j<26;j++){
            float x=-6.5f+j*.54f;
            float h=.12f*Sin(j*2.5f);
            Segment(new V(x,4.03f+h),new V(x+.64f,4.03f+.12f*Sin((j+1)*2.5f)),.045f,C(0x8feeff,.7f));
        }
        group=2;
        Area(-10,-6,10,-4.1f,C(0x1b3545),C(0x081426));
        for(int j=0;j<4;j++){
            float x=Valve(j);
            Area(x-.45f,-4.8f,x+.45f,-3.59f,C(0x434957),C(0x142d42));
            Area(x-.24f,-4.79f,x-.13f,-3.58f,C(0xa1bbca),C(0x314855));
            Area(x-.72f,-3.83f,x+.72f,-3.43f,C(0xf8c783),C(0xa7622d));
            Disc(new V(x,-3.42f),.72f,.135f,C(0xffdda6),C(0xffb260));
            Disc(new V(x,-3.42f),.57f,.093f,C(0x0b1220),C(0x492f22));
        }
    }
    static void Emit(int k,int f){
        for(int valve=0;valve<4;valve++){
            int amount=k<=2?12:k<=5?3:k<=7?12:k<=9?5:6;
            for(int j=0;j<amount;j++){
                int life=k<=2?(k==0?120:60):k<=5?120:k<=7?28:120;
                int age=k<=2?(f+10*j)%120:k<=5?(f+40*j)%120:k<=7?(f+120-(k==7?30*valve:0))%120:(f+120)%120;
                if(age>=life)continue;
                float u=age/(float)life;
                float dx=.31f*Sin(u*6+valve);
                float x=Valve(valve)+dx,y=-3.12f+u*(k==1?3.27f:6.54f);
                if(k<=2)Card(x+.42f*Sin(j*2+valve),y,.27f);
                else if(k<=5){
                    y=-2.68f+u*5.9f;
                    if(k==3) {
                        // Same initial centers, then allow the four paths to diverge.
                        for(int h=0;h<4;h++){
                            float s=(h%2==0?-1:1);
                            Card(x+s*(.276f+u*.40f),y+(h<2?-.276f:.276f)+u*.18f*Cos(h*2),.26f);
                        }
                    }
                    else Card(x,y,.60f);
                }
                else if(k<=7){
                    x=Valve(valve)+(j%3-1)*(.26f+.38f*u);
                    y=-3.02f+4.8f*u+j/3*.48f;
                    Card(x,y,.21f);
                }
                else if(k<=9){
                    x=Valve(valve)+(k==8?0:(j%2-.5f)*.76f);
                    y=-1.65f+u*3.55f+(k==8?0:(j-2)*.59f);
                    Card(x,y,.344f);
                }
                else Card(Valve(valve)+.36f*Sin(j*2+u*4),-2.8f+1.06f*j+.285f*Sin(j+u*6.283f),k==10?.138f:.414f);
            }
        }
    }
    static void Pose(int k,int f){
        if(!mesh)Prepare();
        Tank();
        active=0;area=0;Emit(k,f);
        paint.SetFloat("_Cluster",k==4||k==5?1:0);
        paint.SetFloat("_Guide",k==5?1:0);
        mesh.vertices=quads;
        mesh.SetTriangles(indices,0,active*6,0);
        mesh.RecalculateBounds();
        int bubbleCount=active*(k==4||k==5?4:1);
        meta.WriteLine(FormattableString.Invariant($"{k},{(View)k},{f},{active},{bubbleCount},{area:F4}"));
    }
    public static void Record(){
        Capture("H11",Environment.GetEnvironmentVariable("YAM_TANK_TAKE"),"tank.mp4",Enum.GetNames(typeof(View)),
            "k,mode,f,active,bubbles,area",Pose,new[]{0,14,26,29,37,48,57,67,80,91,108,144,239});
    }
}
}
