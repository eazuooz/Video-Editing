// 192 - What "right" means once a target is chosen. Free: right is the screen's right, the hero runs past the enemy in a straight line. Target chosen: every step goes at a right
// angle to the line from hero to target and the line is then measured again, so the same held input draws a circle around the target; choosing another target moves the centre.
// Self-authored teaching model: positions are really stepped this way (no circle is drawn by formula). Speeds, distances and step sizes are ours, not the code or data of any game.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep192 : IEpisode {
    const int M = 1200;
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
    static readonly Vector3 H0 = V(-2.1f, 0, -1.1f), EA = V(0, 0, 1.0f), A5 = V(-1.9f, 0, 1.0f), B5 = V(2.1f, 0, 1.0f), H5 = V(-1.9f, 0, -0.9f), FAR = V(0, -50, 0);
    // one shot's motion, stepped once: where the hero is, which way it looks, which way the held input points, and what is chosen
    class Path { public Vector3[] p = new Vector3[M + 1], face = new Vector3[M + 1], dir = new Vector3[M + 1]; public Vector3[] lf = new Vector3[M + 1]; public int[] tg = new int[M + 1], step = new int[M + 1]; public bool[] go = new bool[M + 1]; public List<Vector3> ghostA = new List<Vector3>(), ghostB = new List<Vector3>(); public List<int> ghostAt = new List<int>(); public int i0, sw = -1; }
    static readonly Dictionary<string, Path> cache = new Dictionary<string, Path>();
    static Vector3 RightOf(Vector3 f) { return V(f.z, 0, -f.x); }
    static Vector3 Flat(Vector3 v) { v.y = 0; return v.sqrMagnitude < 1e-8f ? Vector3.forward : v.normalized; }
    static Vector3 Tg(string n, int k) { return n == "D5" ? (k == 1 ? B5 : A5) : EA; }
    static Path Get(string n) {
      Path q; if (cache.TryGetValue(n, out q)) return q; q = new Path(); cache[n] = q; Vector3 pos = n == "D5" ? H5 : H0, face = Vector3.forward; int tg = -1, step = 0; float travelled = 0;
      for (int i = 0; i <= M; i++) { float u = i / (float)M; Vector3 dir = Vector3.zero, lf = pos; bool go = false, own = false;
        if (n == "D1") { float m = Stage.Seg(u, 0.14f, 0.92f); pos = H0 + V(5.1f * m, 0, 0); go = m > 0 && m < 1; face = m > 0 ? Vector3.right : Vector3.forward; dir = Vector3.right; }
        else if (n == "D2") { tg = u >= 0.16f ? 0 : -1; float turn = Stage.Ease(Stage.Seg(u, 0.16f, 0.30f)); face = Vector3.Slerp(Vector3.forward, Flat(EA - H0), turn); dir = RightOf(face); }
        else if (n == "D3") { tg = 0; float slot = 0.215f, v = (u - 0.07f) / slot; int k = Mathf.Clamp(Mathf.FloorToInt(v), 0, 3); float w = v - k; if (v < 0) { face = Flat(EA - pos); dir = RightOf(face); }
          else if (v < 4) { if (step == k) { step = k + 1; q.ghostA.Add(pos); q.ghostB.Add(EA); q.ghostAt.Add(i + (int)(0.58f * slot * M)); stepFrom = pos; stepDir = RightOf(Flat(EA - pos)); stepFace = Flat(EA - pos); }
            float mv = Stage.Ease(Stage.Seg(w, 0.0f, 0.5f)), re = Stage.Ease(Stage.Seg(w, 0.58f, 0.9f)); pos = stepFrom + stepDir * 1.2f * mv; go = mv > 0 && mv < 1; Vector3 nf = Flat(EA - pos); face = Vector3.Slerp(stepFace, nf, re); dir = RightOf(face); if (w < 0.58f) { lf = stepFrom; own = true; } }
          else { face = Flat(EA - pos); dir = RightOf(face); } }
        else if (n == "D4" || n == "D5") { int i0 = (int)(0.07f * M), i1 = (int)(0.95f * M); float total = n == "D4" ? 2 * Mathf.PI * (H0 - EA).magnitude : 0.5f * Mathf.PI * 1.9f + 2 * Mathf.PI * 2.1f * 0.74f, ds = total / (i1 - i0);
          if (tg < 0) tg = 0; if (n == "D5" && tg == 0 && travelled >= 0.5f * Mathf.PI * 1.9f) { tg = 1; q.sw = i; }
          face = Flat(Tg(n, tg) - pos); dir = RightOf(face); if (i > i0 && i <= i1) { pos += dir * ds; travelled += ds; go = true; face = Flat(Tg(n, tg) - pos); dir = RightOf(face); } }
        q.p[i] = pos; q.lf[i] = own ? lf : pos; q.face[i] = face; q.dir[i] = dir; q.tg[i] = tg; q.step[i] = step; q.go[i] = go; }
      return q;
    }
    static Vector3 stepFrom, stepDir, stepFace;
    Doll hero; Doll[] en = new Doll[2]; AnimationClip idleF, runF, standF; LineRenderer trail, refL, oldTrail; LineRenderer[] ghosts = new LineRenderer[4]; Stage.ArrowObj arR, arS, arF; GameObject dot, ring; Transform yard;
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x16222c); Stage.sun.transform.rotation = Quaternion.Euler(52, 28, 0); Stage.sun.intensity = 1.15f; Stage.sun.color = Stage.Hex(0xeaf4ff); QualitySettings.shadowDistance = 60;
      idleF = Stage.Clip(Stage.Find("FightM_Idle.fbx")); runF = Stage.Clip(Stage.Find("Runing_A.fbx")); standF = Stage.Clip(Stage.Find("Idle_A.fbx")); yard = Stage.Group("yard").transform; var P = yard;
      var fl = Stage.MeshObj(Stage.Disc(72), L(0x3b4d5a, 0.1f), P, "floor").transform; fl.localScale = V(30, 1, 30); fl.localPosition = V(0, -0.02f, 0);
      for (int i = -9; i <= 9; i++) { Stage.Box(V(i * 1.2f, 0, 0), V(0.04f, 0.02f, 24), L(0x2d3d48, 0.05f), P); Stage.Box(V(0, 0, i * 1.2f), V(24, 0.02f, 0.04f), L(0x2d3d48, 0.05f), P); }
      // a low broken wall and pillars behind, so the yard has a back
      Material stone = L(0x77818c, 0.15f), dark = L(0x4d5964, 0.1f);
      for (int k = -4; k <= 4; k++) { float x = k * 2.3f; float h = 1.0f + 0.5f * Mathf.Abs(Mathf.Sin(k * 1.7f)); Stage.Box(V(x, h * 0.5f, 6.6f), V(2.2f, h, 0.5f), dark, P); if (k % 2 == 0) { Stage.Prim(PrimitiveType.Cylinder, V(x, 1.5f, 6.1f), V(0.5f, 1.5f, 0.5f), stone, P); Stage.Box(V(x, 3.1f, 6.1f), V(0.8f, 0.2f, 0.8f), stone, P); } }
      var hr = Stage.Group("hero"); var hbody = Stage.Place("Character_10_1_1.fbx", Vector3.zero, 1.9f, 0, hr.transform); hero = Rig(new Doll(), hbody, 1.9f, idleF); hr.transform.SetParent(P, true);
      int[] tint = { 0xb8554c, 0x7d62c4 }; string[] file = { "Character_10_2_3.fbx", "Character_10_2_5.fbx" };
      for (int k = 0; k < 2; k++) { var er = Stage.Group("enemy" + k); var eb = Stage.Place(file[k], Vector3.zero, 2.3f, 0, er.transform); Stage.Tint(eb, L(tint[k], 0.25f)); en[k] = Rig(new Doll(), eb, 2.3f, standF); er.transform.SetParent(P, true); }
      trail = Stage.Line(Stage.Flat(Stage.Hex(0xffd34d), false), 0.1f, P); oldTrail = Stage.Line(Stage.Flat(Stage.Hex(0x8d9aa6), false), 0.05f, P); refL = Stage.Line(Stage.Flat(Stage.Hex(0x6fe3ff), false), 0.065f, P);
      for (int k = 0; k < 4; k++) ghosts[k] = Stage.Line(Stage.Flat(Stage.Hex(0x4f8fa6), false), 0.03f, P);
      arR = Stage.Arrow(Stage.Glow(Stage.Hex(0xffd34d), 0.6f), P); arS = Stage.Arrow(Stage.Flat(Stage.Hex(0x9aa6b2), false), P); arF = Stage.Arrow(Stage.Glow(Stage.Hex(0x6fe3ff), 0.5f), P);
      dot = Stage.Ball(Vector3.zero, 0.11f, Stage.Glow(Stage.Hex(0xffffff), 1.6f), P); ring = Stage.MeshObj(Stage.Disc(48), Stage.Flat(Stage.Hex(0x2f6f86), false), P, "ring");
      Debug.Log("[192] quarter lap radius check " + (Get("D4").p[M] - EA).magnitude.ToString("F3") + " start " + (H0 - EA).magnitude.ToString("F3") + ", switch at " + Get("D5").sw + " of " + M);
    }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; var q = Get(n); int i = Mathf.Clamp(Mathf.RoundToInt(u * M), 0, M), ip = Mathf.Clamp(Mathf.RoundToInt((u - 1f / Mathf.Max(1, s.frames)) * M), 0, M); bool two = n == "D5";
      Stage.Look(V(0.4f, 9.6f, -9.8f), V(0.4f, 0, 0.7f), 37);
      Vector3 pos = q.p[i], face = q.face[i], dir = q.dir[i]; int tg = q.tg[i]; bool go = q.go[i], free = n == "D1";
      // the hero: runs facing its way when free, side-steps facing the target when one is chosen
      if (free) { Pose(hero, pos, face, go ? runF : idleF, go ? u * s.frames / 60f * 1.3f : t + 2); }
      else { Pose(hero, pos, face, idleF, t + 2, go ? 0.04f * Mathf.Abs(Mathf.Sin(u * s.frames / 60f * 11)) : 0); if (go) { float sw = Mathf.Sin(u * s.frames / 60f * 11); Turn(hero, "UpperLeg.L", Vector3.forward, 14 * sw); Turn(hero, "UpperLeg.R", Vector3.forward, 14 * sw); } }
      // enemies stand and turn to keep looking at the hero
      Vector3 a = Tg(n, 0), b = Tg(n, 1); Pose(en[0], a, Flat(pos - a), standF, t + 1); en[1].root.SetActive(two); if (two) Pose(en[1], b, Flat(pos - b), standF, t + 4);
      // the walked path so far
      int i0 = 0; var pts = new List<Vector3>(); for (int k = i0; k <= i; k += 4) pts.Add(q.p[k] + V(0, 0.035f, 0)); pts.Add(pos + V(0, 0.035f, 0)); if ((pts[pts.Count - 1] - pts[0]).sqrMagnitude > 0.01f) Stage.SetLine(trail, pts); else trail.positionCount = 0; oldTrail.positionCount = 0;
      // chosen target: a white dot on it, a disc under it, and the line from hero to it (the line grows in the shot that introduces it)
      bool has = tg >= 0; Vector3 T = has ? Tg(n, tg) : FAR; float grow = n == "D2" ? Stage.Ease(Stage.Seg(u, 0.30f, 0.52f)) : 1; dot.transform.position = has ? T + V(0, 1.62f, 0) - Flat(T - pos) * 0.34f : FAR; ring.transform.position = has ? T + V(0, 0.02f, 0) : FAR; ring.transform.localScale = V(1.7f, 1, 1.7f);
      if (has && grow > 0.01f) Stage.SetLine(refL, new List<Vector3> { q.lf[i] + V(0, 0.05f, 0), Vector3.Lerp(q.lf[i], T, grow) + V(0, 0.05f, 0) }); else refL.positionCount = 0;
      for (int k = 0; k < 4; k++) { if (n == "D3" && k < q.ghostAt.Count && i >= q.ghostAt[k]) Stage.SetLine(ghosts[k], new List<Vector3> { q.ghostA[k] + V(0, 0.03f, 0), q.ghostB[k] + V(0, 0.03f, 0) }); else ghosts[k].positionCount = 0; }
      // arrows on the floor: yellow = where the held "right" goes now, grey = the screen's right, blue = "forward" (toward the target)
      float ax = n == "D2" ? Stage.Ease(Stage.Seg(u, 0.56f, 0.70f)) : n == "D1" ? Stage.Ease(Stage.Seg(u, 0.02f, 0.12f)) * (1 - Stage.Ease(Stage.Seg(u, 0.84f, 0.92f))) : 1; Vector3 up = V(0, 0.07f, 0), from = pos + up + dir * 0.5f;
      if (ax > 0.02f) Stage.SetArrow(arR, from, from + dir * (1.6f * ax), 0.075f); else arR.root.SetActive(false);
      bool showS = n == "D2" && u >= 0.56f; if (showS) Stage.SetArrow(arS, pos + up + Vector3.right * 0.5f, pos + up + Vector3.right * (0.5f + 1.6f * ax), 0.045f); else arS.root.SetActive(false);
      bool showF = n == "D2" && u >= 0.56f; if (showF) Stage.SetArrow(arF, pos + up + face * 0.5f, pos + up + face * (0.5f + 1.3f * ax), 0.055f); else arF.root.SetActive(false);
      Stage.Mark("hero", pos + V(0, 2.15f, 0)); Stage.Mark("swp", q.sw >= 0 ? q.p[q.sw] : pos); Stage.Mark("foot", pos); Stage.Mark("ena", a + V(0, 2.6f, 0)); Stage.Mark("enb", b + V(0, 2.6f, 0)); Stage.Mark("tgt", has ? T + V(0, 1.62f, 0) - Flat(T - pos) * 0.34f : a + V(0, 1.62f, 0)); Stage.Mark("ctr", has ? T : a);
      Stage.Mark("mid", (q.lf[i] + (has ? T : a)) * 0.5f); Stage.Mark("tip", from + dir * 1.6f); Stage.Mark("tipS", pos + Vector3.right * 2.1f); Stage.Mark("tipF", pos + face * 1.8f);
      Stage.Val("lock", tg); Stage.Val("dist", (pos - (has ? T : a)).magnitude); Stage.Val("step", q.step[i]); Stage.Val("go", go ? 1 : 0); Stage.Val("ax", ax); Stage.Val("grow", grow); Stage.Val("sw", q.sw >= 0 && i >= q.sw ? 1 : 0);
      if (q.tg[ip] != tg && tg >= 0 && i != ip) snd = "soft"; if (n == "D3" && q.step[ip] != q.step[i]) snd = "knock"; if (n == "D1" && go && !q.go[ip]) snd = "whoosh"; if ((n == "D4") && go && !q.go[ip]) snd = "whoosh";
      Stage.Txt("snd", snd);
    }
  }
}
