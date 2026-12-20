#if UNITY_EDITOR
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;
using Yamyam.DesignSpecificsV2;
using Process = System.Diagnostics.Process;

namespace Yamyam.WorkEthic
{
    // The two demonstrations use identical input at local frame 180.
    // The other three takes isolate the possible outcomes for the proposal.
    public sealed class RiverChoice : DsLessonStage
    {
        const int Fps = 60, Total = 1620;
        const float Ppu = 80;
        const string FishGuid = "8584167ce660d7e409819311fe14f2c6";
        const string Workspace = "D:/YamyamProduction/sakurai-258/";
        static readonly Color Water = Hex("17616B"), Ink = Hex("0D1819");
        static readonly Color Reed = Hex("8CB793"), Accent = Hex("FFD678");

        [Serializable]
        public struct Sample
        {
            public int frame, pass, local, input, shadowAge, points;
            public bool click, selected, keep, showShadow;
            public float shadowX, shadowY;
        }

        // Resolve every state from the requested frame; seeking directly to
        // a pilot sample must not carry state across the reset between takes.
        public static Sample At(int frame)
        {
            if (frame < 0 || frame >= Total) throw new ArgumentOutOfRangeException(nameof(frame));
            int pass = frame < 720 ? frame / 360 : 2 + (frame - 720) / 300;
            int f = frame < 720 ? frame % 360 : (frame - 720) % 300;
            int input = pass < 2 ? 180 : 90;
            int elapsed = f - input;
            int age = pass < 2 ? f - (pass == 0 ? 216 : 54) : -1;
            bool visible = age >= 0 && age < 90;
            // -1 means there is no score to display, distinct from a miss.
            int score = pass == 2 && elapsed >= 30 ? 1 :
                        pass >= 3 && elapsed >= 124 ? (pass == 3 ? 3 : 0) : -1;
            return new Sample {
                frame = frame, pass = pass, local = f, input = input, click = elapsed == 0,
                selected = elapsed >= 0, keep = pass == 2, points = score,
                shadowAge = visible ? age : -1, showShadow = visible,
                shadowX = visible ? 780 + 860 * age / 89f : 0,
                shadowY = visible ? 345 - (float)Math.Sin(age * Math.PI / 89) * 47 : 0
            };
        }

        Sample state;
        Text title, status, leftChoice, rightChoice;
        Image leftBoard, rightBoard;
        GameObject smallFish, shadow, largeFish, bobber, wave;
        readonly GameObject[] waterLines = new GameObject[12];

        static Vector3 XY(float x, float y, float height)
            => new Vector3((x - 960) / Ppu, height, (540 - y) / Ppu);

        GameObject Bar(string name, float x, float y, float w, float h, float depth, Color color)
        {
            var go = Box(name, XY(x,y,depth), new Vector3(w/Ppu,.016f,h/Ppu), color);
            var renderer = go.GetComponent<Renderer>();
            renderer.sharedMaterial = Mat(color,true);
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            return go;
        }

        GameObject Ring(string name, float x, float y, float radius, float height, Color color, float width)
        {
            var vertices = new Vector3[65];
            for (int i=0; i<vertices.Length; i++)
            {
                float a = Mathf.PI * i / 32;
                vertices[i] = new Vector3(radius*Mathf.Cos(a)/Ppu,0,radius*Mathf.Sin(a)/Ppu);
            }
            var ring = Line(name, vertices, color, width/Ppu);
            ring.transform.position = XY(x,y,height);
            ring.GetComponent<Renderer>().shadowCastingMode = ShadowCastingMode.Off;
            return ring;
        }

        GameObject Fish(string name, float width, bool silhouette)
        {
            string path = AssetDatabase.GUIDToAssetPath(FishGuid);
            if (string.IsNullOrEmpty(path)) throw new FileNotFoundException("Missing WE06 Fish_1 prefab");
            var model = AssetAt(path, Vector3.zero, 1);
            var pivot = new GameObject(name);
            pivot.transform.SetParent(transform,false);
            model.transform.SetParent(pivot.transform,false);
            // The FBX is long along Z. Show its YZ profile to the overhead camera.
            model.transform.rotation = Quaternion.Euler(0,-90,0) * Quaternion.Euler(0,0,-90);
            var rs = model.GetComponentsInChildren<Renderer>(true);
            var bounds = rs[0].bounds;
            foreach (var r in rs)
            {
                bounds.Encapsulate(r.bounds);
                r.shadowCastingMode = ShadowCastingMode.Off;
                r.receiveShadows = false;
                GameObjectUtility.SetStaticEditorFlags(r.gameObject,0);
                if (silhouette) r.sharedMaterial = Mat(Hex("0B323B"),true);
            }
            if (bounds.size.x < .01f) throw new InvalidOperationException("Check Fish_1 orientation");
            model.transform.position -= bounds.center;
            pivot.transform.localScale = Vector3.one*(width/(bounds.size.x*Ppu));
            Layer(pivot);
            return pivot;
        }

        public override void Build()
        {
            camera.transform.SetPositionAndRotation(new Vector3(0,20,0),Quaternion.Euler(90,0,0));
            camera.orthographicSize = 540/Ppu;
            camera.aspect = 16f/9;
            camera.backgroundColor = Ink;
            transform.Find("Dark stage").gameObject.SetActive(false);

            // Clear lower 190 px for the channel's caption pass.
            title = Label("",825,75,54,Accent,1480,96);
            title.alignment = TextAnchor.MiddleLeft;
            Bar("River",960,393,1744,448,.01f,Water);
            Bar("North bank",960,165,1744,19,.05f,Hex("416955"));
            Bar("South bank",960,619,1744,19,.05f,Hex("416955"));
            for (int i=0; i<waterLines.Length;i++)
                waterLines[i] = Bar("Current",0,0,62+18*(i%4),5,.09f,Hex("337C80"));
            for (int i=0; i<21; i++)
            {
                bool upper=i%2==0;
                var grass = Bar("Grass",788+((i*313)%980),upper?182:603,9,34+7*(i%4),.11f,Reed);
                grass.transform.localRotation = Quaternion.Euler(0,18*(i%3-1),0);
            }
            for (int i=0; i<6; i++)
            {
                float x=134+i*86;
                Bar("Plank",x,389,80,373,.19f,i%2==0?Hex("966344"):Hex("AC7651"));
                foreach (float y in new[]{223f,554f})
                    Bar("Pin",x,y,10,10,.23f,Hex("533B2D"));
            }
            // Net and rim remain identifiable with or without the catch.
            for (int k=-5; k<=5; k++)
            {
                float offset=k*26;
                float side=2*Mathf.Sqrt(152*152-offset*offset);
                Bar("Mesh",345+offset,389,4,side,.27f,Hex("49392E"));
                Bar("Mesh",345,389+offset,side,4,.30f,Hex("49392E"));
            }
            Ring("Net rim",345,389,153,.38f,Hex("F4D6A1"),13);

            smallFish=Fish("Catch",209,false);
            shadow=Fish("Shadow",340,true);
            largeFish=Fish("Prize",278,false);
            bobber=Sphere("Float",Vector3.zero,.39f,Accent);
            bobber.GetComponent<Renderer>().sharedMaterial=Mat(Accent,true);
            bobber.GetComponent<Renderer>().shadowCastingMode=ShadowCastingMode.Off;
            wave=Ring("Ripple",1340,444,108,.41f,Hex("B8E5DA"),5);

            status=Label("",960,688,46,White,1744,84);
            leftBoard=RectUI(511,805,842,96,Hex("244240"));
            rightBoard=RectUI(1409,805,842,96,Hex("244240"));
            leftChoice=Label("",511,805,43,White,820,80);
            rightChoice=Label("",1409,805,43,White,820,80);
        }

        public override void Apply(float t)
        {
            int frame=Mathf.Clamp(Mathf.RoundToInt(t*Fps),0,Total-1);
            state=At(frame);
            int f=state.local, e=f-state.input;
            bool test=state.pass<2, cast=state.selected && !state.keep;
            // Background motion and choice UI are identical for the two tests.
            for (int i=0; i<waterLines.Length; i++)
            {
                float x=740+(i*313)%970+37*Mathf.Sin(.031f*f+i);
                waterLines[i].transform.position=XY(x,223+((i*131)%341),.09f);
            }
            title.text=test?"한 마리를 걸어 볼까요?":"챙길까, 더 큰 물고기를 노릴까?";
            shadow.SetActive(state.showShadow);
            shadow.transform.position=XY(state.shadowX,state.shadowY,1.45f);
            float sway=state.showShadow?Mathf.Sin(state.shadowAge*.24f)*4:0;
            shadow.transform.rotation=Quaternion.Euler(0,sway,0);

            float flight=Mathf.Clamp01(e/40f);
            smallFish.SetActive(!cast || e<40);
            smallFish.transform.position=cast
                ? XY(345+995*flight,389+55*flight-142*Mathf.Sin(Mathf.PI*flight),2.4f)
                : XY(345,389,1.5f);
            smallFish.transform.rotation=Quaternion.Euler(0,cast?-12+54*flight:-12,0);

            bool floating=cast && e>=40 && state.points<0;
            bobber.SetActive(floating);
            bobber.transform.position=XY(1340,444+3*Mathf.Sin(f*.18f),.59f);
            wave.SetActive(floating);
            float radius=.15f+.85f*(Math.Max(0,e-40)%54)/54f;
            wave.transform.localScale=Vector3.one*radius;

            bool success=state.pass==3 && e>=84;
            largeFish.SetActive(success);
            float land=Mathf.Clamp01((e-84)/40f);
            largeFish.transform.position=XY(1340-995*land,444-55*land-129*Mathf.Sin(Mathf.PI*land),2.4f);
            largeFish.transform.rotation=Quaternion.Euler(0,175+9*Mathf.Sin(land*Mathf.PI),0);

            status.text=state.points==1?"한 마리를 챙겼어요  ·  1점":
                state.points==3?"더 큰 물고기를 잡았어요  ·  3점":
                state.points==0?"큰 물고기를 놓쳤어요  ·  0점":
                !state.selected?"잡은 물고기 한 마리":
                state.keep?"어망에 남겼어요":"미끼로 던졌어요";
            leftChoice.text="어망에 보관";
            rightChoice.text="미끼로 사용";
            leftBoard.color=state.selected && state.keep?Teal:Hex("244240");
            rightBoard.color=cast?Accent:Hex("244240");
            leftChoice.color=state.selected && state.keep?Ink:White;
            rightChoice.color=cast?Ink:White;
        }

        public override string TelemetryJson() => JsonUtility.ToJson(state);

        const string SceneRoot = "Assets/VideoScenes/work-ethic/WE06";
        static readonly int[] Pilot = {
            0,54,112,179,180,216,274,305,359,360,414,472,503,539,540,719,
            720,810,930,1020,1110,1214,1234,1320,1410,1534,1619
        };
        static RiverChoice stage;
        static Texture2D pixels;
        static RenderTexture target;
        static StreamWriter telemetry;
        static Process encoder;
        static string folder, scenePath;
        static bool render, prepared, priorAsync;
        static int cursor, warmup;
        static string Arg(string name)
        {
            var args = Environment.GetCommandLineArgs();
            int n = Array.IndexOf(args, name);
            if (n < 0 || n == args.Length - 1) throw new ArgumentException("Missing " + name);
            return args[n + 1];
        }

        public static void Run()
        {
            if (!Application.isBatchMode) throw new InvalidOperationException("Run WE06 in a dedicated batch Editor.");
            priorAsync = ShaderUtil.allowAsyncCompilation;
            try
            {
                string mode = Arg("-we06Mode"), version = Arg("-we06Version");
                if (mode != "pilot" && mode != "render") throw new ArgumentException("Choose pilot or render.");
                if (!System.Text.RegularExpressions.Regex.IsMatch(version, @"\Awe06-v[0-9]+\z"))
                    throw new ArgumentException("Expected a we06- version.");
                string expected = Path.GetFullPath($"{Workspace}{version}/work/VideoEditing/Assets");
                if (!string.Equals(expected, Path.GetFullPath(Application.dataPath), StringComparison.OrdinalIgnoreCase))
                    throw new InvalidOperationException("Expected a dedicated WE06 work project.");
                render = mode == "render";
                string output = $"{Workspace}{version}/captures/WE06/{mode}";
                if (Directory.Exists(output)) throw new IOException("Existing WE06 output preserved. Choose a new version.");
                if (!AssetDatabase.IsValidFolder(SceneRoot)) throw new DirectoryNotFoundException(SceneRoot);
                Directory.CreateDirectory(output);
                folder = output;
                ShaderUtil.allowAsyncCompilation = false;
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                stage = new GameObject("WE06 River Choice").AddComponent<RiverChoice>();
                stage.slug = "WE06";
                stage.cutId = "RiverChoice";
                stage.frames = Total;
                stage.Initialize();
                stage.Build();
                stage.Apply(0);
                Canvas.ForceUpdateCanvases();
                scenePath = AssetDatabase.GenerateUniqueAssetPath(SceneRoot + "/RiverChoice.unity");
                if (String.IsNullOrEmpty(scenePath) || !EditorSceneManager.SaveScene(scene, scenePath))
                    throw new IOException("Could not save the generated WE06 scene.");

                target = new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4 };
                if (!target.Create()) throw new InvalidOperationException("No render target. The Editor requires graphics.");
                stage.camera.targetTexture = target;
                pixels = new Texture2D(1920, 1080, TextureFormat.RGBA32, false);
                telemetry = new StreamWriter(Path.Combine(folder, "frames.jsonl"), false, new System.Text.UTF8Encoding(false));
                if (render)
                {
                    string movie = Path.Combine(folder, "unity.mp4");
                    string args = "-hide_banner -loglevel error -n -f rawvideo -pixel_format rgba -video_size 1920x1080 " +
                        "-framerate 60 -i pipe:0 -vf vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p " +
                        "-an -c:v libx264 -preset fast -crf 18 -threads 2 -g 60 -pix_fmt yuv420p -color_primaries bt709 " +
                        "-color_trc bt709 -colorspace bt709 -movflags +faststart \"" + movie + "\"";
                    encoder = Process.Start(new System.Diagnostics.ProcessStartInfo("ffmpeg", args) {
                        UseShellExecute = false, CreateNoWindow = true, RedirectStandardInput = true
                    });
                    if (encoder == null) throw new IOException("ffmpeg did not start.");
                }
                cursor = 0;
                warmup = 6;
                prepared = false;
                EditorApplication.update += Tick;
            }
            catch (Exception e) { Finish(e); }
        }

        static void Tick()
        {
            try
            {
                int frame = render ? cursor : Pilot[cursor];
                if (!prepared)
                {
                    stage.Apply(frame / (float)Fps);
                    stage.FlushPoses();
                    Physics.SyncTransforms();
                    Canvas.ForceUpdateCanvases();
                    EditorApplication.QueuePlayerLoopUpdate();
                    prepared = true;
                    return;
                }
                Canvas.ForceUpdateCanvases();
                RenderPipeline.SubmitRenderRequest(stage.camera,
                    new UniversalRenderPipeline.SingleCameraRequest { destination = target });
                if (warmup > 0) { warmup--; EditorApplication.QueuePlayerLoopUpdate(); return; }

                var previous = RenderTexture.active;
                try
                {
                    RenderTexture.active = target;
                    pixels.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0);
                    pixels.Apply(false);
                }
                finally { RenderTexture.active = previous; }
                if (render)
                {
                    var bytes = pixels.GetRawTextureData<byte>();
                    encoder.StandardInput.BaseStream.Write(bytes.ToArray(), 0, bytes.Length);
                }
                else File.WriteAllBytes(Path.Combine(folder, $"frame-{frame:D5}.png"), pixels.EncodeToPNG());
                telemetry.WriteLine(stage.TelemetryJson());
                prepared = false;
                cursor++;
                if (cursor == (render ? Total : Pilot.Length)) Finish(null);
            }
            catch (Exception e) { Finish(e); }
        }

        [Serializable]
        sealed class Receipt
        {
            public string status, scene, unity;
            public string[] assets;
            public int completed, fps = Fps, width = 1920, height = 1080;
            public bool humanReviewed = false;
        }

        static void Finish(Exception error)
        {
            EditorApplication.update -= Tick;
            try
            {
                if (encoder != null)
                {
                    encoder.StandardInput.Close();
                    encoder.WaitForExit();
                    if (encoder.ExitCode != 0) throw new IOException($"ffmpeg exited {encoder.ExitCode}.");
                }
            }
            catch (Exception e) { error = error ?? e; }
            finally
            {
                encoder?.Dispose();
                encoder = null;
                ShaderUtil.allowAsyncCompilation = priorAsync;
                if (stage && stage.camera) stage.camera.targetTexture = null;
                if (pixels) DestroyImmediate(pixels);
                if (target) { target.Release(); DestroyImmediate(target); }
            }
            try
            {
                telemetry?.Dispose();
                if (error == null)
                {
                    var receipt = new Receipt {
                        status = render ? "render-complete" : "pilot-complete",
                        scene = scenePath, unity = Application.unityVersion, completed = cursor,
                        assets = stage.usedAssetPaths.ToArray()
                    };
                    File.WriteAllText(Path.Combine(folder, "success.json"), JsonUtility.ToJson(receipt, true));
                }
            }
            catch (Exception e) { error = error ?? e; }
            if (error != null) Debug.LogException(error);
            EditorApplication.Exit(error == null ? 0 : 2);
        }
    }
}
#endif
