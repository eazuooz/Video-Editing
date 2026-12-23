using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static ClaudeShorts.Pix;
namespace ClaudeShorts {
  // 155: flat pixel people in a 3D village, joined by light, focus and glow. Every texture and person is drawn here pixel by pixel at 16 pixels per metre.
  public class Ep155 : IEpisode {
    const int PX = 16;
    // ---------- village ----------
    Texture2D brick, tileRed, tileBlue, grass, cobble, wood, bark; Texture2D[] leaf; List<Material> panes = new List<Material>(); List<Transform> pops = new List<Transform>(); List<Material> glows = new List<Material>(); List<Light> lamps = new List<Light>();
    Transform town; Doll hero; List<Doll> folk = new List<Doll>(); GameObject desk, plane, band, frontTree, big; Bounds houseA; Light fill;
    DepthOfField dof; Bloom bloom; Vignette vig; UniversalAdditionalCameraData cd;
    void House(Vector3 at, float w, float d, float h, float rh, bool timber, Texture2D roof, int wall, int seed) {
      var g = Stage.Group("house", town).transform; int W = Mathf.RoundToInt(w * PX), HH = Mathf.RoundToInt(h * PX); int door = W / 2, w1 = W / 5, w2 = W - W / 5;
      Func<int, int, int, bool> inWin = (x, y, c) => Mathf.Abs(x - c) <= 5 && y >= HH / 2 - 5 && y <= HH / 2 + 8;
      Func<int, int, int, int> win = (x, y, c) => { int a = x - (c - 5), b = y - (HH / 2 - 5); return a == 0 || a == 10 || b == 0 || b == 13 ? 1 : (a == 5 || b == 7 ? 2 : 3); };
      Func<int, int, bool, Color> face = (x, y, front) => {
        if (front) {
          if (Mathf.Abs(x - door) <= 8 && y < 27) { if (Mathf.Abs(x - door) >= 7 || y >= 25) return C(0x4a2f20); if (x - door == 4 && y == 12) return C(0xf0c14e); return C(0x8a5530, (x - door + 8) % 4 == 0 ? 0.7f : 0.95f + 0.12f * H(x / 4, y / 9, 3)); }
          foreach (int c in new[] { w1, w2 }) if (inWin(x, y, c)) { int k = win(x, y, c); return k == 1 ? C(0x5a3a24) : k == 2 ? C(0x7a5233) : C(0x7fa6c4, 0.75f + 0.03f * (y - x % 7)); }
          foreach (int c in new[] { w1, w2 }) if (Mathf.Abs(x - c) <= 6 && y >= HH / 2 - 9 && y < HH / 2 - 5) return y == HH / 2 - 6 && H(x, 1, seed) > 0.35f ? C(H(x, 2, seed) > 0.5f ? 0xe86a7a : 0xf2d25c) : C(y >= HH / 2 - 7 ? 0x4f8a3c : 0x6b4428);
        }
        if (y < 8) return Brick(x, y, 0x8d8a86, seed + 5);
        if (!timber) return Brick(x, y, wall, seed);
        if (y < 11 || y > HH - 4 || x % (W / 3) < 3 || Mathf.Abs(y - (HH / 2 + 12)) < 2) return C(0x6b4226, 0.88f + 0.2f * H(x / 5, y / 5, seed)); return C(wall, 0.93f + 0.09f * H(x / 2, y / 2, seed));
      };
      var fm = Mat(Tex(W, HH, (x, y) => face(x, y, true), true), false, Tex(W, HH, (x, y) => { foreach (int c in new[] { w1, w2 }) if (inWin(x, y, c) && win(x, y, c) == 3) return C(0xffc46a); return Color.black; }, true)); panes.Add(fm);
      var sm = Mat(Tex(W, HH, (x, y) => face(x, y, false))); var b = new MB(); b.Quad(new Vector3(-w / 2, 0, -d / 2), new Vector3(w, 0, 0), new Vector3(0, h, 0), 0, 0, 1, 1); Stage.MeshObj(b.Make(), fm, g);
      b = new MB(); b.Quad(new Vector3(w / 2, 0, -d / 2), new Vector3(0, 0, d), new Vector3(0, h, 0), 0, 0, d / w, 1); b.Quad(new Vector3(-w / 2, 0, d / 2), new Vector3(0, 0, -d), new Vector3(0, h, 0), 0, 0, d / w, 1); b.Quad(new Vector3(w / 2, 0, d / 2), new Vector3(-w, 0, 0), new Vector3(0, h, 0), 0, 0, 1, 1);
      foreach (int s in new[] { -1, 1 }) b.Tri(new Vector3(s * w / 2, h, -s * d / 2), new Vector3(s * w / 2, h + rh, 0), new Vector3(s * w / 2, h, s * d / 2), 1 / w); Stage.MeshObj(b.Make(), sm, g);
      float ov = 0.38f, dy = ov * rh / (d / 2), L = Mathf.Sqrt(Mathf.Pow(rh + dy, 2) + Mathf.Pow(d / 2 + ov, 2)), rw = w + 2 * ov, tk = 1 / 3f; b = new MB(); b.Quad(new Vector3(-rw / 2, h - dy, -d / 2 - ov), new Vector3(rw, 0, 0), new Vector3(0, rh + dy, d / 2 + ov), 0, 0, rw * tk, L * tk); b.Quad(new Vector3(rw / 2, h - dy, d / 2 + ov), new Vector3(-rw, 0, 0), new Vector3(0, rh + dy, -d / 2 - ov), 0, 0, rw * tk, L * tk); Stage.MeshObj(b.Make(), Mat(roof), g);
      b = new MB(); b.Box(new Vector3(0, h - dy - 0.05f, -d / 2 - ov + 0.02f), new Vector3(rw, 0.12f, 0.1f), 0.5f); b.Box(new Vector3(0, h + rh + 0.03f, 0), new Vector3(rw, 0.14f, 0.2f), 0.5f); Stage.MeshObj(b.Make(), Mat(wood), g);
      b = new MB(); b.Box(new Vector3(w * 0.28f, h + rh * 0.85f, d * 0.12f), new Vector3(0.5f, 1.3f, 0.5f), 0.5f); Stage.MeshObj(b.Make(), Mat(brick), g); g.localPosition = at; pops.Add(g);
    }
    GameObject Tree(Vector3 at, float trunk, float r, int cards, int seed, float size = 0.95f) {
      var g = Stage.Group("tree", town); if (trunk > 0) { var b = new MB(); b.Box(new Vector3(0, trunk * 0.6f, 0), new Vector3(0.3f, trunk * 1.2f, 0.3f), 0.5f); Stage.MeshObj(b.Make(), Mat(bark), g.transform); }
      var mb = new[] { new MB(), new MB(), new MB() }; for (int i = 0; i < cards; i++) {
        float y = 1 - 2 * (i + 0.5f) / cards, a = i * 2.39996f, q = Mathf.Sqrt(1 - y * y), rr = r * (0.72f + 0.35f * H(i, seed, 1)); var dir = new Vector3(Mathf.Cos(a) * q, y * 0.85f, Mathf.Sin(a) * q); var c = new Vector3(0, trunk + r * 0.75f, 0) + dir * rr;
        var ux = Quaternion.Euler(0, (H(i, seed, 2) - 0.5f) * 130, (H(i, seed, 3) - 0.5f) * 70) * Vector3.right * size; var uy = Quaternion.AngleAxis((H(i, seed, 4) - 0.5f) * 80, ux) * Vector3.Cross(Vector3.forward, ux).normalized * size; mb[y > 0.35f ? 2 : y > -0.3f ? 1 : 0].Quad(c - ux / 2 - uy / 2, ux, uy, 0, 0, 1, 1, (dir + new Vector3(0, 0.35f, -0.25f)).normalized); }
      for (int i = 0; i < 3; i++) { var o = Stage.MeshObj(mb[i].Make(), Mat(leaf[i], true), g.transform); o.GetComponent<MeshRenderer>().shadowCastingMode = ShadowCastingMode.TwoSided; } g.transform.localPosition = at; pops.Add(g.transform); return g;
    }
    void Lamp(Vector3 at) {
      var g = Stage.Group("lamp", town).transform; var iron = Stage.Lit(Stage.Hex(0x26303c), 0.35f); Stage.Box(new Vector3(0, 1.15f, 0), new Vector3(0.09f, 2.3f, 0.09f), iron, g); Stage.Box(new Vector3(0, 0.1f, 0), new Vector3(0.28f, 0.2f, 0.28f), iron, g); Stage.Box(new Vector3(0, 2.72f, 0), new Vector3(0.4f, 0.08f, 0.4f), iron, g); Stage.Box(new Vector3(0, 2.3f, 0), new Vector3(0.32f, 0.06f, 0.32f), iron, g);
      var m = Stage.Lit(Stage.Hex(0xd9c08a)); m.EnableKeyword("_EMISSION"); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive; Stage.Box(new Vector3(0, 2.5f, 0), new Vector3(0.24f, 0.36f, 0.24f), m, g).GetComponent<MeshRenderer>().shadowCastingMode = ShadowCastingMode.Off; glows.Add(m);
      var l = new GameObject("lampLight"); l.transform.SetParent(g, false); l.transform.localPosition = new Vector3(0, 2.35f, -0.35f); var p = l.AddComponent<Light>(); p.type = LightType.Point; p.color = Stage.Hex(0xffb45e); p.range = 6.5f; p.shadows = LightShadows.None; lamps.Add(p); g.localPosition = at; pops.Add(g);
    }
    static Color Cobble(int x, int y) {
      float d1 = 99, d2 = 99; int id = 0; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { int cx = Mathf.FloorToInt(x / 9f) + i, cy = Mathf.FloorToInt(y / 7f) + j, wx = (cx + 700) % 7, wy = (cy + 900) % 9; float px = (cx + 0.2f + 0.6f * H(wx, wy, 1)) * 9, py = (cy + 0.2f + 0.6f * H(wx, wy, 2)) * 7, d = Mathf.Sqrt((x - px) * (x - px) + (y - py) * (y - py) * 1.5f); if (d < d1) { d2 = d1; d1 = d; id = wx * 31 + wy; } else if (d < d2) d2 = d; }
      if (d2 - d1 < 1.3f) return C(0x5d5648, 0.9f); return C(H(id, 3, 3) > 0.5f ? 0xb5a98c : 0xa39a86, 0.86f + 0.22f * H(id, 4, 4) + (d2 - d1 > 4 ? 0.05f : 0));
    }
    public void Build() {
      cd = Stage.cam.GetComponent<UniversalAdditionalCameraData>(); Stage.cam.allowHDR = true; town = Stage.Group("town").transform; Stage.sun.shadowStrength = 0.9f;
      brick = Tex(32, 32, (x, y) => Brick(x, y, 0xb06a48, 1)); tileRed = Tex(48, 48, (x, y) => Tile(x, y, 0xc8463a)); tileBlue = Tex(48, 48, (x, y) => Tile(x, y, 0x3f6fa8)); wood = Tex(32, 32, (x, y) => C(0x7a5030, 0.8f + 0.3f * H(x / 9, y / 3, 2))); bark = Tex(16, 32, (x, y) => C(0x6a4a34, x % 4 == 0 ? 0.65f : 0.85f + 0.25f * H(x, y / 4, 6)));
      grass = Tex(128, 128, (x, y) => { float k = 0.84f + 0.14f * H(x / 6, y / 6, 1) + 0.10f * H(x / 2, y / 2, 2); if (H(x, y / 3, 3) > 0.90f) k += 0.24f; if (H(x, y, 4) > 0.9965f) return C(H(x, y, 5) > 0.5f ? 0xf6e27a : 0xf0f0f0); return C(0x4f9438, k); }); cobble = Tex(63, 63, Cobble);
      leaf = new Texture2D[3]; int[] lc = { 0x2f6b2c, 0x4a9438, 0x79bf4a }; for (int q = 0; q < 3; q++) { int col = lc[q], sd = q; leaf[q] = Tex(20, 20, (x, y) => { float best = 0; for (int i = 0; i < 17; i++) { float cx = 3 + 14 * H(i, sd, 1), cy = 3 + 14 * H(i, sd, 2); if (new Vector2(cx - 10, cy - 10).magnitude > 8.4f) continue; float dx = Mathf.Abs(x - cx), dy = Mathf.Abs(y - cy); if (dx + dy < 2.7f) best = Mathf.Max(best, 0.78f + 0.4f * H(i, sd, 3) + (y > cy ? 0.1f : -0.05f)); } return best > 0 ? C(col, best) : NONE; }, true); }
      var gm = new MB(); gm.Quad(new Vector3(-11, 0, -8), new Vector3(22, 0, 0), new Vector3(0, 0, 17), 0, 0, 22 / 8f, 17 / 8f); Stage.MeshObj(gm.Make(), Mat(grass), town);
      gm = new MB(); gm.Quad(new Vector3(-11, 0.012f, -1.25f), new Vector3(22, 0, 0), new Vector3(0, 0, 2.5f), 0, 0, 22 * PX / 63f, 2.5f * PX / 63f); gm.Quad(new Vector3(-3.7f, 0.012f, 1.25f), new Vector3(1.5f, 0, 0), new Vector3(0, 0, 1.6f), 0, 0.3f, 1.5f * PX / 63f, 1.6f * PX / 63f); gm.Quad(new Vector3(2.35f, 0.012f, 1.25f), new Vector3(1.5f, 0, 0), new Vector3(0, 0, 1.6f), 0, 0.3f, 1.5f * PX / 63f, 1.6f * PX / 63f); Stage.MeshObj(gm.Make(), Mat(cobble), town);
      House(new Vector3(-2.95f, 0, 4.35f), 4.5f, 3.2f, 2.45f, 1.75f, false, tileRed, 0xd8b48a, 1); House(new Vector3(3.1f, 0, 4.5f), 4.1f, 3.2f, 2.6f, 1.7f, true, tileBlue, 0xecdcb6, 2); House(new Vector3(8.6f, 0, 5.4f), 4.2f, 3.2f, 2.5f, 1.7f, false, tileRed, 0xc9a68a, 3); House(new Vector3(-8.7f, 0, 5.2f), 4.2f, 3.2f, 2.5f, 1.7f, true, tileBlue, 0xe6d2b0, 4);
      Tree(new Vector3(0.15f, 0, 5.3f), 1.7f, 1.35f, 90, 1); Tree(new Vector3(-5.9f, 0, 3.0f), 1.5f, 1.2f, 80, 2); Tree(new Vector3(5.9f, 0, 3.1f), 1.5f, 1.15f, 80, 3); Tree(new Vector3(5.2f, 0, 2.4f), 0, 0.5f, 24, 5, 0.7f); Tree(new Vector3(-5.2f, 0, 2.3f), 0, 0.5f, 24, 6, 0.7f);
      frontTree = Tree(new Vector3(-2.75f, 0, -4.55f), 0.85f, 1.05f, 80, 7, 0.85f); Tree(new Vector3(3.2f, 0, -4.7f), 0, 0.6f, 30, 8, 0.7f); Tree(new Vector3(5.4f, 0, -3.9f), 0.7f, 1.0f, 70, 9, 0.85f); Tree(new Vector3(-6.4f, 0, -3.6f), 0.7f, 1.0f, 70, 10, 0.85f);
      var wall = new MB(); wall.Box(new Vector3(0, 0.33f, -3.75f), new Vector3(22, 0.66f, 0.42f), 0.5f); var wg = Stage.MeshObj(wall.Make(), Mat(brick), town, "wall"); pops.Add(wg.transform); wall = new MB(); wall.Box(new Vector3(0, 0.71f, -3.75f), new Vector3(22, 0.12f, 0.6f), 1 / 3f); for (int i = -3; i <= 3; i++) wall.Box(new Vector3(i * 3.3f + 0.9f, 0.55f, -3.75f), new Vector3(0.62f, 1.1f, 0.62f), 1 / 3f); var wt = Stage.MeshObj(wall.Make(), Mat(Tex(48, 48, (x, y) => Brick(x, y, 0xb9b2a4, 7))), town, "coping"); pops.Add(wt.transform);
      Lamp(new Vector3(0.55f, 0, 1.55f)); Lamp(new Vector3(-4.6f, 0, 1.55f)); Lamp(new Vector3(5.6f, 0, 1.55f)); Lamp(new Vector3(2.95f, 0, -2.3f));
      string L = "Assets/ThirdParty/YamyamAssetLibrary/040-medieval-village-megapack-low-poly-refreshed-urp/Low Poly - RG Medival Village/Prefabs/";
      foreach (var q in new[] { new Vector4(-4.05f, 2.35f, 0.7f, 0), new Vector4(-3.5f, 2.2f, 0.62f, 40), new Vector4(5.0f, 2.7f, 0.7f, 10) }) { var o = Stage.Spawn(L + "Barrel Variant.prefab", new Vector3(q.x, 0, q.y), q.w, q.z / 0.75f, town); pops.Add(o.transform); }
      // the "real, large" town for the photograph from far away: copies of the same block on one wide field
      big = Stage.Group("big"); foreach (var q in new[] { new Vector3(-22.5f, 0, 2), new Vector3(22.5f, 0, 1), new Vector3(-9, 0, 17), new Vector3(13, 0, 18), new Vector3(-31, 0, 20), new Vector3(35, 0, 19), new Vector3(2, 0, 33), new Vector3(-22, 0, 35), new Vector3(26, 0, 34) }) { var c = UnityEngine.Object.Instantiate(town.gameObject, q, Quaternion.identity, big.transform); foreach (var l in c.GetComponentsInChildren<Light>()) UnityEngine.Object.DestroyImmediate(l.gameObject); foreach (Transform w in c.transform) if (w.name == "wall" || w.name == "coping") w.gameObject.SetActive(false); }
      var field = new MB(); field.Quad(new Vector3(-160, -0.03f, -60), new Vector3(320, 0, 0), new Vector3(0, 0, 320), 0, 0, 40, 40); Stage.MeshObj(field.Make(), Mat(grass), big.transform); big.SetActive(false);
      hero = MakeDoll(null, town);
      var A = new Dictionary<char, int> { { 'h', 0xc9c4d8 }, { 'H', 0xf0eef8 }, { 'r', 0x5a8f4c }, { 'R', 0x3f6b38 }, { 'b', 0x9a6fc0 }, { 'B', 0x6d4a94 } }; var B2 = new Dictionary<char, int> { { 'h', 0x3a2c2a }, { 'H', 0x5c4640 }, { 'r', 0xf0e2c0 }, { 'R', 0xc4b48e }, { 'b', 0xd2703a }, { 'B', 0x9c4c26 } }; var C3 = new Dictionary<char, int> { { 'h', 0xd8a040 }, { 'H', 0xf6cf6a }, { 'r', 0xf08aa0 }, { 'R', 0xc05a78 }, { 'b', 0x4fae9a }, { 'B', 0x2f7a70 } };
      foreach (var sw in new[] { A, B2, C3 }) folk.Add(MakeDoll(sw, town));
      desk = Stage.Group("desk"); var dt = Mat(Tex(96, 48, (x, y) => { int pl = y / 12; float k = 0.86f + 0.10f * Mathf.Sin(x * 0.35f + 5 * H(pl, 1, 1) + Mathf.Sin(y * 0.8f)) + 0.08f * H(x / 3, y, 2); return C(0xa9713f, y % 12 == 0 ? 0.55f : k); })); var dm = new MB(); dm.Quad(new Vector3(-90, -1.6f, -60), new Vector3(180, 0, 0), new Vector3(0, 0, 160), 0, 0, 3, 5); Stage.MeshObj(dm.Make(), dt, desk.transform);
      Stage.Box(new Vector3(0, -0.81f, 0.5f), new Vector3(22.6f, 1.6f, 17.6f), Stage.Lit(Stage.Hex(0x5a3a24), 0.3f), desk.transform); var mug = Stage.Lit(Stage.Hex(0xf2efe6), 0.6f); var mg = Stage.Prim(PrimitiveType.Cylinder, new Vector3(21, 6.4f, 9), new Vector3(13, 8, 13), mug, desk.transform); Stage.Prim(PrimitiveType.Cylinder, new Vector3(21, 14.3f, 9), new Vector3(11.6f, 0.15f, 11.6f), Stage.Lit(Stage.Hex(0x4a2a18), 0.7f), desk.transform);
      Vector3 pa = new Vector3(-20, -0.4f, -9.5f), pb = new Vector3(6, -0.4f, -14.5f), pd = (pb - pa).normalized; Stage.Rod(pa, pb, 1.15f, Stage.Lit(Stage.Hex(0xf0b92e), 0.45f), desk.transform); Stage.Rod(pa - pd * 3.4f, pa, 1.17f, Stage.Lit(Stage.Hex(0xe88a96), 0.2f), desk.transform); var tip = Stage.MeshObj(Stage.Cone(), Stage.Lit(Stage.Hex(0xe8c79a), 0.2f), desk.transform); tip.transform.position = pb; tip.transform.rotation = Quaternion.FromToRotation(Vector3.up, pd); tip.transform.localScale = new Vector3(1.15f, 3.2f, 1.15f); var lead = Stage.MeshObj(Stage.Cone(), Stage.Lit(Stage.Hex(0x2a2a30), 0.4f), desk.transform); lead.transform.position = pb + pd * 2.25f; lead.transform.rotation = tip.transform.rotation; lead.transform.localScale = new Vector3(0.36f, 1.0f, 0.36f);
      plane = Stage.Prim(PrimitiveType.Quad, new Vector3(0, 1.5f, 0.02f), new Vector3(14, 2.6f, 1), Stage.Flat(Stage.Hex(0x6ff0e0, 0.10f))); plane.transform.position = new Vector3(0, 1.3f, 0.02f); band = Stage.Prim(PrimitiveType.Quad, new Vector3(0, 0.03f, 0), new Vector3(14, 0.55f, 1), Stage.Flat(Stage.Hex(0x6ff0e0, 0.55f))); band.transform.rotation = Quaternion.Euler(90, 0, 0); houseA = Stage.BoundsOf(town.Find("house").gameObject);
      var vg = new GameObject("volume"); var vol = vg.AddComponent<Volume>(); vol.isGlobal = true; vol.priority = 100; var pr = ScriptableObject.CreateInstance<VolumeProfile>(); vol.sharedProfile = pr; dof = pr.Add<DepthOfField>(true); dof.mode.value = DepthOfFieldMode.Bokeh; dof.bladeCount.value = 7; dof.highQualitySampling.value = true; bloom = pr.Add<Bloom>(true); bloom.threshold.value = 0.85f; bloom.scatter.value = 0.7f; bloom.tint.value = Color.white; bloom.intensity.value = 0; vig = pr.Add<Vignette>(true); vig.color.value = Color.black; vig.smoothness.value = 0.7f; vig.intensity.value = 0;
      var tm = pr.Add<Tonemapping>(true); tm.mode.value = TonemappingMode.None;
    }
    // ---------- look: lit 0 = flat, 1 = light; day 0 = noon, 1 = low sun, 2 = night ----------
    void Look(float lit, float day, float focus, float glow, float edge, float focusDist, float blur = 1) {
      float low = Mathf.Clamp01(day), night = Mathf.Clamp01(day - 1); var sun = Stage.sun; sun.shadows = lit > 0.02f ? LightShadows.Soft : LightShadows.None; sun.shadowStrength = 0.96f * Mathf.Clamp01(lit * 1.4f);
      sun.transform.rotation = Quaternion.LookRotation(new Vector3(Mathf.Lerp(0.5f, 1.15f, low), -Mathf.Lerp(1.7f, 0.78f, low), Mathf.Lerp(0.45f, 0.24f, low)));
      sun.color = Color.Lerp(Color.Lerp(Stage.Hex(0xfff3dd), Stage.Hex(0xffb870), low), Stage.Hex(0x7f9be8), night); sun.intensity = Mathf.Lerp(0.55f, Mathf.Lerp(Mathf.Lerp(1.2f, 2.35f, low), 0.42f, night), lit);
      var sky = Color.Lerp(Color.Lerp(Stage.Hex(0x9fb2cc), Stage.Hex(0x7f7ba2), low), Stage.Hex(0x3d4c86), night); var flat = Stage.Hex(0xd6d8dc); RenderSettings.ambientSkyColor = Color.Lerp(flat, sky, lit); RenderSettings.ambientEquatorColor = Color.Lerp(flat, sky * 0.82f, lit); RenderSettings.ambientGroundColor = Color.Lerp(flat, sky * 0.55f, lit);
      Stage.cam.backgroundColor = Color.Lerp(Stage.Hex(0x8fb4c8), Color.Lerp(Color.Lerp(Stage.Hex(0x8fb4c8), Stage.Hex(0xd8a878), low), Stage.Hex(0x0c1430), night), lit);
      float on = lit * Mathf.Clamp01(night + 0.0f); foreach (var l in lamps) l.intensity = (l == lamps[1] ? 4f : 13f) * on; foreach (var m in glows) m.SetColor("_EmissionColor", C(0xffc268) * (0.25f + 3.4f * on)); foreach (var m in panes) m.SetColor("_EmissionColor", C(0xffffff) * (1.9f * on));
      hero.Paper(1 - lit); foreach (var f in folk) f.Paper(1 - lit);
      bool post = focus > 0.001f || glow > 0.001f || edge > 0.001f; cd.renderPostProcessing = post; dof.active = focus > 0.001f; dof.focusDistance.value = focusDist; dof.focalLength.value = Mathf.Lerp(12, 300, Mathf.Pow(Mathf.Clamp01(focus), 0.6f)) * blur; dof.aperture.value = Mathf.Lerp(9f, 1.6f, Mathf.Clamp01(focus)); bloom.active = glow > 0.001f; bloom.intensity.value = 3.2f * glow; vig.active = edge > 0.001f; vig.intensity.value = 0.27f * edge;
    }
    void People(float x, float clock, bool walk, bool face = false) {
      int st = walk ? (Mathf.FloorToInt(clock * 6) % 2) : 0; hero.Show(face ? hero.front[0] : hero.side[st], false); hero.g.transform.localPosition = new Vector3(x, walk && st == 1 ? 0.05f : 0, 0); hero.g.transform.localRotation = Quaternion.identity;
      float[] px = { 2.0f, 2.85f, -2.75f }, pz = { 0.55f, 0.5f, 0.8f }; for (int i = 0; i < 3; i++) { var f = folk[i]; f.Show(i == 2 ? f.front[0] : f.side[0], i == 1); f.g.transform.localPosition = new Vector3(px[i], (Mathf.FloorToInt(clock * 1.6f + i * 0.37f) % 2) * 0.03f, pz[i]); }
    }
    static readonly Vector3 EYE = new Vector3(0, 5.3f, -11.6f), AT = new Vector3(0, 1.05f, 0.7f);
    Vector3 ShadowTip(Vector3 p) { var d = Stage.sun.transform.forward; return p + d * (p.y / -d.y); }
    void Marks() {
      var h = hero.g.transform.position; Stage.Mark("feet", h); Stage.Mark("head", h + new Vector3(0, 1.55f, 0)); Stage.Mark("body", h + new Vector3(0, 0.8f, 0)); var r = new Vector3(-0.6f, 4.2f, 4.35f); Stage.Mark("roof", new Vector3(-2.95f, 3.6f, 3.2f)); Stage.Mark("houseEdge", new Vector3(-0.7f, 1.4f, 4.3f)); Stage.Mark("tree", frontTree.transform.position + new Vector3(0, 1.6f, 0)); Stage.Mark("lamp", new Vector3(0.55f, 2.5f, 1.55f)); Stage.Mark("houseBack", new Vector3(3.1f, 3.6f, 3.6f));
      Stage.Mark("manTip", ShadowTip(h + new Vector3(0, 1.42f, 0))); var c = new Vector3(-0.72f, 1.15f, 2.75f); Stage.Mark("houseTip", ShadowTip(c)); Stage.Mark("houseFoot", new Vector3(c.x, 0, c.z)); Stage.Mark("lampFoot", new Vector3(0.55f, 0, 1.55f)); Stage.Mark("lampTip", ShadowTip(new Vector3(0.55f, 2.7f, 1.55f)));
    }
    public void Frame(Shot s, int f, float u, float t) {
      float k2 = s.P("k2", 1), k3 = s.P("k3", 1), k4 = s.P("k4", 1); desk.SetActive(false); plane.SetActive(false); band.SetActive(false); big.SetActive(false); town.localScale = desk.transform.localScale = Vector3.one; foreach (var p in pops) p.localScale = p.name.StartsWith("Barrel") ? p.localScale : Vector3.one; float FD = Vector3.Distance(EYE, new Vector3(0, 0.8f, 0)) * 0.985f; var push = new Vector3(0, -0.12f, 0.35f) * u;
      switch (s.name) {
        case "D1": {
          Look(0, 0, 0, 0, 0, FD); People(-1.15f, t, false, true); int i = 0; foreach (var p in pops) { float a = Stage.Seg(u, 0.02f + 0.045f * i / 5f, 0.10f + 0.045f * i / 5f); if (!p.name.StartsWith("Barrel")) p.localScale = new Vector3(1, Mathf.Max(0.001f, Back(Mathf.Min(1, a * k2 / k2))), 1); i++; }
          float o1 = Stage.Ease(Stage.Seg(u, k2, k2 + (k3 - k2) * 0.62f)), o2 = Stage.Ease(Stage.Seg(u, k3 + (k4 - k3) * 0.02f, k3 + (k4 - k3) * 0.45f)), o3 = Stage.Ease(Stage.Seg(u, k4 - (k4 - k3) * 0.12f, k4 + (1 - k4) * 0.25f)); float yaw = Mathf.Lerp(Mathf.Lerp(Mathf.Lerp(0, 85f, o1), 58, o2), 0, o3), near = Mathf.Lerp(Mathf.Lerp(o1, 0.15f, o2), 0, o3);
          Vector3 pivot = Vector3.Lerp(AT, new Vector3(-1.15f, 0.95f, 0.15f), near), off = EYE - AT; off = Vector3.Lerp(off, off.normalized * 6.2f + new Vector3(0, -0.6f, 0), near); Stage.Look(pivot + Quaternion.Euler(0, -yaw, 0) * off, pivot, 34); Stage.Val("yaw", yaw); Stage.Val("flat", u > k2 && yaw > 80 ? 1 : 0); Stage.Val("thick", u > k3 && u < k4 && yaw < 68 && yaw > 30 ? 1 : 0); Stage.Val("sticker", u > k4 + (1 - k4) * 0.22f ? 1 : 0); break; }
        case "D2": {
          float on = Stage.Ease(Stage.Seg(u, k2 * 0.45f, k2 * 0.8f)), low = Stage.Ease(Stage.Seg(u, k2 + (k3 - k2) * 0.05f, k2 + (k3 - k2) * 0.62f)), night = Stage.Ease(Stage.Seg(u, k3 - (k3 - k2) * 0.02f, k3 + (1 - k3) * 0.2f)); float walk = Stage.Seg(u, k3 + (1 - k3) * 0.1f, 1); Look(on, low + night, 0, 0, 0, FD); People(u < k3 ? -1.15f : Mathf.Lerp(-3.3f, 1.35f, walk), t, u >= k3, u < k3); Stage.Look(EYE + push, AT, 34); Stage.Val("lit", on); Stage.Val("low", low); Stage.Val("night", night); Stage.Val("near", Mathf.Clamp01(1 - Mathf.Abs(hero.g.transform.position.x - 0.55f) / 1.5f)); break; }
        case "D3": {
          float fo = Stage.Ease(Stage.Seg(u, k2 + (1 - k2) * 0.12f, k2 + (1 - k2) * 0.5f)); Look(1, 1, fo, 0, 0, FD); People(-1.15f + 0.2f * u, t, false, true); Stage.Look(EYE + push, AT, 34); plane.SetActive(u > k2 * 0.25f && u < k2 + (1 - k2) * 0.3f); band.SetActive(plane.activeSelf); Stage.Val("plane", plane.activeSelf ? 1 : 0); Stage.Val("focus", fo); break; }
        case "D4": {
          bool far = u >= k2 && u < k3, toy = u >= k3 && u < k4; People(-0.3f, t, false, true);
          if (far) { float q = (u - k2) / (k3 - k2); Look(1, 1, 0, 0, 0, FD); big.SetActive(true); Stage.Look(new Vector3(-3 + 2.5f * q, 15, -31), new Vector3(0, 0, 7.2f), 27); }
          else if (toy) { // the same block, a quarter of the size, on a desk: the lens is now really close to it
            float q = Mathf.Lerp(0.55f, 1, Stage.Ease(Stage.Seg(u, k3, k3 + (k4 - k3) * 0.5f))), z = 0.2f; var eye = Vector3.Lerp(EYE, new Vector3(5, 25, -40), q); var at = Vector3.Lerp(AT, new Vector3(2, 1.5f, -0.5f), q); Look(1, 1, 1, 0, 0, Vector3.Distance(eye, new Vector3(0, 0.8f, 0)) * z); desk.SetActive(true); town.localScale = desk.transform.localScale = Vector3.one * z; Stage.Look(eye * z, at * z, Mathf.Lerp(34, 40, q)); }
          else { Look(1, 1, 1, 0, 0, FD); Stage.Look(EYE + push, AT, 34); }
          Stage.Val("far", far ? 1 : 0); Stage.Val("toy", toy && u > k3 + (k4 - k3) * 0.2f ? 1 : 0); Stage.Val("small", u >= k4 ? 1 : 0); break; }
        case "D5": {
          float gl = Stage.Ease(Stage.Seg(u, k2 * 0.42f, k2 * 0.75f)), ed = Stage.Ease(Stage.Seg(u, k2 + (1 - k2) * 0.12f, k2 + (1 - k2) * 0.45f)); Look(1, 2, 1, gl, ed, FD); People(0.0f, t, false, true); Stage.Look(EYE + push, AT, 34); Stage.Val("glow", gl); Stage.Val("edge", ed); break; }
        case "D6": {
          float a = k2 * 0.46f, st = k2 * 0.15f; float l = Stage.Ease(Stage.Seg(u, a, a + st * 0.8f)), fo = Stage.Ease(Stage.Seg(u, a + st, a + st * 1.8f)), gl = Stage.Ease(Stage.Seg(u, a + st * 2, a + st * 2.8f)); Look(l, 2 * l, fo, gl, gl, FD); float w = Stage.Seg(u, k2, 1); People(Mathf.Lerp(-3.0f, 0.9f, w), t, u > k2, u <= k2); if (u <= k2) hero.g.transform.localPosition = new Vector3(-1.15f, 0, 0); Stage.Look(EYE + push, AT, 34); Stage.Val("s1", l); Stage.Val("s2", fo); Stage.Val("s3", gl); Stage.Val("panel", u < k2 + 0.02f ? 1 : 0); break; }
      }
      var sd = Stage.sun.transform.forward; foreach (var d in Everyone()) d.cast.transform.rotation = Quaternion.LookRotation(new Vector3(sd.x, 0, sd.z)); Marks();
    }
    IEnumerable<Doll> Everyone() { yield return hero; foreach (var f in folk) yield return f; }
    static float Back(float x) { float c = 1.4f; x -= 1; return 1 + (c + 1) * x * x * x + c * x * x; }
  }
}
