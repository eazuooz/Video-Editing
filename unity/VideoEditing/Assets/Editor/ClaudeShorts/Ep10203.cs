// 10203 (level design 02.03) - Plan, section and the player's view of one jump. The gap, the run and the jump never change; only the height of the landing platform does.
// D1 the plan alone (it looks close, the cat bonks), D2 the same place is cut along the path and turned to the side, D3 plan and section at once with three landing heights,
// D4 plan, section and play view of the same moment. Own model: gap 1.8, run 4.6 units a second, a jump is a parabola 3.7 long and 1.5 high. Our own numbers, not measurements of a commercial game.
// The plan camera is orthographic and draws no shadows, so its picture really does not change when the platform rises. The section camera leaves out the half in front of the cut and shows the cut faces hatched.
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
namespace ClaudeShorts {
  public class Ep10203 : IEpisode {
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static Material L(int c, float s = 0.05f, float m = 0) { return Stage.Lit(Stage.Hex(c), s, m); }
    const int Front = 29, Cut = 30; const float EA = -1.2f, EB = 0.6f, Far = 9f, Dp = 5.6f, Speed = 4.6f, XJ = -1.55f, LJ = 3.7f, HJ = 1.5f, Body = 0.45f, X0 = -5.8f, Sea = -2.3f, High = 2.2f, Mid = 1.1f;
    Transform a, b, sheet, ring; readonly List<Transform> front = new List<Transform>(); readonly List<Vector3> home = new List<Vector3>(); YamCat cat; Camera low, eye; LineRenderer arc; readonly Transform[] star = new Transform[6], drop = new Transform[10], wave = new Transform[3]; Material sheetM;

    static void Layer(Transform t, int l) { foreach (var r in t.GetComponentsInChildren<Transform>()) r.gameObject.layer = l; }
    void Tree(Transform p, float x, float z, float r, int c) { var g = Stage.Group("tree", p).transform; g.localPosition = V(x, 0, z); Stage.Prim(PrimitiveType.Cylinder, V(0, 0.35f, 0), V(0.22f, 0.35f, 0.22f), L(0x8a5a3a), g); Stage.Ball(V(0, 0.7f + r * 0.7f, 0), r, L(c), g); Stage.Ball(V(r * 0.45f, 0.7f + r * 1.15f, -r * 0.3f), r * 0.6f, L(c), g); if (z < 0) { Layer(g, Front); front.Add(g); } }
    void Block(Transform p, float x0, float x1) {
      Material grass = L(0x8fd06a), soil = L(0xb98254), road = L(0xf0d9a2), hatch = new Material(Shader.Find("Universal Render Pipeline/Unlit")); float cx = (x0 + x1) / 2, w = x1 - x0;
      var tex = new Texture2D(64, 64, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Repeat }; for (int i = 0; i < 64; i++) for (int j = 0; j < 64; j++) tex.SetPixel(i, j, ((i + j) % 64) < 11 ? Stage.Hex(0xb2452f) : Stage.Hex(0xe8785c)); tex.Apply(); hatch.SetTexture("_BaseMap", tex); hatch.SetTextureScale("_BaseMap", new Vector2(w * 1.6f, 9 * 1.6f));
      foreach (float s in new[] { 1f, -1f }) { var g = Stage.Group(s > 0 ? "back" : "front", p).transform; Stage.Box(V(cx, -4.6f, s * Dp / 2), V(w, 8.8f, Dp), soil, g); Stage.Box(V(cx, -0.1f, s * Dp / 2), V(w, 0.2f, Dp), grass, g); Stage.Box(V(cx, 0.004f, s * 0.4f), V(w, 0.008f, 0.8f), road, g); if (s < 0) { Layer(g, Front); front.Add(g); } }
      var f = Stage.Box(V(cx, -4.5f, -0.012f), V(w, 9f, 0.02f), hatch, p); f.layer = Cut; var top = Stage.Box(V(cx, -0.07f, -0.03f), V(w, 0.14f, 0.02f), Stage.Flat(Stage.Hex(0x6fbf4d)), p); top.layer = Cut;
    }

    public void Build() {
      RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; a = Stage.Group("A").transform; b = Stage.Group("B").transform; Block(a, -Far, EA); Block(b, EB, Far);
      Tree(a, -4.3f, 2.4f, 0.75f, 0x4fae5a); Tree(a, -3.5f, 4.1f, 0.5f, 0x64bd63); Tree(a, -5.2f, 3.8f, 0.65f, 0x3f9d55); Tree(a, -3.0f, -2.7f, 0.7f, 0x64bd63); Tree(a, -4.7f, -3.9f, 0.7f, 0x4fae5a); Tree(b, 2.2f, 2.8f, 0.7f, 0x4fae5a); Tree(b, 3.9f, 3.7f, 0.75f, 0x64bd63); Tree(b, 4.6f, 1.9f, 0.5f, 0x3f9d55); Tree(b, 1.8f, -3.3f, 0.65f, 0x3f9d55); Tree(b, 3.7f, -2.5f, 0.8f, 0x4fae5a);
      Material sea = L(0x3aa0e6, 0.5f), foam = Stage.Flat(Stage.Hex(0xffffff, 0.9f)); Stage.Box(V((EA + EB) / 2, Sea - 1.6f, Dp / 2), V(EB - EA, 3.2f, Dp), sea); var sf = Stage.Box(V((EA + EB) / 2, Sea - 1.6f, -Dp / 2), V(EB - EA, 3.2f, Dp), sea); sf.layer = Front; front.Add(sf.transform); var se = Stage.Box(V((EA + EB) / 2, Sea - 1.6f, -0.012f), V(EB - EA, 3.2f, 0.02f), Stage.Flat(Stage.Hex(0x57b6f2))); se.layer = Cut;
      for (int i = 0; i < 3; i++) { var g = Stage.Group("wave").transform; for (int j = 0; j < 40; j++) { float q = j * Mathf.PI / 20; var c = Stage.Box(V(Mathf.Cos(q), 0, Mathf.Sin(q)), V(0.10f, 0.02f, 0.19f), foam, g); c.transform.localRotation = Quaternion.Euler(0, -q * Mathf.Rad2Deg, 0); } wave[i] = g; }
      sheetM = Stage.Flat(Stage.Hex(0xffe27a, 0.6f)); sheet = Stage.Box(V(0, 1.2f, -0.05f), V(1, 9.5f, 0.02f), sheetM).transform; cat = new YamCat(); arc = Stage.Line(Stage.Flat(Stage.Hex(0xffffff)), 0.09f); arc.gameObject.layer = Cut; Material gold = Stage.Flat(Stage.Hex(0xffd84d)); for (int i = 0; i < star.Length; i++) star[i] = Stage.Ball(V(0, -50, 0), 0.14f, gold).transform; for (int i = 0; i < drop.Length; i++) drop[i] = Stage.Ball(V(0, -50, 0), 0.13f, Stage.Flat(Stage.Hex(0xbfe6ff))).transform;
      ring = Stage.Group("ring").transform; for (int j = 0; j < 36; j++) { float q = j * Mathf.PI / 18; var c = Stage.Box(V(Mathf.Cos(q) * 0.62f, 0, Mathf.Sin(q) * 0.62f), V(0.13f, 0.03f, 0.13f), gold, ring); c.transform.localRotation = Quaternion.Euler(0, -q * Mathf.Rad2Deg, 0); }
      foreach (var g in front) home.Add(g.localPosition);
      low = Stage.AddCamera(new Rect(0, 0, 1, 442f / 908), Stage.Hex(0xcdeaf7)); low.orthographic = true; low.cullingMask = ~(1 << Front); eye = Stage.AddCamera(new Rect(502f / 984, 0, 482f / 984, 1), Stage.Hex(0xbfe4f6)); eye.cullingMask = ~(1 << Cut); foreach (var c in new[] { Stage.cam, low }) { var d = c.GetComponent<UniversalAdditionalCameraData>(); if (d != null) d.renderShadows = false; }
    }

    static float Land(float h) { return h > HJ ? 9 : 0.5f + 0.5f * Mathf.Sqrt(1 - h / HJ); }
    // the same run and jump for every height: returns the feet, and what is happening
    Vector2 Go(float t, float h, out string st, out float since) {
      float tr = (XJ - X0) / Speed, tj = LJ / Speed; since = 0; if (t < tr) { st = "run"; return new Vector2(X0 + Speed * Mathf.Max(0, t), 0); }
      float s = (t - tr) / tj, sb = (EB - Body - XJ) / LJ, yb = 4 * HJ * sb * (1 - sb); bool hits = h > yb;
      if (hits && s >= sb) { since = t - tr - sb * tj; st = since < 0.12f ? "bonk" : "fall"; float q = Mathf.Max(0, since - 0.12f), x = EB - Body - Mathf.Min(0.35f, since * 0.9f), y = yb - 4.9f * 1.9f * q * q; if (y < Sea - 0.62f) { y = Sea - 0.62f + 0.06f * Mathf.Sin(t * 5); st = "swim"; since = q - Mathf.Sqrt((yb - Sea) / 9.31f); } return new Vector2(x, y); }
      float sl = Land(h); if (!hits && s >= sl) { since = t - tr - sl * tj; st = since < 0.12f ? "land" : "walk"; float x = XJ + LJ * sl + Mathf.Min(1.5f, since * 2.6f); if (since > 0.6f) st = "stand"; return new Vector2(x, h); }
      since = s; st = "jump"; return new Vector2(XJ + LJ * s, 4 * HJ * s * (1 - s));
    }
    void Pose(float t, float h, float clock, out string st, out float since) {
      var p = Go(t, h, out st, out since); cat.Eyes(true); float yaw = 0; if (st == "run" || st == "walk") cat.Run((X0 + p.x) * 0.42f, clock); else if (st == "jump") cat.Jump(since, clock); else if (st == "bonk") cat.Tumble(18, clock); else if (st == "fall") cat.Tumble(18 + 260 * since, clock); else { cat.Stand(clock); if (st == "stand") cat.Reach(1, clock); }
      cat.root.position = V(p.x, p.y, 0); cat.root.rotation = Quaternion.Euler(0, yaw, 0); for (int i = 0; i < star.Length; i++) { float q = i * 1.05f, r = 0.35f + since * 3.2f; star[i].position = (st == "bonk" || st == "fall") && since < 0.45f ? V(p.x + 0.2f - Mathf.Abs(Mathf.Cos(q)) * r * 0.8f, 1.9f + Mathf.Sin(q) * r * 0.6f, Mathf.Sin(q * 1.3f) * r) : V(0, -50, 0); }
      for (int i = 0; i < drop.Length; i++) { float q = i * 0.63f, r = since * 1.6f; drop[i].position = st == "swim" && since < 0.55f ? V(p.x + Mathf.Cos(q) * r * 0.7f, Sea + 3.2f * since - 7.5f * since * since, Mathf.Sin(q) * r) : V(0, -50, 0); } for (int i = 0; i < 3; i++) { float w = Mathf.Repeat(since * 0.8f + i / 3f, 1); bool on = st == "swim"; wave[i].position = on ? V(p.x, Sea + 0.03f, 0) : V(0, -50, 0); wave[i].localScale = V(1, 1, 1) * (0.3f + 0.62f * w); wave[i].localScale = V(Mathf.Min(0.85f, 0.3f + 0.62f * w), 1, 0.3f + 1.2f * w); }
    }
    void Arc(float h, float k) { var p = new List<Vector3>(); float sb = (EB - Body - XJ) / LJ, yb = 4 * HJ * sb * (1 - sb), end = h > yb ? sb : Land(h); for (int i = 0; i <= 40; i++) { float s = end * k * i / 40f; p.Add(V(XJ + LJ * s, 4 * HJ * s * (1 - s) + 0.02f, -0.3f)); } Stage.SetLine(arc, p); }

    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = "", st = "", say = ""; float D = s.frames / 60f, dt = 1f / 60, k2 = s.P("k2", 0.55f) * D, since = 0; System.Func<float, bool> hit = at => f > 0 && t >= at && t - dt < at; int k0 = n[1] - '0'; float tr = (XJ - X0) / Speed, tb = (EB - Body - XJ) / Speed;
      Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.4f; Stage.sun.transform.rotation = Quaternion.Euler(58, 28, 0); Stage.sun.color = Stage.Hex(0xfff4e2); Stage.sun.intensity = 1.0f; RenderSettings.ambientLight = Stage.Hex(0xa9b4bd); Stage.cam.backgroundColor = Stage.Hex(0xcdeaf7); Stage.cam.rect = new Rect(0, 0, 1, 1); Stage.cam.cullingMask = k0 == 2 ? ~0 : ~(1 << Cut); low.enabled = k0 >= 3; eye.enabled = k0 == 4;
      a.position = Vector3.zero; b.position = V(0, High, 0); sheet.gameObject.SetActive(false); ring.position = V(0, -50, 0); arc.positionCount = 0; for (int i = 0; i < front.Count; i++) { front[i].localPosition = home[i]; front[i].gameObject.SetActive(true); } System.Action top = () => Stage.Ortho(V(0, 20, 0), V(0, 0, 0), 4.98f, Vector3.forward);
      if (k0 == 1) {
        top(); float go = 4.87f, w0 = Mathf.Clamp01(t / 1.1f); if (t < go) { float x = Mathf.Lerp(-4.9f, -2.35f, w0); if (w0 < 1) cat.Run(x * 0.42f, t); else cat.Stand(t); cat.root.position = V(x, 0, 0); cat.root.rotation = Quaternion.identity; if (w0 >= 1) cat.head.localRotation = Quaternion.Euler(0, Mathf.Sin((t - 1.1f) * 2.6f) * 22, 0); say = t < 1.2f ? "walk" : "near"; foreach (var q in star) q.position = V(0, -50, 0); foreach (var q in drop) q.position = V(0, -50, 0); foreach (var q in wave) q.position = V(0, -50, 0); }
        else { float back = (XJ + 2.35f) / Speed; Pose(tr - back + (t - go), High, t, out st, out since); say = st; if (st == "swim") cat.head.localRotation = Quaternion.Euler(0, 0, 62); if (hit(go + back)) snd = "whoosh"; if (hit(go + back + tb)) snd = "hit"; if (st == "swim" && since < dt) snd = "drum"; }
      }
      if (k0 == 2) {
        float k = Stage.Ease(Stage.Seg(t, 0.1f, 1.3f)), an = k * 90 * Mathf.Deg2Rad; Vector3 dir = V(0, -Mathf.Cos(an), Mathf.Sin(an)), up = V(0, Mathf.Sin(an), Mathf.Cos(an)), at = V(0, 1.25f * k, 0); Stage.Ortho(at - dir * 22, at, 4.98f, up); float away = Stage.Ease(Stage.Seg(t, 0.6f, 1.2f)), sweep = Stage.Ease(Stage.Seg(t, 0.12f, 0.55f)); foreach (var g in front) { g.localPosition += V(0, -14 * away, -5 * away); g.gameObject.SetActive(away < 0.99f); }
        sheet.gameObject.SetActive(t > 0.12f && t < 1.3f); sheet.localScale = V(12.4f * sweep, 9.5f, 0.02f); sheet.position = V(-6.2f + 6.2f * sweep, 1.2f, -0.05f); sheetM.SetColor("_Color", Stage.Hex(0xffe27a, 0.45f * (1 - Stage.Seg(t, 0.6f, 1.25f))));
        cat.Stand(t); cat.root.position = V(-2.35f, 0, 0); cat.root.rotation = Quaternion.identity; cat.head.localRotation = Quaternion.Euler(0, 0, 28 * Stage.Ease(Stage.Seg(t, 1.5f, 1.8f))); foreach (var q in star) q.position = V(0, -50, 0); foreach (var q in drop) q.position = V(0, -50, 0); foreach (var q in wave) q.position = V(0, -50, 0);
        if (t > 1.35f) Arc(High, Stage.Ease(Stage.Seg(t, 1.35f, 1.8f))); say = t < 0.6f ? "cut" : t < 1.3f ? "turn" : "side"; if (hit(0.12f)) snd = "whoosh"; if (hit(0.6f)) snd = "soft"; if (hit(1.75f)) snd = "n1";
      }
      if (k0 == 3) {
        Stage.cam.rect = new Rect(0, 466f / 908, 1, 442f / 908); Stage.Ortho(V(0, 20, 0), V(0, 0, 0), 2.43f, Vector3.forward); low.rect = new Rect(0, 0, 1, 442f / 908); low.orthographicSize = 2.43f; low.transform.position = V(0, 0.93f, -20); low.transform.rotation = Quaternion.identity;
        float[] h = { 0, Mid, High }; float per = (D - 0.15f) / 3f; int i = Mathf.Min(2, (int)((t - 0.1f) / per)); if (t < 0.1f) i = 0; float q = t - 0.1f - i * per, was = i == 0 ? 0 : h[i - 1]; float y = Mathf.Lerp(was, h[i], Stage.Ease(q / 0.4f)); b.position = V(0, y, 0); float go = 0.12f; Pose(Mathf.Max(0, q - go), h[i], t, out st, out since); Arc(h[i], Stage.Ease(Stage.Seg(q, go + tr, go + tr + 0.8f))); say = "h" + i; Stage.Txt("st", st); if (i > 0 && hit(0.1f + i * per)) snd = "knock"; if (hit(0.1f + i * per + go + tr)) snd = "whoosh"; if (i < 2 && hit(0.1f + i * per + go + tr + Land(h[i]) * LJ / Speed)) snd = "n" + (4 + i); if (i == 2 && hit(0.1f + i * per + go + tr + tb)) snd = "hit"; Stage.Val("h", y);
      }
      if (k0 == 4) {
        float half = 442f / 2 / 68f; Stage.cam.rect = new Rect(0, 466f / 908, 482f / 984, 442f / 908); Stage.Ortho(V(0.1f, 20, 0), V(0.1f, 0, 0), half, Vector3.forward); low.rect = new Rect(0, 0, 482f / 984, 442f / 908); low.orthographicSize = half; low.transform.position = V(0.1f, 1.35f, -20); low.transform.rotation = Quaternion.identity; b.position = V(0, Mid, 0); float per = D / 2f, q = Mathf.Repeat(t, per); Pose(q + 0.25f, Mid, t, out st, out since); Arc(Mid, 1);
        float cx = cat.root.position.x, cy = Mathf.Lerp(0, Mid, Stage.Ease((cx + 1.2f) / 2.4f)); eye.fieldOfView = 58; eye.transform.position = V(cx - 3.3f, cy + 2.35f, -0.75f); eye.transform.LookAt(V(cx + 2.2f, cy + 0.35f, 0.05f)); ring.position = V(XJ + LJ * Land(Mid), Mid + 0.03f, 0); ring.localScale = Vector3.one * (1 + 0.08f * Mathf.Sin(t * 8)); Stage.Txt("st", st); say = t < 1.7f ? "plan" : t < k2 ? "section" : "play"; float j = tr - 0.25f; if (hit(j) || hit(per + j)) snd = "whoosh"; if (hit(j + Land(Mid) * LJ / Speed) || hit(per + j + Land(Mid) * LJ / Speed)) snd = "n5"; Stage.Mark("ring", ring.position, eye);
      }
      Stage.Mark("ea", V(EA, 0, 1.55f)); Stage.Mark("eb", V(EB, 0, 1.55f)); Stage.Mark("cat", cat.root.position + V(0, 0.7f, 0)); Stage.Mark("ca", V(EA, 0, 0)); Stage.Mark("cb", V(EB, b.position.y, 0)); Stage.Mark("c0", V(EB, 0, 0)); Stage.Mark("pk", V(-1.75f, 2.25f, 0)); Stage.Mark("ho", V(EB - 0.12f, 1.75f, 0)); if (k0 >= 3) { Stage.Mark("sa", V(EA, 0, 0), low); Stage.Mark("sb", V(EB, b.position.y, 0), low); Stage.Mark("scat", cat.root.position + V(0, 1.5f, 0), low); }
      Stage.Txt("snd", snd); Stage.Txt("say", say);
    }
  }
}
