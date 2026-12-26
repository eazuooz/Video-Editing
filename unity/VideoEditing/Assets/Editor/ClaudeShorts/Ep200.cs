// 200 - How rewinding can bring back an exit that a photo erased. Every box of a small island is really split by the six planes of the photo's pyramid (convex clipping).
// D1 the photo is placed: what lies inside the pyramid is cut out and the photo's own space goes in. D2 the pieces were thrown away: rewinding only leaves a hole.
// D3 a copy of the whole island is saved again and again. D4 only what changed is written down: the pieces that were cut out. D5 rewinding puts them back in place.
// Self-authored teaching model: the island, the photo, the save interval and the way pieces are kept are ours, not the code or data of any game.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep200 : IEpisode {
    const float HH = 1.5f, TAN = 0.34f, NEAR = 0.75f, FAR = 7.0f; const int COPIES = 27;
    static readonly Vector3 EYE = new Vector3(-3.1f, 1.3f, 0), HERO = new Vector3(-3.3f, 0, 0), TRAY = new Vector3(0.0f, 3.5f, 2.6f);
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
    // a convex solid as a list of flat faces, and its split by a plane
    class Solid { public List<List<Vector3>> f = new List<List<Vector3>>(); public Vector3 Mid() { Vector3 s = Vector3.zero; int n = 0; foreach (var q in f) foreach (var p in q) { s += p; n++; } return s / Mathf.Max(1, n); } }
    static Solid Cube(Vector3 c, Vector3 s) { var o = new Solid(); Vector3 h = s / 2; for (int ax = 0; ax < 3; ax++) for (int sg = -1; sg <= 1; sg += 2) { int b = (ax + 1) % 3, d = (ax + 2) % 3; var q = new List<Vector3>(); int[,] k = { { -1, -1 }, { 1, -1 }, { 1, 1 }, { -1, 1 } };
        for (int i = 0; i < 4; i++) { var p = Vector3.zero; p[ax] = h[ax] * sg; p[b] = h[b] * k[i, 0]; p[d] = h[d] * k[i, 1]; q.Add(c + p); } o.f.Add(q); } return o; }
    static void Split(Solid s, Vector3 n, Vector3 at, out Solid inn, out Solid outt) {
      Solid A = new Solid(), B = new Solid(); var cut = new List<Vector3>(); const float E = 1e-4f;
      foreach (var q in s.f) { var a = new List<Vector3>(); var b = new List<Vector3>();
        for (int i = 0; i < q.Count; i++) { Vector3 p = q[i], r = q[(i + 1) % q.Count]; float dp = Vector3.Dot(p - at, n), dr = Vector3.Dot(r - at, n); if (dp >= -E) a.Add(p); if (dp <= E) b.Add(p); if (Mathf.Abs(dp) <= E) cut.Add(p);
          if ((dp > E && dr < -E) || (dp < -E && dr > E)) { var x = Vector3.Lerp(p, r, dp / (dp - dr)); a.Add(x); b.Add(x); cut.Add(x); } }
        if (a.Count > 2 && a.Any(p => Vector3.Dot(p - at, n) > E)) A.f.Add(a); if (b.Count > 2 && b.Any(p => Vector3.Dot(p - at, n) < -E)) B.f.Add(b); }
      inn = A.f.Count > 0 ? A : null; outt = B.f.Count > 0 ? B : null; if (inn == null || outt == null) return;
      var u = new List<Vector3>(); foreach (var p in cut) if (!u.Any(x => (x - p).sqrMagnitude < 1e-7f)) u.Add(p); if (u.Count < 3) return;
      Vector3 m = Vector3.zero; foreach (var p in u) m += p; m /= u.Count; Vector3 e1 = (u[0] - m).normalized, e2 = Vector3.Cross(n, e1); u = u.OrderBy(p => Mathf.Atan2(Vector3.Dot(p - m, e2), Vector3.Dot(p - m, e1))).ToList(); A.f.Add(new List<Vector3>(u)); B.f.Add(new List<Vector3>(u));
    }
    static Mesh Make(IEnumerable<Solid> ss, Vector3 org) { var v = new List<Vector3>(); var nn = new List<Vector3>(); var t = new List<int>();
      foreach (var s in ss) { Vector3 mid = s.Mid(); foreach (var q in s.f) { Vector3 n = Vector3.zero; for (int i = 1; i + 1 < q.Count; i++) n += Vector3.Cross(q[i] - q[0], q[i + 1] - q[0]); n = n.normalized; Vector3 c = Vector3.zero; foreach (var p in q) c += p; c /= q.Count; bool flip = Vector3.Dot(n, c - mid) < 0; if (flip) n = -n; int o = v.Count;
          foreach (var p in q) { v.Add(p - org); nn.Add(n); } for (int i = 1; i + 1 < q.Count; i++) { t.Add(o); if (flip) { t.Add(o + i + 1); t.Add(o + i); } else { t.Add(o + i); t.Add(o + i + 1); } } } }
      var m = new Mesh(); m.SetVertices(v); m.SetNormals(nn); m.SetTriangles(t, 0); m.RecalculateBounds(); return m; }
    static Vector3[,] Planes() { Vector3 d = Vector3.right, u = Vector3.up, r = Vector3.forward; var p = new Vector3[6, 2]; // normals point into the pyramid
      p[0, 0] = d; p[0, 1] = EYE + d * NEAR; p[1, 0] = -d; p[1, 1] = EYE + d * FAR; p[2, 0] = (u + d * TAN).normalized; p[3, 0] = (-u + d * TAN).normalized; p[4, 0] = (r + d * TAN).normalized; p[5, 0] = (-r + d * TAN).normalized; for (int i = 2; i < 6; i++) p[i, 1] = EYE; return p; }
    static bool Carve(Solid s, out Solid inside, out List<Solid> rest) { rest = new List<Solid>(); var P = Planes(); Solid cur = s; for (int i = 0; i < 6; i++) { Solid a, b; Split(cur, P[i, 0], P[i, 1], out a, out b); if (b != null) rest.Add(b); if (a == null) { inside = null; return false; } cur = a; } inside = cur; return true; }
    class Part { public GameObject whole, left, piece; public Vector3 mid; public bool cut; }
    readonly List<Part> parts = new List<Part>(); readonly List<GameObject> photoIn = new List<GameObject>(); int cutN; Vector3 pieceMid; Transform world, inner; GameObject photo, handPhoto; LineRenderer[] ray = new LineRenderer[8]; GameObject[] copy = new GameObject[COPIES]; GameObject tray; Doll hero; AnimationClip idle, run;
    void Add(Vector3 c, Vector3 s, Material m) { var b = Cube(c, s); var p = new Part(); Solid ins; List<Solid> rest; p.cut = Carve(b, out ins, out rest); p.whole = Stage.MeshObj(Make(new[] { b }, Vector3.zero), m, world, "whole");
      if (p.cut) { p.mid = ins.Mid(); p.left = rest.Count > 0 ? Stage.MeshObj(Make(rest, Vector3.zero), m, world, "left") : null; p.piece = Stage.MeshObj(Make(new[] { ins }, p.mid), m, world, "piece"); cutN++; pieceMid += p.mid; } parts.Add(p); }
    void AddIn(Vector3 c, Vector3 s, Material m) { Solid ins; List<Solid> rest; if (Carve(Cube(c, s), out ins, out rest)) photoIn.Add(Stage.MeshObj(Make(new[] { ins }, Vector3.zero), m, inner, "in")); }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x17283a); Stage.sun.transform.rotation = Quaternion.Euler(48, 32, 0); Stage.sun.intensity = 1.2f; Stage.sun.color = Stage.Hex(0xfff4e4); QualitySettings.shadowDistance = 60;
      idle = Stage.Clip(Stage.Find("Idle_A.fbx")); run = Stage.Clip(Stage.Find("Runing_A.fbx")); world = Stage.Group("world").transform; inner = Stage.Group("inner").transform;
      Material g1 = L(0x5fae7a, 0.05f), g2 = L(0x529a6c, 0.05f), st = L(0xd9cbb2, 0.1f), wall = L(0x3f86b0, 0.1f), wall2 = L(0x3677a0, 0.1f), red = L(0xd2654a, 0.2f), dark = L(0x4a3a46, 0.2f), glow = Stage.Glow(Stage.Hex(0x6df0ff), 1.0f), wood = L(0xa8734a, 0.1f), leaf = L(0x3f8f55, 0.05f);
      for (int i = 0; i < 9; i++) for (int j = 0; j < 5; j++) Add(V(-4 + i, -0.2f, -2 + j), V(0.98f, 0.4f, 0.98f), j == 2 ? st : (i + j) % 2 == 0 ? g1 : g2);
      for (int i = 0; i < 4; i++) Add(V(-1.5f + i * 1.6f, 0.45f + 0.12f * (i % 2), 2.25f), V(1.5f, 0.9f + 0.24f * (i % 2), 0.4f), i % 2 == 0 ? wall : wall2);
      Add(V(2.0f, 0.06f, 0), V(1.3f, 0.12f, 1.5f), dark, 0); Add(V(2.0f, 0.95f, -0.62f), V(0.3f, 1.7f, 0.22f), red); Add(V(2.0f, 0.95f, 0.62f), V(0.3f, 1.7f, 0.22f), red); Add(V(2.0f, 1.9f, 0), V(0.36f, 0.24f, 1.6f), red); Add(V(2.0f, 0.95f, 0), V(0.08f, 1.64f, 1.0f), glow);
      Add(V(3.3f, 0.35f, 1.0f), V(0.6f, 0.7f, 0.6f), wood); Add(V(3.3f, 0.95f, 1.0f), V(0.75f, 0.5f, 0.75f), leaf); Add(V(-1.2f, 0.3f, -1.6f), V(0.6f, 0.6f, 0.6f), wood); Add(V(-1.2f, 0.8f, -1.6f), V(0.72f, 0.42f, 0.72f), leaf); Add(V(0.9f, 0.25f, 1.6f), V(0.9f, 0.5f, 0.5f), wood);
      pieceMid /= Mathf.Max(1, cutN);
      // the space inside the photo: grey, like a black-and-white picture
      Material a1 = L(0xbfc3c7, 0.05f), a2 = L(0x8d9297, 0.05f), a3 = L(0xe2e4e6, 0.05f);
      for (int i = 0; i < 6; i++) for (int j = 0; j < 5; j++) AddIn(V(-0.5f + i, -0.2f, -2 + j), V(0.98f, 0.4f, 0.98f), (i + j) % 2 == 0 ? a1 : a2);
      for (int k = -1; k <= 1; k++) { AddIn(V(3.2f, 1.1f, k * 1.05f), V(0.35f, 2.2f, 0.35f), a3); } AddIn(V(3.2f, 2.3f, 0), V(0.5f, 0.3f, 3.0f), a2); AddIn(V(1.7f, 0.25f, -0.7f), V(0.9f, 0.5f, 0.6f), a2); AddIn(V(1.8f, 0.7f, -0.7f), V(0.5f, 0.4f, 0.4f), a3);
      // the photo in the hand
      photo = Stage.Group("photo"); Stage.Box(Vector3.zero, V(0.03f, 2 * NEAR * TAN + 0.10f, 2 * NEAR * TAN + 0.10f), L(0xf4f4f2, 0.1f), photo.transform); Stage.Box(V(-0.02f, 0, 0), V(0.02f, 2 * NEAR * TAN, 2 * NEAR * TAN), L(0x9ba0a5, 0.05f), photo.transform); Stage.Box(V(-0.035f, -0.14f, 0), V(0.01f, 0.2f, 0.5f), L(0xd5d8da, 0.05f), photo.transform); for (int k = -1; k <= 1; k++) Stage.Box(V(-0.04f, 0.02f, k * 0.15f), V(0.01f, 0.3f, 0.05f), L(0xeef0f1, 0.05f), photo.transform);
      photo.transform.position = EYE + V(NEAR, 0, 0); for (int i = 0; i < 8; i++) ray[i] = Stage.Line(F(0xffd34d), 0.035f, null);
      var mini = Make(new[] { Cube(Vector3.zero, Vector3.one) }, Vector3.zero);
      for (int c = 0; c < COPIES; c++) { copy[c] = Stage.Group("copy" + c); foreach (var p in parts) { var g = UnityEngine.Object.Instantiate(p.whole, copy[c].transform); g.transform.localPosition = Vector3.zero; } copy[c].transform.localScale = Vector3.one * 0.115f; copy[c].transform.position = V(-3.9f + (c % 9) * 1.12f, 2.75f + (c / 9) * 0.68f, 3.2f); }
      tray = Stage.Group("tray"); tray.transform.position = TRAY; Stage.Box(V(0, -0.62f, 0), V(4.4f, 0.08f, 1.0f), L(0xe9b949, 0.1f), tray.transform); for (int i = -1; i <= 1; i += 2) Stage.Box(V(i * 2.2f, -0.45f, 0), V(0.08f, 0.42f, 1.0f), L(0xe9b949, 0.1f), tray.transform);
      var hr = Stage.Group("hero"); var hb = Stage.Place("Character_10_1_1.fbx", Vector3.zero, HH, 0, hr.transform); hero = Rig(new Doll(), hb, HH, idle);
      Debug.Log("[200] boxes " + parts.Count + ", cut by the photo " + cutN + ", photo boxes " + photoIn.Count);
    }
    void Add(Vector3 c, Vector3 s, Material m, int unused) { Add(c, s, m); }
    // piece i on its way: 0 in place, 1 on the tray
    Vector3 OnTray(int i, int n) { return TRAY + V(-1.95f + 3.9f * (i + 0.5f) / n, -0.33f + 0.10f * (i % 3), -0.25f + 0.25f * (i % 3)); }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; int N = Mathf.Max(2, s.frames); float w = (float)f / N; Stage.Look(V(-3.0f, 5.3f, -9.6f), V(0.35f, 1.45f, 0.3f), 41);
      float rays = 0, cut = 0, lift = 0, inside = 0, toTray = 0, hole = 0, copies = 0, trayOn = 0, rew = 0, gone = 0, walkOut = 0; bool photoOn = true;
      if (n == "D1") { rays = Stage.Ease(Stage.Seg(w, 0.10f, 0.34f)) * (1 - Stage.Seg(w, 0.80f, 0.88f)); cut = w >= 0.42f ? 1 : 0; lift = Stage.Ease(Stage.Seg(w, 0.42f, 0.62f)); gone = Stage.Ease(Stage.Seg(w, 0.62f, 0.72f)); inside = Stage.Ease(Stage.Seg(w, 0.70f, 0.82f)); photoOn = w < 0.70f; if (f == At(N, 0.10f)) snd = "whoosh"; if (f == At(N, 0.42f)) snd = "hit"; if (f == At(N, 0.80f)) snd = "knock"; }
      if (n == "D2") { cut = 1; gone = 1; rew = w >= 0.14f && w < 0.50f ? 1 : 0; inside = 1 - Stage.Ease(Stage.Seg(w, 0.18f, 0.42f)); photoOn = w >= 0.44f; hole = w >= 0.52f ? 1 : 0; if (f == At(N, 0.14f)) snd = "whoosh"; if (f == At(N, 0.52f)) snd = "drum"; }
      if (n == "D3") { copies = Mathf.Clamp(Mathf.FloorToInt((w - 0.10f) / 0.030f) + 1, 0, COPIES); if (f == At(N, 0.10f)) snd = "soft"; if (f == At(N, 0.40f)) snd = "soft"; if (f == At(N, 0.70f)) snd = "soft"; }
      if (n == "D4") { trayOn = Stage.Ease(Stage.Seg(w, 0.02f, 0.10f)); cut = w >= 0.22f ? 1 : 0; toTray = Stage.Seg(w, 0.22f, 0.66f); inside = Stage.Ease(Stage.Seg(w, 0.66f, 0.76f)); photoOn = w < 0.66f; rays = Stage.Seg(w, 0.10f, 0.20f) * (1 - Stage.Seg(w, 0.60f, 0.66f)); if (f == At(N, 0.22f)) snd = "hit"; if (f == At(N, 0.66f)) snd = "knock"; }
      if (n == "D5") { trayOn = 1 - Stage.Ease(Stage.Seg(w, 0.62f, 0.70f)); rew = w >= 0.06f && w < 0.62f ? 1 : 0; inside = 1 - Stage.Ease(Stage.Seg(w, 0.10f, 0.22f)); toTray = 1 - Stage.Seg(w, 0.20f, 0.58f); cut = w < 0.60f ? 1 : 0; photoOn = w >= 0.22f && w < 0.72f; walkOut = Stage.Seg(w, 0.72f, 0.94f); if (f == At(N, 0.06f)) snd = "whoosh"; if (f == At(N, 0.60f)) snd = "knock"; if (f == At(N, 0.94f)) snd = "drum"; }
      int k = 0, moved = 0; foreach (var p in parts) { if (!p.cut) { p.whole.SetActive(true); continue; } p.whole.SetActive(cut < 0.5f); if (p.left != null) p.left.SetActive(cut > 0.5f);
        float q = Mathf.Clamp01(toTray * (cutN + 6) / 6f - k / 6f); q = Stage.Ease(q); bool show = cut > 0.5f && gone < 0.99f; p.piece.SetActive(show); if (q > 0.98f) moved++;
        Vector3 at = Vector3.Lerp(p.mid, OnTray(k, cutN), q) + Vector3.up * Mathf.Sin(q * Mathf.PI) * 0.9f + Vector3.up * lift * 1.7f; p.piece.transform.position = at; p.piece.transform.localScale = Vector3.one * Mathf.Max(0.001f, Mathf.Lerp(1, 0.36f, q) * (1 - gone)); k++; }
      inner.gameObject.SetActive(inside > 0.01f); inner.position = V(0, (1 - inside) * -0.0f, 0); inner.localScale = V(1, Mathf.Max(0.001f, inside), 1);
      photo.SetActive(photoOn); tray.SetActive(trayOn > 0.01f); tray.transform.localScale = Vector3.one * Mathf.Max(0.001f, trayOn);
      for (int i = 0; i < 4; i++) { float sy = i < 2 ? 1 : -1, sz = i == 0 || i == 3 ? 1 : -1, sz2 = (i + 1) % 4 == 0 || (i + 1) % 4 == 3 ? 1 : -1, sy2 = (i + 1) % 4 < 2 ? 1 : -1, d = Mathf.Lerp(NEAR, FAR, rays); Vector3 A = EYE + V(d, sy * d * TAN, sz * d * TAN), B = EYE + V(d, sy2 * d * TAN, sz2 * d * TAN);
        ray[i].enabled = ray[i + 4].enabled = rays > 0.01f; ray[i].positionCount = 2; ray[i].SetPosition(0, EYE + V(NEAR, sy * NEAR * TAN, sz * NEAR * TAN)); ray[i].SetPosition(1, A); ray[i + 4].positionCount = 2; ray[i + 4].SetPosition(0, A); ray[i + 4].SetPosition(1, B); }
      for (int c = 0; c < COPIES; c++) copy[c].SetActive(c < copies);
      Vector3 hp = Vector3.Lerp(HERO, V(1.75f, 0, 0), walkOut); if (n == "D3") hp = HERO + V(0.0f, 0, 0) + V(2.2f * Stage.Seg(w, 0.10f, 0.92f), 0, 0); if (n == "D3") { photoOn = false; photo.SetActive(false); }
      bool going = (walkOut > 0 && walkOut < 1) || (n == "D3" && w > 0.10f && w < 0.92f); Pose(hero, hp + V(0, walkOut > 0.9f ? 0.12f : 0, 0), Vector3.right, going ? run : idle, going ? t * (n == "D3" ? 0.7f : 1.2f) : t); hero.body.SetActive(walkOut < 1);
      Stage.Mark("gate", V(2.0f, 2.15f, 0)); Stage.Mark("hole", V(2.0f, 0.3f, 0)); Stage.Mark("lift", pieceMid + V(0, 1.5f + lift * 1.7f, 0)); Stage.Mark("photo", EYE + V(NEAR, 0.42f, 0)); Stage.Mark("tray", TRAY + V(0, 0.25f, 0)); Stage.Mark("trayB", TRAY + V(0, -0.85f, -0.5f)); Stage.Mark("copies", V(0.9f, 5.35f, 3.2f));
      Stage.Val("w", w); Stage.Val("cutN", cutN); Stage.Val("boxes", parts.Count); Stage.Val("copyN", copies); Stage.Val("moved", moved); Stage.Val("rew", rew); Stage.Val("holeOn", hole); Stage.Val("lifted", lift); Stage.Val("trayOn", trayOn); Stage.Txt("snd", snd);
    }
  }
}
