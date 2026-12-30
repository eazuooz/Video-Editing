// 10905 (level design 09.05) - Three corridors with exactly the same shape; only the surface material differs: boards at home, rough stone one floor down, rusty iron at the bottom.
// D1: bare grey blocks first, then every floor gets its material, and the dog drops from floor to floor. D2: a spring takes it home again, where the same boards now carry claw marks - the only change - and that is enough to tell that somebody was here.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep10905 : IEpisode {
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static Material L(int c, float s = 0.15f, float m = 0) { return Stage.Lit(Stage.Hex(c), s, m); }
    static float H(float i) { float v = Mathf.Sin(i * 12.9898f) * 43758.547f; return v - Mathf.Floor(v); }
    static readonly Vector3 Off = V(0, -90, 0); const float ST = 3.12f, SX = 3.4f, HW = 0.72f, CX = -4.2f;
    readonly Material[] mat = new Material[3]; readonly Transform[,] flap = new Transform[3, 2]; YamCat dog, kit; Transform coil, plate; readonly Transform[] puff = new Transform[16], chip = new Transform[14], sweat = new Transform[3];

    static GameObject B(Vector3 p, Vector3 s, Material m, bool cast = true, Transform parent = null) { var g = Stage.Box(p, s, m, parent); if (!cast) g.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; return g; }
    void Storey(int k, Material m) {
      float y = k * ST, a = SX - HW, b = SX + HW; B(V(0, y + 1.37f, 1.5f), V(13.2f, 2.74f, 0.2f), m, false);
      B(V((a - 6.6f) / 2, y - 0.19f, -0.05f), V(a + 6.6f, 0.38f, 3.1f), m, false); B(V((b + 6.6f) / 2, y - 0.19f, -0.05f), V(6.6f - b, 0.38f, 3.1f), m, false); B(V(SX, y - 0.19f, 1.15f), V(2 * HW, 0.38f, 0.7f), m, false);
      for (int s = 0; s < 2; s++) { var g = Stage.Group("flap").transform; B(V(s == 0 ? HW / 2 : -HW / 2, -0.07f, 0), V(HW - 0.02f, 0.14f, 2.4f), m, false, g); g.position = V(s == 0 ? a : b, y, -0.4f); flap[k, s] = g; }
      foreach (float x in new[] { -6.3f, -2.1f, 2.1f, 6.3f }) { B(V(x, y + 1.37f, 1.15f), V(0.46f, 2.74f, 0.6f), m); B(V(x, y + 0.16f, 1.1f), V(0.64f, 0.32f, 0.76f), m); B(V(x, y + 2.42f, 1.1f), V(0.64f, 0.2f, 0.76f), m, false); }
      B(V(0, y + 2.63f, 1.1f), V(13.2f, 0.22f, 0.7f), m, false);
      foreach (float s in new[] { -1f, 1f }) B(V(0.76f * s, y + 1.0f, 1.32f), V(0.22f, 2.0f, 0.3f), m); B(V(0, y + 2.08f, 1.3f), V(1.86f, 0.24f, 0.36f), m); B(V(0, y + 0.98f, 1.37f), V(1.3f, 1.96f, 0.12f), m); Stage.Ball(V(0.46f, y + 0.95f, 1.24f), 0.075f, L(0xffc54a, 0.7f, 0.4f));
      B(V(5.2f, y + 0.46f, 0.8f), V(0.92f, 0.92f, 0.92f), m); foreach (float s in new[] { -1f, 1f }) { B(V(5.2f + 0.42f * s, y + 0.46f, 0.32f), V(0.12f, 0.98f, 0.1f), m); B(V(5.2f, y + 0.46f + 0.43f * s, 0.32f), V(0.98f, 0.12f, 0.1f), m); }
      foreach (float x in new[] { -6.3f, -2.1f, 2.1f, 6.3f }) { B(V(x, y + 2.05f, 0.72f), V(0.09f, 0.09f, 0.34f), L(0x3a3f4c, 0.5f)); B(V(x, y + 1.98f, 0.56f), V(0.24f, 0.06f, 0.24f), L(0x3a3f4c, 0.5f)); Stage.Ball(V(x, y + 1.82f, 0.56f), 0.13f, Stage.Glow(Stage.Hex(0xffd98a), 0.55f)); }
    }

    public void Build() {
      RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; Stage.cam.backgroundColor = Stage.Hex(0x3b2f38); Stage.cam.farClipPlane = 90;
      for (int k = 0; k < 3; k++) { var m = Stage.Shaded("ClaudeShorts/Surface"); m.SetFloat("_Kind", 3 - k); m.SetFloat("_Base", k * ST); m.SetVector("_ClawAt", new Vector4(CX, 1.42f, 0, 0)); mat[k] = m; Storey(k, m); }
      B(V(0, 3 * ST - 0.17f, -0.05f), V(13.5f, 0.42f, 3.3f), L(0xd8604f), false); for (int i = 0; i < 17; i++) B(V(-6.4f + 0.8f * i, 3 * ST + 0.0f, -1.7f), V(0.74f, 0.34f, 0.1f), L(i % 2 == 0 ? 0xe8745f : 0xc95344), false);
      var ea = L(0x5a4550); for (int i = 0; i < 26; i++) { float x = (i % 2 == 0 ? -1 : 1) * (7.3f + 1.6f * H(i)), y = -1 + 9.5f * H(i * 3.3f); Stage.Ball(V(x, y, 1.6f), 0.18f + 0.3f * H(i * 5.1f), ea); }
      dog = new YamCat(null, "dog", 0xc98a4b, 0xfff1dc, 0xd9483b, true); kit = new YamCat(null, "kit", 0xe58f45, 0xfdf3e0, 0x3f7fc0);
      var mt = L(0xb9c4d6, 0.7f, 0.6f); coil = Stage.Group("coil").transform; for (int i = 0; i < 5; i++) Stage.Prim(PrimitiveType.Cylinder, V(0, 0.08f + 0.1f * i, 0), V(0.62f, 0.022f, 0.62f), mt, coil); plate = Stage.Prim(PrimitiveType.Cylinder, Off, V(1.05f, 0.05f, 1.05f), L(0xff5a4a, 0.4f)).transform;
      var pm = L(0xfff2dc, 0.05f); for (int i = 0; i < puff.Length; i++) puff[i] = Stage.Ball(Off, 0.1f, pm).transform; var cm = L(0xe6b06c); for (int i = 0; i < chip.Length; i++) chip[i] = Stage.Box(Off, V(0.12f, 0.03f, 0.05f), cm).transform; var sw = L(0x63c8ff, 0.7f); for (int i = 0; i < sweat.Length; i++) sweat[i] = Stage.Ball(Off, 0.07f, sw).transform;
    }

    struct Key { public float t, x, y, d; public Key(float a, float b, float c, float e) { t = a; x = b; y = c; d = e; } }
    static Vector3 Cam(Key[] k, float t) { if (t <= k[0].t) return V(k[0].x, k[0].y, k[0].d); for (int i = 0; i + 1 < k.Length; i++) if (t < k[i + 1].t) { float u = Stage.Ease(Stage.Seg(t, k[i].t, k[i + 1].t)); return Vector3.Lerp(V(k[i].x, k[i].y, k[i].d), V(k[i + 1].x, k[i + 1].y, k[i + 1].d), u); } var e = k[k.Length - 1]; return V(e.x, e.y, e.d); }
    void Dust(float t, float at, Vector3 c, int from, int n) { float e = (t - at) / 0.32f; bool see = e > 0 && e < 1; for (int i = 0; i < n; i++) { if (!see) continue; float w = i * Mathf.PI * 2 / n + 0.4f; puff[from + i].position = c + V((0.4f + 0.7f * e) * Mathf.Cos(w), 0.1f + 0.25f * e, -0.3f + 0.4f * Mathf.Sin(w)); puff[from + i].localScale = Vector3.one * 0.32f * (1 - e); } }

    public void Frame(Shot sh, int f, float u, float t) {
      string snd = ""; bool one = sh.name == "D1"; float D = sh.frames / 60f, dt = 1f / 60; System.Func<float, bool> on = x => f > 0 && t >= x && t - dt < x; System.Func<float, float, float> E = (x, y) => Stage.Ease(Stage.Seg(t, x, y));
      Stage.sun.transform.rotation = Quaternion.Euler(36, -40, 0); Stage.sun.intensity = 0.95f; Stage.sun.color = Stage.Hex(0xfff1da); Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.5f; RenderSettings.ambientLight = Stage.Hex(0x9d9aa8);
      for (int i = 0; i < puff.Length; i++) { puff[i].position = Off; puff[i].localScale = Vector3.zero; } for (int i = 0; i < chip.Length; i++) { chip[i].position = Off; chip[i].localScale = Vector3.zero; } for (int i = 0; i < sweat.Length; i++) { sweat[i].position = Off; sweat[i].localScale = Vector3.zero; }
      Vector3 p; float yaw = 0, sq = 0, shiver = 0; float[] open = new float[3]; Vector3 cam; int mode = 0; float jump = 0, phase = 0;
      const float S0 = 0.98f; float T2 = 2 * ST;
      if (one) {
        float ts = sh.P("w0", 0.2f) * D, T0 = sh.P("k2", 0.42f) * D, ta = sh.P("w2", 0.55f) * D, tb = sh.P("w3", 0.68f) * D, tw = sh.P("w4", 0.78f) * D, fall = 0.34f, fa = ta - fall, fb = tb - fall;
        for (int k = 0; k < 3; k++) { float a = ts + 0.2f * (2 - k); mat[k].SetFloat("_Front", Mathf.Lerp(-7.2f, 7.2f, Stage.Seg(t, a, a + 0.5f))); mat[k].SetFloat("_Claw", 0); if (on(a)) snd = "n" + (2 * (2 - k)); }
        float go = Stage.Seg(t, T0 - 0.35f, fa - 0.06f); float x = Mathf.Lerp(0.9f, SX, go); float y = T2; mode = go > 0 && go < 1 ? 1 : 0; phase = go * 3.2f;
        if (t > fa) { float s = Stage.Seg(t, fa, ta); y = T2 - ST * s * s; mode = s < 1 ? 2 : 0; jump = s; } if (t > fb) { float s = Stage.Seg(t, fb, tb); y = ST - ST * s * s; mode = s < 1 ? 2 : 0; jump = s; }
        p = V(x, y, -0.35f); open[2] = E(fa - 0.1f, fa) * (1 - E(fa + 0.5f, fa + 0.7f)); open[1] = E(fb - 0.1f, fb) * (1 - E(fb + 0.5f, fb + 0.7f)); if (on(fa - 0.08f) || on(fb - 0.08f)) snd = "whoosh"; if (on(ta) || on(tb)) snd = "drum";
        foreach (float l in new[] { ta, tb }) if (t > l && t < l + 0.5f) sq = 0.3f * Mathf.Exp(-(t - l) * 10) * Mathf.Cos((t - l) * 26); Dust(t, ta, V(SX, ST, -0.5f), 0, 8); Dust(t, tb, V(SX, 0, -0.5f), 8, 8); shiver = t > tb + 0.1f ? 1 : t > ta + 0.1f ? 0.45f : 0; if (t > tb + 0.25f) yaw = 180 * E(tb + 0.25f, tb + 0.4f); else if (t > ta + 0.12f && t < fb) yaw = 180 * E(ta + 0.14f, ta + 0.26f);
        cam = Cam(new[] { new Key(T0 - 0.35f, 0, 4.3f, 22), new Key(T0 + 0.05f, 2.0f, T2 + 1.05f, 11.4f), new Key(fa, 2.7f, T2 + 1.05f, 11.4f), new Key(ta + 0.06f, 2.7f, ST + 1.05f, 11.4f), new Key(fb, 2.7f, ST + 1.05f, 11.4f), new Key(tb + 0.06f, 2.7f, 1.05f, 11.4f), new Key(tw, 2.7f, 1.05f, 11.4f), new Key(tw + 0.5f, 0, 4.3f, 22) }, t);
        coil.position = Off; plate.position = Off; kit.root.position = Off; Stage.Val("ts", ts); Stage.Val("tz", T0); Stage.Val("ta", ta); Stage.Val("tb", tb); Stage.Val("tw", tw); if (on(tw + 0.45f)) snd = "n7";
      } else {
        for (int k = 0; k < 3; k++) { mat[k].SetFloat("_Front", 99); mat[k].SetFloat("_Claw", k == 2 ? 1 : 0); }
        float t1 = 0.16f, tl = 0.98f, tc = sh.P("cl", 0.30f) * D, tk = sh.P("kp", 0.72f) * D, s = Stage.Seg(t, t1, tl), hi = T2 + 0.95f; float y = s < 0.78f ? hi * (1 - (1 - s / 0.78f) * (1 - s / 0.78f)) : hi - 0.95f * Mathf.Pow((s - 0.78f) / 0.22f, 2); float x = Mathf.Lerp(SX, 1.95f, Stage.Seg(s, 0.6f, 1)); mode = s > 0 && s < 1 ? 2 : 0; jump = s * 0.9f;
        float w = Stage.Seg(t, tl + 0.1f, tc - 0.02f); if (t > tl) { x = Mathf.Lerp(1.95f, -1.7f, Stage.Ease(w) * 0.4f + w * 0.6f); yaw = 180 * E(tl, tl + 0.1f); if (w > 0 && w < 1) { mode = 1; phase = w * 4f; } }
        float h = Stage.Seg(t, tc, tc + 0.42f); if (h > 0) { y = T2 + 0.62f * 4 * h * (1 - h); x = -1.7f + 0.55f * Stage.Ease(h); if (h < 1) { mode = 2; jump = 0.2f; } } if (t > tc + 0.42f) { shiver = 1; sq = 0.22f * Mathf.Exp(-(t - tc - 0.42f) * 10) * Mathf.Cos((t - tc - 0.42f) * 26); } if (t > tl && t < tl + 0.4f) sq = 0.24f * Mathf.Exp(-(t - tl) * 10) * Mathf.Cos((t - tl) * 26);
        p = V(x, y, -0.35f); open[1] = E(0.2f, 0.27f) * (1 - E(0.62f, 0.8f)); open[2] = E(0.42f, 0.5f) * (1 - E(tl, tl + 0.16f)); float c = t < t1 ? -0.55f * Stage.Ease(t / t1) : 0.55f * Mathf.Exp(-(t - t1) * 6) * Mathf.Cos((t - t1) * 40); float ch = 0.55f * (1 + c); coil.position = V(SX, 0, -0.35f); coil.localScale = V(1, 1 + c, 1); plate.position = V(SX, ch + 0.02f, -0.35f); if (t < t1) p.y = ch + 0.05f;
        if (on(t1)) snd = "whoosh"; if (on(tl)) snd = "soft"; if (on(tc)) snd = "hit"; Dust(t, tl, V(1.95f, T2, -0.5f), 0, 8); Dust(t, tc + 0.42f, V(-1.15f, T2, -0.5f), 8, 8);
        cam = Cam(new[] { new Key(0.1f, 2.7f, 1.05f, 11.4f), new Key(0.86f, 2.3f, T2 + 1.15f, 11.4f), new Key(tl + 0.1f, 2.0f, T2 + 1.1f, 11.4f), new Key(tc + 0.02f, -2.35f, T2 + 1.1f, 11.0f), new Key(tk, -2.6f, T2 + 1.1f, 10.6f), new Key(tk + 0.4f, -2.95f, T2 + 1.05f, 10.5f) }, t);
        // the little culprit goes on with its work
        float ks = 0.74f, kx = Mathf.Lerp(-7.4f, -5.35f, Stage.Seg(t, tk - 0.05f, tk + 0.3f)); bool here = t > tk - 0.05f, work = t > tk + 0.3f; kit.root.localScale = Vector3.one * ks; if (!work) { kit.Run(t * 3.2f, t); kit.root.rotation = Quaternion.identity; kit.root.position = here ? V(kx, T2 + 0.1f * Mathf.Abs(Mathf.Sin(t * 14)), 0.75f) : Off; }
        else { float r = E(tk + 0.3f, tk + 0.42f), q = Mathf.Sin((t - tk) * 34); kit.Reach(r, t); kit.root.rotation = Quaternion.Euler(0, -72 * r, 0); kit.root.position = V(-5.35f + 0.03f * q, T2 + 0.05f * Mathf.Abs(q), Mathf.Lerp(0.75f, 1.12f, r)); kit.body.localRotation = Quaternion.Euler(6 * q * r, 0, 64 * r); float back = E(tk + 0.95f, tk + 1.1f); kit.head.localRotation = Quaternion.Euler(0, 95 * back, 0) * Quaternion.Euler(0, 0, -34 * r + 8 * back); if (back > 0.5f) kit.Eyes(t % 0.9f > 0.12f); }
        if (work) for (int i = 0; i < chip.Length; i++) { float e = Mathf.Repeat((t - tk - 0.3f) * 1.9f + H(i) * 1.0f, 1), a = 2.0f * H(i * 3.1f) - 1; if (t - tk - 0.3f < H(i) * 0.4f) continue; chip[i].position = V(-5.2f + 0.7f * a * e, T2 + 0.85f + 0.9f * e - 2.1f * e * e, 1.1f - 0.9f * e); chip[i].rotation = Quaternion.Euler(500 * e * a, 300 * e, 90 * a); chip[i].localScale = V(0.14f, 0.03f, 0.06f); } if (work && (f % 9) == 0) snd = "psst"; if (on(tk + 0.05f)) snd = "n5";
        Stage.Val("tl", tl); Stage.Val("tc", tc); Stage.Val("tk", tk);
      }
      for (int k = 0; k < 3; k++) { flap[k, 0].rotation = Quaternion.Euler(0, 0, -86 * open[k]); flap[k, 1].rotation = Quaternion.Euler(0, 0, 86 * open[k]); }
      if (mode == 1) dog.Run(phase, t); else if (mode == 2) dog.Jump(jump, t); else dog.Stand(t); if (mode == 0 && shiver == 0) dog.TailAt(t, 20 * Mathf.Sin(t * 16)); if (shiver > 0.3f && mode == 0) { dog.TailAt(t, -38); dog.head.localRotation = Quaternion.Euler(9 * Mathf.Sin(t * 5.5f), 0, -6); }
      dog.root.position = p + V(shiver * 0.018f * Mathf.Sin(t * 78), 0, 0); dog.root.rotation = Quaternion.Euler(0, yaw, 0); dog.root.localScale = V(1 + 0.5f * sq, 1 - sq, 1 + 0.5f * sq) * (S0 * 1.12f);
      if (shiver > 0.9f) for (int i = 0; i < sweat.Length; i++) { float e = Mathf.Repeat(t * 1.9f + 0.33f * i, 1); sweat[i].position = dog.head.TransformPoint(V(-0.15f - 0.35f * e, 0.38f + 0.55f * e - 0.75f * e * e, 0.32f * (i - 1))); sweat[i].localScale = V(0.12f, 0.17f, 0.12f) * (1 - 0.5f * e); }
      Stage.Look(V(cam.x, cam.y + 0.075f * cam.z, -cam.z), V(cam.x, cam.y, 0), 32); Stage.Mark("dog", p + V(0, 1.75f, 0)); for (int k = 0; k < 3; k++) Stage.Mark("s" + k, V(CX, k * ST + 1.3f, 1.2f)); Stage.Mark("claw", V(CX + 0.1f, T2 + 1.4f, 1.4f)); Stage.Mark("kitten", V(-5.35f, T2 + 1.75f, 0.9f)); Stage.Txt("snd", snd);
    }
  }
}
