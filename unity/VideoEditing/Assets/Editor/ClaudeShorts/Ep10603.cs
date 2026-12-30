// 10603 (level design 06.03) - One castle hall, one wall and one cat; only the candle is lit or not. In the dark the cat disappears from the guard. With the candle lit a horned giant grows on the wall before anybody can be seen.
// The shadows are the real projection from the flame onto the wall and the floor (Shade.shader), so the tiny mouse right in front of the candle really does throw the giant.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep10603 : IEpisode {
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static Material L(int c, float s = 0.05f, float m = 0) { return Stage.Lit(Stage.Hex(c), s, m); }
    const float WallZ = 2.92f; static readonly Vector3 Far = V(0, -80, 0); static float Hash(int i) { float v = Mathf.Sin(i * 12.9898f) * 43758.547f; return v - Mathf.Floor(v); }
    YamCat cat; Transform mouse, mHead, mArm, mTail, guard, gEye, gLidA, gLidB, flame, moon; Material floorS, wallS, flameM, haloM, rayM; GameObject halo; readonly List<LineRenderer> ray = new List<LineRenderer>(); readonly List<Transform> tip = new List<Transform>(), ears = new List<Transform>(); readonly List<GameObject> shades = new List<GameObject>(); Light lampL; readonly Dictionary<Mesh, Mesh> wide = new Dictionary<Mesh, Mesh>();

    // copies of every mesh below root, drawn flat on the floor and on the wall
    void Throw(Transform root) {
      foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true)) { Mesh w; if (!wide.TryGetValue(mf.sharedMesh, out w)) { w = Object.Instantiate(mf.sharedMesh); w.bounds = new Bounds(Vector3.zero, Vector3.one * 4000); wide[mf.sharedMesh] = w; }
        foreach (var m in new[] { floorS, wallS }) { var g = Stage.MeshObj(w, m, mf.transform, "shade"); g.transform.localPosition = Vector3.zero; g.transform.localRotation = Quaternion.identity; g.transform.localScale = Vector3.one; var r = g.GetComponent<MeshRenderer>(); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; shades.Add(g); } }
    }
    static Texture2D Glow() { var t = new Texture2D(256, 256, TextureFormat.RGBA32, false); t.wrapMode = TextureWrapMode.Clamp; for (int y = 0; y < 256; y++) for (int x = 0; x < 256; x++) { float a = (x / 255f - 0.58f) * 1.25f, b = y / 255f - 0.12f, d = Mathf.Sqrt(a * a + b * b), k = Mathf.Lerp(1f, 0.62f, Stage.Ease(d / 0.95f)); t.SetPixel(x, y, new Color(k, k * Mathf.Lerp(1, 0.94f, d), k * Mathf.Lerp(1, 0.86f, d), 1)); } t.Apply(); return t; }

    public void Build() {
      RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; Stage.cam.backgroundColor = Stage.Hex(0x141626); var g = Stage.Group("hall").transform;
      floorS = Stage.Shaded("ClaudeShorts/Shade"); wallS = Stage.Shaded("ClaudeShorts/Shade"); foreach (var m in new[] { floorS, wallS }) m.SetColor("_Color", Stage.Hex(0x57507e)); floorS.SetVector("_Plane", new Vector4(0, 1, 0, -0.03f)); wallS.SetVector("_Plane", new Vector4(0, 0, -1, WallZ)); floorS.renderQueue = 2900; wallS.renderQueue = 2901;
      // back wall: one lit sheet with a soft pool of candle light, wooden panels below, a rail and a cornice
      var sheet = new Mesh(); sheet.vertices = new[] { V(-7, 0, 3), V(7, 0, 3), V(7, 9.5f, 3), V(-7, 9.5f, 3) }; sheet.uv = new[] { V2(0, 0), V2(1, 0), V2(1, 1), V2(0, 1) }; sheet.triangles = new[] { 0, 2, 1, 0, 3, 2 }; sheet.RecalculateNormals(); sheet.RecalculateBounds(); var paper = L(0xf3dfb4); paper.SetTexture("_BaseMap", Glow()); Stage.MeshObj(sheet, paper, g, "paper");
      var stripe = L(0xe6cb95); for (int i = 0; i < 12; i++) Stage.Box(V(-6.6f + 1.2f * i, 5.3f, 3.0f), V(0.34f, 8.2f, 0.012f), stripe, g); var wood = L(0x9c6238, 0.2f); var dark = L(0x774626, 0.2f); for (int i = 0; i < 18; i++) Stage.Box(V(-6.8f + 0.8f * i, 0.55f, 2.98f), V(0.76f, 1.1f, 0.05f), i % 2 == 0 ? wood : L(0x935b33, 0.2f), g); Stage.Box(V(0, 1.14f, 2.97f), V(14, 0.12f, 0.08f), dark, g); Stage.Box(V(0, 0.09f, 2.97f), V(14, 0.18f, 0.08f), dark, g);
      // left wall with a round moon window, floor boards and a long carpet
      Stage.Box(V(-6.2f, 4.7f, -2), V(0.3f, 9.4f, 10.2f), L(0xcfae78), g); var plank = new[] { L(0xb07a4a, 0.25f), L(0xa87244, 0.25f), L(0xba8452, 0.25f) }; for (int i = 0; i < 15; i++) for (int j = 0; j < 5; j++) Stage.Box(V(-6.0f + 1.0f * i, -0.1f, 1.8f - 2.6f * j + (i % 2) * 1.1f), V(0.97f, 0.2f, 2.57f), plank[(int)(Hash(i * 7 + j * 13) * 2.99f)], g);
      Stage.Box(V(0.4f, 0.005f, -1.2f), V(3.2f, 0.02f, 7.6f), L(0x9d3b3f), g); foreach (var x in new[] { -1.06f, 1.86f }) Stage.Box(V(x, 0.012f, -1.2f), V(0.12f, 0.02f, 7.6f), L(0xe2b04a), g);
      // the picture that the cat is looking at
      var gold = L(0xe0ac3e, 0.5f, 0.3f); Stage.Box(V(-1.2f, 2.75f, 2.985f), V(1.9f, 1.35f, 0.05f), gold, g); Stage.Box(V(-1.2f, 2.75f, 2.965f), V(1.64f, 1.09f, 0.05f), L(0x7cc4d8), g); var fish = L(0xf08a4b); Flatten(Stage.Ball(V(-1.28f, 2.75f, 2.94f), 0.34f, fish, g), V(0.8f, 0.46f, 0.03f)); var tl = Stage.MeshObj(Stage.Cone(), fish, g, "tail"); tl.transform.localPosition = V(-0.62f, 2.75f, 2.94f); tl.transform.localRotation = Quaternion.Euler(0, 0, 90); tl.transform.localScale = V(0.24f, 0.36f, 0.015f); Flatten(Stage.Ball(V(-1.5f, 2.81f, 2.925f), 0.05f, L(0x1c1a22), g), V(0.09f, 0.09f, 0.02f));
      moon = Stage.Group("window", g).transform; Stage.Prim(PrimitiveType.Cylinder, V(-6.02f, 3.4f, 0.4f), V(2.0f, 0.03f, 2.0f), L(0x6d5334), moon).transform.localRotation = Quaternion.Euler(0, 0, 90); Stage.Prim(PrimitiveType.Cylinder, V(-6.0f, 3.4f, 0.4f), V(1.7f, 0.03f, 1.7f), Stage.Glow(Stage.Hex(0x9fc0ff), 0.45f), moon).transform.localRotation = Quaternion.Euler(0, 0, 90); Stage.Box(V(-5.97f, 3.4f, 0.4f), V(0.06f, 1.75f, 0.1f), L(0x6d5334), moon); Stage.Box(V(-5.97f, 3.4f, 0.4f), V(0.06f, 0.1f, 1.75f), L(0x6d5334), moon);

      cat = new YamCat(null, "cat"); cat.root.localScale = Vector3.one * 1.3f; Mouse(); Guard(); Throw(cat.root); Throw(mouse);
      var c = Stage.Group("candle").transform; c.position = V(1.2f, 0, -5.6f); Stage.Prim(PrimitiveType.Cylinder, V(0, 0.03f, 0), V(0.46f, 0.02f, 0.46f), L(0xc9973a, 0.6f, 0.4f), c); Stage.Prim(PrimitiveType.Cylinder, V(0, 0.13f, 0), V(0.17f, 0.1f, 0.17f), L(0xfff3dc, 0.3f), c); flameM = Stage.Glow(Stage.Hex(0xffc24d), 0.6f); flame = Stage.Ball(V(0, 0.33f, 0), 0.075f, flameM, c).transform; haloM = Stage.Flat(Stage.Hex(0xffd873, 0.2f)); halo = Stage.MeshObj(Stage.Disc(), haloM, c, "halo");
      lampL = new GameObject("candle light").AddComponent<Light>(); lampL.type = LightType.Point; lampL.color = Stage.Hex(0xffc878); lampL.range = 4.5f; lampL.intensity = 1.6f; lampL.transform.position = V(1.5f, 0.9f, -5.7f);
      rayM = Stage.Flat(Stage.Hex(0xffe27a, 0.85f), false); for (int i = 0; i < 3; i++) ray.Add(Stage.Line(rayM, 0.045f, null));
    }
    static Vector2 V2(float x, float y) { return new Vector2(x, y); }
    static void Flatten(GameObject o, Vector3 s) { o.transform.localScale = s; }

    // faces +x like the cat; about 0.95 high with the horns of the toy helmet
    void Mouse() {
      var r = Stage.Group("mouse").transform; mouse = r; var fur = L(0xa9a4bd, 0.15f); var pale = L(0xeee8f2, 0.15f); var pink = L(0xf2a0ab, 0.2f); var ink = L(0x15121a, 0.6f); var iron = L(0x8d97a8, 0.6f, 0.5f); var horn = L(0xfff0cf, 0.3f);
      Flatten(Stage.Ball(V(0, 0.25f, 0), 0.2f, fur, r), V(0.40f, 0.46f, 0.40f)); Flatten(Stage.Ball(V(0.07f, 0.23f, 0), 0.2f, pale, r), V(0.32f, 0.36f, 0.32f)); foreach (var s in new[] { -1, 1 }) Flatten(Stage.Ball(V(0.07f, 0.035f, 0.1f * s), 0.05f, pink, r), V(0.17f, 0.07f, 0.1f));
      var h = Stage.Group("head", r).transform; h.localPosition = V(0.03f, 0.55f, 0); mHead = h; Flatten(Stage.Ball(Vector3.zero, 0.2f, fur, h), V(0.40f, 0.36f, 0.42f)); Flatten(Stage.Ball(V(0.17f, -0.05f, 0), 0.1f, pale, h), V(0.2f, 0.16f, 0.19f)); Stage.Ball(V(0.27f, -0.03f, 0), 0.032f, pink, h);
      foreach (var s in new[] { -1, 1 }) { Stage.Ball(V(0.165f, 0.035f, 0.095f * s), 0.036f, ink, h); Stage.Ball(V(0.193f, 0.05f, 0.088f * s), 0.011f, L(0xffffff, 0.5f), h); var er = Stage.Group("ear", h).transform; er.localPosition = V(-0.03f, 0.07f, 0.17f * s); ears.Add(er); Flatten(Stage.Ball(V(0, 0.06f, 0.12f * s), 0.08f, fur, er), V(0.06f, 0.27f, 0.25f)); Flatten(Stage.Ball(V(0.022f, 0.06f, 0.12f * s), 0.06f, pink, er), V(0.03f, 0.18f, 0.17f));
        for (int i = 0; i < 30; i++) { float q = i / 29f; var a = V(-0.02f, 0.17f, 0.15f * s); var b = V(-0.02f, 0.17f, 0.36f * s); var d = V(-0.02f, 0.46f, 0.31f * s); var p = (1 - q) * (1 - q) * a + 2 * q * (1 - q) * b + q * q * d; var o = Stage.Ball(p, Mathf.Lerp(0.064f, 0.012f, q), horn, h); if (i == 29) tip.Add(o.transform); } }
      Flatten(Stage.Ball(V(-0.02f, 0.13f, 0), 0.2f, iron, h), V(0.42f, 0.27f, 0.43f)); Stage.Prim(PrimitiveType.Cylinder, V(-0.01f, 0.125f, 0), V(0.46f, 0.016f, 0.47f), L(0xc7962f, 0.6f, 0.4f), h); Stage.Ball(V(-0.02f, 0.27f, 0), 0.03f, L(0xc7962f, 0.6f, 0.4f), h);
      var arm = Stage.Group("arm", r).transform; arm.localPosition = V(0.03f, 0.34f, -0.17f); mArm = arm; Stage.Rod(Vector3.zero, Vector3.zero, 0, fur, arm).SetActive(false); var up = Stage.Prim(PrimitiveType.Capsule, V(0.04f, 0.02f, -0.07f), V(0.075f, 0.09f, 0.075f), fur, arm); up.transform.localRotation = Quaternion.Euler(70, 0, 0); Stage.Ball(V(0.05f, 0.04f, -0.15f), 0.042f, pink, arm); var steel = L(0xb9c2cf, 0.7f, 0.5f);
      Stage.Prim(PrimitiveType.Cylinder, V(0.05f, 0.09f, -0.16f), V(0.035f, 0.33f, 0.035f), L(0x8a5a30), arm); Stage.Box(V(0.05f, 0.42f, -0.16f), V(0.035f, 0.035f, 0.23f), steel, arm); foreach (var z in new[] { -0.1f, 0f, 0.1f }) { Stage.Box(V(0.05f, 0.51f, -0.16f + z), V(0.032f, 0.18f, 0.034f), steel, arm); if (z == 0) { var o = Stage.Ball(V(0.05f, 0.6f, -0.16f), 0.018f, steel, arm); tip.Add(o.transform); } }
      var left = Stage.Prim(PrimitiveType.Capsule, V(0.1f, 0.33f, 0.17f), V(0.075f, 0.09f, 0.075f), fur, r); left.transform.localRotation = Quaternion.Euler(-30, 0, 50); var tl = Stage.Group("tail", r).transform; tl.localPosition = V(-0.17f, 0.1f, 0); mTail = tl; for (int i = 0; i < 9; i++) Stage.Ball(V(-0.045f * i, 0.012f * i * i * 0.35f, 0.02f * Mathf.Sin(i)), 0.024f - 0.0015f * i, pink, tl); r.localScale = Vector3.one * 1.05f;
    }
    void Guard() {
      var r = Stage.Group("guard").transform; guard = r; Flatten(Stage.Ball(V(0, 0.8f, 0), 0.8f, L(0x7a55c4, 0.4f), r), V(1.7f, 1.7f, 1.6f)); Flatten(Stage.Ball(V(0, 0.16f, 0), 0.8f, L(0x7a55c4, 0.4f), r), V(2.05f, 0.5f, 1.9f)); gEye = Stage.Group("eye", r).transform; gEye.localPosition = V(0, 0.98f, -0.62f); Stage.Ball(Vector3.zero, 0.33f, Stage.Glow(Stage.Hex(0xdfe6ff), 0.12f), gEye); Stage.Ball(V(0, 0, -0.24f), 0.15f, L(0x1a1530), gEye);
      Stage.Prim(PrimitiveType.Cylinder, V(0, 1.68f, 0), V(0.95f, 0.13f, 0.95f), L(0x3b4a86, 0.2f), r); Stage.Prim(PrimitiveType.Cylinder, V(0, 1.55f, -0.1f), V(1.12f, 0.03f, 1.12f), L(0x25305c, 0.3f), r); Stage.Ball(V(0, 1.7f, -0.47f), 0.09f, L(0xe7bd4a, 0.6f, 0.4f), r);
    }
    static Vector3 OnWall(Vector3 lamp, Vector3 p) { float s = (WallZ - lamp.z) / Mathf.Max(0.05f, p.z - lamp.z); return lamp + s * (p - lamp); }
    static float Yaw(Vector3 d) { return Mathf.Atan2(-d.z, d.x) * Mathf.Rad2Deg; }

    public void Frame(Shot sh, int f, float u, float t) {
      string snd = ""; bool night = sh.name == "D1"; float D = sh.frames / 60f, dt = 1f / 60; System.Func<float, bool> hit = at => f > 0 && t >= at && t - dt < at; System.Func<string, float, float> P = (id, d) => sh.P(id, d) * D; System.Func<float, float, float> E = (x, y) => Stage.Ease(Stage.Seg(t, x, y));
      Stage.sun.shadows = LightShadows.None; var home = V(-1.2f, 0, 0.1f); cat.root.localPosition = home; float turn = 0; foreach (var o in shades) o.SetActive(!night); flame.gameObject.SetActive(!night); halo.SetActive(!night); lampL.enabled = !night; mouse.localPosition = Far; guard.localPosition = Far; foreach (var r in ray) r.positionCount = 0;
      var from = V(0.15f, 2.35f, -4.3f); var at = V(0.15f, 2.2f, 2.0f); float fov = 58;
      if (night) {
        // the same hall without the candle: only a little moonlight
        Stage.sun.transform.rotation = Quaternion.LookRotation(V(0.8f, -0.45f, 0.35f)); Stage.sun.color = Stage.Hex(0x8fb0ff); Stage.sun.intensity = 0.2f; RenderSettings.ambientLight = Stage.Hex(0x23294a); Stage.cam.backgroundColor = Stage.Hex(0x0a0c18);
        float inn = P("inn", 0.10f), outt = P("out", 0.72f), shut = Mathf.Lerp(inn, outt, 0.30f), open = P("open", 0.76f); float q = Stage.Seg(t, inn, outt), stop = Stage.Ease(Stage.Seg(q, 0, 0.42f)) * 0.5f + Stage.Ease(Stage.Seg(q, 0.58f, 1)) * 0.5f; float gx = Mathf.Lerp(6.2f, -8.0f, stop);
        guard.localPosition = V(gx, 0.05f * Mathf.Abs(Mathf.Sin(t * 9)), 1.8f); guard.localScale = V(1.45f, 1.45f + 0.07f * Mathf.Sin(t * 9), 1.3f); float peek = Mathf.Sin(Stage.Seg(q, 0.36f, 0.66f) * Mathf.PI * 2); guard.localRotation = Quaternion.Euler(0, 26 * peek, 0); gEye.localRotation = Quaternion.Euler(0, 40 * peek, 0);
        cat.root.localPosition = home; cat.root.localRotation = Quaternion.Euler(0, 78, 0); cat.Sit(t * 0.3f + 0.5f); bool closed = t > shut && t < open; cat.Eyes(!closed); if (closed) cat.root.localPosition += V(0.012f * Mathf.Sin(t * 60), 0, 0);
        if (hit(inn)) snd = "soft"; if (hit(shut)) snd = "psst"; if (hit(open)) snd = "n4"; Stage.Val("shut", shut); Stage.Val("open", open); Stage.Val("gx", gx);
      } else {
        float k2 = P("k2", 0.32f), k3 = P("k3", 0.62f), rise = P("rise", 0.07f), seen = P("seen", 0.20f), fork = k2 + 0.35f, go = k3 - 0.05f, there = go + 1.0f, face = there - 0.35f;
        var lamp = V(1.2f + 0.012f * Mathf.Sin(t * 11), 0.33f + 0.006f * Mathf.Sin(t * 17 + 1), -5.6f); floorS.SetVector("_Lamp", lamp); wallS.SetVector("_Lamp", lamp); flame.localScale = V(0.15f, 0.25f + 0.03f * Mathf.Sin(t * 19), 0.15f); flame.localRotation = Quaternion.Euler(0, 0, 6 * Mathf.Sin(t * 7));
        float on = E(0, 0.18f); Stage.sun.transform.rotation = Quaternion.LookRotation(V(-0.12f, -0.16f, 1)); Stage.sun.color = Stage.Hex(0xffdca4); Stage.sun.intensity = 0.2f + 0.72f * on + 0.02f * Mathf.Sin(t * 13); RenderSettings.ambientLight = Color.Lerp(Stage.Hex(0x23294a), Stage.Hex(0x6f6875), on); Stage.cam.backgroundColor = Color.Lerp(Stage.Hex(0x0a0c18), Stage.Hex(0x3a2f33), on);
        // the mouse tiptoes sideways past the candle: a few centimetres for it, metres for its shadow
        float w = E(rise, seen + 0.45f), near = E(k2 + 0.1f, k2 + 1.0f); var mp = V(Mathf.Lerp(2.12f, 1.13f, w), 0, Mathf.Lerp(-3.95f, -4.42f, near)); float hop = w > 0 && w < 1 ? Mathf.Abs(Mathf.Sin(t * 13)) : 0; mouse.localPosition = mp + V(0, 0.05f * hop, 0); float away = E(face, face + 0.35f); mouse.localRotation = Quaternion.Euler(0, Mathf.Lerp(-90, 72, away) + 7 * Mathf.Sin(t * 13) * (hop > 0 ? 1 : 0), 0); mHead.localRotation = Quaternion.Euler(6 * Mathf.Sin(t * 3), 0, 4 * Mathf.Sin(t * 2.4f)); float lift = E(fork, fork + 0.25f); mArm.localRotation = Quaternion.Euler(-10 * lift + 9 * Mathf.Sin(t * 9) * (t > fork ? 1 : 0), 0, 0); mArm.localPosition = V(0.03f, 0.34f + 0.1f * lift, -0.17f); mTail.localRotation = Quaternion.Euler(0, 20 * Mathf.Sin(t * 5), 0); float pop = Stage.Seg(t, face + 0.25f, face + 0.6f), es = pop <= 0 ? 0.01f : 1 + 0.45f * Mathf.Sin(pop * 9) * (1 - pop) - (1 - pop) * (1 - pop); foreach (var e in ears) e.localScale = Vector3.one * Mathf.Max(0.01f, es);
        // the cat first enjoys the picture, then freezes, and at last turns around
        float back = E(seen + 0.1f, seen + 0.45f); var spot = home + V(-0.55f * back, 0, 0); float yaw = -90;
        if (t < seen) { cat.root.localRotation = Quaternion.Euler(0, -78, 0); cat.Stand(t); cat.head.localRotation = Quaternion.Euler(0, 0, 16) * cat.head.localRotation; }
        else if (t < face) { float jq = Stage.Seg(t, seen, seen + 0.45f); spot += V(0.028f * Mathf.Sin(t * 62), 0.7f * 4 * jq * (1 - jq), 0); cat.root.localRotation = Quaternion.Euler(0, -72, 0); cat.Stand(0.5f); cat.TailAt(t * 3, 4); cat.head.localRotation = Quaternion.Euler(0, 0, 24) * cat.head.localRotation; }
        else { float q = E(face, face + 0.4f); yaw = Mathf.Lerp(-72, 58, q); spot += V(0, 0.35f * 4 * q * (1 - q), 0); cat.root.localRotation = Quaternion.Euler(0, yaw, 0); cat.Stand(t); }
        cat.root.localPosition = spot; float c = E(go, there); from = Vector3.Lerp(from, V(5.2f, 1.9f, -8.2f), c); at = Vector3.Lerp(at, V(0.27f, 1.95f, -1.9f), c); fov = Mathf.Lerp(58, 50, c);
        float lines = E(there - 0.1f, there + 0.45f); for (int i = 0; i < 3; i++) { var p = tip[i].position; var e = OnWall(lamp, p); if (lines > 0 && i != 1) Stage.SetLine(ray[i], new[] { lamp, Vector3.Lerp(lamp, e, lines) }); }
        if (hit(0.02f)) snd = "n4"; if (hit(rise)) snd = "whoosh"; if (hit(seen)) snd = "drum"; if (hit(fork)) snd = "drum"; if (hit(go)) snd = "whoosh"; if (hit(there + 0.1f)) snd = "n7";
        Stage.Val("seen", seen); Stage.Val("fork", fork); Stage.Val("there", there); Stage.Val("k2", k2); Stage.Val("k3", k3); Stage.Look(from, at, fov); Stage.Mark("mouse", mouse.position + V(0, 1.25f, 0)); Stage.Mark("lamp", lamp); Stage.Mark("giant", OnWall(lamp, mouse.position + V(0, 0.62f, 0))); Stage.Mark("horn", OnWall(lamp, tip[2].position));
        haloM.SetColor("_Color", Stage.Hex(0xffd873, 0.16f + 0.03f * Mathf.Sin(t * 13))); halo.transform.position = lamp; halo.transform.rotation = Stage.cam.transform.rotation * Quaternion.Euler(-90, 0, 0); halo.transform.localScale = Vector3.one * 0.34f;
      }
      if (night) Stage.Look(from, at, fov); Stage.Mark("cat", cat.root.position + V(0, 2.15f, 0)); Stage.Mark("guard", guard.position + V(0, 3.05f, 0)); Stage.Txt("snd", snd);
    }
  }
}
