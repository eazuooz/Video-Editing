using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
namespace ClaudeShorts {
  // 173: ambient occlusion in a toy room. The room is a short list of boxes and balls; the shader and this file cast rays against the same list.
  public class Ep173 : IEpisode {
    readonly List<Vector4> bc = new List<Vector4>(), bh = new List<Vector4>(), sp = new List<Vector4>(); Transform room; const float R = 0.85f;
    readonly List<LineRenderer> ray = new List<LineRenderer>(); readonly List<GameObject> dot = new List<GameObject>(); GameObject probe, ring; readonly List<Vector3> dirs = new List<Vector3>(); Material open, shut;
    static Material M(int c, int pat = 0, float glow = 0) { var m = Stage.Shaded("ClaudeShorts/Room"); m.SetColor("_Color", Stage.Hex(c)); m.SetFloat("_Pat", pat); m.SetFloat("_Glow", glow); return m; }
    void B(float x, float y, float z, float sx, float sy, float sz, int c, int pat = 0, float yaw = 0) { var g = Stage.Box(new Vector3(x, y, z), new Vector3(sx, sy, sz), M(c, pat), room); g.transform.rotation = Quaternion.Euler(0, yaw, 0); float a = yaw * Mathf.Deg2Rad; bc.Add(new Vector4(x, y, z, Mathf.Sin(a))); bh.Add(new Vector4(sx / 2, sy / 2, sz / 2, Mathf.Cos(a))); }
    void S(float x, float y, float z, float r, int c) { var g = Stage.Prim(PrimitiveType.Sphere, new Vector3(x, y, z), Vector3.one * 2 * r, M(c), room); g.GetComponent<MeshFilter>().sharedMesh = Ball(); sp.Add(new Vector4(x, y, z, r)); }
    void Tiny(float x, float y, float z, float r, int c) { Stage.Ball(new Vector3(x, y, z), r, M(c), room); }
    static Mesh ball; static Mesh Ball() { // smoother than the built-in one
      if (ball != null) return ball; ball = new Mesh(); int U = 64, W = 32; var v = new List<Vector3>(); var t = new List<int>(); for (int j = 0; j <= W; j++) for (int i = 0; i <= U; i++) { float a = Mathf.PI * j / W, b = 2 * Mathf.PI * i / U; v.Add(0.5f * new Vector3(Mathf.Sin(a) * Mathf.Cos(b), Mathf.Cos(a), Mathf.Sin(a) * Mathf.Sin(b))); if (j < W && i < U) { int k = j * (U + 1) + i; t.AddRange(new[] { k, k + 1, k + U + 1, k + 1, k + U + 2, k + U + 1 }); } }
      ball.SetVertices(v); ball.SetNormals(v.Select(q => q.normalized).ToList()); ball.SetTriangles(t, 0); ball.RecalculateBounds(); return ball;
    }
    public void Build() {
      room = Stage.Group("room").transform; Stage.sun.enabled = false; Stage.cam.backgroundColor = Stage.Hex(0xcfe4e0);
      B(0, -0.1f, -0.4f, 5.4f, 0.2f, 6.2f, 0xe2ab70, 1); B(0, 1.7f, 2.3f, 5.6f, 3.6f, 0.2f, 0x9fd6cd, 2); B(-2.7f, 1.7f, -0.4f, 0.2f, 3.6f, 6.2f, 0x9fd6cd, 2); B(2.7f, 1.7f, -0.4f, 0.2f, 3.6f, 6.2f, 0x9fd6cd, 2); B(0, 0.07f, 2.18f, 5.2f, 0.14f, 0.05f, 0xfffaf0); B(-2.58f, 0.07f, -0.4f, 0.05f, 0.14f, 6.2f, 0xfffaf0);
      B(0.1f, 0.012f, -0.25f, 2.4f, 0.024f, 1.7f, 0x7fb7e8, 4);
      // bed on legs
      B(-1.74f, 0.33f, 1.02f, 1.32f, 0.12f, 2.12f, 0xd08c4c, 3); foreach (float x in new[] { -2.32f, -1.16f }) foreach (float z in new[] { 0.06f, 1.98f }) B(x, 0.14f, z, 0.11f, 0.28f, 0.11f, 0xb87238, 3); B(-1.74f, 0.47f, 1.04f, 1.22f, 0.18f, 2.0f, 0xfffaf2); B(-1.74f, 0.51f, 0.62f, 1.27f, 0.17f, 1.24f, 0xf2705e); B(-1.74f, 0.60f, 1.26f, 1.27f, 0.04f, 0.16f, 0xffe9a8); B(-1.74f, 0.63f, 1.72f, 0.86f, 0.15f, 0.42f, 0xffffff); B(-1.74f, 0.70f, 2.10f, 1.36f, 0.86f, 0.10f, 0xd08c4c, 3);
      // toy chest
      B(-0.42f, 0.27f, 1.74f, 0.92f, 0.46f, 0.56f, 0x4f93dc); B(-0.42f, 0.54f, 1.74f, 0.98f, 0.09f, 0.62f, 0x3a72ba); B(-0.42f, 0.46f, 1.44f, 0.12f, 0.15f, 0.05f, 0xf7cf52);
      // wardrobe on feet
      B(1.88f, 1.02f, 1.84f, 1.06f, 1.80f, 0.60f, 0xe09a58, 3); foreach (float x in new[] { 1.44f, 2.32f }) B(x, 0.06f, 1.84f, 0.12f, 0.12f, 0.5f, 0xa8642f); foreach (float x in new[] { 1.63f, 2.13f }) B(x, 1.03f, 1.53f, 0.46f, 1.62f, 0.04f, 0xf0b475, 3); Tiny(1.80f, 1.0f, 1.49f, 0.035f, 0xfff0c0); Tiny(1.96f, 1.0f, 1.49f, 0.035f, 0xfff0c0);
      // small table and a box on it
      B(1.62f, 0.47f, -0.30f, 0.80f, 0.06f, 0.60f, 0xf7cf52); foreach (float x in new[] { 1.29f, 1.95f }) foreach (float z in new[] { -0.53f, -0.07f }) B(x, 0.22f, z, 0.07f, 0.44f, 0.07f, 0xd9a93a); B(1.50f, 0.60f, -0.28f, 0.22f, 0.20f, 0.22f, 0xf2705e, 0, 18); B(1.80f, 0.56f, -0.34f, 0.20f, 0.12f, 0.26f, 0x66c08a, 0, -12);
      // blocks, books, picture, shelf
      B(-1.30f, 0.13f, -0.95f, 0.26f, 0.26f, 0.26f, 0x66c08a, 0, 14); B(-0.98f, 0.13f, -0.86f, 0.26f, 0.26f, 0.26f, 0xf7cf52, 0, -10); B(-1.15f, 0.39f, -0.91f, 0.26f, 0.26f, 0.26f, 0xb07ae0, 0, 31); B(0.82f, 0.045f, 0.95f, 0.46f, 0.09f, 0.34f, 0xe05a8a, 0, 12); B(0.83f, 0.125f, 0.95f, 0.40f, 0.07f, 0.30f, 0x4f93dc, 0, 26);
      B(-0.30f, 1.62f, 2.18f, 0.96f, 0.72f, 0.05f, 0xfffaf0); B(-0.30f, 1.62f, 2.15f, 0.80f, 0.56f, 0.02f, 0xffc98a); Stage.Ball(new Vector3(-0.12f, 1.72f, 2.13f), 0.10f, M(0xfff0a8), room).transform.localScale = new Vector3(0.2f, 0.2f, 0.02f); Stage.Prim(PrimitiveType.Sphere, new Vector3(-0.42f, 1.42f, 2.135f), new Vector3(0.5f, 0.3f, 0.02f), M(0x66c08a), room);
      // teddy bear and a ball
      const int F = 0xb9794a, F2 = 0xe8b98a; S(0.10f, 0.25f, -0.35f, 0.225f, F); S(0.10f, 0.60f, -0.38f, 0.19f, F); S(-0.04f, 0.76f, -0.36f, 0.07f, F); S(0.24f, 0.76f, -0.36f, 0.07f, F); S(-0.13f, 0.32f, -0.48f, 0.085f, F); S(0.33f, 0.32f, -0.48f, 0.085f, F); S(-0.03f, 0.115f, -0.60f, 0.10f, F2); S(0.23f, 0.115f, -0.60f, 0.10f, F2); S(0.10f, 0.56f, -0.55f, 0.075f, F2); Tiny(0.10f, 0.585f, -0.625f, 0.026f, 0x2a1a2e); Tiny(0.03f, 0.655f, -0.548f, 0.024f, 0x2a1a2e); Tiny(0.17f, 0.655f, -0.548f, 0.024f, 0x2a1a2e); S(-0.62f, 0.185f, -0.62f, 0.185f, 0xf2705e);
      if (bc.Count > 56 || sp.Count > 20) throw new Exception("too many parts " + bc.Count + " " + sp.Count);
      var a = new Vector4[56]; var b = new Vector4[56]; var c = new Vector4[20]; bc.CopyTo(a); bh.CopyTo(b); sp.CopyTo(c); Shader.SetGlobalVectorArray("_BC", a); Shader.SetGlobalVectorArray("_BH", b); Shader.SetGlobalVectorArray("_SP", c); Shader.SetGlobalInt("_BN", bc.Count); Shader.SetGlobalInt("_SN", sp.Count); Shader.SetGlobalFloat("_Radius", R); Shader.SetGlobalFloat("_Power", 1.75f);
      open = Stage.Flat(Stage.Hex(0xfff3a0), true); shut = Stage.Flat(Stage.Hex(0xff5a48), true); const int N = 24; for (int k = 0; k < N; k++) { float y = (k + 0.5f) / N, r = Mathf.Sqrt(1 - y * y), an = k * 2.3999632f; dirs.Add(new Vector3(r * Mathf.Cos(an), y, r * Mathf.Sin(an))); ray.Add(Stage.Line(open, 0.020f)); dot.Add(Stage.Ball(Vector3.zero, 0.035f, shut)); } probe = Stage.Ball(Vector3.zero, 0.06f, Stage.Flat(Color.white, true)); ring = Stage.Ball(Vector3.zero, 0.075f, Stage.Flat(Stage.Hex(0x10233f), true));
    }
    float Cast(Vector3 o, Vector3 d, float tmax) {
      float best = tmax; for (int i = 0; i < bc.Count; i++) { Vector3 p = o - (Vector3)bc[i]; float s = bc[i].w, c = bh[i].w; p = new Vector3(c * p.x - s * p.z, p.y, s * p.x + c * p.z); var q = new Vector3(c * d.x - s * d.z, d.y, s * d.x + c * d.z); float t0 = -1e9f, t1 = 1e9f; for (int k = 0; k < 3; k++) { float iv = 1 / (Mathf.Abs(q[k]) < 1e-5f ? 1e-5f : q[k]), a = -p[k] * iv, b = bh[i][k] * Mathf.Abs(iv); t0 = Mathf.Max(t0, a - b); t1 = Mathf.Min(t1, a + b); } if (t1 > Mathf.Max(t0, 0) && t0 < best) best = Mathf.Max(t0, 0); }
      foreach (var b in sp) { var p = o - (Vector3)b; float m = Vector3.Dot(p, d), e = p.sqrMagnitude - b.w * b.w, h = m * m - e; if (h > 0) { float t = -m - Mathf.Sqrt(h); if (t > 0 && t < best) best = t; } } return best;
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f, k2 = s.P("k2", 1) * T, k3 = s.P("k3", 1) * T; float tile = -1; float split = 0, ml = 1, mr = 1, ll = 0, lr = 0; Vector3 from = new Vector3(0.70f, 1.72f, -4.75f), at = new Vector3(-0.02f, 0.55f, 0.6f); float fov = 33; bool rays = false; Vector3 P = Vector3.zero; const float LEN = 1.15f;
      switch (s.name) {
        case "D1": { float a = 0.35f, b = k2 + 0.1f; from += new Vector3(-0.5f * u, 0, 0.35f * u); if (t < b) { split = Stage.Ease(Stage.Seg(t, a, a + 0.75f)); ml = 0; mr = 1; } else { split = Stage.Ease(Stage.Seg(t, b, b + 0.75f)); ml = 1; mr = 0; } Stage.Val("on", t < b ? (split > 0.5f ? 0 : 1) : (split > 0.5f ? 1 : 0)); break; }
        case "D2": { rays = true; from = new Vector3(0.10f, 1.95f, -3.9f); at = new Vector3(0.62f, 0.50f, 0.6f); float g = Stage.Ease(Stage.Seg(t, k2 - 0.35f, k2 + 0.9f)); P = Vector3.Lerp(new Vector3(0.74f, 0.028f, 0.30f), new Vector3(1.22f, 0.004f, 2.08f), g); P.x += 0.24f * Mathf.Sin(Mathf.PI * g); Stage.Val("go", g); break; }
        case "D3": { rays = false; float a = k2 + 0.15f, L = T - k2; if (t < k2) { mr = ml = 0; tile = Mathf.Floor(Mathf.Max(0, t - 0.25f) * 14f); Stage.Val("tile", tile); } else { float b = k2 + 0.40f * L, c = k2 + 0.72f * L; if (t < b) { split = Stage.Ease(Stage.Seg(t, a, a + 0.5f)); ml = 0; ll = 1; mr = 0; } else if (t < c) { split = Stage.Ease(Stage.Seg(t, b, b + 0.5f)); ml = 2; ll = 2; mr = 0; lr = 1; } else { split = Stage.Ease(Stage.Seg(t, c, c + 0.5f)); ml = 2; ll = 0; mr = 2; lr = 2; } Stage.Val("step", t < b ? 1 : t < c ? 2 : 3); } break; }
        case "D4": { float g = Stage.Ease(Stage.Seg(t, 0.30f * k2, 0.62f * k2)), yaw = Mathf.Lerp(8.5f, -2.1f, g); from = new Vector3(0, 1.45f, -3.1f); at = from + Quaternion.Euler(7.5f, yaw, 0) * Vector3.forward; fov = 30; if (t < k2) ml = mr = 2; else { split = 1 - Stage.Ease(Stage.Seg(t, k2 + 0.15f, k2 + 0.8f)); ml = 2; mr = 1; } Stage.Val("gone", g); Stage.Val("rt", t < k2 ? 0 : 1 - split); break; }
      }
      Stage.Look(from, at, fov); var cam = Stage.cam; cam.aspect = Stage.W / (float)Stage.H; Shader.SetGlobalVector("_Split", new Vector4(split, ml, mr, 0)); Shader.SetGlobalVector("_Look", new Vector4(ll, lr, 0, 0)); Shader.SetGlobalVector("_Cam", from); Shader.SetGlobalVector("_Tile", new Vector4(12, 11, tile, tile >= 0 ? 1 : 0)); Shader.SetGlobalMatrix("_VP", cam.projectionMatrix * cam.worldToCameraMatrix);
      int free = 0; probe.SetActive(rays); ring.SetActive(rays); probe.transform.position = P + Vector3.up * 0.03f; ring.transform.position = probe.transform.position; float grow = Stage.Ease(Stage.Seg(t, 0.1f, 0.6f));
      for (int k = 0; k < dirs.Count; k++) { ray[k].enabled = rays; if (!rays) { dot[k].SetActive(false); continue; } float h = Cast(P + Vector3.up * 0.01f, dirs[k], LEN); bool ok = h >= LEN - 1e-4f; if (ok) free++; ray[k].sharedMaterial = ok ? open : shut; ray[k].widthMultiplier = ok ? 0.024f : 0.018f; Stage.SetLine(ray[k], new[] { P + Vector3.up * 0.01f, P + Vector3.up * 0.01f + dirs[k] * h * grow }); dot[k].SetActive(!ok); dot[k].transform.position = P + Vector3.up * 0.01f + dirs[k] * h * grow; }
      Stage.Val("free", free); Stage.Val("all", dirs.Count); Stage.Val("split", split); Stage.Mark("p", P); Stage.Mark("edge", new Vector3(1.32f, 0.75f, 2.19f)); Stage.Mark("bed", new Vector3(-1.10f, 0.12f, 0.3f)); Stage.Mark("ward", new Vector3(1.9f, 1.6f, 1.5f));
    }
  }
}
