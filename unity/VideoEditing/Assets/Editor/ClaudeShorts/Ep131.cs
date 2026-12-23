using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  // 131: road tiles on an 8x6 grid. Every empty cell starts with twelve candidate tiles; neighbours must agree on whether a road crosses their shared edge.
  // Deciding a cell removes the candidates that no longer fit next to it, and the cell with the fewest candidates is decided next (the simple tiled form of wave function collapse).
  // Our own model: the tile set, the weights, the first three tiles and the seeds are chosen for the demonstration.
  public class Ep131 : IEpisode {
    const int W = 8, H = 6, N = W * H, SEED = 7, RSEED = 5, F2 = 3 * W + 4, P0 = 3 * W + 3; const float INF = 1e9f, PZ = 4.35f, BX = -1.0f;
    static readonly int[] TILES = { 0, 3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15 }, PIN_CELL = { 3 * W + 3, 4 * W + 4, 2 * W + 4 }, PIN_TILE = { 10, 0, 0 };
    static readonly Vector3 EYE = new Vector3(0, 16f, -6.2f), AT = new Vector3(0, 0, 1.25f);
    readonly List<int[]> hist = new List<int[]>(); readonly int[] decidedAt = new int[N], finalT = new int[N], randT = new int[N], miniGone = new int[12]; int K, bad; uint rng;
    readonly Transform[] tile = new Transform[N], mini = new Transform[12]; readonly GameObject[][] part = new GameObject[N][]; readonly List<Transform> red = new List<Transform>(); readonly List<Vector3> redS = new List<Vector3>(); Transform frame, board; Material mGrass, mRoad, mBush;
    readonly List<KeyValuePair<string, Vector3>> pend = new List<KeyValuePair<string, Vector3>>(); void Mk(string id, Vector3 p) { pend.Add(new KeyValuePair<string, Vector3>(id, p)); }
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static bool Cross(float t, float x) { return t >= x && t - 1f / 60 < x; }
    static float Pop(float u) { u = Mathf.Clamp01(u); return u <= 0 ? 0 : Stage.Ease(u) + 0.35f * Mathf.Sin(u * Mathf.PI) * (1 - u); }
    static int Cnt(int m) { int n = 0; while (m != 0) { n += m & 1; m >>= 1; } return n; }
    static int Bit(int m) { int b = 0; while (b < 15 && (m >> b & 1) == 0) b++; return b; }
    static int Wt(int t) { int n = Cnt(t); return n == 0 ? 30 : n == 2 ? (t == 5 || t == 10 ? 26 : 16) : n == 3 ? 8 : 5; }
    uint Next() { uint x = rng; x ^= x << 13; x ^= x >> 17; x ^= x << 5; rng = x; return x; }
    void Seed(int s) { rng = unchecked((uint)((ulong)s * 2654435761UL)); if (rng == 0) rng = 1; }
    static Vector3 Pos(int i) { return new Vector3(i % W - 3.5f, 0, i / W - 2.5f); }
    // bit 1 = north (+z), 2 = east (+x), 4 = south, 8 = west
    GameObject[] MakeTile(Transform g) { var p = new GameObject[6]; Stage.Box(new Vector3(0, 0.11f, 0), new Vector3(0.92f, 0.1f, 0.92f), mGrass, g);
      p[0] = Stage.Box(new Vector3(0, 0.175f, 0.315f), new Vector3(0.34f, 0.03f, 0.29f), mRoad, g); p[1] = Stage.Box(new Vector3(0.315f, 0.175f, 0), new Vector3(0.29f, 0.03f, 0.34f), mRoad, g);
      p[2] = Stage.Box(new Vector3(0, 0.175f, -0.315f), new Vector3(0.34f, 0.03f, 0.29f), mRoad, g); p[3] = Stage.Box(new Vector3(-0.315f, 0.175f, 0), new Vector3(0.29f, 0.03f, 0.34f), mRoad, g);
      p[4] = Stage.Box(new Vector3(0, 0.175f, 0), new Vector3(0.34f, 0.03f, 0.34f), mRoad, g); p[5] = Stage.Ball(new Vector3(0.04f, 0.27f, 0.02f), 0.17f, mBush, g); return p; }
    static void SetBits(GameObject[] p, int bits) { for (int s = 0; s < 4; s++) p[s].SetActive((bits >> s & 1) != 0); p[4].SetActive(bits != 0); p[5].SetActive(bits == 0); }
    // a decided cell tells each neighbour whether a road must, must not or may cross their shared edge; a neighbour that loses candidates passes it on
    void Prop(int[] c, int i) { var q = new Queue<int>(); q.Enqueue(i);
      while (q.Count > 0) { int a = q.Dequeue(), x = a % W, y = a / W;
        for (int s = 0; s < 4; s++) { int side = 1 << s, n = s == 0 ? (y < H - 1 ? a + W : -1) : s == 1 ? (x < W - 1 ? a + 1 : -1) : s == 2 ? (y > 0 ? a - W : -1) : (x > 0 ? a - 1 : -1); if (n < 0) continue;
          int opp = side == 1 ? 4 : side == 4 ? 1 : side == 2 ? 8 : 2; bool can1 = false, can0 = false; foreach (int t in TILES) if ((c[a] >> t & 1) != 0) { if ((t & side) != 0) can1 = true; else can0 = true; }
          int nw = 0; foreach (int t in TILES) if ((c[n] >> t & 1) != 0) { bool has = (t & opp) != 0; if (has ? can1 : can0) nw |= 1 << t; }
          if (nw != c[n]) { c[n] = nw; q.Enqueue(n); } } } }
    void Solve() { int full = 0; foreach (int t in TILES) full |= 1 << t; var c = new int[N]; for (int i = 0; i < N; i++) c[i] = full; hist.Add((int[])c.Clone()); Seed(SEED);
      for (int p = 0; p < 3; p++) { c[PIN_CELL[p]] = 1 << PIN_TILE[p]; Prop(c, PIN_CELL[p]); hist.Add((int[])c.Clone()); }
      while (true) { int best = -1, bk = 1 << 30; for (int i = 0; i < N; i++) { int n = Cnt(c[i]); if (n > 1) { int k = n * 1024 + (int)(Next() & 1023); if (k < bk) { bk = k; best = i; } } }
        if (best < 0) break; int tot = 0; foreach (int t in TILES) if ((c[best] >> t & 1) != 0) tot += Wt(t); int pp = (int)(Next() % (uint)tot), pick = -1;
        foreach (int t in TILES) if ((c[best] >> t & 1) != 0) { pick = t; pp -= Wt(t); if (pp < 0) break; }
        c[best] = 1 << pick; Prop(c, best); hist.Add((int[])c.Clone()); }
      K = hist.Count - 1;
      for (int i = 0; i < N; i++) { finalT[i] = Bit(hist[K][i]); decidedAt[i] = K; for (int k = 0; k <= K; k++) if (Cnt(hist[k][i]) == 1) { decidedAt[i] = k; break; } }
      for (int j = 0; j < 12; j++) { miniGone[j] = K + 1; for (int k = 0; k <= K; k++) if ((hist[k][F2] >> TILES[j] & 1) == 0) { miniGone[j] = k; break; } } }
    public void Build() {
      Stage.sun.transform.rotation = Quaternion.Euler(55, -25, 0); Stage.sun.intensity = 1.15f; Stage.sun.color = Stage.Hex(0xfff4e2);
      mGrass = L(0x72c66b, 0.1f); mRoad = L(0xf3e2b4, 0.1f); mBush = L(0x3f9a55, 0.1f);
      Stage.Box(new Vector3(0, -0.1f, 1), new Vector3(60, 0.2f, 60), L(0x18253d, 0.1f)); var slate = L(0x2c3d5a, 0.15f);
      for (int i = 0; i < N; i++) { Stage.Box(Pos(i) + Vector3.up * 0.03f, new Vector3(0.92f, 0.06f, 0.92f), slate); var g = Stage.Group("tile").transform; g.position = Pos(i); tile[i] = g; part[i] = MakeTile(g); }
      board = Stage.Box(new Vector3(BX, 0.02f, PZ), new Vector3(5.7f, 0.04f, 2.0f), L(0x22314c, 0.15f)).transform;
      for (int j = 0; j < 12; j++) { var g = Stage.Group("mini").transform; g.position = new Vector3(BX + (j % 6 - 2.5f) * 0.9f, 0.02f, PZ + (j < 6 ? 0.47f : -0.47f)); mini[j] = g; SetBits(MakeTile(g), TILES[j]); }
      var gm = Stage.Glow(Stage.Hex(0xffe14a), 1.4f); frame = Stage.Group("frame").transform; { var c = Pos(F2) + Vector3.up * 0.24f; float h = 0.5f; var q = new[] { new Vector3(-h, 0, -h), new Vector3(h, 0, -h), new Vector3(h, 0, h), new Vector3(-h, 0, h) }; for (int e = 0; e < 4; e++) Stage.Rod(c + q[e], c + q[(e + 1) % 4], 0.035f, gm, frame); }
      Solve();
      // the finished map must really satisfy the rule everywhere, otherwise the claim on screen would be false
      for (int i = 0; i < N; i++) { if (Cnt(hist[K][i]) != 1) throw new Exception("Ep131: cell " + i + " is left with " + Cnt(hist[K][i]) + " candidates"); int x = i % W, y = i / W;
        if (x < W - 1 && ((finalT[i] & 2) != 0) != ((finalT[i + 1] & 8) != 0)) throw new Exception("Ep131: broken edge east of cell " + i); if (y < H - 1 && ((finalT[i] & 1) != 0) != ((finalT[i + W] & 4) != 0)) throw new Exception("Ep131: broken edge north of cell " + i); }
      if (Bit(hist[3][F2]) != 10 || Cnt(hist[1][F2]) != 7 || Cnt(hist[2][F2]) != 3) throw new Exception("Ep131: the focus cell does not go 12, 7, 3, 1");
      Seed(RSEED); int tot = 0; foreach (int t in TILES) tot += Wt(t);
      for (int i = 0; i < N; i++) { int p = (int)(Next() % (uint)tot), pick = TILES[TILES.Length - 1]; foreach (int t in TILES) { p -= Wt(t); if (p < 0) { pick = t; break; } } randT[i] = pick; }
      var rm = Stage.Flat(Stage.Hex(0xff2f3d));
      for (int i = 0; i < N; i++) { int x = i % W, y = i / W;
        if (x < W - 1 && ((randT[i] & 2) != 0) != ((randT[i + 1] & 8) != 0)) { redS.Add(new Vector3(0.2f, 0.14f, 0.56f)); red.Add(Stage.Box(Pos(i) + new Vector3(0.5f, 0.3f, 0), redS[redS.Count - 1], rm).transform); }
        if (y < H - 1 && ((randT[i] & 1) != 0) != ((randT[i + W] & 4) != 0)) { redS.Add(new Vector3(0.56f, 0.14f, 0.2f)); red.Add(Stage.Box(Pos(i) + new Vector3(0, 0.3f, 0.5f), redS[redS.Count - 1], rm).transform); } }
      bad = red.Count;
    }
    // when decision k appears in this shot: -1 = before the shot, INF = not in this shot
    float ST(string n, int k, float T) {
      switch (n) { case "D1": return k == 0 ? -1 : INF; case "D2": return k == 0 ? -1 : k == 1 ? 0.18f * T : INF; case "D3": return k <= 1 ? -1 : INF;
        case "D4": return k <= 1 ? -1 : k == 2 ? 0.15f * T : k == 3 ? 0.55f * T : INF; case "D5": return k <= 3 ? -1 : INF;
        case "D6": return k <= 3 ? -1 : (0.08f + 0.74f * (k - 3) / (float)(K - 3)) * T; default: return -1; } }
    // when the candidate counts of decision k appear: the first tile is placed in D2 but its neighbours lose their candidates in D3
    float CT(string n, int k, float T) { if (n == "D2" && k == 1) return INF; if (n == "D3" && k == 1) return 0.22f * T; return ST(n, k, T); }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name, snd = ""; float cz = n == "D6" ? Stage.Ease((t - 0.3f) / 0.9f) : n == "D7" ? 1 : 0; Stage.Look(EYE + new Vector3(0, 0, -1.4f * cz), AT + new Vector3(0, 0, -1.0f * cz), Mathf.Lerp(30.5f, 27.5f, cz));
      int kc = 0; for (int k = 1; k <= K; k++) if (CT(n, k, T) <= t) kc = k;
      bool d7 = n == "D7"; float t0 = 0.12f * T, tr = t0 + 0.45f, flip = !d7 || t < t0 ? 1 : t < t0 + 0.2f ? 1 - (t - t0) / 0.2f : Mathf.Min(1, (t - t0 - 0.2f) / 0.2f); bool useRand = d7 && t >= t0 + 0.2f; int done = 0;
      for (int i = 0; i < N; i++) { float td = ST(n, decidedAt[i], T); if (i == F2) td = n == "D5" ? 0.22f * T : (n == "D6" || d7) ? -1 : INF;
        float sc = (td < 0 ? 1 : Pop((t - td) / 0.25f)) * flip; tile[i].gameObject.SetActive(sc > 0.01f); tile[i].localScale = Vector3.one * Mathf.Max(sc, 0.01f); SetBits(part[i], useRand ? randT[i] : finalT[i]); if (sc > 0.5f) done++;
        int cnt = sc > 0.01f || d7 ? 0 : Cnt(hist[kc][i]); if (n == "D1" && t < 0.08f + 0.035f * (i % W + (H - 1 - i / W))) cnt = 0; Stage.Val("n" + i, cnt); Mk("c" + i, Pos(i) + Vector3.up * 0.12f); }
      bool panel = n == "D1" || n == "D2" || n == "D3" || n == "D4" || n == "D5"; float pOut = n == "D6" ? 1 - Stage.Ease(t / 0.3f) : panel ? 1 : 0;
      board.gameObject.SetActive(pOut > 0.01f); board.localScale = new Vector3(5.7f * Mathf.Max(pOut, 0.01f), 0.04f, 2.0f * Mathf.Max(pOut, 0.01f)); frame.gameObject.SetActive(panel && !(n == "D5" && t > 0.22f * T + 0.5f));
      for (int j = 0; j < 12; j++) { int g = miniGone[j]; float tg = g > K ? INF : CT(n, g, T), sc = tg < 0 ? 0 : t < tg ? 1 : 1 - Stage.Ease((t - tg) / 0.3f);
        if (n == "D1") sc *= Pop((t - (0.3f * T + 0.04f * j)) / 0.25f); sc *= pOut; mini[j].gameObject.SetActive(sc > 0.01f); mini[j].localScale = Vector3.one * 0.8f * Mathf.Max(sc, 0.01f); Mk("p" + j, mini[j].position + Vector3.up * 0.3f); }
      for (int r = 0; r < red.Count; r++) { float sc = d7 ? Pop((t - (tr + 0.006f * r)) / 0.2f) : 0; red[r].gameObject.SetActive(sc > 0.01f); red[r].localScale = redS[r] * Mathf.Max(sc, 0.01f); }
      if (n == "D1" && Cross(t, 0.3f * T)) snd = "whoosh"; if (n == "D2" && Cross(t, 0.18f * T)) snd = "knock"; if (n == "D3" && Cross(t, 0.22f * T)) snd = "whoosh"; if (n == "D4" && (Cross(t, 0.15f * T) || Cross(t, 0.55f * T))) snd = "knock";
      if (n == "D5" && Cross(t, 0.22f * T)) snd = "hit"; if (n == "D6" && Cross(t, 0.08f * T)) snd = "drum"; if (n == "D6" && Cross(t, 0.83f * T)) snd = "hit"; if (d7 && Cross(t, t0)) snd = "whoosh"; if (d7 && Cross(t, tr)) snd = "hit";
      Stage.Val("kc", kc); Stage.Val("vF2", Cnt(hist[kc][F2])); Stage.Val("vDone", done); Stage.Val("vBad", d7 && t > tr + 0.3f ? bad : 0); Stage.Val("vChk", n == "D2" && t > 0.5f * T ? 1 : 0); Stage.Val("vAuto", n == "D5" && t >= 0.22f * T ? 1 : 0); Stage.Val("vPanel", panel ? 1 : 0); Stage.Val("vPin", n == "D2" && t > 0.18f * T + 0.3f ? 1 : 0);
      Mk("mF2", Pos(F2) + Vector3.up * 0.3f); Mk("mP0", Pos(P0) + Vector3.up * 0.3f); Mk("mEdge", Pos(P0) + new Vector3(0.5f, 0.3f, 0)); Mk("mBoard", new Vector3(1.0f, 0.1f, PZ - 1.0f)); Mk("mCap", new Vector3(3.0f, 0.1f, PZ)); Mk("mFn", Pos(F2) + new Vector3(0.5f, 0.26f, 0.5f));
      foreach (var m in pend) Stage.Mark(m.Key, m.Value); pend.Clear(); Stage.Txt("snd", snd);
    }
  }
}
