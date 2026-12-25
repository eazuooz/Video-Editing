// 195 - Why a swing hooked on a building at the side does not end in that building. A point on a taut line under gravity is stepped for real: hooked low at the side it is
// pulled into the wall. Then one thing changes per shot: the hook goes higher, the street gets narrower, the buildings push back. Each time the same start is stepped again.
// Self-authored teaching model: heights, widths, speeds and the size of the push are ours, not the code or data of any game.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep195 : IEpisode {
    const float G = 9.81f, DT = 1f / 600f, ZR = 14f, K = 50f, DEP = 5f, HH = 3.1f;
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
    static readonly Vector3 P0 = V(0, 9, 0), V0 = V(0, -1.5f, 11), FAR = V(0, -80, 0);
    class Cfg { public float W, H, k; public Cfg(float w, float h, float kk) { W = w; H = h; k = kk; } }
    static Cfg C(string n) { return n == "D1" ? new Cfg(10, 13, 0) : n == "D2" ? new Cfg(10, 21, 0) : n == "D3" ? new Cfg(8, 21, 0) : new Cfg(8, 21, K); }
    static string Prev(string n) { return n == "D2" ? "D1" : n == "D3" ? "D2" : n == "D4" ? "D3" : n; }
    static Vector3 Hook(float W, float H) { return V(W / 2, H, P0.z + 6); }
    static Material Ln(int c) { var m = Stage.Flat(Stage.Hex(c), false); m.renderQueue = 2450; return m; }
    static float F(float s) { float m = Mathf.Max(0, 1 - s); return m * m; }
    // one swing, stepped once per setting: positions, velocities and the sideways push at every step
    class Path { public List<Vector3> p = new List<Vector3>(), v = new List<Vector3>(); public List<float> push = new List<float>(); public bool hit; public float T, head, tilt; public Vector3 A; }
    static readonly Dictionary<string, Path> cache = new Dictionary<string, Path>();
    static Path Get(string n) {
      Path q; if (cache.TryGetValue(n, out q)) return q; q = new Path(); cache[n] = q; var c = C(n); q.A = Hook(c.W, c.H); Vector3 p = P0, v = V0; float len = (p - q.A).magnitude, t = 0; q.p.Add(p); q.v.Add(v); q.push.Add(0);
      while (t < 4) { float ax = 0; if (c.k > 0) { float R = c.W / 2; ax = c.k * (F((c.W / 2 + p.x) / R) - F((c.W / 2 - p.x) / R)); }
        v.x += ax * DT; v.y -= G * DT; p += v * DT; Vector3 d = p - q.A; float r = d.magnitude; if (r > len) { Vector3 nn = d / r; p = q.A + nn * len; float vr = Vector3.Dot(v, nn); if (vr > 0) v -= vr * nn; }
        t += DT; q.p.Add(p); q.v.Add(v); q.push.Add(ax); if (Mathf.Abs(p.x) >= c.W / 2 - 0.6f) { q.hit = true; break; } if (p.z - P0.z >= ZR) break; }
      q.T = t; q.head = Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg; q.tilt = Mathf.Atan2(q.A.x - P0.x, q.A.y - P0.y) * Mathf.Rad2Deg; return q;
    }
    Doll hero; AnimationClip stand; Transform rowR, rowL, road, hookB, hookRoof; LineRenderer rope, aim, trail, shade, ghost, drop; GameObject knot, flash, spot; Stage.ArrowObj arSide, arPush, arHead, arWay; Stage.ArrowObj[] wallAr = new Stage.ArrowObj[10]; List<Transform> floors = new List<Transform>();
    static readonly float[] HR = { 10, 13, 16, 12, 18, 14 }, HL = { 14, 11, 17, 13, 15, 12 };
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x152030); Stage.sun.transform.rotation = Quaternion.Euler(50, -32, 0); Stage.sun.intensity = 1.15f; Stage.sun.color = Stage.Hex(0xfff0dc); QualitySettings.shadowDistance = 120;
      stand = Stage.Clip(Stage.Find("Idle_A.fbx")); var P = Stage.Group("street").transform;
      Stage.Box(V(0, -0.1f, 13), V(60, 0.2f, 60), L(0x39424f, 0.1f), P); road = Stage.Box(V(0, 0.01f, 13), V(10, 0.04f, 46), L(0x252c36, 0.15f), P).transform;
      for (int k = 0; k < 14; k++) Stage.Box(V(0, 0.04f, -5 + k * 2.6f), V(0.16f, 0.03f, 1.3f), L(0xdfe6ee, 0.1f), P);
      rowR = Stage.Group("right", P).transform; rowL = Stage.Group("left", P).transform; int[] tone = { 0x5b6b82, 0x6f7fa0, 0x556178, 0x64728a, 0x50607a, 0x5e6c84 }; Material line = L(0x3a4658, 0.1f), top = L(0x8d9ab0, 0.15f);
      for (int side = 0; side < 2; side++) { var row = side == 0 ? rowR : rowL; float sx = side == 0 ? 1 : -1; var hs = side == 0 ? HR : HL;
        for (int k = 1; k < 6; k++) { float zc = -1 + k * 6, h = hs[k]; bool hook = side == 0 && k == 1; float hmax = hook ? 21 : h; var b = Stage.Box(V(sx * DEP / 2, h / 2, zc), V(DEP, h, 5.6f), L(tone[(k + side * 2) % 6], 0.2f), row).transform;
          var rf = Stage.Box(V(sx * DEP / 2, h + 0.12f, zc), V(DEP + 0.3f, 0.24f, 5.9f), top, row).transform; if (hook) { hookB = b; hookRoof = rf; }
          for (float y = 3; y < hmax - 0.5f; y += 3) { var fl = Stage.Box(V(sx * 0.03f, y, zc), V(0.1f, 0.5f, 5.0f), line, row).transform; if (hook) floors.Add(fl); } } }
      var hr = Stage.Group("hero"); var hbody = Stage.Place("Character_10_1_1.fbx", Vector3.zero, HH, 0, hr.transform); hero = Rig(new Doll(), hbody, HH, stand); hr.transform.SetParent(P, true);
      rope = Stage.Line(Ln(0xffffff), 0.12f, P); aim = Stage.Line(Ln(0x6fe3ff), 0.07f, P); trail = Stage.Line(Ln(0xffd34d), 0.22f, P);
      shade = Stage.Line(Ln(0xb98a2a), 0.12f, P); ghost = Stage.Line(Ln(0x8d9aa6), 0.12f, P);
      drop = Stage.Line(Ln(0xdfe6ee), 0.05f, P); spot = Stage.MeshObj(Stage.Disc(40), Ln(0xffd34d), P, "spot"); spot.transform.localScale = V(1.5f, 1, 1.5f);
      knot = Stage.Ball(Vector3.zero, 0.3f, Stage.Glow(Stage.Hex(0xffffff), 1.4f), P); flash = Stage.Ball(FAR, 0.5f, Stage.Glow(Stage.Hex(0xff5a4d), 1.6f), P);
      arSide = Stage.Arrow(Stage.Glow(Stage.Hex(0xff5a4d), 0.7f), P); arPush = Stage.Arrow(Stage.Glow(Stage.Hex(0x5fe08a), 0.7f), P); arHead = Stage.Arrow(Stage.Glow(Stage.Hex(0xffd34d), 0.7f), P); arWay = Stage.Arrow(Ln(0xffffff), P);
      for (int k = 0; k < 10; k++) wallAr[k] = Stage.Arrow(Stage.Glow(Stage.Hex(0x5fe08a), 0.5f), P);
      foreach (var n in new[] { "D1", "D2", "D3", "D4" }) { var q = Get(n); Debug.Log("[195] " + n + " time " + q.T.ToString("F2") + " x " + q.p[q.p.Count - 1].x.ToString("F2") + " heading " + q.head.ToString("F1") + " tilt " + q.tilt.ToString("F1") + " hit " + q.hit); }
    }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; var q = Get(n); var c = C(n); var pc = C(Prev(n)); bool first = n == "D1"; float up = u - 1f / Mathf.Max(1, s.frames);
      float a0 = first ? 0.10f : 0.27f, a1 = a0 + 0.07f, b1 = first ? 0.66f : 0.80f, chg = first ? 1 : Stage.Ease(Stage.Seg(u, 0.06f, 0.24f));
      float W = Mathf.Lerp(pc.W, c.W, chg), H = Mathf.Lerp(pc.H, c.H, chg), kk = Mathf.Lerp(pc.k, c.k, chg); Vector3 A = Hook(W, H);
      Stage.Look(V(0, 30f, -30f), V(0, 9.6f, 9f), 36);
      // the street as it is now: rows of buildings at the kerb, the hooked building at its present height
      rowR.localPosition = V(W / 2, 0, 0); rowL.localPosition = V(-W / 2, 0, 0); road.localScale = V(W, 0.04f, 46); hookB.localScale = V(DEP, H, 5.6f); hookB.localPosition = V(DEP / 2, H / 2, hookB.localPosition.z); hookRoof.localPosition = V(DEP / 2, H + 0.12f, hookRoof.localPosition.z);
      foreach (var fl in floors) fl.gameObject.SetActive(fl.localPosition.y < H - 0.5f);
      // where the swing is
      float sw = Stage.Seg(u, a1, b1), shoot = Stage.Ease(Stage.Seg(u, a0, a1)); int N = q.p.Count - 1, i = Mathf.Clamp(Mathf.RoundToInt(sw * N), 0, N); Vector3 p = q.p[i], v = q.v[i]; bool going = u >= a1, ended = sw >= 1, hooked = u >= a1;
      Vector3 dirRope = (A - p).normalized, fwd = V(v.x, 0, v.z).normalized, bodyUp = hooked ? dirRope : Vector3.Slerp(Vector3.up, dirRope, 0.35f * shoot);
      Pose(hero, p - Vector3.up * (0.62f * HH), fwd, stand, 0.2f); Turn(hero, "Arm.R", Vector3.right, -172); Turn(hero, "Arm.L", Vector3.right, -150); Turn(hero, "UpperLeg.L", Vector3.right, -42); Turn(hero, "Leg.L", Vector3.right, 70); Turn(hero, "UpperLeg.R", Vector3.right, -18); Turn(hero, "Leg.R", Vector3.right, 38);
      var tiltQ = Quaternion.FromToRotation(Vector3.up, bodyUp); float ang; Vector3 axis; tiltQ.ToAngleAxis(out ang, out axis); if (ang > 0.01f) hero.body.transform.RotateAround(p, axis, ang);
      Transform hb; Vector3 hand = hero.b.TryGetValue("Hand.R", out hb) ? hb.position : p + bodyUp * 1.2f;
      // the line: a thin aiming line while nothing is hooked, the real line once it is shot
      knot.transform.position = A; if (shoot <= 0) { Stage.SetLine(aim, new List<Vector3> { hand, A }); rope.positionCount = 0; } else { aim.positionCount = 0; Stage.SetLine(rope, new List<Vector3> { hand, Vector3.Lerp(hand, A, shoot) }); }
      var pts = new List<Vector3>(); var sh = new List<Vector3>(); for (int k = 0; k <= i; k += 6) { pts.Add(q.p[k]); sh.Add(V(q.p[k].x, 0.06f, q.p[k].z)); } pts.Add(p); sh.Add(V(p.x, 0.06f, p.z));
      if (i > 3) { Stage.SetLine(trail, pts); Stage.SetLine(shade, sh); } else { trail.positionCount = 0; shade.positionCount = 0; }
      if (!first) { var g = Get(Prev(n)); var old = new List<Vector3>(); for (int k = 0; k < g.p.Count; k += 6) old.Add(g.p[k]); old.Add(g.p[g.p.Count - 1]); Stage.SetLine(ghost, old); } else ghost.positionCount = 0;
      Vector3 gp = V(p.x, 0.09f, p.z); spot.transform.position = gp; Stage.SetLine(drop, new List<Vector3> { p - V(0, 1.2f, 0), gp });
      // forces drawn at the body: red = the sideways part of the line's pull, green = the push from the buildings
      float sideLen = 5.2f * dirRope.x; Vector3 chest = p + V(0, 0.1f, 0);
      if (going && !ended && Mathf.Abs(sideLen) > 0.15f) Stage.SetArrow(arSide, chest, chest + V(sideLen, 0, 0), 0.15f); else arSide.root.SetActive(false);
      float pushNow = q.push[i], pushLen = Mathf.Clamp(pushNow / K * 7f, -4, 4);
      if (going && !ended && Mathf.Abs(pushLen) > 0.15f) Stage.SetArrow(arPush, chest + V(0, -0.7f, 0), chest + V(pushLen, -0.7f, 0), 0.15f); else arPush.root.SetActive(false);
      for (int k = 0; k < 10; k++) { float sx = k < 5 ? 1 : -1, z = 1 + (k % 5) * 3.2f, lenA = 1.7f * (kk / K); if (lenA > 0.1f) Stage.SetArrow(wallAr[k], V(sx * (W / 2 - 0.15f), 8.2f, z), V(sx * (W / 2 - 0.15f - lenA), 8.2f, z), 0.1f); else wallAr[k].root.SetActive(false); }
      // the result: which way the body is flying at the end, against the way the street runs
      Vector3 hv = V(v.x, 0, v.z).normalized; float show = Stage.Ease(Stage.Seg(u, b1, b1 + 0.06f));
      Vector3 g2 = V(p.x, 0.16f, p.z); if (ended) { Stage.SetArrow(arWay, g2, g2 + V(0, 0, 7f * show), 0.1f); Stage.SetArrow(arHead, g2, g2 + hv * (7f * show), 0.17f); } else { arWay.root.SetActive(false); arHead.root.SetActive(false); }
      flash.transform.position = q.hit && ended ? V(c.W / 2 - 0.1f, p.y, p.z) : FAR; flash.transform.localScale = Vector3.one * (0.7f + 1.3f * Stage.Seg(u, b1, b1 + 0.08f)) * (1 - 0.6f * Stage.Seg(u, b1 + 0.08f, b1 + 0.2f));
      Stage.Mark("doll", p + V(0, 1.5f, 0)); Stage.Mark("p", p); Stage.Mark("hook", A); Stage.Mark("mid", (hand + A) * 0.5f); Stage.Mark("side", chest + V(sideLen, 0, 0)); Stage.Mark("pushT", chest + V(pushLen, -0.7f, 0)); Stage.Mark("headT", g2 + hv * 7.3f); Stage.Mark("wayT", g2 + V(0, 0, 7.3f)); Stage.Mark("spot", gp);
      Stage.Mark("wallR", V(W / 2, 8.2f, 13.8f)); Stage.Mark("wallL", V(-W / 2, 8.2f, 13.8f)); Stage.Mark("kerbR", V(W / 2, 0, -2)); Stage.Mark("kerbL", V(-W / 2, 0, -2)); Stage.Mark("roof", V(W / 2 + DEP / 2, H, P0.z + 6)); Stage.Mark("flash", V(c.W / 2, p.y, p.z));
      Stage.Val("tilt", Mathf.Atan2(A.x - P0.x, A.y - P0.y) * Mathf.Rad2Deg); Stage.Val("head", Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg); Stage.Val("x", p.x); Stage.Val("phase", ended ? 2 : going ? 1 : 0); Stage.Val("hit", q.hit && ended ? 1 : 0); Stage.Val("W", W); Stage.Val("H", H); Stage.Val("k", kk / K); Stage.Val("chg", chg); Stage.Val("shoot", shoot);
      Stage.Val("rate", q.T / Mathf.Max(0.01f, (b1 - a1) * s.frames / 60f)); Stage.Val("pushNow", Mathf.Abs(pushNow)); Stage.Val("sideNow", Mathf.Abs(dirRope.x));
      string[] all = { "D1", "D2", "D3", "D4" }; for (int k = 0; k < 4; k++) { var g = Get(all[k]); Stage.Val("h" + (k + 1), g.head); Stage.Val("t" + (k + 1), g.tilt); }
      if (up < a0 && u >= a0) snd = "psst"; if (up < a1 && u >= a1) snd = "whoosh"; if (up < b1 && u >= b1) snd = q.hit ? "hit" : "soft"; if (!first && up < 0.06f && u >= 0.06f) snd = "knock";
      Stage.Txt("snd", snd);
    }
  }
}
