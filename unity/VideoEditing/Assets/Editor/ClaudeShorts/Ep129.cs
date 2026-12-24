using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 129: a school with no leader. Every fish runs the same three steering rules on the fish within its own view radius
  // (Reynolds' boids: separation, alignment, cohesion); D1-D3 switch on one rule each, D4 runs all three on 40 fish and lets a
  // shark alarm only the few fish that come within its reach, so the turn has to travel neighbour to neighbour. D5 counts the
  // all-pairs neighbour search (n*(n-1)), D6 sorts the same fish along a path through space and compares inside chunks of eight.
  // Radii, weights, the shark, the chunk size and every count are our own model, stepped at 1/60 s and stored per frame.
  public class Ep129 : IEpisode {
    const int N = 40, CH = 8; const float V = 0.85f, RS = 0.36f, DT = 1f / 60f;
    static float H(int a, int b, int c) { uint h = (uint)(a * 73856093) ^ (uint)(b * 19349663) ^ (uint)(c * 83492791); h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15; h *= 0x27d4eb2du; h ^= h >> 13; return (h & 0xFFFFFF) / 16777216f; }
    static Vector2 Dir(float a) { return new Vector2(Mathf.Cos(a), Mathf.Sin(a)); }
    class Sim { public int n, F; public Vector2[] P; public float[] A; public bool[] al; public Vector2[] pred; }
    class Opt { public float R = 0.9f, Rs = RS, ws = 14, wa = 14, wc = 1.2f, wh = 0, kv = 0, wf = 9, Rp = 1.0f, maxturn = 3.5f, sepFrom = 0, rulesFrom = 0, T = 1; public bool pred; }
    static readonly Vector2 FLEE = Dir(60 * Mathf.Deg2Rad);
    static Sim Run(Vector2[] p0, float[] a0, int F, Opt o) {
      int n = p0.Length; var s = new Sim { n = n, F = F, P = new Vector2[F * n], A = new float[F * n], al = new bool[F * n], pred = new Vector2[F] };
      var P = (Vector2[])p0.Clone(); var A = (float[])a0.Clone(); var al = new bool[n]; var st = new Vector2[n]; var D = new Vector2[n];
      Vector2 c0 = Vector2.zero; for (int i = 0; i < n; i++) c0 += P[i]; c0 /= n;
      for (int f = 0; f < F; f++) {
        float t = f * DT; Vector2 pr = new Vector2(1e3f, 1e3f);
        if (o.pred) { float tt = t - 0.3f * o.T; if (tt >= 0) { float bump = tt < 0.95f ? Stage.Ease(tt / 0.45f) : 1 - Stage.Ease((tt - 0.95f) / 0.5f); pr = new Vector2(c0.x + V * t - 1.4f, c0.y - 3.6f + 2.7f * bump); } }
        for (int i = 0; i < n; i++) { s.P[f * n + i] = P[i]; s.A[f * n + i] = A[i]; s.al[f * n + i] = al[i]; D[i] = Dir(A[i]); } s.pred[f] = pr;
        for (int i = 0; i < n; i++) {
          Vector2 acc = Vector2.zero, mD = Vector2.zero, mP = Vector2.zero; int cnt = 0;
          for (int j = 0; j < n; j++) { if (j == i) continue; Vector2 d = P[i] - P[j]; float dist = d.magnitude; if (dist >= o.R) continue;
            cnt++; mD += D[j]; mP += P[j]; if (dist < o.Rs && t >= o.sepFrom && dist > 1e-5f) acc += o.ws * (d / dist) * ((o.Rs - dist) / o.Rs); }
          if ((P[i] - pr).magnitude < o.Rp) al[i] = true;
          if (cnt > 0 && t >= o.rulesFrom) { if (!al[i]) acc += o.wa * (mD / cnt - D[i]); acc += o.wc * (mP / cnt - P[i]); }
          if (al[i]) acc += o.wf * (FLEE - D[i]);
          if (o.wh > 0) acc += o.wh * (Vector2.right - D[i]);
          st[i] = acc;
        }
        for (int i = 0; i < n; i++) {
          Vector2 nd = (D[i] + st[i] * DT).normalized; float ang = Mathf.Atan2(D[i].x * nd.y - D[i].y * nd.x, Vector2.Dot(D[i], nd));
          A[i] += Mathf.Clamp(ang, -o.maxturn * DT, o.maxturn * DT);
          float sp = V * (1 + Mathf.Clamp(o.kv * Vector2.Dot(st[i], D[i]), -0.4f, 0.6f)); P[i] += Dir(A[i]) * sp * DT;
        }
      }
      return s;
    }
    static Vector2[] School() { var P = new List<Vector2>(); int k = 0;
      while (P.Count < N) { float x = (H(3, k, 1) * 2 - 1) * 1.75f, y = (H(3, k, 2) * 2 - 1) * 1.25f; k++; if (x * x / (1.75f * 1.75f) + y * y / (1.25f * 1.25f) > 1) continue;
        bool ok = true; foreach (var p in P) if ((p - new Vector2(x, y)).sqrMagnitude < RS * RS) { ok = false; break; } if (ok) P.Add(new Vector2(x, y)); }
      return P.ToArray(); }
    static float[] Head() { var a = new float[N]; for (int i = 0; i < N; i++) a[i] = (H(3, i, 5) * 2 - 1) * 0.10f; return a; }
    Dictionary<string, Sim> sims = new Dictionary<string, Sim>();
    Sim Get(string n, int frames) {
      string key = n + ":" + frames; Sim s; if (sims.TryGetValue(key, out s)) return s; float T = frames / 60f; var o = new Opt { T = T };
      if (n == "D1") { o.wa = 0; o.wc = 0; o.wh = 3; o.kv = 0.25f; o.ws = 8; o.sepFrom = 0.64f * T;
        s = Run(new[] { new Vector2(0, 0), new Vector2(0.16f, 0.17f), new Vector2(-0.2f, 0.15f), new Vector2(0.02f, -0.19f) }, new[] { 0f, 0.03f, -0.02f, 0.02f }, frames, o); }
      else if (n == "D2") { o.R = 1.2f; o.wa = 7; o.wc = 0; o.rulesFrom = 0.2f * T; float[] an = { 20, 95, 160, 215, 290 }, hd = { -55, 35, 10, 50, 20, 30 };
        var p = new Vector2[6]; var a = new float[6]; for (int i = 0; i < 6; i++) { a[i] = hd[i] * Mathf.Deg2Rad; if (i > 0) p[i] = new Vector2(0.62f * Mathf.Cos(an[i - 1] * Mathf.Deg2Rad), 0.52f * Mathf.Sin(an[i - 1] * Mathf.Deg2Rad)); }
        s = Run(p, a, frames, o); }
      else if (n == "D3") { o.R = 3.5f; o.wa = 3; o.wc = 2.2f; o.kv = 0.25f; o.rulesFrom = 0.15f * T;
        s = Run(new[] { new Vector2(-1.25f, -0.75f), new Vector2(0.2f, 1.0f), new Vector2(1.2f, 0.55f), new Vector2(1.05f, -0.8f), new Vector2(-0.35f, -1.15f), new Vector2(-0.9f, 0.85f) }, new[] { 0f, 0.05f, -0.04f, 0.03f, 0f, -0.03f }, frames, o); }
      else { o.pred = n == "D4"; s = Run(School(), Head(), frames, o); }
      sims[key] = s; return s;
    }
    // thin quads in the picture plane: one mesh per colour
    class Quads { public Mesh mesh; Vector3[] v; int cap, k; public GameObject go;
      public Quads(int cap, Material m) { this.cap = cap; v = new Vector3[cap * 4]; var t = new int[cap * 6]; for (int i = 0; i < cap; i++) { int b = i * 4, q = i * 6; t[q] = b; t[q + 1] = b + 1; t[q + 2] = b + 2; t[q + 3] = b; t[q + 4] = b + 2; t[q + 5] = b + 3; }
        mesh = new Mesh(); mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32; mesh.vertices = v; mesh.triangles = t; mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 2000); go = Stage.MeshObj(mesh, m, null, "quads"); }
      public void Begin() { k = 0; }
      public void Add(Vector2 a, Vector2 b, float w, float z) { if (k >= cap) return; Vector2 d = b - a; float l = d.magnitude; if (l < 1e-5f) return; Vector2 nrm = new Vector2(-d.y, d.x) / l * (w / 2); int o = k * 4;
        v[o] = new Vector3(a.x + nrm.x, a.y + nrm.y, z); v[o + 1] = new Vector3(b.x + nrm.x, b.y + nrm.y, z); v[o + 2] = new Vector3(b.x - nrm.x, b.y - nrm.y, z); v[o + 3] = new Vector3(a.x - nrm.x, a.y - nrm.y, z); k++; }
      public void End() { for (int i = k * 4; i < cap * 4; i++) v[i] = Vector3.zero; mesh.vertices = v; mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 2000); }
    }
    GameObject[] root = new GameObject[N], tail = new GameObject[N]; Renderer[][] rend = new Renderer[N][];
    Material mPale, mGold, mTeal, mRed; Material[] mCh = new Material[5]; GameObject shark, sharkTail, dot;
    LineRenderer ringA, ringB; Stage.ArrowObj[] push = new Stage.ArrowObj[6]; Stage.ArrowObj own, avg, coh; Vector3[] buf = new Vector3[80];
    Quads webOld, webCur, snake; Quads[] chunkQ = new Quads[5]; int[] rank = new int[N]; int[] order = new int[N]; string rankKey = "";
    void Paint(int i, Material m) { var r = rend[i]; if (r[0].sharedMaterial == m) return; r[0].sharedMaterial = m; r[1].sharedMaterial = m; }
    void Circle(LineRenderer l, Vector2 c, float r) { for (int i = 0; i <= 64; i++) { float a = i * 6.2832f / 64; buf[i] = new Vector3(c.x + Mathf.Cos(a) * r, c.y + Mathf.Sin(a) * r, -0.06f); } Stage.SetLine(l, buf, 65); }
    static Vector3 W(Vector2 p, float z = 0) { return new Vector3(p.x, p.y, z); }
    public void Build() {
      Stage.sun.shadows = LightShadows.None; Stage.sun.transform.rotation = Quaternion.Euler(28, 18, 0);
      mPale = Stage.Lit(Stage.Hex(0xc4e4ff), 0.35f); mGold = Stage.Lit(Stage.Hex(0xffc93a), 0.35f); mTeal = Stage.Lit(Stage.Hex(0x4be3c6), 0.35f); mRed = Stage.Lit(Stage.Hex(0xff6b5c), 0.35f);
      int[] cc = { 0xffe08a, 0x7fd6ff, 0xff9ec4, 0xb6f09c, 0xd7b8ff }; for (int k = 0; k < 5; k++) mCh[k] = Stage.Lit(Stage.Hex(cc[k]), 0.35f);
      var eye = Stage.Flat(Stage.Hex(0x10203a));
      for (int i = 0; i < N; i++) {
        root[i] = Stage.Group("fish"); var tr = root[i].transform;
        var body = Stage.Prim(PrimitiveType.Sphere, new Vector3(0.02f, 0, 0), new Vector3(0.27f, 0.125f, 0.09f), mPale, tr);
        tail[i] = Stage.Group("tail", tr); tail[i].transform.localPosition = new Vector3(-0.1f, 0, 0);
        var fin = Stage.Prim(PrimitiveType.Sphere, new Vector3(-0.07f, 0, 0), new Vector3(0.11f, 0.15f, 0.04f), mPale, tail[i].transform);
        Stage.Prim(PrimitiveType.Sphere, new Vector3(0.1f, 0.018f, -0.045f), new Vector3(0.028f, 0.028f, 0.02f), eye, tr);
        rend[i] = new[] { body.GetComponent<Renderer>(), fin.GetComponent<Renderer>() };
      }
      var dm = Stage.Flat(Stage.Hex(0x2a4670)); dot = Stage.Group("dots");
      for (int k = 0; k < 420; k++) { float x = -9 + H(9, k, 1) * 30, y = -9 + H(9, k, 2) * 24, r = 0.025f + 0.03f * H(9, k, 3); Stage.Prim(PrimitiveType.Sphere, new Vector3(x, y, 0.4f), new Vector3(2 * r, 2 * r, 0.02f), dm, dot.transform); }
      shark = Stage.Group("shark"); var sm = Stage.Lit(Stage.Hex(0xe5484d), 0.3f); var sd = Stage.Lit(Stage.Hex(0xa82a35), 0.3f); var st = shark.transform;
      Stage.Prim(PrimitiveType.Sphere, Vector3.zero, new Vector3(1.25f, 0.4f, 0.26f), sm, st);
      var df = Stage.Box(new Vector3(-0.05f, 0.2f, 0), new Vector3(0.26f, 0.26f, 0.05f), sd, st); df.transform.localRotation = Quaternion.Euler(0, 0, 45);
      var pf = Stage.Box(new Vector3(0.12f, -0.18f, 0), new Vector3(0.2f, 0.2f, 0.05f), sd, st); pf.transform.localRotation = Quaternion.Euler(0, 0, 45);
      sharkTail = Stage.Group("tail", st); sharkTail.transform.localPosition = new Vector3(-0.56f, 0, 0);
      var t1 = Stage.Prim(PrimitiveType.Sphere, new Vector3(-0.16f, 0.13f, 0), new Vector3(0.42f, 0.13f, 0.05f), sd, sharkTail.transform); t1.transform.localRotation = Quaternion.Euler(0, 0, -38);
      var t2 = Stage.Prim(PrimitiveType.Sphere, new Vector3(-0.14f, -0.11f, 0), new Vector3(0.34f, 0.11f, 0.05f), sd, sharkTail.transform); t2.transform.localRotation = Quaternion.Euler(0, 0, 36);
      Stage.Prim(PrimitiveType.Sphere, new Vector3(0.42f, 0.05f, -0.12f), new Vector3(0.06f, 0.06f, 0.03f), Stage.Flat(Stage.Hex(0x10203a)), st);
      ringA = Stage.Line(Stage.Flat(Stage.Hex(0x4be3c6, 0.9f)), 0.03f); ringB = Stage.Line(Stage.Flat(Stage.Hex(0xff6b5c, 0.95f)), 0.03f);
      var am = Stage.Flat(Stage.Hex(0xff6b5c), true); for (int k = 0; k < 6; k++) push[k] = Stage.Arrow(am);
      own = Stage.Arrow(Stage.Flat(Stage.Hex(0xffc93a), true)); avg = Stage.Arrow(Stage.Flat(Stage.Hex(0x4be3c6), true)); coh = Stage.Arrow(Stage.Flat(Stage.Hex(0x4be3c6), true));
      webOld = new Quads(N * (N - 1), Stage.Flat(Stage.Hex(0xff6b5c, 0.2f))); webCur = new Quads(N, Stage.Flat(Stage.Hex(0xffc93a, 0.95f))); snake = new Quads(N, Stage.Flat(Stage.Hex(0xffffff, 0.55f)));
      for (int k = 0; k < 5; k++) chunkQ[k] = new Quads(CH * CH, Stage.Flat(Stage.Hex(cc[k], 0.7f)));
    }
    void Sort(Sim sim, string key) {   // a path through space: the upper half left to right, then the lower half right to left
      if (rankKey == key) return; rankKey = key; var ys = new List<float>(); for (int i = 0; i < N; i++) ys.Add(sim.P[i].y); ys.Sort(); float med = (ys[N / 2 - 1] + ys[N / 2]) / 2;
      var idx = new List<int>(); for (int i = 0; i < N; i++) idx.Add(i);
      idx.Sort((a, b) => { bool ua = sim.P[a].y > med, ub = sim.P[b].y > med; if (ua != ub) return ua ? -1 : 1; float d = ua ? sim.P[a].x - sim.P[b].x : sim.P[b].x - sim.P[a].x; return d < 0 ? -1 : d > 0 ? 1 : a - b; });
      for (int r = 0; r < N; r++) { order[r] = idx[r]; rank[idx[r]] = r; }
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name; string snd = ""; Sim sim = Get(n, s.frames); int nn = sim.n, ff = Mathf.Clamp(f, 0, sim.F - 1), o0 = ff * nn;
      Vector2 c = Vector2.zero; for (int i = 0; i < nn; i++) c += sim.P[o0 + i]; c /= nn;
      for (int i = 0; i < N; i++) { bool on = i < nn; if (root[i].activeSelf != on) root[i].SetActive(on); if (!on) continue;
        root[i].transform.position = W(sim.P[o0 + i]); root[i].transform.rotation = Quaternion.Euler(0, 0, sim.A[o0 + i] * Mathf.Rad2Deg);
        tail[i].transform.localRotation = Quaternion.Euler(0, 0, 24 * Mathf.Sin(t * 15 + i * 1.7f)); }
      float hh = n == "D1" ? 1.15f : n == "D2" ? 1.9f : n == "D3" ? 1.8f : n == "D5" ? 2.75f : 3.0f; Vector2 cam = c + new Vector2(0, n == "D4" ? -0.45f : n == "D6" ? -0.4f : n == "D5" ? -0.1f : 0);
      Stage.Ortho(new Vector3(cam.x, cam.y, -12f), new Vector3(cam.x, cam.y, 0), hh);
      Vector2 pf = sim.P[o0], df = Dir(sim.A[o0]);
      ringA.positionCount = 0; ringB.positionCount = 0; for (int k = 0; k < 6; k++) push[k].root.SetActive(false); own.root.SetActive(false); avg.root.SetActive(false); coh.root.SetActive(false); shark.SetActive(false);
      webOld.Begin(); webCur.Begin(); snake.Begin(); for (int k = 0; k < 5; k++) chunkQ[k].Begin();
      int close = 0, turned = 0, saw = 0, cmp = 0, sorted = 0, ccmp = 0, focus = 0; float dang = 0, gap = 0; Vector2 mN = pf;
      if (n == "D1") {
        bool sep = t >= 0.64f * T; int a = 0;
        for (int j = 1; j < nn; j++) { Vector2 d = pf - sim.P[o0 + j]; float dist = d.magnitude; bool inside = dist < RS; if (inside) close++; Paint(j, inside ? mRed : mTeal);
          if (inside && sep) { Vector2 e = d / dist; float len = 0.16f + 0.34f * (RS - dist) / RS; Stage.SetArrow(push[a++], W(pf + e * 0.05f, -0.2f), W(pf + e * (0.05f + len), -0.2f), 0.022f); Stage.SetArrow(push[a++], W(sim.P[o0 + j] - e * 0.05f, -0.2f), W(sim.P[o0 + j] - e * (0.05f + len), -0.2f), 0.022f); } }
        Paint(0, mGold); Circle(close > 0 ? ringB : ringA, pf, RS);
        if (f == Mathf.RoundToInt(0.64f * T * 60) || f == Mathf.RoundToInt(0.64f * T * 60) + 1) snd = "knock";
      }
      if (n == "D2") {
        Vector2 m = Vector2.zero; for (int j = 1; j < nn; j++) { m += Dir(sim.A[o0 + j]); Paint(j, mTeal); } m = m.normalized; Paint(0, mGold);
        dang = Mathf.Abs(Vector2.SignedAngle(df, m)); Circle(ringA, pf, 1.2f);
        Stage.SetArrow(avg, W(pf + m * 0.2f, -0.2f), W(pf + m * 0.95f, -0.2f), 0.026f); Stage.SetArrow(own, W(pf + df * 0.2f, -0.22f), W(pf + df * 0.8f, -0.22f), 0.03f);
        if (f == Mathf.RoundToInt(0.2f * T * 60) || f == Mathf.RoundToInt(0.2f * T * 60) + 1) snd = "whoosh";
      }
      if (n == "D3") {
        Vector2 m = Vector2.zero; for (int j = 1; j < nn; j++) { m += sim.P[o0 + j]; Paint(j, mTeal); } m /= nn - 1; mN = m; Paint(0, mGold);
        for (int i = 0; i < nn; i++) gap += (sim.P[o0 + i] - c).magnitude / nn;
        Vector2 d = m - pf; float dist = d.magnitude; if (dist > 0.5f && t >= 0.15f * T) Stage.SetArrow(coh, W(pf + d / dist * 0.2f, -0.2f), W(pf + d / dist * Mathf.Min(dist - 0.08f, 0.85f), -0.2f), 0.028f);
        Circle(ringA, m, 0.09f);
        if (f == Mathf.RoundToInt(0.15f * T * 60) || f == Mathf.RoundToInt(0.15f * T * 60) + 1) snd = "whoosh";
      }
      if (n == "D4") {
        float best = 1e9f;   // the fish nearest the middle of the school at the first frame carries the view-radius ring
        Vector2 c00 = Vector2.zero; for (int i = 0; i < nn; i++) c00 += sim.P[i]; c00 /= nn; for (int i = 0; i < nn; i++) { float d = (sim.P[i] - c00).sqrMagnitude; if (d < best) { best = d; focus = i; } }
        for (int i = 0; i < nn; i++) { bool al = sim.al[o0 + i]; bool tu = sim.A[o0 + i] * Mathf.Rad2Deg > 25; if (al) saw++; if (tu) turned++; Paint(i, al ? mRed : tu ? mGold : mPale); }
        if (u < 0.3f) Circle(ringA, sim.P[o0 + focus], 0.9f);
        Vector2 pr = sim.pred[ff]; if (pr.x < 900) { shark.SetActive(true); Vector2 nx = sim.pred[Mathf.Min(sim.F - 1, ff + 1)], pv = sim.pred[Mathf.Max(0, ff - 1)]; if (pv.x > 900) pv = pr; if (nx.x > 900) nx = pr; Vector2 vv = nx - pv; float an = vv.sqrMagnitude > 1e-8f ? Mathf.Atan2(vv.y, vv.x) * Mathf.Rad2Deg : 0;
          shark.transform.position = W(pr, 0.05f); shark.transform.rotation = Quaternion.Euler(0, 0, an); sharkTail.transform.localRotation = Quaternion.Euler(0, 0, 14 * Mathf.Sin(t * 11)); }
        int f0 = Mathf.CeilToInt(0.3f * T * 60); if (f == f0 || f == f0 + 1) snd = "whoosh";
      }
      if (n == "D5") {
        float p = Stage.Ease(Stage.Seg(u, 0.1f, 0.8f)) * N; int cur = Mathf.Min(N, Mathf.FloorToInt(p)); float fr = p - cur; int part = cur < N ? Mathf.FloorToInt(fr * (N - 1)) : 0; cmp = cur * (N - 1) + part; focus = Mathf.Min(N - 1, cur);
        for (int i = 0; i < nn; i++) Paint(i, cur < N && i == cur ? mGold : mPale);
        for (int i = 0; i < cur; i++) for (int j = 0; j < nn; j++) if (j != i) webOld.Add(sim.P[o0 + i], sim.P[o0 + j], 0.012f, -0.05f);
        if (cur < N) { int k = 0; for (int j = 0; j < nn && k < part; j++) { if (j == cur) continue; webCur.Add(sim.P[o0 + cur], sim.P[o0 + j], 0.022f, -0.07f); k++; } }
        int f0 = Mathf.RoundToInt(0.1f * (s.frames - 1)); if (f == f0 || f == f0 + 1) snd = "whoosh";
      }
      if (n == "D6") {
        Sort(sim, n + ":" + s.frames); sorted = Mathf.Min(N, Mathf.FloorToInt(Stage.Ease(Stage.Seg(u, 0.06f, 0.42f)) * N + 0.001f));
        for (int i = 0; i < nn; i++) Paint(i, rank[i] < sorted ? mCh[rank[i] / CH] : mPale);
        if (u < 0.5f) for (int r = 1; r < sorted; r++) snake.Add(sim.P[o0 + order[r - 1]], sim.P[o0 + order[r]], 0.02f, -0.05f);
        float q = Stage.Seg(u, 0.5f, 0.84f) * 5; int per = CH * (CH - 1);
        for (int k = 0; k < 5; k++) { float fk = Mathf.Clamp01(q - k); int cnt = Mathf.FloorToInt(fk * per + 0.001f), m = 0; ccmp += cnt;
          for (int a = 0; a < CH && m < cnt; a++) for (int b = 0; b < CH && m < cnt; b++) { if (a == b) continue; chunkQ[k].Add(sim.P[o0 + order[k * CH + a]], sim.P[o0 + order[k * CH + b]], 0.016f, -0.05f); m++; } }
        int f0 = Mathf.RoundToInt(0.5f * (s.frames - 1)); if (f == f0 || f == f0 + 1) snd = "knock";
      }
      webOld.End(); webCur.End(); snake.End(); for (int k = 0; k < 5; k++) chunkQ[k].End();
      Stage.Mark("mF", W(n == "D4" || n == "D5" ? sim.P[o0 + focus] : pf)); Stage.Mark("mC", W(c)); Stage.Mark("mN", W(mN)); Stage.Mark("mP", W(sim.pred[ff].x < 900 ? sim.pred[ff] : c + new Vector2(0, -9)));
      float top = -1e9f, bot = 1e9f; for (int i = 0; i < nn; i++) { top = Mathf.Max(top, sim.P[o0 + i].y); bot = Mathf.Min(bot, sim.P[o0 + i].y); }
      Stage.Mark("mTop", W(new Vector2(c.x, top))); Stage.Mark("mBot", W(new Vector2(c.x, bot)));
      Stage.Val("close", close); Stage.Val("sep", n == "D1" && t >= 0.64f * T ? 1 : 0); Stage.Val("turned", turned); Stage.Val("saw", saw); Stage.Val("cmp", cmp); Stage.Val("sorted", sorted); Stage.Val("ccmp", ccmp);
      Stage.Val("dang", dang); Stage.Val("gap", gap); Stage.Val("shark", sim.pred[ff].x < 900 ? 1 : 0); Stage.Txt("snd", snd);
    }
  }
}
