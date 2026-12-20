// 101 · Aim records: a human flick overshoots and corrects, an aim-assist cheat goes straight and stops. One shot is
// ambiguous; a run of a hundred shots shows the pattern. A model flags suspicious runs, people give the verdict.
// Self-authored teaching model with a toy trace generator; it is not Valve's network or data.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep101 : IEpisode {
    const int N = 61; const float T0 = -0.5f, T1 = 0.25f, DEG = 3f, HEADX = 3.2f, HEADY = 1.78f, VMAX = 320f;
    static float MJ(float s) { s = Mathf.Clamp01(s); return s * s * s * (10 - 15 * s + 6 * s * s); }
    struct Shape { public Vector2 a0, over, end; public float tm, tp, tc, hold, arc, jitter; }
    static Shape Human(System.Random r) {
      float R() { return (float)r.NextDouble(); }
      return new Shape { a0 = new Vector2(-(12f + 9f * R()), 4f * (R() - 0.5f)), over = new Vector2((R() < 0.8f ? 1 : -1) * (0.9f + 2.3f * R()), 1.6f * (R() - 0.5f)), end = new Vector2(0.5f * (R() - 0.5f), 0.4f * (R() - 0.5f)),
        tm = 0.16f + 0.1f * R(), tp = 0.03f + 0.06f * R(), tc = 0.08f + 0.08f * R(), hold = 0.02f + 0.06f * R(), arc = 0.6f + 1.6f * R(), jitter = 0.06f };
    }
    static Shape Lucky(System.Random r) { var h = Human(r); h.over = h.end; h.tp = 0; h.tc = 0; return h; }
    static Shape Expert(System.Random r) { var h = Human(r); h.over *= 0.35f; h.tm = 0.13f + 0.03f * (float)r.NextDouble(); h.tp = 0.015f; h.tc = 0.05f; h.hold = 0.03f; h.end *= 0.3f; h.arc *= 0.4f; return h; }
    static Shape Cheat(System.Random r) { return new Shape { a0 = new Vector2(-16f - 0.4f * (float)r.NextDouble(), 1.2f), over = Vector2.zero, end = Vector2.zero, tm = 0.10f, hold = 0.035f }; }
    static Vector2[] Trace(Shape k) {
      var a = new Vector2[N]; float t0 = -(k.tm + k.tp + k.tc + k.hold);
      for (int i = 0; i < N; i++) {
        float t = T0 + (T1 - T0) * i / (N - 1); Vector2 v;
        if (t < t0) v = k.a0;
        else if (t < t0 + k.tm) { float s = (t - t0) / k.tm; v = Vector2.Lerp(k.a0, k.over, MJ(s)) + new Vector2(0, k.arc * Mathf.Sin(Mathf.PI * MJ(s))); }
        else if (t < t0 + k.tm + k.tp) v = k.over;
        else if (k.tc > 0 && t < t0 + k.tm + k.tp + k.tc) v = Vector2.Lerp(k.over, k.end, MJ((t - t0 - k.tm - k.tp) / k.tc));
        else v = k.end;
        a[i] = v + k.jitter * new Vector2(Mathf.Sin(t * 53f + k.a0.x), Mathf.Cos(t * 47f + k.a0.x));
      }
      return a;
    }
    static float[] Speed(Vector2[] a) { var s = new float[N]; float dt = (T1 - T0) / (N - 1); for (int i = 1; i < N; i++) s[i] = (a[i] - a[i - 1]).magnitude / dt; s[0] = s[1]; return s; }
    static Vector2 At(Vector2[] a, float t) { float x = Mathf.Clamp01((t - T0) / (T1 - T0)) * (N - 1); int i = Mathf.Min(N - 2, (int)x); return Vector2.Lerp(a[i], a[i + 1], x - i); }
    static Vector3 Aim(Vector2 a, float z) { return new Vector3(HEADX + a.x / DEG, HEADY + a.y / DEG, z); }

    Camera graphCam; GameObject dot, flash, gaugeFill; LineRenderer trail, curve; Material mHuman, mCheat, mAxis; Vector2[] human, cheat, lucky;
    List<LineRenderer> minis = new List<LineRenderer>(), inTraces = new List<LineRenderer>(); List<float[]> miniH = new List<float[]>(), miniC = new List<float[]>(), miniE = new List<float[]>();
    List<GameObject> pulses = new List<GameObject>(), jury = new List<GameObject>(); List<Vector3[]> edgePts = new List<Vector3[]>(); AnimationClip idle;
    static readonly Vector3 G0 = new Vector3(0, -100, 0), P0 = new Vector3(0, -200, 0), M0 = new Vector3(0, -300, 0);
    const float NETY = 0.4f, GAUGEX = 3.1f, GAUGEH = 3.2f;

    public void Build() {
      var r = new System.Random(101);
      human = Trace(new Shape { a0 = new Vector2(-17f, -1.0f), over = new Vector2(2.6f, 0.7f), end = new Vector2(0.1f, 0.05f), tm = 0.22f, tp = 0.04f, tc = 0.09f, hold = 0.05f, arc = 1.6f, jitter = 0.06f });
      lucky = Trace(new Shape { a0 = new Vector2(-15f, 0.8f), over = new Vector2(0.15f, -0.1f), end = new Vector2(0.15f, -0.1f), tm = 0.20f, hold = 0.05f, arc = 1.0f, jitter = 0.06f });
      cheat = Trace(Cheat(r));
      for (int i = 0; i < 20; i++) { miniH.Add(Speed(Trace(i == 6 || i == 13 ? Lucky(r) : Human(r)))); miniC.Add(Speed(Trace(Cheat(r)))); miniE.Add(Speed(Trace(Expert(r)))); }
      mHuman = Stage.Flat(Stage.Hex(0x53e0ff)); mCheat = Stage.Flat(Stage.Hex(0xff6b5e)); mAxis = Stage.Flat(Stage.Hex(0x7f93b3));
      // shooting range (upper view)
      Stage.sun.transform.rotation = Quaternion.Euler(40, -20, 0);
      Stage.Box(new Vector3(0.3f, 2.3f, 2.2f), new Vector3(13, 4.8f, 0.3f), Stage.Lit(Stage.Hex(0x2a3d5c)));
      Stage.Box(new Vector3(0.3f, -0.1f, 0), new Vector3(13, 0.2f, 6), Stage.Lit(Stage.Hex(0x3b4b63)));
      for (int i = -2; i <= 3; i++) Stage.Box(new Vector3(i * 2.2f - 0.8f, 1.9f, 2.02f), new Vector3(0.05f, 3.6f, 0.05f), Stage.Lit(Stage.Hex(0x41597f)));
      idle = Stage.Clip(Stage.Find("Idle_A.fbx")); var dummy = Stage.Place("Character_1_1_1.fbx", new Vector3(HEADX, 0, 1.3f), 2.05f, 90); idle.SampleAnimation(dummy, 0.3f);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(HEADX, 0.03f, 1.3f), new Vector3(1.3f, 0.03f, 1.3f), Stage.Lit(Stage.Hex(0xd9a441)));
      dot = Stage.Ball(Vector3.zero, 0.11f, Stage.Flat(Stage.Hex(0x7cff8a), true)); flash = Stage.Ball(Vector3.zero, 0.3f, Stage.Flat(Stage.Hex(0xffe27a, 0.75f), true));
      trail = Stage.Line(Stage.Flat(Stage.Hex(0x7cff8a, 0.9f), true), 0.05f);
      // per-shot graph (lower view, second camera)
      graphCam = Stage.AddCamera(new Rect(0, 0, 1, 0.38f), Stage.Hex(0x0f1a2e)); graphCam.orthographic = true; graphCam.orthographicSize = 1.6f; graphCam.transform.position = G0 + new Vector3(0, 0, -10); graphCam.transform.rotation = Quaternion.identity;
      Stage.Rod(G0 + new Vector3(-4.1f, -1.15f, 0), G0 + new Vector3(4.1f, -1.15f, 0), 0.012f, mAxis); Stage.Rod(G0 + new Vector3(-4.1f, -1.15f, 0), G0 + new Vector3(-4.1f, 1.25f, 0), 0.012f, mAxis);
      Stage.Rod(G0 + new Vector3(GX(0), -1.15f, 0), G0 + new Vector3(GX(0), 1.2f, 0), 0.016f, Stage.Flat(Stage.Hex(0xffd44e))); curve = Stage.Line(mHuman, 0.06f);
      // many-shot panels
      var panel = Stage.Flat(Stage.Hex(0x16263f)); panel.renderQueue = 1990;
      Stage.Box(P0 + new Vector3(-2.46f, -0.1f, 0.2f), new Vector3(4.62f, 7.3f, 0.02f), panel); Stage.Box(P0 + new Vector3(2.46f, -0.1f, 0.2f), new Vector3(4.62f, 7.3f, 0.02f), panel);
      for (int i = 0; i < 40; i++) minis.Add(Stage.Line(i < 20 ? mHuman : mCheat, 0.035f));
      // model diagram
      float[] lx = { -1.3f, 0.2f, 1.7f }; int[] ln = { 5, 4, 1 }; var nodeMat = Stage.Flat(Stage.Hex(0xcfe3ff)); nodeMat.renderQueue = 2010; var edgeMat = Stage.Flat(Stage.Hex(0x4c6a99)); edgeMat.renderQueue = 1995; var layer = new List<List<Vector3>>();
      for (int l = 0; l < 3; l++) { var col = new List<Vector3>(); for (int k = 0; k < ln[l]; k++) { var p = M0 + new Vector3(lx[l], (k - (ln[l] - 1) / 2f) * 0.85f + NETY, 0); col.Add(p); Stage.Ball(p, 0.18f, nodeMat); } layer.Add(col); }
      for (int l = 0; l < 2; l++) foreach (var a in layer[l]) foreach (var b in layer[l + 1]) { Stage.Rod(a, b, 0.012f, edgeMat); edgePts.Add(new[] { a, b }); }
      var pulseMat = Stage.Flat(Stage.Hex(0xffd44e), true); for (int i = 0; i < 10; i++) pulses.Add(Stage.Ball(M0, 0.07f, pulseMat));
      for (int i = 0; i < 5; i++) inTraces.Add(Stage.Line(mHuman, 0.04f));
      var back = Stage.Flat(Stage.Hex(0x22344f)); back.renderQueue = 1990; Stage.Box(M0 + new Vector3(GAUGEX, NETY, 0.1f), new Vector3(0.52f, GAUGEH + 0.1f, 0.02f), back);
      gaugeFill = Stage.Box(M0, new Vector3(0.42f, 1, 0.02f), Stage.Flat(Stage.Hex(0xff6b5e), true));
      for (int i = 0; i < 3; i++) { var j = Stage.Place("Character_1_1_1.fbx", M0 + new Vector3(-1.6f + i * 1.6f, -4.05f, 0.5f), 1.7f, 90); idle.SampleAnimation(j, 0.2f + i * 0.4f); jury.Add(j); }
    }
    static float GX(float t) { return -3.9f + 7.8f * (t - T0) / (T1 - T0); }
    static float GY(float s) { return -1.15f + 2.3f * Mathf.Min(1f, s / VMAX); }
    void RangeView() { Stage.cam.enabled = true; Stage.cam.rect = new Rect(0, 0.40f, 1, 0.60f); Stage.Ortho(new Vector3(0.3f, 2.05f, -12), new Vector3(0.3f, 2.05f, 0), 2.45f); graphCam.enabled = true; }
    void FullView(Vector3 origin, float half) { Stage.cam.enabled = true; Stage.cam.rect = new Rect(0, 0, 1, 1); Stage.Ortho(origin + new Vector3(0, 0, -10), origin, half); graphCam.enabled = false; }
    // replay one recorded shot in slow motion: k in 0..1 runs the window T0..T1
    void Play(Vector2[] ang, Material m, float k) {
      var sp = Speed(ang); float t = Mathf.Lerp(T0, T1, k); int n = Mathf.Clamp(Mathf.RoundToInt(k * (N - 1)) + 1, 1, N); var tp = new List<Vector3>(); var cp = new List<Vector3>();
      for (int i = 0; i < n; i++) { tp.Add(Aim(ang[i], 1.0f)); cp.Add(G0 + new Vector3(GX(T0 + (T1 - T0) * i / (N - 1)), GY(sp[i]), -0.1f)); }
      Stage.SetLine(trail, tp); curve.sharedMaterial = m; Stage.SetLine(curve, cp); dot.SetActive(true); dot.transform.position = Aim(At(ang, t), 0.95f);
      bool fired = t >= 0; flash.SetActive(fired && t < 0.09f); flash.transform.position = Aim(At(ang, 0), 0.9f);
      Stage.Mark("dot", dot.transform.position); Stage.Mark("head", new Vector3(HEADX, HEADY + 0.5f, 1)); Stage.Mark("start", Aim(ang[0], 1)); Stage.Mark("shotBar", G0 + new Vector3(GX(0), 1.2f, 0), graphCam); Stage.Mark("gLeft", G0 + new Vector3(-4.0f, 1.3f, 0), graphCam);
      int pk = 0; for (int i = 1; i < N; i++) if (sp[i] > sp[pk]) pk = i; Stage.Mark("peak", G0 + new Vector3(GX(T0 + (T1 - T0) * pk / (N - 1)), GY(sp[pk]) + 0.05f, 0), graphCam);
      int p2 = -1; for (int i = pk + 6; i < N - 1; i++) if (sp[i] > 18 && sp[i] >= sp[i - 1] && sp[i] >= sp[i + 1] && (p2 < 0 || sp[i] > sp[p2])) p2 = i;
      if (p2 > 0) Stage.Mark("fix", G0 + new Vector3(GX(T0 + (T1 - T0) * p2 / (N - 1)), GY(sp[p2]) + 0.05f, 0), graphCam);
      Stage.Mark("over", Aim(new Vector2(2.6f, 0.7f), 1)); Stage.Val("fired", fired ? 1 : 0);
    }
    void Mini(int slot, float[] sp, int col, int row, float x0) {
      var pts = new List<Vector3>(); float cw = 1.0f, cy = P0.y + 2.74f - row * 1.42f, x = x0 + col * 1.1f;
      for (int i = 0; i < N; i += 2) pts.Add(new Vector3(x + cw * i / (N - 1), cy - 0.45f + 0.95f * Mathf.Min(1, sp[i] / VMAX), 0)); Stage.SetLine(minis[slot], pts);
    }
    public void Frame(Shot s, int f, float u, float t) {
      dot.SetActive(false); flash.SetActive(false); trail.positionCount = 0; curve.positionCount = 0; foreach (var m in minis) m.positionCount = 0; foreach (var p in pulses) p.SetActive(false); foreach (var l in inTraces) l.positionCount = 0;
      switch (s.name) {
        case "D1": RangeView(); Play(human, mHuman, Stage.Seg(u, 0.42f, 0.95f)); break;
        case "D2": RangeView(); Play(cheat, mCheat, Stage.Seg(u, 0.12f, 0.8f)); break;
        case "D3": RangeView(); Play(lucky, mHuman, Stage.Seg(u, 0.1f, 0.62f)); break;
        case "D4": { FullView(P0, 4.54f); float k = Stage.Seg(u, 0.05f, 0.6f); int n = Mathf.Clamp(Mathf.RoundToInt(k * 20), 0, 20);
            for (int i = 0; i < n; i++) { Mini(i, miniH[i], i % 4, i / 4, -4.61f); Mini(20 + i, miniC[i], i % 4, i / 4, 0.31f); }
            Stage.Val("shots", Mathf.Round(k * 140)); } break;
        case "D5": case "D6": { FullView(M0 + new Vector3(0, -0.85f, 0), 3.7f); bool review = s.name == "D6"; var set = review ? miniE : miniC; var mat = review ? mHuman : mCheat;
            for (int i = 0; i < 5; i++) { var pts = new List<Vector3>(); for (int k = 0; k < N; k += 2) pts.Add(M0 + new Vector3(-3.75f + 1.4f * k / (N - 1), NETY + 1.6f - i * 0.8f - 0.2f + 0.55f * Mathf.Min(1, set[i][k] / VMAX), 0)); inTraces[i].sharedMaterial = mat; Stage.SetLine(inTraces[i], pts); }
            for (int i = 0; i < pulses.Count; i++) { var e = edgePts[(i * 7 + (int)(t * 2.2f)) % edgePts.Count]; float k = (t * 1.6f + i * 0.37f) % 1f; pulses[i].SetActive(true); pulses[i].transform.position = Vector3.Lerp(e[0], e[1], k) + new Vector3(0, 0, -0.05f); }
            float level = review ? 0.86f * Stage.Ease(Stage.Seg(u, 0.05f, 0.35f)) : 0.93f * Stage.Ease(Stage.Seg(u, 0.1f, 0.5f)); float h = Mathf.Max(0.01f, GAUGEH * level);
            gaugeFill.transform.localScale = new Vector3(0.42f, h, 0.02f); gaugeFill.transform.position = M0 + new Vector3(GAUGEX, NETY - GAUGEH / 2 + h / 2, 0);
            for (int i = 0; i < jury.Count; i++) idle.SampleAnimation(jury[i], (t + i * 0.7f) % (idle.length - 0.1f));
            Stage.Val("score", Mathf.Round(level * 100)); Stage.Mark("gauge", M0 + new Vector3(GAUGEX, 2.5f, 0)); Stage.Mark("net", M0 + new Vector3(0.2f, 2.5f, 0)); Stage.Mark("inputs", M0 + new Vector3(-2.9f, 2.5f, 0));
            Stage.Mark("juryTop", M0 + new Vector3(0, -2.2f, 0)); Stage.Mark("netBottom", M0 + new Vector3(0.2f, -1.5f, 0)); Stage.Mark("gaugeBottom", M0 + new Vector3(GAUGEX, -1.4f, 0)); Stage.Mark("juryRight", M0 + new Vector3(2.35f, -3.1f, 0)); } break;
      }
    }
  }
}
