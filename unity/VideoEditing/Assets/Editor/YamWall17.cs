// F17: every revision uses the same camera, world, board pitch and grain.
// The break is a staged mesh swap. Clearance is an actual sphere query.
using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using V = UnityEngine.Vector3;
using static UnityEngine.Mathf;

namespace Yamyam.WallStudy {
public static class YamWall17 {
    const int W=1920, H=1080, Fps=60, WallLayer=27;
    const float Radius=.69f, Height=1.87f;
    const string OutRoot="D:/YamyamProduction/sakurai-258/quality-20261220/captures/";
    enum Cut { Whole, Saw, Comb, Bent, Torn, Low }
    static readonly Dictionary<Cut, GameObject> walls=new();
    static readonly List<GameObject> chips=new();
    static readonly Dictionary<int, Material> paint=new();
    static readonly float[] teeth={.11f,.37f,-.04f,.23f,.17f,-.1f,.29f};
    static Camera cam;
    static GameObject ball;
    static Texture2D pine;
    static Material heavy, iron, tip;
    static readonly int[] stain={0xb86b38,0xc58142,0xce8340,0xb4753c,0xbd7132,0xc67c36};

    static Color Tint(int v) => new Color32((byte)(v>>16),(byte)(v>>8),(byte)v,255);
    static Material Paint(int rgb,bool wood=false) {
        int id=wood?rgb+0x1000000:rgb;
        if(paint.TryGetValue(id,out var mat))return mat;
        var shader=Shader.Find("Universal Render Pipeline/Lit");
        if(!shader)throw new InvalidOperationException("URP Lit unavailable");
        mat=new Material(shader){name="Wall "+id.ToString("X")};
        mat.SetColor("_BaseColor",Tint(rgb));
        mat.SetFloat("_Smoothness",wood ? .16f:.27f);
        if(wood)mat.SetTexture("_BaseMap",pine);
        paint.Add(id,mat);
        return mat;
    }

    static Texture2D Grain() {
        var im=new Texture2D(128,512,TextureFormat.RGBA32,true);
        var color=new Color32[128*512];
        for(int y=0;y<512;y++) for(int x=0;x<128;x++){
            float u=x/128f, v=y/512f;
            float r=Sqrt(Pow((u-.41f)*2.8f,2)+Pow((v-.63f)*5,2));
            float wave=Sin(92*u+PerlinNoise(u*4,v*2)*7+3*Exp(-9*r));
            float value=.75f+.22f*PerlinNoise(u*23,v*4)+.08f*wave;
            if(r<.23f)value-=.19f*(1+Sin(r*72))*(1-r/.23f);
            byte b=(byte)RoundToInt(Clamp01(value)*255);
            color[y*128+x]=new Color32(b,b,b,255);
        }
        im.SetPixels32(color);im.Apply();return im;
    }

    static GameObject Prop(string name,PrimitiveType shape,V p,V size,Material mat,Transform parent=null) {
        var ob=GameObject.CreatePrimitive(shape);
        UnityEngine.Object.DestroyImmediate(ob.GetComponent<Collider>());
        ob.name=name;
        ob.transform.SetParent(parent,false);
        ob.transform.localPosition=p;
        ob.transform.localScale=size;
        ob.GetComponent<MeshRenderer>().sharedMaterial=mat;
        return ob;
    }

    static void Workshop() {
        var set=new GameObject("Pine workshop").transform;
        void Box(V p,V size,Material mat)=>Prop("Timber",PrimitiveType.Cube,p,size,mat,set);
        Box(new V(0,-.12f,0),new V(70,.22f,60),Paint(0x577c65));
        for(int i=-10;i<=10;i++){
            Box(new V(i*.61f,.015f,0),new V(.6f,.07f,12),Paint(i%2==0?0x805342:0x775042,true));
        }
        foreach(float side in new[]{-1f,1f}){
            float x=3.41f*side;
            Box(new V(x,2,0),new V(.38f,4.4f,.48f),heavy);
            Box(new V(x,.15f,0),new V(.52f,.42f,.6f),iron);
            for(int i=0;i<2;i++){
                float y=.5f+i*3.12f;
                Box(new V(x,y,0),new V(.43f,.16f,.55f),iron);
                Prop("Rivet",PrimitiveType.Sphere,new V(x,y,-.282f),V.one*.08f,Paint(0xe8b754),set);
            }
        }
        Box(new V(0,4.05f,0),new V(8,.27f,.6f),heavy);
        Box(new V(0,4.22f,0),new V(8.2f,.10f,.7f),iron);
        for(int i=0;i<2;i++){
            float y=.3f+i*3.44f;
            Box(new V(0,y,0),new V(6.6f,.16f,.28f),Paint(0x764124,true));
            for(int n=-6;n<=6;n++)
                Prop("Bolt",PrimitiveType.Sphere,new V(n*.5f,y,-.16f),V.one*.06f,iron,set);
        }
        for(int i=-11;i<=11;i++){
            float h=1.6f+1.1f*(1+Sin(i*11.3f));
            var p=new V(1.4f*i,0,8+1.8f*Cos(i*6.7f));
            Box(p+V.up*(h*.35f),new V(.17f,h*.7f,.17f),heavy);
            for(int j=-1;j<=1;j++)
                Prop("Crown",PrimitiveType.Sphere,p+new V(j*.44f,h-.31f*Abs(j),0),
                     new V(1.06f,1.5f,1.14f),Paint(new[]{0x568250,0x2b7759,0x84a646}[Abs(i+j)%3]),set);
        }
        for(int n=-5;n<=5;n++)
            Prop("Hill",PrimitiveType.Sphere,new V(8*n,-1,19),new V(15,7+4*Cos(n*3),12),Paint(0x659899),set);
        ball=Prop("Clearance gauge",PrimitiveType.Sphere,V.zero,V.one*Radius*2,Paint(0x168a94));
        for(int j=-1;j<=1;j++){
            float r=Sqrt(.25f-.035f*j*j);
            Prop("Band",PrimitiveType.Cylinder,new V(0,j*.187f,0),
                new V(2*r+.018f,.014f,2*r+.018f),Paint(0xf3c661),ball.transform);
        }
    }

    // The two strips on either side of the opening have separate broken edges.
    static void Board(Transform group,Cut cut,int index,int half) {
        const int N=12;
        var v=new List<V>();
        var faces=new List<int>();
        var ends=new List<int>();
        var uv=new List<Vector2>();
        void Quad(V a,V b,V c,V d,bool end=false) {
            int m=v.Count;
            foreach(V p in new[]{a,b,c,d}){
                v.Add(p);
                uv.Add(new Vector2((p.x+.24f)/.48f+.3f*index,p.y*.31f+.419f*index));
            }
            (end?ends:faces).AddRange(new[]{m,m+1,m+2,m,m+2,m+3});
        }
        V P(int i,bool top,bool rear) {
            float u=(float)i/N;
            float z=rear ? .091f:-.091f;
            float y=top?4f:.065f;
            if(half!=0 && top==(half<0)){
                float fuzz=0;
                if(cut==Cut.Comb)fuzz=i%2==0?-.14f:.14f;
                if(cut==Cut.Torn || cut==Cut.Bent || cut==Cut.Low){
                    fuzz=teeth[half>0?index+3:3-index]+.082f*Sin(index*1.3f+7*u);
                    if(i==Abs(4*index+3)%10+1)fuzz-=.154f;
                    if(i==Abs(7*index+6)%11)fuzz+=.148f;
                    fuzz+=.048f*Sin(i*16+index*77+(rear ? .95f:.0f));
                    if(cut==Cut.Low && index==0 && half==1)fuzz-=.78f;
                    if(cut==Cut.Bent)z-=.42f+.2f*Cos(index*4);
                }
                y=half>0?3.02f+fuzz:.80f-.56f*fuzz;
            }
            return new V((u-.5f)*.486f,y,z);
        }
        for(int i=0;i<N;i++){
            int j=i+1;
            Quad(P(i,false,false),P(i,true,false),P(j,true,false),P(j,false,false));
            Quad(P(j,false,true),P(j,true,true),P(i,true,true),P(i,false,true));
            Quad(P(i,true,false),P(i,true,true),P(j,true,true),P(j,true,false),half<0);
            Quad(P(i,false,true),P(i,false,false),P(j,false,false),P(j,false,true),half>0);
        }
        Quad(P(0,false,true),P(0,true,true),P(0,true,false),P(0,false,false));
        Quad(P(N,false,false),P(N,true,false),P(N,true,true),P(N,false,true));
        var mesh=new Mesh(){name=$"{cut} {index} {half}"};
        mesh.SetVertices(v);mesh.SetUVs(0,uv);mesh.subMeshCount=2;
        mesh.SetTriangles(faces,0);mesh.SetTriangles(ends,1);mesh.RecalculateNormals();mesh.RecalculateBounds();
        var plank=new GameObject(mesh.name){layer=WallLayer};
        plank.transform.SetParent(group,false);
        plank.transform.localPosition=V.right*index*.5f;
        plank.AddComponent<MeshFilter>().sharedMesh=mesh;
        plank.AddComponent<MeshRenderer>().sharedMaterials=new[]{Paint(stain[(index+6)%6],true),tip};
        plank.AddComponent<MeshCollider>().sharedMesh=mesh;
    }

    static void Select(Cut version) {
        foreach(var e in walls)e.Value.SetActive(e.Key==version);
        Physics.SyncTransforms();
    }

    [MenuItem("Yamyam/Graphics/17 Build workshop")]
    public static void Make() {
        if(!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        walls.Clear();paint.Clear();chips.Clear();
        pine=Grain();heavy=Paint(0x4b2b25,true);iron=Paint(0x203c47);tip=Paint(0xf2c683);
        Workshop();
        foreach(Cut cut in Enum.GetValues(typeof(Cut))){
            var group=walls[cut]=new GameObject("Opening "+cut);
            for(int i=-6;i<=6;i++){
                if(Abs(i)>3 || cut==Cut.Whole) Board(group.transform,cut,i,0);
                else {
                    Board(group.transform,cut,i,-1);
                    Board(group.transform,cut,i,1);
                }
            }
        }
        for(int i=0;i<28;i++){
            var chip=Prop("Split fragment",PrimitiveType.Cube,V.zero,new V(.05f+.04f*(i%3),.25f+.16f*(i%4),.087f),
                          i%5==0?tip:Paint(stain[i%6],true));
            chip.SetActive(false);chips.Add(chip);
        }
        RenderSettings.ambientMode=AmbientMode.Trilight;
        RenderSettings.ambientSkyColor=Tint(0xd8ebf3);
        RenderSettings.ambientEquatorColor=Tint(0xb8bfda);
        RenderSettings.ambientGroundColor=Tint(0xa97a62);
        RenderSettings.fog=false;RenderSettings.skybox=null;
        var sun=new GameObject("Morning sun").AddComponent<Light>();
        sun.type=LightType.Directional;sun.color=Tint(0xffebcc);
        sun.intensity=1.65f;sun.shadows=LightShadows.Soft;sun.transform.eulerAngles=new V(33,-34,0);
        RenderSettings.sun=sun;
        cam=new GameObject("Wall camera").AddComponent<Camera>();
        cam.transform.SetPositionAndRotation(new V(0,2,-9),Quaternion.identity);
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=Tint(0xb6deed);
        cam.nearClipPlane=.05f;cam.farClipPlane=100;cam.aspect=W/(float)H;
        cam.allowHDR=false;
        Select(Cut.Torn);
        ball.SetActive(false);
        View(0,2,0,0,8.6f);
    }

    static void View(float x,float y,float yaw,float down,float distance) {
        Quaternion angle=Quaternion.Euler(down,yaw,0);
        cam.transform.SetPositionAndRotation(new V(x,y,0)-angle*V.forward*distance,angle);
        cam.fieldOfView=29;
    }

    static void Burst(float t) {
        for(int i=0;i<chips.Count;i++){
            var chip=chips[i];
            bool flying=t>=0 && t<1.45f;
            chip.SetActive(flying);
            if(!flying)continue;
            float sign=i%2==0?1:-1;
            var p=new V(sign*(.22f+.32f*(i%5)),1.2f+.38f*(i%4),0);
            var velocity=new V(sign*(1.2f+.25f*(i%7)),1.8f+.45f*(i%6),1.6f+(i%7)*.74f);
            p+=velocity*t+V.down*4.905f*t*t;
            var spin=Quaternion.Euler(204*t+i*65,83*t,sign*t*248);
            if(p.y<.13f){
                p.y=.13f;
                spin=Quaternion.Euler(90,i*51,0);
            }
            chip.transform.SetPositionAndRotation(p,spin);
        }
    }

    static bool AtGate(float z) =>
        Physics.CheckSphere(new V(0,Height,z),Radius,1<<WallLayer,QueryTriggerInteraction.Ignore);

    static void Place(int shot,int time) {
        float t=time/(float)Fps, u=SmoothStep(0,1,time/239f);
        ball.SetActive(false);Burst(-1);
        View(0,2,0,0,8.65f);
        if(shot==0){
            if(time==56)Select(Cut.Torn);
            ball.SetActive(true);
            ball.transform.position=new V(0,Height,-.78f+4.3f*(t-56f/Fps));
            ball.transform.rotation=Quaternion.Euler(180*t,0,12);
            Burst(t-56f/Fps);
            View(0,2,15,6,9.2f);
        } else if(shot<4){
            View(.18f*u,2.98f,10-15*u,-13,2.37f);
        } else if(shot<6){
            View(0,2.97f,12+52*u,-11,3.38f);
        } else if(shot<9){
            View(0,2,0,0,8.64f+u*.7f);
        } else if(shot==9){
            View(0,2.95f,180+u*25,4,3.43f);
        } else {
            float z=Min(2.4f,-3.4f+time*.034f);
            bool blocked=shot==10;
            ball.SetActive(true);
            ball.transform.position=new V(0,Height,blocked?Min(z,stop):z);
            ball.transform.rotation=Quaternion.Euler(124*ball.transform.position.z,0,10);
            View(.08f,1.96f,48,5,7.4f);
        }
    }

    static float stop;
    static readonly Cut[] Takes={Cut.Whole,Cut.Saw,Cut.Comb,Cut.Torn,Cut.Bent,Cut.Torn,
                                 Cut.Saw,Cut.Comb,Cut.Torn,Cut.Torn,Cut.Low,Cut.Torn};

    static void Check(string folder) {
        // Keep the last clear centre and log the first overlapped sphere for each wall.
        using var log=new StreamWriter(Path.Combine(folder,"clearance.csv"));
        log.WriteLine("version,radius,height,overlap,firstCentreZ");
        foreach(var v in new[]{Cut.Low,Cut.Torn}){
            Select(v);
            bool blocked=false;
            float z=0;
            for(int i=-180;i<=180;i++){
                z=i*.01f;
                if(AtGate(z)){blocked=true;stop=z-.01f;break;}
            }
            log.WriteLine(FormattableString.Invariant($"{v},{Radius},{Height},{blocked},{z:0.00}"));
            if((v==Cut.Low)!=blocked)throw new InvalidDataException("Unexpected clearance in "+v);
        }
    }

    public static void Record() {
        if(!Application.isBatchMode)throw new InvalidOperationException("Use a separate batch job");
        string key=Environment.GetEnvironmentVariable("YAM_WALL_TAKE");
        if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
            throw new InvalidDataException("Set an unused take id");
        string folder=OutRoot+"F17-"+key;
        bool test=key.StartsWith("pilot");
        if(Directory.Exists(folder))throw new IOException("Existing take is protected");
        Directory.CreateDirectory(folder);
        Make();Check(folder);
        var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        rt.antiAliasing=4;
        if(!rt.Create())throw new IOException("Failed to create camera texture");
        var tex=new Texture2D(W,H,TextureFormat.RGBA32,false,false);
        var prev=RenderTexture.active;
        var pipeline=GraphicsSettings.currentRenderPipeline;
        if(!pipeline)throw new InvalidOperationException("Expected URP");
        using var meta=new StreamWriter(Path.Combine(folder,"shots.csv"));
        meta.WriteLine("shot,cut,startFrame,length");
        using var ffmpeg=new System.Diagnostics.Process();
        if(!test){
            var path=Path.Combine(folder,"wall.mp4");
            ffmpeg.StartInfo=new System.Diagnostics.ProcessStartInfo("ffmpeg",
                "-v error -nostdin -n -f rawvideo -pix_fmt rgba -s 1920x1080 -r 60 -i pipe:0 "+
                "-vf vflip -c:v libx264 -preset veryfast -threads 5 -crf 14 -pix_fmt yuv420p -movflags +faststart \""+path+"\"")
                {UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true};
            ffmpeg.Start();
        }
        int frames=0;
        try{
            cam.targetTexture=rt;
            cam.Render();
            for(int shot=0;shot<Takes.Length;shot++){
                Select(Takes[shot]);
                meta.WriteLine($"{shot},{Takes[shot]},{shot*240},240");
                for(int i=0;i<240;i++){
                    if(test && !(i==0 || i==56 || i==76 || i==119 || i==219))continue;
                    Place(shot,i);
                    cam.Render();
                    RenderTexture.active=rt;
                    tex.ReadPixels(new Rect(0,0,W,H),0,0,false);
                    if(test)File.WriteAllBytes(Path.Combine(folder,$"{shot:D2}_{i:D3}.png"),tex.EncodeToPNG());
                    else{
                        var bytes=tex.GetRawTextureData();
                        ffmpeg.StandardInput.BaseStream.Write(bytes,0,bytes.Length);
                    }
                    frames++;
                }
            }
        }finally{
            if(!test){
                ffmpeg.StandardInput.Close();
                ffmpeg.WaitForExit();
                if(ffmpeg.ExitCode!=0)throw new IOException("Video pipe failed");
            }
            cam.targetTexture=null;RenderTexture.active=prev;rt.Release();
        }
        if(frames!=(test?60:2880))throw new InvalidDataException("Wrong frame count");
        File.WriteAllText(Path.Combine(folder,"captured.txt"),
            $"{Application.unityVersion} {pipeline.name} {SystemInfo.graphicsDeviceName} {W}x{H} @ {Fps} {frames}");
    }
}
}
