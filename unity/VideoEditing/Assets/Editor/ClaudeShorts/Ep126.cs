using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 126: one puff of smoke is a record in memory. D1 shows a 256-byte record of which a puff needs only 32 bytes, D2 lets a reader
  // walk between scattered records with a 64-byte window, D3 drops the unused cells and lines the rest up, D4 runs the same reader on
  // the packed line, D5 runs both at once, D6 shoots at a robot with a full record and one that was folded away. 256 and 32 bytes are
  // the sizes Wube published for Factorio; the reader, its speed, the order and the 40 records belong to this scene.
  public class Ep126 : IEpisode {
    const int N = 40, NX = 8, NZ = 5; const float PX = 1.46f, PZ = 1.55f, C = 0.122f, V = 7f, READ = 0.22f;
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
    // merges the parts under g into one mesh with one submesh per material
    static void Bake(Transform g) {
      var by = new Dictionary<Material, List<CombineInstance>>(); var inv = g.worldToLocalMatrix;
      foreach (var mf in g.GetComponentsInChildren<MeshFilter>()) { var m = mf.GetComponent<Renderer>().sharedMaterial; if (!by.ContainsKey(m)) by[m] = new List<CombineInstance>(); by[m].Add(new CombineInstance { mesh = mf.sharedMesh, transform = inv * mf.transform.localToWorldMatrix }); }
      var subs = new List<CombineInstance>(); var mats = new List<Material>(); foreach (var kv in by) { var q = new Mesh(); q.CombineMeshes(kv.Value.ToArray(), true, true); subs.Add(new CombineInstance { mesh = q, transform = Matrix4x4.identity }); mats.Add(kv.Key); }
      var all = new Mesh(); all.CombineMeshes(subs.ToArray(), false, false); while (g.childCount > 0) UnityEngine.Object.DestroyImmediate(g.GetChild(0).gameObject);
      g.gameObject.AddComponent<MeshFilter>().sharedMesh = all; g.gameObject.AddComponent<MeshRenderer>().sharedMaterials = mats.ToArray();
    }

    Material mint, grey, red, plate, white, done, cyan;
    GameObject stripT, restT, puffT, puffD;
    // cells of a record: gx = 0..7 groups of 32 bytes, gz = 0..7 four-byte cells; group 0 holds what a puff needs
    GameObject Cells(string name, int from, int to, Material m) {
      var g = Stage.Group(name); RB(new Vector3((from + to) * 0.5f * C, 0.02f, 0), new Vector3((to - from + 1) * C, 0.04f, 8 * C), 0.012f, plate, g.transform);
      for (int x = from; x <= to; x++) for (int z = 0; z < 8; z++) RB(new Vector3(x * C, 0.065f, (z - 3.5f) * C), new Vector3(C * 0.80f, 0.07f, C * 0.80f), 0.018f, m, g.transform);
      Bake(g.transform); g.SetActive(false); return g;
    }
    GameObject Puff(Material m) { var g = Stage.Group("puff"); var P = g.transform; S(P, 0, 0, 0, 0.62f, 0.54f, 0.54f, m); S(P, -0.30f, -0.05f, 0.02f, 0.44f, 0.38f, 0.42f, m); S(P, 0.31f, -0.04f, 0, 0.46f, 0.40f, 0.42f, m); S(P, 0.10f, 0.21f, 0.03f, 0.42f, 0.38f, 0.40f, m); S(P, -0.15f, 0.17f, -0.03f, 0.36f, 0.32f, 0.36f, m); Bake(P); g.SetActive(false); return g; }
    static GameObject New(GameObject t, Transform p) { var g = UnityEngine.Object.Instantiate(t, p); g.SetActive(true); return g; }

    class Field { public Transform root, bot, frame; public GameObject[] rest = new GameObject[N], strip = new GameObject[N], puffA = new GameObject[N], puffB = new GameObject[N]; public Vector3[] home = new Vector3[N]; public int[] order = new int[N]; public Transform[] wheel = new Transform[4]; }
    Field A, B;
    Field MakeField(string name) {
      var f = new Field { root = Stage.Group(name).transform }; var R = f.root;
      Stage.Box(new Vector3(0, -0.06f, 0), new Vector3(13.2f, 0.10f, 9.0f), floor, R);
      for (int i = 0; i <= 18; i++) Stage.Box(new Vector3(-6.6f + i * 13.2f / 18, -0.008f, 0), new Vector3(0.02f, 0.01f, 9.0f), lineM, R); for (int i = 0; i <= 12; i++) Stage.Box(new Vector3(0, -0.008f, -4.5f + i * 0.75f), new Vector3(13.2f, 0.01f, 0.02f), lineM, R);
      var key = new float[N]; for (int i = 0; i < N; i++) { f.home[i] = new Vector3((i % NX - (NX - 1) / 2f) * PX - 3.5f * C + (H(i, 1, 5) - 0.5f) * 0.30f, 0, (i / NX - (NZ - 1) / 2f) * PZ + (H(i, 2, 5) - 0.5f) * 0.28f - 0.15f); f.order[i] = i; key[i] = H(i, 3, 11); }
      // a chain that keeps jumping: next is the lowest key among the unvisited records at least 4.5 away, else the farthest one
      var used = new bool[N]; int now = 19; for (int k = 0; k < N; k++) { f.order[k] = now; used[now] = true; int best = -1, far = -1; float bk = 9, fd = -1; for (int i = 0; i < N; i++) if (!used[i]) { float dd = (f.home[i] - f.home[now]).magnitude; if (dd > fd) { fd = dd; far = i; } if (dd > 4.5f && dd < 7.5f && key[i] < bk) { bk = key[i]; best = i; } } now = best >= 0 ? best : far; }
      for (int i = 0; i < N; i++) { f.rest[i] = New(restT, R); f.strip[i] = New(stripT, R); f.puffA[i] = New(puffT, R); f.puffB[i] = New(puffD, R); }
      // reader robot, facing the camera
      var b = Stage.Group("reader", R).transform; f.bot = b; Material shell = L(0xf2f4f8, 0.45f), blue = L(0x3f7fe0, 0.4f), dark = L(0x1a2230, 0.6f), eye = Stage.Glow(Stage.Hex(0x4ff0ff), 1.4f);
      RB(new Vector3(0, 0.42f, 0), new Vector3(0.52f, 0.40f, 0.40f), 0.12f, blue, b); RB(new Vector3(0, 0.86f, 0), new Vector3(0.66f, 0.48f, 0.48f), 0.16f, shell, b); RB(new Vector3(0, 0.86f, -0.225f), new Vector3(0.50f, 0.30f, 0.06f), 0.03f, dark, b);
      foreach (float s in new[] { -1f, 1f }) { S(b, 0.11f * s, 0.88f, -0.258f, 0.10f, 0.13f, 0.04f, eye); RB(new Vector3(0.25f * s, 0.15f, 0), new Vector3(0.16f, 0.28f, 0.44f), 0.07f, dark, b); RB(new Vector3(0.31f * s, 0.46f, -0.10f), new Vector3(0.12f, 0.12f, 0.34f), 0.05f, shell, b); }
      Stage.Rod(new Vector3(0, 1.08f, 0), new Vector3(0, 1.28f, 0), 0.02f, dark, b); S(b, 0, 1.31f, 0, 0.11f, 0.11f, 0.11f, eye);
      // the 64-byte window: two groups of eight cells
      var w = Stage.Group("window", R).transform; f.frame = w; float hx = C, hz = 4 * C; foreach (float s in new[] { -1f, 1f }) { Stage.Box(new Vector3(hx * s * 1.08f, 0.14f, 0), new Vector3(0.05f, 0.07f, 2 * hz + 0.09f), cyan, w); Stage.Box(new Vector3(0, 0.14f, hz * s * 1.04f), new Vector3(2 * hx * 1.08f, 0.07f, 0.05f), cyan, w); }
      return f;
    }
    static Vector3 Packed(int k) { return new Vector3((k - (N - 1) / 2f) * C, 0, -0.1f); }
    // pose of the reader after t seconds; returns finished reads, k is the current stop, d the distance walked
    static int Walk(Field f, bool pack, float t, out Vector3 p, out bool reading, out float d, out int cur) {
      int stops = pack ? N / 2 : N; Vector3 at = Stop(f, pack, 0); d = 0; cur = 0; reading = true; p = at;
      for (int k = 0; k < stops; k++) { var q = Stop(f, pack, k); float go = k == 0 ? 0 : (q - at).magnitude / V; cur = k;
        if (t < go) { float e = Stage.Ease(t / go); p = Vector3.Lerp(at, q, e); d += (q - at).magnitude * e; reading = false; return k; } d += (q - at).magnitude; t -= go; at = q; p = q; if (t < READ) { reading = true; return k; } t -= READ; }
      reading = false; return stops; }
    static Vector3 Stop(Field f, bool pack, int k) { return pack ? Packed(2 * k) + new Vector3(C * 0.5f, 0, 0) : f.home[f.order[k]] + new Vector3(C * 0.5f, 0, 0); }
    // fold 0 = full record, 1 = only the needed cells; line 0 = at its own place, 1 = in the packed row
    void Pose(Field f, bool pack, float t, float fold, float line, bool reader, float time, out int reads, out int puffs, out float dist, out Vector3 bp) {
      bool rd; int cur; reads = Walk(f, pack, t, out bp, out rd, out dist, out cur); if (!reader) reads = 0; puffs = pack ? reads * 2 : reads;
      f.bot.gameObject.SetActive(reader); f.frame.gameObject.SetActive(reader && rd); f.bot.localPosition = bp + new Vector3(0, 0.03f * Mathf.Abs(Mathf.Sin(time * 14)) * (rd ? 0 : 1), 0.86f); f.bot.localRotation = Quaternion.Euler(rd ? 9 : 0, 0, 0); f.frame.localPosition = bp;
      for (int k = 0; k < N; k++) { int i = f.order[k]; float g = Stage.Seg(fold, 0.30f * k / N, 0.30f * k / N + 0.7f), l = Stage.Ease(Stage.Seg(line, 0.5f * k / N, 0.5f * k / N + 0.5f)); Vector3 home = f.home[i], at = Vector3.Lerp(home, Packed(k), l); at.y += Mathf.Sin(l * Mathf.PI) * 1.1f;
        f.strip[i].transform.localPosition = at; f.rest[i].SetActive(g < 0.999f); f.rest[i].transform.localPosition = home + new Vector3(g * 0.25f, -g * g * 0.35f, 0); f.rest[i].transform.localScale = Vector3.one * Mathf.Max(0.001f, 1 - Stage.Ease(Stage.Seg(g, 0.35f, 1))); f.rest[i].GetComponent<MeshRenderer>().sharedMaterials = g > 0.001f ? restRed : restPlain;
        bool ok = k < puffs; float pop = 0; if (ok && reader) pop = Mathf.Clamp01(1 - (t - DoneAt(f, pack, k)) / 0.35f); float sz = Mathf.Lerp(0.44f, 0.20f, l) * (1 + 0.5f * pop); Vector3 pp = at + new Vector3(Mathf.Lerp(3.5f * C, 0, Mathf.Max(l, Stage.Ease(g))), Mathf.Lerp(0.46f, 0.30f, l) + 0.10f * pop, Mathf.Lerp(-0.05f, (k % 2 == 0 ? -0.30f : 0.10f), l));
        var on = ok ? f.puffB[i] : f.puffA[i]; f.puffA[i].SetActive(!ok); f.puffB[i].SetActive(ok); on.transform.localPosition = pp; on.transform.localScale = Vector3.one * sz; }
    }
    static float DoneAt(Field f, bool pack, int k) { int s = pack ? k / 2 : k; float t = 0; for (int q = 0; q <= s; q++) { if (q > 0) t += (Stop(f, pack, q) - Stop(f, pack, q - 1)).magnitude / V; t += READ; } return t; }

    Material floor, lineM; Material[] restPlain, restRed; Transform plant, duel, bigStrip, bigRest, hero; List<Transform> puffs = new List<Transform>(); Transform[] bots = new Transform[2], shot = new Transform[2], guns = new Transform[2]; Transform burst; Transform[] prop = new Transform[8]; GameObject duelRest, duelStripA, duelStripB;
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x1b2638); mint = L(0x2fe0bd, 0.35f); grey = L(0x8b95aa, 0.25f); red = L(0xf0604f, 0.3f); plate = L(0x22304a, 0.4f); white = L(0xf4f6fb, 0.05f); done = L(0x5ff0cf, 0.1f); cyan = Stage.Glow(Stage.Hex(0xffd23a), 1.2f); floor = L(0x2b3a57, 0.25f); lineM = L(0x3a4c70, 0.1f);
      stripT = Cells("strip", 0, 0, mint); restT = Cells("rest", 1, 7, grey); restPlain = restT.GetComponent<MeshRenderer>().sharedMaterials; restRed = (Material[])restPlain.Clone(); for (int i = 0; i < restRed.Length; i++) if (restRed[i] == grey) restRed[i] = red; puffT = Puff(white); puffD = Puff(done);
      A = MakeField("fieldA"); B = MakeField("fieldB");
      // the plant: ground, three brick stacks with their puffs, and one record standing beside them
      plant = Stage.Group("plant").transform; Material sand = L(0xc9995a, 0.05f), brick = L(0xa8553c, 0.1f), band = L(0xe9e2d2, 0.15f), steel = L(0x5d6879, 0.5f, 0.3f), sky = Stage.Flat(Stage.Hex(0x8cc4e8)), hill = Stage.Flat(Stage.Hex(0xa9d2ea));
      Stage.Box(new Vector3(0, 4, 9), new Vector3(40, 24, 0.1f), sky, plant); for (int i = 0; i < 6; i++) Stage.Prim(PrimitiveType.Sphere, new Vector3(-10 + i * 4.2f, 0, 8.4f), new Vector3(6, 3 + 1.6f * H(i, 5, 2), 0.1f), hill, plant);
      Stage.Box(new Vector3(0, -0.1f, 3), new Vector3(40, 0.2f, 14), sand, plant);
      for (int j = 0; j < 3; j++) { float x = -3.5f + j * 1.35f, z = 0.6f * (j % 2), h = 1.9f + 0.35f * ((j + 1) % 2); RB(new Vector3(x, 0.45f, z), new Vector3(1.05f, 0.9f, 1.0f), 0.08f, steel, plant); for (int q = 0; q < 6; q++) { float y = 0.9f + q * (h - 0.9f) / 6, r = 0.36f - 0.02f * q; Stage.Prim(PrimitiveType.Cylinder, new Vector3(x, y + (h - 0.9f) / 12, z), new Vector3(2 * r, (h - 0.9f) / 12, 2 * r), q % 3 == 2 ? band : brick, plant); } Stage.Prim(PrimitiveType.Cylinder, new Vector3(x, h, z), new Vector3(0.62f, 0.05f, 0.62f), band, plant);
        for (int k = 0; k < 9; k++) { var p = New(puffT, plant).transform; p.name = j + "," + k + "," + h.ToString("F3", System.Globalization.CultureInfo.InvariantCulture); puffs.Add(p); } }
      hero = New(puffT, plant).transform; bigStrip = New(stripT, plant).transform; bigRest = New(restT, plant).transform;
      // two delivery robots over two identical cannons
      duel = Stage.Group("duel").transform; Stage.Box(new Vector3(0, 4, 9), new Vector3(40, 24, 0.1f), sky, duel); Stage.Box(new Vector3(0, -0.1f, 3), new Vector3(40, 0.2f, 14), sand, duel); Material orange = L(0xf09a2e, 0.35f), dk = L(0x232c3a, 0.55f), eye = Stage.Glow(Stage.Hex(0x4ff0ff), 1.4f), blade = Stage.Flat(Stage.Hex(0xe8eef8, 0.55f)), ball = L(0x20242c, 0.6f, 0.4f);
      for (int s = 0; s < 2; s++) { var b = Stage.Group("bot" + s, duel).transform; bots[s] = b; RB(Vector3.zero, new Vector3(0.95f, 0.62f, 0.66f), 0.2f, orange, b); RB(new Vector3(0, 0.02f, -0.31f), new Vector3(0.62f, 0.30f, 0.08f), 0.035f, dk, b); foreach (float e in new[] { -1f, 1f }) { S(b, 0.15f * e, 0.03f, -0.355f, 0.12f, 0.15f, 0.04f, eye); Stage.Rod(new Vector3(0.36f * e, 0.22f, 0), new Vector3(0.78f * e, 0.42f, 0), 0.045f, dk, b); var r = Stage.Prim(PrimitiveType.Cylinder, new Vector3(0.78f * e, 0.47f, 0), new Vector3(0.78f, 0.012f, 0.78f), blade, b).transform; var bar = RB(new Vector3(0.78f * e, 0.49f, 0), new Vector3(0.76f, 0.03f, 0.08f), 0.012f, dk, b); prop[s * 4 + (e > 0 ? 1 : 0)] = bar; }
        RB(new Vector3(0, -0.48f, 0), new Vector3(0.42f, 0.34f, 0.40f), 0.05f, L(0xb98550, 0.1f), b);
        var g = Stage.Group("gun" + s, duel).transform; guns[s] = g; RB(new Vector3(0, 0.25f, 0), new Vector3(1.0f, 0.5f, 0.9f), 0.12f, dk, g); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 0.85f, 0), new Vector3(0.46f, 0.45f, 0.46f), steel, g); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 1.28f, 0), new Vector3(0.54f, 0.06f, 0.54f), dk, g); shot[s] = Stage.Ball(Vector3.zero, 0.17f, ball, duel).transform; }
      burst = Stage.Group("burst", duel).transform; var fire = Stage.Glow(Stage.Hex(0xffc93a), 1.3f); for (int i = 0; i < 9; i++) { float a = i * 40 * Mathf.Deg2Rad; RB(new Vector3(Mathf.Cos(a) * 0.42f, Mathf.Sin(a) * 0.42f, 0), new Vector3(0.36f, 0.10f, 0.05f), 0.02f, fire, burst).localRotation = Quaternion.Euler(0, 0, i * 40); }
      duelRest = New(restT, duel); duelStripA = New(stripT, duel); duelStripB = New(stripT, duel);
    }
    int lastRd, lastHit, hitN; float lastU;
    static void Show(Transform t, bool on) { if (t.gameObject.activeSelf != on) t.gameObject.SetActive(on); }
    static void Place(Transform t, Vector3 p, float s = 1) { t.localPosition = p; t.localScale = Vector3.one * s; }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name; Show(plant, n == "D1"); Show(duel, n == "D6"); Show(A.root, n == "D2" || n == "D3" || n == "D4" || n == "D5"); Show(B.root, n == "D5"); int rd = 0, pf = 0; float ds = 0; Vector3 bp = Vector3.zero;
      if (n == "D1") {
        foreach (var p in puffs) { var q = p.name.Split(','); int j = int.Parse(q[0]), k = int.Parse(q[1]); float h = float.Parse(q[2], System.Globalization.CultureInfo.InvariantCulture), a = Mathf.Repeat(t * 0.30f + k / 9f + j * 0.037f, 1); float x = -3.5f + j * 1.35f + 0.55f * a * a + 0.10f * Mathf.Sin(a * 9 + k * 2 + j), sz = Mathf.Lerp(0.45f, 1.15f, a) * (1 - Stage.Seg(a, 0.82f, 1)) * Stage.Seg(a, 0, 0.06f); Place(p, new Vector3(x, h + 0.05f + 3.4f * a, 0.6f * (j % 2) + 0.35f), Mathf.Max(0.001f, sz)); p.localRotation = Quaternion.Euler(0, 0, a * 40 + k * 50); }
        float ha = 0.12f + 0.10f * t / 5.5f; var hp = new Vector3(-0.72f + 0.12f * Mathf.Sin(t * 1.1f), 2.55f + 5.5f * (ha - 0.12f), -0.5f); Place(hero, hp, 0.95f); float g = Stage.Ease(Stage.Seg(u, 0.06f, 0.24f)); const float K = 3.0f; var rot = Quaternion.Euler(-90, 0, 0); var c = Vector3.Lerp(hp, new Vector3(1.72f, 3.05f, -0.8f), g); float sc = Mathf.Lerp(0.02f, K, g); var off = new Vector3(-3.5f * C * sc, 0, 0);
        foreach (var b in new[] { bigStrip, bigRest }) { b.localRotation = rot; Place(b, c + off, sc); Show(b, g > 0.01f); } bool split = u > 0.56f; float mv = 0.34f * Stage.Ease(Stage.Seg(u, 0.56f, 0.70f)); bigStrip.localPosition += new Vector3(-mv * 0.5f, 0, -0.05f); bigRest.localPosition += new Vector3(mv * 0.5f, 0, 0); bigRest.GetComponent<MeshRenderer>().sharedMaterials = split ? restRed : restPlain;
        Stage.Look(new Vector3(-0.25f, 3.0f, -10.4f), new Vector3(-0.25f, 2.75f, 0), 40); Stage.Mark("mH", hp + new Vector3(0, 0, -0.3f)); Stage.Mark("mC", c + new Vector3(0, 4 * C * sc + 0.1f, 0)); Stage.Mark("mN", bigStrip.localPosition + new Vector3(0, -4 * C * sc, 0)); Stage.Mark("mR", bigRest.localPosition + new Vector3(4 * C * sc, -4 * C * sc, 0)); Stage.Val("g", g); Stage.Val("split", split ? 1 : 0); }
      if (n == "D2" || n == "D3" || n == "D4") { A.root.localPosition = Vector3.zero; A.root.localScale = Vector3.one;
        if (n == "D2") Pose(A, false, t, 0, 0, true, t, out rd, out pf, out ds, out bp); else if (n == "D3") Pose(A, true, 0, Stage.Seg(u, 0.05f, 0.42f), Stage.Seg(u, 0.46f, 0.88f), false, t, out rd, out pf, out ds, out bp); else Pose(A, true, Mathf.Max(0, t - 0.25f), 1, 1, true, t, out rd, out pf, out ds, out bp);
        float z = n == "D2" ? 0 : n == "D3" ? Stage.Ease(Stage.Seg(u, 0.52f, 0.95f)) : 1; Stage.Look(Vector3.Lerp(new Vector3(0, 12.7f, -7.7f), new Vector3(0, 6.1f, -4.8f), z), Vector3.Lerp(new Vector3(0, 0, -0.45f), new Vector3(0, 0, 0.05f), z), 40);
        Stage.Mark("mB", bp + new Vector3(0, 1.4f, 0.86f)); Stage.Mark("mF", bp + new Vector3(0, 0, -4 * C - 0.1f)); }
      if (n == "D5") { const float q = 0.60f; A.root.localPosition = new Vector3(-4.1f, 0, 0); B.root.localPosition = new Vector3(4.1f, 0, 0); A.root.localScale = B.root.localScale = Vector3.one * q; Pose(A, false, t, 0, 0, true, t, out rd, out pf, out ds, out bp); int r2, p2; float d2; Vector3 b2; Pose(B, true, t, 1, 1, true, t, out r2, out p2, out d2, out b2); Stage.Val("p2", p2); Stage.Val("r2", r2); Stage.Look(new Vector3(0, 17.6f, -6.6f), new Vector3(0, 0, -2.75f), 40); Stage.Mark("mL", new Vector3(-4.1f, 0, 2.8f)); Stage.Mark("mQ", new Vector3(4.1f, 0, 2.8f)); }
      if (n == "D6") { const float T = 1.0f; float c = Mathf.Repeat(t + 0.55f, T) / T; int k = Mathf.FloorToInt((t + 0.55f) / T); Vector3[] at = { new Vector3(-2.35f, 3.35f, 0), new Vector3(2.35f, 3.35f, 0) }; float y0 = 1.35f, yh = 2.85f, fly = 0.42f; int hits = 0; bool hit = c > fly * (yh - y0) / (6.6f - y0);
        for (int i = 0; i < 2; i++) { float yy = y0 + (6.6f - y0) * (c / fly); float x = at[i].x; guns[i].localPosition = new Vector3(x, 0, 0); bool vis = i == 0 ? !hit : c < fly; Show(shot[i], vis && k >= 0); shot[i].localPosition = new Vector3(x, yy, -0.05f); float since = (c * T) - fly * (yh - y0) / (6.6f - y0) * T; float sh = i == 0 && since > 0 ? Mathf.Exp(-since * 6) : 0; bots[i].localPosition = at[i] + new Vector3(0.10f * Mathf.Sin(t * 60) * sh, 0.10f * Mathf.Sin(t * 2.2f + i) * (1 - sh) + 0.35f * sh, 0); bots[i].localRotation = Quaternion.Euler(0, 0, 16 * Mathf.Sin(t * 34) * sh); for (int e = 0; e < 2; e++) prop[i * 4 + e].localRotation = Quaternion.Euler(0, t * 1900 * (e == 0 ? 1 : -1), 0); if (i == 0) { hits = Mathf.Max(0, hit ? k + 1 : k); Show(burst, since > 0 && since < 0.22f); Place(burst, new Vector3(x, yh, -0.7f), 0.7f + 2.2f * Mathf.Max(0, since)); } }
        const float K = 1.45f; var rot = Quaternion.Euler(-90, 0, 0); var ca = new Vector3(-2.35f - 3.5f * C * K, 5.15f, -0.2f); foreach (var g in new[] { duelRest, duelStripA }) { g.transform.localRotation = rot; Place(g.transform, ca, K); } duelStripB.transform.localRotation = rot; Place(duelStripB.transform, new Vector3(2.35f, 5.15f, -0.2f), K);
        Stage.Look(new Vector3(0, 3.4f, -11.6f), new Vector3(0, 3.0f, 0), 38); Stage.Val("hits", hits); hitN = hits; Stage.Mark("mL", at[0] + new Vector3(0, -0.9f, 0)); Stage.Mark("mQ", at[1] + new Vector3(0, -0.9f, 0)); }
      Stage.Val("rd", rd); Stage.Val("pf", pf); Stage.Val("ds", ds);
      // sounds: a tap for every finished read (every second one on the fast row), a sweep when something opens or slides, a thump for every shot that lands
      int hv = n == "D6" ? hitN : 0; if (f == 0) { lastRd = rd; lastHit = hv; lastU = 0; } string snd = ""; Func<float, bool> at2 = q => lastU < q && u >= q;
      if (n == "D1") snd = at2(0.06f) ? "whoosh" : at2(0.56f) ? "knock" : ""; if (n == "D2" && rd > lastRd) snd = "knock"; if (n == "D4" && rd > lastRd && rd % 2 == 0) snd = "knock"; if (n == "D3") snd = at2(0.08f) || at2(0.47f) ? "whoosh" : at2(0.88f) ? "knock" : ""; if (n == "D6" && hv > lastHit) snd = "hit";
      lastRd = rd; lastHit = hv; lastU = u; Stage.Txt("snd", snd);
    }
  }
}
