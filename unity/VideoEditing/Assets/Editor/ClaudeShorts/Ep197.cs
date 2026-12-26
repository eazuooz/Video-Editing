// 197 - What has to happen to a wall's collision when a door to another place is put on it.
// The green sheet on the wall is where the wall is solid. D1: the door is only a picture, the sheet is whole and the crate stops. D2: the sheet is cut along the oval and a
// copy of the far room's floor is put behind the wall; the part of the crate past the wall is tested against that copy and shown in the far room. D3: opening a door stops
// everything for 30 frames (half a second at 60 fps) while the exact pieces are made. D4: a rough version (square opening, one slab) only around the door, made within the frame.
// Self-authored teaching model: the shapes, the number of pieces and the way they are built are ours, not the code or data of any game. Only the two durations come from a source.
using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep197 : IEpisode {
    const float TH = 0.3f, WW = 3.2f, WH = 3.0f;           // the wall panel: thickness, width, height
    const float PA = 0.62f, PB = 1.02f, PY = 1.1f;         // the door: half width, half height, height of its centre
    const float RA = 0.72f, RT = 2.24f;                    // the square opening of the rough version: half width, top
    const float HB = 0.4f, FL = 4.2f, FW = 1.5f;           // half the crate; length and half width of the floor beyond the door
    const int STRIPS = 14, TILES = 8, PAUSE = 30;          // strips that follow the oval, tiles of the copied floor, frames of the half-second pause at 60 fps
    static readonly Vector3 T = new Vector3(4.5f, 2.0f, 3.0f), FAR = new Vector3(0, -80, 0);   // T: from the copy behind the wall to the real far room
    static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
    static Material L(int c, float s = 0.2f) { return Stage.Lit(Stage.Hex(c), s); }
    static Material F(int c, float a) { return Stage.Flat(Stage.Hex(c, a)); }
    static Material Ln(int c) { var m = Stage.Flat(Stage.Hex(c), false); m.renderQueue = 2450; return m; }
    static int At(int n, float u) { return Mathf.RoundToInt(u * n); }
    Transform doorA, full, bubble, ball, slab;
    Transform[] big = new Transform[3], sTop = new Transform[STRIPS], sBot = new Transform[STRIPS], tile = new Transform[TILES], crate = new Transform[6];
    LineRenderer ringA, ringB; LineRenderer[] hoop = new LineRenderer[3];
    readonly List<Vector3> pts = new List<Vector3>();

    public void Build() {
      Stage.cam.backgroundColor = Stage.Hex(0x152030); Stage.sun.transform.rotation = Quaternion.Euler(50, 35, 0); Stage.sun.intensity = 1.15f; Stage.sun.color = Stage.Hex(0xfff0dc); QualitySettings.shadowDistance = 80;
      var P = Stage.Group("lab").transform;
      Stage.Box(V(0, -0.6f, 4), V(80, 0.2f, 80), L(0x1a222d, 0.1f), P);                                        // far ground
      Stage.Box(V((-4.8f + TH) / 2, -0.15f, 0), V(4.8f + TH, 0.3f, 4.6f), L(0x4a586e, 0.15f), P);              // floor of the near room
      Stage.Box(V(TH / 2, WH / 2, 0), V(TH, WH, WW), L(0xcfd6de, 0.2f), P);                                    // the wall
      // the far room: a floor and its own wall on a pillar, moved by T from where its copy sits behind the near wall
      Stage.Box(V(FL / 2, -0.15f, 0) + T, V(FL, 0.3f, 2 * FW), L(0x8a7350, 0.15f), P);
      Stage.Box(V(-TH / 2, 1.2f, 0) + T, V(TH, 2.4f, 2 * FW), F(0xd9c9a6, 0.5f), P);                                // its wall, see-through so that its door shows
      Stage.Box(V(FL / 2, -0.5f - T.y / 2, 0) + T, V(0.5f, T.y + 0.4f, 0.5f), L(0x2a3442, 0.1f), P);
      var disc = Stage.Disc(40);
      doorA = Stage.MeshObj(disc, Stage.Glow(Stage.Hex(0xcdb78a), 0.55f), P, "doorA").transform; doorA.rotation = Quaternion.FromToRotation(Vector3.up, Vector3.left);
      var doorB = Stage.MeshObj(disc, Stage.Glow(Stage.Hex(0x66758c), 0.55f), P, "doorB").transform; doorB.rotation = Quaternion.FromToRotation(Vector3.up, Vector3.right);
      doorB.position = V(0.03f, PY, 0) + T; doorB.localScale = V(PB, 1, PA);
      ringA = Stage.Line(Ln(0x3aa0ff), 0.11f, P); ringB = Stage.Line(Ln(0xff8a2a), 0.11f, P); Oval(ringB, V(0.05f, PY, 0) + T);
      // the green sheet: where the wall is solid
      var green = F(0x35d27c, 0.42f); var G = Stage.Group("sheet", P).transform;
      full = Stage.Box(FAR, Vector3.one, green, G).transform;
      for (int i = 0; i < 3; i++) big[i] = Stage.Box(FAR, Vector3.one, green, G).transform;
      for (int i = 0; i < STRIPS; i++) { sTop[i] = Stage.Box(FAR, Vector3.one, green, G).transform; sBot[i] = Stage.Box(FAR, Vector3.one, green, G).transform; }
      // the copy of the far floor behind the wall
      var cyan = F(0x52d9ff, 0.5f); for (int i = 0; i < TILES; i++) tile[i] = Stage.Box(FAR, Vector3.one, cyan, P).transform; slab = Stage.Box(FAR, Vector3.one, cyan, P).transform;
      // the crate: [0,1] the part in front of the wall, [2,3] the part seen in the far room, [4,5] the part behind the wall (collision only)
      for (int k = 0; k < 3; k++) { crate[k * 2] = Stage.Box(FAR, Vector3.one, k == 2 ? F(0x9fe9ff, 0.55f) : L(0xeef1f5, 0.3f), P).transform; crate[k * 2 + 1] = Stage.Box(FAR, Vector3.one, k == 2 ? F(0xffffff, 0.7f) : L(0xff5a4d, 0.3f), P).transform; }
      bubble = Stage.Ball(FAR, 1.7f, F(0x7fe3ff, 0.10f), P).transform; for (int i = 0; i < 3; i++) hoop[i] = Stage.Line(Ln(0x7fe3ff), 0.035f, P);
      ball = Stage.Ball(FAR, 0.1f, Stage.Glow(Stage.Hex(0x7fc4ff), 2.2f), P).transform;
    }
    void Oval(LineRenderer l, Vector3 c) { pts.Clear(); for (int i = 0; i <= 48; i++) { float a = Mathf.PI * 2 * i / 48; pts.Add(c + V(0, PB * Mathf.Sin(a), PA * Mathf.Cos(a))); } Stage.SetLine(l, pts); }
    void Hoop(LineRenderer l, Vector3 c, float r, int axis) { pts.Clear(); for (int i = 0; i <= 64; i++) { float a = Mathf.PI * 2 * i / 64, s = r * Mathf.Sin(a), k = r * Mathf.Cos(a); pts.Add(c + (axis == 0 ? V(0, s, k) : axis == 1 ? V(s, 0, k) : V(s, k, 0))); } Stage.SetLine(l, pts); }
    // one piece of the sheet: a range along the wall and a range of height
    void Piece(Transform t, float z0, float z1, float y0, float y1) {
      if (z1 - z0 < 0.004f || y1 - y0 < 0.004f) { t.localScale = Vector3.zero; return; }
      t.position = V(-0.035f, (y0 + y1) / 2, (z0 + z1) / 2); t.localScale = V(0.02f, y1 - y0, z1 - z0);
    }
    // mode 0: the whole wall is solid. mode 1: an opening that follows the oval, strip by strip (n strips made so far, opened by 'open'). mode 2: a square opening.
    void Sheet(int mode, float pz, float open, int n) {
      float w = WW / 2, sw = 2 * RA / STRIPS, g = 0.012f;
      if (mode == 0) { Piece(full, -w, w, 0, WH); foreach (var t in big) t.localScale = Vector3.zero; foreach (var t in sTop) t.localScale = Vector3.zero; foreach (var t in sBot) t.localScale = Vector3.zero; return; }
      full.localScale = Vector3.zero; Piece(big[0], -w, pz - RA, 0, WH); Piece(big[1], pz + RA, w, 0, WH); Piece(big[2], pz - RA, pz + RA, RT, WH);
      for (int i = 0; i < STRIPS; i++) {
        if (mode == 2) { sTop[i].localScale = sBot[i].localScale = Vector3.zero; continue; }
        float zc = pz - RA + (i + 0.5f) * sw, d = (zc - pz) / PA, h = i < n && Mathf.Abs(d) < 1 ? PB * Mathf.Sqrt(1 - d * d) * open : 0;
        if (h <= 0.001f) { Piece(sTop[i], zc - sw / 2 + g, zc + sw / 2 - g, 0, RT); sBot[i].localScale = Vector3.zero; }
        else { Piece(sTop[i], zc - sw / 2 + g, zc + sw / 2 - g, PY + h, RT); Piece(sBot[i], zc - sw / 2 + g, zc + sw / 2 - g, 0, PY - h); }
      }
    }
    // the far floor behind the wall: n tiles of it (exact version) or one slab (rough version), shifted by off
    void Copy(int mode, float pz, int n, Vector3 off) {
      float lx = (FL - TH) / 4;
      for (int i = 0; i < TILES; i++) {
        if (mode != 1 || i >= n) { tile[i].localScale = Vector3.zero; continue; }
        tile[i].position = V(TH + (i / 2 + 0.5f) * lx, -0.06f, pz - FW + (i % 2 + 0.5f) * FW) + off; tile[i].localScale = V(lx - 0.06f, 0.12f, FW - 0.06f);
      }
      if (mode == 2) { slab.position = V((TH + FL) / 2, -0.06f, pz) + off; slab.localScale = V(FL - TH, 0.12f, 2 * FW); } else slab.localScale = Vector3.zero;
    }
    // the crate between x0 and x1, at an offset
    void Slice(int k, float x0, float x1, float z, Vector3 off) {
      Transform body = crate[k * 2], band = crate[k * 2 + 1];
      if (x1 - x0 < 0.004f) { body.localScale = band.localScale = Vector3.zero; return; }
      Vector3 c = V((x0 + x1) / 2, HB, z) + off; body.position = c; body.localScale = V(x1 - x0, 2 * HB, 2 * HB); band.position = c; band.localScale = V(x1 - x0 + 0.004f, 0.2f, 2 * HB + 0.03f);
    }

    public void Frame(Shot s, int f, float u, float t) {
      string n = s.name, snd = ""; int N = Mathf.Max(2, s.frames); float w = (float)f / N;
      Stage.Look(V(-6.2f, 5.6f, -9.0f), V(0.6f, 1.2f, 0.3f), 41);
      float pz = -0.5f, zb = -0.5f, p = -3.6f, open = 1, ms = 0, bump = 0, slide = 1; int mode = 0, strips = STRIPS, tiles = TILES, nth = 0; bool door = true, frozen = false, bub = false, copy = false; Vector3 off = Vector3.zero, bp = FAR;
      if (n == "D1") {
        p = Mathf.Lerp(-3.6f, -HB, Stage.Seg(w, 0.15f, 0.55f));
        if (w >= 0.55f) { float r = Mathf.Clamp01((w - 0.55f) / 0.16f); p = -HB - 0.24f * Mathf.Sin(Mathf.PI * r) * (1 - 0.5f * r); bump = 1; }
        if (f == At(N, 0.55f)) snd = "hit";
      } else if (n == "D2") {
        float e1 = Stage.Ease(Stage.Seg(w, 0.08f, 0.24f)), e3 = Stage.Ease(Stage.Seg(w, 0.56f, 0.94f)); slide = Stage.Ease(Stage.Seg(w, 0.27f, 0.50f));
        mode = w >= 0.08f ? 1 : 0; open = e1; copy = w >= 0.27f; off = (T - V(0, 0, pz)) * (1 - slide); p = Mathf.Lerp(-3.6f, 2.7f, e3);
        if (f == At(N, 0.08f)) snd = "psst"; if (f == At(N, 0.50f)) snd = "soft"; if (f == At(N, 0.74f)) snd = "whoosh";
      } else if (n == "D3" || n == "D4") {
        bool slow = n == "D3"; int pause = slow ? PAUSE : 0, f1 = At(N, 0.14f), f2 = At(N, slow ? 0.46f : 0.42f); float z1 = 0.78f, z2 = -0.78f; zb = z2;
        int gt = f - Mathf.Clamp(f - f1, 0, pause) - Mathf.Clamp(f - f2, 0, pause);          // frames in which the game actually ran
        p = -4.0f + 6.7f * gt / (float)(N - 2 * pause);
        door = f >= f1; pz = f >= f2 ? z2 : z1; nth = f >= f2 ? 2 : f >= f1 ? 1 : 0; int since = f >= f2 ? f - f2 : f - f1;
        if (door && slow) { float k = Mathf.Clamp01((since + 1) / (float)pause); mode = 1; strips = Mathf.FloorToInt(k * STRIPS + 0.001f); tiles = Mathf.FloorToInt(k * TILES + 0.001f); copy = true; frozen = since < pause; ms = Mathf.Min(since + 1, pause) / 60f; }
        else if (door) { mode = 2; copy = true; bub = true; ms = 0.01f; }
        int lead = (f < f1 ? f1 : f2) - f; float zt = f < f1 ? z1 : z2;                      // the shot that opens the door
        if (lead > 0 && lead <= 14) bp = Vector3.Lerp(V(-5.8f, 1.9f, zt - 0.5f), V(-0.05f, PY, zt), 1 - lead / 14f);
        if (f == f1 || f == f2) snd = slow ? "knock" : "psst"; if (Mathf.Abs(p + HB) < 6.7f / (N - 2 * pause) * 0.5f) snd = "whoosh";
        if (f == 0) Debug.Log("[197] " + n + " frames " + N + " doors at " + f1 + " and " + f2 + " pause " + pause + " frames each");
      }
      Vector3 pc = V(-0.02f, PY, pz);
      if (door) { doorA.position = pc; doorA.localScale = V(PB, 1, PA); Oval(ringA, V(-0.06f, PY, pz)); } else { doorA.localScale = Vector3.zero; ringA.positionCount = 0; }
      Sheet(mode, pz, open, strips); Copy(copy ? mode : 0, pz, tiles, off);
      float back = Mathf.Max(p - HB, 0), front = p + HB; bool solidBehind = copy && slide > 0.999f;
      Slice(0, p - HB, Mathf.Min(front, 0), zb, Vector3.zero); Slice(1, back, front, zb - pz, T); if (solidBehind) Slice(2, back, front, zb, Vector3.zero); else Slice(2, 0, 0, 0, Vector3.zero);
      if (bub) { bubble.position = V(0, PY, pz); Hoop(hoop[0], V(0, PY, pz), 1.7f, 0); Hoop(hoop[1], V(0, PY, pz), 1.7f, 1); Hoop(hoop[2], V(0, PY, pz), 1.7f, 2); }
      else { bubble.position = FAR; foreach (var h in hoop) h.positionCount = 0; }
      ball.position = bp;
      Stage.Mark("doorC", pc); Stage.Mark("doorTop", V(-0.045f, PY + PB, pz)); Stage.Mark("doorSide", V(-0.045f, PY + 0.2f, pz + RA)); Stage.Mark("wallTop", V(0, WH, 0)); Stage.Mark("wallL", V(-0.04f, 2.6f, -WW / 2)); Stage.Mark("wallR", V(-0.04f, 2.6f, WW / 2));
      Stage.Mark("crate", V(Mathf.Min(p, -HB), 2 * HB, zb)); Stage.Mark("hit", V(-0.04f, HB, zb)); Stage.Mark("cp", V((TH + FL) / 2, 0, pz) + off); Stage.Mark("copyEnd", V(FL, 0, pz - FW) + off);
      Stage.Mark("far", V(FL / 2, 0, 0) + T); Stage.Mark("farDoor", V(0.04f, PY, 0) + T); Stage.Mark("farTop", V(-TH / 2, 2.4f, 0) + T); Stage.Mark("farEnd", V(FL, 0, 0) + T);
      Stage.Mark("bubTop", V(0, PY + 1.7f, pz)); Stage.Mark("crateFar", V(Mathf.Max(p, HB), 2 * HB, zb - pz) + T); Stage.Mark("crateBack", V(Mathf.Max(p, HB), 2 * HB, zb));
      Stage.Val("mode", mode); Stage.Val("open", open); Stage.Val("copy", copy ? 1 : 0); Stage.Val("slide", slide); Stage.Val("p", p); Stage.Val("frozen", frozen ? 1 : 0); Stage.Val("ms", ms); Stage.Val("nth", nth);
      Stage.Val("bump", bump); Stage.Val("door", door ? 1 : 0); Stage.Val("bub", bub ? 1 : 0); Stage.Val("through", front > 0 ? 1 : 0); Stage.Val("passed", back > 0 ? 1 : 0); Stage.Val("w", w);
      Stage.Txt("snd", snd);
    }
  }
}
