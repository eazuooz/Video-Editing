using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
namespace ClaudeShorts {
  // 169: one character drawn on three handheld screens. A second camera really renders the same meadow at each machine's grid size
  // (160 x 144, 240 x 160, 1280 x 720) and a full-screen shader (Retro.shader) shows the picture square by square and applies the colour limit:
  // four shades of brightness, or 32,768 colours. The creature, the meadow, the framing and the four shade colours are our own.
  // Old games were drawn by hand square by square, not shrunk from a 3D scene; only the two limits are reproduced here.
  public class Ep169 : IEpisode {
    const int LAYER = 1; const float FOV = 42;
    static readonly int[] PW = { 160, 240, 1280 }, PH = { 144, 160, 720 }; static readonly float[] LIM = { 1, 2, 0 };
    static readonly Rect[] FULL = { new Rect(92, 112, 800, 720), new Rect(12, 150, 960, 640), new Rect(12, 190, 960, 540) };
    static readonly Rect[] TRIO = { new Rect(70, 140, 300, 270), new Rect(566, 160, 345, 230), new Rect(108, 462, 768, 432) };
    Camera aux; RenderTexture[] rt = new RenderTexture[3]; Material screen; Transform fox, head, tail, body; Transform[] eye = new Transform[2]; Vector3[] eyeS = new Vector3[2];
    Material L(int c, float s = 0.15f) { return Stage.Lit(Stage.Hex(c), s); }
    GameObject E(Vector3 p, Vector3 sc, Material m, Transform parent) { return Stage.Prim(PrimitiveType.Sphere, p, sc, m, parent); }
    public void Build() {
      var world = Stage.Group("world").transform; Material OR = L(0xf28a2e), WH = L(0xfff4e2), DK = L(0x4a2c1a), BK = L(0x16161c, 0.6f), PK = L(0xff9fb0);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, -0.1f, 6), new Vector3(90, 0.1f, 90), L(0x2f8a36), world);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0.2f, -0.08f, 0.4f), new Vector3(5.4f, 0.1f, 4.2f), L(0x3fa244), world);
      // trees, bushes, hills, clouds, flowers
      float[,] tr = { { -2.9f, 3.6f, 1.15f }, { 3.1f, 4.6f, 1.3f }, { -6.2f, 8.5f, 1.5f }, { 6.8f, 9.5f, 1.4f }, { 1.6f, 12, 1.2f } };
      for (int i = 0; i < 5; i++) { float x = tr[i, 0], z = tr[i, 1], k = tr[i, 2]; Stage.Prim(PrimitiveType.Cylinder, new Vector3(x, 0.8f * k, z), new Vector3(0.3f * k, 0.8f * k, 0.3f * k), L(0x7a4b2a), world); E(new Vector3(x, 2.3f * k, z), Vector3.one * 2.1f * k, L(0x1f6e2c), world); E(new Vector3(x + 0.5f * k, 2.9f * k, z - 0.2f), Vector3.one * 1.3f * k, L(0x2a8436), world); }
      E(new Vector3(-13, -3.5f, 30), new Vector3(34, 15, 20), L(0x4f9c58), world); E(new Vector3(15, -4, 34), new Vector3(40, 18, 20), L(0x5aa864), world);
      foreach (var c in new[] { new Vector3(-9, 12.5f, 36), new Vector3(-6.6f, 12.9f, 36), new Vector3(8, 14, 38), new Vector3(10.6f, 13.6f, 38), new Vector3(1, 16, 40) }) E(c, new Vector3(5, 2.2f, 2), Stage.Flat(Stage.Hex(0xffffff)), world);
      var rnd = new System.Random(7); int[] fc = { 0xff6fa0, 0xffe14a, 0xffffff, 0xff8a3c };
      for (int i = 0; i < 46; i++) { float x = (float)rnd.NextDouble() * 13 - 6.5f, z = (float)rnd.NextDouble() * 9 - 2.6f; if (Mathf.Abs(x) < 1.3f && Mathf.Abs(z) < 1.4f) continue; Stage.Prim(PrimitiveType.Cylinder, new Vector3(x, 0.12f, z), new Vector3(0.03f, 0.12f, 0.03f), L(0x2c6e2f), world); E(new Vector3(x, 0.27f, z), Vector3.one * 0.17f, L(fc[i % 4]), world); }
      E(new Vector3(-2.2f, 0.12f, -0.9f), new Vector3(0.7f, 0.4f, 0.55f), L(0x8d949e), world); E(new Vector3(2.5f, 0.1f, 0.9f), new Vector3(0.55f, 0.34f, 0.5f), L(0x9aa1ab), world);
      // the creature, facing the camera
      fox = Stage.Group("fox", world).transform; body = Stage.Group("body", fox).transform;
      E(new Vector3(0, 0.8f, 0.15f), new Vector3(1.05f, 0.95f, 1.35f), OR, body); E(new Vector3(0, 0.68f, -0.24f), new Vector3(0.78f, 0.74f, 0.8f), WH, body);
      foreach (float sx in new[] { -0.3f, 0.3f }) foreach (float sz in new[] { -0.2f, 0.5f }) Stage.Prim(PrimitiveType.Cylinder, new Vector3(sx, 0.2f, sz), new Vector3(0.2f, 0.2f, 0.2f), DK, fox);
      tail = Stage.Group("tail", body).transform; tail.localPosition = new Vector3(0, 0.85f, 0.75f); var tm = E(new Vector3(0, 0.42f, 0.22f), new Vector3(0.44f, 0.95f, 0.44f), OR, tail); tm.transform.localRotation = Quaternion.Euler(28, 0, 0); E(new Vector3(0, 0.86f, 0.44f), Vector3.one * 0.36f, WH, tail);
      head = Stage.Group("head", body).transform; head.localPosition = new Vector3(0, 1.55f, -0.4f);
      E(Vector3.zero, new Vector3(1.14f, 1.0f, 1.0f), OR, head); E(new Vector3(0, -0.15f, -0.4f), new Vector3(0.5f, 0.36f, 0.4f), WH, head); E(new Vector3(0, -0.07f, -0.6f), Vector3.one * 0.13f, BK, head);
      for (int i = 0; i < 2; i++) {
        float sx = i == 0 ? -1 : 1; eye[i] = E(new Vector3(sx * 0.25f, 0.1f, -0.43f), Vector3.one * 0.21f, BK, head).transform; eyeS[i] = eye[i].localScale;
        E(new Vector3(sx * 0.25f + 0.035f, 0.145f, -0.525f), Vector3.one * 0.065f, Stage.Flat(Stage.Hex(0xffffff)), head); E(new Vector3(sx * 0.41f, -0.1f, -0.36f), new Vector3(0.17f, 0.1f, 0.08f), PK, head);
        var ear = Stage.MeshObj(Stage.Cone(), OR, head, "ear"); ear.transform.localPosition = new Vector3(sx * 0.36f, 0.32f, 0); ear.transform.localScale = new Vector3(0.27f, 0.55f, 0.2f); ear.transform.localRotation = Quaternion.Euler(0, 0, -sx * 14);
        var inn = Stage.MeshObj(Stage.Cone(), DK, head, "inner"); inn.transform.localPosition = new Vector3(sx * 0.37f, 0.36f, -0.08f); inn.transform.localScale = new Vector3(0.15f, 0.36f, 0.1f); inn.transform.localRotation = Quaternion.Euler(0, 0, -sx * 14);
      }
      var cg = new GameObject("aux"); aux = cg.AddComponent<Camera>(); aux.enabled = false; aux.clearFlags = CameraClearFlags.SolidColor; aux.backgroundColor = Stage.Hex(0x9bd8ff); aux.nearClipPlane = 0.05f; aux.farClipPlane = 200; aux.allowHDR = false; aux.cullingMask = ~(1 << LAYER); aux.fieldOfView = FOV;
      aux.transform.position = new Vector3(0, 1.6f, -5.8f); aux.transform.LookAt(new Vector3(0, 1.2f, 0));
      var cd = cg.AddComponent<UniversalAdditionalCameraData>(); cd.renderPostProcessing = false; cd.antialiasing = AntialiasingMode.None; cd.renderShadows = true;
      for (int i = 0; i < 3; i++) { rt[i] = new RenderTexture(PW[i], PH[i], 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = i == 2 ? 4 : 1, filterMode = i == 2 ? FilterMode.Bilinear : FilterMode.Point }; rt[i].Create(); }
      screen = Stage.Shaded("ClaudeShorts/Retro"); screen.SetColor("_RBack", Stage.Hex(0x14233c).linear); screen.SetColor("_RBezel", Stage.Hex(0x3a4a66).linear);
      var mesh = new Mesh(); mesh.vertices = new[] { new Vector3(-1, -1, 0), new Vector3(1, -1, 0), new Vector3(-1, 1, 0), new Vector3(1, 1, 0) }; mesh.triangles = new[] { 0, 2, 1, 1, 2, 3 }; mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f);
      Stage.MeshObj(mesh, screen, null, "screen").layer = LAYER; Stage.cam.cullingMask = 1 << LAYER;
    }
    static Rect Mix(Rect a, Rect b, float k) { return new Rect(Mathf.Lerp(a.x, b.x, k), Mathf.Lerp(a.y, b.y, k), Mathf.Lerp(a.width, b.width, k), Mathf.Lerp(a.height, b.height, k)); }
    static Rect Grow(Rect r, float k) { return new Rect(r.center.x - r.width * k / 2, r.center.y - r.height * k / 2, r.width * k, r.height * k); }
    static Vector4 V4(Rect r) { return new Vector4(r.x, r.y, r.width, r.height); }
    void Shoot(int i) { aux.aspect = PW[i] / (float)PH[i]; aux.targetTexture = rt[i]; aux.Render(); }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name;
      // the creature: sways, wags, blinks
      fox.rotation = Quaternion.Euler(0, 16 * Mathf.Sin(t * 1.1f), 0); body.localPosition = new Vector3(0, 0.035f * Mathf.Sin(t * 5.2f), 0); head.localRotation = Quaternion.Euler(4 * Mathf.Sin(t * 2.1f), 0, 7 * Mathf.Sin(t * 1.6f + 0.4f)); tail.localRotation = Quaternion.Euler(0, 0, 22 * Mathf.Sin(t * 6.5f));
      float bl = Mathf.Repeat(t + 0.9f, 2.6f); float open = n == "D4" ? 1 : 1 - 0.9f * Mathf.Clamp01(1 - Mathf.Abs(bl - 2.45f) / 0.12f); for (int i = 0; i < 2; i++) eye[i].localScale = new Vector3(eyeS[i].x, eyeS[i].y * open, eyeS[i].z);
      // which machine screen 0 shows, and where it sits
      int d0 = 2, d1 = 2; float at = -1, wipe = 2, zoom = 1, grid = 0, limL = -1, limR = -1; bool trio = false;
      switch (n) {
        case "D1": d0 = d1 = 2; break;
        case "D2": d0 = 2; d1 = 0; at = 0.14f * T; limL = limR = 0; break;
        case "D3": d0 = d1 = 0; limL = 1; limR = 0; wipe = Stage.Ease(Stage.Seg(t, 0.15f * T, 0.15f * T + 1.2f)); break;
        case "D4": d0 = d1 = 0; zoom = Mathf.Lerp(1, 5.5f, Stage.Ease(Stage.Seg(t, 0.1f * T, 0.1f * T + 1.2f))); grid = 1; break;
        case "D5": d0 = 0; d1 = 1; at = 0.2f * T + 0.35f; zoom = Mathf.Lerp(5.5f, 1, Stage.Ease(Stage.Seg(t, 0, 0.5f))); grid = zoom > 1.02f ? 1 : 0; break;
        case "D6": d0 = 1; d1 = 2; at = 0.12f * T; break;
        case "D7": d0 = d1 = 2; trio = true; break;
      }
      float mo = at < 0 ? 1 : Stage.Ease(Stage.Seg(t, at, at + 0.5f)); int dev = mo < 0.5f ? d0 : d1; if (limL < 0) limL = limR = LIM[dev];
      Rect r0 = Mix(FULL[d0], FULL[d1], mo), r1 = new Rect(0, 0, 0, 0), r2 = r1; float p1 = 0, p2 = 0;
      if (trio) { float k = Stage.Ease(Stage.Seg(t, 0, 0.9f)); r0 = Mix(FULL[2], TRIO[2], k); p1 = Stage.Ease(Stage.Seg(t, 1.0f, 1.45f)); p2 = Stage.Ease(Stage.Seg(t, 1.5f, 1.95f)); r1 = Grow(TRIO[1], p1); r2 = Grow(TRIO[0], p2); }
      Shoot(dev); if (trio) { Shoot(1); Shoot(0); }
      // where the eyes are inside the picture, and how many squares one eye is wide
      aux.aspect = PW[dev] / (float)PH[dev]; Vector3 ea = aux.WorldToViewportPoint(eye[0].position), eb = aux.WorldToViewportPoint(eye[1].position); var mid = new Vector2((ea.x + eb.x) / 2, 1 - (ea.y + eb.y) / 2 + 0.03f);
      float zk = Mathf.InverseLerp(1, 5.5f, zoom); var centre = Vector2.Lerp(new Vector2(0.5f, 0.5f), mid, Stage.Ease(zk));
      float dEye = Vector3.Dot(eye[0].position - aux.transform.position, aux.transform.forward); float eyePx = eye[0].lossyScale.x * (PH[dev] / 2f) / (dEye * Mathf.Tan(FOV * Mathf.Deg2Rad / 2));
      var q = new Vector2(0.5f + (ea.x - centre.x) * zoom, 0.5f + (1 - ea.y - centre.y) * zoom);
      screen.SetTexture("_R0", rt[dev]); screen.SetTexture("_R1", rt[1]); screen.SetTexture("_R2", rt[0]);
      screen.SetVector("_RRect0", V4(r0)); screen.SetVector("_RRect1", V4(r1)); screen.SetVector("_RRect2", V4(r2));
      screen.SetVector("_RSize0", new Vector4(PW[dev], PH[dev], limL, limR)); screen.SetVector("_RSize1", new Vector4(PW[1], PH[1], LIM[1], LIM[1])); screen.SetVector("_RSize2", new Vector4(PW[0], PH[0], LIM[0], LIM[0]));
      screen.SetVector("_RWipe", new Vector4(wipe, zoom, centre.x, centre.y)); screen.SetVector("_RMisc", new Vector4(1, grid, 0, 0));
      Stage.Val("vDev", dev); Stage.Val("vMorph", mo); Stage.Val("vWipe", wipe > 1.5f ? 1 : wipe); Stage.Val("vZoom", zoom); Stage.Val("eyePx", eyePx); Stage.Val("cellPx", r0.width / PW[dev] * zoom); Stage.Val("eyeX", r0.x + q.x * r0.width); Stage.Val("eyeY", r0.y + q.y * r0.height);
      Stage.Val("r0x", r0.x); Stage.Val("r0y", r0.y); Stage.Val("r0w", r0.width); Stage.Val("r0h", r0.height); Stage.Val("vP1", p1); Stage.Val("vP2", p2); Stage.Val("vTrio", trio ? Stage.Ease(Stage.Seg(t, 0, 0.9f)) : 0);
      bool sw = (at >= 0 && mo > 0.03f && mo < 0.12f) || (n == "D3" && wipe > 0.02f && wipe < 0.07f) || (n == "D4" && zk > 0.02f && zk < 0.08f);
      Stage.Txt("snd", sw ? "whoosh" : trio && ((p1 > 0.03f && p1 < 0.15f) || (p2 > 0.03f && p2 < 0.15f)) ? "knock" : "");
    }
  }
}
