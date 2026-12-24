using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 128: two walkers who meet head-on. Every walker picks the velocity closest to the one it wants that keeps it clear of the
  // others for the next tau seconds (reciprocal velocity obstacles, half-plane form). k is the share of the needed change each
  // walker takes on itself: D1 k=1 (both do all of it), D2 k=0.5 (half each), same start, four decisions a second.
  // D3 same pair with a 0.3 s and a 2.5 s look-ahead, D4 twenty-four walkers crossing a circle, D5 two streams on one path.
  // Sizes, speeds, decision rate, look-ahead times and every count are our own model, stepped at 1/60 s and stored per frame.
  public class Ep128 : IEpisode {
    struct V { public double x, y; public V(double a, double b) { x = a; y = b; } public static V operator +(V a, V b) { return new V(a.x + b.x, a.y + b.y); } public static V operator -(V a, V b) { return new V(a.x - b.x, a.y - b.y); } public static V operator *(V a, double s) { return new V(a.x * s, a.y * s); } public double L { get { return Math.Sqrt(x * x + y * y); } } }
    static double Det(V a, V b) { return a.x * b.y - a.y * b.x; } static double Dot(V a, V b) { return a.x * b.x + a.y * b.y; }
    const double DT = 1.0 / 60; struct Ln { public V p, d; }
    static Ln Half(V pA, V vA, V pB, V vB, double R, double tau, double k) {
      V rp = pB - pA, rv = vA - vB, u, dr; double d2 = Dot(rp, rp);
      if (d2 > R * R) {
        V w = rv - rp * (1 / tau); double w2 = Dot(w, w), d1 = Dot(w, rp);
        if (d1 < 0 && d1 * d1 > R * R * w2) { double wl = Math.Sqrt(w2); V uw = wl > 1e-9 ? w * (1 / wl) : new V(1, 0); dr = new V(uw.y, -uw.x); u = uw * (R / tau - wl); }
        else { double leg = Math.Sqrt(d2 - R * R); if (Det(rp, w) > 0) dr = new V((rp.x * leg - rp.y * R) / d2, (rp.x * R + rp.y * leg) / d2); else dr = new V(-(rp.x * leg + rp.y * R) / d2, -(-rp.x * R + rp.y * leg) / d2); u = dr * Dot(rv, dr) - rv; }
      } else { V w = rv - rp * (1 / DT); double wl = w.L; V uw = wl > 1e-9 ? w * (1 / wl) : new V(1, 0); dr = new V(uw.y, -uw.x); u = uw * (R / DT - wl); }
      return new Ln { p = vA + u * k, d = dr };
    }
    static double Viol(List<Ln> L, V v, double vm) { double m = Math.Max(0, v.L - vm); foreach (var l in L) m = Math.Max(m, -Det(l.d, v - l.p)); return m; }
    static V Solve(List<Ln> L, V vp, double vm) {
      var c = new List<V> { vp.L <= vm ? vp : vp * (vm / vp.L), new V(0, 0) };
      foreach (var l in L) { c.Add(l.p + l.d * Dot(vp - l.p, l.d)); double b = Dot(l.p, l.d), cc = Dot(l.p, l.p) - vm * vm, di = b * b - cc; if (di >= 0) { double s = Math.Sqrt(di); c.Add(l.p + l.d * (-b + s)); c.Add(l.p + l.d * (-b - s)); } }
      for (int i = 0; i < L.Count; i++) for (int j = i + 1; j < L.Count; j++) { double dn = Det(L[i].d, L[j].d); if (Math.Abs(dn) < 1e-9) continue; c.Add(L[i].p + L[i].d * (Det(L[j].d, L[i].p - L[j].p) / dn)); }
      bool have = false; int k0 = 0; double k1 = 0; V best = vp;
      foreach (var v in c) { double e = Viol(L, v, vm); int a = e < 1e-6 ? 0 : 1; double b = a == 0 ? (v - vp).L : e; if (!have || a < k0 || (a == k0 && b < k1)) { have = true; k0 = a; k1 = b; best = v; } }
      return best;
    }
    class Sim { public int n, F; public Vector2[] P, U; public int[] hit; public float[] gap; }
    static float H(int a, int b, int c) { uint h = (uint)(a * 73856093) ^ (uint)(b * 19349663) ^ (uint)(c * 83492791); h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15; h *= 0x27d4eb2du; h ^= h >> 13; return (h & 0xFFFFFF) / 16777216f; }
    static Sim Run(V[] P, V[] G, double[] spd, double T, double k, double tau, double r, int every, double pert, double skin, double wall) {
      int n = P.Length, F = (int)Math.Round(T * 60); var s = new Sim { n = n, F = F, P = new Vector2[F * n], U = new Vector2[F * n], hit = new int[F], gap = new float[F] }; var U = new V[n]; var N = new V[n];
      var st = (V[])P.Clone(); for (int i = 0; i < n; i++) { V d = wall > 0 ? new V(Math.Sign(G[i].x - P[i].x), 0) : G[i] - P[i]; U[i] = d * (spd[i] / d.L); N[i] = U[i]; } var touch = new HashSet<int>(); double mg = 9;
      for (int f = 0; f < F; f++) {
        for (int i = 0; i < n; i++) { s.P[f * n + i] = new Vector2((float)P[i].x, (float)P[i].y); s.U[f * n + i] = new Vector2((float)U[i].x, (float)U[i].y); }
        for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { double g = (P[i] - P[j]).L - 2 * r; mg = Math.Min(mg, g); if (g < 0) touch.Add(i * n + j); } s.hit[f] = touch.Count; s.gap[f] = (float)mg;
        if (f % every == 0) for (int i = 0; i < n; i++) {
          V vp; double vm = spd[i]; if (wall > 0) { vp = new V(Math.Sign(G[i].x - st[i].x) * spd[i], 0); vm *= 1.15; } else { V to = G[i] - P[i]; double d = to.L; vp = d > 1e-6 ? to * Math.Min(spd[i] / d, 1 / 0.3) : new V(0, 0); }
          double a = wall > 0 ? i * 2.399 : (i * 2.399) % 6.283; vp = vp + new V(Math.Cos(a) * pert, Math.Sin(a) * pert);
          var nb = new List<KeyValuePair<double, int>>(); for (int j = 0; j < n; j++) if (j != i) nb.Add(new KeyValuePair<double, int>((P[j] - P[i]).L, j)); nb.Sort((x, y) => x.Key != y.Key ? x.Key.CompareTo(y.Key) : x.Value - y.Value);
          var L = new List<Ln>(); for (int q = 0; q < nb.Count && q < 10; q++) if (nb[q].Key < 5) L.Add(Half(P[i], U[i], P[nb[q].Value], U[nb[q].Value], 2 * r + skin, tau, k));
          if (wall > 0) { L.Add(new Ln { p = new V(0, (wall - r - P[i].y) / 0.5), d = new V(-1, 0) }); L.Add(new Ln { p = new V(0, (-wall + r - P[i].y) / 0.5), d = new V(1, 0) }); }
          N[i] = Solve(L, vp, vm);
        }
        for (int i = 0; i < n; i++) { U[i] = N[i]; P[i] = P[i] + U[i] * DT; }
      }
      return s;
    }
    static Sim Pair(double k, double tau, int every, double off) { return Run(new[] { new V(-3, off), new V(3, -off) }, new[] { new V(4, off), new V(-4, -off) }, new[] { 1.5, 1.5 }, 4.4, k, tau, 0.35, every, 1e-3, 0.06, 0); }
    static Sim Ring() { int n = 24; var P = new V[n]; var G = new V[n]; var sp = new double[n]; for (int i = 0; i < n; i++) { double a = 2 * Math.PI * i / n; P[i] = new V(3 * Math.Cos(a), 3 * Math.Sin(a)); G[i] = P[i] * -1; sp[i] = 2.6; } return Run(P, G, sp, 6.6, 0.5, 3, 0.17, 1, 0.15, 0.06, 0); }
    static Sim Street() { int n = 16, rows = 4; double W = 2.6; var P = new V[n]; var G = new V[n]; var sp = new double[n];
      for (int i = 0; i < n; i++) { int side = i < n / 2 ? 1 : -1, j = i % (n / 2), row = j % rows, col = j / rows; double x = -side * (1.0 + col * 1.9 + 0.3 * H(3, i, 1)), y = (row - (rows - 1) / 2.0) * (2 * W - 0.7) / (rows - 1) + 0.25 * (H(3, i, 2) - 0.5); P[i] = new V(x, y); G[i] = new V(side * 20, y); sp[i] = 1.5 * (0.92 + 0.16 * H(3, i, 3)); }
      return Run(P, G, sp, 6, 0.5, 2, 0.28, 1, 0.02, 0.04, W); }

    class Man { public Transform g, head; public Transform[] leg = new Transform[2], arm = new Transform[2]; }
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Transform S(Transform P, float x, float y, float z, float a, float b, float c, Material m) { return Stage.Prim(PrimitiveType.Sphere, new Vector3(x, y, z), new Vector3(a, b, c), m, P).transform; }
    static Dictionary<string, Mesh> meshes = new Dictionary<string, Mesh>();
    static Transform RB(Vector3 p, Vector3 s, float r, Material mat, Transform P) { // rounded box
      string key = s.ToString("F3") + r; Mesh m; if (!meshes.TryGetValue(key, out m) || m == null) {
      int n = 7; var v = new List<Vector3>(); var nn = new List<Vector3>(); var ix = new List<int>(); Vector3 h = s * 0.5f, inn = h - Vector3.one * r;
      for (int fc = 0; fc < 6; fc++) { int ax = fc / 2; float sg = fc % 2 * 2 - 1; int b0 = v.Count; for (int i = 0; i <= n; i++) for (int j = 0; j <= n; j++) { var q = Vector3.zero; q[ax] = sg * h[ax]; q[(ax + 1) % 3] = (i / (float)n * 2 - 1) * h[(ax + 1) % 3]; q[(ax + 2) % 3] = (j / (float)n * 2 - 1) * h[(ax + 2) % 3]; var c = new Vector3(Mathf.Clamp(q.x, -inn.x, inn.x), Mathf.Clamp(q.y, -inn.y, inn.y), Mathf.Clamp(q.z, -inn.z, inn.z)); var d = (q - c).normalized; v.Add(c + d * r); nn.Add(d); }
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { int a = b0 + i * (n + 1) + j, b = a + 1, c = a + n + 1, d = c + 1; var tri = sg > 0 ? new[] { a, c, b, b, c, d } : new[] { a, b, c, b, d, c }; var cr = Vector3.Cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]]); if (Vector3.Dot(cr, nn[a] + nn[d]) < 0) { int k = tri[1]; tri[1] = tri[2]; tri[2] = k; k = tri[4]; tri[4] = tri[5]; tri[5] = k; } ix.AddRange(tri); } }
      m = new Mesh(); m.SetVertices(v); m.SetNormals(nn); m.SetTriangles(ix, 0); m.RecalculateBounds(); meshes[key] = m; }
      var g = Stage.MeshObj(m, mat, P, "rounded box").transform; g.localPosition = p; return g; }
    static Man MakeMan(Material skin, Material shirt, Material pants, Material hair, Material shoe, Material dark) { var m = new Man(); m.g = Stage.Group("person").transform; RB(new Vector3(0, 0.88f, 0), new Vector3(0.62f, 0.66f, 0.40f), 0.16f, shirt, m.g);
      for (int i = 0; i < 2; i++) { float s = i * 2 - 1; m.leg[i] = Stage.Group("leg", m.g).transform; m.leg[i].localPosition = new Vector3(0.16f * s, 0.60f, 0); RB(new Vector3(0, -0.24f, 0), new Vector3(0.24f, 0.54f, 0.26f), 0.09f, pants, m.leg[i]); RB(new Vector3(0, -0.53f, -0.07f), new Vector3(0.25f, 0.15f, 0.42f), 0.07f, shoe, m.leg[i]);
        m.arm[i] = Stage.Group("arm", m.g).transform; m.arm[i].localPosition = new Vector3(0.34f * s, 1.10f, 0); RB(new Vector3(0, -0.20f, 0), new Vector3(0.18f, 0.48f, 0.18f), 0.08f, shirt, m.arm[i]); S(m.arm[i], 0, -0.46f, 0, 0.20f, 0.20f, 0.20f, skin); }
      m.head = Stage.Group("head", m.g).transform; m.head.localPosition = new Vector3(0, 1.24f, 0); S(m.head, 0, 0.30f, 0, 0.66f, 0.64f, 0.62f, skin); foreach (float s in new[] { -1f, 1f }) S(m.head, 0.14f * s, 0.32f, -0.29f, 0.09f, 0.14f, 0.05f, dark); S(m.head, 0, 0.42f, 0.06f, 0.71f, 0.52f, 0.66f, hair); return m; }
    static float Yaw(Vector2 d) { return Mathf.Atan2(-d.x, -d.y) * Mathf.Rad2Deg; }
    void Walk(Man m, Vector2 p, Vector2 v, float t, float k, float amp) { m.g.gameObject.SetActive(true); m.g.position = new Vector3(p.x, 0.05f * k * amp * Mathf.Abs(Mathf.Sin(t)), p.y); m.g.rotation = Quaternion.Euler(0, Yaw(v), 0); m.g.localScale = Vector3.one * k;
      for (int i = 0; i < 2; i++) { m.leg[i].localRotation = Quaternion.Euler(amp * 32 * Mathf.Sin(t + i * Mathf.PI), 0, 0); m.arm[i].localRotation = Quaternion.Euler(-amp * 28 * Mathf.Sin(t + i * Mathf.PI), 0, 8 * (i * 2 - 1)); } }

    Dictionary<string, Sim> sims = new Dictionary<string, Sim>(); Man[] crowd = new Man[24]; Man[] duo = new Man[4]; GameObject[] disc = new GameObject[24]; LineRenderer[] trail = new LineRenderer[24], ghost = new LineRenderer[2], look = new LineRenderer[4]; Stage.ArrowObj[] arrow = new Stage.ArrowObj[4];
    GameObject street, plaza, lineMid; Material mRed, mWhite, mMint; Material[] tint = new Material[6]; Vector3[] buf = new Vector3[700];
    const float DUO = 0.80f; static readonly int[] WHO = { 0, 2, 5, 6, 8, 11, 12, 14, 1, 3, 4, 7, 9, 10, 13, 15 };   // D5: warm shirts walk right, cool shirts walk left
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x7fb2d9);
      Material pave = L(0x4c5876, 0.1f), seam = L(0x414c68, 0.1f), kerb = L(0xa9b2c4, 0.1f), grass = L(0x4d7d48, 0.05f), wood = L(0xb98352, 0.1f), bin = L(0x35b34a, 0.2f), iron = L(0x2f3a52, 0.3f);
      Stage.Box(new Vector3(0, -0.16f, 0), new Vector3(60, 0.1f, 60), grass);
      street = Stage.Group("street"); var P = street.transform; Stage.Box(new Vector3(0, -0.06f, 0), new Vector3(40, 0.12f, 5.6f), pave, P); for (int i = -30; i <= 30; i++) Stage.Box(new Vector3(i * 0.6f, 0.002f, 0), new Vector3(0.025f, 0.004f, 5.6f), seam, P); for (int i = -4; i <= 4; i++) Stage.Box(new Vector3(0, 0.002f, i * 0.6f), new Vector3(40, 0.004f, 0.025f), seam, P);
      foreach (float s in new[] { -1f, 1f }) Stage.Box(new Vector3(0, 0.03f, 2.9f * s), new Vector3(40, 0.2f, 0.2f), kerb, P);
      for (int i = -2; i <= 2; i++) { float x = i * 3.4f + 0.9f; Stage.Box(new Vector3(x, 0.42f, 3.75f), new Vector3(1.7f, 0.08f, 0.5f), wood, P); Stage.Box(new Vector3(x, 0.78f, 4.02f), new Vector3(1.7f, 0.36f, 0.08f), wood, P); foreach (float s in new[] { -0.7f, 0.7f }) Stage.Box(new Vector3(x + s, 0.15f, 3.8f), new Vector3(0.08f, 0.5f, 0.42f), iron, P); Stage.Prim(PrimitiveType.Cylinder, new Vector3(x + 1.7f, 0.4f, 3.75f), new Vector3(0.55f, 0.45f, 0.55f), bin, P); }
      plaza = Stage.Group("plaza"); var Q = plaza.transform; var d0 = Stage.MeshObj(Stage.Disc(96), kerb, Q, "kerb"); d0.transform.localPosition = new Vector3(0, 0.002f, 0); d0.transform.localScale = new Vector3(3.95f, 1, 3.95f); var d1 = Stage.MeshObj(Stage.Disc(96), pave, Q, "pave"); d1.transform.localPosition = new Vector3(0, 0.006f, 0); d1.transform.localScale = new Vector3(3.8f, 1, 3.8f); for (int k = 1; k < 6; k++) { var lr = Stage.Line(Stage.Flat(Stage.Hex(0x414c68)), 0.025f, Q); var a = new Vector3[65]; for (int i = 0; i < 65; i++) { float q = i * 6.2832f / 64; a[i] = new Vector3(Mathf.Cos(q) * k * 0.6f, 0.012f, Mathf.Sin(q) * k * 0.6f); } Stage.SetLine(lr, a); }
      int[] tc = { 0xffc93a, 0x5ab8ff, 0xff8fb8, 0x7fe0a0, 0xc9a0ff, 0xffa25a }; for (int i = 0; i < 6; i++) tint[i] = L(tc[i], 0.15f);
      mMint = Stage.Flat(Stage.Hex(0x4be3c6)); mRed = Stage.Flat(Stage.Hex(0xff6b5c)); mWhite = Stage.Flat(Stage.Hex(0xffffff));
      Material[] skin = { L(0xffd9b8, 0.15f), L(0xe0a980, 0.15f), L(0x9a6646, 0.15f) }, hair = { L(0x3a2a24, 0.2f), L(0x7a4a2a, 0.2f), L(0x20202a, 0.2f), L(0xc98a4a, 0.2f) }, pants = { L(0x2e3c66, 0.15f), L(0x5a4a42, 0.15f), L(0x3f6a5a, 0.15f) }; Material shoe = L(0xf0f0f0, 0.2f), dark = L(0x1d1a22, 0.8f);
      for (int i = 0; i < 24; i++) { crowd[i] = MakeMan(skin[i % 3], tint[i % 6], pants[(i * 2) % 3], hair[(i * 5) % 4], shoe, dark); disc[i] = Stage.MeshObj(Stage.Disc(), Stage.Flat(Stage.Hex(tc[i % 6], 0.38f)), null, "disc"); trail[i] = Stage.Line(Stage.Flat(Stage.Hex(tc[i % 6], 0.75f)), 0.035f); }
      for (int i = 0; i < 4; i++) { duo[i] = MakeMan(skin[i % 2], tint[i % 2], pants[i % 2], hair[i % 2 == 0 ? 0 : 1], shoe, dark); arrow[i] = Stage.Arrow(mWhite); look[i] = Stage.Line(Stage.Flat(Stage.Hex(i % 2 == 0 ? 0xffc93a : 0x5ab8ff, 0.45f)), 0.30f); }
      for (int i = 0; i < 2; i++) ghost[i] = Stage.Line(Stage.Flat(Stage.Hex(0xff6b5c, 0.6f)), 0.05f);
      lineMid = Stage.Group("aim"); for (int i = -8; i <= 8; i++) Stage.Box(new Vector3(i * 0.5f, 0.012f, 0), new Vector3(0.26f, 0.006f, 0.04f), Stage.Flat(Stage.Hex(0xffffff, 0.45f)), lineMid.transform);
      sims["D1"] = Pair(1.0, 2.2, 15, 0.05); sims["D2"] = Pair(0.5, 2.2, 15, 0.05); sims["D3a"] = Pair(0.5, 0.3, 1, 0.03); sims["D3b"] = Pair(0.5, 2.5, 1, 0.03); sims["D4"] = Ring(); sims["D5"] = Street();
    }
    // how many times walker 0 changed its heading by more than eight degrees, up to frame f
    static int Turns(Sim s, int f, int every) { int c = 0; for (int k = every; k < f; k += every) if (Vector2.Angle(s.U[Mathf.Min(k + 1, s.F - 1) * s.n], s.U[(k - every + 1) * s.n]) > 8) c++; return c; }
    void Trail(LineRenderer l, Sim s, int i, int f, float dz, float y) { int c = 0; for (int k = 0; k <= f; k += 3) buf[c++] = new Vector3(s.P[k * s.n + i].x, y, s.P[k * s.n + i].y + dz); buf[c++] = new Vector3(s.P[f * s.n + i].x, y, s.P[f * s.n + i].y + dz); Stage.SetLine(l, buf, c); }
    static Vector3 W(Vector2 p, float dz, float y) { return new Vector3(p.x, y, p.y + dz); }
    void Disc(int i, Vector2 p, float dz, float r) { disc[i].SetActive(true); disc[i].transform.position = W(p, dz, 0.02f); disc[i].transform.localScale = new Vector3(r, 1, r); }
    void PairAt(int b, Sim s, int f, float dz, float st, bool colour, bool half = false) { for (int i = 0; i < 2; i++) { Vector2 p = s.P[f * 2 + i], v = s.U[f * 2 + i]; Walk(duo[b + i], p + new Vector2(0, dz), v, st * 7.5f, DUO, Mathf.Clamp01(v.magnitude / 1.5f)); Disc((b == 0 ? 0 : 6) + i, p, dz, 0.35f); Trail(trail[(b == 0 ? 0 : 6) + i], s, i, f, dz, 0.03f); Vector2 d = v.normalized; bool dodge = i == 0 ? v.y > 0.2f : v.y < -0.2f;
        if (colour) { foreach (var q in arrow[b + i].root.GetComponentsInChildren<Renderer>()) q.sharedMaterial = dodge ? (half ? mMint : mRed) : mWhite; Stage.SetArrow(arrow[b + i], W(p + d * 0.38f, dz, 0.06f), W(p + d * 1.15f, dz, 0.06f), 0.035f); } } }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; foreach (var m in crowd) m.g.gameObject.SetActive(false); foreach (var m in duo) m.g.gameObject.SetActive(false); foreach (var d in disc) d.SetActive(false); foreach (var l in trail) l.positionCount = 0; foreach (var l in ghost) l.positionCount = 0; foreach (var l in look) l.positionCount = 0; foreach (var a in arrow) a.root.SetActive(false);
      street.SetActive(n != "D4"); plaza.SetActive(n == "D4"); lineMid.SetActive(n == "D1" || n == "D2"); for (int i = 0; i < 24; i++) trail[i].widthMultiplier = n == "D4" ? 0.03f : n == "D5" ? 0.04f : 0.075f; float turns = 0, hits = 0, arr = 0, gap = 9, sa = 0, sb = 0, ma = 9, mb = 9, dod = 0, met = 0;
      if (n == "D1" || n == "D2") {
        Stage.Look(new Vector3(0, 7.0f, -5.6f), new Vector3(0, 0.35f, 0.1f), 37); Sim q = sims[n]; float st = Mathf.Lerp(0.35f, 3.75f, u); int k = Mathf.Clamp(Mathf.RoundToInt(st * 60), 0, q.F - 1); PairAt(0, q, k, 0, st, true, n == "D2"); turns = Turns(q, k, 15);
        if (n == "D2") for (int i = 0; i < 2; i++) Trail(ghost[i], sims["D1"], i, Mathf.RoundToInt(3.75f * 60), 0, 0.022f);
        Stage.Mark("mA", W(q.P[k * 2], 0, 1.65f)); Stage.Mark("mB", W(q.P[k * 2 + 1], 0, 1.65f)); dod = q.U[k * 2].y > 0.2f ? 1 : 0; met = q.P[k * 2].x > 0 ? 1 : 0; gap = q.gap[k]; hits = q.hit[k];
        int kp = Mathf.Clamp(Mathf.RoundToInt(Mathf.Lerp(0.35f, 3.75f, Mathf.Max(0, (f - 2) / (float)(s.frames - 1))) * 60), 0, q.F - 1); if (f > 2 && Turns(q, k, 15) > Turns(q, kp, 15)) snd = n == "D1" ? "knock" : "whoosh";
      }
      if (n == "D3") {
        Stage.Look(new Vector3(0, 7.6f, -5.9f), new Vector3(0, 0.3f, 0.05f), 37); float st = Mathf.Lerp(0.5f, 3.8f, u); int k = Mathf.Clamp(Mathf.RoundToInt(st * 60), 0, 263); string[] nm = { "D3a", "D3b" }; float[] dz = { 1.35f, -1.35f }, tau = { 0.3f, 2.5f };
        for (int r = 0; r < 2; r++) { Sim q = sims[nm[r]]; PairAt(r * 2, q, k, dz[r], st, false); for (int i = 0; i < 2; i++) { Vector2 p = q.P[k * 2 + i], d = (i == 0 ? Vector2.right : Vector2.left); if (i == 0 ? p.x < 0 : p.x > 0) { buf[0] = W(p + d * 0.3f, dz[r], 0.035f); buf[1] = W(p + d * (0.35f + 1.5f * tau[r]), dz[r], 0.035f); Stage.SetLine(look[r * 2 + i], buf, 2); } }
          float mn = 9; for (int j = 0; j <= k; j++) mn = Mathf.Min(mn, q.U[j * 2].magnitude); if (r == 0) { sa = q.U[k * 2].magnitude; ma = mn; } else { sb = q.U[k * 2].magnitude; mb = mn; } Stage.Mark(r == 0 ? "mA" : "mB", W(q.P[k * 2], dz[r], 1.6f)); }
        Stage.Mark("mR0", new Vector3(0, 0, 2.4f)); Stage.Mark("mR1", new Vector3(0, 0, -0.3f)); if (f == 6 || f == 7) snd = "whoosh";
      }
      if (n == "D4") {
        Stage.Look(new Vector3(0, 9.6f, -7.0f), new Vector3(0, 0.05f, -0.3f), 39); Sim q = sims[n]; float st = Mathf.Lerp(0, 6.2f, Stage.Seg(u, 0.06f, 1f)); int k = Mathf.Clamp(Mathf.RoundToInt(st * 60), 0, q.F - 1);
        for (int i = 0; i < 24; i++) { Vector2 p = q.P[k * 24 + i], v = q.U[k * 24 + i], g = -q.P[i]; bool there = (p - g).magnitude < 0.25f; if (there) arr++; Walk(crowd[i], p, v.magnitude > 0.15f ? v : (g - p).magnitude > 0.02f ? g - p : g, st * 13 + i, 0.40f, Mathf.Clamp01(v.magnitude / 2.6f)); Disc(i, p, 0, 0.17f); Trail(trail[i], q, i, k, 0, 0.022f); } hits = q.hit[k]; gap = q.gap[k];
        int f0 = Mathf.RoundToInt(0.06f * s.frames); if (f == f0 || f == f0 + 1) snd = "whoosh";
      }
      if (n == "D5") {
        Stage.Look(new Vector3(0, 8.4f, -7.2f), new Vector3(0, 0.3f, 0.2f), 39); Sim q = sims[n]; int k = Mathf.Clamp(Mathf.RoundToInt(u * 4.3f * 60), 0, q.F - 1);
        for (int i = 0; i < 16; i++) { Vector2 p = q.P[k * 16 + i], v = q.U[k * 16 + i]; int w = WHO[i]; Man m = crowd[w]; Walk(m, p, v.magnitude > 0.1f ? v : new Vector2(i < 8 ? 1 : -1, 0), u * 4.3f * 7.5f + i, 0.70f, Mathf.Clamp01(v.magnitude / 1.4f)); Disc(w, p, 0, 0.28f); if (Mathf.Abs(p.x) < 6) { int c0 = 0; for (int j = Mathf.Max(0, k - 50); j <= k; j += 5) buf[c0++] = W(q.P[j * 16 + i], 0, 0.022f); Stage.SetLine(trail[w], buf, c0); } if (p.x * (i < 8 ? 1 : -1) > 0) arr++; } hits = q.hit[k]; gap = q.gap[k];
        if (f == 6 || f == 7) snd = "whoosh";
      }
      Stage.Val("turns", turns); Stage.Val("hits", hits); Stage.Val("arr", arr); Stage.Val("gap", gap); Stage.Val("sa", sa); Stage.Val("sb", sb); Stage.Val("ma", ma); Stage.Val("mb", mb); Stage.Val("dod", dod); Stage.Val("met", met); Stage.Txt("snd", snd);
    }
  }
}
