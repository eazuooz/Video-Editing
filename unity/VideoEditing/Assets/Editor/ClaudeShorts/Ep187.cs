// 187 - Where the splinters of a smashed crate come from: the crate is never cut. It is one whole model with a health number; when the number reaches zero the crate is removed and ready-made piece models appear in its place, are pushed outwards and fade after a while.
// Self-authored teaching model: nine box pieces, health 30, three hits, pieces fade after a few seconds (all our own numbers). No commercial game code, art or sound.
using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
namespace ClaudeShorts {
  public class Ep187 : IEpisode {
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    const int NP = 9; const float G = 9.8f; static readonly Vector3 C = new Vector3(0.45f, 0.5f, 0);   // centre of the crate
    static readonly Vector3[] SIZE = { V(0.47f, 0.9f, 0.06f), V(0.47f, 0.9f, 0.06f), V(0.96f, 0.9f, 0.06f), V(0.06f, 0.9f, 0.84f), V(0.06f, 0.44f, 0.84f), V(0.06f, 0.44f, 0.84f), V(0.96f, 0.06f, 0.96f), V(0.96f, 0.06f, 0.96f), V(0.09f, 1.0f, 0.09f) };
    static readonly Vector3[] OFF = { V(-0.245f, 0, -0.45f), V(0.245f, 0, -0.45f), V(0, 0, 0.45f), V(-0.45f, 0, 0), V(0.45f, 0.225f, 0), V(0.45f, -0.225f, 0), V(0, 0.47f, 0), V(0, -0.47f, 0), V(-0.5f, 0, -0.5f) };
    static readonly int[] TONE = { 0xc98f4e, 0xb97f42, 0xc28848, 0xd09a58, 0xbd8446, 0xc99152, 0xd6a05c, 0xb37a3e, 0x9a6634 };
    GameObject crate, bench, bar, ghost; readonly Transform[] piece = new Transform[NP], spare = new Transform[NP]; readonly Vector3[] vel = new Vector3[NP], spin = new Vector3[NP]; readonly float[] land = new float[NP], yaw = new float[NP], rest = new float[NP]; readonly bool[] flatX = new bool[NP];
    static Vector3 Slot(int i) { return V(-2.2f + (i % 3) * 0.66f, 2.55f - (i / 3) * 0.6f, 3.27f); }
    Transform Piece(Transform P, int i) {
      var g = Stage.Group("piece" + i, P).transform; Stage.Box(Vector3.zero, SIZE[i], L(TONE[i], 0.1f), g); var s = SIZE[i]; int ax = s.x >= s.y && s.x >= s.z ? 0 : s.y >= s.z ? 1 : 2; var e = Vector3.zero; e[ax] = s[ax] / 2; var cap = s * 1.02f; cap[ax] = 0.03f;
      Stage.Box(e, cap, L(0xf1dcae, 0.05f), g); Stage.Box(-e, cap, L(0xf1dcae, 0.05f), g); return g;
    }
    GameObject Crate(Transform P) {
      var g = Stage.Group("crate", P); var T = g.transform; Material wood = L(0xc98f4e, 0.1f), dark = L(0x8a5a30, 0.1f), iron = L(0x4a4f5c, 0.5f); Stage.Box(Vector3.zero, V(0.94f, 0.94f, 0.94f), wood, T);
      foreach (int sx in new[] { -1, 1 }) foreach (int sy in new[] { -1, 1 }) { Stage.Box(V(sx * 0.46f, sy * 0.46f, 0), V(0.1f, 0.1f, 1.0f), dark, T); Stage.Box(V(sx * 0.46f, 0, sy * 0.46f), V(0.1f, 1.0f, 0.1f), dark, T); Stage.Box(V(0, sx * 0.46f, sy * 0.46f), V(1.0f, 0.1f, 0.1f), dark, T); }
      foreach (int sz in new[] { -1, 1 }) { var b = Stage.Box(V(0, 0, sz * 0.475f), V(1.22f, 0.09f, 0.03f), dark, T); b.transform.localRotation = Quaternion.Euler(0, 0, 45); var c2 = Stage.Box(V(sz * 0.475f, 0, 0), V(0.03f, 0.09f, 1.22f), dark, T); c2.transform.localRotation = Quaternion.Euler(45, 0, 0); }
      for (int i = -1; i <= 1; i++) Stage.Box(V(i * 0.3f, 0, -0.474f), V(0.012f, 0.84f, 0.012f), dark, T); foreach (int sx in new[] { -1, 1 }) foreach (int sy in new[] { -1, 1 }) Stage.Ball(V(sx * 0.46f, sy * 0.46f, -0.51f), 0.035f, iron, T); return g;
    }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0xb9d9ea); Stage.sun.transform.rotation = Quaternion.Euler(48, 32, 0); Stage.sun.intensity = 1.2f; QualitySettings.shadowDistance = 40; var P = Stage.Group("yard").transform;
      var fl = Stage.MeshObj(Stage.Disc(64), L(0xb8b2a6, 0.05f), P, "floor").transform; fl.localScale = V(60, 1, 60); fl.localPosition = V(0, -0.02f, 0); for (int i = -6; i <= 6; i++) { Stage.Box(V(i * 1.6f, 0.0f, 0), V(0.04f, 0.02f, 16), L(0x9d978b, 0.05f), P); Stage.Box(V(0, 0.0f, i * 1.6f - 0.4f), V(22, 0.02f, 0.04f), L(0x9d978b, 0.05f), P); }
      Stage.Box(V(0, 2.4f, 3.6f), V(22, 4.8f, 0.4f), L(0xa5553f, 0.05f), P); for (int r = 0; r < 12; r++) { Stage.Box(V(0, 0.2f + r * 0.4f, 3.39f), V(22, 0.03f, 0.02f), L(0xd8c6b0, 0.05f), P); for (int c2 = -14; c2 <= 14; c2++) Stage.Box(V(c2 * 0.8f + (r % 2) * 0.4f, 0.4f + r * 0.4f, 3.39f), V(0.03f, 0.4f, 0.02f), L(0xd8c6b0, 0.05f), P); }
      Stage.Box(V(0, 4.95f, 3.5f), V(22, 0.3f, 0.7f), L(0x6f7480, 0.3f), P); foreach (float x in new[] { 3.6f, 4.5f }) { Stage.Prim(PrimitiveType.Cylinder, V(x, 0.6f, 2.4f), V(0.8f, 0.6f, 0.8f), L(x > 4 ? 0x2f6f8f : 0xc2452f, 0.4f), P); Stage.Prim(PrimitiveType.Cylinder, V(x, 0.6f, 2.4f), V(0.84f, 0.04f, 0.84f), L(0x3a3f4a, 0.5f), P); }
      bench = Stage.Group("board", P); var B = bench.transform; Stage.Box(V(-1.54f, 1.95f, 3.36f), V(2.2f, 2.0f, 0.06f), L(0x33405e, 0.2f), B); foreach (int sy in new[] { -1, 1 }) { Stage.Box(V(-1.54f, 1.95f + sy * 1.03f, 3.33f), V(2.34f, 0.08f, 0.12f), L(0xe2d3b3, 0.1f), B); Stage.Box(V(-1.54f + sy * 1.13f, 1.95f, 3.33f), V(0.08f, 2.14f, 0.12f), L(0xe2d3b3, 0.1f), B); }
      for (int i = 0; i < NP; i++) { spare[i] = Piece(B, i); var s = SIZE[i]; float th = Mathf.Min(s.x, Mathf.Min(s.y, s.z)); spare[i].position = Slot(i); spare[i].rotation = s.z == th ? Quaternion.identity : s.x == th ? Quaternion.Euler(0, 90, 0) : Quaternion.Euler(90, 0, 0); spare[i].localScale = Vector3.one * 0.5f; }
      crate = Crate(P); ghost = Stage.Group("ghost", P); var gm = Stage.Flat(Stage.Hex(0xffffff, 0.85f)); foreach (int sx in new[] { -1, 1 }) foreach (int sy in new[] { -1, 1 }) { Stage.Box(V(sx * 0.5f, sy * 0.5f, 0), V(0.03f, 0.03f, 1.0f), gm, ghost.transform); Stage.Box(V(sx * 0.5f, 0, sy * 0.5f), V(0.03f, 1.0f, 0.03f), gm, ghost.transform); Stage.Box(V(0, sx * 0.5f, sy * 0.5f), V(1.0f, 0.03f, 0.03f), gm, ghost.transform); } ghost.transform.position = C;
      var rnd = new System.Random(7); for (int i = 0; i < NP; i++) { piece[i] = Piece(P, i); var d = (OFF[i] + V(0, 0.18f, -0.12f)).normalized; float sp = 1.3f + 0.8f * (float)rnd.NextDouble(); vel[i] = V(d.x * sp, 2.1f + d.y * 1.8f + 0.8f * (float)rnd.NextDouble(), d.z * sp * 0.8f); spin[i] = V((float)rnd.NextDouble() * 300 - 150, (float)rnd.NextDouble() * 260 - 130, (float)rnd.NextDouble() * 300 - 150); yaw[i] = (float)rnd.NextDouble() * 360;
        var s = SIZE[i]; float thin = Mathf.Min(s.x, Mathf.Min(s.y, s.z)); rest[i] = thin / 2 + 0.01f + i * 0.012f; flatX[i] = s.x == thin; float y0 = C.y + OFF[i].y, vy = vel[i].y; land[i] = (vy + Mathf.Sqrt(vy * vy + 2 * G * Mathf.Max(0.001f, y0 - rest[i]))) / G; }
      bar = Stage.Group("crowbar", P); var R = bar.transform; Material red = L(0xc23a2c, 0.5f), tip = L(0x8d939e, 0.7f); Stage.Box(V(0, 0.55f, 0), V(0.07f, 1.1f, 0.07f), red, R); var hk = Stage.Box(V(0.07f, 1.14f, 0), V(0.22f, 0.07f, 0.07f), tip, R); hk.transform.localRotation = Quaternion.Euler(0, 0, -28); Stage.Box(V(-0.04f, -0.03f, 0), V(0.14f, 0.06f, 0.08f), tip, R);
    }
    // pieces t seconds after the swap
    void Fly(float t, float fade) {
      for (int i = 0; i < NP; i++) {
        var p0 = C + OFF[i]; float T = land[i], tt = Mathf.Min(t, T); var p = p0 + V(vel[i].x * tt, vel[i].y * tt - 0.5f * G * tt * tt, vel[i].z * tt); if (t > T) { float q = 1 - Mathf.Exp(-(t - T) * 6); p += V(vel[i].x, 0, vel[i].z) * 0.10f * q; p.y = rest[i]; }
        var s = SIZE[i]; float thin = Mathf.Min(s.x, Mathf.Min(s.y, s.z)); var flat = Quaternion.Euler(0, yaw[i], 0) * (s.y == thin ? Quaternion.identity : flatX[i] ? Quaternion.Euler(0, 0, 90) : Quaternion.Euler(90, 0, 0));
        piece[i].position = p; piece[i].rotation = Quaternion.Slerp(Quaternion.Euler(spin[i] * tt), flat, Stage.Ease(Stage.Seg(tt, 0.55f * T, T))); float k = 1 - Stage.Ease(Mathf.Clamp01(fade - i * 0.09f) / 0.28f > 1 ? 1 : Mathf.Clamp01(fade - i * 0.09f) / 0.28f); piece[i].localScale = Vector3.one * Mathf.Max(0.001f, k); piece[i].gameObject.SetActive(k > 0.02f);
      }
    }
    void Still(bool on, float pop = 1) { for (int i = 0; i < NP; i++) { piece[i].gameObject.SetActive(on && pop * NP > i); piece[i].position = C + OFF[i] * (1 + 0.16f * Mathf.Clamp01(pop * NP - i)); piece[i].rotation = Quaternion.identity; piece[i].localScale = Vector3.one; } }
    // crowbar: a swing that reaches the crate at time 0 of the hit
    void Swing(float q) { float rz = q < 0 ? Mathf.Lerp(-15, 75, Stage.Ease(Mathf.Clamp01(1 + q / 0.22f))) : Mathf.Lerp(75, -15, Stage.Ease(Mathf.Clamp01(q / 0.45f))); bar.transform.position = C + V(0.98f, 0.05f, -0.5f); bar.transform.rotation = Quaternion.Euler(0, 0, rz); }
    public void Frame(Shot s, int f, float u, float t) {
      string snd = "", n = s.name; float du = 1f / Mathf.Max(1, s.frames); Func<float, bool> At = x => u >= x && u - du < x; float len = s.frames / 60f;
      Stage.Look(V(0, 2.2f, -5.2f), V(0, 0.95f, 0.3f), 40); bool hasCrate = false; float hp = 30, shake = 0, q = -9; ghost.SetActive(false); bar.SetActive(n == "D1" || n == "D2"); int live = 0;
      if (n == "D1") { float[] hit = { 0.30f, 0.66f }; hasCrate = true; Still(false); for (int i = 0; i < 2; i++) { float d = (u - hit[i]) * len; if (d >= 0) { hp -= 10; shake = Mathf.Max(shake, Mathf.Exp(-d * 9) * Mathf.Cos(d * 46)); } if (d > -0.3f && d < 0.5f) q = d; if (At(hit[i])) snd = "knock"; } }
      else if (n == "D2") { float d = (u - 0.30f) * len; hp = d >= 0 ? 0 : 10; hasCrate = u < 0.56f; shake = d >= 0 ? Mathf.Exp(-d * 9) * Mathf.Cos(d * 46) : 0; if (d > -0.3f && d < 0.5f) q = d; if (At(0.30f)) snd = "hit"; if (At(0.56f)) snd = "psst"; ghost.SetActive(u >= 0.56f); Still(false); if (hasCrate && u > 0.44f) crate.transform.localScale = Vector3.one * (1 - 0.06f * Mathf.Abs(Mathf.Sin((u - 0.44f) * 60))); hp = Mathf.Max(0, hp); }
      else if (n == "D3") { hp = 0; float pop = Stage.Seg(u, 0.16f, 0.62f); Still(true, pop); ghost.SetActive(pop < 0.02f); live = Mathf.Min(NP, Mathf.CeilToInt(pop * NP)); for (int i = 0; i < NP; i++) if (At(0.16f + 0.46f * i / NP + 0.001f)) snd = "knock"; }
      else if (n == "D4") { hp = 0; float t0 = 0.42f * len, tt = u * len - t0; if (tt < 0) Still(true); else Fly(tt, 0); live = NP; if (At(0.42f)) snd = "hit"; Stage.Val("go", tt); }
      else if (n == "D5") { hp = 0; float fade = Stage.Seg(u, 0.30f, 0.86f) * (0.28f + 0.09f * NP); Fly(6, fade); for (int i = 0; i < NP; i++) { if (piece[i].gameObject.activeSelf) live++; if (At(0.30f + 0.56f * (i * 0.09f + 0.2f) / (0.28f + 0.09f * NP))) snd = "soft"; } Stage.Val("wait", Stage.Seg(u, 0.02f, 0.30f)); }
      crate.SetActive(hasCrate); if (hasCrate) { crate.transform.position = C + V(shake * 0.05f, 0, 0); crate.transform.rotation = Quaternion.Euler(0, 0, -shake * 3); if (n != "D2" || u <= 0.44f) crate.transform.localScale = Vector3.one; }
      if (bar.activeSelf) Swing(q <= -9 ? -1 : q);
      for (int i = 0; i < NP; i++) { Stage.Mark("s" + i, spare[i].position); Stage.Mark("p" + i, piece[i].position); }
      Stage.Mark("c", C); Stage.Mark("top", C + V(0, 0.95f, 0)); Stage.Mark("bench", V(-1.54f, 0.86f, 3.3f)); Stage.Val("hp", hp); Stage.Val("crate", hasCrate ? 1 : 0); Stage.Val("live", live); Stage.Txt("snd", snd);
    }
  }
}
