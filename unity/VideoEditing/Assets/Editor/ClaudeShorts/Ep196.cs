// 196 - Why ink on a wall adds nothing to the painted share, and what the wall is for. The stage is a floor, a wall and an upper floor cut into half-metre squares.
// Splats land one by one; a square is painted when its centre lies inside a splat. A camera straight above looks at the same stage, and the share is counted from the
// squares that camera can see (floor and upper floor, 360 in all). Wall squares exist and get painted, but from above they are edge-on.
// Self-authored teaching model: the stage, square size, splat sizes and counts are ours, not the code or data of any game.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep196 : IEpisode {
    const float HH = 2.3f, CELL = 0.5f, RD = 0.36f, GROW = 0.15f, FLY = 0.26f;
    const int NX = 20; static readonly int[] NJ = { 12, 6, 6 };   // rows of squares on the floor, the wall and the upper floor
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
    static readonly Vector3 FAR = V(0, -80, 0), STAND = V(0, 0, 0.75f), UP = V(0, 3, 6.55f);
    // a splat: when it lands (fraction of the shot, below zero = already there), which face (0 floor, 1 wall, 2 upper floor), where on that face and how wide
    struct Splat { public float u; public int face; public float a, b, r; public Splat(float u, int face, float a, float b, float r) { this.u = u; this.face = face; this.a = a; this.b = b; this.r = r; } }
    static Vector3 On(int face, float a, float b) { return face == 0 ? V(a, 0, b) : face == 1 ? V(a, b, 6) : V(a, 3, b); }
    static Vector2 Centre(int face, int i, int j) { return new Vector2(-5 + (i + 0.5f) * CELL, (j + 0.5f) * CELL + (face == 2 ? 6 : 0)); }
    static readonly float[,] FLOOR = { { 0, 2.0f }, { -1.4f, 2.6f }, { 1.4f, 2.6f }, { -2.6f, 3.6f }, { 0, 3.4f }, { 2.6f, 3.6f }, { -1.3f, 4.7f }, { 1.3f, 4.7f }, { 0, 5.5f } };
    static readonly float[,] WALL = { { -1.4f, 0.9f }, { 0, 0.9f }, { 1.4f, 0.9f }, { -1.4f, 2.1f }, { 0, 2.1f }, { 1.4f, 2.1f } };
    static readonly float[,] LEDGE = { { 0, 6.9f }, { -1.5f, 7.2f }, { 1.5f, 7.2f }, { -2.6f, 8.0f }, { 0, 8.2f }, { 2.6f, 8.0f } };
    static readonly float[,] MISS = { { -1.2f, 1.4f }, { 0.2f, 1.9f }, { 1.4f, 1.2f } }; static readonly float[] MISSU = { 0.42f, 0.56f, 0.70f };
    static void Add(List<Splat> l, float[,] pts, int face, float r, float u0, float du) { for (int k = 0; k < pts.GetLength(0); k++) l.Add(new Splat(u0 < 0 ? -1 : u0 + du * k, face, pts[k, 0], pts[k, 1], r)); }
    static List<Splat> Plan(string n) {
      var l = new List<Splat>();
      if (n == "D1") Add(l, FLOOR, 0, 1.0f, 0.22f, 0.066f);
      if (n == "D2") { Add(l, FLOOR, 0, 1.0f, -1, 0); Add(l, WALL, 1, 1.0f, 0.30f, 0.085f); }
      if (n == "D3") { Add(l, FLOOR, 0, 1.0f, -1, 0); Add(l, WALL, 1, 1.0f, -1, 0); }
      if (n == "D4") { Add(l, FLOOR, 0, 1.0f, -1, 0); Add(l, WALL, 1, 1.0f, 0.06f, 0.03f); Add(l, LEDGE, 2, 0.95f, 0.60f, 0.055f); }
      return l;
    }
    // for every square: the moment it first lies inside a splat (2 = never in this shot)
    class State { public List<Splat> splats; public float[][,] when = new float[3][,]; }
    static readonly Dictionary<string, State> cache = new Dictionary<string, State>();
    static State Get(string n) {
      State q; if (cache.TryGetValue(n, out q)) return q; q = new State(); cache[n] = q; q.splats = Plan(n);
      for (int f = 0; f < 3; f++) { q.when[f] = new float[NX, NJ[f]];
        for (int i = 0; i < NX; i++) for (int j = 0; j < NJ[f]; j++) { float w = 2; Vector2 c = Centre(f, i, j);
          foreach (var s in q.splats) if (s.face == f && (c - new Vector2(s.a, s.b)).magnitude <= s.r) w = Mathf.Min(w, s.u); q.when[f][i, j] = w; } }
      return q;
    }
    static int Count(State q, int face, float u) { int n = 0; for (int i = 0; i < NX; i++) for (int j = 0; j < NJ[face]; j++) if (q.when[face][i, j] <= u) n++; return n; }
    Doll hero; AnimationClip stand; Transform[][,] dot = new Transform[3][,]; GameObject[] shot = new GameObject[3]; GameObject blob; GameObject[] puff = new GameObject[3]; Camera top;
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x152030); Stage.sun.transform.rotation = Quaternion.Euler(52, 28, 0); Stage.sun.intensity = 1.15f; Stage.sun.color = Stage.Hex(0xfff0dc); QualitySettings.shadowDistance = 80;
      stand = Stage.Clip(Stage.Find("Idle_A.fbx")); var P = Stage.Group("yard").transform;
      Stage.Box(V(0, -0.5f, 4), V(70, 0.2f, 70), L(0x1a222d, 0.1f), P);
      Stage.Box(V(0, -0.2f, 3), V(10, 0.4f, 6), L(0x3d4859, 0.15f), P);                       // floor
      Stage.Box(V(0, 1.3f, 7.5f), V(10, 3.4f, 3), L(0x7483a0, 0.2f), P);                      // the block: its front is the wall, its top the upper floor
      Stage.Box(V(0, 3.0f, 7.5f), V(10, 0.02f, 3), L(0x4a586e, 0.15f), P);                    // upper floor
      Stage.Box(V(0, 3.02f, 6.03f), V(10, 0.06f, 0.06f), L(0xdfe6ee, 0.1f), P);               // edge of the upper floor
      var disc = Stage.Disc(18); var ink = L(0x8a3df0, 0.78f); var G = Stage.Group("ink", P).transform;
      for (int f = 0; f < 3; f++) { dot[f] = new Transform[NX, NJ[f]];
        for (int i = 0; i < NX; i++) for (int j = 0; j < NJ[f]; j++) { Vector2 c = Centre(f, i, j); var g = Stage.MeshObj(disc, ink, G, "d").transform;
          g.position = On(f, c.x, c.y) + (f == 1 ? V(0, 0, -0.02f) : V(0, 0.025f, 0)); if (f == 1) g.rotation = Quaternion.Euler(-90, 0, 0); g.localScale = Vector3.zero; dot[f][i, j] = g; } }
      for (int k = 0; k < 3; k++) { shot[k] = Stage.Ball(FAR, 0.15f, L(0x9a55ff, 0.8f), P); puff[k] = Stage.MeshObj(disc, L(0xcfd6e0, 0.1f), P, "puff"); puff[k].transform.rotation = Quaternion.Euler(-90, 0, 0); }
      blob = Stage.Ball(FAR, 0.5f, Stage.Glow(Stage.Hex(0xf3eaff), 1.1f), P);
      var hr = Stage.Group("hero"); var hbody = Stage.Place("Character_10_1_1.fbx", Vector3.zero, HH, 0, hr.transform); hero = Rig(new Doll(), hbody, HH, stand); hr.transform.SetParent(P, true);
      // the map: a camera straight above the same stage. The far side is at the top of the map and world x runs to the right, as in the main view.
      top = Stage.AddCamera(new Rect(0.655f, 0.105f, 0.29f, 0.278f), Stage.Hex(0x0d131b)); top.depth = 1; top.orthographic = true; top.orthographicSize = 4.6f;
      top.transform.position = V(0, 40, 4.5f); top.transform.rotation = Quaternion.LookRotation(Vector3.down, Vector3.forward);
    }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; float T = s.frames / 60f; var q = Get(n); float du = FLY / T;
      Stage.Look(V(-3.0f, 10.5f, -11.0f), V(0.0f, -0.2f, 2.6f), 48);
      // squares: grow when their first splat lands; in D3 the wall paint is taken away again
      float wipe = n == "D3" ? 1 - Stage.Ease(Stage.Seg(u, 0.10f, 0.24f)) : 1;
      for (int fc = 0; fc < 3; fc++) for (int i = 0; i < NX; i++) for (int j = 0; j < NJ[fc]; j++) { float w = q.when[fc][i, j]; float k = w > u ? 0 : w < 0 ? 1 : Stage.Ease((u - w) * T / GROW);
          if (fc == 1) k *= wipe; dot[fc][i, j].localScale = Vector3.one * (RD * k); }
      int nf = Count(q, 0, u), nl = Count(q, 2, u), nw = n == "D3" && wipe < 0.5f ? 0 : Count(q, 1, u);
      // where the figure is and what it aims at
      Vector3 at = STAND, face = Vector3.forward; bool swim = false; Vector3 bp = FAR; float lean = -70; int stage = 0;
      Vector3 aim = On(1, 0, 1.5f); var live = q.splats.Where(x => x.u >= 0).ToList();
      if (n == "D3") { live = new List<Splat>(); for (int k = 0; k < 3; k++) live.Add(new Splat(MISSU[k], 1, MISS[k, 0], MISS[k, 1], 0)); }
      if (n == "D4") { float a0 = 0.27f, a1 = 0.36f, a2 = 0.50f, a3 = 0.545f;
        if (u >= a0 && u < a3) { swim = true; stage = u < a1 ? 1 : u < a2 ? 2 : 3;
          bp = u < a1 ? Vector3.Lerp(V(0, 0.12f, 1.2f), V(0, 0.12f, 5.8f), Stage.Ease(Stage.Seg(u, a0, a1))) : u < a2 ? Vector3.Lerp(V(0, 0.15f, 5.86f), V(0, 2.95f, 5.86f), Stage.Seg(u, a1, a2)) : Vector3.Lerp(V(0, 3.12f, 6.0f), V(0, 3.12f, 6.5f), Stage.Seg(u, a2, a3)); }
        if (u >= a3) { at = UP; stage = 4; live = live.Where(x => x.face == 2).ToList(); } else live = live.Where(x => x.face == 1).ToList(); }
      // aim: slides from one target to the next
      if (live.Count > 0) { float fi = Mathf.Clamp((u - live[0].u) / Mathf.Max(1e-4f, (live[live.Count - 1].u - live[0].u) / Mathf.Max(1, live.Count - 1)), 0, live.Count - 1); int i0 = Mathf.FloorToInt(fi), i1 = Mathf.Min(live.Count - 1, i0 + 1);
        aim = Vector3.Lerp(On(live[i0].face, live[i0].a, live[i0].b), On(live[i1].face, live[i1].a, live[i1].b), Stage.Ease(fi - i0)); }
      Vector3 flat = aim - at; flat.y = 0; if (flat.sqrMagnitude > 0.01f) face = flat.normalized;
      bool firing = live.Count > 0 && u > live[0].u - du * 1.6f && u < live[live.Count - 1].u + du * 0.5f;
      if (swim) Pose(hero, FAR, face, stand, 0); else { Pose(hero, at, face, stand, t); if (firing) { Turn(hero, "Arm.R", Vector3.right, lean - 12 * Mathf.Clamp01((aim.y - at.y - 1.2f) / 2f)); Turn(hero, "ForeArm.R", Vector3.right, -10); } }
      blob.transform.position = swim ? bp : FAR; blob.transform.localScale = swim ? (stage == 2 ? V(0.8f, 0.8f, 0.24f) : V(0.8f, 0.24f, 0.8f)) : Vector3.one * 0.01f;
      // ink in the air: each ball leaves the hand and arrives exactly when its splat lands
      Vector3 right = Vector3.Cross(Vector3.up, face), muzzle = at + Vector3.up * (0.70f * HH) + face * 0.55f + right * 0.22f;
      for (int k = 0; k < 3; k++) { shot[k].transform.position = FAR; puff[k].transform.localScale = Vector3.zero; }
      for (int k = 0; k < live.Count; k++) { var sp = live[k]; float w = (u - (sp.u - du)) / du; Vector3 tg = On(sp.face, sp.a, sp.b);
        if (w >= 0 && w < 1 && !swim) shot[k % 3].transform.position = Vector3.Lerp(muzzle, tg, w) + Vector3.up * (0.75f * Mathf.Sin(Mathf.PI * w));
        if (Mathf.RoundToInt(sp.u * s.frames) == f) snd = n == "D3" ? "soft" : "psst";
        if (n == "D3") { float after = (u - sp.u) * T; if (after >= 0 && after < 0.45f) { shot[k % 3].transform.position = tg + V(0, -4.9f * after * after, -0.12f - 0.5f * after);
            puff[k].transform.position = tg + V(0, 0, -0.03f); puff[k].transform.localScale = Vector3.one * (0.42f * Mathf.Sin(Mathf.PI * Mathf.Clamp01(after / 0.4f))); } } }
      if (n == "D3" && f == Mathf.RoundToInt(0.10f * s.frames)) snd = "knock";
      if (n == "D4" && f == Mathf.RoundToInt(0.27f * s.frames)) snd = "whoosh";
      if (n == "D4" && f == Mathf.RoundToInt(0.545f * s.frames)) snd = "hit";
      // what the labels need
      Stage.Mark("head", at + Vector3.up * (HH + 0.25f)); Stage.Mark("blob", swim ? bp : at); Stage.Mark("wall", On(1, 0, 1.5f)); Stage.Mark("wallR", On(1, 3.4f, 1.6f)); Stage.Mark("wallL", On(1, -3.6f, 1.6f));
      Stage.Mark("floor", On(0, 0, 3.4f)); Stage.Mark("floorL", On(0, -4.1f, 0.7f)); Stage.Mark("ledgeL", On(2, -4.0f, 8.3f)); Stage.Mark("ledge", On(2, 0, 7.5f)); Stage.Mark("ledgeR", On(2, 3.6f, 7.5f)); Stage.Mark("wallTop", On(1, 0, 3));
      Stage.Mark("mFloor", On(0, 0, 3), top); Stage.Mark("mLedge", On(2, 0, 7.5f), top); Stage.Mark("mEdge", On(1, 5, 3), top); Stage.Mark("mEdgeL", On(1, -5, 3), top); Stage.Mark("mTL", V(-5, 3, 9), top); Stage.Mark("mBR", V(5, 0, 0), top);
      int total = NX * (NJ[0] + NJ[2]);
      Stage.Val("pct", 100f * (nf + nl) / total); Stage.Val("nf", nf); Stage.Val("nl", nl); Stage.Val("nw", nw); Stage.Val("total", total); Stage.Val("swim", swim ? stage : 0); Stage.Val("stage", stage); Stage.Val("wipe", wipe);
      Stage.Val("firing", firing ? 1 : 0); Stage.Val("first", live.Count > 0 ? live[0].u : 2); Stage.Val("last", live.Count > 0 ? live[live.Count - 1].u : 2);
      if (f == 0) Debug.Log("[196] " + n + " floor " + Count(q, 0, 1) + " wall " + Count(q, 1, 1) + " upper " + Count(q, 2, 1) + " of " + total + " -> " + (100f * (Count(q, 0, 1) + Count(q, 2, 1)) / total).ToString("F1") + "%");
      Stage.Txt("snd", snd);
    }
  }
}
