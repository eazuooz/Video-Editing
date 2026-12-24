using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 134: why a spray can be memorised. Every shot lands at  aim + path[i] + spread : path is the running sum of one fixed table of kicks
  // (the same for every magazine) and spread is a small random offset drawn per shot. Each shot of the episode changes one thing only:
  // reuse the table or redraw its directions per magazine (D3), leave the aim still or move it by -path[i] (D4), keep the spread or
  // scale it to zero (D5), keep firing or rest so the index returns to cell 0 (D6). Table, spread radius and ring are our own numbers.
  public class Ep134 : IEpisode {
    const int N = 30, MAGS = 6, POOL = 180; const float OX = 0f, OY = 3.1f, SPREAD = 0.24f, RING = 0.6f, SC = 0.82f;
    static readonly Vector2[] step = new Vector2[N], path = new Vector2[N]; static readonly Vector2[,] rnd = new Vector2[MAGS, N];
    static readonly Vector3 G0 = new Vector3(2.7f, 1.45f, -3.4f);
    static float H(int a, int b, int c) { uint h = (uint)(a * 73856093) ^ (uint)(b * 19349663) ^ (uint)(c * 83492791); h ^= h >> 13; h *= 0x5bd1e995u; h ^= h >> 15; h *= 0x27d4eb2du; h ^= h >> 13; return (h & 0xFFFFFF) / 16777216f; }
    static Ep134() {
      for (int i = 1; i < N; i++) {
        float dy = i == 1 ? 0.10f : i == 2 ? 0.17f : i == 3 ? 0.26f : i <= 9 ? 0.33f : i <= 12 ? 0.14f : (i % 2 == 0 ? 0.05f : -0.04f);
        float dx = i <= 6 ? (i % 2 == 0 ? 0.04f : -0.04f) : i <= 13 ? -0.17f : i <= 21 ? 0.30f : -0.20f;
        step[i] = new Vector2(dx, dy) * SC; path[i] = path[i - 1] + step[i];
      }
      for (int m = 0; m < MAGS; m++) for (int i = 1; i < N; i++) {      // the same kick lengths, each turned by an angle drawn for this magazine
        float a = H(m, i, 7) * 6.2832f, c = Mathf.Cos(a), s = Mathf.Sin(a); var v = step[i];
        rnd[m, i] = rnd[m, i - 1] + new Vector2(v.x * c - v.y * s, v.x * s + v.y * c);
      }
    }
    static Vector2 Spr(int seed, int i) { float a = H(seed, i, 1) * 6.2832f, r = SPREAD * Mathf.Sqrt(H(seed, i, 2)); return new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r; }
    static Vector3 W(Vector2 p, float z = -0.03f) { return new Vector3(OX + p.x, OY + p.y, z); }
    struct Ev { public int seed, i, mat; public float t; public Vector2 off; }
    static Ev E(int seed, int i, float t, Vector2 off, int mat) { return new Ev { seed = seed, i = i, t = t, off = off, mat = mat }; }
    GameObject[] hole = new GameObject[POOL]; Renderer[] holeR = new Renderer[POOL]; Material[] magM = new Material[MAGS];
    LineRenderer pathL, trailL, ringL, sprL, tracer; LineRenderer[] rndL = new LineRenderer[MAGS]; GameObject cross, gun, flash; Vector3[] buf = new Vector3[64]; List<Ev> evs = new List<Ev>();
    void Circle(LineRenderer l, Vector2 c, float r) { for (int i = 0; i <= 48; i++) { float a = i * 6.2832f / 48; buf[i] = W(c + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r, -0.05f); } Stage.SetLine(l, buf, 49); }
    public void Build() {
      Stage.Box(new Vector3(0, 3.7f, 0.25f), new Vector3(9.4f, 8.6f, 0.5f), Stage.Lit(Stage.Hex(0x33455f), 0.05f));
      var seam = Stage.Lit(Stage.Hex(0x2a3a52), 0.05f);
      for (int i = 0; i < 4; i++) Stage.Box(new Vector3(0, 0.9f + i * 1.9f, -0.004f), new Vector3(9.4f, 0.03f, 0.01f), seam);
      for (int i = 0; i < 3; i++) Stage.Box(new Vector3(-3f + i * 3f, 3.7f, -0.004f), new Vector3(0.03f, 8.6f, 0.01f), seam);
      int[] mc = { 0xffe08a, 0x7fd6ff, 0xff9ec4, 0xb6f09c, 0xd7b8ff, 0xffffff };
      for (int m = 0; m < MAGS; m++) magM[m] = Stage.Flat(Stage.Hex(mc[m]));
      for (int k = 0; k < POOL; k++) { hole[k] = Stage.Prim(PrimitiveType.Sphere, Vector3.zero, new Vector3(0.11f, 0.11f, 0.03f), magM[0]); holeR[k] = hole[k].GetComponent<Renderer>(); hole[k].SetActive(false); }
      pathL = Stage.Line(Stage.Flat(Stage.Hex(0xffc93a, 0.6f)), 0.035f); trailL = Stage.Line(Stage.Flat(Stage.Hex(0x4be3c6, 0.85f)), 0.035f);
      ringL = Stage.Line(Stage.Flat(Stage.Hex(0x4be3c6)), 0.04f); sprL = Stage.Line(Stage.Flat(Stage.Hex(0xff9ec4)), 0.03f); tracer = Stage.Line(Stage.Flat(Stage.Hex(0xfff2b0, 0.85f)), 0.03f);
      for (int m = 0; m < MAGS; m++) rndL[m] = Stage.Line(Stage.Flat(Stage.Hex(mc[m], 0.6f)), 0.03f);
      cross = Stage.Group("cross"); var cm = Stage.Flat(Stage.Hex(0xffffff)); var ct = cross.transform;
      Stage.Box(new Vector3(0.19f, 0, 0), new Vector3(0.18f, 0.04f, 0.01f), cm, ct); Stage.Box(new Vector3(-0.19f, 0, 0), new Vector3(0.18f, 0.04f, 0.01f), cm, ct);
      Stage.Box(new Vector3(0, 0.19f, 0), new Vector3(0.04f, 0.18f, 0.01f), cm, ct); Stage.Box(new Vector3(0, -0.19f, 0), new Vector3(0.04f, 0.18f, 0.01f), cm, ct);
      gun = Stage.Group("gun"); var gp = gun.transform; Material gm = Stage.Lit(Stage.Hex(0x1b2333), 0.35f), ga = Stage.Lit(Stage.Hex(0xff8a5c), 0.3f), gw = Stage.Lit(Stage.Hex(0x9a643c), 0.2f);
      Stage.Box(new Vector3(0, 0, 0.1f), new Vector3(0.17f, 0.24f, 0.9f), gm, gp); Stage.Box(new Vector3(0, 0.03f, 0.95f), new Vector3(0.075f, 0.075f, 0.9f), gm, gp);
      Stage.Box(new Vector3(0, 0.02f, 0.66f), new Vector3(0.14f, 0.15f, 0.4f), gw, gp); Stage.Box(new Vector3(0, -0.03f, -0.64f), new Vector3(0.13f, 0.19f, 0.62f), gw, gp);
      var mg = Stage.Box(new Vector3(0, -0.32f, 0.22f), new Vector3(0.12f, 0.46f, 0.21f), ga, gp); mg.transform.localRotation = Quaternion.Euler(18, 0, 0);
      var gr = Stage.Box(new Vector3(0, -0.25f, -0.2f), new Vector3(0.11f, 0.32f, 0.14f), gm, gp); gr.transform.localRotation = Quaternion.Euler(-20, 0, 0);
      Stage.Box(new Vector3(0, 0.16f, 1.3f), new Vector3(0.035f, 0.11f, 0.035f), gm, gp);
      flash = Stage.Ball(new Vector3(0, 0.03f, 1.5f), 0.1f, Stage.Glow(Stage.Hex(0xffd866), 2f), gp);
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name; string snd = ""; evs.Clear();
      float zm = n == "D5" ? Stage.Ease(Stage.Seg(u, 0.03f, 0.2f)) : 0, cy = Mathf.Lerp(3.7f, OY + 0.2f, zm);   // the spread shot moves in on the ring
      Stage.Ortho(new Vector3(0, cy, -12f), new Vector3(0, cy, 0), Mathf.Lerp(3.62f, 1.5f, zm));
      float thin = Mathf.Lerp(1, 0.5f, zm);   // marks keep about the same size on screen while the view moves in
      ringL.widthMultiplier = 0.04f * thin; trailL.widthMultiplier = 0.035f * thin; sprL.widthMultiplier = 0.03f * thin;
      float comp = (n == "D4" || n == "D5") ? 1 : 0, sprK = n == "D5" ? 1 - Stage.Ease(Stage.Seg(u, 0.5f, 0.72f)) : 1;
      float t0 = 0.1f * T, dt = 0.72f * T / (N - 1);
      if (n == "D1" || n == "D4") for (int i = 0; i < N; i++) evs.Add(E(0, i, t0 + i * dt, path[i], 0));
      if (n == "D2") { for (int i = 0; i < N; i++) evs.Add(E(0, i, -1, path[i], 0)); for (int m = 1; m < 5; m++) for (int i = 0; i < N; i++) evs.Add(E(m, i, (0.08f + 0.2f * (m - 1)) * T + i * (0.16f * T / (N - 1)), path[i], m)); }
      if (n == "D3") for (int m = 0; m < 5; m++) for (int i = 0; i < N; i++) evs.Add(E(m, i, (0.05f + 0.17f * m) * T + i * (0.14f * T / (N - 1)), rnd[m, i], m));
      if (n == "D5") for (int i = 0; i < N; i++) evs.Add(E(0, i, -1, path[i], 0));
      if (n == "D6") for (int b = 0; b < 6; b++) for (int i = 0; i < 3; i++) evs.Add(E(10 + b, i, (0.06f + 0.155f * b) * T + i * 0.1f, path[i], 0));
      int k = 0, inRing = 0, last = -1; float lastT = -9; int[] per = new int[MAGS];
      for (int e = 0; e < evs.Count; e++) { var ev = evs[e]; if (t < ev.t) continue;
        Vector2 p = ev.off * (1 - comp) + Spr(ev.seed, ev.i) * sprK;
        hole[k].SetActive(true); hole[k].transform.position = W(p); hole[k].transform.localScale = new Vector3(0.11f * thin, 0.11f * thin, 0.03f); holeR[k].sharedMaterial = magM[ev.mat]; k++; per[ev.mat]++;
        if (p.magnitude <= RING) inRing++;
        if (ev.t >= lastT) { lastT = ev.t; last = e; }
      }
      for (int j = k; j < POOL; j++) hole[j].SetActive(false);
      float age = t - lastT; int idx = last >= 0 ? evs[last].i : -1; bool rest = false; float rec = 0;
      if (n == "D6" && last >= 0 && age > 0.12f) { rec = Mathf.Clamp01((age - 0.12f) / 0.3f); if (rec >= 1) { idx = 0; rest = true; } }
      // the aim (where the player points) and the bore (aim plus the kick collected so far)
      float fi = (n == "D1" || n == "D4") ? Mathf.Clamp((t - t0) / dt, 0, N - 1) : (n == "D6" && idx > 0 ? idx * (1 - rec) : 0); int i0 = Mathf.FloorToInt(fi), i1 = Mathf.Min(N - 1, i0 + 1);
      Vector2 kick = n == "D5" ? path[N - 1] : Vector2.Lerp(path[i0], path[i1], fi - i0), aim = -kick * comp, bore = aim + kick;
      cross.transform.position = W(aim, -0.08f); cross.SetActive(n != "D2" && n != "D3");
      Vector3 fwd = (W(bore, 0) - G0).normalized; float kb = age >= 0 && age < 0.07f ? 0.09f * (1 - age / 0.07f) : 0;
      gun.transform.position = G0 - fwd * kb; gun.transform.rotation = Quaternion.LookRotation(fwd); bool hot = last >= 0 && age >= 0 && age < 0.045f && lastT >= 0;
      flash.SetActive(hot);
      if (hot) { buf[0] = G0 + fwd * 1.55f; buf[1] = hole[Mathf.Max(0, k - 1)].transform.position; Stage.SetLine(tracer, buf, 2); } else tracer.positionCount = 0;
      // lines: the fixed path, the redrawn paths, the trail of the aim, the ring
      int pc = n == "D1" ? Mathf.Min(N, k) : (n == "D2" || n == "D6" || n == "D4") ? N : 0;
      for (int i = 0; i < pc; i++) buf[i] = W(path[i], -0.02f);
      if (pc >= 2) Stage.SetLine(pathL, buf, pc); else pathL.positionCount = 0;
      for (int m = 0; m < MAGS; m++) { int c = n == "D3" && m < 5 ? per[m] : 0; for (int i = 0; i < c; i++) buf[i] = W(rnd[m, i], -0.02f); if (c >= 2) Stage.SetLine(rndL[m], buf, c); else rndL[m].positionCount = 0; }
      int tc = n == "D4" ? Mathf.Min(N, i0 + 1) : (n == "D5" ? N : 0);
      for (int i = 0; i < tc; i++) buf[i] = W(-path[i], -0.025f);
      if (tc >= 2) { if (n == "D4" && tc < N) { buf[tc] = W(aim, -0.025f); tc++; } Stage.SetLine(trailL, buf, tc); } else trailL.positionCount = 0;
      Circle(ringL, Vector2.zero, RING);
      if (n == "D5") Circle(sprL, Vector2.zero, Mathf.Max(0.02f, SPREAD * sprK)); else sprL.positionCount = 0;
      if (hot && (n == "D1" || n == "D4" || n == "D6")) snd = "knock";
      if ((n == "D2" || n == "D3") && hot && evs[last].i == 0) snd = "whoosh";
      if (n == "D5" && u >= 0.5f && u < 0.5f + 2.5f / Mathf.Max(1, s.frames)) snd = "whoosh";
      int mags = 0; for (int m = 0; m < 5; m++) if (per[m] >= N) mags++;
      Stage.Mark("mO", W(Vector2.zero)); Stage.Mark("mAim", W(aim)); Stage.Mark("mTop", W(path[12])); Stage.Mark("mEnd", W(path[N - 1])); Stage.Mark("mLeft", W(path[13])); Stage.Mark("mRight", W(path[21])); Stage.Mark("mGun", G0);
      Stage.Val("idx", idx); Stage.Val("fired", k); Stage.Val("inring", inRing); Stage.Val("spr", sprK); Stage.Val("rest", rest ? 1 : 0); Stage.Val("rec", rec); Stage.Val("mags", mags); Stage.Val("zoom", zm); Stage.Txt("snd", snd);
    }
  }
}
