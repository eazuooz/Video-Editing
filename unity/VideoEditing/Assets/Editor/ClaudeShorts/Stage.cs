// Shared capture stage for the Claude-produced game-dev Shorts (101-110).
// A job file lists the shots; each episode builds one editable scene and updates it per frame.
// Frames go straight to ffmpeg (no PNG pile); screen anchors and values go to trace.jsonl for the Python overlay.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Debug = UnityEngine.Debug;

namespace ClaudeShorts {
  public class Shot {
    public string name; public int frames; public int index;
    public Dictionary<string, float> p = new Dictionary<string, float>();
    public float P(string k, float d = 0) { float v; return p.TryGetValue(k, out v) ? v : d; }
  }
  public interface IEpisode {
    void Build();
    void Frame(Shot s, int f, float u, float t);
  }
  public static class Stage {
    public const int W = 984, H = 908, FPS = 60;
    public static Camera cam;
    public static Light sun;
    public static List<Camera> extra = new List<Camera>();
    static StringBuilder marks = new StringBuilder();
    static readonly CultureInfo inv = CultureInfo.InvariantCulture;
    static Shader flat;

    // ---------- materials ----------
    public static Color Hex(int rgb, float a = 1) { return new Color(((rgb >> 16) & 255) / 255f, ((rgb >> 8) & 255) / 255f, (rgb & 255) / 255f, a); }
    public static Material Lit(Color c, float smooth = 0.25f, float metal = 0f) {
      var m = new Material(Shader.Find("Universal Render Pipeline/Lit"));
      m.SetColor("_BaseColor", c); m.SetFloat("_Smoothness", smooth); m.SetFloat("_Metallic", metal); return m;
    }
    public static Material Glow(Color c, float power = 1.5f) {
      var m = Lit(c, 0.1f); m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", c * power);
      m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive; return m;
    }
    public static Material Flat(Color c, bool onTop = false) {
      if (flat == null) flat = Shader.Find("ClaudeShorts/Flat");
      var m = new Material(flat); m.SetColor("_Color", c); m.SetFloat("_ZTest", onTop ? 8 : 4);
      m.renderQueue = c.a < 0.999f || onTop ? 3000 + (onTop ? 100 : 0) : 2000; return m;
    }
    public static Material Shaded(string shader) { var s = Shader.Find(shader); if (s == null) throw new Exception("missing shader " + shader); return new Material(s); }

    // ---------- objects ----------
    public static GameObject Prim(PrimitiveType t, Vector3 pos, Vector3 scale, Material m, Transform parent = null, string name = null) {
      var g = GameObject.CreatePrimitive(t); var col = g.GetComponent<Collider>(); if (col) UnityEngine.Object.DestroyImmediate(col);
      if (name != null) g.name = name; if (parent) g.transform.SetParent(parent, false);
      g.transform.localPosition = pos; g.transform.localScale = scale; g.GetComponent<MeshRenderer>().sharedMaterial = m; return g;
    }
    public static GameObject Box(Vector3 pos, Vector3 size, Material m, Transform parent = null) { return Prim(PrimitiveType.Cube, pos, size, m, parent); }
    public static GameObject Ball(Vector3 pos, float r, Material m, Transform parent = null) { return Prim(PrimitiveType.Sphere, pos, Vector3.one * 2 * r, m, parent); }
    public static GameObject Rod(Vector3 a, Vector3 b, float r, Material m, Transform parent = null) {
      var g = Prim(PrimitiveType.Cylinder, Vector3.zero, Vector3.one, m, parent); SetRod(g, a, b, r); return g;
    }
    public static void SetRod(GameObject g, Vector3 a, Vector3 b, float r) {
      var d = b - a; float len = d.magnitude; g.SetActive(len > 1e-5f); if (len <= 1e-5f) return;
      g.transform.position = (a + b) / 2; g.transform.rotation = Quaternion.FromToRotation(Vector3.up, d / len); g.transform.localScale = new Vector3(2 * r, len / 2, 2 * r);
    }
    public static GameObject Group(string name, Transform parent = null) { var g = new GameObject(name); if (parent) g.transform.SetParent(parent, false); return g; }
    public static LineRenderer Line(Material m, float width, Transform parent = null) {
      var g = new GameObject("line"); if (parent) g.transform.SetParent(parent, false);
      var l = g.AddComponent<LineRenderer>(); l.sharedMaterial = m; l.widthMultiplier = width; l.useWorldSpace = true; l.numCapVertices = 4; l.numCornerVertices = 3;
      l.shadowCastingMode = ShadowCastingMode.Off; l.receiveShadows = false; l.alignment = LineAlignment.View; l.positionCount = 0; return l;
    }
    public static void SetLine(LineRenderer l, IList<Vector3> pts, int count = -1) {
      int n = count < 0 ? pts.Count : Mathf.Min(count, pts.Count); l.positionCount = n; for (int i = 0; i < n; i++) l.SetPosition(i, pts[i]);
    }
    public static Mesh Disc(int seg = 48) {
      var m = new Mesh(); var v = new Vector3[seg + 1]; var t = new int[seg * 3]; v[0] = Vector3.zero;
      for (int i = 0; i < seg; i++) { float a = Mathf.PI * 2 * i / seg; v[i + 1] = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); t[i * 3] = 0; t[i * 3 + 1] = (i + 1) % seg + 1; t[i * 3 + 2] = i + 1; }
      m.vertices = v; m.triangles = t; m.RecalculateNormals(); m.RecalculateBounds(); return m;
    }
    static Mesh cone;
    public static Mesh Cone(int seg = 20) {
      if (cone != null) return cone; var m = new Mesh(); var v = new List<Vector3>(); var t = new List<int>();
      v.Add(new Vector3(0, 1, 0)); v.Add(Vector3.zero);
      for (int i = 0; i < seg; i++) { float a = Mathf.PI * 2 * i / seg; v.Add(new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a))); }
      for (int i = 0; i < seg; i++) { int a = 2 + i, b = 2 + (i + 1) % seg; t.Add(0); t.Add(b); t.Add(a); t.Add(1); t.Add(a); t.Add(b); }
      m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); cone = m; return m;
    }
    public class ArrowObj { public GameObject root, shaft, head; }
    public static ArrowObj Arrow(Material m, Transform parent = null) {
      var a = new ArrowObj(); a.root = Group("arrow", parent); a.shaft = Prim(PrimitiveType.Cylinder, Vector3.zero, Vector3.one, m, a.root.transform);
      a.head = MeshObj(Cone(), m, a.root.transform, "head"); return a;
    }
    public static void SetArrow(ArrowObj a, Vector3 from, Vector3 to, float r = 0.04f) {
      var d = to - from; float len = d.magnitude; a.root.SetActive(len > 1e-4f); if (len <= 1e-4f) return; var n = d / len; float hl = Mathf.Min(len * 0.45f, r * 5.5f);
      SetRod(a.shaft, from, to - n * hl, r); a.head.transform.position = to - n * hl; a.head.transform.rotation = Quaternion.FromToRotation(Vector3.up, n); a.head.transform.localScale = new Vector3(r * 2.6f, hl, r * 2.6f);
    }
    public static GameObject MeshObj(Mesh mesh, Material m, Transform parent = null, string name = "mesh") {
      var g = new GameObject(name); if (parent) g.transform.SetParent(parent, false);
      g.AddComponent<MeshFilter>().sharedMesh = mesh; g.AddComponent<MeshRenderer>().sharedMaterial = m; return g;
    }
    public static string Find(string fileName) {
      string stem = Path.GetFileNameWithoutExtension(fileName);
      foreach (var guid in AssetDatabase.FindAssets(stem)) { var p = AssetDatabase.GUIDToAssetPath(guid); if (Path.GetFileName(p) == fileName) return p; }
      throw new Exception("asset not found: " + fileName);
    }
    public static GameObject Spawn(string assetPath, Vector3 pos, float yaw = 0, float scale = 1, Transform parent = null) {
      var src = AssetDatabase.LoadAssetAtPath<GameObject>(assetPath); if (src == null) throw new Exception("cannot load " + assetPath);
      var g = (GameObject)UnityEngine.Object.Instantiate(src); if (parent) g.transform.SetParent(parent, false);
      g.transform.position = pos; g.transform.rotation = Quaternion.Euler(0, yaw, 0); g.transform.localScale = Vector3.one * scale; return g;
    }
    public static Bounds BoundsOf(GameObject g) {
      var rs = g.GetComponentsInChildren<Renderer>(); if (rs.Length == 0) return new Bounds(g.transform.position, Vector3.zero);
      var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds); return b;
    }
    // Spawn by file name, scale so the model is `height` tall and rest it on the ground at `pos`.
    public static GameObject Place(string fileName, Vector3 pos, float height, float yaw = 0, Transform parent = null) {
      var g = Spawn(Find(fileName), Vector3.zero, yaw, 1, parent); var b = BoundsOf(g); float k = b.size.y > 1e-4f ? height / b.size.y : 1;
      g.transform.localScale = Vector3.one * k; b = BoundsOf(g); g.transform.position += pos - new Vector3(b.center.x, b.min.y, b.center.z); return g;
    }
    public static AnimationClip Clip(string assetPath) {
      foreach (var o in AssetDatabase.LoadAllAssetsAtPath(assetPath)) { var c = o as AnimationClip; if (c != null && !c.name.StartsWith("__preview")) return c; }
      throw new Exception("no clip in " + assetPath);
    }
    public static void Tint(GameObject g, Material m) { foreach (var r in g.GetComponentsInChildren<Renderer>()) { var a = new Material[r.sharedMaterials.Length]; for (int i = 0; i < a.Length; i++) a[i] = m; r.sharedMaterials = a; } }

    // ---------- camera ----------
    public static void Look(Vector3 from, Vector3 at, float fov = 35) { cam.orthographic = false; cam.fieldOfView = fov; cam.transform.position = from; cam.transform.LookAt(at); }
    public static void Ortho(Vector3 from, Vector3 at, float halfHeight, Vector3? up = null) { cam.orthographic = true; cam.orthographicSize = halfHeight; cam.transform.position = from; cam.transform.LookAt(at, up ?? Vector3.up); }
    public static Camera AddCamera(Rect viewport, Color bg) {
      var g = new GameObject("cam" + (extra.Count + 2)); var c = g.AddComponent<Camera>(); c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = bg; c.rect = viewport;
      c.nearClipPlane = 0.05f; c.farClipPlane = 500; c.allowMSAA = true; var d = g.AddComponent<UniversalAdditionalCameraData>(); d.renderPostProcessing = false; d.antialiasing = AntialiasingMode.None; extra.Add(c); return c;
    }
    public static float Ease(float u) { u = Mathf.Clamp01(u); return u * u * (3 - 2 * u); }
    public static float Seg(float u, float a, float b) { return Mathf.Clamp01((u - a) / Mathf.Max(1e-5f, b - a)); }

    // ---------- trace ----------
    public static void Mark(string id, Vector3 world, Camera c = null) {
      c = c ?? cam; var v = c.WorldToViewportPoint(world); var r = c.rect;
      float x = (r.x + v.x * r.width) * W, y = (1 - (r.y + v.y * r.height)) * H;
      marks.Append(",\"").Append(id).Append("\":[").Append(x.ToString("F1", inv)).Append(',').Append(y.ToString("F1", inv)).Append(',').Append(v.z > 0 ? 1 : 0).Append(']');
    }
    public static void Val(string id, float v) { marks.Append(",\"").Append(id).Append("\":").Append(v.ToString("G6", inv)); }
    public static void Txt(string id, string v) { marks.Append(",\"").Append(id).Append("\":\"").Append(v.Replace("\\", "/").Replace("\"", "'")).Append('"'); }

    // ---------- run ----------
    static List<Shot> ReadJob(string path, out string mode, out string outDir, out string ffmpeg, out int samples) {
      mode = "pilot"; outDir = null; ffmpeg = "ffmpeg"; samples = 3; var shots = new List<Shot>();
      foreach (var raw in File.ReadAllLines(path, Encoding.UTF8)) {
        var line = raw.Trim(); if (line.Length == 0 || line[0] == '#') continue; var a = line.Split('\t');
        if (a[0] == "mode") mode = a[1]; else if (a[0] == "out") outDir = a[1]; else if (a[0] == "ffmpeg") ffmpeg = a[1]; else if (a[0] == "samples") samples = int.Parse(a[1]);
        else if (a[0] == "shot") {
          var s = new Shot { name = a[1], frames = int.Parse(a[2]), index = shots.Count };
          for (int i = 3; i < a.Length; i++) { var kv = a[i].Split('='); if (kv.Length == 2) s.p[kv[0]] = float.Parse(kv[1], inv); }
          shots.Add(s);
        }
      }
      return shots;
    }
    public static void Run() {
      int code = 1;
      try { Execute(); code = 0; }
      catch (Exception e) { Debug.LogError("CLAUDE-STAGE-FAILED " + e); }
      EditorApplication.Exit(code);
    }
    static void Execute() {
      string ep = Environment.GetEnvironmentVariable("CLAUDE_EP"), job = Environment.GetEnvironmentVariable("CLAUDE_JOB");
      string mode, outDir, ffmpeg; int samples; var shots = ReadJob(job, out mode, out outDir, out ffmpeg, out samples);
      Directory.CreateDirectory(outDir);
      var type = Type.GetType("ClaudeShorts.Ep" + ep); if (type == null) throw new Exception("no episode class Ep" + ep);
      ShaderUtil.allowAsyncCompilation = false; EditorSettings.asyncShaderCompilation = false;
      EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
      extra.Clear(); marks.Length = 0;
      RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = Hex(0xb9c7dd); RenderSettings.ambientEquatorColor = Hex(0x8b93a6); RenderSettings.ambientGroundColor = Hex(0x4a4f5e);
      RenderSettings.fog = false; RenderSettings.skybox = null; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
      var lg = new GameObject("sun"); sun = lg.AddComponent<Light>(); sun.type = LightType.Directional; sun.intensity = 1.25f; sun.color = Hex(0xfff2dd); sun.shadows = LightShadows.Soft; sun.shadowStrength = 0.75f;
      lg.transform.rotation = Quaternion.Euler(48, -35, 0);
      var cg = new GameObject("cam"); cam = cg.AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Hex(0x14233c); cam.nearClipPlane = 0.05f; cam.farClipPlane = 500; cam.allowMSAA = true; cam.allowHDR = false;
      var cd = cg.AddComponent<UniversalAdditionalCameraData>(); cd.renderPostProcessing = false; cd.antialiasing = AntialiasingMode.None; cd.renderShadows = true;
      var episode = (IEpisode)Activator.CreateInstance(type);
      episode.Build();
      var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); rt.antiAliasing = 4; rt.Create();
      var tex = new Texture2D(W, H, TextureFormat.RGBA32, false, false);
      Process proc = null; Stream pipe = null; byte[] buf = new byte[W * H * 4];
      var trace = new StreamWriter(Path.Combine(outDir, "trace.jsonl"), false, new UTF8Encoding(false));
      bool full = mode == "full";
      if (full) {
        var psi = new ProcessStartInfo(ffmpeg, "-v error -y -f rawvideo -pix_fmt rgba -s " + W + "x" + H + " -r " + FPS + " -i - -vf vflip -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p -movflags +faststart \"" + Path.Combine(outDir, "demo.mp4") + "\"");
        psi.UseShellExecute = false; psi.RedirectStandardInput = true; psi.CreateNoWindow = true; proc = Process.Start(psi); pipe = proc.StandardInput.BaseStream;
      }
      // warm-up: compile every variant the scene needs before the first captured frame
      if (shots.Count > 0) { foreach (var s0 in shots) { marks.Length = 0; episode.Frame(s0, s0.frames / 2, 0.5f, s0.frames / 2f / FPS); cam.targetTexture = rt; cam.Render(); foreach (var c in extra) { if (c.gameObject.activeInHierarchy && c.enabled) { c.targetTexture = rt; c.Render(); } } } }
      int global = 0; var sw = Stopwatch.StartNew();
      foreach (var s in shots) {
        var list = new List<int>();
        if (full) for (int f = 0; f < s.frames; f++) list.Add(f);
        else for (int k = 0; k < samples; k++) list.Add(samples == 1 ? s.frames / 2 : Mathf.RoundToInt((s.frames - 1) * k / (float)(samples - 1)));
        int kk = 0;
        foreach (int f in list) {
          float u = s.frames > 1 ? f / (float)(s.frames - 1) : 0; marks.Length = 0;
          episode.Frame(s, f, u, f / (float)FPS);
          RenderTexture.active = rt; GL.Clear(true, true, Hex(0x101d32));
          cam.targetTexture = rt; if (cam.enabled) cam.Render();
          foreach (var c in extra) { if (c.gameObject.activeInHierarchy && c.enabled) { c.targetTexture = rt; c.Render(); } }
          RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, W, H), 0, 0, false);
          if (full) { var data = tex.GetRawTextureData<byte>(); data.CopyTo(buf); pipe.Write(buf, 0, buf.Length); }
          else { tex.Apply(false); File.WriteAllBytes(Path.Combine(outDir, s.name + "-" + kk + ".png"), tex.EncodeToPNG()); }
          trace.Write("{\"g\":" + global + ",\"shot\":\"" + s.name + "\",\"f\":" + f + marks + "}\n");
          global++; kk++;
        }
        Debug.Log("CLAUDE-STAGE shot " + s.name + " frames " + list.Count + " at " + sw.Elapsed.TotalSeconds.ToString("F1", inv) + "s");
      }
      trace.Close(); RenderTexture.active = null;
      if (full) { pipe.Flush(); pipe.Close(); proc.WaitForExit(); if (proc.ExitCode != 0) throw new Exception("ffmpeg exit " + proc.ExitCode); }
      File.WriteAllText(Path.Combine(outDir, "done.txt"), mode + " " + global + " frames " + sw.Elapsed.TotalSeconds.ToString("F1", inv) + "s\n");
      cam.targetTexture = null; foreach (var c in extra) c.targetTexture = null; rt.Release();
    }
  }
}
