// 108 · Same square cells, but one ground digs square and the other digs round.
// Store "filled or not" per cell -> stair-shaped holes. Store "how full" per cell, subtract a ball, and connect the
// half-full places -> a round surface from square cells. Rounding everything also melts rock corners, so storing where
// and in which direction the surface crosses lets the corner be rebuilt.
// Self-authored teaching model (marching squares, a surface-nets style mesh, 2D dual contouring); not any game's code.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep108 : IEpisode {
    // ---------- pools ----------
    List<LineRenderer> segs = new List<LineRenderer>(); int segUsed; List<GameObject> dots = new List<GameObject>(); int dotUsed;
    Material lineRed, lineWhite, lineGhost, lineTeal, lineYellow, dotYellow, dotGrey, dotWhite;
    void L(Vector3 a, Vector3 b, Material m, float w) {
      if (segUsed == segs.Count) segs.Add(Stage.Line(m, w)); var l = segs[segUsed++]; l.sharedMaterial = m; l.startWidth = l.endWidth = w; l.positionCount = 2; l.SetPosition(0, a); l.SetPosition(1, b);
    }
    void Dot(Vector3 p, float r, Material m) {
      if (dotUsed == dots.Count) dots.Add(Stage.Ball(Vector3.zero, 0.5f, m)); var g = dots[dotUsed++]; g.SetActive(true); g.GetComponent<MeshRenderer>().sharedMaterial = m; g.transform.position = p; g.transform.localScale = Vector3.one * 2 * r;
    }
    void Circle(Vector3 c, float r, Material m, float w) { for (int i = 0; i < 40; i++) { float a = i / 40f * 6.28319f, b = (i + 1) / 40f * 6.28319f; L(c + new Vector3(Mathf.Cos(a), Mathf.Sin(a)) * r, c + new Vector3(Mathf.Cos(b), Mathf.Sin(b)) * r, m, w); } }

    // ---------- 2D cells ----------
    const int GX = 16, GY = 12; const float S = 0.6f; static readonly Vector3 O2 = new Vector3(-4.8f, -4.1f, 0);
    float[,] den = new float[GX, GY]; Material[,] cellMat = new Material[GX, GY]; GameObject cells2D, fist2D;
    static readonly Color SOIL = Stage.Hex(0xb06a3a), AIR = Stage.Hex(0x1b2942);
    static Vector3 C2(float i, float j, float z = 0) { return O2 + new Vector3((i + 0.5f) * S, (j + 0.5f) * S, z); }
    void Reset2D() { for (int i = 0; i < GX; i++) for (int j = 0; j < GY; j++) den[i, j] = j <= 7 ? 1 : 0; }
    void Punch2D(Vector2 c, float R, bool binary) {
      if (R < 0.05f) return;
      for (int i = 0; i < GX; i++) for (int j = 0; j < GY; j++) { float d = Vector2.Distance(new Vector2(i, j), c); if (binary) { if (d < R) den[i, j] = 0; } else den[i, j] = Mathf.Min(den[i, j], Mathf.Clamp01(0.5f + (d - R) / 2.0f)); }
    }
    void DrawCells() { for (int i = 0; i < GX; i++) for (int j = 0; j < GY; j++) cellMat[i, j].SetColor("_Color", Color.Lerp(AIR, SOIL, den[i, j])); }
    void Stairs() {
      for (int i = 0; i < GX; i++) for (int j = 0; j < GY; j++) { if (den[i, j] < 0.5f) continue; Vector3 c = C2(i, j, -0.1f); float h = S / 2;
        if (j + 1 < GY && den[i, j + 1] < 0.5f) L(c + new Vector3(-h, h), c + new Vector3(h, h), lineRed, 0.07f); if (i + 1 < GX && den[i + 1, j] < 0.5f) L(c + new Vector3(h, -h), c + new Vector3(h, h), lineRed, 0.07f);
        if (i > 0 && den[i - 1, j] < 0.5f) L(c + new Vector3(-h, -h), c + new Vector3(-h, h), lineRed, 0.07f); if (j > 0 && den[i, j - 1] < 0.5f) L(c + new Vector3(-h, -h), c + new Vector3(h, -h), lineRed, 0.07f); }
    }
    // marching squares over the cell centres: connect the places where the value passes one half
    void Contour(bool line, bool points, out Vector3 pick) {
      pick = Vector3.zero; float best = 1e9f; var p = new List<Vector3>();
      for (int i = 0; i + 1 < GX; i++) for (int j = 0; j + 1 < GY; j++) {
        p.Clear(); int[,] e = { { i, j, i + 1, j }, { i + 1, j, i + 1, j + 1 }, { i + 1, j + 1, i, j + 1 }, { i, j + 1, i, j } };
        for (int k = 0; k < 4; k++) { float a = den[e[k, 0], e[k, 1]], b = den[e[k, 2], e[k, 3]]; if ((a < 0.5f) != (b < 0.5f)) p.Add(Vector3.Lerp(C2(e[k, 0], e[k, 1], -0.15f), C2(e[k, 2], e[k, 3], -0.15f), (0.5f - a) / (b - a))); }
        for (int k = 0; k + 1 < p.Count; k += 2) if (line) L(p[k], p[k + 1], lineWhite, 0.09f);
        foreach (var q in p) { if (points) Dot(q + new Vector3(0, 0, -0.05f), 0.075f, dotYellow); float d = (q - C2(3.4f, 6.6f)).sqrMagnitude; if (d < best) { best = d; pick = q; } }
      }
    }

    // ---------- 3D blocks vs smooth ----------
    const int TX = 15, TY = 9, TZ = 15; const float TS = 0.36f; float[,,] d3 = new float[TX, TY, TZ]; Mesh smoothMesh, blockMesh; GameObject fistL, fistR;
    static readonly Vector3 TL = new Vector3(-5.35f, -100, -2.5f), TR = new Vector3(0.31f, -100, -2.5f);
    void Reset3D() { for (int x = 0; x < TX; x++) for (int y = 0; y < TY; y++) for (int z = 0; z < TZ; z++) d3[x, y, z] = (x > 0 && x < TX - 1 && z > 0 && z < TZ - 1 && y < TY - 1) ? 1 : 0; }
    void Punch3D(Vector3 c, float R) { if (R < 0.05f) return; for (int x = 0; x < TX; x++) for (int y = 0; y < TY; y++) for (int z = 0; z < TZ; z++) d3[x, y, z] = Mathf.Min(d3[x, y, z], Mathf.Clamp01(0.5f + (Vector3.Distance(new Vector3(x, y, z), c) - R) / 1.6f)); }
    static void Quad(List<Vector3> v, List<int> t, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 outDir, bool share, int ia = 0, int ib = 0, int ic = 0, int id = 0) {
      bool flip = Vector3.Dot(Vector3.Cross(b - a, c - a), outDir) < 0;
      if (!share) { ia = v.Count; ib = ia + 1; ic = ia + 2; id = ia + 3; v.Add(a); v.Add(b); v.Add(c); v.Add(d); }
      if (flip) { t.Add(ia); t.Add(ic); t.Add(ib); t.Add(ia); t.Add(id); t.Add(ic); } else { t.Add(ia); t.Add(ib); t.Add(ic); t.Add(ia); t.Add(ic); t.Add(id); }
    }
    void BuildSmooth() {
      var v = new List<Vector3>(); var t = new List<int>(); var idx = new int[TX - 1, TY - 1, TZ - 1];
      int[,] co = { { 0, 0, 0 }, { 1, 0, 0 }, { 0, 1, 0 }, { 1, 1, 0 }, { 0, 0, 1 }, { 1, 0, 1 }, { 0, 1, 1 }, { 1, 1, 1 } }; int[,] ed = { { 0, 1 }, { 2, 3 }, { 4, 5 }, { 6, 7 }, { 0, 2 }, { 1, 3 }, { 4, 6 }, { 5, 7 }, { 0, 4 }, { 1, 5 }, { 2, 6 }, { 3, 7 } };
      for (int x = 0; x + 1 < TX; x++) for (int y = 0; y + 1 < TY; y++) for (int z = 0; z + 1 < TZ; z++) {
        Vector3 sum = Vector3.zero; int n = 0;
        for (int k = 0; k < 12; k++) { int a = ed[k, 0], b = ed[k, 1]; float fa = d3[x + co[a, 0], y + co[a, 1], z + co[a, 2]], fb = d3[x + co[b, 0], y + co[b, 1], z + co[b, 2]];
          if ((fa < 0.5f) != (fb < 0.5f)) { sum += Vector3.Lerp(new Vector3(x + co[a, 0], y + co[a, 1], z + co[a, 2]), new Vector3(x + co[b, 0], y + co[b, 1], z + co[b, 2]), (0.5f - fa) / (fb - fa)); n++; } }
        if (n > 0) { idx[x, y, z] = v.Count; v.Add(sum / n * TS); } else idx[x, y, z] = -1;
      }
      for (int x = 0; x < TX; x++) for (int y = 0; y < TY; y++) for (int z = 0; z < TZ; z++) {
        float f = d3[x, y, z];
        if (x + 1 < TX && y > 0 && z > 0 && y < TY - 1 && z < TZ - 1 && (f < 0.5f) != (d3[x + 1, y, z] < 0.5f)) { int a = idx[x, y - 1, z - 1], b = idx[x, y, z - 1], c = idx[x, y, z], d = idx[x, y - 1, z]; if (a >= 0 && b >= 0 && c >= 0 && d >= 0) Quad(v, t, v[a], v[b], v[c], v[d], f >= 0.5f ? Vector3.right : Vector3.left, true, a, b, c, d); }
        if (y + 1 < TY && x > 0 && z > 0 && x < TX - 1 && z < TZ - 1 && (f < 0.5f) != (d3[x, y + 1, z] < 0.5f)) { int a = idx[x - 1, y, z - 1], b = idx[x, y, z - 1], c = idx[x, y, z], d = idx[x - 1, y, z]; if (a >= 0 && b >= 0 && c >= 0 && d >= 0) Quad(v, t, v[a], v[b], v[c], v[d], f >= 0.5f ? Vector3.up : Vector3.down, true, a, b, c, d); }
        if (z + 1 < TZ && x > 0 && y > 0 && x < TX - 1 && y < TY - 1 && (f < 0.5f) != (d3[x, y, z + 1] < 0.5f)) { int a = idx[x - 1, y - 1, z], b = idx[x, y - 1, z], c = idx[x, y, z], d = idx[x - 1, y, z]; if (a >= 0 && b >= 0 && c >= 0 && d >= 0) Quad(v, t, v[a], v[b], v[c], v[d], f >= 0.5f ? Vector3.forward : Vector3.back, true, a, b, c, d); }
      }
      smoothMesh.Clear(); smoothMesh.SetVertices(v); smoothMesh.SetTriangles(t, 0); smoothMesh.RecalculateNormals(); smoothMesh.RecalculateBounds();
    }
    void BuildBlocks() {
      var v = new List<Vector3>(); var t = new List<int>(); Vector3[] dir = { Vector3.right, Vector3.left, Vector3.up, Vector3.forward, Vector3.back }; float h = TS / 2;
      for (int x = 0; x < TX; x++) for (int y = 0; y < TY; y++) for (int z = 0; z < TZ; z++) { if (d3[x, y, z] < 0.5f) continue; Vector3 c = new Vector3(x, y, z) * TS;
        foreach (var d in dir) { int nx = x + (int)d.x, ny = y + (int)d.y, nz = z + (int)d.z; if (nx >= 0 && nx < TX && ny >= 0 && ny < TY && nz >= 0 && nz < TZ && d3[nx, ny, nz] >= 0.5f) continue;
          Vector3 u = d.y != 0 ? Vector3.right : Vector3.up, w = Vector3.Cross(d, u); Vector3 m = c + d * h; Quad(v, t, m - u * h - w * h, m + u * h - w * h, m + u * h + w * h, m - u * h + w * h, d, false); } }
      blockMesh.Clear(); blockMesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32; blockMesh.SetVertices(v); blockMesh.SetTriangles(t, 0); blockMesh.RecalculateNormals(); blockMesh.RecalculateBounds();
    }

    // ---------- 2D sharp corner ----------
    const int LN = 8; const float LS = 0.62f, HALF = 1.45f; static readonly Vector3 F0 = new Vector3(0, -200, 0);
    static float Sdf(Vector2 p, float ang) { float c = Mathf.Cos(ang), s = Mathf.Sin(ang); Vector2 q = new Vector2(c * p.x + s * p.y, -s * p.x + c * p.y), d = new Vector2(Mathf.Abs(q.x) - HALF, Mathf.Abs(q.y) - HALF); return new Vector2(Mathf.Max(d.x, 0), Mathf.Max(d.y, 0)).magnitude + Mathf.Min(Mathf.Max(d.x, d.y), 0); }
    static Vector2 LP(int i, int j) { return new Vector2((i - (LN - 1) / 2f) * LS, (j - (LN - 1) / 2f) * LS); }
    void Corner(Vector3 o, float ang, bool hermite) {
      for (int i = 0; i < LN; i++) for (int j = 0; j < LN; j++) Dot(o + (Vector3)LP(i, j) + new Vector3(0, 0, 0.05f), 0.04f, Sdf(LP(i, j), ang) < 0 ? dotWhite : dotGrey);
      for (int k = 0; k < 4; k++) { float a = ang + k * Mathf.PI / 2, b = a + Mathf.PI / 2; L(o + new Vector3(Mathf.Cos(a) - Mathf.Sin(a), Mathf.Sin(a) + Mathf.Cos(a)) * HALF, o + new Vector3(Mathf.Cos(b) - Mathf.Sin(b), Mathf.Sin(b) + Mathf.Cos(b)) * HALF, lineGhost, 0.03f); }
      var vert = new Vector2[LN - 1, LN - 1]; var has = new bool[LN - 1, LN - 1];
      for (int i = 0; i + 1 < LN; i++) for (int j = 0; j + 1 < LN; j++) {
        int[,] e = { { i, j, i + 1, j }, { i + 1, j, i + 1, j + 1 }, { i + 1, j + 1, i, j + 1 }, { i, j + 1, i, j } }; var pts = new List<Vector2>(); var nrm = new List<Vector2>();
        for (int k = 0; k < 4; k++) { Vector2 a = LP(e[k, 0], e[k, 1]), b = LP(e[k, 2], e[k, 3]); float fa = Sdf(a, ang), fb = Sdf(b, ang); if ((fa < 0) == (fb < 0)) continue;
          if (!hermite) { float da = Mathf.Clamp01(0.5f - fa / LS), db = Mathf.Clamp01(0.5f - fb / LS); pts.Add(Vector2.Lerp(a, b, Mathf.Abs(db - da) > 1e-5f ? Mathf.Clamp01((0.5f - da) / (db - da)) : 0.5f)); continue; }
          Vector2 lo = a, hi = b; for (int it = 0; it < 24; it++) { Vector2 mid = (lo + hi) / 2; if ((Sdf(mid, ang) < 0) == (fa < 0)) lo = mid; else hi = mid; }
          Vector2 p = (lo + hi) / 2; float h = 0.01f; Vector2 n = new Vector2(Sdf(p + new Vector2(h, 0), ang) - Sdf(p - new Vector2(h, 0), ang), Sdf(p + new Vector2(0, h), ang) - Sdf(p - new Vector2(0, h), ang)).normalized; pts.Add(p); nrm.Add(n); }
        if (pts.Count == 0) continue; has[i, j] = true;
        if (!hermite) { for (int k = 0; k + 1 < pts.Count; k += 2) L(o + (Vector3)pts[k] + new Vector3(0, 0, -0.1f), o + (Vector3)pts[k + 1] + new Vector3(0, 0, -0.1f), lineWhite, 0.08f); foreach (var q in pts) Dot(o + (Vector3)q + new Vector3(0, 0, -0.15f), 0.065f, dotYellow); continue; }
        Vector2 mass = Vector2.zero; foreach (var q in pts) mass += q; mass /= pts.Count; float a00 = 0.02f, a01 = 0, a11 = 0.02f; Vector2 rhs = 0.02f * mass;
        for (int k = 0; k < pts.Count; k++) { Vector2 n = nrm[k]; float dd = Vector2.Dot(n, pts[k]); a00 += n.x * n.x; a01 += n.x * n.y; a11 += n.y * n.y; rhs += n * dd; }
        float det = a00 * a11 - a01 * a01; Vector2 x = new Vector2((a11 * rhs.x - a01 * rhs.y) / det, (a00 * rhs.y - a01 * rhs.x) / det); Vector2 lo2 = LP(i, j), hi2 = LP(i + 1, j + 1); x = new Vector2(Mathf.Clamp(x.x, lo2.x, hi2.x), Mathf.Clamp(x.y, lo2.y, hi2.y)); vert[i, j] = x;
        for (int k = 0; k < pts.Count; k++) { Dot(o + (Vector3)pts[k] + new Vector3(0, 0, -0.15f), 0.065f, dotYellow); L(o + (Vector3)pts[k] + new Vector3(0, 0, -0.12f), o + (Vector3)(pts[k] + nrm[k] * 0.34f) + new Vector3(0, 0, -0.12f), lineTeal, 0.04f); }
      }
      if (!hermite) return;
      for (int i = 0; i < LN; i++) for (int j = 0; j < LN; j++) {   // connect the two cells on either side of each crossed link
        if (i + 1 < LN && j > 0 && j < LN - 1 && (Sdf(LP(i, j), ang) < 0) != (Sdf(LP(i + 1, j), ang) < 0) && has[i, j - 1] && has[i, j]) L(o + (Vector3)vert[i, j - 1] + new Vector3(0, 0, -0.1f), o + (Vector3)vert[i, j] + new Vector3(0, 0, -0.1f), lineWhite, 0.08f);
        if (j + 1 < LN && i > 0 && i < LN - 1 && (Sdf(LP(i, j), ang) < 0) != (Sdf(LP(i, j + 1), ang) < 0) && has[i - 1, j] && has[i, j]) L(o + (Vector3)vert[i - 1, j] + new Vector3(0, 0, -0.1f), o + (Vector3)vert[i, j] + new Vector3(0, 0, -0.1f), lineWhite, 0.08f);
      }
    }

    public void Build() {
      lineRed = Stage.Flat(Stage.Hex(0xff6b5e), true); lineWhite = Stage.Flat(Stage.Hex(0xffffff), true); lineGhost = Stage.Flat(Stage.Hex(0x7f93b3, 0.8f), true); lineTeal = Stage.Flat(Stage.Hex(0x53e0ff), true); lineYellow = Stage.Flat(Stage.Hex(0xffd44e), true);
      dotYellow = Stage.Flat(Stage.Hex(0xffd44e), true); dotGrey = Stage.Flat(Stage.Hex(0x4c5f80)); dotWhite = Stage.Flat(Stage.Hex(0xd9a078));
      cells2D = Stage.Group("cells"); for (int i = 0; i < GX; i++) for (int j = 0; j < GY; j++) { cellMat[i, j] = Stage.Flat(AIR); cellMat[i, j].renderQueue = 1990; Stage.Box(C2(i, j, 0.1f), new Vector3(S * 0.93f, S * 0.93f, 0.02f), cellMat[i, j], cells2D.transform); }
      fist2D = Stage.Ball(Vector3.zero, 0.3f, Stage.Flat(Stage.Hex(0xffc23d), true));
      var soil = Stage.Lit(Stage.Hex(0xb06a3a), 0.12f); smoothMesh = new Mesh(); blockMesh = new Mesh();
      Stage.MeshObj(blockMesh, soil).transform.position = TL; Stage.MeshObj(smoothMesh, soil).transform.position = TR;
      Stage.Box(new Vector3(0, -100.12f, 0), new Vector3(13, 0.2f, 8), Stage.Lit(Stage.Hex(0x22334f)));
      var gold = Stage.Lit(Stage.Hex(0xffc23d), 0.5f); fistL = Stage.Ball(Vector3.zero, 0.5f, gold); fistR = Stage.Ball(Vector3.zero, 0.5f, gold);
      Stage.sun.transform.rotation = Quaternion.Euler(48, -35, 0);
    }
    void View2D(Vector3 c, float half) { Stage.cam.rect = new Rect(0, 0, 1, 1); Stage.Ortho(c + new Vector3(0, 0, -10), c, half); }
    public void Frame(Shot s, int f, float u, float t) {
      segUsed = 0; dotUsed = 0; fist2D.SetActive(false); fistL.SetActive(false); fistR.SetActive(false); Vector2 pc = new Vector2(7.5f, 9.0f); const float PR = 5.0f; Vector3 pick;
      switch (s.name) {
        case "D1": { View2D(new Vector3(0, -0.5f, 0), 4.54f); Reset2D(); float drop = Stage.Ease(Stage.Seg(u, 0.58f, 0.7f)); if (u >= 0.7f) Punch2D(pc, PR, true); DrawCells(); if (u >= 0.7f) Stairs();
            fist2D.SetActive(u > 0.5f && u < 0.86f); fist2D.transform.position = C2(pc.x, pc.y + 4 * (1 - drop), -0.3f); if (u > 0.62f && u < 0.86f) Circle(C2(pc.x, pc.y, -0.2f), PR * S, lineYellow, 0.04f);
            if (u > 0.3f) for (int i = 0; i < 6; i++) { Stage.Mark("n" + i, C2(1 + i, 7)); Stage.Val("v" + i, den[1 + i, 7]); }
            if (u >= 0.7f) Stage.Mark("stair", C2(3.0f, 5.6f)); } break;
        case "D2": { View2D(new Vector3(0, -0.5f, 0), 4.54f); Reset2D(); float k = Stage.Ease(Stage.Seg(u, 0.62f, 0.86f)); Punch2D(pc, PR * k, false); DrawCells();
            float drop = Stage.Ease(Stage.Seg(u, 0.48f, 0.62f)); fist2D.SetActive(u > 0.42f && u < 0.95f); fist2D.transform.position = C2(pc.x, pc.y + 4 * (1 - drop), -0.3f); if (u > 0.55f && u < 0.95f) Circle(C2(pc.x, pc.y, -0.2f), Mathf.Max(0.05f, PR * k) * S, lineYellow, 0.04f);
            for (int i = 0; i < 6; i++) { Stage.Mark("n" + i, C2(1 + i, 7)); Stage.Val("v" + i, den[1 + i, 7]); } if (u > 0.5f) Stage.Mark("ball", C2(pc.x, 11.2f)); } break;
        case "D3": { float z = Stage.Ease(Stage.Seg(u, 0.5f, 0.75f)); View2D(Vector3.Lerp(new Vector3(0, -0.5f, 0), C2(7.5f, 5.6f), z), Mathf.Lerp(4.54f, 3.2f, z)); Reset2D();
            float R = PR + (u > 0.75f ? 0.5f * Mathf.Sin((u - 0.75f) / 0.25f * 6.28319f) : 0); Punch2D(pc, R, false); DrawCells(); Contour(u > 0.25f, u > 0.05f, out pick);
            for (int i = 0; i < GX; i++) for (int j = 2; j < 10; j++) Dot(C2(i, j, -0.02f), 0.035f, dotGrey); Stage.Mark("half", pick); if (u > 0.75f) Stage.Mark("rim", C2(7.5f, 9.0f - R)); } break;
        case "D4": { Stage.cam.rect = new Rect(0, 0, 1, 1); Stage.Ortho(new Vector3(0, -91f, -12.5f), new Vector3(0, -98.9f, 0), 5.0f); Reset3D();
            Vector3 p1 = new Vector3(6.5f, 8.8f, 8), p2 = new Vector3(9.6f, 8.6f, 4.6f); float k1 = Stage.Ease(Stage.Seg(u, 0.2f, 0.4f)), k2 = Stage.Ease(Stage.Seg(u, 0.58f, 0.78f)); Punch3D(p1, 4.2f * k1); Punch3D(p2, 3.0f * k2); BuildSmooth(); BuildBlocks();
            Vector3 fp = u < 0.5f ? p1 + Vector3.up * 6 * (1 - Stage.Ease(Stage.Seg(u, 0.05f, 0.2f))) : p2 + Vector3.up * 6 * (1 - Stage.Ease(Stage.Seg(u, 0.46f, 0.58f)));
            bool show = u < 0.42f || (u > 0.46f && u < 0.8f); fistL.SetActive(show); fistR.SetActive(show); fistL.transform.position = TL + fp * TS; fistR.transform.position = TR + fp * TS;
            Stage.Mark("blk", TL + new Vector3(2.5f, 3.4f, 2.5f)); Stage.Mark("smo", TR + new Vector3(2.5f, 3.4f, 2.5f)); Stage.Mark("holeL", TL + p1 * TS); Stage.Mark("holeR", TR + p1 * TS); } break;
        case "D5": { View2D(F0 + new Vector3(0, -0.2f, 0), 4.54f); float ang = (12f + 22f * Stage.Ease(Stage.Seg(u, 0.1f, 0.95f))) * Mathf.Deg2Rad; Vector3 oL = F0 + new Vector3(-2.46f, -0.3f, 0), oR = F0 + new Vector3(2.46f, -0.3f, 0);
            bool right = u > 0.42f; Corner(oL, ang, false); if (right) Corner(oR, ang, true); Vector3 c = new Vector3(Mathf.Cos(ang) - Mathf.Sin(ang), Mathf.Sin(ang) + Mathf.Cos(ang)) * HALF; Stage.Mark("cL", oL + c); Stage.Mark("pL", oL + new Vector3(0, 3.25f, 0)); if (right) { Stage.Mark("pR", oR + new Vector3(0, 3.25f, 0)); if (u > 0.68f) Stage.Mark("cR", oR + c); } } break;
      }
      for (int i = segUsed; i < segs.Count; i++) segs[i].positionCount = 0; for (int i = dotUsed; i < dots.Count; i++) dots[i].SetActive(false);
      cells2D.SetActive(s.name == "D1" || s.name == "D2" || s.name == "D3");
    }
  }
}
