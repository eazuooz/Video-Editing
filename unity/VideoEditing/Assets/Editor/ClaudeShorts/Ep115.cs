using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 115: grains in a grid. D1 and D2 show the rules on a few big cubes; D3-D5 run the same rules on 27,000 cells. The grid is split into blocks and each block keeps the smallest
  // rectangle around what moved last time; only cells inside those rectangles are looked at. In D4 digging does not report the change, in D5 it does.
  public class Ep115 : IEpisode {
    const int W = 180, H = 150, C = 30, CX = W / C, CY = H / C; const byte AIR = 0, ROCK = 1, SAND = 2, WATER = 3, DIRT = 4, WOOD = 5; const float PX0 = 42, PY0 = 62, SC = 5;
    struct Box { public int x0, y0, x1, y1; public bool On { get { return x1 >= x0; } } public int Area { get { return On ? (x1 - x0 + 1) * (y1 - y0 + 1) : 0; } } public static Box None { get { return new Box { x0 = 999, y0 = 999, x1 = -1, y1 = -1 }; } } public void Add(int x, int y) { x0 = Math.Min(x0, x); y0 = Math.Min(y0, y); x1 = Math.Max(x1, x); y1 = Math.Max(y1, y); } }
    class Snap { public byte[] cell, tint; public Box[] box; public int looked; }
    class World {
      public byte[] cell = new byte[W * H], tint = new byte[W * H]; readonly int[] stamp = new int[W * H]; Box[] now = new Box[CX * CY], next = new Box[CX * CY]; int tick; public int looked;
      public World() { var r = new System.Random(5); for (int i = 0; i < tint.Length; i++) tint[i] = (byte)r.Next(256); for (int i = 0; i < now.Length; i++) now[i] = next[i] = Box.None; }
      public byte Get(int x, int y) { return x < 0 || y < 0 || x >= W || y >= H ? ROCK : cell[y * W + x]; }
      public void Fill(int x0, int y0, int x1, int y1, byte m) { for (int y = Math.Max(0, y0); y <= Math.Min(H - 1, y1); y++) for (int x = Math.Max(0, x0); x <= Math.Min(W - 1, x1); x++) cell[y * W + x] = m; }
      public void Wake(int x, int y, int rx = 1) { for (int b = y - 1; b <= y + 1; b++) for (int a = x - rx; a <= x + rx; a++) if (a >= 0 && b >= 0 && a < W && b < H) next[b / C * CX + a / C].Add(a, b); }
      public void WakeAll() { for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) next[y / C * CX + x / C].Add(x, y); }
      void Move(int x, int y, int a, int b) { int i = y * W + x, j = b * W + a; byte m = cell[i], o = cell[j], t = tint[i]; cell[j] = m; cell[i] = o; tint[i] = tint[j]; tint[j] = t; stamp[j] = tick; if (o != AIR) stamp[i] = tick; int r = m == WATER || o == WATER ? 9 : 1; Wake(x, y, r); Wake(a, b, r); }
      bool Open(int x, int y, byte m) { byte o = Get(x, y); return o == AIR || (m == SAND && o == WATER); }
      // one pass, from the bottom row up; only inside the rectangles
      public void Step() {
        tick++; var q = now; now = next; next = q; for (int i = 0; i < next.Length; i++) next[i] = Box.None; looked = 0; foreach (var b in now) looked += b.Area; bool right = tick % 2 == 0;
        for (int y = 0; y < H; y++) for (int n = 0; n < W; n++) {
          int x = right ? n : W - 1 - n; var bx = now[y / C * CX + x / C]; if (x < bx.x0 || x > bx.x1 || y < bx.y0 || y > bx.y1) continue; int i = y * W + x; byte m = cell[i]; if ((m != SAND && m != WATER) || stamp[i] == tick) continue; int d = (x * 7 + y * 13 + tick) % 2 == 0 ? 1 : -1;
          if (Open(x, y - 1, m)) Move(x, y, x, y - 1); else if (Open(x + d, y - 1, m) && Open(x + d, y, m)) Move(x, y, x + d, y - 1); else if (Open(x - d, y - 1, m) && Open(x - d, y, m)) Move(x, y, x - d, y - 1);
          else if (m == WATER) { bool done = false; for (int s = 0; s < 2 && !done; s++) { int e = s == 0 ? d : -d; for (int k = 1; k <= 9; k++) { if (Get(x + e * k, y) != AIR) break; if (Get(x + e * k, y - 1) == AIR) { Move(x, y, x + e * k, y); done = true; break; } } } }
        }
      }
      public Snap Save() { return new Snap { cell = (byte[])cell.Clone(), tint = (byte[])tint.Clone(), box = (Box[])now.Clone(), looked = looked }; }
    }
    readonly List<Snap> settle = new List<Snap>(), dig = new List<Snap>(), wake = new List<Snap>(); Texture2D tex; GameObject panel, shovel, board1, board2, cover; readonly LineRenderer[] lines = new LineRenderer[CX * CY]; readonly GameObject[] dim = new GameObject[CX * CY]; const int LONG = 420;
    readonly Transform[] grain = new Transform[4]; Transform ringT, gl, gr, barL, barR; Material ok, no; Transform root1; List<Tick> ticks = new List<Tick>(); class Tick { public int g, x0, y0, x1, y1, cx, cy; public bool free; }
    class Man { public Transform g, head; public Transform[] leg = new Transform[2], arm = new Transform[2]; }
    static Transform S(Transform P, float x, float y, float z, float a, float b, float c, Material m) { return Stage.Prim(PrimitiveType.Sphere, new Vector3(x, y, z), new Vector3(a, b, c), m, P).transform; }
    static Dictionary<string, Mesh> meshes = new Dictionary<string, Mesh>();
    static Transform RB(Vector3 p, Vector3 s, float r, Material mat, Transform P) { // rounded box
      string key = s.ToString("F3") + r; Mesh m; if (!meshes.TryGetValue(key, out m) || m == null) {
      int n = 7; var v = new List<Vector3>(); var nn = new List<Vector3>(); var ix = new List<int>(); Vector3 h = s * 0.5f, inn = h - Vector3.one * r;
      for (int fc = 0; fc < 6; fc++) { int ax = fc / 2; float sg = fc % 2 * 2 - 1; int b0 = v.Count; for (int i = 0; i <= n; i++) for (int j = 0; j <= n; j++) { var q = Vector3.zero; q[ax] = sg * h[ax]; q[(ax + 1) % 3] = (i / (float)n * 2 - 1) * h[(ax + 1) % 3]; q[(ax + 2) % 3] = (j / (float)n * 2 - 1) * h[(ax + 2) % 3]; var c = new Vector3(Mathf.Clamp(q.x, -inn.x, inn.x), Mathf.Clamp(q.y, -inn.y, inn.y), Mathf.Clamp(q.z, -inn.z, inn.z)); var d = (q - c).normalized; v.Add(c + d * r); nn.Add(d); }
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { int a = b0 + i * (n + 1) + j, b = a + 1, c = a + n + 1, d = c + 1; var tri = sg > 0 ? new[] { a, c, b, b, c, d } : new[] { a, b, c, b, d, c }; var cr = Vector3.Cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]]); if (Vector3.Dot(cr, nn[a] + nn[d]) < 0) { int k = tri[1]; tri[1] = tri[2]; tri[2] = k; k = tri[4]; tri[4] = tri[5]; tri[5] = k; } ix.AddRange(tri); } }
      m = new Mesh(); m.SetVertices(v); m.SetNormals(nn); m.SetTriangles(ix, 0); m.RecalculateBounds(); meshes[key] = m; }
      var g = Stage.MeshObj(m, mat, P, "rounded box").transform; g.localPosition = p; return g; }
    static Man MakeMan(Material skin, Material shirt, Material pants, Material hair, Material shoe, Material dark) { var m = new Man(); m.g = Stage.Group("person").transform; RB(new Vector3(0, 0.88f, 0), new Vector3(0.62f, 0.66f, 0.40f), 0.16f, shirt, m.g);
      for (int i = 0; i < 2; i++) { float s = i * 2 - 1; m.leg[i] = Stage.Group("leg", m.g).transform; m.leg[i].localPosition = new Vector3(0.16f * s, 0.60f, 0); RB(new Vector3(0, -0.24f, 0), new Vector3(0.24f, 0.54f, 0.26f), 0.09f, pants, m.leg[i]); RB(new Vector3(0, -0.53f, -0.07f), new Vector3(0.25f, 0.15f, 0.42f), 0.07f, shoe, m.leg[i]);
        m.arm[i] = Stage.Group("arm", m.g).transform; m.arm[i].localPosition = new Vector3(0.34f * s, 1.10f, 0); RB(new Vector3(0, -0.20f, 0), new Vector3(0.18f, 0.48f, 0.18f), 0.08f, shirt, m.arm[i]); S(m.arm[i], 0, -0.46f, 0, 0.20f, 0.20f, 0.20f, skin); }
      m.head = Stage.Group("head", m.g).transform; m.head.localPosition = new Vector3(0, 1.24f, 0); S(m.head, 0, 0.30f, 0, 0.66f, 0.64f, 0.62f, skin); foreach (float s in new[] { -1f, 1f }) S(m.head, 0.14f * s, 0.32f, -0.29f, 0.09f, 0.14f, 0.05f, dark); S(m.head, 0, 0.42f, 0.06f, 0.71f, 0.52f, 0.66f, hair); return m; }

    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    const float UW = 2f * Stage.W / Stage.H; static Vector3 Px(float x, float y, float z = 0) { return new Vector3((x / Stage.W - 0.5f) * UW, 500 + (0.5f - y / Stage.H) * 2, z); } static Vector3 Cell(float x, float y, float z = 0) { return Px(PX0 + x * SC, PY0 + (H - y) * SC, z); }
    static World Cave() {
      var w = new World(); w.Fill(0, 0, W - 1, 7, ROCK); w.Fill(0, 0, 5, H - 1, ROCK); w.Fill(W - 6, 0, W - 1, H - 1, ROCK); for (int x = 6; x < W - 6; x++) { int h = (int)(12 + 4 * Mathf.Sin(x * 0.07f) + 2 * Mathf.Sin(x * 0.23f)); w.Fill(x, 8, x, h, DIRT); } return w;
    }
    static void Pile(World w, int cx, int y0, int half, byte m) { for (int k = 0; k < half; k++) w.Fill(cx - half + k + 1, y0 + k, cx + half - k - 1, y0 + k, m); }
    void Bake() {
      var w = Cave(); for (int x = 6; x < 76; x++) w.Fill(x, 60 + (int)(2 * Mathf.Sin(x * 0.2f)), x, 68 + (int)(1.6f * Mathf.Sin(x * 0.13f)), DIRT); w.Fill(112, 88, 150, 92, WOOD); for (int x = 84; x < 104; x++) { int h = (int)(34 * Mathf.Sin((x - 84) / 19f * Mathf.PI)); w.Fill(x, 12, x, 14 + h, DIRT); }
      w.Fill(22, 98, 66, 142, SAND); w.Fill(112, 100, 160, 138, WATER); w.WakeAll();
      for (int f = 0; f < LONG; f++) { for (int k = 0; k < 2; k++) { if (f * 2 + k < 250) { int x = 90 + (f * 2 + k) % 3; if (w.Get(x, H - 1) == AIR) { w.cell[(H - 1) * W + x] = SAND; w.Wake(x, H - 1); } } w.Step(); } settle.Add(w.Save()); }
      w = Cave(); w.Fill(34, 12, 146, 59, DIRT); for (int x = 26; x < 154; x++) { int e = x < 34 ? 34 - x : x > 146 ? x - 146 : 0; if (e > 0) w.Fill(x, 12, x, 59 - e * 5, DIRT); } Pile(w, 90, 60, 50, SAND); w.WakeAll(); for (int k = 0; k < 900; k++) w.Step();
      for (int f = 0; f < LONG; f++) { float t = f / 60f, p = Mathf.Clamp01((t - 0.35f) / 1.9f); if (t > 0.35f && p < 1) Carve(w, Mathf.Lerp(58, 122, p), 46, 15.6f, false); w.Step(); w.Step(); dig.Add(w.Save()); }
      for (int f = 0; f < LONG; f++) { if (f == 34) Carve(w, 90, 61, 2.2f, true); if (f % 3 != 2) w.Step(); wake.Add(w.Save()); }
      int mx = 0, last = 0; for (int f = 0; f < LONG; f++) { if (wake[f].looked > mx) mx = wake[f].looked; if (wake[f].looked > 0) last = f; } Debug.Log("SAND first " + settle[0].looked + " after3s " + settle[180].looked + " after4s " + settle[240].looked + " after5s " + settle[300].looked + " dig max " + dig[200].looked + " wake max " + mx + " last frame " + last);
    }
    static void Carve(World w, float cx, float cy, float r, bool tell) { for (int y = (int)(cy - r); y <= cy + r; y++) for (int x = (int)(cx - r); x <= cx + r; x++) if ((x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r && y > 14 && (tell || y < 60) && w.Get(x, y) != ROCK) { if (w.cell[y * W + x] == AIR) continue; w.cell[y * W + x] = AIR; if (tell) w.Wake(x, y); } }
    static readonly string[] GUY = { "..hhhh..", ".hhhhhh.", ".hssss..", ".sesse..", ".ssssss.", "..ssss..", ".bbbbbb.", "bbbbbbbb", "sbbbbbbs", ".bbbbbb.", ".kkkkkk.", ".kk..kk.", ".kk..kk.", ".oo..oo." };
    static bool[] Lawn(Snap s) { var g = new bool[W * H]; for (int x = 0; x < W; x++) for (int y = 0; y < H - 1; y++) if (s.cell[y * W + x] == DIRT && s.cell[(y + 1) * W + x] == AIR) { g[y * W + x] = true; if (y > 0) g[(y - 1) * W + x] = true; } return g; }
    bool[] lawn, lawnA, lawnB;
    void Paint(Snap s, int gx, int gy) {
      var px = new Color32[W * H]; for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        int i = y * W + x; byte m = s.cell[i]; float n = (s.tint[i] / 255f - 0.5f); Color c; switch (m) { case ROCK: { bool seam = y % 6 == 0 || (x + (y / 6) % 2 * 5) % 10 == 0; c = Stage.Hex(seam ? 0x4a536c : 0x6d7893); c *= 1 + n * 0.14f; break; } case SAND: c = Stage.Hex(0xf3c355) * (1 + n * 0.34f); break; case WATER: { bool top = y + 1 < H && s.cell[i + W] == AIR; c = Stage.Hex(top ? 0xbfeaff : 0x3f9fe6) * (1 + n * 0.05f); break; }
          case DIRT: { int up = 0; while (up < 3 && y + up + 1 < H && s.cell[i + W * (up + 1)] == DIRT) up++; bool grass = lawn[i]; c = Stage.Hex(grass ? 0x74c95c : 0x94623c) * (1 + n * 0.24f); break; } case WOOD: c = Stage.Hex(y % 5 == 2 ? 0x9a6636 : 0xc98d50) * (1 + n * 0.12f); break; default: { float g = y / (float)H; c = Color.Lerp(Stage.Hex(0x2a3458), Stage.Hex(0x3d5180), g); bool bump = Mathf.PerlinNoise(x * 0.045f + 3, y * 0.05f + 9) > 0.56f; if (bump) c *= 0.88f; break; } }
        c.a = 1; px[i] = c;
      }
      if (gx >= 0) for (int r = 0; r < GUY.Length; r++) for (int q = 0; q < 8; q++) { char k = GUY[r][q]; if (k == '.') continue; int x = gx + q, y = gy + GUY.Length - 1 - r; px[y * W + x] = k == 'h' ? Stage.Hex(0x5a3a26) : k == 's' ? Stage.Hex(0xf6cfa4) : k == 'e' ? Stage.Hex(0x20242e) : k == 'b' ? Stage.Hex(0x3f8fe0) : k == 'k' ? Stage.Hex(0x39415a) : Stage.Hex(0x7a4a2a); }
      tex.SetPixels32(px); tex.Apply(false);
    }
    void Board(Transform g, float w, float h, int wood) { RB(new Vector3(0, 0, 0.42f), new Vector3(w + 0.3f, h + 0.3f, 0.2f), 0.06f, L(0x26345a), g); for (int s = -1; s <= 1; s += 2) { RB(new Vector3(s * (w / 2 + 0.16f), 0, 0), new Vector3(0.3f, h + 0.62f, 1.0f), 0.09f, L(wood), g); RB(new Vector3(0, s * (h / 2 + 0.16f), 0), new Vector3(w + 0.62f, 0.3f, 1.0f), 0.09f, L(wood), g); } }
    void Slots(Transform g, int nx, int ny, Vector3 o) { var m = L(0x33436e); for (int x = 0; x < nx; x++) for (int y = 0; y < ny; y++) RB(o + new Vector3(x, y, 0.33f), new Vector3(0.90f, 0.90f, 0.06f), 0.03f, m, g); }
    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x14233c); Stage.sun.transform.rotation = Quaternion.Euler(42, -28, 0); Stage.sun.shadowStrength = 0.55f; Bake(); lawnA = Lawn(settle[0]); lawnB = Lawn(dig[0]); ok = Stage.Glow(Stage.Hex(0x37e0a0), 0.6f); no = Stage.Glow(Stage.Hex(0xff4b3e), 0.6f);
      tex = new Texture2D(W, H, TextureFormat.RGBA32, false, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; var um = new Material(Shader.Find("Universal Render Pipeline/Unlit")); um.SetTexture("_BaseMap", tex); um.SetColor("_BaseColor", Color.white); panel = new GameObject("panel"); var q = GameObject.CreatePrimitive(PrimitiveType.Quad); UnityEngine.Object.DestroyImmediate(q.GetComponent<Collider>()); q.GetComponent<MeshRenderer>().sharedMaterial = um; q.transform.SetParent(panel.transform, false); q.transform.position = Cell(W / 2f, H / 2f); float u = SC / Stage.H * 2; q.transform.localScale = new Vector3(W * u, H * u, 1);
      var frame = L(0xb57a45); foreach (int s in new[] { -1, 1 }) { RB(Cell(W / 2f + s * (W / 2f + 2.0f), H / 2f, -0.02f), new Vector3(4.4f * u, (H + 8.4f) * u, 0.1f), 0.012f, frame, panel.transform); RB(Cell(W / 2f, H / 2f + s * (H / 2f + 2.0f), -0.02f), new Vector3((W + 8.4f) * u, 4.4f * u, 0.1f), 0.012f, frame, panel.transform); }
      var gm = Stage.Flat(Stage.Hex(0x4dffb4)); var dm = Stage.Flat(Stage.Hex(0x0b1426, 0.42f)); for (int i = 0; i < lines.Length; i++) { lines[i] = Stage.Line(gm, 0.0085f, panel.transform); var d = GameObject.CreatePrimitive(PrimitiveType.Quad); UnityEngine.Object.DestroyImmediate(d.GetComponent<Collider>()); d.GetComponent<MeshRenderer>().sharedMaterial = dm; d.transform.SetParent(panel.transform, false); d.transform.position = Cell((i % CX + 0.5f) * C, (i / CX + 0.5f) * C, -0.004f); d.transform.localScale = new Vector3((C - 0.5f) * u, (C - 0.5f) * u, 1); dim[i] = d; }
      shovel = new GameObject("shovel"); var T = shovel.transform; RB(new Vector3(0, 0.23f, 0), new Vector3(0.035f, 0.34f, 0.035f), 0.012f, L(0xd79a55), T); RB(new Vector3(0, 0.41f, 0), new Vector3(0.12f, 0.035f, 0.04f), 0.014f, L(0xe8503f), T); RB(new Vector3(0, 0.02f, 0), new Vector3(0.13f, 0.15f, 0.03f), 0.014f, L(0xcfd8e8, 0.6f), T); var tip = Stage.MeshObj(Stage.Cone(4), L(0xcfd8e8, 0.6f), T); tip.transform.localRotation = Quaternion.Euler(180, 45, 0); tip.transform.localPosition = new Vector3(0, -0.05f, 0); tip.transform.localScale = new Vector3(0.085f, 0.07f, 0.03f);
      board1 = new GameObject("b1"); root1 = board1.transform; Board(root1, 7, 6, 0xb57a45); Slots(root1, 7, 6, new Vector3(-3, -2.5f, 0)); for (int i = 0; i < 4; i++) grain[i] = RB(Vector3.zero, Vector3.one * 0.86f, 0.12f, L(new[] { 0xf6c33c, 0xf0a93a, 0xffd86a, 0xe99a34 }[i], 0.3f), root1).transform; ringT = Stage.Group("ring", root1).transform; foreach (int s in new[] { -1, 1 }) { RB(new Vector3(s * 0.46f, 0, 0), new Vector3(0.09f, 1.01f, 0.09f), 0.03f, ok, ringT); RB(new Vector3(0, s * 0.46f, 0), new Vector3(1.01f, 0.09f, 0.09f), 0.03f, ok, ringT); }
      board2 = new GameObject("b2"); foreach (int s in new[] { -1, 1 }) { var g = new GameObject("side" + s); g.transform.SetParent(board2.transform, false); g.transform.localPosition = new Vector3(s * 2.75f, 0, 0); Board(g.transform, 3, 8, s < 0 ? 0xc8574a : 0x3f9a86); Slots(g.transform, 3, 8, new Vector3(-1, -3.5f, 0)); var c = RB(Vector3.zero, Vector3.one * 0.86f, 0.12f, L(0xf6c33c, 0.3f), g.transform).transform; var b = Stage.Box(Vector3.zero, new Vector3(3.0f, 1.0f, 0.06f), Stage.Flat(Stage.Hex(0xffe27a, 0.38f)), g.transform).transform; if (s < 0) { gl = c; barL = b; } else { gr = c; barR = b; } }
      var h = new int[7]; for (int g = 0; g < 4; g++) { int x = 3, y = 5; while (true) { if (y - 1 >= h[x]) { ticks.Add(new Tick { g = g, x0 = x, y0 = y, x1 = x, y1 = y - 1, cx = x, cy = y - 1, free = true }); y--; continue; } if (y == 0) break; ticks.Add(new Tick { g = g, x0 = x, y0 = y, x1 = x, y1 = y, cx = x, cy = y - 1 }); bool moved = false; foreach (int d in new[] { -1, 1 }) { bool f = h[x + d] <= y - 1; ticks.Add(new Tick { g = g, x0 = x, y0 = y, x1 = f ? x + d : x, y1 = f ? y - 1 : y, cx = x + d, cy = y - 1, free = f }); if (f) { x += d; y--; moved = true; break; } } if (!moved) break; } h[x] = y + 1; }
      Debug.Log("SAND ticks " + ticks.Count);
    }
    void Show(Snap s, bool rects, int gx, int gy) {
      Paint(s, gx, gy); int on = 0; for (int i = 0; i < lines.Length; i++) { var b = s.box[i]; lines[i].gameObject.SetActive(rects && b.On); dim[i].SetActive(rects && !b.On); if (b.On) { on++; float z = -0.01f; Stage.SetLine(lines[i], new[] { Cell(b.x0, b.y0, z), Cell(b.x1 + 1, b.y0, z), Cell(b.x1 + 1, b.y1 + 1, z), Cell(b.x0, b.y1 + 1, z), Cell(b.x0, b.y0, z) }); } } Stage.Val("look", s.looked); Stage.Val("on", on);
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string snd = "", n = s.name; board1.SetActive(n == "D1"); board2.SetActive(n == "D2"); bool grid = n == "D3" || n == "D4" || n == "D5"; panel.SetActive(grid); shovel.SetActive(false); if (grid) Stage.Ortho(new Vector3(0, 500, -10), new Vector3(0, 500, 0), 1); int fr = Mathf.Min(f, LONG - 1);
      switch (n) {
        case "D1": {
          Stage.Look(new Vector3(0.7f, 1.0f, -14.2f), new Vector3(0, 0.05f, 0), 36); float q = Mathf.Clamp(u / 0.95f, 0, 0.9999f) * ticks.Count; int k = (int)q; var a = ticks[k]; float m = Stage.Ease(Stage.Seg(q - k, 0.35f, 0.95f)); for (int i = 0; i < 4; i++) { grain[i].gameObject.SetActive(i <= a.g); if (i < a.g) { var e = ticks.FindLast(z => z.g == i); grain[i].localPosition = new Vector3(e.x1 - 3, e.y1 - 2.5f, 0); } }
          grain[a.g].localPosition = new Vector3(Mathf.Lerp(a.x0, a.x1, m) - 3, Mathf.Lerp(a.y0, a.y1, m) - 2.5f, 0); ringT.localPosition = new Vector3(a.cx - 3, a.cy - 2.5f, -0.48f); foreach (var r in ringT.GetComponentsInChildren<MeshRenderer>()) r.sharedMaterial = a.free ? ok : no; Stage.Mark("c", root1.position + ringT.localPosition); Stage.Val("free", a.free ? 1 : 0); Stage.Val("diag", a.cx != a.x0 ? 1 : 0); if (!a.free && q - k < 0.35f) snd = "knock"; break; }
        case "D2": {
          Stage.Look(new Vector3(0, 0.5f, -17.6f), new Vector3(0, 0.12f, 0), 36); float a = Stage.Seg(u, 0.08f, 0.50f) * 8, b = Stage.Seg(u, 0.56f, 0.96f) * 8; bool second = u >= 0.56f; float p = second ? b : a; int row = Mathf.Min(7, (int)p); float fall = second ? 0 : Mathf.Clamp(7 - p, 0, 7); gl.localPosition = new Vector3(0, -3.5f + fall, 0); barL.localPosition = new Vector3(0, -3.5f + Mathf.Clamp(7 - p + 0.5f, 0, 7), -0.5f); barR.localPosition = new Vector3(0, -3.5f + Mathf.Clamp(p - 0.5f, 0, 7), -0.5f); bool idle = u < 0.08f || (u > 0.50f && u < 0.56f) || u > 0.96f; barL.gameObject.SetActive(!idle); barR.gameObject.SetActive(!idle);
          float y = 7 - Stage.Ease(Mathf.Clamp01(a - 7)) - Stage.Ease(Mathf.Clamp01((b - 6) * 1.0f)) * (second ? 1 : 0); gr.localPosition = new Vector3(0, -3.5f + y, 0); Stage.Mark("l", new Vector3(-2.75f, 4.95f, 0)); Stage.Mark("r", new Vector3(2.75f, 4.95f, 0)); Stage.Val("pass", second ? 2 : 1); Stage.Val("fl", 7 - fall); Stage.Val("fr", 7 - y); Stage.Val("done", u > 0.50f ? 1 : 0); if (!second && a > 0.1f && a < 7) snd = "whoosh"; break; }
        case "D3": lawn = lawnA; Show(settle[fr], true, -1, 0); snd = f < 170 ? "whoosh" : ""; break;
        case "D4": { lawn = lawnB; Show(dig[fr], true, 14, 16); float p = Mathf.Clamp01((t - 0.35f) / 1.9f); shovel.SetActive(t < 2.45f); shovel.transform.position = Cell(Mathf.Lerp(58, 122, p) + 2, 34 + 5 * Mathf.Sin(t * 16), -1); shovel.transform.rotation = Quaternion.Euler(0, 0, -32 + 9 * Mathf.Sin(t * 16)); Stage.Mark("gap", Cell(90, 44)); Stage.Mark("base", Cell(90, 60)); Stage.Val("dug", p >= 1 ? 1 : 0); if (p > 0 && p < 1) snd = "knock"; break; }
        case "D5": { lawn = lawnB; Show(wake[fr], true, 14, 16); float v = Stage.Seg(t, 0.12f, 0.56f); shovel.SetActive(t < 0.95f); shovel.transform.position = Cell(100 - 7 * v, 40 + 17 * v, -1); shovel.transform.rotation = Quaternion.Euler(0, 0, 148); Stage.Mark("hit", Cell(90, 61)); Stage.Val("woke", f >= 34 ? 1 : 0); if (f >= 34 && f < 44) snd = "hit"; else if (f >= 60 && f < 130) snd = "drum"; break; }
      }
      Stage.Txt("snd", snd);
    }
  }
}
