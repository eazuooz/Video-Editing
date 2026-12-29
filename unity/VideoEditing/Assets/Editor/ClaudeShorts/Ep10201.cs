// 10201 (level design 02.01) - One wall teaches the jump: the same road, the same running speed and the same jump in every scene.
// D1 a sign (three runners pass, nobody needs to jump), D2 a wall in the same place (bonk, then all three jump), D3 only the height of the wall changes (too low, too high), D4 the height between step and jump.
// Own model: speed 4.7 units a second, a jump is a parabola 3.4 units long and 1.95 high, 0.45 can be stepped over. These are our own numbers, not measurements of a commercial game.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep10201 : IEpisode {
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static Material L(int c, float s = 0.05f, float m = 0) { return Stage.Lit(Stage.Hex(c), s, m); }
    const float X = 1.6f, HW = 0.42f, Speed = 4.7f, T0 = -0.1f, T1 = 3.3f, Jump = 1.95f, Step = 0.45f, Front = -1.36f, Good = 1.2f;
    readonly YamCat[] who = new YamCat[3]; Transform wall, sign, band; Transform[] brick; LineRenderer lo, hi, arc; readonly Transform[] star = new Transform[5], dust = new Transform[8], conf = new Transform[24], puff = new Transform[4];

    public void Build() {
      RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; Material top = L(0xf6e2bd), side = L(0xd39a63), dark = L(0xb97b4a), post = L(0x7a5433), board = L(0xfff6e2), up = Stage.Flat(Stage.Hex(0xe2574c)), teal = L(0x2f94a8), teal2 = L(0x3fa9bd), cap = L(0x9fe0e6);
      Stage.Box(V(0, -0.12f, 0), V(60, 0.24f, 2.9f), top, null); Stage.Box(V(0, -2.6f, 0.02f), V(60, 4.8f, 2.7f), side, null);
      for (int i = -14; i <= 14; i++) for (int j = 0; j < 3; j++) Stage.Box(V(i * 1.7f + 0.85f * (j % 2), -0.75f - 0.85f * j, -1.34f), V(0.55f, 0.13f, 0.04f), dark, null);
      Material[] hill = { Stage.Flat(Stage.Hex(0xe9a6a0)), Stage.Flat(Stage.Hex(0xd98a94)), Stage.Flat(Stage.Hex(0xf4c4ac)) }; for (int i = 0; i < 9; i++) { var h = Stage.Prim(PrimitiveType.Sphere, V(-22 + i * 5.6f, -2.2f - (i % 3) * 0.5f, 13 + (i % 3) * 3), V(9 + (i % 4) * 1.6f, 8.5f + (i * 5 % 4) * 1.1f, 0.4f), hill[i % 3], null); h.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; }
      var white = Stage.Flat(Stage.Hex(0xfff4e6)); for (int i = 0; i < 4; i++) { var g = Stage.Group("cloud").transform; for (int k = 0; k < 3; k++) Stage.Prim(PrimitiveType.Sphere, V(k * 0.9f - 0.9f, k == 1 ? 0.18f : 0, 0), V(1.5f, 0.75f + (k == 1 ? 0.25f : 0), 0.3f), white, g); g.position = V(-9 + i * 6.2f, 6.2f + (i % 2) * 1.0f, 12); puff[i] = g; }
      Stage.Prim(PrimitiveType.Sphere, V(5.2f, 6.9f, 24), V(2.8f, 2.8f, 0.2f), Stage.Flat(Stage.Hex(0xfff0bd)), null);
      wall = Stage.Group("wall").transform; wall.position = V(X, 0, 0); brick = new Transform[2]; brick[0] = Stage.Box(V(0, 0.5f, 0), V(2 * HW, 1, 2.6f), teal, wall).transform; brick[1] = Stage.Box(V(0, 1, 0), V(2 * HW + 0.14f, 0.12f, 2.72f), cap, wall).transform;
      sign = Stage.Group("sign").transform; sign.position = V(X, 0, 0.75f); Stage.Box(V(0, 0.7f, 0), V(0.14f, 1.4f, 0.12f), post, sign); Stage.Box(V(0, 1.75f, -0.08f), V(1.9f, 1.15f, 0.12f), board, sign); Stage.Box(V(0, 1.75f, -0.05f), V(2.04f, 1.29f, 0.10f), post, sign); Stage.Box(V(0, 1.62f, -0.17f), V(0.20f, 0.62f, 0.03f), up, sign); for (int s = -1; s <= 1; s += 2) { var a = Stage.Box(V(s * 0.19f, 1.92f, -0.17f), V(0.20f, 0.56f, 0.03f), up, sign); a.transform.localRotation = Quaternion.Euler(0, 0, s * 45); }
      who[0] = new YamCat(); who[1] = new YamCat(null, "dog", 0xa9713d, 0xf4e3c4, 0xb93b32, true); who[2] = new YamCat(null, "ginger", 0xe79a45, 0xfff1da, 0x3a66b0);
      band = Stage.Box(V(0, (Step + Jump) / 2, Front + 0.02f), V(26, Jump - Step, 0.01f), Stage.Flat(Stage.Hex(0x3fe0a0, 0.26f)), null).transform; lo = Stage.Line(Stage.Flat(Stage.Hex(0xffffff), true), 0.06f, null); hi = Stage.Line(Stage.Flat(Stage.Hex(0xffd84a), true), 0.06f, null); arc = Stage.Line(Stage.Flat(Stage.Hex(0xffffff, 0.85f), true), 0.07f, null);
      var st = Stage.Glow(Stage.Hex(0xffd84a), 0.9f); for (int i = 0; i < 5; i++) star[i] = Stage.Ball(Vector3.zero, 0.10f, st).transform; var du = L(0xfffaf0); for (int i = 0; i < 8; i++) dust[i] = Stage.Ball(Vector3.zero, 0.5f, du).transform;
      int[] cc = { 0xffd84a, 0x3fe0a0, 0xff7a6b, 0x5ec8ff }; for (int i = 0; i < 24; i++) conf[i] = Stage.Box(Vector3.zero, V(0.15f, 0.15f, 0.03f), Stage.Flat(Stage.Hex(cc[i % 4])), null).transform;
    }

    static float Arc(float x) { float s = Mathf.Clamp01((x - T0) / (T1 - T0)); return 4 * Jump * s * (1 - s); }
    const float CamY = 2.6f, CamZ = 20; static float Back(float y) { return CamY + (y - CamY) * (CamZ + 1.5f) / (CamZ + Front); }
    void Wall(float h) { bool on = h > 0.02f; wall.gameObject.SetActive(on); brick[0].localPosition = V(0, h / 2, 0); brick[0].localScale = V(2 * HW, h, 2.6f); brick[1].localPosition = V(0, h - 0.05f, 0); }
    void Stars(Vector3 p, float t, bool on) { for (int i = 0; i < 5; i++) { star[i].gameObject.SetActive(on); float q = t * 5 + i * Mathf.PI * 2 / 5; star[i].position = p + V(0.5f * Mathf.Cos(q), 0.06f * Mathf.Sin(q * 2), 0.4f * Mathf.Sin(q)); } }
    void Dust(Vector3 p, float q) { for (int i = 0; i < 8; i++) { bool on = q > 0 && q < 0.45f; dust[i].gameObject.SetActive(on); if (!on) continue; float a = i * Mathf.PI / 4; dust[i].position = p + V(Mathf.Cos(a), 0.12f + 0.3f * Mathf.Abs(Mathf.Sin(a)), Mathf.Sin(a) * 0.6f) * (0.25f + 1.2f * q); dust[i].localScale = Vector3.one * 0.30f * Mathf.Sin(Mathf.PI * q / 0.45f); } }
    void Conf(Vector3 p, float q) { for (int i = 0; i < 24; i++) { bool on = q > 0 && q < 1.5f; conf[i].gameObject.SetActive(on); if (!on) continue; float a = i * 2.4f, r = 0.7f + 0.12f * (i % 7); conf[i].position = p + V(r * Mathf.Cos(a) * Mathf.Min(1, q * 2.4f) * 1.5f, 2.6f * q - 2.5f * q * q + 0.07f * i * Mathf.Min(1, q * 3), -1.2f); conf[i].rotation = Quaternion.Euler(q * 300 + i * 40, q * 220, i * 30); } }
    static void Put(YamCat c, float x, float y, float yaw = 0) { c.root.position = V(x, y, 0); c.root.rotation = Quaternion.Euler(0, yaw, 0); }
    void Go(YamCat c, float x, float t, float h, bool jumps) {
      float y = jumps ? Arc(x) : h > 0 && h <= Step ? h * Stage.Ease((x - (X - HW - 0.55f)) / 0.4f) * (1 - Stage.Ease((x - (X + HW + 0.15f)) / 0.4f)) : 0; Put(c, x, y);
      if (jumps && x > T0 && x < T1) c.Jump((x - T0) / (T1 - T0), t); else c.Run(x * 0.42f + 9, t);
    }
    void Lines(float a, float b, float bandK, bool curve) {
      lo.gameObject.SetActive(a > 0); hi.gameObject.SetActive(b > 0); arc.gameObject.SetActive(curve); band.gameObject.SetActive(bandK > 0); float w = 13; Stage.SetLine(lo, new List<Vector3> { V(-w, Step, Front), V(-w + 2 * w * a, Step, Front) }); Stage.SetLine(hi, new List<Vector3> { V(-w, Jump, Front), V(-w + 2 * w * b, Jump, Front) }); var p = new List<Vector3>(); for (int i = 0; i <= 40; i++) { float x = Mathf.Lerp(T0, T1, i / 40f); p.Add(V(x, Arc(x), Front)); } Stage.SetLine(arc, p);
      if (bandK > 0) { float y0 = Back(Step), y1 = Mathf.Lerp(y0, Back(Jump), Stage.Ease(bandK)); band.localScale = V(40, y1 - y0, 0.01f); band.position = V(0, (y0 + y1) / 2, 1.5f); }
    }

    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = "", say = ""; float D = s.frames / 60f, dt = 1f / 60; System.Func<float, bool> hit = at => f > 0 && t >= at && t - dt < at; int k = n[1] - '0', pass = 0, jumps = 0; float h = 0;
      Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.4f; Stage.sun.transform.rotation = Quaternion.Euler(48, -28, 0); Stage.sun.color = Stage.Hex(0xfff0d6); Stage.sun.intensity = 1.1f; RenderSettings.ambientLight = Stage.Hex(0xb9a9b0); Stage.cam.backgroundColor = Stage.Hex(0xffdcb8); for (int i = 0; i < 4; i++) puff[i].position = V(-9 + i * 6.2f + 0.25f * (t + k * 3), puff[i].position.y, 12);
      Stars(Vector3.zero, t, false); Dust(Vector3.zero, -1); Conf(Vector3.zero, -1); Lines(0, 0, 0, false); sign.gameObject.SetActive(k == 1); for (int i = 0; i < 3; i++) who[i].root.gameObject.SetActive(k < 3 || i == 0);
      float bonkX = X - HW - 0.62f;
      if (k == 1) {
        float first = 1.92f; for (int i = 0; i < 3; i++) { float x = X + Speed * (t - first - 0.45f * i); Go(who[i], x, t, 0, false); if (x > X) pass++; if (hit(first + 0.45f * i)) snd = "n" + (i * 2); } sign.rotation = Quaternion.Euler(0, 0, 3 * Mathf.Sin(t * 5) * Mathf.Clamp01(t - first + 0.1f)); say = "sign"; }
      else if (k == 2) {
        h = Good; float b = 0.93f, go = 2.42f; float[] stop = { bonkX, -1.45f, -2.80f }, back = { T0 - 0.15f, -1.60f, -2.95f }; for (int i = 0; i < 3; i++) {
          float at = b + 0.10f * i, x = t < at ? stop[i] - Speed * (at - t) : t < go ? Mathf.Lerp(stop[i], back[i], Stage.Ease((t - at) / 0.22f)) : back[i] + Speed * (t - go); bool run = t < at || t >= go;
          if (run) Go(who[i], x, t, 0, t >= go); else { Put(who[i], x, i == 0 ? 0.35f * Mathf.Max(0, 1 - Mathf.Pow((t - at) / 0.12f - 1, 2)) : 0); if (i == 0) { if (t - at < 0.62f) who[i].Tumble(14, t); else { who[i].Stand(t); who[i].head.localRotation *= Quaternion.Euler(0, 0, 16 * Stage.Ease((t - at - 0.62f) / 0.2f)); } } else who[i].Stand(t); }
          float over = go + (X - back[i]) / Speed; if (t > over) pass++; float off = go + (T0 - back[i]) / Speed; if (t > off) jumps++; if (hit(off)) snd = "whoosh"; if (i > 0 && hit(at)) snd = "soft"; }
        if (hit(b)) snd = "knock"; Stars(who[0].root.position + V(0.3f, 1.55f, 0), t, t > b && t < b + 0.62f); Dust(V(bonkX + 0.6f, 0.7f, -0.3f), t - b); say = t < b ? "run" : t < b + 0.75f ? "bonk" : t < go ? "think" : "jump"; }
      else if (k == 3) {
        float k2 = s.P("k2", 0.55f) * D; Lines(Stage.Ease((t - 0.35f) / 0.5f), Stage.Ease((t - k2) / 0.5f), 0, t > k2 + 0.25f); if (t < k2) { h = Mathf.Lerp(Good, 0.30f, Stage.Ease((t - 0.15f) / 0.35f)); if (hit(0.15f)) snd = "psst"; float x = X + Speed * (t - (k2 - 0.95f)); Go(who[0], x, t, h, false); if (x > X) pass = 1; say = "low"; }
        else { float q = t - k2; h = Mathf.Lerp(0.30f, 2.75f, Stage.Ease(q / 0.4f)); if (hit(k2 + 0.02f)) snd = "whoosh"; float off = 1.12f, b = off + (bonkX - T0) / Speed, y = Arc(bonkX); if (q < b) Go(who[0], T0 + Speed * (q - off), t, h, q > off - 0.01f); else { float w = q - b, fall = Mathf.Clamp01((w - 0.12f) / 0.32f); Put(who[0], bonkX - 0.35f * fall, y * (1 - fall * fall)); if (w < 0.5f) who[0].Tumble(30 - 40 * fall, t); else who[0].Sit(t); }
          if (q > off) jumps = 1; if (hit(k2 + off)) snd = "whoosh"; if (hit(k2 + b)) snd = "hit"; Stars(who[0].root.position + V(0.2f, 1.6f, 0), t, q > b + 0.05f); Dust(V(bonkX + 0.6f, y + 0.7f, -0.3f), q - b); say = q < b ? "high" : "fail"; } if (t < 1.0f) say = "ask"; }
      else {
        who[1].root.gameObject.SetActive(true); h = Mathf.Lerp(2.75f, Good, Stage.Ease((t - 0.05f) / 0.35f)); if (hit(0.05f)) snd = "psst"; Lines(1, 1, (t - 0.25f) / 0.4f, t > 1.3f); float b = 0.95f, go = 1.92f, back = T0 - 0.15f;
        for (int i = 0; i < 2; i++) { float x; if (i == 0 && t < go) { x = t < b ? bonkX - Speed * (b - t) : Mathf.Lerp(bonkX, back, Stage.Ease((t - b) / 0.25f)); if (t < b) Go(who[0], x, t, 0, false); else { Put(who[0], x, 0.25f * Mathf.Max(0, 1 - Mathf.Pow((t - b) / 0.12f - 1, 2))); if (t - b < 0.35f) who[0].Tumble(12, t); else who[0].Stand(t); } } else { x = back + Speed * (t - go - 0.78f * i); Go(who[i], x, t, 0, true); } float off = go + 0.78f * i + (T0 - back) / Speed, land = off + (T1 - T0) / Speed; if (t > off) jumps++; if (t > land - 0.3f) pass++; if (hit(off)) snd = "whoosh"; if (hit(land)) snd = "n" + (i * 2 + 1); }
        if (hit(b)) snd = "knock"; Conf(V(X, 1.7f, 0), t - 3.40f); if (hit(3.40f)) snd = "n7"; Dust(V(bonkX + 0.6f, 0.7f, -0.3f), t - b); say = t < b ? "walk" : t < go ? "bonk" : "jump"; }
      Wall(k == 1 ? 0 : h); Stage.Look(V(0.55f, CamY, -CamZ), V(0.55f, 1.95f, 0), 20.4f);
      Stage.Mark("sign", V(X, 2.4f, 0)); Stage.Mark("lead", who[0].root.position + V(0.2f, 1.75f, 0)); Stage.Mark("lo", V(-2.35f, Step, Front)); Stage.Mark("hi", V(-2.35f, Jump, Front)); Stage.Mark("top", V(X, h, Front)); Stage.Val("pass", pass); Stage.Val("jump", jumps); Stage.Txt("say", say); Stage.Txt("snd", snd);
    }
  }
}
