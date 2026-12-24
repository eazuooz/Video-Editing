using System;
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  // 163: why borrowing another character's skill needs more than its button. A toy "rewind" skill: the robot's position is recorded all the
  // time, and the button jumps it back to where it was 2 s ago. First the recording is a field of the owner's own script, so a robot that
  // borrows only the button has nothing to jump back to. Then recording, button and duration are one capsule object that works for whoever
  // holds it. Both versions are run for real here: every frame replays the walk step by step, the recording is a real list of positions and
  // the jump reads it. The 24 blocks of the last shot are our own count, not the game's.
  public class Ep163 : IEpisode {
    const int D = 120; const float V = 1.15f, X0 = -2.7f, XMAX = 2.3f, ZO = 1.3f, ZT = -1.3f;
    class Capsule {                      // everything the skill needs, in one object
      public List<float> trail = new List<float>();
      public void Always(float x) { trail.Add(x); }
      public bool Activate(ref float x) { if (trail.Count <= D) return false; x = trail[trail.Count - 1 - D]; return true; }
    }
    class Bot {
      public float x, fromX; public List<float> trail;   // trail: the recording kept inside this robot's own script (only the owner has one)
      public bool hasButton, pressed, ok, stuck; public int pressedAt = -1; public Capsule cap;
      public List<float> Rec { get { return cap != null ? cap.trail : trail; } }
    }
    static void Step(Bot b, int i, int pressAt) {
      if (i == pressAt) {
        b.pressed = true; b.pressedAt = i; b.fromX = b.x;
        if (b.cap != null) b.ok = b.cap.Activate(ref b.x);
        else if (b.hasButton && b.trail != null && b.trail.Count > D) { b.x = b.trail[b.trail.Count - 1 - D]; b.ok = true; }
        else { b.ok = false; b.stuck = true; }   // the button alone: no recording in this robot's script
      }
      if (!b.stuck && b.x < XMAX) b.x += V / 60f;
      if (b.cap != null) b.cap.Always(b.x); else if (b.trail != null) b.trail.Add(b.x);
    }
    GameObject bO, bT, gO, gT, btnO, btnT, capIcon, burst, shell; GameObject[] dotsO = new GameObject[8], dotsT = new GameObject[8], cube = new GameObject[3], xr = new GameObject[2], gCube = new GameObject[24], gCap = new GameObject[24], heads = new GameObject[6];
    LineRenderer dash, outline; Material burstM, shellM; List<Vector3> stadium = new List<Vector3>(); Vector3[] tmp = new Vector3[2];
    static GameObject MakeBot(Material body, Material head, Material dark, Material accent, bool mask) {
      var g = Stage.Group("bot"); var p = g.transform;
      Stage.Prim(PrimitiveType.Capsule, new Vector3(0, 0.62f, 0), new Vector3(0.78f, 0.52f, 0.78f), body, p);
      Stage.Ball(new Vector3(0, 1.42f, 0), 0.36f, head, p);
      if (mask) Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 1.46f, 0), new Vector3(0.76f, 0.07f, 0.76f), dark, p); else Stage.Box(new Vector3(0.22f, 1.45f, 0), new Vector3(0.3f, 0.16f, 0.52f), dark, p);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(0, 1.88f, 0), new Vector3(0.05f, 0.14f, 0.05f), dark, p); Stage.Ball(new Vector3(0, 2.06f, 0), 0.09f, accent, p);
      Stage.Ball(new Vector3(0.12f, 0.1f, 0.2f), 0.14f, dark, p); Stage.Ball(new Vector3(0.12f, 0.1f, -0.2f), 0.14f, dark, p); return g;
    }
    public void Build() {
      Stage.Box(new Vector3(-0.25f, -0.1f, 0.4f), new Vector3(11f, 0.2f, 9f), Stage.Lit(Stage.Hex(0x1e3d57), 0.1f));
      var lane = Stage.Lit(Stage.Hex(0x2c5878), 0.1f); Stage.Box(new Vector3(0, 0.005f, ZO), new Vector3(8.4f, 0.02f, 1.5f), lane); Stage.Box(new Vector3(0, 0.005f, ZT), new Vector3(8.4f, 0.02f, 1.5f), lane);
      Material dark = Stage.Lit(Stage.Hex(0x1b2333), 0.3f), white = Stage.Lit(Stage.Hex(0xeef6f5), 0.3f), gold = Stage.Glow(Stage.Hex(0xffc93a), 0.5f), mint = Stage.Lit(Stage.Hex(0x35c9b5), 0.3f), purple = Stage.Lit(Stage.Hex(0x8f6bff), 0.3f);
      bO = MakeBot(mint, white, dark, gold, false); bT = MakeBot(purple, white, dark, gold, true);
      var gm = Stage.Flat(Stage.Hex(0x1f8f84, 0.6f)); var gm2 = Stage.Flat(Stage.Hex(0x5a3fc0, 0.6f)); gO = MakeBot(gm, gm, gm, gm, false); gT = MakeBot(gm2, gm2, gm2, gm2, true);
      var dm = Stage.Flat(Stage.Hex(0x7ff0df)); var dm2 = Stage.Flat(Stage.Hex(0xb9a2ff));
      for (int k = 0; k < 8; k++) { dotsO[k] = Stage.Ball(Vector3.zero, 0.075f, dm); dotsT[k] = Stage.Ball(Vector3.zero, 0.075f, dm2); }
      btnO = Stage.Box(Vector3.zero, new Vector3(0.46f, 0.46f, 0.16f), gold); btnT = Stage.Box(Vector3.zero, new Vector3(0.46f, 0.46f, 0.16f), gold);
      capIcon = Stage.Prim(PrimitiveType.Capsule, Vector3.zero, new Vector3(0.34f, 0.36f, 0.34f), Stage.Glow(Stage.Hex(0x4be3c6), 0.5f)); capIcon.transform.rotation = Quaternion.Euler(0, 0, 90);
      burstM = Stage.Flat(Stage.Hex(0xffe08a, 0.6f)); burst = Stage.MeshObj(Stage.Disc(), burstM, null, "burst");
      dash = Stage.Line(Stage.Flat(Stage.Hex(0xffe08a), true), 0.09f); var red = Stage.Flat(Stage.Hex(0xff5a4d), true);
      xr[0] = Stage.Rod(Vector3.zero, Vector3.up, 0.07f, red); xr[1] = Stage.Rod(Vector3.zero, Vector3.up, 0.07f, red);
      int[] cc = { 0x35c9b5, 0xffc93a, 0x57c7ff }; for (int k = 0; k < 3; k++) cube[k] = Stage.Box(Vector3.zero, Vector3.one * 0.62f, Stage.Lit(Stage.Hex(cc[k]), 0.3f));
      outline = Stage.Line(Stage.Flat(Stage.Hex(0x4be3c6)), 0.1f); float xa = -0.9f, xb = 2.1f, r = 0.8f;
      for (int i = 0; i <= 12; i++) stadium.Add(new Vector3(Mathf.Lerp(xa, xb, i / 12f), 0.06f, r));
      for (int i = 1; i <= 20; i++) { float a = Mathf.PI / 2 - Mathf.PI * i / 20f; stadium.Add(new Vector3(xb + r * Mathf.Cos(a), 0.06f, r * Mathf.Sin(a))); }
      for (int i = 1; i <= 12; i++) stadium.Add(new Vector3(Mathf.Lerp(xb, xa, i / 12f), 0.06f, -r));
      for (int i = 1; i <= 20; i++) { float a = -Mathf.PI / 2 - Mathf.PI * i / 20f; stadium.Add(new Vector3(xa + r * Mathf.Cos(a), 0.06f, r * Mathf.Sin(a))); }
      shellM = Stage.Flat(Stage.Hex(0x4be3c6, 0.25f)); shell = Stage.Prim(PrimitiveType.Capsule, new Vector3(0.6f, 0.42f, 0), new Vector3(1.6f, 2.3f, 1.6f), shellM); shell.transform.rotation = Quaternion.Euler(0, 0, 90);
      var grey = Stage.Lit(Stage.Hex(0x7d8aa3), 0.2f); var capM = Stage.Lit(Stage.Hex(0x4be3c6), 0.35f); int[] hc = { 0x35c9b5, 0x8f6bff, 0xff8a5c, 0x57c7ff, 0xffc93a, 0xff6fa8 };
      for (int c = 0; c < 6; c++) {
        float x = -3.0f + 1.1f * c; heads[c] = Stage.Ball(new Vector3(x, 0.42f, 3.05f), 0.34f, Stage.Lit(Stage.Hex(hc[c]), 0.3f));
        for (int rr = 0; rr < 4; rr++) { int k = c * 4 + rr; var p = new Vector3(x, 0.3f, 1.95f - 0.95f * rr); gCube[k] = Stage.Box(p, Vector3.one * 0.52f, grey); gCap[k] = Stage.Prim(PrimitiveType.Capsule, p, new Vector3(0.44f, 0.36f, 0.44f), capM); gCap[k].transform.rotation = Quaternion.Euler(0, 0, 90); }
      }
    }
    static void Place(GameObject g, float x, float z, bool walk, float t, bool on) { g.SetActive(on); if (on) g.transform.position = new Vector3(x, walk ? 0.07f * Mathf.Abs(Mathf.Sin(t * 9f)) : 0.02f * Mathf.Sin(t * 2.5f), z); }
    void Trail(Bot b, bool walk, float z, GameObject ghost, GameObject[] dots, string id) {
      var rec = b.Rec; bool on = walk && rec != null && rec.Count > 0; float gx = on ? rec[Mathf.Max(0, rec.Count - 1 - D)] : 0; bool show = on && Mathf.Abs(gx - b.x) > 0.3f;
      ghost.SetActive(show); if (show) ghost.transform.position = new Vector3(gx, 0, z);
      for (int k = 0; k < 8; k++) { int idx = on ? rec.Count - 1 - (k + 1) * 13 : -1; bool d = show && idx >= 0 && Mathf.Abs(rec[idx] - b.x) > 0.2f && rec[idx] > gx - 0.05f && rec[idx] < b.x; dots[k].SetActive(d); if (d) dots[k].transform.position = new Vector3(rec[idx], 0.08f, z); }
      Stage.Mark("m" + id + "G", new Vector3(gx, 2.35f, z)); Stage.Val("ghost" + id, show ? Mathf.Abs(gx - b.x) : 0);
    }
    public void Frame(Shot s, int f, float u, float t) {
      float T = s.frames / 60f; string n = s.name; string snd = "";
      Stage.Look(new Vector3(-0.25f, 11.5f, -6.2f), new Vector3(-0.25f, 0, 1.4f), 30);
      var o = new Bot { x = X0 }; var th = new Bot { x = X0 };
      bool walkO = false, walkT = false, bots = true, btnOwner = false, btnThief = false, capThief = false; int pressO = -1, pressT = -1;
      switch (n) {
        case "D1": o.x = th.x = -2.6f; btnOwner = true; break;
        case "D2": o.trail = new List<float>(); o.hasButton = true; walkO = true; btnOwner = true; pressO = Mathf.Max(D + 24, Mathf.RoundToInt(0.6f * T * 60)); break;
        case "D3": o.trail = new List<float>(); o.hasButton = true; walkO = true; btnOwner = true; th.hasButton = true; walkT = true; btnThief = true; pressT = Mathf.Max(D + 6, Mathf.RoundToInt(0.5f * T * 60)); break;
        case "D4": o.x = th.x = -2.8f; break;
        case "D5": th.cap = new Capsule(); walkT = true; capThief = true; pressT = Mathf.Max(D + 24, Mathf.RoundToInt(0.52f * T * 60)); break;
        case "D6": bots = false; break;
      }
      for (int i = 0; i <= f; i++) { if (walkO) Step(o, i, pressO); if (walkT) Step(th, i, pressT); }
      Place(bO, o.x, ZO, walkO && o.x < XMAX, t, bots); Place(bT, th.x, ZT, walkT && !th.stuck && th.x < XMAX, t, bots);
      Trail(o, walkO, ZO, gO, dotsO, "O"); Trail(th, walkT, ZT, gT, dotsT, "T");
      // what each robot carries above its head: the button alone, or the whole capsule
      Bot pb = pressO >= 0 ? o : th; float pz = pressO >= 0 ? ZO : ZT; float tp = pb.pressed ? (f - pb.pressedAt) / 60f : -1;
      float shake = pb.pressed && !pb.ok ? 0.07f * Mathf.Sin(tp * 40) * Mathf.Max(0, 1 - tp / 0.5f) : 0;
      btnO.SetActive(bots && btnOwner); if (btnO.activeSelf) btnO.transform.position = new Vector3(o.x, 2.62f, ZO);
      btnT.SetActive(bots && btnThief); if (btnT.activeSelf) btnT.transform.position = new Vector3(th.x + shake, 2.62f, ZT);
      capIcon.SetActive(bots && capThief); if (capIcon.activeSelf) capIcon.transform.position = new Vector3(th.x, 2.62f, ZT);
      bool good = pb.pressed && pb.ok, bad = pb.pressed && !pb.ok;
      burst.SetActive(good && tp < 0.7f); if (burst.activeSelf) { float r = 1.7f * Stage.Ease(tp / 0.4f); burst.transform.position = new Vector3(pb.x, 0.04f, pz); burst.transform.localScale = new Vector3(r, 1, r); burstM.SetColor("_Color", Stage.Hex(0xffe08a, 0.65f * (1 - Mathf.Clamp01(tp / 0.7f)))); }
      if (good && tp < 0.3f) { tmp[0] = new Vector3(pb.fromX, 0.9f, pz); tmp[1] = new Vector3(pb.x, 0.9f, pz); Stage.SetLine(dash, tmp); } else dash.positionCount = 0;
      bool xs = bad && tp < 1.8f; xr[0].SetActive(xs); xr[1].SetActive(xs);
      if (xs) { float k = 0.55f * Mathf.Min(1, tp / 0.12f); var c = new Vector3(th.x, 1.25f, ZT - 0.5f); Stage.SetRod(xr[0], c + new Vector3(-k, -k, 0), c + new Vector3(k, k, 0), 0.07f); Stage.SetRod(xr[1], c + new Vector3(-k, k, 0), c + new Vector3(k, -k, 0), 0.07f); }
      if (pb.pressed && tp >= 0 && tp < 0.1f) snd = pb.ok ? "whoosh" : "knock";
      // D4: the three parts leave the owner's script and are closed into one capsule
      bool d4 = n == "D4"; float close = 0;
      for (int k = 0; k < 3; k++) {
        float e = d4 ? Stage.Ease(Stage.Seg(u, 0.06f + 0.1f * k, 0.34f + 0.1f * k)) : 0; cube[k].SetActive(e > 0.001f);
        var p = Vector3.Lerp(new Vector3(-2.8f, 1.2f, ZO), new Vector3(-0.7f + 1.3f * k, 0.36f, 0), e) + Vector3.up * Mathf.Sin(Mathf.PI * e) * 1.3f;
        if (cube[k].activeSelf) { cube[k].transform.position = p; cube[k].transform.localScale = Vector3.one * 0.62f * (0.4f + 0.6f * e); }
        Stage.Mark("mC" + k, p + Vector3.up * 0.75f); Stage.Val("c" + k, e);
        if (d4 && u >= 0.34f + 0.1f * k && u < 0.34f + 0.1f * k + 0.03f) snd = "knock";
      }
      if (d4) { Stage.SetLine(outline, stadium, Mathf.RoundToInt(Stage.Seg(u, 0.56f, 0.78f) * stadium.Count)); close = Stage.Ease(Stage.Seg(u, 0.78f, 0.88f)); if (u >= 0.78f && u < 0.81f) snd = "hit"; } else outline.positionCount = 0;
      shell.SetActive(close > 0.001f); if (shell.activeSelf) { shell.transform.localScale = new Vector3(1.6f, 2.3f, 1.6f) * (0.85f + 0.15f * close); shellM.SetColor("_Color", Stage.Hex(0x4be3c6, 0.28f * close)); }
      // D6: the same change, block by block, for every character (columns) and every skill (rows)
      bool d6 = n == "D6"; int done = 0;
      for (int k = 0; k < 24; k++) {
        float tk = 0.1f * T + k * (0.62f * T / 24f); bool conv = d6 && t >= tk; if (conv) done++;
        gCube[k].SetActive(d6 && !conv); gCap[k].SetActive(conv);
        if (conv) { gCap[k].transform.localScale = new Vector3(0.44f, 0.36f, 0.44f) * (1 + 0.35f * (1 - Mathf.Clamp01((t - tk) / 0.25f))); if (t - tk < 0.03f) snd = k == 23 ? "hit" : (k % 3 == 0 ? "knock" : snd); }
      }
      for (int c = 0; c < 6; c++) heads[c].SetActive(d6);
      Stage.Mark("mO", new Vector3(o.x, 2.35f, ZO)); Stage.Mark("mT", new Vector3(th.x, 2.35f, ZT)); Stage.Mark("mOB", new Vector3(o.x, 2.62f, ZO)); Stage.Mark("mTB", new Vector3(th.x, 2.62f, ZT));
      Stage.Mark("mOf", new Vector3(o.x, 0, ZO)); Stage.Mark("mTf", new Vector3(th.x, 0, ZT)); Stage.Mark("mCap", new Vector3(0.6f, 0, -0.95f)); Stage.Mark("mHead", new Vector3(0, 0.9f, 3.05f));
      Stage.Val("pressed", pb.pressed ? 1 : 0); Stage.Val("ok", pb.ok ? 1 : 0); Stage.Val("tp", tp); Stage.Val("close", close); Stage.Val("n", done); Stage.Txt("snd", snd);
    }
  }
}
