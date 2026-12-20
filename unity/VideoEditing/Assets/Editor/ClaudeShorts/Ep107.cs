// 107 · Should the server send an enemy you cannot see? Top: what the server knows. Bottom: what my computer received.
// Send everything -> a wallhack can draw it. Send only when a ray from my eye reaches the enemy -> nothing to draw,
// but a late send makes the enemy pop out, so a soon-visible enemy is sent a little early. Also decoys and cloaking.
// Self-authored teaching model; not the actual server code of any game. Delays are exaggerated for visibility.
using System.Collections.Generic;
using UnityEngine;
namespace ClaudeShorts {
  public class Ep107 : IEpisode {
    static readonly Vector3 OA = Vector3.zero, OB = new Vector3(0, 0, -100);
    static readonly Vector2 ME = new Vector2(-3.4f, 1.1f); const float WX0 = -0.5f, WX1 = 0.5f, WZ0 = -0.55f, WZ1 = 2.2f, EYE = 0.95f;
    Camera camB; AnimationClip walk, idle; Material red, blue, ghostMat, lineBad, lineGood, lineAim;
    class Pawn { public GameObject solid, ghost, disc; }
    Pawn sEnemy, cEnemy, sMe, cMe, cDecoy; LineRenderer ray, aim, gap; GameObject hitDot, ahead;

    static Vector3 W(Vector3 o, Vector2 p, float y = 0) { return o + new Vector3(p.x, y, p.y); }
    // first hit of segment a->b with the wall rectangle, or 1 when the way is clear
    static float Block(Vector2 a, Vector2 b) {
      Vector2 d = b - a; float t0 = 0, t1 = 1;
      float[] p = { -d.x, d.x, -d.y, d.y }, q = { a.x - WX0, WX1 - a.x, a.y - WZ0, WZ1 - a.y };
      for (int i = 0; i < 4; i++) { if (Mathf.Abs(p[i]) < 1e-6f) { if (q[i] < 0) return 1; continue; } float r = q[i] / p[i]; if (p[i] < 0) t0 = Mathf.Max(t0, r); else t1 = Mathf.Min(t1, r); }
      return t0 < t1 ? t0 : 1;
    }
    static bool Sees(Vector2 target) { return Block(ME, target) >= 1; }
    static Vector2 Path(Vector2[] pts, float k) {
      float tot = 0; for (int i = 1; i < pts.Length; i++) tot += (pts[i] - pts[i - 1]).magnitude; float d = Mathf.Clamp01(k) * tot;
      for (int i = 1; i < pts.Length; i++) { float l = (pts[i] - pts[i - 1]).magnitude; if (d <= l || i == pts.Length - 1) return Vector2.Lerp(pts[i - 1], pts[i], l > 0 ? Mathf.Clamp01(d / l) : 0); d -= l; }
      return pts[pts.Length - 1];
    }
    void Map(Vector3 o) {
      Stage.Box(o + new Vector3(0, -0.06f, 0), new Vector3(10.7f, 0.1f, 4.7f), Stage.Lit(Stage.Hex(0x22334f)));
      var rim = Stage.Lit(Stage.Hex(0x3d5275)); var wall = Stage.Lit(Stage.Hex(0x8ea4c8));
      Stage.Box(o + new Vector3(0, 0.2f, 2.3f), new Vector3(10.7f, 0.4f, 0.14f), rim); Stage.Box(o + new Vector3(0, 0.2f, -2.3f), new Vector3(10.7f, 0.4f, 0.14f), rim);
      Stage.Box(o + new Vector3(-5.3f, 0.2f, 0), new Vector3(0.14f, 0.4f, 4.7f), rim); Stage.Box(o + new Vector3(5.3f, 0.2f, 0), new Vector3(0.14f, 0.4f, 4.7f), rim);
      Stage.Box(o + new Vector3((WX0 + WX1) / 2, 0.55f, (WZ0 + WZ1) / 2), new Vector3(WX1 - WX0, 1.1f, WZ1 - WZ0), wall);
      Stage.Box(o + new Vector3(3.9f, 0.3f, -0.2f), new Vector3(0.7f, 0.6f, 0.7f), Stage.Lit(Stage.Hex(0x6b5a3c))); Stage.Box(o + new Vector3(-4.3f, 0.3f, -1.5f), new Vector3(0.7f, 0.6f, 0.7f), Stage.Lit(Stage.Hex(0x6b5a3c)));
    }
    Pawn Make(Vector3 o, Material m, Color disc) {
      var p = new Pawn(); p.solid = Stage.Place("Character_1_1_1.fbx", o, 1.3f, 0); Stage.Tint(p.solid, m);
      p.ghost = Stage.Place("Character_1_1_1.fbx", o, 1.3f, 0); Stage.Tint(p.ghost, ghostMat); p.ghost.SetActive(false);
      p.disc = Stage.Prim(PrimitiveType.Cylinder, o, new Vector3(0.9f, 0.02f, 0.9f), Stage.Flat(disc)); return p;
    }
    // state: 0 hidden, 1 solid, 2 translucent (received but not visible)
    void Put(Pawn p, Vector3 o, Vector2 pos, Vector2 dir, int state, float t, bool moving) {
      float yaw = Mathf.Atan2(-dir.y, dir.x) * Mathf.Rad2Deg;
      foreach (var g in new[] { p.solid, p.ghost }) { g.transform.rotation = Quaternion.Euler(0, yaw, 0); (moving ? walk : idle).SampleAnimation(g, (t * 1.2f) % ((moving ? walk : idle).length - 0.02f)); var b = Stage.BoundsOf(g); g.transform.position += W(o, pos) - new Vector3(b.center.x, b.min.y, b.center.z); }
      p.solid.SetActive(state == 1); p.ghost.SetActive(state == 2); p.disc.SetActive(state != 0); p.disc.transform.position = W(o, pos, 0.02f);
    }
    public void Build() {
      Stage.sun.transform.rotation = Quaternion.Euler(52, -28, 0); walk = Stage.Clip(Stage.Find("Walk_A.fbx")); idle = Stage.Clip(Stage.Find("Idle_A.fbx"));
      red = Stage.Lit(Stage.Hex(0xff5a4d)); blue = Stage.Lit(Stage.Hex(0x4aa8ff)); ghostMat = Stage.Flat(Stage.Hex(0xff5a4d, 0.42f));
      lineBad = Stage.Flat(Stage.Hex(0xff6b5e), true); lineGood = Stage.Flat(Stage.Hex(0x7cff8a), true); lineAim = Stage.Flat(Stage.Hex(0xffd44e), true);
      Map(OA); Map(OB);
      sMe = Make(OA, blue, Stage.Hex(0x2f6fb5)); cMe = Make(OB, blue, Stage.Hex(0x2f6fb5)); sEnemy = Make(OA, red, Stage.Hex(0xa8382f)); cEnemy = Make(OB, red, Stage.Hex(0xa8382f)); cDecoy = Make(OB, red, Stage.Hex(0xa8382f));
      ray = Stage.Line(lineBad, 0.06f); aim = Stage.Line(lineAim, 0.05f); gap = Stage.Line(lineBad, 0.05f); hitDot = Stage.Ball(Vector3.zero, 0.13f, Stage.Flat(Stage.Hex(0xff6b5e), true));
      ahead = Stage.Prim(PrimitiveType.Cylinder, Vector3.zero, new Vector3(0.9f, 0.02f, 0.9f), Stage.Flat(Stage.Hex(0xffd44e, 0.55f)));
      camB = Stage.AddCamera(new Rect(0, 0, 1, 0.494f), Stage.Hex(0x0f1a2e));
    }
    void Views() {
      Stage.cam.rect = new Rect(0, 0.506f, 1, 0.494f); Stage.Ortho(OA + new Vector3(0, 8.5f, -5.6f), OA + new Vector3(0, 0.25f, -0.05f), 2.42f);
      camB.orthographic = true; camB.orthographicSize = 2.42f; camB.transform.position = OB + new Vector3(0, 8.5f, -5.6f); camB.transform.LookAt(OB + new Vector3(0, 0.25f, -0.05f));
    }
    void Ray(Vector2 target, bool draw) {
      float k = Block(ME, target); Vector2 end = Vector2.Lerp(ME, target, k); ray.sharedMaterial = k >= 1 ? lineGood : lineBad; ray.positionCount = 0; hitDot.SetActive(false);
      if (!draw) return; Stage.SetLine(ray, new List<Vector3> { W(OA, ME, EYE), W(OA, end, EYE) }); hitDot.SetActive(k < 1); hitDot.transform.position = W(OA, end, EYE);
      if (k < 1) Stage.Mark("hit", W(OA, end, EYE + 0.2f)); else Stage.Mark("clear", W(OA, Vector2.Lerp(ME, target, 0.5f), EYE + 0.2f));
    }
    void Marks(Vector2 e, int clientState) {
      Stage.Mark("sE", W(OA, e, 1.55f)); Stage.Mark("sEfoot", W(OA, e, 0.1f)); Stage.Mark("sMe", W(OA, ME, 1.55f)); Stage.Mark("cMe", W(OB, ME, 1.55f), camB);
      if (clientState != 0) { Stage.Mark("cE", W(OB, e, 1.55f), camB); Stage.Mark("cEmid", W(OB, e, 0.7f), camB); Stage.Mark("cEfoot", W(OB, e, 0f), camB); }
    }
    public void Frame(Shot s, int f, float u, float t) {
      Views(); ray.positionCount = 0; aim.positionCount = 0; gap.positionCount = 0; hitDot.SetActive(false); ahead.SetActive(false);
      Put(sMe, OA, ME, Vector2.right, 1, t, false); Put(cMe, OB, ME, Vector2.right, 1, t, false); Put(cDecoy, OB, Vector2.zero, Vector2.left, 0, t, false);
      var patrol = new[] { new Vector2(4.0f, 1.6f), new Vector2(1.8f, 1.6f), new Vector2(1.8f, 0.3f), new Vector2(3.1f, 0.3f), new Vector2(3.1f, -1.0f) };
      var push = new[] { new Vector2(3.6f, -1.45f), new Vector2(-1.9f, -1.45f) };
      switch (s.name) {
        case "D1": { float k = 0.5f * Stage.Seg(u, 0, 1); Vector2 e = Path(patrol, k), d = Path(patrol, k + 0.01f) - e; Put(sEnemy, OA, e, d, 1, t, true); Put(cEnemy, OB, e, d, 2, t, true); Marks(e, 2); } break;
        case "D2": { float k = 0.5f + 0.5f * Stage.Seg(u, 0, 1); Vector2 e = Path(patrol, k), d = Path(patrol, Mathf.Min(1, k + 0.01f)) - e; if (d.sqrMagnitude < 1e-8f) d = Vector2.down;
            Put(sEnemy, OA, e, d, 1, t, k < 0.995f); Put(cEnemy, OB, e, d, 0, t, true); Ray(e, u > 0.18f); Marks(e, 0); Stage.Mark("cEmpty", W(OB, e, 0.8f), camB); } break;
        case "D3": case "D4": { bool early = s.name == "D4"; float k = Stage.Seg(u, 0.04f, 0.92f); Vector2 e = Path(push, k); float lead = early ? 1.6f : 0f; Vector2 probe = e + Vector2.left * lead;
            bool seen = Sees(e), send = Sees(probe); float late = early ? 0f : 0.22f; bool arrived = Sees(Path(push, Stage.Seg(u - late, 0.04f, 0.92f)) + Vector2.left * lead);
            Put(sEnemy, OA, e, Vector2.left, 1, t, true); Put(cEnemy, OB, e, Vector2.left, arrived ? (seen ? 1 : 2) : 0, t, true); Ray(probe, true); Marks(e, arrived ? 1 : 0);
            if (early) { ahead.SetActive(true); ahead.transform.position = W(OA, probe, 0.03f); Stage.Mark("ahead", W(OA, probe, 0.5f)); }
            if (send) Stage.Mark("sent", W(OA, e, 1.55f)); if (arrived) Stage.Mark("got", W(OB, e, 1.55f), camB);
            if (!early) { Vector2 first = new Vector2(1.08f, -1.45f); Stage.Mark("cFirst", W(OB, first, 0.6f), camB);
              if (arrived) { float pop = Mathf.Lerp(3.6f, -1.9f, Mathf.Clamp01((0.04f + 0.88f * ((3.6f - 1.08f) / 5.5f) + late - 0.04f) / 0.88f)); Stage.SetLine(gap, new List<Vector3> { W(OB, first, 0.06f), W(OB, new Vector2(pop, -1.45f), 0.06f) }); Stage.Mark("cGapMid", W(OB, new Vector2((1.08f + pop) / 2, -1.45f), 0.06f), camB); Stage.Mark("cPop", W(OB, new Vector2(pop, -1.45f), 1.55f), camB); } }
          } break;
        case "D5": { Vector2 decoy = new Vector2(2.3f, 0.9f); Put(sEnemy, OA, decoy, Vector2.left, 0, t, false); Put(cEnemy, OB, decoy, Vector2.left, 0, t, false); Put(cDecoy, OB, decoy, Vector2.left, 2, t, true);
            float a = Stage.Ease(Stage.Seg(u, 0.45f, 0.75f)); if (a > 0) Stage.SetLine(aim, new List<Vector3> { W(OB, ME, EYE), W(OB, Vector2.Lerp(ME, decoy, a), EYE) });
            Stage.Mark("sSpot", W(OA, decoy, 0.6f)); Stage.Mark("cDecoy", W(OB, decoy, 1.55f), camB); Stage.Mark("cAim", W(OB, Vector2.Lerp(ME, decoy, 0.42f), EYE + 0.2f), camB); if (a >= 1) Stage.Mark("cShot", W(OB, decoy, 0.2f), camB); } break;
        case "D6": { Vector2 e = Vector2.Lerp(new Vector2(-0.9f, -1.45f), new Vector2(-2.3f, -0.4f), Stage.Seg(u, 0, 1)), d = new Vector2(-1.4f, 1.05f); float fade = Stage.Ease(Stage.Seg(u, 0.15f, 0.6f));
            Put(sEnemy, OA, e, d, 1, t, true); ghostMat.SetColor("_Color", Stage.Hex(0xff5a4d, 0.42f * (1 - fade))); Put(cEnemy, OB, e, d, fade < 1 ? 2 : 0, t, true); cEnemy.disc.SetActive(false);
            Stage.Mark("sE", W(OA, e, 1.55f)); Stage.Mark("cGone", W(OB, e, 1.55f), camB); } break;
      }
      if (s.name != "D6") ghostMat.SetColor("_Color", Stage.Hex(0xff5a4d, 0.42f));
    }
  }
}
