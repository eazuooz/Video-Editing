// 201 - Why doubling the workers does not double the income. One mineral serves one worker at a time; the trip out and back takes twice as long as the digging.
// D1 one robot: the mineral is idle while it travels. D2 a second and a third robot fill the idle time. D3 more robots only stand in line. D4 the three in line move to a new base.
// Self-authored teaching model: travel 0.8 s each way, digging 0.8 s, one crystal a trip. The times are ours, not the values of any game. Income = crystals counted over 60 simulated seconds.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep201 : IEpisode {
    const int TT = 48, TM = 48, WARM = 576, T = 960, MAXN = 6; const float X0 = -2.2f, X1 = 1.35f, GAP = 0.86f, LO = -0.45f, LB = 0.55f, ROWZ = 3.6f;
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static int At(int n, float u) { return Mathf.RoundToInt(u * n); }
    enum St { Home, Out, Wait, Mine, Back, Move }
    class W { public St st = St.Home; public float x = X0, z = LO, yaw = 90, fromX, fromZ; public int row, start, arr, timer; public bool carry; }
    struct Snap { public Vector3 p; public float yaw; public bool carry; public St st; }
    class Run { public Snap[,] s; public int[,] occ; public int[] made; public int n, splitAt = -1; }
    // starts: tick at which each robot leaves the base. split >= 0: at the first tick from there with three robots in line, those three move to the second base.
    static Run Sim(int[] starts, int ticks, int warm, int split) {
      int n = starts.Length; var w = new W[n]; for (int i = 0; i < n; i++) w[i] = new W { start = starts[i] }; var r = new Run { n = n, s = new Snap[n, ticks], occ = new int[2, ticks + warm], made = new int[ticks + warm] }; var q = new[] { new List<int>(), new List<int>() }; var dig = new[] { -1, -1 }; float v = (X1 - X0) / TT; int made = 0;
      for (int k = -warm; k < ticks; k++) {
        if (split >= 0 && r.splitAt < 0 && k >= split && q[0].Count >= 3) { r.splitAt = k; int o = 0, keep = q[0].Count - 3; foreach (int i in q[0].Skip(keep).Reverse()) { var a = w[i]; a.st = St.Move; a.timer = -24 * o++; a.fromX = a.x; a.fromZ = a.z; } q[0].RemoveRange(keep, 3); }
        for (int i = 0; i < n; i++) { var a = w[i]; if (a.st == St.Home && k >= a.start) { a.st = St.Out; a.arr = k + TT; } if (a.st == St.Mine && --a.timer <= 0) { a.st = St.Back; a.carry = true; a.timer = TT; dig[a.row] = -1; } }
        for (int i = 0; i < n; i++) { var a = w[i]; if (a.st == St.Back) { a.timer--; a.x = X0 + v * a.timer; if (a.timer <= 0) { a.carry = false; made++; a.st = St.Out; a.arr = k + TT; a.x = X0; } } }
        for (int g = 0; g < 2; g++) foreach (int i in Enumerable.Range(0, n).Where(i => w[i].row == g && w[i].st == St.Out).OrderBy(i => w[i].arr)) { var a = w[i]; float cap = X1 - GAP * (q[g].Count + (dig[g] >= 0 ? 1 : 0)); a.x += v; if (a.x >= cap) { a.x = Mathf.Min(a.x, Mathf.Max(cap, a.x - v)); a.st = St.Wait; q[g].Add(i); } }
        for (int g = 0; g < 2; g++) { if (dig[g] < 0 && q[g].Count > 0 && k >= w[q[g][0]].arr) { int i = q[g][0]; q[g].RemoveAt(0); dig[g] = i; w[i].st = St.Mine; w[i].timer = TM; }
          for (int j = 0; j < q[g].Count; j++) { float cap = X1 - GAP * (j + (dig[g] >= 0 ? 1 : 0)); w[q[g][j]].x = Mathf.MoveTowards(w[q[g][j]].x, cap, v); } if (dig[g] >= 0) w[dig[g]].x = Mathf.MoveTowards(w[dig[g]].x, X1, v); r.occ[g, k + warm] = dig[g]; }
        for (int i = 0; i < n; i++) { var a = w[i]; if (a.st == St.Move) { a.timer++; float u = Stage.Ease(a.timer / 70f); a.x = Mathf.Lerp(a.fromX, X0, u); a.z = Mathf.Lerp(a.fromZ, ROWZ + LO, u); if (a.timer >= 70) { a.row = 1; a.st = St.Out; a.arr = k + TT; a.x = X0; a.z = LO; } }
          else a.z = Mathf.MoveTowards(a.z, a.st == St.Back ? LB : LO, 0.085f);
          float want = a.st == St.Back ? -90 : a.st == St.Move && a.timer > 0 ? -25 : 90; a.yaw = Mathf.MoveTowards(a.yaw, want, 14);
          if (k >= 0) r.s[i, k] = new Snap { p = V(a.x, 0, a.z + (a.row == 1 ? ROWZ : 0)), yaw = a.yaw, carry = a.carry, st = a.st == St.Move && a.timer <= 0 ? St.Wait : a.st == St.Wait && k <= a.arr ? St.Out : a.st }; }
        r.made[k + warm] = made;
      } return r; }
    static int Income(int n) { var st = new int[n]; for (int i = 0; i < n; i++) st[i] = -WARM + i * TM; var r = Sim(st, 3600, WARM, -1); return r.made[3600 + WARM - 1] - r.made[WARM - 1]; }
    class Bot { public GameObject g, load, drill; public Transform arm; }
    readonly Dictionary<string, Run> run = new Dictionary<string, Run>(); readonly Bot[] bot = new Bot[MAXN]; readonly int[] inc = new int[MAXN + 1]; GameObject siteB; readonly Transform[] ore = new Transform[2]; GameObject[,] chip = new GameObject[2, 6];
    static Mesh Crystal() { var v = new List<Vector3>(); var t = new List<int>(); void Tri(Vector3 a, Vector3 b, Vector3 c) { int o = v.Count; v.Add(a); v.Add(b); v.Add(c); t.Add(o); t.Add(o + 1); t.Add(o + 2); } for (int i = 0; i < 6; i++) { float a = i * Mathf.PI / 3, b = (i + 1) * Mathf.PI / 3; Vector3 p = V(Mathf.Cos(a) * 0.5f, 0, Mathf.Sin(a) * 0.5f), q = V(Mathf.Cos(b) * 0.5f, 0, Mathf.Sin(b) * 0.5f), h = Vector3.up * 0.7f, top = Vector3.up; Tri(p, p + h, q); Tri(q, p + h, q + h); Tri(p + h, top, q + h); } var m = new Mesh(); m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m; }
    GameObject Site(int row, Mesh cr) { var g = Stage.Group("site" + row); float z = row * ROWZ; Material wall = L(row == 0 ? 0x4f86c6 : 0x4fae8d, 0.25f), trim = L(0xe8edf2, 0.2f), dark = L(0x22303d, 0.2f), pad = L(0x7a6a58, 0.05f), blue = L(0x46d3f2, 0.7f), blue2 = L(0x2fb0dd, 0.7f);
      Stage.Box(V(-0.3f, -0.05f, z), V(8.6f, 0.1f, 2.9f), pad, g.transform); Stage.Box(V(X0 - 1.15f, 0.6f, z), V(1.5f, 1.2f, 2.0f), wall, g.transform); Stage.Box(V(X0 - 1.15f, 1.27f, z), V(1.7f, 0.14f, 2.2f), trim, g.transform); Stage.Ball(V(X0 - 1.15f, 1.35f, z), 0.45f, trim, g.transform); Stage.Box(V(X0 - 0.38f, 0.42f, z + 0.05f), V(0.06f, 0.84f, 1.6f), dark, g.transform);
      ore[row] = Stage.Group("ore", g.transform).transform; ore[row].position = V(X1 + 1.05f, 0, z + LO); float[,] c = { { 0, 0, 0.85f, 1.5f, 0 }, { 0.42f, 0.35f, 0.6f, 1.05f, 14 }, { 0.38f, -0.42f, 0.6f, 0.95f, -12 }, { -0.12f, 0.5f, 0.45f, 0.7f, 8 }, { -0.08f, -0.5f, 0.45f, 0.62f, -9 } };
      for (int i = 0; i < 5; i++) { var o = Stage.MeshObj(cr, i % 2 == 0 ? blue : blue2, ore[row], "cr"); o.transform.localPosition = V(c[i, 0], 0, c[i, 1]); o.transform.localScale = V(c[i, 2], c[i, 3], c[i, 2]); o.transform.localRotation = Quaternion.Euler(c[i, 4], i * 20, -c[i, 4]); }
      for (int i = 0; i < 6; i++) { chip[row, i] = Stage.MeshObj(cr, Stage.Glow(Stage.Hex(0x9df3ff), 1.2f), g.transform, "chip"); chip[row, i].transform.localScale = Vector3.one * 0.1f; } return g; }
    Bot MakeBot(Mesh cr, Mesh cone) { var b = new Bot { g = Stage.Group("bot") }; var p = b.g.transform; Material y = L(0xf2b632, 0.35f), d = L(0x2c3540, 0.2f), gl = L(0x8fe3ff, 0.8f), s = L(0xc7ced6, 0.5f);
      for (int k = -1; k <= 1; k += 2) { Stage.Box(V(k * 0.24f, 0.11f, 0), V(0.12f, 0.2f, 0.66f), d, p); Stage.Ball(V(k * 0.24f, 0.11f, 0.33f), 0.1f, d, p); Stage.Ball(V(k * 0.24f, 0.11f, -0.33f), 0.1f, d, p); } Stage.Box(V(0, 0.32f, 0), V(0.42f, 0.26f, 0.56f), y, p); Stage.Box(V(0, 0.55f, 0.08f), V(0.36f, 0.24f, 0.3f), y, p); Stage.Box(V(0, 0.57f, 0.24f), V(0.28f, 0.14f, 0.03f), gl, p); Stage.Box(V(0, 0.44f, -0.2f), V(0.4f, 0.04f, 0.26f), d, p);
      b.arm = Stage.Group("arm", p).transform; b.arm.localPosition = V(0, 0.32f, 0.28f); Stage.Box(V(0, 0, 0.1f), V(0.1f, 0.1f, 0.2f), s, b.arm); b.drill = Stage.MeshObj(cone, s, b.arm, "drill"); b.drill.transform.localPosition = V(0, 0, 0.2f); b.drill.transform.localRotation = Quaternion.Euler(90, 0, 0); b.drill.transform.localScale = V(0.12f, 0.24f, 0.12f);
      b.load = Stage.MeshObj(cr, L(0x46d3f2, 0.7f), p, "load"); b.load.transform.localPosition = V(0, 0.46f, -0.2f); b.load.transform.localScale = V(0.34f, 0.42f, 0.34f); return b; }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x1b2735); Stage.sun.transform.rotation = Quaternion.Euler(50, -28, 0); Stage.sun.intensity = 1.25f; Stage.sun.color = Stage.Hex(0xfff2dc); QualitySettings.shadowDistance = 60;
      Stage.Box(V(0, -0.2f, 6), V(60, 0.2f, 40), L(0x55483c, 0.02f)); var cr = Crystal(); var cone = Stage.Cone(); Site(0, cr); siteB = Site(1, cr); for (int i = 0; i < MAXN; i++) bot[i] = MakeBot(cr, cone);
      run["D1"] = Sim(new[] { 0 }, T, 0, -1); run["D2"] = Sim(new[] { 0, 48, 240 }, T, 0, -1); run["D3"] = Sim(new[] { -576, -528, -480, 40, 72, 104 }, T, WARM, -1); run["D4"] = Sim(new[] { -576, -528, -480, -560, -545, -530 }, T, WARM, 50);
      for (int n = 1; n <= MAXN; n++) inc[n] = Income(n); Debug.Log("[201] crystals per 60 s for 1..6 robots: " + string.Join(", ", inc.Skip(1)) + "; split at tick " + run["D4"].splitAt);
      var d4 = run["D4"]; int e = T + WARM - 1, m = 480; Debug.Log("[201] after the split, crystals in the last " + m + " ticks: " + (d4.made[e] - d4.made[e - m]));
    }
    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; int N = Mathf.Max(2, s.frames); float w = (float)f / N; Run r; if (!run.TryGetValue(n, out r)) r = run["D1"]; int k = Mathf.Clamp(Mathf.RoundToInt(t * 60), 0, T - 1), warm = r.made.Length - T; bool two = n == "D4"; siteB.SetActive(two);
      if (two) Stage.Look(V(-0.5f, 7.6f, -10.2f), V(-0.4f, 1.55f, 1.6f), 40); else Stage.Look(V(-0.75f, 4.4f, -9.9f), V(-0.68f, 1.5f, 0.2f), 40);
      int joined = 0, waiting = 0; for (int i = 0; i < MAXN; i++) { bool on = i < r.n; var q = on ? r.s[i, k] : default(Snap); on = on && q.st != St.Home; bot[i].g.SetActive(on); Stage.Val("st" + i, on ? (int)q.st : -1); Stage.Mark("bot" + i, q.p + V(0, 0.98f, 0)); if (!on) continue; joined++; if (q.st == St.Wait) waiting++;
        float jig = q.st == St.Mine ? Mathf.Sin(k * 1.3f) * 0.025f : 0; bot[i].g.transform.position = q.p + V(jig, 0, 0); bot[i].g.transform.rotation = Quaternion.Euler(0, q.yaw, 0); bot[i].load.SetActive(q.carry); bot[i].drill.transform.localRotation = Quaternion.Euler(90, 0, 0) * Quaternion.Euler(0, k * 29f, 0); }
      for (int g = 0; g < 2; g++) { bool dig = r.occ[g, k + warm] >= 0; ore[g].localRotation = Quaternion.Euler(0, 0, dig ? Mathf.Sin(k * 1.7f) * 0.6f : 0); for (int c = 0; c < 6; c++) { float ph = Mathf.Repeat(k / 22f + c / 6f, 1); chip[g, c].SetActive(dig && (g == 0 || two)); chip[g, c].transform.position = V(X1 + 0.55f - ph * 0.5f, 0.4f + Mathf.Sin(ph * Mathf.PI) * 0.55f, g * ROWZ + LO + (c - 2.5f) * 0.16f * (0.4f + ph)); } }
      // the last five seconds of each mineral, as busy stretches (0 = oldest, 1 = now)
      const int SPAN = 300; for (int g = 0; g < 2; g++) { int c = 0, busy = 0; int from = -1; for (int j = 0; j <= SPAN; j++) { int ix = k + warm - SPAN + j; bool on = j < SPAN && ix >= 0 && r.occ[g, ix] >= 0; if (on) busy++; if (on && (from < 0)) from = j; bool cut = from >= 0 && (!on || (j > 0 && ix > 0 && r.occ[g, ix] != r.occ[g, ix - 1] && j != from)); if (cut && c < 8) { Stage.Val((g == 0 ? "a" : "c") + c, from / (float)SPAN); Stage.Val((g == 0 ? "b" : "d") + c, j / (float)SPAN); c++; from = on ? j : -1; } } Stage.Val(g == 0 ? "segA" : "segB", c); }
      if (k > 0) { int now = r.made[k + warm], was = r.made[k + warm - 1]; if (now > was) snd = "knock"; } if (n == "D4" && k == r.splitAt) snd = "whoosh"; if (n == "D3" && (k == 40 || k == 72 || k == 104)) snd = "soft"; if (n == "D2" && (k == 48 || k == 240)) snd = "soft";
      Stage.Val("w", w); Stage.Val("tick", k); Stage.Val("joined", joined); Stage.Val("waiting", waiting); Stage.Val("split", r.splitAt >= 0 && k >= r.splitAt ? 1 : 0); Stage.Val("splitDone", r.splitAt >= 0 && k >= r.splitAt + 135 ? 1 : 0); for (int i = 1; i <= MAXN; i++) Stage.Val("inc" + i, inc[i]);
      Stage.Mark("ore", V(X1 + 1.05f, 1.75f, LO)); Stage.Mark("base", V(X0 - 1.15f, 2.0f, 0)); Stage.Mark("oreB", V(X1 + 1.05f, 1.7f, ROWZ)); Stage.Mark("baseB", V(X0 - 1.15f, 2.0f, ROWZ)); Stage.Txt("snd", snd);
    }
  }
}
