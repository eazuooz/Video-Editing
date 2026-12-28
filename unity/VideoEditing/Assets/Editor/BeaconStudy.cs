using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using static UnityEngine.Mathf;
using static Yamyam.Effects.EffectStage;
using V=UnityEngine.Vector3;

namespace Yamyam.Effects {
// One pose and one sustained change. Compare spatial contrast without rapid flicker.
public static class BeaconStudy {
    enum View {Base,White,SnowWhite,SnowBand,SnowShade,Band,Shade,SmallWhite,SmallShade,Gold,Rim,SnowBase}
    static readonly Dictionary<int,Material> paints=new Dictionary<int,Material>();
    static Transform body;
    static Shader shader;
    const int Shell=0x318ba6,Armour=0x204760,Ink=0x132339,Foam=0xe1f6ed,Eyes=0x74ffff,Brass=0xffac49;

    static void Part(string name,int rgb,V pos,V size,float angle=0,bool box=false){
        GameObject piece=GameObject.CreatePrimitive(box?PrimitiveType.Cube:PrimitiveType.Sphere);
        piece.name=name;
        piece.transform.SetParent(body,false);
        piece.transform.localPosition=pos;
        piece.transform.localScale=size;
        piece.transform.localRotation=Quaternion.Euler(0,0,angle);
        if(!paints.TryGetValue(rgb,out var paint)){
            paint=new Material(shader);
            paint.SetColor("_Shade",C(rgb).gamma);
            paints.Add(rgb,paint);
        }
        piece.GetComponent<Renderer>().sharedMaterial=paint;
    }
    static void Assemble(){
        shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Editor/Beacon.shader");
        if(shader==null||!shader.isSupported||ShaderUtil.ShaderHasError(shader))
            throw new InvalidOperationException("Check Beacon.shader");
        body=new GameObject("Weather scout").transform;
        body.rotation=Quaternion.Euler(-4,14,0);
        Part("Spine",Ink,new V(0,.18f,.12f),new V(1.25f,2,1.35f));
        Part("Coat",Shell,new V(0,-.83f,0),new V(3.18f,2.77f,2.2f));
        Part("Gorget",Brass,new V(0,.02f,-.29f),new V(2.85f,.98f,2.01f));
        Part("Badge",Foam,new V(0,-.94f,-1.06f),new V(.98f,.98f,.2f));
        Part("Needle",Armour,new V(0,-.94f,-1.16f),new V(.24f,.73f,.13f),-33,true);
        Part("Head",Foam,new V(0,1.58f,0),new V(4.86f,3.19f,3));
        Part("Gasket",Shell,new V(0,1.56f,-.73f),new V(4.36f,2.55f,1.92f));
        Part("Visor",Ink,new V(0,1.54f,-.89f),new V(4.2f,2.33f,1.99f));
        Part("Aerial",Armour,new V(.65f,3.24f,.12f),new V(.15f,1.43f,.17f),-24,true);
        Part("Beacon",Brass,new V(.91f,3.8f,.12f),V.one*.56f);
        foreach(int s in new[]{-1,1}){
            Part("Eye",Eyes,new V(.71f*s,1.63f,-1.825f),new V(.33f,.72f,.19f));
            Part("Receiver",Armour,new V(2.29f*s,1.64f,.11f),new V(.9f,1.7f,1.43f));
            Part("Signal",Brass,new V(2.59f*s,1.65f,0),new V(.47f,1.23f,1.19f));
            Part("Sleeve",Armour,new V(1.68f*s,-.72f,.03f),new V(.85f,1.6f,.88f),33*s);
            Part("Glove",Foam,new V(2*s,-1.29f,-.05f),new V(1.16f,1.3f,1.18f),18*s);
            Part("Cuff",Brass,new V(1.85f*s,-.81f,0),new V(1.14f,.53f,1.08f),22*s);
            Part("Thigh",Ink,new V(.82f*s,-2.33f,0),new V(.94f,1.85f,.94f),9*s);
            Part("Boot",Armour,new V(.99f*s,-3.1f,0),new V(1.31f,1.65f,1.23f),8*s);
            Part("Toe",Brass,new V(1.12f*s,-3.56f,-.35f),new V(1.58f,.91f,1.85f));
        }
    }
    static void Pose(int k,int f){
        if(!body)Assemble();
        View take=(View)k;
        bool pale=k==2||k==3||k==4||k==11;
        cam.backgroundColor=C(pale?0xf6f7f8:0x102338).gamma;
        cam.orthographicSize=k==7||k==8?12.6f:5.4f;
        int mode=k==3||k==5?1:k==4||k==6||k==8?2:k==9?3:k==10?4:0;
        float target=k==0||k==11?0:k==9?.76f:1;
        float amount=SmoothStep(0,target,InverseLerp(32,128,f));
        foreach(Material paint in paints.Values){
            paint.SetFloat("_Mode",mode);
            paint.SetFloat("_Amount",amount);
        }
        meta.WriteLine(FormattableString.Invariant($"{k},{take},{f},{mode},{amount:F6},{cam.orthographicSize:F1}"));
    }
    public static void Record(){
        Capture("H10",Environment.GetEnvironmentVariable("YAM_BEACON_TAKE"),"beacon.mp4",Enum.GetNames(typeof(View)),
            "k,mode,f,shader,amount,size",Pose,new[]{0,24,32,44,55,66,80,96,112,128,154,195,239});
    }
}
}
