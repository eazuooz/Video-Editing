// 167 · A chest on a villager's route: the villager has a timetable and a route; a chest on a one-tile bridge leaves no way round; one rule breaks the chest, the other shoves it to a free tile.
// Self-authored teaching model (route, clock and both rules are ours). No commercial game code, art or sound.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
namespace ClaudeShorts {
  public class Ep167 : IEpisode {
    class Doll { public GameObject root, body, ghost; public Transform[] gb; public Vector3 off; public Transform[] bones; public Quaternion[] rest; public Dictionary<string, Transform> b = new Dictionary<string, Transform>(); public float h; public Quaternion frame = Quaternion.identity; }
    AnimationClip idle, stroll;
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static bool Cross(float t, float x) { return t >= x && t - 1f / 60 < x; }
    T Rig<T>(T d, GameObject body, float h, AnimationClip c) where T : Doll {
      d.root = body.transform.parent.gameObject; d.body = body; d.h = h; d.bones = body.GetComponentsInChildren<Transform>().Where(x => x != body.transform).ToArray(); if (c != null) { d.ghost = UnityEngine.Object.Instantiate(body, d.root.transform); foreach (var q in d.ghost.GetComponentsInChildren<Renderer>()) q.enabled = false; d.gb = d.ghost.GetComponentsInChildren<Transform>().Where(x => x != d.ghost.transform).ToArray(); Sample(d, c, 0); } var bb = Stage.BoundsOf(body); d.off = body.transform.position - new Vector3(bb.center.x, bb.min.y, bb.center.z); d.rest = d.bones.Select(x => x.localRotation).ToArray(); foreach (var x in d.bones) d.b[x.name] = x; foreach (var m in body.GetComponentsInChildren<SkinnedMeshRenderer>()) m.forceMatrixRecalculationPerRender = true; return d;
    }
    static void Sample(Doll d, AnimationClip c, float time) { c.SampleAnimation(d.ghost, time); for (int i = 0; i < d.bones.Length; i++) { d.bones[i].localPosition = d.gb[i].localPosition; d.bones[i].localRotation = d.gb[i].localRotation; d.bones[i].localScale = d.gb[i].localScale; } }
    void Pose(Doll d, Vector3 at, Vector3 face, AnimationClip c, float time, float hop = 0) {
      face.y = 0; for (int i = 0; i < d.bones.Length; i++) d.bones[i].localRotation = d.rest[i]; if (c != null) Sample(d, c, Mathf.Repeat(time, c.length - 0.01f)); var rot = Quaternion.LookRotation(face.sqrMagnitude < 1e-4f ? Vector3.back : face.normalized); d.frame = rot; if (c != null) rot *= Quaternion.Euler(0, -90, 0); d.body.transform.rotation = rot; d.body.transform.position = at + rot * d.off + Vector3.up * hop;
    }
    static void Turn(Doll d, string bone, Vector3 axis, float deg) { Transform b; if (d.b.TryGetValue(bone, out b)) b.rotation = Quaternion.AngleAxis(deg, d.frame * axis) * b.rotation; }
    static void Grip(Doll d, string side, Vector3 to, Vector3 bend) { // two-bone arm: the hand goes to the target, the elbow bends towards 'bend'
      Transform a, e, h; if (!d.b.TryGetValue("Arm." + side, out a) || !d.b.TryGetValue("ForeArm." + side, out e) || !d.b.TryGetValue("Hand." + side, out h)) return; float la = (e.position - a.position).magnitude, lb = (h.position - e.position).magnitude; var v = to - a.position; float L = Mathf.Clamp(v.magnitude, Mathf.Abs(la - lb) + 0.01f, (la + lb) * 0.999f); var n = v.normalized; float ca = Mathf.Clamp((la * la + L * L - lb * lb) / (2 * la * L), -1, 1); var q = bend - n * Vector3.Dot(bend, n); q = q.sqrMagnitude < 1e-5f ? Vector3.Cross(n, Vector3.right).normalized : q.normalized; var el = a.position + n * (la * ca) + q * (la * Mathf.Sqrt(1 - ca * ca));
      a.rotation = Quaternion.FromToRotation(e.position - a.position, el - a.position) * a.rotation; e.rotation = Quaternion.FromToRotation(h.position - e.position, a.position + n * L - e.position) * e.rotation; }
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    Doll Fig(string file, float h, Transform P) { var g = Stage.Group("figure"); var d = Rig(new Doll(), Stage.Place(file, Vector3.zero, h, 0, g.transform), h, idle); g.transform.SetParent(P, true); return d; }
    // ---------- the route: eight tiles in a row, tiles 2-4 are a bridge one tile wide ----------
    const int N = 8; const float DECK = 0.11f, STOP = 2.30f, STEP = 3f, STRIDE = 0.62f; // STEP: model minutes per tile
    static float TX(float k) { return k - 3.5f; }
    static float DeckY(float x) { return DECK * Stage.Ease(Stage.Seg(x, -2.2f, -1.9f)) * (1 - Stage.Ease(Stage.Seg(x, 0.9f, 1.2f))); }
    class Chest { public Transform root, lid; public Transform[] gems; }
    class Town { public Vector3 at, cp; public Transform root, goal; public Doll who; public Chest chest; public Transform[] dot = new Transform[N], bits = new Transform[12], wave = new Transform[7]; public Material[] dotM = new Material[N]; public int pushes; public bool done, stuck, gone, aside; }
    Town A, B; Doll farmer; Camera low;
    static Mesh Prism(float w, float d, float h) {
      var v = new List<Vector3>(); var t = new List<int>(); Vector3 a = V(-w / 2, 0, -d / 2), b = V(w / 2, 0, -d / 2), c = V(w / 2, 0, d / 2), e = V(-w / 2, 0, d / 2), r0 = V(-w / 2, h, 0), r1 = V(w / 2, h, 0);
      Action<Vector3, Vector3, Vector3, Vector3> Q = (p0, p1, p2, p3) => { int i = v.Count; v.AddRange(new[] { p0, p1, p2, p3 }); t.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 }); };
      Action<Vector3, Vector3, Vector3> T3 = (p0, p1, p2) => { int i = v.Count; v.AddRange(new[] { p0, p1, p2 }); t.AddRange(new[] { i, i + 1, i + 2 }); };
      Q(a, r0, r1, b); Q(c, r1, r0, e); T3(e, r0, a); T3(b, r1, c); var m = new Mesh(); m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m; }
    Chest MakeChest(Transform P) {
      var c = new Chest(); c.root = Stage.Group("chest", P).transform; Material wood = L(0xc27f3e, 0.15f), dark = L(0x9a5f2c, 0.15f), iron = L(0x56607a, 0.5f), gold = Stage.Glow(Stage.Hex(0xffcf3a), 0.35f);
      Stage.Box(V(0, 0.21f, 0), V(0.72f, 0.42f, 0.52f), wood, c.root); foreach (int s in new[] { -1, 1 }) Stage.Box(V(s * 0.22f, 0.21f, 0), V(0.09f, 0.44f, 0.54f), iron, c.root);
      c.lid = Stage.Group("lid", c.root).transform; c.lid.localPosition = V(0, 0.42f, 0.26f); Stage.Box(V(0, 0.08f, -0.26f), V(0.74f, 0.16f, 0.54f), dark, c.lid); foreach (int s in new[] { -1, 1 }) Stage.Box(V(s * 0.22f, 0.08f, -0.26f), V(0.09f, 0.18f, 0.56f), iron, c.lid); Stage.Box(V(0, 0.02f, -0.54f), V(0.14f, 0.16f, 0.05f), gold, c.lid);
      c.gems = new Transform[3]; int[] col = { 0x5fe3ff, 0xff6fd0, 0xffe34a }; for (int i = 0; i < 3; i++) c.gems[i] = Stage.Ball(V((i - 1) * 0.2f, 0.42f, 0), 0.085f, Stage.Glow(Stage.Hex(col[i]), 1.2f), c.root).transform; return c; }
    Town MakeTown(Vector3 at, int seed) {
      var w = new Town(); w.at = at; w.root = Stage.Group("town").transform; w.root.position = at; var P = w.root;
      Material grass = L(0x8fd15f, 0.05f), tuft = L(0x4f9f3c, 0.1f), sand = L(0xf0deaa, 0.05f), sandB = L(0xe2cc92, 0.05f), water = L(0x4db2ea, 0.75f), foam = L(0xc9ecff, 0.4f), bank = L(0x9a6b42, 0.05f), wood = L(0xc98f55, 0.1f), woodD = L(0x9c6636, 0.1f), trunk = L(0x8a5a38, 0.1f), leaf = L(0x3f8f45, 0.1f), hillA = L(0x6fb850, 0.05f), hillB = L(0x5fa84a, 0.05f);
      Stage.Box(V(-12, -0.5f, 6), V(20, 1, 44), grass, P); Stage.Box(V(11, -0.5f, 6), V(20, 1, 44), grass, P); Stage.Box(V(-0.5f, -0.75f, 6), V(3.2f, 1, 44), water, P); Stage.Box(V(-1.97f, -0.31f, 6), V(0.06f, 0.58f, 44), bank, P); Stage.Box(V(0.97f, -0.31f, 6), V(0.06f, 0.58f, 44), bank, P);
      for (int i = 0; i < w.wave.Length; i++) w.wave[i] = Stage.Box(Vector3.zero, V(0.8f, 0.02f, 0.09f), foam, P).transform;
      for (int k = 0; k < N; k++) if (k < 2 || k > 4) Stage.Box(V(TX(k), 0.02f, 0), V(0.94f, 0.04f, 0.94f), k % 2 == 0 ? sand : sandB, P); Stage.Box(V(TX(0), 0.02f, 1), V(0.94f, 0.04f, 0.94f), sandB, P); Stage.Box(V(TX(7), 0.02f, 1), V(0.94f, 0.04f, 0.94f), sand, P);
      Stage.Box(V(-0.5f, DECK / 2, 0), V(3.3f, DECK, 1.0f), wood, P); for (int i = 0; i <= 10; i++) Stage.Box(V(-2.0f + 0.3f * i, DECK + 0.002f, 0), V(0.025f, 0.006f, 1.0f), woodD, P);
      foreach (int s in new[] { -1, 1 }) { Stage.Box(V(-0.5f, 0.60f, s * 0.56f), V(3.2f, 0.07f, 0.07f), wood, P); foreach (float x in new[] { -2.06f, -1.02f, 0.02f, 1.06f }) Stage.Prim(PrimitiveType.Cylinder, V(x, 0.36f, s * 0.56f), V(0.10f, 0.32f, 0.10f), woodD, P); }
      // home (left) and shop (right) behind the two ends of the route
      Material cream = L(0xfff0d0, 0.1f), roof = L(0xe2503a, 0.2f), door = L(0x8a5230, 0.1f), glass = Stage.Glow(Stage.Hex(0x9fe6ff), 0.25f), blue = L(0xbfe3ff, 0.1f), slate = L(0x5b6f9a, 0.2f), white = L(0xffffff, 0.2f); roof.SetFloat("_Cull", 0);
      Stage.Box(V(TX(0), 0.7f, 2.45f), V(1.9f, 1.4f, 1.5f), cream, P); Stage.MeshObj(Prism(2.3f, 1.9f, 0.9f), roof, P, "roof").transform.localPosition = V(TX(0), 1.4f, 2.45f); Stage.Box(V(TX(0), 0.45f, 1.69f), V(0.5f, 0.9f, 0.04f), door, P); Stage.Box(V(TX(0) + 0.6f, 0.85f, 1.69f), V(0.36f, 0.36f, 0.04f), glass, P); Stage.Box(V(TX(0) - 0.6f, 0.85f, 1.69f), V(0.36f, 0.36f, 0.04f), glass, P); Stage.Box(V(TX(0) + 0.6f, 2.05f, 2.75f), V(0.3f, 0.7f, 0.3f), L(0xb9a48a, 0.1f), P);
      Stage.Box(V(TX(7), 0.75f, 2.45f), V(2.1f, 1.5f, 1.5f), blue, P); Stage.Box(V(TX(7), 1.56f, 2.45f), V(2.3f, 0.12f, 1.7f), slate, P); Stage.Box(V(TX(7), 0.45f, 1.69f), V(0.55f, 0.9f, 0.04f), door, P); Stage.Box(V(TX(7) - 0.65f, 0.85f, 1.69f), V(0.4f, 0.4f, 0.04f), glass, P); Stage.Box(V(TX(7) + 0.65f, 0.85f, 1.69f), V(0.4f, 0.4f, 0.04f), glass, P);
      for (int i = 0; i < 5; i++) { var aw = Stage.Box(V(TX(7) + (i - 2) * 0.42f, 1.22f, 1.50f), V(0.42f, 0.06f, 0.62f), i % 2 == 0 ? roof : white, P); aw.transform.localRotation = Quaternion.Euler(-24, 0, 0); }
      Stage.Box(V(TX(7), 2.0f, 2.0f), V(1.3f, 0.52f, 0.08f), L(0xfff4c2, 0.1f), P); var coin = Stage.Prim(PrimitiveType.Cylinder, V(TX(7), 2.0f, 1.95f), V(0.34f, 0.02f, 0.34f), Stage.Glow(Stage.Hex(0xffc62e), 0.5f), P); coin.transform.localRotation = Quaternion.Euler(90, 0, 0);
      // trees, bushes, grass, hills
      var rnd = new System.Random(seed); Func<float, float, float> R = (lo, hi) => lo + (hi - lo) * (float)rnd.NextDouble(); var cone = Stage.Cone(8);
      Action<float, float, float> Tree = (x, z, s) => { Stage.Prim(PrimitiveType.Cylinder, V(x, 0.25f * s, z), V(0.18f * s, 0.25f * s, 0.18f * s), trunk, P); for (int k = 0; k < 3; k++) { var c = Stage.MeshObj(cone, leaf, P, "leaf"); c.transform.localPosition = V(x, (0.35f + 0.45f * k) * s, z); c.transform.localScale = V(0.62f - 0.13f * k, 0.8f, 0.62f - 0.13f * k) * s; } };
      for (int i = 0; i < 26; i++) { float x = R(-9.5f, 9.5f), z = R(3.9f, 11f), s = R(0.9f, 1.5f); if (x > -2.7f && x < 1.7f) continue; if ((Mathf.Abs(x - TX(0)) < 1.7f || Mathf.Abs(x - TX(7)) < 1.8f) && z < 4.6f) continue; Tree(x, z, s); }
      Tree(-5.6f, 0.9f, 1.25f); Tree(5.7f, 0.6f, 1.3f); Tree(-5.9f, -1.6f, 1.1f); Tree(6.1f, -1.9f, 1.15f); Tree(-2.6f, 1.9f, 0.9f); Tree(1.7f, 2.2f, 1.0f);
      for (int i = 0; i < 14; i++) { float x = R(-7.5f, 7.5f), z = R(-4.6f, 3.2f); if (x > -2.5f && x < 1.5f) continue; if (Mathf.Abs(z) < 1.5f && Mathf.Abs(x) < 4.4f) continue; if (z > 1.3f && (Mathf.Abs(x - TX(0)) < 1.4f || Mathf.Abs(x - TX(7)) < 1.5f)) continue; if (x > 1.0f && x < 4.2f && z < -0.4f) continue; var bsh = Stage.Ball(V(x, 0.18f, z), 0.3f, i % 2 == 0 ? hillB : leaf, P); bsh.transform.localScale = V(R(0.6f, 0.9f), R(0.45f, 0.6f), R(0.6f, 0.9f)); }
      for (int i = 0; i < 170; i++) { float x = R(-8f, 8f), z = R(-5.2f, 9f); if (x > -2.25f && x < 1.25f) continue; if (Mathf.Abs(z) < 0.72f && Mathf.Abs(x) < 4.2f) continue; if (z > 0.4f && z < 3.4f && (Mathf.Abs(x - TX(0)) < 1.2f || Mathf.Abs(x - TX(7)) < 1.3f)) continue; if (i % 5 == 0) { Stage.Ball(V(x, 0.07f, z), 0.06f, L(i % 3 == 0 ? 0xffffff : i % 3 == 1 ? 0xffe34a : 0xff8fc0, 0.2f), P); continue; } for (int k = 0; k < 3; k++) { var c = Stage.MeshObj(cone, tuft, P, "grass"); c.transform.localPosition = V(x + R(-0.08f, 0.08f), 0, z + R(-0.08f, 0.08f)); c.transform.localScale = V(0.045f, R(0.10f, 0.22f), 0.045f); c.transform.localRotation = Quaternion.Euler(R(-16, 16), R(0, 360), R(-16, 16)); } }
      for (int i = 0; i < 15; i++) { var hb = Stage.Ball(V(-21 + i * 3f, R(-2.6f, -1.2f), R(17, 24)), 1, i % 2 == 0 ? hillA : hillB, P); hb.transform.localScale = V(R(6, 9), R(5, 8.4f), 6); }
      // route dots, goal tile, flag
      for (int k = 0; k < N; k++) { w.dotM[k] = Stage.Glow(Stage.Hex(0x19d3c5), 0.9f); w.dot[k] = Stage.Prim(PrimitiveType.Cylinder, V(TX(k), Mathf.Max(DeckY(TX(k)), 0.04f) + 0.012f, 0), V(0.30f, 0.012f, 0.30f), w.dotM[k], P).transform; }
      w.goal = Stage.Group("goal", P).transform; var gm = Stage.Glow(Stage.Hex(0xffd23f), 0.9f); foreach (int s in new[] { -1, 1 }) { Stage.Box(V(TX(7), 0.055f, s * 0.44f), V(0.94f, 0.03f, 0.07f), gm, w.goal); Stage.Box(V(TX(7) + s * 0.44f, 0.055f, 0), V(0.07f, 0.03f, 0.94f), gm, w.goal); } Stage.Prim(PrimitiveType.Cylinder, V(TX(7) + 0.40f, 0.6f, 0.40f), V(0.05f, 0.6f, 0.05f), white, w.goal); Stage.Box(V(TX(7) + 0.58f, 1.06f, 0.40f), V(0.34f, 0.22f, 0.03f), Stage.Glow(Stage.Hex(0xff4a3d), 0.5f), w.goal);
      w.chest = MakeChest(P); for (int i = 0; i < w.bits.Length; i++) { w.bits[i] = Stage.Box(Vector3.zero, i % 4 == 3 ? V(0.10f, 0.10f, 0.26f) : V(0.36f, 0.05f, 0.13f), i % 4 == 3 ? L(0x56607a, 0.5f) : i % 2 == 0 ? L(0xc27f3e, 0.15f) : L(0x9a5f2c, 0.15f), P).transform; foreach (var mr in w.bits[i].GetComponentsInChildren<MeshRenderer>()) mr.shadowCastingMode = ShadowCastingMode.On; }
      w.who = Fig("Character_4_1_1.fbx", 1.8f, P); return w; }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0xa6e0f7); Stage.sun.transform.rotation = Quaternion.Euler(50, -30, 0); Stage.sun.intensity = 1.2f; QualitySettings.shadowDistance = 45; idle = Stage.Clip(Stage.Find("Idle_A.fbx")); stroll = Stage.Clip(Stage.Find("Walk_A.fbx"));
      A = MakeTown(Vector3.zero, 7); B = MakeTown(V(80, 0, 0), 7); farmer = Fig("Character_7_1_1.fbx", 1.8f, A.root); low = Stage.AddCamera(new Rect(0, 0, 1, 0.5f), Stage.Hex(0xa6e0f7)); low.enabled = false; }
    // Puts the villager, the chest and the broken planks where they belong. rule 0: no chest, 1: nothing can be done (stuck), 2: break it, 3: shove it to a free tile.
    void Play(Town w, int rule, float free, float q, float t, float drop = 0) {
      var o = w.at; float p = rule == 1 ? Mathf.Min(free, STOP) : free; w.stuck = rule == 1 && free > STOP; w.done = p >= 6.999f; w.gone = rule == 2 && q > 0; w.pushes = 0; w.aside = false; float x = TX(p), y = DeckY(x);
      var c = w.chest; Vector3 cp = V(TX(3), DECK + drop, 0); float tilt = 0; bool pushing = false;
      if (rule == 3) { float h1 = Stage.Ease(Stage.Seg(p, STOP, STOP + 0.4f)), h2 = Stage.Ease(Stage.Seg(p, STOP + 1, STOP + 1.4f)), h3 = Stage.Ease(Stage.Seg(p, STOP + 2, STOP + 2.45f)); float cx = TX(3) + h1 + h2; cp = V(cx, Mathf.Lerp(Mathf.Max(DeckY(cx), 0.04f), 0, h3) + 0.10f * (Mathf.Sin(h1 * Mathf.PI) + Mathf.Sin(h2 * Mathf.PI)) + 0.16f * Mathf.Sin(h3 * Mathf.PI), -1.0f * h3); w.pushes = (p >= STOP ? 1 : 0) + (p >= STOP + 1 ? 1 : 0) + (p >= STOP + 2 ? 1 : 0); pushing = p > STOP - 0.2f && p < STOP + 2.3f; tilt = 14 * Mathf.Sin(h3 * Mathf.PI); w.aside = h3 > 0.98f; }
      c.root.gameObject.SetActive(rule != 0 && !w.gone); c.root.position = o + cp; c.root.rotation = Quaternion.Euler(tilt, 0, 0); c.lid.localRotation = Quaternion.identity; foreach (var g in c.gems) g.gameObject.SetActive(false); w.cp = o + cp;
      for (int i = 0; i < w.bits.Length; i++) { var b = w.bits[i]; b.gameObject.SetActive(w.gone); if (!w.gone) continue; float a = i * 2.399f, up = 2.4f + 0.5f * (i % 4), sp = 1.1f + 0.35f * (i % 3); var dir = V(0.35f + 0.55f * Mathf.Cos(a), 0, Mathf.Sin(a) * (i % 2 == 0 ? 0.22f : 1f)); float t1 = (up + Mathf.Sqrt(up * up + 19.6f * 0.22f)) / 9.8f; var land = V(TX(3), 0, 0) + dir * sp * t1; bool onDeck = Mathf.Abs(land.z) < 0.42f && land.x > -1.9f && land.x < 0.9f; float t2 = onDeck ? t1 : (up + Mathf.Sqrt(up * up + 19.6f * 0.62f)) / 9.8f, tt = Mathf.Min(q, t2); if (!onDeck && q > t2 + 0.05f) { b.gameObject.SetActive(false); continue; }
        b.position = o + V(TX(3), DECK + 0.25f + up * tt - 4.9f * tt * tt, 0) + dir * sp * tt; b.rotation = onDeck && q >= t2 ? Quaternion.Euler(0, a * 57.3f, 0) : Quaternion.Euler(tt * 420 + i * 40, a * 57.3f, tt * 300); if (onDeck && q >= t2) b.position = o + V(land.x, DECK + 0.03f, land.z); }
      var d = w.who;
      if (w.stuck) Pose(d, o + V(x - 0.04f + 0.05f * Mathf.Abs(Mathf.Sin(t * 7)), y, 0), V(1, 0, 0), stroll, t * 1.1f);
      else if (w.done) Pose(d, o + V(x, y, 0), V(0.3f, 0, 1), idle, t);
      else if (free <= 0.001f) Pose(d, o + V(x, y, 0), V(1, 0, -0.2f), idle, t);
      else Pose(d, o + V(x, y, 0), V(1, 0, 0), stroll, p * STRIDE);
      if (w.stuck) Turn(d, "Head", Vector3.up, 38 * Mathf.Sin(t * 3.2f));
      if (pushing) { float near = 1 - Stage.Seg(Vector3.Distance(o + cp, o + V(x, y, 0)), 0.95f, 1.35f); if (near > 0.01f) foreach (var h in new[] { "L", "R" }) { var to = o + cp + V(-0.36f, 0.50f, h == "R" ? -0.15f : 0.15f); Grip(d, h, Vector3.Lerp(d.b["Hand." + h].position, to, near), Vector3.down); } }
      if (w.done) { var hd = d.b["Head"].position; var side = (d.b["Arm.R"].position - d.b["Arm.L"].position).normalized; Grip(d, "R", hd + side * 0.40f + Vector3.up * (0.50f + 0.06f * Mathf.Sin(t * 10)), side); }
    }
    void Dots(Town w, float reveal, int redFrom) { for (int k = 0; k < N; k++) { bool on = k < reveal; w.dot[k].gameObject.SetActive(on); var col = k >= redFrom ? Stage.Hex(0xff4a3d) : Stage.Hex(0x19d3c5); w.dotM[k].SetColor("_BaseColor", col); w.dotM[k].SetColor("_EmissionColor", col * 0.9f); } w.goal.gameObject.SetActive(reveal > N - 0.5f); }
    void Water(Town w, float t) { for (int i = 0; i < w.wave.Length; i++) { float z = Mathf.Repeat(i * 2.3f - t * 0.7f, 14) - 5; if (Mathf.Abs(z) < 0.75f) z += 1.6f; w.wave[i].position = w.at + V(-1.5f + (i * 0.83f) % 2.2f, -0.24f, z); } }
    void Mood(Doll d, Vector3 at, Vector3 face, float sad, float glad, float t) {
      Pose(d, at, face, idle, t); float k = Mathf.Max(sad, glad); if (k < 0.01f) return; var hd = d.b["Head"].position; var mid = (d.b["Arm.L"].position + d.b["Arm.R"].position) / 2; foreach (var h in new[] { "L", "R" }) { var side = (d.b["Arm." + h].position - mid).normalized; var to = sad > glad ? hd + side * 0.26f + Vector3.up * (0.18f + 0.02f * Mathf.Sin(t * 13)) : hd + side * 0.42f + Vector3.up * (0.55f + 0.06f * Mathf.Sin(t * 11)); Grip(d, h, Vector3.Lerp(d.b["Hand." + h].position, to, k), side); } }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; float T = s.frames / 60f; bool d1 = n == "D1", d2 = n == "D2", d3 = n == "D3", d4 = n == "D4", d5 = n == "D5"; B.root.gameObject.SetActive(d5); low.enabled = d5; Stage.cam.rect = d5 ? new Rect(0, 0.5f, 1, 0.5f) : new Rect(0, 0, 1, 1); farmer.root.SetActive(d2 || d3 || d4); Water(A, t); var o = A.at; var fp = o + V(2.9f, 0, -3.0f); var ff = V(-0.9f, 0, 1);
      if (!d5) Stage.Look(o + V(0, 7.0f, -9.6f), o + V(0, 0.3f, 0.2f), 42);
      if (d1) {
        float reveal = N * Stage.Seg(u, 0.06f, 0.28f), free = 7 * Stage.Seg(u, 0.34f, 0.88f); Dots(A, reveal + (u > 0.28f ? 1 : 0), 99); Play(A, 0, free, 0, t); Stage.Val("min", free * STEP); Stage.Val("r", reveal); Stage.Val("arr", A.done ? 1 : 0); Stage.Val("go", free > 0.001f ? 1 : 0);
        if (Cross(u, 0.06f)) snd = "whoosh"; if (Cross(u, 0.34f)) snd = "soft"; if (Cross(u, 0.88f)) snd = "knock";
      }
      if (d2) {
        float min = 40 * Stage.Seg(u, 0.20f, 0.96f), free = Mathf.Min(7, min / STEP), drop = 2.6f * (1 - Stage.Ease(Stage.Seg(u, 0.03f, 0.13f))); Play(A, 1, free, 0, t, drop); Dots(A, 9, A.stuck ? 3 : 99); A.chest.root.localScale = Vector3.one * (u < 0.13f ? 1 : 1 + 0.10f * Mathf.Sin(Stage.Seg(u, 0.13f, 0.17f) * Mathf.PI));
        Mood(farmer, fp, ff, 0, 0, t); if (u < 0.16f) foreach (var h in new[] { "L", "R" }) Grip(farmer, h, farmer.b["Arm." + h].position + V(-0.35f, 0.25f, 0.35f), Vector3.down);
        Stage.Val("min", min); Stage.Val("stuck", A.stuck ? 1 : 0); Stage.Val("late", min > 30 ? 1 : 0); Stage.Val("drop", drop); if (Cross(u, 0.13f)) snd = "knock"; if (Cross(u, 0.20f + 0.76f * STOP * STEP / 40)) snd = "hit"; if (Cross(u, 0.20f + 0.76f * 30 / 40)) snd = "drum";
      }
      if (d3 || d4) {
        float a0 = 0.10f, a1 = d3 ? 0.78f : 0.80f, free = 7 * Stage.Seg(u, a0, a1), ub = a0 + (a1 - a0) * STOP / 7, q = (u - ub) * T; Play(A, d3 ? 2 : 3, free, q, t); Dots(A, 9, 99); float sad = d3 ? Stage.Ease(Stage.Seg(q, 0.25f, 0.6f)) : 0, glad = d4 && A.aside ? Stage.Ease(Stage.Seg(free, STOP + 2.45f, STOP + 3.0f)) : 0; Mood(farmer, fp, ff, sad, glad, t);
        Stage.Val("min", free * STEP); Stage.Val("gone", A.gone ? 1 : 0); Stage.Val("push", A.pushes); Stage.Val("aside", A.aside ? 1 : 0); Stage.Val("arr", A.done ? 1 : 0); Stage.Val("q", Mathf.Max(0, q));
        if (d3 && Cross(u, ub)) snd = "hit"; if (d4) for (int k = 0; k < 3; k++) if (Cross(u, a0 + (a1 - a0) * (STOP + k) / 7)) snd = k == 2 ? "whoosh" : "soft"; if (Cross(u, a1)) snd = "knock";
      }
      if (d5) {
        Water(B, t); float a0 = 0.06f, a1 = 0.64f, free = 7 * Stage.Seg(u, a0, a1), ub = a0 + (a1 - a0) * STOP / 7, q = (u - ub) * T; Play(A, 2, free, q, t); Play(B, 3, free, q, t); Dots(A, 9, 99); Dots(B, 9, 99);
        float open = Stage.Ease(Stage.Seg(u, 0.72f, 0.84f)); B.chest.lid.localRotation = Quaternion.Euler(105 * open, 0, 0); for (int i = 0; i < 3; i++) { B.chest.gems[i].gameObject.SetActive(open > 0.05f); B.chest.gems[i].localPosition = V((i - 1) * 0.2f, 0.42f + 0.30f * open + 0.05f * Mathf.Sin(t * 5 + i * 2), 0); }
        Vector3 from = V(0, 4.6f, -8.2f), look = V(0, 0.55f, 0.1f); Stage.Look(A.at + from, A.at + look, 26); low.transform.position = B.at + from; low.transform.LookAt(B.at + look); low.fieldOfView = 26;
        Stage.Mark("va", A.who.b["Head"].position + Vector3.up * 0.4f); Stage.Mark("ca", A.at + V(TX(3), DECK + 0.5f, 0)); Stage.Mark("vb", B.who.b["Head"].position + Vector3.up * 0.4f, low); Stage.Mark("cb", B.cp + V(0, 0.75f, 0), low);
        Stage.Val("min", free * STEP); Stage.Val("gone", A.gone ? 1 : 0); Stage.Val("arr", A.done ? 1 : 0); Stage.Val("open", open); Stage.Val("aside", B.aside ? 1 : 0); if (Cross(u, ub)) snd = "hit"; if (Cross(u, a1)) snd = "knock"; if (Cross(u, 0.72f)) snd = "whoosh";
      } else {
        Stage.Mark("v", A.who.b["Head"].position + Vector3.up * 0.42f); Stage.Mark("c", A.cp + V(0, 0.80f, 0)); Stage.Mark("g", o + V(TX(7), 0.1f, 0)); Stage.Mark("shop", o + V(TX(7), 2.45f, 2.0f)); Stage.Mark("home", o + V(TX(0), 2.6f, 2.45f)); Stage.Mark("w1", o + V(-0.5f, -0.25f, -1.3f)); Stage.Mark("w2", o + V(-0.5f, -0.25f, 2.9f)); Stage.Mark("s", o + V(TX(STOP), DECK, 0)); Stage.Mark("far", farmer.b["Head"].position + Vector3.up * 0.45f); Stage.Mark("k0", o + V(TX(0), 0.1f, 0)); Stage.Mark("b0", o + V(-2.0f, DECK, -0.5f)); Stage.Mark("b1", o + V(1.0f, DECK, -0.5f));
      }
      Stage.Txt("snd", snd);
    }
  }
}
