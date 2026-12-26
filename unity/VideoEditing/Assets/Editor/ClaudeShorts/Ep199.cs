// 199 - Why a replay saved before an update can stop working. A short fight is computed in whole numbers (millimetres, 60 ticks per second) from nothing but the recorded
// buttons of both sides. D1 records the buttons. D2 feeds them in again: same rule, same fight. D3 one number of the rule changes, the push of a hit goes from 90 to 110 cm.
// D4 the same buttons now lead to a different fight and a different winner. D5 the old rule is loaded again and the old result comes back.
// Self-authored teaching model: nothing of the outcome is staged, both fights come out of Sim(). Rules, distances and buttons are ours, not the code or data of any game.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep199 : IEpisode {
    const int WALK = 26, REACH = 820, BODY = 560, START = 7, PUNCH = 22, STUN = 30, PUSH = 10, EDGE = 2220, T = 360, OLD = 900, NEW = 1100; const float HH = 1.45f;
    static readonly int[][] walks = { new[] { 30, 67, 112, 144, 187, 221 }, new[] { 163, 173, 201, 239, 263, 304 } };
    static readonly int[][] punches = { new[] { 67, 144, 221 }, new[] { 173, 239, 304 } };
    class Doll { public GameObject root, body, ghost; public Transform[] gb; public Vector3 off; public Transform[] bones; public Quaternion[] rest; public Dictionary<string, Transform> b = new Dictionary<string, Transform>(); public float h; public Quaternion frame = Quaternion.identity; }
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static Material F(int c, float a = 1) { return Stage.Flat(Stage.Hex(c, a)); }
    static int At(int n, float u) { return Mathf.RoundToInt(u * n); }
    T Rig<T>(T d, GameObject body, float h, AnimationClip c) where T : Doll {
      d.root = body.transform.parent.gameObject; d.body = body; d.h = h; d.bones = body.GetComponentsInChildren<Transform>().Where(x => x != body.transform).ToArray(); if (c != null) { d.ghost = UnityEngine.Object.Instantiate(body, d.root.transform); foreach (var q in d.ghost.GetComponentsInChildren<Renderer>()) q.enabled = false; d.gb = d.ghost.GetComponentsInChildren<Transform>().Where(x => x != d.ghost.transform).ToArray(); Sample(d, c, 0); } var bb = Stage.BoundsOf(body); d.off = body.transform.position - new Vector3(bb.center.x, bb.min.y, bb.center.z); d.rest = d.bones.Select(x => x.localRotation).ToArray(); foreach (var x in d.bones) d.b[x.name] = x; foreach (var m in body.GetComponentsInChildren<SkinnedMeshRenderer>()) m.forceMatrixRecalculationPerRender = true; return d;
    }
    static void Sample(Doll d, AnimationClip c, float time) { c.SampleAnimation(d.ghost, time); for (int i = 0; i < d.bones.Length; i++) { d.bones[i].localPosition = d.gb[i].localPosition; d.bones[i].localRotation = d.gb[i].localRotation; d.bones[i].localScale = d.gb[i].localScale; } }
    void Pose(Doll d, Vector3 at, Vector3 face, AnimationClip c, float time, float hop = 0) {
      face.y = 0; for (int i = 0; i < d.bones.Length; i++) d.bones[i].localRotation = d.rest[i]; if (c != null) Sample(d, c, Mathf.Repeat(time, c.length - 0.01f)); var rot = Quaternion.LookRotation(face.sqrMagnitude < 1e-4f ? Vector3.back : face.normalized); d.frame = rot; if (c != null) rot *= Quaternion.Euler(0, -90, 0); d.body.transform.rotation = rot; d.body.transform.position = at + rot * d.off + Vector3.up * hop;
    }
    struct Ev { public int t, who, kind, dist; }   // kind 0 punch lands, 1 punch misses, 2 falls
    class Run { public int[][] x = { new int[T + 1], new int[T + 1] }, act = { new int[T + 1], new int[T + 1] }, k = { new int[T + 1], new int[T + 1] }; public List<Ev> ev = new List<Ev>(); }   // act 0 stand 1 walk 2 punch 3 hit 4 fall
    static Run Sim(int push) {
      var r = new Run(); int[] x = { -1330, 370 }, pt = { 0, 0 }, st = { 0, 0 }, kt = { 0, 0 }, fall = { 0, 0 }, act = { 0, 0 }; int[] steps = { 0, 0 };
      for (int t = 0; t <= T; t++) { int[] face = { x[1] > x[0] ? 1 : -1, x[0] > x[1] ? 1 : -1 };
        for (int i = 0; i < 2; i++) { act[i] = 0; if (fall[i] > 0) { fall[i]++; act[i] = 4; continue; }
          if (st[i] > 0) { st[i]--; act[i] = 3; } else if (pt[i] > 0) { pt[i]++; act[i] = 2; if (pt[i] > PUNCH) pt[i] = 0; } else if (punches[i].Contains(t)) { pt[i] = 1; act[i] = 2; }
          else { bool go = false; for (int q = 0; q < walks[i].Length; q += 2) if (t >= walks[i][q] && t < walks[i][q + 1]) go = true;
            if (go) { int nx = x[i] + (i == 0 ? 1 : -1) * WALK; act[i] = 1; steps[i]++; if (Math.Abs(nx - x[1 - i]) < BODY && fall[1 - i] == 0) nx = x[i]; x[i] = nx; } } }
        var hit = new List<int>();
        for (int i = 0; i < 2; i++) if (pt[i] == START && fall[i] == 0) { int d = Math.Abs(x[1 - i] - x[i]); bool ok = d <= REACH && fall[1 - i] == 0; r.ev.Add(new Ev { t = t, who = i, kind = ok ? 0 : 1, dist = d }); if (ok) hit.Add(1 - i); }
        foreach (int j in hit) { st[j] = STUN; pt[j] = 0; kt[j] = PUSH; act[j] = 3; }
        for (int j = 0; j < 2; j++) { if (kt[j] > 0) { x[j] -= face[j] * (push / PUSH); kt[j]--; } if (Math.Abs(x[j]) > EDGE && fall[j] == 0) { fall[j] = 1; r.ev.Add(new Ev { t = t, who = j, kind = 2 }); } }
        for (int j = 0; j < 2; j++) { r.x[j][t] = x[j]; r.act[j][t] = act[j]; r.k[j][t] = act[j] == 1 ? steps[j] : act[j] == 2 ? (pt[j] == 0 ? PUNCH : pt[j]) : act[j] == 3 ? STUN - st[j] : act[j] == 4 ? fall[j] : 0; } }
      return r;
    }
    Run was, now; Doll[] d = new Doll[2]; AnimationClip idle, walk, punch, hitc; float contact; GameObject[] spot = new GameObject[2]; GameObject flash; Material flashM;
    public void Build() {
      was = Sim(OLD); now = Sim(NEW);
      Stage.cam.backgroundColor = Stage.Hex(0x14202e); Stage.sun.transform.rotation = Quaternion.Euler(44, 24, 0); Stage.sun.intensity = 1.2f; Stage.sun.color = Stage.Hex(0xf2f5ff); QualitySettings.shadowDistance = 60;
      idle = Stage.Clip(Stage.Find("FightM_Idle.fbx")); walk = Stage.Clip(Stage.Find("Walk_A.fbx")); punch = Stage.Clip(Stage.Find("FightM_Punch_A.fbx")); hitc = Stage.Clip(Stage.Find("FightM_Hit_A.fbx")); var P = Stage.Group("arena").transform;
      // a floating arena: a slab, a coloured edge at both ends and rock below
      float W = EDGE / 1000f + 0.12f; Material slab = L(0x5b6b80, 0.15f), rock = L(0x36445a, 0.05f), rock2 = L(0x2b374a, 0.05f), line = L(0x6d7e94, 0.1f), end = Stage.Glow(Stage.Hex(0xe8794a), 0.55f);
      Stage.Box(V(0, -0.15f, 0), V(2 * W, 0.3f, 2.4f), slab, P); for (int i = -1; i <= 1; i += 2) Stage.Box(V(i * (W - 0.05f), 0.006f, 0), V(0.1f, 0.03f, 2.4f), end, P);
      for (int i = -4; i <= 4; i++) Stage.Box(V(i * 0.5f, 0.003f, 0), V(0.02f, 0.01f, 2.3f), line, P);
      Stage.Box(V(0, -0.55f, 0.1f), V(4.0f, 0.55f, 2.0f), rock, P); Stage.Box(V(0.2f, -1.05f, 0.1f), V(3.4f, 0.55f, 1.6f), rock2, P); Stage.Box(V(-0.1f, -1.5f, 0.1f), V(2.0f, 0.45f, 1.2f), rock, P);
      float[] fx = { -6.5f, 5.8f, -3.2f, 8.4f, 2.4f }, fy = { 0.6f, 1.8f, 3.3f, -0.8f, 4.2f }, fz = { 9, 12, 15, 10, 18 };
      for (int i = 0; i < 5; i++) { Stage.Box(V(fx[i], fy[i], fz[i]), V(2.6f, 0.25f, 1.6f), L(0x33445a, 0.1f), P); Stage.Box(V(fx[i], fy[i] - 0.35f, fz[i]), V(1.7f, 0.45f, 1.1f), L(0x243245, 0.05f), P); }
      string[] file = { "Character_10_1_1.fbx", "Character_10_2_3.fbx" };
      for (int i = 0; i < 2; i++) { var g = Stage.Group("fighter" + i); var b = Stage.Place(file[i], Vector3.zero, HH, 0, g.transform); if (i == 1) Stage.Tint(b, L(0xc2584e, 0.2f)); d[i] = Rig(new Doll(), b, HH, idle); g.transform.SetParent(P, true); }
      // where both stood in the recorded fight: a ring on the floor
      int[] col = { 0x5fe3c0, 0xffa08f };
      for (int i = 0; i < 2; i++) { spot[i] = Stage.Group("spot" + i, P); var o = F(col[i]); o.renderQueue = 2450; var n = F(0x3c4a5c); n.renderQueue = 2451; var q = Stage.MeshObj(Stage.Disc(48), o, spot[i].transform, "o").transform; q.localScale = V(0.46f, 1, 0.46f); q.localPosition = V(0, 0.014f, 0); q = Stage.MeshObj(Stage.Disc(48), n, spot[i].transform, "n").transform; q.localScale = V(0.37f, 1, 0.37f); q.localPosition = V(0, 0.016f, 0); }
      flashM = Stage.Glow(Stage.Hex(0xfff0b0), 1.6f); flash = Stage.Ball(Vector3.zero, 0.2f, flashM, P);
      // the moment of the clip at which the fist is farthest forward is the moment the rule checks the distance
      float best = -9; for (int i = 0; i <= 60; i++) { float q = punch.length * 0.98f * i / 60f; Pose(d[0], Vector3.zero, Vector3.right, punch, q); float m = d[0].bones.Max(b => b.position.x); if (m > best) { best = m; contact = q; } }
      Debug.Log("[199] punch clip " + punch.length.ToString("F2") + " s, fist farthest at " + contact.ToString("F2") + " s, " + best.ToString("F2") + " m");
      foreach (var r in new[] { was, now }) Debug.Log("[199] push " + (r == was ? OLD : NEW) + ": " + string.Join(", ", r.ev.Select(e => e.t + " " + (e.who == 0 ? "me" : "rival") + " " + (e.kind == 0 ? "lands " + e.dist : e.kind == 1 ? "misses " + e.dist : "falls"))));
    }
    static float X(Run r, int i, float tk) { int a = Mathf.Clamp(Mathf.FloorToInt(tk), 0, T), b = Mathf.Min(T, a + 1); return Mathf.Lerp(r.x[i][a], r.x[i][b], tk - a) / 1000f; }
    static float Tick(string n, float w) {
      if (n == "D1") return T * Stage.Seg(w, 0.04f, 0.92f); if (n == "D2") return T * Stage.Seg(w, 0.04f, 0.90f); if (n == "D3") return 104 * Stage.Seg(w, 0.36f, 0.72f);
      if (n == "D4") return w < 0.20f ? 104 + 40 * Stage.Seg(w, 0.02f, 0.18f) : w < 0.38f ? 144 + 15 * Stage.Seg(w, 0.18f, 0.38f) : 159 + (T - 159) * Stage.Seg(w, 0.38f, 0.94f); return T * Stage.Seg(w, 0.18f, 0.92f); }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; int N = Mathf.Max(2, s.frames); float w = (float)f / N, tk = Tick(n, w), tp = f == 0 ? -1 : Tick(n, (float)(f - 1) / N); bool alt = n == "D3" || n == "D4"; Run r = alt ? now : was; int ti = Mathf.Clamp(Mathf.FloorToInt(tk), 0, T);
      float zm = n == "D4" ? Stage.Ease(Stage.Seg(w, 0.10f, 0.19f)) * (1 - Stage.Ease(Stage.Seg(w, 0.38f, 0.47f))) : 0, mx = 0.5f * (now.x[0][150] + now.x[1][150]) / 1000f; Stage.Look(Vector3.Lerp(V(0, 2.3f, -8.9f), V(mx, 1.9f, -5.9f), zm), Vector3.Lerp(V(0, 1.05f, 0), V(mx, 0.92f, 0), zm), 40);
      Vector3[] at = new Vector3[2]; float[] yy = new float[2];
      for (int i = 0; i < 2; i++) { int act = r.act[i][ti], k = r.k[i][ti]; float fr = tk - ti, x = X(r, i, tk), y = 0, sgn = i == 0 ? 1 : -1;
        if (act == 4) { float dt = (k + fr) / 60f; y = -4.9f * dt * dt; x -= sgn * 0.8f * dt; }
        at[i] = V(x, y, 0); yy[i] = y; AnimationClip c = idle; float q = t + i * 0.37f;
        if (act == 1) { c = walk; q = (k + fr) / 60f * 1.5f; } else if (act == 2) { c = punch; float p = k + fr; q = p <= START ? contact * p / START : Mathf.Lerp(contact, punch.length * 0.97f, (p - START) / (PUNCH - START)); }
        else if (act == 3) { c = hitc; q = Mathf.Min(hitc.length * 0.95f, (k + fr) / STUN * hitc.length * 0.95f); } else if (act == 4) { c = hitc; q = hitc.length * 0.4f; }
        Pose(d[i], at[i], V(sgn, 0, 0), c, q); }
      // rings: where both stood at this tick when the fight was recorded
      for (int i = 0; i < 2; i++) { bool on = n != "D1" && was.act[i][ti] != 4; spot[i].SetActive(on); spot[i].transform.position = V(X(was, i, tk), 0, 0); Stage.Mark("spot" + i, V(X(was, i, tk), 0, -0.45f)); Stage.Mark("body" + i, at[i] + V(0, HH + 0.14f, 0)); }
      // events of this run up to now
      int lands = 0, miss = 0, fell = -1, lastMiss = -999; bool flashOn = false;
      foreach (var e in r.ev) { if (e.t > tk) continue; if (e.kind == 0) lands++; if (e.kind == 1 && e.who == 0) { miss++; if (lastMiss < 0) lastMiss = e.t; } if (e.kind == 2) fell = e.who;
        if (e.t > tp && !(n == "D4" && e.t <= 104)) snd = e.kind == 0 ? "hit" : "whoosh";
        if (e.kind == 0 && tk - e.t < 9) { flashOn = true; float g = (tk - e.t) / 9f; int o = 1 - e.who; float ox = r.x[o][Mathf.Max(0, e.t - 1)] / 1000f; flash.transform.position = V(ox - (o == 1 ? 0.2f : -0.2f), 0.92f, -0.25f); flash.transform.localScale = Vector3.one * Mathf.Lerp(0.2f, 0.6f, g) * (1 - g * g); } }
      flash.SetActive(flashOn);
      if (n == "D3" && f == At(N, 0.12f)) snd = "knock"; if (n == "D5" && f == At(N, 0.05f)) snd = "knock"; if ((n == "D1" || n == "D2") && f == At(N, 0.04f)) snd = "soft";
      float push = n == "D3" ? Mathf.Lerp(90, 110, Stage.Ease(Stage.Seg(w, 0.12f, 0.26f))) : n == "D4" ? 110 : n == "D5" ? Mathf.Lerp(110, 90, Stage.Ease(Stage.Seg(w, 0.05f, 0.14f))) : 90;
      Stage.Mark("from", V(0.37f, 0, -1.15f)); Stage.Mark("to90", V(1.27f, 0, -1.15f)); Stage.Mark("to110", V(1.47f, 0, -1.15f)); Stage.Mark("gapA", V(at[0].x + 0.60f, 0.55f, -0.3f)); Stage.Mark("gapB", V(at[1].x - 0.24f, 0.55f, -0.3f));
      Stage.Val("tick", tk); Stage.Val("push", push); Stage.Val("w", w); Stage.Val("lands", lands); Stage.Val("miss", miss); Stage.Val("sinceMiss", tk - lastMiss); Stage.Val("fell", fell);
      Stage.Txt("snd", snd);
    }
  }
}
