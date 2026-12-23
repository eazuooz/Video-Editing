using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using static ClaudeShorts.Pix;
namespace ClaudeShorts {
  // 135: a table of zeros and ones becomes a dungeon. Every wall picture, every shadow and every blocked step is computed from the same small table, and the whole dungeon stays one flat picture.
  public class Ep135 : IEpisode {
    const int CX = 11, CY = 9, N = 16, TW = CX * N, TH = CY * N;
    static readonly string[] MAP = { "11111111111", "11111111111", "10000100001", "10000100001", "10000100001", "11011111011", "10000000001", "10000000001", "11111111111" };
    readonly int[,] g = new int[CX, CY]; Texture2D tex; Color[] px = new Color[TW * TH]; string key = ""; Transform room, sheet; GameObject pencil; Light lamp; Material sheetM;
    int V(int x, int y) { return x < 0 || y < 0 || x >= CX || y >= CY ? 1 : g[x, y]; }
    // ---------- one 16 by 16 picture per cell: chosen only by the numbers around it ----------
    static Color Floor(int x, int y, int cx, int cy) {
      int r = y / 8, o = (r % 2) * 5, a = (x + o) % 11, b = y % 8; var k = H((x + o) / 11, y / 8, 21); if (a == 0 || b == 0) return C(0x4a5570); var c = C(0x7d8aa8, 0.88f + 0.20f * k + 0.05f * H(x, y, 3));
      if (H(cx, cy, 5) > 0.78f && H(x / 2, y / 2, 6) > 0.72f) c = C(0x6fae6a, 0.85f + 0.3f * H(x, y, 7)); return c;
    }
    static Color Brick2(int x, int y) { int r = y / 4, o = (r % 2) * 4, a = (x + o) % 8, b = y % 4; if (a == 0 || b == 0) return C(0x6a3a34); return C(0xd0784c, 0.84f + 0.22f * H((x + o) / 8, r, 31) + (b == 3 ? 0.10f : 0)); }
    // stage 0 table paper, 1 plain colour, 2 fronts, 3 fronts and edges
    Color Pic(int cx, int cy, int ix, int iy, int stage) {
      int x = cx * N + ix, y = (CY - 1 - cy) * N + iy; bool wall = V(cx, cy) == 1, open = V(cx, cy + 1) == 0; // iy counts up from the lower edge of the cell
      if (stage == 0) return ix == 0 || iy == 0 || ix == 15 || iy == 15 ? C(0xc9bfa6) : C(0xf6efdc, 0.985f + 0.03f * H(x / 3, y / 3, 2));
      if (stage == 1) return wall ? C(0x5a4f7a) : C(0x7d8aa8);
      if (!wall) { var c = Floor(x, y, cx, cy); if (V(cx, cy - 1) == 1 && iy > 10) c = Color.Lerp(c, C(0x1c2036), 0.16f * (iy - 10)); if (stage > 2 && V(cx - 1, cy) == 1 && ix < 2) c = Color.Lerp(c, C(0x1c2036), 0.35f); return c; }
      if (open) { // the cell below is floor: a brick front with a lit lip on top
        if (iy >= 13) return iy == 13 ? C(0x3a2f58) : C(0xb8a6e8, iy == 15 ? 1.12f : 1); var c = Brick2(x, iy); if (iy < 2) c = Color.Lerp(c, C(0x1c1430), 0.5f); if (stage > 2 && (ix == 0 && V(cx - 1, cy) == 0 || ix == 15 && V(cx + 1, cy) == 0)) c = C(0x4a2830);
        if (stage > 2 && cx % 4 == 2) { int dx = Mathf.Abs(ix - 8); if (dx < 2 && iy > 2 && iy < 8) c = C(0x5a3a22); if (dx < 3 - Mathf.Abs(iy - 9) / 2 && iy >= 8 && iy < 12) c = C(iy < 10 ? 0xffb030 : 0xfff08a, 1.1f); } return c; }
      var t = C(0x5a4f7a, 0.92f + 0.10f * H(x / 3, y / 3, 41)); if (stage < 3) return t; // seen from above, with a lit edge wherever floor begins
      bool L = V(cx - 1, cy) == 0, R = V(cx + 1, cy) == 0, U = V(cx, cy - 1) == 0; int e = Mathf.Min(L ? ix : 99, Mathf.Min(R ? 15 - ix : 99, U ? 15 - iy : 99)); if (V(cx - 1, cy - 1) == 0) e = Mathf.Min(e, Mathf.Max(ix, 15 - iy)); if (V(cx + 1, cy - 1) == 0) e = Mathf.Min(e, Mathf.Max(15 - ix, 15 - iy)); if (V(cx - 1, cy + 1) == 0 && V(cx - 1, cy) == 1) e = Mathf.Min(e, Mathf.Max(ix, iy)); if (V(cx + 1, cy + 1) == 0 && V(cx + 1, cy) == 1) e = Mathf.Min(e, Mathf.Max(15 - ix, iy));
      return e < 3 ? C(0xb8a6e8, e == 0 ? 1.12f : 1) : e == 3 ? C(0x3a2f58) : t;
    }
    // light: a straight line from the lamp to the point, stopped by any 1 in the table
    bool Sees(Vector2 a, Vector2 b) { float d = (b - a).magnitude; int n = Mathf.CeilToInt(d * 7); for (int i = 1; i < n; i++) { var p = Vector2.Lerp(a, b, i / (float)n); if (V(Mathf.FloorToInt(p.x), Mathf.FloorToInt(p.y)) == 1) return false; } return true; }
    void Paint(Func<int, int, int> stage, Vector2? lampAt, Vector2? hero, int pose, bool left, string k) {
      if (k == key) return; key = k;
      for (int cy = 0; cy < CY; cy++) for (int cx = 0; cx < CX; cx++) { int s = stage(cx, cy); for (int iy = 0; iy < N; iy++) for (int ix = 0; ix < N; ix++) px[((CY - 1 - cy) * N + iy) * TW + cx * N + ix] = Pic(cx, cy, ix, iy, s); }
      if (lampAt.HasValue) { // one ray for each 2 by 2 dots, the front of a wall is lit by the floor just below it
        var L = lampAt.Value; for (int y = 0; y < TH; y += 2) for (int x = 0; x < TW; x += 2) { float wx = (x + 1) / 16f, wy = CY - (y + 1) / 16f; int cx = (int)wx, cy = (int)wy; var p = new Vector2(wx, wy); bool wall = V(cx, cy) == 1; if (wall && V(cx, cy + 1) == 0) p.y = cy + 1.06f; else if (wall) { float bx = Mathf.Clamp(L.x, cx - 0.06f, cx + 1.06f), by = Mathf.Clamp(L.y, cy - 0.06f, cy + 1.06f); p = new Vector2(Mathf.Clamp(wx, Mathf.Min(bx, wx), Mathf.Max(bx, wx)), wy); var q = p + (L - p).normalized * 0.45f; if (V(Mathf.FloorToInt(q.x), Mathf.FloorToInt(q.y)) == 0) p = q; }
          float d = (new Vector2(wx, wy) - L).magnitude, b = Sees(L, p) ? Mathf.Clamp01(1.18f - d / 5.4f) : 0; b = Mathf.Floor(b * 7) / 7; for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { int q = (y + j) * TW + x + i; var c = px[q]; var night = new Color(c.r * 0.16f, c.g * 0.18f, c.b * 0.34f, 1); px[q] = Color.Lerp(night, new Color(Mathf.Min(1, c.r * 1.12f), c.g, c.b * 0.80f, 1), b); } }
      }
      if (hero.HasValue) { var rows = pose == 0 ? FRONT : SIDE; int hx = Mathf.RoundToInt(hero.Value.x * 16) - 8, hy = Mathf.RoundToInt((CY - hero.Value.y) * 16) - 5; for (int i = 0; i < 9; i++) for (int j = 0; j < 2; j++) Put(hx + 4 + i, hy - 1 + j, C(0x20243c), 0.45f); for (int y = 0; y < 24; y++) for (int x = 0; x < 16; x++) { int sx = left ? 15 - x : x; char c = (pose == 2 && y < 4 ? STRIDE[3 - y] : rows[23 - y])[sx]; if (c != '.') Put(hx + x, hy + y, C(PAL[c]), 1); } }
      if (lampAt.HasValue && hero.HasValue) { int lx = Mathf.RoundToInt(hero.Value.x * 16) + (left ? -9 : 6), ly = Mathf.RoundToInt((CY - hero.Value.y) * 16) - 1; for (int y = 0; y < 7; y++) for (int x = 0; x < 5; x++) { bool rim = x == 0 || x == 4 || y == 0 || y == 6; if ((x == 0 || x == 4) && (y == 0 || y == 6)) continue; Put(lx + x, ly + y, rim ? C(0x3a2a22) : C(y < 4 ? 0xfff2a0 : 0xffc850), 1); } }
      tex.SetPixels(px); tex.Apply(false);
    }
    void Put(int x, int y, Color c, float a) { if (x < 0 || y < 0 || x >= TW || y >= TH) return; int q = y * TW + x; px[q] = Color.Lerp(px[q], c, a); }
    static Vector3 W(float x, float y, float h = 0.13f) { return new Vector3(x - CX / 2f, h, CY / 2f - y); }
    public void Build() {
      room = Stage.Group("room").transform; tex = new Texture2D(TW, TH, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };
      var desk = Mat(Tex(128, 128, (x, y) => { int p = y / 21; bool gap = y % 21 == 0; float w = 0.86f + 0.10f * Mathf.Sin((x + 40 * p) * 0.13f + 2.2f * H(p, 1, 1) * Mathf.Sin(y * 0.3f)) + 0.08f * H(x / 9, y, 2); return C(0xa9713f, gap ? 0.55f : w * (0.92f + 0.12f * H(p, 3, 3))); }));
      var b = new MB(); b.Quad(new Vector3(-26, 0, -20), new Vector3(52, 0, 0), new Vector3(0, 0, 40), 0, 0, 3.6f, 2.8f, Vector3.up); Stage.MeshObj(b.Make(), desk, room, "desk");
      sheet = Stage.Group("sheet", room).transform; Stage.Box(new Vector3(0, 0.055f, 0), new Vector3(CX + 0.5f, 0.1f, CY + 0.5f), Stage.Lit(Stage.Hex(0xf3ead4), 0.05f), sheet); b = new MB(); b.Quad(new Vector3(-CX / 2f, 0.112f, -CY / 2f), new Vector3(CX, 0, 0), new Vector3(0, 0, CY), 0, 0, 1, 1, Vector3.up);
      sheetM = new Material(Shader.Find("Universal Render Pipeline/Unlit")); sheetM.SetTexture("_BaseMap", tex); Stage.MeshObj(b.Make(), sheetM, sheet, "picture");
      // desk things: crayons, a cup, an eraser and a little plant, so the tilt shows what is thick and what is flat
      int[] cr = { 0xe0503e, 0xf2b63c, 0x4fa86a, 0x4a86d8, 0x9a6ad0 }; for (int i = 0; i < 5; i++) { var p = new Vector3(-7.6f + 0.52f * i, 0.17f, 6.4f + 0.2f * H(i, 1, 1)); Stage.Rod(p, p + new Vector3(0.25f, 0, 2.2f), 0.17f, Stage.Lit(Stage.Hex(cr[i]), 0.2f), room); var tip = Stage.MeshObj(Stage.Cone(), Stage.Lit(Stage.Hex(cr[i])), room); tip.transform.position = p; tip.transform.rotation = Quaternion.FromToRotation(Vector3.up, new Vector3(-0.11f, 0, -1)); tip.transform.localScale = new Vector3(0.16f, 0.5f, 0.16f); }
      var mug = Stage.Lit(Stage.Hex(0x5fb7c9), 0.35f); Stage.Prim(PrimitiveType.Cylinder, new Vector3(5.4f, 0.95f, 7.2f), new Vector3(1.9f, 0.95f, 1.9f), mug, room); Stage.Prim(PrimitiveType.Cylinder, new Vector3(5.4f, 1.91f, 7.2f), new Vector3(1.65f, 0.02f, 1.65f), Stage.Lit(Stage.Hex(0x5a3018), 0.5f), room); for (int i = 0; i < 9; i++) { float a = -1.35f + i * 0.337f; Stage.Ball(new Vector3(6.35f + 0.55f * Mathf.Cos(a), 0.95f + 0.55f * Mathf.Sin(a), 7.2f), 0.14f, mug, room); }
      Stage.Box(new Vector3(1.2f, 0.28f, 6.6f), new Vector3(1.7f, 0.5f, 0.9f), Stage.Lit(Stage.Hex(0xf4f0ea)), room); Stage.Box(new Vector3(1.75f, 0.28f, 6.6f), new Vector3(0.75f, 0.54f, 0.94f), Stage.Lit(Stage.Hex(0xe86a8a)), room);
      pencil = Stage.Group("pencil", room); var py = Stage.Lit(Stage.Hex(0xf6c23c), 0.3f); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 2.0f, 0), new Vector3(0.36f, 1.45f, 0.36f), py, pencil.transform); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 3.55f, 0), new Vector3(0.37f, 0.12f, 0.37f), Stage.Lit(Stage.Hex(0xb8c0cc), 0.6f), pencil.transform); Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 3.8f, 0), new Vector3(0.35f, 0.16f, 0.35f), Stage.Lit(Stage.Hex(0xf08aa0)), pencil.transform);
      var wood = Stage.MeshObj(Stage.Cone(), Stage.Lit(Stage.Hex(0xf0d0a0)), pencil.transform); wood.transform.localScale = new Vector3(0.18f, 0.6f, 0.18f); wood.transform.localPosition = new Vector3(0, 0.6f, 0); wood.transform.localRotation = Quaternion.Euler(180, 0, 0); var lead = Stage.MeshObj(Stage.Cone(), Stage.Lit(Stage.Hex(0x30303a)), pencil.transform); lead.transform.localScale = new Vector3(0.065f, 0.2f, 0.065f); lead.transform.localPosition = new Vector3(0, 0.19f, 0); lead.transform.localRotation = Quaternion.Euler(180, 0, 0); pencil.transform.rotation = Quaternion.Euler(28, 0, -34);
      Stage.sun.transform.rotation = Quaternion.LookRotation(new Vector3(0.55f, -1.15f, -0.35f)); Stage.sun.color = Stage.Hex(0xfff0d6); Stage.sun.intensity = 1.1f; Stage.sun.shadows = LightShadows.Soft; Stage.sun.shadowStrength = 0.6f; RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.ambientSkyColor = Stage.Hex(0xb8bccc); RenderSettings.ambientEquatorColor = Stage.Hex(0xa49c98); RenderSettings.ambientGroundColor = Stage.Hex(0x706458); Stage.cam.backgroundColor = Stage.Hex(0x6a4526); QualitySettings.shadowDistance = 70;
    }
    // elevation 90 = straight down on the picture
    static void Cam(float elev, float dist, float x = 0, float y = 0, float yaw = 0) { float e = elev * Mathf.Deg2Rad, w = yaw * Mathf.Deg2Rad; var at = new Vector3(x, 0, y); var d = new Vector3(Mathf.Cos(e) * Mathf.Sin(w), Mathf.Sin(e), -Mathf.Cos(e) * Mathf.Cos(w)); Stage.cam.orthographic = false; Stage.cam.fieldOfView = 26; Stage.cam.transform.position = at + d * dist; Stage.cam.transform.rotation = Quaternion.LookRotation(-d, elev > 89 ? Vector3.forward : Vector3.up); }
    static Vector2 Way(float t, params float[] p) { int n = p.Length / 3, i = 0; while (i < n - 1 && t >= p[(i + 1) * 3]) i++; if (i == n - 1) return new Vector2(p[i * 3 + 1], p[i * 3 + 2]); float u = Mathf.Clamp01((t - p[i * 3]) / (p[i * 3 + 3] - p[i * 3])); return new Vector2(Mathf.Lerp(p[i * 3 + 1], p[i * 3 + 4], u), Mathf.Lerp(p[i * 3 + 2], p[i * 3 + 5], u)); }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f, k2 = s.P("k2", 1) * T; for (int y = 0; y < CY; y++) for (int x = 0; x < CX; x++) g[x, y] = MAP[y][x] - '0'; const float D = 23.4f; pencil.SetActive(false);
      Func<float, Func<int, int, int>> Turn = null; int a = 3, b2 = 3; float from = 0, dur = 1; Vector2? hero = null, lampAt = null; int pose = 0; bool left = false; float digits = 0; Vector2 hc = new Vector2(-1, -1); int hv = -1;
      switch (s.name) {
        case "D1": a = 0; b2 = 1; from = k2 + 0.1f; dur = 1.0f; digits = 1 - Mathf.Clamp01((t - k2 - 0.9f) / 0.5f) * 0.55f; Cam(90, D); break;
        case "D2": a = 1; b2 = 2; from = 0.35f; dur = 1.1f; digits = 0.45f; Cam(90, D); if (t >= k2) { a = 2; b2 = 3; from = k2 + 0.3f; dur = 1.0f; } break;
        case "D3": { digits = 0; float z = Stage.Ease((t - k2 + 0.1f) / 1.3f) - Stage.Ease((t - T + 0.75f) / 0.75f); Cam(Mathf.Lerp(90, 17, z), Mathf.Lerp(D, 21, z), 0, Mathf.Lerp(0, 0.4f, z), 26 * z); hero = new Vector2(2.5f, 3.9f); Stage.Val("tilt", z); break; }
        case "D4": { digits = 0.55f; Cam(90, D); float p1 = T * 0.30f, p2 = T * 0.60f; hero = new Vector2(2.5f, 3.9f); // open the middle wall, then stand a pillar in the lower room
          var c1 = new Vector2(5, 3); var c2 = new Vector2(5, 6); if (t >= p1) g[5, 3] = 0; if (t >= p2) g[5, 6] = 1; bool second = t > p1 + 0.75f; hc = second ? c2 : c1; hv = g[(int)hc.x, (int)hc.y]; float tp = second ? p2 : p1; pencil.SetActive(true); var target = W(hc.x + 0.5f, hc.y + 0.5f); var rest = W(8.5f, 5.2f, 1.4f); var prev = second ? W(5.5f, 3.5f, 0.5f) : rest; float go = Stage.Ease((t - (second ? p1 + 0.75f : 0.05f)) / 0.7f); var pos = Vector3.Lerp(prev, target, go); if (t > tp + 0.35f && second) pos = Vector3.Lerp(target, rest, Stage.Ease((t - tp - 0.35f) / 0.6f)); bool write = Mathf.Abs(t - tp) < 0.28f; if (write) pos += new Vector3(0.16f * Mathf.Sin(t * 34), 0, 0.12f * Mathf.Cos(t * 29)); pencil.transform.position = pos + Vector3.up * 0.02f; Stage.Val("since", t - tp); Stage.Mark("cell", W(hc.x + 0.5f, hc.y + 0.5f)); Stage.Val("which", second ? 2 : 1); Stage.Mark("above", W(5.5f, 2.5f)); break; }
        case "D5": { digits = 0; Cam(90, D); g[5, 3] = 0; float go = 0.55f, sp = 2.1f; // walks along the numbers: straight through the gap, then into a wall
          hero = Way(t, 0, 2.0f, 3.9f, go, 2.0f, 3.9f, go + 5.6f / sp, 7.6f, 3.9f, go + 6.1f / sp, 7.6f, 3.9f, go + 7.6f / sp, 9.35f, 3.9f); var h2 = Way(t + 0.02f, 0, 2.0f, 3.9f, go, 2.0f, 3.9f, go + 5.6f / sp, 7.6f, 3.9f, go + 6.1f / sp, 7.6f, 3.9f, go + 7.6f / sp, 9.35f, 3.9f); bool walk = (h2 - hero.Value).magnitude > 1e-4f, bump = t > go + 7.6f / sp; pose = walk || bump ? (Mathf.FloorToInt(t * 8) % 2 == 0 ? 1 : 2) : 0; lampAt = new Vector2(Mathf.Clamp(hero.Value.x + 0.12f, 1.05f, 9.9f), hero.Value.y - 0.45f); Stage.Val("bump", bump ? 1 : 0); Stage.Mark("hero", W(hero.Value.x, hero.Value.y - 0.6f)); Stage.Mark("wall", W(10.5f, 3.4f)); break; }
      }
      // cells change one after another, from the upper left to the lower right
      Func<int, int, int> stage = (x, y) => t >= from + dur * (x + y) / (CX + CY - 2f) ? b2 : a; float head = Mathf.Clamp01((t - from) / dur); string gk = g[5, 3] + "" + g[5, 6]; int sweep = a == b2 ? 0 : Mathf.CeilToInt(head * (CX + CY - 2));
      Paint(stage, lampAt, hero, pose, left, s.name + a + b2 + "|" + sweep + (t < from ? "w" : "") + gk + (hero.HasValue ? Mathf.RoundToInt(hero.Value.x * 16) + "," + Mathf.RoundToInt(hero.Value.y * 16) : "") + pose + (lampAt.HasValue ? "L" + Mathf.RoundToInt(lampAt.Value.x * 16) : ""));
      Stage.Val("digits", digits); Stage.Val("fronts", a >= 2 || head >= 1 && b2 >= 2 ? 1 : 0); Stage.Val("head", head); Stage.Mark("c00", W(0.5f, 0.5f)); Stage.Mark("c11", W(1.5f, 1.5f)); Stage.Txt("grid", string.Join("", Enumerable.Range(0, CY).Select(y => string.Join("", Enumerable.Range(0, CX).Select(x => g[x, y].ToString())))));
      Stage.Mark("edgeN", W(CX / 2f, -0.1f)); Stage.Mark("edgeS", W(CX / 2f, CY + 0.1f));
    }
  }
}
