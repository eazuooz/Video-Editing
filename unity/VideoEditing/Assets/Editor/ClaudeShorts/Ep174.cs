using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static ClaudeShorts.Pix;
namespace ClaudeShorts {
  // 174: a room that teaches a wall jump. One small platformer really runs: gravity, one jump height, wall slide and wall jump. Every shot is a recorded run of it.
  public class Ep174 : IEpisode {
    const float G = 24, V0 = 9.3f, RUN = 4.2f, HALF = 0.36f, TALL = 1.42f, SLIDE = 0.95f, KX = 5.6f, KY = 7.8f, DEEP = 4.7f, PW = 2.9f, DT = 1f / 120;
    static readonly Rect[] SOLID = { new Rect(-30, -12, 30, 12), new Rect(-8.2f, 0, 1.5f, 0.95f), new Rect(0, -12, PW, 12 - DEEP), new Rect(PW, -12, 30, 12) };
    struct S { public float x, y, vx, vy; public bool ground, slid; public int wall, face, kick; public float air; }
    class Run { public List<S> s = new List<S>(); public S At(float t) { return s[Mathf.Clamp(Mathf.RoundToInt(t * 60), 0, s.Count - 1)]; } }
    // pad(t, state) returns move -1..1 and whether jump goes down now
    static Run Play(float x, float y, float secs, bool slide, bool kick, Func<float, S, Vector2> pad) {
      var r = new Run(); var s = new S { x = x, y = y, face = 1 }; bool held = false; float lockT = 0; int n = Mathf.CeilToInt(secs * 60) + 2;
      for (int i = 0; i < n; i++) { r.s.Add(s); for (int k = 0; k < 2; k++) {
        float t = (i + k * 0.5f) / 60; var p = pad(t, s); bool press = p.y > 0.5f && !held; held = p.y > 0.5f; lockT -= DT; s.kick = Mathf.Max(0, s.kick - 1);
        if (lockT <= 0) { s.vx = Mathf.MoveTowards(s.vx, p.x * RUN, (s.ground ? 60 : 34) * DT); if (Mathf.Abs(p.x) > 0.1f && !s.slid) s.face = p.x > 0 ? 1 : -1; }
        if (press && s.ground) { s.vy = V0 * Mathf.Min(1, p.y); s.ground = false; } else if (press && kick && s.wall != 0 && !s.ground) { s.vy = KY; s.vx = -s.wall * KX; s.face = -s.wall; lockT = 0.24f; s.kick = 16; s.slid = false; }
        s.vy -= G * DT; s.slid = slide && s.wall != 0 && !s.ground && s.vy < 0 && p.x * s.wall > 0.1f; if (s.slid) { s.vy = Mathf.Max(s.vy, -SLIDE); s.face = s.wall; }
        s.x += s.vx * DT; s.wall = 0; foreach (var q in SOLID) if (s.y < q.yMax - 0.02f && s.y + TALL > q.yMin && s.x + HALF > q.xMin && s.x - HALF < q.xMax) { if (s.x < q.center.x) { s.x = q.xMin - HALF; s.wall = 1; } else { s.x = q.xMax + HALF; s.wall = -1; } s.vx = 0; }
        if (s.wall == 0) foreach (var q in SOLID) if (s.y < q.yMax - 0.3f && s.y + TALL > q.yMin) { if (Mathf.Abs(s.x + HALF - q.xMin) < 0.02f) s.wall = 1; else if (Mathf.Abs(s.x - HALF - q.xMax) < 0.02f) s.wall = -1; }
        s.y += s.vy * DT; s.ground = false; foreach (var q in SOLID) if (s.x + HALF > q.xMin + 0.001f && s.x - HALF < q.xMax - 0.001f && s.y < q.yMax && s.y > q.yMax - 0.6f && s.vy <= 0) { s.y = q.yMax; s.vy = 0; s.ground = true; s.slid = false; }
        s.air = s.ground ? 0 : s.air + DT; } }
      return r;
    }
    static bool Tap(float t, params float[] at) { foreach (var a in at) if (t >= a && t < a + 0.12f) return true; return false; }
    // climbs by touching a wall, waiting a moment, and pressing jump: the way a player does it
    static Func<float, S, Vector2> Climber(float start, float wait, float first) { int side = 1, kicks = 0; float touch = -1; return (t, s) => {
      if (t < start) return Vector2.zero; if (s.ground && s.y > -0.5f) { bool there = s.x > PW + 1.2f || s.x < -1.2f; return new Vector2(there ? 0 : s.x > PW / 2 ? 1 : -1, there && t % 0.8f < 0.12f ? 0.56f : 0); } if (!s.ground && s.y > -0.02f && (s.x > PW + 1.2f || s.x < -1.2f)) return Vector2.zero; if (s.ground) return new Vector2(side, t > start + 0.25f && t % 0.5f < 0.12f ? 1 : 0); if (s.wall != 0) { if (touch < 0) touch = t; if (t - touch > (kicks == 0 ? first : wait)) { kicks++; side = -s.wall; touch = -1; return new Vector2(side, 1); } return new Vector2(s.wall, 0); } touch = -1; return new Vector2(side, 0); }; }
    // ---------- look ----------
    Doll hero; Texture2D[] cling, jump; Transform room; GameObject spikes, sign, shrooms; Texture2D dirt, stone, grassTop, back, planks; List<Transform> puffs = new List<Transform>(); List<Material> puffM = new List<Material>(); Bloom bloom; Vignette vig; Material crystal;
    static readonly string[] CL = { null, null, null, null, null, null, null, null, null, null, null, null, ".orrRbRrrrrRooo.", "orro.obbbbbbbsso", ".oo..obbBobbbooo", null, null, null, null, null, "......opppppPo..", ".......ooppkkko.", ".........okkkko.", "..........oooo.." };
    static Color Rock(int x, int y, float seed) { int r = y / 8, o = (r % 2) * 7, c = (x + o) / 14, a = y % 8, b = (x + o) % 14; if (a == 0 || b == 0) return C(0x232a40); float k = 0.82f + 0.3f * H(r % 4, c % 5, (int)seed) + (a == 7 ? 0.10f : 0) - (a == 1 ? 0.07f : 0) + 0.05f * H(x / 2, y / 2, 3); return C(0x56618a, k); }
    void Block(Rect q, float z0, float z1, Material face, Material top, float k) {
      var b = new MB(); b.Quad(new Vector3(q.xMin, q.yMin, z0), new Vector3(q.width, 0, 0), new Vector3(0, q.height, 0), q.xMin * k, q.yMin * k, q.xMax * k, q.yMax * k); b.Quad(new Vector3(q.xMax, q.yMin, z0), new Vector3(0, 0, z1 - z0), new Vector3(0, q.height, 0), 0, q.yMin * k, (z1 - z0) * k, q.yMax * k); b.Quad(new Vector3(q.xMin, q.yMin, z1), new Vector3(0, 0, z0 - z1), new Vector3(0, q.height, 0), 0, q.yMin * k, (z1 - z0) * k, q.yMax * k); Stage.MeshObj(b.Make(), face, room);
      b = new MB(); b.Quad(new Vector3(q.xMin, q.yMax, z0), new Vector3(q.width, 0, 0), new Vector3(0, 0, z1 - z0), 0, 0, q.width * k, (z1 - z0) * k); b.Quad(new Vector3(q.xMin, q.yMax - 0.25f, z0 - 0.02f), new Vector3(q.width, 0, 0), new Vector3(0, 0.25f, 0), 0, 0, q.width * k, 0.25f * k); Stage.MeshObj(b.Make(), top, room);
    }
    static Light Point(Vector3 p, int c, float i, float r) { var g = new GameObject("light"); g.transform.position = p; var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = Stage.Hex(c); l.intensity = i; l.range = r; l.shadows = LightShadows.None; return l; }
    public void Build() {
      room = Stage.Group("room").transform; Stage.cam.allowHDR = true; Stage.cam.GetComponent<UniversalAdditionalCameraData>().renderPostProcessing = true;
      stone = Tex(140, 128, (x, y) => Rock(x, y, 1)); grassTop = Tex(64, 48, (x, y) => C(0x4f9a56, 0.75f + 0.16f * H(x / 4, y / 4, 1) + (H(x, y / 3, 3) > 0.8f ? 0.24f : 0))); back = Tex(160, 96, (x, y) => { int r = y / 12, o = (r % 2) * 10, a = y % 12, b = (x + o) % 20; return a == 0 || b == 0 ? C(0x141a30) : C(0x2a3560, 0.82f + 0.22f * H(r % 8, ((x + o) / 20) % 8, 5)); });
      var fm = Mat(stone); var tm = Mat(grassTop); float k = 16 / 140f; foreach (var q in SOLID) Block(q, -1.2f, 1.6f, fm, tm, k * 1.0f);
      var bw = new MB(); bw.Quad(new Vector3(-30, -12, 1.6f), new Vector3(66, 0, 0), new Vector3(0, 12, 0), 0, 0, 66 * 16 / 160f, 12 * 16 / 96f); Stage.MeshObj(bw.Make(), Mat(back), room);
      // hills and trees behind the entrance and the exit
      var hill = Tex(64, 32, (x, y) => C(0x2f6a5c, 0.85f + 0.2f * H(x / 6, y / 4, 8))); for (int i = -5; i < 9; i++) { var h = Stage.Ball(new Vector3(i * 4.3f + H(i + 9, 1, 1), -1.2f, 12 + 3 * H(i + 9, 2, 2)), 7f + 2.5f * H(i + 9, 3, 3), Mat(hill), room); }
      planks = Tex(32, 16, (x, y) => C(0x9a6a3c, x == 0 || y == 0 || x == 31 || y == 15 ? 0.55f : 0.85f + 0.2f * H(x / 8, y / 3, 4)));
      sign = Stage.Group("sign"); Stage.Box(new Vector3(PW + 2.35f, 0.6f, 0.5f), new Vector3(0.14f, 1.2f, 0.14f), Mat(planks), sign.transform); Stage.Box(new Vector3(PW + 2.35f, 1.25f, 0.42f), new Vector3(1.5f, 0.75f, 0.12f), Mat(planks), sign.transform);
      foreach (var q in new[] { new Vector3(-5.3f, 0, 0.9f), new Vector3(-10.2f, 0, 1.1f), new Vector3(PW + 4.4f, 0, 1.0f) }) { var lm = Stage.Lit(Stage.Hex(0xffd890)); lm.EnableKeyword("_EMISSION"); lm.SetColor("_EmissionColor", Stage.Hex(0xffb850) * 2.6f); Stage.Box(q + new Vector3(0, 0.95f, 0), new Vector3(0.1f, 1.9f, 0.1f), Stage.Lit(Stage.Hex(0x2a3040)), room); Stage.Box(q + new Vector3(0, 2.05f, 0), new Vector3(0.3f, 0.42f, 0.3f), lm, room); Stage.Box(q + new Vector3(0, 2.3f, 0), new Vector3(0.44f, 0.08f, 0.44f), Stage.Lit(Stage.Hex(0x2a3040)), room); Point(q + new Vector3(0, 2.0f, -1.1f), 0xffb860, 9, 6); }
      crystal = Stage.Lit(Stage.Hex(0x6fe6ff), 0.6f); crystal.EnableKeyword("_EMISSION"); crystal.SetColor("_EmissionColor", Stage.Hex(0x3cc8f0) * 1.5f); var stem = Stage.Lit(Stage.Hex(0xe8f4f0)); shrooms = Stage.Group("shrooms"); foreach (var q in new[] { new Vector4(0.38f, -DEEP, 1.15f, 0.42f), new Vector4(0.82f, -DEEP, 1.3f, 0.28f), new Vector4(PW - 0.42f, -DEEP, 1.2f, 0.34f) }) { Stage.Box(new Vector3(q.x, q.y + q.w * 0.5f, q.z), new Vector3(0.09f, q.w, 0.09f), stem, shrooms.transform); var cap = Stage.Ball(new Vector3(q.x, q.y + q.w, q.z), 0.2f, crystal, shrooms.transform); cap.transform.localScale = new Vector3(0.44f, 0.24f, 0.44f) * (0.7f + q.w); }
      Point(new Vector3(0.8f, -DEEP + 1.1f, -0.6f), 0x58d8ff, 7, 5.5f); Point(new Vector3(PW - 0.6f, -DEEP + 2.8f, -1.4f), 0x7f9cff, 6, 6); Point(new Vector3(PW / 2, 0.8f, -1.5f), 0xfff0cc, 9, 6.5f);
      spikes = Stage.Group("spikes"); var sm = Stage.Lit(Stage.Hex(0xc8d0de), 0.55f); for (int i = 0; i < 8; i++) for (int j = 0; j < 2; j++) { var c = Stage.MeshObj(Stage.Cone(), sm, spikes.transform); c.transform.position = new Vector3(0.2f + i * (PW - 0.4f) / 7, -DEEP, -0.75f + j * 0.7f); c.transform.localScale = new Vector3(0.17f, 0.62f, 0.17f); } spikes.SetActive(false);
      hero = MakeDoll(null, room); var up = (string[])SIDE.Clone(); for (int i = 0; i < 4; i++) up[20 + i] = STRIDE[i]; jump = new[] { Person(up) }; var cl = (string[])SIDE.Clone(); for (int i = 0; i < 24; i++) if (CL[i] != null) cl[i] = CL[i]; cling = new[] { Person(cl) };
      for (int i = 0; i < 44; i++) { var m = Stage.Flat(new Color(1, 1, 1, 0.9f)); puffs.Add(Stage.Ball(Vector3.zero, 0.1f, m, room).transform); puffM.Add(m); }
      Stage.sun.transform.rotation = Quaternion.LookRotation(new Vector3(0.5f, -1.1f, 0.75f)); Stage.sun.color = Stage.Hex(0xfff0d8); Stage.sun.intensity = 1.25f; Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.75f; RenderSettings.ambientSkyColor = Stage.Hex(0x8c96c4); RenderSettings.ambientEquatorColor = Stage.Hex(0x6a74a4); RenderSettings.ambientGroundColor = Stage.Hex(0x4a5280); Stage.cam.backgroundColor = Stage.Hex(0x9fd0e0);
      var vg = new GameObject("volume"); var vol = vg.AddComponent<Volume>(); vol.isGlobal = true; vol.priority = 100; var pr = ScriptableObject.CreateInstance<VolumeProfile>(); vol.sharedProfile = pr; bloom = pr.Add<Bloom>(true); bloom.threshold.value = 0.95f; bloom.scatter.value = 0.6f; bloom.intensity.value = 1.0f; vig = pr.Add<Vignette>(true); vig.color.value = Color.black; vig.intensity.value = 0.2f; vig.smoothness.value = 0.7f; var tn = pr.Add<Tonemapping>(true); tn.mode.value = TonemappingMode.None;
    }
    void Pose(Run r, float t) {
      var s = r.At(t); Texture2D tx = s.slid ? cling[0] : !s.ground ? jump[0] : Mathf.Abs(s.vx) > 0.4f ? hero.side[Mathf.FloorToInt(t * 9) % 2] : hero.side[0]; hero.Show(tx, s.face < 0); hero.g.transform.localPosition = new Vector3(s.x + (s.slid ? 0.06f * s.wall : 0), s.y, 0);
      // dust: thrown off the wall while sliding, and a burst at each wall jump and landing
      int n = 0; for (int i = 0; i < puffs.Count; i++) puffs[i].gameObject.SetActive(false);
      for (int back = 0; back < 80 && n < puffs.Count; back++) { int f = Mathf.RoundToInt(t * 60) - back; if (f < 1 || f >= r.s.Count) continue; var a = r.s[f]; var b = r.s[f - 1]; bool burst = a.kick > b.kick, down = a.ground && !b.ground && b.vy < -2; int life = burst || down ? 32 : 80; if (back >= life) continue; float age = back / (float)life; int count = burst ? 9 : down ? 7 : a.slid && f % 4 == 0 ? 2 : 0;
        for (int j = 0; j < count && n < puffs.Count; j++, n++) { float h1 = H(f, j, 1), h2 = H(f, j, 2); bool land = a.ground; int w = land ? 0 : a.kick > b.kick ? -a.face : a.wall; var o = new Vector3(a.x + w * HALF, a.y + (land ? 0.05f : (burst ? 0.15f + 0.5f * h2 : 0.02f + 0.2f * h2)), -0.25f); var v = land ? new Vector3((h1 - 0.5f) * 2.4f, 0.5f * h2, 0) : new Vector3(-w * (0.4f + 0.9f * h1), 0.5f + 0.7f * h2, 0); var at = o + v * age * 0.8f; if (!burst && !down && Mathf.Abs(at.x - s.x) < 0.52f && at.y > s.y + 0.42f && at.y < s.y + 1.5f) continue; puffs[n].gameObject.SetActive(true); puffs[n].position = at; puffs[n].localScale = Vector3.one * (0.12f + 0.13f * h2) * (1 - age); puffM[n].SetColor("_BaseColor", new Color(1, 0.97f, 0.9f, 0.85f * (1 - age))); } }
      Stage.Mark("hero", new Vector3(s.x, s.y + 0.75f, 0)); Stage.Mark("head", new Vector3(s.x, s.y + 1.6f, 0)); Stage.Mark("feet", new Vector3(s.x, s.y, 0)); Stage.Val("slid", s.slid ? 1 : 0); Stage.Val("wall", s.wall); Stage.Val("kick", s.kick > 0 ? 1 : 0); Stage.Val("ground", s.ground ? 1 : 0);
    }
    readonly Dictionary<string, Run> runs = new Dictionary<string, Run>(); Run Get(string k, Func<Run> f) { Run r; if (!runs.TryGetValue(k, out r)) runs[k] = r = f(); return r; }
    static float FirstY(Run r, Func<S, bool> f) { for (int i = 0; i < r.s.Count; i++) if (f(r.s[i])) return i / 60f; return -1; }
    static readonly Vector3 PIT = new Vector3(PW / 2 + 0.35f, -1.75f, 0);
    void Cam(Vector3 at, float dist, float fov = 34) { Stage.Look(at + new Vector3(0, 0.55f, -dist), at, fov); }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f, k2 = s.P("k2", 1) * T, k3 = s.P("k3", 1) * T, k4 = s.P("k4", 1) * T; spikes.SetActive(false); shrooms.SetActive(true); float peak = V0 * V0 / (2 * G);
      switch (s.name) {
        case "D1": { var r = Get("D1", () => Play(1.45f, -DEEP, T, true, true, (q, a) => Vector2.zero)); Pose(r, t); float z = Stage.Ease(Mathf.Clamp01((t - k2 + 0.25f) / 0.9f)); Cam(Vector3.Lerp(new Vector3(PW / 2, -DEEP + 1.95f, 0), PIT, z), Mathf.Lerp(8.0f, 13.2f, z)); Stage.Val("card", t < k2 ? 1 : 0); Stage.Val("wide", z); break; }
        case "D2": { // a low step, then the drop
          float go = 0.15f; var r = Get("D2", () => { bool j = false; return Play(-11.6f, 0, T + 1, false, false, (q, a) => { bool near = a.x > -9.35f && a.x < -8.9f; if (near) j = true; return new Vector2(q > go && a.x < PW / 2 - 0.2f ? 1 : 0, near ? 1 : 0); }); });
          Pose(r, t); var a2 = r.At(t); float fall = Stage.Ease(Mathf.Clamp01((a2.x + 2.4f) / 3.2f)); Cam(Vector3.Lerp(new Vector3(a2.x + 1.3f, 1.0f, 0), PIT, fall), Mathf.Lerp(9.5f, 13.2f, fall)); Stage.Mark("step", new Vector3(-7.45f, 0.95f, -1.2f)); Stage.Val("low", a2.x < -6 ? 1 : 0); break; }
        case "D3": { // an ordinary jump tops out far below the exit
          var r = Get("D3", () => Play(1.45f, -DEEP, T + 1, false, false, (q, a) => new Vector2(0, Tap(q, k2 + 0.15f, k2 + 1.25f, k2 + 2.35f) ? 1 : 0))); Pose(r, t); Cam(PIT, 13.2f); Stage.Val("peak", t > k2 + 0.15f + V0 / G ? 1 : 0); break; }
        case "D4": { // same touch, first without the slide, then with it
          float c = k2 * 0.97f; Func<bool, Run> mk = sl => Play(1.9f, -DEEP, T + 1, sl, false, (q, a) => new Vector2(q > 0.05f ? 1 : 0, Tap(q, 0.12f, sl ? 99 : 1.15f, sl ? 99 : c - 0.95f) ? 1 : 0)); bool first = t < c; var r = first ? Get("D4a", () => mk(false)) : Get("D4b", () => mk(true)); float tt = first ? t : (t - c) % 2.3f; Pose(r, tt); Cam(new Vector3(PW - 0.9f, -DEEP + 1.7f, 0), 7.6f);
          var ra = Get("D4a", () => mk(false)); var rb = Get("D4b", () => mk(true)); Stage.Val("tFree", Down(ra)); Stage.Val("tSlide", Down(rb)); Stage.Val("first", first ? 1 : 0); break; }
        case "D5": { // the press that turns the slide into a jump, shown slowly, then the whole climb
          float w = 1; var r = Get("D5", () => Play(1.7f, -DEEP, 14, true, true, Climber(0, 0.26f, 0.85f))); float touch = FirstY(r, a => a.kick > 0), st = touch - 0.55f; float tt = t < k2 ? Mathf.Lerp(st, touch - 0.02f, Mathf.Clamp01(t / (k2 * 0.95f))) : t < k3 ? touch + (t - k2) * 0.42f : touch + (k3 - k2) * 0.42f + (t - k3) * w; Pose(r, tt); float z = Stage.Ease(Mathf.Clamp01((t - k3 + 0.2f) / 0.6f)); var h = r.At(tt); Cam(Vector3.Lerp(new Vector3(PW / 2 + 0.2f, h.y * 0.6f - 0.4f, 0), PIT, z), Mathf.Lerp(8.2f, 13.2f, z)); Stage.Val("slow", t < k3 ? 1 : 0); Stage.Val("press", t > k2 - 0.12f && t < k2 + 0.55f ? 1 : 0); Stage.Val("out", h.y > -0.05f && h.x > PW + 0.4f ? 1 : 0); break; }
        case "D6": { // a miss costs nothing on a plain floor; with spikes nobody would dare to try
          var r = Get("D6", () => { var cl = Climber(1.75f, 0.12f, 0.3f); return Play(1.7f, -DEEP, 16, true, true, (q, a) => q < 1.7f ? new Vector2(q < 0.9f ? 1 : -0.15f, Tap(q, 0.12f, 0.62f) ? 1 : 0) : cl(q, a)); }); bool sp = t >= k2; if (sp) { spikes.SetActive(true); shrooms.SetActive(false); var e = Get("D6b", () => Play(-1.0f, 0, T, true, true, (q, a) => new Vector2(q % 1.7f < 1.05f ? (a.x < -0.42f ? 0.8f : 0) : (a.x > -0.95f ? -0.6f : 0), 0))); Pose(e, t - k2); } else Pose(r, t); Cam(PIT, 13.2f); Stage.Val("spikes", sp ? 1 : 0); break; }
      }
      Stage.Mark("floorL", new Vector3(0, -DEEP, -1.2f)); Stage.Mark("floorR", new Vector3(PW, -DEEP, -1.2f)); Stage.Mark("peakL", new Vector3(0, -DEEP + peak, -1.2f)); Stage.Mark("peakR", new Vector3(PW, -DEEP + peak, -1.2f)); Stage.Mark("exit", new Vector3(PW, 0, -1.2f)); Stage.Mark("exitL", new Vector3(0, 0, -1.2f)); Stage.Mark("sign", new Vector3(PW + 2.35f, 1.25f, 0.36f)); Stage.Mark("pitMid", new Vector3(PW / 2, -DEEP / 2, 0)); Stage.Val("peakM", peak); Stage.Val("deepM", DEEP);
      hero.cast.transform.rotation = Quaternion.LookRotation(new Vector3(Stage.sun.transform.forward.x, 0, Stage.sun.transform.forward.z));
    }
    // seconds from the top of the touch to the floor
    static float Down(Run r) { float a = -1; for (int i = 1; i < r.s.Count; i++) { if (a < 0 && r.s[i].wall != 0 && r.s[i].vy <= 0 && !r.s[i].ground) a = i; if (a > 0 && r.s[i].ground) return (i - a) / 60f; } return -1; }
  }
}
