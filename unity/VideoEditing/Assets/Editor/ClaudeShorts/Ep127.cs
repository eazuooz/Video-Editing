using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 127: 120 marching soldiers whose world is only worked out five times a second. D1 draws just those five positions, D2 fills in
  // between the last two, D3 counts the distances if everyone checks everyone, D4 looks only in the nine squares around each one,
  // D5 does a whole turn inside one picture, D6 gives each picture one of twelve files. Spacing, speeds, search radius, counts and
  // the 36 ms cost of a turn (chosen inside the 20 to 40 ms a 0 A.D. programmer mentioned) belong to this scene, not to the game.
  public class Ep127 : IEpisode {
    const int COL = 12, ROW = 10, N = COL * ROW, HERO = 8, MID = 5 * COL + 6; const float GAP = 0.90f, GZ = 0.72f, CELL = 1.2f, X0 = -6.0f, Z0 = -4.2f;
    static float H(int a, int b, int c) { uint h = (uint)(a * 73856093) ^ (uint)(b * 19349663) ^ (uint)(c * 83492791); h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15; h *= 0x27d4eb2du; h ^= h >> 13; return (h & 0xFFFFFF) / 16777216f; }
    static Material L(int c, float s = 0.2f, float m = 0) { return Stage.Lit(Stage.Hex(c), s, m); }
    static Transform S(Transform P, float x, float y, float z, float a, float b, float c, Material m) { return Stage.Prim(PrimitiveType.Sphere, new Vector3(x, y, z), new Vector3(a, b, c), m, P).transform; }
    static Dictionary<string, Mesh> meshes = new Dictionary<string, Mesh>();
    static Transform RB(Vector3 p, Vector3 s, float r, Material mat, Transform P) { // rounded box
      string key = s.ToString("F3") + r; Mesh m; if (!meshes.TryGetValue(key, out m) || m == null) {
      int n = 7; var v = new List<Vector3>(); var nn = new List<Vector3>(); var ix = new List<int>(); Vector3 h = s * 0.5f, inn = h - Vector3.one * r;
      for (int fc = 0; fc < 6; fc++) { int ax = fc / 2; float sg = fc % 2 * 2 - 1; int b0 = v.Count; for (int i = 0; i <= n; i++) for (int j = 0; j <= n; j++) { var q = Vector3.zero; q[ax] = sg * h[ax]; q[(ax + 1) % 3] = (i / (float)n * 2 - 1) * h[(ax + 1) % 3]; q[(ax + 2) % 3] = (j / (float)n * 2 - 1) * h[(ax + 2) % 3]; var c = new Vector3(Mathf.Clamp(q.x, -inn.x, inn.x), Mathf.Clamp(q.y, -inn.y, inn.y), Mathf.Clamp(q.z, -inn.z, inn.z)); var d = (q - c).normalized; v.Add(c + d * r); nn.Add(d); }
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { int a = b0 + i * (n + 1) + j, b = a + 1, c = a + n + 1, d = c + 1; var tri = sg > 0 ? new[] { a, c, b, b, c, d } : new[] { a, b, c, b, d, c }; var cr = Vector3.Cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]]); if (Vector3.Dot(cr, nn[a] + nn[d]) < 0) { int k = tri[1]; tri[1] = tri[2]; tri[2] = k; k = tri[4]; tri[4] = tri[5]; tri[5] = k; } ix.AddRange(tri); } }
      m = new Mesh(); m.SetVertices(v); m.SetNormals(nn); m.SetTriangles(ix, 0); m.RecalculateBounds(); meshes[key] = m; }
      var g = Stage.MeshObj(m, mat, P, "rounded box").transform; g.localPosition = p; return g; }
    class Man { public GameObject g; public Transform[] leg = new Transform[2]; }
    // merges the parts under g into one mesh with one submesh per material
    static void Bake(Transform g) {
      var by = new Dictionary<Material, List<CombineInstance>>(); var inv = g.worldToLocalMatrix;
      foreach (var mf in g.GetComponentsInChildren<MeshFilter>()) { var m = mf.GetComponent<Renderer>().sharedMaterial; if (!by.ContainsKey(m)) by[m] = new List<CombineInstance>(); by[m].Add(new CombineInstance { mesh = mf.sharedMesh, transform = inv * mf.transform.localToWorldMatrix }); }
      var subs = new List<CombineInstance>(); var mats = new List<Material>(); foreach (var kv in by) { var q = new Mesh(); q.CombineMeshes(kv.Value.ToArray(), true, true); subs.Add(new CombineInstance { mesh = q, transform = Matrix4x4.identity }); mats.Add(kv.Key); }
      var all = new Mesh(); all.CombineMeshes(subs.ToArray(), false, false); while (g.childCount > 0) UnityEngine.Object.DestroyImmediate(g.GetChild(0).gameObject);
      g.gameObject.AddComponent<MeshFilter>().sharedMesh = all; g.gameObject.AddComponent<MeshRenderer>().sharedMaterials = mats.ToArray();
    }
    GameObject bodyT, bodyH, legT;
    void Template() {
      Material tunic = L(0xb8372c, 0.1f), steel = L(0xb9c0cc, 0.55f, 0.35f), bronze = L(0xd9a441, 0.55f, 0.3f), skin = L(0xe8b48c, 0.15f), crest = L(0xd23b2e, 0.1f), crestH = L(0xffd23a, 0.1f), shield = L(0xa82a22, 0.25f), wood = L(0x8a5a34, 0.1f), dark = L(0x231a1c, 0.6f), leather = L(0x6b4226, 0.15f);
      for (int k = 0; k < 2; k++) { var g = Stage.Group(k == 0 ? "soldier" : "hero"); var P = g.transform; Material cr = k == 0 ? crest : crestH;
        RB(new Vector3(0, 0.78f, 0), new Vector3(0.50f, 0.42f, 0.34f), 0.12f, steel, P); RB(new Vector3(0, 0.56f, 0), new Vector3(0.52f, 0.24f, 0.38f), 0.09f, tunic, P); RB(new Vector3(0, 0.62f, 0), new Vector3(0.53f, 0.07f, 0.37f), 0.03f, leather, P);
        foreach (float s in new[] { -1f, 1f }) { RB(new Vector3(0.29f * s, 0.92f, 0), new Vector3(0.22f, 0.18f, 0.28f), 0.08f, steel, P); RB(new Vector3(0.32f * s, 0.72f, -0.06f), new Vector3(0.15f, 0.32f, 0.17f), 0.07f, skin, P); S(P, 0.10f * s, 1.17f, -0.215f, 0.065f, 0.10f, 0.04f, dark); }
        S(P, 0, 1.17f, 0, 0.46f, 0.46f, 0.45f, skin); S(P, 0, 1.25f, 0.03f, 0.52f, 0.42f, 0.52f, bronze); RB(new Vector3(0, 1.24f, -0.20f), new Vector3(0.44f, 0.06f, 0.14f), 0.025f, bronze, P);
        for (int a = -3; a <= 3; a++) { var c = RB(new Vector3(0, 1.25f + 0.31f * Mathf.Cos(a * 0.33f), 0.03f + 0.31f * Mathf.Sin(a * 0.33f)), new Vector3(0.09f, 0.16f, 0.13f), 0.035f, cr, P); c.localRotation = Quaternion.Euler(a * 19, 0, 0); }
        RB(new Vector3(-0.30f, 0.64f, -0.27f), new Vector3(0.44f, 0.70f, 0.08f), 0.035f, shield, P); RB(new Vector3(-0.30f, 0.64f, -0.315f), new Vector3(0.06f, 0.62f, 0.03f), 0.012f, bronze, P); RB(new Vector3(-0.30f, 0.64f, -0.315f), new Vector3(0.38f, 0.06f, 0.03f), 0.012f, bronze, P); S(P, -0.30f, 0.64f, -0.32f, 0.17f, 0.17f, 0.12f, bronze);
        Stage.Rod(new Vector3(0.36f, 0.35f, -0.12f), new Vector3(0.36f, 1.95f, -0.12f), 0.022f, wood, P); RB(new Vector3(0.36f, 2.02f, -0.12f), new Vector3(0.07f, 0.20f, 0.03f), 0.012f, steel, P); Bake(P); if (k == 0) bodyT = g; else bodyH = g; g.SetActive(false); }
      legT = Stage.Group("leg"); RB(new Vector3(0, -0.20f, 0), new Vector3(0.17f, 0.44f, 0.19f), 0.07f, skin, legT.transform); RB(new Vector3(0, -0.43f, -0.05f), new Vector3(0.19f, 0.11f, 0.31f), 0.05f, leather, legT.transform); Bake(legT.transform); legT.SetActive(false);
    }
    Man[] men = new Man[N]; GameObject[] disc = new GameObject[N], idea = new GameObject[N], sq = new GameObject[9]; LineRenderer[] ray = new LineRenderer[N]; LineRenderer ringA, ringB, link; GameObject grid; Material gold, red, mint, bulbG, bulbM, bulbR, goldTop; Material[] plain, marked; LineRenderer box9; Vector2[] slot = new Vector2[N]; int[] order; int cand, near; long total; const float K = 0.62f;
    static Vector2Int Cell(Vector2 p) { return new Vector2Int(Mathf.FloorToInt((p.x - X0) / CELL), Mathf.FloorToInt((p.y - Z0) / CELL)); }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x9cc4dc); Template();
      Material grass = L(0x7f9a4e, 0.03f), grass2 = L(0x8ea65a, 0.03f), road = L(0xc2ab78, 0.03f), rock = L(0x9a948a, 0.05f), leaf = L(0x3f6b3a, 0.05f), leaf2 = L(0x547f3f, 0.05f), trunk = L(0x6b4a30, 0.05f);
      Stage.Box(new Vector3(0, -0.1f, 0), new Vector3(120, 0.1f, 120), grass); Stage.Box(new Vector3(0, -0.045f, 0), new Vector3(120, 0.05f, 9.6f), road);
      for (int i = 0; i < 60; i++) { var d = Stage.MeshObj(Stage.Disc(20), i % 3 == 0 ? road : grass2, null, "patch"); float z = (H(1, i, 2) < 0.6f ? 1 : -1) * (5.4f + 9 * H(1, i, 3)); d.transform.position = new Vector3(-20 + 40 * H(1, i, 1), -0.04f + 0.0004f * i, z); float r = 0.4f + 1.2f * H(1, i, 4); d.transform.localScale = new Vector3(r, 1, r * 0.7f); }
      for (int i = 0; i < 70; i++) S(null, -14 + 28 * H(2, i, 1), -0.02f, -4.6f + 9.2f * H(2, i, 2), 0.10f + 0.12f * H(2, i, 3), 0.05f, 0.08f + 0.08f * H(2, i, 4), rock);
      for (int i = 0; i < 26; i++) { float x = -17 + 34 * i / 25f + H(3, i, 1), z = 5.8f + 4.5f * H(3, i, 2), h = 1.7f + 1.3f * H(3, i, 3); Stage.Prim(PrimitiveType.Cylinder, new Vector3(x, 0.25f, z), new Vector3(0.16f, 0.3f, 0.16f), trunk); S(null, x, 0.35f + h * 0.5f, z, 0.85f, h, 0.85f, i % 2 == 0 ? leaf : leaf2); }
      gold = Stage.Flat(Stage.Hex(0xffd23a, 0.75f)); red = Stage.Flat(Stage.Hex(0xff5a4a, 0.75f)); mint = Stage.Flat(Stage.Hex(0x3fe0c0, 0.75f)); Material bulb = Stage.Glow(Stage.Hex(0xffd23a), 0.9f); bulbG = bulb; bulbM = Stage.Glow(Stage.Hex(0x2fe0bd), 0.8f); bulbR = Stage.Glow(Stage.Hex(0xff3b2a), 0.8f); plain = bodyT.GetComponent<MeshRenderer>().sharedMaterials; marked = bodyH.GetComponent<MeshRenderer>().sharedMaterials; goldTop = Stage.Flat(Stage.Hex(0xffd23a, 0.9f), true);
      for (int i = 0; i < N; i++) { int c = i % COL, r = i / COL; slot[i] = new Vector2((c - (COL - 1) / 2f) * GAP + 0.14f * (H(5, i, 1) - 0.5f), (r - (ROW - 1) / 2f) * GZ + 0.14f * (H(5, i, 2) - 0.5f));
        var m = new Man(); m.g = UnityEngine.Object.Instantiate(bodyT); m.g.SetActive(true); for (int k = 0; k < 2; k++) { var l = UnityEngine.Object.Instantiate(legT, m.g.transform); l.SetActive(true); l.transform.localPosition = new Vector3(0.13f * (k * 2 - 1), 0.49f, 0); m.leg[k] = l.transform; } men[i] = m;
        disc[i] = Stage.MeshObj(Stage.Disc(24), gold, null, "disc"); idea[i] = Stage.Ball(Vector3.zero, 0.105f, bulb); ray[i] = Stage.Line(Stage.Flat(Stage.Hex(0xff2f1e, 0.72f), true), 0.036f); }
      ringA = Stage.Line(Stage.Flat(Stage.Hex(0xff4a3a, 0.98f)), 0.055f); ringB = Stage.Line(Stage.Flat(Stage.Hex(0x12b896, 0.98f)), 0.055f); link = Stage.Line(Stage.Flat(Stage.Hex(0xffffff, 0.95f)), 0.04f); box9 = Stage.Line(Stage.Flat(Stage.Hex(0xffffff, 0.95f), true), 0.07f);
      grid = Stage.Group("grid"); for (int i = 0; i <= 10; i++) Stage.Box(new Vector3(X0 + i * CELL, 0.004f, 0), new Vector3(0.035f, 0.006f, 7 * CELL), Stage.Flat(Stage.Hex(0xffffff, 0.8f)), grid.transform); for (int i = 0; i <= 7; i++) Stage.Box(new Vector3(0, 0.004f, Z0 + i * CELL), new Vector3(10 * CELL, 0.006f, 0.035f), Stage.Flat(Stage.Hex(0xffffff, 0.8f)), grid.transform);
      var mc = Cell(slot[MID]); for (int i = 0; i < 9; i++) sq[i] = Stage.Box(new Vector3(X0 + (mc.x - 1 + i % 3 + 0.5f) * CELL, 0.0f, Z0 + (mc.y - 1 + i / 3 + 0.5f) * CELL), new Vector3(CELL, 0.004f, CELL), Stage.Flat(Stage.Hex(0x3fe0c0, 0.42f)));
      for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) if (i != j) { var d = Cell(slot[i]) - Cell(slot[j]); if (Mathf.Abs(d.x) <= 1 && Mathf.Abs(d.y) <= 1) { total++; if (i == MID) { cand++; if ((slot[i] - slot[j]).magnitude < CELL) near++; } } }
      order = new int[N]; for (int i = 0; i < N; i++) order[i] = i; Array.Sort(order, (a, b) => { float p = (slot[a] - slot[MID]).sqrMagnitude, q = (slot[b] - slot[MID]).sqrMagnitude; return p != q ? p.CompareTo(q) : a - b; });
    }
    static Vector3 Path(Vector2 s, float x, float amp) { float X = s.x + x; return new Vector3(X, 0, s.y + amp * Mathf.Sin(0.42f * X)); }
    static float Yaw(float x, float z) { return Mathf.Atan2(-x, -z) * Mathf.Rad2Deg; }
    void Put(int i, Vector3 p, float x, float amp, float phase, float swing) { var m = men[i]; m.g.transform.position = p + Vector3.up * 0.05f * swing * Mathf.Abs(Mathf.Sin(phase)); m.g.transform.rotation = Quaternion.Euler(0, Yaw(1, amp * 0.42f * Mathf.Cos(0.42f * (slot[i].x + x))), 0); m.g.transform.localScale = Vector3.one * K; for (int k = 0; k < 2; k++) m.leg[k].localRotation = Quaternion.Euler(34 * swing * Mathf.Sin(phase + k * Mathf.PI), 0, 0); }
    void Disc(int i, Material m, float r = 0.21f) { disc[i].SetActive(true); disc[i].GetComponent<Renderer>().sharedMaterial = m; Vector3 p = men[i].g.transform.position; disc[i].transform.position = new Vector3(p.x, 0.012f, p.z); disc[i].transform.localScale = new Vector3(r, 1, r); }
    void Idea(int i, int m = 0) { idea[i].SetActive(true); idea[i].GetComponent<Renderer>().sharedMaterial = m == 1 ? bulbM : m == 2 ? bulbR : bulbG; Vector3 p = men[i].g.transform.position; idea[i].transform.position = new Vector3(p.x, 1.22f, p.z); }
    static void Ring(LineRenderer l, Vector3 c, float r) { var a = new Vector3[33]; for (int i = 0; i < 33; i++) a[i] = c + new Vector3(Mathf.Cos(i * 6.2832f / 32) * r, 0.02f, Mathf.Sin(i * 6.2832f / 32) * r); Stage.SetLine(l, a); }
    const float V = 2.4f, AMP = 0.5f, PH = 7.4f;
    static float Off(float T) { return -4.9f + V * T; }
    static void Wide() { Stage.Look(new Vector3(0, 7.0f, -8.4f), new Vector3(0, 0.1f, -0.35f), 41); }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; float dur = s.frames / 60f; foreach (var d in disc) d.SetActive(false); foreach (var d in idea) d.SetActive(false); foreach (var d in sq) d.SetActive(false); foreach (var l in ray) l.positionCount = 0; ringA.positionCount = ringB.positionCount = link.positionCount = box9.positionCount = 0; grid.SetActive(false);
      int star = n == "D3" || n == "D4" ? MID : HERO; men[HERO].g.GetComponent<MeshRenderer>().sharedMaterials = star == HERO ? marked : plain; men[MID].g.GetComponent<MeshRenderer>().sharedMaterials = star == MID ? marked : plain; float cnt = 0, part = 0, sl = 0, frz = 0, tot = 0, fr = 0, on = 0;
      if (n == "D1") { Wide(); int k = Mathf.FloorToInt(t * 5 + 1e-3f); float T = k / 5f; for (int i = 0; i < N; i++) Put(i, Path(slot[i], Off(T), AMP), Off(T), AMP, T * PH, 1); cnt = k; if (k > 0 && k <= 4 && Mathf.FloorToInt((f - 2) / 60f * 5 + 1e-3f) < k) snd = "knock"; }
      if (n == "D2") { float cut = 0.60f * dur; part = t < cut ? 0 : 1; float T = part == 0 ? 1.0f + t * 0.25f : 0.35f + (t - cut); int k = Mathf.FloorToInt(T * 5 + 1e-3f); float w = Mathf.Clamp01(T * 5 - k), a = Off(k / 5f), b = Off((k + 1) / 5f), x = Mathf.Lerp(a, b, w); fr = w;
        for (int i = 0; i < N; i++) Put(i, Vector3.Lerp(Path(slot[i], a, AMP), Path(slot[i], b, AMP), w), x, AMP, (k + w) / 5f * PH, 1);
        if (part == 0) { Vector3 A = Path(slot[HERO], a, AMP), B = Path(slot[HERO], b, AMP), M = Vector3.Lerp(A, B, w); Stage.Look(M + new Vector3(0.1f, 2.0f, -3.0f), M + new Vector3(0.0f, 0.36f, 0.1f), 36); Ring(ringA, A, 0.20f); Ring(ringB, B, 0.20f); Stage.SetLine(link, new[] { A + new Vector3(0.2f, 0.02f, 0), B + new Vector3(-0.2f, 0.02f, 0) }, 2); Stage.Mark("mA", A + new Vector3(0, 0, -0.24f)); Stage.Mark("mB", B + new Vector3(0, 0, -0.24f)); Stage.Mark("mM", M + new Vector3(0, 1.0f, 0)); }
        else Wide(); int fc = Mathf.CeilToInt(cut * 60); if (f == fc || f == fc + 1) snd = "whoosh"; }
      if (n == "D3" || n == "D4") { Stage.Look(new Vector3(0, 11.2f, -6.2f), new Vector3(0, 0, n == "D3" ? -0.25f : -0.9f), 43); for (int i = 0; i < N; i++) { Put(i, Path(slot[i], 0, 0), 0, 0, 0, 0); men[i].g.transform.position += Vector3.up * 0.012f * Mathf.Sin(t * 3 + i); }
        Vector3 c = men[MID].g.transform.position + Vector3.up * 0.45f; Disc(MID, goldTop, 0.30f); if (n == "D4") Idea(MID); Stage.Mark("mM", c + Vector3.up * 0.75f);
        if (n == "D3") { int q = Mathf.RoundToInt((N - 1) * Stage.Ease(Stage.Seg(u, 0.30f, 0.58f))); for (int i = 1; i <= q; i++) Stage.SetLine(ray[i], new[] { c, men[order[i]].g.transform.position + Vector3.up * 0.45f }, 2); cnt = q; float z = Stage.Seg(u, 0.66f, 0.92f); int d = Mathf.RoundToInt((N - 1) * z); for (int i = 1; i <= d; i++) { Disc(order[i], red); Idea(order[i], 2); } tot = (float)(N - 1) * (1 + d); part = z > 0 ? 1 : 0; int f0 = Mathf.RoundToInt(0.30f * s.frames), f1 = Mathf.RoundToInt(0.66f * s.frames); if (f == f0 || f == f0 + 1) snd = "whoosh"; if (f == f1 || f == f1 + 1) snd = "drum"; }
        else { grid.SetActive(true); on = Stage.Seg(u, 0.10f, 0.20f); if (on > 0) { foreach (var d in sq) d.SetActive(true); var mc = Cell(slot[MID]); for (int i = 0; i < N; i++) { var d = Cell(slot[i]) - mc; if (i != MID && Mathf.Abs(d.x) <= 1 && Mathf.Abs(d.y) <= 1) { Disc(i, mint, 0.26f); Idea(i, 1); } } float bx = X0 + (mc.x - 1) * CELL, bz = Z0 + (mc.y - 1) * CELL, w3 = 3 * CELL; Stage.SetLine(box9, new[] { new Vector3(bx, 0.03f, bz), new Vector3(bx + w3, 0.03f, bz), new Vector3(bx + w3, 0.03f, bz + w3), new Vector3(bx, 0.03f, bz + w3), new Vector3(bx, 0.03f, bz) }); } cnt = cand; tot = total; int f0 = Mathf.RoundToInt(0.10f * s.frames); if (f == f0 || f == f0 + 1) snd = "whoosh"; } }
      if (n == "D5" || n == "D6") { Stage.Look(new Vector3(0, 7.6f, -8.6f), new Vector3(0, 0.0f, -1.75f), 43); float g = t * 6; int k = Mathf.FloorToInt(g + 1e-3f); bool one = n == "D5"; float run = g; if (one) { int ph = k % 12; if (ph >= 3 && ph <= 5) { run = k - ph + 3; frz = 1; } } float x = -1.1f + 4.4f * run / 60f, pz = run / 60f * 11f; for (int i = 0; i < N; i++) Put(i, Path(slot[i], x, 0), x, 0, pz + 0.5f * (i / COL), 1.1f);
        for (int i = 0; i < N; i++) if (one ? frz > 0 : i % COL == 11 - k % 12) { Disc(i, one ? red : gold); Idea(i); } sl = k; if (one && k % 12 == 3 && (f == Mathf.CeilToInt(k * 10f) || f == Mathf.CeilToInt(k * 10f) + 1)) snd = "hit"; if (!one && (f == 6 || f == 7)) snd = "whoosh"; }
      Stage.Val("cnt", cnt); Stage.Val("tot", tot); Stage.Val("part", part); Stage.Val("sl", sl); Stage.Val("frz", frz); Stage.Val("fr", fr); Stage.Val("on", on); Stage.Val("near", near); Stage.Txt("snd", snd);
    }
  }
}
