using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 148: how two characters leave a shared map without a second map. Every object here carries one dimension value (bit flags: 1 default,
  // 2 the other realm, 3 both). Each test in this scene - is it drawn for this viewer, does the cannon ball hit, does the trap fire, can
  // the tower be damaged - starts with the same comparison and stops when the two values share no bit. One simulation is drawn twice: the
  // upper floor is what a viewer in the default dimension gets, the lower floor what a viewer in the other realm gets. The relationship
  // lines of the first shot only count pairs; they are our picture of "one rule per pair", not the game's data.
  public class Ep148 : IEpisode {
    const int DEF = 1, REALM = 2, ALL = 3; const float ZC0 = 2.05f, ZC1 = -2.05f, LANE = 0.7f, WALK = -0.75f, BV = 4.2f, BX0 = -3.0f, PERIOD = 1.25f, TRAPX = 0.3f;
    static bool Share(int a, int b) { return (a & b) != 0; }          // the one comparison every test starts with
    static readonly int[] viewer = { DEF, REALM }; static readonly float[] zc = { ZC0, ZC1 };
    class Ent { public string id; public int dim = DEF; public Vector2 p; public GameObject[] g = new GameObject[2]; public float flash, h = 2.3f; public bool on = true; }
    Ent A, B, C1, C2, Can, Tow, Trap; List<Ent> ents = new List<Ent>(); Ent[] minion = new Ent[8]; Ent[] pa = new Ent[25], pb = new Ent[25];
    GameObject[] floorG = new GameObject[2]; GameObject[,] ball = new GameObject[2, 4], bolt = new GameObject[2, 2], jaw = new GameObject[2, 2], ring = new GameObject[2, 2]; Material ringM;
    LineRenderer[] link = new LineRenderer[25]; Vector3[] tmp = new Vector3[2];
    static Vector3 World(Ent e, int k) { return new Vector3(e.p.x, 0, e.p.y + zc[k]); }
    Ent Make(string id, float x, float z, float h, Func<int, GameObject> build) { var e = new Ent { id = id, p = new Vector2(x, z), h = h }; for (int k = 0; k < 2; k++) e.g[k] = build(k); ents.Add(e); return e; }
    static GameObject Bot(Material body, Material head, Material dark, Material accent, bool mask) {
      var g = Stage.Group("bot"); var p = g.transform;
      Stage.Prim(PrimitiveType.Capsule, new Vector3(0, 0.62f, 0), new Vector3(0.78f, 0.52f, 0.78f), body, p);
      Stage.Ball(new Vector3(0, 1.42f, 0), 0.36f, head, p);
      if (mask) Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 1.46f, 0), new Vector3(0.76f, 0.07f, 0.76f), dark, p); else Stage.Box(new Vector3(0.22f, 1.45f, 0), new Vector3(0.3f, 0.16f, 0.52f), dark, p);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 1.88f, 0), new Vector3(0.05f, 0.14f, 0.05f), dark, p); Stage.Ball(new Vector3(0, 2.06f, 0), 0.09f, accent, p);
      Stage.Ball(new Vector3(0.12f, 0.1f, 0.2f), 0.14f, dark, p); Stage.Ball(new Vector3(0.12f, 0.1f, -0.2f), 0.14f, dark, p); return g;
    }
    public void Build() {
      int[] fc = { 0x1e3d57, 0x15393a }, lc = { 0x2c5878, 0x1f5556 };
      for (int k = 0; k < 2; k++) {
        floorG[k] = Stage.Group("floor" + k); var p = floorG[k].transform; var lane = Stage.Lit(Stage.Hex(lc[k]), 0.1f);
        Stage.Box(new Vector3(0, -0.1f, zc[k]), new Vector3(8.0f, 0.2f, 3.2f), Stage.Lit(Stage.Hex(fc[k]), 0.1f), p);
        Stage.Box(new Vector3(0, 0.005f, zc[k] + LANE), new Vector3(7.6f, 0.02f, 0.85f), lane, p); Stage.Box(new Vector3(0, 0.005f, zc[k] + WALK), new Vector3(7.6f, 0.02f, 0.85f), lane, p);
      }
      Material dark = Stage.Lit(Stage.Hex(0x1b2333), 0.3f), white = Stage.Lit(Stage.Hex(0xeef6f5), 0.3f), gold = Stage.Glow(Stage.Hex(0xffc93a), 0.5f), teal = Stage.Lit(Stage.Hex(0x2fb39f), 0.3f), orange = Stage.Lit(Stage.Hex(0xff8a5c), 0.3f), blue = Stage.Lit(Stage.Hex(0x5b8def), 0.3f);
      Material stone = Stage.Lit(Stage.Hex(0xb9c2d6), 0.2f), red = Stage.Lit(Stage.Hex(0xff5a4d), 0.3f), mgrey = Stage.Lit(Stage.Hex(0x93a4c4), 0.2f), trapD = Stage.Lit(Stage.Hex(0x39262b), 0.2f);
      A = Make("A", -1.4f, WALK, 2.3f, k => Bot(teal, white, dark, gold, true)); B = Make("B", 0.9f, LANE, 2.3f, k => Bot(orange, white, dark, gold, false));
      C1 = Make("C1", -3.1f, WALK, 2.3f, k => Bot(blue, white, dark, gold, false)); C2 = Make("C2", 2.1f, -0.1f, 2.3f, k => Bot(blue, white, dark, gold, false));
      Can = Make("Can", -3.4f, LANE, 1.15f, k => { var g = Stage.Group("cannon"); Stage.Box(new Vector3(0, 0.25f, 0), new Vector3(0.7f, 0.5f, 0.7f), dark, g.transform);
        var b = Stage.Prim(PrimitiveType.Cylinder, new Vector3(0.38f, 0.58f, 0), new Vector3(0.3f, 0.42f, 0.3f), stone, g.transform); b.transform.localRotation = Quaternion.Euler(0, 0, 90); return g; });
      Trap = Make("Trap", TRAPX, WALK, 0.75f, k => { var g = Stage.Group("trap"); var d = Stage.MeshObj(Stage.Disc(), trapD, g.transform, "plate"); d.transform.localPosition = new Vector3(0, 0.03f, 0); d.transform.localScale = Vector3.one * 0.48f;
        for (int j = 0; j < 2; j++) jaw[k, j] = Stage.Box(Vector3.zero, new Vector3(0.7f, 0.07f, 0.26f), red, g.transform); return g; });
      Tow = Make("Tow", 3.3f, -0.85f, 2.2f, k => { var g = Stage.Group("tower"); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 0.7f, 0), new Vector3(0.8f, 0.7f, 0.8f), stone, g.transform);
        Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 1.5f, 0), new Vector3(1.0f, 0.1f, 1.0f), dark, g.transform); Stage.Ball(new Vector3(0, 1.8f, 0), 0.2f, gold, g.transform); return g; });
      float[] mx = { -2.3f, -0.5f, 0.4f, 1.8f, 2.9f, -2.2f, -0.3f, 1.2f }, mz = { 1.3f, 1.35f, -1.35f, 1.3f, 1.25f, -0.05f, 0.05f, -1.3f };
      for (int j = 0; j < 8; j++) minion[j] = Make("m" + j, mx[j], mz[j], 0.6f, k => { var g = Stage.Group("minion"); Stage.Ball(new Vector3(0, 0.24f, 0), 0.24f, mgrey, g.transform); return g; });
      Ent[] st = { C1, C2, Can, Tow }; int n = 0; pa[n] = A; pb[n++] = B;
      foreach (var e in st) { pa[n] = A; pb[n++] = e; pa[n] = B; pb[n++] = e; }
      foreach (var e in minion) { pa[n] = A; pb[n++] = e; pa[n] = B; pb[n++] = e; }
      var lm = Stage.Flat(Stage.Hex(0xffb14a)); for (int i = 0; i < 25; i++) link[i] = Stage.Line(lm, 0.05f);
      var bm = Stage.Glow(Stage.Hex(0xffd866), 0.8f); var am = Stage.Glow(Stage.Hex(0x4be3c6), 0.9f); var cm = Stage.Glow(Stage.Hex(0x9cc0ff), 0.9f); ringM = Stage.Flat(Stage.Hex(0x4be3c6, 0.6f));
      for (int k = 0; k < 2; k++) {
        for (int j = 0; j < 4; j++) ball[k, j] = Stage.Ball(Vector3.zero, 0.2f, bm);
        bolt[k, 0] = Stage.Ball(Vector3.zero, 0.14f, am); bolt[k, 1] = Stage.Ball(Vector3.zero, 0.14f, cm);
        for (int j = 0; j < 2; j++) ring[k, j] = Stage.MeshObj(Stage.Disc(), ringM, null, "ring");
      }
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name; string snd = "";
      bool two = n == "D4" || n == "D5" || n == "D6";
      Stage.Look(new Vector3(0, 16.33f, -8.84f), new Vector3(0, 0, -0.15f), 30);
      floorG[1].SetActive(two);
      foreach (var e in ents) { e.dim = DEF; e.flash = 0; e.on = true; }
      Tow.dim = ALL; A.p = new Vector2(-1.4f, WALK); B.p = new Vector2(0.9f, LANE); C1.p = new Vector2(-3.1f, WALK); C2.p = new Vector2(2.1f, -0.1f);
      foreach (var m in minion) m.on = false;
      // D1: one relationship per pair, and every new unit adds more
      int links = 0;
      if (n == "D1") {
        for (int j = 0; j < 8; j++) minion[j].on = u >= 0.5f + j * 0.04f;
        for (int i = 0; i < 25; i++) { float at = i < 9 ? 0.08f + i * 0.036f : 0.5f + ((i - 9) / 2) * 0.04f + 0.012f * ((i - 9) % 2 + 1); if (u >= at) links++; }
      }
      for (int i = 0; i < 25; i++) {
        if (i >= links) { link[i].positionCount = 0; continue; }
        tmp[0] = World(pa[i], 0) + Vector3.up * 0.9f; tmp[1] = World(pb[i], 0) + Vector3.up * (pb[i].h > 1 ? 0.9f : 0.25f); Stage.SetLine(link[i], tmp);
      }
      // the cast changes two values and nothing else
      float cast = n == "D4" ? Mathf.Max(0.3f * T, 1.3f) : (n == "D5" || n == "D6" ? -1f : 1e9f);
      if (t >= cast) { A.dim = REALM; B.dim = REALM; }
      // cannon balls keep the dimension they were fired in and are tested against whoever stands in the lane
      int chk = 0; float chkAge = 9; bool firing = n == "D3" || n == "D4"; float first = n == "D3" ? 0.35f : 0.12f;
      for (int j = 0; j < 4; j++) {
        float t0 = first + j * PERIOD, th = t0 + (B.p.x - 0.3f - BX0) / BV, x = BX0 + BV * (t - t0); int bDim = th >= cast ? REALM : DEF; bool hits = Share(DEF, bDim);
        bool alive = firing && t >= t0 && (hits ? t < th : x < 3.85f);
        for (int k = 0; k < 2; k++) { var g = ball[k, j]; bool on = alive && Share(DEF, viewer[k]) && (k == 0 || two); g.SetActive(on); if (on) g.transform.position = new Vector3(x, 0.55f, LANE + zc[k]); }
        if (firing && t >= th - 0.3f && t < th + 0.85f && Mathf.Abs(t - th) < Mathf.Abs(chkAge)) { chkAge = t - th; chk = hits ? 1 : 2; }
        if (firing && hits && t >= th) { B.flash = Mathf.Max(B.flash, 1 - (t - th) / 0.35f); if (t < th + 0.04f) snd = "hit"; }
        if (firing && t >= t0 && t < t0 + 0.04f && snd == "") snd = "knock";
      }
      // D5: a trap that was put down before the cast keeps its value; walkers are tested against it each frame
      float snapAge = -1; bool aOver = false;
      if (n == "D5") {
        for (int i = 0; i <= f; i++) {
          float ui = (float)i / Mathf.Max(1, s.frames - 1), ax = Mathf.Lerp(-1.4f, 1.7f, Stage.Ease(Stage.Seg(ui, 0.06f, 0.44f))), cx = Mathf.Lerp(-3.1f, TRAPX, Stage.Seg(ui, 0.5f, 0.84f));
          if (snapAge >= 0) snapAge += 1f / 60;
          else if ((Share(Trap.dim, A.dim) && Mathf.Abs(ax - TRAPX) < 0.25f) || (Share(Trap.dim, C1.dim) && Mathf.Abs(cx - TRAPX) < 0.25f)) snapAge = 0;
          if (i == f) { A.p.x = ax; C1.p.x = cx; aOver = Mathf.Abs(ax - TRAPX) < 0.5f; }
        }
      } else if (n == "D6") { A.p.x = 1.7f; C1.p.x = TRAPX; snapAge = 9; }
      if (snapAge >= 0) { C1.flash = 1 - snapAge / 0.4f; if (snapAge < 0.04f) snd = "hit"; }
      float ja = snapAge >= 0 ? 68f * Mathf.Min(1, snapAge / 0.08f) : 0;
      for (int k = 0; k < 2; k++) for (int j = 0; j < 2; j++) { float sg = j == 0 ? 1 : -1; var tr = jaw[k, j].transform; tr.localRotation = Quaternion.Euler(sg * ja, 0, 0); tr.localPosition = new Vector3(0, 0.07f + 0.16f * ja / 68f, sg * (0.2f - 0.1f * ja / 68f)); }
      // D6: the tower's value shares a bit with both, so shots from either side count
      float hp = 6; bool[] bo = new bool[2];
      if (n == "D6") {
        float[] ev = { 0.12f, 0.27f, 0.42f, 0.58f, 0.73f, 0.88f };
        for (int i = 0; i < 6; i++) {
          Ent sh = i < 3 ? A : C2; int slot = i < 3 ? 0 : 1; float t0 = ev[i] * T, t1 = t0 + 0.28f;
          if (t >= t1 && Share(sh.dim, Tow.dim)) { hp -= 1; Tow.flash = Mathf.Max(Tow.flash, 1 - (t - t1) / 0.3f); if (t < t1 + 0.04f) snd = "drum"; }
          if (t >= t0 && t < t1) { bo[slot] = true; float q = (t - t0) / 0.28f; for (int k = 0; k < 2; k++) { var g = bolt[k, slot]; bool on = Share(sh.dim, viewer[k]); g.SetActive(on); if (on) g.transform.position = Vector3.Lerp(World(sh, k) + Vector3.up * 1.2f, World(Tow, k) + Vector3.up * 1.0f, q); } }
        }
      }
      for (int slot = 0; slot < 2; slot++) if (!bo[slot]) for (int k = 0; k < 2; k++) bolt[k, slot].SetActive(false);
      // draw every object once per floor, but only where its value shares a bit with that floor's viewer
      foreach (var e in ents) for (int k = 0; k < 2; k++) {
        bool on = e.on && Share(e.dim, viewer[k]) && (k == 0 || two); e.g[k].SetActive(on); float fl = Mathf.Clamp01(e.flash);
        if (on) { e.g[k].transform.position = World(e, k) + new Vector3(e == B ? 0.14f * fl : 0, 0, 0); e.g[k].transform.localScale = Vector3.one * (1 + 0.12f * fl); }
        Stage.Mark("m" + e.id + k, World(e, k) + Vector3.up * e.h); Stage.Mark("f" + e.id + k, World(e, k)); Stage.Val("v" + e.id + k, on ? 1 : 0);
      }
      foreach (var e in ents) Stage.Val("d" + e.id, e.dim);
      float ca = t - cast; bool rOn = n == "D4" && ca >= 0 && ca < 0.6f;
      for (int k = 0; k < 2; k++) for (int j = 0; j < 2; j++) { var g = ring[k, j]; g.SetActive(rOn); if (rOn) { float r = 0.3f + 1.3f * Stage.Ease(ca / 0.5f); g.transform.position = World(j == 0 ? A : B, k) + Vector3.up * 0.05f; g.transform.localScale = new Vector3(r, 1, r); } }
      if (rOn) { ringM.SetColor("_Color", Stage.Hex(0x4be3c6, 0.6f * (1 - ca / 0.6f))); if (ca < 0.04f) snd = "whoosh"; }
      if (n == "D1" && u >= 0.9f && u < 0.9f + 2.5f / Mathf.Max(1, s.frames)) snd = "drum";
      int tags = n == "D1" ? 0 : (n == "D2" ? Mathf.FloorToInt(Stage.Seg(u, 0.1f, 0.7f) * 7.999f) : 7);
      Stage.Mark("mF0", new Vector3(-4.0f, 0, ZC0 - 1.6f)); Stage.Mark("mF1", new Vector3(-4.0f, 0, ZC1 - 1.6f));
      Stage.Val("two", two ? 1 : 0); Stage.Val("ax", A.p.x); Stage.Val("tags", tags); Stage.Val("links", links); Stage.Val("hitch", n == "D1" && u >= 0.9f ? 1 : 0); Stage.Val("cast", t >= cast ? 1 : 0);
      Stage.Val("chk", chk); Stage.Val("chkAge", chkAge); Stage.Val("snap", snapAge); Stage.Val("aOver", aOver ? 1 : 0); Stage.Val("hp", hp); Stage.Txt("snd", snd);
    }
  }
}
