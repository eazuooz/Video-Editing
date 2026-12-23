// 185 · One number (seed) -> a repeatable list of numbers -> cell heights -> an island. Same seed, same island.
// Taking numbers in visiting order breaks that promise with two islands; mixing the seed with the cell position keeps it.
// Self-authored teaching model: the formula and the island rules are ours, not the generator of any commercial game.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep185 : IEpisode {
    const float BH = 0.7f; const int SEED = 19; const int N1 = 11, N2 = 9;
    // ---------- numbers ----------
    static int[] Seq(int seed, int n) { var o = new int[n]; int x = seed; for (int i = 0; i < n; i++) { x = (x * 421 + 277) % 1000; o[i] = x; } return o; }
    static int Hash(int seed, int isl, int x, int z) {
      unchecked { uint n = (uint)seed * 374761393u + (uint)(x + isl * 64) * 668265263u + (uint)z * 1442695041u; n = (n ^ (n >> 13)) * 1274126177u; n = (n ^ (n >> 15)) * 2246822519u; return (int)((n ^ (n >> 16)) % 1000u); }
    }
    static float[,] Blur(float[,] a) {
      int n = a.GetLength(0); var o = new float[n, n];
      for (int z = 0; z < n; z++) for (int x = 0; x < n; x++) { float s = 0; for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) s += a[Mathf.Clamp(z + i, 0, n - 1), Mathf.Clamp(x + j, 0, n - 1)]; o[z, x] = s / 9; }
      return o;
    }
    class Land { public int n; public float[,] raw; public float[,] soft; public int[,] h; public bool[,] tree; }
    static Land Make(int[] v, int off, int n) {
      var l = new Land { n = n, raw = new float[n, n], h = new int[n, n], tree = new bool[n, n] };
      for (int i = 0; i < n * n; i++) l.raw[i / n, i % n] = v[off + i] / 999f;
      l.soft = Blur(Blur(l.raw));
      for (int z = 0; z < n; z++) for (int x = 0; x < n; x++) {
        float b = Mathf.Clamp(0.5f + (l.soft[z, x] - 0.5f) * 2.6f, 0, 1.1f); l.soft[z, x] = b;
        float dx = x - (n - 1) / 2f, dz = z - (n - 1) / 2f, r = Mathf.Sqrt(dx * dx + dz * dz) / (n / 2f), t = Mathf.Clamp01((r - 0.35f) / 0.7f), f = 1 - t * t * (3 - 2 * t);
        l.h[z, x] = Mathf.Clamp(Mathf.FloorToInt(1 + b * f * 7.2f + 0.5f), 2, 7); l.tree[z, x] = l.raw[z, x] >= 0.72f && l.h[z, x] >= 4 && l.h[z, x] <= 5;
      }
      return l;
    }
    static Land FromPlace(int seed, int isl, int n) { var v = new int[n * n]; for (int i = 0; i < v.Length; i++) v[i] = Hash(seed, isl, i % n, i / n); return Make(v, 0, n); }
    static int Diff(Land a, Land b) { int d = 0; for (int z = 0; z < a.n; z++) for (int x = 0; x < a.n; x++) if (a.h[z, x] != b.h[z, x]) d++; return d; }

    // ---------- one island model ----------
    static Material water, sand, grass, grass2, stone, snow, dirt, deep, tile, red, gold, goldDim, plinth;
    class Isle {
      public GameObject root; public int n; Transform[,] top, body, cap, blank; MeshRenderer[,] topR, bodyR; GameObject[,] tree;
      public Isle(string name, int n, Vector3 at, Transform parent) {
        this.n = n; root = Stage.Group(name, parent); root.transform.position = at;
        Stage.Box(new Vector3(0, -0.36f, 0), new Vector3(n + 0.5f, 0.7f, n + 0.5f), plinth, root.transform);
        top = new Transform[n, n]; body = new Transform[n, n]; cap = new Transform[n, n]; blank = new Transform[n, n]; topR = new MeshRenderer[n, n]; bodyR = new MeshRenderer[n, n]; tree = new GameObject[n, n];
        for (int z = 0; z < n; z++) for (int x = 0; x < n; x++) {
          var p = At(z, x, 0);
          top[z, x] = Stage.Box(p, Vector3.one, grass, root.transform).transform; body[z, x] = Stage.Box(p, Vector3.one, dirt, root.transform).transform; cap[z, x] = Stage.Box(p, Vector3.one, red, root.transform).transform;
          blank[z, x] = Stage.Box(p + new Vector3(0, 0.05f, 0), new Vector3(0.93f, 0.1f, 0.93f), tile, root.transform).transform; topR[z, x] = top[z, x].GetComponent<MeshRenderer>(); bodyR[z, x] = body[z, x].GetComponent<MeshRenderer>();
        }
      }
      public Vector3 At(int z, int x, float y) { return new Vector3(x - (n - 1) / 2f, y, z - (n - 1) / 2f); }
      public Vector3 World(int z, int x, float y) { return root.transform.position + At(z, x, y); }
      public static float Y(float h) { return h <= 2.001f ? 2 * BH - 0.18f : h * BH; }
      static Material Top(int h) { return h <= 1 ? deep : h == 2 ? water : h == 3 ? sand : h == 4 ? grass : h == 5 ? grass2 : h == 6 ? stone : snow; }
      static Material Body(int h) { return h <= 2 ? deep : h == 3 ? sand : h <= 5 ? dirt : stone; }
      // y: surface height in world units, k: 0 blank .. 1 finished, mat height decides the colour
      public void Cell(int z, int x, float y, float k, int look, bool hasTree, bool capOn) {
        bool on = k > 0.001f; blank[z, x].gameObject.SetActive(!on); top[z, x].gameObject.SetActive(on); body[z, x].gameObject.SetActive(on); cap[z, x].gameObject.SetActive(on && capOn);
        if (on) {
          float s = Stage.Ease(k), yy = Mathf.Max(0.12f, y * s), th = Mathf.Min(BH * 0.5f, yy * 0.6f), g = look <= 2 ? 1.0f : 0.965f;
          top[z, x].localPosition = At(z, x, yy - th / 2); top[z, x].localScale = new Vector3(g, th, g); body[z, x].localPosition = At(z, x, (yy - th) / 2); body[z, x].localScale = new Vector3(g, yy - th, g);
          topR[z, x].sharedMaterial = Top(look); bodyR[z, x].sharedMaterial = Body(look); if (capOn) { cap[z, x].localPosition = At(z, x, yy + 0.05f); cap[z, x].localScale = new Vector3(0.82f, 0.1f, 0.82f); }
        }
        bool tr = on && hasTree && k > 0.6f; if (tr && tree[z, x] == null) { tree[z, x] = Stage.Place("TreeCube_1_1.fbx", World(z, x, 0), 1.9f, (z * 37 + x * 71) % 360, root.transform); tree[z, x].name = "tree"; treeScale = tree[z, x].transform.localScale.x; }
        if (tree[z, x] != null) { tree[z, x].SetActive(tr); if (tr) { float q = Stage.Ease((k - 0.6f) / 0.4f); tree[z, x].transform.localScale = Vector3.one * treeScale * Mathf.Max(0.01f, q); var p = tree[z, x].transform.position; tree[z, x].transform.position = new Vector3(p.x, root.transform.position.y + y - 0.02f, p.z); } }
      }
      float treeScale = 1;
      public delegate float Reveal(int index);
      public void Show(Land l, Reveal reveal, Land other = null) {
        for (int z = 0; z < n; z++) for (int x = 0; x < n; x++) Cell(z, x, Y(l.h[z, x]), reveal(z * n + x), l.h[z, x], l.tree[z, x], other != null && other.h[z, x] != l.h[z, x]);
      }
      public float TopY(Land l, int z, int x) { return Y(l.h[z, x]); }
    }
    static Isle.Reveal Wave(float p, int count, float soft = 14) { return i => Mathf.Clamp01((p * (count + soft) - i) / soft); }

    // ---------- cast ----------
    GameObject gSingle, gPair, gWorlds, gMachine, seedBlock; Isle one, back, front; Isle[] mine = new Isle[2], pal = new Isle[2];
    class Boat { public GameObject root, hero; } Boat boatA, boatB; AnimationClip idle; GameObject gear; GameObject[] rowA = new GameObject[7], rowB = new GameObject[7]; GameObject ghost; GameObject[] pins = new GameObject[4];
    Land l19, l20, l19b, left1, left2, seqFirst, seqSecond, posL, posR; int[] nums;
    GameObject Cube(Transform p, float s, Material m) {
      var g = Stage.Group("number", p); Stage.Box(Vector3.zero, new Vector3(s, s, s), m, g.transform); Stage.Box(new Vector3(0, 0, -s * 0.46f), new Vector3(s * 0.84f, s * 0.84f, s * 0.12f), ink, g.transform); return g;
    }
    Material ink;
    Boat MakeBoat(string hero, Transform p, int flag) {
      var b = new Boat { root = Stage.Group("boat", p) }; var wood = Stage.Lit(Stage.Hex(0x9a6a3c)); var wood2 = Stage.Lit(Stage.Hex(0x7a5130));
      for (int i = 0; i < 4; i++) Stage.Box(new Vector3(0, 0, -0.6f + i * 0.4f), new Vector3(2.0f, 0.22f, 0.36f), i % 2 == 0 ? wood : wood2, b.root.transform);
      Stage.Box(new Vector3(-0.8f, -0.12f, 0), new Vector3(0.18f, 0.16f, 1.6f), wood2, b.root.transform); Stage.Box(new Vector3(0.8f, -0.12f, 0), new Vector3(0.18f, 0.16f, 1.6f), wood2, b.root.transform);
      Stage.Box(new Vector3(0.82f, 1.3f, 0.5f), new Vector3(0.08f, 2.6f, 0.08f), wood2, b.root.transform); Stage.Box(new Vector3(0.36f, 2.25f, 0.5f), new Vector3(0.9f, 0.62f, 0.06f), Stage.Glow(Stage.Hex(flag), 0.3f), b.root.transform);
      b.hero = Stage.Place(hero, Vector3.zero, 2.5f, 90, b.root.transform); return b;
    }
    void Put(Boat b, Vector3 at, float yaw, float t) {
      b.root.transform.position = at + new Vector3(0, Mathf.Sin(t * 2.4f) * 0.04f, 0); idle.SampleAnimation(b.hero, t % (idle.length - 0.02f)); b.hero.transform.rotation = Quaternion.Euler(0, yaw, 0);
      var bb = Stage.BoundsOf(b.hero); b.hero.transform.position += b.root.transform.position + new Vector3(0, 0.11f, 0) - new Vector3(bb.center.x, bb.min.y, bb.center.z);
    }
    static readonly Vector3 WA = new Vector3(0, 0, 7.6f), WB = new Vector3(0, 0, -7.6f);
    public void Build() {
      Stage.sun.transform.rotation = Quaternion.Euler(50, -38, 0); Stage.sun.intensity = 1.3f;
      water = Stage.Lit(Stage.Hex(0x3f93dc), 0.55f); deep = Stage.Lit(Stage.Hex(0x3585cc), 0.55f); sand = Stage.Lit(Stage.Hex(0xeed79b)); grass = Stage.Lit(Stage.Hex(0x7cc257)); grass2 = Stage.Lit(Stage.Hex(0x58a445)); stone = Stage.Lit(Stage.Hex(0x9aa3ae)); snow = Stage.Lit(Stage.Hex(0xf7fafc));
      dirt = Stage.Lit(Stage.Hex(0x8b6242)); tile = Stage.Lit(Stage.Hex(0x31476b)); plinth = Stage.Lit(Stage.Hex(0x223452)); red = Stage.Flat(Stage.Hex(0xf0342a)); gold = Stage.Glow(Stage.Hex(0xffc93d), 0.35f); goldDim = Stage.Lit(Stage.Hex(0xd59a2a)); ink = Stage.Lit(Stage.Hex(0x14233c), 0.1f);
      idle = Stage.Clip(Stage.Find("Idle_A.fbx")); nums = Seq(SEED, 162);
      l19 = Make(nums, 0, N1); l19b = Make(Seq(SEED, 121), 0, N1); l20 = Make(Seq(SEED + 1, 121), 0, N1);
      seqFirst = Make(nums, 0, N2); seqSecond = Make(nums, 81, N2); posL = FromPlace(SEED, 0, N2); posR = FromPlace(SEED, 1, N2);
      gSingle = Stage.Group("single"); one = new Isle("isle", N1, Vector3.zero, gSingle.transform); seedBlock = Cube(gSingle.transform, 1.9f, gold);
      gPair = Stage.Group("pair"); back = new Isle("back", N1, new Vector3(6.1f, 0, 6.1f), gPair.transform); front = new Isle("front", N1, new Vector3(-6.1f, 0, -6.1f), gPair.transform);
      gWorlds = Stage.Group("worlds");
      for (int i = 0; i < 2; i++) {
        float x = i == 0 ? -6f : 6f; mine[i] = new Isle("mine" + i, N2, WA + new Vector3(x, 0, 0), gWorlds.transform); pal[i] = new Isle("pal" + i, N2, WB + new Vector3(x, 0, 0), gWorlds.transform);
      }
      foreach (var o in new[] { WA, WB }) { Stage.Box(o + new Vector3(0, -0.36f, 0), new Vector3(3.0f, 0.7f, 9.5f), plinth, gWorlds.transform); Stage.Box(o + new Vector3(0, Isle.Y(1) / 2, 0), new Vector3(3.0f, Isle.Y(1), 9f), deep, gWorlds.transform); }
      boatA = MakeBoat("Character_1_1_1.fbx", gWorlds.transform, 0x35c9f0); boatB = MakeBoat("Character_1_1_5.fbx", gWorlds.transform, 0xff9440);
      for (int i = 0; i < 4; i++) { pins[i] = Stage.Box(Vector3.zero, new Vector3(0.96f, 1, 0.96f), gold, gWorlds.transform); }
      // number machine
      gMachine = Stage.Group("machine"); var mt = gMachine.transform; var shell = Stage.Lit(Stage.Hex(0x3b7f9e), 0.45f); var trim = Stage.Lit(Stage.Hex(0x79e3ce), 0.4f); var dark = Stage.Lit(Stage.Hex(0x1a2c49));
      Stage.Box(new Vector3(0, -0.1f, -1.5f), new Vector3(26, 0.2f, 16), Stage.Lit(Stage.Hex(0x1d2f4c)), mt);
      Stage.Box(new Vector3(0, 1.75f, 1.6f), new Vector3(5.6f, 3.1f, 2.4f), shell, mt); Stage.Box(new Vector3(0, 0.12f, 1.6f), new Vector3(6.1f, 0.3f, 2.8f), dark, mt); Stage.Box(new Vector3(0, 3.36f, 1.6f), new Vector3(5.9f, 0.18f, 2.6f), trim, mt);
      foreach (var sx in new[] { -1, 1 }) { var w = Stage.Box(new Vector3(-1.7f + sx * 0.95f, 4.1f, 1.6f), new Vector3(0.16f, 1.5f, 1.8f), trim, mt); w.transform.localRotation = Quaternion.Euler(0, 0, -sx * 16); } // hopper
      Stage.Box(new Vector3(-1.7f, 4.05f, 2.45f), new Vector3(1.7f, 1.3f, 0.12f), trim, mt);
      Stage.Box(new Vector3(3.5f, 1.05f, 1.2f), new Vector3(1.6f, 0.16f, 1.5f), trim, mt); Stage.Box(new Vector3(2.86f, 1.75f, 1.2f), new Vector3(0.2f, 1.5f, 1.5f), dark, mt); // outlet
      gear = Stage.Group("gear", mt); gear.transform.localPosition = new Vector3(-1.75f, 1.75f, 0.3f); var disc = Stage.Prim(PrimitiveType.Cylinder, Vector3.zero, new Vector3(1.3f, 0.12f, 1.3f), goldDim, gear.transform); disc.transform.localRotation = Quaternion.Euler(90, 0, 0);
      for (int i = 0; i < 8; i++) { float a = i * 45 * Mathf.Deg2Rad; var b = Stage.Box(new Vector3(Mathf.Cos(a) * 0.74f, Mathf.Sin(a) * 0.74f, 0), new Vector3(0.3f, 0.3f, 0.22f), goldDim, gear.transform); b.transform.localRotation = Quaternion.Euler(0, 0, i * 45); }
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 0, -0.1f), new Vector3(0.45f, 0.08f, 0.45f), dark, gear.transform).transform.localRotation = Quaternion.Euler(90, 0, 0);
      for (int i = 0; i < 7; i++) { rowA[i] = Cube(mt, 1.32f, i == 0 ? gold : trim); rowB[i] = Cube(mt, 1.32f, i == 0 ? gold : trim); } ghost = Cube(mt, 1.32f, gold);
    }
    void Only(GameObject g) { foreach (var x in new[] { gSingle, gPair, gWorlds, gMachine }) x.SetActive(x == g); }
    static Vector3 Arc(Vector3 a, Vector3 b, float u, float up) { u = Mathf.Clamp01(u); return Vector3.Lerp(a, b, Stage.Ease(u)) + Vector3.up * up * 4 * u * (1 - u); }
    static void Face(string id, GameObject g, float s) { Stage.Mark(id, g.transform.position + new Vector3(0, 0, -s * 0.53f)); }

    void Machine(Shot s, float u, float t) {
      Only(gMachine); Stage.Look(new Vector3(0, 11.5f, -18.5f), new Vector3(0, 0.75f, -2.1f), 35); float k2 = s.P("k2", 0.33f), k3 = s.P("k3", 0.66f); const float S = 1.32f;
      Vector3 inlet = new Vector3(-1.7f, 4.3f, 1.6f), outlet = new Vector3(3.6f, 1.8f, 1.1f); System.Func<int, float, Vector3> slot = (i, z) => new Vector3(-4.65f + i * 1.55f, 0.68f, z);
      float[] st = new float[7], en = new float[7]; st[1] = 0.12f * k2; en[1] = 0.98f * k2; float[] w = { 0, 0, 1.5f, 1.1f, 0.8f, 0.6f, 0.5f }; float sum = 0; for (int i = 2; i < 7; i++) sum += w[i]; float c = k2 + 0.01f;
      for (int i = 2; i < 7; i++) { st[i] = c; c += w[i] / sum * (k3 - k2 - 0.03f); en[i] = c; }
      bool busy = false; ghost.SetActive(false); rowA[0].SetActive(true); rowA[0].transform.localPosition = slot(0, -2.2f); Face("n0", rowA[0], S);
      for (int i = 1; i < 7; i++) {
        float q = Stage.Seg(u, st[i], en[i]); rowA[i].SetActive(q > 0.55f);
        if (q > 0 && q < 0.5f) { ghost.SetActive(true); float a = q / 0.45f; ghost.transform.localPosition = a < 0.8f ? Arc(slot(i - 1, -2.2f), inlet + Vector3.up * 0.9f, a / 0.8f, 0.9f) : inlet + Vector3.up * (0.9f - 1.9f * (a - 0.8f) / 0.2f); ghost.transform.localScale = Vector3.one * (a < 0.8f ? 1 : Mathf.Max(0.05f, 1 - (a - 0.8f) / 0.2f)); if (a < 0.86f) { Face("g", ghost, S); Stage.Txt("gv", (i == 1 ? SEED : nums[i - 2]).ToString()); } }
        if (q > 0.35f && q < 0.62f) busy = true;
        if (q > 0.55f) { rowA[i].transform.localPosition = Arc(outlet, slot(i, -2.2f), (q - 0.55f) / 0.45f, 0.5f); Face("n" + i, rowA[i], S); }
      }
      float r = Stage.Seg(u, k3, k3 + (1 - k3) * 0.62f); // the same seed once more: the same list
      for (int i = 0; i < 7; i++) { float q = Mathf.Clamp01(r * 8.5f - i); bool on = u > k3 && q > 0; rowB[i].SetActive(on); if (on) { rowB[i].transform.localPosition = slot(i, -5.3f) + Vector3.up * (1 - Stage.Ease(q)) * 1.6f; if (q > 0.3f) Face("m" + i, rowB[i], S); } }
      if (u > k3 && r < 1) busy = true;
      gear.transform.localRotation = Quaternion.Euler(0, 0, busy ? -t * 420 : -t * 30); Stage.Mark("mach", new Vector3(1.0f, 2.35f, 0.3f)); Stage.Mark("mach2", new Vector3(1.0f, 1.45f, 0.3f)); Stage.Mark("rowA", slot(0, -2.2f)); Stage.Mark("rowB", slot(3, -5.3f) + new Vector3(0, -0.7f, -1.6f));
    }
    void SeedAt(Vector3 p, float t) { seedBlock.SetActive(true); seedBlock.transform.position = p + Vector3.up * Mathf.Sin(t * 2) * 0.06f; seedBlock.transform.rotation = Quaternion.LookRotation(seedBlock.transform.position - Stage.cam.transform.position, Vector3.up); Stage.Mark("seed", seedBlock.transform.position - seedBlock.transform.forward * 1.0f); Stage.Mark("seedTop", seedBlock.transform.position + Vector3.up * 1.2f); }
    void Orbit(float yaw, float dist, float pitch, Vector3 at, float fov) { var d = Quaternion.Euler(pitch, yaw, 0) * Vector3.forward; Stage.Look(at - d * dist, at, fov); }
    void PairCam() { var d = Quaternion.Euler(36, 45, 0) * Vector3.forward; Stage.Ortho(new Vector3(0, 1.6f, 0) - d * 60, new Vector3(0, 1.6f, 0), 12.6f); }
    void PairMarks() { Stage.Mark("back", back.root.transform.position + new Vector3(-7.2f, 0, 4.4f)); Stage.Mark("front", front.root.transform.position + new Vector3(-7.2f, 0, 4.4f)); }
    void WorldCam(float half) { var d = Quaternion.Euler(43, 0, 0) * Vector3.forward; Stage.Ortho(new Vector3(0, 1.9f, 0) - d * 60, new Vector3(0, 1.9f, 0), half); }
    void WorldMarks() {
      for (int i = 0; i < 2; i++) { Stage.Mark("a" + i, mine[i].root.transform.position + new Vector3(0, 0, -5.9f)); Stage.Mark("b" + i, pal[i].root.transform.position + new Vector3(0, 0, -5.9f)); }
      Stage.Mark("aName", WA + new Vector3(0, 0, -5.9f)); Stage.Mark("bName", WB + new Vector3(0, 0, -5.9f)); Stage.Mark("mid", WB + new Vector3(0, 0, 6.3f));
    }
    void Boats(float aX, float bX, float t, float aYaw = 90, float bYaw = 90) { float y = Isle.Y(1) + 0.12f; Put(boatA, WA + new Vector3(aX, y, -2.2f), aYaw, t); Put(boatB, WB + new Vector3(bX, y, -2.2f), bYaw, t + 0.7f); }
    static readonly Isle.Reveal None = i => 0, All = i => 1;

    public void Frame(Shot s, int f, float u, float t) {
      foreach (var p in pins) p.SetActive(false);
      switch (s.name) {
        case "D1": { Only(gSingle); float k2 = s.P("k2", 0.33f), k3 = s.P("k3", 0.66f); Orbit(28 + 16 * u, 25, 33, new Vector3(0, 0.2f, 0), 36);
            float gone = Stage.Seg(u, k2 + 0.02f, k2 + 0.22f); one.Show(l19, i => { float dx = i % N1 - 5f, dz = i / N1 - 5f; float d = Mathf.Sqrt(dx * dx + dz * dz) / 7.1f; return 1 - Mathf.Clamp01(gone * 1.6f - (1 - d) * 0.6f); });
            if (u > k2 + 0.12f) { float q = Stage.Ease(Stage.Seg(u, k2 + 0.12f, k2 + 0.26f)); SeedAt(new Vector3(0, 0.6f + 2.6f * q, 0), t); } else seedBlock.SetActive(false); } break;
        case "D2": Machine(s, u, t); break;
        case "D3": { Only(gSingle); seedBlock.SetActive(false); float k2 = s.P("k2", 0.45f); Orbit(20, 25, 42, new Vector3(0, 1.0f, 0), 36);
            float fill = Stage.Seg(u, 0.03f, k2 * 0.86f), m = Stage.Ease(Stage.Seg(u, k2 + 0.02f, k2 + (1 - k2) * 0.5f)); float e = Mathf.Pow(fill, 1.6f);
            for (int z = 0; z < N1; z++) for (int x = 0; x < N1; x++) { int i = (N1 - 1 - z) * N1 + x, j = z * N1 + x; float raw = 0.4f + l19.raw[z, x] * 6.4f * BH; float y = Mathf.Lerp(raw, Isle.Y(l19.h[z, x]), m); int look = m < 0.55f ? 6 : l19.h[z, x];
                one.Cell(z, x, y, Mathf.Clamp01((e * (121 + 5) - j) / 5f), look, l19.tree[z, x] && m >= 0.999f, false);
                if (z == 0 && x < 6 && u < k2 && e * 126 > j + 2) Stage.Mark("h" + x, one.World(z, x, raw + 0.55f)); }
            Stage.Mark("top", new Vector3(0, 6.4f, 0)); } break;
        case "D4": { Only(gPair); PairCam(); PairMarks(); float g = Stage.Seg(u, 0.06f, 0.5f); back.Show(l19, All); front.Show(l19b, Wave(g, 121)); Stage.Val("diff", Diff(l19, l19b)); Stage.Mark("mid", new Vector3(0, 0, 0));
            var ts = new List<Vector2Int>(); for (int z = 0; z < N1; z++) for (int x = 0; x < N1; x++) if (l19.tree[z, x]) ts.Add(new Vector2Int(x, z)); ts.Sort((p, q) => (p.x - p.y).CompareTo(q.x - q.y));
            var pick = new[] { ts[0], ts[ts.Count / 2], ts[ts.Count - 1] }; for (int c = 0; c < 3; c++) { int x = pick[c].x, z = pick[c].y; float y = Isle.Y(l19.h[z, x]) + 1.0f; Stage.Mark("ta" + c, back.World(z, x, y)); Stage.Mark("tb" + c, front.World(z, x, y)); } } break;
        case "D5": { Only(gPair); PairCam(); PairMarks(); float g = Stage.Seg(u, 0.05f, 0.42f); bool cmp = u > 0.55f; back.Show(l19, All, cmp ? l20 : null); front.Show(l20, Wave(g, 121), cmp ? l19 : null); Stage.Val("diff", Diff(l19, l20)); } break;
        case "D6": { Only(gWorlds); WorldCam(12.1f); WorldMarks(); float k2 = s.P("k2", 0.3f), k3 = s.P("k3", 0.6f);
            float m1 = Stage.Ease(Stage.Seg(u, k2 + 0.01f, k2 + 0.09f)), m2 = Stage.Ease(Stage.Seg(u, k3 - 0.03f, k3 + 0.07f)); float ax = Mathf.Lerp(-0.6f * m1 * 2, 1.2f, m2), bx = -ax; float go = u < k2 ? 90 : m2 < 0.05f ? 180 : 0; Boats(ax, bx, t, go, go == 90 ? 90 : 180 - go);
            float g1 = Stage.Seg(u, k2 + 0.07f, k3 - 0.03f), g2 = Stage.Seg(u, k3 + 0.05f, k3 + (1 - k3) * 0.5f); bool cmp = u > k3 + (1 - k3) * 0.56f;
            mine[0].Show(seqFirst, Wave(g1, 81, 8), cmp ? seqSecond : null); mine[1].Show(seqSecond, Wave(g2, 81, 8), cmp ? seqFirst : null); pal[1].Show(seqFirst, Wave(g1, 81, 8), cmp ? seqSecond : null); pal[0].Show(seqSecond, Wave(g2, 81, 8), cmp ? seqFirst : null);
            Stage.Val("diff", 2 * Diff(seqFirst, seqSecond)); Stage.Val("cmp", cmp ? 1 : 0); Stage.Val("g2", g2); } break;
        case "D7": { Only(gWorlds); WorldCam(12.1f); WorldMarks(); Boats(-1.2f, 1.2f, t); float k2 = s.P("k2", 0.5f); foreach (var i in new[] { mine[0], mine[1], pal[0], pal[1] }) i.Show(posL, None);
            int[,] c = { { 4, 5 }, { 3, 4 } }; // (x, z) on the left and on the right island
            for (int q = 0; q < 2; q++) for (int w = 0; w < 2; w++) { var isl = (w == 0 ? mine : pal)[q]; var land = q == 0 ? posL : posR; int x = c[q, 0], z = c[q, 1]; float grow = Stage.Ease(Stage.Seg(u, k2 + 0.12f, k2 + 0.4f)), y = Mathf.Lerp(0.35f + 0.12f * Mathf.Sin(t * 5), Isle.Y(land.h[z, x]), grow); var pin = pins[q * 2 + w]; pin.SetActive(true);
                pin.transform.position = isl.World(z, x, y / 2); pin.transform.localScale = new Vector3(0.96f, y, 0.96f); Stage.Mark("p" + q + w, isl.World(z, x, y + 0.4f)); }
            Stage.Val("vL", Hash(SEED, 0, 4, 5)); Stage.Val("vR", Hash(SEED, 1, 3, 4)); } break;
        case "D8": { Only(gWorlds); WorldCam(Mathf.Lerp(12.1f, 11.8f, Stage.Ease(u))); WorldMarks(); float k2 = s.P("k2", 0.6f), a = k2 * 0.36f, b = k2 * 0.74f; float m2 = Stage.Ease(Stage.Seg(u, a, a + 0.08f)); Boats(Mathf.Lerp(-1.2f, 1.2f, m2), Mathf.Lerp(1.2f, -1.2f, m2), t, m2 < 0.02f ? 180 : 0, m2 < 0.02f ? 0 : 180);
            var g1 = Wave(Stage.Seg(u, 0.01f, a), 81, 8); var g2 = Wave(Stage.Seg(u, a + 0.02f, b), 81, 8); mine[0].Show(posL, g1); mine[1].Show(posR, g2); pal[1].Show(posR, g1); pal[0].Show(posL, g2); Stage.Val("done", u > b + 0.02f ? 1 : 0); } break;
      }
    }
  }
}
