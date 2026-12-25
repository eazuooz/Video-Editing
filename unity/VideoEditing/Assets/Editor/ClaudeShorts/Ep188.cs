// 188 - Why every window of a night city shows a different room although no rooms exist: each window has a room number, a number drawn for that room picks one of four room pictures, and a second number decides whether the light is on (on when it is below a threshold).
// Self-authored teaching model: 25 windows, fixed tables of numbers per room number, four room pictures built as small boxes, threshold 40 (all our own choices). No commercial game code, art or sound.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
namespace ClaudeShorts {
  public class Ep188 : IEpisode {
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static readonly Dictionary<int, Material> flat = new Dictionary<int, Material>();
    static Material F(int rgb) { Material m; if (!flat.TryGetValue(rgb, out m) || m == null) { m = Stage.Shaded("Universal Render Pipeline/Unlit"); m.SetColor("_BaseColor", Stage.Hex(rgb)); flat[rgb] = m; } return m; }
    const int NC = 5, NR = 5, NW = 25, TH = 40; const float PX = 1.3f, PY = 1.15f, OW = 1.0f, OH = 0.85f, DEP = 0.7f, Y0 = 1.0f;
    static readonly int[] R1 = { 33, 37, 78, 65, 33, 53, 22, 0, 66, 36, 7, 33, 28, 82, 34, 65, 2, 7, 83, 8, 72, 86, 50, 72, 22 }, R2 = { 87, 57, 83, 91, 39, 25, 1, 31, 42, 93, 12, 5, 32, 23, 76, 54, 51, 72, 64, 98, 44, 19, 10, 60, 68 }, RX = { 77, 14, 79, 68, 1, 87, 81, 38, 50, 46, 14, 27, 98, 3, 18, 12, 12, 4, 87, 75, 2, 96, 5, 98, 6, 39, 96, 58, 64, 80, 84, 36, 85, 98, 16, 83, 16, 0, 38, 47, 85, 54, 24, 46, 47, 93, 42, 63, 56, 87, 36, 39, 56, 21, 26, 34, 48, 50, 52, 13, 18, 89, 95, 32, 58, 59, 99, 82, 34, 2, 33, 33, 99, 49, 23, 19, 90, 79, 86, 1, 32, 71, 35, 84, 2, 20, 33, 15, 57, 48, 8, 48, 19, 70, 44, 88, 94, 29, 66, 1, 48, 54, 61, 68, 58, 30, 46, 34, 71, 37, 35, 46, 75, 70, 33, 68, 23, 33, 12, 33, 82, 59, 69, 68, 66, 38, 30, 99, 0, 93, 64, 37, 8, 39, 0, 6, 62, 40, 94, 88, 17, 46, 76, 68, 61, 94, 48, 66, 37, 17, 23, 99, 4, 22, 93, 15, 32, 87, 40, 5, 86, 96, 79 }, KX = { 0, 3, 1, 2, 2, 1, 0, 3, 1, 2, 1, 3, 0, 1, 3, 2, 0, 2, 0, 0, 0, 1, 3, 3, 0, 3, 3, 1, 3, 1, 0, 1, 3, 2, 2, 3, 3, 0, 1, 2, 3, 3, 3, 0, 0, 0, 0, 0, 2, 1, 1, 1, 1, 2, 2, 3, 1, 1, 2, 0, 0, 1, 3, 3, 1, 1, 0, 1, 3, 1, 1, 3, 0, 3, 0, 3, 0, 3, 2, 1, 2, 1, 2, 0, 0, 2, 3, 0, 0, 2, 3, 3, 0, 1, 0, 2, 3, 1, 1, 1, 3, 0, 2, 3, 0, 3, 0, 0, 0, 3, 1, 0, 3, 1, 0, 1, 0, 0, 1, 3, 3, 1, 3, 0, 1, 2, 0, 1, 2, 1, 2, 1, 1, 2, 3, 2, 0, 0, 1, 1, 0, 2, 0, 2, 1, 0, 3, 3, 2, 2, 2, 1, 0, 0, 2, 2, 1, 3, 0, 1, 1, 3, 0 };
    static readonly int[] WALL = { 0xffd75e, 0x66dff0, 0xff9a6e, 0x8fe08a }, FLOOR = { 0xb98a35, 0x2f8f9c, 0xb5583a, 0x4c9a52 }, SIDE = { 0xe8bd48, 0x4cc6d8, 0xe9815a, 0x74c873 }, CEIL = { 0xfff0b0, 0xbdf3fa, 0xffd0b8, 0xcff3cb };
    const int DARK = 0x1a2340, DARK2 = 0x121930, DARKF = 0x2c3760, OFFW = 0x18203a;
    static readonly float[][] FARB = { new[] { -6.3f, 1.5f, 4f, 8f }, new[] { 5.6f, 1.0f, 3f, 6f }, new[] { -11.2f, 4.5f, 5f, 9f }, new[] { 9.6f, 3.5f, 4f, 7f }, new[] { 14.6f, 6.0f, 4f, 10f } };
    class Win { public Renderer back, floor, ceil, sl, sr; public GameObject[] fur = new GameObject[4]; public Renderer[][] fr = new Renderer[4][]; public Material[][] fm = new Material[4][]; public Vector3 c; }
    readonly Win[] win = new Win[NW]; GameObject city; readonly List<Renderer> far = new List<Renderer>();
    static Renderer R(GameObject g) { return g.GetComponent<Renderer>(); }
    static void P(Transform T, Vector3 pos, Vector3 size, int rgb, List<Renderer> rs, List<Material> ms, bool ball = false) { var g = ball ? Stage.Ball(pos, size.x / 2, F(rgb), T) : Stage.Box(pos, size, F(rgb), T); rs.Add(R(g)); ms.Add(F(rgb)); }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x0b1022); Stage.sun.transform.rotation = Quaternion.Euler(38, -32, 0); Stage.sun.intensity = 0.55f; Stage.sun.color = Stage.Hex(0xb9c8ff); QualitySettings.shadowDistance = 60;
      RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = Stage.Hex(0x4a5c80); RenderSettings.ambientEquatorColor = Stage.Hex(0x35415e); RenderSettings.ambientGroundColor = Stage.Hex(0x232b40);
      var P0 = Stage.Group("town").transform; var gr = Stage.MeshObj(Stage.Disc(64), L(0x1b2030, 0.1f), P0, "ground").transform; gr.localScale = V(120, 1, 120); gr.localPosition = V(0, -0.02f, 0); Stage.Box(V(0, 0.05f, -1.4f), V(60, 0.1f, 2.2f), L(0x2c3348, 0.1f), P0);
      var rnd = new System.Random(5); for (int i = 0; i < 70; i++) Stage.Ball(V((float)rnd.NextDouble() * 110 - 55, 5 + (float)rnd.NextDouble() * 34, 60), 0.07f + 0.08f * (float)rnd.NextDouble(), F(0xcfd8ff), P0); Stage.Ball(V(15, 24, 60), 2.2f, F(0xf3f0d8), P0);
      Material wall = L(0x343d57, 0.15f), trim = L(0x4a5578, 0.2f); float W = NC * PX, H = NR * PY;
      for (int c = 0; c <= NC; c++) Stage.Box(V((c - NC / 2f) * PX, Y0 + H / 2, 0), V(PX - OW, H, 0.3f), wall, P0); for (int r = 0; r <= NR; r++) Stage.Box(V(0, Y0 + r * PY, 0), V(W + 0.3f, PY - OH, 0.3f), wall, P0);
      Stage.Box(V(0, Y0 / 2 - 0.075f, 0.2f), V(W + 0.3f, Y0 - 0.15f, 0.7f), L(0x262d42, 0.15f), P0); Stage.Box(V(0, Y0 + H + 0.3f, 0.05f), V(W + 0.6f, 0.3f, 0.6f), trim, P0); Stage.Box(V(0, (Y0 + H + 0.45f) / 2, DEP + 1.55f), V(W + 0.3f, Y0 + H + 0.45f, 3.0f), L(0x262d42, 0.15f), P0);
      Stage.Box(V(0, 0.55f, -0.16f), V(0.9f, 1.0f, 0.06f), L(0x1a2033, 0.2f), P0); Stage.Box(V(0, 1.12f, -0.2f), V(1.3f, 0.1f, 0.3f), trim, P0);
      for (int i = 0; i < NW; i++) {
        int c = i % NC, r = i / NC; float cx = (c - (NC - 1) / 2f) * PX, cy = Y0 + (NR - 1 - r) * PY + PY / 2, yf = cy - 0.475f; var w = new Win(); win[i] = w; w.c = V(cx, cy, 0); var T = Stage.Group("room" + i, P0).transform;
        w.back = R(Stage.Box(V(cx, cy, DEP), V(1.12f, 0.97f, 0.02f), F(DARK), T)); w.floor = R(Stage.Box(V(cx, cy - 0.485f, DEP / 2 + 0.08f), V(1.12f, 0.02f, DEP), F(DARK2), T)); w.ceil = R(Stage.Box(V(cx, cy + 0.485f, DEP / 2 + 0.08f), V(1.12f, 0.02f, DEP), F(DARK2), T));
        w.sl = R(Stage.Box(V(cx - 0.56f, cy, DEP / 2 + 0.08f), V(0.02f, 0.97f, DEP), F(DARK2), T)); w.sr = R(Stage.Box(V(cx + 0.56f, cy, DEP / 2 + 0.08f), V(0.02f, 0.97f, DEP), F(DARK2), T)); Stage.Box(V(cx, cy - OH / 2 - 0.03f, -0.17f), V(OW + 0.12f, 0.06f, 0.1f), trim, T);
        for (int k = 0; k < 4; k++) { var g = Stage.Group("fur" + k, T); w.fur[k] = g; var G = g.transform; var rs = new List<Renderer>(); var ms = new List<Material>();
          if (k == 0) { P(G, V(cx + 0.27f, yf + 0.3f, 0.5f), V(0.03f, 0.6f, 0.03f), 0x6b5526, rs, ms); P(G, V(cx + 0.27f, yf + 0.64f, 0.5f), V(0.24f, 0.17f, 0.24f), 0xfffbe0, rs, ms); P(G, V(cx - 0.2f, yf + 0.14f, 0.48f), V(0.38f, 0.28f, 0.3f), 0xb9652c, rs, ms); P(G, V(cx - 0.2f, yf + 0.38f, 0.6f), V(0.38f, 0.3f, 0.08f), 0x9c5222, rs, ms); }
          if (k == 1) { P(G, V(cx, yf + 0.12f, 0.48f), V(0.72f, 0.24f, 0.3f), 0x275f8f, rs, ms); P(G, V(cx, yf + 0.34f, 0.6f), V(0.72f, 0.3f, 0.08f), 0x1f4e78, rs, ms); P(G, V(cx, cy + 0.22f, DEP - 0.03f), V(0.34f, 0.22f, 0.02f), 0xffffff, rs, ms); P(G, V(cx, cy + 0.22f, DEP - 0.045f), V(0.26f, 0.14f, 0.02f), 0xff8a5c, rs, ms); }
          if (k == 2) { P(G, V(cx - 0.26f, yf + 0.4f, 0.6f), V(0.42f, 0.8f, 0.14f), 0x7a3f24, rs, ms); int[] bk = { 0xfff0a8, 0x8fd0ff, 0xffffff }; for (int j = 0; j < 3; j++) P(G, V(cx - 0.26f, yf + 0.2f + 0.22f * j, 0.52f), V(0.34f, 0.11f, 0.02f), bk[j], rs, ms); P(G, V(cx + 0.26f, yf + 0.26f, 0.48f), V(0.4f, 0.04f, 0.28f), 0x8a4a2a, rs, ms); P(G, V(cx + 0.26f, yf + 0.13f, 0.48f), V(0.05f, 0.26f, 0.05f), 0x8a4a2a, rs, ms); }
          if (k == 3) { P(G, V(cx + 0.28f, yf + 0.1f, 0.48f), V(0.17f, 0.2f, 0.17f), 0xb5563c, rs, ms); P(G, V(cx + 0.28f, yf + 0.4f, 0.48f), V(0.36f, 0.36f, 0.36f), 0x1f7a3a, rs, ms, true); P(G, V(cx - 0.2f, yf + 0.2f, 0.48f), V(0.42f, 0.04f, 0.3f), 0xf4eedc, rs, ms); P(G, V(cx - 0.2f, yf + 0.1f, 0.48f), V(0.05f, 0.2f, 0.05f), 0xf4eedc, rs, ms); }
          w.fr[k] = rs.ToArray(); w.fm[k] = ms.ToArray(); }
      }
      city = Stage.Group("city", P0); var C = city.transform; foreach (var b in FARB) { int nc = (int)b[2], nr = (int)b[3]; float bw = nc * 1.15f + 0.5f, bh = nr * 1.0f + 1.6f; Stage.Box(V(b[0], bh / 2, b[1] + 1.5f), V(bw, bh, 3.0f), L(0x283048, 0.15f), C); Stage.Box(V(b[0], bh + 0.12f, b[1] + 1.4f), V(bw + 0.3f, 0.24f, 3.2f), L(0x3a4466, 0.2f), C);
        for (int r = 0; r < nr; r++) for (int c = 0; c < nc; c++) far.Add(R(Stage.Box(V(b[0] + (c - (nc - 1) / 2f) * 1.15f, 1.3f + (nr - 1 - r) * 1.0f + 0.35f, b[1] - 0.02f), V(0.82f, 0.62f, 0.04f), F(OFFW), C))); }
    }
    void Set(int i, int k, bool on) {
      var w = win[i]; w.back.sharedMaterial = F(on ? WALL[k] : DARK); w.floor.sharedMaterial = F(on ? FLOOR[k] : DARK2); w.ceil.sharedMaterial = F(on ? CEIL[k] : DARK2); w.sl.sharedMaterial = w.sr.sharedMaterial = F(on ? SIDE[k] : DARK2);
      for (int j = 0; j < 4; j++) { w.fur[j].SetActive(j == k); if (j == k) for (int q = 0; q < w.fr[j].Length; q++) w.fr[j][q].sharedMaterial = on ? w.fm[j][q] : F(DARKF); }
    }
    public void Frame(Shot s, int f, float u, float t) {
      string snd = "", n = s.name; float du = 1f / Mathf.Max(1, s.frames); Func<float, bool> At = x => u >= x && u - du < x; bool wide = n == "D5"; city.SetActive(wide);
      if (wide) Stage.Look(V(-4.5f, 4.6f, -27f), V(0.9f, 4.1f, 0), 34); else Stage.Look(V(-2.6f, 3.0f, -12.2f), V(0, 3.36f, 0), 38);
      float cNow = wide ? Mathf.Lerp(6, 88, Stage.Ease(Stage.Seg(u, 0.08f, 0.86f))) : TH, cPrev = wide ? Mathf.Lerp(6, 88, Stage.Ease(Stage.Seg(u - du, 0.08f, 0.86f))) : TH; int lit = 0, shown = 0;
      for (int i = 0; i < NW; i++) {
        int kind = 0; bool on = true; float order = (i + 0.5f) / NW;
        if (n == "D2") { float a = 0.40f + 0.48f * order; if (u >= a) shown++; if (i % NC == 0 && At(a)) snd = "knock"; }
        else if (n == "D3") { float a = 0.12f + 0.6f * order; if (u >= a) { kind = R1[i] / 25; shown++; } if (i % NC == 0 && At(a)) snd = "psst"; }
        else if (n == "D4") { kind = R1[i] / 25; float a = 0.34f + 0.48f * order; if (u >= a) { shown++; on = R2[i] < TH; } if (i % NC == 0 && At(a)) snd = "soft"; }
        else if (wide) { kind = R1[i] / 25; on = R2[i] < cNow; }
        Set(i, kind, on); if (on) lit++; Stage.Mark("w" + i, win[i].c);
      }
      int tot = NW; if (wide) { for (int j = 0; j < far.Count; j++) { bool on = RX[j] < cNow; far[j].sharedMaterial = F(on ? WALL[KX[j]] : OFFW); if (on) lit++; } tot += far.Count; if ((int)(cNow / 7) != (int)(cPrev / 7)) snd = "soft"; }
      Stage.Val("c", cNow); Stage.Val("lit", lit); Stage.Val("tot", tot); Stage.Val("shown", shown); Stage.Txt("snd", snd);
    }
  }
}
