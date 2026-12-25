// 191 - Answers or rules: a gate opens when its switch is on. Written as a list of answers, only the prepared answer (the electric cube on the shelf) opens it. Written as rules
// (a source is electric, metal passes it on, the switch turns on when electricity reaches it), an arrow, a row of swords, shovels or a chain open it too, with nothing new written.
// Self-authored teaching model. The rules, the room and all sizes are ours, not the code or data of any commercial game. No commercial game code, art or sound.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep191 : IEpisode {
    const string LIB = "Assets/ThirdParty/YamyamAssetLibrary/", SWORD = LIB + "032-cute-dungeon-megapack/Dungeon Megapack/3d Models/Other/Sword_1.fbx"; const int NP = 10;
    class Doll { public GameObject root, body, ghost; public Transform[] gb; public Vector3 off; public Transform[] bones; public Quaternion[] rest; public Dictionary<string, Transform> b = new Dictionary<string, Transform>(); public float h; public Quaternion frame = Quaternion.identity; }
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    T Rig<T>(T d, GameObject body, float h, AnimationClip c) where T : Doll {
      d.root = body.transform.parent.gameObject; d.body = body; d.h = h; d.bones = body.GetComponentsInChildren<Transform>().Where(x => x != body.transform).ToArray(); if (c != null) { d.ghost = UnityEngine.Object.Instantiate(body, d.root.transform); foreach (var q in d.ghost.GetComponentsInChildren<Renderer>()) q.enabled = false; d.gb = d.ghost.GetComponentsInChildren<Transform>().Where(x => x != d.ghost.transform).ToArray(); Sample(d, c, 0); } var bb = Stage.BoundsOf(body); d.off = body.transform.position - new Vector3(bb.center.x, bb.min.y, bb.center.z); d.rest = d.bones.Select(x => x.localRotation).ToArray(); foreach (var x in d.bones) d.b[x.name] = x; foreach (var m in body.GetComponentsInChildren<SkinnedMeshRenderer>()) m.forceMatrixRecalculationPerRender = true; return d;
    }
    static void Sample(Doll d, AnimationClip c, float time) { c.SampleAnimation(d.ghost, time); for (int i = 0; i < d.bones.Length; i++) { d.bones[i].localPosition = d.gb[i].localPosition; d.bones[i].localRotation = d.gb[i].localRotation; d.bones[i].localScale = d.gb[i].localScale; } }
    void Pose(Doll d, Vector3 at, Vector3 face, AnimationClip c, float time, float hop = 0) {
      face.y = 0; for (int i = 0; i < d.bones.Length; i++) d.bones[i].localRotation = d.rest[i]; if (c != null) Sample(d, c, Mathf.Repeat(time, c.length - 0.01f)); var rot = Quaternion.LookRotation(face.sqrMagnitude < 1e-4f ? Vector3.back : face.normalized); d.frame = rot; if (c != null) rot *= Quaternion.Euler(0, -90, 0); d.body.transform.rotation = rot; d.body.transform.position = at + rot * d.off + Vector3.up * hop;
    }
    static void Turn(Doll d, string bone, Vector3 axis, float deg) { Transform b; if (d.b.TryGetValue(bone, out b)) b.rotation = Quaternion.AngleAxis(deg, d.frame * axis) * b.rotation; }
    static readonly Vector3 ST = V(-2.2f, 0, 0.4f), SW = V(0.9f, 0, 0.4f), GATE = V(2.75f, 0, 3.2f), HB = V(-1.25f, 0, -1.7f), HG = V(-0.55f, 0, 1.75f), HA = V(-1.2f, 0, -0.35f), HP = V(-0.1f, 0, -0.5f);
    static readonly Vector3 STT = ST + V(0, 0.84f, 0), SHELF = SW + V(0, 0.72f, -0.66f), CAP = SW + V(0, 1.14f, 0);
    static readonly string[] FILE = { SWORD, SWORD, SWORD, "Shovel_A.fbx", "Shovel_A.fbx", "Shovel_A.fbx", "Chain_1_1.fbx", SWORD, "Axe_1.fbx", "Shovel_A.fbx" };
    static readonly float[] LEN = { 1.25f, 1.25f, 1.25f, 1.25f, 1.25f, 1.25f, 2.45f, 1.25f, 1.25f, 1.25f };
    static readonly Vector3[] SPOT = { V(-1.25f, 0.03f, 0.45f), V(-0.555f, 0.03f, 0.35f), V(0.14f, 0.03f, 0.44f) }; static readonly float[] YAW = { 6, -7, 5 }, SETU = { 0.03f, 0.36f, 0.69f };
    const string UA = "Arm.", FA = "ForeArm."; const float FC = 150, FAIM = 120;
    class Thing { public int kind; public Vector3 a, b; public float r; public bool on, live; }   // kind 0 = source of electricity, 1 = passes it on (metal), 2 = the switch
    class Prop { public GameObject g, gl; }
    struct St { public Vector3 hero, face, cube, arA, arB, spark; public float carry, aim, run, pull; public bool arrow, sparkOn, bow, list, hit; public Vector3[] pp; public float[] py; public bool[] pon; }
    class Arena { public Transform root; public Vector3 o; public Doll hero; public GameObject cube, capOff, capOn, door, emOff, emOn, arS, arH, sparkObj, stOn; public LineRenderer wireOn, bowL, strL, flow; public LineRenderer[] arcs; public Prop[] props; public Thing[] th; }
    readonly Arena[] ar = new Arena[2]; AnimationClip idleF; Camera camT, camB;
    static float H(int n) { n = (n << 13) ^ n; return 1f - ((n * (n * n * 15731 + 789221) + 1376312589) & 0x7fffffff) / 1073741824f; }
    static float SegDist(Vector3 p1, Vector3 q1, Vector3 p2, Vector3 q2) {
      Vector3 d1 = q1 - p1, d2 = q2 - p2, r = p1 - p2; float a = Vector3.Dot(d1, d1), e = Vector3.Dot(d2, d2), f = Vector3.Dot(d2, r), s, t;
      if (a <= 1e-6f && e <= 1e-6f) return r.magnitude;
      if (a <= 1e-6f) { s = 0; t = Mathf.Clamp01(f / e); }
      else { float c = Vector3.Dot(d1, r);
        if (e <= 1e-6f) { t = 0; s = Mathf.Clamp01(-c / a); }
        else { float b = Vector3.Dot(d1, d2), den = a * e - b * b; s = den > 1e-6f ? Mathf.Clamp01((b * f - c * e) / den) : 0; t = (b * s + f) / e;
          if (t < 0) { t = 0; s = Mathf.Clamp01(-c / a); } else if (t > 1) { t = 1; s = Mathf.Clamp01((b - c) / a); } } }
      return ((p1 + d1 * s) - (p2 + d2 * t)).magnitude; }
    GameObject MakeProp(string file, float len, Transform P, string name, Material tint) {
      var g = Stage.Group(name); var m = Stage.Spawn(file.Contains("/") ? file : Stage.Find(file), Vector3.zero); var b = Stage.BoundsOf(m); float mx = Mathf.Max(b.size.x, b.size.y, b.size.z);
      if (b.size.y >= mx) m.transform.rotation = Quaternion.Euler(0, 0, 90) * m.transform.rotation; else if (b.size.z >= mx) m.transform.rotation = Quaternion.Euler(0, 90, 0) * m.transform.rotation;
      m.transform.localScale *= len / mx; b = Stage.BoundsOf(m); if (b.size.y > b.size.z * 1.2f) { m.transform.rotation = Quaternion.Euler(90, 0, 0) * m.transform.rotation; b = Stage.BoundsOf(m); }
      m.transform.position -= new Vector3(b.center.x, b.min.y, b.center.z); m.transform.SetParent(g.transform, true); Stage.Tint(m, tint); g.transform.SetParent(P, true); return g; }
    Arena Make(int id, Vector3 o) {
      var a = new Arena { o = o, root = Stage.Group("room" + id).transform }; a.root.position = o; var P = a.root;
      Material stone = L(0x8d939c, 0.15f), trim = L(0xc7a55c, 0.45f), wall = L(0x2a444f, 0.1f), dark = L(0x1c2f38, 0.15f);
      var fl = Stage.MeshObj(Stage.Disc(64), L(0x3a5059, 0.1f), P, "floor").transform; fl.localScale = V(34, 1, 34); fl.localPosition = V(0, -0.02f, 0);
      for (int i = -8; i <= 8; i++) { Stage.Box(V(i * 1.3f, 0, 0), V(0.05f, 0.02f, 14), L(0x2c3f47, 0.05f), P); Stage.Box(V(0, 0, i * 1.3f - 0.3f), V(26, 0.02f, 0.05f), L(0x2c3f47, 0.05f), P); }
      Stage.Box(V(0, 3, 3.65f), V(26, 6, 0.3f), wall, P); for (int k = -4; k <= 1; k++) { float x = k * 1.9f - 0.2f; Stage.Box(V(x, 2.2f, 3.47f), V(0.12f, 3.2f, 0.08f), dark, P); Stage.Box(V(x, 3.9f, 3.45f), V(0.5f, 0.1f, 0.06f), Stage.Glow(Stage.Hex(0x3fd0e0), 0.6f), P); }
      Stage.Box(V(-3.5f, 0.9f, 3.46f), V(9.5f, 0.1f, 0.08f), dark, P);
      // the gate: a slab that rises behind the wall above it, with a lit doorway behind
      Stage.Box(GATE + V(0, 1.35f, 0.3f), V(1.75f, 2.7f, 0.05f), Stage.Glow(Stage.Hex(0xffe2a0), 0.95f), P); a.door = Stage.Box(GATE + V(0, 1.36f, 0.1f), V(1.85f, 2.72f, 0.14f), L(0x6c7882, 0.3f), P);
      a.emOff = Stage.Prim(PrimitiveType.Cylinder, Vector3.zero, V(0.5f, 0.02f, 0.5f), Stage.Glow(Stage.Hex(0xff8a2a), 0.9f), a.door.transform); a.emOn = Stage.Prim(PrimitiveType.Cylinder, Vector3.zero, V(0.5f, 0.02f, 0.5f), Stage.Glow(Stage.Hex(0x3fb4ff), 1.1f), a.door.transform);
      foreach (var e in new[] { a.emOff, a.emOn }) { e.transform.position = o + GATE + V(0, 1.55f, 0.01f); e.transform.rotation = Quaternion.Euler(90, 0, 0); }
      Stage.Box(GATE + V(0, 4.35f, -0.1f), V(2.5f, 3.3f, 0.3f), wall, P); Stage.Box(GATE + V(0, 2.84f, -0.14f), V(2.62f, 0.26f, 0.42f), trim, P); foreach (float sx in new[] { -1f, 1f }) Stage.Box(GATE + V(sx * 1.1f, 1.4f, -0.12f), V(0.36f, 2.8f, 0.38f), stone, P);
      // the switch: stone base, a shelf for the cube in front, the lamp on top (orange = off, blue = on)
      Stage.Box(SW + V(0, 0.28f, 0), V(0.9f, 0.56f, 0.9f), stone, P); Stage.Box(SW + V(0, 0.58f, 0), V(0.98f, 0.06f, 0.98f), trim, P); Stage.Prim(PrimitiveType.Cylinder, SW + V(0, 0.68f, 0), V(0.5f, 0.07f, 0.5f), trim, P);
      Stage.Box(SW + V(0, 0.25f, -0.6f), V(0.5f, 0.5f, 0.3f), stone, P); Stage.Box(SW + V(0, 0.48f, -0.66f), V(0.62f, 0.06f, 0.46f), trim, P);
      a.capOff = Stage.Ball(CAP, 0.5f, Stage.Glow(Stage.Hex(0xff8a2a), 0.9f), P); a.capOn = Stage.Ball(CAP, 0.5f, Stage.Glow(Stage.Hex(0x3fb4ff), 1.15f), P); foreach (var c in new[] { a.capOff, a.capOn }) c.transform.localScale = V(0.62f, 0.86f, 0.62f);
      // the stand the cube starts on (metal: it passes the current on)
      Stage.Box(ST + V(0, 0.3f, 0), V(0.9f, 0.6f, 0.9f), stone, P); Stage.Box(ST + V(0, 0.61f, 0), V(0.98f, 0.05f, 0.98f), trim, P); Stage.Box(ST + V(0, 0.3f, -0.46f), V(0.5f, 0.1f, 0.02f), dark, P); a.stOn = Stage.Box(ST + V(0, 0.3f, -0.47f), V(0.5f, 0.1f, 0.02f), Stage.Glow(Stage.Hex(0x8dff6a), 1.5f), P);
      // the wire from the switch to the gate
      var w0 = Stage.Line(Stage.Flat(Stage.Hex(0x15232a)), 0.12f, P); var wp = new List<Vector3> { o + SW + V(0.45f, 0.03f, 0), o + V(GATE.x, 0.03f, SW.z), o + GATE + V(0, 0.03f, -0.1f) }; Stage.SetLine(w0, wp);
      a.wireOn = Stage.Line(Stage.Flat(Stage.Hex(0x7df0ff)), 0.08f, P); Stage.SetLine(a.wireOn, wp.Select(p => p + V(0, 0.03f, 0)).ToList());
      // the electric cube: a glowing core in a dark cage
      a.cube = Stage.Group("cube" + id, P); Stage.Box(Vector3.zero, Vector3.one * 0.3f, Stage.Glow(Stage.Hex(0x8dff6a), 1.7f), a.cube.transform); var cage = L(0x23272e, 0.4f);
      foreach (float x in new[] { -0.19f, 0.19f }) foreach (float y in new[] { -0.19f, 0.19f }) { Stage.Box(V(x, y, 0), V(0.05f, 0.05f, 0.43f), cage, a.cube.transform); Stage.Box(V(x, 0, y), V(0.05f, 0.43f, 0.05f), cage, a.cube.transform); Stage.Box(V(0, x, y), V(0.43f, 0.05f, 0.05f), cage, a.cube.transform); }
      a.arS = Stage.Rod(Vector3.zero, Vector3.right, 0.022f, L(0xd9c9a0, 0.2f), P); a.arH = Stage.Ball(Vector3.zero, 0.075f, Stage.Glow(Stage.Hex(0xd8ff5a), 2f), P); a.sparkObj = Stage.Ball(Vector3.zero, 0.2f, Stage.Glow(Stage.Hex(0xd8ff5a), 2f), P);
      a.bowL = Stage.Line(Stage.Flat(Stage.Hex(0x7a5230)), 0.07f, P); a.strL = Stage.Line(Stage.Flat(Stage.Hex(0xe8e8e8)), 0.02f, P); a.flow = Stage.Line(Stage.Flat(Stage.Hex(0xb6ff7a), true), 0.05f, P);
      a.arcs = new LineRenderer[6]; for (int i = 0; i < 6; i++) a.arcs[i] = Stage.Line(Stage.Flat(Stage.Hex(0xc8ff6a), true), 0.035f, P);
      Material metal = Stage.Lit(Stage.Hex(0xcfd8e2), 0.75f, 0.35f), hot = Stage.Glow(Stage.Hex(0x6fdcff), 0.85f); a.props = new Prop[NP]; for (int i = 0; i < NP; i++) a.props[i] = new Prop { g = MakeProp(FILE[i], LEN[i], P, "prop" + i, metal), gl = MakeProp(FILE[i], LEN[i], P, "live" + i, hot) };
      a.th = new Thing[5 + NP]; for (int i = 0; i < a.th.Length; i++) a.th[i] = new Thing();
      var hr = Stage.Group("hero" + id); var hbody = Stage.Place("Character_10_1_1.fbx", Vector3.zero, 1.62f, 0, hr.transform); a.hero = Rig(new Doll(), hbody, 1.62f, idleF); hr.transform.SetParent(P, true); return a;
    }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x16252c); Stage.sun.transform.rotation = Quaternion.Euler(42, 24, 0); Stage.sun.intensity = 1.1f; Stage.sun.color = Stage.Hex(0xe6f6ff); QualitySettings.shadowDistance = 40; idleF = Stage.Clip(Stage.Find("FightM_Idle.fbx"));
      ar[0] = Make(0, Vector3.zero); ar[1] = Make(1, V(80, 0, 0)); Debug.Log("[191] bones " + string.Join(" ", ar[0].hero.bones.Select(x => x.name)));
      camT = Stage.AddCamera(new Rect(0, 0.503f, 1, 0.497f), Stage.cam.backgroundColor); camB = Stage.AddCamera(new Rect(0, 0, 1, 0.497f), Stage.cam.backgroundColor);
      foreach (var c in new[] { camT, camB }) { var o = (c == camT ? ar[1] : ar[0]).o; c.fieldOfView = 17; c.transform.position = o + V(0.15f, 3.9f, -13.4f); c.transform.LookAt(o + V(0.15f, 1.15f, 0.6f)); c.enabled = false; }
    }
    // --- where everything is at a moment of a shot (plain arithmetic, so earlier moments can be asked for too) ---
    static void Carry(ref St s, float v, float runT) {
      float lift = Stage.Ease(Stage.Seg(v, 0, 0.12f)), q = Stage.Ease(Stage.Seg(v, 0.12f, 0.50f)), place = Stage.Ease(Stage.Seg(v, 0.52f, 0.72f)); s.hero = Vector3.Lerp(HA, HP, q); s.run = q > 0 && q < 1 ? runT : -1;
      s.face = q <= 0 ? V(ST.x - HA.x, 0, ST.z - HA.z) : q < 1 ? HP - HA : V(SHELF.x - HP.x, 0, SHELF.z - HP.z); s.carry = lift * (1 - place); s.aim = place * (1 - Stage.Ease(Stage.Seg(v, 0.78f, 0.92f)));
      var over = s.hero + V(0, 1.93f, 0); s.cube = v < 0.12f ? Vector3.Lerp(STT, HA + V(0, 1.93f, 0), lift) : place > 0 ? Vector3.Lerp(HP + V(0, 1.93f, 0), SHELF, place) : over; }
    static void Bow(ref St s, float v) {
      s.hero = HB; var c = HB + V(0, 1.28f, 0); s.face = V(CAP.x - c.x, 0, CAP.z - c.z).normalized; c += s.face * 0.62f; var dir = (CAP - c).normalized; s.bow = true; s.aim = Stage.Ease(Stage.Seg(v, 0, 0.25f)); s.arrow = v > 0.1f;
      float fl = Stage.Seg(v, 0.66f, 0.76f); s.pull = v < 0.66f ? Stage.Ease(Stage.Seg(v, 0.25f, 0.6f)) : 0; s.hit = v >= 0.76f;
      if (fl <= 0) { s.arA = c - dir * (0.15f + 0.35f * s.pull) - Vector3.up * 0.4f * (1 - s.aim); s.arB = s.arA + dir * 0.85f; } else { s.arB = Vector3.Lerp(c + dir * 0.5f, CAP - dir * 0.05f, fl); s.arA = s.arB - dir * 0.85f; } }
    static St Calc(int id, string n, float u, float len) {
      var s = new St { hero = HB, face = Vector3.right, cube = STT, run = -1, pp = new Vector3[NP], py = new float[NP], pon = new bool[NP], spark = V(0, 50, 0) };
      if (n == "D1") { s.list = true; if (u < 0.5f) Carry(ref s, u / 0.5f, u * len); else Bow(ref s, (u - 0.5f) / 0.36f); }
      else if (n == "D2") { s.sparkOn = true; s.hero = V(-0.75f, 0, -0.1f); float d = Stage.Ease(Stage.Seg(u, 0.26f, 0.46f)) * (1 - Stage.Ease(Stage.Seg(u, 0.84f, 0.97f))); s.spark = Vector3.Lerp(CAP + V(0, 3.4f, 0), CAP + V(0, 0.62f, 0), d); }
      else if (n == "D3") { if (id == 1) Carry(ref s, u / 0.66f, u * len); else Bow(ref s, u / 0.62f); }
      else if (n == "D4") { s.hero = HG; s.face = V(0, 0, -1); var hand = HG + V(0, 1.05f, -0.45f);
        for (int i = 0; i < 3; i++) { float u0 = 0.12f + 0.2f * i, fl = Stage.Seg(u, u0, u0 + 0.07f); s.pon[i] = u >= u0; s.pp[i] = Vector3.Lerp(hand, SPOT[i], Stage.Ease(fl)) + Vector3.up * 0.6f * Mathf.Sin(Mathf.PI * fl); s.py[i] = YAW[i]; s.aim = Mathf.Max(s.aim, Mathf.Sin(Mathf.PI * Stage.Seg(u, u0 - 0.05f, u0 + 0.06f))); } }
      else if (n == "D5") { s.hero = HG; s.face = V(0, 0, -1);
        for (int j = 0; j < 3; j++) { float uj = SETU[j]; if (u < uj || u > uj + 0.29f) continue; int first = j == 0 ? 3 : j == 1 ? 6 : 7, cnt = j == 1 ? 1 : 3;
          for (int i = 0; i < cnt; i++) { int p = first + i; float dn = Stage.Ease(Stage.Seg(u, uj + 0.012f * i, uj + 0.05f + 0.012f * i)), up = Stage.Ease(Stage.Seg(u, uj + 0.25f, uj + 0.29f)); s.pon[p] = true; s.pp[p] = (cnt == 1 ? V(-0.555f, 0.03f, 0.4f) : SPOT[i]) + Vector3.up * 3.6f * (1 - dn + up); s.py[p] = cnt == 1 ? 0 : YAW[i]; } } }
      return s; }
    // the rules: a thing touching something live becomes live. In "list" mode the gate asks only for its one prepared answer.
    static bool Solve(Arena a, St s) {
      var T = a.th; Action<Thing, int, Vector3, Vector3, float, bool> set = (x, k, p, q, r, on) => { x.kind = k; x.a = p; x.b = q; x.r = r; x.on = on; };
      set(T[0], 0, s.cube, s.cube, 0.30f, true); set(T[1], 1, ST, ST + V(0, 0.6f, 0), 0.45f, true); set(T[2], 2, SW, SW + V(0, 1.2f, 0), 0.45f, true); set(T[3], 0, s.arA, s.arB, 0.05f, s.arrow); set(T[4], 0, s.spark, s.spark, 0.30f, s.sparkOn);
      for (int i = 0; i < NP; i++) { var d = Quaternion.Euler(0, s.py[i], 0) * Vector3.right * (LEN[i] / 2); set(T[5 + i], 1, s.pp[i] - d, s.pp[i] + d, 0.12f, s.pon[i]); }
      foreach (var x in T) x.live = x.on && x.kind == 0; bool ch = true;
      while (ch) { ch = false; foreach (var x in T) { if (!x.on || x.live) continue; foreach (var y in T) if (y.live && SegDist(x.a, x.b, y.a, y.b) < x.r + y.r) { x.live = true; ch = true; break; } } }
      return s.list ? (s.cube - SHELF).magnitude < 0.3f : T[2].live; }
    // the gate rises over half a second once the switch is on and drops in a quarter of a second after it goes off (found by asking earlier frames)
    static float Open(Arena a, int id, string n, int f, float u, float du, float len, bool cur) {
      int run = 0; bool changed = false; while (run < 40 && f - run - 1 >= 0) { if (Solve(a, Calc(id, n, u - (run + 1) * du, len)) != cur) { changed = true; break; } run++; }
      float sec = run / 60f; return cur ? (changed || f - run - 1 < 0 ? Stage.Ease(Mathf.Clamp01(sec / 0.5f)) : 1) : changed ? 1 - Mathf.Clamp01(sec / 0.25f) : 0; }
    static void Arc(LineRenderer l, Vector3 p, Vector3 q, int seed, float amp) { var pts = new List<Vector3>(); for (int i = 0; i <= 7; i++) { float k = i / 7f, e = i == 0 || i == 7 ? 0 : amp; pts.Add(Vector3.Lerp(p, q, k) + V(H(seed + i * 3), H(seed + i * 3 + 1), H(seed + i * 3 + 2)) * e); } Stage.SetLine(l, pts); }
    void Show(Arena a, St s, bool on, float open, int f, float t) {
      var d = a.hero; Vector3 o = a.o; Pose(d, o + s.hero, s.face, idleF, t + 3, s.run >= 0 ? 0.05f * Mathf.Abs(Mathf.Sin(s.run * 9)) : 0);
      if (s.run >= 0) { float sw = Mathf.Sin(s.run * 9); Turn(d, "UpperLeg.L", Vector3.right, 38 * sw); Turn(d, "UpperLeg.R", Vector3.right, -38 * sw); }
      if (s.carry > 0.01f) foreach (var sd2 in new[] { "L", "R" }) { Turn(d, UA + sd2, Vector3.right, -165 * s.carry); Turn(d, FA + sd2, Vector3.right, FC * s.carry); }
      if (s.aim > 0.01f) foreach (var sd2 in new[] { "L", "R" }) { Turn(d, UA + sd2, Vector3.right, -80 * s.aim); Turn(d, FA + sd2, Vector3.right, FAIM * s.aim); }
      a.cube.transform.position = o + s.cube; a.cube.transform.rotation = Quaternion.identity; a.capOn.SetActive(on); a.capOff.SetActive(!on); a.emOn.SetActive(on); a.emOff.SetActive(!on); a.wireOn.enabled = on; a.stOn.SetActive(a.th[1].live);
      a.door.transform.position = o + GATE + V(0, 1.36f + 2.7f * open, 0.1f);
      a.arS.SetActive(s.arrow); a.arH.SetActive(s.arrow); if (s.arrow) { Stage.SetRod(a.arS, o + s.arA, o + s.arB, 0.022f); a.arH.transform.position = o + s.arB; }
      a.sparkObj.SetActive(s.sparkOn); a.sparkObj.transform.position = o + s.spark; int sd = f * 7 + 11; foreach (var l in a.arcs) l.positionCount = 0;
      if (s.bow) { var c = o + HB + V(0, 1.28f, 0) + s.face * 0.62f - Vector3.up * 0.4f * (1 - s.aim); var pts = new List<Vector3>(); for (int i = -6; i <= 6; i++) { float an = i / 6f * 1.05f; pts.Add(c + Vector3.up * 0.62f * Mathf.Sin(an) + s.face * 0.2f * (Mathf.Cos(an) - Mathf.Cos(1.05f))); }
        Stage.SetLine(a.bowL, pts); Stage.SetLine(a.strL, new List<Vector3> { pts[0], c - s.face * 0.35f * s.pull, pts[12] }); } else { a.bowL.positionCount = 0; a.strL.positionCount = 0; }
      // sparks: around the cube, around the bare spark, and where a live arrow has struck
      Arc(a.arcs[0], o + s.cube + V(-0.28f, 0.1f, -0.2f), o + s.cube + V(0.3f, -0.12f, -0.22f), sd, 0.12f);
      if (s.sparkOn) { Arc(a.arcs[1], o + s.spark + V(-0.3f, 0.2f, -0.1f), o + s.spark + V(0.3f, -0.25f, -0.1f), sd + 40, 0.16f); Arc(a.arcs[2], o + s.spark + V(0.25f, 0.25f, -0.1f), o + s.spark + V(-0.2f, -0.3f, -0.1f), sd + 80, 0.16f); }
      if (s.hit) { Arc(a.arcs[3], o + CAP + V(-0.5f, 0.3f, -0.35f), o + CAP + V(0.35f, -0.35f, -0.35f), sd + 120, 0.2f); Arc(a.arcs[4], o + CAP + V(0.4f, 0.45f, -0.35f), o + CAP + V(-0.3f, -0.3f, -0.35f), sd + 160, 0.2f); }
      if (on && !s.list) Arc(a.arcs[5], o + CAP + V(-0.3f, 0.5f, -0.33f), o + CAP + V(0.3f, -0.5f, -0.33f), sd + 200, 0.14f);
      float x1 = -99; for (int i = 0; i < NP; i++) { var p = a.props[i]; var th = a.th[5 + i]; bool lv = th.on && th.live; p.g.SetActive(s.pon[i] && !lv); p.gl.SetActive(s.pon[i] && lv);
        foreach (var g in new[] { p.g, p.gl }) { g.transform.position = o + s.pp[i]; g.transform.rotation = Quaternion.Euler(0, s.py[i], 0); } if (lv) x1 = Mathf.Max(x1, Mathf.Max(th.a.x, th.b.x)); }
      if (x1 > -50) { float x0 = ST.x + 0.45f, xe = on ? SW.x - 0.42f : x1; var pts = new List<Vector3>(); int m = Mathf.Max(2, Mathf.CeilToInt((xe - x0) / 0.14f)); for (int i = 0; i <= m; i++) pts.Add(o + V(Mathf.Lerp(x0, xe, i / (float)m), 0.46f + 0.1f * H(sd + 300 + i * 2), 0.4f + 0.06f * H(sd + 301 + i * 2))); Stage.SetLine(a.flow, pts); } else a.flow.positionCount = 0;
    }
    public void Frame(Shot s, int f, float u, float t) {
      string snd = "", n = s.name; float du = 1f / Mathf.Max(1, s.frames), len = s.frames / 60f; Func<float, bool> At = x => u >= x && u - du < x; bool split = n == "D3";
      ar[1].root.gameObject.SetActive(split); camT.enabled = camB.enabled = split;
      if (n == "D2") Stage.Look(V(1.25f, 3.7f, -7.3f), V(1.25f, 1.3f, 0.7f), 36); else if (!split) Stage.Look(V(0.15f, 4.5f, -9.9f), V(0.15f, 1.0f, 0.7f), 37); else Stage.Look(V(0, 300, -60), V(0, 330, -90), 30);
      for (int id = 0; id < (split ? 2 : 1); id++) { var a = ar[id]; var st = Calc(id, n, u, len); bool prev = f > 0 && Solve(a, Calc(id, n, u - du, len)), on = Solve(a, st); float open = Open(a, id, n, f, u, du, len, on); on = Solve(a, st); Show(a, st, on, open, f, t);
        var c = split ? (id == 1 ? camT : camB) : null; string k = id.ToString(); Stage.Mark("cap" + k, a.o + CAP, c); Stage.Mark("cube" + k, a.o + st.cube, c); Stage.Mark("gate" + k, a.o + GATE + V(0, 1.5f, 0), c); Stage.Mark("hero" + k, a.o + st.hero + V(0, 1.9f, 0), c); Stage.Mark("gap" + k, a.o + V(-0.555f, 0.1f, 0.4f), c);
        if (st.arrow) Stage.Mark("ar" + k, a.o + st.arB, c); if (st.sparkOn) Stage.Mark("sp" + k, a.o + st.spark, c);
        Stage.Val("on" + k, on ? 1 : 0); Stage.Val("open" + k, open); Stage.Val("hit" + k, st.hit ? 1 : 0); Stage.Val("live" + k, Enumerable.Range(0, NP).Count(i => a.th[5 + i].on && a.th[5 + i].live)); Stage.Val("put" + k, Enumerable.Range(0, NP).Count(i => st.pon[i]));
        if (on && !prev) snd = "soft"; if (st.hit && id == 0 && !Calc(id, n, u - du, len).hit) snd = snd == "" ? "psst" : snd; }
      if (n == "D1" && At(0.5f)) snd = "whoosh"; if (n == "D4" && snd == "") foreach (float x in new[] { 0.19f, 0.39f, 0.59f }) if (At(x)) snd = "knock"; if (n == "D5" && snd == "") foreach (float x in SETU) if (At(x + 0.05f)) snd = "knock";
      Stage.Val("list", n == "D1" ? 1 : 0); Stage.Val("part", n == "D1" && u >= 0.5f ? 1 : 0); Stage.Val("sols", 3 + SETU.Count(x => u >= x + 0.07f)); Stage.Val("setk", n == "D5" ? (u < SETU[1] ? 0 : u < SETU[2] ? 1 : 2) : -1); Stage.Txt("snd", snd);
    }
  }
}
