using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 144: one crate, two cars, three computers. Every road strip is one computer's own force calculation (baked in Build); only the moment each car's start signal arrives differs.
  public class Ep144 : IEpisode {
    const string CARS = "Assets/ThirdParty/YamyamAssetLibrary/009-cars-2-low-poly-cute-unity-godot-project/Low Poly Cars Stylized/Prefabs/";
    const float STOP_X = 0.35f, LAG = 0.42f, CAR0 = 2.62f, LEN = 1.72f, CRATE = 0.98f, HOP = 0.36f; // the lag is enlarged so it can be seen
    class Rec { public float[] a, b, c; } Rec mine, his, judge;
    readonly List<Transform> fans = new List<Transform>(); class Strip { public GameObject root, red, blue, crate, frame; public Transform[] wheels; public Material rim; }
    readonly Strip[] st = new Strip[3]; GameObject ghost, ghostCrate; readonly GameObject[] mail = new GameObject[4], dots = new GameObject[12]; GameObject key, keyCap; Material yel, mint, redM, dotM; LineRenderer guide;
    static Material L(int c, float s = 0.18f) { return Stage.Lit(Stage.Hex(c), s); }
    static GameObject Child(PrimitiveType k, Transform p, Vector3 at, Vector3 s, Material m, Vector3 rot = default) { var g = Stage.Prim(k, at, s, m, p); g.transform.localRotation = Quaternion.Euler(rot); return g; }
    // Both cars push with the same motor; contacts are stiff damped springs, the crate also rubs on the road. Left and right are treated identically, so equal starts end in the middle.
    static Rec Bake(float ta, float tb, bool hasBlue, int frames) {
      var rec = new Rec { a = new float[frames], b = new float[frames], c = new float[frames] }; double xa = -CAR0, xb = CAR0, xc = 0, va = 0, vb = 0, vc = 0; const int SUB = 80; double dt = 1.0 / 60 / SUB, reach = (LEN + CRATE) / 2;
      for (int f = 0; f < frames; f++) {
        rec.a[f] = (float)xa; rec.b[f] = (float)xb; rec.c[f] = (float)xc;
        for (int k = 0; k < SUB; k++) {
          double t = f / 60.0 + k * dt, off = 2.3; double fa = t >= ta && t < off ? 7.5 : 0, fb = hasBlue && t >= tb && t < off ? -7.5 : 0; fa -= (t < off ? 1.3 : 5) * va; fb -= (t < off ? 1.3 : 5) * vb;
          double pa = reach - (xc - xa), pb = reach - (xb - xc), ca = pa > 0 ? Math.Max(0, 2600 * pa + 34 * (va - vc)) : 0, cb = pb > 0 ? Math.Max(0, 2600 * pb + 34 * (vc - vb)) : 0; double fc = ca - cb, rub = 2.6; va += (fa - ca) * dt; vb += (fb + cb) * dt; double nv = vc + fc / 0.8 * dt, dr = rub / 0.8 * dt; vc = Math.Abs(nv) <= dr ? 0 : nv - Math.Sign(nv) * dr; xa += va * dt; xb += vb * dt; xc += vc * dt;
        }
      }
      return rec;
    }
    static float At(float[] v, float t) { float f = Mathf.Clamp(t * 60, 0, v.Length - 1.001f); int i = (int)f; return Mathf.Lerp(v[i], v[i + 1], f - i); }
    static GameObject Car(string path, Transform p, float yaw) {
      var h = new GameObject("car"); h.transform.SetParent(p, false); var g = Stage.Spawn(CARS + path, Vector3.zero, 0, 1); var b = Stage.BoundsOf(g); bool alongZ = b.size.z > b.size.x; float k = LEN / Mathf.Max(b.size.x, b.size.z); g.transform.localScale = Vector3.one * k; g.transform.rotation = Quaternion.Euler(0, yaw + (alongZ ? 0 : 90), 0); b = Stage.BoundsOf(g); g.transform.position -= new Vector3(b.center.x, b.min.y, b.center.z); g.transform.SetParent(h.transform, false); return h;
    }
    void MakeStrip(int i, int rim) {
      var s = st[i] = new Strip(); s.root = new GameObject("strip" + i); var t = s.root.transform; const PrimitiveType B = PrimitiveType.Cube, C = PrimitiveType.Cylinder, S = PrimitiveType.Sphere; s.rim = L(rim, 0.35f);
      const float W = 7.3f; s.frame = Child(B, t, new Vector3(0, -0.2f, 0.42f), new Vector3(W + 0.24f, 0.3f, 3.5f), s.rim); Child(B, t, new Vector3(0, -0.04f, 0.42f), new Vector3(W, 0.08f, 3.26f), L(0x7fc26a)); Child(B, t, new Vector3(0, -0.01f, -0.20f), new Vector3(W, 0.06f, 1.62f), L(0x586072));
      for (int k = -4; k <= 4; k++) Child(B, t, new Vector3(k * 0.82f, 0.022f, -0.88f), new Vector3(0.44f, 0.012f, 0.07f), L(0xf4f1e4)); for (int k = -7; k <= 7; k++) { Child(B, t, new Vector3(k * W / 15, 0.05f, 0.66f), new Vector3(W / 15, 0.12f, 0.12f), L(k % 2 == 0 ? 0xe8503f : 0xfdf6e6)); Child(B, t, new Vector3(k * W / 15, 0.03f, -1.08f), new Vector3(W / 15, 0.07f, 0.09f), L(k % 2 == 0 ? 0xfdf6e6 : 0xe8503f)); }
      // a small stand with cheering spectators, two trees and cones
      var bench = L(0xb98458); for (int q = 0; q < 2; q++) Child(B, t, new Vector3(0.1f, 0.13f + 0.13f * q, 1.12f + 0.40f * q), new Vector3(4.7f, 0.26f + 0.26f * q, 0.40f), bench); int[] shirt = { 0xf6c33c, 0x4cb56a, 0x9a6bd8, 0xf08a2c, 0x3f8fe0, 0xe8503f, 0xfdf6e6 }, skin = { 0xf3c9a0, 0xd99e6e, 0xf7d8b8, 0x9c6a45 }, hair = { 0x4a2f22, 0x2b2430, 0xc98a3a, 0x8a3a2a };
      for (int q = 0; q < 2; q++) for (int k = 0; k < 11; k++) { int h = (k * 5 + q * 17 + i * 11 + k * k) % 28; var g = new GameObject("fan"); g.transform.SetParent(t, false); g.transform.localPosition = new Vector3(-2.05f + 0.43f * k + 0.1f * q, 0.26f + 0.26f * q, 1.10f + 0.40f * q); Child(C, g.transform, new Vector3(0, 0.12f, 0), new Vector3(0.22f, 0.12f, 0.18f), L(shirt[h % 7])); Child(S, g.transform, new Vector3(0, 0.34f, 0), Vector3.one * 0.23f, L(skin[h % 4])); Child(S, g.transform, new Vector3(0, 0.39f, 0.03f), new Vector3(0.24f, 0.19f, 0.22f), L(hair[(h / 3) % 4])); foreach (int e in new[] { -1, 1 }) Child(S, g.transform, new Vector3(0.05f * e, 0.35f, -0.105f), Vector3.one * 0.032f, L(0x20242e)); fans.Add(g.transform); }
      foreach (float x in new[] { -3.05f, 3.1f }) { Child(C, t, new Vector3(x, 0.2f, 1.35f), new Vector3(0.12f, 0.24f, 0.12f), L(0x8a5a34)); Child(S, t, new Vector3(x, 0.66f, 1.35f), Vector3.one * 0.74f, L(0x3f9a56)); Child(S, t, new Vector3(x + 0.16f, 0.94f, 1.33f), Vector3.one * 0.5f, L(0x58b266)); }
      foreach (float x in new[] { -3.3f, -2.6f, 2.65f, 3.35f }) { var c = Stage.MeshObj(Stage.Cone(), L(0xf08a2c), t); c.transform.localPosition = new Vector3(x, 0.03f, 0.88f); c.transform.localScale = new Vector3(0.10f, 0.32f, 0.10f); }
      s.red = Car("Car 1/" + RED, t, 90); s.blue = Car("Car 1/" + BLUE, t, -90); s.crate = new GameObject("crate"); s.crate.transform.SetParent(t, false); Crate(s.crate.transform, 1, null);
    }
    static void Crate(Transform t, float a, Material one) { var wood = one ?? L(0xd79a55); var dark = one ?? L(0xa86a30); const PrimitiveType B = PrimitiveType.Cube; float h = CRATE, e = 0.13f; Child(B, t, new Vector3(0, h / 2, 0), Vector3.one * (h - 0.05f), wood); foreach (int x in new[] { -1, 1 }) foreach (int z in new[] { -1, 1 }) { Child(B, t, new Vector3(x * (h - e) / 2, h / 2, z * (h - e) / 2), new Vector3(e, h, e), dark); Child(B, t, new Vector3(0, x > 0 ? h - e / 2 : e / 2, z * (h - e) / 2), new Vector3(h, e, e), dark); Child(B, t, new Vector3(x * (h - e) / 2, z > 0 ? h - e / 2 : e / 2, 0), new Vector3(e, e, h), dark); } Child(B, t, new Vector3(0, h / 2, -(h - 0.03f) / 2), new Vector3(0.11f, h * 1.12f, 0.03f), dark, new Vector3(0, 0, 45)); }
    static string RED = "Car_1_MC_A.prefab", BLUE = "Car_1_MC_B.prefab";
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x9cc9dc); yel = Stage.Flat(Stage.Hex(0xffd23c), true); mint = Stage.Flat(Stage.Hex(0x3fe0ae), true); redM = Stage.Flat(Stage.Hex(0xff5a48), true); dotM = Stage.Flat(Stage.Hex(0xffd23c), true);
      MakeStrip(0, 0xe8503f); MakeStrip(1, 0xf6c33c); MakeStrip(2, 0x3f8fe0);
      Stage.Box(new Vector3(0, -3f, 6), new Vector3(60, 0.2f, 60), L(0x9cc9dc, 0f)); Stage.sun.shadowStrength = 0.55f;
      for (int i = 0; i < 4; i++) { var g = mail[i] = new GameObject("mail"); Child(PrimitiveType.Cube, g.transform, Vector3.zero, new Vector3(0.66f, 0.44f, 0.05f), L(0xfffaf0)); Child(PrimitiveType.Cube, g.transform, new Vector3(-0.15f, 0.07f, -0.03f), new Vector3(0.40f, 0.045f, 0.02f), L(0xb7bfcc), new Vector3(0, 0, -33)); Child(PrimitiveType.Cube, g.transform, new Vector3(0.15f, 0.07f, -0.03f), new Vector3(0.40f, 0.045f, 0.02f), L(0xb7bfcc), new Vector3(0, 0, 33)); Child(PrimitiveType.Sphere, g.transform, new Vector3(0, -0.03f, -0.035f), new Vector3(0.15f, 0.15f, 0.03f), L(i == 0 ? 0xe8503f : i == 1 ? 0x3f8fe0 : 0xf6c33c)); }
      var gm = Stage.Flat(Stage.Hex(0xffd23c, 0.45f)); ghost = Car("Car 1/" + RED, null, 90); Stage.Tint(ghost, gm); ghostCrate = new GameObject("ghostCrate"); Crate(ghostCrate.transform, 1, gm);
      for (int i = 0; i < dots.Length; i++) dots[i] = Stage.Ball(Vector3.zero, 0.10f, dotM); guide = Stage.Line(yel, 0.05f);
      key = new GameObject("key"); Child(PrimitiveType.Cube, key.transform, new Vector3(0, 0.07f, 0), new Vector3(0.86f, 0.14f, 0.86f), L(0x2b3346)); keyCap = new GameObject("cap"); keyCap.transform.SetParent(key.transform, false); Child(PrimitiveType.Cube, keyCap.transform, new Vector3(0, 0.24f, 0), new Vector3(0.70f, 0.24f, 0.70f), L(0xfdf6e6)); Child(PrimitiveType.Cube, keyCap.transform, new Vector3(-0.05f, 0.365f, 0), new Vector3(0.30f, 0.02f, 0.10f), L(0xe8503f)); var tri = Stage.MeshObj(Stage.Cone(3), L(0xe8503f), keyCap.transform); tri.transform.localPosition = new Vector3(0.06f, 0.365f, 0); tri.transform.localRotation = Quaternion.Euler(0, 0, -90); tri.transform.localScale = new Vector3(0.02f, 0.2f, 0.15f);
      mine = Bake(0, LAG, true, 300); his = Bake(LAG, 0, true, 300); judge = Bake(LAG, LAG, true, 300);
      Debug.Log("CRATE mine " + mine.c[299] + " his " + his.c[299] + " judge " + judge.c[299]);
    }
    void Set(int i, Vector3 at, float a, float b, float c, bool blue = true, bool crate = true) { var s = st[i]; s.root.SetActive(true); s.root.transform.position = at; s.red.transform.localPosition = new Vector3(a, 0.02f, -0.2f); s.blue.SetActive(blue); s.blue.transform.localPosition = new Vector3(b, 0.02f, -0.2f); s.crate.SetActive(crate); s.crate.transform.localPosition = new Vector3(c, 0.02f, -0.2f); }
    void Fly(int i, Vector3 a, Vector3 b, float u) { mail[i].SetActive(u > 0 && u < 1); if (u <= 0 || u >= 1) return; mail[i].transform.position = Vector3.Lerp(a, b, u) + new Vector3(0, 0.7f, -1.5f) + Vector3.up * 0.25f * Mathf.Sin(u * Mathf.PI); mail[i].transform.rotation = Quaternion.Euler(20, 0, 8 * Mathf.Sin(u * 12)); }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f, k2 = s.P("k2", 1) * T; foreach (var x in st) x.root.SetActive(false); foreach (var m in mail) m.SetActive(false); foreach (var d in dots) d.SetActive(false); ghost.SetActive(false); ghostCrate.SetActive(false); key.SetActive(false); guide.enabled = false; float half = 3.6f; var at = new Vector3(0, 0.18f, 0.18f);
      const float UP = 1.42f; int fi = 0; foreach (var q in fans) { fi++; var lp = q.localPosition; float bs = (fi - 1) / 11 % 2 == 0 ? 0.26f : 0.52f; lp.y = bs + 0.05f * Mathf.Abs(Mathf.Sin(t * 7 + fi * 1.7f)); q.localPosition = lp; } Vector3 top = new Vector3(0, UP, UP), bot = new Vector3(0, -UP, -UP);
      switch (s.name) {
        case "D1": { // the same start, calculated twice with the other car's signal arriving late
          float r = t < k2 ? t - 0.35f : t - k2 - 0.15f; Set(0, top, At(mine.a, r), At(mine.b, r), At(mine.c, r)); Set(2, bot, At(his.a, r), At(his.b, r), At(his.c, r)); bool gap = r > 2.05f; Stage.Val("gap", gap ? 1 : 0); Stage.Val("late", t > k2 && r < LAG + 0.05f && r > -0.1f ? 1 : 0); Stage.Val("again", t > k2 ? 1 : 0);
          Stage.Mark("c0", top + new Vector3(At(mine.c, r), 0.05f, -0.75f)); Stage.Mark("c1", bot + new Vector3(At(his.c, r), 1.0f, -0.2f)); Stage.Mark("late0", top + new Vector3(At(mine.b, r), 0.45f, -0.2f)); Stage.Mark("late1", bot + new Vector3(At(his.a, r), 0.45f, -0.2f)); break; }
        case "D2": { // a referee road arrives between the two; then the starts travel to it and its positions travel back
          var mid = Vector3.zero; float inn = Stage.Ease(Stage.Seg(t, 0.15f, 0.75f * k2)), G = Mathf.Lerp(UP, 2.05f, inn); top = new Vector3(0, G, G); bot = new Vector3(0, -G, -G); half = Mathf.Lerp(3.6f, 4.62f, inn); float r = t - k2 + 0.15f, w = r - LAG;
          Set(0, top, At(judge.a, w), At(judge.b, w), At(judge.c, w)); Set(2, bot, At(judge.a, w), At(judge.b, w), At(judge.c, w)); if (inn > 0.02f) { float dz = (1 - inn) * 9; Set(1, new Vector3(dz, 0, 0), At(judge.a, r), At(judge.b, r), At(judge.c, r)); st[1].root.transform.rotation = Quaternion.identity; }
          Fly(0, top + Vector3.left * 2.6f, mid + Vector3.left * 2.6f, (r + 0.05f) / LAG); Fly(1, bot + Vector3.right * 2.6f, mid + Vector3.right * 2.6f, (r + 0.05f) / LAG);
          if (r > LAG && r < 3.2f) { float p = Mathf.Repeat(r - LAG, 0.5f) / LAG; Fly(2, mid + Vector3.right * 2.2f, top + Vector3.right * 2.2f, p); Fly(3, mid + Vector3.left * 2.2f, bot + Vector3.left * 2.2f, p); }
          bool same = w > 1.75f; if (same) { guide.enabled = true; float gx = At(judge.c, w); Stage.SetLine(guide, new[] { top + new Vector3(gx, 0.5f, -0.75f), bot + new Vector3(gx, 0.5f, -0.75f) }); } Stage.Val("same", same ? 1 : 0); Stage.Val("in", inn); Stage.Val("send", r > -0.02f && r < LAG + 0.1f ? 1 : 0); Stage.Val("back", r >= LAG + 0.1f ? 1 : 0); break; }
        case "D3": { // positions arrive every HOP seconds: shown as they are, then filled in between
          bool smooth = t >= k2; float r = smooth ? t - k2 - 0.1f : t - 0.2f; float X(float q) { q = Mathf.Clamp(q, 0, 2.7f); float e = q / 2.7f; return Mathf.Lerp(-1.2f, 2.5f, e * e * (3 - 2 * e)); } float x0 = X(r); Set(1, top, x0 - (LEN + CRATE) / 2, 0, x0, false);
          int n = Mathf.FloorToInt((r - LAG * 0.5f) / HOP); float had = X(Mathf.Max(0, n) * HOP); float shown = smooth ? X(Mathf.Max(0, r - LAG * 0.5f - HOP)) : had; Set(0, bot, shown - (LEN + CRATE) / 2, 0, shown, false);
          for (int i = 0; i < dots.Length && i <= n; i++) { float q = X(i * HOP); if (i > 0 && Mathf.Abs(q - X((i - 1) * HOP)) < 0.02f) continue; dots[i].SetActive(true); dots[i].transform.position = bot + new Vector3(q, 0.12f, -0.98f); } Stage.Val("n", Mathf.Max(0, n)); Stage.Val("smooth", smooth ? 1 : 0); Stage.Mark("crate", bot + new Vector3(shown, 0.5f, -0.2f)); float pf = Mathf.Repeat(r - LAG * 0.5f, HOP) / HOP; if (r > 0 && r < 3.0f) Fly(3, top + Vector3.right * (x0 + 0.2f), bot + Vector3.right * (x0 + 0.2f), pf); break; }
        case "D4": { // the same key press: waiting for the answer, or moving first and correcting a little
          float press = 0.95f, r = t - press; float wait = 2 * LAG; float D(float q) { q = Mathf.Max(0, q); return -CAR0 + 4.4f * (1 - Mathf.Exp(-q * 0.8f)) * Mathf.Clamp01(q * 3); } float REF(float q) { return Mathf.Min(D(q), STOP_X); }
          Set(1, top, REF(r - wait), 0, REF(r - wait) > 0.60f ? STOP_X + (LEN + CRATE) / 2 : STOP_X + (LEN + CRATE) / 2, false); float free = D(r); float hitAt = 0; for (float q = 0; q < 4; q += 0.02f) if (D(q) >= STOP_X) { hitAt = q; break; } float fixT = hitAt + LAG; float e = Stage.Ease(Stage.Seg(r, fixT, fixT + 0.45f)); float me = Mathf.Lerp(free, STOP_X, e); if (r > fixT + 0.45f) me = STOP_X;
          Set(0, bot, me, 0, 0, false, false); bool know = r > fixT - 0.02f; st[0].crate.SetActive(know); st[0].crate.transform.localPosition = new Vector3(STOP_X + (LEN + CRATE) / 2, 0.02f + 2.2f * (1 - Stage.Ease(Stage.Seg(r, fixT - 0.02f, fixT + 0.25f))), -0.2f);
          if (know && r < fixT + 0.75f) { ghost.SetActive(true); ghost.transform.position = bot + new Vector3(STOP_X, 0.03f, -0.2f); } key.SetActive(true); key.transform.position = new Vector3(-2.9f, -0.1f, -0.1f); keyCap.transform.localPosition = new Vector3(0, r > 0 && r < 1.8f ? -0.12f : 0, 0); Stage.Val("press", r > 0 ? 1 : 0); Stage.Val("wait", r > 0 && r < wait ? 1 : 0); Stage.Val("fix", know ? 1 : 0); Stage.Val("done", r > fixT + 0.5f ? 1 : 0); Stage.Mark("ghost", bot + new Vector3(STOP_X, 1.1f, -0.2f)); break; }
      }
      var dir = Quaternion.Euler(45, 0, 0) * Vector3.forward; Stage.Ortho(at - dir * 30, at, half); Stage.Mark("s0", top + new Vector3(-3.6f, 0f, -1.33f)); Stage.Mark("s1", bot + new Vector3(-3.6f, 0f, -1.33f)); Stage.Mark("sm", new Vector3(-3.6f, 0f, -1.33f));
    }
  }
}
