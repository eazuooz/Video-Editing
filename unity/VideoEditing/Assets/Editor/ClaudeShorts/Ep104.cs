// 104 · Curling wave: a height map moves points only up/down, a Gerstner wave also pushes them sideways (and loops
// when pushed too far), a drawn curl profile moves each point onto an overhanging shape. Self-authored teaching model.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep104 : IEpisode {
    const float L = 7f, A = 0.95f, XW = 21f, ZW = 12f; const int NX = 281, NZ = 41;
    Mesh mesh; Vector3[] v; GameObject water, deep, sand;
    LineRenderer surf, ghost, curve; LineRenderer[] slices = new LineRenderer[5];
    List<GameObject> dots = new List<GameObject>(), rest = new List<GameObject>(), links = new List<GameObject>(), rails = new List<GameObject>();
    GameObject vline; GameObject[] hits = new GameObject[3]; Material dotMat, restMat;
    const int STEP = 4; List<GameObject> lattice = new List<GameObject>();

    static float SS(float a, float b, float x) { float t = Mathf.Clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); }
    // one wave point: rest x0 -> displaced (x, y). q: sideways push (Gerstner), b: blend onto the curled profile
    static Vector2 Wave(float x0, float crest, float q, float b) {
      float k = 2 * Mathf.PI / L, ph = k * (x0 - crest), h = A * Mathf.Cos(ph); var p = new Vector2(x0 - q * A * Mathf.Sin(ph), h);
      if (b > 0 && Mathf.Abs(ph) < Mathf.PI) {
        float hn = (Mathf.Cos(ph) + 1) * 0.5f, w = ph > 0 ? SS(0.72f, 1f, hn) : SS(0.34f, 1f, hn), ang = b * 2.3f * w;
        var piv = new Vector2(crest + 1.15f * A, 0.42f * A); var d = p - piv; float c = Mathf.Cos(-ang), s = Mathf.Sin(-ang);
        p = piv + new Vector2(d.x * c - d.y * s, d.x * s + d.y * c) * (1 - 0.1f * b * w);
      }
      return p;
    }
    public void Build() {
      Stage.sun.transform.rotation = Quaternion.Euler(42, 40, 0); Stage.sun.intensity = 1.35f;
      var wm = Stage.Lit(Stage.Hex(0x1f9fb8), 0.86f); wm.SetFloat("_Cull", 0); wm.doubleSidedGI = true;
      mesh = new Mesh(); v = new Vector3[NX * NZ]; var tri = new int[(NX - 1) * (NZ - 1) * 6]; int t = 0;
      for (int j = 0; j < NZ - 1; j++) for (int i = 0; i < NX - 1; i++) { int a = j * NX + i; tri[t++] = a; tri[t++] = a + NX; tri[t++] = a + 1; tri[t++] = a + 1; tri[t++] = a + NX; tri[t++] = a + NX + 1; }
      Fill(0, 0, 0, z => 0); mesh.vertices = v; mesh.triangles = tri; mesh.RecalculateNormals(); mesh.MarkDynamic();
      water = Stage.MeshObj(mesh, wm, null, "water");
      deep = Stage.Box(new Vector3(0, -A - 1.6f, 0), new Vector3(XW, 3.2f, ZW), Stage.Lit(Stage.Hex(0x12506b), 0.4f));
      sand = Stage.Box(new Vector3(0, -A - 3.25f, 0), new Vector3(XW + 4, 0.1f, ZW + 4), Stage.Lit(Stage.Hex(0xd9c48f)));
      dotMat = Stage.Flat(Stage.Hex(0xffd44e), true); restMat = Stage.Flat(Stage.Hex(0xffffff, 0.35f), true); var linkMat = Stage.Flat(Stage.Hex(0x53e0ff, 0.9f), true);
      for (int i = 0; i < NX; i += STEP) { dots.Add(Stage.Ball(Vector3.zero, 0.085f, dotMat)); rest.Add(Stage.Ball(Vector3.zero, 0.055f, restMat)); links.Add(Stage.Rod(Vector3.zero, Vector3.up, 0.018f, linkMat)); }
      var railMat = Stage.Flat(Stage.Hex(0xffffff, 0.5f), true); for (int i = 0; i < NX; i += 16) rails.Add(Stage.Rod(Vector3.zero, Vector3.up, 0.02f, railMat));
      var latMat = Stage.Flat(Stage.Hex(0xfff2a8)); for (int i = 0; i < 24 * 8; i++) lattice.Add(Stage.Ball(Vector3.zero, 0.07f, latMat));
      surf = Stage.Line(Stage.Flat(Stage.Hex(0x9ff2ff), true), 0.07f); ghost = Stage.Line(Stage.Flat(Stage.Hex(0xffffff, 0.9f), true), 0.045f); curve = Stage.Line(Stage.Flat(Stage.Hex(0xffd44e), true), 0.09f);
      for (int i = 0; i < slices.Length; i++) slices[i] = Stage.Line(Stage.Flat(Stage.Hex(0xfff2a8), true), 0.06f);
      vline = Stage.Rod(Vector3.zero, Vector3.up, 0.03f, Stage.Flat(Stage.Hex(0xff5a4d), true));
      for (int i = 0; i < 3; i++) hits[i] = Stage.Ball(Vector3.zero, 0.11f, Stage.Flat(Stage.Hex(0xff5a4d), true));
    }
    void Fill(float crest, float q, float bAll, System.Func<float, float> bz) {
      for (int j = 0; j < NZ; j++) { float z = -ZW / 2 + ZW * j / (NZ - 1), b = bAll >= 0 ? bAll : bz(z); for (int i = 0; i < NX; i++) { float x0 = -XW / 2 + XW * i / (NX - 1); var p = Wave(x0, crest, q, b); v[j * NX + i] = new Vector3(p.x, p.y, z); } }
    }
    void Apply() { mesh.vertices = v; mesh.RecalculateNormals(); mesh.RecalculateBounds(); }
    List<Vector3> Row(float crest, float q, float b, float z, float dz = -0.05f) { var r = new List<Vector3>(); for (int i = 0; i < NX; i++) { float x0 = -XW / 2 + XW * i / (NX - 1); var p = Wave(x0, crest, q, b); r.Add(new Vector3(p.x, p.y, z + dz)); } return r; }
    void HideAll() {
      foreach (var g in dots) g.SetActive(false); foreach (var g in lattice) g.SetActive(false); foreach (var g in rest) g.SetActive(false); foreach (var g in links) g.SetActive(false); foreach (var g in rails) g.SetActive(false);
      surf.positionCount = 0; ghost.positionCount = 0; curve.positionCount = 0; foreach (var s in slices) s.positionCount = 0; vline.SetActive(false); foreach (var h in hits) h.SetActive(false);
    }
    void Side(float cx = 0.9f) { Stage.Ortho(new Vector3(cx, 0.55f, -30), new Vector3(cx, 0.55f, 0), 3.05f); water.SetActive(false); deep.transform.position = new Vector3(0, -A - 1.6f - 0.06f, 0); }
    void View3D(float k = 0) { Stage.Look(Vector3.Lerp(new Vector3(10.5f, 9.5f, -19.5f), new Vector3(8.6f, 2.7f, -11.4f), k), Vector3.Lerp(new Vector3(0.2f, -0.6f, -0.6f), new Vector3(1.7f, 0.7f, 0.5f), k), Mathf.Lerp(33, 36, k)); water.SetActive(true); deep.transform.position = new Vector3(0, -A - 1.6f - 0.06f, 0); }
    void Dots(float crest, float q, float b, bool showRest, bool showLinks) {
      int n = 0; for (int i = 0; i < NX; i += STEP, n++) {
        float x0 = -XW / 2 + XW * i / (NX - 1); var p = Wave(x0, crest, q, b); var r = Wave(x0, crest, 0, 0); float z = -ZW / 2 - 0.1f;
        dots[n].SetActive(true); dots[n].transform.position = new Vector3(p.x, p.y, z);
        rest[n].SetActive(showRest); rest[n].transform.position = new Vector3(r.x, r.y, z);
        if (showLinks) Stage.SetRod(links[n], new Vector3(r.x, r.y, z), new Vector3(p.x, p.y, z), 0.018f); else links[n].SetActive(false);
      }
      Stage.SetLine(surf, Row(crest, q, b, -ZW / 2, -0.08f));
    }
    public void Frame(Shot s, int f, float u, float t) {
      HideAll(); float crest = -0.35f;
      switch (s.name) {
        case "D1": { View3D(); float c = -3.2f + t * 1.15f; Fill(c, 0, 0, null); Apply(); Dots(c, 0, 0, false, false);
            int n = 0; for (int i = 0; i < NX; i += 16, n++) { float x0 = -XW / 2 + XW * i / (NX - 1); rails[n].SetActive(u > 0.3f); Stage.SetRod(rails[n], new Vector3(x0, -A - 0.3f, -ZW / 2 - 0.1f), new Vector3(x0, A + 0.3f, -ZW / 2 - 0.1f), 0.02f); }
            int m = 0; for (int j = 1; j <= 8; j++) for (int i = 0; i < 24; i++, m++) { float x0 = -XW / 2 + XW * (i + 0.5f) / 24f, z = -ZW / 2 + ZW * j / 8.5f; var p = Wave(x0, c, 0, 0); lattice[m].SetActive(true); lattice[m].transform.position = new Vector3(p.x, p.y + 0.05f, z); }
            Stage.Mark("rail", new Vector3(-XW / 2 + XW * 160f / (NX - 1), A + 0.35f, -ZW / 2)); } break;
        case "D2": { Side(); Dots(crest, 0, 0, false, false); float g = Stage.Seg(u, 0.08f, 0.32f); var gr = Row(crest, 0, 1, -ZW / 2, -0.12f); int a0 = 0, a1 = gr.Count - 1;
            for (int i = 0; i < gr.Count; i++) { if (gr[i].x < crest - L * 0.42f) a0 = i; if (gr[i].x < crest + L * 0.5f) a1 = i; }
            var part = gr.GetRange(a0, a1 - a0); Stage.SetLine(ghost, part, Mathf.RoundToInt(g * part.Count));
            float top = -9; Vector3 tp = Vector3.zero; foreach (var p in part) if (p.y > top) { top = p.y; tp = p; } Stage.Mark("ghostTop", tp);
            // vertical probe through the tube: find the three crossings of the drawn shape
            float xv = crest + 1.75f * A; var cross = new List<Vector3>(); for (int i = 0; i + 1 < part.Count; i++) { var p = part[i]; var p2 = part[i + 1]; if ((p.x - xv) * (p2.x - xv) <= 0 && p.x != p2.x) cross.Add(Vector3.Lerp(p, p2, (xv - p.x) / (p2.x - p.x))); }
            cross.Sort((p, p2) => p2.y.CompareTo(p.y)); float lk = Stage.Seg(u, 0.36f, 0.48f); if (lk > 0) { vline.SetActive(true); Stage.SetRod(vline, new Vector3(xv, 2.6f, -ZW / 2 - 0.15f), new Vector3(xv, 2.6f - 4.2f * lk, -ZW / 2 - 0.15f), 0.03f); }
            for (int i = 0; i < 3 && i < cross.Count; i++) { bool on = u > 0.5f + 0.1f * i; hits[i].SetActive(on); hits[i].transform.position = cross[i] + new Vector3(0, 0, -0.1f); Stage.Mark("h" + (i + 1), cross[i]); }
          } break;
        case "D3": { Side(); float q = 0.92f * Stage.Ease(Stage.Seg(u, 0.12f, 0.6f)); Dots(crest, q, 0, false, false); Stage.SetLine(ghost, Row(crest, 0, 0, -ZW / 2, -0.04f)); Stage.Mark("crest", new Vector3(crest, A, -ZW / 2)); } break;
        case "D4": { Side(); float q = Mathf.Lerp(0.92f, 2.05f, Stage.Ease(Stage.Seg(u, 0.1f, 0.5f))); Dots(crest, q, 0, false, false); Stage.SetLine(ghost, Row(crest, 0, 0, -ZW / 2, -0.04f)); Stage.Mark("crest", new Vector3(crest, A * 0.82f, -ZW / 2)); } break;
        case "D5": { Side(); float g = Stage.Seg(u, 0.03f, 0.3f), b = Stage.Ease(Stage.Seg(u, 0.5f, 0.92f)); var gr = Row(crest, 0, 1, -ZW / 2, -0.12f); int a0 = 0, a1 = gr.Count - 1;
            for (int i = 0; i < gr.Count; i++) { if (gr[i].x < crest - L * 0.42f) a0 = i; if (gr[i].x < crest + L * 0.5f) a1 = i; }
            var part = gr.GetRange(a0, a1 - a0); Stage.SetLine(ghost, part, Mathf.RoundToInt(g * part.Count)); float top = -9; Vector3 tp = Vector3.zero; foreach (var p in part) if (p.y > top) { top = p.y; tp = p; } Stage.Mark("ghostTop", tp);
            Dots(crest, 0, b, false, false); var m = Wave(crest + 0.1f, crest, 0, b); Stage.Mark("mover", new Vector3(m.x, m.y, -ZW / 2)); } break;
        case "D6": { View3D(1); float c = -1.2f + t * 0.35f, grow = Stage.Ease(Stage.Seg(u, 0.06f, 0.6f)); Fill(c, 0, 1, null);
            for (int j = 0; j < NZ; j++) for (int i = 0; i < NX; i++) { int a = j * NX + i; v[a].z = -ZW / 2 + (v[a].z + ZW / 2) * Mathf.Max(0.004f, grow); } Apply();
            Stage.SetLine(slices[0], Row(c, 0, 1, -ZW / 2, -0.07f)); Stage.SetLine(slices[1], Row(c, 0, 1, -ZW / 2 + ZW * grow, 0.07f)); } break;
        case "D7": { View3D(0.42f); float c = -1.8f + t * 0.45f, zf = Mathf.Lerp(-ZW / 2 - 1.5f, ZW / 2 - 2.5f, Stage.Seg(u, 0.08f, 0.95f));
            System.Func<float, float> bz = z => SS(zf + 3.2f, zf, z); Fill(c, 0, -1, bz); Apply();
            var cp = new List<Vector3>(); for (int j = 0; j <= 40; j++) { float z = -ZW / 2 + ZW * j / 40f; cp.Add(new Vector3(c - 0.2f, A + 1.15f + 1.1f * bz(z), z)); } Stage.SetLine(curve, cp);
            Stage.Mark("curveHi", new Vector3(c - 0.2f, A + 2.3f, Mathf.Max(-ZW / 2, zf - 0.6f))); Stage.Mark("curveLo", new Vector3(c - 0.2f, A + 1.2f, Mathf.Min(ZW / 2, zf + 4.2f))); } break;
      }
    }
  }
}
