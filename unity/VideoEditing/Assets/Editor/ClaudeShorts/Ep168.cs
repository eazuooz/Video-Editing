using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering.Universal;
namespace ClaudeShorts {
  // 168: a thin wire on a coarse screen. A second camera really renders the valley into 62 x 57 points: one sample per point, four samples per point, or one shifted sample per frame mixed with earlier frames.
  public class Ep168 : IEpisode {
    const int LW = 62, LH = 57, C = 7, R = 4; const float PX = 2 / 15f, HALFW = 4.1f, HALFH = 908 / 240f, THICK = 0.42f * PX, THIN = 0.16f * PX; const int LAYER = 1;
    static readonly CultureInfo inv = CultureInfo.InvariantCulture;
    static readonly Vector2[] ONE = { Vector2.zero }, FOUR = { new Vector2(-0.125f, 0.375f), new Vector2(0.375f, 0.125f), new Vector2(0.125f, -0.375f), new Vector2(-0.375f, -0.125f) }; static Vector2[] MANY;
    Camera low; RenderTexture lrt; Texture2D rd, shown; Mesh screen; GameObject screenG; Color[] img = new Color[LW * LH]; Vector2 cam;
    readonly Dictionary<int, Color[]> still = new Dictionary<int, Color[]>(); Color[] histA, histB; int lastF = -99; Vector2 lastCam;
    // cable heights
    static float Span(float x, float[] px, float[] h, float sag) { int i = 0; while (i < px.Length - 2 && x > px[i + 1]) i++; float s = (x - px[i]) / (px[i + 1] - px[i]); return Mathf.Lerp(h[i], h[i + 1], s) - 4 * sag * s * (1 - s); }
    static readonly float[] PXS = { -7.5f, 4.6f, 14.6f, 26f }, PH = { 2.75f, 1.35f, 0.25f, -1.0f }; static float Cable(float x) { return Span(x, PXS, PH, 0.30f); }
    static readonly float[] QX = { -9f, 9.5f, 26f }, QH = { 3.35f, 2.35f, 1.6f }; static float Far(float x) { return Span(x, QX, QH, 0.12f); }
    static GameObject Strip(Func<float, float> top, Func<float, float> bottom, float x0, float x1, float step, float z, Material m) {
      var v = new List<Vector3>(); var t = new List<int>(); int n = Mathf.CeilToInt((x1 - x0) / step); for (int i = 0; i <= n; i++) { float x = Mathf.Lerp(x0, x1, i / (float)n); v.Add(new Vector3(x, bottom(x), z)); v.Add(new Vector3(x, top(x), z)); }
      for (int i = 0; i < n; i++) { int a = i * 2; t.AddRange(new[] { a, a + 1, a + 2, a + 2, a + 1, a + 3 }); } var me = new Mesh(); me.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32; me.SetVertices(v); me.SetTriangles(t, 0); me.RecalculateNormals(); me.RecalculateBounds(); return Stage.MeshObj(me, m);
    }
    static void Tri(Vector3 a, Vector3 b, Vector3 c, Material m) { var me = new Mesh(); me.vertices = new[] { a, b, c }; me.triangles = new[] { 0, 1, 2, 0, 2, 1 }; me.RecalculateNormals(); me.RecalculateBounds(); Stage.MeshObj(me, m); }
    static float Ridge(float x, float seed) { return 0.55f * Mathf.PerlinNoise(x * 0.33f + seed, seed) + 0.28f * Mathf.Abs(Mathf.Repeat(x * 0.42f + seed, 2) - 1) + 0.10f * Mathf.PerlinNoise(x * 1.6f + seed, 3); }
    static Material F(Color c) { var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")); m.SetColor("_BaseColor", c); m.SetFloat("_Cull", 0); return m; }   // writes depth, unlike Stage.Flat
    public void Build() {
      MANY = new Vector2[16]; for (int i = 0; i < 16; i++) { int r = ((i & 1) << 3) | ((i & 2) << 1) | ((i & 4) >> 1) | ((i & 8) >> 3); MANY[i] = new Vector2((i * 7 % 16 + 0.5f) / 16 - 0.5f, (r + 0.5f) / 16 - 0.5f); }
      // evening sky in soft bands
      for (int i = 0; i < 16; i++) { float a = i / 15f; Stage.Box(new Vector3(4, -4.6f + i * 0.75f, 30), new Vector3(60, 0.76f, 0.1f), F(Color.Lerp(Stage.Hex(0xffe3b0), Stage.Hex(0x8fc3ee), Mathf.SmoothStep(0, 1, a * 1.15f)))); }
      Stage.Prim(PrimitiveType.Sphere, new Vector3(2.6f, 0.45f, 29), new Vector3(1.5f, 1.5f, 0.1f), F(Stage.Hex(0xfff6d2)));
      void Cloud(float x, float y, float s) { var m = F(Stage.Hex(0xffffff)); for (int i = 0; i < 4; i++) Stage.Prim(PrimitiveType.Sphere, new Vector3(x + (i - 1.5f) * 0.45f * s, y + (i % 2) * 0.12f * s, 28), new Vector3(0.8f, 0.42f + 0.1f * (i % 2), 0.1f) * s, m); } Cloud(-3.0f, 0.95f, 0.8f); Cloud(6.5f, 3.3f, 1f); Cloud(12f, 1.6f, 0.9f);
      // mountains with snow, then forest
      Func<float, float> m1 = x => -1.35f + 2.1f * Ridge(x, 7.3f), m2 = x => -2.35f + 1.9f * Ridge(x * 1.25f, 2.1f); Strip(m1, x => -9, -14, 28, 0.08f, 24, F(Stage.Hex(0x8f8fc4))); Strip(m1, x => Mathf.Min(m1(x), -0.42f + 0.10f * Mathf.Sin(x * 9)), -14, 28, 0.08f, 23.9f, F(Stage.Hex(0xf3f1ff)));
      Strip(m2, x => -9, -14, 28, 0.08f, 20, F(Stage.Hex(0x5f79a8))); Func<float, float> m3 = x => -3.0f + 0.7f * Ridge(x * 0.8f, 5.5f); Strip(m3, x => -9, -14, 28, 0.08f, 16, F(Stage.Hex(0x3f7a6a)));
      for (int i = 0; i < 60; i++) { float x = -13 + i * 0.68f + 0.22f * Mathf.Sin(i * 5.1f), h = 0.75f + 0.35f * Mathf.Repeat(i * 0.37f, 1), y = m3(x) - 0.25f; var g = F(Stage.Hex(i % 3 == 0 ? 0x2c5f58 : 0x336b5e)); for (int k = 0; k < 3; k++) { float w = 0.34f - 0.08f * k; Tri(new Vector3(x - w, y + h * 0.24f * k, 14 - k * 0.1f), new Vector3(x, y + h * (0.5f + 0.25f * k), 14 - k * 0.1f), new Vector3(x + w, y + h * 0.24f * k, 14 - k * 0.1f), g); } }
      // far power line (thinner than the four samples can hold) and its posts
      var dark = F(Stage.Hex(0x221a2c)); for (int i = 0; i < 3; i++) { float o = -0.46f * i; Strip(x => Far(x) + o + THIN / 2, x => Far(x) + o - THIN / 2, -9, 26, 0.05f, 12, dark); } foreach (var x in QX) { Stage.Box(new Vector3(x, Far(x) - 3.2f, 12.1f), new Vector3(0.16f, 7f, 0.1f), dark); for (int i = 0; i < 3; i++) Stage.Box(new Vector3(x, Far(x) - 0.46f * i, 12.05f), new Vector3(0.7f, 0.07f, 0.1f), dark); }
      // cable car
      for (int i = 0; i < 2; i++) { float o = -0.62f * i; Strip(x => Cable(x) + o + THICK / 2, x => Cable(x) + o - THICK / 2, -7.5f, 26, 0.05f, 8, dark); }
      var steel = Stage.Lit(Stage.Hex(0x8a90a8), 0.3f); foreach (var x in PXS) { float h = Cable(x); Stage.Box(new Vector3(x, h - 4.5f, 8.4f), new Vector3(0.34f, 9f, 0.34f), steel); Stage.Box(new Vector3(x, h - 0.10f, 8.3f), new Vector3(1.1f, 0.16f, 0.3f), steel); }
      foreach (var x in new[] { 0.35f, 8.2f, 12.4f, 17.2f, -4.9f }) { var c = Stage.Group("car").transform; c.position = new Vector3(x, Cable(x) - 1.35f, 7); var red = Stage.Lit(Stage.Hex(x == 0.35f ? 0xe2483e : 0xf0a63a), 0.25f); var cream = Stage.Lit(Stage.Hex(0xfff2d8), 0.2f); Stage.Box(new Vector3(0, 1.0f, 0), new Vector3(0.10f, 0.75f, 0.1f), dark, c); Stage.Box(new Vector3(0, 0.0f, 0), new Vector3(1.75f, 1.22f, 0.8f), red, c); Stage.Box(new Vector3(0, 0.66f, 0), new Vector3(1.9f, 0.14f, 0.9f), cream, c); Stage.Box(new Vector3(0, -0.40f, -0.41f), new Vector3(1.75f, 0.13f, 0.04f), cream, c); for (int i = 0; i < 2; i++) { Stage.Box(new Vector3(-0.42f + 0.84f * i, 0.17f, -0.42f), new Vector3(0.70f, 0.62f, 0.04f), F(Stage.Hex(0x9fdcf4)), c); Stage.Prim(PrimitiveType.Sphere, new Vector3(-0.42f + 0.84f * i, 0.04f, -0.46f), new Vector3(0.34f, 0.36f, 0.03f), F(Stage.Hex(i == 0 ? 0xf4c89e : 0x3a2a2a)), c); if (i == 0) Stage.Prim(PrimitiveType.Sphere, new Vector3(-0.42f, 0.17f, -0.48f), new Vector3(0.38f, 0.18f, 0.03f), F(Stage.Hex(0x8a4a2a)), c); else foreach (int k in new[] { -1, 1 }) Stage.Box(new Vector3(0.42f + 0.11f * k, 0.22f, -0.47f), new Vector3(0.09f, 0.13f, 0.02f), F(Stage.Hex(0x3a2a2a)), c); } }
      Stage.sun.transform.rotation = Quaternion.Euler(35, 25, 0); Stage.sun.shadows = LightShadows.None;
      // the coarse camera and the quad that shows its points
      var cg = new GameObject("low"); low = cg.AddComponent<Camera>(); low.enabled = false; low.clearFlags = CameraClearFlags.SolidColor; low.backgroundColor = Stage.Hex(0x8fc3ee); low.orthographic = true; low.orthographicSize = LH * PX / 2; low.nearClipPlane = 0.05f; low.farClipPlane = 100; low.allowMSAA = false; low.allowHDR = false; low.cullingMask = ~(1 << LAYER); var cd = cg.AddComponent<UniversalAdditionalCameraData>(); cd.renderPostProcessing = false; cd.antialiasing = AntialiasingMode.None;
      lrt = new RenderTexture(LW, LH, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 1, filterMode = FilterMode.Point }; lrt.Create(); low.targetTexture = lrt; rd = new Texture2D(LW, LH, TextureFormat.RGBA32, false, false); shown = new Texture2D(LW, LH, TextureFormat.RGBA32, false, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
      var um = new Material(Shader.Find("Universal Render Pipeline/Unlit")); um.SetTexture("_BaseMap", shown); um.SetFloat("_Cull", 0); screen = new Mesh(); screen.vertices = new Vector3[4]; screenG = Stage.MeshObj(screen, um, null, "screen"); screenG.layer = LAYER;
    }
    Color[] Shoot(Vector2 at, Vector2 off) { low.transform.position = new Vector3(at.x - HALFW + LW * PX / 2 + off.x * PX, at.y - HALFH + LH * PX / 2 + off.y * PX, -10); low.transform.rotation = Quaternion.identity; low.Render(); var keep = RenderTexture.active; RenderTexture.active = lrt; rd.ReadPixels(new Rect(0, 0, LW, LH), 0, 0, false); RenderTexture.active = keep; return rd.GetPixels(); }
    Color[] Mean(Vector2 at, Vector2[] pts, int n) { var sum = new Color[LW * LH]; for (int i = 0; i < n; i++) { var c = Shoot(at, pts[i]); for (int k = 0; k < sum.Length; k++) sum[k] += c[k] / n; } return sum; }
    static float W(float x) { x = Mathf.Abs(x); return x < 1 ? 1 - 2.5f * x * x + 1.5f * x * x * x : x < 2 ? 2 - 4 * x + 2.5f * x * x - 0.5f * x * x * x : 0; }
    // read the previous picture where each point used to be (d = camera move in points)
    static Color[] Moved(Color[] h, Vector2 d) {
      var o = new Color[h.Length]; for (int y = 0; y < LH; y++) for (int x = 0; x < LW; x++) { float sx = x + d.x, sy = y + d.y; int ix = Mathf.FloorToInt(sx), iy = Mathf.FloorToInt(sy); Color c = Color.clear, lo = Color.white, hi = Color.black; for (int j = -1; j <= 2; j++) for (int i = -1; i <= 2; i++) { var q = h[Mathf.Clamp(iy + j, 0, LH - 1) * LW + Mathf.Clamp(ix + i, 0, LW - 1)]; c += q * (W(sx - ix - i) * W(sy - iy - j)); if (i >= 0 && i < 2 && j >= 0 && j < 2) { lo.r = Mathf.Min(lo.r, q.r); lo.g = Mathf.Min(lo.g, q.g); lo.b = Mathf.Min(lo.b, q.b); hi.r = Mathf.Max(hi.r, q.r); hi.g = Mathf.Max(hi.g, q.g); hi.b = Mathf.Max(hi.b, q.b); } } o[y * LW + x] = new Color(Mathf.Clamp(c.r, lo.r, hi.r), Mathf.Clamp(c.g, lo.g, hi.g), Mathf.Clamp(c.b, lo.b, hi.b), 1); } return o;
    }
    const float X0 = 0.25f;
    // the camera rides along the cable and bobs a little, so the wire keeps crossing the points at new places
    Vector2 Pos(string shot, float f, float start) { float g = shot == "D2" || shot == "D5" ? f : shot == "D3" ? Mathf.Max(0, f - start) : 0, x = X0 + g * (shot == "D5" ? 0.34f : 0.20f) * PX * (shot == "D5" ? 1 : Mathf.Min(1, g / 40f)), ins = -2.0f; return new Vector2(x, 0.10f + Cable(x + ins) - Cable(X0 + ins) + (shot == "D5" ? 0.4f : 1.0f) * PX * Mathf.Sin(2 * Mathf.PI * g / 75f)); }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f, k2 = s.P("k2", 1) * T; cam = Pos(s.name, f, k2 * 60); float wipe = 1, n = 1, mix = 1; Vector2[] pts = ONE; int np = 1; bool thin = false;
      if (s.name == "D1") { img = Mean(cam, ONE, 1); wipe = Stage.Ease(Stage.Seg(t, 1.1f, 2.3f)); }
      else if (s.name == "D2") img = Mean(cam, ONE, 1);
      else if (s.name == "D3") { mix = Stage.Ease(Stage.Seg(t, 0.5f, 1.3f)); var a = Mean(cam, FOUR, 4); if (mix < 1) { var b = Mean(cam, ONE, 1); for (int y = 0; y < LH; y++) for (int x = 0; x < LW; x++) if (x >= mix * LW) a[y * LW + x] = b[y * LW + x]; } img = a; if (mix * LW > 14) { pts = FOUR; np = 4; } }
      else if (s.name == "D4") { thin = true; if (t < k2) { if (!still.ContainsKey(0)) still[0] = Mean(cam, FOUR, 4); img = still[0]; pts = FOUR; np = 4; n = 0; } else { int c = Mathf.Clamp(1 + Mathf.FloorToInt((t - k2 - 0.25f) / 0.14f), 1, 16); if (!still.ContainsKey(c)) still[c] = Mean(cam, MANY, c); img = still[c]; pts = MANY; np = c; n = c; } }
      else if (s.name == "D5") {
        if (f != lastF + 1 || histA == null) { histA = histB = null; for (int g = f - 40; g < f; g++) Step(s, g, k2); } Step(s, f, k2); lastF = f; img = new Color[LW * LH]; for (int y = 0; y < LH; y++) for (int x = 0; x < LW; x++) img[y * LW + x] = x < 31 ? histA[y * LW + x + 13] : histB[y * LW + x - 31 + 13];
      }
      shown.SetPixels(img); shown.Apply(false); float w = wipe * LW * PX, z = -9; screen.vertices = new[] { new Vector3(0, 0, z), new Vector3(w, 0, z), new Vector3(0, LH * PX, z), new Vector3(w, LH * PX, z) }; screen.uv = new[] { new Vector2(0, 0), new Vector2(wipe, 0), new Vector2(0, 1), new Vector2(wipe, 1) }; screen.triangles = new[] { 0, 2, 1, 1, 2, 3 }; screen.bounds = new Bounds(Vector3.zero, Vector3.one * 100); screenG.SetActive(wipe > 0); screenG.transform.position = new Vector3(cam.x - HALFW, cam.y - HALFH, 0);
      Stage.Ortho(new Vector3(cam.x, cam.y, -10), new Vector3(cam.x, cam.y, 0), HALFH);
      // what the magnifier shows: the real colours of 7 x 4 points and where the wire runs through them
      int c0 = 11; Func<float, float> wire = thin ? (Func<float, float>)(x => Far(x) - 0.46f) : Cable; float Px(int c) { return (wire(cam.x - HALFW + c * PX) - (cam.y - HALFH)) / PX; } float yl = Px(c0), yr = Px(c0 + C); int r0 = Mathf.FloorToInt((yl + yr) / 2) - 2; if (s.name == "D2" || s.name == "D3") r0 = Mathf.FloorToInt((Cable(X0 - HALFW + (c0 + C / 2f) * PX) - 0.10f + HALFH) / PX) - 2;
      var sb = new StringBuilder(); for (int r = R - 1; r >= 0; r--) for (int c = 0; c < C; c++) sb.Append(ColorUtility.ToHtmlStringRGB(img[Mathf.Clamp(r0 + r, 0, LH - 1) * LW + c0 + c])); var sp = new StringBuilder(); for (int i = 0; i < np; i++) sp.Append(i > 0 ? ";" : "").Append(pts[i].x.ToString("F3", inv)).Append(',').Append(pts[i].y.ToString("F3", inv));
      Stage.Txt("cells", sb.ToString()); Stage.Txt("pts", sp.ToString()); Stage.Val("c0", c0); Stage.Val("r0", r0); Stage.Val("yl", yl - r0); Stage.Val("yr", yr - r0); Stage.Val("th", (thin ? THIN : THICK) / PX); Stage.Val("wipe", wipe); Stage.Val("mix", mix); Stage.Val("n", n); Stage.Val("since2", t - k2);
    }
    void Step(Shot s, int g, float k2) {
      var at = Pos(s.name, g, k2 * 60); var c = Shoot(at, MANY[((g % 16) + 16) % 16]); if (histA == null) { histA = (Color[])c.Clone(); histB = (Color[])c.Clone(); lastCam = at; return; }
      var moved = Moved(histB, (at - lastCam) / PX); for (int i = 0; i < c.Length; i++) { histA[i] = Color.Lerp(histA[i], c[i], 0.09f); histB[i] = Color.Lerp(moved[i], c[i], 0.09f); } lastCam = at;
    }
  }
}
