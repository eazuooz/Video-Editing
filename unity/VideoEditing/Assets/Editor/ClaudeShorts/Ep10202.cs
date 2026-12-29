// 10202 (level design 02.02) - Line weight: one floor plan, every line stays in its place in every scene, only thickness and strength change.
// D1 all lines equal (find the way out), D2 only the walls get thick, D3 the same corner as a plan (top) and as a built room (bottom) whose walls never change,
// D4 the order wall / furniture / dimension, D5 the cat walks through the breaks in the thick lines while the walls rise from the same data.
// The plan is our own model in metres; walls are 0.2 thick in the room, the drawn line is only a line. Dimension numbers come from the same data.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep10202 : IEpisode {
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static Material L(int c, float s = 0.05f, float m = 0) { return Stage.Lit(Stage.Hex(c), s, m); }
    const int Draw = 28, House = 29; const float Even = 0.05f, Thick = 0.2f, Tall = 1.5f;
    class Ln { public Transform t; public Vector3 a, b; public int g; }
    readonly List<Ln> lines = new List<Ln>(); readonly Material[] ink = new Material[4]; readonly List<Transform> wall = new List<Transform>(), stuff = new List<Transform>(); readonly List<float> stuffH = new List<float>();
    GameObject ends; Transform draw, house, floor; YamCat cat; Camera low; LineRenderer path; Transform[] conf = new Transform[26]; Vector3[] way;

    static readonly float[][] Walls = { new[] { -4.5f, 3.3f, 4.5f, 3.3f }, new[] { -4.5f, -3.3f, -4.5f, 3.3f }, new[] { 4.5f, -3.3f, 4.5f, 3.3f }, new[] { -4.5f, -3.3f, 2.2f, -3.3f }, new[] { 3.3f, -3.3f, 4.5f, -3.3f },
      new[] { -0.9f, 3.3f, -0.9f, 1.15f }, new[] { -0.9f, 0.1f, -0.9f, -0.4f }, new[] { -4.5f, -0.4f, -0.9f, -0.4f }, new[] { 1.5f, 3.3f, 1.5f, 0.9f }, new[] { 1.5f, 0.9f, 1.9f, 0.9f }, new[] { 2.95f, 0.9f, 4.5f, 0.9f } };

    void Seg2(int g, float ax, float az, float bx, float bz) { var t = Stage.Box(Vector3.zero, Vector3.one, ink[g], draw).transform; lines.Add(new Ln { t = t, a = V(ax, 0, az), b = V(bx, 0, bz), g = g }); }
    void Rect4(float x0, float z0, float x1, float z1) { Seg2(2, x0, z0, x1, z0); Seg2(2, x1, z0, x1, z1); Seg2(2, x1, z1, x0, z1); Seg2(2, x0, z1, x0, z0); }
    void Ring(float x, float z, float r, int n = 28, float from = 0, float to = 360, int g = 2) { for (int i = 0; i < n; i++) { float a = Mathf.Deg2Rad * Mathf.Lerp(from, to, i / (float)n), b = Mathf.Deg2Rad * Mathf.Lerp(from, to, (i + 1f) / n); Seg2(g, x + Mathf.Cos(a) * r, z + Mathf.Sin(a) * r, x + Mathf.Cos(b) * r, z + Mathf.Sin(b) * r); } }
    void Item(float x0, float z0, float x1, float z1, float h, int c, float y = 0) { var g = Stage.Group("item", house).transform; g.localPosition = V((x0 + x1) / 2, y, (z0 + z1) / 2); Stage.Box(V(0, h / 2, 0), V(x1 - x0, h, z1 - z0), L(c, 0.15f), g); stuff.Add(g); }
    void Drum(float x, float z, float r, float h, int c, float y = 0) { var g = Stage.Group("item", house).transform; g.localPosition = V(x, y, z); Stage.Prim(PrimitiveType.Cylinder, V(0, h / 2, 0), V(2 * r, h / 2, 2 * r), L(c, 0.15f), g); stuff.Add(g); }
    static void Layer(Transform t, int l) { foreach (var r in t.GetComponentsInChildren<Transform>()) r.gameObject.layer = l; }

    public void Build() {
      RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; draw = Stage.Group("draw").transform; house = Stage.Group("house").transform; for (int i = 0; i < 4; i++) { ink[i] = Stage.Flat(Color.white); ink[i].renderQueue = 2004 - i; }
      Stage.Box(V(0, -0.1f, 0), V(60, 0.2f, 60), L(0x1c3f73, 0f)); foreach (var w in Walls) Seg2(0, w[0], w[1], w[2], w[3]);
      // doors: leaf and swing
      Seg2(1, -0.9f, 1.15f, -1.95f, 1.15f); Ring(-0.9f, 1.15f, 1.05f, 14, 180, 270, 1); Seg2(1, 1.9f, 0.9f, 1.9f, 1.95f); Ring(1.9f, 0.9f, 1.05f, 14, 0, 90, 1); Seg2(1, 2.2f, -3.3f, 2.2f, -2.2f); Ring(2.2f, -3.3f, 1.1f, 14, 0, 90, 1);
      // bedroom
      Rect4(-4.25f, 1.55f, -2.75f, 3.1f); Rect4(-4.15f, 2.55f, -3.55f, 3.0f); Rect4(-3.45f, 2.55f, -2.85f, 3.0f); Seg2(2, -4.25f, 2.35f, -2.75f, 2.35f); Rect4(-2.6f, 2.65f, -1.15f, 3.1f); Seg2(2, -1.875f, 2.65f, -1.875f, 3.1f); Rect4(-4.25f, -0.15f, -3.65f, 1.1f); Ring(-3.25f, 0.5f, 0.24f, 20);
      Item(-4.25f, 1.55f, -2.75f, 3.1f, 0.4f, 0x6ea7c9); Item(-4.15f, 2.55f, -3.55f, 3.0f, 0.14f, 0xffffff, 0.4f); Item(-3.45f, 2.55f, -2.85f, 3.0f, 0.14f, 0xffffff, 0.4f); Item(-2.6f, 2.65f, -1.15f, 3.1f, 1.2f, 0xb9805a); Item(-4.25f, -0.15f, -3.65f, 1.1f, 0.6f, 0xc79a6b); Drum(-3.25f, 0.5f, 0.24f, 0.36f, 0xe0705c);
      // kitchen
      Rect4(-4.25f, -3.1f, -3.65f, -0.65f); Rect4(-4.15f, -1.6f, -3.75f, -0.95f); Ring(-4.08f, -2.75f, 0.1f, 14); Ring(-3.82f, -2.75f, 0.1f, 14); Ring(-4.08f, -2.45f, 0.1f, 14); Ring(-3.82f, -2.45f, 0.1f, 14); Rect4(-2.75f, -2.35f, -1.25f, -1.45f); foreach (float x in new[] { -2.4f, -1.6f }) { Rect4(x - 0.18f, -2.8f, x + 0.18f, -2.45f); Rect4(x - 0.18f, -1.35f, x + 0.18f, -1.0f); Item(x - 0.18f, -2.8f, x + 0.18f, -2.45f, 0.36f, 0xe0705c); Item(x - 0.18f, -1.35f, x + 0.18f, -1.0f, 0.36f, 0xe0705c); }
      Item(-4.25f, -3.1f, -3.65f, -0.65f, 0.7f, 0xdfe6ea); Item(-2.75f, -2.35f, -1.25f, -1.45f, 0.6f, 0xc79a6b);
      // hall, living room, study
      Ring(0.3f, 2.3f, 0.5f, 30); foreach (var p in new[] { V(0.3f, 0, 3.0f), V(0.3f, 0, 1.6f), V(-0.4f, 0, 2.3f), V(1.0f, 0, 2.3f) }) { Ring(p.x, p.z, 0.17f, 16); Drum(p.x, p.z, 0.17f, 0.36f, 0xe0705c); } Drum(0.3f, 2.3f, 0.5f, 0.6f, 0xc79a6b);
      Rect4(-0.55f, -3.0f, 1.45f, -1.55f); Rect4(-0.4f, -2.85f, 1.3f, -1.7f); Rect4(0.05f, -2.5f, 0.85f, -2.05f); Item(-0.55f, -3.0f, 1.45f, -1.55f, 0.03f, 0xe9c46a); Item(0.05f, -2.5f, 0.85f, -2.05f, 0.34f, 0x8a5f42); Rect4(3.65f, -2.6f, 4.25f, -0.4f); Seg2(2, 3.65f, -1.5f, 4.25f, -1.5f); Seg2(2, 4.05f, -2.6f, 4.05f, -0.4f); Item(3.65f, -2.6f, 4.25f, -0.4f, 0.36f, 0x4f9d8c); Item(4.05f, -2.6f, 4.25f, -0.4f, 0.4f, 0x4f9d8c, 0.36f);
      Rect4(3.65f, 1.15f, 4.25f, 2.5f); Ring(3.3f, 1.8f, 0.22f, 20); Rect4(1.75f, 2.75f, 4.25f, 3.1f); for (int i = 1; i < 6; i++) Seg2(2, 1.75f + i * 0.4166f, 2.75f, 1.75f + i * 0.4166f, 3.1f); Item(3.65f, 1.15f, 4.25f, 2.5f, 0.6f, 0xc79a6b); Drum(3.3f, 1.8f, 0.22f, 0.36f, 0xe0705c); Item(1.75f, 2.75f, 4.25f, 3.1f, 1.25f, 0xb9805a);
      // dimension lines, outside and across the rooms
      System.Action<float, float[]> hor = (z, xs) => { Seg2(3, xs[0] - 0.15f, z, xs[xs.Length - 1] + 0.15f, z); foreach (float x in xs) Seg2(3, x - 0.1f, z - 0.1f, x + 0.1f, z + 0.1f); }, ver = (x, zs) => { Seg2(3, x, zs[0] - 0.15f, x, zs[zs.Length - 1] + 0.15f); foreach (float z in zs) Seg2(3, x - 0.1f, z - 0.1f, x + 0.1f, z + 0.1f); };
      hor(3.85f, new[] { -4.5f, -0.9f, 1.5f, 4.5f }); foreach (float x in new[] { -4.5f, -0.9f, 1.5f, 4.5f }) Seg2(3, x, 3.5f, x, 4.0f); ver(5.05f, new[] { -3.3f, 0.9f, 3.3f }); foreach (float z in new[] { -3.3f, 0.9f, 3.3f }) Seg2(3, 4.7f, z, 5.2f, z); ver(-5.05f, new[] { -3.3f, -0.4f, 3.3f }); foreach (float z in new[] { -3.3f, -0.4f, 3.3f }) Seg2(3, -5.2f, z, -4.7f, z); hor(-3.85f, new[] { -4.5f, 4.5f }); hor(-0.75f, new[] { -0.9f, 4.5f }); ver(-2.15f, new[] { -0.4f, 3.3f }); ver(1.75f, new[] { -3.3f, 0.9f });
      Material paint = L(0xf1ead9), cut = L(0xf7b65a); foreach (var w in Walls) { var g = Stage.Group("wall", house).transform; Vector3 a = V(w[0], 0, w[1]), b = V(w[2], 0, w[3]); g.localPosition = (a + b) / 2; bool alongX = Mathf.Abs(a.x - b.x) > 0.01f; float len = (b - a).magnitude + Thick; Vector3 s = alongX ? V(len, 1, Thick) : V(Thick, 1, len); Stage.Box(V(0, 0.5f, 0), s, paint, g); wall.Add(g); }
      ends = Stage.Group("ends", house); foreach (float x in new[] { 2.12f, 3.38f }) Stage.Box(V(x, Tall / 2, -3.3f), V(0.38f, Tall + 0.012f, Thick + 0.012f), cut, ends.transform);
      floor = Stage.Box(V(0, 0.01f, 0), V(9.1f, 0.02f, 6.7f), L(0xd9b48a), house).transform; for (int i = 0; i < 15; i++) Stage.Box(V(0, 0.022f, -3.2f + i * 0.45f), V(9.1f, 0.004f, 0.02f), L(0xbf976b), floor.parent).transform.SetParent(floor, true);
      cat = new YamCat(); path = Stage.Line(Stage.Flat(Stage.Hex(0xf2c265)), 0.13f); path.alignment = LineAlignment.TransformZ; path.transform.rotation = Quaternion.Euler(90, 0, 0); path.sharedMaterial.renderQueue = 2006; int[] cc = { 0xffd166, 0xef476f, 0x06d6a0, 0x4cc9f0 }; for (int i = 0; i < conf.Length; i++) conf[i] = Stage.Box(V(0, -50, 0), V(0.16f, 0.03f, 0.1f), L(cc[i % 4])).transform;
      var pts = new List<Vector3>(); Vector3[] key = { V(-2.2f, 0, 0.62f), V(-0.9f, 0, 0.62f), V(0.45f, 0, 0.35f), V(1.75f, 0, -0.95f), V(2.75f, 0, -2.0f), V(2.75f, 0, -3.3f), V(2.75f, 0, -4.35f) }; for (int i = 0; i < key.Length - 1; i++) { Vector3 p0 = key[Mathf.Max(0, i - 1)], p1 = key[i], p2 = key[i + 1], p3 = key[Mathf.Min(key.Length - 1, i + 2)]; for (int j = 0; j < 16; j++) { float u = j / 16f; pts.Add(0.5f * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u * u * u)); } } pts.Add(key[key.Length - 1]); way = pts.ToArray();
      Layer(draw, Draw); Layer(house, House); low = Stage.AddCamera(new Rect(0, 0, 1, 442f / 908), Stage.Hex(0x16305a)); low.cullingMask = ~(1 << Draw); low.fieldOfView = 27;
    }

    Vector3 On(float u, out Vector3 dir) { float n = way.Length - 1, x = Mathf.Clamp01(u) * n; int i = Mathf.Min((int)x, way.Length - 2); dir = (way[i + 1] - way[i]).normalized; return Vector3.Lerp(way[i], way[i + 1], x - i); }
    float ink0 = 9; void Weight(int g, float w, Color c) { ink[g].SetColor("_Color", c); for (int i = 0; i < lines.Count; i++) { var l = lines[i]; if (l.g != g) continue; float a0 = 0.6f * i / lines.Count, p = Stage.Ease(Stage.Seg(ink0, a0, a0 + 0.22f)); l.t.gameObject.SetActive(p > 0.001f); var d = (l.b - l.a) * p; float len = d.magnitude; l.t.localPosition = l.a + d / 2 + V(0, 0.030f - g * 0.006f, 0); var e = l.b - l.a; l.t.localRotation = Quaternion.Euler(0, -Mathf.Atan2(e.z, e.x) * Mathf.Rad2Deg, 0); l.t.localScale = V(len + w, 0.002f, w); } }
    void Rise(float k, float h) { foreach (var w in wall) { w.gameObject.SetActive(k > 0.01f); w.localScale = V(1, Mathf.Max(0.01f, h * k), 1); } foreach (var i in stuff) { i.gameObject.SetActive(k > 0.01f); i.localScale = V(1, Mathf.Max(0.01f, k), 1); } }
    void Lie(Vector3 p, float lean, float yaw, float size) { cat.root.position = p + V(0, 0.42f * lean / 75f, 0); cat.root.rotation = Quaternion.AngleAxis(lean, Vector3.right) * Quaternion.Euler(0, yaw, 0); cat.root.localScale = Vector3.one * size; }

    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = "", say = ""; float D = s.frames / 60f, dt = 1f / 60, k2 = s.P("k2", 0.5f) * D; System.Func<float, bool> hit = at => f > 0 && t >= at && t - dt < at; int k0 = n[1] - '0'; low.enabled = k0 == 3; floor.gameObject.SetActive(k0 == 3); ends.SetActive(k0 == 3); Layer(cat.root, k0 == 3 ? House : 0); path.positionCount = 0; foreach (var c in conf) c.position = V(0, -50, 0);
      Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.45f; Stage.sun.transform.rotation = Quaternion.Euler(52, 34, 0); Stage.sun.color = Stage.Hex(0xfff4e2); Stage.sun.intensity = 0.95f; RenderSettings.ambientLight = Stage.Hex(0x9aa6bd); Stage.cam.rect = new Rect(0, 0, 1, 1); Stage.cam.backgroundColor = Stage.Hex(0x16305a); Stage.cam.cullingMask = k0 == 3 ? ~(1 << House) : ~0;
      Color white = Stage.Hex(0xf4f8ff), soft = Stage.Hex(0xb3c8e6), faint = Stage.Hex(0x5f7fae); Vector3 at = V(0, 0, -0.2f), top = V(0, 25.2f, -0.45f), home = V(-1.75f, 0, 0.62f);
      Stage.Look(top, at, 24); cat.Stand(t); cat.Eyes(true); Rise(0, 1); Lie(home + V(0, 0, -0.62f), 75, 90, 1.15f); float w0 = Even, w1 = Even, w2 = Even, w3 = Even; Color c1 = white, c2 = white, c3 = white;
      if (k0 == 1) {
        say = t < k2 ? "find" : "same"; cat.head.localRotation = Quaternion.Euler(0, Mathf.Sin(t * 3.2f) * 26, 0); if (hit(k2)) snd = "soft"; if (hit(2.72f)) snd = "n4"; if (hit(3.57f)) snd = "n2"; if (hit(4.33f)) snd = "n0";
      }
      if (k0 == 2) {
        float g = Stage.Ease((t - 0.25f) / 1.25f), k = 2.42f; w0 = Mathf.Lerp(Even, 0.30f, g); say = t < k ? "grow" : "there"; if (hit(0.25f)) snd = "whoosh"; if (hit(k)) snd = "n6"; if (t >= k) cat.Reach(Mathf.Clamp01((t - k) / 0.2f), t);
      }
      if (k0 == 3) {
        Stage.cam.rect = new Rect(0, 466f / 908, 1, 442f / 908); Stage.Look(V(1.75f, 9.4f, -2.25f), V(1.75f, 0, -2.1f), 24); float g = Stage.Ease((t - 0.35f) / 0.65f); if (t > 2.3f) g = 1 - Stage.Ease((t - 2.3f) / 0.28f); if (t > 2.85f) g = Stage.Ease((t - 2.85f) / 0.35f); w0 = Mathf.Lerp(Even, 0.30f, g); Rise(1, Tall); cat.Stand(t); Lie(V(1.25f, 0, -4.05f), 0, 78, 1.05f); if (t > 0.5f && t < 2.3f) cat.Reach(1, t); cat.head.localRotation = Quaternion.Euler(0, Mathf.Sin(t * 2.4f) * 18, 0);
        low.transform.position = V(4.3f, 5.9f, -8.9f); low.transform.LookAt(V(1.95f, 0.75f, -2.75f)); say = t < 2.3f ? "build" : "ink"; Stage.Val("g", g); if (hit(0.35f) || hit(2.85f)) snd = "whoosh";
      }
      if (k0 == 4) {
        float a = 0.99f, b = 2.14f, g2 = Stage.Ease((t - a) / 0.35f), g3 = Stage.Ease((t - b) / 0.35f), p = t < a ? Mathf.Sin(Mathf.Clamp01(t / 0.45f) * Mathf.PI) : 0; w0 = 0.30f + 0.10f * p; w1 = Mathf.Lerp(Even, 0.045f, g2); w2 = Mathf.Lerp(Even, 0.034f, g2); w3 = Mathf.Lerp(Even, 0.022f, g3); c1 = Color.Lerp(white, soft, g2 * 0.6f); c2 = Color.Lerp(white, soft, g2); c3 = Color.Lerp(white, faint, g3); say = t < a ? "wall" : t < b ? "item" : "size"; if (hit(0.05f)) snd = "n2"; if (hit(a)) snd = "n4"; if (hit(b)) snd = "n5";
      }
      if (k0 == 5) {
        w0 = 0.30f; w1 = 0.045f; w2 = 0.034f; w3 = 0.022f; c1 = Color.Lerp(white, soft, 0.6f); c2 = soft; c3 = faint; float grow = Stage.Ease(Stage.Seg(t, 0.3f, 1.15f)), run = Stage.Seg(t, 0.9f, D - 0.75f), trace = Stage.Ease(Stage.Seg(t, 0.05f, 0.8f)); Rise(grow, 1.1f);
        Stage.Look(Vector3.Lerp(top, V(0.6f, 14.5f, -12.2f), grow), Vector3.Lerp(at, V(0.1f, 0.2f, -0.95f), grow), Mathf.Lerp(24, 31.5f, grow)); int cnt = Mathf.RoundToInt(trace * (way.Length - 1)) + 1; path.positionCount = cnt; for (int i = 0; i < cnt; i++) path.SetPosition(i, way[i] + V(0, 0.06f, 0));
        float lean = 75 * (1 - Stage.Ease(Stage.Seg(t, 0.4f, 0.9f))); if (run <= 0) { cat.Stand(t); Lie(Vector3.Lerp(home + V(0, 0, -0.62f), way[0], Stage.Seg(t, 0.4f, 0.9f)), lean, Mathf.Lerp(90, 0, 1 - lean / 75), 1.15f); }
        else if (run < 1) { Vector3 d; var q = On(run, out d); cat.Run(run * 11f, t); Lie(q, 0, Mathf.Atan2(-d.z, d.x) * Mathf.Rad2Deg, 1.15f); if (Mathf.FloorToInt(run * 11f) != Mathf.FloorToInt((t - dt - 0.9f) / (D - 1.65f) * 11f)) snd = "soft"; }
        else { float e = t - (D - 0.75f); cat.Stand(t); cat.Reach(1, t); Lie(way[way.Length - 1] + V(0, Mathf.Abs(Mathf.Sin(e / 0.36f * Mathf.PI)) * 0.55f, 0), 0, Mathf.Lerp(90, 78, e), 1.25f); for (int i = 0; i < conf.Length; i++) { float a = i * 2.399f, r = 0.6f + (i % 5) * 0.35f, y = 0.8f + 4.2f * e - 4.6f * e * e + (i % 3) * 0.3f; conf[i].position = way[way.Length - 1] + V(Mathf.Cos(a) * r * (0.5f + e), y, Mathf.Sin(a) * r * 0.6f); conf[i].rotation = Quaternion.Euler(i * 40 + t * 300, i * 70, t * 200); } }
        if (hit(0.35f)) snd = "whoosh"; if (hit(D - 0.75f)) snd = "n7"; say = t < 0.9f ? "trace" : run < 1 ? "walk" : "out"; Stage.Mark("cat", cat.root.position + V(0, 1.7f, 0));
      }
      ink0 = k0 == 1 ? t : 9; Weight(0, w0, white); Weight(1, w1, c1); Weight(2, w2, c2); Weight(3, w3, c3);
      Stage.Mark("exit", V(2.75f, 0, -3.3f)); Stage.Mark("out", V(2.75f, 0, -4.2f)); Stage.Mark("iwall", V(4.5f, 0, 0.2f)); Stage.Mark("free", V(2.6f, 0, -1.35f)); Stage.Mark("table", V(-2.0f, 0, -1.45f)); Stage.Mark("head", home + V(0, 0, 1.0f)); Stage.Mark("wl", V(1.5f, 0, 2.0f)); Stage.Mark("fl", V(3.95f, 0, -1.5f)); Stage.Mark("ml", V(5.05f, 0, -1.2f));
      Stage.Mark("m1", V(-2.7f, 0, 3.85f)); Stage.Mark("m2", V(0.3f, 0, 3.85f)); Stage.Mark("m3", V(3.0f, 0, 3.85f)); Stage.Mark("m4", V(5.05f, 0, -1.2f)); Stage.Mark("m5", V(-5.05f, 0, 1.45f)); Stage.Mark("m6", V(0, 0, -3.85f)); if (k0 == 3) { Stage.Mark("ta", V(2.3f, Tall, -3.4f), low); Stage.Mark("tb", V(2.3f, Tall, -3.2f), low); Stage.Mark("tc", V(3.2f, Tall, -3.4f), low); Stage.Mark("td", V(3.2f, Tall, -3.2f), low); }
      Stage.Txt("snd", snd); Stage.Txt("say", say);
    }
  }
}
