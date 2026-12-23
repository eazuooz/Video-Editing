using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
namespace ClaudeShorts {
  // 180: one ball, one colour. A hand-written lighting formula (Pbr.shader) gets its parts switched on one at a time:
  // shading from the lamp, the highlight, roughness, metal, and the reflection of the room.
  // The room is really captured into a cube picture from the ball's place, like a reflection probe; the ball's colour never changes.
  // The room, the lamp, the colour and every value are our own.
  public class Ep180 : IEpisode {
    const int LAYER = 1, CS = 512; const float R0 = 0.2f, RROUGH = 0.62f, SP = 2.15f;
    static readonly Vector3 C = new Vector3(0, 1, 0); static readonly Vector3 SUN = new Vector3(-0.5f, 0.62f, -0.6f).normalized; const int BASE = 0xf5a25a;
    RenderTexture cube; Texture2D probe; Transform[] ball = new Transform[4]; Material[] mat = new Material[4];
    static Mesh Sphere(int lon, int lat) {
      var v = new List<Vector3>(); var tr = new List<int>();
      for (int j = 0; j <= lat; j++) { float th = Mathf.PI * j / lat; for (int i = 0; i <= lon; i++) { float ph = 2 * Mathf.PI * i / lon; v.Add(new Vector3(Mathf.Sin(th) * Mathf.Cos(ph), Mathf.Cos(th), Mathf.Sin(th) * Mathf.Sin(ph))); } }
      for (int j = 0; j < lat; j++) for (int i = 0; i < lon; i++) { int a = j * (lon + 1) + i, b = a + lon + 1; tr.Add(a); tr.Add(a + 1); tr.Add(b); tr.Add(a + 1); tr.Add(b + 1); tr.Add(b); }
      var m = new Mesh(); m.SetVertices(v); m.SetTriangles(tr, 0); m.SetNormals(v); m.RecalculateBounds(); return m;
    }
    static GameObject NoShadow(GameObject g) { g.GetComponent<Renderer>().shadowCastingMode = ShadowCastingMode.Off; return g; }
    Color Face(CubemapFace f) { var keep = RenderTexture.active; Graphics.SetRenderTarget(cube, 0, f); probe.ReadPixels(new Rect(CS / 2 - 4, CS / 2 - 4, 8, 8), 0, 0, false); RenderTexture.active = keep; Color s = Color.black; foreach (var c in probe.GetPixels()) s += c; return s / 64f; }
    public void Build() {
      Stage.sun.transform.rotation = Quaternion.LookRotation(-SUN); Stage.sun.intensity = 1.15f; Stage.cam.backgroundColor = Stage.Hex(0x0b0e14);
      var room = Stage.Group("room").transform; var tA = Stage.Lit(Stage.Hex(0x5a647c), 0.3f); var tB = Stage.Lit(Stage.Hex(0x343c4e), 0.3f); var wall = Stage.Lit(Stage.Hex(0x2a3144), 0.1f);
      for (int ix = -6; ix < 6; ix++) for (int iz = -11; iz < 6; iz++) Stage.Box(new Vector3(ix * 2 + 1, -0.05f, iz * 2 + 1), new Vector3(2, 0.1f, 2), ((ix + iz) & 1) == 0 ? tA : tB, room);
      NoShadow(Stage.Box(new Vector3(0, 5, 12.2f), new Vector3(24.8f, 10.4f, 0.4f), wall, room)); NoShadow(Stage.Box(new Vector3(0, 5, -22.2f), new Vector3(24.8f, 10.4f, 0.4f), wall, room));
      NoShadow(Stage.Box(new Vector3(-12.2f, 5, -5), new Vector3(0.4f, 10.4f, 35), wall, room)); NoShadow(Stage.Box(new Vector3(12.2f, 5, -5), new Vector3(0.4f, 10.4f, 35), wall, room)); NoShadow(Stage.Box(new Vector3(0, 10.2f, -5), new Vector3(24.8f, 0.4f, 35), wall, room));
      // lamps and coloured panels: they are what the ball will mirror
      var soft = NoShadow(Stage.Box(C + SUN * 9, new Vector3(4.4f, 4.4f, 0.1f), Stage.Flat(Stage.Hex(0xfff6e8)), room)); soft.transform.rotation = Quaternion.LookRotation(SUN);
      NoShadow(Stage.Box(new Vector3(0, 9.9f, -2), new Vector3(11, 0.1f, 11), Stage.Flat(Stage.Hex(0xcfdcf5)), room));
      NoShadow(Stage.Box(new Vector3(11.9f, 3.2f, -1), new Vector3(0.1f, 5.6f, 13), Stage.Flat(Stage.Hex(0x2fd3c1)), room)); NoShadow(Stage.Box(new Vector3(-11.9f, 3.2f, -1), new Vector3(0.1f, 5.6f, 13), Stage.Flat(Stage.Hex(0xff6b5e)), room));
      foreach (float sx in new[] { -4.6f, 4.6f }) NoShadow(Stage.Box(new Vector3(sx, 4.2f, 11.9f), new Vector3(0.4f, 7.5f, 0.1f), Stage.Flat(Stage.Hex(0x5aa0ff)), room));
      NoShadow(Stage.Box(new Vector3(-5, 3.0f, -9), new Vector3(1.1f, 5.8f, 0.1f), Stage.Flat(Stage.Hex(0xff5ad1)), room)); NoShadow(Stage.Box(new Vector3(5, 3.0f, -9), new Vector3(1.1f, 5.8f, 0.1f), Stage.Flat(Stage.Hex(0xffd84a)), room));
      for (int i = -1; i <= 1; i++) NoShadow(Stage.Box(new Vector3(i * 7.2f, 4.2f, -21.9f), new Vector3(5.6f, 6.2f, 0.1f), Stage.Flat(Stage.Hex(0xdfe8ff)), room));
      Stage.Box(new Vector3(-1.95f, 0.45f, 2.4f), Vector3.one * 0.9f, Stage.Lit(Stage.Hex(0xe5484d), 0.5f), room).transform.rotation = Quaternion.Euler(0, 25, 0);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(2.0f, 0.6f, 2.1f), new Vector3(0.85f, 0.6f, 0.85f), Stage.Lit(Stage.Hex(0x3b82f6), 0.5f), room);
      // the picture of the surroundings, taken from where the ball sits
      var pg = new GameObject("probe"); var pc = pg.AddComponent<Camera>(); pc.enabled = false; pc.transform.position = C; pc.clearFlags = CameraClearFlags.SolidColor; pc.backgroundColor = Stage.Hex(0x0b0e14); pc.nearClipPlane = 0.05f; pc.farClipPlane = 200; pc.cullingMask = ~(1 << LAYER); pc.allowHDR = false; pc.allowMSAA = false;
      var pd = pg.AddComponent<UniversalAdditionalCameraData>(); pd.renderPostProcessing = false; pd.antialiasing = AntialiasingMode.None; pd.renderShadows = true;
      cube = new RenderTexture(CS, CS, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { dimension = TextureDimension.Cube, useMipMap = true, autoGenerateMips = false, filterMode = FilterMode.Trilinear, antiAliasing = 1 }; cube.Create();
      if (!pc.RenderToCubemap(cube, 63)) throw new Exception("Ep180: the surroundings picture could not be captured"); cube.GenerateMips();
      probe = new Texture2D(8, 8, TextureFormat.RGBA32, false, false);
      Color px = Face(CubemapFace.PositiveX), nx = Face(CubemapFace.NegativeX), py = Face(CubemapFace.PositiveY), ny = Face(CubemapFace.NegativeY);
      if (!(px.g > px.r * 1.5f && nx.r > nx.g * 1.3f && py.g > 0.6f && ny.g < 0.4f)) throw new Exception("Ep180: the surroundings picture is turned the wrong way: +x " + px + " -x " + nx + " +y " + py + " -y " + ny);
      Shader.SetGlobalTexture("_PbrCube", cube); Shader.SetGlobalFloat("_PbrMips", cube.mipmapCount - 2); Shader.SetGlobalVector("_PbrSun", SUN); Shader.SetGlobalVector("_PbrSunCol", new Vector4(3.2f, 3.1f, 2.95f, 1));
      var mesh = Sphere(128, 80); float[] xs = { -1.5f * SP, -0.5f * SP, 0.5f * SP, 1.5f * SP }; float[] rr = { R0, RROUGH, R0, RROUGH }; float[] mm = { 0, 0, 1, 1 };
      for (int i = 0; i < 4; i++) { mat[i] = Stage.Shaded("ClaudeShorts/Pbr"); mat[i].SetColor("_Base", Stage.Hex(BASE)); mat[i].SetFloat("_Rough", rr[i]); mat[i].SetFloat("_Metal", mm[i]); var g = Stage.MeshObj(mesh, mat[i], null, "ball" + i); g.layer = LAYER; ball[i] = g.transform; ball[i].position = new Vector3(xs[i], 1, 0); }
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name; float shade = 1, spec = 1, env = 1, rough = R0, metal = 0, pull = 0, ang = -8;
      switch (n) {
        case "D1": shade = 0; spec = 0; env = 0; break;
        case "D2": shade = Stage.Ease(Stage.Seg(t, 0.22f * T, 0.22f * T + 1.0f)); spec = 0; env = 0; break;
        case "D3": spec = Stage.Ease(Stage.Seg(t, 0.2f * T, 0.2f * T + 0.8f)); env = 0; break;
        case "D4": env = 0; rough = Mathf.Lerp(R0, RROUGH, Stage.Ease(Stage.Seg(t, 0.12f * T, 0.55f * T))); rough = Mathf.Lerp(rough, R0, Stage.Ease(Stage.Seg(t, 0.74f * T, 0.97f * T))); break;
        case "D5": env = 0; metal = Stage.Ease(Stage.Seg(t, 0.25f * T, 0.25f * T + 1.3f)); break;
        case "D6": metal = 1; env = Stage.Ease(Stage.Seg(t, 0.12f * T, 0.12f * T + 1.2f)); ang = Mathf.Lerp(-8, 8, Stage.Ease(Stage.Seg(t, 0.1f * T, T))); break;
        case "D7": metal = 1; pull = Stage.Ease(Stage.Seg(t, 0, 1.3f)); ang = Mathf.Lerp(8, 0, pull); break;
      }
      Shader.SetGlobalFloat("_PbrShade", shade); Shader.SetGlobalFloat("_PbrSpec", spec); Shader.SetGlobalFloat("_PbrEnv", env);
      // the hero ball is ball 2; in the last shot it slides to its place in the line-up and the other three appear
      float[] xs = { -1.5f * SP, -0.5f * SP, 0.5f * SP, 1.5f * SP }; float[] at = { 0.9f, 1.3f, 0, 1.7f }; bool pop = false;
      for (int i = 0; i < 4; i++) {
        float sc = i == 2 ? 1 : n == "D7" ? Stage.Ease(Stage.Seg(t, at[i], at[i] + 0.45f)) : 0; ball[i].localScale = Vector3.one * Mathf.Max(sc, 0.0001f); ball[i].gameObject.SetActive(sc > 0.001f);
        ball[i].position = new Vector3(i == 2 ? Mathf.Lerp(0, xs[2], pull) : xs[i], 1, 0); Stage.Val("vS" + i, sc); Stage.Mark("mB" + i, new Vector3(ball[i].position.x, 0, 0)); if (i != 2 && sc > 0.02f && sc < 0.12f) pop = true;
      }
      mat[2].SetFloat("_Rough", rough); mat[2].SetFloat("_Metal", metal);
      float dist = Mathf.Lerp(6.45f, 17.2f, pull), h = Mathf.Lerp(1.7f, 2.7f, pull); var look = new Vector3(0, Mathf.Lerp(0.95f, 0.75f, pull), 0);
      Stage.Look(look + Quaternion.Euler(0, ang, 0) * new Vector3(0, h - look.y, -dist), look, 28);
      var hero = ball[2].position; var v0 = (Stage.cam.transform.position - hero).normalized; var hi = hero + (SUN + v0).normalized;
      Stage.Mark("mBall", hero); Stage.Mark("mTop", hero + Vector3.up); Stage.Mark("mHi", hi);
      Stage.Val("vShade", shade); Stage.Val("vSpec", spec); Stage.Val("vEnv", env); Stage.Val("vRough", rough); Stage.Val("vMetal", metal); Stage.Val("vPull", pull);
      bool sw = (n == "D2" && shade > 0.02f && shade < 0.08f) || (n == "D3" && spec > 0.02f && spec < 0.08f) || (n == "D5" && metal > 0.02f && metal < 0.08f) || (n == "D6" && env > 0.02f && env < 0.08f);
      Stage.Txt("snd", sw ? "whoosh" : pop ? "knock" : "");
    }
  }
}
