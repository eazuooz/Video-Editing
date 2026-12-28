// 1920x1080/60 capture stage for the long video "ai-era-otaku". Reuses the helpers of Stage (materials, primitives, pixel kit)
// but keeps its own size, marks and run loop, so the 984x908 Shorts stage stays untouched.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Debug = UnityEngine.Debug;

namespace ClaudeShorts {
  public static class WideStage {
    public const int W = 1920, H = 1080, FPS = 60; public static StringBuilder marks = new StringBuilder(); static readonly CultureInfo inv = CultureInfo.InvariantCulture;
    static Shader unlit; public static Font font;
    public static void Snd(string name) { marks.Append(",\"snd\":\"").Append(name).Append('"'); }
    public static void Val(string id, float v) { marks.Append(",\"").Append(id).Append("\":").Append(v.ToString("G6", inv)); }
    // ---------- 2D helpers: sprites are quads in the XY plane, the camera looks along +Z ----------
    public static Material Sprite(Texture2D t, bool blend = false) {
      if (unlit == null) unlit = Shader.Find("Universal Render Pipeline/Unlit"); var m = new Material(unlit); m.SetTexture("_BaseMap", t); m.SetFloat("_Cull", 0); m.SetFloat("_AlphaClip", 1); m.SetFloat("_Cutoff", 0.5f); m.EnableKeyword("_ALPHATEST_ON"); m.renderQueue = 2450; return m;
    }
    public static Material Flat(int c, float al = 1) { var m = Stage.Flat(Stage.Hex(c, al)); m.renderQueue = 3000; return m; }   // always after the textured sprites: it writes no depth
    public static GameObject Quad(string name, float w, float h, Material m, Transform p) { var g = GameObject.CreatePrimitive(PrimitiveType.Quad); UnityEngine.Object.DestroyImmediate(g.GetComponent<Collider>()); g.name = name; g.transform.SetParent(p, false); g.transform.localScale = new Vector3(w, h, 1); var r = g.GetComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; return g; }
    public static TextMesh Label(string text, float size, Color c, Transform p, TextAnchor a = TextAnchor.MiddleCenter) {
      if (font == null) { font = Font.CreateDynamicFontFromOSFont(new[] { "Malgun Gothic Bold", "Malgun Gothic" }, 96); }
      font.RequestCharactersInTexture("0123456789%SCORE x+WASD벽돌깨기점프게임탄막피하기", 96, FontStyle.Bold);
      var g = new GameObject("label"); g.transform.SetParent(p, false); var t = g.AddComponent<TextMesh>(); t.font = font; t.fontSize = 96; t.fontStyle = FontStyle.Bold; t.characterSize = size * 0.1f; t.anchor = a; t.color = c; t.text = text; g.GetComponent<MeshRenderer>().sharedMaterial = font.material; return t;
    }
    public static void Run() { int code = 1; try { Execute(); code = 0; } catch (Exception e) { Debug.LogError("CLAUDE-STAGE-FAILED " + e); } EditorApplication.Exit(code); }
    static void Execute() {
      var cl = Environment.GetEnvironmentVariable("CLAUDE_CLASS").Split(','); var jobs = Environment.GetEnvironmentVariable("CLAUDE_JOB").Split(','); for (int i = 0; i < cl.Length; i++) One(cl[i], jobs[i]);
    }
    static void One(string cls, string job) {
      string mode = "pilot", outDir = null, ffmpeg = "ffmpeg", scene = null; int samples = 3; var shots = new List<Shot>();
      foreach (var raw in File.ReadAllLines(job, Encoding.UTF8)) {
        var a = raw.Trim().Split('\t'); if (a[0] == "mode") mode = a[1]; else if (a[0] == "out") outDir = a[1]; else if (a[0] == "ffmpeg") ffmpeg = a[1]; else if (a[0] == "samples") samples = int.Parse(a[1]); else if (a[0] == "scene") scene = a[1];
        else if (a[0] == "shot") { var s = new Shot { name = a[1], frames = int.Parse(a[2]), index = shots.Count }; for (int i = 3; i < a.Length; i++) { var kv = a[i].Split('='); if (kv.Length == 2) s.p[kv[0]] = float.Parse(kv[1], inv); } shots.Add(s); }
      }
      Directory.CreateDirectory(outDir); var type = Type.GetType("ClaudeShorts." + cls); if (type == null) throw new Exception("no class " + cls);
      ShaderUtil.allowAsyncCompilation = false; EditorSettings.asyncShaderCompilation = false; EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); Stage.extra.Clear(); marks.Length = 0;
      RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = Stage.Hex(0xb9c7dd); RenderSettings.ambientEquatorColor = Stage.Hex(0x8b93a6); RenderSettings.ambientGroundColor = Stage.Hex(0x4a4f5e); RenderSettings.fog = false; RenderSettings.skybox = null; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
      var lg = new GameObject("sun"); Stage.sun = lg.AddComponent<Light>(); Stage.sun.type = LightType.Directional; Stage.sun.intensity = 1.2f; Stage.sun.color = Stage.Hex(0xfff2dd); Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.7f; lg.transform.rotation = Quaternion.Euler(50, -35, 0);
      var cg = new GameObject("cam"); var cam = Stage.cam = cg.AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Stage.Hex(0x0b0d13); cam.nearClipPlane = 0.05f; cam.farClipPlane = 500; cam.allowMSAA = true; cam.allowHDR = false; cam.aspect = W / (float)H;
      var cd = cg.AddComponent<UniversalAdditionalCameraData>(); cd.renderPostProcessing = false; cd.antialiasing = AntialiasingMode.None; cd.renderShadows = true;
      var ep = (IEpisode)Activator.CreateInstance(type); ep.Build();
      if (scene != null && mode == "full") { Directory.CreateDirectory(Path.GetDirectoryName(scene)); EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), scene); }
      var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; rt.Create(); var tex = new Texture2D(W, H, TextureFormat.RGBA32, false, false); Process proc = null; Stream pipe = null; var buf = new byte[W * H * 4];
      var trace = new StreamWriter(Path.Combine(outDir, "trace.jsonl"), false, new UTF8Encoding(false)); int global = 0; var sw = Stopwatch.StartNew();
      Action render = () => { RenderTexture.active = rt; GL.Clear(true, true, Stage.Hex(0x0b0d13)); cam.targetTexture = rt; if (cam.enabled) cam.Render(); foreach (var c in Stage.extra) if (c.gameObject.activeInHierarchy && c.enabled) { c.targetTexture = rt; c.Render(); } RenderTexture.active = rt; };
      foreach (var s0 in shots) { marks.Length = 0; ep.Frame(s0, 0, 0, 0); render(); }
      foreach (var s in shots) {
        bool full = mode == "full"; string file = Path.Combine(outDir, s.name + ".mp4"); var list = new List<int>();
        if (full) { for (int f = 0; f < s.frames; f++) list.Add(f); var psi = new ProcessStartInfo(ffmpeg, "-v error -y -f rawvideo -pix_fmt rgba -s " + W + "x" + H + " -r " + FPS + " -i - -vf vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 60000 -movflags +faststart \"" + file + "\"") { UseShellExecute = false, RedirectStandardInput = true, CreateNoWindow = true }; proc = Process.Start(psi); pipe = proc.StandardInput.BaseStream; }
        else for (int k = 0; k < samples; k++) list.Add(samples == 1 ? s.frames / 2 : Mathf.RoundToInt((s.frames - 1) * k / (float)(samples - 1)));
        int kk = 0; foreach (int f in list) {
          marks.Length = 0; ep.Frame(s, f, s.frames > 1 ? f / (float)(s.frames - 1) : 0, f / (float)FPS); render(); tex.ReadPixels(new Rect(0, 0, W, H), 0, 0, false);
          if (full) { tex.GetRawTextureData<byte>().CopyTo(buf); pipe.Write(buf, 0, buf.Length); } else { tex.Apply(false); File.WriteAllBytes(Path.Combine(outDir, s.name + "-" + kk.ToString("00") + ".jpg"), tex.EncodeToJPG(88)); }
          trace.Write("{\"g\":" + global + ",\"shot\":\"" + s.name + "\",\"f\":" + f + marks + "}\n"); global++; kk++;
        }
        if (full) { pipe.Flush(); pipe.Close(); proc.WaitForExit(); if (proc.ExitCode != 0) throw new Exception("ffmpeg exit " + proc.ExitCode); }
        Debug.Log("CLAUDE-STAGE shot " + s.name + " frames " + list.Count + " at " + sw.Elapsed.TotalSeconds.ToString("F1", inv) + "s");
      }
      trace.Close(); RenderTexture.active = null; cam.targetTexture = null; foreach (var c in Stage.extra) c.targetTexture = null; rt.Release(); File.WriteAllText(Path.Combine(outDir, "done.txt"), mode + " " + global + " frames " + sw.Elapsed.TotalSeconds.ToString("F1", inv) + "s\n");
    }
  }
}
