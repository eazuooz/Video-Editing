// 190 - Where the wrinkles of a simple game model come from: they are copied from a detailed sculpture. For each pixel of the simple model's picture a ray is cast along
// the surface direction to the detailed surface, the direction that surface faces is read, changed into the simple model's own frame and stored as a colour.
// The picture (a normal map) is then used by the lighting of the simple model. Real implementation of that transfer on our own two models: 408,320 and 360 triangles.
// The head, its features, the picture size 512 x 256 and the search distance are our own choices. No commercial game code, art or sound.
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
namespace ClaudeShorts {
  public class Ep190 : IEpisode {
    const int HLON = 640, HLAT = 320, LLON = 20, LLAT = 10, TW = 512, TH = 256; const float TRACE = 0.24f, PI = Mathf.PI;
    static readonly Vector3 SC = new Vector3(0.92f, 1.12f, 1.0f);
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    class Grid { public int nlon, nlat; public float[] r; public Vector3[] p, n; public Vector2[] uv; public Vector4[] tan; public Mesh mesh; public int tris; public int Ix(int i, int j) { return j * (nlon + 1) + i; } }
    // ---------- the shape: a head described by how far the surface is from the centre in every direction ----------
    static Vector3 Dir(float lon, float lat) { float c = Mathf.Cos(lat); return V(c * Mathf.Sin(lon), Mathf.Sin(lat), -c * Mathf.Cos(lon)); }   // longitude 0 is the face, looking at -z
    static void LonLat(Vector3 d, out float lon, out float lat) { lat = Mathf.Asin(Mathf.Clamp(d.y, -1, 1)); lon = Mathf.Atan2(d.x, -d.z); }
    static float G(float a, float w) { float t = a / w; return Mathf.Exp(-t * t); }
    static float Bump(Vector3 d, Vector3 c, float w) { return G(Mathf.Acos(Mathf.Clamp(Vector3.Dot(d, c.normalized), -1, 1)), w); }
    static float H3(int x, int y, int z, int k) { unchecked { uint h = (uint)(x * 374761393 + y * 668265263 + z * 1274126177 + k * 362437); h = (h ^ (h >> 13)) * 1103515245u; h ^= h >> 16; return (h & 0xffffff) / 16777216f; } }
    static void Cell(Vector3 p, out float f1, out float f2, out float id) {
      int ix = Mathf.FloorToInt(p.x), iy = Mathf.FloorToInt(p.y), iz = Mathf.FloorToInt(p.z); f1 = f2 = 9; id = 0;
      for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int c = -1; c <= 1; c++) { int cx = ix + a, cy = iy + b, cz = iz + c; var q = V(cx + H3(cx, cy, cz, 0), cy + H3(cx, cy, cz, 1), cz + H3(cx, cy, cz, 2)); float dd = (q - p).magnitude; if (dd < f1) { f2 = f1; f1 = dd; id = H3(cx, cy, cz, 3); } else if (dd < f2) f2 = dd; }
    }
    static float Height(Vector3 d) {
      float x = d.x, y = d.y, f = -d.z, ax = Mathf.Abs(x), F = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(0.0f, 0.4f, f)), h = 0;
      // large forms
      h += 0.11f * G(y - 0.27f, 0.10f) * G(x, 0.62f) * F;                 // brow
      h += 0.25f * G(x, 0.13f) * G(y + 0.03f, 0.19f) * F;                 // nose
      h -= 0.11f * G(ax - 0.31f, 0.13f) * G(y - 0.12f, 0.085f) * F;       // eye sockets
      h += 0.07f * G(ax - 0.46f, 0.17f) * G(y + 0.14f, 0.13f) * F;        // cheek bones
      h += 0.10f * G(x, 0.28f) * G(y + 0.68f, 0.15f) * F;                 // chin
      h -= 0.055f * G(y + 0.38f, 0.06f) * G(x, 0.36f) * F;                // mouth
      for (int s = -1; s <= 1; s += 2) { h += 0.34f * Bump(d, V(s * 0.50f, 0.80f, 0.10f), 0.15f); h += 0.17f * Bump(d, V(s * 0.97f, 0.06f, 0.05f), 0.13f); }   // horn stubs, ears
      // small forms that only the sculpture keeps
      h += 0.013f * Mathf.Sin(y * 64 + 2.2f * Mathf.Cos(x * 5)) * G(y - 0.56f, 0.15f) * G(x, 0.5f) * F;           // forehead wrinkles
      float ex = ax - 0.31f, ey = y - 0.12f, rho = Mathf.Sqrt(ex * ex + ey * ey * 1.7f);
      h += (0.035f * G(rho - 0.118f, 0.022f) + 0.075f * G(rho, 0.062f) - 0.022f * G(rho, 0.02f)) * F;               // eyelids, eyeball, pupil
      h -= 0.05f * G(ax - 0.075f, 0.03f) * G(y + 0.185f, 0.028f) * F;                                             // nostrils
      float mw = G(x, 0.36f) * F; h += 0.03f * (G(y + 0.305f, 0.025f) + G(y + 0.455f, 0.028f)) * mw;                // lips
      float tooth = Mathf.Clamp01(Mathf.Sin(x * 46) * 4); h += 0.05f * tooth * G(y + 0.38f, 0.03f) * G(x, 0.27f) * F;  // teeth
      float sd = (x + 0.44f) * 0.85f + (y + 0.02f) * 0.53f, sa = -(x + 0.44f) * 0.53f + (y + 0.02f) * 0.85f; h -= 0.03f * G(sd, 0.014f) * G(sa, 0.26f) * F;   // scar
      float f1, f2, id; Cell(d * 8.5f, out f1, out f2, out id); float back = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(0.35f, -0.05f, f)); h += 0.035f * back * (Mathf.SmoothStep(0, 1, (f2 - f1) / 0.22f) - 0.6f);   // scales on the back
      Cell(d * 15f + V(7, 3, 5), out f1, out f2, out id); if (id > 0.72f) h += 0.022f * G(f1, 0.16f) * F * G(y + 0.05f, 0.5f);   // warts
      return h;
    }
    Grid Make(int nlon, int nlat, Func<Vector3, float> radius) {
      var g = new Grid { nlon = nlon, nlat = nlat }; int nv = (nlon + 1) * (nlat + 1); g.r = new float[nv]; g.p = new Vector3[nv]; g.n = new Vector3[nv]; g.uv = new Vector2[nv]; g.tan = new Vector4[nv];
      for (int j = 0; j <= nlat; j++) for (int i = 0; i <= nlon; i++) { int k = g.Ix(i, j); var d = Dir(-PI + 2 * PI * i / nlon, -PI / 2 + PI * j / nlat); float r = radius(d); g.r[k] = r; g.p[k] = Vector3.Scale(d * r, SC); g.uv[k] = new Vector2((float)i / nlon, (float)j / nlat); }
      for (int i = 0; i <= nlon; i++) { g.r[g.Ix(i, 0)] = g.r[g.Ix(0, 0)]; g.p[g.Ix(i, 0)] = g.p[g.Ix(0, 0)]; g.r[g.Ix(i, nlat)] = g.r[g.Ix(0, nlat)]; g.p[g.Ix(i, nlat)] = g.p[g.Ix(0, nlat)]; }
      for (int j = 0; j <= nlat; j++) { g.r[g.Ix(nlon, j)] = g.r[g.Ix(0, j)]; g.p[g.Ix(nlon, j)] = g.p[g.Ix(0, j)]; }
      for (int j = 0; j <= nlat; j++) for (int i = 0; i <= nlon; i++) {
        int k = g.Ix(i, j), il = i == 0 ? nlon - 1 : i - 1, ir = i == nlon ? 1 : i + 1, jd = Mathf.Max(j - 1, 0), ju = Mathf.Min(j + 1, nlat); float lon = -PI + 2 * PI * i / nlon;
        Vector3 du = g.p[g.Ix(ir, j)] - g.p[g.Ix(il, j)], dv = g.p[g.Ix(i, ju)] - g.p[g.Ix(i, jd)], nn = Vector3.Cross(dv, du); if (j == 0 || j == nlat || nn.sqrMagnitude < 1e-14f) nn = V(0, j * 2 < nlat ? -1 : 1, 0); nn.Normalize(); g.n[k] = nn;
        var t0 = V(Mathf.Cos(lon), 0, Mathf.Sin(lon)); var t = (t0 - nn * Vector3.Dot(nn, t0)).normalized; float w = Vector3.Dot(Vector3.Cross(nn, t), dv) >= 0 ? 1 : -1; if (j == 0 || j == nlat) w = Vector3.Dot(Vector3.Cross(nn, t), V(-Mathf.Sin(lon), 0, Mathf.Cos(lon)) * (j == 0 ? -1 : 1)) >= 0 ? 1 : -1; g.tan[k] = new Vector4(t.x, t.y, t.z, w);
      }
      var tr = new List<int>(nlon * nlat * 6);
      for (int j = 0; j < nlat; j++) for (int i = 0; i < nlon; i++) { int a = g.Ix(i, j), b = g.Ix(i + 1, j), c = g.Ix(i, j + 1), e = g.Ix(i + 1, j + 1); if (j < nlat - 1) { tr.Add(a); tr.Add(c); tr.Add(e); } if (j > 0) { tr.Add(a); tr.Add(e); tr.Add(b); } }
      var m = new Mesh { indexFormat = IndexFormat.UInt32 }; m.SetVertices(g.p); m.SetNormals(g.n); m.SetUVs(0, g.uv); m.SetTangents(g.tan); m.SetTriangles(tr, 0); m.RecalculateBounds(); g.mesh = m; g.tris = tr.Count / 3; return g;
    }
    static float Rad(Grid g, float lon, float lat) {
      float fi = Mathf.Repeat((lon + PI) / (2 * PI) * g.nlon, g.nlon), fj = Mathf.Clamp((lat + PI / 2) / PI * g.nlat, 0, g.nlat - 1e-3f); int i = Mathf.Min((int)fi, g.nlon - 1), j = (int)fj; float a = fi - i, b = fj - j;
      return Mathf.Lerp(Mathf.Lerp(g.r[g.Ix(i, j)], g.r[g.Ix(i + 1, j)], a), Mathf.Lerp(g.r[g.Ix(i, j + 1)], g.r[g.Ix(i + 1, j + 1)], a), b);
    }
    static Vector3 Nrm(Grid g, float lon, float lat) {
      float fi = Mathf.Repeat((lon + PI) / (2 * PI) * g.nlon, g.nlon), fj = Mathf.Clamp((lat + PI / 2) / PI * g.nlat, 0, g.nlat - 1e-3f); int i = Mathf.Min((int)fi, g.nlon - 1), j = (int)fj; float a = fi - i, b = fj - j;
      return Vector3.Lerp(Vector3.Lerp(g.n[g.Ix(i, j)], g.n[g.Ix(i + 1, j)], a), Vector3.Lerp(g.n[g.Ix(i, j + 1)], g.n[g.Ix(i + 1, j + 1)], a), b).normalized;
    }
    Grid hi, lo; Texture2D map, shown; Color32[] baked, buf; int misses;
    // the simple model at a place of its picture: position, surface direction and the frame the lighting uses there (the same blend of corner values the renderer makes)
    void LowAt(float u, float v, out Vector3 P, out Vector3 N, out Vector3 T, out float w) {
      float fi = Mathf.Clamp(u * LLON, 0, LLON - 1e-4f), fj = Mathf.Clamp(v * LLAT, 0, LLAT - 1e-4f); int i = (int)fi, j = (int)fj; float a = fi - i, b = fj - j; int bl = lo.Ix(i, j), br = lo.Ix(i + 1, j), tl = lo.Ix(i, j + 1), tr = lo.Ix(i + 1, j + 1);
      int k0 = bl, k1, k2; float w0, w1, w2; if ((b >= a && j < LLAT - 1) || j == 0) { k1 = tl; k2 = tr; w0 = 1 - b; w1 = b - a; w2 = a; if (w1 < 0) { w2 += w1; w1 = 0; } } else { k1 = tr; k2 = br; w0 = 1 - a; w1 = b; w2 = a - b; if (w2 < 0) { w1 += w2; w2 = 0; } }
      P = lo.p[k0] * w0 + lo.p[k1] * w1 + lo.p[k2] * w2; N = lo.n[k0] * w0 + lo.n[k1] * w1 + lo.n[k2] * w2; Vector3 t0 = lo.tan[k0], t1 = lo.tan[k1], t2 = lo.tan[k2]; T = t0 * w0 + t1 * w1 + t2 * w2; w = lo.tan[k0].w;
    }
    float Outside(Vector3 q) { var s = V(q.x / SC.x, q.y / SC.y, q.z / SC.z); float m = s.magnitude, lon, lat; LonLat(s / m, out lon, out lat); return m - Rad(hi, lon, lat); }
    // one ray: from outside inwards along the surface direction of the simple model, inside the search distance; the first place where it enters the sculpture is the hit
    bool Trace(Vector3 P, Vector3 N, out Vector3 hit, out Vector3 nh) {
      const int STEPS = 100; float tp = TRACE, ep = Outside(P + N * TRACE); hit = P; nh = N; if (ep <= 0) return false;
      for (int s = 1; s <= STEPS; s++) { float t = TRACE - 2 * TRACE * s / STEPS, e = Outside(P + N * t);
        if (e <= 0) { float a = tp, b = t; for (int k = 0; k < 14; k++) { float m = (a + b) / 2; if (Outside(P + N * m) > 0) a = m; else b = m; } hit = P + N * ((a + b) / 2); var q = V(hit.x / SC.x, hit.y / SC.y, hit.z / SC.z).normalized; float lon, lat; LonLat(q, out lon, out lat); nh = Nrm(hi, lon, lat); return true; }
        tp = t; }
      return false;
    }
    void Bake() {
      baked = new Color32[TW * TH]; misses = 0;
      for (int py = 0; py < TH; py++) for (int px = 0; px < TW; px++) {
        Vector3 P, N, T, hit, nh; float w; LowAt((px + 0.5f) / TW, (py + 0.5f) / TH, out P, out N, out T, out w); var c = new Color32(128, 128, 255, 255);
        if (Trace(P, N.normalized, out hit, out nh)) { var B = w * Vector3.Cross(N, T); float det = Vector3.Dot(T, Vector3.Cross(B, N)); var ts = V(Vector3.Dot(nh, Vector3.Cross(B, N)), Vector3.Dot(nh, Vector3.Cross(N, T)), Vector3.Dot(nh, Vector3.Cross(T, B))) / det; ts.Normalize(); if (ts.z < 0.05f) { ts.z = 0.05f; ts.Normalize(); }
          c = new Color32((byte)Mathf.Clamp(128 + 127 * ts.x, 0, 255), (byte)Mathf.Clamp(128 + 127 * ts.y, 0, 255), (byte)Mathf.Clamp(128 + 127 * ts.z, 0, 255), 255); } else misses++;
        baked[py * TW + px] = c; }
      map = new Texture2D(TW, TH, TextureFormat.RGBA32, true, true) { wrapModeU = TextureWrapMode.Repeat, wrapModeV = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear, anisoLevel = 8 }; map.SetPixels32(baked); map.Apply(true);
      shown = new Texture2D(TW, TH, TextureFormat.RGBA32, false, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; buf = new Color32[TW * TH];
    }
    Mesh Wire(Grid g) {   // every edge of the simple model as a thin strip
      var v = new List<Vector3>(); var t = new List<int>(); Action<int, int> edge = (a, b) => { Vector3 pa = g.p[a] + g.n[a] * 0.006f, pb = g.p[b] + g.n[b] * 0.006f; if ((pb - pa).sqrMagnitude < 1e-8f) return; var side = Vector3.Cross(pb - pa, g.n[a] + g.n[b]).normalized * 0.006f; int k = v.Count; v.Add(pa - side); v.Add(pa + side); v.Add(pb + side); v.Add(pb - side); t.Add(k); t.Add(k + 1); t.Add(k + 2); t.Add(k); t.Add(k + 2); t.Add(k + 3); t.Add(k); t.Add(k + 2); t.Add(k + 1); t.Add(k); t.Add(k + 3); t.Add(k + 2); };
      for (int j = 0; j < g.nlat; j++) for (int i = 0; i < g.nlon; i++) { edge(g.Ix(i, j), g.Ix(i, j + 1)); if (j > 0) edge(g.Ix(i, j), g.Ix(i + 1, j)); if (j > 0 && j < g.nlat - 1) edge(g.Ix(i, j), g.Ix(i + 1, j + 1)); }
      var m = new Mesh { indexFormat = IndexFormat.UInt32 }; m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateBounds(); return m;
    }
    static Material Unlit(Color c) { var m = Stage.Shaded("Universal Render Pipeline/Unlit"); m.SetColor("_BaseColor", c); return m; }
    GameObject hiObj, loPlain, loMapped, wireA, wireB, quad, quadBack, rowBar, table; LineRenderer ring, prof; GameObject[] rays, dots; Stage.ArrowObj[] arrows; Transform headSpace;
    static readonly float[] SLAT = { 0.60f, 0.27f, -0.03f, -0.47f, -0.71f };
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x10182b); Stage.sun.intensity = 1.5f; Stage.sun.color = Stage.Hex(0xfff1dc); RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Stage.Hex(0x39415a);
      hi = Make(HLON, HLAT, d => 1 + Height(d));
      // the simple model follows the sculpture's large shape only: the average distance around each of its few corners
      lo = Make(LLON, LLAT, d => { Vector3 e1 = Vector3.Cross(d, Mathf.Abs(d.y) < 0.9f ? Vector3.up : Vector3.right).normalized, e2 = Vector3.Cross(d, e1); float s = 0, ws = 0; for (int k = 0; k < 64; k++) { float rr = 0.17f * Mathf.Sqrt((k + 0.5f) / 64f), an = k * 2.39996f, wt = Mathf.Exp(-rr * rr / (2 * 0.075f * 0.075f)); var q = (d + e1 * (rr * Mathf.Cos(an)) + e2 * (rr * Mathf.Sin(an))).normalized; float lon, lat; LonLat(q, out lon, out lat); s += wt * Rad(hi, lon, lat); ws += wt; } return s / ws; });
      Bake(); Debug.Log("[190] triangles " + hi.tris + " / " + lo.tris + ", pixels without a hit " + misses + " of " + (TW * TH));
      var skin = Stage.Lit(Stage.Hex(0x8fb574), 0.38f); var skinMap = Stage.Lit(Stage.Hex(0x8fb574), 0.38f); skinMap.SetTexture("_BumpMap", map); skinMap.SetFloat("_BumpScale", 1); skinMap.EnableKeyword("_NORMALMAP");
      hiObj = Stage.MeshObj(hi.mesh, skin, null, "sculpture");
      loPlain = Stage.MeshObj(lo.mesh, skin, null, "simple"); loMapped = Stage.MeshObj(lo.mesh, skinMap, null, "simple with picture");
      var wm = Unlit(Stage.Hex(0x16202e)); var wmesh = Wire(lo); wireA = Stage.MeshObj(wmesh, wm, loPlain.transform, "wire"); wireB = Stage.MeshObj(wmesh, wm, loMapped.transform, "wire");
      foreach (var w in new[] { wireA, wireB }) w.GetComponent<MeshRenderer>().shadowCastingMode = ShadowCastingMode.Off;
      table = Stage.MeshObj(Stage.Disc(64), Stage.Lit(Stage.Hex(0x232c44), 0.1f), null, "table"); table.transform.localScale = V(9, 1, 9); table.transform.position = V(0, -0.02f, 0);
      var qm = Stage.Shaded("Universal Render Pipeline/Unlit"); qm.SetTexture("_BaseMap", shown); qm.SetColor("_BaseColor", Color.white); quad = Stage.Prim(PrimitiveType.Quad, Vector3.zero, Vector3.one, qm, null, "picture"); quadBack = Stage.Box(Vector3.zero, Vector3.one, Unlit(Stage.Hex(0xe8eefc)));
      rowBar = Stage.Box(Vector3.zero, Vector3.one, Unlit(Stage.Hex(0xffd84a))); ring = Stage.Line(Stage.Flat(Stage.Hex(0xffd84a), true), 0.035f); prof = Stage.Line(Stage.Flat(Stage.Hex(0xffd84a), true), 0.03f);
      var ym = Stage.Flat(Stage.Hex(0xffd84a), true); var cm = Stage.Flat(Stage.Hex(0x4fe3ff), true); var wd = Stage.Flat(Stage.Hex(0xffffff), true);
      rays = new GameObject[7]; dots = new GameObject[7]; arrows = new Stage.ArrowObj[7]; for (int k = 0; k < 7; k++) { rays[k] = Stage.Rod(Vector3.zero, Vector3.up, 0.012f, ym); dots[k] = Stage.Ball(Vector3.zero, 0.03f, wd); arrows[k] = Stage.Arrow(cm); }
      headSpace = new GameObject("head space").transform;
    }
    static void Put(GameObject g, Vector3 pos, float yaw, float sc) { g.SetActive(true); g.transform.position = pos; g.transform.rotation = Quaternion.Euler(0, yaw, 0); g.transform.localScale = Vector3.one * sc; }
    // a ray drawn on the model: k = which set of objects, (u, v) = the place in the picture, grow = how far the ray has got, arrow = how much of the direction arrow shows
    void ShowRay(int k, float u, float v, float grow, float arrow, float len) {
      Vector3 P, N, T, hit, nh; float w; LowAt(u, v, out P, out N, out T, out w); N.Normalize(); bool ok = Trace(P, N, out hit, out nh); var sp = headSpace; float sc = sp.lossyScale.x;
      Vector3 a = sp.TransformPoint(P - N * TRACE * 0.45f), b = sp.TransformPoint(P + N * TRACE * 0.9f), h = sp.TransformPoint(hit);
      Stage.SetRod(rays[k], a, Vector3.Lerp(a, b, Mathf.Clamp01(grow)), 0.011f * sc); dots[k].SetActive(ok && arrow > 0); dots[k].transform.position = h; dots[k].transform.localScale = Vector3.one * 0.05f * sc;
      if (ok && arrow > 0) Stage.SetArrow(arrows[k], h, h + sp.TransformDirection(nh) * len * Mathf.Clamp01(arrow) * sc, 0.016f * sc); else arrows[k].root.SetActive(false);
      Stage.Mark("p" + k, sp.TransformPoint(P)); Stage.Mark("a" + k, h + sp.TransformDirection(nh) * len * sc);
    }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; float du = 1f / Mathf.Max(1, s.frames); Func<float, bool> At = x => u >= x && u - du < x;
      foreach (var g in new[] { hiObj, loPlain, loMapped, quad, quadBack, rowBar }) g.SetActive(false); prof.positionCount = 0; wireA.SetActive(false); wireB.SetActive(false); ring.positionCount = 0; table.SetActive(n != "D4"); for (int k = 0; k < 7; k++) { rays[k].SetActive(false); dots[k].SetActive(false); arrows[k].root.SetActive(false); }
      float sunYaw = -40, sunPitch = 22, q = 0, kk = 0, wire = 0;
      if (n == "D1") { Stage.Look(V(0, 1.55f, -7.2f), V(0, 1.5f, 0), 32); Put(hiObj, V(0, 1.5f, 0), -24 + 48 * Stage.Ease(u), 1.3f); sunYaw = -65 + 120 * u; sunPitch = 16; }
      else if (n == "D2") { Stage.Look(V(0, 1.4f, -8.2f), V(0, 1.3f, 0), 32); float yaw = -20 + 40 * Stage.Ease(u); Put(hiObj, V(-1.27f, 1.2f, 0), yaw, 1.0f); Put(loPlain, V(1.27f, 1.2f, 0), yaw, 1.0f); wireA.SetActive(true); sunYaw = -55 + 70 * u; sunPitch = 18;
        Stage.Mark("L", V(-1.27f, 2.72f, 0)); Stage.Mark("R", V(1.27f, 2.72f, 0)); }
      else if (n == "D3") { Stage.Look(V(-0.75f, 1.36f, -6.1f), V(-0.75f, 1.3f, 0), 30); var pos = V(0, 1.3f, 0); Put(hiObj, pos, 90, 1.25f); headSpace.SetPositionAndRotation(pos, Quaternion.Euler(0, 90, 0)); headSpace.localScale = Vector3.one * 1.25f; sunYaw = 38; sunPitch = 22;
        var pp = new List<Vector3>(); for (int i = 0; i <= 120; i++) { Vector3 P, N, T; float w; LowAt(0.5f, 0.04f + 0.92f * i / 120f, out P, out N, out T, out w); pp.Add(headSpace.TransformPoint(P)); } Stage.SetLine(prof, pp);
        float x = u * 5.2f; kk = Mathf.Min(4, Mathf.Floor(x)); q = x - kk; if (kk >= 4) q = Mathf.Min(q, 1);
        for (int k = 0; k < 5; k++) { if (k > kk) continue; float qq = k < kk ? 1 : q; ShowRay(k, 0.5f, 0.5f + SLAT[k] / PI, Stage.Seg(qq, 0.0f, 0.4f), Stage.Seg(qq, 0.42f, 0.75f), 0.3f); if (k == kk && At((k + 0.42f) / 5.2f)) snd = "knock"; }
        Vector3 P1, N1, T1; float w1; LowAt(0.5f, 0.5f + 1.08f / PI, out P1, out N1, out T1, out w1); Stage.Mark("pl", headSpace.TransformPoint(P1)); }
      else if (n == "D4") { Stage.Look(V(0, 1.55f, -9.2f), V(0, 1.55f, 0), 30); var pos = V(0, 2.72f, 0); Put(hiObj, pos, 38, 0.9f); headSpace.SetPositionAndRotation(pos, Quaternion.Euler(0, 38, 0)); headSpace.localScale = Vector3.one * 0.9f; sunYaw = -30; sunPitch = 20;
        q = Stage.Seg(u, 0.06f, 0.9f); float v = 1 - q; int row = Mathf.Clamp(Mathf.RoundToInt(v * TH), 0, TH); var dark = new Color32(0x1b, 0x29, 0x42, 255);
        for (int py = 0; py < TH; py++) { bool on = py >= row; int o = py * TW; for (int px = 0; px < TW; px++) buf[o + px] = on ? baked[o + px] : dark; } shown.SetPixels32(buf); shown.Apply(false);
        const float QW = 3.7f, QH = 1.85f, QY = 0.52f; quad.SetActive(true); quad.transform.position = V(0, QY, 0); quad.transform.rotation = Quaternion.identity; quad.transform.localScale = V(QW, QH, 1); quadBack.SetActive(true); quadBack.transform.position = V(0, QY, 0.03f); quadBack.transform.localScale = V(QW + 0.08f, QH + 0.08f, 0.02f);
        if (q > 0 && q < 1) { rowBar.SetActive(true); rowBar.transform.position = V(0, QY - QH / 2 + QH * v, -0.02f); rowBar.transform.localScale = V(QW + 0.16f, 0.03f, 0.02f);
          var pts = new List<Vector3>(); for (int i = 0; i <= 64; i++) { Vector3 P, N, T; float w; LowAt(i / 64f, Mathf.Clamp(v, 0.02f, 0.98f), out P, out N, out T, out w); pts.Add(headSpace.TransformPoint(P + N.normalized * 0.02f)); } Stage.SetLine(ring, pts);
          for (int k = 0; k < 7; k++) ShowRay(k, 0.37f + 0.027f * k, Mathf.Clamp(v, 0.03f, 0.97f), 1, 1, 0.2f); }
        Stage.Mark("mt", V(0, QY + QH / 2, 0)); if (At(0.06f)) snd = "whoosh"; }
      else if (n == "D5") { Stage.Look(V(0, 1.4f, -8.2f), V(0, 1.3f, 0), 32); float yaw = -14 + 10 * Mathf.Sin(u * PI); Put(loPlain, V(-1.27f, 1.2f, 0), yaw, 1.0f); Put(loMapped, V(1.27f, 1.2f, 0), yaw, 1.0f); sunYaw = -70 + 140 * Stage.Seg(u, 0.05f, 0.95f); sunPitch = 16;
        wire = u >= 0.6f ? 1 : 0; wireA.SetActive(wire > 0); wireB.SetActive(wire > 0); Stage.Mark("L", V(-1.27f, 2.72f, 0)); Stage.Mark("R", V(1.27f, 2.72f, 0)); if (At(0.6f)) snd = "soft"; }
      else { Stage.Look(V(0, 1.55f, -7.2f), V(0, 1.5f, 0), 32); Put(hiObj, V(0, 1.5f, 0), 0, 1.3f); }
      Stage.sun.transform.rotation = Quaternion.Euler(sunPitch, sunYaw, 0);
      Stage.Val("q", q); Stage.Val("k", kk); Stage.Val("wire", wire); Stage.Val("miss", misses); Stage.Txt("snd", snd);
    }
  }
}
