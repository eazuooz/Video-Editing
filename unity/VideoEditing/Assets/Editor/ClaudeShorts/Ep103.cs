// 103 · Why the blue sky turns black on the way to space, and why the ground bends.
// Top: what the player sees, drawn by our own shader (Atmo.shader). Bottom: the same moment from the side.
// D1 a sky picture that follows the camera (skybox) never changes. D2 one ray per pixel, walking through the air and
// adding scattered sunlight. D3 higher up there is less air left along the ray. D4 the ground is a sphere: a ray that
// hits it is ground, a ray that misses is sky, and the grazing ray is the horizon.
// Model planet 600 km radius with a 70 km atmosphere (small on purpose). Our own implementation, not any game's code.
using System; using System.Collections.Generic; using UnityEngine;
namespace ClaudeShorts {
  public class Ep103 : IEpisode {
    const float RP = 600, RA = 670, HS = 8, K = 0.0125f, PITCH = -0.1745f, TAN = 0.57735f, ASPECT = 984f / (908f * 0.6f), YTOP = -0.9f, CX = -2.5f;
    static readonly Vector3 Q0 = new Vector3(0, 300, 5); static readonly double[] BETA = { 5.8e-3, 13.5e-3, 33.1e-3 }; static readonly Vector3 SUN = new Vector3(0.5494f, 0.4995f, 0.6693f);
    Material atmo, swatchMat; Camera camB; GameObject planet, flat, skyBox, camDot, swatch; List<LineRenderer> segs = new List<LineRenderer>(); int segUsed; List<GameObject> dots = new List<GameObject>(); int dotUsed;
    Material lineWhite, lineGhost, lineTeal, lineYellow, lineGreen, lineBlue, dotYellow;
    void L(Vector3 a, Vector3 b, Material m, float w) { if (segUsed == segs.Count) segs.Add(Stage.Line(m, w)); var l = segs[segUsed++]; l.sharedMaterial = m; l.startWidth = l.endWidth = w; l.positionCount = 2; l.SetPosition(0, a); l.SetPosition(1, b); }
    void Dot(Vector3 p, float r, Material m) { if (dotUsed == dots.Count) dots.Add(Stage.Ball(Vector3.zero, 0.5f, m)); var g = dots[dotUsed++]; g.SetActive(true); g.GetComponent<MeshRenderer>().sharedMaterial = m; g.transform.position = p; g.transform.localScale = Vector3.one * 2 * r; }
    static Mesh Disc(float r, int n) { var v = new Vector3[n + 1]; var t = new int[n * 3]; for (int i = 0; i < n; i++) { float a = i / (float)n * 6.2831853f; v[i + 1] = new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, 0); t[i * 3] = 0; t[i * 3 + 1] = 1 + (i + 1) % n; t[i * 3 + 2] = 1 + i; } var m = new Mesh(); m.vertices = v; m.triangles = t; m.RecalculateBounds(); return m; }
    static float Alt(float u) { return Mathf.Pow(150f, Stage.Ease(u)); }
    // side view: x along the view direction, y up; km -> units
    static Vector3 D(float xKm, float hKm, float z = -0.2f) { return new Vector3(CX + xKm * K, YTOP + hKm * K, z); }
    static bool Hit(Vector2 o, Vector2 d, float r, out float t0, out float t1) { float b = Vector2.Dot(o, d), c = Vector2.Dot(o, o) - r * r, h = b * b - c; t0 = t1 = 0; if (h < 0) return false; h = Mathf.Sqrt(h); t0 = -b - h; t1 = -b + h; return true; }
    static Vector3 Along(float alt, Vector2 d, float t) { Vector2 p = new Vector2(0, RP + alt) + d * t; return D(p.x, p.y - RP); }   // flat drawing of a point given in planet-centred km
    Vector3 Top(float ux, float uy) { return Q0 + new Vector3((ux - 0.5f) * 2 * ASPECT, (uy - 0.5f) * 2, -0.1f); }
    static float Elev(float uy) { return PITCH + Mathf.Atan((uy - 0.5f) * 2 * TAN); }
    // the same single-scattering sum as the shader, for one ray, stopping after `upto` of n steps (drives the colour swatch)
    static Color March(float alt, float elev, int n, int upto) {
      double ox = 0, oy = RP + alt, dx = Math.Cos(elev), dy = Math.Sin(elev); double b = ox * dx + oy * dy, c = ox * ox + oy * oy - (double)RA * RA, h = b * b - c; if (h < 0) return Color.black; double t1 = -b + Math.Sqrt(h), ds = t1 / n, od = 0; double[] sum = new double[3];
      double sx = SUN.z, sy = SUN.y, sz = SUN.x;   // sun expressed in (forward, up, side)
      for (int i = 0; i < upto; i++) { double t = (i + 0.5) * ds, px = ox + dx * t, py = oy + dy * t, pz = 0; double dens = Math.Exp(-Math.Max(Math.Sqrt(px * px + py * py) - RP, 0) / HS) * ds; od += dens;
        double pb = px * sx + py * sy + pz * sz, pc = px * px + py * py + pz * pz - (double)RA * RA, ph = pb * pb - pc; double s1 = -pb + Math.Sqrt(Math.Max(ph, 0)), dl = s1 / 8, ol = 0;
        for (int j = 0; j < 8; j++) { double l = (j + 0.5) * dl, qx = px + sx * l, qy = py + sy * l, qz = pz + sz * l; ol += Math.Exp(-Math.Max(Math.Sqrt(qx * qx + qy * qy + qz * qz) - RP, 0) / HS) * dl; }
        for (int k = 0; k < 3; k++) sum[k] += Math.Exp(-BETA[k] * (od + ol)) * dens; }
      double mu = dx * sx + dy * sy, phase = 3.0 / (16.0 * Math.PI) * (1 + mu * mu); var col = new Color(); for (int k = 0; k < 3; k++) { double v = 1 - Math.Exp(-22.0 * BETA[k] * phase * sum[k] * 1.5); col[k] = Mathf.LinearToGammaSpace((float)v); } col.a = 1; return col;
    }
    public void Build() {
      lineWhite = Stage.Flat(Stage.Hex(0xffffff), true); lineGhost = Stage.Flat(Stage.Hex(0x9fb0cc, 0.85f), true); lineTeal = Stage.Flat(Stage.Hex(0x53e0ff), true); lineYellow = Stage.Flat(Stage.Hex(0xffd44e), true); lineGreen = Stage.Flat(Stage.Hex(0x5fe08a), true); lineBlue = Stage.Flat(Stage.Hex(0x6fa8ff), true); dotYellow = Stage.Flat(Stage.Hex(0xffd44e), true);
      atmo = new Material(Shader.Find("ClaudeShorts/Atmo")); atmo.SetFloat("_Aspect", ASPECT); atmo.SetFloat("_Tan", TAN); atmo.SetFloat("_Pitch", PITCH);
      var q = GameObject.CreatePrimitive(PrimitiveType.Quad); q.transform.position = Q0; q.transform.localScale = new Vector3(2 * ASPECT, 2, 1); q.GetComponent<MeshRenderer>().sharedMaterial = atmo;
      camB = Stage.AddCamera(new Rect(0, 0, 1, 0.38f), Stage.Hex(0x0b1424)); camB.orthographic = true; camB.orthographicSize = 1.7f; camB.transform.position = new Vector3(0, 0, -10); camB.transform.rotation = Quaternion.identity;
      planet = Stage.Group("planet"); Vector3 pc = new Vector3(CX, YTOP - RP * K, 0.4f); float[] hs = { 70, 30, 12 }; float[] al = { 0.22f, 0.3f, 0.4f };
      for (int i = 0; i < 3; i++) { var m = Stage.Flat(Stage.Hex(0x4f8fe6, al[i])); m.renderQueue = 1980 + i; Stage.MeshObj(Disc((RP + hs[i]) * K, 720), m, planet.transform).transform.position = pc + new Vector3(0, 0, -0.01f * i); }
      var pm = Stage.Flat(Stage.Hex(0x2f6b3a)); pm.renderQueue = 1990; Stage.MeshObj(Disc(RP * K, 720), pm, planet.transform).transform.position = pc + new Vector3(0, 0, -0.1f);
      flat = Stage.Group("flat"); var fm = Stage.Flat(Stage.Hex(0x2f6b3a)); fm.renderQueue = 1990; Stage.Box(new Vector3(0, YTOP - 1.5f, 0.3f), new Vector3(12, 3, 0.02f), fm, flat.transform);
      skyBox = Stage.Group("skybox"); var sm = Stage.Flat(Stage.Hex(0x4f8fe6, 0.4f)); sm.renderQueue = 1985; Stage.Box(Vector3.zero, new Vector3(1.3f, 1.3f, 0.02f), sm, skyBox.transform);
      camDot = Stage.Ball(Vector3.zero, 0.09f, Stage.Flat(Stage.Hex(0xffffff), true)); swatchMat = Stage.Flat(Color.black, true); swatch = Stage.Box(new Vector3(3.6f, 0.95f, -0.3f), new Vector3(1.0f, 0.62f, 0.02f), swatchMat);
    }
    void CamFov(Vector3 c) { camDot.transform.position = c + new Vector3(0, 0, -0.2f); for (int s = -1; s <= 1; s += 2) { float e = PITCH + s * 0.5236f; L(c, c + new Vector3(Mathf.Cos(e), Mathf.Sin(e)) * 0.55f, lineWhite, 0.025f); } }
    public void Frame(Shot sh, int f, float u, float t) {
      segUsed = 0; dotUsed = 0; Stage.cam.rect = new Rect(0, 0.4f, 1, 0.6f); Stage.Ortho(new Vector3(0, 300, 0), Q0, 1f); planet.SetActive(true); flat.SetActive(false); skyBox.SetActive(false); swatch.SetActive(false);
      float alt = 1; atmo.SetFloat("_Mode", 1);
      switch (sh.name) {
        case "D1": { alt = Alt(Stage.Seg(u, 0.12f, 0.95f)); atmo.SetFloat("_Mode", 0); planet.SetActive(false); flat.SetActive(true); skyBox.SetActive(true); Vector3 c = D(0, alt + 2); CamFov(c); skyBox.transform.position = c + new Vector3(0, 0, 0.25f);
            for (int k = 0; k < 4; k++) { float a = k * 1.5708f + 0.7854f, b = a + 1.5708f; L(c + new Vector3(Mathf.Cos(a), Mathf.Sin(a)) * 0.92f, c + new Vector3(Mathf.Cos(b), Mathf.Sin(b)) * 0.92f, lineBlue, 0.04f); }
            Stage.Mark("box", c + new Vector3(2.6f, 0.1f, 0), camB); Stage.Mark("gnd", new Vector3(2.9f, YTOP - 0.38f, 0), camB); } break;
        case "D2": { alt = 2; float uy = 0.8f, e = Elev(uy); Vector2 d = new Vector2(Mathf.Cos(e), Mathf.Sin(e)); float t0, t1; Hit(new Vector2(0, RP + alt), d, RA, out t0, out t1); Vector3 c = D(0, alt); CamFov(c);
            float grow = Stage.Ease(Stage.Seg(u, 0.03f, 0.26f)); L(c, Along(alt, d, t1 * grow), lineWhite, 0.045f); const int N = 10; int shown = Mathf.Clamp((int)(Stage.Seg(u, 0.34f, 0.78f) * N + 0.999f), 0, N); if (u < 0.34f) shown = 0; Vector2 sd = new Vector2(SUN.z, SUN.y).normalized;
            for (int k = 0; k < shown; k++) { Vector3 p = Along(alt, d, (k + 0.5f) / N * t1); Dot(p + new Vector3(0, 0, -0.1f), 0.06f, dotYellow); L(p + (Vector3)sd * 0.55f, p + (Vector3)sd * 0.12f, lineYellow, 0.03f); }
            swatch.SetActive(true); swatchMat.SetColor("_Color", March(alt, e, N, shown)); Stage.Mark("pick", Top(0.5f, uy)); Stage.Mark("sw", new Vector3(3.6f, 1.45f, 0), camB); if (shown > 0) Stage.Mark("step", Along(alt, d, 0.5f / N * t1), camB); Stage.Mark("ray", Along(alt, d, t1 * 0.62f * Mathf.Max(grow, 0.3f)), camB); Stage.Mark("sun", Along(alt, d, 0.75f * t1) + (Vector3)sd * 0.75f, camB); } break;
        case "D3": { alt = Alt(Stage.Seg(u, 0.08f, 0.95f)); float e = 0.26f; Vector2 d = new Vector2(Mathf.Cos(e), Mathf.Sin(e)); Vector3 c = D(0, alt); CamFov(c); float t0, t1; bool inAir = Hit(new Vector2(0, RP + alt), d, RA, out t0, out t1) && t1 > 0; float far = 520;
            if (inAir) { L(c, Along(alt, d, t1), lineTeal, 0.09f); L(Along(alt, d, t1), Along(alt, d, Mathf.Max(far, t1)), lineGhost, 0.03f); Stage.Mark("air", Along(alt, d, t1 * 0.5f) + new Vector3(0, 0.3f, 0), camB); } else { L(c, Along(alt, d, far), lineGhost, 0.03f); Stage.Mark("noair", Along(alt, d, 200) + new Vector3(0, 0.28f, 0), camB); } } break;
        case "D4": { alt = Mathf.Lerp(4, 150, Stage.Ease(Stage.Seg(u, 0.3f, 0.95f))); Vector3 c = D(0, alt); camDot.transform.position = c + new Vector3(0, 0, -0.2f); float dip = Mathf.Acos(RP / (RP + alt)), tan = Mathf.Sqrt((RP + alt) * (RP + alt) - RP * RP); Vector2 o = new Vector2(0, RP + alt); bool g = false, s = false;
            for (int k = 0; k < 9; k++) { float e = (20 - k * 10) * Mathf.Deg2Rad; Vector2 d = new Vector2(Mathf.Cos(e), Mathf.Sin(e)); float t0, t1;
              if (Hit(o, d, RP, out t0, out t1) && t0 > 0) { L(c, Along(alt, d, t0), lineGreen, 0.04f); Dot(Along(alt, d, t0) + new Vector3(0, 0, -0.1f), 0.05f, lineGreen); if (!g && k >= 5) { g = true; Stage.Mark("hitG", Along(alt, d, t0), camB); } }
              else { L(c, Along(alt, d, 560), lineBlue, 0.04f); if (!s && k == 1) { s = true; Stage.Mark("miss", Along(alt, d, 330), camB); } } }
            Vector2 hd = new Vector2(Mathf.Cos(-dip), Mathf.Sin(-dip)); L(c, Along(alt, hd, tan), lineYellow, 0.08f); Dot(Along(alt, hd, tan) + new Vector3(0, 0, -0.1f), 0.08f, dotYellow); Stage.Mark("hz", Along(alt, hd, tan), camB);
            float uy = 0.5f + Mathf.Tan(-dip - PITCH) / (2 * TAN); Stage.Mark("hzTop", Top(0.5f, uy)); Stage.Mark("hzL", Top(0.03f, uy)); Stage.Mark("hzR", Top(0.97f, uy)); } break;
      }
      atmo.SetFloat("_Alt", alt); Stage.Val("alt", alt); Stage.Mark("altTag", Top(0.86f, 0.9f)); Stage.Mark("viewTag", Top(0.11f, 0.9f)); Stage.Mark("sideTag", new Vector3(-3.95f, 1.42f, 0), camB);
      for (int i = segUsed; i < segs.Count; i++) segs[i].positionCount = 0; for (int i = dotUsed; i < dots.Count; i++) dots[i].SetActive(false);
    }
  }
}
