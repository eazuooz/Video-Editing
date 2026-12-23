using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
namespace ClaudeShorts {
  // 159: where an outline goes. A second camera really renders the same yard three times per frame: its colours, the distance of every point from the camera, and the direction every surface faces.
  // A full-screen shader then compares each point with its neighbours and inks the places where the distance jumps or the direction turns.
  // The yard, the thresholds and the line width are our own; the distances shown on screen are read back from the distance picture.
  public class Ep159 : IEpisode {
    const int LAYER = 1, RW = Stage.W * 2, RH = Stage.H * 2; const float DT0 = 0.04f, NT0 = 0.2f, WIDE = 3.5f, NEAR = 6.5f, FAR = 14.5f, FLAT = 0.2f;
    static readonly Vector3 EYE = new Vector3(2.6f, 2.3f, -7.8f), AT = new Vector3(0.2f, 1.42f, 0.6f);
    Camera aux; RenderTexture cRT, nRT, dRT; Texture2D probe; Material screen; Transform robot, arm; Vector3 crease, creaseA, creaseB, wallP, groundP; bool checkedOnce, flipRead; Transform headT, handT, barrelT;
    Material M(int c) { var m = Stage.Shaded("ClaudeShorts/InkObj"); m.SetColor("_Color", Stage.Hex(c)); return m; }
    GameObject B(float x, float y, float z, float sx, float sy, float sz, int c, float yaw = 0, Transform parent = null) { var g = Stage.Box(new Vector3(x, y, z), new Vector3(sx, sy, sz), M(c), parent); g.transform.localRotation = Quaternion.Euler(0, yaw, 0); return g; }
    public void Build() {
      Stage.sun.enabled = false; var world = Stage.Group("world").transform; const int SAND = 0xd9a05e, WALL = 0xcf8f52, RIB = 0xc98848, BOT = 0xd2914f;
      B(0, -0.1f, 2, 60, 0.2f, 60, SAND, 0, world); B(0, 4, 5.4f, 40, 10, 0.4f, WALL, 0, world); for (int i = -8; i <= 8; i++) B(i * 1.6f, 4, 4.95f, 0.3f, 10, 0.5f, RIB, 0, world);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 4.3f, 4.95f), new Vector3(0.36f, 12, 0.36f), M(0xcc8a4c), world).transform.localRotation = Quaternion.Euler(0, 0, 90);
      B(-1.45f, 0.6f, 2.3f, 1.2f, 1.2f, 1.2f, 0xd4934f, 12, world); B(0.25f, 0.7f, 2.75f, 1.4f, 1.4f, 1.4f, 0xcb8747, -8, world); var c3 = B(1.95f, 0.55f, 2.0f, 1.1f, 1.1f, 1.1f, 0xd69957, 24, world); B(-0.5f, 1.85f, 2.6f, 0.9f, 0.9f, 0.9f, 0xd08d4b, 25, world); B(-3.1f, 0.45f, 1.3f, 0.9f, 0.9f, 0.9f, 0xd2914f, -15, world);
      B(1.95f, 1.3f, 2.0f, 0.62f, 0.4f, 0.62f, 0xcd8c4a, -10, world);
      barrelT = Stage.Prim(PrimitiveType.Cylinder, new Vector3(3.35f, 0.62f, 0.7f), new Vector3(0.95f, 0.62f, 0.95f), M(0xcf8c4a), world).transform; Stage.Prim(PrimitiveType.Cylinder, new Vector3(-2.2f, 0.5f, -0.6f), new Vector3(0.8f, 0.5f, 0.8f), M(0xd49650), world);
      // the robot: boxes, joints and one arm that can wave
      robot = Stage.Group("robot", world).transform; var r = robot; int E = 0xb97b40;
      foreach (float sx in new[] { -0.23f, 0.23f }) { B(sx, 0.5f, 0, 0.27f, 0.82f, 0.3f, BOT, 0, r); B(sx, 0.07f, -0.08f, 0.33f, 0.14f, 0.52f, BOT, 0, r); }
      B(0, 1.42f, 0, 0.95f, 1.02f, 0.56f, BOT, 0, r); B(0, 1.52f, -0.3f, 0.5f, 0.42f, 0.07f, 0xcb8848, 0, r); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 1.98f, 0), new Vector3(0.28f, 0.06f, 0.28f), M(BOT), r);
      headT = B(0, 2.34f, 0, 0.72f, 0.6f, 0.6f, BOT, 0, r).transform; foreach (float sx in new[] { -0.17f, 0.17f }) Stage.Ball(new Vector3(sx, 2.38f, -0.3f), 0.095f, M(E), r); B(0, 2.18f, -0.31f, 0.3f, 0.05f, 0.03f, E, 0, r);
      Stage.Rod(new Vector3(0, 2.6f, 0), new Vector3(0, 3.0f, 0), 0.035f, M(BOT), r); Stage.Ball(new Vector3(0, 3.04f, 0), 0.09f, M(BOT), r);
      foreach (float sx in new[] { -0.62f, 0.62f }) Stage.Ball(new Vector3(sx, 1.78f, 0), 0.17f, M(BOT), r);
      B(-0.62f, 1.28f, 0, 0.2f, 0.8f, 0.22f, BOT, 0, r); Stage.Ball(new Vector3(-0.62f, 0.82f, 0), 0.13f, M(BOT), r);
      arm = Stage.Group("arm", r).transform; arm.localPosition = new Vector3(0.62f, 1.78f, 0); B(0, -0.5f, 0, 0.2f, 0.8f, 0.22f, BOT, 0, arm); handT = Stage.Ball(new Vector3(0, -0.96f, 0), 0.13f, M(BOT), arm).transform;
      robot.position = new Vector3(0.3f, 0, 0.3f); robot.rotation = Quaternion.Euler(0, -16, 0);
      // the vertical edge of the right crate that points at the camera: both faces are at almost the same distance there
      { float best = 1e9f; for (int k = 0; k < 4; k++) { var p = c3.transform.TransformPoint(new Vector3((k & 1) == 0 ? -0.5f : 0.5f, 0.1f, (k & 2) == 0 ? -0.5f : 0.5f)); float d = (p - EYE).sqrMagnitude; if (d < best) { best = d; crease = p; creaseA = c3.transform.TransformPoint(new Vector3(((k & 1) == 0 ? -0.5f : 0.5f) * 0.72f, 0.1f, (k & 2) == 0 ? -0.5f : 0.5f)); creaseB = c3.transform.TransformPoint(new Vector3((k & 1) == 0 ? -0.5f : 0.5f, 0.1f, ((k & 2) == 0 ? -0.5f : 0.5f) * 0.72f)); } } }
      wallP = new Vector3(-2.4f, 3.3f, 5.2f); crease += Vector3.up * 0.0f; groundP = new Vector3(-1.2f, 0, -2.2f);
      var cg = new GameObject("aux"); aux = cg.AddComponent<Camera>(); aux.enabled = false; aux.clearFlags = CameraClearFlags.SolidColor; aux.nearClipPlane = 0.05f; aux.farClipPlane = 200; aux.allowMSAA = false; aux.allowHDR = false; aux.cullingMask = ~(1 << LAYER);
      var cd = cg.AddComponent<UniversalAdditionalCameraData>(); cd.renderPostProcessing = false; cd.antialiasing = AntialiasingMode.None; cd.renderShadows = false;
      cRT = new RenderTexture(RW, RH, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 1, filterMode = FilterMode.Bilinear }; nRT = new RenderTexture(RW, RH, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear) { antiAliasing = 1, filterMode = FilterMode.Point }; dRT = new RenderTexture(RW, RH, 24, RenderTextureFormat.ARGBFloat, RenderTextureReadWrite.Linear) { antiAliasing = 1, filterMode = FilterMode.Point };
      cRT.Create(); nRT.Create(); dRT.Create(); probe = new Texture2D(1, 1, TextureFormat.RGBAFloat, false, true);
      screen = Stage.Shaded("ClaudeShorts/InkScreen"); screen.SetTexture("_InkCol", cRT); screen.SetTexture("_InkN", nRT); screen.SetTexture("_InkD", dRT); screen.SetVector("_InkTexel", new Vector4(1f / RW, 1f / RH, 0, 0)); screen.SetVector("_InkRange", new Vector4(NEAR, FAR, 0, 0));
      var mesh = new Mesh(); mesh.vertices = new[] { new Vector3(-1, -1, 0), new Vector3(1, -1, 0), new Vector3(-1, 1, 0), new Vector3(1, 1, 0) }; mesh.triangles = new[] { 0, 2, 1, 1, 2, 3 }; mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 1e5f);
      Stage.MeshObj(mesh, screen, null, "screen").layer = LAYER; Stage.cam.cullingMask = 1 << LAYER;
      Shader.SetGlobalVector("_InkSun", new Vector3(-0.35f, 0.8f, -0.5f)); Shader.SetGlobalFloat("_InkFlat", FLAT);
    }
    void Render(int mode, RenderTexture rt, Color bg) { Shader.SetGlobalFloat("_InkMode", mode); aux.backgroundColor = bg; aux.targetTexture = rt; aux.Render(); }
    Color Read(RenderTexture rt, Vector3 w, bool flip) { var v = aux.WorldToViewportPoint(w); int x = Mathf.Clamp((int)(v.x * RW), 0, RW - 1), y = Mathf.Clamp((int)(v.y * RH), 0, RH - 1); if (flip) y = RH - 1 - y; var keep = RenderTexture.active; RenderTexture.active = rt; probe.ReadPixels(new Rect(x, y, 1, 1), 0, 0, false); RenderTexture.active = keep; return probe.GetPixel(0, 0); }
    float Truth(Vector3 w) { return Vector3.Dot(w - aux.transform.position, aux.transform.forward); }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name;
      float z = n == "D4" ? Stage.Ease(Stage.Seg(t, 0.15f, 1.05f)) : n == "D5" ? 1 : n == "D6" ? 1 - Stage.Ease(Stage.Seg(t, 0.05f, 0.85f)) : 0; float fov = Mathf.Lerp(30, 10.5f, z);
      Stage.Look(EYE, Vector3.Lerp(AT, crease + new Vector3(-0.1f, 0.1f, 0), z), fov); var cam = Stage.cam; cam.aspect = Stage.W / (float)Stage.H;
      aux.transform.SetPositionAndRotation(cam.transform.position, cam.transform.rotation); aux.fieldOfView = fov; aux.aspect = cam.aspect;
      float wave = n == "D1" ? Stage.Ease(Stage.Seg(t, 0.55f * T, 0.55f * T + 0.4f)) : n == "D6" ? Stage.Ease(Stage.Seg(t, 0.5f * T, 0.5f * T + 0.4f)) : n == "D7" ? 1 : 0; arm.localRotation = Quaternion.Euler(0, 0, wave * (150 + 20 * Mathf.Sin(t * 9)));
      Render(0, cRT, Stage.Hex(0xe2b072)); Render(1, nRT, new Color(0.5f, 0.5f, 0f, 1)); Render(2, dRT, new Color(100, 100, 100, 1));
      if (!checkedOnce) { // the distance and direction pictures must hold what the labels claim
        float want = Truth(wallP), a = Read(dRT, wallP, false).r, b = Read(dRT, wallP, true).r; float wg = Truth(groundP), ga = Read(dRT, groundP, false).r, gb = Read(dRT, groundP, true).r;
        bool okA = Mathf.Abs(a - want) < 0.01f * want && Mathf.Abs(ga - wg) < 0.01f * wg, okB = Mathf.Abs(b - want) < 0.01f * want && Mathf.Abs(gb - wg) < 0.01f * wg;
        if (!okA && !okB) throw new Exception("Ep159: distance picture is wrong, wall " + want + " read " + a + " / " + b + ", ground " + wg + " read " + ga + " / " + gb); flipRead = !okA;
        var nw = Read(nRT, wallP, flipRead); var ng = Read(nRT, groundP, flipRead); if (Mathf.Abs(nw.b) > 0.03f || Mathf.Abs(nw.r - 0.5f) > 0.03f || Mathf.Abs(ng.g - 1) > 0.03f) throw new Exception("Ep159: direction picture is wrong, wall " + nw + " ground " + ng); checkedOnce = true; }
      float split = 0, vL = 0, vR = 0, edL = 0, edR = 0, enL = 0, enR = 0, ph = 0; Color ink = new Color(0.012f, 0.01f, 0.016f), yel = Stage.Hex(0xffe14a).linear, wht = Color.white, dL = ink, dR = ink, nL = ink, nR = ink;
      switch (n) {
        case "D2": split = Stage.Ease(Stage.Seg(t, 0.2f * T, 0.2f * T + 1.1f)); vL = 1; break;
        case "D3": { float tb = 0.62f * T; if (t < tb) { split = Stage.Ease(Stage.Seg(t, 0.12f * T, 0.12f * T + 1.0f)); vL = vR = 1; edL = 1; dL = yel; } else { ph = 1; split = Stage.Ease(Stage.Seg(t, tb, tb + 0.9f)); vL = 0; edL = 1; vR = 1; edR = 1; dR = yel; } break; }
        case "D4": edL = edR = 1; break;
        case "D5": { float ta = 0.4f * T; if (t < ta) { split = Stage.Ease(Stage.Seg(t, 0.08f * T, 0.08f * T + 0.9f)); vL = 2; vR = 0; edR = 1; } else { ph = 1; split = Stage.Ease(Stage.Seg(t, ta, ta + 0.9f)); vL = vR = 2; enL = 1; nL = wht; } break; }
        case "D6": split = Stage.Ease(Stage.Seg(t, 0.3f * T, 0.3f * T + 1.2f)); edL = enL = 1; break;
        case "D7": edL = edR = enL = enR = 1; break;
      }
      float k = n == "D7" ? Stage.Ease(Stage.Seg(t, 0.15f * T, 0.7f * T)) : 0, dt = DT0 * Mathf.Pow(0.2f, k), nt = NT0 * Mathf.Pow(0.012f, k);
      screen.SetVector("_InkSplit", new Vector4(split, vL, vR, 1)); screen.SetVector("_InkEdge", new Vector4(edL, edR, enL, enR)); screen.SetVector("_InkThr", new Vector4(dt, nt, WIDE, 0)); screen.SetColor("_InkDL", dL); screen.SetColor("_InkDR", dR); screen.SetColor("_InkNL", nL); screen.SetColor("_InkNR", nR);
      var head = headT.position; Stage.Val("dRobot", Read(dRT, head + new Vector3(0.05f, 0, -0.1f), flipRead).r); Stage.Val("dWall", Read(dRT, wallP, flipRead).r); Stage.Val("dC1", Read(dRT, creaseA, flipRead).r); Stage.Val("dC2", Read(dRT, creaseB, flipRead).r); Stage.Mark("mCA", creaseA); Stage.Mark("mCB", creaseB);
      Stage.Val("vSplit", split); Stage.Val("vPh", ph); Stage.Val("vK", k); Stage.Val("vWave", wave); Stage.Val("vZoom", z);
      Stage.Mark("mHead", head); Stage.Mark("mTop", head + Vector3.up * 0.75f); Stage.Mark("mWall", wallP); Stage.Mark("mCrease", crease + Vector3.up * 0.1f); Stage.Mark("mHand", handT.position); Stage.Mark("mGround", new Vector3(-3.5f, 0, 3.6f)); Stage.Mark("mBarrel", barrelT.position + Vector3.up * 0.2f); Stage.Mark("mFeet", robot.position); Stage.Mark("mBody", robot.position + Vector3.up * 1.4f);
      Stage.Txt("snd", (n == "D2" || n == "D3" || n == "D5" || n == "D6") && split > 0.02f && split < 0.06f ? "whoosh" : "");
    }
  }
}
