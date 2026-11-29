using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Yamyam.EldenRingLibraryLessons
{
    public static class CausalCaptureV11
    {
        const int Width = 950;
        const int Height = 650;
        const int Fps = 60;
        const string SceneFolder = "Assets/VideoScenes/EldenRingDevelopment36/AssetLibraryV4/ScenesCausalV11";

        [Serializable] sealed class Cut
        {
            public string id;
            public int episode, shot, frames, speechStartFrame, speechEndFrame;
            public int[] pilotFrames;
            public float[] cueSeconds, cueProgress;
        }

        [Serializable] sealed class Job
        {
            public string output, ffmpeg, fingerprint, project, sceneRevision;
            public PrincipleDemo.LibraryBinding[] assets;
            public bool pilot, walkthroughV8, requireSoftwareAdapter, verifiedRig, observedV10, observedPickup;
            public Cut[] cuts;
        }

        [Serializable] sealed class Receipt
        {
            public string id, scene, unity, renderPipeline, backend, fingerprint, adapter;
            public int frames, width, height, fps;
            public bool pilot, softwareAdapter;
            public string[] libraryRoles;
        }

        public static void Run()
        {
            bool asyncShaders = ShaderUtil.allowAsyncCompilation;
            try
            {
                ShaderUtil.allowAsyncCompilation = false;
                var project = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
                var path = Environment.GetEnvironmentVariable("YAMYAM_ELDEN_CAUSAL_V11_JOB");
                if (string.IsNullOrEmpty(path)) throw new InvalidOperationException("An explicit capture job is required.");
                var job = JsonUtility.FromJson<Job>(File.ReadAllText(path));
                if (!string.Equals(project, Path.GetFullPath(job.project), StringComparison.OrdinalIgnoreCase) ||
                    !Directory.Exists("Assets/ThirdParty/YamyamAssetLibrary") ||
                    SystemInfo.graphicsDeviceType == UnityEngine.Rendering.GraphicsDeviceType.Null)
                    throw new InvalidOperationException("Use the configured VideoEditing project, shared library, and a graphics device.");
                if (job.requireSoftwareAdapter && !SoftwareAdapter())
                    throw new InvalidOperationException("CPU capture did not select the Microsoft software adapter.");
                foreach (var source in job.assets)
                {
                    if (!source.assetPath.StartsWith("Assets/ThirdParty/YamyamAssetLibrary/", StringComparison.Ordinal) ||
                        AssetDatabase.AssetPathToGUID(source.assetPath) != source.guid)
                        throw new InvalidDataException($"Shared asset identity changed: {source.role}");
                    source.prefab = AssetDatabase.LoadAssetAtPath<GameObject>(source.assetPath);
                    if (!source.prefab)
                        throw new InvalidDataException($"Unable to import pinned shared asset: {source.assetPath}");
                }
                Directory.CreateDirectory(Scenes(job));
                Directory.CreateDirectory(job.output);
                AssetDatabase.Refresh();
                foreach (var cut in job.cuts)
                    Capture(job, cut);
                EditorApplication.Exit(0);
            }
            catch (Exception error)
            {
                UnityEngine.Debug.LogException(error);
                EditorApplication.Exit(1);
            }
            finally { ShaderUtil.allowAsyncCompilation = asyncShaders; }
        }

        static string Scenes(Job job)
        {
            if (!string.IsNullOrEmpty(job.sceneRevision))
            {
                if (job.sceneRevision != "saved-review-20261129")
                    throw new InvalidDataException("Unexpected scene revision.");
                return SceneFolder + "/" + job.sceneRevision + "/" + job.fingerprint.Substring(0,12);
            }
            if (job.observedV10 && job.observedPickup) return SceneFolder + "V10Pickups";
            if (job.observedV10) return SceneFolder + "V10";
            if (job.verifiedRig) return SceneFolder + "V8Rig";
            return job.walkthroughV8 ? SceneFolder + "V8" : SceneFolder;
        }

        static bool SoftwareAdapter() =>
            SystemInfo.graphicsDeviceVendorID == 0x1414 &&
            SystemInfo.graphicsDeviceName.IndexOf("Basic Render Driver", StringComparison.OrdinalIgnoreCase) >= 0;

        static void Capture(Job job, Cut cut)
        {
            if (cut.episode < 1 || cut.episode > 36 || (cut.shot != 1 && cut.shot != 3) ||
                cut.id != $"{cut.episode:00}-{cut.shot}" || cut.frames < 150 || cut.frames > 3600 ||
                cut.speechStartFrame < 0 || cut.speechStartFrame >= cut.speechEndFrame || cut.speechEndFrame >= cut.frames)
                throw new InvalidDataException("Unexpected cut identity or approved cue window.");
            var folder = Path.Combine(job.output, cut.id);
            if (job.walkthroughV8 && cut.episode > 10)
                throw new InvalidDataException("The walkthrough revision covers episodes 01 through 10.");
            if (job.observedV10 && cut.episode < 11)
                throw new InvalidDataException("The observed revision covers episodes 11 through 36.");
            var scenePath = $"{Scenes(job)}/{cut.id}.unity";
            var receiptPath = Path.Combine(folder, "capture.json");
            if (File.Exists(receiptPath))
            {
                var existing = JsonUtility.FromJson<Receipt>(File.ReadAllText(receiptPath));
                if (existing.fingerprint != job.fingerprint || existing.frames != cut.frames ||
                    existing.id != cut.id || existing.scene != scenePath || existing.pilot != job.pilot ||
                    (job.requireSoftwareAdapter && !existing.softwareAdapter) ||
                    !File.Exists(scenePath) || (job.pilot ? Directory.GetFiles(folder, "*.png").Length != 3 :
                    !File.Exists(Path.Combine(folder, "unity.mp4"))))
                    throw new InvalidDataException("Existing scope changed. Its capture has been preserved.");
                return;
            }
            Directory.CreateDirectory(folder);
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var demo = new GameObject($"Elden Ring principle {cut.id}").AddComponent<PrincipleDemo>();
            var camera = new GameObject("Principle camera").AddComponent<Camera>();
            camera.transform.SetParent(demo.transform, false);
            demo.episode = cut.episode;
            demo.shot = cut.shot;
            demo.walkthroughV8 = job.walkthroughV8;
            demo.observedV10 = job.observedV10;
            demo.causalV11 = true;
            demo.seconds = cut.frames / (float)Fps;
            demo.speechStart = cut.speechStartFrame / (float)Fps;
            demo.speechEnd = cut.speechEndFrame / (float)Fps;
            if (cut.cueSeconds != null && cut.cueSeconds.Length > 0)
            {
                if (cut.cueProgress == null || cut.cueSeconds.Length != cut.cueProgress.Length || cut.cueSeconds.Length < 2)
                    throw new InvalidDataException("Causal cue arrays differ.");
                for (int i=0;i<cut.cueSeconds.Length;i++)
                    if (cut.cueSeconds[i]<0 || cut.cueSeconds[i]>=demo.seconds || cut.cueProgress[i]<0 || cut.cueProgress[i]>1 ||
                        (i>0 && (cut.cueSeconds[i]<=cut.cueSeconds[i-1] || cut.cueProgress[i]<cut.cueProgress[i-1])))
                        throw new InvalidDataException("Causal cues must preserve chronological speech order.");
                demo.causalCueSeconds=cut.cueSeconds;demo.causalCueProgress=cut.cueProgress;
            }
            demo.view = camera;
            demo.library = job.assets;
            if (!EditorSceneManager.SaveScene(scene, scenePath)) throw new IOException($"Failed to save {scenePath}");
            demo.Build();
            foreach (var shader in demo.GetComponentsInChildren<Renderer>(true)
                         .Select(r => r.sharedMaterial).Where(m => m).Select(m => m.shader).Distinct())
                if (ShaderUtil.GetShaderMessages(shader).Any(message => message.severity.ToString() == "Error"))
                    throw new InvalidDataException($"Shader compilation failed for {shader.name}");

            var target = new RenderTexture(Width, Height, 24, RenderTextureFormat.ARGB32);
            var pixels = new Texture2D(Width, Height, TextureFormat.RGB24, false);
            target.Create();
            camera.targetTexture = target;
            try
            {
                // Warm the scene and compile material variants before the first recorded frame.
                for (int warmup = 0; warmup < 8; warmup++)
                    Read(demo, target, pixels, 0);
                if (job.pilot)
                {
                    var frames = cut.pilotFrames != null && cut.pilotFrames.Length != 0 ? cut.pilotFrames :
                        new[] {cut.speechStartFrame, (cut.speechStartFrame + cut.speechEndFrame) / 2, cut.speechEndFrame};
                    if (frames.Length != 3 || !(0 <= frames[0] && frames[0] < frames[1] &&
                                                frames[1] < frames[2] && frames[2] < cut.frames))
                        throw new InvalidDataException("Expected three ordered pilot frames inside the shot.");
                    foreach (var frame in frames)
                    {
                        Read(demo, target, pixels, frame);
                        File.WriteAllBytes(Path.Combine(folder, $"frame-{frame:0000}.png"), pixels.EncodeToPNG());
                    }
                }
                else Encode(job, cut, demo, target, pixels, folder);
            }
            finally
            {
                camera.targetTexture = null;
                RenderTexture.active = null;
                target.Release();
                Object.DestroyImmediate(target);
                Object.DestroyImmediate(pixels);
            }
            var receipt = new Receipt
            {
                id = cut.id, scene = scenePath, unity = Application.unityVersion,
                renderPipeline = UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline ? "URP" : "Built-in",
                libraryRoles = demo.UsedLibraryRoles,
                backend = SystemInfo.graphicsDeviceType.ToString(), fingerprint = job.fingerprint,
                adapter = SystemInfo.graphicsDeviceName, softwareAdapter = SoftwareAdapter(),
                frames = cut.frames, fps = Fps, width = Width, height = Height, pilot = job.pilot
            };
            File.WriteAllText(receiptPath + ".tmp", JsonUtility.ToJson(receipt, true));
            File.Move(receiptPath + ".tmp", receiptPath);
            UnityEngine.Debug.Log($"Captured {cut.id} ({cut.frames} frames) using {receipt.backend}");
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        }

        static void Read(PrincipleDemo demo, RenderTexture target, Texture2D pixels, int frame)
        {
            demo.Evaluate(frame / (float)Fps);
            if (UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline)
            {
                var request = new UnityEngine.Rendering.RenderPipeline.StandardRequest {destination = target};
                if (!UnityEngine.Rendering.RenderPipeline.SupportsRenderRequest(demo.view, request))
                    throw new InvalidOperationException("The active VideoEditing pipeline does not support camera capture.");
                UnityEngine.Rendering.RenderPipeline.SubmitRenderRequest(demo.view, request);
            }
            else demo.view.Render();
            RenderTexture.active = target;
            pixels.ReadPixels(new Rect(0, 0, Width, Height), 0, 0, false);
            RenderTexture.active = null;
        }

        static void Encode(Job job, Cut cut, PrincipleDemo demo, RenderTexture target, Texture2D pixels, string folder)
        {
            var result = Path.Combine(folder, "unity.mp4");
            var stage = Path.Combine(folder, "unity-in-progress.mp4");
            if (File.Exists(stage) || File.Exists(result))
                throw new IOException($"An interrupted cut was preserved at {folder}; use its recovery copy.");
            var args = $"-nostdin -hide_banner -loglevel error -n -f rawvideo -pixel_format rgb24 " +
                $"-video_size {Width}x{Height} -framerate {Fps} -i pipe:0 -vf vflip -an -c:v libx264 " +
                $"-threads 3 -preset ultrafast -crf 18 -pix_fmt yuv420p -movflags +faststart \"{stage}\"";
            using (var encoder = new Process {StartInfo = new ProcessStartInfo(job.ffmpeg, args)
                {UseShellExecute = false, CreateNoWindow = true, RedirectStandardInput = true}})
            {
                if (!encoder.Start()) throw new IOException("Cannot start the Unity capture encoder.");
                var buffer = new byte[Width * Height * 3];
                using (var pipe = encoder.StandardInput.BaseStream)
                    for (int frame = 0; frame < cut.frames; frame++)
                    {
                        Read(demo, target, pixels, frame);
                        pixels.GetRawTextureData<byte>().CopyTo(buffer);
                        pipe.Write(buffer, 0, buffer.Length);
                    }
                encoder.WaitForExit();
                if (encoder.ExitCode != 0) throw new IOException($"Capture encoding failed for {cut.id}");
            }
            File.Move(stage, result);
        }
    }
}
