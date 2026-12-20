// 109 · Trajectory preview: a parabola formula ignores the wall; stepping the same physics ahead does not.
// Self-authored teaching model (not Peggle's implementation). One fixed stage, one throw; only the method changes.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep109 : IEpisode {
    const float G = -9.8f, R = 0.18f, WALL = 3.2f, EW = 0.7f, EF = 0.55f, FR = 0.85f, DT = 1f / 60f;
    static readonly Vector2 P0 = new Vector2(-4.4f, 1.45f), V0 = new Vector2(6.0f, 8.6f);
    List<Vector2> good, bad, shortAim; float landGood, landBad; int landStep, badStep;
    GameObject ball, ghostA, ghostB, ghostC, hero, bucket; AnimationClip idle;
    List<GameObject> goldDots = new List<GameObject>(), redDots = new List<GameObject>(), formulaDots = new List<GameObject>();
    Stage.ArrowObj av, ag, an; GameObject seg; Material gold, red, cyan;
    // illustrative big step near the wall
    Vector2 A, vA, vN, B, Hit, C; const float BIG = 0.16f;

    static List<Vector2> Sim(Vector2 p, Vector2 v, float dt, int steps, out float land, out int landStep) {
      var pts = new List<Vector2> { p }; land = float.NaN; landStep = -1;
      for (int i = 0; i < steps; i++) {
        v.y += G * dt; var n = p + v * dt;
        if (v.x > 0 && n.x > WALL - R) { float f = (WALL - R - p.x) / (n.x - p.x); var h = new Vector2(WALL - R, p.y + (n.y - p.y) * f); v.x = -v.x * EW; n = h + v * dt * (1 - f); }
        if (v.y < 0 && n.y < R) {
          float f = Mathf.Approximately(p.y, n.y) ? 1 : (p.y - R) / (p.y - n.y); var h = new Vector2(p.x + (n.x - p.x) * f, R);
          if (float.IsNaN(land)) { land = h.x; landStep = i + 1; }
          v.y = -v.y * EF; v.x *= FR; n = h + v * dt * (1 - f);
        }
        p = n; pts.Add(p);
      }
      return pts;
    }
    static Vector3 W(Vector2 p, float z = 0) { return new Vector3(p.x, p.y, z); }

    public void Build() {
      int ls; float l2; good = Sim(P0, V0, DT, 135, out landGood, out landStep); bad = Sim(P0, V0, DT * 8, 18, out landBad, out ls); badStep = ls;
      Stage.sun.transform.rotation = Quaternion.Euler(50, 35, 0);
      gold = Stage.Flat(Stage.Hex(0xffd44e)); red = Stage.Flat(Stage.Hex(0xff5a4d)); cyan = Stage.Glow(Stage.Hex(0x53e0ff), 1.1f);
      // stage: lawn, court strip, brick wall, bucket, back fence
      Stage.Box(new Vector3(0, -0.1f, 0), new Vector3(30, 0.2f, 16), Stage.Lit(Stage.Hex(0x3f7d5f)));
      Stage.Box(new Vector3(-0.8f, 0.005f, 0), new Vector3(9.4f, 0.01f, 2.6f), Stage.Lit(Stage.Hex(0x2f5f77)));
      var brick = Stage.Lit(Stage.Hex(0xb5654a)); var mortar = Stage.Lit(Stage.Hex(0x8e4a37));
      Stage.Box(new Vector3(WALL + 0.2f, 3.1f, 0), new Vector3(0.4f, 6.2f, 3.2f), brick);
      for (int i = 1; i < 11; i++) Stage.Box(new Vector3(WALL - 0.002f, i * 0.58f, 0), new Vector3(0.01f, 0.03f, 3.2f), mortar);
      Stage.Box(new Vector3(WALL + 0.2f, 6.26f, 0), new Vector3(0.52f, 0.12f, 3.3f), Stage.Lit(Stage.Hex(0xd9d2c4)));
      for (int i = -7; i <= 7; i++) Stage.Box(new Vector3(i * 1.6f, 0.55f, 5.2f), new Vector3(0.14f, 1.1f, 0.14f), Stage.Lit(Stage.Hex(0xd8c9a3)));
      Stage.Box(new Vector3(0, 0.85f, 5.2f), new Vector3(24, 0.12f, 0.08f), Stage.Lit(Stage.Hex(0xd8c9a3))); Stage.Box(new Vector3(0, 0.4f, 5.2f), new Vector3(24, 0.12f, 0.08f), Stage.Lit(Stage.Hex(0xd8c9a3)));
      bucket = Stage.Group("bucket");
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(landGood, 0.2f, 0), new Vector3(0.74f, 0.2f, 0.74f), Stage.Lit(Stage.Hex(0x3a7bd5), 0.5f), bucket.transform);
      Stage.Prim(PrimitiveType.Cylinder, new Vector3(landGood, 0.405f, 0), new Vector3(0.6f, 0.004f, 0.6f), Stage.Lit(Stage.Hex(0x14233c)), bucket.transform);
      hero = Stage.Spawn(Stage.Find("Character_1_1_1.fbx"), new Vector3(P0.x - 0.75f, 0, 0), 90, 1.15f); idle = Stage.Clip(Stage.Find("Idle_A.fbx")); idle.SampleAnimation(hero, 0.2f);
      ball = Stage.Ball(W(P0), R, Stage.Lit(Stage.Hex(0xf08a3c), 0.4f));
      for (int i = 0; i < 136; i++) { var d = Stage.Ball(Vector3.zero, 0.075f, gold); d.SetActive(false); goldDots.Add(d); }
      for (int i = 0; i < 19; i++) { var d = Stage.Ball(Vector3.zero, 0.12f, red); d.SetActive(false); redDots.Add(d); }
      var through = Stage.Flat(Stage.Hex(0xff8a5c), true);
      for (int i = 0; i < 60; i++) { var d = Stage.Ball(Vector3.zero, 0.075f, through); d.SetActive(false); formulaDots.Add(d); }
      var ghostMat = Stage.Flat(Stage.Hex(0xffffff, 0.35f)); ghostA = Stage.Ball(Vector3.zero, R, ghostMat); ghostB = Stage.Ball(Vector3.zero, R, Stage.Flat(Stage.Hex(0xffd44e, 0.55f), true)); ghostC = Stage.Ball(Vector3.zero, R, Stage.Lit(Stage.Hex(0xf08a3c), 0.4f));
      av = Stage.Arrow(Stage.Flat(Stage.Hex(0x53e0ff), true)); ag = Stage.Arrow(Stage.Flat(Stage.Hex(0xff6b5e), true)); an = Stage.Arrow(Stage.Flat(Stage.Hex(0xffd44e), true)); seg = Stage.Rod(Vector3.zero, Vector3.up, 0.03f, Stage.Flat(Stage.Hex(0xffe27a), true));
      // the enlarged illustrative step: start a little before the wall on the real path
      int k = 0; while (good[k + 1].x > good[k].x && good[k].x < WALL - 0.8f) k++;
      A = good[k]; vA = (good[k + 1] - good[k]) / DT; vN = vA + new Vector2(0, G * BIG); B = A + vN * BIG;
      float f = (WALL - R - A.x) / (B.x - A.x); Hit = new Vector2(WALL - R, A.y + (B.y - A.y) * f); var vr = new Vector2(-vN.x * EW, vN.y); C = Hit + vr * BIG * (1 - f);
      float l3; int s3; shortAim = Sim(P0, V0, DT, 40, out l3, out s3);
      HideAll(); Wide(0);
    }
    void HideAll() {
      foreach (var d in goldDots) d.SetActive(false); foreach (var d in redDots) d.SetActive(false); foreach (var d in formulaDots) d.SetActive(false);
      ghostA.SetActive(false); ghostB.SetActive(false); ghostC.SetActive(false); av.root.SetActive(false); ag.root.SetActive(false); an.root.SetActive(false); seg.SetActive(false);
    }
    void Wide(float k) {  // k: 0 wide stage, 1 close on the wall step
      var from = Vector3.Lerp(new Vector3(-0.8f, 3.7f, -16.4f), new Vector3(2.0f, A.y + 0.15f, -6.4f), k); var at = Vector3.Lerp(new Vector3(-0.8f, 3.05f, 0), new Vector3(2.15f, A.y - 0.2f, 0), k);
      Stage.Look(from, at, Mathf.Lerp(31, 30, k));
    }
    void Gold(List<Vector2> pts, int n, int every = 1) { for (int i = 0; i < goldDots.Count; i++) { bool on = i < n && i < pts.Count && i % every == 0; goldDots[i].SetActive(on); if (on) goldDots[i].transform.position = W(pts[i]); } }
    void Formula(float uShow) {
      for (int i = 0; i < formulaDots.Count; i++) { float t = i * 0.036f; var p = new Vector2(P0.x + V0.x * t, P0.y + V0.y * t + 0.5f * G * t * t); bool on = i < uShow * formulaDots.Count && p.y > 0.05f; formulaDots[i].SetActive(on); if (on) formulaDots[i].transform.position = W(p); }
    }
    public void Frame(Shot s, int f, float u, float t) {
      HideAll(); ball.SetActive(true); ball.transform.position = W(P0); idle.SampleAnimation(hero, 0.2f + (s.index * 3.1f + t) % (idle.length - 0.25f));
      switch (s.name) {
        case "D1": Wide(0); Formula(Stage.Seg(t, 1.6f, s.frames / 60f - 0.3f)); break;
        case "D2": Wide(Stage.Ease(Stage.Seg(u, 0, 0.35f)) * 0.55f); Formula(1);
          Stage.Mark("wallTop", new Vector3(WALL + 0.2f, 6.3f, 0)); { float tt = (WALL + 0.2f - P0.x) / V0.x; Stage.Mark("through", new Vector3(WALL + 0.2f, P0.y + V0.y * tt + 0.5f * G * tt * tt, 0)); } break;
        case "D3": Wide(Mathf.Lerp(0.55f, 1, Stage.Ease(Stage.Seg(u, 0, 0.4f)))); Gold(good, 0); ball.transform.position = W(A); Stage.Mark("ballA", W(A)); break;
        case "D4": Wide(1); ball.transform.position = W(A); {
            float k1 = Stage.Ease(Stage.Seg(u, 0.02f, 0.25f)), k2 = Stage.Ease(Stage.Seg(u, 0.3f, 0.55f)), k3 = Stage.Ease(Stage.Seg(u, 0.6f, 0.85f));
            var tipV = A + vA * BIG * k1; Stage.SetArrow(av, W(A, -0.02f), W(tipV, -0.02f), 0.035f);
            var tipG = A + vA * BIG + new Vector2(0, G * BIG * BIG) * k2; if (k2 > 0.01f) Stage.SetArrow(ag, W(A + vA * BIG, -0.02f), W(tipG, -0.02f), 0.035f);
            if (k3 > 0.01f) Stage.SetArrow(an, W(A, -0.04f), W(A + vN * BIG * k3, -0.04f), 0.04f);
            Stage.Mark("vTip", W(A + vA * BIG)); Stage.Mark("gTip", W(A + vA * BIG + new Vector2(0, G * BIG * BIG * 0.5f))); Stage.Mark("nTip", W(A + vN * BIG * 0.55f));
          } break;
        case "D5": Wide(1); ghostA.SetActive(true); ghostA.transform.position = W(A); Stage.SetArrow(an, W(A, -0.04f), W(B, -0.04f), 0.04f); {
            float k = Stage.Ease(Stage.Seg(u, 0.12f, 0.6f)); ball.SetActive(false); ghostB.SetActive(true); ghostB.transform.position = W(Vector2.Lerp(A, B, k));
            Stage.Mark("ballA", W(A)); Stage.Mark("ballB", W(B));
          } break;
        case "D6": Wide(1); ball.SetActive(false); ghostA.SetActive(true); ghostA.transform.position = W(A); {
            float k1 = Stage.Ease(Stage.Seg(u, 0.03f, 0.3f)), k2 = Stage.Ease(Stage.Seg(u, 0.55f, 0.85f));
            seg.SetActive(true); Stage.SetRod(seg, W(A, -0.05f), W(Vector2.Lerp(A, k2 > 0 ? Hit : B, k1), -0.05f), 0.03f);
            ghostB.SetActive(k2 < 0.99f); ghostB.transform.position = W(B); ghostC.SetActive(k2 > 0.01f); ghostC.transform.position = W(Vector2.Lerp(Hit, C, k2));
            Stage.Mark("hit", W(Hit)); Stage.Mark("ballC", W(C));
          } break;
        case "D7": { Wide(Mathf.Lerp(1, 0, Stage.Ease(Stage.Seg(u, 0, 0.22f)))); int n = Mathf.Clamp(Mathf.RoundToInt(Stage.Seg(u, 0.18f, 0.9f) * (landStep + 1)), 0, landStep + 1); Gold(good, n); Stage.Val("step", Mathf.Max(0, n - 1)); } break;
        case "D8": { Wide(0); Gold(good, landStep + 1); int i = Mathf.Clamp(Mathf.RoundToInt((t - 1.35f) * 60), 0, landStep + 3);
            var p = i <= landStep ? good[i] : new Vector2(landGood, 0.42f + R * 0.5f); ball.transform.position = W(p); Stage.Mark("ball", W(p)); } break;
        case "D9": { Wide(0); Gold(good, landStep + 1); int n = Mathf.RoundToInt(Stage.Seg(u, 0.05f, 0.32f) * (badStep + 1));
            for (int i = 0; i < redDots.Count; i++) { bool on = i < n && i <= badStep; redDots[i].SetActive(on); if (on) redDots[i].transform.position = W(bad[i], -0.25f); }
            Stage.Mark("landBad", new Vector3(landBad, R, 0)); Stage.Mark("landGood", new Vector3(landGood, 0.45f, 0));
            int j = Mathf.Clamp(Mathf.RoundToInt((u - 0.55f) * s.frames), 0, landStep + 3); var p = j <= landStep ? good[j] : new Vector2(landGood, 0.42f + R * 0.5f); ball.transform.position = W(p); } break;
        case "D10": { Wide(0); float aim = Stage.Seg(u, 0.08f, 0.62f); bool aiming = u < 0.7f;
            var v = Quaternion.Euler(0, 0, Mathf.Sin(aim * Mathf.PI * 2) * 7f) * new Vector3(V0.x, V0.y, 0); float l; int ls; var pts = Sim(P0, new Vector2(v.x, v.y), DT, 60, out l, out ls);
            Gold(pts, aiming ? 61 : 0); Stage.Val("step", aiming ? 60 : 0); Stage.Val("cap", 60); } break;
      }
    }
  }
}
