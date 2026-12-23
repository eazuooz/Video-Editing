using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using static ClaudeShorts.Pix;
namespace ClaudeShorts {
  // 152: words that are the rules. A small board game really looks for "name + is + action" in its cells, writes what it finds on a rule board, and the animals obey only that board.
  public class Ep152 : IEpisode {
    class Word { public string s; public int kind; public int x, z; public GameObject g; public Material m; }
    struct Push { public float t; public int w, dx, dz; }
    const float MOVE = 0.24f, TICK = 0.36f;
    static readonly int[] LIT = { 0xff8a66, 0xffffff, 0xa6ee58 }, DIM = { 0x8a5648, 0x8690a4, 0x5d7a42 };
    readonly Word[] W = { new Word { s = "냥이", kind = 0 }, new Word { s = "는", kind = 1 }, new Word { s = "걷기", kind = 2 }, new Word { s = "오리", kind = 0 }, new Word { s = "수영", kind = 2 } };
    readonly List<Push> pushes = new List<Push>(); int shown; string[] start = new string[0]; float wipe = -1, read = 1.5f;
    // ---------- the actual rules of this board ----------
    Vector2Int Cell(int w, float t) { var p = new Vector2Int(W[w].x, W[w].z); foreach (var q in pushes) if (q.w == w && t >= q.t + MOVE) p += new Vector2Int(q.dx, q.dz); return p; }
    int At(Vector2Int c, float t) { for (int i = 0; i < shown; i++) if (Cell(i, t) == c) return i; return -1; }
    List<int[]> Parse(float t) {
      var r = new List<int[]>(); for (int i = 0; i < shown; i++) if (W[i].kind == 0) foreach (var d in new[] { new Vector2Int(1, 0), new Vector2Int(0, -1) }) {
        int a = At(Cell(i, t) + d, t), b = At(Cell(i, t) + d + d, t); if (a >= 0 && b >= 0 && W[a].kind == 1 && W[b].kind == 2) r.Add(new[] { i, a, b }); }
      return r;
    }
    string Say(int[] r) { return W[r[0]].s + W[r[1]].s + " " + W[r[2]].s; }
    List<string> Board(float t) {
      var b = new List<string>(start); foreach (var q in pushes) if (wipe < 0 && t >= q.t + MOVE + 0.35f) foreach (var r in Parse(q.t + MOVE + 0.01f)) if (!b.Contains(Say(r))) b.Add(Say(r));
      if (wipe >= 0 && t >= wipe + 0.55f) { b.Clear(); if (t >= wipe + read) foreach (var r in Parse(t)) b.Add(Say(r)); }
      return b;
    }
    // ---------- look ----------
    static readonly string[] CAT = {
      "............o...o.", "...........oko.oko", "oo.........okkkkko", "oko........okkkkko", "oko........okekeko", ".oko.......okwwwko", ".oko.......owwpwwo", "..okooooooooowwwo.",
      "..okkkkkkkkkkwwo..", "...okkkkkkkkkwwo..", "...okkkkkkkkkwko..", "...okkokkokkokko..", "...oko.oko.oko....", "...owo.owo.owo...." };
    static readonly string[] CAT2 = { "....okokko.okkoo..", "....okowo..okowo..", "....owo....owo...." };
    static readonly string[] DUCK = { "........ooooo...", ".......oyyyyyo..", ".......oyyyeyo..", ".......oyyyyqqo.", ".......oyyyyqqqo", "oo.....oyyyyooo.", "oyo..ooyyyyyo...", "oyyooyyyyyyyo...", "oyyyyyYYYyyyyo..", ".oyyyYYYYYyyyo..", "..oyyyyyyyyyo...", "...ooooooooo...." };
    static readonly Dictionary<char, int> PC = new Dictionary<char, int> { { 'o', 0x231a2c }, { 'k', 0x4a4560 }, { 'w', 0xfff8f0 }, { 'p', 0xf28aa4 }, { 'e', 0xd8ff7a }, { 'y', 0xffd84f }, { 'Y', 0xf0b030 }, { 'q', 0xff8a3c } };
    static Texture2D Art(string[] rows, bool asleep) { int h = rows.Length, w = rows[0].Length; foreach (var r in rows) if (r.Length != w) throw new Exception("row width " + r); return Tex(w, h, (x, y) => { char c = rows[h - 1 - y][x]; return c == '.' ? NONE : C(PC[asleep && c == 'e' ? 'o' : c]); }, true); }
    class Pet { public GameObject g; public Material m; public Texture2D[] walk; public Texture2D sleep; }
    static Pet MakePet(string[] a, string[] b, float width, Transform p) {
      var r = new Pet { walk = new[] { Art(a, false), Art(b, false) }, sleep = Art(a, true) }; float h = width * a.Length / a[0].Length; var mb = new MB(); mb.Quad(new Vector3(-width / 2, 0, 0), new Vector3(width, 0, 0), new Vector3(0, h, 0), 0, 0, 1, 1, new Vector3(0, 0.72f, -0.69f));
      r.m = Mat(r.walk[0], true); r.g = Stage.MeshObj(mb.Make(), r.m, p, "pet"); return r;
    }
    static void Show(Pet p, Texture2D t, bool left, Vector3 at) { p.m.SetTexture("_BaseMap", t); p.g.transform.localPosition = at; p.g.transform.localScale = new Vector3(left ? -1 : 1, 1, 1); p.g.transform.rotation = Quaternion.Euler(24, 0, 0); }
    Transform room; Pet cat, duck; Doll boy; GameObject easel, eraser, ripple; readonly List<Transform> bits = new List<Transform>(); readonly List<Material> bitM = new List<Material>(); LineRenderer scan, scanR, scanD; Material scanM; List<LineRenderer> rings = new List<LineRenderer>();
    public void Build() {
      room = Stage.Group("room").transform; float K = 1f;
      var lawn = Mat(Tex(32, 32, (x, y) => { bool a = (x / 16 + y / 16) % 2 == 0; float e = x % 16 == 0 || y % 16 == 0 ? 0.90f : 1; return C(a ? 0x86c96a : 0x78bc62, e * (0.96f + 0.06f * H(x / 2, y / 2, 5)) + (H(x, y, 9) > 0.965f ? 0.12f : 0)); }));
      var wild = Mat(Tex(128, 128, (x, y) => C(0x4f9a5a, 0.80f + 0.13f * H(x / 5, y / 5, 1) + (H(x, y / 2, 3) > 0.88f ? 0.16f : 0))));
      var b = new MB(); b.Quad(new Vector3(-0.5f, 0.02f, -0.5f), new Vector3(8, 0, 0), new Vector3(0, 0, 6), 0, 0, 4 * K, 3 * K, Vector3.up); Stage.MeshObj(b.Make(), lawn, room, "board");
      b = new MB(); b.Quad(new Vector3(-20, -0.06f, -14), new Vector3(48, 0, 0), new Vector3(0, 0, 40), 0, 0, 6, 5, Vector3.up); Stage.MeshObj(b.Make(), wild, room, "field");
      var edge = Mat(Tex(16, 16, (x, y) => { int o = y / 8 % 2 * 4; return y % 8 == 0 || (x + o) % 8 == 0 ? C(0x7a6a5a) : C(0xc9b69a, 0.86f + 0.2f * H((x + o) / 8, y / 8, 4)); }));
      foreach (var q in new[] { new Vector4(3.5f, -0.65f, 8.6f, 0.3f), new Vector4(3.5f, 5.65f, 8.6f, 0.3f), new Vector4(-0.65f, 2.5f, 0.3f, 6), new Vector4(7.65f, 2.5f, 0.3f, 6) }) { b = new MB(); b.Box(Vector3.zero, new Vector3(q.z, 0.3f, q.w), 1); Stage.MeshObj(b.Make(), edge, room, "edge").transform.localPosition = new Vector3(q.x, 0.1f, q.y); }
      // pond: three by two cells, for the duck
      var water = Mat(Tex(48, 32, (x, y) => C(0x4fb8e6, 0.92f + 0.10f * H(x / 6, y / 3, 2) + (H(x / 5, y, 7) > 0.93f ? 0.2f : 0)))); b = new MB(); b.Quad(new Vector3(4.62f, 0.05f, -0.38f), new Vector3(2.76f, 0, 0), new Vector3(0, 0, 1.76f), 0, 0, 1, 1, Vector3.up); Stage.MeshObj(b.Make(), water, room, "pond");
      for (int i = 0; i < 22; i++) { float u = i / 22f * 9.04f; Vector3 p = u < 2.76f ? new Vector3(4.62f + u, 0, -0.38f) : u < 4.52f ? new Vector3(7.38f, 0, -0.38f + u - 2.76f) : u < 7.28f ? new Vector3(7.38f - (u - 4.52f), 0, 1.38f) : new Vector3(4.62f, 0, 1.38f - (u - 7.28f)); float r = 0.13f + 0.06f * H(i, 1, 1); Stage.Prim(PrimitiveType.Sphere, p + Vector3.up * 0.06f, new Vector3(2.2f * r, 1.3f * r, 2 * r), Stage.Lit(Stage.Hex(i % 3 == 0 ? 0xb8bfc8 : i % 3 == 1 ? 0xa3abb8 : 0xcdd2d8)), room); }
      // hedge, flowers and mushrooms around the board
      var leaf = Mat(Tex(32, 32, (x, y) => C(0x3f8f4a, 0.72f + 0.45f * H(x / 3, y / 3, 6)))); for (int i = 0; i < 17; i++) { float r = 0.62f + 0.25f * H(i, 3, 1); Stage.Ball(new Vector3(-4.2f + i * 0.97f, 0.25f, 7.7f + 0.5f * H(i, 4, 2)), r, leaf, room); }
      for (int i = 0; i < 40; i++) { float a = H(i, 1, 11), c = H(i, 2, 12); Vector3 p = i % 3 == 0 ? new Vector3(-1.2f - 2.2f * a, 0, -2 + 9 * c) : i % 3 == 1 ? new Vector3(8.2f + 2.2f * a, 0, -2 + 9 * c) : new Vector3(-2 + 12 * c, 0, -1.2f - 1.6f * a); int col = new[] { 0xffffff, 0xff9ac0, 0xffd95e, 0xb89aff }[i % 4]; Stage.Rod(p, p + Vector3.up * 0.2f, 0.02f, Stage.Lit(Stage.Hex(0x3a8a44)), room); for (int k = 0; k < 5; k++) { float g = k * Mathf.PI * 0.4f; Stage.Ball(p + new Vector3(0.075f * Mathf.Cos(g), 0.23f, 0.075f * Mathf.Sin(g)), 0.05f, Stage.Lit(Stage.Hex(col)), room); } Stage.Ball(p + Vector3.up * 0.25f, 0.045f, Stage.Lit(Stage.Hex(0xffb030)), room); }
      // rule board on an easel
      easel = Stage.Group("easel", room); var wood = Mat(Tex(32, 16, (x, y) => C(0x9a6236, x == 0 || y == 0 ? 0.6f : 0.85f + 0.22f * H(x / 9, y / 3, 4)))); b = new MB(); b.Box(Vector3.zero, new Vector3(5.7f, 2.15f, 0.12f), 0.5f); Stage.MeshObj(b.Make(), wood, easel.transform, "frame"); Stage.Box(new Vector3(0, -0.02f, -0.08f), new Vector3(5.35f, 1.8f, 0.05f), Stage.Lit(Stage.Hex(0x23443c), 0.05f), easel.transform);
      Stage.Box(new Vector3(0, -1.12f, -0.17f), new Vector3(5.7f, 0.1f, 0.3f), wood.name == "" ? wood : wood, easel.transform); foreach (float x in new[] { -2.2f, 2.2f }) Stage.Box(new Vector3(x, -1.5f, 0.1f), new Vector3(0.16f, 1.2f, 0.16f), wood, easel.transform);
      easel.transform.position = new Vector3(3.5f, 1.55f, 6.35f); easel.transform.rotation = Quaternion.Euler(30, 0, 0);
      eraser = Stage.Group("eraser", easel.transform); Stage.Box(new Vector3(0, 0, -0.26f), new Vector3(0.42f, 1.5f, 0.14f), Stage.Lit(Stage.Hex(0xf4ead8)), eraser.transform); Stage.Box(new Vector3(0, 0, -0.40f), new Vector3(0.46f, 1.54f, 0.16f), Stage.Lit(Stage.Hex(0xe0584a)), eraser.transform);
      // word blocks
      var face = Tex(16, 16, (x, y) => { int d = Mathf.Min(Mathf.Min(x, 15 - x), Mathf.Min(y, 15 - y)); return C(0xffffff, d == 0 ? 0.62f : d == 1 ? 0.86f : 1); }, true);
      foreach (var w in W) { b = new MB(); b.Box(new Vector3(0, 0.27f, 0), new Vector3(0.9f, 0.54f, 0.9f), 1 / 0.9f); w.m = Mat(face, false, face); w.g = Stage.MeshObj(b.Make(), w.m, room, "word"); }
      var cat2 = (string[])CAT.Clone(); for (int i = 0; i < 3; i++) cat2[11 + i] = CAT2[i]; cat = MakePet(CAT, cat2, 1.12f, room); duck = MakePet(DUCK, DUCK, 0.86f, room); boy = MakeDoll(null, room);
      for (int i = 0; i < 30; i++) { var m = Stage.Flat(Stage.Hex(i % 3 == 0 ? 0xffffff : i % 3 == 1 ? 0xffe27a : 0xb8ff9a)); bits.Add(Stage.Box(Vector3.zero, Vector3.one * 0.1f, m, room).transform); bitM.Add(m); }
      scanM = Stage.Flat(Stage.Hex(0xffe04a), true); scan = Stage.Line(scanM, 0.09f, room); for (int i = 0; i < 2; i++) rings.Add(Stage.Line(Stage.Flat(new Color(1, 1, 1, 0.7f)), 0.035f, room));
      Stage.sun.transform.rotation = Quaternion.LookRotation(new Vector3(0.45f, -1.2f, 0.7f)); Stage.sun.color = Stage.Hex(0xfff2dc); Stage.sun.intensity = 1.05f; Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.55f; RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = Stage.Hex(0xb4c0d8); RenderSettings.ambientEquatorColor = Stage.Hex(0xa0a8b0); RenderSettings.ambientGroundColor = Stage.Hex(0x707868);
      Stage.cam.backgroundColor = Stage.Hex(0x3f7f52); QualitySettings.shadowDistance = 60;
    }
    void Set(int n, params int[] xz) { shown = n; for (int i = 0; i < W.Length; i++) { W[i].g.SetActive(i < n); if (i < n) { W[i].x = xz[i * 2]; W[i].z = xz[i * 2 + 1]; } } pushes.Clear(); start = new string[0]; wipe = -1; }
    static float Px(Vector3 a, Vector3 b) { var p = Stage.cam.WorldToViewportPoint(a); var q = Stage.cam.WorldToViewportPoint(b); return Mathf.Abs(p.x - q.x) * Stage.W; }
    static void Cam(float x, float z, float dist) { var at = new Vector3(x, 0.2f, z); Stage.Look(at + new Vector3(0, 0.83f, -0.557f) * dist, at, 30); }
    // boy walks through way points (t, x, z)
    void Boy(float t, params float[] p) {
      int n = p.Length / 3, i = 0; while (i < n - 1 && t >= p[(i + 1) * 3]) i++; float x = p[i * 3 + 1], z = p[i * 3 + 2]; bool walk = false, left = true; if (i < n - 1) { float u = (t - p[i * 3]) / (p[i * 3 + 3] - p[i * 3]); u = Mathf.Clamp01(u); float dx = p[i * 3 + 4] - x, dz = p[i * 3 + 5] - z; walk = Mathf.Abs(dx) + Mathf.Abs(dz) > 0.01f; left = dx <= 0; x += dx * u; z += dz * u; }
      boy.Show(walk ? boy.side[Mathf.FloorToInt(t * 9) % 2] : boy.side[0], left); boy.Paper(0.25f); boy.g.transform.localPosition = new Vector3(x, 0.03f, z); boy.g.transform.rotation = Quaternion.Euler(24, 0, 0); boy.g.transform.localScale = new Vector3(left ? -0.86f : 0.86f, 0.86f, 0.86f);
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f, k2 = s.P("k2", 1) * T; float scanFrom = -1; Vector2Int name = new Vector2Int(1, 3); int cat0 = 0;
      switch (s.name) {
        case "D1": Set(3, 1, 3, 2, 3, 4, 3); cat0 = 1; scanFrom = k2 + 0.15f; { float z = Stage.Ease((t - k2 + 0.5f) / 0.9f); Cam(Mathf.Lerp(3.5f, 2.75f, z), Mathf.Lerp(3.15f, 2.35f, z), Mathf.Lerp(15.6f, 10.0f, z)); } Boy(t, 0, 5.2f, 3); break;
        case "D2": { Set(3, 1, 3, 2, 3, 4, 3); cat0 = 1; float p = Mathf.Min(0.75f, T * 0.2f); pushes.Add(new Push { t = p, w = 2, dx = -1 }); float z = Stage.Ease((t - p - 0.9f) / 1.0f); Cam(Mathf.Lerp(2.75f, 3.5f, z), Mathf.Lerp(2.35f, 3.15f, z), Mathf.Lerp(10.0f, 15.6f, z)); Boy(t, 0, 5.2f, 3, p - 0.25f, 5.2f, 3, p, 4.95f, 3, p + MOVE, 3.95f, 3); break; }
        case "D3": { Set(3, 1, 3, 2, 3, 3, 3); start = new[] { "냥이는 걷기" }; cat0 = 1; Cam(3.5f, 3.15f, 15.6f); Boy(t, 0, 3.95f, 3, T * 0.45f, 3.95f, 3, T * 0.45f + 0.5f, 4, 4.1f, T * 0.45f + 1.4f, 2, 4.1f); break; }
        case "D4": { Set(3, 1, 3, 2, 3, 3, 3); start = new[] { "냥이는 걷기" }; cat0 = 3; float p = Mathf.Min(1.5f, k2 * 0.45f); pushes.Add(new Push { t = p, w = 1, dz = -1 }); Cam(3.5f, 3.15f, 15.6f); Boy(t, 0, 2, 4.1f, p - 0.15f, 2, 4.1f, p, 2, 3.95f, p + MOVE, 2, 2.95f); break; }
        case "D5": { Set(3, 1, 3, 2, 2, 3, 3); start = new[] { "냥이는 걷기" }; cat0 = 6; wipe = k2 * 0.42f; read = 1.9f; scanFrom = wipe + 0.6f; Cam(3.5f, 3.15f, 15.6f); Boy(t, 0, 2, 2.95f, 0.15f, 2, 2.95f, 0.75f, 2, 4.1f); break; }
        case "D6": { Set(5, 1, 3, 2, 3, 3, 3, 2, 4, 3, 2); start = new[] { "냥이는 걷기" }; cat0 = 2; float p = T * 0.30f; pushes.Add(new Push { t = p, w = 4, dx = -1 }); wipe = p + MOVE; read = 0.95f; Cam(3.5f, 3.15f, 15.6f); Boy(t, 0, 5.2f, 2, p - 0.7f, 5.2f, 2, p, 3.95f, 2, p + MOVE, 2.95f, 2, p + 0.7f, 2.95f, 2, p + 1.1f, 4.1f, 2); break; }
      }
      // words
      var rules = Parse(t); float born = -9; foreach (var q in pushes) if (t >= q.t + MOVE && Parse(q.t + MOVE + 0.01f).Count > Parse(q.t - 0.01f).Count) born = q.t + MOVE;
      for (int i = 0; i < shown; i++) {
        var w = W[i]; float x = w.x, z = w.z; foreach (var q in pushes) if (q.w == i) { float e = Stage.Ease((t - q.t) / MOVE); x += q.dx * e; z += q.dz * e; }
        bool on = rules.Any(r => r.Contains(i)); float hop = on && born > 0 && t < born + 0.4f ? 0.28f * Mathf.Sin(Mathf.PI * (t - born) / 0.4f) : 0; w.g.transform.localPosition = new Vector3(x, 0.02f + hop, z);
        w.m.SetColor("_BaseColor", C(on ? LIT[w.kind] : DIM[w.kind])); w.m.SetColor("_EmissionColor", on ? C(LIT[w.kind], 0.30f) : Color.black); Stage.Mark("w" + i, new Vector3(x, 0.56f + hop, z)); Stage.Val("lit" + i, on ? 1 : 0); Stage.Txt("s" + i, w.s);
      }
      Stage.Val("n", shown); Stage.Val("cell", Px(new Vector3(2, 0.5f, 3), new Vector3(3, 0.5f, 3)));
      for (int i = 0; i < bits.Count; i++) { float age = (t - born) / 0.6f; bool on = born > 0 && age >= 0 && age < 1 && rules.Count > 0; bits[i].gameObject.SetActive(on); if (!on) continue; var r = rules[rules.Count - 1]; var c = Cell(r[i % 3], t); float a = H(i, 1, 1) * 6.283f, d = 0.45f + 0.65f * H(i, 2, 2); bits[i].localPosition = new Vector3(c.x + d * age * Mathf.Cos(a) * 1.2f, 0.6f + 1.5f * age * (1 - age) + 0.3f * H(i, 3, 3), c.y + d * age * Mathf.Sin(a)); bits[i].localScale = Vector3.one * 0.12f * (1 - age); bits[i].localRotation = Quaternion.Euler(a * 60, t * 300, 0); }
      // rule board: what the animals obey
      var board = Board(t); Stage.Val("rules", board.Count); for (int i = 0; i < 2; i++) Stage.Txt("r" + i, i < board.Count ? board[i] : "");
      Vector3 E(float x, float y) { return easel.transform.TransformPoint(new Vector3(x, y, -0.12f)); }
      Stage.Mark("bt", E(0, 0.63f)); Stage.Mark("b0", E(0, 0.08f)); Stage.Mark("b1", E(0, -0.52f)); Stage.Mark("bl", E(-2.68f, 0.9f)); Stage.Mark("br", E(2.68f, -0.9f));
      float wu = wipe < 0 ? -1 : (t - wipe) / 0.55f; bool wiping = wu >= 0 && wu <= 1; eraser.SetActive(wiping); if (wiping) eraser.transform.localPosition = new Vector3(Mathf.Lerp(-2.5f, 2.5f, wu), -0.1f + 0.12f * Mathf.Sin(t * 40), 0); Stage.Val("wipe", wu); Stage.Mark("eraser", E(Mathf.Lerp(-2.5f, 2.5f, Mathf.Clamp01(wu)), 0)); Stage.Val("stale", board.Count > rules.Count ? 1 : 0); Stage.Val("born", born < 0 ? -1 : t - born);
      // cat: one step per tick, only while the board says so
      int steps = cat0; float last = 0; bool going = false; for (int k = 0; k * TICK <= t; k++) { bool go = Board(k * TICK).Contains("냥이는 걷기"); if (go) steps++; last = k * TICK; going = go; }
      Func<int, float> Lane = k => { int q = ((k % 8) + 8) % 8; return q <= 4 ? q : 8 - q; }; float cu = going ? Stage.Ease((t - last) / (TICK * 0.8f)) : 1; float a0 = Lane(steps - 1), a1 = Lane(steps); float cx = Mathf.Lerp(a0, a1, cu); bool face = a1 < a0; bool awake = going || steps > cat0;
      Show(cat, going ? cat.walk[steps % 2] : awake && s.name == "D5" ? cat.walk[0] : cat.sleep, face, new Vector3(cx, 0.04f + (going ? 0.13f * Mathf.Sin(Mathf.PI * cu) : 0), 0.45f)); Stage.Mark("cat", new Vector3(cx, 0.95f, 0.75f)); Stage.Val("walk", going ? 1 : 0);
      // duck: circles the pond only while its own rule is written
      bool swim = board.Contains("오리는 수영"); float since = 0; for (int k = 0; k <= f; k++) if (Board(k / 60f).Contains("오리는 수영")) since += 1 / 60f; float an = 2.3f * since + 3.5f; var dp = new Vector3(6 + 0.85f * Mathf.Cos(an), 0.0f + 0.03f * Mathf.Sin(t * 5), 0.4f + 0.42f * Mathf.Sin(an)); Show(duck, swim ? duck.walk[0] : duck.sleep, swim && -Mathf.Sin(an) < 0, dp); Stage.Mark("duck", dp + new Vector3(0, 0.8f, 0.2f)); Stage.Val("swim", swim ? 1 : 0);
      for (int i = 0; i < 2; i++) { float ag = (t * 0.9f + i * 0.5f) % 1; rings[i].gameObject.SetActive(swim); var pts = new List<Vector3>(); for (int k = 0; k <= 24; k++) { float g = k * Mathf.PI / 12; pts.Add(new Vector3(dp.x + (0.3f + 0.35f * ag) * Mathf.Cos(g), 0.07f, dp.z + (0.14f + 0.18f * ag) * Mathf.Sin(g))); } Stage.SetLine(rings[i], pts); }
      // the reader: name first, then one or two cells to the right, then below
      scan.gameObject.SetActive(false); float st = scanFrom < 0 ? -1 : t - scanFrom; int phase = 0; if (st >= 0 && st < 2.6f) {
        float q = s.name == "D5" ? st * 2.1f : st * 1.05f; Vector2Int c = name; int col = 0xffe04a; bool on = true;
        if (q < 0.75f) phase = 1; else if (q < 1.2f) { c = name + new Vector2Int(1, 0); phase = 2; } else if (q < 1.75f && At(name + new Vector2Int(1, 0), t) >= 0) { c = name + new Vector2Int(2, 0); phase = 2; } else if (q < 2.6f) { c = name + new Vector2Int(0, -1); phase = 3; } else on = false;
        if (phase > 1 && At(c, t) < 0) col = 0xff5a5a; else if (phase > 1) col = 0x7dffb0;
        scan.gameObject.SetActive(on); scanM.SetColor("_Color", Stage.Hex(col)); float y = At(c, t) >= 0 ? 0.6f : 0.08f, r = 0.5f; if (on) Stage.SetLine(scan, new[] { new Vector3(c.x - r, y, c.y - r), new Vector3(c.x - r, y, c.y + r), new Vector3(c.x + r, y, c.y + r), new Vector3(c.x + r, y, c.y - r), new Vector3(c.x - r, y, c.y - r), new Vector3(c.x - r, y, c.y + r) }); Stage.Mark("scan", new Vector3(c.x, y, c.y)); Stage.Val("empty", phase > 1 && At(c, t) < 0 ? 1 : 0);
      }
      Stage.Val("phase", phase); Stage.Val("scanned", scanFrom >= 0 && st >= (s.name == "D5" ? 1.24f : 2.5f) ? 1 : 0);
      boy.cast.transform.rotation = Quaternion.LookRotation(new Vector3(Stage.sun.transform.forward.x, 0, Stage.sun.transform.forward.z));
    }
  }
}
