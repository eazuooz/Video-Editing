using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using V=UnityEngine.Vector3;
using P=UnityEngine.Color32;

namespace Yamyam.Tech {
    // Inspect the actual Block and spin clips in a flat-colour pose view, with and without the shield or cloak.
    // Project triangles on the CPU, leaving the GPU to the channel's separate dub job.
    public static class ShieldStudy {
        const int W=1920,H=1080;
        static readonly P[] pixels=new P[W*H];
        static readonly float[] depth=new float[W*H];
        static readonly V sun=new V(-.52f,.82f,-.76f).normalized;
        static readonly Quaternion camera=Quaternion.Inverse(Quaternion.Euler(0,-43,0));
        static readonly V center=new V(0,1.16f,0);
        static V Project(V world){
            V p=camera*(world-center);
            return new V(W/2+p.x*H/3.24f,H/2+p.y*H/3.24f,p.z);
        }
        static void Face(V a,V b,V c,Color baseColour){
            V d=b-a,e=c-a;
            float det=d.x*e.y-d.y*e.x;
            if(Abs(det)<.001f)return;
            int x0=Max(0,CeilToInt(Min(a.x,Min(b.x,c.x))));
            int x1=Min(W-1,FloorToInt(Max(a.x,Max(b.x,c.x))));
            int y0=Max(0,CeilToInt(Min(a.y,Min(b.y,c.y))));
            int y1=Min(H-1,FloorToInt(Max(a.y,Max(b.y,c.y))));
            V n=V.Cross(new V(d.x,d.y,333*d.z),new V(e.x,e.y,333*e.z)).normalized;
            if(n.z>0)n=-n;
            float shade=.47f+.53f*Max(0,V.Dot(sun,n));
            P color=new Color(baseColour.r*shade,baseColour.g*shade,baseColour.b*shade,1);
            for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
                float u=((x-a.x)*e.y-(y-a.y)*e.x)/det;
                if(u<0||u>1)continue;
                float v=(d.x*(y-a.y)-d.y*(x-a.x))/det;
                if(v<0||u+v>1)continue;
                int k=y*W+x;
                float z=a.z+d.z*u+e.z*v;
                if(depth[k]<=z)continue;
                pixels[k]=color;
                depth[k]=z;
            }
        }
        static void Draw(Renderer part,Mesh scratch,bool shield){
            Mesh m;
            if(part is SkinnedMeshRenderer sk){sk.BakeMesh(scratch);m=scratch;}
            else if(part.TryGetComponent<MeshFilter>(out var filter))m=filter.sharedMesh;
            else return;
            V[] vertices=m.vertices;
            int[] tri=m.triangles;
            var transform=part.localToWorldMatrix;
            for(int i=0;i<vertices.Length;i++)vertices[i]=Project(transform.MultiplyPoint3x4(vertices[i]));
            P tint=shield?new P(248,156,68,255):
                part.name=="Knight_ArmLeft"||part.name=="Knight_ArmRight"?new P(97,255,188,255):new P(157,214,224,255);
            for(int i=0;i<tri.Length;i+=3)Face(vertices[tri[i]],vertices[tri[i+1]],vertices[tri[i+2]],tint);
        }
        public static void Record(){
            if(!Application.isBatchMode)throw new InvalidOperationException("Use batch mode");
            string key=Environment.GetEnvironmentVariable("YAM_SHIELD");
            if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
                throw new ArgumentException("Use a new take id");
            string dir="D:/YamyamProduction/sakurai-258/quality-20261220/captures/K09-"+key;
            if(Directory.Exists(dir))throw new IOException("Previous take protected");
            Directory.CreateDirectory(dir);
            bool pilot=key.StartsWith("pilot");
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            const string path="Assets/ThirdParty/KayKitAdventurers/Knight.fbx";
            var figure=UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(path));
            if(figure.TryGetComponent<Animator>(out var anim))anim.enabled=false;
            var poses=AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>();
            var block=poses.Single(c=>c.name=="Block");
            var spin=poses.Single(c=>c.name=="2H_Melee_Attack_Spin");
            var parts=figure.GetComponentsInChildren<Transform>(true);
            foreach(var t in parts){
                if(t.name.Contains("Sword"))t.gameObject.SetActive(t.name=="1H_Sword");
                if(t.name.Contains("Shield"))t.gameObject.SetActive(t.name=="Round_Shield");
            }
            var shield=parts.First(p=>p.name=="Round_Shield");
            var cape=parts.First(p=>p.name=="Knight_Cape");
            var hand=parts.First(p=>p.name=="hand.l");
            var screen=new Texture2D(W,H,TextureFormat.RGBA32,false);
            var scratch=new Mesh();
            using var csv=new StreamWriter(Path.Combine(dir,"arm.csv"));
            csv.WriteLine("pass,frame,x,y");
            using var enc=new System.Diagnostics.Process();
            if(!pilot){
                enc.StartInfo=new System.Diagnostics.ProcessStartInfo("ffmpeg",
                    "-v error -nostdin -n -f rawvideo -pix_fmt rgba -s 1920x1080 -r 60 -i pipe:0 "+
                    "-vf vflip -filter_threads 2 -c:v libx264 -preset veryfast -threads 4 -crf 12 -g 60 "+
                    "-pix_fmt yuv420p -movflags +faststart \""+Path.Combine(dir,"shield.mp4")+"\""){
                    UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true};
                enc.Start();
            }
            int count=0;
            try{
                for(int pass=0;pass<4;pass++){
                  var clip=pass<2?block:spin;
                  foreach(var t in parts){
                      if(t.name.Contains("Sword"))t.gameObject.SetActive(t.name==(pass<2?"1H_Sword":"2H_Sword"));
                  }
                  var renderers=figure.GetComponentsInChildren<Renderer>();
                  for(int f=0;f<240;f++){
                    if(pilot&&f!=0&&f!=50&&f!=149&&f!=99&&f!=122)continue;
                    clip.SampleAnimation(figure,clip.length*f/240);
                    figure.transform.SetPositionAndRotation(V.zero,Quaternion.Euler(0,180,0));
                    var xy=Project(hand.position);
                    csv.WriteLine(FormattableString.Invariant($"{pass},{f},{xy.x:F2},{H-xy.y:F2}"));
                    Array.Fill(depth,float.PositiveInfinity);
                    Array.Fill(pixels,new P(29,52,74,255));
                    foreach(var r in renderers){
                        bool isShield=r.transform==shield || r.transform.IsChildOf(shield);
                        if(isShield&&pass!=0)continue;
                        bool isCape=r.transform==cape||r.transform.IsChildOf(cape);
                        if(isCape&&pass==3)continue;
                        Draw(r,scratch,isShield||(pass==2&&isCape));
                    }
                    screen.SetPixels32(pixels);
                    if(pilot)File.WriteAllBytes(Path.Combine(dir,$"{pass:00}_{f:000}.png"),screen.EncodeToPNG());
                    else{
                        var data=screen.GetRawTextureData();
                        enc.StandardInput.BaseStream.Write(data,0,data.Length);
                    }
                    count++;
                  }
                }
            }finally{
                if(!pilot){
                    enc.StandardInput.Close();
                    enc.WaitForExit();
                    if(enc.ExitCode!=0)throw new IOException("Video conversion failed");
                }
                UnityEngine.Object.DestroyImmediate(scratch);
                UnityEngine.Object.DestroyImmediate(screen);
                UnityEngine.Object.DestroyImmediate(figure);
            }
            File.WriteAllText(Path.Combine(dir,"captured.txt"),
                $"Unity {Application.unityVersion} · CPU Block and Spin · 1920x1080 @ 60 · {count} frames");
        }
    }
}
