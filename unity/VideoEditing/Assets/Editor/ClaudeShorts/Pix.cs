using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
namespace ClaudeShorts {
  // Pixel kit shared by the episodes that draw their own world: textures, meshes and people, all made in code at 16 pixels per metre.
  public static class Pix {
    public static float H(int a, int b, int c) { unchecked { uint h = (uint)(a * 374761393 + b * 668265263 + c * 1274126177); h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffff) / 16777216f; } }
    public static Color C(int rgb, float k = 1) { var c = Stage.Hex(rgb); return new Color(Mathf.Clamp01(c.r * k), Mathf.Clamp01(c.g * k), Mathf.Clamp01(c.b * k), 1); }
    public static readonly Color NONE = new Color(0, 0, 0, 0);
    public static Texture2D Tex(int w, int h, Func<int, int, Color> f, bool clamp = false) {
      var t = new Texture2D(w, h, TextureFormat.RGBA32, false); t.filterMode = FilterMode.Point; t.wrapMode = clamp ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
      var c = new Color[w * h]; for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) c[y * w + x] = f(x, y); t.SetPixels(c); t.Apply(false); return t;
    }
    public static Material Mat(Texture2D t, bool clip = false, Texture2D glow = null) {
      var m = Stage.Lit(Color.white, 0.02f); m.SetTexture("_BaseMap", t); m.SetFloat("_Cull", 0); m.SetFloat("_SpecularHighlights", 0); m.EnableKeyword("_SPECULARHIGHLIGHTS_OFF"); m.SetFloat("_EnvironmentReflections", 0); m.EnableKeyword("_ENVIRONMENTREFLECTIONS_OFF");
      if (clip) { m.SetFloat("_AlphaClip", 1); m.SetFloat("_Cutoff", 0.5f); m.EnableKeyword("_ALPHATEST_ON"); m.renderQueue = 2450; }
      if (glow != null) { m.EnableKeyword("_EMISSION"); m.SetTexture("_EmissionMap", glow); m.SetColor("_EmissionColor", Color.black); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive; }
      return m;
    }
    // ---------- meshes ----------
    public class MB {
      public List<Vector3> v = new List<Vector3>(), n = new List<Vector3>(); public List<Vector2> uv = new List<Vector2>(); public List<int> t = new List<int>();
      public void Quad(Vector3 o, Vector3 ux, Vector3 uy, float u0, float v0, float u1, float v1, Vector3? nn = null) {
        int s = v.Count; var k = nn ?? Vector3.Cross(uy, ux).normalized; v.Add(o); v.Add(o + uy); v.Add(o + uy + ux); v.Add(o + ux); for (int i = 0; i < 4; i++) n.Add(k);
        uv.Add(new Vector2(u0, v0)); uv.Add(new Vector2(u0, v1)); uv.Add(new Vector2(u1, v1)); uv.Add(new Vector2(u1, v0)); t.AddRange(new[] { s, s + 1, s + 2, s, s + 2, s + 3 });
      }
      public void Tri(Vector3 a, Vector3 b, Vector3 c, float uvk) { int s = v.Count; var k = Vector3.Cross(b - a, c - a).normalized; foreach (var p in new[] { a, b, c }) { v.Add(p); n.Add(k); uv.Add(new Vector2((p.x + p.z) * uvk, p.y * uvk)); } t.AddRange(new[] { s, s + 1, s + 2 }); }
      public void Box(Vector3 c, Vector3 s, float k) {
        var h = s / 2; Quad(c + new Vector3(-h.x, -h.y, -h.z), new Vector3(s.x, 0, 0), new Vector3(0, s.y, 0), 0, 0, s.x * k, s.y * k); Quad(c + new Vector3(h.x, -h.y, -h.z), new Vector3(0, 0, s.z), new Vector3(0, s.y, 0), 0, 0, s.z * k, s.y * k);
        Quad(c + new Vector3(-h.x, -h.y, h.z), new Vector3(0, 0, -s.z), new Vector3(0, s.y, 0), 0, 0, s.z * k, s.y * k); Quad(c + new Vector3(h.x, -h.y, h.z), new Vector3(-s.x, 0, 0), new Vector3(0, s.y, 0), 0, 0, s.x * k, s.y * k); Quad(c + new Vector3(-h.x, h.y, -h.z), new Vector3(s.x, 0, 0), new Vector3(0, 0, s.z), 0, 0, s.x * k, s.z * k);
      }
      public Mesh Make() { var m = new Mesh { indexFormat = IndexFormat.UInt32 }; m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetTriangles(t, 0); m.RecalculateBounds(); return m; }
    }
    // ---------- pixel people ----------
    public static readonly string[] FRONT = { "....oooooooo....", "...ohhHHHHhho...", "..ohhHHHHHHhho..", "..ohHHHHHHHHho..", ".ohhHHhhHHHhhho.", ".ohhhsshhsshhho.", ".ohhssssssssSho.", ".ohssessssesSho.", ".ohssessssesSho.", "..oSssssssssSo..", "...oSSssssSSo...", "..orrrrrrrrrro..", ".obRrrrrrrrrRbo.", ".obbbRrrrrRbbBo.", "obbobbbbbbbbobBo", "obbobbbbbbbbobBo", "ossobBbbbbBbosSo", ".ooyyyyyyyyyyoo.", "...obbbbbbbBo...", "...oBbbBBbbBo...", "...oppPooPppo...", "...okkkookkko...", "...okkKookkKo...", "....ooo..ooo...." };
    public static readonly string[] SIDE = { ".....ooooooo....", "...oohhHHHHho...", "..ohhhHHHHHHho..", "..ohhhHHHHHHHo..", ".ohhhhhHHHhhho..", ".ohhhhhhhsshho..", ".ohhhhhhsssssSo.", ".ohhhShhssesso..", ".ohhhSshssesso..", "..ohhSsssssSSo..", "...oohSssssso...", "..orrrrrrrrro...", ".orrRbRrrrrRo...", "orro.obbbbbbbo..", ".oo..obbBobbbo..", ".....obbBobbbo..", ".....obbssbbbo..", ".....oyyssyyyo..", ".....obbbbbBBo..", ".....oBbbbbBBo..", "......oppPppo...", "......okkKkko...", "......okkkkkko..", ".......oooooo..." };
    public static readonly string[] STRIDE = { ".....oppooPpo...", "....okko..okko..", "....okkko.okkko.", ".....ooo...ooo.." };
    public static readonly Dictionary<char, int> PAL = new Dictionary<char, int> { { 'o', 0x2a1a2e }, { 'h', 0x8a4b2a }, { 'H', 0xbf7440 }, { 's', 0xf4c89e }, { 'S', 0xd99a73 }, { 'e', 0x2a1a2e }, { 'r', 0xe0463e }, { 'R', 0xa82c34 }, { 'b', 0x3f7bd6 }, { 'B', 0x2a4f9a }, { 'y', 0xf0c14e }, { 'p', 0x6a5578 }, { 'P', 0x4c3c5a }, { 'k', 0x7a4a2c }, { 'K', 0x54301e } };
    public static Texture2D Person(string[] rows, Dictionary<char, int> swap = null) {
      if (rows.Length != 24) throw new Exception("person rows"); foreach (var r in rows) if (r.Length != 16) throw new Exception("person row width " + r);
      return Tex(16, 24, (x, y) => { char c = rows[23 - y][x]; if (c == '.') return NONE; int v; if (swap == null || !swap.TryGetValue(c, out v)) v = PAL[c]; return C(v); }, true);
    }
    public class Doll {
      public GameObject g, cast; public Material m, cm; public Texture2D[] front, side; Texture2D now;
      public void Show(Texture2D t, bool left) { if (t != now) { m.SetTexture("_BaseMap", t); m.SetTexture("_EmissionMap", t); cm.SetTexture("_BaseMap", t); now = t; } var s = g.transform.localScale; g.transform.localScale = new Vector3(left ? -1 : 1, s.y, 1); }
      // sticker = 1: the picture ignores every light in the scene, 0: it is lit like the houses
      public void Paper(float sticker) { float k = 1 - sticker; m.SetColor("_BaseColor", new Color(k, k, k, 1)); m.SetColor("_EmissionColor", new Color(sticker, sticker, sticker, 1)); }
    }
    public static Mesh dollMesh;
    public static Doll MakeDoll(Dictionary<char, int> swap, Transform p) {
      if (dollMesh == null) { var b = new MB(); b.Quad(new Vector3(-0.5f, 0, 0), Vector3.right, new Vector3(0, 1.5f, 0), 0, 0, 1, 1, new Vector3(0, 0.72f, -0.69f)); dollMesh = b.Make(); }
      var strideRows = (string[])SIDE.Clone(); for (int i = 0; i < 4; i++) strideRows[20 + i] = STRIDE[i];
      var d = new Doll { front = new[] { Person(FRONT, swap) }, side = new[] { Person(SIDE, swap), Person(strideRows, swap) } }; d.m = Mat(d.front[0], true, d.front[0]); d.g = Stage.MeshObj(dollMesh, d.m, p, "person"); d.g.GetComponent<MeshRenderer>().shadowCastingMode = ShadowCastingMode.Off; d.m.SetFloat("_ReceiveShadows", 0); d.m.EnableKeyword("_RECEIVE_SHADOWS_OFF");
      d.cm = Mat(d.front[0], true); d.cast = Stage.MeshObj(dollMesh, d.cm, d.g.transform, "shadow"); d.cast.GetComponent<MeshRenderer>().shadowCastingMode = ShadowCastingMode.ShadowsOnly; return d;
    }
    public static Color Brick(int x, int y, int b, float seed) { int r = y / 4, o = (r % 2) * 4, c = (x + o) / 8; if (y % 4 == 0 || (x + o) % 8 == 0) return C(b, 0.62f); return C(b, 0.86f + 0.24f * H(r, c, (int)seed) + (y % 4 == 3 ? 0.06f : 0)); }
    public static Color Tile(int x, int y, int b) { int r = y / 6, o = (r % 2) * 3, c = (x + o) / 6, a = y % 6, q = (x + o) % 6; if (a == 0) return C(b, 0.45f); if (q == 0) return C(b, 0.62f); return C(b, 0.80f + 0.05f * a + 0.16f * (H(r, c, 9) - 0.5f)); }
  }
}
