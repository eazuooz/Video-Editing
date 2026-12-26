// 198 - Why a city full of snowy rooftops does not need a record of every trail. Three rooftops with snow that really sinks: the snow of a roof is a grid whose
// heights are read from that roof's record of how hard each spot was pressed. The record is drawn as a board behind the roof: black, a white cell where the snow was pressed.
// D1 one roof and its board. D2 a board for every roof in sight. D3 only the two roofs nearest the hero hold a board; the board of the roof left behind is wiped and
// carried to the next roof, and the trail it held is gone. D4 the hero comes back to the first roof: fresh snow.
// Self-authored teaching model: roof sizes, the number of boards, the nearest-two rule, the cell counts and the paths are ours, not the code or data of any game.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep198 : IEpisode {
    const float HH = 1.15f, RW = 2.6f, SN = 0.16f, DIP = 0.04f, R0 = 0.11f, R1 = 0.25f, BW = 2.0f, BY = 1.62f, LAG = 0.10f, FLYT = 0.5f;
    const int G = 32, C = 14, FARN = 14;
    static readonly float[] CX = { -3.0f, 0, 3.0f };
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
    // a path over the roofs (x, z). A hop between two roofs leaves no mark.
    class Way {
      public Vector2[] p; public bool[] hop; public float[] len; public float total;
      public Way(float[] xy, params int[] hops) { int n = xy.Length / 2; p = new Vector2[n]; for (int i = 0; i < n; i++) p[i] = new Vector2(xy[2 * i], xy[2 * i + 1]); hop = new bool[n - 1]; len = new float[n - 1];
        foreach (int h in hops) hop[h] = true; for (int i = 0; i < n - 1; i++) { len[i] = (p[i + 1] - p[i]).magnitude; total += len[i]; } }
      public float Upto(int seg) { float d = 0; for (int i = 0; i < seg; i++) d += len[i]; return d; }
      public Vector2 Pos(float s, out Vector2 dir, out float air) { air = 0; s = Mathf.Clamp(s, 0, total);
        for (int i = 0; i < len.Length; i++) { if (s <= len[i] || i == len.Length - 1) { float k = Mathf.Clamp01(s / len[i]); dir = (p[i + 1] - p[i]).normalized; if (hop[i]) air = Mathf.Sin(k * Mathf.PI); return Vector2.Lerp(p[i], p[i + 1], k); } s -= len[i]; }
        dir = Vector2.right; return p[p.Length - 1]; }
      public float Dist(Vector2 q, float s) { float best = 99;
        for (int i = 0; i < len.Length && s > 0; i++) { float l = Mathf.Min(s, len[i]);
          if (!hop[i]) { Vector2 a = p[i], ab = (p[i + 1] - p[i]) * (l / len[i]); float k = ab.sqrMagnitude < 1e-8f ? 0 : Mathf.Clamp01(Vector2.Dot(q - a, ab) / ab.sqrMagnitude); best = Mathf.Min(best, (q - (a + ab * k)).magnitude); }
          s -= len[i]; }
        return best; }
    }
    static readonly Way W1 = new Way(new float[] { -4.1f, -0.9f, -3.3f, -0.2f, -2.8f, 0.5f, -2.1f, 0.3f });
    static readonly Way W3 = new Way(new float[] { -2.1f, 0.3f, -1.9f, 0.25f, -1.1f, 0.2f, -0.5f, -0.5f, 0.5f, 0.4f, 1.1f, 0.0f, 1.9f, 0.05f, 2.6f, 0.5f, 3.5f, -0.3f, 3.7f, -0.3f }, 1, 5);
    static readonly Way W4 = new Way(new float[] { 3.7f, -0.3f, 2.8f, -0.8f, 1.9f, -0.6f, 1.1f, -0.6f, 0.0f, -0.9f, -1.1f, -0.7f, -1.9f, -0.7f, -2.5f, -0.2f, -3.4f, -0.6f }, 2, 5);
    struct Held { public Way w; public float s; public Held(Way w, float s) { this.w = w; this.s = s; } }
    readonly List<Held>[] hold = { new List<Held>(), new List<Held>(), new List<Held>() };
    // how hard the snow of roof k is pressed at the world point q: 1 on a trail, 0 away from it
    float Press(int k, Vector2 q) { float d = 99; foreach (var h in hold[k]) d = Mathf.Min(d, h.w.Dist(q, h.s)); return 1 - Stage.Ease(Stage.Seg(d, R0, R1)); }
    static Vector3 Slot(int k) { return V(CX[k], BY, RW / 2 + 0.34f); }
    Doll hero; AnimationClip idle, walk, run; Mesh[] snow = new Mesh[3]; Vector3[][] sv = new Vector3[3][]; Mesh[] cells = new Mesh[3]; GameObject[] board = new GameObject[3]; GameObject fly; GameObject[] far = new GameObject[FARN]; Vector3[] farAt = new Vector3[FARN];
    GameObject Board(string name, float size, bool withCells, int k, Transform P) {
      var g = Stage.Group(name, P); var T = g.transform; var fr = Stage.Glow(Stage.Hex(0xe9b949), 0.75f); var bk = L(0x05070b, 0); var po = L(0x8a93a3, 0.1f);
      Stage.Box(V(0, 0, 0.02f), V(size + 0.12f, size + 0.12f, 0.05f), fr, T); Stage.Box(V(0, 0, -0.01f), V(size, size, 0.05f), bk, T);
      if (withCells) { cells[k] = new Mesh(); cells[k].MarkDynamic(); var m = F(0xffffff); m.renderQueue = 2450; Stage.MeshObj(cells[k], m, T, "cells").transform.localPosition = V(0, 0, -0.045f);
        for (int i = -1; i <= 1; i += 2) Stage.Box(V(i * 0.8f, -(size / 2 + 0.06f) - (BY - size / 2 - 0.06f) / 2, 0.02f), V(0.05f, BY - size / 2 - 0.06f, 0.05f), po, T); }
      return g;
    }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x0f1826); Stage.sun.transform.rotation = Quaternion.Euler(36, 38, 0); Stage.sun.intensity = 1.2f; Stage.sun.color = Stage.Hex(0xe6efff); QualitySettings.shadowDistance = 90;
      idle = Stage.Clip(Stage.Find("Idle_A.fbx")); walk = Stage.Clip(Stage.Find("Walk_A.fbx")); run = Stage.Clip(Stage.Find("Runing_A.fbx")); var P = Stage.Group("city").transform;
      Stage.Box(V(0, -8.1f, 6), V(90, 0.2f, 90), L(0x0b1017, 0.05f), P);
      var wall = L(0x33405a, 0.2f); var roofTop = L(0x232b39, 0.1f); var white = L(0xf2f6fb, 0.08f); var win = Stage.Glow(Stage.Hex(0xffd88a), 0.9f);
      for (int k = 0; k < 3; k++) {
        Stage.Box(V(CX[k], -4.02f, 0), V(RW + 0.16f, 8, RW + 0.16f), wall, P); Stage.Box(V(CX[k], -0.01f, 0), V(RW, 0.02f, RW), roofTop, P);
        for (int i = -1; i <= 1; i += 2) { Stage.Box(V(CX[k], SN / 2, i * (RW / 2 + 0.04f)), V(RW + 0.16f, SN, 0.08f), white, P); Stage.Box(V(CX[k] + i * (RW / 2 + 0.04f), SN / 2, 0), V(0.08f, SN, RW), white, P); }
        for (int r = 0; r < 3; r++) for (int i = -1; i <= 1; i++) if ((k + r * 2 + i + 9) % 4 != 0) Stage.Box(V(CX[k] + i * 0.75f, -0.75f - r * 0.95f, -RW / 2 - 0.085f), V(0.34f, 0.46f, 0.02f), win, P);
        // the snow: a grid, one height for every corner
        sv[k] = new Vector3[(G + 1) * (G + 1)]; var tr = new int[G * G * 6]; int q = 0;
        for (int j = 0; j <= G; j++) for (int i = 0; i <= G; i++) sv[k][j * (G + 1) + i] = V(CX[k] - RW / 2 + RW * i / G, SN, -RW / 2 + RW * j / G);
        for (int j = 0; j < G; j++) for (int i = 0; i < G; i++) { int o = j * (G + 1) + i; tr[q++] = o; tr[q++] = o + G + 1; tr[q++] = o + 1; tr[q++] = o + 1; tr[q++] = o + G + 1; tr[q++] = o + G + 2; }
        snow[k] = new Mesh(); snow[k].MarkDynamic(); snow[k].vertices = sv[k]; snow[k].triangles = tr; snow[k].RecalculateNormals(); Stage.MeshObj(snow[k], white, P, "snow" + k);
        board[k] = Board("board" + k, BW, true, k, P); board[k].transform.position = Slot(k);
      }
      fly = Board("fly", BW, false, 0, P);
      for (int i = 0; i < FARN; i++) { int r = i / 7, c = i % 7; float x = -6.3f + c * 2.1f + (r == 1 ? 0.6f : 0), z = 4.9f + r * 3.1f, top = -0.7f - ((c * 7 + r * 3) % 4) * 0.3f;
        Stage.Box(V(x, top - 4, z), V(1.5f, 8, 1.5f), wall, P); Stage.Box(V(x, top + 0.06f, z), V(1.5f, 0.12f, 1.5f), white, P);
        for (int j = -1; j <= 1; j += 2) if ((i + j) % 3 != 0) Stage.Box(V(x + j * 0.35f, top - 0.6f, z - 0.76f), V(0.24f, 0.34f, 0.02f), win, P);
        farAt[i] = V(x, top + 0.12f + 0.7f, z + 0.5f); far[i] = Board("far" + i, 0.95f, false, 0, P); far[i].transform.position = farAt[i]; }
      var hr = Stage.Group("hero"); var hbody = Stage.Place("Character_10_1_1.fbx", Vector3.zero, HH, 0, hr.transform); hero = Rig(new Doll(), hbody, HH, idle); hr.transform.SetParent(P, true);
    }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; int N = Mathf.Max(2, s.frames); float w = (float)f / N, T = N / 60f;
      Vector3 c0 = V(-3.7f, 5.8f, -7.8f), a0 = V(-3.0f, 1.25f, 0.9f), c1 = V(0, 9.0f, -11.6f), a1 = V(0, 1.35f, 1.2f);
      float zoom = n == "D1" ? 0 : n == "D2" ? Stage.Ease(Stage.Seg(w, 0.02f, 0.24f)) : 1; Stage.Look(Vector3.Lerp(c0, c1, zoom), Vector3.Lerp(a0, a1, zoom), Mathf.Lerp(40, 37, zoom));
      for (int k = 0; k < 3; k++) hold[k].Clear();
      float[] have = { 1, 0, 0 }; float farShow = 0, farLast = -1; int cards = 1, from = -1, to = -1, on = 0; float flyK = 0, sd = 0, wSw = 2, fresh = 0, gone = 0; Way way = W1; bool moving = false;
      if (n == "D1") { float go = Stage.Seg(w, 0.12f, 0.82f); sd = W1.total * go; moving = go > 0 && go < 1; hold[0].Add(new Held(W1, sd - LAG)); if (f == At(N, 0.14f)) snd = "soft"; }
      if (n == "D2") { sd = W1.total; hold[0].Add(new Held(W1, 99)); have[1] = Stage.Ease(Stage.Seg(w, 0.26f, 0.31f)); have[2] = Stage.Ease(Stage.Seg(w, 0.33f, 0.38f)); cards = 1 + (w >= 0.26f ? 1 : 0) + (w >= 0.33f ? 1 : 0);
        farShow = 1; farLast = (w - 0.46f) / 0.028f; cards += Mathf.Clamp(Mathf.FloorToInt(farLast) + 1, 0, FARN); if (f == At(N, 0.26f) || f == At(N, 0.33f)) snd = "knock"; if (f == At(N, 0.46f)) snd = "whoosh"; }
      if (n == "D3" || n == "D4") {
        bool back = n == "D4"; way = back ? W4 : W3; float g0 = back ? 0.08f : 0.16f, g1 = back ? 0.80f : 0.86f; float go = Stage.Seg(w, g0, g1); sd = way.total * go; moving = go > 0 && go < 1;
        float sw = back ? way.Upto(4) : way.Upto(3) + 0.5f * way.len[3]; wSw = g0 + sw / way.total * (g1 - g0); int fSw = Mathf.CeilToInt(wSw * N), fLand = fSw + Mathf.RoundToInt(FLYT * 60); bool lifted = f >= fSw, landed = f >= fLand;
        from = back ? 2 : 0; to = back ? 0 : 2; flyK = lifted && !landed ? (f - fSw) / (FLYT * 60) : 0; gone = lifted ? 1 : 0;
        have[1] = 1; have[from] = lifted ? 0 : 1; have[to] = landed ? 1 : 0; cards = 2;
        if (!back) { float off = 1 - Stage.Ease(Stage.Seg(w, 0.03f, 0.10f)); farShow = off; farLast = 99; if (!landed) have[2] = Mathf.Max(have[2], off); if (w < 0.03f) cards = 3 + FARN; if (f == At(N, 0.03f)) snd = "soft"; }
        if (f == fSw) snd = "whoosh"; if (f == fLand) snd = "knock";
        float lag = sd - LAG;
        if (!back) { if (!lifted) { hold[0].Add(new Held(W1, 99)); hold[0].Add(new Held(W3, lag)); } hold[1].Add(new Held(W3, lag)); hold[2].Add(new Held(W3, lag)); }
        else { if (!lifted) { hold[2].Add(new Held(W3, 99)); hold[2].Add(new Held(W4, lag)); } hold[1].Add(new Held(W3, 99)); hold[1].Add(new Held(W4, lag)); hold[0].Add(new Held(W4, lag)); }
        if (f == 0) Debug.Log("[198] " + n + " frames " + N + " way " + way.total.ToString("F2") + " speed " + (way.total / ((g1 - g0) * T)).ToString("F2") + " per second, board leaves at frame " + fSw + " lands at " + fLand);
      }
      // the hero
      Vector2 dir; float air; Vector2 hp = way.Pos(sd, out dir, out air); on = hp.x < -1.5f ? 0 : hp.x < 1.5f ? 1 : 2; float speed = way.total / (((n == "D1") ? 0.70f : 0.70f) * T);
      Pose(hero, V(hp.x, SN - 0.07f, hp.y), V(dir.x, 0, dir.y), moving ? (n == "D1" ? walk : run) : idle, moving ? sd * (n == "D1" ? 1.25f : 0.55f) : t, air * 0.42f);
      if (n == "D4" && on == 0 && air <= 0) fresh = 1;
      // the snow and the boards read the same record
      Vector2 tip = hp;
      for (int k = 0; k < 3; k++) {
        bool any = hold[k].Count > 0; var v = sv[k];
        for (int i = 0; i < v.Length; i++) { float pr = any ? Press(k, new Vector2(v[i].x, v[i].z)) : 0; v[i].y = SN - (SN + DIP) * pr; }
        snow[k].vertices = v; snow[k].RecalculateNormals(); snow[k].RecalculateBounds();
        var cv = new List<Vector3>(); var ct = new List<int>(); float cs = BW / C, h = cs * 0.46f;
        if (any && have[k] > 0.5f) for (int j = 0; j < C; j++) for (int i = 0; i < C; i++) { var q = new Vector2(CX[k] - RW / 2 + RW * (i + 0.5f) / C, -RW / 2 + RW * (j + 0.5f) / C);
          if (Press(k, q) > 0.5f) { float x = -BW / 2 + cs * (i + 0.5f), y = -BW / 2 + cs * (j + 0.5f); int o = cv.Count; cv.Add(V(x - h, y - h, 0)); cv.Add(V(x - h, y + h, 0)); cv.Add(V(x + h, y + h, 0)); cv.Add(V(x + h, y - h, 0)); ct.Add(o); ct.Add(o + 1); ct.Add(o + 2); ct.Add(o); ct.Add(o + 2); ct.Add(o + 3); } }
        cells[k].Clear(); cells[k].SetVertices(cv); cells[k].SetTriangles(ct, 0); cells[k].RecalculateBounds();
        board[k].transform.position = Slot(k); board[k].transform.localScale = Vector3.one * Mathf.Max(0.0001f, have[k]); board[k].SetActive(have[k] > 0.01f);
        Stage.Mark("roof" + "ABC"[k], V(CX[k], SN, 0)); Stage.Mark("card" + "ABC"[k], Slot(k) + V(0, BW / 2 + 0.06f, 0)); Stage.Mark("side" + "ABC"[k], Slot(k) + V(0, 0, 0)); Stage.Val("have" + "ABC"[k], have[k] > 0.5f ? 1 : 0);
        Stage.Val("trail" + "ABC"[k], any ? 1 : 0);
      }
      bool flying = from >= 0 && flyK > 0; fly.SetActive(flying); Vector3 fp = Vector3.zero;
      if (flying) { float e = Stage.Ease(flyK); fp = Vector3.Lerp(Slot(from), Slot(to), e) + Vector3.up * Mathf.Sin(e * Mathf.PI) * 2.2f + V(0, 0, -0.3f * Mathf.Sin(e * Mathf.PI)); fly.transform.position = fp; fly.transform.localScale = Vector3.one * 0.9f; }
      for (int i = 0; i < FARN; i++) { float k = farLast >= 98 ? farShow : Stage.Ease(Mathf.Clamp01(farLast - i + 1)); far[i].SetActive(farShow > 0 && k > 0.01f); far[i].transform.localScale = Vector3.one * Mathf.Max(0.0001f, k); }
      Stage.Mark("hero", V(hp.x, SN + HH + 0.12f + air * 0.42f, hp.y)); Stage.Mark("feet", V(hp.x, SN, hp.y)); Stage.Mark("fly", fp + V(0, BW / 2 * 0.9f, 0)); Stage.Mark("far", V(0, 0.4f, 8.2f)); Stage.Mark("farL", farAt[0] + V(0, 0.6f, 0)); Stage.Mark("farR", farAt[6] + V(0, 0.6f, 0));
      Stage.Val("cards", cards); Stage.Val("w", w); Stage.Val("on", on); Stage.Val("flying", flying ? 1 : 0); Stage.Val("gone", gone); Stage.Val("fresh", fresh); Stage.Val("from", from); Stage.Val("to", to); Stage.Val("moving", moving ? 1 : 0);
      Stage.Txt("snd", snd);
    }
  }
}
