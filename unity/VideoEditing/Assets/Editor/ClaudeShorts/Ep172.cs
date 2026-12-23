using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static ClaudeShorts.Pix;
namespace ClaudeShorts {
  // 172: what happens after a hit lands. The swing is identical every time; flash, pause, push, shake and the two health bars are switched on one by one.
  public class Ep172 : IEpisode {
    const float TC = 0.62f, HOLD = 0.1f, PER = 1.75f, FAR = 40;   // contact time, pause length, seconds per swing, distance between the two yards
    struct Fx { public bool flash, spark, stop, all, push, shake, bar; public Fx(string s) { flash = s.Contains("f"); spark = s.Contains("s"); stop = s.Contains("h"); all = s.Contains("a"); push = s.Contains("p"); shake = s.Contains("k"); bar = s.Contains("b"); } }
    class Yard { public Doll hero; public Transform root, ham, slime, body, star; public Material skin; public List<Transform> spark = new List<Transform>(), lamps = new List<Transform>(), leaf = new List<Transform>(); public GameObject open, shut; public float x; }
    readonly List<Yard> yards = new List<Yard>(); Camera low; static readonly Color SKIN = new Color(0.36f, 0.80f, 0.52f);
    static Transform Bar(Vector3 a, Vector3 s, Material m, Transform p, float rot = 0) { var g = Stage.Box(a, s, m, p); g.transform.localPosition = a; g.transform.localRotation = Quaternion.Euler(0, 0, rot); return g.transform; }
    Yard Build(float ox) {
      var y = new Yard { x = ox, root = Stage.Group("yard" + ox).transform }; y.root.position = new Vector3(ox, 0, 0); var r = y.root;
      var floor = Tex(128, 128, (px, py) => { int row = py / 16, o = (row % 2) * 16, c = (px + o) / 32, a = py % 16, b = (px + o) % 32; return a == 0 || b == 0 ? C(0x6a4526) : C(0xb5814c, 0.84f + 0.22f * H(row % 8, c % 4, 3) + 0.06f * H(px / 5, py, 1) - (a == 1 ? 0.08f : 0)); });
      var b1 = new MB(); b1.Quad(new Vector3(-9, 0, -4), new Vector3(18, 0, 0), new Vector3(0, 0, 7), 0, 0, 18 / 8f, 7 / 8f); Stage.MeshObj(b1.Make(), Mat(floor), r);
      var wood = Tex(32, 48, (px, py) => C(0x8a5a32, (px % 16 == 0 ? 0.6f : 0.9f) + 0.16f * H(px / 16, py / 9, 2) - (py % 48 == 0 ? 0.2f : 0))); var wm = Mat(wood);
      for (int i = -9; i < 9; i++) { var b = new MB(); b.Box(new Vector3(i + 0.5f, 0.55f, 2.9f), new Vector3(0.92f, 1.1f + 0.08f * (i & 1), 0.12f), 0.5f); Stage.MeshObj(b.Make(), wm, r); }
      var rail = Stage.Lit(Stage.Hex(0x5e3a1f), 0.05f); Bar(new Vector3(0, 0.85f, 2.8f), new Vector3(18, 0.1f, 0.1f), rail, r); Bar(new Vector3(0, 0.3f, 2.8f), new Vector3(18, 0.1f, 0.1f), rail, r);
      var hill = Tex(64, 32, (px, py) => C(0x3f8a6a, 0.85f + 0.2f * H(px / 6, py / 4, 8))); for (int i = -4; i < 6; i++) Stage.Ball(new Vector3(ox + i * 4.3f + H(i + 9, 1, 1), -3.4f, 11 + 3 * H(i + 9, 2, 2)), 5.6f + 1.6f * H(i + 9, 3, 3), Mat(hill), r);
      // lanterns on a rope: they keep swaying while the fighters are paused
      for (int i = 0; i < 7; i++) { var p = Stage.Group("lantern", r).transform; p.localPosition = new Vector3(-5.1f + i * 1.7f, 2.75f - 0.16f * (1 - Mathf.Pow((i % 2) * 1f, 2)), 1.9f); var c = Stage.Lit(Stage.Hex(i % 2 == 0 ? 0xff7a5a : 0xffc45a), 0.1f); c.EnableKeyword("_EMISSION"); c.SetColor("_EmissionColor", Stage.Hex(i % 2 == 0 ? 0xff5a3a : 0xffa83a) * 1.1f); Bar(new Vector3(0, -0.12f, 0), new Vector3(0.03f, 0.24f, 0.03f), rail, p); Bar(new Vector3(0, -0.42f, 0), new Vector3(0.3f, 0.36f, 0.3f), c, p); Bar(new Vector3(0, -0.23f, 0), new Vector3(0.2f, 0.05f, 0.2f), rail, p); Bar(new Vector3(0, -0.62f, 0), new Vector3(0.2f, 0.05f, 0.2f), rail, p); y.lamps.Add(p); }
      Bar(new Vector3(0, 2.76f, 1.9f), new Vector3(18, 0.035f, 0.035f), rail, r);
      for (int i = 0; i < 16; i++) { var lm = Stage.Flat(Stage.Hex(i % 3 == 0 ? 0xffb7c8 : 0xffd9e2)); y.leaf.Add(Bar(Vector3.zero, new Vector3(0.075f, 0.055f, 0.01f), lm, r)); }
      y.hero = MakeDoll(null, r); y.hero.Show(y.hero.side[0], false);
      // hammer: pivot at the hands
      y.ham = Stage.Group("hammer", r).transform; var iron = Tex(16, 16, (px, py) => px == 0 || py == 0 || px == 15 || py == 15 ? C(0x4a5468) : C(0x9fb0c8, 0.86f + 0.2f * H(px / 4, py / 4, 6))); var hb = new MB(); hb.Box(new Vector3(0.98f, 0, 0), new Vector3(0.40f, 0.62f, 0.40f), 1.6f); Stage.MeshObj(hb.Make(), Mat(iron), y.ham); Bar(new Vector3(0.42f, 0, 0), new Vector3(0.95f, 0.09f, 0.09f), Stage.Lit(Stage.Hex(0x8a5530), 0.05f), y.ham);
      // slime
      y.slime = Stage.Group("slime", r).transform; y.skin = Stage.Lit(SKIN, 0.55f); y.skin.EnableKeyword("_EMISSION"); y.body = Stage.Ball(Vector3.zero, 0.5f, y.skin, y.slime).transform; y.body.localPosition = new Vector3(0, 0.42f, 0); y.body.localScale = new Vector3(1.05f, 0.88f, 0.9f);
      var ink = Stage.Flat(Stage.Hex(0x15302a)); var wh = Stage.Flat(Color.white); y.open = Stage.Group("open", y.slime); y.shut = Stage.Group("shut", y.slime);
      foreach (var ex in new[] { -0.20f, 0.12f }) { Bar(new Vector3(ex, 0.50f, -0.47f), new Vector3(0.085f, 0.15f, 0.03f), ink, y.open.transform); Bar(new Vector3(ex - 0.012f, 0.54f, -0.49f), new Vector3(0.03f, 0.035f, 0.02f), wh, y.open.transform); }
      Bar(new Vector3(-0.04f, 0.36f, -0.47f), new Vector3(0.10f, 0.03f, 0.03f), ink, y.open.transform);
      foreach (var q in new[] { new Vector3(-0.21f, 1, 0), new Vector3(0.13f, -1, 0) }) { Bar(new Vector3(q.x, 0.53f, -0.48f), new Vector3(0.14f, 0.035f, 0.03f), ink, y.shut.transform, -28 * q.y); Bar(new Vector3(q.x, 0.47f, -0.48f), new Vector3(0.14f, 0.035f, 0.03f), ink, y.shut.transform, 28 * q.y); }
      Stage.Ball(Vector3.zero, 0.055f, ink, y.shut.transform).transform.localPosition = new Vector3(-0.04f, 0.34f, -0.45f);
      for (int i = 0; i < 18; i++) y.spark.Add(Bar(Vector3.zero, Vector3.one * 0.1f, Stage.Glow(Stage.Hex(i % 3 == 0 ? 0xffffff : i % 3 == 1 ? 0xffd84a : 0xff9a3a), 1.7f), r));
      y.star = Stage.Group("star", r).transform; for (int i = 0; i < 4; i++) Bar(Vector3.zero, new Vector3(i % 2 == 0 ? 1.5f : 0.95f, 0.075f, 0.02f), Stage.Glow(Color.white, 2f), y.star, i * 45 + 12);
      yards.Add(y); return y;
    }
    public void Build() {
      Stage.cam.allowHDR = true; Stage.cam.GetComponent<UniversalAdditionalCameraData>().renderPostProcessing = true; Build(0); Build(FAR);
      low = Stage.AddCamera(new Rect(0, 0, 1, 0.494f), Stage.Hex(0xffd3a6)); low.allowHDR = true; low.GetComponent<UniversalAdditionalCameraData>().renderPostProcessing = true; low.enabled = false;
      Stage.sun.transform.rotation = Quaternion.LookRotation(new Vector3(0.45f, -1.0f, 0.8f)); Stage.sun.color = Stage.Hex(0xffe6c4); Stage.sun.intensity = 1.35f; Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.6f; RenderSettings.ambientSkyColor = Stage.Hex(0xb4b0d0); RenderSettings.ambientEquatorColor = Stage.Hex(0xa09ab8); RenderSettings.ambientGroundColor = Stage.Hex(0x7a7490); Stage.cam.backgroundColor = Stage.Hex(0xffd3a6);
      var vol = new GameObject("volume").AddComponent<Volume>(); vol.isGlobal = true; vol.priority = 100; var pr = ScriptableObject.CreateInstance<VolumeProfile>(); vol.sharedProfile = pr; var bl = pr.Add<Bloom>(true); bl.threshold.value = 1.0f; bl.scatter.value = 0.55f; bl.intensity.value = 0.9f; var tn = pr.Add<Tonemapping>(true); tn.mode.value = TonemappingMode.None;
    }
    static float Angle(float t) {   // degrees of the hammer, 0 = straight ahead
      if (t < 0.40f) return Mathf.Lerp(62, 148, Stage.Ease(t / 0.40f)); if (t < 0.50f) return 148; if (t < TC) { float u = (t - 0.50f) / (TC - 0.50f); return Mathf.Lerp(148, 6, u * u); }
      if (t < TC + 0.09f) return Mathf.Lerp(6, -30, Stage.Ease((t - TC) / 0.09f)); if (t < 1.02f) return -30; if (t < 1.45f) return Mathf.Lerp(-30, 62, Stage.Ease((t - 1.02f) / 0.43f)); return 62;
    }
    // tau: seconds since this swing began; world: clock for everything that is not fighting; n: how many hits came before
    void Pose(Yard y, float tau, Fx f, float world, int n, string pre) {
      bool held = f.stop && tau >= TC && tau < TC + HOLD; float tl = !f.stop || tau < TC ? tau : held ? TC : tau - HOLD, age = tau - TC, al = tl - TC; if (f.all) { world -= Mathf.Clamp(age, 0, HOLD); }
      float sa = f.all ? al : age;
      y.hero.g.transform.localPosition = new Vector3(-0.72f, 0, 0); float ang = Angle(tl); y.hero.Show(tl > 0.5f && tl < 1.1f ? y.hero.side[1] : y.hero.side[0], false); float lean = tl < 0.5f ? 7 * Stage.Seg(tl, 0.1f, 0.4f) : tl < 1.05f ? Mathf.Lerp(7, -11, Stage.Seg(tl, 0.5f, TC)) : -11 * (1 - Stage.Seg(tl, 1.05f, 1.4f)); y.hero.g.transform.localRotation = Quaternion.Euler(0, 0, lean); y.hero.cast.transform.rotation = Quaternion.LookRotation(new Vector3(Stage.sun.transform.forward.x, 0, Stage.sun.transform.forward.z));
      y.ham.localPosition = new Vector3(-0.50f - lean * 0.008f, 0.62f, -0.22f); y.ham.localRotation = Quaternion.Euler(0, 0, ang);
      float push = 0, hop = 0, sq = 0; bool react = f.push || f.stop;
      if (f.push && al > 0) { push = 0.95f * (1 - Mathf.Exp(-al * 9)); float back = Stage.Seg(al, 0.55f, 0.98f); push *= 1 - Stage.Ease(back); hop = 0.34f * Mathf.Sin(back * Mathf.PI); }
      if (react && age >= 0) sq = held ? 0.26f : 0.30f * Mathf.Exp(-al * 6.5f) * Mathf.Cos(al * 26); float bob = react && age > 0 && al < 0.5f ? 0 : 0.03f * Mathf.Sin(world * 4.2f);
      float jit = held && !f.all ? 0.022f * Mathf.Sin(age * 260) : 0; y.slime.localPosition = new Vector3(0.86f + push + jit, hop, 0); y.slime.localScale = new Vector3(1 - sq, 1 + sq * 0.75f + bob, 1); y.slime.localRotation = Quaternion.Euler(0, 0, react && age >= 0 ? -13 * Mathf.Exp(-al * 5) * (f.push ? 1 : 0.4f) : 0);
      float w = f.flash && age >= 0 ? 1 - Stage.Seg(age, 0.07f, 0.17f) : 0; y.skin.SetColor("_BaseColor", Color.Lerp(SKIN, Color.white, w)); y.skin.SetColor("_EmissionColor", Color.white * w * 1.1f); bool hurt = (f.flash || react) && age >= 0 && age < 0.62f; y.open.SetActive(!hurt); y.shut.SetActive(hurt);
      var hit = new Vector3(0.45f, 0.66f, -0.62f); for (int i = 0; i < y.spark.Count; i++) { var s = y.spark[i]; bool on = f.spark && sa >= 0 && sa < 0.42f; s.gameObject.SetActive(on); if (!on) continue; float a = Mathf.Lerp(-70, 118, (i + 0.5f * H(i, 1, 4)) / y.spark.Count) * Mathf.Deg2Rad, sp = 3.2f + 4.2f * H(i, 2, 4), d = sp * (1 - Mathf.Exp(-sa * 7)) / 7 + 0.12f; var dir = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); s.localPosition = hit + dir * d + Vector3.down * (1.6f * sa * sa); float k = 1 - sa / 0.42f; s.localRotation = Quaternion.Euler(0, 0, a * Mathf.Rad2Deg); s.localScale = new Vector3((0.16f + 0.22f * H(i, 3, 4)) * (0.4f + k), 0.055f * k + 0.008f, 0.02f); }
      bool st = f.spark && sa >= 0 && sa < 0.10f; y.star.gameObject.SetActive(st); y.star.localPosition = hit; y.star.localScale = Vector3.one * (st ? 0.75f + 4 * sa : 0.01f);
      for (int i = 0; i < y.lamps.Count; i++) y.lamps[i].localRotation = Quaternion.Euler(0, 0, 11 * Mathf.Sin(world * 2.6f + i * 0.9f));
      for (int i = 0; i < y.leaf.Count; i++) { float u = Mathf.Repeat(H(i, 5, 5) + world * (0.10f + 0.05f * H(i, 6, 5)), 1); y.leaf[i].localPosition = new Vector3(-3.8f + 7.6f * H(i, 7, 5) + 0.9f * u + 0.18f * Mathf.Sin(world * 2 + i), 3.4f * (1 - u), -0.9f + 2.6f * H(i, 8, 5)); y.leaf[i].localRotation = Quaternion.Euler(0, 0, world * 90 + i * 47); }
      float before = Mathf.Max(0.1f, 1 - 0.3f * n), after = Mathf.Max(0.1f, before - 0.3f), hp = age >= 0 ? after : before, late = age < 0 ? before : Mathf.Lerp(before, after, Stage.Ease(Stage.Seg(age, 0.55f, 0.95f)));
      var c = y == yards[0] ? Stage.cam : low; Stage.Mark(pre + "bar", new Vector3(y.x + 0.86f + push * 0.6f, 1.45f, 0), c); Stage.Mark(pre + "slime", new Vector3(y.x + 0.86f + push, 0.45f + hop, 0), c); Stage.Mark(pre + "start", new Vector3(y.x + 0.86f, 0.12f, -0.4f), c); Stage.Mark(pre + "hit", new Vector3(y.x + 0.45f, 0.66f, -0.6f), c); Stage.Mark(pre + "ham", y.ham.TransformPoint(new Vector3(0.98f, 0, 0)), c); Stage.Mark(pre + "lamp", y.lamps[3].TransformPoint(new Vector3(0, -0.4f, 0)), c);
      Stage.Val(pre + "hp", hp); Stage.Val(pre + "late", late); Stage.Val(pre + "age", age); Stage.Val(pre + "held", held ? Mathf.Clamp(Mathf.FloorToInt(age * 60 + 0.01f) + 1, 1, 6) : 0); Stage.Val(pre + "push", push);
    }
    static Vector3 Shake(Fx f, float age) { return f.shake && age >= 0 && age < 0.28f ? new Vector3(Mathf.Sin(age * 95), Mathf.Cos(age * 120), 0) * 0.075f * Mathf.Exp(-age * 11) : Vector3.zero; }
    static void Aim(Camera c, float x, float dist, float fov, float h, Vector3 shake) { var at = new Vector3(x + 0.56f, h, 0); c.orthographic = false; c.fieldOfView = fov; c.transform.position = at + new Vector3(0, 0.45f, -dist) + shake; c.transform.rotation = Quaternion.LookRotation(at - (at + new Vector3(0, 0.45f, -dist))); }
    static bool Cross(float tau, float dt, float at) { return tau >= at && tau - dt < at; }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f, k2 = s.P("k2", 1) * T; low.enabled = s.name == "D7"; Stage.cam.rect = s.name == "D7" ? new Rect(0, 0.506f, 1, 0.494f) : new Rect(0, 0, 1, 1); string snd = "";
      if (s.name == "D7") {   // the same swing at the same time: nothing added above, everything added below
        int n = Mathf.FloorToInt(t / PER); float tau = t - n * PER; var all = new Fx("fshpkb"); Pose(yards[0], tau, new Fx(""), t, n % 3, "a"); Pose(yards[1], tau, all, t, n % 3, "b"); Aim(Stage.cam, 0, 8.4f, 17.5f, 0.86f, Vector3.zero); Aim(low, FAR, 8.4f, 17.5f, 0.86f, Shake(all, tau - TC)); if (Cross(tau, 1 / 60f, TC - 0.13f)) snd = "whoosh"; if (Cross(tau, 1 / 60f, TC)) snd = "hit";
      } else {
        var fx = new Fx(s.name == "D1" ? "" : s.name == "D2" ? "fs" : s.name == "D3" ? "fsh" : s.name == "D3b" ? "fsha" : s.name == "D4" ? "fshp" : s.name == "D5" ? (t < k2 ? "fshpk" : "fshpkb") : "fshpkb"); float tau, world = t, rate = 1; int n = 0;
        if ((s.name == "D3" && t >= k2) || s.name == "D3b") { rate = 0.2f; float q = s.name == "D3b" ? t : t - k2, span = 2.35f; q %= span; tau = TC - 0.10f + q * rate; world = 3 + tau; }
        else { float b = s.name == "D5" && t >= k2 ? t - k2 + 0.30f : s.name == "D5" ? t + 0.25f : t + (s.name == "D6" ? 0.1f : 0.2f); n = Mathf.FloorToInt(b / PER); tau = b - n * PER; if (s.name == "D6") { if (Cross(tau, 1 / 60f, TC - 0.13f)) snd = "whoosh"; if (Cross(tau, 1 / 60f, TC)) snd = "hit"; } }
        Pose(yards[0], tau, fx, world, n % 3, ""); Aim(Stage.cam, 0, 8.0f, 27.5f, 1.16f, Shake(fx, tau - TC)); Stage.Val("slow", rate < 1 ? 1 : 0); Stage.Val("bars", fx.bar ? 1 : 0); Stage.Val("tau", tau);
      }
      Stage.Txt("snd", snd);
    }
  }
}
