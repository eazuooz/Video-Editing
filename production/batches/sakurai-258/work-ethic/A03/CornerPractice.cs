#if UNITY_EDITOR
using System;
using System.Globalization;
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
    // One orthographic camera, two translated instances of the same course.
    // Both runs use the same accelerator, speed cap and turn. Only the spawn changes.
    public sealed class CornerPractice : DsLessonStage
    {
        const int Fps = 60, Reset = 210, Detail = 360, LeadIn = 420, Entry = 720;
        const int Resume = 810, EndTurn = 990, Total = 1050;
        const float Ppu = 80f, TurnRadius = 230f;
        const string Taxi = "cfda661473b241d42b14bc5acd10edb5";
        const string Barrel = "ba61b4d8b35776e47825cdba6ec8d070";
        readonly GameObject[] cars = new GameObject[2];
        readonly GameObject[] layouts = new GameObject[2];
        readonly Text[] clocks = new Text[2], speeds = new Text[2];
        Text heading, note;
        int currentFrame;
        readonly Sample[] states = new Sample[2];

        [Serializable]
        public struct Sample
        {
            public int elapsedFrames;
            public float startDistanceM, relativeToEntryM, speedMps, headingDegrees;
        }

        // Distances are signed metres along the centreline. Entry is exactly zero.
        public static Sample At(bool practice, int elapsedFrames)
        {
            float t = elapsedFrames / (float)Fps;
            float distance = t <= 5 ? 3 * t * t : 75 + 30 * (t - 5);
            float spawn = practice ? 75 : 825;
            float s = distance - spawn;
            return new Sample {
                elapsedFrames = elapsedFrames, startDistanceM = spawn, relativeToEntryM = s,
                speedMps = Math.Min(30, 6 * t),
                headingDegrees = Math.Max(0, s) / TurnRadius * (180f / (float)Math.PI)
            };
        }

        public static int Elapsed(bool practice, int f)
        {
            int entryFrame = practice ? 300 : 1800;
            if (f < Reset) return entryFrame + Math.Min(f, 180);
            if (f < Detail) return 0;
            if (f < Entry) return entryFrame - 300 + Math.Max(0, f - LeadIn);
            return entryFrame + Math.Max(0, Math.Min(f, EndTurn) - Resume);
        }

        static Vector3 Pixel(float x, float y, float height)
            => new Vector3((x - 960) / Ppu, height, (540 - y) / Ppu);

        // Both rows use this exact projection. The final shot enlarges the last 150 m.
        static Vector3 Road(float metres, int row, bool detail, float lateral = 0)
        {
            float scale = detail ? 6.8f : 1.72f;
            float x = detail ? 1150 : 1560;
            float y = 294 + 324 * row;
            float angle = Mathf.Max(0, metres) / TurnRadius;
            x += scale * (metres < 0 ? metres : TurnRadius * Mathf.Sin(angle));
            y += scale * TurnRadius * (1 - Mathf.Cos(angle));
            return Pixel(x - lateral * Mathf.Sin(angle), y + lateral * Mathf.Cos(angle), 0);
        }

        GameObject Model(string guid, Vector3 pos, float height)
        {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            if (String.IsNullOrEmpty(path)) throw new FileNotFoundException("Missing WE03 prefab " + guid);
            return AssetAt(path, pos, height);
        }

        GameObject TaxiMarker()
        {
            var car = Model(Taxi, Vector3.zero, .84f);
            // Keep the atlas and glazing. Brighten the body in this overhead view only.
            foreach (var mesh in car.GetComponentsInChildren<Renderer>())
            {
                if (mesh.sharedMaterial && mesh.sharedMaterial.name.IndexOf("Window", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                var props = new MaterialPropertyBlock();
                mesh.GetPropertyBlock(props);
                props.SetColor("_BaseColor", new Color(3.65f, 2.45f, .67f, 1f));
                mesh.SetPropertyBlock(props);
            }
            var nose = Line("Heading", new[] {
                new Vector3(-.24f,.11f,1.17f), new Vector3(0,.11f,1.41f),
                new Vector3(.24f,.11f,1.17f)
            }, White, .083f);
            nose.transform.SetParent(car.transform, false);
            return car;
        }

        void Track(Transform group, int row, bool detail)
        {
            void Add(GameObject go) => go.transform.SetParent(group, true);
            void Stripe(string name, float offset, float height, float width, Color color)
            {
                var points = new Vector3[34];
                points[0] = Road(detail ? -190 : -933, row, detail, offset) + Vector3.up * height;
                for (int i = 0; i <= 32; i++)
                    points[i+1] = Road(i * 3.75f, row, detail, offset) + Vector3.up * height;
                Add(Line(name, points, color, width / Ppu));
            }
            Stripe("Course", 0, .01f, 124, Hex("364540"));
            foreach (int sign in new[]{-1,1})
            {
                Stripe("Edge", sign * 60, .02f, 3, Grey);
                Add(Model(Barrel, Road(0, row, detail, sign * 83), .42f));
                Add(Box("Entry band", Road(0, row, detail) + new Vector3(sign * .075f, .045f, 0),
                    new Vector3(.075f, .02f, 1.48f), Yellow));
            }
            float spawn = row == 0 ? -825 : -75;
            if (!detail || row == 1)
            {
                var mark = Road(spawn, row, detail);
                Add(Box("Start", mark + Vector3.up * .045f, new Vector3(.12f, .02f, 1.8f), White));
                // Leave visible tabs beyond the car so the start line survives a stationary shot.
                foreach (int sign in new[]{-1,1})
                    Add(Box("Start tab", mark + new Vector3(0, .05f, sign * .84f),
                        new Vector3(.5f, .02f, .095f), White));
            }
        }

        public override void Build()
        {
            camera.transform.SetPositionAndRotation(new Vector3(0, 18, 0), Quaternion.Euler(90, 0, 0));
            camera.orthographicSize = 540 / Ppu;
            camera.aspect = 16f / 9;
            camera.backgroundColor = Hex("151A1D");
            transform.Find("Dark stage").gameObject.SetActive(false);

            for (int i = 0; i < 2; i++)
            {
                layouts[i] = new GameObject(i == 0 ? "Entire straight" : "Entry comparison");
                layouts[i].transform.SetParent(transform, false);
                Track(layouts[i].transform, 0, i == 1);
                Track(layouts[i].transform, 1, i == 1);
            }
            heading = Label("", 820, 75, 54, Yellow, 1500, 88);
            heading.alignment = TextAnchor.MiddleLeft;
            for (int i = 0; i < 2; i++)
            {
                cars[i] = TaxiMarker();
                float y = 166 + i * 324;
                Label(i == 0 ? "전체 주행" : "구간 연습", 210, y, 46, i == 0 ? White : Teal, 320, 74);
                clocks[i] = Label("", 680, y, 48, White, 595, 74);
                speeds[i] = Label("", 1480, y, 48, White, 700, 74);
            }
            note = Label("", 960, 836, 41, White, 1790, 72);
        }

        public override void Apply(float t)
        {
            int f = currentFrame = Mathf.Clamp(Mathf.RoundToInt(t * Fps), 0, Total - 1);
            bool detail = f >= Detail;
            layouts[0].SetActive(!detail);
            layouts[1].SetActive(detail);
            heading.text = f < Reset ? "마지막 코너에서 다시 도전하면?" :
                f < Detail ? "연습할 때만 출발선을 옮겼습니다" :
                f < Entry ? "코너에 들어가기 직전 5초" :
                f < Resume ? "진입 속력은 같고, 걸린 시간은 25초 짧아요" : "똑같은 코너를 3초 동안 돌아봅니다";
            note.text = f >= 180 && f < Reset ? "다시 도전" :
                !detail ? "가상 코스   ·   흰색은 출발선, 노란색은 코너 진입선입니다" :
                f < Entry ? "가상 코스   ·   위쪽 차는 이미 25초를 달린 상태입니다" :
                f < Resume ? "진입 순간 정지 화면   ·   두 차 모두 시속 108km" :
                f < EndTurn ? "가상 코스   ·   두 차의 진입 순간을 맞춰 함께 재생합니다" :
                "코너 통과 후 정지 화면   ·   전체 주행 33초, 구간 연습 8초";

            for (int i = 0; i < 2; i++)
            {
                Sample s = states[i] = At(i == 1, Elapsed(i == 1, f));
                cars[i].transform.SetPositionAndRotation(
                    Road(s.relativeToEntryM, i, detail) + Vector3.up * .07f,
                    Quaternion.Euler(0, 90 + s.headingDegrees, 0));
                bool reset = f >= Reset && !detail;
                clocks[i].text = reset ? $"진입선까지 {s.startDistanceM:0}m" :
                    String.Format(CultureInfo.InvariantCulture, "출발 후 {0:0.0}초", s.elapsedFrames / 60f);
                speeds[i].text = $"시속 {Mathf.RoundToInt(s.speedMps * 3.6f)}km";
                speeds[i].color = f >= Entry && f < Resume ? Yellow : White;
            }
        }

        public override string TelemetryJson() => "{\"frame\":" + currentFrame +
            ",\"full\":" + JsonUtility.ToJson(states[0]) + ",\"practice\":" + JsonUtility.ToJson(states[1]) + "}";

        // The shared DsCapture entry point only accepts DS01–18. Keep its URP render
        // request and RGBA pipe, but scope this finite job to WE03's own scene/output.
        const string SceneRoot = "Assets/VideoScenes/work-ethic/WE03";
        static readonly int[] Pilot = { 0, 135, 205, 210, 355, 360, 420, 570, 719, 720, 809, 888, 990, 1049 };
        static CornerPractice stage;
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
            if (!Application.isBatchMode) throw new InvalidOperationException("Run WE03 in a dedicated batch Editor.");
            priorAsync = ShaderUtil.allowAsyncCompilation;
            try
            {
                string mode = Arg("-we03Mode"), version = Arg("-we03Version");
                if (mode != "pilot" && mode != "render") throw new ArgumentException("Choose pilot or render.");
                if (!System.Text.RegularExpressions.Regex.IsMatch(version, @"\Awe03-[a-z0-9]+(-[a-z0-9]+)*\z"))
                    throw new ArgumentException("Expected a we03- version.");
                render = mode == "render";
                string output = $"D:/YamyamProduction/sakurai-258/{version}/captures/WE03/{mode}";
                if (Directory.Exists(output)) throw new IOException("Existing WE03 output preserved. Choose a new version.");
                if (!AssetDatabase.IsValidFolder(SceneRoot)) throw new DirectoryNotFoundException(SceneRoot);
                Directory.CreateDirectory(output);
                folder = output;
                ShaderUtil.allowAsyncCompilation = false;
                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                stage = new GameObject("WE03 Corner Practice").AddComponent<CornerPractice>();
                stage.slug = "WE03";
                stage.cutId = "CornerPractice";
                stage.frames = Total;
                stage.Initialize();
                stage.Build();
                stage.Apply(0);
                Canvas.ForceUpdateCanvases();
                scenePath = AssetDatabase.GenerateUniqueAssetPath(SceneRoot + "/CornerPractice.unity");
                if (String.IsNullOrEmpty(scenePath) || !EditorSceneManager.SaveScene(scene, scenePath))
                    throw new IOException("Could not save the generated WE03 scene.");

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
