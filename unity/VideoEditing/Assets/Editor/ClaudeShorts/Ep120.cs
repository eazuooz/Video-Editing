// 120 · Seven blocks in a tray: refill a slot right after each draw, or leave it empty until all seven are gone.
// The two rules draw 1,000 blocks from fixed seeds; the longest wait for the long bar is measured from those lists, not typed in.
// Self-authored teaching model. Shapes are the seven ways to join four squares; colours, tray and belts are ours.
using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep120 : IEpisode {
    const uint SEED = 3821; const int N = 1000, COLS = 40, ROWS = 25; const float PITCH = 1.72f, C = 0.42f, TRAYZ = 3.75f, AZ = 0.25f, BZ = -3.05f, REST = 0.36f;
    static readonly float[][] SHAPE = { new[]{-1.5f,0, -.5f,0, .5f,0, 1.5f,0}, new[]{-.5f,-.5f, .5f,-.5f, -.5f,.5f, .5f,.5f}, new[]{-1f,-.5f, 0,-.5f, 1,-.5f, 0,.5f}, new[]{-1f,-.5f, 0,-.5f, 0,.5f, 1,.5f}, new[]{-1f,.5f, 0,.5f, 0,-.5f, 1,-.5f}, new[]{-1f,.5f, -1,-.5f, 0,-.5f, 1,-.5f}, new[]{1f,.5f, -1,-.5f, 0,-.5f, 1,-.5f} };
    static readonly int[] TINT = { 0xffc93d, 0xff7a6b, 0xb08cff, 0x62d98b, 0xff8fc8, 0x5aa2ff, 0x5fe0ea }; static readonly int[] SLOT = { 3, 0, 1, 2, 4, 5, 6 };   // kind 0 is the long bar, in the middle slot
    static uint Next(ref uint a) { a += 0x6D2B79F5; uint t = a; t = (t ^ (t >> 15)) * (t | 1); t ^= t + (t ^ (t >> 7)) * (t | 61); return t ^ (t >> 14); }
    static int[] DrawRefill(uint seed) { uint a = seed; var r = new int[N]; for (int i = 0; i < N; i++) r[i] = (int)(Next(ref a) % 7); return r; }
    static int[] DrawBag(uint seed) { uint a = seed; var r = new int[N + 7]; for (int n = 0; n < N; n += 7) { var b = new[] { 0, 1, 2, 3, 4, 5, 6 }; for (int i = 6; i > 0; i--) { int j = (int)(Next(ref a) % (uint)(i + 1)); int x = b[i]; b[i] = b[j]; b[j] = x; } for (int i = 0; i < 7; i++) r[n + i] = b[i]; } Array.Resize(ref r, N); return r; }
    static void Longest(int[] s, out int start, out int len) { start = 0; len = 0; int run = 0; for (int i = 0; i < s.Length; i++) { if (s[i] == 0) run = 0; else if (++run > len) { len = run; start = i - run + 1; } } }

    int[] refill, bag; int rs, rl, bs, bl; Material[] tint = new Material[7]; Material tileM, barM, hitM, plateM, frameM; GameObject gTray, gWall, frame; GameObject[] slot = new GameObject[7]; GameObject[,] cell = new GameObject[14, 7]; MeshRenderer[] tile = new MeshRenderer[N];
    GameObject Piece(int k, Transform p) { var g = Stage.Group("piece" + k, p); for (int i = 0; i < 4; i++) { var at = new Vector3(SHAPE[k][i * 2] * C, 0, SHAPE[k][i * 2 + 1] * C); Stage.Box(at, new Vector3(C * 0.95f, C * 0.8f, C * 0.95f), tint[k], g.transform); Stage.Box(at + Vector3.up * C * 0.42f, new Vector3(C * 0.62f, 0.02f, C * 0.62f), top[k], g.transform); } return g; }
    Material[] top = new Material[7];
    static Vector3 SlotAt(int kind) { return new Vector3((SLOT[kind] - 3) * PITCH, REST + 0.06f, TRAYZ); }
    static Vector3 CellAt(int i) { return new Vector3((i % 7 - 3) * PITCH, REST, i < 7 ? AZ : BZ); }
    void Belt(float z, Transform p, Material rubber, Material pad, Material steel) {
      Stage.Box(new Vector3(0, 0, z), new Vector3(12.5f, 0.16f, 1.6f), rubber, p); for (int i = 0; i < 7; i++) Stage.Box(new Vector3((i - 3) * PITCH, 0.09f, z), new Vector3(PITCH * 0.93f, 0.04f, 1.36f), pad, p);
      foreach (float s in new[] { -1f, 1f }) { Stage.Box(new Vector3(0, 0.08f, z + s * 0.86f), new Vector3(12.7f, 0.26f, 0.12f), steel, p); var r = Stage.Prim(PrimitiveType.Cylinder, new Vector3(s * 6.28f, 0.0f, z), new Vector3(0.34f, 0.84f, 0.34f), steel, p); r.transform.localRotation = Quaternion.Euler(90, 0, 0); }
    }
    public void Build() {
      refill = DrawRefill(SEED); bag = DrawBag(SEED + 1); Longest(refill, out rs, out rl); Longest(bag, out bs, out bl); if (rl != 33 || bl != 12 || bag[6] != 0 || refill[0] != refill[1]) throw new Exception("seed no longer gives the planned lists " + rl + " " + bl);
      // among the equally long waits of the second list show the one nearest the middle of the wall
      int run = 0; float best = 1e9f; for (int i = 0; i < N; i++) { if (bag[i] == 0) run = 0; else if (++run == bl) { int st = i - run + 1; float d = Mathf.Abs(st - N / 2) + (st / COLS == i / COLS ? 0 : 200); if (d < best) { best = d; bs = st; } } }
      Stage.sun.transform.rotation = Quaternion.Euler(58, -28, 0); Stage.sun.intensity = 1.25f;
      for (int k = 0; k < 7; k++) { tint[k] = Stage.Lit(Stage.Hex(TINT[k]), 0.35f); top[k] = Stage.Lit(Color.Lerp(Stage.Hex(TINT[k]), Color.white, 0.38f), 0.3f); }
      var wood = Stage.Lit(Stage.Hex(0x8a5a34), 0.2f); var wood2 = Stage.Lit(Stage.Hex(0x6d4527), 0.2f); var inner = Stage.Lit(Stage.Hex(0x2a2f45), 0.1f); var rubber = Stage.Lit(Stage.Hex(0x1c2740), 0.15f); var pad = Stage.Lit(Stage.Hex(0x35486e), 0.15f); var steel = Stage.Lit(Stage.Hex(0x8b9bb5), 0.5f, 0.3f);
      gTray = Stage.Group("tray"); var t = gTray.transform; Stage.Box(new Vector3(0, 0, TRAYZ), new Vector3(12.4f, 0.24f, 2.0f), wood2, t); for (int i = 0; i < 7; i++) Stage.Box(new Vector3((i - 3) * PITCH, 0.13f, TRAYZ), new Vector3(PITCH * 0.9f, 0.05f, 1.62f), inner, t);
      foreach (float s in new[] { -1f, 1f }) Stage.Box(new Vector3(0, 0.3f, TRAYZ + s * 0.98f), new Vector3(12.6f, 0.7f, 0.16f), wood, t); for (int i = 0; i <= 7; i++) Stage.Box(new Vector3((i - 3.5f) * PITCH, 0.26f, TRAYZ), new Vector3(0.12f, 0.6f, 1.9f), wood, t);
      Belt(AZ, t, rubber, pad, steel); Belt(BZ, t, rubber, pad, steel);
      for (int k = 0; k < 7; k++) slot[k] = Piece(k, t); for (int i = 0; i < 14; i++) for (int k = 0; k < 7; k++) { cell[i, k] = Piece(k, t); cell[i, k].SetActive(false); }
      frameM = Stage.Flat(Stage.Hex(0xffffff), true); frame = Stage.Group("frame", t); foreach (float s in new[] { -1f, 1f }) { Stage.Box(new Vector3(0, 0, s * 0.88f), new Vector3(PITCH + 0.06f, 0.05f, 0.1f), frameM, frame.transform); Stage.Box(new Vector3(s * PITCH / 2, 0, 0), new Vector3(0.1f, 0.05f, 1.86f), frameM, frame.transform); }
      gWall = Stage.Group("wall"); tileM = Stage.Lit(Stage.Hex(0x6f8fc9), 0.15f); barM = Stage.Flat(Stage.Hex(0xffc93d)); hitM = Stage.Flat(Stage.Hex(0xff5a48)); plateM = Stage.Lit(Stage.Hex(0x22345a), 0.1f); Stage.Box(new Vector3(0, -0.12f, 0), new Vector3(COLS + 0.9f, 0.2f, ROWS * 1.2f + 0.9f), plateM, gWall.transform);
      for (int i = 0; i < N; i++) tile[i] = Stage.Box(TileAt(i), Vector3.one, tileM, gWall.transform).GetComponent<MeshRenderer>();
    }
    static Vector3 TileAt(int i) { return new Vector3(i % COLS - (COLS - 1) / 2f, 0.15f, ((ROWS - 1) / 2f - i / COLS) * 1.2f); }
    void TrayCam() { var at = new Vector3(0, 0, 0.75f); Stage.Look(at + new Vector3(0, 26f, -15f), at, 24.6f); }
    void WallCam() { Stage.Ortho(new Vector3(0, 40, -17), new Vector3(0, 0, -0.3f), 19.6f); }
    static float L(float u, float a, float b, float from, float to) { return Mathf.Lerp(from, to, Stage.Seg(u, a, b)); }
    void Put(GameObject g, Vector3 at, float scale = 1) { g.SetActive(scale > 0.01f); g.transform.position = at; g.transform.localScale = Vector3.one * scale; }

    // prog counts draws: its whole part is finished, its fraction is the draw in progress (pick, hop to the belt, optional refill)
    void Play(int[] s, float prog, bool fill, int bagStart, bool picks = true) {
      int done = Mathf.Min(14, Mathf.FloorToInt(prog)); float fr = prog - done; frame.SetActive(false);
      for (int i = 0; i < 14; i++) for (int k = 0; k < 7; k++) { bool here = s[i] == k && i <= done; if (!here) { cell[i, k].SetActive(false); continue; } if (i < done) Put(cell[i, k], CellAt(i)); else { float q = Stage.Ease((fr - 0.3f) / 0.4f); if (fr <= 0.3f || i >= 14) cell[i, k].SetActive(false); else Put(cell[i, k], Vector3.Lerp(SlotAt(k), CellAt(i), q) + Vector3.up * 2.2f * 4 * q * (1 - q) * 0.6f); } }
      for (int k = 0; k < 7; k++) {
        bool gone = false; if (!fill) for (int i = bagStart; i < done; i++) if (s[i] == k) gone = true; bool now = done < 14 && fr > 0 && s[done] == k; if (gone) { slot[k].SetActive(false); continue; }
        if (now && fr > 0.3f) { if (!fill || fr < 0.66f) { slot[k].SetActive(false); continue; } float q = Stage.Ease((fr - 0.66f) / 0.3f); Put(slot[k], SlotAt(k) + Vector3.up * 2.6f * (1 - q), Mathf.Lerp(0.55f, 1, q)); } else Put(slot[k], SlotAt(k));
      }
      if (picks && done < 14 && fr > 0 && fr < 0.42f) { int k = fr < 0.09f ? (s[done] + 3) % 7 : fr < 0.18f ? (s[done] + 5) % 7 : s[done]; frame.SetActive(true); frame.transform.position = new Vector3((SLOT[k] - 3) * PITCH, 0.72f, TRAYZ); }
    }
    void SlideOut(float q) { if (q <= 0) return; foreach (var g in cell) if (g.activeSelf) { g.transform.position += Vector3.right * 15f * q * q; if (q >= 1) g.SetActive(false); } }
    void DropAll(float q) { for (int k = 0; k < 7; k++) { float a = Stage.Ease(Stage.Seg(q, SLOT[k] * 0.09f, SLOT[k] * 0.09f + 0.4f)); Put(slot[k], SlotAt(k) + Vector3.up * 3f * (1 - a), a <= 0 ? 0 : Mathf.Lerp(0.5f, 1, a)); } }
    // move the long bar of one row from its drawn place to `to`, the blocks between shift by one
    void Rearrange(int row, int to, float q) { int b = row * 7, from = 0; for (int i = 0; i < 7; i++) if (bag[b + i] == 0) from = i; for (int i = 0; i < 7; i++) { int k = bag[b + i], dst = i == from ? to : to < from ? (i >= to && i < from ? i + 1 : i) : (i > from && i <= to ? i - 1 : i); Put(cell[b + i, k], Vector3.Lerp(CellAt(b + i), CellAt(b + dst), q) + Vector3.up * (i == from ? 1.5f * 4 * q * (1 - q) : 0)); } }
    void Wall(int[] s, float shown, int start, int len, float lit, float dim, int colour) { hitM.SetColor("_Color", Stage.Hex(colour));
      int n = Mathf.FloorToInt(shown), h = Mathf.FloorToInt(lit * len + 0.001f); tileM.SetColor("_BaseColor", Color.Lerp(Stage.Hex(0x6f8fc9), Stage.Hex(0x34496f), dim)); 
      for (int i = 0; i < N; i++) { var g = tile[i].gameObject; g.SetActive(i < n); if (i >= n) continue; bool bar = s[i] == 0, on = i >= start && i < start + h; float y = bar ? 1.1f : on ? 1.5f : 0.4f; tile[i].sharedMaterial = bar ? barM : on ? hitM : tileM; var at = TileAt(i); g.transform.localScale = new Vector3(0.86f, y, 1.05f); g.transform.position = new Vector3(at.x, y / 2, at.z); }
      Stage.Val("shown", n); Stage.Val("lit", h); Stage.Val("len", len); int c = start + Mathf.Max(0, h - 1); Stage.Mark("run", TileAt(c) + Vector3.up * 1.6f); Stage.Mark("run0", TileAt(start) + Vector3.up * 1.6f);
    }
    void Marks() { for (int i = 0; i < 14; i++) Stage.Mark("m" + i, CellAt(i) + new Vector3(0, 0.2f, 0.98f)); for (int k = 0; k < 7; k++) Stage.Mark("s" + k, SlotAt(k) + new Vector3(0, 0.3f, 1.25f)); Stage.Mark("rowA", new Vector3(-5.2f, 0.2f, AZ + 1.45f)); Stage.Mark("rowB", new Vector3(-5.2f, 0.2f, BZ + 1.45f)); Stage.Mark("pair", (CellAt(0) + CellAt(1)) / 2 + new Vector3(0, 0, -1.25f)); }

    public void Frame(Shot s, int f, float u, float t) {
      float k2 = s.P("k2", 0.25f), k3 = s.P("k3", 0.5f), k4 = s.P("k4", 0.7f), k5 = s.P("k5", 0.85f); bool wall = s.name == "D2" || s.name == "D5"; gWall.SetActive(wall); gTray.SetActive(!wall); if (wall) WallCam(); else TrayCam();
      switch (s.name) {
        case "D1": { float p = u < k2 ? L(u, k2 * 0.62f, k2, 0, 0.62f) : u < k3 ? L(u, k2, k2 + (k3 - k2) * 0.55f, 0.62f, 1) : u < k4 ? L(u, k3, k3 + (k4 - k3) * 0.55f, 1, 2) : L(u, k4, 0.97f, 2, 8);
            Play(refill, p, true, 0); if (u < k2 * 0.6f) DropAll(Stage.Seg(u, 0, k2 * 0.55f)); Stage.Val("sw", 1); Stage.Val("pair", u > k3 + (k4 - k3) * 0.5f && u < k4 + 0.03f ? 1 : 0); Stage.Val("wait", u > k4 + 0.02f ? Mathf.Floor(p) : -1); Marks(); } break;
        case "D2": Wall(refill, L(u, 0.02f, k2 * 0.86f, 0, N), rs, rl, Stage.Seg(u, k2 + 0.02f, k2 + (1 - k2) * 0.5f), Stage.Ease(Stage.Seg(u, k2 - 0.02f, k2 + 0.05f)), 0xff5a48); break;
        case "D3": { float p = u < k3 ? 0 : u < k4 ? L(u, k3, k4, 0, 4) : u < k5 ? L(u, k4, k4 + (k5 - k4) * 0.75f, 4, 6) : L(u, k5 + (1 - k5) * 0.5f, 0.98f, 6, 7); if (u < k2) { Play(refill, 8, true, 0); SlideOut(Stage.Seg(u, 0.02f, k2 * 0.8f)); } else Play(bag, p, false, 0);
            Stage.Val("sw", u > k2 + (k3 - k2) * 0.35f ? 0 : 1); Stage.Val("last", u > k4 + (k5 - k4) * 0.8f && p < 6.3f ? 1 : 0); Stage.Val("flip", u > k2 && u < k3 ? 1 : 0); Marks(); } break;
        case "D4": { float r = Stage.Seg(u, 0, k2 * 0.42f), p = 7 + L(u, k2 * 0.44f, k2 * 0.98f, 0, 7); if (u < k2 * 0.43f) { Play(bag, 7, false, 0); DropAll(r); } else Play(bag, p, false, 7, false); if (u >= k3) { Rearrange(0, 0, Stage.Ease(Stage.Seg(u, k3 + 0.01f, k3 + (k4 - k3) * 0.6f))); Rearrange(1, 6, Stage.Ease(Stage.Seg(u, k4 + 0.01f, k4 + (k5 - k4) * 0.6f))); }
            Stage.Val("sw", 0); Stage.Val("rows", u > k2 ? 1 : 0); Stage.Val("count", u > k5 ? Mathf.Floor(L(u, k5 + 0.01f, k5 + (1 - k5) * 0.62f, 0, 13.01f)) : 0); Marks(); } break;
        case "D5": Wall(bag, L(u, 0.02f, k2 * 0.86f, 0, N), bs, bl, Stage.Seg(u, k2 + 0.02f, k2 + (1 - k2) * 0.35f), Stage.Ease(Stage.Seg(u, k2 - 0.02f, k2 + 0.05f)), 0x5fe8c8); Stage.Val("compare", u > k2 + (1 - k2) * 0.4f ? 1 : 0); Stage.Val("before", rl); break;
      }
    }
  }
}
