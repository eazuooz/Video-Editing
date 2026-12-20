// 105 · 3D drawn as pixel art: render the scene tiny, upscale with point filtering, then snap the camera to whole
// texels so edge pixels stop crawling. Outline and colour steps are computed on the tiny image. Self-authored model.
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
namespace ClaudeShorts {
  public class Ep105 : IEpisode {
    const int PX = 8, LW = 123, LH = 114, LAYER = 31; const float UW = 9.84f, UH = 9.08f, ORTHO = 5.2f, TEXEL = 2 * ORTHO / LH;
    Camera sceneCam; RenderTexture full, lowA, lowB, nd; Texture2D texA, texB, texND; Material mFull, mA, mB, mInset, mTiny, ndMat;
    GameObject qFull, qLow, qRight, qInset, qInsetBorder, qTiny, qTinyBorder, divider, hero; AnimationClip walk; Vector3 target = new Vector3(0.4f, 1.2f, 0);
    List<Renderer> sceneRenderers = new List<Renderer>(); List<Material[]> saved = new List<Material[]>();

    GameObject Quad(Material m, float z) { var g = Stage.Prim(PrimitiveType.Quad, new Vector3(0, 0, z), Vector3.one, m); g.layer = LAYER; return g; }
    Material Unlit(Texture t) { var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")); m.SetTexture("_BaseMap", t); return m; }
    Material Solid(int rgb) { var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")); m.SetColor("_BaseColor", Stage.Hex(rgb)); return m; }
    public void Build() {
      Stage.sun.transform.rotation = Quaternion.Euler(46, -28, 0); Stage.sun.intensity = 1.35f;
      // the village (default layer)
      Stage.Box(new Vector3(0, -0.05f, 0), new Vector3(60, 0.1f, 60), Stage.Lit(Stage.Hex(0x7fb069)));
      Stage.Box(new Vector3(0, 0.01f, -2.2f), new Vector3(60, 0.02f, 2.0f), Stage.Lit(Stage.Hex(0xd9b382)));
      Stage.Box(new Vector3(-1.6f, 0.012f, 1.0f), new Vector3(1.6f, 0.02f, 4.6f), Stage.Lit(Stage.Hex(0xd9b382)));
      Stage.Place("Building_2_Wall_On_1 Variant.prefab", new Vector3(-1.2f, 0, 5.2f), 4.6f, 180);
      Stage.Place("Building_5.prefab", new Vector3(5.4f, 0, 2.6f), 3.0f, 200);
      Stage.Place("TreeCube_1_1.fbx", new Vector3(2.6f, 0, 0.8f), 2.7f, 0); Stage.Place("TreeCube_1_1.fbx", new Vector3(-6.2f, 0, 1.4f), 3.2f, 40); Stage.Place("Tree_1_1.fbx", new Vector3(8.2f, 0, -0.2f), 2.9f, 10);
      Stage.Place("EM_Tree1a_PRE.prefab", new Vector3(-4.3f, 0, -4.6f), 2.6f, 0); Stage.Place("Tree_1_1.fbx", new Vector3(4.4f, 0, -5.0f), 3.1f, 80); Stage.Place("TreeCube_1_1.fbx", new Vector3(-9.0f, 0, -3.6f), 2.5f, 15);
      Stage.Place("StreetLamp_1_1.fbx", new Vector3(0.7f, 0, -0.9f), 2.3f, 0);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(-3.3f, 0.9f, -0.9f), new Vector3(0.12f, 0.9f, 0.12f), Stage.Lit(Stage.Hex(0x6b4a34)));
      Stage.Box(new Vector3(-3.3f, 1.95f, -0.9f), new Vector3(1.5f, 0.9f, 0.12f), Stage.Lit(Stage.Hex(0xf3e3c2)));
      var bread = Stage.Place("Bread_1_A.fbx", new Vector3(-3.3f, 1.62f, -1.0f), 0.62f, 90);
      hero = Stage.Spawn(Stage.Find("Character_1_1_1.fbx"), new Vector3(-6, 0.02f, -2.2f), 90, 1.25f); walk = Stage.Clip(Stage.Find("Walk_A.fbx"));
      foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None)) sceneRenderers.Add(r);
      // scene camera
      var cg = new GameObject("sceneCam"); sceneCam = cg.AddComponent<Camera>(); sceneCam.orthographic = true; sceneCam.orthographicSize = ORTHO; sceneCam.clearFlags = CameraClearFlags.SolidColor; sceneCam.backgroundColor = Stage.Hex(0x9fd3e6);
      sceneCam.nearClipPlane = 0.1f; sceneCam.farClipPlane = 120; sceneCam.cullingMask = ~(1 << LAYER); sceneCam.enabled = false; sceneCam.allowHDR = false;
      var cd = cg.AddComponent<UniversalAdditionalCameraData>(); cd.renderPostProcessing = false; cd.antialiasing = AntialiasingMode.None; cd.renderShadows = true;
      full = new RenderTexture(Stage.W, Stage.H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); full.antiAliasing = 4; full.Create();
      lowA = new RenderTexture(LW, LH, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); lowA.antiAliasing = 1; lowA.filterMode = FilterMode.Point; lowA.Create();
      lowB = new RenderTexture(LW, LH, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); lowB.antiAliasing = 1; lowB.filterMode = FilterMode.Point; lowB.Create();
      nd = new RenderTexture(LW, LH, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear); nd.antiAliasing = 1; nd.filterMode = FilterMode.Point; nd.Create();
      texA = new Texture2D(LW, LH, TextureFormat.RGBA32, false, false); texA.filterMode = FilterMode.Point; texA.wrapMode = TextureWrapMode.Clamp;
      texB = new Texture2D(LW, LH, TextureFormat.RGBA32, false, false); texB.filterMode = FilterMode.Point; texB.wrapMode = TextureWrapMode.Clamp;
      texND = new Texture2D(LW, LH, TextureFormat.RGBA32, false, true); ndMat = Stage.Shaded("ClaudeShorts/NormalDepth");
      // display (layer 31, seen only by the stage camera)
      Stage.cam.cullingMask = 1 << LAYER; Stage.Ortho(new Vector3(0, 0, -10), Vector3.zero, UH / 2);
      mFull = Unlit(full); mA = Unlit(texA); mB = Unlit(texB); mInset = Unlit(texA); mTiny = Unlit(texA);
      qFull = Quad(mFull, 0.3f); qLow = Quad(mA, 0.2f); qRight = Quad(mB, 0.1f);
      qInsetBorder = Quad(Solid(0xffffff), -0.1f); qInset = Quad(mInset, -0.2f); qTinyBorder = Quad(Solid(0xffd44e), -0.3f); qTiny = Quad(mTiny, -0.4f); divider = Quad(Solid(0xffffff), -0.5f);
    }
    void Pose(float yaw, float panTexels, bool snap) {
      sceneCam.transform.rotation = Quaternion.Euler(32, yaw, 0); var pos = target - sceneCam.transform.forward * 40 + sceneCam.transform.right * (panTexels * TEXEL);
      if (snap) { var r = sceneCam.transform.right; var up = sceneCam.transform.up; float a = Vector3.Dot(pos, r), b = Vector3.Dot(pos, up); pos += r * (Mathf.Round(a / TEXEL) * TEXEL - a) + up * (Mathf.Round(b / TEXEL) * TEXEL - b); }
      sceneCam.transform.position = pos;
    }
    static float Pan(float t) { return Mathf.PingPong(t * 3.2f, 18f) - 9f; }
    void Shoot(RenderTexture rt, Texture2D into) { sceneCam.targetTexture = rt; sceneCam.Render(); if (into != null) { RenderTexture.active = rt; into.ReadPixels(new Rect(0, 0, LW, LH), 0, 0, false); into.Apply(false); } }
    void Stylize(Texture2D tex, bool outline, bool steps) {
      var c = tex.GetPixels32(); Color32[] n = null;
      if (outline) {
        saved.Clear(); foreach (var r in sceneRenderers) { saved.Add(r.sharedMaterials); var a = new Material[r.sharedMaterials.Length]; for (int i = 0; i < a.Length; i++) a[i] = ndMat; r.sharedMaterials = a; }
        var bg = sceneCam.backgroundColor; sceneCam.backgroundColor = new Color(0.5f, 0.5f, 1f, 1f); sceneCam.targetTexture = nd; sceneCam.Render(); sceneCam.backgroundColor = bg;
        for (int i = 0; i < sceneRenderers.Count; i++) sceneRenderers[i].sharedMaterials = saved[i];
        RenderTexture.active = nd; texND.ReadPixels(new Rect(0, 0, LW, LH), 0, 0, false); texND.Apply(false); n = texND.GetPixels32();
      }
      var o = new Color32[c.Length];
      for (int y = 0; y < LH; y++) for (int x = 0; x < LW; x++) {
        int i = y * LW + x; Color32 p = c[i];
        if (steps) { float l = Mathf.Max(p.r, Mathf.Max(p.g, p.b)) / 255f; if (l > 0.02f) { float q = Mathf.Max(0.2f, Mathf.Round(l * 5) / 5f), k = q / l; p = new Color32((byte)Mathf.Min(255, p.r * k), (byte)Mathf.Min(255, p.g * k), (byte)Mathf.Min(255, p.b * k), 255); } }
        if (outline && x > 0 && y > 0 && x + 1 < LW && y + 1 < LH) {
          // depth: second difference (flat slopes give ~0), normals: only strong creases
          bool e = Mathf.Abs(n[i - 1].a - 2 * n[i].a + n[i + 1].a) > 4 || Mathf.Abs(n[i - LW].a - 2 * n[i].a + n[i + LW].a) > 4;
          foreach (int j in new[] { i + 1, i + LW }) { var a = n[i]; var b = n[j]; int dn = Mathf.Abs(a.r - b.r) + Mathf.Abs(a.g - b.g) + Mathf.Abs(a.b - b.b); if (dn > 250) e = true; }
          if (e) p = new Color32((byte)(p.r * 0.22f), (byte)(p.g * 0.2f), (byte)(p.b * 0.3f), 255);
        }
        o[i] = p;
      }
      tex.SetPixels32(o); tex.Apply(false);
    }
    void Place(GameObject q, float cx, float cy, float w, float h, Material m = null, float u0 = 0, float v0 = 0, float uw = 1, float vh = 1) {
      q.SetActive(true); var z = q.transform.position.z; q.transform.position = new Vector3(cx, cy, z); q.transform.localScale = new Vector3(w, h, 1);
      if (m != null) { m.SetTextureScale("_BaseMap", new Vector2(uw, vh)); m.SetTextureOffset("_BaseMap", new Vector2(u0, v0)); }
    }
    void Inset(float u0, float v0) {
      float uw = 0.26f, vh = uw * LW / LH * (2.9f / 3.2f), w = 3.2f, h = 2.9f, cx = UW / 2 - w / 2 - 0.25f, cy = UH / 2 - h / 2 - 0.75f;
      Place(qInsetBorder, cx, cy, w + 0.1f, h + 0.1f); Place(qInset, cx, cy, w, h, mInset, u0, v0, uw, vh);
      Stage.Mark("inset", new Vector3(cx, cy + h / 2, 0)); Stage.Mark("insetLow", new Vector3(cx, cy - h / 2, 0));
    }
    public void Frame(Shot s, int f, float u, float t) {
      foreach (var q in new[] { qFull, qLow, qRight, qInset, qInsetBorder, qTiny, qTinyBorder, divider }) q.SetActive(false);
      float gt = s.index * 7.3f + t; hero.transform.position = new Vector3(-7f + (gt * 0.9f) % 14f, 0.02f, -2.2f); walk.SampleAnimation(hero, gt % walk.length);
      float lowH = UW * LH / LW;
      switch (s.name) {
        case "D1": Pose(40 + 34 * Stage.Ease(u), 0, false); sceneCam.targetTexture = full; sceneCam.Render(); Place(qFull, 0, 0, UW, UH, mFull); break;
        case "D2": { Pose(40, 0, false); sceneCam.targetTexture = full; sceneCam.Render(); Shoot(lowA, texA); float sp = 1 - Stage.Ease(Stage.Seg(u, 0.3f, 0.82f)), x = -UW / 2 + UW * sp;
            if (sp > 0.001f) Place(qFull, (-UW / 2 + x) / 2, 0, UW * sp, UH, mFull, 0, 0, sp, 1);
            if (sp < 0.999f) Place(qLow, (x + UW / 2) / 2, 0, UW * (1 - sp), lowH, mA, sp, 0, 1 - sp, 1);
            if (sp > 0.001f && sp < 0.999f) Place(divider, x, 0, 0.05f, UH);
            if (u < 0.62f) { float k = Stage.Ease(Stage.Seg(u, 0.02f, 0.14f)); Place(qTinyBorder, -UW / 2 + 1.25f, UH / 2 - 1.45f, 1.23f * k + 0.08f, 1.14f * k + 0.08f); Place(qTiny, -UW / 2 + 1.25f, UH / 2 - 1.45f, 1.23f * k, 1.14f * k, mTiny); Stage.Mark("tiny", new Vector3(-UW / 2 + 1.9f, UH / 2 - 1.45f, 0)); }
          } break;
        case "D3": Pose(40, Pan(t), false); Shoot(lowA, texA); Place(qLow, 0, 0, UW, lowH, mA, 0, 0, 1, 1); Inset(0.36f, 0.5f); break;
        case "D4": Pose(40, Pan(t), true); Shoot(lowA, texA); Place(qLow, 0, 0, UW, lowH, mA, 0, 0, 1, 1); Inset(0.36f, 0.5f); break;
        case "D5": { Pose(40, Pan(t), false); Shoot(lowA, texA); Pose(40, Pan(t), true); Shoot(lowB, texB);
            float uvH = 0.92f, uvW = (UW / 2 / UH) * uvH * LH / LW, u0 = 0.33f, v0 = 0.04f;
            Place(qLow, -UW / 4, 0, UW / 2, UH, mA, u0, v0, uvW, uvH); Place(qRight, UW / 4, 0, UW / 2, UH, mB, u0, v0, uvW, uvH); Place(divider, 0, 0, 0.06f, UH); } break;
        case "D6": Pose(40, 0, true); Shoot(lowA, texA); Stylize(texA, u > 0.12f, u > 0.62f); Place(qLow, 0, 0, UW, lowH, mA, 0, 0, 1, 1); break;
      }
    }
  }
}
