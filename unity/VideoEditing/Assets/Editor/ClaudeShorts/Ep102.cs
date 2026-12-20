// 102 · Same code, same input, different result: why two screens of online pool must match to the last digit.
// Our own 2D ball model. "Device B" runs the same code but rounds multiply-add in one step (FMA), which is how a
// compiler or CPU can legitimately differ. Lockstep, checksum, fixed timestep and fixed-point are then shown on the
// same table. This is a teaching model, not the networking or physics of any particular game.
using System; using System.Collections.Generic; using UnityEngine;
namespace ClaudeShorts {
  public class Ep102 : IEpisode {
    const int NB = 11, STEPS = 4200, EIGHT = 5, Q = 24; const float DT = 1f / 600, TW = 2f, TH = 1f, BR = 0.036f, PKR = 0.078f, DEC = 0.85f, WALL = 0.9f, SC = 3.9f; const long ONE = 1L << Q;
    static readonly Vector2[] PK = { new Vector2(0, 0), new Vector2(1, 0), new Vector2(2, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(2, 1) };
    class Run { public float[,] x = new float[STEPS + 1, NB], y = new float[STEPS + 1, NB]; public int[] pot = new int[NB]; public Vector2[] potAt = new Vector2[NB]; public List<int> hits = new List<int>(); public int end = STEPS; }
    static float MA(float a, float b, float c, bool fma) { return fma ? (float)((double)a * b + c) : (float)((float)(a * b) + c); }
    static void Rack(float[] x, float[] y) { x[0] = 0.5f; y[0] = 0.5f; int k = 1; float g = 2 * BR + 0.0006f; for (int r = 0; r < 4; r++) for (int c = 0; c <= r; c++) { x[k] = 1.38f + r * g * 0.8660254f; y[k] = 0.5f + (c - r / 2f) * g; k++; } }

    class St { public float[] x = new float[NB], y = new float[NB]; public bool[] gone = new bool[NB]; public St() { Rack(x, y); } }
    // one shot on a table that keeps its balls between shots. pot[i]: step in this shot at which ball i dropped (0 = already gone, MaxValue = still on the table)
    static int[] Shoot(St st, float ang, float pw, bool fma, Run rec, out int end) {
      var x = st.x; var y = st.y; var vx = new float[NB]; var vy = new float[NB]; var pot = new int[NB]; for (int i = 0; i < NB; i++) pot[i] = st.gone[i] ? 0 : int.MaxValue;
      vx[0] = pw * Mathf.Cos(ang); vy[0] = pw * Mathf.Sin(ang); float decdt = DEC * DT, rr4 = 4 * BR * BR; end = STEPS;
      for (int s = 0; s <= STEPS; s++) {
        if (rec != null) for (int i = 0; i < NB; i++) { rec.x[s, i] = x[i]; rec.y[s, i] = y[i]; }
        if (s == STEPS) break; bool any = false;
        for (int i = 0; i < NB; i++) { if (pot[i] <= s) continue; if (vx[i] == 0 && vy[i] == 0) continue; any = true; x[i] = MA(vx[i], DT, x[i], fma); y[i] = MA(vy[i], DT, y[i], fma);
          float sp = (float)Math.Sqrt(MA(vx[i], vx[i], vy[i] * vy[i], fma)); if (sp > 0) { float ns = sp - decdt; if (ns < 0) ns = 0; float k = ns / sp; vx[i] *= k; vy[i] *= k; } }
        if (!any && s > 5) { end = s; if (rec != null) for (int q = s + 1; q <= STEPS; q++) for (int i = 0; i < NB; i++) { rec.x[q, i] = x[i]; rec.y[q, i] = y[i]; } break; }
        for (int i = 0; i < NB; i++) for (int j = i + 1; j < NB; j++) {   // always the same pair order
          if (pot[i] <= s || pot[j] <= s) continue; float dx = x[j] - x[i], dy = y[j] - y[i]; float d2 = MA(dx, dx, dy * dy, fma); if (d2 >= rr4 || d2 <= 0) continue;
          float d = (float)Math.Sqrt(d2), nx = dx / d, ny = dy / d; float rel = MA(vx[j] - vx[i], nx, (vy[j] - vy[i]) * ny, fma);
          if (rel < 0) { vx[i] = MA(rel, nx, vx[i], fma); vy[i] = MA(rel, ny, vy[i], fma); vx[j] = MA(-rel, nx, vx[j], fma); vy[j] = MA(-rel, ny, vy[j], fma); if (rec != null) rec.hits.Add(s); }
          float ov = (2 * BR - d) * 0.5f; x[i] -= nx * ov; y[i] -= ny * ov; x[j] += nx * ov; y[j] += ny * ov; }
        for (int i = 0; i < NB; i++) { if (pot[i] <= s) continue; bool inP = false;
          for (int p = 0; p < 6; p++) { float dx = x[i] - PK[p].x, dy = y[i] - PK[p].y; if (dx * dx + dy * dy < PKR * PKR) { pot[i] = s + 1; if (rec != null) rec.potAt[i] = PK[p]; inP = true; break; } }
          if (inP) continue;
          if (x[i] < BR) { x[i] = BR; vx[i] = -vx[i] * WALL; } else if (x[i] > TW - BR) { x[i] = TW - BR; vx[i] = -vx[i] * WALL; }
          if (y[i] < BR) { y[i] = BR; vy[i] = -vy[i] * WALL; } else if (y[i] > TH - BR) { y[i] = TH - BR; vy[i] = -vy[i] * WALL; } }
      }
      for (int i = 0; i < NB; i++) st.gone[i] = pot[i] != int.MaxValue; if (rec != null) { rec.pot = pot; rec.end = end; } return pot;
    }
    static float Gap(St a, St b) { float m = 0; for (int i = 0; i < NB; i++) { if (a.gone[i] != b.gone[i]) return 1; if (a.gone[i]) continue; float dx = a.x[i] - b.x[i], dy = a.y[i] - b.y[i]; m = Mathf.Max(m, Mathf.Sqrt(dx * dx + dy * dy)); } return m; }
    // the same inputs on both devices: a break, then every later shot aims the cue ball at the 8-ball as device A sees it
    const int MAXSHOT = 6; const float PW2 = 4.4f;
    static int Game(float a0, float p0, float off, List<Run> ra, List<Run> rb, float[] angs, int stopAt) {
      var A = new St(); var B = new St();
      for (int k = 0; k < MAXSHOT; k++) {
        if (A.gone[0] || B.gone[0] || A.gone[EIGHT] || B.gone[EIGHT]) return -1; float gap = Gap(A, B); if (gap > 0.004f) return -1;
        float ang = k == 0 ? a0 : Mathf.Atan2(A.y[EIGHT] - A.y[0], A.x[EIGHT] - A.x[0]) + off, pw = k == 0 ? p0 : PW2; if (angs != null) angs[k] = ang;
        float far8 = 9; for (int p = 0; p < 6; p++) far8 = Mathf.Min(far8, Vector2.Distance(new Vector2(A.x[EIGHT], A.y[EIGHT]), PK[p]));
        Run r1 = null, r2 = null; if (ra != null) { r1 = new Run(); r2 = new Run(); ra.Add(r1); rb.Add(r2); } int e1, e2; var pa = Shoot(A, ang, pw, false, r1, out e1); var pb = Shoot(B, ang, pw, true, r2, out e2);
        if (k == stopAt) return k;
        if (k >= 1 && far8 > 0.3f && pa[EIGHT] != int.MaxValue && pb[EIGHT] == int.MaxValue && pa[EIGHT] > 600 && pa[EIGHT] < 3300 && pa[0] == int.MaxValue && pb[0] == int.MaxValue) return k;
      }
      return -1;
    }
    // the same table computed only with integers (Q24 fixed-point): no rounding mode can change the result
    static long F(double v) { return (long)Math.Round(v * ONE); }
    static long ISqrt(long v) { if (v <= 0) return 0; long r = (long)Math.Sqrt((double)v); while (r * r > v) r--; while ((r + 1) * (r + 1) <= v) r++; return r; }
    static void SimI(float ang, float pw, Run rec) {
      var fx = new float[NB]; var fy = new float[NB]; Rack(fx, fy); var x = new long[NB]; var y = new long[NB]; var vx = new long[NB]; var vy = new long[NB]; var pot = rec.pot; for (int i = 0; i < NB; i++) { pot[i] = int.MaxValue; x[i] = F(fx[i]); y[i] = F(fy[i]); }
      vx[0] = F(pw * Math.Cos(ang)); vy[0] = F(pw * Math.Sin(ang)); long dt = F(DT), decdt = F(DEC * DT), br = F(BR), tw = F(TW), th = F(TH), wall = F(WALL), rr4 = 4 * br * br, pk2 = F(PKR) * F(PKR);
      for (int s = 0; s <= STEPS; s++) {
        for (int i = 0; i < NB; i++) { rec.x[s, i] = (float)(x[i] / (double)ONE); rec.y[s, i] = (float)(y[i] / (double)ONE); }
        if (s == STEPS) break;
        for (int i = 0; i < NB; i++) { if (pot[i] <= s) continue; if (vx[i] == 0 && vy[i] == 0) continue; x[i] += (vx[i] * dt) >> Q; y[i] += (vy[i] * dt) >> Q;
          long sp = ISqrt(vx[i] * vx[i] + vy[i] * vy[i]); if (sp > 0) { long ns = sp - decdt; if (ns < 0) ns = 0; vx[i] = vx[i] * ns / sp; vy[i] = vy[i] * ns / sp; } }
        for (int i = 0; i < NB; i++) for (int j = i + 1; j < NB; j++) {
          if (pot[i] <= s || pot[j] <= s) continue; long dx = x[j] - x[i], dy = y[j] - y[i]; long d2 = dx * dx + dy * dy; if (d2 >= rr4 || d2 <= 0) continue;
          long d = ISqrt(d2), nx = (dx << Q) / d, ny = (dy << Q) / d; long rel = ((vx[j] - vx[i]) * nx + (vy[j] - vy[i]) * ny) >> Q;
          if (rel < 0) { vx[i] += (rel * nx) >> Q; vy[i] += (rel * ny) >> Q; vx[j] -= (rel * nx) >> Q; vy[j] -= (rel * ny) >> Q; rec.hits.Add(s); }
          long ov = (2 * br - d) / 2; x[i] -= (nx * ov) >> Q; y[i] -= (ny * ov) >> Q; x[j] += (nx * ov) >> Q; y[j] += (ny * ov) >> Q; }
        for (int i = 0; i < NB; i++) { if (pot[i] <= s) continue; bool inP = false;
          for (int p = 0; p < 6; p++) { long dx = x[i] - F(PK[p].x), dy = y[i] - F(PK[p].y); if (dx * dx + dy * dy < pk2) { pot[i] = s + 1; rec.potAt[i] = PK[p]; inP = true; break; } }
          if (inP) continue;
          if (x[i] < br) { x[i] = br; vx[i] = -((vx[i] * wall) >> Q); } else if (x[i] > tw - br) { x[i] = tw - br; vx[i] = -((vx[i] * wall) >> Q); }
          if (y[i] < br) { y[i] = br; vy[i] = -((vy[i] * wall) >> Q); } else if (y[i] > th - br) { y[i] = th - br; vy[i] = -((vy[i] * wall) >> Q); } }
      }
    }
    static string Sum(Run r, int s) { uint h = 2166136261; for (int i = 0; i < NB; i++) { if (r.pot[i] <= s) { h ^= 255; h *= 16777619; continue; } foreach (byte b in BitConverter.GetBytes(r.x[s, i])) { h ^= b; h *= 16777619; } foreach (byte b in BitConverter.GetBytes(r.y[s, i])) { h ^= b; h *= 16777619; } }
      string d = (h % 100000000u).ToString("D8"); return d.Substring(0, 4) + " " + d.Substring(4); }

    Run A, B, I; float ang, pw, ang0, pw0; float[] dlog = new float[STEPS + 1]; int tEnd, shotK; string ckA, ckB, ckI, r1, r2; List<Run> RA = new List<Run>(), RB = new List<Run>(); List<Vector3> gpts = new List<Vector3>(); List<float> gticks = new List<float>(), gbounds = new List<float>(); int histN;
    const float GX0 = -3.9f, GX1 = 3.9f, GY0 = -4.0f, GY1 = -1.3f;
    GameObject tabA, tabB, panels; GameObject[] bA = new GameObject[NB], bB = new GameObject[NB], demo = new GameObject[6]; LineRenderer[] rings = new LineRenderer[NB]; LineRenderer aimA, aimB, graph; GameObject packet, headA, headB;
    List<LineRenderer> segs = new List<LineRenderer>(); int segUsed; Material lineGhost, lineTeal, lineRed, lineYellow, lineWhite;
    static readonly Vector3 OA = new Vector3(-3.9f, 0.42f, 0), OB = new Vector3(-3.9f, -4.36f, 0);
    static Vector3 P(Vector3 o, float x, float y, float z = -0.2f) { return o + new Vector3(x * SC, y * SC, z); }
    void L(Vector3 a, Vector3 b, Material m, float w) { if (segUsed == segs.Count) segs.Add(Stage.Line(m, w)); var l = segs[segUsed++]; l.sharedMaterial = m; l.startWidth = l.endWidth = w; l.positionCount = 2; l.SetPosition(0, a); l.SetPosition(1, b); }
    GameObject Table(Vector3 o, string name) {
      var g = Stage.Group(name); var rail = Stage.Flat(Stage.Hex(0x4a3524)); rail.renderQueue = 1970; var felt = Stage.Flat(Stage.Hex(0x1d6f8a)); felt.renderQueue = 1980; var hole = Stage.Flat(Stage.Hex(0x08101c)); hole.renderQueue = 1990;
      Stage.Box(P(o, TW / 2, TH / 2, 0.4f), new Vector3(TW * SC + 0.36f, TH * SC + 0.36f, 0.02f), rail, g.transform); Stage.Box(P(o, TW / 2, TH / 2, 0.3f), new Vector3(TW * SC, TH * SC, 0.02f), felt, g.transform);
      foreach (var p in PK) { var b = Stage.Ball(P(o, p.x, p.y, 0.2f), PKR * SC * 0.9f, hole, g.transform); b.transform.localScale = new Vector3(PKR * SC * 1.8f, PKR * SC * 1.8f, 0.02f); }
      return g;
    }
    void Balls(Run r, GameObject[] b, Vector3 o, int s) { for (int i = 0; i < NB; i++) { bool on = r.pot[i] > s; b[i].SetActive(on); if (on) b[i].transform.position = P(o, r.x[s, i], r.y[s, i]); } }
    void Aim(LineRenderer l, Vector3 o, Run r, float an, bool on) { l.positionCount = on ? 2 : 0; if (!on) return; float cx = r.x[0, 0], cy = r.y[0, 0]; l.SetPosition(0, P(o, cx, cy, -0.3f)); l.SetPosition(1, P(o, cx + 0.5f * Mathf.Cos(an), cy + 0.5f * Mathf.Sin(an), -0.3f)); }
    static float Diff(Run a, Run b, int s) { float m = 0; for (int i = 0; i < NB; i++) { bool la = a.pot[i] > s, lb = b.pot[i] > s; if (la != lb) return 0; if (!la) continue; float dx = a.x[s, i] - b.x[s, i], dy = a.y[s, i] - b.y[s, i]; m = Mathf.Max(m, Mathf.Sqrt(dx * dx + dy * dy)); } return Mathf.Log10(Mathf.Clamp(m, 1e-8f, 1f)); }

    public void Build() {
      bool found = false; int tries = 0; float off = 0; ang0 = 0.012f; pw0 = 6f; shotK = -1; var angs = new float[MAXSHOT];
      for (int k = 0; k < 420 && !found; k++) { float a = ((k % 12) - 5.5f) * 0.009f, p = 5.3f + ((k / 12) % 5) * 0.2f, o = ((k / 60) - 3) * 0.011f; tries++; int hit = Game(a, p, o, null, null, null, -2); if (hit >= 1) { found = true; ang0 = a; pw0 = p; off = o; shotK = hit; } }
      if (!found) shotK = 0; Game(ang0, pw0, off, RA, RB, angs, shotK); A = RA[shotK]; B = RB[shotK]; ang = angs[shotK]; I = new Run(); SimI(ang0, pw0, I);
      tEnd = found ? Mathf.Min(STEPS, A.pot[EIGHT] + 720) : Mathf.Min(STEPS, Mathf.Max(A.end, B.end));
      // difference between the two devices over every shot so far (only while balls are moving), sampled for the graph
      int total = 0; for (int k = 0; k <= shotK; k++) total += k < shotK ? Mathf.Max(RA[k].end, RB[k].end) : tEnd; int acc = 0;
      for (int k = 0; k <= shotK; k++) { int len = k < shotK ? Mathf.Max(RA[k].end, RB[k].end) : tEnd; gbounds.Add(Mathf.Lerp(GX0, GX1, acc / (float)total)); if (k == shotK) histN = gpts.Count;
        for (int q = 0; q <= len; q += 12) gpts.Add(new Vector3(Mathf.Lerp(GX0, GX1, (acc + q) / (float)total), Mathf.Lerp(GY0, GY1, (Diff(RA[k], RB[k], q) + 8) / 8f), -0.3f));
        int last = -99; foreach (int h in RA[k].hits) { if (h > len) break; if (h - last < 9) continue; last = h; gticks.Add(Mathf.Lerp(GX0, GX1, (acc + h) / (float)total)); } acc += len; }
      ckA = Sum(A, tEnd); ckB = Sum(B, tEnd); ckI = Sum(I, STEPS); r1 = r2 = "";
      for (int k = 0; k < 4000; k++) { float fa = pw0 - k * 0.0001f; float q1 = MA(fa, DT, 0.5f, false), q2 = MA(fa, DT, 0.5f, true); if (q1 != q2) { r1 = ((double)q1).ToString("F9", System.Globalization.CultureInfo.InvariantCulture); r2 = ((double)q2).ToString("F9", System.Globalization.CultureInfo.InvariantCulture); break; } }
      Debug.Log("CLAUDE-102 found " + found + " tries " + tries + " ang0 " + ang0 + " pw0 " + pw0 + " off " + off + " shotK " + shotK + " potA " + A.pot[EIGHT] + " potB " + B.pot[EIGHT] + " startDiffLog " + Diff(A, B, 0) + " tEnd " + tEnd + " ck " + ckA + "/" + ckB + "/" + ckI + " fma " + r1 + "/" + r2 + " pts " + gpts.Count + " hist " + histN);

      lineGhost = Stage.Flat(Stage.Hex(0x7f93b3, 0.8f), true); lineTeal = Stage.Flat(Stage.Hex(0x53e0ff), true); lineRed = Stage.Flat(Stage.Hex(0xff6b5e), true); lineYellow = Stage.Flat(Stage.Hex(0xffd44e), true); lineWhite = Stage.Flat(Stage.Hex(0xffffff), true);
      tabA = Table(OA, "A"); tabB = Table(OB, "B");
      int[] colr = { 0xffffff, 0xf2c230, 0x3f6fe0, 0xe0483f, 0x8a52c9, 0x111111, 0xf08a2c, 0x2fa863, 0xa8403a, 0xf2c230, 0x3f6fe0 };
      for (int i = 0; i < NB; i++) { var m = Stage.Flat(Stage.Hex(colr[i])); m.renderQueue = 2010; bA[i] = Stage.Ball(Vector3.zero, BR * SC, m); bB[i] = Stage.Ball(Vector3.zero, BR * SC, m); rings[i] = Stage.Line(lineWhite, 0.035f); rings[i].loop = true; }
      aimA = Stage.Line(lineYellow, 0.05f); aimB = Stage.Line(lineYellow, 0.05f); graph = Stage.Line(lineYellow, 0.07f); packet = Stage.Ball(Vector3.zero, 0.16f, Stage.Flat(Stage.Hex(0xffd44e), true));
      panels = Stage.Group("panels"); var pm = Stage.Flat(Stage.Hex(0x1b2942)); pm.renderQueue = 1980; Stage.Box(new Vector3(-2.46f, -0.5f, 0.3f), new Vector3(4.56f, 4.2f, 0.02f), pm, panels.transform); Stage.Box(new Vector3(2.46f, -0.5f, 0.3f), new Vector3(4.56f, 4.2f, 0.02f), pm, panels.transform);
      int[] dc = { 0xffffff, 0xf2c230, 0x3f6fe0 }; for (int i = 0; i < 6; i++) { var m = Stage.Flat(Stage.Hex(dc[i % 3])); m.renderQueue = 2010; demo[i] = Stage.Ball(Vector3.zero, 0.42f, m); }
      headA = Stage.Ball(Vector3.zero, 0.13f, Stage.Flat(Stage.Hex(0xffffff), true)); headB = Stage.Ball(Vector3.zero, 0.13f, Stage.Flat(Stage.Hex(0xffffff), true));
    }
    void Labels() { Stage.Mark("labA", P(OA, 0.17f, 0.08f)); Stage.Mark("labB", P(OB, 0.17f, 0.08f)); }
    public void Frame(Shot sh, int f, float u, float t) {
      segUsed = 0; Stage.cam.rect = new Rect(0, 0, 1, 1); Stage.Ortho(new Vector3(0, 0, -10), Vector3.zero, 4.54f);
      tabA.SetActive(false); tabB.SetActive(false); panels.SetActive(false); packet.SetActive(false); headA.SetActive(false); headB.SetActive(false); aimA.positionCount = 0; aimB.positionCount = 0; graph.positionCount = 0;
      for (int i = 0; i < NB; i++) { bA[i].SetActive(false); bB[i].SetActive(false); rings[i].positionCount = 0; } for (int i = 0; i < 6; i++) demo[i].SetActive(false);
      switch (sh.name) {
        case "D1": { tabA.SetActive(true); tabB.SetActive(true); Labels(); int s = (int)(Stage.Seg(u, 0.1f, 0.95f) * tEnd); Balls(A, bA, OA, s); Balls(B, bB, OB, s); Aim(aimA, OA, A, ang, u < 0.1f); Aim(aimB, OB, B, ang, u < 0.1f);
            if (A.pot[EIGHT] > s) Stage.Mark("a8", P(OA, A.x[s, EIGHT], A.y[s, EIGHT])); else Stage.Mark("potA", P(OA, Mathf.Clamp(A.potAt[EIGHT].x, 0.28f, 1.72f), A.potAt[EIGHT].y < 0.5f ? 0.15f : 0.85f)); Stage.Mark("b8", P(OB, B.x[s, EIGHT], B.y[s, EIGHT])); if (A.pot[EIGHT] <= s) Stage.Mark("missB", P(OB, Mathf.Clamp(B.x[s, EIGHT], 0.25f, 1.75f), B.y[s, EIGHT] + (B.y[s, EIGHT] > 0.7f ? -0.14f : 0.14f))); } break;
        case "D2": { tabA.SetActive(true); int s = (int)(Stage.Seg(u, 0.38f, 0.92f) * tEnd); Balls(A, bA, OA, s);
            for (int i = 0; i < NB; i++) { if (B.pot[i] <= s) continue; var l = rings[i]; l.positionCount = 18; Vector3 c = P(OA, B.x[s, i], B.y[s, i], -0.3f); for (int k = 0; k < 18; k++) { float a = k / 18f * 6.28319f; l.SetPosition(k, c + new Vector3(Mathf.Cos(a), Mathf.Sin(a)) * BR * SC * 1.32f); } }
            L(new Vector3(GX0, GY0), new Vector3(GX1, GY0), lineGhost, 0.03f); float y7 = Mathf.Lerp(GY0, GY1, 1 / 8f), yB = Mathf.Lerp(GY0, GY1, (Mathf.Log10(2 * BR) + 8) / 8f);
            for (int k = 0; k < 26; k += 2) { float xa = Mathf.Lerp(GX0, GX1, k / 26f), xb = Mathf.Lerp(GX0, GX1, (k + 1) / 26f); L(new Vector3(xa, y7), new Vector3(xb, y7), lineGhost, 0.025f); L(new Vector3(xa, yB), new Vector3(xb, yB), lineGhost, 0.025f); }
            int n = Mathf.Clamp(u < 0.38f ? (int)(Stage.Seg(u, 0.03f, 0.34f) * histN) + 1 : histN + s / 12 + 1, 1, gpts.Count); graph.positionCount = n; for (int k = 0; k < n; k++) graph.SetPosition(k, gpts[k]); float xNow = gpts[n - 1].x;
            foreach (float x in gticks) { if (x > xNow) break; L(new Vector3(x, GY0 - 0.3f), new Vector3(x, GY0 - 0.06f), lineTeal, 0.035f); }
            for (int k = 0; k < gbounds.Count; k++) { if (gbounds[k] > xNow + 0.01f) break; if (k > 0) L(new Vector3(gbounds[k], GY0), new Vector3(gbounds[k], GY1 + 0.25f), lineGhost, 0.025f); Stage.Mark("sh" + k, new Vector3(gbounds[k] + 0.42f, GY1 + 0.42f)); }
            Stage.Mark("legend", P(OA, 1.0f, 0.07f)); Stage.Mark("gTitle", new Vector3(0, -0.5f)); Stage.Mark("lv7", new Vector3(GX1 - 1.75f, y7 + 0.28f)); Stage.Mark("lvB", new Vector3(GX0 + 1.1f, yB + 0.3f)); Stage.Mark("now", gpts[n - 1]); Stage.Mark("ticks", new Vector3(GX1 - 1.6f, GY0 - 0.36f)); } break;
        case "D3": { tabA.SetActive(true); tabB.SetActive(true); Labels(); int s = (int)(Stage.Seg(u, 0.38f, 1f) * 2700); Balls(I, bA, OA, s); Balls(I, bB, OB, s); Aim(aimA, OA, I, ang0, u < 0.38f); Aim(aimB, OB, I, ang0, u > 0.3f && u < 0.38f);
            if (u > 0.08f && u < 0.34f) { float k = Stage.Ease(Stage.Seg(u, 0.1f, 0.3f)); Vector3 p = Vector3.Lerp(P(OA, 0.5f, 0.5f, -0.4f), P(OB, 0.5f, 0.5f, -0.4f), k); packet.SetActive(true); packet.transform.position = p; Stage.Mark("pkt", p); }
            Stage.Mark("gap", new Vector3(0.9f, -0.02f)); } break;
        case "D4": case "D7": { bool fix = sh.name == "D7"; tabA.SetActive(true); tabB.SetActive(true); Labels(); Run ra = fix ? I : A, rb = fix ? I : B; int s = fix ? (int)(Stage.Seg(u, 0f, 0.5f) * STEPS) : tEnd; Balls(ra, bA, OA, s); Balls(rb, bB, OB, s);
            float w0 = fix ? 0.52f : 0.06f, w1 = fix ? 0.7f : 0.4f; if (u > w0 && u < w1) { float x = Mathf.Lerp(0, TW, Stage.Seg(u, w0, w1)); L(P(OA, x, 0, -0.3f), P(OA, x, TH, -0.3f), lineYellow, 0.06f); L(P(OB, x, 0, -0.3f), P(OB, x, TH, -0.3f), lineYellow, 0.06f); }
            if (u >= w1) { Stage.Mark("ckA", P(OA, 1.62f, 0.9f)); Stage.Mark("ckB", P(OB, 1.62f, 0.9f)); Stage.Txt("sumA", fix ? ckI : ckA); Stage.Txt("sumB", fix ? ckI : ckB); } if (u >= w1 + 0.12f) Stage.Mark("cmp", new Vector3(0, -0.02f)); } break;
        case "D5": { float[] irr = { 0, .07f, .2f, .27f, .43f, .5f, .68f, .76f, .91f, 1 }; float m = Stage.Ease(Stage.Seg(u, 0.36f, 0.46f)), xa = -3.6f, xb = 3.6f, head = (u * 2.6f) % 1f;
            for (int r = 0; r < 2; r++) { float yy = r == 0 ? 3.1f : 1.75f; L(new Vector3(xa, yy), new Vector3(xb, yy), lineGhost, 0.04f); var hd = r == 0 ? headA : headB; hd.SetActive(true); hd.transform.position = new Vector3(Mathf.Lerp(xa, xb, head), yy, -0.3f);
              for (int k = 0; k < 10; k++) { float reg = k / 9f, fr = r == 0 ? reg : Mathf.Lerp(irr[k], reg, m); float x = Mathf.Lerp(xa, xb, fr); L(new Vector3(x, yy - 0.26f), new Vector3(x, yy + 0.26f), r == 1 && m < 0.5f ? lineRed : lineTeal, fr <= head ? 0.09f : 0.05f); } }
            Stage.Mark("rowA", new Vector3(xa + 0.4f, 3.1f + 0.62f)); Stage.Mark("rowB", new Vector3(xa + 0.4f, 1.75f + 0.62f)); Stage.Mark(u < 0.36f ? "irr" : "fix", new Vector3(0, 0.78f));
            float hit = Stage.Ease(Stage.Seg(u, 0.56f, 0.7f));
            for (int d = 0; d < 2; d++) { Vector3 c = new Vector3(d == 0 ? -2.3f : 2.3f, -2.35f, -0.2f); demo[d * 3].SetActive(true); demo[d * 3].transform.position = c + new Vector3(Mathf.Lerp(-1.75f, -0.45f, hit), 0, 0); demo[d * 3 + 1].SetActive(true); demo[d * 3 + 1].transform.position = c + new Vector3(0.3f, 0.44f, 0); demo[d * 3 + 2].SetActive(true); demo[d * 3 + 2].transform.position = c + new Vector3(0.3f, -0.44f, 0);
              Stage.Mark(d == 0 ? "devA" : "devB", c + new Vector3(-0.3f, 1.28f, 0)); if (u >= 0.7f) { Stage.Mark("o1" + d, c + new Vector3(-0.08f, 0.24f, 0)); Stage.Mark("o2" + d, c + new Vector3(-0.08f, -0.24f, 0)); } }
            if (u >= 0.7f) Stage.Mark("ord", new Vector3(0, -3.85f)); } break;
        case "D6": { panels.SetActive(true); Stage.Mark("fml", new Vector3(0, 2.9f)); Stage.Mark("mL", new Vector3(-2.46f, 0.6f)); Stage.Mark("mR", new Vector3(2.46f, 0.6f)); Stage.Txt("r1", r1); Stage.Txt("r2", r2);
            if (u > 0.3f) { Stage.Mark("vL", new Vector3(-2.46f, -1.2f)); Stage.Mark("vR", new Vector3(2.46f, -1.2f)); } if (u > 0.55f) Stage.Mark("dif", new Vector3(0, -3.5f)); } break;
      }
      for (int i = segUsed; i < segs.Count; i++) segs[i].positionCount = 0;
    }
  }
}
