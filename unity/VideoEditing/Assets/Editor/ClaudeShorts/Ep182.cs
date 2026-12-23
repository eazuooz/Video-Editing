// 182 · Rain you can feel without seeing it: falling streaks against a dry road, then the same rain on a dark, mirroring road with puddles.
// Every drop has its own landing time and place, so rings, splashes and the roof test all come from the same drops.
// Self-authored teaching model. The road mirror is a camera placed below the road; the street, sizes and speeds are ours.
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
namespace ClaudeShorts {
  public class Ep182 : IEpisode {
    const int N = 1500, SP = 6, MAXR = 160, CLIP = 24, COPIES = 54; const float TOP = 8.5f, CURB = 3.2f, WALK = 0.14f;
    static readonly Vector4[] PUD = { new Vector4(-0.7f, -2.7f, 1.7f, 0.75f), new Vector4(2.3f, -0.5f, 1.25f, 0.55f), new Vector4(-3.4f, 0.4f, 1.5f, 0.6f), new Vector4(0.5f, 1.5f, 1.5f, 0.42f), new Vector4(4.4f, -3.0f, 1.3f, 0.6f), new Vector4(-4.6f, -3.6f, 1.4f, 0.7f) };
    static readonly Vector4 WIDE = new Vector4(-8.5f, 8.5f, -5.6f, 6.7f), CLOSE = new Vector4(-3.4f, 2.6f, -4.6f, 1.6f);
    GameObject city, under, road, stop, clipRoot; Material wet, walk, streakM, splashM, milk, milkFloor; Mesh streakMesh, splashMesh; GameObject streakObj, splashObj; Camera refl; RenderTexture mirror; Light moon, moonBelow; Bounds shelter;
    Vector3[] sv = new Vector3[N * 4], pv = new Vector3[N * SP * 4]; Vector4[] rings = new Vector4[MAXR]; Mesh[] film = new Mesh[CLIP]; GameObject[] copies = new GameObject[COPIES];

    static float H(int i, int k, int s) { unchecked { uint h = (uint)(i * 374761393 + k * 668265263 + s * 1274126177); h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffff) / 16777216f; } }
    static float PuddleAt(float x, float z, float size) { float wob = 0.12f * Mathf.Sin(x * 3.1f + z * 5f) * Mathf.Sin(z * 4.3f + x * 2f), best = -1; if (size < 0.02f) return -1; foreach (var p in PUD) { float a = (x - p.x) / (p.z * size), b = (z - p.y) / (p.w * size); best = Mathf.Max(best, 1 - Mathf.Sqrt(a * a + b * b) + wob); } return best; }
    static Mesh Quads(int n) { var m = new Mesh(); m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32; m.vertices = new Vector3[n * 4]; var t = new int[n * 6]; for (int i = 0; i < n; i++) { t[i * 6] = i * 4; t[i * 6 + 1] = i * 4 + 1; t[i * 6 + 2] = i * 4 + 2; t[i * 6 + 3] = i * 4; t[i * 6 + 4] = i * 4 + 2; t[i * 6 + 5] = i * 4 + 3; } m.triangles = t; var uv = new Vector2[n * 4]; for (int i = 0; i < n; i++) { uv[i * 4 + 1] = new Vector2(1, 0); uv[i * 4 + 2] = new Vector2(1, 1); uv[i * 4 + 3] = new Vector2(0, 1); } m.uv = uv; m.bounds = new Bounds(Vector3.zero, Vector3.one * 400); m.MarkDynamic(); return m; }
    static Light Lamp(Vector3 at, Color c, float power, float range) { var g = new GameObject("lamp"); g.transform.position = at; var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = c; l.intensity = power; l.range = range; l.shadows = LightShadows.None; return l; }
    static Material Neon(Color c, float k = 1) { var m = Stage.Lit(Color.black, 0.1f); m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", c * k); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive; return m; }
    static void Layer(GameObject g, int layer) { foreach (var t in g.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer; }

    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x101b30); moon = Stage.sun; moon.color = Stage.Hex(0x9db6e6); moon.intensity = 0.55f; moon.transform.rotation = Quaternion.Euler(55, -28, 0);
      RenderSettings.ambientSkyColor = Stage.Hex(0x4a5c80); RenderSettings.ambientEquatorColor = Stage.Hex(0x35415e); RenderSettings.ambientGroundColor = Stage.Hex(0x232b40);
      city = Stage.Group("street"); var t = city.transform;
      walk = Stage.Lit(Stage.Hex(0x8d95a6), 0.15f); Stage.Box(new Vector3(0, WALK / 2, 5.6f), new Vector3(30, WALK, 4.8f), walk, t); var curb = Stage.Lit(Stage.Hex(0xb9bec9), 0.2f); Stage.Box(new Vector3(0, WALK / 2 + 0.005f, CURB + 0.09f), new Vector3(30, WALK + 0.01f, 0.18f), curb, t);
      Block(t);
      stop = Stage.Place("BusStop_A.fbx", new Vector3(-1.75f, WALK, 4.9f), 2.7f, 90, t); shelter = Stage.BoundsOf(stop);
      var man = Stage.Place("Character_1_1_1.fbx", new Vector3(shelter.center.x + 0.15f, WALK, shelter.center.z - 0.1f), 1.72f, 180, t); var off = man.transform.position; Stage.Clip(Stage.Find("Idle_A.fbx")).SampleAnimation(man, 0.4f); man.transform.position = off;
      var car = Stage.Place("Car_1_D.fbx", new Vector3(3.9f, 0, 1.35f), 1.5f, 90, t); var cb = Stage.BoundsOf(car);
      // street lamp
      var iron = Stage.Lit(Stage.Hex(0x2c3547), 0.5f, 0.4f); var bulb = Neon(Stage.Hex(0xffe9b8)); Vector3 lp = new Vector3(1.55f, WALK, 3.75f);
      Stage.Rod(lp, lp + Vector3.up * 4.3f, 0.055f, iron, t); Stage.Rod(lp + Vector3.up * 4.3f, lp + new Vector3(0, 4.42f, -0.85f), 0.045f, iron, t); Stage.Box(lp + new Vector3(0, 4.38f, -0.95f), new Vector3(0.34f, 0.12f, 0.62f), iron, t); Stage.Box(lp + new Vector3(0, 4.30f, -0.95f), new Vector3(0.27f, 0.07f, 0.52f), bulb, t);
      // traffic light
      Vector3 tp = new Vector3(5.5f, WALK, 3.7f); Stage.Rod(tp, tp + Vector3.up * 3.1f, 0.05f, iron, t); Stage.Box(tp + Vector3.up * 3.4f, new Vector3(0.36f, 0.98f, 0.3f), iron, t);
      Stage.Ball(tp + new Vector3(0, 3.71f, -0.15f), 0.13f, Neon(Stage.Hex(0xff3b30)), t); Stage.Ball(tp + new Vector3(0, 3.40f, -0.15f), 0.13f, Stage.Lit(Stage.Hex(0x4a3a1a)), t); Stage.Ball(tp + new Vector3(0, 3.09f, -0.15f), 0.13f, Stage.Lit(Stage.Hex(0x17402f)), t);
      // tail lights sit on the end of the car that faces the bus stop
      var tail = Neon(Stage.Hex(0xff2a22)); foreach (float s in new[] { -1f, 1f }) Stage.Box(new Vector3(cb.min.x - 0.005f, 0.72f, cb.center.z + s * cb.extents.z * 0.68f), new Vector3(0.05f, 0.13f, 0.3f), tail, t);
      under = Object.Instantiate(city); under.name = "upside-down street"; under.transform.localScale = new Vector3(1, -1, 1); under.SetActive(false);
      Lamp(lp + new Vector3(0, 4.0f, -1.0f), Stage.Hex(0xffcf87), 16, 9); Lamp(new Vector3(shelter.center.x, 2.3f, shelter.center.z - 0.1f), Stage.Hex(0xcfe6ff), 3.2f, 4.5f); Lamp(new Vector3(-5.4f, 2.0f, 5.9f), Stage.Hex(0xff5fae), 5, 6); Lamp(new Vector3(3.2f, 1.8f, 6.0f), Stage.Hex(0xffb35a), 5, 6);
      var lb = new GameObject("moon below"); moonBelow = lb.AddComponent<Light>(); moonBelow.type = LightType.Directional; moonBelow.color = Stage.Hex(0x9db6e6); moonBelow.intensity = 0.5f; moonBelow.shadows = LightShadows.None; lb.transform.rotation = Quaternion.LookRotation(Vector3.Scale(moon.transform.forward, new Vector3(1, -1, 1))); lb.SetActive(false);
      Lamp(new Vector3(lp.x, -lp.y - 4.0f, lp.z - 1.0f), Stage.Hex(0xffcf87), 16, 9).transform.SetParent(lb.transform); Lamp(new Vector3(shelter.center.x, -2.3f, shelter.center.z - 0.1f), Stage.Hex(0xcfe6ff), 3.2f, 4.5f).transform.SetParent(lb.transform); Lamp(new Vector3(-5.4f, -2.0f, 5.9f), Stage.Hex(0xff5fae), 5, 6).transform.SetParent(lb.transform); Lamp(new Vector3(3.2f, -1.8f, 6.0f), Stage.Hex(0xffb35a), 5, 6).transform.SetParent(lb.transform);

      wet = Stage.Shaded("ClaudeShorts/Wet"); road = Stage.Prim(PrimitiveType.Quad, new Vector3(0, 0, -3.6f), new Vector3(34, 13.6f, 1), wet); road.transform.rotation = Quaternion.Euler(90, 0, 0); road.layer = 4; road.GetComponent<MeshRenderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
      wet.SetVectorArray("_Puddle", PUD); wet.SetVectorArray("_Pool", new[] { new Vector4(1.55f, 2.5f, 2.6f, 0), new Vector4(-1.9f, 3.4f, 1.7f, 0), new Vector4(-5.6f, 3.2f, 2.2f, 0), new Vector4(3.2f, 3.6f, 1.6f, 0), new Vector4(cb.min.x - 0.6f, 1.35f, 0.8f, 0) });
      wet.SetVectorArray("_PoolC", new[] { new Vector4(1.35f, 1.02f, 0.60f, 0), new Vector4(0.45f, 0.55f, 0.68f, 0), new Vector4(0.75f, 0.22f, 0.50f, 0), new Vector4(0.55f, 0.36f, 0.16f, 0), new Vector4(0.62f, 0.08f, 0.06f, 0) }); wet.SetVectorArray("_Shade", new[] { new Vector4(cb.center.x, cb.center.z, cb.extents.x, cb.extents.z), new Vector4(99, 99, 1, 1) });
      carBox = cb;
      mirror = new RenderTexture(Stage.W, Stage.H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); mirror.antiAliasing = 4; mirror.wrapMode = TextureWrapMode.Clamp; mirror.Create(); wet.SetTexture("_ReflTex", mirror);
      var rg = new GameObject("camera below the road"); refl = rg.AddComponent<Camera>(); refl.enabled = false; refl.clearFlags = CameraClearFlags.SolidColor; refl.backgroundColor = Stage.cam.backgroundColor; refl.nearClipPlane = 0.05f; refl.farClipPlane = 200; refl.allowMSAA = true; refl.allowHDR = false; refl.cullingMask = ~((1 << 4) | (1 << 5) | (1 << 1)); refl.targetTexture = mirror; var rd = rg.AddComponent<UniversalAdditionalCameraData>(); rd.renderPostProcessing = false; rd.antialiasing = AntialiasingMode.None;

      streakM = Stage.Flat(Stage.Hex(0xcfe2ff, 0.42f)); splashM = Stage.Shaded("ClaudeShorts/Dot"); splashM.SetColor("_Color", Stage.Hex(0xe8f4ff, 0.8f)); streakMesh = Quads(N); splashMesh = Quads(N * SP); streakObj = Stage.MeshObj(streakMesh, streakM, null, "streaks"); splashObj = Stage.MeshObj(splashMesh, splashM, null, "splashes"); streakObj.layer = 1; splashObj.layer = 1;
      BuildFilm();
    }
    Bounds carBox;
    void Block(Transform t) {
      Color[] wall = { Stage.Hex(0x3c4a6b), Stage.Hex(0x59405e), Stage.Hex(0x35566a), Stage.Hex(0x5b4a44) }; float[] w = { 5.4f, 4.6f, 5.8f, 5.0f }, h = { 6.2f, 7.4f, 5.6f, 7.0f }; float x = -10.6f; var win = Neon(Stage.Hex(0xe8b665)); var off = Stage.Lit(Stage.Hex(0x22304a), 0.5f);
      for (int b = 0; b < 4; b++) {
        float c = x + w[b] / 2; Stage.Box(new Vector3(c, h[b] / 2, 8.4f), new Vector3(w[b] - 0.06f, h[b], 1.6f), Stage.Lit(wall[b], 0.1f), t); int cols = 4;
        for (int f = 0; f < 3; f++) for (int i = 0; i < cols; i++) { float wx = x + w[b] * (i + 0.5f) / cols, wy = 3.25f + f * 1.35f; if (wy + 0.5f > h[b]) continue; Stage.Box(new Vector3(wx, wy, 7.59f), new Vector3(0.62f, 0.8f, 0.06f), H(b * 7 + i, f, 3) > 0.52f ? win : off, t); }
        x += w[b];
      }
      var pink = Neon(Stage.Hex(0xff4fa3)); var teal = Neon(Stage.Hex(0x2fd9c6)); var amber = Neon(Stage.Hex(0xc98a3c)); var glass = Neon(Stage.Hex(0xb98a55)); var frame = Stage.Lit(Stage.Hex(0x1f2a40), 0.3f); var goods = Stage.Lit(Stage.Hex(0x51381f));
      foreach (float sx in new[] { -5.6f, 3.2f }) { for (int i = 0; i < 5; i++) Stage.Box(new Vector3(sx - 1.8f + i * 0.9f, 1.25f, 7.53f), new Vector3(0.07f, 1.95f, 0.06f), frame, t); Stage.Box(new Vector3(sx, 0.36f, 7.52f), new Vector3(3.7f, 0.2f, 0.08f), frame, t); for (int i = 0; i < 9; i++) { if (i % 4 == 3) continue; float hh = 0.18f + 0.3f * H(i, 1, 8); Stage.Box(new Vector3(sx - 1.6f + i * 0.4f, 0.98f + hh / 2, 7.55f), new Vector3(0.2f, hh, 0.03f), goods, t); } Stage.Box(new Vector3(sx, 0.95f, 7.54f), new Vector3(3.6f, 0.05f, 0.04f), goods, t); }
      Stage.Box(new Vector3(-5.6f, 1.25f, 7.58f), new Vector3(3.6f, 1.9f, 0.05f), glass, t); Stage.Box(new Vector3(-5.6f, 2.52f, 7.45f), new Vector3(3.9f, 0.32f, 0.3f), pink, t);
      Stage.Box(new Vector3(3.2f, 1.25f, 7.58f), new Vector3(3.6f, 1.9f, 0.05f), glass, t); Stage.Box(new Vector3(3.2f, 2.52f, 7.45f), new Vector3(3.9f, 0.32f, 0.3f), teal, t); Stage.Box(new Vector3(7.7f, 1.3f, 7.58f), new Vector3(2.6f, 1.8f, 0.05f), amber, t);
      Stage.Box(new Vector3(-0.65f, 3.6f, 7.3f), new Vector3(0.46f, 1.9f, 0.16f), teal, t); Stage.Box(new Vector3(-0.65f, 3.6f, 7.2f), new Vector3(0.22f, 1.5f, 0.1f), pink, t);
    }
    // ---------- one drop: where it lands, when, and what it is doing now ----------
    float FloorAt(float x, float z, bool roof, out bool car) {
      car = x > carBox.min.x && x < carBox.max.x && z > carBox.min.z && z < carBox.max.z; if (car) return Mathf.Abs(x - carBox.center.x) < carBox.extents.x * 0.42f ? carBox.max.y : 0.95f;
      if (roof && x > shelter.min.x && x < shelter.max.x && z > shelter.min.z && z < shelter.max.z) return shelter.max.y; return z > CURB ? WALK : 0;
    }
    void Quad(Vector3[] v, int i, Vector3 a, Vector3 b, Vector3 side) { v[i * 4] = a - side; v[i * 4 + 1] = a + side; v[i * 4 + 2] = b + side; v[i * 4 + 3] = b - side; }
    void Rain(float time, Vector4 area, bool streaks, bool vary, bool splashes, bool ringsOn, float pud, bool roof, float width = 1, int count = N, float dot = 1) {
      var eye = Stage.cam.transform.position; int nr = 0; streakObj.SetActive(streaks); splashObj.SetActive(splashes);
      for (int i = 0; i < N; i++) {
        float v = vary ? 7.5f + 3.5f * H(i, 0, 1) : 9f, P = TOP / v, q = time / P + (vary ? H(i, 0, 2) : 0); int k = Mathf.FloorToInt(q); float fr = q - k, x = Mathf.Lerp(area.x, area.y, H(i, k, 3)), z = Mathf.Lerp(area.z, area.w, H(i, k, 4)), y = TOP * (1 - fr); bool car; float fl = FloorAt(x, z, roof, out car);
        var p = new Vector3(x, y, z); var d = p - eye; bool near = i >= count || d.sqrMagnitude < 2.2f || (new Vector2(d.x, d.z)).sqrMagnitude < 1.2f; var side = Vector3.Cross(Vector3.up, d).normalized; float len = 0.44f;
        if (streaks && y > fl && !near) Quad(sv, i, p, p + Vector3.up * len, side * 0.0085f * width); else Quad(sv, i, Vector3.zero, Vector3.zero, Vector3.zero);
        // the landing that already happened: this fall if it is below the floor, else the previous one
        float age; int kk = k; float hit = (TOP - fl) / v; if (fr * P >= hit) age = fr * P - hit; else { kk = k - 1; x = Mathf.Lerp(area.x, area.y, H(i, kk, 3)); z = Mathf.Lerp(area.z, area.w, H(i, kk, 4)); fl = FloorAt(x, z, roof, out car); age = fr * P + P - (TOP - fl) / v; }
        var at = new Vector3(x, fl, z); bool show = i < count && splashes && !car && age < 0.30f && age >= 0; var sd = Vector3.Cross(Vector3.up, at - eye).normalized;
        for (int s = 0; s < SP; s++) {
          if (!show) { Quad(pv, i * SP + s, Vector3.zero, Vector3.zero, Vector3.zero); continue; }
          float an = Mathf.PI * 2 * (s + H(i, kk, 10 + s)) / SP, up = 1.25f + 0.6f * H(i, kk, 20 + s), so = 0.45f + 0.35f * H(i, kk, 30 + s), hy = up * age - 4.9f * age * age; float r = dot * (0.009f + 0.008f * H(i, kk, 40 + s)) * Mathf.Clamp01(1.4f - age / 0.30f);
          var c = at + new Vector3(Mathf.Cos(an) * so * age, Mathf.Max(0.01f, hy), Mathf.Sin(an) * so * age); Quad(pv, i * SP + s, c - Vector3.up * r * 1.3f, c + Vector3.up * r * 1.3f, sd * r);
        }
        if (i < count && ringsOn && nr < MAXR && fl == 0 && age < 0.85f && PuddleAt(x, z, pud) > 0) rings[nr++] = new Vector4(x, z, age, 0.85f);
      }
      if (streaks) streakMesh.vertices = sv; if (splashes) splashMesh.vertices = pv; wet.SetVectorArray("_Drop", rings); wet.SetInt("_DropN", ringsOn ? nr : 0);
    }
    void Road(float dark, float shine, float pud, float alpha = 1) { wet.SetFloat("_Wet", dark); wet.SetFloat("_Refl", shine); wet.SetFloat("_Pud", pud); wet.SetFloat("_Alpha", alpha); walk.SetColor("_BaseColor", Color.Lerp(Stage.Hex(0x8d95a6), Stage.Hex(0x4c5568), dark)); walk.SetFloat("_Smoothness", Mathf.Lerp(0.15f, 0.72f, shine)); }
    void Mirror() { var c = Stage.cam.transform; refl.fieldOfView = Stage.cam.fieldOfView; refl.aspect = Stage.W / (float)Stage.H; var p = c.position; var f = c.forward; refl.transform.position = new Vector3(p.x, -p.y, p.z); refl.transform.rotation = Quaternion.LookRotation(new Vector3(f.x, -f.y, f.z), Vector3.up); refl.Render(); }
    void Eye(float push = 0) { Stage.Look(Vector3.Lerp(new Vector3(0.35f, 1.85f, -7.6f), new Vector3(0.1f, 1.7f, -6.9f), push), new Vector3(0.15f, 1.25f, 3f), 41); }

    // ---------- one splash, stored as 24 pictures and shown many times ----------
    void BuildFilm() {
      clipRoot = Stage.Group("one splash, many copies"); milk = Stage.Lit(Stage.Hex(0xf6f3ea), 0.72f); milkFloor = Stage.Lit(Stage.Hex(0x1d2c4a), 0.55f); Stage.Prim(PrimitiveType.Cube, new Vector3(200, -0.05f, 0), new Vector3(40, 0.1f, 40), milkFloor, clipRoot.transform);
      for (int f = 0; f < CLIP; f++) film[f] = Crown(f / (CLIP - 1f));
      for (int i = 0; i < COPIES; i++) copies[i] = Stage.MeshObj(film[0], milk, clipRoot.transform, "copy " + i); clipRoot.SetActive(false);
    }
    static Mesh Crown(float a) {
      const int NT = 96, NR = 12, K = 12; var v = new List<Vector3>(); var t = new List<int>(); float R = 0.16f + 0.50f * Mathf.Sqrt(a), wall = 0.62f * Mathf.Sin(Mathf.PI * Mathf.Clamp01(a * 1.08f)), sink = 1 - Stage.Ease((a - 0.72f) / 0.28f);
      for (int r = 0; r <= NR; r++) for (int i = 0; i < NT; i++) {
        float th = i * Mathf.PI * 2 / NT, s = r / (float)NR, spike = 0.55f + 0.45f * Mathf.Pow(0.5f + 0.5f * Mathf.Cos(K * th), 1.6f), rad, y; if (s < 0.4f) { float q = s / 0.4f; rad = R * (1.55f - 0.55f * q); y = 0.05f * sink * q * q + 0.008f * sink; } else { float q = (s - 0.4f) / 0.6f; rad = R * (1 + 0.42f * q * q * a + 0.05f * q); y = 0.05f * sink + wall * spike * Mathf.Sin(q * Mathf.PI * 0.5f); }
        v.Add(new Vector3(Mathf.Cos(th) * rad, y, Mathf.Sin(th) * rad)); }
      for (int r = 0; r < NR; r++) for (int i = 0; i < NT; i++) { int j = (i + 1) % NT, p = r * NT + i, q = r * NT + j, u = p + NT, w = q + NT; t.AddRange(new[] { p, u, q, q, u, w }); }
      int half = v.Count, tris = t.Count; for (int i = 0; i < half; i++) v.Add(v[i]); for (int i = 0; i < tris; i += 3) t.AddRange(new[] { t[i] + half, t[i + 2] + half, t[i + 1] + half }); int hub = v.Count; v.Add(new Vector3(0, 0.02f * sink, 0)); for (int i = 0; i < NT; i++) { float th = i * Mathf.PI * 2 / NT; v.Add(new Vector3(Mathf.Cos(th) * R * 1.02f, 0.045f * sink + 0.01f, Mathf.Sin(th) * R * 1.02f)); } for (int i = 0; i < NT; i++) t.AddRange(new[] { hub, hub + 1 + (i + 1) % NT, hub + 1 + i });
      for (int k = 0; k < K; k++) { float th = k * Mathf.PI * 2 / K, fl = Mathf.Clamp01((a - 0.18f) / 0.82f), y = 0.05f + (0.62f * Mathf.Sin(Mathf.PI * Mathf.Clamp01(a * 1.08f))) + 0.34f * Mathf.Sin(Mathf.PI * fl), rad = R * (1.47f + 0.5f * fl), b = 0.052f * Mathf.Clamp01(a * 4) * (1 - Stage.Ease((a - 0.85f) / 0.15f)); if (b > 0.002f) Bead(v, t, new Vector3(Mathf.Cos(th) * rad, y, Mathf.Sin(th) * rad), b); }
      var m = new Mesh(); m.SetVertices(v); m.SetTriangles(t, 0); m.RecalculateNormals(); m.RecalculateBounds(); return m;
    }
    static void Bead(List<Vector3> v, List<int> t, Vector3 c, float r) { int o = v.Count; const int A = 10, B = 6; for (int i = 0; i <= B; i++) for (int j = 0; j < A; j++) { float p = Mathf.PI * i / B, q = Mathf.PI * 2 * j / A; v.Add(c + r * new Vector3(Mathf.Sin(p) * Mathf.Cos(q), Mathf.Cos(p), Mathf.Sin(p) * Mathf.Sin(q))); } for (int i = 0; i < B; i++) for (int j = 0; j < A; j++) { int a = o + i * A + j, b = o + i * A + (j + 1) % A; t.AddRange(new[] { a, b, a + A, b, b + A, a + A }); } }
    void Film(float u, float t, float k2) {
      float back = Stage.Ease(Stage.Seg(u, k2 + 0.02f, k2 + (1 - k2) * 0.55f)); Stage.Look(Vector3.Lerp(new Vector3(200, 1.75f, -2.7f), new Vector3(200, 4.6f, -6.6f), back), Vector3.Lerp(new Vector3(200, 0.36f, 0), new Vector3(200, 0.05f, 0.2f), back), 38); int shown = 1;
      for (int i = 0; i < COPIES; i++) {
        bool on = i == 0 || back > 0.05f + 0.75f * i / COPIES; copies[i].SetActive(on); if (!on) continue; if (i > 0) shown++; float a = Mathf.Repeat(t / 0.95f + (i == 0 ? 0 : H(i, 0, 5)), 1.18f); int f = Mathf.Min(CLIP - 1, Mathf.FloorToInt(a * CLIP)); copies[i].GetComponent<MeshFilter>().sharedMesh = film[f];
        float g = 2.399963f * i, rad = 0.74f * Mathf.Sqrt(i) + (i > 0 ? 0.62f : 0), s = i == 0 ? 1 : 0.55f + 0.55f * H(i, 0, 6), flip = i > 0 && H(i, 0, 7) > 0.5f ? -1 : 1; copies[i].transform.position = new Vector3(200 + Mathf.Cos(g) * rad * 1.05f, 0.002f, Mathf.Sin(g) * rad * 0.86f); copies[i].transform.localScale = new Vector3(s * flip, s, s); copies[i].SetActive(a < 1);
        if (i == 0) { Stage.Val("frame", f + 1); }
      }
      Stage.Val("copies", shown); Stage.Val("many", back > 0.05f ? 1 : 0); Stage.Mark("crown", new Vector3(200, 0.55f, 0)); Stage.Mark("crownTop", new Vector3(200, 1.35f, 0));
    }
    static float L(float u, float a, float b, float from, float to) { return Mathf.Lerp(from, to, Stage.Seg(u, a, b)); }
    void Panel(int streaks, int floor, int hot) { Stage.Val("panel", 1); Stage.Val("swRain", streaks); Stage.Val("swRoad", floor); Stage.Val("hot", hot); }

    public void Frame(Shot s, int f, float u, float t) {
      float k2 = s.P("k2", 0.33f), k3 = s.P("k3", 0.66f), k4 = s.P("k4", 0.8f), clock = 20 + t; bool movie = s.name == "D5"; moon.intensity = movie ? 1.35f : 0.55f; moon.color = Stage.Hex(movie ? 0xfff6e6 : 0x9db6e6); city.SetActive(!movie); road.SetActive(!movie); clipRoot.SetActive(movie); under.SetActive(false); moonBelow.gameObject.SetActive(false); streakM.SetColor("_Color", Stage.Hex(0xcfe2ff, 0.42f));
      switch (s.name) {
        case "D1": { Eye(); bool vary = u > k3 + 0.03f; Road(0, 0, 0); Rain(clock, WIDE, true, vary, false, false, 0, true); Stage.Val("vary", vary ? 1 : 0); Stage.Val("dry", u > k4 ? 1 : 0); Stage.Mark("road", new Vector3(-0.9f, 0, -2.6f)); } break;
        case "D2": { Eye(); float dark = Stage.Ease(Stage.Seg(u, k2 + 0.02f, k2 + (k3 - k2) * 0.6f)), shine = Stage.Ease(Stage.Seg(u, k3 + 0.02f, k3 + (1 - k3) * 0.5f)); Road(dark, shine, 0); Rain(clock, WIDE, true, true, false, false, 0, true); Stage.Val("dark", dark); Stage.Val("shine", shine); Stage.Mark("lampPool", new Vector3(1.55f, 0, 0.6f)); Stage.Mark("signPool", new Vector3(-5.0f, 0, 0.4f)); Stage.Mark("lampTop", new Vector3(1.55f, 4.4f, 2.8f)); } break;
        case "D3": { float open = Stage.Ease(Stage.Seg(u, k2 + 0.01f, k2 + (k3 - k2) * 0.42f)), close = Stage.Ease(Stage.Seg(u, k3 + 0.03f, k3 + (1 - k3) * 0.55f)); float low = open * (1 - 0.75f * close);
            Stage.Look(Vector3.Lerp(new Vector3(0.35f, 1.85f, -7.6f), new Vector3(0.35f, 1.35f, -10.6f), low), Vector3.Lerp(new Vector3(0.15f, 1.25f, 3f), new Vector3(0.15f, 0.12f, 3f), low), 41); bool through = u > k2; under.SetActive(through); moonBelow.gameObject.SetActive(through);
            if (!through) Road(1, 1, 0); else Road(1, 0, 0, Mathf.Lerp(Mathf.Lerp(1, 0.10f, open), 0.50f, close)); Rain(clock, WIDE, !through, true, false, false, 0, true); Stage.Val("through", through ? open * (1 - close) : 0); Stage.Val("closed", close); Stage.Mark("above", new Vector3(1.55f, 4.4f, 2.8f)); Stage.Mark("below", new Vector3(1.55f, -4.4f, 2.8f)); Stage.Mark("ground", new Vector3(-3.6f, 0, -1.5f)); } break;
        case "D4": { float inn = Stage.Ease(Stage.Seg(u, k2 * 0.55f, k2 + 0.12f)); Stage.Look(Vector3.Lerp(new Vector3(0.35f, 1.85f, -7.6f), new Vector3(-0.6f, 1.15f, -5.2f), inn), Vector3.Lerp(new Vector3(0.15f, 1.25f, 3f), new Vector3(-0.65f, 0.12f, -2.5f), inn), 41); float pud = Stage.Ease(Stage.Seg(u, 0.03f, k2 * 0.62f)); float slow = u < k2 ? clock : 20 + k2 * s.frames / 60f + (u - k2) * s.frames / 60f * 0.55f;
            Road(1, 1, pud); bool spl = u > k3 - 0.01f; Rain(slow, inn > 0.4f ? CLOSE : WIDE, true, true, spl, u > k2 * 0.6f, pud, true, inn > 0.4f ? 0.6f : 1, inn > 0.4f ? 330 : N, inn > 0.4f ? 1.5f : 1); Stage.Val("slow", u > k2 ? 1 : 0); Stage.Val("pud", pud); Stage.Mark("puddle", new Vector3(-0.7f, 0, -2.7f)); } break;
        case "D5": Film(u, t, k2); wet.SetInt("_DropN", 0); streakObj.SetActive(false); splashObj.SetActive(false); break;
        case "D6": { Stage.Look(new Vector3(-1.55f, 1.85f, -1.6f), new Vector3(-1.75f, 1.72f, 4.9f), 40); bool roof = u > k2 + (1 - k2) * 0.42f; Road(1, 1, 1); streakM.SetColor("_Color", Stage.Hex(0xdbe9ff, 0.55f)); Rain(clock, new Vector4(-5.2f, 1.6f, shelter.min.z, shelter.max.z + 0.5f), true, true, true, true, 1, roof, 0.8f, 620, 0.9f); Stage.Val("roof", roof ? 1 : 0); Stage.Mark("roofTop", new Vector3(shelter.center.x, shelter.max.y, shelter.center.z)); Stage.Mark("inside", new Vector3(shelter.center.x - 0.6f, 1.25f, shelter.center.z)); Stage.Mark("roofL", new Vector3(shelter.min.x, shelter.max.y, shelter.center.z)); Stage.Mark("roofR", new Vector3(shelter.max.x, shelter.max.y, shelter.center.z)); } break;
        case "D7": { Eye(Stage.Ease(u)); bool rain = !(u > k2 * 0.62f && u < k3 + 0.015f), floor = !(u > k3 + (k4 - k3) * 0.34f && u < k4 + 0.03f); int hot = u > k2 * 0.62f && u < k2 ? 1 : u > k3 + 0.015f && u < k3 + (k4 - k3) * 0.34f ? 1 : u > k3 + (k4 - k3) * 0.34f && u < k4 ? 2 : u > k4 + 0.03f && u < k4 + 0.25f * (1 - k4) + 0.03f ? 2 : 0;
            Road(floor ? 1 : 0, floor ? 1 : 0, floor ? 1 : 0); Rain(clock, WIDE, rain, true, floor, floor, 1, true); Panel(rain ? 1 : 0, floor ? 1 : 0, hot); } break;
      }
      if (!movie) Mirror();
    }
  }
}
